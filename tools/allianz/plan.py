# The Allianz Arena (Munich, 2005; FC Bayern München), the plan tools/ground_build.py builds it from.
# From OSM (the outline, 261 x 227 m; the plinth it stands on and the esplanade over the car park, both
# 8.5 m high), the operator's figures (the floor 120 x 83 m, the front rows 7.5 m from the pitch behind
# a wall of 1.2 m; three tiers at about 24, 30 and 34 degrees; the whole 258 x 227 x 52 m; two video
# walls of 200 m2, 16:9, over the north and the south goal) and the free photos on Commons (2023, 2024):
#   - the seats since 2018: the lower tier grey, the middle tier red, the upper tier grey under two red
#     rows; on the east side FC (red, upper tier) over BAYERN (white, middle tier) over MÜNCHEN (red,
#     lower tier); Mia san mia in red script along the west side's lower tier; the club's crest over all
#     three tiers of the north end; red stairways
#   - a blue ribbon along the front of the middle and the upper tier, a red one (FC BAYERN MÜNCHEN)
#     along the boxes between them
#   - the roof from under it: dark cloth on its steel, the white rim round the opening, the lamps along it;
#     each video wall in a black frame hung under the roof over the upper tier
#   - outside: the white foil cushions in diamonds over the whole shell and the roof, a dark band of
#     doors under them, Allianz Arena in blue on both sides
# Estimated: the rows (26, 17, 18), the heights inside, the shell's section.
# The ends stand 1.5 m further back than in Munich: the game clears 9 m behind each goal.
# The frame: +y the west side (the main stand, the main camera's side), -y the east, +x the north end.
STADIUM_NAME = 'AllianzStadium'
SUN_AZ, SUN_EL = math.radians(120.0), math.radians(46.0)           # an afternoon in May: from the south-west
FILL = 0.46                                                         # the roof lets light through: the stands are not dark under it
FX, FY, FR = 61.5, 41.5, 24.0
FRONT = Ring(rect_nodes(FX, FY, FR, 3.0))
GR, RD, WH, BL, GR2 = range(5)
seat_cols = [seat_mat('G', (0.31, 0.33, 0.36)), seat_mat('R', (0.60, 0.022, 0.04)), seat_mat('W', (0.84, 0.84, 0.82)), seat_mat('B', (0.02, 0.16, 0.46)), seat_mat('G2', (0.26, 0.28, 0.31))]
red_p = principled('M_RedPaint', (0.55, 0.03, 0.045), 0.7); lamp = principled('M_Lamp', (1, 1, 0.96), 0.4, (1, 1, 0.95), 1.0)
plaza = principled('M_Plaza', (0.50, 0.49, 0.47), 0.9); black = principled('M_Black', (0.012, 0.012, 0.014), 0.7)
IM['fascia2'] = image_material('M_fascia2', load_asset('fascia2.png'), 0.8)
sign_m = alpha_material('M_Sign', load_asset('sign.png'), 0.6)
PLAN_SELF_LIT = {'M_Lamp', 'M_fascia2', 'M_Sign'}
PLAN_FIXED_LIGHT = {'M_truss': 0.52}                              # the roof's cloth from under it: lit by the pitch and the sky through the foil (photos)

# ---------------------------------------------------------------- the words and the crest in the seats
def mask(name):
    a = asset_pixels(name)[..., 0]; h, w = a.shape
    return lambda u, v: 0 <= u < 1 and 0 <= v < 1 and a[int(v * h), int(u * w)] > .5
M_BAYERN, M_MUNCHEN, M_FC, M_MIA = mask('bayern.png'), mask('munchen.png'), mask('fc.png'), mask('mia.png')
CREST = asset_pixels('crest.png'); CH, CW = CREST.shape[:2]
W_CREST, Z0C, Z1C = 46.0, 3.4, 33.2                                # the crest as seen from the other end: 46 m wide, from 3.4 to 33.2 m up
def crest_at(p, z):
    if p.x < FX or abs(p.y) >= W_CREST / 2: return None
    u, v = (W_CREST / 2 - p.y) / W_CREST, (Z1C - z) / (Z1C - Z0C)
    if not (0 <= u < 1 and 0 <= v < 1): return None
    r, g, b, a = CREST[int(v * CH), int(u * CW)]
    if a < .5: return None
    return BL if (b > .2 and r < .25) else RD if (r > .4 and g < .25) else WH
