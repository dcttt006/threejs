# Makes the pictures tools/akron_build.py needs (Estadio Akron, Zapopan; 'Estadio Guadalajara' at
# the World Cup of 2026): the LED ribbons on the tiers' fronts and the boards round the pitch,
# the boxes' glass, the roof's white membrane with its ribs, the grass of the 'volcano' round it,
# the ground (OSM).
#   python3 tools/akron_assets.py
import os, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'akron')
BOLD = os.path.join(HERE, 'fonts', 'Montserrat-ExtraBold.ttf')
COND = os.path.join(HERE, 'fonts', 'BarlowCondensed-ExtraBold.ttf')
os.makedirs(OUT, exist_ok=True)
font = lambda h, f=BOLD: ImageFont.truetype(f, int(h))
rng = np.random.default_rng(2010)
NAVY, BLUE, WHITE, GOLD, PINK = (12, 22, 70), (26, 52, 170), (248, 248, 250), (230, 192, 100), (214, 40, 110)


def ribbon():
    # the LED ribbons: 1 m high, 48 m a picture (3072 x 64)
    W, H = 3072, 64
    im = Image.new('RGB', (W, H), NAVY); d = ImageDraw.Draw(im)
    for k, text in enumerate(('FIFA WORLD CUP 2026', 'GUADALAJARA', 'FIFA WORLD CUP 2026', 'GUADALAJARA')):
        x0 = k * 768
        d.rectangle([x0 + 8, 8, x0 + 20, H - 8], fill=GOLD)
        d.text((x0 + 384, H / 2 + 1), text, font=font(40, COND), fill=WHITE if 'FIFA' in text else GOLD, anchor='mm')
    im.save(os.path.join(OUT, 'ribbon.png'))


def boards():
    W, H = 2048, 64
    im = Image.new('RGB', (W, H), BLUE); d = ImageDraw.Draw(im)
    for k in range(2):
        x0 = k * 1024
        d.text((x0 + 380, H / 2 + 1), 'FIFA WORLD CUP 2026', font=font(44, COND), fill=WHITE, anchor='mm')
        d.rectangle([x0 + 700, 6, x0 + 1010, H - 6], fill=NAVY)
        d.text((x0 + 855, H / 2 + 1), 'GUADALAJARA', font=font(36, COND), fill=GOLD, anchor='mm')
    im.save(os.path.join(OUT, 'boards.png'))


def glass():
    W, H = 512, 128
    a = np.zeros((H, W, 3), 'f'); a[:] = (38, 44, 50)
    y = np.arange(H)[:, None]; x = np.arange(W)[None, :]
    a[np.broadcast_to(y > H * .5, (H, W))] = (80, 66, 52)
    a[np.broadcast_to((x % 64) < 3, (H, W))] = (214, 214, 210)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'glass.png'))


def membrane():
    # the roof's underside: white membrane, a rib every 6 m (photos: the ribs run out from the opening)
    S = 256
    a = np.zeros((S, S, 3), 'f'); a[:] = (232, 232, 228)
    x = np.arange(S)[None, :]
    a[np.broadcast_to((x % 64) < 5, (S, S))] = (176, 178, 176)
    a *= (1 + 0.02 * rng.normal(0, 1, (S, S)))[..., None]
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'membrane.png'))


def grass():
    S = 256
    a = np.zeros((S, S, 3), 'f'); a[:] = (70, 112, 44)
    a *= (1 + 0.12 * rng.normal(0, 1, (S, S)))[..., None]
    a = np.array(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1))).astype('f')
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'grass.png'))


def ground():
    H, P = 360.0, 2048
    osm = json.load(open(os.path.join(OUT, 'osm.json'))); S = P / (2 * H)
    T = lambda q: ((q[0] + H) * S, (H - q[1]) * S)
    base = np.ones((P, P, 3)) * np.array((168, 160, 146))
    base *= 1 + .012 * np.kron(rng.normal(0, 1, (P // 8, P // 8, 1)), np.ones((8, 8, 1)))
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for g in osm['grass'] + osm['park']:
        if len(g) > 2: d.polygon([T(q) for q in g], fill=(96, 122, 62))
    for g in osm['parking']:
        if len(g) > 2: d.polygon([T(q) for q in g], fill=(98, 98, 100))
    for g in osm['squares']:
        if len(g) > 2: d.polygon([T(q) for q in g], fill=(200, 196, 186))
    Wd = {'motorway': 18, 'trunk': 16, 'primary': 14, 'secondary': 12, 'tertiary': 10, 'residential': 8, 'service': 6, 'unclassified': 8, 'footway': 3}
    for r in sorted(osm['roads'], key=lambda r: Wd.get(r['type'], 3)):
        if r.get('tunnel') or (r.get('layer') or '0').startswith('-'): continue
        d.line([T(q) for q in r['pts']], fill=(196, 190, 176) if r['type'] in ('footway', 'path', 'steps', 'pedestrian', 'cycleway') else (70, 70, 74),
               width=max(1, int(Wd.get(r['type'], 3) * S)), joint='curve')
    im.filter(ImageFilter.GaussianBlur(.5)).save(os.path.join(OUT, 'ground.png'))


ribbon(); boards(); glass(); membrane(); grass(); ground()
print('written to', OUT)
