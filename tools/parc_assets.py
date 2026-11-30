# Makes the pictures tools/parc_build.py needs for the Parc des Princes:
#   tools/parc/psglogo.png        the club's crest (img/psglogo.svg drawn by Chromium:
#                                 scratchpad svg2png.js; made once, kept)
#   tools/parc/fascia_E.png ..    the LED face of the roof's horizontal band, a
#                                 picture a side: royal blue, the club's words
#                                 in white, between them the white-red-white
#                                 stripe with the crest (the photos 4, 5, 12-16)
#   tools/parc/ribbon.png         the LED ribbon on the front of the upper tier
#                                 (photos 1, 2, 4): navy, a red streak, white words
#   tools/parc/boards.png         the LED boards round the pitch (photo 1)
#   tools/parc/vom_sign.png       the sign on the vomitories' boxes (photos 2, 4, 13)
#   tools/parc/banners.png        the three banners between the outer columns
#                                 (photo 6): CHAMPIONS D'EUROPE, the flag, the cup
#   tools/parc/pennants.png       the pennants under the band (photos 4, 7, 12)
#   tools/parc/surround.png       the white words and crests on the blue
#                                 surround behind both goals (photos 5, 7, 9), RGBA
#   tools/parc/ground.png         the ground round the stadium from OpenStreetMap
#   python3 tools/parc_assets.py
import os, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'parc')
FONTS = os.path.join(HERE, 'fonts')
BOLD = os.path.join(FONTS, 'Montserrat-ExtraBold.ttf')
COND = os.path.join(FONTS, 'BarlowCondensed-ExtraBold.ttf')
SERIF = '/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf'
os.makedirs(OUT, exist_ok=True)
BLUE, NAVY, RED, WHITE = (36, 76, 168), (20, 26, 64), (218, 41, 28), (250, 250, 250)
font = lambda path, h: ImageFont.truetype(path, int(h))
CREST = Image.open(os.path.join(OUT, 'psglogo.png')).convert('RGBA')


def crest(h):
    return CREST.resize((int(h), int(h)), Image.LANCZOS)


def spaced(d, xy, txt, f, fill, spacing, anchor='mm'):
    # text with extra letter spacing, centred on xy
    widths = [d.textlength(ch, font=f) for ch in txt]
    total = sum(widths) + spacing * (len(txt) - 1)
    x = xy[0] - total / 2
    for ch, w in zip(txt, widths):
        d.text((x + w / 2, xy[1]), ch, font=f, fill=fill, anchor='mm')
        x += w + spacing
    return total


# ---------------------------------------------------------------- the band round the roof's opening
# 40 px a metre, 3.2 m high; a side runs from the middle of one corner to the
# middle of the next: the long sides 158 m, the ends 74 m
FASCIA_WORDS = {
    'E': ['PARIS SAINT-GERMAIN', "ICI C'EST PARIS", 'PARIS SAINT-GERMAIN'],          # the tunnel side (photos 13, 15)
    'N': ['FIERS DE NOS COULEURS', 'PARIS SAINT-GERMAIN'],                          # the Boulogne end (the ends are short: two)
    'W': ["ICI C'EST PARIS", 'PARIS EST MAGIQUE', 'PARIS SAINT-GERMAIN'],           # the camera's side
    'S': ['RÊVONS PLUS GRAND', 'PARIS SAINT-GERMAIN'],                              # the Auteuil end (photo 5)
}
FASCIA_LEN = {'E': 158.0, 'W': 158.0, 'N': 74.0, 'S': 74.0}


def stripe(d, im, x0, x1, H):
    # the white-red-white stripe across the band, the crest in its middle
    y0, y1 = H * 0.30, H * 0.70
    d.rectangle([x0, y0, x1, y1], fill=WHITE)
    d.rectangle([x0, y0 + H * 0.07, x1, y1 - H * 0.07], fill=RED)
    c = crest(H * 0.86)
    im.paste(c, (int((x0 + x1) / 2 - c.width / 2), int(H * 0.07)), c)


