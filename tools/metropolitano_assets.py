# Makes the pictures tools/metropolitano_build.py needs (Estadio Metropolitano
# Roberto Meléndez, Barranquilla, as rebuilt in 2026 for the final of the Copa
# Sudamericana): the crest (img/juniorlogo.webp, also media/hud/junior.png for
# the screens), the letters in the seats of both ends (photos 1, 3, 4, 9: 1924
# in the north, JUNIOR F.C. and the crest in the south), the blue LED ribbon
# and the banners over it, the boards round the pitch (photos 1, 11), the white
# lamellae of the facade over its red foot (photos 2, 8), the ground (OSM).
#   python3 tools/metropolitano_assets.py
import os, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, 'metropolitano')
BOLD = os.path.join(HERE, 'fonts', 'Montserrat-ExtraBold.ttf')
COND = os.path.join(HERE, 'fonts', 'BarlowCondensed-ExtraBold.ttf')
os.makedirs(OUT, exist_ok=True)
font = lambda h, f=BOLD: ImageFont.truetype(f, int(h))
rng = np.random.default_rng(1924)
BLUE, NAVY, GOLD, WHITE = (24, 64, 206), (16, 30, 96), (236, 190, 72), (250, 250, 248)
# the seats' palette in the masks: white, red, blue
P_WHITE, P_RED, P_BLUE = (255, 255, 255), (220, 30, 40), (20, 50, 170)


def crest_image():
    im = Image.open(os.path.join(ROOT, 'img', 'juniorlogo.webp')).convert('RGBA')
    return im.crop(im.getchannel('A').getbbox())


def crest():
    c = crest_image()
    c.resize((round(512 * c.width / c.height), 512), Image.LANCZOS).save(os.path.join(OUT, 'crest.png'))
    c.resize((round(420 * c.width / c.height), 420), Image.LANCZOS).save(os.path.join(ROOT, 'media', 'hud', 'junior.png'))


def star(d, cx, cy, r, fill):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + math.pi * k / 5
        rr = r if k % 2 == 0 else r * 0.42
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=fill)


def cup(d, cx, cy, h, fill):
    # the trophy, plain: a bowl on a stem and a foot
    w = h * 0.5
    d.ellipse([cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + w], fill=fill)
    d.polygon([(cx - w * 0.16, cy), (cx + w * 0.16, cy), (cx + w * 0.10, cy + h * 0.30), (cx - w * 0.10, cy + h * 0.30)], fill=fill)
    d.rectangle([cx - w * 0.36, cy + h * 0.30, cx + w * 0.36, cy + h * 0.5], fill=fill)


def fit(d, text, f, wmax, path=BOLD):
    while d.textlength(text, font=f) > wmax and f.size > 8:
        f = font(f.size - 2, path)
    return f


def ribbon():
    # the LED ribbon round the roof's edge, 2.4 m high: 80 px a metre, 51.2 m a picture
    # (photos 1, 11, 12): bright blue, the competition and the final in white, stars
    W, H = 4096, 192
    a = np.zeros((H, W, 3), 'f'); a[:] = BLUE
    a *= (1.0 + 0.10 * np.cos(np.linspace(-1.4, 1.4, H)))[:, None, None]
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    items = [('CONMEBOL', 'SUDAMERICANA'), ('BARRANQUILLA', 'FINAL 2026'), ('LA GRAN', 'CONQUISTA'), ('CONMEBOL', 'SUDAMERICANA')]
    seg = W / len(items)
    for k, (a1, a2) in enumerate(items):
        x0 = k * seg
        cup(d, x0 + 150, H / 2, 132, WHITE)
        f1 = font(46); f2 = font(86, COND)
        d.text((x0 + 250, 52), a1, font=f1, fill=(214, 226, 255), anchor='lm')
        d.text((x0 + 250, 126), a2, font=fit(d, a2, f2, seg - 420, COND), fill=WHITE, anchor='lm')
        star(d, x0 + seg - 70, H / 2, 34, GOLD)
        d.line([(x0, 0), (x0, H)], fill=(10, 30, 120), width=3)
    im.save(os.path.join(OUT, 'ribbon.png'))


