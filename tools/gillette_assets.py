# Makes the pictures tools/gillette_build.py needs (Gillette Stadium, Foxborough; 'Boston Stadium' at
# the World Cup of 2026): the World Cup's blue LED ribbons on the tiers' fronts with BOSTON in gold,
# #FIFAWorldCup and FIFA WORLD CUP 2026 in white and the gold ornaments (the World Cup's photos of
# England - Ghana), the boards round the pitch, the boxes' glass, the grey concrete and steel outside,
# the six navy banners of the titles over the south end's screen (photos), the ground (OSM).
#   python3 tools/gillette_assets.py
import os, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'gillette')
BOLD = os.path.join(HERE, 'fonts', 'Montserrat-ExtraBold.ttf')
COND = os.path.join(HERE, 'fonts', 'BarlowCondensed-ExtraBold.ttf')
os.makedirs(OUT, exist_ok=True)
font = lambda h, f=BOLD: ImageFont.truetype(f, int(h))
rng = np.random.default_rng(2002)
NAVY, BLUE, WHITE, GOLD, GOLD_LT, SILVER = (14, 24, 80), (30, 62, 180), (248, 248, 250), (210, 160, 84), (240, 200, 140), (196, 200, 208)


def ornament(d, cx, cy, r):
    # the gold swirl of the host city's look: rings and a fan (photos)
    for k in range(3):
        rr = r * (1 - .28 * k); d.arc([cx - rr, cy - rr, cx + rr, cy + rr], 200, 340, fill=GOLD if k % 2 else GOLD_LT, width=max(2, int(r * .09)))
    for k in range(7):
        a = math.radians(200 + 20 * k); d.line([(cx, cy), (cx + r * .55 * math.cos(a), cy + r * .55 * math.sin(a))], fill=GOLD_LT, width=max(2, int(r * .06)))


def ribbon():
    # the LED ribbons: 1.2 m high, 48 m a picture (3072 x 77)
    W, H = 3072, 77
    im = Image.new('RGB', (W, H), BLUE); d = ImageDraw.Draw(im)
    for y in range(H): d.line([(0, y), (W, y)], fill=tuple(int(a + (b - a) * y / H) for a, b in zip((36, 70, 196), (18, 36, 120))))
    for k, (text, col) in enumerate((('BOSTON', GOLD_LT), ('#FIFAWorldCup', WHITE), ('FIFA WORLD CUP 2026', WHITE), ('BOSTON', GOLD_LT))):
        x0 = k * 768
        ornament(d, x0 + 70, H - 4, 46); ornament(d, x0 + 700, H - 4, 46)
        d.text((x0 + 385, H / 2 + 1), text, font=font(42 if len(text) < 14 else 34), fill=col, anchor='mm')
    im.save(os.path.join(OUT, 'ribbon.png'))


def boards():
    W, H = 2048, 64
    im = Image.new('RGB', (W, H), BLUE); d = ImageDraw.Draw(im)
    for k in range(2):
        x0 = k * 1024
        d.text((x0 + 330, H / 2 + 1), 'FIFA WORLD CUP 2026', font=font(44, COND), fill=WHITE, anchor='mm')
        d.rectangle([x0 + 680, 6, x0 + 1010, H - 6], fill=NAVY); ornament(d, x0 + 700, H - 6, 30)
        d.text((x0 + 860, H / 2 + 1), 'BOSTON', font=font(40, COND), fill=GOLD_LT, anchor='mm')
    im.save(os.path.join(OUT, 'boards.png'))


def glass():
    W, H = 512, 128
    a = np.zeros((H, W, 3), 'f'); a[:] = (36, 42, 52)
    y = np.arange(H)[:, None]; x = np.arange(W)[None, :]
    a[np.broadcast_to(y > H * .55, (H, W))] = (78, 70, 62)
    a[np.broadcast_to((x % 64) < 3, (H, W))] = (176, 180, 186)
    a[np.broadcast_to(y < 6, (H, W))] = (176, 180, 186)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'glass.png'))


