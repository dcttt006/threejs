# The Maracanã (Estádio Jornalista Mário Filho, Rio de Janeiro; 1950, rebuilt 2010-2013 for the World Cup),
# the plan tools/ground_build.py builds it from.
# From OSM (the outline, an oval of 320 x 282 m; the two great ramps; the Maracanãzinho beside it), an aerial
# picture (the roof's opening 160.5 x 120.5 m, the cloth 62 m deep, the ring of solar panels and the old
# concrete eave round it; the lower tier's front 25.5 m behind the goal lines and 15 m from the touchlines,
# the benches on the west side), the builders' figures (78 838 seats, the cloth roof on one ring of steel
# over the 60 old columns, four screens of 98 m2 hung under it) and the free photos on Commons (2016-2023):
#   - one deep lower tier and the upper tier of 1950 over a band of boxes; yellow, blue and white seats
#     mixed like pixels, yellow at the foot of each tier and blue and white towards its top
#   - the roof from under it: the cloth in folds between its cables, a walk with the floodlights round
#     the opening; the four screens over the corners, each just under the cloth
#   - a blue LED ribbon along the front of the upper tier
#   - outside: the open galleries between the columns of 1950, the pale eave over them
# Estimated: the rows (40 and 24), the heights inside (the tiers' tops 13.1 and 30.8 m, the roof 35 to 38 m).
# The frame: +x the north end, -x the south end; +y the west side (the main stand, the benches, the main
# camera), -y the east side.
STADIUM_NAME = 'MaracanaStadium'
SUN_AZ, SUN_EL = math.radians(81.0), math.radians(44.0)            # a winter afternoon: from the north-west, over the main stand
FILL = 0.50                                                         # the cloth lets the light through


def se_nodes_n(a, b, n, N):
    # as se_nodes, with the number of nodes given (two to each of the roof's 60 bays)
    M = 40000; pts = [se_point(2 * math.pi * k / M, a, b, n) for k in range(M)]; cum = [0.0]
    for k in range(M): cum.append(cum[-1] + (pts[(k + 1) % M] - pts[k]).length)
    out = []
    for j in range(N):
        k = min(bisect.bisect_left(cum, cum[-1] * j / N), M - 1); p = pts[k]
        g = Vector((math.copysign(abs(p.x / a) ** (n - 1), p.x) / a, math.copysign(abs(p.y / b) ** (n - 1), p.y) / b, 0)).normalized()
        out.append((p, g, 'S' if abs(g.y) > 0.93 else 'E' if abs(g.x) > 0.93 else 'C'))
    return out


RA, RB, RN = 80.25, 60.25, 2.1                                      # the roof's opening (aerial)
ROOFR = Ring(se_nodes_n(RA, RB, RN, 120))
FA, FB, FN = 78.0, 49.0, 2.6                                        # the lower tier's front wall (aerial)
D1, DREF = 33.8, 36.05                                              # the lower tier's back, that far out from the opening's line
def low_nodes():
    # the lower tier: from its front wall to its back under the boxes, 36 m deep at the ends and 45 m at the
    # sides; d runs in metres at the ends
    out = []
    for p, g, tag in ROOFR.n:
        q = p + g * D1; lo, hi = 0.0, 70.0
        for _ in range(40):
            t = (lo + hi) / 2; c = q - g * t
            if (abs(c.x) / FA) ** FN + (abs(c.y) / FB) ** FN > 1: lo = t
            else: hi = t
        c = q - g * lo
        out.append((c, (q - c) / DREF, tag))
    return out
LOW = Ring(low_nodes())
FRONT = LOW
def on(ring):
    global FRONT; FRONT = ring

YE, BL, LB, WH = range(4)
seat_cols = [seat_mat('Y', (0.80, 0.55, 0.05)), seat_mat('B', (0.07, 0.21, 0.50)), seat_mat('L', (0.36, 0.52, 0.74)), seat_mat('W', (0.80, 0.81, 0.80))]
lamp = principled('M_Lamp', (1, 1, 0.96), 0.4, (1, 1, 0.95), 1.0); black = principled('M_Black', (0.012, 0.012, 0.014), 0.7)
cloth = principled('M_Membrane', (0.86, 0.86, 0.83), 0.7); cloth2 = principled('M_MembraneB', (0.86, 0.86, 0.83), 0.7); cloth_a = principled('M_MemUnderA', (0.84, 0.82, 0.76), 0.8); cloth_b = principled('M_MemUnderB', (0.80, 0.78, 0.72), 0.8)
eave = principled('M_Eave', (0.74, 0.74, 0.71), 0.85); pv_m = image_material('M_pv', load_asset('pv.png'), 0.4)
PLAN_SELF_LIT = {'M_Lamp'}
PLAN_FIXED_LIGHT = {'M_MemUnderA': 0.90, 'M_MemUnderB': 0.76, 'M_Membrane': 1.04, 'M_MembraneB': 0.93}       # the cloth, white in the sun and lit through from under, fold by fold (photos)

