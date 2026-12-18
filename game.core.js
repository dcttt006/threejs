// =====================================================
// PITCH ROYALE
// Core state/config/navigation bootstrap
// =====================================================

// Cache-bust marker: bump GAME_BUILD on every change so we can verify
// the live site is actually serving the latest game.js. If this string
// doesn't show up in DevTools console after a refresh, the browser /
// GitHub Pages CDN is still serving an older cached copy.
const GAME_BUILD = 'v91-scheidsrechter (2026-11-19)';
console.log(`%c[GAME] build: ${GAME_BUILD}`,
    'background:#16a34a;color:#000;font-weight:bold;padding:3px 8px;border-radius:3px');

// ----------- state -----------
const STATE = {
    screen: 'loading',         // loading | launch | setup | coin | playing | over
    mode: 'duo',               // duo (Hot-Seat) | cpu | online (game.online.js)
    keeperMode: false,         // Alleen keeper: against the computer, you play only your keeper (game.js)
    control: 'one',            // player 1: 'one' plays his star all match, 'any' switches between all four (Opstelling)
    onlineRole: null,          // online: 'host' (red, runs the match) or 'guest' (blue, draws it)
    onlineStadium: null,       // online: the host's stadium id
    onlineElapsed: 0,          // online guest: the host's match clock, in seconds
    p1: { name: 'Speler 1', team: 1 },   // team: 1 = red, 2 = blue
    p2: { name: 'Speler 2', team: 2 },
    callerSide: 'p1',          // who calls heads/tails
    kickoffTeam: 1,
    score1: 0,
    score2: 0,
    gameDuration: 90,          // seconds
    gameStartTime: null,
    inputLocked: true,         // unlocked after kickoff countdown
    scoring: false,            // true during the goal-celebration freeze
    paused: false,             // true while the pause overlay is up
    difficulty: 'medium',      // easy | medium | hard, against the computer
};

// ----------- difficulty against the computer -----------
// Everything the computer does better or worse, in one place. Only the
// computer's side uses it: its field player and its keeper. Your own keeper,
// and both keepers in a two-player match, always play at 'medium'.
//   run         its speed, relative to the medium bot
//   press       how close the ball must be before it goes in for a tackle
//   steal       chance per tick (60 a second) of winning the ball in a duel
//   read        how quickly it follows the ball (0.1 ≈ a 150 ms lag)
//   shootFrom   distance to goal from which it shoots
//   shootChance chance per tick of shooting once in range
//   aim / miss  how far towards a post it aims, and its spread (units)
//   power       its shot strength, as a part of the charge range [min, max]
//   pass        chance per tick of passing to a teammate who is free and further forward
//   sprint      0 = never sprints, 1 = sprints whenever chasing (35% faster, costs stamina)
//   lane        how far a defender stands in the way of a pass to his man (part of the way to the ball)
//   keeper      react: ticks before moving on a shot; lunge: dive speed;
//               dive: extra reach at full stretch; shuffle: positioning speed
// The opponents' outfield players play at the chosen level; your own computer
// teammates play smart (MATE_LEVEL, below).
const LEVEL_STORAGE_KEY = 'pitchRoyale.level';
const LEVELS = {
    easy: {
        label: 'Makkelijk',
        desc: 'Speelt rustig, wint de bal zelden terug en de keeper laat er wat door.',
        run: 0.82, press: 10, steal: 0.012, read: 0.06, pass: 0.006, sprint: 0, lane: 0.06, slide: 0.04,
        shootFrom: 30, shootChance: 0.024, aim: 0.12, miss: 12, power: [0.05, 0.4],
        keeper: { react: 10, lunge: 0.62, dive: 1.5, shuffle: 0.28 },
    },
    medium: {
        label: 'Gemiddeld',
        desc: 'Een eerlijke wedstrijd: zet druk en schiet als hij de kans krijgt.',
        run: 1, press: 16, steal: 0.025, read: 0.10, pass: 0.014, sprint: 0.6, lane: 0.12, slide: 0.08,
        shootFrom: 36, shootChance: 0.04, aim: 0.24, miss: 9, power: [0.15, 0.65],
        keeper: { react: 5, lunge: 0.75, dive: 2.1, shuffle: 0.34 },
    },
    hard: {
        label: 'Moeilijk',
        desc: 'Snel, jaagt op de bal, schiet in de hoeken en de keeper houdt veel.',
        run: 1.07, press: 24, steal: 0.045, read: 0.17, pass: 0.024, sprint: 1, lane: 0.18, slide: 0.12,
        shootFrom: 40, shootChance: 0.06, aim: 0.36, miss: 5, power: [0.4, 0.95],
        keeper: { react: 4, lunge: 0.85, dive: 2.6, shuffle: 0.38 },
    },
};
try {
    const saved = localStorage.getItem(LEVEL_STORAGE_KEY);
    if (LEVELS[saved]) STATE.difficulty = saved;
} catch (_) {}
// Opstelling, Besturing: 1 speler (your star, all match) or Any (all of them)
const CONTROL_STORAGE_KEY = 'pitch-royale-control';
try { if (localStorage.getItem(CONTROL_STORAGE_KEY) === 'any') STATE.control = 'any'; } catch (_) {}
function setControl(id) {
    STATE.control = id === 'any' ? 'any' : 'one';
    try { localStorage.setItem(CONTROL_STORAGE_KEY, STATE.control); } catch (_) {}
}
function getLevel() { return LEVELS[STATE.difficulty] || LEVELS.medium; }
// the level the computer's outfield players play at: the chosen one against
// the computer, medium for the computer teammates in a two-player match
function aiLevel() { return STATE.mode === 'cpu' ? getLevel() : LEVELS.medium; }
// Against the computer you play one player and the computer plays the rest
// of your side: those teammates always play smart, whatever the level of the
// opponents. They read the game quickly, run, press and win the ball like the
// hard level (they hardly ever have the ball long: you take it over).
const MATE_LEVEL = Object.assign({}, LEVELS.hard, { label: 'Teamgenoot', read: 0.25, lane: 0.25 });
// Alleen keeper: the match is about your goal. The other side plays at the
// chosen level but shoots more often and from further out; your four play a
// level below it (easy stays easy), so the ball comes your way often.
const KEEPER_RIVAL = {}, KEEPER_MATE = {};
['easy', 'medium', 'hard'].forEach((id, i, all) => {
    const l = LEVELS[id];
    KEEPER_RIVAL[id] = Object.assign({}, l, { shootChance: l.shootChance * 2.2, shootFrom: l.shootFrom + 10 });
    KEEPER_MATE[id] = LEVELS[all[Math.max(0, i - 1)]];
});
function levelFor(p) {
    if (STATE.mode === 'cpu' && STATE.keeperMode) return (p && p.team === STATE.p1.team ? KEEPER_MATE : KEEPER_RIVAL)[STATE.difficulty] || LEVELS.medium;
    return STATE.mode === 'cpu' && p && p.team === STATE.p1.team ? MATE_LEVEL : aiLevel();
}
function setLevel(id) {
    if (!LEVELS[id]) return;
    STATE.difficulty = id;
    try { localStorage.setItem(LEVEL_STORAGE_KEY, id); } catch (_) {}
}

// ----------- in-game color palette (Stadium Nightfall) -----------
const COLORS = {
    pitch:        0x0e6a3a,
    pitchDark:    0x094f29,
    line:         0xe7e2d2,
    ground:       0x080a14,
    team1:        0xe0203a,    // crimson
    team1Hot:     0xff5b6e,
    team2:        0x1f5dff,    // cobalt
    team2Hot:     0x6da4ff,
    skin:         0xe2c39a,
    keeperBand:   0xf0c14a,
    skyTop:       0x000000,
    skyMid:       0x040406,
    skyBottom:    0x000000,
    fogColor:     0x000000,
};

// ----------- field constants -----------
// The pitch is PITCH_SCALE times the 110 x 70 the game was first tuned on, so
// a player is small next to it, as on a real pitch: it feels big, as in FC
// Mobile, and the camera shows a part of it and goes with the play. The shape
// of the sides, runs and markings are written for 110 x 70 and scaled by it.
const PITCH_SCALE = 1.8;
const FIELD_W = 110 * PITCH_SCALE;
const FIELD_L = 70 * PITCH_SCALE;
const GOAL_W = 22;
const GOAL_H = 10;
const PLAYER_SIZE = 3.4;
const BALL_SIZE = 1.05;

