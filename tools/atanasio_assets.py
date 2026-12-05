# Makes the pictures tools/atanasio_build.py needs for the Estadio Atanasio Girardot (Medellín)
# as it stands in December 2026 (the Occidental's roof taken down in October, the works to
# come in 2027):
#   boards.png      the LED boards round the pitch (no sponsors)
#   glass.png       the boxes' glass in the Occidental
#   celosia.png     the outside's patterned screens of brick and concrete between the columns
#   city0-2.png     the brick towers of Laureles and Estadio round it (25.6 x 48 m)
#   hills.png       the valley's slopes: green, the brick comunas climbing them
#   ground.png, ground_far.png  the streets and the Unidad Deportiva from OpenStreetMap
#                   (tools/atanasio/osm.json, © OpenStreetMap contributors, ODbL)
#   python3 tools/atanasio_assets.py
import json, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'atanasio')
FONTS = os.path.join(HERE, 'fonts')
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(1953)
font = lambda h, name='BarlowCondensed-ExtraBold.ttf': ImageFont.truetype(os.path.join(FONTS, name), int(h))


def boards():
    # the LED boards round the pitch: green and white, lettering in white, 64 m a picture, 1 m high
    W, H = 4096, 64
    im = Image.new('RGB', (W, H), (8, 60, 36)); d = ImageDraw.Draw(im)
    words = ('ESTADIO ATANASIO GIRARDOT', 'MEDELLÍN', 'FÚTBOL PASIÓN COLORES', 'ANTIOQUIA', 'ESTADIO ATANASIO GIRARDOT', 'MEDELLÍN', 'FÚTBOL PASIÓN COLORES', 'ANTIOQUIA')
    for k, t in enumerate(words):
        x0 = k * 512
        if k % 2: d.rectangle([x0, 0, x0 + 512, H], fill=(200, 24, 36))
        d.text((x0 + 256, H / 2 + 1), t, font=font(40), fill=(248, 248, 250), anchor='mm')
    im.save(os.path.join(OUT, 'boards.png'))


def glass():
    # the boxes' glass in daylight: dark blue-grey, the rooms faintly behind, mullions every 2 m (16 x 3.6 m)
    W, H = 512, 116
    a = np.zeros((H, W, 3), 'f'); a[:] = (34, 40, 50)
    yy = np.arange(H)[:, None]
    a *= (1 + 0.25 * (yy / H))[..., None]                       # the sky's reflection, lighter at the top
    for k in range(8):
        x0 = k * 64
        room = np.array((70, 62, 54), 'f') * rng.uniform(0.6, 1.1)
        a[int(H * .45):H - 6, x0 + 6:x0 + 58] = a[int(H * .45):H - 6, x0 + 6:x0 + 58] * 0.5 + room * 0.5
        a[:, x0:x0 + 3] = (200, 202, 204)
    a[:4] = (210, 212, 214); a[-4:] = (210, 212, 214)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'glass.png'))


def celosia():
    # the screens of the outside between the columns (photos 2026): a lattice of terracotta and
    # cream blocks in steps, the light through its holes dark (8 x 8 m)
    W = H = 256
    a = np.zeros((H, W, 3), 'f'); a[:] = (196, 120, 84)
    yy, xx = np.mgrid[0:H, 0:W]
    cell = ((xx // 16 + (yy // 12) % 2) % 3 == 0)
    a[cell] = (226, 206, 176)
    hole = ((xx % 16) > 5) & ((xx % 16) < 11) & ((yy % 12) > 3) & ((yy % 12) < 9)
    a[hole] = (40, 30, 26)
    a *= (1 + 0.08 * rng.normal(0, 1, (H, W)))[..., None]
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'celosia.png'))


