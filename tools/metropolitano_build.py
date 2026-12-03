# Builds the Estadio Metropolitano Roberto Meléndez (Barranquilla, 1986; rebuilt in
# 2026 for the final of the Copa Sudamericana, Boca Juniors - Atlético Mineiro on
# 21 November) from nothing and exports it for the game.
#   blender -b --factory-startup --python tools/metropolitano_build.py -- <out.blend> <out.glb> <texture dir> [quick [shot ...]]
# The facts (photos img/1-12.png of Dec 2026, OSM, El Heraldo, Infobae, EFE):
#   - the pitch lowered 4 m and the track gone: a new lower tier all round, 7.6 m from the
#     touchlines (El Heraldo: about 7 m), OSM's inner line; the north and south without
#     seats at the front for the barras (Infobae)
#   - measured from photos 1 and 9 (cameras solved from the pitch's lines, most errors under 3 px):
#     the side's gangway 48.5 m from the axis at 3.4 m, the lower tier's top 62.4 m at
#     7.8 m, the old bowl's cross-aisle at 12.6 m, its last row about 22.5 m at the
#     sides, the roof's edge 65 m from the axis with the ribbon from 24.8 m; the north
#     screen's foot 24.3 m about 92 m out (photo 1); the south's front 61.2 m
#   - screens: 18 x 6.5 m in the north and south, 36 x 13 m on the east's facade over the
#     avenue; a 2 m LED ribbon all round (El Heraldo); 74,000 LEDs between the facade's lamellae
#   - JUNIOR F.C. and the crest in the south's seats, 1924 in the north's (photos 1, 3, 4, 9)
# Estimated: the rows between those heights, the deep ends' last rows, the roof's
# height over the facade (36.5 m) and its trusses' peaks, the north-east's block.
# The frame: x towards the north, y towards the west (the match camera's side).
import bpy, bmesh, math, os, random, sys, time, json, bisect
import numpy as np
from mathutils import Vector, Matrix

ARGS = sys.argv[sys.argv.index('--') + 1:]
OUT_BLEND, OUT_GLB, TEX_DIR = ARGS[:3]
QUICK = 'quick' in ARGS[3:]
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, 'metropolitano')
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
SUN_AZ, SUN_EL = math.radians(125.0), math.radians(50.0)        # a November afternoon: from the south-west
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
rng = np.random.default_rng(1924)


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
net_img = D.images.new('mt_net', 32 * NET_N, 32 * NET_N, alpha=True)
net_img.pixels.foreach_set(net_tile.ravel())
net_img.filepath_raw = TEX_DIR + '/mt_net.png'; net_img.file_format = 'PNG'; net_img.save(); net_img.pack()
net_mat = alpha_material('M_Net', net_img, 0.8)
post_mat = principled('M_GoalPost', (0.92, 0.92, 0.92), 0.4)
GOAL_HW, GOAL_H, POST_R, MESH = 7.32 / 2, 2.44, 0.06, 0.12
# a box net, its roof flat 2 m back from the bar and its back upright, fine
# white mesh (photos 1, 4, 9); at the back corners a black pole, a white tube along the foot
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
def seat_mat(n, c): return image_material('M_Seat' + n, painted('mt_seat' + n, seat_tile(c)), 0.6)


def tex(h, w, base, fn):
    t = np.ones((h, w, 3), 'f') * np.array(base, 'f'); yy, xx = np.mgrid[0:h, 0:w]; fn(t, yy, xx); return t


def foliage_tex():
    t = np.ones((128, 128, 3), 'f') * np.array((0.05, 0.10, 0.03), 'f'); return np.clip(t * (1 + 0.35 * vnoise(128, 128, 6, 6) + 0.2 * rng.normal(0, 1, (128, 128)).astype('f'))[..., None], 0, 1)


def city_f(t, y, x): t[((x % 24) > 6) & ((x % 24) < 17) & ((y % 24) > 7) & ((y % 24) < 18)] = (0.10, 0.11, 0.13)
def seam_f(t, y, x): t[(x % 32) < 2] *= .80; t[:] *= (1 - .03 * np.sin(x / 32 * np.pi * 2))[..., None]
def purlin_f(t, y, x): t[(y % 64) < 5] = (.16, .13, .11); t[(x % 32) < 1] *= .85
def lattice_f(t, y, x): m = (np.abs(((x + y) % 64) - 32) < 3) | (np.abs(((x - y) % 64) - 32) < 3) | (y < 5) | (y > 58); t[~m] *= .25
def glass_f(t, y, x): t[(x % 32) < 2] = (.20, .20, .19); t[y < 3] = (.2, .2, .19); t[(y > 40) & ((x % 32) > 2)] *= 1.5


