# Makes the pictures tools/montjuic_build.py needs for the Estadi Olímpic
# Lluís Companys (Montjuïc), as on the photos of FC Barcelona's seasons there
# (2023-2025):
#   tools/montjuic/cloth.png   the big cloth on the grass in each curve: dark
#                              blue swathes over red (traced from img/1.png),
#                              the club's own crest (barcalogo.png, a copy of
#                              img/barcalogo.png) in the middle, its top
#                              towards the stand
#   tools/montjuic/tarp.png    the blaugrana covers over the first rows of seats
#   tools/montjuic/band.png    the red banners on the front of the upper tier:
#                              FC BARCELONA in white, MÉS QUE UN CLUB in yellow
#   tools/montjuic/clock.png   the clock over the Marathon Gate
#   tools/montjuic/arms.png    the round arms of Barcelona under the clock
#   tools/montjuic/relief.png  the stone frieze over the arch, outside
#   python3 tools/montjuic_assets.py
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'montjuic')
FONTS = os.path.join(HERE, 'fonts')
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(1929)

# the cloth's colours, read off the photo of the north curve in the sun
CORAL = (226, 98, 96)
VIOLET = (138, 110, 168)
GOLD = (234, 197, 120)
INK = (50, 46, 78)
WHITE = (241, 238, 233)
SEN_Y, SEN_R = (238, 196, 60), (214, 52, 52)


LOGO = Image.open(os.path.join(OUT, 'barcalogo.png')).convert('RGBA')
LOGO = LOGO.crop(LOGO.getchannel('A').getbbox())


def crest(size, **_):
    # the club's own crest (img/barcalogo.png), upright, `size` px wide
    return LOGO.resize((size, round(size * LOGO.height / LOGO.width)), Image.LANCZOS)


# the blue swathes over the red, traced from the photo of the curve (img/1.png of
# 3 Dec 2026, the ground made flat with its camera): metres, X across as seen from
# the stand, D from the edge at the pitch
SWATHES = [
    [(-40, 0), (-34, 2.3), (-31, 4.2), (-27, 8.5), (-23, 12), (-19.4, 12.4), (-22, 14), (-24.5, 14.3), (-27, 13.5), (-29.5, 11), (-34, 6)],
    [(-31, -1), (-25.6, -1), (-24, 2.5), (-21, 5.5), (-18, 8), (-14.5, 9), (-15.2, 10.2), (-12, 12.5), (-8, 15.5), (-5, 18.3), (-2, 20.5), (0, 21.5), (3, 22.2), (6.8, 21.4), (4, 24),
     (1.5, 25.2), (-2, 25), (-6, 23.5), (-9, 20.5), (-12, 17.5), (-15, 15), (-18.5, 12.5), (-18, 11), (-20.5, 9.5), (-24, 7), (-27, 3.5), (-31, 0)],
    [(-12.1, 1), (-9.5, 3), (-5, 7), (0, 11), (6.5, 15.5), (9, 16.6), (12, 16), (13.8, 15), (16, 16.2), (20.5, 21), (17, 25), (15, 23), (13, 20.5), (10.6, 17.8), (8.5, 19), (6, 19.3), (0, 17), (-6, 12), (-9, 9.5), (-12.2, 6.5)],
    [(-7.5, -1), (-.5, -1), (4, 3), (8, 6), (11.5, 8.5), (14, 10.2), (17, 10.7), (19.5, 8.8), (20.5, 9.2), (23.5, 12), (28, 16), (24.5, 18), (20, 14.5), (17, 12.2), (16, 12), (15, 13), (12.5, 13.5), (10, 13), (7, 11), (4.5, 8.5), (1, 6), (-3, 3)],
    [(14, -1), (21, -1), (25, 1.5), (28, 4.3), (36, 8.5), (33, 13.5), (29.5, 10.7), (26, 8.2), (22.7, 5.3), (22.8, 4), (20, 2.8)],
]


