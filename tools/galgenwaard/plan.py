# Stadion Galgenwaard (Utrecht; FC Utrecht; rebuilt 2001-2004), the plan tools/ground_build.py builds it from.
# From OSM (the outline with its office blocks in the corners, the hall behind the south stand), an
# aerial picture (four stands whose roofs meet in a mitre over open corners, 40 m deep; the white
# trusses over the roofs; the benches before the north stand) and the free photos on Commons (2006-2025):
#   - red seats; FC UTRECHT in white along the main stand (north), BUNNIKSIDE and CITYSIDE behind the goals
#   - the main stand: a lower tier in two bands, over it a glass front with two balconies of club seats
#   - both ends one steep tier under a flat roof hung from a white arched truss on masts, a screen
#     under the middle of the roof's front
#   - outside: the main stand's glass offices, low office blocks in the four corners
# Estimated: the rows (24 north, 28 south, 34 at the ends), the heights (the roofs at 23 to 24.5 m), the
# screens' size. FC UTRECHT in the south stand's seats is assumed; the crests over BUNNIKSIDE are left out.
# The frame: +y the south stand (the main camera's side), -y the main stand with the benches,
# +x the Cityside, -x the Bunnikside.
STADIUM_NAME = 'GalgenwaardStadium'
SUN_AZ, SUN_EL = math.radians(77.0), math.radians(46.0)            # an afternoon: over the south stand
FILL = 0.40
FX, FY = 61.5, 40.5
FRONT = Ring(rect_nodes(FX, FY, 2.0, 2.4))
RD, RD2, WH = range(3)
seat_cols = [seat_mat('R', (0.60, 0.045, 0.045)), seat_mat('R2', (0.66, 0.10, 0.07)), seat_mat('W', (0.84, 0.84, 0.82))]
lamp = principled('M_Lamp', (1, 1, 0.96), 0.4, (1, 1, 0.95), 1.0); black = principled('M_Black', (0.012, 0.012, 0.014), 0.7)
red_p = principled('M_RedPaint', (0.55, 0.04, 0.05), 0.7); office = principled('M_Office', (0.46, 0.52, 0.50), 0.7)
PLAN_SELF_LIT = {'M_Lamp'}
PLAN_FIXED_LIGHT = {'M_truss': 0.55}
XK, YK = 58.0, 37.0                                                 # the seats stop before the open corners
north = lambda p: p.y < -FY and abs(p.x) < XK
south = lambda p: p.y > FY and abs(p.x) < XK
ends = lambda p: abs(p.x) > FX and abs(p.y) < YK
w_n = seat_words('FC UTRECHT', 50.0, -50.0, 1, 8); w_b = seat_words('BUNNIKSIDE', -33.0, 33.0, 2, 9); w_c = seat_words('CITYSIDE', 28.0, -28.0, 2, 9)
def red(k, s): return RD2 if h01(int(s // 5), k // 3, 3) < .3 else RD
def col(p, k, q, s):
    if north(p) and w_n(p.x, k): return WH
    if south(p) and w_n(-p.x, k): return WH
    if p.x < -FX and w_b(p.y, k): return WH
    if p.x > FX and w_c(p.y, k): return WH
    return red(k, s)
NR = lambda p: 24 if p.y < -FY else 28 if p.y > FY else 34
LOW = [(.6 + .8 * k, 1.4 + .8 * k, 1.0 + .44 * (k + 1)) for k in range(34)]                     # the ends: to 27.8 m out, 16 m up
BAL = [[(18.6 + .9 * k, 19.5 + .9 * k, z + .45 * (k + 1)) for k in range(2)] for z in (14.2, 17.6)]
tier('Low', FRONT, LOW, ('S', 'E'), col, keep=lambda p, k: (north(p) or south(p) or ends(p)) and k < NR(p), gone=lambda p, k: p.y < 0 and abs(p.x) < 3.0 and k < 6, z0=.44, mouths=((10, 3, 5),), aisle=5)
for j, rows in enumerate(BAL): tier('Club%d' % j, FRONT, rows, ('S',), lambda p, k, q, s: RD, keep=lambda p, k: north(p), z0=.45, aisle=5)

bm, gl, fs = bmesh.new(), bmesh.new(), bmesh.new()
TUN = lambda p: not (p.y < 0 and abs(p.x) < 3.0)
anyst = lambda p: north(p) or south(p) or ends(p)
strip(bm, 0, 0, 1.0, 3, keep=lambda p: TUN(p) and anyst(p)); flat(bm, 0, .6, 1.0, 3, keep=anyst)
ZN, ZS, ZE = LOW[23][2], LOW[27][2], LOW[33][2]
# the main stand: the glass front over the lower tier, the two balconies
flat(bm, 19.8, 21.4, ZN, 1, keep=north); strip(gl, 21.4, ZN, 21.2, 0, keep=north, uv_w=8.0, uv_h=4.0)
for z in (14.2, 17.6):
    flat(bm, 18.4, 21.4, z, 0, keep=north); flat(bm, 18.4, 21.4, z - .4, 4, -UPV, keep=north); strip(fs, 18.4, z - .4, z + .7, 0, keep=north, uv_w=48.0)
strip(bm, 24.6, ZS, ZS + 3.0, 3, keep=south); flat(bm, 23.0, 24.6, ZS, 1, keep=south)
strip(bm, 29.4, ZE, ZE + 3.0, 3, keep=ends); flat(bm, 27.8, 29.4, ZE, 1, keep=ends)
strip(fs, 29.35, ZE + 1.8, ZE + 3.0, 0, keep=ends, uv_w=48.0)                                       # the red band of words over the last row
# the stands' ends towards the open corners
for sy, n_ in ((-1, 24), (1, 28)):
    prof = [(0, 0), (0, 1.0)] + [(.6 + .8 * (k + 1), 1.0 + .44 * (k + 1)) for k in range(n_)] + [(.6 + .8 * n_ + 1.6, 1.0 + .44 * n_), (.6 + .8 * n_ + 1.6, 0)]
    for sx in (-1, 1): xprism(bm, sx * XK, sx * (XK + .4), [(sy * (FY + d_), z) for d_, z in prof], 3)
prof = [(0, 0), (0, 1.0)] + [(.6 + .8 * (k + 1), 1.0 + .44 * (k + 1)) for k in range(34)] + [(29.4, ZE), (29.4, 0)]
for sx in (-1, 1):
    for sy in (-1, 1): end_wall(bm, sx * FX, sx * (FX + 1), sy * YK, sy * (YK + .4), prof, 3, axis='y')
new_obj('Walls', bm, '02_Bowl', [conc, conc_dk, white_p, red_p, black]); new_obj('Boxes', gl, '02_Bowl', [IM['glass']]); new_obj('Fascias', fs, '02_Bowl', [IM['fascia']])

# ---------------------------------------------------------------- the roofs: flat, meeting in a mitre over the corners; the white trusses over them
top, und, st = bmesh.new(), bmesh.new(), bmesh.new()
ZF, ZB, DR_ = 24.5, 23.0, 40.0
roof(top, und, 1.0, ZF, DR_, ZB, th=.5, uv=8.0)
wall(st, 1.3, ZF - .8, ZF - .1, 1, outward=False)                                                    # the lamps along the front
def arch(a, b, zb, rise, n=10, mast=True):
    # an arched truss over a roof from a to b: the bow, the level chord, the posts and diagonals between them
    a, b = V(*a), V(*b); pts = [a.lerp(b, j / n) for j in range(n + 1)]; zt = lambda j: zb + .6 + rise * (1 - (2 * j / n - 1) ** 2)
    for j in range(n):
        tube(st, pts[j] + UPV * zt(j), pts[j + 1] + UPV * zt(j + 1), .28, 0, 6, step=99); tube(st, pts[j] + UPV * zb, pts[j + 1] + UPV * zb, .22, 0, 6, step=99)
        tube(st, pts[j] + UPV * zb, pts[j + 1] + UPV * zt(j + 1), .12, 0, 4, step=99)
        if j: tube(st, pts[j] + UPV * zb, pts[j] + UPV * zt(j), .12, 0, 4, step=99)
    if mast:
        for e in (a, b): tube(st, e, e + UPV * (zb + .6), .4, 0, 8, step=99)
for sx in (-1, 1): arch((sx * (FX + 8.0), -46.0), (sx * (FX + 8.0), 46.0), ZF + .6, 6.0)
arch((-66.0, FY + 9.0), (66.0, FY + 9.0), ZF + .6, 3.2, 14)
for d_ in (26.0, 36.0): arch((-60.0, -FY - d_), (60.0, -FY - d_), ZB + .9, 2.4, 12, mast=False)       # the main stand's frame over the back of its roof
new_obj('Roof', top, '04_Roof', [white_p]); new_obj('RoofUnder', und, '04_Roof', [IM['truss'], steel_w]); new_obj('RoofSteel', st, '04_Roof', [steel_w, lamp])

# ---------------------------------------------------------------- the two screens under the roofs of both ends
sf_, bm = bmesh.new(), bmesh.new()
for sx in (-1, 1): screen(sf_, bm, V(sx * (FX + 2.6), 0), V(-sx, 0), 7.1, 4.0, ZF - 4.6)
new_obj('ScreenBody', bm, '04_Roof', [black]); SCREEN_FACES = [new_obj('ScreenFace_0', sf_, '04_Roof', [live])]

# the boards; the benches before the main stand (the far side)
pitch_side(-37.6, 58.6, 38.6, seat_cols[RD], benches=0)
bm = bmesh.new()
for sx in (-1, 1):
    x0, x1 = sx * 5.0, sx * 17.0; y0 = -38.6
    face(bm, [(x0, y0 - 1.5, 0), (x1, y0 - 1.5, 0), (x1, y0 - 1.5, 2.2), (x0, y0 - 1.5, 2.2)], V(0, 1), 0); face(bm, [(x0, y0 - 1.5, 2.2), (x1, y0 - 1.5, 2.2), (x1, y0 + .5, 2.0), (x0, y0 + .5, 2.0)], UPV, 1)
    face(bm, [(x0, y0 - 1.5, 2.18), (x1, y0 - 1.5, 2.18), (x1, y0 + .5, 1.98), (x0, y0 + .5, 1.98)], -UPV, 1)
    obox(bm, V((x0 + x1) / 2, y0 - .8, .45), V(1, 0), V(0, 1), UPV, abs(x1 - x0) / 2 - .2, .45, .45, 2)
new_obj('Benches', bm, '02_Bowl', [IM['glass'], red_p, seat_cols[RD]])

# ---------------------------------------------------------------- outside: the offices behind the main stand, the hall behind the south stand, the blocks in the corners
outside(out_d=64.0, under_d=20.0)
sk = bmesh.new()
wall(sk, DR_, 0, ZB, 0, keep=lambda p: p.y < -FY and abs(p.x) < 64, uv=12.0); wall(sk, DR_, 0, ZB, 1, keep=lambda p: not (p.y < -FY and abs(p.x) < 64), uv=12.0)
prism_poly(sk, [(-45.0, FY + 40.0), (53.0, FY + 40.0), (53.0, FY + 80.0), (-45.0, FY + 80.0)], 0, 13.0, 1, 2)
for sx in (-1, 1):
    for sy in (-1, 1): prism_poly(sk, [(sx * 70.0, sy * 52.0), (sx * 90.0, sy * 52.0), (sx * 90.0, sy * 72.0), (sx * 82.0, sy * 80.0), (sx * 70.0, sy * 80.0)], 0, 12.0, 0, 2)
new_obj('Facade', sk, '05_Outside', [IM['skin'], office, conc])
for o in list(D.objects):
    if o.type == 'MESH' and not o.data.polygons: D.objects.remove(o, do_unlink=True)
SHOTS = {'tv': ((0.0, 37.0, 14.0), (0.0, -44.0, 9.0), 66), 'bunnik': ((40.0, 0.0, 10.0), (-100.0, 0.0, 10.0), 62), 'city': ((-40.0, 0.0, 10.0), (100.0, 0.0, 10.0), 62),
         'air': ((170.0, 170.0, 130.0), (0.0, 0.0, 8.0), 40), 'out': ((-120.0, -170.0, 30.0), (0.0, -70.0, 12.0), 50)}
