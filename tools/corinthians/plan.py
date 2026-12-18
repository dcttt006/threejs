# The Neo Química Arena (Arena Corinthians, São Paulo, 2014; Corinthians), the plan tools/ground_build.py
# builds it from. From OSM (the frame), an aerial picture (a white roof of 190 x 246 m round an opening
# of 148 x 115 m: two slabs over the long sides, a narrow bridge between them over each end, the
# ground's name on both slabs) and the free photos on Commons (2014-2026):
#   - a lower tier all round, curved at the corners, its front rows in the open
#   - the west side: two floors of boxes, an upper tier, two more floors of glass under the roof
#   - the east side: a taller upper tier straight over the lower one
#   - both ends open above the lower tier: a terrace behind the top row, a wide screen on a frame in
#     the middle of it, the sky and the town under the roof's bridge. The north end is a standing terrace
#   - white seats; a white roof with a smooth underside, a strip of glass on white trusses along its
#     front, the lamps under that strip
# Estimated: the rows (34, 18 and 30), the heights (the roof's underside at 38 m, its top at 43 m), the
# screens (30 x 7.5 m), how far the buildings run behind the stands.
# The frame: +y the west side (the main camera's side, the benches), -y the east side, +x the north end.
STADIUM_NAME = 'NeoQuimicaArena'
SUN_AZ, SUN_EL = math.radians(50.0), math.radians(52.0)
FILL = 0.50
SEAT_W = 0.45
FX, FY, FR = 61.5, 40.5, 12.0
XS, YS = FX - FR, FY - FR
F1 = FRONT = Ring(rect_nodes(FX, FY, FR, 2.4))
def on(r):
    global FRONT
    FRONT = r
UX = 63.0                                                           # the upper tiers run straight on past the corners
def side_ring(hx_, step):
    n_ = round(2 * hx_ / step); pts = [(V(hx_ - 2 * hx_ * k / n_, FY), V(0, 1), 'S') for k in range(n_)] + [(V(-hx_, FY), V(0, 1), 'X')]
    return Ring(pts + [(V(-hx_ + 2 * hx_ * k / n_, -FY), V(0, -1), 'S') for k in range(n_)] + [(V(hx_, -FY), V(0, -1), 'X')])
