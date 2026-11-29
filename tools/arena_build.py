# Builds the Johan Cruijff ArenA (Amsterdam Zuidoost) from nothing and exports
# it for the game, the way the Philips Stadion and El Campín are built; on a
# summer afternoon with the roof closed, the sun through its clear panels on
# the pitch, the stands under the fixed roof in its shade.
#   blender -b --factory-startup --python tools/arena_build.py -- <out.blend> <out.glb> <texture dir> [quick [shot ...]]
#   quick: no light bakes and no export, only preview renders into <texture dir>
# The pictures it needs come from tools/arena_assets.py, the plan from
# tools/arena_osm.py.
#
# The facts and the plan (the photos on Wikimedia Commons 2017-2023, the
# ArenA's own facts): opened on 14 August 1996, 55.865 places, 76 skyboxes,
# the second ring at 37 degrees, the highest point 78 m; built on a deck over
# the parking garage, the Burgemeester Stramanweg passing under the halfway
# line; the roof of two clear panels sliding along the pitch between two white
# arches on the long sides, from four pairs of towers with round caps.
#   - the plan is OpenStreetMap's (relation 1458682, way 57853514 the pitch,
#     57853253 the stadium's outline; data © OpenStreetMap contributors,
#     ODbL), turned 29.2 degrees so the pitch lies on the axes: x towards the
#     north end (the stair tower with Johan Cruijff's portrait), y towards the
#     main stand (west, the dugouts, the match camera's side), so the east
#     stand with AJAX in its seats is the far side in the game
#   - inside, as on the photos of 2023: a rectangle with rounded corners, the
#     first ring of 26 rows behind a black wall, the skyboxes behind dark
#     glass, the red band with AMSTERDAMSCHE FOOTBALL CLUB AJAX SINDS 18 MAART
#     1900 on the front of the second ring, 26 steep rows over it; red seats,
#     AJAX in white in the far side's first ring, the XXX of Amsterdam in black
#     strips at the ends of its second ring (the photos of 2025: no head any
#     more); the vomitories on the stairways, high in the first ring and low
#     in the second, under hoods with their red numbers; in the main stand the
#     players' tunnel under its red JOHAN CRUIJFF ARENA board, either side of
#     it the benches: four steps of red racing seats from the grass up to the
#     stand (the photos 19, 20); the away section: sections 416 and 417, the
#     two middle sections of the second ring in the north-east corner by gate
#     K (the club's seating plan), clear partitions up its two stairways, no net
#   - the roof: dark over the stands with its grey trusses and a row of
#     floodlights, the opening of 120 x 74 m closed by two clear panels on
#     white trusses, a deep cream-white truss round its edge with the
#     championship banners hanging in a row on every side, the two screens
#     under the middle of the ends' rows
#     (game.screen.js, style 'arena'); two white lattice arches across the
#     stadium at the opening's ends, on pairs of round columns with flat round
#     caps at the corners; outside the grey rim with red stripes over a
#     slatted underside on raked concrete legs
#   - outside, as on the photos of 2018: the white upper concourse bulging out
#     with red stripes and yellow squares, dark glass under it, round mesh
#     stair towers at the corners, the end towers with nine round windows, and
#     the portrait over JOHAN CRUIJFF ARENA on both end towers (NOORD B, ZUID
#     H: the photos 21, 24), the glass escalator tubes beside them, the white
#     tents; the deck round it over the garage, the road going under; the
#     ArenA Boulevard, the Ziggo Dome, the railway on its viaduct
# No sponsors: the boards carry the club's, the stadium's and the city's words.
#
# The helpers, the goals and the export are those of tools/philips_build.py;
# units are metres, the pitch at z 0.
import bpy, bmesh, json, math, os, random, sys, time
import numpy as np
from mathutils import Vector, Matrix

