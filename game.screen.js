// =====================================================
// PITCH ROYALE — live stadium screen
// The big screens in a stadium model (a node named 'StadiumScreens') show the
// match: the clock in a purple block, the score in an orange and a white box,
// the club logo on the left (img/logo2.png) and
// the CPU shield on the right. A model can also have a small score panel in
// the band between its tiers ('StadiumRibbonScore'): the score in an orange
// and a white box, the clock on purple. Both are canvases used as textures,
// redrawn only when the clock or the score changes.
// A stadium with screen: 'wk' in the catalog (MetLife) shows the World Cup
// layout instead: each team's panel in its colour with its flag and score,
// in the middle the clock on navy with gold rays and a gold band.
// screen: 'kuip' (De Kuip) is one long red board: the home logo, the score,
// the CPU shield, a white end with DE KUIP and the clock in a dark tab on top.
// The home logo is the file the catalog names (screenLogo); without it a white
// disc with the club's short name.
// screen: 'campin' (El Campín) is the big screen of Bogotá as on the photo of
// Millonarios - Santa Fe: blue running over black into red, both crests, the
// score between them, FINAL (or the clock) over it and the league's badge under it.
// screen: 'arena' (Johan Cruijff ArenA) is the ArenA's screen: an almost black
// board, the clock small at the top, the home logo in a white disc on the left
// (the file the catalog names: screenLogo), the away side's disc on the right,
// the score in square figures with round corners and a long bar between them.
// screen: 'montjuic' (Estadi Olímpic Lluís Companys) is the screen over the
// south curve, as on the photo of a Clásico there: Barça's half blue with its
// crest, the other half red with Real Madrid's, the scores big by the seam,
// the minutes of the goals under them and the clock small at the bottom.
// screen: 'bernabeu' (Santiago Bernabéu) is the 360-degree ring round the
// roof's opening, on royal blue as on the photos of a Clásico there: on each
// side the clock, Real Madrid's crest, REAL MADRID C.F. and its score, the
// match in the middle as on television (the match camera's own picture), the
// score, F.C. BARCELONA and its crest, and the clock again; the corners
// only the clock (media/hud/realmadrid.png, media/hud/fcbarcelona.png).
// screen: 'janbreydel' (Jan Breydelstadion) is the scoreboard in the open
// south-west corner, as on the photos: adverts over most of it, changing
// every 8 seconds, and under them a blue bar: Club Brugge's badge, its score,
// an arrow, the clock, an arrow, the other score and Cercle's badge
// (media/hud/clubbrugge.png, cerclebrugge.png).
// screen: 'marien' (Stade Joseph Marien) is the scoreboard over the north-east
// end, as on the photo from the seats under it: almost black, the scores
// either side of the clock along the top, Union's crest on the left and the
// other side's on the right with VS between, a teal stripe down the left edge
// and a blue one by each crest (media/hud/union.png, clubbrugge.png).
// screen: 'philips' (Philips Stadion) is each of the four screens at the ends
// of the long stands, as on the photo of a match there: orange-red, a bar
// along the top (a white box with the club's words, a black one with PSV and
// the clock in a white box), PSV's crest in a white disc on the left, the
// score big in white across the middle with a thin light line slanting
// through the board, the other side's crest in a white disc on the right
// (img/psvlogo.svg, img/logo3.png).
// screen: 'centenario' (Estadio Centenario) is the LED screen on its table over
// the Colombes, as on the photo of the Libertadores final there: a dark board
// with a warm red and orange haze and golden arcs down both edges, along the
// top MONUMENTO AL FÚTBOL MUNDIAL - ESTADIO CENTENARIO, the golden cup in the
// middle, the home crest left and the other right, the score '1 x 1' between
// them and the clock under it (media/hud/boca.png, media/hud/millonarios.png).
// screen: 'rabat' (Prince Moulay Abdellah Stadium) is both big screens there, as
// on the photo of Maroc - Gabon: red, a football's panels in cream in two
// corners, the competition and the stadium on top, a flag with the country's
// name either side of the score and the clock under it; on the same canvas the
// LED ring under the roof (the Africa Cup's words, the score with both flags in
// hexagons) and the ribbons (the words on maroon, MOROCCO on red, the score).
// screen: 'pichincha' (Estadio Monumental Banco Pichincha) is the board over the
// north's stand, as on the photos of matches there: a dark strip along the top
// with Barcelona's crest, the score, the visitors' shield and the clock, the
// match as on television in the middle and the stadium's adverts either side.
// screen: 'nacional' (Estadio Nacional, Lima) is each of the two LED screens under
// the roof there: Peru's colours over the top, both flags with their names, the
// score between them and the clock on red under it.
// screen: 'metropolitano' (Estadio Metropolitano Roberto Meléndez) is each of the two
// screens of 18 x 6.5 m under the roof's ribbon there, as on the photo of the
// Sudamericana's final: blue panels either side, on the left both teams with their
// scores, on the right the clock over Junior's crest, the match as on television
// in the middle (media/hud/junior.png).
// screen: 'sofi' (SoFi Stadium, 'Los Angeles Stadium' at the World Cup) is the Infinity
// Screen, the oval ring over the pitch, as on the photos of the World Cup there: round the
// middle of each side the match as on television (the world feed's score with the clock in
// its corner) between the scores, each team's half in its colour with its flag over its
// figure and a gold colon on the seam; the World Cup's blue with rose-gold ribbons and stars
// elsewhere, LOS ANGELES in rose gold, FIFA WORLD CUP 2026 in white round the ends. The
// teams are the World Cup's (flags and colours) as on the 'wk' screens.
// screen: 'azteca' (Estadio Azteca, 'Estadio Ciudad de México' at the World Cup) is the screen at
// each end under the roof: the match, the score in a tall strip on its right (the first team's
// colour over the second's, flags and figures in the World Cup's letters), MEXICO CITY before it.
// screen: 'levis' (Levi's Stadium, 'San Francisco Bay Area Stadium') is the board at each end: the
// score in the first team's colour with both flags either side of the match, SAN FRANCISCO BAY
// AREA in gold before it.
// screen: 'akron' (Estadio Akron, 'Estadio Guadalajara') is the screen at each end over the upper
// tier: each team's panel in its colour with its flag and score either side of the match; before it
// blue panels with the flags and names, GUADALAJARA in gold.
// screen: 'bbva' (Estadio BBVA, 'Estadio Monterrey') is the screen at two corners under the roof:
// the match with the score in a tall strip on its right, MONTERREY in gold before it.
// screen: 'att' (AT&T Stadium, 'Dallas Stadium') is the board hung over the middle: the match on both
// long faces with the score and the clock in a ribbon under each, the teams' score at the ends.
// screen: 'lumen' (Lumen Field, 'Seattle Stadium') is the tall board on the tower over the north end
// with the World Cup's emblem, a screen on each north corner and on each corner over the south end with
// the match, and the south end's board between its tiers with each team's panel either side of the match.
// screen: 'hardrock' (Hard Rock Stadium, 'Miami Stadium') is the four corner boards, all the same: the match
// in the middle, each team's blue panel with its flag over its score either side, a black strip under them;
// a navy FIFA WORLD CUP 2026 band under each board.
// screen: 'arrowhead' (Arrowhead Stadium, 'Kansas City Stadium') is the two oval ('football') boards over the
// ends: the match in the middle, each team's flag over its score in its colour in the oval's ends; before the
// match the World Cup's emblem in the ends and KANSAS CITY in the middle.
// screen: 'nrg' (NRG Stadium, 'Houston Stadium') is the board at each end over the upper tier: the
// World Cup's panel at its ends, the match either side of the score in the teams' colours, HOUSTON
// in gold before the kick-off.
// screen: 'lincoln' (Lincoln Financial Field, 'Philadelphia Stadium') is the two boards at the ends
// (north 192 x 27 ft in the top half, south 160 x 27 ft in the bottom half): each team at an end in its
// colour with flag and score, the match between them, PHILADELPHIA before the kick-off.
// screen: 'bcplace' (BC Place, 'BC Place Vancouver') is the four-sided board under the roof's hub:
// the match on its long sides (before it both teams in their colours with flag and name), on its short
// sides the match over the World Cup's maroon panel with the 26 and Vancouver's gold squares.
// screen: 'mbs' (Mercedes-Benz Stadium, 'Atlanta Stadium') is the Halo, the oval ring round the roof's
// oculus: the match in the middle of each side between panels of the World Cup's blue with each
// team's flag and score, ATLANTA round the ends.
// screen: 'bmo' (BMO Field, 'Toronto Stadium') are the four corner screens (50 x 30 ft) in Toronto's
// maroon look: the match as on television over a band with the flags, codes and score; before it
// the teams, the score and TORONTO on the gold bar, as the photo's FULL HOUSE graphic.
// screen: 'gillette' (Gillette Stadium, 'Boston Stadium') are its two end screens: the north's curved
// one with the first team's flag, the match, the score strip, the match and the second team's flag as
// on the photos of England - Ghana; the south's the match and the strip.
// screen: 'campnou' (Spotify Camp Nou, December 2026) is the two 360-degree LED
// ribbons inside the bowl, on the second tier's front and between the rings of
// boxes, as on the photos: black with white lettering all round, and in the
// middle of each long side the score twice, a dark panel and a blue one with both
// crests, FC BARCELONA, the scores, the clock and REAL MADRID, CAMP NOU between.
// screen: 'atanasio' (Estadio Atanasio Girardot) is the wide screen on its mast behind
// the Gol Norte: the stadium's name on top, Nacional's crest and green on the left,
// Medellín's red-and-blue roundel on the right, the score in white boxes between
// them and the clock under it (media/hud/nacional.png, dim.png).
// screen: 'pascual' (Estadio Olímpico Pascual Guerrero) is the screen hung under the
// arches at the north end: the clásico vallecaucano, América's red roundel and name on
// the left, Deportivo Cali's green on the right, the score big and the clock under it.
// screen: 'ado' (ADO Den Haag's stadium) is the pair of screens under the roof in the
// corners: the club's green and yellow, its crest and name on the left, the visitors
// on the right, the score and the clock.
// screen: 'palmaseca' (Estadio Deportivo Cali) is the white-framed screen on the north
// end's top: Deportivo Cali's green roundel and name on the left, América's red on the
// right, the score big and the clock under it.
// screen: 'allianz' (Allianz Arena) is the pair of video walls under the roof over the goals,
// as on the photo of the day they were first used: the wall red, top left FC Bayern's crest,
// the score and the visitors' badge, bottom left the clock in white; the rest the picture
// (media/hud/bayern.png).
// screen: 'maracana' (Maracanã) is the four screens hung under the roof over the corners, as
// on the photos of Flamengo's match of September 2021: the whole screen the picture, top
// middle a dark bar with both badges and the score (1 X 0), bottom right the clock in its own
// bar, bottom left a small mark (here the stadium's own, media/hud/maracana.png).
// screen: 'river' (Mâs Monumental) is the screen on the Sívori end, laid out as River's board
// on the photos of 2023 and 2024: on the left the club's red panel with the clock on top, the
// two crests and the score under them; the rest the picture (media/hud/river.png).
// screen: 'spurs' (Tottenham Hotspur Stadium) is the four corner screens as on the photos of
// November 2021: a dark panel on the left with the clock, both badges and the score under
// them, the rest the picture. 'stamford', 'sansiro' and 'galgenwaard' use the same board in
// their own colours (no photo of theirs during a match was found).
// =====================================================

