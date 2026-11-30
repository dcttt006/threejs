# Builds the Parc des Princes (Paris 16e, Roger Taillibert, 1972) from nothing
# and exports it for the game, the way De Kuip and the ArenA are built: real
# metres, the plan from OpenStreetMap, a summer afternoon, the town round it.
#   blender -b --factory-startup --python tools/parc_build.py -- <out.blend> <out.glb> <texture dir> [quick [shot ...]]
#   quick: no light bakes and no export, only preview renders into <texture dir>
# The pictures it needs come from tools/parc_assets.py, the plan from
# tools/parc_osm.py.
#
# The facts (Techniques et Architecture, n° 1, 30e série, December 1968, the
# architect's own description; the BnF; Wikipedia; the photos img/1-16.png):
#   - the outer envelope an ellipse of 251.50 x 191 m; the inner one (the foot
#     of the stands) arcs of 284 m radius centred on the ellipse's axes, joined
#     in the corners by arcs of 20.452 m (OSM's outline agrees within 0.7 m)
#   - 50 portiques of prestressed concrete on the radii of the inner arcs, 13
#     to a quarter, numbered from the minor axis (1) to the major axis (13);
#     their length 45.60 m (n° 1, by the minor axis) down to 32.50 m (n° 8, in
#     the corners) and their height over the ground 34.30 m down to 24.90 m;
#     each a solid foot to level 1, a hollow curved upright with trapezoid
#     sections (4.60 to 5.80 m at its head) and a hollow console over the
#     roof, 6.10 m deep at its root; the whole leans outwards
#   - a horizontal band right round the roof's inner edge carrying the
#     floodlights and the sound (today the blue LED face with the club's
#     words); the roof itself undulates with the portiques, falling towards
#     the pitch; its back closed by precast panels down to level 4
#   - the pitch at 34.38, level 0 (the street) at 37.50-38.00, level 1 at
#     41.50-43.20, level 2 at 45.50-47.00, level 4 at 53.50-60.40 (it
#     undulates with the roof); two tiers of 23 000 and 27 000 places
#     (47 929 since the renovation for Euro 2016), no column in the stands
#   - the photos: blue seats, red and white drawings in them (the Eiffel
#     Tower over the players' tunnel, red wedges in the corners, red and white
#     rows along the upper tier's front), the vomitories under navy boxes
#     with the airline's sign, the LED ribbon on the upper tier's front, the
#     pitch on a royal blue surround with PARIS SAINT-GERMAIN and the crest
#     behind both goals, the two giant screens in the corners of the Auteuil
#     and Boulogne ends (seats were taken out for them in 1999) with the
#     match on them as on television and the score in a box at its top left
#     (photo 1), the clock board with PURNELL under it
#   - outside: the portiques' raw concrete blades round the bowl, banners on
#     the panels between them, the forecourt; Stade Jean-Bouin across the
#     avenue behind the Auteuil end, the Boulevard Périphérique under the
#     stadium, the town of Paris and Boulogne round it (OSM)
# The frame: x towards the Boulogne end, y towards the Tribune Paris (the
# match camera's side); the stand with the tunnel lies at -y.
import bpy, bmesh, math, os, random, sys, time, json, bisect
import numpy as np
from mathutils import Vector, Matrix

