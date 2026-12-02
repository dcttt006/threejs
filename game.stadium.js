// =====================================================
// PITCH ROYALE — Stadium systems
// Stadium picker, preview and imported stadium rendering
// =====================================================

// ----------- STADIUM DOWNLOADS -----------
// Each model is downloaded once and kept as raw bytes, so the picker, the
// match and a rematch never fetch it twice. The chosen stadium starts
// downloading as soon as the start screen is up, so it is usually there by
// kick-off. Only the last few downloads are kept, to spare a phone's memory.
const STADIUM_BYTES = new Map();      // file -> Promise<ArrayBuffer>
const STADIUM_PROGRESS = new Map();   // file -> 0..1 while downloading
const STADIUM_KEEP = 3;

function fetchStadium(file) {
    if (STADIUM_BYTES.has(file)) {
        const p = STADIUM_BYTES.get(file);
        STADIUM_BYTES.delete(file);           // most recently used goes last
        STADIUM_BYTES.set(file, p);
        return p;
    }
    STADIUM_PROGRESS.set(file, 0);
    const p = new Promise((resolve, reject) => {
        const loader = new THREE.FileLoader();
        loader.setResponseType('arraybuffer');
        loader.load(file,
            (buf) => { STADIUM_PROGRESS.set(file, 1); resolve(buf); },
            (ev) => { if (ev.lengthComputable && ev.total > 0) STADIUM_PROGRESS.set(file, ev.loaded / ev.total); },
            (err) => { STADIUM_BYTES.delete(file); STADIUM_PROGRESS.delete(file); reject(err); });
    });
    STADIUM_BYTES.set(file, p);
    while (STADIUM_BYTES.size > STADIUM_KEEP) STADIUM_BYTES.delete(STADIUM_BYTES.keys().next().value);
    return p;
}

// A fresh copy of the model (the match changes its geometry, so it never
// shares one with the picker).
function loadStadiumModel(stadium) {
    return fetchStadium(stadium.file).then((buf) => new Promise((resolve, reject) => {
        const dir = stadium.file.slice(0, stadium.file.lastIndexOf('/') + 1);
        new THREE.GLTFLoader().parse(buf, dir, resolve, reject);
    }));
}

function preloadSelectedStadium() {
    const st = getSelectedStadium();
    if (st.file && typeof THREE.FileLoader === 'function') fetchStadium(st.file).catch(() => {});
}

// ----------- SKY -----------
// Most stadiums are played at night under a dark sky. A stadium with the
// afternoon sun baked in (catalog look.sky: [overhead, horizon], sRGB) gets a
// day sky instead: deep blue overhead, paler towards the horizon.
function isBackdrop(o) {
    for (; o; o = o.parent) if (o.name === 'StadiumBackdrop') return true;
    return false;
}
function stadiumSkyMesh(stadium, radius) {
    const geo = new THREE.SphereGeometry(radius, 32, 16);
    const sky = stadium && stadium.look && stadium.look.sky;
    if (!sky) {
        return new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ color: new THREE.Color(0x0b1220).convertSRGBToLinear(), side: THREE.BackSide, fog: false }));
    }
    const top = new THREE.Color(sky[0]).convertSRGBToLinear(), low = new THREE.Color(sky[1]).convertSRGBToLinear();
    const pos = geo.attributes.position, col = new Float32Array(pos.count * 3), c = new THREE.Color();
    for (let i = 0; i < pos.count; i++) {
        const t = Math.max(0, pos.getY(i) / radius);
        c.copy(low).lerp(top, Math.pow(t, 0.55));
        col[i * 3] = c.r; col[i * 3 + 1] = c.g; col[i * 3 + 2] = c.b;
    }
    geo.setAttribute('color', new THREE.BufferAttribute(col, 3));
    const mat = new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide, fog: false });
    mat.toneMapped = false;                         // the colours as given, like the baked stadium under it
    return new THREE.Mesh(geo, mat);
}

// ----------- STADIUM PICKER -----------
// Two steps on one screen: first the competitions as tiles, then the
// stadiums of the one you open, with the 3D model; on a big screen the other
// competitions stay in a strip on the left, so you can switch without going
// back. Terug (or Escape) on the stadiums goes back to the competitions.
let stadiumPickerIdx = 0;            // index in STADIUMS of the stadium shown
let pickerStep = 'leagues';          // 'leagues' | 'stadiums'
let pickerLeague = null;             // the open competition (from stadiumLeagues())
let pickerTile = 0;                  // the highlighted tile in step 1
let pickerFor = null;                // picking for a game that starts right after: { brand, title, button, start }

function bindStadium() {
    const back    = $('stadium-back');
    const confirm = $('stadium-confirm');

    back?.addEventListener('click', () => {
        if (pickerStep === 'stadiums') showLeagueTiles();
        else history.back();
    });
    // Dak open / Dak dicht, for a stadium with a retractable roof
    document.querySelectorAll('#stadium-roof [data-roof]').forEach((b) => b.addEventListener('click', () => {
        setStadiumRoofClosed(b.dataset.roof === 'closed');
        STADIUM_PREVIEW.refreshRoof();
        renderRoofButtons(STADIUMS[stadiumPickerIdx]);
    }));
    confirm?.addEventListener('click', () => {
        const stadium = STADIUMS[stadiumPickerIdx];
        if (stadium) {
            setSelectedStadium(stadium.id);
            updateLaunchStadiumLabel();
            preloadSelectedStadium();
        }
        if (stadium && pickerFor) { pickerFor.start(); return; }
        history.back();
    });

    // keyboard nav, scoped to the picker screen
    document.addEventListener('keydown', (e) => {
        if (STATE.screen !== 'stadium') return;
        const onButton = e.target instanceof Element && !!e.target.closest('button');
        if (e.code === 'Escape') { e.preventDefault(); back?.click(); return; }
        if (pickerStep === 'leagues') {
            const n = stadiumLeagues().length, cols = leagueColumns();
            const step = { ArrowLeft: -1, ArrowRight: 1, ArrowUp: -cols, ArrowDown: cols }[e.code];
            if (step) {
                e.preventDefault();
                pickerTile = Math.max(0, Math.min(n - 1, pickerTile + step));
                renderLeagueTiles(true);
            } else if (e.code === 'Enter' && !onButton) {
                e.preventDefault();
                openLeague(stadiumLeagues()[pickerTile].id);
            }
            return;
        }
        if (e.code === 'ArrowUp')                                   { e.preventDefault(); navigateStadium(-1); }
        else if (e.code === 'ArrowDown')                            { e.preventDefault(); navigateStadium(+1); }
        else if (e.code === 'ArrowLeft' || e.code === 'ArrowRight') { e.preventDefault(); switchLeague(e.code === 'ArrowLeft' ? -1 : 1); }
        // a focused button handles its own Enter; anywhere else Enter confirms
        else if (e.code === 'Enter' && !onButton)                   { e.preventDefault(); confirm?.click(); }
    });
}

