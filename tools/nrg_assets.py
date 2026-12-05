# Makes the pictures tools/nrg_build.py needs (NRG Stadium, Houston; 'Houston Stadium' at the World
# Cup of 2026): the ribbons round the tiers with HOUSTON and FIFA WORLD CUP 2026 (the World Cup's photo
# on Commons), the boards round the pitch, the suites' glass, the walls' glass and precast, the roof's
# white steel seen from under it and its translucent panels, the ground (OSM).
#   python3 tools/nrg_assets.py
import os, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'nrg')
BOLD = os.path.join(HERE, 'fonts', 'Montserrat-ExtraBold.ttf')
COND = os.path.join(HERE, 'fonts', 'BarlowCondensed-ExtraBold.ttf')
os.makedirs(OUT, exist_ok=True)
font = lambda h, f=BOLD: ImageFont.truetype(f, int(h))
rng = np.random.default_rng(2002)
GREEN, GREEN_DK, GOLD, WHITE, BLUE = (14, 22, 70), (8, 14, 48), (226, 190, 90), (246, 246, 242), (24, 54, 160)
RED, GRN = (200, 30, 44), (20, 130, 80)


def fascia():
    W, H = 3072, 64
    im = Image.new('RGB', (W, H), GREEN); d = ImageDraw.Draw(im)
    for k, text in enumerate(('HOUSTON', 'FIFA WORLD CUP 2026', 'HOUSTON', 'FIFA WORLD CUP 2026')):
        x0 = k * 768
        if k % 2 == 0: d.rectangle([x0, 0, x0 + 768, H], fill=BLUE)
        for j in range(5): d.line([(x0 + 10 + j * 9, H - 6), (x0 + 50 + j * 9, 6)], fill=GOLD, width=3)
        d.text((x0 + 400, H / 2 + 1), text, font=font(42, COND), fill=WHITE, anchor='mm')
    im.save(os.path.join(OUT, 'fascia.png'))


def boards():
    W, H = 2048, 64
    im = Image.new('RGB', (W, H), GREEN_DK); d = ImageDraw.Draw(im)
    for k in range(2):
        x0 = k * 1024
        d.rectangle([x0, 0, x0 + 640, H], fill=GREEN)
        d.text((x0 + 320, H / 2 + 1), 'FIFA WORLD CUP 2026', font=font(44, COND), fill=WHITE, anchor='mm')
        d.text((x0 + 830, H / 2 + 1), 'HOUSTON', font=font(40, COND), fill=GOLD, anchor='mm')
    im.save(os.path.join(OUT, 'boards.png'))


def glass():
    W, H = 512, 128
    a = np.zeros((H, W, 3), 'f'); a[:] = (36, 42, 48)
    y = np.arange(H)[:, None]; x = np.arange(W)[None, :]
    a[np.broadcast_to(y > H * .5, (H, W))] = (78, 66, 52)
    a[np.broadcast_to((x % 64) < 3, (H, W))] = (200, 202, 204)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'glass.png'))


def skin():
    # the walls: blue-grey glass between steel mullions and bands of light precast (photos of the outside)
    W, H = 256, 256
    a = np.zeros((H, W, 3), 'f'); a[:] = (96, 116, 134)
    yy = np.arange(H)[:, None]
    a[np.broadcast_to((yy % 128) > 96, (H, W))] = (196, 190, 178)
    y = np.arange(H)[:, None]; x = np.arange(W)[None, :]
    a[np.broadcast_to((x % 64) < 3, (H, W))] = (60, 66, 72); a[np.broadcast_to((y % 64) < 3, (H, W))] = (60, 66, 72)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'skin.png'))
    # the roof's translucent panels between the arches
    b = np.zeros((H, W, 3), 'f'); b[:] = (232, 226, 206)
    b[np.broadcast_to((x % 128) < 4, (H, W))] = (140, 142, 144); b[np.broadcast_to((y % 32) < 2, (H, W))] = (176, 178, 178)
    Image.fromarray(np.clip(b, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'panels.png'))


def truss():
    # the roof's underside: white steel trusses (the photos) over the grey deck
    S = 256
    a = np.zeros((S, S, 3), 'f'); a[:] = (96, 98, 102)
    y = np.arange(S)[:, None]; x = np.arange(S)[None, :]
    a[np.broadcast_to((x % 64) < 5, (S, S))] = (214, 216, 216); a[np.broadcast_to((y % 128) < 4, (S, S))] = (214, 216, 216)
    d = (np.abs(((x % 64) - (y % 64))) < 2) | (np.abs(((x % 64) + (y % 64)) - 64) < 2)
    a[d] = (190, 192, 194)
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
    Wd = {'motorway': 18, 'trunk': 16, 'primary': 14, 'secondary': 12, 'tertiary': 10, 'residential': 8, 'service': 6, 'unclassified': 8, 'footway': 3}
    for r in sorted(osm['roads'], key=lambda r: Wd.get(r['type'], 3)):
        if r.get('tunnel') or (r.get('layer') or '0').startswith('-'): continue
        d.line([T(q) for q in r['pts']], fill=(196, 190, 176) if r['type'] in ('footway', 'path', 'steps', 'pedestrian', 'cycleway') else (70, 70, 74),
               width=max(1, int(Wd.get(r['type'], 3) * S)), joint='curve')
    im.filter(ImageFilter.GaussianBlur(.5)).save(os.path.join(OUT, 'ground.png'))


fascia(); boards(); glass(); skin(); truss(); ground()
print('written to', OUT)