RED, RED2, WHT, WHT2, BLU = range(5)
seat_cols = [seat_mat('R', (0.56, 0.022, 0.03)), seat_mat('R2', (0.48, 0.018, 0.026)), seat_mat('W', (0.70, 0.70, 0.68)), seat_mat('W2', (0.62, 0.62, 0.60)), seat_mat('B', (0.025, 0.06, 0.36))]
conc = principled('M_Concrete', (0.52, 0.51, 0.49), 0.9); conc_dk = principled('M_ConcreteDark', (0.30, 0.295, 0.285), 0.9)
red = principled('M_Red', (0.52, 0.025, 0.03), 0.8); white_p = principled('M_White', (0.78, 0.78, 0.76), 0.6)
dark = principled('M_Dark', (0.025, 0.025, 0.028), 0.9); steel = principled('M_Steel', (0.06, 0.06, 0.065), 0.5); steel_w = principled('M_SteelWhite', (0.80, 0.80, 0.78), 0.45)
lamp = principled('M_Lamp', (0.95, 0.95, 0.90), 0.3); rail = principled('M_Rail', (0.62, 0.63, 0.64), 0.4)
roof_top = image_material('M_RoofTop', painted('mt_rooftop', tex(64, 64, (.62, .62, .60), seam_f)), .6)
roof_under = image_material('M_RoofUnder', painted('mt_roofunder', tex(128, 64, (.60, .60, .58), purlin_f)), .8)
lattice = image_material('M_Lattice', painted('mt_lattice', tex(64, 64, (.10, .10, .11), lattice_f)), .6)
glass_b = image_material('M_Boxes', painted('mt_boxes', tex(64, 128, (.055, .07, .075), glass_f)), .3)
IM = {n: image_material('M_' + n, load_asset(n + '.png'), 0.8) for n in ('facade', 'boards', 'boards2', 'ribbon', 'fascia', 'ground', 'crest')}
city = [image_material('M_City%d' % k, painted('mt_city%d' % k, tex(96, 96, c, city_f)), .9) for k, c in enumerate(((.62, .60, .56), (.55, .44, .34), (.66, .62, .52)))]
foliage = image_material('M_Foliage', painted('mt_foliage', foliage_tex()), .95); trunk = principled('M_Trunk', (0.12, 0.09, 0.07), 0.9)
balu = alpha_material('M_Balustrade', mask_rgba('mt_balu', 4, 4, (0.62, 0.72, 0.75), lambda y, x: 0.0 * y + 0.40), 0.1)
fence = alpha_material('M_Fence', mask_rgba('mt_fence', 4, 4, (0.55, 0.60, 0.62), lambda y, x: 0.0 * y + 0.40), 0.2)

# ================================================================ the plan (metres, frame as above)
# the new bowl's front: OSM's inner line, a rounded rectangle (photo 9 gives the same:
# 41.3 m from the axis at the sides, 61.2 m at the ends); the old bowl's front, where
# the new lower tier meets the old one (photos 1, 9 with their cameras: 62.4 and
# 80.6 m); the roof's inner edge (65 m at the sides, 90 m at the ends: photo 1's
# ribbon and screen); the facade: OSM's outline as a superellipse
AX, AY, RC = 61.2, 41.3, 13.0
OX, OY, ORC = 80.6, 62.4, 33.0
RX, RY, RRC = 90.0, 65.0, 36.0
FA, FB, FN = 119.0, 86.0, 2.4
G_Z = 4.0                                   # the ground outside: the pitch was lowered 4 m


def rr_nodes(ax, ay, rc, nc=8, step=6.0):
    out = []
    def straight(p0, p1, n, tag):
        L = (p1 - p0).length; k = max(1, math.ceil(L / step))
        for j in range(k): out.append((p0.lerp(p1, j / k), n, tag))
    def corner(c, a0, tag):
        for j in range(nc):
            a = a0 + math.pi / 2 * j / nc; n = Vector((math.cos(a), math.sin(a), 0)); out.append((c + n * rc, n, tag))
    ex, ey = ax - rc, ay - rc
    straight(Vector((ax, -ey, 0)), Vector((ax, ey, 0)), Vector((1, 0, 0)), 'N'); corner(Vector((ex, ey, 0)), 0, 'NW')
    straight(Vector((ex, ay, 0)), Vector((-ex, ay, 0)), Vector((0, 1, 0)), 'W'); corner(Vector((-ex, ey, 0)), math.pi / 2, 'SW')
    straight(Vector((-ax, ey, 0)), Vector((-ax, -ey, 0)), Vector((-1, 0, 0)), 'S'); corner(Vector((-ex, -ey, 0)), math.pi, 'SE')
    straight(Vector((-ex, -ay, 0)), Vector((ex, -ay, 0)), Vector((0, -1, 0)), 'E'); corner(Vector((ex, -ey, 0)), 1.5 * math.pi, 'NE')
    return out


class Ring:
    def __init__(s, nodes): s.n = nodes; s.N = len(nodes)
    def side(s, i): return s.n[i % s.N][2]
    def P(s, i, u, d):
        a, b = s.n[i % s.N], s.n[(i + 1) % s.N]; return (a[0] + a[1] * d).lerp(b[0] + b[1] * d, u)
    def nrm(s, i): return s.n[i % s.N][1].lerp(s.n[(i + 1) % s.N][1], .5).normalized()


NEW, OLD, RIM = Ring(rr_nodes(AX, AY, RC)), Ring(rr_nodes(OX, OY, ORC, 10, 6.0)), Ring(rr_nodes(RX, RY, RRC, 12, 6.0))


def se_pt(t, a=FA, b=FB):
    c, s_ = math.cos(t), math.sin(t)
    return Vector((a * math.copysign(abs(c) ** (2 / FN), c), b * math.copysign(abs(s_) ** (2 / FN), s_), 0))


def se_in(x, y, m=0.0): return (abs(x) / (FA - m)) ** FN + (abs(y) / (FB - m)) ** FN <= 1.0


def ray_rr(theta, ax, ay, rc):
    # where a ray from the middle at angle theta meets a rounded rectangle
    d = Vector((math.cos(theta), math.sin(theta), 0)); lo, hi = 0.0, 300.0
    def inside(p):
        qx, qy = abs(p.x) - (ax - rc), abs(p.y) - (ay - rc)
        if qx <= 0 or qy <= 0: return abs(p.x) <= ax and abs(p.y) <= ay
        return qx * qx + qy * qy <= rc * rc
    for _ in range(40):
        m = (lo + hi) / 2
        if inside(d * m): lo = m
        else: hi = m
    return d * lo


def ray_se(theta, m=0.0):
    d = Vector((math.cos(theta), math.sin(theta), 0)); lo, hi = 0.0, 300.0
    for _ in range(40):
        r = (lo + hi) / 2
        if se_in(d.x * r, d.y * r, m): lo = r
        else: hi = r
    return d * lo


def in_rr(p, ax, ay, rc, m=0.0):
    ax, ay, rc = ax - m, ay - m, rc - m
    qx, qy = abs(p.x) - (ax - rc), abs(p.y) - (ay - rc)
    if qx <= 0 or qy <= 0: return abs(p.x) <= ax and abs(p.y) <= ay
    return qx * qx + qy * qy <= rc * rc


