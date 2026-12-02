// =====================================================
// PITCH ROYALE — Latje trappen
// A minigame in the chosen stadium: ten balls, each from further out (the edge
// of the box to the halfway line), hit the crossbar. Alone for your record, or
// two taking turns on one keyboard, both from the same spots.
//   Aim with the mouse (or A/D, arrows), hold Space or the button for power and
//   let go; left/right while the ball is in the air curls it. On a phone: hold
//   your finger on the goal and let go, then press left or right to curl.
// The height comes from the power alone, so the bar asks for the right moment.
//   index.html?test=latje   straight in
// =====================================================

const LATJE = (() => {
    const BALLS = 10;
    const GX = FIELD_W / 2;
    const R = BALL_VISUAL_R, POST_R = 0.24, HIT = R + POST_R;
    const G_ACC = 79.2;                       // the match's gravity (0.022 a tick), per second
    const LOFT = 24 * Math.PI / 180;
    const V_MIN = 70, V_MAX = 130, FILL_S = 1.5;
    const CURL = 26;                          // sideways pull while you curl
    const CROSS = 2.2;                        // this close to the corner it is the kruising
    const AIM_MAX = GOAL_W / 2 + 3;
    const BASE = { kruising: 200, lat: 100, paal: 50, goal: 0, mis: 0 };
    const WORD = { kruising: 'Kruising!', lat: 'Lat!', paal: 'Paal!', goal: 'Goal, geen lat', mis: 'Mis' };
    const BEST_KEY = 'pitchRoyale.latjeBest';
    const STEP = 1 / 240;

    let G = null, ui = null, arrow = null, bar = null, actx = null;
    const ray = new THREE.Raycaster();

    function readBest() { try { return Math.max(0, parseInt(localStorage.getItem(BEST_KEY), 10) || 0); } catch (_) { return 0; } }
    function writeBest(v) { try { localStorage.setItem(BEST_KEY, String(v)); } catch (_) {} }

    // where ball i lies: straight further back, a little left and right in turn
    function spotOf(i) {
        const d = 33 + (GX - 33) * i / (BALLS - 1);
        return { x: GX - d, z: [0, -12, 12, 0, -20, 20, 0, -16, 16, 0][i] };
    }
    const metres = (s) => Math.round(Math.hypot(GX - s.x, s.z) * 105 / FIELD_W);
    const speedAt = (p) => V_MIN + (V_MAX - V_MIN) * p;

    // ------------------------------------------------ the flight
    function launch(spot, aimZ, p) {
        const dx = GX - spot.x, dz = aimZ - spot.z, l = Math.hypot(dx, dz), v = speedAt(p);
        return { x: spot.x, y: R, z: spot.z, vx: dx / l * v * Math.cos(LOFT), vy: v * Math.sin(LOFT), vz: dz / l * v * Math.cos(LOFT), hit: null, goal: false, t: 0, hitT: -1 };
    }
    // the ball off a round post or bar whose middle is (ox, oy, oz) at the nearest point
    function bounce(b, ox, oy, oz) {
        const nx = b.x - ox, ny = b.y - oy, nz = b.z - oz, d = Math.hypot(nx, ny, nz) || 1e-6;
        if (d >= HIT) return false;
        const ux = nx / d, uy = ny / d, uz = nz / d, vn = b.vx * ux + b.vy * uy + b.vz * uz;
        b.x = ox + ux * HIT; b.y = oy + uy * HIT; b.z = oz + uz * HIT;
        if (vn < 0) { b.vx -= 1.6 * vn * ux; b.vy -= 1.6 * vn * uy; b.vz -= 1.6 * vn * uz; }
        return true;
    }
    function fly(b, h, curlS) {
        b.t += h;
        const before = b.x, beforeY = b.y;
        b.vy -= G_ACC * h;
        if (curlS && !b.hit && b.x < GX) b.vz += curlS * CURL * h;
        b.x += b.vx * h; b.y += b.vy * h; b.z += b.vz * h;
        const half = GOAL_W / 2;
        let wood = null;
        if (Math.abs(b.z) < half + POST_R && bounce(b, GX, GOAL_H, Math.max(-half, Math.min(half, b.z)))) wood = Math.abs(b.z) > half - CROSS ? 'kruising' : 'lat';
        else [-1, 1].forEach((s) => {
            if (!wood && b.y < GOAL_H && bounce(b, GX, b.y, s * half)) wood = b.y > GOAL_H - CROSS ? 'kruising' : 'paal';
        });
        if (wood && !b.hit) { b.hit = wood; b.hitT = b.t; }
        // in the goal: over the line once, then held by the net; on top of it: the roof net
        const inMouth = Math.abs(b.z) < half && b.y < GOAL_H;
        if (inMouth && before <= GX && b.x > GX) b.goal = true;
        if (b.goal && b.x > GX) {
            if (b.x > GX + GOAL_DEPTH - R) { b.x = GX + GOAL_DEPTH - R; b.vx *= -0.05; b.vz *= 0.4; }
            if (Math.abs(b.z) > half - R) { b.z = Math.sign(b.z) * (half - R); b.vz *= -0.1; }
            if (b.y > GOAL_H - R && b.vy > 0) b.vy *= -0.1;
        } else if (b.x > GX && b.x < GX + GOAL_DEPTH && Math.abs(b.z) < half && beforeY >= GOAL_H && b.y < GOAL_H) {
            b.y = GOAL_H; b.vy = 0; b.vx *= 0.9; b.vz *= 0.9;
        }
        if (b.y < R) {
            b.y = R;
            b.vy = b.vy < -4 ? -b.vy * 0.45 : 0;
            b.vx *= 0.85; b.vz *= 0.85;
        }
        if (b.y <= R + 0.01 && b.vy === 0) { const f = Math.exp(-1.1 * h); b.vx *= f; b.vz *= f; }
        return wood;
    }
    const outcome = (b) => b.hit || (b.goal ? 'goal' : 'mis');

    // ------------------------------------------------ the game
    function start() {
        stop();
        G = { phase: 'menu', pt: 0, two: false, turn: 0, ball: 0, score: [0, 0], streak: [0, 0], log: [[], []],
            aim: 0, p: 0, keys: {}, curl: 0, b: null, rec: [], acc: 0, shake: 0, skip: false };
        STATE.latje = true;
        STATE.inputLocked = true;
        $('game-screen')?.classList.add('is-latje');
        bar = scene.getObjectByName('goal-bar-1');
        arrow = new THREE.Mesh(new THREE.PlaneGeometry(12, 0.5), new THREE.MeshBasicMaterial({ color: srgb(0xffd60a), transparent: true, opacity: 0.9, depthWrite: false }));
        arrow.geometry.translate(8, 0, 0);
        arrow.rotation.order = 'YXZ';
        arrow.rotation.x = -Math.PI / 2;
        arrow.renderOrder = 10;
        scene.add(arrow);
        buildUi();
        window.addEventListener('keydown', onKey);
        window.addEventListener('keyup', onKeyUp);
        setPhase('menu');
        setup();
    }
    function stop() {
        if (!G) return;
        window.removeEventListener('keydown', onKey);
        window.removeEventListener('keyup', onKeyUp);
        ui.root.remove();
        ui = null;
        if (arrow.parent) arrow.parent.remove(arrow);
        arrow.geometry.dispose(); arrow.material.dispose();
        arrow = null;
        if (bar) bar.position.y = GOAL_H;
        bar = null;
        G = null;
        STATE.latje = false;
        $('game-screen')?.classList.remove('is-latje');
    }
    function setPhase(p) { G.phase = p; G.pt = 0; ui.root.dataset.phase = p; }
    function begin(two) {
        Object.assign(G, { two, turn: 0, ball: 0, score: [0, 0], streak: [0, 0], log: [[], []], lastP: null });
        setup();
        setPhase('aim');
    }
    const taker = () => (G.turn === 0 ? team1Players : team2Players).find(p => !p.userData.isKeeper && p.userData.role === 'att');
    function setup() {
        const s = G.spot = spotOf(Math.min(G.ball, BALLS - 1));
        G.aim = 0; G.p = 0; G.b = null; G.rec = []; G.acc = 0; G.curl = 0; G.skip = false; G.kicked = false;
        const t = taker();
        [...team1Players, ...team2Players].forEach((p) => {
            p.visible = p === t;
            if (p.userData.arrow) p.userData.arrow.visible = false;
            if (p.userData.staminaBar) p.userData.staminaBar.bar.visible = false;
            (p.children || []).forEach((c) => { if (c.isSprite) c.visible = false; });
        });
        if (typeof REF !== 'undefined' && REF.officials) Object.values(REF.officials).forEach((o) => { o.visible = false; });
        t.position.set(s.x - 6, 0, s.z - 3);
        t.userData.lastX = t.position.x; t.userData.lastZ = t.position.z;
        t.userData.faceTo = { x: 1, z: 0.3 };
        t.userData.rig.body.rotation.y = Math.PI / 2;
        put({ x: s.x, y: R, z: s.z });
        bar && (bar.position.y = GOAL_H);
        paint();
    }
    function put(b) {
        // the mesh sits lower inside the ball group (game.js: buildBall)
        const m = ball.userData.mesh;
        m.rotation.z -= (b.x - ball.position.x) / R;
        m.rotation.x += (b.z - ball.position.z) / R;
        ball.position.set(b.x, b.y + BALL_SIZE - R, b.z);
    }
    function finishBall() {
        const kind = outcome(G.b), i = G.turn;
        G.streak[i] = BASE[kind] ? G.streak[i] + 1 : 0;
        const pts = BASE[kind] ? Math.round(BASE[kind] * (1 + G.ball * 0.1)) + (G.streak[i] >= 3 ? 50 : 0) : 0;
        G.score[i] += pts;
        G.log[i].push({ kind, pts });
        G.lastP = G.p;
        ui.flash.textContent = WORD[kind];
        ui.flash.dataset.kind = BASE[kind] ? 'in' : 'out';
        ui.flashSub.textContent = pts ? `+${pts}${G.streak[i] >= 3 ? ` · ${G.streak[i]} op rij` : ''}` : '';
        paint();
        setPhase('result');
    }
    function next() {
        if (G.two && G.turn === 0) G.turn = 1;
        else { G.turn = 0; G.ball++; }
        if (G.ball >= BALLS) { finish(); return; }
        setup();
        setPhase('aim');
    }
    function finish() {
        const [a, b] = G.score;
        const hits = (l) => l.filter(x => BASE[x.kind]).length;
        if (G.two) {
            ui.endTitle.textContent = a === b ? 'Gelijk' : `Speler ${a > b ? 1 : 2} wint`;
            ui.endPts.textContent = `${a} – ${b}`;
            ui.endSub.textContent = `Raak: ${hits(G.log[0])} tegen ${hits(G.log[1])} van de ${BALLS}`;
        } else {
            const best = readBest();
            if (a > best) writeBest(a);
            ui.endTitle.textContent = a > best ? 'Nieuw record!' : 'Klaar';
            ui.endPts.textContent = `${a} punten`;
            ui.endSub.textContent = `${hits(G.log[0])} van de ${BALLS} raak · ${a > best ? (best ? `was ${best}` : 'je eerste record') : `record ${best}`}`;
            launchLabel();
        }
        setPhase('done');
    }

    // ------------------------------------------------ input
    function charge() { if (G.phase === 'aim' && !STATE.paused) { G.p = 0; setPhase('charge'); } }
    function release() {
        if (G.phase !== 'charge') return;
        if (STATE.paused) { G.p = 0; setPhase('aim'); return; }     // let go behind the pause panel: not a shot
        G.kicked = false;
        setPhase('runup');
    }
    const SIDE = { KeyA: -1, ArrowLeft: -1, KeyD: 1, ArrowRight: 1 };
    function onKey(e) {
        if (!G || STATE.screen !== 'playing') return;
        if (SIDE[e.code]) { G.keys[e.code] = true; return; }
        if (e.repeat || STATE.paused || (e.code !== 'Space' && e.code !== 'Enter')) return;
        e.preventDefault();
        if (G.phase === 'menu' && G.pt > 0.3) begin(false);          // not the Enter that picked the stadium
        else if (G.phase === 'aim' && e.code === 'Space') charge();
        else if (G.phase === 'replay') G.skip = true;
        else if (G.phase === 'result' && G.pt > 0.4) G.skip = true;
        else if (G.phase === 'done' && e.code === 'Enter') begin(G.two);
    }
    function onKeyUp(e) {
        if (!G) return;
        delete G.keys[e.code];
        if (e.code === 'Space') release();
    }
    function aimAt(e) {
        const r = renderer.domElement.getBoundingClientRect();
        ray.setFromCamera(new THREE.Vector2(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1), camera);
        const o = ray.ray.origin, d = ray.ray.direction;
        if (d.x > 1e-4) G.aim = Math.max(-AIM_MAX, Math.min(AIM_MAX, o.z + d.z * (GX - o.x) / d.x));
    }
    const half = (e) => (e.clientX < window.innerWidth / 2 ? -1 : 1);
    function onDown(e) {
        if (!G || STATE.paused || e.target.closest('button')) return;
        e.preventDefault();
        if (G.phase === 'aim') {
            aimAt(e);
            try { ui.root.setPointerCapture(e.pointerId); } catch (_) {}
            charge();
        } else if (G.phase === 'flight') G.curl = half(e);
        else if (G.phase === 'replay' || (G.phase === 'result' && G.pt > 0.4)) G.skip = true;
    }
    function onMove(e) {
        if (!G || STATE.paused) return;
        if (G.phase === 'aim' || G.phase === 'charge') aimAt(e);
        else if (G.phase === 'flight' && G.curl) G.curl = half(e);
    }
    function onUp() { if (G) { G.curl = 0; release(); } }
    const keySide = () => Math.sign(Object.keys(G.keys).reduce((s, k) => s + SIDE[k], 0));

    // the bar: a dull knock
    function knock() {
        try {
            const AC = window.AudioContext || window.webkitAudioContext;
            actx = actx || new AC();
            if (actx.state === 'suspended') actx.resume();
            const t = actx.currentTime;
            [[410, 0.22, 0.35], [1130, 0.1, 0.12]].forEach(([f, len, vol]) => {
                const o = actx.createOscillator(), g = actx.createGain();
                o.frequency.setValueAtTime(f, t);
                o.frequency.exponentialRampToValueAtTime(f * 0.8, t + len);
                g.gain.setValueAtTime(vol, t);
                g.gain.exponentialRampToValueAtTime(0.001, t + len);
                o.connect(g); g.connect(actx.destination);
                o.start(t); o.stop(t + len);
            });
        } catch (_) {}
    }

    // ------------------------------------------------ every frame
    function frame(dt) {
        if (!G) return;
        if (typeof IS_TOUCH !== 'undefined' && IS_TOUCH && isPortrait()) return;
        G.pt += dt;
        const t = taker(), s = G.spot, side = keySide();
        if (G.phase === 'aim' || G.phase === 'charge') G.aim = Math.max(-AIM_MAX, Math.min(AIM_MAX, G.aim + side * 9 * dt));
        if (G.phase === 'charge') {
            G.p = Math.min(1, G.p + dt / FILL_S);
            ui.fill.style.transform = `scaleX(${G.p.toFixed(3)})`;
        } else if (G.phase === 'runup') {
            const k = Math.min(1, G.pt / 0.55);
            t.userData.faceTo = null;
            t.position.set(s.x - 6 + 4.7 * k, 0, s.z - 3 + 2.1 * k);
            if (k >= 1 && !G.kicked) { G.kicked = true; t.userData.kickT = 0.28; }
            if (G.pt >= 0.66) { G.b = launch(s, G.aim, G.p); G.acc = 0; G.rec = []; setPhase('flight'); }
        } else if (G.phase === 'flight') {
            G.acc += dt;
            while (G.acc >= STEP) {
                G.acc -= STEP;
                if (fly(G.b, STEP, side || G.curl) && G.b.hitT === G.b.t) { G.shake = 1; knock(); }
                G.rec.push([G.b.t, G.b.x, G.b.y, G.b.z]);
            }
            put(G.b);
            const b = G.b, gone = b.x > GX + 26 || Math.abs(b.z) > FIELD_L / 2 + 8;
            if (b.hit ? b.t - b.hitT > 1.0 : gone || (b.goal && b.x > GX + 1 && b.t > 0.9) || (b.x > GX && b.t > 1.8) || b.t > 3) {
                if (b.hit) { G.replayFrom = Math.max(0, b.hitT - 0.4); G.shook = false; G.shake = 0; setPhase('replay'); if (typeof flashCut === 'function') flashCut(); }
                else finishBall();
            }
        } else if (G.phase === 'replay') {
            // the hit again, slowly, from beside the goal
            const rt = G.replayFrom + G.pt * 0.28;
            const i = Math.min(G.rec.length - 1, Math.max(0, Math.round(rt / STEP) - 1)), q = G.rec[i];
            put({ x: q[1], y: q[2], z: q[3] });
            if (!G.shook && rt >= G.b.hitT) { G.shook = true; G.shake = 1; }
            if (G.skip || rt > G.b.hitT + 0.45) { G.skip = false; finishBall(); }
        } else if (G.phase === 'result' && (G.skip || G.pt > 1.7)) next();
        if (!G) return;
        // the bar trembles
        G.shake *= Math.exp(-dt * (G.phase === 'replay' ? 2 : 5));
        if (bar) bar.position.y = GOAL_H + Math.sin(performance.now() * 0.06) * 0.22 * G.shake;
        arrow.visible = G.phase === 'aim' || G.phase === 'charge';
        arrow.position.set(s.x, 0.12, s.z);
        arrow.rotation.y = -Math.atan2(G.aim - s.z, GX - s.x);
        animatePlayers(dt);
        updateBallShadow();
        view();
    }
    function view() {
        const asp = window.innerWidth / window.innerHeight, s = G.spot;
        let fov;
        if (G.phase === 'replay' || (G.phase === 'result' && G.b && G.b.hit)) {
            const z = Math.max(-GOAL_W / 2, Math.min(GOAL_W / 2, G.b.z));
            camera.position.set(GX - 20, 8, z * 0.4 + 15);
            camera.lookAt(GX, GOAL_H - 1.5, z * 0.5);
            fov = 40;
        } else {
            // behind the ball, in line with the middle of the goal
            const dx = GX - s.x, l = Math.hypot(dx, s.z), ux = dx / l, uz = -s.z / l;
            const back = 34 + (l - 33) * 0.3;
            camera.position.set(s.x - ux * back, 12, s.z - uz * back);
            camera.lookAt(GX, 1, 0);
            fov = 34 - 12 * (l - 33) / (GX - 33);
        }
        camera.fov = asp >= 1.6 ? fov : Math.min(62, fov * 1.6 / asp);
        camera.updateProjectionMatrix();
    }

    // ------------------------------------------------ the overlay
    function h(tag, cls, parent, text) {
        const e = document.createElement(tag);
        if (cls) e.className = cls;
        if (text !== undefined) e.textContent = text;
        if (parent) parent.appendChild(e);
        return e;
    }
    function btn(cls, parent, text, fn) {
        const b = h('button', cls, parent, text);
        b.type = 'button'; b.tabIndex = -1;
        b.addEventListener('click', (e) => { e.preventDefault(); b.blur(); fn(); });
    }
    function buildUi() {
        const root = h('div', 'lt', $('game-screen'));
        ui = { root };
        const top = h('div', 'lt-top', root);
        ui.who = h('span', 'lt-top__who', top);
        ui.dist = h('span', 'lt-top__dist', top);
        ui.rows = [0, 1].map((i) => {
            const row = h('div', 'lt-row lt-row--' + (i ? 'blue' : 'red'), root);
            return { row, pts: h('b', 'lt-row__pts', row), slots: h('span', 'lt-row__slots', row) };
        });
        ui.hint = h('p', 'lt-hint', root);
        ui.power = h('div', 'lt-power', root);
        ui.fill = h('i', 'lt-power__fill', ui.power);
        ui.mark = h('i', 'lt-power__mark', ui.power);
        ui.mark.title = 'Je vorige bal';
        h('span', 'lt-tag', root, 'Herhaling');
        const fl = h('div', 'lt-flash', root);
        ui.flash = h('span', 'lt-flash__word', fl);
        ui.flashSub = h('span', 'lt-flash__sub', fl);
        const menu = h('div', 'lt-card lt-menu', root);
        h('h2', 'lt-card__title', menu, 'Latje trappen');
        h('p', 'lt-card__text', menu, 'Tien ballen, steeds van verder weg. Raak de lat: lat 100, kruising 200, paal 50. Verder weg telt zwaarder, en vanaf drie keer raak op rij krijg je er 50 bij.');
        h('p', 'lt-card__text', menu, IS_TOUCH
            ? 'Houd je vinger op het doel om te richten; hoe langer, hoe harder. Laat los om te schieten. Druk daarna links of rechts om te krullen.'
            : 'Richt met je muis of A en D. Houd spatie of de muisknop ingedrukt voor kracht en laat los. Krul met A en D als de bal in de lucht is.');
        const mb = h('div', 'lt-card__btns', menu);
        btn('lt-btn lt-btn--gold', mb, '1 speler', () => begin(false));
        btn('lt-btn', mb, '2 spelers, om en om', () => begin(true));
        const end = h('div', 'lt-card lt-end', root);
        ui.endTitle = h('h2', 'lt-card__title', end);
        ui.endPts = h('p', 'lt-end__pts', end);
        ui.endSub = h('p', 'lt-card__text', end);
        const eb = h('div', 'lt-card__btns', end);
        btn('lt-btn lt-btn--gold', eb, 'Nog een keer', () => begin(G.two));
        btn('lt-btn', eb, 'Ander stadion', pickLatjeStadium);
        btn('lt-btn', eb, 'Naar het menu', () => gotoScreen('launch', { replace: true }));
        root.addEventListener('pointerdown', onDown);
        root.addEventListener('pointermove', onMove);
        root.addEventListener('pointerup', onUp);
        root.addEventListener('pointercancel', onUp);
        root.addEventListener('contextmenu', (e) => e.preventDefault());
    }
    function paint() {
        ui.who.textContent = G.two ? `Speler ${G.turn + 1}` : 'Latje trappen';
        ui.who.dataset.team = G.two ? (G.turn ? 'blue' : 'red') : '';
        ui.dist.textContent = `Bal ${Math.min(G.ball, BALLS - 1) + 1} van ${BALLS} · ${metres(G.spot)} meter`;
        ui.fill.style.transform = 'scaleX(0)';
        ui.mark.hidden = G.lastP === null || G.lastP === undefined;
        if (!ui.mark.hidden) ui.mark.style.left = (G.lastP * 100).toFixed(1) + '%';
        ui.hint.textContent = IS_TOUCH ? 'Vinger op het doel houden en loslaten' : 'Spatie ingedrukt houden en loslaten';
        ui.rows.forEach((r, i) => {
            r.row.hidden = i === 1 && !G.two;
            r.pts.textContent = G.score[i];
            r.slots.replaceChildren();
            for (let k = 0; k < BALLS; k++) {
                const l = G.log[i][k];
                h('i', 'lt-slot' + (l ? (BASE[l.kind] ? ' is-in' : ' is-out') : ''), r.slots);
            }
        });
    }
    function launchLabel() {
        const el = typeof document !== 'undefined' ? document.getElementById('launch-latje-meta') : null;
        if (el) el.textContent = readBest() ? `Record ${readBest()}` : 'Minigame';
    }

    return { start, stop, frame, launchLabel, active: () => !!G,
        _test: { state: () => G, begin, launch, fly, spotOf, outcome, STEP, BALLS } };
})();

// The stadium first (game.stadium.js), then the minigame on its pitch.
function pickLatjeStadium() {
    openStadiumPicker({
        brand: 'Latje trappen', title: 'Waar ga je trappen?', button: 'Hier trappen',
        replace: STATE.screen === 'playing', start: () => startLatje(),
    });
}
function startLatje() {
    STATE.mode = 'cpu';
    STATE.keeperMode = false;
    STATE.wkMatch = null;
    STATE.wkStarting = false;
    STATE.goldenGoal = false;
    STATE.score1 = 0;
    STATE.score2 = 0;
    if (typeof wkApply === 'function') wkApply();
    STATE.paused = false;
    STATE.scoring = false;
    STATE.setPiece = null;
    resetTouch();
    gotoScreen('playing', { replace: STATE.screen === 'stadium' });
    paintHud();
    STATE.latje = true;                  // before the stadium is built: it keeps its near stand (dressStadium)
    initThree();
    LATJE.start();
}
(function wireLatje() {
    document.getElementById('launch-latje')?.addEventListener('click', () => pickLatjeStadium());
    LATJE.launchLabel();
    if (new URLSearchParams(location.search).get('test') === 'latje') window.addEventListener('load', () => setTimeout(startLatje, 400));
})();
