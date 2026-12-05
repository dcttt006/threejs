# Makes the pictures tools/ado_build.py needs for ADO Den Haag's stadium (Forepark, The Hague):
#   boards.png      the LED boards round the pitch: the club's green and yellow, white lettering (no sponsors)
#   wall.png        the wall round the field: yellow and green panels (photos)
#   glass.png       the glazed fronts of the main stand's boxes and of the entrance
#   facade.png      the aluminium skin: standing ribs, small dark windows scattered over it, a dark plinth (16 x 24 m)
#   alu.png         the same ribs without windows, for the eave and the roof (4 x 4 m)
#   solar.png       the solar panels on the main stand's roof
#   city0-2.png     the offices and sheds of the Forepark round it (25.6 x 48 m)
#   hills.png       the far edge: a line of trees in the haze (the land is flat)
#   ground.png, ground_far.png  the roads, car parks, grass and water round it from OpenStreetMap
#                   (tools/ado/osm.json, (c) OpenStreetMap contributors, ODbL)
#   python3 tools/ado_assets.py
import json, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'ado')
FONTS = os.path.join(HERE, 'fonts')
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(1905)
font = lambda h, name='BarlowCondensed-ExtraBold.ttf': ImageFont.truetype(os.path.join(FONTS, name), int(h))
GREEN, YELLOW = (0, 104, 56), (250, 214, 30)


def boards():
    # 64 m a picture, 1.1 m high: green and yellow fields, the club's words
    W, H = 4096, 72
    im = Image.new('RGB', (W, H), GREEN); d = ImageDraw.Draw(im)
    for k, t_ in enumerate(('ADO DEN HAAG', 'DEN HAAG', 'GROEN-GEEL', 'SINDS 1905')):
        if k % 2: d.rectangle([k * 1024, 0, k * 1024 + 1023, H], fill=YELLOW)
        d.text((k * 1024 + 512, H / 2 + 2), t_, font=font(64), fill=(244, 244, 240) if k % 2 == 0 else (0, 80, 44), anchor='mm')
    im.save(os.path.join(OUT, 'boards.png'))


def wall():
    # the wall round the field: panels of yellow and green by turns, 2 m each (16 m a picture)
    W, H = 512, 48
    im = Image.new('RGB', (W, H), GREEN); d = ImageDraw.Draw(im)
    for k in range(0, 8, 2): d.rectangle([k * 64, 0, k * 64 + 63, H], fill=(236, 200, 30))
    d.rectangle([0, 0, W, 4], fill=(40, 44, 44))
    im.save(os.path.join(OUT, 'wall.png'))


def glass():
    # the boxes' glass: dark, the rooms faintly behind, mullions every 2 m (16 x 3.1 m)
    W, H = 512, 100
    a = np.zeros((H, W, 3), 'f'); a[:] = (30, 38, 44)
    yy = np.arange(H)[:, None]
    a *= (1 + 0.25 * (yy / H))[..., None]
    for k in range(8):
        x0 = k * 64
        room = np.array((80, 74, 60), 'f') * rng.uniform(0.6, 1.1)
        a[int(H * .4):H - 6, x0 + 6:x0 + 58] = a[int(H * .4):H - 6, x0 + 6:x0 + 58] * 0.5 + room * 0.5
        a[:, x0:x0 + 3] = (150, 154, 156)
    a[:4] = (160, 164, 166); a[-4:] = (160, 164, 166)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'glass.png'))


def ribs(W, H, px_per_rib):
    x = np.arange(W)[None, :]
    a = np.ones((H, W, 3), 'f') * np.array((176, 180, 184), 'f')
    a *= (0.93 + 0.09 * np.cos(2 * np.pi * x / px_per_rib))[..., None]          # the standing seams
    a[:, ::int(px_per_rib)] *= 0.82
    return a


