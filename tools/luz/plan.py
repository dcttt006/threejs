# Estádio da Luz (Lisbon, 2003; SL Benfica), the plan tools/ground_build.py builds it from.
# From OSM (the frame), an aerial picture (an oval roof of 260 x 206 m round an opening of 108 x 86 m,
# the four red arches over it meeting at four points 192 x 132 m apart) and the free photos on
# Commons (2005-2024):
#   - a bowl closed at the corners: a lower tier, a short middle tier under a ribbon, a ring of
#     boxes, an upper tier that is highest in the middle of each side and drops towards the corners
#   - red seats with white words in them (on the photos sponsors' names; here the club's)
#   - a pale roof on red steel: a canopy over each side, its ends sweeping round the corners over the
#     lower canopies of the two ends, open air between the roof and the top rows
#   - over each canopy a red arch, hangers from it; a concrete tower under each of the four points
#   - a screen under the roof in two opposite corners
# Estimated: the rows (27, 9 and 23 to 32), the heights (the canopies at 38.5 and 41.5 m, the arches
# to 57 and 62 m), the screens' size. The words in the seats are assumed.
# The frame: +y the west side (the main camera's side, the benches), -y the east side, +x the north end.
STADIUM_NAME = 'EstadioDaLuz'
SUN_AZ, SUN_EL = math.radians(160.0), math.radians(62.0)
SEAT_W = 0.45
FILL = 0.50
FX, FY, FR = 61.5, 40.5, 14.0
XS, YS = FX - FR, FY - FR
FRONT = Ring(rect_nodes(FX, FY, FR, 2.4))
N = FRONT.N
RD, RD2, WH = range(3)
seat_cols = [seat_mat('R', (0.60, 0.032, 0.042)), seat_mat('R2', (0.50, 0.028, 0.036)), seat_mat('W', (0.84, 0.84, 0.82))]
lamp = principled('M_Lamp', (1, 1, 0.96), 0.4, (1, 1, 0.95), 1.0); black = principled('M_Black', (0.012, 0.012, 0.014), 0.7)
red_p = principled('M_Red', (0.62, 0.04, 0.05), 0.5); roof_lt = principled('M_RoofPale', (0.74, 0.75, 0.74), 0.5)
PLAN_SELF_LIT = {'M_Lamp'}
PLAN_FIXED_LIGHT = {'M_truss': 0.78}                               # the pale sheets let the day through
LOW = [(.6 + .8 * k, 1.4 + .8 * k, 1.0 + .34 * (k + 1)) for k in range(27)]                    # to 22.2 m out, 10.2 m up
MID = [(21.4 + .8 * k, 22.2 + .8 * k, 12.5 + .44 * (k + 1)) for k in range(9)]                 # to 28.6 m, 16.5 m
UP = [(27.8 + .8 * k, 28.6 + .8 * k, 20.0 + .50 * (k + 1)) for k in range(32)]                 # to 53.4 m, 36 m
# the upper tier's rows: 32 in the middle of a side, 29 in the middle of an end, 23 at the corners; one number for each stretch between two nodes
XN = sorted({round(q[0].x, 4) for q in FRONT.n if abs(abs(q[0].y) - FY) < 1e-6} | {XS, -XS}); YN = sorted({round(q[0].y, 4) for q in FRONT.n if abs(abs(q[0].x) - FX) < 1e-6} | {YS, -YS})
def cell(v, arr):
    j = min(max(bisect.bisect_right(arr, v) - 1, 0), len(arr) - 2); return (arr[j] + arr[j + 1]) / 2
def nrows(p):
    if abs(p.x) <= XS + 1e-3 and abs(p.y) > YS: return 23 + round(9 * (1 - (cell(p.x, XN) / XS) ** 2))
    if abs(p.y) <= YS + 1e-3 and abs(p.x) > XS: return 23 + round(6 * (1 - (cell(p.y, YN) / YS) ** 2))
    return 23
