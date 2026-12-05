# Makes the pictures tools/sofi_build.py needs (SoFi Stadium, Inglewood: 'Los
# Angeles Stadium' at the World Cup of 2026): the blue World Cup ribbons on the
# tiers' fronts and the boards (photos 5, 6, 12, 13: white waves and stars,
# FIFA WORLD CUP 2026, LOS ANGELES), the canopy's ETFE panels with their steel
# and the aluminium round them (photos 1, 4, 8, 9, 12), the glass of the
# concourses, and the ground from OpenStreetMap.
#   python3 tools/sofi_assets.py
import os, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'sofi')
BOLD = os.path.join(HERE, 'fonts', 'Montserrat-ExtraBold.ttf')
COND = os.path.join(HERE, 'fonts', 'BarlowCondensed-ExtraBold.ttf')
os.makedirs(OUT, exist_ok=True)
font = lambda h, f=BOLD: ImageFont.truetype(f, int(h))
rng = np.random.default_rng(2026)
NAVY, BLUE, WHITE, GOLD = (16, 30, 120), (30, 60, 200), (248, 248, 250), (232, 196, 110)


def star(d, cx, cy, r, fill):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + math.pi * k / 5
        rr = r if k % 2 == 0 else r * 0.42
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=fill)


def waves(W, H, x0, x1, seed=0):
    # the World Cup's ribbon of white lines, bending across a blue ground (photos 5, 6, 13)
    a = np.zeros((H, W, 3), 'f')
    y = np.arange(H)[:, None] / H; x = np.arange(W)[None, :]
    g = np.clip((x - x0) / max(1, x1 - x0), 0, 1)
    a[:] = np.array(NAVY, 'f')
    a += (np.array(BLUE, 'f') - np.array(NAVY, 'f')) * (0.35 + 0.65 * np.sin(np.pi * y))[..., None]
    for k in range(7):
        c = 0.25 + 0.08 * k + 0.18 * np.sin(2 * np.pi * (x / 900.0 + seed * .3) + k * .25) * g
        m = np.abs(y - c) < 0.014
        a[m & (g > 0.02)] = (226, 232, 250)
    return a


def ribbon():
    # the tiers' fronts: 2 m high, 80 px a metre, 51.2 m a picture
    W, H = 4096, 160
    a = waves(W, H, 0, W)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for k, text in enumerate(('FIFA WORLD CUP 2026', 'LOS ANGELES', 'FIFA WORLD CUP 2026', 'LOS ANGELES')):
        x0 = k * 1024
        d.rectangle([x0 + 40, 26, x0 + 640, H - 26], fill=NAVY)
        d.text((x0 + 340, H / 2), text, font=font(64 if 'FIFA' in text else 76, COND), fill=WHITE if 'FIFA' in text else GOLD, anchor='mm')
        for j in range(3): star(d, x0 + 720 + j * 70, H / 2 + (j - 1) * 14, 18, WHITE)
    im.save(os.path.join(OUT, 'ribbon.png'))


def boards():
    # the boards round the pitch (photos 5, 12, 13): blue, the competition and the city
    W, H = 2048, 96
    a = waves(W, H, 0, W, 1)
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for k in range(2):
        x0 = k * 1024
        d.rectangle([x0 + 20, 12, x0 + 600, H - 12], fill=NAVY)
        d.text((x0 + 310, H / 2 + 2), 'FIFA WORLD CUP 2026', font=font(54, COND), fill=WHITE, anchor='mm')
        d.rectangle([x0 + 650, 12, x0 + 990, H - 12], fill=NAVY)
        d.text((x0 + 820, H / 2 + 2), 'LOS ANGELES', font=font(50, COND), fill=GOLD, anchor='mm')
    im.save(os.path.join(OUT, 'boards.png'))