# ---------------------------------------------------------------- the seats: yellow, blue and white, like pixels
def pixels(f, r, lower):
    # f from 0 at a tier's foot to 1 at its top, r a seat's own number between 0 and 1
    if lower: py, pw, pl = .78 - .72 * f, .02 + .16 * f * f, .06 + .16 * f
    else: py, pw, pl = .50 - .38 * f, .04 + .22 * f, .10 + .15 * f
    return YE if r < py else WH if r < py + pw else LB if r < py + pw + pl else BL
NL, NU = 40, 24
zs = [1.5]
for k in range(NL): zs.append(zs[-1] + .22 + .0036 * k)                                        # steeper towards its top: to 13.1 m
LOWT = [(.85 + .88 * k, 1.73 + .88 * k, zs[k + 1]) for k in range(NL)]
UPT = [(35.0 + .86 * k, 35.86 + .86 * k, 17.6 + .55 * (k + 1)) for k in range(NU)]             # the tier of 1950: to 55.6 m out, 30.8 m up
tunnel = lambda p, k: p.y > 0 and abs(p.x) < 3.0 and k < 10
tier('Low', LOW, LOWT, ALL, lambda p, k, q, s: pixels(k / (NL - 1), h01(int(s / 1.05), k, 50), True), gone=tunnel, z0=.22, mouths=((18, 4, 6),), aisle=3)
tier('Up', ROOFR, UPT, ALL, lambda p, k, q, s: pixels(k / (NU - 1), h01(int(s / 1.05), k, 13), False), z0=.55, mouths=((4, 4, 6),), aisle=3)

# ---------------------------------------------------------------- the walls, the boxes between the tiers, the ribbon
bm, gl, fs = bmesh.new(), bmesh.new(), bmesh.new()
on(LOW)
TUN = lambda p: not (p.y > 0 and abs(p.x) < 3.0)
strip(bm, 0, 0, 1.5, 0, keep=TUN); flat(bm, 0, .85, 1.5, 0)
on(ROOFR)
Z_L, Z_U = LOWT[-1][2], UPT[-1][2]
flat(bm, D1 - .1, D1 + .5, Z_L, 1); strip(gl, D1 + .5, Z_L, 16.4, 0, uv_w=8.0)                   # the boxes behind their glass
flat(bm, D1 + .5, 35.0, 16.4, 3, -UPV); strip(fs, 34.6, 16.4, 17.6, 0, uv_w=48.0); flat(bm, 34.6, 35.0, 17.6, 0)   # the blue ribbon on the upper tier's front
strip(bm, 55.8, Z_U, Z_U + 1.3, 0); flat(bm, 55.8, 63.0, Z_U + 1.3, 1)                            # the wall behind the last row, the old gallery behind it
new_obj('Walls', bm, '02_Bowl', [conc, conc_dk, white_p, dark]); new_obj('Boxes', gl, '02_Bowl', [IM['glass']]); new_obj('Fascias', fs, '02_Bowl', [IM['fascia']])

# ---------------------------------------------------------------- the roof: the cloth in folds, 62 m deep; its ring, the panels, the old eave
RD = 62.0
def zr(i, d):
    # a ridge on every even node, a valley on every odd one: nothing where the cloth meets its ring of steel,
    # most two thirds of the way in, little at the opening's edge
    t = 1 - d / RD; amp = 1.25 * math.sin(math.pi * min(1.0, t / .78) / 2) * (1 - .62 * max(0.0, (t - .78) / .22))
    return 35.4 + 2.0 * t + (amp if i % 2 == 0 else -amp)
