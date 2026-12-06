-- Pitch Royale: online spelen (accounts, vrienden, onderlinge uitslagen)
-- Plak dit in Supabase > SQL Editor en klik op Run. Je mag het vaker runnen.
-- Zie ONLINE.md voor de rest van de instellingen.

-- ---------- spelers ----------
-- Elke account heeft een gebruikersnaam: 3 tot 16 tekens, kleine letters,
-- cijfers, punt of liggend streepje. De game maakt er zelf een rij van
-- (de trigger hieronder) zodra iemand een account maakt.
create table if not exists public.profiles (
    id          uuid primary key references auth.users (id) on delete cascade,
    username    text not null unique check (username ~ '^[a-z0-9_.]{3,16}$'),
    created_at  timestamptz not null default now()
);

alter table public.profiles enable row level security;

-- Ingelogde spelers mogen namen opzoeken (om een vriend toe te voegen).
drop policy if exists "players read profiles" on public.profiles;
create policy "players read profiles" on public.profiles
    for select to authenticated
    using (true);

grant select on public.profiles to authenticated;

create or replace function public.pr_new_player()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
    insert into public.profiles (id, username)
    values (new.id, lower(new.raw_user_meta_data ->> 'username'));
    return new;
end;
$$;

drop trigger if exists pr_new_player on auth.users;
create trigger pr_new_player
    after insert on auth.users
    for each row
    when (new.raw_user_meta_data ->> 'username' is not null)
    execute function public.pr_new_player();

-- ---------- vrienden ----------
-- Een verzoek is 'pending' tot de ander het accepteert ('accepted').
-- Weigeren of een vriend weghalen wist de rij.
create table if not exists public.friendships (
    id          uuid primary key default gen_random_uuid(),
    requester   uuid not null references public.profiles (id) on delete cascade,
    addressee   uuid not null references public.profiles (id) on delete cascade,
    status      text not null default 'pending' check (status in ('pending', 'accepted')),
    created_at  timestamptz not null default now(),
    check (requester <> addressee)
);

-- tussen twee spelers maar één rij, welke kant het verzoek ook stuurde
create unique index if not exists friendships_pair
    on public.friendships (least(requester, addressee), greatest(requester, addressee));

alter table public.friendships enable row level security;

drop policy if exists "see own friendships" on public.friendships;
create policy "see own friendships" on public.friendships
    for select to authenticated
    using (auth.uid() in (requester, addressee));

drop policy if exists "send a request" on public.friendships;
create policy "send a request" on public.friendships
    for insert to authenticated
    with check (auth.uid() = requester and status = 'pending');

drop policy if exists "accept a request" on public.friendships;
create policy "accept a request" on public.friendships
    for update to authenticated
    using (auth.uid() = addressee)
    with check (auth.uid() = addressee and status = 'accepted');

drop policy if exists "remove a friendship" on public.friendships;
create policy "remove a friendship" on public.friendships
    for delete to authenticated
    using (auth.uid() in (requester, addressee));

grant select, insert, update, delete on public.friendships to authenticated;

-- ---------- uitslagen ----------
-- Na elke online wedstrijd schrijft de thuisspeler (rood) de uitslag weg.
-- Daaruit komt "Onderling" (gewonnen, gelijk, verloren) in de vriendenlijst.
create table if not exists public.matches (
    id          uuid primary key default gen_random_uuid(),
    played_at   timestamptz not null default now(),
    red         uuid not null references public.profiles (id) on delete cascade,
    blue        uuid not null references public.profiles (id) on delete cascade,
    score_red   smallint not null check (score_red between 0 and 99),
    score_blue  smallint not null check (score_blue between 0 and 99),
    check (red <> blue)
);

create index if not exists matches_red  on public.matches (red);
create index if not exists matches_blue on public.matches (blue);

alter table public.matches enable row level security;

drop policy if exists "see own matches" on public.matches;
create policy "see own matches" on public.matches
    for select to authenticated
    using (auth.uid() in (red, blue));

drop policy if exists "home side records the result" on public.matches;
create policy "home side records the result" on public.matches
    for insert to authenticated
    with check (auth.uid() = red);

grant select, insert on public.matches to authenticated;

-- ---------- kamers ----------
-- Elke online wedstrijd heeft een rij: de code (6 tekens, geen 0/O/1/I), wie
-- hem maakte (rood) en wie meedoet (blauw). Alleen die twee mogen het kanaal
-- van de kamer gebruiken (de regels op realtime.messages hieronder).
create table if not exists public.rooms (
    code        text primary key check (code ~ '^[A-HJ-NP-Z2-9]{6}$'),
    host        uuid not null default auth.uid() references public.profiles (id) on delete cascade,
    guest       uuid references public.profiles (id) on delete cascade,
    created_at  timestamptz not null default now(),
    check (guest is null or guest <> host)
);

