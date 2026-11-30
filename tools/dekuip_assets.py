# Makes the pictures tools/dekuip_build.py needs for De Kuip (Stadion Feijenoord):
#   tools/dekuip/band_upper_E.png ..  the band on the front of the second ring, a
#                                 picture a side: red panels with Feyenoord's
#                                 words, white-red hatches, as on the photos
#   tools/dekuip/band_lower_E.png ..  the band on the wall in the first ring, the
#                                 tribune names behind the goals
#   tools/dekuip/boards.png       the LED boards round the pitch
#   tools/dekuip/letters.png      "stadion feyenoord" in the rounded letters
#                                 that stand on the plaza (white on alpha)
#   tools/dekuip/ground.png       the ground round the stadium from OpenStreetMap
#   python3 tools/dekuip_assets.py
#
# The words are those on the photos of 2019-2022 (Commons, Category:Interior of
# Feijenoord Stadion): club slogans and honours, no sponsors.
import os, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'dekuip')
FONTS = os.path.join(HERE, 'fonts')
os.makedirs(OUT, exist_ok=True)
RED, WHITE, BLACK = (206, 20, 30), (246, 244, 240), (16, 16, 18)
font = lambda name, h: ImageFont.truetype(os.path.join(FONTS, name), int(h))


def band(name, words, length, hatch_every=None):
    # 40 px a metre, 1.2 m high; each slogan on its own red panel, a white-red
    # hatch between panels, a small round club badge (white ring) before each
    W_, H_ = int(length * 40), 48
    im = Image.new('RGB', (W_, H_), RED)
    d = ImageDraw.Draw(im)
    f = font('BarlowCondensed-ExtraBold.ttf', 36)
    n = len(words)
    for k, txt in enumerate(words):
        x0, x1 = W_ * k / n, W_ * (k + 1) / n
        # the hatch at the panel's start
        for j in range(5):
            xa = x0 + j * 9
            d.polygon([(xa, H_), (xa + 9, 0), (xa + 14, 0), (xa + 5, H_)], fill=WHITE)
        cx = x0 + 64
        d.ellipse([cx - 15, H_ / 2 - 15, cx + 15, H_ / 2 + 15], outline=WHITE, width=4)
        d.rectangle([cx - 6, H_ / 2 - 6, cx + 6, H_ / 2 + 6], fill=WHITE)
        d.text(((x0 + 90 + x1) / 2, H_ / 2 + 1), txt, font=f, fill=WHITE, anchor='mm')
    d.rectangle([0, 0, W_, 1], fill=(150, 12, 20)); d.rectangle([0, H_ - 2, W_, H_], fill=(150, 12, 20))
    im.save(os.path.join(OUT, name))
    print(name, im.size)


def boards():
    BPX = 128
    big = lambda h: font('BarlowCondensed-ExtraBold.ttf', h)
    kinds = [('FEYENOORD', RED, WHITE), ('DE KUIP', WHITE, RED), ('ROTTERDAM', BLACK, WHITE), ('HET LEGIOEN', RED, WHITE),
             ('SINDS 1908', WHITE, BLACK), ('FEYENOORD', BLACK, RED)]
    sheet = Image.new('RGB', (BPX * 8 * len(kinds), 115), WHITE)
    for k, (txt, bg, fg) in enumerate(kinds):
        w_ = 8 * BPX
        im = Image.new('RGB', (w_, 115), bg)
        d = ImageDraw.Draw(im)
        fo = big(80)
        tw = d.textlength(txt, font=fo)
        if tw > w_ * 0.86:
            fo = big(80 * w_ * 0.86 / tw)
        d.text((w_ / 2, 60), txt, font=fo, fill=fg, anchor='mm')
        d.line([(0, 0), (0, 115)], fill=(10, 10, 12), width=3)
        sheet.paste(im, (k * w_, 0))
    sheet.save(os.path.join(OUT, 'boards.png'))
    print('boards.png', sheet.size)