ARGS = sys.argv[sys.argv.index('--') + 1:]
OUT_BLEND, OUT_GLB, TEX_DIR = ARGS[:3]
QUICK = 'quick' in ARGS[3:]
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, 'parc')
ROOT = os.path.dirname(HERE)
os.makedirs(TEX_DIR, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
D = bpy.data
sc = bpy.context.scene
for name in ('01_Pitch', '02_Bowl', '03_Seats', '04_Roof', '05_Outside', '06_Backdrop'):
    c = D.collections.new(name)
    sc.collection.children.link(c)

# ---------------------------------------------------------------- dimensions (metres, the pitch at z = 0)
PW, PL = 105.0, 68.0
LINE = 0.12
UPV = Vector((0, 0, 1))
SEAT_W, AISLE_W = 0.5, 1.1
GAIN = 2.0
OSM = json.load(open(os.path.join(ASSETS, 'osm.json')))
_ring = lambda pts: pts[:-1] if pts[0] == pts[-1] else pts
OUTLINE = _ring(OSM['ways']['stadium_outer'])
R_SIDE, R_CORN = 284.0, 20.452               # the inner envelope's arcs (1968)
YS, XE = 49.85, 82.3                         # where it crosses the axes (OSM)
A_ELL, B_ELL = 125.75, 95.5                  # the outer ellipse's half axes (1968)
N_LONG, N_END, N_CORN = 20, 8, 6             # pieces; a stairway every second node
STREET_Z = 3.3                               # level 0, the street, over the pitch
FRONT_Z = 1.2
LOW_ROWS = [(0.0, 1.0, FRONT_Z, 'walk')]
LOW_ROWS += [(1.0 + 0.8 * k, 1.8 + 0.8 * k, 1.5 + 0.40 * k, 'seat') for k in range(27)]
LOW_ROWS += [(22.6, 24.0, 12.3, 'walk')]     # level 2 behind the lower tier
UP_D0 = 15.6                                 # the upper tier's front, out over the lower tier's back rows
UP_ROWS = [(UP_D0 + 0.76 * k, UP_D0 + 0.76 * (k + 1), 13.6 + 0.50 * k, 'seat') for k in range(30)]
RIB_D, RIB_Z0, RIB_Z1 = UP_D0 - 0.25, 12.0, 13.0     # the LED ribbon on the upper tier's front
FAS_D, FAS_Z0, FAS_Z1 = 0.6, 23.6, 26.8      # the roof's horizontal band: its LED face
FAS_DEPTH = 2.6                              # the band's technical gallery behind the face
TUN_HW = 3.0                                 # half the players' tunnel's opening
SCR_W, SCR_H = 12.8, 7.2                     # the giant screens (game.screen.js 'parc': 16:9)
CLK_W, CLK_H = 5.6, 1.4                      # the clock board under each
SUN_AZ, SUN_EL = math.radians(140.0), math.radians(58.0)
TO_SUN = Vector((math.cos(SUN_AZ) * math.cos(SUN_EL), math.sin(SUN_AZ) * math.cos(SUN_EL), math.sin(SUN_EL)))


def portique_h(L):
    # a portique's height over the ground from its length (n° 1: 45.60 / 34.30, n° 8: 32.50 / 24.90)
    return 24.9 + (L - 32.5) * (34.3 - 24.9) / (45.6 - 32.5)


def level4_z(L):
    # level 4 over the pitch: 53.50 to 60.40 with the roof's undulation
    return 19.1 + (portique_h(L) - 24.9) / 9.4 * 6.9

# ---------------------------------------------------------------- helpers (as in the Philips Stadion script)
def principled(name, color, rough=0.8, emission=None, strength=1.0, metallic=0.0):
    m = D.materials.get(name) or D.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metallic
    if emission:
        b.inputs['Emission Color'].default_value = (*emission, 1)
        b.inputs['Emission Strength'].default_value = strength
    nt.links.new(b.outputs['BSDF'], out.inputs['Surface'])
    return m


def image_material(name, img, rough, metallic=0.0):
    m = D.materials.get(name) or D.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metallic
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = img
    nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    nt.links.new(b.outputs['BSDF'], out.inputs['Surface'])
    nt.nodes.active = t
    return m


def alpha_material(name, img, rough=0.8):
    # a picture with holes (nets): its alpha cuts through
    m = image_material(name, img, rough)
    nt = m.node_tree
    nt.links.new(next(n for n in nt.nodes if n.type == 'TEX_IMAGE').outputs['Alpha'], next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Alpha'])
    for attr, val in (('surface_render_method', 'BLENDED'), ('blend_method', 'BLEND')):
        try:
            setattr(m, attr, val)
        except Exception:
            pass
    return m


def save_img(img, name):
    img.filepath_raw = TEX_DIR + '/' + name + '.png'; img.file_format = 'PNG'; img.save()


def to_srgb(a):
    a = np.clip(a, 0, 1)
    return np.where(a <= 0.0031308, 12.92 * a, 1.055 * a ** (1 / 2.4) - 0.055)


def painted(name, arr):
    # a picture from a (h, w, 3) array of linear colours, row 0 at the bottom
    h, w, _ = arr.shape
    img = D.images.new(name, w, h)
    px = np.ones((h, w, 4), 'f')
    px[..., :3] = to_srgb(arr)
    img.pixels.foreach_set(px.ravel())
    save_img(img, name)
    img.pack()
    return img


def load_asset(name):
    img = D.images.load(os.path.join(ASSETS, name))
    img.pack()
    return img


def asset_pixels(name):
    # a picture from tools/parc as floats, row 0 at the top
    img = D.images.load(os.path.join(ASSETS, name))
    w, h = img.size
    a = np.empty(w * h * 4, 'f'); img.pixels.foreach_get(a)
    a = a.reshape(h, w, 4)[::-1].copy()
    D.images.remove(img)
    return a


def new_obj(name, bm, coll, mats):
    me = D.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    o = D.objects.new(name, me)
    D.collections[coll].objects.link(o)
    return o


def face(bm, pts, want=None, mat=0, uvs=None):
    verts = [bm.verts.new(p) for p in pts]
    f = bm.faces.new(verts)
    f.material_index = mat
    if uvs:
        uv = bm.loops.layers.uv.verify()
        by_vert = dict(zip(verts, uvs))
        for l in f.loops:
            l[uv].uv = by_vert[l.vert]
    if want is not None:
        f.normal_update()
        if f.normal.dot(want) < 0:
            f.normal_flip()
    return f


def box(bm, c, ax, hx_, ay, hy_, z0, z1, mat=0, top=True, bottom=True):
    # an upright box: centre c (plan), half sizes along ax and ay, from z0 to z1
    ax, ay = Vector((ax[0], ax[1], 0)).normalized(), Vector((ay[0], ay[1], 0)).normalized()
    if ax.x * ay.y - ax.y * ay.x < 0:
        ay = -ay
    c = Vector((c[0], c[1], 0))
    lo = [c + ax * sx * hx_ + ay * sy * hy_ + Vector((0, 0, z0)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    hi = [v + Vector((0, 0, z1 - z0)) for v in lo]
    mid = c + Vector((0, 0, (z0 + z1) / 2))
    if bottom:
        face(bm, lo, -UPV, mat)
    if top:
        face(bm, hi, UPV, mat)
    for i in range(4):
        j = (i + 1) % 4
        face(bm, [lo[i], lo[j], hi[j], hi[i]], (lo[i] + lo[j]) / 2 - Vector((mid.x, mid.y, z0)), mat)


def abox(bm, x0, x1, y0, y1, z0, z1, mat=0, top=True, bottom=False):
    box(bm, ((x0 + x1) / 2, (y0 + y1) / 2), (1, 0), abs(x1 - x0) / 2, (0, 1), abs(y1 - y0) / 2, z0, z1, mat, top, bottom)


def obox(bm, c, ax, ay, az, hx_, hy_, hz_, mat=0):
    # a box turned any way: centre c, three axes at right angles, half sizes
    for axis, half, o1, h1, o2, h2 in ((ax, hx_, ay, hy_, az, hz_), (ay, hy_, az, hz_, ax, hx_), (az, hz_, ax, hx_, ay, hy_)):
        for s in (-1, 1):
            cc = c + axis * (s * half)
            face(bm, [cc - o1 * h1 - o2 * h2, cc + o1 * h1 - o2 * h2, cc + o1 * h1 + o2 * h2, cc - o1 * h1 + o2 * h2], axis * s, mat)


def tube(bm, p0, p1, r, mat, seg=8, trim=0.0, step=2.5):
    # a round bar from p0 to p1, a ring of points every `step` (the baked
    # light follows it); `trim` pulls both ends in
    d = p1 - p0
    L = d.length
    if L < 1e-6:
        return
    u = d / L
    if trim and L > 2.5 * trim:
        p0, p1, L = p0 + u * trim, p1 - u * trim, L - 2 * trim
    q = u.to_track_quat('Z', 'Y').to_matrix()
    ax, ay = q @ Vector((1, 0, 0)), q @ Vector((0, 1, 0))
    n = max(1, math.ceil(L / step))
    rings = []
    for k in range(n + 1):
        c = p0 + u * (L * k / n)
        rings.append([bm.verts.new(c + (ax * math.cos(2 * math.pi * j / seg) + ay * math.sin(2 * math.pi * j / seg)) * r) for j in range(seg)])
    for k in range(n):
        for j in range(seg):
            f = bm.faces.new((rings[k][j], rings[k][(j + 1) % seg], rings[k + 1][(j + 1) % seg], rings[k + 1][j]))
            f.material_index = mat
    for ring_, flip in ((rings[0], True), (rings[-1], False)):
        f = bm.faces.new(ring_[::-1] if flip else ring_)
        f.material_index = mat


def prism(bm, a, b, w, z_top, z_bot, mat, step=2.0):
    # a beam of width w under a line from a to b (plan); z_top(t), z_bot(t)
    # for t from 0 at a to 1 at b; in pieces so the baked light follows it
    a, b = Vector((a.x, a.y, 0)), Vector((b.x, b.y, 0))
    L = (b - a).length
    side = Vector((-(b - a).y, (b - a).x, 0)).normalized() * (w / 2)
    n = max(1, math.ceil(L / step))
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n
        p0, p1 = a.lerp(b, t0), a.lerp(b, t1)
        for s in (-1, 1):
            o = side * s
            face(bm, [p0 + o + Vector((0, 0, z_bot(t0))), p1 + o + Vector((0, 0, z_bot(t1))),
                      p1 + o + Vector((0, 0, z_top(t1))), p0 + o + Vector((0, 0, z_top(t0)))], o, mat)
        face(bm, [p0 - side + Vector((0, 0, z_bot(t0))), p1 - side + Vector((0, 0, z_bot(t1))),
                  p1 + side + Vector((0, 0, z_bot(t1))), p0 + side + Vector((0, 0, z_bot(t0)))], -UPV, mat)
        face(bm, [p0 - side + Vector((0, 0, z_top(t0))), p1 - side + Vector((0, 0, z_top(t1))),
                  p1 + side + Vector((0, 0, z_top(t1))), p0 + side + Vector((0, 0, z_top(t0)))], UPV, mat)
    for t, p, sg in ((0.0, a, -1), (1.0, b, 1)):
        face(bm, [p - side + Vector((0, 0, z_bot(t))), p + side + Vector((0, 0, z_bot(t))),
                  p + side + Vector((0, 0, z_top(t))), p - side + Vector((0, 0, z_top(t)))], (b - a) * sg, mat)


def inside_poly(x, y, poly):
    c = False
    n = len(poly)
    for k in range(n):
        (ax, ay), (bx, by) = poly[k], poly[(k + 1) % n]
        if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
            c = not c
    return c



# ---------------------------------------------------------------- the plan: the bowl as one path
# A path is a row of nodes along the foot of the stands, each with its outward
# direction (the radius of its arc); a point at offset d lies on the same line
# out at every d. Piece i runs from node i to node i + 1; node 0 is the tunnel
# side's (-y) end by the Auteuil corner, the path runs along it towards +x,
# round the corner, the Boulogne end, the Tribune Paris (+y) back, the Auteuil end.
V2 = lambda x, y: Vector((x, y, 0))


def make_path(segs):
    nodes, info = [], []
    for side, kind, prm, n in segs:
        for k in range(n):
            t = k / n
            c, r, a0, a1 = prm
            ang = a0 + (a1 - a0) * t
            N = Vector((math.cos(ang), math.sin(ang), 0))
            nodes.append((c + N * r, N))
            info.append((side, k, n))
    nodes.append((nodes[0][0].copy(), nodes[0][1].copy()))
    return nodes, info


def _circ_inter(c1, r1, c2, r2):
    d_ = (c2 - c1).length
    a = (r1 * r1 - r2 * r2 + d_ * d_) / (2 * d_)
    h = math.sqrt(max(0.0, r1 * r1 - a * a))
    m = c1 + (c2 - c1) * (a / d_)
    perp = Vector((-(c2 - c1).y, (c2 - c1).x, 0)) / d_
    return [m + perp * h, m - perp * h]


CS_E, CE_N = V2(0, R_SIDE - YS), V2(XE - R_SIDE, 0)           # the -y side's and the +x end's centres
C_NE = [p for p in _circ_inter(CS_E, R_SIDE - R_CORN, CE_N, R_SIDE - R_CORN) if p.x > 0 and p.y < 0][0]
A_SE = math.atan2((C_NE - CS_E).y, (C_NE - CS_E).x)              # where the side meets the corner (about -76.6 deg)
A_EN = math.atan2((C_NE - CE_N).y, (C_NE - CE_N).x)              # where the corner meets the end (about -4.8 deg)
NODES, INFO = make_path([
    ('E', 'arc', (CS_E, R_SIDE, -math.pi - A_SE, A_SE), N_LONG),
    ('cNE', 'arc', (C_NE, R_CORN, A_SE, A_EN), N_CORN),
    ('N', 'arc', (CE_N, R_SIDE, A_EN, -A_EN), N_END),
    ('cNW', 'arc', (V2(C_NE.x, -C_NE.y), R_CORN, -A_EN, -A_SE), N_CORN),
    ('W', 'arc', (V2(0, -CS_E.y), R_SIDE, -A_SE, math.pi + A_SE), N_LONG),
    ('cSW', 'arc', (V2(-C_NE.x, -C_NE.y), R_CORN, math.pi + A_SE, math.pi + A_EN), N_CORN),
    ('S', 'arc', (V2(-CE_N.x, 0), R_SIDE, math.pi + A_EN, math.pi - A_EN), N_END),
    ('cSE', 'arc', (V2(-C_NE.x, C_NE.y), R_CORN, math.pi - A_EN, math.pi - A_SE), N_CORN),
])
NP = len(INFO)
SIDE_RANGE = {}
for i, (side, k, n) in enumerate(INFO):
    if k == 0:
        SIDE_RANGE[side] = (i, i + n)
is_corner = lambda i: INFO[i % NP][0].startswith('c')
side_of = lambda i: INFO[i % NP][0]


def P(i, u, d):
    (Fa, Na), (Fb, Nb) = NODES[i % NP], NODES[i % NP + 1]
    return (Fa + Na * d).lerp(Fb + Nb * d, u)


def NRM(i, u):
    return NODES[i % NP][1].lerp(NODES[i % NP + 1][1], u).normalized()


def cumlen(d):
    c = [0.0]
    for i in range(NP):
        c.append(c[-1] + (P(i, 1, d) - P(i, 0, d)).length)
    return c


def is_aisle(i):
    side, k, n = INFO[i % NP]
    return k % 2 == 0


def ring(bm, d0, z0, d1, z1, mat, want=None, step=3.0, zstep=None, u_len=None, v=(0, 1), keep=None):
    # a strip from offset d0 at height z0 to d1 at z1 right round the bowl;
    # when d0 == d1 a wall, cut in bands of `zstep`
    cum = cumlen(d0)
    for i in range(NP):
        if keep and not keep(i):
            continue
        p0_, p1_ = P(i, 0, d0), P(i, 1, d0)
        Lf = cum[i + 1] - cum[i]
        out = (NODES[i][1] + NODES[i + 1][1]).normalized()
        w = {'up': UPV, 'down': -UPV, 'out': out, 'in': -out}.get(want) if isinstance(want, str) else want
        if w is None:
            w = UPV if abs(z1 - z0) < 1e-6 else -out
        n = max(1, math.ceil(max(Lf, (P(i, 1, d1) - P(i, 0, d1)).length) / step))
        bands = [(z0, z1, v[0], v[1])]
        if zstep and abs(d1 - d0) < 1e-6 and abs(z1 - z0) > zstep:
            m = math.ceil(abs(z1 - z0) / zstep)
            bands = [(z0 + (z1 - z0) * j / m, z0 + (z1 - z0) * (j + 1) / m,
                      v[0] + (v[1] - v[0]) * j / m, v[0] + (v[1] - v[0]) * (j + 1) / m) for j in range(m)]
        for s in range(n):
            t0, t1 = s / n, (s + 1) / n
            p0, p1 = P(i, t0, d0), P(i, t1, d0)
            q0, q1 = P(i, t0, d1), P(i, t1, d1)
            for za, zb, v0, v1 in bands:
                uvs = None
                if u_len:
                    c0_, c1_ = (cum[i] + Lf * t0) / u_len, (cum[i] + Lf * t1) / u_len
                    uvs = [(c0_, v0), (c1_, v0), (c1_, v1), (c0_, v1)]
                face(bm, [(p0.x, p0.y, za), (p1.x, p1.y, za), (q1.x, q1.y, zb), (q0.x, q0.y, zb)], w, mat, uvs)


def _to_ellipse(p, n):
    a = (n.x / A_ELL) ** 2 + (n.y / B_ELL) ** 2
    b = 2 * (p.x * n.x / A_ELL ** 2 + p.y * n.y / B_ELL ** 2)
    c = (p.x / A_ELL) ** 2 + (p.y / B_ELL) ** 2 - 1
    return (-b + math.sqrt(b * b - 4 * a * c)) / (2 * a)


L_NODE = [_to_ellipse(NODES[i][0], NODES[i][1]) for i in range(NP + 1)]


def LEN(i, u):
    # how far the outer ellipse lies out from the foot of the stands here: a portique's length
    return L_NODE[i % NP] * (1 - u) + L_NODE[i % NP + 1] * u


def vring(bm, f0, f1, mat, want=None, sub=3, uv=None):
    # like ring, but each edge follows the path's own length: f0(i, u) and f1(i, u)
    # give (d, z) for the strip's two edges
    for i in range(NP):
        out = (NODES[i][1] + NODES[i + 1][1]).normalized()
        w = {'up': UPV, 'down': -UPV, 'out': out, 'in': -out}.get(want) if isinstance(want, str) else want
        for s in range(sub):
            ua, ub = s / sub, (s + 1) / sub
            (da0, za0), (db0, zb0) = f0(i, ua), f0(i, ub)
            (da1, za1), (db1, zb1) = f1(i, ua), f1(i, ub)
            pa0, pb0, pa1, pb1 = P(i, ua, da0), P(i, ub, db0), P(i, ua, da1), P(i, ub, db1)
            q = [(pa0.x, pa0.y, za0), (pb0.x, pb0.y, zb0), (pb1.x, pb1.y, zb1), (pa1.x, pa1.y, za1)]
            face(bm, q, w if w is not None else -out, mat, uv(i, ua, ub, q) if uv else None)


# the 50 portiques: on each quarter 13, from the minor axis (n° 1 half a bay
# from it) to the major axis (n° 13 on it); bays of one width as far as n° 8,
# the smallest, where the corner is shallowest, then narrower ones to the end
CUM0 = cumlen(0.0)
TOTAL0 = CUM0[-1]


def at_s(s):
    s %= TOTAL0
    i = min(NP - 1, bisect.bisect_right(CUM0, s) - 1)
    return i, (s - CUM0[i]) / max(1e-6, CUM0[i + 1] - CUM0[i])


Q_LEN = TOTAL0 / 4
S_MINOR_E = CUM0[SIDE_RANGE['E'][0] + N_LONG // 2]              # the minor axis on the -y side
_scan = [(LEN(*at_s(S_MINOR_E + Q_LEN * t / 400)), Q_LEN * t / 400) for t in range(401)]
S8 = min(_scan)[1]                                               # n° 8: where the portique is shortest
SP1, SP2 = S8 / 7.5, (Q_LEN - S8) / 5.0
_qs = [(k - 0.5) * SP1 if k <= 8 else S8 + (k - 8) * SP2 for k in range(1, 14)]
PORTIQUES = []                                                   # (s along the path, number)
for base, sgn in ((S_MINOR_E, 1), (S_MINOR_E, -1), (S_MINOR_E + 2 * Q_LEN, 1), (S_MINOR_E + 2 * Q_LEN, -1)):
    for k, q in enumerate(_qs, 1):
        if k == 13 and sgn < 0:
            continue                                             # n° 13 on the major axis: once for two quarters
        PORTIQUES.append(((base + sgn * q) % TOTAL0, k))
print('PORTIQUES', len(PORTIQUES), 'n1 L %.2f, n8 L %.2f, n13 L %.2f' % (LEN(*at_s(S_MINOR_E + _qs[0])), LEN(*at_s(S_MINOR_E + _qs[7])), LEN(*at_s(S_MINOR_E + _qs[12]))))

# ---------------------------------------------------------------- materials and textures
rng = np.random.default_rng(1996)


def vnoise(h, w, cy, cx):
    g = rng.normal(0, 1, (h // cy + 3, w // cx + 3)).astype('f')
    yy, xx = np.arange(h, dtype='f') / cy, np.arange(w, dtype='f') / cx
    y0, x0 = yy.astype(int), xx.astype(int)
    fy, fx = (yy - y0)[:, None], (xx - x0)[None, :]
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    return (g[y0][:, x0] * (1 - fy) * (1 - fx) + g[y0 + 1][:, x0] * fy * (1 - fx)
            + g[y0][:, x0 + 1] * (1 - fy) * fx + g[y0 + 1][:, x0 + 1] * fy * fx)


def seat_tile(color):
    t = np.zeros((32, 32, 3), 'f')
    t[:] = np.array(color, 'f') * np.linspace(0.80, 1.0, 32)[:, None, None]
    t[:, :2] *= 0.45; t[:, -2:] *= 0.45
    t[-2:] *= 1.06
    return t


def glazing_tex():
    # the skyboxes' glass: dark, frames every 1.5 m (u: 6 m)
    w, h = 384, 128
    t = np.ones((h, w, 3), 'f') * np.array((0.03, 0.035, 0.045), 'f')
    t *= np.linspace(0.7, 1.4, h)[:, None, None]
    t[:, (np.arange(w) % 96) < 3] = (0.20, 0.20, 0.21)
    t[:5] = (0.20, 0.20, 0.21); t[-5:] = (0.20, 0.20, 0.21)
    return t


def ceiling_tex():
    # the roof from below over the stands: dark sheeting in panels, the thin
    # purlins across it (u: 8 m, v: 8 m); the trusses are built
    w, h = 256, 256
    t = np.ones((h, w, 3), 'f') * np.array((0.045, 0.043, 0.042), 'f')
    t *= (1 + 0.08 * vnoise(h, w, 32, 32))[..., None]
    yy, xx = np.mgrid[0:h, 0:w]
    t[(yy % 32) < 2] = (0.11, 0.11, 0.115)
    t[(xx % 128) < 2] = (0.09, 0.09, 0.095)
    return t


def slats_tex():
    # the outside of the bowl under the rim: grey slats, light and dark (u: 4 m, v: 4 m)
    w, h = 64, 128
    t = np.ones((h, w, 3), 'f') * np.array((0.42, 0.42, 0.41), 'f')
    y = np.arange(h)
    t[(y % 16) < 6] *= 0.55
    t[(y % 16) == 6] *= 1.15
    return t


def rim_tex():
    # the rim: dark grey sheet with a red stripe across it every 14 m (u: 14 m)
    w, h = 448, 32
    t = np.ones((h, w, 3), 'f') * np.array((0.21, 0.215, 0.22), 'f')
    t[:, 216:232] = (0.56, 0.03, 0.04)
    t[:3] *= 1.4
    return t


def roof_top_tex():
    # the roof from above: grey ribbed sheeting (u: 8 m, v: 8 m)
    w, h = 256, 256
    t = np.ones((h, w, 3), 'f') * np.array((0.30, 0.305, 0.31), 'f')
    t[:, (np.arange(w) % 16) < 2] *= 0.8
    return t


def solar_tex():
    # the solar panels on the roof's outer ring: dark blue fields in a light
    # frame (u: one field across, v: 8 m)
    w, h = 64, 128
    t = np.ones((h, w, 3), 'f') * np.array((0.035, 0.05, 0.10), 'f')
    t[:, :4] = (0.40, 0.41, 0.41); t[:, -4:] = (0.40, 0.41, 0.41)
    t[(np.arange(h) % 32) < 2] = (0.14, 0.15, 0.17)
    return t


def concourse_tex():
    # the upper concourse round the outside (the renovation of 2018-2020):
    # white panels bulging out, two bands of windows, a red stripe down every
    # panel and small yellow squares (u: 12 m, v: 8 m, its height)
    w, h = 384, 256
    t = np.ones((h, w, 3), 'f') * np.array((0.80, 0.80, 0.78), 'f')
    for y0, y1 in ((150, 176), (50, 80)):
        for x in range(10, w, 28):
            t[y0:y1, x:x + 20] = (0.07, 0.08, 0.09)
    t[:, 176:194] = (0.62, 0.03, 0.04)
    t[60:84, 250:268] = (0.78, 0.62, 0.05)
    t[:, (np.arange(w) % 192) < 2] *= 0.7
    t[:6] *= 0.75; t[-6:] *= 0.75
    return t


def windows_tex():
    # the offices of the ArenA Boulevard and Amstel III: pale panels, dark
    # glass in bands (u: 12 m, v: 12 m, four floors)
    w, h = 256, 256
    t = np.ones((h, w, 3), 'f') * np.array((0.55, 0.55, 0.53), 'f')
    for fy in range(4):
        t[fy * 64 + 18:fy * 64 + 52] = (0.09, 0.11, 0.13)
        for x in range(0, w, 32):
            t[fy * 64 + 18:fy * 64 + 52, x:x + 2] = (0.45, 0.45, 0.44)
    return t


def foliage_tex():
    w, h = 128, 128
    t = np.ones((h, w, 3), 'f') * np.array((0.05, 0.085, 0.03), 'f')
    t *= (1 + 0.35 * vnoise(h, w, 6, 6) + 0.2 * rng.normal(0, 1, (h, w)).astype('f'))[..., None]
    return np.clip(t, 0, 1)


def mask_rgba(name, h, w, color, alpha_fn):
    a = np.zeros((h, w, 4), 'f'); a[..., :3] = color
    a[..., 3] = alpha_fn(*np.mgrid[0:h, 0:w])
    img = D.images.new(name, w, h, alpha=True); img.pixels.foreach_set(a.ravel())
    img.filepath_raw = TEX_DIR + '/' + name + '.png'; img.file_format = 'PNG'; img.save(); img.pack()
    return img


# the seats: red, white for the words and the pictures in them
# the seats, as on the photos of 2025: a bright red, white for AJAX and the
# crosses, black round the crosses, the benches' racing seats
# the seats as on the photos: royal blue, the club's red, white (3.png)
SEATS = [(0.025, 0.085, 0.42), (0.021, 0.072, 0.36), (0.62, 0.035, 0.035), (0.55, 0.03, 0.03), (0.82, 0.82, 0.80), (0.62, 0.03, 0.035)]
BLUE, BLUE2, RED, RED2, WHITE_S, DUG = range(6)
seat_cols = [image_material('M_Seat%d' % i, painted('ar_seat%d' % i, seat_tile(c)), 0.6) for i, c in enumerate(SEATS)]
concrete = principled('M_Concrete', (0.36, 0.355, 0.345), 0.9)
concrete_dark = principled('M_ConcreteDark', (0.24, 0.235, 0.23), 0.9)
concrete_light = principled('M_ConcreteLight', (0.56, 0.555, 0.54), 0.85)
black_wall = principled('M_BlackWall', (0.025, 0.025, 0.028), 0.8)
hood_grey = principled('M_Hood', (0.20, 0.205, 0.21), 0.7)              # the vomitories' hoods
clear_glass = alpha_material('M_ClearGlass', mask_rgba('ar_glass', 4, 4, (0.70, 0.76, 0.78), lambda y, x: 0.0 * y + 0.22), 0.1)
stair_grey = principled('M_Stairs', (0.30, 0.30, 0.30), 0.8)
portal = principled('M_Portal', (0.012, 0.012, 0.014), 0.95)
red_sign = principled('M_RedSign', (0.56, 0.03, 0.04), 0.6)
white_paint = principled('M_WhitePaint', (0.78, 0.78, 0.76), 0.7)
truss_white = principled('M_TrussWhite', (0.80, 0.80, 0.78), 0.5)
steel_dark = principled('M_SteelDark', (0.05, 0.052, 0.056), 0.6)
steel_grey = principled('M_SteelGrey', (0.30, 0.31, 0.32), 0.5)
galv = principled('M_Galvanised', (0.44, 0.45, 0.46), 0.5)
lamp = principled('M_FloodLight', (0.78, 0.79, 0.77), 0.3)
lamp_glass = principled('M_LampGlass', (0.90, 0.90, 0.86), 0.2)
glass_dark = principled('M_GlassDark', (0.05, 0.06, 0.07), 0.15)
deck_mat = principled('M_Deck', (0.40, 0.395, 0.38), 0.9)
glazing = image_material('M_Glazing', painted('ar_glazing', glazing_tex()), 0.2)
ceiling = image_material('M_Ceiling', painted('ar_ceiling', ceiling_tex()), 0.8)
slats = image_material('M_Slats', painted('ar_slats', slats_tex()), 0.7)
rim_mat = image_material('M_Rim', painted('ar_rim', rim_tex()), 0.6)
roof_top = image_material('M_RoofTop', painted('ar_rooftop', roof_top_tex()), 0.6)
solar = image_material('M_Solar', painted('ar_solar', solar_tex()), 0.4)
concourse = image_material('M_Concourse', painted('ar_concourse', concourse_tex()), 0.6)
boards_mat = image_material('M_Boards', load_asset('boards.png'), 0.6)
ground_mat = image_material('M_Ground', load_asset('ground.png'), 0.95)
def panel_img():
    # the clear roof: polycarbonate sheets in aluminium frames, a frame every
    # 1.5 m and a heavier one every 6 m (one picture: 6 x 6 m); the sky shows through
    n = 128
    a = np.zeros((n, n, 4), 'f')
    a[..., :3] = (0.86, 0.90, 0.93); a[..., 3] = 0.16
    yy, xx = np.mgrid[0:n, 0:n]
    thin = ((xx % 32) < 2) | ((yy % 64) < 2)
    a[thin, :3] = (0.62, 0.64, 0.66); a[thin, 3] = 0.85
    thick = (xx < 4) | (yy < 4)
    a[thick, :3] = (0.70, 0.71, 0.72); a[thick, 3] = 1.0
    img = D.images.new('ar_panel', n, n, alpha=True); img.pixels.foreach_set(a.ravel())
    img.filepath_raw = TEX_DIR + '/ar_panel.png'; img.file_format = 'PNG'; img.save(); img.pack()
    return img


panel_mat = alpha_material('M_RoofPanel', panel_img(), 0.3)
panel_mat.use_backface_culling = True                     # seen from below only


def lid_img():
    # the clear roof from above: grey-white sheets, their frames (6 x 6 m)
    n = 128
    a = np.ones((n, n, 3), 'f') * np.array((0.52, 0.54, 0.56), 'f')
    yy, xx = np.mgrid[0:n, 0:n]
    a[((xx % 32) < 2) | ((yy % 64) < 2)] = (0.80, 0.81, 0.82)
    a[(xx < 4) | (yy < 4)] = (0.86, 0.86, 0.86)
    return a


lid_mat = image_material('M_RoofLid', painted('ar_lid', lid_img()), 0.4)
lid_mat.use_backface_culling = True                       # seen from above only
truss_cream = principled('M_TrussCream', (0.80, 0.78, 0.70), 0.5)        # the opening's edge truss and the panels' trusses (photo 1)
mesh_mat = alpha_material('M_Mesh', mask_rgba('ar_mesh', 32, 32, (0.55, 0.56, 0.57), lambda y, x: (((x % 8) < 2) | ((y % 8) < 2)) * 0.95 + 0.04), 0.5)
foliage = image_material('M_Foliage', painted('ar_foliage', foliage_tex()), 0.95)
trunk = principled('M_Trunk', (0.10, 0.08, 0.06), 0.9)
brick = principled('M_Brick', (0.26, 0.12, 0.08), 0.9)
brick_light = principled('M_BrickLight', (0.42, 0.30, 0.22), 0.9)
plaster = principled('M_Plaster', (0.58, 0.56, 0.52), 0.9)
tiles = principled('M_Tiles', (0.20, 0.08, 0.05), 0.8)
tiles_dark = principled('M_TilesDark', (0.06, 0.06, 0.065), 0.7)
flat_roof = principled('M_FlatRoof', (0.18, 0.18, 0.185), 0.9)
office_wall = principled('M_OfficeWall', (0.50, 0.50, 0.49), 0.7)
tower_block = image_material('M_TowerBlock', painted('ar_windows', windows_tex()), 0.6)
dome_black = principled('M_DomeBlack', (0.03, 0.03, 0.035), 0.5)       # the Ziggo Dome





def paris_tex():
    # a Paris facade: pale limestone, tall windows in rows of floors, the
    # balconies' dark lines on the second and fifth floors (u: 12 m, v: 12 m)
    w, h = 96, 96
    t = np.ones((h, w, 3), 'f') * np.array((0.62, 0.57, 0.48), 'f')
    t *= (1 + 0.05 * vnoise(h, w, 12, 12))[..., None]
    yy, xx = np.mgrid[0:h, 0:w]
    win = ((xx % 12) >= 3) & ((xx % 12) < 8) & ((yy % 24) >= 6) & ((yy % 24) < 19)
    t[win] = (0.10, 0.11, 0.13)
    t[(yy % 24) == 5] *= 0.7
    return t


paris_wall = image_material('M_ParisWall', painted('pp_paris', paris_tex()), 0.85)
zinc = principled('M_Zinc', (0.26, 0.28, 0.30), 0.5)
lattice_white = alpha_material('M_Lattice', mask_rgba('pp_lattice', 64, 64, (0.80, 0.80, 0.78),
                                lambda y, x: ((((x + y) % 16) < 5) | (((x - y) % 16) < 5)) * 0.95 + 0.05), 0.6)
# ================================================================ the pitch lines, the goals (as in the Jan Breydel script)
bm = bmesh.new()
Z = 0.02


def rect(x0, y0, x1, y1):
    bm.faces.new([bm.verts.new((x, y, Z)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))])


def hline(y, x0, x1): rect(x0, y - LINE / 2, x1, y + LINE / 2)
def vline(x, y0, y1): rect(x - LINE / 2, y0, x + LINE / 2, y1)


def arc(cx, cy, r, a0, a1, seg=48):
    ri, ro = r - LINE / 2, r + LINE / 2
    prev = None
    for i in range(seg + 1):
        a = a0 + (a1 - a0) * i / seg
        c, s = math.cos(a), math.sin(a)
        cur = (bm.verts.new((cx + ri * c, cy + ri * s, Z)), bm.verts.new((cx + ro * c, cy + ro * s, Z)))
        if prev:
            bm.faces.new((prev[0], prev[1], cur[1], cur[0]))
        prev = cur


def disc(cx, cy, r, seg=24):
    bm.faces.new([bm.verts.new((cx + r * math.cos(2 * math.pi * i / seg), cy + r * math.sin(2 * math.pi * i / seg), Z)) for i in range(seg)])


hx, hy, e = PW / 2, PL / 2, LINE / 2
hline(hy, -hx - e, hx + e); hline(-hy, -hx - e, hx + e)
vline(hx, -hy, hy); vline(-hx, -hy, hy); vline(0, -hy, hy)
arc(0, 0, 9.15, 0, 2 * math.pi, 96); disc(0, 0, 0.2)
for s in (-1, 1):
    gx = s * hx
    for depth, half in ((16.5, 20.16), (5.5, 9.16)):
        x = gx - s * depth
        vline(x, -half - e, half + e)
        hline(half, min(gx, x), max(gx, x)); hline(-half, min(gx, x), max(gx, x))
    spot = gx - s * 11
    disc(spot, 0, 0.2)
    a = math.acos((16.5 - 11) / 9.15)
    mid = math.pi if s > 0 else 0
    arc(spot, 0, 9.15, mid - a, mid + a, 32)
    for t in (-1, 1):
        a0 = {(1, 1): math.pi, (1, -1): math.pi / 2, (-1, 1): 1.5 * math.pi, (-1, -1): 0}[(s, t)]
        arc(gx, t * hy, 1.0, a0, a0 + math.pi / 2, 10)
lines = new_obj('Pitch_Lines', bm, '01_Pitch', [principled('M_Lines', (0.95, 0.95, 0.95), 0.6)])

# the nets: white cord, as on the photos; one picture covers 16 x 16 meshes (1.9 m)
NET_N = 16
net_tile = np.zeros((32 * NET_N, 32 * NET_N, 4), 'f')
net_tile[..., :3] = 0.92
_line = ((np.arange(32 * NET_N) % 32) < 4)
net_tile[_line, :, 3] = 1.0; net_tile[:, _line, 3] = 1.0
net_img = D.images.new('ar_net', 32 * NET_N, 32 * NET_N, alpha=True)
net_img.pixels.foreach_set(net_tile.ravel())
net_img.filepath_raw = TEX_DIR + '/ar_net.png'; net_img.file_format = 'PNG'; net_img.save(); net_img.pack()
net_mat = alpha_material('M_Net', net_img, 0.8)
post_mat = principled('M_GoalPost', (0.92, 0.92, 0.92), 0.4)
GOAL_HW, GOAL_H, POST_R, MESH = 7.32 / 2, 2.44, 0.06, 0.12
# as on the photos (15, 17, 26): a box net, its roof flat 2 m back from the
# bar and its back upright, fine white mesh; at the back corners a black pole
# a little taller than the goal holding it up, a white tube along the foot
GD = 2.0
bm = bmesh.new()
V = lambda x, y, z: Vector((x, y, z))
for s in (-1, 1):
    gx = s * hx
    bx = gx + s * GD
    for y in (-GOAL_HW, GOAL_HW):
        tube(bm, V(gx, y, 0), V(gx, y, GOAL_H + POST_R), POST_R, 0, 12)
        tube(bm, V(gx, y, 0.03), V(bx, y, 0.03), 0.025, 0)
        tube(bm, V(bx + s * 0.05, y * 1.02, 0), V(bx + s * 0.05, y * 1.02, GOAL_H + 0.25), 0.045, 2, 8)      # the black poles
        tube(bm, V(bx + s * 0.05, y * 1.02, GOAL_H + 0.05), V(gx, y, GOAL_H), 0.012, 2, 4)                  # the line to the bar's end
    tube(bm, V(gx, -GOAL_HW - POST_R, GOAL_H), V(gx, GOAL_HW + POST_R, GOAL_H), POST_R, 0, 12)
    tube(bm, V(bx, -GOAL_HW, 0.03), V(bx, GOAL_HW, 0.03), 0.025, 0)
    m = 1.0 / MESH / NET_N
    w2 = 2 * GOAL_HW
    face(bm, [V(gx, -GOAL_HW, GOAL_H), V(bx, -GOAL_HW, GOAL_H), V(bx, GOAL_HW, GOAL_H), V(gx, GOAL_HW, GOAL_H)], None, 1,
         [(0, 0), (GD * m, 0), (GD * m, w2 * m), (0, w2 * m)])                                               # the roof
    face(bm, [V(bx, -GOAL_HW, GOAL_H), V(bx, -GOAL_HW, 0), V(bx, GOAL_HW, 0), V(bx, GOAL_HW, GOAL_H)], None, 1,
         [(0, 0), (GOAL_H * m, 0), (GOAL_H * m, w2 * m), (0, w2 * m)])                                       # the back
    for y in (-GOAL_HW, GOAL_HW):
        face(bm, [V(gx, y, 0), V(gx, y, GOAL_H), V(bx, y, GOAL_H), V(bx, y, 0)], None, 1,
             [(0, 0), (0, GOAL_H * m), (GD * m, GOAL_H * m), (GD * m, 0)])                                  # the sides
goals = new_obj('StadiumGoals', bm, '01_Pitch', [post_mat, net_mat, principled('M_NetPole', (0.02, 0.02, 0.022), 0.5)])

# the two floors the game sees: the pitch (grass, lines, up to the boards)
# and, under it, the ground inside the stands (the grass up to the boards,
# the walkway round them); each gets its own picture with the sun baked in
PITCH_X, PITCH_Y = 55.5, 37.8
bm = bmesh.new()
f = bm.faces.new([bm.verts.new((x, y, 0)) for x, y in ((-PITCH_X, -PITCH_Y), (PITCH_X, -PITCH_Y), (PITCH_X, PITCH_Y), (-PITCH_X, PITCH_Y))])
uv = bm.loops.layers.uv.new('UVMap')
for l, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
    l[uv].uv = c
grass = new_obj('Pitch_Grass', bm, '01_Pitch', [principled('M_Grass', (0.06, 0.20, 0.045), 0.85)])

# ================================================================ the Parc's own materials
raw_concrete = None


def concrete_tex():
    # Taillibert's raw concrete: warm light grey, the shuttering's joints every
    # 1.2 m, stains running down (u: 4 m, v: 4 m)
    w, h = 128, 128
    t = np.ones((h, w, 3), 'f') * np.array((0.50, 0.475, 0.43), 'f')
    t *= (1 + 0.07 * vnoise(h, w, 16, 16) + 0.04 * vnoise(h, w, 64, 4))[..., None]
    t[(np.arange(h) % 38) < 1] *= 0.86
    return t


def slat_tex():
    # the roof's underside between the consoles: light slats along the stand
    # with dark gaps (photo 16; u: 4 m along the stand, v: 2 m out)
    w, h = 32, 64
    t = np.ones((h, w, 3), 'f') * np.array((0.66, 0.66, 0.64), 'f')
    t[(np.arange(h) % 16) < 6] = (0.08, 0.085, 0.09)
    return t


def roof_tex():
    # the roof from above: grey panels in strips down the slope (u: 4 m, v: 4 m)
    w, h = 64, 64
    t = np.ones((h, w, 3), 'f') * np.array((0.36, 0.37, 0.38), 'f')
    t[:, (np.arange(w) % 16) < 2] = (0.46, 0.47, 0.48)
    t *= (1 + 0.04 * vnoise(h, w, 8, 8))[..., None]
    return t


def facade_tex():
    # between the portiques under level 4: the concourses' dark glass and the
    # back of the stands, a pale floor edge at every level (u: 8 m, v: from the street up, 24 m)
    w, h = 64, 192
    t = np.ones((h, w, 3), 'f') * np.array((0.07, 0.075, 0.085), 'f')
    z = (np.arange(h) + 0.5) / h * 24.0
    for z0, z1 in ((4.2, 4.9), (8.1, 8.8), (16.2, 16.9)):
        t[(z >= z0) & (z < z1)] = (0.55, 0.53, 0.49)
    t[:, (np.arange(w) % 32) < 1] *= 0.6
    return t


raw_concrete = image_material('M_RawConcrete', painted('pp_concrete', concrete_tex()), 0.9)
slat_mat = image_material('M_Slats', painted('pp_slats', slat_tex()), 0.8)
roof_mat = image_material('M_Roof', painted('pp_roof', roof_tex()), 0.6)
facade_mat = image_material('M_Facade', painted('pp_facade', facade_tex()), 0.7)
navy = principled('M_Navy', (0.018, 0.024, 0.075), 0.7)
royal = principled('M_Royal', (0.022, 0.075, 0.38), 0.7)
band_dark = principled('M_BandDark', (0.07, 0.072, 0.08), 0.8)
fascia_mats = {s: image_material('M_Fascia' + s, load_asset('fascia_%s.png' % s), 0.6) for s in 'ENWS'}
ribbon_mat = image_material('M_Ribbon', load_asset('ribbon.png'), 0.6)
vom_mat = image_material('M_VomSign', load_asset('vom_sign.png'), 0.6)
banner_mat = image_material('M_Banners', load_asset('banners.png'), 0.8)
pennant_mat = alpha_material('M_Pennants', load_asset('pennants.png'), 0.8)

# ================================================================ the floor round the pitch
FLOOR_Z = -0.05
FX0, FX1, FY0, FY1 = -83.3, 83.3, -63.0, 51.0          # out to the foot of the stands, the tunnel's recess at -y
bm = bmesh.new()
uv = bm.loops.layers.uv.new('UVMap')
f = bm.faces.new([bm.verts.new((x, y, FLOOR_Z)) for x, y in ((FX0, FY0), (FX1, FY0), (FX1, FY1), (FX0, FY1))])
for l, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
    l[uv].uv = c
floor = new_obj('Floor', bm, '01_Pitch', [principled('M_FloorBase', (0.02, 0.08, 0.38), 0.9)])


# ================================================================ the stands
def seat_t(i, u):
    side, k, n = INFO[i % NP]
    return (k + u) / n


# the Eiffel Tower drawn in the seats of all four stands, centred on each
# (photos 5, 7, 12-16): in the lower tier its legs, red with white stepped
# edges, the blue arch between them, the red first platform over the back
# rows; in the upper tier the spire, a red column with white edges from the
# front to the top; along the rest of the upper tier's front two red rows and
# a white one. Half widths along the stand: (legs at the front, at the back,
# the arch at the front, the spire's foot, its top, the middle section)
EIFFEL = {'long': (25.0, 9.0, 10.5, 6.5, 2.3, 17.0), 'end': (21.0, 7.5, 8.5, 5.5, 2.0, 13.0)}


def seat_colour(i, u, tier, row, p, h):
    side = side_of(i)
    base = BLUE if h % 5 else BLUE2
    if side.startswith('c'):
        if tier == 'up' and row <= 1:
            return RED
        if tier == 'up' and row == 2:
            return WHITE_S
        return base
    W0, W1, A0, S0, S1, MID = EIFFEL['long' if side in ('E', 'W') else 'end']
    ax = abs(p.x) if side in ('E', 'W') else abs(p.y)
    if tier == 'low':
        rf = row / 26.0
        wout = W0 - (W0 - W1) * rf
        win = A0 * (1 - rf / 0.62) if rf < 0.62 else -1.0
        if rf >= 0.80 and ax < wout:
            return RED                                       # the first platform
        if win < ax < wout:
            return WHITE_S if (ax > wout - 0.9 or (win > 0 and ax < win + 0.9)) else RED
        return base
    rf = row / 23.0
    w = S0 - (S0 - S1) * min(1.0, rf * 1.6)
    if ax < w:
        return WHITE_S if ax > w - 0.6 else RED              # the spire
    if ax < MID:
        return base
    if row <= 1:
        return RED
    if row == 2:
        return WHITE_S
    return base


# the vomitories: every fourth node, the two tiers in turn; a dark mouth under
# a navy box with the airline's sign on its front (photos 2, 4, 13)
MW = 1.4
MOUTH_FIRST = {'low': 10, 'up': 7}
MOUTH_H = 2.3


def mouth_at(j, tier):
    side, k, n = INFO[j % NP]
    return k % 2 == 0 and (k // 2) % 2 == (0 if tier == 'low' else 1)


def mouth_spec(rows, tier):
    seat = [r for r in rows if r[3] == 'seat']
    r0 = MOUTH_FIRST[tier]
    zf = seat[r0 - 1][2]
    cut = [k for k in range(r0, len(seat)) if seat[k][2] < zf + MOUTH_H + 0.35]
    return cut, zf, seat[r0][0], seat[cut[-1]][1]


def near_mouth(i, u, L, tier):
    best = 1e9
    if mouth_at(i, tier):
        best = u * L
    if mouth_at(i + 1, tier):
        best = min(best, (1 - u) * L)
    return best


def seat_geo(bm, pa, pb, back, m, q, q1, cush=0.42, top=0.86, fwd=0.40):
    def at(t, hgt, k):
        return pa[k].lerp(pb[k], t) + Vector((0, 0, hgt))
    face(bm, [at(fwd, cush, 0), at(fwd, cush, 1), at(0.74, cush, 1), at(0.74, cush, 0)], UPV, m, [(q, 0.0), (q1, 0.0), (q1, 0.45), (q, 0.45)])
    face(bm, [at(0.74, cush, 0), at(0.74, cush, 1), at(0.80, top, 1), at(0.80, top, 0)], -back, m, [(q, 0.45), (q1, 0.45), (q1, 1.0), (q, 1.0)])


def along(j, s, d):
    if s < 0:
        L = (P(j - 1, 1, d) - P(j - 1, 0, d)).length
        return P(j - 1, 1 + s / L, d)
    L = (P(j, 1, d) - P(j, 0, d)).length
    return P(j, s / L, d)


def up_last(L):
    # the upper tier's last row here: within the portiques' reach and under level 4
    k = 0
    while k + 1 < len(UP_ROWS) and UP_ROWS[k + 1][1] <= L - 8.0 and UP_ROWS[k + 1][2] <= level4_z(L) - 0.2:
        k += 1
    return k


def up_back(i, u):
    k = up_last(LEN(i, u))
    return UP_ROWS[k][1], UP_ROWS[k][2]


# the giant screens in the far corners (the Auteuil and Boulogne corners on the
# tunnel side), facing the middle of the pitch; the clock boards in the ends'
# lower tier by them (photo 1)
SCREENS, CLOCKS = [], []
for side, where in (('cNE', 'N'), ('cSE', 'S')):
    j = SIDE_RANGE[side][0] + N_CORN // 2
    SCREENS.append((P(j, 0, 0), NODES[j][1].copy()))
    jc = SIDE_RANGE[where][0] + 1 if where == 'N' else SIDE_RANGE[where][1] - 2
    CLOCKS.append((P(jc, 0.5, 0), NRM(jc, 0.5)))
SCR_D, SCR_Z = 15.0, 7.2                        # the face's offset (just before the upper tier's front) and its bottom
SCR_TOP = SCR_Z + SCR_H


def cut_at(side, tier, row, d0, d1, z, p):
    if side == 'E' and tier == 'low' and d1 <= 12.0 and abs(p.x) < TUN_HW:
        return True                                          # the players' tunnel's opening (photo 13: about 6 m wide)
    for c, n in SCREENS:
        tg = Vector((-n.y, n.x, 0))
        if abs((p - c).dot(tg)) < SCR_W / 2 + 0.7:
            if tier == 'low' and d0 >= 11.0:
                return True
            if tier == 'up' and z < SCR_TOP + 0.4:
                return True
    for c, n in CLOCKS:
        tg = Vector((-n.y, n.x, 0))
        if tier == 'low' and row <= 6 and abs((p - c).dot(tg)) < CLK_W / 2 + 0.4:
            return True
    return False


SEAT_COUNT = {}


def build_tier(name, rows, tier, z_before):
    steps, seats, stairs, mouths = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
    lift = Vector((0, 0, 0.012))
    cut, zf, d_a, d_b = mouth_spec(rows, tier)
    row_no = -1
    count = 0
    for k, (d0, d1, z, kind) in enumerate(rows):
        zp = rows[k - 1][2] if k else z_before
        if kind == 'seat':
            row_no += 1
        in_mouth = kind == 'seat' and row_no in cut
        for i in range(NP):
            A0, A1, B0, B1 = P(i, 0, d0), P(i, 1, d0), P(i, 0, d1), P(i, 1, d1)
            L = (A1 - A0).length
            back = ((B0 + B1) / 2 - (A0 + A1) / 2).normalized()
            n = max(1, math.ceil(max(L, (B1 - B0).length) / 0.725))
            side = side_of(i)

            def gone(uu, pm_):
                if tier == 'up' and k > up_last(LEN(i, uu)):
                    return True
                return cut_at(side, tier, row_no, d0, d1, z, pm_)
            for s in range(n):
                t0, t1 = s / n, (s + 1) / n
                um = (t0 + t1) / 2
                pm = A0.lerp(A1, um)
                if (in_mouth and near_mouth(i, um, L, tier) < MW) or gone(um, pm):
                    continue
                a0, a1, b0, b1 = A0.lerp(A1, t0), A0.lerp(A1, t1), B0.lerp(B1, t0), B0.lerp(B1, t1)
                face(steps, [(a0.x, a0.y, z), (a1.x, a1.y, z), (b1.x, b1.y, z), (b0.x, b0.y, z)], UPV, 0)
                if z > zp + 0.01:
                    face(steps, [(a0.x, a0.y, zp), (a1.x, a1.y, zp), (a1.x, a1.y, z), (a0.x, a0.y, z)], -back, 1)
            if kind != 'seat':
                continue
            cut0 = AISLE_W / 2 if is_aisle(i) else 0.0
            cut1 = AISLE_W / 2 if is_aisle(i + 1) else 0.0
            rise = z - zp
            for u0, u1, node in ([(0.0, cut0 / L, i)] if cut0 else []) + ([(1 - cut1 / L, 1.0, i + 1)] if cut1 else []):
                if in_mouth and mouth_at(node, tier):
                    continue
                f0, f1, g0, g1 = A0.lerp(A1, u0), A0.lerp(A1, u1), B0.lerp(B1, u0), B0.lerp(B1, u1)
                if gone((u0 + u1) / 2, (f0 + f1) / 2):
                    continue
                m0, m1 = f0.lerp(g0, 0.5), f1.lerp(g1, 0.5)
                F0, F1, G0, G1, M0, M1 = (Vector((v_.x, v_.y, z)) + lift for v_ in (f0, f1, g0, g1, m0, m1))
                face(stairs, [F0, F1, M1, M0], UPV, 0)
                hs = Vector((0, 0, min(0.25, rise / 2) if rise > 0.05 else 0.0))
                face(stairs, [M0 + hs, M1 + hs, G1 + hs, G0 + hs], UPV, 0)
                if hs.z > 0:
                    face(stairs, [M0, M1, M1 + hs, M0 + hs], -back, 0)
            c0, c1 = cut0 / L, 1 - cut1 / L
            usable = (c1 - c0) * L
            if usable < SEAT_W:
                continue
            nseat = int(usable / SEAT_W)
            pad = (usable - nseat * SEAT_W) / 2 / L
            for q in range(nseat):
                u = c0 + pad + (q + 0.5) * SEAT_W / L
                pm = A0.lerp(A1, u)
                if (in_mouth and near_mouth(i, u, L, tier) < MW) or gone(u, pm):
                    continue
                us = [c0 + pad + qq * SEAT_W / L for qq in (q, q + 1)]
                pa = [A0.lerp(A1, uu) + Vector((0, 0, z)) for uu in us]
                pb = [B0.lerp(B1, uu) + Vector((0, 0, z)) for uu in us]
                h = (row_no * 73856093) ^ (i * 19349663) ^ ((q // 4) * 83492791)
                seat_geo(seats, pa, pb, back, seat_colour(i, u, tier, row_no, pm, h), q, q + 1)
                count += 1
    # the mouths with their boxes
    zt, zh = zf + MOUTH_H, zf + MOUTH_H + 0.45
    for j in range(NP):
        if not mouth_at(j, tier):
            continue
        out = NODES[j][1]
        if cut_at(side_of(j), tier, MOUTH_FIRST[tier], d_a, d_b, zf, P(j, 0, d_a)):
            continue
        A_l, A_r, B_l, B_r = along(j, -MW, d_a), along(j, MW, d_a), along(j, -MW, d_b), along(j, MW, d_b)
        Q = lambda p_, z_: (p_.x, p_.y, z_)
        face(mouths, [Q(A_l, zf), Q(A_r, zf), Q(B_r, zf), Q(B_l, zf)], UPV, 0)
        face(mouths, [Q(B_l, zf), Q(B_r, zf), Q(B_r, zh), Q(B_l, zh)], -out, 0)
        face(mouths, [Q(A_l, zt), Q(A_r, zt), Q(B_r, zt), Q(B_l, zt)], -UPV, 0)
        for pa_, pb_, sgn in ((A_l, B_l, -1), (A_r, B_r, 1)):
            tg = (A_r - A_l).normalized() * sgn
            face(mouths, [Q(pa_, zf), Q(pb_, zf), Q(pb_, zh), Q(pa_, zh)], -tg, 0)
            o_ = tg * 0.25
            face(mouths, [Q(pa_ + o_, zf), Q(pb_ + o_, zf), Q(pb_ + o_, zh), Q(pa_ + o_, zh)], tg, 1)
            face(mouths, [Q(pa_, zh), Q(pb_, zh), Q(pb_ + o_, zh), Q(pa_ + o_, zh)], UPV, 1)
        face(mouths, [Q(A_l, zh), Q(A_r, zh), Q(B_r, zh), Q(B_l, zh)], UPV, 1)
        fa, fb = A_l - out * 0.03, A_r - out * 0.03
        face(mouths, [Q(fa, zt), Q(fb, zt), Q(fb, zh), Q(fa, zh)], -out, 1)
        # the sign standing on the box's front, read from the pitch
        # read from the pitch: its left towards A_r (the path's forward side)
        ca, cb = A_l.lerp(A_r, 0.5) - out * 0.06 + (A_r - A_l).normalized() * 1.3, A_l.lerp(A_r, 0.5) - out * 0.06 - (A_r - A_l).normalized() * 1.3
        face(mouths, [Q(ca, zh), Q(cb, zh), Q(cb, zh + 0.8), Q(ca, zh + 0.8)], -out, 2, [(0, 0), (1, 0), (1, 1), (0, 1)])
    new_obj('Bowl_' + name, steps, '02_Bowl', [concrete, concrete_dark])
    new_obj('Seats_' + name, seats, '03_Seats', seat_cols)
    new_obj('Stairs_' + name, stairs, '02_Bowl', [stair_grey])
    new_obj('Mouths_' + name, mouths, '02_Bowl', [portal, navy, vom_mat])
    SEAT_COUNT[name] = count


t0 = time.time()
build_tier('Lower', LOW_ROWS, 'low', FRONT_Z)
build_tier('Upper', UP_ROWS, 'up', RIB_Z1)
print('STANDS %.0fs, seats %s, %d' % (time.time() - t0, SEAT_COUNT, sum(SEAT_COUNT.values())))

# the fronts: the navy wall round the surround with its rail (open at the
# tunnel); the lower tier's back, the boxes' glass under the upper tier; the
# ribbon on the upper tier's front, its rail; the upper tier's underside; the
# floor of level 4 behind its last row
bm = bmesh.new()
for i in range(NP):
    for s in range(3):
        ua, ub = s / 3, (s + 1) / 3
        a_, b_ = P(i, ua, 0.0), P(i, ub, 0.0)
        if side_of(i) == 'E' and abs((a_.x + b_.x) / 2) < TUN_HW:
            continue
        out = NRM(i, (ua + ub) / 2)
        face(bm, [(a_.x, a_.y, 0.0), (b_.x, b_.y, 0.0), (b_.x, b_.y, FRONT_Z), (a_.x, a_.y, FRONT_Z)], -out, 0)
ring(bm, 24.0, 12.3, 24.0, 15.4, 1, want='in', u_len=6.0)
ring(bm, RIB_D, RIB_Z0, RIB_D, RIB_Z1, 2, want='in', u_len=-60.0)     # read from the pitch: against the path
ring(bm, RIB_D, RIB_Z0 - 0.05, UP_D0 + 0.4, 11.7, 3, want='down')
vring(bm, lambda i, u: (UP_D0 + 0.4, 11.7), lambda i, u: (up_back(i, u)[0], up_back(i, u)[1] - 1.1), 3, want='down', sub=2)
vring(bm, lambda i, u: up_back(i, u), lambda i, u: (LEN(i, u) - 6.0, up_back(i, u)[1]), 3, want='up', sub=2)
vring(bm, lambda i, u: (up_back(i, u)[0], up_back(i, u)[1] - 1.1), lambda i, u: up_back(i, u), 3, want='in', sub=2)
new_obj('Fronts', bm, '02_Bowl', [navy, glazing, ribbon_mat, concrete_dark])
bm = bmesh.new()
for i in range(NP):
    a_, b_ = P(i, 0, 0.12), P(i, 1, 0.12)
    if side_of(i) == 'E' and abs((a_.x + b_.x) / 2) < TUN_HW:
        continue
    tube(bm, Vector((a_.x, a_.y, FRONT_Z + 1.0)), Vector((b_.x, b_.y, FRONT_Z + 1.0)), 0.035, 0, 5, step=4.0)
    tube(bm, Vector((a_.x, a_.y, FRONT_Z)), Vector((a_.x, a_.y, FRONT_Z + 1.0)), 0.025, 0, 4)
    c_, e_ = P(i, 0, RIB_D + 0.1), P(i, 1, RIB_D + 0.1)
    tube(bm, Vector((c_.x, c_.y, RIB_Z1 + 1.0)), Vector((e_.x, e_.y, RIB_Z1 + 1.0)), 0.04, 1, 5, step=4.0)
    tube(bm, Vector((c_.x, c_.y, RIB_Z1)), Vector((c_.x, c_.y, RIB_Z1 + 1.0)), 0.03, 1, 4)
new_obj('Rails', bm, '02_Bowl', [principled('M_RailWhite', (0.80, 0.80, 0.80), 0.5), royal])

# the players' tunnel: the recess through the lower tier on the halfway line
# (OSM), its dark mouth, and the white telescopic tunnel out onto the surround
bm = bmesh.new()
TY0, TY1 = -(YS + 12.0), -YS
z12 = [r for r in LOW_ROWS if r[3] == 'seat' and r[1] <= 12.0][-1][2]
face(bm, [(-TUN_HW, TY0, 0.0), (TUN_HW, TY0, 0.0), (TUN_HW, TY0, z12 + 0.6), (-TUN_HW, TY0, z12 + 0.6)], Vector((0, 1, 0)), 1)
face(bm, [(-2.2, TY0 + 0.02, 0.0), (2.2, TY0 + 0.02, 0.0), (2.2, TY0 + 0.02, 3.0), (-2.2, TY0 + 0.02, 3.0)], Vector((0, 1, 0)), 0)
for sx in (-1, 1):
    face(bm, [(sx * TUN_HW, TY0, 0.0), (sx * TUN_HW, TY1, 0.0), (sx * TUN_HW, TY1, FRONT_Z), (sx * TUN_HW, TY0, z12 + 0.6)], Vector((-sx, 0, 0)), 1)
for k in range(10):
    a0, a1 = math.pi * k / 10, math.pi * (k + 1) / 10
    p0, p1 = Vector((2.0 * math.cos(a0), 0, 2.6 * math.sin(a0) + 0.4)), Vector((2.0 * math.cos(a1), 0, 2.6 * math.sin(a1) + 0.4))
    face(bm, [(p0.x, TY0, p0.z), (p1.x, TY0, p1.z), (p1.x, TY1 + 8.0, p1.z), (p0.x, TY1 + 8.0, p0.z)], Vector((p0.x + p1.x, 0, p0.z + p1.z - 0.8)), 2)
for sx in (-1, 1):
    face(bm, [(sx * 2.0, TY0, 0.0), (sx * 2.0, TY1 + 8.0, 0.0), (sx * 2.0, TY1 + 8.0, 0.4), (sx * 2.0, TY0, 0.4)], Vector((sx, 0, 0)), 2)
new_obj('Tunnel', bm, '02_Bowl', [portal, concrete_dark, principled('M_TunnelWhite', (0.80, 0.81, 0.82), 0.5)])

# the benches either side of the tunnel on the surround: low shelters, clear
# roofs and sides, two rows of red seats (photo 15)
bm, gl = bmesh.new(), bmesh.new()
DG_Y1, DG_Y0 = -(PL / 2 + 6.0), -(PL / 2 + 9.6)


def dug_seat(c):
    obox(bm, c + UPV * 0.22, Vector((0, 1, 0)), Vector((1, 0, 0)), UPV, 0.24, 0.24, 0.22, 0)
    obox(bm, c + UPV * 0.48, Vector((0, 1, 0)), Vector((1, 0, 0)), UPV, 0.26, 0.25, 0.05, 0)
    obox(bm, c + Vector((0, -0.24, 0.85)), Vector((0, 1, 0)), Vector((1, 0, 0)), UPV, 0.05, 0.25, 0.38, 0)


for sx in (-1, 1):
    x0_, x1_ = sorted((sx * 9.0, sx * 21.0))
    abox(bm, x0_, x1_, DG_Y0, DG_Y1, 0.0, 0.18, 1, top=True)
    abox(bm, x0_, x1_, DG_Y0, DG_Y0 + 0.15, 0.18, 2.2, 2, top=True)
    for yy, zz in ((DG_Y1 - 0.9, 0.18), (DG_Y1 - 1.8, 0.5)):
        if zz > 0.2:
            abox(bm, x0_, x1_, DG_Y0 + 0.15, DG_Y1 - 1.35, 0.18, 0.5, 1, top=True)
        for q in range(int((x1_ - x0_ - 0.6) / 0.62)):
            dug_seat(Vector((x0_ + 0.6 + q * 0.62, yy, zz)))
    q = [(x0_, DG_Y0, 2.2), (x1_, DG_Y0, 2.2), (x1_, DG_Y1, 1.95), (x0_, DG_Y1, 1.95)]
    face(gl, q, UPV, 0, [(0, 0), (1, 0), (1, 1), (0, 1)])
    for xg in (x0_, x1_):
        face(gl, [(xg, DG_Y0, 0.18), (xg, DG_Y1, 0.18), (xg, DG_Y1, 1.95), (xg, DG_Y0, 2.2)], Vector((1, 0, 0)), 0, [(0, 0), (1, 0), (1, 1), (0, 1)])
new_obj('Benches', bm, '03_Seats', [seat_cols[RED], navy, royal])
new_obj('Bench_Glass', gl, '02_Bowl', [clear_glass])

# ================================================================ the roof
# the horizontal band right round the inner edge (its LED face, its gallery);
# the roof from its top out to the portiques' heads, falling towards the
# pitch and undulating with them; under it the slats between the consoles;
# its back, the precast panels, down to level 4
TOPZ = lambda i, u: portique_h(LEN(i, u)) + STREET_Z
ROOTD = lambda i, u: 6.1 * LEN(i, u) / 45.6
bm = bmesh.new()
for r in range(6):
    ra, rb = r / 6, (r + 1) / 6
    vring(bm, lambda i, u, ra=ra: (FAS_D + (LEN(i, u) - 0.5 - FAS_D) * ra, FAS_Z1 + (TOPZ(i, u) - 1.2 - FAS_Z1) * ra),
          lambda i, u, rb=rb: (FAS_D + (LEN(i, u) - 0.5 - FAS_D) * rb, FAS_Z1 + (TOPZ(i, u) - 1.2 - FAS_Z1) * rb), 0, want='up', sub=4,
          uv=lambda i, ua, ub, q: [((CUM0[i] + (CUM0[i + 1] - CUM0[i]) * uu) / 4.0, math.hypot(x, y) / 4.0) for uu, (x, y, z) in zip((ua, ub, ub, ua), q)])
new_obj('Roof_Top', bm, '04_Roof', [roof_mat])
bm = bmesh.new()
C_D0, C_Z0 = FAS_D + FAS_DEPTH, FAS_Z0 + 1.0
for r in range(5):
    ra, rb = r / 5, (r + 1) / 5
    vring(bm, lambda i, u, ra=ra: (C_D0 + (LEN(i, u) - 5.0 - C_D0) * ra, C_Z0 + (TOPZ(i, u) - 0.35 * ROOTD(i, u) - C_Z0) * ra),
          lambda i, u, rb=rb: (C_D0 + (LEN(i, u) - 5.0 - C_D0) * rb, C_Z0 + (TOPZ(i, u) - 0.35 * ROOTD(i, u) - C_Z0) * rb), 0, want='down', sub=4,
          uv=lambda i, ua, ub, q: [((CUM0[i] + (CUM0[i + 1] - CUM0[i]) * uu) / 4.0, math.hypot(x, y) / 2.0) for uu, (x, y, z) in zip((ua, ub, ub, ua), q)])
vring(bm, lambda i, u: (LEN(i, u) - 5.0, TOPZ(i, u) - 0.35 * ROOTD(i, u)), lambda i, u: (LEN(i, u) - 0.5, TOPZ(i, u) - 1.2), 0, want='down', sub=4,
      uv=lambda i, ua, ub, q: [((CUM0[i] + (CUM0[i + 1] - CUM0[i]) * uu) / 4.0, math.hypot(x, y) / 2.0) for uu, (x, y, z) in zip((ua, ub, ub, ua), q)])
new_obj('Roof_Under', bm, '04_Roof', [slat_mat])
# the band: its gallery's underside and back, dark; the LED face a picture a side
bm = bmesh.new()
ring(bm, FAS_D, FAS_Z0, FAS_D + FAS_DEPTH, FAS_Z0, 0, want='down')
ring(bm, FAS_D + FAS_DEPTH, FAS_Z0, FAS_D + FAS_DEPTH, C_Z0, 0, want='in')
new_obj('Band_Gallery', bm, '04_Roof', [band_dark])


def side_band(name, d, z0, z1, mats):
    # a picture a side, read from the pitch (against the path), over the side
    # and half of each corner
    bm = bmesh.new()
    cumb = cumlen(d)
    order = ['E', 'cNE', 'N', 'cNW', 'W', 'cSW', 'S', 'cSE']
    for si, side in enumerate(('E', 'N', 'W', 'S')):
        i0, i1 = SIDE_RANGE[side]
        ca = SIDE_RANGE[order[(2 * si - 1) % 8]]
        cb = SIDE_RANGE[order[(2 * si + 1) % 8]]
        j0, j1 = ca[0] + N_CORN // 2, cb[0] + N_CORN // 2
        if j0 > i0:
            j0 -= NP
        s_start, s_end = cumb[j0 % NP] - (cumb[-1] if j0 < 0 else 0), cumb[j1]
        for j in range(j0, j1):
            i = j % NP
            sa = cumb[i] - (cumb[-1] if j < 0 else 0)
            sb = sa + (cumb[i + 1] - cumb[i])
            ua, ub = 1 - (sa - s_start) / (s_end - s_start), 1 - (sb - s_start) / (s_end - s_start)
            for s in range(3):
                fa, fb = s / 3, (s + 1) / 3
                p0, p1 = P(i, fa, d), P(i, fb, d)
                out = NRM(i, (fa + fb) / 2)
                va, vb = ua + (ub - ua) * fa, ua + (ub - ua) * fb
                face(bm, [(p0.x, p0.y, z0), (p1.x, p1.y, z0), (p1.x, p1.y, z1), (p0.x, p0.y, z1)], -out, si, [(va, 0), (vb, 0), (vb, 1), (va, 1)])
    new_obj(name, bm, '04_Roof', [mats['E'], mats['N'], mats['W'], mats['S']])


side_band('Fascia', FAS_D, FAS_Z0, FAS_Z1, fascia_mats)

# the portiques: a profile in each one's radial plane, extruded 1.6 m along
# the stand; the solid foot, the curved upright leaning out to the ellipse,
# its head, the console over the roof down to a horn over the band
cons = bmesh.new()


def profile(L):
    TOP = portique_h(L) + STREET_Z
    RD = 6.1 * L / 45.6
    sc_ = L / 45.6
    pts = [(FAS_D + 1.2, FAS_Z1 + 0.7), (L - 1.6, TOP), (L - 0.5, TOP - 0.3), (L, TOP - 1.3)]      # the tip behind the band's face (photo 13)
    zt = TOP - 1.3
    for k in range(1, 9):
        z = zt - (zt - STREET_Z) * k / 8
        tz = (z - STREET_Z) / (zt - STREET_Z)
        pts.append((L - 7.0 * (1 - tz) ** 1.7, z))
    pts.append((L - 9.6, STREET_Z))
    zr = TOP - RD
    for k in range(1, 7):
        z = STREET_Z + (zr - 2.5 - STREET_Z) * k / 6
        tz = (z - STREET_Z) / (zr - STREET_Z)
        pts.append((L - 9.6 + (9.6 - 5.8 * sc_) * tz ** 1.6, z))
    # the conical joint between the upright and the console: a round inner corner
    tip = (FAS_D + 1.2, FAS_Z0 + 0.3)
    root = (L - 5.8 * sc_, zr)
    p0 = pts[-1]
    p2 = (root[0] + (tip[0] - root[0]) * 0.18, root[1] + (tip[1] - root[1]) * 0.18)
    for k in range(1, 8):
        t = k / 8
        pts.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * root[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * root[1] + t * t * p2[1]))
    pts.append(tip)
    return pts


for s_, k_ in PORTIQUES:
    i, u = at_s(s_)
    O, n = P(i, u, 0), NRM(i, u)
    tg = Vector((-n.y, n.x, 0))
    L = LEN(i, u)
    prof = profile(L)
    hw = 0.8
    W = lambda d, z, w: O + n * d + tg * w + Vector((0, 0, z))
    front = [cons.verts.new(W(d, z, -hw)) for d, z in prof]
    backv = [cons.verts.new(W(d, z, hw)) for d, z in prof]
    for vs, sgn in ((front, -1), (backv, 1)):
        f_ = cons.faces.new(vs if sgn > 0 else vs[::-1])
        f_.normal_update()
        if f_.normal.dot(tg) * sgn < 0:
            f_.normal_flip()
        res = bmesh.ops.triangulate(cons, faces=[f_], quad_method='BEAUTY', ngon_method='EAR_CLIP')
    m = len(prof)
    cen = O + n * (L * 0.6) + Vector((0, 0, 20))
    for a in range(m):
        b = (a + 1) % m
        f_ = cons.faces.new([front[a], front[b], backv[b], backv[a]])
        f_.normal_update()
        mid = (front[a].co + front[b].co) / 2
        dvec = Vector((prof[a][0] + prof[b][0], prof[a][1] + prof[b][1])) / 2
        # outward in the profile's plane: away from the profile's inside (sampled)
        e = Vector((prof[b][0] - prof[a][0], prof[b][1] - prof[a][1]))
        outp = Vector((-e.y, e.x))                              # the outline runs clockwise in (d, z): outward is to its left
        want = n * outp.x + Vector((0, 0, outp.y))
        if f_.normal.dot(want) < 0:
            f_.normal_flip()
uvl = cons.loops.layers.uv.verify()
for f_ in cons.faces:
    for l in f_.loops:
        l[uvl].uv = ((l.vert.co.x + l.vert.co.y) / 4.0, l.vert.co.z / 4.0)
PORTIQUE_OBJ = new_obj('Portiques', cons, '05_Outside', [raw_concrete])

# the back of the roof: the precast panels from the roof's outer edge down to
# level 4 between the portiques; the banners on them along the long sides
bm = bmesh.new()
vring(bm, lambda i, u: (LEN(i, u) - 0.5, TOPZ(i, u) - 1.2), lambda i, u: (LEN(i, u) - 5.5, level4_z(LEN(i, u))), 0, want='out', sub=4,
      uv=lambda i, ua, ub, q: [((CUM0[i] + (CUM0[i + 1] - CUM0[i]) * uu) / 4.0, z / 4.0) for uu, (x, y, z) in zip((ua, ub, ub, ua), q)])
# under level 4: the slab edges at levels 1, 2 and 4, the concourses' dark back
for zl in (STREET_Z + 4.4, STREET_Z + 8.3):
    vring(bm, lambda i, u: (LEN(i, u) - 9.0, zl), lambda i, u: (LEN(i, u) - 6.6, zl), 1, want='up', sub=3)
    vring(bm, lambda i, u: (LEN(i, u) - 6.6, zl - 0.5), lambda i, u: (LEN(i, u) - 6.6, zl), 1, want='out', sub=3)
vring(bm, lambda i, u: (LEN(i, u) - 5.5, level4_z(LEN(i, u)) - 0.6), lambda i, u: (LEN(i, u) - 5.5, level4_z(LEN(i, u))), 1, want='out', sub=3)
vring(bm, lambda i, u: (LEN(i, u) - 9.0, STREET_Z), lambda i, u: (LEN(i, u) - 9.0, level4_z(LEN(i, u)) - 0.6), 2, want='out', sub=3,
      uv=lambda i, ua, ub, q: [((CUM0[i] + (CUM0[i + 1] - CUM0[i]) * uu) / 8.0, (z - STREET_Z) / 24.0) for uu, (x, y, z) in zip((ua, ub, ub, ua), q)])
vring(bm, lambda i, u: (LEN(i, u) - 9.0, level4_z(LEN(i, u)) - 0.6), lambda i, u: (LEN(i, u) - 5.5, level4_z(LEN(i, u)) - 0.6), 1, want='down', sub=3)
# the forecourt round the foot of the portiques (the gap to the ground's cells)
vring(bm, lambda i, u: (LEN(i, u) - 9.6, STREET_Z + 0.03), lambda i, u: (LEN(i, u) + 7.0, STREET_Z + 0.03), 3, want='up', sub=3)
new_obj('Outer_Skin', bm, '05_Outside', [raw_concrete, concrete_light, facade_mat, principled('M_Forecourt', (0.42, 0.41, 0.39), 0.9)])
bm = bmesh.new()
long_bays = sorted(s for s, k in PORTIQUES)
for a, b in zip(long_bays, long_bays[1:] + [long_bays[0] + TOTAL0]):
    im_, um_ = at_s((a + b) / 2)
    if side_of(im_) not in ('E', 'W'):
        continue
    kind = int(round((a + b) / 2 / 10.0)) % 3
    pts_ = []
    for s_, f_ in ((a + 1.3, 0.12), (b - 1.3, 0.12), (b - 1.3, 0.92), (a + 1.3, 0.92)):
        i, u = at_s(s_)
        L = LEN(i, u)
        d0, z0, d1, z1 = L - 0.5, TOPZ(i, u) - 1.2, L - 5.5, level4_z(L)
        dd, zz = d1 + (d0 - d1) * f_, z1 + (z0 - z1) * f_
        p_ = P(i, u, dd + 0.12)
        pts_.append((p_.x, p_.y, zz))
    out = NRM(im_, um_)
    face(bm, pts_, out, 0, [(kind / 3 + 0.003, 0), ((kind + 1) / 3 - 0.003, 0), ((kind + 1) / 3 - 0.003, 1), (kind / 3 + 0.003, 1)])
new_obj('Outer_Banners', bm, '05_Outside', [banner_mat])

# under the band: a row of floodlights and the speakers (photos 5, 16); on the
# far side's roof flagpoles on the portiques' heads (photo 13); pennants under
# the band at the middle of each side (photos 4, 7, 12)
lamps, spk, flags = bmesh.new(), bmesh.new(), bmesh.new()
cumf = cumlen(FAS_D + 1.2)
for k in range(int(cumf[-1] / 3.2)):
    s_ = k * 3.2
    i = min(NP - 1, bisect.bisect_right(cumf, s_) - 1)
    u = (s_ - cumf[i]) / max(1e-6, cumf[i + 1] - cumf[i])
    p_ = P(i, u, FAS_D + 1.2)
    n = NRM(i, u)
    fwd = (-n * 0.7 - UPV).normalized()
    sd = Vector((-n.y, n.x, 0))
    upl = sd.cross(fwd).normalized()
    c3 = Vector((p_.x, p_.y, FAS_Z0 - 0.45))
    obox(lamps, c3, fwd, sd, upl, 0.2, 0.3, 0.3, 0)
    cc = c3 + fwd * 0.21
    face(lamps, [cc - sd * 0.25 - upl * 0.25, cc + sd * 0.25 - upl * 0.25, cc + sd * 0.25 + upl * 0.25, cc - sd * 0.25 + upl * 0.25], fwd, 1)
    if k % 5 == 0:
        q_ = P(i, u, 9.0)
        zc = C_Z0 + (TOPZ(i, u) - 0.35 * ROOTD(i, u) - C_Z0) * (9.0 - C_D0) / (LEN(i, u) - 5.0 - C_D0)
        sp = Vector((q_.x, q_.y, zc - 1.6))
        tube(spk, sp + UPV * 0.6, Vector((q_.x, q_.y, zc)), 0.04, 0, 4)
        obox(spk, sp, -n, sd, UPV, 0.4, 0.35, 0.6, 0)
new_obj('Floodlights', lamps, '04_Roof', [lamp, lamp_glass])
new_obj('Speakers', spk, '04_Roof', [steel_dark])
flag_cols = [principled('M_FlagBlue', (0.02, 0.06, 0.40), 0.8), white_paint, red_sign]
for s_, k_ in PORTIQUES:
    i, u = at_s(s_)
    if side_of(i) != 'E' or k_ % 2:
        continue
    L = LEN(i, u)
    p_ = P(i, u, L - 1.2)
    z0 = portique_h(L) + STREET_Z - 0.2
    tube(flags, Vector((p_.x, p_.y, z0)), Vector((p_.x, p_.y, z0 + 7.0)), 0.06, 1, 5)
    tg = Vector((-NRM(i, u).y, NRM(i, u).x, 0))
    for c_, (fa, fb) in enumerate(((0, 1 / 3), (1 / 3, 2 / 3), (2 / 3, 1))):          # the tricolour, blue at the pole
        a_, b_ = p_ + tg * (0.1 + 2.4 * fa), p_ + tg * (0.1 + 2.4 * fb)
        m_ = (0, 1, 2)[c_]
        face(flags, [(a_.x, a_.y, z0 + 5.4), (b_.x, b_.y, z0 + 5.4), (b_.x, b_.y, z0 + 6.9), (a_.x, a_.y, z0 + 6.9)], NRM(i, u), m_)
        face(flags, [(b_.x, b_.y, z0 + 5.4), (a_.x, a_.y, z0 + 5.4), (a_.x, a_.y, z0 + 6.9), (b_.x, b_.y, z0 + 6.9)], -NRM(i, u), m_)
new_obj('Flags', flags, '04_Roof', flag_cols)
pen = bmesh.new()
for side in ('N', 'S'):                                      # at the ends only (photos 4, 12)
    i0, i1 = SIDE_RANGE[side]
    mid = (i0 + i1) // 2
    for kk, off in enumerate((-3, 0, 3)):
        j = mid + off
        p_ = P(j, 0, FAS_D + 0.4)
        n = NODES[j][1]
        tg = Vector((-n.y, n.x, 0))
        a_, b_ = p_ - tg * 1.5, p_ + tg * 1.5
        col = 1 if kk == 1 else 0
        q = [(a_.x, a_.y, FAS_Z0 - 6.0), (b_.x, b_.y, FAS_Z0 - 6.0), (b_.x, b_.y, FAS_Z0), (a_.x, a_.y, FAS_Z0)]
        uvq = [(col * 0.5 + 0.002, 0), (col * 0.5 + 0.498, 0), (col * 0.5 + 0.498, 1), (col * 0.5 + 0.002, 1)]
        face(pen, [q[1], q[0], q[3], q[2]], -n, 0, [uvq[0], uvq[1], uvq[2], uvq[3]])
        face(pen, q, n, 0, [uvq[0], uvq[1], uvq[2], uvq[3]])
new_obj('Pennants', pen, '04_Roof', [pennant_mat])

# ================================================================ the screens
# the giant screens in the far corners: the face towards the middle of the
# pitch, its black casing behind on a dark frame down to the lower tier; the
# clock boards in the ends' lower tier on blue boxes (photo 1). One texture
# for all (game.screen.js 'parc': the screen in its top 1024 x 576, the clock
# board in rows 640-896 of a 1024 x 1024 canvas)
live = principled('M_LiveScreen', (1.0, 1.0, 1.0), 0.4, (0.10, 0.10, 0.16), 2.0)
SCREEN_FACES, HANG = [], []
V_SCR0, V_SCR1 = 1 - 576 / 1024, 1.0
V_CLK0, V_CLK1 = 1 - 896 / 1024, 1 - 640 / 1024
frame_bm = bmesh.new()
for k, (c, n) in enumerate(SCREENS):
    tg = Vector((-n.y, n.x, 0))
    cc = c + n * SCR_D
    box(frame_bm, (cc.x + n.x * 0.3, cc.y + n.y * 0.3), (tg.x, tg.y), SCR_W / 2 + 0.25, (n.x, n.y), 0.3, SCR_Z - 0.25, SCR_TOP + 0.25, 0)
    # the platform it stands on where the lower tier's back rows were taken out, closed at both ends
    pc = c + n * 13.3
    box(frame_bm, (pc.x, pc.y), (tg.x, tg.y), SCR_W / 2 + 0.7, (n.x, n.y), 2.3, 0.0, 6.6, 1)
    for sgn in (-1, 1):
        pp = c + n * 17.0 + tg * sgn * (SCR_W / 2 + 0.35)
        box(frame_bm, (pp.x, pp.y), (tg.x, tg.y), 0.35, (n.x, n.y), 6.0, 0.0, SCR_TOP + 0.6, 1)
    rl = c + n * 11.1
    tube(frame_bm, rl - tg * (SCR_W / 2 + 0.7) + Vector((0, 0, 7.6)), rl + tg * (SCR_W / 2 + 0.7) + Vector((0, 0, 7.6)), 0.04, 0, 5)
    fb = bmesh.new()
    f0 = cc - n * 0.03
    # read from the pitch looking into the corner (along n): its left at +tg
    face(fb, [f0 + tg * (SCR_W / 2) + Vector((0, 0, SCR_Z)), f0 - tg * (SCR_W / 2) + Vector((0, 0, SCR_Z)),
              f0 - tg * (SCR_W / 2) + Vector((0, 0, SCR_TOP)), f0 + tg * (SCR_W / 2) + Vector((0, 0, SCR_TOP))],
         -n, 0, [(0, V_SCR0), (1, V_SCR0), (1, V_SCR1), (0, V_SCR1)])
    SCREEN_FACES.append(new_obj('ScreenFace_%d' % k, fb, '02_Bowl', [live]))
for k, (c, n) in enumerate(CLOCKS):
    tg = Vector((-n.y, n.x, 0))
    cc = c + n * 1.2
    box(frame_bm, (cc.x + n.x * 2.7, cc.y + n.y * 2.7), (tg.x, tg.y), CLK_W / 2 + 0.4, (n.x, n.y), 2.7, 0.0, 4.4, 1)
    fb = bmesh.new()
    f0 = cc - n * 0.03
    z0, z1 = 2.6, 2.6 + CLK_H
    face(fb, [f0 + tg * (CLK_W / 2) + Vector((0, 0, z0)), f0 - tg * (CLK_W / 2) + Vector((0, 0, z0)),
              f0 - tg * (CLK_W / 2) + Vector((0, 0, z1)), f0 + tg * (CLK_W / 2) + Vector((0, 0, z1))],
         -n, 0, [(0, V_CLK0), (1, V_CLK0), (1, V_CLK1), (0, V_CLK1)])
    SCREEN_FACES.append(new_obj('ScreenFace_c%d' % k, fb, '02_Bowl', [live]))
    dp = cc - n * 0.04
    face(frame_bm, [dp - tg * 1.0, dp + tg * 1.0, dp + tg * 1.0 + Vector((0, 0, 2.2)), dp - tg * 1.0 + Vector((0, 0, 2.2))], -n, 2)   # the door under it
new_obj('Screen_Frames', frame_bm, '02_Bowl', [steel_dark, royal, portal])

# ================================================================ round the pitch: the boards
bm = bmesh.new()
BH = 0.9
BOARD_X, BOARD_Y = PW / 2 + 5.0, PL / 2 + 5.0
V = lambda x, y, z: Vector((x, y, z))


def board_run(a, b, nrm, u0):
    L = (b - a).length
    n = max(1, math.ceil(L / 4.0))
    o = nrm * 0.15
    for k in range(n):
        p0, p1 = a.lerp(b, k / n), a.lerp(b, (k + 1) / n)
        ua, ub = (u0 + L * k / n) / 48.0, (u0 + L * (k + 1) / n) / 48.0
        face(bm, [p0 + o, p1 + o, p1 + o + Vector((0, 0, BH)), p0 + o + Vector((0, 0, BH))], nrm, 0, [(ua, 0), (ub, 0), (ub, 1), (ua, 1)])
        face(bm, [p0 - o, p1 - o, p1 - o + Vector((0, 0, BH)), p0 - o + Vector((0, 0, BH))], -nrm, 1)
        face(bm, [p0 - o + Vector((0, 0, BH)), p1 - o + Vector((0, 0, BH)), p1 + o + Vector((0, 0, BH)), p0 + o + Vector((0, 0, BH))], UPV, 1)
    return u0 + L


u = 0.0
# each run left to right as read from the pitch
u = board_run(V(BOARD_X - 1.0, -BOARD_Y, 0), V(23.0, -BOARD_Y, 0), V(0, 1, 0), u)
u = board_run(V(-23.0, -BOARD_Y, 0), V(-BOARD_X + 1.0, -BOARD_Y, 0), V(0, 1, 0), u)
u = board_run(V(-BOARD_X, -BOARD_Y + 1.0, 0), V(-BOARD_X, BOARD_Y - 1.0, 0), V(1, 0, 0), u)
u = board_run(V(BOARD_X, BOARD_Y - 1.0, 0), V(BOARD_X, -BOARD_Y + 1.0, 0), V(-1, 0, 0), u)
u = board_run(V(-BOARD_X + 1.0, BOARD_Y, 0), V(BOARD_X - 1.0, BOARD_Y, 0), V(0, -1, 0), u)
new_obj('Boards', bm, '02_Bowl', [boards_mat, steel_dark])

# ================================================================ outside: the ground, the trees
G_HALF = 320.0                   # tools/parc/ground.png covers 640 x 640 m
AP_X0, AP_X1, AP_Y0, AP_Y1 = -180.0, 180.0, -170.0, 180.0     # on the backdrop's 10 m grid: no overlap, no dark seam
G_Z = STREET_Z


def ground_cells(bm, x0, x1, y0, y1, step, skip):
    nx, ny = round((x1 - x0) / step), round((y1 - y0) / step)
    for ix in range(nx):
        for iy in range(ny):
            xa, xb = x0 + ix * step, x0 + (ix + 1) * step
            ya, yb = y0 + iy * step, y0 + (iy + 1) * step
            if skip(xa, xb, ya, yb):
                continue
            q = [(xa, ya), (xb, ya), (xb, yb), (xa, yb)]
            face(bm, [(x, y, G_Z) for x, y in q], UPV, 0, [((x + G_HALF) / (2 * G_HALF), (y + G_HALF) / (2 * G_HALF)) for x, y in q])


def inside_deck(xa, xb, ya, yb):
    return all(inside_poly(x, y, OUTLINE) for x, y in ((xa, ya), (xb, ya), (xb, yb), (xa, yb)))


bm = bmesh.new()
ground_cells(bm, AP_X0, AP_X1, AP_Y0, AP_Y1, 5.0, inside_deck)
new_obj('Ground', bm, '05_Outside', [ground_mat])

trng = random.Random(1996)


def tree(bm, x, y, h, r):
    tube(bm, Vector((x, y, G_Z)), Vector((x, y, G_Z + h * 0.6)), 0.24, 0, 5, step=4.0)
    res = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
    bmesh.ops.scale(bm, vec=Vector((r, r * trng.uniform(0.85, 1.1), h * 0.32)), verts=res['verts'])
    bmesh.ops.translate(bm, vec=Vector((x, y, G_Z + h * 0.7)), verts=res['verts'])
    uvl = bm.loops.layers.uv.verify()
    for f_ in {f_ for v_ in res['verts'] for f_ in v_.link_faces}:
        f_.material_index = 1
        for l in f_.loops:
            l[uvl].uv = (l.vert.co.x / 6.0, (l.vert.co.y + l.vert.co.z) / 6.0)


ROAD_HALF = {'trunk': 11.0, 'primary': 8.0, 'secondary': 7.0, 'tertiary': 5.5, 'residential': 4.0, 'service': 3.0, 'unclassified': 4.0}


def near_road(x, y, margin):
    for r in OSM['roads']:
        if r['type'] not in ROAD_HALF or (r.get('layer') or '0').startswith('-'):
            continue
        pts = r['pts']
        w = ROAD_HALF[r['type']]
        for k in range(len(pts) - 1):
            (ax, ay), (bx, by) = pts[k], pts[k + 1]
            if min(ax, bx) - 25 > x or max(ax, bx) + 25 < x or min(ay, by) - 25 > y or max(ay, by) + 25 < y:
                continue
            dx, dy = bx - ax, by - ay
            t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / max(1e-6, dx * dx + dy * dy)))
            if math.hypot(x - ax - t * dx, y - ay - t * dy) < w + margin:
                return True
    return False


def near_rail(x, y, margin):
    for r in OSM['rail']:
        pts = r['pts']
        for k in range(len(pts) - 1):
            (ax, ay), (bx, by) = pts[k], pts[k + 1]
            if min(ax, bx) - 20 > x or max(ax, bx) + 20 < x or min(ay, by) - 20 > y or max(ay, by) + 20 < y:
                continue
            dx, dy = bx - ax, by - ay
            t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / max(1e-6, dx * dx + dy * dy)))
            if math.hypot(x - ax - t * dx, y - ay - t * dy) < margin:
                return True
    return False


def clear_spot(x, y, margin=2.0):
    if inside_poly(x, y, OUTLINE) or (x / (A_ELL + 4)) ** 2 + (y / (B_ELL + 4)) ** 2 < 1:
        return False                                         # the stadium and its portiques' leaning heads
    for b in OSM['buildings']:
        bx, by = b['pts'][0]
        if abs(bx - x) < 120 and abs(by - y) < 120 and inside_poly(x, y, b['pts']):
            return False
    for g in OSM['parking'] + OSM['water'] + OSM['squares'] + [p['pts'] for p in OSM['pitches']]:
        if inside_poly(x, y, g):
            return False
    return not near_road(x, y, margin) and not near_rail(x, y, 7.0)


def green(x, y):
    return any(inside_poly(x, y, g) for g in OSM['park'] + OSM['grass'])


def park_trees(bm, x0, x1, y0, y1, step, keep):
    for ix in range(int((x1 - x0) / step)):
        for iy in range(int((y1 - y0) / step)):
            x = x0 + (ix + trng.random()) * step
            y = y0 + (iy + trng.random()) * step
            if not keep(x, y):
                continue
            if trng.random() < (0.55 if green(x, y) else 0.05) and clear_spot(x, y):
                tree(bm, x, y, trng.uniform(9, 16), trng.uniform(2.8, 4.6))


bm = bmesh.new()
for x_, y_ in OSM['trees']:
    if AP_X0 < x_ < AP_X1 and AP_Y0 < y_ < AP_Y1 and not inside_poly(x_, y_, OUTLINE):
        tree(bm, x_, y_, trng.uniform(8, 13), trng.uniform(2.4, 3.8))
park_trees(bm, AP_X0, AP_X1, AP_Y0, AP_Y1, 9.0, lambda x, y: True)
near_trees = new_obj('Trees', bm, '05_Outside', [trunk, foliage])

# the railway west of the stadium: on its bridges raised, at ground level
# elsewhere, the platforms of station Stadion. What
# lies on the stadium's own ground belongs to it, the rest to the backdrop
# (Stadion kiezen shows the stadium without its backdrop)
VIA_Z = STREET_Z + 6.0
rail_near, rail_far = bmesh.new(), bmesh.new()
in_apron = lambda p_: AP_X0 < p_.x < AP_X1 and AP_Y0 < p_.y < AP_Y1
for r in OSM['rail']:
    up = bool(r.get('bridge')) or (r.get('layer') or '0') not in ('0', '-1')
    z_ = VIA_Z if up else G_Z + 0.25
    pts = r['pts']
    for a_, c_ in zip(pts, pts[1:]):
        A0_, C0_ = Vector((a_[0], a_[1], 0)), Vector((c_[0], c_[1], 0))
        L0 = (C0_ - A0_).length
        if L0 < 0.3:
            continue
        sd = Vector((-(C0_ - A0_).y, (C0_ - A0_).x, 0)).normalized()
        w_ = 3.2 if up else 1.6
        nseg = max(1, math.ceil(L0 / 10.0))
        for k in range(nseg):
            A, C = A0_.lerp(C0_, k / nseg), A0_.lerp(C0_, (k + 1) / nseg)
            mid = (A + C) / 2
            if max(abs(A.x), abs(A.y), abs(C.x), abs(C.y)) > G_HALF - 1:
                continue
            bm = rail_near if in_apron(A) and in_apron(C) else rail_far
            face(bm, [A - sd * w_ + Vector((0, 0, z_)), C - sd * w_ + Vector((0, 0, z_)), C + sd * w_ + Vector((0, 0, z_)), A + sd * w_ + Vector((0, 0, z_))], UPV, 0)
            if up:
                for s_ in (-1, 1):
                    face(bm, [A + sd * s_ * w_ + Vector((0, 0, z_ - 1.4)), C + sd * s_ * w_ + Vector((0, 0, z_ - 1.4)),
                              C + sd * s_ * w_ + Vector((0, 0, z_ + 0.9)), A + sd * s_ * w_ + Vector((0, 0, z_ + 0.9))], sd * s_, 1)
                face(bm, [A - sd * w_ + Vector((0, 0, z_ - 1.4)), C - sd * w_ + Vector((0, 0, z_ - 1.4)), C + sd * w_ + Vector((0, 0, z_ - 1.4)), A + sd * w_ + Vector((0, 0, z_ - 1.4))], -UPV, 1)
                if (k * 10) % 20 == 0:
                    box(bm, A, (C - A), 0.8, sd, 1.6, G_Z, z_ - 1.4, 1)
for g in OSM['platforms']:
    pts = g[:-1] if g[0] == g[-1] else g
    if len(pts) < 3 or not all(abs(q) < G_HALF - 2 for p_ in pts for q in p_):
        continue
    c_ = Vector((sum(p_[0] for p_ in pts) / len(pts), sum(p_[1] for p_ in pts) / len(pts), 0))
    bm = rail_near if all(in_apron(Vector((x, y, 0))) for x, y in pts) else rail_far
    try:
        fp = bm.faces.new([bm.verts.new((x, y, G_Z + 0.9)) for x, y in pts])      # station Stadion's platforms, at the tracks
        fp.material_index = 2
        fp.normal_update()
        if fp.normal.z < 0:
            fp.normal_flip()
    except ValueError:
        pass
RAIL_MATS = [principled('M_Ballast', (0.20, 0.18, 0.16), 0.95), concrete_light, deck_mat]
new_obj('Railway', rail_near, '05_Outside', RAIL_MATS)
far_rail = new_obj('Railway_Far', rail_far, '06_Backdrop', RAIL_MATS)

# ================================================================ the backdrop: the town from OpenStreetMap
bm = bmesh.new()
ground_cells(bm, -G_HALF, G_HALF, -G_HALF, G_HALF, 10.0, lambda xa, xb, ya, yb: AP_X0 <= xa and xb <= AP_X1 and AP_Y0 <= ya and yb <= AP_Y1)
far_ground = new_obj('Ground_Far', bm, '06_Backdrop', [ground_mat])

bm = bmesh.new()
HEIGHT = {'house': 9.0, 'residential': 20.0, 'apartments': 22.0, 'office': 24.0, 'commercial': 16.0, 'retail': 10.0,
          'garage': 3.0, 'garages': 3.0, 'shed': 3.0, 'roof': 5.0, 'school': 12.0, 'industrial': 10.0, 'supermarket': 8.0}


def extrude(bm, pts, z0, h, wall_m, roof_m, tall):
    sa = 0.5 * sum(pts[k][0] * pts[(k + 1) % len(pts)][1] - pts[(k + 1) % len(pts)][0] * pts[k][1] for k in range(len(pts)))
    ucum = 0.0
    for k in range(len(pts)):
        a_, c_ = pts[k], pts[(k + 1) % len(pts)]
        outv = Vector(((c_[1] - a_[1]), -(c_[0] - a_[0]), 0)) * (1 if sa > 0 else -1)
        Lw = math.hypot(c_[0] - a_[0], c_[1] - a_[1])
        nz = max(1, math.ceil((h - z0) / 3.5))
        for q in range(nz):
            za, zb = G_Z + z0 + (h - z0) * q / nz, G_Z + z0 + (h - z0) * (q + 1) / nz
            if tall:
                face(bm, [(a_[0], a_[1], za), (c_[0], c_[1], za), (c_[0], c_[1], zb), (a_[0], a_[1], zb)], outv, 7,
                     [(ucum / 12.0, za / 12.0), ((ucum + Lw) / 12.0, za / 12.0), ((ucum + Lw) / 12.0, zb / 12.0), (ucum / 12.0, zb / 12.0)])
            else:
                face(bm, [(a_[0], a_[1], za), (c_[0], c_[1], za), (c_[0], c_[1], zb), (a_[0], a_[1], zb)], outv, wall_m)
        ucum += Lw
    try:
        rf = bm.faces.new([bm.verts.new((x, y, G_Z + h)) for x, y in pts])
    except ValueError:
        return
    rf.material_index = roof_m
    rf.normal_update()
    if rf.normal.z < 0:
        rf.normal_flip()
    bmesh.ops.triangulate(bm, faces=[rf], quad_method='BEAUTY', ngon_method='EAR_CLIP')


for b in OSM['buildings']:
    pts = b['pts'][:-1] if b['pts'][0] == b['pts'][-1] else b['pts']
    if len(pts) < 3 or max(max(abs(x), abs(y)) for x, y in pts) > G_HALF - 4 or b['type'] == 'stadium':
        continue
    cx_, cy_ = sum(x for x, _ in pts) / len(pts), sum(y for _, y in pts) / len(pts)
    if (cx_ / (A_ELL + 6)) ** 2 + (cy_ / (B_ELL + 6)) ** 2 < 1 or (b.get('layer') or '0').startswith('-') or b['type'] == 'roof':
        continue                                             # the stadium's own parts and the entrances' canopies
    area = abs(0.5 * sum(pts[k][0] * pts[(k + 1) % len(pts)][1] - pts[(k + 1) % len(pts)][0] * pts[k][1] for k in range(len(pts))))
    if area < 5:
        continue
    h = HEIGHT.get(b['type'], 20.0 if area > 300 else 9.0)        # Paris: six storeys and the mansard
    if b.get('height'):
        try:
            h = float(b['height'])
        except ValueError:
            pass
    elif b.get('levels'):
        try:
            h = float(b['levels']) * 3.2 + 2.0
        except ValueError:
            pass
    if (cx_ / (A_ELL + 40)) ** 2 + (cy_ / (B_ELL + 40)) ** 2 < 1 and h > 6:
        extrude(bm, pts, 0.0, h, 10, 3, False)                # the stadium's neighbours on its forecourt: glass and concrete
        continue
    extrude(bm, pts, 0.0, h, 7, 3, True)                     # limestone and zinc
for b in OSM['parts']:
    pts = b['pts'][:-1] if b['pts'][0] == b['pts'][-1] else b['pts']
    if len(pts) < 3 or max(max(abs(x), abs(y)) for x, y in pts) > G_HALF - 4:
        continue
    cx_, cy_ = sum(x for x, _ in pts) / len(pts), sum(y for _, y in pts) / len(pts)
    if (cx_ / (A_ELL + 6)) ** 2 + (cy_ / (B_ELL + 6)) ** 2 < 1:
        continue                                             # the stadium's own parts
    try:
        lv = float(b['levels'] or 1); ml = float(b['min_level'] or 0)
    except ValueError:
        continue
    extrude(bm, pts, ml * 3.2, lv * 3.2 + 2.0, 7, 3, True)
# Stade Jean-Bouin across the avenue behind the Auteuil end: the white
# concrete lattice shell round its pitch (photos 10, 11), its roof a ring
jb_o, jb_i = _ring(OSM['ways']['jean_bouin']), _ring(OSM['ways']['jean_bouin_inner'])
cx_ = sum(x for x, _ in jb_o) / len(jb_o); cy_ = sum(y for _, y in jb_o) / len(jb_o)


def ray(poly, a):
    # the ring's point in the direction a from the centre (nearest by angle)
    return min(poly, key=lambda q: abs((math.atan2(q[1] - cy_, q[0] - cx_) - a + math.pi) % (2 * math.pi) - math.pi))


NJ = 96
for k in range(NJ):
    a0, a1 = 2 * math.pi * k / NJ, 2 * math.pi * (k + 1) / NJ
    o0, o1, i0_, i1_ = ray(jb_o, a0), ray(jb_o, a1), ray(jb_i, a0), ray(jb_i, a1)
    if o0 == o1:
        continue
    face(bm, [(o0[0], o0[1], G_Z), (o1[0], o1[1], G_Z), (o1[0], o1[1], G_Z + 17.0), (o0[0], o0[1], G_Z + 17.0)],
         Vector((o0[0] + o1[0] - 2 * cx_, o0[1] + o1[1] - 2 * cy_, 0)), 9, [(k / 6.0, 0), ((k + 1) / 6.0, 0), ((k + 1) / 6.0, 4), (k / 6.0, 4)])
    face(bm, [(o0[0], o0[1], G_Z + 17.0), (o1[0], o1[1], G_Z + 17.0), (i1_[0], i1_[1], G_Z + 14.0), (i0_[0], i0_[1], G_Z + 14.0)], UPV, 9,
         [(k / 6.0, 0), ((k + 1) / 6.0, 0), ((k + 1) / 6.0, 3), (k / 6.0, 3)])
buildings = new_obj('Buildings', bm, '06_Backdrop', [tiles, brick, brick_light, zinc, office_wall, plaster, tiles_dark, paris_wall, dome_black, lattice_white, glazing])
bm = bmesh.new()
park_trees(bm, -G_HALF + 8, G_HALF - 8, -G_HALF + 8, G_HALF - 8, 14.0, lambda x, y: not (AP_X0 < x < AP_X1 and AP_Y0 < y < AP_Y1))
far_trees = new_obj('Trees_Far', bm, '06_Backdrop', [trunk, foliage])

bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print('SAVED', OUT_BLEND)


# ================================================================ the sun and the sky
w = D.worlds.new('World'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.36, 0.55, 0.95, 1)
w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.75
ld = D.lights.new('Sun', 'SUN')
ld.energy = 5.0
ld.color = (1.0, 0.95, 0.86)
ld.angle = math.radians(0.6)
sun = D.objects.new('Sun', ld)
sc.collection.objects.link(sun)
sun.rotation_euler = (-TO_SUN).to_track_quat('-Z', 'Y').to_euler()

sc.render.engine = 'CYCLES'
try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'METAL'
    prefs.get_devices()
    for dv in prefs.devices:
        dv.use = True
    sc.cycles.device = 'GPU'
    print('CYCLES DEVICES', [(dv.name, dv.type) for dv in prefs.devices])
except Exception as ex:
    print('NO GPU', ex)
    sc.cycles.device = 'CPU'


def look(cam_obj, target):
    d = Vector(target) - cam_obj.location
    cam_obj.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


def preview(name, loc, target, fov, clip=0.5, res=(1280, 720), samples=24):
    cd = D.cameras.new(name)
    cd.sensor_fit = 'VERTICAL'
    cd.angle_y = math.radians(fov)
    cd.clip_start = clip
    cd.clip_end = 3000
    co = D.objects.new(name, cd)
    sc.collection.objects.link(co)
    co.location = loc
    look(co, target)
    sc.camera = co
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.cycles.samples = samples
    sc.render.image_settings.file_format = 'JPEG'
    sc.render.image_settings.quality = 85
    sc.view_settings.view_transform = 'Standard'
    sc.render.filepath = os.path.join(TEX_DIR, 'preview_' + name + '.jpg')
    bpy.ops.render.render(write_still=True)
    print('PREVIEW', sc.render.filepath)


if QUICK:
    sc.cycles.max_bounces = 3
    which = [a for a in ARGS[3:] if a != 'quick']
    shots = {
        'p13': ((0.0, 66.0, 22.0), (0.0, -50.0, 12.0), 58),              # photo 13: from the camera's side over the halfway line
        'p15': ((10.0, 62.0, 13.0), (0.0, -55.0, 12.0), 66),             # photo 15: lower, from the boxes
        'p14': ((-45.0, 30.0, 1.6), (-80.0, -30.0, 16.0), 70),           # photo 14: from the pitch towards a corner
        'p5': ((-74.0, 42.0, 21.0), (40.0, -20.0, 2.0), 76),             # photo 5: from high in a corner over the surround
        'p1': ((-20.0, 25.0, 6.0), (65.0, -50.0, 10.0), 50),             # photo 1: the screen and the clock board
        'p16': ((-30.0, 70.0, 20.0), (60.0, -20.0, 10.0), 70),           # photo 16: from the side, the roof's underside
        'p6': ((-20.0, -175.0, 4.8), (-35.0, -90.0, 18.0), 62),          # photo 6: outside, the portiques and the banners
        'p9': ((0.0, 0.0, 320.0), (0.0, 0.1, 0.0), 50),                  # photo 9: straight down
        'p10': ((250.0, 300.0, 220.0), (0.0, 0.0, 10.0), 34),            # photo 10: from the air
        'p4': ((20.0, 30.0, 3.0), (20.0, -60.0, 24.0), 74),              # photo 4: up at the far side's roof and band
        'endN': ((5.0, 0.0, 9.0), (90.0, 0.0, 13.0), 66),                # the Boulogne end straight on
        'endS': ((-5.0, 0.0, 9.0), (-90.0, 0.0, 13.0), 66),              # the Auteuil end straight on
        'sideW': ((0.0, -40.0, 9.0), (0.0, 70.0, 13.0), 66),             # the Tribune Paris straight on
    }
    for nm in (which or list(shots)):
        loc, tgt, fov = shots[nm]
        preview(nm, loc, tgt, fov, res=(1280, 720))
    sys.exit(0)

# ================================================================ game export: the sun baked in
for m in D.materials:
    if m.node_tree:
        for nd in m.node_tree.nodes:
            if nd.type == 'BSDF_PRINCIPLED':
                nd.inputs['Emission Strength'].default_value = 0.0
sc.cycles.samples = 24
bk = sc.render.bake
bk.margin = 4
sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 0
sc.cycles.transmission_bounces = 0; sc.cycles.transparent_max_bounces = 2
bk.use_pass_direct = True; bk.use_pass_indirect = True; bk.use_pass_color = False
bk.use_selected_to_active = False


def select_only(objs, active):
    for o in sc.objects:
        o.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = active


def upsample(a, h2, w2):
    h, w_ = a.shape[:2]
    ys = np.clip((np.arange(h2) + 0.5) / h2 * h - 0.5, 0, h - 1)
    xs_ = np.clip((np.arange(w2) + 0.5) / w2 * w_ - 0.5, 0, w_ - 1)
    y0, x0 = ys.astype(int), xs_.astype(int)
    y1, x1 = np.minimum(y0 + 1, h - 1), np.minimum(x0 + 1, w_ - 1)
    fy, fx = (ys - y0)[:, None, None].astype('f'), (xs_ - x0)[None, :, None].astype('f')
    return (a[y0][:, x0] * (1 - fy) * (1 - fx) + a[y1][:, x0] * fy * (1 - fx)
            + a[y0][:, x1] * (1 - fy) * fx + a[y1][:, x1] * fy * fx)


def bake_lightmap(obj, w_, h_, samples=160):
    lm = D.images.new(obj.name + '_light', w_, h_, float_buffer=True)
    m = obj.data.materials[0]
    node = m.node_tree.nodes.new('ShaderNodeTexImage'); node.image = lm
    m.node_tree.nodes.active = node
    bk.target = 'IMAGE_TEXTURES'
    sc.cycles.samples = samples
    select_only([obj], obj)
    t0 = time.time()
    bpy.ops.object.bake(type='DIFFUSE')
    print('LIGHTMAP %s %.0fs' % (obj.name, time.time() - t0))
    a = np.empty(w_ * h_ * 4, 'f'); lm.pixels.foreach_get(a)
    a = a.reshape(h_, w_, 4)[..., :3].copy()
    a = (a + np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)) / 5
    m.node_tree.nodes.remove(node)
    return a


ROOFS = [o for o in sc.objects if o.type == 'MESH' and (o.users_collection[0].name == '04_Roof' or o.name in ('Rim', 'Arches'))]
for o in (lines, goals, *ROOFS):
    o.hide_render = True
grass_light = bake_lightmap(grass, 704, 464)
grass.hide_render = True                 # the floor in full sun where the pitch lies on it
floor_light = bake_lightmap(floor, 900, 644)
grass.hide_render = False
for o in ROOFS:
    o.hide_render = False
inner = grass_light[int(464 * 0.25):int(464 * 0.75), int(704 * 0.25):int(704 * 0.75)]
lum_px = (inner * np.array((0.2126, 0.7152, 0.0722), 'f')).sum(-1)
lum = float(np.percentile(lum_px, 80))  # the sunlit grass
EXPOSE = 0.70 / max(lum, 1e-6)
print('PITCH LIGHT %.3f  EXPOSE %.4f' % (lum, EXPOSE))


def line_alpha(X, Y, px):
    # the pitch markings as coverage, from their distance to each line (metres)
    d = np.full(X.shape, 1e3, 'f')
    def seg_h(y, x0, x1):
        nonlocal d
        dx = np.maximum(np.maximum(x0 - X, X - x1), 0)
        d = np.minimum(d, np.hypot(dx, Y - y))
    def seg_v(x, y0, y1):
        nonlocal d
        dy = np.maximum(np.maximum(y0 - Y, Y - y1), 0)
        d = np.minimum(d, np.hypot(X - x, dy))
    def arc_(cx, cy, r, a0=None, a1=None):
        nonlocal d
        rr = np.hypot(X - cx, Y - cy)
        dd = np.abs(rr - r)
        if a0 is not None:
            ang = np.arctan2(Y - cy, X - cx)
            ok = ((ang - a0) % (2 * np.pi)) <= ((a1 - a0) % (2 * np.pi))
            dd = np.where(ok, dd, 1e3)
        d = np.minimum(d, dd)
    seg_h(hy, -hx, hx); seg_h(-hy, -hx, hx)
    seg_v(hx, -hy, hy); seg_v(-hx, -hy, hy); seg_v(0, -hy, hy)
    arc_(0, 0, 9.15)
    for s in (-1, 1):
        gx = s * hx
        for depth, half in ((16.5, 20.16), (5.5, 9.16)):
            x = gx - s * depth
            seg_v(x, -half, half)
            seg_h(half, min(gx, x), max(gx, x)); seg_h(-half, min(gx, x), max(gx, x))
        spot = gx - s * 11
        a = math.acos((16.5 - 11) / 9.15)
        mid = math.pi if s > 0 else 0
        arc_(spot, 0, 9.15, mid - a, mid + a)
        for t in (-1, 1):
            a0 = {(1, 1): math.pi, (1, -1): math.pi / 2, (-1, 1): 1.5 * math.pi, (-1, -1): 0}[(s, t)]
            arc_(gx, t * hy, 1.0, a0, a0 + math.pi / 2)
    cov = np.clip((LINE / 2 - d) / px + 0.5, 0, 1)
    for cx, cy, r in [(0, 0, 0.2), (hx - 11, 0, 0.2), (-hx + 11, 0, 0.2)]:
        cov = np.maximum(cov, np.clip((r - np.hypot(X - cx, Y - cy)) / px + 0.5, 0, 1))
    return cov


def grass_albedo(X, Y, H, W):
    # the Parc's pitch as on the photos: mown in squares, light and dark like a
    # chessboard, 16 across its length and 10 across its width (photos 5, 13)
    bands = np.tanh(np.sin(np.pi * X / (PW / 16)) * 6) * np.tanh(np.sin(np.pi * Y / (PL / 10)) * 6)
    fine = rng.normal(0, 1, (H, W)).astype('f')
    shade = (1 + 0.10 * bands + 0.04 * vnoise(H, W, 400, 400) + 0.025 * vnoise(H, W, 48, 48) + 0.03 * fine)
    g = np.array((0.060, 0.190, 0.040), 'f') * shade[..., None]
    g[..., 0] *= 1 + 0.08 * vnoise(H, W, 300, 300)
    wear = sum(np.exp(-(((X - gx) / 3.0) ** 2 + (Y / 5.0) ** 2)) for gx in (-(hx - 3.0), hx - 3.0))
    wear = (0.12 * wear * (0.55 + 0.45 * np.clip(vnoise(H, W, 36, 36) + 0.5, 0, 1)))[..., None]
    return g * (1 - wear) + np.array((0.14, 0.17, 0.07), 'f') * wear


def finish(name, albedo, light, H, W):
    out = np.clip(albedo * upsample(light, H, W) * (EXPOSE * GAIN), 0, 1)
    img = D.images.new(name, W, H)
    px = np.ones((H, W, 4), 'f')
    px[..., :3] = to_srgb(out)
    img.pixels.foreach_set(px.ravel())
    sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 88
    sc.view_settings.view_transform = 'Standard'
    img.save_render(TEX_DIR + '/' + name + '.jpg')
    D.images.remove(img)
    return D.images.load(TEX_DIR + '/' + name + '.jpg')


# the pitch picture: 4096 x 2702 over 111 x 73 m
H, W = 2702, 4096
X = ((np.arange(W, dtype='f') + 0.5) / W * 2 - 1)[None, :] * PITCH_X
Y = ((np.arange(H, dtype='f') + 0.5) / H * 2 - 1)[:, None] * PITCH_Y
X, Y = np.broadcast_to(X, (H, W)), np.broadcast_to(Y, (H, W))
alb = grass_albedo(X, Y, H, W)
cov = line_alpha(X, Y, 2 * PITCH_X / W)[..., None] * np.clip(0.85 + 0.1 * vnoise(H, W, 90, 90), 0.7, 1)[..., None]
alb = alb * (1 - cov) + np.array((0.80, 0.81, 0.78), 'f') * cov
pitch_img = finish('ar_pitch', alb, grass_light, H, W)
del alb, cov, X, Y
grass.data.materials.clear(); grass.data.materials.append(image_material('M_Pitch', pitch_img, 0.9))

# the floor picture: the grass out to OSM's pitch, round it the royal blue
# surround with PARIS SAINT-GERMAIN and the crest behind both goals (photos 5, 7, 9)
H, W = 1140, 1666
X = (FX0 + (np.arange(W, dtype='f') + 0.5) / W * (FX1 - FX0))[None, :]
Y = (FY0 + (np.arange(H, dtype='f') + 0.5) / H * (FY1 - FY0))[:, None]
X, Y = np.broadcast_to(X, (H, W)), np.broadcast_to(Y, (H, W))
alb = np.empty((H, W, 3), 'f')
alb[:] = (0.022, 0.078, 0.36)
alb *= (1 + 0.03 * rng.normal(0, 1, (H, W)).astype('f') + 0.03 * vnoise(H, W, 30, 30))[..., None]
ov = asset_pixels('surround.png')[::-1]                      # row 0 at y = FY0
ov = ov[(np.arange(H) * ov.shape[0] // H)][:, (np.arange(W) * ov.shape[1] // W)]
a_ = ov[..., 3:4]
lin = np.where(ov[..., :3] <= 0.04045, ov[..., :3] / 12.92, ((ov[..., :3] + 0.055) / 1.055) ** 2.4)
alb = alb * (1 - a_) + lin * 0.92 * a_
alb = np.where(((np.abs(X) < PITCH_X) & (np.abs(Y) < PITCH_Y))[..., None], grass_albedo(X, Y, H, W), alb)
floor_img = finish('ar_floor', alb, floor_light, H, W)
del alb, X, Y
floor.data.materials.clear(); floor.data.materials.append(image_material('M_Floor', floor_img, 0.9))

skip = ('Pitch_Lines', 'StadiumGoals', 'Ground_Far', 'Buildings', 'Trees_', 'ScreenFace_', 'Scoreboard_', 'Banners', 'Railway_Far', 'RoofLid')
export = [o for o in sc.objects if o.type == 'MESH' and not o.name.startswith(skip)]
for o in export + SCREEN_FACES + [goals, far_ground, buildings, far_trees, far_rail]:
    if not o.data.uv_layers:
        o.data.uv_layers.new(name='UVMap')
    else:
        o.data.uv_layers[0].name = 'UVMap'
select_only(SCREEN_FACES, SCREEN_FACES[0])
bpy.ops.object.join()
screens = SCREEN_FACES[0]
screens.name = 'StadiumScreens'
scc = screens.data.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER')
scc.data.foreach_set('color', [1.0 / GAIN, 1.0 / GAIN, 1.0 / GAIN, 1.0] * len(scc.data))
screens.data.color_attributes.active_color = scc
screens.data.color_attributes.render_color_index = screens.data.color_attributes.find('Col')
target = grass
select_only(export, target)
bpy.ops.object.join()
target.name = 'ParcDesPrinces'
select_only([far_ground, buildings, far_trees, far_rail], far_ground)
bpy.ops.object.join()
backdrop = far_ground
backdrop.name = 'StadiumBackdrop'
bpy.context.view_layer.update()

SELF_LIT = {'M_Pitch', 'M_Floor'}
FIXED_LIGHT = {}


def bake_light(obj, samples=96, fill=0.0):
    # the sun into the vertex colours, at the pitch's exposure; the pitch and
    # the floor carry their own light in their pictures. `fill`: the light
    # thrown back by the sunlit pitch and stands into the shade under the
    # roofs, which the bake leaves far too dark
    me = obj.data
    me.color_attributes.active_color = me.color_attributes.new('Light', 'FLOAT_COLOR', 'POINT')
    bk.target = 'VERTEX_COLORS'
    sc.cycles.samples = samples
    select_only([obj], obj)
    t0 = time.time()
    bpy.ops.object.bake(type='DIFFUSE')
    print('BAKE %s %.0fs' % (obj.name, time.time() - t0))
    fc = me.color_attributes['Light']
    c = np.empty(len(fc.data) * 4, 'f'); fc.data.foreach_get('color', c); c = c.reshape(-1, 4)
    c[:, :3] = np.clip(c[:, :3] * EXPOSE, 0, 1)
    c[:, :3] = c[:, :3] + fill * (1 - c[:, :3])
    mi = np.empty(len(me.polygons), 'i'); me.polygons.foreach_get('material_index', mi)
    ls = np.empty(len(me.polygons), 'i'); me.polygons.foreach_get('loop_start', ls)
    lt = np.empty(len(me.polygons), 'i'); me.polygons.foreach_get('loop_total', lt)
    own = np.array([m is not None and m.name.split('.')[0] in SELF_LIT for m in me.materials])
    order = np.argsort(ls)
    loop_own = np.repeat(own[mi][order], lt[order])
    lv = np.empty(len(me.loops), 'i'); me.loops.foreach_get('vertex_index', lv)
    vert_own = np.zeros(len(me.vertices), bool); vert_own[lv[loop_own]] = True
    if (~vert_own).any():
        print('LIGHT p10/p50/p90/p99', [round(float(v), 3) for v in np.percentile(c[~vert_own, :3].mean(1), (10, 50, 90, 99))])
    c[vert_own, :3] = 1.0 / GAIN
    for mname, val in FIXED_LIGHT.items():
        fx = np.array([m is not None and m.name.split('.')[0] == mname for m in me.materials])
        if fx.any():
            lfx = np.repeat(fx[mi][order], lt[order])
            c[lv[lfx], :3] = val / GAIN
    c[:, 3] = 1
    me.color_attributes.new('Col', 'BYTE_COLOR', 'POINT').data.foreach_set('color', c.ravel())
    me.color_attributes.remove(me.color_attributes['Light'])
    ci = me.color_attributes.find('Col')
    me.color_attributes.active_color_index = ci
    me.color_attributes.render_color_index = ci


bake_light(target, fill=0.30)
bake_light(backdrop, 32)
gc = goals.data.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER')
gc.data.foreach_set('color', [0.45, 0.45, 0.45, 1.0] * len(gc.data))
goals.data.color_attributes.active_color = gc
goals.data.color_attributes.render_color_index = goals.data.color_attributes.find('Col')

objs = [target, goals, screens, backdrop]
bb = [o.matrix_world @ Vector(cc) for o in objs for cc in o.bound_box]
mn = [min(v[i] for v in bb) for i in range(3)]; mx = [max(v[i] for v in bb) for i in range(3)]
s = 264 / max(mx[0] - mn[0], mx[1] - mn[1])
cx, cy = (mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2
print('BOUNDS', mn, mx)
print('PITCH x=%.2f z=%.2f w=%.2f l=%.2f y=%.2f' % (-cx * s, cy * s, PW * s, PL * s, -mn[2] * s))
print('TRIS', sum(len(p.vertices) - 2 for p in target.data.polygons), 'MATS', len(target.data.materials))
select_only(objs, target)
props = bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
extra = {}
if 'export_vertex_color' in props: extra['export_vertex_color'] = 'ACTIVE'
if 'export_all_vertex_colors' in props: extra['export_all_vertex_colors'] = False
if 'export_active_vertex_color_when_no_material' in props: extra['export_active_vertex_color_when_no_material'] = True
bpy.ops.export_scene.gltf(filepath=OUT_GLB, export_format='GLB', use_selection=True, export_apply=True, export_yup=True, **extra)
print('EXPORTED', OUT_GLB)



