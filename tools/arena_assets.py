# Makes the pictures tools/arena_build.py needs for the Johan Cruijff ArenA:
#   tools/arena/portrait.png    the black and white portrait on the north tower
#   tools/arena/foundation.png  the yellow Johan Cruyff Foundation disc on the ground
#   tools/arena/ajax.png        AJAX in seats: one pixel a seat, one row a row of seats
#   tools/arena/banners.png     the championship banners: 8 x 4 in one picture (no longer hung)
#   tools/arena/head.png        the Ajax head in white seats in the far side's second
#                               ring, read seat by seat off the photo of 2023 (below)
#   tools/arena/xxx.png         the XXX of Amsterdam in a strip of seats
#   tools/arena/band_E.png .. band_W.png   the red band on the front of the second
#                               ring, a picture a side with its words as on the photos
#   tools/arena/boards.png      the red LED boards round the pitch
#   tools/arena/ground.png      the ground round the stadium from OpenStreetMap
#   python3 tools/arena_assets.py [photo.jpg]
#
# The portrait: "Johan Cruijff (1974)", Rob Mieremet / Anefo, Nationaal Archief,
# CC0 (public domain): https://commons.wikimedia.org/wiki/File:Johan_Cruijff_(1974).jpg
# It is fetched from Wikimedia Commons when no photo is given. As on the facade:
# black and white, head and shoulders, on a light grey ground.
import os, sys, urllib.request
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'arena')
ROOT = os.path.dirname(HERE)
FONTS = os.path.join(HERE, 'fonts')
PHOTO_URL = 'https://upload.wikimedia.org/wikipedia/commons/thumb/c/cb/Johan_Cruijff_%281974%29.jpg/960px-Johan_Cruijff_%281974%29.jpg'
os.makedirs(OUT, exist_ok=True)


def photo():
    if len(sys.argv) > 1:
        return cv2.imread(sys.argv[1])
    req = urllib.request.Request(PHOTO_URL, headers={'User-Agent': 'stadium-texture-script/1.0'})
    data = np.frombuffer(urllib.request.urlopen(req).read(), np.uint8)
    return cv2.imdecode(data, cv2.IMREAD_COLOR)


