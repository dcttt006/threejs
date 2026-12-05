# Builds Gillette Stadium (Foxborough, 2002, HOK; 'Boston Stadium' at the World Cup of 2026) from nothing
# and exports it for the game.
#   blender -b --factory-startup --python tools/gillette_build.py -- <out.blend> <out.glb> <texture dir> [quick [shot ...]]
# Made without the user's photos, from the free ones on Wikimedia Commons (the World Cup's England -
# Ghana, Haiti - Scotland and Iraq - Norway there; the outside and the lighthouse), OSM and what is
# written about it:
#   - the lower tier's front from OSM (the stadium's inner ring, 129 x 89 m), the field, the
#     lighthouse's place; the upper tier a horseshoe open to the north (photos)
#   - the north end's curved screen of 2023, 370 x 60 ft, under the lighthouse (Daktronics, CBS), the
#     south end's of 2021, about 220 x 53 ft (CBS, Daktronics), under the banners (photos)
#   - the World Cup's photos: the blue ribbons with BOSTON in gold between the clubs' and the suites'
#     glass, blue seats, the floodlights on arms along the upper tier's rim; the north screen's
#     layout (the first team's flag, the match, the score strip, the match, the second team's flag)
# Estimated: the rows and their rise, the heights of the storeys, the upper tier's ends, the screens'
# heights, the lighthouse's storeys (22 storeys: about 67 m), the building behind the south screen.
# The frame: x along the field towards the north end (17.7 degrees west of north), y a quarter turn left (west).
import bpy, bmesh, math, os, random, sys, time, json, bisect
import numpy as np
from mathutils import Vector, Matrix

ARGS = sys.argv[sys.argv.index('--') + 1:]
OUT_BLEND, OUT_GLB, TEX_DIR = ARGS[:3]
QUICK = 'quick' in ARGS[3:]
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, 'gillette')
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
SUN_AZ, SUN_EL = math.radians(112.0), math.radians(56.0)        # a June match at 16:00 in Foxborough: from the south-west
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
rng = np.random.default_rng(2010)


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
net_img = D.images.new('gs_net', 32 * NET_N, 32 * NET_N, alpha=True)
net_img.pixels.foreach_set(net_tile.ravel())
net_img.filepath_raw = TEX_DIR + '/gs_net.png'; net_img.file_format = 'PNG'; net_img.save(); net_img.pack()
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
def seat_mat(n, c): return image_material('M_Seat' + n, painted('gs_seat' + n, seat_tile(c)), 0.6)


def tex(h, w, base, fn):
    t = np.ones((h, w, 3), 'f') * np.array(base, 'f'); yy, xx = np.mgrid[0:h, 0:w]; fn(t, yy, xx); return t


def foliage_tex():
    t = np.ones((128, 128, 3), 'f') * np.array((0.05, 0.09, 0.03), 'f'); return np.clip(t * (1 + 0.35 * vnoise(128, 128, 6, 6) + 0.2 * rng.normal(0, 1, (128, 128)).astype('f'))[..., None], 0, 1)


def city_f(t, y, x): t[((x % 24) > 6) & ((x % 24) < 17) & ((y % 24) > 7) & ((y % 24) < 18)] = (0.10, 0.11, 0.13)



# the seats: the Patriots' blue, darker in places, a few red (photos 13, 21)
R1, R2, WH = range(3)
seat_cols = [seat_mat('B', (0.035, 0.075, 0.26)), seat_mat('B2', (0.02, 0.045, 0.17)), seat_mat('R', (0.40, 0.03, 0.04))]
conc = principled('M_Concrete', (0.60, 0.60, 0.58), 0.9); conc_dk = principled('M_ConcreteDark', (0.22, 0.22, 0.225), 0.9)
dark = principled('M_Dark', (0.02, 0.02, 0.024), 0.9); white_p = principled('M_White', (0.82, 0.82, 0.80), 0.6)
IM = {n: image_material('M_' + n, load_asset(n + '.png'), 0.8) for n in ('ribbon', 'boards', 'glass', 'facade', 'banners', 'ground')}
city = [image_material('M_City%d' % k, painted('gs_city%d' % k, tex(96, 96, c, city_f)), .9) for k, c in enumerate(((.70, .66, .60), (.62, .56, .50), (.74, .72, .66)))]
foliage = image_material('M_Foliage', painted('gs_foliage', foliage_tex()), .95); trunk = principled('M_Trunk', (0.16, 0.12, 0.09), 0.9)

