# Makes the pictures tools/monumental_build.py needs (Estadio Monumental Banco
# Pichincha, Guayaquil): the painted stands behind the goals (photos 3, 5-7), the
# boards, the signs, the outside, the ground from OpenStreetMap, and the crest
# (also media/hud/barcelonasc.png for the screen).
#   python3 tools/monumental_assets.py
import os, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'monumental')
BOLD = os.path.join(HERE, 'fonts', 'Montserrat-ExtraBold.ttf')
os.makedirs(OUT, exist_ok=True)
YEL, RED, NAVY, WHITE, BLACK = (246, 206, 18), (190, 28, 44), (32, 58, 128), (248, 248, 246), (22, 22, 26)
font = lambda h: ImageFont.truetype(BOLD, int(h))


def shield(w, h):
    # the outline in a w x h box: the crown of points on top, round at the foot
    P = [(0, .10), (.14, 0), (.22, .07), (.34, .02), (.5, .06), (.66, .02), (.78, .07), (.86, 0), (1, .10), (.95, .20), (.97, .42), (.98, .62), (.90, .80), (.72, .92), (.5, 1), (.28, .92), (.10, .80), (.02, .62), (.03, .42), (.05, .20)]
    return [(x * (w - 1), y * (h - 1)) for x, y in P]