// ----------- stadium catalog -----------
// `pitch` says where the lines of the model's pitch are; see fitStadiumToPitch().
const STADIUMS = [
    {
        id: 'camp-nou',
        name: 'Camp Nou',
        club: 'FC Barcelona',
        city: 'Barcelona',
        // built from nothing by tools/campnou_build.py, as it stands in December 2026 (the works going on,
        // the third tier closed, the compression ring on top, the cranes round it); ?v=: raise it with every new export
        file: 'media/models/stadiums/campnou.glb?v=12',
        capacity: '62.652',
        pitch: { x: 0, z: 0, w: 33.00, l: 21.37, angle: Math.PI, y: 0.02 },
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x4a86d8, 0xc9dff2] },
        // the two 360-degree LED ribbons inside the bowl (game.screen.js)
        screen: 'campnou',
        view: { lookZ: -12 },
    },
    {
        id: 'old-trafford',
        name: 'Old Trafford',
        club: 'Manchester United',
        city: 'Manchester',
        file: 'media/models/stadiums/old_trafford.glb',
        capacity: '74.310',
        pitch: { x: -6.9, z: 13.98, w: 74.45, l: 47.84, angle: 0, y: 8.42 },
    },
    {
        id: 'etihad',
        name: 'Etihad Stadium',
        club: 'Manchester City',
        city: 'Manchester',
        capacity: '53.400',
        // built from its plan by tools/ground_build.py (tools/etihad/plan.py: OSM, what is known of the ground); ?v=: raise it with every new export
        file: 'media/models/stadiums/etihad.glb?v=1',
        pitch: { x: 0.00, z: 0.00, w: 40.76, l: 26.40, angle: Math.PI, y: 0.02 },
        // an afternoon's sun baked into the model, drawn unlit at twice the stored light
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x5b8fd6, 0xcfe0f2] },
        view: { lookZ: -15 },
    },
    {
        id: 'anfield',
        name: 'Anfield',
        club: 'Liverpool FC',
        city: 'Liverpool',
        file: 'media/models/stadiums/anfield_stadium.glb',
        capacity: '61.276',
        // scan of the whole neighbourhood; the stadium is a small part of it
        pitch: { x: 14.53, z: 21.07, w: 65.3, l: 43.9, angle: -0.78, y: 18.39 },
    },
    {
        id: 'emirates',
        name: 'Emirates Stadium',
        club: 'Arsenal',
        city: 'Londen',
        file: 'media/models/stadiums/emirates-stadium (1)/source/untitled.glb',
        capacity: '60.704',
        pitch: { x: 1.17, z: 0.74, w: 107.4, l: 69.8, angle: -1.542, y: 9.08 },
        look: { photo: true, gain: 1.3, sat: 1.0, contrast: 1.04, grassLift: 1, grassLevel: 0.07, grassSat: 1.12 },
    },
    {
        id: 'wanda-metropolitano',
        name: 'Wanda Metropolitano',
        club: 'Atlético Madrid',
        city: 'Madrid',
        file: 'media/models/stadiums/wanda_metropolitano_stadium.glb',
        capacity: '70.460',
        pitch: { x: -4.1, z: -5.5, w: 37, l: 24, angle: 0.305, y: 4.83, own: true },
    },
    {
        id: 'la-bombonera',
        name: 'La Bombonera',
        club: 'Boca Juniors',
        city: 'Buenos Aires',
        file: 'media/models/stadiums/la_bombonera_boca_juniors.glb',
        capacity: '54.000',
        pitch: { x: 29.63, z: -3.8, w: 110.9, l: 67.45, angle: 1.571, y: 9.14 },
    },
    {
        id: 'otkritie-arena',
        name: 'Otkritie Arena',
        club: 'Spartak Moskou',
        city: 'Moskou',
        file: 'media/models/stadiums/otkritie_arena.glb',
        capacity: '45.360',
        // night-time scan: its grass is near black and full of holes
        pitch: { x: 5.2, z: -3.3, w: 54.7, l: 36.4, angle: 1.571, y: 9.76, own: true },
    },
    {
        id: 'home-park',
        name: 'Home Park',
        club: 'Plymouth Argyle',
        city: 'Plymouth',
        file: 'media/models/stadiums/plymouth_argyle_-_home_park.glb',
        capacity: '17.900',
        pitch: { x: -9.33, z: -5.63, w: 82.8, l: 52.95, angle: 1.587, y: 10.99 },
    },
    {
        id: 'cheltenham',
        name: 'Cheltenham Pitch',
        club: 'Cheltenham Town',
        city: 'Cheltenham',
        file: 'media/models/stadiums/cheltenham_football_pitch.glb',
        capacity: '7.066',
        pitch: { x: -8.59, z: 4.97, w: 128.2, l: 81.6, angle: 0.912, y: 4.63 },
    },
    {
        id: 'olympiastadion',
        name: 'Olympiastadion',
        club: 'Hertha BSC',
        city: 'Berlijn',
        file: 'media/models/stadiums/berlin_olympiastadion.glb',
        capacity: '74.475',
        // the pitch lies below street level, inside the athletics track
        pitch: { x: -7.55, z: -2.92, w: 52.7, l: 34.8, angle: -3.121, y: 0.58 },
        // the roof's shadow lies across half the grass in the photos: lifted to the sunlit part
        look: { photo: true, gain: 1.05, sat: 1.0, contrast: 1.04, grassLift: 1, grassLevel: 0.21, grassSat: 1.1, shadowGreen: 1 },
    },
    {
        id: 'jeju',
        name: 'Jeju World Cup Stadium',
        club: 'Jeju SK FC',
        city: 'Seogwipo',
        file: 'media/models/stadiums/jeju_world_cup_stadium.glb',
        capacity: '29.791',
        pitch: { x: -39.64, z: 26.27, w: 54.24, l: 35.08, angle: 2.811, y: 8.09, sink: 8 },
        look: { photo: true, gain: 1.3, sat: 1.0, contrast: 1.04, grassLift: 1, grassLevel: 0.07, grassSat: 1.12 },
    },
    {
        id: 'jordan-hare',
        name: 'Jordan-Hare Stadium',
        club: 'Auburn Tigers',
        city: 'Auburn',
        file: 'media/models/stadiums/jordan_hare_stadium.glb',
        capacity: '88.043',
        // an American football field: no football lines, so our pitch covers it
        pitch: { x: -2.64, z: -2.96, w: 35, l: 21.8, angle: -0.987, y: 7.5, own: true },
        look: { photo: true, gain: 1.5, sat: 1.0, contrast: 1.04 },
    },
    {
        id: 'lotto-park',
        name: 'Lotto Park',
        club: 'RSC Anderlecht',
        city: 'Brussel',
        // ?v=: raise it with every new export, or browsers keep showing the old model
        file: 'media/models/stadiums/lotto_park.glb?v=12',
        capacity: '22.500',
        // our own Blender model; turned so the stand with the three stars is the far one
        pitch: { x: 0, z: 0, w: 98.23, l: 62.51, angle: Math.PI, y: 0.17 },
        // its floodlit night is baked into the model: drawn unlit, at twice the stored light
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1 },
        // the camera aims a little further out, so the big screen in the far corner stays in frame
        view: { lookZ: -8 },
    },
    {
        id: 'jan-breydel',
        name: 'Jan Breydelstadion',
        club: 'Club Brugge · Cercle Brugge',
        city: 'Brugge',
        // built from nothing by tools/jan_breydel_build.py; ?v=: raise it with every new export
        file: 'media/models/stadiums/jan_breydel.glb?v=12',
        capacity: '29.062',
        // measured with the Olympiapark round it (the 'StadiumBackdrop' in the model)
        pitch: { x: 0.00, z: 0.00, w: 43.31, l: 28.05, angle: Math.PI, y: 0.06 },
        // an October afternoon: the low sun baked into the model, drawn unlit
        // at twice the stored light under a day sky (overhead, horizon)
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x3b7dd8, 0xbcd6f0] },
        // the scoreboard in the open south-west corner: adverts, under them the badges, the score and the clock (game.screen.js)
        screen: 'janbreydel',
        view: { lookZ: -10 },
    },
    {
        id: 'joseph-marien',
        name: 'Stade Joseph Marien',
        club: 'Royale Union Saint-Gilloise',
        city: 'Vorst · Brussel',
        // built from nothing by tools/marien_build.py; ?v=: raise it with every new export
        file: 'media/models/stadiums/joseph_marien.glb?v=8',
        capacity: '9.400',
        // measured with the Duden Park and the town round it (the 'StadiumBackdrop' in the model)
        pitch: { x: 0.22, z: -0.23, w: 43.24, l: 28.00, angle: Math.PI, y: 0.05 },
        // a June evening: the low sun baked into the model, drawn unlit at
        // twice the stored light under a day sky (overhead, horizon)
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x3b7dd8, 0xbcd6f0] },
        // the scoreboard over the north-east end (game.screen.js)
        screen: 'marien',
        // Stadion kiezen looks from the park's side; turned round it shows the
        // terrace, the ends and the main stand's roof from the town's side
        rotateY: Math.PI,
        view: { lookZ: -10 },
    },
    {
        id: 'metlife',
        name: 'MetLife Stadium',
        club: 'New York New Jersey',
        city: 'East Rutherford',
        // built from nothing by tools/metlife_build.py; ?v=: raise it with every new export
        file: 'media/models/stadiums/metlife.glb?v=5',
        screen: 'wk',                  // World Cup screens: team colours, flags, the clock on navy
        capacity: '82.500',
        pitch: { x: 0, z: 0, w: 60.19, l: 38.30, angle: Math.PI, y: 0.03 },
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1 },
        // a tall bowl: the camera aims further out, so the big screens over
        // the club band on the far side stay in frame (-17: they sit just under the top, the near touchline still in view)
        view: { lookZ: -17 },
    },
    {
        id: 'sofi',
        name: 'SoFi Stadium',
        club: 'Los Angeles',
        city: 'Inglewood',
        // built from nothing by tools/sofi_build.py ('Los Angeles Stadium' at the World Cup of 2026: OSM, the photos); ?v=: raise it with every new export
        file: 'media/models/stadiums/sofi.glb?v=3',
        screen: 'sofi',                // the Infinity Screen: the match, the score between both flags, the clock, LOS ANGELES
        wk: true,                      // a World Cup stadium: a WK match is played here when it is the chosen one
        capacity: '70.240',
        pitch: { x: 9.04, z: 0.00, w: 37.97, l: 24.59, angle: Math.PI, y: 0.02 },
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x4a8ee0, 0xd2e4f4] },
        // a tall bowl under a high roof: the camera aims further out, as at MetLife
        view: { lookZ: -17 },
    },
    {
        id: 'azteca',
        name: 'Estadio Azteca',
        club: 'Ciudad de México',
        city: 'Mexico-Stad',
        // built from nothing by tools/azteca_build.py ('Estadio Ciudad de México' at the World Cup of 2026: OSM, the photos); ?v=: raise it with every new export
        file: 'media/models/stadiums/azteca.glb?v=1',
        screen: 'azteca',              // a screen at each end: the match, the score in a tall strip on its right
        wk: true,
        capacity: '83.264',
        pitch: { x: 0.00, z: 0.00, w: 40.76, l: 26.40, angle: Math.PI, y: 0.02 },
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x5a8fd8, 0xd8e4f0] },
        view: { lookZ: -17 },
    },
    {
        id: 'levis',
        name: "Levi's Stadium",
        club: 'San Francisco Bay Area',
        city: 'Santa Clara',
        // built from nothing by tools/levis_build.py ('San Francisco Bay Area Stadium' at the World Cup of 2026: OSM's parts, the photos); ?v=: raise it with every new export
        file: 'media/models/stadiums/levis.glb?v=1',
        screen: 'levis',               // a board at each end: the score in the first team's colour either side of the match
        wk: true,
        capacity: '68.500',
        pitch: { x: 0.00, z: 0.00, w: 40.76, l: 26.40, angle: Math.PI, y: 0.02 },
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x4f8be0, 0xd6e6f6] },
        view: { lookZ: -14 },
    },
    {
        id: 'akron',
        name: 'Estadio Akron',
        club: 'Guadalajara',
        city: 'Zapopan',
        // built from nothing by tools/akron_build.py ('Estadio Guadalajara' at the World Cup of 2026: OSM, the free photos on Commons); ?v=: raise it with every new export
        file: 'media/models/stadiums/akron.glb?v=1',
        screen: 'akron',               // a screen at each end: each team's panel either side of the match
        wk: true,
        capacity: '49.850',
        pitch: { x: 0.00, z: 0.00, w: 40.76, l: 26.40, angle: Math.PI, y: 0.02 },
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x5a90dc, 0xd8e6f4] },
        view: { lookZ: -15 },
    },
    {
        id: 'bbva',
        name: 'Estadio BBVA',
        club: 'Monterrey',
        city: 'Guadalupe',
        // built from nothing by tools/bbva_build.py ('Estadio Monterrey' at the World Cup of 2026: OSM, the free photos on Commons); ?v=: raise it with every new export
        file: 'media/models/stadiums/bbva.glb?v=1',
        screen: 'bbva',                // a screen at two corners: the match, the score in a tall strip on its right
        wk: true,
        capacity: '53.500',
        pitch: { x: 0.00, z: 0.00, w: 40.76, l: 26.40, angle: Math.PI, y: 0.02 },
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x5b92dc, 0xd8e6f2] },
        view: { lookZ: -15 },
    },
    {
        id: 'att',
        name: 'AT&T Stadium',
        club: 'Dallas',
        city: 'Arlington',
        // built from nothing by tools/att_build.py ('Dallas Stadium' at the World Cup of 2026: OSM, the free photos on Commons); ?v=: raise it with every new export
        file: 'media/models/stadiums/att.glb?v=1',
        screen: 'att',                 // the board over the middle: the match, the score in a ribbon under it
        wk: true,
        capacity: '80.000',
        // y: the model's lowest point is a steel leg 3.4 m under the street, so the grass stands 1.31 over it in rough-fit units
        pitch: { x: 0.00, z: 0.00, w: 40.76, l: 26.40, angle: Math.PI, y: 1.31 },
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x5b92dc, 0xd8e6f2] },
        view: { lookZ: -15 },
    },
    {
        id: 'gillette',
        name: 'Gillette Stadium',
        club: 'New England',
        city: 'Foxborough',
        // built from nothing by tools/gillette_build.py ('Boston Stadium' at the World Cup of 2026: OSM, the free photos on Commons); ?v=: raise it with every new export
        file: 'media/models/stadiums/gillette.glb?v=1',
        screen: 'gillette',            // the end screens: flags, the match and the score strip, as at the World Cup there
        wk: true,
        capacity: '65.878',
        pitch: { x: 0.00, z: 0.00, w: 40.76, l: 26.40, angle: Math.PI, y: 0.02 },
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x5b92dc, 0xd8e6f2] },
        view: { lookZ: -15 },
    },
    {
        id: 'bmo',
        name: 'BMO Field',
        club: 'Toronto FC',
        city: 'Toronto',
        // built from nothing by tools/bmo_build.py ('Toronto Stadium' at the World Cup of 2026, with its temporary seats: OSM, the free photos on Commons); ?v=: raise it with every new export
        file: 'media/models/stadiums/bmo.glb?v=1',
        screen: 'bmo',                 // the four corner screens: the match over the flags and score in Toronto's maroon
        wk: true,
        capacity: '45.000',
        pitch: { x: 0.00, z: 0.00, w: 40.76, l: 26.40, angle: Math.PI, y: 0.02 },
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x5b92dc, 0xd8e6f2] },
        view: { lookZ: -15 },
    },
    {
        id: 'mbs',
        name: 'Mercedes-Benz Stadium',
        club: 'Atlanta',
        city: 'Atlanta',
        // built from nothing by tools/mbs_build.py ('Atlanta Stadium' at the World Cup of 2026: OSM, the free photos on Commons); ?v=: raise it with every new export
        file: 'media/models/stadiums/mbs.glb?v=1',
        screen: 'mbs',                 // the Halo round the oculus: the match between the teams' flags and scores
        wk: true,
        capacity: '71.000',
        pitch: { x: 0.00, z: 0.00, w: 40.76, l: 26.40, angle: Math.PI, y: 0.02 },
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x5b92dc, 0xd8e6f2] },
        view: { lookZ: -15 },
    },
    {
        id: 'bcplace',
        name: 'BC Place',
        club: 'Vancouver',
        city: 'Vancouver',
        // built from nothing by tools/bcplace_build.py ('BC Place Vancouver' at the World Cup of 2026: OSM, the free photos on Commons); ?v=: raise it with every new export
        file: 'media/models/stadiums/bcplace.glb?v=2',
        screen: 'bcplace',             // the four-sided board under the hub: the match, the World Cup's maroon panel on the short sides
        wk: true,
        capacity: '54.500',
        pitch: { x: 0.00, z: 0.00, w: 40.76, l: 26.40, angle: Math.PI, y: 0.02 },
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x5b92dc, 0xd8e6f2] },
        view: { lookZ: -15 },
    },
    {
        id: 'lincoln',
        name: 'Lincoln Financial Field',
        club: 'Philadelphia',
        city: 'Philadelphia',
        // built from nothing by tools/lincoln_build.py ('Philadelphia Stadium' at the World Cup of 2026: OSM, the free photos on Commons); ?v=: raise it with every new export
        file: 'media/models/stadiums/lincoln.glb?v=1',
        screen: 'lincoln',             // a board at each end: the teams in their colours with flag and score, the match between them
        wk: true,
        capacity: '69.879',
        pitch: { x: 0.00, z: 0.00, w: 40.76, l: 26.40, angle: Math.PI, y: 0.06 },
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x5b92dc, 0xd8e6f2] },
        view: { lookZ: -15 },
    },
    {
        id: 'nrg',
        name: 'NRG Stadium',
        club: 'Houston',
        city: 'Houston',
        // built from nothing by tools/nrg_build.py ('Houston Stadium' at the World Cup of 2026: OSM, the free photos on Commons); ?v=: raise it with every new export
        file: 'media/models/stadiums/nrg.glb?v=1',
        screen: 'nrg',                 // a board at each end: the World Cup's panels, the match, the score in the teams' colours
        wk: true,
        capacity: '72.220',
        pitch: { x: 0.00, z: 0.00, w: 40.76, l: 26.40, angle: Math.PI, y: 0.02 },
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x5b92dc, 0xd8e6f2] },
        view: { lookZ: -15 },
    },
    {
        id: 'arrowhead',
        name: 'Arrowhead Stadium',
        club: 'Kansas City',
        city: 'Kansas City',
        // built from nothing by tools/arrowhead_build.py ('Kansas City Stadium' at the World Cup of 2026: OSM, the free photos on Commons); ?v=: raise it with every new export
        file: 'media/models/stadiums/arrowhead.glb?v=2',
        screen: 'arrowhead',           // the two oval boards: each team's flag and score in the oval's ends, the match between
        wk: true,
        capacity: '71.958',
        pitch: { x: 0.00, z: 0.00, w: 40.76, l: 26.40, angle: Math.PI, y: 0.02 },
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x5c92d8, 0xd6e2ee] },
        view: { lookZ: -15 },
    },
    {
        id: 'hardrock',
        name: 'Hard Rock Stadium',
        club: 'Miami',
        city: 'Miami Gardens',
        // built from nothing by tools/hardrock_build.py ('Miami Stadium' at the World Cup of 2026: OSM, the free photos on Commons); ?v=: raise it with every new export
        file: 'media/models/stadiums/hardrock.glb?v=1',
        screen: 'hardrock',            // the four corner boards: each team's flag and score either side of the match
        wk: true,
        capacity: '65.326',
        pitch: { x: 0.00, z: 0.00, w: 40.76, l: 26.40, angle: Math.PI, y: 0.02 },
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x6a9ad8, 0xdce6ee] },
        view: { lookZ: -15 },
    },
    {
        id: 'lumen',
        name: 'Lumen Field',
        club: 'Seattle',
        city: 'Seattle',
        // built from nothing by tools/lumen_build.py ('Seattle Stadium' at the World Cup of 2026: OSM, the free photos on Commons); ?v=: raise it with every new export
        file: 'media/models/stadiums/lumen.glb?v=3',
        screen: 'lumen',               // the tower's World Cup board, the corner screens, the south board with each team's panel
        wk: true,
        capacity: '68.740',
        pitch: { x: 0.00, z: 0.00, w: 40.76, l: 26.40, angle: Math.PI, y: 0.02 },
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x5f93d6, 0xd6e2ee] },
        view: { lookZ: -15 },
    },
    {
        id: 'de-kuip',
        name: 'De Kuip',
        club: 'Feyenoord',
        city: 'Rotterdam',
        // built from nothing by tools/dekuip_build.py (OSM, the photos on Commons); ?v=: raise it with every new export
        file: 'media/models/stadiums/de_kuip.glb?v=8',
        capacity: '47.500',
        pitch: { x: 0.00, z: 0.00, w: 43.31, l: 28.05, angle: Math.PI, y: 0.13 },
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x5b8fd6, 0xcfe0f2] },
        // the long red scoreboard, in the band behind both goals: Feyenoord's
        // crest, the score, Ajax's crest (the photo of Feyenoord - Ajax)
        screen: 'kuip',
        screenLogo: 'img/feyelogo.png',
        nets: ['#d8141c', '#ffffff'],     // the nets: red on the left, white on the right, at both goals
        view: { lookZ: -12 },
    },
    {
        id: 'parc-des-princes',
        name: 'Parc des Princes',
        club: 'Paris Saint-Germain',
        city: 'Parijs',
        // built from nothing by tools/parc_build.py (the 1968 drawings, OSM, the photos); ?v=: raise it with every new export
        file: 'media/models/stadiums/parc_des_princes.glb?v=3',
        capacity: '47.929',
        pitch: { x: 0.00, z: 0.00, w: 43.31, l: 28.05, angle: Math.PI, y: 0.02 },
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x5b8fd6, 0xcfe0f2] },
        // the giant screens in the far corners: the match as on television with the score at its top left, the PURNELL clock board under each
        screen: 'parc',
        screenLogo: 'img/psglogo.svg',
        view: { lookZ: -12 },
    },
    {
        id: 'moulay-abdellah',
        name: 'Prince Moulay Abdellah Stadium',
        club: 'Marokko',
        city: 'Rabat',
        // built from nothing by tools/rabat_build.py (OSM, the photos, Populous); ?v=: raise it with every new export
        file: 'media/models/stadiums/moulay_abdellah.glb?v=3',
        capacity: '68.700',
        pitch: { x: 0.00, z: 0.00, w: 43.31, l: 28.05, angle: Math.PI, y: 0.02 },
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x5b8fd6, 0xcfe0f2] },
        // both screens, the LED ring under the roof and the ribbons (game.screen.js)
        screen: 'rabat',
        view: { lookZ: -14 },
    },
    {
        id: 'monumental-guayaquil',
        name: 'Estadio Monumental Banco Pichincha',
        club: 'Barcelona SC',
        city: 'Guayaquil',
        // built from nothing by tools/monumental_build.py (OSM, the photos); ?v=: raise it with every new export
        file: 'media/models/stadiums/monumental_guayaquil.glb?v=2',
        capacity: '57.267',
        pitch: { x: 0.00, z: 0.00, w: 43.31, l: 28.05, angle: Math.PI, y: 0.02 },
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x4a86d8, 0xc9dff2] },
        // the board over the north's stand: score, clock and the match as on television
        screen: 'pichincha',
        view: { lookZ: -12 },
    },
    {
        id: 'nacional-lima',
        name: 'Estadio Nacional',
        club: 'Peru',
        city: 'Lima',
        // built from nothing by tools/nacional_build.py (OSM, the photos, the 2009 sections); ?v=: raise it with every new export
        file: 'media/models/stadiums/nacional_lima.glb?v=2',
        capacity: '43.781',
        pitch: { x: 0.00, z: 0.00, w: 43.31, l: 28.05, angle: Math.PI, y: 0.02 },
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x5b8fd6, 0xcfe0f2] },
        // the two screens under the roof: flags, score and clock
        screen: 'nacional',
        view: { lookZ: -12 },
    },
    {
        id: 'philips-stadion',
        name: 'Philips Stadion',
        club: 'PSV',
        city: 'Eindhoven',
        // built from nothing by tools/philips_build.py; ?v=: raise it with every new export
        file: 'media/models/stadiums/philips_stadion.glb?v=4',
        capacity: '35.119',
        // measured with Philipsdorp, the railway and the town round it (the 'StadiumBackdrop' in the model)
        pitch: { x: 0.00, z: 0.00, w: 43.31, l: 28.05, angle: Math.PI, y: 0.05 },
        // a June afternoon: the sun behind the main stand baked into the
        // model, drawn unlit at twice the stored light under a day sky (overhead, horizon)
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x3b7dd8, 0xbcd6f0] },
        // the four LED screens at the ends of both long stands (game.screen.js)
        screen: 'philips',
        view: { lookZ: -12 },
    },
    {
        id: 'allianz-arena',
        name: 'Allianz Arena',
        club: 'FC Bayern München',
        city: 'München',
        // built from its plan by tools/ground_build.py (tools/allianz/plan.py: OSM, the operator's figures, the free photos on Commons); ?v=: raise it with every new export
        file: 'media/models/stadiums/allianz.glb?v=3',
        capacity: '75.024',
        pitch: { x: 0.00, z: 0.00, w: 40.76, l: 26.40, angle: Math.PI, y: 0.02 },
        // a May afternoon baked into the model, drawn unlit at twice the stored light
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x5b8fd6, 0xcfe0f2] },
        // the two video walls under the roof over the goals: FC Bayern's red, the crest (game.screen.js)
        screen: 'allianz',
        view: { lookZ: -15 },
    },
    {
        id: 'stamford-bridge',
        name: 'Stamford Bridge',
        club: 'Chelsea',
        city: 'Londen',
        // built from its plan by tools/ground_build.py (tools/stamford/plan.py: OSM, an aerial picture, the free photos on Commons); ?v=: raise it with every new export
        file: 'media/models/stadiums/stamford.glb?v=1',
        capacity: '40.173',
        pitch: { x: 0.00, z: 0.00, w: 40.76, l: 26.40, angle: Math.PI, y: 0.02 },
        // an afternoon baked into the model, drawn unlit at twice the stored light
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x5b8fd6, 0xcfe0f2] },
        // the screens over two corners: the blue panel with the clock, the badges and the score, beside it the picture (game.screen.js)
        screen: 'stamford',
        view: { lookZ: -15 },
    },
    {
        id: 'tottenham',
        name: 'Tottenham Hotspur Stadium',
        club: 'Tottenham Hotspur',
        city: 'Londen',
        // built from its plan by tools/ground_build.py (tools/spurs/plan.py: OSM, an aerial picture, the free photos on Commons); ?v=: raise it with every new export
        file: 'media/models/stadiums/spurs.glb?v=1',
        capacity: '62.850',
        pitch: { x: 0.00, z: 0.00, w: 40.76, l: 26.40, angle: Math.PI, y: 0.02 },
        // an afternoon baked into the model, drawn unlit at twice the stored light
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x5b8fd6, 0xcfe0f2] },
        // the four corner screens: the dark panel with the clock, the badges and the score, beside it the picture (game.screen.js)
        screen: 'spurs',
        view: { lookZ: -15 },
    },
    {
        id: 'san-siro',
        name: 'San Siro',
        club: 'AC Milan · Inter',
        city: 'Milaan',
        // built from its plan by tools/ground_build.py (tools/sansiro/plan.py: OSM, an aerial picture, the free photos on Commons); ?v=: raise it with every new export
        file: 'media/models/stadiums/sansiro.glb?v=1',
        capacity: '75.817',
        pitch: { x: 0.00, z: 0.00, w: 40.76, l: 26.40, angle: Math.PI, y: 0.02 },
        // an afternoon baked into the model, drawn unlit at twice the stored light
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x5b8fd6, 0xcfe0f2] },
        // the screens hung under the roof over both sides (game.screen.js)
        screen: 'sansiro',
        view: { lookZ: -15 },
    },
    {
        id: 'galgenwaard',
        name: 'Stadion Galgenwaard',
        club: 'FC Utrecht',
        city: 'Utrecht',
        // built from its plan by tools/ground_build.py (tools/galgenwaard/plan.py: OSM, an aerial picture, the free photos on Commons); ?v=: raise it with every new export
        file: 'media/models/stadiums/galgenwaard.glb?v=1',
        capacity: '23.750',
        pitch: { x: 0.00, z: 0.00, w: 40.76, l: 26.40, angle: Math.PI, y: 0.02 },
        // an afternoon baked into the model, drawn unlit at twice the stored light
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x5b8fd6, 0xcfe0f2] },
        // the screens under the roofs of both ends: the red panel with the clock, the badges and the score (game.screen.js)
        screen: 'galgenwaard',
        view: { lookZ: -15 },
    },
    {
        id: 'juventus-stadium',
        name: 'Allianz Stadium',
        club: 'Juventus',
        city: 'Turijn',
        // built from its plan by tools/ground_build.py (tools/juventus/plan.py: OSM, an aerial picture, the free photos on Commons); ?v=: raise it with every new export
        file: 'media/models/stadiums/juventus.glb?v=1',
        capacity: '41.507',
        pitch: { x: 0.00, z: 0.00, w: 40.76, l: 26.40, angle: Math.PI, y: 0.02 },
        // an afternoon baked into the model, drawn unlit at twice the stored light
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x5b8fd6, 0xcfe0f2] },
        // the screens under the roof over both goals: the black panel with the clock, the badges and the score, beside it the picture (game.screen.js)
        screen: 'juventus',
        view: { lookZ: -15 },
    },
    {
        id: 'stayen',
        name: 'Stayen',
        club: 'STVV',
        city: 'Sint-Truiden',
        // built from its plan by tools/ground_build.py (tools/stayen/plan.py: OSM, an aerial picture, the free photos on Commons); ?v=: raise it with every new export
        file: 'media/models/stadiums/stayen.glb?v=1',
        capacity: '14.600',
        pitch: { x: 0.00, z: 0.00, w: 40.76, l: 26.40, angle: Math.PI, y: 0.02 },
        // an afternoon baked into the model, drawn unlit at twice the stored light
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x5b8fd6, 0xcfe0f2] },
        // the screen on the south stand: the blue panel with the clock, the badges and the score, beside it the picture (game.screen.js)
        screen: 'stayen',
        view: { lookZ: -15 },
    },
    {
        id: 'euroborg',
        name: 'Euroborg',
        club: 'FC Groningen',
        city: 'Groningen',
        // built from its plan by tools/ground_build.py (tools/euroborg/plan.py: OSM, an aerial picture, the free photos on Commons); ?v=: raise it with every new export
        file: 'media/models/stadiums/euroborg.glb?v=1',
        capacity: '22.550',
        pitch: { x: 0.00, z: 0.00, w: 40.76, l: 26.40, angle: Math.PI, y: 0.02 },
        // an afternoon baked into the model, drawn unlit at twice the stored light
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x5b8fd6, 0xcfe0f2] },
        // the screens under the roof in two corners: the green panel with the clock, the badges and the score, beside it the picture (game.screen.js)
        screen: 'euroborg',
        view: { lookZ: -15 },
    },
    {
        id: 'signal-iduna-park',
        name: 'Signal Iduna Park',
        club: 'Borussia Dortmund',
        city: 'Dortmund',
        // built from its plan by tools/ground_build.py (tools/dortmund/plan.py: OSM, an aerial picture, the free photos on Commons); ?v=: raise it with every new export
        file: 'media/models/stadiums/dortmund.glb?v=1',
        capacity: '81.365',
        pitch: { x: 0.00, z: 0.00, w: 40.76, l: 26.40, angle: Math.PI, y: 0.02 },
        // an afternoon baked into the model, drawn unlit at twice the stored light
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x5b8fd6, 0xcfe0f2] },
        // the screens in the four open corners: the black panel with the clock, the badges and the score, beside it the picture (game.screen.js)
        screen: 'dortmund',
        view: { lookZ: -15 },
    },
    {
        id: 'estadio-da-luz',
        name: 'Estádio da Luz',
        club: 'Benfica',
        city: 'Lissabon',
        // built from its plan by tools/ground_build.py (tools/luz/plan.py: OSM, an aerial picture, the free photos on Commons); ?v=: raise it with every new export
        file: 'media/models/stadiums/luz.glb?v=1',
        capacity: '68.100',
        pitch: { x: 0.00, z: 0.00, w: 40.76, l: 26.40, angle: Math.PI, y: 0.02 },
        // an afternoon baked into the model, drawn unlit at twice the stored light
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x5b8fd6, 0xcfe0f2] },
        // the screens under the roof in two opposite corners: the red panel with the clock, the badges and the score, beside it the picture (game.screen.js)
        screen: 'luz',
        view: { lookZ: -15 },
    },
    {
        id: 'neo-quimica-arena',
        name: 'Neo Química Arena',
        club: 'Corinthians',
        city: 'São Paulo',
        // built from its plan by tools/ground_build.py (tools/corinthians/plan.py: OSM, an aerial picture, the free photos on Commons); ?v=: raise it with every new export
        file: 'media/models/stadiums/corinthians.glb?v=1',
        capacity: '49.205',
        pitch: { x: 0.00, z: 0.00, w: 40.76, l: 26.40, angle: Math.PI, y: 0.02 },
        // an afternoon baked into the model, drawn unlit at twice the stored light
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x5b8fd6, 0xcfe0f2] },
        // the wide screen behind each end, four times as wide as high: the score, the picture, the club's words (game.screen.js)
        screen: 'corinthians',
        view: { lookZ: -15 },
    },
    {
        id: 'maracana',
        name: 'Maracanã',
        club: 'Flamengo · Fluminense',
        city: 'Rio de Janeiro',
        // built from its plan by tools/ground_build.py (tools/maracana/plan.py: OSM, an aerial picture, the builders' figures, the free photos on Commons); ?v=: raise it with every new export
        file: 'media/models/stadiums/maracana.glb?v=2',
        capacity: '78.838',
        pitch: { x: 0.00, z: 0.00, w: 40.76, l: 26.40, angle: Math.PI, y: 0.02 },
        // a winter afternoon baked into the model, drawn unlit at twice the stored light
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x4f8fe0, 0xcfe2f4] },
        // the four screens hung under the roof over the corners: the picture, the score in a bar on top, the clock bottom right (game.screen.js)
        screen: 'maracana',
        view: { lookZ: -15 },
    },
    {
        id: 'monumental-river',
        name: 'Mâs Monumental',
        club: 'River Plate',
        city: 'Buenos Aires',
        // built from its plan by tools/ground_build.py (tools/river/plan.py: OSM, an aerial picture after the works of 2020-2024, the club's figures and photos); ?v=: raise it with every new export
        file: 'media/models/stadiums/river.glb?v=2',
        capacity: '85.018',
        pitch: { x: 0.00, z: 0.00, w: 40.76, l: 26.40, angle: Math.PI, y: 0.02 },
        // an afternoon baked into the model, drawn unlit at twice the stored light
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x5b8fd6, 0xcfe0f2] },
        // the screen on the Sívori end: the club's red panel with the clock, the crests and the score, beside it the picture (game.screen.js)
        screen: 'river',
        view: { lookZ: -15 },
    },
    {
        id: 'ado-den-haag-stadion',
        name: 'ADO Den Haag Stadion',
        club: 'ADO Den Haag',
        city: 'Den Haag',
        // built from nothing by tools/ado_build.py (OSM, the photos, the aerial picture); ?v=: raise it with every new export
        file: 'media/models/stadiums/ado.glb?v=1',
        capacity: '15.000',
        pitch: { x: 0, z: 0, w: 33.00, l: 21.37, angle: Math.PI, y: 0.06 },
        // a spring afternoon baked into the model, drawn unlit at twice the stored light under a Dutch sky
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x5f97dc, 0xd4e2ee] },
        // the two screens under the roof in the corners (game.screen.js)
        screen: 'ado',
        view: { lookZ: -12 },
    },
    {
        id: 'centenario',
        name: 'Estadio Centenario',
        club: 'Uruguay · Peñarol · Nacional',
        city: 'Montevideo',
        // built from nothing by tools/centenario_build.py; ?v=: raise it with every new export
        file: 'media/models/stadiums/centenario.glb?v=2',
        capacity: '60.235',
        // measured with Parque Batlle and the Hospital de Clínicas round it (the 'StadiumBackdrop' in the model)
        pitch: { x: -1.05, z: -7.52, w: 40.84, l: 26.45, angle: Math.PI, y: 0.02 },
        // an autumn afternoon: the low sun behind the América baked into the
        // model, drawn unlit at twice the stored light under a day sky (overhead, horizon)
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x3b7dd8, 0xbcd6f0] },
        // the LED screen on its table over the Colombes (game.screen.js)
        screen: 'centenario',
        view: { lookZ: -12 },
    },
    {
        id: 'el-campin',
        name: 'El Campín',
        club: 'Millonarios · Santa Fe',
        city: 'Bogotá',
        // built from nothing by tools/campin_build.py; ?v=: raise it with every new export
        file: 'media/models/stadiums/el_campin.glb?v=2',
        capacity: '39.512',
        // measured with the brick town and the hills round it (the 'StadiumBackdrop' in the model)
        pitch: { x: 0.00, z: 0.00, w: 43.31, l: 28.05, angle: Math.PI, y: 0.06 },
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x4a86d8, 0xc4dbef] },
        // the LED screen on the north end's roof: both teams' colours, score and clock
        screen: 'campin',
        view: { lookZ: -12 },
    },
    {
        id: 'metropolitano-barranquilla',
        name: 'Estadio Metropolitano Roberto Meléndez',
        club: 'Junior',
        city: 'Barranquilla',
        // built from nothing by tools/metropolitano_build.py (as rebuilt for the Sudamericana's final of 2026: OSM, the photos); ?v=: raise it with every new export
        file: 'media/models/stadiums/metropolitano.glb?v=1',
        capacity: '65.000',
        pitch: { x: 0.00, z: 0.00, w: 43.31, l: 28.05, angle: Math.PI, y: 0.02 },
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x3f86e0, 0xcfe4f6] },
        // the two screens at the ends under the ribbon: both teams, the clock, Junior's crest, the match
        screen: 'metropolitano',
        view: { lookZ: -12 },
    },
    {
        id: 'atanasio-girardot',
        name: 'Estadio Atanasio Girardot',
        club: 'Atlético Nacional · Independiente Medellín',
        city: 'Medellín',
        // built from nothing by tools/atanasio_build.py, as it stands in December 2026 (the Occidental's roof
        // taken down in October, its bare beams left; OSM, the photos); ?v=: raise it with every new export
        file: 'media/models/stadiums/atanasio.glb?v=3',
        capacity: '40.943',
        pitch: { x: 0, z: 0, w: 33.00, l: 21.37, angle: Math.PI, y: 0.05 },
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x5a8fd0, 0xd0dde8] },
        // the wide screen on its mast behind the Gol Norte: Nacional against Medellín
        screen: 'atanasio',
        view: { lookZ: -12 },
    },
    {
        id: 'pascual-guerrero',
        name: 'Estadio Olímpico Pascual Guerrero',
        club: 'América de Cali',
        city: 'Cali',
        // built from nothing by tools/pascual_build.py (OSM, the photos of 2016-2026); ?v=: raise it with every new export
        file: 'media/models/stadiums/pascual.glb?v=3',
        capacity: '38.588',
        pitch: { x: 0, z: 0, w: 33.00, l: 21.37, angle: Math.PI, y: 0.03 },
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x4a86d8, 0xc9dff2] },
        // the screen under the arches at the north end: América against Deportivo Cali
        screen: 'pascual',
        view: { lookZ: -12 },
    },
    {
        id: 'estadio-deportivo-cali',
        name: 'Estadio Deportivo Cali',
        club: 'Deportivo Cali',
        city: 'Palmira',
        // built from nothing by tools/palmaseca_build.py (OSM, the photos, the aerial picture); ?v=: raise it with every new export
        file: 'media/models/stadiums/palmaseca.glb?v=19',
        capacity: '42.000',
        pitch: { x: 0, z: 0, w: 33.00, l: 21.37, angle: Math.PI, y: 0.02 },
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x4f8be0, 0xd6e6f6] },
        // the white-framed screen on the north end: Deportivo Cali against América
        screen: 'palmaseca',
        view: { lookZ: -12 },
    },
    {
        id: 'johan-cruijff-arena',
        name: 'Johan Cruijff ArenA',
        club: 'AFC Ajax',
        city: 'Amsterdam',
        // built from nothing by tools/arena_build.py; ?v=: raise it with every new export
        file: 'media/models/stadiums/johan_cruijff_arena.glb?v=16',
        capacity: '55.865',
        // measured with the deck, the railway and the offices of Zuidoost round it (the 'StadiumBackdrop' in the model)
        pitch: { x: 0.00, z: 0.00, w: 43.31, l: 28.05, angle: Math.PI, y: 3.92 },
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x5b8fd6, 0xcfe0f2] },
        // the two screens hanging at the ends of the roof's opening: the clock,
        // the score and a badge per team, the home side with the Ajax logo (img/logo3.png)
        screen: 'arena',
        screenLogo: 'img/logo3.png',
        hangOverPitch: true,          // the screens hang over the pitch: not cut away (dressStadium)
        netMesh: 0.16, netPoles: true, // box nets with fine white mesh, black poles at the back corners (the photos)
        view: { lookZ: -12 },
    },
    {
        id: 'montjuic',
        name: 'Estadi Olímpic Lluís Companys',
        club: 'FC Barcelona',
        city: 'Barcelona',
        // built from nothing by tools/montjuic_build.py; ?v=: raise it with every new export
        file: 'media/models/stadiums/montjuic.glb?v=6',
        capacity: '55.926',
        // measured with the Montjuïc hill behind the east stand (the 'StadiumBackdrop' in the model)
        pitch: { x: 8.80, z: -29.33, w: 61.60, l: 39.89, angle: Math.PI, y: 0.03 },
        // the afternoon sun is baked into the model: drawn unlit, at twice the
        // stored light, under a day sky (overhead, horizon) instead of the night
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1, sky: [0x3b7dd8, 0xbcd6f0] },
        // the two screens over the south curve: the clock, the score (game.screen.js)
        screen: 'montjuic',
        view: { lookZ: -12 },
    },
    {
        id: 'bernabeu',
        name: 'Santiago Bernabéu',
        club: 'Real Madrid',
        city: 'Madrid',
        // built from nothing by tools/bernabeu_build.py; ?v=: raise it with every new export
        file: 'media/models/stadiums/bernabeu.glb?v=10',
        capacity: '78.297',
        pitch: { x: 0, z: 0, w: 33.00, l: 21.37, angle: Math.PI, y: 0 },
        look: { photo: true, baked: true, gain: 2, sat: 1, contrast: 1 },
        // the 360-degree screen round under the roof (game.screen.js)
        screen: 'bernabeu',
        // the retractable roof: the model has it open and closed, Stadion kiezen picks (stadiumRoofClosed)
        roof: true,
        view: { lookZ: -12 },
    },
];

