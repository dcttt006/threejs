# Makes the pictures tools/palmaseca_build.py needs for the Estadio Deportivo Cali (Palmira,
# 'Estadio de Palmaseca') as it stands in 2026:
#   boards.png      the LED boards round the pitch (no sponsors)
#   glass.png       the boxes' glass in the two big stands
#   facade.png      the big stands' backs: storeys of white slabs, dark glass between
#   hills.png       the Cordillera Central far off in the east, blue in the haze
#   ground.png, ground_far.png  the fields, the road and the car parks from OpenStreetMap
#                   (tools/palmaseca/osm.json, © OpenStreetMap contributors, ODbL)
#   python3 tools/palmaseca_assets.py
import json, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'palmaseca')
FONTS = os.path.join(HERE, 'fonts')
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(2008)
font = lambda h, name='BarlowCondensed-ExtraBold.ttf': ImageFont.truetype(os.path.join(FONTS, name), int(h))


def boards():
    # the LED boards round the pitch: green and white (the club's colours), 64 m a picture, 1 m high
    W, H = 4096, 64
    im = Image.new('RGB', (W, H), (6, 90, 46)); d = ImageDraw.Draw(im)
    words = ('DEPORTIVO CALI', 'VERDIBLANCO', 'PALMIRA', 'VALLE DEL CAUCA', 'DEPORTIVO CALI', 'VERDIBLANCO', 'PALMIRA', 'VALLE DEL CAUCA')
    for k, t in enumerate(words):
        x0 = k * 512
        if k % 2: d.rectangle([x0, 0, x0 + 512, H], fill=(236, 240, 236))
        d.text((x0 + 256, H / 2 + 1), t, font=font(40), fill=(6, 90, 46) if k % 2 else (248, 248, 250), anchor='mm')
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
    # the backs of the big stands (photos): a storey every 4.2 m, a white slab's edge, dark glass
    # and concrete piers between (8 x 8.4 m: two storeys)
    W, H = 256, 268
    im = Image.new('RGB', (W, H), (40, 46, 52)); d = ImageDraw.Draw(im)
    for st in range(2):
        y0 = st * 134
        d.rectangle([0, y0, W, y0 + 22], fill=(222, 222, 216))
        for k in range(4):
            d.rectangle([k * 64, y0 + 22, k * 64 + 8, y0 + 134], fill=(150, 150, 146))
    im.save(os.path.join(OUT, 'facade.png'))