# ================================================================ the seats' colours
MOS_N, MOS_S = asset_pixels('mosaic_n.png'), asset_pixels('mosaic_s.png')


def mos(arr, col, row):
    h, w = arr.shape[:2]
    if not (0 <= col < w and 0 <= row < h): return None
    r, g, b = arr[int(row), int(col), :3]
    return BLU if b > 0.4 and r < 0.3 else RED if r > 0.5 and g < 0.4 else WHT


def h01(*a):
    v = 0
    for x in a: v = (v * 1103515245 + int(x) * 2654435761 + 12345) & 0xffffffff
    v ^= v >> 13; v = (v * 1274126177) & 0xffffffff; v ^= v >> 16
    return (v & 0xffff) / 65536.0


def pick(white, k, q, s):
    # red and white in short streaks, as the seats are in the photos (1, 4, 9)
    run = int(s // 1.6)
    w = h01(k, run, 7) < white
    return (WHT if h01(k, q, 3) > .2 else WHT2) if w else (RED if h01(k, q, 5) > .25 else RED2)


def low_colour(p, k, q, s, part):
    if part == 'EW':
        return pick(.025 if k < 9 else .03 + .05 * (k - 9) / 14, k, q, s)
    if p.x < 0:                                                    # the south: JUNIOR F.C. and the crest (photos 4, 9)
        m = mos(MOS_S, (p.y + 38.0) / 0.5, 18 - k)
        if m is not None and 1 <= k <= 18 and abs(p.y) < 37.5: return m if m != WHT else (WHT if h01(k, q) > .15 else WHT2)
    else:                                                          # the north: 1924 (photos 1, 3)
        m = mos(MOS_N, (30.0 - p.y) / 0.5, 20 - k)
        if m is not None and 7 <= k <= 20 and abs(p.y) < 30: return m if m != WHT else (WHT if h01(k, q) > .15 else WHT2)
    return pick(.04, k, q, s)


def up_colour(p, k, q, s, block):
    if block == 3: return pick(.36, k, q, s)
    return pick(min(.90, .62 + .02 * k), k, q, s)               # whiter towards the top (photos 1, 3, 6)


# ================================================================ a tier: steps, seats (runs of one colour as one face), stairs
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
    new_obj('Bowl_' + name, st, '02_Bowl', [conc, conc_dk]); new_obj('Seats_' + name, se, '03_Seats', seat_cols); new_obj('Stairs_' + name, sr, '02_Bowl', [conc_dk]); new_obj('Mouths_' + name, mo, '02_Bowl', [conc, dark, red])
    SEATS[name] = cnt


def EWs(p): return abs(p.x) <= AX - RC + 0.01


# the new lower tier: at the sides nine shallow rows that slide away (the retractable
# seats), a gangway at 3.4 m and fifteen more rows to 8.1 m (photos 1, 9: the gangway
# 48.5 m from the axis at 3.4 m, the top 62.4 m at 7.8 m); at the ends and in the
# corners one slope of 23 rows to 8.2 m; the north's first six rows are terraces for
# the barras (photo 1), the west's middle the players' tunnel
LOW_EW = [(.4 + .8 * k, 1.2 + .8 * k, 1.45 + .25 * k) for k in range(9)] + [(8.8 + .82 * k, 9.62 + .82 * k, 3.45 + .31 * (k + 1)) for k in range(15)]
LOW_END = [(.6 + .82 * k, 1.42 + .82 * k, 1.3 + .30 * (k + 1)) for k in range(23)]
inside_old = lambda p, k: in_rr(p, OX, OY, ORC, 0.05)
tunnel = lambda p, k: p.y > 0 and abs(p.x) < 2.9 and k < 9
tier('LowEW', NEW, LOW_EW, ('E', 'W'), lambda p, k, q, s: low_colour(p, k, q, s, 'EW'), keep=inside_old, gone=tunnel)
tier('LowEnd', NEW, LOW_END, ('N', 'S', 'NW', 'SW', 'SE', 'NE'), lambda p, k, q, s: low_colour(p, k, q, s, 'END'), keep=inside_old, stand=lambda p, k: p.x > 0 and k < 6, z0=.4)

# the old bowl, re-seated: seven steep rows to 12.6 m (photo 1 with photo 9), a
# cross-aisle with the mouths, then the upper rows under the roof up to the back:
# 22 m at the sides (photo 1: the facade's lamellae show over the last row), higher
# at the deep ends; a row is left out where it would cross the facade
UP3 = [(.5 + .8 * k, 1.3 + .8 * k, 8.75 + .55 * (k + 1)) for k in range(7)]
UP4 = []
for k in range(40):
    zz = 12.6 + .56 * min(k + 1, 17) + .40 * max(0, k + 1 - 17)
    UP4.append((7.7 + .84 * k, 8.54 + .84 * k, zz))
inside_back = lambda p, k: se_in(p.x, p.y, 3.0)
tier('Up3', OLD, UP3, ('N', 'S', 'E', 'W', 'NW', 'SW', 'SE', 'NE'), lambda p, k, q, s: up_colour(p, k, q, s, 3), keep=inside_back)
tier('Up4', OLD, UP4, ('N', 'S', 'E', 'W', 'NW', 'SW', 'SE', 'NE'), lambda p, k, q, s: up_colour(p, k, q, s, 4), keep=inside_back, mouths=((6, 4, 3),), z0=.56)
print('SEATS', SEATS, sum(SEATS.values()))

# ================================================================ walls, walkways, railings
bm, gl = bmesh.new(), bmesh.new(); WM = [conc, conc_dk, red, white_p, dark, glass_b, rail, steel]
ALL = ('N', 'S', 'E', 'W', 'NW', 'SW', 'SE', 'NE')


def strip(bm_, ring, d, z0, z1, mat, sides=ALL, inward=True, keep=lambda p: True):
    for i in range(ring.N):
        if ring.side(i) not in sides: continue
        a, b = ring.P(i, 0, d), ring.P(i, 1, d)
        if not keep(a.lerp(b, .5)): continue
        nm = ring.nrm(i) * (-1 if inward else 1)
        face(bm_, [(a.x, a.y, z0), (b.x, b.y, z0), (b.x, b.y, z1), (a.x, a.y, z1)], nm, mat)


def flat(bm_, ring, d0, d1, z, mat, sides=ALL, want=UPV, keep=lambda p: True):
    for i in range(ring.N):
        if ring.side(i) not in sides: continue
        a, b, c, e = ring.P(i, 0, d0), ring.P(i, 1, d0), ring.P(i, 1, d1), ring.P(i, 0, d1)
        if not keep(a.lerp(c, .5)): continue
        face(bm_, [(a.x, a.y, z), (b.x, b.y, z), (c.x, c.y, z), (e.x, e.y, z)], want, mat)


# the new bowl's front: a white wall 1.2 m high, the glass rail on it (photo 1)
TUN = lambda p: not (p.y > 0 and abs(p.x) < 2.9)
strip(bm, NEW, 0, 0, 1.2, 3, keep=TUN); flat(bm, NEW, 0, .4, 1.2, 0, ('E', 'W'), keep=TUN); flat(bm, NEW, 0, .6, 1.2, 0, ('N', 'S', 'NW', 'SW', 'SE', 'NE'))
strip(gl, NEW, .05, 1.2, 2.2, 0, ('N', 'S', 'NW', 'SW', 'SE', 'NE')); strip(gl, NEW, .05, 1.2, 2.0, 0, ('E', 'W'), keep=TUN)
# the gangway at the sides and the walls where the side's two blocks meet the corners' one slope
flat(bm, NEW, 7.6, 8.8, 3.45, 0, ('E', 'W'))
for i in range(NEW.N):
    if (NEW.side(i) in 'EW') != (NEW.side(i - 1) in 'EW'):
        c, n_, _ = NEW.n[i]; t = Vector((-n_.y, n_.x, 0))
        for w in (-1, 1):
            o = t * w * .15; q = [c + o, c + n_ * 21.1 + o, c + n_ * 21.1 + o + UPV * 9.2, c + o + UPV * 2.2]; face(bm, q, t * w, 3)
# the top of the lower tier, out to the old bowl's front, and that front: a parapet with a glass rail
for i in range(NEW.N):
    sd = NEW.side(i); dl = 21.1 if sd in ('E', 'W') else 19.46; zt = 8.1 if sd in ('E', 'W') else 8.2
    a, b = NEW.P(i, 0, dl), NEW.P(i, 1, dl)
    th = [math.atan2(p.y, p.x) for p in (a, b)]
    c_, e_ = [ray_rr(t_, OX, OY, ORC) for t_ in th]
    face(bm, [(a.x, a.y, zt), (b.x, b.y, zt), (e_.x, e_.y, zt), (c_.x, c_.y, zt)], UPV, 0)
strip(bm, OLD, 0, 7.6, 9.1, 3); flat(bm, OLD, 0, .5, 9.1, 0)
strip(gl, OLD, .05, 9.1, 10.1, 0)
# the cross-aisle in the old bowl and its glass rail
flat(bm, OLD, 6.1, 7.7, 12.6, 0); strip(gl, OLD, 6.12, 12.6, 13.6, 0, keep=lambda p: se_in(p.x, p.y, 3.0))
new_obj('Walls', bm, '02_Bowl', WM); new_obj('Balustrades', gl, '02_Bowl', [balu])

# the back of the old bowl: where its rows stop, a wall down to the ground and a rail on top
bm = bmesh.new()
for i in range(OLD.N):
    nm = OLD.nrm(i)
    for j in range(4):
        u0, u1 = j / 4, (j + 1) / 4
        last = None
        for k, (d0, d1, z) in enumerate(UP4):
            pm = OLD.P(i, 0, d1).lerp(OLD.P(i, 1, d1), (u0 + u1) / 2)
            if se_in(pm.x, pm.y, 3.0): last = (d1, z)
        if last is None: continue
        d1, z = last; a, b = OLD.P(i, u0, d1), OLD.P(i, u1, d1)
        face(bm, [(a.x, a.y, G_Z), (b.x, b.y, G_Z), (b.x, b.y, z + 1.1), (a.x, a.y, z + 1.1)], -nm, 0)
        face(bm, [(a.x, a.y, z + 1.1), (b.x, b.y, z + 1.1), (b.x, b.y, z + 1.25), (a.x, a.y, z + 1.25)], -nm, 1)
new_obj('BackWall', bm, '02_Bowl', [conc, rail])

# ================================================================ the facade: white lamellae over a red foot, a column every bay (photos 2, 5, 8)
NB = 54                                       # bays round the facade: about 12 m each
TH = []                                       # the columns' angles, evenly along the outline
pts = [se_pt(2 * math.pi * k / 2000) for k in range(2000)]
cum = [0.0]
for k in range(2000): cum.append(cum[-1] + (pts[(k + 1) % 2000] - pts[k]).length)
for b_ in range(NB):
    s_ = cum[-1] * b_ / NB; k = bisect.bisect_left(cum, s_); TH.append(2 * math.pi * min(k, 1999) / 2000)
FT = 36.5                                     # the roof's outer edge
bm, cols = bmesh.new(), bmesh.new()
for b_ in range(NB):
    t0, t1 = TH[b_], TH[(b_ + 1) % NB] + (2 * math.pi if b_ == NB - 1 else 0)
    for j in range(4):
        ta, tb = t0 + (t1 - t0) * j / 4, t0 + (t1 - t0) * (j + 1) / 4
        pa, pb = se_pt(ta), se_pt(tb); n_ = Vector((pb.y - pa.y, pa.x - pb.x, 0)).normalized() * -1
        if n_.dot(pa) < 0: n_ = -n_
        face(bm, [(pa.x, pa.y, G_Z), (pb.x, pb.y, G_Z), (pb.x, pb.y, FT), (pa.x, pa.y, FT)], n_, 0, [(j / 4, 0), ((j + 1) / 4, 0), ((j + 1) / 4, 1), (j / 4, 1)])
    p = se_pt(t0); n_ = (se_pt(t0 + .001) - se_pt(t0 - .001)); n_ = Vector((n_.y, -n_.x, 0)).normalized()
    if n_.dot(p) < 0: n_ = -n_
    t_ = Vector((-n_.y, n_.x, 0))
    obox(cols, p + n_ * .55 + UPV * ((G_Z + FT) / 2), n_, t_, UPV, .45, .35, (FT - G_Z) / 2, 0)
new_obj('Facade', bm, '05_Outside', [IM['facade']]); new_obj('Columns', cols, '05_Outside', [steel_w])
# the east's big screen on the facade over the avenue (36 x 13 m: El Heraldo), dark on the photo (2)
bm = bmesh.new(); ex_ = se_pt(-math.pi / 2)
face(bm, [(18, -FB - 1.6, 14), (-18, -FB - 1.6, 14), (-18, -FB - 1.6, 27), (18, -FB - 1.6, 27)], Vector((0, -1, 0)), 0)
abox(bm, -18.6, 18.6, -FB - 1.5, -FB - .2, 13.4, 27.6, 1)
new_obj('OuterScreen', bm, '05_Outside', [principled('M_ScreenOff', (0.02, 0.022, 0.03), 0.25), steel])

# ================================================================ the roof: a ring truss round its inner edge with the LED ribbon and the
# banners on its face (photos 1, 11, 12), the floodlights on it, the white trusses
# rising over the cladding to the facade and down it as its columns (photos 2, 6, 8, 11)
ZR0, ZR1, ZR2, ZRT = 24.6, 27.0, 30.4, 33.0     # the ribbon, the banners, the truss's top
RD = 3.5                                       # the ring truss's depth
bm, rt, ru, lt = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
s_acc = 0.0
for i in range(RIM.N):
    a, b = RIM.P(i, 0, 0), RIM.P(i, 1, 0); L = (b - a).length; nm = RIM.nrm(i)
    ua, ub = -s_acc / 51.2, -(s_acc + L) / 51.2                    # the ring runs anticlockwise: leftwards for someone inside looking at it
    face(bm, [a + UPV * ZR0, b + UPV * ZR0, b + UPV * ZR1, a + UPV * ZR1], -nm, 0, [(ua, 0), (ub, 0), (ub, 1), (ua, 1)])
    fa, fb = -s_acc / 24.0, -(s_acc + L) / 24.0
    face(bm, [a + UPV * ZR1, b + UPV * ZR1, b + UPV * ZR2, a + UPV * ZR2], -nm, 1, [(fa, 0), (fb, 0), (fb, 1), (fa, 1)])
    la, lb = s_acc / 8.0, (s_acc + L) / 8.0
    face(bm, [a + UPV * ZR2, b + UPV * ZR2, b + UPV * ZRT, a + UPV * ZRT], -nm, 2, [(la, 0), (lb, 0), (lb, .33), (la, .33)])
    c, e = RIM.P(i, 0, RD), RIM.P(i, 1, RD)
    face(bm, [a + UPV * (ZR0 - .05), b + UPV * (ZR0 - .05), e + UPV * (ZR0 - .05), c + UPV * (ZR0 - .05)], -UPV, 3)
    face(bm, [c + UPV * ZR0, e + UPV * ZR0, e + UPV * ZRT, c + UPV * ZRT], nm, 2, [(la, 0), (lb, 0), (lb, 1), (la, 1)])
    face(bm, [a + UPV * ZRT, b + UPV * ZRT, e + UPV * ZRT, c + UPV * ZRT], UPV, 3)
    for h in range(max(1, round(L / 2.4))):                      # the floodlights along its top (photos 6, 11)
        cc = a.lerp(b, (h + .5) / max(1, round(L / 2.4))) + nm * .6 + UPV * (ZRT + .55); fw = (-nm - UPV * .9).normalized(); sd = (-nm).cross(UPV).normalized(); u_ = sd.cross(fw)
        obox(lt, cc, fw, sd, u_, .25, .45, .35, 0); face(lt, [cc + fw * .26 - sd * .4 - u_ * .3, cc + fw * .26 + sd * .4 - u_ * .3, cc + fw * .26 + sd * .4 + u_ * .3, cc + fw * .26 - sd * .4 + u_ * .3], fw, 1)
    s_acc += L
new_obj('RingTruss', bm, '04_Roof', [IM['ribbon'], IM['fascia'], lattice, steel]); new_obj('Floodlights', lt, '04_Roof', [steel, lamp])
# the cladding from the ring to the facade, in slices along rays from the middle
NR = 360
for k in range(NR):
    t0, t1 = 2 * math.pi * k / NR, 2 * math.pi * (k + 1) / NR
    pin = [ray_rr(t, RX, RY, RRC) for t in (t0, t1)]
    nin = [(p_ + Vector((math.cos(t), math.sin(t), 0)) * RD) for p_, t in zip(pin, (t0, t1))]
    pout = [ray_se(t) for t in (t0, t1)]
    zi, zo = ZRT, FT
    for (pa, pb), (za, zb), (wa, wb) in (((nin, pout), (zi, zo), (0, 1)),):
        for s in range(3):
            qa, qb = s / 3, (s + 1) / 3
            P_ = lambda j, q: pa[j].lerp(pb[j], q) + UPV * (za + (zb - za) * q)
            face(rt, [P_(0, qa), P_(1, qa), P_(1, qb), P_(0, qb)], UPV, 0, [(k / 4, qa * 6), ((k + 1) / 4, qa * 6), ((k + 1) / 4, qb * 6), (k / 4, qb * 6)])
            U_ = lambda j, q: pa[j].lerp(pb[j], q) + UPV * (ZR0 + 6.0 + (zb - 1.6 - ZR0 - 6.0) * q)
            face(ru, [U_(0, qa), U_(1, qa), U_(1, qb), U_(0, qb)], -UPV, 0, [(k / 4, qa * 6), ((k + 1) / 4, qa * 6), ((k + 1) / 4, qb * 6), (k / 4, qb * 6)])
    # the edge over the facade
    face(rt, [pout[0] + UPV * (FT - 1.6), pout[1] + UPV * (FT - 1.6), pout[1] + UPV * FT, pout[0] + UPV * FT], Vector((math.cos(t0), math.sin(t0), 0)), 1)
new_obj('RoofTop', rt, '04_Roof', [roof_top, white_p]); new_obj('RoofUnder', ru, '04_Roof', [roof_under])
# the white trusses: from the ring's top up to a peak just inside the facade, down to its
# edge and on down as the column (one at each of the facade's bays)
bm = bmesh.new()
for b_ in range(NB):
    t = TH[b_]; d = Vector((math.cos(t), math.sin(t), 0))
    po = se_pt(t); pi_ = ray_rr(math.atan2(po.y, po.x), RX, RY, RRC) + d * RD
    n_ = (se_pt(t + .001) - se_pt(t - .001)); n_ = Vector((n_.y, -n_.x, 0)).normalized()
    if n_.dot(po) < 0: n_ = -n_
    top_o = po + n_ * .55
    peak = pi_.lerp(top_o, .82) + UPV * (FT + 6.0)
    lo = [pi_ + UPV * ZRT, top_o + UPV * (FT + .1)]
    tube(bm, lo[0], lo[1], .22, 0, 6, step=6); tube(bm, lo[0], peak, .26, 0, 6, step=6); tube(bm, peak, top_o + UPV * FT, .30, 0, 6, step=6)
    for q in range(1, 6):                                           # the web
        a_ = lo[0].lerp(lo[1], q / 6); b_p = lo[0].lerp(peak, (q + (.5 if q % 2 else -.5)) / 6) if q < 6 else peak
        tube(bm, a_, b_p, .08, 0, 4, step=9)
new_obj('Trusses', bm, '04_Roof', [steel_w])

# ================================================================ the two screens at the ends under the ring (18 x 6.5 m: El Heraldo; photos 1, 12)
live = principled('M_LiveScreen', (1, 1, 1), 0.4, (0.1, 0.1, 0.1), 1.0); bm, sf = bmesh.new(), bmesh.new(); SW_, SH_ = 18.0, 6.5
for sgn in (1, -1):
    n_ = Vector((sgn, 0, 0)); c = Vector((sgn * (RX - .9), 0, 23.7)); fn = (-n_ - UPV * .16).normalized()
    t = n_.cross(UPV)                                               # the reader's right, looking at it from the pitch
    up_ = t.cross(fn); up_ = up_ if up_.z > 0 else -up_
    g = lambda x, y, d=0: c + t * x + up_ * y + fn * d
    face(sf, [g(-SW_ / 2, 0), g(SW_ / 2, 0), g(SW_ / 2, SH_), g(-SW_ / 2, SH_)], fn, 0, [(0, 1 - 370 / 1024), (1, 1 - 370 / 1024), (1, 1), (0, 1)])
    obox(bm, g(0, SH_ / 2, -.35), fn, t, up_, .3, SW_ / 2 + .25, SH_ / 2 + .25, 0)
    for x in (-6, 0, 6): tube(bm, g(x, SH_, -.4), g(x, SH_ + 2.6, -.4), .1, 1, 4, step=9)
new_obj('ScreenFrame', bm, '04_Roof', [dark, steel]); SCREEN_FACES = [new_obj('ScreenFace_0', sf, '04_Roof', [live])]

# ================================================================ boards, the dugouts and the tunnel in the west (photos 1, 9)
bm = bmesh.new(); V = lambda x, y, z=0: Vector((x, y, z))


def board(a, b, nm, mat):
    if (b - a).dot((-nm).cross(UPV)) < 0: a, b = b, a
    L = (b - a).length; n = max(1, math.ceil(L / 4)); o = -nm * .3; h = UPV * .96
    for k in range(n):
        p, q = a.lerp(b, k / n), a.lerp(b, (k + 1) / n); face(bm, [p, q, q + h, p + h], nm, mat, [(L * k / n / 20.48, 0), (L * (k + 1) / n / 20.48, 0), (L * (k + 1) / n / 20.48, 1), (L * k / n / 20.48, 1)]); face(bm, [p + o, q + o, q + o + h, p + o + h], -nm, 2); face(bm, [p + h, q + h, q + o + h, p + o + h], UPV, 2)


board(V(-52, -39.6), V(0, -39.6), V(0, 1), 0); board(V(0, -39.6), V(52, -39.6), V(0, 1), 1)
board(V(-58.6, -33), V(-58.6, 33), V(1, 0), 0); board(V(58.6, -33), V(58.6, 33), V(-1, 0), 1)
for sx in (-1, 1):
    x0, x1 = sorted((sx * 5.5, sx * 19.5)); abox(bm, x0, x1, 38.4, 41.2, 0, .1, 2)
    for w in (1, -1): face(bm, [(x0, 38.2, 2.35), (x1, 38.2, 2.35), (x1, 41.2, 2.1), (x0, 41.2, 2.1)], UPV * w, 6)
    for k in range(int((x1 - x0 - .6) / .62)):
        c = V(x0 + .6 + k * .62, 40.4); obox(bm, c + UPV * .45, V(1, 0), V(0, 1), UPV, .26, .24, .06, 4); obox(bm, c + V(0, .25, .85), V(1, 0), V(0, 1), UPV, .26, .05, .4, 4)
    for x in (x0, x1): tube(bm, V(x, 38.3), V(x, 38.3, 2.35), .05, 5, 5, step=9); face(bm, [(x, 38.2, 0), (x, 41.2, 0), (x, 41.2, 2.1), (x, 38.2, 2.35)], V(-sx if x == x0 else sx, 0) * (1 if sx > 0 else -1), 6)
# the players' tunnel: a dark mouth in the west's lower tier, a canopy over its stairs
abox(bm, -2.84, 2.84, 41.3, 50.0, 0, .05, 2); face(bm, [(-2.84, 49.9, 0), (2.84, 49.9, 0), (2.84, 49.9, 3.2), (-2.84, 49.9, 3.2)], V(0, -1), 7)
for w in (-1, 1): abox(bm, w * 2.84, w * 3.1, 41.3, 50.0, 0, 3.8, 3)
for w in (1, -1): face(bm, [(-3.2, 41.0, 3.0), (3.2, 41.0, 3.0), (3.2, 49.0, 3.9), (-3.2, 49.0, 3.9)], UPV * w, 6)
new_obj('Boards', bm, '02_Bowl', [IM['boards'], IM['boards2'], conc_dk, white_p, seat_cols[RED], steel, glass_b, dark])

# ================================================================ outside: the ground (4 m over the pitch), the north-east's new block, the town
G_HALF = 320.0; AP = 190.0


def ground_cells(bm, x0, x1, y0, y1, step, skip):
    for ix in range(round((x1 - x0) / step)):
        for iy in range(round((y1 - y0) / step)):
            xa, xb, ya, yb = x0 + ix * step, x0 + (ix + 1) * step, y0 + iy * step, y0 + (iy + 1) * step
            if skip(xa, xb, ya, yb): continue
            q = [(xa, ya), (xb, ya), (xb, yb), (xa, yb)]; face(bm, [(x, y, G_Z) for x, y in q], UPV, 0, [((x + G_HALF) / (2 * G_HALF), (y + G_HALF) / (2 * G_HALF)) for x, y in q])


def rad(x, y): return 0.0 if se_in(x, y) else 999.0


bm = bmesh.new(); ground_cells(bm, -AP, AP, -AP, AP, 4.0, lambda xa, xb, ya, yb: all(se_in(x, y, -0.5) for x in (xa, xb) for y in (ya, yb))); new_obj('Ground', bm, '05_Outside', [IM['ground']])
# the north-east's block with its octagonal stair towers (photos 2, 5, 7: by the stadium's north-east)
bm = bmesh.new()
abox(bm, 122, 150, -112, -76, G_Z, G_Z + 13.5, 3); abox(bm, 128, 146, -76, -66, G_Z, G_Z + 13.5, 3)
for z in (G_Z + 3.4, G_Z + 6.8, G_Z + 10.2): abox(bm, 121.6, 150.4, -112.4, -75.6, z, z + .5, 0)


def octo(cx, cy, r, z0, z1, mat):
    pts_ = [(cx + r * math.cos(math.pi / 8 + math.pi / 4 * k), cy + r * math.sin(math.pi / 8 + math.pi / 4 * k)) for k in range(8)]
    for k in range(8):
        (ax_, ay_), (bx_, by_) = pts_[k], pts_[(k + 1) % 8]; face(bm, [(ax_, ay_, z0), (bx_, by_, z0), (bx_, by_, z1), (ax_, ay_, z1)], Vector((ax_ + bx_ - 2 * cx, ay_ + by_ - 2 * cy, 0)), mat)
    face(bm, [(x_, y_, z1) for x_, y_ in pts_], UPV, mat)


for cx, cy in ((122, -112), (150, -112), (136, -66)): octo(cx, cy, 5.5, G_Z, G_Z + 16.5, 3); octo(cx, cy, 5.8, G_Z + 15.5, G_Z + 16.5, 0)
new_obj('Block', bm, '05_Outside', [conc, conc_dk, glass_b, white_p])
trng = random.Random(1924)


def tree(bm, x, y, h, r):
    tube(bm, V(x, y, G_Z), V(x, y, G_Z + h * .6), .22, 0, 5, step=9); res = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0); bmesh.ops.scale(bm, vec=Vector((r, r, h * .32)), verts=res['verts']); bmesh.ops.translate(bm, vec=V(x, y, G_Z + h * .72), verts=res['verts']); uvl = bm.loops.layers.uv.verify()
    for f_ in {f_ for v_ in res['verts'] for f_ in v_.link_faces}:
        f_.material_index = 1
        for l in f_.loops: l[uvl].uv = (l.vert.co.x / 6, (l.vert.co.y + l.vert.co.z) / 6)