ARGS = sys.argv[sys.argv.index('--') + 1:]
OUT_BLEND, OUT_GLB, TEX_DIR = ARGS[:3]
QUICK = 'quick' in ARGS[3:]
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, 'arena')
ROOT = os.path.dirname(HERE)
os.makedirs(TEX_DIR, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
D = bpy.data
sc = bpy.context.scene
for name in ('01_Pitch', '02_Bowl', '03_Seats', '04_Roof', '05_Outside', '06_Backdrop'):
    c = D.collections.new(name)
    sc.collection.children.link(c)

# ---------------------------------------------------------------- dimensions (metres)
PW, PL = 105.0, 68.0
LINE = 0.12
UPV = Vector((0, 0, 1))
SEAT_W, AISLE_W = 0.5, 1.1
GAIN = 2.0                                   # the game draws the model unlit at this gain (catalog: look.gain)
OSM = json.load(open(os.path.join(ASSETS, 'osm.json')))
_ring = lambda p: p[:-1] if p[0] == p[-1] else p
OUTLINE = _ring(OSM['ways']['stadium_outer'])
XF, YF, RC = 67.0, 43.0, 19.5                # the front of the first ring: 14.5 m behind the goal lines (the seating plan, 26.png), along the sides, its corners
N_LONG, N_END, N_CORN = 10, 6, 6             # pieces: a long side, an end, a corner; a stairway every second node:
                                             # sections of 17 m on the sides (the halfway line in one's middle, as on
                                             # the photos: the stairs between A|J and A|X), 15.7 m at the ends
FRONT_Z = 1.3
LOW_ROWS = [(0.0, 1.2, FRONT_Z, 'walk')]
LOW_ROWS += [(1.2 + 0.8 * k, 2.0 + 0.8 * k, 1.7 + 0.42 * k, 'seat') for k in range(26)]
LOW_ROWS += [(22.0, 22.6, 12.65, 'walk')]
SKY_D, SKY_Z0, SKY_Z1 = 22.6, 12.65, 15.1    # the skyboxes' glass under the second ring
BAND_D, BAND_Z0, BAND_Z1 = 22.2, 15.25, 16.45  # the red band on the front of the second ring
UP_ROWS = [(22.6 + 0.78 * k, 23.38 + 0.78 * k, 16.9 + 0.59 * k, 'seat') for k in range(26)]
UP_ROWS += [(42.88, 44.0, 32.05, 'walk')]
BACK_D, TOP_Z = 44.0, 32.05
CEIL_Z0, CEIL_Z1 = 34.5, 44.0                # the roof's underside: over the back of the second ring, at the opening
CONC_D = 46.0                                # the outside wall of the concourses
RIM_D, RIM_Z0, RIM_Z1 = 56.0, 35.0, 38.0     # the rim round the outside
HAT_Z = 18.5                                 # where the rim's slatted underside meets the concourse
ROOF_TOP_OPEN = 49.0                         # the roof's top at the opening's edge
# the opening (Wikipedia, the old research: two panels of 37 x 120 m): 120 m
# along the pitch, 74 m across; the panels slide sideways over the long
# sides, on the two white arches that span the stadium's width at the ends
# of the opening (the aerial photos 7 and 14: the arches cross the roof)
OPEN_X, OPEN_Y = 55.0, 37.0
ARCH_X, ARCH_Y = 56.5, 107.0                 # the arches' line (over the opening's ends) and the half span to their feet
ARCH_Z0, ARCH_Z1 = 50.0, 69.6                # at the feet's caps, at the top (78 m over the street)
SCR_W, SCR_H = 19.5, 10.3                    # the two screens of 2024, nearly twice the old ones (ajax.nl; game.screen.js 'arena', drawn 1024 x 541)
DECK_Z, STREET_Z = -0.5, -8.4                # the deck round the stadium, the street under it
# the sun: a June afternoon in the south-west, 60 degrees up
SUN_AZ, SUN_EL = math.radians(140.0), math.radians(60.0)     # from the plan's x, towards y
TO_SUN = Vector((math.cos(SUN_AZ) * math.cos(SUN_EL), math.sin(SUN_AZ) * math.cos(SUN_EL), math.sin(SUN_EL))).normalized()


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
    # a picture from tools/arena as floats, row 0 at the top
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
# and back. Two pieces a section on the straights, three on the corners.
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


def to_opening(p):
    # where the line from the middle through p meets the edge of the opening
    s = min(OPEN_X / max(abs(p.x), 1e-6), OPEN_Y / max(abs(p.y), 1e-6))
    return Vector((p.x * s, p.y * s, 0))


def opening_point(i, u):
    # the point of the opening's edge the roof over node i + u runs in to:
    # straight in from the straights; round a corner, along the long edge to
    # the opening's corner in its first half, then along the end's edge
    side, k, n = INFO[i % NP]
    p_ = P(i, u, 0.0)
    if side in ('E', 'W'):
        return Vector((p_.x, math.copysign(OPEN_Y, p_.y), 0))
    if side in ('N', 'S'):
        return Vector((math.copysign(OPEN_X, p_.x), p_.y, 0))
    t = (k + u) / n
    sx, sy = math.copysign(1, p_.x), math.copysign(1, p_.y)
    a_long, a_end = Vector((sx * HX, sy * OPEN_Y, 0)), Vector((sx * OPEN_X, sy * HY, 0))
    corner = Vector((sx * OPEN_X, sy * OPEN_Y, 0))
    first, second = (a_long, a_end) if side in ('cNE', 'cSW') else (a_end, a_long)
    return first.lerp(corner, t / 0.5) if t <= 0.5 else corner.lerp(second, (t - 0.5) / 0.5)


def on_long_edge(i, u):
    # the roof over node i + u runs in to the opening's long edge (the clear roof over the long sides)
    side, k, n = INFO[i % NP]
    if side in ('E', 'W'):
        return True
    if side in ('N', 'S'):
        return False
    t = (k + u) / n
    return (t < 0.5) == (side in ('cNE', 'cSW'))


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
SEATS = [(0.66, 0.034, 0.036), (0.60, 0.030, 0.034), (0.82, 0.82, 0.80), (0.48, 0.020, 0.026), (0.022, 0.022, 0.025), (0.62, 0.03, 0.035)]
RED, RED2, WHITE_S, BIZ, BLACK_S, DUG = range(6)
seat_cols = [image_material('M_Seat%d' % i, painted('ar_seat%d' % i, seat_tile(c)), 0.6) for i, c in enumerate(SEATS)]
concrete = principled('M_Concrete', (0.36, 0.355, 0.345), 0.9)
concrete_dark = principled('M_ConcreteDark', (0.24, 0.235, 0.23), 0.9)
concrete_light = principled('M_ConcreteLight', (0.56, 0.555, 0.54), 0.85)
black_wall = principled('M_BlackWall', (0.025, 0.025, 0.028), 0.8)
hood_grey = principled('M_Hood', (0.20, 0.205, 0.21), 0.7)              # the vomitories' hoods
cruijff_red = image_material('M_TunnelSign', load_asset('cruijff_sign.png'), 0.6)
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
banner_tex = image_material('M_Banners', load_asset('banners.png'), 0.9)
concourse = image_material('M_Concourse', painted('ar_concourse', concourse_tex()), 0.6)
boards_mat = image_material('M_Boards', load_asset('boards.png'), 0.6)
ground_mat = image_material('M_Ground', load_asset('ground.png'), 0.95)
portrait_mat = image_material('M_Portrait', load_asset('portrait.png'), 0.7)
band_mats = {s: image_material('M_Band' + s, load_asset('band_%s.png' % s), 0.6) for s in 'ESNW'}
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

FLOOR_Z = -0.05
FX0, FX1, FY0, FY1 = -XF - 1.0, XF + 1.0, -YF - 1.0, YF + 1.0
bm = bmesh.new()
uv = bm.loops.layers.uv.new('UVMap')
f = bm.faces.new([bm.verts.new((x, y, FLOOR_Z)) for x, y in ((FX0, FY0), (FX1, FY0), (FX1, FY1), (FX0, FY1))])
for l, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
    l[uv].uv = c
floor = new_obj('Floor', bm, '01_Pitch', [principled('M_FloorBase', (0.30, 0.30, 0.29), 0.9)])


# ================================================================ the stands
# red seats; AJAX in white in the far side's (east) first ring, read from the
# main stand (the viewer's left is +x); the XXX of Amsterdam in strips of
# black seats with white crosses near both ends of its second ring
_mask = lambda n: asset_pixels(n)[..., 0] > 0.5
M_AJAX, M_XXX = _mask('ajax.png'), _mask('xxx.png')
PICTURES = {
    # (side, tier): [(mask, top row, x of its left edge as read, seat step, the colour off the mask or None)]
    ('E', 'low'): [(M_AJAX, 21, 19.75, SEAT_W, None)],
    ('E', 'up'): [(M_XXX, 24, 36.0 + 1.25, SEAT_W, BLACK_S), (M_XXX, 24, -36.0 + 1.25, SEAT_W, BLACK_S)],
}


def picture_at(side, tier, row, p):
    for m, top, x_left, step, bg in PICTURES.get((side, tier), ()):
        r = top - row
        if not 0 <= r < m.shape[0]:
            continue
        c = int(math.floor((x_left - p.x) / step))
        if 0 <= c < m.shape[1]:
            return WHITE_S if m[r, c] else bg
    return None


def tunnel_at(side, tier, row, p):
    # the players' tunnel through the main stand's first rows, on the halfway line
    return side == 'W' and tier == 'low' and row <= 5 and abs(p.x) < 2.6


def bench_at(side, tier, row, p):
    # the benches are built on their own in front of the main stand (below)
    return False


def seat_colour(i, tier, row, p, h):
    c = picture_at(side_of(i), tier, row, p)
    if c is not None:
        return c
    if side_of(i) == 'W' and tier == 'low' and 16 <= row <= 25 and abs(p.x) < 25.5:
        return BIZ                                            # the business seats over the benches
    return RED if h % 7 else RED2


# the vomitories: on every stairway, high in the first ring and low in the
# second, a dark mouth under a grey hood with a red number board; the rows
# they cut, from the first one up to the one that clears the hood
MW = 1.45                                    # half the mouth's width along the stand
MOUTH_FIRST = {'low': 17, 'up': 3}
MOUTH_H = 2.3


def mouth_spec(rows, tier):
    seat = [r for r in rows if r[3] == 'seat']
    r0 = MOUTH_FIRST[tier]
    zf = seat[r0 - 1][2]
    cut = [k for k in range(r0, len(seat)) if seat[k][2] < zf + MOUTH_H + 0.35]
    return cut, zf, seat[r0][0], seat[cut[-1]][1]


def near_aisle(i, u, L):
    # how far a point at u along piece i lies from the nearest stairway
    best = 1e9
    if is_aisle(i):
        best = u * L
    if is_aisle(i + 1):
        best = min(best, (1 - u) * L)
    return best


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
            for s in range(n):
                t0, t1 = s / n, (s + 1) / n
                um = (t0 + t1) / 2
                if in_mouth and near_aisle(i, um, L) < MW:
                    continue
                pm = A0.lerp(A1, um)
                if kind == 'seat' and tunnel_at(side_of(i), tier, row_no, pm):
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
            if not in_mouth:
                for u0, u1 in ([(0.0, cut0 / L)] if cut0 else []) + ([(1 - cut1 / L, 1.0)] if cut1 else []):
                    f0, f1, g0, g1 = A0.lerp(A1, u0), A0.lerp(A1, u1), B0.lerp(B1, u0), B0.lerp(B1, u1)
                    if tunnel_at(side_of(i), tier, row_no, (f0 + f1) / 2):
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
                if in_mouth and near_aisle(i, u, L) < MW:
                    continue
                if tunnel_at(side_of(i), tier, row_no, pm):
                    continue
                us = [c0 + pad + qq * SEAT_W / L for qq in (q, q + 1)]
                pa = [A0.lerp(A1, uu) + Vector((0, 0, z)) for uu in us]
                pb = [B0.lerp(B1, uu) + Vector((0, 0, z)) for uu in us]
                if bench_at(side_of(i), tier, row_no, pm):
                    seat_geo(seats, pa, pb, back, DUG, q, q + 1, cush=0.48, top=1.22, fwd=0.22)
                else:
                    h = (row_no * 73856093) ^ (i * 19349663) ^ ((q // 4) * 83492791)
                    seat_geo(seats, pa, pb, back, seat_colour(i, tier, row_no, pm, h), q, q + 1)
                count += 1
    # the mouths at every stairway
    zt, zh = zf + MOUTH_H, zf + MOUTH_H + 0.35
    for j in range(NP):
        if not is_aisle(j):
            continue
        out = NODES[j][1]
        A_l, A_r, B_l, B_r = along(j, -MW, d_a), along(j, MW, d_a), along(j, -MW, d_b), along(j, MW, d_b)
        Q = lambda p_, z_: (p_.x, p_.y, z_)
        face(mouths, [Q(A_l, zf), Q(A_r, zf), Q(B_r, zf), Q(B_l, zf)], UPV, 0)                    # the floor
        face(mouths, [Q(B_l, zf), Q(B_r, zf), Q(B_r, zh), Q(B_l, zh)], -out, 0)                   # the back, dark
        face(mouths, [Q(A_l, zt), Q(A_r, zt), Q(B_r, zt), Q(B_l, zt)], -UPV, 0)                   # the ceiling
        for pa_, pb_, sgn in ((A_l, B_l, -1), (A_r, B_r, 1)):
            tg = (A_r - A_l).normalized() * sgn
            face(mouths, [Q(pa_, zf), Q(pb_, zf), Q(pb_, zh), Q(pa_, zh)], -tg, 0)                # inside
            o_ = tg * 0.18
            face(mouths, [Q(pa_ + o_, zf), Q(pb_ + o_, zf), Q(pb_ + o_, zh), Q(pa_ + o_, zh)], tg, 1)   # the hood's side
            face(mouths, [Q(pa_, zh), Q(pb_, zh), Q(pb_ + o_, zh), Q(pa_ + o_, zh)], UPV, 1)
        face(mouths, [Q(A_l, zh), Q(A_r, zh), Q(B_r, zh), Q(B_l, zh)], UPV, 1)                    # the hood's top
        fa, fb = A_l - out * 0.03, A_r - out * 0.03
        face(mouths, [Q(fa, zt), Q(fb, zt), Q(fb, zh), Q(fa, zh)], -out, 1)                       # its front
        ca, cb = A_l.lerp(A_r, 0.25) - out * 0.05, A_l.lerp(A_r, 0.75) - out * 0.05
        face(mouths, [Q(ca, zt + 0.04), Q(cb, zt + 0.04), Q(cb, zh - 0.04), Q(ca, zh - 0.04)], -out, 2)   # the red number board
    new_obj('Bowl_' + name, steps, '02_Bowl', [concrete, concrete_dark])
    new_obj('Seats_' + name, seats, '03_Seats', seat_cols)
    new_obj('Stairs_' + name, stairs, '02_Bowl', [stair_grey])
    new_obj('Mouths_' + name, mouths, '02_Bowl', [portal, hood_grey, red_sign])
    SEAT_COUNT[name] = count


t0 = time.time()
build_tier('Lower', LOW_ROWS, 'low', FRONT_Z)
build_tier('Upper', UP_ROWS, 'up', SKY_Z1)
print('STANDS %.0fs, seats %s, %d' % (time.time() - t0, SEAT_COUNT, sum(SEAT_COUNT.values())))

# the fronts: the black wall round the pitch (open for the tunnel); the
# skyboxes' glass, their ceiling and their dark rooms; the red band and the
# rail of the second ring; the back wall up into the roof
bm = bmesh.new()
for i in range(NP):
    a_, b_ = P(i, 0, 0.0), P(i, 1, 0.0)
    out = (NODES[i][1] + NODES[i + 1][1]).normalized()
    if side_of(i) == 'W' and min(abs(a_.x), abs(b_.x)) < 2.6 <= max(abs(a_.x), abs(b_.x)) or (side_of(i) == 'W' and abs(a_.x) < 2.6 and abs(b_.x) < 2.6):
        for xa, xb in ((max(a_.x, b_.x), 2.6), (-2.6, min(a_.x, b_.x))):
            if xa > xb:
                face(bm, [(xa, a_.y, 0.0), (xb, a_.y, 0.0), (xb, a_.y, FRONT_Z), (xa, a_.y, FRONT_Z)], -out, 0)
        continue
    face(bm, [(a_.x, a_.y, 0.0), (b_.x, b_.y, 0.0), (b_.x, b_.y, FRONT_Z), (a_.x, a_.y, FRONT_Z)], -out, 0)
ring(bm, SKY_D, SKY_Z0, SKY_D, SKY_Z1, 1, want='in', u_len=6.0)
ring(bm, SKY_D, SKY_Z1 - 0.05, SKY_D + 4.5, SKY_Z1 - 0.05, 2, want='down')
ring(bm, SKY_D + 4.5, SKY_Z0, SKY_D + 4.5, SKY_Z1, 2, want='in')
ring(bm, BAND_D, BAND_Z1, BAND_D, BAND_Z1 + 0.45, 4, want='in')
ring(bm, BAND_D, BAND_Z1 + 0.45, UP_ROWS[0][0], BAND_Z1 + 0.45, 3, want='up')
ring(bm, BAND_D, BAND_Z0, SKY_D, BAND_Z0, 0, want='down')
ring(bm, BACK_D, TOP_Z, BACK_D, CEIL_Z0 + 0.4, 3, want='in', zstep=1.5)
for i in range(NP):
    if is_aisle(i):
        out = NODES[i][1]
        tg = Vector((-out.y, out.x, 0))
        a_, b_ = P(i, 0, SKY_D), P(i, 0, SKY_D + 4.5)
        box(bm, (a_ + b_) / 2, out, 2.25, tg, 0.1, SKY_Z0, SKY_Z1, 3)
new_obj('Fronts', bm, '02_Bowl', [black_wall, glazing, portal, concrete_light, steel_dark])
# the rail along the second ring's front
bm = bmesh.new()
for i in range(NP):
    a_, b_ = P(i, 0, BAND_D + 0.15), P(i, 1, BAND_D + 0.15)
    tube(bm, Vector((a_.x, a_.y, BAND_Z1 + 1.15)), Vector((b_.x, b_.y, BAND_Z1 + 1.15)), 0.035, 0, 6, step=4.0)
    for t_ in (0.0, 0.5):
        p_ = a_.lerp(b_, t_)
        tube(bm, Vector((p_.x, p_.y, BAND_Z1 + 0.45)), Vector((p_.x, p_.y, BAND_Z1 + 1.15)), 0.025, 0, 4)
new_obj('Band_Rail', bm, '02_Bowl', [galv])
# the band: a picture a side, read from the pitch (against the path), over
# the side's straight and half of each corner
bm = bmesh.new()
cumb = cumlen(BAND_D)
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
        p0, p1 = P(i, 0, BAND_D), P(i, 1, BAND_D)
        out = (NODES[i][1] + NODES[i + 1][1]).normalized()
        face(bm, [(p0.x, p0.y, BAND_Z0), (p1.x, p1.y, BAND_Z0), (p1.x, p1.y, BAND_Z1), (p0.x, p0.y, BAND_Z1)], -out, si, [(ua, 0), (ub, 0), (ub, 1), (ua, 1)])
new_obj('Band', bm, '02_Bowl', [band_mats['E'], band_mats['N'], band_mats['W'], band_mats['S']])

# the F-side (sections 125-129, the south end behind the goal, the seating
# plan 27.png): its banner along the front of the first ring, from the
# middle of one corner to the middle of the other (26.png; tools/arena/fside.png)
FS_D, FS_Z0, FS_Z1 = -0.12, 0.15, 2.75
bm = bmesh.new()
cumf = cumlen(FS_D)
j0, j1 = SIDE_RANGE['cSW'][0] + N_CORN // 2, SIDE_RANGE['cSE'][0] + N_CORN // 2
s0_, s1_ = cumf[j0], cumf[j1]
for i in range(j0, j1):
    p0, p1 = P(i, 0, FS_D), P(i, 1, FS_D)
    out = (NODES[i][1] + NODES[i + 1][1]).normalized()
    ua, ub = 1 - (cumf[i] - s0_) / (s1_ - s0_), 1 - (cumf[i + 1] - s0_) / (s1_ - s0_)     # read from the pitch: the path runs right to left
    face(bm, [(p0.x, p0.y, FS_Z0), (p1.x, p1.y, FS_Z0), (p1.x, p1.y, FS_Z1), (p0.x, p0.y, FS_Z1)], -out, 0, [(ua, 0), (ub, 0), (ub, 1), (ua, 1)])
    face(bm, [(p0.x, p0.y, FS_Z1), (p1.x, p1.y, FS_Z1), (p1.x, p1.y, FS_Z1 + 0.06), (p0.x, p0.y, FS_Z1 + 0.06)], -out, 1)
new_obj('FSide_Banner', bm, '02_Bowl', [image_material('M_FSide', load_asset('fside.png'), 0.8), steel_dark])

# the away section: sections 416 and 417 of the second ring, the two middle
# sections of the north-east corner by gate K (the club's seating plan, where
# they are left blank; fan guides: 1.500-1.600 places, its own entrance).
# No net (only once, at AZ's request in 2023) and no fence along its front:
# clear partitions up the two stairways that bound it, the rest as everywhere
AWAY = (SIDE_RANGE['cNE'][0] + 1, SIDE_RANGE['cNE'][0] + 5)       # from this stairway to that one
bm, gl = bmesh.new(), bmesh.new()
AW_H = 1.9
for j in AWAY:
    out = NODES[j][1]
    for k in range(len(UP_ROWS) - 1):
        d0, d1, z, _ = UP_ROWS[k]
        for sd in (-AISLE_W / 2, AISLE_W / 2):
            pa, pb = along(j, sd, d0), along(j, sd, d1)
            face(gl, [(pa.x, pa.y, z), (pb.x, pb.y, z), (pb.x, pb.y, z + AW_H), (pa.x, pa.y, z + AW_H)], Vector((-out.y, out.x, 0)), 0,
                 [(0, 0), (1, 0), (1, 1), (0, 1)])
            tube(bm, Vector((pa.x, pa.y, z + AW_H)), Vector((pb.x, pb.y, z + AW_H)), 0.035, 0, 5)
            if k % 3 == 0:
                tube(bm, Vector((pa.x, pa.y, z)), Vector((pa.x, pa.y, z + AW_H)), 0.035, 0, 5)
# along its front over the band: a glass screen in a steel frame, posts every
# 2.5 m, a top rail, a mid rail (28.png)
FR_D, FR_Z0, FR_H = BAND_D + 0.25, BAND_Z1 + 0.45, 2.2
cuma = cumlen(FR_D)
for j in range(AWAY[0], AWAY[1]):
    a_, b_ = P(j, 0, FR_D), P(j, 1, FR_D)
    out = (NODES[j][1] + NODES[j + 1][1]).normalized()
    face(gl, [(a_.x, a_.y, FR_Z0), (b_.x, b_.y, FR_Z0), (b_.x, b_.y, FR_Z0 + FR_H), (a_.x, a_.y, FR_Z0 + FR_H)], -out, 0, [(0, 0), (1, 0), (1, 1), (0, 1)])
    for zz in (FR_Z0 + 0.05, FR_Z0 + 1.1, FR_Z0 + FR_H):
        tube(bm, Vector((a_.x, a_.y, zz)), Vector((b_.x, b_.y, zz)), 0.05, 0, 6, step=4.0)
    L = (b_ - a_).length
    for k in range(max(1, int(L / 2.5))):
        q_ = a_.lerp(b_, k / max(1, int(L / 2.5)))
        tube(bm, Vector((q_.x, q_.y, FR_Z0)), Vector((q_.x, q_.y, FR_Z0 + FR_H)), 0.06, 0, 6)
q_ = P(AWAY[1], 0, FR_D)
tube(bm, Vector((q_.x, q_.y, FR_Z0)), Vector((q_.x, q_.y, FR_Z0 + FR_H)), 0.06, 0, 6)
new_obj('Away_Frames', bm, '02_Bowl', [steel_grey])
new_obj('Away_Glass', gl, '02_Bowl', [clear_glass])

# the players' tunnel: a dark mouth in the black wall on the halfway line, its
# white sides, the red JOHAN CRUIJFF ARENA board over it (the photo from the bench)
bm = bmesh.new()
y0, y1 = YF, YF + LOW_ROWS[7][0]
face(bm, [(-2.6, y0, 0.0), (2.6, y0, 0.0), (2.6, y1, 0.0), (-2.6, y1, 0.0)], UPV, 1)
face(bm, [(-2.6, y1, 0.0), (2.6, y1, 0.0), (2.6, y1, 3.2), (-2.6, y1, 3.2)], Vector((0, -1, 0)), 0)
face(bm, [(-2.6, y0, 2.7), (2.6, y0, 2.7), (2.6, y1, 2.7), (-2.6, y1, 2.7)], -UPV, 0)
for sx in (-1, 1):
    face(bm, [(sx * 2.6, y0, 0.0), (sx * 2.6, y1, 0.0), (sx * 2.6, y1, 4.6), (sx * 2.6, y0, 4.6)], Vector((-sx, 0, 0)), 2)
face(bm, [(-2.6, y0, 2.7), (2.6, y0, 2.7), (2.6, y1, 4.6), (-2.6, y1, 4.6)], Vector((0, -1, 1)), 2)
yb = YF - 0.08
face(bm, [(-4.6, yb, 2.75), (4.6, yb, 2.75), (4.6, yb, 5.45), (-4.6, yb, 5.45)], Vector((0, -1, 0)), 3, [(0, 0), (1, 0), (1, 1), (0, 1)])   # read from the pitch: its left at -x
for sx in (-1, 1):
    face(bm, [(sx * 4.6, yb, 2.75), (sx * 4.6, yb + 1.6, 2.75), (sx * 4.6, yb + 1.6, 5.45), (sx * 4.6, yb, 5.45)], Vector((sx, 0, 0)), 4)
new_obj('Tunnel', bm, '02_Bowl', [portal, concrete_dark, white_paint, cruijff_red, red_sign])

# the benches, as on the photos from the pitch (19, 20): either side of the
# tunnel a block of four steps from the grass up to the main stand's front,
# grey with yellow nosings, on each step a row of big red racing seats with
# a white badge on the headrest; glass screens at both ends of each block
def race_seat(bm, c, fwd, side):
    # c: the floor under the seat's middle; fwd towards the pitch
    up = UPV
    obox(bm, c + up * 0.18 + fwd * 0.02, fwd, side, up, 0.22, 0.22, 0.18, 3)               # the base
    obox(bm, c + up * 0.44 + fwd * 0.05, fwd, side, up, 0.27, 0.27, 0.07, 0)               # the cushion
    for e in (-1, 1):
        obox(bm, c + up * 0.55 + fwd * 0.05 + side * e * 0.27, fwd, side, up, 0.27, 0.04, 0.14, 0)   # the bolsters
    bk = c - fwd * 0.27 + up * 0.92
    obox(bm, bk, fwd, side, up, 0.07, 0.29, 0.46, 0)                                       # the back
    for e in (-1, 1):
        obox(bm, bk + fwd * 0.08 + side * e * 0.27, fwd, side, up, 0.07, 0.04, 0.38, 0)
    hc = bk + fwd * 0.075 + up * 0.28
    face(bm, [hc - side * 0.1 - up * 0.07, hc + side * 0.1 - up * 0.07, hc + side * 0.1 + up * 0.07, hc - side * 0.1 + up * 0.07], fwd, 1)


bm, gl = bmesh.new(), bmesh.new()
B_D, B_RISE, B_N = 0.86, 0.36, 4
B_Y0 = YF - B_N * B_D                        # from just behind the boards to the stand's front
yellow = principled('M_Nosing', (0.80, 0.62, 0.02), 0.6)
for sx in (-1, 1):
    x0_, x1_ = sorted((sx * 3.0, sx * 14.0))
    for k in range(B_N):
        ya, yb = B_Y0 + k * B_D, B_Y0 + (k + 1) * B_D
        z_ = 0.18 + k * B_RISE
        abox(bm, x0_, x1_, ya, YF if k == B_N - 1 else yb, 0.0, z_, 2, top=True)
        face(bm, [(x0_, ya - 0.01, z_ - 0.06), (x1_, ya - 0.01, z_ - 0.06), (x1_, ya - 0.01, z_), (x0_, ya - 0.01, z_)], Vector((0, -1, 0)), 4)
        n_s = int((x1_ - x0_ - 0.4) / 0.7)
        for q in range(n_s):
            x_ = x0_ + 0.2 + 0.35 + q * 0.7
            race_seat(bm, Vector((x_, (ya + yb) / 2 + 0.06, z_)), Vector((0, -1, 0)), Vector((1, 0, 0)))
    for xg in (x0_, x1_):
        face(gl, [(xg, B_Y0, 0.0), (xg, YF, 0.0), (xg, YF, 2.6), (xg, B_Y0, 1.5)], Vector((1, 0, 0)), 0, [(0, 0), (1, 0), (1, 1), (0, 1)])
        tube(bm, Vector((xg, B_Y0, 1.5)), Vector((xg, YF, 2.6)), 0.03, 3, 5)
new_obj('Benches', bm, '03_Seats', [seat_cols[DUG], white_paint, concrete_dark, steel_dark, yellow])
new_obj('Bench_Glass', gl, '02_Bowl', [clear_glass])

# ================================================================ the roof
# as on the photos from inside (11, 13, 16, 18, 22) and from the air (7, 14):
# right round, over the back of the second ring, a dark opaque band, on top
# the solar panels and grey sheeting, underneath dark sheeting on a grey
# lattice with the floodlights; from its inner edge to the opening a
# translucent roof on a dense white steel lattice, a white truss along the
# band's edge; round the opening a deep cream-white truss with the banners;
# the opening (the two sliding panels, 2 x 37 x 110 m) closed by the clear
# panels on their own white trusses
roof_z = lambda t: RIM_Z1 + (ROOF_TOP_OPEN - RIM_Z1) * math.sin(t * math.pi / 2)
ceil_z = lambda t: CEIL_Z0 + (CEIL_Z1 - CEIL_Z0) * t ** 0.85
T_DARK = 0.30                                # the band's inner edge, from the back of the second ring to the opening
CLEAR_DZ = 2.2                               # the clear sheeting this much over the lattice's underside
clear_z = lambda t: ceil_z(t) + CLEAR_DZ
BAND_TOP = clear_z(T_DARK) + 1.4             # the dark band's top at its inner edge
top_z = lambda t: RIM_Z1 + (BAND_TOP - RIM_Z1) * math.sin(t * math.pi / 2)
top_bm, sol_bm, ceil_bm, fas, clr, lid = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
cum_r = cumlen(RIM_D)
for i in range(NP):
    for s in range(4):
        u0, u1 = s / 4, (s + 1) / 4
        R0, R1 = P(i, u0, RIM_D), P(i, u1, RIM_D)
        B0, B1 = P(i, u0, BACK_D), P(i, u1, BACK_D)
        O0, O1 = opening_point(i, u0), opening_point(i, u1)
        I0, I1 = B0.lerp(O0, T_DARK), B1.lerp(O1, T_DARK)
        # the top: from the rim to the band's inner edge, the outer half solar panels
        for k in range(6):
            ta, tb = k / 6, (k + 1) / 6
            pa0, pa1, pb0, pb1 = R0.lerp(I0, ta), R1.lerp(I1, ta), R0.lerp(I0, tb), R1.lerp(I1, tb)
            q = [(pa0.x, pa0.y, top_z(ta)), (pa1.x, pa1.y, top_z(ta)), (pb1.x, pb1.y, top_z(tb)), (pb0.x, pb0.y, top_z(tb))]
            if tb <= 0.67:
                ua = (cum_r[i] + (cum_r[i + 1] - cum_r[i]) * u0) / 4.0
                ub = (cum_r[i] + (cum_r[i + 1] - cum_r[i]) * u1) / 4.0
                face(sol_bm, q, UPV, 0, [(ua, ta * 4), (ub, ta * 4), (ub, tb * 4), (ua, tb * 4)])
            else:
                face(top_bm, q, UPV, 0, [(x / 8.0, y / 8.0) for x, y, _ in q])
        # underneath: dark from the back of the second ring to the band's edge
        for k in range(3):
            ta, tb = T_DARK * k / 3, T_DARK * (k + 1) / 3
            ca0, ca1, cb0, cb1 = B0.lerp(O0, ta), B1.lerp(O1, ta), B0.lerp(O0, tb), B1.lerp(O1, tb)
            q = [(ca0.x, ca0.y, ceil_z(ta)), (ca1.x, ca1.y, ceil_z(ta)), (cb1.x, cb1.y, ceil_z(tb)), (cb0.x, cb0.y, ceil_z(tb))]
            face(ceil_bm, q, -UPV, 0, [(x / 8.0, y / 8.0) for x, y, _ in q])
        # the band's inner face, dark, from the lattice's underside up to its top
        inw = (O0 + O1 - I0 - I1).normalized()
        face(fas, [(I0.x, I0.y, ceil_z(T_DARK)), (I1.x, I1.y, ceil_z(T_DARK)), (I1.x, I1.y, BAND_TOP), (I0.x, I0.y, BAND_TOP)], inw, 0)
        # the translucent roof from the band to the opening: seen from below
        # the sky through it, seen from above (the air, Stadion kiezen) its
        # grey sheets, as on the photos 7 and 14
        for k in range(6):
            ta, tb = T_DARK + (1 - T_DARK) * k / 6, T_DARK + (1 - T_DARK) * (k + 1) / 6
            ca0, ca1, cb0, cb1 = B0.lerp(O0, ta), B1.lerp(O1, ta), B0.lerp(O0, tb), B1.lerp(O1, tb)
            q = [(ca0.x, ca0.y, clear_z(ta)), (ca1.x, ca1.y, clear_z(ta)), (cb1.x, cb1.y, clear_z(tb)), (cb0.x, cb0.y, clear_z(tb))]
            face(clr, q, -UPV, 0, [(x / 6.0, y / 6.0) for x, y, _ in q])
            face(lid, [(x, y, z + 0.08) for x, y, z in q], UPV, 0, [(x / 6.0, y / 6.0) for x, y, _ in q])
new_obj('Roof_Top', top_bm, '04_Roof', [roof_top])
new_obj('Roof_Solar', sol_bm, '04_Roof', [solar])
new_obj('Roof_Ceiling', ceil_bm, '04_Roof', [ceiling])
new_obj('Roof_Band_Edge', fas, '04_Roof', [steel_dark])
ROOF_CLEAR = new_obj('Roof_Clear', clr, '04_Roof', [panel_mat])
bm = bmesh.new()
ring(bm, RIM_D, RIM_Z0, RIM_D, RIM_Z1, 0, want='out', u_len=14.0)
ring(bm, RIM_D, RIM_Z1, RIM_D - 2.0, RIM_Z1 + 0.05, 0, want='up')
ring(bm, CONC_D + 0.3, HAT_Z, RIM_D, RIM_Z0, 1, want='down', u_len=4.0, v=(0, math.hypot(RIM_D - CONC_D, RIM_Z0 - HAT_Z) / 4.0))
new_obj('Rim', bm, '05_Outside', [rim_mat, slats])


def warren(bm, tops, bots, r_c, r_w, mat):
    for chord in (tops, bots):
        for a_, b_ in zip(chord, chord[1:]):
            tube(bm, a_, b_, r_c, mat, 5, step=8.0)
    for k in range(len(tops) - 1):
        m_ = tops[k + 1] if k % 2 == 0 else tops[k]
        tube(bm, bots[k], m_, r_w, mat, 4, step=8.0)
        tube(bm, m_, bots[k + 1], r_w, mat, 4, step=8.0)


# under the dark band: a grey truss at every stairway, purlins along it
grey, white_l, lamps = bmesh.new(), bmesh.new(), bmesh.new()
for i in range(NP):
    if not is_aisle(i):
        continue
    B, O = P(i, 0, BACK_D - 0.3), opening_point(i, 0.0)
    ts = [T_DARK * k / 4 for k in range(5)]
    warren(grey, [Vector((*B.lerp(O, t_).xy, ceil_z(t_) - 0.15)) for t_ in ts],
           [Vector((*B.lerp(O, t_).xy, ceil_z(t_) - 2.0)) for t_ in ts], 0.15, 0.08, 0)
for t_ in (0.08, 0.2):
    for i in range(NP):
        p0, p1 = P(i, 0, BACK_D).lerp(opening_point(i, 0.0), t_), P(i, 1, BACK_D).lerp(opening_point(i, 1.0), t_)
        tube(grey, Vector((*p0.xy, ceil_z(t_) - 2.0)), Vector((*p1.xy, ceil_z(t_) - 2.0)), 0.1, 0, 5, step=6.0)
# under the translucent roof: a white truss at every stairway and a lighter
# rafter between, purlins every few metres, cross bracing: the dense white
# lattice of the photos
for i in range(NP):
    for u_, main in ((0.0, is_aisle(i)), (0.5, False)):
        B, O = P(i, u_, BACK_D - 0.3), (opening_point(i, 0.0) if u_ == 0.0 else opening_point(i, 0.5))
        ts = [T_DARK + (1 - T_DARK) * k / 8 for k in range(9)]
        tops = [Vector((*B.lerp(O, t_).xy, clear_z(t_) - 0.15)) for t_ in ts]
        if main:
            warren(white_l, tops, [Vector((*B.lerp(O, t_).xy, ceil_z(t_))) for t_ in ts], 0.16, 0.08, 0)
        else:
            for a_, b_ in zip(tops, tops[1:]):
                tube(white_l, a_, b_, 0.11, 0, 4, step=8.0)
for k in range(1, 8):
    t_ = T_DARK + (1 - T_DARK) * k / 8
    for i in range(NP):
        p0, p1 = P(i, 0, BACK_D - 0.3).lerp(opening_point(i, 0.0), t_), P(i, 1, BACK_D - 0.3).lerp(opening_point(i, 1.0), t_)
        tube(white_l, Vector((*p0.xy, clear_z(t_) - 0.2)), Vector((*p1.xy, clear_z(t_) - 0.2)), 0.07, 0, 4, step=8.0)
        if k % 2:
            t2 = T_DARK + (1 - T_DARK) * (k + 1) / 8
            q1 = P(i, 1, BACK_D - 0.3).lerp(opening_point(i, 1.0), t2)
            tube(white_l, Vector((*p0.xy, clear_z(t_) - 0.25)), Vector((*q1.xy, clear_z(t2) - 0.25)), 0.05, 0, 3, step=10.0)
# the white truss along the band's edge, the floodlight frames under it
for i in range(NP):
    p0, p1 = P(i, 0, BACK_D - 0.3).lerp(opening_point(i, 0.0), T_DARK), P(i, 1, BACK_D - 0.3).lerp(opening_point(i, 1.0), T_DARK)
    zt, zb = clear_z(T_DARK) - 0.1, ceil_z(T_DARK) - 1.4
    warren(white_l, [Vector((*p0.lerp(p1, f_).xy, zt)) for f_ in (0, 0.5, 1)], [Vector((*p0.lerp(p1, f_).xy, zb)) for f_ in (0, 0.5, 1)], 0.2, 0.1, 0)


def lamp_frame(c, to_c, n_c=6, n_r=2):
    side = Vector((-to_c.y, to_c.x, 0))
    fwd = (to_c * math.cos(math.radians(42)) - UPV * math.sin(math.radians(42))).normalized()
    upl = side.cross(fwd).normalized()
    if upl.z < 0:
        upl = -upl
    w_, h_ = n_c * 0.62, n_r * 0.62
    for e in (-1, 1):
        tube(lamps, c + side * e * w_ / 2 - upl * h_ / 2, c + side * e * w_ / 2 + upl * h_ / 2, 0.05, 0, 4)
        tube(lamps, c - side * w_ / 2 + upl * e * h_ / 2, c + side * w_ / 2 + upl * e * h_ / 2, 0.05, 0, 4)
    for r_ in range(n_r):
        for c_ in range(n_c):
            lc = c + side * (c_ - (n_c - 1) / 2) * 0.6 + upl * (r_ - (n_r - 1) / 2) * 0.6
            obox(lamps, lc, fwd, side, upl, 0.18, 0.26, 0.25, 0)
            cc = lc + fwd * 0.19
            face(lamps, [cc - side * 0.22 - upl * 0.21, cc + side * 0.22 - upl * 0.21, cc + side * 0.22 + upl * 0.21, cc - side * 0.22 + upl * 0.21], fwd, 1)


for i in range(NP):
    if not is_aisle(i + 1):
        continue
    out = (NODES[i][1] + NODES[i + 1][1]).normalized()
    p_ = P(i, 1.0, BACK_D - 0.3).lerp(opening_point(i, 1.0), T_DARK)
    c = Vector((p_.x, p_.y, ceil_z(T_DARK) - 2.4)) + out * 0.8
    tube(lamps, c + UPV * 0.4, Vector((c.x, c.y, ceil_z(T_DARK) - 1.4)), 0.05, 0, 4)
    lamp_frame(c, -out)
new_obj('Roof_Lattice_Dark', grey, '04_Roof', [steel_grey])
new_obj('Roof_Lattice', white_l, '04_Roof', [truss_white])

# the opening's edge: a deep cream-white truss right round it
corners = [Vector((OPEN_X, OPEN_Y, 0)), Vector((-OPEN_X, OPEN_Y, 0)), Vector((-OPEN_X, -OPEN_Y, 0)), Vector((OPEN_X, -OPEN_Y, 0))]
EDGE_TOP, EDGE_BOT = ROOF_TOP_OPEN - 0.3, CEIL_Z1 - 1.0
edge = bmesh.new()
for a_, b_ in zip(corners, corners[1:] + corners[:1]):
    L = (b_ - a_).length
    n = max(1, int(L / 4.2))
    for off in (0.0, 1.6):
        mid_ = a_ + b_                                     # outward from the opening: the truss is two trusses 1.6 m apart
        o_ = Vector((math.copysign(off, mid_.x) if abs(mid_.x) > 1 else 0, math.copysign(off, mid_.y) if abs(mid_.y) > 1 else 0, 0))
        warren(edge, [a_.lerp(b_, k / n) + o_ + Vector((0, 0, EDGE_TOP)) for k in range(n + 1)],
               [a_.lerp(b_, k / n) + o_ + Vector((0, 0, EDGE_BOT)) for k in range(n + 1)], 0.34, 0.17, 0)
    for k in range(0, n + 1, 2):
        p_ = a_.lerp(b_, k / n)
        o_ = Vector((math.copysign(1.6, (a_ + b_).x) if abs((a_ + b_).x) > 1 else 0, math.copysign(1.6, (a_ + b_).y) if abs((a_ + b_).y) > 1 else 0, 0))
        for z_ in (EDGE_TOP, EDGE_BOT):
            tube(edge, p_ + Vector((0, 0, z_)), p_ + o_ + Vector((0, 0, z_)), 0.12, 0, 4)
# the clear panels, closed, meeting on the long axis; under them white
# trusses along the pitch, purlins across, diagonals
PZ = ROOF_TOP_OPEN + 0.5
pan = bmesh.new()
NXP, NYP = 16, 8
for ix in range(NXP):
    for iy in range(NYP):
        xa, xb = -OPEN_X + 2 * OPEN_X * ix / NXP, -OPEN_X + 2 * OPEN_X * (ix + 1) / NXP
        ya, yb = -OPEN_Y + 2 * OPEN_Y * iy / NYP, -OPEN_Y + 2 * OPEN_Y * (iy + 1) / NYP
        uvq = [(xa / 6.0, ya / 6.0), (xb / 6.0, ya / 6.0), (xb / 6.0, yb / 6.0), (xa / 6.0, yb / 6.0)]
        face(pan, [(xa, ya, PZ), (xb, ya, PZ), (xb, yb, PZ), (xa, yb, PZ)], -UPV, 0, uvq)
        face(lid, [(xa, ya, PZ + 0.08), (xb, ya, PZ + 0.08), (xb, yb, PZ + 0.08), (xa, yb, PZ + 0.08)], UPV, 0, uvq)
xs_t = [-OPEN_X + k * 2 * OPEN_X / 16 for k in range(17)]
for y_ in [-OPEN_Y + 0.5] + [-OPEN_Y + 2 * OPEN_Y * k / 8 for k in range(1, 8)] + [OPEN_Y - 0.5]:
    big = abs(y_) < 0.1 or abs(abs(y_) - (OPEN_Y - 0.5)) < 0.1
    dz = 3.4 if big else 2.4
    warren(edge, [Vector((x_, y_, PZ - 0.25)) for x_ in xs_t], [Vector((x_, y_, PZ - dz)) for x_ in xs_t], 0.17 if big else 0.12, 0.07, 0)
for x_ in xs_t:
    tube(edge, Vector((x_, -OPEN_Y, PZ - 0.3)), Vector((x_, OPEN_Y, PZ - 0.3)), 0.1, 0, 5, step=8.0)
    tube(edge, Vector((x_, -OPEN_Y, PZ - 2.4)), Vector((x_, OPEN_Y, PZ - 2.4)), 0.08, 0, 4, step=8.0)
new_obj('Roof_Trusses', edge, '04_Roof', [truss_cream])
# the lid over the edge truss too, so the closed roof shows no slot from above
for x0_, x1_, y0_, y1_ in ((-OPEN_X - 3.5, OPEN_X + 3.5, OPEN_Y, OPEN_Y + 3.5), (-OPEN_X - 3.5, OPEN_X + 3.5, -OPEN_Y - 3.5, -OPEN_Y),
                           (OPEN_X, OPEN_X + 3.5, -OPEN_Y, OPEN_Y), (-OPEN_X - 3.5, -OPEN_X, -OPEN_Y, OPEN_Y)):
    q = [(x0_, y0_, PZ + 0.08), (x1_, y0_, PZ + 0.08), (x1_, y1_, PZ + 0.08), (x0_, y1_, PZ + 0.08)]
    face(lid, q, UPV, 0, [(x / 6.0, y / 6.0) for x, y, _ in q])
# and its skirt down to the clear roof, all round the edge truss
ring_c = [Vector((OPEN_X + 3.5, OPEN_Y + 3.5, 0)), Vector((-OPEN_X - 3.5, OPEN_Y + 3.5, 0)), Vector((-OPEN_X - 3.5, -OPEN_Y - 3.5, 0)), Vector((OPEN_X + 3.5, -OPEN_Y - 3.5, 0))]
for a_, b_ in zip(ring_c, ring_c[1:] + ring_c[:1]):
    q = [(a_.x, a_.y, clear_z(1.0) - 0.6), (b_.x, b_.y, clear_z(1.0) - 0.6), (b_.x, b_.y, PZ + 0.08), (a_.x, a_.y, PZ + 0.08)]
    face(lid, q, (a_ + b_) / 2, 0, [(0, 0), (1, 0), (1, 0.5), (0, 0.5)])
ROOF_PANELS = new_obj('Roof_Panels', pan, '04_Roof', [panel_mat])
ROOF_LID = new_obj('RoofLid', lid, '04_Roof', [lid_mat])
ROOF_LID.visible_shadow = False                           # the lid only shows from above: no shadow of its own

# ================================================================ the arches and their feet
# two white lattice arches across the stadium at the opening's ends, a
# triangle in section, on a pair of round columns with a flat round cap at
# each corner; hangers down to the opening's end trusses
bm = bmesh.new()
arch_z = lambda y: ARCH_Z0 + (ARCH_Z1 - ARCH_Z0) * (1 - (y / ARCH_Y) ** 2)
for sx in (-1, 1):
    NA = 36
    ys = [-ARCH_Y + 2 * ARCH_Y * k / NA for k in range(NA + 1)]
    chords = [[Vector((sx * ARCH_X + dx, y, arch_z(y) + dz)) for y in ys] for dx, dz in ((-2.6, 0.0), (2.6, 0.0), (0.0, 4.4))]
    for ch in chords:
        for a_, b_ in zip(ch, ch[1:]):
            tube(bm, a_, b_, 0.42, 0, 8)
    for k in range(NA):
        for c0, c1 in ((0, 2), (1, 2), (0, 1)):
            tube(bm, chords[c0][k], chords[c1][k + 1], 0.16, 0, 4, step=8.0)
            tube(bm, chords[c1][k], chords[c0][k + 1], 0.16, 0, 4, step=8.0)
    for y_ in ys:
        if abs(y_) < OPEN_Y + 1:
            for dx in (-2.6, 2.6):
                tube(bm, Vector((sx * ARCH_X + dx, y_, arch_z(y_))), Vector((sx * OPEN_X, y_, ROOF_TOP_OPEN + 0.6)), 0.08, 0, 3, step=20.0)
    for sy in (-1, 1):
        for dx in (-2.6, 2.6):
            base = Vector((sx * ARCH_X + dx, sy * ARCH_Y, STREET_Z))
            tube(bm, base, base + Vector((0, 0, ARCH_Z0 - STREET_Z)), 1.15, 1, 16, step=6.0)
            cap = base + Vector((0, 0, ARCH_Z0 - STREET_Z))
            tube(bm, cap - Vector((0, 0, 0.3)), cap + Vector((0, 0, 0.7)), 2.9, 1, 24)
        tube(bm, Vector((sx * ARCH_X - 2.6, sy * ARCH_Y, ARCH_Z0 - 4.0)), Vector((sx * ARCH_X + 2.6, sy * ARCH_Y, ARCH_Z0 - 4.0)), 0.5, 1, 8)
new_obj('Arches', bm, '05_Outside', [truss_white, white_paint])

# ================================================================ the banners and the screens
# the championship banners hang in a row from the edge truss along both long
# sides of the opening, none at the ends by the screens (the photos 1, 2, 4, 8: red, a white plate or cup, the year;
# tools/arena/banners.png, 8 x 4); under the middle of each end's row hangs
# the screen, the live face towards the pitch, the box black behind
# (game.screen.js 'arena'). What hangs over the pitch stays in the game
# ('StadiumHang', 'StadiumScreens'): the screens, the banners of the far side
# and the ends; those of the near side are cut away with the near stand
live = principled('M_LiveScreen', (1.0, 1.0, 1.0), 0.4, (0.10, 0.10, 0.16), 2.0)
SCREEN_FACES, HANG = [], []
BNW, BNH = 2.5, 5.8
BN_TOP = EDGE_BOT - 0.15
SCR_TOP = EDGE_BOT - 2.0                     # no banners at the ends: the screen just under the edge truss
SCR_Z = SCR_TOP - SCR_H
bn_far, bn_near = bmesh.new(), bmesh.new()
spots = []
for sy in (-1, 1):
    n_l = int((2 * OPEN_X - 6.0) / 3.3)
    for k in range(n_l):
        x_ = -OPEN_X + 3.0 + 3.3 * (k + 0.5) * (2 * OPEN_X - 6.0) / (3.3 * n_l)
        spots.append((Vector((x_, sy * (OPEN_Y - 0.35), 0)), Vector((sy, 0, 0)), sy > 0))       # looking out at it from the pitch, its left to right
# none across the ends, where the screens hang
for k, (c, tg, near) in enumerate(spots):
    # tg: the banner's left to right as seen from the pitch
    bm = bn_near if near else bn_far
    col, row = (k * 5) % 8, (k * 3 // 8) % 4
    u0, u1, v0, v1 = col / 8 + 0.002, (col + 1) / 8 - 0.002, 1 - (row + 1) / 4 + 0.002, 1 - row / 4 - 0.002
    a_, b_ = c - tg * BNW / 2, c + tg * BNW / 2
    q = [(a_.x, a_.y, BN_TOP - BNH), (b_.x, b_.y, BN_TOP - BNH), (b_.x, b_.y, BN_TOP), (a_.x, a_.y, BN_TOP)]
    to_pitch = Vector((-c.x, -c.y, 0)).normalized()
    face(bm, q, to_pitch, 0, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    bk_ = [(x - to_pitch.x * 0.04, y - to_pitch.y * 0.04, z) for x, y, z in q]       # the back, a little behind: no fight with the front
    face(bm, [bk_[1], bk_[0], bk_[3], bk_[2]], -to_pitch, 0, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    tube(bm, Vector((a_.x, a_.y, BN_TOP + 0.05)), Vector((b_.x, b_.y, BN_TOP + 0.05)), 0.05, 1, 4)
    tube(bm, Vector((c.x, c.y, BN_TOP + 0.05)), Vector((c.x, c.y, EDGE_BOT)), 0.03, 1, 3)
HANG.append(new_obj('Banners', bn_far, '04_Roof', [banner_tex, steel_grey]))
new_obj('Near_Banners', bn_near, '04_Roof', [banner_tex, steel_grey])
for k, sx in enumerate((1, -1)):
    d = Vector((sx, 0, 0))
    tn = Vector((-d.y, d.x, 0))
    c = Vector((sx * (OPEN_X - 1.8), 0, 0))
    bm = bmesh.new()
    # the screen's own black casing behind it, no rim round the picture (29.png), on hangers from the edge truss
    box(bm, (c.x + d.x * 0.35, c.y), (tn.x, tn.y), SCR_W / 2, (d.x, d.y), 0.35, SCR_Z, SCR_TOP, 0)
    for s in (-1, 1):
        p = c + tn * s * (SCR_W / 2 - 1.6) + d * 0.35
        tube(bm, Vector((p.x, p.y, SCR_TOP)), Vector((p.x, p.y, EDGE_BOT)), 0.1, 1, 6)
    HANG.append(new_obj('Scoreboard_%d' % k, bm, '04_Roof', [steel_dark, truss_white]))
    fb = bmesh.new()
    c = c - d * 0.12                                               # the face clear of the box's front: no flicker between them
    face(fb, [c + tn * (SCR_W / 2) + Vector((0, 0, SCR_Z)), c - tn * (SCR_W / 2) + Vector((0, 0, SCR_Z)),
              c - tn * (SCR_W / 2) + Vector((0, 0, SCR_TOP)), c + tn * (SCR_W / 2) + Vector((0, 0, SCR_TOP))],
         -d, 0, [(0, 0), (1, 0), (1, 1), (0, 1)])                  # u left to right as seen from the pitch
    SCREEN_FACES.append(new_obj('ScreenFace_%d' % k, fb, '04_Roof', [live]))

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
# as on the photos 7, 23 and 24: on the deck the lower concourse behind dark
# glass; over it the white upper concourse of 2018-2020, bulging out, with a
# red stripe and two rows of windows a bay and small yellow squares; a band
# of dark glass under the rim; the slatted underside of the rim (above); the
# raked concrete columns at every stairway, upright before the white band,
# then leaning out under the rim
bm = bmesh.new()
WHITE_D = CONC_D + 1.6
ring(bm, CONC_D - 1.0, DECK_Z, CONC_D - 1.0, 4.0, 0, want='out', zstep=2.3)
ring(bm, CONC_D - 1.0, 4.0, WHITE_D, 4.0, 2, want='down')
ring(bm, WHITE_D, 4.0, WHITE_D, 17.0, 1, want='out', u_len=12.0)
ring(bm, WHITE_D, 17.0, CONC_D, 17.0, 2, want='up')
ring(bm, CONC_D, 17.0, CONC_D, HAT_Z + 0.1, 0, want='out')
new_obj('Concourses', bm, '05_Outside', [glass_dark, concourse, white_paint])
bm = bmesh.new()
for i in range(NP):
    if not is_aisle(i):
        continue
    out = NODES[i][1]
    g_ = P(i, 0, WHITE_D + 1.4) + Vector((0, 0, DECK_Z))
    k_ = P(i, 0, WHITE_D + 1.9) + Vector((0, 0, HAT_Z - 0.4))
    r_ = P(i, 0, RIM_D - 1.0) + Vector((0, 0, RIM_Z0 - 0.4))
    tube(bm, g_, k_, 0.62, 0, 8, step=4.0)
    tube(bm, k_, r_, 0.55, 0, 8, step=4.0)
    tube(bm, P(i, 0, CONC_D - 1.6) + Vector((0, 0, DECK_Z)), P(i, 0, WHITE_D + 1.2) + Vector((0, 0, 9.0)), 0.42, 0, 8, step=4.0)
new_obj('Legs', bm, '05_Outside', [concrete_light])

# the round stair towers at the four corners: a spiral behind a mesh drum
bm, mb = bmesh.new(), bmesh.new()
for side in ('cNE', 'cNW', 'cSW', 'cSE'):
    i0, i1 = SIDE_RANGE[side]
    c = P(i0 + N_CORN // 2, 0, WHITE_D + 8.0)
    R_ = 6.0
    for k in range(24):
        a0, a1 = 2 * math.pi * k / 24, 2 * math.pi * (k + 1) / 24
        p0 = c + Vector((math.cos(a0) * R_, math.sin(a0) * R_, 0)); p1 = c + Vector((math.cos(a1) * R_, math.sin(a1) * R_, 0))
        for zz in range(4):
            za, zb = DECK_Z + zz * 3.4, DECK_Z + (zz + 1) * 3.4
            face(mb, [(p0.x, p0.y, za), (p1.x, p1.y, za), (p1.x, p1.y, zb), (p0.x, p0.y, zb)], Vector((p0.x - c.x, p0.y - c.y, 0)), 0,
                 [(k / 4.0, za / 4.0), ((k + 1) / 4.0, za / 4.0), ((k + 1) / 4.0, zb / 4.0), (k / 4.0, zb / 4.0)])
    tube(bm, c + Vector((0, 0, DECK_Z)), c + Vector((0, 0, DECK_Z + 13.6)), 1.2, 0, 10)
    tube(bm, c + Vector((0, 0, DECK_Z + 13.4)), c + Vector((0, 0, DECK_Z + 13.8)), R_ + 0.3, 0, 24)
    for k in range(20):
        a_ = 2 * math.pi * k / 8
        zz = DECK_Z + 0.65 * k
        p_ = c + Vector((math.cos(a_) * 3.4, math.sin(a_) * 3.4, zz))
        obox(bm, p_, Vector((math.cos(a_), math.sin(a_), 0)), Vector((-math.sin(a_), math.cos(a_), 0)), UPV, 2.0, 0.75, 0.1, 0)
new_obj('Stair_Towers', bm, '05_Outside', [concrete_light])
new_obj('Stair_Mesh', mb, '05_Outside', [mesh_mat])

# the two end towers (OSM: 22.6 x 11.5 m at both ends of the outline): white
# concrete, nine round windows, the portrait of Johan Cruijff over the middle
# column with the red JOHAN CRUIJFF ARENA under it, the glass doors of NOORD B
# and ZUID H at the street; the block joining it to the concourse; the white
# tents in front; the escalators in their green glass tubes beside it
TW_Y0, TW_Y1 = -15.4, 7.2
TW_C, TW_HW = (TW_Y0 + TW_Y1) / 2, (TW_Y1 - TW_Y0) / 2
TW_X0, TW_X1 = 116.8, 128.3
TW_TOP = 18.0
sign_mat = image_material('M_CruijffSign', load_asset('cruijff_sign.png'), 0.6)
esc_glass = principled('M_EscalatorGlass', (0.12, 0.22, 0.16), 0.2)
bm = bmesh.new()
for sx in (1, -1):
    xm = sx * (TW_X0 + TW_X1) / 2
    box(bm, (xm, TW_C), (1, 0), (TW_X1 - TW_X0) / 2, (0, 1), TW_HW, STREET_Z, TW_TOP, 0)
    box(bm, (sx * (XF + WHITE_D + TW_X0) / 2, TW_C), (1, 0), (TW_X0 - XF - WHITE_D) / 2 + 0.5, (0, 1), TW_HW - 2.0, DECK_Z, 12.0, 0)
    fx = sx * (TW_X1 + 0.03)
    nrm = Vector((sx, 0, 0))
    for y_ in (TW_C - 7.3, TW_C, TW_C + 7.3):
        for z_ in (13.6, 6.6, -0.4):
            if abs(y_ - TW_C) < 0.1 and z_ > -1.0:
                continue                                   # under the portrait
            rr = [(fx, y_ + 2.4 * math.cos(2 * math.pi * k / 24), z_ + 2.4 * math.sin(2 * math.pi * k / 24)) for k in range(24)]
            fc = bm.faces.new([bm.verts.new(p_) for p_ in rr]); fc.material_index = 1
            fc.normal_update()
            if fc.normal.x * sx < 0:
                fc.normal_flip()
            rr2 = [(fx + sx * 0.01, y_ + 1.9 * math.cos(2 * math.pi * k / 24), z_ + 1.9 * math.sin(2 * math.pi * k / 24)) for k in range(24)]
            fc = bm.faces.new([bm.verts.new(p_) for p_ in rr2]); fc.material_index = 4
            fc.normal_update()
            if fc.normal.x * sx < 0:
                fc.normal_flip()
    # read from outside: the viewer's right is +y at the north end (+x), -y at the south
    def flat(y0_, y1_, z0_, z1_, m_):
        ya, yb = (y0_, y1_) if sx > 0 else (y1_, y0_)
        face(bm, [(fx + sx * 0.02, ya, z0_), (fx + sx * 0.02, yb, z0_), (fx + sx * 0.02, yb, z1_), (fx + sx * 0.02, ya, z1_)], nrm, m_,
             [(0, 0), (1, 0), (1, 1), (0, 1)])
    flat(TW_C - 4.7, TW_C + 4.7, 4.4, 17.6, 2)
    flat(TW_C - 4.7, TW_C + 4.7, -1.5, 4.4, 3)
    flat(TW_C - 8.0, TW_C + 8.0, STREET_Z, STREET_Z + 3.6, 4)
    face(bm, [(fx + sx * 0.03, TW_C - 8.0, STREET_Z + 3.6), (fx + sx * 0.03, TW_C + 8.0, STREET_Z + 3.6),
              (fx + sx * 1.6, TW_C + 8.0, STREET_Z + 4.0), (fx + sx * 1.6, TW_C - 8.0, STREET_Z + 4.0)], UPV, 0)
    # the escalators: two tubes from the concourse beside the tower down to the street
    ys_ = TW_Y1 + 2.5 if sx > 0 else TW_Y0 - 2.5
    sy = 1 if sx > 0 else -1
    for k, dx in enumerate((-2.0, 2.0)):
        a_ = Vector((sx * (TW_X0 - 3.0) + dx, ys_, 12.0)); b_ = Vector((sx * (TW_X0 - 3.0) + dx, ys_ + sy * 38.0, STREET_Z + 0.5))
        tube(bm, a_, b_, 1.6, 5, 12, step=4.0)
    # the tents
    for ty in (TW_C - 15.0, TW_C + 15.0):
        tc = Vector((sx * (TW_X1 + 7.0), ty, STREET_Z))
        corners_t = [tc + Vector((ax_ * 3.2, ay_ * 3.2, 2.6)) for ax_, ay_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        tip = tc + Vector((0, 0, 6.0))
        for k in range(4):
            a_, b_ = corners_t[k], corners_t[(k + 1) % 4]
            face(bm, [a_, b_, tip], (a_ + b_) / 2 - tc, 6)
            face(bm, [a_ - Vector((0, 0, 2.6)), b_ - Vector((0, 0, 2.6)), b_, a_], (a_ + b_) / 2 - tc, 6)
new_obj('Towers', bm, '05_Outside', [white_paint, concrete_light, portrait_mat, sign_mat, glass_dark, esc_glass, principled('M_Tent', (0.86, 0.86, 0.84), 0.8)])
bm = bmesh.new()
for sx in (1, -1):
    ys_ = TW_Y1 + 2.5 if sx > 0 else TW_Y0 - 2.5
    sy = 1 if sx > 0 else -1
    for dx in (-2.0, 2.0):
        a_ = Vector((sx * (TW_X0 - 3.0) + dx, ys_, 12.0)); b_ = Vector((sx * (TW_X0 - 3.0) + dx, ys_ + sy * 38.0, STREET_Z + 0.5))
        for k in range(8):
            p_ = a_.lerp(b_, k / 7)
            tube(bm, p_ - Vector((0, 0, 1.6)), Vector((p_.x, p_.y, STREET_Z)), 0.18, 0, 6, step=4.0)
new_obj('Escalator_Legs', bm, '05_Outside', [steel_grey])

# ================================================================ the deck round the stadium and the garage under it
# the deck at the stadium's foot (OSM's outline of the stadium), its edge a
# concrete wall down to the street with the garage's openings; the
# Burgemeester Stramanweg going in under the halfway line on both sides
bm = bmesh.new()
try:
    fd = bm.faces.new([bm.verts.new((x, y, DECK_Z)) for x, y in OUTLINE])
    fd.material_index = 0
    fd.normal_update()
    if fd.normal.z < 0:
        fd.normal_flip()
    bmesh.ops.triangulate(bm, faces=[fd], quad_method='BEAUTY', ngon_method='EAR_CLIP')
except ValueError:
    pass
n_o = len(OUTLINE)
sarea = sum(OUTLINE[k][0] * OUTLINE[(k + 1) % n_o][1] - OUTLINE[(k + 1) % n_o][0] * OUTLINE[k][1] for k in range(n_o))
for k in range(n_o):
    a_, c_ = OUTLINE[k], OUTLINE[(k + 1) % n_o]
    L = math.hypot(c_[0] - a_[0], c_[1] - a_[1])
    if L < 0.05:
        continue
    outv = Vector((c_[1] - a_[1], -(c_[0] - a_[0]), 0)) * (1 if sarea > 0 else -1)
    mx = (a_[0] + c_[0]) / 2
    road = abs(mx) < 10.0 and abs((a_[1] + c_[1]) / 2) > 80                 # where the road goes under
    face(bm, [(a_[0], a_[1], STREET_Z), (c_[0], c_[1], STREET_Z), (c_[0], c_[1], DECK_Z), (a_[0], a_[1], DECK_Z)], outv, 2 if road else 1,
         None if road else [(0, 0), (L / 6.0, 0), (L / 6.0, 1), (0, 1)])
    for t_ in range(int(L / 2.5)):
        p_ = Vector((a_[0], a_[1], 0)).lerp(Vector((c_[0], c_[1], 0)), (t_ + 0.5) / max(1, int(L / 2.5)))
        tube(bm, p_ + Vector((0, 0, DECK_Z)), p_ + Vector((0, 0, DECK_Z + 1.1)), 0.03, 3, 4)
    tube(bm, Vector((a_[0], a_[1], DECK_Z + 1.1)), Vector((c_[0], c_[1], DECK_Z + 1.1)), 0.04, 3, 4, step=6.0)
garage_px = np.ones((64, 64, 3), 'f') * np.array((0.42, 0.415, 0.40), 'f')
garage_px[18:46, 6:58] = (0.05, 0.055, 0.06)
new_obj('Deck', bm, '05_Outside', [deck_mat, image_material('M_Garage', painted('ar_garage', garage_px), 0.9), portal, galv])

# ================================================================ outside: the ground, the trees, the railway
G_HALF = 320.0                   # tools/arena/ground.png covers 640 x 640 m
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

# the railway: the tracks on their concrete viaduct east of the stadium,
# the platforms of Bijlmer ArenA up on it; at ground level elsewhere. What
# lies on the stadium's own ground belongs to it, the rest to the backdrop
# (Stadion kiezen shows the stadium without its backdrop)
VIA_Z = STREET_Z + 9.0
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
    if not all(abs(q) < G_HALF - 2 for p_ in pts for q in p_):
        continue
    c_ = Vector((sum(p_[0] for p_ in pts) / len(pts), sum(p_[1] for p_ in pts) / len(pts), 0))
    bm = rail_near if all(in_apron(Vector((x, y, 0))) for x, y in pts) else rail_far
    try:
        fp = bm.faces.new([bm.verts.new((x, y, VIA_Z + 0.9)) for x, y in pts])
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
    ROOF_LID.hide_render = loc[2] < 50                      # Cycles draws both sides: the lid only from above, as the game does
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
        'match': ((0, 62.0, 34.0), (0, -40.0, 12.0), 54),
        'far': ((0.0, 50.0, 6.0), (0.0, -60.0, 24.0), 66),               # the far side as on the photo of 2023: AJAX, the head
        'north': ((-50.0, 20.0, 14.0), (80.0, -10.0, 26.0), 70),         # towards the north end and its screen
        'p16': ((0.0, 37.0, 1.6), (0.0, -60.0, 17.0), 66),               # photo 16: the far side from the near touchline
        'p20': ((0.0, 30.0, 1.7), (0.0, 50.0, 4.0), 62),                 # photo 20: the tunnel and the benches
        'p26': ((-20.0, -48.0, 30.0), (-75.0, 5.0, 6.0), 62),            # photo 26: the F-side from the far side's second ring
        'p28': ((-10.0, 40.0, 20.0), (90.0, -55.0, 26.0), 40),           # photo 28: the away section and the screen
        'p4': ((-50.0, 33.0, 1.6), (-10.0, -10.0, 40.0), 80),            # photo 4: from the corner flag, up at the roof
        'p8': ((-30.0, 52.0, 6.0), (30.0, -20.0, 30.0), 78),             # photo 8: from the near stand's front rows, up at the roof
        'p25': ((5.0, -20.0, 4.0), (5.0, -60.0, 40.0), 70),              # the user's 25.png: up at the far side's roof
        'p13': ((-55.0, 47.0, 4.0), (30.0, -30.0, 30.0), 74),            # photo 13: from the near corner's front rows
        'p19': ((-17.0, 36.0, 1.7), (-5.0, 43.0, 1.2), 60),              # photo 19: a bench from the side
        'away': ((-20.0, 10.0, 16.0), (90.0, -50.0, 24.0), 50),          # the away section in the north-east corner
        'p22': ((-50.0, 36.0, 1.6), (10.0, -50.0, 22.0), 74),            # photo 22: from the near corner, the roof closed
        'p7': ((205.0, 0.0, 190.0), (0.0, 0.0, 20.0), 36),               # photo 7: from over the north end
        'p24': ((190.0, -62.0, -6.8), (115.0, -10.0, 12.0), 62),         # photo 24: the north tower and the facade
        'roof': ((0.0, 0.0, 3.0), (0.0, 30.0, 50.0), 80),                # the roof from the pitch
        'out_n': ((210.0, 40.0, -6.5), (110.0, 0.0, 16.0), 62),          # the north side: the tower with the portrait (2018)
        'out_e': ((-40.0, -190.0, -6.5), (0.0, -100.0, 20.0), 62),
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
target.name = 'JohanCruijffArena'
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


ROOF_LID.hide_render = True                               # the sun comes in through the clear roof
bake_light(target, fill=0.34)
ROOF_LID.hide_render = False
lc_ = ROOF_LID.data.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER')
lc_.data.foreach_set('color', [0.42, 0.42, 0.42, 1.0] * len(lc_.data))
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

