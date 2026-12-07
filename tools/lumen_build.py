# Builds Lumen Field (Seattle, 2002, Ellerbe Becket; 'Seattle Stadium' at the World Cup of 2026) from
# nothing and exports it for the game.
#   blender -b --factory-startup --python tools/lumen_build.py -- <out.blend> <out.glb> <texture dir> [quick [shot ...]]
# Made without the user's photos, from the free ones on Wikimedia Commons (the World Cup's matches there:
# Belgium - Egypt, Bosnia and Herzegovina - Qatar, Egypt - Iran, USA - Belgium), OSM and what is
# written about it:
#   - OSM: the bowl's front (128 x 81 m), the outline, the two roofs over the sides (36 m high, 62 m
#     deep over the upper decks), the scoreboard tower over the north end (60 m), the Hawks Nest's wedge
#   - the photos: the white arches over both roofs, the sides' lower bowl, suites and upper deck under
#     the roofs, the south end's two tiers with its board between them, the open north end with the steep Hawks Nest
#     rising to the tower's tall World Cup board (FIFA WORLD CUP 2026, the emblem, SEATTLE) and a
#     screen on each corner showing the match; the blue ribbons with SEATTLE
# Estimated: the rows, the roofs' slope, the arches' height (58 m), the boards' sizes.
# The frame: x along the pitch (north), y a quarter turn left (west).
import bpy, bmesh, math, os, random, sys, time, json, bisect
import numpy as np
from mathutils import Vector, Matrix

ARGS = sys.argv[sys.argv.index('--') + 1:]
OUT_BLEND, OUT_GLB, TEX_DIR = ARGS[:3]
QUICK = 'quick' in ARGS[3:]
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, 'lumen')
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
SUN_AZ, SUN_EL = math.radians(200.0), math.radians(58.0)        # an afternoon in June at 47.6 degrees north: from the south-west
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
rng = np.random.default_rng(2002)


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
net_img = D.images.new('lu_net', 32 * NET_N, 32 * NET_N, alpha=True)
net_img.pixels.foreach_set(net_tile.ravel())
net_img.filepath_raw = TEX_DIR + '/lu_net.png'; net_img.file_format = 'PNG'; net_img.save(); net_img.pack()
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
def seat_mat(n, c): return image_material('M_Seat' + n, painted('lu_seat' + n, seat_tile(c)), 0.6)


def tex(h, w, base, fn):
    t = np.ones((h, w, 3), 'f') * np.array(base, 'f'); yy, xx = np.mgrid[0:h, 0:w]; fn(t, yy, xx); return t


def foliage_tex():
    t = np.ones((128, 128, 3), 'f') * np.array((0.05, 0.09, 0.03), 'f'); return np.clip(t * (1 + 0.35 * vnoise(128, 128, 6, 6) + 0.2 * rng.normal(0, 1, (128, 128)).astype('f'))[..., None], 0, 1)


def city_f(t, y, x): t[((x % 24) > 6) & ((x % 24) < 17) & ((y % 24) > 7) & ((y % 24) < 18)] = (0.20, 0.25, 0.31)
def glass_f(t, y, x): t[(x % 16) < 1] *= 1.35; t[(y % 24) < 2] *= 1.5; t[((y % 24) > 12) & ((y % 24) < 16)] *= .82





# the seats: navy and dark grey, a few lighter (the photos)
N1, N2, G1, G2 = range(4)
seat_cols = [seat_mat('N', (0.022, 0.035, 0.10)), seat_mat('N2', (0.035, 0.055, 0.15)), seat_mat('G', (0.09, 0.10, 0.11)), seat_mat('G2', (0.20, 0.21, 0.23))]
conc = principled('M_Concrete', (0.58, 0.58, 0.57), 0.9); conc_dk = principled('M_ConcreteDark', (0.20, 0.20, 0.21), 0.9)
dark = principled('M_Dark', (0.02, 0.02, 0.024), 0.9); white_p = principled('M_White', (0.82, 0.82, 0.80), 0.6)
steel_w = principled('M_SteelWhite', (0.85, 0.85, 0.84), 0.45); roof_m = principled('M_RoofTop', (0.42, 0.44, 0.46), 0.6)
IM = {n: image_material('M_' + n, load_asset(n + '.png'), 0.8) for n in ('fascia', 'boards', 'glass', 'skin', 'truss', 'ground')}
city = [image_material('M_City%d' % k, painted('lu_city%d' % k, tex(96, 96, c, city_f)), .9) for k, c in enumerate(((.62, .64, .66), (.52, .56, .60), (.70, .68, .62)))]
city += [image_material('M_City%d' % (3 + k), painted('lu_city%d' % (3 + k), np.clip(tex(96, 96, c, glass_f), 0, 1)), .5) for k, c in enumerate(((.26, .38, .50), (.10, .13, .17), (.36, .47, .56)))]
foliage = image_material('M_Foliage', painted('lu_foliage', foliage_tex()), .95); trunk = principled('M_Trunk', (0.16, 0.12, 0.09), 0.9)