def facade():
    # outside, 32 m a picture: grey precast concrete in storeys, steel frames and dark openings (photos 19, 20, 24)
    W, H = 512, 256
    a = np.zeros((H, W, 3), 'f'); a[:] = (150, 148, 142)
    y = np.arange(H)[:, None]; x = np.arange(W)[None, :]
    a[np.broadcast_to((y % 64) < 6, (H, W))] = (112, 114, 118)
    op = ((y % 64) > 16) & ((y % 64) < 50) & ((x % 128) > 14) & ((x % 128) < 114)
    a[np.broadcast_to(op, (H, W))] = (58, 62, 70)
    a[np.broadcast_to(op & ((x % 32) < 3), (H, W))] = (170, 172, 176)
    a *= (1 + 0.02 * rng.normal(0, 1, (H, W)))[..., None]
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'facade.png'))


def banners():
    # the six banners of the titles over the south end's screen: navy, silver letters (photo of England - Ghana)
    W, H = 1536, 512
    im = Image.new('RGB', (W, H), (60, 62, 66)); d = ImageDraw.Draw(im)
    for k, yr in enumerate(('2001', '2003', '2004', '2014', '2016', '2018')):
        x0 = 16 + k * 252
        d.rectangle([x0, 10, x0 + 220, H - 10], fill=NAVY, outline=SILVER, width=5)
        d.text((x0 + 110, 70), 'NEW ENGLAND', font=font(22, COND), fill=WHITE, anchor='mm')
        d.ellipse([x0 + 50, 120, x0 + 170, 240], outline=SILVER, width=6)
        d.text((x0 + 110, 300), 'WORLD', font=font(34, COND), fill=WHITE, anchor='mm')
        d.text((x0 + 110, 340), 'CHAMPIONS', font=font(34, COND), fill=WHITE, anchor='mm')
        d.text((x0 + 110, 420), yr, font=font(56), fill=WHITE, anchor='mm')
    im.save(os.path.join(OUT, 'banners.png'))


def ground():
    H, P = 360.0, 2048
    osm = json.load(open(os.path.join(OUT, 'osm.json'))); S = P / (2 * H)
    T = lambda q: ((q[0] + H) * S, (H - q[1]) * S)
    base = np.ones((P, P, 3)) * np.array((168, 164, 156))
    base *= 1 + .012 * np.kron(rng.normal(0, 1, (P // 8, P // 8, 1)), np.ones((8, 8, 1)))
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for g in osm['grass'] + osm['park']:
        if len(g) > 2: d.polygon([T(q) for q in g], fill=(98, 124, 64))
    for g in osm['parking']:
        if len(g) > 2: d.polygon([T(q) for q in g], fill=(96, 96, 98))
    for g in osm['squares']:
        if len(g) > 2: d.polygon([T(q) for q in g], fill=(200, 196, 186))
    for p in osm['pitches']:
        d.polygon([T(q) for q in p['pts']], fill=(84, 130, 64))
    for g in osm['water']:
        if len(g) > 2: d.polygon([T(q) for q in g], fill=(70, 104, 130))
    Wd = {'motorway': 18, 'trunk': 16, 'primary': 14, 'secondary': 12, 'tertiary': 10, 'residential': 8, 'service': 6, 'unclassified': 8, 'footway': 3}
    for r in sorted(osm['roads'], key=lambda r: Wd.get(r['type'], 3)):
        if r.get('tunnel') or (r.get('layer') or '0').startswith('-'): continue
        d.line([T(q) for q in r['pts']], fill=(196, 190, 176) if r['type'] in ('footway', 'path', 'steps', 'pedestrian', 'cycleway') else (70, 70, 74),
               width=max(1, int(Wd.get(r['type'], 3) * S)), joint='curve')
    im.filter(ImageFilter.GaussianBlur(.5)).save(os.path.join(OUT, 'ground.png'))


ribbon(); boards(); glass(); facade(); banners(); ground()
print('written to', OUT)
