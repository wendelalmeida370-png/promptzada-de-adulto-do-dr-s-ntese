# the before and the after of gente-luz.js, each pair side by side on one sheet (the before on the left).
#   python3 gente-luz-folha.py ANTES DEPOIS SAIDA.jpg PREFIXO[,PREFIXO] [pairs a row] [width of a picture] [title]
# A name with a star takes the files it fits («gente-*-1.5»: everyone at one distance).
import fnmatch, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageOps
A, D, OUT, PRE = sys.argv[1:5]; COLS = int(sys.argv[5]) if len(sys.argv) > 5 else 3; W = int(sys.argv[6]) if len(sys.argv) > 6 else 300; TIT = sys.argv[7] if len(sys.argv) > 7 else ''
fits = lambda f, p: fnmatch.fnmatchcase(f[:-4], p) if '*' in p else f.startswith(p)
names = [f for p in PRE.split(',') for f in sorted(os.listdir(D)) if fits(f, p) and f.endswith('.jpg') and os.path.exists(os.path.join(A, f))]
if not names: sys.exit('nenhum par')
# (the pictures' names in words: the sheet is for who does not know the tool)
QUEM = {'moca': 'moça', 'cao': 'cão', 'deer': 'veado', 'wolf': 'lobo', 'lion': 'leão', 'tiger': 'tigre', 'bear': 'urso', 'fox': 'raposa', 'camel': 'camelo'}
LUZ = {'sol': 'ao sol do meio-dia', 'sombra': 'à sombra', 'fogo': 'ao pé do fogo, à noite', 'lua': 'ao luar'}
def legenda(n):
    q = n.split('-'); w = QUEM.get(q[2] if q[0] == 'gente' else q[1] if q[0] == 'bicho' else q[-1], q[2] if q[0] == 'gente' else q[1] if len(q) > 1 else n)
    if q[0] == 'gente': return f"{w}, {q[3]} anos · a {q[4].replace('.', ',')} m"
    if q[0] in ('pele', 'mao'): return f"{'pele' if q[0] == 'pele' else 'a mão da pele'} {int(q[2]) + 1} · {LUZ.get(q[1], q[1])}"
    if q[0] == 'bicho': return f"{w} · {'a ' + q[2][:-1].replace('.', ',') + ' m' if q[2].endswith('m') else 'ao meio-dia' if q[2] == '12' else 'ao cair da tarde'}"
    if q[0] == 'sombra': return f"{QUEM.get(q[2], q[2])} · {LUZ.get(q[1], q[1])}"
    return {'longe-60': 'uma praça cheia, todos de corpo inteiro', 'longe-5': 'a mesma, os de trás como gente de longe'}.get(n, n)
im = Image.open(os.path.join(D, names[0])); H = round(W * im.height / im.width); T = 26; G = 14; M = 3; TOPO = 44 if TIT else 0
def fonte(k, b=''):
    try: return ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/DejaVuSans{b}.ttf', k)
    except OSError: return ImageFont.load_default()
F, FT = fonte(15), fonte(21); L = 2 * W + M
rows = (len(names) + COLS - 1) // COLS; S = Image.new('RGB', (COLS * (L + G) + G, TOPO + rows * (H + T + G) + G), (24, 24, 26)); d = ImageDraw.Draw(S)
if TIT: d.text((G + 2, 14), TIT, fill=(240, 234, 220), font=FT)
for i, n in enumerate(names):
    x, y = G + (i % COLS) * (L + G), TOPO + G + (i // COLS) * (H + T + G); t = legenda(n[:-4]) + ' · antes'; k = 15
    while k > 9 and fonte(k).getlength(t) > W - 8: k -= 1 # (a long one smaller, never over its neighbour)
    d.text((x + 2, y + 3), t, fill=(200, 196, 186), font=fonte(k)); d.text((x + W + M + 2, y + 3), 'agora', fill=(240, 234, 220), font=F)
    for k, p in enumerate((A, D)): S.paste(ImageOps.fit(Image.open(os.path.join(p, n)).convert('RGB'), (W, H), Image.LANCZOS), (x + k * (W + M), y + T)) # (cut to the same shape, never squeezed)
S.save(OUT, quality=92); print(OUT, S.size, len(names), 'pares')