// The competitions in Stadion kiezen: first you pick one, then one of its
// stadiums. A stadium that is in none of them shows up under 'Overig'.
const LEAGUES = [
    { id: 'laliga',     name: 'La Liga',          land: 'Spanje',           flag: 'es',     stadiums: ['bernabeu', 'camp-nou', 'montjuic', 'wanda-metropolitano'] },
    { id: 'premier',    name: 'Premier League',   land: 'Engeland',         flag: 'gb-eng', stadiums: ['old-trafford', 'anfield', 'emirates', 'etihad', 'stamford-bridge', 'tottenham'] },
    { id: 'eredivisie', name: 'Eredivisie',       land: 'Nederland',        flag: 'nl',     stadiums: ['johan-cruijff-arena', 'de-kuip', 'philips-stadion', 'galgenwaard', 'euroborg', 'ado-den-haag-stadion'] },
    { id: 'proleague',  name: 'Pro League',       land: 'België',           flag: 'be',     stadiums: ['lotto-park', 'jan-breydel', 'joseph-marien', 'stayen'] },
    { id: 'efl',        name: 'EFL',              land: 'Engeland',         flag: 'gb-eng', stadiums: ['home-park', 'cheltenham'] },
    { id: 'ligue1',     name: 'Ligue 1',          land: 'Frankrijk',        flag: 'fr',     stadiums: ['parc-des-princes'] },
    { id: 'seriea',     name: 'Serie A',          land: 'Italië',           flag: 'it',     stadiums: ['san-siro', 'juventus-stadium'] },
    { id: 'liga-pt',    name: 'Liga Portugal',    land: 'Portugal',         flag: 'pt',     stadiums: ['estadio-da-luz'] },
    { id: 'bundesliga', name: 'Bundesliga',       land: 'Duitsland',        flag: 'de',     stadiums: ['allianz-arena', 'signal-iduna-park'] },
    { id: 'bundesliga2', name: '2. Bundesliga',   land: 'Duitsland',        flag: 'de',     stadiums: ['olympiastadion'] },
    { id: 'argentina',  name: 'Liga Profesional', land: 'Argentinië',       flag: 'ar',     stadiums: ['monumental-river', 'la-bombonera'] },
    { id: 'brasil',     name: 'Brasileirão',      land: 'Brazilië',         flag: 'br',     stadiums: ['maracana', 'neo-quimica-arena'] },
    { id: 'colombia',   name: 'Liga BetPlay',     land: 'Colombia',         flag: 'co',     stadiums: ['el-campin', 'metropolitano-barranquilla', 'atanasio-girardot', 'pascual-guerrero', 'estadio-deportivo-cali'] },
    { id: 'ecuador',    name: 'LigaPro',          land: 'Ecuador',          flag: 'ec',     stadiums: ['monumental-guayaquil'] },
    { id: 'peru',       name: 'Liga 1 Perú',      land: 'Peru',             flag: 'pe',     stadiums: ['nacional-lima'] },
    { id: 'uruguay',    name: 'Liga AUF',         land: 'Uruguay',          flag: 'uy',     stadiums: ['centenario'] },
    { id: 'russia',     name: 'Premjer-Liga',     land: 'Rusland',          flag: 'ru',     stadiums: ['otkritie-arena'] },
    { id: 'kleague',    name: 'K League 1',       land: 'Zuid-Korea',       flag: 'kr',     stadiums: ['jeju'] },
    { id: 'wk2026',     name: 'WK 2026',          land: 'Verenigde Staten', flag: 'us',     stadiums: ['metlife', 'sofi', 'azteca', 'levis', 'akron', 'bbva', 'att', 'lumen', 'hardrock', 'arrowhead', 'nrg', 'lincoln', 'bcplace', 'mbs', 'bmo', 'gillette'] },
    { id: 'afcon',      name: 'Afrika Cup',       land: 'Marokko',          flag: 'ma',     stadiums: ['moulay-abdellah'] },
    { id: 'college',    name: 'College',          land: 'Verenigde Staten', flag: 'us',     stadiums: ['jordan-hare'] },
];
// the competitions with their stadiums (catalog entries), only those that have any
function stadiumLeagues() {
    const out = LEAGUES.map(l => Object.assign({}, l, { list: l.stadiums.map(id => STADIUMS.find(s => s.id === id)).filter(Boolean) }));
    const placed = new Set(out.flatMap(l => l.list.map(s => s.id)));
    const rest = STADIUMS.filter(s => !placed.has(s.id));
    if (rest.length) out.push({ id: 'overig', name: 'Overig', land: 'Overal', flag: null, list: rest });
    return out.filter(l => l.list.length);
}

