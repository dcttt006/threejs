# Tottenham Hotspur Stadium (London, 2019; Tottenham Hotspur), the plan tools/ground_build.py builds it from.
# From OSM (the outline, an egg of 242 x 207 m, deepest at the south end), an aerial picture (the roof's
# opening hardly larger than the pitch, its ring of glass widest over the south end), the club's figures
# (62,850 seats; the South Stand one tier of 17,500 seats, 34 m high, at up to 35 degrees; two screens of
# 325 m2 in the south corners and two of 190.7 m2 in the north corners; three LED ribbons) and the free
# photos on Commons (2021-2024):
#   - dark navy seats everywhere
#   - north, east and west: a lower tier, two shallow tiers of club seats and boxes, the upper tier,
#     an LED ribbon on each front; the south end one tier from the pitch to the roof
#   - the roof: a ring of glass round the opening, dark panels on white ribs behind it; under its front
#     a ring of white struts with the floodlights in pairs; the golden cockerel on the south end's roof
#   - the screens hung under the roof in the four corners
#   - outside: upright metal panels in four greys, the south end's wall of glass
# Estimated: the rows (28, 7, 4, 26; 70 in the south), the heights inside, the shell's section.
# The ends stand 4 m further back than in London: the game clears 9 m behind each goal.
# The frame: +y the West Stand (the main camera's side, the benches, the tunnel), -y the east,
# +x the north end, -x the South Stand.
STADIUM_NAME = 'SpursStadium'
SUN_AZ, SUN_EL = math.radians(141.0), math.radians(44.0)           # an afternoon: from the south-west
FILL = 0.50                                                         # the glass ring and the pale pitch light the stands
FX, FY, FR = 61.5, 40.5, 22.0
XS, YS = FX - FR, FY - FR
FRONT = Ring(rect_nodes(FX, FY, FR, 2.4))
NV, NV2 = range(2)
seat_cols = [seat_mat('N', (0.028, 0.040, 0.115)), seat_mat('N2', (0.022, 0.032, 0.095))]
lamp = principled('M_Lamp', (1, 1, 0.96), 0.4, (1, 1, 0.95), 1.0); black = principled('M_Black', (0.012, 0.012, 0.014), 0.7)
navy_p = principled('M_NavyPaint', (0.02, 0.03, 0.08), 0.7); gold = principled('M_Gold', (0.80, 0.56, 0.12), 0.35, metallic=0.6)
roof_gl = principled('M_RoofGlass', (0.46, 0.56, 0.60), 0.25); roof_gt = principled('M_RoofGlassTop', (0.20, 0.27, 0.30), 0.25); roof_wh = principled('M_RoofSkin', (0.74, 0.74, 0.72), 0.5)
IM['atrium'] = image_material('M_atrium', load_asset('atrium.png'), 0.3)
PLAN_SELF_LIT = {'M_Lamp'}
PLAN_FIXED_LIGHT = {'M_truss': 0.44, 'M_RoofGlass': 0.90}

# the outline (OSM): how far it lies from the middle along each direction, and beyond each node of the front
OUTL = [Vector((q[0], q[1], 0)) for q in OSM['stands'][0]['pts'][:-1]]
R_ANG = [ray_poly(math.radians(a * .5), OUTL).length for a in range(720)]
def r_out(p):
    a = (math.degrees(math.atan2(p.y, p.x)) % 360) * 2; i = int(a); f = a - i
    return R_ANG[i % 720] * (1 - f) + R_ANG[(i + 1) % 720] * f
def d_out(i):
    p, n, _ = FRONT.n[i % FRONT.N]; d = 50.0
    for _ in range(8):
        q = p + n * d; d += (r_out(q) - q.length) * .9
    return d
_d = [d_out(i) for i in range(FRONT.N)]
DOUT = [sum(_d[(i + k) % FRONT.N] for k in range(-2, 3)) / 5 for i in range(FRONT.N)]
south = lambda p: p.x < -XS - .01
room = lambda p: r_out(p) - p.length                                # metres left to the outline
def sw(p): t = max(0.0, min(1.0, (-p.x - 24.0) / 36.0)); return t * t * (3 - 2 * t)      # 0 over the north and the middle, 1 over the south end

