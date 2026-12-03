# Builds the Estadio Nacional del Peru (Lima, 1952; rebuilt 2011 by Jose Bentin Diez
# Canseco and others) from nothing and exports it for the game.
#   blender -b --factory-startup --python tools/nacional_build.py -- <out.blend> <out.glb> <texture dir> [quick [shot ...]]
# The facts (photos img/1-13.png of Dec 2026, the 2009 project's sections, the aerial photo, OSM, Commons):
#   - measured from photo 7 (camera solved from the pitch, errors 0.4-2.9 px): the last row
#     16.5 m, the boxes 18.9-27.9 m in four storeys, the roof's edge about 33 m, the tower's top about 55 m
#   - the track's inner edge 36 m from its axis, the stands' foot 43.5 m, the roof's outer edge about 91 m (OSM, aerial)
#   - the north's tower stands in the gap of the roof; the cup of the restaurant in the south-west
# Estimated: the rows between those heights, the screens' size (10 x 5.6 m) and the second one's place, the facade's red dashes.
# The frame: x towards the north (the tower), y towards the west (the match camera's side).
import bpy, bmesh, math, os, random, sys, time, json, bisect
import numpy as np
from mathutils import Vector, Matrix

ARGS = sys.argv[sys.argv.index('--') + 1:]
OUT_BLEND, OUT_GLB, TEX_DIR = ARGS[:3]
QUICK = 'quick' in ARGS[3:]
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, 'nacional')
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
SUN_AZ, SUN_EL = math.radians(70.0), math.radians(60.0)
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
def seat_mat(n, c): return image_material('M_Seat' + n, painted('ln_seat' + n, seat_tile(c)), 0.6)


def tex(h, w, base, fn):
    t = np.ones((h, w, 3), 'f') * np.array(base, 'f'); yy, xx = np.mgrid[0:h, 0:w]; fn(t, yy, xx); return t


def foliage_tex():
    t = np.ones((128, 128, 3), 'f') * np.array((0.06, 0.09, 0.035), 'f'); return np.clip(t * (1 + 0.35 * vnoise(128, 128, 6, 6) + 0.2 * rng.normal(0, 1, (128, 128)).astype('f'))[..., None], 0, 1)


def city_f(t, y, x): t[((x % 24) > 6) & ((x % 24) < 17) & ((y % 24) > 7) & ((y % 24) < 18)] = (0.10, 0.11, 0.13)
def glass_f(t, y, x): t[(x % 32) < 2] = (.20, .20, .19); t[y < 3] = (.2, .2, .19); t[(y > 40) & ((x % 32) > 2)] *= 1.5
def memb_f(t, y, x): t[(x % 64) < 3] *= .72; t[:] *= (1 - .05 * np.sin(x / 64 * np.pi * 2))[..., None]
def panel_f(t, y, x): t[(x % 64) < 8] = (.40, .37, .33)


WHT, WHT2, MAR, MAR2 = range(4)
seat_cols = [seat_mat('W', (0.64, 0.63, 0.61)), seat_mat('W2', (0.55, 0.54, 0.53)), seat_mat('M', (0.27, 0.045, 0.065)), seat_mat('M2', (0.31, 0.06, 0.08))]
conc = principled('M_Concrete', (0.40, 0.385, 0.36), 0.9); conc_dk = principled('M_ConcreteDark', (0.22, 0.21, 0.20), 0.9); red = principled('M_Red', (0.50, 0.022, 0.03), 0.8); yellow = principled('M_Yellow', (0.60, 0.40, 0.06), 0.85)
white_p = principled('M_White', (0.72, 0.71, 0.69), 0.7); dark = principled('M_Dark', (0.03, 0.03, 0.032), 0.9); steel = principled('M_Steel', (0.22, 0.205, 0.18), 0.5); steel_lt = principled('M_SteelLight', (0.55, 0.54, 0.52), 0.5)
roofw = image_material('M_RoofWhite', painted('ln_roof', tex(64, 64, (.70, .69, .655), memb_f)), .7); membrane = image_material('M_Membrane', painted('ln_memb', tex(64, 64, (.50, .455, .37), memb_f)), .8)
lamp = principled('M_Lamp', (0.95, 0.95, 0.90), 0.3); glass_b = image_material('M_Boxes', painted('ln_boxes', tex(64, 128, (.055, .07, .075), glass_f)), .3); panels = image_material('M_Panels', painted('ln_panels', tex(32, 64, (.46, .022, .028), panel_f)), .8)
IM = {n: image_material('M_' + n, load_asset(n + '.png'), 0.8) for n in ('facade', 'boards', 'salida', 'clock', 'ground')}
city = [image_material('M_City%d' % k, painted('ln_city%d' % k, tex(96, 96, c, city_f)), .9) for k, c in enumerate(((.60, .58, .54), (.46, .34, .26), (.52, .46, .38)))]
foliage = image_material('M_Foliage', painted('ln_foliage', foliage_tex()), .95); trunk = principled('M_Trunk', (0.12, 0.09, 0.07), 0.9)
fence = alpha_material('M_Fence', mask_rgba('ln_fence', 4, 4, (0.55, 0.60, 0.62), lambda y, x: 0.0 * y + 0.42), 0.2)
balu = alpha_material('M_Balustrade', mask_rgba('ln_balu', 4, 4, (0.62, 0.72, 0.75), lambda y, x: 0.0 * y + 0.40), 0.1)

# ================================================================ the plan: straights of 86 m and half circles, radius 43.5 m at the stands' foot (OSM)
HS, R0, NS, NC = 43.0, 43.5, 12, 24


def build_nodes():
    out = []
    for k in range(NC): a = -math.pi / 2 + math.pi * k / NC; out.append((Vector((HS + R0 * math.cos(a), R0 * math.sin(a), 0)), Vector((math.cos(a), math.sin(a), 0)), 'N'))
    for k in range(NS): out.append((Vector((HS - 2 * HS * k / NS, R0, 0)), Vector((0, 1, 0)), 'W'))
    for k in range(NC): a = math.pi / 2 + math.pi * k / NC; out.append((Vector((-HS + R0 * math.cos(a), R0 * math.sin(a), 0)), Vector((math.cos(a), math.sin(a), 0)), 'S'))
    for k in range(NS): out.append((Vector((-HS + 2 * HS * k / NS, -R0, 0)), Vector((0, -1, 0)), 'E'))
    return out