// the competition a stadium is in
function leagueOf(stadiumId) {
    return stadiumLeagues().find(l => l.list.some(s => s.id === stadiumId)) || stadiumLeagues()[0];
}

// how many tiles a row of the grid holds (for the arrow keys)
function leagueColumns() {
    const grid = $('stadium-leagues');
    if (!grid) return 1;
    return Math.max(1, getComputedStyle(grid).gridTemplateColumns.split(' ').filter(Boolean).length);
}

// with `purpose` (Jij bent de VAR) it opens on the stadiums, at the one you have
// now, and the button starts that game there
function openStadiumPicker(purpose) {
    pickerFor = purpose && purpose.start ? purpose : null;
    setText('stadium-brand', pickerFor ? pickerFor.brand : 'Pitch Royale');
    const sel = getSelectedStadium();
    stadiumPickerIdx = Math.max(0, STADIUMS.findIndex(s => s.id === sel.id));
    pickerTile = Math.max(0, stadiumLeagues().findIndex(l => l.id === leagueOf(sel.id).id));
    gotoScreen('stadium', { replace: !!(pickerFor && pickerFor.replace) });
    if (pickerFor) openLeague(leagueOf(sel.id).id);
    else showLeagueTiles();
}

// step 1: the competitions
function showLeagueTiles() {
    pickerStep = 'leagues';
    STADIUM_PREVIEW.detach();
    $('stadium-pick').hidden = true;
    $('stadium-leagues').hidden = false;
    $('stadium-sub').hidden = true;
    setText('stadium-title', 'Competitie kiezen');
    renderLeagueTiles(true);
}

function flagImg(code, cls) {
    if (!code) return null;
    const img = document.createElement('img');
    img.className = cls;
    img.src = `media/flags/${code}.svg`;
    img.alt = '';
    return img;
}

function renderLeagueTiles(focus) {
    const grid = $('stadium-leagues');
    if (!grid) return;
    const leagues = stadiumLeagues();
    const chosenId = getSelectedStadium().id;
    grid.replaceChildren(...leagues.map((l, i) => {
        const tile = document.createElement('button');
        tile.type = 'button';
        tile.className = 'league-tile' + (i === pickerTile ? ' is-active' : '');
        const name = document.createElement('span');
        name.className = 'league-tile__name';
        name.textContent = l.name;
        const count = document.createElement('span');
        count.className = 'league-tile__n';
        count.textContent = String(l.list.length);
        count.title = l.list.length === 1 ? '1 stadion' : `${l.list.length} stadions`;
        const land = document.createElement('span');
        land.className = 'league-tile__land';
        const flag = flagImg(l.flag, 'league-flag');
        if (flag) land.append(flag);
        land.append(l.land);
        const names = document.createElement('span');
        names.className = 'league-tile__stadiums';
        l.list.forEach((s, k) => {
            if (k) names.append(' · ');
            const b = document.createElement(s.id === chosenId ? 'b' : 'span');
            b.textContent = s.name;
            names.append(b);
        });
        tile.append(name, count, land, names);
        tile.addEventListener('click', () => { pickerTile = i; openLeague(l.id); });
        return tile;
    }));
    if (focus) grid.children[pickerTile]?.focus({ preventScroll: true });
    grid.children[pickerTile]?.scrollIntoView({ block: 'nearest' });
}

// step 2: the stadiums of one competition
function openLeague(id) {
    const leagues = stadiumLeagues();
    pickerLeague = leagues.find(l => l.id === id) || leagues[0];
    pickerTile = leagues.indexOf(pickerLeague);
    pickerStep = 'stadiums';
    // the chosen stadium if it is in here, else the first of the competition
    const cur = STADIUMS[stadiumPickerIdx];
    const inside = pickerLeague.list.find(s => s.id === getSelectedStadium().id) || (cur && pickerLeague.list.includes(cur) ? cur : pickerLeague.list[0]);
    stadiumPickerIdx = STADIUMS.indexOf(inside);
    $('stadium-leagues').hidden = true;
    // shown first, so the viewer has real dimensions when the 3D preview measures itself
    $('stadium-pick').hidden = false;
    setText('stadium-title', pickerFor ? pickerFor.title : pickerLeague.name);
    const sub = $('stadium-sub');
    sub.hidden = false;
    setText('stadium-sub', `${pickerFor ? pickerLeague.name + ' · ' : ''}${pickerLeague.land} · ${pickerLeague.list.length === 1 ? '1 stadion' : pickerLeague.list.length + ' stadions'}`);
    renderLeagueStrip();
    renderStadiumList(true);
    renderStadiumCard(stadiumPickerIdx);
}

function switchLeague(delta) {
    const leagues = stadiumLeagues();
    const i = leagues.findIndex(l => l.id === pickerLeague.id);
    openLeague(leagues[(i + delta + leagues.length) % leagues.length].id);
}