def hills():
    # the Cordillera Central in the east, far off: blue-green in the haze, paler up (u 320 m, v the slope)
    W, H = 1024, 256
    y = (H - 1 - np.arange(H))[:, None] / H
    a = np.ones((H, W, 3), 'f') * (np.array((84, 110, 96), 'f') * (1 - y[..., None]) + np.array((130, 150, 160), 'f') * y[..., None])
    a *= (1 + 0.08 * np.kron(rng.normal(0, 1, (H // 8, W // 8, 1)), np.ones((8, 8, 1))))
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.0)).save(os.path.join(OUT, 'hills.png'))


def ground(name, H, P):
    # the streets in the afternoon sun, H metres either side
    osm = json.load(open(os.path.join(OUT, 'osm.json'))); S = P / (2 * H)
    T = lambda q: ((q[0] + H) * S, (H - q[1]) * S)
    # the fields round it: dry grass and pasture in patches, a few darker trees' shade
    base = np.ones((P, P, 3)) * np.array((128, 132, 76), 'f')
    base *= 1 + .12 * np.kron(rng.normal(0, 1, (P // 64, P // 64, 1)), np.ones((64, 64, 1)))
    base *= 1 + .05 * np.kron(rng.normal(0, 1, (P // 4, P // 4, 1)), np.ones((4, 4, 1)))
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


# the club's shield drawn seat by seat, as on the stand
GLYPH = {'C': ["111", "1..", "1..", "111"], 'A': [".1.", "1.1", "111", "1.1"],
         'L': ["1..", "1..", "1..", "111"], 'I': ["1", "1", "1", "1"]}
def crest_grid(cols, rows):
    # the club's shield (media/hud/deportivocali.png) drawn seat by seat as the stand has it: the
    # scalloped top, a white edge one seat wide down to the round point, the diagonal from low on the
    # left up to high on the right, the lower right white with L I in green in it, the upper left green
    # with DEPORTIVO as a row of white specks, C and A staggered under it in white
    X = (np.arange(cols) + .5) / cols * 2 - 1; Y = (np.arange(rows) + .5) / rows
    x, y = np.meshgrid(X, Y)
    top = 1.0 / rows                                                            # the scallops' points go on the row above
    side = np.where(y < .5, 1.0, 1 - np.clip((y - .5) / .52, 0, 1) ** 1.6)
    ins = (y >= top) & (np.abs(x) <= side + .03)
    pad = np.pad(ins, 1)
    er = ins & pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:] & pad[:-2, :-2] & pad[:-2, 2:] & pad[2:, :-2] & pad[2:, 2:]
    u = (x + 1) / 2
    half = y > .92 + (u - .08) / .9 * (.30 - .92)                                  # below the diagonal
    g = (ins & ~er) | (ins & half)
    def put(ch, cu, r0, val):
        rs = GLYPH[ch]; w = len(rs[0]); c0 = int(round(cu * cols - w / 2))
        for j, r in enumerate(rs):
            for i, c in enumerate(r):
                if c == '1' and er[r0 + j, c0 + i]: g[r0 + j, c0 + i] = val
    for k in range(5):                                                           # the scalloped top: five points, the corners up
        c = int(round(k * (cols - 2) / 4)); g[0, c:c + 2] = True
    for c in range(int(.22 * cols), int(.8 * cols), 3):                           # DEPORTIVO
        if er[3, c] and not half[3, c]: g[3, c] = True
    put('C', .28, 5, True); put('A', .42, 5, True)
    put('L', .64, 9, False); put('I', .78, 8, False)
    return g


def letters():
    # the lettering in white seats on the east stand's lower tier (photos 2018-2026): DEPORTIVO across
    # the upper band, C A, the crest, L I across the lower one; 84 m long, 8 px a metre, a pixel a row
    # (the bottom row of the picture is the front row); each seat takes the pixel under its middle
    W, R = 672, 14; X, Y = 4, 16                                  # the drawing at 4 x 16 times that
    big = font(400, 'Montserrat-ExtraBold.ttf')
    def glyph(ch):
        g = Image.new('L', (520, 520), 0); ImageDraw.Draw(g).text((260, 260), ch, font=big, fill=255, anchor='mm')
        return g.crop(g.getbbox())
    def band(items, rows_hi):
        b = Image.new('L', (W * X, R * Y), 0)
        for cx, g, w_m, *rr in items:
            r0, r1 = rr[0] if rr else rows_hi
            w = int(w_m * 8 * X); h = int(r1 * Y) - int(r0 * Y)
            g = g(w, h) if callable(g) else g.resize((w, h), Image.LANCZOS)
            b.paste(g, (int(cx * W * X - w / 2), R * Y - int(r1 * Y)), g)
        return b.resize((W, R), Image.BOX).point(lambda v: 255 if v > 100 else 0)

    o_w = glyph('O').width / glyph('O').height
    up = band([((i + .5) / 9, glyph(ch), 5.8 * (glyph(ch).width / glyph(ch).height) / o_w) for i, ch in enumerate('DEPORTIVO')], (4.0, 11.0))
    lo = band([(.10, glyph('C'), 9.0), (.30, glyph('A'), 9.6), (.70, glyph('L'), 7.2), (.90, glyph('I'), 2.6)], (1.8, 11.8))
    cg = crest_grid(27, R)                                      # the shield seat by seat, 27 seats (12.7 m) across the band
    cw = int(round(27 * 0.47 * 8)); lo.paste(Image.fromarray((cg * 255).astype(np.uint8)).resize((cw, R), Image.NEAREST), (W // 2 - cw // 2, 0))
    m = Image.new('L', (W, 2 * R), 0); m.paste(up, (0, 0)); m.paste(lo, (0, R))
    m.save(os.path.join(OUT, 'letters.png'))


def endcrest():
    # the club's shield painted big on the terracing of the end to the right of the lettered stand
    # (a film of the ground staff on the pitch, 2024, and a photo from the far corner): the club's own
    # shield, so its outline is taken from the logo itself (img/depcalilogo.png, as wide as it is high):
    # the three points on top with the swags between them, the sides down to the point. Two white
    # lines follow the edge; inside them DEPORTIVO, C and A in white on the bare half, and the half under
    # the diagonal all white with L and I left bare.
    # 12 m wide over the 17 rows: 19 m up the slope, but the whole ground sees that slope from low down
    # (hardly more than the risers, 7 m of them), so it is painted narrower than it is long and reads
    # as a shield, not as a stripe. 16 px a metre across, six a row up (five up the riser, one for the
    # tread), the bottom of the picture the front row
    M = 40; Wm, Hm = 12.0, 19.0; N = int(Hm * M)                                     # drawn square, 19 m a side
    logo = Image.open(os.path.join(HERE, '..', 'img', 'depcalilogo.png')).convert('RGBA').split()[3]
    x0, y0, x1, y1 = logo.point(lambda v: 255 if v > 128 else 0).getbbox(); k = N / max(x1 - x0, y1 - y0)   # logo pixels to picture pixels
    sil = np.array(logo.crop((x0, y0, x1, y1)).resize((N, N), Image.LANCZOS)) > 128
    # how far in from the edge every point of the shield is, in metres (worn away a pixel at a time)
    dist = np.zeros((N, N), 'f'); cur = np.pad(sil, 1)
    for i in range(int(1.6 * M)):
        dist += cur[1:-1, 1:-1] / M
        nb = cur[:-2, 1:-1] & cur[2:, 1:-1] & cur[1:-1, :-2] & cur[1:-1, 2:]
        if i % 2: nb &= cur[:-2, :-2] & cur[:-2, 2:] & cur[2:, :-2] & cur[2:, 2:]
        cur = np.pad(cur[1:-1, 1:-1] & nb, 1)
    LINE, GAP = 0.42, 0.30
    field = dist > 2 * LINE + 2 * GAP - .01
    P = lambda x, y: ((x - x0) * k, (y - y0) * k)                                    # a point of the logo in the picture
    (ax, ay), (bx, by) = P(124, 256), P(312, 120)                                    # the diagonal, low on the left to high on the right
    yy, xx = np.mgrid[0:N, 0:N]
    under = (xx - ax) * (by - ay) - (yy - ay) * (bx - ax) < 0
    wh, bare = Image.new('L', (N, N), 0), Image.new('L', (N, N), 0)
    def word(t, s, box):                                                              # a word fitted in a box of the logo
        f = font(400, 'Montserrat-ExtraBold.ttf'); im = Image.new('L', (3600, 560), 0)
        ImageDraw.Draw(im).text((1800, 280), s, font=f, fill=255, anchor='mm'); im = im.crop(im.getbbox())
        (u0, v0), (u1, v1) = P(box[0], box[1]), P(box[2], box[3])
        im = im.resize((int(u1 - u0), int(v1 - v0)), Image.LANCZOS); t.paste(255, (int(u0), int(v0)), im)
    word(wh, 'DEPORTIVO', (92, 84, 310, 120))                                           # painted bigger than on the logo, as on the stand
    word(wh, 'C', (88, 128, 138, 176)); word(wh, 'A', (150, 158, 208, 208))
    word(bare, 'L', (216, 212, 258, 268)); word(bare, 'I', (274, 250, 292, 308))
    inside = (under | (np.array(wh) > 128)) & ~(np.array(bare) > 128)
    g = ((dist > 0) & (dist <= LINE)) | ((dist > LINE + GAP) & (dist <= 2 * LINE + GAP)) | (field & inside)
    rows = 17
    m = Image.fromarray((g * 255).astype('uint8')).resize((int(Wm * 16), rows * 6), Image.BOX).point(lambda v: 255 if v > 105 else 0)
    m.save(os.path.join(OUT, 'endcrest.png'))


boards(); glass(); facade(); hills(); letters(); endcrest()
ground('ground', 210.0, 2048); ground('ground_far', 420.0, 2048)
print('written to', OUT)