const STADIUM_STORAGE_KEY = 'pitchRoyale.stadium';
// Lotto Park is the stadium every time the game is opened; a stadium you pick
// counts for as long as the game stays open (sessionStorage), not for good.
try { localStorage.removeItem(STADIUM_STORAGE_KEY); } catch (_) {}     // the old, lasting choice
function getSelectedStadium() {
    let id = null;
    try { id = sessionStorage.getItem(STADIUM_STORAGE_KEY); } catch (_) {}
    return STADIUMS.find(s => s.id === id) || STADIUMS.find(s => s.id === 'lotto-park');
}
// a World Cup stadium: MetLife (its 'wk' screens) and the others marked wk
function isWkStadium(s) {
    return !!s && (s.screen === 'wk' || s.wk === true);
}
// the stadium a match is played in: a WK match goes to the one picked for it in the World Cup's
// screen, else to the chosen stadium when that is a World Cup one, else to MetLife; any other
// match to the chosen one
function matchStadium() {
    if (typeof STATE !== 'undefined' && STATE.mode === 'online' && STATE.onlineStadium) {
        const own = STADIUMS.find(s => s.id === STATE.onlineStadium);
        if (own) return own;
    }
    if (typeof STATE !== 'undefined' && STATE.wkMatch) {
        const picked = STATE.wkMatch.stadium && STADIUMS.find(s => s.id === STATE.wkMatch.stadium);
        if (picked && picked.file) return picked;                      // picked in the World Cup's screen
        const chosen = getSelectedStadium();
        if (isWkStadium(chosen) && chosen.file) return chosen;
        const wkStadium = STADIUMS.find(s => s.screen === 'wk' && s.file);
        if (wkStadium) return wkStadium;
    }
    return getSelectedStadium();
}
// A stadium with a retractable roof (catalog: roof) comes with it open and
// closed ('StadiumRoofOpen', 'StadiumRoofClosed' in the model); Stadion kiezen
// picks one, for as long as the game stays open, like the stadium itself.
const ROOF_STORAGE_KEY = 'pitchRoyale.roof';
function stadiumRoofClosed() {
    try { return sessionStorage.getItem(ROOF_STORAGE_KEY) === 'closed'; } catch (_) { return false; }
}
function setStadiumRoofClosed(closed) {
    try { sessionStorage.setItem(ROOF_STORAGE_KEY, closed ? 'closed' : 'open'); } catch (_) {}
}
// show the roof as chosen on a loaded model (a model without one is left alone)
function applyStadiumRoof(root, stadium) {
    if (!root || !stadium || !stadium.roof) return;
    const closed = stadiumRoofClosed();
    root.traverse((o) => {
        if (o.name === 'StadiumRoofOpen') o.visible = !closed;
        if (o.name === 'StadiumRoofClosed') o.visible = closed;
    });
}
function setSelectedStadium(id) {
    if (!STADIUMS.find(s => s.id === id)) return;
    try { sessionStorage.setItem(STADIUM_STORAGE_KEY, id); } catch (_) {}
}

