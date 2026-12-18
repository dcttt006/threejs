# San Siro (Stadio Giuseppe Meazza, Milan; AC Milan and Inter; 1926, the second ring of 1955, the third
# ring, the eleven towers and the roof of 1990), the plan tools/ground_build.py builds it from.
# From OSM (the outline, the three rings' bands of 22 to 24 m each, the eleven towers of 20.6 m across,
# the roof of 260 x 198 m and its red girders round an opening of 124 x 76 m), an aerial picture (the
# girders through the four corner towers, the rows of small vaults, no third ring on the east side) and
# the free photos on Commons (2006-2019):
#   - the seats by side: red in the west, orange in the east, green in the north curve, blue in the
#     south curve; yellow stairways
#   - the first ring at the pitch, the second ring over its back rows, in two bands; the third ring only
#     between the corner towers of the west side and of both ends, its underside raked
#   - four round corner towers carry the roof: clear vaulted sheets on a close grid of steel, hung from
#     red lattice girders 9.5 m deep; the other seven towers stand under the third ring
#   - a row of small vaults over the top of the east side's second ring; a screen hung under the roof
#     over the middle of both sides
#   - outside: the ramps of 1955 winding round the second ring, the towers' own ramps and round openings
# Estimated: the rows (26, 29, 24), the heights (the roof's underside at 56 m), the screens' size.
# The sides stand 3.5 m further back than in Milan.
# The frame: +y the west side (red; the main camera's side, the benches), -y the east side (orange),
# +x the north curve (green), -x the south curve (blue).
STADIUM_NAME = 'SanSiroStadium'
SUN_AZ, SUN_EL = math.radians(156.0), math.radians(46.0)           # an afternoon: from the south-west
FILL = 0.50
FX, FY, FR = 61.5, 40.5, 14.0
XS, YS = FX - FR, FY - FR
FRONT = Ring(rect_nodes(FX, FY, FR, 2.4)); F1 = FRONT
D3 = 43.5
R3 = Ring(rect_nodes(FX + D3, FY + D3, 3.0, 2.4))                   # the third ring's front: straight lines between the corner towers
def on(ring):
    global FRONT; FRONT = ring
RD, OR, GN, BU = range(4)
seat_cols = [seat_mat('R', (0.56, 0.035, 0.05)), seat_mat('O', (0.80, 0.24, 0.035)), seat_mat('G', (0.02, 0.36, 0.20)), seat_mat('B', (0.03, 0.12, 0.50))]
yellow = principled('M_StairYellow', (0.72, 0.52, 0.06), 0.8); lamp = principled('M_Lamp', (1, 1, 0.96), 0.4, (1, 1, 0.95), 1.0)
black = principled('M_Black', (0.012, 0.012, 0.014), 0.7); red_p = principled('M_GirderRed', (0.50, 0.035, 0.045), 0.6)
IM['tower'] = image_material('M_tower', load_asset('tower.png'), 0.9); IM['rooftop'] = image_material('M_rooftop', load_asset('rooftop.png'), 0.6)
lattice = alpha_material('M_Lattice', load_asset('lattice.png'), 0.6)
PLAN_SELF_LIT = {'M_Lamp'}
PLAN_FIXED_LIGHT = {'M_truss': 0.80}                               # the clear roof lets the day through

def sector(p):
    if abs(p.x) <= XS + .01: return RD if p.y > 0 else OR
    return GN if p.x > 0 else BU
R1 = [(.6 + .8 * k, 1.4 + .8 * k, 1.6 + .32 * (k + 1)) for k in range(26)]                     # to 21.4 m out, 9.9 m up
R2 = [(19.0 + .8 * k, 19.8 + .8 * k, 13.6 + .50 * (k + 1)) for k in range(29)]                 # to 42.2 m, 28.1 m
R3R = [(.4 + .8 * k, 1.2 + .8 * k, 35.0 + .62 * (k + 1)) for k in range(24)]                   # from 43.5 m out: to 63.1 m, 49.9 m
X3, Y3 = 92.0, 63.5                                                 # the third ring ends at the corner towers
k3 = lambda p: (p.y > FY + D3 - 1 and abs(p.x) < X3) or (abs(p.x) > FX + D3 - 1 and abs(p.y) < Y3)
tunnel = lambda p, k: p.y > 0 and abs(p.x) < 3.0 and k < 8
tier('Ring1', FRONT, R1, ALL, lambda p, k, q, s: sector(p), gone=tunnel, z0=.32, mouths=((12, 3, 6),), aisle=3)
tier('Ring2', FRONT, R2, ALL, lambda p, k, q, s: sector(p), z0=.50, mouths=((13, 3, 6),), aisle=3)
tier('Ring3', R3, R3R, ('S', 'E'), lambda p, k, q, s: RD if p.y > FY + D3 - 1 and abs(p.x) < X3 else GN if p.x > 0 else BU, keep=lambda p, k: k3(p), z0=.62, mouths=((8, 3, 6),), aisle=3)
for o in D.objects:
    if o.name.startswith('Stairs_'): o.data.materials[0] = yellow


