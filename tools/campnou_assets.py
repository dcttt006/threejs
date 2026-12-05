# Makes the pictures tools/campnou_build.py needs for the Spotify Camp Nou as it
# stands in December 2026 (the works of the Espai Barça still going on):
#   boards.png      the LED boards round the pitch: dark, white lettering (no sponsors)
#   glass.png       the glazed fronts of the two rings of VIP boxes
#   facade.png      the concourses behind the open terraces of the outside, a storey of 5.6 m
#   city0-2.png     the blocks of Les Corts round it in the afternoon sun (25.6 x 48 m)
#   ground.png, ground_far.png  the streets and squares round it from OpenStreetMap
#                   (tools/campnou/osm.json, © OpenStreetMap contributors, ODbL)
#   python3 tools/campnou_assets.py
import json, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'campnou')
FONTS = os.path.join(HERE, 'fonts')
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(1957)
font = lambda h, name='BarlowCondensed-ExtraBold.ttf': ImageFont.truetype(os.path.join(FONTS, name), int(h))


def boards():
    # the LED boards round the pitch (img/1.png): royal blue running into red and back, big
    # white condensed lettering (the club's words instead of the sponsors'), 64 m a picture, 1.1 m high
    W, H = 4096, 72
    x = np.arange(W)[None, :, None] / W
    blue, red = np.array((28, 44, 140), 'f'), np.array((196, 24, 44), 'f')
    t = 0.5 + 0.5 * np.cos(2 * np.pi * x * 2)
    a = np.repeat(blue * t + red * (1 - t), H, axis=0)
    a *= 1 + 0.06 * np.sin(np.arange(W) / 3.0)[None, :, None] * np.sin(np.arange(H) / 2.0)[:, None, None]   # the LEDs' moiré
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for k, t_ in enumerate(('MÉS QUE UN CLUB', 'VISCA EL BARÇA', 'FC BARCELONA', 'FORÇA BARÇA')):
        d.text((k * 1024 + 512, H / 2 + 2), t_, font=font(64), fill=(236, 232, 236), anchor='mm')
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


def facade():
    # behind the terraces: a concourse storey, concrete piers, glass and doors, a soffit (8 x 5.6 m)
    W, H = 256, 180
    im = Image.new('RGB', (W, H), (150, 150, 146)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 26], fill=(196, 196, 192))                        # the slab's edge over it
    for k in range(4):
        x0 = k * 64
        d.rectangle([x0 + 8, 40, x0 + 56, H], fill=(44, 52, 60) if k != 2 else (30, 32, 36))
        d.rectangle([x0 + 8, 40, x0 + 56, 46], fill=(170, 170, 166))
        if k == 2:                                                          # a door
            d.rectangle([x0 + 18, 80, x0 + 46, H], fill=(90, 92, 96))
    im.save(os.path.join(OUT, 'facade.png'))


def city(k, wall, shutter):
    # a block of flats in Les Corts: windows with shutters, a balcony to each, floors 3 m, shops below (25.6 x 48 m, 20 px a metre)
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


boards(); glass(); facade()
for k, (wall, sh) in enumerate((((214, 198, 168), (96, 120, 84)), ((196, 160, 124), (120, 84, 60)), ((226, 222, 212), (110, 110, 112)))):
    city(k, wall, sh)
ground('ground', 210.0, 2048); ground('ground_far', 420.0, 2048)
print('written to', OUT)
