# Builds the Estadio Deportivo Cali (Palmira, 2008-10; 'Estadio de Palmaseca'; home of Deportivo
# Cali) from nothing as it stands in 2026 and exports it for the game: an afternoon sun baked in.
#   blender -b --factory-startup --python tools/palmaseca_build.py -- <out.blend> <out.glb> <texture dir> [quick [shot ...]]
# The facts (photos on Wikimedia Commons 2008-2024, OpenStreetMap, the aerial picture):
#   - the plan: the bowl's front round the field (the grass on the aerial picture, 125 x 91 m, its
#     long sides bowed), its back OpenStreetMap's stadium (208 x 207 m); no track
#   - the lower tier all round, green seats on the long sides (DEPORTIVO / C A crest L I in white
#     seats on the east one), bare concrete terracing behind the goals, going on up there, the
#     club's shield painted big on the south one
#   - on both long sides the big stands, the 'colosos': over the terracing seven storeys of
#     balconies stepping back, grey seats on each before the boxes' glass, a green line at each slab, a roof over all from
#     over their backs nearly to the pitch, its white edge sweeping up towards the ends, lamps
#     under it, a white tower closing each end; their backs storeys of white slabs and dark glass
#   - the scoreboard on the north end's top; round it the fields, the road, the car parks, the
#     Cordillera Central far off in the east
# No sponsors' names. The frame: x along the pitch (to the north), y a quarter turn left (west).
import bpy, bmesh, math, os, random, sys, time, json, bisect
import numpy as np
from mathutils import Vector, Matrix

ARGS = sys.argv[sys.argv.index('--') + 1:]
OUT_BLEND, OUT_GLB, TEX_DIR = ARGS[:3]
QUICK = 'quick' in ARGS[3:]
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, 'palmaseca')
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
SEAT_W = 0.47
GAIN = 2.0
OSM = json.load(open(os.path.join(ASSETS, 'osm.json')))
SUN_AZ, SUN_EL = math.radians(128.0), math.radians(58.0)        # an early afternoon in the valley, from the south-west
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


# ---------------------------------------------------------------- materials and textures
rng = np.random.default_rng(2014)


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

def mask_rgba(name, h, w, color, alpha_fn):
    a = np.zeros((h, w, 4), 'f'); a[..., :3] = color
    a[..., 3] = alpha_fn(*np.mgrid[0:h, 0:w])
    img = D.images.new(name, w, h, alpha=True); img.pixels.foreach_set(a.ravel())
    img.filepath_raw = TEX_DIR + '/' + name + '.png'; img.file_format = 'PNG'; img.save(); img.pack()
    return img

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
net_img = D.images.new('cn_net', 32 * NET_N, 32 * NET_N, alpha=True)
net_img.pixels.foreach_set(net_tile.ravel())
net_img.filepath_raw = TEX_DIR + '/cn_net.png'; net_img.file_format = 'PNG'; net_img.save(); net_img.pack()
net_mat = alpha_material('M_Net', net_img, 0.8)
post_mat = principled('M_GoalPost', (0.92, 0.92, 0.92), 0.4)
GOAL_HW, GOAL_H, POST_R, MESH = 7.32 / 2, 2.44, 0.06, 0.12
# a box net, its roof flat 2 m back from the bar and its back upright, fine
# white mesh; at the back corners a black pole, a white tube along the foot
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
PITCH_X, PITCH_Y = 55.0, 36.5
bm = bmesh.new()
f = bm.faces.new([bm.verts.new((x, y, 0)) for x, y in ((-PITCH_X, -PITCH_Y), (PITCH_X, -PITCH_Y), (PITCH_X, PITCH_Y), (-PITCH_X, PITCH_Y))])
uv = bm.loops.layers.uv.new('UVMap')
for l, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
    l[uv].uv = c
grass = new_obj('Pitch_Grass', bm, '01_Pitch', [principled('M_Grass', (0.06, 0.20, 0.045), 0.85)])
# ---------------------------------------------------------------- materials
def seat_mat(n, c): return image_material('M_Seat' + n, painted('dc_seat' + n, seat_tile(c)), 0.6)


def foliage_tex():
    t = np.ones((128, 128, 3), 'f') * np.array((0.05, 0.09, 0.03), 'f'); return np.clip(t * (1 + 0.35 * vnoise(128, 128, 6, 6) + 0.2 * rng.normal(0, 1, (128, 128)).astype('f'))[..., None], 0, 1)


