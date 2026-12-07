# Makes the pictures tools/ground_build.py needs for a ground built from a plan (tools/<key>/plan.py):
# the ribbon between the tiers, the boards round the pitch, the boxes' glass, the outside, the roof's
# steel seen from under it and the ground round it (OSM). The colours and words from tools/<key>/look.json:
#   {"fascia": {"bg": [r,g,b], "ink": [r,g,b], "accent": [r,g,b], "words": ["...", "..."]},
#    "boards": {"bg": [...], "bg2": [...], "ink": [...], "accent": [...], "words": ["...", "..."]},
#    "glass": {"dark": [...], "low": [...], "bar": [...]}, "skin": {"fill": [...], "frame": [...], "step": 128, "bar": 14},
#    "truss": {"sheet": [...], "steel": [...]}, "ground": {"base": [...]}}
#   python3 tools/ground_assets.py <key>
import os, json, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
KEY = sys.argv[1]
OUT = os.path.join(HERE, KEY)
LOOK = json.load(open(os.path.join(OUT, 'look.json')))
BOLD = os.path.join(HERE, 'fonts', 'Montserrat-ExtraBold.ttf')
COND = os.path.join(HERE, 'fonts', 'BarlowCondensed-ExtraBold.ttf')
font = lambda h, f=COND: ImageFont.truetype(f, int(h))
rng = np.random.default_rng(1910)
T3 = lambda c: tuple(int(v) for v in c)


def ribbon(name, cfg, W, H, cell):
    # words in turn along a band, a thin line of the accent under them
    im = Image.new('RGB', (W, H), T3(cfg['bg'])); d = ImageDraw.Draw(im)
    words = cfg['words']; n = W // cell
    for k in range(n):
        x0 = k * cell
        if cfg.get('bg2') and k % 2: d.rectangle([x0, 0, x0 + cell, H], fill=T3(cfg['bg2']))
        if cfg.get('accent'): d.rectangle([x0, H - 6, x0 + cell, H], fill=T3(cfg['accent']))
        text = words[k % len(words)]
        f = font(H * .66)
        while d.textlength(text, font=f) > cell * .9: f = font(f.size * .92)
        d.text((x0 + cell / 2, H / 2 - 2), text, font=f, fill=T3(cfg['ink2'] if cfg.get('ink2') and k % 2 else cfg['ink']), anchor='mm')
    im.save(os.path.join(OUT, name))


def glass():
    c = LOOK.get('glass', {})
    W, H = 512, 128
    a = np.zeros((H, W, 3), 'f'); a[:] = c.get('dark', (36, 42, 48))
    y = np.arange(H)[:, None]; x = np.arange(W)[None, :]
    a[np.broadcast_to(y > H * .5, (H, W))] = c.get('low', (78, 66, 52))
    a[np.broadcast_to((x % 64) < 3, (H, W))] = c.get('bar', (200, 202, 204))
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'glass.png'))


def skin():
    c = LOOK.get('skin', {})
    W, H = 256, 256; st, br = c.get('step', 128), c.get('bar', 14)
    a = np.zeros((H, W, 3), 'f'); a[:] = c.get('fill', (58, 66, 74))
    y = np.arange(H)[:, None]; x = np.arange(W)[None, :]
    a[np.broadcast_to((x % st) < br, (H, W))] = c.get('frame', (150, 150, 146)); a[np.broadcast_to((y % st) < br * .85, (H, W))] = c.get('frame', (150, 150, 146))
    if c.get('brick'):                                              # courses of brick instead of glass
        a[:] = c['fill']; a[np.broadcast_to((y % 16) < 2, (H, W))] = c['frame']
        a[((x + (y // 16 % 2) * 16) % 32 < 2) & np.broadcast_to(True, (H, W))] = c['frame']
    a *= 1 + .03 * rng.normal(0, 1, (H, W, 1))
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'skin.png'))


def truss():
    c = LOOK.get('truss', {})
    S = 256
    a = np.zeros((S, S, 3), 'f'); a[:] = c.get('sheet', (58, 60, 64))
    y = np.arange(S)[:, None]; x = np.arange(S)[None, :]
    st = c.get('steel', (22, 23, 26))
    a[np.broadcast_to((x % 64) < 6, (S, S))] = st; a[np.broadcast_to((y % 128) < 5, (S, S))] = st
    d = (np.abs(((x % 64) - (y % 64))) < 2) | (np.abs(((x % 64) + (y % 64)) - 64) < 2)
    a[d] = tuple(min(255, v + 12) for v in st)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(os.path.join(OUT, 'truss.png'))


def ground():
    c = LOOK.get('ground', {})
    H, P = 360.0, 2048
    osm = json.load(open(os.path.join(OUT, 'osm.json'))); S = P / (2 * H)
    T = lambda q: ((q[0] + H) * S, (H - q[1]) * S)
    base = np.ones((P, P, 3)) * np.array(c.get('base', (170, 162, 146)))
    base *= 1 + .012 * np.kron(rng.normal(0, 1, (P // 8, P // 8, 1)), np.ones((8, 8, 1)))
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for g in osm['residential']:
        if len(g) > 2: d.polygon([T(q) for q in g], fill=T3(c.get('town', (160, 154, 142))))
    for g in osm['grass'] + osm['park']:
        if len(g) > 2: d.polygon([T(q) for q in g], fill=T3(c.get('grass', (104, 124, 70))))
    for g in osm['pitches']:
        if len(g['pts']) > 2: d.polygon([T(q) for q in g['pts']], fill=(84, 132, 62))
    for g in osm['parking']:
        if len(g) > 2: d.polygon([T(q) for q in g], fill=(98, 98, 100))
    for g in osm['squares']:
        if len(g) > 2: d.polygon([T(q) for q in g], fill=T3(c.get('square', (186, 180, 168))))
    for g in osm['water']:
        if len(g) > 2 and g[0] == g[-1]: d.polygon([T(q) for q in g], fill=(74, 104, 116))
        elif len(g) > 1: d.line([T(q) for q in g], fill=(74, 104, 116), width=int(14 * S))
    for r in osm['rail']:
        if r.get('tunnel'): continue
        d.line([T(q) for q in r['pts']], fill=(112, 104, 96), width=max(2, int(4.5 * S))); d.line([T(q) for q in r['pts']], fill=(70, 66, 62), width=1)
    Wd = {'motorway': 18, 'trunk': 16, 'primary': 14, 'secondary': 12, 'tertiary': 10, 'residential': 8, 'service': 6, 'unclassified': 8, 'footway': 3}
    for r in sorted(osm['roads'], key=lambda r: Wd.get(r['type'], 3)):
        if r.get('tunnel') or (r.get('layer') or '0').startswith('-'): continue
        d.line([T(q) for q in r['pts']], fill=(196, 190, 176) if r['type'] in ('footway', 'path', 'steps', 'pedestrian', 'cycleway') else (70, 70, 74),
               width=max(1, int(Wd.get(r['type'], 3) * S)), joint='curve')
    im.filter(ImageFilter.GaussianBlur(.5)).save(os.path.join(OUT, 'ground.png'))


ribbon('fascia.png', LOOK['fascia'], 3072, 64, 768)
ribbon('boards.png', LOOK['boards'], 2048, 64, 512)
glass(); skin(); truss(); ground()
print('written to', OUT)
