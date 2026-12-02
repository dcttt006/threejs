// =====================================================
// PITCH ROYALE — the VAR room
// The room Jij bent de VAR (game.var.js) is played from, as in real life: the
// video referee (you, in the middle) between an assistant and a replay
// operator, at a desk full of monitors under a wall of screens. Everything on
// those screens is the real match, seen by cameras in the chosen stadium.
// The room has its own scene and camera; the minigame says which shot to show
// and what the three are doing:
//   open / close        in and out of the minigame
//   act(mode)           what they do: headset, watch, check, right, wrong, late, end
//   cut(name, seconds)  a camera move; 'push' ends with the big screen filling the picture
//   feed(scene, ...)    one of the screens' pictures, one a frame
//   draw / drawInset    the whole picture, or a small one in the corner
// =====================================================

const VARROOM = (() => {
    const S = 0.269;                      // a footballer's unit in metres (the figures are built like his)
    const SEAT_Z = 0.62, DESK_Y = 0.74;
    const MAIN = { w: 2.9, h: 1.63125, y: 1.98, z: -2.46 };    // the big screen, 16:9
    const SEATS = { assistant: -1.5, var: 0, operator: 1.5 };
    const FOV = 40;

    let built = false, isOpen = false;
    let room = null, cam = null, feedCam = null;
    let rtMain = null, rtQuad = null;
    let people = {}, screensOn = [], plate = null, screenLight = null, lamp = null, jog = null, buttons = null;
    let mode = 'watch', modeT = 0, clock = 0, openT = 0;
    let shot = null, shotT = 0;
    let turn = 0, quadTurn = 0, fedMain = false;

    const ready = () => typeof renderer !== 'undefined' && !!renderer && typeof THREE.WebGLRenderTarget === 'function';
    const ease = (k) => k <= 0 ? 0 : k >= 1 ? 1 : k * k * (3 - 2 * k);
    const mix = (a, b, k) => a + (b - a) * k;

    // ------------------------------------------------ pieces
    const wallMat = (hex) => new THREE.MeshPhongMaterial({ color: srgb(hex), shininess: 0, specular: 0x000000 });
    function box(w, h, d, mat, x, y, z, parent) {
        const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat);
        m.position.set(x, y, z);
        (parent || room).add(m);
        return m;
    }
    function rod(r, len, mat, x, y, z, parent, r2) {
        const m = new THREE.Mesh(new THREE.CylinderGeometry(r2 === undefined ? r : r2, r, len, 18), mat);
        m.position.set(x, y, z);
        (parent || room).add(m);
        return m;
    }
    function painted(w, h, draw) {
        const c = document.createElement('canvas');
        c.width = w; c.height = h;
        draw(c.getContext('2d'), w, h);
        const t = new THREE.CanvasTexture(c);
        t.encoding = THREE.sRGBEncoding;
        t.anisotropy = renderer.capabilities.getMaxAnisotropy();
        t.redraw = () => { draw(c.getContext('2d'), w, h); t.needsUpdate = true; };
        return t;
    }
    // a canvas doesn't fetch a web font by itself: drawn again once it is in
    function withFont(f) {
        if (document.fonts && document.fonts.load) document.fonts.load('800 40px "Barlow Condensed"').then(f).catch(() => {});
    }
    const COND = '"Barlow Condensed", "Arial Narrow", sans-serif';

    // a screen: a dark frame and a picture; part picks a quarter of the four-camera picture (0..3), null the big one
    function screenAt(w, h, part, x, y, z, rx, ry, at, parent, stand) {
        const g = new THREE.Group();
        g.position.set(x, y, z);
        g.rotation.set(rx, ry, 0, 'YXZ');
        (parent || room).add(g);
        const frame = litMat(0x15171c);
        box(w + 0.05, h + 0.05, 0.045, frame, 0, 0, -0.028, g);
        const geo = new THREE.PlaneGeometry(w, h);
        if (part !== null) {
            const u0 = (part % 2) * 0.5, v0 = part < 2 ? 0.5 : 0, uv = geo.attributes.uv;
            for (let i = 0; i < uv.count; i++) uv.setXY(i, u0 + uv.getX(i) * 0.5, v0 + uv.getY(i) * 0.5);
        }
        const mat = new THREE.MeshBasicMaterial({ color: 0x000000, map: part === null ? rtMain.texture : rtQuad.texture });
        mat.toneMapped = false;               // the picture was toned when it was drawn
        g.add(new THREE.Mesh(geo, mat));
        if (stand) {
            rod(0.02, 0.3, frame, 0, -h / 2 - 0.1, -0.07, g);
            rod(0.13, 0.018, frame, 0, -h / 2 - 0.235, -0.07, g);
        }
        screensOn.push({ mat, at });
        return g;
    }

    function makeTargets() {
        if (rtMain) return;
        const touch = typeof IS_TOUCH !== 'undefined' && IS_TOUCH;
        const make = (w, h) => {
            const opt = { minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, format: THREE.RGBAFormat };
            const multi = renderer.capabilities.isWebGL2 && typeof THREE.WebGLMultisampleRenderTarget === 'function';
            const t = multi ? new THREE.WebGLMultisampleRenderTarget(w, h, opt) : new THREE.WebGLRenderTarget(w, h, opt);
            t.texture.encoding = THREE.sRGBEncoding;
            return t;
        };
        rtMain = make(touch ? 960 : 1280, touch ? 540 : 720);
        rtQuad = make(touch ? 768 : 1024, touch ? 432 : 576);
    }

    // ------------------------------------------------ somebody at the desk
    // Built as the footballers are (game.players.js), but seated, with elbows:
    // a hand goes where it is told and the arm follows.
    const ARM_UP = 1.05, ARM_LOW = 1.2;
    function makeSitter(o) {
        const root = new THREE.Group();
        const shirt = litMat(o.shirt), trim = litMat(o.trim), skin = litMat(o.skin), dark = litMat(0x17181b), gear = litMat(0x3a3f4a);
        const HIP = 2.02;
        // seat and legs, under the desk
        const seat = lathe([[0.001, -0.24], [0.74, -0.2], [0.8, 0.2], [0.78, 0.5], [0.001, 0.5]], dark);
        seat.scale.z = 0.7; seat.position.y = HIP; root.add(seat);
        [-0.42, 0.42].forEach((x) => {
            const thigh = lathe([[0.001, 0], [0.42, -0.02], [0.36, -0.9], [0.28, -1.5], [0.001, -1.52]], dark, 14);
            thigh.position.set(x, HIP, 0.1); thigh.rotation.x = -1.5; root.add(thigh);
            const shin = lathe([[0.001, 0.08], [0.28, 0.05], [0.3, -0.5], [0.2, -1.5], [0.001, -1.52]], dark, 14);
            shin.position.set(x, HIP - 0.1, 1.6); root.add(shin);
            const shoe = orb(0.3, dark, 14); shoe.scale.set(0.72, 0.6, 1.5); shoe.position.set(x, 0.24, 1.78); root.add(shoe);
        });
        const spine = new THREE.Group();
        spine.position.y = HIP;
        root.add(spine);
        const torso = lathe([[0.001, 0.36], [0.76, 0.38], [0.84, 1.0], [0.97, 1.75], [0.98, 2.05], [0.82, 2.28], [0.46, 2.42], [0.001, 2.44]], shirt, 24);
        torso.scale.z = 0.62; spine.add(torso);
        const collar = new THREE.Mesh(new THREE.TorusGeometry(0.29, 0.06, 8, 20), trim);
        collar.rotation.x = Math.PI / 2; collar.scale.y = 0.72; collar.position.y = 2.4; spine.add(collar);
        if (o.badge) {                          // the referee's badge on the chest
            const b = new THREE.Mesh(new THREE.CircleGeometry(0.12, 20), litMat(0x0d1a6e));
            b.position.set(0.36, 1.72, 0.585); b.rotation.set(-0.05, 0.22, 0); spine.add(b);
        }
        spine.add(lathe([[0.001, 2.32], [0.24, 2.32], [0.22, 2.85], [0.001, 2.85]], skin, 14));
        // the head, turning on the neck
        const neck = new THREE.Group();
        neck.position.y = 2.75;
        spine.add(neck);
        const R = 0.58;
        const head = new THREE.Mesh(new THREE.SphereGeometry(R, 32, 22), new THREE.MeshLambertMaterial({ map: faceTexture(o.skin, o.hair) }));
        head.scale.set(0.94, 1.06, 0.98);
        head.position.y = 0.55;
        neck.add(head);
        const nose = orb(0.085, skin, 10); nose.scale.set(0.85, 1.1, 1); nose.position.set(0, -0.06, R * 0.98); head.add(nose);
        addHair(head, o.cut, o.hair, R);
        if (o.tail) {                           // hair tied back
            const hm = litMat(o.hair);
            const knot = orb(0.2, hm, 12); knot.position.set(0, 0.2, -R * 1.05); head.add(knot);
            const t = lathe([[0.001, 0.05], [0.16, 0], [0.2, -0.35], [0.12, -0.85], [0.001, -0.95]], hm, 12);
            t.position.set(0, 0.14, -R * 1.2); t.rotation.x = 0.22; head.add(t);
        }
        // the headset: band, cups, the arm with the microphone
        const set = new THREE.Group();
        head.add(set);
        const band = new THREE.Mesh(new THREE.TorusGeometry(R * 1.16, 0.06, 8, 28, Math.PI), gear);
        set.add(band);
        [-1, 1].forEach((s) => {
            const cup = new THREE.Mesh(new THREE.CylinderGeometry(0.21, 0.24, 0.2, 18), gear);
            cup.rotation.z = Math.PI / 2 * -s; cup.position.set(s * R * 1.1, -0.02, 0); set.add(cup);
        });
        const bend = new THREE.CatmullRomCurve3([[-0.66, -0.12, 0.1], [-0.58, -0.34, 0.4], [-0.2, -0.4, 0.66]].map(a => new THREE.Vector3(...a)));
        set.add(new THREE.Mesh(new THREE.TubeGeometry(bend, 12, 0.028, 8), gear));
        const mic = orb(0.08, dark, 10); mic.scale.x = 1.4; mic.position.set(-0.18, -0.4, 0.66); set.add(mic);
        // the arms: two pieces each, placed by reach()
        const arm = () => {
            const up = new THREE.Group(), low = new THREE.Group();
            up.add(orb(0.32, shirt, 16));                              // the shoulder itself, round from every side
            up.add(lathe([[0.001, 0.2], [0.18, 0.18], [0.3, 0.05], [0.31, -0.1], [0.3, -0.62], [0.001, -0.64]], shirt));
            const cuff = new THREE.Mesh(new THREE.CylinderGeometry(0.305, 0.305, 0.08, 16, 1, true), trim);
            cuff.position.y = -0.6; up.add(cuff);
            up.add(lathe([[0.001, -0.5], [0.2, -0.52], [0.2, -ARM_UP], [0.001, -ARM_UP - 0.02]], skin, 14));
            const elbow = orb(0.2, skin, 12); elbow.position.y = -ARM_UP; up.add(elbow);
            low.add(lathe([[0.001, 0.02], [0.2, 0], [0.18, -0.5], [0.13, -0.98], [0.001, -1.0]], skin, 14));
            const hand = orb(0.18, skin, 12); hand.scale.set(0.9, 1.25, 0.7); hand.position.y = -ARM_LOW + 0.05; low.add(hand);
            const finger = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.055, 0.28, 8), skin);
            finger.position.set(0, -ARM_LOW - 0.22, 0.03); finger.visible = false; low.add(finger);
            spine.add(up); spine.add(low);
            return { up, low, finger, pos: null };
        };
        root.scale.setScalar(S);
        root.position.set(o.x, 0, SEAT_Z);
        root.rotation.y = Math.PI;               // facing the wall of screens
        room.add(root);
        return { o, root, spine, neck, head, set, l: arm(), r: arm(), lean: 0.06, twist: 0, yaw: 0, pitch: 0 };
    }

    const DOWN = { x: 0, y: -1, z: 0 };
    let v1 = null, v2 = null, v3 = null, v4 = null, q1 = null, down = null;
    // the hand of an arm to a point in the room (metres); side -1 his left, 1 his right
    function reach(p, arm, side, x, y, z, k) {
        v1.set(x, y, z);
        if (!arm.pos) arm.pos = v1.clone(); else arm.pos.lerp(v1, k);
        v2.copy(arm.pos);
        p.spine.worldToLocal(v2);                                // where, seen from his trunk
        const sx = -side * 0.98;                                 // he faces local +z: his right is at -x
        v1.set(sx, 2.14, 0);
        v2.sub(v1);
        const d = Math.max(0.35, Math.min(ARM_UP + ARM_LOW - 0.02, v2.length()));
        v2.normalize();
        // the elbow: down and a little out
        v3.set(sx * 0.75, -1, -0.35);
        v3.addScaledVector(v2, -v3.dot(v2)).normalize();
        const along = (ARM_UP * ARM_UP - ARM_LOW * ARM_LOW + d * d) / (2 * d);
        const off = Math.sqrt(Math.max(0, ARM_UP * ARM_UP - along * along));
        v4.copy(v2).multiplyScalar(along).addScaledVector(v3, off);     // shoulder to elbow
        arm.up.position.copy(v1);
        arm.up.quaternion.setFromUnitVectors(down, v3.copy(v4).normalize());
        arm.low.position.copy(v1).add(v4);
        v2.multiplyScalar(d).sub(v4).normalize();                        // elbow to hand
        arm.low.quaternion.setFromUnitVectors(down, v2);
    }

    // ------------------------------------------------ the room
    function build() {
        built = true;
        v1 = new THREE.Vector3(); v2 = new THREE.Vector3(); v3 = new THREE.Vector3(); v4 = new THREE.Vector3();
        down = new THREE.Vector3(DOWN.x, DOWN.y, DOWN.z);
        room = new THREE.Scene();
        room.background = srgb(0x0a0c12);
        cam = new THREE.PerspectiveCamera(FOV, 16 / 9, 0.05, 40);
        feedCam = new THREE.PerspectiveCamera(30, 16 / 9, 1, 2000);
        makeTargets();

        // light: low in the room, most of it from the screens
        room.add(new THREE.HemisphereLight(0xe8ecff, 0x6a6f80, 0.78));
        screenLight = new THREE.DirectionalLight(0xdce8ff, 0.62);
        screenLight.position.set(0, 2.1, -3.2);
        room.add(screenLight);
        const top = new THREE.DirectionalLight(0xfff0da, 0.42);
        top.position.set(1.2, 4, 2.6);
        room.add(top);

        // floor, ceiling, walls
        const wall = wallMat(0x3b4667), dark = wallMat(0x2c303c), slat = wallMat(0x2d3755);
        box(9.2, 0.1, 8.4, wallMat(0x474b57), 0, -0.05, 1.2);
        box(9.2, 0.1, 8.4, dark, 0, 3.15, 1.2);
        box(9.2, 3.3, 0.1, wallMat(0x2a3354), 0, 1.55, -2.65);
        box(0.1, 3.3, 8.4, wall, -4.5, 1.55, 1.2);
        box(0.1, 3.3, 8.4, wall, 4.5, 1.55, 1.2);
        for (let i = 0; i < 20; i++) {                       // the slats on the side walls, against the echo
            box(0.05, 2.5, 0.14, slat, -4.43, 1.5, -2.2 + i * 0.3);
            if (i < 13 || i > 16) box(0.05, 2.5, 0.14, slat, 4.43, 1.5, -2.2 + i * 0.3);
        }
        [-1.7, 1.7].forEach((x) => {                         // lamps in the ceiling, dimmed
            const m = new THREE.MeshBasicMaterial({ color: srgb(0xb9bcc4) });
            box(1.5, 0.03, 0.3, m, x, 3.09, 1.4);
        });
        // the board behind them, as behind every VAR team on television
        const board = painted(1024, 512, (c, w, h) => {
            c.fillStyle = '#0d1a6e'; c.fillRect(0, 0, w, h);
            c.textAlign = 'center'; c.textBaseline = 'middle';
            for (let r = 0; r < 4; r++) for (let k = 0; k < 5; k++) {
                const x = 102 + k * 205 + (r % 2 ? 102 : 0), y = 64 + r * 128;
                if (x > w - 20) continue;
                if ((r + k) % 2) {
                    c.fillStyle = '#ffffff'; c.font = `800 76px ${COND}`; c.fillText('VAR', x, y);
                } else {
                    c.fillStyle = '#ffd60a'; c.font = `800 27px ${COND}`; c.fillText('VIDEO ASSISTANT', x, y - 14); c.fillText('REFEREE', x, y + 16);
                }
            }
        });
        const bw = 6.4, bh = 2.6;
        const backing = new THREE.Mesh(new THREE.PlaneGeometry(bw, bh), new THREE.MeshLambertMaterial({ map: board }));
        withFont(() => board.redraw());
        backing.position.set(0, 1.5, 3.3); backing.rotation.y = Math.PI; room.add(backing);
        box(bw + 0.1, bh + 0.1, 0.06, litMat(0xe9ebf0), 0, 1.5, 3.36);
        box(9.2, 3.3, 0.1, wall, 0, 1.55, 5.3);
        // the door, with the red lamp that says they are at work
        box(0.06, 2.15, 1.0, wallMat(0x3a3f4d), 4.42, 1.07, 2.3);
        box(0.08, 0.5, 0.3, litMat(0x99a3b8), 4.41, 1.5, 2.45);
        lamp = new THREE.Mesh(new THREE.BoxGeometry(0.1, 0.16, 0.5), new THREE.MeshBasicMaterial({ color: srgb(0x5a1018) }));
        lamp.position.set(4.4, 2.4, 2.3); room.add(lamp);

        // the wall of screens
        screenAt(MAIN.w, MAIN.h, null, 0, MAIN.y, MAIN.z, 0, 0, 0.5);
        [-1, 1].forEach((s, i) => {
            screenAt(1.28, 0.72, i, s * 2.28, 2.38, -2.3, 0, -s * 0.3, 0.8 + i * 0.22);
            screenAt(1.28, 0.72, 2 + i, s * 2.28, 1.56, -2.3, 0, -s * 0.3, 1.1 + i * 0.22);
        });
        // which stadium: the plate under the big screen
        plate = new THREE.Mesh(new THREE.PlaneGeometry(2.0, 0.2), new THREE.MeshBasicMaterial({ color: 0xffffff }));
        plate.position.set(0, MAIN.y - MAIN.h / 2 - 0.16, MAIN.z - 0.01);
        room.add(plate);

        // the desk
        const top2 = litMat(0xc9cdd6), leg = litMat(0x24272f);
        box(5.3, 0.05, 0.92, top2, 0, DESK_Y - 0.025, -0.1);
        box(5.3, 0.62, 0.04, litMat(0x1a2030), 0, 0.4, -0.5);
        box(5.3, 0.05, 0.045, litMat(0xffd60a), 0, 0.66, -0.502);
        [-2.6, 0, 2.6].forEach(x => box(0.06, 0.7, 0.8, leg, x, 0.35, -0.1));
        Object.values(SEATS).forEach((x, i) => {
            screenAt(0.6, 0.3375, (i + 1) % 4, x - 0.36, DESK_Y + 0.3, -0.34, -0.1, 0.24, 0.3 + i * 0.16, null, true);
            screenAt(0.6, 0.3375, (i + 3) % 4, x + 0.36, DESK_Y + 0.3, -0.34, -0.1, -0.24, 0.4 + i * 0.16, null, true);
            box(0.4, 0.02, 0.14, litMat(0x2a2d36), x - 0.06, DESK_Y + 0.01, 0.12);      // keyboard
            const paper = box(0.2, 0.006, 0.28, litMat(0xf2f2ee), x - 0.5, DESK_Y + 0.004, 0.14); paper.rotation.y = 0.2;
            const pen = box(0.014, 0.012, 0.15, litMat(0x1f5dff), x - 0.48, DESK_Y + 0.012, 0.14); pen.rotation.y = 0.7;
        });
        // the video referee's talk buttons: red to the referee, green to the operator
        buttons = new THREE.Group();
        buttons.position.set(0.4, DESK_Y, 0.06);
        room.add(buttons);
        box(0.22, 0.05, 0.13, litMat(0x2a2d36), 0, 0.025, 0, buttons);
        const red = rod(0.036, 0.03, new THREE.MeshBasicMaterial({ color: srgb(0x8f1420) }), -0.05, 0.06, 0, buttons);
        rod(0.036, 0.03, litMat(0x2c8f4a), 0.055, 0.06, 0, buttons);
        buttons.userData.red = red;
        // the operator's replay wheel
        box(0.3, 0.05, 0.22, litMat(0x2a2d36), 1.78, DESK_Y + 0.025, 0.1);
        jog = rod(0.075, 0.035, litMat(0x8d94a3), 1.78, DESK_Y + 0.066, 0.1);
        rod(0.014, 0.012, litMat(0x15171c), 0.045, 0.02, 0, jog);
        // a cup, a bottle
        rod(0.036, 0.09, litMat(0xffffff), -0.86, DESK_Y + 0.045, 0.02, null, 0.042);
        rod(0.032, 0.2, new THREE.MeshLambertMaterial({ color: srgb(0x9cc7e8), transparent: true, opacity: 0.55 }), 0.86, DESK_Y + 0.1, -0.06);
        rod(0.014, 0.03, litMat(0x1f5dff), 0.86, DESK_Y + 0.215, -0.06);

        // the chairs
        Object.values(SEATS).forEach((x) => {
            const c = litMat(0x20232b), m = litMat(0x4c515e);
            box(0.5, 0.08, 0.48, c, x, 0.43, SEAT_Z + 0.02);
            const b = box(0.46, 0.58, 0.07, c, x, 0.82, SEAT_Z + 0.29); b.rotation.x = 0.1;
            rod(0.03, 0.32, m, x, 0.24, SEAT_Z + 0.02);
            for (let i = 0; i < 5; i++) {
                const f = box(0.3, 0.035, 0.05, m, x + Math.cos(i * 1.2566) * 0.15, 0.06, SEAT_Z + 0.02 + Math.sin(i * 1.2566) * 0.15);
                f.rotation.y = -i * 1.2566;
            }
        });

        // the three of them
        people = {
            assistant: makeSitter({ x: SEATS.assistant, shirt: 0xf2cb17, trim: 0x15171c, skin: SKIN_TONES[3], hair: 0x5a3218, cut: 'short', tail: true, badge: true }),
            var: makeSitter({ x: SEATS.var, shirt: 0xf2cb17, trim: 0x15171c, skin: SKIN_TONES[1], hair: 0x2a1c13, cut: 'crop', badge: true }),
            operator: makeSitter({ x: SEATS.operator, shirt: 0x39435e, trim: 0xffffff, skin: SKIN_TONES[2], hair: 0x111111, cut: 'buzz' }),
        };
        cut('wide', 4);
        for (let i = 0; i < 40; i++) pose(1 / 20);
    }

    function setPlate(text) {
        if (!plate) return;
        if (plate.material.map) plate.material.map.dispose();
        plate.material.map = painted(1024, 102, (c, w, h) => {
            c.fillStyle = '#ffffff'; c.fillRect(0, 0, w, h);
            c.fillStyle = '#0d1a6e'; c.fillRect(0, 0, 148, h);
            c.textBaseline = 'middle'; c.textAlign = 'center';
            c.fillStyle = '#ffffff'; c.font = `800 72px ${COND}`; c.fillText('VAR', 74, 55);
            c.fillStyle = '#0d1a6e';
            let fs = 66;
            do { c.font = `800 ${fs}px ${COND}`; fs -= 2; } while (c.measureText(text).width > w - 190 && fs > 24);
            c.fillText(text, 148 + (w - 148) / 2, 55);
        });
        plate.material.needsUpdate = true;
        const map = plate.material.map;
        withFont(() => map.redraw());
    }

    // ------------------------------------------------ what they do
    // Hands, trunk and head of each for the mode and how long it lasts; pose()
    // moves them there smoothly.
    const deskL = (x) => [x - 0.2, DESK_Y + 0.07, 0.22], deskR = (x) => [x + 0.14, DESK_Y + 0.07, 0.22];
    function wanted(id, t) {
        const x = SEATS[id], c = clock;
        const type = (k) => 0.012 * Math.max(0, Math.sin(c * 17 + k)) * (Math.sin(c * 1.3 + k) > -0.3 ? 1 : 0);
        // at rest: hands on the keyboard, eyes on the big screen and now and then on another
        const w = { l: deskL(x), r: deskR(x), lean: 0.1 + Math.sin(c * 1.1 + x) * 0.008, twist: 0,
            yaw: Math.atan2(x, 2.6) * 0.8 + Math.sin(c * 0.5 + x * 3) * 0.16, pitch: -0.1, pointL: false, pointR: false, set: 1 };
        const glance = Math.sin(c * 0.37 + x * 2) > 0.55;
        if (glance) { w.yaw += 0.35; w.pitch = 0.12; }
        w.l[1] += type(x); w.r[1] += type(x + 2);
        if (id === 'operator') {
            w.r = [1.78 + Math.cos(c * 3.2) * 0.045, DESK_Y + 0.11, 0.12 + Math.sin(c * 3.2) * 0.045];      // on the wheel
            w.pitch = Math.sin(c * 0.8) > 0.2 ? -0.1 : 0.16;
        }
        const headY = 1.44, headZ = SEAT_Z - 0.1;
        const ear = (s) => [x + s * 0.2, headY, headZ];
        switch (mode) {
            case 'headset':
                // the headset goes on; the operator is already at work
                if (id !== 'operator') {
                    const on = id === 'var' ? t < 2.0 : t < 1.3;
                    if (on) { w.l = ear(-1); w.r = ear(1); w.pitch = 0.12; w.yaw = 0; }
                    else if (id === 'var' && t > 2.5 && t < 4.7) { w.r = ear(1); w.yaw = 0.2; w.pitch = Math.sin(t * 7) * 0.05; }
                }
                w.lean = 0.06;
                break;
            case 'check':
                w.lean = 0.2;
                w.yaw = Math.atan2(x, 2.6) * 0.8;
                w.pitch = -0.12;
                if (id === 'var') {
                    if (t < 1.15) { w.r = [0.35, DESK_Y + (t > 0.45 && t < 0.95 ? 0.07 : 0.14), 0.08]; w.pointR = true; w.pitch = t < 0.4 ? 0.3 : -0.05; }
                    else w.r = ear(1);
                    if (t > 1.4) { w.l = [-0.3, 1.36, 0.02]; w.pointL = true; }
                } else if (id === 'assistant') {
                    if (t > 0.3 && t < 1.5) { w.r = [x + 0.36, 1.2, 0.02]; w.pointR = true; w.yaw = t < 0.9 ? w.yaw : 0.75 * -1; }
                    else w.l = ear(-1);
                } else {
                    const back = Math.max(0, Math.sin(t * 9));
                    w.r = [1.78 + Math.cos(t * 10) * 0.05, DESK_Y + 0.11, 0.12 + Math.sin(t * 10) * 0.05];
                    w.l[1] += back * 0.02;
                }
                break;
            case 'right':
                if (id === 'var') {
                    const up = Math.max(0, Math.sin(Math.min(t, 1.5) * 6.5));
                    w.r = t < 1.6 ? [0.34, 1.42 + up * 0.16, 0.36] : deskR(x);
                    w.lean = 0.0; w.pitch = Math.sin(t * 8) * 0.1 * Math.max(0, 1 - t / 2); w.yaw = 0;
                } else {
                    const s = id === 'assistant' ? 1 : -1;
                    if (t > 0.25 && t < 2) { if (s > 0) w.r = [x + 0.3, 1.2, 0.2]; else w.l = [x - 0.3, 1.2, 0.2]; }
                    w.yaw = s * -0.85; w.pitch = 0; w.lean = 0.02; w.twist = s * -0.15;
                }
                break;
            case 'wrong':
                if (id === 'var') {
                    w.l = [-0.13, 1.63, SEAT_Z - 0.02]; w.r = [0.13, 1.63, SEAT_Z - 0.02];
                    w.lean = t < 0.5 ? 0.0 : 0.2; w.pitch = t < 0.5 ? -0.15 : 0.4; w.yaw = 0;
                } else {
                    const s = id === 'assistant' ? 1 : -1;
                    w.yaw = t > 0.5 ? s * -0.8 : s * -0.2; w.pitch = t > 1.2 ? 0.25 : 0;
                    if (id === 'assistant' && t > 0.3) w.r = [x + 0.07, 1.36, SEAT_Z - 0.2];      // a hand to the mouth
                    w.lean = 0.02;
                }
                break;
            case 'late':
                if (id === 'var') { w.l = [-0.5, 1.02, 0.28]; w.r = [0.5, 1.02, 0.28]; w.lean = 0.0; w.yaw = Math.sin(t * 5) * 0.3; w.pitch = 0; }
                else { w.yaw = id === 'assistant' ? -0.8 : 0.8; w.pitch = 0; }
                break;
            case 'end':
                w.lean = -0.06;
                if (id === 'var') { w.l = [-0.2, 1.62, SEAT_Z + 0.08]; w.r = [0.2, 1.62, SEAT_Z + 0.08]; w.yaw = Math.sin(c * 0.5) * 0.3; w.pitch = -0.06; }     // hands behind the head
                else { w.yaw = (id === 'assistant' ? -0.75 : 0.75) * (Math.sin(c * 0.4 + x) > -0.2 ? 1 : 0.1); w.pitch = 0; }
                break;
        }
        return w;
    }
    function pose(dt) {
        const k = 1 - Math.exp(-dt * 9), kh = 1 - Math.exp(-dt * 6);
        Object.keys(people).forEach((id) => {
            const p = people[id], w = wanted(id, modeT);
            p.lean += (w.lean - p.lean) * kh;
            p.twist += (w.twist - p.twist) * kh;
            p.yaw += (w.yaw - p.yaw) * kh;
            p.pitch += (w.pitch - p.pitch) * kh;
            p.spine.rotation.set(p.lean, p.twist, 0);
            p.spine.scale.y = 1 + Math.sin(clock * 1.7 + p.o.x) * 0.004;       // breathing
            p.neck.rotation.set(p.pitch, p.yaw, 0, 'YXZ');
            p.root.updateMatrixWorld(true);
            reach(p, p.l, -1, w.l[0], w.l[1], w.l[2], k);
            reach(p, p.r, 1, w.r[0], w.r[1], w.r[2], k);
            p.l.finger.visible = w.pointL;
            p.r.finger.visible = w.pointR;
        });
    }

    // ------------------------------------------------ the camera
    // from → to, each [position, where it looks, lens]
    function pushEnd() {
        const A = cam.aspect, tan = Math.tan(FOV * Math.PI / 360);
        const d = Math.min(MAIN.h / 2 / tan, MAIN.w / 2 / (tan * A)) * 0.99;      // the big screen covers the picture
        return [[0, MAIN.y, MAIN.z + d], [0, MAIN.y, MAIN.z], FOV];
    }
    const SHOTS = {
        wide:  () => [[[3.3, 2.2, 2.9], [-0.2, 1.3, -0.9], 48], [[2.5, 2.0, 2.75], [-0.2, 1.35, -1.0], 46]],
        faces: () => [[[-0.75, 1.98, -1.5], [0.05, 1.18, 0.6], 46], [[0.45, 1.92, -1.4], [0.02, 1.2, 0.6], 43]],
        close: () => [[[0.75, 1.5, -0.75], [0.0, 1.32, 0.62], 34], [[0.55, 1.5, -0.8], [0.0, 1.34, 0.62], 32]],
        side:  () => [[[-3.7, 1.85, 1.5], [0.5, 1.2, -0.7], 44], [[-3.3, 1.8, 1.3], [0.5, 1.22, -0.8], 42]],
        hands: () => [[[1.05, 1.82, 1.45], [0.12, 1.02, -0.2], 46], [[0.9, 1.74, 1.25], [0.15, 1.02, -0.2], 43]],
        push:  () => [[[0.55, 2.02, 2.7], [0, 1.6, -1.6], 44], pushEnd()],
        end:   () => [[[-2.6, 2.1, 2.6], [0.3, 1.35, -1.0], 46], [[2.6, 2.1, 2.7], [-0.3, 1.35, -1.0], 46]],
        inset: () => [[[0.0, 2.0, -1.75], [0, 1.17, 0.6], 40], [[0.0, 2.0, -1.75], [0, 1.17, 0.6], 40]],
    };
    function cut(name, seconds) {
        shot = { name, dur: seconds, t: 0 };
        shotT = 0;
        place();
    }
    function place() {
        if (!shot || !cam) return;
        const [a, b] = SHOTS[shot.name]();
        let k = Math.min(1, shotT / shot.dur);
        k = shot.name === 'push' ? ease(k) * k : shot.name === 'end' ? (1 - Math.cos(k * Math.PI)) / 2 : k;
        cam.position.set(mix(a[0][0], b[0][0], k), mix(a[0][1], b[0][1], k), mix(a[0][2], b[0][2], k));
        cam.lookAt(mix(a[1][0], b[1][0], k), mix(a[1][1], b[1][1], k), mix(a[1][2], b[1][2], k));
        cam.fov = mix(a[2], b[2], k);
        cam.updateProjectionMatrix();
    }

    // ------------------------------------------------ the pictures on the screens
    // one picture a frame: the big screen every other frame, the four others in turn
    function aim(v, aspect, match) {
        let fov = v.fov;
        if (match) {
            // the big screen shows exactly what the whole window will show once it fills it
            const A = window.innerWidth / window.innerHeight;
            if (A > aspect) fov = Math.atan(Math.tan(fov * Math.PI / 360) * A / aspect) * 360 / Math.PI;
        }
        if (v.quaternion) { feedCam.position.copy(v.position); feedCam.quaternion.copy(v.quaternion); }
        else { feedCam.position.set(v.pos.x, v.pos.y, v.pos.z); feedCam.lookAt(v.look.x, v.look.y, v.look.z); }
        feedCam.fov = fov;
        feedCam.aspect = aspect;
        feedCam.far = camera && camera.far || 2000;
        feedCam.updateProjectionMatrix();
    }
    function feed(world, main, four) {
        if (!isOpen || !world) return;
        turn++;
        const before = renderer.getRenderTarget();
        if (!fedMain || turn % 2 === 0) {
            fedMain = true;
            aim(main, 16 / 9, true);
            renderer.setRenderTarget(rtMain);
            renderer.render(world, feedCam);
        } else {
            const i = quadTurn++ % 4, w = rtQuad.width / 2, h = rtQuad.height / 2;
            const x = (i % 2) * w, y = i < 2 ? h : 0;
            aim(four[i], 16 / 9, false);
            rtQuad.viewport.set(x, y, w, h);
            rtQuad.scissor.set(x, y, w, h);
            rtQuad.scissorTest = true;
            renderer.setRenderTarget(rtQuad);
            renderer.render(world, feedCam);
        }
        renderer.setRenderTarget(before);
    }

    // ------------------------------------------------ in, out, every frame
    function open(name) {
        if (!ready()) return false;
        if (!built) build(); else makeTargets();
        isOpen = true;
        openT = 0; modeT = 0; turn = 0; quadTurn = 0; fedMain = false;
        screensOn.forEach((s) => { s.mat.color.setRGB(0, 0, 0); });
        setPlate(name || '');
        return true;
    }
    function close() {
        isOpen = false;
        if (rtMain) { rtMain.dispose(); rtQuad.dispose(); }      // drawn again when the room opens again
    }
    function act(m) { mode = m; modeT = 0; }
    function frame(dt) {
        if (!isOpen) return;
        clock += dt; modeT += dt; openT += dt; shotT += dt;
        // the screens come on one by one
        screensOn.forEach((s) => { const k = openT > s.at ? Math.min(1, (openT - s.at) / 0.18) : 0; s.mat.color.setRGB(k, k, k); });
        const on = Math.min(1, openT / 1.4);
        screenLight.intensity = (0.15 + 0.4 * on) * (0.97 + 0.03 * Math.sin(clock * 7) * Math.sin(clock * 2.3));
        const busy = mode === 'check';
        lamp.material.color.copy(srgb(busy && Math.sin(clock * 6) > -0.3 ? 0xe0203a : 0x5a1018));
        buttons.userData.red.material.color.copy(srgb(busy && modeT > 0.5 ? 0xff3548 : 0x8f1420));
        buttons.userData.red.position.y = busy && modeT > 0.45 && modeT < 0.95 ? 0.05 : 0.06;
        jog.rotation.y -= dt * (busy ? 9 : 1.2);
        pose(dt);
        place();
    }
    function draw() {
        if (!isOpen) return false;
        const A = window.innerWidth / window.innerHeight;
        if (Math.abs(cam.aspect - A) > 1e-3) { cam.aspect = A; place(); }
        renderer.render(room, cam);
        return true;
    }
    // a small picture of the room in the corner, in CSS pixels from the top left
    function drawInset(x, y, w, h) {
        if (!isOpen || w < 8 || h < 8) return;
        const H = window.innerHeight;
        const A = cam.aspect;
        cam.aspect = w / h;
        place();
        renderer.setScissorTest(true);
        renderer.setViewport(x, H - y - h, w, h);
        renderer.setScissor(x, H - y - h, w, h);
        renderer.render(room, cam);
        renderer.setScissorTest(false);
        renderer.setViewport(0, 0, window.innerWidth, H);
        renderer.setScissor(0, 0, window.innerWidth, H);
        cam.aspect = A;
    }

    return { open, close, act, cut, feed, frame, draw, drawInset, isOpen: () => isOpen };
})();