// ----------- star players (Speler kiezen) -----------
// The star you play as: your striker gets his looks (skin, cut, beard, boots),
// his name and number, and his name under his feet in a match (game.players.js).
// Against the computer its striker is another of them. The pick is kept.
//   stats  speed, shot, dribble, passing, 1 to 5, as shown in the picker
const STARS = [
    { id: 'yamal', name: 'Lamine Yamal', back: 'YAMAL', number: 10, country: 'Spanje', flag: 'es',
      skin: 0xa36c45, hair: 0x14100d, style: 'curls', beard: false, boots: 0xff4f9a, stats: [4, 4, 5, 4], extra: 'Krult zijn schoten het mooist' },
    { id: 'messi', name: 'Lionel Messi', back: 'MESSI', number: 10, country: 'Argentinië', flag: 'ar',
      skin: 0xe2bc96, hair: 0x4a3120, style: 'short', beard: true, boots: 0x35a8ff, stats: [3, 5, 5, 5], extra: 'De koning van de dribbel' },
    { id: 'ronaldo', name: 'Cristiano Ronaldo', back: 'RONALDO', number: 7, country: 'Portugal', flag: 'pt',
      skin: 0xd9aa80, hair: 0x15100c, style: 'quiff', beard: false, boots: 0xf4f4f0, stats: [4, 5, 3, 3], extra: 'Hard schot, sterk in de lucht' },
    { id: 'vinicius', name: 'Vinícius Jr', back: 'VINI JR', number: 7, country: 'Brazilië', flag: 'br',
      skin: 0x6a4330, hair: 0x0d0a08, style: 'twists', beard: false, boots: 0xffd60a, stats: [5, 4, 5, 3], extra: 'Snel met de bal aan zijn voet' },
    { id: 'mbappe', name: 'Kylian Mbappé', back: 'MBAPPÉ', number: 10, country: 'Frankrijk', flag: 'fr',
      skin: 0x7a4b31, hair: 0x0d0a08, style: 'buzz', beard: false, boots: 0xff7a1a, stats: [5, 5, 4, 3], extra: 'De snelste van allemaal' },
    { id: 'bellingham', name: 'Jude Bellingham', back: 'BELLINGHAM', number: 5, country: 'Engeland', flag: 'gb-eng',
      skin: 0x8e5d3d, hair: 0x110d0a, style: 'crop', beard: false, boots: 0x101010, stats: [4, 4, 4, 4], extra: 'Overal op het veld te vinden' },
    { id: 'pedri', name: 'Pedri', back: 'PEDRI', number: 8, country: 'Spanje', flag: 'es',
      skin: 0xe9c6a2, hair: 0x2b1d13, style: 'fringe', beard: false, boots: 0x2fd17a, stats: [3, 3, 4, 5], extra: 'Ziet elke pass' },
];
const STAR_STORAGE_KEY = 'pitchRoyale.star';
function getSelectedStar() {
    let id = null;
    try { id = localStorage.getItem(STAR_STORAGE_KEY); } catch (_) {}
    return STARS.find(s => s.id === id) || STARS[1];
}
function setSelectedStar(id) {
    if (!STARS.find(s => s.id === id)) return;
    try { localStorage.setItem(STAR_STORAGE_KEY, id); } catch (_) {}
}

