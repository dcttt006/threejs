# The Etihad Stadium (Manchester, 2002; Manchester City), the plan tools/ground_build.py builds it from.
# From OSM (the bowl's outline, the four stands 60 to 77 m deep) and what is known of the ground: a bowl
# of two tiers all round with a third over both sides and both ends (the South Stand's since 2015, the
# north's since 2026), lower in the corners where the round ramp towers stand outside; sky-blue seats,
# MAN CITY in white in the East Stand; the roof highest over the sides, hung from masts on cables.
# Estimated: the rows, the heights, the boards. The ends stand further back than in Manchester: the
# game clears 9 m behind each goal.
# The frame: +y the Colin Bell Stand (the main camera's side), -y the East Stand, +x the north.
STADIUM_NAME = 'EtihadStadium'
SUN_AZ, SUN_EL = math.radians(125.0), math.radians(42.0)           # an afternoon in spring: from the south-west
FRONT = Ring(rect_nodes(61.5, 40.5, 22.0, 3.0))
B1, B2, WH, NV = range(4)
seat_cols = [seat_mat('B', (0.26, 0.52, 0.80)), seat_mat('B2', (0.20, 0.44, 0.72)), seat_mat('W', (0.82, 0.82, 0.80)), seat_mat('N', (0.03, 0.07, 0.18))]
lamp = principled('M_Lamp', (1, 1, 0.96), 0.4, (1, 1, 0.95), 1.0); blue_p = principled('M_BluePaint', (0.20, 0.42, 0.68), 0.7)
PLAN_SELF_LIT = {'M_Lamp'}
CXR, CYR = 61.5 - 22.0, 40.5 - 22.0
def corner(p):
    # 0 on the straights, rising to 1 in the middle of a corner
    return min(1.0, min(max(0.0, abs(p.x) - CXR), max(0.0, abs(p.y) - CYR)) / 16.0)
N3 = lambda p: round(27 * (1 - corner(p)) ** 1.5)                   # the third tier's rows: none in the corners