def fascia(side):
    W_, H_ = int(FASCIA_LEN[side] * 40), 128
    im = Image.new('RGB', (W_, H_), BLUE)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W_, 3], fill=(24, 54, 128)); d.rectangle([0, H_ - 4, W_, H_], fill=(24, 54, 128))
    words = FASCIA_WORDS[side]
    n = len(words)
    seg = W_ / n
    f = font(BOLD, 76)
    for k, txt in enumerate(words):
        cx = seg * (k + 0.5)
        fk, sp = f, 12
        probe = sum(d.textlength(ch, font=f) for ch in txt) + 12 * (len(txt) - 1)
        if probe > seg - 700:                                # never wider than its share, room for a stripe each side
            fk, sp = font(BOLD, 76 * (seg - 700) / probe), 12 * (seg - 700) / probe
        tw = spaced(d, (cx, H_ / 2 + 3), txt, fk, WHITE, sp)
        # a stripe either side of the words, as on the photos
        for sgn in (-1, 1):
            a = cx + sgn * (tw / 2 + 60)
            b = a + sgn * min(560, seg / 2 - tw / 2 - 90)
            if abs(b - a) > 200:
                stripe(d, im, min(a, b), max(a, b), H_)
    im.save(os.path.join(OUT, 'fascia_%s.png' % side))
    print('fascia_%s.png' % side, im.size)


# ---------------------------------------------------------------- the ribbon on the upper tier's front
def ribbon():
    # 60 m x 1.0 m at 40 px a metre, repeated round the stadium
    W_, H_ = 2400, 40
    im = Image.new('RGB', (W_, H_), NAVY)
    d = ImageDraw.Draw(im)
    f = font(BOLD, 30)
    for k, txt in enumerate(('PARIS SAINT-GERMAIN', "ICI C'EST PARIS", 'PARIS SAINT-GERMAIN', 'PARIS EST MAGIQUE')):
        x0 = k * 600
        d.polygon([(x0 + 40, H_), (x0 + 110, 0), (x0 + 230, 0), (x0 + 160, H_)], fill=RED)       # the red streak
        d.text((x0 + 380, H_ / 2 + 1), txt, font=f, fill=WHITE, anchor='mm')
    im.save(os.path.join(OUT, 'ribbon.png'))
    print('ribbon.png', im.size)


# ---------------------------------------------------------------- the LED boards round the pitch
def boards():
    BPX = 128
    kinds = [('PARIS SAINT-GERMAIN', NAVY, WHITE, True), ('crest', NAVY, WHITE, False), ("ICI C'EST PARIS", RED, WHITE, False),
             ('PARIS SAINT-GERMAIN', NAVY, WHITE, True), ('PSG', WHITE, NAVY, False), ('PARIS', NAVY, WHITE, True)]
    w_ = 8 * BPX
    sheet = Image.new('RGB', (w_ * len(kinds), 115), NAVY)
    for k, (txt, bg, fg, streak) in enumerate(kinds):
        im = Image.new('RGB', (w_, 115), bg)
        d = ImageDraw.Draw(im)
        if streak:
            d.polygon([(30, 115), (120, 0), (330, 0), (240, 115)], fill=RED)
        if txt == 'crest':
            c = crest(100)
            im.paste(c, (w_ // 2 - 50, 7), c)
        else:
            fo = font(COND, 84)
            tw = d.textlength(txt, font=fo)
            if tw > w_ * 0.80:
                fo = font(COND, 84 * w_ * 0.80 / tw)
            d.text((w_ / 2 + (60 if streak else 0), 60), txt, font=fo, fill=fg, anchor='mm')
        d.line([(0, 0), (0, 115)], fill=(6, 8, 20), width=3)
        sheet.paste(im, (k * w_, 0))
    sheet.save(os.path.join(OUT, 'boards.png'))
    print('boards.png', sheet.size)


# ---------------------------------------------------------------- the sign on the vomitories' boxes
def vom_sign():
    # 2.6 m x 0.8 m: white on the club's blue, the airline's name in two lines (photos 2, 4)
    W_, H_ = 520, 160
    im = Image.new('RGB', (W_, H_), (40, 70, 150))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W_ - 1, H_ - 1], outline=(200, 205, 220), width=4)
    d.text((W_ / 2, 66), 'QATAR', font=font(SERIF, 78), fill=WHITE, anchor='mm')
    spaced(d, (W_ / 2, 126), 'AIRWAYS', font(SERIF, 34), WHITE, 9)
    im.save(os.path.join(OUT, 'vom_sign.png'))
    print('vom_sign.png', im.size)