// ----------- camera views (Instellingen) -----------
// The match camera, as the camera options in FIFA: always on the long side
// (the game cuts the near stand away towards it), each with its own height,
// distance, lens and how far it follows the ball. A laptop and a phone each
// keep their own choice, plus a height and a zoom from 0 to 10 (5 = as set).
const CAMERA_VIEWS = [
    // shift: how much of a stadium's own aim (catalog view.lookZ) it takes; the
    // low and steep views would lose the near touchline with it
    { id: 'uitzending', name: 'Uitzending', meta: 'Zoals op tv',               height: 46, back: 118, fov: 30, follow: 0.95, maxX: 92, shift: 1, followZ: 0.55 },
    { id: 'stadion',    name: 'Stadion',    meta: 'Met de schermen in beeld',  height: 40, back: 132, fov: 36, follow: 0.9,  maxX: 86, shift: 0, lookZ: -30, followZ: 0.5 },
    { id: 'tele',       name: 'Tele',       meta: 'Van ver weg, vlak beeld',   height: 66, back: 170, fov: 21, follow: 0.95, maxX: 92, shift: 1, followZ: 0.6 },
    { id: 'dichtbij',   name: 'Dichtbij',   meta: 'Laag en dicht op het veld', height: 28, back: 82,  fov: 40, follow: 1,    maxX: 98, shift: 0, followZ: 0.7 },
    { id: 'hoog',       name: 'Hoog',       meta: 'Het hele veld van boven',   height: 110, back: 110, fov: 46, follow: 0.6,  maxX: 50, shift: 0, followZ: 0.3 },
    { id: 'dynamisch',  name: 'Dynamisch',  meta: 'Gaat mee met de bal',       height: 34, back: 84,  fov: 38, follow: 1,    maxX: 100, shift: 0, followZ: 0.75 },
];
const CAMERA_STORAGE_KEY = 'pitchRoyale.camera';
const CAMERA_DEFAULT = { view: 'stadion', height: 5, zoom: 5 };
function getCameraSettings() {
    let saved = null;
    try { saved = JSON.parse(localStorage.getItem(CAMERA_STORAGE_KEY) || 'null'); } catch (_) {}
    const one = (o) => {
        const v = Object.assign({}, CAMERA_DEFAULT, o || {});
        if (!CAMERA_VIEWS.some(c => c.id === v.view)) v.view = CAMERA_DEFAULT.view;
        // Stadion became the default: a choice saved before that starts on it once
        // (height and zoom kept); anything picked after that stays
        if (!v.stadionDefault) { v.view = 'stadion'; v.stadionDefault = true; }
        v.height = Math.max(0, Math.min(10, Math.round(+v.height || 0)));
        v.zoom = Math.max(0, Math.min(10, Math.round(+v.zoom || 0)));
        return v;
    };
    return { laptop: one(saved && saved.laptop), phone: one(saved && saved.phone) };
}
function setCameraSettings(device, values) {
    const all = getCameraSettings();
    all[device] = Object.assign({}, all[device], values);
    try { localStorage.setItem(CAMERA_STORAGE_KEY, JSON.stringify(all)); } catch (_) {}
}
// the camera for a device: the view with its height and lens adjusted
function cameraFor(device) {
    const set = getCameraSettings()[device];
    const view = CAMERA_VIEWS.find(c => c.id === set.view);
    return Object.assign({ lookZ: 0, followZ: 0 }, view, {
        height: view.height * (0.7 + 0.06 * set.height),       // 0: 70%, 10: 130%
        fov: view.fov * (1.25 - 0.05 * set.zoom),              // 0: wider, 10: 25% closer
    });
}

