# Builds the Prince Moulay Abdellah Stadium (Rabat, Populous, 2025; the final of
# the Africa Cup of Nations, 18 January 2026) from nothing and exports it for the
# game, the way the Parc des Princes is built: real metres, the plan from
# OpenStreetMap, a September afternoon.
#   blender -b --factory-startup --python tools/rabat_build.py -- <out.blend> <out.glb> <texture dir> [quick [shot ...]]
# The pictures come from tools/rabat_assets.py, the plan from tools/rabat_osm.py.
#
# The facts (Populous; OSM; the aerial photo; the photos img/5-12.png; Commons):
#   - 68,700 seats; the Kop (south) 23,000 on two tiers; skyboxes in a U round W, N, E
#   - the measures below were taken from the photos by solving their cameras from
#     the pitch lines: lower ribbon's top 16.6 m, upper ribbon's 20.0 m over the
#     pitch; the ends' fascia at 11.75 m, 12.7 m behind the goal line; the top row
#     48 m in the middle of the long sides, 43 m at the ends; the roof's opening
#     116.8 x 80.6 m (OSM) at 60 m; the lamps' ring at 52-54 m; two screens of
#     21.6 x 11.25 m, north-east and south-west, their foot at 38.4 m
#   - the LED ring under the roof: 2,570 m2 (Absen); the facade: 19,200 champagne
#     aluminium triangles (Populous)
# Estimated (no source): the facade's widest point and foot, the roof's height at its edge, the LED ring's
# tilt and its number of panels (from the photos).
# The frame: x towards the north end, y towards the West Stand (the match camera's side, the benches).
import bpy, bmesh, math, os, random, sys, time, json, bisect
import numpy as np
from mathutils import Vector, Matrix

ARGS = sys.argv[sys.argv.index('--') + 1:]
OUT_BLEND, OUT_GLB, TEX_DIR = ARGS[:3]
QUICK = 'quick' in ARGS[3:]
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, 'rabat')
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
SEAT_W = 0.57
GAIN = 2.0
OSM = json.load(open(os.path.join(ASSETS, 'osm.json')))
SUN_AZ, SUN_EL = math.radians(60.0), math.radians(52.0)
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
    return image_material('M_Seat' + n, painted('rb_seat' + n, seat_tile(c)), 0.6)


def ceiling_tex():
    # the roof from below: warm grey corrugated sheet between the purlins (u, v: 4 m)
    t = np.ones((128, 128, 3), 'f') * np.array((0.20, 0.165, 0.145), 'f')
    t[(np.arange(128) % 8) < 3] *= 0.72
    t[:, (np.arange(128) % 64) < 4] = (0.10, 0.085, 0.08)
    return t


def city_tex():
    # Yacoub El Mansour and Hay Riad: white and cream blocks with small windows (12 x 12 m)
    t = np.ones((96, 96, 3), 'f') * np.array((0.72, 0.68, 0.60), 'f')
    yy, xx = np.mgrid[0:96, 0:96]
    t[((xx % 24) > 7) & ((xx % 24) < 15) & ((yy % 24) > 7) & ((yy % 24) < 18)] = (0.14, 0.14, 0.15)
    return t


def foliage_tex():
    t = np.ones((128, 128, 3), 'f') * np.array((0.06, 0.085, 0.035), 'f')
    return np.clip(t * (1 + 0.35 * vnoise(128, 128, 6, 6) + 0.2 * rng.normal(0, 1, (128, 128)).astype('f'))[..., None], 0, 1)


RED, RED2, MAROON, BLACK = range(4)
seat_cols = [seat_mat('Red', (0.72, 0.028, 0.022)), seat_mat('Red2', (0.62, 0.022, 0.020)), seat_mat('Maroon', (0.20, 0.012, 0.022)), seat_mat('Dark', (0.035, 0.012, 0.018))]
cream = principled('M_Cream', (0.62, 0.54, 0.40), 0.85)                 # the concrete, painted: photos 5, 8
cream_dark = principled('M_CreamDark', (0.44, 0.38, 0.29), 0.9)
stair_c = principled('M_Stair', (0.66, 0.58, 0.42), 0.85)
white_p = principled('M_White', (0.80, 0.79, 0.76), 0.7)
wall_dk = principled('M_WallDark', (0.085, 0.07, 0.062), 0.8)           # the slanting walls by the Kop
gap_dk = principled('M_Gap', (0.02, 0.021, 0.024), 0.9)
glass_dk = principled('M_GlassDark', (0.05, 0.06, 0.07), 0.2)
steel = principled('M_Steel', (0.19, 0.16, 0.145), 0.5)
steel_lt = principled('M_SteelLight', (0.50, 0.49, 0.47), 0.5)
steel_dk = principled('M_SteelDark', (0.055, 0.055, 0.06), 0.6)
brass = principled('M_Brass', (0.42, 0.31, 0.13), 0.5)                   # the gold-brown rails and fences
champ = principled('M_Champagne', (0.50, 0.445, 0.365), 0.4)
champ2 = principled('M_Champagne2', (0.25, 0.22, 0.178), 0.4)
champ3 = principled('M_Champagne3', (0.60, 0.545, 0.455), 0.4)
roofw = principled('M_RoofWhite', (0.86, 0.85, 0.83), 0.6)
lamp = principled('M_Lamp', (0.95, 0.95, 0.92), 0.3)
ceil = image_material('M_Ceiling', painted('rb_ceiling', ceiling_tex()), 0.8)
boards_mat = image_material('M_Boards', load_asset('boards.png'), 0.6)
mosaic = image_material('M_Mosaic', load_asset('mosaic.png'), 0.8)
palm = image_material('M_Palm', load_asset('palm.png'), 0.8)
zellige = image_material('M_Zellige', load_asset('zellige.png'), 0.7)
ground_mat = image_material('M_Ground', load_asset('ground.png'), 0.95)
city = image_material('M_City', painted('rb_city', city_tex()), 0.9)
foliage = image_material('M_Foliage', painted('rb_foliage', foliage_tex()), 0.95)
trunk = principled('M_Trunk', (0.12, 0.09, 0.07), 0.9)
clear_glass = alpha_material('M_ClearGlass', mask_rgba('rb_glass', 4, 4, (0.55, 0.70, 0.74), lambda y, x: 0.0 * y + 0.30), 0.1)
panel = alpha_material('M_RoofPanel', mask_rgba('rb_panel', 64, 64, (0.60, 0.61, 0.62),
                       lambda y, x: np.where(((y % 16) < 5) | ((x % 64) < 4), 0.95, 0.10)), 0.4)    # the clear ring, its louvres

# ================================================================ the plan
# two closed paths (nodes with their outward direction): the lower tier's foot
# and the upper ring's front; straight paths for the stands between
class Path:
    def __init__(self, nodes, closed):
        self.n = nodes; self.closed = closed
        self.N = len(nodes) - 1

    def P(self, i, u, d):
        (a, na), (b, nb) = self.n[i % self.N if self.closed else i], self.n[(i % self.N if self.closed else i) + 1]
        return (a + na * d).lerp(b + nb * d, u)

    def out(self, i, u=0.5):
        return self.n[i][1].lerp(self.n[i + 1][1], u).normalized()


def rounded(a, b, cx, cy, bay, ncor):
    # anticlockwise from the south end's middle (-x): S is at -x, E at -y
    V2 = lambda x, y: Vector((x, y, 0))
    pts = []
    ny, nx = max(2, 2 * round(cy / bay)), 2 * round((cx / bay - .5)) + 1          # an aisle on the goals' axis, none on the halfway line (measured: 7.6, 22.8 m)
    seg = [((-a, cy), (-a, -cy), V2(-1, 0), ny, (-cx, -cy), math.pi), ((-cx, -b), (cx, -b), V2(0, -1), nx, (cx, -cy), 1.5 * math.pi),
           ((a, -cy), (a, cy), V2(1, 0), ny, (cx, cy), 0.0), ((cx, b), (-cx, b), V2(0, 1), nx, (-cx, cy), 0.5 * math.pi)]
    for p, q, nrm, n, c, a0 in seg:
        for k in range(n):
            t = k / n
            pts.append((V2(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t), nrm.copy()))
        for k in range(ncor):
            th = a0 + (math.pi / 2) * k / ncor
            pts.append((V2(c[0] + (a - cx) * math.cos(th), c[1] + (b - cy) * math.sin(th)), V2(math.cos(th), math.sin(th))))
    pts.append((pts[0][0].copy(), pts[0][1].copy()))
    return Path(pts, True)


FOOT_A, FOOT_B = 61.9, 42.6
CX = 38.0
LOW = rounded(FOOT_A, FOOT_B, CX, 25.0, 15.2, 6)
# the four openings in the corners (photos 5, 8): the middle node of each
GATES = [LOW.n[j] for j in range(LOW.N) if abs(abs(LOW.n[j][1].x) - math.sqrt(.5)) < 1e-6]


def at_gate(p, hw=2.5):
    return any((p - c).dot(nm) > -2 and abs((p - c).dot(Vector((-nm.y, nm.x, 0)))) < hw and (p - c).length < 12 for c, nm in GATES)


UP = rounded(78.5, 69.4, 55.0, 46.0, 14.6, 6)


def endness(n):
    # 0 on the long sides, 1 at the ends
    return n.x * n.x


def straight(side, front, half, bay):
    n = 2 * max(1, round(half / bay)) if side in 'NS' else 2 * round(half / bay - .5) + 1
    nodes = []
    for k in range(n + 1):
        t = -half + 2 * half * k / n
        p, nm = {'S': ((-front, -t), (-1, 0)), 'E': ((t, -front), (0, -1)), 'N': ((front, t), (1, 0)), 'W': ((-t, front), (0, 1))}[side]
        nodes.append((Vector((p[0], p[1], 0)), Vector((nm[0], nm[1], 0))))
    return Path(nodes, False)


# ================================================================ seats, stairs, mouths
SEAT_COUNT = {}
MW = 1.6


