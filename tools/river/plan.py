# El Monumental (Estadio Mâs Monumental, Buenos Aires; River Plate; 1938, closed by the Sívori end in 1958
# and 1978, rebuilt 2020-2024 without its running track), the plan tools/ground_build.py builds it from.
# From OSM (the outline, 250 x 210 m; the front of the upper tier, an oval of 200 x 160 m; the three stair
# towers of the Sívori end; the hall on the San Martín side), an aerial picture taken after the works (the
# fronts of the new lower stands 11.9 m behind the goal lines and 11.6 m from the touchlines, the middle
# tier's front, the depth of the tiers, where the words lie in the seats), the club's figures (the screen
# of 25.6 x 14.4 m on the Sívori end, the LED ring of 488 m) and photos of 2023-2025 (Commons, the club's):
#   - grey-blue seats everywhere; white seats with a red band in the middle blocks of the lower and the
#     middle tier of both sides; RIVER PLATE in white seats on the San Martín's middle tier
#   - both ends' lower tiers are white terraces with crush barriers: 1901 in red on the Sívori's, the club's
#     monogram on the Centenario's, a red band along the top; the old terrace's front wall shows as a dark arc
#   - the LED ring on the front of the middle tier; the upper tier's white stairs and mouths
#   - a light canopy with the floodlights over the top of both sides; the screen on the Sívori end
#   - outside: the upper tier's concrete ribs over dark glass with a white, a red and a white band
# Estimated: the heights of the tiers (the top 34 to 37 m), the number of rows, the canopies' height.
# The frame: +x the Sívori end (north), -x the Centenario end; +y the Belgrano side (the main camera's),
# -y the San Martín side with the benches.
STADIUM_NAME = 'RiverStadium'
SUN_AZ, SUN_EL = math.radians(58.0), math.radians(50.0)            # an afternoon: from the north-west
FILL = 0.34
FX, FY, FR = 64.4, 45.6, 4.0
RECT = Ring(rect_nodes(FX, FY, FR, 2.4))                           # the front of the new lower stands
OVA = Ring(se_nodes(100.0, 80.0, 2.2, 3.0))                        # the front of the upper tier (OSM)
MED = Ring(se_nodes(97.5, 67.9, 2.2, 3.0))                         # the front of the middle tier
FRONT = RECT
def on(ring):
    global FRONT; FRONT = ring
A_OLD, B_OLD, A_MED, B_MED, NN = 81.4, 57.3, 96.5, 66.9, 2.2        # the old terrace: from its old front to the middle tier's foot
se_r = lambda th, a, b: ((abs(math.cos(th)) / a) ** NN + (abs(math.sin(th)) / b) ** NN) ** (-1.0 / NN)
se_in = lambda p, a, b: (abs(p.x) / a) ** NN + (abs(p.y) / b) ** NN
X_SIDE = 58.0                                                       # the side stands end here; beyond, the ends' terraces

GR, WH, RD, GR2 = range(4)
seat_cols = [seat_mat('G', (0.070, 0.092, 0.150)), seat_mat('W', (0.80, 0.80, 0.78)), seat_mat('R', (0.62, 0.03, 0.05)), seat_mat('G2', (0.058, 0.078, 0.130))]   # slate blue-grey (photos in sun and under cloud)
ter_w = principled('M_TerraceWhite', (0.74, 0.74, 0.72), 0.85); ter_r = principled('M_TerraceRed', (0.62, 0.045, 0.06), 0.85)
lamp = principled('M_Lamp', (1, 1, 0.96), 0.4, (1, 1, 0.95), 1.0); black = principled('M_Black', (0.012, 0.012, 0.014), 0.7)
apron = principled('M_Apron', (0.42, 0.40, 0.36), 0.9)
IM['ribs'] = image_material('M_ribs', load_asset('ribs.png'), 0.9); sign_m = image_material('M_Sign', load_asset('sign.png'), 0.6)
barrier_m = alpha_material('M_Barrier', load_asset('barrier.png'), 0.6)
PLAN_SELF_LIT = {'M_Lamp', 'M_Sign'}
PLAN_FIXED_LIGHT = {'M_truss': 0.62}


def mask(name):
    a = asset_pixels(name)[..., 0]; h, w = a.shape
    return lambda u, v: 0 <= u < 1 and 0 <= v < 1 and a[int(v * h), int(u * w)] > .5
