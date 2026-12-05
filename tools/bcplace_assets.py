# Makes the pictures tools/bcplace_build.py needs (BC Place, Vancouver; 'BC Place Vancouver' at the World
# Cup of 2026): the ribbons round the tiers with VANCOUVER and FIFA WORLD CUP 2026 on the host city's
# maroon with its gold squares (the board on the World Cup's photos on Commons), the boards round the
# pitch, the suites' glass, the windows under the roof, the outside, the roof's fabric from under it
# (the fixed ring with its white trusses, the retractable middle with its seams), the ground (OSM).
#   python3 tools/bcplace_assets.py
import os, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'bcplace')
BOLD = os.path.join(HERE, 'fonts', 'Montserrat-ExtraBold.ttf')
COND = os.path.join(HERE, 'fonts', 'BarlowCondensed-ExtraBold.ttf')
os.makedirs(OUT, exist_ok=True)
font = lambda h, f=BOLD: ImageFont.truetype(f, int(h))
rng = np.random.default_rng(2011)
MAROON, MAROON_DK, WHITE, GOLD, RED = (110, 40, 36), (70, 24, 22), (246, 246, 242), (214, 176, 98), (200, 30, 40)


def squares(d, x0, y0, w, h, n=7):
    # the host city's gold squares, scattered in a fan (the board's World Cup panel)
    for i in range(n):
        for j in range(n):
            if (i * 5 + j * 3) % 7 < 4 and (i - n / 2) ** 2 + (j - n / 2) ** 2 < (n / 2) ** 2:
                s = min(w, h) / n * .7
                d.rectangle([x0 + i * w / n, y0 + j * h / n, x0 + i * w / n + s, y0 + j * h / n + s], fill=GOLD)


def fascia():
    W, H = 3072, 64
    im = Image.new('RGB', (W, H), MAROON); d = ImageDraw.Draw(im)
    for k, text in enumerate(('VANCOUVER', 'FIFA WORLD CUP 2026', 'VANCOUVER', 'FIFA WORLD CUP 2026')):
        x0 = k * 768
        if k % 2: d.rectangle([x0, 0, x0 + 768, H], fill=MAROON_DK)
        squares(d, x0 + 14, 6, 56, H - 12)
        d.text((x0 + 410, H / 2 + 1), text, font=font(42, COND), fill=WHITE, anchor='mm')
    im.save(os.path.join(OUT, 'fascia.png'))


def boards():
    W, H = 2048, 64
    im = Image.new('RGB', (W, H), MAROON_DK); d = ImageDraw.Draw(im)
    for k in range(2):
        x0 = k * 1024
        d.rectangle([x0, 0, x0 + 640, H], fill=MAROON)
        d.text((x0 + 320, H / 2 + 1), 'FIFA WORLD CUP 2026', font=font(44, COND), fill=WHITE, anchor='mm')
        d.text((x0 + 830, H / 2 + 1), 'BRITISH COLUMBIA', font=font(34, COND), fill=GOLD, anchor='mm')
    im.save(os.path.join(OUT, 'boards.png'))


def glass():
    W, H = 512, 128
    a = np.zeros((H, W, 3), 'f'); a[:] = (34, 40, 46)
    y = np.arange(H)[:, None]; x = np.arange(W)[None, :]
    a[np.broadcast_to(y > H * .5, (H, W))] = (80, 66, 54)
    a[np.broadcast_to((x % 64) < 3, (H, W))] = (190, 192, 194)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'glass.png'))


def glazing():
    # the windows round the top under the roof (the photos): pale glass, white frames
    W, H = 256, 128
    a = np.zeros((H, W, 3), 'f'); a[:] = (196, 214, 226)
    y = np.arange(H)[:, None]; x = np.arange(W)[None, :]
    a[np.broadcast_to(y > H * .6, (H, W))] = (170, 186, 196)
    a[np.broadcast_to((x % 32) < 3, (H, W))] = (236, 236, 234); a[np.broadcast_to((y % 64) < 4, (H, W))] = (236, 236, 234)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'glazing.png'))


def skin():
    # the outside: light precast with dark glass bands
    W, H = 256, 256
    a = np.zeros((H, W, 3), 'f'); a[:] = (196, 196, 192)
    y = np.arange(H)[:, None]; x = np.arange(W)[None, :]
    a[np.broadcast_to((y % 128) > 84, (H, W))] = (70, 84, 96)
    a[np.broadcast_to((x % 64) < 3, (H, W))] = (150, 150, 146)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'skin.png'))


def truss():
    # the fixed ring of the roof from under it: off-white fabric sagging between white trusses, one bay
    S = 256
    x = np.arange(S)[None, :] / S; y = np.arange(S)[:, None] / S
    a = np.zeros((S, S, 3), 'f'); sag = .86 + .14 * np.sin(np.pi * x)
    a[:] = np.stack([228 * sag, 228 * sag, 222 * sag], -1)
    a[np.broadcast_to(x < .04, (S, S))] = (246, 246, 244); a[np.broadcast_to(x > .96, (S, S))] = (246, 246, 244)
    d = np.broadcast_to((np.abs((y * 8) % 1 - .5) < .05) & ((x < .1) | (x > .9)), (S, S))
    a[d] = (200, 200, 198)
    a[np.broadcast_to((y * 4) % 1 < .02, (S, S))] *= .9
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'truss.png'))


def panels():
    # the retractable middle from under it: translucent warm-white fabric, a seam every gore
    S = 256
    x = np.arange(S)[None, :] / S; y = np.arange(S)[:, None] / S
    a = np.zeros((S, S, 3), 'f'); sag = .9 + .1 * np.sin(np.pi * x)
    a[:] = np.stack([240 * sag, 238 * sag, 230 * sag], -1)
    a[np.broadcast_to(x < .02, (S, S))] = (176, 176, 174)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'panels.png'))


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


fascia(); boards(); glass(); glazing(); skin(); truss(); panels(); ground()
print('written to', OUT)