// the other competitions, down the left on a big screen
function renderLeagueStrip() {
    const strip = $('stadium-strip');
    if (!strip) return;
    strip.replaceChildren(...stadiumLeagues().map((l) => {
        const b = document.createElement('button');
        b.type = 'button';
        b.className = 'league-strip__item' + (l.id === pickerLeague.id ? ' is-active' : '');
        if (l.id === pickerLeague.id) b.setAttribute('aria-current', 'true');
        const flag = flagImg(l.flag, 'league-flag');
        if (flag) b.append(flag);
        const name = document.createElement('span');
        name.className = 'league-strip__name';
        name.textContent = l.name;
        const n = document.createElement('span');
        n.className = 'league-strip__n';
        n.textContent = String(l.list.length);
        b.append(name, n);
        b.addEventListener('click', (e) => { if (e.detail > 0) b.blur(); openLeague(l.id); });
        return b;
    }));
    strip.querySelector('.is-active')?.scrollIntoView({ block: 'nearest' });
}

function navigateStadium(delta) {
    const list = pickerLeague ? pickerLeague.list : STADIUMS;
    if (list.length <= 1) return;
    const i = Math.max(0, list.indexOf(STADIUMS[stadiumPickerIdx]));
    selectStadiumIndex(STADIUMS.indexOf(list[(i + delta + list.length) % list.length]));
}

function selectStadiumIndex(idx) {
    stadiumPickerIdx = idx;
    renderStadiumCard(idx);
    renderStadiumList();
}

// The list on the right: one row per stadium of the open competition (its
// name, the club under it, the seats), built when the competition changes and
// then only re-flagged, so a row keeps keyboard focus while you move through it.
function renderStadiumList(rebuild) {
    const list = $('stadium-list');
    if (!list || !pickerLeague) return;

    if (rebuild || list.dataset.league !== pickerLeague.id) {
        list.dataset.league = pickerLeague.id;
        list.replaceChildren(...pickerLeague.list.map((s, i) => {
            const row = document.createElement('button');
            row.type = 'button';
            row.className = 'stadium-row';
            row.dataset.idx = String(STADIUMS.indexOf(s));
            const cell = (cls, text) => {
                const el = document.createElement('span');
                el.className = cls;
                el.textContent = text;
                return el;
            };
            const name = cell('stadium-row__name', s.name);
            name.append(cell('stadium-row__club', s.club));
            row.append(
                cell('stadium-row__num', String(i + 1)),
                name,
                cell('stadium-row__tag', 'gekozen'),
                cell('stadium-row__cap', s.capacity),
            );
            row.addEventListener('click', (e) => {
                // after a mouse click, hand focus back so Enter confirms
                if (e.detail > 0) row.blur();
                selectStadiumIndex(STADIUMS.indexOf(s));
            });
            return row;
        }));
    }

    const chosenId = getSelectedStadium().id;
    [...list.children].forEach((row) => {
        const idx = +row.dataset.idx;
        const active = idx === stadiumPickerIdx;
        row.classList.toggle('is-active', active);
        row.classList.toggle('is-chosen', STADIUMS[idx].id === chosenId);
        if (active) {
            row.setAttribute('aria-current', 'true');
            row.scrollIntoView({ block: 'nearest' });
        } else {
            row.removeAttribute('aria-current');
        }
    });
}

function renderRoofButtons(stadium) {
    const seg = $('stadium-roof');
    if (!seg) return;
    seg.hidden = !(stadium && stadium.roof);
    const closed = stadiumRoofClosed();
    seg.querySelectorAll('[data-roof]').forEach((b) => {
        const on = (b.dataset.roof === 'closed') === closed;
        b.classList.toggle('active', on);
        b.setAttribute('aria-checked', on ? 'true' : 'false');
    });
}

function setText(id, value) {
    const el = $(id);
    if (el && el.textContent !== value) el.textContent = value;
}

// Caption under the 3D view + the preview itself.
function renderStadiumCard(idx) {
    const stadium = STADIUMS[idx];
    if (!stadium) return;
    const isChosen = stadium.id === getSelectedStadium().id;

    setText('stadium-name', stadium.name);
    setText('stadium-club', [stadium.club, stadium.city].filter(Boolean).join(' · '));
    setText('stadium-cap', `${stadium.capacity} plaatsen`);
    setText('stadium-confirm', pickerFor ? pickerFor.button : isChosen ? 'Dit stadion houden' : 'Dit stadion kiezen');
    renderRoofButtons(stadium);

    const slot = $('stadium-viewer');
    if (!slot) return;
    if (stadium.file && typeof THREE.GLTFLoader === 'function') {
        STADIUM_PREVIEW.show(stadium, slot);
    } else {
        STADIUM_PREVIEW.detach();
    }
}