ND_ = build_nodes(); NP = len(ND_); side = lambda i: ND_[i % NP][2]


def P(i, u, d):
    a, b = ND_[i % NP], ND_[(i + 1) % NP]; return (a[0] + a[1] * d).lerp(b[0] + b[1] * d, u)


def out_n(i): return ND_[i % NP][1].lerp(ND_[(i + 1) % NP][1], .5).normalized()


CUM = [0.0]
for i in range(NP): CUM.append(CUM[-1] + (P(i, 1, 17) - P(i, 0, 17)).length)
aisle = lambda j: (j % 2 == 0)
SEATS = {}


def seat_geo(bm, pa, pb, back, m, q):
    at = lambda t, h, k: pa[k].lerp(pb[k], t) + Vector((0, 0, h))
    face(bm, [at(.40, .42, 0), at(.40, .42, 1), at(.74, .42, 1), at(.74, .42, 0)], UPV, m, [(q, 0), (q + 1, 0), (q + 1, .45), (q, .45)]); face(bm, [at(.74, .42, 0), at(.74, .42, 1), at(.80, .84, 1), at(.80, .84, 0)], -back, m, [(q, .45), (q + 1, .45), (q + 1, 1), (q, 1)])


def wave(i, u, d):
    # the maroon hills in the white (photos 1, 3, 8, 9): half circles along the bowl
    s = CUM[i] + (CUM[i + 1] - CUM[i]) * u; c = (s + 12) % 46 - 23
    return c * c + (d - 10) ** 2 < 17.5 ** 2 and c * c + (d + 2) ** 2 > 9 ** 2 if side(i) in 'NS' else c * c + (d - 16) ** 2 < 15 ** 2


TUN = lambda p: p.x < -300


