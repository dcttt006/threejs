# Makes the pictures tools/bernabeu_build.py needs for the Santiago Bernabéu:
#   realmadrid.png  REAL MADRID in white seats in the first ring of the east
#                   stand: one pixel a seat, one row a row
#   ribbon.png      the LED ribbons on the rings' fronts: royal blue, white lettering
#   skin.png        the steel louvres of the skin, a metre apart (8 x 8 m)
#   glass.png       the glazed ground floor under the skin, lit at night
#   city0-2.png     the blocks of flats round it at night (25.6 x 48 m)
#   ground.png, ground_far.png  the streets and squares round it from OpenStreetMap
#                   (tools/bernabeu/osm.json, © OpenStreetMap contributors, ODbL), at night
#   python3 tools/bernabeu_assets.py
import json, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'bernabeu')
FONTS = os.path.join(HERE, 'fonts')
os.makedirs(OUT, exist_ok=True)


def letters(text="REAL MADRID", rows=18, gap=2, word_gap=10):
    # wide, round, heavy capitals, as in the seats on the photos (the club's
    # lettering is a geometric sans: Montserrat ExtraBold comes close)
    f = ImageFont.truetype(os.path.join(FONTS, 'Montserrat-ExtraBold.ttf'), 400)

    def letter(ch):
        im = Image.new('L', (700, 600), 0)
        ImageDraw.Draw(im).text((50, 50), ch, font=f, fill=255)
        im = im.crop(im.getbbox())
        cols = max(1, round(im.width / im.height * rows * 0.78))
        a = np.asarray(im.resize((cols * 8, rows * 8), Image.LANCZOS), 'f') / 255.0
        return a.reshape(rows, 8, cols, 8).mean(axis=(1, 3)) > 0.45
    parts = []
    for w, word in enumerate(text.split(' ')):
        if w:
            parts.append(np.zeros((rows, word_gap), bool))
        for k, ch in enumerate(word):
            if k:
                parts.append(np.zeros((rows, gap), bool))
            parts.append(letter(ch))
    cells = np.hstack(parts)
    Image.fromarray((cells * 255).astype(np.uint8)).save(os.path.join(OUT, 'realmadrid.png'))
    for r in range(rows):
        print(''.join('#' if v else '.' for v in cells[r]))
    print(cells.shape[1], 'seats wide')


rng = np.random.default_rng(1947)
font = lambda h, name='Montserrat-ExtraBold.ttf': ImageFont.truetype(os.path.join(FONTS, name), int(h))


def ribbon():
    # the LED ribbons round the fronts of the second and the fourth ring
    # (photos: royal blue, the club's name in white): 64 m a picture, 0.7 m high
    W, H = 4096, 64
    im = Image.new('RGB', (W, H), (18, 46, 168)); d = ImageDraw.Draw(im)
    for k, t in enumerate(('Real Madrid', 'HALA MADRID', 'Real Madrid', 'SANTIAGO BERNABÉU')):
        x0 = k * 1024
        d.text((x0 + 512, H / 2 + 1), t, font=font(38), fill=(246, 246, 250), anchor='mm')
        d.rectangle([x0, 0, x0 + 2, H], fill=(12, 30, 120))
    im.save(os.path.join(OUT, 'ribbon.png'))