def band(bm_, d, z0, z1, mat, uw, vh, keep=lambda p: True, outward=True):
    # an upright band along the ring with a picture of uw x vh metres
    s_acc = 0.0
    for i in range(FRONT.N):
        a, b = FRONT.P(i, 0, d), FRONT.P(i, 1, d); L = (b - a).length
        if keep(a.lerp(b, .5)):
            face(bm_, [a + UPV * z0, b + UPV * z0, b + UPV * z1, a + UPV * z1], FRONT.nrm(i) * (1 if outward else -1), mat,
                 [(s_acc / uw, z0 / vh), ((s_acc + L) / uw, z0 / vh), ((s_acc + L) / uw, z1 / vh), (s_acc / uw, z1 / vh)])
        s_acc += L


# ---------------------------------------------------------------- the walls, the rings' fronts, the ramps outside
bm, fs, sk = bmesh.new(), bmesh.new(), bmesh.new()
TUN = lambda p: not (p.y > 0 and abs(p.x) < 3.0)
Z1, Z2 = R1[-1][2], R2[-1][2]
strip(bm, 0, 0, 1.6, 0, keep=TUN); flat(bm, 0, .6, 1.6, 0)
flat(bm, 21.4, 23.0, Z1, 1); strip(bm, 23.0, Z1, 12.4, 3); flat(bm, 18.8, 23.0, 12.4, 3, -UPV)       # the dark under the second ring
strip(fs, 18.8, 12.4, 13.6, 0, uv_w=48.0); flat(bm, 18.8, 19.0, 13.6, 0)
flat(bm, 42.2, 43.6, Z2, 1); strip(bm, 43.6, Z2, Z2 + 1.1, 0); flat(bm, 43.6, 43.9, Z2 + 1.1, 0)
band(sk, 43.9, 0, Z2 + 1.1, 0, 48.0, 12.0)                                                         # the ramps of 1955
# the third ring: its front, its raked underside, the wall behind its last row, its ends at the towers
on(R3)
k3s = lambda p: k3(p)
strip(bm, 0, 33.4, 35.0, 0, keep=k3s); flat(bm, 0, .4, 35.0, 0, keep=k3s)
D3B, Z3 = R3R[-1][1] + .2, R3R[-1][2]
for i in range(R3.N):
    if not k3(R3.P(i, .5, 1.0)): continue
    q = lambda u, d_, z: R3.P(i, u, d_) + UPV * z; n_ = R3.nrm(i)
    face(bm, [q(0, 0, 33.4), q(1, 0, 33.4), q(1, D3B, 48.4), q(0, D3B, 48.4)], -UPV - n_ * .2, 1)     # the underside
    face(bm, [q(0, D3B, Z3), q(1, D3B, Z3), q(1, D3B, Z3 + 2.2), q(0, D3B, Z3 + 2.2)], -n_, 0)
    face(bm, [q(0, D3B + .3, 48.4), q(1, D3B + .3, 48.4), q(1, D3B + .3, Z3 + 2.2), q(0, D3B + .3, Z3 + 2.2)], n_, 0)
    face(bm, [q(0, D3B, Z3 + 2.2), q(1, D3B, Z3 + 2.2), q(1, D3B + .3, Z3 + 2.2), q(0, D3B + .3, Z3 + 2.2)], UPV, 0)
P3 = [(0, 33.4), (0, 35.0), (R3R[-1][1], Z3), (D3B, Z3 + 2.2), (D3B, 48.4)]
for sx in (-1, 1):
    xprism(bm, sx * X3, sx * (X3 + .5), [(FY + D3 + d_, z) for d_, z in P3], 0)                      # the west ring's ends
    for sy in (-1, 1): end_wall(bm, sx * (FX + D3), sx * (FX + D3 + 1), sy * Y3, sy * (Y3 + .5), P3, 0, axis='y')
on(F1)
new_obj('Walls', bm, '02_Bowl', [conc, conc_dk, white_p, dark]); new_obj('Fascias', fs, '02_Bowl', [IM['fascia']]); new_obj('Ramps', sk, '05_Outside', [IM['skin']])

# ---------------------------------------------------------------- the eleven towers
TW_C = [(sx * 103.6, sy * 75.2) for sx in (-1, 1) for sy in (-1, 1)]                               # the four that carry the roof
TW_L = [(-57.3, 101.2), (-2.2, 101.2), (52.5, 101.2), (-119.4, 29.6), (-119.4, -29.6), (119.4, 29.6), (119.4, -29.6)]
Z_ROOF = 56.0
tw = bmesh.new()
def under3(p):
    # the height of the third ring's underside over a point behind its front
    d_ = max(p.y - (FY + D3), abs(p.x) - (FX + D3)); return 33.0 + max(0.0, min(D3B, d_)) * (15.0 / D3B)