# the seats of the big stands' storeys: the club's green and white (photos); the rest is bare concrete terracing
GR1, GR2, WH, GY = range(4)
seat_cols = [seat_mat('G1', (0.035, 0.30, 0.13)), seat_mat('G2', (0.028, 0.25, 0.11)), seat_mat('W', (0.82, 0.82, 0.80)), seat_mat('Gy', (0.50, 0.52, 0.52))]
conc = principled('M_Concrete', (0.60, 0.59, 0.55), 0.9); conc_dk = principled('M_ConcreteDark', (0.30, 0.30, 0.29), 0.9)
terr = principled('M_Terrace', (0.07, 0.36, 0.16), 0.9); terr_dk = principled('M_TerraceDark', (0.05, 0.27, 0.12), 0.9)   # the bare concrete terracing
white_p = principled('M_White', (0.80, 0.80, 0.78), 0.6); dark = principled('M_Dark', (0.02, 0.02, 0.024), 0.9)
roof_m = principled('M_RoofSteel', (0.62, 0.63, 0.64), 0.5, metallic=0.2); roof_dk = principled('M_RoofUnder', (0.16, 0.17, 0.18), 0.6)
green_p = principled('M_GreenWall', (0.02, 0.28, 0.10), 0.6)                      # the wall round the pitch: the club's green
steel = principled('M_Steel', (0.35, 0.36, 0.37), 0.5, metallic=0.3)
lamp_m = principled('M_LampGlass', (0.85, 0.86, 0.86), 0.2)
track_m = principled('M_TrackGrey', (0.24, 0.26, 0.27), 0.9)
live = principled('M_LiveScreen', (1.0, 1.0, 1.0), 0.4, (0.10, 0.10, 0.14), 2.0)
IM = {n: image_material('M_' + n, load_asset(n + '.png'), 0.8) for n in ('boards', 'glass', 'facade', 'ground', 'ground_far', 'hills')}
foliage = image_material('M_Foliage', painted('dc_foliage', foliage_tex()), .95); trunk = principled('M_Trunk', (0.16, 0.12, 0.09), 0.9)

# ================================================================ the plan (metres; the pitch at z = 0, the streets round it at G_Z)
# the bowl lies between two outlines: its front round the field (the grass on the aerial picture,
# 125 x 91 m, its long sides bowed) and its back (OpenStreetMap's stadium, 208 x 207 m)
FRONT_SE = (Vector((0.0, 0.0, 0)), 62.5, 45.5, 4.5)
BACK_SE = (Vector((0.0, -1.0, 0)), 104.0, 103.5, 3.2)
DN = 40.0
G_Z = 0.0


def se_ray(se, th):
    c, a, b, n = se
    d = Vector((math.cos(th), math.sin(th), 0))
    lo, hi = 0.0, 400.0
    for _ in range(50):
        m = (lo + hi) / 2; p = d * m
        if abs((p.x - c.x) / a) ** n + abs((p.y - c.y) / b) ** n < 1: lo = m
        else: hi = m
    return d * lo


def h01(*a):
    v = 0
    for x in a: v = (v * 1103515245 + int(x) * 2654435761 + 12345) & 0xffffffff
    v ^= v >> 13; v = (v * 1274126177) & 0xffffffff; v ^= v >> 16
    return (v & 0xffff) / 65536.0


class Bowl:
    def __init__(s, step=3.0):
        M = 4000
        ths = [2 * math.pi * k / M for k in range(M)]
        mid = [(se_ray(FRONT_SE, t) + se_ray(BACK_SE, t)) / 2 for t in ths]
        cum = [0.0]
        for k in range(M): cum.append(cum[-1] + (mid[(k + 1) % M] - mid[k]).length)
        N = round(cum[-1] / step); s.th = []
        for j in range(N):
            target = cum[-1] * j / N; k = max(0, bisect.bisect_left(cum, target) - 1)
            f = (target - cum[k]) / max(cum[k + 1] - cum[k], 1e-9)
            s.th.append(ths[k] + f * (2 * math.pi / M))
        s.N = N
        s.F = [se_ray(FRONT_SE, t) for t in s.th]; s.B = [se_ray(BACK_SE, t) for t in s.th]
        s.BN = []
        for i in range(N):
            tg = s.B[(i + 1) % N] - s.B[i - 1]; s.BN.append(Vector((tg.y, -tg.x, 0)).normalized())
    def at(s, i, d):
        i %= s.N
        if d <= DN: return s.F[i].lerp(s.B[i], d / DN)
        return s.B[i] + s.BN[i] * (d - DN)
    def P(s, i, u, d): return s.at(i, d).lerp(s.at(i + 1, d), u)
    def nrm(s, i, d=20.0):
        tg = s.at(i + 1, d) - s.at(i, d); return Vector((tg.y, -tg.x, 0)).normalized()


RING = Bowl()
print('BOWL nodes', RING.N)
COLOSO = lambda p: abs(p.y) > 0.62 * abs(p.x) + 6.0   # the two big stands on the long sides (the 'colosos'), curving round into the corners

# ================================================================ the tiers
SEATS = {}