def word_at(msk, p, k, xa, xb, k0, k1):
    # a word along a side: from xa (its left for who reads it) to xb, its foot on row k0, its top on k1
    return msk((p.x - xa) / (xb - xa), (k1 + .5 - k) / (k1 - k0 + 1))
EAST = lambda p: p.y < -FY and abs(p.x) < FX - FR + 2
WEST = lambda p: p.y > FY and abs(p.x) < FX - FR + 2

LOW = [(.8 + .8 * k, 1.6 + .8 * k, 1.2 + .356 * (k + 1)) for k in range(26)]                    # 24 degrees: to 21.6 m out, 10.5 m up
MID = [(21.0 + .8 * k, 21.8 + .8 * k, 13.4 + .46 * (k + 1)) for k in range(17)]                 # 30 degrees: to 34.6 m, 21.2 m
UP = [(34.4 + .8 * k, 35.2 + .8 * k, 26.4 + .54 * (k + 1)) for k in range(18)]                  # 34 degrees: to 48.8 m, 36.1 m
def grey(p, k, s): return GR2 if h01(int(s // 5), k // 2, 9) < .12 else GR
def colour_low(p, k, q, s):
    c = crest_at(p, LOW[k][2])
    if c is not None: return c
    if EAST(p) and word_at(M_MUNCHEN, p, k, 39.0, -39.0, 7, 18): return RD
    if WEST(p) and word_at(M_MIA, p, k, -37.0, 37.0, 6, 20): return RD
    return grey(p, k, s)
def colour_mid(p, k, q, s):
    c = crest_at(p, MID[k][2])
    if c is not None: return c
    if EAST(p) and word_at(M_BAYERN, p, k, 36.0, -36.0, 4, 13): return WH
    return RD
def colour_up(p, k, q, s):
    c = crest_at(p, UP[k][2])
    if c is not None: return c
    if k >= 16: return RD
    if EAST(p) and word_at(M_FC, p, k, 29.5, 12.5, 4, 13): return RD
    return grey(p, k, s)

tunnel = lambda p, k: p.y > 0 and abs(p.x) < 3.0 and k < 8
tier('Low', FRONT, LOW, ALL, colour_low, gone=tunnel, z0=.36, mouths=((12, 4, 9),), aisle=3)
tier('Mid', FRONT, MID, ALL, colour_mid, z0=.46, mouths=((6, 4, 9),), aisle=3)
tier('Up', FRONT, UP, ALL, colour_up, z0=.54, mouths=((6, 4, 9),), aisle=3)
for nm_ in ('Stairs_Low', 'Stairs_Up'): D.objects[nm_].data.materials[0] = red_p      # the red stairways (photos)

# ---------------------------------------------------------------- the walls, the ribbons, the boxes
bm, gl, fs, f2 = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
TUN = lambda p: not (p.y > 0 and abs(p.x) < 3.0)
strip(bm, 0, 0, 1.2, 1, keep=TUN)
Z_L, Z_M, Z_U = LOW[-1][2], MID[-1][2], UP[-1][2]
# behind the lower tier: its walk and the dark of the concourse under the middle tier, the blue ribbon on that tier's front
flat(bm, 21.6, 24.5, Z_L, 1); strip(bm, 24.5, Z_L, 12.2, 4)
flat(bm, 20.9, 24.5, 12.2, 4, -UPV); strip(fs, 20.9, 12.2, 13.5, 0, uv_w=48.0); flat(bm, 20.9, 21.0, 13.5, 0)
# the boxes over the middle tier behind their red band, the upper tier's blue front over them
flat(bm, 34.6, 35.0, Z_M, 0); strip(f2, 34.95, Z_M, Z_M + 1.2, 0, uv_w=48.0); strip(gl, 35.5, Z_M + 1.2, 25.2, 0, uv_w=8.0)
flat(bm, 34.3, 35.5, 25.2, 4, -UPV); strip(fs, 34.3, 25.2, 26.5, 0, uv_w=48.0); flat(bm, 34.3, 34.4, 26.5, 0)
# the red wall behind the upper tier's last row, the walk behind it
strip(bm, 48.9, Z_U, Z_U + 2.6, 3); flat(bm, 48.9, 52.5, Z_U + 2.6, 1)
new_obj('Walls', bm, '02_Bowl', [conc, conc_dk, white_p, red_p, black]); new_obj('Boxes', gl, '02_Bowl', [IM['glass']])
new_obj('Fascias', fs, '02_Bowl', [IM['fascia']]); new_obj('Fascias2', f2, '02_Bowl', [IM['fascia2']])

# ---------------------------------------------------------------- the shell: the cushions outside and over the roof, the cloth under it
def loft(bm_, prof, mat, uw=None, vh=1.0, flip=False):
    # a skin along the ring through the profile's points (metres out, metres up); uw, vh: the picture's size in metres
    vs = [0.0]
    for (d0, z0), (d1, z1) in zip(prof, prof[1:]): vs.append(vs[-1] + math.hypot(d1 - d0, z1 - z0))
    Ls = [(FRONT.P(i, 1, 66.0) - FRONT.P(i, 0, 66.0)).length for i in range(FRONT.N)]
    if uw: uw = sum(Ls) / max(1, round(sum(Ls) / uw))                # a whole number of pictures round the ring
    s_acc = 0.0
    for i in range(FRONT.N):
        for j in range(len(prof) - 1):
            (d0, z0), (d1, z1) = prof[j], prof[j + 1]
            q = [FRONT.P(i, 0, d0) + UPV * z0, FRONT.P(i, 1, d0) + UPV * z0, FRONT.P(i, 1, d1) + UPV * z1, FRONT.P(i, 0, d1) + UPV * z1]
            n_ = (FRONT.nrm(i) * (z1 - z0) - UPV * (d1 - d0)) * (-1 if flip else 1)
            uv_ = [(s_acc / uw, vs[j] / vh), ((s_acc + Ls[i]) / uw, vs[j] / vh), ((s_acc + Ls[i]) / uw, vs[j + 1] / vh), (s_acc / uw, vs[j + 1] / vh)] if uw else None
            face(bm_, q, n_, mat, uv_)
        s_acc += Ls[i]


D_BASE = 64.5
CUSH = [(66.0, 12.6), (68.2, 15.4), (69.8, 19.0), (70.9, 23.5), (71.3, 28.0), (70.9, 32.5), (69.6, 37.0), (67.4, 41.2), (64.0, 44.8), (59.5, 47.6), (54.0, 49.6), (47.0, 50.9),
        (38.0, 51.4), (28.0, 50.6), (18.0, 49.0), (9.0, 47.2), (3.2, 45.9)]
UNDER = [(3.2, 44.7), (10.0, 45.8), (20.0, 46.9), (32.0, 47.7), (44.0, 48.1), (52.5, 48.1)]
sk, un, st = bmesh.new(), bmesh.new(), bmesh.new()
loft(sk, CUSH, 0, uw=16.0, vh=4.4)
loft(sk, [(3.2, 45.9), (2.3, 45.3), (3.2, 44.7)], 1)                # the white rim round the opening
loft(un, UNDER, 0, uw=12.0, vh=12.0)
wall(un, 52.5, Z_U + 2.6, 48.1, 1, outward=False)                    # the dark behind the upper tier
wall(sk, D_BASE, 8.5, 12.8, 2); loft(sk, [(D_BASE, 12.6), (66.0, 12.6)], 3, flip=True)       # the band of doors under the cushions
wall(st, 3.9, 44.0, 44.5, 1, outward=False)                          # the lamps along the roof's edge
for i in range(0, FRONT.N, 6):                                       # the loudspeakers hung under the roof
    q = FRONT.P(i, 0, 14.0); n_ = FRONT.nrm(i); obox(st, q + UPV * 44.9, Vector((-n_.y, n_.x, 0)), n_, UPV, .9, .7, 1.0, 2)
for i in range(3, FRONT.N, 12):                                      # and the long bars of lamps
    a, b = FRONT.P(i, 0, 27.0), FRONT.P(i + 3, 0, 27.0); tube(st, a + UPV * 46.6, b + UPV * 46.6, .28, 2, 6, step=99)
# Allianz Arena in blue on both sides
for sy in (-1, 1):
    for k in range(10):
        xa, xb = (20.0 - 4 * k, 16.0 - 4 * k) if sy > 0 else (-20.0 + 4 * k, -16.0 + 4 * k)
        ya, yb = sy * (FY + 71.3 + .35), sy * (FY + 70.2 + .35)
        face(sk, [(xa, ya, 29.6), (xb, ya, 29.6), (xb, yb, 34.6), (xa, yb, 34.6)], Vector((0, sy, .2)), 4, [(k / 10, 0), ((k + 1) / 10, 0), ((k + 1) / 10, 1), (k / 10, 1)])
new_obj('Shell', sk, '04_Roof', [IM['skin'], white_p, IM['glass'], conc_dk, sign_m]); new_obj('RoofUnder', un, '04_Roof', [IM['truss'], black])
new_obj('RoofSteel', st, '04_Roof', [steel_w, lamp, black])

# ---------------------------------------------------------------- the two video walls: 18.9 x 10.6 m, each in its black frame under the roof
sf_, bm = bmesh.new(), bmesh.new()
VW, VH_, VZ = 18.86, 10.61, 36.9
for sx in (-1, 1):
    c = V(sx * (FX + 46.0), 0); nm = V(-sx, 0); r = V(0, -sx)
    screen(sf_, bm, c, nm, VW, VH_, VZ)
    obox(bm, c - nm * 2.4 + UPV * (VZ + VH_ / 2), r, nm, UPV, VW / 2 + 1.4, 1.5, VH_ / 2 + .9, 0)
    for e in (-1, 1):
        for dd in (.8, 3.6): tube(bm, c - nm * dd + r * (e * (VW / 2 + .8)) + UPV * (VZ + VH_), c - nm * dd + r * (e * (VW / 2 + .8)) + UPV * 48.4, .2, 0, 6, step=99)
new_obj('ScreenBody', bm, '04_Roof', [black]); SCREEN_FACES = [new_obj('ScreenFace_0', sf_, '04_Roof', [live])]

pitch_side(-37.6, 58.6, 38.6, seat_cols[RD], tunnel_y=FY - .2)

# ---------------------------------------------------------------- outside: the plinth the arena stands on, the esplanade over the car park
def holds(pts_, x, y): return inside_poly(x, y, pts_)
special = [b for b in OSM['buildings'] if holds(b['pts'], 0, 0) or 'Parkhaus der Allianz' in (b.get('name') or '')]
OSM['buildings'] = [b for b in OSM['buildings'] if b not in special]
outside(out_d=74.0, under_d=20.0)
bm = bmesh.new(); H_P = 8.5
ring30 = [(FRONT.P(i, 0, 30.0).x, FRONT.P(i, 0, 30.0).y) for i in range(FRONT.N)]
for b in special:
    pts_ = [(max(-336.0, min(336.0, x)), max(-336.0, min(336.0, y))) for x, y in (b['pts'][:-1] if b['pts'][0] == b['pts'][-1] else b['pts'])]
    # its top: the outline filled in, round the hole of the bowl where it lies under the arena
    loops = [pts_] + ([ring30] if holds(pts_, 0, 0) else [])
    edges = []
    for lp in loops:
        vs_ = [bm.verts.new((x, y, H_P)) for x, y in lp]
        edges += [bm.edges.new((vs_[k], vs_[(k + 1) % len(vs_)])) for k in range(len(vs_))]
    for f_ in bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=edges)['geom']:
        if isinstance(f_, bmesh.types.BMFace):
            f_.material_index = 0; f_.normal_update()
            if f_.normal.z < 0: f_.normal_flip()
    sa = sum(pts_[k][0] * pts_[(k + 1) % len(pts_)][1] - pts_[(k + 1) % len(pts_)][0] * pts_[k][1] for k in range(len(pts_)))
    for k in range(len(pts_)):
        a_, c_ = pts_[k], pts_[(k + 1) % len(pts_)]
        face(bm, [(*a_, 0), (*c_, 0), (*c_, H_P), (*a_, H_P)], Vector((c_[1] - a_[1], a_[0] - c_[0], 0)) * (1 if sa > 0 else -1), 1)
new_obj('Plinth', bm, '05_Outside', [plaza, conc])
SHOTS = {'tv': ((0.0, 60.0, 22.0), (0.0, -40.0, 14.0), 54), 'north': ((-96.0, 0.0, 31.0), (80.0, 0.0, 16.0), 56), 'east': ((-74.0, 28.0, 30.0), (20.0, -62.0, 14.0), 60),
         'west': ((-80.0, -20.0, 28.0), (10.0, 60.0, 10.0), 60), 'out': ((-250.0, -170.0, 45.0), (0.0, 0.0, 28.0), 42), 'air': ((-300.0, -270.0, 240.0), (0.0, 0.0, 20.0), 40)}