def palm(bm, x, y, h):
    tube(bm, V(x, y, G_Z), V(x + .4, y, G_Z + h), .2, 0, 5, step=9)
    for k in range(7):
        a = 2 * math.pi * k / 7; d = Vector((math.cos(a), math.sin(a), 0)); top = V(x + .4, y, G_Z + h); s_ = Vector((-d.y, d.x, 0)) * .5
        face(bm, [top - s_ * .3, top + s_ * .3, top + d * 3.4 + s_ - UPV * 1.4, top + d * 3.4 - s_ - UPV * 1.4], UPV, 1, [(0, 0), (1, 0), (1, 1), (0, 1)])


near_t, far_t = bmesh.new(), bmesh.new()
for ix in range(64):
    for iy in range(64):
        x, y = -314 + (ix + trng.random()) * 9.8, -314 + (iy + trng.random()) * 9.8
        if se_in(x, y, -14) or trng.random() > .6 or not any(inside_poly(x, y, g) for g in OSM['park'] + OSM['grass']) or any(inside_poly(x, y, b['pts']) for b in OSM['buildings']): continue
        tree(near_t if max(abs(x), abs(y)) < AP else far_t, x, y, trng.uniform(6, 11), trng.uniform(2.2, 3.8))
for k in range(26):                                                # the palms in the plaza (photos 5, 7)
    t = 2 * math.pi * k / 26 + .05; p = ray_se(t) + Vector((math.cos(t), math.sin(t), 0)) * trng.uniform(10, 16)
    if abs(p.y) > 100 and p.y < 0: continue
    palm(near_t, p.x, p.y, trng.uniform(7, 10))
