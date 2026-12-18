# Allianz Stadium (Juventus Stadium, Turin, 2011; Juventus), the plan tools/ground_build.py builds it from.
# From OSM (the frame), an aerial picture (the roof a rounded rectangle of 210 x 177 m round an opening
# of 122 x 86 m, its radial ribs, the two pylons kept from the Stadio delle Alpi beyond both ends and
# their cables to the opening's corners) and the free photos on Commons (2011-2021):
#   - a lower tier all round, a band of boxes, an upper tier over its back rows
#   - white seats with clusters of black and grey ones; three golden stars in the east side's lower tier
#   - a white roof on steel ribs, its front edge over the first rows, the lamps along it
#   - outside: bands of pale metal; the two A-shaped pylons of 86 m, white with a red top
# Estimated: the rows (26 and 18), the heights (the roof at 30 to 33.5 m), the screens (one under the
# roof over each goal: their place and size are assumed).
# The frame: +y the west stand (the main camera's side, the benches), -y the east stand with the
# stars, +x the north end.
STADIUM_NAME = 'JuventusStadium'
SUN_AZ, SUN_EL = math.radians(128.0), math.radians(46.0)
FILL = 0.46
FX, FY, FR = 61.5, 40.5, 10.0
XS = FX - FR
FRONT = Ring(rect_nodes(FX, FY, FR, 2.4))
WH, BK, GY, YE = range(4)
seat_cols = [seat_mat('W', (0.80, 0.80, 0.78)), seat_mat('K', (0.03, 0.03, 0.035)), seat_mat('G', (0.30, 0.30, 0.31)), seat_mat('Y', (0.85, 0.62, 0.05))]
lamp = principled('M_Lamp', (1, 1, 0.96), 0.4, (1, 1, 0.95), 1.0); black = principled('M_Black', (0.012, 0.012, 0.014), 0.7); red_p = principled('M_Red', (0.60, 0.04, 0.05), 0.6)
PLAN_SELF_LIT = {'M_Lamp'}
PLAN_FIXED_LIGHT = {'M_truss': 0.66}                               # the white roof lets light through
STAR = [(math.sin(math.pi * j / 5) * (8.6 if j % 2 == 0 else 3.4), math.cos(math.pi * j / 5) * (8.6 if j % 2 == 0 else 3.4)) for j in range(10)]
def star(p, k):
    if not (p.y < -FY and abs(p.x) < 36): return False
    cx = 24.0 * round(p.x / 24.0)
    return inside_poly(p.x - cx, (k - 13) * 1.15, STAR)
def mosaic(k, s):
    h = h01(int(s // 1.9), k // 2, 5); return BK if h < .26 else GY if h < .34 else WH
LOW = [(.6 + .8 * k, 1.4 + .8 * k, 1.0 + .36 * (k + 1)) for k in range(26)]                    # to 21.4 m out, 10.4 m up
UP = [(19.6 + .8 * k, 20.4 + .8 * k, 14.0 + .58 * (k + 1)) for k in range(18)]                 # to 34 m, 24.4 m
tunnel = lambda p, k: p.y > 0 and abs(p.x) < 3.0 and k < 8
tier('Low', FRONT, LOW, ALL, lambda p, k, q, s: YE if star(p, k) else mosaic(k, s), gone=tunnel, z0=.36, mouths=((12, 3, 8),), aisle=4)
tier('Up', FRONT, UP, ALL, lambda p, k, q, s: mosaic(k, s + 7), z0=.58, mouths=((6, 3, 8),), aisle=4)
bm, gl, fs = bmesh.new(), bmesh.new(), bmesh.new()
TUN = lambda p: not (p.y > 0 and abs(p.x) < 3.0)
Z_L, Z_U = LOW[-1][2], UP[-1][2]
strip(bm, 0, 0, 1.0, 4, keep=TUN); flat(bm, 0, .6, 1.0, 4)
flat(bm, 21.4, 23.0, Z_L, 1); strip(gl, 23.0, Z_L, 12.8, 0, uv_w=8.0); flat(bm, 19.4, 23.0, 12.8, 4, -UPV)
strip(fs, 19.4, 12.8, 14.0, 0, uv_w=48.0); flat(bm, 19.4, 19.6, 14.0, 0)
flat(bm, 34.0, 35.4, Z_U, 1); strip(bm, 35.4, Z_U, 32.6, 1)
new_obj('Walls', bm, '02_Bowl', [conc, conc_dk, white_p, dark, black]); new_obj('Boxes', gl, '02_Bowl', [IM['glass']]); new_obj('Fascias', fs, '02_Bowl', [IM['fascia']])
# the roof, the lamps along its front, the shell
top, und, st, sk = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
D_O = 45.0
roof(top, und, 0.0, 30.0, D_O, 33.5, th=.6, uv=10.0); wall(st, .4, 29.1, 29.9, 1, outward=False); wall(sk, D_O, 0, 33.6, 0, uv=12.0)
# the two pylons beyond the ends, their cables to the opening's corners
for sx in (-1, 1):
    apex = Vector((sx * (FX + D_O + 30.0), 0, 86.0))
    for sy in (-1, 1):
        foot = Vector((sx * (FX + D_O + 16.0), sy * 15.0, 0)); mid = foot.lerp(apex, .72)
        tube(st, foot, mid, 1.3, 0, 8, step=99); tube(st, mid, apex, 1.3, 2, 8, step=99)
        tube(st, apex, Vector((sx * (FX - 2.0), sy * (FY - 2.0), 31.0)), .16, 0, 5, step=99); tube(st, apex, Vector((sx * (FX + 20.0), sy * 62.0, 33.2)), .12, 0, 5, step=99)
    tube(st, apex, Vector((sx * (FX + D_O + 70.0), 0, 0)), .2, 0, 5, step=99)
new_obj('Roof', top, '04_Roof', [white_p]); new_obj('RoofUnder', und, '04_Roof', [IM['truss'], steel_w]); new_obj('RoofSteel', st, '04_Roof', [white_p, lamp, red_p]); new_obj('Shell', sk, '05_Outside', [IM['skin']])
sf_, bm = bmesh.new(), bmesh.new()
for sx in (-1, 1):
    c = V(sx * (FX + 6.0), 0); screen(sf_, bm, c, V(-sx, 0), 14.0, 7.9, 20.9)
    for e in (-1, 1): tube(bm, c + V(sx * .5, e * 5.0, 28.8), c + V(sx * .5, e * 5.0, 30.4), .16, 0, 5, step=99)
new_obj('ScreenBody', bm, '04_Roof', [black]); SCREEN_FACES = [new_obj('ScreenFace_0', sf_, '04_Roof', [live])]
pitch_side(-37.6, 58.6, 38.6, seat_cols[BK], tunnel_y=FY - .2)
OSM['buildings'] = [b for b in OSM['buildings'] if not inside_poly(0.0, 0.0, [tuple(q) for q in b['pts']])]      # the podium OSM draws round the whole ground
outside(out_d=52.0, under_d=20.0)
for o in list(D.objects):
    if o.type == 'MESH' and not o.data.polygons: D.objects.remove(o, do_unlink=True)
SHOTS = {'tv': ((0.0, 37.0, 16.0), (0.0, -44.0, 10.0), 66), 'north': ((-50.0, 0.0, 14.0), (100.0, 0.0, 14.0), 66), 'air': ((-230.0, -210.0, 170.0), (0.0, 0.0, 14.0), 40)}