const STADIUM_SCREEN = (() => {
    // Layouts are drawn in these sizes (16:9 and the band's 4.4:1) and squeezed
    // onto power-of-two canvases, which the GPU can shrink smoothly (mipmaps):
    // without that a far screen breaks up into a few flickering pixels.
    const W = 1024, H = 576;                       // the big screens are 16:9
    const CW = 1024, CH = 512, RCH = 256;
    const PURPLE = '#5c2db4', ORANGE = '#e88034', WHITE = '#f6f4f0', INK = '#282234', BLACK = '#08080c';
    const SERIF = '"Times New Roman", Times, serif';
    let canvas = null, ctx = null, texture = null, last = '';
    const RW = 1024, RH = 234;                     // the band panel: 4.2 x 0.96 m
    let rCanvas = null, rCtx = null, rTexture = null;
    let logo = null;                               // the club logo, once loaded

    const img = new Image();
    img.onload = () => { logo = img; last = ''; redraw(); };
    img.src = 'img/logo2.png';                     // the official club logo; missing file: the left stays black

    // ---- the World Cup layout (screens of 22 x 8 m) ----
    const WKW = 1100, WKH = 400;
    const WKF = '"Saira Condensed", "Barlow Condensed", "Arial Narrow", sans-serif';
    let wCanvas = null, wCtx = null, wTexture = null;
    const flags = {};                              // flag file -> Image, once loaded
    let fontReady = false;
    if (typeof document !== 'undefined' && document.fonts && document.fonts.load) {
        document.fonts.load(`900 120px "Saira Condensed"`).then(() => { fontReady = true; last = ''; redraw(); }).catch(() => {});
    }
    // without a World Cup match: on the test page Spain - Argentina, as on the photo
    const DEMO = [{ code: 'ESP', color: '#c60b1e', flag: 'es' }, { code: 'ARG', color: '#75aadb', flag: 'ar' }];
    const hex = (c) => typeof c === 'number' ? '#' + c.toString(16).padStart(6, '0') : c;
    function wkTeams() {
        if (typeof STATE !== 'undefined' && STATE.wkMatch && typeof WK_TEAMS !== 'undefined') {
            return [STATE.wkMatch.me, STATE.wkMatch.opp].map(code => ({ code, color: WK_TEAMS[code].home[0], flag: WK_TEAMS[code].flag }));
        }
        if (typeof STATE !== 'undefined' && STATE.screen === 'playing' && typeof KIT !== 'undefined') {
            const codes = typeof hudCodes === 'function' ? hudCodes() : { red: 'RED', blue: 'BLU' };
            return [{ code: codes.red, color: hex(KIT[1].shirt), flag: null }, { code: codes.blue, color: hex(KIT[2].shirt), flag: null }];
        }
        return DEMO;
    }
    function flagImage(name) {
        if (!name) return null;
        if (!flags[name]) {
            const im = new Image();
            im.onload = () => { im.ready = true; last = ''; redraw(); };
            im.src = `media/flags/${name}.svg`;
            flags[name] = im;
        }
        return flags[name].ready ? flags[name] : null;
    }
    const lightness = (c) => {
        const n = parseInt(String(c).replace('#', ''), 16);
        return (0.2126 * ((n >> 16) & 255) + 0.7152 * ((n >> 8) & 255) + 0.0722 * (n & 255)) / 255;
    };

    function wkText(c, str, cx, cy, size, color) {
        c.font = `900 ${size}px ${WKF}`;
        c.fillStyle = color;
        c.textAlign = 'center';
        c.textBaseline = 'middle';
        c.fillText(str, cx, cy);
    }
    // the score: wide, bold figures, the zero with a slash through it as on the
    // World Cup screens
    function wkScore(c, str, cx, cy, size, color) {
        const wide = 1.35;
        c.save();
        c.translate(cx, cy);
        c.scale(wide, 1);
        wkText(c, str, 0, 0, size, color);
        const total = c.measureText(str).width;
        let x = -total / 2;
        for (const ch of str) {
            const w = c.measureText(ch).width;
            if (ch === '0') {
                c.strokeStyle = color;
                c.lineWidth = size * 0.075;
                c.lineCap = 'butt';
                c.beginPath();
                c.moveTo(x + w * 0.34, size * 0.17);
                c.lineTo(x + w * 0.66, -size * 0.17);
                c.stroke();
            }
            x += w;
        }
        c.restore();
    }
    function roundRect(c, x, y, w, h, r) {
        c.beginPath();
        c.moveTo(x + r, y); c.lineTo(x + w - r, y); c.quadraticCurveTo(x + w, y, x + w, y + r);
        c.lineTo(x + w, y + h - r); c.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
        c.lineTo(x + r, y + h); c.quadraticCurveTo(x, y + h, x, y + h - r);
        c.lineTo(x, y + r); c.quadraticCurveTo(x, y, x + r, y);
        c.closePath();
    }
    function wkPanel(c, x0, w, team, score) {
        c.fillStyle = team.color;
        c.fillRect(x0, 0, w, WKH);
        const shade = c.createLinearGradient(0, 0, 0, WKH);
        shade.addColorStop(0, 'rgba(255,255,255,0.10)');
        shade.addColorStop(1, 'rgba(0,0,0,0.20)');
        c.fillStyle = shade;
        c.fillRect(x0, 0, w, WKH);
        const ink = lightness(team.color) > 0.62 ? '#0d1a4f' : '#ffffff';
        // the flag in a white frame, or the team code when there is none
        const fw = 168, fh = 112, fx = x0 + w / 2 - fw / 2, fy = 30;
        const im = flagImage(team.flag);
        if (im) {
            c.save();
            roundRect(c, fx, fy, fw, fh, 10);
            c.clip();
            const k = Math.max(fw / (im.width || 3), fh / (im.height || 2));
            const iw = (im.width || 3) * k, ih = (im.height || 2) * k;
            c.drawImage(im, fx + fw / 2 - iw / 2, fy + fh / 2 - ih / 2, iw, ih);
            // a soft light from the top and the gold edge on its left, like the waving flags on the photo
            const sheen = c.createLinearGradient(fx, fy, fx + fw, fy + fh);
            sheen.addColorStop(0, 'rgba(255,255,255,0.22)');
            sheen.addColorStop(0.5, 'rgba(255,255,255,0)');
            sheen.addColorStop(1, 'rgba(0,0,0,0.18)');
            c.fillStyle = sheen;
            c.fillRect(fx, fy, fw, fh);
            c.restore();
            c.fillStyle = '#d9a640';
            c.fillRect(fx - 7, fy + 6, 7, fh - 12);
        } else {
            wkText(c, team.code, x0 + w / 2, fy + fh / 2, 84, ink);
        }
        wkScore(c, String(score), x0 + w / 2, 272, 200, ink);
    }
    // the line over the clock: THE FINAL only in the final, otherwise the round
    // the screens speak English, like the real ones
    const ROUND_EN = { r32: 'ROUND OF 32', r16: 'ROUND OF 16', qf: 'QUARTER-FINAL', sf: 'SEMI-FINAL', bronze: 'THIRD PLACE', final: 'THE FINAL' };
    function wkHeading() {
        const m = typeof STATE !== 'undefined' && STATE.wkMatch;
        if (!m || !m.f) return 'METLIFE STADIUM';
        if (m.f.kind === 'group') return 'GROUP ' + (typeof wkGroupOf === 'function' ? wkGroupOf(m.me) : '');
        return ROUND_EN[m.f.round] || 'WORLD CUP 26';
    }
    function wkCentre(c, x0, w, clock) {
        const bg = c.createLinearGradient(0, 0, 0, WKH);
        bg.addColorStop(0, '#16278a'); bg.addColorStop(1, '#0a1350');
        c.fillStyle = bg;
        c.fillRect(x0, 0, w, WKH);
        // gold rays bursting from behind the clock (the same every time)
        c.save();
        c.beginPath(); c.rect(x0, 0, w, WKH); c.clip();
        const cx = x0 + w / 2, cy = 190;
        let seed = 7;
        const rnd = () => { seed = (seed * 9301 + 49297) % 233280; return seed / 233280; };
        c.lineCap = 'round';
        for (let i = 0; i < 46; i++) {
            const a = (i / 46) * Math.PI * 2 + rnd() * 0.08;
            const r0 = 150 + rnd() * 70, r1 = r0 + 40 + rnd() * 90;
            c.strokeStyle = `rgba(${200 + rnd() * 40 | 0}, ${150 + rnd() * 40 | 0}, ${60 + rnd() * 30 | 0}, ${0.55 + rnd() * 0.35})`;
            c.lineWidth = 7 + rnd() * 7;
            c.beginPath();
            c.moveTo(cx + Math.cos(a) * r0 * 1.25, cy + Math.sin(a) * r0 * 0.85);
            c.lineTo(cx + Math.cos(a) * r1 * 1.25, cy + Math.sin(a) * r1 * 0.85);
            c.stroke();
        }
        c.restore();
        wkText(c, wkHeading(), cx, 62, 62, '#ffffff');
        wkText(c, clock, cx, 182, 188, '#ffffff');
        // the gold band
        const by = 292, bh = 66, bx0 = x0 + 70, bx1 = x0 + w - 70;
        const gold = c.createLinearGradient(bx0, 0, bx1, 0);
        gold.addColorStop(0, '#a8761f'); gold.addColorStop(0.5, '#e9bd5b'); gold.addColorStop(1, '#a8761f');
        c.fillStyle = gold;
        c.beginPath();
        c.moveTo(bx0 + 18, by); c.lineTo(bx1, by); c.lineTo(bx1 - 18, by + bh); c.lineTo(bx0, by + bh); c.closePath();
        c.fill();
        wkText(c, 'WORLD CUP 26', cx, by + bh / 2 + 2, 52, '#0d1a4f');
    }
    function drawWk(clock, s1, s2) {
        const c = wCtx, [a, b] = wkTeams();
        c.fillStyle = '#05070f'; c.fillRect(0, 0, WKW, WKH);
        wkPanel(c, 0, 300, a, s1);
        wkCentre(c, 300, 500, clock);
        wkPanel(c, 800, 300, b, s2);
        c.fillStyle = '#05070f';
        c.fillRect(298, 0, 4, WKH); c.fillRect(798, 0, 4, WKH);
        wTexture.needsUpdate = true;
    }

    function ensure() {
        if (canvas) return;
        let aniso = 8;
        try { if (typeof renderer !== 'undefined' && renderer) aniso = renderer.capabilities.getMaxAnisotropy(); } catch (_) {}
        const make = (w, h, sy) => {
            const cv = document.createElement('canvas');
            cv.width = w; cv.height = h;
            const cx = cv.getContext('2d');
            cx.setTransform(1, 0, 0, sy, 0, 0);    // draw in layout units
            const tex = new THREE.CanvasTexture(cv);
            tex.encoding = THREE.sRGBEncoding;
            tex.flipY = false;                     // glTF UVs
            tex.anisotropy = aniso;                // sharp when seen at an angle
            return [cv, cx, tex];
        };
        [canvas, ctx, texture] = make(CW, CH, CH / H);
        [rCanvas, rCtx, rTexture] = make(RW, RCH, RCH / RH);
        [wCanvas, wCtx, wTexture] = make(1024, 512, 512 / WKH);
        wCtx.setTransform(1024 / WKW, 0, 0, 512 / WKH, 0, 0);
        [kCanvas, kCtx, kTexture] = make(1024, 256, 256 / KH);
        [eCanvas, eCtx, eTexture] = make(CW2, CH2, 1);
        [aCanvas, aCtx, aTexture] = make(1024, 512, 512 / AH);
        [mCanvas, mCtx, mTexture] = make(MCW, MCH, 1);
        [bCanvas, bCtx, bTexture] = make(BW, BH, 1);
        [jCanvas, jCtx, jTexture] = make(1024, 1024, 1024 / JH);
        [xCanvas, xCtx, xTexture] = make(1024, 512, 512 / XH);
        [pCanvas, pCtx, pTexture] = make(1024, 512, 512 / PH_);
        [cCanvas, cCtx, cTexture] = make(1024, 512, 512 / CH_);
        [qCanvas, qCtx, qTexture] = make(1024, 1024, 1);
        [rbCanvas, rbCtx, rbTexture] = make(RBW, RBH, 1);
        [gCanvas, gCtx, gTexture] = make(1024, 1024, 1);
        [nCanvas, nCtx, nTexture] = make(1024, 1024, 1);
        [mbCanvas, mbCtx, mbTexture] = make(1024, 1024, 1);
        [sfCanvas, sfCtx, sfTexture] = make(4096, 512, 1);
        [azCanvas, azCtx, azTexture] = make(1024, 512, 1);
        [lvCanvas, lvCtx, lvTexture] = make(2048, 512, 1);
        [akCanvas, akCtx, akTexture] = make(2048, 512, 1);
        [bbCanvas, bbCtx, bbTexture] = make(1024, 512, 1);
        [atCanvas, atCtx, atTexture] = make(2048, 1024, 1);
        [luCanvas, luCtx, luTexture] = make(2048, 1024, 1);
        [hrCanvas, hrCtx, hrTexture] = make(2048, 1024, 1);
        [ahCanvas, ahCtx, ahTexture] = make(2048, 1024, 1);
        [nrCanvas, nrCtx, nrTexture] = make(2048, 512, 1);
        [lfCanvas, lfCtx, lfTexture] = make(2048, 512, 1);
        [bcCanvas, bcCtx, bcTexture] = make(2048, 1024, 1);
        [mzCanvas, mzCtx, mzTexture] = make(4096, 512, 1);
        [tzCanvas, tzCtx, tzTexture] = make(1024, 612, 1);
        [gxCanvas, gxCtx, gxTexture] = make(4096, 1024, 1);
        [cnCanvas, cnCtx, cnTexture] = make(CNW, CNH, 1);
        [agCanvas, agCtx, agTexture] = make(AGW, AGH, 1);
        [pgCanvas, pgCtx, pgTexture] = make(PGW, PGH, 1);
        [dcCanvas, dcCtx, dcTexture] = make(DCW, DCH, 1);
        [adoCanvas, adoCtx, adoTexture] = make(ADW, ADH, 1);
        [alCanvas, alCtx, alTexture] = make(ALW, ALH, 1);
        [maCanvas, maCtx, maTexture] = make(MAW, MAH, 1);
        [rvCanvas, rvCtx, rvTexture] = make(RVW, RVH, 1);
        [clCanvas, clCtx, clTexture] = make(CLW, CLH, 1);
        cnTexture.wrapS = THREE.RepeatWrapping;               // the ribbon's picture repeats all round the bowl
        cCtx.setTransform(1024 / CW_, 0, 0, 512 / CH_, 0, 0);
        pCtx.setTransform(1024 / PW_, 0, 0, 512 / PH_, 0, 0);
        xCtx.setTransform(1024 / XW, 0, 0, 512 / XH, 0, 0);
        jCtx.setTransform(1024 / JW, 0, 0, 1024 / JH, 0, 0);
        kCtx.setTransform(1024 / KW, 0, 0, 256 / KH, 0, 0);
    }

    // the band panel: [|0][|0][  00:00  ]
    //   left block  black, white figure, a thin stripe on its left: purple over white
    //   right block white, black figure, a thin stripe on its left: blue over yellow
    //   the clock   white on purple
    function drawRibbon(clock, s1, s2) {
        const c = rCtx, sq = RH, gap = 6, stripe = 16;
        c.fillStyle = BLACK; c.fillRect(0, 0, RW, RH);
        c.fillStyle = '#111114'; c.fillRect(0, 0, sq, RH);
        c.fillStyle = WHITE; c.fillRect(sq + gap, 0, sq, RH);
        c.fillStyle = PURPLE; c.fillRect(2 * (sq + gap), 0, RW - 2 * (sq + gap), RH);
        const bar = (x, top, bottom) => {
            c.fillStyle = top; c.fillRect(x, 0, stripe, RH / 2);
            c.fillStyle = bottom; c.fillRect(x, RH / 2, stripe, RH / 2);
        };
        bar(0, PURPLE, WHITE);
        bar(sq + gap, '#1f5dff', '#f2c230');
        const text = (str, cx, size, color) => {
            c.save();
            c.font = `bold ${size}px ${SERIF}`;
            c.fillStyle = color;
            c.textAlign = 'center';
            c.textBaseline = 'alphabetic';
            const capH = c.measureText('0').actualBoundingBoxAscent || size * 0.66;
            c.translate(cx, (RH + capH) / 2);
            c.scale(0.8, 1);
            c.fillText(str, 0, 0);
            c.restore();
        };
        text(String(s1), stripe + (sq - stripe) / 2, 190, WHITE);
        text(String(s2), sq + gap + stripe + (sq - stripe) / 2, 190, '#08080c');
        text(clock, 2 * (sq + gap) + (RW - 2 * (sq + gap)) / 2, 210, WHITE);
        rTexture.needsUpdate = true;
    }

    // the screen's lettering: Times Bold, narrowed and set tight, centred in a box
    function narrow(text, cx, top, size, color) {
        ctx.save();
        ctx.font = `bold ${size}px ${SERIF}`;
        ctx.fillStyle = color;
        ctx.textAlign = 'center';
        ctx.textBaseline = 'alphabetic';
        const m = ctx.measureText('0');
        const capH = m.actualBoundingBoxAscent || size * 0.66;
        ctx.translate(cx, top + capH);
        ctx.scale(0.8, 1);
        if ('letterSpacing' in ctx) ctx.letterSpacing = `${-size * 0.02}px`;
        ctx.fillText(text, 0, 0);
        ctx.restore();
        return capH;
    }

    function digitsIn(text, x0, y0, x1, y1, size, color) {
        ctx.font = `bold ${size}px ${SERIF}`;
        const capH = ctx.measureText('0').actualBoundingBoxAscent || size * 0.66;
        narrow(text, (x0 + x1) / 2, (y0 + y1 - capH) / 2, size, color);
    }

    function shieldPath(cx, cy, w, h, c = ctx) {
        const r = w / 2, yTop = cy - h / 2, yMid = cy + h * 0.05;
        c.beginPath();
        c.moveTo(cx - r, yTop);
        c.lineTo(cx + r, yTop);
        c.lineTo(cx + r, yMid);
        c.ellipse(cx, yMid, r, h * 0.45, 0, 0, Math.PI);
        c.closePath();
    }

    function cpuShield(cx, cy, s, c = ctx) {
        shieldPath(cx, cy, 147 * s, 186 * s, c); c.fillStyle = '#eceef2'; c.fill();
        shieldPath(cx, cy, 128 * s, 166 * s, c); c.fillStyle = '#1c2c5c'; c.fill();
        c.fillStyle = '#eceef2';
        c.fillRect(cx - 64 * s, cy - 45 * s, 128 * s, 19 * s);
        c.font = `bold ${42 * s}px Arial, Helvetica, sans-serif`;
        c.textAlign = 'center';
        c.textBaseline = 'middle';
        c.fillText('CPU', cx, cy + 16 * s);
    }

    // ---- De Kuip: the long red board (16:3.2, drawn 1200 x 240) ----
    const KW = 1200, KH = 240, KTOP = 22, KSPLIT = 945;
    const KF = '"Barlow Semi Condensed", "Arial Narrow", sans-serif';
    const KRED = '#e3302a', KINK = '#2a2326', KWHITE = '#f4f2ee';
    let kCanvas = null, kCtx = null, kTexture = null;
    let kuipFont = false, kuipLogo = null, kuipLogoSrc = null;
    if (typeof document !== 'undefined' && document.fonts && document.fonts.load) {
        document.fonts.load(`700 120px "Barlow Semi Condensed"`).then(() => { kuipFont = true; last = ''; redraw(); }).catch(() => {});
    }
    function loadKuipLogo(src) {
        if (!src || src === kuipLogoSrc) return;
        kuipLogoSrc = src;
        const im = new Image();
        im.onload = () => { kuipLogo = im; last = ''; redraw(); };
        im.src = src;                              // missing file: the white disc stays
    }
    // the visitors' crest after the score: for now always Ajax's (as on the
    // photo of Feyenoord - Ajax), without the file the CPU shield
    const KUIP_AWAY = 'img/logo3.png';
    let kuipAway = null;
    function loadKuipAway() {
        if (kuipAway || typeof Image === 'undefined') return;
        const im = new Image();
        im.onload = () => { kuipAway = im; last = ''; redraw(); };
        im.src = KUIP_AWAY;
    }
    // ---- El Campín: the big screen (2:1) ----
    const CW2 = 2048, CH2 = 1024;
    const CF = '"Montserrat", "Arial", sans-serif';
    let eCanvas = null, eCtx = null, eTexture = null, campinFont = false;
    if (typeof document !== 'undefined' && document.fonts && document.fonts.load) {
        Promise.all([document.fonts.load(`600 150px "Montserrat"`), document.fonts.load(`800 150px "Montserrat"`)])
            .then(() => { campinFont = true; last = ''; redraw(); }).catch(() => {});
    }
    function campinTeams() {
        if (typeof STATE !== 'undefined' && STATE.screen === 'playing' && typeof KIT !== 'undefined') {
            const codes = typeof hudCodes === 'function' ? hudCodes() : { red: 'RED', blue: 'BLU' };
            return [{ code: codes.red, color: hex(KIT[1].shirt) }, { code: codes.blue, color: hex(KIT[2].shirt) }];
        }
        return [{ code: 'BOG', color: '#1d5cd6' }, { code: 'CPU', color: '#12a150' }];   // blue against green, as on the photo
    }
    // As on the photo of Millonarios - Santa Fe there (2 : 0): the lit picture of
    // 1600 x 1000 on the black board, running from blue over black to red
    // (the colours measured on it), the crests, the score with a small colon,
    // the league's badge under it. FINAL stands over it when the match is
    // over, the clock while it is on. The blue team's goals count at the blue
    // crest, the red team's at the red one.
    const CPX = 224, CPY = 12, CP_FONT = '"Montserrat", "Arial", sans-serif';
    const CP_STOPS = [[0, 44, 100, 216], [0.02, 40, 95, 207], [0.081, 31, 74, 182], [0.1625, 19, 49, 148], [0.244, 10, 29, 111], [0.325, 2, 10, 64], [0.375, 1, 3, 41], [0.425, 1, 1, 15], [0.475, 1, 0, 3], [0.5, 3, 0, 2], [0.525, 12, 1, 2],
        [0.575, 37, 3, 4], [0.625, 73, 10, 8], [0.675, 117, 21, 13], [0.75, 176, 36, 25], [0.83, 217, 46, 36], [0.9125, 230, 55, 49], [0.98, 233, 77, 55], [1, 236, 88, 60]];
    let cpMillos = null, cpSantaFe = null, cpLeague = null, cpBase = null, cpBaseKey = '';
    function loadCampinLogos() {
        if (cpMillos || typeof Image === 'undefined') return;
        const load = (src, set) => { const im = new Image(); im.onload = () => { set(im); last = ''; redraw(); }; im.src = src; };
        load('media/hud/millonarios.png', (im) => { cpMillos = im; });
        load('media/hud/santafe.png', (im) => { cpSantaFe = im; });
        load('media/hud/betplay.png', (im) => { cpLeague = im; });
    }
    // a crest of height h on (cx, cy), a white edge of `rim` round its own outline
    function cpCrest(c, im, cx, cy, h, rim) {
        if (!im) return;
        const w = h * im.width / im.height;
        if (rim) {
            const t = document.createElement('canvas'); t.width = Math.ceil(w); t.height = Math.ceil(h);
            const x = t.getContext('2d'); x.imageSmoothingQuality = 'high';
            x.drawImage(im, 0, 0, t.width, t.height);
            x.globalCompositeOperation = 'source-in'; x.fillStyle = '#f6f6f8'; x.fillRect(0, 0, t.width, t.height);
            for (let k = 0; k < 24; k++) c.drawImage(t, cx - w / 2 + Math.cos(k * Math.PI / 12) * rim, cy - h / 2 + Math.sin(k * Math.PI / 12) * rim, w, h);
        }
        c.drawImage(im, cx - w / 2, cy - h / 2, w, h);
    }
    function cpDrawBase() {
        const key = `${!!cpMillos}${!!cpSantaFe}${!!cpLeague}`;
        if (cpBase && key === cpBaseKey) return;
        cpBaseKey = key;
        if (!cpBase) { cpBase = document.createElement('canvas'); cpBase.width = CW2; cpBase.height = CH2; }
        const c = cpBase.getContext('2d');
        c.imageSmoothingQuality = 'high';
        c.fillStyle = '#000000'; c.fillRect(0, 0, CW2, CH2);
        c.save(); c.translate(CPX, CPY);
        const g = c.createLinearGradient(0, 0, 1600, 0);
        const lift = (v) => Math.min(255, Math.round(v * 1.06));      // what the pixels' lines take away
        CP_STOPS.forEach(([t, r, gr, b]) => g.addColorStop(t, `rgb(${lift(r)},${lift(gr)},${lift(b)})`));
        c.fillStyle = g; c.fillRect(0, 0, 1600, 1000);
        cpCrest(c, cpMillos, 241, 506, 312, 5);
        cpCrest(c, cpSantaFe, 1347, 505, 306, 7);
        cpCrest(c, cpLeague, 799, 798, 236, 0);
        c.restore();
    }
    function drawCampin(clock, s1, s2) {
        if (!eCtx || activeStyle !== 'campin') return;
        const c = eCtx, on = typeof STATE !== 'undefined';
        const playing = on && STATE.screen === 'playing';
        // not in a match (Stadion kiezen, the test page): the board of the photo
        const demo = !playing && clock === '00:00' && !s1 && !s2 && !(on && STATE.screen === 'over');
        const over = demo || (on && STATE.screen === 'over') || (playing && typeof formatClock === 'function' && STATE.gameDuration > 0 && clock === formatClock(STATE.gameDuration));
        const blue = demo ? 2 : s2, red = demo ? 0 : s1;
        cpDrawBase();
        c.drawImage(cpBase, 0, 0);
        c.save(); c.translate(CPX, CPY);
        // set on its figures' middle; narrowed or widened to the photo's letters
        const text = (str, x, y, size, weight, sx, maxW) => {
            c.save(); c.translate(x, y); c.scale(sx, 1);
            c.font = `${weight} ${size}px ${CP_FONT}`; c.fillStyle = '#ffffff'; c.textAlign = 'center'; c.textBaseline = 'alphabetic';
            c.fillText(str, 0, size * 0.35, maxW); c.restore();
        };
        text(over ? 'FINAL' : clock, 802, 223, 187, 800, 0.82, 720);
        text(String(blue), 648, 507, 230, 600, 0.68, 260);
        text(String(red), 945, 507, 230, 600, 0.68, 260);
        c.fillStyle = '#ffffff';
        for (const y of [484, 534]) { c.beginPath(); c.arc(797, y, 10, 0, Math.PI * 2); c.fill(); }
        c.restore();
        rbPixels(c, CPX, CPY, 1600, 1000, 100);
        eTexture.needsUpdate = true;
    }

    // ---- the Johan Cruijff ArenA: the screen over each end (14.5 x 7.7 m, drawn 1024 x 541) ----
    // As on the photos of the screen in a match: an almost black board, the
    // clock small at the top, the home logo in a white disc on the left, the
    // away side's badge on the right, between them the score in the screen's
    // own figures (square with round corners, a slash through the 0) with a
    // long bar between them. The lower part of the board stays empty.
    const AW = 1024, AH = 541;
    let aCanvas = null, aCtx = null, aTexture = null;
    let arenaLogo = null, arenaLogoSrc = null;
    function loadArenaLogo(src) {
        if (!src || src === arenaLogoSrc) return;
        arenaLogoSrc = src;
        const im = new Image();
        im.onload = () => { arenaLogo = im; last = ''; redraw(); };
        im.src = src;                              // missing file: a white disc with the short name
    }
    // for now the away side shows the game's own club badge (a test), as the
    // screen shows the visitors' crest; without the file a disc in their colour
    const ARENA_AWAY = 'img/logo2.png';
    let arenaAway = null;
    function loadArenaAway() {
        if (arenaAway || typeof Image === 'undefined') return;
        const im = new Image();
        im.onload = () => { arenaAway = im; last = ''; redraw(); };
        im.src = ARENA_AWAY;
    }
    // the figures as strokes in a unit box (x right, y down); the corners rounded
    const ARENA_GLYPHS = {
        '0': [[[0, 0], [1, 0], [1, 1], [0, 1], 'z']],
        '1': [[[0.18, 0.2], [0.62, 0], [0.62, 1]]],
        '2': [[[0, 0], [1, 0], [1, 0.5], [0, 0.5], [0, 1], [1, 1]]],
        '3': [[[0, 0], [1, 0], [1, 1], [0, 1]], [[0.3, 0.5], [1, 0.5]]],
        '4': [[[0.78, 1], [0.78, 0], [0, 0.66], [1, 0.66]]],
        '5': [[[1, 0], [0, 0], [0, 0.48], [1, 0.48], [1, 1], [0, 1]]],
        '6': [[[1, 0], [0, 0], [0, 1], [1, 1], [1, 0.5], [0, 0.5]]],
        '7': [[[0, 0], [1, 0], [1, 0.28], [0.42, 1]]],
        '8': [[[0, 0], [1, 0], [1, 1], [0, 1], 'z'], [[0, 0.5], [1, 0.5]]],
        '9': [[[1, 0.5], [0, 0.5], [0, 0], [1, 0], [1, 1], [0, 1]]],
    };
    function arenaFigure(c, ch, x, y, w, h, lw) {
        const g = ARENA_GLYPHS[ch];
        if (!g) return;
        const ix = x + lw / 2, iy = y + lw / 2, iw = w - lw, ih = h - lw;
        const r = Math.min(iw, ih) * 0.42;
        c.lineWidth = lw; c.lineCap = 'round'; c.lineJoin = 'round';
        g.forEach((line) => {
            const closed = line[line.length - 1] === 'z';
            const pts = (closed ? line.slice(0, -1) : line).map(([u, v]) => [ix + u * iw, iy + v * ih]);
            c.beginPath();
            if (closed) {
                const n = pts.length, mid = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
                const s0 = mid(pts[n - 1], pts[0]);
                c.moveTo(s0[0], s0[1]);
                for (let k = 0; k < n; k++) c.arcTo(pts[k][0], pts[k][1], pts[(k + 1) % n][0], pts[(k + 1) % n][1], r);
                c.closePath();
            } else {
                c.moveTo(pts[0][0], pts[0][1]);
                for (let k = 1; k < pts.length - 1; k++) c.arcTo(pts[k][0], pts[k][1], pts[k + 1][0], pts[k + 1][1], r);
                c.lineTo(pts[pts.length - 1][0], pts[pts.length - 1][1]);
            }
            c.stroke();
        });
        if (ch === '0') {                                   // the slash through the 0, thinner
            c.lineWidth = lw * 0.62;
            c.beginPath();
            c.moveTo(ix + iw * 0.3, iy + ih * 0.7);
            c.lineTo(ix + iw * 0.7, iy + ih * 0.3);
            c.stroke();
        }
    }
    // a string of figures (and ':'), centred on cx
    function arenaString(c, str, cx, y, h, lw, aspect, gap) {
        const w = h * aspect;
        const widths = [...str].map(ch => ch === ':' ? h * 0.22 : w);
        const total = widths.reduce((a, b) => a + b, 0) + gap * (str.length - 1);
        let x = cx - total / 2;
        [...str].forEach((ch, k) => {
            if (ch === ':') {
                const d = lw * 1.1;
                c.fillRect(x + widths[k] / 2 - d / 2, y + h * 0.27 - d / 2, d, d);
                c.fillRect(x + widths[k] / 2 - d / 2, y + h * 0.73 - d / 2, d, d);
            } else {
                arenaFigure(c, ch, x, y, w, h, lw);
            }
            x += widths[k] + gap;
        });
    }
    function drawArena(clock, s1, s2) {
        const c = aCtx;
        // in a match the two sides; on the test page Ajax against the CPU
        const playing = typeof STATE !== 'undefined' && STATE.screen === 'playing';
        const [ta, tb] = playing ? campinTeams() : [{ code: 'AJA', color: '#d2122e' }, { code: 'CPU', color: '#1c2c5c' }];
        c.fillStyle = '#1b1c1f'; c.fillRect(0, 0, AW, AH);
        c.fillStyle = '#f2f2f2'; c.strokeStyle = '#f2f2f2';
        // the clock, small at the top
        arenaString(c, clock, AW / 2, 66, 46, 7, 0.62, 7);
        // a badge each side: the home logo in a white disc, the away side a disc in its colour
        const R = 88, BY = 262;
        const badge = (cx, team, img) => {
            if (img && img === arenaAway) {                 // a crest as it is, no disc, as on the photos
                const k = Math.min(2.1 * R / img.width, 2.1 * R / img.height);
                c.drawImage(img, cx - img.width * k / 2, BY - img.height * k / 2, img.width * k, img.height * k);
                return;
            }
            c.save();
            c.beginPath(); c.arc(cx, BY, R, 0, Math.PI * 2); c.closePath();
            c.fillStyle = '#f4f4f4'; c.fill();
            if (img) {
                c.clip();
                const k = (2 * R) / Math.min(img.width, img.height) * 1.02;
                c.drawImage(img, cx - img.width * k / 2, BY - img.height * k / 2, img.width * k, img.height * k);
            } else {
                c.fillStyle = team.color;
                c.beginPath(); c.arc(cx, BY, R - 12, 0, Math.PI * 2); c.fill();
                c.fillStyle = lightness(team.color) > 0.62 ? '#1b1c1f' : '#f4f4f4';
                c.font = `700 50px ${CF}`; c.textAlign = 'center'; c.textBaseline = 'middle';
                c.fillText(team.code, cx, BY + 3);
            }
            c.restore();
        };
        badge(146, ta, arenaLogo);
        badge(AW - 146, tb, arenaAway);
        // the score: the figures and the long bar between them
        c.fillStyle = '#f2f2f2'; c.strokeStyle = '#f2f2f2';
        const FH = 176, FY = BY - FH / 2, LW = 25;
        arenaString(c, String(s1), AW / 2 - 168, FY, FH, LW, 0.46, 14);
        arenaString(c, String(s2), AW / 2 + 168, FY, FH, LW, 0.46, 14);
        c.lineCap = 'round'; c.lineWidth = 22;
        c.beginPath(); c.moveTo(AW / 2 - 62, BY); c.lineTo(AW / 2 + 62, BY); c.stroke();
        aTexture.needsUpdate = true;
    }

    // ---- Montjuïc: the screen over the south curve (1000 x 690 on a 1024 x 512 canvas; 11 x 7.6 m) ----
    // as on the photo of a Clásico there: Barça's half blue, the other red,
    // the crests outside, the two scores big by the seam, under each score
    // the minutes of that side's goals; the match clock small at the bottom
    const MW = 1000, MH = 690, MCW = 1024, MCH = 512;
    const M_FONT = '"Barlow Condensed", "Arial Narrow", sans-serif';
    let mCanvas = null, mCtx = null, mTexture = null;
    let mGoals = [[], []], mPrev = [0, 0];
    // the minute of each goal, from the clock when a score goes up
    function montjuicGoals(clock, s1, s2) {
        const now = [s1, s2];
        if (s1 + s2 === 0) mGoals = [[], []];
        // a match lasts STATE.gameDuration seconds (90): played out over 90 minutes
        const [mm, ss] = clock.split(':').map((v) => parseInt(v, 10) || 0);
        const dur = (typeof STATE !== 'undefined' && STATE.gameDuration) || 90;
        const min = Math.max(1, Math.min(120, Math.ceil((mm * 60 + ss) * 90 / dur)));
        for (let k = 0; k < 2; k++) {
            if (now[k] > mPrev[k]) for (let i = mPrev[k]; i < now[k]; i++) mGoals[k].push(min);
            else if (now[k] < mPrev[k]) mGoals[k].length = Math.min(mGoals[k].length, now[k]);
        }
        mPrev = now;
    }
    function drawMontjuic(clock, s1, s2) {
        const c = mCtx, SEAM = 497;
        c.setTransform(MCW / MW, 0, 0, MCH / MH, 0, 0);
        c.fillStyle = '#4a66dc'; c.fillRect(0, 0, SEAM, MH);
        c.fillStyle = '#e65f59'; c.fillRect(SEAM, 0, MW - SEAM, MH);
        // the LED rows, faint
        c.fillStyle = 'rgba(0,0,0,0.05)';
        for (let y = 0; y < MH; y += 6) c.fillRect(0, y, MW, 2);
        const crest = (im, x, y, box) => {
            if (!im) return;
            const k = Math.min(box / im.width, box / im.height);
            c.drawImage(im, x - im.width * k / 2, y - im.height * k / 2, im.width * k, im.height * k);
        };
        crest(fcbLogo, 153, 160, 175);
        crest(rmLogo, 845, 160, 160);
        c.fillStyle = '#f7f6f4'; c.textBaseline = 'middle';
        c.font = `700 340px ${M_FONT}`; c.textAlign = 'center';
        c.fillText(String(s1), 390, 160);
        c.fillText(String(s2), 618, 160);
        // the goals: one line each, the fourth and later run on the last line
        const lines = (mins) => {
            const out = mins.slice(0, 2).map((m) => `GOL ${m}'`);
            if (mins.length > 2) out.push('GOL ' + mins.slice(2).map((m) => `${m}'`).join(' '));
            return out;
        };
        c.font = `700 40px ${M_FONT}`;
        c.textAlign = 'right';
        lines(mGoals[0]).forEach((t, i) => c.fillText(t, 440, 358 + i * 84, 400));
        c.textAlign = 'left';
        lines(mGoals[1]).forEach((t, i) => c.fillText(t, 560, 358 + i * 84, 400));
        c.font = `600 46px ${M_FONT}`; c.textAlign = 'center';
        c.fillText(clock, SEAM, 640);
        c.setTransform(1, 0, 0, 1, 0, 0);
        mTexture.needsUpdate = true;
    }

    // ---- Jan Breydel: the scoreboard in the south-west corner (1000 x 680 on a 1024 x 1024 canvas; 10 x 6.8 m) ----
    const JW = 1000, JH = 680, J_BAR = 560, J_FONT = '"Barlow Condensed", "Arial Narrow", sans-serif';
    const J_SERIF = 'Georgia, "Times New Roman", serif';
    let jCanvas = null, jCtx = null, jTexture = null, cbLogo = null, ceLogo = null;
    function loadJanLogos() {
        if (typeof Image === 'undefined' || cbLogo) return;
        const load = (src, set) => { const im = new Image(); im.onload = () => { set(im); last = ''; redraw(); }; im.src = src; };
        load('media/hud/clubbrugge.png', (im) => { cbLogo = im; });
        load('media/hud/cerclebrugge.png', (im) => { ceLogo = im; });
    }
    function janAd() { return Math.floor(Date.now() / 8000) % 4; }
    // the adverts: plain panels in the style of the photos (a wine merchant's
    // red with white serif capitals), with the club's and the city's words
    function janAdvert(c, k) {
        const H = J_BAR;
        c.textAlign = 'center'; c.textBaseline = 'middle';
        if (k === 0) {
            c.fillStyle = '#d23a32'; c.fillRect(0, 0, JW, H);
            c.fillStyle = '#fbeee6';
            c.font = `400 52px ${J_SERIF}`; c.fillText('VAN', JW / 2, 120);
            c.font = `400 150px ${J_SERIF}`; c.fillText('BRUGGE', JW / 2, 245);
            c.font = `400 44px ${J_SERIF}`; c.fillText('SINDS 1891', JW / 2, 360);
            c.strokeStyle = '#fbeee6'; c.lineWidth = 6;
            c.beginPath(); c.arc(JW / 2, 455, 34, 0, Math.PI * 2); c.stroke();
            c.beginPath(); c.moveTo(JW / 2 - 90, 455); c.lineTo(JW / 2 - 40, 455); c.moveTo(JW / 2 + 40, 455); c.lineTo(JW / 2 + 90, 455); c.stroke();
        } else if (k === 1) {
            c.fillStyle = '#0d0d10'; c.fillRect(0, 0, JW, H);
            c.fillStyle = '#1d5cc0';
            for (let i = -4; i < 12; i++) { c.beginPath(); c.moveTo(i * 120, H); c.lineTo(i * 120 + 60, H); c.lineTo(i * 120 + 60 + H * 0.6, 0); c.lineTo(i * 120 + H * 0.6, 0); c.closePath(); c.fill(); }
            c.fillStyle = 'rgba(10,10,14,0.82)'; c.fillRect(0, 150, JW, 260);
            c.fillStyle = '#ffffff'; c.font = `700 170px ${J_FONT}`; c.fillText('NO SWEAT NO GLORY', JW / 2, 285, JW - 80);
        } else if (k === 2) {
            c.fillStyle = '#f1f0ec'; c.fillRect(0, 0, JW, H);
            c.fillStyle = '#0d4fa8'; c.font = `700 150px ${J_FONT}`; c.fillText('JAN BREYDEL', JW / 2, 220);
            c.fillStyle = '#16181c'; c.font = `600 74px ${J_FONT}`; c.fillText('STADION · BRUGGE', JW / 2, 345);
            c.fillStyle = '#0d4fa8'; c.fillRect(0, H - 40, JW, 40);
        } else {
            c.fillStyle = '#0a7a48'; c.fillRect(0, 0, JW, H);
            c.fillStyle = '#0b0b0d'; c.fillRect(0, 0, JW, 60); c.fillRect(0, H - 60, JW, 60);
            c.fillStyle = '#ffffff'; c.font = `700 160px ${J_FONT}`; c.fillText('CERCLE BRUGGE', JW / 2, 285, JW - 80);
        }
    }
    function drawJanBreydel(clock, s1, s2) {
        const c = jCtx;
        janAdvert(c, janAd());
        // the bar: deep blue, lighter round the clock, white figures, arrows pointing at the clock
        const y0 = J_BAR, h = JH - J_BAR, ym = y0 + h / 2;
        const g = c.createLinearGradient(0, 0, JW, 0);
        g.addColorStop(0, '#0f2a9a'); g.addColorStop(0.5, '#2a56d8'); g.addColorStop(1, '#0f2a9a');
        c.fillStyle = g; c.fillRect(0, y0, JW, h);
        c.fillStyle = '#081a70'; c.fillRect(0, y0, JW, 4);
        const badge = (img, cx, size) => {
            if (!img) return;
            const k = Math.min(size / img.width, size / img.height);
            c.drawImage(img, cx - img.width * k / 2, ym - img.height * k / 2, img.width * k, img.height * k);
        };
        badge(cbLogo, 60, 104);
        badge(ceLogo, JW - 60, 96);
        c.fillStyle = '#ffffff'; c.textAlign = 'center'; c.textBaseline = 'middle';
        c.font = `700 104px ${J_FONT}`;
        c.fillText(String(s1), 250, ym + 4);
        c.fillText(String(s2), JW - 250, ym + 4);
        c.fillStyle = '#5fa0ff';
        c.beginPath(); c.moveTo(330, y0 + 22); c.lineTo(372, ym); c.lineTo(330, y0 + h - 22); c.closePath(); c.fill();
        c.beginPath(); c.moveTo(JW - 330, y0 + 22); c.lineTo(JW - 372, ym); c.lineTo(JW - 330, y0 + h - 22); c.closePath(); c.fill();
        c.fillStyle = '#ffffff'; c.font = `700 84px ${J_FONT}`;
        c.fillText(clock, JW / 2, ym + 3);
        jTexture.needsUpdate = true;
    }

    // ---- Joseph Marien: the scoreboard over the north-east end (1000 x 612 on a 1024 x 512 canvas; 8 x 4.9 m) ----
    const XW = 1000, XH = 612;
    let xCanvas = null, xCtx = null, xTexture = null, usgLogo = null, xAwayLogo = null;
    function loadMarienLogos() {
        if (typeof Image === 'undefined' || usgLogo) return;
        const load = (src, set) => { const im = new Image(); im.onload = () => { set(im); last = ''; redraw(); }; im.src = src; };
        load('media/hud/union.png', (im) => { usgLogo = im; });
        load('media/hud/clubbrugge.png', (im) => { xAwayLogo = im; });
    }
    function drawMarien(clock, s1, s2) {
        const c = xCtx;
        c.fillStyle = '#0b0c0f'; c.fillRect(0, 0, XW, XH);
        c.fillStyle = '#1b8f88'; c.fillRect(0, 128, 58, XH - 128);
        c.fillStyle = '#2140b0'; c.fillRect(276, 172, 76, XH - 172); c.fillRect(812, 172, 76, XH - 172);
        const crest = (img, cx, cy, h) => {
            if (!img) return;
            const k = h / img.height;
            c.drawImage(img, cx - img.width * k / 2, cy - h / 2, img.width * k, h);
        };
        crest(usgLogo, 262, 382, 250);
        crest(xAwayLogo, 730, 380, 236);
        c.textAlign = 'center'; c.textBaseline = 'middle';
        c.fillStyle = '#b9a76a'; c.font = `600 46px ${J_FONT}`;
        c.fillText('VS', 505, 364);
        c.fillStyle = '#ffffff'; c.font = `600 86px ${J_FONT}`;
        c.fillText(String(s1), 284, 86);
        c.fillText(clock, 462, 86);
        c.fillText(String(s2), 650, 86);
        xTexture.needsUpdate = true;
    }

    // ---- Philips Stadion: the four screens (1000 x 562 on a 1024 x 512 canvas; 8 x 4.5 m) ----
    const PW_ = 1000, PH_ = 562;
    let pCanvas = null, pCtx = null, pTexture = null, psvLogo = null, pAwayLogo = null;
    function loadPhilipsLogos() {
        if (typeof Image === 'undefined' || psvLogo) return;
        const load = (src, set) => { const im = new Image(); im.onload = () => { set(im); last = ''; redraw(); }; im.src = src; };
        load('img/psvlogo.svg', (im) => { psvLogo = im; });
        load('img/logo3.png', (im) => { pAwayLogo = im; });
    }
    function drawPhilips(clock, s1, s2) {
        const c = pCtx;
        // the board: orange-red, a shade lighter left of the slanting line
        c.fillStyle = '#ea573b'; c.fillRect(0, 0, PW_, PH_);
        c.fillStyle = '#ee6a50';
        c.beginPath(); c.moveTo(0, 0); c.lineTo(548, 0); c.lineTo(548, 112); c.lineTo(424, PH_); c.lineTo(0, PH_); c.closePath(); c.fill();
        c.strokeStyle = '#f6a690'; c.lineWidth = 4;
        c.beginPath(); c.moveTo(520, 112); c.lineTo(548, 112); c.lineTo(424, PH_); c.stroke();
        // the bar along the top: the club's words, PSV, the clock
        c.fillStyle = '#f7f5f2'; c.fillRect(26, 32, 450, 80);
        c.fillStyle = '#26222b'; c.fillRect(476, 32, 176, 80);
        c.fillStyle = '#f7f5f2'; c.fillRect(652, 32, 196, 80);
        c.textAlign = 'center'; c.textBaseline = 'middle';
        c.fillStyle = '#4a4450'; c.font = `600 30px ${J_FONT}`;
        c.fillText('VOOR DE SUPPORTERS,', 251, 56, 420);
        c.fillText('DE CLUB EN DE STAD', 251, 89, 420);
        c.fillStyle = '#f7f5f2'; c.font = `700 44px ${J_SERIF}`;
        c.fillText('PSV', 564, 74, 160);
        c.fillStyle = '#2b2831'; c.font = `800 64px ${J_FONT}`;
        c.fillText(clock, 750, 74, 180);
        // the crests in white discs
        const disc = (img, cx, cy, r) => {
            c.fillStyle = '#f7f5f2';
            c.beginPath(); c.ellipse(cx, cy, r * 1.08, r, 0, 0, Math.PI * 2); c.fill();
            if (!img) return;
            const k = Math.min(r * 1.6 / img.width, r * 1.6 / img.height);
            c.drawImage(img, cx - img.width * k / 2, cy - img.height * k / 2, img.width * k, img.height * k);
        };
        // PSV's own logo carries its white oval (img/psvlogo.svg)
        if (psvLogo) {
            const w = psvLogo.naturalWidth || psvLogo.width || 741, h = psvLogo.naturalHeight || psvLogo.height || 604;
            const k = Math.min(200 / w, 190 / h);
            c.drawImage(psvLogo, 146 - w * k / 2, 286 - h * k / 2, w * k, h * k);
        }
        disc(pAwayLogo, 846, 296, 74);
        // the score: heavy white figures, leaning a little, a bar between them
        c.fillStyle = '#ffffff';
        c.font = `italic 900 250px ${J_FONT}`;
        c.fillText(String(s1), 356, 308);
        c.fillText(String(s2), 640, 308);
        c.beginPath(); c.moveTo(474, 280); c.lineTo(530, 280); c.lineTo(524, 306); c.lineTo(468, 306); c.closePath(); c.fill();
        pTexture.needsUpdate = true;
    }

    // ---- Estadio Centenario: the screen over the Colombes (1000 x 538 on a 1024 x 512 canvas; 12.48 x 6.72 m) ----
    const CW_ = 1000, CH_ = 538;
    const C_FONT = '"Montserrat", "Barlow", "Arial", sans-serif';
    let cCanvas = null, cCtx = null, cTexture = null, cHome = null, cAway = null;
    function loadCentenarioLogos() {
        if (typeof Image === 'undefined' || cHome) return;
        const load = (src, set) => { const im = new Image(); im.onload = () => { set(im); last = ''; redraw(); }; im.src = src; };
        load('media/hud/boca.png', (im) => { cHome = im; });
        load('media/hud/millonarios.png', (im) => { cAway = im; });
    }
    function drawCentenario(clock, s1, s2) {
        const c = cCtx;
        c.fillStyle = '#170f0f'; c.fillRect(0, 0, CW_, CH_);
        // the haze: big soft patches of dark red and burnt orange, overlapping
        const blob = (x, y, r, col) => { c.fillStyle = col; c.beginPath(); c.arc(x, y, r, 0, Math.PI * 2); c.fill(); };
        c.globalAlpha = 0.28;
        blob(660, 170, 300, '#6a1e16'); blob(260, 460, 320, '#5a1a14'); blob(860, 470, 260, '#7a3416');
        blob(130, 150, 230, '#6e3a1a'); blob(500, 330, 220, '#4a1612'); blob(380, 120, 200, '#5a2416');
        c.globalAlpha = 0.18;
        blob(720, 480, 180, '#b0561f'); blob(200, 260, 160, '#a04a1c'); blob(560, 90, 150, '#a2441e'); blob(900, 260, 140, '#8a3418');
        c.globalAlpha = 1;
        // the golden arcs down both edges, outside the crests
        const arcs = (cx, dir) => {
            [[20, '#c98a3c'], [8, '#f2c472']].forEach(([w, col], i) => {
                c.strokeStyle = col; c.lineWidth = w;
                for (let k = 0; k < 2; k++) {
                    c.beginPath();
                    c.ellipse(cx + dir * (k * 34 + i * 5), 300, 70 + k * 22, 250, 0, dir > 0 ? Math.PI * 0.6 : -Math.PI * 0.4, dir > 0 ? Math.PI * 1.4 : Math.PI * 0.4);
                    c.stroke();
                }
            });
        };
        arcs(70, -1);
        arcs(930, 1);
        // the bar along the top
        c.fillStyle = '#2a2a2d'; c.fillRect(0, 0, CW_, 46);
        c.fillStyle = '#f2f2f0'; c.font = `700 29px ${C_FONT}`; c.textAlign = 'left'; c.textBaseline = 'middle';
        c.fillText('MONUMENTO AL FÚTBOL MUNDIAL - ESTADIO CENTENARIO', 12, 24, CW_ - 24);
        // the golden cup and its name
        c.save(); c.translate(500, 104);
        c.fillStyle = '#d9a24a';
        c.beginPath();
        c.moveTo(-22, -34); c.lineTo(22, -34); c.lineTo(16, -6); c.quadraticCurveTo(10, 8, 5, 12);
        c.lineTo(9, 30); c.lineTo(-9, 30); c.lineTo(-5, 12); c.quadraticCurveTo(-10, 8, -16, -6); c.closePath(); c.fill();
        c.fillStyle = '#8a5a20'; for (let k = -2; k <= 2; k++) c.fillRect(k * 7 - 1.5, -30, 3, 28);
        c.restore();
        c.fillStyle = '#f2f2f0'; c.textAlign = 'center';
        c.font = `600 11px ${C_FONT}`; c.fillText('CONMEBOL', 500, 146);
        c.font = `800 20px ${C_FONT}`; c.fillText('LIBERTADORES', 500, 164);
        // the faded crest of the visitors in the top corner, as on the photo
        if (cAway) {
            c.globalAlpha = 0.14;
            const k = 150 / cAway.height;
            c.drawImage(cAway, 860 - cAway.width * k / 2, 85, cAway.width * k, 150);
            c.globalAlpha = 1;
        }
        const crest = (img, cx, cy, h) => {
            if (!img) return;
            const k = h / img.height;
            c.drawImage(img, cx - img.width * k / 2, cy - h / 2, img.width * k, h);
        };
        crest(cHome, 245, 312, 196);
        crest(cAway, 745, 312, 190);
        // the score and the clock
        c.fillStyle = '#ffffff'; c.font = `700 104px ${C_FONT}`; c.textAlign = 'center';
        c.fillText(String(s1), 418, 318);
        c.fillText(String(s2), 582, 318);
        c.fillStyle = '#e2ad55'; c.font = `700 52px ${C_FONT}`; c.fillText('x', 500, 322);
        c.fillStyle = '#ffffff'; c.font = `700 74px ${C_FONT}`; c.fillText(clock, 500, 446);
        cTexture.needsUpdate = true;
    }

    // ---- Bernabéu: the 360 ring round the roof's opening (2048 x 512) ----
    // As on the photos of a Clásico there: on each side, read from the pitch,
    // the clock, Real Madrid's crest, REAL MADRID C.F. and its score, the match
    // as on television in the middle, the score, F.C. BARCELONA and its crest,
    // the clock again. The top half is a long side (80 m of screen), the
    // bottom half an end (its left 1235 px, 44 m) and a corner (the rest).
    // The television picture is the match camera's own frame, taken twice a
    // second (frame(), called by the game right after it draws); before a
    // match a still of the pitch from the camera's side.
    const BW = 2048, BH = 512, B_END = 1235;
    let bCanvas = null, bCtx = null, bTexture = null, rmLogo = null, fcbLogo = null;
    let vCanvas = null, vCtx = null, vLast = 0;
    const VW = 512, VH = 288;
    function loadBernabeuLogos() {
        if (typeof Image === 'undefined' || rmLogo) return;
        const load = (src, set) => { const im = new Image(); im.onload = () => { set(im); last = ''; redraw(); }; im.src = src; };
        load('media/hud/realmadrid.png', (im) => { rmLogo = im; });
        load('media/hud/fcbarcelona.png', (im) => { fcbLogo = im; });
    }
    // the colours and letters as measured on the photos (img/7.png, 8.png):
    // the panels almost black navy with a bright blue glow from the top, the
    // clock's panel running from navy to a light blue at its inner edge with a
    // thin white slanting line; narrow upright bold capitals
    const B_DEEP = '#020430', B_NAVY = '#03034f', B_FONT = '"Barlow Condensed", "Arial Narrow", sans-serif';
    let bFont = false;
    if (typeof document !== 'undefined' && document.fonts && document.fonts.load) {
        Promise.all([document.fonts.load(`700 80px "Barlow Condensed"`), document.fonts.load(`600 80px "Barlow Condensed"`)])
            .then(() => { bFont = true; last = ''; redraw(); }).catch(() => {});
    }
    // a crest fitted into a box of w x h, centred on (cx, cy)
    function crestAt(c, img, cx, cy, w, h) {
        if (!img) return;
        const k = Math.min(w / img.width, h / img.height);
        c.drawImage(img, cx - img.width * k / 2, cy - img.height * k / 2, img.width * k, img.height * k);
    }
    // a team's panel: near-black navy, lit from the top by a blue glow, a
    // touch of violet at the edge by the television picture (inner: +1 right, -1 left)
    function teamField(c, x, y, w, h, inner) {
        c.fillStyle = B_NAVY; c.fillRect(x, y, w, h);
        c.save();
        c.beginPath(); c.rect(x, y, w, h); c.clip();
        let g = c.createRadialGradient(x + w * 0.5, y - h * 0.15, 0, x + w * 0.5, y - h * 0.15, w * 0.62);
        g.addColorStop(0, 'rgba(46,96,245,0.95)'); g.addColorStop(0.45, 'rgba(26,58,205,0.55)'); g.addColorStop(1, 'rgba(3,3,79,0)');
        c.fillStyle = g; c.fillRect(x, y, w, h);
        const ex = inner > 0 ? x + w : x;
        g = c.createRadialGradient(ex, y + h * 0.75, 0, ex, y + h * 0.75, h * 1.1);
        g.addColorStop(0, 'rgba(110,64,150,0.55)'); g.addColorStop(1, 'rgba(110,64,150,0)');
        c.fillStyle = g; c.fillRect(x, y, w, h);
        c.restore();
    }
    // the clock's panel: navy at its outer end to light blue at its inner edge,
    // a thin white line slanting across near that edge (inner: +1 right, -1 left)
    function clockField(c, x, y, w, h, inner) {
        const g = c.createLinearGradient(inner > 0 ? x : x + w, y + h, inner > 0 ? x + w : x, y);
        g.addColorStop(0, '#010358'); g.addColorStop(0.55, '#1a3fc8'); g.addColorStop(0.85, '#4e80e6'); g.addColorStop(1, '#9db9f8');
        c.fillStyle = g; c.fillRect(x, y, w, h);
        c.strokeStyle = 'rgba(255,255,255,0.85)'; c.lineWidth = 2.5;
        const lx = inner > 0 ? x + w * 0.80 : x + w * 0.20;
        c.beginPath(); c.moveTo(lx - inner * h * 0.18, y); c.lineTo(lx + inner * h * 0.18, y + h); c.stroke();
    }
    // the still before a match: the stands and the pitch seen from the camera's side
    function stillPicture() {
        const c = vCtx;
        const sky = c.createLinearGradient(0, 0, 0, VH * 0.42);
        sky.addColorStop(0, '#0d1424'); sky.addColorStop(1, '#1e2b4a');
        c.fillStyle = sky; c.fillRect(0, 0, VW, VH * 0.42);
        let r = 7;
        const rnd = () => ((r = (r * 9301 + 49297) % 233280) / 233280);
        for (let k = 0; k < 900; k++) {                    // the crowd
            c.fillStyle = rnd() < 0.5 ? 'rgba(230,230,240,0.55)' : 'rgba(120,130,170,0.5)';
            c.fillRect(rnd() * VW, VH * 0.06 + rnd() * VH * 0.34, 2, 2);
        }
        c.fillStyle = '#e8e8f0'; c.fillRect(0, VH * 0.40, VW, 4);
        const top = VH * 0.42;
        for (let k = 0; k < 12; k++) {                     // the stripes, wider towards the camera
            c.fillStyle = k % 2 ? '#3d8f3a' : '#35823a';
            const x0 = k / 12, x1 = (k + 1) / 12;
            c.beginPath();
            c.moveTo(VW * (0.12 + 0.76 * x0), top); c.lineTo(VW * (0.12 + 0.76 * x1), top);
            c.lineTo(VW * (-0.35 + 1.7 * x1), VH); c.lineTo(VW * (-0.35 + 1.7 * x0), VH); c.closePath(); c.fill();
        }
        c.strokeStyle = 'rgba(255,255,255,0.85)'; c.lineWidth = 2;
        c.beginPath(); c.moveTo(VW * 0.12, top + 6); c.lineTo(VW * 0.88, top + 6); c.stroke();
        c.beginPath(); c.moveTo(VW / 2, top + 6); c.lineTo(VW / 2, VH); c.stroke();
        c.beginPath(); c.ellipse(VW / 2, VH * 0.70, VW * 0.13, VH * 0.11, 0, 0, Math.PI * 2); c.stroke();
    }
    function ensureVideo() {
        if (vCanvas || typeof document === 'undefined') return;
        vCanvas = document.createElement('canvas');
        vCanvas.width = VW; vCanvas.height = VH;
        vCtx = vCanvas.getContext('2d');
        stillPicture();
    }
    // the picture in its frame
    function videoAt(c, x, y, w, h) {
        c.fillStyle = '#05091f'; c.fillRect(x - 5, y - 5, w + 10, h + 10);
        if (vCanvas) c.drawImage(vCanvas, x, y, w, h);
    }
    function drawBernabeu(clock, s1, s2) {
        const c = bCtx;
        ensureVideo();
        c.fillStyle = B_DEEP; c.fillRect(0, 0, BW, BH);
        c.textAlign = 'center'; c.textBaseline = 'middle';
        const text = (str, x, y, size, maxW = 1e4, weight = 700) => {
            c.font = `${weight} ${size}px ${B_FONT}`;
            const w = c.measureText(str).width;
            if (w > maxW) c.font = `${weight} ${Math.floor(size * maxW / w)}px ${B_FONT}`;
            c.fillStyle = '#ffffff'; c.fillText(str, x, y);
        };
        const GAP = 6;                                   // the dark seams between the panels
        // one side of the ring: [clock][crest name score][television][score name crest][clock]
        const side = (y0, h, L, video, names) => {
            const mid = y0 + h / 2;
            const half = (sgn, logo, name, score) => {
                const X = (x, w) => sgn > 0 ? x : L.total - x - w;      // a box, mirrored on the right
                const P = (x) => sgn > 0 ? x : L.total - x;               // a point, mirrored
                clockField(c, X(0, L.clock), y0, L.clock, h, sgn);
                text(clock, P(L.clock * 0.42), mid + 2, L.clockSize, L.clock - 70, 600);
                const tx = L.clock + GAP;
                teamField(c, X(tx, L.team), y0, L.team, h, sgn);
                crestAt(c, logo, P(tx + L.crestX), mid, L.crestW, h * 0.86);
                if (names) text(name, P(tx + L.nameX), mid + 2, 58, L.nameW);
                text(String(score), P(tx + L.team - L.scoreR), mid + 6, L.scoreSize, 130);
            };
            half(1, rmLogo, 'REAL MADRID C.F.', s1);
            half(-1, fcbLogo, 'F.C. BARCELONA', s2);
            const vx = L.clock + L.team + 2 * GAP;
            teamField(c, vx, y0, L.total - 2 * vx, h, 1);
            videoAt(c, (L.total - video.w) / 2, y0 + (h - video.h) / 2, video.w, video.h);
        };
        // a long side: 2048 px, the top half
        side(8, 240, { total: BW, clock: 205, clockSize: 84, team: 640, crestX: 118, crestW: 200, nameX: 380, nameW: 250, scoreR: 62, scoreSize: 180 },
             { w: 330, h: 186 }, true);
        // an end: 1235 px, the bottom half, no names
        side(264, 240, { total: B_END, clock: 170, clockSize: 66, team: 312, crestX: 100, crestW: 175, nameX: 0, nameW: 0, scoreR: 58, scoreSize: 160 },
             { w: 246, h: 150 }, false);
        // a corner: the clock on its light blue, as at the ends of the screen on the photos
        clockField(c, B_END + GAP, 264, BW - B_END - GAP, 240, 1);
        text(clock, (B_END + GAP + BW) / 2 - 20, 388, 96, BW - B_END - 160, 600);
        bTexture.needsUpdate = true;
    }
    // called by the game right after it draws the match: twice a second the
    // frame goes onto the screen as its television picture
    function frame(src, now) {
        if ((!CLUBS[activeStyle] && activeStyle !== 'maracana' && activeStyle !== 'river' && activeStyle !== 'allianz' && activeStyle !== 'bernabeu' && activeStyle !== 'parc' && activeStyle !== 'pichincha' && activeStyle !== 'metropolitano' && activeStyle !== 'sofi' && activeStyle !== 'azteca' && activeStyle !== 'levis' && activeStyle !== 'akron' && activeStyle !== 'bbva' && activeStyle !== 'att' && activeStyle !== 'lumen' && activeStyle !== 'hardrock' && activeStyle !== 'arrowhead' && activeStyle !== 'nrg' && activeStyle !== 'lincoln' && activeStyle !== 'bcplace' && activeStyle !== 'mbs' && activeStyle !== 'bmo' && activeStyle !== 'gillette') || !src || !src.width) return;
        if (now - vLast < 500) return;
        vLast = now;
        ensureVideo();
        const sw = src.width, sh = src.height, want = VW / VH;
        let cw = sw, ch = sw / want;
        if (ch > sh) { ch = sh; cw = sh * want; }
        try {
            vCtx.drawImage(src, (sw - cw) / 2, (sh - ch) / 2, cw, ch, 0, 0, VW, VH);
        } catch (_) { return; }
        if (CLUBS[activeStyle]) drawClub(current.clock, current.s1, current.s2); else if (activeStyle === 'maracana') drawMaracana(current.clock, current.s1, current.s2); else if (activeStyle === 'river') drawRiver(current.clock, current.s1, current.s2); else if (activeStyle === 'allianz') drawAllianz(current.clock, current.s1, current.s2); else if (activeStyle === 'parc') drawParc(current.clock, current.s1, current.s2); else if (activeStyle === 'pichincha') drawPichincha(current.clock, current.s1, current.s2); else if (activeStyle === 'metropolitano') drawMetro(current.clock, current.s1, current.s2); else if (activeStyle === 'sofi') drawSofi(current.clock, current.s1, current.s2); else if (activeStyle === 'azteca') drawAzteca(current.clock, current.s1, current.s2); else if (activeStyle === 'levis') drawLevis(current.clock, current.s1, current.s2); else if (activeStyle === 'akron') drawAkron(current.clock, current.s1, current.s2); else if (activeStyle === 'bbva') drawBbva(current.clock, current.s1, current.s2); else if (activeStyle === 'att') drawAtt(current.clock, current.s1, current.s2); else if (activeStyle === 'lumen') drawLumen(current.clock, current.s1, current.s2); else if (activeStyle === 'hardrock') drawHardRock(current.clock, current.s1, current.s2); else if (activeStyle === 'arrowhead') drawArrowhead(current.clock, current.s1, current.s2); else if (activeStyle === 'nrg') drawNrg(current.clock, current.s1, current.s2); else if (activeStyle === 'lincoln') drawLincoln(current.clock, current.s1, current.s2); else if (activeStyle === 'bcplace') drawBcPlace(current.clock, current.s1, current.s2); else if (activeStyle === 'mbs') drawMbs(current.clock, current.s1, current.s2); else if (activeStyle === 'bmo') drawToronto(current.clock, current.s1, current.s2); else if (activeStyle === 'gillette') drawGillette(current.clock, current.s1, current.s2); else drawBernabeu(current.clock, current.s1, current.s2);
    }

    // ---- Parc des Princes: the giant screens (1024 x 576 at the top of a 1024 x 1024
    // canvas) and the clock boards (rows 640-896): as on the photo of PSG - ASSE
    // there, the match as on television with the score in a box at its top
    // left (PSG over the visitors, the scores on red, the clock under them);
    // the board grey-violet with PURNELL either side of the clock
    let qCanvas = null, qCtx = null, qTexture = null;
    function drawParc(clock, s1, s2) {
        if (!qCtx) return;
        const c = qCtx;
        ensureVideo();
        c.fillStyle = '#000000'; c.fillRect(0, 0, 1024, 1024);
        if (vCanvas) c.drawImage(vCanvas, 0, 0, 1024, 576);
        const playing = typeof STATE !== 'undefined' && STATE.screen === 'playing';
        const away = playing ? campinTeams()[1].code : 'ASSE';
        c.textBaseline = 'middle';
        const row = (y, code, score) => {
            c.fillStyle = '#1b1d2c'; c.fillRect(40, y, 132, 52);
            c.fillStyle = '#d0102a'; c.fillRect(172, y, 46, 52);
            c.fillStyle = '#ffffff'; c.textAlign = 'left'; c.font = `700 40px ${KF}`;
            c.fillText(code, 52, y + 28, 112);
            c.textAlign = 'center'; c.fillText(String(score), 195, y + 28);
        };
        row(36, 'PSG', s1);
        row(92, away, s2);
        c.fillStyle = '#f2f2f2'; c.fillRect(40, 150, 120, 40);
        c.fillStyle = '#1b1d2c'; c.font = `700 32px ${KF}`; c.textAlign = 'center';
        c.fillText(clock, 100, 171);
        c.fillStyle = '#6c6577'; c.fillRect(0, 640, 1024, 256);
        c.fillStyle = '#ffffff'; c.font = `600 40px ${KF}`;
        c.fillText('PURNELL', 165, 770); c.fillText('PURNELL', 859, 770);
        c.font = `700 150px ${KF}`; c.fillText(clock, 512, 775);
        qTexture.needsUpdate = true;
    }

    // ---- Prince Moulay Abdellah Stadium. One canvas of 2048 x 1024 (the same boxes
    // as in tools/rabat_build.py): the screen in the top left 1200 x 625, the
    // ring's words in rows 640-768 and its score in rows 800-928, the ribbons
    // at x 1216-2032: the words (24-80), MOROCCO (120-176), the score (216-272)
    const RBW = 2048, RBH = 1024, RB_FONT = '"Montserrat", "Arial", sans-serif';
    let rbCanvas = null, rbCtx = null, rbTexture = null;
    let rbBase = null, rbBaseKey = '';             // all that stays the same, drawn once
    const rbWeights = [500, 600, 800];
    if (typeof document !== 'undefined' && document.fonts && document.fonts.load) {
        rbWeights.forEach((w) => document.fonts.load(`${w} 60px "Montserrat"`).then(() => { rbBaseKey = ''; last = ''; redraw(); }).catch(() => {}));
    }
    const RB = { red: '#c2262d', lit: '#dc3a3d', dark: '#8d1a22', cream: '#efcfae', pale: '#fbe9d6', ring: '#dd2a2c' };
    function rabatTeams() {
        if (typeof STATE !== 'undefined' && STATE.wkMatch && typeof WK_TEAMS !== 'undefined') return wkTeams().map(t => ({ name: t.code, code: t.code, flag: t.flag }));
        return [{ name: 'MAROC', code: 'MAR', flag: 'ma' }, { name: 'SENEGAL', code: 'SEN', flag: 'sn' }];      // the final of 18 January 2026
    }
    function rbText(c, str, x, y, size, weight, color, align = 'center', spacing = 0, maxW) {
        c.font = `${weight} ${size}px ${RB_FONT}`;
        if ('letterSpacing' in c) c.letterSpacing = `${spacing}px`;
        c.fillStyle = color; c.textAlign = align; c.textBaseline = 'alphabetic';
        // set on its capitals' middle, so a line sits where the photo has it
        const cap = size * 0.70;
        c.fillText(str, x, y + cap / 2, maxW);
        const w = c.measureText(str).width;
        if ('letterSpacing' in c) c.letterSpacing = '0px';
        return maxW ? Math.min(w, maxW) : w;
    }
    const rbPoly = (c, pts) => { c.beginPath(); pts.forEach(([x, y], i) => i ? c.lineTo(x, y) : c.moveTo(x, y)); c.closePath(); };
    function rbFlag(c, t, x, y, w, h) {
        const im = flagImage(t.flag);
        if (!im) { rbText(c, t.code, x + w / 2, y + h / 2, h * 0.5, 800, '#ffffff', 'center', 0, w * 0.9); return; }
        const k = Math.max(w / (im.width || 3), h / (im.height || 2)), iw = (im.width || 3) * k, ih = (im.height || 2) * k;
        c.save();
        c.beginPath(); c.rect(x, y, w, h); c.clip();
        c.drawImage(im, x + w / 2 - iw / 2, y + h / 2 - ih / 2, iw, ih);
        // an LED is brighter than print
        c.globalCompositeOperation = 'lighter'; c.fillStyle = 'rgb(38,12,10)'; c.fillRect(x, y, w, h);
        c.restore();
    }
    // a flag in a long hexagon with a white edge, as on the ring (the photo of Morocco - Comoros)
    function rbHex(c, t, cx, cy, w, h) {
        const p = (k) => [[cx - w / 2 - k, cy], [cx - w * 0.30 - k * 0.5, cy - h / 2 - k], [cx + w * 0.30 + k * 0.5, cy - h / 2 - k], [cx + w / 2 + k, cy], [cx + w * 0.30 + k * 0.5, cy + h / 2 + k], [cx - w * 0.30 - k * 0.5, cy + h / 2 + k]];
        c.fillStyle = '#ffffff'; rbPoly(c, p(5)); c.fill();
        c.save(); rbPoly(c, p(0)); c.clip();
        rbFlag(c, t, cx - w / 2, cy - h / 2, w, h);
        c.restore();
    }
    // the panels of a football in the top left corner (turned half round for the other)
    function rbCorner(c) {
        const g = c.createLinearGradient(0, 0, 190, 170);
        g.addColorStop(0, RB.pale); g.addColorStop(0.55, RB.cream); g.addColorStop(1, '#d9ac86');
        c.lineJoin = 'round'; c.lineWidth = 8; c.strokeStyle = g; c.fillStyle = g;
        rbPoly(c, [[-8, -8], [180, -8], [98, 62], [70, 69], [56, 62], [-8, 24]]); c.fill(); c.stroke();
        rbPoly(c, [[-8, 48], [0, 42], [52, 80], [55, 98], [34, 154], [22, 164], [-8, 164]]); c.fill(); c.stroke();
        // the seams
        c.strokeStyle = RB.dark; c.lineWidth = 4;
        c.beginPath(); c.moveTo(16, -4); c.lineTo(60, 25); c.quadraticCurveTo(70, 31, 80, 25); c.lineTo(122, -4); c.stroke();
        c.beginPath(); c.moveTo(-4, 34); c.lineTo(50, 70); c.quadraticCurveTo(70, 82, 100, 70); c.lineTo(186, 0); c.stroke();
        c.beginPath(); c.moveTo(50, 70); c.quadraticCurveTo(62, 84, 60, 100); c.lineTo(38, 158); c.quadraticCurveTo(30, 170, 18, 171); c.lineTo(-4, 171); c.stroke();
    }
    // a band's ground: its red with the cup's facets in it, long slanting planes a little lighter and darker
    function rbFacets(c, x, y, w, h, base, dark, lit, seed) {
        c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip();
        const g = c.createLinearGradient(0, y, 0, y + h);
        g.addColorStop(0, lit); g.addColorStop(0.45, base); g.addColorStop(1, base);
        c.fillStyle = g; c.fillRect(x, y, w, h);
        let r = seed;
        const rnd = () => ((r = (r * 9301 + 49297) % 233280) / 233280);
        for (let px = x - h; px < x + w + h;) {
            const d = h * (0.7 + rnd() * 2.2), sl = (rnd() < 0.5 ? -1 : 1) * h * (0.3 + rnd() * 0.5);
            c.globalAlpha = 0.10 + rnd() * 0.20; c.fillStyle = rnd() < 0.55 ? dark : lit;
            rbPoly(c, [[px, y], [px + d, y], [px + d * 0.55 + sl, y + h], [px + sl * 0.4, y + h]]); c.fill();
            px += d * (0.9 + rnd() * 1.1);
        }
        c.globalAlpha = 1;
        c.restore();
    }
    // the white plate with the sponsor's name and CAF; returns its width
    function rbPlate(c, x, cy, h) {
        const w = h * 2.55;
        c.fillStyle = '#ffffff'; c.fillRect(x, cy - h / 2, w, h);
        rbText(c, 'Total', x + h * 0.14, cy - h * 0.15, h * 0.27, 800, '#e2231a', 'left', 0, h * 0.85);
        rbText(c, 'Energies', x + h * 0.14, cy + h * 0.16, h * 0.23, 800, '#1d62a8', 'left', 0, h * 0.95);
        rbText(c, 'CAF', x + h * 1.82, cy, h * 0.62, 800, '#d3122b', 'center', h * 0.06, h * 1.35);
        return w;
    }
    // fine dark lines between an LED's pixels, and the joints of its cabinets
    let rbGrid = null;
    function rbPixels(c, x, y, w, h, cell) {
        if (!rbGrid) {
            const pc = document.createElement('canvas'); pc.width = pc.height = 3;
            const px = pc.getContext('2d');
            px.fillStyle = 'rgba(0,0,0,0.06)'; px.fillRect(2, 0, 1, 3); px.fillRect(0, 2, 3, 1);
            rbGrid = pc;
        }
        c.save();
        c.fillStyle = c.createPattern(rbGrid, 'repeat'); c.fillRect(x, y, w, h);
        c.fillStyle = 'rgba(0,0,0,0.05)';
        for (let i = cell; i < w - 1; i += cell) c.fillRect(Math.round(x + i), y, 1, h);
        for (let i = cell; i < h - 1; i += cell) c.fillRect(x, Math.round(y + i), w, 1);
        c.restore();
    }
    function rbDrawBase() {
        const [a, b] = rabatTeams();
        const key = [a, b].map(t => t.name + !!flagImage(t.flag)).join() + rbWeights.map(w => !!(document.fonts && document.fonts.check && document.fonts.check(`${w} 60px "Montserrat"`))).join();
        if (rbBase && key === rbBaseKey) return;
        rbBaseKey = key;
        if (!rbBase) { rbBase = document.createElement('canvas'); rbBase.width = RBW; rbBase.height = RBH; }
        const c = rbBase.getContext('2d');
        c.setTransform(1, 0, 0, 1, 0, 0);
        c.fillStyle = '#000000'; c.fillRect(0, 0, RBW, RBH);
        // ---- the screen (measured on the photo of Maroc - Gabon)
        let g = c.createRadialGradient(760, 180, 60, 640, 300, 820);
        g.addColorStop(0, RB.lit); g.addColorStop(0.55, '#cd2e34'); g.addColorStop(1, RB.red);
        c.fillStyle = g; c.fillRect(0, 0, 1208, 633);
        c.save(); c.beginPath(); c.rect(0, 0, 1200, 625); c.clip();
        rbCorner(c);
        c.translate(1200, 625); c.rotate(Math.PI); rbCorner(c);
        c.restore();
        rbText(c, 'FINALE DE LA TOTALENERGIES CAF CAN MAROC 2025', 600, 129, 33, 800, '#ffffff', 'center', 0.5, 960);
        rbText(c, 'STADE PRINCE MOULAY ABDELLAH - RABAT / 18 JANVIER 2026', 600, 165, 23, 500, '#f6e4e0', 'center', 0.5, 780);
        const side = (t, x) => {
            c.fillStyle = RB.pale; c.fillRect(x - 134, 242, 268, 168);
            rbFlag(c, t, x - 129, 247, 258, 158);
            rbText(c, t.name, x, 431, 32, 800, '#ffffff', 'center', 0.5, 280);
        };
        side(a, 220); side(b, 980);
        // ---- the ring's words: 108 m over 2048 px, and seen from below: narrow letters
        const KX = 0.74, ringY = 704;
        rbFacets(c, 0, 632, RBW, 144, RB.ring, '#a5121d', '#ee463c', 11);
        const words = 'AFRICA CUP OF NATIONS', city = 'MOROCCO 25';
        c.save(); c.scale(KX, 1);
        const total = RBW / KX, PH = 90;
        c.font = `800 92px ${RB_FONT}`; const w1 = c.measureText(words).width;
        c.font = `500 92px ${RB_FONT}`; const w2 = c.measureText(city).width;
        const k = Math.min(1, (total * 0.93 - PH * 2.55 - 70) / (w1 + w2)), fs = 92 * k;
        let x = (total - (PH * 2.55 + 46 + (w1 + w2) * k + 18)) / 2;
        // gold slashes before the plate and after the year
        for (const gx of [x - 78, x - 46, total - x + 22, total - x + 54]) {
            c.fillStyle = 'rgba(246,146,74,0.6)'; rbPoly(c, [[gx, 632], [gx + 16, 632], [gx + 2, 776], [gx - 14, 776]]); c.fill();
        }
        x += rbPlate(c, x, ringY, PH) + 46;
        x += rbText(c, words, x, ringY, fs, 800, '#ffffff', 'left') + 18;
        rbText(c, city, x, ringY, fs, 500, '#ffe9df', 'left');
        c.restore();
        // ---- the ring's score: the ground, the codes and the hexagons (the figures and the clock are live)
        rbFacets(c, 0, 792, RBW, 144, RB.ring, '#a5121d', '#ee463c', 29);
        c.save(); c.scale(KX, 1);
        const mx = total / 2;
        rbText(c, a.code, mx - 500, 864, 80, 800, '#ffffff', 'right'); rbHex(c, a, mx - 388, 864, 158, 84);
        rbText(c, b.code, mx + 500, 864, 80, 800, '#ffffff', 'left'); rbHex(c, b, mx + 388, 864, 158, 84);
        c.restore();
        // ---- the ribbons, 816 px over 17.6 m (the score's 26.4 m)
        rbFacets(c, 1208, 16, 832, 72, '#6d1420', '#3f0a12', '#85202b', 7);
        c.save(); c.beginPath(); c.rect(1216, 16, 816, 72); c.clip();
        c.font = `800 34px ${RB_FONT}`; let rw = c.measureText(words).width;
        c.font = `500 34px ${RB_FONT}`; rw += c.measureText(city).width;
        const rk = Math.min(1, (816 - 56 - 87 - 24) / rw);          // the plate, the gaps and a margin either side
        let rx = 1216 + (816 - (87 + 24 + rw * rk)) / 2;
        rx += rbPlate(c, rx, 52, 34) + 15;
        rx += rbText(c, words, rx, 52, 34 * rk, 800, '#ffffff', 'left') + 8;
        rbText(c, city, rx, 52, 34 * rk, 500, '#d9a5a4', 'left');
        c.restore();
        rbFacets(c, 1208, 112, 832, 72, '#cf2529', '#a3161d', '#e2393a', 3);
        rbText(c, 'MOROCCO', 1624, 148, 40, 800, '#ffffff', 'center', 2);
        for (const ex of [1228, 2020]) {                  // a small hexagon where two pictures meet
            c.fillStyle = 'rgba(120,16,24,0.55)'; rbPoly(c, [[ex - 26, 148], [ex - 14, 130], [ex + 14, 130], [ex + 26, 148], [ex + 14, 166], [ex - 14, 166]]); c.fill();
        }
        rbFacets(c, 1208, 208, 832, 72, '#741420', '#4a0c15', '#8c1e2a', 19);
        c.save(); c.translate(1624, 244); c.scale(0.70, 1);     // 26.4 m in the same 816 px
        rbFlag(c, a, -540, -19, 58, 38); rbFlag(c, b, 482, -19, 58, 38);
        rbText(c, a.name, -466, 0, 38, 800, '#ffffff', 'left', 1, 300); rbText(c, b.name, 466, 0, 38, 800, '#ffffff', 'right', 1, 300);
        c.restore();
    }
    function drawRabat(clock, s1, s2) {
        if (!rbCtx || activeStyle !== 'rabat') return;
        const c = rbCtx;
        rbDrawBase();
        c.drawImage(rbBase, 0, 0);
        // the screen: the score in cream, the clock lighter under it
        rbText(c, String(s1), 474, 329, 160, 600, RB.cream, 'center', 0, 190);
        rbText(c, String(s2), 748, 329, 160, 600, RB.cream, 'center', 0, 190);
        rbText(c, clock, 606, 534, 88, 500, RB.cream);
        rbPixels(c, 0, 0, 1200, 625, 53);
        // the ring: code, flag, score, the clock, score, flag, code
        const KX = 0.74, mx = RBW / KX / 2;
        c.save(); c.scale(KX, 1);
        rbText(c, String(s1), mx - 232, 864, 96, 800, '#ffffff', 'center', 0, 120);
        rbText(c, String(s2), mx + 232, 864, 96, 800, '#ffffff', 'center', 0, 120);
        rbText(c, clock, mx, 864, 70, 600, RB.pale);
        c.restore();
        c.save(); c.translate(1624, 244); c.scale(0.70, 1);
        rbText(c, String(s1), -64, 0, 42, 800, RB.pale); rbText(c, '-', 0, 0, 42, 800, RB.pale); rbText(c, String(s2), 64, 0, 42, 800, RB.pale);
        c.restore();
        rbTexture.needsUpdate = true;
    }

    // ---- Estadio Monumental Banco Pichincha (25 x 9 m; 1024 x 576 of a 1024 x 1024 canvas)
    let gCanvas = null, gCtx = null, gTexture = null, bscLogo = null;
    function loadPichincha() {
        if (bscLogo || typeof Image === 'undefined') return;
        const im = new Image(); im.onload = () => { bscLogo = im; last = ''; redraw(); }; im.src = 'media/hud/barcelonasc.png';
    }
    function drawPichincha(clock, s1, s2) {
        if (!gCtx || activeStyle !== 'pichincha') return;
        const c = gCtx;
        ensureVideo();
        c.fillStyle = '#0a0a0c'; c.fillRect(0, 0, 1024, 1024);
        const text = (str, x, y, size, color, sx = 1, maxW) => {
            c.save(); c.translate(x, y); c.scale(sx, 1);
            c.font = `700 ${size}px "Montserrat", "Arial", sans-serif`; c.fillStyle = color; c.textAlign = 'center'; c.textBaseline = 'middle';
            c.fillText(str, 0, 0, maxW); c.restore();
        };
        // the board is 25 x 9 m on 1024 x 576 px: everything is drawn narrow (0.64)
        const SX = 0.64;
        if (vCanvas) c.drawImage(vCanvas, 212, 128, 600, 400);
        c.fillStyle = '#f2c512'; c.fillRect(0, 128, 200, 400); c.fillRect(824, 128, 200, 400);
        for (const x of [100, 924]) {
            c.save(); c.translate(x, 226); c.scale(SX, 1); c.fillStyle = '#1b2c63'; roundRect(c, -70, -70, 140, 140, 18); c.fill();
            c.fillStyle = '#f2c512'; c.fillRect(0, -40, 46, 16); c.fillRect(30, -40, 16, 48); c.restore();
            text('BANCO', x, 340, 46, '#1b2c63', SX); text('PICHINCHA', x, 388, 46, '#1b2c63', SX, 290);
            c.fillStyle = '#14141a'; c.fillRect(x - 100, 432, 200, 96); text('marathon', x, 482, 50, '#f2c512', SX, 290);
        }
        c.fillStyle = '#16181f'; c.fillRect(0, 0, 1024, 116); c.fillStyle = '#f2c512'; c.fillRect(0, 116, 1024, 6);
        if (bscLogo) { const h = 98, w = h * bscLogo.width / bscLogo.height * SX; c.drawImage(bscLogo, 250 - w / 2, 9, w, h); }
        text(String(s1), 345, 62, 96, '#ffffff', SX); text('-', 420, 58, 80, '#ffffff', SX); text(String(s2), 495, 62, 96, '#ffffff', SX);
        c.save(); c.translate(590, 58); c.scale(SX, 1); cpuShield(0, 0, 0.42, c); c.restore();
        text(clock, 760, 62, 84, '#f2c512', SX);
        text('ESTADIO MONUMENTAL BANCO PICHINCHA', 512, 553, 28, '#ffffff', SX);
        gTexture.needsUpdate = true;
    }

    // ---- Estadio Nacional, Lima (10 x 5.6 m; 1024 x 576 of a 1024 x 1024 canvas)
    let nCanvas = null, nCtx = null, nTexture = null;
    function nacionalTeams() {
        if (typeof STATE !== 'undefined' && STATE.wkMatch && typeof WK_TEAMS !== 'undefined') return wkTeams().map(t => ({ name: t.code, code: t.code, flag: t.flag }));
        return [{ name: 'PERÚ', code: 'PER', flag: 'pe' }, { name: 'BRASIL', code: 'BRA', flag: 'br' }];
    }
    function drawNacional(clock, s1, s2) {
        if (!nCtx || activeStyle !== 'nacional') return;
        const c = nCtx, [a, b] = nacionalTeams();
        c.fillStyle = '#000000'; c.fillRect(0, 0, 1024, 1024);
        c.fillStyle = '#14161c'; c.fillRect(0, 0, 1024, 576);
        for (let k = 0; k < 3; k++) { c.fillStyle = k === 1 ? '#f4f4f2' : '#c8102e'; c.fillRect(k * 1024 / 3, 0, 1024 / 3 + 1, 22); }
        rbText(c, 'ESTADIO NACIONAL DEL PERÚ', 512, 72, 44, 800, '#ffffff', 'center', 2, 900);
        const side = (t, x) => {
            c.fillStyle = '#ffffff'; c.fillRect(x - 136, 136, 272, 184); rbFlag(c, t, x - 130, 142, 260, 172);
            rbText(c, t.name, x, 366, 52, 800, '#ffffff', 'center', 1, 300);
        };
        side(a, 196); side(b, 828);
        rbText(c, String(s1), 420, 236, 170, 800, '#ffffff', 'center', 0, 150); rbText(c, '-', 512, 230, 110, 800, '#c9ccd4'); rbText(c, String(s2), 604, 236, 170, 800, '#ffffff', 'center', 0, 150);
        c.fillStyle = '#c8102e'; c.fillRect(0, 424, 1024, 152);
        rbText(c, clock, 512, 500, 112, 800, '#ffffff');
        rbPixels(c, 0, 0, 1024, 576, 96);
        nTexture.needsUpdate = true;
    }

    // ---- Estadio Metropolitano Roberto Meléndez (18 x 6.5 m; 1024 x 370 of a 1024 x 1024 canvas)
    let mbCanvas = null, mbCtx = null, mbTexture = null, juniorLogo = null;
    function loadJunior() {
        if (juniorLogo || typeof Image === 'undefined') return;
        const im = new Image(); im.onload = () => { juniorLogo = im; last = ''; redraw(); }; im.src = 'media/hud/junior.png';
    }
    function metroTeams() {
        if (typeof STATE !== 'undefined' && STATE.screen === 'playing' && typeof KIT !== 'undefined') {
            const codes = typeof hudCodes === 'function' ? hudCodes() : { red: 'RED', blue: 'BLU' };
            return [{ code: codes.red, color: hex(KIT[1].shirt) }, { code: codes.blue, color: hex(KIT[2].shirt) }];
        }
        return [{ code: 'JUN', color: '#d4202a' }, { code: 'CPU', color: '#1d4fd8' }];
    }
    function drawMetro(clock, s1, s2) {
        if (!mbCtx || activeStyle !== 'metropolitano') return;
        const c = mbCtx, [a, b] = metroTeams(), BL = '#1f44d6', BL2 = '#1533a8';
        ensureVideo();
        c.fillStyle = '#000000'; c.fillRect(0, 0, 1024, 1024);
        c.fillStyle = '#05091f'; c.fillRect(0, 0, 1024, 370);
        // the blue panels either side, a lighter edge along their tops (the photo)
        for (const x of [0, 800]) {
            const g = c.createLinearGradient(0, 0, 0, 370); g.addColorStop(0, BL); g.addColorStop(1, BL2);
            c.fillStyle = g; c.fillRect(x, 0, 224, 370);
            c.fillStyle = 'rgba(255,255,255,0.18)'; c.fillRect(x, 0, 224, 6);
        }
        // the match as on television
        if (vCanvas) c.drawImage(vCanvas, 232, 0, 560, 370);
        // left: both teams, a colour mark, the code and the score (narrow letters: the board is wide)
        const SX = 0.78;
        const row = (t, sc, y) => {
            c.fillStyle = t.color; c.fillRect(14, y - 38, 12, 76);
            rbText(c, t.code, 38, y, 54, 800, '#ffffff', 'left', 0, 100);
            c.fillStyle = 'rgba(0,0,0,0.28)'; c.fillRect(148, y - 46, 64, 92);
            rbText(c, String(sc), 180, y, 74, 800, '#ffffff', 'center', 0, 56);
        };
        row(a, s1, 100); row(b, s2, 222);
        c.fillStyle = 'rgba(255,255,255,0.22)'; c.fillRect(14, 161, 198, 3);
        rbText(c, 'SUDAMERICANA', 112, 320, 26, 700, '#d6e0ff', 'center', 2, 196);
        // right: the clock, Junior's crest under it
        rbText(c, clock, 912, 66, 66, 800, '#ffffff', 'center', 0, 200);
        if (juniorLogo) { const h = 220, w = h * juniorLogo.width / juniorLogo.height * SX; c.drawImage(juniorLogo, 912 - w / 2, 120, w, h); }
        rbPixels(c, 0, 0, 1024, 370, 64);
        mbTexture.needsUpdate = true;
    }

    // ---- SoFi Stadium's Infinity Screen (4096 x 512), as on the photos of the World Cup there
    // (the user's and the free ones on Wikimedia Commons of Spain - Belgium, Belgium - Iran and
    // Switzerland - Bosnia). Rows 0-256 are the outer face and rows 256-512 the inner one, each
    // half the ring from one end (x 0) round a long side (its middle at x 2048) to the other end
    // (x 4096), shown twice round it. During a match the faces run the match as on television
    // (in its top left corner the world feed's score: the clock, each team's flag and code, the
    // score) and between the pictures the score: each team's half in its colour, its flag with a
    // gold curl on its left over its figure, the figures white and as wide as they are tall,
    // the zero a rounded block with a slanting slot, a gold colon of two squares on the seam.
    // Elsewhere the World Cup's blue: bundles of rose-gold ribbons waving across it, rose-gold
    // stars with lit facets, rows of small stars, LOS ANGELES in rose gold, FIFA WORLD CUP 2026
    // in white round the ends. Before the kick-off the pictures are each team's card: its
    // colour, its flag and its name.
    // The outer face is 9.1 m at the middle of a side and 7 m at the ends, the inner one 7 m
    // along the sides and 12.2 m at the ends: 256 rows are a face's tallest and where it is
    // lower it shows their middle (the model); sfVisO and sfVisI give the rows either side of
    // that middle a face shows at a column.
    const SF_W = 4096;
    const SF_EN = { MEX: 'MEXICO', RSA: 'SOUTH AFRICA', KOR: 'KOREA REPUBLIC', CZE: 'CZECHIA', CAN: 'CANADA', BIH: 'BOSNIA AND HERZEGOVINA', QAT: 'QATAR', SUI: 'SWITZERLAND',
        BRA: 'BRAZIL', MAR: 'MOROCCO', HAI: 'HAITI', SCO: 'SCOTLAND', USA: 'USA', PAR: 'PARAGUAY', AUS: 'AUSTRALIA', TUR: 'TÜRKIYE', GER: 'GERMANY', CUW: 'CURAÇAO',
        CIV: "CÔTE D'IVOIRE", ECU: 'ECUADOR', NED: 'NETHERLANDS', JPN: 'JAPAN', SWE: 'SWEDEN', TUN: 'TUNISIA', BEL: 'BELGIUM', EGY: 'EGYPT', IRN: 'IR IRAN', NZL: 'NEW ZEALAND',
        ESP: 'SPAIN', CPV: 'CABO VERDE', KSA: 'SAUDI ARABIA', URU: 'URUGUAY', FRA: 'FRANCE', SEN: 'SENEGAL', IRQ: 'IRAQ', NOR: 'NORWAY', ARG: 'ARGENTINA', ALG: 'ALGERIA',
        AUT: 'AUSTRIA', JOR: 'JORDAN', POR: 'PORTUGAL', COD: 'CONGO DR', UZB: 'UZBEKISTAN', COL: 'COLOMBIA', ENG: 'ENGLAND', CRO: 'CROATIA', GHA: 'GHANA', PAN: 'PANAMA' };
    // the colours on the photos
    const SF_ROSE = '#f4c8b2', SF_ROSE_LIT = '#ffe6d9', SF_ROSE_DARK = '#d7977b', SF_COLON = '#f7b085';
    // the end of the ring a column is in (0 along a side, 1 at an end): the model's, sampled
    // every 136.5 columns from an end
    const SF_E = [1, .99, .94, .85, .71, .55, .39, .23, .10, .01, 0];
    function sfEnd(x) {
        x = ((x % SF_W) + SF_W) % SF_W;
        const d = Math.min(x, SF_W - x) / (SF_W / 30), k = Math.floor(d);
        return k >= 10 ? 0 : SF_E[k] + (SF_E[k + 1] - SF_E[k]) * (d - k);
    }
    const sfVisO = (x) => 128 * (9.1 - 2.1 * sfEnd(x)) / 9.1;
    const sfVisI = (x) => 128 * (7 + 5.2 * sfEnd(x)) / 12.2;
    // the canvas runs 22.9 px a metre along the outer face and 28.1 up it, 25.6 and 21.0 on the
    // inner one: k squeezes (or widens) everything, so it comes out true on the ring
    const SF_OUT = { y: 128, k: 0.81, vis: sfVisO }, SF_IN = { y: 384, k: 1.22, vis: sfVisI };
    // the pictures (16:9) and the scores (2:1), each as tall as the face where it starts, going
    // away from the middle of the side (dir 1 rightwards, -1 leftwards): on the outer face
    // picture, score, picture, score, picture round the middle of the side; on the inner one
    // LOS ANGELES in the middle (the face lowest there) and picture, score, picture either side,
    // growing with the face towards the ends (the photo of Spain - Belgium)
    function sfRun(f, kinds, x0, dir, fixed) {
        let x = x0;
        const run = kinds.map((kind) => {
            const hc = fixed || 2 * f.vis(x), w = Math.round((kind === 'tv' ? 16 / 9 : 2) * hc * f.k);
            const a = dir > 0 ? x : x - w;
            let lo = 999, hi = 0;
            for (let u = a; u <= a + w; u += 8) { lo = Math.min(lo, f.vis(u)); hi = Math.max(hi, f.vis(u)); }
            x += dir * w;
            return { kind, f, x: a, w, hc: 2 * lo, top: f.y - hi, hb: 2 * hi };
        });
        return dir > 0 ? run : run.reverse();
    }
    const SF_SLOTS = (() => {
        const tv = Math.round(16 / 9 * 256 * SF_OUT.k), sc = Math.round(2 * 256 * SF_OUT.k), mid = 400;
        const out = sfRun(SF_OUT, ['tv', 'score', 'tv', 'score', 'tv'], 2048 - (3 * tv + 2 * sc) / 2, 1, 256);
        return out.concat(sfRun(SF_IN, ['tv', 'score', 'tv'], 2048 - mid, -1), sfRun(SF_IN, ['tv', 'score', 'tv'], 2048 + mid, 1));
    })();
    let sfCanvas = null, sfCtx = null, sfTexture = null, sfBase = null, sfBaseKey = '';

    // the World Cup's letters (FWC26), drawn after the photos of the screen there: wide, very heavy
    // and square-round, the stems 29 of a capital's 100, the bars 25, the round letters rounded
    // blocks with narrow counters, the zero a rounded block with a white bar slanting across its
    // counter. Each glyph: its width and its steps, '+' filling and '-' cutting a rounded box
    // [x, y, w, h, r] or a polygon [x0, y0, x1, y1, ...]
    const SF_G = (() => {
        const R = (x, y, w, h, r = 3) => ['r', x, y, w, h, r], P = (...p) => ['p', p];
        const stem = R(0, 0, 29, 100);
        const g = {
            ' ': [30],
            A: [98, '+', P(30, 0, 68, 0, 98, 100, 65, 100, 60, 82, 38, 82, 33, 100, 0, 100), '-', P(46, 28, 52, 28, 58, 58, 40, 58)],
            B: [92, '+', R(0, 0, 92, 100, 30), '+', R(0, 0, 40, 100), '-', R(29, 24, 32, 14, 5), '-', R(29, 62, 32, 14, 5)],
            C: [88, '+', R(0, 0, 88, 100, 34), '-', R(29, 25, 80, 50, 10)],
            D: [92, '+', R(0, 0, 92, 100, 34), '+', R(0, 0, 40, 100), '-', R(29, 25, 34, 50, 10)],
            E: [72, '+', stem, '+', R(0, 0, 72, 25), '+', R(0, 37.5, 66, 25), '+', R(0, 75, 72, 25)],
            F: [70, '+', stem, '+', R(0, 0, 70, 25), '+', R(0, 40, 62, 25)],
            G: [94, '+', R(0, 0, 94, 100, 34), '-', R(29, 25, 36, 50, 10), '-', R(60, 25, 40, 22, 0), '+', R(48, 45, 46, 24, 0)],
            H: [94, '+', stem, '+', R(65, 0, 29, 100), '+', R(0, 37.5, 94, 25, 0)],
            I: [29, '+', stem],
            J: [80, '+', R(51, 0, 29, 70), '+', R(0, 30, 80, 70, 30), '-', R(-5, 30, 56, 45, 0)],
            K: [94, '+', stem, '+', P(29, 42, 60, 0, 94, 0, 50, 60, 29, 72), '+', P(44, 48, 66, 36, 94, 100, 60, 100)],
            L: [70, '+', stem, '+', R(0, 75, 70, 25)],
            M: [120, '+', stem, '+', R(91, 0, 29, 100), '+', P(0, 0, 34, 0, 60, 54, 86, 0, 120, 0, 120, 10, 74, 82, 46, 82, 0, 10)],
            N: [96, '+', stem, '+', R(67, 0, 29, 100), '+', P(0, 0, 36, 0, 96, 100, 60, 100)],
            O: [92, '+', R(0, 0, 92, 100, 34), '-', R(29, 25, 34, 50, 10)],
            P: [86, '+', stem, '+', R(0, 0, 86, 66, 26), '+', R(0, 0, 40, 66), '-', R(29, 24, 28, 18, 6)],
            Q: [94, '+', R(0, 0, 92, 100, 34), '-', R(29, 25, 34, 50, 10), '+', P(50, 70, 78, 60, 94, 100, 64, 100)],
            R: [90, '+', stem, '+', R(0, 0, 90, 62, 26), '+', R(0, 0, 40, 62), '-', R(29, 24, 32, 14, 6), '+', P(42, 56, 74, 56, 92, 100, 60, 100)],
            S: [88, '+', R(0, 0, 88, 61.5, 31), '-', R(29, 23, 70, 15.5, 7), '+', R(0, 38.5, 88, 61.5, 31), '-', R(-10, 61.5, 69, 15.5, 7)],
            T: [80, '+', R(0, 0, 80, 25), '+', R(25.5, 0, 29, 100)],
            U: [92, '+', R(0, 0, 92, 100, 34), '+', R(0, 0, 92, 50, 0), '-', R(29, -5, 34, 80, 10)],
            V: [98, '+', P(0, 0, 32, 0, 49, 66, 66, 0, 98, 0, 67, 100, 31, 100)],
            W: [126, '+', P(0, 0, 29, 0, 38, 60, 49, 0, 77, 0, 88, 60, 97, 0, 126, 0, 106, 100, 76, 100, 63, 44, 50, 100, 20, 100)],
            X: [98, '+', P(0, 0, 34, 0, 98, 100, 64, 100), '+', P(64, 0, 98, 0, 34, 100, 0, 100)],
            Y: [96, '+', P(0, 0, 33, 0, 48, 36, 63, 0, 96, 0, 63, 58, 63, 100, 33, 100, 33, 58)],
            Z: [84, '+', R(0, 0, 84, 25), '+', R(0, 75, 84, 25), '+', P(48, 25, 84, 25, 36, 75, 0, 75)],
            0: [104, '+', R(0, 0, 104, 100, 38), '-', R(26, 20, 52, 60, 14), '+', P(20, 86, 47, 86, 84, 14, 57, 14)],
            1: [60, '+', R(31, 0, 29, 100), '+', P(31, 0, 31, 30, 0, 38, 0, 13)],
            2: [90, '+', R(0, 0, 90, 60, 30), '-', R(-10, 25, 71, 50, 0), '+', P(61, 38, 90, 46, 90, 52, 40, 76, 0, 76, 0, 70), '+', R(0, 75, 90, 25)],
            3: [88, '+', R(0, 0, 88, 100, 32), '-', R(-10, 25, 69, 12.5, 0), '-', R(-10, 62.5, 69, 12.5, 0), '-', R(-10, 37.5, 28, 25, 0)],
            4: [94, '+', P(22, 0, 54, 0, 30, 52, 0, 52), '+', R(0, 52, 94, 25), '+', R(55, 18, 29, 82)],
            5: [88, '+', R(0, 0, 88, 25), '+', R(0, 0, 29, 55), '+', R(0, 37.5, 88, 62.5, 30), '+', R(0, 37.5, 40, 25, 0), '-', R(-10, 62.5, 69, 12.5, 0)],
            6: [92, '+', R(0, 0, 92, 100, 34), '-', R(29, 25, 80, 12.5, 0), '-', R(29, 62.5, 34, 12.5, 5)],
            7: [86, '+', R(0, 0, 86, 25), '+', P(52, 25, 86, 25, 46, 100, 12, 100)],
            8: [92, '+', R(0, 0, 92, 100, 32), '-', R(29, 24, 34, 13, 6), '-', R(29, 63, 34, 13, 6)],
            9: [92, '+', R(0, 0, 92, 100, 34), '-', R(29, 24.5, 34, 13, 5), '-', R(-10, 62.5, 73, 12.5, 0)],
            ':': [26, '+', R(0, 24, 26, 24, 4), '+', R(0, 62, 26, 24, 4)],
            '.': [26, '+', R(0, 74, 26, 26, 4)],
            '-': [50, '+', R(0, 40, 50, 22)],
            "'": [20, '+', P(4, 0, 20, 0, 14, 30, 2, 30)],
        };
        // the letters with marks: the plain letter and its mark
        const mark = (base, ...steps) => [g[base][0], ...g[base].slice(1), ...steps];
        g['Ü'] = mark('U', '+', R(16, -26, 22, 17), '+', R(54, -26, 22, 17));
        g['Ô'] = mark('O', '+', P(22, -8, 46, -30, 70, -8, 56, -8, 46, -17, 36, -8));
        g['Ç'] = mark('C', '+', P(34, 100, 58, 100, 52, 122, 28, 122));
        g['É'] = mark('E', '+', P(30, -8, 50, -30, 66, -30, 44, -8));
        return g;
    })();
    const SF_GAP = 17, SF_GS = 2, SF_GTOP = 34, SF_GH = 160;   // the gap between glyphs; the glyphs drawn at 200 px a capital, from 34 over it to 26 under the line
    const sfGlyphs = {};
    function sfGlyph(ch, color) {
        const key = ch + color;
        if (sfGlyphs[key]) return sfGlyphs[key];
        const d = SF_G[ch] || SF_G[' '], w = d[0];
        const cv = document.createElement('canvas');
        cv.width = Math.ceil((w + 4) * SF_GS); cv.height = SF_GH * SF_GS;
        const x = cv.getContext('2d');
        x.setTransform(SF_GS, 0, 0, SF_GS, 2 * SF_GS, SF_GTOP * SF_GS);
        x.fillStyle = color;
        for (let i = 1; i < d.length; i += 2) {
            const s = d[i + 1];
            x.globalCompositeOperation = d[i] === '-' ? 'destination-out' : 'source-over';
            if (s[0] === 'r') { roundRect(x, s[1], s[2], s[3], s[4], Math.min(s[5], s[3] / 2, s[4] / 2)); }
            else { x.beginPath(); s[1].forEach((v, j) => { if (j % 2) return; j ? x.lineTo(v, s[1][j + 1]) : x.moveTo(v, s[1][j + 1]); }); x.closePath(); }
            x.fill();
        }
        return (sfGlyphs[key] = { cv, w });
    }
    // a line in those letters, set on its capitals' middle (y), cap px tall, squeezed by k
    function sfType(c, str, x, y, cap, color, k, wide = 1, align = 'center', maxW) {
        const chars = [...String(str).toUpperCase()].map(ch => SF_G[ch] ? ch : ' ');
        let total = 0;
        chars.forEach((ch, i) => { total += SF_G[ch][0] + (i < chars.length - 1 && ch !== ' ' && chars[i + 1] !== ' ' ? SF_GAP : 0); });
        const s = cap / 100;
        let sx = s * k * wide;
        if (maxW && total * sx > maxW) sx = maxW / total;
        let u = align === 'left' ? x : align === 'right' ? x - total * sx : x - total * sx / 2;
        const top = y - cap / 2 - SF_GTOP * s;
        chars.forEach((ch, i) => {
            const gl = sfGlyph(ch, color);
            if (ch !== ' ') c.drawImage(gl.cv, u - 2 * sx, top, (gl.w + 4) * sx, SF_GH * s);
            u += (gl.w + (i < chars.length - 1 && ch !== ' ' && chars[i + 1] !== ' ' ? SF_GAP : 0)) * sx;
        });
    }
    const sfInk = (col) => lightness(col) > 0.62 ? '#0d1a4f' : '#ffffff';
    // the colour the World Cup's screens gave a team, where it is not its shirt's (photos: the USA's
    // panels blue at Levi's Stadium, Iran's red at SoFi's)
    const WC_SCREEN_COL = { USA: '#1f3c9a', IRN: '#d21f2b' };
    const wcTeams = () => wkTeams().map(t => WC_SCREEN_COL[t.code] ? Object.assign({}, t, { color: WC_SCREEN_COL[t.code] }) : t);
    function sfStarPath(c, x, y, r, k, rot = 0) {
        c.beginPath();
        for (let j = 0; j < 10; j++) {
            const a = -Math.PI / 2 + rot + Math.PI * j / 5, rr = j % 2 ? r * 0.42 : r;
            const px = x + rr * Math.cos(a) * k, py = y + rr * Math.sin(a);
            j ? c.lineTo(px, py) : c.moveTo(px, py);
        }
        c.closePath();
    }
    // a rose-gold star, each point split down its middle into a lit and a shaded facet (photos)
    function sfStar3D(c, x, y, r, k, rot = 0) {
        const p = [];
        for (let j = 0; j < 10; j++) { const a = -Math.PI / 2 + rot + Math.PI * j / 5, rr = j % 2 ? r * 0.44 : r; p.push([x + rr * Math.cos(a) * k, y + rr * Math.sin(a), a]); }
        for (let j = 0; j < 10; j++) {
            const q = p[(j + 1) % 10], lit = 0.5 + 0.5 * Math.cos((p[j][2] + q[2]) / 2 + Math.PI * 0.75);
            const mix = (a, b) => Math.round(a + (b - a) * lit);
            c.fillStyle = j % 2 ? `rgb(${mix(206, 255)},${mix(140, 214)},${mix(116, 196)})` : `rgb(${mix(236, 255)},${mix(178, 236)},${mix(154, 226)})`;
            c.beginPath(); c.moveTo(x, y); c.lineTo(p[j][0], p[j][1]); c.lineTo(q[0], q[1]); c.closePath(); c.fill();
        }
    }
    // a row of small stars along a gentle curve, light lavender and rose (photos)
    function sfStarRow(c, x0, y0, x1, y1, bend, n, r, k) {
        for (let j = 0; j < n; j++) {
            const t = n > 1 ? j / (n - 1) : 0.5;
            const x = x0 + (x1 - x0) * t, y = y0 + (y1 - y0) * t - bend * Math.sin(Math.PI * t);
            c.fillStyle = j % 2 ? '#f2c9b8' : '#dfe0fb';
            sfStarPath(c, x, y, r * (0.85 + 0.3 * ((j * 7) % 3) / 2), k, 0.08 * (j % 3 - 1)); c.fill();
        }
    }
    // a bundle of n ribbons along a cubic (points [x, y]), each moved by (ox, oy) from the last:
    // a broad rose stroke with a pale line along its middle; faint blue when ghost (photos)
    function sfRibbons(c, p, n, ox, oy, lw, ghost = false) {
        for (let i = 0; i < n; i++) {
            const dx = (i - (n - 1) / 2) * ox, dy = (i - (n - 1) / 2) * oy;
            c.beginPath();
            c.moveTo(p[0][0] + dx, p[0][1] + dy);
            c.bezierCurveTo(p[1][0] + dx, p[1][1] + dy, p[2][0] + dx, p[2][1] + dy, p[3][0] + dx, p[3][1] + dy);
            c.lineCap = 'round';
            if (ghost) { c.strokeStyle = 'rgba(150,176,255,0.17)'; c.lineWidth = lw; c.stroke(); continue; }
            c.strokeStyle = SF_ROSE_DARK; c.lineWidth = lw; c.stroke();
            c.strokeStyle = SF_ROSE; c.lineWidth = lw * 0.66; c.stroke();
            c.strokeStyle = 'rgba(255,240,233,0.9)'; c.lineWidth = lw * 0.22; c.stroke();
        }
    }
    // the flag with the gold curl round its left edge, waving a little; the code when there is none
    const sfFlagCache = {};
    function sfCurlFlag(c, t, cx, cy, h, k) {
        const w = h * 1.5, im = flagImage(t.flag);
        c.save(); c.translate(cx, cy); c.scale(k, 1);
        if (!im) { c.restore(); sfType(c, t.code, cx, cy, h * 0.7, sfInk(t.color), k); return; }
        const key = t.flag + Math.round(w) + 'x' + Math.round(h);
        let fc = sfFlagCache[key];
        if (!fc) {
            fc = document.createElement('canvas'); fc.width = Math.ceil(w * 2); fc.height = Math.ceil(h * 2);
            const x = fc.getContext('2d'), kk = Math.max(fc.width / (im.width || 3), fc.height / (im.height || 2));
            x.drawImage(im, (fc.width - (im.width || 3) * kk) / 2, (fc.height - (im.height || 2) * kk) / 2, (im.width || 3) * kk, (im.height || 2) * kk);
            sfFlagCache[key] = fc;
        }
        // the flag in a box with rounded corners, waving a little, and the gold stroke down its
        // left edge turning in under it (the photos of Switzerland - Bosnia and Spain - Belgium)
        c.save(); roundRect(c, -w / 2, -h / 2, w, h, h * 0.16); c.clip();
        const n = 14;
        for (let j = 0; j < n; j++) {
            const u = j / n, dy = Math.sin(u * Math.PI * 1.4 + 0.3) * h * 0.03;
            c.drawImage(fc, fc.width * u, 0, fc.width / n + 1, fc.height, -w / 2 + w * u, -h / 2 + dy, w / n + 0.6, h);
            const lit = Math.cos(u * Math.PI * 1.4 + 0.3);
            c.fillStyle = lit > 0 ? `rgba(255,255,255,${0.12 * lit})` : `rgba(0,0,0,${-0.14 * lit})`;
            c.fillRect(-w / 2 + w * u, -h / 2, w / n + 0.6, h);
        }
        c.restore();
        const lx = -w / 2 - h * 0.17;
        c.strokeStyle = '#f1ae6c'; c.lineWidth = h * 0.13; c.lineCap = 'butt';
        c.beginPath(); c.moveTo(lx, -h * 0.5); c.lineTo(lx, h * 0.18);
        c.quadraticCurveTo(lx, h * 0.56, lx + h * 0.38, h * 0.56); c.stroke();
        c.restore();
    }
    // the figures in the World Cup's letters (the zero's counter shows the ground through it)
    function sfNumber(c, str, cx, cy, cap, k, ink) { sfType(c, str, cx, cy, cap, ink, k); }
    // the score's ground: each half in its team's colour with the cloth's soft light, the flags,
    // the gold colon (the figures go on with every redraw)
    function sfScoreGround(c, s, a, b) {
        const half = s.w / 2, f = s.f, hc = s.hc, y0 = f.y - hc / 2;
        c.fillStyle = a.color; c.fillRect(s.x, s.top, half, s.hb);
        c.fillStyle = b.color; c.fillRect(s.x + half, s.top, s.w - half, s.hb);
        c.save(); c.beginPath(); c.rect(s.x, s.top, s.w, s.hb); c.clip();
        for (const [u, al] of [[-0.1, 0.07], [0.45, 0.05]]) {
            const g = c.createLinearGradient(s.x + s.w * u, s.top, s.x + s.w * (u + 0.4), s.top + s.hb);
            g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(0.5, `rgba(255,255,255,${al})`); g.addColorStop(1, 'rgba(255,255,255,0)');
            c.fillStyle = g; c.fillRect(s.x, s.top, s.w, s.hb);
        }
        c.restore();
        sfCurlFlag(c, a, s.x + 0.3 * s.w, y0 + 0.25 * hc, 0.17 * hc, f.k);
        sfCurlFlag(c, b, s.x + 0.7 * s.w, y0 + 0.25 * hc, 0.17 * hc, f.k);
        const q = 0.068 * hc;
        c.fillStyle = SF_COLON;
        for (const v of [0.575, 0.69]) c.fillRect(s.x + half - q * f.k / 2, y0 + v * hc - q / 2, q * f.k, q);
    }
    function sfScoreFigures(c, s, a, b, s1, s2) {
        const f = s.f, cy = f.y - s.hc / 2 + 0.63 * s.hc, cap = 0.37 * s.hc;
        sfNumber(c, String(s1), s.x + 0.3 * s.w, cy, cap, f.k, sfInk(a.color), a.color);
        sfNumber(c, String(s2), s.x + 0.7 * s.w, cy, cap, f.k, sfInk(b.color), b.color);
    }
    // before the kick-off a team's card where the pictures go (photos 10, 11): its colour, its flag, its name
    function sfCard(c, s, t) {
        const f = s.f, hc = s.hc;
        c.fillStyle = t.color; c.fillRect(s.x, s.top, s.w, s.hb);
        const g = c.createLinearGradient(s.x, s.top, s.x + s.w, s.top + s.hb);
        g.addColorStop(0, 'rgba(255,255,255,0.08)'); g.addColorStop(0.6, 'rgba(255,255,255,0)'); g.addColorStop(1, 'rgba(0,0,0,0.12)');
        c.fillStyle = g; c.fillRect(s.x, s.top, s.w, s.hb);
        sfCurlFlag(c, t, s.x + s.w / 2, f.y - 0.14 * hc, 0.3 * hc, f.k);
        sfType(c, SF_EN[t.code] || t.code, s.x + s.w / 2, f.y + 0.24 * hc, 0.15 * hc, sfInk(t.color), f.k, 1, 'center', s.w * 0.86);
    }
    // the match as on television, the world feed's score in its top left corner (photos): the
    // clock on white, each team's flag and code on navy, the score on white between them
    function sfPicture(c, s, clock, a, b, s1, s2) {
        const f = s.f, want = (s.w / f.k) / s.hb;
        let sw = VW, sh = VW / want;
        if (sh > VH) { sh = VH; sw = VH * want; }
        c.drawImage(vCanvas, (VW - sw) / 2, (VH - sh) / 2, sw, sh, s.x, s.top, s.w, s.hb);
        const h = 0.095 * s.hc;
        c.save(); c.translate(s.x + 0.05 * s.hc * f.k, f.y - s.hc / 2 + 0.06 * s.hc); c.scale(f.k, 1);
        let u = 0;
        const box = (w, col) => { c.fillStyle = col; c.fillRect(u, 0, w, h); u += w; };
        const txt = (str, x, col) => sfType(c, str, x, h / 2, h * 0.5, col, 1);
        const flag = (t, x) => { const im = flagImage(t.flag); if (im) c.drawImage(im, x, h * 0.24, h * 0.78, h * 0.52); };
        box(h * 2.6, '#ffffff'); txt(clock, h * 1.3, '#0d1a4f');
        u += h * 0.12;
        const ta = u; box(h * 2.8, '#0d1a4f'); flag(a, ta + h * 0.2); txt(a.code, ta + h * 1.82, '#ffffff');
        const sa = u; box(h * 0.95, '#ffffff'); txt(String(s1), sa + h * 0.475, '#0d1a4f');
        c.fillStyle = '#c9d2ea'; c.fillRect(u, h * 0.15, h * 0.06, h * 0.7); u += h * 0.06;
        const sb = u; box(h * 0.95, '#ffffff'); txt(String(s2), sb + h * 0.475, '#0d1a4f');
        const tb = u; box(h * 2.8, '#0d1a4f'); txt(b.code, tb + h * 0.98, '#ffffff'); flag(b, tb + h * 1.82);
        c.restore();
    }
    // the World Cup's blue where nothing else goes; the faces' middles lighter
    function sfBlue(c) {
        for (const [y0, y1] of [[0, 256], [256, 512]]) {
            const g = c.createLinearGradient(0, y0, 0, y1);
            g.addColorStop(0, '#1a3593'); g.addColorStop(0.5, '#2b50c6'); g.addColorStop(1, '#1a3490');
            c.fillStyle = g; c.fillRect(0, y0, SF_W, y1 - y0);
        }
    }
    // round an end of the outer face (x: the tip, the region d columns either side of it):
    // FIFA WORLD CUP 2026 on the tip, LOS ANGELES further round, the ribbons sweeping up by the
    // pictures, the big stars between (photos)
    function sfOuterEnd(c, T, D) {
        const f = SF_OUT, k = f.k, y = f.y;
        c.save(); c.beginPath(); c.rect(T - D, 0, 2 * D, 256); c.clip();
        for (const sg of [-1, 1]) {
            const X = (d) => T + sg * d;
            sfRibbons(c, [[X(0), 70], [X(300), 20], [X(600), 140], [X(D), 60]], 7, 0, 9, 4, true);
            sfRibbons(c, [[X(120), 214], [X(420), 250], [X(700), 170], [X(D), 226]], 6, 0, 9, 4, true);
            sfRibbons(c, [[X(D + 20), 268], [X(D - 40), 150], [X(D - 170), 110], [X(D - 240), -12]], 6, sg * 26, 0, 11);
            sfStar3D(c, X(D - 205), 200, 30, k, 0.1);
            sfStar3D(c, X(D - 330), 48, 22, k, -0.15);
            sfStar3D(c, X(372), 64, 20, k, 0.2);
            sfStar3D(c, X(410), 196, 15, k, -0.1);
            sfRibbons(c, [[X(440), 222], [X(530), 196], [X(670), 236], [X(780), 206]], 4, 0, 10, 4);
            sfStarRow(c, X(470), 186, X(760), 186, 18, 6, 8, k);
            sfType(c, 'LOS ANGELES', X(610), y - 6, 48, SF_ROSE, k, 1, 'center', 420);
        }
        sfStarRow(c, T - 300, 210, T + 300, 210, -14, 9, 7, k);
        sfType(c, 'FIFA WORLD CUP 2026', T, y - 4, 46, '#ffffff', k, 1, 'center', 640);
        c.restore();
    }
    // round an end of the inner face: FIFA WORLD CUP 2026 on the tip, ribbons and stars over and under it
    function sfInnerEnd(c, T, D) {
        const f = SF_IN, k = f.k, y = f.y;
        c.save(); c.beginPath(); c.rect(T - D, 256, 2 * D, 256); c.clip();
        for (const sg of [-1, 1]) {
            const X = (d) => T + sg * d;
            sfRibbons(c, [[X(0), 300], [X(200), 268], [X(420), 330], [X(D), 290]], 7, 0, 10, 4, true);
            sfRibbons(c, [[X(0), 470], [X(260), 500], [X(480), 440], [X(D), 476]], 7, 0, 10, 4, true);
            sfRibbons(c, [[X(D + 10), 520], [X(D - 40), 420], [X(D - 150), 360], [X(D - 210), 250]], 5, sg * 24, 0, 11);
            sfStar3D(c, X(D - 175), 448, 24, k, 0.12);
            sfStar3D(c, X(520), 318, 20, k, -0.2);
            sfRibbons(c, [[X(60), 446], [X(220), 426], [X(380), 462], [X(520), 440]], 4, 0, 9, 4);
        }
        sfStarRow(c, T - 340, 330, T + 340, 330, -12, 9, 8, k);
        sfType(c, 'FIFA WORLD CUP 2026', T, y, 38, '#ffffff', k, 1, 'center', 900);
        c.restore();
    }
    // the middle of a side of the inner face: LOS ANGELES with a row of stars over waving
    // ribbons on its left and ribbons sweeping up at both edges (photo of Spain - Belgium)
    function sfInnerMiddle(c, x0, x1) {
        const f = SF_IN, k = f.k, y = f.y, top = y - 73, bot = y + 73;
        c.save(); c.beginPath(); c.rect(x0, 256, x1 - x0, 256); c.clip();
        sfRibbons(c, [[x0, y - 30], [x0 + 300, y - 70], [x0 + 560, y + 10], [x1, y - 40]], 8, 0, 9, 4, true);
        for (const [e, sg] of [[x0, 1], [x1, -1]]) {
            sfRibbons(c, [[e + sg * 14, bot + 14], [e + sg * 40, y + 10], [e + sg * 90, y - 30], [e + sg * 130, top - 14]], 5, sg * 15, 0, 6);
            sfStar3D(c, e + sg * 120, y + 34, 15, k, 0.15 * sg);
        }
        sfStar3D(c, x0 + 46, top + 22, 11, k, -0.1);
        sfRibbons(c, [[x0 + 130, y + 40], [x0 + 190, y + 22], [x0 + 260, y + 58], [x0 + 330, y + 40]], 4, 0, 8, 3.2);
        sfStarRow(c, x0 + 150, y + 6, x0 + 310, y + 6, 14, 6, 7, k);
        sfType(c, 'LOS ANGELES', (x0 + 330 + x1 - 130) / 2, y + 2, 34, SF_ROSE, k, 1, 'center', x1 - 130 - x0 - 330);
        c.restore();
    }
    function sfLive() { return typeof STATE !== 'undefined' && STATE.screen === 'playing' && vLast > 0; }
    function sfDrawBase(a, b) {
        const live = sfLive();
        const key = [a, b].map(t => t.code + t.color + !!flagImage(t.flag)).join() + live;
        if (sfBase && key === sfBaseKey) return;
        sfBaseKey = key;
        if (!sfBase) { sfBase = document.createElement('canvas'); sfBase.width = SF_W; sfBase.height = 512; }
        const c = sfBase.getContext('2d');
        c.fillStyle = '#000000'; c.fillRect(0, 0, SF_W, 512);
        sfBlue(c);
        // the ends wrap round from x 4096 to x 0: drawn at both
        const outEnd = SF_W - (SF_SLOTS[4].x + SF_SLOTS[4].w), inEnd = SF_SLOTS[5].x;
        for (const T of [0, SF_W]) { sfOuterEnd(c, T, outEnd); sfInnerEnd(c, T, inEnd); }
        sfInnerMiddle(c, SF_SLOTS[7].x + SF_SLOTS[7].w, SF_SLOTS[8].x);
        let n = 0;
        for (const s of SF_SLOTS) {
            if (s.kind === 'score') sfScoreGround(c, s, a, b);
            else if (!live) sfCard(c, s, (n++ % 2) ? b : a);
        }
    }
    function drawSofi(clock, s1, s2) {
        if (!sfCtx || activeStyle !== 'sofi') return;
        const c = sfCtx, [a, b] = wcTeams(), live = sfLive();
        ensureVideo();
        sfDrawBase(a, b);
        c.drawImage(sfBase, 0, 0);
        for (const s of SF_SLOTS) {
            if (s.kind === 'score') sfScoreFigures(c, s, a, b, s1, s2);
            else if (live && vCanvas) sfPicture(c, s, clock, a, b, s1, s2);
        }
        rbPixels(c, 0, 0, SF_W, 512, 64);
        sfTexture.needsUpdate = true;
    }

    // ---- the match as on television in any box: the picture cut to the box's shape and the
    // world feed's score in its corner (as on SoFi's screen); k: the canvas's squeeze there
    function wcPicture(c, x, y, w, h, k, clock, a, b, s1, s2) {
        sfPicture(c, { f: { k, y: y + h / 2 }, x, w, hb: h, top: y, hc: h }, clock, a, b, s1, s2);
    }
    // a fan of leaves, gold, from (cx, cy): the World Cup's ornament on Mexico City's boards
    function wcFan(c, cx, cy, r, a0, a1, n, k) {
        for (let j = 0; j < n; j++) {
            const a = a0 + (a1 - a0) * (j + .5) / n, dw = (a1 - a0) / n * .36;
            c.fillStyle = j % 2 ? '#a88226' : '#e6c24a';
            c.beginPath(); c.moveTo(cx, cy);
            c.lineTo(cx + r * Math.cos(a - dw) * k, cy + r * Math.sin(a - dw)); c.lineTo(cx + r * 1.04 * Math.cos(a) * k, cy + r * 1.04 * Math.sin(a)); c.lineTo(cx + r * Math.cos(a + dw) * k, cy + r * Math.sin(a + dw));
            c.closePath(); c.fill();
        }
    }

    // ---- Estadio Azteca ('Estadio Ciudad de México' at the World Cup): the screen at each end under
    // the roof, as on the photos there (6, 7): the match as on television (before it MEXICO CITY in
    // gold over dark green with the golden fans of leaves) and on its right a tall strip with the
    // score, the first team's colour over the second's, each with its flag (the gold curl) and its
    // figure in the World Cup's letters (photo 6: Mexico's green over England's white).
    // 1024 x 512: the picture x 0-800 (18.4 x 9 m), the strip x 816-1024 (4.6 x 9 m)
    let azCanvas = null, azCtx = null, azTexture = null;
    const AZ_KM = (800 / 18.4) / (512 / 9.0), AZ_KS = (208 / 4.6) / (512 / 9.0);
    function azIdle(c, x, y, w, h, k) {
        const g = c.createLinearGradient(0, y, 0, y + h); g.addColorStop(0, '#0e4c36'); g.addColorStop(1, '#062a1d');
        c.fillStyle = g; c.fillRect(x, y, w, h);
        c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip();
        wcFan(c, x, y + h * .5, h * .62, -Math.PI * .5, Math.PI * .5, 9, k); wcFan(c, x + w, y + h * .5, h * .62, Math.PI * .5, Math.PI * 1.5, 9, k);
        c.restore();
        sfType(c, 'MEXICO', x + w / 2, y + h * .37, h * .19, '#e8c470', k);
        sfType(c, 'CITY', x + w / 2, y + h * .65, h * .19, '#e8c470', k);
    }
    function azStrip(c, x, y, w, h, a, b, s1, s2, k) {
        const half = h / 2;
        [[a, y, s1, true], [b, y + half, s2, false]].forEach(([t, y0, sc, top]) => {
            c.fillStyle = t.color; c.fillRect(x, y0, w, half);
            const g = c.createLinearGradient(x, 0, x + w, 0); g.addColorStop(0, 'rgba(0,0,0,0.10)'); g.addColorStop(.5, 'rgba(255,255,255,0.06)'); g.addColorStop(1, 'rgba(0,0,0,0.10)');
            c.fillStyle = g; c.fillRect(x, y0, w, half);
            sfCurlFlag(c, t, x + w * .54, top ? y0 + half * .24 : y0 + half * .76, half * .17, k);
            sfType(c, String(sc), x + w / 2, top ? y0 + half * .65 : y0 + half * .34, half * .31, sfInk(t.color), k);
        });
    }
    function drawAzteca(clock, s1, s2) {
        if (!azCtx || activeStyle !== 'azteca') return;
        const c = azCtx, [a, b] = wcTeams();
        ensureVideo();
        c.fillStyle = '#000000'; c.fillRect(0, 0, 1024, 512);
        if (sfLive() && vCanvas) wcPicture(c, 0, 0, 800, 512, AZ_KM, clock, a, b, s1, s2);
        else azIdle(c, 0, 0, 800, 512, AZ_KM);
        azStrip(c, 816, 0, 208, 512, a, b, s1, s2, AZ_KS);
        rbPixels(c, 0, 0, 1024, 512, 64);
        azTexture.needsUpdate = true;
    }

    // ---- Levi's Stadium ('San Francisco Bay Area Stadium' at the World Cup): the board at each end,
    // 59 x 17 m, as on the photos there (23, 24): either side of the match a panel in the first team's
    // colour, lighter in its middle, with both flags (the gold curl) over the score in the World Cup's
    // letters and the gold colon between; before the kick-off the middle shows SAN FRANCISCO BAY AREA
    // in gold over the World Cup's blue with white sweeps and stars (photos 16, 17). 2048 x 512
    let lvCanvas = null, lvCtx = null, lvTexture = null;
    const LV_K = (2048 / 59) / (512 / 17), LV_P = 563;
    function lvPanel(c, x, w, a, b, s1, s2) {
        const H = 512, k = LV_K;
        c.fillStyle = a.color; c.fillRect(x, 0, w, H);
        const g = c.createRadialGradient(x + w / 2, H * .55, H * .1, x + w / 2, H * .55, w * .75);
        g.addColorStop(0, 'rgba(255,255,255,0.10)'); g.addColorStop(1, 'rgba(0,0,0,0.24)');
        c.fillStyle = g; c.fillRect(x, 0, w, H);
        const ink = sfInk(a.color);
        sfCurlFlag(c, a, x + w * .3, H * .3, H * .12, k); sfCurlFlag(c, b, x + w * .7, H * .3, H * .12, k);
        sfType(c, String(s1), x + w * .3, H * .61, H * .22, ink, k); sfType(c, String(s2), x + w * .7, H * .61, H * .22, ink, k);
        const q = H * .045; c.fillStyle = SF_COLON;
        c.fillRect(x + w / 2 - q * k / 2, H * .565 - q / 2, q * k, q); c.fillRect(x + w / 2 - q * k / 2, H * .655 - q / 2, q * k, q);
    }
    function lvIdle(c, x, w) {
        const H = 512, k = LV_K;
        const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#1a2c92'); g.addColorStop(1, '#0c1762');
        c.fillStyle = g; c.fillRect(x, 0, w, H);
        c.save(); c.beginPath(); c.rect(x, 0, w, H); c.clip();
        for (const [sx, dir] of [[x, 1], [x + w, -1]]) {
            for (let j = 0; j < 7; j++) {                          // the white sweeps from the edges
                c.strokeStyle = j % 3 === 1 ? 'rgba(232,206,150,0.9)' : 'rgba(236,240,255,0.85)'; c.lineWidth = 7;
                c.beginPath(); c.moveTo(sx, H * (.15 + .1 * j)); c.bezierCurveTo(sx + dir * w * .1, H * (.05 + .1 * j), sx + dir * w * .16, H * (.4 + .08 * j), sx + dir * w * .24, H * (.25 + .1 * j)); c.stroke();
            }
        }
        c.restore();
        for (let j = 0; j < 5; j++) { c.fillStyle = j % 2 ? '#ffffff' : '#e6c36e'; sfStarPath(c, x + w * (.78 + .045 * j), H * (.78 - .1 * Math.sin(j * .8)), H * .035, k); c.fill(); }
        sfType(c, 'SAN FRANCISCO', x + w / 2, H * .38, H * .14, '#e6c36e', k, 1, 'center', w * .84);
        sfType(c, 'BAY AREA', x + w / 2, H * .63, H * .14, '#e6c36e', k);
    }
    function drawLevis(clock, s1, s2) {
        if (!lvCtx || activeStyle !== 'levis') return;
        const c = lvCtx, [a, b] = wcTeams();
        ensureVideo();
        c.fillStyle = '#000000'; c.fillRect(0, 0, 2048, 512);
        lvPanel(c, 0, LV_P, a, b, s1, s2); lvPanel(c, 2048 - LV_P, LV_P, a, b, s1, s2);
        if (sfLive() && vCanvas) wcPicture(c, LV_P + 6, 0, 2048 - 2 * LV_P - 12, 512, LV_K, clock, a, b, s1, s2);
        else lvIdle(c, LV_P + 6, 2048 - 2 * LV_P - 12);
        rbPixels(c, 0, 0, 2048, 512, 64);
        lvTexture.needsUpdate = true;
    }

    // ---- Estadio Akron ('Estadio Guadalajara' at the World Cup): the screen at each end over the
    // upper tier, about 22 x 7.2 m, as on the photo of South Korea - Czechia there: during the match
    // each team's panel in its colour with its flag (the gold curl) over its score either side of
    // the match as on television; before it the panels blue with the flag and the country's name,
    // GUADALAJARA in gold in the middle. 2048 x 512
    let akCanvas = null, akCtx = null, akTexture = null;
    const AK_K = (2048 / 22) / (512 / 7.2), AK_P = 500;
    function akPanel(c, x, w, t, sc, live) {
        const H = 512, k = AK_K;
        c.fillStyle = live ? t.color : '#2443b8'; c.fillRect(x, 0, w, H);
        const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, 'rgba(255,255,255,0.08)'); g.addColorStop(1, 'rgba(0,0,0,0.18)');
        c.fillStyle = g; c.fillRect(x, 0, w, H);
        if (live) {
            sfCurlFlag(c, t, x + w * .53, H * .28, H * .16, k);
            sfType(c, String(sc), x + w / 2, H * .68, H * .3, sfInk(t.color), k);
        } else {
            sfCurlFlag(c, t, x + w * .53, H * .2, H * .13, k);
            const name = SF_EN[t.code] || t.code, words = name.split(' ');
            const lines = words.length > 1 && name.length > 8 ? [words.slice(0, Math.ceil(words.length / 2)).join(' '), words.slice(Math.ceil(words.length / 2)).join(' ')] : [name];
            lines.forEach((ln, i) => sfType(c, ln, x + w / 2, H * (lines.length > 1 ? .5 + .17 * i : .58), H * .12, '#ffffff', k, 1, 'center', w * .86));
            sfCurlFlag(c, t, x + w * .53, H * .86, H * .1, k);
        }
    }
    function akIdle(c, x, w) {
        const H = 512, k = AK_K;
        const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#16278a'); g.addColorStop(1, '#0b1458');
        c.fillStyle = g; c.fillRect(x, 0, w, H);
        for (let j = 0; j < 6; j++) { c.fillStyle = j % 2 ? '#ffffff' : '#e6c36e'; sfStarPath(c, x + w * (.08 + .17 * j), H * (.84 - .05 * Math.sin(j)), H * .03, k); c.fill(); }
        sfType(c, 'GUADALAJARA', x + w / 2, H * .45, H * .17, '#e6c36e', k, 1, 'center', w * .86);
        sfType(c, 'FIFA WORLD CUP 2026', x + w / 2, H * .67, H * .07, '#ffffff', k);
    }
    function drawAkron(clock, s1, s2) {
        if (!akCtx || activeStyle !== 'akron') return;
        const c = akCtx, [a, b] = wcTeams(), live = sfLive() && vCanvas;
        ensureVideo();
        c.fillStyle = '#000000'; c.fillRect(0, 0, 2048, 512);
        akPanel(c, 0, AK_P, a, s1, live); akPanel(c, 2048 - AK_P, AK_P, b, s2, live);
        if (live) wcPicture(c, AK_P + 6, 0, 2048 - 2 * AK_P - 12, 512, AK_K, clock, a, b, s1, s2);
        else akIdle(c, AK_P + 6, 2048 - 2 * AK_P - 12);
        rbPixels(c, 0, 0, 2048, 512, 64);
        akTexture.needsUpdate = true;
    }

    // ---- Estadio BBVA ('Estadio Monterrey' at the World Cup): the screen at two corners under the
    // roof, as on the photos of the World Cup there: the match as on television with a tall strip on
    // its right for the score (the first team's colour over the second's, flags and figures), before
    // it MONTERREY in gold on the World Cup's green. 1024 x 512: the picture x 0-776 (12.5 x 7.5 m),
    // the strip x 792-1024 (3.8 x 7.5 m)
    let bbCanvas = null, bbCtx = null, bbTexture = null;
    const BB_KM = (776 / 12.5) / (512 / 7.5), BB_KS = (232 / 3.8) / (512 / 7.5);
    function bbIdle(c, x, y, w, h, k) {
        const g = c.createLinearGradient(0, y, 0, y + h); g.addColorStop(0, '#0f6a4c'); g.addColorStop(1, '#073a2a');
        c.fillStyle = g; c.fillRect(x, y, w, h);
        for (let j = 0; j < 7; j++) { c.strokeStyle = 'rgba(226,190,90,0.85)'; c.lineWidth = 6; c.beginPath(); c.moveTo(x + w * (.04 + .025 * j), y + h * .9); c.lineTo(x + w * (.16 + .025 * j), y + h * .1); c.stroke(); }
        sfType(c, 'MONTERREY', x + w * .56, y + h * .44, h * .17, '#e6c36e', k, 1, 'center', w * .7);
        sfType(c, 'FIFA WORLD CUP 2026', x + w * .56, y + h * .66, h * .07, '#ffffff', k);
    }
    function drawBbva(clock, s1, s2) {
        if (!bbCtx || activeStyle !== 'bbva') return;
        const c = bbCtx, [a, b] = wcTeams();
        ensureVideo();
        c.fillStyle = '#000000'; c.fillRect(0, 0, 1024, 512);
        if (sfLive() && vCanvas) wcPicture(c, 0, 0, 776, 512, BB_KM, clock, a, b, s1, s2);
        else bbIdle(c, 0, 0, 776, 512, BB_KM);
        azStrip(c, 792, 0, 232, 512, a, b, s1, s2, BB_KS);
        rbPixels(c, 0, 0, 1024, 512, 64);
        bbTexture.needsUpdate = true;
    }

    // ---- AT&T Stadium ('Dallas Stadium' at the World Cup): the board hung over the middle of the
    // field, as on the photos of the World Cup there: on both long faces (48.8 x 22 m) the match, its
    // edges blue with gold lines and stars, a ribbon under each with the score and the clock; at each
    // end the World Cup's panel over a smaller screen with each team's colour, flag and score. 2048 x
    // 1024: the long faces rows 0-640, the ribbons 640-768, the ends' screens x 0-1024 and the panels
    // x 1024-2048 of rows 768-1024 (15.5 x 11 m each)
    let atCanvas = null, atCtx = null, atTexture = null;
    const AT_KL = (2048 / 48.8) / (640 / 22), AT_KR = (2048 / 48.8) / (128 / 2.6), AT_KE = (1024 / 16) / (256 / 11);
    function atEdge(c, x, y, w, h, k, dir) {
        c.fillStyle = '#16278a'; c.fillRect(x, y, w, h);
        c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip();
        for (let j = 0; j < 5; j++) { c.strokeStyle = '#d9b46e'; c.lineWidth = 5; c.beginPath(); c.arc(x + (dir > 0 ? 0 : w), y + h * .3, w * (.5 + .22 * j), 0, Math.PI * 2); c.stroke(); }
        c.restore();
        for (let j = 0; j < 3; j++) { c.fillStyle = '#e6c36e'; sfStarPath(c, x + w / 2, y + h * (.62 + .1 * j), w * .16, k); c.fill(); }
    }
    function atIdle(c, x, y, w, h, k) {
        const g = c.createLinearGradient(0, y, 0, y + h); g.addColorStop(0, '#1a2c92'); g.addColorStop(1, '#0b1458');
        c.fillStyle = g; c.fillRect(x, y, w, h);
        sfType(c, 'DALLAS', x + w / 2, y + h * .42, h * .2, '#e6c36e', k);
        sfType(c, 'FIFA WORLD CUP 2026', x + w / 2, y + h * .66, h * .08, '#ffffff', k);
    }
    function atRibbon(c, y, h, clock, a, b, s1, s2) {
        const k = AT_KR, W = 2048;
        c.fillStyle = '#0d1a4f'; c.fillRect(0, y, W, h);
        c.fillStyle = '#c81e2c'; c.fillRect(0, y, W * .04, h); c.fillStyle = '#148250'; c.fillRect(W * .96, y, W * .04, h);
        const cy = y + h / 2, cap = h * .5;
        sfCurlFlag(c, a, W * .33, cy, h * .48, k); sfType(c, a.code, W * .39, cy, cap, '#ffffff', k);
        c.fillStyle = a.color; c.fillRect(W * .445, y + h * .12, W * .04, h * .76); sfType(c, String(s1), W * .465, cy, cap, sfInk(a.color), k);
        c.fillStyle = b.color; c.fillRect(W * .515, y + h * .12, W * .04, h * .76); sfType(c, String(s2), W * .535, cy, cap, sfInk(b.color), k);
        sfType(c, b.code, W * .61, cy, cap, '#ffffff', k); sfCurlFlag(c, b, W * .67, cy, h * .48, k);
        sfType(c, clock, W * .85, cy, cap, '#e6c36e', k);
    }
    function atEndScreen(c, x, y, w, h, a, b, s1, s2) {
        const k = AT_KE, half = w / 2;
        [[a, x, s1], [b, x + half, s2]].forEach(([t, x0, sc]) => {
            c.fillStyle = t.color; c.fillRect(x0, y, half, h);
            sfCurlFlag(c, t, x0 + half * .55, y + h * .28, h * .16, k);
            sfType(c, String(sc), x0 + half / 2, y + h * .66, h * .32, sfInk(t.color), k);
        });
        c.fillStyle = SF_COLON; const q = h * .06; c.fillRect(x + half - q * k / 2, y + h * .58, q * k, q); c.fillRect(x + half - q * k / 2, y + h * .7, q * k, q);
    }
    function atPanel(c, x, y, w, h) {
        const k = AT_KE;
        c.fillStyle = '#16278a'; c.fillRect(x, y, w, h);
        c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip();
        for (let j = 0; j < 6; j++) { c.strokeStyle = '#d9b46e'; c.lineWidth = 5; c.beginPath(); c.arc(x, y + h, h * (.5 + .16 * j), -Math.PI / 2, 0); c.stroke(); }
        c.restore();
        sfType(c, 'FIFA', x + w * .62, y + h * .3, h * .14, '#ffffff', k);
        sfType(c, 'WORLD CUP', x + w * .62, y + h * .52, h * .11, '#ffffff', k);
        sfType(c, '2026', x + w * .62, y + h * .72, h * .14, '#e6c36e', k);
    }
    function drawAtt(clock, s1, s2) {
        if (!atCtx || activeStyle !== 'att') return;
        const c = atCtx, [a, b] = wcTeams(), edge = 120;
        ensureVideo();
        c.fillStyle = '#000000'; c.fillRect(0, 0, 2048, 1024);
        if (sfLive() && vCanvas) wcPicture(c, edge, 0, 2048 - 2 * edge, 640, AT_KL, clock, a, b, s1, s2);
        else atIdle(c, edge, 0, 2048 - 2 * edge, 640, AT_KL);
        atEdge(c, 0, 0, edge, 640, AT_KL, 1); atEdge(c, 2048 - edge, 0, edge, 640, AT_KL, -1);
        atRibbon(c, 640, 128, clock, a, b, s1, s2);
        atEndScreen(c, 0, 768, 1024, 256, a, b, s1, s2);
        atPanel(c, 1024, 768, 1024, 256);
        rbPixels(c, 0, 0, 2048, 1024, 64);
        atTexture.needsUpdate = true;
    }


    // ---- Lumen Field ('Seattle Stadium' at the World Cup): as on the photos of the World Cup there,
    // the tall board on the tower over the north end showing the World Cup's emblem (FIFA WORLD CUP
    // 2026, the 2 over the 6 with the cup between, SEATTLE, stars and gold stripes), a screen on each
    // north corner with the match (the world feed's score in its corner; before it SEATTLE), and the
    // south end's board between its tiers with each team's panel either side of the match (the photo
    // of the attendance board at Belgium - Egypt). 2048 x 1024: the tower x 0-512 (13 x 32 m), the
    // corner screens and the two over the south end x 512-1536 rows 0-576 (16 : 9), the south board
    // x 512-2048 rows 576-1024 (17 x 5 m)
    let luCanvas = null, luCtx = null, luTexture = null;
    const LU_KT = (512 / 13) / (1024 / 32), LU_KC = (1024 / 16) / (576 / 9), LU_KS = (1536 / 17) / (448 / 4.96);
    function luCup(c, cx, cy, h, k) {
        // the World Cup's trophy, plainly: the globe on the spiralling body, the green rings at its foot
        const w = h * .34;
        const g = c.createLinearGradient(cx - w * k, 0, cx + w * k, 0); g.addColorStop(0, '#9c6b22'); g.addColorStop(.45, '#f3d27c'); g.addColorStop(1, '#a8752a');
        c.save(); c.translate(cx, cy); c.scale(k, 1);
        c.fillStyle = g;
        c.beginPath(); c.arc(0, -h * .3, w * .62, 0, Math.PI * 2); c.fill();
        c.beginPath(); c.moveTo(-w * .62, -h * .22); c.bezierCurveTo(-w * .9, h * .05, -w * .25, h * .12, -w * .42, h * .34);
        c.lineTo(w * .42, h * .34); c.bezierCurveTo(w * .25, h * .12, w * .9, h * .05, w * .62, -h * .22); c.closePath(); c.fill();
        c.fillStyle = '#1e7a4a'; c.fillRect(-w * .5, h * .34, w, h * .05); c.fillRect(-w * .5, h * .43, w, h * .05);
        c.fillStyle = g; c.fillRect(-w * .55, h * .39, w * 1.1, h * .04); c.fillRect(-w * .58, h * .48, w * 1.16, h * .03);
        c.restore();
    }
    function luTower(c, x, y, w, h) {
        const k = LU_KT;
        const g = c.createLinearGradient(0, y, 0, y + h); g.addColorStop(0, '#1b2a8c'); g.addColorStop(1, '#0d1650');
        c.fillStyle = g; c.fillRect(x, y, w, h);
        c.fillStyle = '#2a3fb0'; c.fillRect(x, y, w, h * .13);
        sfType(c, 'FIFA', x + w / 2, y + h * .035, h * .022, '#ffffff', k);
        sfType(c, 'WORLD CUP', x + w / 2, y + h * .068, h * .022, '#ffffff', k, 1, 'center', w * .9);
        sfType(c, '2026', x + w / 2, y + h * .102, h * .022, '#ffffff', k);
        for (let j = 0; j < 7; j++) { c.fillStyle = j % 2 ? '#ffffff' : '#e6c36e'; sfStarPath(c, x + w * (.12 + .127 * j), y + h * .155, h * .013, k); c.fill(); }
        c.save(); c.beginPath(); c.rect(x, y + h * .18, w, h * .74); c.clip();
        for (let j = 0; j < 9; j++) {                                    // the gold and purple stripes waving behind
            c.strokeStyle = j % 2 ? 'rgba(232,190,110,0.85)' : 'rgba(120,70,170,0.65)'; c.lineWidth = h * .012;
            c.beginPath(); c.moveTo(x - w * .1, y + h * (.2 + .08 * j)); c.bezierCurveTo(x + w * .3, y + h * (.14 + .08 * j), x + w * .7, y + h * (.3 + .08 * j), x + w * 1.1, y + h * (.22 + .08 * j)); c.stroke();
        }
        c.restore();
        sfType(c, '2', x + w / 2, y + h * .33, h * .19, '#ffffff', k, 1.25);           // the emblem: the 2 over the 6, the cup in front
        sfType(c, '6', x + w / 2, y + h * .56, h * .19, '#ffffff', k, 1.25);
        luCup(c, x + w / 2, y + h * .45, h * .2, k);
        sfType(c, 'FIFA', x + w / 2, y + h * .695, h * .025, '#ffffff', k);
        sfType(c, 'WORLD CUP', x + w / 2, y + h * .755, h * .026, '#ffffff', k, 1, 'center', w * .9);
        sfType(c, '2026', x + w / 2, y + h * .79, h * .026, '#ffffff', k);
        sfType(c, 'SEATTLE', x + w / 2, y + h * .84, h * .028, '#e6c36e', k, 1, 'center', w * .88);
        for (let j = 0; j < 7; j++) { c.fillStyle = j % 2 ? '#ffffff' : '#e6c36e'; sfStarPath(c, x + w * (.12 + .127 * j), y + h * .9, h * .013, k); c.fill(); }
    }
    function luIdle(c, x, y, w, h, k, small) {
        const g = c.createLinearGradient(0, y, 0, y + h); g.addColorStop(0, '#1a2c92'); g.addColorStop(1, '#0b1458');
        c.fillStyle = g; c.fillRect(x, y, w, h);
        for (let j = 0; j < 6; j++) { c.strokeStyle = 'rgba(232,190,110,0.8)'; c.lineWidth = h * .02; c.beginPath(); c.moveTo(x, y + h * (.75 + .04 * j)); c.bezierCurveTo(x + w * .3, y + h * (.6 + .04 * j), x + w * .6, y + h * (.9 + .04 * j), x + w, y + h * (.7 + .04 * j)); c.stroke(); }
        sfType(c, 'SEATTLE', x + w / 2, y + h * .38, h * (small ? .16 : .2), '#e6c36e', k, 1, 'center', w * .84);
        sfType(c, 'FIFA WORLD CUP 2026', x + w / 2, y + h * .58, h * .07, '#ffffff', k, 1, 'center', w * .84);
    }
    function luPanel(c, x, y, w, h, t, sc, live, k) {
        c.fillStyle = live ? t.color : '#2443b8'; c.fillRect(x, y, w, h);
        const g = c.createLinearGradient(0, y, 0, y + h); g.addColorStop(0, 'rgba(255,255,255,0.08)'); g.addColorStop(1, 'rgba(0,0,0,0.18)');
        c.fillStyle = g; c.fillRect(x, y, w, h);
        if (live) {
            sfCurlFlag(c, t, x + w * .53, y + h * .27, h * .17, k);
            sfType(c, String(sc), x + w / 2, y + h * .67, h * .32, sfInk(t.color), k);
        } else {
            sfCurlFlag(c, t, x + w * .53, y + h * .3, h * .2, k);
            sfType(c, SF_EN[t.code] || t.code, x + w / 2, y + h * .7, h * .13, '#ffffff', k, 1, 'center', w * .86);
        }
    }
    function drawLumen(clock, s1, s2) {
        if (!luCtx || activeStyle !== 'lumen') return;
        const c = luCtx, [a, b] = wcTeams(), live = sfLive() && vCanvas;
        ensureVideo();
        c.fillStyle = '#000000'; c.fillRect(0, 0, 2048, 1024);
        luTower(c, 0, 0, 512, 1024);
        if (live) wcPicture(c, 512, 0, 1024, 576, LU_KC, clock, a, b, s1, s2);
        else luIdle(c, 512, 0, 1024, 576, LU_KC, true);
        const P = 360, y0 = 576, h = 448;
        luPanel(c, 512, y0, P, h, a, s1, live, LU_KS); luPanel(c, 2048 - P, y0, P, h, b, s2, live, LU_KS);
        if (live) wcPicture(c, 512 + P + 6, y0, 1536 - 2 * P - 12, h, LU_KS, clock, a, b, s1, s2);
        else luIdle(c, 512 + P + 6, y0, 1536 - 2 * P - 12, h, LU_KS, false);
        rbPixels(c, 0, 0, 2048, 1024, 64);
        luTexture.needsUpdate = true;
    }


    // ---- Hard Rock Stadium ('Miami Stadium' at the World Cup): as on the photos of the World Cup there
    // (Cape Verde - Uruguay, Saudi Arabia - Uruguay), the four boards in the corners all show the same:
    // the match in the middle with the world feed's score in its corner, on each side a blue panel with
    // the team's flag over its score, a black strip along the bottom; before the match the cup in the
    // side panels. Under each board a navy band with FIFA WORLD CUP 2026. 2048 x 1024: the board rows
    // 0-890 (32 x 13.9 m), the band rows 896-1024, x 0-1150 (22 x 2.4 m)
    let hrCanvas = null, hrCtx = null, hrTexture = null;
    const HR_K = 1, HR_KB = (1150 / 22) / (128 / 2.4);
    function hrCup(c, cx, cy, h, k) {
        // the cup close up, as in the side panels before the match: the gold globe and its spiral, the green rings
        const w = h * .36;
        const g = c.createLinearGradient(cx - w * k, 0, cx + w * k, 0); g.addColorStop(0, '#8a5a1c'); g.addColorStop(.42, '#f1cf78'); g.addColorStop(.7, '#c08a34'); g.addColorStop(1, '#7c4e18');
        c.save(); c.translate(cx, cy); c.scale(k, 1); c.fillStyle = g;
        c.beginPath(); c.arc(0, -h * .3, w * .62, 0, Math.PI * 2); c.fill();
        c.beginPath(); c.moveTo(-w * .62, -h * .22); c.bezierCurveTo(-w * .95, h * .05, -w * .25, h * .12, -w * .44, h * .34);
        c.lineTo(w * .44, h * .34); c.bezierCurveTo(w * .25, h * .12, w * .95, h * .05, w * .62, -h * .22); c.closePath(); c.fill();
        c.strokeStyle = 'rgba(90,50,10,0.45)'; c.lineWidth = h * .015;
        for (let j = 0; j < 3; j++) { c.beginPath(); c.moveTo(-w * (.5 - j * .1), -h * (.18 - j * .1)); c.bezierCurveTo(-w * .1, -h * (.05 - j * .1), w * .2, -h * (.2 - j * .1), w * (.5 - j * .1), -h * (.02 - j * .1)); c.stroke(); }
        c.fillStyle = '#1e7a4a'; c.fillRect(-w * .52, h * .34, w * 1.04, h * .06); c.fillRect(-w * .52, h * .45, w * 1.04, h * .06);
        c.fillStyle = g; c.fillRect(-w * .56, h * .40, w * 1.12, h * .05); c.fillRect(-w * .6, h * .51, w * 1.2, h * .04);
        c.restore();
    }
    function hrPanel(c, x, y, w, h, t, sc, live) {
        const g = c.createLinearGradient(x, y, x + w, y + h); g.addColorStop(0, '#2a62e6'); g.addColorStop(1, '#1a44c4');
        c.fillStyle = g; c.fillRect(x, y, w, h);
        if (live) {
            sfCurlFlag(c, t, x + w * .52, y + h * .29, h * .14, HR_K);
            sfType(c, String(sc), x + w / 2, y + h * .58, h * .15, '#f4f2ff', HR_K, 1.1);
        } else {
            c.fillStyle = '#1d6a4a'; c.fillRect(x, y, w, h * .3);
            hrCup(c, x + w / 2, y + h * .52, h * .78, HR_K);
        }
    }
    function hrIdle(c, x, y, w, h) {
        const g = c.createLinearGradient(0, y, 0, y + h); g.addColorStop(0, '#1f3fae'); g.addColorStop(1, '#0d1d66');
        c.fillStyle = g; c.fillRect(x, y, w, h);
        for (let j = 0; j < 6; j++) {                                    // the pink and teal waves of Miami's look
            c.strokeStyle = j % 2 ? 'rgba(0,186,196,0.85)' : 'rgba(228,52,156,0.85)'; c.lineWidth = h * .018;
            c.beginPath(); c.moveTo(x, y + h * (.78 + .035 * j)); c.bezierCurveTo(x + w * .3, y + h * (.62 + .035 * j), x + w * .65, y + h * (.95 + .035 * j), x + w, y + h * (.74 + .035 * j)); c.stroke();
        }
        sfType(c, 'MIAMI', x + w / 2, y + h * .36, h * .22, '#ffffff', HR_K, 1, 'center', w * .8);
        sfType(c, 'FIFA WORLD CUP 2026', x + w / 2, y + h * .58, h * .075, '#ffffff', HR_K, 1, 'center', w * .8);
    }
    function hrCC(c, cx, cy, h) {
        c.strokeStyle = '#ffffff'; c.lineWidth = h * .1; roundRect(c, cx - h * .75, cy - h / 2, h * 1.5, h, h * .25); c.stroke();
        c.fillStyle = '#ffffff'; c.font = `bold ${Math.round(h * .62)}px Arial, sans-serif`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('CC', cx, cy + h * .04);
    }
    function drawHardRock(clock, s1, s2) {
        if (!hrCtx || activeStyle !== 'hardrock') return;
        const c = hrCtx, [a, b] = wcTeams(), live = sfLive() && vCanvas;
        ensureVideo();
        c.fillStyle = '#000000'; c.fillRect(0, 0, 2048, 1024);
        const P = 330, H = 780;
        hrPanel(c, 0, 0, P, H, a, s1, live); hrPanel(c, 2048 - P, 0, P, H, b, s2, live);
        if (live) wcPicture(c, P, 0, 2048 - 2 * P, H, HR_K, clock, a, b, s1, s2);
        else hrIdle(c, P, 0, 2048 - 2 * P, H);
        c.fillStyle = '#08090c'; c.fillRect(0, H, 2048, 890 - H);
        hrCC(c, P * .45, H + 55, 46); hrCC(c, 2048 - P * .45, H + 55, 46);
        const gb = c.createLinearGradient(0, 896, 0, 1024); gb.addColorStop(0, '#24399a'); gb.addColorStop(1, '#16246e');
        c.fillStyle = gb; c.fillRect(0, 896, 1150, 128);
        sfType(c, 'FIFA WORLD CUP 2026', 575, 960, 62, '#e8e8f0', HR_KB, 1, 'center', 1040);
        rbPixels(c, 0, 0, 2048, 890, 64);
        hrTexture.needsUpdate = true;
    }


    // ---- Arrowhead Stadium ('Kansas City Stadium' at the World Cup): as on the photos of the World Cup there
    // (Netherlands - Tunisia), the two oval ('football') boards over the ends: the match in the middle with the
    // world feed's score in its corner, each team's flag over its score in its colour in the oval's ends;
    // before the match the World Cup's emblem between gold stripes and stars in the ends and KANSAS CITY in the
    // middle. 2048 x 1024: the oval rows 0-714 (50 x 17.4 m; its pointed ends cut the canvas's corners)
    let ahCanvas = null, ahCtx = null, ahTexture = null;
    const AH_K = 1, AH_H = 714, AH_CAP = 470;
    function ahCup(c, cx, cy, h, k) {
        const w = h * .34;
        const g = c.createLinearGradient(cx - w * k, 0, cx + w * k, 0); g.addColorStop(0, '#9a6a22'); g.addColorStop(.45, '#f3d27c'); g.addColorStop(1, '#a8752a');
        c.save(); c.translate(cx, cy); c.scale(k, 1); c.fillStyle = g;
        c.beginPath(); c.arc(0, -h * .3, w * .62, 0, Math.PI * 2); c.fill();
        c.beginPath(); c.moveTo(-w * .62, -h * .22); c.bezierCurveTo(-w * .9, h * .05, -w * .25, h * .12, -w * .42, h * .34);
        c.lineTo(w * .42, h * .34); c.bezierCurveTo(w * .25, h * .12, w * .9, h * .05, w * .62, -h * .22); c.closePath(); c.fill();
        c.fillStyle = '#1e7a4a'; c.fillRect(-w * .5, h * .34, w, h * .05); c.fillRect(-w * .5, h * .43, w, h * .05);
        c.restore();
    }
    function ahEmblem(c, cx, cy, h) {
        // the World Cup's emblem: the 2 over the 6, the cup in front, FIFA WORLD CUP 2026 under it
        sfType(c, '2', cx, cy - h * .26, h * .3, '#ffffff', AH_K, 1.2);
        sfType(c, '6', cx, cy + h * .06, h * .3, '#ffffff', AH_K, 1.2);
        ahCup(c, cx, cy - h * .1, h * .34, AH_K);
        sfType(c, 'FIFA', cx, cy + h * .3, h * .06, '#ffffff', AH_K);
        sfType(c, 'WORLD CUP', cx, cy + h * .39, h * .06, '#ffffff', AH_K);
        sfType(c, '2026', cx, cy + h * .47, h * .06, '#ffffff', AH_K);
    }
    function ahStars(c, x, y, w, h, side) {
        // the gold stripes curving out from the emblem, the stars over them
        c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip();
        const cx = side < 0 ? x + w * 1.1 : x - w * .1;
        c.strokeStyle = '#d6ac60'; c.lineWidth = h * .028;
        for (let j = 0; j < 4; j++) { c.beginPath(); c.arc(cx, y + h * .95, h * (.42 + j * .08), Math.PI, Math.PI * 2); c.stroke(); }
        c.fillStyle = '#d6ac60';
        for (let j = 0; j < 3; j++) { sfStarPath(c, cx - side * w * (.2 + .18 * j) * -1, y + h * (.2 + .05 * j), h * .035, AH_K); c.fill(); }
        c.restore();
    }
    function ahCapTeam(c, x, w, t, sc, side) {
        const g = c.createLinearGradient(0, 0, 0, AH_H); g.addColorStop(0, t.color); g.addColorStop(1, lightness(t.color) > .5 ? '#9a9aa2' : '#000000');
        c.fillStyle = t.color; c.fillRect(x, 0, w, AH_H);
        c.globalAlpha = .28; c.fillStyle = g; c.fillRect(x, AH_H * .5, w, AH_H * .5); c.globalAlpha = 1;
        const cx = x + w * (side < 0 ? .66 : .34);
        sfCurlFlag(c, t, cx, AH_H * .37, AH_H * .14, AH_K);
        sfType(c, String(sc), cx, AH_H * .63, AH_H * .19, sfInk(t.color), AH_K, 1.1);
    }
    function ahCapIdle(c, x, w, side) {
        const g = c.createLinearGradient(0, 0, 0, AH_H); g.addColorStop(0, '#24398f'); g.addColorStop(1, '#101c58');
        c.fillStyle = g; c.fillRect(x, 0, w, AH_H);
        ahStars(c, x, 0, w, AH_H, side);
        ahEmblem(c, x + w * (side < 0 ? .66 : .34), AH_H * .42, AH_H * .62);
    }
    function ahIdle(c, x, w) {
        const g = c.createLinearGradient(0, 0, 0, AH_H); g.addColorStop(0, '#2a46b4'); g.addColorStop(1, '#14227a');
        c.fillStyle = g; c.fillRect(x, 0, w, AH_H);
        c.strokeStyle = '#d6ac60'; c.lineWidth = AH_H * .018;
        for (let j = 0; j < 4; j++) { c.beginPath(); c.ellipse(x + w / 2, AH_H * 1.45, w * (.62 + .05 * j), AH_H * (.78 + .06 * j), 0, Math.PI, Math.PI * 2); c.stroke(); }
        sfType(c, 'KANSAS CITY', x + w / 2, AH_H * .36, AH_H * .15, '#ffffff', AH_K, 1, 'center', w * .86);
        sfType(c, 'FIFA WORLD CUP 2026', x + w / 2, AH_H * .55, AH_H * .07, '#ffffff', AH_K, 1, 'center', w * .8);
        c.fillStyle = '#d6ac60';
        for (let j = -3; j <= 3; j++) { sfStarPath(c, x + w / 2 + j * w * .07, AH_H * .7 + Math.abs(j) * AH_H * .015, AH_H * .025, AH_K); c.fill(); }
    }
    function drawArrowhead(clock, s1, s2) {
        if (!ahCtx || activeStyle !== 'arrowhead') return;
        const c = ahCtx, [a, b] = wcTeams(), live = sfLive() && vCanvas;
        ensureVideo();
        c.fillStyle = '#000000'; c.fillRect(0, 0, 2048, 1024);
        if (live) {
            ahCapTeam(c, 0, AH_CAP, a, s1, -1); ahCapTeam(c, 2048 - AH_CAP, AH_CAP, b, s2, 1);
            wcPicture(c, AH_CAP, 0, 2048 - 2 * AH_CAP, AH_H, AH_K, clock, a, b, s1, s2);
        } else {
            ahCapIdle(c, 0, AH_CAP, -1); ahCapIdle(c, 2048 - AH_CAP, AH_CAP, 1);
            ahIdle(c, AH_CAP, 2048 - 2 * AH_CAP);
        }
        c.fillStyle = '#05060a'; c.fillRect(AH_CAP - 4, 0, 8, AH_H); c.fillRect(2048 - AH_CAP - 4, 0, 8, AH_H);
        rbPixels(c, 0, 0, 2048, AH_H, 64);
        ahTexture.needsUpdate = true;
    }


    // ---- NRG Stadium ('Houston Stadium' at the World Cup): the boards at both ends over the upper tier,
    // 277 x 52.5 ft, as on the photo of Germany - Curaçao there: the World Cup's panel at each end of the
    // board, the match as on television either side of the score in the middle, each team's half in its
    // colour like cloth with its flag (the gold curl) over its figure, a gold colon between; before the
    // kick-off HOUSTON in gold where the match goes. 2048 x 512: panel 175, match 557, score 584, match
    // 557, panel 175
    let nrCanvas = null, nrCtx = null, nrTexture = null;
    const NR_K = (2048 / 84.4) / (512 / 16), NR_E = 175, NR_T = 557, NR_S = 584;
    function nrEmblem(c, x, w) {
        const H = 512, k = NR_K;
        c.fillStyle = '#16278a'; c.fillRect(x, 0, w, H);
        c.save(); c.beginPath(); c.rect(x, 0, w, H); c.clip();
        for (let j = 0; j < 5; j++) { c.strokeStyle = '#d9b46e'; c.lineWidth = 7; c.beginPath(); c.moveTo(x - 10, H * (.78 + .05 * j)); c.quadraticCurveTo(x + w * .5, H * (.66 + .05 * j), x + w + 10, H * (.74 + .05 * j)); c.stroke(); }
        c.restore();
        for (let j = 0; j < 4; j++) { c.fillStyle = '#e6c36e'; sfStarPath(c, x + w * (.18 + .21 * j), H * (.7 - .03 * j), H * .03, k); c.fill(); }
        c.fillStyle = '#ffffff'; roundRect(c, x + w * .22, H * .1, w * .56, H * .34, H * .05); c.fill();
        sfType(c, '26', x + w / 2, H * .27, H * .2, '#16278a', k);
        sfType(c, 'FIFA', x + w / 2, H * .5, H * .07, '#ffffff', k);
        sfType(c, 'WORLD CUP 2026', x + w / 2, H * .59, H * .05, '#ffffff', k, 1, 'center', w * .86);
    }
    function nrScore(c, x, w, a, b, s1, s2) {
        const H = 512, k = NR_K, half = w / 2;
        [[a, x, s1], [b, x + half, s2]].forEach(([t, x0, sc]) => {
            c.fillStyle = t.color; c.fillRect(x0, 0, half, H);
            c.save(); c.beginPath(); c.rect(x0, 0, half, H); c.clip();
            for (const [u, al] of [[-.2, .08], [.35, .06], [.75, .07]]) {      // the cloth's soft folds
                const g = c.createLinearGradient(x0 + half * u, 0, x0 + half * (u + .35), H);
                g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(.5, `rgba(255,255,255,${al})`); g.addColorStop(1, 'rgba(0,0,0,0)');
                c.fillStyle = g; c.fillRect(x0, 0, half, H);
            }
            c.restore();
            sfCurlFlag(c, t, x0 + half * .53, H * .36, H * .13, k);
            sfType(c, String(sc), x0 + half / 2, H * .68, H * .26, sfInk(t.color), k);
        });
        const q = H * .055; c.fillStyle = SF_COLON;
        c.fillRect(x + half - q * k / 2, H * .62 - q / 2, q * k, q); c.fillRect(x + half - q * k / 2, H * .74 - q / 2, q * k, q);
    }
    function nrIdle(c, x, w) {
        const H = 512, k = NR_K;
        const g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#1a2c92'); g.addColorStop(1, '#0b1458');
        c.fillStyle = g; c.fillRect(x, 0, w, H);
        sfType(c, 'HOUSTON', x + w / 2, H * .44, H * .2, '#e6c36e', k, 1, 'center', w * .86);
        sfType(c, 'FIFA WORLD CUP 2026', x + w / 2, H * .68, H * .07, '#ffffff', k);
    }
    function drawNrg(clock, s1, s2) {
        if (!nrCtx || activeStyle !== 'nrg') return;
        const c = nrCtx, [a, b] = wcTeams(), live = sfLive() && vCanvas;
        ensureVideo();
        c.fillStyle = '#000000'; c.fillRect(0, 0, 2048, 512);
        nrEmblem(c, 0, NR_E); nrEmblem(c, 2048 - NR_E, NR_E);
        const t1 = NR_E, t2 = NR_E + NR_T + NR_S;
        if (live) { wcPicture(c, t1 + 4, 0, NR_T - 8, 512, NR_K, clock, a, b, s1, s2); wcPicture(c, t2 + 4, 0, NR_T - 8, 512, NR_K, clock, a, b, s1, s2); }
        else { nrIdle(c, t1 + 4, NR_T - 8); nrIdle(c, t2 + 4, NR_T - 8); }
        nrScore(c, NR_E + NR_T, NR_S, a, b, s1, s2);
        rbPixels(c, 0, 0, 2048, 512, 64);
        nrTexture.needsUpdate = true;
    }


    // ---- Lincoln Financial Field ('Philadelphia Stadium' at the World Cup): the boards at both ends
    // between the bowl and the mezzanine, 192 x 27 ft in the north and 160 x 27 ft in the south, as on
    // the photo of Côte d'Ivoire - Ecuador there: each team at an end of the board in its colour like
    // cloth, its flag (the gold curl) over its figure, the match as on television between them (before
    // it PHILADELPHIA). 2048 x 512: the north board in the top half, the south board in the bottom half,
    // each drawn at its own squeeze; the teams' panels 9.6 m wide (the photo)
    let lfCanvas = null, lfCtx = null, lfTexture = null;
    const LF_BOARDS = [[0, 58.5], [256, 48.8]], LF_H = 8.23, LF_PANEL = 9.6;
    function lfTeam(c, t, sc, x, y, w, h, k) {
        c.fillStyle = t.color; c.fillRect(x, y, w, h);
        c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip();
        for (const [u, al] of [[-.3, .09], [.25, .06], [.7, .08]]) {        // the cloth's soft folds
            const g = c.createLinearGradient(x + w * u, y, x + w * (u + .45), y + h);
            g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(.5, `rgba(255,255,255,${al})`); g.addColorStop(1, 'rgba(0,0,0,0)');
            c.fillStyle = g; c.fillRect(x, y, w, h);
        }
        c.restore();
        sfCurlFlag(c, t, x + w * .5, y + h * .25, h * .18, k);
        sfType(c, String(sc), x + w / 2, y + h * .67, h * .33, sfInk(t.color), k);
    }
    function lfIdle(c, x, y, w, h, k) {
        const g = c.createLinearGradient(0, y, 0, y + h); g.addColorStop(0, '#3a34aa'); g.addColorStop(1, '#151a70');
        c.fillStyle = g; c.fillRect(x, y, w, h);
        sfType(c, 'PHILADELPHIA', x + w / 2, y + h * .42, h * .24, '#ffffff', k, 1, 'center', w * .86);
        sfType(c, 'FIFA WORLD CUP 2026', x + w / 2, y + h * .72, h * .09, '#e6c36e', k);
    }
    function drawLincoln(clock, s1, s2) {
        if (!lfCtx || activeStyle !== 'lincoln') return;
        const c = lfCtx, [a, b] = wcTeams(), live = sfLive() && vCanvas;
        ensureVideo();
        c.fillStyle = '#000000'; c.fillRect(0, 0, 2048, 512);
        for (const [y, wm] of LF_BOARDS) {
            const h = 256, k = (2048 / wm) / (h / LF_H), pw = Math.round(LF_PANEL * 2048 / wm);
            lfTeam(c, a, s1, 0, y, pw, h, k); lfTeam(c, b, s2, 2048 - pw, y, pw, h, k);
            if (live) wcPicture(c, pw + 3, y, 2048 - 2 * pw - 6, h, k, clock, a, b, s1, s2);
            else lfIdle(c, pw + 3, y, 2048 - 2 * pw - 6, h, k);
        }
        rbPixels(c, 0, 0, 2048, 512, 64);
        lfTexture.needsUpdate = true;
    }


    // ---- BC Place ('BC Place Vancouver' at the World Cup): the four-sided board under the roof's hub,
    // as on the photos of Canada - Qatar and New Zealand - Belgium there: on its long sides (68 x 37.8
    // ft) the match as on television, before it the two teams side by side in their colours, each with
    // its flag (the gold curl) and its name three times; on its short sides (10 x 11.5 m) the match over
    // the World Cup's maroon panel with the 26 and Vancouver's gold squares. 2048 x 1024: the long sides
    // x 0-1366, the short sides x 1366-2048
    let bcCanvas = null, bcCtx = null, bcTexture = null;
    const BC_LW = 1366, BC_KL = (1366 / 20.7) / (1024 / 11.5), BC_KS = (682 / 10.0) / (1024 / 11.5);
    function bcSquares(c, x0, y0, w, h, n, flip) {
        c.fillStyle = '#d6b062';
        for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
            const r = Math.hypot(i - (flip ? n : 0), j - (flip ? 0 : n)) / n;
            if (r > .95 || r < .35 || ((i * 5 + j * 3) % 7) > 4) continue;
            const s = Math.min(w, h) / n * (.85 - r * .45);
            c.fillRect(x0 + i * w / n, y0 + j * h / n, s, s);
        }
    }
    function bcPanel(c, x, y, w, h, k) {
        c.fillStyle = '#6e2a26'; c.fillRect(x, y, w, h);
        bcSquares(c, x + w * .62, y + h * .04, w * .36, h * .5, 9, true);
        bcSquares(c, x + w * .02, y + h * .52, w * .3, h * .44, 8, false);
        c.fillStyle = '#ffffff'; roundRect(c, x + w * .36, y + h * .06, w * .28, h * .56, h * .06); c.fill();
        sfType(c, '2', x + w * .5, y + h * .21, h * .2, '#6e2a26', k);
        sfType(c, '6', x + w * .5, y + h * .46, h * .2, '#6e2a26', k);
        c.fillStyle = '#d6b062';                                            // the trophy in front of the figures
        c.beginPath(); c.ellipse(x + w * .5, y + h * .27, w * .036, h * .065, 0, 0, Math.PI * 2); c.fill();
        c.fillRect(x + w * .485, y + h * .32, w * .03, h * .12); c.fillRect(x + w * .465, y + h * .43, w * .07, h * .025);
        sfType(c, 'FIFA', x + w * .5, y + h * .57, h * .045, '#6e2a26', k);
        sfType(c, 'WORLD CUP', x + w * .5, y + h * .75, h * .085, '#ffffff', k);
        sfType(c, '2026', x + w * .5, y + h * .89, h * .1, '#ffffff', k);
    }
    function bcTeam(c, t, x, y, w, h, k, lines) {
        c.fillStyle = t.color; c.fillRect(x, y, w, h);
        c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip();
        for (const [u, al] of [[-.3, .1], [.2, .07], [.65, .09]]) {         // the flag's cloth
            const g = c.createLinearGradient(x + w * u, y, x + w * (u + .5), y + h);
            g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(.5, `rgba(255,255,255,${al})`); g.addColorStop(1, 'rgba(0,0,0,0)');
            c.fillStyle = g; c.fillRect(x, y, w, h);
        }
        c.restore();
        sfCurlFlag(c, t, x + w * .5, y + h * .24, h * .16, k);
        for (let j = 0; j < lines; j++) sfType(c, t.code || '', x + w * .5, y + h * (.52 + .15 * j), h * .11, sfInk(t.color), k);
    }
    function bcIdleShort(c, x, y, w, h, k) {
        c.fillStyle = '#4a1a17'; c.fillRect(x, y, w, h);
        sfType(c, 'VANCOUVER', x + w / 2, y + h * .5, h * .16, '#ffffff', k, 1, 'center', w * .9);
    }
    function drawBcPlace(clock, s1, s2) {
        if (!bcCtx || activeStyle !== 'bcplace') return;
        const c = bcCtx, [a, b] = wcTeams(), live = sfLive() && vCanvas;
        ensureVideo();
        c.fillStyle = '#000000'; c.fillRect(0, 0, 2048, 1024);
        if (live) wcPicture(c, 0, 0, BC_LW, 1024, BC_KL, clock, a, b, s1, s2);       // the long sides
        else { bcTeam(c, a, 0, 0, BC_LW / 2, 1024, BC_KL, 3); bcTeam(c, b, BC_LW / 2, 0, BC_LW / 2, 1024, BC_KL, 3); }
        const xs = BC_LW + 4, ws = 2048 - BC_LW - 8, hp = Math.round(1024 * .53);     // the short sides
        if (live) wcPicture(c, xs, 0, ws, hp, BC_KS, clock, a, b, s1, s2); else bcIdleShort(c, xs, 0, ws, hp, BC_KS);
        bcPanel(c, xs, hp + 24, ws, 1024 - hp - 24, BC_KS);
        rbPixels(c, 0, 0, 2048, 1024, 64);
        bcTexture.needsUpdate = true;
    }


    // ---- Mercedes-Benz Stadium ('Atlanta Stadium' at the World Cup): the Halo, the oval ring of LEDs
    // 18 m high round the roof's oculus, as on the photo of DR Congo - Uzbekistan there: the match in
    // the middle of each side, either side of it a panel of the World Cup's blue with a team's flag
    // (the gold curl) and its score, ATLANTA round the ends. 4096 x 512: half the ring (166 x 18 m),
    // from one end round a side (its middle at 2048) to the other, shown twice round it
    let mzCanvas = null, mzCtx = null, mzTexture = null;
    const MZ_K = (4096 / 166) / (512 / 18), MZ_TV = 790, MZ_P = 840;
    function mzBlue(c, x, w) {
        const H = 512, g = c.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#1f55d6'); g.addColorStop(1, '#0e2a8e');
        c.fillStyle = g; c.fillRect(x, 0, w, H);
        c.save(); c.beginPath(); c.rect(x, 0, w, H); c.clip();
        for (let j = 0; j < 9; j++) {                                  // the soft sweeps of lighter blue (the photo)
            c.strokeStyle = `rgba(120,170,255,${0.10 + 0.03 * (j % 3)})`; c.lineWidth = 14;
            c.beginPath(); c.moveTo(x - 40, H * (.1 + .1 * j)); c.bezierCurveTo(x + w * .3, H * (.0 + .1 * j), x + w * .6, H * (.4 + .07 * j), x + w + 40, H * (.15 + .09 * j)); c.stroke();
        }
        c.restore();
    }
    function mzTeam(c, x, w, t, sc) {
        const H = 512, k = MZ_K;
        mzBlue(c, x, w);
        sfCurlFlag(c, t, x + w * .36, H * .5, H * .42, k);
        sfType(c, String(sc), x + w * .76, H * .52, H * .46, '#ffffff', k);
    }
    function mzEnd(c, x, w) {
        const H = 512, k = MZ_K;
        mzBlue(c, x, w);
        for (let j = 0; j < 7; j++) { c.fillStyle = j % 2 ? '#ffffff' : '#e6c36e'; sfStarPath(c, x + w * (.12 + .12 * j), H * (.82 - .05 * Math.sin(j)), H * .04, k); c.fill(); }
        sfType(c, 'ATLANTA', x + w / 2, H * .38, H * .22, '#ffffff', k, 1, 'center', w * .8);
        sfType(c, 'FIFA WORLD CUP 2026', x + w / 2, H * .63, H * .09, '#e6c36e', k, 1, 'center', w * .8);
    }
    function drawMbs(clock, s1, s2) {
        if (!mzCtx || activeStyle !== 'mbs') return;
        const c = mzCtx, [a, b] = wcTeams(), H = 512, x0 = 2048 - MZ_TV / 2, xa = x0 - MZ_P, xb = x0 + MZ_TV;
        ensureVideo();
        c.fillStyle = '#000000'; c.fillRect(0, 0, 4096, H);
        if (sfLive() && vCanvas) wcPicture(c, x0, 0, MZ_TV, H, MZ_K, clock, a, b, s1, s2);
        else mzEnd(c, x0, MZ_TV);
        mzTeam(c, xa + 6, MZ_P - 12, a, s1); mzTeam(c, xb + 6, MZ_P - 12, b, s2);
        const ew = 4096 - (xb + MZ_P) + xa;                               // the end, wrapping from the far edge to the near one
        c.save(); c.translate(xb + MZ_P + 6, 0); mzEnd(c, 0, ew - 12); c.restore();
        c.save(); c.translate(xb + MZ_P + 6 - 4096, 0); mzEnd(c, 0, ew - 12); c.restore();
        rbPixels(c, 0, 0, 4096, H, 64);
        mzTexture.needsUpdate = true;
    }


    // ---- BMO Field ('Toronto Stadium' at the World Cup): the four corner screens of 2025 (15.25 x
    // 9.1 m), all showing the same, in Toronto's look of the World Cup as on the photo of Germany -
    // Ivory Coast there (FULL HOUSE 43,036): maroon with darker sweeps and white and gold dots,
    // the World Cup's letters in a pale lilac with a dark edge, a gold bar under the figures. In the
    // match the picture as on television over a maroon band with each team's flag and code and the
    // score in that look; before it the same as the photo's graphic: the teams, the score, TORONTO on
    // the gold bar. 1024 x 612 (the screen's 50 x 30 ft)
    let tzCanvas = null, tzCtx = null, tzTexture = null;
    const TZ_W = 1024, TZ_H = 612, TZ_K = (1024 / 15.25) / (612 / 9.1), TZ_INK = '#ebe6ff', TZ_EDGE = '#2a0710';
    function tzGround(c, x, y, w, h) {
        c.fillStyle = '#5c1526'; c.fillRect(x, y, w, h);
        c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip();
        c.fillStyle = '#4a0f1d'; c.beginPath(); c.ellipse(x + w * .18, y + h * 1.05, w * .42, h * .95, 0, 0, Math.PI * 2); c.fill();
        c.fillStyle = '#6a1a2e'; c.beginPath(); c.ellipse(x + w * .86, y - h * .1, w * .36, h * .8, 0, 0, Math.PI * 2); c.fill();
        c.restore();
    }
    function tzDots(c, x, y, w, h) {
        // the dots round the figures (the photo): white and gold, in an arc at each side
        for (const sd of [-1, 1]) for (let j = 0; j < 5; j++) {
            const a = (j - 2) * .32, cx = x + w / 2 + sd * w * (.40 + .03 * Math.cos(a * 2)), cy = y + h * (.52 + .32 * Math.sin(a));
            c.fillStyle = j % 2 ? '#e6c36e' : '#ffffff'; c.beginPath(); c.ellipse(cx, cy, h * .018 * TZ_K, h * .018, sd * .6, 0, Math.PI * 2); c.fill();
        }
    }
    function tzType(c, str, x, y, cap, maxW) {
        // the pale letters with their dark edge (drawn a little offset all round under them)
        for (const [dx, dy] of [[-1, 0], [1, 0], [0, -1], [0, 1], [-1, -1], [1, 1], [1, -1], [-1, 1]]) sfType(c, str, x + dx * cap * .045, y + dy * cap * .045, cap, TZ_EDGE, TZ_K, 1, 'center', maxW);
        sfType(c, str, x, y, cap, TZ_INK, TZ_K, 1, 'center', maxW);
    }
    function tzBar(c, x, y, w, h, label) {
        const g = c.createLinearGradient(0, y, 0, y + h); g.addColorStop(0, '#e9be78'); g.addColorStop(1, '#b98a4a');
        c.fillStyle = g; roundRect(c, x, y, w, h, h * .3); c.fill();
        tzType(c, label, x + w / 2, y + h / 2, h * .56, w * .9);
    }
    function tzScore(c, cx, cy, cap, s1, s2) {
        tzType(c, String(s1), cx - cap * .95 * TZ_K, cy, cap); tzType(c, String(s2), cx + cap * .95 * TZ_K, cy, cap);
        const dw = cap * .34 * TZ_K, dh = cap * .12;
        c.fillStyle = TZ_EDGE; c.fillRect(cx - dw / 2 - 3, cy - dh / 2 - 3, dw + 6, dh + 6); c.fillStyle = TZ_INK; c.fillRect(cx - dw / 2, cy - dh / 2, dw, dh);
    }
    function tzBand(c, y, h, a, b, s1, s2) {
        tzGround(c, 0, y, TZ_W, h);
        c.fillStyle = '#e6c36e'; c.fillRect(0, y, TZ_W, 4);
        sfCurlFlag(c, a, 92, y + h * .5, h * .46, TZ_K); sfCurlFlag(c, b, TZ_W - 92, y + h * .5, h * .46, TZ_K);
        tzType(c, a.code, 250, y + h * .5, h * .38); tzType(c, b.code, TZ_W - 250, y + h * .5, h * .38);
        tzScore(c, TZ_W / 2, y + h * .5, h * .56, s1, s2);
    }
    function tzGraphic(c, a, b, s1, s2) {
        tzGround(c, 0, 0, TZ_W, TZ_H);
        tzDots(c, 0, 0, TZ_W, TZ_H);
        sfCurlFlag(c, a, TZ_W * .2, TZ_H * .19, TZ_H * .13, TZ_K); sfCurlFlag(c, b, TZ_W * .8, TZ_H * .19, TZ_H * .13, TZ_K);
        tzType(c, a.code + '  ' + b.code, TZ_W / 2, TZ_H * .19, TZ_H * .11, TZ_W * .5);
        tzScore(c, TZ_W / 2, TZ_H * .5, TZ_H * .30, s1, s2);
        tzBar(c, TZ_W * .19, TZ_H * .73, TZ_W * .62, TZ_H * .12, 'TORONTO');
    }
    function drawToronto(clock, s1, s2) {
        if (!tzCtx || activeStyle !== 'bmo') return;
        const c = tzCtx, [a, b] = wcTeams();
        ensureVideo();
        c.fillStyle = '#000000'; c.fillRect(0, 0, TZ_W, TZ_H);
        if (sfLive() && vCanvas) {
            wcPicture(c, 0, 0, TZ_W, 456, TZ_K, clock, a, b, s1, s2);
            tzBand(c, 456, TZ_H - 456, a, b, s1, s2);
        } else tzGraphic(c, a, b, s1, s2);
        rbPixels(c, 0, 0, TZ_W, TZ_H, 64);
        tzTexture.needsUpdate = true;
    }


    // ---- Gillette Stadium ('Boston Stadium' at the World Cup): the two end screens, as on the photos of
    // England - Ghana there. The north's curved one (370 x 60 ft): the first team's flag (the gold
    // curl) on its colour with soft silver sweeps, the match as on television, the score strip (the
    // first team's colour over the second's, each with its flag and its figure in a rounded box), the
    // match again, the second team's flag; the south's (about 220 x 53 ft) the match and the strip.
    // Before the match Boston's look in their place: BOSTON in gold on the World Cup's blue with the
    // gold rings. 4096 x 1024: the north's rows 0-664 (113 x 18.3 m), the south's rows 664-1024 of
    // columns 0-1508 (67 x 16 m)
    let gxCanvas = null, gxCtx = null, gxTexture = null;
    const GX_K = (4096 / 113) / (664 / 18.3), GX_KS = (1508 / 67) / (360 / 16);
    const gxCol = (t) => lightness(t.color) > 0.8 ? '#d6d8e0' : t.color;   // white shown silver, as England's
    function gxSweeps(c, x, y, w, h) {
        c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip();
        for (let j = 0; j < 6; j++) {
            c.strokeStyle = `rgba(255,255,255,${0.10 + 0.04 * (j % 2)})`; c.lineWidth = h * .05;
            c.beginPath(); c.moveTo(x - w * .1, y + h * (.15 + .14 * j)); c.bezierCurveTo(x + w * .35, y + h * (.0 + .14 * j), x + w * .6, y + h * (.45 + .1 * j), x + w * 1.1, y + h * (.2 + .13 * j)); c.stroke();
        }
        c.restore();
    }
    function gxFlagPanel(c, x, y, w, h, t, k) {
        c.fillStyle = gxCol(t); c.fillRect(x, y, w, h);
        gxSweeps(c, x, y, w, h);
        sfCurlFlag(c, t, x + w / 2, y + h / 2, h * .34, k);
    }
    function gxStrip(c, x, y, w, h, a, b, s1, s2, k) {
        const half = h / 2;
        [[a, y, s1, true], [b, y + half, s2, false]].forEach(([t, y0, sc, top]) => {
            c.fillStyle = gxCol(t); c.fillRect(x, y0, w, half);
            gxSweeps(c, x, y0, w, half);
            sfCurlFlag(c, t, x + w / 2, top ? y0 + half * .24 : y0 + half * .76, half * .16, k);
            const light = lightness(gxCol(t)) > 0.62, bw = half * .36 * k, bh = half * .36, by = top ? y0 + half * .64 : y0 + half * .36;
            c.fillStyle = light ? '#1b2c74' : '#ffffff'; roundRect(c, x + w / 2 - bw / 2, by - bh / 2, bw, bh, bh * .22); c.fill();
            sfType(c, String(sc), x + w / 2, by, bh * .62, light ? '#ffffff' : t.color, k);
        });
    }
    function gxIdle(c, x, y, w, h, k) {
        const g = c.createLinearGradient(0, y, 0, y + h); g.addColorStop(0, '#2446c4'); g.addColorStop(1, '#101f78');
        c.fillStyle = g; c.fillRect(x, y, w, h);
        c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip();
        for (const [cx, r] of [[x + w * .1, h * .8], [x + w * .9, h * .7]]) for (let j = 0; j < 4; j++) {
            c.strokeStyle = j % 2 ? '#c9a05a' : '#efcf92'; c.lineWidth = h * .025;
            c.beginPath(); c.ellipse(cx, y + h * .55, r * (1 - .2 * j) * k, r * (1 - .2 * j), 0, 0, Math.PI * 2); c.stroke();
        }
        c.restore();
        sfType(c, 'BOSTON', x + w / 2, y + h * .42, h * .22, '#efcf92', k, 1, 'center', w * .7);
        sfType(c, 'FIFA WORLD CUP 2026', x + w / 2, y + h * .68, h * .08, '#ffffff', k, 1, 'center', w * .7);
    }
    function drawGillette(clock, s1, s2) {
        if (!gxCtx || activeStyle !== 'gillette') return;
        const c = gxCtx, [a, b] = wcTeams(), live = sfLive() && vCanvas, H = 664, P = 584, TV = 1208, ST = 512;
        ensureVideo();
        c.fillStyle = '#000000'; c.fillRect(0, 0, 4096, 1024);
        gxFlagPanel(c, 0, 0, P, H, a, GX_K); gxFlagPanel(c, 4096 - P, 0, P, H, b, GX_K);
        for (const x of [P, P + TV + ST]) {
            if (live) wcPicture(c, x + 4, 0, TV - 8, H, GX_K, clock, a, b, s1, s2);
            else gxIdle(c, x + 4, 0, TV - 8, H, GX_K);
        }
        gxStrip(c, P + TV, 0, ST, H, a, b, s1, s2, GX_K);
        // the south's: the match and the strip
        if (live) wcPicture(c, 0, H, 1204, 360, GX_KS, clock, a, b, s1, s2);
        else gxIdle(c, 0, H, 1204, 360, GX_KS);
        gxStrip(c, 1208, H, 300, 360, a, b, s1, s2, GX_KS);
        rbPixels(c, 0, 0, 4096, 1024, 64);
        gxTexture.needsUpdate = true;
    }

    // ---- Spotify Camp Nou: the 360-degree LED screens round the bowl (the first
    // on the front of the second tier since August 2026, the second between the
    // rings of boxes), as on the photos of the matches there: black, the boards'
    // white lettering all round, and in the middle of each long side the score
    // twice, side by side, the stadium's name between: a dark panel and a blue
    // one, each with both crests, both names, the scores and the clock. 4096 x 64
    // for 120 m: the score panel on its first 1708 px (centred on the halfway line
    // in the model), the boards on the rest, repeated round the ring.
    let cnCanvas = null, cnCtx = null, cnTexture = null;
    const CNW = 4096, CNH = 64, CN_SCORE = 1978, CN_BLUE = '#004d98', CN_GRANA = '#a50044', CN_GOLD = '#edbb00';
    function drawCampNou(clock, s1, s2) {
        const c = cnCtx;
        if (!c) return;
        c.fillStyle = '#040406'; c.fillRect(0, 0, CNW, CNH);
        c.textBaseline = 'middle';
        const text = (str, x, y, size, align = 'left', color = '#ffffff', maxW = 1e4, weight = 700) => {
            c.font = `${weight} ${size}px ${B_FONT}`; c.textAlign = align;
            const w = c.measureText(str).width;
            if (w > maxW) c.font = `${weight} ${Math.floor(size * maxW / w)}px ${B_FONT}`;
            c.fillStyle = color; c.fillText(str, x, y);
        };
        const mid = CNH / 2 + 2;
        // as on the photo of Barça - Oviedo (img/1.png): a red badge, the home half
        // royal blue (crest, FC BARCELONA, its score), the clock where blue runs into
        // red, the away half red (its score, REAL MADRID, crest); between the two
        // panels SPOTIFY CAMP NOU with its round mark on black
        const badge = (x) => {
            c.fillStyle = '#c8102e'; c.fillRect(x, 3, 70, CNH - 6);
            text('★', x + 35, mid, 34, 'center', CN_GOLD);
        };
        const panel = (x) => {
            const W = 780;
            const g = c.createLinearGradient(x, 0, x + W, 0);
            g.addColorStop(0, '#1d2f9e'); g.addColorStop(0.40, '#2440c4'); g.addColorStop(0.50, '#5a2a8a'); g.addColorStop(0.60, '#c41230'); g.addColorStop(1, '#b0102a');
            c.fillStyle = g; c.fillRect(x, 3, W, CNH - 6);
            crestAt(c, fcbLogo, x + 30, mid - 1, 40, 52);
            text('FC BARCELONA', x + 58, mid, 50, 'left', '#ffffff', 220, 600);
            text(String(s1), x + 318, mid, 54, 'center', '#ffffff', 60, 600);
            text(clock, x + 390, mid, 46, 'center', '#ffffff', 100, 500);
            text(String(s2), x + 462, mid, 54, 'center', '#ffffff', 60, 600);
            text('REAL MADRID', x + 498, mid, 50, 'left', '#ffffff', 220, 600);
            crestAt(c, rmLogo, x + W - 28, mid - 1, 40, 52);
        };
        const spotifyMark = (cx, cy, r) => {                 // a white disc, three dark arcs
            c.fillStyle = '#ffffff'; c.beginPath(); c.arc(cx, cy, r, 0, Math.PI * 2); c.fill();
            c.strokeStyle = '#040406'; c.lineCap = 'round';
            [[0.66, 1.05, 0.22, 0.64], [0.86, 0.90, 0.185, 0.55], [1.08, 0.80, 0.155, 0.46]].forEach(([dy, R, t, hw]) => {
                const a = Math.asin(hw / R);
                c.lineWidth = t * r; c.beginPath(); c.arc(cx, cy + dy * r, R * r, -Math.PI / 2 - a, -Math.PI / 2 + a); c.stroke();
            });
        };
        badge(0);
        panel(74);
        spotifyMark(892, mid - 1, 15);
        text('SPOTIFY CAMP NOU', 914, mid, 36, 'left', '#ffffff', 200, 600);
        panel(1124);
        badge(CN_SCORE - 72);
        // the boards: white lettering on black, as the sponsors' are on the photos
        const words = ['★ MÉS QUE UN CLUB', '★ FC BARCELONA', '★ VISCA EL BARÇA', '★ MÉS QUE UN CLUB', '★ FORÇA BARÇA', '★ FC BARCELONA'];
        const bw = (CNW - CN_SCORE) / words.length;
        words.forEach((wd, k) => {
            const x = CN_SCORE + k * bw;
            text(wd, x + bw / 2, mid, 38, 'center', '#f4f4f6', bw - 60);
            c.fillStyle = '#16161c'; c.fillRect(x, 6, 2, CNH - 12);
        });
        cnTexture.needsUpdate = true;
    }

    // ---- Estadio Atanasio Girardot: the wide screen on its mast behind the Gol
    // Norte (photos 2025), the clásico paisa: Nacional's crest and green on the
    // left, Medellín's red and blue on the right, the score big between them and
    // the clock under it; the stadium's name along the top. 1024 x 384.
    let agCanvas = null, agCtx = null, agTexture = null, agNacional = null, agLoading = false;
    const AGW = 1024, AGH = 384;
    const coCrest = {};                                  // the Colombian clubs' crests (media/hud)
    function loadAtanasio() {
        if (agLoading) return; agLoading = true;
        [['nacional', 'nacional'], ['dim', 'dim'], ['america', 'america'], ['cali', 'deportivocali']].forEach(([k, f]) => {
            const im = new Image(); im.onload = () => { coCrest[k] = im; if (k === 'nacional') agNacional = im; last = ''; redraw(); }; im.src = 'media/hud/' + f + '.png?v=2';
        });
    }
    function drawAtanasio(clock, s1, s2) {
        const c = agCtx;
        if (!c) return;
        c.fillStyle = '#04070a'; c.fillRect(0, 0, AGW, AGH);
        c.textBaseline = 'middle'; c.textAlign = 'center';
        const text = (str, x, y, size, color = '#ffffff', maxW = 1e4, weight = 700) => {
            c.font = `${weight} ${size}px ${B_FONT}`;
            const w = c.measureText(str).width;
            if (w > maxW) c.font = `${weight} ${Math.floor(size * maxW / w)}px ${B_FONT}`;
            c.fillStyle = color; c.fillText(str, x, y);
        };
        // the band along the top
        c.fillStyle = '#0b3d23'; c.fillRect(0, 0, AGW, 58);
        text('ESTADIO ATANASIO GIRARDOT', AGW / 2, 31, 40, '#ffffff', 900, 600);
        // the two halves: Nacional's green, Medellín's red into blue
        let g = c.createLinearGradient(0, 0, 420, 0); g.addColorStop(0, '#00863a'); g.addColorStop(1, '#00552a');
        c.fillStyle = g; c.fillRect(0, 66, 420, AGH - 66);
        g = c.createLinearGradient(AGW - 420, 0, AGW, 0); g.addColorStop(0, '#1d3c96'); g.addColorStop(1, '#c8102e');
        c.fillStyle = g; c.fillRect(AGW - 420, 66, 420, AGH - 66);
        crestAt(c, agNacional, 110, 200, 140, 200);
        text('NACIONAL', 300, 200, 64, '#ffffff', 220);
        crestAt(c, coCrest.dim, AGW - 110, 200, 170, 190);
        text('MEDELLÍN', AGW - 300, 200, 64, '#ffffff', 220);
        // the score and the clock between them
        c.fillStyle = '#ffffff'; c.fillRect(436, 92, 72, 150); c.fillRect(516, 92, 72, 150);
        text(String(s1), 472, 170, 130, '#04070a', 70, 800);
        text(String(s2), 552, 170, 130, '#04070a', 70, 800);
        c.fillStyle = '#0b3d23'; c.fillRect(436, 262, 152, 76);
        text(clock, 512, 302, 56, '#ffffff', 140, 600);
        agTexture.needsUpdate = true;
    }

    // ---- Estadio Olímpico Pascual Guerrero: the screen hung under the arches at the
    // north end (photos), the clásico vallecaucano: América's red on the left,
    // Deportivo Cali's green on the right, the score big between them, the clock
    // under it. 1024 x 512.
    let pgCanvas = null, pgCtx = null, pgTexture = null;
    const PGW = 1024, PGH = 512;
    function drawPascual(clock, s1, s2) {
        const c = pgCtx;
        if (!c) return;
        c.fillStyle = '#05060a'; c.fillRect(0, 0, PGW, PGH);
        c.textBaseline = 'middle'; c.textAlign = 'center';
        const text = (str, x, y, size, color = '#ffffff', maxW = 1e4, weight = 700) => {
            c.font = `${weight} ${size}px ${B_FONT}`;
            const w = c.measureText(str).width;
            if (w > maxW) c.font = `${weight} ${Math.floor(size * maxW / w)}px ${B_FONT}`;
            c.fillStyle = color; c.fillText(str, x, y);
        };
        c.fillStyle = '#b5121b'; c.fillRect(0, 0, PGW / 2 - 4, 150);
        c.fillStyle = '#0a7a3a'; c.fillRect(PGW / 2 + 4, 0, PGW / 2 - 4, 150);
        // the clubs' roundels: América's red with a white star, Cali's green and white
        crestAt(c, coCrest.america, 190, 300, 150, 190); crestAt(c, coCrest.cali, PGW - 190, 300, 170, 190);
        text('AMÉRICA', PGW / 4, 78, 80, '#ffffff', 440);
        text('DEPORTIVO CALI', PGW * 3 / 4, 78, 66, '#ffffff', 440);
        // the crests out to the sides, the score between them
        c.fillStyle = '#ffffff'; c.fillRect(PGW / 2 - 150, 210, 140, 180); c.fillRect(PGW / 2 + 10, 210, 140, 180);
        text(String(s1), PGW / 2 - 80, 304, 170, '#05060a', 130, 800);
        text(String(s2), PGW / 2 + 80, 304, 170, '#05060a', 130, 800);
        c.fillStyle = '#16161e'; c.fillRect(PGW / 2 - 150, 420, 300, 76);
        text(clock, PGW / 2, 459, 62, '#ffffff', 270, 600);
        pgTexture.needsUpdate = true;
    }

    // ---- Estadio Deportivo Cali (Palmira): the white-framed screen on the north
    // end's top (photos), the clásico vallecaucano the other way round: Deportivo
    // Cali's green on the left, América's red on the right. 1024 x 512.
    let dcCanvas = null, dcCtx = null, dcTexture = null;
    const DCW = 1024, DCH = 512;
    function drawPalmaseca(clock, s1, s2) {
        const c = dcCtx;
        if (!c) return;
        c.fillStyle = '#eef2ee'; c.fillRect(0, 0, DCW, DCH);
        c.fillStyle = '#05080a'; c.fillRect(14, 14, DCW - 28, DCH - 28);
        c.textBaseline = 'middle'; c.textAlign = 'center';
        const text = (str, x, y, size, color = '#ffffff', maxW = 1e4, weight = 700) => {
            c.font = `${weight} ${size}px ${B_FONT}`;
            const w = c.measureText(str).width;
            if (w > maxW) c.font = `${weight} ${Math.floor(size * maxW / w)}px ${B_FONT}`;
            c.fillStyle = color; c.fillText(str, x, y);
        };
        c.fillStyle = '#0a7a3a'; c.fillRect(14, 14, DCW / 2 - 18, 140);
        c.fillStyle = '#b5121b'; c.fillRect(DCW / 2 + 4, 14, DCW / 2 - 18, 140);
        text('DEPORTIVO CALI', DCW / 4, 86, 66, '#ffffff', 440);
        text('AMÉRICA', DCW * 3 / 4, 86, 80, '#ffffff', 440);
        crestAt(c, coCrest.cali, 190, 300, 170, 190); crestAt(c, coCrest.america, DCW - 190, 300, 150, 190);
        c.fillStyle = '#ffffff'; c.fillRect(DCW / 2 - 150, 210, 140, 180); c.fillRect(DCW / 2 + 10, 210, 140, 180);
        text(String(s1), DCW / 2 - 80, 304, 170, '#05060a', 130, 800);
        text(String(s2), DCW / 2 + 80, 304, 170, '#05060a', 130, 800);
        c.fillStyle = '#0a7a3a'; c.fillRect(DCW / 2 - 150, 410, 300, 74);
        text(clock, DCW / 2, 448, 60, '#ffffff', 270, 600);
        dcTexture.needsUpdate = true;
    }

    // ---- ADO Den Haag's stadium (Forepark): the two screens under the roof in the
    // corners: the club's green with a yellow edge, the crest (media/hud/ado.png)
    // and ADO DEN HAAG on the left, the visitors on the right, the score between
    // them, the clock under it. 1024 x 576.
    let adoCanvas = null, adoCtx = null, adoTexture = null, adoCrest = null, adoLoading = false;
    const ADW = 1024, ADH = 576;
    function loadAdo() {
        if (adoLoading) return; adoLoading = true;
        const im = new Image(); im.onload = () => { adoCrest = im; last = ''; redraw(); }; im.src = 'media/hud/ado.png';
    }
    function drawAdo(clock, s1, s2) {
        const c = adoCtx;
        if (!c) return;
        c.fillStyle = '#f2d21e'; c.fillRect(0, 0, ADW, ADH);
        c.fillStyle = '#04361f'; c.fillRect(12, 12, ADW - 24, ADH - 24);
        c.fillStyle = '#00683a'; c.fillRect(12, 12, ADW - 24, 120);
        c.textBaseline = 'middle'; c.textAlign = 'center';
        const text = (str, x, y, size, color = '#ffffff', maxW = 1e4, weight = 700) => {
            c.font = `${weight} ${size}px ${B_FONT}`;
            const w = c.measureText(str).width;
            if (w > maxW) c.font = `${weight} ${Math.floor(size * maxW / w)}px ${B_FONT}`;
            c.fillStyle = color; c.fillText(str, x, y);
        };
        text('ADO DEN HAAG', ADW / 4 + 10, 76, 72, '#f2d21e', 430);
        text('GASTEN', ADW * 3 / 4 - 10, 76, 72, '#ffffff', 430);
        crestAt(c, adoCrest, 180, 330, 220, 250);
        // the visitors: a plain white shield
        c.fillStyle = '#e8ece8'; c.beginPath(); c.moveTo(ADW - 270, 230); c.lineTo(ADW - 90, 230); c.lineTo(ADW - 90, 350);
        c.quadraticCurveTo(ADW - 100, 420, ADW - 180, 446); c.quadraticCurveTo(ADW - 260, 420, ADW - 270, 350); c.closePath(); c.fill();
        c.fillStyle = '#ffffff'; c.fillRect(ADW / 2 - 170, 190, 160, 220); c.fillRect(ADW / 2 + 10, 190, 160, 220);
        text(String(s1), ADW / 2 - 90, 306, 200, '#04361f', 150, 800);
        text(String(s2), ADW / 2 + 90, 306, 200, '#04361f', 150, 800);
        c.fillStyle = '#f2d21e'; c.fillRect(ADW / 2 - 170, 440, 340, 90);
        text(clock, ADW / 2, 487, 72, '#04361f', 300, 700);
        adoTexture.needsUpdate = true;
    }

    // ---- Allianz Arena: the two video walls under the roof over the goals (each 18.9 x 10.6 m,
    // 16:9), as on the photo of FC Bayern - Leverkusen in 2017, the day they were first used: the
    // wall FC Bayern's red; top left the club's crest, the score and the visitors' badge in a row;
    // bottom left the clock in white. The rest is the picture: during the match the television
    // picture under a red edge on the left, before it the red wall with the crest large and
    // MIA SAN MIA. 1024 x 576.
    let alCanvas = null, alCtx = null, alTexture = null, alCrest = null, alLoading = false;
    const ALW = 1024, ALH = 576;
    function loadAllianz() {
        if (alLoading) return; alLoading = true;
        const im = new Image(); im.onload = () => { alCrest = im; last = ''; redraw(); drawAllianz(current.clock, current.s1, current.s2); }; im.src = 'media/hud/bayern.png';
    }
    function drawAllianz(clock, s1, s2) {
        const c = alCtx;
        if (!c || activeStyle !== 'allianz') return;
        ensureVideo();
        const live = sfLive() && vCanvas;
        const wall = c.createLinearGradient(0, 0, ALW, ALH);
        wall.addColorStop(0, '#e30a30'); wall.addColorStop(0.55, '#c40025'); wall.addColorStop(1, '#84001a');
        c.fillStyle = wall; c.fillRect(0, 0, ALW, ALH);
        c.textBaseline = 'middle';
        if (live) {
            c.drawImage(vCanvas, 0, 0, ALW, ALH);
            const edge = c.createLinearGradient(0, 0, 400, 0);           // the wall's red runs into the picture from the left
            edge.addColorStop(0, 'rgba(196,0,37,0.96)'); edge.addColorStop(0.5, 'rgba(196,0,37,0.82)'); edge.addColorStop(1, 'rgba(196,0,37,0)');
            c.fillStyle = edge; c.fillRect(0, 0, 400, ALH);
        } else {
            c.save(); c.globalAlpha = 0.10; c.fillStyle = '#ffffff';     // the slanted bands of the club's look
            for (let k = 0; k < 9; k++) { c.beginPath(); c.moveTo(380 + k * 130, 0); c.lineTo(440 + k * 130, 0); c.lineTo(240 + k * 130, ALH); c.lineTo(180 + k * 130, ALH); c.closePath(); c.fill(); }
            c.restore();
            crestAt(c, alCrest, 730, 262, 330, 330);
            c.fillStyle = '#ffffff'; c.textAlign = 'center'; c.font = `800 74px ${B_FONT}`;
            c.fillText('MIA SAN MIA', 730, 492);
        }
        // top left: the crest, the score, the visitors
        const away = wkTeams()[1], cy = 92;
        crestAt(c, alCrest, 86, cy, 112, 112);
        c.fillStyle = '#ffffff'; c.textAlign = 'center'; c.font = `800 92px ${B_FONT}`;
        c.fillText(`${s1}:${s2}`, 224, cy + 4);
        c.fillStyle = '#ffffff'; c.beginPath(); c.arc(362, cy, 56, 0, Math.PI * 2); c.fill();
        c.fillStyle = away.color; c.beginPath(); c.arc(362, cy, 50, 0, Math.PI * 2); c.fill();
        const n = parseInt(String(away.color).replace('#', ''), 16), lum = (0.299 * (n >> 16 & 255) + 0.587 * (n >> 8 & 255) + 0.114 * (n & 255)) / 255;
        c.fillStyle = lum > 0.62 ? '#1a1a1a' : '#ffffff'; c.font = `800 44px ${B_FONT}`;
        c.fillText(String(away.code).slice(0, 3), 362, cy + 3, 88);
        // bottom left: the clock
        c.fillStyle = '#ffffff'; c.textAlign = 'left'; c.font = `800 96px ${B_FONT}`;
        c.fillText(clock, 34, ALH - 70);
        alTexture.needsUpdate = true;
    }

    // a team's badge where there is no crest: a white-rimmed disc in its colour with its code
    function teamDisc(c, team, x, y, r, size) {
        c.fillStyle = '#ffffff'; c.beginPath(); c.arc(x, y, r, 0, Math.PI * 2); c.fill();
        c.fillStyle = team.color; c.beginPath(); c.arc(x, y, r * 0.89, 0, Math.PI * 2); c.fill();
        const n = parseInt(String(team.color).replace('#', ''), 16), lum = (0.299 * (n >> 16 & 255) + 0.587 * (n >> 8 & 255) + 0.114 * (n & 255)) / 255;
        c.fillStyle = lum > 0.62 ? '#1a1a1a' : '#ffffff'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = `800 ${size}px ${B_FONT}`;
        c.fillText(String(team.code).slice(0, 3), x, y + 2, r * 1.6);
    }
    function pill(c, x, y, w, h) {
        const r = h / 2;
        c.beginPath(); c.moveTo(x + r, y); c.lineTo(x + w - r, y); c.arc(x + w - r, y + r, r, -Math.PI / 2, Math.PI / 2); c.lineTo(x + r, y + h); c.arc(x + r, y + r, r, Math.PI / 2, Math.PI * 1.5); c.closePath();
    }

    // ---- Maracanã: the four screens under the roof over the corners (each 13.2 x 7.4 m, 98 m2),
    // as on the photos of Flamengo - Barcelona SC, September 2021: the whole screen is the
    // picture; top middle a dark bar with the score (0 X 0) between both badges; bottom right
    // the clock in its own bar; bottom left a small white mark. Before the match the stadium's
    // mark on white. 1024 x 576.
    let maCanvas = null, maCtx = null, maTexture = null, maLogo = null, maLogoW = null, maLoading = false;
    const MAW = 1024, MAH = 576;
    function loadMaracana() {
        if (maLoading) return; maLoading = true;
        const im = new Image();
        im.onload = () => {
            maLogo = im;
            maLogoW = document.createElement('canvas'); maLogoW.width = im.width; maLogoW.height = im.height;      // the same mark in white, for over the picture
            const g = maLogoW.getContext('2d'); g.drawImage(im, 0, 0); g.globalCompositeOperation = 'source-in'; g.fillStyle = '#ffffff'; g.fillRect(0, 0, im.width, im.height);
            last = ''; redraw(); drawMaracana(current.clock, current.s1, current.s2);
        };
        im.src = 'media/hud/maracana.png';
    }
    function drawMaracana(clock, s1, s2) {
        const c = maCtx;
        if (!c || activeStyle !== 'maracana') return;
        ensureVideo();
        const live = sfLive() && vCanvas;
        c.textBaseline = 'middle';
        if (live) {
            c.drawImage(vCanvas, 0, 0, MAW, MAH);
            if (maLogoW) { c.save(); c.globalAlpha = 0.92; crestAt(c, maLogoW, 104, MAH - 62, 150, 150); c.restore(); }
        } else {
            c.fillStyle = '#f3f4f6'; c.fillRect(0, 0, MAW, MAH);
            crestAt(c, maLogo, MAW / 2 + 4, MAH / 2 + 30, 640, 640);
        }
        // top middle: badge, score, badge
        const [home, away] = wkTeams(), cy = 62;
        c.fillStyle = 'rgba(38,10,16,0.90)'; pill(c, MAW / 2 - 150, cy - 36, 300, 72); c.fill();
        c.fillStyle = '#ffffff'; c.textAlign = 'center'; c.font = `800 62px ${B_FONT}`;
        c.fillText(`${s1} X ${s2}`, MAW / 2, cy + 3);
        teamDisc(c, home, MAW / 2 - 150, cy, 42, 34); teamDisc(c, away, MAW / 2 + 150, cy, 42, 34);
        // bottom right: the clock
        c.fillStyle = 'rgba(38,10,16,0.90)'; pill(c, MAW - 226, MAH - 96, 190, 62); c.fill();
        c.fillStyle = '#ffffff'; c.textAlign = 'center'; c.font = `800 50px ${B_FONT}`;
        c.fillText(clock, MAW - 131, MAH - 63);
        maTexture.needsUpdate = true;
    }

    // ---- Mâs Monumental: the screen on the Sívori end (25.6 x 14.4 m, 16:9, new in November
    // 2024), laid out as River's board on the photos of 2023 and 2024: the left of it the club's
    // red panel, the clock big on top, under it the two crests side by side and the score under
    // them; the rest the picture. Before the match the crest on the white shirt with its red
    // band. 1024 x 576.
    let rvCanvas = null, rvCtx = null, rvTexture = null, rvCrest = null, rvLoading = false;
    const RVW = 1024, RVH = 576, RVP = 300;
    function loadRiver() {
        if (rvLoading) return; rvLoading = true;
        const im = new Image(); im.onload = () => { rvCrest = im; last = ''; redraw(); drawRiver(current.clock, current.s1, current.s2); }; im.src = 'media/hud/river.png';
    }
    function drawRiver(clock, s1, s2) {
        const c = rvCtx;
        if (!c || activeStyle !== 'river') return;
        ensureVideo();
        const live = sfLive() && vCanvas;
        c.textBaseline = 'middle';
        if (live) {
            const sw = VH * (RVW - RVP) / RVH;                              // the middle of the picture, as high as the screen
            c.drawImage(vCanvas, (VW - sw) / 2, 0, sw, VH, RVP, 0, RVW - RVP, RVH);
        } else {
            c.fillStyle = '#f5f5f2'; c.fillRect(RVP, 0, RVW - RVP, RVH);
            c.fillStyle = '#e2132c';                                       // the band of the shirt, from the right shoulder down
            c.beginPath(); c.moveTo(RVW - 250, 0); c.lineTo(RVW - 40, 0); c.lineTo(RVP + 250, RVH); c.lineTo(RVP + 40, RVH); c.closePath(); c.fill();
            crestAt(c, rvCrest, RVP + (RVW - RVP) / 2, RVH / 2, 380, 380);
        }
        const red = c.createLinearGradient(0, 0, 0, RVH);
        red.addColorStop(0, '#e2132c'); red.addColorStop(1, '#b30d22');
        c.fillStyle = red; c.fillRect(0, 0, RVP, RVH);
        c.fillStyle = '#8f0a1b'; c.fillRect(RVP - 4, 0, 4, RVH);
        // the clock on top
        c.fillStyle = '#ffffff'; c.textAlign = 'center'; c.font = `800 108px ${B_FONT}`;
        c.fillText(clock, RVP / 2, 86, RVP - 36);
        c.fillStyle = 'rgba(255,255,255,0.85)'; c.fillRect(34, 158, RVP - 68, 4);
        // the two crests, the score under them
        const away = wkTeams()[1];
        crestAt(c, rvCrest, 82, 262, 124, 124);
        teamDisc(c, away, 218, 262, 54, 42);
        c.fillStyle = '#ffffff'; c.textAlign = 'center'; c.font = `800 150px ${B_FONT}`;
        c.fillText(String(s1), 82, 420); c.fillText(String(s2), 218, 420);
        c.fillRect(138, 412, 24, 8);
        c.fillStyle = 'rgba(255,255,255,0.92)'; c.font = `800 30px ${B_FONT}`;
        c.fillText('RIVER PLATE', RVP / 2, RVH - 38);
        rvTexture.needsUpdate = true;
    }

    // ---- the club boards: Tottenham Hotspur Stadium's corner screens as on the photos of
    // November 2021 (a dark panel on the left: the clock, both badges side by side, the
    // score under them; the rest the picture), and the same board in their own colours for
    // Stamford Bridge, San Siro, Galgenwaard, the Juventus stadium, Stayen and the Euroborg. A home crest is used when media/hud/<mark>
    // exists; without it both teams get a disc with their code. 1024 x 576.
    const CLUBS = {
        spurs: { panel: '#0b1030', edge: '#1c2a6a', idle: '#0b1030', ink: '#ffffff', words: 'TO DARE IS TO DO', mark: 'media/hud/spurs.png' },
        stamford: { panel: '#0a2a9a', edge: '#061c6e', idle: '#0a2a9a', ink: '#ffffff', words: 'THE PRIDE OF LONDON', crest: true, mark: 'media/hud/chelsea.png' },
        sansiro: { panel: '#101216', edge: '#c8102e', idle: '#101216', ink: '#ffffff', words: 'SAN SIRO', mark: 'media/hud/sansiro.png' },
        juventus: { panel: '#0c0c0e', edge: '#f2f2ee', idle: '#0c0c0e', ink: '#ffffff', words: 'FINO ALLA FINE', crest: true, mark: 'media/hud/juventus.png' },
        stayen: { panel: '#14328c', edge: '#f6d01e', idle: '#f6d01e', ink: '#ffffff', idleInk: '#14328c', words: 'STVV', crest: true, mark: 'media/hud/stvv.png' },
        euroborg: { panel: '#0f7a3e', edge: '#0a5a2c', idle: '#0f7a3e', ink: '#ffffff', words: 'TROTS VAN HET NOORDEN', crest: true, mark: 'media/hud/groningen.png' },
        galgenwaard: { panel: '#c8141f', edge: '#8e0c14', idle: '#c8141f', ink: '#ffffff', words: 'FC UTRECHT', crest: true, mark: 'media/hud/utrecht.png' },
        dortmund: { panel: '#0e0e10', edge: '#fde100', idle: '#fde100', ink: '#fde100', idleInk: '#0e0e10', words: 'ECHTE LIEBE', crest: true, mark: 'media/hud/dortmund.png' },
        luz: { panel: '#c8101e', edge: '#8e0a14', idle: '#c8101e', ink: '#ffffff', words: 'E PLURIBUS UNUM', crest: true, mark: 'media/hud/benfica.png' },
        // wide: a board four times as wide as it is high (30 x 7.5 m behind each end): the middle band of the canvas, the score left, the picture, the club's words right
        corinthians: { panel: '#0c0c0e', edge: '#f2f2ee', idle: '#0c0c0e', ink: '#ffffff', words: 'CORINTHIANS', side: 'FIEL TORCIDA', wide: true, crest: true, mark: 'media/hud/corinthians.png' },
    };
    let clCanvas = null, clCtx = null, clTexture = null;
    const clMarks = {}, CLW = 1024, CLH = 576, CLP = 300, CLB = 256;
    function loadClub(style) {
        if (style in clMarks) return; clMarks[style] = null;
        const im = new Image(); im.onload = () => { clMarks[style] = im; last = ''; redraw(); drawClub(current.clock, current.s1, current.s2); }; im.onerror = () => {}; im.src = CLUBS[style].mark;
    }
    function drawClub(clock, s1, s2) {
        const c = clCtx, k = CLUBS[activeStyle];
        if (!c || !k) return;
        ensureVideo();
        const live = sfLive() && vCanvas, mark = clMarks[activeStyle];
        c.textBaseline = 'middle';
        if (k.wide) {
            const y0 = (CLH - CLB) / 2, pw = 250, mw = CLW - 2 * pw, [home, away] = wkTeams();
            if (live) { const sh = VW * CLB / mw; c.drawImage(vCanvas, 0, (VH - sh) / 2, VW, sh, pw, y0, mw, CLB); }
            else {
                c.fillStyle = k.idle; c.fillRect(pw, y0, mw, CLB);
                if (mark) crestAt(c, mark, CLW / 2, y0 + CLB / 2, 190, 190);
                else { c.fillStyle = k.idleInk || k.ink; c.textAlign = 'center'; c.font = `800 72px ${B_FONT}`; c.fillText(k.words, CLW / 2, y0 + CLB / 2, mw - 50); }
            }
            c.fillStyle = k.panel; c.fillRect(0, y0, pw, CLB); c.fillRect(CLW - pw, y0, pw, CLB);
            c.fillStyle = k.edge; c.fillRect(pw - 4, y0, 4, CLB); c.fillRect(CLW - pw, y0, 4, CLB);
            c.fillStyle = k.ink; c.textAlign = 'center'; c.font = `800 46px ${B_FONT}`; c.fillText(clock, pw / 2, y0 + 36, pw - 30);
            if (mark && k.crest) crestAt(c, mark, 66, y0 + 112, 72, 72); else teamDisc(c, home, 66, y0 + 112, 34, 27);
            teamDisc(c, away, 66, y0 + 200, 34, 27);
            c.fillStyle = k.ink; c.textAlign = 'center'; c.font = `800 80px ${B_FONT}`;
            c.fillText(String(s1), 176, y0 + 116); c.fillText(String(s2), 176, y0 + 204);
            const lines = String(k.side || k.words).split(' ');
            c.font = `800 58px ${B_FONT}`;
            lines.forEach((t, i) => c.fillText(t, CLW - pw / 2, y0 + CLB / 2 + (i - (lines.length - 1) / 2) * 66, pw - 30));
            clTexture.needsUpdate = true;
            return;
        }
        if (live) {
            const sw = VH * (CLW - CLP) / CLH;
            c.drawImage(vCanvas, (VW - sw) / 2, 0, sw, VH, CLP, 0, CLW - CLP, CLH);
        } else {
            c.fillStyle = k.idle; c.fillRect(CLP, 0, CLW - CLP, CLH);
            if (mark) crestAt(c, mark, CLP + (CLW - CLP) / 2, CLH / 2 - 30, 330, 330);
            c.fillStyle = k.idleInk || k.ink; c.textAlign = 'center'; c.font = `800 ${mark ? 46 : 78}px ${B_FONT}`;
            c.fillText(k.words, CLP + (CLW - CLP) / 2, mark ? CLH - 70 : CLH / 2, CLW - CLP - 60);
        }
        c.fillStyle = k.panel; c.fillRect(0, 0, CLP, CLH);
        c.fillStyle = k.edge; c.fillRect(CLP - 6, 0, 6, CLH);
        c.fillStyle = k.ink; c.textAlign = 'center'; c.font = `800 104px ${B_FONT}`;
        c.fillText(clock, CLP / 2, 88, CLP - 36);
        const [home, away] = wkTeams();
        if (mark && k.crest) crestAt(c, mark, 82, 262, 120, 120); else teamDisc(c, home, 82, 262, 54, 42);
        teamDisc(c, away, 218, 262, 54, 42);
        c.fillStyle = k.ink; c.textAlign = 'center'; c.font = `800 150px ${B_FONT}`;
        c.fillText(String(s1), 82, 424); c.fillText(String(s2), 218, 424);
        clTexture.needsUpdate = true;
    }

    function drawKuip(clock, s1, s2) {
        const c = kCtx, mid = KTOP + (KH - KTOP) / 2;
        c.fillStyle = '#0b0b0d'; c.fillRect(0, 0, KW, KH);
        // red to the top edge, the white part right against it (the photo)
        c.fillStyle = KRED; c.fillRect(0, 0, KSPLIT, KH);
        c.fillStyle = KWHITE; c.fillRect(KSPLIT, 0, KW - KSPLIT, KH);
        const text = (str, x, y, size, color) => {
            c.font = `700 ${size}px ${KF}`;
            c.fillStyle = color;
            c.textAlign = 'center';
            c.textBaseline = 'middle';
            c.fillText(str, x, y);
        };
        // the home logo
        if (kuipLogo) {
            const box = 168, k = Math.min(box / kuipLogo.width, box / kuipLogo.height);
            const w = kuipLogo.width * k, h = kuipLogo.height * k;
            c.drawImage(kuipLogo, 112 - w / 2, mid - h / 2, w, h);
        } else {
            c.fillStyle = KWHITE;
            c.beginPath(); c.arc(112, mid, 70, 0, Math.PI * 2); c.fill();
            text('FEY', 112, mid + 3, 60, KRED);
        }
        // the score, under the clock tab (the photo of Feyenoord - Ajax: 6 - 0)
        text(String(s1), 285, mid + 14, 196, '#ffffff');
        c.fillStyle = '#ffffff'; c.fillRect(444, mid + 6, 56, 20);
        text(String(s2), 655, mid + 14, 196, '#ffffff');
        if (kuipAway) {
            const box = 168, k = Math.min(box / kuipAway.width, box / kuipAway.height);
            const w = kuipAway.width * k, h = kuipAway.height * k;
            c.drawImage(kuipAway, 832 - w / 2, mid - h / 2, w, h);
        } else {
            cpuShield(832, mid + 4, 0.82, c);
        }
        // the clock in its dark tab, hanging from the top edge
        c.fillStyle = KINK;
        c.beginPath();
        c.moveTo(357, 0); c.lineTo(587, 0); c.lineTo(587, 60);
        c.quadraticCurveTo(587, 88, 559, 88); c.lineTo(385, 88);
        c.quadraticCurveTo(357, 88, 357, 60); c.closePath();
        c.fill();
        text(clock, 472, 46, 68, '#ffffff');
        // as on the photo of Feyenoord - Ajax: the sponsor small under the score,
        // the white part with univé in dark grey
        text('SCHAAP+CITROEN', 472, KH - 28, 26, '#7c1c16');
        c.font = `700 92px ${KF}`;
        c.fillStyle = '#3b3b3d'; c.textAlign = 'center'; c.textBaseline = 'middle';
        c.fillText('univé', (KSPLIT + KW) / 2, KH / 2 + 4);
        kTexture.needsUpdate = true;
    }

    function draw(clock, s1, s2) {
        ctx.fillStyle = BLACK;
        ctx.fillRect(0, 0, W, H);
        // the board in the middle: purple clock block over the two score boxes
        const bx0 = 301, bx1 = 723, top = 109, mid = 301, bot = 493, split = (bx0 + bx1) / 2;
        ctx.fillStyle = PURPLE; ctx.fillRect(bx0, top, bx1 - bx0, mid - top);
        narrow(clock, split, top + 26, 138, WHITE);
        ctx.fillStyle = ORANGE; ctx.fillRect(bx0, mid, split - bx0, bot - mid);
        ctx.fillStyle = WHITE; ctx.fillRect(split, mid, bx1 - split, bot - mid);
        digitsIn(String(s1), bx0, mid, split, bot, 192, WHITE);
        digitsIn(String(s2), split, mid, bx1, bot, 192, INK);
        // club logo left, CPU shield right
        if (logo) {
            const box = 170, k = Math.min(box / logo.width, box / logo.height);
            const w = logo.width * k, h = logo.height * k;
            ctx.drawImage(logo, 154 - w / 2, H / 2 - h / 2, w, h);
        }
        cpuShield(870, H / 2, 1);
        texture.needsUpdate = true;
    }

    let current = { clock: '00:00', s1: 0, s2: 0 };
    let activeStyle = null;                        // the style of the screens on the model in use
    function redraw() {
        if (!canvas) return;
        const teams = wkTeams();
        const key = `${wkHeading()}|${new Date().getMinutes()}|${current.clock}|${current.s1}|${current.s2}|${!!logo}|${fontReady}|${kuipFont}|${!!kuipLogo}|${!!kuipAway}|${campinFont}|${!!cpMillos}${!!cpSantaFe}${!!cpLeague}${typeof STATE !== 'undefined' ? STATE.screen : ''}|${!!bscLogo}|${!!arenaLogo}|${!!arenaAway}|${!!rmLogo}|${!!fcbLogo}|${bFont}|${!!cbLogo}|${!!ceLogo}|${janAd()}|${!!usgLogo}|${mGoals.join('/')}|${!!xAwayLogo}|${!!psvLogo}|${!!pAwayLogo}|${!!cHome}|${!!cAway}|${campinTeams().map(t => t.code + t.color).join()}|${nacionalTeams().map(t => t.name + !!flagImage(t.flag)).join()}|${!!juniorLogo}${metroTeams().map(t => t.code + t.color).join()}|${rabatTeams().map(t => t.name + !!flagImage(t.flag)).join()}|${teams.map(t => t.code + t.color + !!flagImage(t.flag)).join()}`;
        if (key === last) return;
        last = key;
        draw(current.clock, current.s1, current.s2);
        drawRibbon(current.clock, current.s1, current.s2);
        drawWk(current.clock, current.s1, current.s2);
        drawKuip(current.clock, current.s1, current.s2);
        drawCampin(current.clock, current.s1, current.s2);
        drawArena(current.clock, current.s1, current.s2);
        drawMontjuic(current.clock, current.s1, current.s2);
        drawBernabeu(current.clock, current.s1, current.s2);
        drawJanBreydel(current.clock, current.s1, current.s2);
        drawMarien(current.clock, current.s1, current.s2);
        drawPhilips(current.clock, current.s1, current.s2);
        drawCentenario(current.clock, current.s1, current.s2);
        drawParc(current.clock, current.s1, current.s2);
        drawRabat(current.clock, current.s1, current.s2);
        drawPichincha(current.clock, current.s1, current.s2);
        drawNacional(current.clock, current.s1, current.s2);
        drawMetro(current.clock, current.s1, current.s2);
        drawSofi(current.clock, current.s1, current.s2);
        drawAzteca(current.clock, current.s1, current.s2);
        drawLevis(current.clock, current.s1, current.s2);
        drawAkron(current.clock, current.s1, current.s2);
        drawBbva(current.clock, current.s1, current.s2);
        drawAtt(current.clock, current.s1, current.s2);
        drawLumen(current.clock, current.s1, current.s2);
        drawHardRock(current.clock, current.s1, current.s2);
        drawArrowhead(current.clock, current.s1, current.s2);
        drawNrg(current.clock, current.s1, current.s2);
        drawLincoln(current.clock, current.s1, current.s2);
        drawBcPlace(current.clock, current.s1, current.s2);
        drawMbs(current.clock, current.s1, current.s2);
        drawToronto(current.clock, current.s1, current.s2);
        drawGillette(current.clock, current.s1, current.s2);
        drawCampNou(current.clock, current.s1, current.s2);
        drawAtanasio(current.clock, current.s1, current.s2);
        drawPascual(current.clock, current.s1, current.s2);
        drawPalmaseca(current.clock, current.s1, current.s2);
        drawAdo(current.clock, current.s1, current.s2);
        drawAllianz(current.clock, current.s1, current.s2);
        drawMaracana(current.clock, current.s1, current.s2);
        drawRiver(current.clock, current.s1, current.s2);
        drawClub(current.clock, current.s1, current.s2);
    }

    // put the screen on a loaded model; returns true if it has screens
    function attach(root, style, logo) {
        const node = root && root.getObjectByName('StadiumScreens');
        const band = root && root.getObjectByName('StadiumRibbonScore');
        if (!node && !band) return false;
        ensure();
        const use = (n, tex) => n && n.traverse((c) => {
            if (!c.isMesh) return;
            const mats = Array.isArray(c.material) ? c.material : [c.material];
            mats.forEach((m) => { m.map = tex; m.color && m.color.setRGB(1, 1, 1); m.needsUpdate = true; });
        });
        if (style === 'kuip') { loadKuipLogo(logo); loadKuipAway(); }
        if (style === 'arena') { loadArenaLogo(logo); loadArenaAway(); }
        if (style === 'bernabeu') { loadBernabeuLogos(); vLast = 0; if (vCtx) stillPicture(); }
        if (style === 'janbreydel') loadJanLogos();
        if (style === 'montjuic') { loadBernabeuLogos(); mGoals = [[], []]; mPrev = [0, 0]; }
        if (style === 'marien') loadMarienLogos();
        if (style === 'campnou') loadBernabeuLogos();
        if (style === 'atanasio' || style === 'pascual' || style === 'palmaseca') loadAtanasio();
        if (style === 'ado') loadAdo();
        if (style === 'allianz') { loadAllianz(); vLast = 0; if (vCtx) stillPicture(); }
        if (style === 'maracana') { loadMaracana(); vLast = 0; if (vCtx) stillPicture(); }
        if (style === 'river') { loadRiver(); vLast = 0; if (vCtx) stillPicture(); }
        if (CLUBS[style]) { loadClub(style); vLast = 0; if (vCtx) stillPicture(); }
        if (style === 'philips') loadPhilipsLogos();
        if (style === 'campin') loadCampinLogos();
        if (style === 'centenario') loadCentenarioLogos();
        if (style === 'pichincha') { loadPichincha(); vLast = 0; if (vCtx) stillPicture(); }
        if (style === 'metropolitano') { loadJunior(); vLast = 0; if (vCtx) stillPicture(); }
        if (style === 'sofi' || style === 'azteca' || style === 'levis' || style === 'akron' || style === 'bbva' || style === 'att' || style === 'lumen' || style === 'hardrock' || style === 'arrowhead' || style === 'nrg' || style === 'lincoln' || style === 'bcplace' || style === 'mbs' || style === 'bmo' || style === 'gillette') { vLast = 0; if (vCtx) stillPicture(); }
        if (node) activeStyle = style;
        use(node, style === 'wk' ? wTexture : style === 'kuip' ? kTexture : style === 'campin' ? eTexture : style === 'arena' ? aTexture : style === 'montjuic' ? mTexture : style === 'bernabeu' ? bTexture : style === 'janbreydel' ? jTexture : style === 'marien' ? xTexture : style === 'philips' ? pTexture : style === 'centenario' ? cTexture : style === 'parc' ? qTexture : style === 'rabat' ? rbTexture : style === 'pichincha' ? gTexture : style === 'nacional' ? nTexture : style === 'metropolitano' ? mbTexture : style === 'sofi' ? sfTexture : style === 'azteca' ? azTexture : style === 'levis' ? lvTexture : style === 'akron' ? akTexture : style === 'bbva' ? bbTexture : style === 'att' ? atTexture : style === 'lumen' ? luTexture : style === 'hardrock' ? hrTexture : style === 'arrowhead' ? ahTexture : style === 'nrg' ? nrTexture : style === 'lincoln' ? lfTexture : style === 'bcplace' ? bcTexture : style === 'mbs' ? mzTexture : style === 'bmo' ? tzTexture : style === 'gillette' ? gxTexture : style === 'campnou' ? cnTexture : style === 'atanasio' ? agTexture : style === 'pascual' ? pgTexture : style === 'palmaseca' ? dcTexture : style === 'ado' ? adoTexture : style === 'allianz' ? alTexture : style === 'maracana' ? maTexture : style === 'river' ? rvTexture : CLUBS[style] ? clTexture : texture);
        use(band, rTexture);
        last = '';
        redraw();
        return true;
    }

    // called by the game every frame; cheap unless something changed
    function update(clock, s1, s2) {
        current = { clock, s1, s2 };
        if (activeStyle === 'montjuic') montjuicGoals(clock, s1, s2);
        redraw();
    }

    return { attach, update, frame };
})();
