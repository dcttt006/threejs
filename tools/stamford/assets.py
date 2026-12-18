# Stamford Bridge's own pictures, after tools/ground_assets.py stamford (which makes the blue ribbon,
# the boards, the glass and the ground from tools/stamford/look.json):
#   truss.png    the West Stand's roof from under it: the clear sheets, the blue steel, the white beams with their round holes
#   truss2.png   the roofs of both ends from under them: cream sheeting on blue beams with round holes
#   skin.png     the West Stand's outside: buff stone with bands of blue glass
#   fascia2.png  the supporters' clubs' flags along the tiers' fronts
#   sign.png     CHELSEA FOOTBALL CLUB in white on blue, for the walls beside the stands
#   python3 tools/stamford/assets.py
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
COND = os.path.join(os.path.dirname(HERE), 'fonts', 'BarlowCondensed-ExtraBold.ttf')
BOLD = os.path.join(os.path.dirname(HERE), 'fonts', 'Montserrat-ExtraBold.ttf')
rng = np.random.default_rng(1905)
save = lambda im, name: im.save(os.path.join(HERE, name))


def truss():
    S = 256
    a = np.zeros((S, S, 3), 'f'); a[:] = (196, 222, 226)
    y, x = np.mgrid[0:S, 0:S]
    a *= (1 + .035 * np.sin(x * 2 * np.pi / 8))[..., None]            # the sheets' ribs
    a[(y % 64) < 3] = (232, 236, 236)                                 # the purlins
    beam = (x % 128) < 12                                             # the white beams, a round hole every 16 px
    a[beam] = (238, 240, 240)
    hole = beam & (np.hypot((x % 128) - 6, (y % 16) - 8) < 3.6)
    a[hole] = (150, 196, 206)
    a[((x % 128) > 60) & ((x % 128) < 66)] = (34, 66, 150)            # the blue steel between them
    d = np.abs(((x % 128) - 2 * (y % 64))) < 2.5
    a[d & ~beam] = (44, 78, 160)
    save(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), 'truss.png')


def truss2():
    S = 256
    a = np.zeros((S, S, 3), 'f'); a[:] = (196, 180, 150)
    y, x = np.mgrid[0:S, 0:S]
    a *= (1 + .06 * np.sin(y * 2 * np.pi / 6))[..., None]             # corrugated sheeting
    a[(y % 128) < 4] = (120, 110, 96)
    beam = (x % 128) < 14
    a[beam] = (30, 58, 136)
    a[beam & (np.hypot((x % 128) - 7, (y % 20) - 10) < 4.2)] = (176, 162, 136)
    save(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), 'truss2.png')


def skin():
    # 12 x 12 m a tile: two storeys of blue glass between bands of buff stone, a pier every 6 m
    S = 256
    a = np.zeros((S, S, 3), 'f'); a[:] = (204, 192, 162)
    y, x = np.mgrid[0:S, 0:S]
    win = ((y % 128) > 34) & ((y % 128) < 104) & ((x % 128) > 14)
    a[win] = (64, 96, 158)
    a[win & ((x % 32) < 2)] = (214, 220, 226)
    a[win & ((y % 128) > 66) & ((y % 128) < 70)] = (214, 220, 226)
    a[(y % 128) < 4] = (170, 158, 132)
    a *= 1 + .03 * rng.normal(0, 1, (S, S, 1))
    save(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), 'skin.png')


def fascia2():
    names = ['CHELSEA SUPPORTERS CLUB', 'YORK BLUES', 'CORNISH BLUES', 'ADELAIDE CHELSEA', 'VANCOUVER', 'SOUTH WEST', 'BELFAST', 'MALTA', 'HASTINGS', 'DORSET BLUES', 'CHELSEA SCOTLAND', 'CORK']
    cols = [((246, 246, 242), (18, 44, 150)), ((18, 44, 150), (248, 248, 244)), ((236, 196, 40), (18, 44, 150)), ((18, 44, 150), (248, 248, 244)), ((246, 246, 242), (190, 30, 40)), ((18, 44, 150), (236, 196, 40))]
    W, H = 3072, 64
    im = Image.new('RGB', (W, H), (14, 34, 120)); d = ImageDraw.Draw(im); x = 6; k = 0
    while x < W - 40:
        t = names[k % len(names)]; bg, ink = cols[k % len(cols)]; f = ImageFont.truetype(COND, 34)
        w = int(d.textlength(t, font=f)) + 28
        if x + w > W - 6: break
        d.rectangle([x, 8, x + w, H - 8], fill=bg); d.text((x + w / 2, H / 2 - 2), t, font=f, fill=ink, anchor='mm')
        x += w + 10; k += 1
    save(im, 'fascia2.png')


def sign():
    W, H = 1024, 256
    im = Image.new('RGB', (W, H), (20, 50, 156)); d = ImageDraw.Draw(im)
    f = ImageFont.truetype(BOLD, 96)
    d.text((W / 2, H / 2 - 30), 'CHELSEA', font=f, fill=(250, 250, 246), anchor='mm')
    d.text((W / 2, H / 2 + 62), 'FOOTBALL CLUB', font=ImageFont.truetype(BOLD, 64), fill=(250, 250, 246), anchor='mm')
    save(im, 'sign.png')


truss(); truss2(); skin(); fascia2(); sign()
print('written to', HERE)
