# The Monumental's own pictures (River Plate, Buenos Aires), after tools/ground_assets.py river (which makes
# the LED ring, the boards, the glass, the canopies' steel and the ground from tools/river/look.json):
#   skin.png     the outside since 2024: dark glass between a white, a red and a white band of plates
#   ribs.png     the upper tier from outside: its concrete steps from under, a rib every bay
#   sign.png     Mâs Monumental, the board on the middle tower of the Sívori end
#   river.png, plate.png   RIVER PLATE in the seats of the San Martín's middle tier, as masks
#   n1901.png    1901 on the terrace of the Sívori end, as a mask
#   carp.png     the monogram on the terrace of the Centenario end, from the crest (crest_src.png, Commons), as a mask
#   barrier.png  a crush barrier of the terraces
#   python3 tools/river/assets.py
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
BOLD = os.path.join(os.path.dirname(HERE), 'fonts', 'Montserrat-ExtraBold.ttf')
COND = os.path.join(os.path.dirname(HERE), 'fonts', 'BarlowCondensed-ExtraBold.ttf')
rng = np.random.default_rng(1901)
save = lambda im, name: im.save(os.path.join(HERE, name))


def skin():
    # 16 x 16 m: from the top a white band, glass, the red band, glass, a white band, glass, the concrete foot
    S = 256
    a = np.zeros((S, S, 3), 'f'); y, x = np.mgrid[0:S, 0:S]
    a[:] = (30, 34, 44)
    a[(x % 32) < 2] = (58, 62, 72)                                   # the mullions
    a[(y % 28) < 1] = (50, 54, 64)
    for y0, y1, c in ((0, 22, (236, 236, 232)), (78, 98, (206, 18, 34)), (154, 176, (236, 236, 232)), (232, 256, (150, 148, 142))):
        a[y0:y1] = c
    a[232:256][:, (np.arange(S) % 64) < 34] = (44, 46, 52)          # the doors in the foot
    a *= 1 + .02 * rng.normal(0, 1, (S, S, 1))
    save(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), 'skin.png')


def ribs():
    S = 256
    a = np.zeros((S, S, 3), 'f'); y, x = np.mgrid[0:S, 0:S]
    a[:] = (128, 126, 120)
    a *= (0.78 + 0.22 * ((y % 16) / 16.0))[..., None]                # the steps from under, each darker towards its back
    a[(y % 16) < 2] = (70, 69, 66)
    rib = (x % 128) < 22
    a[rib] = (176, 174, 168); a[(x % 128) == 22] = (60, 60, 58); a[(x % 128) == 0] = (60, 60, 58)
    a *= 1 + .03 * rng.normal(0, 1, (S, S, 1))
    save(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), 'ribs.png')


def sign():
    W, H = 1024, 384
    im = Image.new('RGB', (W, H), (26, 30, 40)); d = ImageDraw.Draw(im)
    f1, f2 = ImageFont.truetype(BOLD, 150), ImageFont.truetype(COND, 92)
    d.text((70, H / 2 - 8), 'Mâs', font=f1, fill=(246, 246, 242), anchor='lm')
    w1 = d.textlength('Mâs', font=f1)
    d.arc([70 + w1 + 36, H / 2 - 92, 70 + w1 + 36 + 470, H / 2 + 60], 196, 344, fill=(246, 246, 242), width=9)
    d.text((70 + w1 + 44, H / 2 + 34), 'MONUMENTAL', font=f2, fill=(246, 246, 242), anchor='lm')
    save(im, 'sign.png')


def word(name, text, font, size, W, H, shear=0.0):
    big = Image.new('L', (W * 3, H * 3), 0); d = ImageDraw.Draw(big)
    d.text((W * 1.5, H * 1.5), text, font=ImageFont.truetype(font, size), fill=255, anchor='mm')
    if shear: big = big.transform(big.size, Image.AFFINE, (1, shear, -shear * H * 1.5, 0, 1, 0), Image.BICUBIC)
    save(big.crop(big.getbbox()).resize((W, H), Image.LANCZOS), name)


def carp():
    # the monogram alone: the crest's black inside its ring of white (the shield's own outline lies further out)
    c = np.asarray(Image.open(os.path.join(HERE, 'crest_src.png')).convert('RGBA')).astype(int)
    h, w = c.shape[:2]; y, x = np.mgrid[0:h, 0:w]
    black = (c[..., :3].max(-1) < 90) & (c[..., 3] > 128) & (np.hypot(x - 250, y - 290) < 168)
    ys, xs = np.nonzero(black); r = max(xs.max() - xs.min(), ys.max() - ys.min()) // 2 + 2
    cx, cy = (xs.max() + xs.min()) // 2, (ys.max() + ys.min()) // 2
    m = Image.fromarray((black * 255).astype(np.uint8)).crop((cx - r, cy - r, cx + r, cy + r)).resize((256, 256), Image.LANCZOS)
    save(m, 'carp.png')


def barrier():
    W, H = 64, 32
    a = np.zeros((H, W, 4), np.uint8); a[..., :3] = (150, 152, 156)
    a[2:6, :, 3] = 255; a[2:, 6:9, 3] = 255; a[2:, W - 9:W - 6, 3] = 255
    save(Image.fromarray(a, 'RGBA'), 'barrier.png')


skin(); ribs(); sign(); carp(); barrier()
word('river.png', 'RIVER', BOLD, 300, 768, 128)
word('plate.png', 'PLATE', BOLD, 300, 768, 128)
word('n1901.png', '1901', BOLD, 300, 768, 256, shear=.20)
print('written to', HERE)