new_obj('Trees', near_t, '05_Outside', [trunk, foliage]); far_trees = new_obj('Trees_Far', far_t, '06_Backdrop', [trunk, foliage])
bm = bmesh.new(); ground_cells(bm, -G_HALF, G_HALF, -G_HALF, G_HALF, 10.0, lambda xa, xb, ya, yb: -AP <= xa and xb <= AP and -AP <= ya and yb <= AP); far_ground = new_obj('Ground_Far', bm, '06_Backdrop', [IM['ground']])
bm = bmesh.new()
for b in OSM['buildings']:
    pts_ = b['pts'][:-1] if b['pts'][0] == b['pts'][-1] else b['pts']
    if len(pts_) < 3: continue
    if max(max(abs(x), abs(y)) for x, y in pts_) > G_HALF - 2 or any(se_in(x, y, -12) for x, y in pts_): continue
    try: h = float(b.get('height') or 0) or float(b.get('levels') or 0) * 3.0 or trng.choice((4, 5, 6, 6, 7, 9))
    except ValueError: h = 6
    sa = sum(pts_[k][0] * pts_[(k + 1) % len(pts_)][1] - pts_[(k + 1) % len(pts_)][0] * pts_[k][1] for k in range(len(pts_))); m = trng.randrange(3)
    for k in range(len(pts_)):
        a_, c_ = pts_[k], pts_[(k + 1) % len(pts_)]; Lw = math.hypot(c_[0] - a_[0], c_[1] - a_[1]); face(bm, [(*a_, G_Z), (*c_, G_Z), (*c_, G_Z + h), (*a_, G_Z + h)], Vector((c_[1] - a_[1], a_[0] - c_[0], 0)) * (1 if sa > 0 else -1), m, [(0, 0), (Lw / 12, 0), (Lw / 12, h / 12), (0, h / 12)])
    try: f = face(bm, [(x, y, G_Z + h) for x, y in pts_], UPV, 3)
    except ValueError: continue
    bmesh.ops.triangulate(bm, faces=[f], quad_method='BEAUTY', ngon_method='EAR_CLIP')