def facade():
    # the skin (photos): ribbed aluminium, small black windows of a few sizes scattered in bands, a
    # band of bigger windows low down, a dark blue-grey plinth; 16 m across, 24 m up (32 px a metre)
    W, H = 512, 768
    a = ribs(W, H, 12.8)
    a *= (0.96 + 0.04 * np.kron(rng.normal(0, 1, (H // 64, W // 64, 1)), np.ones((64, 64, 1))))
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    Y = lambda z: H - int(z * 32)
    d.rectangle([0, Y(3.0), W, H], fill=(70, 82, 96))                           # the plinth
    for x0 in range(0, W, 64): d.line([(x0, Y(3.0)), (x0, H)], fill=(56, 66, 78), width=2)
    for (z, h, w, n) in ((4.3, 1.3, 2.4, 3), (7.0, 0.8, 1.2, 4), (9.2, 0.7, 0.9, 3), (11.6, 0.7, 1.0, 2), (13.6, 0.7, 0.9, 3)):
        xs = sorted(rng.choice(np.arange(1.0, 15.0 - w, 0.4), n, replace=False))
        last = -9
        for x in xs:
            if x - last < w + 0.8: continue
            last = x
            d.rectangle([int(x * 32), Y(z + h), int((x + w) * 32), Y(z)], fill=(22, 26, 30))
            d.rectangle([int(x * 32), Y(z + h), int((x + w) * 32), Y(z + h) + 2], fill=(120, 124, 128))
    im.save(os.path.join(OUT, 'facade.png'))
    Image.fromarray(np.clip(ribs(128, 128, 12.8), 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'alu.png'))


def solar():
    # the solar panels on the main stand's roof: dark blue fields, pale joints (8 x 8 m)
    W = 256
    im = Image.new('RGB', (W, W), (30, 42, 70)); d = ImageDraw.Draw(im)
    for k in range(0, W, 32):
        d.line([(k, 0), (k, W)], fill=(120, 128, 140), width=1); d.line([(0, k), (W, k)], fill=(150, 156, 164), width=2)
    im.save(os.path.join(OUT, 'solar.png'))


def city(k, wall, band, win):
    # an office or a shed of the business park: flat panels, bands of windows, 3.6 m a storey (25.6 x 48 m, 20 px a metre)
    W, H = 512, 960
    im = Image.new('RGB', (W, H), wall); d = ImageDraw.Draw(im)
    for f in range(14):
        y1 = H - 72 * f
        if band:
            d.rectangle([0, y1 - 54, W, y1 - 22], fill=win)
            for c in range(0, W, 32): d.line([(c, y1 - 54), (c, y1 - 22)], fill=wall, width=3)
        else:
            for c in range(0, W, 128): d.line([(c, y1 - 72), (c, y1)], fill=tuple(int(q * .88) for q in wall), width=2)
            if f == 0:
                for c in range(16, W, 128): d.rectangle([c, y1 - 60, c + 70, y1], fill=win)
    im.save(os.path.join(OUT, 'city%d.png' % k))


def hills():
    # the flat land's far edge: trees and sheds in the haze (u 320 m, v up)
    W, H = 1024, 64
    y = (H - 1 - np.arange(H))[:, None] / H
    a = np.ones((H, W, 3), 'f') * (np.array((70, 92, 70), 'f') * (1 - y[..., None]) + np.array((150, 168, 176), 'f') * y[..., None])
    a *= (1 + 0.10 * np.kron(rng.normal(0, 1, (H // 8, W // 8, 1)), np.ones((8, 8, 1))))
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.0)).save(os.path.join(OUT, 'hills.png'))


def ground(name, H, P):
    # the business park in the afternoon sun, H metres either side
    osm = json.load(open(os.path.join(OUT, 'osm.json'))); S = P / (2 * H)
    T = lambda q: ((q[0] + H) * S, (H - q[1]) * S)
    base = np.ones((P, P, 3)) * np.array((150, 150, 146), 'f')                  # paving
    base *= 1 + .03 * np.kron(rng.normal(0, 1, (P // 8, P // 8, 1)), np.ones((8, 8, 1)))
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for g in osm['grass'] + osm['park']:
        if len(g) > 2: d.polygon([T(q) for q in g], fill=(96, 128, 62))
    for p in osm['pitches']:
        d.polygon([T(q) for q in p['pts']], fill=(80, 128, 66))
    for g in osm['parking']:
        if len(g) > 2: d.polygon([T(q) for q in g], fill=(112, 112, 114))
    for g in osm['squares']:
        if len(g) > 2: d.polygon([T(q) for q in g], fill=(176, 170, 160))
    for g in osm['water']:                                                      # the ditches and ponds
        if len(g) > 3 and g[0] == g[-1]: d.polygon([T(q) for q in g], fill=(62, 80, 84))
        else: d.line([T(q) for q in g], fill=(62, 80, 84), width=max(1, int(7 * S)), joint='curve')
    Wd = {'motorway': 15, 'trunk': 14, 'primary': 12, 'secondary': 10, 'tertiary': 8, 'residential': 6.5, 'living_street': 5, 'service': 4.5,
          'unclassified': 6, 'pedestrian': 4, 'footway': 2.2, 'cycleway': 2.6, 'steps': 2.5, 'track': 3, 'primary_link': 7, 'secondary_link': 6, 'motorway_link': 8, 'trunk_link': 7}
    ped = ('footway', 'pedestrian', 'steps', 'track', 'path')
    roads = [r for r in osm['roads'] if not r.get('tunnel') and not (r.get('layer') or '0').startswith('-')]
    for r in sorted(roads, key=lambda r: (r['type'] not in ped, Wd.get(r['type'], 3))):
        col = (190, 186, 176) if r['type'] in ped else (150, 84, 70) if r['type'] == 'cycleway' else (82, 82, 86)
        d.line([T(q) for q in r['pts']], fill=col, width=max(1, int(Wd.get(r['type'], 3) * S)), joint='curve')
    for r in roads:                                           # the lane lines on the big roads
        if r['type'] in ('trunk', 'primary', 'secondary', 'tertiary', 'motorway'):
            pts = [T(q) for q in r['pts']]
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                L = math.hypot(x1 - x0, y1 - y0); n = int(L / (6 * S))
                for k in range(0, n, 2):
                    a, b = k / max(n, 1), min(1, (k + 1) / max(n, 1))
                    d.line([(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a), (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)], fill=(228, 228, 222), width=max(1, int(0.15 * S)))
    for r in osm['rail']:
        d.line([T(q) for q in r['pts']], fill=(96, 90, 84), width=max(1, int(3 * S)))
    for b in osm['buildings']:
        d.polygon([T(q) for q in b['pts']], fill=(120, 118, 114))
    im.filter(ImageFilter.GaussianBlur(.6)).save(os.path.join(OUT, name + '.png'))


boards(); wall(); glass(); facade(); solar(); hills()
city(0, (176, 178, 180), True, (40, 50, 60)); city(1, (70, 72, 76), True, (30, 36, 44)); city(2, (150, 60, 50), False, (50, 54, 60))
ground('ground', 210.0, 2048); ground('ground_far', 420.0, 2048)
print('written to', OUT)