// ----------- DOM helpers -----------
const $ = (id) => document.getElementById(id);
const screens = ['loading-screen','launch-screen','setup-screen','coin-screen','game-screen','over-screen','stadium-screen','wk-screen','wk-hub-screen','online-screen','settings-screen','star-screen'];
const SCREEN_TO_DOM = {
    loading: 'loading-screen',
    launch:  'launch-screen',
    setup:   'setup-screen',
    coin:    'coin-screen',
    playing: 'game-screen',
    over:    'over-screen',
    stadium: 'stadium-screen',
    wk:      'wk-screen',
    wkhub:   'wk-hub-screen',
    online:  'online-screen',
    settings: 'settings-screen',
    star:    'star-screen',
};
function showScreen(id) {
    screens.forEach(s => {
        const el = $(s);
        if (!el) return;
        // a screen you come back to starts at the top, not where you left it
        if (s === id && !el.classList.contains('active')) el.scrollTop = 0;
        el.classList.toggle('active', s === id);
    });
}

function gotoScreen(target, { replace = false } = {}) {
    if (STATE.screen === 'playing' && target !== 'playing') teardownGame();
    if (typeof ONLINE !== 'undefined') ONLINE.onScreen(target);
    if (STATE.screen === 'stadium' && target !== 'stadium') { STADIUM_PREVIEW?.detach(); }
    STATE.screen = target;
    showScreen(SCREEN_TO_DOM[target] || (target + '-screen'));
    const stateObj = { screen: target };
    const cleanUrl = location.pathname + location.search;
    if (replace) history.replaceState(stateObj, '', cleanUrl);
    else         history.pushState(stateObj, '', cleanUrl);
}