// ----------- stadium picker preview (live .glb viewer) -----------
// Renders the selected stadium's .glb inside the picker card with
// drag-to-rotate (OrbitControls), idle auto-rotate, and per-stadium model
// caching. One persistent renderer is reused across cards to avoid
// re-allocating a WebGL context every navigation.
const STADIUM_PREVIEW = (() => {
    let renderer, scene, camera, controls;
    let raf = 0;
    let host = null;            // current viewer slot in the DOM
    let currentId = null;       // id of stadium currently in the scene
    let model = null;           // active THREE.Object3D
    let resizeObs = null;
    const cache = new Map();    // stadium.id -> prepared THREE.Object3D
    const inflight = new Map(); // stadium.id -> Promise (avoid double-fetch)
    let autoRotateResumeT = 0;

    function ensureRenderer() {
        if (renderer) return;
        if (typeof THREE.OrbitControls !== 'function') {
            console.warn('OrbitControls missing — stadium preview disabled');
            return;
        }
        renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true });
        renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
        renderer.outputEncoding = THREE.sRGBEncoding;
        renderer.toneMapping = THREE.ACESFilmicToneMapping;
        renderer.toneMappingExposure = 1.05;
        renderer.domElement.classList.add('stadium-card__viewer-canvas');

        scene = new THREE.Scene();

        // soft night-stadium lighting — hemi for ambient + key + fill
        scene.add(new THREE.HemisphereLight(0xfff1d6, 0x0a1612, 0.85));
        const key = new THREE.DirectionalLight(0xffffff, 1.1);
        key.position.set(180, 240, 140);
        scene.add(key);
        const fill = new THREE.DirectionalLight(0x88e5ff, 0.35);
        fill.position.set(-180, 90, -140);
        scene.add(fill);

        camera = new THREE.PerspectiveCamera(36, 1, 0.5, 8000);
        camera.position.set(0, 80, 220);

        controls = new THREE.OrbitControls(camera, renderer.domElement);
        controls.enableDamping = true;
        controls.dampingFactor = 0.085;
        controls.enablePan = false;
        controls.rotateSpeed = 0.85;
        controls.zoomSpeed = 0.7;
        controls.minPolarAngle = Math.PI * 0.18;
        controls.maxPolarAngle = Math.PI * 0.495; // never below ground
        controls.autoRotate = true;
        controls.autoRotateSpeed = 0.55;

        // pause auto-rotate while the user is interacting; resume after a beat
        controls.addEventListener('start', () => {
            controls.autoRotate = false;
            host?.classList.add('is-grabbing');
        });
        controls.addEventListener('end', () => {
            host?.classList.remove('is-grabbing');
            clearTimeout(autoRotateResumeT);
            autoRotateResumeT = setTimeout(() => { controls.autoRotate = true; }, 3500);
        });
    }

    function loop() {
        raf = 0;
        if (!renderer || !host) return;
        controls.update();
        renderer.render(scene, camera);
        raf = requestAnimationFrame(loop);
    }

    function resize() {
        if (!renderer || !host) return;
        const r = host.getBoundingClientRect();
        // host can be 0×0 momentarily if the picker screen is in the middle of
        // unhiding — ResizeObserver will fire again with real dims, so just
        // bail rather than configuring a zero-sized framebuffer.
        if (r.width < 1 || r.height < 1) return;
        const w = Math.max(1, Math.floor(r.width));
        const h = Math.max(1, Math.floor(r.height));
        renderer.setSize(w, h, false);
        camera.aspect = w / h;
        camera.updateProjectionMatrix();
    }

    function frameModel(obj) {
        // the stadium itself, not the scenery behind it (a model's
        // 'StadiumBackdrop', such as the Montjuïc hill), decides the framing
        obj.updateMatrixWorld(true);
        const bbox = new THREE.Box3();
        obj.traverse((c) => { if (c.isMesh && !isBackdrop(c)) bbox.expandByObject(c); });
        if (bbox.isEmpty()) {
            console.warn('stadium preview: bbox empty', obj);
            return;
        }
        const size   = bbox.getSize(new THREE.Vector3());
        const center = bbox.getCenter(new THREE.Vector3());

        // pick a flattering "stadium tour" angle: ~22° elevation, ~32° azimuth
        const elev = Math.PI * 0.12;
        const azim = Math.PI * 0.18;

        const halfFovV = (camera.fov * Math.PI / 180) * 0.5;
        const halfFovH = Math.atan(Math.tan(halfFovV) * Math.max(0.1, camera.aspect));

        // proper fit-to-frustum: project the model footprint and stand far
        // enough back that the worst-case axis (horizontal or vertical) fits.
        // Using only the bounding sphere over-reserved space because stadiums
        // are very flat — vertical headroom was wasted, leaving the model
        // looking small in the frame.
        const footprintR = Math.hypot(size.x, size.z) * 0.5;
        const distH = footprintR / Math.tan(halfFovH);
        const distV = (size.y * 0.5 + footprintR * Math.sin(elev)) / Math.tan(halfFovV);
        const dist  = Math.max(distH, distV, 1) * 0.96;

        const off  = new THREE.Vector3(
            Math.sin(azim) * Math.cos(elev),
            Math.sin(elev),
            Math.cos(azim) * Math.cos(elev),
        ).multiplyScalar(dist);

        // aim a little under the middle: seen from above the near wall hangs
        // low in the frame, and this lifts the whole stadium clear of the name bar
        const aim = center.clone();
        aim.y -= footprintR * 0.16;
        controls.target.copy(aim);
        camera.position.copy(aim).add(off);

        // adapt clipping to the model's scale so we can't accidentally clip
        // tiny models (mm-scale exports) or huge ones (km-scale exports)
        camera.near = Math.max(0.05, dist * 0.005);
        camera.far  = dist * 60;
        camera.updateProjectionMatrix();

        const sphereR = Math.max(size.length() * 0.5, 1);
        controls.minDistance = sphereR * 0.6;
        controls.maxDistance = sphereR * 4.5;
        controls.update();
    }

    function prepareModel(gltf, stadium) {
        const obj = gltf.scene;
        obj.rotation.y = stadium.rotateY ?? 0;
        // the scenery behind a stadium (the Montjuïc hill) is for the match
        // camera; seen from above here it would only cover the stadium
        obj.traverse((c) => { if (c.name === 'StadiumBackdrop') c.visible = false; });
        applyStadiumRoof(obj, stadium);
        // its big screens before kick-off: 00:00 and 0-0
        if (typeof STADIUM_SCREEN !== 'undefined' && STADIUM_SCREEN.attach(obj, stadium.screen, stadium.screenLogo)) STADIUM_SCREEN.update('00:00', 0, 0);

        // The catalog's colorScale exists to blend stadiums into the night-time
        // gameplay scene; in the picker we want them to look vivid, so we skip
        // it and only damp absurd metalness / emissive bakes.
        obj.traverse((c) => {
            if (!c.isMesh) return;
            c.castShadow = false;
            c.receiveShadow = false;
            // light baked into the model: shown as it is, not lit a second time
            if (stadium.look && stadium.look.baked) {
                const gain = stadium.look.gain ?? 1;
                const swap = (m) => {
                    const b = new THREE.MeshBasicMaterial({
                        map: m.map || null,
                        color: (m.color ? m.color.clone() : new THREE.Color(1, 1, 1)).multiplyScalar(gain),
                        vertexColors: m.vertexColors,
                        transparent: m.transparent, opacity: m.opacity, alphaTest: m.alphaTest,
                        side: m.side, depthWrite: m.depthWrite,
                    });
                    b.toneMapped = false;
                    return b;
                };
                c.material = Array.isArray(c.material) ? c.material.map(swap) : swap(c.material);
                return;
            }
            const mats = Array.isArray(c.material) ? c.material : (c.material ? [c.material] : []);
            mats.forEach(m => {
                if (m.emissive && m.emissiveIntensity > 1) m.emissiveIntensity = 0.55;
                if (m.metalness !== undefined) m.metalness = tameMetalness(m, 0.5);
            });
        });
        return obj;
    }

    function loadStadium(stadium) {
        if (cache.has(stadium.id)) return Promise.resolve(cache.get(stadium.id));
        if (inflight.has(stadium.id)) return inflight.get(stadium.id);
        // real download progress for the "Stadion laden" message
        const tick = setInterval(() => {
            if (!host || currentId !== stadium.id) return;
            const f = STADIUM_PROGRESS.get(stadium.file);
            if (f !== undefined && f < 1) host.dataset.progress = Math.round(f * 100) + '%';
        }, 200);
        const p = loadStadiumModel(stadium)
            .then((gltf) => { const o = prepareModel(gltf, stadium); cache.set(stadium.id, o); return o; })
            .finally(() => clearInterval(tick));
        inflight.set(stadium.id, p);
        p.finally(() => inflight.delete(stadium.id));
        return p;
    }

    function setModel(obj) {
        if (model && model !== obj) scene.remove(model);
        model = obj;
        if (!scene.children.includes(model)) scene.add(model);
        frameModel(model);
    }

    function show(stadium, slot) {
        ensureRenderer();
        if (!renderer) {
            // OrbitControls / WebGL unavailable — leave the silhouette visible
            slot.classList.add('is-unsupported');
            return;
        }

        // attach the persistent canvas into the new card slot
        if (host !== slot) {
            host = slot;
            if (renderer.domElement.parentNode !== slot) {
                slot.appendChild(renderer.domElement);
            }
            if (resizeObs) resizeObs.disconnect();
            resizeObs = new ResizeObserver(resize);
            resizeObs.observe(slot);
        }
        resize();

        // swap models if the stadium changed
        if (currentId !== stadium.id) {
            currentId = stadium.id;
            slot.classList.add('is-loading');
            slot.classList.remove('is-ready', 'is-failed');
            delete slot.dataset.progress;
            if (model) { scene.remove(model); model = null; }

            loadStadium(stadium)
                .then((obj) => {
                    if (currentId !== stadium.id) return; // user already moved on
                    setModel(obj);
                    slot.classList.remove('is-loading');
                    slot.classList.add('is-ready');
                    delete slot.dataset.progress;
                })
                .catch((err) => {
                    console.warn(`stadium preview "${stadium.id}" failed to load`, err);
                    if (currentId !== stadium.id) return;
                    slot.classList.remove('is-loading');
                    slot.classList.add('is-failed');
                });
        } else if (model) {
            // same stadium re-mounted (after card re-render) — just reframe
            if (!scene.children.includes(model)) scene.add(model);
            slot.classList.add('is-ready');
        }

        // restart the render loop now that we have a host again
        if (!raf) raf = requestAnimationFrame(loop);
    }

    function detach() {
        // stop rendering & let the canvas live off-DOM until next mount
        if (raf) { cancelAnimationFrame(raf); raf = 0; }
        if (resizeObs) { resizeObs.disconnect(); resizeObs = null; }
        clearTimeout(autoRotateResumeT);
        if (renderer && renderer.domElement.parentNode) {
            renderer.domElement.parentNode.removeChild(renderer.domElement);
        }
        host = null;
    }

    // the roof of the stadium on show, after Dak open / Dak dicht
    function refreshRoof() {
        const stadium = STADIUMS.find(s => s.id === currentId);
        if (model && stadium) applyStadiumRoof(model, stadium);
    }

    return { show, detach, refreshRoof };
})();

