# Makes the pictures tools/azteca_build.py needs (Estadio Azteca, Mexico City; 'Estadio
# Ciudad de México' at the World Cup of 2026): the green fascias round the boxes' rings
# with MEXICO CITY and the World Cup's golden sun-and-leaf ornaments (photos 7, 8, 12), the
# boards round the pitch (photos 1, 2), the red band round the roof's outer edge with
# ESTADIO, the emblem and CIUDAD DE MÉXICO (photos 3, 10), the banners hung between the
# columns outside (photos 3, 10), the boxes' glass, the ground (OSM). The flags round the
# roof's edge (photos 1, 2, 11) are media/flags rendered into flags.png.
#   python3 tools/azteca_assets.py
import os, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'azteca')
BOLD = os.path.join(HERE, 'fonts', 'Montserrat-ExtraBold.ttf')
COND = os.path.join(HERE, 'fonts', 'BarlowCondensed-ExtraBold.ttf')
os.makedirs(OUT, exist_ok=True)
font = lambda h, f=BOLD: ImageFont.truetype(f, int(h))
rng = np.random.default_rng(1966)
GREEN, GREEN_DK, GOLD, GOLD_DK, WHITE = (14, 122, 84), (8, 74, 52), (232, 196, 72), (176, 136, 40), (248, 248, 244)
RED, RED_DK = (214, 38, 46), (176, 22, 32)


def sun(d, cx, cy, r, col=GOLD, col2=GOLD_DK, rays=11, a0=-math.pi, a1=0.0):
    # the World Cup's ornament on these boards: a half sun of long leaves fanning out (photos 8, 12)
    for k in range(rays):
        a = a0 + (a1 - a0) * (k + .5) / rays
        w = (a1 - a0) / rays * .36
        p = [(cx, cy), (cx + r * math.cos(a - w), cy + r * math.sin(a - w)), (cx + r * 1.04 * math.cos(a), cy + r * 1.04 * math.sin(a)), (cx + r * math.cos(a + w), cy + r * math.sin(a + w))]
        d.polygon(p, fill=col if k % 2 == 0 else col2)
    d.ellipse([cx - r * .22, cy - r * .22, cx + r * .22, cy + r * .22], fill=col)


def star(d, cx, cy, r, fill):
    d.polygon([(cx + (r if k % 2 == 0 else r * .42) * math.cos(-math.pi / 2 + math.pi * k / 5), cy + (r if k % 2 == 0 else r * .42) * math.sin(-math.pi / 2 + math.pi * k / 5)) for k in range(10)], fill=fill)


def fascia():
    # 64 m a picture (4096 x 128, 2 m high): green, MEXICO CITY twice, the gold ornaments by it
    W, H = 4096, 128
    im = Image.new('RGB', (W, H), GREEN); d = ImageDraw.Draw(im)
    for k in range(H):
        d.line([(0, k), (W, k)], fill=tuple(int(c * (0.92 + 0.12 * math.sin(math.pi * k / H))) for c in GREEN))
    for k in range(2):
        x0 = k * 2048
        sun(d, x0 + 150, H * 1.05, 170, rays=9, a0=-math.pi * .95, a1=-math.pi * .05)
        star(d, x0 + 330, H * .32, 20, GOLD)
        d.text((x0 + 900, H / 2 + 2), 'MEXICO CITY', font=font(78), fill=WHITE, anchor='mm')
        sun(d, x0 + 1560, -H * .05, 150, rays=9, a0=math.pi * .05, a1=math.pi * .95)
        d.text((x0 + 1820, H / 2 + 2), 'FIFA WORLD CUP 2026', font=font(34, COND), fill=WHITE, anchor='mm')
    im.save(os.path.join(OUT, 'fascia.png'))