def tier(name, rows, colour, keep=lambda p, k: True, z0=.37, aisle=3, mats=None, no_aisle=lambda p, k: False):
    st, se, sr = bmesh.new(), bmesh.new(), bmesh.new(); cnt = 0
    se.loops.layers.uv.verify()
    ring = RING
    for k, (d0, d1, z) in enumerate(rows):
        zp = rows[k - 1][2] if k else z - z0
        s_acc = 0.0
        for i in range(ring.N):
            A0, A1, B0, B1 = ring.P(i, 0, d0), ring.P(i, 1, d0), ring.P(i, 0, d1), ring.P(i, 1, d1); L = (A1 - A0).length; nm = ring.nrm(i, d0)
            n = max(1, math.ceil(L / 1.6))
            for j in range(n):
                u0, u1 = j / n, (j + 1) / n; pm = B0.lerp(B1, (u0 + u1) / 2)
                if not keep(pm, k): continue
                a0, a1, b0, b1 = A0.lerp(A1, u0), A0.lerp(A1, u1), B0.lerp(B1, u0), B0.lerp(B1, u1)
                face(st, [(a0.x, a0.y, z), (a1.x, a1.y, z), (b1.x, b1.y, z), (b0.x, b0.y, z)], UPV, 0)
                face(st, [(a0.x, a0.y, zp), (a1.x, a1.y, zp), (a1.x, a1.y, z), (a0.x, a0.y, z)], -nm, 1)
            if colour is None:                                         # bare terracing: no seats, no stairs
                s_acc += L; continue
            al = i % aisle == 0 and not no_aisle(A0.lerp(A1, .5), k)
            c0 = .7 / L if al else 0.0
            if al and keep(B0.lerp(B1, c0 / 2), k):
                f0, f1, g0, g1 = (q_ + Vector((0, 0, z + .012)) for q_ in (A0, A0.lerp(A1, c0), B0, B0.lerp(B1, c0)))
                m0, m1 = f0.lerp(g0, .5), f1.lerp(g1, .5); h = Vector((0, 0, (z - zp) / 2))
                face(sr, [f0, f1, m1, m0], UPV); face(sr, [m0 + h, m1 + h, g1 + h, g0 + h], UPV); face(sr, [m0, m1, m1 + h, m0 + h], -nm)
            us = (1 - c0) * L; ns = max(1, round(us / SEAT_W)); sw = us / ns; zv = Vector((0, 0, z))
            run = None
            def flush(run):
                if run is None: return 0
                qa, qb, m = run; ua, ub = c0 + qa * sw / L, c0 + (qb + 1) * sw / L
                pa = lambda t, hh: A0.lerp(A1, t).lerp(B0.lerp(B1, t), .40) + zv + Vector((0, 0, hh))
                pb = lambda t, hh: A0.lerp(A1, t).lerp(B0.lerp(B1, t), .74) + zv + Vector((0, 0, hh))
                pc = lambda t, hh: A0.lerp(A1, t).lerp(B0.lerp(B1, t), .80) + zv + Vector((0, 0, hh))
                nq = qb - qa + 1
                face(se, [pa(ua, .42), pa(ub, .42), pb(ub, .42), pb(ua, .42)], UPV, m, [(0, 0), (nq, 0), (nq, .45), (0, .45)])
                face(se, [pb(ua, .42), pb(ub, .42), pc(ub, .84), pc(ua, .84)], -nm, m, [(0, .45), (nq, .45), (nq, 1), (0, 1)])
                return nq
            for q in range(ns):
                ua, ub = c0 + q * sw / L, c0 + (q + 1) * sw / L; um = (ua + ub) / 2; pm = A0.lerp(A1, um)
                if not keep(B0.lerp(B1, um), k):
                    cnt += flush(run); run = None; continue
                m = colour(pm, k, q, s_acc + um * L)
                if run and run[2] == m and q == run[1] + 1 and q - run[0] < 8: run = (run[0], q, m)
                else: cnt += flush(run); run = (q, q, m)
            cnt += flush(run)
            s_acc += L
    new_obj('Bowl_' + name, st, '02_Bowl', mats or [conc, conc_dk]); new_obj('Seats_' + name, se, '03_Seats', seat_cols)
    new_obj('Stairs_' + name, sr, '02_Bowl', [conc_dk])
    SEATS[name] = cnt


def greys(p, k, q, s):
    return GY if h01(q, k, int(p.x)) < 0.93 else WH


# the lettering in white seats on the east stand's lower tier (photos): DEPORTIVO over the walkway,
# C A, the crest, L I under it (tools/palmaseca_assets.py draws it, a pixel a seat row)
LET = D.images.load(os.path.join(ASSETS, 'letters.png')); LW, LH = LET.size
LPX = np.array(LET.pixels[:], dtype=np.float32).reshape(LH, LW, 4)[..., 0]     # Blender's row 0 is the picture's bottom: the front row
LX0, LSPAN = 42.0, 84.0                                                         # read from the west: it starts at the north


def lettered(p, k, q, s):
    if p.y < 0 and abs(p.x) < LX0:
        c = int((LX0 - p.x) / LSPAN * LW)
        if 0 <= c < LW and LPX[k, c] > 0.5: return WH
    return GR1 if h01(q, k, int(p.x)) < 0.85 else GR2