// ----------- stadium model -----------
// The match is played on the stadium's own pitch. Each model is turned and
// scaled so the painted lines of its pitch land exactly on the lines the
// game plays by (FIELD_W x FIELD_L around the origin, grass at y = 0). Our
// drawn pitch (buildField in game.js) only shows when there is no usable
// model pitch.
let stadiumLoadToken = 0;

function usesStadiumPitch(stadium) {
    return !!(stadium.file && stadium.pitch && !stadium.pitch.own && typeof THREE.GLTFLoader === 'function');
}

function buildStadium() {
    const stadium = matchStadium();
    const token = ++stadiumLoadToken;
    // play on the drawn pitch until the stadium (and its own grass) is in
    const ownPitch = scene.getObjectByName('own-pitch');
    if (ownPitch) ownPitch.visible = true;
    // a WK match without a World Cup stadium model: the built stand bowl
    if (STATE.wkMatch && stadium.screen !== 'wk' && typeof buildWkStadium === 'function') {
        $('stadium-loading') && ($('stadium-loading').hidden = true);
        buildWkStadium();
        return;
    }
    if (!stadium.file || !stadium.pitch || typeof THREE.GLTFLoader !== 'function') {
        buildStadiumFallback();
        return;
    }

    const badge = $('stadium-loading');
    const pct = $('stadium-loading-pct');
    const showProgress = () => {
        const f = STADIUM_PROGRESS.get(stadium.file);
        if (pct) pct.textContent = f === undefined || f >= 1 ? '' : Math.round(f * 100) + '%';
    };
    if (badge) badge.hidden = false;
    showProgress();
    const tick = setInterval(showProgress, 250);
    const done = () => { clearInterval(tick); if (badge && token === stadiumLoadToken) badge.hidden = true; };

    loadStadiumModel(stadium).then((gltf) => {
        done();
        // a newer match (or leaving the match) makes this load stale
        if (token !== stadiumLoadToken || STATE.screen !== 'playing') return;
        // a model's own goals are for looking at it; a match uses the game's
        const modelGoals = gltf.scene.getObjectByName('StadiumGoals');
        if (modelGoals) modelGoals.parent.remove(modelGoals);
        // the stadium's big screens show the live clock and score (game.screen.js)
        if (typeof STADIUM_SCREEN !== 'undefined') STADIUM_SCREEN.attach(gltf.scene, stadium.screen, stadium.screenLogo);
        applyStadiumRoof(gltf.scene, stadium);          // open or closed, as picked in Stadion kiezen
        const rig = fitStadiumToPitch(gltf.scene, stadium);
        if (!stadium.pitch.own) levelStadiumPitch(rig, stadium);
        dressStadium(rig, stadium);
        rig.userData.tag = 'stadium';
        scene.add(rig);
        if (ownPitch) ownPitch.visible = !usesStadiumPitch(stadium);
    }).catch((err) => {
        done();
        console.warn(`stadium "${stadium.id}" (${stadium.file}) failed to load — using the plain surroundings`, err);
        if (token !== stadiumLoadToken || STATE.screen !== 'playing') return;
        buildStadiumFallback();
    });
}