def fascia():
    # the banners hung over the ribbon for the final (photos 1, 11): grey-blue
    # panels, gold stars, LA GRAN CONQUISTA; 3.4 m high, 24 m a picture (60 px a metre)
    W, H = 1440, 204
    y = np.linspace(0, 1, H)[:, None, None]
    a = np.array((78, 92, 124), 'f') * (1 - y) + np.array((104, 118, 150), 'f') * y
    a = np.broadcast_to(a, (H, W, 3)).copy()
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for k in range(3):
        x0 = k * 480
        d.line([(x0, 0), (x0, H)], fill=(52, 62, 88), width=4)
        star(d, x0 + 62, 78, 40, GOLD); star(d, x0 + 104, 140, 22, GOLD); star(d, x0 + 418, 64, 20, GOLD)
        d.text((x0 + 270, 80), 'LA GRAN', font=font(38), fill=WHITE, anchor='mm')
        d.text((x0 + 270, 132), 'CONQUISTA', font=fit(d, 'CONQUISTA', font(48), 270), fill=WHITE, anchor='mm')
    im.save(os.path.join(OUT, 'fascia.png'))


def boards():
    # the boards round the pitch (photo 1): dark blue, the competition and the
    # final with a star between; two of them, 0.96 m high, 20.5 m a picture
    W, H = 2048, 96
    for name, parts in (('boards.png', [('CONMEBOL SUDAMERICANA', WHITE, 44), ('BARRANQUILLA FINAL 2026', (214, 226, 255), 40)]),
                        ('boards2.png', [('LA GRAN CONQUISTA', WHITE, 50), ('CONMEBOL SUDAMERICANA', (214, 226, 255), 40)])):
        im = Image.new('RGB', (W, H), (22, 40, 132)); d = ImageDraw.Draw(im)
        for k in range(2):
            x = k * 1024 + 34
            for text, col, size in parts:
                f = fit(d, text, font(size), 430)
                d.text((x, 50), text, font=f, fill=col, anchor='lm')
                x += d.textlength(text, font=f) + 34
                star(d, x, 48, 20, GOLD)
                x += 34
        im.save(os.path.join(OUT, name))


def facade():
    # one bay of the facade between two of its columns: 12 m wide, from the
    # ground (4 m over the pitch) to the roof's edge (36 m): the red foot with a
    # dark strip of doors, over it the white lamellae with the LED lights between
    # them and a red line along them (photos 2, 8); 40 px a metre
    S = 40; W, H = 12 * S, 32 * S
    a = np.zeros((H, W, 3), 'f')
    z = 36.0 - (np.arange(H) + 0.5) / S                # the height of each row of pixels
    u = (np.arange(W) + 0.5) / S
    fin = (u % 0.6) < 0.36
    a[:] = np.where(fin[None, :, None], np.array((236, 236, 232), 'f'), np.array((150, 152, 156), 'f'))
    a[:, :] *= (1 - 0.18 * np.clip((u % 0.6 - 0.36) / 0.24, 0, 1) * (~fin))[None, :, None]
    a *= (1 - 0.05 * ((z % 3.2) < 0.08))[:, None, None]            # the rails behind the fins
    red = np.array((196, 30, 40), 'f')
    foot = z < 9.5
    a[foot] = red
    doors = (z < 7.2) & (z > 4.0)
    a[doors[:, None].repeat(W, 1) & ((u % 6.0) > 1.6)[None, :] & ((u % 6.0) < 4.4)[None, :]] = (54, 40, 42)
    a[(np.abs(z - 9.5) < 0.12)] = (120, 18, 24)
    line = np.abs(z - 11.4) < 0.28
    a[line] = red
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    im.save(os.path.join(OUT, 'facade.png'))


def text_mask(lines, w, h, tracking=0.0):
    # draw big, shrink to one pixel a seat: red where the letters are
    S = 12
    im = Image.new('L', (w * S, h * S), 0); d = ImageDraw.Draw(im)
    for text, cx, cy, size in lines:
        f = font(size * S, BOLD)
        d.text((cx * S, cy * S), text, font=f, fill=255, anchor='mm')
    return im


def mosaic(name, cols, rows, draw):
    # cols: seats along the end (0.5 m each), rows: from the front row (top of
    # the picture) back; the picture is read the way the pitch sees it
    S = 12
    big = Image.new('RGB', (cols * S, rows * S), P_WHITE)
    draw(big, S)
    small = big.resize((cols, rows), Image.BOX)
    a = np.asarray(small).astype('f')
    pal = np.array([P_WHITE, P_RED, P_BLUE], 'f')
    k = np.argmin(((a[:, :, None, :] - pal[None, None]) ** 2).sum(-1), -1)
    Image.fromarray(pal[k].astype(np.uint8)).save(os.path.join(OUT, name))


