# Makes the pictures tools/arrowhead_build.py needs (Arrowhead Stadium, Kansas City; 'Kansas City Stadium'
# at the World Cup of 2026): the navy World Cup ribbons with KANSAS CITY and FIFA WORLD CUP 2026 and their gold
# stars and stripes (the World Cup's photos on Commons: Netherlands - Tunisia, Argentina - Switzerland), the
# boards round the pitch, the suites' glass, the outside's concrete, the two boards on the end decks' corners
# with the World Cup's emblem between gold stripes and stars, the back of the oval boards (FIFA WORLD CUP 2026
# on blue with gold stripes and stars), the ground (OSM).
#   python3 tools/arrowhead_assets.py
import os, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'arrowhead')
BOLD = os.path.join(HERE, 'fonts', 'Montserrat-ExtraBold.ttf')
COND = os.path.join(HERE, 'fonts', 'BarlowCondensed-ExtraBold.ttf')
os.makedirs(OUT, exist_ok=True)
font = lambda h, f=BOLD: ImageFont.truetype(f, int(h))
rng = np.random.default_rng(1972)
GREEN, GREEN_DK, GOLD, WHITE, BLUE = (22, 40, 120), (14, 24, 78), (214, 172, 96), (246, 246, 242), (30, 62, 170)


def star(d, cx, cy, r, c):
    d.polygon([(cx + (r if k % 2 == 0 else r * .42) * math.sin(math.pi * k / 5), cy - (r if k % 2 == 0 else r * .42) * math.cos(math.pi * k / 5)) for k in range(10)], fill=c)


def arcs(d, cx, cy, r0, n, side, W):
    # the gold stripes curving round the emblem, as on the boards and the oval's back (photos)
    for j in range(n):
        r = r0 + j * W * 1.8
        d.arc([cx - r, cy - r, cx + r, cy + r], 100 if side < 0 else -80, 260 if side < 0 else 80, fill=GOLD, width=int(W))


def emblem(d, cx, cy, h, col=WHITE):
    # the World Cup's emblem: the 2 over the 6, the cup in front, FIFA, WORLD CUP 2026
    d.text((cx, cy - h * .27), '2', font=font(h * .44), fill=col, anchor='mm')
    d.text((cx, cy + h * .04), '6', font=font(h * .44), fill=col, anchor='mm')
    w = h * .055
    d.ellipse([cx - w, cy - h * .3, cx + w, cy - h * .3 + 2 * w], fill=GOLD)
    d.polygon([(cx - w * 1.1, cy - h * .16), (cx + w * 1.1, cy - h * .16), (cx + w * .8, cy + h * .08), (cx - w * .8, cy + h * .08)], fill=GOLD)
    d.rectangle([cx - w, cy + h * .08, cx + w, cy + h * .11], fill=(30, 122, 74))
    d.text((cx, cy + h * .22), 'FIFA', font=font(h * .07), fill=col, anchor='mm')
    d.text((cx, cy + h * .31), 'WORLD CUP', font=font(h * .08, COND), fill=col, anchor='mm')
    d.text((cx, cy + h * .39), '2026', font=font(h * .08, COND), fill=col, anchor='mm')


def fascia():
    W, H = 3072, 64
    im = Image.new('RGB', (W, H), GREEN); d = ImageDraw.Draw(im)
    for k, text in enumerate(('KANSAS CITY', 'FIFA WORLD CUP 2026', 'KANSAS CITY', 'FIFA WORLD CUP 2026')):
        x0 = k * 768
        for j in range(4):                                  # the gold stripes sweeping in and the stars (photos)
            d.line([(x0 + 30 + j * 14, H - 4), (x0 + 90 + j * 14, 4)], fill=GOLD, width=5)
        for j in range(3): star(d, x0 + 640 + j * 34, H / 2, 10, GOLD)
        d.text((x0 + 384, H / 2), text, font=font(40, COND), fill=WHITE, anchor='mm')
    im.save(os.path.join(OUT, 'fascia.png'))


def boards():
    W, H = 2048, 64
    im = Image.new('RGB', (W, H), GREEN_DK); d = ImageDraw.Draw(im)
    for k in range(2):
        x0 = k * 1024
        d.rectangle([x0, 0, x0 + 640, H], fill=GREEN)
        d.text((x0 + 320, H / 2 + 1), 'FIFA WORLD CUP 2026', font=font(44, COND), fill=WHITE, anchor='mm')
        d.text((x0 + 830, H / 2 + 1), 'KANSAS CITY', font=font(40, COND), fill=GOLD, anchor='mm')
    im.save(os.path.join(OUT, 'boards.png'))


def glass():
    W, H = 512, 128
    a = np.zeros((H, W, 3), 'f'); a[:] = (36, 42, 48)
    y = np.arange(H)[:, None]; x = np.arange(W)[None, :]
    a[np.broadcast_to(y > H * .5, (H, W))] = (78, 66, 52)
    a[np.broadcast_to((x % 64) < 3, (H, W))] = (200, 202, 204)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'glass.png'))


def skin():
    # the outside: the bare concrete frames with the dark concourses between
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


def emblem_board():
    # the boards on the end decks' corners (photos 134, 135): the emblem in the middle of a navy panel,
    # gold stripes curving out to both sides with stars over them, a white frame
    W, H = 1024, 320
    im = Image.new('RGB', (W, H), (232, 232, 230)); d = ImageDraw.Draw(im)
    d.rectangle([22, 22, W - 22, H - 22], fill=(26, 44, 104))
    for side in (-1, 1):
        cx = W / 2 + side * 520
        for j in range(4):
            r = 230 + j * 36
            d.arc([cx - r, H / 2 + 40 - r, cx + r, H / 2 + 40 + r], 180 if side > 0 else 270, 270 if side > 0 else 360, fill=GOLD, width=14)
        for j in range(3): star(d, W / 2 + side * (300 + j * 70), 70 + j * 14, 18, GOLD)
    emblem(d, W / 2, H / 2 + 8, 250)
    im.save(os.path.join(OUT, 'emblemboard.png'))


def oval_back():
    # the oval boards' backs (photo 91): FIFA WORLD CUP 2026 on blue, gold stars and stripes under it
    W, H = 1024, 352
    im = Image.new('RGB', (W, H), (26, 46, 120)); d = ImageDraw.Draw(im)
    for j in range(5):
        r = 330 + j * 26
        d.arc([W / 2 - r * 1.6, H + 120 - r, W / 2 + r * 1.6, H + 120 + r], 200, 340, fill=GOLD, width=10)
    for j in range(7): star(d, W / 2 + (j - 3) * 70, H * .72 + abs(j - 3) * 9, 16, GOLD)
    d.text((W / 2, H * .42), 'FIFA WORLD CUP 2026', font=font(76, COND), fill=WHITE, anchor='mm')
    im.save(os.path.join(OUT, 'ovalback.png'))


fascia(); boards(); glass(); skin(); emblem_board(); oval_back(); ground()
print('written to', OUT)
