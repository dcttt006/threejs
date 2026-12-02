# Builds the Estadio Monumental Banco Pichincha (Isidro Romero Carbo, Guayaquil;
# Barcelona SC; Mortola and Viteri, 1987, enlarged 1992-93) from nothing and
# exports it for the game: real metres, the plan from OpenStreetMap, afternoon.
#   blender -b --factory-startup --python tools/monumental_build.py -- <out.blend> <out.glb> <texture dir> [quick [shot ...]]
# The facts (photos img/1-10.png of Dec 2026, the aerial photo, OSM, Commons, es.wikipedia):
#   - the north's stand is Enrique Pajarito Cantos (UN SOLO IDOLO, the crest, the
#     screen of 25 x 9 m), the south's Carlos Munoz Martinez (1925, the first crest)
#   - measured from photo 7 (camera solved from the pitch lines, errors 1-6 px): the
#     ends' lower steps from 1.1 m to 11.45 m, the fascia 13.3-14.5 m, the top 31.5 m,
#     33 m to each side at the front and 39 m at the top; the suites' bands at 15, 18, 21, 24 m
#   - the roof's front 60 m from the middle, its ends stepped back (aerial)
# Estimated: the roof's height (32-33 m), the long sides' tiers between those bands, the hills' heights.
# The frame: x towards the north end, y towards the west (the match camera's side, the benches).
import bpy, bmesh, math, os, random, sys, time, json, bisect
import numpy as np
from mathutils import Vector, Matrix

ARGS = sys.argv[sys.argv.index('--') + 1:]
OUT_BLEND, OUT_GLB, TEX_DIR = ARGS[:3]
QUICK = 'quick' in ARGS[3:]
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, 'monumental')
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
SEAT_W = 0.52
GAIN = 2.0
OSM = json.load(open(os.path.join(ASSETS, 'osm.json')))
SUN_AZ, SUN_EL = math.radians(150.0), math.radians(56.0)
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
PITCH_X, PITCH_Y = 55.0, 36.5
bm = bmesh.new()
f = bm.faces.new([bm.verts.new((x, y, 0)) for x, y in ((-PITCH_X, -PITCH_Y), (PITCH_X, -PITCH_Y), (PITCH_X, PITCH_Y), (-PITCH_X, PITCH_Y))])
uv = bm.loops.layers.uv.new('UVMap')
for l, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
    l[uv].uv = c
grass = new_obj('Pitch_Grass', bm, '01_Pitch', [principled('M_Grass', (0.06, 0.20, 0.045), 0.85)])
# ---------------------------------------------------------------- materials
def seat_mat(n, c):
    return image_material('M_Seat' + n, painted('mg_seat' + n, seat_tile(c)), 0.6)


def foliage_tex():
    t = np.ones((128, 128, 3), 'f') * np.array((0.055, 0.095, 0.03), 'f')
    return np.clip(t * (1 + 0.35 * vnoise(128, 128, 6, 6) + 0.2 * rng.normal(0, 1, (128, 128)).astype('f'))[..., None], 0, 1)


def city_tex():
    t = np.ones((96, 96, 3), 'f') * np.array((0.62, 0.56, 0.48), 'f'); yy, xx = np.mgrid[0:96, 0:96]
    t[((xx % 24) > 7) & ((xx % 24) < 15) & ((yy % 24) > 7) & ((yy % 24) < 18)] = (0.12, 0.12, 0.13)
    return t


def roof_under():
    t = np.ones((128, 128, 3), 'f') * np.array((0.060, 0.042, 0.036), 'f'); t[(np.arange(128) % 8) < 3] *= .7; t[:, (np.arange(128) % 64) < 4] = (.09, .07, .06)
    return t


def glass_tex():
    t = np.ones((64, 128, 3), 'f') * np.array((0.028, 0.032, 0.038), 'f'); t[:, (np.arange(128) % 32) < 2] = (.16, .16, .17); t[:4] = (.14, .14, .15)
    return t


YEL, YEL2, BLK, GREY, WHT, RED_S = range(6)
seat_cols = [seat_mat('Y', (0.86, 0.52, 0.010)), seat_mat('Y2', (0.80, 0.475, 0.008)), seat_mat('K', (0.03, 0.03, 0.034)), seat_mat('G', (0.40, 0.41, 0.42)), seat_mat('W', (0.66, 0.66, 0.65)), seat_mat('R', (0.42, 0.025, 0.04))]
conc = principled('M_Concrete', (0.36, 0.35, 0.33), 0.9); conc_dk = principled('M_ConcreteDark', (0.20, 0.195, 0.185), 0.9)
yellow = principled('M_Yellow', (0.82, 0.52, 0.012), 0.8); gold = principled('M_Gold', (0.58, 0.35, 0.03), 0.8); red = principled('M_Red', (0.50, 0.020, 0.035), 0.8)
black = principled('M_Black', (0.018, 0.017, 0.018), 0.8); dark = principled('M_Dark', (0.035, 0.034, 0.036), 0.9); brown = principled('M_Brown', (0.085, 0.030, 0.022), 0.8)
white_p = principled('M_White', (0.74, 0.74, 0.72), 0.7); steel = principled('M_Steel', (0.20, 0.19, 0.185), 0.5); roof_g = principled('M_RoofGrey', (0.085, 0.087, 0.092), 0.8)
lamp = principled('M_Lamp', (0.95, 0.95, 0.90), 0.3); stair_r = principled('M_StairRed', (0.36, 0.035, 0.05), 0.85)
under = image_material('M_RoofUnder', painted('mg_under', roof_under()), 0.9); glassm = image_material('M_Suites', painted('mg_glass', glass_tex()), 0.3)
IM = {n: image_material('M_' + n, load_asset(n + '.png'), 0.8) for n in ('low_n', 'low_s', 'up_n', 'up_s', 'sign_y', 'sign_b', 'sign_g', 'name_n', 'name_s', 'boards', 'facade', 'mural', 'crestwall', 'southsign', 'portal', 'ground')}
city = image_material('M_City', painted('mg_city', city_tex()), 0.9); foliage = image_material('M_Foliage', painted('mg_foliage', foliage_tex()), 0.95); trunk = principled('M_Trunk', (0.12, 0.09, 0.07), 0.9)
hillm = image_material('M_Hill', painted('mg_hill', foliage_tex() * np.array((1.5, 1.15, 1.2), 'f')), 0.95)
NET_G = alpha_material('M_Fence', mask_rgba('mg_fence', 32, 32, (0.4, 0.4, 0.4), lambda y, x: (((x % 8) < 1) | ((y % 8) < 1)) * 0.8 + 0.02), 0.6)

# ================================================================ the plan: each long side one curved path from the north's stand to the south's
def sq(a, b, n, th):
    c, s = math.cos(th), math.sin(th); r = (abs(c / a) ** n + abs(s / b) ** n) ** (-1 / n)
    return Vector((r * c, r * s, 0))