top, und, st = bmesh.new(), bmesh.new(), bmesh.new()
DS = (0.0, 5.0, 13.6, 24.0, 36.0, 50.0, RD)
for i in range(ROOFR.N):
    for d0, d1 in zip(DS, DS[1:]):
        q = [ROOFR.P(i, 0, d0) + UPV * zr(i, d0), ROOFR.P(i, 1, d0) + UPV * zr(i + 1, d0), ROOFR.P(i, 1, d1) + UPV * zr(i + 1, d1), ROOFR.P(i, 0, d1) + UPV * zr(i, d1)]
        face(top, q, UPV, i % 2); face(und, q, -UPV, i % 2)
    a, b = ROOFR.P(i, 0, 0), ROOFR.P(i, 1, 0); nm = ROOFR.nrm(i)
    face(st, [a + UPV * (zr(i, 0) - .9), b + UPV * (zr(i + 1, 0) - .9), b + UPV * (zr(i + 1, 0) + .15), a + UPV * (zr(i, 0) + .15)], -nm, 0)      # the white edge round the opening
    # the walk under the edge with the floodlights, hung from the valleys
    w0, w1 = ROOFR.P(i, 0, 1.2) + UPV * 33.0, ROOFR.P(i, 1, 1.2) + UPV * 33.0
    tube(st, w0, w1, .14, 0, 5, step=99); tube(st, w0 + nm * 1.4, w1 + nm * 1.4, .14, 0, 5, step=99)
    face(st, [w0, w1, w1 + nm * 1.4, w0 + nm * 1.4], UPV, 3); face(st, [w0, w1, w1 + nm * 1.4, w0 + nm * 1.4], -UPV, 3)
    if i % 2: tube(st, w0 + nm * .7, ROOFR.P(i, 0, 1.9) + UPV * zr(i, 1.9), .07, 0, 4, step=99)
    m_ = w0.lerp(w1, .5) - nm * .25
    obox(st, m_ + UPV * .1, Vector((-nm.y, nm.x, 0)), (-nm * .8 - UPV * .6).normalized(), (-nm * .6 + UPV * .8).normalized(), 1.25, .12, .42, 1)      # a bank of lamps, tilted to the pitch
for dd in (22.0, 44.0):                                                                           # the rings of cable under the cloth
    for i in range(ROOFR.N): tube(st, ROOFR.P(i, 0, dd) + UPV * (zr(i, dd) - .25), ROOFR.P(i, 1, dd) + UPV * (zr(i + 1, dd) - .25), .09, 0, 4, step=99)
on(ROOFR)
wall(st, RD - .2, 34.2, 36.2, 0, outward=False); wall(st, RD + 1.6, 34.2, 36.2, 0); flat(st, RD - .2, RD + 1.6, 36.2, 0); flat(st, RD - .2, RD + 1.6, 34.2, 0, -UPV)   # the ring of steel
ev = bmesh.new()
flat(ev, RD + 1.6, 69.6, 34.3, 1)                                                                # the solar panels
flat(ev, 69.6, 80.4, 33.6, 0); flat(ev, RD + 1.6, 80.4, 32.0, 0, -UPV); wall(ev, 80.4, 31.2, 33.9, 0); wall(ev, 69.6, 33.6, 34.3, 0)   # the old eave, its thick pale edge
for i in range(0, ROOFR.N, 2):                                                                   # the 60 columns of 1950, the roof's feet on them
    c = ROOFR.P(i, 0, 78.2); nm = ROOFR.n[i][1]; r = Vector((-nm.y, nm.x, 0))
    obox(ev, c + UPV * 16.0, r, nm, UPV, .55, 2.4, 16.0, 0)
    obox(ev, ROOFR.P(i, 0, RD + .7) + UPV * 33.1, r, nm, UPV, .45, .6, 1.1, 2)
new_obj('Roof', top, '04_Roof', [cloth, cloth2]); new_obj('RoofUnder', und, '04_Roof', [cloth_a, cloth_b]); new_obj('RoofSteel', st, '04_Roof', [steel_w, lamp, black, conc_dk])
sk = bmesh.new(); wall(sk, 76.4, 0, 32.0, 0, uv=16.0)
new_obj('Eave', ev, '05_Outside', [eave, pv_m, steel_w]); new_obj('Facade', sk, '05_Outside', [IM['skin']])