# ================================================================ the plan (metres; the pitch at z = 0 and the ground round it as high)
# the lower tier's front: OSM's inner ring of the stadium, 129 x 89 m round the field's middle
FC = Vector((0.0, 0.0, 0))
FA, FB, FN = 64.5, 44.5, 4.5
G_Z = 0.0
def se_point(t, a, b, n):
    c, s_ = math.cos(t), math.sin(t)
    return Vector((a * math.copysign(abs(c) ** (2 / n), c), b * math.copysign(abs(s_) ** (2 / n), s_), 0))


def se_nodes(a, b, n, step):
    M = 40000                                                         # fine enough for a square-ish curve's corners
    pts = [se_point(2 * math.pi * k / M, a, b, n) for k in range(M)]
    cum = [0.0]
    for k in range(M): cum.append(cum[-1] + (pts[(k + 1) % M] - pts[k]).length)
    N = max(8, round(cum[-1] / step)); out = []
    for j in range(N):
        s_ = cum[-1] * j / N; k = min(bisect.bisect_left(cum, s_), M - 1); p = pts[k]
        g = Vector((math.copysign(abs(p.x / a) ** (n - 1), p.x) / a, math.copysign(abs(p.y / b) ** (n - 1), p.y) / b, 0)).normalized()
        tag = 'S' if abs(g.y) > 0.93 else 'E' if abs(g.x) > 0.93 else 'C'
        out.append((p + FC, g, tag))
    return out


class Ring:
    def __init__(s, nodes): s.n = nodes; s.N = len(nodes)
    def side(s, i): return s.n[i % s.N][2]
    def P(s, i, u, d):
        a, b = s.n[i % s.N], s.n[(i + 1) % s.N]; return (a[0] + a[1] * d).lerp(b[0] + b[1] * d, u)
    def nrm(s, i): return s.n[i % s.N][1].lerp(s.n[(i + 1) % s.N][1], .5).normalized()


FRONT = Ring(se_nodes(FA, FB, FN, 3.0))
def ray_poly(theta, poly):
    # the farthest crossing of a ray from the middle with a closed outline
    d = Vector((math.cos(theta), math.sin(theta), 0)); best = 0.0; n_ = len(poly)
    for k in range(n_):
        a, b = poly[k], poly[(k + 1) % n_]; e = b - a; den = d.x * e.y - d.y * e.x
        if abs(den) < 1e-9: continue
        t = (a.x * e.y - a.y * e.x) / den; u = (a.x * d.y - a.y * d.x) / den
        if t > 0 and 0 <= u <= 1: best = max(best, t)
    return d * best


def h01(*a):
    v = 0
    for x in a: v = (v * 1103515245 + int(x) * 2654435761 + 12345) & 0xffffffff
    v ^= v >> 13; v = (v * 1274126177) & 0xffffffff; v ^= v >> 16
    return (v & 0xffff) / 65536.0


def FRONT_SIDE(p):
    p = p - FC
    g = Vector((math.copysign(abs(p.x / FA) ** (FN - 1), p.x) / FA if p.x else 0, math.copysign(abs(p.y / FB) ** (FN - 1), p.y) / FB if p.y else 0, 0))
    g = g.normalized() if g.length else Vector((0, 1, 0))
    return 'S' if abs(g.y) > 0.93 else 'E' if abs(g.x) > 0.93 else 'C'