def portrait():
    img = photo()                                   # 960 x 1280, the face a little right of the middle
    h, w = img.shape[:2]
    s = w / 960.0
    # lift him off the blurred room behind him: a soft mask drawn round the
    # head (hair included), the neck and the shoulders of this photo
    fg = np.zeros((h, w), 'f')
    P = lambda pts: np.array([[int(x * s), int(y * s)] for x, y in pts], np.int32)
    cv2.ellipse(fg, (int(567 * s), int(405 * s)), (int(262 * s), int(330 * s)), 0, 0, 360, 1.0, -1)
    cv2.fillPoly(fg, [P([(470, 690), (800, 690), (870, 770), (960, 840), (960, 1280), (357, 1280),
                         (400, 1100), (440, 1000), (512, 878), (470, 800)]),
                     P([(420, 540), (600, 540), (640, 760), (520, 800), (440, 740), (415, 640)])], 1.0)     # the jaw and the chin
    fg = cv2.GaussianBlur(fg, (0, 0), 12 * s)
    # black and white, a little more contrast, as a print on the facade
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype('f') / 255.0
    lo, hi = np.percentile(g[fg > 0.5], (2, 99))
    g = np.clip((g - lo) / (hi - lo), 0, 1) ** 0.9
    ground = 0.86 + 0.05 * np.linspace(1, 0, h)[:, None]
    out = g * fg + ground * (1 - fg)
    # the panel is 10.4 x 14.6 m: head and shoulders, the face in the upper half
    cx, top = int(555 * s), 0
    ch = h - int(150 * s)
    cw = int(ch * 10.4 / 14.6)
    x0 = max(0, min(w - cw, cx - cw // 2))
    out = out[top:top + ch, x0:x0 + cw]
    im = Image.fromarray((out * 255).astype(np.uint8)).resize((512, 720), Image.LANCZOS)
    im.save(os.path.join(OUT, 'portrait.png'))


def foundation():
    # a yellow disc with the name round it and a big 14 in the middle
    S = 512
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    yellow, black = (247, 200, 20, 255), (20, 20, 20, 255)
    d.ellipse((4, 4, S - 4, S - 4), fill=yellow)
    d.ellipse((34, 34, S - 34, S - 34), outline=black, width=8)
    big = ImageFont.truetype(os.path.join(FONTS, 'Montserrat-ExtraBold.ttf'), 230)
    d.text((S / 2, S / 2 + 6), '14', font=big, fill=black, anchor='mm')
    small = ImageFont.truetype(os.path.join(FONTS, 'Montserrat-ExtraBold.ttf'), 40)

    def arc_text(text, radius, start, step, flip):
        for i, ch in enumerate(text):
            a = np.radians(start + i * step)
            g = Image.new('RGBA', (60, 60), (0, 0, 0, 0))
            ImageDraw.Draw(g).text((30, 30), ch, font=small, fill=black, anchor='mm')
            rot = -np.degrees(a) - 90 if not flip else -np.degrees(a) + 90
            g = g.rotate(rot, resample=Image.BICUBIC)
            x, y = S / 2 + radius * np.cos(a), S / 2 + radius * np.sin(a)
            im.alpha_composite(g, (int(x - 30), int(y - 30)))
    top, bottom = 'JOHAN CRUYFF', 'FOUNDATION'
    arc_text(top, 175, -90 - 6.5 * (len(top) - 1), 13, False)
    arc_text(bottom, 178, 90 + 7.5 * (len(bottom) - 1), -15, True)
    im.save(os.path.join(OUT, 'foundation.png'))


def ajax(rows=19, gap=2, mid_gap=4):
    # AJAX in Arial Black, bold and wide as in the seats: each letter
    # squeezed to `rows` rows, `gap` seats between letters and a wider gap
    # between J and A, which sits on the image's middle column: the stairs on
    # the halfway line run through there
    black = '/System/Library/Fonts/Supplemental/Arial Black.ttf'
    f = ImageFont.truetype(black if os.path.exists(black) else os.path.join(FONTS, 'Montserrat-ExtraBold.ttf'), 400)

    def letter(ch):
        im = Image.new('L', (700, 600), 0)
        ImageDraw.Draw(im).text((50, 50), ch, font=f, fill=255)
        im = im.crop(im.getbbox())
        cols = max(1, round(im.width / im.height * rows * 0.75))   # rows look short from the camera: tall letters on the slope, as on the photos
        a = np.asarray(im.resize((cols * 8, rows * 8), Image.LANCZOS), 'f') / 255.0
        return a.reshape(rows, 8, cols, 8).mean(axis=(1, 3)) > 0.45
    A, J, X = letter('A'), letter('J'), letter('X')
    sp = np.zeros((rows, gap), bool)
    left = np.hstack([A, sp, J])
    right = np.hstack([A, sp, X])
    half = max(left.shape[1], right.shape[1]) + mid_gap // 2
    left = np.hstack([np.zeros((rows, half - mid_gap // 2 - left.shape[1]), bool), left, np.zeros((rows, mid_gap // 2), bool)])
    right = np.hstack([np.zeros((rows, mid_gap // 2), bool), right, np.zeros((rows, half - mid_gap // 2 - right.shape[1]), bool)])
    cells = np.hstack([left, right])
    Image.fromarray((cells * 255).astype(np.uint8)).save(os.path.join(OUT, 'ajax.png'))
    for r in range(rows):
        print(''.join('#' if v else '.' for v in cells[r]))
    print(cells.shape[1], 'seats wide')


def banners():
    # the championship banners hanging under the roof at both ends, as on the
    # photos: red, a thin white edge, what was won at the top, the trophy (a
    # plate for the title, a cup for the others) and the year at the bottom
    BW, BH, NC, NR = 128, 320, 8, 4
    sheet = Image.new('RGB', (BW * NC, BH * NR), (200, 16, 46))
    small = ImageFont.truetype(os.path.join(FONTS, 'Montserrat-ExtraBold.ttf'), 15)
    year_f = ImageFont.truetype(os.path.join(FONTS, 'Montserrat-ExtraBold.ttf'), 18)
    W = (245, 245, 245)
    title = lambda y: ('LANDS', 'KAMPIOEN', 'plate', y)
    beker = lambda y: ('NATIONALE', 'BEKER', 'cup', y)
    items = [title(2022), ('EUROPA', 'CUP I', 'ears', 1995), beker(2021), title(2021), ('WERELD', 'BEKER', 'world', 1995),
             title(2019), beker(2019), ('EUROPESE', 'SUPERCUP', 'super', 1995), title(2014), beker(2010), title(2013),
             ('UEFA', 'CUP', 'uefa', 1992), title(2012), beker(2007), title(2011), ('EUROPA', 'CUP II', 'cup', 1987),
             title(2004), beker(2006), ('EUROPA', 'CUP I', 'ears', 1973), title(2002), beker(2002), ('EUROPESE', 'SUPERCUP', 'super', 1973),
             title(1998), ('EUROPA', 'CUP I', 'ears', 1972), beker(1999), title(1996), ('WERELD', 'BEKER', 'world', 1972),
             title(1995), beker(1998), ('EUROPA', 'CUP I', 'ears', 1971), title(1994), title(1990)]
    for k, (l1, l2, kind, year) in enumerate(items):
        b = Image.new('RGB', (BW, BH), (200, 16, 46))
        d = ImageDraw.Draw(b)
        d.rectangle((7, 7, BW - 8, BH - 8), outline=W, width=3)
        d.text((BW / 2, 40), l1, font=small, fill=W, anchor='mm')
        d.text((BW / 2, 61), l2, font=small, fill=W, anchor='mm')
        cx, cy = BW / 2, 162
        if kind == 'plate':
            d.ellipse((cx - 40, cy - 40, cx + 40, cy + 40), fill=W)
            d.ellipse((cx - 30, cy - 30, cx + 30, cy + 30), outline=(200, 16, 46), width=3)
        else:
            top, bot = cy - 52, cy + 50
            if kind == 'ears':                                            # the big ears
                d.ellipse((cx - 50, top + 4, cx - 14, top + 62), outline=W, width=7)
                d.ellipse((cx + 14, top + 4, cx + 50, top + 62), outline=W, width=7)
            elif kind != 'super':
                d.arc((cx - 40, top + 8, cx - 10, top + 40), 90, 270, fill=W, width=6)
                d.arc((cx + 10, top + 8, cx + 40, top + 40), -90, 90, fill=W, width=6)
            if kind == 'world':
                d.ellipse((cx - 20, top, cx + 20, top + 40), fill=W)
                d.polygon([(cx - 8, top + 38), (cx + 8, top + 38), (cx + 13, bot - 14), (cx - 13, bot - 14)], fill=W)
            elif kind == 'super':
                d.ellipse((cx - 36, top + 6, cx + 36, top + 70), fill=W)
                d.polygon([(cx - 9, top + 66), (cx + 9, top + 66), (cx + 14, bot - 14), (cx - 14, bot - 14)], fill=W)
            else:
                tall = kind in ('cup', 'uefa')
                d.polygon([(cx - 26, top), (cx + 26, top), (cx + 18, top + 46), (cx + 6, top + 58), (cx - 6, top + 58), (cx - 18, top + 46)], fill=W)
                d.rectangle((cx - 5, top + 56, cx + 5, bot - 16 if tall else bot - 22), fill=W)
            d.rectangle((cx - 22, bot - 16, cx + 22, bot), fill=W)
        d.text((BW / 2, BH - 34), str(year), font=year_f, fill=W, anchor='mm')
        sheet.paste(b, ((k % NC) * BW, (k // NC) * BH))
    sheet.save(os.path.join(OUT, 'banners.png'))


# ---------------------------------------------------------------- the Ajax head in the seats
# read off "AjaxArena2023-1.jpg" (Wikimedia Commons, CC BY-SA 4.0): the
# upper ring of the far side seen almost square on; the crop round the head,
# its rows unwarped (each row's pitch grows towards the camera), a seat white
# where most of its cell is white
HEAD_URL = 'https://thumb.wikimedia.org/wikipedia/commons/thumb/e/ec/AjaxArena2023-1.jpg/3840px-AjaxArena2023-1.jpg'


def head():
    import io
    req = urllib.request.Request(HEAD_URL, headers={'User-Agent': 'stadium-texture-script/1.0'})
    try:
        im = Image.open(io.BytesIO(urllib.request.urlopen(req).read())).convert('RGB')
    except Exception as ex:
        print('head: no photo', ex)
        return
    k = im.width / 2353.0
    a = np.asarray(im.crop((int(1100 * k), int(436 * k), int(1470 * k), int(756 * k))), 'f') / 255
    h, w = a.shape[:2]
    white = ((a.min(2) > 0.55) & (a.max(2) - a.min(2) < 0.18)).astype('f')
    pitch = lambda y: (16.6 + 0.0125 * y / (k / 1.632)) * (k / 1.632)
    ys = np.arange(h)
    rc = np.cumsum(1.0 / pitch(ys)) - 10 * (k / 1.632) / pitch(10 * (k / 1.632))
    R, C = int(np.ceil(rc[-1])), 40
    acc = np.zeros((R + 1, C)); cnt = np.zeros((R + 1, C))
    xc = w / 2 + 4 * (k / 1.632)
    for y in range(h):
        r = int(np.floor(rc[y]))
        if r < 0:
            continue
        si = np.floor((np.arange(w) - xc) / pitch(y) + C / 2).astype(int)
        ok = (si >= 0) & (si < C)
        np.add.at(acc[r], si[ok], white[y, ok])
        np.add.at(cnt[r], si[ok], 1)
    m = (acc / np.maximum(cnt, 1)) > 0.22
    rows = np.where(m.any(1))[0]; cols = np.where(m.any(0))[0]
    m = m[rows[0]:rows[-1] + 1, cols[0]:cols[-1] + 1]
    Image.fromarray((m * 255).astype(np.uint8)).save(os.path.join(OUT, 'head.png'))
    for r in m:
        print(''.join('#' if v else '.' for v in r))
    print('head.png', m.shape)


def xxx():
    # the three St Andrew's crosses of Amsterdam stacked in a strip 5 seats wide
    X = ['#...#', '##.##', '.###.', '..#..', '.###.', '##.##', '#...#']
    rows = []
    for c in range(3):
        rows += X + (['.....'] if c < 2 else [])
    m = np.array([[ch == '#' for ch in r] for r in rows])
    Image.fromarray((m * 255).astype(np.uint8)).save(os.path.join(OUT, 'xxx.png'))


# ---------------------------------------------------------------- the red band on the front of the second ring
# a picture a side, 40 px a metre over the side's straight and half of each
# corner; red, the words in white as on the photos of 2017-2023
BAND_WORDS = {
    'E': [('WERELDBEKER  1972  1995', 0.12), ('AMSTERDAMSCHE FOOTBALL CLUB AJAX SINDS 18 MAART 1900', 0.5), ('LANDSKAMPIOEN', 0.86)],
    'S': [('EUROPA CUP II  1987', 0.25), ('AJAX F-SIDE SINDS 1976', 0.72)],
    'N': [('NEDERLANDSE SUPERCUP', 0.26), ('DE AJAX JEUGD HEEFT DE TOEKOMST', 0.72)],
    'W': [('EUROPESE SUPERCUP  1973  1995', 0.2), ('AMSTERDAMSCHE FOOTBALL CLUB AJAX', 0.62), ('EUROPA CUP I  1971 1972 1973 1995', 0.9)],
}
BAND_LEN = {'E': 118.0, 'W': 118.0, 'N': 80.0, 'S': 80.0}


def bands():
    f = ImageFont.truetype(os.path.join(FONTS, 'Montserrat-ExtraBold.ttf'), 30)
    for side, words in BAND_WORDS.items():
        W_, H_ = int(BAND_LEN[side] * 40), 48
        im = Image.new('RGB', (W_, H_), (196, 18, 32))
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, W_, 2], fill=(150, 10, 22)); d.rectangle([0, H_ - 3, W_, H_], fill=(150, 10, 22))
        for txt, at in words:
            d.text((W_ * at, H_ / 2 + 1), txt, font=f, fill=(246, 244, 240), anchor='mm')
        im.save(os.path.join(OUT, 'band_%s.png' % side))


# ---------------------------------------------------------------- the boards round the pitch
def boards():
    BPX = 128
    RED, WHITE, BLACK = (200, 16, 34), (246, 244, 240), (18, 18, 20)
    big = lambda h: ImageFont.truetype(os.path.join(FONTS, 'BarlowCondensed-ExtraBold.ttf'), int(h))
    kinds = [('AJAX', RED, WHITE), ('JOHAN CRUIJFF ARENA', BLACK, WHITE), ('AMSTERDAM', RED, WHITE), ('AFC AJAX  1900', WHITE, RED),
             ('AJAX', RED, WHITE), ('XXX', BLACK, WHITE)]
    sheet = Image.new('RGB', (BPX * 8 * len(kinds), 115), WHITE)
    for k, (txt, bg, fg) in enumerate(kinds):
        w_ = 8 * BPX
        im = Image.new('RGB', (w_, 115), bg)
        d = ImageDraw.Draw(im)
        if txt == 'XXX':
            for j in range(3):
                cx = w_ / 2 + (j - 1) * 110
                d.line([(cx - 34, 20), (cx + 34, 95)], fill=fg, width=22); d.line([(cx + 34, 20), (cx - 34, 95)], fill=fg, width=22)
        else:
            fo = big(80)
            tw = d.textlength(txt, font=fo)
            if tw > w_ * 0.86:
                fo = big(80 * w_ * 0.86 / tw)
            d.text((w_ / 2, 60), txt, font=fo, fill=fg, anchor='mm')
        d.line([(0, 0), (0, 115)], fill=(10, 10, 12), width=3)
        sheet.paste(im, (k * w_, 0))
    sheet.save(os.path.join(OUT, 'boards.png'))


# ---------------------------------------------------------------- the ground round the stadium
# from OpenStreetMap (tools/arena/osm.json, metres with the pitch on the axes:
# x towards the north end, y towards the main stand; data © OpenStreetMap
# contributors, ODbL): 640 x 640 m, 2048 px, row 0 at y = +320
def ground():
    import json, math
    G_HALF, G_PX = 320.0, 2048
    osm = json.load(open(os.path.join(OUT, 'osm.json')))
    S = G_PX / (2 * G_HALF)
    T = lambda q: ((q[0] + G_HALF) * S, (G_HALF - q[1]) * S)
    rng = np.random.default_rng(1996)
    noise = rng.normal(0, 1, (G_PX // 8, G_PX // 8, 1))
    base = np.ones((G_PX, G_PX, 3)) * np.array((104, 118, 78))            # Zuidoost: grass and verges between everything
    base *= 1 + 0.06 * np.kron(noise, np.ones((8, 8, 1)))
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for g in osm['grass'] + osm['park']:
        d.polygon([T(q) for q in g], fill=(88, 118, 58))
    for g in osm['parking']:
        d.polygon([T(q) for q in g], fill=(92, 92, 94))
    for g in osm['squares']:
        d.polygon([T(q) for q in g], fill=(118, 104, 96))                  # the boulevard: dark brick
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
        col = (158, 146, 134) if r['type'] in ('footway', 'path', 'steps', 'pedestrian') else (150, 66, 58) if r['type'] == 'cycleway' else (66, 66, 70)
        pts = [T(q) for q in r['pts']]
        d.line(pts, fill=col, width=max(1, int(w * S)), joint='curve')
        for q in pts:
            rr = w * S / 2
            d.ellipse([q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], fill=col)
    for r in osm['rail']:
        if r.get('bridge') or (r.get('layer') or '0') not in ('0', None):
            continue
        d.line([T(q) for q in r['pts']], fill=(96, 86, 78), width=int(4.5 * S))
    d.polygon([T(q) for q in osm['ways']['stadium_outer']], fill=(150, 148, 142))      # the deck
    for b in osm['buildings']:
        d.polygon([T(q) for q in b['pts']], fill=(70, 68, 66))
    im = im.filter(ImageFilter.GaussianBlur(0.6))
    im.save(os.path.join(OUT, 'ground.png'))
    print('ground.png', im.size)


def cruijff_sign():
    # the red panel under the portrait on the north tower: JOHAN CRUIJFF over ARENA in white
    im = Image.new('RGB', (512, 320), (200, 16, 34))
    d = ImageDraw.Draw(im)
    f1 = ImageFont.truetype(os.path.join(FONTS, 'BarlowCondensed-ExtraBold.ttf'), 92)
    f2 = ImageFont.truetype(os.path.join(FONTS, 'BarlowCondensed-ExtraBold.ttf'), 150)
    d.text((256, 92), 'JOHAN CRUIJFF', font=f1, fill=(246, 244, 240), anchor='mm')
    d.text((256, 215), 'ARENA', font=f2, fill=(246, 244, 240), anchor='mm')
    im.save(os.path.join(OUT, 'cruijff_sign.png'))


def fside_banner():
    # the F-side's banner along the front of its first ring (26.png): black,
    # a skyline of Amsterdam's gables in dark grey along the bottom, the arms
    # of Amsterdam (red shield, black pale, three white crosses, the crown,
    # the golden lions) at both ends, AJAX and F-SIDE in big slanted white
    # letters, the Ajax crest between them. 78 m x 2.6 m, 80 px a metre
    W, H = 6240, 208
    im = Image.new('RGB', (W, H), (14, 14, 16))
    d = ImageDraw.Draw(im)
    rng_ = np.random.default_rng(1976)
    # the skyline: gabled canal houses, roofs stepped, bell and neck gables
    x = 0
    while x < W:
        w_ = int(rng_.integers(46, 90)); h_ = int(rng_.integers(70, 150))
        col = (44, 44, 48) if rng_.random() < 0.6 else (34, 34, 38)
        d.rectangle([x, H - h_, x + w_, H], fill=col)
        kind = rng_.integers(3)
        if kind == 0:
            d.polygon([(x, H - h_), (x + w_ / 2, H - h_ - 34), (x + w_, H - h_)], fill=col)
        elif kind == 1:
            for k in range(3):
                d.rectangle([x + k * w_ / 6, H - h_ - k * 10, x + w_ - k * w_ / 6, H - h_], fill=col)
        else:
            d.ellipse([x + w_ * 0.25, H - h_ - 26, x + w_ * 0.75, H - h_ + 10], fill=col)
        for wy in range(H - h_ + 18, H - 20, 30):
            for wx in range(x + 10, x + w_ - 14, 20):
                d.rectangle([wx, wy, wx + 8, wy + 14], fill=(22, 22, 25))
        x += w_ + int(rng_.integers(0, 6))
    d.rectangle([0, 0, W, 5], fill=(200, 16, 34)); d.rectangle([0, H - 6, W, H], fill=(200, 16, 34))

    def arms(cx):
        # the arms of Amsterdam: the crown over the shield, a golden lion either side
        gold, red, blk, wht = (214, 164, 40), (196, 18, 34), (12, 12, 14), (246, 244, 240)
        top, bot = 46, 176
        d.polygon([(cx - 44, top), (cx + 44, top), (cx + 44, top + 80), (cx, bot), (cx - 44, top + 80)], fill=red)
        d.rectangle([cx - 15, top, cx + 15, bot - 18], fill=blk)
        for k in range(3):
            cy = top + 20 + k * 34
            d.line([(cx - 9, cy - 9), (cx + 9, cy + 9)], fill=wht, width=6); d.line([(cx + 9, cy - 9), (cx - 9, cy + 9)], fill=wht, width=6)
        d.polygon([(cx - 40, top - 4), (cx + 40, top - 4), (cx + 46, top - 26), (cx + 22, top - 14), (cx, top - 36), (cx - 22, top - 14), (cx - 46, top - 26)], fill=gold)
        for sgn in (-1, 1):
            bx = cx + sgn * 76
            d.ellipse([bx - 20, 52, bx + 20, 92], fill=gold)                                  # the head
            d.polygon([(bx - 26, 88), (bx + 26, 88), (bx + 32, 170), (bx - 32, 170)], fill=gold)   # the body
            d.polygon([(bx - sgn * 20, 100), (bx - sgn * 56, 70), (bx - sgn * 52, 92), (bx - sgn * 18, 126)], fill=gold)   # the paw on the shield
            d.polygon([(bx + sgn * 20, 60), (bx + sgn * 40, 30), (bx + sgn * 34, 66)], fill=gold)       # the mane
            d.rectangle([bx - 30, 170, bx + 34, 180], fill=gold)

    def slanted(txt, cx, size):
        f = ImageFont.truetype(os.path.join(FONTS, 'BarlowCondensed-ExtraBold.ttf'), size)
        tw = int(d.textlength(txt, font=f)) + 80
        layer = Image.new('L', (tw, H), 0)
        ImageDraw.Draw(layer).text((40, H / 2 + 6), txt, font=f, fill=255, anchor='lm')
        layer = layer.transform(layer.size, Image.AFFINE, (1, 0.28, -0.28 * H / 2, 0, 1, 0), resample=Image.BICUBIC)
        edge = layer.filter(ImageFilter.MaxFilter(9))
        im.paste((14, 14, 16), (int(cx - tw / 2), 0), edge)
        im.paste((246, 244, 240), (int(cx - tw / 2), 0), layer)

    arms(150)
    arms(W - 150)
    slanted('AJAX', W * 0.27, 168)
    crest = Image.open(os.path.join(ROOT, 'img', 'logo3.png')).convert('RGBA').resize((176, 176), Image.LANCZOS)
    im.paste(crest, (int(W * 0.42) - 88, 16), crest)
    slanted('F-SIDE', W * 0.60, 172)
    im.save(os.path.join(OUT, 'fside.png'))
    print('fside.png', im.size)


fside_banner()
cruijff_sign()
if not os.path.exists(os.path.join(OUT, 'portrait.png')):
    portrait()
if not os.path.exists(os.path.join(OUT, 'foundation.png')):
    foundation()
ajax()
head()
xxx()
bands()
boards()
ground()
print('written to', OUT)