def curve(a, b, n, t0):
    # the part of a superellipse from y = t0's line to its mirror, in points by length
    pts = [sq(a, b, n, math.pi * k / 2000) for k in range(2001)]
    pts = [p for p in pts if p.y >= t0]
    cum = [0.0]
    for p, q in zip(pts, pts[1:]): cum.append(cum[-1] + (q - p).length)
    def at(f):
        s = f * cum[-1]; k = min(len(pts) - 2, bisect.bisect_right(cum, s) - 1)
        return pts[k].lerp(pts[k + 1], (s - cum[k]) / max(1e-6, cum[k + 1] - cum[k]))
    return at


FOOT, OUTER = curve(65.5, 50.0, 5.0, 34.0), curve(120.0, 99.8, 2.75, 38.0)
NN = 48                                                                     # a stairway every sixth node: 21 m apart (aerial)


class Path:
    def __init__(self, sgn):
        self.n = []
        for k in range(NN + 1):
            f = k / NN
            # the middles of both curves keep each other's bearing
            p, q = FOOT(f), OUTER(f)
            if sgn < 0: p, q = Vector((p.x, -p.y, 0)), Vector((q.x, -q.y, 0))
            self.n.append((p, (q - p).normalized(), (q - p).length))
        self.N = NN; self.sgn = sgn

    def P(self, i, u, d):
        (a, na, _), (b, nb, _) = self.n[i], self.n[i + 1]
        return (a + na * d).lerp(b + nb * d, u)

    def out(self, i): return self.n[i][1].lerp(self.n[i + 1][1], .5).normalized()

    def line(self, d, i0=0, i1=None):
        return [self.n[i][0] + self.n[i][1] * d for i in range(i0, (NN if i1 is None else i1) + 1)]


EAST, WEST = Path(-1), Path(1)
SEATS = {}


def seat_geo(bm, pa, pb, back, m, q):
    at = lambda t, h, k: pa[k].lerp(pb[k], t) + Vector((0, 0, h))
    face(bm, [at(.40, .42, 0), at(.40, .42, 1), at(.74, .42, 1), at(.74, .42, 0)], UPV, m, [(q, 0), (q + 1, 0), (q + 1, .45), (q, .45)])
    face(bm, [at(.74, .42, 0), at(.74, .42, 1), at(.80, .84, 1), at(.80, .84, 0)], -back, m, [(q, .45), (q + 1, .45), (q + 1, 1), (q, 1)])


