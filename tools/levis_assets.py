# Makes the pictures tools/levis_build.py needs (Levi's Stadium, Santa Clara; 'San Francisco
# Bay Area Stadium' at the World Cup of 2026): the blue World Cup ribbons on the tiers' fronts
# with their red and white stripes (photos 16, 23, 24), the boards round the pitch, the band
# over the suite tower (photo 16: FIFA WORLD CUP 2026 where the 49ers' titles were), the tower's
# glass and its white louvres outside (photo 15), the ground (OSM).
#   python3 tools/levis_assets.py
import os, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'levis')
BOLD = os.path.join(HERE, 'fonts', 'Montserrat-ExtraBold.ttf')
COND = os.path.join(HERE, 'fonts', 'BarlowCondensed-ExtraBold.ttf')
os.makedirs(OUT, exist_ok=True)
font = lambda h, f=BOLD: ImageFont.truetype(f, int(h))
rng = np.random.default_rng(2014)
NAVY, BLUE, WHITE, RED, GOLD = (14, 30, 110), (28, 62, 196), (248, 248, 250), (200, 30, 44), (226, 190, 110)


def stripes(d, x0, x1, y0, y1, n=7):
    # the red and white stripes sweeping in (photo 24's ribbons)
    for k in range(n):
        c = RED if k % 2 == 0 else WHITE
        w = (x1 - x0) / n
        d.polygon([(x0 + k * w, y1), (x0 + (k + 1) * w, y1), (x0 + (k + 1.6) * w, y0), (x0 + (k + .6) * w, y0)], fill=c)


def ribbon():
    # the tiers' fronts: 1.6 m high, 64 m a picture (4096 x 102)
    W, H = 4096, 102
    im = Image.new('RGB', (W, H), BLUE); d = ImageDraw.Draw(im)
    for k in range(H): d.line([(0, k), (W, k)], fill=tuple(int(c * (0.85 + 0.2 * math.sin(math.pi * k / H))) for c in BLUE))
    for k, text in enumerate(('FIFA WORLD CUP 2026', 'SAN FRANCISCO BAY AREA', 'FIFA WORLD CUP 2026', 'SAN FRANCISCO BAY AREA')):
        x0 = k * 1024
        stripes(d, x0 + 20, x0 + 230, 8, H - 8)
        d.text((x0 + 620, H / 2 + 2), text, font=font(52, COND), fill=WHITE, anchor='mm')
    im.save(os.path.join(OUT, 'ribbon.png'))


def boards():
    W, H = 2048, 64
    im = Image.new('RGB', (W, H), NAVY); d = ImageDraw.Draw(im)
    for k in range(2):
        x0 = k * 1024
        d.rectangle([x0, 0, x0 + 1024, H], fill=BLUE)
        stripes(d, x0 + 10, x0 + 150, 4, H - 4, 5)
        d.text((x0 + 430, H / 2 + 1), 'FIFA WORLD CUP 2026', font=font(44, COND), fill=WHITE, anchor='mm')
        d.rectangle([x0 + 690, 6, x0 + 1010, H - 6], fill=NAVY)
        d.text((x0 + 850, H / 2 + 1), 'SAN FRANCISCO BAY AREA', font=font(30, COND), fill=GOLD, anchor='mm')
    im.save(os.path.join(OUT, 'boards.png'))


def band():
    # the band along the top of the suite tower: 176 m, 4 m high (4096 x 96)
    W, H = 4096, 96
    im = Image.new('RGB', (W, H), NAVY); d = ImageDraw.Draw(im)
    for k in range(4):
        x0 = k * 1024
        d.text((x0 + 512, H / 2 + 2), 'FIFA WORLD CUP 2026', font=font(60), fill=WHITE, anchor='mm')
        for j in range(5): d.line([(x0 + 40 + j * 14, H - 6), (x0 + 140 + j * 14, 6)], fill=GOLD, width=4)
    im.save(os.path.join(OUT, 'band.png'))


def glass():
    # the suites' glass: dark with warm rooms, white mullions every 4 m (photo 22)
    W, H = 512, 128
    a = np.zeros((H, W, 3), 'f'); a[:] = (40, 48, 56)
    y = np.arange(H)[:, None]; x = np.arange(W)[None, :]
    a[np.broadcast_to(y > H * .55, (H, W))] = (88, 72, 56)
    a[np.broadcast_to((x % 64) < 3, (H, W))] = (210, 210, 206)
    a[np.broadcast_to(y < 6, (H, W))] = (210, 210, 206)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'glass.png'))


def louvres():
    # the tower's outside (photo 15): white aluminium louvres in bays, dark gaps
    W, H = 256, 256
    a = np.zeros((H, W, 3), 'f'); a[:] = (214, 216, 216)
    y = np.arange(H)[:, None]; x = np.arange(W)[None, :]
    a[np.broadcast_to((y % 8) < 2, (H, W))] = (150, 154, 158)
    a[np.broadcast_to((x % 128) < 6, (H, W))] = (236, 236, 234)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'louvres.png'))


def ground():
    H, P = 360.0, 2048
    osm = json.load(open(os.path.join(OUT, 'osm.json'))); S = P / (2 * H)
    T = lambda q: ((q[0] + H) * S, (H - q[1]) * S)
    base = np.ones((P, P, 3)) * np.array((176, 170, 156))
    base *= 1 + .012 * np.kron(rng.normal(0, 1, (P // 8, P // 8, 1)), np.ones((8, 8, 1)))
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for g in osm['parking']:
        if len(g) > 2: d.polygon([T(q) for q in g], fill=(98, 98, 100))
    for g in osm['squares']:
        if len(g) > 2: d.polygon([T(q) for q in g], fill=(200, 196, 186))
    for g in osm['grass'] + osm['park']:
        if len(g) > 2: d.polygon([T(q) for q in g], fill=(120, 128, 80))
    for p in osm['pitches']:
        d.polygon([T(q) for q in p['pts']], fill=(84, 130, 64))
    for g in osm['water']:                       # only the creek's narrow pieces: OSM's big area here is a basin round the parking
        ar = abs(sum(g[k][0] * g[(k + 1) % len(g)][1] - g[(k + 1) % len(g)][0] * g[k][1] for k in range(len(g)))) / 2
        if len(g) > 2 and ar < 8000: d.polygon([T(q) for q in g], fill=(70, 110, 130))
    Wd = {'motorway': 18, 'trunk': 16, 'primary': 14, 'secondary': 12, 'tertiary': 10, 'residential': 8, 'service': 6, 'unclassified': 8, 'footway': 3, 'busway': 9}
    for r in sorted(osm['roads'], key=lambda r: Wd.get(r['type'], 3)):
        if r.get('tunnel') or (r.get('layer') or '0').startswith('-'): continue
        d.line([T(q) for q in r['pts']], fill=(196, 190, 176) if r['type'] in ('footway', 'path', 'steps', 'pedestrian', 'cycleway') else (70, 70, 74),
               width=max(1, int(Wd.get(r['type'], 3) * S)), joint='curve')
    im.filter(ImageFilter.GaussianBlur(.5)).save(os.path.join(OUT, 'ground.png'))


ribbon(); boards(); band(); glass(); louvres(); ground()
print('written to', OUT)