buildings = new_obj('Buildings', bm, '06_Backdrop', city + [conc])
# the floor inside the bowl: grass up to its front all round (photos 1, 9)
FLOOR_Z = -0.05; FX0, FX1, FY0, FY1 = -62.0, 62.0, -42.0, 42.0
bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap'); f = bm.faces.new([bm.verts.new((x, y, FLOOR_Z)) for x, y in ((FX0, FY0), (FX1, FY0), (FX1, FY1), (FX0, FY1))])
for l, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[uv].uv = c
floor = new_obj('Floor', bm, '01_Pitch', [principled('M_FloorBase', (0.07, 0.17, 0.04), 0.9)])

bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
print('SAVED', OUT_BLEND)


# ================================================================ the sun and the sky
w = D.worlds.new('World'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.34, 0.54, 0.96, 1)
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
        'p1': ((-67.3, 72.87, 24.31), (-8.5, -2.61, -4.76), 48.9), 'p9': ((130.17, -28.88, 79.78), (46.01, -14.21, 27.81), 34.79),
        'p2': ((210.0, -120.0, 120.0), (0.0, 0.0, 10.0), 40), 'p5': ((330.0, 30.0, 170.0), (0.0, 0.0, 10.0), 34), 'p12': ((-52.0, 2.0, 1.6), (60.0, 0.0, 22.0), 64),
        'p6': ((-30.0, 50.0, 6.0), (-40.0, -60.0, 12.0), 70), 'top': ((0.0, 0.0, 420.0), (0.0, 0.01, 0.0), 40),
        'cam': ((0.0, 72.0, 30.0), (0.0, -12.0, 0.0), 46), 'north': ((-20.0, 0.0, 3.0), (70.0, 0.0, 8.0), 60), 'south': ((20.0, 0.0, 3.0), (-70.0, 0.0, 8.0), 60),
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
pitch_img = finish('mt_pitch', alb, grass_light, H, W)
del alb, cov, X, Y
grass.data.materials.clear(); grass.data.materials.append(image_material('M_Pitch', pitch_img, 0.9))

