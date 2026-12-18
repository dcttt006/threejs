# Signal Iduna Park (Westfalenstadion, Dortmund, 1974, grown to 2003; Borussia Dortmund), the plan
# tools/ground_build.py builds it from. From OSM (the frame), an aerial picture (a roof of 235 x 189 m
# with cut corners round an opening of 119 x 74 m, the four girders over it and the eight yellow pylons
# at their ends, the fields of solar panels and the club's ring in them on the north roof) and the free
# photos on Commons (2006-2022):
#   - the south stand, the Yellow Wall: one bank from the pitch to the roof, wider above where it takes
#     in the corners. In the league it is a terrace; here it has the seats of the European nights
#   - the north, east and west stands: a lower tier on the straight sides only (the corners below stay
#     open), a ribbon and boxes, an upper tier that runs on round the north corners
#   - anthracite seats, the lower tiers of the east and west stands black with slanting yellow blocks
#   - a dark roof on yellow steel with a yellow edge, GELBE WAND - SUEDTRIBUENE DORTMUND along the south one
#   - over each roof a white lattice girder between two yellow pylons of 62 m: a mast, a strut out to a
#     knee beyond the roof's edge and a leg down from it
# Estimated: the rows (27 and 37, the south bank 65), the heights (the roof at 40 m), the screens
# (one in each open corner: their place and size are assumed).
# The frame (half a turn from OSM's): +x the south stand, -x the north stand, +y the east stand (the
# main camera's side, the benches), -y the west stand.
STADIUM_NAME = 'SignalIdunaPark'
SUN_AZ, SUN_EL = math.radians(38.0), math.radians(54.0)
FILL = 0.44
FX, FY, FR = 61.5, 40.5, 5.0
XS, YS = FX - FR, FY - FR
FRONT = Ring(rect_nodes(FX, FY, FR, 2.4))
GY, GY2, BK, YE = range(4)
seat_cols = [seat_mat('G', (0.042, 0.045, 0.051)), seat_mat('G2', (0.062, 0.066, 0.074)), seat_mat('K', (0.016, 0.016, 0.018)), seat_mat('Y', (0.92, 0.70, 0.01))]
lamp = principled('M_Lamp', (1, 1, 0.96), 0.4, (1, 1, 0.95), 1.0); black = principled('M_Black', (0.012, 0.012, 0.014), 0.7)
yellow_p = principled('M_Yellow', (0.93, 0.72, 0.01), 0.55); roof_lt = principled('M_RoofPale', (0.66, 0.67, 0.67), 0.6)
IM['wand'] = image_material('M_wand', load_asset('wand.png'), 0.6); IM['solar'] = image_material('M_solar', load_asset('solar.png'), 0.35); IM['logo'] = image_material('M_logo', load_asset('logo.png'), 0.35)
PLAN_SELF_LIT = {'M_Lamp'}
PLAN_FIXED_LIGHT = {'M_truss': 0.34, 'M_wand': 0.9}
SOUTH = lambda p: p.x > XS + .01
CORNER = lambda p: abs(p.x) > XS + .01 and abs(p.y) > YS + .01
LOW = [(.6 + .8 * k, 1.4 + .8 * k, 1.0 + .38 * (k + 1)) for k in range(27)]                    # to 22.2 m out, 11.3 m up
UP = [(20.0 + .8 * k, 20.8 + .8 * k, 15.5 + .56 * (k + 1)) for k in range(37)]                 # to 49.6 m, 36.2 m
SUD = [(.6 + .8 * k, 1.4 + .8 * k, 1.0 + .42 * (k + 1)) for k in range(28)] + [(23.0 + .8 * k, 23.8 + .8 * k, 12.76 + .60 * (k + 1)) for k in range(37)]      # to 52.6 m, 35 m
def low_col(p, k, q, s):
    if abs(p.y) > FY: return YE if (p.x + .7 * k * (1 if p.y > 0 else -1) + 200) % 26.0 < 12.0 else BK
    return GY2 if h01(int(s // 5), k // 3, 3) < .16 else GY
grey = lambda p, k, q, s: GY2 if h01(int(s // 5), k // 3, 7) < .16 else GY
tunnel = lambda p, k: p.y > 0 and abs(p.x) < 3.0 and k < 7
tier('Low', FRONT, LOW, ('S', 'E'), low_col, keep=lambda p, k: not SOUTH(p), gone=tunnel, z0=.38, mouths=((11, 3, 8),), aisle=4)
tier('Up', FRONT, UP, ALL, grey, keep=lambda p, k: not SOUTH(p), z0=.56, mouths=((9, 3, 8),), aisle=4)
tier('Sud', FRONT, SUD, ('E', 'C'), grey, keep=lambda p, k: SOUTH(p) and (k >= 28 or abs(p.y) <= YS + .01), z0=.42, mouths=((14, 3, 8), (42, 3, 8)), aisle=4)
bm, gl, fs = bmesh.new(), bmesh.new(), bmesh.new()
TUN = lambda p: not (p.y > 0 and abs(p.x) < 3.0)
Z_L, Z_U, Z_S = LOW[-1][2], UP[-1][2], SUD[-1][2]
strip(bm, 0, 0, 1.0, 4, keep=TUN); flat(bm, 0, .6, 1.0, 1, keep=lambda p: not CORNER(p))
NSE = lambda p: not SOUTH(p) and not CORNER(p)                      # the three stands with two tiers, their straight parts
flat(bm, 22.2, 23.4, Z_L, 1, keep=NSE); strip(gl, 23.4, Z_L, 14.3, 0, keep=NSE, uv_w=8.0); flat(bm, 20.0, 23.4, 14.3, 4, -UPV, keep=NSE)
strip(fs, 20.0, 14.3, 15.5, 0, keep=lambda p: not SOUTH(p), uv_w=48.0); flat(bm, 20.0, 20.2, 15.5, 0, keep=lambda p: not SOUTH(p))
flat(bm, 49.6, 51.0, Z_U, 1, keep=lambda p: not SOUTH(p)); strip(bm, 51.0, Z_U, 39.0, 1, keep=lambda p: not SOUTH(p))
flat(bm, 52.6, 54.0, Z_S, 1, keep=SOUTH); strip(bm, 54.0, Z_S, 39.0, 1, keep=SOUTH)
# the open corners under the upper tiers: a floor, the wall at their back
flat(bm, 0, 23.0, 1.0, 1, keep=CORNER); strip(bm, 20.0, 1.0, 14.3, 4, keep=lambda p: CORNER(p) and not SOUTH(p)); strip(bm, 23.0, 1.0, SUD[28][2] - .6, 4, keep=lambda p: CORNER(p) and SOUTH(p))
# the stands' ends on the corners
PROF = [(0, 0), (0, 1.6), (21.0 / 51.0, Z_L + 1.0), (21.0 / 51.0, 16.6), (50.4 / 51.0, Z_U + 1.0), (1, Z_U + 1.0), (1, 0)]
for sx in (-1, 1):
    for sy in (-1, 1): end_wall(bm, sx * XS, sx * (XS + .5), sy * FY, sy * (FY + 51.0), PROF, 0)
PROF_N = [(0, 0), (0, 1.6), (1, Z_L + 1.0), (1, 0)]
PROF_S = [(0, 0), (0, 1.6), (1, SUD[27][2] + 1.0), (1, 0)]
for sy in (-1, 1):
    end_wall(bm, -FX, -(FX + 22.2), sy * YS, sy * (YS + .5), PROF_N, 0, axis='y'); end_wall(bm, FX, FX + 23.0, sy * YS, sy * (YS + .5), PROF_S, 0, axis='y')
new_obj('Walls', bm, '02_Bowl', [conc, conc_dk, white_p, dark, black]); new_obj('Boxes', gl, '02_Bowl', [IM['glass']]); new_obj('Fascias', fs, '02_Bowl', [IM['fascia']])
# the yellow rails of the south bank
rl = bmesh.new()
for k in range(5, len(SUD), 6):
    d, z = SUD[k][0] + .1, SUD[k][2]
    for i in range(FRONT.N):
        a, b = FRONT.P(i, .1, d), FRONT.P(i, .9, d); m = a.lerp(b, .5)
        if FRONT.side(i) == 'S' or not SOUTH(m) or (k < 28 and abs(m.y) > YS): continue
        q = [a + UPV * (z + .55), b + UPV * (z + .55), b + UPV * (z + 1.1), a + UPV * (z + 1.1)]
        face(rl, q, -FRONT.nrm(i), 0); face(rl, q, FRONT.nrm(i), 0)
new_obj('Rails', rl, '02_Bowl', [yellow_p])
# the roof, its yellow edge, the lamps under it, the shell
top, und, st, sk, sg, so = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
D_I, D_O, Z_F, Z_B, TH = -1.5, 57.0, 40.0, 38.6, 1.3
roof(top, und, D_I, Z_F, D_O, Z_B, th=TH, uv=10.0); wall(sk, D_O - .6, 0, Z_B - 5.5, 0, uv=12.0); wall(sk, D_O - .6, Z_B - 5.5, Z_B, 1, uv=8.0)      # a band of glass under the roof's edge
wall(st, .8, Z_F - .9, Z_F - .2, 1, keep=lambda p: not CORNER(p) and int((p.x + p.y + 400) // 7) % 2 == 0, outward=False)
face(sg, [(FX + D_I - .15, 34.0, Z_F - .7), (FX + D_I - .15, -34.0, Z_F - .7), (FX + D_I - .15, -34.0, Z_F + TH + .1), (FX + D_I - .15, 34.0, Z_F + TH + .1)], Vector((-1, 0, 0)), 0, U(0, 1, 0, 1))
ztop = lambda d: Z_F + (Z_B - Z_F) * (d - D_I) / (D_O - D_I) + TH + .08
for sy in (-1, 1):                                                  # the solar fields on the east and west roofs
    for d0, d1 in ((6.0, 20.0), (27.0, 53.0)):
        q = [(-52.0, sy * (FY + d0), ztop(d0)), (52.0, sy * (FY + d0), ztop(d0)), (52.0, sy * (FY + d1), ztop(d1)), (-52.0, sy * (FY + d1), ztop(d1))]
        face(so, q, UPV, 0, [(0, 0), (13, 0), (13, (d1 - d0) / 8), (0, (d1 - d0) / 8)])
face(so, [(-(FX + 3.0), -50.0, ztop(3.0)), (-(FX + 3.0), 50.0, ztop(3.0)), (-(FX + 53.0), 50.0, ztop(53.0)), (-(FX + 53.0), -50.0, ztop(53.0))], UPV, 1, U(0, 1, 0, 1))     # the north roof: the club's ring, upright seen from the pitch
# the four girders over the roofs, the pylons at their ends
G0, G1 = Z_F + TH + .6, Z_F + TH + 8.6
def girder(a, b, out):
    n_ = 16; t = (b - a) / n_; o = out * 2.0
    for w in (-1, 1):
        tube(st, a + o * w + UPV * G0, b + o * w + UPV * G0, .38, 0, 6, step=99); tube(st, a + o * w + UPV * G1, b + o * w + UPV * G1, .38, 0, 6, step=99)
        for k in range(n_):
            p, q = a + t * k + o * w, a + t * (k + 1) + o * w; m = p.lerp(q, .5)
            tube(st, p + UPV * G0, m + UPV * G1, .24, 0, 5, step=99); tube(st, m + UPV * G1, q + UPV * G0, .24, 0, 5, step=99)
    for e in (a, b):                                                # the pylon: the mast, its strut to the ground, the stays to the girder
        top_ = e + UPV * 62.0; knee = e + out * 52.0 + UPV * 40.5; foot = e + out * 41.0 + UPV * .9
        tube(st, e + UPV * (Z_B + .4), top_, 1.0, 2, 8, step=99)     # the mast shows over the roof only: below it stands behind the seats
        tube(st, top_, knee, .6, 2, 8, step=99); tube(st, knee, foot, .7, 2, 8, step=99); tube(st, knee, e + UPV * 42.4, .45, 2, 6, step=99)      # out to a knee beyond the roof's edge, a leg down from it, a tie back
        for f_ in (.22, .44): tube(st, top_, e.lerp(a + b - e, f_) + UPV * G1, .14, 2, 5, step=99)
for sy in (-1, 1): girder(Vector((-66.0, sy * (FY + 19.0), 0)), Vector((66.0, sy * (FY + 19.0), 0)), Vector((0, sy, 0)))
for sx in (-1, 1): girder(Vector((sx * (FX + 19.0), -57.0, 0)), Vector((sx * (FX + 19.0), 57.0, 0)), Vector((sx, 0, 0)))
new_obj('Roof', top, '04_Roof', [roof_lt]); new_obj('RoofUnder', und, '04_Roof', [IM['truss'], yellow_p]); new_obj('RoofSteel', st, '04_Roof', [steel_w, lamp, yellow_p])
new_obj('RoofSign', sg, '04_Roof', [IM['wand']]); new_obj('RoofSolar', so, '04_Roof', [IM['solar'], IM['logo']]); new_obj('Shell', sk, '05_Outside', [IM['skin'], IM['glass']])
sf_, bm = bmesh.new(), bmesh.new()
for sx in (-1, 1):
    for sy in (-1, 1):
        n_ = V(sx, sy).normalized(); c = V(sx * XS, sy * YS) + n_ * (FR + 15.0); screen(sf_, bm, c, -n_, 11.0, 6.2, 4.6)
new_obj('ScreenBody', bm, '02_Bowl', [black]); SCREEN_FACES = [new_obj('ScreenFace_0', sf_, '02_Bowl', [live])]
pitch_side(-37.6, 58.6, 38.6, seat_cols[BK], tunnel_y=FY - .2)
outside(out_d=60.0, under_d=20.0)
for o in list(D.objects):
    if o.type == 'MESH' and not o.data.polygons: D.objects.remove(o, do_unlink=True)
SHOTS = {'tv': ((0.0, 37.0, 16.0), (0.0, -44.0, 10.0), 66), 'sud': ((-50.0, 0.0, 14.0), (100.0, 0.0, 16.0), 66), 'nord': ((50.0, 0.0, 14.0), (-100.0, 0.0, 14.0), 66), 'air': ((-230.0, -210.0, 170.0), (0.0, 0.0, 14.0), 40)}
