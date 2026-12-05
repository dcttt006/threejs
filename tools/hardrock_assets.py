# Makes the pictures tools/hardrock_build.py needs (Hard Rock Stadium, Miami Gardens; 'Miami Stadium' at
# the World Cup of 2026): the blue World Cup ribbons with MIAMI and FIFA WORLD CUP 2026 and their pink and
# teal waves (the World Cup's photos on Commons: Cape Verde - Uruguay, Saudi Arabia - Uruguay), the boards
# round the pitch, the suites' glass, the outside's concrete, the canopy's white steel and membrane seen
# from under it, the World Cup's badge hung on the canopy's front, the ground (OSM).
#   python3 tools/hardrock_assets.py
import os, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'hardrock')
BOLD = os.path.join(HERE, 'fonts', 'Montserrat-ExtraBold.ttf')
COND = os.path.join(HERE, 'fonts', 'BarlowCondensed-ExtraBold.ttf')
os.makedirs(OUT, exist_ok=True)
font = lambda h, f=BOLD: ImageFont.truetype(f, int(h))
rng = np.random.default_rng(1987)
GREEN, GREEN_DK, GOLD, WHITE, BLUE = (30, 66, 196), (16, 30, 96), (230, 186, 104), (246, 246, 242), (24, 54, 160)
PINK, TEAL = (222, 46, 150), (0, 176, 186)


def fascia():
    W, H = 3072, 64
    im = Image.new('RGB', (W, H), GREEN); d = ImageDraw.Draw(im)
    for k, text in enumerate(('MIAMI', 'FIFA WORLD CUP 2026', 'MIAMI', 'FIFA WORLD CUP 2026')):
        x0 = k * 768
        for j in range(5):                                  # the pink and teal waves at its ends (photos)
            c = PINK if j % 2 == 0 else TEAL
            d.line([(x0 + 600 + j * 16 + 40 * math.sin(t / 8) , 0 + t) for t in range(0, H, 4)], fill=c, width=5)
            d.line([(x0 + 40 + j * 16 + 40 * math.cos(t / 8), t) for t in range(0, H, 4)], fill=c, width=5)
        d.text((x0 + 384, H / 2), text, font=font(40, COND), fill=WHITE, anchor='mm')
    im.save(os.path.join(OUT, 'fascia.png'))


def boards():
    W, H = 2048, 64
    im = Image.new('RGB', (W, H), GREEN_DK); d = ImageDraw.Draw(im)
    for k in range(2):
        x0 = k * 1024
        d.rectangle([x0, 0, x0 + 640, H], fill=GREEN)
        d.text((x0 + 320, H / 2 + 1), 'FIFA WORLD CUP 2026', font=font(44, COND), fill=WHITE, anchor='mm')
        d.text((x0 + 830, H / 2 + 1), 'MIAMI', font=font(40, COND), fill=PINK, anchor='mm')
    im.save(os.path.join(OUT, 'boards.png'))


def glass():
    W, H = 512, 128
    a = np.zeros((H, W, 3), 'f'); a[:] = (36, 42, 48)
    y = np.arange(H)[:, None]; x = np.arange(W)[None, :]
    a[np.broadcast_to(y > H * .5, (H, W))] = (78, 66, 52)
    a[np.broadcast_to((x % 64) < 3, (H, W))] = (200, 202, 204)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'glass.png'))


def skin():
    # the outside: light concrete frames with the dark concourses between
    W, H = 256, 256
    a = np.zeros((H, W, 3), 'f'); a[:] = (70, 74, 78)
    y = np.arange(H)[:, None]; x = np.arange(W)[None, :]
    a[np.broadcast_to((x % 128) < 18, (H, W))] = (206, 204, 198); a[np.broadcast_to((y % 128) < 26, (H, W))] = (206, 204, 198)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'skin.png'))


def truss():
    # the canopy's underside: white steel trusses over the pale membrane, darker between the trusses
    S = 256
    a = np.zeros((S, S, 3), 'f'); a[:] = (176, 180, 182)
    y = np.arange(S)[:, None]; x = np.arange(S)[None, :]
    a[np.broadcast_to((x % 64) < 7, (S, S))] = (236, 236, 234); a[np.broadcast_to((y % 128) < 6, (S, S))] = (236, 236, 234)
    d = (np.abs(((x % 64) - (y % 64))) < 2) | (np.abs(((x % 64) + (y % 64)) - 64) < 2)
    a[d] = (222, 222, 220)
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


def badge():
    # the World Cup's badge hung on the canopy's front (photo of Cape Verde - Uruguay): the white 2 over
    # the 6 with the cup, FIFA WORLD CUP 2026 under it, on blue
    S = 512
    im = Image.new('RGB', (S, S), (34, 76, 200)); d = ImageDraw.Draw(im)
    d.ellipse([10, 10, S - 10, S - 10], outline=WHITE, width=10)
    d.text((S / 2, 150), '2', font=font(190), fill=WHITE, anchor='mm')
    d.text((S / 2, 290), '6', font=font(190), fill=WHITE, anchor='mm')
    cx, cy, h = S / 2, 225, 150
    d.ellipse([cx - 28, cy - h * .45, cx + 28, cy - h * .45 + 56], fill=GOLD)
    d.polygon([(cx - 30, cy - h * .2), (cx + 30, cy - h * .2), (cx + 22, cy + h * .35), (cx - 22, cy + h * .35)], fill=GOLD)
    d.rectangle([cx - 26, cy + h * .35, cx + 26, cy + h * .45], fill=(30, 122, 74))
    d.text((S / 2, 392), 'FIFA', font=font(30), fill=WHITE, anchor='mm')
    d.text((S / 2, 432), 'WORLD CUP', font=font(40, COND), fill=WHITE, anchor='mm')
    d.text((S / 2, 470), '2026', font=font(40, COND), fill=WHITE, anchor='mm')
    im.save(os.path.join(OUT, 'badge.png'))


fascia(); boards(); glass(); skin(); truss(); badge(); ground()
print('written to', OUT)
