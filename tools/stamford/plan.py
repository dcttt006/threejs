# Stamford Bridge (London; Chelsea; the East Stand of 1974, the Matthew Harding Stand of 1994, the Shed
# End of 1997 and the West Stand of 2001), the plan tools/ground_build.py builds it from.
# From OSM (the four stands' outlines, the hotels behind the Shed End, the railway behind the East
# Stand), an aerial picture (the roofs, the front rows 4 to 5 m from the lines, the screen on the corner)
# and the free photos on Commons (2018-2026):
#   - royal blue seats, yellow stairways; CHELSEA twice in white in the West Stand's lower tier, a letter
#     to a block, the white boxes of the stairs between the two lines
#   - the West Stand: a deep lower tier, a shallow middle tier before two floors of boxes, the upper
#     tier; an arched roof of clear sheets on blue steel with a level gantry of lamps under it, a blue
#     mast at both front corners, its ends glazed
#   - the Matthew Harding Stand and the Shed End: two tiers under a dark roof, cream under it on blue
#     beams with round holes; both run round the corner to the West Stand
#   - the East Stand: three steep tiers under a white roof hung from a white steel frame
#   - a screen over the north-west corner and one over the south-east corner
# Estimated: the heights, the rows (28/8/20 west, 28/18 north, 18/13 south, 18/14/20 east).
# Both ends stand 5 m further back than in London (the game clears 9 m behind each goal); the hotels
# behind the Shed End are moved with it. Left out: the maker's mark in the Matthew Harding Stand's seats.
# The frame: +y the East Stand (the main camera's side, the benches), -y the West Stand, -x the
# Matthew Harding Stand (north), +x the Shed End (south).
STADIUM_NAME = 'StamfordStadium'
SUN_AZ, SUN_EL = math.radians(-56.0), math.radians(46.0)           # early afternoon: from the south-south-west
FILL = 0.46
FX, FY, FR = 61.5, 40.5, 13.0
XS, YS = FX - FR, FY - FR
_n = rect_nodes(FX, FY, FR, 2.2)
_j = min(range(len(_n)), key=lambda i: (_n[i][0] - Vector((-XS, -FY, 0))).length)      # the West Stand's first node
_s = (_j + 1) % 6
FRONT = Ring(_n[_s:] + _n[:_s])                                     # a stairway every 6 nodes: seven blocks of 13.2 m, the middle one on the halfway line
BL, BL2, WH = range(3)
seat_cols = [seat_mat('B', (0.030, 0.115, 0.50)), seat_mat('B2', (0.024, 0.095, 0.43)), seat_mat('W', (0.82, 0.82, 0.80))]
yellow = principled('M_StairYellow', (0.70, 0.50, 0.05), 0.8); blue_p = principled('M_BluePaint', (0.035, 0.13, 0.48), 0.7)
lamp = principled('M_Lamp', (1, 1, 0.96), 0.4, (1, 1, 0.95), 1.0); black = principled('M_Black', (0.012, 0.012, 0.014), 0.7)
roof_cl = principled('M_RoofClear', (0.60, 0.68, 0.70), 0.4); glaze = principled('M_Glazing', (0.42, 0.52, 0.58), 0.3); roof_dk = principled('M_RoofDark', (0.13, 0.13, 0.14), 0.8)
IM['truss2'] = image_material('M_truss2', load_asset('truss2.png'), 0.8); IM['fascia2'] = image_material('M_fascia2', load_asset('fascia2.png'), 0.8)
sign_m = image_material('M_Sign', load_asset('sign.png'), 0.7)
PLAN_SELF_LIT = {'M_Lamp', 'M_fascia2'}
PLAN_FIXED_LIGHT = {'M_truss': 0.86, 'M_truss2': 0.50}             # the clear roof lets the day through; the ends' sheeting lies in shade

is_side = lambda p: abs(p.x) <= XS + 1e-3
is_end = lambda p: abs(p.y) <= YS + 1e-3
west = lambda p: is_side(p) and p.y < 0
east = lambda p: is_side(p) and p.y > 0
mh = lambda p: p.x < 0 and (is_end(p) or (not is_side(p) and p.y < 0))        # the Matthew Harding Stand and its corner to the West Stand
shed = lambda p: p.x > 0 and (is_end(p) or (not is_side(p) and p.y < 0))
far_corner = lambda p: not is_side(p) and not is_end(p) and p.y > 0            # the two corners beside the East Stand: a lower tier only
def ct(p): return math.atan2(abs(p.y) - YS, abs(p.x) - XS) / (math.pi / 2)    # 0 at the end's side of a corner, 1 at the long side's
def n_low(p):
    if is_side(p): return 28 if p.y < 0 else 18
    n_e = 28 if p.x < 0 else 18
    if is_end(p) or p.y < 0: return n_e
    return round(n_e + (10 - n_e) * ct(p))

