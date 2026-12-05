# Builds the Spotify Camp Nou (FC Barcelona) from nothing as it stands in December 2026, the works of the
# Espai Barça still going on, and exports it for the game: an afternoon in the low December sun baked in.
#   blender -b --factory-startup --python tools/campnou_build.py -- <out.blend> <out.glb> <texture dir> [quick [shot ...]]
# The facts (the club, Crónica Global, El Debate, Ara, 3Cat, Football Ground Guide; photos of the 2026 matches and works):
#   - the plan from OpenStreetMap (the stadium's rings, way 34607291 and relation 5503051, the pitch,
#     way 35815805) and an aerial picture: the bowl's front round the field a rounded oblong, the
#     second tier's back nearly an oval; the pitch 7 m under the streets
#   - the first and the second tier rebuilt and open (62,652 seats since March 2026): seats red at the
#     bottom of each tier running into blue at its top; the first 360-degree LED screen all round on the
#     front of the second tier (since August 2026), a second one on the slab between the two rings of
#     VIP boxes (going in, November 2026); the screens are inside the bowl, not seen from outside
#   - the third tier rebuilt and structurally finished, white precast terraces without seats, closed
#     until the roof is on; on top of it the steel compression ring of the cable roof, closed in
#     October 2026 (the 92 cables and the membrane come in summer 2027), the jacking frames and
#     floodlights on it; no roof yet
#   - outside: the open terraces storey on storey (white slab edges, blue-grey balustrades, round
#     columns, the concourses behind), the third tier's dark steel above them; six yellow tower
#     cranes; scaffolding, the site's huts and fences
#   - round it the streets, trees and blocks of Les Corts from OpenStreetMap (the blocks: 'StadiumBackdrop')
# No sponsors' names or logos, no crest: the seats' mosaics with them are left out.
# The frame: x along the pitch (22 degrees west of north, towards the Gol Nord), y a quarter turn left (the Tribuna's side).
import bpy, bmesh, math, os, random, sys, time, json, bisect
import numpy as np
from mathutils import Vector, Matrix

ARGS = sys.argv[sys.argv.index('--') + 1:]
OUT_BLEND, OUT_GLB, TEX_DIR = ARGS[:3]
QUICK = 'quick' in ARGS[3:]
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, 'campnou')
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
SUN_AZ, SUN_EL = math.radians(148.0), math.radians(27.0)        # a December afternoon at 13:30: low, from the south-south-west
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
def seat_mat(n, c): return image_material('M_Seat' + n, painted('cn_seat' + n, seat_tile(c)), 0.6)


def foliage_tex():
    t = np.ones((128, 128, 3), 'f') * np.array((0.05, 0.09, 0.03), 'f'); return np.clip(t * (1 + 0.35 * vnoise(128, 128, 6, 6) + 0.2 * rng.normal(0, 1, (128, 128)).astype('f'))[..., None], 0, 1)


# the seats: blaugrana, red at the bottom of each tier running into blue at its top (photos 2026)
RED1, RED2, BLU1, BLU2, YEL, INK = range(6)
seat_cols = [seat_mat('R1', (0.30, 0.016, 0.028)), seat_mat('R2', (0.24, 0.012, 0.024)), seat_mat('B1', (0.014, 0.045, 0.26)), seat_mat('B2', (0.010, 0.034, 0.20)), seat_mat('Y', (0.78, 0.52, 0.02)), seat_mat('K', (0.012, 0.012, 0.02))]
conc = principled('M_Concrete', (0.56, 0.55, 0.53), 0.9); conc_dk = principled('M_ConcreteDark', (0.24, 0.24, 0.235), 0.9)
precast = principled('M_Precast', (0.72, 0.68, 0.60), 0.85)                       # the third tier's white terraces, no seats yet
precast_dk = principled('M_PrecastDark', (0.38, 0.35, 0.30), 0.9)
white_p = principled('M_White', (0.82, 0.82, 0.80), 0.6); dark = principled('M_Dark', (0.02, 0.02, 0.024), 0.9)
steel = principled('M_Steel', (0.13, 0.14, 0.15), 0.5, metallic=0.3)                # the new steel: dark grey (photos)
steel_lt = principled('M_SteelLight', (0.48, 0.49, 0.50), 0.5, metallic=0.3)       # scaffolding, galvanised
crane_y = principled('M_CraneYellow', (0.86, 0.56, 0.02), 0.5)
cweight = principled('M_Counterweight', (0.52, 0.52, 0.50), 0.9)
blue_p = principled('M_Blue', (0.018, 0.022, 0.045), 0.6)                         # the wall round the pitch: dark (img/1.png)
rail_m = principled('M_Rail', (0.10, 0.26, 0.52), 0.3)                              # the terraces' balustrades, blue-grey glass
lamp_m = principled('M_LampGlass', (0.85, 0.86, 0.86), 0.2)
site_w = principled('M_SiteWhite', (0.86, 0.86, 0.84), 0.7); site_b = principled('M_SiteBlue', (0.06, 0.18, 0.45), 0.7)
fence_m = principled('M_Fence', (0.42, 0.44, 0.46), 0.7)
live = principled('M_LiveScreen', (1.0, 1.0, 1.0), 0.4, (0.10, 0.10, 0.14), 2.0)
IM = {n: image_material('M_' + n, load_asset(n + '.png'), 0.8) for n in ('boards', 'glass', 'facade', 'ground', 'ground_far')}
city = [image_material('M_City%d' % k, load_asset('city%d.png' % k), .9) for k in range(3)]
city_roof = principled('M_CityRoof', (0.42, 0.40, 0.37), 0.9)
foliage = image_material('M_Foliage', painted('cn_foliage', foliage_tex()), .95); trunk = principled('M_Trunk', (0.16, 0.12, 0.09), 0.9)

