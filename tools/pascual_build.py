# Builds the Estadio Olímpico Pascual Guerrero (Cali, 1937; rebuilt for the U-20 World Cup of 2011;
# home of América de Cali) from nothing as it stands in 2026 and exports it for the game: an
# afternoon sun baked in.
#   blender -b --factory-startup --python tools/pascual_build.py -- <out.blend> <out.glb> <texture dir> [quick [shot ...]]
# The facts (photos on Wikimedia Commons 2016-2026, OpenStreetMap, the aerial picture):
#   - the plan: the bowl's front round the blue track (171 x 108 m on the aerial picture), its back
#     OpenStreetMap's stadium (232 x 145 m): shallow sides, deep ends
#   - a lower and an upper ring of royal blue seats, a walkway with a white fascia between them
#     (the barras' banners on its rail); in the Occidental a row of boxes under the upper ring and
#     the press boxes on its top under a flat roof
#   - all round the rest the roof of white membrane arches between white tubular trusses, their
#     legs down to the ground outside, floodlights along its inner edge; four lattice towers
#   - the scoreboard hung under the arches at the north end; outside the grass bank with UNIDAD
#     DEPORTIVA JORGE HERRERA BARONA in big orange letters; San Fernando and the foothills round it
# No sponsors' names. The frame: x along the pitch (37 degrees west of north), y a quarter turn left
# (the Occidental's side).
import bpy, bmesh, math, os, random, sys, time, json, bisect
import numpy as np
from mathutils import Vector, Matrix

ARGS = sys.argv[sys.argv.index('--') + 1:]
OUT_BLEND, OUT_GLB, TEX_DIR = ARGS[:3]
QUICK = 'quick' in ARGS[3:]
HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, 'pascual')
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
SUN_AZ, SUN_EL = math.radians(96.0), math.radians(45.0)         # an afternoon at 15:00 in Cali, from the west-south-west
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
def seat_mat(n, c): return image_material('M_Seat' + n, painted('pg_seat' + n, seat_tile(c)), 0.6)


def foliage_tex():
    t = np.ones((128, 128, 3), 'f') * np.array((0.05, 0.09, 0.03), 'f'); return np.clip(t * (1 + 0.35 * vnoise(128, 128, 6, 6) + 0.2 * rng.normal(0, 1, (128, 128)).astype('f'))[..., None], 0, 1)


# the seats: royal blue all round (photos 2023-2026), a few red and white blocks in the corners
BL1, BL2, RED, WHT = range(4)
seat_cols = [seat_mat('B1', (0.02, 0.10, 0.48)), seat_mat('B2', (0.015, 0.08, 0.40)), seat_mat('R', (0.62, 0.03, 0.04)), seat_mat('W', (0.80, 0.80, 0.80))]
conc = principled('M_Concrete', (0.55, 0.54, 0.51), 0.9); conc_dk = principled('M_ConcreteDark', (0.30, 0.30, 0.29), 0.9)
membrane = image_material('M_Membrane', load_asset('membrane.png'), 0.6)            # the roof's white arches
white_p = principled('M_White', (0.80, 0.80, 0.78), 0.6); dark = principled('M_Dark', (0.02, 0.02, 0.024), 0.9)
blue_p = principled('M_Fascia', (0.80, 0.80, 0.78), 0.6)                         # the walkway's white fascia (photos)
steel_w = principled('M_SteelWhite', (0.84, 0.84, 0.82), 0.4)                     # the roof's tubular trusses
orange_p = principled('M_Orange', (0.86, 0.22, 0.02), 0.5)                         # the big letters on the bank
grass_p = principled('M_Bank', (0.10, 0.20, 0.05), 0.95)
steel = principled('M_Steel', (0.35, 0.36, 0.37), 0.5, metallic=0.3)
lamp_m = principled('M_LampGlass', (0.85, 0.86, 0.86), 0.2)
track_m = principled('M_TrackGrey', (0.24, 0.26, 0.27), 0.9)
live = principled('M_LiveScreen', (1.0, 1.0, 1.0), 0.4, (0.10, 0.10, 0.14), 2.0)
IM = {n: image_material('M_' + n, load_asset(n + '.png'), 0.8) for n in ('boards', 'glass', 'ground', 'ground_far', 'hills')}
city = [image_material('M_City%d' % k, load_asset('city%d.png' % k), .9) for k in range(3)]
city_roof = principled('M_CityRoof', (0.42, 0.40, 0.37), 0.9)
foliage = image_material('M_Foliage', painted('pg_foliage', foliage_tex()), .95); trunk = principled('M_Trunk', (0.16, 0.12, 0.09), 0.9)