# the lower tier all round: 28 rows from the wall round the field, 1.4 m to 13.4 m, a walkway between the
# 14th and the 15th with a wall up to the upper band; green seats on the long sides (they run on into
# the corners as far as the big stands go), bare concrete terracing behind the goals
LOW = [(0.6 + 0.72 * k + 1.5 * (k > 13), 1.32 + 0.72 * k + 1.5 * (k > 13), 1.4 + 0.40 * (k + 1) + 0.8 * (k > 13)) for k in range(28)]
tier('Low', LOW, lettered, keep=lambda p, k: COLOSO(p), z0=.40, no_aisle=lambda p, k: p.y < 0 and abs(p.x) < 8.5 and k < 14)   # no stairs through the shield
tier('LowEnd', LOW, None, keep=lambda p, k: not COLOSO(p), z0=.40, mats=[terr, terr_dk])
D_L, Z_L = LOW[-1][1], LOW[-1][2]
# the ends and corners: the terracing goes on up, 17 rows more to 20.5 m
END = [(D_L + 0.4 + 1.04 * k, D_L + 1.44 + 1.04 * k, Z_L + 0.42 * (k + 1)) for k in range(17)]
tier('End', END, None, keep=lambda p, k: not COLOSO(p), z0=.42, mats=[terr, terr_dk])
D_E, Z_E = END[-1][1], END[-1][2]
# the club's shield painted big in white on the terracing of the south end, behind the goal (a film of
# the ground staff and a photo from the far corner; tools/palmaseca_assets.py draws it from the club's
# logo: 12 m wide over the 17 rows, 19 m up the slope, six pixels a row: five up the riser and one for
# the whole tread, because from the pitch and the stands these rows show their risers and hardly any tread,
# so the picture runs on unbroken from there; the bottom of the picture the front row)
ECR = D.images.load(os.path.join(ASSETS, 'endcrest.png')); EW, EH = ECR.size
EPX = np.array(ECR.pixels[:], dtype=np.float32).reshape(EH, EW, 4)[..., 0]; E_W = 12.0
paint = bmesh.new()
for k, (d0, d1, z) in enumerate(END):
    zp = END[k - 1][2] if k else z - .42
    for i in range(RING.N):
        A0, A1, B0, B1 = RING.P(i, 0, d0), RING.P(i, 1, d0), RING.P(i, 0, d1), RING.P(i, 1, d1)
        if A0.x > -30 or min(abs(A0.y), abs(A1.y)) > E_W / 2: continue              # the south end (-x), read from the pitch: y to the right
        nm = RING.nrm(i, d0); L = (A1 - A0).length; n = max(1, math.ceil(L / 0.0625)); off = -nm * 0.015
        for band in range(6):
            v = k * 6 + band; run = None
            for j in range(n + 1):
                on = False
                if j < n:
                    q_ = A0.lerp(A1, (j + .5) / n); c = int((q_.y + E_W / 2) / E_W * EW)
                    on = 0 <= c < EW and EPX[v, c] > .5
                if on and run is None: run = j
                if not on and run is not None:
                    t0, t1 = run / n, j / n; run = None
                    a, b = A0.lerp(A1, t0), A0.lerp(A1, t1)
                    if band < 5:                                               # on the riser, a fifth of it
                        za, zb = zp + (z - zp) * band / 5, zp + (z - zp) * (band + 1) / 5
                        face(paint, [(a.x + off.x, a.y + off.y, za), (b.x + off.x, b.y + off.y, za), (b.x + off.x, b.y + off.y, zb), (a.x + off.x, a.y + off.y, zb)], -nm, 0)
                    else:                                                      # the tread
                        f0, f1 = 0.0, 1.0
                        c0, c1 = a.lerp(B0.lerp(B1, t0), f0), b.lerp(B0.lerp(B1, t1), f0)
                        e0, e1 = a.lerp(B0.lerp(B1, t0), f1), b.lerp(B0.lerp(B1, t1), f1)
                        face(paint, [(c0.x, c0.y, z + .015), (c1.x, c1.y, z + .015), (e1.x, e1.y, z + .015), (e0.x, e0.y, z + .015)], UPV, 0)
new_obj('EndCrest', paint, '02_Bowl', [principled('M_Paint', (0.88, 0.89, 0.87), 0.8)])
# the big stands on the long sides: over the terracing seven storeys of balconies, each a little
# further back, three rows of grey seats on each before its boxes' glass; the roof over all
LEVELS = [(D_L + 1.2 + 1.45 * j, Z_L + 2.6 + 3.9 * j) for j in range(7)]
for j, (dj, zj) in enumerate(LEVELS):
    tier('Level%d' % j, [(dj + 0.5 + 0.62 * k, dj + 1.12 + 0.62 * k, zj + 0.38 * (k + 1)) for k in range(3)], greys, keep=lambda p, k: COLOSO(p), z0=.38)
print('SEATS', SEATS, sum(SEATS.values()))

# ================================================================ the fronts, the storeys, the roof
bm, gl, bd = bmesh.new(), bmesh.new(), bmesh.new()


def strip(bm_, d, z0, z1, mat, inward=True, keep=lambda p: True, uv_w=None, d1=None, uv_h=(0.0, 1.0)):
    s_acc = 0.0
    for i in range(RING.N):
        a, b = RING.at(i, d), RING.at(i + 1, d); L = (b - a).length
        c, e = (RING.at(i, d1), RING.at(i + 1, d1)) if d1 is not None else (a, b)
        if keep(a.lerp(b, .5)):
            nm = RING.nrm(i, d) * (-1 if inward else 1); uv = None
            if uv_w: uv = [(-s_acc / uv_w, uv_h[0]), (-(s_acc + L) / uv_w, uv_h[0]), (-(s_acc + L) / uv_w, uv_h[1]), (-s_acc / uv_w, uv_h[1])]
            face(bm_, [(a.x, a.y, z0), (b.x, b.y, z0), (e.x, e.y, z1), (c.x, c.y, z1)], nm, mat, uv)
        s_acc += L