M_RIVER, M_PLATE, M_1901, M_CARP = mask('river.png'), mask('plate.png'), mask('n1901.png'), mask('carp.png')

# ---------------------------------------------------------------- the sides: the new stand at the pitch, the old lower tier behind it
INF = [(.6 + .8 * k, 1.4 + .8 * k, 1.0 + .36 * (k + 1)) for k in range(12)]                    # to 10.2 m out, 5.3 m up
BAJ = [(11.6 + .8 * k, 12.4 + .8 * k, 5.7 + .43 * (k + 1)) for k in range(12)]                 # to 21.2 m out, 10.9 m up
side_keep = lambda p, k: abs(p.x) < X_SIDE and se_in(p, 96.3, 67.25) < 1                       # stepped down towards the corners under the middle tier
tunnel = lambda p, k: p.y < 0 and abs(p.x) < 3.6 and k < 9
def col_inf(p, k, q, s): return GR2 if h01(int(s // 6), k // 3, 5) < .10 else GR
def col_baj(p, k, q, s):
    if abs(p.x) < 22.0 and k >= 3: return RD if k in (6, 7) else WH                             # the white middle blocks with their red band
    return GR
tier('SideInf', RECT, INF, ('S',), col_inf, keep=side_keep, gone=tunnel, z0=.36, aisle=5)
tier('SideBaj', RECT, BAJ, ('S',), col_baj, keep=side_keep, z0=.81, aisle=5)
for nm_ in ('Stairs_SideInf', 'Stairs_SideBaj'): D.objects[nm_].data.materials[0] = white_p    # white stairways (photos)

# ---------------------------------------------------------------- the middle tier with RIVER PLATE, the upper tier
MEDR = [(.4 + .8 * k, 1.2 + .8 * k, 12.4 + .46 * (k + 1)) for k in range(12)]                  # to 10 m out, 17.9 m up
def col_med(p, k, q, s):
    if abs(p.x) < 12.0: return RD if 4 <= k <= 6 else WH
    if p.y < 0 and 1 <= k <= 10:
        v = (10.5 - k) / 10.0
        if M_RIVER((41.0 - p.x) / 27.0, v) or M_PLATE((-14.0 - p.x) / 27.0, v): return WH       # read from the Belgrano side: RIVER on the left (north)
    return GR
tier('Media', MED, MEDR, ALL, col_med, z0=.46, aisle=4)
D.objects['Stairs_Media'].data.materials[0] = white_p

def alta_rows(p): return 24 + int(4 * max(0.0, min(1.0, (abs(p.x) - 62.0) / 24.0)) + 1e-6)     # 24 rows along the sides, 28 round the ends
ALT = [(.4 + .8 * k, 1.2 + .8 * k, 21.0 + .56 * (k + 1)) for k in range(28)]                    # 35 degrees: to 34.4 m (the sides), 36.7 m (the ends)
slot = lambda p, k: abs(abs(p.x) - 38.0) < 1.5 and abs(p.y) > 60                                # the open slots with their stair towers
tier('Alta', OVA, ALT, ALL, lambda p, k, q, s: GR, keep=lambda p, k: k < alta_rows(p), gone=slot, z0=.56, mouths=((9, 4, 10),), aisle=10)
D.objects['Stairs_Alta'].data.materials[0] = white_p                                            # the white stairs and mouths of the upper tier
for k_ in (0, 2): D.objects['Mouths_Alta'].data.materials[k_] = white_p

# ---------------------------------------------------------------- the ends: white terraces, painted
def terrace(ring, rows, sides, paint, keep, z0=.27, cell=1.0, rail_every=0, rails=None):
    # steps without seats: paint(p, k) gives each metre of step its colour; a crush barrier here and there
    bm_ = bmesh.new()
    for k, (d0, d1, z) in enumerate(rows):
        zp = rows[k - 1][2] if k else z - z0
        for i in range(ring.N):
            if ring.side(i) not in sides: continue
            A0, A1, B0, B1 = ring.P(i, 0, d0), ring.P(i, 1, d0), ring.P(i, 0, d1), ring.P(i, 1, d1); L = (A1 - A0).length; nm = ring.nrm(i)
            n = max(1, math.ceil(L / cell)); run = None
            def flush(run):
                if run is None: return
                ja, jb, m = run; ua, ub = ja / n, (jb + 1) / n
                a0, a1, b0, b1 = A0.lerp(A1, ua), A0.lerp(A1, ub), B0.lerp(B1, ua), B0.lerp(B1, ub)
                face(bm_, [(a0.x, a0.y, z), (a1.x, a1.y, z), (b1.x, b1.y, z), (b0.x, b0.y, z)], UPV, m)
                face(bm_, [(a0.x, a0.y, zp), (a1.x, a1.y, zp), (a1.x, a1.y, z), (a0.x, a0.y, z)], -nm, m)
            for j in range(n):
                um = (j + .5) / n; pf = A0.lerp(A1, um); pm = pf.lerp(B0.lerp(B1, um), .5)
                if not keep(pf, k): flush(run); run = None; continue
                m = paint(pm, k)
                if run and run[2] == m and j == run[1] + 1 and j - run[0] < 4: run = (run[0], j, m)
                else: flush(run); run = (j, j, m)
                if rails is not None and rail_every and k % rail_every == 1 and (i + (k // rail_every) * 2) % 4 == 0 and j == 0 and L > 1.8:
                    w_ = min(2.2, L * .9) / L; a_, b_ = pf, A0.lerp(A1, um + w_ - .5 / n) if um + w_ < 1 else A1
                    face(rails, [a_ + UPV * z, b_ + UPV * z, b_ + UPV * (z + 1.1), a_ + UPV * (z + 1.1)], -nm, 0, [(0, 0), (1, 0), (1, 1), (0, 1)])
            flush(run)
    return bm_


C_OLD, R_OLD = 24.7, 106.1                                          # the old terrace's front: a flat arc, 81.4 m out behind the goal, 71.4 m at the corners (aerial)
in_old = lambda p: math.hypot(abs(p.x) + C_OLD, p.y) < R_OLD
med_in = lambda p: se_in(p, A_MED, B_MED) < 1
Z_OLD0, Z_OLD1, N_OLD = 6.9, 11.27, 19
def med_dist(p):
    # how far a point lies inside the middle tier's foot
    best = 1e9
    for i in range(MED.N):
        a_, b_ = MED.n[i][0], MED.n[(i + 1) % MED.N][0]; e = b_ - a_; t = max(0.0, min(1.0, (p - a_).dot(e) / e.length_squared))
        best = min(best, (p - a_ - e * t).length)
    return best
z_old = lambda p: Z_OLD1 - .2875 * max(0.0, med_dist(p) - 1.0)
is_end = lambda p: abs(p.x) > X_SIDE + .4

TINF = [(.6 + .8 * k, 1.4 + .8 * k, 1.0 + .27 * (k + 1)) for k in range(21)]                    # the new terrace at the pitch: to 17.4 m out, 6.7 m up
TOLD = [(-1.0 - .8 * (N_OLD - k), -1.0 - .8 * (N_OLD - k - 1), Z_OLD0 + .23 * (k + 1)) for k in range(N_OLD)]      # the old terrace over it, to 11.3 m up
def paint_inf(p, k):
    if p.x > 0 and M_1901((17.0 - p.y) / 34.0, (80.5 - p.x) / 13.0): return 1                   # 1901, read from the pitch
    if p.x < 0 and M_CARP((p.y + 7.5) / 15.0, (81.5 + p.x) / 15.0): return 1                    # the monogram
    return 0
rails = bmesh.new()
tinf = terrace(RECT, TINF, ALL, paint_inf, lambda p, k: is_end(p) and in_old(p) and med_in(p), rail_every=4, rails=rails)
told = terrace(MED, TOLD, ALL, lambda p, k: 1 if k in (14, 15) else 0, lambda p, k: is_end(p) and not in_old(p), z0=.23, cell=1.1, rail_every=4, rails=rails)
new_obj('Terrace_New', tinf, '02_Bowl', [ter_w, ter_r]); new_obj('Terrace_Old', told, '02_Bowl', [ter_w, ter_r]); new_obj('Terrace_Rails', rails, '02_Bowl', [barrier_m])

# ---------------------------------------------------------------- the walls between them, the LED ring, the boxes
bm, gl, fs = bmesh.new(), bmesh.new(), bmesh.new()
on(RECT)
TUN = lambda p: not (p.y < 0 and abs(p.x) < 3.6)
strip(bm, 0, 0, 1.0, 1, keep=TUN); flat(bm, 0, .6, 1.0, 0)
flat(bm, 10.2, 11.6, INF[-1][2], 0, keep=lambda p: abs(p.x) < X_SIDE and abs(p.y) > FY)        # the walk between the new stand and the old tier
for sy in (-1, 1):                                                                              # the tunnel's mouth under the San Martín side; nothing on the camera's side
    if sy < 0:
        face(bm, [(-3.6, -FY - 7.6, 0), (3.6, -FY - 7.6, 0), (3.6, -FY - 7.6, 3.6), (-3.6, -FY - 7.6, 3.6)], V(0, 1), 3)
        for sx in (-1, 1): face(bm, [(sx * 3.6, -FY, 0), (sx * 3.6, -FY - 7.6, 0), (sx * 3.6, -FY - 7.6, INF[8][2]), (sx * 3.6, -FY, 1.0)], V(-sx, 0), 2)
        face(bm, [(-3.6, -FY, .02), (3.6, -FY, .02), (3.6, -FY - 7.6, .02), (-3.6, -FY - 7.6, .02)], UPV, 1)
# the side stands' ends, and the old terraces' sides against them
for sx in (-1, 1):
    for sy in (-1, 1):
        prof = [(0, 0), (0, 1.0)] + [(.6 + .8 * (k + 1), 1.0 + .36 * (k + 1)) for k in range(12)] + [(10.4, 0)]
        xprism(bm, sx * X_SIDE, sx * (X_SIDE + .4), [(sy * (FY + d_), z) for d_, z in prof], 0)
# the old terrace's front wall over the new one (the dark arc of the photos, higher towards the corners)
for sx in (-1, 1):
    ys_ = [-52.0 + 2.0 * j for j in range(53)]; pts_ = [Vector((sx * (math.sqrt(R_OLD ** 2 - y * y) - C_OLD), y, 0)) for y in ys_]
    for a, b in zip(pts_, pts_[1:]):
        if not med_in(a.lerp(b, .5)): continue
        za, zb = max(1.0, z_old(a) - .23 * (med_dist(a) > 1.0)), max(1.0, z_old(b) - .23 * (med_dist(b) > 1.0))
        face(bm, [a + UPV * .9, b + UPV * .9, b + UPV * zb, a + UPV * za], V(-sx, 0), 2)
on(MED)
strip(bm, .2, .9, 11.2, 3); flat(bm, -1.7, .2, BAJ[-1][2], 1, keep=lambda p: abs(p.x) < X_SIDE)   # the dark of the concourse under the middle tier, its ledge
strip(fs, 0, 11.2, 12.4, 0, uv_w=48.0); flat(bm, 0, .4, 12.4, 0)                                  # the LED ring, 488 m round
strip(gl, 10.2, MEDR[-1][2], 21.0, 0, uv_w=8.0); flat(bm, 10.0, 13.4, MEDR[-1][2], 1)             # the boxes behind the middle tier
on(OVA)
strip(bm, 0, 19.4, 21.0, 0); flat(bm, 0, .4, 21.0, 0); flat(bm, -1.0, 8.0, 19.4, 3, -UPV)         # the upper tier's concrete front, the dark under it
strip(bm, 8.0, 12.0, 19.4, 3)
# behind the last row: the walk, the parapet; outside: the ribs under the tier, the band of plates and glass
sk, rb = bmesh.new(), bmesh.new(); s_acc = 0.0
for i in range(OVA.N):
    pm = OVA.P(i, .5, 10.0); L = (OVA.P(i, 1, 24.0) - OVA.P(i, 0, 24.0)).length
    if slot(pm, 0): s_acc += L; continue
    nr = alta_rows(pm); zt = 21.0 + .56 * nr; db = .4 + .8 * nr; nm = OVA.nrm(i)
    q = lambda u, d_, z: OVA.P(i, u, d_) + UPV * z
    face(bm, [q(0, db, zt), q(1, db, zt), q(1, 24.0, zt), q(0, 24.0, zt)], UPV, 1)
    face(bm, [q(0, 23.7, zt), q(1, 23.7, zt), q(1, 23.7, zt + 1.1), q(0, 23.7, zt + 1.1)], -nm, 2)
    face(bm, [q(0, 24.0, zt - .8), q(1, 24.0, zt - .8), q(1, 24.0, zt + 1.1), q(0, 24.0, zt + 1.1)], nm, 2); face(bm, [q(0, 23.7, zt + 1.1), q(1, 23.7, zt + 1.1), q(1, 24.0, zt + 1.1), q(0, 24.0, zt + 1.1)], UPV, 2)
    u0, u1 = s_acc / 12.0, (s_acc + L) / 12.0
    face(rb, [q(0, 13.0, 16.0), q(1, 13.0, 16.0), q(1, 24.0, zt - .8), q(0, 24.0, zt - .8)], nm * (zt - 16.8) - UPV * 11.0, 0, [(u0, 0), (u1, 0), (u1, 1.6), (u0, 1.6)])
    s_acc += L
wall(sk, 23.8, 0, 16.0, 0, uv=16.0); flat(rb, 13.0, 23.8, 16.0, 1)
new_obj('Walls', bm, '02_Bowl', [conc, conc_dk, white_p, dark]); new_obj('Boxes', gl, '02_Bowl', [IM['glass']]); new_obj('Fascias', fs, '02_Bowl', [IM['fascia']])
new_obj('Facade', sk, '05_Outside', [IM['skin']]); new_obj('Ribs', rb, '05_Outside', [IM['ribs'], conc_dk])

# ---------------------------------------------------------------- the canopies over the top of both sides, the floodlights along their front
top, und, st = bmesh.new(), bmesh.new(), bmesh.new()
CAN = lambda p: abs(p.y) > 62.0
roof(top, und, 17.6, 40.2, 24.6, 40.9, keep=CAN, th=.3, uv=6.0)                                   # 7 m deep, 5 m over the last row
wall(st, 17.5, 39.5, 40.2, 1, keep=CAN, outward=False)                                            # the line of lamps along its front
for i in range(OVA.N):
    if not CAN(OVA.P(i, 0, 21.0)) or not CAN(OVA.P(i - 1, 0, 21.0)): continue
    if i % 3 == 0:
        zt = 21.0 + .56 * alta_rows(OVA.P(i, 0, 10.0)) + 1.1
        tube(st, OVA.P(i, 0, 23.8) + UPV * zt, OVA.P(i, 0, 23.8) + UPV * 40.7, .15, 0, 6, step=99)
        tube(st, OVA.P(i, 0, 23.8) + UPV * (zt + 2.2), OVA.P(i, 0, 17.9) + UPV * 40.0, .10, 0, 5, step=99)
for sx in (-1, 1):                                                                                # the stair towers in the upper tier's slots
    for sy in (-1, 1):
        c = OVA.P(min(range(OVA.N), key=lambda i: (OVA.n[i][0] - Vector((sx * 38.0, sy * 76.0, 0))).length), 0, 19.0)
        abox(st, c.x - 1.3, c.x + 1.3, c.y - 2.6, c.y + 2.6, 21.0, 39.0, 2, top=True)
new_obj('Canopy', top, '04_Roof', [white_p]); new_obj('CanopyUnder', und, '04_Roof', [IM['truss'], steel_w]); new_obj('CanopySteel', st, '04_Roof', [steel_w, lamp, white_p])

# ---------------------------------------------------------------- the screen on the Sívori end: 25.6 x 14.4 m
sf_, bm = bmesh.new(), bmesh.new()
SW, SH, SZ = 25.6, 14.4, 39.0
c = V(122.4, 0); nm = V(-1, 0); r = V(0, -1)
screen(sf_, bm, c, nm, SW, SH, SZ)
obox(bm, c - nm * 1.6 + UPV * (SZ + SH / 2), r, nm, UPV, SW / 2 + .9, 1.1, SH / 2 + .9, 0)
obox(bm, c - nm * 1.6 + UPV * (SZ - 1.0), r, nm, UPV, SW / 2 + .9, 1.6, 1.0, 0)
new_obj('ScreenBody', bm, '04_Roof', [black]); SCREEN_FACES = [new_obj('ScreenFace_0', sf_, '04_Roof', [live])]

# ---------------------------------------------------------------- the boards, the benches before the San Martín side
pitch_side(-38.0, 57.4, 40.0, seat_cols[RD], benches=0)
bm = bmesh.new()
for sx in (-1, 1):
    x0, x1 = sx * 5.2, sx * 19.2; y0 = -42.2
    face(bm, [(x0, y0 - 1.5, 0), (x1, y0 - 1.5, 0), (x1, y0 - 1.5, 2.3), (x0, y0 - 1.5, 2.3)], V(0, 1), 0)
    face(bm, [(x0, y0 - 1.5, 2.3), (x1, y0 - 1.5, 2.3), (x1, y0 + .5, 2.05), (x0, y0 + .5, 2.05)], UPV, 1); face(bm, [(x0, y0 - 1.5, 2.28), (x1, y0 - 1.5, 2.28), (x1, y0 + .5, 2.03), (x0, y0 + .5, 2.03)], -UPV, 1)
    for xe in (x0, x1): face(bm, [(xe, y0 - 1.5, 0), (xe, y0 + .3, 0), (xe, y0 + .5, 2.05), (xe, y0 - 1.5, 2.3)], V(sx if xe == x1 else -sx, 0), 0)
    obox(bm, V((x0 + x1) / 2, y0 - .8, .45), V(1, 0), V(0, 1), UPV, abs(x1 - x0) / 2 - .2, .45, .45, 2)
new_obj('Benches', bm, '02_Bowl', [IM['glass'], white_p, seat_cols[RD]])

def FLOOR_PAINT(X, Y, alb):
    # the concrete round the grass, up to the stands
    out = (np.abs(X) > 57.6) | (np.abs(Y) > 39.2)
    alb[out] = (np.array((0.40, 0.385, 0.35), 'f') * (1 + 0.04 * vnoise(X.shape[0], X.shape[1], 24, 24))[..., None])[out]
    return alb

# ---------------------------------------------------------------- outside: the three stair towers of the Sívori end, the board, the hall
OSM['buildings'] = [b for b in OSM['buildings'] if (b.get('name') or '') not in ('T1', 'T2', 'T3')]
on(RECT); outside(out_d=62.0, under_d=38.0)
bm = bmesh.new()
def drum(c, r_, z0, z1, mat, seg=18):
    pts_ = [(c[0] + r_ * math.cos(2 * math.pi * j / seg), c[1] + r_ * math.sin(2 * math.pi * j / seg)) for j in range(seg)]
    prism_poly(bm, pts_, z0, z1, mat, mat); face(bm, [(x, y, z0) for x, y in pts_], -UPV, mat)
for c in ((115.2, 59.0), (136.0, 0.0), (116.2, -59.0)):
    drum(c, 2.7, 0, 31.0, 0)
    for j in range(8): drum(c, 5.4, 2.6 + 3.4 * j, 3.9 + 3.4 * j, 0)
    d_ = Vector((c[0], c[1], 0)).normalized()
    face(bm, [(c[0] - d_.x * 14 - d_.y * 1.6, c[1] - d_.y * 14 + d_.x * 1.6, 26.4), (c[0] - d_.x * 14 + d_.y * 1.6, c[1] - d_.y * 14 - d_.x * 1.6, 26.4),
              (c[0] + d_.y * 1.6, c[1] - d_.x * 1.6, 26.4), (c[0] - d_.y * 1.6, c[1] + d_.x * 1.6, 26.4)], UPV, 0)      # the bridge to the stand
for sy in (-1, 1): drum((133.4, sy * 10.6), 1.5, 0, 46.5, 0, 12)                                   # the two columns of the board
face(bm, [(134.2, -9.4, 37.6), (134.2, 9.4, 37.6), (134.2, 9.4, 44.8), (134.2, -9.4, 44.8)], V(1, 0), 1, [(0, 0), (1, 0), (1, 1), (0, 1)])
obox(bm, Vector((133.4, 0, 41.2)), V(0, 1), V(1, 0), UPV, 9.6, .7, 3.8, 2)
hall = next((s_ for s_ in OSM['stands'] if s_['id'] == '1272613079'), None)
if hall: prism_poly(bm, [tuple(q_) for q_ in hall['pts']], 0, 8.5, 0, 3)
new_obj('Towers', bm, '05_Outside', [conc, sign_m, black, white_p])
for o in list(D.objects):
    if o.type == 'MESH' and not o.data.polygons: D.objects.remove(o, do_unlink=True)
SHOTS = {'tv': ((0.0, 58.0, 24.0), (0.0, -46.0, 8.0), 56), 'sivori': ((-70.0, 0.0, 20.0), (100.0, 0.0, 18.0), 60), 'cente': ((66.0, 0.0, 22.0), (-100.0, 0.0, 12.0), 60),
         'smartin': ((30.0, 40.0, 26.0), (-12.0, -70.0, 10.0), 62), 'air': ((-230.0, -200.0, 190.0), (0.0, 0.0, 12.0), 40), 'drone': ((-20.0, 10.0, 210.0), (4.0, 0.0, 0.0), 52),
         'out': ((230.0, 110.0, 22.0), (110.0, 10.0, 22.0), 50), 'corner': ((20.0, -10.0, 12.0), (80.0, 60.0, 8.0), 60)}
