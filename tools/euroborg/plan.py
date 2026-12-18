# The Euroborg (Groningen, 2006; FC Groningen), the plan tools/ground_build.py builds it from.
# From OSM (the frame), an aerial picture (a white roof of 198 x 160 m with cut corners round an opening
# of 128 x 92 m, the building along the west side) and the free photos on Commons (2006-2021):
#   - bright green seats in a bowl closed at the corners: a lower tier, over its back rows a shallow
#     upper tier before a row of boxes
#   - a flat roof on dark green steel, the racks of floodlights standing on its front edge
#   - a screen under the roof in two opposite corners
#   - outside: white walls on a dark foot
# Estimated: the rows (19 and 7), the heights (the roof at 18.6 m), the screens' size. FC GRONINGEN in
# white in the east side's seats is assumed.
# The frame: +y the west side (the main camera's side, the benches), -y the east side, +x the north end.
STADIUM_NAME = 'EuroborgStadium'
SUN_AZ, SUN_EL = math.radians(146.0), math.radians(44.0)
FILL = 0.42
FX, FY, FR = 61.5, 40.5, 14.0
FRONT = Ring(rect_nodes(FX, FY, FR, 2.4))
GN, GN2, WH = range(3)
seat_cols = [seat_mat('G', (0.05, 0.50, 0.14)), seat_mat('G2', (0.04, 0.43, 0.12)), seat_mat('W', (0.84, 0.84, 0.82))]
lamp = principled('M_Lamp', (1, 1, 0.96), 0.4, (1, 1, 0.95), 1.0); black = principled('M_Black', (0.012, 0.012, 0.014), 0.7); green_p = principled('M_GreenPaint', (0.04, 0.30, 0.12), 0.7)
PLAN_SELF_LIT = {'M_Lamp'}
PLAN_FIXED_LIGHT = {'M_truss': 0.40}
words = seat_words('FC GRONINGEN', 44.0, -44.0, 4, 11)
def col(p, k, q, s):
    if p.y < -FY and abs(p.x) < 46 and words(p.x, k): return WH
    return GN2 if h01(int(s // 6), k // 2, 9) < .2 else GN
LOW = [(.6 + .8 * k, 1.4 + .8 * k, 1.0 + .40 * (k + 1)) for k in range(19)]                    # to 15.8 m out, 8.6 m up
UP = [(14.4 + .8 * k, 15.2 + .8 * k, 11.2 + .50 * (k + 1)) for k in range(7)]                  # to 20 m, 14.7 m
tunnel = lambda p, k: p.y > 0 and abs(p.x) < 3.0 and k < 7
tier('Low', FRONT, LOW, ALL, col, gone=tunnel, z0=.40, mouths=((9, 3, 8),), aisle=4)
tier('Up', FRONT, UP, ALL, lambda p, k, q, s: GN, z0=.50, aisle=4)
bm, gl, fs = bmesh.new(), bmesh.new(), bmesh.new()
TUN = lambda p: not (p.y > 0 and abs(p.x) < 3.0)
Z_L, Z_U = LOW[-1][2], UP[-1][2]
strip(bm, 0, 0, 1.0, 3, keep=TUN); flat(bm, 0, .6, 1.0, 3)
flat(bm, 15.8, 17.4, Z_L, 1); strip(bm, 17.4, Z_L, 10.0, 4); flat(bm, 14.2, 17.4, 10.0, 4, -UPV)
strip(fs, 14.2, 10.0, 11.2, 0, uv_w=48.0); flat(bm, 14.2, 14.4, 11.2, 0)
flat(bm, 20.0, 20.4, Z_U, 1); strip(gl, 20.4, Z_U, 17.6, 0, uv_w=8.0); strip(bm, 20.4, 17.6, 18.6, 3)
new_obj('Walls', bm, '02_Bowl', [conc, conc_dk, white_p, green_p, black]); new_obj('Boxes', gl, '02_Bowl', [IM['glass']]); new_obj('Fascias', fs, '02_Bowl', [IM['fascia']])
top, und, st, sk = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
D_O = 39.0
roof(top, und, 1.0, 18.6, D_O, 19.8, th=.7, uv=10.0); wall(sk, D_O, 3.6, 20.6, 0, uv=12.0); wall(sk, D_O - .6, 0, 3.6, 1, uv=12.0)
for i in range(0, FRONT.N, 5):                                      # the racks of floodlights on the roof's front edge
    if FRONT.side(i) != 'S': continue
    a = FRONT.P(i, 0, 2.6); n_ = FRONT.nrm(i); r_ = Vector((-n_.y, n_.x, 0))
    for e in (-1, 1): tube(st, a + r_ * (e * 2.0) + UPV * 19.3, a + r_ * (e * 2.0) + UPV * 23.6, .12, 0, 4, step=99)
    obox(st, a + UPV * 22.6 - n_ * .2, r_, n_, UPV, 2.6, .2, 1.1, 1)
new_obj('Roof', top, '04_Roof', [white_p]); new_obj('RoofUnder', und, '04_Roof', [IM['truss'], green_p]); new_obj('RoofSteel', st, '04_Roof', [steel_w, lamp]); new_obj('Shell', sk, '05_Outside', [IM['skin'], conc_dk])
sf_, bm = bmesh.new(), bmesh.new()
for sx, sy in ((1, -1), (-1, 1)):
    c = V(sx * (FX - FR), sy * (FY - FR)) + V(sx, sy).normalized() * (FR + 3.0); screen(sf_, bm, c, (-c).normalized(), 8.0, 4.5, 13.6)
new_obj('ScreenBody', bm, '04_Roof', [black]); SCREEN_FACES = [new_obj('ScreenFace_0', sf_, '04_Roof', [live])]
pitch_side(-37.6, 58.6, 38.6, seat_cols[GN], tunnel_y=FY - .2)
outside(out_d=46.0, under_d=20.0)
bm = bmesh.new(); prism_poly(bm, [(-66.0, FY + D_O), (62.0, FY + D_O), (48.0, FY + D_O + 34.0), (-56.0, FY + D_O + 34.0)], 0, 23.0, 0, 1)      # the building along the west side
new_obj('WestBuilding', bm, '05_Outside', [IM['skin'], conc_dk])
for o in list(D.objects):
    if o.type == 'MESH' and not o.data.polygons: D.objects.remove(o, do_unlink=True)
SHOTS = {'tv': ((0.0, 37.0, 13.0), (0.0, -44.0, 7.0), 66), 'north': ((-50.0, 0.0, 10.0), (100.0, 0.0, 8.0), 66), 'air': ((-200.0, -190.0, 140.0), (0.0, 0.0, 8.0), 40)}