def skin():
    # the louvres, linear light values: a dark gap, the blade's upper edge
    # catching the light, its face darkening down; panels 2 m wide a little
    # lighter or darker each, as on the photos (8 x 8 m, 64 px a metre)
    W = H = 512
    v = (np.arange(H) % 64) / 64.0                          # 0 at a blade's top
    prof = np.where(v < 0.10, 0.07, np.where(v < 0.16, 0.80, 0.66 - 0.24 * (v - 0.16) / 0.84))
    a = np.ones((H, W), 'f') * prof[:, None]
    pan = rng.normal(0, 0.05, (H // 64, W // 128))
    a *= 1 + np.kron(pan, np.ones((64, 128)))
    a[:, (np.arange(W) % 128) == 0] *= 0.7
    rgb = np.clip(a[..., None] * np.array((0.80, 0.82, 0.86)), 0, 1)
    srgb = np.where(rgb <= 0.0031308, 12.92 * rgb, 1.055 * rgb ** (1 / 2.4) - 0.055)
    Image.fromarray((srgb * 255).astype(np.uint8)).save(os.path.join(OUT, 'skin.png'))


def glass():
    # the ground floor at night: dark glass, mullions every 1.6 m, the halls
    # behind it dimly lit, an entrance bright now and then (16 x 7 m)
    W, H = 512, 224
    im = Image.new('RGB', (W, H), (12, 14, 18)); d = ImageDraw.Draw(im)
    bw = W // 10
    for k in range(10):
        x0 = k * bw
        c = (92, 76, 56) if k in (3, 4) else (34, 30, 26) if rng.random() < 0.7 else (16, 17, 20)
        d.rectangle([x0, 70, x0 + bw, H], fill=c)
        d.rectangle([x0, 34, x0 + bw, 70], fill=tuple(int(q * 0.6) for q in c))
        d.rectangle([x0, 0, x0 + 2, H], fill=(70, 72, 76))
    d.rectangle([0, 0, W, 30], fill=(20, 20, 24))
    for x in range(0, W, 6):                                   # the lights in the ceiling over the walkway
        d.rectangle([x, 26, x + 2, 29], fill=(150, 140, 120))
    d.rectangle([0, 112, W, 114], fill=(70, 72, 76))
    im.save(os.path.join(OUT, 'glass.png'))


def city(k, wall):
    # a block of flats at night: windows 1.3 m wide every 3.2 m, floors 3 m,
    # a third of them lit; shops along the bottom (25.6 x 48 m, 20 px a metre)
    W, H = 512, 960
    im = Image.new('RGB', (W, H), wall); d = ImageDraw.Draw(im)
    for f in range(16):
        y1 = H - 60 * f
        for c in range(8):
            x0 = c * 64 + 19
            if f == 0:
                lit = rng.random() < 0.7
                d.rectangle([c * 64 + 4, y1 - 58, c * 64 + 60, y1 - 4], fill=(214, 186, 132) if lit else (16, 18, 22))
                continue
            r = rng.random()
            col = (222, 170, 98) if r < 0.22 else (206, 204, 192) if r < 0.32 else (90, 110, 160) if r < 0.34 else (16, 18, 24)
            d.rectangle([x0, y1 - 46, x0 + 26, y1 - 14], fill=col)
            d.rectangle([x0 - 4, y1 - 14, x0 + 30, y1 - 11], fill=tuple(int(q * 0.6) for q in wall))      # the balcony's edge
    im.save(os.path.join(OUT, 'city%d.png' % k))


def ground(name, H, P):
    # the streets at night as the street lights show them, H metres either side
    osm = json.load(open(os.path.join(OUT, 'osm.json'))); S = P / (2 * H)
    T = lambda q: ((q[0] + H) * S, (H - q[1]) * S)
    base = np.ones((P, P, 3)) * np.array((74, 72, 70), 'f')
    base *= 1 + .03 * np.kron(rng.normal(0, 1, (P // 8, P // 8, 1)), np.ones((8, 8, 1)))
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for g in osm['grass'] + osm['park']:
        if len(g) > 2: d.polygon([T(q) for q in g], fill=(30, 40, 24))
    for p in osm['pitches']:
        d.polygon([T(q) for q in p['pts']], fill=(34, 66, 34))
    for g in osm['parking']:
        if len(g) > 2: d.polygon([T(q) for q in g], fill=(44, 44, 46))
    Wd = {'trunk': 11, 'primary': 13, 'secondary': 12, 'tertiary': 9, 'residential': 7, 'living_street': 5, 'service': 4.5, 'unclassified': 6,
          'pedestrian': 4, 'footway': 2.5, 'cycleway': 2.2, 'steps': 2.5, 'track': 3}
    ped = ('footway', 'pedestrian', 'steps', 'cycleway', 'track')
    roads = [r for r in osm['roads'] if not r.get('tunnel') and not (r.get('layer') or '0').startswith('-')]
    for r in sorted(roads, key=lambda r: (r['type'] not in ped, Wd.get(r['type'], 3))):
        w = max(1, int(Wd.get(r['type'], 3) * S))
        d.line([T(q) for q in r['pts']], fill=(98, 94, 90) if r['type'] in ped else (36, 36, 40), width=w, joint='curve')
    for r in roads:                                           # the lane lines on the big roads
        if r['type'] in ('trunk', 'primary', 'secondary', 'tertiary'):
            pts = [T(q) for q in r['pts']]
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                L = math.hypot(x1 - x0, y1 - y0); n = int(L / (6 * S))
                for k in range(0, n, 2):
                    a, b = k / max(n, 1), min(1, (k + 1) / max(n, 1))
                    d.line([(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a), (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)], fill=(120, 120, 116), width=max(1, int(0.15 * S)))
    for b in osm['buildings']:                                # the blocks' footprints, under their walls
        d.polygon([T(q) for q in b['pts']], fill=(40, 38, 38))
    a = np.asarray(im).astype('f')
    glow = np.zeros((P, P), 'f')                              # pools of light under the street lights
    for r in roads:
        if r['type'] in ped: continue
        pts = r['pts']
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            L = math.hypot(x1 - x0, y1 - y0)
            for k in range(int(L // 28) + 1):
                t = k * 28 / max(L, 1e-6)
                if t > 1: break
                px, py = T((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
                if 0 <= px < P and 0 <= py < P: glow[int(py), int(px)] = 1
    g = Image.fromarray((glow * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(7 * S))
    g = np.asarray(g).astype('f'); g /= max(g.max(), 1e-6)
    a = a * (1 + 0.55 * g[..., None]) + 10 * g[..., None]
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.6)).save(os.path.join(OUT, name + '.png'))


letters()
ribbon(); skin(); glass()
for k, wall in enumerate(((58, 40, 34), (66, 62, 56), (74, 74, 72))):
    city(k, wall)
ground('ground', 210.0, 2048); ground('ground_far', 420.0, 2048)
print('written to', OUT)
