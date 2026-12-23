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
#   $TAB_RASCUNHO/<povo>/<chave>.png     a look at it, lit from the side by a flame, and beside it the tablet at the size of a hand and of a thumb:
#                                        open it and judge it before anything else (<chave>-so.png is the picture alone)
# Two corners of the picture are hidden in the game: the medallion of the force takes the upper left (a disc of radius 0.10 m round x 0.06, y 0.83),
# the sign of the type the upper right (radius 0.045 round x 0.75, y 0.85). No face, no hand, nothing that matters goes there.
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


LUZ = dict(luz=((-.55, .55, .60), 1.05, '#ffe2b8'), ceu=.26, fogo=((.80, -.30, .45), .40, '#ff9a4a'))   # (a flame at the left, embers at the right, the dark of a tavern)


def olha(q, arq, cara=True):
    """An honest look at a picture; beside it, how it is met in the game: behind its frame, with the medallion of the force and the sign of the type
    over its two upper corners, at the size of a hand (200) and of a thumb (90). What cannot be told there is not told."""
    os.makedirs(os.path.dirname(arq), exist_ok=True); p = Image.fromarray(ver(q[:3], None, **LUZ))
    if not cara or p.size[0] * ALTO != p.size[1] * LARG: p.save(arq); return p
    p = p.resize((640, 720), Image.LANCZOS); S = Image.new('RGB', (640 + 230, 720), '#15110d'); S.paste(p, (0, 0)); y = 14
    for w in (200, 90): c = _cara(p, w); S.paste(c, (640 + (230 - w) // 2, y)); y += c.height + 18
    S.save(arq); return p


def _cara(p, w):
    """The picture as a tablet w pixels wide: a plain frame, the medallion, the sign, the two bands."""
    from PIL import ImageDraw; k = 4 * w / 1000; C = Image.new('RGB', (int(1000 * k), int(1400 * k)), '#3a2b1c'); d = ImageDraw.Draw(C); C.paste(p.resize((int(880 * k), int(990 * k)), Image.LANCZOS), (int(60 * k), int(60 * k)))
    d.rounded_rectangle([60 * k, 1060 * k, 940 * k, 1175 * k], 20 * k, '#caa86a'); d.rounded_rectangle([60 * k, 1195 * k, 940 * k, 1330 * k], 20 * k, '#6d5432')
    for x, y, r, c in ((125, 135, 108, '#d9b25c'), (885, 115, 46, '#8a6a3c')): d.ellipse([(x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k], c, '#241a10', int(9 * k))
    return C.resize((w, int(1.4 * w)), Image.LANCZOS)


# ------------------------------ the frame, the back, the medallion ------------------------------
JANELA = (.060, .350, .940, 1.340)                                    # (the window in the frame's own metres, y UP from the foot: a tablet is 1.0 × 1.4 of them)
NOME, PODER, PEDRA_RARA = (.060, .225, .940, .345), (.060, .065, .940, .210), (.500, .032, .024)   # (the plate of the name, the plate of the power; the gem: x, y, radius)


def nova_moldura(fundo='#c8b48a', seed=1, asp=.74):
    """The sheet of a frame or of a back: 1.0 × 1.4 m at 800 × 1120 pixels."""
    return Tela(1.0, 1.4, 800, 1120, fundo, 2, False, False, seed, asp)


def _masc(W, H, w, h, *formas):
    s = skia.Surface(W * 2, H * 2); c = s.getCanvas(); c.clear(skia.ColorBLACK); c.translate(0, H * 2); c.scale(W * 2 / w, -H * 2 / h)
    for f in formas: c.drawPath(f if isinstance(f, skia.Path) else mo.via(f), skia.Paint(AntiAlias=True, Color=skia.ColorWHITE))
    a = s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., 0].astype(np.float32) / 255; return a.reshape(H, 2, W, 2).mean((1, 3))


def grava_moldura(q, povo, janela=None, arde=(), sombra=.022, q_cor=84, q_rel=88):
    """arte/molduras/<povo>.webp, -r.jpg, -m.png. janela: the opening's outline (it may have its own shape, inside JANELA); arde: the outlines that glow when
    the tablet is lit — its grooves, its jewels; the shade the frame throws on the picture is made here from the opening."""
    a, n, o, z = q; J = _masc(800, 1120, 1., 1.4, janela if janela is not None else caixa(*JANELA)); A = _masc(800, 1120, 1., 1.4, *arde) if arde else np.zeros_like(J)
    F = np.roll(np.roll(1 - J, 7, 0), 5, 1); S = np.clip(borra(F, sombra * 800 * .5, False, False) * 1.25 + borra(F, 3, False, False) * .35, 0, 1) * J
    base = os.path.join(JOGO, 'arte', 'molduras', povo); os.makedirs(os.path.dirname(base), exist_ok=True); grava_dois(q, base, q_cor, q_rel); Image.fromarray(_w8(np.stack([J, A, S], -1))).save(base + '-m.png', optimize=True)
    ras = os.path.join(RASCUNHO, povo); os.makedirs(ras, exist_ok=True); p = ver(q[:3], None, **LUZ); v = p * (1 - J[..., None] * .92) + np.array([20, 16, 12]) * J[..., None] * .92; Image.fromarray(np.uint8(v)).save(os.path.join(ras, 'moldura.png'))
    return os.path.join(ras, 'moldura.png')


def grava_dois(q, base, q_cor=84, q_rel=88, alfa=None):
    """The colour and the relief of a thing that has no height map. alfa: its outline (H × W, 0…1), when it is not a rectangle."""
    a, n, o, z = q; os.makedirs(os.path.dirname(base), exist_ok=True); m = o[..., 2:3]; cor = _w8(a * (1 - (1 - o[..., 0:1]) * (.72 - .30 * m)))
    Image.fromarray(cor if alfa is None else np.dstack([cor, _w8(alfa)])).save(base + '.webp', quality=q_cor, method=6)
    Image.fromarray(_w8(np.stack([n[..., 0] * .5 + .5, n[..., 1] * .5 + .5, borra(m[..., 0], .6, False, False)], -1))).save(base + '-r.jpg', quality=q_rel, subsampling=0, optimize=True)


def grava_verso(q, povo):
    grava_dois(q, os.path.join(JOGO, 'arte', 'versos', povo)); ras = os.path.join(RASCUNHO, povo); os.makedirs(ras, exist_ok=True); return olha(q, os.path.join(ras, 'verso.png'), False)


def nova_medalha(fundo='#caa04a', seed=1):
    """The sheet of a medallion: 0.24 × 0.24 m at 256 × 256 pixels, its disc of radius 0.112 in the middle; its field, where the number stands, stays plain and dark or plain and light."""
    return Tela(.24, .24, 256, 256, fundo, 3, False, False, seed)


def grava_medalha(q, povo, contorno=None):
    grava_dois(q, os.path.join(JOGO, 'arte', 'medalhas', povo), 88, 90, _masc(256, 256, .24, .24, contorno if contorno is not None else bola(.12, .12, .112, n=96))); ras = os.path.join(RASCUNHO, povo); os.makedirs(ras, exist_ok=True); return olha(q, os.path.join(ras, 'medalha.png'), False)


def banca(povo, faz, onde='cartas'):
    """The bench: makes what is asked, writes its files and its look."""
    pedidos = [a for a in sys.argv[1:] if not a.startswith('--')]; pasta = os.path.join(JOGO, 'arte', onde, povo); ras = os.path.join(RASCUNHO, povo)
    if '--folha' in sys.argv: return folha(povo, faz, onde)
    falta = [k for k in faz if not os.path.exists(os.path.join(pasta, k + '.webp'))]
    for k in pedidos or falta:
        t = time.time(); q = faz[k](); p = olha(q, os.path.join(ras, k + '.png')); p.save(os.path.join(ras, k + '-so.png'))
        if MEIO: print(f'{k}: só a olhada, a meio tamanho ({time.time() - t:.0f} s) → {os.path.join(ras, k + ".png")}', flush=True); continue
        b = grava(q, os.path.join(pasta, k)); np.savez_compressed(os.path.join(ras, k + '.npz'), a=np.uint8(q[0] * 255), n=np.int8(q[1] * 127), o=np.uint8(q[2] * 255)); print(f'{k}: {b / 1024:.0f} KB, {time.time() - t:.0f} s → {os.path.join(ras, k + ".png")}', flush=True)


def folha(povo, faz, onde='cartas', col=6, w=300, nome='folha'):
    """All the looks in one sheet: are they one hand, and can each be told from the others?"""
    ras = os.path.join(RASCUNHO, povo); f = [os.path.join(ras, k + '-so.png') for k in faz]; f = [x for x in f if os.path.exists(x)]; h = int(w * ALTO / LARG); lin_ = (len(f) + col - 1) // col
    S = Image.new('RGB', (col * (w + 10) + 10, lin_ * (h + 10) + 10), '#15110d')
    for i, x in enumerate(f): S.paste(Image.open(x).convert('RGB').resize((w, h), Image.LANCZOS), (10 + (i % col) * (w + 10), 10 + (i // col) * (h + 10)))
    S.save(os.path.join(ras, nome + '.jpg'), quality=88); print(len(f), 'pinturas em', os.path.join(ras, nome + '.jpg'))
