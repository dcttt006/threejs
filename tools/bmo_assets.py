# Makes the pictures tools/bmo_build.py needs (BMO Field, Toronto; 'Toronto Stadium' at the World Cup
# of 2026): the maroon fascias on the tiers' fronts with the gold fans of the host city's look and
# TORONTO, #FIFAWorldCup, COUPE DU MONDE DE LA FIFA 2026 (the World Cup's photos of Germany - Ivory
# Coast and Croatia - Portugal), the boards round the pitch, the boxes' glass, the canopies' grey
# deck with its purlins, the red and the dark grey cladding outside (the photos of 2025-26), the
# ground (OSM).
#   python3 tools/bmo_assets.py
import os, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'bmo')
BOLD = os.path.join(HERE, 'fonts', 'Montserrat-ExtraBold.ttf')
COND = os.path.join(HERE, 'fonts', 'BarlowCondensed-ExtraBold.ttf')
os.makedirs(OUT, exist_ok=True)
font = lambda h, f=BOLD: ImageFont.truetype(f, int(h))
rng = np.random.default_rng(2007)
MAROON, MAROON_DK, WHITE, GOLD, GOLD_LT = (112, 22, 36), (78, 14, 26), (248, 246, 244), (214, 160, 84), (240, 200, 130)


def fan(d, cx, cy, r, n=9, up=True):
    # the gold fan of rays (the fascias: half suns and feathers between the words)
    for k in range(n):
        a0, a1 = math.pi * k / n, math.pi * (k + .55) / n
        s = -1 if up else 1
        d.polygon([(cx, cy), (cx + r * math.cos(a0), cy + s * r * math.sin(a0)), (cx + r * math.cos(a1), cy + s * r * math.sin(a1))], fill=GOLD if k % 2 else GOLD_LT)


def ribbon():
    # the fascias: 1.2 m high, 48 m a picture (3072 x 77): maroon, the words in white, gold fans between
    W, H = 3072, 77
    im = Image.new('RGB', (W, H), MAROON); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 3], fill=GOLD); d.rectangle([0, H - 4, W, H], fill=GOLD)
    for k, text in enumerate(('TORONTO', '#FIFAWorldCup', 'COUPE DU MONDE DE LA FIFA 2026', 'TORONTO')):
        x0 = k * 768
        for j, fx in enumerate((60, 150, 650, 720)):
            fan(d, x0 + fx, H - 6, 46 if j % 2 else 38, up=True)
        d.text((x0 + 400, H / 2 + 1), text, font=font(40 if len(text) < 16 else 30), fill=WHITE, anchor='mm')
    im.save(os.path.join(OUT, 'ribbon.png'))


def boards():
    # round the pitch: the World Cup's own boards between the partners' (photos): maroon with the words
    W, H = 2048, 64
    im = Image.new('RGB', (W, H), MAROON); d = ImageDraw.Draw(im)
    for k in range(2):
        x0 = k * 1024
        d.rectangle([x0, 0, x0 + 600, H], fill=MAROON_DK)
        d.text((x0 + 300, H / 2 + 1), 'FIFA WORLD CUP 2026', font=font(42, COND), fill=WHITE, anchor='mm')
        fan(d, x0 + 650, H - 4, 34); fan(d, x0 + 990, H - 4, 34)
        d.text((x0 + 820, H / 2 + 1), 'TORONTO', font=font(40, COND), fill=GOLD_LT, anchor='mm')
    im.save(os.path.join(OUT, 'boards.png'))


def glass():
    W, H = 512, 128
    a = np.zeros((H, W, 3), 'f'); a[:] = (40, 44, 50)
    y = np.arange(H)[:, None]; x = np.arange(W)[None, :]
    a[np.broadcast_to(y > H * .55, (H, W))] = (84, 70, 58)
    a[np.broadcast_to((x % 64) < 3, (H, W))] = (200, 202, 204)
    a[np.broadcast_to(y < 5, (H, W))] = (200, 202, 204)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'glass.png'))


def deck():
    # the canopies' underside: grey metal deck, a purlin every 4 m, a lit strip now and then (photos)
    S = 256
    a = np.zeros((S, S, 3), 'f'); a[:] = (118, 120, 124)
    x = np.arange(S)[None, :]; y = np.arange(S)[:, None]
    a[np.broadcast_to((x % 8) < 1, (S, S))] *= .9
    a[np.broadcast_to((y % 64) < 5, (S, S))] = (200, 202, 204)
    a *= (1 + 0.02 * rng.normal(0, 1, (S, S)))[..., None]
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'deck.png'))


def clad():
    # outside, 64 m a picture: the dark grey panels and steel of the stands' backs with now and then a
    # big red block with its light slots (east facade, photos 11, 12)
    W, H = 1024, 256
    a = np.zeros((H, W, 3), 'f'); a[:] = (70, 72, 76)
    y = np.arange(H)[:, None]; x = np.arange(W)[None, :]
    red = ((x > 120) & (x < 330)) | ((x > 700) & (x < 820))
    a[np.broadcast_to(red, (H, W))] = (176, 30, 34)
    a[np.broadcast_to(((y % 32) < 2), (H, W))] *= .82
    a[np.broadcast_to(((x % 64) < 2) & ~red, (H, W))] = (120, 122, 126)
    slot = ((y % 64) > 28) & ((y % 64) < 32) & (((x + 37 * (y // 64)) % 160) < 60) & red
    a[np.broadcast_to(slot, (H, W))] = (236, 230, 226)
    a *= (1 + 0.015 * rng.normal(0, 1, (H, W)))[..., None]
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'clad.png'))


def ground():
    H, P = 360.0, 2048
    osm = json.load(open(os.path.join(OUT, 'osm.json'))); S = P / (2 * H)
    T = lambda q: ((q[0] + H) * S, (H - q[1]) * S)
    base = np.ones((P, P, 3)) * np.array((170, 166, 158))
    base *= 1 + .012 * np.kron(rng.normal(0, 1, (P // 8, P // 8, 1)), np.ones((8, 8, 1)))
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for g in osm['grass'] + osm['park']:
        if len(g) > 2: d.polygon([T(q) for q in g], fill=(100, 126, 66))
    for g in osm['parking']:
        if len(g) > 2: d.polygon([T(q) for q in g], fill=(96, 96, 98))
    for g in osm['squares']:
        if len(g) > 2: d.polygon([T(q) for q in g], fill=(200, 196, 186))
    for g in osm['water']:
        if len(g) > 2: d.polygon([T(q) for q in g], fill=(70, 104, 130))
    Wd = {'motorway': 18, 'trunk': 16, 'primary': 14, 'secondary': 12, 'tertiary': 10, 'residential': 8, 'service': 6, 'unclassified': 8, 'footway': 3}
    for r in sorted(osm['roads'], key=lambda r: Wd.get(r['type'], 3)):
        if r.get('tunnel') or (r.get('layer') or '0').startswith('-'): continue
        d.line([T(q) for q in r['pts']], fill=(196, 190, 176) if r['type'] in ('footway', 'path', 'steps', 'pedestrian', 'cycleway') else (70, 70, 74),
               width=max(1, int(Wd.get(r['type'], 3) * S)), joint='curve')
    for r in osm['rail']:
        if r.get('tunnel'): continue
        d.line([T(q) for q in r['pts']], fill=(110, 100, 92), width=max(1, int(4 * S)))
    im.filter(ImageFilter.GaussianBlur(.5)).save(os.path.join(OUT, 'ground.png'))


ribbon(); boards(); glass(); deck(); clad(); ground()
print('written to', OUT)