def drum(c, r_, z0, z1, mat, seg=28):
    zt = z1 if callable(z1) else (lambda p: z1)
    for j in range(seg):
        a0, a1 = 2 * math.pi * j / seg, 2 * math.pi * (j + 1) / seg
        p0, p1 = V(c[0] + r_ * math.cos(a0), c[1] + r_ * math.sin(a0)), V(c[0] + r_ * math.cos(a1), c[1] + r_ * math.sin(a1))
        face(tw, [p0 + UPV * z0, p1 + UPV * z0, p1 + UPV * zt(p1), p0 + UPV * zt(p0)], (p0 + p1) / 2 - V(c[0], c[1]), mat, [(j / seg, z0 / 52.0), ((j + 1) / seg, z0 / 52.0), ((j + 1) / seg, zt(p1) / 52.0), (j / seg, zt(p0) / 52.0)])
    ring_ = [V(c[0] + r_ * math.cos(2 * math.pi * j / seg), c[1] + r_ * math.sin(2 * math.pi * j / seg)) for j in range(seg)]; mid_ = V(c[0], c[1])
    for j in range(seg):
        a_, b_ = ring_[j], ring_[(j + 1) % seg]; face(tw, [a_ + UPV * zt(a_), b_ + UPV * zt(b_), mid_ + UPV * zt(mid_)], UPV, 1)
for c in TW_C: drum(c, 10.3, 0, 52.0, 0); drum(c, 6.0, 52.0, Z_ROOF + .8, 1)
for c in TW_L: drum(c, 10.3, 0, under3, 0)
new_obj('Towers', tw, '05_Outside', [IM['tower'], conc])

# ---------------------------------------------------------------- the roof: clear vaults hung from red girders
RX, RY0, RY1, OX, OY = 130.0, -88.0, 111.0, 62.0, 38.0
top, und, gd, st = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
def slab(x0, x1, y0, y1, cell=13.0):
    nx, ny = max(1, round((x1 - x0) / cell)), max(1, round((y1 - y0) / cell))
    for ix in range(nx):
        for iy in range(ny):
            xa, xb, ya, yb = x0 + (x1 - x0) * ix / nx, x0 + (x1 - x0) * (ix + 1) / nx, y0 + (y1 - y0) * iy / ny, y0 + (y1 - y0) * (iy + 1) / ny
            q = [(xa, ya), (xb, ya), (xb, yb), (xa, yb)]
            face(top, [(x, y, Z_ROOF + .8) for x, y in q], UPV, 0, [(y / 8.0, x / 8.0) for x, y in q])
            face(und, [(x, y, Z_ROOF) for x, y in q], -UPV, 0, [(y / 16.0, x / 16.0) for x, y in q])
slab(-RX, RX, OY, RY1); slab(-RX, RX, RY0, -OY); slab(-RX, -OX, -OY, OY); slab(OX, RX, -OY, OY)
for a, b, n_ in (((-RX, RY0), (RX, RY0), (0, -1)), ((RX, RY0), (RX, RY1), (1, 0)), ((RX, RY1), (-RX, RY1), (0, 1)), ((-RX, RY1), (-RX, RY0), (-1, 0)),
                 ((-OX, -OY), (OX, -OY), (0, 1)), ((OX, -OY), (OX, OY), (-1, 0)), ((OX, OY), (-OX, OY), (0, -1)), ((-OX, OY), (-OX, -OY), (1, 0))):
    face(und, [(*a, Z_ROOF), (*b, Z_ROOF), (*b, Z_ROOF + .8), (*a, Z_ROOF + .8)], V(*n_), 1)
def girder(a, b, z0, z1, w=3.2):
    # a lattice girder from a to b (plan): two open sides, a solid chord over and under them
    a, b = V(*a), V(*b); L = (b - a).length; u = (b - a) / L; s = Vector((-u.y, u.x, 0)) * (w / 2); nb = max(1, round(L / (z1 - z0)))
    for e in (-1, 1):
        o = s * e
        face(gd, [a + o + UPV * z0, b + o + UPV * z0, b + o + UPV * z1, a + o + UPV * z1], o, 0, [(0, 0), (nb, 0), (nb, 1), (0, 1)])
    for z in (z0 + .3, z1 - .3): obox(gd, (a + b) / 2 + UPV * z, u, s.normalized(), UPV, L / 2, w / 2, .3, 1)
