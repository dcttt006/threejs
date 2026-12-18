# The Neo Química Arena's own picture, after tools/ground_assets.py corinthians (the ribbons, the boards,
# the boxes' glass, the roof from under it and the ground from tools/corinthians/look.json):
#   name.png   the ground's name in grey on each of the two white roofs (the aerial picture)
#   python3 tools/corinthians/assets.py
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
BOLD = os.path.join(os.path.dirname(HERE), 'fonts', 'Montserrat-ExtraBold.ttf')
W, H = 1024, 512
im = Image.new('RGB', (W, H), (233, 233, 231)); d = ImageDraw.Draw(im)
for text, size, y in (('neo', 150, 88), ('química', 150, 250), ('arena', 104, 420)):
    f = ImageFont.truetype(BOLD, size); b = d.textbbox((0, 0), text, font=f)
    d.text((W / 2 - (b[2] - b[0]) / 2 - b[0], y - (b[3] - b[1]) / 2 - b[1]), text, font=f, fill=(128, 124, 118))
im.save(os.path.join(HERE, 'name.png'))
print('written to', HERE)
