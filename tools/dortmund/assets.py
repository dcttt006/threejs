# Signal Iduna Park's own pictures, after tools/ground_assets.py dortmund (the ribbons, the boards, the
# boxes' glass, the roof from under it and the ground from tools/dortmund/look.json):
#   wand.png   the yellow band along the south roof's edge: GELBE WAND - SÜDTRIBÜNE DORTMUND (photos)
#   solar.png  the fields of solar panels on the roofs (the aerial picture)
#   logo.png   the north roof: the field of panels with the club's ring and letters left open in it
#   python3 tools/dortmund/assets.py
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(os.path.dirname(HERE), 'fonts')
COND = os.path.join(FONTS, 'BarlowCondensed-ExtraBold.ttf'); BOLD = os.path.join(FONTS, 'Montserrat-ExtraBold.ttf')
save = lambda im, name: im.save(os.path.join(HERE, name))
PANEL, GAP = (26, 32, 50), (206, 208, 206)


def wand():
    W, H = 2048, 64
    im = Image.new('RGB', (W, H), (253, 225, 0)); d = ImageDraw.Draw(im); f = ImageFont.truetype(COND, 50)
    for text, cx in (('GELBE WAND', W * .25), ('SÜDTRIBÜNE DORTMUND', W * .70)):
        b = d.textbbox((0, 0), text, font=f); d.text((cx - (b[2] - b[0]) / 2 - b[0], (H - (b[3] - b[1])) / 2 - b[1]), text, font=f, fill=(14, 14, 14))
    d.rectangle([0, 0, W, 3], fill=(14, 14, 14)); d.rectangle([0, H - 4, W, H], fill=(14, 14, 14))
    save(im, 'wand.png')


def field(W, H, cw, ch):
    # groups of panels, a pale gap between them
    a = np.zeros((H, W, 3), 'f'); a[:] = PANEL
    yy, xx = np.mgrid[0:H, 0:W]
    a[((xx % 8) < 1) | ((yy % 8) < 1)] *= 1.25
    a[((xx % cw) < 3) | ((yy % ch) < 3)] = GAP
    return a


def solar():
    save(Image.fromarray(np.clip(field(256, 256, 64, 64), 0, 255).astype(np.uint8)), 'solar.png')


def logo():
    # 1024 x 512: 100 x 50 m of roof, its foot (the pitch's side) at the bottom
    W, H = 1024, 512
    im = Image.fromarray(np.clip(field(W, H, 64, 64), 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    cx, cy, R = W // 2, H // 2, 246
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=GAP); d.ellipse([cx - R + 26, cy - R + 26, cx + R - 26, cy + R - 26], fill=PANEL)
    f1 = ImageFont.truetype(BOLD, 138); f2 = ImageFont.truetype(BOLD, 96)
    for text, f, y in (('BVB', f1, cy - 48), ('09', f2, cy + 104)):
        b = d.textbbox((0, 0), text, font=f); d.text((cx - (b[2] - b[0]) / 2 - b[0], y - (b[3] - b[1]) / 2 - b[1]), text, font=f, fill=GAP)
    a = np.asarray(im).astype('f'); yy, xx = np.mgrid[0:H, 0:W]
    a[((xx % 64) < 3) | ((yy % 64) < 3)] = GAP                      # the gaps run on through the letters, as on the roof
    save(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), 'logo.png')


wand(); solar(); logo()
print('written to', HERE)
