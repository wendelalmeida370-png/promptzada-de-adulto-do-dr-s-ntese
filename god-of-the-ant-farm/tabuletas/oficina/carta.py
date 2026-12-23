# carta: a picture of a tablet, painted and carved at once by the workshop of the palaces (arte/nobre), and the files the card game reads.
#
#   from carta import *                                   # (brings tela.py, relevo.py, motivos as mo, with everything they give)
#   def jupiter():
#       T = nova('#7a1a16', seed=3)                        # the sheet: 0.80 m wide × 0.90 m high, y UP from its foot; 640 × 720 pixels
#       L = T.em(.40, .05, 1); L.forma(cv([...]), '#c9983f', z=.010, linha=(.004, TINTA)); L.ouro(...)
#       return acaba(T)                                    # the painter's hand, the years, the baked pictures
#   FAZ = dict(jupiter=jupiter, ...); if __name__ == '__main__': banca('romano', FAZ)
#
#   VENV/bin/python oficina/povos/romano.py jupiter marte  # makes these; with no name, what is missing; --meio: half size, only to look
#   VENV/bin/python oficina/povos/romano.py --folha        # the sheet of every picture there is, lit as the game lights them
#
# What it writes (see planos of the game: CONTRATO.md §5):
#   arte/cartas/<povo>/<chave>.webp      the colour, 640 × 720
#   arte/cartas/<povo>/<chave>-r.jpg     the relief: red = the slope to the right, green = the slope up (0.5 = flat), blue = the gold (the metal)
#   arte/cartas/<povo>/<chave>-z.jpg     the height, 320 × 360, grey: 0 = the ground −4 mm, 255 = +36 mm (what stands out when the tablet is turned in the hand)
#   $TAB_RASCUNHO/<povo>/<chave>.png     a look at it, lit from the side by a flame: open it and judge it before anything else
import json, os, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); JOGO = os.path.dirname(AQUI); NOBRE = os.environ.get('TAB_NOBRE') or os.path.join(os.path.dirname(JOGO), 'arte', 'nobre')
for p in (os.path.join(NOBRE, 'povos'), NOBRE, AQUI):
    if p not in sys.path: sys.path.insert(0, p)
from relevo import *
from tela import *
import motivos as mo
from PIL import Image

LARG, ALTO, PX, PY = .80, .90, 640, 720                               # (the window of a tablet, in the sheet's metres and in pixels: 800 a metre)
RASCUNHO = os.environ.get('TAB_RASCUNHO') or os.path.join('/tmp', 'tabuletas-rascunho')
Z0, Z1 = -.004, .036


def nova(fundo='#efe6d0', seed=1, w=LARG, h=ALTO, W=PX, H=PY, asp=.74):
    """A sheet that ends at its edges (nothing wraps round)."""
    return Tela(w, h, W, H, fundo, 2, False, False, seed, asp)


def acaba(T, anos=1., vario=.10, corte=.0013, mao=.0005, raios=(.003, .008, .022, .05), alma='#c9b48a', sujo=.06, forca=1., **k):
    """The painter's hand and a little time over the sheet, baked → [colour, relief, AO/roughness/metal, height]. anos=0: as new."""
    F = T.folha(vario=vario, mao=mao, corte=corte, **k) if isinstance(T, Tela) else T
    if anos: tempo(F, .14 * anos, .02 * anos, sujo * anos, alma, .45 * anos, .16)
    a, n, o = F.assa(forca=forca, raios=raios); z = F.z.reshape(F.H, F.ss, F.W, F.ss).mean((1, 3)); return [a, n, o, z]


def _w8(x): return np.uint8(np.clip(x, 0, 1) * 255 + .5)


def grava(q, base, q_cor=84, q_rel=86):
    """The files of one picture. The colour carries its contact shade and a breath of its roughness's dark (the page has no third picture)."""
    a, n, o, z = q; os.makedirs(os.path.dirname(base), exist_ok=True); m = o[..., 2:3]
    cor = a * (1 - (1 - o[..., 0:1]) * (.72 - .30 * m)); Image.fromarray(_w8(cor)).save(base + '.webp', quality=q_cor, method=6)
    Image.fromarray(_w8(np.stack([n[..., 0] * .5 + .5, n[..., 1] * .5 + .5, borra(m[..., 0], .6, False, False)], -1))).save(base + '-r.jpg', quality=q_rel, subsampling=0, optimize=True)
    Image.fromarray(_w8((z - Z0) / (Z1 - Z0))).resize((q[3].shape[1] // 2, q[3].shape[0] // 2), Image.LANCZOS).save(base + '-z.jpg', quality=82, optimize=True)
    return sum(os.path.getsize(base + e) for e in ('.webp', '-r.jpg', '-z.jpg'))


def olha(q, arq, tam=None):
    """An honest look at it: a flame at the left, embers at the right, the dark of a tavern."""
    os.makedirs(os.path.dirname(arq), exist_ok=True); return ver(q[:3], arq, luz=((-.55, .55, .60), 1.05, '#ffe2b8'), ceu=.26, fogo=((.80, -.30, .45), .40, '#ff9a4a'), tam=tam)


def banca(povo, faz, onde='cartas'):
    """The bench: makes what is asked, writes its files and its look."""
    pedidos = [a for a in sys.argv[1:] if not a.startswith('--')]; pasta = os.path.join(JOGO, 'arte', onde, povo); ras = os.path.join(RASCUNHO, povo)
    if '--folha' in sys.argv: return folha(povo, faz, onde)
    falta = [k for k in faz if not os.path.exists(os.path.join(pasta, k + '.webp'))]
    for k in pedidos or falta:
        t = time.time(); q = faz[k](); olha(q, os.path.join(ras, k + '.png'))
        if MEIO: print(f'{k}: só a olhada, a meio tamanho ({time.time() - t:.0f} s) → {os.path.join(ras, k + ".png")}', flush=True); continue
        b = grava(q, os.path.join(pasta, k)); np.savez_compressed(os.path.join(ras, k + '.npz'), a=np.uint8(q[0] * 255), n=np.int8(q[1] * 127), o=np.uint8(q[2] * 255)); print(f'{k}: {b / 1024:.0f} KB, {time.time() - t:.0f} s → {os.path.join(ras, k + ".png")}', flush=True)


def folha(povo, faz, onde='cartas', col=6, w=300):
    """All the looks in one sheet (what the critic sees first): are they one hand, and can each be told from the others at the size of a thumb?"""
    ras = os.path.join(RASCUNHO, povo); f = [os.path.join(ras, k + '.png') for k in faz]; f = [x for x in f if os.path.exists(x)]; h = int(w * ALTO / LARG); lin_ = (len(f) + col - 1) // col
    S = Image.new('RGB', (col * (w + 10) + 10, lin_ * (h + 10) + 10), '#15110d')
    for i, x in enumerate(f): S.paste(Image.open(x).convert('RGB').resize((w, h), Image.LANCZOS), (10 + (i % col) * (w + 10), 10 + (i // col) * (h + 10)))
    S.save(os.path.join(ras, 'folha.jpg'), quality=88); print(len(f), 'pinturas em', os.path.join(ras, 'folha.jpg'))