# ================================================================ the plan (metres; the pitch at z = 0 and the ground round it as high)
# the bowl's front: OSM's inner ring, 128 x 81 m; the roofs, the tower and the Hawks Nest from OSM
FC = Vector((0.4, -0.15, 0))
FA, FB, FN = 64.0, 40.7, 5.0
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
    return G2 if g < .04 else G1 if h < .25 else N2 if h < .55 else N1


X_CUT = 88.0                                                         # the sides' upper decks end here, before the corner screens (the photos)
SIDE = lambda p: abs(p.y) > 40 and -110 < p.x < X_CUT                # the sides under the roofs
SOUTH = lambda p: p.x < -58 and abs(p.y) <= 40                       # the south end's two tiers
NORTH = lambda p: p.x > 58                                           # the open north end: the lower bowl only, then the Hawks Nest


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
# the lower bowl all round: 33 rows to 13.5 m (only 12 at the north end, in front of the Hawks Nest)
LOW = [(.6 + .82 * k, 1.42 + .82 * k, 1.0 + .38 * (k + 1)) for k in range(33)]
tunnel = lambda p, k: p.y > 0 and abs(p.x) < 3.2 and k < 9
tier('Low', FRONT, LOW, ALL, colour, keep=lambda p, k: not (NORTH(p) and k >= 12), gone=tunnel, z0=.38, mouths=((11, 4, 11),), aisle=3)
# the upper decks over the sides and the south end, the suites under their fronts
UP = [(29.5 + .84 * k, 30.34 + .84 * k, 19.5 + .52 * (k + 1)) for k in range(34)]
tier('Up', FRONT, UP, ALL, colour, keep=lambda p, k: SIDE(p) or (SOUTH(p) and k < 30), gone=lambda p, k: SOUTH(p) and abs(p.y) < 4.6 and k >= 14, z0=.52, mouths=((8, 4, 10), (21, 4, 10)), aisle=3)
# the north end behind the lower bowl's 12 rows (the photos of Belgium - Egypt): a walkway, a wide band
# of 12 rows between the corners, and on the podium behind it the Hawks Nest, a steep wedge of
# bleachers narrowing to the tower (OSM: x 75-113)
def cross(d, ax, val, pred):
    # where the bowl's line at d out crosses x (ax 0) or y (ax 1) = val
    for i in range(FRONT.N):
        a_, b_ = FRONT.P(i, 0, d), FRONT.P(i, 1, d)
        if (a_[ax] - val) * (b_[ax] - val) <= 0 and abs(b_[ax] - a_[ax]) > 1e-9:
            q_ = a_.lerp(b_, (val - a_[ax]) / (b_[ax] - a_[ax]))
            if pred(q_): return q_
    raise ValueError((d, ax, val))


def xprism(bm_, x0, x1, yz, mat):
    # a slab between x0 and x1 with the outline yz
    cy_, cz_ = sum(q_[0] for q_ in yz) / len(yz), sum(q_[1] for q_ in yz) / len(yz)
    face(bm_, [(x0, y, z) for y, z in yz], Vector((-1, 0, 0)), mat); face(bm_, [(x1, y, z) for y, z in yz], Vector((1, 0, 0)), mat)
    for k in range(len(yz)):
        (ya, za), (yb, zb) = yz[k], yz[(k + 1) % len(yz)]
        face(bm_, [(x0, ya, za), (x0, yb, zb), (x1, yb, zb), (x1, ya, za)], Vector((0, (ya + yb) / 2 - cy_, (za + zb) / 2 - cz_)), mat)