def tier(name, path, rows, colour, gone=lambda p, k: False, every=6, z0=.3, off=3):
    st, se, sr = bmesh.new(), bmesh.new(), bmesh.new(); cnt = 0
    for k, (d0, d1, z) in enumerate(rows):
        zp = rows[k - 1][2] if k else z - z0
        for i in range(path.N):
            A0, A1, B0, B1 = path.P(i, 0, d0), path.P(i, 1, d0), path.P(i, 0, d1), path.P(i, 1, d1); L = (A1 - A0).length; nm = path.out(i)
            if not gone((A0 + A1) / 2, k):
                face(st, [(A0.x, A0.y, z), (A1.x, A1.y, z), (B1.x, B1.y, z), (B0.x, B0.y, z)], UPV, 0); face(st, [(A0.x, A0.y, zp), (A1.x, A1.y, zp), (A1.x, A1.y, z), (A0.x, A0.y, z)], -nm, 1)
            al, ar = (i + off) % every == 0, (i + 1 + off) % every == 0
            c0, c1 = (.75 / L if al else 0), 1 - (.75 / L if ar else 0)
            for ua, ub in ([(0, c0)] if al else []) + ([(c1, 1)] if ar else []):
                if gone(A0.lerp(A1, (ua + ub) / 2), k): continue
                f0, f1, g0, g1 = (q + Vector((0, 0, z + .012)) for q in (A0.lerp(A1, ua), A0.lerp(A1, ub), B0.lerp(B1, ua), B0.lerp(B1, ub))); m0, m1 = f0.lerp(g0, .5), f1.lerp(g1, .5); h = Vector((0, 0, (z - zp) / 2))
                face(sr, [f0, f1, m1, m0], UPV); face(sr, [m0 + h, m1 + h, g1 + h, g0 + h], UPV); face(sr, [m0, m1, m1 + h, m0 + h], -nm)
            us = (c1 - c0) * L; ns = max(1, round(us / SEAT_W)); pad = 0.0; sw = us / ns; zv = Vector((0, 0, z))
            for q in range(ns):
                ua, ub = c0 + q * sw / L, c0 + (q + 1) * sw / L; pm = A0.lerp(A1, (ua + ub) / 2)
                if gone(pm, k): continue
                seat_geo(se, [A0.lerp(A1, ua) + zv, A0.lerp(A1, ub) + zv], [B0.lerp(B1, ua) + zv, B0.lerp(B1, ub) + zv], nm, colour(pm, k, (k * 7 + i * 13 + q // 6) % 4), q); cnt += 1
    new_obj('Bowl_' + name, st, '02_Bowl', [conc, conc_dk]); new_obj('Seats_' + name, se, '03_Seats', seat_cols); new_obj('Stairs_' + name, sr, '02_Bowl', [stair_r]); SEATS[name] = cnt


# the lower tier (yellow, BSC in black, read from the pitch): 26 rows from 1.1 to 7.1 m
GL = {'B': ['111110', '110011', '110011', '111110', '110011', '110011', '111110'], 'S': ['011111', '110000', '110000', '011110', '000011', '000011', '111110'], 'C': ['011111', '110000', '110000', '110000', '110000', '110000', '011111']}


def low_colour(p, k, h):
    s = 1 if p.y < 0 else -1                                                  # the east is read from the west: left is north (+x)
    u = -p.x * s
    for c, x0 in (('B', -29.5), ('S', -8.0), ('C', 13.5)):                     # a letter between each two stairs (aerial)
        gx, gy = (u - x0 + (k - 12) * -.12) / 16.0 * 6, (23 - k) / 20.0 * 7
        if 0 <= gx < 6 and 0 <= gy < 7 and GL[c][int(gy)][int(gx)] == '1': return BLK
    return YEL if h else YEL2


def low_gone(p, k): return p.y > 0 and abs(p.x) < 2.2 and k < 5


LOW = [(.8 + .8 * k, 1.6 + .8 * k, 1.1 + .24 * k) for k in range(26)]
MID = [(24.4 + .8 * k, 25.2 + .8 * k, 8.8 + .265 * k) for k in range(14)]
for nm_, P_ in (('E', EAST), ('W', WEST)):
    tier('Low' + nm_, P_, LOW, low_colour, low_gone)
    tier('Mid' + nm_, P_, MID, lambda p, k, h: (GREY if abs(p.x) < 60 else WHT), every=3, off=0)

# ================================================================ the stands behind the goals: painted steps (photos 5-7, the solved camera)
def general(sgn, name):
    bm = bmesh.new()
    def slab(x0, dx, z0, dz, n, hw0, hw1, mat):
        for k in range(n):
            xa, xb = x0 + dx * k, x0 + dx * (k + 1); z = z0 + dz * k; ha, hb = hw0 + (hw1 - hw0) * k / n, hw0 + (hw1 - hw0) * (k + 1) / n
            va, vm, vb = k / n, (k + .32) / n, (k + 1) / n; seg = 12
            for s in range(seg):
                ua, ub = s / seg, (s + 1) / seg
                Y = lambda u, h: -sgn * (2 * u - 1) * h * 1.0
                # u runs left to right for a reader on the pitch looking at this end
                ya0, yb0, ya1, yb1 = Y(ua, ha) * -1 if False else Y(ua, ha), Y(ub, ha), Y(ua, hb), Y(ub, hb)
                face(bm, [(sgn * xa, ya0, z - dz), (sgn * xa, yb0, z - dz), (sgn * xa, yb0, z), (sgn * xa, ya0, z)], Vector((-sgn, 0, 0)), mat, [(ua, va), (ub, va), (ub, vm), (ua, vm)])
                face(bm, [(sgn * xa, ya0, z), (sgn * xa, yb0, z), (sgn * xb, yb1, z), (sgn * xb, ya1, z)], UPV, mat, [(ua, vm), (ub, vm), (ub, vb), (ua, vb)])
    slab(64.0, .81, 1.1, .2464, 42, 33.0, 36.5, 0)
    slab(98.3, .8, 14.5, .378, 45, 33.0, 39.2, 1)
    # red side walls of the lower one, red coping round the upper
    for sy in (-1, 1):
        for a in range(8):
            t0, t1 = a / 8, (a + 1) / 8; f = lambda t: (sgn * (64 + 34 * t), sy * (33.2 + 3.5 * t)); za, zb = 1.1 + 10.35 * t0, 1.1 + 10.35 * t1
            (x0, y0), (x1, y1) = f(t0), f(t1)
            face(bm, [(x0, y0, 0), (x1, y1, 0), (x1, y1, zb + .9), (x0, y0, za + .9)], Vector((0, -sy, 0)), 2); face(bm, [(x0, y0 + sy * .5, 0), (x1, y1 + sy * .5, 0), (x1, y1 + sy * .5, zb + .9), (x0, y0 + sy * .5, za + .9)], Vector((0, sy, 0)), 2)
            face(bm, [(x0, y0, za + .9), (x1, y1, zb + .9), (x1, y1 + sy * .5, zb + .9), (x0, y0 + sy * .5, za + .9)], UPV, 2)
            g = lambda t: (sgn * (98.3 + 36 * t), sy * (33.1 + 6.2 * t)); zc, zd = 14.5 + 17.0 * t0, 14.5 + 17.0 * t1; (x0, y0), (x1, y1) = g(t0), g(t1)
            for o, w in ((0, -sy), (.4, sy)):
                face(bm, [(x0, y0 + sy * o, zc - 1.5), (x1, y1 + sy * o, zd - 1.5), (x1, y1 + sy * o, zd + .7), (x0, y0 + sy * o, zc + .7)], Vector((0, w, 0)), 5 if sgn > 0 else 2)
            face(bm, [(x0, y0, zc + .7), (x1, y1, zd + .7), (x1, y1 + sy * .4, zd + .7), (x0, y0 + sy * .4, zc + .7)], UPV, 2)
        # the white block and the grey shaft at the fascia's ends
        abox(bm, sgn * 98.0, sgn * 99.0, sy * 32.6, sy * 36.0, 13.3, 14.7, 5, bottom=True)
        abox(bm, sgn * 97.5, sgn * 107.0, sy * 36.6, sy * 40.5, 0, 14.4, 4)
    X = sgn * 134.4
    face(bm, [(X, -39.2, 31.0), (X, 39.2, 31.0), (X, 39.2, 32.2), (X, -39.2, 32.2)], Vector((-sgn, 0, 0)), 2); face(bm, [(X, -39.2, 32.2), (X, 39.2, 32.2), (X + sgn * .5, 39.2, 32.2), (X + sgn * .5, -39.2, 32.2)], UPV, 2)
    # the fascia with its name, the dark gap under it with grey piers, the walk behind the lower one
    q = [(sgn * 98.0, sgn * 33, 13.3), (sgn * 98.0, -sgn * 33, 13.3), (sgn * 98.0, -sgn * 33, 14.6), (sgn * 98.0, sgn * 33, 14.6)]
    face(bm, q, Vector((-sgn, 0, 0)), 6, [(0, 0), (1, 0), (1, 1), (0, 1)])
    face(bm, [(sgn * 98, -33, 13.3), (sgn * 98, 33, 13.3), (sgn * 110, 33, 13.3), (sgn * 110, -33, 13.3)], -UPV, 4); face(bm, [(sgn * 98, -33, 14.6), (sgn * 98, 33, 14.6), (sgn * 98.4, 33, 14.6), (sgn * 98.4, -33, 14.6)], UPV, 3)
    face(bm, [(sgn * 98, -36.5, 11.45), (sgn * 98, 36.5, 11.45), (sgn * 106, 36.5, 11.45), (sgn * 106, -36.5, 11.45)], UPV, 4)
    for s in range(11): face(bm, [(sgn * 106, -33 + 6 * s, 11.4), (sgn * 106, -27 + 6 * s, 11.4), (sgn * 106, -27 + 6 * s, 13.4), (sgn * 106, -33 + 6 * s, 13.4)], Vector((-sgn, 0, 0)), 7)
    for y in range(-27, 28, 9): abox(bm, sgn * 100.0, sgn * 100.9, y - .5, y + .5, 11.4, 13.3, 4)
    # the two mouths low in the upper one, their yellow rails
    for sy in (-1, 1):
        abox(bm, sgn * 99.5, sgn * 103.5, sy * 20.2, sy * 25.2, 14.5, 15.0, 7); face(bm, [(sgn * 103.5, sy * 20.2, 14.8), (sgn * 103.5, sy * 25.2, 14.8), (sgn * 103.5, sy * 25.2, 16.6), (sgn * 103.5, sy * 20.2, 16.6)], Vector((-sgn, 0, 0)), 7)
        for z in (15.6, 16.6):
            tube(bm, Vector((sgn * 99.4, sy * 20.2, z)), Vector((sgn * 99.4, sy * 25.2, z)), .05, 8, 5, step=9)
        for y in (20.2, 25.2): tube(bm, Vector((sgn * 99.4, sy * y, 14.6)), Vector((sgn * 99.4, sy * y, 16.6)), .05, 8, 5, step=9); tube(bm, Vector((sgn * 99.4, sy * y, 16.6)), Vector((sgn * 103.5, sy * y, 16.9)), .05, 8, 5, step=9)
    # underneath and behind: the slab, its raking frame in black with yellow and red bands (photos 8, 9)
    face(bm, [(sgn * 98.3, -33, 13.2), (sgn * 98.3, 33, 13.2), (sgn * 134.9, 39.6, 30.4), (sgn * 134.9, -39.6, 30.4)], -UPV, 4)
    face(bm, [(sgn * 106.6, -36, 0), (sgn * 106.6, 36, 0), (sgn * 106.6, 36, 13.4), (sgn * 106.6, -36, 13.4)], Vector((sgn, 0, 0)), 3)
    for k in range(9):
        y = -38 + 9.5 * k; m = 2 if k in (0, 8) else 8
        obox(bm, Vector((sgn * 132.4, y, 14.2)), Vector((.12 * sgn, 0, 1)).normalized(), Vector((1, 0, -.12 * sgn)).normalized(), Vector((0, 1, 0)), 14.0, .8, .6, m)
        tube(bm, Vector((sgn * 131, y, 16)), Vector((sgn * 112, y, 4)), .45, 4, 4, step=9); tube(bm, Vector((sgn * 131, y, 27)), Vector((sgn * 106, y, 13)), .5, 4, 4, step=9); tube(bm, Vector((sgn * 106, y, 0)), Vector((sgn * 106, y, 13)), .5, 4, 4, step=9)
    for z in (4, 7.5, 11, 23.5, 26.5):
        x = sgn * (129.6 + z * .12)
        box(bm, (x, 0), (0, 1), 38.5, (1, 0), .25, z, z + 1.0, 3)
    for sy in (-1, 1):
        for z in (5.5, 9, 12.5, 16, 20, 24):
            box(bm, (sgn * 118, sy * 38), (1, 0), 12, (0, 1), .25, z * .8, z * .8 + .9, 3 if z != 12.5 else 2)
    x = sgn * 135.2
    face(bm, [(x, -sgn * 27, 13.5), (x, sgn * 27, 13.5), (x + sgn * .9, sgn * 27, 20.5), (x + sgn * .9, -sgn * 27, 20.5)], Vector((sgn, 0, 0)), 9, [(0, 0), (1, 0), (1, 1), (0, 1)])
    x = sgn * 135.1
    face(bm, [(x, -39.2, 29.6), (x, 39.2, 29.6), (x, 39.2, 32.2), (x, -39.2, 32.2)], Vector((sgn, 0, 0)), 8)
    face(bm, [(x + sgn * .05, -sgn * 17, 29.8), (x + sgn * .05, sgn * 17, 29.8), (x + sgn * .05, sgn * 17, 32.0), (x + sgn * .05, -sgn * 17, 32.0)], Vector((sgn, 0, 0)), 10, [(0, 0), (1, 0), (1, 1), (0, 1)])
    new_obj('General_' + name, bm, '03_Seats', [IM['low_' + name], IM['up_' + name], red, yellow, conc, white_p, IM['name_' + name], dark, black, IM['mural'], IM['southsign']])


general(1, 'n'); general(-1, 's')

# ================================================================ the long sides' walls, the suites
WM = [conc, conc_dk, red, yellow, gold, white_p, black, glassm, IM['sign_b'], IM['sign_y'], IM['facade'], brown, steel, IM['boards'], dark, IM['crestwall'], IM['sign_g']]
bm = bmesh.new()


def strip(P_, d, z0, z1, mat, inward=True, ulen=None, i0=0, i1=None, d2=None, flip=False):
    pts, q2 = P_.line(d, i0, i1), P_.line(d if d2 is None else d2, i0, i1); s = 0.0
    for k, (a, b) in enumerate(zip(pts, pts[1:])):
        L = (b - a).length; nm = P_.out(i0 + k) * (-1 if inward else 1)
        uv = None
        if ulen:
            ua, ub = s / ulen, (s + L) / ulen
            if (b - a).dot((-nm).cross(UPV)) < 0: ua, ub = -ua, -ub
            uv = [(ua, 0), (ub, 0), (ub, 1), (ua, 1)]
        face(bm, [(a.x, a.y, z0), (b.x, b.y, z0), (q2[k + 1].x, q2[k + 1].y, z1), (q2[k].x, q2[k].y, z1)], nm, mat, uv); s += L


def flat(P_, d0, d1, z, mat, want, z1=None, i0=0, i1=None):
    A, B = P_.line(d0, i0, i1), P_.line(d1, i0, i1); z1 = z if z1 is None else z1
    for (a, b), (c, d) in zip(zip(A, A[1:]), zip(B, B[1:])):
        for s in range(3):
            g = lambda t, p, q: p.lerp(q, t); ta, tb = s / 3, (s + 1) / 3
            zA, zB = z + (z1 - z) * ta, z + (z1 - z) * tb
            p0, p1, p2, p3 = g(ta, a, c), g(ta, b, d), g(tb, b, d), g(tb, a, c)
            face(bm, [(p0.x, p0.y, zA), (p1.x, p1.y, zA), (p2.x, p2.y, zB), (p3.x, p3.y, zB)], want, mat)


for P_ in (EAST, WEST):
    # the wall round the pitch, its boards on the red; the walk behind the lower tier and the black ESTADIO BANCO PICHINCHA band
    for i in range(NN):
        a, b = P_.P(i, 0, 0), P_.P(i, 1, 0)
        if P_.sgn > 0 and abs((a.x + b.x) / 2) < 2.6: continue
        face(bm, [(a.x, a.y, 0), (b.x, b.y, 0), (b.x, b.y, 1.2), (a.x, a.y, 1.2)], -P_.out(i), 2)
    flat(P_, 0, .8, 1.2, 0, UPV)
    for ia, ib in (((0, NN),) if P_.sgn < 0 else ((0, NN // 2 - 1), (NN // 2 + 1, NN))):
        strip(P_, -.06, .12, 1.02, 13, ulen=48, i0=ia, i1=ib)
    flat(P_, 21.6, 24.0, 7.1, 0, UPV)
    if P_.sgn > 0:
        for w in (-1, 1): abox(bm, w * 2.2, w * 4.6, 49.7, 50.6, 0, 1.2, 2)
    strip(P_, 23.9, 7.1, 7.7, 6); strip(P_, 23.9, 7.7, 9.0, 8, ulen=20.0); flat(P_, 23.9, 24.5, 9.0, 6, UPV); strip(P_, 24.45, 7.1, 9.0, 6, inward=False)
    strip(P_, 35.8, 12.2, 14.2, 3)                                             # the yellow wall behind the seats
    floors = (14.2, 17.3, 20.1, 23.1)
    for k, z in enumerate(floors):
        zt = floors[k + 1] - .1 if k < 3 else 26.4
        strip(P_, 36.0, z, z + 1.15, 9 if k == 0 else 5 if k == 1 else 4, ulen=14.0 if k == 0 else None)
        for i in range(NN + 1):                                               # the suites' partitions
            c = P_.n[i][0] + P_.n[i][1] * 38.4; box(bm, (c.x, c.y), P_.n[i][1], 2.1, Vector((-P_.n[i][1].y, P_.n[i][1].x, 0)), .12, z, zt, 14, top=False, bottom=False)
        for i in range(NN):                                                    # a row of dark chairs on each balcony
            a, b = P_.P(i, .08, 37.2), P_.P(i, .92, 37.2); nm = P_.out(i)
            face(bm, [a + UPV * (z + .1), b + UPV * (z + .1), b + UPV * (z + 1.35), a + UPV * (z + 1.35)], -nm, 6)
            face(bm, [a + UPV * (z + 1.35), b + UPV * (z + 1.35), b + nm * .5 + UPV * (z + 1.35), a + nm * .5 + UPV * (z + 1.35)], UPV, 6)
        flat(P_, 36.0, 40.5, z + .1, 14, UPV); strip(P_, 40.5, z, zt, 7, ulen=6.0); flat(P_, 36.0, 40.5, zt, 14, -UPV)
    strip(P_, 36.0, 26.2, 27.3, 6)
    # outside: the facade's bays, the brown eave over it
    strip(P_, 47.5, 0, 24.5, 10, inward=False, ulen=6.0)
    strip(P_, 47.5, 24.5, 30.0, 11, inward=False, d2=51.5); strip(P_, 51.5, 30.0, 32.2, 11, inward=False); strip(P_, 51.5, 30.0, 32.2, 11)
    # the ends: closing walls, a dark lattice shaft and the tall panel beside it (red in the east, black in the west)
    for e in (0, NN):
        p, n_, _ = P_.n[e]; sx = 1 if p.x > 0 else -1
        for d0, d1, z0, z1 in ((0, 24, 0, 8.2), (24, 36, 0, 14.2), (36, 47.5, 0, 27.0)):
            a, b = p + n_ * d0, p + n_ * d1
            for w in (-1, 1):
                t_ = Vector((-n_.y, n_.x, 0)) * w
                face(bm, [(a.x, a.y, z0), (b.x, b.y, z0), (b.x, b.y, z1), (a.x, a.y, min(z1, 8.2 if d0 == 24 else 1.2 if d0 == 0 else z1))], t_, 1)
        c = p + n_ * 35.0; box(bm, (c.x, c.y), n_, 1.5, (-n_.y, n_.x), 1.0, 0, 31.5, 14)
        t = Vector((-n_.y, n_.x, 0)) * (1 if sx * Vector((-n_.y, n_.x, 0)).y * P_.sgn < 0 else -1)
        c2 = p + n_ * 38.5 + t * 1.4; box(bm, (c2.x, c2.y), n_, 2.4, t, .35, 15.5, 32.0, 2 if P_.sgn < 0 else 14)
new_obj('Walls', bm, '02_Bowl', WM)

# ================================================================ the roof of both long sides: 40 m over the stand, narrower at its ends (aerial)
RF, RU = bmesh.new(), bmesh.new(); bm = bmesh.new()
IN, IW = 10, NN - 10                                                         # the wide middle between these nodes
rd = lambda i: 10.5 if IN <= i <= IW else 25.0
Z_F, Z_B = 32.8, 31.6
for P_ in (EAST, WEST):
    for i in range(NN):
        d0 = 10.5 if IN <= i < IW else 25.0
        for s in range(6):
            da, db = d0 + (51.5 - d0) * s / 6, d0 + (51.5 - d0) * (s + 1) / 6; za, zb = Z_F + (Z_B - Z_F) * s / 6, Z_F + (Z_B - Z_F) * (s + 1) / 6
            q = [P_.P(i, 0, da) + UPV * za, P_.P(i, 1, da) + UPV * za, P_.P(i, 1, db) + UPV * zb, P_.P(i, 0, db) + UPV * zb]
            face(RF, q, UPV, 0 if s < 5 else 1); face(RU, [v - UPV * .25 for v in q], -UPV, 0, [(v.x / 4, v.y / 4) for v in q])
        a, b = P_.P(i, 0, d0), P_.P(i, 1, d0); nm = P_.out(i)
        for w, o in ((-1, 0), (1, .25)):
            face(RF, [a + nm * o + UPV * (Z_F - 1.7), b + nm * o + UPV * (Z_F - 1.7), b + nm * o + UPV * (Z_F + .25), a + nm * o + UPV * (Z_F + .25)], nm * w, 1)
        # the trusses, the struts down to the suites, lamps along the ends' edge
        p0, p1 = P_.n[i][0] + P_.n[i][1] * d0, P_.n[i][0] + P_.n[i][1] * 47.0
        hi = [p0.lerp(p1, f) + UPV * (Z_F - .4 - f) for f in (0, .2, .4, .6, .8, 1)]; lo = [p0.lerp(p1, f) + UPV * (Z_F - 1.6 - 3.0 * f ** .7) for f in (0, .2, .4, .6, .8, 1)]
        for k in range(5):
            tube(bm, lo[k], lo[k + 1], .12, 0, 4, step=12); tube(bm, hi[k] if k % 2 else lo[k], lo[k + 1] if k % 2 else hi[k + 1], .09, 0, 4, step=12)
        pc = P_.n[i][0] + P_.n[i][1] * 36.2
        tube(bm, pc + UPV * 27, pc + UPV * 31.5, .2, 0, 5, step=9); tube(bm, pc + UPV * 27, pc - P_.n[i][1] * 7 + UPV * 30, .12, 0, 4, step=12)
        if d0 > 20:
            for s in range(2):
                c = P_.P(i, (s + .5) / 2, d0) + UPV * (Z_F - .6) - nm * .3
                fw = (-nm - UPV * .8).normalized(); sd = Vector((-nm.y, nm.x, 0)); u_ = sd.cross(fw)
                face(bm, [c - sd * .35 - u_ * .35, c + sd * .35 - u_ * .35, c + sd * .35 + u_ * .35, c - sd * .35 + u_ * .35], fw, 1)
        else:
            c = P_.P(i, .5, d0) + UPV * (Z_F - 2.0); fw = (-nm - UPV).normalized(); sd = Vector((-nm.y, nm.x, 0)); u_ = sd.cross(fw)
            face(bm, [c - sd * .45 - u_ * .35, c + sd * .45 - u_ * .35, c + sd * .45 + u_ * .35, c - sd * .45 + u_ * .35], fw, 1)
    for i in (IN, IW):                                                         # the step's face
        n_ = P_.n[i]; a, b = n_[0] + n_[1] * 10.5, n_[0] + n_[1] * 25.0
        for w in (-1, 1): face(RF, [a + UPV * (Z_F - 1.7), b + UPV * (Z_F - 1.7), b + UPV * (Z_F + .25), a + UPV * (Z_F + .25)], Vector((w, 0, 0)), 1)
    for e in (0, NN):
        n_ = P_.n[e]; a, b = n_[0] + n_[1] * 25.0, n_[0] + n_[1] * 51.5
        for w in (-1, 1): face(RF, [a + UPV * (Z_F - 1.7), b + UPV * (Z_B - 1.7), b + UPV * (Z_B + .25), a + UPV * (Z_F + .25)], Vector((-n_[1].y, n_[1].x, 0)) * w, 1)
    # the yellow signs at both ends of the middle's edge (photos 5, 6, 8), the grey one over the west's entrance outside
    for i0 in (IN, IW - 4):
        a, b = P_.n[i0][0] + P_.n[i0][1] * 10.3, P_.n[i0 + 4][0] + P_.n[i0 + 4][1] * 10.3; nm = -P_.out(i0 + 2)
        if (b - a).dot((-nm).cross(UPV)) < 0: a, b = b, a
        face(RF, [a + UPV * (Z_F - 1.2), b + UPV * (Z_F - 1.2), b + UPV * (Z_F + 1.2), a + UPV * (Z_F + 1.2)], nm, 2, [(0, 0), (1, 0), (1, 1), (0, 1)]); face(RF, [a - nm * .2 + UPV * (Z_F - 1.2), b - nm * .2 + UPV * (Z_F - 1.2), b - nm * .2 + UPV * (Z_F + 1.2), a - nm * .2 + UPV * (Z_F + 1.2)], -nm, 1)
def picture(bm, P_, d, i0, i1, z0, z1, mat, inward):
    # one picture along the curve, read from the side it faces
    pts = P_.line(d, i0, i1); n = len(pts) - 1
    for k in range(n):
        a, b = pts[k], pts[k + 1]; nm = P_.out(i0 + k) * (-1 if inward else 1); ua, ub = k / n, (k + 1) / n
        if (b - a).dot((-nm).cross(UPV)) < 0: ua, ub = 1 - ua, 1 - ub
        face(bm, [a + UPV * z0, b + UPV * z0, b + UPV * z1, a + UPV * z1], nm, mat, [(ua, 0), (ub, 0), (ub, 1), (ua, 1)])


picture(RF, WEST, 51.9, NN // 2 - 5, NN // 2 + 5, 29.9, 33.6, 3, False)
picture(RF, EAST, 51.9, NN // 2 - 5, NN // 2 + 5, 29.9, 33.6, 3, False)
new_obj('Roof_Top', RF, '04_Roof', [roof_g, brown, IM['sign_y'], IM['sign_g']]); new_obj('Roof_Under', RU, '04_Roof', [under]); new_obj('Trusses', bm, '04_Roof', [steel, lamp])
print('SEATS', SEATS, sum(SEATS.values()))

# ================================================================ the screen over the north: 25 x 9 m in its black frame, boards beside it (photos 5, 7)
live = principled('M_LiveScreen', (1, 1, 1), 0.4, (0.1, 0.1, 0.1), 1.0)
bm, sf = bmesh.new(), bmesh.new()
X0 = 135.8
abox(bm, X0 + .1, X0 + 1.6, -14.4, 14.4, 33.2, 44.6, 0, bottom=True)
face(sf, [(X0, 12.5, 34.4), (X0, -12.5, 34.4), (X0, -12.5, 43.4), (X0, 12.5, 43.4)], Vector((-1, 0, 0)), 0, [(0, 1 - 576 / 1024), (1, 1 - 576 / 1024), (1, 1), (0, 1)])
for y in (-11, -4, 4, 11): tube(bm, Vector((X0 + 1, y, 24)), Vector((X0 + 1, y, 34)), .35, 1, 6, step=9)
for y in (-24, -19, 19): 
    face(bm, [(X0, y + 2.6, 34), (X0, y - 2.6, 34), (X0, y - 2.6, 37), (X0, y + 2.6, 37)], Vector((-1, 0, 0)), 2); abox(bm, X0 + .05, X0 + .3, y - 2.6, y + 2.6, 34, 37, 0); tube(bm, Vector((X0 + .5, y, 28)), Vector((X0 + .5, y, 34)), .15, 1, 5, step=9)
new_obj('ScreenFrame', bm, '04_Roof', [black, steel, white_p]); SCREEN_FACES = [new_obj('ScreenFace_0', sf, '04_Roof', [live])]

# ================================================================ round the pitch: the boards, the benches, the tunnel
bm, gl = bmesh.new(), bmesh.new(); V = lambda x, y, z=0: Vector((x, y, z))


def board(a, b, nm, z0, h, mat=0):
    if (b - a).dot((-nm).cross(UPV)) < 0: a, b = b, a
    L = (b - a).length; n = max(1, math.ceil(L / 4))
    for k in range(n):
        p, q = a.lerp(b, k / n), a.lerp(b, (k + 1) / n); ua, ub = L * k / n / 48, L * (k + 1) / n / 48; o = -nm * .3
        face(bm, [p + UPV * z0, q + UPV * z0, q + UPV * (z0 + h), p + UPV * (z0 + h)], nm, mat, [(ua, 0), (ub, 0), (ub, 1), (ua, 1)]); face(bm, [p + o + UPV * z0, q + o + UPV * z0, q + o + UPV * (z0 + h), p + o + UPV * (z0 + h)], -nm, 1); face(bm, [p + UPV * (z0 + h), q + UPV * (z0 + h), q + o + UPV * (z0 + h), p + o + UPV * (z0 + h)], UPV, 1)


board(V(-50, -39.0), V(50, -39.0), V(0, 1), 0, .95); board(V(-57.5, -31), V(-57.5, 31), V(1, 0), 0, .95); board(V(57.5, -31), V(57.5, 31), V(-1, 0), 0, .95)
for sgn in (-1, 1):
    board(V(sgn * 63.6, -32.6), V(sgn * 63.6, 32.6), V(-sgn, 0), .1, .95); face(bm, [(sgn * 63.8, -33, 0), (sgn * 63.8, 33, 0), (sgn * 63.8, 33, 1.1), (sgn * 63.8, -33, 1.1)], Vector((-sgn, 0, 0)), 2)
    # the benches, west: long grey shelters, their seats (photo 6)
    x0, x1 = sorted((sgn * 11, sgn * 28))
    abox(bm, x0, x1, 43.2, 46.0, 0, .12, 3); abox(bm, x0, x1, 45.8, 46.0, 0, 2.0, 3)
    face(bm, [(x0, 42.8, 2.35), (x1, 42.8, 2.35), (x1, 44.9, 2.55), (x0, 44.9, 2.55)], UPV, 4); face(bm, [(x0, 42.8, 2.3), (x1, 42.8, 2.3), (x1, 44.9, 2.5), (x0, 44.9, 2.5)], -UPV, 3); face(bm, [(x0, 44.9, 2.55), (x1, 44.9, 2.55), (x1, 46.0, 1.5), (x0, 46.0, 1.5)], Vector((0, 1, 1)), 4); face(bm, [(x0, 44.85, 2.5), (x1, 44.85, 2.5), (x1, 45.95, 1.45), (x0, 45.95, 1.45)], Vector((0, -1, -1)), 3)
    for k in range(5):
        x = x0 + (x1 - x0) * k / 4; tube(bm, V(x, 42.9), V(x, 42.9, 2.35), .05, 5, 5, step=9)
    for k in range(int((x1 - x0 - .6) / .65)):
        c = V(x0 + .6 + k * .65, 44.6); obox(bm, c + UPV * .45, V(1, 0), V(0, 1), UPV, .27, .25, .06, 6); obox(bm, c + V(0, .26, .85), V(1, 0), V(0, 1), UPV, .27, .05, .4, 6)
abox(bm, -2.2, 2.2, 46.0, 54.0, 0, .05, 7); face(bm, [(-2.2, 52.5, 0), (2.2, 52.5, 0), (2.2, 52.5, 3.2), (-2.2, 52.5, 3.2)], V(0, -1), 8)
for s in (-1, 1): face(bm, [(s * 2.2, 47.5, 0), (s * 2.2, 53, 0), (s * 2.2, 53, 3.2), (s * 2.2, 47.5, 1.4)], V(-s, 0), 7)
face(bm, [(-2.4, 50.5, 2.5), (2.4, 50.5, 2.5), (2.4, 54.2, 3.2), (-2.4, 54.2, 3.2)], UPV, 4)
new_obj('Boards', bm, '02_Bowl', [IM['boards'], black, red, conc_dk, white_p, steel, seat_cols[YEL], yellow, dark])

# ================================================================ outside: the west's entrance (photo 10), the east's bridge (aerial), the black crest wall
STREET_Z = 0.0; bm = bmesh.new()
for s in (-1, 1): abox(bm, s * 5, s * 10.5, 99, 108, 0, 9.5, 0); abox(bm, s * 5.2, s * 5.9, 108, 122, 0, 2.2, 0); face(bm, [(s * 9.6, 108.06, 3), (s * 6.0, 108.06, 3), (s * 6.0, 108.06, 7), (s * 9.6, 108.06, 7)], V(0, 1), 3, [(0, 0), (1, 0), (1, 1), (0, 1)])
abox(bm, -5, 5, 99, 108, 7.2, 10.5, 0, bottom=True); face(bm, [(4.4, 108.06, 8), (-4.4, 108.06, 8), (-4.4, 108.06, 9.7), (4.4, 108.06, 9.7)], V(0, 1), 2, [(0, 0), (1, 0), (1, 1), (0, 1)])
face(bm, [(-5, 101, 0), (5, 101, 0), (5, 101, 7.2), (-5, 101, 7.2)], V(0, 1), 1)
for k in range(12): abox(bm, -5, 5, 108, 108 + .9 * (12 - k), 2.4 * k / 12, 2.4 * (k + 1) / 12, 4)
for x in (-34, 34): abox(bm, x - 5, x + 5, 99, 104, 3.5, 8.5, 0, bottom=True); abox(bm, x - 4, x + 4, 104, 104.2, 5, 7.2, 1)
abox(bm, -2.5, 2.5, -128, -100, 6.2, 7.2, 5, bottom=True)
for s in (-1, 1): abox(bm, s * 2.5, s * 2.8, -128, -100, 7.2, 8.2, 5)
for y in (-124, -112): abox(bm, -.6, .6, y - .6, y + .6, 0, 6.2, 4)
for P_, i, mat in ((EAST, 40, 3), (WEST, 40, 3), (EAST, 8, 3), (WEST, 8, 3)):
    picture(bm, P_, 47.9, i - 2, i + 2, 0.5, 24.0, mat, False)
new_obj('Entrances', bm, '05_Outside', [yellow, black, IM['portal'], IM['crestwall'], conc, white_p])
G_HALF = 320.0; AP = 190.0; G_Z = 0.0


def ground_cells(bm, x0, x1, y0, y1, step, skip):
    for ix in range(round((x1 - x0) / step)):
        for iy in range(round((y1 - y0) / step)):
            xa, xb, ya, yb = x0 + ix * step, x0 + (ix + 1) * step, y0 + iy * step, y0 + (iy + 1) * step
            if skip(xa, xb, ya, yb): continue
            q = [(xa, ya), (xb, ya), (xb, yb), (xa, yb)]; face(bm, [(x, y, G_Z) for x, y in q], UPV, 0, [((x + G_HALF) / (2 * G_HALF), (y + G_HALF) / (2 * G_HALF)) for x, y in q])


inside = lambda x, y: abs(x / 106) ** 3 + abs(y / 92) ** 3 < 1
bm = bmesh.new(); ground_cells(bm, -AP, AP, -AP, AP, 5.0, lambda xa, xb, ya, yb: all(inside(x, y) for x in (xa, xb) for y in (ya, yb))); new_obj('Ground', bm, '05_Outside', [IM['ground']])
trng = random.Random(1925)


def tree(bm, x, y, z, h, r):
    tube(bm, V(x, y, z), V(x, y, z + h * .6), .22, 0, 5, step=9); res = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
    bmesh.ops.scale(bm, vec=Vector((r, r, h * .32)), verts=res['verts']); bmesh.ops.translate(bm, vec=V(x, y, z + h * .72), verts=res['verts']); uvl = bm.loops.layers.uv.verify()
    for f_ in {f_ for v_ in res['verts'] for f_ in v_.link_faces}:
        f_.material_index = 1
        for l in f_.loops: l[uvl].uv = (l.vert.co.x / 6, (l.vert.co.y + l.vert.co.z) / 6)


def hill(x, y):
    # the hills behind the north's stand and to the east (photos 4, 5, 8; heights estimated)
    n = max(0.0, (x - 225) / 95); e = max(0.0, (-y - 205) / 115) * (1 if x > -60 else max(0, 1 + (x + 60) / 120))
    t = min(1.0, max(n, e, math.hypot(n, e) * .9))
    return 62 * t * t * (3 - 2 * t) * (1 + .18 * math.sin(x * .021 + 1) * math.cos(y * .017)) if t > 0 else 0.0


near_t, far_t, hb = bmesh.new(), bmesh.new(), bmesh.new()
for ix in range(64):
    for iy in range(64):
        x0, x1, y0, y1 = -320 + ix * 10, -310 + ix * 10, -320 + iy * 10, -310 + iy * 10
        zs = [hill(x, y) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        if max(zs) > .2: face(hb, [(x0, y0, zs[0] + .05), (x1, y0, zs[1] + .05), (x1, y1, zs[2] + .05), (x0, y1, zs[3] + .05)], UPV, 0, [(x0 / 20, y0 / 20), (x1 / 20, y0 / 20), (x1 / 20, y1 / 20), (x0 / 20, y1 / 20)])
for ix in range(84):
    for iy in range(84):
        x, y = -315 + (ix + trng.random()) * 7.5, -315 + (iy + trng.random()) * 7.5; z = hill(x, y); wood = z > 1 or any(inside_poly(x, y, g) for g in OSM['park'])
        if not wood or trng.random() > .62 or (abs(x / 150) ** 2.6 + abs(y / 130) ** 2.6 < 1): continue
        if any(inside_poly(x, y, p['pts']) for p in OSM['pitches']) or any(inside_poly(x, y, b['pts']) for b in OSM['buildings']): continue
        tree(near_t if max(abs(x), abs(y)) < AP else far_t, x, y, z, trng.uniform(8, 14), trng.uniform(2.8, 4.6))
for k in range(26):                                                            # palms by the west's entrance and the south
    x, y = (trng.uniform(-120, 120), trng.uniform(128, 150)) if k < 16 else (trng.uniform(-170, -150), trng.uniform(-60, 60)); tube(near_t, V(x, y), V(x, y, 7), .18, 0, 6, step=9)
    for a in range(8):
        t = math.pi * a / 4; face(near_t, [V(x, y, 7), V(x + 1.2 * math.cos(t - .2), y + 1.2 * math.sin(t - .2), 7.5), V(x + 2.6 * math.cos(t), y + 2.6 * math.sin(t), 6.4), V(x + 1.2 * math.cos(t + .2), y + 1.2 * math.sin(t + .2), 7.5)], UPV, 1, [(0, 0), (.3, 0), (.5, .5), (0, .3)])
new_obj('Trees', near_t, '05_Outside', [trunk, foliage]); far_trees = new_obj('Trees_Far', far_t, '06_Backdrop', [trunk, foliage]); hills = new_obj('Hills_Far', hb, '06_Backdrop', [hillm])
bm = bmesh.new(); ground_cells(bm, -G_HALF, G_HALF, -G_HALF, G_HALF, 10.0, lambda xa, xb, ya, yb: -AP <= xa and xb <= AP and -AP <= ya and yb <= AP); far_ground = new_obj('Ground_Far', bm, '06_Backdrop', [IM['ground']])
bm = bmesh.new()
for b in OSM['buildings']:
    pts = b['pts'][:-1] if b['pts'][0] == b['pts'][-1] else b['pts']
    cx_, cy_ = sum(x for x, _ in pts) / len(pts), sum(y for _, y in pts) / len(pts)
    if len(pts) < 3 or max(max(abs(x), abs(y)) for x, y in pts) > G_HALF - 2 or abs(cx_ / 146) ** 2.6 + abs(cy_ / 118) ** 2.6 < 1: continue
    try: h = float(b.get('height') or 0) or float(b.get('levels') or 2) * 3.0 + 1
    except ValueError: h = 7
    sa = sum(pts[k][0] * pts[(k + 1) % len(pts)][1] - pts[(k + 1) % len(pts)][0] * pts[k][1] for k in range(len(pts))); z0 = hill(cx_, cy_)
    for k in range(len(pts)):
        a_, c_ = pts[k], pts[(k + 1) % len(pts)]; Lw = math.hypot(c_[0] - a_[0], c_[1] - a_[1]); face(bm, [(*a_, z0), (*c_, z0), (*c_, z0 + h), (*a_, z0 + h)], Vector((c_[1] - a_[1], a_[0] - c_[0], 0)) * (1 if sa > 0 else -1), 0, [(0, 0), (Lw / 12, 0), (Lw / 12, h / 12), (0, h / 12)])
    f = face(bm, [(x, y, z0 + h) for x, y in pts], UPV, 1); bmesh.ops.triangulate(bm, faces=[f], quad_method='BEAUTY', ngon_method='EAR_CLIP')
buildings = new_obj('Buildings', bm, '06_Backdrop', [city, white_p]); far_rail = None
FLOOR_Z = -0.05; FX0, FX1, FY0, FY1 = -70.0, 70.0, -54.0, 56.0
bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); f = bm.faces.new([bm.verts.new((x, y, FLOOR_Z)) for x, y in ((FX0, FY0), (FX1, FY0), (FX1, FY1), (FX0, FY1))])
for l, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv].uv = c
floor = new_obj('Floor', bm, '01_Pitch', [principled('M_FloorBase', (0.06, 0.16, 0.04), 0.9)])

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
        'p7': ((-0.3, 1.8, 10.1), (64.0, 1.0, 11.0), 36.3),               # photo 7: the solved camera
        'p6': ((4.0, 45.0, 4.5), (-62.0, -16.0, 8.0), 46), 'p5': ((8.0, 18.0, 2.4), (90.0, -10.0, 12.0), 46), 'p8': ((-70.0, 190.0, 80.0), (-10.0, -10.0, 10.0), 42), 'p2': ((-240.0, 150.0, 130.0), (0.0, 0.0, 0.0), 40), 'p10': ((-12.0, 150.0, 5.0), (0.0, 100.0, 14.0), 60), 'p9': ((-165.0, 0.0, 6.0), (-130.0, 0.0, 18.0), 60), 'top': ((0.0, 0.0, 480.0), (0.0, 0.1, 0.0), 40), 'east': ((0.0, 30.0, 8.0), (0.0, -60.0, 14.0), 66), 'west': ((0.0, -30.0, 8.0), (0.0, 60.0, 14.0), 66),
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
floor_light = bake_lightmap(floor, 900, 707)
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
    # mown in broad bands along and across (photos 5, 7)
    bands = np.tanh(np.sin(np.pi * Y / 8.0) * 5) * .6 + np.tanh(np.sin(np.pi * X / 13.1) * 5) * .4
    return np.array((0.085, 0.215, 0.030), 'f') * (1 + 0.10 * bands + 0.06 * vnoise(H, W, 300, 300) + 0.03 * vnoise(H, W, 40, 40) + 0.03 * rng.normal(0, 1, (H, W)).astype('f'))[..., None]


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

# the floor picture: the same grass out to the wall, the technical areas' dashes (photo 6)
H, W = 1100, 1400
X = (FX0 + (np.arange(W, dtype='f') + 0.5) / W * (FX1 - FX0))[None, :]
Y = (FY0 + (np.arange(H, dtype='f') + 0.5) / H * (FY1 - FY0))[:, None]
X, Y = np.broadcast_to(X, (H, W)), np.broadcast_to(Y, (H, W))
alb = grass_albedo(X, Y, H, W).copy() * .92
for s in (-1, 1):
    for line in ((np.abs(Y - 36.6) < .08) & (s * X > 9) & (s * X < 30) & ((X % 2.4) < 1.4), (np.abs(s * X - 9) < .08) & (Y > 36.6) & (Y < 42), (np.abs(s * X - 30) < .08) & (Y > 36.6) & (Y < 42)): alb[line] = .75
floor_img = finish('ar_floor', alb, floor_light, H, W)
floor.data.materials.clear(); floor.data.materials.append(image_material('M_Floor', floor_img, 0.9))

skip = ('Pitch_Lines', 'StadiumGoals', 'Ground_Far', 'Buildings', 'Trees_', 'ScreenFace_', 'Scoreboard_', 'Banners', 'Hills_Far', 'RoofLid')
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
target.name = 'MonumentalGuayaquil'
select_only([far_ground, buildings, far_trees, hills], far_ground)
bpy.ops.object.join()
backdrop = far_ground
backdrop.name = 'StadiumBackdrop'
bpy.context.view_layer.update()

SELF_LIT = {'M_Pitch', 'M_Floor', 'M_Lamp'}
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