def boards():
    # the LED boards round the pitch: 32 m a picture (2048 x 64, 1 m)
    W, H = 2048, 64
    im = Image.new('RGB', (W, H), GREEN_DK); d = ImageDraw.Draw(im)
    for k in range(2):
        x0 = k * 1024
        d.rectangle([x0, 0, x0 + 1024, H], fill=GREEN)
        sun(d, x0 + 90, H * 1.1, 80, rays=7, a0=-math.pi * .95, a1=-math.pi * .05)
        d.text((x0 + 420, H / 2 + 1), 'MEXICO CITY', font=font(40), fill=WHITE, anchor='mm')
        d.rectangle([x0 + 680, 6, x0 + 1010, H - 6], fill=GREEN_DK)
        d.text((x0 + 845, H / 2 + 1), 'FIFA WORLD CUP 2026', font=font(30, COND), fill=GOLD, anchor='mm')
    im.save(os.path.join(OUT, 'boards.png'))


def band():
    # the red band round the roof's outer edge, 7.5 m high: 128 m a picture (4096 x 240) with
    # the sign in its middle (photos 3, 10): ESTADIO, the emblem in a red box framed white,
    # CIUDAD DE MÉXICO on a darker red; plain red round the rest of the ring
    W, H = 4096, 240
    im = Image.new('RGB', (W, H), RED); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 10], fill=(236, 70, 70)); d.rectangle([0, H - 14, W, H], fill=(150, 18, 26))
    cx = W // 2
    d.text((cx - 560, H / 2), 'ESTADIO', font=font(118), fill=WHITE, anchor='mm')
    d.rectangle([cx - 220, 18, cx - 40, H - 18], fill=WHITE); d.rectangle([cx - 212, 26, cx - 48, H - 26], fill=RED)
    # the emblem: the trophy and 26, plainly
    e = cx - 130
    d.rectangle([e - 46, 40, e + 46, 150], fill=WHITE); d.rectangle([e - 30, 52, e + 30, 140], fill=RED)
    d.ellipse([e - 22, 60, e + 22, 104], fill=WHITE); d.rectangle([e - 10, 100, e + 10, 132], fill=WHITE)
    d.text((e, 182), 'FIFA', font=font(28), fill=WHITE, anchor='mm'); d.text((e, 208), '2026', font=font(22), fill=WHITE, anchor='mm')
    d.rectangle([cx - 10, 26, cx + 1150, H - 26], fill=RED_DK)
    d.text((cx + 570, H / 2), 'CIUDAD DE MÉXICO', font=font(104), fill=WHITE, anchor='mm')
    im.save(os.path.join(OUT, 'band.png'))


def banners():
    # the banners between the columns outside (photo 3), 6 of 256 x 512 (8 x 16 m) side by side
    W, H = 1536, 512
    im = Image.new('RGB', (W, H), GREEN); d = ImageDraw.Draw(im)

    def mosaic(x0, pal, seed):
        r_ = np.random.default_rng(seed)
        for i in range(8):
            for j in range(16):
                c = pal[r_.integers(len(pal))]
                x, y = x0 + i * 32, j * 32
                if r_.random() < .5: d.rectangle([x, y, x + 32, y + 32], fill=c)
                else: d.pieslice([x - 32 * r_.integers(0, 2), y - 32 * r_.integers(0, 2), x + 32 + 32 * r_.integers(0, 2), y + 32 + 32 * r_.integers(0, 2)], 0, 360, fill=c)

    def emblem(x0, top, bottom):
        d.rectangle([x0, 0, x0 + 256, H], fill=(18, 110, 80))
        d.rounded_rectangle([x0 + 78, 70, x0 + 178, 230], 14, fill=WHITE)
        d.ellipse([x0 + 100, 86, x0 + 156, 142], fill=GOLD); d.polygon([(x0 + 104, 128), (x0 + 152, 128), (x0 + 140, 192), (x0 + 116, 192)], fill=GOLD); d.rectangle([x0 + 102, 192, x0 + 154, 210], fill=(20, 110, 80)); d.rectangle([x0 + 106, 196, x0 + 150, 206], fill=GOLD)
        d.text((x0 + 128, 290), top, font=font(38, COND), fill=WHITE, anchor='mm'); d.text((x0 + 128, 330), bottom, font=font(38, COND), fill=WHITE, anchor='mm')

    def skull(x0, top, bottom):
        d.rectangle([x0, 0, x0 + 256, H], fill=(14, 92, 64))
        for k in range(6): sun(d, x0 + 128, 210, 120 - k * 4, (70, 150, 96) if k % 2 else (40, 120, 80), (40, 120, 80), rays=14, a0=0, a1=2 * math.pi)
        d.ellipse([x0 + 74, 120, x0 + 182, 240], fill=GOLD); d.rectangle([x0 + 96, 220, x0 + 160, 270], fill=GOLD)
        for sx in (-1, 1): d.ellipse([x0 + 128 + sx * 26 - 16, 160, x0 + 128 + sx * 26 + 16, 196], fill=(14, 92, 64))
        d.text((x0 + 128, 340), top, font=font(38, COND), fill=WHITE, anchor='mm'); d.text((x0 + 128, 380), bottom, font=font(32, COND), fill=WHITE, anchor='mm')

    mosaic(0, [(234, 94, 40), (40, 160, 90), (120, 70, 170), (246, 200, 50), (220, 50, 70)], 1)
    emblem(256, 'FIFA WORLD CUP', '2026')
    skull(512, 'SOMOS', 'CIUDAD DE MÉXICO')
    emblem(768, 'COPA MUNDIAL', '2026')
    skull(1024, 'WE ARE', 'MEXICO CITY')
    mosaic(1280, [(220, 40, 50), (246, 140, 40), (246, 200, 50), (40, 140, 90)], 2)
    im.save(os.path.join(OUT, 'banners.png'))