def letters():
    # "stadion feyenoord" as on the plaza (the photos 2018-2021): rounded
    # lowercase, white, the letters' own width; 4096 x 384, alpha
    W_, H_ = 4096, 384
    im = Image.new('RGBA', (W_, H_), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f = font('Comfortaa-Bold.ttf', 300)
    d.text((W_ / 2, H_ / 2 + 10), 'stadion feyenoord', font=f, fill=(250, 250, 248, 255), anchor='mm')
    im.save(os.path.join(OUT, 'letters.png'))
    print('letters.png', im.size)


def ground():
    # from OpenStreetMap (tools/dekuip/osm.json, metres with the pitch on the
    # axes: x towards the north end, y towards the main stand (west); data ©
    # OpenStreetMap contributors, ODbL): 640 x 640 m, 2048 px, row 0 at y = +320
    G_HALF, G_PX = 320.0, 2048
    osm = json.load(open(os.path.join(OUT, 'osm.json')))
    S = G_PX / (2 * G_HALF)
    T = lambda q: ((q[0] + G_HALF) * S, (G_HALF - q[1]) * S)
    rng = np.random.default_rng(1937)
    noise = rng.normal(0, 1, (G_PX // 8, G_PX // 8, 1))
    base = np.ones((G_PX, G_PX, 3)) * np.array((104, 118, 78))
    base *= 1 + 0.06 * np.kron(noise, np.ones((8, 8, 1)))
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for g in osm['grass'] + osm['park']:
        d.polygon([T(q) for q in g], fill=(88, 118, 58))
    for g in osm['parking']:
        d.polygon([T(q) for q in g], fill=(90, 90, 92))
    for g in osm['squares']:
        d.polygon([T(q) for q in g], fill=(132, 126, 120))                 # the plazas: grey concrete pavers
    for g in osm['water']:
        d.polygon([T(q) for q in g], fill=(62, 78, 82))
    for p in osm['pitches']:
        d.polygon([T(q) for q in p['pts']], fill=(70, 124, 52))
    ROAD_W = {'trunk': 22, 'primary': 15, 'secondary': 13, 'tertiary': 10, 'residential': 7, 'service': 6, 'unclassified': 7,
              'footway': 3.0, 'cycleway': 3.0, 'path': 2.4, 'steps': 3.0, 'pedestrian': 6}
    for r in sorted(osm['roads'], key=lambda r: ROAD_W.get(r['type'], 3)):
        if (r.get('layer') or '0').startswith('-') or r.get('tunnel'):
            continue
        w = ROAD_W.get(r['type'], 3)
        col = (150, 144, 136) if r['type'] in ('footway', 'path', 'steps', 'pedestrian') else (150, 66, 58) if r['type'] == 'cycleway' else (66, 66, 70)
        pts = [T(q) for q in r['pts']]
        d.line(pts, fill=col, width=max(1, int(w * S)), joint='curve')
        for q in pts:
            rr = w * S / 2
            d.ellipse([q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], fill=col)
    for r in osm['rail']:
        if r.get('bridge') or (r.get('layer') or '0') not in ('0', None):
            continue
        d.line([T(q) for q in r['pts']], fill=(96, 86, 78), width=int(4.5 * S))
    d.polygon([T(q) for q in osm['ways']['stadium_outer']], fill=(128, 124, 118))      # the stadium's own paving
    for b in osm['buildings']:
        d.polygon([T(q) for q in b['pts']], fill=(70, 68, 66))
    im = im.filter(ImageFilter.GaussianBlur(0.6))
    im.save(os.path.join(OUT, 'ground.png'))
    print('ground.png', im.size)


# a picture a side, as long as the side's straight and half of each corner
# (dekuip_build.py: the band on the first ring's wall 4.1 m out, the second
# ring's front 12.6 m out; the corners' radius 10 m + that)
quarter = lambda d: math.pi / 2 * (10.0 + d)
LOW = {'E': ['NIETS IS STERKER DAN DAT ENE WOORD', 'VIZIER OP DE TOEKOMST, RESPECT VOOR HET VERLEDEN', 'CLUB VAN IEDEREEN, VOOR IEDEREEN'],
       'N': ['HET VELD IN DE KUIP IS HEILIG', 'GERARD MEIJER TRIBUNE', 'STERKER DOOR STRIJD'],
       'W': ['UIT EIGEN KRACHT VOORTGEBRACHT', 'GEEN WOORDEN MAAR DADEN', 'VOOR IEDEREEN BEREIKBAAR, MIDDEN IN DE SAMENLEVING'],
       'S': ['HET LEGIOEN', 'WILLEM VAN HANEGEM TRIBUNE', 'ADEM IN, ADEM ZUID']}
UP = {'E': ['WINNAAR EUROPACUP I 1970', 'WINNAAR UEFA CUP 1974 EN 2002', 'WINNAAR WERELDBEKER 1970', 'J.P. VAN EESTEREN BOUWDE DIT STADION IN 1937'],
      'N': ['LANDSKAMPIOEN', 'BEKERWINNAAR', 'STERKER DOOR STRIJD', 'CLUB VAN IEDEREEN'],
      'W': ['STADION FEIJENOORD', 'DE KUIP', 'SINDS 1908', 'FEYENOORD ROTTERDAM'],
      'S': ['NIETS IS STERKER DAN DAT ENE WOORD', 'BEKERWINNAAR', 'LANDSKAMPIOEN', 'GEEN WOORDEN MAAR DADEN']}
STRAIGHT = {'E': 112.0, 'W': 112.0, 'N': 74.0, 'S': 74.0}
for side in 'ENWS':
    band('band_lower_%s.png' % side, LOW[side], STRAIGHT[side] + quarter(4.1))
    band('band_upper_%s.png' % side, UP[side], STRAIGHT[side] + quarter(12.6))

def black_band():
    # the black band with gold letters on the wall in front of the red rows of
    # the business stand (the photos from its boxes): 76 m x 0.95 m, 40 px a metre
    W_, H_ = 3040, 38
    GOLD = (184, 164, 112)
    im = Image.new('RGB', (W_, H_), (14, 14, 16))
    d = ImageDraw.Draw(im)
    f = font('BarlowCondensed-ExtraBold.ttf', 30)
    crest = Image.open(os.path.join(os.path.dirname(HERE), 'img', 'feyelogo.png')).convert('RGBA').resize((32, 32), Image.LANCZOS)
    for txt, at in (('NIETS IS STERKER DAN DAT ENE WOORD', 0.25), ('RESPECT VOOR HET VERLEDEN, VIZIER OP DE TOEKOMST', 0.72)):
        d.text((W_ * at, H_ / 2 + 1), txt, font=f, fill=GOLD, anchor='mm')
    for at in (0.03, 0.47, 0.97):
        im.paste(crest, (int(W_ * at) - 16, 3), crest)
    im.save(os.path.join(OUT, 'black_band.png'))
    print('black_band.png', im.size)


black_band()
boards()
letters()
ground()