# ================================================================ the plan (metres; the pitch at z = 0, the streets round it at G_Z)
# the bowl lies between two outlines of OpenStreetMap's stadium: its front round
# the field (the inner ring, a rounded oblong) and the back of the second tier
# (the outer ring, nearly an oval), each fitted as a superellipse; the rows of
# the first two tiers run between them, the third tier and the outside beyond
# the second at true metres
FRONT_SE = (Vector((-1.77, -1.88, 0)), 61.5, 42.0, 6.0)
BACK_SE = (Vector((3.72, -5.30, 0)), 102.0, 80.5, 3.3)
DN = 40.0                        # the nominal depth from the front to the second tier's back
G_Z = 7.0                        # the pitch lies 7 m under the streets round the stadium


def se_ray(se, th):
    # where the line from the pitch's middle at angle th crosses a superellipse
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
    def side(s, i):
        n = s.nrm(i); return 'S' if abs(n.y) > 0.85 else 'E' if abs(n.x) > 0.85 else 'C'


RING = Bowl()
print('BOWL nodes', RING.N)

# ================================================================ the tiers
SEATS = {}


def tier(name, rows, colour, keep=lambda p, k: True, z0=.37, mouths=(), aisle=3, mats=None, no_mouth=lambda p: False):
    # steps all round; seats unless colour is None (the third tier: white terraces, no seats yet)
    st, se, sr, mo = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(); cnt = 0
    se.loops.layers.uv.verify()
    ring = RING
    def near_mouth(i, u, L, k):
        for f, nr, ev in mouths:
            if f <= k < f + nr and ((i % ev == 0 and u * L < 1.6 and not no_mouth(ring.at(i, rows[f][0])))
                                    or ((i + 1) % ev == 0 and (1 - u) * L < 1.6 and not no_mouth(ring.at(i + 1, rows[f][0])))): return True
        return False
    for k, (d0, d1, z) in enumerate(rows):
        zp = rows[k - 1][2] if k else z - z0
        s_acc = 0.0
        for i in range(ring.N):
            A0, A1, B0, B1 = ring.P(i, 0, d0), ring.P(i, 1, d0), ring.P(i, 0, d1), ring.P(i, 1, d1); L = (A1 - A0).length; nm = ring.nrm(i, d0)
            n = max(1, math.ceil(L / 1.6))
            for j in range(n):
                u0, u1 = j / n, (j + 1) / n; pm = B0.lerp(B1, (u0 + u1) / 2)
                if not keep(pm, k) or near_mouth(i, (u0 + u1) / 2, L, k): continue
                a0, a1, b0, b1 = A0.lerp(A1, u0), A0.lerp(A1, u1), B0.lerp(B1, u0), B0.lerp(B1, u1)
                face(st, [(a0.x, a0.y, z), (a1.x, a1.y, z), (b1.x, b1.y, z), (b0.x, b0.y, z)], UPV, 0)
                face(st, [(a0.x, a0.y, zp), (a1.x, a1.y, zp), (a1.x, a1.y, z), (a0.x, a0.y, z)], -nm, 1)
            if colour is None:
                s_acc += L; continue
            al = i % aisle == 0
            c0 = .7 / L if al else 0.0
            if al and keep(B0.lerp(B1, c0 / 2), k) and not near_mouth(i, c0 / 2, L, k):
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
                if not keep(B0.lerp(B1, um), k) or near_mouth(i, um, L, k):
                    cnt += flush(run); run = None; continue
                m = colour(pm, k, q, s_acc + um * L)
                if run and run[2] == m and q == run[1] + 1 and q - run[0] < 6: run = (run[0], q, m)
                else: cnt += flush(run); run = (q, q, m)
            cnt += flush(run)
            s_acc += L
    for f, nr, every in mouths:                                     # the mouths into the tier from under it
        for j in range(0, ring.N, every):
            c = ring.at(j, rows[f][0]); c1 = ring.at(j, rows[f + nr - 1][1])
            out = (c1 - c).normalized(); tg = Vector((-out.y, out.x, 0))
            zf = rows[f - 1][2]; zt = zf + 2.4; MW = 1.4
            if not keep(c1, f + nr - 1) or no_mouth(c): continue
            W_ = lambda p, w, zz: p + tg * w + Vector((0, 0, zz))
            face(mo, [W_(c, -MW, zf), W_(c, MW, zf), W_(c1, MW, zf), W_(c1, -MW, zf)], UPV, 0)
            cb = c1 - out * .4
            face(mo, [W_(cb, -MW, zf), W_(cb, MW, zf), W_(cb, MW, zt), W_(cb, -MW, zt)], -out, 1)
            for w in (-1, 1):
                for o, sgn in ((0, -1), (.15, 1)):
                    face(mo, [W_(c, w * (MW + o), zf - .3), W_(c1, w * (MW + o), zf - .3), W_(c1, w * (MW + o), zt + .6), W_(c, w * (MW + o), zf + 1.0)], tg * w * sgn, 2)
    new_obj('Bowl_' + name, st, '02_Bowl', mats or [conc, conc_dk]); new_obj('Seats_' + name, se, '03_Seats', seat_cols)
    new_obj('Stairs_' + name, sr, '02_Bowl', [conc_dk]); new_obj('Mouths_' + name, mo, '02_Bowl', [conc, dark, conc_dk])
    SEATS[name] = cnt