def colour(p, k, q, s):
    h = h01(k, int(s // 1.5), 3); g = h01(int(s // 10), k // 6, 5)
    return WH if g < .03 else R2 if h < .25 or g < .15 else R1


SEATS = {}
def tier(name, ring, rows, sides, colour, keep=lambda p, k: True, gone=lambda p, k: False, stand=lambda p, k: False, z0=.3, mouths=(), aisle=2):
    st, se, sr, mo = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(); cnt = 0
    uvs = se.loops.layers.uv.verify()
    for k, (d0, d1, z) in enumerate(rows):
        zp = rows[k - 1][2] if k else z - z0
        s_acc = 0.0
        for i in range(ring.N):
            A0, A1, B0, B1 = ring.P(i, 0, d0), ring.P(i, 1, d0), ring.P(i, 0, d1), ring.P(i, 1, d1); L = (A1 - A0).length; nm = ring.nrm(i)
            sd = ring.side(i)
            if sd not in sides: s_acc += L; continue
            cut = [(f, ev) for f, nr, ev in mouths if f <= k < f + nr]
            near = lambda u: any((i % ev == 0 and ring.side(i - 1) in sides and u * L < 1.6) or ((i + 1) % ev == 0 and ring.side(i) in sides and (1 - u) * L < 1.6) for f, ev in cut)
            n = max(1, math.ceil(L / 1.6))
            for j in range(n):
                u0, u1 = j / n, (j + 1) / n; pm = B0.lerp(B1, (u0 + u1) / 2)
                if not keep(pm, k) or gone(pm, k) or near((u0 + u1) / 2): continue
                a0, a1, b0, b1 = A0.lerp(A1, u0), A0.lerp(A1, u1), B0.lerp(B1, u0), B0.lerp(B1, u1)
                face(st, [(a0.x, a0.y, z), (a1.x, a1.y, z), (b1.x, b1.y, z), (b0.x, b0.y, z)], UPV, 0); face(st, [(a0.x, a0.y, zp), (a1.x, a1.y, zp), (a1.x, a1.y, z), (a0.x, a0.y, z)], -nm, 1)
            al = (i % aisle == 0) and ring.side(i - 1) in sides
            c0 = .7 / L if al else 0.0; c1 = 1.0
            if al and keep(B0.lerp(B1, c0 / 2), k) and not gone(B0.lerp(B1, c0 / 2), k) and not near(c0 / 2):
                f0, f1, g0, g1 = (q_ + Vector((0, 0, z + .012)) for q_ in (A0.lerp(A1, 0), A0.lerp(A1, c0), B0.lerp(B1, 0), B0.lerp(B1, c0))); m0, m1 = f0.lerp(g0, .5), f1.lerp(g1, .5); h = Vector((0, 0, (z - zp) / 2))
                face(sr, [f0, f1, m1, m0], UPV); face(sr, [m0 + h, m1 + h, g1 + h, g0 + h], UPV); face(sr, [m0, m1, m1 + h, m0 + h], -nm)
            us = (c1 - c0) * L; ns = max(1, round(us / SEAT_W)); sw = us / ns; zv = Vector((0, 0, z))
            run = None
            def flush(run):
                if run is None: return 0
                qa, qb, m = run; ua, ub = c0 + qa * sw / L, c0 + (qb + 1) * sw / L
                at = lambda t, hh, kk: [A0.lerp(A1, t), B0.lerp(B1, t)][kk] + zv + Vector((0, 0, hh))
                pa, pb = lambda t, hh: A0.lerp(A1, t).lerp(B0.lerp(B1, t), .40) + zv + Vector((0, 0, hh)), lambda t, hh: A0.lerp(A1, t).lerp(B0.lerp(B1, t), .74) + zv + Vector((0, 0, hh))
                pc = lambda t, hh: A0.lerp(A1, t).lerp(B0.lerp(B1, t), .80) + zv + Vector((0, 0, hh))
                nq = qb - qa + 1
                face(se, [pa(ua, .42), pa(ub, .42), pb(ub, .42), pb(ua, .42)], UPV, m, [(0, 0), (nq, 0), (nq, .45), (0, .45)])
                face(se, [pb(ua, .42), pb(ub, .42), pc(ub, .84), pc(ua, .84)], -nm, m, [(0, .45), (nq, .45), (nq, 1), (0, 1)])
                return nq
            for q in range(ns):
                ua, ub = c0 + q * sw / L, c0 + (q + 1) * sw / L; um = (ua + ub) / 2; pm = A0.lerp(A1, um)
                if not keep(B0.lerp(B1, um), k) or gone(pm, k) or stand(pm, k) or near(um):
                    cnt += flush(run); run = None; continue
                m = colour(pm, k, q, s_acc + um * L)
                if run and run[2] == m and q == run[1] + 1 and q - run[0] < 6: run = (run[0], q, m)
                else: cnt += flush(run); run = (q, q, m)
            cnt += flush(run)
            s_acc += L
    for f, nr, every in mouths:                                     # the mouths into the tier from under it
        for j in range(ring.N):
            if j % every or ring.side(j) not in sides or ring.side(j - 1) not in sides: continue
            c, nm, _ = ring.n[j]; tg = Vector((-nm.y, nm.x, 0)); d0, d1 = rows[f][0], rows[f + nr - 1][1]; zf = rows[f - 1][2]; zt = zf + 2.4
            W_ = lambda d, w, zz: c + nm * d + tg * w + Vector((0, 0, zz)); MW = 1.4
            if not keep(c + nm * d1, f + nr - 1): continue
            face(mo, [W_(d0, -MW, zf), W_(d0, MW, zf), W_(d1, MW, zf), W_(d1, -MW, zf)], UPV, 0); face(mo, [W_(d1 - .4, -MW, zf), W_(d1 - .4, MW, zf), W_(d1 - .4, MW, zt), W_(d1 - .4, -MW, zt)], -nm, 1)
            face(mo, [W_(d1 - .5, -MW, zt), W_(d1 - .5, MW, zt), W_(d1, MW, zt), W_(d1, -MW, zt)], UPV, 0)
            for w in (-1, 1):
                for o, sgn in ((0, -1), (.15, 1)): face(mo, [W_(d0, w * (MW + o), zf - .3), W_(d1, w * (MW + o), zf - .3), W_(d1, w * (MW + o), zt + .6), W_(d0, w * (MW + o), zf + 1.0)], tg * w * sgn, 2)
    new_obj('Bowl_' + name, st, '02_Bowl', [conc, conc_dk]); new_obj('Seats_' + name, se, '03_Seats', seat_cols); new_obj('Stairs_' + name, sr, '02_Bowl', [conc_dk]); new_obj('Mouths_' + name, mo, '02_Bowl', [conc, dark, conc_dk])
    SEATS[name] = cnt

ALL = ('S', 'E', 'C')
# the tiers (estimated: the rows from the photos, OSM gives the lower tier's front): the lower bowl all
# round; over the sides two storeys of clubs and suites; the upper tier a horseshoe over the sides and
# the south corners, open over the north end (the screen and the lighthouse) and over the south end's
# middle (its screen under the banners)
LOW = [(.6 + .82 * k, 1.42 + .82 * k, 1.2 + .40 * (k + 1)) for k in range(41)]
tunnel = lambda p, k: p.y > 0 and abs(p.x) < 3.2 and k < 9
tier('Low', FRONT, LOW, ALL, colour, gone=tunnel, z0=.40, mouths=((12, 4, 11),), aisle=3)
Z_UF = LOW[-1][2] + 11.6                                          # the upper tier's front over the two storeys
UP = [(36.8 + .86 * k, 37.66 + .86 * k, Z_UF + .58 * (k + 1)) for k in range(33)]
KU = lambda p, k=0: not (p.x > 56.0) and not (p.x < -62.0 and abs(p.y) < 37.0)
tier('Up', FRONT, UP, ALL, colour, keep=KU, z0=.58, mouths=((7, 4, 10),), aisle=3)
print('SEATS', SEATS, sum(SEATS.values()))

# ================================================================ the walls, the ribbons, the clubs' and suites' glass between the tiers, the backs outside
bm, gl, rb, fc = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
def quad(bm_, i, d0, d1, z0, z1, mat, inward=True, uv=None):
    a, b = FRONT.P(i, 0, d0), FRONT.P(i, 1, d0); c, e = FRONT.P(i, 0, d1), FRONT.P(i, 1, d1)
    face(bm_, [(a.x, a.y, z0), (b.x, b.y, z0), (e.x, e.y, z1), (c.x, c.y, z1)], FRONT.nrm(i) * (-1 if inward else 1), mat, uv)
def hflat(bm_, i, d0, d1, z, mat, want=UPV):
    a, b, c, e = FRONT.P(i, 0, d0), FRONT.P(i, 1, d0), FRONT.P(i, 1, d1), FRONT.P(i, 0, d1)
    face(bm_, [(a.x, a.y, z), (b.x, b.y, z), (c.x, c.y, z), (e.x, e.y, z)], want, mat)
def ruv(s, L, w=48.0): return [(-s / w, 0), (-(s + L) / w, 0), (-(s + L) / w, 1), (-s / w, 1)]
def cuv(s, L, z0, z1, w=32.0): return [(s / w, z0 / 16), ((s + L) / w, z0 / 16), ((s + L) / w, z1 / 16), (s / w, z1 / 16)]
D_L, Z_L = LOW[-1][1], LOW[-1][2]; D_U, Z_U = UP[-1][1], UP[-1][2]; D0U = UP[0][0]
s_acc = 0.0
for i in range(FRONT.N):
    m = FRONT.P(i, .5, 0); L = (FRONT.P(i, 1, 0) - FRONT.P(i, 0, 0)).length
    if not (m.y > 0 and abs(m.x) < 3.2):
        quad(bm, i, 0, 0, 0, 1.55, 1); quad(rb, i, -.02, -.02, .35, 1.45, 0, uv=ruv(s_acc, L))
    hflat(bm, i, D_L, D_L + .9, Z_L, 0)
    up = KU(FRONT.P(i, .5, D_U)); side = abs(m.x) < 56.0 and FRONT.side(i) == 'S'
    if up:
        quad(rb, i, D_L + .9, D_L + .9, Z_L, Z_L + 1.2, 0, uv=ruv(s_acc, L))
        if side:                                                     # the clubs, a ribbon, the suites, the upper tier's fascia
            quad(gl, i, D_L + 1.3, D_L + 1.3, Z_L + 1.2, Z_L + 5.0, 0, uv=ruv(s_acc, L, 8.0)); hflat(bm, i, D_L + .9, D_L + 1.3, Z_L + 5.0, 2)
            quad(rb, i, D_L + 1.2, D_L + 1.2, Z_L + 5.0, Z_L + 6.2, 0, uv=ruv(s_acc + 16, L))
            quad(gl, i, D_L + 1.7, D_L + 1.7, Z_L + 6.2, Z_L + 10.4, 0, uv=ruv(s_acc, L, 8.0))
        else:
            quad(bm, i, D_L + 1.2, D_L + 1.2, Z_L + 1.2, Z_L + 10.4, 1)
        hflat(bm, i, D_L + .9, D0U, Z_L + 10.4, 2, -UPV); quad(rb, i, D0U - .12, D0U - .12, Z_L + 10.4, Z_UF, 0, uv=ruv(s_acc + 8, L))
        hflat(bm, i, D_U, D_U + 1.8, Z_U + .1, 0); quad(bm, i, D_U + 1.8, D_U + 1.8, Z_U, Z_U + 1.3, 2)
        quad(fc, i, D_U + 1.8, D_U + 1.8, 0, Z_U + 1.3, 0, inward=False, uv=cuv(s_acc, L, 0, Z_U + 1.3))
        for sd in (-1, 1):                                           # the upper tier's open ends: a wall under its rake
            if KU(FRONT.P(i + sd, .5, D_U)): continue
            u = 0 if sd < 0 else 1; F0, F1 = FRONT.P(i, u, D_L + .9), FRONT.P(i, u, D_U + 1.8)
            face(fc, [(F0.x, F0.y, 0), (F1.x, F1.y, 0), (F1.x, F1.y, Z_U + 1.3), (F0.x, F0.y, Z_UF)], FRONT.nrm(i).cross(UPV) * sd, 0, [(0, 0), (2, 0), (2, 3), (0, 1.7)])
    else:
        quad(bm, i, D_L + .9, D_L + .9, Z_L, Z_L + 1.3, 2)
        quad(fc, i, D_L + .9, D_L + .9, 0, Z_L + 1.3, 0, inward=False, uv=cuv(s_acc, L, 0, Z_L + 1.3))
    s_acc += L
for i in range(0, FRONT.N, 4):                                       # the floodlights along the upper tier's rim on their posts and arms (photos)
    if not KU(FRONT.P(i, .5, D_U)): continue
    p = FRONT.P(i, .5, D_U + 1.0); q = FRONT.P(i, .5, D_U - 6.0); nm = FRONT.nrm(i)
    tube(bm, p + UPV * (Z_U + 1.3), p + UPV * (Z_U + 6.0), .25, 2, 6, step=99); tube(bm, p + UPV * (Z_U + 6.0), q + UPV * (Z_U + 5.0), .2, 2, 6, step=99)
    obox(bm, q + UPV * (Z_U + 5.0), nm, nm.cross(UPV), UPV, .5, 2.6, .5, 2)
for i in range(FRONT.N):
    if not (KU(FRONT.P(i, .5, D_U)) and KU(FRONT.P(i + 1, .5, D_U))): continue
    a, b = FRONT.P(i, 0, D_U + 1.0), FRONT.P(i, 1, D_U + 1.0); tube(bm, a + UPV * (Z_U + 6.0), b + UPV * (Z_U + 6.0), .3, 2, 4, step=99)
new_obj('Walls', bm, '02_Bowl', [conc, conc_dk, white_p]); new_obj('Boxes', gl, '02_Bowl', [IM['glass']]); new_obj('Ribbons', rb, '02_Bowl', [IM['ribbon']])
new_obj('Facade', fc, '05_Outside', [IM['facade']])

# ================================================================ the screens: at the north end the curved one of 2023 (370 x 60 ft:
# Daktronics) over the lower tier, the lighthouse behind it; at the south end the one of 2021 (about 220 x
# 53 ft: CBS, Daktronics) under the banners of the titles. One canvas of 4096 x 1024: the north's rows
# 0-664, the south's rows 664-1024 of columns 0-1508
live = principled('M_LiveScreen', (1, 1, 1), 0.4, (0.1, 0.1, 0.1), 1.0)
body_mat = principled('M_ScreenBody', (0.05, 0.05, 0.055), 0.6)
sf, bm = bmesh.new(), bmesh.new()
NW_, NZ0, NZ1, NX, NSAG, NJ = 113.0, 27.0, 45.3, 103.0, 5.0, 48
VN = 1 - 664 / 1024
for j in range(NJ):
    ya, yb = NW_ / 2 - NW_ * j / NJ, NW_ / 2 - NW_ * (j + 1) / NJ
    xa, xb = NX - NSAG * (ya / (NW_ / 2)) ** 2, NX - NSAG * (yb / (NW_ / 2)) ** 2
    A, B = Vector((xa, ya, 0)), Vector((xb, yb, 0)); nm = Vector((-(yb - ya), xb - xa, 0)).normalized()
    if nm.x > 0: nm = -nm
    face(sf, [A + UPV * NZ0, B + UPV * NZ0, B + UPV * NZ1, A + UPV * NZ1], nm, 0, [(j / NJ, VN), ((j + 1) / NJ, VN), ((j + 1) / NJ, 1), (j / NJ, 1)])
    Ao, Bo = A - nm * 1.6, B - nm * 1.6
    face(bm, [Ao + UPV * (NZ0 - .6), Bo + UPV * (NZ0 - .6), Bo + UPV * (NZ1 + .6), Ao + UPV * (NZ1 + .6)], -nm, 0)
    face(bm, [A + UPV * (NZ1 + .6), B + UPV * (NZ1 + .6), Bo + UPV * (NZ1 + .6), Ao + UPV * (NZ1 + .6)], UPV, 0)
    face(bm, [A + UPV * (NZ0 - .6), B + UPV * (NZ0 - .6), Bo + UPV * (NZ0 - .6), Ao + UPV * (NZ0 - .6)], -UPV, 0)
    face(bm, [A + UPV * (NZ0 - .6), B + UPV * (NZ0 - .6), B + UPV * NZ0, A + UPV * NZ0], nm, 0)
    face(bm, [A + UPV * NZ1, B + UPV * NZ1, B + UPV * (NZ1 + .6), A + UPV * (NZ1 + .6)], nm, 0)
for yc in (-45.0, -15.0, 15.0, 45.0):                                # its legs on the north end's building
    x_ = NX - NSAG * (yc / (NW_ / 2)) ** 2 + 2.5
    abox(bm, x_ - .6, x_ + .6, yc - .6, yc + .6, 20.0, NZ0 - .6, 0)
SW_, SZ0, SZ1, SX = 67.0, 24.0, 40.0, -101.5
US = 1508 / 4096
face(sf, [Vector((SX, -SW_ / 2, SZ0)), Vector((SX, SW_ / 2, SZ0)), Vector((SX, SW_ / 2, SZ1)), Vector((SX, -SW_ / 2, SZ1))], Vector((1, 0, 0)), 0, [(0, 0), (US, 0), (US, VN), (0, VN)])
obox(bm, Vector((SX - .9, 0, (SZ0 + SZ1) / 2)), Vector((1, 0, 0)), Vector((0, 1, 0)), UPV, .8, SW_ / 2 + .6, (SZ1 - SZ0) / 2 + .6, 0)
new_obj('ScreenBody', bm, '04_Roof', [body_mat]); SCREEN_FACES = [new_obj('ScreenFace_0', sf, '04_Roof', [live])]
# the south end's building behind its screen, the six banners on it over the screen
bm = bmesh.new()
abox(bm, -120.0, -103.0, -37.0, 37.0, 0, 55.0, 0, top=True)
abox(bm, 100.5, 112.0, -50.0, 50.0, 0, 20.0, 0, top=True)           # the north end's building under the screen
face(bm, [(-102.9, -16.5, 42.0), (-102.9, 16.5, 42.0), (-102.9, 16.5, 53.0), (-102.9, -16.5, 53.0)], Vector((1, 0, 0)), 1, [(0, 0), (1, 0), (1, 1), (0, 1)])
new_obj('EndHouses', bm, '02_Bowl', [IM['facade'], IM['banners']])
# the lighthouse behind the north screen (OSM's place; 22 storeys: Patriots): a pale square shaft, the
# glass of its observation deck, its cap
bm = bmesh.new(); LH = Vector((136.4, -1.4, 0))
for z0, z1, h, mat in ((0, 52.0, 5.6, 0), (52.0, 53.2, 7.4, 0), (53.2, 60.0, 6.8, 1), (60.0, 61.2, 7.6, 0), (61.2, 64.0, 4.4, 0), (64.0, 67.0, 1.2, 2)):
    abox(bm, LH.x - h, LH.x + h, LH.y - h, LH.y + h, z0, z1, mat, top=True)
new_obj('Lighthouse', bm, '05_Outside', [white_p, IM['glass'], conc_dk])

# ================================================================ boards round the pitch, the benches on the west
bm = bmesh.new(); V = lambda x, y, z=0: Vector((x, y, z))
def board(a, b, nm, mat):
    if (b - a).dot((-nm).cross(UPV)) < 0: a, b = b, a
    L = (b - a).length; n_ = max(1, math.ceil(L / 4)); o = -nm * .3; h = UPV * .96
    for k in range(n_):
        p, q = a.lerp(b, k / n_), a.lerp(b, (k + 1) / n_); face(bm, [p, q, q + h, p + h], nm, mat, [(L * k / n_ / 32, 0), (L * (k + 1) / n_ / 32, 0), (L * (k + 1) / n_ / 32, 1), (L * k / n_ / 32, 1)]); face(bm, [p + o, q + o, q + o + h, p + o + h], -nm, 1); face(bm, [p + h, q + h, q + o + h, p + o + h], UPV, 1)


board(V(-56, -41.5), V(56, -41.5), V(0, 1), 0); board(V(-62.5, -30), V(-62.5, 30), V(1, 0), 0); board(V(62.5, -30), V(62.5, 30), V(-1, 0), 0)
for sx in (-1, 1):
    for k in range(6):
        x0 = sx * (4.5 + k * 3.4); c = V(x0, 42.2)
        for w in (1, -1): face(bm, [c + V(-1.6, -.9, 0), c + V(1.6, -.9, 0), c + V(1.6, -.6, 2.1), c + V(-1.6, -.6, 2.1)], V(0, -1) * w, 2)
        face(bm, [c + V(-1.6, -.6, 2.1), c + V(1.6, -.6, 2.1), c + V(1.6, 1.4, 2.2), c + V(-1.6, 1.4, 2.2)], UPV, 2)
        obox(bm, c + V(0, .6, .45), V(1, 0), V(0, 1), UPV, 1.5, .5, .45, 3)
yt = FB + FC.y
abox(bm, -3.2, 3.2, yt - .2, yt + 9, 0, .05, 1); face(bm, [(-3.2, yt + 8.9, 0), (3.2, yt + 8.9, 0), (3.2, yt + 8.9, 3.4), (-3.2, yt + 8.9, 3.4)], V(0, -1), 4)
for w in (-1, 1): abox(bm, w * 3.2, w * 3.5, yt - .2, yt + 9, 0, 4.2, 2)
new_obj('Boards', bm, '02_Bowl', [IM['boards'], conc_dk, white_p, seat_cols[R1], dark])

# ================================================================ outside: the ground (OSM), the buildings round, the trees
G_HALF = 340.0; AP = 210.0
OUT_POLY = [(-65.0, -45.0), (65.0, -45.0), (65.0, 45.0), (-65.0, 45.0)]             # the floor inside the bowl
BIG = [(q.x, q.y) for q in [FRONT.n[i][0] + FRONT.n[i][1] * 70.0 for i in range(FRONT.N)]] # the stadium's outline: no trees nor buildings in it
def ground_cells(bm, x0, x1, y0, y1, step, skip):
    for ix in range(round((x1 - x0) / step)):
        for iy in range(round((y1 - y0) / step)):
            xa, xb, ya, yb = x0 + ix * step, x0 + (ix + 1) * step, y0 + iy * step, y0 + (iy + 1) * step
            if skip(xa, xb, ya, yb): continue
            q = [(xa, ya), (xb, ya), (xb, yb), (xa, yb)]; face(bm, [(x, y, G_Z) for x, y in q], UPV, 0, [((x + 360) / 720, (y + 360) / 720) for x, y in q])


bm = bmesh.new(); ground_cells(bm, -AP, AP, -AP, AP, 5.0, lambda xa, xb, ya, yb: all(inside_poly(x, y, OUT_POLY) for x in (xa, xb) for y in (ya, yb))); new_obj('Ground', bm, '05_Outside', [IM['ground']])
def prism_poly(bm, pts_, z0, z1, wall, top_):
    pts_ = pts_[:-1] if pts_[0] == pts_[-1] else pts_
    sa = sum(pts_[k][0] * pts_[(k + 1) % len(pts_)][1] - pts_[(k + 1) % len(pts_)][0] * pts_[k][1] for k in range(len(pts_)))
    for k in range(len(pts_)):
        a_, c_ = pts_[k], pts_[(k + 1) % len(pts_)]; Lw = math.hypot(c_[0] - a_[0], c_[1] - a_[1])
        face(bm, [(*a_, z0), (*c_, z0), (*c_, z1), (*a_, z1)], Vector((c_[1] - a_[1], a_[0] - c_[0], 0)) * (1 if sa > 0 else -1), wall, [(0, 0), (Lw / 12, 0), (Lw / 12, (z1 - z0) / 12), (0, (z1 - z0) / 12)])
    try:
        f = face(bm, [(x, y, z1) for x, y in pts_], UPV, top_); bmesh.ops.triangulate(bm, faces=[f], quad_method='BEAUTY', ngon_method='EAR_CLIP')
    except ValueError: pass


trng = random.Random(2002)
def tree(bm, x, y, h, r):
    tube(bm, V(x, y, G_Z), V(x, y, G_Z + h * .6), .22, 0, 5, step=9); res = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0); bmesh.ops.scale(bm, vec=Vector((r, r, h * .32)), verts=res['verts']); bmesh.ops.translate(bm, vec=V(x, y, G_Z + h * .72), verts=res['verts']); uvl = bm.loops.layers.uv.verify()
    for f_ in {f_ for v_ in res['verts'] for f_ in v_.link_faces}:
        f_.material_index = 1
        for l in f_.loops: l[uvl].uv = (l.vert.co.x / 6, (l.vert.co.y + l.vert.co.z) / 6)


near_t, far_t = bmesh.new(), bmesh.new()
for x, y in OSM['trees']:
    if inside_poly(x, y, BIG) or max(abs(x), abs(y)) > G_HALF - 6: continue
    tb = near_t if max(abs(x), abs(y)) < AP else far_t
    tree(tb, x, y, trng.uniform(5, 10), trng.uniform(2.0, 3.4))
new_obj('Trees', near_t, '05_Outside', [trunk, foliage]); far_trees = new_obj('Trees_Far', far_t, '06_Backdrop', [trunk, foliage])
bm = bmesh.new(); ground_cells(bm, -G_HALF, G_HALF, -G_HALF, G_HALF, 10.0, lambda xa, xb, ya, yb: -AP <= xa and xb <= AP and -AP <= ya and yb <= AP); far_ground = new_obj('Ground_Far', bm, '06_Backdrop', [IM['ground']])
bm = bmesh.new()
for b in OSM['buildings']:
    pts_ = b['pts'][:-1] if b['pts'][0] == b['pts'][-1] else b['pts']
    if len(pts_) < 3 or max(max(abs(x), abs(y)) for x, y in pts_) > G_HALF - 2 or any(inside_poly(x, y, BIG) for x, y in pts_): continue
    prism_poly(bm, pts_, G_Z, G_Z + trng.choice((5, 7, 9)), trng.randrange(3), 3)
abox(bm, 330, 331, 330, 331, 0, .1, 3)                                # (OSM has no buildings here: keeps the backdrop's mesh)
buildings = new_obj('Buildings', bm, '06_Backdrop', city + [conc])
# the floor inside the bowl: grass up to the wall round the field
FLOOR_Z = -0.05; FX0, FX1, FY0, FY1 = -65.0, 65.0, -45.0, 45.0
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
        'p04': ((-55.0, 50.0, 16.0), (20.0, -40.0, 14.0), 62.0), 'air': ((-380.0, -340.0, 300.0), (0.0, 0.0, 20.0), 40), 'out': ((260.0, -120.0, 2.0), (90.0, -10.0, 30.0), 52),
        'cam': ((0.0, 75.0, 34.0), (0.0, -12.0, 0.0), 46), 'north': ((-40.0, 0.0, 12.0), (90.0, 0.0, 26.0), 64), 'south': ((40.0, 0.0, 12.0), (-90.0, 0.0, 28.0), 64),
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
    bands = np.tanh(np.sin(np.pi * X / 5.5) * 5)                              # mown across in bands (photos 1, 8)
    return np.array((0.085, 0.205, 0.030), 'f') * (1 + 0.09 * bands + 0.05 * vnoise(H, W, 300, 300) + 0.03 * vnoise(H, W, 40, 40) + 0.03 * rng.normal(0, 1, (H, W)).astype('f'))[..., None]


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
pitch_img = finish('gs_pitch', alb, grass_light, H, W)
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
floor_img = finish('gs_floor', alb, floor_light, H, W)
floor.data.materials.clear(); floor.data.materials.append(image_material('M_Floor', floor_img, 0.9))

skip = ('Pitch_Lines', 'StadiumGoals', 'Ground_Far', 'Buildings', 'Trees_', 'ScreenFace_')
export = [o for o in sc.objects if o.type == 'MESH' and not o.name.startswith(skip)]
for o in export + SCREEN_FACES + [goals, far_ground, buildings, far_trees]:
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
target.name = 'GilletteStadium'
select_only([far_ground, buildings, far_trees], far_ground)
bpy.ops.object.join()
backdrop = far_ground
backdrop.name = 'StadiumBackdrop'
bpy.context.view_layer.update()

SELF_LIT = {'M_Pitch', 'M_Floor', 'M_ribbon', 'M_boards'}           # the LEDs light themselves
FIXED_LIGHT = {'M_ScreenBody': 0.55}                       # the screens' bodies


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


