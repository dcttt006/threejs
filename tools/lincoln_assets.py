# Makes the pictures tools/lincoln_build.py needs (Lincoln Financial Field, Philadelphia; 'Philadelphia
# Stadium' at the World Cup of 2026): the ribbons round the tiers with PHILADELPHIA and FIFA WORLD CUP
# 2026 (the World Cup's photos on Commons: Côte d'Ivoire - Ecuador, France - Paraguay), the boards round
# the pitch, the suites' glass, the outside's dark grey metal with its steel crosses (the photo from the
# air), the canopies' steel seen from under them, the ground (OSM).
#   python3 tools/lincoln_assets.py
import os, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'lincoln')
BOLD = os.path.join(HERE, 'fonts', 'Montserrat-ExtraBold.ttf')
COND = os.path.join(HERE, 'fonts', 'BarlowCondensed-ExtraBold.ttf')
os.makedirs(OUT, exist_ok=True)
font = lambda h, f=BOLD: ImageFont.truetype(f, int(h))
rng = np.random.default_rng(2003)
NAVY, BLUE, WHITE, GOLD, VIOLET = (16, 30, 120), (30, 66, 196), (246, 246, 242), (226, 190, 90), (58, 52, 170)


def fascia():
    # the tiers' fronts: the blue World Cup band, PHILADELPHIA on a violet-blue panel (the photos)
    W, H = 3072, 64
    im = Image.new('RGB', (W, H), BLUE); d = ImageDraw.Draw(im)
    for k, text in enumerate(('PHILADELPHIA', 'FIFA WORLD CUP 2026', 'PHILADELPHIA', 'FIFA WORLD CUP 2026')):
        x0 = k * 768
        if k % 2 == 0:
            d.rectangle([x0, 0, x0 + 768, H], fill=VIOLET)
            for j in range(0, 768, 16):
                for i_ in range(0, H, 16):
                    if (j * 7 + i_ * 3) % 5 == 0: d.rectangle([x0 + j, i_, x0 + j + 15, i_ + 15], fill=(68, 62, 186))
        d.text((x0 + 384, H / 2 + 1), text, font=font(40, COND), fill=WHITE, anchor='mm')
    im.save(os.path.join(OUT, 'fascia.png'))


def boards():
    W, H = 2048, 64
    im = Image.new('RGB', (W, H), NAVY); d = ImageDraw.Draw(im)
    for k in range(2):
        x0 = k * 1024
        d.rectangle([x0, 0, x0 + 640, H], fill=BLUE)
        d.text((x0 + 320, H / 2 + 1), 'FIFA WORLD CUP 2026', font=font(44, COND), fill=WHITE, anchor='mm')
        d.text((x0 + 830, H / 2 + 1), 'PHILADELPHIA', font=font(38, COND), fill=WHITE, anchor='mm')
    im.save(os.path.join(OUT, 'boards.png'))


def glass():
    W, H = 512, 128
    a = np.zeros((H, W, 3), 'f'); a[:] = (34, 40, 44)
    y = np.arange(H)[:, None]; x = np.arange(W)[None, :]
    a[np.broadcast_to(y > H * .5, (H, W))] = (74, 64, 52)
    a[np.broadcast_to((x % 64) < 3, (H, W))] = (120, 124, 126)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'glass.png'))


def skin():
    # the outside (the photo from the air): dark grey metal panels in bays, each crossed by steel braces,
    # with green-grey glass in bands
    W, H = 256, 256
    a = np.zeros((H, W, 3), 'f'); a[:] = (70, 74, 78)
    y = np.arange(H)[:, None]; x = np.arange(W)[None, :]
    a[np.broadcast_to((y % 128) > 100, (H, W))] = (82, 100, 102)
    a[np.broadcast_to((x % 128) < 4, (H, W))] = (40, 42, 46); a[np.broadcast_to((y % 128) < 4, (H, W))] = (40, 42, 46)
    xm, ym = x % 128, y % 128
    cross = ((np.abs(xm - ym) < 3) | (np.abs(xm + ym - 128) < 3)) & (ym < 100)
    a[cross] = (46, 48, 52)
    a[np.broadcast_to((y % 16) == 0, (H, W)) & ~cross] *= .92
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'skin.png'))


def truss():
    # the canopies' underside: grey steel purlins over the deck, the trusses across
    S = 256
    a = np.zeros((S, S, 3), 'f'); a[:] = (120, 124, 128)
    y = np.arange(S)[:, None]; x = np.arange(S)[None, :]
    a[np.broadcast_to((x % 32) < 3, (S, S))] = (84, 88, 92); a[np.broadcast_to((y % 128) < 6, (S, S))] = (62, 64, 68)
    d = (np.abs(((x % 128) - (y % 128))) < 2) & ((y % 128) < 128)
    a[d] = (70, 72, 76)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'truss.png'))


def ground():
    H, P = 360.0, 2048
    osm = json.load(open(os.path.join(OUT, 'osm.json'))); S = P / (2 * H)
    T = lambda q: ((q[0] + H) * S, (H - q[1]) * S)
    base = np.ones((P, P, 3)) * np.array((170, 162, 146))
    base *= 1 + .012 * np.kron(rng.normal(0, 1, (P // 8, P // 8, 1)), np.ones((8, 8, 1)))
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for g in osm['grass'] + osm['park']:
        if len(g) > 2: d.polygon([T(q) for q in g], fill=(110, 122, 74))
    for g in osm['parking']:
        if len(g) > 2: d.polygon([T(q) for q in g], fill=(98, 98, 100))
    for g in osm['water']:
        ar = abs(sum(g[k][0] * g[(k + 1) % len(g)][1] - g[(k + 1) % len(g)][0] * g[k][1] for k in range(len(g)))) / 2
        if len(g) > 2 and ar < 20000: d.polygon([T(q) for q in g], fill=(80, 112, 120))
    for r in osm['rail']:                         # the freight yard and the lines south of I-95
        if not r.get('tunnel'): d.line([T(q) for q in r['pts']], fill=(92, 82, 72), width=max(1, int(4 * S)))
    Wd = {'motorway': 18, 'trunk': 16, 'primary': 14, 'secondary': 12, 'tertiary': 10, 'residential': 8, 'service': 6, 'unclassified': 8, 'footway': 3}
    for r in sorted(osm['roads'], key=lambda r: Wd.get(r['type'], 3)):
        if r.get('tunnel') or (r.get('layer') or '0').startswith('-'): continue
        d.line([T(q) for q in r['pts']], fill=(196, 190, 176) if r['type'] in ('footway', 'path', 'steps', 'pedestrian', 'cycleway') else (70, 70, 74),
               width=max(1, int(Wd.get(r['type'], 3) * S)), joint='curve')
    im.filter(ImageFilter.GaussianBlur(.5)).save(os.path.join(OUT, 'ground.png'))


fascia(); boards(); glass(); skin(); truss(); ground()
print('written to', OUT)