// Models come in every size and orientation, so each catalog entry says
// where its pitch is (measured once, top-down, in "rough fit" units: longest
// horizontal side scaled to 264, bounding-box centre on the origin, lowest
// point at y = 0):  pitch: { x, z, w, l, angle, y }
//   x, z   centre spot          w, l   goal line to goal line, touchline to touchline
//   angle  direction of the long axis, radians from +x towards +z
//   y      height of the grass
//   own    true: the model's pitch is unusable, w/l describe the green area
//          and our drawn pitch covers it
// Returns the group to add to the scene.
const ROUGH_SPAN = 264;

function fitStadiumToPitch(arena, stadium) {
    const p = stadium.pitch;

    // rough fit, exactly as the measurements were taken
    arena.updateMatrixWorld(true);
    let box = new THREE.Box3().setFromObject(arena);
    const size = box.getSize(new THREE.Vector3());
    arena.scale.multiplyScalar(ROUGH_SPAN / Math.max(size.x, size.z, 0.001));
    arena.updateMatrixWorld(true);
    box = new THREE.Box3().setFromObject(arena);
    const c = box.getCenter(new THREE.Vector3());
    arena.position.x -= c.x;
    arena.position.y -= box.min.y;
    arena.position.z -= c.z;

    // turn the long axis onto x (our goals) ...
    const turn = new THREE.Group();
    turn.rotation.y = p.angle;
    turn.add(arena);

    // ... then stretch along the pitch axes so its lines meet ours. Real
    // pitches differ a few percent in proportion, so x and z each get their
    // own factor; nobody sees that in the stands.
    let kx = FIELD_W / p.w, kz = FIELD_L / p.l;
    if (p.own) kx = kz = Math.max(kx, kz) * 1.03;
    const ky = (kx + kz) / 2;
    const cos = Math.cos(p.angle), sin = Math.sin(p.angle);
    const rig = new THREE.Group();
    rig.add(turn);
    rig.scale.set(kx, ky, kz);
    rig.position.set(
        -kx * (p.x * cos + p.z * sin),
        -ky * p.y - (p.own ? 0.25 : 0),      // unusable grass sits just under our own
        -kz * (-p.x * sin + p.z * cos)
    );
    rig.updateMatrixWorld(true);

    return rig;
}

// Scanned pitches are lumpy and never exactly at the measured height. Find
// the real grass level from the vertices in the middle of the pitch, put it
// on y = 0 and press the bumps flat, so boots and ball touch the grass.
// Layers keep their order (painted lines stay above the grass).
const PITCH_BAND = 1.6;       // what counts as "pitch surface" around the grass level
const PITCH_SQUASH = 0.03;

function levelStadiumPitch(rig, stadium) {
    // sink: scans whose grass droops towards the edges; that far below the
    // grass level still counts as pitch surface (else our ground hides it)
    const sink = (stadium && stadium.pitch && stadium.pitch.sink) || PITCH_BAND;
    const meshes = [];
    const seen = new Set();
    rig.traverse((o) => {
        let pos = o.isMesh && o.geometry && o.geometry.attributes.position;
        if (!pos || seen.has(o.geometry)) return;
        seen.add(o.geometry);
        // the models store positions as 16-bit integers (KHR_mesh_quantization,
        // to keep the downloads small), padded and so interleaved; turn them
        // into a plain float attribute that can be read and flattened here
        if (pos.isInterleavedBufferAttribute || !(pos.array instanceof Float32Array)) {
            const arr = pos.isInterleavedBufferAttribute ? pos.data.array : pos.array;
            const scale = !pos.normalized ? 1
                : 1 / (arr instanceof Int16Array ? 32767 : arr instanceof Uint16Array ? 65535 : arr instanceof Int8Array ? 127 : 255);
            const f = new Float32Array(pos.count * 3);
            for (let i = 0; i < pos.count; i++) {
                f[i * 3]     = Math.max(-1, pos.getX(i) * scale) || pos.getX(i) * scale;
                f[i * 3 + 1] = Math.max(-1, pos.getY(i) * scale) || pos.getY(i) * scale;
                f[i * 3 + 2] = Math.max(-1, pos.getZ(i) * scale) || pos.getZ(i) * scale;
            }
            if (!pos.normalized) for (let i = 0; i < pos.count; i++) { f[i*3] = pos.getX(i); f[i*3+1] = pos.getY(i); f[i*3+2] = pos.getZ(i); }
            pos = new THREE.BufferAttribute(f, 3);
            o.geometry.setAttribute('position', pos);
        }
        meshes.push(o);
    });

    // 1 — grass level: the most common height in the middle of the pitch
    const BIN = 0.05, RANGE = 4, bins = new Uint32Array(Math.ceil(RANGE * 2 / BIN));
    const v = new THREE.Vector3();
    meshes.forEach((o) => {
        const pos = o.geometry.attributes.position;
        for (let i = 0; i < pos.count; i++) {
            v.fromBufferAttribute(pos, i).applyMatrix4(o.matrixWorld);
            if (Math.abs(v.x) > FIELD_W * 0.4 || Math.abs(v.z) > FIELD_L * 0.4 || Math.abs(v.y) >= RANGE) continue;
            bins[Math.floor((v.y + RANGE) / BIN)]++;
        }
    });
    let best = -1, bestN = 0;
    for (let i = 1; i < bins.length - 1; i++) {
        const n = bins[i - 1] + bins[i] + bins[i + 1];
        if (n > bestN) { bestN = n; best = i; }
    }
    const level = best < 0 ? 0 : (best + 0.5) * BIN - RANGE;
    rig.position.y -= level;
    rig.updateMatrixWorld(true);

    // 2 — flatten everything near that level on and just around the pitch
    const inv = new THREE.Matrix4();
    const maxX = FIELD_W / 2 + 8, maxZ = FIELD_L / 2 + 6;
    meshes.forEach((o) => {
        const pos = o.geometry.attributes.position;
        inv.copy(o.matrixWorld).invert();
        let changed = false;
        for (let i = 0; i < pos.count; i++) {
            v.fromBufferAttribute(pos, i).applyMatrix4(o.matrixWorld);
            if (Math.abs(v.x) > maxX || Math.abs(v.z) > maxZ || v.y > PITCH_BAND || v.y < -sink) continue;
            v.y *= PITCH_SQUASH;
            v.applyMatrix4(inv);
            pos.setXYZ(i, v.x, v.y, v.z);
            changed = true;
        }
        if (changed) pos.needsUpdate = true;
    });
}

