# Stayen (Sint-Truiden; STVV; rebuilt 2008-2011), the plan tools/ground_build.py builds it from.
# From OSM (the frame), an aerial picture (four separate stands: the deep east stand of 33 m, the north
# stand of 24 m, the shallow west stand before the hotel, the small south stand of 12 m) and the free
# photos on Commons (2016-2026):
#   - yellow seats with patches of blue ones in every stand
#   - the east stand one deep tier under a roof on dark steel trusses; the west stand a lower tier,
#     boxes and a few rows over them, the red-brown hotel behind and over it, red towers at its ends
#   - open corners
# Estimated: the rows (30 east, 22 north, 12 and 6 west, 10 south), the heights. The screen on the
# south stand's roof is assumed: no photo showed where the ground's screen stands.
# The frame: +y the west stand with the hotel (the main camera's side, the benches), -y the east stand,
# +x the north stand, -x the south stand.
STADIUM_NAME = 'StayenStadium'
SUN_AZ, SUN_EL = math.radians(134.0), math.radians(46.0)
FILL = 0.40
FX, FY = 61.5, 40.5
FRONT = Ring(rect_nodes(FX, FY, 2.0, 2.4))
YE, BL = range(2)
seat_cols = [seat_mat('Y', (0.86, 0.62, 0.04)), seat_mat('B', (0.03, 0.10, 0.42))]
lamp = principled('M_Lamp', (1, 1, 0.96), 0.4, (1, 1, 0.95), 1.0); black = principled('M_Black', (0.012, 0.012, 0.014), 0.7)
blue_p = principled('M_BluePaint', (0.03, 0.10, 0.36), 0.7); brick = principled('M_Brick', (0.50, 0.12, 0.06), 0.85); roof_g = principled('M_RoofGrey', (0.52, 0.53, 0.54), 0.6)
PLAN_SELF_LIT = {'M_Lamp'}
PLAN_FIXED_LIGHT = {'M_truss': 0.40}
east = lambda p: p.y < -FY and -55.0 < p.x < 58.0
west = lambda p: p.y > FY and abs(p.x) < 52.0
north = lambda p: p.x > FX and -37.0 < p.y < 33.0
south = lambda p: p.x < -FX and abs(p.y) < 32.0
NR = lambda p: 30 if east(p) else 22 if north(p) else 12 if west(p) else 10 if south(p) else 0
def col(p, k, q, s): return BL if h01(int(s // 4.5), k // 4, 13) < .34 else YE
LOW = [(.6 + .8 * k, 1.4 + .8 * k, 1.0 + .42 * (k + 1)) for k in range(30)]                    # the east stand: to 24.6 m out, 13.6 m up
WUP = [(9.4 + .8 * k, 10.2 + .8 * k, 9.6 + .5 * (k + 1)) for k in range(6)]
tunnel = lambda p, k: p.y > 0 and abs(p.x) < 3.0 and k < 6
tier('Low', FRONT, LOW, ('S', 'E'), col, keep=lambda p, k: k < NR(p), gone=tunnel, z0=.42, mouths=((7, 3, 6),), aisle=6)
tier('WestUp', FRONT, WUP, ('S',), col, keep=lambda p, k: west(p), z0=.5, aisle=6)
bm, gl, fs = bmesh.new(), bmesh.new(), bmesh.new()
TUN = lambda p: not (p.y > 0 and abs(p.x) < 3.0)
anyst = lambda p: NR(p) > 0
strip(bm, 0, 0, 1.0, 3, keep=lambda p: TUN(p) and anyst(p)); flat(bm, 0, .6, 1.0, 3, keep=anyst)
for reg, n_ in ((east, 30), (north, 22), (south, 10)):
    d_, z_ = .6 + .8 * n_, LOW[n_ - 1][2]
    flat(bm, d_, d_ + 1.4, z_, 1, keep=reg); strip(bm, d_ + 1.4, z_, z_ + 3.0, 3, keep=reg)
ZW = LOW[11][2]
flat(bm, 10.2, 11.4, ZW, 1, keep=west); strip(gl, 11.4, ZW, 9.0, 0, keep=west, uv_w=8.0); flat(bm, 9.2, 11.4, 8.6, 4, -UPV, keep=west); strip(fs, 9.2, 8.6, 9.6, 0, keep=west, uv_w=48.0)
strip(gl, 14.4, WUP[-1][2], 15.0, 0, keep=west, uv_w=8.0)
def prof(n_): return [(0, 0), (0, 1.0)] + [(.6 + .8 * (k + 1), 1.0 + .42 * (k + 1)) for k in range(n_)] + [(2.0 + .8 * n_, 1.0 + .42 * n_ + 3.0), (2.0 + .8 * n_, 0)]
for x in (-55.0, 58.0): xprism(bm, x - .2, x + .2, [(-FY - d_, z) for d_, z in prof(30)], 3)
for x in (-52.0, 52.0): xprism(bm, x - .2, x + .2, [(FY + d_, z) for d_, z in prof(12)], 3)
for y in (-37.0, 33.0): end_wall(bm, FX, FX + 1, y - .2, y + .2, prof(22), 3, axis='y')
for y in (-32.0, 32.0): end_wall(bm, -FX, -FX - 1, y - .2, y + .2, prof(10), 3, axis='y')
new_obj('Walls', bm, '02_Bowl', [conc, conc_dk, white_p, blue_p, black]); new_obj('Boxes', gl, '02_Bowl', [IM['glass']]); new_obj('Fascias', fs, '02_Bowl', [IM['fascia']])
top, und, st, sk = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
rk = lambda f, m: (lambda p: f(p))
roof(top, und, 1.5, 18.6, 34.0, 17.4, keep=lambda p: p.y < -FY and -57.0 < p.x < 60.0, th=.6, uv=8.0); wall(st, 1.8, 17.8, 18.5, 1, keep=east, outward=False)
roof(top, und, 1.0, 15.2, 25.0, 14.2, keep=lambda p: p.x > FX and -39.0 < p.y < 35.0, th=.5, uv=8.0)
roof(top, und, 1.0, 16.0, 15.0, 16.6, keep=lambda p: p.y > FY and abs(p.x) < 54.0, th=.5, uv=8.0)
roof(top, und, .5, 8.6, 11.5, 8.0, keep=lambda p: p.x < -FX and abs(p.y) < 34.0, th=.4, uv=8.0)
wall(sk, 26.0, 0, 16.6, 1, keep=lambda p: p.y < -FY and -55.0 < p.x < 58.0); wall(sk, 19.6, 0, 13.2, 1, keep=north); wall(sk, 10.0, 0, 7.2, 1, keep=south)
prism_poly(sk, [(-58.0, FY + 15.0), (58.0, FY + 15.0), (58.0, FY + 44.0), (-58.0, FY + 44.0)], 0, 19.5, 0, 2)        # the hotel behind the west stand
for sx in (-1, 1): prism_poly(sk, [(sx * 52.5, FY + 1.0), (sx * 62.0, FY + 1.0), (sx * 62.0, FY + 15.0), (sx * 52.5, FY + 15.0)], 0, 18.0, 3, 2)   # the red towers at its ends
new_obj('Roof', top, '04_Roof', [roof_g]); new_obj('RoofUnder', und, '04_Roof', [IM['truss'], black]); new_obj('RoofSteel', st, '04_Roof', [steel_w, lamp]); new_obj('Facade', sk, '05_Outside', [IM['skin'], conc, roof_g, brick])
sf_, bm = bmesh.new(), bmesh.new()
screen(sf_, bm, V(-FX - 9.0, 0), V(1, 0), 8.0, 4.5, 9.4, legs=1.0)
new_obj('ScreenBody', bm, '04_Roof', [black]); SCREEN_FACES = [new_obj('ScreenFace_0', sf_, '04_Roof', [live])]
pitch_side(-37.6, 58.6, 38.6, seat_cols[BL], tunnel_y=FY - .2)
outside(out_d=46.0, under_d=12.0)
for o in list(D.objects):
    if o.type == 'MESH' and not o.data.polygons: D.objects.remove(o, do_unlink=True)
SHOTS = {'tv': ((0.0, 37.0, 12.0), (0.0, -44.0, 7.0), 66), 'north': ((-50.0, 0.0, 10.0), (100.0, 0.0, 6.0), 66), 'air': ((-170.0, 170.0, 120.0), (0.0, 0.0, 6.0), 40)}