# ================================================================ the plan (metres; the pitch at z = 0, the streets round it at G_Z)
# the bowl lies between two outlines: its front round the blue track (measured on the aerial
# picture: 171 x 108 m) and its back (OpenStreetMap's stadium, 232 x 145 m): shallow sides, deep
# ends; the rows run between them, the outside beyond the back at true metres
FRONT_SE = (Vector((-4.5, -2.0, 0)), 85.5, 54.0, 2.5)
BACK_SE = (Vector((-3.0, 0.0, 0)), 116.0, 72.5, 3.0)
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
OCC = lambda p: p.y > 35 and abs(p.x + 4.0) < 58      # the Occidental: the straight of the west side, its boxes

# ================================================================ the tiers
SEATS = {}


def tier(name, rows, colour, keep=lambda p, k: True, z0=.37, aisle=3, mats=None):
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
            al = i % aisle == 0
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


def blues(p, k, q, s):
    # blue all round; in the corners of the ends a few blocks of red and white (photos 2016-2026)
    th = math.atan2(p.y, p.x) % (2 * math.pi)
    i = bisect.bisect_right(RING.th, th) - 1
    if abs(p.x) > 70 and abs(p.y) > 30 and (i // 3) % 5 == 0: return RED if k % 4 < 2 else WHT
    return BL1 if h01(i // 2, k // 3, 7) < 0.7 else BL2


# 28 rows between front and back: on the shallow sides 0.66 m apart, on the ends 1.07 m
# the lower ring: 13 rows from the wall round the track, 1.5 m to 6.7 m
LOW = [(0.6 + 1.43 * k, 2.03 + 1.43 * k, 1.5 + 0.40 * (k + 1)) for k in range(13)]
tier('Low', LOW, blues, z0=.42)
# the upper ring: 15 rows from the walkway, 7.9 m to 16 m; in the Occidental it stands 3.6 m
# higher over the boxes
UPR = [(20.6 + 1.4 * k, 22.0 + 1.4 * k, 7.9 + 0.54 * (k + 1)) for k in range(15)]
OCC_UP = 3.6
tier('Up', UPR, blues, keep=lambda p, k: not OCC(p), z0=.58)
tier('UpOcc', [(a, b, z + OCC_UP) for a, b, z in UPR], blues, keep=lambda p, k: OCC(p), z0=.58)
print('SEATS', SEATS, sum(SEATS.values()))
D_L, Z_L = LOW[-1][1], LOW[-1][2]
D_U, Z_U = UPR[-1][1], UPR[-1][2]

# ================================================================ the fronts, the walkway, the Occidental's boxes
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


NOT_OCC = lambda p: not OCC(p)
strip(bm, 0.0, 0.0, 1.6, 0); flat(bm, 0.0, 0.8, 1.6, 0)                                        # the wall round the field
strip(bm, -0.05, 1.6, 2.7, 4, inward=True)                                                     # its fence's rail
flat(bm, D_L, 20.6, Z_L, 0, keep=NOT_OCC); strip(bm, 20.6, Z_L, UPR[0][2] - 0.58, 1, keep=NOT_OCC)     # the walkway, its white fascia
strip(bm, D_L - 0.05, Z_L, Z_L + 1.1, 3, keep=NOT_OCC)                                                  # the rail the banners hang on
flat(bm, D_L, 19.6, Z_L, 0, keep=OCC); strip(gl, 20.4, Z_L, Z_L + OCC_UP + 0.4, 0, keep=OCC, uv_w=16.0)  # the Occidental's boxes
flat(bm, 19.6, 20.4, Z_L, 0, keep=OCC); strip(bm, 19.6, Z_L + OCC_UP + 0.4, UPR[0][2] + OCC_UP - 0.58, 1, keep=OCC)
flat(bm, 19.6, 20.6, Z_L + OCC_UP + 0.4, 0, keep=OCC, want=-UPV); flat(bm, 19.6, 20.6, UPR[0][2] + OCC_UP - 0.58, 0, keep=OCC)
# the rim: a walkway and a white parapet all round, higher behind the Occidental
flat(bm, D_U, D_U + 1.5, Z_U, 0, keep=NOT_OCC); strip(bm, D_U + 1.5, Z_U, Z_U + 1.2, 2, inward=True, keep=NOT_OCC)
flat(bm, D_U, D_U + 1.5, Z_U + OCC_UP, 0, keep=OCC)
strip(gl, D_U + 1.5, Z_U + OCC_UP, Z_U + OCC_UP + 3.4, 0, keep=OCC, uv_w=16.0)                          # the press boxes on the Occidental's top
new_obj('Fronts', bm, '02_Bowl', [conc, blue_p, white_p, steel, steel]); new_obj('Boxes', gl, '02_Bowl', [IM['glass']])

# the roof: white membrane arches between tubular trusses all round over the upper ring (photos),
# a flat roof with a fascia over the Occidental's press boxes; floodlights along the inner edge
bm, mb = bmesh.new(), bmesh.new()
R_IN, R_OUT, ZR_IN, ZR_OUT, ARCH = 19.0, D_U + 4.0, Z_U + 4.6, Z_U + 6.0, 4.2
RIB = 4                                                                # a truss every fourth node (about 12 m)
for i in range(0, RING.N, RIB):
    a_in, a_out = RING.at(i, R_IN), RING.at(i, R_OUT)
    j = i + RIB
    if not (OCC(a_in) and OCC(RING.at(j, R_IN))):
        for k in range(8):                                             # the arch, across from truss to truss
            for v in range(4):
                def P_(uu, vv):
                    p = RING.at(i, R_IN + (R_OUT - R_IN) * vv).lerp(RING.at(j, R_IN + (R_OUT - R_IN) * vv), uu)
                    z = ZR_IN + (ZR_OUT - ZR_IN) * vv + ARCH * math.sin(math.pi * uu) * (0.55 + 0.45 * math.sin(math.pi * min(1.0, 0.25 + vv)))
                    return Vector((p.x, p.y, z))
                u0, u1, v0, v1 = k / 8, (k + 1) / 8, v / 4, (v + 1) / 4
                q = [P_(u0, v0), P_(u1, v0), P_(u1, v1), P_(u0, v1)]
                face(mb, q, UPV, 0, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
                face(mb, q[::-1], -UPV, 0, [(u0, v1), (u1, v1), (u1, v0), (u0, v0)])
    if OCC(a_in) and OCC(RING.at(i - RIB, R_IN)) and OCC(RING.at(j, R_IN)):
        continue
    top_in, top_out = a_in + Vector((0, 0, ZR_IN)), a_out + Vector((0, 0, ZR_OUT))
    bot_out = a_out + Vector((0, 0, ZR_OUT - 3.0)); bot_mid = RING.at(i, (R_IN + R_OUT) / 2) + Vector((0, 0, (ZR_IN + ZR_OUT) / 2 - 1.8))
    tube(bm, top_in, top_out, 0.3, 0, 6, step=6.0)                    # the truss: top chord, bottom chord, struts
    tube(bm, top_in, bot_mid, 0.22, 0, 6); tube(bm, bot_mid, bot_out, 0.22, 0, 6)
    tube(bm, bot_mid, top_out, 0.14, 0, 4, trim=0.3); tube(bm, bot_mid, RING.at(i, (R_IN * 3 + R_OUT) / 4) + Vector((0, 0, ZR_IN + 0.4)), 0.14, 0, 4, trim=0.3)
    g = RING.at(i, R_OUT + 7.0)                                        # its legs down to the ground outside
    tube(bm, top_out, Vector((g.x, g.y, G_Z)), 0.35, 0, 8, step=6.0)
    tube(bm, bot_out, RING.at(i, D_U + 1.6) + Vector((0, 0, Z_U - 2.0)), 0.25, 0, 6)
    for kk in range(2):                                                # the floodlights on the inner edge
        q = a_in.lerp(RING.at(j, R_IN), (kk + 0.5) / 2); o = RING.nrm(i, R_IN)
        box(bm, (q.x, q.y), (-o.y, o.x), 0.5, (o.x, o.y), 0.3, ZR_IN - 0.9, ZR_IN - 0.1, 1)
ZO = Z_U + OCC_UP + 3.6                                                 # the Occidental's flat roof over its press boxes
flat(bm, R_IN - 2.0, D_U + 2.0, ZO + 1.2, 2, keep=OCC); flat(bm, R_IN - 2.0, D_U + 2.0, ZO, 2, want=-UPV, keep=OCC)
strip(bm, R_IN - 2.0, ZO, ZO + 1.2, 3, keep=OCC)
for i in range(0, RING.N, 2):
    q = RING.P(i, .5, R_IN - 1.0)
    if OCC(q):
        o = RING.nrm(i, R_IN); box(bm, (q.x, q.y), (-o.y, o.x), 0.5, (o.x, o.y), 0.3, ZO - 0.8, ZO, 1)
new_obj('Roof', bm, '04_Roof', [steel_w, lamp_m, conc_dk, white_p]); new_obj('Membrane', mb, '04_Roof', [membrane])

# the scoreboard under the arches at the north end (photos 2017): a screen hung over the upper ring
sb = bmesh.new(); bm = bmesh.new()
k_n = min(range(RING.N), key=lambda k: abs(((RING.th[k] + math.pi) % (2 * math.pi)) - math.pi))
pn = RING.at(k_n, R_IN + 4.0); SBW, SBH, SBZ = 11.0, 5.5, ZR_IN - 6.3
o = RING.nrm(k_n, R_IN); t_ = Vector((-o.y, o.x, 0))
A, B_ = pn - t_ * SBW / 2, pn + t_ * SBW / 2
face(sb, [(B_.x, B_.y, SBZ), (A.x, A.y, SBZ), (A.x, A.y, SBZ + SBH), (B_.x, B_.y, SBZ + SBH)], -o, 0, [(0, 0), (1, 0), (1, 1), (0, 1)])     # read the right way up from the pitch
box(bm, (pn.x + o.x * 0.5, pn.y + o.y * 0.5), (t_.x, t_.y), SBW / 2 + 0.25, (o.x, o.y), 0.45, SBZ - 0.25, SBZ + SBH + 0.25, 0)
for w in (-SBW / 3, SBW / 3):
    q = pn + t_ * w + o * 0.5; tube(bm, Vector((q.x, q.y, SBZ + SBH)), Vector((q.x, q.y, ZR_IN + 1.5)), 0.08, 0, 4)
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
    c = V(sx * 7.5 - 4.0, 41.5)
    face(bd, [c + V(-4.5, -1.2, 0), c + V(4.5, -1.2, 0), c + V(4.5, -1.2, 2.0), c + V(-4.5, -1.2, 2.0)], V(0, -1), 2)
    face(bd, [c + V(-4.5, -1.2, 2.0), c + V(4.5, -1.2, 2.0), c + V(4.5, 1.2, 2.2), c + V(-4.5, 1.2, 2.2)], UPV, 2)
    obox(bd, c + V(0, .4, .4), V(1, 0), V(0, 1), UPV, 4.2, .5, .4, 3)
new_obj('Boards', bd, '02_Bowl', [IM['boards'], conc_dk, principled('M_BenchGlass', (0.30, 0.34, 0.36), 0.3), seat_cols[RED]])

# ================================================================ the floodlights: four lattice towers outside the corners (photos 2016-2023)
def tower(bm, c, h, face_to):
    w0, w1 = 3.2, 1.4
    cs = [Vector((sx, sy, 0)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for k in range(int(h / 3.0)):
        z0, z1 = k * 3.0, (k + 1) * 3.0
        wa, wb = w0 + (w1 - w0) * z0 / h, w0 + (w1 - w0) * z1 / h
        for q in range(4):
            a = c + cs[q] * wa / 2 + Vector((0, 0, G_Z + z0)); b = c + cs[q] * wb / 2 + Vector((0, 0, G_Z + z1))
            tube(bm, a, b, 0.12, 0, 4)
            a2 = c + cs[(q + 1) % 4] * wb / 2 + Vector((0, 0, G_Z + z1))
            tube(bm, a, a2, 0.05, 0, 4)
    d = (Vector((face_to[0], face_to[1], 0)) - c); d.z = 0; d.normalize(); s_ = Vector((-d.y, d.x, 0))
    top = c + Vector((0, 0, G_Z + h))
    for r in range(4):
        for k in range(6):
            q = top + s_ * (k - 2.5) * 1.3 + Vector((0, 0, 1.0 + r * 1.2)) + d * 0.4
            box(bm, (q.x, q.y), (s_.x, s_.y), 0.55, (d.x, d.y), 0.3, q.z - 0.5, q.z + 0.5, 1)
    abox(bm, top.x - 4.2, top.x + 4.2, top.y - 4.2, top.y + 4.2, G_Z + h, G_Z + h + 0.3, 0)


bm = bmesh.new()
for th_deg in (33.0, 147.0, 213.0, 327.0):
    th = math.radians(th_deg)
    k = min(range(RING.N), key=lambda k: abs(((RING.th[k] - th + math.pi) % (2 * math.pi)) - math.pi))
    c = RING.at(k, DN + 14.0)
    tower(bm, c, 46.0, (0.0, 0.0))
new_obj('Floodlights', bm, '04_Roof', [steel, lamp_m])

# ================================================================ outside: the underside of the rings, the grass bank round the foot with
# the Unidad Deportiva's big orange letters, the concourse's walls
bm = bmesh.new()
for i in range(RING.N):                                                  # the upper ring's underside, out to its back
    a0, a1 = RING.at(i, 20.6), RING.at(i + 1, 20.6)
    b0, b1 = RING.at(i, D_U + 1.5), RING.at(i + 1, D_U + 1.5)
    up = OCC_UP if OCC(a0) else 0.0
    face(bm, [(a0.x, a0.y, Z_L + up - 0.5), (a1.x, a1.y, Z_L + up - 0.5), (b1.x, b1.y, Z_U + up - 1.0), (b0.x, b0.y, Z_U + up - 1.0)], Vector((0, 0, -1)), 0)
    face(bm, [(b0.x, b0.y, Z_U + up - 1.0), (b1.x, b1.y, Z_U + up - 1.0), (b1.x, b1.y, Z_U + up + (4.6 if up else 1.2)), (b0.x, b0.y, Z_U + up + (4.6 if up else 1.2))], RING.nrm(i, D_U), 0)
    c0, c1 = RING.at(i, D_L + 0.4), RING.at(i + 1, D_L + 0.4)            # the concourse wall under it
    face(bm, [(c0.x, c0.y, G_Z), (c1.x, c1.y, G_Z), (c1.x, c1.y, Z_L - 0.5), (c0.x, c0.y, Z_L - 0.5)], RING.nrm(i, D_L), 1)
    g0, g1 = RING.at(i, D_U + 14.0), RING.at(i + 1, D_U + 14.0)          # the grass bank
    e0, e1 = RING.at(i, D_U + 1.6), RING.at(i + 1, D_U + 1.6)
    face(bm, [(g0.x, g0.y, G_Z), (g1.x, g1.y, G_Z), (e1.x, e1.y, G_Z + 3.6), (e0.x, e0.y, G_Z + 3.6)], UPV, 2)
new_obj('Outside', bm, '05_Outside', [conc, conc_dk, grass_p])


def letters(body, size, depth, loc, facing, tilt, name, mat):
    cu = D.curves.new('T_' + name, 'FONT'); cu.body = body; cu.size = size; cu.extrude = depth; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    cu.font = D.fonts.load(os.path.join(HERE, 'fonts', 'Montserrat-ExtraBold.ttf'))
    o = D.objects.new('T_' + name, cu); D.collections['05_Outside'].objects.link(o)
    o.location = loc; o.rotation_euler = (math.pi / 2 - tilt, 0, math.atan2(facing.y, facing.x) - math.pi / 2)
    bpy.context.view_layer.update()
    me = D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    nobj = D.objects.new(name, me); nobj.matrix_world = o.matrix_world.copy(); D.collections['05_Outside'].objects.link(nobj)
    D.objects.remove(o, do_unlink=True); me.materials.clear(); me.materials.append(mat)
    return nobj


k_e = min(range(RING.N), key=lambda k: abs(((RING.th[k] + math.pi / 2 + math.pi) % (2 * math.pi)) - math.pi))   # the bank on the east side
pe = RING.at(k_e, D_U + 8.0); oe = RING.nrm(k_e, D_U)
letters('UNIDAD DEPORTIVA', 2.4, 0.4, pe + oe * 0.5 + Vector((0, 0, G_Z + 2.4)), oe, 0.25, 'Letters1', orange_p)
letters('JORGE HERRERA BARONA', 3.2, 0.4, pe + oe * 2.6 + Vector((0, 0, G_Z + 1.4)), oe, 0.25, 'Letters2', orange_p)

# ================================================================ the streets round it, the trees, San Fernando, the foothills (OpenStreetMap)
AP, G_HALF = 210.0, 420.0
OUT_POLY = [(RING.at(i, D_L + 0.5).x, RING.at(i, D_L + 0.5).y) for i in range(RING.N)]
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


trng = random.Random(1937)
BLDG = []
for b in OSM['buildings']:
    pts_ = b['pts'][:-1] if b['pts'][0] == b['pts'][-1] else b['pts']
    if len(pts_) < 3 or max(max(abs(x), abs(y)) for x, y in pts_) > G_HALF - 45 or any(inside_poly(x, y, OUTLINE) for x, y in pts_): continue
    BLDG.append((b, pts_))
near_t, far_t = bmesh.new(), bmesh.new()
for x, y in OSM['trees']:
    if max(abs(x), abs(y)) > G_HALF - 45 or inside_poly(x, y, OUTLINE) or any(inside_poly(x, y, q) for _, q in BLDG): continue
    tree(near_t if max(abs(x), abs(y)) < AP - 3 else far_t, x, y, trng.uniform(8, 15), trng.uniform(3.0, 5.0))
new_obj('Trees', near_t, '05_Outside', [trunk, foliage]); far_trees = new_obj('Trees_Far', far_t, '06_Backdrop', [trunk, foliage])
bm = bmesh.new()
for b, pts_ in BLDG:
    area = abs(sum(pts_[k][0] * pts_[(k + 1) % len(pts_)][1] - pts_[(k + 1) % len(pts_)][0] * pts_[k][1] for k in range(len(pts_)))) / 2
    try:
        h = float((b.get('height') or '0').split()[0]) or (float(b['levels']) * 3.0 + 1.5 if b.get('levels') else 0.0)
    except ValueError:
        h = 0.0
    if not h: h = 12.0 if area > 2500 else trng.choice((6.0, 7.0, 9.0, 12.0, 15.0))
    prism_poly(bm, pts_, G_Z, G_Z + h, trng.randrange(3), 3)
# San Fernando's houses where OpenStreetMap draws none: low blocks along the streets, filling the
# town's squares outside the Unidad Deportiva (the aerial picture: houses wall to wall)
RM = 2.0; NG = int(2 * G_HALF / RM)
road = np.zeros((NG, NG), bool)
def cell(x, y): return int((x + G_HALF) / RM), int((y + G_HALF) / RM)
for r in OSM['roads']:
    if r['type'] in ('footway', 'path', 'steps', 'cycleway', 'track'): continue
    w_ = {'primary': 9, 'secondary': 8, 'tertiary': 7, 'trunk': 10}.get(r['type'], 5)
    for (x0, y0), (x1, y1) in zip(r['pts'], r['pts'][1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        for k in range(int(L / 1.0) + 1):
            t = k / max(1, int(L / 1.0)); x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            cx_, cy_ = cell(x, y); rr_ = int(w_ / RM)
            if not (rr_ <= cx_ < NG - rr_ and rr_ <= cy_ < NG - rr_): continue          # off the map: a negative end would slice it all
            road[cy_ - rr_:cy_ + rr_ + 1, cx_ - rr_:cx_ + rr_ + 1] = True
taken = road.copy()
for _, q in BLDG:
    xs_, ys_ = [a for a, b in q], [b for a, b in q]
    (ca, cb), (cc, cd) = cell(min(xs_), min(ys_)), cell(max(xs_), max(ys_))
    taken[max(0, cb - 1):cd + 2, max(0, ca - 1):cc + 2] = True
for y in np.arange(-G_HALF + 50, G_HALF - 50, 13.0):
    for x in np.arange(-G_HALF + 50, G_HALF - 50, 11.0):
        if math.hypot(x / 1.6, y) < 150 or inside_poly(x, y, OUTLINE): continue           # the Unidad Deportiva round the stadium
        w_, d_ = trng.uniform(8.5, 10.5), trng.uniform(10.0, 12.0)
        ca, cb = cell(x - w_ / 2, y - d_ / 2); cc, cd = cell(x + w_ / 2, y + d_ / 2)
        if taken[max(0, cb):cd + 1, max(0, ca):cc + 1].any(): continue
        taken[max(0, cb):cd + 1, max(0, ca):cc + 1] = True
        h = trng.choice((6.0, 6.5, 7.5, 9.0, 9.0, 12.0, 15.0))
        prism_poly(bm, [(x - w_ / 2, y - d_ / 2), (x + w_ / 2, y - d_ / 2), (x + w_ / 2, y + d_ / 2), (x - w_ / 2, y + d_ / 2)], G_Z, G_Z + h, trng.randrange(3), 3)
buildings = new_obj('Buildings', bm, '06_Backdrop', city + [city_roof])
# the foothills of the Farallones at the edge in the west, standing over the Occidental as from
# the stands; the city flat elsewhere
bm = bmesh.new()
def hill_z(x, y, f_):
    ang = math.atan2(y, x)
    w_ = math.cos(ang - math.radians(126.0))                                                    # the west: bearing 270 in this frame
    base = 4.0 + 38.0 * max(0.0, w_) ** 1.5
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

# the floor inside the bowl: the pitch, the blue track round it
FLOOR_Z = -0.05; FX0, FX1, FY0, FY1 = -92.0, 84.0, -58.0, 54.0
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
        'cam': ((0.0, 80.0, 26.0), (0.0, -12.0, 0.0), 46), 'east': ((0.0, 45.0, 10.0), (0.0, -90.0, 14.0), 66), 'occ': ((10.0, -50.0, 12.0), (0.0, 80.0, 18.0), 66),
        'air': ((-300.0, -330.0, 250.0), (0.0, 0.0, 20.0), 40), 'out': ((60.0, -125.0, 3.0), (0.0, -70.0, 14.0), 62), 'north': ((-60.0, 0.0, 8.0), (100.0, 0.0, 16.0), 66),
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
pitch_img = finish('pg_pitch', alb, grass_light, H, W)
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
# the blue track round the pitch (photos): eight lanes, its straights along the pitch, white lines
cxq = np.maximum(np.abs(X) - 42.2, 0)
rr = np.hypot(cxq, Y)
trk = ((rr > 36.5) & (rr < 46.3))[..., None]
lane = (np.abs(((rr - 36.5) / 1.22) - np.round((rr - 36.5) / 1.22)) * 1.22 < 0.035)[..., None] & trk
outer = (rr >= 46.3)[..., None]
blue = np.array((0.15, 0.29, 0.55), 'f') * (1 + 0.04 * rng.normal(0, 1, (H, W, 1)).astype('f'))
alb = np.where(trk, blue, alb); alb = np.where(outer, blue * 0.9, alb); alb = np.where(lane, np.array((0.80, 0.82, 0.84), 'f'), alb)
floor_img = finish('pg_floor', alb, floor_light, H, W)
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
target.name = 'PascualGuerrero'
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