def north(big, S):
    # 1924 across the north end (photos 1, 3), red on white
    word(big, '1924', .07, .93, .06, .94, P_RED)


def word(big, text, x0, x1, top, bottom, col):
    # a word filling a box (in the picture's pixels), stretched to it
    W, H = big.size
    f = font(200, BOLD)
    tmp = Image.new('L', (10, 10)); d = ImageDraw.Draw(tmp)
    l, t, r, b = d.textbbox((0, 0), text, font=f)
    lay = Image.new('L', (r - l, b - t), 0); ImageDraw.Draw(lay).text((-l, -t), text, font=f, fill=255)
    bw, bh = int((x1 - x0) * W), int((bottom - top) * H)
    lay = lay.resize((bw, bh), Image.LANCZOS)
    big.paste(Image.new('RGB', (bw, bh), col), (int(x0 * W), int(top * H)), lay)


def south(big, S):
    # JUNIOR F.C. and the crest (photos 4, 9): red letters on white with an aisle
    # between the words, the crest in blue, red and white; read from the pitch
    W, H = big.size
    word(big, 'JUNIOR', .04, .50, .06, .94, P_RED)
    word(big, 'F.C.', .58, .78, .06, .94, P_RED)
    c = crest_image()
    ch = int(H * 0.96); cw = int(ch * c.width / c.height * 1.3)     # the rows are deeper than the seats are wide
    c = c.resize((cw, ch), Image.LANCZOS)
    a = np.asarray(c).astype('f')
    rgb, al = a[..., :3], a[..., 3:] / 255
    pal = np.array([P_WHITE, P_RED, P_BLUE], 'f')
    src = np.array([(255, 255, 255), (210, 32, 20), (0, 48, 160)], 'f')
    k = np.argmin(((rgb[:, :, None, :] - src[None, None]) ** 2).sum(-1), -1)
    q = pal[k] * al + np.array(P_WHITE, 'f') * (1 - al)
    big.paste(Image.fromarray(q.astype(np.uint8)), (int(W * 0.89 - cw / 2), int(H * 0.02)), Image.fromarray((al[..., 0] * 255).astype(np.uint8)))


def ground():
    H, P = 320.0, 2048
    osm = json.load(open(os.path.join(OUT, 'osm.json'))); S = P / (2 * H)
    T = lambda q: ((q[0] + H) * S, (H - q[1]) * S)
    base = np.ones((P, P, 3)) * np.array((168, 160, 146))
    base *= 1 + .012 * np.kron(rng.normal(0, 1, (P // 8, P // 8, 1)), np.ones((8, 8, 1)))
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for g in osm['grass'] + osm['park']:
        if len(g) > 2: d.polygon([T(q) for q in g], fill=(96, 120, 62))
    for g in osm['parking']:
        if len(g) > 2: d.polygon([T(q) for q in g], fill=(118, 116, 112))
    for p in osm['pitches']:
        col = (62, 120, 70) if p.get('surface') == 'artificial_turf' else (176, 92, 70) if p.get('sport') in ('tennis', 'basketball') else (90, 128, 64)
        d.polygon([T(q) for q in p['pts']], fill=col)
    for g in osm['water']:
        if len(g) > 2: d.line([T(q) for q in g], fill=(96, 118, 104), width=int(5 * S))
    Wd = {'motorway': 16, 'trunk': 16, 'primary': 14, 'secondary': 12, 'tertiary': 10, 'residential': 8, 'service': 5, 'unclassified': 8, 'footway': 3, 'busway': 9}
    for r in sorted(osm['roads'], key=lambda r: Wd.get(r['type'], 3)):
        if r.get('tunnel') or r['type'] == 'raceway': continue
        d.line([T(q) for q in r['pts']], fill=(176, 168, 152) if r['type'] in ('footway', 'path', 'steps', 'pedestrian', 'cycleway') else (74, 74, 78),
               width=max(1, int(Wd.get(r['type'], 3) * S)), joint='curve')
    # the plaza round the stadium: light paving inside the site's wall (OSM)
    wall = osm['ways'].get('site_wall')
    if wall:
        d.polygon([T(q) for q in wall], fill=(198, 192, 180))
    im.filter(ImageFilter.GaussianBlur(.6)).save(os.path.join(OUT, 'ground.png'))


crest()
ribbon(); fascia(); boards(); facade()
mosaic('mosaic_n.png', 120, 14, north)
mosaic('mosaic_s.png', 150, 18, south)
ground()
print('written to', OUT)