ZG0, ZG1, ZG2 = Z_ROOF + .8, Z_ROOF + 10.3, Z_ROOF + 6.3
for sy in (-1, 1): girder((-RX, sy * 75.2), (RX, sy * 75.2), ZG0, ZG1); girder((-OX, sy * OY), (OX, sy * OY), ZG0, ZG1)       # along the pitch: through the corner towers, along the opening
for sx in (-1, 1): girder((sx * 103.6, RY0), (sx * 103.6, RY1), ZG0, ZG1); girder((sx * OX, -75.2), (sx * OX, 75.2), ZG0, ZG1)
for sx in (-1, 1):                                                                                  # the lighter ones between them
    girder((sx * OX, 0), (sx * RX, 0), ZG0, ZG2, 2.4)
    for sy in (-1, 1): girder((sx * OX, sy * OY), (sx * RX, sy * OY), ZG0, ZG2, 2.4); girder((sx * 20.6, sy * OY), (sx * 20.6, RY1 if sy > 0 else RY0), ZG0, ZG2, 2.4)
    girder((sx * OX, 75.2), (sx * OX, RY1), ZG0, ZG2, 2.4)
for a, b, n_ in (((-OX, -OY - .6), (OX, -OY - .6), (0, 1)), ((OX, OY + .6), (-OX, OY + .6), (0, -1)), ((OX + .6, -OY), (OX + .6, OY), (-1, 0)), ((-OX - .6, OY), (-OX - .6, -OY), (1, 0))):
    face(st, [(*a, Z_ROOF - .9), (*b, Z_ROOF - .9), (*b, Z_ROOF - .2), (*a, Z_ROOF - .2)], V(*n_), 0)     # the lamps round the opening
# the small vaults over the top of the east side's second ring
on(F1)
east = lambda p: p.y < 0 and abs(p.x) <= XS + 14
roof(top, und, 35.0, 32.0, 44.4, 32.8, keep=east, th=.3, uv=6.0)
for i in range(FRONT.N):
    if i % 3 == 0 and east(FRONT.P(i, 0, 43.0)): tube(st, FRONT.P(i, 0, 43.7) + UPV * (Z2 + 1.1), FRONT.P(i, 0, 43.7) + UPV * 32.7, .14, 1, 5, step=99)
new_obj('Roof', top, '04_Roof', [IM['rooftop']]); new_obj('RoofUnder', und, '04_Roof', [IM['truss'], white_p]); new_obj('Girders', gd, '04_Roof', [lattice, red_p]); new_obj('RoofSteel', st, '04_Roof', [lamp, steel_w])

# ---------------------------------------------------------------- the two screens: hung under the roof over the middle of both sides
sf_, bm = bmesh.new(), bmesh.new()
SW_, SH_, SZ = 16.0, 9.0, 45.6
for sy in (-1, 1):
    c = V(0, sy * (FY + 31.0)); nm = V(0, -sy); r = Vector((-nm.y, nm.x, 0))
    screen(sf_, bm, c, nm, SW_, SH_, SZ)
    for e in (-1, 1): tube(bm, c - nm * .5 + r * (e * 6.0) + UPV * (SZ + SH_), c - nm * .5 + r * (e * 6.0) + UPV * Z_ROOF, .18, 0, 6, step=99)
new_obj('ScreenBody', bm, '04_Roof', [black]); SCREEN_FACES = [new_obj('ScreenFace_0', sf_, '04_Roof', [live])]

pitch_side(-37.6, 58.6, 38.6, seat_cols[RD], tunnel_y=FY - .2)
# what OSM draws of the stadium itself (the roof, the girders, the towers, the gates) is built above
OSM['buildings'] = [b for b in OSM['buildings'] if not (max(max(abs(q[0]), abs(q[1])) for q in b['pts']) < 175 and str(b.get('height')) in ('65', '55', '68', '30', '7.5', '8'))]
on(F1); outside(out_d=74.0, under_d=30.0)
for o in list(D.objects):
    if o.type == 'MESH' and not o.data.polygons: D.objects.remove(o, do_unlink=True)
SHOTS = {'tv': ((0.0, 37.0, 17.0), (0.0, -44.0, 16.0), 68), 'north': ((-50.0, 0.0, 14.0), (100.0, 0.0, 24.0), 70), 'south': ((50.0, 0.0, 14.0), (-100.0, 0.0, 24.0), 70),
         'west': ((0.0, -36.0, 12.0), (0.0, 80.0, 26.0), 74), 'ne': ((-40.0, 30.0, 10.0), (90.0, -70.0, 30.0), 64), 'air': ((-250.0, -230.0, 200.0), (0.0, 0.0, 20.0), 40),
         'drone': ((-10.0, 10.0, 260.0), (0.0, 0.0, 0.0), 52), 'out': ((-190.0, -190.0, 40.0), (-40.0, -40.0, 30.0), 52), 'up': ((0.0, 0.0, 2.0), (0.0, 0.001, 60.0), 100)}