def boxes():
    # the boxes' glass round the rings: dark, warm lights inside, white frames every 3 m
    W, H = 512, 128
    a = np.zeros((H, W, 3), 'f'); a[:] = (34, 38, 42)
    y = np.arange(H)[:, None]; x = np.arange(W)[None, :]
    a[(y > H * .5).repeat(W, 1)] = (66, 52, 38)
    a[np.broadcast_to((x % 64) < 4, (H, W))] = (200, 200, 196)
    a[np.broadcast_to(y < 5, (H, W))] = (200, 200, 196)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'boxes.png'))


def ground():
    H, P = 360.0, 2048
    osm = json.load(open(os.path.join(OUT, 'osm.json'))); S = P / (2 * H)
    T = lambda q: ((q[0] + H) * S, (H - q[1]) * S)
    base = np.ones((P, P, 3)) * np.array((150, 146, 138))
    base *= 1 + .012 * np.kron(rng.normal(0, 1, (P // 8, P // 8, 1)), np.ones((8, 8, 1)))
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for g in osm['residential']:
        if len(g) > 2: d.polygon([T(q) for q in g], fill=(170, 160, 150))
    for g in osm['parking']:
        if len(g) > 2: d.polygon([T(q) for q in g], fill=(96, 96, 98))
    for g in osm['squares']:
        if len(g) > 2: d.polygon([T(q) for q in g], fill=(196, 190, 180))
    for g in osm['grass'] + osm['park']:
        if len(g) > 2: d.polygon([T(q) for q in g], fill=(92, 116, 60))
    for p in osm['pitches']:
        d.polygon([T(q) for q in p['pts']], fill=(84, 130, 64))
    Wd = {'motorway': 18, 'trunk': 20, 'primary': 16, 'secondary': 12, 'tertiary': 10, 'residential': 7, 'service': 6, 'unclassified': 8, 'footway': 3, 'busway': 9}
    for r in sorted(osm['roads'], key=lambda r: Wd.get(r['type'], 3)):
        if r.get('tunnel') or (r.get('layer') or '0').startswith('-'): continue
        d.line([T(q) for q in r['pts']], fill=(190, 184, 172) if r['type'] in ('footway', 'path', 'steps', 'pedestrian', 'cycleway') else (68, 68, 72),
               width=max(1, int(Wd.get(r['type'], 3) * S)), joint='curve')
    im.filter(ImageFilter.GaussianBlur(.5)).save(os.path.join(OUT, 'ground.png'))


fascia(); boards(); band(); banners(); boxes(); ground()
print('written to', OUT)