def tier(name, rows, sides, mouths, gone=lambda p, k: False, z0=.3):
    st, se, sr, mo = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(); cnt = 0; cut = {}
    for f, n in mouths:
        for k in range(f, f + n): cut[k] = f
    mm = lambda j, f: (j + f // 4) % 6 == 0                                     # which stairways have a mouth in this row of them
    MW = 1.5
    for k, (d0, d1, z) in enumerate(rows):
        zp = rows[k - 1][2] if k else z - z0
        for i in range(NP):
            if side(i) not in sides: continue
            A0, A1, B0, B1 = P(i, 0, d0), P(i, 1, d0), P(i, 0, d1), P(i, 1, d1); L = (A1 - A0).length; nm = out_n(i)
            near = lambda u: k in cut and ((mm(i, cut[k]) and u * L < MW) or (mm((i + 1) % NP, cut[k]) and (1 - u) * L < MW))
            n = max(1, math.ceil(L / .8))
            for s in range(n):
                u0, u1 = s / n, (s + 1) / n; pm = A0.lerp(A1, (u0 + u1) / 2)
                if near((u0 + u1) / 2) or gone(pm, k): continue
                a0, a1, b0, b1 = A0.lerp(A1, u0), A0.lerp(A1, u1), B0.lerp(B1, u0), B0.lerp(B1, u1)
                face(st, [(a0.x, a0.y, z), (a1.x, a1.y, z), (b1.x, b1.y, z), (b0.x, b0.y, z)], UPV, 0); face(st, [(a0.x, a0.y, zp), (a1.x, a1.y, zp), (a1.x, a1.y, z), (a0.x, a0.y, z)], -nm, 1)
            al, ar = aisle(i), aisle(i + 1); c0, c1 = (.65 / L if al else 0), 1 - (.65 / L if ar else 0)
            for ua, ub in ([(0, c0)] if al else []) + ([(c1, 1)] if ar else []):
                if near((ua + ub) / 2) or gone(A0.lerp(A1, (ua + ub) / 2), k): continue
                f0, f1, g0, g1 = (q + Vector((0, 0, z + .012)) for q in (A0.lerp(A1, ua), A0.lerp(A1, ub), B0.lerp(B1, ua), B0.lerp(B1, ub))); m0, m1 = f0.lerp(g0, .5), f1.lerp(g1, .5); h = Vector((0, 0, (z - zp) / 2))
                face(sr, [f0, f1, m1, m0], UPV); face(sr, [m0 + h, m1 + h, g1 + h, g0 + h], UPV); face(sr, [m0, m1, m1 + h, m0 + h], -nm)
            us = (c1 - c0) * L; ns = max(1, round(us / SEAT_W)); sw = us / ns; zv = Vector((0, 0, z))
            for q in range(ns):
                ua, ub = c0 + q * sw / L, c0 + (q + 1) * sw / L; um = (ua + ub) / 2
                if near(um) or gone(A0.lerp(A1, um), k): continue
                h = (k * 7 + i * 13 + q // 5) % 4; m = (MAR if h else MAR2) if wave(i, um, d0 + .5) else (WHT if h else WHT2)
                seat_geo(se, [A0.lerp(A1, ua) + zv, A0.lerp(A1, ub) + zv], [B0.lerp(B1, ua) + zv, B0.lerp(B1, ub) + zv], nm, m, q); cnt += 1
    for f, n in mouths:
        for j in range(NP):
            if not mm(j, f) or side(j) not in sides or side(j - 1) not in sides: continue
            c, nm, _ = ND_[j]; tg = Vector((-nm.y, nm.x, 0)); d0, d1 = rows[f][0], rows[f + n - 1][1]; zf = rows[f - 1][2]; zt = zf + 2.3; W = lambda d, w, z: c + nm * d + tg * w + Vector((0, 0, z))
            if gone(c + nm * d0, f): continue
            face(mo, [W(d0, -MW, zf), W(d0, MW, zf), W(d1, MW, zf), W(d1, -MW, zf)], UPV, 0); face(mo, [W(d1 - .5, -MW, zf), W(d1 - .5, MW, zf), W(d1 - .5, MW, zt), W(d1 - .5, -MW, zt)], -nm, 1)
            face(mo, [W(d1 - .6, -MW, zt), W(d1 - .6, MW, zt), W(d1, MW, zt), W(d1, -MW, zt)], UPV, 0); r_ = nm.cross(UPV); sg = 1 if tg.dot(r_) > 0 else -1
            face(mo, [W(d1 - .65, -sg * MW, zt - .1), W(d1 - .65, sg * MW, zt - .1), W(d1 - .65, sg * MW, zt + .75), W(d1 - .65, -sg * MW, zt + .75)], -nm, 2, [(0, 0), (1, 0), (1, 1), (0, 1)])
            for w in (-1, 1):
                for o, sgn in ((0, -1), (.15, 1)): face(mo, [W(d0, w * (MW + o), zf - .3), W(d1, w * (MW + o), zf - .3), W(d1, w * (MW + o), zt + .6), W(d0, w * (MW + o), zf + 1.0)], tg * w * sgn, 3)
    new_obj('Bowl_' + name, st, '02_Bowl', [conc, conc_dk]); new_obj('Seats_' + name, se, '03_Seats', seat_cols); new_obj('Stairs_' + name, sr, '02_Bowl', [yellow]); new_obj('Mouths_' + name, mo, '02_Bowl', [conc, dark, IM['salida'], red]); SEATS[name] = cnt


def end_z(k): return 2.6 + .385 * k
END = [(1.0 + .86 * k, 1.86 + .86 * k, end_z(k)) for k in range(37)]
tier('End', END, 'NS', ((10, 6), (21, 6)), lambda p, k: p.x > 0 and abs(p.y) < 2.6 and k < 9, .42)
LOWR = [(1.0 + .8 * k, 1.8 + .8 * k, 1.6 + .33 * k) for k in range(14)]
tier('Low', LOWR, 'EW', (), lambda p, k: p.y > 0 and abs(p.x) < 7 and k < 4)
UPR = [(13.4 + .8 * k, 14.2 + .8 * k, 9.4 + .305 * k) for k in range(24)]
tier('Up', UPR, 'EW', ((7, 6), (15, 6)))
print('SEATS', SEATS, sum(SEATS.values()))

# ================================================================ walls, fronts, the boxes
bm, gl, fe = bmesh.new(), bmesh.new(), bmesh.new(); WM = [conc, conc_dk, red, white_p, dark, glass_b, panels, steel, IM['facade'], yellow]


def strip(bm_, d, z0, z1, mat, sides, inward=True, ulen=None, d2=None, gap=False, off=0.0):
    s = off
    for i in range(NP):
        a, b = P(i, 0, d), P(i, 1, d); L = (b - a).length
        if side(i) in sides and not (gap and near_gap(i)):
            nm = out_n(i) * (-1 if inward else 1); c, e = P(i, 0, d if d2 is None else d2), P(i, 1, d if d2 is None else d2); uv = None
            if ulen:
                ua, ub = s / ulen, (s + L) / ulen
                if (b - a).dot((-nm).cross(UPV)) < 0: ua, ub = -ua, -ub
                uv = [(ua, 0), (ub, 0), (ub, 1), (ua, 1)]
            face(bm_, [(a.x, a.y, z0), (b.x, b.y, z0), (e.x, e.y, z1), (c.x, c.y, z1)], nm, mat, uv)
        s += L


def flat(bm_, d0, d1, z, mat, sides, want, gap=False, z1=None):
    for i in range(NP):
        if side(i) not in sides or (gap and near_gap(i)): continue
        z1_ = z if z1 is None else z1
        a, b, c, e = P(i, 0, d0), P(i, 1, d0), P(i, 1, d1), P(i, 0, d1); face(bm_, [(a.x, a.y, z), (b.x, b.y, z), (c.x, c.y, z1_), (e.x, e.y, z1_)], want, mat)


# the north's gap for the tower: the two pieces on the axis (a 10 m gap at the boxes, aerial)
def near_gap(i): return side(i) == 'N' and i in (NC // 2 - 1, NC // 2)


strip(bm, 0, 0, 2.2, 3, 'S'); strip(bm, 0, 0, 2.2, 2, 'N'); strip(bm, 0, 0, 1.3, 0, 'EW'); flat(bm, 0, 1.0, 2.2, 0, 'NS', UPV); flat(bm, 0, 1, 1.3, 0, 'EW', UPV)
strip(fe, .1, 2.2, 3.3, 0, 'S'); strip(fe, .1, 1.3, 2.4, 0, 'NEW')
flat(bm, 12.2, 13.4, 5.9, 0, 'EW', UPV); strip(bm, 13.3, 8.0, 9.6, 0, 'EW'); flat(bm, 13.3, 19, 8.0, 4, 'EW', -UPV); strip(bm, 17.0, 5.9, 8.0, 5, 'EW', ulen=8); flat(bm, 12.2, 17, 5.9, 0, 'EW', UPV)
for i in range(NP):
    a, b = P(i, 0, 13.45), P(i, 1, 13.45)
    if side(i) in 'EW': tube(bm, a + UPV * 10.3, b + UPV * 10.3, .04, 9, 5, step=9)
    c = P(i, 0, .1); tube(bm, c + UPV * 1.3, c + UPV * (3.4 if side(i) == 'S' else 2.5), .05, 7, 4, step=9)
# the red panels between piers behind the last row, the floor there; the four balconies of boxes
flat(bm, 32.6, 34.6, 16.5, 0, 'NSEW', UPV); strip(bm, 34.6, 16.4, 18.9, 6, 'NSEW', ulen=6.0)
LV = (18.9, 21.4, 23.5, 25.6); BD = 33.0
for k, z in enumerate(LV):
    zt = LV[k + 1] if k < 3 else 28.0
    strip(bm, BD, z - .35, z + .1, 0, 'NSEW', gap=True); flat(bm, BD, 37.2, z + .1, 0, 'NSEW', UPV, gap=True); flat(bm, BD, 37.2, z - .35, 1, 'NSEW', -UPV, gap=True)
    strip(bm, 37.2, z, zt, 5, 'NSEW', gap=True, ulen=8.0); strip(gl, BD + .05, z + .1, z + 1.15, 0, 'NSEW', gap=True)
    for i in range(NP):
        if near_gap(i): continue
        for u in (0, .5):
            c = P(i, u, 35.1); n_ = out_n(i); box(bm, (c.x, c.y), n_, 2.0, (-n_.y, n_.x), .1, z, zt, 0, top=False, bottom=False)
strip(bm, BD, 27.9, 28.6, 0, 'NSEW', gap=True); flat(bm, BD, 46, 28.0, 1, 'NSEW', -UPV, gap=True)
for j in (NC // 2 - 1, NC // 2 + 1):
    c, n_, _ = ND_[j]; a, b = c + n_ * BD, c + n_ * 46; face(bm, [(a.x, a.y, 16.4), (b.x, b.y, 16.4), (b.x, b.y, 28.6), (a.x, a.y, 28.6)], Vector((-n_.y, n_.x, 0)), 0)
# the slanting red walls where the one slope of the ends meets the two tiers of the sides (photos 1, 7)
for j in (0, NC, NC + NS, 2 * NC + NS):
    c, n_, _ = ND_[j]; t = Vector((-n_.y, n_.x, 0))
    for w in (-1, 1):
        o = t * w * .2; q = [c + n_ * 0 + o, c + n_ * 33 + o, c + n_ * 33 + o + UPV * 17.4, c + n_ * 13.4 + o + UPV * 10.3, c + n_ * 1 + o + UPV * 3.5, c + o + UPV * 2.4]; face(bm, q, t * w, 2)
    for a, b in (((0, 2.4), (1, 3.5)), ((1, 3.5), (13.4, 10.3)), ((13.4, 10.3), (33, 17.4))):
        p0, p1 = c + n_ * a[0] + UPV * a[1], c + n_ * b[0] + UPV * b[1]; face(bm, [p0 - t * .2, p1 - t * .2, p1 + t * .2, p0 + t * .2], UPV, 2)
# the north's red gate on the axis (photo 10), the west's tunnel with its red recess
abox(bm, 87.5, 94, -2.6, -2.2, 0, 5.2, 2); abox(bm, 87.5, 94, 2.2, 2.6, 0, 5.2, 2); face(bm, [(93.8, -2.2, 0), (93.8, 2.2, 0), (93.8, 2.2, 4), (93.8, -2.2, 4)], Vector((-1, 0, 0)), 4); abox(bm, 93, 94.2, -2.6, 2.6, 4, 6.4, 2, bottom=True)
for w in (-1, 1): abox(bm, w * 6.6, w * 7.0, 43.5, 47.6, 0, 3.0, 2)
face(bm, [(-7, 47.5, 0), (7, 47.5, 0), (7, 47.5, 3.0), (-7, 47.5, 3.0)], Vector((0, -1, 0)), 2); face(bm, [(-1.8, 47.45, 0), (1.8, 47.45, 0), (1.8, 47.45, 2.4), (-1.8, 47.45, 2.4)], Vector((0, -1, 0)), 4)
# outside: the base on piers, the bulging facade, the open storey over it
strip(bm, 43.5, 0, 5.5, 4, 'NSEW', inward=False); strip(bm, 35.0, 0, 18.9, 0, 'N', inward=False); flat(bm, 34.6, 35.0, 18.9, 0, 'N', UPV); flat(bm, 43.5, 47.0, 5.3, 1, 'NSEW', -UPV)
prof = [(45.6, 5.0), (47.6, 8.5), (48.8, 12.5), (49.1, 16.0), (48.6, 19.5), (47.4, 22.5), (45.8, 25.0)]
s0 = 0.0
for i in range(NP):
    L = (P(i, 1, 47) - P(i, 0, 47)).length
    if not near_gap(i):
        for (da, za), (db, zb) in zip(prof, prof[1:]):
            for s in range(3):
                ua, ub = s / 3, (s + 1) / 3; q = [P(i, ua, da) + UPV * za, P(i, ub, da) + UPV * za, P(i, ub, db) + UPV * zb, P(i, ua, db) + UPV * zb]
                face(bm, q, out_n(i), 8, [((s0 + L * t) / 29.0, (z - 5) / 20) for t, z in ((ua, za), (ub, za), (ub, zb), (ua, zb))])
        for u in (0, .5):
            c = P(i, u, 45.4); n_ = out_n(i); box(bm, (c.x, c.y), n_, .6, (-n_.y, n_.x), .45, 0, 5.2, 3)
            c = P(i, u, 45.2); box(bm, (c.x, c.y), n_, .3, (-n_.y, n_.x), .3, 25, 31.5, 0, top=False)
    s0 += L
strip(bm, 42.5, 25, 31.5, 4, 'NSEW', inward=False, gap=True); flat(bm, 42.5, 45.8, 25.0, 1, 'NSEW', UPV, gap=True); strip(bm, 45.4, 25.0, 26.6, 5, 'NSEW', inward=False, gap=True, ulen=9.0); strip(bm, 45.4, 28.0, 28.7, 3, 'NSEW', inward=False, gap=True)
for j in (NC // 2 - 1, NC // 2 + 1):                                             # the facade's ends at the gap
    c, n_, _ = ND_[j]; face(bm, [c + n_ * 36 + UPV * 5] + [c + n_ * d + UPV * z for d, z in prof] + [c + n_ * 36 + UPV * 25], Vector((-n_.y, n_.x, 0)), 1)
new_obj('Walls', bm, '02_Bowl', WM); new_obj('Balustrades', gl, '02_Bowl', [balu]); new_obj('Track_Fence', fe, '02_Bowl', [fence])

# ================================================================ the roof: white membrane on 60-odd trusses, 36 m deep, masts and stays on it (the 2009 section, photos 9, 12)
DI, DO, ZI, ZO = 10.5, 47.5, 33.0, 34.0
RT, RU, bm = bmesh.new(), bmesh.new(), bmesh.new()
for i in range(NP):
    if near_gap(i): continue
    for h in range(2):                                                           # two sags of membrane a piece
        for s in range(6):
            for t in range(4):
                ua, ub = h / 2 + t / 8, h / 2 + (t + 1) / 8; da, db = DI + (DO - DI) * s / 6, DI + (DO - DI) * (s + 1) / 6
                Z = lambda u, d: ZI + (ZO - ZI) * (d - DI) / (DO - DI) + .55 * math.sin(math.pi * ((u * 2) % 1.0 if u < 1 else 0)) * min(1, (d - DI) / 14)
                f = lambda u, d: P(i, u, d) + UPV * Z(min(u, .99999), d)
                face(RT, [f(ua, da), f(ub, da), f(ub, db), f(ua, db)], UPV, 0, [(ua * 2, da / 8), (ub * 2, da / 8), (ub * 2, db / 8), (ua * 2, db / 8)])
                zu = lambda d: ZI - .5 - 2.6 * max(0, (d - DI) / (DO - DI))
                g = lambda u, d: P(i, u, d) + UPV * (ZI - .35 + (ZO - ZI) * (d - DI) / (DO - DI) - .25)
                face(RU, [g(ua, da), g(ub, da), g(ub, db), g(ua, db)], -UPV, 0, [(ua * 2, da / 8), (ub * 2, da / 8), (ub * 2, db / 8), (ua * 2, db / 8)])
    for d, w in ((DI, -1), (DO, 1)):
        z = ZI if w < 0 else ZO; a, b = P(i, 0, d), P(i, 1, d); face(RT, [a + UPV * (z - .9), b + UPV * (z - .9), b + UPV * (z + .12), a + UPV * (z + .12)], out_n(i) * w, 1)
    a, b = P(i, 0, DO), P(i, 1, DO); c, e = P(i, 0, 43), P(i, 1, 43); face(RU, [a + UPV * (ZO - .9), b + UPV * (ZO - .9), e + UPV * 31.2, c + UPV * 31.2], -UPV, 0, [(0, 0), (2, 0), (2, 1), (0, 1)])
    for h in (0, .5):
        c = P(i, h, 0); n_ = ND_[i][1].lerp(ND_[(i + 1) % NP][1], h).normalized(); t = Vector((-n_.y, n_.x, 0)); q = lambda d, z: c + n_ * d + UPV * z
        hi = [q(d, ZI - .7 + (d - DI) / 37) for d in (DI + .5, 17, 23, 29, 35, 41)]; lo = [q(d, ZI - 1.2 - 2.5 * ((d - DI) / 30.5)) for d in (DI + .5, 17, 23, 29, 35, 41)]
        for k in range(5):
            tube(bm, lo[k], lo[k + 1], .14, 0, 4, step=9); tube(bm, hi[k], hi[k + 1], .1, 0, 4, step=9); tube(bm, lo[k + (k % 2)], hi[k + 1 - (k % 2)], .07, 0, 4, step=9)
        tube(bm, lo[5], q(43, 28), .2, 0, 5, step=9)
        tube(bm, q(38, ZO - .4), q(38.6, ZO + 5.0), .13, 1, 5, step=9); tube(bm, q(38.6, ZO + 4.9), q(22, ZI + .8), .035, 1, 3, step=99); tube(bm, q(38.6, ZO + 4.9), q(46.5, ZO + .3), .035, 1, 3, step=99)
    for d, z, r in ((17, ZI - 1.75, .1), (23, ZI - 2.3, .22), (29, ZI - 2.8, .1), (35, ZI - 3.2, .1)):
        tube(bm, P(i, 0, d) + UPV * z, P(i, 1, d) + UPV * z, r, 0, 4, step=12)
    for h in range(4):                                                           # the floodlights along the walkway
        c = P(i, (h + .5) / 4, 22.4) + UPV * (ZI - 2.5); n_ = out_n(i); fw = (-n_ - UPV * 1.1).normalized(); sd = Vector((-n_.y, n_.x, 0)); u_ = sd.cross(fw)
        face(bm, [c - sd * .3 - u_ * .3, c + sd * .3 - u_ * .3, c + sd * .3 + u_ * .3, c - sd * .3 + u_ * .3], fw, 2)
for j in (NC // 2 - 1, NC // 2 + 1):
    c, n_, _ = ND_[j]; a, b = c + n_ * DI, c + n_ * DO; face(RT, [a + UPV * (ZI - .9), b + UPV * (ZO - .9), b + UPV * (ZO + .1), a + UPV * (ZI + .1)], Vector((-n_.y, n_.x, 0)), 1)
new_obj('Roof_Top', RT, '04_Roof', [roofw, white_p]); new_obj('Roof_Under', RU, '04_Roof', [membrane]); new_obj('Trusses', bm, '04_Roof', [steel, steel_lt, lamp])

# ================================================================ the north's tower (photos 9, 10): the red slab stepping up to 56 m, the glass stair before it, the round balcony and the clock, the flag
bm = bmesh.new(); TX = 124.0
abox(bm, TX - 1.6, TX + 2.2, -3.0, 3.0, 0, 37.5, 0); abox(bm, TX - 1.3, TX + 1.9, -2.2, 2.2, 37.5, 44, 0); abox(bm, TX - 1.0, TX + 1.5, -1.5, 1.5, 44, 56, 0)
for w in (-1, 1): abox(bm, TX - 1.2, TX + 3.0, w * 3.0, w * 3.8, 0, 30, 0)


def cyl(x, r, z0, z1, mat, n=20):
    pts = [(x + r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    for k in range(n):
        (ax, ay), (bx, by) = pts[k], pts[(k + 1) % n]; face(bm, [(ax, ay, z0), (bx, by, z0), (bx, by, z1), (ax, ay, z1)], Vector((ax + bx - 2 * x, ay + by, 0)), mat)
    for z, w in ((z0, -1), (z1, 1)): face(bm, [(x_, y_, z) for x_, y_ in pts], UPV * w, mat)


cyl(TX - 3.2, 2.2, 22, 43, 1)
for z in (24.5, 28, 31.5, 35, 38.5, 42): cyl(TX - 3.2, 2.4, z, z + .7, 0 if z < 36 else 3)
cyl(TX - 3.2, 2.7, 43, 43.5, 2)
cyl(TX - 5.0, 4.4, 17.6, 18.5, 0); cyl(TX - 5.0, 4.2, 18.5, 20.6, 1); cyl(TX - 5.0, 4.5, 20.6, 21.4, 0); cyl(TX - 4.6, 2.6, 13.8, 17.6, 0)
abox(bm, TX - 5, TX - 1.5, -2.6, 2.6, 0, 17.6, 0)
fx = TX - 7.35; face(bm, [(fx, 1.1, 14.9), (fx, -1.1, 14.9), (fx, -1.1, 17.1), (fx, 1.1, 17.1)], Vector((-1, 0, 0)), 4, [(0, 0), (1, 0), (1, 1), (0, 1)])
tube(bm, Vector((TX, 0, 56)), Vector((TX, 0, 64.2)), .09, 2, 6, step=9)
# the flag with the arms, waving (photo 9): 6.3 x 4.2 m, the folds growing towards its fly
fl = bmesh.new(); FW, FH, FN, FM = 6.3, 4.2, 28, 10


def fp(u, v):
    a = u * 6.3 - v * .9; return Vector((TX + 1.0 * u ** .8 * math.sin(a) + .12 * u * math.sin(2.3 * a + 1), -.1 - FW * u * (.97 - .04 * u), 59.7 + FH * v - .55 * u * u + .16 * u * math.sin(a + 1.2)))


for a in range(FN):
    for b in range(FM):
        c = [(a / FN, b / FM), ((a + 1) / FN, b / FM), ((a + 1) / FN, (b + 1) / FM), (a / FN, (b + 1) / FM)]
        for w in (-1, 1): face(fl, [fp(*q) for q in c], Vector((w, 0, 0)), 0, [(u if w < 0 else 1 - u, v) for u, v in c])
flag_m = image_material('M_Flag', load_asset('flag_fold.png'), 0.8); flag_m.use_backface_culling = True
new_obj('Flag', fl, '05_Outside', [flag_m])
# the south-west's cup with its crown of petals (Commons; OSM's notch)
cx, cy = -112.0, 47.0
for k in range(16):
    t0, t1 = 2 * math.pi * k / 16, 2 * math.pi * (k + 1) / 16
    for (r0, z0), (r1, z1) in (((4.0, 0), (3.6, 20)), ((3.6, 20), (4.4, 27)), ((4.4, 27), (7.4, 33)), ((7.4, 33), (7.6, 34.2)), ((4.6, 33.5), (5.6, 37))):
        q = [(cx + r * math.cos(t), cy + r * math.sin(t), z) for r, t, z in ((r0, t0, z0), (r0, t1, z0), (r1, t1, z1), (r1, t0, z1))]; face(bm, q, Vector((math.cos(t0), math.sin(t0), -.1)), 5)
    if k % 2 == 0:
        m_ = (t0 + t1) / 2; pt = lambda r, t, z: (cx + r * math.cos(t), cy + r * math.sin(t), z)
        for w in (-1, 1): face(bm, [pt(5.0, m_ - .28, 36), pt(5.0, m_ + .28, 36), pt(6.4, m_ + .22, 39.5), pt(5.6, m_, 43.5), pt(6.4, m_ - .22, 39.5)], Vector((math.cos(m_) * w, math.sin(m_) * w, 0)), 5)
face(bm, [(cx + 7.6 * math.cos(2 * math.pi * k / 16), cy + 7.6 * math.sin(2 * math.pi * k / 16), 34.2) for k in range(16)], UPV, 5)
new_obj('Tower', bm, '05_Outside', [red, glass_b, white_p, steel_lt, IM['clock'], white_p])

# ================================================================ the two screens under the roof, north-west and south-east (photos 10, 12)
live = principled('M_LiveScreen', (1, 1, 1), 0.4, (0.1, 0.1, 0.1), 1.0); bm, sf = bmesh.new(), bmesh.new(); SW_, SH_ = 10.0, 5.625
for sgn in (1, -1):
    n_ = Vector((sgn * .72, sgn * .69, 0)).normalized(); c = Vector((sgn * HS, 0, 24.6)) + n_ * 63.5; fn = (-n_ - UPV * .22).normalized(); t = (-n_).cross(UPV) * -1
    t = fn.cross(UPV).normalized() * -1; r_ = (-n_).cross(UPV)
    if t.dot(r_) < 0: t = -t
    up_ = t.cross(fn); up_ = up_ if up_.z > 0 else -up_
    g = lambda x, y, d=0: c + t * x + up_ * y + fn * d
    # left to right for a reader on the pitch looking along n_
    R_ = n_.cross(UPV)
    if t.dot(R_) < 0: t = -t
    face(sf, [g(-SW_ / 2, 0), g(SW_ / 2, 0), g(SW_ / 2, SH_), g(-SW_ / 2, SH_)], fn, 0, [(0, 1 - 576 / 1024), (1, 1 - 576 / 1024), (1, 1), (0, 1)])
    obox(bm, g(0, SH_ / 2, -.3), fn, t, up_, .25, SW_ / 2 + .2, SH_ / 2 + .2, 0)
    for x in (-4, 0, 4): tube(bm, g(x, SH_, -.3), g(x, SH_ + 1.6, -.3), .09, 1, 4, step=9)
new_obj('ScreenFrame', bm, '04_Roof', [dark, steel]); SCREEN_FACES = [new_obj('ScreenFace_0', sf, '04_Roof', [live])]

# ================================================================ boards, benches, the shelters in the south's D (photo 7)
bm = bmesh.new(); V = lambda x, y, z=0: Vector((x, y, z))


def board(a, b, nm):
    if (b - a).dot((-nm).cross(UPV)) < 0: a, b = b, a
    L = (b - a).length; n = max(1, math.ceil(L / 4)); o = -nm * .3; h = UPV * .95
    for k in range(n):
        p, q = a.lerp(b, k / n), a.lerp(b, (k + 1) / n); face(bm, [p, q, q + h, p + h], nm, 0, [(L * k / n / 48, 0), (L * (k + 1) / n / 48, 0), (L * (k + 1) / n / 48, 1), (L * k / n / 48, 1)]); face(bm, [p + o, q + o, q + o + h, p + o + h], -nm, 1); face(bm, [p + h, q + h, q + o + h, p + o + h], UPV, 1)


board(V(-50, -39.2), V(50, -39.2), V(0, 1)); board(V(-57.5, -33), V(-57.5, 33), V(1, 0)); board(V(57.5, -33), V(57.5, 33), V(-1, 0))
for sx in (-1, 1):
    x0, x1 = sorted((sx * 8, sx * 19)); abox(bm, x0, x1, 40.6, 42.8, 0, .12, 2); abox(bm, x0, x1, 42.6, 42.8, 0, 1.9, 2)
    for w in (1, -1): face(bm, [(x0, 40.8, 2.3), (x1, 40.8, 2.3), (x1, 42.8, 1.9), (x0, 42.8, 1.9)], UPV * w, 3)
    for k in range(int((x1 - x0 - .6) / .62)):
        c = V(x0 + .6 + k * .62, 42.0); obox(bm, c + UPV * .45, V(1, 0), V(0, 1), UPV, .26, .24, .06, 4); obox(bm, c + V(0, .25, .85), V(1, 0), V(0, 1), UPV, .26, .05, .4, 4)
    for x in (x0, x1): tube(bm, V(x, 40.9), V(x, 40.9, 2.3), .05, 5, 5, step=9)
    y = sx * 12.0
    for w in (1, -1): face(bm, [(-74.5, y - 1.8, 2.6), (-74.5, y + 1.8, 2.6), (-76.5, y + 1.8, 2.7), (-76.5, y - 1.8, 2.7)], UPV * w, 3); face(bm, [(-76.5, y - 1.8, 2.7), (-76.5, y + 1.8, 2.7), (-79, y + 1.8, .5), (-79, y - 1.8, .5)], Vector((-.6 * w, 0, w)), 3)
    for yy in (y - 1.8, y + 1.8): tube(bm, V(-74.5, yy), V(-74.5, yy, 2.6), .06, 5, 5, step=9); tube(bm, V(-79, yy), V(-79, yy, .5), .06, 5, 5, step=9)
for k in range(6): tube(bm, V(-66, -8.8 + 3.5 * k), V(-66, -8.8 + 3.5 * k, 8 if k % 2 else 9.5), .06, 3, 5, step=9)
new_obj('Boards', bm, '02_Bowl', [IM['boards'], dark, conc_dk, white_p, seat_cols[MAR], steel])

# ================================================================ outside: ramps, the ground, the town
bm = bmesh.new()
for i in (3, 8, 15, 20, NC + NS + 4, NC + NS + 9, NC + NS + 15, NC + NS + 20):
    c = P(i, .5, 47.5); n_ = out_n(i); t = Vector((-n_.y, n_.x, 0))
    for k in range(12): p = c + n_ * (1 + .9 * k); box(bm, (p.x, p.y), n_, .45, t, 1.8, 0, 5 - 5 * k / 12, 0, bottom=False)
    for w in (-1, 1): p0, p1 = c + n_ * .5 + t * w * 1.8, c + n_ * 11.8 + t * w * 1.8; face(bm, [p0 + UPV * 5, p1, p1 + UPV * 1, p0 + UPV * 6], t * w, 1); face(bm, [p0 + UPV * 5, p1, p1 + UPV * 1, p0 + UPV * 6], -t * w, 1)
new_obj('Ramps', bm, '05_Outside', [conc, yellow])
G_HALF = 320.0; AP = 190.0; G_Z = 0.0


def ground_cells(bm, x0, x1, y0, y1, step, skip):
    for ix in range(round((x1 - x0) / step)):
        for iy in range(round((y1 - y0) / step)):
            xa, xb, ya, yb = x0 + ix * step, x0 + (ix + 1) * step, y0 + iy * step, y0 + (iy + 1) * step
            if skip(xa, xb, ya, yb): continue
            q = [(xa, ya), (xb, ya), (xb, yb), (xa, yb)]; face(bm, [(x, y, G_Z) for x, y in q], UPV, 0, [((x + G_HALF) / (2 * G_HALF), (y + G_HALF) / (2 * G_HALF)) for x, y in q])


def rad(x, y): return math.hypot(max(0, abs(x) - HS), y)
bm = bmesh.new(); ground_cells(bm, -AP, AP, -AP, AP, 5.0, lambda xa, xb, ya, yb: all(rad(x, y) < 85 for x in (xa, xb) for y in (ya, yb))); new_obj('Ground', bm, '05_Outside', [IM['ground']])
trng = random.Random(1952)


def tree(bm, x, y, h, r):
    tube(bm, V(x, y), V(x, y, h * .6), .22, 0, 5, step=9); res = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0); bmesh.ops.scale(bm, vec=Vector((r, r, h * .32)), verts=res['verts']); bmesh.ops.translate(bm, vec=V(x, y, h * .72), verts=res['verts']); uvl = bm.loops.layers.uv.verify()
    for f_ in {f_ for v_ in res['verts'] for f_ in v_.link_faces}:
        f_.material_index = 1
        for l in f_.loops: l[uvl].uv = (l.vert.co.x / 6, (l.vert.co.y + l.vert.co.z) / 6)


near_t, far_t = bmesh.new(), bmesh.new()
for x, y in OSM['trees']:
    if rad(x, y) > 100 and max(abs(x), abs(y)) < 314: tree(near_t if max(abs(x), abs(y)) < AP else far_t, x, y, trng.uniform(6, 11), trng.uniform(2, 3.4))
for ix in range(60):
    for iy in range(60):
        x, y = -314 + (ix + trng.random()) * 10.4, -314 + (iy + trng.random()) * 10.4
        if rad(x, y) < 104 or trng.random() > .7 or not any(inside_poly(x, y, g) for g in OSM['park'] + OSM['grass']) or any(inside_poly(x, y, b['pts']) for b in OSM['buildings']): continue
        tree(near_t if max(abs(x), abs(y)) < AP else far_t, x, y, trng.uniform(7, 13), trng.uniform(2.4, 4.2))
new_obj('Trees', near_t, '05_Outside', [trunk, foliage]); far_trees = new_obj('Trees_Far', far_t, '06_Backdrop', [trunk, foliage])
bm = bmesh.new(); ground_cells(bm, -G_HALF, G_HALF, -G_HALF, G_HALF, 10.0, lambda xa, xb, ya, yb: -AP <= xa and xb <= AP and -AP <= ya and yb <= AP); far_ground = new_obj('Ground_Far', bm, '06_Backdrop', [IM['ground']])
bm = bmesh.new()
for b in OSM['buildings']:
    pts = b['pts'][:-1] if b['pts'][0] == b['pts'][-1] else b['pts']
    if len(pts) < 3: continue
    bx, by = sum(x for x, _ in pts) / len(pts), sum(y for _, y in pts) / len(pts)
    if max(max(abs(x), abs(y)) for x, y in pts) > G_HALF - 2 or min(rad(x, y) for x, y in pts) < 98: continue
    try: h = float(b.get('height') or 0) or float(b.get('levels') or 0) * 3.0 or trng.choice((6, 7, 9, 10, 12))
    except ValueError: h = 8
    sa = sum(pts[k][0] * pts[(k + 1) % len(pts)][1] - pts[(k + 1) % len(pts)][0] * pts[k][1] for k in range(len(pts))); m = trng.randrange(3)
    for k in range(len(pts)):
        a_, c_ = pts[k], pts[(k + 1) % len(pts)]; Lw = math.hypot(c_[0] - a_[0], c_[1] - a_[1]); face(bm, [(*a_, 0), (*c_, 0), (*c_, h), (*a_, h)], Vector((c_[1] - a_[1], a_[0] - c_[0], 0)) * (1 if sa > 0 else -1), m, [(0, 0), (Lw / 12, 0), (Lw / 12, h / 12), (0, h / 12)])
    try: f = face(bm, [(x, y, h) for x, y in pts], UPV, 3)
    except ValueError: continue
    bmesh.ops.triangulate(bm, faces=[f], quad_method='BEAUTY', ngon_method='EAR_CLIP')
buildings = new_obj('Buildings', bm, '06_Backdrop', city + [conc]); far_rail = None
FLOOR_Z = -0.05; FX0, FX1, FY0, FY1 = -94.0, 96.0, -48.0, 50.0
bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); f = bm.faces.new([bm.verts.new((x, y, FLOOR_Z)) for x, y in ((FX0, FY0), (FX1, FY0), (FX1, FY1), (FX0, FY1))])
for l, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv].uv = c
floor = new_obj('Floor', bm, '01_Pitch', [principled('M_FloorBase', (0.05, 0.12, 0.28), 0.9)])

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
        'p7': ((-120.5, 4.05, 21.6), (60.0, 0.0, 10.0), 38.7), 'p10': ((-10.0, 14.0, 10.0), (120.0, 0.0, 34.0), 50), 'p13': ((0.0, -420.0, 190.0), (0.0, 0.0, 8.0), 30), 'p5': ((330.0, 20.0, 190.0), (0.0, 0.0, 10.0), 42), 'p9': ((200.0, 0.0, 74.0), (0.0, 0.0, 16.0), 50), 'p1': ((-96.0, -26.0, 16.0), (30.0, 60.0, 14.0), 66), 'p12': ((10.0, 10.0, 4.0), (90.0, 50.0, 28.0), 56), 'p8': ((-105.0, 10.0, 30.0), (20.0, 0.0, 6.0), 84),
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
pitch_img = finish('ar_pitch', alb, grass_light, H, W)
del alb, cov, X, Y
grass.data.materials.clear(); grass.data.materials.append(image_material('M_Pitch', pitch_img, 0.9))

# the floor picture: the blue track of six lanes, the north's D blue, the south's green (photos 7, 11)
H, W = 1568, 3040
X = (FX0 + (np.arange(W, dtype='f') + 0.5) / W * (FX1 - FX0))[None, :]
Y = (FY0 + (np.arange(H, dtype='f') + 0.5) / H * (FY1 - FY0))[:, None]
X, Y = np.broadcast_to(X, (H, W)), np.broadcast_to(Y, (H, W))
RR = np.hypot(np.maximum(np.abs(X) - HS, 0), Y)
alb = np.empty((H, W, 3), 'f'); alb[:] = (0.055, 0.125, 0.30)
alb *= (1 + .04 * vnoise(H, W, 60, 60) + .03 * rng.normal(0, 1, (H, W)).astype('f'))[..., None]
alb[(RR < 36.0)] = np.array((0.075, 0.15, 0.05), 'f'); alb[(RR < 36.0) & (X > 56)] = np.array((0.07, 0.22, 0.36), 'f')
alb[(RR < 36.0) & (np.abs(X) < 56.5)] = grass_albedo(X, Y, H, W)[(RR < 36.0) & (np.abs(X) < 56.5)]
for k in range(7): alb[np.abs(RR - (36.0 + 1.22 * k)) < .05] = .62
alb[(np.abs(X + 40) < .06) & (RR > 36) & (RR < 43.3) & (Y > 0)] = .7
floor_img = finish('ar_floor', alb, floor_light, H, W)
floor.data.materials.clear(); floor.data.materials.append(image_material('M_Floor', floor_img, 0.9))

skip = ('Pitch_Lines', 'StadiumGoals', 'Ground_Far', 'Buildings', 'Trees_', 'ScreenFace_', 'Scoreboard_', 'Banners', 'Railway_Far', 'RoofLid')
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
target.name = 'NacionalLima'
select_only([far_ground, buildings, far_trees], far_ground)
bpy.ops.object.join()
backdrop = far_ground
backdrop.name = 'StadiumBackdrop'
bpy.context.view_layer.update()

SELF_LIT = {'M_Pitch', 'M_Floor', 'M_Lamp'}
FIXED_LIGHT = {'M_Flag': 0.95}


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


