# the before and the after of gente-luz.js, each pair side by side on one sheet (the before on the left).
#   python3 gente-luz-folha.py ANTES DEPOIS SAIDA.jpg PREFIXO[,PREFIXO] [pairs a row] [width of a picture]
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageOps
A, D, OUT, PRE = sys.argv[1:5]; COLS = int(sys.argv[5]) if len(sys.argv) > 5 else 3; W = int(sys.argv[6]) if len(sys.argv) > 6 else 300
names = [f for p in PRE.split(',') for f in sorted(os.listdir(D)) if f.startswith(p) and f.endswith('.jpg') and os.path.exists(os.path.join(A, f))]
if not names: sys.exit('nenhum par')
im = Image.open(os.path.join(D, names[0])); H = round(W * im.height / im.width); T = 22; G = 10
try: F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 14)
except OSError: F = ImageFont.load_default()
rows = (len(names) + COLS - 1) // COLS; S = Image.new('RGB', (COLS * (2 * W + G) + G, rows * (H + T + G) + G), (24, 24, 26)); d = ImageDraw.Draw(S)
for i, n in enumerate(names):
    x, y = G + (i % COLS) * (2 * W + G), G + (i // COLS) * (H + T + G); d.text((x + 2, y + 3), n[:-4] + '   antes | depois', fill=(230, 226, 216), font=F)
    for k, p in enumerate((A, D)): S.paste(ImageOps.fit(Image.open(os.path.join(p, n)).convert('RGB'), (W, H), Image.LANCZOS), (x + k * W, y + T)) # (cut to the same shape, never squeezed)
S.save(OUT, quality=90); print(OUT, S.size, len(names), 'pares')