// Scans are often exported as "fully metal" (the glTF default when no value
// is written). Without an environment map that renders pitch black, as
// Anfield did. Real metal maps are kept, only capped.
function tameMetalness(m, cap) {
    if (!m.metalnessMap && m.metalness >= 0.9) return 0;
    return Math.min(cap, m.metalness);
}

function dressStadium(arena, stadium) {
    const colorScale = 0.9;
    // Cut a block out of every model: the column above the pitch and
    // everything from there towards the camera. That removes the near stand,
    // roofs and cables over the grass and the model's own goals and boards
    // (ours stand where the game needs them). The grass itself stays, unless
    // the model's pitch is unusable. With clipIntersection a fragment is
    // dropped only when it is on the negative side of all planes, i.e.
    // inside the block.
    const sideX = FIELD_W / 2 + 9;       // behind the goals and end boards
    const farZ = FIELD_L / 2 + 5.5;      // just behind the far board
    const block = [
        new THREE.Plane(new THREE.Vector3(1, 0, 0), -sideX),
        new THREE.Plane(new THREE.Vector3(-1, 0, 0), -sideX),
        new THREE.Plane(new THREE.Vector3(0, 0, -1), -farZ),
    ];
    // Alleen keeper: the camera is behind your goal, looking up the pitch, so
    // only the column over the pitch goes (the near stand stays), and behind
    // your goal everything between the camera and the pitch
    // (Latje trappen the same: from the pitch at the right-hand goal)
    if ((STATE.keeperMode || STATE.latje) && STATE.screen === 'playing') {
        const own = STATE.latje || STATE.p1.team === 1 ? -1 : 1;
        block[own < 0 ? 1 : 0].constant = -(FIELD_W / 2 + 45);
        block.push(new THREE.Plane(new THREE.Vector3(0, 0, 1), -farZ));
    }
    if (!stadium.pitch.own) block.push(new THREE.Plane(new THREE.Vector3(0, -1, 0), 0.3));
    const seen = new Set();
    const photo = new Map();          // lit material -> its unlit replacement (photo scans)
    const photoKept = new Map();      // the same, not cut away
    const keptMat = new Map();        // a lit material, uncut, for what hangs over the pitch
    // what a model hangs over the pitch on purpose (its live screens, their
    // boxes and the banners: 'StadiumScreens', 'StadiumHang') stays, high
    // above the play; everything else over the grass is cut away
    // (only where the catalog says so: hangOverPitch)
    const kept = (o) => { if (!stadium.hangOverPitch) return false; for (; o; o = o.parent) if (o.name === 'StadiumScreens' || o.name === 'StadiumHang') return true; return false; };
    const aniso = renderer ? renderer.capabilities.getMaxAnisotropy() : 1;

    arena.traverse((c) => {
        if (!c.isMesh || !c.material) return;
        c.castShadow = false;
        c.receiveShadow = false;
        const keep = kept(c);
        if (stadium.look && stadium.look.photo) {
            const cache = keep ? photoKept : photo;
            const swap = (m) => {
                if (!cache.has(m)) cache.set(m, photoMaterial(m, stadium.look, keep ? null : block));
                return cache.get(m);
            };
            c.material = Array.isArray(c.material) ? c.material.map(swap) : swap(c.material);
            return;
        }
        if (keep) {
            const own = (m) => { if (!keptMat.has(m)) keptMat.set(m, m.clone()); return keptMat.get(m); };
            c.material = Array.isArray(c.material) ? c.material.map(own) : own(c.material);
        }
        const mats = Array.isArray(c.material) ? c.material : [c.material];
        mats.forEach((m) => {
            if (seen.has(m)) return;
            seen.add(m);
            // textures stay sharp when the grass is seen at a low angle
            if (m.map) { m.map.anisotropy = aniso; m.map.needsUpdate = true; }
            // tame overly emissive baked-in lighting and mirror-like metal
            if (m.emissive && m.emissiveIntensity > 1) m.emissiveIntensity = 0.4;
            if (m.metalness !== undefined) m.metalness = tameMetalness(m, 0.4);
            if (colorScale !== 1 && m.color) m.color.multiplyScalar(colorScale);
            m.clippingPlanes = keep ? null : block;
            m.clipIntersection = true;
            m.needsUpdate = true;
        });
    });
}