BAND_X, BAND_HW, POD_Z, NEST_X, NEST_END = 76.5, 34.0, 12.6, 88.5, 106.8
def bleachers(bm_, se_, x0, z0, rows, dx, dz, hw_fn, base, salt):
    n_all = 0
    for k in range(rows):
        xa, xb = x0 + dx * k, x0 + dx * (k + 1); z = z0 + dz * (k + 1); hw = hw_fn(k)
        face(bm_, [(xa, -hw, z), (xa, hw, z), (xb, hw, z), (xb, -hw, z)], UPV, 0)
        face(bm_, [(xa, -hw, z - dz), (xa, hw, z - dz), (xa, hw, z), (xa, -hw, z)], Vector((-1, 0, 0)), 1)
        for sy in (-1, 1): face(bm_, [(xa, sy * hw, base), (xb, sy * hw, base), (xb, sy * hw, z), (xa, sy * hw, z)], Vector((0, sy, 0)), 1)
        nb = max(1, round(2 * hw / 8.6)); bw = 2 * hw / nb                 # the blocks between the aisles
        for j in range(nb):
            ya, yb = -hw + j * bw + .45, -hw + (j + 1) * bw - .45; n = int((yb - ya) / SEAT_W); n_all += n
            m = N2 if h01(k // 3, j, salt) < .4 else N1
            face(se_, [(xa + .3, ya, z + .42), (xa + .3, yb, z + .42), (xa + .62, yb, z + .42), (xa + .62, ya, z + .42)], UPV, m, [(0, 0), (n, 0), (n, .45), (0, .45)])
            face(se_, [(xa + .62, ya, z + .42), (xa + .62, yb, z + .42), (xa + .70, yb, z + .84), (xa + .70, ya, z + .84)], Vector((-1, 0, 0)), m, [(0, .45), (n, .45), (n, 1), (0, 1)])
    return n_all


D_N, Z_N = LOW[11][1], LOW[11][2]
bm, se, fn_ = bmesh.new(), bmesh.new(), bmesh.new(); hn = 0
for i in range(FRONT.N):                                             # the walkway behind the 12 rows
    a_, b_ = FRONT.P(i, 0, D_N), FRONT.P(i, 1, D_N)
    if a_.x < 58 or b_.x < 58 or max(abs(a_.y), abs(b_.y)) > BAND_HW: continue
    face(bm, [(a_.x, a_.y, Z_N), (b_.x, b_.y, Z_N), (BAND_X, b_.y, Z_N), (BAND_X, a_.y, Z_N)], UPV, 0)
for sy in (-1, 1):
    q_ = cross(D_N, 1, sy * (BAND_HW - 1.5), lambda q_: q_.x > 58)
    face(bm, [(q_.x - 2, sy * BAND_HW, 0), (BAND_X, sy * BAND_HW, 0), (BAND_X, sy * BAND_HW, Z_N + 1.1), (q_.x - 2, sy * BAND_HW, Z_N + 1.1)], Vector((0, sy, 0)), 1)
    for k in range(5): abox(bm, BAND_X - 3.6, BAND_X - .8, sy * (6.0 + k * 5.4) - 1.9, sy * (6.0 + k * 5.4) + 1.9, Z_N, Z_N + 2.5, 2)   # the white boxes along it
BAND_Z0 = Z_N + 1.5
face(fn_, [(BAND_X, BAND_HW, Z_N), (BAND_X, -BAND_HW, Z_N), (BAND_X, -BAND_HW, BAND_Z0), (BAND_X, BAND_HW, BAND_Z0)], Vector((-1, 0, 0)), 0, [(0, 0), (2 * BAND_HW / 48, 0), (2 * BAND_HW / 48, 1), (0, 1)])
BAND_DZ = (POD_Z - BAND_Z0) / 12
hn += bleachers(bm, se, BAND_X, BAND_Z0, 12, .85, BAND_DZ, lambda k: BAND_HW, 0.0, 31)
BX1 = BAND_X + 12 * .85
face(bm, [(BX1, -BAND_HW, POD_Z), (BX1, BAND_HW, POD_Z), (NEST_END, BAND_HW, POD_Z), (NEST_END, -BAND_HW, POD_Z)], UPV, 1)       # the podium
for sy in (-1, 1):
    face(bm, [(BX1, sy * BAND_HW, 0), (NEST_END, sy * BAND_HW, 0), (NEST_END, sy * BAND_HW, POD_Z + 1.1), (BX1, sy * BAND_HW, POD_Z + 1.1)], Vector((0, sy, 0)), 1)
    face(bm, [(NEST_END, sy * 9.2, 0), (NEST_END, sy * BAND_HW, 0), (NEST_END, sy * BAND_HW, POD_Z + 1.1), (NEST_END, sy * 9.2, POD_Z + 1.1)], Vector((1, 0, 0)), 1)
    abox(bm, 95.0, 105.5, sy * 28.5 - 4.0, sy * 28.5 + 4.0, POD_Z, POD_Z + 4.2, 1)                                             # the stalls beside the wedge
NEST_Z0, NEST_ROWS = POD_Z + 1.5, 22; NEST_DX = (NEST_END - .6 - NEST_X) / NEST_ROWS
NEST_HW = lambda k: 26.5 - (26.5 - 9.0) * k / (NEST_ROWS - 1)
face(fn_, [(NEST_X, 26.5, POD_Z), (NEST_X, -26.5, POD_Z), (NEST_X, -26.5, NEST_Z0), (NEST_X, 26.5, NEST_Z0)], Vector((-1, 0, 0)), 0, [(0, 0), (53 / 48, 0), (53 / 48, 1), (0, 1)])
hn += bleachers(bm, se, NEST_X, NEST_Z0, NEST_ROWS, NEST_DX, .56, NEST_HW, POD_Z, 57)
# the blue walls closing the sides' ends: the lower bowl's at x 58, the upper decks' at X_CUT
for sy in (-1, 1):
    ok = lambda q_: q_.y * sy > 30 and q_.x > 0
    ya, yb = cross(D_N, 0, 58.0, ok).y, cross(LOW[-1][1] + .9, 0, 58.0, ok).y
    xprism(bm, 57.0, 59.8, [(ya, 0), (yb, 0), (yb, LOW[-1][2] + 1.2), (ya, Z_N + 1.2)], 3)
    yc, yd = cross(LOW[-1][1] + .6, 0, X_CUT, ok).y, cross(UP[-1][1] + 3, 0, X_CUT, ok).y
    xprism(bm, X_CUT - 1.7, X_CUT + 1.7, [(yc, 0), (yd, 0), (yd, UP[-1][2] + 1.3), (yc, 19.8)], 3)
blue_wall = principled('M_BlueWall', (0.035, 0.075, 0.36), 0.8)
new_obj('HawksNest', bm, '02_Bowl', [conc, conc_dk, white_p, blue_wall]); new_obj('Seats_HawksNest', se, '03_Seats', seat_cols); new_obj('NestFascia', fn_, '02_Bowl', [IM['fascia']]); SEATS['HawksNest'] = hn
print('SEATS', SEATS, sum(SEATS.values()))

# ================================================================ the walls, the ribbons, the suites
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
UPK = lambda p: SIDE(p) or SOUTH(p)
strip(bm, 0, 0, 1.0, 1, keep=TUN); strip(fs, -.02, .1, .95, 0, keep=TUN, uv_w=48.0)
D_L, Z_L = LOW[-1][1], LOW[-1][2]; D_U, Z_U = UP[-1][1], UP[-1][2]; D_S, Z_S = UP[29][1], UP[29][2]
flat(bm, D_L, D_L + .9, Z_L, 0, keep=lambda p: not NORTH(p)); strip(bm, D_L + .9, Z_L, Z_L + 1.1, 2, inward=True, keep=lambda p: not NORTH(p) and not UPK(p))
strip(fs, D_L + .9, Z_L, Z_L + 1.0, 0, uv_w=48.0, keep=UPK); strip(gl, D_L + 1.2, Z_L + 1.0, 19.0, 0, uv_w=8.0, keep=UPK)
flat(bm, D_L + .9, 29.5, 19.0, 2, -UPV, keep=UPK); strip(fs, 29.2, 18.0, 19.5, 0, uv_w=48.0, keep=UPK); flat(bm, 29.2, 29.5, 19.5, 2, keep=UPK)
flat(bm, D_U, D_U + 3, Z_U + .1, 0, keep=SIDE); strip(bm, D_U, Z_U, Z_U + 1.1, 2, keep=SIDE)
flat(bm, D_S, D_S + 3, Z_S + .1, 0, keep=SOUTH); strip(bm, D_S, Z_S, Z_S + 1.1, 2, keep=SOUTH)
strip(bm, D_L + .9, 0, Z_L + .1, 1, keep=lambda p: NORTH(p) and SIDE(p))
# the outside of the stands: concrete frames and dark glass up to their tops
for i in range(FRONT.N):
    m = FRONT.P(i, .5, 30)
    if NORTH(m) and not SIDE(FRONT.P(i, .5, D_U)): continue
    d_b, z_b = (D_U + 3, Z_U + 1.1) if SIDE(m) else (D_S + 3, Z_S + 1.1) if SOUTH(m) else (D_U + 3, Z_U + 1.1)
    a, b = FRONT.P(i, 0, d_b), FRONT.P(i, 1, d_b); L = (b - a).length
    face(bm, [a, b, b + UPV * z_b, a + UPV * z_b], FRONT.nrm(i), 3, [(0, 0), (L / 8, 0), (L / 8, z_b / 8), (0, z_b / 8)])
new_obj('Walls', bm, '02_Bowl', [conc, conc_dk, white_p, IM['skin']]); new_obj('Boxes', gl, '02_Bowl', [IM['glass']]); new_obj('Fascias', fs, '02_Bowl', [IM['fascia']])

# ================================================================ the roofs over the sides (OSM: 36 m, from 62 m out to 11 m off the field's
# wall), their steel under them, and the white arches over them holding them (the photos)
bm, un = bmesh.new(), bmesh.new()
for key, sy in (('roof_w', 1), ('roof_e', -1)):
    poly = [Vector((x, y, 0)) for x, y in OSM['ways'][key]]
    ys = [abs(q.y) for q in poly]; y_in, y_out = min(ys), max(ys)
    zr = lambda q: 32.5 + 3.5 * (1 - (abs(q.y) - y_in) / max(1.0, y_out - y_in))     # rising to its front edge
    N_ = 60
    for j in range(N_):
        xa, xb = -112 + 224 * j / N_, -112 + 224 * (j + 1) / N_
        def span(x):
            hits = []
            for k in range(len(poly)):
                a, b = poly[k], poly[(k + 1) % len(poly)]
                if (a.x - x) * (b.x - x) <= 0 and abs(b.x - a.x) > 1e-6:
                    t = (x - a.x) / (b.x - a.x); hits.append(a.y + (b.y - a.y) * t)
            return (min(hits, key=abs), max(hits, key=abs)) if len(hits) >= 2 else None
        sa, sb = span(xa + .01), span(xb - .01)
        if not sa or not sb: continue
        q = [Vector((xa, sa[0], 0)), Vector((xb, sb[0], 0)), Vector((xb, sb[1], 0)), Vector((xa, sa[1], 0))]
        face(bm, [v + UPV * (zr(v) + 1.6) for v in q], UPV, 0)
        face(un, [v + UPV * zr(v) for v in q], -UPV, 0, [(v.x / 12, v.y / 12) for v in q])
        face(un, [q[0] + UPV * zr(q[0]), q[1] + UPV * zr(q[1]), q[1] + UPV * (zr(q[1]) + 1.6), q[0] + UPV * (zr(q[0]) + 1.6)], Vector((0, -sy, 0)), 1)
new_obj('RoofTop', bm, '04_Roof', [roof_m]); new_obj('RoofUnder', un, '04_Roof', [IM['truss'], white_p])
bm = bmesh.new(); X_A, Z_A0, Z_A1, Y_A = 112.0, 34.0, 58.0, 76.0
for sy in (-1, 1):
    pts = [Vector((x, sy * Y_A, Z_A0 + (Z_A1 - Z_A0) * (1 - (x / X_A) ** 2))) for x in [-X_A + 2 * X_A * j / 32 for j in range(33)]]
    for j in range(32):
        a, b = pts[j], pts[j + 1]
        tube(bm, a, b, 1.1, 0, 8, step=99); tube(bm, a - UPV * 3.0, b - UPV * 3.0, .5, 0, 6, step=99)
        tube(bm, a, b - UPV * 3.0, .25, 0, 4, step=99)
        if j % 2 == 0: tube(bm, a - UPV * 3.0, Vector((a.x, a.y - sy * 14, 36.0)), .18, 0, 4, step=99)
new_obj('Arches', bm, '05_Outside', [steel_w])

# ================================================================ the boards: the tower over the north end with its tall World Cup board (OSM: 60 m),
# a screen on each north corner, the south end's board over its upper tier (the photos)
live = principled('M_LiveScreen', (1, 1, 1), 0.4, (0.1, 0.1, 0.1), 1.0)
body_mat = principled('M_ScreenBody', (0.30, 0.31, 0.32), 0.6)
sf_, bm = bmesh.new(), bmesh.new()
U = lambda a, b, c, d: [(a, c), (b, c), (b, d), (a, d)]
abox(bm, 106.8, 113.2, -9.2, 9.2, 0, 60.0, 0)
TX, TW, TZ0, TZ1 = 106.6, 13.0, 25.0, 57.0
face(sf_, [Vector((TX, TW / 2, TZ0)), Vector((TX, -TW / 2, TZ0)), Vector((TX, -TW / 2, TZ1)), Vector((TX, TW / 2, TZ1))], Vector((-1, 0, 0)), 0, U(0, .25, 0, 1))
for sy in (-1, 1):                                                   # the corner screens on their towers, turned to the middle
    c = Vector((97.0, sy * 47.0, 0)); nm = Vector((-1.0, -sy * .55, 0)).normalized(); r = Vector((nm.y, -nm.x, 0)) * -1
    HWS, ZS0 = 9.5, 20.0; ZS1 = ZS0 + 2 * HWS * 9 / 16
    a, b = c - r * HWS, c + r * HWS
    face(sf_, [a + UPV * ZS0, b + UPV * ZS0, b + UPV * ZS1, a + UPV * ZS1], nm, 0, U(.25, .75, 1 - 576 / 1024, 1))
    obox(bm, c - nm * .7 + UPV * (ZS0 + ZS1) / 2, r.normalized(), (-nm).normalized(), UPV, HWS + .5, .6, (ZS1 - ZS0) / 2 + .5, 0)
    obox(bm, c - nm * 3.6 + UPV * (ZS1 / 2), r.normalized(), (-nm).normalized(), UPV, 4.2, 2.4, ZS1 / 2, 1)
# the south end (the photo of the attendance board): the board between the tiers, in the suites' band;
# over the upper tier a board on each corner and the flag tower in the gap in the middle
SX = FC.x - FA - LOW[-1][1] - .55; SW = 17.0; SZ0 = LOW[-1][2] + .9; SZ1 = SZ0 + SW * 448 / 1536
face(sf_, [Vector((SX, -SW / 2, SZ0)), Vector((SX, SW / 2, SZ0)), Vector((SX, SW / 2, SZ1)), Vector((SX, -SW / 2, SZ1))], Vector((1, 0, 0)), 0, U(.25, 1, 0, 448 / 1024))
abox(bm, SX - .5, SX - .05, -SW / 2 - .35, SW / 2 + .35, SZ0 - .3, SZ1 + .3, 0)
TOPX, TOPZ = FC.x - FA - UP[29][1] - 2.0, UP[29][2] + 3.0
for sy in (-1, 1):
    yc = sy * 24.0; HWT = 8.0
    face(sf_, [Vector((TOPX, yc - HWT, TOPZ)), Vector((TOPX, yc + HWT, TOPZ)), Vector((TOPX, yc + HWT, TOPZ + 9.0)), Vector((TOPX, yc - HWT, TOPZ + 9.0))], Vector((1, 0, 0)), 0, U(.25, .75, 1 - 576 / 1024, 1))
    abox(bm, TOPX - 1.3, TOPX - .1, yc - HWT - .5, yc + HWT + .5, TOPZ - .5, TOPZ + 9.5, 0, bottom=True)
    for y in (yc - 5, yc + 5): tube(bm, Vector((TOPX - .7, y, UP[29][2])), Vector((TOPX - .7, y, TOPZ)), .35, 0, 8, step=99)
TWX0 = FC.x - FA - UP[14][0]; TWZ = UP[13][2]
abox(bm, TWX0 - 9.0, TWX0, -4.4, 4.4, TWZ - 6.0, TWZ + 1.2, 2, bottom=True)                       # its deck, where the 12th man's flag is raised
abox(bm, TOPX - 4.0, TWX0 - 9.0, -4.4, 4.4, TWZ - 6.0, TOPZ + 3.0, 2)
abox(bm, TOPX - 4.6, TWX0 - 8.0, -6.0, 6.0, TOPZ + 3.0, TOPZ + 3.5, 2, bottom=True)
for sy in (-1, 1):
    for x in (TOPX - 4.2, TWX0 - 8.4): tube(bm, Vector((x, sy * 5.6, TOPZ + 3.5)), Vector((x, sy * 5.6, TOPZ + 8.0)), .22, 2, 6, step=99)
abox(bm, TOPX - 4.6, TWX0 - 8.0, -6.0, 6.0, TOPZ + 8.0, TOPZ + 8.5, 2, bottom=True)
abox(bm, TWX0 - 8.2, TWX0 - 7.9, -5.6, 5.6, TOPZ + 8.5, TOPZ + 10.6, 3)
tube(bm, Vector((TOPX - 2.0, 0, TOPZ + 8.5)), Vector((TOPX - 2.0, 0, TOPZ + 24.0)), .14, 2, 6, step=99)
new_obj('ScreenBody', bm, '04_Roof', [body_mat, conc_dk, white_p, blue_wall]); SCREEN_FACES = [new_obj('ScreenFace_0', sf_, '04_Roof', [live])]

# ================================================================ boards round the pitch, the benches on the west
bm = bmesh.new(); V = lambda x, y, z=0: Vector((x, y, z))
def board(a, b, nm, mat):
    if (b - a).dot((-nm).cross(UPV)) < 0: a, b = b, a
    L = (b - a).length; n_ = max(1, math.ceil(L / 4)); o = -nm * .3; h = UPV * .96
    for k in range(n_):
        p, q = a.lerp(b, k / n_), a.lerp(b, (k + 1) / n_); face(bm, [p, q, q + h, p + h], nm, mat, [(L * k / n_ / 32, 0), (L * (k + 1) / n_ / 32, 0), (L * (k + 1) / n_ / 32, 1), (L * k / n_ / 32, 1)]); face(bm, [p + o, q + o, q + o + h, p + o + h], -nm, 1); face(bm, [p + h, q + h, q + o + h, p + o + h], UPV, 1)


board(V(-58, -37.6), V(58, -37.6), V(0, 1), 0); board(V(-60.0, -30), V(-60.0, 30), V(1, 0), 0); board(V(60.0, -30), V(60.0, 30), V(-1, 0), 0)
for sx in (-1, 1):
    for k in range(6):
        x0 = sx * (4.5 + k * 3.4); c = V(x0, 38.2)
        for w in (1, -1): face(bm, [c + V(-1.6, -.9, 0), c + V(1.6, -.9, 0), c + V(1.6, -.6, 2.1), c + V(-1.6, -.6, 2.1)], V(0, -1) * w, 2)
        face(bm, [c + V(-1.6, -.6, 2.1), c + V(1.6, -.6, 2.1), c + V(1.6, 1.4, 2.2), c + V(-1.6, 1.4, 2.2)], UPV, 2)
        obox(bm, c + V(0, .6, .45), V(1, 0), V(0, 1), UPV, 1.5, .5, .45, 3)
yt = FB + FC.y
abox(bm, -3.2, 3.2, yt - .2, yt + 9, 0, .05, 1); face(bm, [(-3.2, yt + 8.9, 0), (3.2, yt + 8.9, 0), (3.2, yt + 8.9, 3.4), (-3.2, yt + 8.9, 3.4)], V(0, -1), 4)
for w in (-1, 1): abox(bm, w * 3.2, w * 3.5, yt - .2, yt + 9, 0, 4.2, 2)
new_obj('Boards', bm, '02_Bowl', [IM['boards'], conc_dk, white_p, seat_cols[N1], dark])

# ================================================================ outside: the ground, Pioneer Square and SoDo round it, the trees
G_HALF = 340.0; AP = 210.0
OUT_POLY = [(q.x, q.y) for q in OUTLINE]
def ground_cells(bm, x0, x1, y0, y1, step, skip):
    for ix in range(round((x1 - x0) / step)):
        for iy in range(round((y1 - y0) / step)):
            xa, xb, ya, yb = x0 + ix * step, x0 + (ix + 1) * step, y0 + iy * step, y0 + (iy + 1) * step
            if skip(xa, xb, ya, yb): continue
            q = [(xa, ya), (xb, ya), (xb, yb), (xa, yb)]; face(bm, [(x, y, G_Z) for x, y in q], UPV, 0, [((x + 360) / 720, (y + 360) / 720) for x, y in q])


# the open north end: the lower bowl has only 12 rows there, so between their back and the outline lies
# the concourse round the Hawks Nest: a floor (else the model stood open there, the sky under it) and
# the back wall of those 12 rows
LOWN_POLY = [(FRONT.P(i, 0, D_N).x, FRONT.P(i, 0, D_N).y) for i in range(FRONT.N)]
UNDER_POLY = [(FRONT.P(i, 0, 20.0).x, FRONT.P(i, 0, 20.0).y) for i in range(FRONT.N)]   # the ground runs on under the stands (the outline lies outside their skin in places)
north_gap = lambda x, y: x > 58 and not inside_poly(x, y, LOWN_POLY)
bm = bmesh.new(); ground_cells(bm, -AP, AP, -AP, AP, 5.0, lambda xa, xb, ya, yb: all(inside_poly(x, y, UNDER_POLY) for x in (xa, xb) for y in (ya, yb)) and not north_gap((xa + xb) / 2, (ya + yb) / 2)); new_obj('Ground', bm, '05_Outside', [IM['ground']])
bm = bmesh.new()
for i in range(FRONT.N):
    a_, b_ = FRONT.P(i, 0, D_N), FRONT.P(i, 1, D_N)
    if not NORTH(a_.lerp(b_, .5)): continue
    zt_ = Z_N if max(abs(a_.y), abs(b_.y)) <= BAND_HW else Z_N + 1.1
    face(bm, [(a_.x, a_.y, G_Z), (b_.x, b_.y, G_Z), (b_.x, b_.y, zt_), (a_.x, a_.y, zt_)], FRONT.nrm(i), 0)
new_obj('NorthBack', bm, '02_Bowl', [conc])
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
    if inside_poly(x, y, OUT_POLY) or max(abs(x), abs(y)) > G_HALF - 6: continue
    tb = near_t if max(abs(x), abs(y)) < AP else far_t
    tree(tb, x, y, trng.uniform(5, 9), trng.uniform(2.0, 3.0))
new_obj('Trees', near_t, '05_Outside', [trunk, foliage]); far_trees = new_obj('Trees_Far', far_t, '06_Backdrop', [trunk, foliage])
bm = bmesh.new(); ground_cells(bm, -G_HALF, G_HALF, -G_HALF, G_HALF, 10.0, lambda xa, xb, ya, yb: -AP <= xa and xb <= AP and -AP <= ya and yb <= AP); far_ground = new_obj('Ground_Far', bm, '06_Backdrop', [IM['ground']])
bm = bmesh.new(); placed = []
def raise_block(pts_, h):
    # one block of the town; a part standing inside a block already there only adds what rises over it,
    # in the same stone (two walls in one place flicker in the game)
    cx_, cy_ = sum(q_[0] for q_ in pts_) / len(pts_), sum(q_[1] for q_ in pts_) / len(pts_); z0, m = G_Z, trng.randrange(3)
    for poly_, h_, m_ in placed:
        if inside_poly(cx_, cy_, poly_):
            if h <= h_ + .5: return
            z0, m = max(z0, G_Z + h_), m_
    placed.append((pts_, h, m)); prism_poly(bm, pts_, z0, G_Z + h, m, 6)


blocks = []
for b in OSM['buildings']:
    pts_ = b['pts'][:-1] if b['pts'][0] == b['pts'][-1] else b['pts']
    if len(pts_) < 3 or max(max(abs(x), abs(y)) for x, y in pts_) > G_HALF - 2 or any(inside_poly(x, y, OUT_POLY) for x, y in pts_): continue
    try: h = float(b.get('height') or 0) or float(b.get('levels') or 0) * 3.4 or trng.choice((8, 12, 16, 20))
    except ValueError: h = 12
    blocks.append((pts_, h))
for p_ in OSM['parts']:
    try: h = float(p_.get('height') or 0)
    except ValueError: h = 0
    pts_ = p_['pts'][:-1] if p_['pts'][0] == p_['pts'][-1] else p_['pts']
    if h < 20 or len(pts_) < 3 or max(max(abs(x), abs(y)) for x, y in pts_) > G_HALF - 2 or any(inside_poly(x, y, OUT_POLY) for x, y in pts_) or min(abs(x) for x, y in pts_) < 140: continue
    blocks.append((pts_, h))
for pts_, h in sorted(blocks, key=lambda q_: -abs(sum(q_[0][k][0] * q_[0][(k + 1) % len(q_[0])][1] - q_[0][(k + 1) % len(q_[0])][0] * q_[0][k][1] for k in range(len(q_[0]))))): raise_block(pts_, h)
# downtown beyond Pioneer Square, as it stands over the north end on the photos: glass towers, drawn
# nearer than they are (the model ends 340 m out)
srng = random.Random(1962)
for k in range(15):
    x = srng.uniform(262, 322); y = -185 + 370 * (k + .5) / 15 + srng.uniform(-6, 6); w_, d_ = srng.uniform(22, 34), srng.uniform(20, 30)
    h = srng.uniform(85, 150) * (1.25 if abs(y) < 90 else .85); m = 3 + srng.randrange(3)
    if any(inside_poly(x, y, poly_) for poly_, h_, m_ in placed): x = 326 - d_ / 2
    prism_poly(bm, [(x - d_ / 2, y - w_ / 2), (x + d_ / 2, y - w_ / 2), (x + d_ / 2, y + w_ / 2), (x - d_ / 2, y + w_ / 2)], G_Z, G_Z + h, m, 6)
    if k % 3 == 0: prism_poly(bm, [(x - d_ / 4, y - w_ / 4), (x + d_ / 4, y - w_ / 4), (x + d_ / 4, y + w_ / 4), (x - d_ / 4, y + w_ / 4)], G_Z + h, G_Z + h + srng.uniform(8, 20), m, 6)
buildings = new_obj('Buildings', bm, '06_Backdrop', city + [conc])
FLOOR_Z = -0.05; FX0, FX1, FY0, FY1 = -65.0, 66.0, -41.5, 41.0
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
        'p7': ((-15.0, -80.0, 30.0), (10.0, 20.0, 10.0), 62.0), 'air': ((-330.0, -300.0, 260.0), (0.0, 0.0, 20.0), 40), 'north': ((-40.0, 10.0, 22.0), (110.0, 0.0, 34.0), 58), 'ne': ((20.0, -150.0, 75.0), (85.0, 0.0, 5.0), 50), 'nw': ((20.0, 150.0, 75.0), (85.0, 0.0, 5.0), 50),
        'n6': ((-112.0, 4.0, 44.0), (95.0, 0.0, 14.0), 52), 's5': ((35.0, 0.0, 20.0), (-110.0, 0.0, 26.0), 34),
        'up': ((0.0, 0.0, 2.0), (0.0, 0.001, 60.0), 100), 'cam': ((0.0, 70.0, 34.0), (0.0, -12.0, 0.0), 46), 'south': ((50.0, 20.0, 24.0), (-110.0, 0.0, 30.0), 60),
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
pitch_img = finish('lu_pitch', alb, grass_light, H, W)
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
floor_img = finish('lu_floor', alb, floor_light, H, W)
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
target.name = 'LumenStadium'
select_only([far_ground, buildings, far_trees], far_ground)
bpy.ops.object.join()
backdrop = far_ground
backdrop.name = 'StadiumBackdrop'
bpy.context.view_layer.update()

SELF_LIT = {'M_Pitch', 'M_Floor', 'M_fascia', 'M_boards'}           # the LEDs light themselves
FIXED_LIGHT = {'M_ScreenBody': 0.55, 'M_truss': 0.30}   # the screens' bodies; the roof's dark frame (photos)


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