# ---------------------------------------------------------------- CHELSEA, twice, in the West Stand's lower tier
LET = [seat_text(ch)[0] for ch in 'CHELSEA']
BLOCK = 6 * (2 * XS / 44)
def chelsea(p, k):
    for k0, k1 in ((2, 10), (17, 25)):
        if k0 <= k <= k1:
            i = round(3 - p.x / BLOCK)                              # read from the East Stand: the C at the Shed End
            if 0 <= i < 7:
                u = ((3 - i) * BLOCK + 4.4 - p.x) / 8.8
                if 0 <= u < 1 and LET[i](u * 5, (k1 + .999 - k) / (k1 - k0 + 1) * 7): return True
    return False
def blue(k, s): return BL2 if h01(int(s // 5), k // 2, 7) < .14 else BL
def col_low(p, k, q, s): return WH if west(p) and chelsea(p, k) else blue(k, s)
def col(p, k, q, s): return blue(k, s)

LOW = [(.6 + .8 * k, 1.4 + .8 * k, .9 + .32 * (k + 1)) for k in range(28)]                    # to 23 m out, 9.9 m up
WM = [(21.7 + .85 * k, 22.55 + .85 * k, 12.9 + .42 * (k + 1)) for k in range(8)]              # the West Stand's middle tier: to 28.5 m, 16.3 m
WU = [(26.6 + .8 * k, 27.4 + .8 * k, 24.0 + .56 * (k + 1)) for k in range(20)]                # its upper tier: to 42.6 m, 35.2 m
MU = [(17.2 + .8 * k, 18.0 + .8 * k, 12.5 + .52 * (k + 1)) for k in range(18)]                # the Matthew Harding Stand's: to 31.6 m, 21.9 m
SU = [(9.6 + .8 * k, 10.4 + .8 * k, 9.5 + .52 * (k + 1)) for k in range(13)]                  # the Shed End's: to 20 m, 16.3 m
EM = [(9.0 + .8 * k, 9.8 + .8 * k, 9.6 + .52 * (k + 1)) for k in range(14)]                   # the East Stand's middle tier: to 20.2 m, 16.9 m
EU = [(14.5 + .8 * k, 15.3 + .8 * k, 20.4 + .60 * (k + 1)) for k in range(20)]                # and its upper tier: to 30.5 m, 32.4 m
tunnel = lambda p, k: p.y > 0 and abs(p.x) < 3.0 and k < 8
tier('Low', FRONT, LOW, ALL, col_low, keep=lambda p, k: k < n_low(p), gone=tunnel, z0=.32, mouths=((12, 3, 6),), aisle=6)
tier('WestMid', FRONT, WM, ('S',), col, keep=lambda p, k: west(p), z0=.42, aisle=6)
tier('WestUp', FRONT, WU, ('S',), col, keep=lambda p, k: west(p), z0=.56, mouths=((5, 3, 6),), aisle=6)
tier('NorthUp', FRONT, MU, ('E', 'C'), col, keep=lambda p, k: mh(p), z0=.52, mouths=((5, 3, 6),), aisle=6)
tier('SouthUp', FRONT, SU, ('E', 'C'), col, keep=lambda p, k: shed(p), z0=.52, mouths=((4, 3, 6),), aisle=6)
tier('EastMid', FRONT, EM, ('S',), col, keep=lambda p, k: east(p), z0=.52, mouths=((5, 3, 6),), aisle=6)
tier('EastUp', FRONT, EU, ('S',), col, keep=lambda p, k: east(p), z0=.60, mouths=((6, 3, 6),), aisle=6)
for o in D.objects:
    if o.name.startswith('Stairs_'): o.data.materials[0] = yellow                               # the yellow stairways
    if o.name.startswith('Mouths_'): o.data.materials[0] = white_p; o.data.materials[2] = white_p   # the white boxes of the stairs

# ---------------------------------------------------------------- the walls, the tiers' fronts, the boxes
bm, gl, fs, f2 = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
TUN = lambda p: not (p.y > 0 and abs(p.x) < 3.0)
strip(bm, 0, 0, .9, 3, keep=TUN); flat(bm, 0, .6, .9, 3)
Z_L, Z_LS = LOW[27][2], LOW[17][2]                                  # the lower tier's top: 28 rows, 18 rows
# the West Stand: the walk behind the lower tier, the flags on the middle tier's front, two floors of boxes, the ribbon, the upper tier's front
flat(bm, 23.0, 25.6, Z_L, 1, keep=west); strip(bm, 25.6, Z_L, 11.6, 4, keep=west); flat(bm, 21.5, 25.6, 11.6, 4, -UPV, keep=west)
strip(f2, 21.5, 11.6, 12.9, 0, keep=west, uv_w=48.0); flat(bm, 21.5, 21.7, 12.9, 3, keep=west)
flat(bm, 28.5, 29.0, WM[-1][2], 1, keep=west); strip(gl, 29.0, WM[-1][2], 19.0, 0, keep=west, uv_w=8.0)
flat(bm, 27.6, 29.6, 19.0, 4, -UPV, keep=west); strip(fs, 27.6, 19.0, 20.1, 0, keep=west, uv_w=48.0); flat(bm, 27.6, 29.6, 20.1, 1, keep=west)
strip(gl, 29.6, 20.1, 22.7, 0, keep=west, uv_w=8.0)
flat(bm, 26.4, 29.6, 22.7, 4, -UPV, keep=west); strip(f2, 26.4, 22.7, 24.0, 0, keep=west, uv_w=48.0); flat(bm, 26.4, 26.6, 24.0, 3, keep=west)
strip(bm, 42.8, WU[-1][2], 38.6, 3, keep=west); flat(bm, 42.6, 42.8, WU[-1][2], 1, keep=west)
# the Matthew Harding Stand: the dark under its upper tier, the ribbon on that tier's front
flat(bm, 23.0, 23.8, Z_L, 1, keep=mh); strip(bm, 23.8, Z_L, 11.2, 4, keep=mh); flat(bm, 17.0, 23.8, 11.2, 4, -UPV, keep=mh)
strip(fs, 17.0, 11.2, 12.5, 0, keep=mh, uv_w=48.0); flat(bm, 17.0, 17.2, 12.5, 3, keep=mh)
strip(bm, 31.8, MU[-1][2], 25.0, 3, keep=mh); flat(bm, 31.6, 31.8, MU[-1][2], 1, keep=mh)
# the Shed End
flat(bm, 15.0, 15.8, Z_LS, 1, keep=shed); strip(bm, 15.8, Z_LS, 8.2, 4, keep=shed); flat(bm, 9.4, 15.8, 8.2, 4, -UPV, keep=shed)
strip(fs, 9.4, 8.2, 9.5, 0, keep=shed, uv_w=48.0); flat(bm, 9.4, 9.6, 9.5, 3, keep=shed)
strip(bm, 20.2, SU[-1][2], 19.6, 3, keep=shed); flat(bm, 20.0, 20.2, SU[-1][2], 1, keep=shed)
# the East Stand: three tiers, one over the other
flat(bm, 15.0, 15.8, Z_LS, 1, keep=east); strip(bm, 15.8, Z_LS, 8.3, 4, keep=east); flat(bm, 8.8, 15.8, 8.3, 4, -UPV, keep=east)
strip(fs, 8.8, 8.3, 9.6, 0, keep=east, uv_w=48.0); flat(bm, 8.8, 9.0, 9.6, 3, keep=east)
flat(bm, 20.2, 21.0, EM[-1][2], 1, keep=east); strip(gl, 21.0, EM[-1][2], 19.1, 0, keep=east, uv_w=8.0); flat(bm, 14.3, 21.0, 19.1, 4, -UPV, keep=east)
strip(f2, 14.3, 19.1, 20.4, 0, keep=east, uv_w=48.0); flat(bm, 14.3, 14.5, 20.4, 3, keep=east)
strip(bm, 30.7, EU[-1][2], 36.6, 2, keep=east); flat(bm, 30.5, 30.7, EU[-1][2], 1, keep=east)
# the two corners beside the East Stand: a wall behind their last row
for i in range(FRONT.N):
    pm = FRONT.P(i, .5, 1.0)
    if not far_corner(pm): continue
    n_ = n_low(pm); d_ = .6 + .8 * n_; z_ = LOW[n_ - 1][2]; q = lambda u, dd, z: FRONT.P(i, u, dd) + UPV * z
    face(bm, [q(0, d_, z_), q(1, d_, z_), q(1, d_ + 1.2, z_), q(0, d_ + 1.2, z_)], UPV, 1)
    face(bm, [q(0, d_ + 1.2, z_), q(1, d_ + 1.2, z_), q(1, d_ + 1.2, 13.6), q(0, d_ + 1.2, 13.6)], -FRONT.nrm(i), 3)
    face(bm, [q(0, d_ + 1.5, 0), q(1, d_ + 1.5, 0), q(1, d_ + 1.5, 13.6), q(0, d_ + 1.5, 13.6)], FRONT.nrm(i), 3)

# the stands' ends: a slab with the stand's section
P_W = [(0, 0), (0, .9), (23.0, Z_L), (25.6, Z_L), (25.6, 11.6), (21.5, 11.6), (21.5, 12.9), (28.5, WM[-1][2]), (29.6, 19.0), (27.6, 19.0), (27.6, 20.1), (29.6, 20.1), (29.6, 22.7),
       (26.4, 22.7), (26.4, 24.0), (42.6, WU[-1][2]), (42.8, 38.6), (44.0, 38.6), (44.0, 0)]
P_E = [(0, 0), (0, .9), (15.0, Z_LS), (15.8, Z_LS), (15.8, 8.3), (8.8, 8.3), (8.8, 9.6), (20.2, EM[-1][2]), (21.0, 19.1), (14.3, 19.1), (14.3, 20.4), (30.5, EU[-1][2]), (30.7, 36.6), (36.0, 36.6), (36.0, 0)]
for sx in (-1, 1):
    xprism(bm, sx * (XS + .1), sx * (XS + .6), [(-FY - d_, z) for d_, z in P_W], 3)
    xprism(bm, sx * (XS + .1), sx * (XS + .6), [(FY + d_, z) for d_, z in P_E], 2)
    for sy, zc, zr in ((-1, 26.0 if sx < 0 else 20.6, 38.6),):                                  # the West Stand's glazed ends over the corner roofs
        da = 26.6 + (zc - 24.0) / .56 * .8 if zc > 24.0 else 26.4
        yz = [(1.0, zc), (da, zc), (42.6, WU[-1][2]), (42.6, zr), (1.0, zr)]
        face(bm, [(sx * (XS + .35), -FY - d_, z) for d_, z in yz], V(sx, 0), 5)
        for d_ in range(4, 42, 4): tube(bm, Vector((sx * (XS + .35), -FY - d_, max(zc, 24.0 + (d_ - 26.6) / .8 * .56 if d_ > 26.6 else zc))), Vector((sx * (XS + .35), -FY - d_, zr)), .09, 2, 4, step=99)
# the ends' gables towards the East Stand, over the corners' lower tier
P_MH = [(17.0, 11.2), (17.0, 12.5), (31.6, MU[-1][2]), (31.8, 25.0), (33.0, 25.0), (33.0, 0), (23.8, 0), (23.8, 11.2)]
P_SH = [(9.4, 8.2), (9.4, 9.5), (20.0, SU[-1][2]), (20.2, 19.6), (21.5, 19.6), (21.5, 0), (15.8, 0), (15.8, 8.2)]
end_wall(bm, -FX, -FX - 1, YS + .1, YS + .6, P_MH, 3, axis='y')
end_wall(bm, FX, FX + 1, YS + .1, YS + .6, P_SH, 3, axis='y')
new_obj('Walls', bm, '02_Bowl', [conc, conc_dk, white_p, blue_p, black, glaze]); new_obj('Boxes', gl, '02_Bowl', [IM['glass']])
new_obj('Fascias', fs, '02_Bowl', [IM['fascia']]); new_obj('Fascias2', f2, '02_Bowl', [IM['fascia2']])

# ---------------------------------------------------------------- the roofs
top, und, st = bmesh.new(), bmesh.new(), bmesh.new()
arch = lambda p: 1.0 - min(1.0, (p.x / (XS + 1.0)) ** 2)
zw_f = lambda p: 39.4 + 4.6 * arch(p); zw_b = lambda p: 39.0 + 3.6 * arch(p)
roof(top, und, 1.0, zw_f, 44.0, zw_b, keep=west, th=.5, uv=9.0)                                   # the West Stand: clear sheets in an arch
for i in range(FRONT.N):
    a, b = FRONT.P(i, 0, 1.4), FRONT.P(i, 1, 1.4)
    if not (west(a) and west(b)): continue
    tube(st, a + UPV * (zw_f(a) + .3), b + UPV * (zw_f(b) + .3), .55, 0, 8, step=99)              # the blue arch along its front
    tube(st, a + UPV * 37.6, b + UPV * 37.6, .22, 0, 6, step=99); tube(st, FRONT.P(i, 0, 4.4) + UPV * 37.6, FRONT.P(i, 1, 4.4) + UPV * 37.6, .22, 0, 6, step=99)   # the level gantry
    face(st, [a + UPV * 36.9, b + UPV * 36.9, b + UPV * 37.4, a + UPV * 37.4], V(0, 1), 1)        # its lamps
    if i % 3 == 0:
        tube(st, a + UPV * 37.6, a + UPV * zw_f(a), .14, 0, 5, step=99); tube(st, a + UPV * 37.6, FRONT.P(i, 0, 4.4) + UPV * 37.6, .12, 0, 5, step=99)
        tube(st, FRONT.P(i, 0, 4.4) + UPV * 37.6, FRONT.P(i, 0, 12.0) + UPV * (zw_f(a) - .4), .14, 0, 5, step=99)
for sx in (-1, 1):                                                                                # the blue masts at both front corners
    c = V(sx * (XS - 1.0), -FY - 3.0); ztop = zw_f(c) + 7.5
    for o in (V(-2.2, -1.6), V(2.2, -1.6), V(0, 2.4)): tube(st, c + o + UPV * 38.6, c + UPV * ztop, .3, 0, 6, step=99)
    tube(st, c + UPV * ztop, c + V(-sx * 16.0, -10.0) + UPV * (zw_f(c + V(-sx * 16.0, 0)) + .6), .12, 0, 5, step=99)
zm_f, zm_b, zs_f, zs_b = 26.5, 25.0, 21.2, 19.6
roof(top, und, 8.0, zm_f, 33.0, zm_b, keep=mh, th=.6, uv=9.0); roof(top, und, 1.5, zs_f, 21.5, zs_b, keep=shed, th=.6, uv=9.0)
roof(top, und, 5.0, 14.6, 22.0, 13.6, keep=lambda p: far_corner(p) and p.x < 0 and .6 + .8 * n_low(p) > 12.0, th=.5, uv=9.0)
roof(top, und, 3.0, 14.6, 16.0, 13.6, keep=lambda p: far_corner(p) and p.x > 0 and .6 + .8 * n_low(p) > 11.0, th=.5, uv=9.0)
ze_f, ze_b = 37.6, 36.6
wall(st, 8.3, zm_f - .9, zm_f - .1, 1, keep=mh, outward=False); wall(st, 1.8, zs_f - .9, zs_f - .1, 1, keep=shed, outward=False); wall(st, .8, ze_f - .9, ze_f - .1, 1, keep=east, outward=False)   # the lamps along the roofs' fronts
roof(top, und, .5, ze_f, 36.0, ze_b, keep=east, th=.5, uv=9.0)                                    # the East Stand: white, hung from the frame over it
N_FR = 8
for j in range(N_FR + 1):
    x = -XS + 2 * XS * j / N_FR; f = lambda d_, z: V(x, FY + d_, z)
    tube(st, f(31.0, 0), f(31.0, 46.0), .45, 2, 6, step=99); tube(st, f(36.0, 0), f(36.0, 43.0), .35, 2, 6, step=99)
    tube(st, f(31.0, 46.0), f(1.5, 39.4), .3, 2, 6, step=99); tube(st, f(31.0, 46.0), f(36.0, 43.0), .3, 2, 6, step=99)
    tube(st, f(31.0, 46.0), f(16.0, 38.4), .2, 2, 5, step=99); tube(st, f(1.5, 39.4), f(1.5, 38.0), .2, 2, 5, step=99)
    if j < N_FR:
        x2 = -XS + 2 * XS * (j + 1) / N_FR
        tube(st, f(31.0, 46.0), V(x2, FY + 31.0, 46.0), .3, 2, 6, step=99); tube(st, f(1.5, 39.4), V(x2, FY + 1.5, 39.4), .25, 2, 6, step=99)
        tube(st, f(31.0, 46.0), V(x2, FY + 16.0, 38.4), .15, 2, 5, step=99); tube(st, f(16.0, 38.4), V(x2, FY + 1.5, 39.4), .15, 2, 5, step=99)
mats_top = [roof_cl, roof_dk, white_p]
new_obj('Roof', top, '04_Roof', mats_top); new_obj('RoofUnder', und, '04_Roof', [IM['truss'], blue_p, IM['truss2']]); new_obj('RoofSteel', st, '04_Roof', [blue_p, lamp, steel_w])
ro, ru = D.objects['Roof'].data, D.objects['RoofUnder'].data
for pl in ro.polygons:                                               # each roof its own sheeting
    c = pl.center; pl.material_index = 0 if c.y < -FY and abs(c.x) <= XS + 1 else 2 if c.y > FY and abs(c.x) <= XS + 1 and c.z > 30 else 1
for pl in ru.polygons:
    c = pl.center
    if pl.material_index == 0 and not (c.y < -FY and abs(c.x) <= XS + 1): pl.material_index = 2

# ---------------------------------------------------------------- the two screens: over the north-west and the south-east corner
sf_, bm = bmesh.new(), bmesh.new()
SW_, SH_ = 11.0, 6.2
for c, z in ((V(-XS, -YS) + V(-1, -1).normalized() * (FR + 23.0), 27.6), (V(XS, YS) + V(1, 1).normalized() * (FR + 9.0), 17.2)):
    nm = (-c).normalized(); screen(sf_, bm, c, nm, SW_, SH_, z, legs=3.0)
new_obj('ScreenBody', bm, '04_Roof', [black]); SCREEN_FACES = [new_obj('ScreenFace_0', sf_, '04_Roof', [live])]

pitch_side(-37.6, 58.6, 38.6, seat_cols[BL], tunnel_y=FY - .2)

# ---------------------------------------------------------------- outside: the West Stand's building, the backs of the others, the town
for b in OSM['buildings'] + OSM['parts']:                            # what stands behind both ends moves out with them
    cx_ = sum(q[0] for q in b['pts']) / len(b['pts'])
    if abs(cx_) > 60: b['pts'] = [[q[0] + (9.0 if cx_ > 0 else -9.0), q[1]] for q in b['pts']]
outside(out_d=22.0, under_d=14.0)
bm, sk = bmesh.new(), bmesh.new()
prism_poly(sk, [(-XS - 4, -FY - 44.0), (XS + 4, -FY - 44.0), (XS + 4, -FY - 58.0), (XS - 14, -FY - 64.0), (-XS + 14, -FY - 64.0), (-XS - 4, -FY - 58.0)], 0, 30.0, 0, 1)      # the West Stand's building
wall(sk, 33.0, 0, zm_b, 2, keep=mh, uv=10.0); wall(sk, 21.5, 0, zs_b, 2, keep=shed, uv=10.0); wall(sk, 36.0, 0, ze_b, 3, keep=east, uv=10.0)
for sx in (-1, 1):                                                   # CHELSEA FOOTBALL CLUB on the East Stand's ends
    x = sx * (XS + .7); ya, yb = (FY + 22.0, FY + 35.0) if sx > 0 else (FY + 35.0, FY + 22.0)
    face(sk, [(x, ya, 20.0), (x, yb, 20.0), (x, yb, 23.3), (x, ya, 23.3)], V(sx, 0), 4, [(0, 0), (1, 0), (1, 1), (0, 1)])
new_obj('Facade', sk, '05_Outside', [IM['skin'], roof_dk, blue_p, conc, sign_m])
for o in list(D.objects):
    if o.type == 'MESH' and not o.data.polygons: D.objects.remove(o, do_unlink=True)
SHOTS = {'tv': ((0.0, 37.0, 17.0), (0.0, -44.0, 12.0), 64), 'north': ((60.0, 0.0, 16.0), (-100.0, 0.0, 12.0), 62), 'south': ((-60.0, 0.0, 18.0), (100.0, 0.0, 10.0), 62),
         'east': ((0.0, -38.0, 14.0), (0.0, 80.0, 18.0), 70), 'nw': ((30.0, 30.0, 14.0), (-70.0, -60.0, 16.0), 58), 'air': ((190.0, 170.0, 150.0), (0.0, 0.0, 10.0), 40),
         'drone': ((10.0, 20.0, 190.0), (0.0, 0.0, 0.0), 52), 'out': ((-150.0, -150.0, 40.0), (0.0, -60.0, 16.0), 50)}