def flat(bm_, d0, d1, z, mat, want=UPV, keep=lambda p: True):
    for i in range(RING.N):
        a, b, c, e = RING.at(i, d0), RING.at(i + 1, d0), RING.at(i + 1, d1), RING.at(i, d1)
        if keep(a.lerp(c, .5)): face(bm_, [(a.x, a.y, z), (b.x, b.y, z), (c.x, c.y, z), (e.x, e.y, z)], want, mat)


NOT_C = lambda p: not COLOSO(p)
strip(bm, 0.0, 0.0, 1.4, 3); flat(bm, 0.0, 0.6, 1.4, 0)                                       # the wall round the field, green
for i in range(0, RING.N, 2):                                                                   # the fence on it: green posts and a top rail (the mesh between them is see-through)
    a = RING.at(i, -0.05); tube(bm, Vector((a.x, a.y, 1.4)), Vector((a.x, a.y, 3.6)), 0.05, 3, 4, step=9.0)
strip(bm, -0.05, 3.5, 3.6, 3)
flat(bm, LOW[13][1], LOW[14][0], LOW[13][2], 0)                                                    # the walkway through the lower tier
for j, (dj, zj) in enumerate(LEVELS):                                                           # each storey: its slab, its white edge, the boxes' glass
    flat(bm, dj, dj + 6.2, zj, 0, keep=COLOSO); flat(bm, dj - 0.2, dj + 6.2, zj - 0.6, 0, want=-UPV, keep=COLOSO)
    strip(bm, dj - 0.2, zj - 0.6, zj + 1.1, 1, keep=COLOSO); strip(bm, dj - 0.26, zj - 0.6, zj - 0.15, 3, keep=COLOSO)   # the green line at each slab
    strip(gl, dj + 2.6, zj + 1.14, zj + 3.6, 0, keep=COLOSO, uv_w=16.0)
flat(bm, D_L, LEVELS[0][0], Z_L, 0, keep=COLOSO); strip(bm, LEVELS[0][0] - 0.2, Z_L, LEVELS[0][1] - 0.6, 3, keep=COLOSO)
flat(bm, D_E, D_E + 1.5, Z_E, 0, keep=NOT_C); strip(bm, D_E + 1.5, Z_E, Z_E + 1.2, 1, keep=NOT_C)   # the ends' top walkway, its parapet
new_obj('Fronts', bm, '02_Bowl', [conc, white_p, conc_dk, green_p, steel]); new_obj('Boxes', gl, '02_Bowl', [IM['glass']])

# the roofs over the big stands (photos and the aerial picture): from over the storeys' backs out
# over the terracing nearly to the pitch, their white edges sweeping up towards the ends; lamps under
bm = bmesh.new()
R_IN, R_OUT = 3.5, LEVELS[-1][0] + 8.0
Z_R = LEVELS[-1][1] + 5.2
def z_edge(p): return Z_R + 9.0 * min(1.0, (abs(p.x) / 85.0)) ** 2.2
for i in range(RING.N):
    a0, a1 = RING.at(i, R_IN), RING.at(i + 1, R_IN)
    if not (COLOSO(a0) and COLOSO(a1)): continue
    b0, b1 = RING.at(i, R_OUT), RING.at(i + 1, R_OUT)
    za0, za1 = z_edge(a0), z_edge(a1); zb0, zb1 = Z_R + 1.0 + (za0 - Z_R) * 0.4, Z_R + 1.0 + (za1 - Z_R) * 0.4
    face(bm, [(a0.x, a0.y, za0), (a1.x, a1.y, za1), (b1.x, b1.y, zb1), (b0.x, b0.y, zb0)], UPV, 0)
    face(bm, [(a0.x, a0.y, za0 - 2.2), (a1.x, a1.y, za1 - 2.2), (b1.x, b1.y, zb1 - 1.2), (b0.x, b0.y, zb0 - 1.2)], -UPV, 1)
    nm = RING.nrm(i, R_IN)
    face(bm, [(a0.x, a0.y, za0 - 2.2), (a1.x, a1.y, za1 - 2.2), (a1.x, a1.y, za0 * 0 + za1), (a0.x, a0.y, za0)], -nm, 2)   # the white edge
    if i % 2 == 0:
        q = a0.lerp(b0, 0.06)
        box(bm, (q.x, q.y), (-nm.y, nm.x), 0.5, (nm.x, nm.y), 0.3, za0 - 3.0, za0 - 2.2, 3)
    if i % 3 == 0:                                                     # its steel ribs underneath
        tube(bm, Vector((a0.x, a0.y, za0 - 2.3)), Vector((b0.x, b0.y, zb0 - 1.3)), 0.25, 1, 6, step=6.0)
new_obj('Roof', bm, '04_Roof', [roof_m, roof_dk, white_p, lamp_m])

