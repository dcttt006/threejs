# Builds De Kuip (Stadion Feijenoord, Rotterdam-Zuid) from nothing and exports
# it for the game, the way the Johan Cruijff ArenA is built: real metres, the
# plan from OpenStreetMap, a summer afternoon, the town round it.
#   blender -b --factory-startup --python tools/dekuip_build.py -- <out.blend> <out.glb> <texture dir> [quick [shot ...]]
#   quick: no light bakes and no export, only preview renders into <texture dir>
# The pictures it needs come from tools/dekuip_assets.py, the plan from
# tools/dekuip_osm.py.
#
# The facts and the plan (the photos on Wikimedia Commons 2006-2022, OSM):
# built in 1937 by Brinkman & Van der Vlugt with J.P. van Eesteren, the roof
# extended over every seat and the stands all-seater in 1994; 47.500 places.
#   - the bowl's front (OSM 'stadium'): a rectangle of 124 x 86 m with tight
#     corners, 9.5 m behind the goal lines and 9 m from the touchlines; the
#     outer wall (OSM) 43 m further out, its corners round
#   - the first ring: four rows on the old moat round the pitch, a wall with
#     a red band (the tribune names behind the goals), then twenty steep rows
#     back under the second ring; blue seats, the stairways painted red
#     (every other one grey); at its back two storeys of glass boxes
#   - the second ring hangs over the first as a balcony, a red band of
#     Feyenoord's words on its front, 26 rows of blue seats; on the far side
#     (east, the business stand) red seats in the middle over two storeys of
#     glass boxes; red framed exits at the top of the red stairways
#   - the roof: the old 1937-1994 roof a ridge right round, its inner slope
#     (seen from inside: grey corrugated sheet with a white tube along its
#     foot) rising from over the back rows, its outer slope coming down to
#     the facade; under it dark sheeting on white tubular trusses; from its
#     foot the 1994 extension reaches forward over the whole second ring
#     (OSM's roof opening), clear sheets on a dark steel space frame, a row
#     of floodlights along its front edge, a white fascia with round badges
#     under the old roof's foot; glass windows over the top rows
#   - the two long screens in the second ring's band behind the goals
#     (game.screen.js, style 'kuip'); the benches in front of the main stand
#     (west) either side of the tunnel
#   - outside: the white steel columns, tall X bracing in the corner bays,
#     red zigzag stairs, galleries with railings, blue panels and dark glass,
#     the silver roof over it; the four lattice floodlight masts at the
#     corners; "stadion feyenoord" in rounded letters before the west facade
#     on the plaza towards the station; the Maasgebouw along the east side; the town of Feijenoord and IJsselmonde round it (OSM)
# No sponsors: the bands carry the club's own words and honours.
import bpy, bmesh, math, os, random, sys, time, json
import numpy as np
from mathutils import Vector, Matrix

