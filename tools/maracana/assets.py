# The Maracanã's own pictures, after tools/ground_assets.py maracana (which makes the LED ribbon, the
# boards, the glass and the ground from tools/maracana/look.json):
#   skin.png   the listed outside of 1950 between its columns: the open galleries behind their concrete parapets
#   pv.png     the ring of solar panels round the roof
#   python3 tools/maracana/assets.py
import os
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
rng = np.random.default_rng(1950)
save = lambda im, name: im.save(os.path.join(HERE, name))


def skin():
    # 16 x 16 m: four galleries of 4 m, each a pale parapet under a dark opening
    S = 256
    a = np.zeros((S, S, 3), 'f'); y, x = np.mgrid[0:S, 0:S]
    a[:] = (34, 37, 42)
    fy = (S - 1 - y) % 64                                            # from each floor's foot up
    a[fy < 22] = (206, 204, 196); a[(fy >= 22) & (fy < 25)] = (150, 148, 142)
    a[(fy > 60)] = (176, 174, 168)                                   # the slab's edge over the opening
    a[(fy >= 25) & (fy <= 60) & ((x % 64) < 5)] = (120, 118, 112)    # a post in the opening now and then
    a *= 1 + .025 * rng.normal(0, 1, (S, S, 1))
    save(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), 'skin.png')


def pv():
    S = 128
    a = np.zeros((S, S, 3), 'f'); y, x = np.mgrid[0:S, 0:S]
    a[:] = (36, 48, 78)
    a[(x % 32) < 2] = (150, 152, 156); a[(y % 16) < 1] = (90, 96, 110)
    a *= 1 + .04 * rng.normal(0, 1, (S, S, 1))
    save(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), 'pv.png')


skin(); pv()
print('written to', HERE)