w_up, w_low = seat_words('BENFICA', 40.0, -40.0, 6, 19), seat_words('SL BENFICA', 43.0, -43.0, 6, 19)
w_n, w_s = seat_words('SLB', 14.0, -14.0, 6, 19), seat_words('SLB', -14.0, 14.0, 6, 19)
red = lambda k, s: RD2 if h01(int(s // 5), k // 3, 11) < .14 else RD
def up_col(p, k, q, s):
    if p.y < -FY and abs(p.x) <= XS and w_up(p.x, k): return WH
    if p.x > FX and abs(p.y) <= YS and w_n(p.y, k): return WH
    if p.x < -FX and abs(p.y) <= YS and w_s(p.y, k): return WH
    return red(k, s)
low_col = lambda p, k, q, s: WH if p.y < -FY and abs(p.x) <= XS and w_low(p.x, k) else red(k, s)
tunnel = lambda p, k: p.y > 0 and abs(p.x) < 3.0 and k < 7
tier('Low', FRONT, LOW, ALL, low_col, gone=tunnel, z0=.34, mouths=((12, 3, 8),), aisle=4)
tier('Mid', FRONT, MID, ALL, lambda p, k, q, s: red(k, s + 3), z0=.44, aisle=4)
tier('Up', FRONT, UP, ALL, up_col, keep=lambda p, k: k < nrows(p), z0=.52, mouths=((6, 3, 8),), aisle=4)
bm, gl, fs = bmesh.new(), bmesh.new(), bmesh.new()
TUN = lambda p: not (p.y > 0 and abs(p.x) < 3.0)
Z_L, Z_M = LOW[-1][2], MID[-1][2]
strip(bm, 0, 0, 1.0, 3, keep=TUN); flat(bm, 0, .6, 1.0, 1)
flat(bm, 22.2, 23.4, Z_L, 1); strip(bm, 23.4, Z_L, 11.3, 3); flat(bm, 21.4, 23.4, 11.3, 3, -UPV); strip(fs, 21.4, 11.3, 12.5, 0, uv_w=48.0); flat(bm, 21.4, 21.6, 12.5, 0)
flat(bm, 28.6, 29.8, Z_M, 1); strip(gl, 29.8, Z_M, 18.8, 0, uv_w=8.0); flat(bm, 27.8, 29.8, 18.8, 3, -UPV); strip(fs, 27.8, 18.8, 20.0, 0, uv_w=48.0); flat(bm, 27.8, 28.0, 20.0, 0)
# behind the upper tier's top row, wherever it lies: a landing out to the back wall, a parapet
D_W = 54.6
PT = lambda i, d: FRONT.n[i % N][0] + FRONT.n[i % N][1] * d
top_of = lambda i: nrows(FRONT.P(i, .5, 32.0))
for i in range(N):
    n_ = top_of(i); dt, zt = 27.8 + .8 * n_, 20.0 + .50 * n_; Z_ = UPV * zt
    a, b, c, e = FRONT.P(i, 0, dt), FRONT.P(i, 1, dt), FRONT.P(i, 1, D_W), FRONT.P(i, 0, D_W)
    face(bm, [a + Z_, b + Z_, c + Z_, e + Z_], UPV, 1); face(bm, [e + Z_, c + Z_, c + Z_ + UPV * 1.1, e + Z_ + UPV * 1.1], -FRONT.nrm(i), 2)
    n2 = top_of(i + 1)
    if n2 != n_:                                                    # the step to the next landing
        z2 = 20.0 + .50 * n2; p0, p1 = PT(i + 1, 27.8 + .8 * max(n_, n2)), PT(i + 1, D_W)
        face(bm, [p0 + Z_, p1 + Z_, p1 + UPV * z2, p0 + UPV * z2], (PT(i, 0) - PT(i + 1, 0)) * (1 if n2 > n_ else -1), 1)
new_obj('Walls', bm, '02_Bowl', [conc, conc_dk, white_p, dark, black]); new_obj('Boxes', gl, '02_Bowl', [IM['glass']]); new_obj('Fascias', fs, '02_Bowl', [IM['fascia']])
# the roof: a canopy over each side whose ends sweep round the corners, a lower one over each end
top, und, st, sk = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
PSI = [math.degrees(math.acos(min(1.0, abs(q[1].y)))) for q in FRONT.n]       # 0 on the sides, 90 on the ends
D_OUT = lambda i: 62.0 + 6.0 * PSI[i % N] / 90.0
HORN = lambda i: min(1.0, max(0.0, (PSI[i % N] - 14.0) / 46.0))
TH = 1.2
def canopy(sel, din, dout, zin, zout):
    for i in range(N):
        j = (i + 1) % N
        if not (sel(i) and sel(j)): continue
        a0, a1, b1, b0 = PT(i, din(i)), PT(j, din(j)), PT(j, dout(j)), PT(i, dout(i))
        A0, A1, B1, B0 = a0 + UPV * zin(i), a1 + UPV * zin(j), b1 + UPV * zout(j), b0 + UPV * zout(i); T = UPV * TH; nm = FRONT.nrm(i)
        face(top, [A0 + T, A1 + T, B1 + T, B0 + T], UPV, 0); face(und, [A0, A1, B1, B0], -UPV, 0, [(q.x / 10.0, q.y / 10.0) for q in (a0, a1, b1, b0)])
        face(und, [A0, A1, A1 + T, A0 + T], -nm, 1); face(und, [B0, B1, B1 + T, B0 + T], nm, 1)
        if not sel(i - 1): face(und, [A0, B0, B0 + T, A0 + T], PT(i - 1, 0) - PT(i, 0), 1)
        if not sel(j + 1): face(und, [A1, B1, B1 + T, A1 + T], PT(j + 1, 0) - PT(j, 0), 1)
Z_E, Z_S = 38.5, 41.5
canopy(lambda i: PSI[i % N] >= 14.0, lambda i: -3.0, D_OUT, lambda i: Z_E, lambda i: Z_E - .9)
canopy(lambda i: PSI[i % N] <= 60.5, lambda i: -3.0 + HORN(i) * (D_OUT(i) + 2.6), D_OUT, lambda i: Z_S + 3.0 * HORN(i), lambda i: Z_S - 1.0 + 3.0 * HORN(i))
wall(st, -2.2, Z_E - .6, Z_E - .1, 1, keep=lambda p: abs(p.y) < YS and int((p.y + 100) // 6) % 2 == 0, outward=False)
wall(st, -2.2, Z_S - .6, Z_S - .1, 1, keep=lambda p: abs(p.x) < XS and int((p.x + 100) // 6) % 2 == 0, outward=False)
# the four arches, the hangers from them, a tower under each point where two meet
AX, AY, Z_SP = 98.0, 66.0, 45.0
def arch(p0, p1, rise, ks, z_roof, n_=18):
    pts = [p0.lerp(p1, k / n_) + UPV * (Z_SP + rise * (1 - (2 * k / n_ - 1) ** 2)) for k in range(n_ + 1)]; t = (p1 - p0).normalized()
    for k in range(n_): tube(st, pts[k], pts[k + 1], 1.1, 0, 8, step=99)
    for k in ks:
        for e in (-1, 1): tube(st, pts[k], Vector((pts[k].x, pts[k].y, z_roof)) + t * (e * 3.2), .17, 0, 5, step=99)
for sy in (-1, 1): arch(V(-AX, sy * AY), V(AX, sy * AY), 17.0, (5, 7, 9, 11, 13), Z_S + TH - .5)
for sx in (-1, 1): arch(V(sx * AX, -AY), V(sx * AX, AY), 12.0, (6, 9, 12), Z_E + TH - .6)
for sx in (-1, 1):
    for sy in (-1, 1): abox(st, sx * AX - 2.6, sx * AX + 2.6, sy * AY - 2.6, sy * AY + 2.6, 0, Z_SP + .4, 2)
# outside: the wall behind the top rows, red struts from it up to the roof's rim
rim = lambda p: 20.0 + .50 * nrows(p) + 1.1
wall(sk, D_W + .3, 0, rim, 0, uv=12.0)
for i in range(0, N, 4):
    zr = (Z_S - 1.0) if PSI[i] <= 14.0 else (Z_E - .9)
    tube(st, PT(i, D_W + .5) + UPV * 15.0, PT(i, D_OUT(i) - .8) + UPV * (zr - .1), .32, 0, 6, step=99)
new_obj('Roof', top, '04_Roof', [roof_lt]); new_obj('RoofUnder', und, '04_Roof', [IM['truss'], red_p]); new_obj('RoofSteel', st, '04_Roof', [red_p, lamp, conc]); new_obj('Shell', sk, '05_Outside', [IM['skin']])
sf_, bm = bmesh.new(), bmesh.new()
for sx, sy in ((-1, -1), (1, 1)):
    n_ = V(sx, sy).normalized(); c = V(sx * XS, sy * YS) + n_ * (FR + 39.0); screen(sf_, bm, c, -n_, 11.0, 6.2, 31.0)
    r_ = Vector((-n_.y, n_.x, 0))
    for e in (-1, 1): tube(bm, c + n_ * .5 + r_ * (e * 4.0) + UPV * 37.4, c + n_ * .5 + r_ * (e * 4.0) + UPV * 38.1, .16, 0, 5, step=99)
new_obj('ScreenBody', bm, '04_Roof', [black]); SCREEN_FACES = [new_obj('ScreenFace_0', sf_, '04_Roof', [live])]
pitch_side(-37.6, 58.6, 38.6, seat_cols[RD], tunnel_y=FY - .2)
outside(out_d=70.0, under_d=20.0)
for o in list(D.objects):
    if o.type == 'MESH' and not o.data.polygons: D.objects.remove(o, do_unlink=True)
SHOTS = {'tv': ((0.0, 37.0, 16.0), (0.0, -44.0, 10.0), 66), 'north': ((-50.0, 0.0, 14.0), (100.0, 0.0, 16.0), 66), 'corner': ((35.0, 28.0, 5.0), (-80.0, -62.0, 26.0), 62), 'air': ((-240.0, -220.0, 180.0), (0.0, 0.0, 14.0), 40)}