def crest(h, rim=True):
    # Barcelona Sporting Club: the cross and the stripes over B. S. C., blue and red with the ball
    k = 4; H = int(h) * k; W = int(H * .80)
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); body = Image.new('RGBA', (W, H), YEL + (255,)); d = ImageDraw.Draw(body)
    d.rectangle([0, 0, W * .5, H * .38], fill=WHITE)
    d.rectangle([W * .20, 0, W * .29, H * .38], fill=RED); d.rectangle([0, H * .18, W * .5, H * .25], fill=RED)
    for q in range(3):
        d.rectangle([W * (.56 + q * .15), 0, W * (.63 + q * .15), H * .38], fill=RED)
    d.rectangle([0, H * .38, W, H * .54], fill=YEL)
    d.rectangle([0, H * .54, W, H], fill=NAVY)
    for q in (.18, .44, .70):
        d.rectangle([W * q, H * .54, W * (q + .13), H], fill=RED)
    d.text((W * .5, H * .46), 'B. S. C.', font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf', int(H * .13)), fill=BLACK, anchor='mm')
    r = H * .125; cx, cy = W * .5, H * .74
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=WHITE, outline=BLACK, width=k * 2)
    for a in range(5):
        t = math.pi * 2 * a / 5
        d.arc([cx + math.cos(t) * r - r, cy + math.sin(t) * r - r, cx + math.cos(t) * r + r, cy + math.sin(t) * r + r], math.degrees(t) + 120, math.degrees(t) + 240, fill=(60, 60, 64), width=k)
    d.line([(0, H * .38), (W, H * .38)], fill=BLACK, width=k * 2); d.line([(0, H * .54), (W, H * .54)], fill=BLACK, width=k * 2)
    m = Image.new('L', (W, H), 0); md = ImageDraw.Draw(m); md.polygon(shield(W, H), fill=255)
    im.paste(body, (0, 0), m)
    if rim:
        ImageDraw.Draw(im).line(shield(W, H) + [shield(W, H)[0]], fill=BLACK + (255,), width=int(H * .03), joint='curve')
    return im.resize((W // k, H // k), Image.LANCZOS)


def crest1925(h):
    # the first crest (photo 10, left): cross, stripes, stripes, cross
    H = int(h) * 2; W = int(H * .86); body = Image.new('RGBA', (W, H), WHITE + (255,)); d = ImageDraw.Draw(body)
    for qx, qy in ((.5, 0), (0, .5)):
        d.rectangle([W * qx, H * qy, W * (qx + .5), H * (qy + .5)], fill=YEL)
        for q in range(3):
            d.rectangle([W * (qx + .06 + q * .16), H * qy, W * (qx + .14 + q * .16), H * (qy + .5)], fill=RED)
    for qx, qy in ((0, 0), (.5, .5)):
        d.rectangle([W * (qx + .20), H * qy, W * (qx + .29), H * (qy + .5)], fill=RED); d.rectangle([W * qx, H * (qy + .21), W * (qx + .5), H * (qy + .28)], fill=RED)
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon([(0, H * .06), (W * .25, 0), (W * .5, H * .05), (W * .75, 0), (W, H * .06), (W * .96, H * .6), (W * .8, H * .84), (W * .5, H), (W * .2, H * .84), (W * .04, H * .6)], fill=255)
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); im.paste(body, (0, 0), m)
    return im.resize((W // 2, H // 2), Image.LANCZOS)


# ---- the painted stands: 1536 x 768, row 0 the back row; u across as read from the pitch, the tier's own width
def block_text(d, txt, x0, x1, y0, y1, gap=.18):
    # letters of square black blocks, as painted on the steps
    G = {'U': ['101', '101', '101', '101', '111'], 'N': ['111', '101', '101', '101', '101'], 'S': ['111', '100', '111', '001', '111'], 'O': ['111', '101', '101', '101', '111'], 'L': ['100', '100', '100', '100', '111'],
         'I': ['1', '1', '1', '1', '1'], 'D': ['110', '101', '101', '101', '110'], '1': ['110', '010', '010', '010', '111'], '9': ['111', '101', '111', '001', '111'], '2': ['111', '001', '111', '100', '111'], '5': ['111', '100', '111', '001', '111'], ' ': ['0', '0', '0', '0', '0']}
    units = sum(len(G[c][0]) for c in txt) + len(txt) - 1
    u = (x1 - x0) / units; x = x0; v = (y1 - y0) / 5
    for c in txt:
        g = G[c]
        for r, row in enumerate(g):
            for q, b in enumerate(row):
                if b == '1':
                    d.rectangle([x + q * u, y0 + r * v, x + (q + 1) * u, y0 + (r + 1) * v], fill=(44, 42, 46))
        x += (len(g[0]) + 1) * u


def tier_img(name, rows, aisles, hw0, hw1, paint):
    W, H = 1536, 768
    im = Image.new('RGB', (W, H), (240, 197, 14)); d = ImageDraw.Draw(im, 'RGBA')
    # the stairs in red, from the front (bottom) to the back
    for a0, a1, w in aisles:
        for sg in ((1, -1) if a0 else (1,)):
            f = lambda y, hw: W / 2 + sg * y / hw * W / 2
            d.polygon([(f(a0 - w, hw0), H), (f(a0 + w, hw0), H), (f(a1 + w, hw1), 0), (f(a1 - w, hw1), 0)], fill=(176, 40, 54, 255))
    paint(im, d, W, H)
    for r in range(rows):                                                      # each step: its riser in shade
        y = H * (r + 1) / rows
        d.rectangle([0, y - H / rows * .32, W, y], fill=(90, 60, 0, 105))
    rng = np.random.default_rng(len(name))
    a = np.asarray(im).astype('f'); a *= 1 + .012 * np.kron(rng.normal(0, 1, (H // 16, W // 16, 1)), np.ones((16, 16, 1)))
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, name + '.png'))


def paint_low_n(im, d, W, H):
    c = crest(H * .56).resize((int(W * 14.4 / 69), int(H * .54)), Image.LANCZOS); im.paste(c, (W // 2 - c.width // 2, int(H * .08)), c)


def paint_low_s(im, d, W, H):
    c = crest1925(400).resize((int(W * 17 / 69), int(H * .60)), Image.LANCZOS); im.paste(c, (W // 2 - c.width // 2, int(H * .06)), c)


def paint_up_n(im, d, W, H):
    block_text(d, 'UN SOLO', W * .408, W * .592, H * .27, H * .48); block_text(d, 'IDOLO', W * .425, W * .592, H * .56, H * .84); d.polygon([(W * .428, H * .545), (W * .436, H * .545), (W * .446, H * .515), (W * .436, H * .515)], fill=(44, 42, 46))


def paint_up_s(im, d, W, H):
    block_text(d, '1925', W * .41, W * .59, H * .42, H * .78)


# ---- signs, boards, the outside
def sign(name, txt2, w, h, bg, fg, mark=True, txt1='ESTADIO'):
    im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im); f = font(h * .52)
    w1, w2 = d.textlength(txt1, font=f), d.textlength(txt2, font=f); s = h * .62; tot = w1 + w2 + s + h * .7
    k = min(1, w * .94 / tot); f = font(h * .52 * k); w1, w2, s = w1 * k, w2 * k, s * k; x = (w - tot * k) / 2
    d.text((x, h / 2), txt1, font=f, fill=fg, anchor='lm'); x += w1 + h * .35 * k
    d.rounded_rectangle([x, h / 2 - s / 2, x + s, h / 2 + s / 2], s * .12, fill=YEL if bg != YEL else NAVY)
    d.rectangle([x + s * .52, h / 2 - s * .32, x + s * .82, h / 2 - s * .20], fill=NAVY if bg != YEL else YEL); d.rectangle([x + s * .70, h / 2 - s * .32, x + s * .82, h / 2], fill=NAVY if bg != YEL else YEL)
    d.text((x + s + h * .35 * k, h / 2), txt2, font=f, fill=fg, anchor='lm')
    im.save(os.path.join(OUT, name + '.png'))


def boards():
    w, h = 1024, 122
    kinds = [('BANCO PICHINCHA', YEL, BLACK), ('marathon.com.ec', NAVY, WHITE), ('PILSENER', (240, 170, 30), (120, 20, 20)), ('BANCO PICHINCHA', YEL, BLACK), ('marathon.com.ec', NAVY, WHITE), ('BARCELONA SC', RED, WHITE)]
    S = Image.new('RGB', (w * 6, h))
    for k, (t, bg, fg) in enumerate(kinds):
        im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im); f = font(78)
        while d.textlength(t, font=f) > w * .86: f = font(f.size - 2)
        d.text((w / 2, h / 2), t, font=f, fill=fg, anchor='mm'); S.paste(im, (k * w, 0))
    S.save(os.path.join(OUT, 'boards.png'))


def name_band(name, txt):
    im = Image.new('RGB', (2048, 40), YEL); d = ImageDraw.Draw(im); f = font(27); x = 1024 - sum(d.textlength(c, font=f) + 14 for c in txt) / 2
    for c in txt:
        d.text((x, 20), c, font=f, fill=(40, 36, 30), anchor='lm'); x += d.textlength(c, font=f) + 14
    im.save(os.path.join(OUT, name + '.png'))


def facade():
    # outside of the long sides, one bay of 6 m, 24 m up: black columns, yellow bands, red parapets, dark openings (photos 8, 10)
    W, H = 192, 768; im = Image.new('RGB', (W, H), (26, 24, 26)); d = ImageDraw.Draw(im); m = H / 24
    for z in (3.2, 7.2, 11.2, 15.2, 19.2):
        d.rectangle([0, H - (z + 2.2) * m, W, H - (z + .9) * m], fill=(168, 30, 50)); d.rectangle([0, H - (z + .9) * m, W, H - z * m], fill=(232, 178, 24))
    d.rectangle([0, H - 3.2 * m, W, H], fill=(34, 32, 34)); d.rectangle([0, 0, 18, H], fill=(20, 20, 22))
    im.save(os.path.join(OUT, 'facade.png'))


def mural():
    # the south's outside billboard (photos 8, 9): yellow, the crest, MARATHON over it
    im = Image.new('RGB', (1536, 256), YEL); d = ImageDraw.Draw(im); rng = np.random.default_rng(3)
    for k in range(7):
        d.polygon([(0, k * 26), (768, 120 + k * 6), (768, 132 + k * 6), (0, k * 26 + 13)], fill=RED if k % 2 else YEL); d.polygon([(1536, k * 26), (768, 120 + k * 6), (768, 132 + k * 6), (1536, k * 26 + 13)], fill=RED if k % 2 else YEL)
    for x in range(20, 1516, 22):
        if abs(x - 768) < 190: continue
        h = 60 + int(rng.integers(0, 60)); d.polygon([(x - 18, 256), (x, 256 - h), (x + 18, 256)], fill=[(214, 60, 30), (236, 120, 24), BLACK][int(rng.integers(0, 3))]); d.ellipse([x - 9, 246 - h, x + 9, 264 - h], fill=(222, 130, 40))
    c = crest(228); im.paste(c, (768 - c.width // 2, 14), c); im.save(os.path.join(OUT, 'mural.png'))
    im = Image.new('RGB', (512, 512), (18, 18, 20)); d = ImageDraw.Draw(im); G = (214, 160, 44); w, h = 344, 430; ox, oy = 84, 40      # the crest in gold on black (photo 8)
    X = lambda x, y: (ox + x * w, oy + y * h); pts = [(ox + x, oy + y) for x, y in shield(w, h)]; m = Image.new('L', (512, 512), 0); ImageDraw.Draw(m).polygon(pts, fill=255)
    f = Image.new('RGB', (512, 512), (18, 18, 20)); q = ImageDraw.Draw(f)
    q.rectangle([X(0, 0), X(.5, .38)], fill=G); q.rectangle([X(.20, 0), X(.29, .38)], fill=(18, 18, 20)); q.rectangle([X(0, .18), X(.5, .25)], fill=(18, 18, 20))
    for t in (.52, .66, .80, .94): q.rectangle([X(t, 0), X(t + .07, .38)], fill=G)
    q.rectangle([X(0, .40), X(1, .53)], fill=G); q.text(X(.5, .465), 'B. S. C.', font=font(50), fill=(18, 18, 20), anchor='mm')
    for t in (.06, .30, .56, .80): q.rectangle([X(t, .56), X(t + .13, 1)], fill=G)
    q.ellipse([X(.5, .75)[0] - 62, X(.5, .75)[1] - 62, X(.5, .75)[0] + 62, X(.5, .75)[1] + 62], fill=G, outline=(18, 18, 20), width=9)
    for t in range(5):
        a = math.pi * 2 * t / 5; cx, cy = X(.5, .75); q.arc([cx + math.cos(a) * 56 - 56, cy + math.sin(a) * 56 - 56, cx + math.cos(a) * 56 + 56, cy + math.sin(a) * 56 + 56], math.degrees(a) + 130, math.degrees(a) + 230, fill=(18, 18, 20), width=5)
    im.paste(f, (0, 0), m); d.line(pts + pts[:2], fill=G, width=10, joint='curve'); im.save(os.path.join(OUT, 'crestwall.png'))
    im = Image.new('RGB', (1024, 96), (28, 28, 30)); ImageDraw.Draw(im).text((512, 48), 'ESTADIO MONUMENTAL BANCO PICHINCHA', font=font(44), fill=WHITE, anchor='mm'); im.save(os.path.join(OUT, 'southsign.png'))
    im = Image.new('RGB', (512, 96), YEL); ImageDraw.Draw(im).text((256, 48), 'BARCELONA S.C.', font=font(50), fill=BLACK, anchor='mm'); im.save(os.path.join(OUT, 'portal.png'))


def ground():
    H, P = 320.0, 2048; osm = json.load(open(os.path.join(OUT, 'osm.json'))); S = P / (2 * H); T = lambda q: ((q[0] + H) * S, (H - q[1]) * S); rng = np.random.default_rng(7)
    base = np.ones((P, P, 3)) * np.array((104, 118, 72)); base *= 1 + .05 * np.kron(rng.normal(0, 1, (P // 8, P // 8, 1)), np.ones((8, 8, 1)))
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for g in osm['park']: d.polygon([T(q) for q in g], fill=(70, 96, 48))
    for g in osm['grass']: d.polygon([T(q) for q in g], fill=(84, 120, 56))
    d.ellipse([T((-146, 0))[0], T((0, 118))[1], T((146, 0))[0], T((0, -118))[1]], fill=(112, 108, 102))          # the asphalt round the stadium (aerial)
    for g in osm['parking']: d.polygon([T(q) for q in g], fill=(120, 118, 114))
    for p in osm['pitches']: d.polygon([T(q) for q in p['pts']], fill=(70, 124, 52))
    W = {'trunk': 20, 'primary': 14, 'secondary': 12, 'tertiary': 10, 'residential': 8, 'service': 6, 'unclassified': 8, 'footway': 3}
    for r in sorted(osm['roads'], key=lambda r: W.get(r['type'], 3)):
        if r.get('tunnel'): continue
        d.line([T(q) for q in r['pts']], fill=(150, 146, 138) if r['type'] in ('footway', 'path', 'steps', 'pedestrian') else (86, 86, 88), width=max(1, int(W.get(r['type'], 3) * S)), joint='curve')
    im.filter(ImageFilter.GaussianBlur(.6)).save(os.path.join(OUT, 'ground.png'))


crest(400).save(os.path.join(os.path.dirname(HERE), 'media', 'hud', 'barcelonasc.png'))
tier_img('low_n', 42, ((15.9, 19.7, 1.6), (0, 0, 1.2)), 33, 36.5, paint_low_n); tier_img('low_s', 42, ((15.9, 19.7, 1.6), (0, 0, 1.2)), 33, 36.5, paint_low_s)
tier_img('up_n', 45, ((9.6, 11.4, 1.3),), 33, 39.2, paint_up_n); tier_img('up_s', 45, ((9.6, 11.4, 1.3),), 33, 39.2, paint_up_s)
sign('sign_y', 'BANCO PICHINCHA', 1024, 110, YEL, (50, 46, 40)); sign('sign_b', 'BANCO PICHINCHA', 1024, 64, (24, 24, 26), WHITE); sign('sign_g', 'BANCO PICHINCHA', 1024, 110, (84, 82, 84), WHITE)
name_band('name_n', 'ENRIQUE  PAJARITO  CANTOS'); name_band('name_s', 'CARLOS  MUÑOZ  MARTINEZ')
boards(); facade(); mural(); ground()