# the floor picture: grass up to the stands all round (photos 1, 9)
H, W = 1400, 2048
X = (FX0 + (np.arange(W, dtype='f') + 0.5) / W * (FX1 - FX0))[None, :]
Y = (FY0 + (np.arange(H, dtype='f') + 0.5) / H * (FY1 - FY0))[:, None]
X, Y = np.broadcast_to(X, (H, W)), np.broadcast_to(Y, (H, W))
alb = grass_albedo(X, Y, H, W)
cov = line_alpha(X, Y, (FX1 - FX0) / W)[..., None]
alb = alb * (1 - cov) + np.array((0.80, 0.81, 0.78), 'f') * cov
floor_img = finish('mt_floor', alb, floor_light, H, W)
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
target.name = 'Metropolitano'
select_only([far_ground, buildings, far_trees], far_ground)
bpy.ops.object.join()
backdrop = far_ground
backdrop.name = 'StadiumBackdrop'
bpy.context.view_layer.update()

SELF_LIT = {'M_Pitch', 'M_Floor', 'M_Lamp', 'M_ribbon', 'M_boards', 'M_boards2'}           # the LEDs light themselves
FIXED_LIGHT = {'M_RoofUnder': 0.62}                     # the roof's white underside, lit by the pitch and the stands (photos 3, 10)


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