ARGS = sys.argv[sys.argv.index('--') + 1:]
OUT_BLEND, OUT_GLB, TEX_DIR = ARGS[:3]
QUICK = 'quick' in ARGS[3:]
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, 'dekuip')
ROOT = os.path.dirname(HERE)
os.makedirs(TEX_DIR, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
D = bpy.data
sc = bpy.context.scene
for name in ('01_Pitch', '02_Bowl', '03_Seats', '04_Roof', '05_Outside', '06_Backdrop'):
    c = D.collections.new(name)
    sc.collection.children.link(c)

# ---------------------------------------------------------------- dimensions (metres)
# x along the pitch towards the north end (Gerard Meijer), y towards the main
# stand (west, the benches: the match camera's side); the business stand
# (east) with the plaza and "stadion feyenoord" behind it lies at -y
PW, PL = 105.0, 68.0
LINE = 0.12
UPV = Vector((0, 0, 1))
SEAT_W, AISLE_W = 0.5, 1.1
GAIN = 2.0
OSM = json.load(open(os.path.join(ASSETS, 'osm.json')))
_ring = lambda pts: pts[:-1] if pts[0] == pts[-1] else pts
OUTLINE = _ring(OSM['ways']['stadium_outer'])
XF, YF, RC = 62.0, 43.0, 10.0                # the front of the first ring (OSM): behind the goals, along the sides; its corners round (the photo from the air, 17)
N_LONG, N_END, N_CORN = 20, 12, 6            # pieces; a stairway at every node, red and grey in turn
FRONT_Z = 1.5                                # the dark wall round the walk at the pitch, a railing on it (photos 8, 16)
LOW_ROWS = [(0.0, 1.0, FRONT_Z, 'walk')]
LOW_ROWS += [(1.0 + 0.78 * k, 1.78 + 0.78 * k, 1.85 + 0.30 * k, 'seat') for k in range(4)]      # the old moat's rows
LB_D, LB_Z0, LB_Z1 = 4.12, 2.75, 4.0                                                           # the wall with the red band
LOW_ROWS += [(4.12, 5.0, LB_Z1, 'walk')]
LOW_ROWS += [(5.0 + 0.8 * k, 5.8 + 0.8 * k, 4.4 + 0.42 * k, 'seat') for k in range(20)]
LOW_ROWS += [(21.0, 22.2, 12.8, 'walk')]
BOX_D = 22.2                                 # the glass boxes at the back of the first ring
BAND_D, BAND_Z0, BAND_Z1 = 12.6, 13.2, 14.4  # the second ring's front, out over the first
UP_ROWS = [(13.0 + 0.8 * k, 13.8 + 0.8 * k, 14.9 + 0.56 * k, 'seat') for k in range(26)]
UP_ROWS += [(33.8, 35.0, 29.4, 'walk')]
BACK_D, TOP_Z = 35.0, 29.4
# the heights measured off the photo from the pitch (Commons 47317519532): the
# extension seen edge-on at 30 m, the grey slope rising high over it
EXT_D, EXT_Z = 15.0, 31.0                    # the roof's front over the second ring (OSM's roof opening) and its underside there
OLD_D, OLD_Z = 29.0, 32.0                    # where the aluminium slope starts: high enough to show the red exits under it (photos 3, 15)
RIDGE_D, RIDGE_Z = 38.0, 46.5                # the old roof's ridge
FAC_D = 42.0                                 # the facade (OSM's outline 43 m out)
EAVE_D, EAVE_Z = 45.0, 35.0                  # the roof's outer edge over the columns
COL_D = 44.4
MAST_H = 58.0
SCR_W, SCR_H = 17.0, 3.4                     # the long screens (game.screen.js 'kuip', drawn 1200 x 240)
STREET_Z = -0.25
DECK_Z = STREET_Z
SUN_AZ, SUN_EL = math.radians(140.0), math.radians(58.0)
TO_SUN = Vector((math.cos(SUN_AZ) * math.cos(SUN_EL), math.sin(SUN_AZ) * math.cos(SUN_EL), math.sin(SUN_EL)))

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
    # a picture from tools/dekuip as floats, row 0 at the top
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
# A path is a row of nodes along the front of the stands, each with its
# outward direction; a point at offset d (metres back from the front) lies on
# the same line out at every d. Piece i runs from node i to node i + 1; node 0
# is the east (far) side's south end, the path runs north along it, round the
# north-east corner, the north end, the main stand (west) south, the south end
# and back. A stairway at every node.
V2 = lambda x, y: Vector((x, y, 0))


def make_path(segs):
    nodes, info = [], []
    for side, kind, prm, n in segs:
        for k in range(n):
            t = k / n
            if kind == 'line':
                a, b, nrm = prm
                nodes.append((a.lerp(b, t), nrm.copy()))
            else:
                c, r, a0, a1 = prm
                ang = a0 + (a1 - a0) * t
                N = Vector((math.cos(ang), math.sin(ang), 0))
                nodes.append((c + N * r, N))
            info.append((side, k, n))
    nodes.append((nodes[0][0].copy(), nodes[0][1].copy()))
    return nodes, info


HX, HY = XF - RC, YF - RC
NODES, INFO = make_path([
    ('E', 'line', (V2(-HX, -YF), V2(HX, -YF), V2(0, -1)), N_LONG),
    ('cNE', 'arc', (V2(HX, -HY), RC, -math.pi / 2, 0.0), N_CORN),
    ('N', 'line', (V2(XF, -HY), V2(XF, HY), V2(1, 0)), N_END),
    ('cNW', 'arc', (V2(HX, HY), RC, 0.0, math.pi / 2), N_CORN),
    ('W', 'line', (V2(HX, YF), V2(-HX, YF), V2(0, 1)), N_LONG),
    ('cSW', 'arc', (V2(-HX, HY), RC, math.pi / 2, math.pi), N_CORN),
    ('S', 'line', (V2(-XF, HY), V2(-XF, -HY), V2(-1, 0)), N_END),
    ('cSE', 'arc', (V2(-HX, -HY), RC, math.pi, 1.5 * math.pi), N_CORN),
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


def cumlen(d):
    c = [0.0]
    for i in range(NP):
        c.append(c[-1] + (P(i, 1, d) - P(i, 0, d)).length)
    return c


def is_aisle(i):
    # the straights: every second node from their start (the halfway line in
    # a section's middle); the corners: the odd nodes, so two sections meet on
    # the diagonal and a narrow one ends each straight (the seating plan: 418,
    # 416 | 417, 415 in the north-east)
    side, k, n = INFO[i % NP]
    return k % 2 == (1 if side.startswith('c') else 0)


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


def d_of(x, y):
    # how far a point of the plan lies out from the front of the stands
    ax, ay = abs(x) - HX, abs(y) - HY
    if ax > 0 and ay > 0:
        return math.hypot(ax, ay) - RC
    return max(ax, ay) - RC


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
SEATS = [(0.030, 0.055, 0.40), (0.026, 0.047, 0.34), (0.60, 0.030, 0.035), (0.52, 0.025, 0.030), (0.82, 0.82, 0.80), (0.62, 0.03, 0.035)]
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
PITCH_X, PITCH_Y = 55.5, 36.6
bm = bmesh.new()
f = bm.faces.new([bm.verts.new((x, y, 0)) for x, y in ((-PITCH_X, -PITCH_Y), (PITCH_X, -PITCH_Y), (PITCH_X, PITCH_Y), (-PITCH_X, PITCH_Y))])
uv = bm.loops.layers.uv.new('UVMap')
for l, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
    l[uv].uv = c
grass = new_obj('Pitch_Grass', bm, '01_Pitch', [principled('M_Grass', (0.06, 0.20, 0.045), 0.85)])

# ================================================================ De Kuip's own materials
stair_red = principled('M_StairRed', (0.56, 0.035, 0.035), 0.8)
red_steel = principled('M_RedSteel', (0.52, 0.03, 0.03), 0.6)
white_steel = principled('M_WhiteSteel', (0.80, 0.80, 0.78), 0.5)
band_low = {s: image_material('M_BandLow' + s, load_asset('band_lower_%s.png' % s), 0.6) for s in 'ENWS'}
band_up = {s: image_material('M_BandUp' + s, load_asset('band_upper_%s.png' % s), 0.6) for s in 'ENWS'}
letters_mat = alpha_material('M_Letters', load_asset('letters.png'), 0.6)


def sheet_tex(base, rib, ribs=8):
    # ribbed aluminium sheet: the ribs run down the slope (along v), u: 4 m;
    # each rib a light crest and a dark trough, as the photos show it in the sun
    w, h = 128, 32
    t = np.ones((h, w, 3), 'f') * np.array(base, 'f')
    x = np.arange(w) % (w // ribs)
    t[:, x < 2] = rib
    t[:, (x >= 2) & (x < 4)] = np.array(base, 'f') * 1.12
    t[:, 0] = np.array(rib, 'f') * 0.85
    t *= (1 + 0.03 * vnoise(h, w, 8, 32))[..., None]
    return t


def fascia_tex():
    # the light panels along the aluminium slope's foot, dark joints every 3 m (u: 6 m, v: 0.6 m)
    w, h = 240, 24
    t = np.ones((h, w, 3), 'f') * 0.62
    t[:, (np.arange(w) % 120) < 3] = 0.12
    return t


def facade_tex():
    # the facade between the columns from the street to the roof (u: 8 m, v: 38 m from STREET_Z):
    # dark glass at the street, the blue panels, the galleries' grey bands,
    # dark grey cladding with rows of windows above
    w, h = 64, 304
    t = np.ones((h, w, 3), 'f') * np.array((0.07, 0.075, 0.08), 'f')
    z = (np.arange(h) + 0.5) / h * 38.0 + STREET_Z
    xx = np.arange(w)
    for z0, z1, col in ((0.0, 2.6, (0.03, 0.033, 0.036)), (2.6, 6.2, (0.05, 0.06, 0.07)), (6.2, 6.8, (0.36, 0.36, 0.35)),
                        (6.8, 10.6, (0.04, 0.10, 0.36)), (10.6, 12.2, (0.05, 0.055, 0.06)), (12.2, 12.9, (0.36, 0.36, 0.35)),
                        (12.9, 19.6, (0.10, 0.105, 0.11)), (19.6, 20.2, (0.36, 0.36, 0.35)), (20.2, 26.2, (0.10, 0.105, 0.11)),
                        (26.2, 26.8, (0.36, 0.36, 0.35)), (26.8, 32.3, (0.10, 0.105, 0.11)), (32.3, 32.9, (0.36, 0.36, 0.35)),
                        (32.9, 38.0, (0.06, 0.062, 0.066))):
        t[(z >= z0) & (z < z1)] = col
    for z0, z1 in ((14.5, 16.5), (21.6, 23.6), (28.4, 30.4), (34.0, 35.6)):
        m = (z >= z0) & (z < z1)
        t[np.ix_(m, (xx % 16) < 11)] = (0.03, 0.035, 0.04)
    t[:, :2] = t[:, :2] * 0.6
    return t


def ext_img():
    # the 1994 extension's clear sheets in light frames (one picture: 6 x 6 m); the sky shows through
    n = 128
    a = np.zeros((n, n, 4), 'f')
    a[..., :3] = (0.84, 0.87, 0.89); a[..., 3] = 0.30
    yy, xx = np.mgrid[0:n, 0:n]
    thin = ((xx % 32) < 2) | ((yy % 64) < 2)
    a[thin, :3] = (0.40, 0.41, 0.42); a[thin, 3] = 0.9
    img = D.images.new('dk_ext', n, n, alpha=True); img.pixels.foreach_set(a.ravel())
    img.filepath_raw = TEX_DIR + '/dk_ext.png'; img.file_format = 'PNG'; img.save(); img.pack()
    return img


def outer_tex():
    # the roof's outer slope from the street and the air (photos 7, 17): light
    # clear-looking sheets in frames every 2 m, a diagonal frame across each 4 m bay
    # (ZJA: "transparent plastic plates on the outer side"): the sky in the
    # sheets, the dark trusses showing through, light aluminium frames
    n = 128
    yy, xx = np.mgrid[0:n, 0:n]
    t = np.ones((n, n, 3), 'f') * np.array((0.30, 0.34, 0.38), 'f')
    t *= (1 + 0.10 * (yy / n))[..., None]
    t[(xx % 64) < 5] = (0.14, 0.15, 0.17)                                    # a truss under the sheets every 2 m
    t[((xx % 32) < 2) | ((yy % 32) < 2)] = (0.62, 0.63, 0.64)
    t[(np.abs(xx - yy) < 2) | (np.abs(xx - (n - 1 - yy)) < 2)] = (0.58, 0.59, 0.60)
    return t


outer_mat = image_material('M_RoofOuter', painted('dk_outer', outer_tex()), 0.4)
roof_sheet = image_material('M_RoofSheet', painted('dk_roof', sheet_tex((0.30, 0.31, 0.32), (0.22, 0.23, 0.24))), 0.5)
under_sheet = image_material('M_UnderSheet', painted('dk_under', sheet_tex((0.11, 0.10, 0.095), (0.07, 0.065, 0.06))), 0.8)
fascia = image_material('M_Fascia', painted('dk_fascia', fascia_tex()), 0.6)
facade = image_material('M_Facade', painted('dk_facade', facade_tex()), 0.7)
ext_mat = alpha_material('M_Extension', ext_img(), 0.3)
ext_mat.use_backface_culling = True              # seen from below only
lid_sheet = image_material('M_RoofLid', painted('dk_lid', sheet_tex((0.30, 0.31, 0.32), (0.22, 0.23, 0.24))), 0.5)
lid_sheet.use_backface_culling = True            # seen from above only

# ================================================================ the floor round the pitch
FLOOR_Z = -0.05
FX0, FX1, FY0, FY1 = -XF - 1.0, XF + 1.0, -YF - 1.0, YF + 1.0
bm = bmesh.new()
uv = bm.loops.layers.uv.new('UVMap')
f = bm.faces.new([bm.verts.new((x, y, FLOOR_Z)) for x, y in ((FX0, FY0), (FX1, FY0), (FX1, FY1), (FX0, FY1))])
for l, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
    l[uv].uv = c
floor = new_obj('Floor', bm, '01_Pitch', [principled('M_FloorBase', (0.30, 0.30, 0.29), 0.9)])


# Feyenoord's crest on the grass by the main stand's touchline on the halfway
# line (photo 6), read from the main stand
fey_img = D.images.load(os.path.join(ROOT, 'img', 'feyelogo.png')); fey_img.pack()
bm = bmesh.new()
uvl = bm.loops.layers.uv.new('UVMap')
LR, LC = 2.2, Vector((0.0, PL / 2 + 2.5, 0.03))
ring_v = [bm.verts.new(LC + Vector((LR * math.cos(2 * math.pi * k / 48), LR * math.sin(2 * math.pi * k / 48), 0))) for k in range(48)]
fc = bm.faces.new(ring_v)
for l in fc.loops:
    dv = l.vert.co - LC
    l[uvl].uv = (0.5 - dv.x / (2 * LR), 0.5 - dv.y / (2 * LR))
fc.normal_update()
if fc.normal.z < 0:
    fc.normal_flip()
new_obj('Crest_Grass', bm, '01_Pitch', [image_material('M_CrestGrass', fey_img, 0.95)])

# ================================================================ the stands
def is_aisle(i):
    return True                              # a stairway at every node


def red_aisle(j):
    # the stairways painted red: every other one (the photos: red, grey, red ...)
    side, k, n = INFO[j % NP]
    return k % 2 == 0


def seat_colour(i, tier, row, p, h):
    side = side_of(i)
    red = RED if h % 7 else RED2
    if tier == 'up' and side == 'E' and abs(p.x) < 38.0:
        return red                           # the business stand's second ring: red over its glass boxes
    if tier == 'low' and side == 'E' and row >= 18 and abs(p.x) < 38.0:
        return red                           # the red rows in front of its boxes
    if tier == 'low' and side == 'W' and row >= 19 and abs(p.x) < 10.0:
        return red                           # the directors' seats in the main stand
    return BLUE if h % 5 else BLUE2


def tunnel_cut(side, tier, d1, p):
    # the players' tunnel through the main stand's moat rows on the halfway line;
    # on the business stand's middle the second ring's first rows (see E_MID)
    if side == 'E' and tier == 'up' and abs(p.x) < E_MID_X and d1 <= E_UP_D + 0.01:
        return True
    return side == 'W' and tier == 'low' and d1 <= LB_D + 0.01 and abs(p.x) < 2.6


# the business stand (east): over its middle the second ring starts further
# back and higher, and two storeys of glass boxes with bands between them
# stand open over the first ring's red rows (photo 6; Commons 46647087274)
E_MID_X = 41.7                               # the middle's half length (the pieces' joints at +-41.6)
E_UP_D = UP_ROWS[10][1]                      # its first row: the second ring's eleventh
E_FAC_D = 21.0                               # the boxes' glass, over the first ring's back walk
e_mid = lambda i: side_of(i) == 'E' and abs(P(i, 0.5, 0).x) < E_MID_X


def seat_geo(bm, pa, pb, back, m, q, q1, cush=0.42, top=0.86, fwd=0.40):
    def at(t, hgt, k):
        return pa[k].lerp(pb[k], t) + Vector((0, 0, hgt))
    face(bm, [at(fwd, cush, 0), at(fwd, cush, 1), at(0.74, cush, 1), at(0.74, cush, 0)], UPV, m, [(q, 0.0), (q1, 0.0), (q1, 0.45), (q, 0.45)])
    face(bm, [at(0.74, cush, 0), at(0.74, cush, 1), at(0.80, top, 1), at(0.80, top, 0)], -back, m, [(q, 0.45), (q1, 0.45), (q1, 1.0), (q, 1.0)])


def along(j, s, d):
    # the point s metres along the stand from node j (negative: back along the path), at offset d
    if s < 0:
        L = (P(j - 1, 1, d) - P(j - 1, 0, d)).length
        return P(j - 1, 1 + s / L, d)
    L = (P(j, 1, d) - P(j, 0, d)).length
    return P(j, s / L, d)


def near_red(i, u, L):
    best = 1e9
    if red_aisle(i):
        best = u * L
    if red_aisle(i + 1):
        best = min(best, (1 - u) * L)
    return best


MW = 1.5                                     # half an exit's width at the top of the second ring
EXIT_ROWS = {'up': set(range(22, 26)), 'low': set()}
SEAT_COUNT = {}


def build_tier(name, rows, tier, z_before):
    steps, seats, stairs = bmesh.new(), bmesh.new(), bmesh.new()
    lift = Vector((0, 0, 0.012))
    row_no, count = -1, 0
    for k, (d0, d1, z, kind) in enumerate(rows):
        zp = rows[k - 1][2] if k else z_before
        if kind == 'seat':
            row_no += 1
        in_exit = kind == 'seat' and row_no in EXIT_ROWS[tier]
        for i in range(NP):
            A0, A1, B0, B1 = P(i, 0, d0), P(i, 1, d0), P(i, 0, d1), P(i, 1, d1)
            L = (A1 - A0).length
            back = ((B0 + B1) / 2 - (A0 + A1) / 2).normalized()
            n = max(1, math.ceil(max(L, (B1 - B0).length) / 0.725))
            for s in range(n):
                t0, t1 = s / n, (s + 1) / n
                um = (t0 + t1) / 2
                if in_exit and near_red(i, um, L) < MW:
                    continue
                if tunnel_cut(side_of(i), tier, d1, A0.lerp(A1, um)):
                    continue
                a0, a1, b0, b1 = A0.lerp(A1, t0), A0.lerp(A1, t1), B0.lerp(B1, t0), B0.lerp(B1, t1)
                face(steps, [(a0.x, a0.y, z), (a1.x, a1.y, z), (b1.x, b1.y, z), (b0.x, b0.y, z)], UPV, 0)
                if z > zp + 0.01:
                    face(steps, [(a0.x, a0.y, zp), (a1.x, a1.y, zp), (a1.x, a1.y, z), (a0.x, a0.y, z)], -back, 1)
            if kind != 'seat':
                continue
            cut = AISLE_W / 2
            rise = z - zp
            for u0, u1, node in ((0.0, cut / L, i), (1 - cut / L, 1.0, i + 1)):
                if in_exit and red_aisle(node):
                    continue
                f0, f1, g0, g1 = A0.lerp(A1, u0), A0.lerp(A1, u1), B0.lerp(B1, u0), B0.lerp(B1, u1)
                if tunnel_cut(side_of(i), tier, d1, (f0 + f1) / 2):
                    continue
                m_ = 1 if red_aisle(node) else 0
                m0, m1 = f0.lerp(g0, 0.5), f1.lerp(g1, 0.5)
                F0, F1, G0, G1, M0, M1 = (Vector((v_.x, v_.y, z)) + lift for v_ in (f0, f1, g0, g1, m0, m1))
                face(stairs, [F0, F1, M1, M0], UPV, m_)
                hs = Vector((0, 0, min(0.25, rise / 2) if rise > 0.05 else 0.0))
                face(stairs, [M0 + hs, M1 + hs, G1 + hs, G0 + hs], UPV, m_)
                if hs.z > 0:
                    face(stairs, [M0, M1, M1 + hs, M0 + hs], -back, m_)
            c0, c1 = cut / L, 1 - cut / L
            usable = (c1 - c0) * L
            if usable < SEAT_W:
                continue
            nseat = int(usable / SEAT_W)
            pad = (usable - nseat * SEAT_W) / 2 / L
            for q in range(nseat):
                u = c0 + pad + (q + 0.5) * SEAT_W / L
                pm = A0.lerp(A1, u)
                if in_exit and near_red(i, u, L) < MW:
                    continue
                if tunnel_cut(side_of(i), tier, d1, pm):
                    continue
                us = [c0 + pad + qq * SEAT_W / L for qq in (q, q + 1)]
                pa = [A0.lerp(A1, uu) + Vector((0, 0, z)) for uu in us]
                pb = [B0.lerp(B1, uu) + Vector((0, 0, z)) for uu in us]
                h = (row_no * 73856093) ^ (i * 19349663) ^ ((q // 4) * 83492791)
                seat_geo(seats, pa, pb, back, seat_colour(i, tier, row_no, pm, h), q, q + 1)
                count += 1
    new_obj('Bowl_' + name, steps, '02_Bowl', [concrete, concrete_dark])
    new_obj('Seats_' + name, seats, '03_Seats', seat_cols)
    new_obj('Stairs_' + name, stairs, '02_Bowl', [stair_grey, stair_red])
    SEAT_COUNT[name] = count


t0 = time.time()
build_tier('Lower', LOW_ROWS, 'low', FRONT_Z)
build_tier('Upper', UP_ROWS, 'up', BAND_Z1)
print('STANDS %.0fs, seats %s, %d' % (time.time() - t0, SEAT_COUNT, sum(SEAT_COUNT.values())))

# the exits at the top of the red stairways in the second ring: a dark
# opening, two red posts, a red beam across reaching past them, a red board
# over it (the photos from the pitch)
bm = bmesh.new()
up_seat = [r for r in UP_ROWS if r[3] == 'seat']
ex_d0, ex_z0 = up_seat[min(EXIT_ROWS['up'])][0], up_seat[min(EXIT_ROWS['up']) - 1][2]
for j in range(NP):
    if not red_aisle(j):
        continue
    out = NODES[j][1]
    tg = Vector((-out.y, out.x, 0))
    A_l, A_r = along(j, -MW, ex_d0), along(j, MW, ex_d0)
    B_l, B_r = along(j, -MW, BACK_D), along(j, MW, BACK_D)
    Q = lambda p_, z_: (p_.x, p_.y, z_)
    face(bm, [Q(A_l, ex_z0), Q(A_r, ex_z0), Q(B_r, TOP_Z), Q(B_l, TOP_Z)], UPV, 0)                    # the floor up to the back
    face(bm, [Q(B_l, TOP_Z), Q(B_r, TOP_Z), Q(B_r, TOP_Z + 2.6), Q(B_l, TOP_Z + 2.6)], -out, 1)      # the opening, dark
    for pa_, pb_, sgn in ((A_l, B_l, -1), (A_r, B_r, 1)):
        face(bm, [Q(pa_, ex_z0), Q(pb_, TOP_Z), Q(pb_, TOP_Z + 2.4), Q(pa_, ex_z0 + 2.4)], -tg * sgn, 0)
        c_ = pa_ - out * 0.05
        obox(bm, c_ + Vector((0, 0, ex_z0 + 1.7)), out, tg, UPV, 0.16, 0.22, 1.7, 2)                   # the red posts
    mid = A_l.lerp(A_r, 0.5) - out * 0.1
    obox(bm, mid + Vector((0, 0, ex_z0 + 3.55)), out, tg, UPV, 0.18, MW + 1.4, 0.22, 2)                # the beam, reaching well past the posts (photo 15)
    obox(bm, mid + Vector((0, 0, ex_z0 + 4.25)), out, tg, UPV, 0.08, 1.3, 0.5, 2)                      # the board over it
new_obj('Exits', bm, '02_Bowl', [concrete, portal, red_steel])

# the fronts: the black wall round the pitch (open for the tunnel); the band
# on the first ring's wall; the glass boxes at its back in two storeys; the
# second ring's underside, its band and rail; the windows over the top rows
bm = bmesh.new()
for i in range(NP):
    a_, b_ = P(i, 0, 0.0), P(i, 1, 0.0)
    out = (NODES[i][1] + NODES[i + 1][1]).normalized()
    if side_of(i) == 'W' and min(a_.x, b_.x) < 2.6 and max(a_.x, b_.x) > -2.6:
        for xa, xb in ((max(a_.x, b_.x), 2.6), (-2.6, min(a_.x, b_.x))):
            if xa > xb:
                face(bm, [(xa, a_.y, 0.0), (xb, a_.y, 0.0), (xb, a_.y, FRONT_Z), (xa, a_.y, FRONT_Z)], -out, 0)
        continue
    face(bm, [(a_.x, a_.y, 0.0), (b_.x, b_.y, 0.0), (b_.x, b_.y, FRONT_Z), (a_.x, a_.y, FRONT_Z)], -out, 0)
not_mid = lambda i: not e_mid(i)
ring(bm, BOX_D, 12.8, BOX_D, 15.9, 1, want='in', u_len=6.0, keep=not_mid)
ring(bm, BOX_D - 0.4, 15.9, BOX_D - 0.4, 16.7, 2, want='in', keep=not_mid)
ring(bm, BOX_D - 0.4, 15.9, BOX_D, 15.9, 2, want='down', keep=not_mid)
ring(bm, BOX_D, 16.7, BOX_D, 19.9, 1, want='in', u_len=6.0, keep=not_mid)
ring(bm, BAND_D, BAND_Z0, BOX_D, 19.95, 0, want='down', keep=not_mid)                      # the second ring's underside
ring(bm, BAND_D, BAND_Z1, UP_ROWS[0][0], BAND_Z1, 3, want='up', keep=not_mid)
# the business stand's middle: the two storeys of boxes over the first ring's
# back walk, a dark band between them, the band of words on top under the
# second ring's first row; its two ends closed
E_TOP = UP_ROWS[11][2]
ring(bm, E_FAC_D, 12.8, E_FAC_D, 15.7, 1, want='in', u_len=6.0, keep=e_mid)
ring(bm, E_FAC_D - 0.3, 15.7, E_FAC_D - 0.3, 16.7, 2, want='in', keep=e_mid)
ring(bm, E_FAC_D - 0.3, 15.7, E_FAC_D, 15.7, 2, want='down', keep=e_mid)
ring(bm, E_FAC_D, 16.7, E_FAC_D, E_TOP - 1.2, 1, want='in', u_len=6.0, keep=e_mid)
ring(bm, E_FAC_D - 0.3, E_TOP - 1.2, E_UP_D, E_TOP - 1.2, 3, want='down', keep=e_mid)
for sx in (-1, 1):
    x_ = sx * 41.6
    q = [(x_, -(YF + BAND_D), BAND_Z0), (x_, -(YF + BAND_D), BAND_Z1 + 0.5), (x_, -(YF + E_UP_D), E_TOP), (x_, -(YF + E_UP_D), 12.8),
         (x_, -(YF + BOX_D), 12.8), (x_, -(YF + BOX_D), 19.95)]
    face(bm, [q[0], q[1], q[2], q[5]], Vector((-sx, 0, 0)), 3)                     # seen from the open middle
    face(bm, [q[5], q[2], q[3], q[4]], Vector((-sx, 0, 0)), 3)
ring(bm, BACK_D, TOP_Z, BACK_D, 34.2, 1, want='in', u_len=6.0, zstep=1.6)                  # the windows over the top rows
new_obj('Fronts', bm, '02_Bowl', [black_wall, glazing, steel_dark, concrete_light])
bm = bmesh.new()
for i in range(NP):
    a_, b_ = P(i, 0, 0.15), P(i, 1, 0.15)
    if side_of(i) == 'W' and min(a_.x, b_.x) < 2.6 and max(a_.x, b_.x) > -2.6:
        continue
    tube(bm, Vector((a_.x, a_.y, FRONT_Z + 1.0)), Vector((b_.x, b_.y, FRONT_Z + 1.0)), 0.035, 0, 5, step=4.0)
    L = (b_ - a_).length
    for k in range(max(1, int(L / 1.2))):
        q_ = a_.lerp(b_, k / max(1, int(L / 1.2)))
        tube(bm, Vector((q_.x, q_.y, FRONT_Z)), Vector((q_.x, q_.y, FRONT_Z + 1.0)), 0.02, 0, 3)
new_obj('Front_Rail', bm, '02_Bowl', [steel_dark])

# the black band with gold letters on the wall before the business stand's red
# rows (the photos from its boxes, 9 and 14), read from the pitch: its left at +x
low_seat = [r for r in LOW_ROWS if r[3] == 'seat']
bb_d, bb_z = low_seat[18][0] - 0.03, low_seat[17][2]
bm = bmesh.new()
i0, i1 = SIDE_RANGE['E']
for i in range(i0, i1):
    a_, b_ = P(i, 0, bb_d), P(i, 1, bb_d)
    if max(abs(a_.x), abs(b_.x)) > 38.01:
        continue
    face(bm, [(a_.x, a_.y, bb_z), (b_.x, b_.y, bb_z), (b_.x, b_.y, bb_z + 0.95), (a_.x, a_.y, bb_z + 0.95)], Vector((0, 1, 0)), 0,
         [((38 - a_.x) / 76, 0), ((38 - b_.x) / 76, 0), ((38 - b_.x) / 76, 1), ((38 - a_.x) / 76, 1)])
new_obj('Black_Band', bm, '02_Bowl', [image_material('M_BlackBand', load_asset('black_band.png'), 0.6)])

# the away section: vak GG in the second ring on the north side (since 2013;
# stadiongids, the supporters' association), in the middle of the end right
# over the screen (photo 12): a high glass screen in frames over the band along
# its front, high glass partitions up its two bounding stairways on a solid
# parapet (photo 11), and a black net hanging under its front over the first
# ring, against what is thrown down (photo 10; FSV 2014)
AWAY = (SIDE_RANGE['N'][0] + 3, SIDE_RANGE['N'][0] + 9)
bm, gl = bmesh.new(), bmesh.new()
for j in AWAY:
    out = NODES[j][1]
    tg_ = Vector((-out.y, out.x, 0))
    for k in range(len(UP_ROWS) - 1):
        d0, d1, z, _ = UP_ROWS[k]
        for sd in (-AISLE_W / 2, AISLE_W / 2):
            pa, pb = along(j, sd, d0), along(j, sd, d1)
            face(bm, [(pa.x, pa.y, z), (pb.x, pb.y, z), (pb.x, pb.y, z + 0.9), (pa.x, pa.y, z + 0.9)], tg_, 1)          # the parapet
            face(gl, [(pa.x, pa.y, z + 0.9), (pb.x, pb.y, z + 0.9), (pb.x, pb.y, z + 2.6), (pa.x, pa.y, z + 2.6)], tg_, 0,
                 [(0, 0), (1, 0), (1, 1), (0, 1)])
            tube(bm, Vector((pa.x, pa.y, z + 2.6)), Vector((pb.x, pb.y, z + 2.6)), 0.04, 0, 5)
            if k % 2 == 0:
                tube(bm, Vector((pa.x, pa.y, z + 0.9)), Vector((pa.x, pa.y, z + 2.6)), 0.04, 0, 5)
net = bmesh.new()
for j in range(AWAY[0], AWAY[1]):
    a_, b_ = P(j, 0, BAND_D + 0.2), P(j, 1, BAND_D + 0.2)
    z0_ = BAND_Z1 + 0.1
    face(gl, [(a_.x, a_.y, z0_), (b_.x, b_.y, z0_), (b_.x, b_.y, z0_ + 3.0), (a_.x, a_.y, z0_ + 3.0)], -NODES[j][1], 0, [(0, 0), (1, 0), (1, 1), (0, 1)])
    for zz in (z0_ + 1.1, z0_ + 3.0):
        tube(bm, Vector((a_.x, a_.y, zz)), Vector((b_.x, b_.y, zz)), 0.06, 0, 5, step=4.0)
    L = (b_ - a_).length
    for k in range(max(1, int(L / 2.0)) + 1):
        q_ = a_.lerp(b_, k / max(1, int(L / 2.0)))
        tube(bm, Vector((q_.x, q_.y, z0_)), Vector((q_.x, q_.y, z0_ + 3.0)), 0.06, 0, 5)
    # the net under the front, down over the first ring's back rows
    c_, e_ = P(j, 0, BAND_D + 0.3), P(j, 1, BAND_D + 0.3)
    face(net, [(c_.x, c_.y, 8.6), (e_.x, e_.y, 8.6), (e_.x, e_.y, BAND_Z0), (c_.x, c_.y, BAND_Z0)], -NODES[j][1], 0,
         [(0, 8.6), (L, 8.6), (L, BAND_Z0), (0, BAND_Z0)])
new_obj('Away_Frames', bm, '02_Bowl', [steel_dark, concrete_light])
new_obj('Away_Glass', gl, '02_Bowl', [clear_glass])
new_obj('Away_Net', net, '02_Bowl', [alpha_material('M_AwayNet', mask_rgba('dk_awaynet', 32, 32, (0.02, 0.02, 0.025),
        lambda y, x: (((x % 8) < 1) | ((y % 8) < 1)) * 0.85 + 0.12), 0.9)])
bm = bmesh.new()
for i in range(NP):
    if e_mid(i):
        continue
    a_, b_ = P(i, 0, BAND_D + 0.12), P(i, 1, BAND_D + 0.12)
    tube(bm, Vector((a_.x, a_.y, BAND_Z1 + 1.05)), Vector((b_.x, b_.y, BAND_Z1 + 1.05)), 0.035, 0, 6, step=4.0)
    tube(bm, Vector((a_.x, a_.y, BAND_Z1)), Vector((a_.x, a_.y, BAND_Z1 + 1.05)), 0.025, 0, 4)
new_obj('Band_Rail', bm, '02_Bowl', [galv])


def side_band(name, d, z0, z1, mats):
    # a picture a side, read from the pitch (against the path), over the
    # side's straight and half of each corner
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
            p0, p1 = P(i, 0, d), P(i, 1, d)
            out = (NODES[i][1] + NODES[i + 1][1]).normalized()
            if name == 'Band_Up' and e_mid(i):
                p0, p1 = P(i, 0, E_FAC_D - 0.32), P(i, 1, E_FAC_D - 0.32)
                face(bm, [(p0.x, p0.y, E_TOP - 1.2), (p1.x, p1.y, E_TOP - 1.2), (p1.x, p1.y, E_TOP), (p0.x, p0.y, E_TOP)], -out, si,
                     [(ua, 0), (ub, 0), (ub, 1), (ua, 1)])
                continue
            if name == 'Band_Low' and tunnel_cut(side_of(i), 'low', 0.0, (p0 + p1) / 2):
                continue
            face(bm, [(p0.x, p0.y, z0), (p1.x, p1.y, z0), (p1.x, p1.y, z1), (p0.x, p0.y, z1)], -out, si, [(ua, 0), (ub, 0), (ub, 1), (ua, 1)])
    new_obj(name, bm, '02_Bowl', [mats['E'], mats['N'], mats['W'], mats['S']])


side_band('Band_Low', LB_D - 0.03, LB_Z0, LB_Z1, band_low)
side_band('Band_Up', BAND_D, BAND_Z0, BAND_Z1, band_up)

# the players' tunnel: cut through the moat rows on the halfway line, its
# floor at the pitch, dark grey walls, the opening under the band
bm = bmesh.new()
y0_, y1_ = YF, YF + LB_D
face(bm, [(-2.6, y0_, 0.0), (2.6, y0_, 0.0), (2.6, y1_, 0.0), (-2.6, y1_, 0.0)], UPV, 1)
for sx in (-1, 1):
    face(bm, [(sx * 2.6, y0_, 0.0), (sx * 2.6, y1_, 0.0), (sx * 2.6, y1_, LB_Z1), (sx * 2.6, y0_, FRONT_Z)], Vector((-sx, 0, 0)), 1)
face(bm, [(-2.6, y1_ - 0.02, 0.0), (2.6, y1_ - 0.02, 0.0), (2.6, y1_ - 0.02, LB_Z0), (-2.6, y1_ - 0.02, LB_Z0)], Vector((0, -1, 0)), 0)
face(bm, [(-2.6, y1_ - 0.02, LB_Z0), (2.6, y1_ - 0.02, LB_Z0), (2.6, y1_ - 0.02, LB_Z1), (-2.6, y1_ - 0.02, LB_Z1)], Vector((0, -1, 0)), 2)
new_obj('Tunnel', bm, '02_Bowl', [portal, concrete_dark, red_sign])

# the benches before the main stand either side of the tunnel (the photos from
# the far side): a dark low shelter on the walk between the boards and the
# stand, a clear roof and sides, two rows of red seats
bm, gl = bmesh.new(), bmesh.new()
DG_Y0, DG_Y1 = PL / 2 + 5.6, YF - 0.3


def dug_seat(c):
    obox(bm, c + UPV * 0.22, Vector((0, -1, 0)), Vector((1, 0, 0)), UPV, 0.24, 0.24, 0.22, 0)
    obox(bm, c + UPV * 0.48, Vector((0, -1, 0)), Vector((1, 0, 0)), UPV, 0.26, 0.25, 0.05, 0)
    obox(bm, c + Vector((0, 0.24, 0.85)), Vector((0, -1, 0)), Vector((1, 0, 0)), UPV, 0.05, 0.25, 0.38, 0)


for sx in (-1, 1):
    x0_, x1_ = sorted((sx * 3.5, sx * 16.0))
    abox(bm, x0_, x1_, DG_Y0, DG_Y1, 0.0, 0.18, 1, top=True)
    abox(bm, x0_, x1_, DG_Y1 - 0.15, DG_Y1, 0.18, 2.35, 2, top=True)
    for row, yy, zz in ((0, DG_Y0 + 0.9, 0.18), (1, DG_Y0 + 1.75, 0.5)):
        if row:
            abox(bm, x0_, x1_, DG_Y0 + 1.35, DG_Y1 - 0.15, 0.18, 0.5, 1, top=True)
        for q in range(int((x1_ - x0_ - 0.6) / 0.62)):
            dug_seat(Vector((x0_ + 0.6 + q * 0.62, yy, zz)))
    q = [(x0_, DG_Y0, 2.05), (x1_, DG_Y0, 2.05), (x1_, DG_Y1, 2.35), (x0_, DG_Y1, 2.35)]
    face(gl, q, UPV, 0, [(0, 0), (1, 0), (1, 1), (0, 1)])
    for xg in (x0_, x1_):
        face(gl, [(xg, DG_Y0, 0.18), (xg, DG_Y1, 0.18), (xg, DG_Y1, 2.35), (xg, DG_Y0, 2.05)], Vector((1, 0, 0)), 0, [(0, 0), (1, 0), (1, 1), (0, 1)])
        tube(bm, Vector((xg, DG_Y0, 0.18)), Vector((xg, DG_Y0, 2.05)), 0.04, 3, 5)
    tube(bm, Vector((x0_, DG_Y0, 2.05)), Vector((x1_, DG_Y0, 2.05)), 0.04, 3, 5)
new_obj('Benches', bm, '03_Seats', [seat_cols[DUG], concrete_dark, steel_dark, steel_grey])
new_obj('Bench_Glass', gl, '02_Bowl', [clear_glass])

# ================================================================ the roof
# along every line out from the front: the 1994 extension from EXT_D to the
# old roof's foot, its clear sheets 1.4 m over the dark space frame's
# underside; the old roof's inner slope from its foot up to the ridge, the
# outer slope down to the eave over the columns; under it dark sheeting
EXT_DEPTH = 1.2
ext_z = lambda d: EXT_Z + (OLD_Z - EXT_Z) * (d - EXT_D) / (OLD_D - EXT_D)


def top_z(d):
    if d <= RIDGE_D:
        t = (d - OLD_D) / (RIDGE_D - OLD_D)
        return OLD_Z + EXT_DEPTH + (RIDGE_Z - OLD_Z - EXT_DEPTH) * math.sin(t * math.pi / 2)
    t = (d - RIDGE_D) / (EAVE_D - RIDGE_D)
    return RIDGE_Z + (EAVE_Z - RIDGE_Z) * t ** 1.4


def under_z(d):
    if d <= RIDGE_D:
        return OLD_Z + (RIDGE_Z - 4.6 - OLD_Z) * (d - OLD_D) / (RIDGE_D - OLD_D)
    return RIDGE_Z - 4.6 + (EAVE_Z - 0.8 - RIDGE_Z + 4.6) * (d - RIDGE_D) / (EAVE_D - RIDGE_D)


top_bm, und_bm, ext_bm, lid_bm = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
cum_r = cumlen(OLD_D)
TOP_DS = [OLD_D + (RIDGE_D - OLD_D) * k / 10 for k in range(11)] + [RIDGE_D + (EAVE_D - RIDGE_D) * k / 6 for k in range(1, 7)]
UND_DS = [OLD_D, BACK_D, RIDGE_D, FAC_D, EAVE_D]
EXT_DS = [EXT_D + (OLD_D - EXT_D) * k / 4 for k in range(5)]
for i in range(NP):
    for s in range(4):
        u0, u1 = s / 4, (s + 1) / 4
        ua, ub = (cum_r[i] + (cum_r[i + 1] - cum_r[i]) * u0) / 4.0, (cum_r[i] + (cum_r[i + 1] - cum_r[i]) * u1) / 4.0
        for da, db in zip(TOP_DS, TOP_DS[1:]):
            pa0, pa1, pb0, pb1 = P(i, u0, da), P(i, u1, da), P(i, u0, db), P(i, u1, db)
            face(top_bm, [(pa0.x, pa0.y, top_z(da)), (pa1.x, pa1.y, top_z(da)), (pb1.x, pb1.y, top_z(db)), (pb0.x, pb0.y, top_z(db))], UPV, 0 if db <= RIDGE_D + 0.01 else 1,
                 [(ua, da / 4.0), (ub, da / 4.0), (ub, db / 4.0), (ua, db / 4.0)])
        for da, db in zip(UND_DS, UND_DS[1:]):
            pa0, pa1, pb0, pb1 = P(i, u0, da), P(i, u1, da), P(i, u0, db), P(i, u1, db)
            face(und_bm, [(pa0.x, pa0.y, under_z(da)), (pa1.x, pa1.y, under_z(da)), (pb1.x, pb1.y, under_z(db)), (pb0.x, pb0.y, under_z(db))], -UPV, 0,
                 [(ua, da / 4.0), (ub, da / 4.0), (ub, db / 4.0), (ua, db / 4.0)])
        for da, db in zip(EXT_DS, EXT_DS[1:]):
            pa0, pa1, pb0, pb1 = P(i, u0, da), P(i, u1, da), P(i, u0, db), P(i, u1, db)
            q = [(pa0.x, pa0.y, ext_z(da) + EXT_DEPTH), (pa1.x, pa1.y, ext_z(da) + EXT_DEPTH), (pb1.x, pb1.y, ext_z(db) + EXT_DEPTH), (pb0.x, pb0.y, ext_z(db) + EXT_DEPTH)]
            face(ext_bm, q, -UPV, 0, [(x / 6.0, y / 6.0) for x, y, _ in q])                      # seen from below: clear
            face(lid_bm, [(x, y, z + 0.06) for x, y, z in q], UPV, 0, [(ua, da / 4.0), (ub, da / 4.0), (ub, db / 4.0), (ua, db / 4.0)])   # from above: grey sheet (4, 17)
    # the eave's edge and the extension's front edge
    e0, e1 = P(i, 0, EAVE_D), P(i, 1, EAVE_D)
    out = (NODES[i][1] + NODES[i + 1][1]).normalized()
    face(top_bm, [(e0.x, e0.y, under_z(EAVE_D)), (e1.x, e1.y, under_z(EAVE_D)), (e1.x, e1.y, top_z(EAVE_D)), (e0.x, e0.y, top_z(EAVE_D))], out, 0)
for bm_ in (top_bm, und_bm, lid_bm):
    bmesh.ops.remove_doubles(bm_, verts=bm_.verts, dist=0.01)                   # shared corners: the shell shades smooth
for o_ in (new_obj('Roof_Top', top_bm, '04_Roof', [roof_sheet, outer_mat]), new_obj('Roof_Under', und_bm, '04_Roof', [under_sheet])):
    o_.data.polygons.foreach_set('use_smooth', [True] * len(o_.data.polygons))      # one smooth shell
new_obj('Roof_Extension', ext_bm, '04_Roof', [ext_mat])
ROOF_LID = new_obj('RoofLid', lid_bm, '04_Roof', [lid_sheet])
ROOF_LID.data.polygons.foreach_set('use_smooth', [True] * len(ROOF_LID.data.polygons))
ROOF_LID.visible_shadow = False                  # the lid only shows from above: the light still comes in through the extension

# the extension's front: a dark fascia, a white gutter tube; the white fascia
# with the badges under the old roof's foot, the white tube along it; the
# floodlights in a row under the front edge
bm, lamps = bmesh.new(), bmesh.new()
cum_e = cumlen(EXT_D)
for i in range(NP):
    a_, b_ = P(i, 0, EXT_D), P(i, 1, EXT_D)
    out = (NODES[i][1] + NODES[i + 1][1]).normalized()
    face(bm, [(a_.x, a_.y, EXT_Z - 0.3), (b_.x, b_.y, EXT_Z - 0.3), (b_.x, b_.y, EXT_Z + EXT_DEPTH + 0.1), (a_.x, a_.y, EXT_Z + EXT_DEPTH + 0.1)], -out, 0)
    tube(bm, Vector((a_.x, a_.y, EXT_Z + EXT_DEPTH + 0.15)), Vector((b_.x, b_.y, EXT_Z + EXT_DEPTH + 0.15)), 0.22, 1, 8, step=6.0)
    c_, d_ = P(i, 0, OLD_D), P(i, 1, OLD_D)
    L = cum_r[i + 1] - cum_r[i]
    face(bm, [(c_.x, c_.y, OLD_Z - 0.6), (d_.x, d_.y, OLD_Z - 0.6), (d_.x, d_.y, OLD_Z), (c_.x, c_.y, OLD_Z)], -out, 2,
         [(cum_r[i] / 6.0, 0), (cum_r[i + 1] / 6.0, 0), (cum_r[i + 1] / 6.0, 1), (cum_r[i] / 6.0, 1)])
    tube(bm, Vector((c_.x, c_.y, OLD_Z + EXT_DEPTH + 0.1)), Vector((d_.x, d_.y, OLD_Z + EXT_DEPTH + 0.1)), 0.30, 1, 8, step=6.0)
    Le = cum_e[i + 1] - cum_e[i]
    for k in range(max(1, int(Le / 3.2))):
        p_ = a_.lerp(b_, (k + 0.5) / max(1, int(Le / 3.2))) + out * 0.8
        fwd = (-out * 0.55 - UPV).normalized()
        side = Vector((-out.y, out.x, 0))
        upl = side.cross(fwd).normalized()
        c3 = Vector((p_.x, p_.y, EXT_Z - 0.55))
        obox(lamps, c3, fwd, side, upl, 0.22, 0.32, 0.32, 0)
        cc = c3 + fwd * 0.23
        face(lamps, [cc - side * 0.27 - upl * 0.27, cc + side * 0.27 - upl * 0.27, cc + side * 0.27 + upl * 0.27, cc - side * 0.27 + upl * 0.27], fwd, 1)
new_obj('Roof_Edges', bm, '04_Roof', [steel_dark, white_steel, fascia])
new_obj('Floodlights', lamps, '04_Roof', [lamp, lamp_glass])

# the extension's dark space frame: a member out along every node, chords
# along the path at its underside and top, diagonals; under the old roof a
# white tubular truss at every red stairway, purlins along
dark, white_t = bmesh.new(), bmesh.new()
for i in range(NP):
    for d_a, d_b in zip(EXT_DS, EXT_DS[1:]):
        pa, pb = P(i, 0, d_a), P(i, 0, d_b)
        tube(dark, Vector((pa.x, pa.y, ext_z(d_a))), Vector((pb.x, pb.y, ext_z(d_b))), 0.11, 0, 5, step=8.0)
        tube(dark, Vector((pa.x, pa.y, ext_z(d_a) + EXT_DEPTH - 0.1)), Vector((pb.x, pb.y, ext_z(d_b) + EXT_DEPTH - 0.1)), 0.08, 0, 4, step=8.0)
        qa = P(i, 1, d_b)
        tube(dark, Vector((pa.x, pa.y, ext_z(d_a))), Vector((qa.x, qa.y, ext_z(d_b) + EXT_DEPTH - 0.1)), 0.06, 0, 4, step=10.0)
    for d_ in EXT_DS:
        pa, pb = P(i, 0, d_), P(i, 1, d_)
        tube(dark, Vector((pa.x, pa.y, ext_z(d_))), Vector((pb.x, pb.y, ext_z(d_))), 0.09, 0, 4, step=8.0)
    if red_aisle(i):
        ds = [OLD_D + 0.3, BACK_D, RIDGE_D, FAC_D - 0.3]
        tops = [Vector((*P(i, 0, d_).xy, under_z(d_) - 0.15)) for d_ in ds]
        bots = [Vector((*P(i, 0, d_).xy, under_z(d_) - 1.7)) for d_ in ds]
        for a_, b_ in zip(tops, tops[1:]):
            tube(white_t, a_, b_, 0.20, 0, 6, step=6.0)
        for a_, b_ in zip(bots, bots[1:]):
            tube(white_t, a_, b_, 0.16, 0, 6, step=6.0)
        for k in range(len(ds) - 1):
            tube(white_t, bots[k], tops[k + 1], 0.10, 0, 5, step=6.0)
            tube(white_t, tops[k], bots[k], 0.10, 0, 5)
for d_ in (OLD_D + 3.0, RIDGE_D - 1.0):
    for i in range(NP):
        pa, pb = P(i, 0, d_), P(i, 1, d_)
        tube(white_t, Vector((pa.x, pa.y, under_z(d_) - 1.7)), Vector((pb.x, pb.y, under_z(d_) - 1.7)), 0.09, 0, 4, step=6.0)
new_obj('Roof_Frame', dark, '04_Roof', [principled('M_ExtSteel', (0.10, 0.065, 0.045), 0.6)])      # dark brown (photos 8, 16)
new_obj('Roof_Trusses', white_t, '04_Roof', [white_steel])

# ================================================================ the floodlight masts at the corners
# four square lattice towers out on the diagonals, a grid of lamps on top turned to the pitch
bm, heads = bmesh.new(), bmesh.new()
MASTS = []
for side in ('cNE', 'cNW', 'cSW', 'cSE'):
    j = SIDE_RANGE[side][0] + N_CORN // 2
    MASTS.append(P(j, 0, 60.0))
for m_ in MASTS:
    to_c = -Vector((m_.x, m_.y, 0)).normalized()
    sd = Vector((-to_c.y, to_c.x, 0))
    top_h = MAST_H - 6.5
    leg = lambda a, b, z: m_ + to_c * a + sd * b + Vector((0, 0, z))
    w_at = lambda z: 2.3 + (1.0 - 2.3) * (z - STREET_Z) / (top_h - STREET_Z)
    cs = [(1, 1), (1, -1), (-1, -1), (-1, 1)]
    zs = [STREET_Z + (top_h - STREET_Z) * k / 14 for k in range(15)]
    for a, b in cs:
        for za, zb in zip(zs, zs[1:]):
            tube(bm, leg(a * w_at(za), b * w_at(za), za), leg(a * w_at(zb), b * w_at(zb), zb), 0.14, 0, 6)
    for k, (za, zb) in enumerate(zip(zs, zs[1:])):
        for (a0, b0), (a1, b1) in zip(cs, cs[1:] + cs[:1]):
            p0, p1 = leg(a0 * w_at(za), b0 * w_at(za), za), leg(a1 * w_at(za), b1 * w_at(za), za)
            q0, q1 = leg(a0 * w_at(zb), b0 * w_at(zb), zb), leg(a1 * w_at(zb), b1 * w_at(zb), zb)
            tube(bm, p0, p1, 0.07, 0, 4)
            tube(bm, p0, q1, 0.06, 0, 4)
            tube(bm, p1, q0, 0.06, 0, 4)
    # the head: a frame 9 x 6 m leaning towards the pitch, 7 x 5 lamps
    fwd = (to_c * math.cos(math.radians(30)) - UPV * math.sin(math.radians(30))).normalized()
    upl = sd.cross(fwd).normalized()
    if upl.z < 0:
        upl = -upl
    hc = m_ + Vector((0, 0, MAST_H - 3.0)) + to_c * 0.8
    tube(bm, m_ + Vector((0, 0, top_h)), hc - fwd * 0.4, 0.3, 0, 6)
    for e in (-1, 1):
        tube(bm, hc + sd * e * 4.6 - upl * 3.1, hc + sd * e * 4.6 + upl * 3.1, 0.12, 0, 5)
        tube(bm, hc - sd * 4.6 + upl * e * 3.1, hc + sd * 4.6 + upl * e * 3.1, 0.12, 0, 5)
    for r_ in range(5):
        for c_ in range(7):
            lc = hc + sd * (c_ - 3) * 1.25 + upl * (r_ - 2) * 1.2
            obox(heads, lc, fwd, sd, upl, 0.3, 0.5, 0.45, 0)
            cc = lc + fwd * 0.31
            face(heads, [cc - sd * 0.42 - upl * 0.38, cc + sd * 0.42 - upl * 0.38, cc + sd * 0.42 + upl * 0.38, cc - sd * 0.42 + upl * 0.38], fwd, 1)
new_obj('Masts', bm, '05_Outside', [galv])
new_obj('Mast_Lamps', heads, '05_Outside', [lamp, lamp_glass])

# ================================================================ the screens
# the two long screens in the second ring's band behind the goals, the live
# face towards the pitch, the black casing behind (game.screen.js 'kuip')
live = principled('M_LiveScreen', (1.0, 1.0, 1.0), 0.4, (0.10, 0.10, 0.16), 2.0)
SCREEN_FACES, HANG = [], []
SCR_Z = BAND_Z0 - 0.2
SCR_TOP = SCR_Z + SCR_H
for k, sx in enumerate((1, -1)):
    d = Vector((sx, 0, 0))
    tn = Vector((-d.y, d.x, 0))
    c = Vector((sx * (XF + BAND_D - 0.45), 0, 0))
    bm = bmesh.new()
    box(bm, (c.x + d.x * 0.25, c.y), (tn.x, tn.y), SCR_W / 2, (d.x, d.y), 0.25, SCR_Z, SCR_TOP, 0)
    HANG.append(new_obj('Scoreboard_%d' % k, bm, '02_Bowl', [steel_dark]))
    fb = bmesh.new()
    c = c - d * 0.04
    face(fb, [c + tn * (SCR_W / 2) + Vector((0, 0, SCR_Z)), c - tn * (SCR_W / 2) + Vector((0, 0, SCR_Z)),
              c - tn * (SCR_W / 2) + Vector((0, 0, SCR_TOP)), c + tn * (SCR_W / 2) + Vector((0, 0, SCR_TOP))],
         -d, 0, [(0, 0), (1, 0), (1, 1), (0, 1)])                  # u left to right as seen from the pitch
    SCREEN_FACES.append(new_obj('ScreenFace_%d' % k, fb, '02_Bowl', [live]))

# ================================================================ round the pitch: the boards, the dugouts
bm = bmesh.new()
BH = 0.9
BOARD_X, BOARD_Y = PW / 2 + 4.5, PL / 2 + 5.0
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
u = board_run(V(BOARD_X - 1.0, -BOARD_Y, 0), V(-BOARD_X + 1.0, -BOARD_Y, 0), V(0, 1, 0), u)
u = board_run(V(-BOARD_X, -BOARD_Y + 1.0, 0), V(-BOARD_X, BOARD_Y - 1.0, 0), V(1, 0, 0), u)
u = board_run(V(BOARD_X, BOARD_Y - 1.0, 0), V(BOARD_X, -BOARD_Y + 1.0, 0), V(-1, 0, 0), u)
u = board_run(V(-BOARD_X + 1.0, BOARD_Y, 0), V(-17.0, BOARD_Y, 0), V(0, -1, 0), u)
u = board_run(V(17.0, BOARD_Y, 0), V(BOARD_X - 1.0, BOARD_Y, 0), V(0, -1, 0), u)
new_obj('Boards', bm, '02_Bowl', [boards_mat, steel_dark])


# ================================================================ outside the bowl
# as on the photos from the plaza and the street (2008-2021): the facade of
# dark glass, blue panels and dark grey cladding with rows of windows, four
# galleries with railings standing out from it; in front the white steel
# columns up to the roof's eave, tall X bracing in the corner bays, red
# zigzag stairs in some bays; a black fence round it at the street
import bisect


def at_s(cum, s, d):
    s %= cum[-1]
    i = min(NP - 1, bisect.bisect_right(cum, s) - 1)
    u = (s - cum[i]) / max(1e-6, cum[i + 1] - cum[i])
    return P(i, u, d), i


bm = bmesh.new()
FZ1 = under_z(FAC_D)
ring(bm, FAC_D, STREET_Z, FAC_D, FZ1, 0, want='out', u_len=8.0, v=(0, (FZ1 - STREET_Z) / 38.0), zstep=3.0)
GALLERIES = (6.5, 12.55, 19.9, 26.5, 32.6)
for gz in GALLERIES:
    ring(bm, FAC_D, gz, FAC_D + 2.0, gz, 1, want='up')
    ring(bm, FAC_D, gz - 0.35, FAC_D + 2.0, gz - 0.35, 1, want='down')
    ring(bm, FAC_D + 2.0, gz - 0.35, FAC_D + 2.0, gz, 1, want='out')
    if gz > GALLERIES[0]:
        ring(bm, FAC_D + 2.0, gz, FAC_D + 2.0, gz + 1.1, 2, want='out')                 # the galleries' grey parapets (photo 2)
new_obj('Facade', bm, '05_Outside', [facade, concrete_light, principled('M_Parapet', (0.30, 0.31, 0.32), 0.6)])
bm = bmesh.new()
for gz in GALLERIES:
    for i in range(NP):
        a_, b_ = P(i, 0, FAC_D + 1.9), P(i, 1, FAC_D + 1.9)
        tube(bm, Vector((a_.x, a_.y, gz + 1.05)), Vector((b_.x, b_.y, gz + 1.05)), 0.04, 0, 5, step=5.0)
        tube(bm, Vector((a_.x, a_.y, gz + 0.5)), Vector((b_.x, b_.y, gz + 0.5)), 0.025, 0, 4, step=5.0)
        tube(bm, Vector((a_.x, a_.y, gz)), Vector((a_.x, a_.y, gz + 1.05)), 0.03, 0, 4)
new_obj('Gallery_Rails', bm, '05_Outside', [galv])

# the columns, a bay every 8.6 m; the bracing; the stairs
cumc = cumlen(COL_D)
N_COL = round(cumc[-1] / 8.6)
step_c = cumc[-1] / N_COL
cols = [at_s(cumc, (k + 0.5) * step_c, COL_D) for k in range(N_COL)]
bm, st = bmesh.new(), bmesh.new()
for p_, i in cols:
    tube(bm, Vector((p_.x, p_.y, STREET_Z)), Vector((p_.x, p_.y, under_z(COL_D) + 0.2)), 0.42, 0, 10, step=4.0)
    q_ = P(i, 0, FAC_D + 0.1)
    for gz in GALLERIES:
        tube(bm, Vector((p_.x, p_.y, gz - 0.2)), Vector((q_.x, q_.y, gz - 0.2)), 0.12, 0, 5)
side_targets = []
for side in ('E', 'N', 'W', 'S'):
    i0, i1 = SIDE_RANGE[side]
    s0_, s1_ = cumc[i0], cumc[i1]
    side_targets += [s0_ + (s1_ - s0_) * t for t in ((0.15, 0.38, 0.62, 0.85) if side in ('E', 'W') else (0.25, 0.75))]      # the photo from the plaza: four on a long side
stair_bays = {min(range(N_COL), key=lambda k: abs((k + 1) * step_c - s)) for s in side_targets}
for k in range(N_COL):
    (pa, ia), (pb, ib) = cols[k], cols[(k + 1) % N_COL]
    sm = (k + 1) * step_c
    pm, im = at_s(cumc, sm, COL_D)
    if is_corner(im) and k % 2 == 0:
        # a tall X over the bay, from just over the street to under the eave
        za, zb = STREET_Z + 2.0, under_z(COL_D) - 0.6
        tube(bm, Vector((pa.x, pa.y, za)), Vector((pb.x, pb.y, zb)), 0.22, 0, 6, step=4.0)
        tube(bm, Vector((pb.x, pb.y, za)), Vector((pa.x, pa.y, zb)), 0.22, 0, 6, step=4.0)
    if k in stair_bays:
        # red zigzag flights from the street up to the top gallery, in front of the bay
        s_a, s_b = (k + 0.5) * step_c + 0.7, (k + 1.5) * step_c - 0.7
        zs_ = [STREET_Z]
        for g in GALLERIES:
            mid = (zs_[-1] + g) / 2
            zs_ += [mid, g]
        for j, (za, zb) in enumerate(zip(zs_, zs_[1:])):
            sa, sb = (s_a, s_b) if j % 2 == 0 else (s_b, s_a)
            A = at_s(cumc, sa, COL_D + 1.4)[0] + Vector((0, 0, za))
            B = at_s(cumc, sb, COL_D + 1.4)[0] + Vector((0, 0, zb))
            out = (at_s(cumc, sa, COL_D + 2.4)[0] - at_s(cumc, sa, COL_D)[0]).normalized()
            ax = (B - A).normalized()
            az = ax.cross(out).normalized()
            if az.z < 0:
                az = -az
            obox(st, (A + B) / 2, ax, out, az, (B - A).length / 2, 0.75, 0.08, 0)
            obox(st, B + ax * 0.6, ax, out, UPV, 0.6, 0.75, 0.08, 0)
            tube(st, A + out * 0.75 + UPV * 1.0, B + out * 0.75 + UPV * 1.0, 0.035, 0, 4)
            tube(st, A + out * 0.75, A + out * 0.75 + UPV * 1.0, 0.03, 0, 4)
        for s_ in (s_a - 0.4, s_b + 0.4):
            p_ = at_s(cumc, s_, COL_D + 1.4)[0]
            for o_ in (-0.75, 0.75):
                out = (at_s(cumc, s_, COL_D + 2.4)[0] - at_s(cumc, s_, COL_D)[0]).normalized()
                q_ = p_ + out * o_
                tube(st, Vector((q_.x, q_.y, STREET_Z)), Vector((q_.x, q_.y, GALLERIES[-1] + 1.0)), 0.07, 0, 5, step=4.0)
new_obj('Columns', bm, '05_Outside', [white_steel])
new_obj('Red_Stairs', st, '05_Outside', [red_steel])

# the black fence round it at the street, 6 m out from the facade
fence_mat = alpha_material('M_Fence', mask_rgba('dk_fence', 32, 32, (0.03, 0.03, 0.035), lambda y, x: (((x % 8) < 2) | ((y % 16) < 2)) * 0.92 + 0.06), 0.8)
bm, posts = bmesh.new(), bmesh.new()
ring(bm, FAC_D + 6.0, STREET_Z, FAC_D + 6.0, STREET_Z + 2.4, 0, want='out', u_len=1.0, v=(0, 2.4))
cumf = cumlen(FAC_D + 6.0)
for k in range(int(cumf[-1] / 3.0)):
    p_ = at_s(cumf, k * 3.0, FAC_D + 6.0)[0]
    tube(posts, Vector((p_.x, p_.y, STREET_Z)), Vector((p_.x, p_.y, STREET_Z + 2.5)), 0.05, 0, 4)
new_obj('Fence', bm, '05_Outside', [fence_mat])
new_obj('Fence_Posts', posts, '05_Outside', [steel_dark])

# "stadion feyenoord" on the plaza before the main stand (west, towards the
# station; the photos of 2018-2021), read from the plaza: its left at +x
bm = bmesh.new()
LY = YF + FAC_D + 6.4
LW, LZ0, LZ1 = 45.0, STREET_Z + 0.4, STREET_Z + 0.4 + 90.0 * 384 / 4096        # the letters 5.5 m high, 63 m long
face(bm, [(LW, LY, LZ0), (-LW, LY, LZ0), (-LW, LY, LZ1), (LW, LY, LZ1)], Vector((0, 1, 0)), 0, [(0, 0), (1, 0), (1, 1), (0, 1)])
face(bm, [(-LW, LY - 0.05, LZ0), (LW, LY - 0.05, LZ0), (LW, LY - 0.05, LZ1), (-LW, LY - 0.05, LZ1)], Vector((0, -1, 0)), 0, [(1, 0), (0, 0), (0, 1), (1, 1)])
new_obj('Letters', bm, '05_Outside', [letters_mat])

# the flags on the plaza between the fence and the facade (photo 2)
FLAGS = [('fey', -21), ('yellow', -14), ('rdam', -7), ('fey', 0), ('rdam', 7), ('yellow', 14), ('fey', 21)]
yellow_m = principled('M_FlagYellow', (0.85, 0.62, 0.02), 0.8)
green_m = principled('M_FlagGreen', (0.02, 0.32, 0.10), 0.8)
bm = bmesh.new()
FY = YF + FAC_D + 4.0
for kind, fx in FLAGS:
    tube(bm, Vector((fx, FY, STREET_Z)), Vector((fx, FY, STREET_Z + 22.0)), 0.08, 0, 6, step=4.0)
    z1, z0 = STREET_Z + 21.6, STREET_Z + 19.6
    x0, x1 = fx + 0.1, fx + 3.1
    if kind == 'fey':
        parts = [(x0, (x0 + x1) / 2, z0, z1, 1), ((x0 + x1) / 2, x1, z0, z1, 2)]
    elif kind == 'rdam':
        parts = [(x0, x1, z0, z0 + 0.667, 4), (x0, x1, z0 + 0.667, z0 + 1.333, 2), (x0, x1, z0 + 1.333, z1, 4)]
    else:
        parts = [(x0, x1, z0, z1, 3)]
    for xa, xb, za, zb, m_ in parts:
        face(bm, [(xa, FY, za), (xb, FY, za), (xb, FY, zb), (xa, FY, zb)], Vector((0, 1, 0)), m_)
        face(bm, [(xb, FY - 0.01, za), (xa, FY - 0.01, za), (xa, FY - 0.01, zb), (xb, FY - 0.01, zb)], Vector((0, -1, 0)), m_)
new_obj('Flags', bm, '05_Outside', [galv, red_sign, white_paint, yellow_m, green_m])

# the paving at the stadium's foot (OSM's outline of the stadium)
bm = bmesh.new()
try:
    fd = bm.faces.new([bm.verts.new((x, y, STREET_Z + 0.02)) for x, y in OUTLINE])
    fd.normal_update()
    if fd.normal.z < 0:
        fd.normal_flip()
    bmesh.ops.triangulate(bm, faces=[fd], quad_method='BEAUTY', ngon_method='EAR_CLIP')
except ValueError:
    pass
new_obj('Deck', bm, '05_Outside', [deck_mat])

# ================================================================ outside: the ground, the trees, the railway
G_HALF = 320.0                   # tools/dekuip/ground.png covers 640 x 640 m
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
    if inside_poly(x, y, OUTLINE):
        return False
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
HEIGHT = {'house': 7.0, 'residential': 14.0, 'apartments': 18.0, 'office': 24.0, 'commercial': 16.0, 'retail': 10.0,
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
    if inside_poly(cx_, cy_, OUTLINE) or (b.get('layer') or '0').startswith('-'):
        continue                                             # the business rooms under the east stand: part of the stadium
    area = abs(0.5 * sum(pts[k][0] * pts[(k + 1) % len(pts)][1] - pts[(k + 1) % len(pts)][0] * pts[k][1] for k in range(len(pts))))
    if area < 5:
        continue
    h = HEIGHT.get(b['type'], 14.0 if area > 600 else 8.0)
    if b.get('height'):
        try:
            h = float(b['height'])
        except ValueError:
            pass
    elif b.get('levels'):
        try:
            h = float(b['levels']) * 3.4 + 1.0
        except ValueError:
            pass
    if b.get('name') == 'Maasgebouw':
        extrude(bm, pts, 0.0, 13.0, 4, 3, True)              # glass offices, 'DE KUIP ETEN EN DRINKEN' (photo 7)
        continue
    if b.get('name') == 'Ziggo Dome':
        extrude(bm, pts, 0.0, h, 8, 8, False)                 # the Ziggo Dome: a black box
        continue
    extrude(bm, pts, 0.0, h, 4 if area > 400 else (1 if trng.random() < 0.5 else 5), 3, h > 14.0)
for b in OSM['parts']:
    pts = b['pts'][:-1] if b['pts'][0] == b['pts'][-1] else b['pts']
    if len(pts) < 3 or max(max(abs(x), abs(y)) for x, y in pts) > G_HALF - 4:
        continue
    try:
        lv = float(b['levels'] or 1); ml = float(b['min_level'] or 0)
    except ValueError:
        continue
    extrude(bm, pts, ml * 3.4, lv * 3.4, 4, 3, lv > 4)
buildings = new_obj('Buildings', bm, '06_Backdrop', [tiles, brick, brick_light, flat_roof, office_wall, plaster, tiles_dark, tower_block, dome_black])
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
    ROOF_LID.hide_render = loc[2] < 45                      # Cycles draws both sides: the lid only from above, as the game does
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
        'match': ((0.0, 80.0, 32.0), (0.0, -40.0, 10.0), 54),
        'far': ((0.0, 40.0, 1.7), (0.0, -60.0, 17.0), 66),               # the business stand from the near touchline (k015, big027)
        'north': ((-45.0, 15.0, 2.0), (80.0, 0.0, 16.0), 66),            # the Gerard Meijer end (kz1)
        'p33': ((-48.0, -38.0, 2.5), (-75.0, 15.0, 13.0), 72),           # big033: from the corner towards the south end
        'p35': ((0.0, -66.0, 22.0), (0.0, 40.0, 14.0), 72),              # big035: from the business stand's second ring at the main stand
        'p17': ((-30.0, -62.0, 26.0), (25.0, 30.0, 6.0), 72),            # k017: from the second ring over the pitch
        'p28': ((-40.0, 30.0, 1.6), (40.0, -40.0, 22.0), 74),            # big028: from the pitch up at the roof
        'dug': ((0.0, 30.0, 1.7), (0.0, 45.0, 2.0), 70),                 # the tunnel and the benches
        'p3': ((-20.0, -30.0, 1.6), (70.0, 5.0, 24.0), 74),               # photo 3: from the pitch at the north end in the sun
        'p15': ((10.0, -40.0, 3.0), (-10.0, 60.0, 22.0), 64),            # photo 15: the main stand from the far touchline
        'p1': ((0.0, -260.0, 150.0), (0.0, 0.0, 10.0), 50),              # photo 1: from the air over the east side
        'p6': ((0.0, 40.5, 1.6), (0.0, -60.0, 12.0), 70),                # photo 6: from the touchline over the crest at the business stand
        'p8': ((-30.0, 41.5, 1.7), (25.0, 45.0, 14.0), 74),              # photo 8: along the main stand's walk, up at the roof
        'away': ((-20.0, 0.0, 6.0), (70.0, 0.0, 17.0), 50),              # the away section in the north end, over the screen
        'p17': ((-40.0, -330.0, 300.0), (0.0, 0.0, 0.0), 32),            # photo 17: from the air over the east side
        'p19': ((0.0, 235.0, 1.7), (0.0, 0.0, 20.0), 46),                # k019: the west facade from the plaza
        'p10': ((160.0, -170.0, 2.0), (0.0, 0.0, 22.0), 46),             # k010: from the street at the north-east corner
        'air': ((-300.0, 230.0, 200.0), (0.0, 0.0, 0.0), 34),
        'air2': ((260.0, -220.0, 190.0), (0.0, 0.0, 10.0), 34),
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
    # the ArenA's pitch as on the photos: broad bands across it, light
    # and dark, 20 over its length, wear in the goalmouths
    bands = np.tanh(np.sin(np.pi * X / (PW / 20)) * 6)
    fine = rng.normal(0, 1, (H, W)).astype('f')
    shade = (1 + 0.11 * bands + 0.04 * vnoise(H, W, 400, 400) + 0.025 * vnoise(H, W, 48, 48)
             + 0.03 * vnoise(H, W, 1, 14) * (0.6 + 0.4 * bands) + 0.03 * fine)
    g = np.array((0.060, 0.180, 0.040), 'f') * shade[..., None]
    g[..., 0] *= 1 + 0.08 * vnoise(H, W, 300, 300)
    wear = sum(np.exp(-(((X - gx) / 3.0) ** 2 + (Y / 5.0) ** 2)) for gx in (-(hx - 3.0), hx - 3.0))
    wear = (0.14 * wear * (0.55 + 0.45 * np.clip(vnoise(H, W, 36, 36) + 0.5, 0, 1)))[..., None]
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

# the floor picture: the grass out to the boards, the dark concrete walk
# from there to the black wall
H, W = 1146, 1600
X = (FX0 + (np.arange(W, dtype='f') + 0.5) / W * (FX1 - FX0))[None, :]
Y = (FY0 + (np.arange(H, dtype='f') + 0.5) / H * (FY1 - FY0))[:, None]
X, Y = np.broadcast_to(X, (H, W)), np.broadcast_to(Y, (H, W))
alb = np.empty((H, W, 3), 'f')
alb[:] = (0.13, 0.13, 0.135)
alb *= (1 + 0.05 * rng.normal(0, 1, (H, W)).astype('f') + 0.05 * vnoise(H, W, 30, 30))[..., None]
alb = np.where(((np.abs(X) < BOARD_X + 0.4) & (np.abs(Y) < BOARD_Y + 0.4))[..., None], grass_albedo(X, Y, H, W), alb)
floor_img = finish('ar_floor', alb, floor_light, H, W)
del alb, X, Y
floor.data.materials.clear(); floor.data.materials.append(image_material('M_Floor', floor_img, 0.9))

skip = ('Pitch_Lines', 'StadiumGoals', 'Ground_Far', 'Buildings', 'Trees_', 'ScreenFace_', 'Scoreboard_', 'Banners', 'Railway_Far', 'RoofLid')
export = [o for o in sc.objects if o.type == 'MESH' and not o.name.startswith(skip)]
for o in export + HANG + SCREEN_FACES + [goals, far_ground, buildings, far_trees, far_rail, ROOF_LID]:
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
target.name = 'DeKuip'
select_only(HANG, HANG[0])
bpy.ops.object.join()
hang = HANG[0]
hang.name = 'StadiumHang'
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


ROOF_LID.hide_render = True                               # the light comes in through the extension
bake_light(target, fill=0.30)
ROOF_LID.hide_render = False
lc_ = ROOF_LID.data.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER')
lc_.data.foreach_set('color', [0.40, 0.40, 0.40, 1.0] * len(lc_.data))
ROOF_LID.data.color_attributes.active_color = lc_
ROOF_LID.data.color_attributes.render_color_index = ROOF_LID.data.color_attributes.find('Col')
bake_light(hang, 32, fill=0.30)
bake_light(backdrop, 32)
gc = goals.data.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER')
gc.data.foreach_set('color', [0.45, 0.45, 0.45, 1.0] * len(gc.data))
goals.data.color_attributes.active_color = gc
goals.data.color_attributes.render_color_index = goals.data.color_attributes.find('Col')

objs = [target, goals, screens, hang, backdrop, ROOF_LID]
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