def seat_geo(bm, pa, pb, back, m, q, q1):
    at = lambda t, h, k: pa[k].lerp(pb[k], t) + Vector((0, 0, h))
    face(bm, [at(.40, .42, 0), at(.40, .42, 1), at(.74, .42, 1), at(.74, .42, 0)], UPV, m, [(q, 0), (q1, 0), (q1, .45), (q, .45)])
    face(bm, [at(.74, .42, 0), at(.74, .42, 1), at(.80, .84, 1), at(.80, .84, 0)], -back, m, [(q, .45), (q1, .45), (q1, 1), (q, 1)])


def tier(name, path, rows, colour, gone=lambda p, k: False, mouths=(), aisle=lambda i: True, z0=0.0):
    # rows: (d0, d1, z(normal)); mouths: (floor row, rows cut) at every aisle
    st, se, sr, mo = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
    lift = Vector((0, 0, 0.012)); cnt = 0
    cutrow = {}
    for first, nrow in mouths:
        for k in range(first, first + nrow):
            cutrow[k] = first
    for k, (d0, d1, zf) in enumerate(rows):
        for i in range(path.N):
            A0, A1, B0, B1 = path.P(i, 0, d0), path.P(i, 1, d0), path.P(i, 0, d1), path.P(i, 1, d1)
            L = (A1 - A0).length
            nm = path.out(i)
            z = zf(nm); zp = rows[k - 1][2](nm) if k else z - z0
            n = max(1, math.ceil((B1 - B0).length / 0.8))
            near = lambda u: min(u * L if aisle(i) else 9e9, (1 - u) * L if aisle(i + 1) else 9e9)
            for s in range(n):
                u0, u1 = s / n, (s + 1) / n; um = (u0 + u1) / 2
                pm = A0.lerp(A1, um)
                if gone(pm, k) or (k in cutrow and near(um) < MW):
                    continue
                a0, a1, b0, b1 = A0.lerp(A1, u0), A0.lerp(A1, u1), B0.lerp(B1, u0), B0.lerp(B1, u1)
                face(st, [(a0.x, a0.y, z), (a1.x, a1.y, z), (b1.x, b1.y, z), (b0.x, b0.y, z)], UPV, 0)
                face(st, [(a0.x, a0.y, zp), (a1.x, a1.y, zp), (a1.x, a1.y, z), (a0.x, a0.y, z)], -nm, 1)
            c0 = (0.75 / L) if aisle(i) else 0.0
            c1 = 1 - ((0.75 / L) if aisle(i + 1) else 0.0)
            for ua, ub in ([(0, c0)] if c0 else []) + ([(c1, 1)] if c1 < 1 else []):
                pm = A0.lerp(A1, (ua + ub) / 2)
                if gone(pm, k) or k in cutrow:
                    continue
                f0, f1, g0, g1 = (q + Vector((0, 0, z)) + lift for q in (A0.lerp(A1, ua), A0.lerp(A1, ub), B0.lerp(B1, ua), B0.lerp(B1, ub)))
                h = Vector((0, 0, max(0, z - zp) / 2)); m0, m1 = f0.lerp(g0, .5), f1.lerp(g1, .5)
                face(sr, [f0, f1, m1, m0], UPV); face(sr, [m0 + h, m1 + h, g1 + h, g0 + h], UPV); face(sr, [m0, m1, m1 + h, m0 + h], -nm)
            us = (c1 - c0) * L
            ns = int(us / SEAT_W)
            pad = (us - ns * SEAT_W) / 2 / L
            for q in range(ns):
                ua, ub = c0 + pad + q * SEAT_W / L, c0 + pad + (q + 1) * SEAT_W / L
                pm = A0.lerp(A1, (ua + ub) / 2)
                if gone(pm, k) or (k in cutrow and near((ua + ub) / 2) < MW + .2):
                    continue
                zv = Vector((0, 0, z))
                seat_geo(se, [A0.lerp(A1, ua) + zv, A0.lerp(A1, ub) + zv], [B0.lerp(B1, ua) + zv, B0.lerp(B1, ub) + zv], nm, colour(pm, k, (k * 7 + i * 13 + q // 5) % 4), q, q + 1)
                cnt += 1
    rng_i = range(path.N) if path.closed else range(1, path.N)
    for first, nrow in mouths:
        for j in rng_i:
            if not aisle(j):
                continue
            c, nm = path.n[j]
            tg = Vector((-nm.y, nm.x, 0))
            d0, d1 = rows[first][0], rows[first + nrow - 1][1]
            if gone(c + nm * d0, first) or gone(c + nm * d1, first + nrow - 1) or gone(c + nm * d0 + tg * 4, first) or gone(c + nm * d0 - tg * 4, first):
                continue
            zf = rows[first - 1][2](nm); zt = zf + 2.5; zb = rows[first + nrow - 1][2](nm) + .5
            W = lambda d, w, z: c + nm * d + tg * w + Vector((0, 0, z))
            face(mo, [W(d0, -MW, zf), W(d0, MW, zf), W(d1, MW, zf), W(d1, -MW, zf)], UPV, 0)
            dp = d1 - 0.9                                                  # the portal: a cream box, its dark door (Commons, no 9)
            face(mo, [W(dp, -MW, zf), W(dp, MW, zf), W(dp, MW, zt), W(dp, -MW, zt)], -nm, 1)
            face(mo, [W(dp - .1, -MW, zt), W(dp - .1, MW, zt), W(dp - .1, MW, zt + 1.0), W(dp - .1, -MW, zt + 1.0)], -nm, 0)
            face(mo, [W(dp - .1, -MW, zt + 1.0), W(dp - .1, MW, zt + 1.0), W(d1 + .1, MW, zt + 1.0), W(d1 + .1, -MW, zt + 1.0)], UPV, 0)
            face(mo, [W(dp - .1, -MW, zt), W(dp - .1, MW, zt), W(d1, MW, zt), W(d1, -MW, zt)], -UPV, 1)
            for sg in (-1, 1):
                face(mo, [W(d0, sg * MW, zf - .4), W(d1, sg * MW, zf - .4), W(d1, sg * MW, zt + 1.0), W(dp - .1, sg * MW, zt + 1.0), W(d0, sg * MW, zf + .6)], None, 0)
                tube(mo, W(d0, sg * MW, zf + 1.1), W(dp, sg * MW, zf + 2.6), .035, 2, 5, step=9)
                tube(mo, W(d0, sg * MW, zf), W(d0, sg * MW, zf + 1.1), .035, 2, 5, step=9)
    new_obj('Bowl_' + name, st, '02_Bowl', [cream, cream_dark]); new_obj('Seats_' + name, se, '03_Seats', seat_cols)
    new_obj('Stairs_' + name, sr, '02_Bowl', [stair_c]); new_obj('Mouths_' + name, mo, '02_Bowl', [cream, gap_dk, brass])
    SEAT_COUNT[name] = cnt


reds = lambda p, k, h: RED if h else RED2
E_ROWS, S_ROWS = 23, 13


def low_colour(p, k, h):
    # the three middle blocks of both long sides: dark in the east, maroon in the west (photos 5, 8)
    if abs(p.x) < 22.8 and abs(p.y) > 30:
        return BLACK if p.y < 0 else MAROON
    return reds(p, k, h)


def low_n(nm):
    return S_ROWS + (E_ROWS - S_ROWS) * (1 - endness(nm))


def low_z(k):
    def f(nm):
        e = endness(nm); south = e if nm.x < 0 else 0.0
        z0 = 2.2 + 0.9 * south
        return z0 + k * ((7.9 - z0) / low_n(nm))
    return f


def low_gone(p, k):
    ang = max(0.0, min(1.0, (abs(p.y) - 25.0) / max(1e-3, (abs(p.y) - 25.0) + max(0.0, abs(p.x) - CX)))) if abs(p.y) > 25 and abs(p.x) > CX else (0.0 if abs(p.x) > CX else 1.0)
    e = 1.0 - ang
    if k >= S_ROWS + (E_ROWS - S_ROWS) * (1 - e):
        return True
    if p.y > 0 and abs(p.x) < 15.8 and k < 3:
        return True                                                        # the benches' recess
    if p.y > 0 and abs(p.x) < 2.6 and k < 6:
        return True                                                        # the tunnel
    if k < 8 and at_gate(p):
        return True
    return False


LROWS = [(0.8 + 0.8 * k, 1.6 + 0.8 * k, low_z(k)) for k in range(E_ROWS)]
tier('Lower', LOW, LROWS, low_colour, low_gone, z0=0.3)

# the middle of the long sides (east and west): the VIP rows behind the mosaic
# wall, the skyboxes' balcony over them
ML = 66.0
for side in 'EW':
    P_ = straight(side, 66.2, ML, 15.2)
    tier('Mid' + side, P_, [(0.8 * k, 0.8 + 0.8 * k, (lambda k: lambda n: 10.4 + 0.5 * k)(k)) for k in range(10)],
         lambda p, k, h: MAROON if (k > 6 or (p.y > 0 and abs(p.x) < 30)) else BLACK, z0=0.3)
    B_ = straight(side, 68.4, ML, 7.6)
    tier('Box' + side, B_, [(0.5 + 0.9 * k, 1.4 + 0.9 * k, (lambda k: lambda n: 15.9 + 0.35 * k)(k)) for k in range(3)], lambda p, k, h: MAROON)
# the ends' tier over the lower one: the front 12.7 m behind the goal line; in
# the south (the Kop) its rows run on into the upper ring, in the north the
# skyboxes' balcony comes between
KH = 66.0


def kop_gone(side, rows):
    def g(p, k):
        x = abs(p.x); lim = min(53.0 + 1.15 * (x - 65.2), 68.0)
        if abs(p.y) > lim:
            return True
        if abs(p.y) > 46:                                                  # not into the ring
            if x > 55.0 + math.sqrt(max(0.0, 23.5 ** 2 - (abs(p.y) - 46.0) ** 2)):
                return True
        return False
    return g


KROWS = [(0.4 + 0.8 * k, 1.2 + 0.8 * k, (lambda k: lambda n: 11.0 + 0.53 * k)(k)) for k in range(16)]
tier('Kop', straight('S', 65.2, KH, 14.6), KROWS, reds, kop_gone('S', 16), mouths=((6, 5),))
NROWS = [(0.4 + 0.8 * k, 1.2 + 0.8 * k, (lambda k: lambda n: 11.0 + 0.5 * k)(k)) for k in range(14)]
tier('North', straight('N', 65.2, KH, 14.6), NROWS, reds, kop_gone('N', 14), mouths=((9, 5),))
tier('BoxN', straight('N', 77.0, 48.0, 7.3), [(0.3 + .85 * k, 1.15 + .85 * k, (lambda k: lambda n: 16.9 + .3 * k)(k)) for k in range(2)], lambda p, k, h: MAROON)
# the upper ring: 54 rows on the long sides, 44 at the ends (the saddle)
UR_E, UR_N, UZ, UR = 54, 44, 20.0, 0.53


def up_rows(nm):
    return UR_N + (UR_E - UR_N) * (1 - endness(nm)) ** 1.4


def up_gone(p, k):
    dx, dy = abs(p.x) - 55.0, abs(p.y) - 46.0
    if dx > 0 and dy > 0:
        e = (dx / math.hypot(dx, dy)) ** 2
    else:
        e = 1.0 if dx > 0 else 0.0
        bulge = (abs(p.x) / 55.0) ** 2 if not e else (abs(p.y) / 46.0) ** 2
        n = (UR_E - 4 * bulge) if not e else (UR_N - 2 * bulge)
        return k >= n
    return k >= (UR_N - 2) + (UR_E - 4 - UR_N + 2) * (1 - e)


UROWS = [(0.5 + 0.8 * k, 1.3 + 0.8 * k, (lambda k: lambda n: UZ - 0.6 + UR * k)(k)) for k in range(UR_E)]
tier('Upper', UP, UROWS, reds, up_gone, mouths=((9, 5),))
print('SEATS', SEAT_COUNT, sum(SEAT_COUNT.values()))

# ================================================================ fronts, walls, floors, the ribbons
RIB = bmesh.new()                                                          # the live LED faces: ribbons, the roof's ring, both screens
# one picture for all of it (game.screen.js 'rabat', 2048 x 1024): the screen in
# its top left 1200 x 625, the ring's two pictures over the full width under it
# (the words, the score), the ribbons' three to the right of the screen
def uv_box(x0, y0, x1, y1):
    return x0 / 2048, 1 - y1 / 1024, x1 / 2048, 1 - y0 / 1024                  # u0, v0 (its foot), u1, v1


BOX_SCREEN, BOX_WORDS, BOX_SCORE = uv_box(0, 0, 1200, 625), uv_box(0, 640, 2048, 768), uv_box(0, 800, 2048, 928)
BOX_UPPER, BOX_LOWER, BOX_MATCH = uv_box(1216, 24, 2032, 80), uv_box(1216, 120, 2032, 176), uv_box(1216, 216, 2032, 272)


def wall(bm, pts, z0, z1, mat, inward, u_len=None, step=3.0):
    # a strip along a row of points from z0 to z1, its face along inward(p)
    s = 0.0
    for a, b in zip(pts, pts[1:]):
        L = (b - a).length; n = max(1, math.ceil(L / step))
        for k in range(n):
            p, q = a.lerp(b, k / n), a.lerp(b, (k + 1) / n)
            uv = [((s + L * k / n) / u_len, 0), ((s + L * (k + 1) / n) / u_len, 0), ((s + L * (k + 1) / n) / u_len, 1), ((s + L * k / n) / u_len, 1)] if u_len else None
            face(bm, [(p.x, p.y, z0), (q.x, q.y, z0), (q.x, q.y, z1), (p.x, p.y, z1)], inward((p + q) / 2), mat, uv)
        s += L


def floor_strip(bm, A, B, z, mat, want, step=4.0, zb=None):
    for (a, b), (c, d) in zip(zip(A, A[1:]), zip(B, B[1:])):
        n = max(1, math.ceil((b - a).length / step))
        for k in range(n):
            p, q, r, t = a.lerp(b, k / n), a.lerp(b, (k + 1) / n), c.lerp(d, (k + 1) / n), c.lerp(d, k / n)
            z2 = z if zb is None else zb
            face(bm, [(p.x, p.y, z), (q.x, q.y, z), (r.x, r.y, z2), (t.x, t.y, z2)], want, mat)


def led(pts, z0, z1, inward, box, rep):
    # a band of live LED along a row of points, read from the pitch: pictures of
    # about `rep` metres (a whole number of them), cut where they meet
    total = sum((b - a).length for a, b in zip(pts, pts[1:]))
    n = max(1, round(total / rep)); w = total / n; s = 0.0
    u0, v0, u1, v1 = box
    for a, b in zip(pts, pts[1:]):
        L = (b - a).length; done = 0.0
        while done < L - 1e-4:
            k = int((s + done + 1e-4) / w); end = min(L, done + 2.5, (k + 1) * w - s)
            if end - done < 1e-4:
                end = min(L, done + 1e-3)
            p, q = a.lerp(b, done / L), a.lerp(b, end / L)
            f0, f1 = (s + done) / w - k, (s + end) / w - k
            nm = inward((p + q) / 2)
            if (q - p).dot((-nm).cross(UPV)) < 0:                              # left to right for a reader facing -nm
                f0, f1 = 1 - f0, 1 - f1
            ua, ub = u0 + (u1 - u0) * f0, u0 + (u1 - u0) * f1
            face(RIB, [(p.x, p.y, z0), (q.x, q.y, z0), (q.x, q.y, z1), (p.x, p.y, z1)], nm, 0, [(ua, v0), (ub, v0), (ub, v1), (ua, v1)])
            done = end
        s += L


inw = lambda p: Vector((-p.x, -p.y, 0)).normalized()
inn = lambda nm: (lambda p: nm)
bm, gl = bmesh.new(), bmesh.new()
WM = [cream, cream_dark, white_p, wall_dk, gap_dk, glass_dk, mosaic, palm, boards_mat, brass, steel_dk]
low_pts = lambda d: [LOW.P(i, 0, d) for i in range(LOW.N)] + [LOW.P(0, 0, d)]
up_pts = lambda d: [UP.P(i, 0, d) for i in range(UP.N)] + [UP.P(0, 0, d)]
# the front wall, open at the tunnel, the benches and the corner openings
for i in range(LOW.N):
    for s in range(4):
        a, b = LOW.P(i, s / 4, 0.0), LOW.P(i, (s + 1) / 4, 0.0); m = (a + b) / 2
        if m.y > 40 and abs(m.x) < 15.8:
            continue
        if at_gate(m, 2.3):
            continue
        nm = LOW.out(i); e = endness(nm) if nm.x < 0 else 0.0
        zt = 2.2 + 0.9 * e; zs = zt if e < .9 else 1.8
        face(bm, [(a.x, a.y, 0), (b.x, b.y, 0), (b.x, b.y, zs), (a.x, a.y, zs)], -nm, 2)
        face(bm, [(a.x, a.y, zt), (b.x, b.y, zt), (b.x + nm.x * .8, b.y + nm.y * .8, zt), (a.x + nm.x * .8, a.y + nm.y * .8, zt)], UPV, 0)
        if e >= .9:
            face(bm, [(a.x, a.y, 1.8), (b.x, b.y, 1.8), (b.x, b.y, zt), (a.x, a.y, zt)], -nm, 7, [((-a.y) / 20, 0), ((-b.y) / 20, 0), ((-b.y) / 20, 1), ((-a.y) / 20, 1)])
        tube(bm, Vector((a.x, a.y, zt + 1.0)), Vector((b.x, b.y, zt + 1.0)), .035, 9, 5, step=9)
        tube(bm, Vector((a.x, a.y, zt)), Vector((a.x, a.y, zt + 1.0)), .03, 9, 4, step=9)
# the corner openings: white walls slanting up, a dark gate
for base, n_ in GATES:
    for _ in (0,):
        t_ = Vector((-n_.y, n_.x, 0))
        Wc = lambda d, w, z: base + n_ * d + t_ * w + Vector((0, 0, z))
        for sg in (-1, 1):
            for off, want in ((2.3, -t_ * sg), (3.6, t_ * sg)):
                face(bm, [Wc(-.4, sg * off, 0), Wc(7.6, sg * off, 0), Wc(7.6, sg * off, 6.6), Wc(-.4, sg * off, 3.2)], want, 2)
            face(bm, [Wc(-.4, sg * 2.3, 3.2), Wc(-.4, sg * 3.6, 3.2), Wc(7.6, sg * 3.6, 6.6), Wc(7.6, sg * 2.3, 6.6)], UPV, 2)
            face(bm, [Wc(-.4, sg * 2.3, 0), Wc(-.4, sg * 3.6, 0), Wc(-.4, sg * 3.6, 3.2), Wc(-.4, sg * 2.3, 3.2)], -n_, 2)
        face(bm, [Wc(7.2, -2.3, 0), Wc(7.2, 2.3, 0), Wc(7.2, 2.3, 4.2), Wc(7.2, -2.3, 4.2)], -n_, 4)
        face(bm, [Wc(7.1, -2.3, 4.2), Wc(7.1, 2.3, 4.2), Wc(7.1, 2.3, 6.6), Wc(7.1, -2.3, 6.6)], -n_, 2)
# the walkway behind the lower tier (z 7.9): a floor from the last row to the back walls, and its glass front
WALK_Z = 7.9
lowd = lambda i: 0.8 + 0.8 * round(low_n(LOW.n[i][1]))
fr = [LOW.P(i, 0, lowd(i)) for i in range(LOW.N)]; fr.append(fr[0])


def back_pt(p, nm):
    # out to the mosaic wall (|y| 66) and the lounges' glass at the ends (|x| 77)
    t = 99.0
    if abs(nm.x) > 1e-3:
        t = min(t, (77.0 - abs(p.x)) / abs(nm.x))
    if abs(nm.y) > 1e-3:
        t = min(t, (66.1 - abs(p.y)) / abs(nm.y))
    return p + nm * t


bk = [back_pt(fr[i], LOW.n[i][1]) for i in range(LOW.N)]; bk.append(bk[0])
floor_strip(bm, fr, bk, WALK_Z, 0, UPV, 3.0)
wall(gl, fr, WALK_Z - .1, WALK_Z + 1.0, 0, inw)
for a, b in zip(fr, fr[1:]):
    tube(bm, a + UPV * (WALK_Z + 1.0), b + UPV * (WALK_Z + 1.0), .03, 10, 4, step=6)
for sy, nm in ((-1, Vector((0, 1, 0))), (1, Vector((0, -1, 0)))):
    V = lambda x, y, z=0: Vector((x, sy * y, z))
    wall(bm, [V(-ML, 66.1), V(ML, 66.1)], WALK_Z, 10.4, 6, inn(nm), 6.0)
    for x in (-51.3, -36.7, -22, -7.3, 7.3, 22, 36.7, 51.3):               # the cream boxes with a door (Commons, interior)
        abox(bm, x - 1.6, x + 1.6, sy * 64.6, sy * 66.4, WALK_Z, 10.9, 0)
        face(bm, [(x - .7, sy * 64.57, WALK_Z), (x + .7, sy * 64.57, WALK_Z), (x + .7, sy * 64.57, WALK_Z + 2.1), (x - .7, sy * 64.57, WALK_Z + 2.1)], nm, 4)
    # lounges' glass behind the VIP rows, the balcony's front (lower ribbon), its glass, the upper ring's front
    wall(bm, [V(-ML, 74.2), V(ML, 74.2)], 14.5, 15.4, 5, inn(nm)); wall(bm, [V(-ML, 74.2), V(ML, 74.2)], 10.0, 15.4, 5, inn(nm))
    floor_strip(bm, [V(-ML, 68.2), V(ML, 68.2)], [V(-ML, 74.2), V(ML, 74.2)], 15.35, 4, -UPV)
    wall(bm, [V(-ML, 68.2), V(ML, 68.2)], 15.3, 16.6, 10, inn(nm))
    for xa, xb, bx, rp_ in ((-ML, -13.2, BOX_LOWER, 17.6), (-13.2, 13.2, BOX_MATCH, 26.4), (13.2, ML, BOX_LOWER, 17.6)):      # the score in the middle (Commons, interior)
        led([V(xa, 68.12), V(xb, 68.12)], 15.4, 16.5, inn(nm), bx, rp_)
    wall(bm, [V(-ML, 72.0), V(ML, 72.0)], 16.6, 19.0, 5, inn(nm))
    floor_strip(bm, [V(-ML, 69.5), V(ML, 69.5)], [V(-ML, 74), V(ML, 74)], 18.7, 4, -UPV)
    for x in range(-60, 61, 12):
        tube(bm, V(x, 72.2, 16), V(x, 72.2, 18.8), .25, 1, 6, step=9)
# the upper ring's front: cream with the ribbon on it, round W, N, E; in the south the Kop's rows run through it
us, seg = up_pts(-.1), []
for i in range(UP.N):
    for s in range(4):
        a, b = UP.P(i, s / 4, -.1), UP.P(i, (s + 1) / 4, -.1); m = (a + b) / 2
        if m.x < -66.5:
            continue
        nm = -UP.out(i, (s + .5) / 4)
        face(bm, [(a.x, a.y, 18.7), (b.x, b.y, 18.7), (b.x, b.y, 20.1), (a.x, a.y, 20.1)], nm, 0)
        face(bm, [(a.x, a.y, 20.1), (b.x, b.y, 20.1), (b.x - nm.x * .6, b.y - nm.y * .6, 20.1), (a.x - nm.x * .6, a.y - nm.y * .6, 20.1)], UPV, 0)
        tube(bm, Vector((a.x, a.y, 20.9)), Vector((b.x, b.y, 20.9)), .04, 9, 5, step=9)
        tube(bm, Vector((a.x, a.y, 20.1)), Vector((a.x, a.y, 20.9)), .03, 9, 4, step=9)
        c, e_ = a - nm * 8, b - nm * 8
        face(bm, [(a.x, a.y, 18.7), (b.x, b.y, 18.7), (e_.x, e_.y, 21.5), (c.x, c.y, 21.5)], -UPV, 4)
rib_pts = [p for p in [UP.P(i, s / 6, -.2) for i in range(UP.N) for s in range(6)]]
k0 = next(k for k in range(len(rib_pts)) if rib_pts[k].x >= -66.5 and rib_pts[k - 1].x < -66.5)
rib_pts = rib_pts[k0:] + rib_pts[:k0]
rib_pts = [p for p in rib_pts if p.x >= -66.5]
led(rib_pts, 18.8, 20.0, inw, BOX_UPPER, 17.6)
# the ends' fascia: cream, LED on it for the Africa Cup (photo 11), the soffit, the lounges' dark glass behind the lower tier
for sx in (-1, 1):
    nm = Vector((-sx, 0, 0)); V = lambda y, x=65.2: Vector((sx * x, y, 0))
    ya = [V(-53), V(53)] if sx < 0 else [V(53), V(-53)]
    wall(bm, ya, 10.45, 11.75, 0, inn(nm))
    led([V(-52.5, 65.1), V(52.5, 65.1)], 10.6, 11.7, inn(nm), BOX_LOWER, 17.6)
    floor_strip(bm, [V(-53, 65.2), V(53, 65.2)], [V(-53, 65.8), V(53, 65.8)], 11.75, 0, UPV)
    floor_strip(bm, [V(-53), V(53)], [V(-66, 77.2), V(66, 77.2)], 10.45, 4, -UPV, zb=12.5)
    wall(bm, [V(-62, 76.9), V(62, 76.9)], WALK_Z, 12.6, 5, inn(nm))
    tube(bm, V(-53, 65.4) + UPV * 12.5, V(53, 65.4) + UPV * 12.5, .04, 9, 5, step=9)
    # the slanting walls by the corners, dark (photos 5, 8)
    for sy in (-1, 1):
        q = [(sx * 65.2, sy * 53, 10.45), (sx * 67.3, sy * 69.3, 14.6), (sx * 67.3, sy * 69.3, 20.1), (sx * 65.2, sy * 53, 11.75)]
        face(bm, q, Vector((-sx, 0, 0)), 3); face(bm, [(x + sx * .5, y, z) for x, y, z in q], Vector((sx, 0, 0)), 3)
        face(bm, [q[3], q[2], (q[2][0] + sx * .5, q[2][1], q[2][2]), (q[3][0] + sx * .5, q[3][1], q[3][2])], UPV, 3)
        face(bm, [(sx * 66.0, sy * 66.1, WALK_Z), (sx * 67.3, sy * 69.3, 14.6), (sx * 66.6, sy * 75, 15), (sx * 66.6, sy * 75, WALK_Z)], Vector((-sx, 0, 0)), 3)
    if sx > 0:                                                             # the north: the skyboxes' balcony and its glass
        wall(bm, [V(-50, 76.9), V(50, 76.9)], 16.2, 18.0, 0, inn(nm))
        wall(bm, [V(-52, 79.4), V(52, 79.4)], 16.8, 20.4, 5, inn(nm))
# a rail and a low wall behind the last row of the upper ring
def up_back(i):
    c, nm = UP.n[i]
    p = c + nm * 1.0
    k = 0
    while k < UR_E and not up_gone(c + nm * (0.5 + 0.8 * k), k):
        k += 1
    return k
top = [(UP.P(i, 0, 0.5 + 0.8 * up_back(i)), UZ - .6 + UR * (up_back(i) - 1)) for i in range(UP.N)]; top.append(top[0])
for (a, za), (b, zb) in zip(top, top[1:]):
    nm = inw((a + b) / 2)
    face(bm, [(a.x, a.y, za), (b.x, b.y, zb), (b.x, b.y, zb + 1.1), (a.x, a.y, za + 1.1)], nm, 0)
    face(bm, [(a.x, a.y, za - 4), (b.x, b.y, zb - 4), (b.x, b.y, zb + 1.1), (a.x, a.y, za + 1.1)], -nm, 1)
    for off, dz in ((0, 2.4),):
        tube(bm, a + UPV * (za + dz), b + UPV * (zb + dz), .05, 10, 4, step=9)
new_obj('Walls', bm, '02_Bowl', WM)
new_obj('Glass_Front', gl, '02_Bowl', [clear_glass])
# the underside of the bowl from outside: a dark back wall under the upper ring
bm = bmesh.new()
bo = [UP.P(i, 0, 32.0) for i in range(UP.N)]; bo.append(bo[0])
wall(bm, bo, 3.0, 34.0, 0, lambda p: -inw(p), step=8)
wall(bm, [p * 1.01 for p in bo], 8.0, 11.5, 1, lambda p: -inw(p), step=8)
new_obj('Bowl_Back', bm, '05_Outside', [cream_dark, glass_dk])

# ================================================================ the benches, the tunnel (west; Commons, no 46)
bm, gl = bmesh.new(), bmesh.new()
for sx in (-1, 1):
    x0, x1 = sorted((sx * 2.9, sx * 15.4))
    abox(bm, x0, x1, 42.6, 46.2, 0, .2, 0); abox(bm, x0, x1, 46.0, 46.3, 0, 3.1, 1)
    for row, (yy, zz) in enumerate(((43.6, .2), (44.9, .55))):
        if row: abox(bm, x0, x1, 44.4, 46.0, .2, .55, 0)
        for q in range(int((x1 - x0 - .6) / .62)):
            c = Vector((x0 + .6 + q * .62, yy, zz))
            obox(bm, c + UPV * .42, Vector((1, 0, 0)), Vector((0, 1, 0)), UPV, .27, .25, .06, 2)
            obox(bm, c + Vector((0, .26, .85)), Vector((1, 0, 0)), Vector((0, 1, 0)), UPV, .27, .05, .42, 2)
            obox(bm, c + UPV * .2, Vector((1, 0, 0)), Vector((0, 1, 0)), UPV, .08, .2, .2, 3)
    q_ = [(x0, 43.2, 2.5), (x1, 43.2, 2.5), (x1, 46.2, 3.1), (x0, 46.2, 3.1)]
    face(gl, q_, UPV, 0); face(gl, [(x, y, z - .06) for x, y, z in q_], -UPV, 0)
    for k in range(11):
        x = x0 + (x1 - x0) * k / 10
        tube(bm, Vector((x, 43.2, 2.52)), Vector((x, 46.2, 3.12)), .05, 4, 5, step=9)
        # the folded triangles behind the roof
        if k < 10:
            xa, xb = x, x0 + (x1 - x0) * (k + 1) / 10; xm = (xa + xb) / 2
            for tri_ in (((xa, 46.2, 3.1), (xb, 46.2, 3.1), (xm, 46.9, 3.75)), ((xa, 46.2, 3.1), (xm, 46.9, 3.75), (xa, 47.7, 3.2)), ((xb, 46.2, 3.1), (xb, 47.7, 3.2), (xm, 46.9, 3.75)), ((xa, 47.7, 3.2), (xm, 46.9, 3.75), (xb, 47.7, 3.2))):
                face(bm, tri_, UPV, 4)
    for xe in (x0, x1):
        for sgn in (-1, 1):
            face(bm, [(xe + sgn * .06, 43.0, 0), (xe + sgn * .06, 47.6, 0), (xe + sgn * .06, 47.6, 3.0), (xe + sgn * .06, 43.0, 2.4)], Vector((sgn, 0, 0)), 5, [(0, 0), (2.3, 0), (2.3, 1.5), (0, 1.2)])
    # the fourth official's box beside them, on wheels: a sloping roof, red seats
    bx = sx * 19.0
    for s2 in (-1.3, 1.3):
        tube(bm, Vector((bx + s2, 41.4, 0)), Vector((bx + s2, 40.6, 2.3)), .07, 4, 6); tube(bm, Vector((bx + s2, 42.2, 0)), Vector((bx + s2, 42.2, 2.0)), .07, 4, 6)
    face(bm, [(bx - 1.4, 40.4, 2.35), (bx + 1.4, 40.4, 2.35), (bx + 1.4, 42.3, 2.0), (bx - 1.4, 42.3, 2.0)], UPV, 4)
    for q in range(4):
        obox(bm, Vector((bx - .95 + .63 * q, 41.7, .5)), Vector((1, 0, 0)), Vector((0, 1, 0)), UPV, .27, .25, .06, 2)
        obox(bm, Vector((bx - .95 + .63 * q, 41.98, .9)), Vector((1, 0, 0)), Vector((0, 1, 0)), UPV, .27, .05, .4, 2)
face(bm, [(-2.9, 49.0, 0), (2.9, 49.0, 0), (2.9, 49.0, 3.1), (-2.9, 49.0, 3.1)], Vector((0, -1, 0)), 3)
for sg in (-1, 1):
    face(bm, [(sg * 2.9, 42.4, 0), (sg * 2.9, 49.2, 0), (sg * 2.9, 49.2, 4.6), (sg * 2.9, 46.2, 3.2), (sg * 2.9, 42.4, 2.4)], Vector((-sg, 0, 0)), 5, [(0, 0), (3.4, 0), (3.4, 2.3), (1.9, 1.6), (0, 1.2)])
    face(bm, [(sg * 15.8, 42.4, 0), (sg * 15.8, 48.5, 0), (sg * 15.8, 48.5, 4.2), (sg * 15.8, 42.4, 2.3)], Vector((-sg, 0, 0)), 1)
    face(bm, [(sg * 15.8, 46.35, 0), (sg * 2.9, 46.35, 0), (sg * 2.9, 46.35, 3.2), (sg * 15.8, 46.35, 3.2)], Vector((0, -1, 0)), 1)
    face(bm, [(sg * 15.8, 46.3, 3.15), (sg * 2.9, 46.3, 3.15), (sg * 2.9, 48.6, 3.3), (sg * 15.8, 48.6, 3.3)], UPV, 4)
for k in range(3):                                                         # the folded white roof over the tunnel
    xa, xb = -2.9 + 5.8 * k / 3, -2.9 + 5.8 * (k + 1) / 3; xm = (xa + xb) / 2
    face(bm, [(xa, 44.5, 3.1), (xm, 45.0, 3.8), (xm, 50.5, 4.6), (xa, 50.5, 3.9)], UPV, 1); face(bm, [(xm, 45.0, 3.8), (xb, 44.5, 3.1), (xb, 50.5, 3.9), (xm, 50.5, 4.6)], UPV, 1)
    face(bm, [(xa, 44.5, 3.1), (xb, 44.5, 3.1), (xm, 45.0, 3.8)], Vector((0, -1, 0)), 1)
face(bm, [(-2.9, 44.5, 3.1), (2.9, 44.5, 3.1), (2.9, 50.5, 3.1), (-2.9, 50.5, 3.1)], -UPV, 1)
new_obj('Benches', bm, '03_Seats', [cream_dark, white_p, seat_cols[MAROON], gap_dk, steel_lt, zellige])
new_obj('Bench_Glass', gl, '02_Bowl', [clear_glass])

# the LED boards: two rows, on the grass and behind it on the stands' wall (Commons, interior); none by the benches
bm = bmesh.new()
BX, BY = 56.1, 38.3


def board(a, b, nm, z0, h, u0):
    L = (b - a).length; n = max(1, math.ceil(L / 4)); r = nm.cross(UPV) * -1
    if (b - a).dot((-nm).cross(UPV)) < 0:
        a, b = b, a
    for k in range(n):
        p, q = a.lerp(b, k / n), a.lerp(b, (k + 1) / n)
        ua, ub = (u0 + L * k / n) / 48, (u0 + L * (k + 1) / n) / 48
        face(bm, [p + UPV * z0, q + UPV * z0, q + UPV * (z0 + h), p + UPV * (z0 + h)], nm, 0, [(ua, 0), (ub, 0), (ub, 1), (ua, 1)])
        o = -nm * .25
        face(bm, [p + o + UPV * z0, q + o + UPV * z0, q + o + UPV * (z0 + h), p + o + UPV * (z0 + h)], -nm, 1)
        face(bm, [p + UPV * (z0 + h), q + UPV * (z0 + h), q + o + UPV * (z0 + h), p + o + UPV * (z0 + h)], UPV, 1)


V = lambda x, y, z=0: Vector((x, y, z))
for a, b, nm in ((V(-54, -BY), V(54, -BY), V(0, 1)), (V(-BX, -37), V(-BX, 24), V(1, 0)), (V(BX, -37), V(BX, 34), V(-1, 0))):
    board(a, b, nm, 0.0, .95, 0)
for a, b, nm in ((V(-50, -42.45), V(50, -42.45), V(0, 1)), (V(-58.3, -25), V(-58.3, 24), V(1, 0)), (V(61.7, -25), V(61.7, 25), V(-1, 0))):
    board(a, b, nm, 1.05, .95, 0)
new_obj('Boards', bm, '02_Bowl', [boards_mat, steel_dk])

# ================================================================ the roof
# the opening 117 x 80.6 m (OSM; aerial photo) at 59.5 m (ends) to 61.5 m (sides);
# the clear ring 12.3 m wide, the white roof out to 105 x 92.6, then the facade's
# shell over the edge to its widest, 147 x 131 m at 32 m
NR = 120


def sq(a, b, n, th):
    # a superellipse with even spacing by angle
    c, s = math.cos(th), math.sin(th)
    r = (abs(c / a) ** n + abs(s / b) ** n) ** (-1 / n)
    return Vector((r * c, r * s, 0))


RING = [2 * math.pi * k / NR for k in range(NR)]
side_w = lambda th: math.sin(th) ** 2                                       # 1 on the long sides


def rp(a, b, n, ze, zs):
    return [sq(a, b, n, th) + UPV * (ze + (zs - ze) * side_w(th)) for th in RING]


def band(bm, A, B, mat, want, su=1, sv=1, uv=None):
    n = len(A)
    for k in range(n):
        j = (k + 1) % n
        for a in range(su):
            for c in range(sv):
                g = lambda x, y: (A[k].lerp(A[j], x)).lerp(B[k].lerp(B[j], x), y)
                q = [g(a / su, c / sv), g((a + 1) / su, c / sv), g((a + 1) / su, (c + 1) / sv), g(a / su, (c + 1) / sv)]
                face(bm, q, want, mat, uv(k, q) if uv else None)


O_IN, O_CL, O_WH = rp(58.4, 40.3, 5.0, 59.5, 61.5), rp(70.6, 53.0, 4.2, 58.4, 60.2), rp(104.9, 92.6, 2.9, 52.5, 58.0)
uvp = lambda k, q: [(p.x / 4, p.y / 4) for p in q]
bm = bmesh.new(); band(bm, O_CL, O_WH, 0, UPV, 1, 4); new_obj('Roof_Top', bm, '04_Roof', [roofw])
bm = bmesh.new(); band(bm, [p - UPV * .5 for p in O_CL], [p - UPV * .5 for p in O_WH], 0, -UPV, 2, 6, uvp)
new_obj('Roof_Under', bm, '04_Roof', [ceil])
bm = bmesh.new()
band(bm, O_IN, O_CL, 0, UPV, 1, 3, lambda k, q: [(k / 1.0 + (0, 1, 1, 0)[e], (q[e].xy.length) / 3.0) for e in range(4)])
new_obj('Roof_Clear', bm, '04_Roof', [panel])
# the trusses: 60 radial ones, the ring truss round the clear roof, rings of purlins, the lamps' walkway
bm = bmesh.new()
C_IN = rp(66, 48.2, 4.4, 54.2, 56.6); C_LIGHT = rp(79.0, 63.5, 3.6, 51.6, 53.8); C_OUT = rp(116.5, 115, 3.4, 45.0, 49.0)
C_MID = rp(92, 78, 3.1, 49.8, 52.4)
at = lambda R, k: R[k % NR]
for k in range(0, NR, 2):
    t_in, t_out = at(O_CL, k) - UPV * .7, at(O_WH, k) - UPV * .7
    clr = abs(math.sin(RING[k] + math.atan2(62.8, 99))) > .24                  # clear of the screens
    tube(bm, at(C_IN, k) + UPV * 2.4, (at(C_IN, k) + UPV * 2.4).lerp(at(C_OUT, k), 1.0 if clr else .42), .42, 0, 4, step=12); tube(bm, t_in, t_out, .28, 0, 4, step=12)
    chain = [(at(C_IN, k).lerp(at(C_OUT, k), f), t_in.lerp(t_out, f)) for f in ((0, .2, .4, .6, .8) if clr else (0, .2, .4))]
    for a, (lo, hi) in enumerate(chain):
        tube(bm, lo, hi, .16, 0, 4, step=12)
        if a + 1 < len(chain):
            tube(bm, chain[a + 1][0], hi, .16, 0, 4, step=12)
    tube(bm, at(O_IN, k) - UPV * .3, t_in, .16, 1, 4, step=12)               # the clear ring's ribs
    tube(bm, at(C_IN, k), at(O_IN, k).lerp(t_in, .4), .16, 1, 4, step=12)
    for j in (k + 1,):
        tube(bm, at(C_IN, k), at(O_CL, j) - UPV * .7, .14, 1, 4, step=12); tube(bm, at(O_CL, j) - UPV * .7, at(C_IN, k + 2), .14, 1, 4, step=12)
    if clr:
        tube(bm, at(C_MID, k), at(C_IN, k + 2).lerp(at(C_OUT, k + 2), .75), .16, 0, 4, step=14)
    # the columns behind the last row up to the trusses, the raking struts (photos 5, 9)
    foot = Vector((at(C_OUT, k).x, at(C_OUT, k).y, 34.0 + 5 * side_w(RING[k])))
    tube(bm, foot, at(C_OUT, k) + UPV * 3.0, .40, 0, 6, step=9)
    if abs(math.sin(RING[k] + math.atan2(62.8, 99))) > .24:                  # none before the screens
        tube(bm, foot + UPV * 2, at(C_IN, k).lerp(at(C_OUT, k), .72), .22, 0, 4, step=14)
for R, r, m in ((C_IN, .3, 1), (C_LIGHT, .16, 0), (C_MID, .2, 0), (C_OUT, .26, 0), ([p - UPV * .7 for p in O_CL], .24, 1), (O_IN, .22, 1), ([p + UPV * -8 for p in C_OUT], .18, 0)):
    for k in range(NR):
        if R is C_MID and abs(math.sin(RING[k] + math.atan2(62.8, 99))) < .26:
            continue
        tube(bm, at(R, k), at(R, k + 1), r, m, 5, step=12)
for f in (.15, .3, .45, .6, .75, .9):                                         # purlins
    for k in range(NR):
        tube(bm, (at(O_CL, k)).lerp(at(O_WH, k), f) - UPV * .8, (at(O_CL, k + 1)).lerp(at(O_WH, k + 1), f) - UPV * .8, .1, 0, 4, step=12)
for k in range(0, NR, 4):                                                     # walkway hangers, the line arrays
    tube(bm, at(C_LIGHT, k), at(C_IN, k).lerp(at(C_OUT, k), .3) + UPV * 1.5, .08, 0, 4, step=12)
band(bm, [p + UPV * .15 for p in rp(79.6, 64.1, 3.6, 51.6, 53.8)], rp(81.0, 65.5, 3.6, 51.75, 53.95), 2, -UPV)
for k in range(0, NR, 8):
    p = at(C_LIGHT, k); o = Vector((p.x, p.y, 0)).normalized(); t = Vector((-o.y, o.x, 0))
    for q in range(8):
        obox(bm, p - o * (.6 - .03 * q * q) * -1 + UPV * (-1.0 - .42 * q), t, o, UPV, .55, .35, .19, 2)
new_obj('Trusses', bm, '04_Roof', [steel, steel_lt, steel_dk])
bm = bmesh.new()
for k in range(NR * 2):                                                        # the floodlights, a row right round
    f = k / 2; a, b = at(C_LIGHT, int(f)), at(C_LIGHT, int(f) + 1); p = a.lerp(b, f % 1)
    o = Vector((p.x, p.y, 0)).normalized(); fw = (-o * .75 - UPV).normalized(); s_ = Vector((-o.y, o.x, 0)); u_ = s_.cross(fw)
    c = p - o * .4 + UPV * .2
    face(bm, [c - s_ * .45 - u_ * .4, c + s_ * .45 - u_ * .4, c + s_ * .45 + u_ * .4, c - s_ * .45 + u_ * .4], fw, 0)
    obox(bm, c - fw * .15, fw, s_, u_, .12, .45, .4, 1)
new_obj('Floodlights', bm, '04_Roof', [lamp, steel_dk])
# the LED ring under the trusses, its upper edge at the ring truss, leaning out
# and down 30 degrees (photos 9-12): 272 panels of 5.9 m, dark gaps between them
# that widen outwards in the corners (photo 10). Its middle line is 431 m long:
# 2,543 m2 of LED (Absen: 2,570). The words over both ends, the score over both sides
back_bm = bmesh.new()
NPAN, PAN_H, TILT = 272, 5.9, math.radians(30)
ND = 2880
mid_ = [sq(68.8, 51.1, 4.3, 2 * math.pi * k / ND) for k in range(ND + 1)]
cum_ = [0.0]
for a, b in zip(mid_, mid_[1:]):
    cum_.append(cum_[-1] + (b - a).length)
RING_LEN = cum_[-1]
print('LED RING %.1f m, %.0f m2' % (RING_LEN, RING_LEN * PAN_H))


def ring_at(s_):
    s_ %= RING_LEN
    k = min(ND - 1, bisect.bisect_right(cum_, s_) - 1)
    f = (s_ - cum_[k]) / (cum_[k + 1] - cum_[k])
    p = mid_[k].lerp(mid_[k + 1], f)
    tg = (mid_[(k + 2) % ND] - mid_[(k - 1) % ND]).normalized()
    return p, tg, Vector((tg.y, -tg.x, 0))                                      # the point, along the ring (anticlockwise), outwards


SP_ = RING_LEN / NPAN
out_edge = []
for k in range(NPAN):
    s_ = (k + .5) * SP_
    p, tg, o = ring_at(s_)
    th = math.atan2(p.y, p.x); zc = 52.6 + 2.4 * side_w(th)
    turn = abs(math.asin(max(-1, min(1, ring_at(s_ + SP_ / 2)[1].cross(ring_at(s_ - SP_ / 2)[1]).z))))
    hw = SP_ / 2 - math.tan(turn / 2) * PAN_H / 2 * math.cos(TILT) - .045      # as wide as the inner edge leaves room for
    dn = o * math.cos(TILT) - UPV * math.sin(TILT)                              # down the panel, outwards
    nm = (-o * math.sin(TILT) - UPV * math.cos(TILT)).normalized()              # its face: down and inwards
    c = p + UPV * zc
    # which picture: s from the north's middle; a quarter each, the pictures' middles on the axes
    q_ = (s_ / RING_LEN * 4 + .5) % 4; pic = int(q_); f = q_ - pic
    u0, v0, u1, v1 = BOX_SCORE if pic % 2 else BOX_WORDS
    df = hw / (RING_LEN / 4)
    g = lambda x, y, d=0: c + tg * x - dn * y + nm * d
    ul, ur = 1 - (f + df), 1 - (f - df)                                         # read from inside, against the ring
    face(RIB, [g(hw, -PAN_H / 2, .02), g(-hw, -PAN_H / 2, .02), g(-hw, PAN_H / 2, .02), g(hw, PAN_H / 2, .02)], nm, 0,
         [(u0 + (u1 - u0) * ul, v0), (u0 + (u1 - u0) * ur, v0), (u0 + (u1 - u0) * ur, v1), (u0 + (u1 - u0) * ul, v1)])
    obox(back_bm, c - nm * .1, tg, dn, nm, hw + .015, PAN_H / 2 + .03, .1, 0)
    out_edge.append(g(0, -PAN_H / 2, -.25))
    if k % 4 == 0:                                                              # the bars out to the lamps' walkway (photos 9, 12)
        lp = min(range(NR), key=lambda m_: (C_LIGHT[m_] - c - o * 8).length)
        tube(back_bm, g(0, PAN_H / 2, -.3), g(0, -PAN_H / 2, -.3), .09, 0, 4, step=9)
        tube(back_bm, g(0, -PAN_H / 2, -.3), C_LIGHT[lp], .09, 0, 4, step=12)
for a, b in zip(out_edge, out_edge[1:] + out_edge[:1]):
    tube(back_bm, a, b, .08, 0, 4, step=9)
# the two screens, north-east and south-west: 21.6 x 11.25 m, leaning forward (measured: the foot at 38.4 m)
SW_, SH_ = 21.6, 11.25
for sx, sy in ((-1, 1), (1, -1)):
    c = Vector((sx * 99.0, sy * 62.8, 38.4)); n_ = Vector((-sx * .75, -sy * .66, 0)).normalized(); t = (-n_).cross(UPV); up_ = (UPV + n_ * .19).normalized()
    fn = t.cross(up_).normalized()
    if fn.dot(n_) < 0:
        fn = -fn
    g = lambda x, y, d=0: c + t * x + up_ * y + fn * d
    u0, v0, u1, v1 = BOX_SCREEN
    face(RIB, [g(-SW_ / 2, 0), g(SW_ / 2, 0), g(SW_ / 2, SH_), g(-SW_ / 2, SH_)], fn, 0, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    obox(back_bm, g(0, SH_ / 2, -.36), fn, t, up_, .32, SW_ / 2 + .12, SH_ / 2 + .12, 0)
    for x in (-SW_ / 2 - .1, SW_ / 2 + .1):                                     # a thin black frame standing out round it
        obox(back_bm, g(x, SH_ / 2, -.1), fn, t, up_, .22, .1, SH_ / 2 + .2, 0)
    for y in (-.1, SH_ + .1):
        obox(back_bm, g(0, y, -.1), fn, t, up_, .22, SW_ / 2 + .2, .1, 0)
    # its back: a lattice of steel with a walkway, hung from the roof
    for x in (-9, -4.5, 0, 4.5, 9):
        tube(back_bm, g(x, -.2, -1.5), g(x, SH_ + .3, -1.5), .13, 0, 5, step=14)
        for y in (.3, SH_ / 2, SH_ - .3):
            tube(back_bm, g(x, y, -.6), g(x, y, -1.5), .09, 0, 4, step=9)
        tube(back_bm, g(x, SH_ + .3, -1.5), g(x, SH_ + 2.4, -1.5), .13, 0, 5, step=9)
        if x < 9:
            tube(back_bm, g(x, .3, -1.5), g(x + 4.5, SH_ - .3, -1.5), .07, 0, 4, step=14)
    for y in (0, SH_ / 2, SH_):
        tube(back_bm, g(-9, y, -1.5), g(9, y, -1.5), .1, 0, 4, step=14)
    tube(back_bm, g(-SW_ / 2, SH_ + .25, -.4), g(SW_ / 2, SH_ + .25, -.4), .2, 0, 6, step=14)
new_obj('LED_Back', back_bm, '04_Roof', [steel_dk])
live = principled('M_LiveScreen', (1, 1, 1), 0.4, (0.35, 0.02, 0.04), 1.5)
SCREEN_FACES = [new_obj('ScreenFace_0', RIB, '04_Roof', [live])]

# ================================================================ the facade: 19,200 champagne aluminium triangles
# 60 bays of two columns, 80 rows of triangles over the edge: every other vertex
# stands out, so the facets fold into the long lenses of the photos (6, 7), and
# a triangle of each is cut open
FC, FR = 120, 80


def shell(th, t):
    # t 0 at the foot, 1 at the white roof's edge
    w = side_w(th)
    ze, zs, zm = 52.5 + (58.0 - 52.5) * w, 0, 32.0
    foot = 10.5 - 1.5 * math.cos(4 * th) + (2.6 if abs(math.sin(th)) > .93 else 0) * (abs(math.sin(th)) - .93) / .07
    if t < .42:
        s = t / .42; k = 1 - .14 * (1 - s) ** 1.8; z = foot + (zm - foot) * s
        p = sq(147.0, 131.0, 2.35, th) * k
    else:
        a = (t - .42) / .58 * math.pi / 2
        o, i = sq(147.0, 131.0, 2.35, th), sq(104.9, 92.6, 2.9, th)
        p = i + (o - i) * math.cos(a); z = zm + (ze - zm) * math.sin(a)
    return Vector((p.x, p.y, z))


bm = bmesh.new()
GRID, NORM = [], []
for c in range(FC):
    th = 2 * math.pi * c / FC
    col = [shell(th, r / FR) for r in range(FR + 1)]; GRID.append(col); n_ = []
    for r in range(FR + 1):
        e = 1e-3; tu = shell(th + e, r / FR) - shell(th - e, r / FR); tv = shell(th, min(1, r / FR + e)) - shell(th, max(0, r / FR - e))
        n_.append(tu.cross(tv).normalized())
    NORM.append(n_)


def gp(c, r):
    c %= FC
    out = 1.0 if ((r % 4 == 0 and c % 2 == 0) or (r % 4 == 2 and c % 2 == 1)) else (-.55 if r % 2 == 0 else .1)
    return GRID[c][r] + NORM[c][r] * out


def tri_cut(a, b, c_, want, mat, cut):
    if not cut:
        face(bm, [a, b, c_], want, mat); return
    m = (a + b + c_) / 3
    ia, ib, ic = (m + (p - m) * .62 for p in (a, b, c_))
    for p, q, ip, iq in ((a, b, ia, ib), (b, c_, ib, ic), (c_, a, ic, ia)):
        face(bm, [p, q, iq, ip], want, mat)


for c in range(FC):
    for r in range(FR):
        a, b, cc, d = gp(c, r), gp(c + 1, r), gp(c + 1, r + 1), gp(c, r + 1)
        want = (NORM[c][r] + NORM[(c + 1) % FC][r])
        kind = (r // 2 + c) % 2
        h = (c * 7 + r * 3) % 5
        mt = 0 if r % 4 < 2 else (2 if h < 3 else 1)
        if (r % 2 == 0) == (kind == 0):
            t1, t2 = (a, b, cc), (a, cc, d)
        else:
            t1, t2 = (a, b, d), (b, cc, d)
        tri_cut(*t1, want, mt, r % 2 == 0); tri_cut(*t2, want, (mt + 1) % 3 if r % 4 < 2 else mt, r % 2 == 1 and kind == 0)
for m_ in (champ, champ2, champ3):
    m_.use_backface_culling = True                                            # from inside the dark lining shows instead
facade = new_obj('Facade', bm, '05_Outside', [champ, champ2, champ3])
# the lining seen from the stands: dark, with the cut-outs as slits of light (photo 5)
def slit(y, x):
    r = (y // 64) % 4; xx = (x + (r % 2) * 256) % 512; yy = y % 64
    return np.where((yy > 18) & (yy < 40) & (xx > 32) & (xx < 352 - 5 * yy + 44 * r), 0.0, 1.0)


lining = alpha_material('M_Lining', mask_rgba('rb_lining', 256, 512, (0.075, 0.066, 0.06), slit), 0.9)
lb = bmesh.new()
for c in range(FC):
    for r in range(0, FR, 4):
        q = [GRID[c][r] - NORM[c][r] * 1.0, GRID[(c + 1) % FC][r] - NORM[(c + 1) % FC][r] * 1.0, GRID[(c + 1) % FC][r + 4] - NORM[(c + 1) % FC][r + 4] * 1.0, GRID[c][r + 4] - NORM[c][r + 4] * 1.0]
        face(lb, q, -NORM[c][r], 0, [(c, r / 8), (c + 1, r / 8), (c + 1, r / 8 + .5), (c, r / 8 + .5)])
new_obj('Lining', lb, '05_Outside', [lining])
# behind it the steel: a ring every ten rows, uprights, and the raking columns under it
bm = bmesh.new()
for r in range(0, FR + 1, 10):
    for c in range(0, FC, 2):
        tube(bm, GRID[c][r] - NORM[c][r] * 1.4, GRID[(c + 2) % FC][r] - NORM[(c + 2) % FC][r] * 1.4, .16, 0, 4, step=30)
for c in range(0, FC, 2):
    for r in range(0, FR, 5):
        tube(bm, GRID[c][r] - NORM[c][r] * 1.4, GRID[c][r + 5] - NORM[c][r + 5] * 1.4, .2, 0, 4, step=30)
    f = GRID[c][0]; o = Vector((f.x, f.y, 0)).normalized()
    b_ = Vector((f.x, f.y, 8.0)) - o * 4.5
    tube(bm, b_, f - UPV * -.5, .5, 0, 8, step=9)
    box(bm, (b_.x, b_.y), (o.x, o.y), .9, (-o.y, o.x), .9, 7.9, 9.4, 1)
new_obj('Facade_Steel', bm, '05_Outside', [steel, cream_dark])

# ================================================================ outside: the podium with its steps, the entrance roofs, the ground
STREET_Z = 3.3
bm = bmesh.new()
pod = [sq(130, 115, 2.35, th) for th in RING]; pin = [sq(104, 94, 2.8, th) for th in RING]
band(bm, [p + UPV * 8 for p in pin], [p + UPV * 8 for p in pod], 0, UPV, 1, 3)
for k in range(NR):                                                            # sixteen flights between walls
    j = (k + 1) % NR
    a, b = pod[k], pod[j]; o = Vector((a.x + b.x, a.y + b.y, 0)).normalized()
    if k % 8 < 5:
        for s in range(10):
            z1 = 8 - (8 - STREET_Z) * s / 10; z0_ = 8 - (8 - STREET_Z) * (s + 1) / 10
            p, q = a + o * (s * .9), b + o * (s * .9); p2, q2 = a + o * ((s + 1) * .9), b + o * ((s + 1) * .9)
            face(bm, [p + UPV * z0_, q + UPV * z0_, q + UPV * z1, p + UPV * z1], o, 1); face(bm, [p + UPV * z0_, q + UPV * z0_, q2 + UPV * z0_, p2 + UPV * z0_], UPV, 0)
    else:
        face(bm, [a + UPV * STREET_Z, b + UPV * STREET_Z, b + UPV * 8, a + UPV * 8], o, 2)
    tube(bm, a + UPV * 9.1, b + UPV * 9.1, .05, 3, 4, step=9)
new_obj('Podium', bm, '05_Outside', [principled('M_Paving', (0.50, 0.45, 0.375), 0.9), principled('M_Step', (0.60, 0.56, 0.49), 0.9), cream, brass])
bm = bmesh.new()
for cpts in OSM['canopies']:                                                   # the folded white roofs of the entrances (photo 6)
    p = [Vector((x, y, 0)) for x, y in (cpts[:-1] if cpts[0] == cpts[-1] else cpts)]
    c = sum(p, Vector()) / len(p)
    far = max(p, key=lambda q: (q - c).length); ax = (far - c).normalized(); sd = Vector((-ax.y, ax.x, 0))
    L = max(abs((q - c).dot(ax)) for q in p); n = 8
    for k in range(n):
        ra, rb = -L + 2 * L * k / n, -L + 2 * L * (k + 1) / n
        wa, wb = (3.6 * min(1, 1.15 - abs(ra) / L + .25) for ra in (ra, rb))
        za, zb = STREET_Z + (4.6 if k % 2 else 3.9), STREET_Z + (3.9 if k % 2 else 4.6)
        for sg in (-1, 1):
            q = [c + ax * ra + UPV * (za + .5), c + ax * rb + UPV * (zb + .5), c + ax * rb + sd * sg * wb + UPV * zb, c + ax * ra + sd * sg * wa + UPV * za]
            face(bm, q, UPV, 0); face(bm, [v - UPV * .25 for v in q], -UPV, 0)
        tube(bm, c + ax * ra + UPV * STREET_Z, c + ax * ra + UPV * (za + .4), .18, 0, 6, step=9)
        box(bm, (c + ax * ((ra + rb) / 2)), ax, .9, sd, .5, STREET_Z, STREET_Z + 2.6, 1)
for fp in OSM['fences']:                                                       # the gold-brown fences
    for (x0, y0), (x1, y1) in zip(fp, fp[1:]):
        if max(abs(x0), abs(x1)) > 190 or max(abs(y0), abs(y1)) > 185 or math.hypot(x1 - x0, y1 - y0) > 200:
            continue
        a, b = Vector((x0, y0, STREET_Z)), Vector((x1, y1, STREET_Z)); d = b - a
        sd = Vector((-d.y, d.x, 0)).normalized()
        for w in (-1, 1):
            face(bm, [a, b, b + UPV * 2.4, a + UPV * 2.4], sd * w, 2)
# the tall lamps of the esplanade (photos 6, 7)
for k in range(40):
    th = 2 * math.pi * k / 40; p = sq(163, 147, 2.4, th)
    tube(bm, p + UPV * STREET_Z, p + UPV * (STREET_Z + (24 if k % 4 == 0 else 12)), .14, 1, 5, step=14)
    zt = STREET_Z + (24 if k % 4 == 0 else 12)
    for q in range(6):
        a = math.pi * q / 3
        obox(bm, p + Vector((math.cos(a) * .9, math.sin(a) * .9, zt)), Vector((1, 0, 0)), Vector((0, 1, 0)), UPV, .35, .35, .08, 1)
new_obj('Entrances', bm, '05_Outside', [white_p, steel_lt, brass])
G_HALF = 320.0
AP_X0, AP_X1, AP_Y0, AP_Y1 = -190.0, 190.0, -190.0, 190.0
G_Z = STREET_Z


def ground_cells(bm, x0, x1, y0, y1, step, skip):
    for ix in range(round((x1 - x0) / step)):
        for iy in range(round((y1 - y0) / step)):
            xa, xb, ya, yb = x0 + ix * step, x0 + (ix + 1) * step, y0 + iy * step, y0 + (iy + 1) * step
            if skip(xa, xb, ya, yb):
                continue
            q = [(xa, ya), (xb, ya), (xb, yb), (xa, yb)]
            face(bm, [(x, y, G_Z) for x, y in q], UPV, 0, [((x + G_HALF) / (2 * G_HALF), (y + G_HALF) / (2 * G_HALF)) for x, y in q])


bm = bmesh.new()
ground_cells(bm, AP_X0, AP_X1, AP_Y0, AP_Y1, 5.0, lambda xa, xb, ya, yb: all(abs(x / 110) ** 2.6 + abs(y / 98) ** 2.6 < 1 for x in (xa, xb) for y in (ya, yb)))
new_obj('Ground', bm, '05_Outside', [ground_mat])
trng = random.Random(2026)


def tree(bm, x, y, h, r):
    tube(bm, Vector((x, y, G_Z)), Vector((x, y, G_Z + h * .6)), .22, 0, 5, step=9)
    res = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
    bmesh.ops.scale(bm, vec=Vector((r, r, h * .3)), verts=res['verts']); bmesh.ops.translate(bm, vec=Vector((x, y, G_Z + h * .72)), verts=res['verts'])
    uvl = bm.loops.layers.uv.verify()
    for f_ in {f_ for v_ in res['verts'] for f_ in v_.link_faces}:
        f_.material_index = 1
        for l in f_.loops:
            l[uvl].uv = (l.vert.co.x / 6, (l.vert.co.y + l.vert.co.z) / 6)


def seg_d(x, y, pts):
    best = 1e9
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        dx, dy = bx - ax, by - ay; t = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / max(1e-6, dx * dx + dy * dy)))
        best = min(best, math.hypot(x - ax - t * dx, y - ay - t * dy))
    return best


near_t, far_t = bmesh.new(), bmesh.new()
LINES_ = [(r['pts'], 11 if r['type'] in ('trunk', 'primary') else 5) for r in OSM['roads']] + [(r['pts'], 5) for r in OSM['rail']]
woods = OSM['park']
for ix in range(80):
    for iy in range(80):
        x, y = -316 + (ix + trng.random()) * 7.9, -316 + (iy + trng.random()) * 7.9
        if abs(x / 160) ** 2.4 + abs(y / 145) ** 2.4 < 1 or max(abs(x), abs(y)) > 314:
            continue
        wood = any(inside_poly(x, y, g) for g in woods); lawn = any(inside_poly(x, y, g) for g in OSM['grass'])
        if trng.random() > (.75 if wood else .05 if lawn else .0):
            continue
        if any(seg_d(x, y, p) < w for p, w in LINES_) or any(inside_poly(x, y, b['pts']) for b in OSM['buildings']):
            continue
        tree(near_t if max(abs(x), abs(y)) < 190 else far_t, x, y, trng.uniform(9, 16), trng.uniform(2.6, 4.2))
for x, y in OSM['trees']:
    if abs(x / 150) ** 2.4 + abs(y / 135) ** 2.4 > 1 and max(abs(x), abs(y)) < 185:
        tree(near_t, x, y, trng.uniform(7, 11), trng.uniform(2.2, 3.2))
new_obj('Trees', near_t, '05_Outside', [trunk, foliage])
far_trees = new_obj('Trees_Far', far_t, '06_Backdrop', [trunk, foliage])
bm = bmesh.new()
ground_cells(bm, -G_HALF, G_HALF, -G_HALF, G_HALF, 10.0, lambda xa, xb, ya, yb: AP_X0 <= xa and xb <= AP_X1 and AP_Y0 <= ya and yb <= AP_Y1)
far_ground = new_obj('Ground_Far', bm, '06_Backdrop', [ground_mat])
bm = bmesh.new()
for b in OSM['buildings']:
    pts = b['pts'][:-1] if b['pts'][0] == b['pts'][-1] else b['pts']
    if len(pts) < 3 or max(max(abs(x), abs(y)) for x, y in pts) > G_HALF - 2:
        continue
    cx_, cy_ = sum(x for x, _ in pts) / len(pts), sum(y for _, y in pts) / len(pts)
    if abs(cx_ / 150) ** 2.4 + abs(cy_ / 135) ** 2.4 < 1:
        continue
    try: h = float(b.get('height') or 0) or float(b.get('levels') or 4) * 3.2 + 1
    except ValueError: h = 14
    sa = sum(pts[k][0] * pts[(k + 1) % len(pts)][1] - pts[(k + 1) % len(pts)][0] * pts[k][1] for k in range(len(pts)))
    for k in range(len(pts)):
        a_, c_ = pts[k], pts[(k + 1) % len(pts)]; Lw = math.hypot(c_[0] - a_[0], c_[1] - a_[1])
        face(bm, [(*a_, G_Z), (*c_, G_Z), (*c_, G_Z + h), (*a_, G_Z + h)], Vector((c_[1] - a_[1], a_[0] - c_[0], 0)) * (1 if sa > 0 else -1), 0, [(0, 0), (Lw / 12, 0), (Lw / 12, h / 12), (0, h / 12)])
    f = face(bm, [(x, y, G_Z + h) for x, y in pts], UPV, 1)
    bmesh.ops.triangulate(bm, faces=[f], quad_method='BEAUTY', ngon_method='EAR_CLIP')
buildings = new_obj('Buildings', bm, '06_Backdrop', [city, white_p])
far_rail = None
FLOOR_Z = -0.05
FX0, FX1, FY0, FY1 = -70.0, 70.0, -50.0, 52.0
bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap')
f = bm.faces.new([bm.verts.new((x, y, FLOOR_Z)) for x, y in ((FX0, FY0), (FX1, FY0), (FX1, FY1), (FX0, FY1))])
for l, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
    l[uv].uv = c
floor = new_obj('Floor', bm, '01_Pitch', [principled('M_FloorBase', (0.05, 0.16, 0.04), 0.9)])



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
        'p5': ((84.0, 26.2, 27.0), (-30.0, -6.0, 15.0), 48),              # photo 5: the solved camera
        'p8': ((-106.0, 44.0, 44.0), (0.0, -6.0, 16.0), 66),              # photo 8: the solved camera
        'p11': ((0.0, 80.0, 27.0), (0.0, -30.0, 18.0), 80),               # photo 11: from the press seats
        'p6': ((0.0, -285.0, 6.0), (0.0, 0.0, 22.0), 34),                 # photo 6: outside, east
        'p7': ((-60.0, -400.0, 300.0), (0.0, 0.0, 10.0), 36),             # photo 7: from the air
        'p9': ((-20.0, -10.0, 12.0), (100.0, -60.0, 48.0), 60),           # photo 9: up at the ring and the screen
        'bench': ((-6.0, 22.0, 8.0), (0.0, 46.0, 2.0), 50),
        'top': ((0.0, 0.0, 480.0), (0.0, 0.1, 0.0), 40),
        'kop': ((10.0, 0.0, 10.0), (-90.0, 0.0, 22.0), 66),
        'north': ((-10.0, 0.0, 10.0), (90.0, 0.0, 22.0), 66),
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
floor_light = bake_lightmap(floor, 900, 656)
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
    # mown in squares, light and dark (photos 5, 8)
    bands = np.tanh(np.sin(np.pi * X / (PW / 18)) * 6) * 0.7 + np.tanh(np.sin(np.pi * Y / (PL / 12)) * 6) * 0.5
    fine = rng.normal(0, 1, (H, W)).astype('f')
    g = np.array((0.060, 0.195, 0.040), 'f') * (1 + 0.09 * bands + 0.03 * vnoise(H, W, 400, 400) + 0.03 * fine)[..., None]
    return g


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

# the floor picture: artificial grass, darker, out to the stands (Commons, no 46)
H, W = 1020, 1400
X = (FX0 + (np.arange(W, dtype='f') + 0.5) / W * (FX1 - FX0))[None, :]
Y = (FY0 + (np.arange(H, dtype='f') + 0.5) / H * (FY1 - FY0))[:, None]
X, Y = np.broadcast_to(X, (H, W)), np.broadcast_to(Y, (H, W))
alb = np.ones((H, W, 3), 'f') * np.array((0.040, 0.130, 0.035), 'f')
alb *= (1 + 0.05 * rng.normal(0, 1, (H, W)).astype('f') + 0.06 * vnoise(H, W, 30, 30))[..., None]
# the technical areas' dashes (measured: 2.5 to 14.1 m from the halfway line, 1.2 m outside the line)
for s in (-1, 1):
    for line in ((np.abs(Y - 35.3) < .09) & (s * X > 2.5) & (s * X < 14.1) & ((X % 1.4) < .9), (np.abs(s * X - 2.5) < .09) & (Y > 35.3) & (Y < 42) & ((Y % 1.4) < .9), (np.abs(s * X - 14.1) < .09) & (Y > 35.3) & (Y < 42) & ((Y % 1.4) < .9)):
        alb[line] = 0.8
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
target.name = 'MoulayAbdellah'
select_only([far_ground, buildings, far_trees], far_ground)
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