LOW = [(.6 + .8 * k, 1.4 + .8 * k, .9 + .33 * (k + 1)) for k in range(28)]                    # to 23 m out, 10.1 m up
STH = [(.6 + .8 * k, 1.4 + .8 * k, LOW[-1][2] + .56 * (k - 27)) for k in range(28, 70)]       # the South Stand goes on: to 56.6 m, 33.7 m
P1 = [(21.5 + .85 * k, 22.35 + .85 * k, 13.0 + .45 * (k + 1)) for k in range(7)]              # to 27.5 m, 16.2 m
P2 = [(25.5 + .9 * k, 26.4 + .9 * k, 19.1 + .48 * (k + 1)) for k in range(4)]                 # to 29.1 m, 21 m
UP = [(27.0 + .8 * k, 27.8 + .8 * k, 25.0 + .60 * (k + 1)) for k in range(26)]                # to 47.8 m, 40.6 m
def col(p, k, q, s): return NV2 if h01(int(s // 6), k // 3, 11) < .22 else NV
tunnel = lambda p, k: p.y > 0 and abs(p.x) < 3.0 and k < 8
three = lambda p, k: not south(p) and room(p) > 5.6
tier('Low', FRONT, LOW, ALL, col, gone=tunnel, z0=.33, mouths=((14, 3, 8),), aisle=4)
tier('South', FRONT, STH, ('E', 'C'), col, keep=lambda p, k: south(p) and room(p) > 5.8, z0=.56, mouths=((6, 3, 8), (24, 3, 8)), aisle=4)
tier('Club1', FRONT, P1, ALL, col, keep=three, z0=.45, aisle=4)
tier('Club2', FRONT, P2, ALL, col, keep=three, z0=.48, aisle=4)
tier('Up', FRONT, UP, ALL, col, keep=three, z0=.60, mouths=((8, 3, 8),), aisle=4)

# ---------------------------------------------------------------- the walls, the three ribbons, the boxes
bm, gl, fs = bmesh.new(), bmesh.new(), bmesh.new()
TUN = lambda p: not (p.y > 0 and abs(p.x) < 3.0)
T3 = lambda p: not south(p)
Z_L = LOW[-1][2]
strip(bm, 0, 0, .9, 4, keep=TUN); flat(bm, 0, .6, .9, 4)
flat(bm, 23.0, 24.5, Z_L, 1, keep=T3); strip(bm, 24.5, Z_L, 11.8, 4, keep=T3); flat(bm, 21.3, 24.5, 11.8, 4, -UPV, keep=T3)
strip(fs, 21.3, 11.8, 13.0, 0, keep=T3, uv_w=48.0); flat(bm, 21.3, 21.5, 13.0, 4, keep=T3)
flat(bm, 27.45, 27.7, P1[-1][2], 1, keep=T3); strip(gl, 27.7, P1[-1][2], 18.0, 0, keep=T3, uv_w=8.0); flat(bm, 25.3, 27.7, 18.0, 4, -UPV, keep=T3)
strip(fs, 25.3, 18.0, 19.1, 0, keep=T3, uv_w=48.0); flat(bm, 25.3, 25.5, 19.1, 4, keep=T3)
flat(bm, 29.1, 29.4, P2[-1][2], 1, keep=T3); strip(gl, 29.4, P2[-1][2], 23.8, 0, keep=T3, uv_w=8.0); flat(bm, 26.8, 29.4, 23.8, 4, -UPV, keep=T3)
strip(fs, 26.8, 23.8, 25.0, 0, keep=T3, uv_w=48.0); flat(bm, 26.8, 27.0, 25.0, 4, keep=T3)
# the west and the east stand's ends towards the South Stand
P_3 = [(24.5, Z_L), (24.5, 11.8), (21.3, 11.8), (21.3, 13.0), (27.45, P1[-1][2]), (27.7, 18.0), (25.3, 18.0), (25.3, 19.1), (29.1, P2[-1][2]), (29.4, 23.8), (26.8, 23.8),
       (26.8, 25.0), (47.8, UP[-1][2]), (48.0, 46.4), (50.0, 46.4), (50.0, Z_L)]
for sy in (-1, 1): xprism(bm, -XS - .5, -XS, [(sy * (FY + d_), z) for d_, z in P_3], 3)


def loftv(bm_, prof, mat, uw=None, vh=1.0, flip=False, keep=lambda i: True):
    # a skin along the ring through a section that changes from node to node: prof(i) -> [(metres out, metres up), ...]
    s_acc = 0.0
    for i in range(FRONT.N):
        a, b = FRONT.n[i], FRONT.n[(i + 1) % FRONT.N]; pa, pb = prof(i), prof((i + 1) % FRONT.N)
        L = (b[0] + b[1] * 40.0 - a[0] - a[1] * 40.0).length
        if keep(i):
            v = 0.0
            for j in range(len(pa) - 1):
                A0, A1 = a[0] + a[1] * pa[j][0] + UPV * pa[j][1], a[0] + a[1] * pa[j + 1][0] + UPV * pa[j + 1][1]
                B0, B1 = b[0] + b[1] * pb[j][0] + UPV * pb[j][1], b[0] + b[1] * pb[j + 1][0] + UPV * pb[j + 1][1]
                dv = math.hypot(pa[j + 1][0] - pa[j][0], pa[j + 1][1] - pa[j][1])
                n_ = (FRONT.nrm(i) * (pa[j + 1][1] - pa[j][1]) - UPV * (pa[j + 1][0] - pa[j][0])) * (-1 if flip else 1)
                uv_ = [(s_acc / uw, v / vh), ((s_acc + L) / uw, v / vh), ((s_acc + L) / uw, (v + dv) / vh), (s_acc / uw, (v + dv) / vh)] if uw else None
                face(bm_, [A0, B0, B1, A1], n_, mat, uv_); v += dv
        s_acc += L


# ---------------------------------------------------------------- the roof and the shell
W_S = [sw(FRONT.n[i][0]) for i in range(FRONT.N)]
ZR = lambda i: 47.6 + 3.2 * W_S[i]                                  # the rim: higher over the south end
DG = lambda i: 13.0 + 13.0 * W_S[i]                                 # the ring of glass: widest over the south end
DR = lambda i: DOUT[i] - 4.2                                        # the rim lies inside the wall's widest line
z_at = lambda i, d: 41.0 + (ZR(i) - 1.0 - 41.0) * (d / DR(i)) ** .85
DB = lambda i: min(DR(i) - .8, 57.4) if south(FRONT.n[i][0] + FRONT.n[i][1]) else min(DR(i) - .8, 48.2)   # the wall behind the last row
top, und, st, sk = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
mid = lambda i, f: (DG(i) + (DR(i) - DG(i)) * f, z_at(i, DG(i) + (DR(i) - DG(i)) * f) + .8)
loftv(top, lambda i: [(DR(i), ZR(i)), mid(i, .75), mid(i, .5), mid(i, .25), mid(i, 0)], 0)
loftv(top, lambda i: [mid(i, 0), (DG(i) * .5, z_at(i, DG(i) * .5) + .7), (0.0, 41.6)], 1)
loftv(und, lambda i: [(0.0, 41.0), (0.0, 41.6)], 3, flip=True)                                              # the white edge of the opening
loftv(und, lambda i: [(0.0, 41.0), (DG(i) * .5, z_at(i, DG(i) * .5)), (DG(i), z_at(i, DG(i)))], 1)
loftv(und, lambda i: [(DG(i), z_at(i, DG(i))), ((DG(i) + DB(i)) / 2, z_at(i, (DG(i) + DB(i)) / 2)), (DB(i), z_at(i, DB(i)))], 0, uw=12.0, vh=12.0)
loftv(und, lambda i: [(DB(i), z_at(i, DB(i)) + .2), (DB(i), 0.0)], 2)                # the dark wall behind the last rows
# the shell: a dark foot, the metal panels leaning out and in again up to the rim; glass on the south end
GLASS_S = lambda i: W_S[i] > .82
shell = lambda i: [(DOUT[i] - 1.6, 0.0), (DOUT[i] - 1.6, 8.6), (DOUT[i], 14.0), (DOUT[i], 30.0), (DOUT[i] - 1.4, 40.5), (DR(i), ZR(i))]
loftv(sk, lambda i: shell(i)[:2], 2)
loftv(sk, lambda i: shell(i)[1:], 0, uw=16.0, vh=8.0, keep=lambda i: not GLASS_S(i))
loftv(sk, lambda i: shell(i)[1:5], 1, uw=16.0, vh=8.0, keep=GLASS_S); loftv(sk, lambda i: shell(i)[4:], 0, uw=16.0, vh=8.0, keep=GLASS_S)
# the ring of struts under the roof's front, the floodlights in pairs
for i in range(FRONT.N):
    a, b = FRONT.P(i, 0, 9.0), FRONT.P(i, 1, 9.0)
    tube(st, a + UPV * 36.6, b + UPV * 36.6, .16, 0, 5, step=99)
    if i % 2 == 0:
        tube(st, a + UPV * 36.6, FRONT.P(i, 0, 9.0) + UPV * z_at(i, 9.0), .22, 0, 6, step=99)
        tube(st, a + UPV * 36.6, FRONT.P(i, 0, 1.0) + UPV * 41.2, .10, 0, 4, step=99); tube(st, a + UPV * 36.6, FRONT.P(i, 0, 20.0) + UPV * z_at(i, 20.0), .10, 0, 4, step=99)
    if i % 4 == 0:
        n_ = FRONT.nrm(i); r_ = Vector((-n_.y, n_.x, 0))
        for e in (-1, 1): obox(st, a + r_ * (e * .9) + UPV * 37.6 - n_ * .3, r_, n_, UPV, .7, .25, .9, 1)
# the golden cockerel on its ball, on the roof over the South Stand
c = Vector((-FX - 6.0, 0, 0)); zc = z_at(min(range(FRONT.N), key=lambda i: (FRONT.n[i][0] - Vector((-FX, 0, 0))).length), 6.0) + .8
tube(st, c + UPV * zc, c + UPV * (zc + 1.4), .22, 2, 6, step=99)
for cc, rr, sc_ in ((UPV * (zc + 2.2), .85, (1, 1, 1)), (UPV * (zc + 3.9), 1.0, (1.5, .7, 1.0)), (UPV * (zc + 5.1) + Vector((1.3, 0, 0)), .55, (1, .7, 1.2)), (UPV * (zc + 4.9) + Vector((-1.6, 0, 0)), .8, (.9, .5, 1.5))):
    res = bmesh.ops.create_icosphere(st, subdivisions=2, radius=rr); bmesh.ops.scale(st, vec=Vector(sc_), verts=res['verts']); bmesh.ops.translate(st, vec=c + cc, verts=res['verts'])
    for f_ in {f_ for v_ in res['verts'] for f_ in v_.link_faces}: f_.material_index = 2
new_obj('Walls', bm, '02_Bowl', [conc, conc_dk, white_p, navy_p, black]); new_obj('Boxes', gl, '02_Bowl', [IM['glass']]); new_obj('Fascias', fs, '02_Bowl', [IM['fascia']])
new_obj('Roof', top, '04_Roof', [roof_wh, roof_gt]); new_obj('RoofUnder', und, '04_Roof', [IM['truss'], roof_gl, black, white_p])
new_obj('RoofSteel', st, '04_Roof', [steel_w, lamp, gold]); new_obj('Shell', sk, '05_Outside', [IM['skin'], IM['atrium'], black])

# ---------------------------------------------------------------- the four screens: 24 x 13.5 m in the south corners, 18.4 x 10.4 m in the north corners
sf_, bm = bmesh.new(), bmesh.new()
for sx, d_, w_, h_, z_ in ((-1, 38.0, 24.0, 13.5, 33.8), (1, 31.0, 18.4, 10.35, 33.6)):
    for sy in (-1, 1):
        c = V(sx * XS, sy * YS) + V(sx, sy).normalized() * (FR + d_); nm = (V(sx * 6.0, 0) - c).normalized(); r = Vector((-nm.y, nm.x, 0))
        screen(sf_, bm, c, nm, w_, h_, z_)
        for e in (-1, 1): tube(bm, c - nm * .5 + r * (e * w_ * .4) + UPV * (z_ + h_), c - nm * .5 + r * (e * w_ * .4) + UPV * (z_ + h_ + 3.0), .2, 0, 6, step=99)
new_obj('ScreenBody', bm, '04_Roof', [black]); SCREEN_FACES = [new_obj('ScreenFace_0', sf_, '04_Roof', [live])]

pitch_side(-37.6, 58.6, 38.6, seat_cols[NV], tunnel_y=FY - .2)
outside(out_d=44.0, under_d=20.0)
for o in list(D.objects):
    if o.type == 'MESH' and not o.data.polygons: D.objects.remove(o, do_unlink=True)
SHOTS = {'tv': ((0.0, 37.0, 17.0), (0.0, -44.0, 14.0), 66), 'north': ((-50.0, 0.0, 16.0), (100.0, 0.0, 18.0), 66), 'south': ((50.0, 0.0, 16.0), (-100.0, 0.0, 20.0), 66),
         'west': ((0.0, -36.0, 14.0), (0.0, 80.0, 20.0), 70), 'se': ((40.0, 30.0, 12.0), (-70.0, -60.0, 26.0), 60), 'air': ((-230.0, -210.0, 180.0), (0.0, 0.0, 14.0), 40),
         'drone': ((-10.0, 10.0, 230.0), (0.0, 0.0, 0.0), 52), 'out': ((-230.0, 60.0, 30.0), (-60.0, 0.0, 26.0), 50), 'out2': ((150.0, 210.0, 40.0), (0.0, 40.0, 24.0), 50)}
