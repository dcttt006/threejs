# Tottenham Hotspur Stadium's own pictures, after tools/ground_assets.py spurs (the ribbons, the boards,
# the boxes' glass, the roof from under it and the ground from tools/spurs/look.json):
#   skin.png    the outside: metal panels in four greys, upright, as on the photos
#   atrium.png  the glass wall of the south end, white frames and the slanting steel behind it
#   python3 tools/spurs/assets.py
import os
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(2019)
save = lambda im, name: im.save(os.path.join(HERE, name))


def skin():
    # 16 x 8 m a tile: panels of 1 m wide, 2 to 4 m high, in four tones
    W, H = 512, 256
    a = np.zeros((H, W, 3), 'f'); tones = [(214, 214, 212), (176, 178, 180), (128, 130, 134), (92, 94, 100)]
    for cx in range(16):
        y = 0
        while y < H:
            h = int(rng.choice((64, 96, 128))); t = tones[int(rng.choice(4, p=(.34, .30, .22, .14)))]
            a[y:y + h, cx * 32:(cx + 1) * 32] = t; y += h
    yy, xx = np.mgrid[0:H, 0:W]
    a[(xx % 32) < 1] *= .8
    a *= 1 + .02 * rng.normal(0, 1, (H, W, 1))
    save(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), 'skin.png')


def atrium():
    W, H = 512, 256
    im = Image.new('RGB', (W, H), (92, 132, 140)); d = ImageDraw.Draw(im)
    for k in range(-4, 9): d.line([(k * 64, H), (k * 64 + 190, 0)], fill=(196, 208, 208), width=5)       # the slanting steel behind the glass
    for x in range(0, W, 64): d.line([(x, 0), (x, H)], fill=(226, 230, 230), width=2)
    for y in range(0, H, 64): d.line([(0, y), (W, y)], fill=(226, 230, 230), width=2)
    a = np.asarray(im).astype('f'); yy = np.arange(H)[:, None, None]
    a *= .86 + .22 * (1 - yy / H)
    save(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), 'atrium.png')


skin(); atrium()
print('written to', HERE)
