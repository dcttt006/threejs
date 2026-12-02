# Makes the pictures tools/rabat_build.py needs for the Prince Moulay Abdellah
# Stadium (Rabat):
#   tools/rabat/boards.png    the LED boards round the pitch and on the stands' front wall (AFCON 2025)
#   tools/rabat/mosaic.png    the pale wall with blue and orange stars behind the lower tier (Commons, interior)
#   tools/rabat/palm.png      the beige band with the palm leaf behind the south goal (Commons, no 9)
#   tools/rabat/zellige.png   the star pattern on the tunnel's and the benches' walls (Commons, no 46)
#   tools/rabat/ground.png    the ground round the stadium from OpenStreetMap
#   python3 tools/rabat_assets.py
import os, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'rabat')
BOLD = os.path.join(HERE, 'fonts', 'Montserrat-ExtraBold.ttf')
os.makedirs(OUT, exist_ok=True)
RED, DARK, WHITE, GREEN, CREAM = (200, 16, 38), (86, 10, 24), (250, 250, 250), (0, 120, 70), (232, 210, 170)
font = lambda h: ImageFont.truetype(BOLD, int(h))
rng = np.random.default_rng(2025)


def boards():
    # 6 boards of 8 m x 0.95 m, 128 px a metre
    w, h = 1024, 122
    kinds = [('AFRICA CUP OF NATIONS', RED, WHITE), ('MOROCCO 25', DARK, CREAM), ('CAF', WHITE, RED),
             ('AFRICA CUP OF NATIONS', DARK, WHITE), ('MOROCCO 25', RED, WHITE), ('RABAT', GREEN, WHITE)]
    S = Image.new('RGB', (w * 6, h))
    for k, (t, bg, fg) in enumerate(kinds):
        im = Image.new('RGB', (w, h), bg)
        d = ImageDraw.Draw(im)
        f = font(72)
        while d.textlength(t, font=f) > w * 0.84:
            f = font(f.size - 2)
        d.text((w / 2, h / 2), t, font=f, fill=fg, anchor='mm')
        S.paste(im, (k * w, 0))
    S.save(os.path.join(OUT, 'boards.png'))


def mosaic():
    # 6 x 2.5 m: pale blue-grey, small stars in blue and orange
    im = Image.new('RGB', (768, 320), (190, 200, 208))
    d = ImageDraw.Draw(im)
    for _ in range(420):
        x, y, r = rng.integers(0, 768), rng.integers(0, 320), rng.integers(4, 8)
        c = [(70, 120, 175), (196, 112, 62), (228, 232, 236), (110, 150, 190)][rng.integers(0, 4)]
        d.regular_polygon((int(x), int(y), int(r)), 4, rotation=int(rng.integers(0, 90)), fill=c)
    im.save(os.path.join(OUT, 'mosaic.png'))


def palm():
    # 20 x 1.3 m: beige with one long leaf drawn in brown
    W_, H_ = 1280, 84
    im = Image.new('RGB', (W_, H_), (206, 178, 152))
    d = ImageDraw.Draw(im)
    for k in range(30):
        x = 440 + k * 13
        l = 22 + 22 * math.sin(math.pi * min(1, (k + 2) / 30))
        d.line([(x, H_ - 18), (x + 8, H_ - 18 - l * 0.7), (x + 3, H_ - 18 - l)], fill=(112, 74, 60), width=5)
    d.line([(440, H_ - 16), (830, H_ - 16)], fill=(112, 74, 60), width=3)
    im.save(os.path.join(OUT, 'palm.png'))


def zellige():
    # 2 x 2 m: eight-pointed stars, blue, red and orange on cream lines
    n = 256
    im = Image.new('RGB', (n, n), (206, 198, 182))
    d = ImageDraw.Draw(im)
    for ix in range(3):
        for iy in range(3):
            x, y = ix * 128, iy * 128
            for k in range(8):
                a = math.pi * k / 4
                d.regular_polygon((x + 44 * math.cos(a), y + 44 * math.sin(a), 13), 4, rotation=45 * k, fill=(36, 84, 140) if k % 2 else (48, 118, 160))
            d.regular_polygon((x, y, 26), 4, fill=(176, 52, 40)); d.regular_polygon((x, y, 26), 4, rotation=45, fill=(176, 52, 40))
            d.regular_polygon((x + 64, y + 64, 15), 4, rotation=45, fill=(204, 120, 50))
    im.save(os.path.join(OUT, 'zellige.png'))


def ground():
    # 640 x 640 m, 2048 px, row 0 at y = +320: the pale esplanade, lawns, the eucalyptus wood's red earth
    H, P = 320.0, 2048
    osm = json.load(open(os.path.join(OUT, 'osm.json')))
    S = P / (2 * H)
    T = lambda q: ((q[0] + H) * S, (H - q[1]) * S)
    noise = rng.normal(0, 1, (P // 8, P // 8, 1))
    base = np.ones((P, P, 3)) * np.array((196, 182, 162))
    base *= 1 + 0.008 * np.kron(noise, np.ones((8, 8, 1)))
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for g in osm['park']:
        d.polygon([T(q) for q in g], fill=(128, 92, 62))
    for g in osm['grass']:
        d.polygon([T(q) for q in g], fill=(74, 112, 50))
    for p in osm['pitches']:
        d.polygon([T(q) for q in p['pts']], fill=(70, 120, 56))
    W = {'trunk': 20, 'primary': 16, 'secondary': 12, 'tertiary': 10, 'residential': 8, 'service': 6, 'unclassified': 8, 'footway': 3, 'pedestrian': 7, 'path': 2.4}
    for r in sorted(osm['roads'], key=lambda r: W.get(r['type'], 3)):
        if (r.get('layer') or '0').startswith('-') or r.get('tunnel'):
            continue
        col = (186, 168, 148) if r['type'] in ('footway', 'path', 'steps', 'pedestrian', 'service') else (82, 84, 86)
        d.line([T(q) for q in r['pts']], fill=col, width=max(1, int(W.get(r['type'], 3) * S)), joint='curve')
    for r in osm['rail']:
        d.line([T(q) for q in r['pts']], fill=(120, 104, 90), width=int(5 * S))
    im.filter(ImageFilter.GaussianBlur(0.6)).save(os.path.join(OUT, 'ground.png'))


boards(); mosaic(); palm(); zellige(); ground()