mancity = seat_words('MAN CITY', 40.0, -40.0, 4, 22)
def colour(p, k, q, s):
    return B2 if h01(int(s // 6), k // 2, 3) < .25 else B1
def colour_up(p, k, q, s):
    if p.y < -60 and abs(p.x) < 42 and mancity(p.x, k): return WH
    return colour(p, k, q, s)

LOW = [(.6 + .8 * k, 1.4 + .8 * k, 0.9 + .36 * (k + 1)) for k in range(26)]                    # to 21.4 m out, 10.3 m up
MID = [(23.0 + .8 * k, 23.8 + .8 * k, 13.2 + .5 * (k + 1)) for k in range(14)]                 # to 34.2 m, 20.2 m
UP = [(36.4 + .8 * k, 37.2 + .8 * k, 23.6 + .64 * (k + 1)) for k in range(27)]                 # to 58 m, 40.9 m
tunnel = lambda p, k: p.y > 0 and abs(p.x) < 3.0 and k < 8
tier('Low', FRONT, LOW, ALL, colour, gone=tunnel, z0=.36, mouths=((12, 4, 9),), aisle=3)
tier('Mid', FRONT, MID, ALL, colour, z0=.5, aisle=3)
tier('Up', FRONT, UP, ALL, colour_up, keep=lambda p, k: k < N3(p), z0=.64, mouths=((8, 4, 9),), aisle=3)

bm, gl, fs = bmesh.new(), bmesh.new(), bmesh.new()
TUN = lambda p: not (p.y > 0 and abs(p.x) < 3.0)
strip(bm, 0, 0, 0.9, 1, keep=TUN)
Z_L, Z_M = LOW[-1][2], MID[-1][2]
flat(bm, 21.4, 21.9, Z_L, 0); strip(fs, 21.85, Z_L, Z_L + 1.0, 0, uv_w=48.0); strip(gl, 22.2, Z_L + 1.0, 12.8, 0, uv_w=8.0)
flat(bm, 21.9, 23.0, 12.8, 2, -UPV); strip(fs, 22.95, 12.6, 13.8, 0, uv_w=48.0); flat(bm, 21.9, 23.0, 13.2, 0)
flat(bm, 34.2, 34.8, Z_M, 0); strip(fs, 34.75, Z_M, Z_M + 1.0, 0, uv_w=48.0); strip(gl, 35.1, Z_M + 1.0, 23.2, 0, uv_w=8.0)
flat(bm, 34.8, 36.4, 23.2, 2, -UPV); strip(fs, 36.35, 23.0, 24.2, 0, uv_w=48.0); flat(bm, 34.8, 36.4, 23.6, 0)
# the top behind the third tier and the outside: glass and cladding, as high as the tier before it
D_O = 61.0
top_z = lambda p: 24.6 + .64 * N3(p) + 1.2
for i in range(FRONT.N):
    m = FRONT.P(i, .5, 40); n = N3(m)
    d_t = UP[n - 1][1] if n else 36.4; z_t = UP[n - 1][2] if n else 23.6
    a, b, a2, b2 = FRONT.P(i, 0, d_t), FRONT.P(i, 1, d_t), FRONT.P(i, 0, D_O), FRONT.P(i, 1, D_O)
    face(bm, [a + UPV * z_t, b + UPV * z_t, b2 + UPV * z_t, a2 + UPV * z_t], UPV, 0)
    L_ = (b2 - a2).length
    face(bm, [a2, b2, b2 + UPV * (z_t + 1.2), a2 + UPV * (z_t + 1.2)], FRONT.nrm(i), 3, [(0, 0), (L_ / 8, 0), (L_ / 8, (z_t + 1.2) / 8), (0, (z_t + 1.2) / 8)])
    face(bm, [a2 + UPV * z_t, b2 + UPV * z_t, b2 + UPV * (z_t + 1.2), a2 + UPV * (z_t + 1.2)], -FRONT.nrm(i), 2)
# the round ramp towers outside the corners and the sides
for sx in (-1, 1):
    for sy in (-1, 1):
        for cx_, cy_ in ((sx * 96.0, sy * 82.0), (sx * 112.0, sy * 52.0)):
            pts_ = [(cx_ + 9.5 * math.cos(2 * math.pi * k / 20), cy_ + 9.5 * math.sin(2 * math.pi * k / 20)) for k in range(20)]
            prism_poly(bm, pts_, 0, 30.0, 5, 1)
new_obj('Walls', bm, '02_Bowl', [conc, conc_dk, white_p, IM['skin'], blue_p, conc]); new_obj('Boxes', gl, '02_Bowl', [IM['glass']]); new_obj('Fascias', fs, '02_Bowl', [IM['fascia']])

# ---------------------------------------------------------------- the roof: highest over the sides and the ends, dipping in the corners
top, un, st = bmesh.new(), bmesh.new(), bmesh.new()
zf = lambda p: 45.0 - 13.0 * corner(p) ** 1.3
zb = lambda p: 48.5 - 13.0 * corner(p) ** 1.3
roof(top, un, 9.0, zf, D_O + 3, zb)
wall(st, 9.4, lambda p: zf(p) - .8, lambda p: zf(p) - .1, 1, outward=False)
# the masts and their cables
for sx in (-1, 1):
    for sy in (-1, 1):
        for mx, my in ((sx * 86.0, sy * 92.0), (sx * 118.0, sy * 60.0), (sx * 40.0, sy * 106.0)):
            foot, head = V(mx, my, 0), V(mx * .97, my * .97, 68.0)
            tube(st, foot, head, 1.0, 0, 8, step=99)
            for k in (-1, 0, 1):
                t = V(mx * .62 + k * 14 * (1 if abs(my) > abs(mx) else 0), my * .62 + k * 14 * (0 if abs(my) > abs(mx) else 1), 0)
                tube(st, head, t + UPV * (zf(t) + 1.2), .12, 0, 4, step=99)
new_obj('RoofTop', top, '04_Roof', [roof_m]); new_obj('RoofUnder', un, '04_Roof', [IM['truss'], white_p]); new_obj('RoofSteel', st, '04_Roof', [steel_w, lamp])

sf_, bm = bmesh.new(), bmesh.new()
for sx in (-1, 1):
    screen(sf_, bm, (sx * 82.0, -62.5), (-sx * .74, .67), 15.0, 8.0, 24.5)
new_obj('ScreenBody', bm, '04_Roof', [body_mat]); SCREEN_FACES = [new_obj('ScreenFace_0', sf_, '04_Roof', [live])]

pitch_side(-37.3, 58.6, 37.6, seat_cols[B1], tunnel_y=40.3)
outside(out_d=74.0, under_d=18.0)
SHOTS = {'tv': ((0.0, 66.0, 22.0), (0.0, -40.0, 14.0), 52), 'kop': ((-40.0, 10.0, 12.0), (90.0, -6.0, 20.0), 70)}
