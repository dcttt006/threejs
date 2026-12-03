# Makes the pictures tools/nacional_build.py needs (Estadio Nacional, Lima).
#   python3 tools/nacional_assets.py
import os, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'nacional'); BOLD = os.path.join(HERE, 'fonts', 'Montserrat-ExtraBold.ttf')
os.makedirs(OUT, exist_ok=True); font = lambda h: ImageFont.truetype(BOLD, int(h)); rng = np.random.default_rng(1952)


def facade():
    # the perforated aluminium: grey strips, a sweep of red dashes every 29 m (photos 4, 13); u 29 m, v from its foot to its top
    W, H = 1160, 800; a = np.ones((H, W, 3)) * np.array((120, 118, 114)); a *= 1 + .05 * np.repeat(np.repeat(rng.normal(0, 1, (40, 8, 1)), 20, 0), 145, 1)
    a[(np.arange(H) % 12) < 2] *= .82; a[:, (np.arange(W) % 145) < 2] *= .75
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for r in range(34):
        t = r / 33; y = 60 + t * 690; c = 820 - 520 * t ** 1.5                       # leaning: high at the right, sweeping low to the left
        for _ in range(int(rng.integers(1, 3))):
            x = c + rng.normal(0, 70); d.rectangle([x, y, x + int(rng.integers(40, 100)), y + 9], fill=(150, 38, 44))
    im.save(os.path.join(OUT, 'facade.png'))


def boards():
    w, h = 1024, 122; kinds = [('PERÚ', (200, 16, 38), (255, 255, 255)), ('ESTADIO NACIONAL', (250, 250, 250), (180, 16, 34)), ('LIMA', (24, 24, 28), (255, 255, 255)), ('ARRIBA PERÚ', (200, 16, 38), (255, 255, 255)), ('COLOSO DE JOSÉ DÍAZ', (250, 250, 250), (180, 16, 34)), ('CONMEBOL', (20, 60, 130), (255, 255, 255))]
    S = Image.new('RGB', (w * 6, h))
    for k, (t, bg, fg) in enumerate(kinds):
        im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im); f = font(80)
        while d.textlength(t, font=f) > w * .86: f = font(f.size - 2)
        d.text((w / 2, h / 2), t, font=f, fill=fg, anchor='mm'); S.paste(im, (k * w, 0))
    S.save(os.path.join(OUT, 'boards.png'))
    im = Image.new('RGB', (320, 96), (28, 116, 84)); ImageDraw.Draw(im).text((160, 50), 'SALIDA', font=font(62), fill=(255, 255, 255), anchor='mm'); im.save(os.path.join(OUT, 'salida.png'))
    im = Image.new('RGB', (256, 256), (170, 22, 34)); d = ImageDraw.Draw(im); d.ellipse([16, 16, 240, 240], fill=(245, 245, 242))
    for k in range(12):
        t = math.pi * k / 6; d.line([(128 + 92 * math.cos(t), 128 + 92 * math.sin(t)), (128 + 106 * math.cos(t), 128 + 106 * math.sin(t))], fill=(30, 30, 30), width=8)
    d.line([(128, 128), (168, 84)], fill=(20, 20, 20), width=11); d.line([(128, 128), (84, 60)], fill=(20, 20, 20), width=8); im.save(os.path.join(OUT, 'clock.png'))


def ground():
    H, P = 320.0, 2048; osm = json.load(open(os.path.join(OUT, 'osm.json'))); S = P / (2 * H); T = lambda q: ((q[0] + H) * S, (H - q[1]) * S)
    base = np.ones((P, P, 3)) * np.array((158, 148, 134)); base *= 1 + .012 * np.kron(rng.normal(0, 1, (P // 8, P // 8, 1)), np.ones((8, 8, 1)))
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for g in osm['grass'] + osm['park']: d.polygon([T(q) for q in g], fill=(84, 112, 58))
    for g in osm['parking']: d.polygon([T(q) for q in g], fill=(124, 120, 114))
    for p in osm['pitches']: d.polygon([T(q) for q in p['pts']], fill=(176, 84, 66))
    for g in osm['water']:
        if len(g) > 3: d.polygon([T(q) for q in g], fill=(90, 160, 176))
    W = {'motorway': 16, 'trunk': 16, 'primary': 14, 'secondary': 12, 'tertiary': 10, 'residential': 9, 'service': 6, 'unclassified': 8, 'footway': 3, 'busway': 8}
    for r in sorted(osm['roads'], key=lambda r: W.get(r['type'], 3)):
        if r.get('tunnel'): continue
        d.line([T(q) for q in r['pts']], fill=(172, 162, 146) if r['type'] in ('footway', 'path', 'steps', 'pedestrian') else (78, 78, 80), width=max(1, int(W.get(r['type'], 3) * S)), joint='curve')
    im.filter(ImageFilter.GaussianBlur(.6)).save(os.path.join(OUT, 'ground.png'))


facade(); boards(); ground()
# tools/nacional/flag.png: media/flags/pe.svg (the state flag, Commons, public domain) drawn by Chromium;
# flag_fold.png: the same with the shade of its folds, as tools/nacional_build.py bends it
a = np.asarray(Image.open(os.path.join(OUT, 'flag.png')).convert('RGB')).astype('f'); h, w = a.shape[:2]
u = (np.arange(w) + .5)[None, :] / w; v = 1 - (np.arange(h) + .5)[:, None] / h
Image.fromarray(np.clip(a * (1 - .16 * np.clip(u * 1.6, 0, 1) * (1 - np.cos(u * 6.3 - v * .9)))[..., None], 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'flag_fold.png'))