R2 = side_ring(UX, 2.4)
WH, WH2 = range(2)
seat_cols = [seat_mat('W', (0.80, 0.80, 0.78)), seat_mat('W2', (0.70, 0.70, 0.69))]
lamp = principled('M_Lamp', (1, 1, 0.96), 0.4, (1, 1, 0.95), 1.0); black = principled('M_Black', (0.012, 0.012, 0.014), 0.7)
IM['name'] = image_material('M_name', load_asset('name.png'), 0.6)
PLAN_SELF_LIT = {'M_Lamp'}
PLAN_FIXED_LIGHT = {'M_truss': 0.74}
LOW = [(.6 + .8 * k, 1.4 + .8 * k, 1.0 + .36 * (k + 1)) for k in range(34)]                    # to 27.8 m out, 13.2 m up
UPW = [(27.0 + .8 * k, 27.8 + .8 * k, 19.6 + .56 * (k + 1)) for k in range(18)]                # to 41.4 m, 29.7 m
UPE = [(27.0 + .8 * k, 27.8 + .8 * k, 16.0 + .56 * (k + 1)) for k in range(30)]                # to 51 m, 32.8 m
Z_L, Z_UW, Z_UE, Z_R, Z_T = LOW[-1][2], UPW[-1][2], UPE[-1][2], 38.0, 43.0
YW, YE = FY + 42.6, FY + 52.2                                       # the buildings' faces behind the west and the east stand
YO, YR, XR = 115.0, 123.0, 95.0                                     # their outer walls, the roof's edge, their ends
white = lambda p, k, q, s: WH2 if h01(int(s // 5), k // 3, 5) < .18 else WH
tunnel = lambda p, k: p.y > 0 and abs(p.x) < 3.0 and k < 7
tier('Low', F1, LOW, ALL, white, gone=tunnel, stand=lambda p, k: p.x > FX and abs(p.y) < YS, z0=.36, mouths=((16, 3, 8),), aisle=4)
tier('UpW', R2, UPW, ('S',), white, keep=lambda p, k: p.y > 0, z0=.56, mouths=((5, 3, 8),), aisle=4)
tier('UpE', R2, UPE, ('S',), white, keep=lambda p, k: p.y < 0, z0=.56, mouths=((8, 3, 8),), aisle=4)
bm, gl, fs = bmesh.new(), bmesh.new(), bmesh.new()
TUN = lambda p: not (p.y > 0 and abs(p.x) < 3.0)
strip(bm, 0, 0, 1.0, 1, keep=TUN); flat(bm, 0, .6, 1.0, 1)
on(R2)
W_, E_ = (lambda p: p.y > 1.0), (lambda p: p.y < -1.0)
flat(bm, 27.8, 29.0, Z_L, 1, keep=lambda p: abs(p.y) > 1.0 and abs(p.x) < XS)
strip(gl, 29.0, Z_L, 18.4, 0, keep=W_, uv_w=8.0, uv_h=2.0); flat(bm, 27.0, 29.0, 18.4, 3, -UPV, keep=W_); strip(fs, 27.0, 18.4, 19.6, 0, keep=W_, uv_w=48.0); flat(bm, 27.0, 27.2, 19.6, 0, keep=W_)
strip(bm, 29.0, Z_L, 14.8, 3, keep=E_); flat(bm, 27.0, 29.0, 14.8, 3, -UPV, keep=E_); strip(fs, 27.0, 14.8, 16.0, 0, keep=E_, uv_w=48.0); flat(bm, 27.0, 27.2, 16.0, 0, keep=E_)
flat(bm, 41.4, 42.6, Z_UW, 1, keep=W_); flat(bm, 51.0, 52.2, Z_UE, 1, keep=E_)
on(F1)
PW_ = [(0, Z_L), (0, 20.8), (14.4 / 15.6, Z_UW + 1.0), (1, Z_UW + 1.0), (1, Z_L)]; PE_ = [(0, Z_L), (0, 17.2), (24.0 / 25.2, Z_UE + 1.0), (1, Z_UE + 1.0), (1, Z_L)]
for sx in (-1, 1):                                                  # the upper tiers' ends
    end_wall(bm, sx * UX, sx * (UX + .5), FY + 27.0, YW, PW_, 2); end_wall(bm, sx * UX, sx * (UX + .5), -(FY + 27.0), -YE, PE_, 2)
# behind each end: a terrace at the top row's height between the two buildings, its wall to the street
arc = sorted([F1.P(i, 0, 27.8) for i in range(F1.N) if F1.n[i][0].x >= XS - 1e-6], key=lambda q: -math.atan2(q.y, q.x))
for sx in (-1, 1):
    f = face(bm, [(sx * x, y, Z_L) for x, y in [(XS, -YE), (XR + 2.0, -YE), (XR + 2.0, YW), (XS, YW)] + [(q.x, q.y) for q in arc]], UPV, 1)
    bmesh.ops.triangulate(bm, faces=[f], quad_method='BEAUTY', ngon_method='EAR_CLIP')
    face(bm, [(sx * (XR + 2.0), -YE, 0), (sx * (XR + 2.0), YW, 0), (sx * (XR + 2.0), YW, Z_L + 1.1), (sx * (XR + 2.0), -YE, Z_L + 1.1)], Vector((sx, 0, 0)), 0)
    face(bm, [(sx * (XR + 2.0), -YE, Z_L), (sx * (XR + 2.0), YW, Z_L), (sx * (XR + 2.0), YW, Z_L + 1.1), (sx * (XR + 2.0), -YE, Z_L + 1.1)], Vector((-sx, 0, 0)), 2)
new_obj('Walls', bm, '02_Bowl', [conc, conc_dk, white_p, dark, black]); new_obj('Boxes', gl, '02_Bowl', [IM['glass']]); new_obj('Fascias', fs, '02_Bowl', [IM['fascia']])
# the two buildings: their faces to the pitch, their ends, their outer walls
sk, gw = bmesh.new(), bmesh.new()
def quad(bm_, a, b, z0, z1, nrm, mat, uv=12.0):
    L_ = math.hypot(b[0] - a[0], b[1] - a[1]); face(bm_, [(*a, z0), (*b, z0), (*b, z1), (*a, z1)], Vector(nrm), mat, [(0, z0 / uv), (L_ / uv, z0 / uv), (L_ / uv, z1 / uv), (0, z1 / uv)])
quad(gw, (-XR, YW), (XR, YW), Z_L, Z_R, (0, -1, 0), 0, 8.0)          # west: glass from the terrace to the roof
for z_ in (Z_L, 17.3, 21.4, 25.5, 29.7, 33.8): quad(sk, (-XR, YW - .15), (XR, YW - .15), z_, z_ + .8, (0, -1, 0), 0)      # the floors' white edges between the glass
quad(sk, (-XR, -YE), (XR, -YE), Z_L, Z_R - 4.0, (0, 1, 0), 0); quad(gw, (-XR, -YE), (XR, -YE), Z_R - 4.0, Z_R, (0, 1, 0), 0, 8.0)      # east: white, a band of glass under the roof
for sx in (-1, 1):
    quad(sk, (sx * XR, YW), (sx * XR, YO), 0, Z_R, (sx, 0, 0), 0); quad(sk, (sx * XR, -YE), (sx * XR, -YO), 0, Z_R, (sx, 0, 0), 0)
quad(gw, (-XR, YO), (XR, YO), 0, Z_R, (0, 1, 0), 0, 8.0); quad(gw, (-XR, -YO), (XR, -YO), 0, Z_R, (0, -1, 0), 0, 8.0)
new_obj('Shell', sk, '05_Outside', [IM['skin']]); new_obj('ShellGlass', gw, '05_Outside', [IM['glass']])
# the roof: a slab over each building, a strip of glass on trusses before it, a bridge over each end
top, und, st, nm_ = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
Y0, Y1 = FY + 17.0, FY + 27.0                                       # the glass strip: from the roof's front edge to the slab
XB0, XB1 = 74.0, 94.0                                               # the bridges
def slab(x0, x1, y0, y1, z0, z1, uv=10.0):
    face(top, [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], UPV, 0)
    face(und, [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], -UPV, 0, [(x0 / uv, y0 / uv), (x1 / uv, y0 / uv), (x1 / uv, y1 / uv), (x0 / uv, y1 / uv)])
    for a, b, n_ in (((x0, y0), (x1, y0), (0, -1, 0)), ((x1, y0), (x1, y1), (1, 0, 0)), ((x1, y1), (x0, y1), (0, 1, 0)), ((x0, y1), (x0, y0), (-1, 0, 0))):
        face(und, [(*a, z0), (*b, z0), (*b, z1), (*a, z1)], Vector(n_), 1)
for sy in (-1, 1):
    ya, yb = sorted((sy * Y1, sy * YR)); slab(-XR, XR, ya, yb, Z_R, Z_T)
    ya, yb = sorted((sy * Y0, sy * Y1)); slab(-XR, XR, ya, yb, Z_T - 2.2, Z_T - 1.4)
    face(st, [(-70.0, sy * (Y0 + .8), Z_T - 2.9), (70.0, sy * (Y0 + .8), Z_T - 2.9), (70.0, sy * (Y0 + .8), Z_T - 2.3), (-70.0, sy * (Y0 + .8), Z_T - 2.3)], Vector((0, -sy, 0)), 1)      # the lamps under the strip
for sx in (-1, 1):
    xa, xb = sorted((sx * XB0, sx * XB1)); slab(xa, xb, -Y0, Y0, Z_T - 2.2, Z_T - .6)
    tube(st, Vector((sx * (XB0 + .5), -Y0, Z_R - 1.0)), Vector((sx * (XB0 + .5), Y0, Z_R - 1.0)), .32, 0, 6, step=99)      # the pipe hung under the bridge
    for k in range(1, 10): tube(st, Vector((sx * (XB0 + .5), -Y0 + 2 * Y0 * k / 10, Z_R - 1.0)), Vector((sx * (XB0 + .5), -Y0 + 2 * Y0 * k / 10, Z_T - 2.2)), .14, 0, 5, step=99)
face(nm_, [(-40.0, -112.0, Z_T + .06), (40.0, -112.0, Z_T + .06), (40.0, -74.0, Z_T + .06), (-40.0, -74.0, Z_T + .06)], UPV, 0, U(0, 1, 0, 1))     # the name on both slabs, its head to the pitch
face(nm_, [(40.0, 112.0, Z_T + .06), (-40.0, 112.0, Z_T + .06), (-40.0, 74.0, Z_T + .06), (40.0, 74.0, Z_T + .06)], UPV, 0, U(0, 1, 0, 1))
new_obj('Roof', top, '04_Roof', [white_p]); new_obj('RoofUnder', und, '04_Roof', [IM['truss'], white_p]); new_obj('RoofSteel', st, '04_Roof', [steel_w, lamp]); new_obj('RoofName', nm_, '04_Roof', [IM['name']])
sf_, bm = bmesh.new(), bmesh.new()
for sx in (-1, 1): screen(sf_, bm, V(sx * (FX + 30.0), 0), V(-sx, 0), 30.0, 7.5, Z_L + 3.6, uv=(0, 1, 160 / 576, 416 / 576), legs=3.6)      # four times as wide as high: the middle band of the game's picture (game.screen.js)
new_obj('ScreenBody', bm, '02_Bowl', [black]); SCREEN_FACES = [new_obj('ScreenFace_0', sf_, '02_Bowl', [live])]
pitch_side(-37.6, 58.6, 38.6, seat_cols[WH], tunnel_y=FY - .2)
outside(out_d=84.0, under_d=20.0)
for o in list(D.objects):
    if o.type == 'MESH' and not o.data.polygons: D.objects.remove(o, do_unlink=True)
SHOTS = {'tv': ((0.0, 37.0, 16.0), (0.0, -44.0, 10.0), 66), 'north': ((-50.0, 0.0, 12.0), (100.0, 0.0, 14.0), 70), 'west': ((0.0, -37.0, 16.0), (0.0, 44.0, 12.0), 66), 'air': ((-240.0, -220.0, 180.0), (0.0, 0.0, 14.0), 40)}
