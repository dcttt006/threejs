# Builds AT&T Stadium (Arlington, Dallas, 2009, HKS; 'Dallas Stadium' at the World Cup of 2026) from
# nothing and exports it for the game.
#   blender -b --factory-startup --python tools/att_build.py -- <out.blend> <out.glb> <texture dir> [quick [shot ...]]
# Made without the user's photos, from the free ones on Wikimedia Commons (the World Cup's matches there:
# the opening of Australia - Egypt, Netherlands - Japan; the inside and the outside), OSM and what is
# written about it:
#   - the dome a lens (OSM: 303 x 233 m) with straight glass ends, the bowl's front round the field
#     (OSM's inner part, 135 x 91 m); two arches along it 292 ft (89 m) high (Wikipedia); the board
#     hung over the middle 160 x 72 ft with its foot 90 ft over the field (Wikipedia)
#   - the World Cup's photos: the board's long faces showing the match, a ribbon under each, the
#     World Cup's panel over a smaller screen at each end; the ribbons with DALLAS round the tiers
# Estimated: the tiers' rows, the dome's heights (38 m at its eaves, 80 m over the middle), the field at
# the ground's level, the board's depth.
# The frame: x along the pitch (69 degrees east of north), y a quarter turn left.
import bpy, bmesh, math, os, random, sys, time, json, bisect
import numpy as np
from mathutils import Vector, Matrix

ARGS = sys.argv[sys.argv.index('--') + 1:]
OUT_BLEND, OUT_GLB, TEX_DIR = ARGS[:3]
QUICK = 'quick' in ARGS[3:]
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, 'att')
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
SUN_AZ, SUN_EL = math.radians(110.0), math.radians(84.0)        # under the closed roof the lights fall evenly: a sun almost overhead stands in for them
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
rng = np.random.default_rng(2009)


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
net_img = D.images.new('at_net', 32 * NET_N, 32 * NET_N, alpha=True)
net_img.pixels.foreach_set(net_tile.ravel())
net_img.filepath_raw = TEX_DIR + '/at_net.png'; net_img.file_format = 'PNG'; net_img.save(); net_img.pack()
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
def seat_mat(n, c): return image_material('M_Seat' + n, painted('at_seat' + n, seat_tile(c)), 0.6)


def tex(h, w, base, fn):
    t = np.ones((h, w, 3), 'f') * np.array(base, 'f'); yy, xx = np.mgrid[0:h, 0:w]; fn(t, yy, xx); return t


def foliage_tex():
    t = np.ones((128, 128, 3), 'f') * np.array((0.05, 0.09, 0.03), 'f'); return np.clip(t * (1 + 0.35 * vnoise(128, 128, 6, 6) + 0.2 * rng.normal(0, 1, (128, 128)).astype('f'))[..., None], 0, 1)


def city_f(t, y, x): t[((x % 24) > 6) & ((x % 24) < 17) & ((y % 24) > 7) & ((y % 24) < 18)] = (0.10, 0.11, 0.13)





# the seats: navy with grey and silver (the photos)
N1, N2, G1, S1 = range(4)
seat_cols = [seat_mat('N', (0.020, 0.035, 0.11)), seat_mat('N2', (0.035, 0.06, 0.17)), seat_mat('G', (0.14, 0.15, 0.17)), seat_mat('S', (0.36, 0.37, 0.40))]
conc = principled('M_Concrete', (0.60, 0.60, 0.59), 0.9); conc_dk = principled('M_ConcreteDark', (0.20, 0.20, 0.21), 0.9)
dark = principled('M_Dark', (0.02, 0.02, 0.024), 0.9); white_p = principled('M_White', (0.82, 0.82, 0.80), 0.6)
roof_w = principled('M_RoofWhite', (0.80, 0.81, 0.82), 0.5); steel_w = principled('M_SteelWhite', (0.85, 0.85, 0.84), 0.45)
IM = {n: image_material('M_' + n, load_asset(n + '.png'), 0.8) for n in ('fascia', 'boards', 'glass', 'skin', 'truss', 'panels', 'ground')}
city = [image_material('M_City%d' % k, painted('at_city%d' % k, tex(96, 96, c, city_f)), .9) for k, c in enumerate(((.72, .68, .62), (.64, .58, .52), (.76, .74, .68)))]
foliage = image_material('M_Foliage', painted('at_foliage', foliage_tex()), .95); trunk = principled('M_Trunk', (0.16, 0.12, 0.09), 0.9)