def blaugrana(base, top):
    # red at the tier's bottom, more and more blue seats to its top, seat by seat (photos 2026)
    def colour(p, k, q, s):
        f = k / max(1, top)
        pb = base[0] + (base[1] - base[0]) * f ** 1.6
        h = 0.55 * h01(k, int(s / SEAT_W), 31) + 0.45 * h01(k // 2, int(s / 1.5), 17)      # the blue in little clusters (photos)
        g = h01(int(s / 7.0), k // 3, 5) < .5
        return (BLU1 if g else BLU2) if h < pb * 0.95 else (RED1 if g else RED2)
    return colour


LOGO_C, LOGO_R = Vector((96.0, 0.0, 0)), (9.6, 10.2)       # the logo's middle and its half sizes in plan (x up the tier, y across)
# its three arcs in the unit disc (x across, y up the tier): each a band round a centre below it, from
# end to end with round ends, the top one the longest and thickest (the sponsor's mark)
LOGO_ARCS = ((0.0, -0.66, 1.05, 0.22, 0.64), (0.0, -0.86, 0.90, 0.185, 0.55), (0.0, -1.08, 0.80, 0.155, 0.46))


LOGO_S, LOGO_RS = Vector((-89.5, 0.0, 0)), (8.6, 10.2)      # the second, on the Gol Sud's (shallower) second tier


def in_logo(p):
    # in the logo's own unit disc, x to the right and y up the tier for someone on the pitch facing it
    if p.x > 0: X, Y = -(p.y - LOGO_C.y) / LOGO_R[1], (p.x - LOGO_C.x) / LOGO_R[0]
    else: X, Y = (p.y - LOGO_S.y) / LOGO_RS[1], -(p.x - LOGO_S.x) / LOGO_RS[0]
    return X, Y, X * X + Y * Y <= 1.0


def logo_ink(X, Y):
    for cx, cy, r, t, hw in LOGO_ARCS:
        if abs(X - cx) <= hw and abs(math.hypot(X - cx, Y - cy) - r) <= t / 2: return True
        for sx in (-1, 1):                                             # the round ends
            ex = cx + sx * hw; ey = cy + math.sqrt(max(r * r - hw * hw, 0))
            if math.hypot(X - ex, Y - ey) <= t / 2: return True
    return False


def spotify(colour):
    # the sponsor's round logo in yellow seats on the second tier of both ends (Gol Nord and Gol Sud), as on the aerial
    # picture (round seen from above: 19 m up the tier, x 87-106 m, 20 m across) and the photos
    # of 2026: a golden yellow disc filling the tier, three black arcs; each seat takes the colour
    # under its middle, so the edge is stepped seat by seat as in the real one
    def c(p, k, q, s):
        if abs(p.x) < 70: return colour(p, k, q, s)
        X, Y, inside = in_logo(p + Vector((0.38 if p.x > 0 else -0.38, 0, 0)))     # the seat's middle, behind its row's front
        if not inside: return colour(p, k, q, s)
        return INK if logo_ink(X, Y) else YEL
    return c


LOGO_ZONE = lambda p: abs(p.x) > 70 and abs(p.y) < 14


# the first tier: 25 rows from the wall round the field to the 360-degree screen,
# 1.5 m to 10 m (the old lower tier, rebuilt); the players' tunnel on the west
LOW = [(0.7 + 0.76 * k, 1.46 + 0.76 * k, 1.45 + 0.345 * (k + 1)) for k in range(25)]
TUNNEL = lambda p, k: not (p.y > 0 and abs(p.x) < 3.4 and k < 8)
tier('Low', LOW, blaugrana((0.02, 0.20), 24), keep=TUNNEL, z0=.345, mouths=((11, 4, 13),))
# the second tier: 26 rows from 12.6 m to 25.6 m to the outer ring
MID = [(20.0 + 0.765 * k, 20.765 + 0.765 * k, 12.9 + 0.50 * (k + 1)) for k in range(26)]
tier('Mid', MID, spotify(blaugrana((0.10, 0.78), 25)), z0=.50, mouths=((6, 4, 11), (17, 4, 11)), no_mouth=LOGO_ZONE)
# the third tier, rebuilt in 2025-26 and structurally finished: 23 rows of
# white precast terraces from 36 m to 48.5 m, closed until the roof is on (2027)
UP = [(43.0 + 0.82 * k, 43.82 + 0.82 * k, 35.9 + 0.55 * (k + 1)) for k in range(23)]
tier('Up', UP, None, z0=.55, mouths=((6, 4, 9), (15, 4, 9)), mats=[precast, precast_dk])
print('SEATS', SEATS, sum(SEATS.values()))
D_L, Z_L = LOW[-1][1], LOW[-1][2]
D_M, Z_M = MID[-1][1], MID[-1][2]
D_U, Z_U = UP[-1][1], UP[-1][2]

# ================================================================ the fronts, the 360-degree screens, the boxes
bm, gl, sf, bd = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()


def strip(bm_, d, z0, z1, mat, inward=True, keep=lambda p: True, uv_w=None, d1=None, uv_h=(0.0, 1.0), step=1):
    s_acc = 0.0
    for i in range(0, RING.N, step):
        a, b = RING.at(i, d), RING.at(i + step, d); L = (b - a).length
        c, e = (RING.at(i, d1), RING.at(i + step, d1)) if d1 is not None else (a, b)
        if keep(a.lerp(b, .5)):
            nm = RING.nrm(i, d) * (-1 if inward else 1); uv = None
            if uv_w: uv = [(-s_acc / uv_w, uv_h[0]), (-(s_acc + L) / uv_w, uv_h[0]), (-(s_acc + L) / uv_w, uv_h[1]), (-s_acc / uv_w, uv_h[1])]   # leftwards for a reader inside
            face(bm_, [(a.x, a.y, z0), (b.x, b.y, z0), (e.x, e.y, z1), (c.x, c.y, z1)], nm, mat, uv)
        s_acc += L


def flat(bm_, d0, d1, z, mat, want=UPV, keep=lambda p: True, step=1):
    for i in range(0, RING.N, step):
        a, b, c, e = RING.at(i, d0), RING.at(i + step, d0), RING.at(i + step, d1), RING.at(i, d1)
        if keep(a.lerp(c, .5)): face(bm_, [(a.x, a.y, z), (b.x, b.y, z), (c.x, c.y, z), (e.x, e.y, z)], want, mat)


TUN = lambda p: not (p.y > 0 and abs(p.x) < 3.4)
# the 360-degree screens' picture (game.screen.js, 4096 x 64 for 120 m): the score panel on its
# first 1978 px (58 m), centred on the middle of each long side as on the photos (the halfway line);
# the rest of the ring the boards' picture (its last 2118 px, 62 m) over and over, read from inside
RB_SCORE = (0.0, 1978.0 / 4096.0); RB_ADS = (1978.0 / 4096.0, 1.0)
SCORE_LEN, ADS_LEN = 120.0 * 1978.0 / 4096.0, 120.0 * 2118.0 / 4096.0


def ribbon(bm_, d, z0, z1, mat=0):
    pts = [RING.at(i, d) for i in range(RING.N)] + [RING.at(0, d)]
    cum = [0.0]
    for k in range(RING.N): cum.append(cum[-1] + (pts[k + 1] - pts[k]).length)
    total = cum[-1]
    def at_s(s_):
        s_ %= total; k = min(max(bisect.bisect_right(cum, s_) - 1, 0), RING.N - 1)
        return pts[k].lerp(pts[k + 1], (s_ - cum[k]) / max(cum[k + 1] - cum[k], 1e-9))
    def s_of(th):                                                    # where the line from the middle at angle th meets the loop
        best = min(range(RING.N), key=lambda k: abs(((math.atan2(pts[k].y, pts[k].x) - th + math.pi) % (2 * math.pi)) - math.pi))
        return cum[best]
    centres = sorted(s_of(th) for th in (-math.pi / 2, math.pi / 2))
    spans = []                                                       # (s0, s1, u at s0, u at s1)
    for n_, c_ in enumerate(centres):
        a_, b_ = c_ - SCORE_LEN / 2, c_ + SCORE_LEN / 2
        spans.append((a_, b_, RB_SCORE[1], RB_SCORE[0]))             # s runs leftwards for a reader inside
        nxt = centres[(n_ + 1) % 2] + (total if n_ == 1 else 0) - SCORE_LEN / 2
        x_ = b_
        while x_ < nxt - 0.01:
            y_ = min(x_ + ADS_LEN, nxt)
            spans.append((x_, y_, RB_ADS[1], RB_ADS[1] - (RB_ADS[1] - RB_ADS[0]) * (y_ - x_) / ADS_LEN))
            x_ = y_
    for s0, s1, u0, u1 in spans:
        cuts = [s0] + [c for c in cum + [c + total for c in cum] + [c - total for c in cum] if s0 < c < s1] + [s1]
        cuts = sorted(set(cuts))
        for a_, b_ in zip(cuts, cuts[1:]):
            pa, pb = at_s(a_), at_s(b_)
            ua = u0 + (u1 - u0) * (a_ - s0) / (s1 - s0); ub = u0 + (u1 - u0) * (b_ - s0) / (s1 - s0)
            tg = pb - pa; nm = -Vector((tg.y, -tg.x, 0)).normalized()
            face(bm_, [(pa.x, pa.y, z0), (pb.x, pb.y, z0), (pb.x, pb.y, z1), (pa.x, pa.y, z1)], nm, mat, [(ua, 0), (ub, 0), (ub, 1), (ua, 1)])


# the wall round the field: royal blue (photos)
strip(bm, 0.0, 0.0, 1.45, 3, keep=TUN); flat(bm, 0.0, 0.7, 1.45, 0, keep=TUN)
# behind the first tier: the walkway, and over it the front of the second tier with
# the first 360-degree screen all round (in use since August 2026), on dark fascias
# the second tier hangs out over the first one's last rows (photo img/1.png): the screen on the
# overhang's front, its dark underside over those rows, the back wall behind them
OV, Z_SOF, Z_RT = 11.4, 10.5, 12.35
flat(bm, D_L, D_L + 0.5, Z_L, 0); strip(bm, D_L + 0.5, Z_L, Z_SOF, 2)
flat(bm, OV, D_L + 0.5, Z_SOF, 2, -UPV)
strip(bm, OV, Z_SOF - 0.25, Z_SOF, 2)
ribbon(sf, OV, Z_SOF, Z_RT)
flat(bm, OV, MID[0][0], Z_RT, 0)
strip(bm, MID[0][0], Z_RT, MID[0][2] - 0.5, 2)
for i in range(0, RING.N, 2):                                       # the lights in the overhang's underside
    p = RING.P(i, .5, OV + 2.0); o = RING.nrm(i, OV)
    box(bm, (p.x, p.y), (o.y, -o.x), 0.3, (o.x, o.y), 0.3, Z_SOF - 0.08, Z_SOF - 0.01, 4)
# over the second tier: its walkway and balustrade, the first ring of VIP boxes,
# the second 360-degree screen on the slab between the rings (going in, November
# 2026), the second ring, a row of floodlights under the third tier's front
flat(bm, D_M, D_M + 1.4, Z_M, 0); strip(bm, D_M + 0.1, Z_M, Z_M + 1.1, 1)
strip(gl, D_M + 2.6, Z_M + 0.3, 29.6, 0, uv_w=16.0)
flat(bm, D_M + 1.4, D_M + 2.6, Z_M + 0.3, 0)
strip(bm, D_M + 1.5, 29.6, 30.2, 1); flat(bm, D_M + 1.5, D_M + 2.6, 29.6, 1, -UPV)
ribbon(sf, D_M + 1.5, 30.2, 31.4)
strip(bm, D_M + 1.5, 31.4, 31.8, 1); flat(bm, D_M + 1.5, D_M + 2.6, 31.8, 0)
strip(gl, D_M + 2.6, 31.8, 35.0, 0, uv_w=16.0)
strip(bm, D_M + 2.2, 35.0, 35.9, 1); flat(bm, D_M + 2.2, UP[0][0], 35.0, 1, -UPV); flat(bm, D_M + 2.2, UP[0][0], 35.9, 0)
for i in range(0, RING.N, 4):                                       # the floodlights under the third tier's front
    p = RING.P(i, .5, D_M + 2.0); o = RING.nrm(i, D_M)
    box(bm, (p.x, p.y), (o.y, -o.x), 0.5, (o.x, o.y), 0.25, 34.3, 35.0, 4)
# the top of the third tier: a walkway, the back up to the compression ring
flat(bm, D_U, D_U + 1.2, Z_U, 0); strip(bm, D_U + 1.2, Z_U, Z_U + 1.1, 1, inward=True)
new_obj('Fronts', bm, '02_Bowl', [conc, white_p, steel, blue_p, lamp_m]); new_obj('Boxes', gl, '02_Bowl', [IM['glass']])
SCREEN_FACES = [new_obj('ScreenFace_0', sf, '02_Bowl', [live])]

# the boards round the pitch, the benches and the tunnel on the west (the Tribuna)
V = lambda x, y, z=0: Vector((x, y, z))
def board(a, b, nm, mat):
    if (b - a).dot((-nm).cross(UPV)) < 0: a, b = b, a
    L = (b - a).length; n_ = max(1, math.ceil(L / 4)); o = -nm * .3; h = UPV * 1.1
    for k in range(n_):
        p, q = a.lerp(b, k / n_), a.lerp(b, (k + 1) / n_)
        face(bd, [p, q, q + h, p + h], nm, mat, [(L * k / n_ / 64, 0), (L * (k + 1) / n_ / 64, 0), (L * (k + 1) / n_ / 64, 1), (L * k / n_ / 64, 1)])
        face(bd, [p + o, q + o, q + o + h, p + o + h], -nm, 1); face(bd, [p + h, q + h, q + o + h, p + o + h], UPV, 1)


BX, BY = 57.5, 38.6
board(V(-BX + 2, -BY), V(BX - 2, -BY), V(0, 1), 0); board(V(-BX, -30), V(-BX, 30), V(1, 0), 0); board(V(BX, -30), V(BX, 30), V(-1, 0), 0)
board(V(-BX + 2, BY), V(-24, BY), V(0, -1), 0); board(V(24, BY), V(BX - 2, BY), V(0, -1), 0)
for sx in (-1, 1):                                                  # the benches, sunk into the front of the Tribuna
    for k in range(4):
        c = V(sx * (6.0 + k * 4.2), 38.8)
        face(bd, [c + V(-2, -.4, 0), c + V(2, -.4, 0), c + V(2, -.4, 1.2), c + V(-2, -.4, 1.2)], V(0, -1), 2)
        face(bd, [c + V(-2, -.4, 1.2), c + V(2, -.4, 1.2), c + V(2, 1.5, 1.6), c + V(-2, 1.5, 1.6)], UPV, 3)
        obox(bd, c + V(0, .8, .4), V(1, 0), V(0, 1), UPV, 1.8, .45, .4, 4)
abox(bd, -3.4, 3.4, 40.0, 48.0, 0, 0.05, 1)                         # the tunnel's floor, its mouth and walls
face(bd, [(-3.4, 47.9, 0), (3.4, 47.9, 0), (3.4, 47.9, 3.6), (-3.4, 47.9, 3.6)], V(0, -1), 5)
for w in (-1, 1): abox(bd, w * 3.4, w * 3.7, 40.0, 48.0, 0, 4.6, 5)
abox(bd, -3.7, 3.7, 40.0, 48.0, 4.0, 4.6, 5, top=True, bottom=True)
new_obj('Boards', bd, '02_Bowl', [IM['boards'], conc_dk, conc_dk, steel, seat_cols[RED1], dark])

# ================================================================ the steel over the third tier: the rakers' frame at its back, the
# compression ring closed in October 2026 (the base of the cable roof: the 92 cables and the membrane come in 2027),
# the jacking frames and the floodlights on it
bm = bmesh.new()
RC0, RC1, RZ0, RZ1 = D_U + 1.6, D_U + 5.4, Z_U + 0.6, Z_U + 4.0       # the ring's box: 3.8 m wide, 3.4 m deep
strip(bm, RC0, RZ0, RZ1, 0, inward=True); strip(bm, RC1, RZ0, RZ1, 0, inward=False)
flat(bm, RC0, RC1, RZ1, 0); flat(bm, RC0, RC1, RZ0, 0, -UPV)
FR_IN, FR_OUT = D_U + 1.2, D_U + 9.0
for i in range(0, RING.N, 3):                                       # the frame under it: posts, a raking strut, bracing
    a, b = RING.at(i, FR_IN), RING.at(i, FR_OUT)
    for p, z0 in ((a, Z_U - 0.2), (b, 40.6)):
        tube(bm, Vector((p.x, p.y, z0)), Vector((p.x, p.y, RZ0)), 0.22, 0, 6, step=6.0)
    tube(bm, Vector((b.x, b.y, 40.6)), Vector((a.x, a.y, RZ0)), 0.16, 0, 4, trim=0.3, step=6.0)
    c = RING.at(i + 3, FR_OUT)
    tube(bm, Vector((b.x, b.y, 40.6)), Vector((c.x, c.y, RZ0)), 0.12, 0, 4, trim=0.3, step=6.0)
for z in (43.4, 46.2):
    for d in (FR_IN, FR_OUT):
        pts = [RING.at(i, d) for i in range(0, RING.N, 3)]
        for k in range(len(pts)):
            tube(bm, Vector((pts[k].x, pts[k].y, z)), Vector((pts[(k + 1) % len(pts)].x, pts[(k + 1) % len(pts)].y, z)), 0.12, 0, 4, step=8.0)
for i in range(0, RING.N, 9):                                       # the jacking frames on the ring (the black squares on the photos)
    a, b = RING.at(i, RC0 + .3), RING.at(i, RC1 - .3); o = (b - a).normalized(); t_ = Vector((-o.y, o.x, 0))
    for p in (a, b):
        for w in (-1.4, 1.4):
            q = p + t_ * w; tube(bm, Vector((q.x, q.y, RZ1)), Vector((q.x, q.y, RZ1 + 4.6)), 0.18, 0, 4)
    for w in (-1.4, 1.4):
        q0, q1 = a + t_ * w, b + t_ * w; tube(bm, Vector((q0.x, q0.y, RZ1 + 4.6)), Vector((q1.x, q1.y, RZ1 + 4.6)), 0.18, 0, 4)
    m0, m1 = a.lerp(b, .5) - t_ * 1.6, a.lerp(b, .5) + t_ * 1.6
    tube(bm, Vector((m0.x, m0.y, RZ1 + 4.6)), Vector((m1.x, m1.y, RZ1 + 4.6)), 0.25, 0, 4)
    box(bm, (a.lerp(b, .5).x, a.lerp(b, .5).y), (t_.x, t_.y), 0.9, (o.x, o.y), 0.9, RZ1, RZ1 + 1.2, 0)
for i in range(4, RING.N, 6):                                       # the floodlights on the ring, facing the pitch
    p = RING.at(i, RC0 + 0.6); o = RING.nrm(i, RC0)
    tube(bm, Vector((p.x, p.y, RZ1)), Vector((p.x, p.y, RZ1 + 2.2)), 0.12, 0, 4)
    for k in range(3):
        q = p + Vector((o.y, -o.x, 0)) * (k - 1) * 0.9
        box(bm, (q.x, q.y), (o.y, -o.x), 0.38, (o.x, o.y), 0.22, RZ1 + 1.6, RZ1 + 2.6, 1)
new_obj('RingSteel', bm, '04_Roof', [steel, lamp_m])

# ================================================================ outside: the open terraces round the stadium, storey on storey
# (photos 2026: white slab edges, blue-grey balustrades, round columns, the concourses behind them),
# the steel of the third tier above them; scaffolding, the site's huts and fences
bm, fc = bmesh.new(), bmesh.new()
SLABS = [7.0 + 5.6 * k for k in range(7)]                           # the streets' level, then a storey every 5.6 m
F_IN, F_OUT = 77.0, 84.0                                            # the concourses' fronts, the slabs' edges
for k, z in enumerate(SLABS):
    if k == 0: continue
    din = F_IN if k < 6 else 70.0
    dout = F_OUT if k < 5 else F_OUT - 2.0 if k == 5 else 80.0
    flat(bm, din, dout, z, 0, step=1); flat(bm, din, dout, z - 0.5, 3, -UPV)
    strip(bm, dout, z - 0.5, z, 1, inward=False)
    strip(bm, dout - 0.05, z, z + 1.1, 2, inward=False)               # the balustrade
for k in range(6):                                                   # the concourse behind each storey
    z0, z1 = SLABS[k], SLABS[k + 1] - 0.5
    strip(fc, F_IN, z0, z1, 0, inward=False, uv_w=-8.0, uv_h=(0.0, 1.0))
strip(fc, 70.0, SLABS[6], SLABS[6] + 5.0, 0, inward=False, uv_w=-8.0)
flat(bm, D_U + 1.2, 70.0, SLABS[6] + 5.0, 0)
for i in range(0, RING.N, 3):                                       # the columns along the slabs' edges
    p = RING.at(i, F_OUT - 1.2)
    tube(bm, Vector((p.x, p.y, G_Z)), Vector((p.x, p.y, SLABS[5] - 0.5)), 0.42, 1, 10, step=6.0)
new_obj('Terraces', bm, '05_Outside', [conc_dk, white_p, rail_m, dark]); new_obj('Concourses', fc, '05_Outside', [principled('M_ConcourseDeep', (0.03, 0.035, 0.04), 0.9)])
# scaffolding against the outside here and there, and the works' huts and fences in the streets
srng = random.Random(1957)
bm = bmesh.new()
for i in srng.sample(range(RING.N), 7):
    a, b = RING.at(i, F_OUT + 0.6), RING.at(i + 3, F_OUT + 0.6); o = RING.nrm(i, F_OUT); top = srng.choice((SLABS[3], SLABS[4], SLABS[5]))
    for t in np.linspace(0, 1, 5):
        p = a.lerp(b, t)
        for w in (0, 1.6):
            q = p + o * w; tube(bm, Vector((q.x, q.y, G_Z)), Vector((q.x, q.y, top)), 0.05, 0, 4, step=10.0)
    for z in np.arange(G_Z + 2.0, top, 2.0):
        for w in (0, 1.6):
            q0, q1 = a + o * w, b + o * w; tube(bm, Vector((q0.x, q0.y, z)), Vector((q1.x, q1.y, z)), 0.04, 0, 4, step=10.0)
        flat_q = [a + o * 0, b + o * 0, b + o * 1.6, a + o * 1.6]
        if int(z) % 4 == 1: face(bm, [(q.x, q.y, z) for q in flat_q], UPV, 1)
new_obj('Scaffolding', bm, '05_Outside', [steel_lt, principled('M_Boards', (0.55, 0.45, 0.32), 0.9)])
bm = bmesh.new()
for i in srng.sample(range(RING.N), 9):
    p = RING.at(i, F_OUT + srng.uniform(8, 18)); o = RING.nrm(i, F_OUT); t_ = Vector((-o.y, o.x))
    for lvl in range(srng.choice((1, 2))):
        box(bm, (p.x, p.y), (t_.x, t_.y), 3.0, (o.x, o.y), 1.25, G_Z + lvl * 2.7, G_Z + lvl * 2.7 + 2.6, srng.choice((0, 0, 1)))
for i in range(0, RING.N, 1):                                       # the site's fence along part of the plaza
    if not (0.15 < (i / RING.N) % 0.5 < 0.32): continue
    a, b = RING.at(i, F_OUT + 6.0), RING.at(i + 1, F_OUT + 6.0)
    face(bm, [(a.x, a.y, G_Z), (b.x, b.y, G_Z), (b.x, b.y, G_Z + 2.0), (a.x, a.y, G_Z + 2.0)], RING.nrm(i, F_OUT), 2)
new_obj('SiteHuts', bm, '05_Outside', [site_w, site_b, fence_m])

# ================================================================ the tower cranes round the stadium (photos 2026: six yellow
# flat-top cranes, their jibs well above the third tier)
def crane(bm, base, h, ang, jib, cjib=17.0, mast=2.0):
    c = Vector((base[0], base[1], 0))
    corners = [c + Vector((sx * mast / 2, sy * mast / 2, 0)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for p in corners: tube(bm, p + UPV * G_Z, p + UPV * h, 0.11, 0, 4, step=12.0)
    for k in range(int((h - G_Z) / mast)):
        za, zb = G_Z + k * mast, G_Z + (k + 1) * mast
        for q in range(4):
            a, b = corners[q], corners[(q + 1) % 4]
            tube(bm, a + UPV * za, b + UPV * zb, 0.05, 0, 4)
    d = Vector((math.cos(ang), math.sin(ang), 0)); s_ = Vector((-d.y, d.x, 0))
    top = c + UPV * h
    box(bm, (c.x, c.y), (d.x, d.y), 1.6, (s_.x, s_.y), 1.6, h, h + 1.8, 0)                   # the slewing unit
    cab = c + s_ * 1.9 + d * 0.6
    box(bm, (cab.x, cab.y), (d.x, d.y), 1.2, (s_.x, s_.y), 1.1, h - 0.4, h + 2.2, 2)          # the cab
    zj0, zj1 = h + 2.0, h + 3.8
    for w in (-0.8, 0.8):                                                                       # the jib: a triangular lattice
        tube(bm, top + s_ * w + UPV * 2.0, top + d * jib + s_ * w * 0.4 + UPV * 2.0, 0.09, 0, 4, step=12.0)
    tube(bm, top + UPV * 3.8, top + d * (jib - 2) + UPV * 2.6, 0.09, 0, 4, step=12.0)
    for k in range(int(jib / 2.2)):
        p0, p1 = top + d * (k * 2.2), top + d * ((k + 1) * 2.2)
        hh = 1.8 - 1.2 * (k + 1) / (jib / 2.2)
        for w in (-0.8, 0.8):
            ww = w * (1 - 0.6 * k / (jib / 2.2))
            tube(bm, p0 + s_ * ww + UPV * 2.0, p1 + UPV * (2.0 + hh), 0.04, 0, 4)
    for w in (-0.9, 0.9):                                                                       # the counter-jib and its weights
        tube(bm, top + s_ * w + UPV * 2.2, top - d * cjib + s_ * w + UPV * 2.2, 0.09, 0, 4, step=12.0)
    cw = top - d * (cjib - 2.0)
    box(bm, (cw.x, cw.y), (d.x, d.y), 1.6, (s_.x, s_.y), 1.3, h + 0.2, h + 2.8, 1)
    face(bm, [top + s_ * -0.9 + UPV * 2.25, top + s_ * 0.9 + UPV * 2.25, top - d * cjib + s_ * 0.9 + UPV * 2.25, top - d * cjib + s_ * -0.9 + UPV * 2.25], UPV, 0)
    tr = top + d * (jib * crng.uniform(0.35, 0.8))                                              # the trolley, the rope, the hook
    box(bm, (tr.x, tr.y), (d.x, d.y), 0.7, (s_.x, s_.y), 0.6, h + 1.4, h + 2.0, 0)
    hz = h - crng.uniform(12.0, 34.0)
    tube(bm, tr + UPV * (h + 1.4), tr + UPV * hz, 0.03, 3, 3, step=30.0)
    box(bm, (tr.x, tr.y), (d.x, d.y), 0.4, (s_.x, s_.y), 0.3, hz - 1.0, hz, 1)


crng = random.Random(2026)
bm = bmesh.new()
for th_deg, h, jib in ((-118.0, 76.0, 62.0), (-62.0, 82.0, 58.0), (122.0, 72.0, 60.0), (57.0, 79.0, 64.0), (6.0, 74.0, 56.0), (186.0, 80.0, 60.0)):
    # the east side twice, the west side twice, both ends (angles from the pitch's middle, x towards the north end)
    th = math.radians(th_deg) % (2 * math.pi)
    k = min(range(RING.N), key=lambda k: abs(((RING.th[k] - th + math.pi) % (2 * math.pi)) - math.pi))
    p = RING.at(k, F_OUT + 5.0)
    ang = math.atan2(-p.y, -p.x) + crng.uniform(-0.9, 0.9)          # the jib over the stadium, more or less
    crane(bm, (p.x, p.y), h, ang, jib)
new_obj('Cranes', bm, '05_Outside', [crane_y, cweight, principled('M_CraneCab', (0.80, 0.80, 0.78), 0.4), dark])

# ================================================================ the streets round it, the trees, the blocks of Les Corts (OpenStreetMap)
AP, G_HALF = 210.0, 420.0
OUT_POLY = [(RING.at(i, F_IN).x, RING.at(i, F_IN).y) for i in range(RING.N)]
OUTLINE = [(RING.at(i, F_OUT + 2).x, RING.at(i, F_OUT + 2).y) for i in range(RING.N)]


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


def prism_poly(bm, pts_, z0, z1, wall, top_):
    sa = sum(pts_[k][0] * pts_[(k + 1) % len(pts_)][1] - pts_[(k + 1) % len(pts_)][0] * pts_[k][1] for k in range(len(pts_)))
    s_acc = trng.uniform(0, 25.6)
    for k in range(len(pts_)):
        a_, c_ = pts_[k], pts_[(k + 1) % len(pts_)]; Lw = math.hypot(c_[0] - a_[0], c_[1] - a_[1])
        face(bm, [(*a_, z0), (*c_, z0), (*c_, z1), (*a_, z1)], Vector((c_[1] - a_[1], a_[0] - c_[0], 0)) * (1 if sa > 0 else -1), wall,
             [(s_acc / 25.6, (z0 - G_Z) / 48.0), ((s_acc + Lw) / 25.6, (z0 - G_Z) / 48.0), ((s_acc + Lw) / 25.6, (z1 - G_Z) / 48.0), (s_acc / 25.6, (z1 - G_Z) / 48.0)])
        s_acc += Lw
    try:
        f = face(bm, [(x, y, z1) for x, y in pts_], UPV, top_); bmesh.ops.triangulate(bm, faces=[f], quad_method='BEAUTY', ngon_method='EAR_CLIP')
    except ValueError: pass


def tree(bm, x, y, h, r):
    tube(bm, V(x, y, G_Z), V(x, y, G_Z + h * .6), .22, 0, 5, step=9); res = bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
    bmesh.ops.scale(bm, vec=Vector((r, r, h * .32)), verts=res['verts']); bmesh.ops.translate(bm, vec=V(x, y, G_Z + h * .72), verts=res['verts']); uvl = bm.loops.layers.uv.verify()
    for f_ in {f_ for v_ in res['verts'] for f_ in v_.link_faces}:
        f_.material_index = 1
        for l in f_.loops: l[uvl].uv = (l.vert.co.x / 6, (l.vert.co.y + l.vert.co.z) / 6)


trng = random.Random(1957)
BLDG = []
for b in OSM['buildings']:
    pts_ = b['pts'][:-1] if b['pts'][0] == b['pts'][-1] else b['pts']
    if len(pts_) < 3 or max(max(abs(x), abs(y)) for x, y in pts_) > G_HALF - 3 or any(inside_poly(x, y, OUTLINE) for x, y in pts_): continue
    BLDG.append((b, pts_))
near_t, far_t = bmesh.new(), bmesh.new()
spots = list(OSM['trees'])
for row in OSM['tree_rows']:
    for (x0, y0), (x1, y1) in zip(row, row[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        for k in range(int(L // 8) + 1):
            t = k * 8 / max(L, 1e-6)
            if t <= 1: spots.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
for x, y in spots:
    if max(abs(x), abs(y)) > G_HALF - 6 or inside_poly(x, y, OUTLINE) or any(inside_poly(x, y, q) for _, q in BLDG): continue
    tree(near_t if max(abs(x), abs(y)) < AP - 3 else far_t, x, y, trng.uniform(6, 10), trng.uniform(2.2, 3.4))
new_obj('Trees', near_t, '05_Outside', [trunk, foliage]); far_trees = new_obj('Trees_Far', far_t, '06_Backdrop', [trunk, foliage])
bm = bmesh.new()
for b, pts_ in BLDG:
    area = abs(sum(pts_[k][0] * pts_[(k + 1) % len(pts_)][1] - pts_[(k + 1) % len(pts_)][0] * pts_[k][1] for k in range(len(pts_)))) / 2
    try:
        h = float((b.get('height') or '0').split()[0]) or (float(b['levels']) * 3.1 + 1.5 if b.get('levels') else 0.0)
    except ValueError:
        h = 0.0
    if not h: h = 6.5 if area < 160 else trng.choice((16.0, 19.0, 22.0, 25.0, 28.0))
    prism_poly(bm, pts_, G_Z, G_Z + h, trng.randrange(3), 3)
buildings = new_obj('Buildings', bm, '06_Backdrop', city + [city_roof])

# the floor inside the bowl: grass up to the wall round the field
FLOOR_Z = -0.05; FX0, FX1, FY0, FY1 = -64.0, 60.5, -44.5, 41.0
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
        'cam': ((0.0, 72.0, 34.0), (0.0, -12.0, 0.0), 46), 'corner': ((-58.0, -36.0, 1.8), (30.0, 40.0, 25.0), 70), 'high': ((0.0, 95.0, 30.0), (0.0, -40.0, 20.0), 62),
        'air': ((-300.0, -330.0, 250.0), (0.0, 0.0, 20.0), 40), 'street': ((20.0, -175.0, 9.0), (0.0, -60.0, 30.0), 60), 'end': ((150.0, 40.0, 30.0), (0.0, 0.0, 20.0), 60),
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
    bx = np.tanh(np.sin(np.pi * X / 5.25) * 5); by = np.tanh(np.sin(np.pi * Y / 5.6) * 5)          # mown in squares, both ways (photos 2026)
    return np.array((0.080, 0.200, 0.032), 'f') * (1 + 0.07 * bx * by + 0.035 * bx + 0.05 * vnoise(H, W, 300, 300) + 0.03 * vnoise(H, W, 40, 40) + 0.03 * rng.normal(0, 1, (H, W)).astype('f'))[..., None]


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
pitch_img = finish('cn_pitch', alb, grass_light, H, W)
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
floor_img = finish('cn_floor', alb, floor_light, H, W)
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
target.name = 'SpotifyCampNou'
select_only([far_ground, buildings, far_trees], far_ground)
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