function navigateToFromPopState(target) {
    if (STATE.screen === 'playing' && target !== 'playing') teardownGame();
    if (typeof ONLINE !== 'undefined') ONLINE.onScreen(target);
    if (STATE.screen === 'stadium' && target !== 'stadium') { STADIUM_PREVIEW?.detach(); }
    STATE.screen = target;
    showScreen(SCREEN_TO_DOM[target] || (target + '-screen'));
}

// ----------- screen flow -----------
const QUICK_MODE = location.pathname.endsWith('play.html');
// play.html?stadion=jan-breydel: straight into a match in that stadium (for
// this session only, like a pick in Stadion kiezen)
if (QUICK_MODE) {
    const wanted = new URLSearchParams(location.search).get('stadion');
    if (wanted && STADIUMS.some(s => s.id === wanted)) {
        try { sessionStorage.setItem(STADIUM_STORAGE_KEY, wanted); } catch (_) {}
    }
}

document.addEventListener('DOMContentLoaded', () => {
    if (QUICK_MODE) {
        // Quick-play page: skip launch/setup/coin entirely, jump straight into
        // an infinite-duration match with sensible defaults. Pause still works.
        bindPause();
        bindTouch();
        STATE.p1.name = 'P1';
        STATE.p2.name = 'P2';
        STATE.mode = 'duo';
        STATE.kickoffTeam = 1;
        STATE.gameDuration = Infinity;
        history.replaceState({ screen: 'playing' }, '', location.pathname + location.search);
        startGame();
        return;
    }

    bindLaunch();
    bindSetup();
    bindCoin();
    bindOver();
    bindPause();
    bindStadium();
    bindTouch();
    bindWk();
    updateLaunchStadiumLabel();
    window.addEventListener('keydown', (e) => {
        if (STATE.screen !== 'launch') return;
        if (e.code !== 'Space' && e.code !== 'Enter') return;
        // a focused menu button handles its own Enter / Space
        if (e.target instanceof Element && e.target.closest('button')) return;
        goToSetup();
    });

    // short splash while the web fonts come in
    setTimeout(() => {
        if (STATE.screen === 'loading') gotoScreen('launch', { replace: true });
        preloadSelectedStadium();
    }, 900);

    history.replaceState({ screen: 'loading' }, '', location.pathname + location.search);

    window.addEventListener('popstate', (e) => {
        const target = (e.state && e.state.screen) || 'launch';
        navigateToFromPopState(target);
    });
});
