# The Allianz Arena's own pictures, after tools/ground_assets.py allianz (which makes the blue ribbon,
# the boards, the glass and the ground from tools/allianz/look.json):
#   skin.png     the outside: the white foil cushions in their diamonds (the photos)
#   truss.png    the roof from under it: the dark cloth, the light lines of its steel
#   fascia2.png  the red band along the boxes: FC BAYERN MÜNCHEN and the crest in white
#   sign.png     Allianz Arena in blue, for the outside
#   bayern.png, munchen.png, fc.png, mia.png   the words in the seats, as masks (the photos of 2023)
#   crest.png    the club's crest (media/hud/bayern.png), for the seats of the north end
#   python3 tools/allianz/assets.py
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
BOLD = os.path.join(os.path.dirname(HERE), 'fonts', 'Montserrat-ExtraBold.ttf')
COND = os.path.join(os.path.dirname(HERE), 'fonts', 'BarlowCondensed-ExtraBold.ttf')
BRUSH = '/System/Library/Fonts/Supplemental/Brush Script.ttf'
rng = np.random.default_rng(2005)
save = lambda im, name: im.save(os.path.join(HERE, name))


def skin():
    # one diamond per tile, 16 x 4.4 m: the seams along both diagonals, each cushion lighter where it
    # bulges towards the sky and a little darker under its belly
    W, H = 512, 256
    y, x = np.mgrid[0:H, 0:W]; u, v = (x + .5) / W, (y + .5) / H
    a, b = (u + v) % 1.0, (u - v) % 1.0
    da, db = np.minimum(a, 1 - a), np.minimum(b, 1 - b)             # distance to the seams, 0..0.5
    edge = np.minimum(da, db)
    bulge = np.clip(edge / .5, 0, 1) ** .6
    belly = ((a + (1 - b)) % 1.0)                                    # runs down each cushion
    lum = 0.74 + 0.20 * bulge - 0.10 * (belly - .5) * bulge
    img = np.stack([lum * 0.97, lum * 0.985, lum], -1)
    seam = np.clip(1 - edge / .022, 0, 1)[..., None]
    img = img * (1 - seam) + np.array((0.50, 0.52, 0.55)) * seam
    img *= 1 + .012 * rng.normal(0, 1, (H, W, 1))
    save(Image.fromarray(np.clip(img * 255, 0, 255).astype(np.uint8)), 'skin.png')


def truss():
    S = 256
    a = np.zeros((S, S, 3), 'f'); a[:] = (146, 138, 128)
    y, x = np.mgrid[0:S, 0:S]
    a *= (1 + .05 * np.sin(y * 2 * np.pi / 16))[..., None]           # the cloth's folds
    a[(x % 64) < 3] = (214, 210, 202)                                # the light lines along the steel
    a[(y % 128) < 2] = (186, 182, 174)
    a[((x % 64) > 28) & ((x % 64) < 31) & ((y % 32) < 20)] = (96, 90, 84)
    save(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), 'truss.png')


def fascia2():
    W, H, cell = 3072, 64, 512
    im = Image.new('RGB', (W, H), (206, 14, 42)); d = ImageDraw.Draw(im)
    crest = Image.open(os.path.join(ROOT, 'media', 'hud', 'bayern.png')).convert('RGBA').resize((46, 46), Image.LANCZOS)
    f = ImageFont.truetype(COND, 40)
    for k in range(W // cell):
        x0 = k * cell
        im.paste(crest, (x0 + 60, 9), crest)
        d.text((x0 + 124, H / 2 - 2), 'FC BAYERN MÜNCHEN', font=f, fill=(248, 246, 242), anchor='lm')
    save(im, 'fascia2.png')


def sign():
    W, H = 2048, 256
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(BOLD, 190)
    d.text((W / 2, H / 2 - 6), 'Allianz Arena', font=f, fill=(0, 56, 132, 255), anchor='mm')
    save(im, 'sign.png')


def word(name, text, font, size, W, H, shear=0.0, stroke=0):
    # a word as a mask: white where the seats take the word's colour
    big = Image.new('L', (W * 2, H * 2), 0); d = ImageDraw.Draw(big)
    f = ImageFont.truetype(font, size)
    d.text((W, H), text, font=f, fill=255, anchor='mm', stroke_width=stroke, stroke_fill=255)
    if shear: big = big.transform(big.size, Image.AFFINE, (1, shear, -shear * H, 0, 1, 0), Image.BICUBIC)
    box = big.getbbox(); im = big.crop(box).resize((W, H), Image.LANCZOS)
    save(im, name)


def crest():
    im = Image.open(os.path.join(ROOT, 'media', 'hud', 'bayern.png')).convert('RGBA').resize((256, 256), Image.LANCZOS)
    save(im, 'crest.png')


skin(); truss(); fascia2(); sign(); crest()
word('bayern.png', 'BAYERN', BOLD, 300, 1024, 128, shear=.22)
word('munchen.png', 'MÜNCHEN', BOLD, 300, 1024, 128, shear=.22)
word('fc.png', 'FC', BOLD, 300, 256, 128, shear=.22)
word('mia.png', 'Mia san mia', BRUSH, 300, 1024, 160, stroke=6)
print('written to', HERE)