# ================================================================ the scoreboard on the north end's top (photos): a screen on two legs facing the pitch
sb = bmesh.new(); bm = bmesh.new()
k_n = min(range(RING.N), key=lambda k: abs(((RING.th[k] + math.pi) % (2 * math.pi)) - math.pi))
pn = RING.at(k_n, D_E + 3.0); SBW, SBH, SBZ = 14.0, 7.0, Z_E + 2.5
o = RING.nrm(k_n, D_E); t_ = Vector((-o.y, o.x, 0))
A, B_ = pn - t_ * SBW / 2, pn + t_ * SBW / 2
face(sb, [(B_.x, B_.y, SBZ), (A.x, A.y, SBZ), (A.x, A.y, SBZ + SBH), (B_.x, B_.y, SBZ + SBH)], -o, 0, [(0, 0), (1, 0), (1, 1), (0, 1)])     # read the right way up from the pitch
box(bm, (pn.x + o.x * 0.5, pn.y + o.y * 0.5), (t_.x, t_.y), SBW / 2 + 0.3, (o.x, o.y), 0.45, SBZ - 0.3, SBZ + SBH + 0.3, 0)
for w in (-SBW / 3, SBW / 3):
    q = pn + t_ * w + o * 1.2; tube(bm, Vector((q.x, q.y, G_Z)), Vector((q.x, q.y, SBZ)), 0.35, 0, 6, step=8.0)
new_obj('ScoreFrame', bm, '02_Bowl', [conc_dk]); SCREEN_FACES = [new_obj('ScreenFace_0', sb, '02_Bowl', [live])]

# the boards round the pitch, the benches on the Occidental's side
V = lambda x, y, z=0: Vector((x, y, z))
def board(a, b, nm, mat):
    if (b - a).dot((-nm).cross(UPV)) < 0: a, b = b, a
    L = (b - a).length; n_ = max(1, math.ceil(L / 4)); o_ = -nm * .3; h = UPV * .9
    for k in range(n_):
        p, q = a.lerp(b, k / n_), a.lerp(b, (k + 1) / n_)
        face(bd, [p, q, q + h, p + h], nm, mat, [(L * k / n_ / 64, 0), (L * (k + 1) / n_ / 64, 0), (L * (k + 1) / n_ / 64, 1), (L * k / n_ / 64, 1)])
        face(bd, [p + o_, q + o_, q + o_ + h, p + o_ + h], -nm, 1); face(bd, [p + h, q + h, q + o_ + h, p + o_ + h], UPV, 1)


BX, BY = 57.0, 38.5
board(V(-BX + 2, -BY), V(BX - 2, -BY), V(0, 1), 0); board(V(-BX, -30), V(-BX, 30), V(1, 0), 0); board(V(BX, -30), V(BX, 30), V(-1, 0), 0)
board(V(-BX + 2, BY), V(-12, BY), V(0, -1), 0); board(V(12, BY), V(BX - 2, BY), V(0, -1), 0)
for sx in (-1, 1):
    c = V(sx * 7.5, 41.0)
    face(bd, [c + V(-4.5, -1.2, 0), c + V(4.5, -1.2, 0), c + V(4.5, -1.2, 2.0), c + V(-4.5, -1.2, 2.0)], V(0, -1), 2)
    face(bd, [c + V(-4.5, -1.2, 2.0), c + V(4.5, -1.2, 2.0), c + V(4.5, 1.2, 2.2), c + V(-4.5, 1.2, 2.2)], UPV, 2)
    obox(bd, c + V(0, .4, .4), V(1, 0), V(0, 1), UPV, 4.2, .5, .4, 3)
new_obj('Boards', bd, '02_Bowl', [IM['boards'], conc_dk, principled('M_BenchGlass', (0.30, 0.34, 0.36), 0.3), seat_cols[GR1]])

# ================================================================ outside: the big stands' backs (storeys of white slabs and dark glass,
# a glazed stair tower at each end), the ends' outer walls and ramps; the fields round it
bm, fc = bmesh.new(), bmesh.new()
H_B = LEVELS[-1][1] + 5.0
for i in range(RING.N):
    a0, a1 = RING.at(i, DN + 1.0), RING.at(i + 1, DN + 1.0)
    if COLOSO(a0):
        L = (a1 - a0).length
        face(fc, [(a0.x, a0.y, G_Z), (a1.x, a1.y, G_Z), (a1.x, a1.y, H_B), (a0.x, a0.y, H_B)], RING.nrm(i, DN), 0,
             [(0, 0), (L / 8.0, 0), (L / 8.0, H_B / 8.4), (0, H_B / 8.4)])
        top0, top1 = RING.at(i, LEVELS[-1][0] + 6.2), RING.at(i + 1, LEVELS[-1][0] + 6.2)
        face(bm, [(top0.x, top0.y, H_B), (top1.x, top1.y, H_B), (a1.x, a1.y, H_B), (a0.x, a0.y, H_B)], UPV, 0)
    else:
        e0, e1 = RING.at(i, D_E + 1.5), RING.at(i + 1, D_E + 1.5)
        face(bm, [(e0.x, e0.y, G_Z), (e1.x, e1.y, G_Z), (e1.x, e1.y, Z_E + 1.2), (e0.x, e0.y, Z_E + 1.2)], RING.nrm(i, D_E), 1)