def etfe():
    # one panel of the canopy, 18.3 m (60 ft) square: the cushion's frit, its steel
    # frame, the cables of the net across it (photos 1, 4, 12); 28 px a metre
    S = 512
    y, x = np.mgrid[0:S, 0:S].astype('f') / S
    a = np.zeros((S, S, 3), 'f'); a[:] = (214, 222, 230)
    a *= (1 - 0.05 * ((np.sin(x * S * .9) > .6) & (np.sin(y * S * .9) > .6)))[..., None]          # the frit's dots
    a *= (1 - 0.06 * np.sin(np.pi * x) * np.sin(np.pi * y))[..., None]
    frame = (np.minimum(x, 1 - x) < 0.012) | (np.minimum(y, 1 - y) < 0.012)
    a[frame] = (70, 74, 82)
    for t in (1 / 3, 2 / 3):                                                                       # the net's cables
        a[np.abs(x - t) < 0.004] = (110, 114, 120); a[np.abs(y - t) < 0.004] = (110, 114, 120)
    diag = np.abs(x - y) < 0.005
    a[diag] = (120, 124, 130)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'etfe.png'))
    # the perforated aluminium round it: white panels in courses
    S2 = 256; im = np.zeros((S2, S2, 3), 'f'); im[:] = (226, 226, 222)
    yy, xx = np.mgrid[0:S2, 0:S2]
    im[(yy % 64) < 2] = (180, 180, 176); im[(xx % 128) < 2] = (190, 190, 186)
    im *= (1 + 0.025 * rng.normal(0, 1, (S2, S2)))[..., None]
    Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'rim.png'))


def glass():
    # the concourses' glass between white fins (photo 7)
    W, H = 512, 256
    a = np.zeros((H, W, 3), 'f'); a[:] = (70, 92, 110)
    y = np.arange(H)[:, None]; x = np.arange(W)[None, :]
    a[:, :] = a * (1 + 0.25 * (1 - y / H))[..., None]
    a[np.broadcast_to((x % 64) < 6, (H, W))] = (232, 232, 228)
    a[np.broadcast_to((y % 128) < 8, (H, W))] = (232, 232, 228)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'glass.png'))


def ground():
    H, P = 360.0, 2048
    osm = json.load(open(os.path.join(OUT, 'osm.json'))); S = P / (2 * H)
    T = lambda q: ((q[0] + H) * S, (H - q[1]) * S)
    base = np.ones((P, P, 3)) * np.array((176, 168, 152))
    base *= 1 + .012 * np.kron(rng.normal(0, 1, (P // 8, P // 8, 1)), np.ones((8, 8, 1)))
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for g in osm['parking']:
        if len(g) > 2: d.polygon([T(q) for q in g], fill=(96, 96, 98))
    for g in osm['squares']:
        if len(g) > 2: d.polygon([T(q) for q in g], fill=(206, 200, 188))
    for g in osm['grass']:
        if len(g) > 2: d.polygon([T(q) for q in g], fill=(112, 128, 74))
    for p in osm['pitches']:
        d.polygon([T(q) for q in p['pts']], fill=(84, 130, 64))
    for g in osm['water']:
        if len(g) > 2: d.polygon([T(q) for q in g], fill=(70, 120, 140))
    Wd = {'motorway': 18, 'trunk': 16, 'primary': 14, 'secondary': 12, 'tertiary': 10, 'residential': 8, 'service': 6, 'unclassified': 8, 'footway': 3, 'busway': 9}
    for r in sorted(osm['roads'], key=lambda r: Wd.get(r['type'], 3)):
        if r.get('tunnel') or (r.get('layer') or '0').startswith('-'): continue
        d.line([T(q) for q in r['pts']], fill=(196, 190, 176) if r['type'] in ('footway', 'path', 'steps', 'pedestrian', 'cycleway') else (70, 70, 74),
               width=max(1, int(Wd.get(r['type'], 3) * S)), joint='curve')
    im.filter(ImageFilter.GaussianBlur(.5)).save(os.path.join(OUT, 'ground.png'))


ribbon(); boards(); etfe(); glass(); ground()
print('written to', OUT)