def cloth():
    # the cloth in a curve, flat: u across the curve (71 m, from one side to the
    # other as seen from the stand), v from the edge at the pitch (top) to the
    # far end of the curve (bottom, 25.7 m). The crest stands in the middle with
    # its top towards the stand, as on the photos (it reads from the pitch).
    CW, CH = 71.0, 25.7
    PXM = 30
    W, H = int(CW * PXM), int(CH * PXM)
    y, x = np.mgrid[0:H, 0:W].astype('f')
    X, Y = x / PXM - CW / 2, y / PXM                  # metres: X across, Y from the pitch edge
    # dark blue swathes over red
    m = Image.new('L', (W, H), 0)
    for poly in SWATHES:
        ImageDraw.Draw(m).polygon([((px + CW / 2) * PXM, py * PXM) for px, py in poly], fill=255)
    m = np.asarray(m.filter(ImageFilter.GaussianBlur(PXM * 0.28)), 'f') / 255.0          # the corners a little round
    m = np.clip((m - 0.5) * 9 + 0.5, 0, 1)[..., None]
    base = np.array((176, 26, 48), 'f') * (1 - m) + np.array((32, 46, 122), 'f') * m
    # the cloth lies loose: soft folds and wrinkles, brighter and darker
    def noise(cy, cx):
        g = rng.normal(0, 1, (H // cy + 3, W // cx + 3)).astype('f')
        yy, xx = np.arange(H, dtype='f') / cy, np.arange(W, dtype='f') / cx
        y0, x0 = yy.astype(int), xx.astype(int)
        fy, fx = (yy - y0)[:, None], (xx - x0)[None, :]
        fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
        return (g[y0][:, x0] * (1 - fy) * (1 - fx) + g[y0 + 1][:, x0] * fy * (1 - fx)
                + g[y0][:, x0 + 1] * (1 - fy) * fx + g[y0 + 1][:, x0 + 1] * fy * fx)
    folds = 0.05 * noise(60, 260) + 0.03 * noise(14, 90) + 0.02 * noise(4, 30)
    folds = folds - 0.05 * (np.abs(X % 5.0 - 2.5) < 0.05)                              # the seams of its lengths
    base *= (1 + folds)[..., None]
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert('RGBA')
    # the crest: 15.4 m wide (the photo), upside down on the image (its top towards the stand)
    cw = int(15.4 * PXM)
    c = crest(cw).rotate(180)
    cx, cy = W // 2, int(12.9 * PXM)
    shade = Image.fromarray(np.clip(255 * (1 + folds[cy - c.height // 2:cy - c.height // 2 + c.height, cx - cw // 2:cx - cw // 2 + cw]), 0, 255).astype(np.uint8))
    cr = np.asarray(c, 'f')
    cr[..., :3] *= (np.asarray(shade, 'f') / 255.0)[..., None]
    c = Image.fromarray(np.clip(cr, 0, 255).astype(np.uint8))
    im.alpha_composite(c, (cx - cw // 2, cy - c.height // 2))
    im.convert('RGB').save(os.path.join(OUT, 'cloth.png'))


def tarp():
    # the covers over the first rows: wide waves of red and blue, the colours
    # of the cloth on the grass (img/1.png); u along the rows (12 m), v up
    # the slope (four rows, 3.2 m). Tiles along u.
    W, H = 768, 192
    y, x = np.mgrid[0:H, 0:W].astype('f')
    u, v = x / W * 12.0, y / H * 3.2
    # broad bands slanting gently across, about two of each colour up a cover (img/1.png)
    s = v * 1.0 + 0.35 * np.sin(u / 12.0 * 2 * np.pi) + 0.12 * np.sin(u / 12.0 * 2 * np.pi * 2 + 1)
    k = np.floor(s / 0.8).astype(int) % 2
    col = np.array([(176, 26, 48), (32, 46, 122)], 'f')[k]        # the cloth's red and blue
    col *= (1 + 0.06 * np.sin(u * 7.0 + v * 3.0))[..., None]
    Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'tarp.png'))


def band():
    # the banners on the front of the upper tier: red, FC BARCELONA in white
    # with the crest before it, MÉS QUE UN CLUB in yellow; 48 m of band
    # (1.4 m high) in one picture, tiling along the ring
    PXM = 64
    W, H = 48 * PXM, int(1.4 * PXM)
    im = Image.new('RGB', (W, H), (196, 18, 48))
    d = ImageDraw.Draw(im)
    big = ImageFont.truetype(os.path.join(FONTS, 'BarlowCondensed-ExtraBold.ttf'), int(H * 0.62))
    ic = crest(int(H * 0.68), red=(178, 24, 52), blue=(30, 52, 140), gold=(236, 190, 40), ink=(20, 30, 70), cross=(200, 30, 40))
    for k in range(4):
        x0 = k * 12 * PXM
        d.line([(x0, 0), (x0, H)], fill=(120, 10, 30), width=4)    # the seam between two banners
        if k % 2 == 0:
            tw = d.textlength('FC BARCELONA', font=big)
            tx = x0 + 6 * PXM - tw / 2 + H * 0.45
            im.paste(ic, (int(tx - H * 0.9), int(H * 0.13)), ic)
            d.text((tx, H / 2), 'FC BARCELONA', font=big, fill=(250, 250, 250), anchor='lm')
        else:
            d.text((x0 + 6 * PXM, H / 2), 'MÉS QUE UN CLUB', font=big, fill=(246, 206, 40), anchor='mm')
    im.save(os.path.join(OUT, 'band.png'))


def clock():
    # the clock over the Marathon Gate: a white face, black figures 1 to 12,
    # the minutes marked round the edge, two black hands (half past two)
    S = 512
    im = Image.new('RGB', (S, S), (225, 214, 192))
    d = ImageDraw.Draw(im)
    c, r = S / 2, S / 2 - 6
    d.ellipse((c - r, c - r, c + r, c + r), fill=(46, 40, 36))
    r2 = r - 14
    d.ellipse((c - r2, c - r2, c + r2, c + r2), fill=(246, 244, 238))
    for m in range(60):
        a = math.radians(m * 6 - 90)
        l = 22 if m % 5 == 0 else 10
        d.line([(c + (r2 - 6) * math.cos(a), c + (r2 - 6) * math.sin(a)), (c + (r2 - 6 - l) * math.cos(a), c + (r2 - 6 - l) * math.sin(a))],
               fill=(30, 30, 30), width=6 if m % 5 == 0 else 3)
    f = ImageFont.truetype(os.path.join(FONTS, 'BarlowCondensed-ExtraBold.ttf'), 62)
    for h in range(1, 13):
        a = math.radians(h * 30 - 90)
        d.text((c + (r2 - 66) * math.cos(a), c + (r2 - 66) * math.sin(a)), str(h), font=f, fill=(24, 24, 24), anchor='mm')
    def hand(ang, length, width):
        a = math.radians(ang - 90)
        d.line([(c - 0.15 * length * math.cos(a), c - 0.15 * length * math.sin(a)), (c + length * math.cos(a), c + length * math.sin(a))], fill=(16, 16, 16), width=width)
    hand(2.5 * 30, r2 * 0.52, 16)
    hand(30 * 6, r2 * 0.80, 10)
    d.ellipse((c - 12, c - 12, c + 12, c + 12), fill=(16, 16, 16))
    im.save(os.path.join(OUT, 'clock.png'))


def arms():
    # the arms of Barcelona in a round stone frame, under the clock: the cross
    # of Sant Jordi in the first and fourth quarters, the four bars in the
    # second and third, on a lozenge; the frame dark red as on the photo
    S = 256
    im = Image.new('RGB', (S, S), (214, 200, 176))
    d = ImageDraw.Draw(im)
    c = S / 2
    d.ellipse((6, 6, S - 6, S - 6), fill=(120, 34, 38))
    d.ellipse((26, 26, S - 26, S - 26), fill=(236, 230, 220))
    L = 78
    q = [(c, c - L), (c + L, c), (c, c + L), (c - L, c)]
    d.polygon(q, fill=(240, 240, 236))
    for (sx, sy, kind) in ((-1, -1, 'cross'), (1, -1, 'bars'), (-1, 1, 'bars'), (1, 1, 'cross')):
        cx, cy = c + sx * L / 2, c + sy * L / 2
        tri = [(c, c), (c + sx * L, c), (c, c + sy * L)]
        m = Image.new('L', (S, S), 0)
        ImageDraw.Draw(m).polygon(tri, fill=255)
        layer = Image.new('RGB', (S, S), (240, 240, 236) if kind == 'cross' else SEN_Y)
        ld = ImageDraw.Draw(layer)
        if kind == 'cross':
            ld.rectangle((cx - 8, cy - 40, cx + 8, cy + 40), fill=(200, 30, 40))
            ld.rectangle((cx - 40, cy - 8, cx + 40, cy + 8), fill=(200, 30, 40))
        else:
            for k in range(9):
                if k % 2:
                    ld.rectangle((c - L + 2 * L * k / 9, 0, c - L + 2 * L * (k + 1) / 9, S), fill=SEN_R)
        im.paste(layer, (0, 0), m)
    d.polygon(q, outline=(120, 34, 38), width=4)
    im.save(os.path.join(OUT, 'arms.png'))


def relief():
    # the frieze over the arch on the outside: athletes carved in the stone,
    # lighter on top where the sun catches them, a shadow under each
    W, H = 1024, 256
    a = np.full((H, W), 0.80, 'f')
    im = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(im)
    x = 20
    while x < W - 40:
        w = rng.integers(40, 70)
        h0 = rng.integers(150, 215)
        d.ellipse((x + w * 0.3, H - h0 - 30, x + w * 0.3 + 26, H - h0 - 4), fill=255)                       # head
        d.polygon([(x + w * 0.2, H - h0), (x + w * 0.8, H - h0 + 8), (x + w, H - 30), (x + w * 0.65, H - 22),
                   (x + w * 0.5, H - h0 * 0.45), (x + w * 0.3, H - 22), (x, H - 30)], fill=255)                # body and legs
        d.line([(x + w * 0.4, H - h0 + 14), (x + w * 1.1, H - h0 - 30 + rng.integers(0, 40))], fill=255, width=12)   # an arm
        x += w + rng.integers(4, 18)
    m = np.asarray(im.filter(ImageFilter.GaussianBlur(2)), 'f') / 255.0
    lit = np.roll(m, 3, axis=0)
    a = a + 0.05 * m - 0.07 * np.clip(lit - m, 0, 1) + 0.03 * rng.normal(0, 1, (H, W)).astype('f')
    rgb = np.clip(a[..., None] * np.array((236, 222, 196), 'f'), 0, 255).astype(np.uint8)
    Image.fromarray(rgb).save(os.path.join(OUT, 'relief.png'))


cloth()
tarp()
band()
clock()
arms()
relief()
crest(512).save(os.path.join(OUT, 'crest.png'))
print('written to', OUT)
