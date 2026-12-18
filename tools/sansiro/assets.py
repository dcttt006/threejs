# San Siro's own pictures, after tools/ground_assets.py sansiro (the tiers' fronts, the boards, the glass
# and the ground from tools/sansiro/look.json):
#   skin.png     the outside of the second ring: the ramps of 1955, sloping bands of concrete one over the other
#   tower.png    a tower of 1990: its ramp winding up, the rows of round openings under the top
#   truss.png    the roof from under it: clear vaulted sheets on a close grid of steel
#   rooftop.png  the roof from over it: the rows of small vaults
#   lattice.png  a red roof girder from the side: chords, posts and diagonals, open between them
#   python3 tools/sansiro/assets.py
import os
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(1990)
save = lambda im, name: im.save(os.path.join(HERE, name))


def skin():
    # 24 x 12 m a tile: two ramps, each rising half the tile's height along its width
    W, H = 512, 256
    y, x = np.mgrid[0:H, 0:W]
    v = ((H - y) + x * (H / 2) / W) % (H / 2)
    a = np.zeros((H, W, 3), 'f'); a[:] = (34, 36, 40)
    a[v < 46] = (196, 192, 182)                                      # the ramp's parapet
    a[(v >= 46) & (v < 52)] = (120, 118, 112)
    a[((x % 128) < 10) & (v >= 46)] = (150, 148, 140)                # the posts behind
    a *= 1 + .03 * rng.normal(0, 1, (H, W, 1))
    save(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), 'skin.png')


def tower():
    # once round the tower (65 m) and from the ground to the top (52 m)
    W, H = 1024, 1024
    y, x = np.mgrid[0:H, 0:W]
    a = np.zeros((H, W, 3), 'f'); a[:] = (188, 184, 174)
    v = ((H - y) + x * 110.0 / W * 1.0) % 110                        # the ramp: a turn every 5.6 m
    low = y > H * .30
    a[low & (v > 58)] = (38, 40, 44)
    a[low & (v > 58) & ((x % 64) < 8)] = (150, 146, 138)
    top = ~low
    for r in range(4):                                               # rows of round openings under the top
        cy = int(H * (.06 + .058 * r))
        hole = (np.hypot(((x + (r % 2) * 20) % 40) - 20, y - cy) < 11)
        a[top & hole] = (40, 42, 46)
    a[(y > H * .285) & (y < H * .30)] = (150, 146, 138)
    a *= 1 + .025 * rng.normal(0, 1, (H, W, 1))
    save(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), 'tower.png')


def truss():
    S = 256
    y, x = np.mgrid[0:S, 0:S]
    a = np.zeros((S, S, 3), 'f'); a[:] = (226, 228, 224)
    a *= (.90 + .10 * np.abs(np.sin(x * np.pi / 32)))[..., None]      # the vaults' round backs
    a[(x % 32) < 2] = (96, 98, 102)
    a[(y % 64) < 4] = (72, 74, 78)                                    # the trusses under them
    a[(np.abs((x % 64) - (y % 64)) < 1.5) | (np.abs((x % 64) + (y % 64) - 64) < 1.5)] = (118, 120, 124)
    save(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), 'truss.png')


def rooftop():
    S = 128
    y, x = np.mgrid[0:S, 0:S]
    a = np.zeros((S, S, 3), 'f'); a[:] = (206, 204, 198)
    a *= (.78 + .22 * np.abs(np.sin(x * np.pi / 32)))[..., None]
    a[(y % 64) < 2] = (150, 148, 142)
    save(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), 'rooftop.png')


def lattice():
    S = 256
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); red = (186, 40, 44, 255)
    d.rectangle([0, 0, S, 26], fill=red); d.rectangle([0, S - 26, S, S], fill=red)
    d.rectangle([0, 0, 12, S], fill=red); d.rectangle([S - 12, 0, S, S], fill=red)
    d.line([(6, S - 14), (S - 6, 14)], fill=red, width=20)
    save(im, 'lattice.png')


skin(); tower(); truss(); rooftop(); lattice()
print('written to', HERE)