# ---------------------------------------------------------------- the banners on the outside
def banners():
    # three banners, 8 m x 11 m each at 40 px a metre, side by side (photo 6)
    BW_, BH_ = 320, 440
    sheet = Image.new('RGB', (BW_ * 3, BH_), NAVY)
    # 1: CHAMPIONS D'EUROPE: navy, a red diagonal band, the crest, the words
    im = Image.new('RGB', (BW_, BH_), (24, 34, 86))
    d = ImageDraw.Draw(im)
    d.polygon([(0, 300), (BW_, 180), (BW_, 250), (0, 370)], fill=RED)
    c = crest(170)
    im.paste(c, (BW_ // 2 - 85, 40), c)
    d.text((BW_ / 2, 250), 'CHAMPIONS', font=font(COND, 64), fill=WHITE, anchor='mm')
    d.text((BW_ / 2, 312), "D'EUROPE", font=font(COND, 64), fill=WHITE, anchor='mm')
    d.rectangle([0, 0, BW_ - 1, BH_ - 1], outline=WHITE, width=5)
    sheet.paste(im, (0, 0))
    # 2: the flag: blue, the red band edged white down its middle, the crest on it
    im = Image.new('RGB', (BW_, BH_), (28, 56, 140))
    d = ImageDraw.Draw(im)
    d.rectangle([BW_ * 0.30, 0, BW_ * 0.70, BH_], fill=WHITE)
    d.rectangle([BW_ * 0.37, 0, BW_ * 0.63, BH_], fill=RED)
    c = crest(190)
    im.paste(c, (BW_ // 2 - 95, BH_ // 2 - 95), c)
    sheet.paste(im, (BW_, 0))
    # 3: the cup: navy with stars, a red triangle, the silver cup with its big ears
    im = Image.new('RGB', (BW_, BH_), (18, 28, 72))
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(1970)
    for _ in range(40):
        x, y = rng.integers(10, BW_ - 10), rng.integers(10, 200)
        d.regular_polygon((int(x), int(y), 6), 5, fill=(230, 230, 240))
    d.polygon([(BW_ / 2, 180), (BW_ - 20, BH_ - 20), (20, BH_ - 20)], fill=RED)
    SIL = (200, 204, 212)
    d.ellipse([BW_ / 2 - 60, 120, BW_ / 2 + 60, 230], fill=SIL)
    d.rectangle([BW_ / 2 - 60, 120, BW_ / 2 + 60, 170], fill=SIL)
    for sgn in (-1, 1):
        d.ellipse([BW_ / 2 + sgn * 62 - 32, 120, BW_ / 2 + sgn * 62 + 32, 220], outline=SIL, width=12)
    d.rectangle([BW_ / 2 - 12, 225, BW_ / 2 + 12, 300], fill=SIL)
    d.rectangle([BW_ / 2 - 50, 300, BW_ / 2 + 50, 340], fill=SIL)
    sheet.paste(im, (BW_ * 2, 0))
    sheet.save(os.path.join(OUT, 'banners.png'))
    print('banners.png', sheet.size)


# ---------------------------------------------------------------- the pennants under the band
def pennants():
    # two pennants side by side, each 256 x 512 (3 m x 6 m), the point at the bottom
    W_, H_ = 256, 512
    sheet = Image.new('RGBA', (W_ * 2, H_), (0, 0, 0, 0))
    for k, col in enumerate(((36, 76, 168), (222, 112, 98))):
        im = Image.new('RGBA', (W_, H_), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.polygon([(0, 0), (W_, 0), (W_ / 2, H_)], fill=col + (255,))
        c = crest(150)
        im.paste(c, (W_ // 2 - 75, 50), c)
        sheet.paste(im, (k * W_, 0), im)
    sheet.save(os.path.join(OUT, 'pennants.png'))
    print('pennants.png', sheet.size)


# ---------------------------------------------------------------- the words on the surround
# the floor's rectangle in parc_build.py: x -83.3..83.3, y -63..51 (the tunnel's
# recess at -y); 10 px a metre, row 0 at y = +51
FX0, FX1, FY0, FY1 = -83.3, 83.3, -63.0, 51.0
PXM = 10


def surround():
    W_, H_ = int((FX1 - FX0) * PXM), int((FY1 - FY0) * PXM)
    im = Image.new('RGBA', (W_, H_), (0, 0, 0, 0))
    # one block: the crest, PARIS big, SAINT-GERMAIN under it, read from the
    # middle of the pitch looking at that end (photo 9): the tops towards the stand
    blk = Image.new('RGBA', (int(46 * PXM), int(13 * PXM)), (0, 0, 0, 0))
    d = ImageDraw.Draw(blk)
    c = crest(11 * PXM)
    blk.paste(c, (0, int(1 * PXM)), c)
    spaced(d, (int(29 * PXM), int(4.2 * PXM)), 'PARIS', font(BOLD, 8.4 * PXM), WHITE, 0.8 * PXM)
    spaced(d, (int(29 * PXM), int(10.6 * PXM)), 'SAINT-GERMAIN', font(BOLD, 3.0 * PXM), WHITE, 0.35 * PXM)
    for sx in (1, -1):
        b = blk.rotate(-90 if sx > 0 else 90, expand=True, resample=Image.BICUBIC)
        cx, cy = sx * 69.5, 0.0
        px, py = (cx - FX0) * PXM - b.width / 2, (FY1 - cy) * PXM - b.height / 2
        im.paste(b, (int(px), int(py)), b)
    im.save(os.path.join(OUT, 'surround.png'))
    print('surround.png', im.size)


# ---------------------------------------------------------------- the ground round the stadium
def ground():
    # from OpenStreetMap (tools/parc/osm.json; data © OpenStreetMap contributors,
    # ODbL): 640 x 640 m, 2048 px, row 0 at y = +320. Paris: pale pavements,
    # dark asphalt, the plazas round the stadium in light concrete
    G_HALF, G_PX = 320.0, 2048
    osm = json.load(open(os.path.join(OUT, 'osm.json')))
    S = G_PX / (2 * G_HALF)
    T = lambda q: ((q[0] + G_HALF) * S, (G_HALF - q[1]) * S)
    rng = np.random.default_rng(1972)
    noise = rng.normal(0, 1, (G_PX // 8, G_PX // 8, 1))
    base = np.ones((G_PX, G_PX, 3)) * np.array((150, 146, 138))                 # the city: pavements everywhere
    base *= 1 + 0.04 * np.kron(noise, np.ones((8, 8, 1)))
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for g in osm['grass'] + osm['park']:
        d.polygon([T(q) for q in g], fill=(92, 120, 64))
    for g in osm['parking']:
        d.polygon([T(q) for q in g], fill=(96, 96, 98))
    for g in osm['squares']:
        d.polygon([T(q) for q in g], fill=(176, 170, 160))
    for p in osm['pitches']:
        d.polygon([T(q) for q in p['pts']], fill=(78, 128, 60) if p.get('sport') != 'tennis' else (176, 92, 60))
    d.polygon([T(q) for q in osm['ways']['grounds']], fill=(182, 176, 166))                     # the stadium's own forecourt
    ROAD_W = {'trunk': 22, 'primary': 16, 'secondary': 13, 'tertiary': 11, 'residential': 9, 'service': 6, 'unclassified': 8,
              'footway': 3.0, 'cycleway': 2.4, 'path': 2.4, 'steps': 3.0, 'pedestrian': 8, 'living_street': 7}
    for r in sorted(osm['roads'], key=lambda r: ROAD_W.get(r['type'], 3)):
        if (r.get('layer') or '0').startswith('-') or r.get('tunnel'):
            continue
        w = ROAD_W.get(r['type'], 3)
        col = (172, 166, 156) if r['type'] in ('footway', 'path', 'steps', 'pedestrian') else (64, 68, 72) if r['type'] != 'cycleway' else (90, 100, 88)
        pts = [T(q) for q in r['pts']]
        d.line(pts, fill=col, width=max(1, int(w * S)), joint='curve')
        for q in pts:
            rr = w * S / 2
            d.ellipse([q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], fill=col)
    d.polygon([T(q) for q in osm['ways']['stadium_outer']], fill=(150, 146, 140))
    for b in osm['buildings']:
        d.polygon([T(q) for q in b['pts']], fill=(70, 68, 66))
    im = im.filter(ImageFilter.GaussianBlur(0.6))
    im.save(os.path.join(OUT, 'ground.png'))
    print('ground.png', im.size)


for s_ in 'ENWS':
    fascia(s_)
ribbon()
boards()
vom_sign()
banners()
pennants()
surround()
ground()
