import sys, json
from PIL import Image, ImageDraw, ImageFont
files = json.loads(sys.argv[2]); cols = int(sys.argv[3]) if len(sys.argv) > 3 else 8
w, h = 216, 384; rows = (len(files) + cols - 1) // cols
S = Image.new('RGB', (cols * w, rows * h), 'white'); d = ImageDraw.Draw(S)
f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 18)
for i, fn in enumerate(files):
    im = Image.open(fn).resize((w, h)); x, y = (i % cols) * w, (i // cols) * h; S.paste(im, (x, y))
    lab = fn.rsplit('_', 1)[1][:-4]; d.rectangle([x, y, x + 64, y + 22], fill='yellow'); d.text((x + 3, y + 1), lab, fill='black', font=f)
S.save(sys.argv[1], quality=85)