mid_ = lambda i, d: RING.at(i % RING.N, d).lerp(RING.at((i + 1) % RING.N, d), .5)
dm = LEVELS[3][0]; d_f, d_b = LEVELS[0][0] - 0.6, DN + 1.5
for j in range(RING.N):                                                  # the white towers that close the big stands' ends (photos)
    if COLOSO(mid_(j - 1, dm)) == COLOSO(mid_(j, dm)): continue
    c = RING.at(j, (d_f + d_b) / 2); o = RING.nrm(j, (d_f + d_b) / 2); t_ = Vector((-o.y, o.x, 0))
    box(bm, (c.x, c.y), (t_.x, t_.y), 4.5, (o.x, o.y), (d_b - d_f) / 2, G_Z, Z_R + 1.0, 2)
    for (dj, zj) in LEVELS:                                               # its joints at each storey
        box(bm, (c.x, c.y), (t_.x, t_.y), 4.56, (o.x, o.y), (d_b - d_f) / 2 + 0.06, zj - 0.5, zj - 0.25, 1)
new_obj('Outside', bm, '05_Outside', [conc, conc_dk, principled('M_Tower', (0.80, 0.80, 0.77), 0.85)]); new_obj('Backs', fc, '05_Outside', [IM['facade']])

AP, G_HALF = 210.0, 420.0
OUT_POLY = [(RING.at(i, DN).x, RING.at(i, DN).y) for i in range(RING.N)]
OUTLINE = [(RING.at(i, DN + 12).x, RING.at(i, DN + 12).y) for i in range(RING.N)]


def ground_cells(bm, half, step, skip, mat):
    n_ = round(2 * half / step)
    for ix in range(n_):
        for iy in range(n_):
            xa, ya = -half + ix * step, -half + iy * step; xb, yb = xa + step, ya + step
            if skip(xa, xb, ya, yb): continue
            q = [(xa, ya), (xb, ya), (xb, yb), (xa, yb)]
            face(bm, [(x, y, G_Z) for x, y in q], UPV, mat, [((x + half) / (2 * half), (y + half) / (2 * half)) for x, y in q])


bm = bmesh.new(); ground_cells(bm, AP, 5.0, lambda xa, xb, ya, yb: all(inside_poly(x, y, OUT_POLY) for x in (xa, xb) for y in (ya, yb)), 0)
new_obj('Ground', bm, '05_Outside', [IM['ground']])
bm = bmesh.new(); ground_cells(bm, G_HALF, 10.0, lambda xa, xb, ya, yb: -AP <= xa and xb <= AP and -AP <= ya and yb <= AP, 0)
far_ground = new_obj('Ground_Far', bm, '06_Backdrop', [IM['ground_far']])


def tree(bm, x, y, h, r):
    tube(bm, V(x, y, G_Z), V(x, y, G_Z + h * .6), .22, 0, 5, step=9); res = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
    bmesh.ops.scale(bm, vec=Vector((r, r, h * .32)), verts=res['verts']); bmesh.ops.translate(bm, vec=V(x, y, G_Z + h * .72), verts=res['verts']); uvl = bm.loops.layers.uv.verify()
    for f_ in {f_ for v_ in res['verts'] for f_ in v_.link_faces}:
        f_.material_index = 1
        for l in f_.loops: l[uvl].uv = (l.vert.co.x / 6, (l.vert.co.y + l.vert.co.z) / 6)


trng = random.Random(2008)
near_t, far_t = bmesh.new(), bmesh.new()
for n_ in range(260):                                                   # the trees in the fields (the aerial picture: a few, alone and in rows)
    x, y = trng.uniform(-G_HALF + 50, G_HALF - 50), trng.uniform(-G_HALF + 50, G_HALF - 50)
    if math.hypot(x, y) < 150: continue
    tree(near_t if max(abs(x), abs(y)) < AP - 3 else far_t, x, y, trng.uniform(6, 13), trng.uniform(2.6, 5.0))
new_obj('Trees', near_t, '05_Outside', [trunk, foliage]); far_trees = new_obj('Trees_Far', far_t, '06_Backdrop', [trunk, foliage])
buildings = new_obj('Buildings', bmesh.new(), '06_Backdrop', [conc])
# the mountains far off at the edge: the Cordillera Central in the east, the Farallones over Cali
# in the west, as they stand over the stands; the valley flat north and south
bm = bmesh.new()
def hill_z(x, y, f_):
    ang = math.atan2(y, x)
    base = 3.0 + 34.0 * max(0.0, -math.sin(ang)) ** 1.6 + 24.0 * max(0.0, math.sin(ang)) ** 1.6
    ridge = 1 + 0.16 * math.sin(ang * 7 + 0.5) + 0.08 * math.sin(ang * 19 + 1.1) + 0.04 * math.sin(ang * 43)
    return G_Z + base * ridge * f_ ** 1.5