def hills():
    # Medellín's slopes: green, the comunas' brick houses thick on their foot and thinning up
    # them, a few paler roofs (u 320 m, v the slope, its foot at the bottom)
    W, H = 1024, 256
    a = np.ones((H, W, 3), 'f') * np.array((62, 92, 44), 'f')
    a *= (1 + 0.18 * np.kron(rng.normal(0, 1, (H // 4, W // 4, 1)), np.ones((4, 4, 1))))
    y = (H - 1 - np.arange(H))[:, None] / H                       # 0 at the foot
    dens = np.clip(0.95 - 1.3 * y, 0, 1) * (0.75 + 0.25 * np.sin(np.arange(W)[None, :] / 37.0))
    town = rng.random((H, W)) < dens
    col = np.where(rng.random((H, W, 1)) < 0.75, np.array((150, 76, 52), 'f'), np.array((190, 184, 172), 'f'))
    col *= (1 + 0.2 * rng.normal(0, 1, (H, W, 1)))
    a = np.where(town[..., None], col, a)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.0)).save(os.path.join(OUT, 'hills.png'))


def city(k, wall, shutter):
    # a tower of flats in Medellín: brick, windows, a balcony to each, floors 3 m, shops below (25.6 x 48 m, 20 px a metre)
    W, H = 512, 960
    im = Image.new('RGB', (W, H), wall); d = ImageDraw.Draw(im)
    for f in range(16):
        y1 = H - 60 * f
        for c in range(8):
            x0 = c * 64 + 18
            if f == 0:
                d.rectangle([c * 64 + 4, y1 - 56, c * 64 + 60, y1 - 4], fill=(52, 56, 62) if rng.random() < .6 else (120, 90, 60))
                continue
            open_ = rng.random()
            d.rectangle([x0, y1 - 48, x0 + 28, y1 - 10], fill=(40, 44, 50))
            if open_ < .45:                                                  # shutters half down
                d.rectangle([x0, y1 - 48, x0 + 28, y1 - 48 + int(38 * rng.uniform(.3, 1))], fill=shutter)
            d.rectangle([x0 - 6, y1 - 10, x0 + 34, y1 - 6], fill=tuple(int(q * .8) for q in wall))      # the balcony's slab
            d.line([(x0 - 6, y1 - 22), (x0 + 34, y1 - 22)], fill=(60, 60, 60), width=2)                # its rail
    im.save(os.path.join(OUT, 'city%d.png' % k))


def ground(name, H, P):
    # the streets in the afternoon sun, H metres either side
    osm = json.load(open(os.path.join(OUT, 'osm.json'))); S = P / (2 * H)
    T = lambda q: ((q[0] + H) * S, (H - q[1]) * S)
    base = np.ones((P, P, 3)) * np.array((188, 182, 170), 'f')
    base *= 1 + .025 * np.kron(rng.normal(0, 1, (P // 8, P // 8, 1)), np.ones((8, 8, 1)))
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for g in osm['grass'] + osm['park']:
        if len(g) > 2: d.polygon([T(q) for q in g], fill=(104, 122, 70))
    for p in osm['pitches']:
        d.polygon([T(q) for q in p['pts']], fill=(80, 128, 66))
    for g in osm['parking']:
        if len(g) > 2: d.polygon([T(q) for q in g], fill=(110, 110, 112))
    for g in osm['squares']:
        if len(g) > 2: d.polygon([T(q) for q in g], fill=(204, 198, 186))
    Wd = {'motorway': 16, 'trunk': 14, 'primary': 14, 'secondary': 12, 'tertiary': 9, 'residential': 7, 'living_street': 5, 'service': 4.5,
          'unclassified': 6, 'pedestrian': 4, 'footway': 2.5, 'cycleway': 2.2, 'steps': 2.5, 'track': 3, 'primary_link': 7, 'secondary_link': 6, 'motorway_link': 7, 'trunk_link': 7}
    ped = ('footway', 'pedestrian', 'steps', 'cycleway', 'track', 'path')
    roads = [r for r in osm['roads'] if not r.get('tunnel') and not (r.get('layer') or '0').startswith('-')]
    for r in sorted(roads, key=lambda r: (r['type'] not in ped, Wd.get(r['type'], 3))):
        d.line([T(q) for q in r['pts']], fill=(206, 200, 188) if r['type'] in ped else (84, 84, 88), width=max(1, int(Wd.get(r['type'], 3) * S)), joint='curve')
    for r in roads:                                           # the lane lines on the big roads
        if r['type'] in ('trunk', 'primary', 'secondary', 'tertiary', 'motorway'):
            pts = [T(q) for q in r['pts']]
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                L = math.hypot(x1 - x0, y1 - y0); n = int(L / (6 * S))
                for k in range(0, n, 2):
                    a, b = k / max(n, 1), min(1, (k + 1) / max(n, 1))
                    d.line([(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a), (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)], fill=(228, 228, 222), width=max(1, int(0.15 * S)))
    for b in osm['buildings']:
        d.polygon([T(q) for q in b['pts']], fill=(120, 116, 110))
    im.filter(ImageFilter.GaussianBlur(.6)).save(os.path.join(OUT, name + '.png'))


boards(); glass(); celosia(); hills()
for k, (wall, sh) in enumerate((((150, 78, 54), (90, 70, 60)), ((168, 92, 64), (110, 84, 70)), ((214, 208, 198), (110, 110, 112)))):
    city(k, wall, sh)
ground('ground', 210.0, 2048); ground('ground_far', 420.0, 2048)
print('written to', OUT)
