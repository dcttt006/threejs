// =====================================================
// PITCH ROYALE — the opening before a WK match
// As at the World Cup 2026 (img/1.png: Spain - Cape Verde in Atlanta): before
// the kick-off a giant flag of each country lies over its own half, held by a
// ring of volunteers in blue, a round banner over the centre circle, and the
// two teams with the referees lined up by the touchline for the anthems.
// Three shots, about ten seconds, then the kick-off countdown as always:
//   1  high behind one goal, as in the photo: the two flags and the banner
//   2  low along the line-up
//   3  wide from the main stand
// Skip it with the button, Space, Enter, Esc or a tap. Only for WK matches
// (startGame); everything it adds goes again before the kick-off.
// No FIFA logos: the banner is our own (a globe and a line of text).
// =====================================================
const CEREMONY = (() => {
    const SHOT_2 = 4.2, SHOT_3 = 8.0, END = 10.6, FADE = 0.35;
    const WAIT_MAX = 6;                  // seconds to wait for the stadium to come in
    const LINE_Z = FIELD_L / 2 - 7;      // the line-up, by the near touchline
    const FLAG_X = 55;                   // each flag's middle, in its own half
    const FLAG_LONG = 92, FLAG_SHORT = 56;
    const DISC_R = 20;
    const VOL_GAP = 6.4;                 // between two volunteers along a flag's edge

    let on = false, t = 0, waitT = 0, waiting = false, onDone = null, shot = 0;
    let group = null, flags = [], vols = null, ui = null, keyHandler = null;
    let saved = null, clip = null, clipTried = false;

    // ------------------------------------------------ the pictures
    function canvasTexture(c) {
        const tex = new THREE.CanvasTexture(c);
        tex.encoding = THREE.sRGBEncoding;
        tex.anisotropy = renderer ? Math.min(8, renderer.capabilities.getMaxAnisotropy()) : 1;
        return tex;
    }
    // a country's flag with the dark blue hem and the gold edge of the real ones
    function flagCanvas(img, aspect) {
        const W = 1024, H = Math.round(W / aspect);
        const c = document.createElement('canvas'); c.width = W; c.height = H;
        const g = c.getContext('2d');
        const hem = Math.round(H * 0.06), gold = Math.max(3, Math.round(H * 0.012));
        g.fillStyle = '#1a2148'; g.fillRect(0, 0, W, H);
        g.fillStyle = '#d6a93c'; g.fillRect(hem - gold, hem - gold, W - 2 * (hem - gold), H - 2 * (hem - gold));
        if (img) g.drawImage(img, hem, hem, W - 2 * hem, H - 2 * hem);
        else { g.fillStyle = '#e8e8e8'; g.fillRect(hem, hem, W - 2 * hem, H - 2 * hem); }
        return c;
    }
    // the banner over the centre circle: a blue disc, a gold ring with a line
    // of text round it, a globe of gold lines in the middle
    function discCanvas() {
        const S = 1024, c = document.createElement('canvas'); c.width = c.height = S;
        const g = c.getContext('2d'), m = S / 2;
        const ring = (r, col) => { g.beginPath(); g.arc(m, m, r, 0, Math.PI * 2); g.fillStyle = col; g.fill(); };
        ring(m, '#1a2148'); ring(m * 0.97, '#d6a93c'); ring(m * 0.94, '#1a2148'); ring(m * 0.74, '#d6a93c'); ring(m * 0.71, '#203a8c');
        // the line of text round the ring
        const text = 'VOETBAL VERBINDT DE WERELD  ·  WK 2026  ·  ';
        g.fillStyle = '#ffffff'; g.font = '700 58px "Barlow Condensed", Arial Narrow, Arial, sans-serif';
        g.textAlign = 'center'; g.textBaseline = 'middle';
        const chars = (text + text).split(''), rr = m * 0.835;
        const step = (Math.PI * 2) / chars.length;
        chars.forEach((ch, k) => {
            const a = -Math.PI / 2 + k * step;
            g.save(); g.translate(m + Math.cos(a) * rr, m + Math.sin(a) * rr); g.rotate(a + Math.PI / 2); g.fillText(ch, 0, 0); g.restore();
        });
        // the globe: a gold outline, parallels and meridians, and rough land
        const R = m * 0.6;
        g.save(); g.beginPath(); g.arc(m, m, R, 0, Math.PI * 2); g.clip();
        g.fillStyle = '#2a55c4'; g.fillRect(m - R, m - R, 2 * R, 2 * R);
        g.fillStyle = '#d6a93c';
        [[-0.45, -0.35, 0.32, 0.22, -0.3], [-0.2, 0.25, 0.16, 0.34, 0.25], [0.2, -0.38, 0.28, 0.16, 0.1], [0.32, 0.05, 0.22, 0.3, -0.2], [0.55, 0.42, 0.14, 0.1, 0]]
            .forEach(([x, y, a, b, rot]) => { g.beginPath(); g.ellipse(m + x * R, m + y * R, a * R, b * R, rot, 0, Math.PI * 2); g.fill(); });
        g.strokeStyle = 'rgba(255,255,255,.75)'; g.lineWidth = 5;
        for (let k = -2; k <= 2; k++) { g.beginPath(); g.ellipse(m, m, R * Math.abs(k) / 2.4 || 2, R, 0, 0, Math.PI * 2); g.stroke(); }
        for (let k = -2; k <= 2; k++) { const y = m + k * R * 0.36, w = Math.sqrt(Math.max(0, R * R - (k * R * 0.36) ** 2)); g.beginPath(); g.moveTo(m - w, y); g.lineTo(m + w, y); g.stroke(); }
        g.restore();
        g.beginPath(); g.arc(m, m, R, 0, Math.PI * 2); g.strokeStyle = '#d6a93c'; g.lineWidth = 14; g.stroke();
        return c;
    }
    // a flag picture: `ready` comes when it is in (or failed); no time limit, so a slow
    // connection (the stadium coming in at the same time) still gets its flag, late
    function loadFlag(code) {
        const img = new Image();
        const ready = new Promise((resolve) => {
            img.onload = () => resolve(img);
            img.onerror = () => resolve(null);
        });
        img.src = wkFlagSrc(code);
        return ready;
    }

    // ------------------------------------------------ the flags on the grass
    // a sheet of nu x nv points lying over one half: the long side across the
    // pitch, the top of the flag away from the goal behind the first shot's
    // camera (it reads the right way from there, as in the photo)
    function makeFlag(cx, aspect) {
        let L = Math.min(FLAG_LONG, FLAG_SHORT * aspect), S = L / aspect;
        const nu = 60, nv = 38;
        const pos = new Float32Array(nu * nv * 3), uv = new Float32Array(nu * nv * 2), base = [];
        for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) {
            const u = i / (nu - 1), v = j / (nv - 1), k = j * nu + i;
            const x = cx + (v - 0.5) * S, z = (u - 0.5) * L;
            pos[k * 3] = x; pos[k * 3 + 1] = 0.3; pos[k * 3 + 2] = z;
            uv[k * 2] = u; uv[k * 2 + 1] = v;
            base.push({ x, z, edge: Math.min(u * L, (1 - u) * L, v * S, (1 - v) * S) });
        }
        const idx = [];
        for (let j = 0; j < nv - 1; j++) for (let i = 0; i < nu - 1; i++) {
            const a = j * nu + i, b = a + 1, c = a + nu, d = c + 1;
            idx.push(a, c, b, b, c, d);
        }
        const geo = new THREE.BufferGeometry();
        geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
        geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
        geo.setIndex(idx);
        const mat = new THREE.MeshLambertMaterial({ color: 0xffffff, side: THREE.DoubleSide });
        const mesh = new THREE.Mesh(geo, mat);
        mesh.frustumCulled = false;
        return { mesh, base, L, S, cx, phase: Math.random() * 6 };
    }
    // held up at the edges by the volunteers, sagging between them, a slow
    // swell running through the cloth
    function rippleFlag(f, time) {
        const p = f.mesh.geometry.attributes.position;
        for (let k = 0; k < f.base.length; k++) {
            const b = f.base[k];
            const lift = 2.5 * Math.exp(-b.edge / 2.6);
            const inner = 1 - Math.exp(-b.edge / 5);
            const swell = 0.75 * Math.sin(b.z * 0.10 - time * 1.5 + f.phase) * Math.sin((b.x - f.cx) * 0.08 + time * 0.8)
                        + 0.25 * Math.sin(b.z * 0.31 + b.x * 0.17 - time * 2.6);
            p.array[k * 3 + 1] = Math.max(0.18, 0.45 + lift + swell * inner);
        }
        p.needsUpdate = true;
        f.mesh.geometry.computeVertexNormals();
    }

    // ------------------------------------------------ the volunteers
    // simple figures in the blue of the photo, one mesh per part for all of
    // them: legs, shirt, head and the arms reaching for the flag
    function makeVolunteers(spots) {
        const n = spots.length;
        const parts = [
            [new THREE.CylinderGeometry(0.62, 0.55, 2.4, 8).translate(0, 1.2, 0), 0x16204a],
            [new THREE.CylinderGeometry(0.95, 0.8, 2.6, 8).translate(0, 3.6, 0), 0x2257d8],
            [new THREE.SphereGeometry(0.78, 12, 9).translate(0, 5.55, 0), 0xffffff],
            [new THREE.BoxGeometry(1.9, 0.42, 1.7).translate(0, 3.7, 1.15), 0x2257d8],
        ];
        const meshes = parts.map(([geo, col]) => {
            const m = new THREE.InstancedMesh(geo, new THREE.MeshLambertMaterial({ color: srgb(col) }), n);
            m.frustumCulled = false;
            return m;
        });
        const skin = [0xe2c39a, 0xc68e5e, 0x8a5a3b, 0xf0d2b0, 0xa8754e];
        spots.forEach((s, k) => meshes[2].setColorAt(k, srgb(skin[(k * 7) % skin.length])));
        meshes[2].instanceColor.needsUpdate = true;
        return { meshes, spots, dummy: new THREE.Object3D() };
    }
    function moveVolunteers(time) {
        const { meshes, spots, dummy } = vols;
        spots.forEach((s, k) => {
            dummy.position.set(s.x, 0.12 * Math.sin(time * 2.2 + k * 0.7), s.z);
            dummy.rotation.set(0, s.ry, 0);
            dummy.updateMatrix();
            meshes.forEach(m => m.setMatrixAt(k, dummy.matrix));
        });
        meshes.forEach(m => { m.instanceMatrix.needsUpdate = true; });
    }
    function volunteerSpots() {
        const out = [];
        const face = (x, z, tx, tz) => out.push({ x, z, ry: Math.atan2(tx - x, tz - z) });
        flags.forEach(f => {
            const x0 = f.cx - f.S / 2 - 1.9, x1 = f.cx + f.S / 2 + 1.9, z0 = -f.L / 2 - 1.9, z1 = f.L / 2 + 1.9;
            const nz = Math.max(2, Math.round((z1 - z0) / VOL_GAP)), nx = Math.max(2, Math.round((x1 - x0) / VOL_GAP));
            for (let k = 0; k <= nz; k++) { const z = z0 + (z1 - z0) * k / nz; face(x0, z, f.cx, z); face(x1, z, f.cx, z); }
            for (let k = 1; k < nx; k++) { const x = x0 + (x1 - x0) * k / nx; face(x, z0, x, 0); face(x, z1, x, 0); }
        });
        const nd = 18;
        for (let k = 0; k < nd; k++) { const a = (k / nd) * Math.PI * 2; face(Math.cos(a) * (DISC_R + 2), Math.sin(a) * (DISC_R + 2), 0, 0); }
        return out.filter(s => !(s.z > LINE_Z - 4 && Math.abs(s.x) < 40));     // keep clear of the line-up
    }

    // ------------------------------------------------ the line-up
    function lineUp() {
        saved = { players: [], officials: [], ball: ball ? ball.visible : true };
        const place = (p, x, z) => {
            const u = p.userData;
            const labels = p.children.filter(c => c.isSprite && c.visible);      // a star's name under his feet
            labels.forEach(c => { c.visible = false; });
            saved.players.push({ p, x: p.position.x, z: p.position.z, ry: u.rig ? u.rig.body.rotation.y : 0, labels,
                arrow: u.arrow ? u.arrow.visible : null, bar: u.staminaBar ? u.staminaBar.bar.visible : null });
            p.position.set(x, 0, z);
            if (u.rig) u.rig.body.rotation.y = 0;               // facing the main stand
            if (u.arrow) u.arrow.visible = false;
            if (u.staminaBar) u.staminaBar.bar.visible = false;
        };
        const order = (list) => [...list.slice(1), list[0]];     // the keeper at the end of the line
        order(team1Players).forEach((p, k) => place(p, -9 - k * 5.2, LINE_Z));
        order(team2Players).forEach((p, k) => place(p, 9 + k * 5.2, LINE_Z));
        const off = typeof REF !== 'undefined' ? REF.officials : null;
        if (off) [[off.arL, -4.2], [off.ref, 0], [off.arR, 4.2]].forEach(([o, x]) => {
            if (!o) return;
            saved.officials.push({ o, x: o.position.x, z: o.position.z, ry: o.userData.rig ? o.userData.rig.body.rotation.y : 0 });
            o.position.set(x, 0, LINE_Z);
            if (o.userData.rig) o.userData.rig.body.rotation.y = 0;
        });
        if (ball) { ball.visible = false; if (ball.userData.shadow) ball.userData.shadow.visible = false; }
    }
    function unLineUp() {
        if (!saved) return;
        saved.players.forEach(s => {
            const u = s.p.userData;
            s.p.position.set(s.x, 0, s.z);
            if (u.rig) u.rig.body.rotation.y = s.ry;
            if (u.arrow && s.arrow !== null) u.arrow.visible = s.arrow;
            if (u.staminaBar && s.bar !== null) u.staminaBar.bar.visible = s.bar;
            s.labels.forEach(c => { c.visible = true; });
        });
        saved.officials.forEach(s => {
            s.o.position.set(s.x, 0, s.z);
            if (s.o.userData.rig) s.o.userData.rig.body.rotation.y = s.ry;
        });
        if (ball) { ball.visible = saved.ball; if (ball.userData.shadow) ball.userData.shadow.visible = true; }
        saved = null;
    }

    // ------------------------------------------------ the stadium's cut-away
    // A match cuts the near stand out of the model so the main camera sees the
    // pitch (dressStadium). The first shot looks from behind a goal: then the
    // near stand stays and the end stand behind that goal goes instead, as in
    // the keeper's view. The planes are shared by all the model's materials.
    function findClip() {
        const sets = new Set(), mats = new Set();
        scene.traverse(o => {
            if (!o.isMesh || !o.material) return;
            (Array.isArray(o.material) ? o.material : [o.material]).forEach(m => {
                if (Array.isArray(m.clippingPlanes) && m.clippingPlanes.length >= 3 && m.clipIntersection) { sets.add(m.clippingPlanes); mats.add(m); }
            });
        });
        if (!sets.size) return null;
        const extra = new THREE.Plane(new THREE.Vector3(0, 0, 1), -1e6);     // off until the first shot needs it
        const lists = [...sets];
        lists.forEach(l => l.push(extra));
        // the plane that ends the cut behind the -x goal (normal -x)
        const xs = [...new Set(lists.map(l => l.find(pl => pl.normal.x < -0.99)).filter(Boolean))];
        return { lists, extra, xs: xs.map(pl => ({ pl, was: pl.constant })), mats: [...mats] };
    }
    function clipFor(n) {
        if (!clip && !clipTried && !waiting) { clipTried = true; clip = findClip(); if (clip) clip.mats.forEach(m => { m.needsUpdate = true; }); }
        if (!clip) return;
        const behindGoal = n === 1;
        clip.extra.constant = behindGoal ? -(FIELD_L / 2 + 5.5) : -1e6;
        clip.xs.forEach(x => { x.pl.constant = behindGoal ? -(FIELD_W / 2 + 75) : x.was; });
    }
    function unClip() {
        if (!clip) return;
        clip.xs.forEach(x => { x.pl.constant = x.was; });
        clip.lists.forEach(l => { const i = l.indexOf(clip.extra); if (i >= 0) l.splice(i, 1); });
        clip.mats.forEach(m => { m.needsUpdate = true; });
        clip = null;
    }

    // ------------------------------------------------ the shots
    const V = (x, y, z) => new THREE.Vector3(x, y, z);
    const ease = (a) => a * a * (3 - 2 * a);
    function shotAt(time) {
        if (time < SHOT_2) {
            const a = ease(time / SHOT_2);
            return { n: 1, fov: 48, pos: V(-FIELD_W / 2 - 62, 82, 30).lerp(V(-FIELD_W / 2 - 46, 72, 24), a), look: V(18, 0, -2).lerp(V(14, 0, -2), a) };
        }
        if (time < SHOT_3) {
            const a = ease((time - SHOT_2) / (SHOT_3 - SHOT_2));
            const x = -32 + 64 * a;
            return { n: 2, fov: 42, pos: V(x, 5.2, LINE_Z + 18), look: V(x * 0.94, 3.9, LINE_Z) };
        }
        const a = ease(Math.min(1, (time - SHOT_3) / (END - SHOT_3)));
        return { n: 3, fov: 50, pos: V(0, 88, 158).lerp(V(0, 80, 140), a), look: V(0, 0, -4) };
    }
    function placeCam(s) {
        // the shots are framed for a wide screen: on a narrower one the lens
        // widens so the sides stay in (as the match camera does)
        const aspect = window.innerWidth / Math.max(1, window.innerHeight);
        if (camera.aspect !== aspect) camera.aspect = aspect;
        const fov = aspect >= 1.6 ? s.fov
            : Math.min(90, 2 * Math.atan(Math.tan(s.fov * Math.PI / 360) * 1.6 / aspect) * 180 / Math.PI);
        if (camera.fov !== fov || camera.aspect !== aspect) { camera.fov = fov; camera.updateProjectionMatrix(); }
        camera.position.copy(s.pos);
        camera.lookAt(s.look);
    }

    // ------------------------------------------------ the captions
    function buildUi() {
        if (ui) return ui;
        const el = (tag, cls, text) => { const n = document.createElement(tag); if (cls) n.className = cls; if (text) n.textContent = text; return n; };
        const root = el('div', 'ceremony'); root.hidden = true;
        const fade = el('div', 'ceremony__fade');
        const tag = el('div', 'ceremony__tag');
        const round = el('span', 'ceremony__round');
        tag.append(el('span', 'ceremony__wk', 'WK 2026'), round);
        const bar = el('div', 'ceremony__bar');
        const label = el('span', 'ceremony__label');
        const teams = el('div', 'ceremony__teams');
        const flagA = el('img', 'ceremony__flag'), flagB = el('img', 'ceremony__flag');
        flagA.alt = flagB.alt = '';
        const nameA = el('span', 'ceremony__name'), nameB = el('span', 'ceremony__name');
        const a = el('span', 'ceremony__team'); a.append(flagA, nameA);
        const b = el('span', 'ceremony__team'); b.append(nameB, flagB);
        teams.append(a, el('span', 'ceremony__vs', 'tegen'), b);
        const venue = el('span', 'ceremony__venue');
        bar.append(label, teams, venue);
        const skipBtn = el('button', 'ceremony__skip');
        skipBtn.type = 'button';
        skipBtn.append(document.createTextNode('Overslaan'), el('kbd', '', IS_TOUCH ? 'Tik' : 'Spatie'));
        root.append(fade, tag, bar, skipBtn);
        root.addEventListener('click', (e) => { e.preventDefault(); skip(); });
        $('game-screen').appendChild(root);
        ui = { root, fade, round, label, flagA, flagB, nameA, nameB, venue };
        return ui;
    }
    function fillUi(m) {
        const f = m.f;
        const [A, B] = f.kind === 'group' ? [f.home, f.away] : [f.a, f.b];
        ui.round.textContent = f.kind === 'group' ? `Groep ${f.letter || wkGroupOf(A)} · Speeldag ${f.md + 1}` : (WK_ROUND_NAME[wk.round] || 'Knock-out');
        ui.flagA.src = wkFlagSrc(A); ui.flagB.src = wkFlagSrc(B);
        ui.nameA.textContent = WK_TEAMS[A].name; ui.nameB.textContent = WK_TEAMS[B].name;
        const st = STADIUMS.find(x => x.id === m.stadium) || matchStadium();
        const city = wkFixtureCity(f);
        ui.venue.textContent = [st && st.name, city].filter(Boolean).join(' · ');
    }
    function setLabel(n) {
        ui.label.textContent = n === 1 ? 'Opening' : n === 2 ? 'De volksliederen' : 'Zo meteen de aftrap';
    }

    // ------------------------------------------------ start, frame, end
    async function start(done) {
        const m = STATE.wkMatch;
        if (!m || !scene) { done && done(); return; }
        on = true; t = 0; waitT = 0; waiting = true; shot = 0; onDone = done; clipTried = false;
        keyHandler = (e) => {
            if (!on) return;
            if (e.code === 'Space' || e.code === 'Enter' || e.code === 'Escape' || e.code === 'NumpadEnter') {
                e.preventDefault(); e.stopPropagation(); skip();
            }
        };
        window.addEventListener('keydown', keyHandler, { capture: true });
        buildUi(); fillUi(m); setLabel(1);
        ui.fade.style.opacity = '1';
        ui.root.hidden = false;
        $('game-screen').classList.add('is-ceremony');

        group = new THREE.Group();
        group.name = 'wk-ceremony';
        scene.add(group);
        lineUp();
        // the two flags: your side's over its own half, the other's over the other
        const codes = [STATE.p1.team === 1 ? m.me : m.opp, STATE.p1.team === 1 ? m.opp : m.me];
        // wait for both pictures, but not for ever: after 6 s the cloth goes down plain
        // and each flag is painted on it the moment its picture arrives
        const loads = codes.map(loadFlag);
        const imgs = await Promise.race([Promise.all(loads), new Promise(r => setTimeout(() => r(null), 6000))]);
        if (!on) return;                                  // skipped while the flags came in
        flags = codes.map((code, k) => {
            const img = imgs ? imgs[k] : null;
            const aspect = img && img.naturalWidth && img.naturalHeight ? img.naturalWidth / img.naturalHeight : 1.5;
            const fl = makeFlag(k === 0 ? -FLAG_X : FLAG_X, aspect);
            const tex = canvasTexture(flagCanvas(img, aspect));
            fl.mesh.material.map = tex;
            fl.mesh.material.needsUpdate = true;
            group.add(fl.mesh);
            if (!img) loads[k].then((late) => {
                if (!late || !on || fl.mesh.material.map !== tex) return;
                tex.image = flagCanvas(late, aspect);
                tex.needsUpdate = true;
            });
            return fl;
        });
        const disc = new THREE.Mesh(new THREE.CircleGeometry(DISC_R, 72),
            new THREE.MeshLambertMaterial({ map: canvasTexture(discCanvas()) }));
        disc.rotation.x = -Math.PI / 2;
        disc.rotation.z = -Math.PI / 2;                     // reads from behind the first shot's goal
        disc.position.y = 0.4;
        disc.name = 'wk-ceremony-disc';
        group.add(disc);
        vols = makeVolunteers(volunteerSpots());
        vols.meshes.forEach(mm => group.add(mm));
        frame(0);
    }

    function frame(dt) {
        if (!on) return;
        // hold the first picture until the stadium is in (or long enough)
        if (waiting) {
            waitT += dt;
            const ready = !$('stadium-loading') || $('stadium-loading').hidden;
            if ((ready && flags.length) || waitT > WAIT_MAX) waiting = false;
        } else t += dt;
        const s = shotAt(t);
        if (s.n !== shot) { shot = s.n; setLabel(shot); clipFor(shot); }
        else if (!clipTried && !waiting) clipFor(shot);
        placeCam(s);
        flags.forEach(f => rippleFlag(f, t + waitT));
        if (vols) moveVolunteers(t + waitT);
        // fade in at the start, out at the end
        const fade = waiting ? 1 : t < FADE ? 1 - t / FADE : t > END - FADE ? (t - (END - FADE)) / FADE : 0;
        ui.fade.style.opacity = String(Math.max(0, Math.min(1, fade)));
        if (t >= END) finish();
    }

    function skip() {
        if (!on) return;
        finish();
    }

    function finish() {
        if (!on) return;
        on = false;
        if (keyHandler) window.removeEventListener('keydown', keyHandler, { capture: true });
        keyHandler = null;
        unClip();
        unLineUp();
        if (group) {
            group.traverse(o => {
                if (o.geometry) o.geometry.dispose();
                if (o.material) { if (o.material.map) o.material.map.dispose(); o.material.dispose(); }
            });
            scene.remove(group);
        }
        group = null; flags = []; vols = null;
        if (ui) { ui.root.hidden = true; ui.fade.style.opacity = '0'; }
        $('game-screen').classList.remove('is-ceremony');
        if (typeof clearAllKeys === 'function') clearAllKeys();
        positionForKickoff();
        applyGameplayCamera();
        const cb = onDone; onDone = null;
        if (cb) cb();
    }

    return { start, frame, skip, active: () => on };
})();