alter table public.rooms enable row level security;

drop policy if exists "see own rooms" on public.rooms;
create policy "see own rooms" on public.rooms
    for select to authenticated
    using (auth.uid() in (host, guest));

-- een kamer maken: altijd met jezelf als host; wie je uitdaagt moet een vriend zijn
drop policy if exists "make a room" on public.rooms;
create policy "make a room" on public.rooms
    for insert to authenticated
    with check (
        host = auth.uid()
        and (guest is null or exists (
            select 1 from public.friendships f
            where f.status = 'accepted'
              and least(f.requester, f.addressee) = least(host, guest)
              and greatest(f.requester, f.addressee) = greatest(host, guest)))
    );

drop policy if exists "close own room" on public.rooms;
create policy "close own room" on public.rooms
    for delete to authenticated
    using (host = auth.uid());

revoke all on public.rooms from anon, authenticated;
grant select, delete on public.rooms to authenticated;
grant insert (code, guest) on public.rooms to authenticated;

-- meedoen met een code: zet jou als gast in de kamer (als die nog vrij is) en
-- geeft terug wie de host is. Oude kamers (6 uur) worden meteen opgeruimd.
create or replace function public.pr_join_room(p_code text)
returns uuid
language plpgsql
security definer
set search_path = public
as $$
declare
    r public.rooms;
begin
    if auth.uid() is null then raise exception 'pr_not_logged_in'; end if;
    delete from public.rooms where created_at < now() - interval '6 hours';
    select * into r from public.rooms where code = upper(p_code) for update;
    if not found then raise exception 'pr_no_room'; end if;
    if r.host = auth.uid() then raise exception 'pr_own_room'; end if;
    if r.guest is not null and r.guest <> auth.uid() then raise exception 'pr_room_full'; end if;
    update public.rooms set guest = auth.uid() where code = r.code;
    return r.host;
end;
$$;

revoke all on function public.pr_join_room(text) from public, anon;
grant execute on function public.pr_join_room(text) to authenticated;

-- ---------- realtime: alleen ingelogd, kamers alleen voor hun twee spelers ----------
-- (de game gebruikt "private" kanalen; met "Allow public access" uit kan niemand
-- er zonder deze regels in)
drop policy if exists "pr lobby read" on realtime.messages;
create policy "pr lobby read" on realtime.messages
    for select to authenticated
    using (realtime.topic() = 'pr-lobby');

drop policy if exists "pr lobby write" on realtime.messages;
create policy "pr lobby write" on realtime.messages
    for insert to authenticated
    with check (realtime.topic() = 'pr-lobby');

drop policy if exists "pr room read" on realtime.messages;
create policy "pr room read" on realtime.messages
    for select to authenticated
    using (exists (
        select 1 from public.rooms r
        where realtime.topic() = 'pr-room-' || r.code and auth.uid() in (r.host, r.guest)));

drop policy if exists "pr room write" on realtime.messages;
create policy "pr room write" on realtime.messages
    for insert to authenticated
    with check (exists (
        select 1 from public.rooms r
        where realtime.topic() = 'pr-room-' || r.code and auth.uid() in (r.host, r.guest)));

-- ---------- uitslagen: alleen van een echte wedstrijd ----------
-- De thuisspeler mag een uitslag alleen wegschrijven tegen de gast van zijn
-- eigen kamer, en niet vaker dan eens per 45 seconden tegen dezelfde speler.
drop policy if exists "home side records the result" on public.matches;
create policy "home side records the result" on public.matches
    for insert to authenticated
    with check (
        auth.uid() = red
        and exists (select 1 from public.rooms r where r.host = red and r.guest = blue)
    );

revoke insert on public.matches from authenticated;
grant insert (red, blue, score_red, score_blue) on public.matches to authenticated;

create or replace function public.pr_match_limit()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
    if exists (select 1 from public.matches m
               where m.red = new.red and m.blue = new.blue and m.played_at > now() - interval '45 seconds') then
        raise exception 'pr_too_soon';
    end if;
    new.played_at := now();
    return new;
end;
$$;

drop trigger if exists pr_match_limit on public.matches;
create trigger pr_match_limit
    before insert on public.matches
    for each row execute function public.pr_match_limit();