// ----------- photo scans -----------
// Some stadiums are photogrammetry (Google Earth style): the daylight and
// the shadows of the stands are already in the photos. Lighting them again
// makes them dark and blotchy, so they are drawn unlit, with a colour grade
// from the catalog's look: { photo, gain, sat, contrast, grassLift,
// grassLevel (brightness of its sunlit grass), grassSat }.
// On the pitch itself the dark shadow patches in the photo are lifted to the
// brightness of the sunlit grass, so the model's own grass and lines stay
// but read as one even surface.
function photoMaterial(src, look, clip) {
    const m = new THREE.MeshBasicMaterial({
        map: src.map || null,
        color: src.color ? src.color.clone() : new THREE.Color(0xffffff),
        side: src.side,
        transparent: src.transparent,
        alphaTest: src.alphaTest,
        opacity: src.opacity,
        vertexColors: src.vertexColors,
    });
    if (m.map) {
        m.map.anisotropy = renderer ? renderer.capabilities.getMaxAnisotropy() : 1;
        m.map.needsUpdate = true;
    }
    m.toneMapped = false;              // the photo's colours, not filmic ones
    m.clippingPlanes = clip;
    m.clipIntersection = true;
    const u = {
        uGain: { value: look.gain ?? 1 },
        uSat: { value: look.sat ?? 1 },
        uContrast: { value: look.contrast ?? 1 },
        uLift: { value: look.grassLift ?? 0 },
        uTarget: { value: look.grassLevel ?? 0.15 },      // linear brightness of the sunlit grass
        uGrassSat: { value: look.grassSat ?? 1.3 },
        uGreen: { value: look.shadowGreen ?? 0.6 },     // how much lifted shadow is turned green
        uPitch: { value: new THREE.Vector2(FIELD_W / 2 + 6, FIELD_L / 2 + 5) },
    };
    m.onBeforeCompile = (sh) => {
        Object.assign(sh.uniforms, u);
        sh.vertexShader = sh.vertexShader
            .replace('#include <common>', '#include <common>\nvarying vec3 vWorldPos;')
            .replace('#include <project_vertex>', '#include <project_vertex>\nvWorldPos = (modelMatrix * vec4(transformed, 1.0)).xyz;');
        sh.fragmentShader = sh.fragmentShader
            .replace('#include <common>', `#include <common>
varying vec3 vWorldPos;
uniform float uGain, uSat, uContrast, uLift, uTarget, uGrassSat, uGreen;
uniform vec2 uPitch;`)
            .replace('#include <map_fragment>', `#include <map_fragment>
{
    vec3 c = diffuseColor.rgb;
    float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
    // the pitch: lift the shadows of the stands to the sunlit grass, keep the bright lines
    vec2 d = abs(vWorldPos.xz) - uPitch;
    float onPitch = (1.0 - smoothstep(0.0, 4.0, max(d.x, d.y))) * (1.0 - smoothstep(0.4, 1.5, vWorldPos.y));
    if (onPitch > 0.0 && uLift > 0.0) {
        // a soft knee: grass near the sunlit brightness (the mowing stripes)
        // stays as it is, only real shadow is pulled up towards it
        float shadow = smoothstep(uTarget * 0.9, uTarget * 0.3, l);
        float newL = mix(l, uTarget * 0.85, shadow);
        vec3 lifted = c * clamp(newL / max(l, 0.012), 1.0, 7.0);
        // lifted shadow comes out grey-blue: turn it green
        vec3 grass = mix(lifted, vec3(0.055, 0.19, 0.04) * (newL / 0.157), shadow * uGreen);
        // and a richer green on the whole pitch
        float gl = dot(grass, vec3(0.2126, 0.7152, 0.0722));
        grass = mix(vec3(gl), grass, uGrassSat);
        float isLine = smoothstep(0.3, 0.48, l);
        c = mix(c, mix(grass, c, isLine), onPitch * uLift);
        l = dot(c, vec3(0.2126, 0.7152, 0.0722));
    }
    c = mix(vec3(l), c, uSat);                      // saturation
    c = (c - 0.18) * uContrast + 0.18;             // contrast around mid grey (linear)
    diffuseColor.rgb = max(c * uGain, 0.0);
}`);
    };
    m.customProgramCacheKey = () => 'photo-scan';
    return m;
}

function buildStadiumFallback() {
    // a low concrete bowl + tribunes silhouette so the world doesn't feel empty
    const bowlGeo = new THREE.RingGeometry(FIELD_W * 0.85, FIELD_W * 1.6, 64, 1);
    const bowlMat = new THREE.MeshStandardMaterial({
        color: 0x0a0a0a,
        roughness: 1.0,
        metalness: 0.0,
    });
    const bowl = new THREE.Mesh(bowlGeo, bowlMat);
    bowl.rotation.x = -Math.PI / 2;
    bowl.position.y = -0.04;
    bowl.receiveShadow = true;
    scene.add(bowl);

    // tribune silhouette as a low torus
    const tribGeo = new THREE.TorusGeometry(FIELD_W * 1.25, 8, 8, 80);
    const tribMat = new THREE.MeshStandardMaterial({
        color: 0x080808,
        roughness: 1.0,
        metalness: 0.0,
        flatShading: true,
    });
    const tribune = new THREE.Mesh(tribGeo, tribMat);
    tribune.rotation.x = Math.PI / 2;
    tribune.position.y = 4;
    tribune.scale.set(1, 1, 0.55);
    scene.add(tribune);

    // four light pylons at the corners
    const pylonMat = new THREE.MeshStandardMaterial({ color: 0x1a1a1a, metalness: 0.5, roughness: 0.6 });
    const pylonGeo = new THREE.CylinderGeometry(0.6, 0.9, 60, 8);
    [
        [ FIELD_W * 0.85,  FIELD_L * 0.95],
        [-FIELD_W * 0.85,  FIELD_L * 0.95],
        [ FIELD_W * 0.85, -FIELD_L * 0.95],
        [-FIELD_W * 0.85, -FIELD_L * 0.95],
    ].forEach(([x, z]) => {
        const py = new THREE.Mesh(pylonGeo, pylonMat);
        py.position.set(x, 30, z);
        scene.add(py);

        // lamp head
        const head = new THREE.Mesh(
            new THREE.BoxGeometry(6, 1.5, 3),
            new THREE.MeshStandardMaterial({
                color: 0xfff7e0,
                emissive: 0xfff7e0,
                emissiveIntensity: 0.8,
                roughness: 0.5,
            })
        );
        head.position.set(x * 0.92, 60, z * 0.92);
        head.lookAt(0, 4, 0);
        scene.add(head);
    });
}