# ---------------------------------------------------------------- the four screens: 13.2 x 7.4 m (98 m2), hung under the cloth over the corners
sf_, bm = bmesh.new(), bmesh.new()
VW, VH_, VZ = 13.2, 7.43, 27.4
for sx in (-1, 1):
    for sy in (-1, 1):
        i = min(range(ROOFR.N), key=lambda k: (ROOFR.n[k][0] - Vector((sx * 50.0, sy * 48.4, 0))).length)
        c = ROOFR.P(i, 0, 9.5); nm = -ROOFR.n[i][1]; r = Vector((-nm.y, nm.x, 0))
        screen(sf_, bm, c, nm, VW, VH_, VZ)
        for e in (-1, 1): tube(bm, c - nm * .5 + r * (e * VW * .36) + UPV * (VZ + VH_), c - nm * .5 + r * (e * VW * .36) + UPV * 36.4, .16, 0, 6, step=99)
new_obj('ScreenBody', bm, '04_Roof', [black]); SCREEN_FACES = [new_obj('ScreenFace_0', sf_, '04_Roof', [live])]

pitch_side(-38.6, 58.2, 45.0, seat_cols[BL], tunnel_y=FB - .2)

def FLOOR_PAINT(X, Y, alb):
    # the laid turf round the grass, up to the wall: paler and without the mower's bands
    out = (np.abs(X) > 56.0) | (np.abs(Y) > 38.6)
    alb[out] = (np.array((0.075, 0.185, 0.050), 'f') * (1 + 0.03 * vnoise(X.shape[0], X.shape[1], 30, 30))[..., None])[out]
    return alb

# ---------------------------------------------------------------- outside: the two great ramps, the Maracanãzinho
on(ROOFR); outside(out_d=86.0, under_d=60.0)
bm = bmesh.new()
for b in OSM['parts']:
    if b.get('roof') != 'skillion': continue
    xs_, ys_ = [q_[0] for q_ in b['pts']], [q_[1] for q_ in b['pts']]; x0, x1 = min(xs_), max(xs_); sy = 1 if sum(ys_) > 0 else -1
    yn, yf = sy * min(abs(y) for y in ys_), sy * max(abs(y) for y in ys_); zn, zf = 15.0, 1.2          # from the gallery down to the street
    face(bm, [(x0, yn, zn), (x1, yn, zn), (x1, yf, zf), (x0, yf, zf)], UPV, 0)
    for x in (x0, x1): face(bm, [(x, yn, 0), (x, yf, 0), (x, yf, zf + 1.0), (x, yn, zn + 1.0)], V(1 if x == x1 else -1, 0), 1)
    face(bm, [(x0, yf, 0), (x1, yf, 0), (x1, yf, zf + 1.0), (x0, yf, zf + 1.0)], V(0, sy), 1)
gym = next((s_ for s_ in OSM['stands'] if (s_.get('name') or '').startswith('Gin')), None)
if gym:
    pts_ = [tuple(q_) for q_ in (gym['pts'][:-1] if gym['pts'][0] == gym['pts'][-1] else gym['pts'])]
    cx_, cy_ = sum(q_[0] for q_ in pts_) / len(pts_), sum(q_[1] for q_ in pts_) / len(pts_)
    prism_poly(bm, pts_, 0, 15.0, 1, 0)
    for k in range(len(pts_)): face(bm, [(*pts_[k], 15.0), (*pts_[(k + 1) % len(pts_)], 15.0), (cx_, cy_, 23.0)], UPV, 2)
for s_ in OSM['stands']:
    if (s_.get('name') or '').startswith('Acesso') and len(s_['pts']) > 3: prism_poly(bm, [tuple(q_) for q_ in s_['pts']], 0, 6.0, 1, 0)
new_obj('Ramps', bm, '05_Outside', [conc, eave, white_p])
for o in list(D.objects):
    if o.type == 'MESH' and not o.data.polygons: D.objects.remove(o, do_unlink=True)
SHOTS = {'tv': ((0.0, 64.0, 24.0), (0.0, -50.0, 10.0), 58), 'north': ((-60.0, 0.0, 16.0), (100.0, 0.0, 16.0), 62), 'east': ((-50.0, 30.0, 20.0), (30.0, -70.0, 14.0), 62),
         'low': ((0.0, 30.0, 3.0), (0.0, -80.0, 22.0), 70), 'air': ((-300.0, -250.0, 230.0), (0.0, 0.0, 16.0), 40), 'drone': ((-40.0, 10.0, 260.0), (4.0, 0.0, 0.0), 60),
         'out': ((-230.0, -200.0, 60.0), (0.0, 0.0, 22.0), 46), 'up': ((30.0, 10.0, 2.0), (60.0, 60.0, 34.0), 80)}