# ================================================================ the plan (metres; the pitch at z = 0 and the ground round it as high)
# the bowl's front round the field: OSM's inner part, 135 x 91 m; the dome a lens (OSM: 303 x 233 m)
# with straight ends of glass; two arches along it, 89 m high (292 ft), their feet out past the ends
FC = Vector((0.0, 0.0, 0))
FA, FB, FN = 68.0, 46.0, 6.0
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
DOME = [Vector((x, y, 0)) for x, y in OSM['ways']['dome']]
OUTLINE = [Vector((x, y, 0)) for x, y in OSM['ways']['stadium']]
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
    h = h01(int(s // 5), k // 3, 7); g = h01(k, int(s // 1.2), 2)
    return S1 if g < .05 else G1 if h < .12 else N2 if h < .45 else N1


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
LOW = [(.6 + .82 * k, 1.42 + .82 * k, 1.2 + .38 * (k + 1)) for k in range(30)]
tunnel = lambda p, k: p.y > 0 and abs(p.x) < 3.2 and k < 9
tier('Low', FRONT, LOW, ALL, colour, gone=tunnel, z0=.38, mouths=((12, 4, 11),), aisle=3)
MID = [(27.0 + .82 * k, 27.82 + .82 * k, 21.4 + .46 * (k + 1)) for k in range(13)]
tier('Mid', FRONT, MID, ALL, colour, z0=.46, aisle=3)
UP = [(40.0 + .84 * k, 40.84 + .84 * k, 34.6 + .55 * (k + 1)) for k in range(24)]
tier('Up', FRONT, UP, ALL, colour, keep=lambda p, k: inside_poly(p.x, p.y, [(q.x * .97, q.y * .97) for q in DOME]), z0=.55, mouths=((8, 4, 10),), aisle=3)
print('SEATS', SEATS, sum(SEATS.values()))

# ================================================================ the walls, the ribbons, the suites between the tiers
bm, gl, fs = bmesh.new(), bmesh.new(), bmesh.new()
def strip(bm_, d, z0, z1, mat, inward=True, keep=lambda p: True, uv_w=None, d1=None, uv_h=1.0):
    s_acc = 0.0
    for i in range(FRONT.N):
        a, b = FRONT.P(i, 0, d), FRONT.P(i, 1, d); L = (b - a).length
        c, e = (FRONT.P(i, 0, d1), FRONT.P(i, 1, d1)) if d1 is not None else (a, b)
        if keep(a.lerp(b, .5)):
            nm = FRONT.nrm(i) * (-1 if inward else 1); uv = None
            if uv_w: uv = [(-s_acc / uv_w, 0), (-(s_acc + L) / uv_w, 0), (-(s_acc + L) / uv_w, uv_h), (-s_acc / uv_w, uv_h)]   # the loop runs leftwards for a reader inside
            face(bm_, [(a.x, a.y, z0), (b.x, b.y, z0), (e.x, e.y, z1), (c.x, c.y, z1)], nm, mat, uv)
        s_acc += L


def flat(bm_, d0, d1, z, mat, want=UPV, keep=lambda p: True):
    for i in range(FRONT.N):
        a, b, c, e = FRONT.P(i, 0, d0), FRONT.P(i, 1, d0), FRONT.P(i, 1, d1), FRONT.P(i, 0, d1)
        if keep(a.lerp(c, .5)): face(bm_, [(a.x, a.y, z), (b.x, b.y, z), (c.x, c.y, z), (e.x, e.y, z)], want, mat)


TUN = lambda p: not (p.y > 0 and abs(p.x) < 3.2)
strip(bm, 0, 0, 1.2, 1, keep=TUN); strip(fs, -.02, .2, 1.1, 0, keep=TUN, uv_w=48.0)
D_L, Z_L = LOW[-1][1], LOW[-1][2]; D_M, Z_M = MID[-1][1], MID[-1][2]; D_U, Z_U = UP[-1][1], UP[-1][2]
flat(bm, D_L, D_L + .9, Z_L, 0); strip(fs, D_L + .9, Z_L, Z_L + 1.0, 0, uv_w=48.0); strip(gl, D_L + 1.2, Z_L + 1.0, Z_L + 4.4, 0, uv_w=8.0)
strip(fs, D_L + 1.0, Z_L + 4.4, Z_L + 5.2, 0, uv_w=48.0); strip(gl, D_L + 1.6, Z_L + 5.2, 21.0, 0, uv_w=8.0)
flat(bm, D_L + 1.0, 27.0, 21.0, 2, -UPV); strip(fs, 26.7, 20.0, 21.4, 0, uv_w=48.0); flat(bm, 26.7, 27.0, 21.4, 2)
flat(bm, D_M, D_M + .9, Z_M, 0); strip(gl, D_M + 1.2, Z_M, 33.8, 0, uv_w=8.0)
flat(bm, D_M + .9, 40.0, 33.8, 2, -UPV); strip(fs, 39.7, 33.2, 34.6, 0, uv_w=48.0); flat(bm, 39.7, 40.0, 34.6, 2)
INU = lambda p: inside_poly(p.x, p.y, [(q.x * .97, q.y * .97) for q in DOME])
flat(bm, D_U, D_U + 3, Z_U + .1, 0, keep=INU); strip(bm, D_U, Z_U, Z_U + 1.1, 2, keep=INU)
new_obj('Walls', bm, '02_Bowl', [conc, conc_dk, white_p]); new_obj('Boxes', gl, '02_Bowl', [IM['glass']]); new_obj('Fascias', fs, '02_Bowl', [IM['fascia']])

# ================================================================ the dome: its white roof from the eaves (38 m) up to 80 m over the middle,
# the retractable panels between the arches translucent, its underside steel; the side walls of
# glass leaning out, the glass ends; the two arches along it (the photos, Wikipedia)
Z_EAVE, Z_TOP, Y_ARCH, X_ARCH, Z_ARCH = 38.0, 80.0, 41.0, 196.0, 89.0
def rad(p):
    e = ray_poly(math.atan2(p.y, p.x), DOME); return p.length / max(1.0, e.length)
def dome_z(p): return Z_EAVE + (Z_TOP - Z_EAVE) * max(0.0, 1 - rad(p) ** 2) ** .6
rf, un, wl = bmesh.new(), bmesh.new(), bmesh.new(); NR = 300; RS = (0.0, .25, .45, .6, .72, .82, .9, .96, 1.0)
for k in range(NR):
    t0, t1 = 2 * math.pi * k / NR, 2 * math.pi * (k + 1) / NR
    e0, e1 = ray_poly(t0, DOME), ray_poly(t1, DOME)
    for j in range(len(RS) - 1):
        q = [e0 * RS[j], e1 * RS[j], e1 * RS[j + 1], e0 * RS[j + 1]]
        if (q[0] - q[1]).length < 1e-4 and (q[2] - q[3]).length < 1e-4: continue
        cen = sum(q, Vector()) / 4; mat = 1 if abs(cen.y) < Y_ARCH - 3 and abs(cen.x) < 118 else 0
        try:
            face(rf, [v + UPV * (dome_z(v) + 1.5) for v in q], UPV, mat, [(v.x / 12, v.y / 12) for v in q])
            face(un, [v + UPV * dome_z(v) for v in q], -UPV, mat, [(v.x / 16, v.y / 16) for v in q])
        except ValueError: pass
    end = abs(e0.x) > 140 and abs(e1.x) > 140 and abs(e0.y) < 95
    a0, a1 = e0 * 1.03, e1 * 1.03
    if end:                                                          # the glass end: upright up to the roof
        face(wl, [e0, e1, e1 + UPV * dome_z(e1 * .999), e0 + UPV * dome_z(e0 * .999)], Vector((e0.x, 0, 0)), 0, [(e0.y / 8, 0), (e1.y / 8, 0), (e1.y / 8, Z_EAVE / 8), (e0.y / 8, Z_EAVE / 8)])
    else:                                                            # the side walls lean out to the eaves
        b0, b1 = e0 * .985, e1 * .985
        face(wl, [b0, b1, e1 + UPV * Z_EAVE, e0 + UPV * Z_EAVE], Vector(((e0 + e1).x, (e0 + e1).y, 0)), 0, [(k, 0), (k + 1, 0), (k + 1, Z_EAVE / 8), (k, Z_EAVE / 8)])
new_obj('RoofTop', rf, '04_Roof', [roof_w, IM['panels']]); new_obj('RoofUnder', un, '04_Roof', [IM['truss'], IM['panels']]); new_obj('Walls_Out', wl, '05_Outside', [IM['skin']])
bm = bmesh.new()
for sy in (-1, 1):                                                   # the arches: box sections 6 x 9 m
    pts = []
    for j in range(41):
        x = -X_ARCH + 2 * X_ARCH * j / 40; z = Z_ARCH * (1 - (x / X_ARCH) ** 2)
        pts.append(Vector((x, sy * Y_ARCH, max(z, 0.0))))
    for j in range(40):
        a, b = pts[j], pts[j + 1]; ax = (b - a).normalized(); sd = Vector((0, 1, 0)); up = ax.cross(sd).normalized()
        c = [a + sd * s1 * 3 + up * s2 * 4.5 for s1, s2 in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; e = [v + (b - a) for v in c]
        for i in range(4): face(bm, [c[i], c[(i + 1) % 4], e[(i + 1) % 4], e[i]], (c[i] + c[(i + 1) % 4]) / 2 - a, 0)
new_obj('Arches', bm, '05_Outside', [steel_w])

# ================================================================ the board hung over the middle of the field (160 x 72 ft, its foot at 90 ft):
# the match on both long faces with a ribbon under each; at each end the World Cup's panel over a
# smaller screen; the corners blue with gold lines (the World Cup's photos)
live = principled('M_LiveScreen', (1, 1, 1), 0.4, (0.1, 0.1, 0.1), 1.0)
body_mat = principled('M_ScreenBody', (0.03, 0.03, 0.035), 0.6)
sf_, bm = bmesh.new(), bmesh.new()
BX, BY, BZ0, BZ1, RZ = 24.4, 8.0, 27.4, 49.4, 2.6
U = lambda a, b, c, d: [(a, c), (b, c), (b, d), (a, d)]
for sy in (-1, 1):
    y = sy * BY; nm = Vector((0, sy, 0)); xa, xb = (-BX, BX) if sy < 0 else (BX, -BX)      # left to right for a reader outside the face
    face(sf_, [Vector((xa, y, BZ0)), Vector((xb, y, BZ0)), Vector((xb, y, BZ1)), Vector((xa, y, BZ1))], nm, 0, U(0, 1, 1 - 640 / 1024, 1))
    face(sf_, [Vector((xa, y, BZ0 - RZ)), Vector((xb, y, BZ0 - RZ)), Vector((xb, y, BZ0)), Vector((xa, y, BZ0))], nm, 0, U(0, 1, 1 - 768 / 1024, 1 - 640 / 1024))
for sx in (-1, 1):
    x = sx * BX; nm = Vector((sx, 0, 0)); ya, yb = (BY, -BY) if sx < 0 else (-BY, BY)
    zm = (BZ0 + BZ1) / 2
    face(sf_, [Vector((x, ya, BZ0)), Vector((x, yb, BZ0)), Vector((x, yb, zm)), Vector((x, ya, zm))], nm, 0, U(0, .5, 0, 256 / 1024))
    face(sf_, [Vector((x, ya, zm)), Vector((x, yb, zm)), Vector((x, yb, BZ1)), Vector((x, ya, BZ1))], nm, 0, U(.5, 1, 0, 256 / 1024))
obox(bm, Vector((0, 0, (BZ0 - RZ + BZ1) / 2)), Vector((1, 0, 0)), Vector((0, 1, 0)), UPV, BX - .1, BY - .1, (BZ1 - BZ0 + RZ) / 2, 0)
for x, y in ((-18, -5), (18, -5), (18, 5), (-18, 5)): tube(bm, Vector((x, y, BZ1)), Vector((x, y, dome_z(Vector((x, y, 0))) - .5)), .15, 0, 4, step=99)
new_obj('Board', bm, '04_Roof', [body_mat]); SCREEN_FACES = [new_obj('ScreenFace_0', sf_, '04_Roof', [live])]

# ================================================================ boards round the pitch, the benches on the west
bm = bmesh.new(); V = lambda x, y, z=0: Vector((x, y, z))
def board(a, b, nm, mat):
    if (b - a).dot((-nm).cross(UPV)) < 0: a, b = b, a
    L = (b - a).length; n_ = max(1, math.ceil(L / 4)); o = -nm * .3; h = UPV * .96
    for k in range(n_):
        p, q = a.lerp(b, k / n_), a.lerp(b, (k + 1) / n_); face(bm, [p, q, q + h, p + h], nm, mat, [(L * k / n_ / 32, 0), (L * (k + 1) / n_ / 32, 0), (L * (k + 1) / n_ / 32, 1), (L * k / n_ / 32, 1)]); face(bm, [p + o, q + o, q + o + h, p + o + h], -nm, 1); face(bm, [p + h, q + h, q + o + h, p + o + h], UPV, 1)


board(V(-58, -40.0), V(58, -40.0), V(0, 1), 0); board(V(-61.0, -30), V(-61.0, 30), V(1, 0), 0); board(V(61.0, -30), V(61.0, 30), V(-1, 0), 0)
for sx in (-1, 1):
    for k in range(6):
        x0 = sx * (4.5 + k * 3.4); c = V(x0, 40.5)
        for w in (1, -1): face(bm, [c + V(-1.6, -.9, 0), c + V(1.6, -.9, 0), c + V(1.6, -.6, 2.1), c + V(-1.6, -.6, 2.1)], V(0, -1) * w, 2)
        face(bm, [c + V(-1.6, -.6, 2.1), c + V(1.6, -.6, 2.1), c + V(1.6, 1.4, 2.2), c + V(-1.6, 1.4, 2.2)], UPV, 2)
        obox(bm, c + V(0, .6, .45), V(1, 0), V(0, 1), UPV, 1.5, .5, .45, 3)
yt = FB
abox(bm, -3.2, 3.2, yt - .2, yt + 9, 0, .05, 1); face(bm, [(-3.2, yt + 8.9, 0), (3.2, yt + 8.9, 0), (3.2, yt + 8.9, 3.4), (-3.2, yt + 8.9, 3.4)], V(0, -1), 4)
for w in (-1, 1): abox(bm, w * 3.2, w * 3.5, yt - .2, yt + 9, 0, 4.2, 2)
new_obj('Boards', bm, '02_Bowl', [IM['boards'], conc_dk, white_p, seat_cols[N1], dark])
# the walls behind the upper tier up to the roof's underside
bm = bmesh.new()
for i in range(FRONT.N):
    a, b = FRONT.P(i, 0, D_U + 3), FRONT.P(i, 1, D_U + 3)
    if not INU(a.lerp(b, .5)): continue
    face(bm, [a + UPV * (Z_U - 1), b + UPV * (Z_U - 1), b + UPV * dome_z(b), a + UPV * dome_z(a)], -FRONT.nrm(i), 0)
new_obj('BackWall', bm, '02_Bowl', [conc_dk])

# ================================================================ outside: the ground and its parking, the trees
G_HALF = 340.0; AP = 210.0
OUT_POLY = [(q.x, q.y) for q in DOME]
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


trng = random.Random(2009)
def tree(bm, x, y, h, r):
    tube(bm, V(x, y, G_Z), V(x, y, G_Z + h * .6), .22, 0, 5, step=9); res = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0); bmesh.ops.scale(bm, vec=Vector((r, r, h * .32)), verts=res['verts']); bmesh.ops.translate(bm, vec=V(x, y, G_Z + h * .72), verts=res['verts']); uvl = bm.loops.layers.uv.verify()
    for f_ in {f_ for v_ in res['verts'] for f_ in v_.link_faces}:
        f_.material_index = 1
        for l in f_.loops: l[uvl].uv = (l.vert.co.x / 6, (l.vert.co.y + l.vert.co.z) / 6)


near_t, far_t = bmesh.new(), bmesh.new()
for x, y in OSM['trees']:
    if inside_poly(x, y, OUT_POLY) or max(abs(x), abs(y)) > G_HALF - 6: continue
    tb = near_t if max(abs(x), abs(y)) < AP else far_t
    tree(tb, x, y, trng.uniform(5, 9), trng.uniform(2.0, 3.2))
new_obj('Trees', near_t, '05_Outside', [trunk, foliage]); far_trees = new_obj('Trees_Far', far_t, '06_Backdrop', [trunk, foliage])
bm = bmesh.new(); ground_cells(bm, -G_HALF, G_HALF, -G_HALF, G_HALF, 10.0, lambda xa, xb, ya, yb: -AP <= xa and xb <= AP and -AP <= ya and yb <= AP); far_ground = new_obj('Ground_Far', bm, '06_Backdrop', [IM['ground']])
bm = bmesh.new()
for b in OSM['buildings']:
    pts_ = b['pts'][:-1] if b['pts'][0] == b['pts'][-1] else b['pts']
    if len(pts_) < 3 or max(max(abs(x), abs(y)) for x, y in pts_) > G_HALF - 2 or any(inside_poly(x, y, [(q.x * 1.05, q.y * 1.05) for q in DOME]) for x, y in pts_): continue
    try: h = float(b.get('height') or 0) or float(b.get('levels') or 0) * 3.2 or trng.choice((5, 7, 9, 12))
    except ValueError: h = 7
    prism_poly(bm, pts_, G_Z, G_Z + h, trng.randrange(3), 3)
abox(bm, 330, 331, 330, 331, 0, .1, 3)
buildings = new_obj('Buildings', bm, '06_Backdrop', city + [conc])
FLOOR_Z = -0.05; FX0, FX1, FY0, FY1 = -69.0, 69.0, -47.0, 47.0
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
        'side': ((-60.0, -80.0, 30.0), (10.0, 20.0, 24.0), 66.0), 'air': ((-380.0, -340.0, 280.0), (0.0, 0.0, 30.0), 40), 'out': ((40.0, -300.0, 2.0), (0.0, -100.0, 40.0), 52),
        'up': ((0.0, 0.0, 2.0), (0.0, 0.001, 60.0), 100), 'cam': ((0.0, 70.0, 34.0), (0.0, -12.0, 0.0), 46), 'end': ((-110.0, 10.0, 30.0), (0.0, 0.0, 30.0), 64),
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
pitch_img = finish('at_pitch', alb, grass_light, H, W)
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
floor_img = finish('at_floor', alb, floor_light, H, W)
floor.data.materials.clear(); floor.data.materials.append(image_material('M_Floor', floor_img, 0.9))

skip = ('Pitch_Lines', 'StadiumGoals', 'Ground_Far', 'Buildings', 'Trees_', 'ScreenFace_', 'RoofTop', 'RoofUnder')
export = [o for o in sc.objects if o.type == 'MESH' and not o.name.startswith(skip)]
DOME_OBJS = [o for o in sc.objects if o.name.startswith(('RoofTop', 'RoofUnder'))]
for o in export + SCREEN_FACES + DOME_OBJS + [goals, far_ground, buildings, far_trees]:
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
target.name = 'AttStadium'
select_only([far_ground, buildings, far_trees], far_ground)
bpy.ops.object.join()
backdrop = far_ground
backdrop.name = 'StadiumBackdrop'
bpy.context.view_layer.update()

SELF_LIT = {'M_Pitch', 'M_Floor', 'M_fascia', 'M_boards'}           # the LEDs light themselves
FIXED_LIGHT = {'M_ScreenBody': 0.55, 'M_truss': 0.34, 'M_panels': 0.95}   # the board's body; the roof's steel; its translucent panels lit by the sky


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


for o in DOME_OBJS: o.hide_render = True
bake_light(target, fill=0.30)
bake_light(backdrop, 32)
gc = goals.data.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER')
gc.data.foreach_set('color', [0.45, 0.45, 0.45, 1.0] * len(gc.data))
goals.data.color_attributes.active_color = gc
goals.data.color_attributes.render_color_index = goals.data.color_attributes.find('Col')

# the dome: left out of the bakes (under it the lights fall evenly), one light for each of its parts
select_only(DOME_OBJS, DOME_OBJS[0]); bpy.ops.object.join(); dome = DOME_OBJS[0]; dome.name = 'DomeRoof'
dc = dome.data.color_attributes.new('Col', 'BYTE_COLOR', 'CORNER')
mi = np.empty(len(dome.data.polygons), 'i'); dome.data.polygons.foreach_get('material_index', mi)
lt = np.empty(len(dome.data.polygons), 'i'); dome.data.polygons.foreach_get('loop_total', lt)
ls = np.empty(len(dome.data.polygons), 'i'); dome.data.polygons.foreach_get('loop_start', ls)
lv_ = {m.name.split('.')[0]: v for m, v in zip(dome.data.materials, [0] * len(dome.data.materials))}
light_of = {'M_RoofWhite': .92, 'M_panels': .95, 'M_truss': .34}
colv = np.ones((len(dome.data.loops), 4), 'f')
for p_, m_ in enumerate(mi): colv[ls[p_]:ls[p_] + lt[p_], :3] = light_of.get(dome.data.materials[m_].name.split('.')[0], .8) / GAIN
dc.data.foreach_set('color', colv.ravel()); dome.data.color_attributes.active_color = dc; dome.data.color_attributes.render_color_index = dome.data.color_attributes.find('Col')
objs = [target, goals, screens, backdrop, dome]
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