EDGE = [(-G_HALF, -G_HALF), (G_HALF, -G_HALF), (G_HALF, G_HALF), (-G_HALF, G_HALF)]
for e in range(4):
    (x0, y0), (x1, y1) = EDGE[e], EDGE[(e + 1) % 4]
    for k in range(42):
        for r in range(6):
            t0, t1 = k / 42, (k + 1) / 42
            f0, f1 = r / 6, (r + 1) / 6
            def P_(t, f):
                bx, by = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
                inset = (1 - f) * 40.0
                cx_, cy_ = bx * (1 - inset / G_HALF), by * (1 - inset / G_HALF)
                return (cx_, cy_, hill_z(cx_, cy_, f))
            q = [P_(t0, f0), P_(t1, f0), P_(t1, f1), P_(t0, f1)]
            face(bm, q, UPV, 0, [(((e * 42 + k) * 20.0) / 320.0, f0), (((e * 42 + k + 1) * 20.0) / 320.0, f0), (((e * 42 + k + 1) * 20.0) / 320.0, f1), (((e * 42 + k) * 20.0) / 320.0, f1)])
hills = new_obj('Hills', bm, '06_Backdrop', [IM['hills']])

# the floor inside the bowl: grass up to the wall round the field
FLOOR_Z = -0.05; FX0, FX1, FY0, FY1 = -64.0, 64.0, -48.0, 48.0
bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); f = bm.faces.new([bm.verts.new((x, y, FLOOR_Z)) for x, y in ((FX0, FY0), (FX1, FY0), (FX1, FY1), (FX0, FY1))])
for l, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv].uv = c
floor = new_obj('Floor', bm, '01_Pitch', [principled('M_FloorBase', (0.07, 0.17, 0.04), 0.9)])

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
        'cam': ((-20.0, 45.0, 22.0), (0.0, -55.0, 8.0), 62), 'crest': ((0.0, 20.0, 12.0), (0.0, -55.0, 6.0), 22), 'south': ((10.0, 0.0, 10.0), (-80.0, 0.0, 14.0), 50), 'corner': ((-40.0, 40.0, 22.0), (-75.0, -30.0, 16.0), 60), 'tower': ((30.0, -20.0, 8.0), (75.0, 60.0, 22.0), 60), 'east': ((0.0, 40.0, 10.0), (0.0, -90.0, 18.0), 66), 'west': ((10.0, -40.0, 10.0), (0.0, 90.0, 22.0), 66),
        'air': ((-300.0, -330.0, 250.0), (0.0, 0.0, 20.0), 40), 'out': ((40.0, 170.0, 4.0), (0.0, 100.0, 22.0), 62), 'north': ((-50.0, 0.0, 8.0), (100.0, 0.0, 16.0), 66),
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


ROOFS = [o for o in sc.objects if o.type == 'MESH' and o.users_collection[0].name == '04_Roof']
for o in (lines, goals, *ROOFS):
    o.hide_render = True
grass_light = bake_lightmap(grass, 704, 464)
grass.hide_render = True                 # the floor in full sun where the pitch lies on it
floor_light = bake_lightmap(floor, 900, 464)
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
    bx = np.tanh(np.sin(np.pi * X / 5.25) * 5)                                                     # mown across in bands (photos 2024-2026)
    return np.array((0.080, 0.205, 0.034), 'f') * (1 + 0.09 * bx + 0.05 * vnoise(H, W, 300, 300) + 0.03 * vnoise(H, W, 40, 40) + 0.03 * rng.normal(0, 1, (H, W)).astype('f'))[..., None]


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
pitch_img = finish('dc_pitch', alb, grass_light, H, W)
del alb, cov, X, Y
grass.data.materials.clear(); grass.data.materials.append(image_material('M_Pitch', pitch_img, 0.9))

# the floor picture: grass up to the wall round the field
H, W = 1300, 2048
X = (FX0 + (np.arange(W, dtype='f') + 0.5) / W * (FX1 - FX0))[None, :]
Y = (FY0 + (np.arange(H, dtype='f') + 0.5) / H * (FY1 - FY0))[:, None]
X, Y = np.broadcast_to(X, (H, W)), np.broadcast_to(Y, (H, W))
alb = grass_albedo(X, Y, H, W)
cov = line_alpha(X, Y, (FX1 - FX0) / W)[..., None]
alb = alb * (1 - cov) + np.array((0.80, 0.81, 0.78), 'f') * cov
floor_img = finish('dc_floor', alb, floor_light, H, W)
floor.data.materials.clear(); floor.data.materials.append(image_material('M_Floor', floor_img, 0.9))

skip = ('Pitch_Lines', 'StadiumGoals', 'Ground_Far', 'Buildings', 'Trees_', 'ScreenFace_', 'Hills')
export = [o for o in sc.objects if o.type == 'MESH' and not o.name.startswith(skip)]
for o in export + SCREEN_FACES + [goals, far_ground, buildings, far_trees, hills]:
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
target.name = 'EstadioDeportivoCali'
select_only([far_ground, buildings, far_trees, hills], far_ground)
bpy.ops.object.join()
backdrop = far_ground
backdrop.name = 'StadiumBackdrop'
bpy.context.view_layer.update()

SELF_LIT = {'M_Pitch', 'M_Floor', 'M_boards'}  # the LEDs light themselves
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


bake_light(target, fill=0.22)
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


