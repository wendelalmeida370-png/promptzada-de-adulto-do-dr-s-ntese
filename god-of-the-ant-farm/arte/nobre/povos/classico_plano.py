# classico_plano: the flat art of the first cities' hall — «o salão do grifo» (planos/vitrine.md §9, vitrine-pecas.md §5): the strips
# in painted relief (the running spiral, the half rosettes, the bull heads and the shields), the gypsum, the painted floor and
# ceiling, and the frescoes: the griffins among the lilies, the bearers, the palm in its grotto, the octopus, the dolphins.
#   VENV/bin/python arte/nobre/povos/classico_plano.py [what …] [--pesa | --grava]
# CLASSICO_MEIO=1: half the size and one sample, a quick look (kept as <name>-meio.png only).
import itertools, os, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(AQUI)); sys.path.insert(0, AQUI)
from relevo import *
import skia
from math import pi, sin, cos, tau, atan2, hypot
from scipy import ndimage as nd
import motivos as mo
from motivos import curva, bez, fita, via
from afresco import marmore, veios, Mural
from oficina import Oficina, M
from pacote import Pacote
from cores import CLASSICO as K

VERM, CREME, AZUL, OCRE, PRETO, GESSO, ROSA, VERDE, CINZA, PEDRA = (K[k] for k in ('vermelho', 'creme', 'azul', 'ocre', 'preto', 'gesso', 'rosa', 'verde', 'cinza', 'pedra'))
OURO, L_FAIXA, MEIO = '#f0c674', 4.8, bool(os.environ.get('CLASSICO_MEIO'))
of = Oficina('classico', '#e8decb', '#b9a890', '#ddceb2', AZUL, OURO, .34, L_FAIXA); DIR = of.dir


# ------------------------------ the painter's sheet ------------------------------
class Tela:
    """Shapes painted one over the other in flat colour, in metres, y up — a figure, a clump of flowers —, and then laid on the wall in
    one go (assenta) as a brush lays them: an edge that wavers, a tone that is never even, the pigment gathered along the rim."""
    def __init__(s, F, linha=PRETO, larg=.0075):
        s.F = F; s.S = skia.Surface(F.nx, F.ny); s.c = s.S.getCanvas(); s.c.clear(skia.ColorTRANSPARENT); s.c.translate(0, F.ny); s.c.scale(F.px, -F.py); s.linha, s.larg = linha, larg; s.ouros = []

    def cor(s, h, a=1.): r = hexa(h); return skia.Paint(AntiAlias=True, Color=skia.Color(int(r[0] * 255 + .5), int(r[1] * 255 + .5), int(r[2] * 255 + .5), int(a * 255 + .5)))

    def em(s, x=0, y=0, k=1, vira=False, g=0):
        """with T.em(x, y, k, mirrored, turned): what is drawn is drawn there."""
        class C:
            def __enter__(_): s.c.save(); s.c.translate(x, y); s.c.rotate(np.degrees(g)); s.c.scale(-k if vira else k, k)
            def __exit__(_, *a): s.c.restore()
        return C()

    def corte(s, p):
        """with T.corte(path): only inside it."""
        class C:
            def __enter__(_): s.c.save(); s.c.clipPath(s.via(p), True)
            def __exit__(_, *a): s.c.restore()
        return C()

    def via(s, p): return p if isinstance(p, skia.Path) else via(p, True)

    def f(s, p, cor, linha=True, larg=None, a=1.):
        """A shape filled, with its outline (linha: its colour, True the sheet's own, None without)."""
        p = s.via(p); s.c.drawPath(p, s.cor(cor, a))
        if linha: q = s.cor(s.linha if linha is True else linha); q.setStyle(skia.Paint.kStroke_Style); q.setStrokeWidth(larg or s.larg); q.setStrokeJoin(skia.Paint.kRound_Join); q.setStrokeCap(skia.Paint.kRound_Cap); s.c.drawPath(p, q)
        return p

    def l(s, pts, w, cor=None, a=1.):
        """A line of the brush: w a width, or the widths along it."""
        s.c.drawPath(fita(pts, w, (0, 0) if np.ndim(w) else (1, 1)), s.cor(cor or s.linha, a)); return s

    def lava(s, p, cor, a=.5, r=.03):
        """A wash with a soft edge (inside a corte: the shade of a side)."""
        q = s.cor(cor, a); q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, r)); s.c.drawPath(s.via(p), q); return s

    def d(s, x, y, r, cor, linha=None, larg=None): p = skia.Path(); p.addCircle(float(x), float(y), float(r)); return s.f(p, cor, linha, larg)

    def assenta(s, vario=.13, treme=.0022, grosso=.00025, cobre=.985, ang=.5, borda=.30, seed=0):
        F = s.F; a = s.S.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType); L, C = np.any(a[..., 3], 1).nonzero()[0], np.any(a[..., 3], 0).nonzero()[0]
        if not len(L): return np.zeros_like(F.z)
        m = 8; g = (slice(max(0, L[0] - m), min(F.ny, L[-1] + m)), slice(max(0, C[0] - m), min(F.nx, C[-1] + m))); a = a[g]; h, w = a.shape[:2]; al = a[..., 3].astype(np.float32) / 255; T = lin(np.arange(256, dtype=np.float32) / 255).astype(np.float32); c = T[a[..., :3]] * al[..., None]
        if treme:  # (the hand: every line wavers by a hair)
            r = lambda k: nd.zoom(np.random.default_rng(F.seed * 7 + seed * 3 + k).standard_normal((int(h / F.py / .045) + 4, int(w / F.px / .045) + 4)).astype(np.float32), 8, order=2); d = []
            for k in (0, 1): q = r(k); d.append(nd.map_coordinates(q, np.meshgrid(np.linspace(4, q.shape[0] - 5, h), np.linspace(4, q.shape[1] - 5, w), indexing='ij'), order=1) * treme * F.px * .7)
            yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); yy += d[0]; xx += d[1]; al = nd.map_coordinates(al, [yy, xx], order=1, mode='nearest'); c = np.stack([nd.map_coordinates(c[..., k], [yy, xx], order=1, mode='nearest') for k in range(3)], -1)
        b = F.pincel(.035, ang)[g]; n = F.__dict__.get('_nuvem'); n = F._nuvem = ruido(F.ny, F.nx, .22 * F.px, F.seed + 41, 3) if n is None else n; n = n[g]
        beira = np.clip(al - borra(al, .006 * F.px, False), 0, 1) * 2; tom = (1 + (b * .26 + n * .85) * vario) * (1 - beira * borda); k = np.clip(cobre + b * .03 - np.clip(n, 0, 1) * .03, 0, 1); ka = al * k
        F.c[g] = F.c[g] * (1 - ka[..., None]) + np.clip(c * (k * tom)[..., None], 0, 1); F.z[g] += al * grosso * (1 + b * .4); F.m[g] = np.where(ka > .5, 0, F.m[g]); m = np.zeros_like(F.z); m[g] = al; return m


def folha_doce(L, w, cai=.5, n=26):
    """A blade that rises and bends over: its line and widths, from the root (0, 0)."""
    t = np.linspace(0, 1, n); a = pi / 2 - cai * t ** 1.5 * 2; P = np.stack([np.cumsum(np.cos(a)), np.cumsum(np.sin(a))], 1) * L / n; return P, w * np.sin(np.clip(t * .93 + .07, 0, 1) * pi) ** .7 + 1e-5


# ------------------------------ what grows, flies and stands ------------------------------
def ondas_de(F, w):
    """The country behind everything: broad bands that roll — red earth, ochre, cream, and the red again above —, the same in the
    murals and in the tile, so a wall runs on from one to the other. They close at 3.5 m along and 3.8 m up."""
    X = (np.arange(F.nx) + .5) / F.px; Y = ((F.ny - np.arange(F.ny) - .5) / F.py)[:, None]; on = lambda y, A, f, q=.35: y + A * np.sin(tau * X / 3.5 + f) + A * q * np.sin(2 * tau * X / 3.5 + f * 1.7 + .6)
    y1, y2, y3 = on(1.02, .115, .4), on(1.93, .135, 2.1), on(3.36, .10, 3.6); cheio = np.ones_like(F.z); F.chapa(cheio, VERM, .05, vario=.17, cobre=1.08, passo=.012, grosso=.0001); px = F.py
    q = lambda a, b: np.clip(np.minimum(Y - a, b - Y) * px + .5, 0, 1).astype(np.float32)
    F.chapa(q(y1, y2), '#dcab52', .08, vario=.12, cobre=1.08, passo=.012, grosso=.0001); F.chapa(q(y2, y3), CREME, .05, vario=.075, cobre=1.08, passo=.012, grosso=.0001)
    for y, s in ((y1, 1), (y2, 1), (y3, -1)):  # (between one and the next: a cream line, a dark one, a thin one of blue)
        e = .008 * np.sin(tau * X * 4 / 3.5 + s) * .5; F.chapa(q(y - .034 + e, y + .030), '#f2e8d2', .05); F.chapa(q(y + .004 + e, y + .017), PRETO, .05); F.chapa(q(y - .052 + e, y - .034 + e), AZUL, .05); F.chapa(q(y - .110 + e, y - .098 + e), '#c98a3c' if s > 0 else '#7f2a1e', .05)
    return y1, y2, y3


def lirio(T, x, y, k, g=0., cor=VERM, est=OCRE, fecha=False, seed=0):
    """A lily seen from its side: the trumpet, the petals thrown back in curls, the stamens with their heavy heads."""
    r = np.random.default_rng(seed); claro = '#d98a6a' if cor == VERM else '#fffaf0' if cor == CREME else '#7fb0c4'
    with T.em(x, y, k, r.random() < .5, g):
        if fecha: T.f(curva([(0, 0), (-.16, .3), (-.13, .72), (0, 1.0), (.13, .72), (.16, .3)], 8, True), cor, True, .035); T.l([(0, .1), (.02, .85)], [.05, .02], claro); return
        for s, L in ((-1, .62), (1, .55)):
            p = np.vstack([curva([(0, .02), (s * .16, .45), (s * .36, .80), (s * L, .92), (s * (L + .18), .78)], 8), curva([(s * (L + .18), .78), (s * (L + .02), 1.04), (s * .34, 1.0), (s * .10, .62), (0, .2)], 8)]); T.f(p, cor, True, .035)
        for q, L in ((-.36, .52), (-.16, .66), (.06, .70), (.26, .60)): e = curva([(0, .5), (q * .5, .9), (q, .82 + L * .8)], 8); T.l(e, .026, T.linha); T.f(poe_oval(q + q * .2, .84 + L * .8, .095, .045, .4 - q), est, True, .022)
        T.f(np.vstack([curva([(0, -.02), (-.15, .34), (-.19, .72), (-.10, 1.14)], 8), curva([(-.10, 1.14), (.05, 1.02), (.12, 1.12), (.18, .70), (.13, .30), (0, -.02)], 8)]), cor, True, .035); T.l(curva([(0, .12), (-.02, .55), (-.03, .92)], 6), [.03, .055, .02], claro)


def poe_oval(x, y, a, b, g=0.): t = np.linspace(0, tau, 28, endpoint=False); return mo.poe(np.stack([a * np.cos(t), b * np.sin(t)], 1), x, y, g)


def touceira(T, x, y, H, n=3, cor=VERM, folha=VERDE, seed=0, est=OCRE, botoes=1):
    """A clump of lilies: blades arched from one root, stems between them each with its flowers."""
    r = np.random.default_rng(seed); escura = '#41603f'
    for i in np.argsort(-np.abs(np.linspace(-1, 1, 7))): a = np.linspace(-1, 1, 7)[i]; P, W = folha_doce(H * r.uniform(.50, .74), H * .036, a * r.uniform(.55, .95)); P = mo.poe(P, x + a * H * .035, y); T.f(fita(P, W, (0, 0)), folha if i % 2 else escura, True, .0045); T.l(P[2:-5], .0035, '#a9bd8c' if i % 2 else '#7f9a70')
    for i in range(n):
        a = (i - (n - 1) / 2) / max(1, (n - 1) / 2) if n > 1 else r.uniform(-.3, .3); L = H * (1 - .16 * abs(a)) * r.uniform(.90, 1.04); P = curva([(x, y), (x + a * H * .07, y + L * .45), (x + a * H * .22 + r.uniform(-.02, .02), y + L * .84)], 14); T.l(P, [H * .017, H * .012], '#41603f')
        t = P[-1] - P[-3]; g = atan2(t[1], t[0]) - pi / 2; k = H * .155; lirio(T, *P[-1], k, g - a * .12, cor, est, False, seed * 11 + i)
        for q, s in ((.80, 1), (.66, -1))[:botoes + (i % 2)]: j = int(q * (len(P) - 1)); b = P[j]; e = b + np.array([s * H * .055, H * .035]); T.l(curva([b, b + [s * H * .035, H * .008], e], 5), H * .008, '#41603f'); lirio(T, *e, k * (.62 if s > 0 else .75), g - s * .75, cor, est, s > 0, seed * 13 + i)


def papiro(T, x, y, H, n=3, seed=0, cor=AZUL):
    r = np.random.default_rng(seed)
    for a in (-.9, .8, -.4, .45): P, W = folha_doce(H * r.uniform(.34, .5), H * .032, a); T.f(fita(mo.poe(P, x, y), W, (0, 0)), VERDE if a > 0 else '#41603f', True, .0045)
    for i in range(n):
        a = (i - (n - 1) / 2) / max(1, (n - 1) / 2); L = H * r.uniform(.82, 1.0) * (1 - .18 * abs(a)); P = curva([(x, y), (x + a * H * .05, y + L * .5), (x + a * H * .20, y + L)], 14); T.l(P, [H * .016, H * .011], '#41603f'); t = P[-1] - P[-3]
        with T.em(*P[-1], H * .15, False, atan2(t[1], t[0]) - pi / 2):
            q = [(sin(b) * .95, .16 + cos(b) * .92) for b in np.linspace(-1.12, 1.12, 13)]; T.f(np.vstack([[(-.07, 0)], q, [(.07, 0)]]), cor, True, .04)
            for b in np.linspace(-1.0, 1.0, 9): T.l([(sin(b) * .12, .1), (sin(b) * .90, .16 + cos(b) * .86)], [.02, .05], '#efe3c8')
            for b in np.linspace(-1.08, 1.08, 13): T.d(sin(b) * 1.0, .16 + cos(b) * .97, .058, OCRE, True, .025)
            T.f(curva([(-.09, -.02), (-.34, .26), (-.12, .30), (0, .44), (.12, .30), (.34, .26), (.09, -.02)], 6, True), VERDE, True, .035)


def andorinha(T, x, y, k, g=0., vira=False, asa=0.):
    """A swallow on the wing: the slim body, the two long wings, the streamers of the tail, the red throat."""
    with T.em(x, y, k, vira, g):
        ln = .018
        def ala(ox, oy, a, L, cor, frente):
            with T.em(ox, oy, L, False, a):
                T.f(np.vstack([curva([(.0, .10), (.30, .20), (.70, .12), (1.22, -.10)], 8), curva([(1.22, -.10), (.80, -.10), (.45, -.14), (.12, -.17), (-.12, -.06)], 8)]), cor, True, ln / L)
                for i in range(8): q = i / 7; T.l(curva([(.10 + q * .16, .02 + .05 * q), (.36 + .25 * q, -.03 + .03 * q), (.16 + 1.0 * q, -.15 + .05 * q)], 5), [.010, .014, .003], '#8fb4c2' if frente else '#5d86a0')
                T.l(curva([(.02, .06), (.34, .14), (.80, .07)], 6), .022, '#8fb4c2')
        for s in (1, -1): T.f(np.vstack([curva([(-.30, .02), (-.62, .06 * s + .01), (-1.02, .15 * s + .03), (-1.42, .30 * s + .02)], 8), curva([(-1.42, .30 * s + .02), (-.98, .10 * s + .01), (-.60, -.03 * s), (-.30, -.02)], 8)]), '#1f3f56', True, ln)
        ala(.10, .06, 1.98 + asa, .86, '#28566f', False)
        T.f(curva([(.60, .055), (.47, .13), (.30, .135), (.0, .12), (-.34, .03), (-.36, -.02), (-.05, -.12), (.25, -.105), (.44, -.03), (.53, .02)], 8, True), '#2b5b76', True, ln)
        T.f(np.vstack([curva([(.44, .0), (.25, .0), (.0, -.02), (-.30, -.01)], 6), curva([(-.30, -.01), (-.05, -.12), (.25, -.105), (.44, -.03)], 6)]), '#f3ead8', None); T.f(curva([(.56, .045), (.44, .055), (.33, -.0), (.36, -.075), (.47, -.02)], 6, True), VERM, None); T.f([(.585, .075), (.71, .035), (.57, .03)], PRETO, None); T.d(.485, .085, .026, '#f3ead8'); T.d(.49, .085, .015, PRETO)
        ala(.12, .03, 2.75 + asa, 1.0, '#2e6c8e', True)


CORES_PEDRA = [('#e6d6b4', '#c98a3c'), ('#6f9aab', '#2e6c8e'), ('#d39a86', '#a63a2a'), ('#e0b566', '#a8702c'), ('#8d8a84', '#3a3835')]


def lobo(T, r, w, h, c1, c2, OU=None):
    """One lobe of painted rock, its foot on y = 0: rings of its own colour, veins."""
    q = [(-.62, 0), (-.56, .42 * h / w), (-.36, .80 * h / w), (-.05 + r.uniform(-.1, .1), h / w), (.28, .84 * h / w), (.52, .50 * h / w), (.62, 0)]; P = curva([(a * w, b * w * r.uniform(.94, 1.06)) for a, b in q], 8); P = np.vstack([P, [(P[-1, 0], -.3), (P[0, 0], -.3)]]); T.f(P, c1, True, .009); c = np.array([0, -.05])
    if OU: OU.c.drawPath(OU.via(P), skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kClear))  # (what it covers has no gold any more)
    with T.corte(P):
        for k, wd, cr in ((.86, .020, c2), (.70, .010, c2), (.54, .030, c2), (.34, .012, T.linha)): (OU if OU and k == .70 else T).l(c + (P[:-2] - c) * k, [wd * .5, wd, wd * .8, wd * 1.1, wd * .5], OURO if OU and k == .70 else cr)
        for _ in range(3): a = r.uniform(.4, 2.7); d = np.array([cos(a), sin(a)]); q0 = c + d * h * .35; T.l(curva([q0, q0 + d * h * .28 + r.normal(0, .02, 2), q0 + d * h * .62], 6), [.003, .010, .002], '#f6ecd8', .9)


def rochas(T, x0, x1, topo, base, seed=1, passo=.55, cores=None, OU=None):
    """Painted rock as these people paint it: lobes heaped one before the other, each ringed with bands of its own colour and veined."""
    r = np.random.default_rng(seed); cores = cores or CORES_PEDRA
    for fila in range(2):
        x = x0 - passo * (.6 - .3 * fila); i = int(r.integers(0, 5))
        while x < x1 + passo * .5:
            w = passo * r.uniform(.8, 1.45); h = (topo - base) * r.uniform(.72, 1.05) * (1 - .38 * fila); c1, c2 = cores[i % len(cores)]; i += 1 + int(r.integers(0, 2))
            with T.em(x, base), (OU or T).em(x if OU else 0, base if OU else 0): lobo(T, r, w, h, c1, c2, OU)
            x += w * r.uniform(.72, .95)


def grifo(T, OU, x, y, k, vira=False):
    """The griffin of the hall, seated and wingless: a lion's body, the neck an eagle's in blue plumage with the spiral on the shoulder, a
    collar of flowers, the peacock's crest that falls behind. OU: a second sheet, for what is gold. 2.9 high, looking to +x."""
    PELO, SOMBRA, LUZ, L2 = '#f1e2c0', '#c99a5c', '#fff8e6', '#5a3a26'
    for S in (T, OU): S.c.save(); S.c.translate(x, y); S.c.scale(-k if vira else k, k)
    sm = lambda p, m=9: curva(p, m)
    def pata(S, ox, cor, L=.40):  # (a paw flat on the ground, its toes and claws; ox: its heel)
        P = np.vstack([sm([(ox, .20), (ox + .12, .215), (ox + L * .62, .175), (ox + L * .93, .125), (ox + L, .055), (ox + L * .93, .0)], 6), [(ox - .02, 0)]]); S.f(P, cor, True)
        for q in (.58, .74, .88): S.l(sm([(ox + L * q, .015), (ox + L * (q - .035), .07), (ox + L * (q + .01), .125)], 5), [.004, .010, .004])
        for q in (.70, .84, .97): S.f([(ox + L * q - .02, .035), (ox + L * q + .035, .012), (ox + L * q - .012, .004)], '#2a2220', None)
    # the tail, thrown up behind in one line, its tuft a bud
    cauda = sm([(-.52, .12), (-.86, .10), (-1.06, .36), (-.92, .72), (-.80, 1.02), (-.98, 1.32), (-1.20, 1.36)], 12); T.f(fita(cauda, [.115, .095, .080, .066, .054, .046]), PELO, True)
    for i in range(6, len(cauda) - 8, 5): a, b = cauda[i], cauda[i + 1]; t = (b - a) / hypot(*(b - a)); n = np.array([-t[1], t[0]]); T.l([a + n * .034, a - n * .010], [.010, .003], SOMBRA)
    with T.em(-1.16, 1.36, 1, False, 1.45):
        for a in (-.55, .55, -.28, .28, 0): P, W = folha_doce(.27, .075, a * .8); T.f(fita(P, W, (0, 0)), AZUL if abs(a) > .4 else VERM if a else OCRE, True)
    # the far legs
    far = '#d9bd8c'; T.f(np.vstack([sm([(.62, 1.20), (.90, .98), (.93, .62), (.915, .30), (.93, .17)], 8), [(.76, .10)], sm([(.74, .20), (.73, .60), (.60, .95), (.48, 1.1)], 8)]), far, True); pata(T, .765, far, .36); T.f(np.vstack([sm([(-.05, .28), (.25, .22), (.44, .20)], 5), [(.44, .02), (-.05, .02)]]), far, True); pata(T, .34, far, .34)
    # the trunk, from the neck to the rump, and the near foreleg in one line
    corpo = np.vstack([sm([(.14, 2.10), (.07, 1.84), (-.03, 1.56), (-.20, 1.22), (-.39, .88), (-.53, .55), (-.57, .24), (-.48, .02)], 9), [(-.10, .0)], sm([(.12, .30), (.22, .62), (.36, .84), (.485, .97)], 7), sm([(.515, .72), (.535, .42), (.560, .24), (.555, .17)], 7), [(.57, .0)], [(.75, .10)], sm([(.745, .20), (.735, .45), (.755, .78), (.80, 1.06), (.835, 1.32), (.81, 1.58), (.73, 1.80), (.64, 2.02)], 9)]); T.f(corpo, PELO, True, .011)
    with T.corte(corpo):
        T.lava(sm([(-.75, .1), (-.72, .7), (-.42, 1.3), (-.20, 1.62), (-.32, 1.10), (-.44, .5)], 8), SOMBRA, .55, .05); T.lava(sm([(.12, .28), (.30, .62), (.50, .94), (.36, 1.02), (.10, .78), (-.02, .5)], 8), SOMBRA, .60, .045); T.lava([(.50, .95), (.60, .95), (.62, .2), (.52, .2)], SOMBRA, .45, .03); T.lava(sm([(.74, 1.5), (.70, 1.1), (.66, .8), (.70, .3), (.60, .8), (.60, 1.3)], 6), LUZ, .9, .04)
        for q in range(4): T.l(sm([(.26 - q * .085, 1.10 - q * .02), (.18 - q * .10, .92 - q * .03), (.20 - q * .09, .72 - q * .05)], 6), [.003, .014, .003], SOMBRA)       # (the ribs)
        T.l(sm([(.50, 1.52), (.34, 1.40), (.30, 1.16), (.42, .98), (.53, .90)], 9), [.004, .017, .013, .006], L2); T.l(sm([(.74, 1.02), (.70, .80), (.70, .50)], 7), [.003, .010, .003], SOMBRA); T.l(sm([(.60, .86), (.61, .60), (.605, .36)], 7), [.003, .012, .003], SOMBRA)
        for i in range(11): X, Y = np.interp(i / 10, [0, .5, 1], [-.08, -.42, -.545]), np.interp(i / 10, [0, .5, 1], [1.42, .92, .40]); T.l([(X, Y), (X + .05, Y - .075)], [.013, .002], SOMBRA)
    pata(T, .56, PELO, .42)
    # the haunch, the shank folded under it, the long foot
    coxa = np.vstack([sm([(-.42, .82), (-.20, .93), (.04, .87), (.205, .70), (.215, .50), (.11, .34), (.01, .215)], 9), sm([(.12, .205), (.26, .19)], 4), [(.26, .02), (-.44, .02)], sm([(-.565, .20), (-.555, .50), (-.42, .82)], 8)]); T.f(coxa, PELO, None)
    with T.corte(coxa): T.lava(sm([(-.62, .1), (-.60, .7), (-.40, .5), (-.20, .22), (.0, .1)], 7), SOMBRA, .55, .05); T.lava(sm([(-.20, .92), (.06, .80), (.10, .55), (-.10, .70)], 7), LUZ, .9, .04); T.l(sm([(-.40, .24), (-.20, .30), (.02, .22)], 7), [.004, .013, .004], SOMBRA); [T.l(sm([(-.53 + .010 * i, .22 + .075 * i), (-.46 + .014 * i, .235 + .072 * i), (-.40 + .016 * i, .225 + .070 * i)], 5), [.010, .012, .002], SOMBRA) for i in range(8)]; [T.l(sm([(.20 - .006 * i * i, .56 + .055 * i), (.14 - .012 * i * i, .56 + .050 * i), (.09 - .014 * i * i, .53 + .046 * i)], 5), [.010, .010, .002], SOMBRA) for i in range(5)]
    T.l(sm([(-.44, .815), (-.20, .93), (.04, .87), (.205, .70), (.215, .50), (.11, .34), (.0, .215), (-.18, .20)], 10), [.004, .016, .015, .013, .004], L2); pata(T, .10, PELO, .44)
    E = np.vstack([sm([(-.36, .30), (-.375, .44), (-.33, .60)], 7)[:-1], mo.espiral(-.165, .60, .150, .024, pi, -1.9, 80)]); T.l(E, [.010, .038, .042, .038, .032], T.linha); T.l(E, [.003, .023, .027, .023, .018], AZUL); OU.d(-.165, .60, .024, OURO, None)  # (and a smaller one on the haunch)
    # the shoulder's spiral: the people's own sign on the beast, its line let run down the leg
    E = np.vstack([sm([(.66, .74), (.69, 1.00), (.665, 1.22)], 8)[:-1], mo.espiral(.45, 1.30, .215, .03, -.30, 2.2, 90)]); T.l(E, [.012, .050, .056, .052, .044], T.linha); T.l(E, [.004, .032, .038, .034, .026], AZUL); OU.d(.45, 1.30, .034, OURO, None)
    # the crest: plumes from the crown that rise and fall back over the neck, each opening in its eye, the last ones curled
    topo = np.array([.36, 2.72])
    for i in (8, 0, 7, 1, 6, 2, 5, 3, 4):
        q = i / 8; a = 1.42 + 1.42 * q; L = 1.02 - .12 * abs(q - .55) - .22 * (q < .1); cai = .62 + .35 * q; n = 30; t = np.linspace(0, 1, n); an = a + cai * t ** 1.5; P = np.stack([topo[0] - .13 * q + np.cumsum(np.cos(an)) * L / n, topo[1] - .10 * q + np.cumsum(np.sin(an)) * L / n], 1); u = P[-1] - P[-3]; u /= hypot(*u); g = atan2(u[1], u[0])
        for j in range(6, n - 1):  # (the vane: loose barbs, longer toward the eye)
            tt = P[j + 1 if j < n - 1 else j] - P[j]; tt /= hypot(*tt); nn = np.array([-tt[1], tt[0]]); k_ = .012 + .042 * (j / n) ** 1.6
            for sg in (1, -1): T.l(curva([P[j], P[j] + nn * sg * k_ * .7 + tt * k_ * .5, P[j] + nn * sg * k_ + tt * k_ * 1.5], 4), [.010, .009, .002], ('#1f4358', '#2e6c8e', '#5f95a8')[(j + i) % 3])
        T.l(P, [.024, .018, .012], T.linha); T.l(P, [.012, .008, .004], '#a9c9d2'); c = P[-1] + u * .055
        for A, B, d, cr in ((.115, .070, .0, '#1f4358'), (.092, .054, -.006, OCRE), (.066, .040, -.012, VERM), (.040, .026, -.018, '#1f4358')): T.f(mo.poe(curva([(-A, 0), (-A * .3, B * .9), (A * .55, B), (A, 0), (A * .55, -B), (-A * .3, -B * .9)], 6, True), c[0] + u[0] * d, c[1] + u[1] * d, g), cr, cr == '#1f4358' and A > .1, .007)
        OU.d(*(c - u * .018), .013, OURO)
    # the neck in rows of feathers, the collar of flowers, the head
    pesc = np.vstack([sm([(.17, 2.62), (.165, 2.40), (.155, 2.18), (.10, 1.96), (-.02, 1.70)], 8), sm([(.16, 1.62), (.40, 1.68), (.62, 1.67), (.80, 1.64)], 7), sm([(.765, 1.80), (.685, 1.98), (.605, 2.16), (.575, 2.34), (.61, 2.48)], 8)]); T.f(pesc, AZUL, True, .011)
    with T.corte(pesc):
        for j in range(18):
            Y = 1.60 + j * .056
            for i in range(-1, 16): X = -.10 + (i + .5 * (j % 2)) * .064; Yy = Y + .05 * sin((X + .1) * 3.2); q = np.stack([X + .035 * np.cos(np.linspace(pi, tau, 9)), Yy + .044 * np.sin(np.linspace(pi, tau, 9))], 1); T.f(np.vstack([q, [(X + .035, Yy + .04), (X - .035, Yy + .04)]]), (AZUL, '#3f7f9e', '#275a78')[(i + j) % 3], '#17303f', .006); T.l([(X, Yy + .02), (X, Yy - .034)], [.003, .008], '#9cc4cf')
        T.lava(sm([(.05, 2.6), (.06, 2.2), (-.08, 1.6), (.10, 1.7), (.24, 2.2)], 7), '#10222e', .6, .04)
    colar = sm([(-.045, 1.665), (.16, 1.595), (.40, 1.650), (.62, 1.640), (.815, 1.590)], 9); T.l(colar, [.10, .14, .14, .14, .10], T.linha); T.l(colar, [.08, .12, .12, .12, .08], CREME); em = lambda q: np.array([np.interp(q, np.linspace(0, 1, len(colar)), colar[:, k]) for k in (0, 1)])
    for i, q in enumerate(np.linspace(.06, .94, 9)): b = em(q); [T.d(b[0] + cos(a) * .031, b[1] + sin(a) * .031, .019, VERM if i % 2 else AZUL) for a in np.linspace(0, tau, 7)[:-1]]; OU.d(*b, .018, OURO)
    for q in (.050, -.050): T.l(colar[4:-4] + [0, q], .011, VERM)
    for i in range(13): T.f(curva(em((i + .5) / 13) + np.array([(-.020, -.068), (0, -.155), (.020, -.068)]), 6, True), AZUL if i % 2 else OCRE, True, .006)
    with T.em(.42 - .42 * .90, 2.56 - 2.40 * .90, .90), OU.em(.42 - .42 * .90, 2.56 - 2.40 * .90, .90):
        cab = np.vstack([sm([(.60, 2.20), (.46, 2.14), (.28, 2.19), (.15, 2.36), (.17, 2.54), (.33, 2.645), (.52, 2.63), (.66, 2.555)], 9), sm([(.68, 2.46), (.645, 2.36)], 4)]); T.f(cab, CREME, True, .011)
        with T.corte(cab):
            T.lava(sm([(.12, 2.3), (.28, 2.16), (.48, 2.08), (.60, 2.14), (.40, 2.26)], 7), SOMBRA, .7, .03); T.lava(sm([(.30, 2.62), (.50, 2.62), (.66, 2.54), (.50, 2.56)], 6), LUZ, .9, .02)
            for i in range(16): a, r_ = 2.6 + (i % 8) * .27, .16 + .075 * (i // 8); c = np.array([.44 + cos(a) * r_, 2.42 + sin(a) * r_]); T.l([c, c + np.array([cos(a - .5), sin(a - .5)]) * .055], [.013, .003], SOMBRA)
        # (the beak: a hook over the lower half, the mouth's line, the cere)
        T.f(np.vstack([sm([(.62, 2.315), (.70, 2.30), (.79, 2.262), (.845, 2.225)], 6), sm([(.80, 2.205), (.72, 2.215), (.61, 2.25)], 6)]), '#b8782c', True)
        T.f(np.vstack([sm([(.60, 2.545), (.74, 2.545), (.86, 2.485), (.935, 2.375), (.945, 2.24), (.905, 2.165)], 9), sm([(.895, 2.245), (.845, 2.30), (.76, 2.325), (.63, 2.33)], 7)]), OCRE, True, .011); T.l(sm([(.68, 2.505), (.78, 2.500), (.86, 2.43), (.905, 2.32)], 7), [.004, .020, .004], '#f3d38c'); T.f(poe_oval(.725, 2.445, .024, .010, .3), PRETO, None); T.f(np.vstack([sm([(.55, 2.612), (.64, 2.585), (.735, 2.548)], 5), sm([(.70, 2.50), (.672, 2.44), (.70, 2.36), (.735, 2.325)], 6), sm([(.655, 2.318), (.60, 2.335), (.632, 2.40), (.62, 2.48)], 6)]), '#c0653a', True)
        T.f(curva([(.40, 2.445), (.47, 2.488), (.56, 2.462), (.600, 2.405), (.535, 2.385), (.455, 2.400)], 6, True), '#fff8e6', True, .011); T.d(.520, 2.436, .032, PRETO); T.d(.531, 2.447, .009, '#fff8e6'); T.f(np.vstack([sm([(.27, 2.505), (.42, 2.575), (.56, 2.555), (.655, 2.455)], 7), sm([(.655, 2.455), (.56, 2.500), (.43, 2.525), (.27, 2.505)], 7)]), '#8a5a34', True, .010); T.l(sm([(.40, 2.44), (.33, 2.40), (.29, 2.33)], 5), [.012, .010, .003])
        T.l(sm([(.60, 2.33), (.50, 2.29), (.40, 2.21)], 6), [.010, .012, .003], VERM)
        T.f(np.vstack([sm([(.25, 2.585), (.13, 2.70), (.12, 2.87)], 6), sm([(.12, 2.87), (.25, 2.78), (.345, 2.635)], 6)]), PELO, True); T.l(sm([(.25, 2.63), (.18, 2.72), (.14, 2.82)], 4), [.022, .018, .004], '#c0654a')
    for S in (T, OU): S.c.restore()


def oira(F, OU):
    """What the gold sheet holds becomes leaf of gold on the wall."""
    a = OU.S.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., 3].astype(np.float32) / 255; F.pinta(a, OURO, 1, .36, 1); F.z += a * .0008; return a


def parede(w, h, W, H, seed, **k):
    m = 2 if MEIO else 1; F = Mural(w, h, W / m / w, CREME, 1, seed, W=W // m, H=H // m, **k); F.alma = np.broadcast_to(lin(hexa('#d6c8ab')), F.c.shape).astype(np.float32); return F


def lirios(P):
    """Two halves of 3.5 m, one each side of the throne: in each the griffin seated on the rocks, looking to the middle — clear of the grotto's frame, 2.6 m wide, that stands there."""
    w, h = 7.0, 3.8; F = parede(w, h, 2048, 1024, 11, em_x=False); ondas_de(F, w)
    T = Tela(F)   # what is far: the clumps behind, the birds
    for vira in (False, True):
        with T.em(w if vira else 0, 0, 1, vira):
            s = 20 * vira; touceira(T, .42, .30, 1.75 - .2 * vira, 3, CREME, seed=3 + s); papiro(T, 1.02 - .1 * vira, .34, 1.30 + .2 * vira, 3, 4 + s); touceira(T, 3.20, .28, 1.50 - .25 * vira, 2 + vira, CREME, seed=8 + s)
            for x, y, k, g, v, a in (((.40, 3.02, .33, .30, False, -.1), (.30, 2.30, .28, -.95, False, .25)) if not vira else ((.34, 2.86, .33, .55, False, .1), (.42, 2.18, .27, -.15, False, -.2))): andorinha(T, x, y, k, g, v, a)
    T.assenta(ang=.9, seed=1); T = Tela(F, larg=.009); OU = Tela(F)
    for vira in (False, True): grifo(T, OU, w - 1.42 if vira else 1.42, .33, .925, vira)
    T.assenta(vario=.11, ang=1.1, seed=2); oira(F, OU); T = Tela(F)
    rochas(T, 0, w, .40, 0, 21); T.assenta(ang=.2, seed=3); T = Tela(F)
    for vira in (False, True):
        with T.em(w if vira else 0, 0, 1, vira): touceira(T, .80, .05, 1.10, 3, VERM, seed=5); touceira(T, 1.62, .03, .62, 2, VERM, '#7d9460', seed=6); touceira(T, 3.05, .04, .84, 3, VERM, seed=7); papiro(T, .16, .04, .80, 2, 9)
    T.assenta(ang=.9, seed=4); F.tempo(.35, .12, .14, .8); F.r = np.where(F.m > .5, .42, np.clip(F.r, .5, 1))
    P.mural('lirios', 'lirios', (0, 0, 1, 1), (w, h)); P.mural('lirios-esq', 'lirios', (0, 0, .5, 1), (w / 2, h)); P.mural('lirios-dir', 'lirios', (.5, 0, 1, 1), (w / 2, h)); return F.assa(raios=(.004, .012))


# ------------------------------ the strips: painted relief ------------------------------
def forma(F, *ps): return F.mascara(lambda c, p: [c.drawPath(via(np.asarray(q, float), True), p) for q in ps])
def discos_(F, pts): return F.mascara(lambda c, p: [mo.disco(c, p, *q) for q in pts])
def barra(F, y0, y1, n, cores, alto=.008):
    """A fillet cut into short blocks of colour, each a small cushion."""
    u = F.w / n; F.pinta(F.faixa(y0, y1), PRETO, .8)
    for k, c in enumerate(cores): m = F.mascara(lambda q, p: [mo.ret(q, p, i * u + u * .06, y0, (i + 1) * u - u * .06, y1) for i in range(k, n, len(cores))]); F.poe(m, alto, 'redondo', min(.012, (y1 - y0) * .5), 'soma'); F.pinta(m, c, .97, .66)
def fio(F, y0, y1, cor=VERM): F.pinta(F.faixa(y0, y1), cor, .96, .66)


def rodape(ppm):
    F = of.tira(.24, 11, ppm); y, t = .178, .026; F.perfil([(0, .004), (.140, .004), (.146, .0), (.146, -.008), (.152, -.008)] + [(y + t * sin(a), -.008 + .026 * cos(a)) for a in np.linspace(-pi / 2, pi / 2, 22)] + [(.206, -.008), (.206, 0), (.232, 0), (.24, -.008)])
    c, r_ = marmore(F.ny, F.nx, F.px, cor='#565a60', veio='#a9a49a', nuvem='#44474d', seed=21, passo=.5, forca=.7, asp=.34, larg=.010, inclina=0); g = F.faixa(0, .146); F.c = np.where(g[..., None] > .5, c, F.c); F.r = np.where(g > .5, r_, F.r); F.pinta(F.faixa(.152, .204), VERM, .97, .60); n = 48; u = F.w / n  # (the torus: a red cord bound with slanting cream bands)
    m = forma(F, *[[(i * u, .150), (i * u + u * .30, .150), (i * u + u * .72, .206), (i * u + u * .42, .206)] for i in range(-1, n + 1)]); F.poe(m, .004, 'redondo', .010, 'soma'); F.pinta(m, CREME, .97, .6); m = forma(F, *[[(i * u + u * .50, .150), (i * u + u * .58, .150), (i * u + u, .206), (i * u + u * .92, .206)] for i in range(-1, n + 1)]); F.pinta(m, AZUL, .95, .6); return F


def espiral(ppm):
    F = of.tira(.30, 12, ppm); F.perfil([(0, 0), (.020, 0), (.020, .006), (.030, .006), (.030, -.012), (.270, -.012), (.270, .006), (.280, .006), (.280, 0), (.30, 0)]); g = (.034, .266); n = 20; u = F.w / n; cy = .15; F.pinta(F.faixa(.031, .269), AZUL, .96, .66); fio(F, .019, .030); fio(F, .270, .281)
    e = M(F, mo.espirais, F.w, *g, n, .0195, 1.50); b = [q for i in range(-1, n + 1) for q in ([((i + 1) * u - .046, g[0] - .002), ((i + 1) * u + .040, g[0] - .002), ((i + 1) * u - .012, g[0] + .066)], [((i + 1) * u - .040, g[1] + .002), ((i + 1) * u + .046, g[1] + .002), ((i + 1) * u + .012, g[1] - .066)])]; t = forma(F, *b) * (1 - np.clip(borra(e, .004 * F.px, True) * 3, 0, 1)); F.poe(t, .008, 'redondo', .014, 'soma'); F.pinta(t, VERM, .97, .62)
    F.poe(e, .015, 'cordao', .009, 'soma'); F.pinta(e, '#f3ead6', .98, .55); o = discos_(F, [(i * u + u / 2, cy, .021) for i in range(-1, n + 1)]); F.poe(o, .014, 'redondo', .018, 'sobre', .002); of.ouro(F, o); return F


def rosas(F, xs, y, R, cores, n=8, alto=.012, coracao=.24):
    """Rosettes with round petals in two crowns, and a boss of gold."""
    P = lambda r0, r1, a, k: curva([(cos(a + d) * q, sin(a + d) * q) for d, q in ((-k * .30, r0), (-k * .92, r0 + (r1 - r0) * .62), (-k * .62, r1 * .97), (0, r1 * 1.0), (k * .62, r1 * .97), (k * .92, r0 + (r1 - r0) * .62), (k * .30, r0))], 6, True); z0 = F.z.copy()
    for i, (r1, a0, c) in enumerate(((R, pi / n, cores[1]), (R * .86, 0, cores[0]))): m = forma(F, *[P(R * .18, r1, a0 + tau * j / n, pi / n) + [x, y] for x in xs for j in range(n)]); d = m > .5; F.c *= (1 - np.clip(borra(m, .004 * F.px, True) * 2, 0, 1) * (1 - m) * .35)[..., None]; F.z = np.where(d, z0 + (i + 1) * alto * .45 + F.secao(m, 'folha', R * .22) * alto, F.z); F.pinta(m, c, .97, .6); v = F.mascara(lambda c_, p: [c_.drawPath(fita([(x + cos(a) * R * .3, y + sin(a) * R * .3), (x + cos(a) * r1 * .74, y + sin(a) * r1 * .74)], [R * .015, R * .05]), p) for x in xs for a in a0 + tau * np.arange(n) / n]); F.cava(v * m, alto * .3, 'redondo', R * .02); F.pinta(v * m, cores[2], .75)
    o = discos_(F, [(x, y, R * coracao) for x in xs]); F.z = np.where(o > .5, z0 + alto * 1.5 + F.secao(o, 'redondo', R * coracao) * alto * 1.1, F.z); of.ouro(F, o); return F


def batente(ppm):
    F = of.tira(.30, 13, ppm); F.perfil([(0, .004), (.012, .008), (.034, .008), (.034, -.010), (.266, -.010), (.266, .008), (.288, .008), (.30, .004)]); F.pinta(F.faixa(.035, .265), VERM, .96, .66); barra(F, .010, .030, 96, (AZUL, CREME, OCRE)); barra(F, .270, .290, 96, (OCRE, CREME, AZUL)); n = 20; u = F.w / n
    rosas(F, [(i + .5) * u for i in range(-1, n + 1)], .15, .094, ('#f3ead6', '#a9c3c8', '#c98a3c'), 10); q = forma(F, *[[(i * u - .020, .15), (i * u, .118), (i * u + .020, .15), (i * u, .182)] for i in range(0, n + 1)]); F.poe(q, .008, 'chanfro', .014, 'soma'); F.pinta(q, AZUL, .97, .6); return F


def degrau(ppm):
    F = of.tira(.15, 14, ppm); F.perfil([(0, -.004), (.010, 0), (.022, 0), (.022, -.008), (.100, -.008), (.100, 0), (.112, 0)] + [(.131 + .019 * sin(a), .015 * cos(a)) for a in np.linspace(-pi / 2, pi / 2, 14)]); F.pinta(F.faixa(.022, .100), '#8f3324', .96, .55); o = M(F, mo.onda, F.w, .024, .098, 36); F.poe(o, .008, 'redondo', .012, 'soma'); F.pinta(o, '#f0e5cd', .98, .5); fio(F, .1005, .110, AZUL); return F


def borda_piso(ppm):
    """The floor's border, painted flat on polished plaster: waves between bands."""
    F = Mural(L_FAIXA, .30, 2048 / L_FAIXA, CREME, 2, 15, True, False, W=2048, H=int(round(.30 * ppm))); k = dict(cobre=1.08, passo=.012, grosso=.0001); fx = lambda a, b, c: F.chapa(F.faixa(a, b), c, .1, vario=.12, **k); F.chapa(np.ones_like(F.z), CREME, .1, vario=.08, **k); fx(0, .040, VERM); fx(.040, .048, PRETO); fx(.252, .260, PRETO); fx(.260, .30, OCRE)
    F.chapa(M(F, mo.onda, F.w, .052, .182, 24), AZUL, .3, vario=.12, **k); fx(.186, .192, PRETO); n = 64; u = F.w / n; F.chapa(forma(F, *[[(i * u, .194), ((i + 1) * u, .194), ((i + .5) * u, .250)] for i in range(-1, n + 1)]), VERM, .5, vario=.12, **k); F.chapa(discos_(F, [(i * u, .232, .010) for i in range(0, n + 1)]), AZUL, .5, **k); F.tempo(.2, .08, .0, .5); F.z *= .5; F.r = np.clip(F.r - .32, .30, 1); return F


def viga(ppm):
    F = of.tira(.30, 16, ppm); F.perfil([(0, -.012), (.014, -.002), (.044, -.002), (.044, -.008), (.256, -.008), (.256, -.002), (.286, -.002), (.30, -.012)]); F.pinta(np.ones_like(F.z), '#b8763c', 1, .62); F.pinta(F.faixa(.045, .255), '#efe3c8', .97, .66); barra(F, .016, .042, 60, (VERM, CREME, AZUL, CREME)); barra(F, .258, .284, 60, (AZUL, CREME, VERM, CREME)); n = 16; u = F.w / n; z = lambda x, y, a, b: [(x - a, y), (x, y - b), (x + a, y), (x, y + b)]
    q = forma(F, *[z((i + .5) * u, .15, u * .485, .100) for i in range(-1, n + 1)]); F.poe(q, .006, 'chanfro', .008, 'soma'); F.pinta(q, VERM, .97, .62); q2 = forma(F, *[z((i + .5) * u, .15, u * .34, .070) for i in range(-1, n + 1)]); F.poe(q2, .005, 'chanfro', .008, 'soma'); F.pinta(q2, '#f3ead6', .98, .6); q3 = forma(F, *[z((i + .5) * u, .15, u * .21, .043) for i in range(-1, n + 1)]); F.poe(q3, .006, 'chanfro', .012, 'soma'); F.pinta(q3, AZUL, .97, .6)
    t = discos_(F, [(i * u, y, .020) for i in range(0, n + 1) for y in (.076, .224)]); F.poe(t, .008, 'redondo', .018, 'soma'); F.pinta(t, OCRE, .97, .6); o = discos_(F, [((i + .5) * u, .15, .013) for i in range(-1, n + 1)]); F.poe(o, .006, 'redondo', .012, 'soma'); F.pinta(o, OCRE, 1, .6); return F


def moldura(ppm):
    F = of.tira(.12, 17, ppm); F.perfil([(0, 0), (.016, 0), (.016, -.004)] + [(.050 + .034 * sin(a), -.004 + .022 * cos(a)) for a in np.linspace(-pi / 2, pi / 2, 18)] + [(.084, .002), (.108, .004), (.12, 0)]); fio(F, .086, .106, VERM); n = 60; u = F.w / n
    for k, c in enumerate((AZUL, '#f0e5cd', VERM, '#f0e5cd')): m = forma(F, *[[(i * u + .003, .017), ((i + 1) * u - .003, .017), ((i + 1) * u - .003, .083), (i * u + .003, .083)] for i in range(k, n, 4)]); F.poe(m, .005, 'redondo', .010, 'soma'); F.pinta(m, c, .97, .6)
    return F


def rosetas(ppm):
    """The old frieze of these halls: upright bars, and against each the halves of two great rosettes, turned from one another."""
    H = .70; F = of.tira(H, 18, ppm); F.perfil([(0, 0), (.030, 0), (.030, .012), (.062, .012), (.062, -.020), (.638, -.020), (.638, .012), (.670, .012), (.670, 0), (.70, 0)]); F.pinta(F.faixa(.063, .637), '#cfd9d6', .96, .7); fio(F, .030, .062); fio(F, .638, .670); n = 6; u = F.w / n; y = .35; z0 = F.z.copy(); xs = [i * u + u / 2 for i in range(-1, n + 1)]
    def meia(r0, r1, sg, x, m, k): 
        out = []
        for j in range(m): a0, a1 = -pi / 2 + pi * j / m, -pi / 2 + pi * (j + 1) / m; d = (a1 - a0) * (1 - k) / 2; a = np.linspace(a0 + d, a1 - d, 7); E = lambda q, a_: np.stack([x + sg * np.cos(a_) * q * .275, y + np.sin(a_) * q * .272], 1); b = np.linspace(0, pi, 7); out.append(np.vstack([E(r0, a[::-1]), E(r1 - (r1 - r0) * .22, a[:1]), np.stack([x + sg * np.cos(a) * (r1 - (r1 - r0) * .22 * (1 - np.sin(b))) * .275, y + np.sin(a) * (r1 - (r1 - r0) * .22 * (1 - np.sin(b))) * .272], 1), E(r1 - (r1 - r0) * .22, a[-1:])]))
        return out
    lados = [(x + sg * .118, sg) for x in xs for sg in (1, -1)]; arco = lambda q: forma(F, *[np.stack([x + sg * np.cos(a) * q * .275, y + np.sin(a) * q * .272], 1) for x, sg in lados for a in (np.linspace(-pi / 2, pi / 2, 40),)])
    d = arco(1.0); F.z = np.where(d > .5, z0 + .012 + F.secao(d, 'redondo', .020) * .010, F.z); F.pinta(d, AZUL, .97, .64); m = forma(F, *[p for x, sg in lados for p in meia(.62, .955, sg, x, 9, .90)]); F.poe(m, .013, 'folha', .022, 'soma'); F.pinta(m, '#f3ead6', .98, .58)
    d = arco(.60); F.z = np.where(d > .5, z0 + .026 + F.secao(d, 'redondo', .016) * .008, F.z); F.pinta(d, VERM, .97, .62); m = forma(F, *[p for x, sg in lados for p in meia(.40, .56, sg, x, 11, .72)]); F.poe(m, .008, 'redondo', .010, 'soma'); F.pinta(m, OCRE, .97, .6); d = arco(.35); F.z = np.where(d > .5, z0 + .036 + F.secao(d, 'redondo', .060) * .016, F.z); of.ouro(F, d)
    for k, (dx, c) in enumerate(((-.074, VERM), (0, '#f3ead6'), (.074, VERM))): m = forma(F, *[[(x + dx - .034, .064), (x + dx + .034, .064), (x + dx + .034, .636), (x + dx - .034, .636)] for x in xs]); F.z = np.where(m > .5, z0 + .022 + F.secao(m, 'redondo', .022) * .014, F.z); F.pinta(m, c, .97, .62)
    q = F.mascara(lambda c, p: [c.drawPath(fita(mo.espiral(x, .064 + .572 * (j + .5) / 9, .024, .006, 0, 1.5, 26), .0085), p) for x in xs for j in range(9)]); F.poe(q, .004, 'cordao', .004, 'soma'); F.pinta(q, AZUL, .97)
    lo = [(i * u, y) for i in range(0, n + 1)]; q = forma(F, *[[(x, y0 - .070), (x + .040, y0), (x, y0 + .070), (x - .040, y0)] for x, _ in lo for y0 in (.14, .56)]); F.poe(q, .012, 'chanfro', .020, 'soma'); F.pinta(q, VERM, .97, .62); return F


def doce(F, m, jeito, larg): return borra(F.secao(m, jeito, larg), .0045 * F.px, True)  # (a dome as a thumb leaves it: no crease down its middle)


def touro_(F, x, y, k, pelo, mancha, z0):
    """A bull's head from the front, in deep relief: the horns that rise and turn in, the ears, the brow with its curls, the rosette of gold."""
    S = lambda P: np.vstack([P, (np.asarray(P) * [-1, 1])[::-1]]) * k + [x, y]; po = lambda m, base, alto, larg, cor, a=.62, jeito='redondo': (setattr(F, 'z', np.where(m > .5, np.maximum(F.z if base is None else z0 + base, z0 + (base or 0)) + doce(F, m, jeito, larg * k) * alto * k, F.z)), F.pinta(m, cor, .98, a)); esc = lambda m, r, a: setattr(F, 'c', F.c * (1 - np.clip(borra(m, r * F.px, True) * 1.7, 0, 1) * (1 - m) * a)[..., None])
    ch = [curva([(sg * .13, .20), (sg * .27, .26), (sg * .37, .38), (sg * .355, .54), (sg * .27, .66)], 10) * k + [x, y] for sg in (1, -1)]; m = F.mascara(lambda c, p: [c.drawPath(fita(q, np.array([.105, .10, .085, .055, .012]) * k, (0, 0)), p) for q in ch]); esc(m, .016, .45); po(m, .012, .060, .050, '#efe4cb', .42); t = m * F.mascara(lambda c, p: [mo.disco(c, p, *(q[-1] - [0, .02 * k]), .125 * k) for q in ch]); of.ouro(F, t); a = F.mascara(lambda c, p: [c.drawPath(fita(q[10:14], .12 * k, (0, 0)), p) for q in ch]) * m; F.pinta(a, VERM, .9)
    m = forma(F, *[curva([(sg * .15, .16), (sg * .27, .185), (sg * .395, .13), (sg * .36, .055), (sg * .24, .045), (sg * .15, .09)], 6, True) * k + [x, y] for sg in (1, -1)]); esc(m, .012, .4); po(m, .008, .034, .040, pelo); q = forma(F, *[curva([(sg * .21, .135), (sg * .29, .150), (sg * .365, .120), (sg * .33, .085), (sg * .24, .085)], 6, True) * k + [x, y] for sg in (1, -1)]); F.cava(q, .020 * k, 'suave', .02 * k); F.pinta(q, '#c98a78', .9)
    m = forma(F, S(curva([(0, .285), (.10, .285), (.175, .225), (.190, .10), (.155, -.04), (.112, -.18), (.118, -.27), (.095, -.345), (0, -.365)], 8))); esc(m, .020, .5); po(m, .020, .075, .115, pelo)
    q = forma(F, *[curva([(sg * .135, .015), (sg * .150, -.03), (sg * .118, -.15), (sg * .090, -.17), (sg * .078, -.10), (sg * .090, -.02)], 6, True) * k + [x, y] for sg in (1, -1)]); F.cava(q, .020 * k, 'suave', .035 * k); F.c *= (1 - .22 * np.clip(borra(q, .010 * F.px, True), 0, 1))[..., None]  # (the hollow of the cheek, under the eye)
    q = F.mascara(lambda c, p: [c.drawPath(fita(curva([(sg * .070, .062), (sg * .110, .102), (sg * .160, .108), (sg * .186, .080)], 8) * k + [x, y], .030 * k), p) for sg in (1, -1)]); F.poe(q, .014 * k, 'redondo', .015 * k, 'soma')  # (the brow over it)
    q = forma(F, S(curva([(0, .10), (.055, .02), (.060, -.12), (.05, -.20), (0, -.21)], 6))); F.poe(q, .016 * k, 'suave', .05 * k, 'soma'); F.pinta(q, mancha, .92); q = forma(F, S(curva([(0, -.185), (.085, -.195), (.112, -.27), (.088, -.338), (0, -.355)], 7))); F.poe(q, .024 * k, 'redondo', .05 * k, 'soma'); F.pinta(q, '#b98f80', .95, .5)
    q = forma(F, *[curva([(sg * .030, -.245), (sg * .058, -.228), (sg * .085, -.245), (sg * .062, -.275)], 6, True) * k + [x, y] for sg in (1, -1)]); F.cava(q, .022 * k, 'suave', .014 * k); F.pinta(q, '#3a1d18', .9); q = F.mascara(lambda c, p: c.drawPath(fita(curva([(-.080, -.326), (-.040, -.318), (0, -.312), (.040, -.318), (.080, -.326)], 8) * k + [x, y], .007 * k), p)); F.cava(q, .010 * k, 'redondo', .005); F.pinta(q, '#3a1d18', .8)
    olho = lambda e: [curva([(sg * (.080 - e * .4), .044), (sg * .108, .074 + e * .9), (sg * .145, .080 + e * 1.1), (sg * (.170 + e * .7), .062), (sg * .138, .040 - e * .6), (sg * .10, .034 - e * .5)], 6, True) * k + [x, y] for sg in (1, -1)]; q = forma(F, *olho(.018)); F.poe(q, .016 * k, 'redondo', .02 * k, 'soma'); F.pinta(q, PRETO, .9); q = forma(F, *olho(0)); F.poe(q, .008 * k, 'redondo', .02 * k, 'soma'); F.pinta(q, '#d8c39c', 1, .3); q = q * discos_(F, [(x + sg * .128 * k, y + .060 * k, .031 * k) for sg in (1, -1)]); F.pinta(q, '#3a1f17', 1, .2); q = q * discos_(F, [(x + sg * .128 * k, y + .062 * k, .016 * k) for sg in (1, -1)]); F.pinta(q, '#140b0a', 1, .2); q = discos_(F, [(x + sg * .121 * k, y + .070 * k, .006 * k) for sg in (1, -1)]); F.pinta(q, '#f2e6cc', 1, .2)
    cs = [(a * .052, .262 - .10 * a * a * .052, .029) for a in (-2.5, -1.5, -.5, .5, 1.5, 2.5)] + [(a * .052, .222 - .10 * a * a * .052, .026) for a in (-2, -1, 1, 2)]  # (the curls of the brow: coils like snails, never a letter)
    for u, v, R in cs: q = discos_(F, [(x + u * k, y + v * k, R * k)]); F.poe(q, .013 * k, 'redondo', .02 * k, 'soma'); F.pinta(q, '#a8764f' if pelo == '#efe2c6' else '#5a3024', .85); q = F.mascara(lambda c, p: c.drawCircle(float(x + u * k), float(y + v * k), float(R * .56 * k), mo.traca(p, .006 * k))); F.cava(q, .006 * k, 'redondo', .003); F.pinta(q, '#33190f', .6)
    z1 = float(np.max(np.where(discos_(F, [(x, y + .165 * k, .05 * k)]) > .5, F.z, -9))); R = .072 * k; q = F.mascara(lambda c, p: mo.roseta(c, p, x, y + .160 * k, R, 8)); F.z = np.where(q > .5, z1 + F.secao(q, 'folha', .012) * .010, F.z); of.ouro(F, q); q = discos_(F, [(x, y + .160 * k, R * .26)]); F.poe(q, .008, 'redondo', .012, 'soma'); F.pinta(q, VERM, 1, .5)


def oito(F, x, y, h, couro, manchas, z0, seed=1):
    """A shield like a figure of eight, taller than half a man: a hide stretched on its frame, the sewn rim, the ridge down its middle."""
    r_ = np.random.default_rng(seed); meio = h * .245; W = h * .300
    def P(q):
        t = np.linspace(-.72, pi + .72, 90); p = np.vstack([np.stack([np.cos(t) * W * q, np.sin(t) * (W * .87) * q + meio * 1.02], 1), np.stack([-np.cos(t) * W * q, -np.sin(t) * (W * .87) * q - meio * 1.02], 1)]); p = np.vstack([p, p[:1]]); g = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))]); u = np.linspace(0, g[-1], 401)[:-1]; return nd.gaussian_filter1d(np.stack([np.interp(u, g, p[:, k]) for k in (0, 1)], 1), 7, axis=0, mode='wrap') + [x, y]
    m = forma(F, P(1.)); F.c *= (1 - np.clip(borra(m, .020 * F.px, True) * 1.7, 0, 1) * (1 - m) * .5)[..., None]; F.z = np.where(m > .5, z0 + .014 + doce(F, m, 'redondo', .15) * .046, F.z); F.pinta(m, CREME, .98, .6); i_ = forma(F, P(.90)); F.cava(m * (1 - i_), .006, 'redondo', .008); F.pinta(i_, couro, .98, .58); v = F.mascara(lambda c, p: c.drawPath(mo.via(P(.905), True), mo.traca(p, .007))); F.cava(v, .005, 'redondo', .004); F.pinta(v, PRETO, .85)
    Q = P(.95); s_ = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(np.vstack([Q, Q[:1]]), axis=0).T))]); g = np.linspace(0, s_[-1], 63)[:-1]; C = np.stack([np.interp(g, s_, np.append(Q[:, j], Q[0, j])) for j in (0, 1)], 1); q = discos_(F, [(X, Y, .0085) for X, Y in C]); F.poe(q, .004, 'redondo', .008, 'soma'); F.pinta(q, VERM, .97)
    qs = []  # (the patches of the hide, like three-lobed clouds, some cut by the rim)
    for X, Y, t in ((-.62, .74, .23), (.50, 1.12, .20), (.60, .34, .19), (-.55, -.36, .21), (.52, -.70, .25), (-.42, -1.12, .18), (-.10, .20, .001)): f0 = r_.uniform(0, tau); b = np.linspace(0, tau, 40, endpoint=False); q_ = W * t * (1.28 + .34 * np.cos(3 * b + f0) + .10 * np.cos(2 * b)); qs.append(np.stack([x + X * W * .86 + np.cos(b) * q_, y + Y * h * .36 + np.sin(b) * q_ * 1.15], 1))
    q = forma(F, *qs) * i_; F.pinta(q, manchas, .97, .55); q = np.clip(borra(q, .004 * F.px, True) * 2, 0, 1) * (1 - q) * i_; F.pinta(q, '#f4ecd8', .55)
    q = forma(F, curva([(x, y - h * .435), (x - .022, y - h * .30), (x - .036, y), (x - .022, y + h * .30), (x, y + h * .435), (x + .022, y + h * .30), (x + .036, y), (x + .022, y - h * .30)], 8, True)); F.c *= (1 - np.clip(borra(q, .008 * F.px, True) * 1.6, 0, 1) * (1 - q) * .4)[..., None]; F.poe(q, .024, 'redondo', .024, 'soma'); F.pinta(q, '#d9a060', .98, .5)
    for Y in (-.30, 0, .30): b = discos_(F, [(x, y + Y * h, .030)]); F.poe(b, .010, 'redondo', .024, 'soma'); of.ouro(F, b)


def janela(F, x, larg, faz):
    """Work on a piece of the sheet, larg wide about x, as on a sheet of its own (a sixth of the work): faz(piece, where x is in it)."""
    a, b = int(max(0, (x - larg / 2) * F.px)), int(min(F.nx, (x + larg / 2) * F.px)); g = (slice(None), slice(a, b)); q = Folha((b - a) / F.px, F.h, F.px, 1, False, False, W=b - a, H=F.ny, seed=F.seed)
    for k in 'zcrm': setattr(q, k, getattr(F, k)[g].copy())
    faz(q, x - a / F.px)
    for k in 'zcrm': getattr(F, k)[g] = getattr(q, k)


def escudos(ppm):
    """The great frieze: bulls' heads and the shields hung between them, before a running spiral."""
    H = 1.30; F = of.tira(H, 19, ppm); F.perfil([(0, 0), (.026, 0), (.026, .014), (.060, .014), (.060, -.022), (1.240, -.022), (1.240, .014), (1.274, .014), (1.274, 0), (1.30, 0)]); F.pinta(F.faixa(.061, 1.239), '#f0e2c4', .97, .7); F.c *= (1 + ruido(F.ny, F.nx, .10 * F.px, 7, 3) * .06)[..., None]; fio(F, .026, .060); fio(F, 1.240, 1.274)
    y0, y1 = .455, .845; F.pinta(F.faixa(y0 - .045, y1 + .045), PRETO, .9, .7); F.pinta(F.faixa(y0 - .035, y1 + .035), '#f0e2c4', .97, .7); F.pinta(F.faixa(y0 - .012, y1 + .012), AZUL, .97, .66); n = 12; u = F.w / n; e = M(F, mo.espirais, F.w, y0, y1, n, .040, 1.62); F.poe(e, .012, 'cordao', .014, 'soma'); F.pinta(e, '#f3ead6', .98, .6); o = discos_(F, [(i * u + u / 2, .65, .034) for i in range(n) if i % 4 > 1]); F.poe(o, .010, 'redondo', .03, 'soma'); F.pinta(o, VERM, .97)
    z0 = -.010; cb = ((CREME, '#8a3a26', '#5a2c20'), ('#a8562e', CREME, 0), ('#8fa6aa', '#33424a', 0)); [janela(F, .36 + i * 1.6, .72, lambda q, x, i=i: oito(q, x, .65, 1.10, cb[i][0], cb[i][1], z0, 3 + i)) for i in range(3)]; ct = (('#a4482c', '#f0e2c8'), ('#efe2c6', '#a8562e'), ('#5c4038', '#efe2c6')); [janela(F, 1.16 + i * 1.6, .94, lambda q, x, i=i: touro_(q, x, .555, .98, ct[i][0], ct[i][1], z0)) for i in range(3)]; return F


def discos(ppm):
    F = of.tira(.40, 20, ppm); F.perfil([(0, 0), (.018, 0), (.018, .010), (.036, .010), (.036, -.016), (.364, -.016), (.364, .010), (.382, .010), (.382, 0), (.40, 0)]); F.pinta(F.faixa(.037, .363), '#d9ab62', .97, .7); fio(F, .018, .036); fio(F, .364, .382); n = 12; u = F.w / n; y = .20; z0 = F.z.copy(); R = .150; xs = [i * u + u / 2 for i in range(-1, n + 1)]; D_ = lambda q, sel=None: discos_(F, [(x, y, R * q) for i, x in enumerate(xs) if sel is None or i % 2 == sel])
    m = D_(1); F.c *= (1 - np.clip(borra(m, .018 * F.px, True) * 1.7, 0, 1) * (1 - m) * .5)[..., None]; F.z = np.where(m > .5, z0 + .030 + F.secao(m, 'redondo', .022) * .016, F.z); F.pinta(m, VERM, .97, .62)
    for q, c in ((.80, '#f3ead6'), (.66, AZUL)): d = D_(q); F.cava(d, .003, 'chanfro', .006); F.pinta(d, c, .98, .6)
    d = [(x + cos(a) * R * .73, y + sin(a) * R * .73, .0075) for x in xs for a in np.linspace(0, tau, 25)[:-1]]; q = discos_(F, d); F.poe(q, .004, 'redondo', .007, 'soma'); F.pinta(q, VERM, .97); rosas(F, xs[::2], y, R * .60, ('#f3ead6', '#e0b566', '#a63a2a'), 8, .008); rosas(F, xs[1::2], y, R * .60, ('#e0b566', '#f3ead6', '#a63a2a'), 12, .008, .30)
    q = forma(F, *[[(i * u - .022, .372 - .012), (i * u + .022, .360), (i * u, .27)] for i in range(0, n + 1)], *[[(i * u - .022, .040), (i * u + .022, .040), (i * u, .13)] for i in range(0, n + 1)]); F.poe(q * (1 - m), .010, 'redondo', .014, 'soma'); F.pinta(q * (1 - m), AZUL, .97, .62); return F


G_ = lambda f, *k: lambda ppm: of.acaba(f(ppm), *k)
def baixas(P): return of.empilha([('espiral', .30, G_(espiral)), ('batente', .30, G_(batente)), ('viga', .30, G_(viga)), ('borda-piso', .30, borda_piso), ('rodape', .24, G_(rodape)), ('degrau', .15, G_(degrau)), ('moldura', .12, G_(moldura))], 1024, L_FAIXA, 'baixas', P)
def altas(P): return of.empilha([('escudos', 1.30, G_(escudos, .35, .2)), ('rosetas', .70, G_(rosetas, .35, .2)), ('discos', .40, G_(discos, .35, .2))], 1024, L_FAIXA, 'altas', P)


# ------------------------------ what repeats: the walls, the floor, the ceiling ------------------------------
def gesso(P):
    """Gypsum from the hill, cut thin and rubbed smooth: honey in its clouds, veins that seem to lie under the surface."""
    L = 2.4; F = Folha(L, L, 1024 / L, 1, True, True, GESSO, .4, 61, W=1024, H=1024); c, r = marmore(F.ny, F.nx, F.px, cor='#eae2d3', veio='#b58d66', nuvem='#d8c9b0', seed=37, passo=.48, forca=.70, larg=.011, inclina=1, asp=.40, torto=.9, nuv=.95, falha=.62); c2, _ = marmore(F.ny, F.nx, F.px, cor='#eae2d3', veio='#f8f3e8', nuvem='#e2d8c4', seed=19, passo=.40, forca=.8, larg=.030, inclina=-1, torto=.8, nuv=.5); F.c = np.clip(np.sqrt(c * c2) * (1 + borra(ruido(F.ny, F.nx, .3 * F.px, 5, 3), 6, True, True) * .10)[..., None], 0, .80); F.r = np.clip(r + .07, .46, .66); F.z += ruido(F.ny, F.nx, .4 * F.px, 9, 2) * .0012; P.tile('gesso', 'gesso', (L, L)); return F.assa()


def ortostato(P):
    """The dado: three tall slabs of gypsum, each from another place in the bed, with their thin joints and a polished margin."""
    w, h = 3.3, 1.1; F = Folha(w, h, 1024 / w, 2, True, False, GESSO, .4, 62, W=1024, H=512); ny, nx = F.ny, F.nx; x = (np.arange(nx) + .5) / F.px; y = (ny - np.arange(ny) - .5) / F.py; k = (x // 1.1).astype(int); fx = x - k * 1.1
    for i, (c, v, n, s, p, inc) in enumerate((('#eae2d2', '#b08860', '#d9c8ab', 71, .52, 1), ('#e5dcca', '#a57a55', '#d3c0a2', 72, .60, -1), ('#ede6d8', '#bb9672', '#dfd0b6', 73, .48, 1))): c, r = marmore(ny, nx, F.px, cor=c, veio=v, nuvem=n, seed=s, passo=p, forca=.75, larg=.014, inclina=inc, torto=1., asp=.38, nuv=1., falha=.75); m = k == i; F.c[:, m] = np.minimum(c, .8)[:, m]; F.r[:, m] = r[:, m]
    d = np.minimum(np.minimum(fx, 1.1 - fx)[None], np.minimum(y, h - y)[:, None]); F.z += np.interp(d, [0, .003, .010, .050, .056], [-.010, -.006, 0, 0, -.003]).astype(np.float32); F.c *= np.interp(d, [0, .003, .007], [.40, .65, 1])[..., None]; F.z += np.array([0, .0016, -.001])[k][None] + ruido(ny, nx, .5 * F.px, 9, 2) * .002; F.r = np.clip(F.r + .07, .46, .68); F.gasta(k_po=.35, k_qu=.12); P.tile('ortostato', 'ortostato', (w, h)); return F.assa()


def ondas_fresco(P):
    """The rolling bands alone, for the walls the murals do not reach: it runs on from them at the same heights."""
    m = 2 if MEIO else 1; F = Mural(3.5, 3.8, 1024 / m / 3.5, CREME, 1, 17, True, True, W=1024 // m, H=1024 // m); F.alma = np.broadcast_to(lin(hexa('#d6c8ab')), F.c.shape).astype(np.float32); ondas_de(F, 3.5); F.tempo(.25, .10, .0, .8); F.r = np.clip(F.r, .5, 1); P.tile('ondas-fresco', 'ondas-fresco', (3.5, 3.8)); return F.assa(raios=(.004, .012))


def jardim(P):
    """The same country with its flowers and nobody in it: three clumps and the swallows over the painted rocks. It closes on itself, so it
    runs on behind a door or a window wherever they fall."""
    w, m = 3.5, 2 if MEIO else 1; F = Mural(w, 3.8, 1024 / m / w, CREME, 1, 19, True, True, W=1024 // m, H=1024 // m); F.alma = np.broadcast_to(lin(hexa('#d6c8ab')), F.c.shape).astype(np.float32); ondas_de(F, w); T = Tela(F)
    def fecha(f):
        for k in (-1, 0, 1):
            with T.em(k * w): f()
    def longe(): touceira(T, 1.42, .30, 1.62, 3, CREME, seed=31); papiro(T, 2.62, .30, 2.25, 3, 32); papiro(T, .16, .30, 1.35, 2, 36); andorinha(T, 1.34, 3.00, .27, .35, False, -.1); andorinha(T, 3.16, 2.88, .24, -.2, True, .15)
    def perto(): touceira(T, .72, .26, 2.35, 3, CREME, seed=33); touceira(T, 1.98, .26, 1.05, 3, VERM, seed=34); touceira(T, 3.16, .26, 1.55, 3, CREME, seed=35)
    fecha(longe); T.assenta(ang=.9, seed=1); T = Tela(F); fecha(perto); T.assenta(ang=.9, seed=2); T = Tela(F); fecha(lambda: rochas(T, .2, w - .1, .36, 0, 53, .42)); T.assenta(ang=.2, seed=3)
    F.tempo(.30, .11, .0, .8); F.r = np.clip(F.r, .5, 1); P.tile('jardim', 'jardim', (w, 3.8)); return F.assa(raios=(.004, .012))


def quadros(P):
    """The painted floor: eight painted squares, no two alike, chequered with eight of plain polished gypsum, between red lines."""
    L, u = 2.4, .6; F = Mural(L, L, 1024 / L, CREME, 1, 71, True, True, W=1024, H=1024); F.alma = np.broadcast_to(lin(hexa('#d6c8ab')), F.c.shape).astype(np.float32); T = Tela(F, larg=.006); A, C, V, O, B = '#4a86a2', '#eee0c2', '#b04a34', '#dcab52', '#a9c3c4'; q = u / 2
    def caixa(c): T.f([(0, 0), (u, 0), (u, u), (0, u)], c, None)
    def esp(): caixa(C); [T.d(q, q, q * k, c) for k, c in ((.90, A), (.78, C))]; T.l(mo.espiral(q, q, q * .70, .012, 0, 3.4, 160), .030, V)
    def esc(): caixa(A); [T.f(curva([(x - .06, y), (x - .055, y - .045), (x, y - .078), (x + .055, y - .045), (x + .06, y)], 6), (C, B)[(j + i) % 2], True) for j in range(8, -1, -1) for i in range(-1, 6) for x, y in ((i * .12 + .06 * (j % 2), .075 * j + .06),)]
    def zig(): caixa(C); [T.l([(i * .075 - .075, j * .12 + (.05 if i % 2 else -.02)) for i in range(11)], .038, (V, A, O)[j % 3]) for j in range(6)]
    def xad(): caixa(C); [T.f([(i * .1, j * .1), (i * .1 + .1, j * .1), (i * .1 + .1, j * .1 + .1), (i * .1, j * .1 + .1)], (O, V)[(i // 2 + j // 2) % 2], None) for i in range(6) for j in range(6) if (i + j) % 2]
    def ond(): caixa(B); [T.l(np.stack([np.linspace(-.02, .62, 60), j * .075 + .022 * np.sin(np.linspace(-.02, .62, 60) * tau / .2 + j % 2 * pi)], 1), .022, (C, A)[j % 2]) for j in range(10)]
    def red(): caixa(V); [T.f([(x, y - .066), (x + .066, y), (x, y + .066), (x - .066, y)], C, None) and T.d(x, y, .020, A) for i in range(5) for j in range(5) for x, y in ((i * .15, j * .15), (i * .15 + .075, j * .15 + .075))]
    def ros(): caixa(O); T.d(q, q, .265, V); [T.f(curva([(.05, 0), (.13, -.052), (.225, -.045), (.245, 0), (.225, .045), (.13, .052)], 6, True) @ np.array([[cos(a), sin(a)], [-sin(a), cos(a)]]) + [q, q], C, True) for a in np.linspace(0, tau, 11)[:-1]]; T.d(q, q, .055, A, True); T.d(q, q, .020, C)
    def qua(): [T.f([(k, k), (u - k, k), (u - k, u - k), (k, u - k)], c, None) for k, c in ((0, C), (.045, A), (.090, C), (.135, V), (.180, C), (.225, O))]
    def dia(): caixa(C); [T.f([(i * .1, 0), (i * .1 + .05, 0), (i * .1 + .65, .6), (i * .1 + .60, .6)], (A, V)[i % 2], None) for i in range(-7, 7)]
    def ped(): caixa('#c9c2b0'); r = np.random.default_rng(4); [T.l(np.stack([np.linspace(-.05, .65, 40), y + .10 * np.sin(np.linspace(0, 5, 40) + y * 7) + .02 * np.sin(np.linspace(0, 23, 40) + y * 40)], 1), [.004, .020 * r.uniform(.6, 1.6), .012, .004], c) for y, c in zip(np.linspace(-.08, .68, 13), (V, '#8d8a84', C, '#8d8a84', A, C) * 3)]
    def pon(): caixa(A); [T.d(i * .1 + .05, j * .1 + .05, .032, C) and T.d(i * .1 + .05, j * .1 + .05, .013, V) for i in range(6) for j in range(6)]
    def che(): caixa(O); [T.l([(-.02, j * .12 - .10), (q, j * .12 + .10), (.62, j * .12 - .10)], .042, (C, V)[j % 2]) for j in range(7)]
    def pei(): caixa(B); [T.l(curva([(x - .06, y + .01), (x, y - .015), (x + .06, y + .01)], 6), [.002, .008, .002], A) for x, y in ((.12, .30), (.46, .31), (.30, .53), (.10, .08), (.50, .07))]; peixe(T, .31, .42, .36, .06, A, False, C, O); peixe(T, .29, .18, .36, .06, V, True, C, O)
    def tre(): caixa(C); [T.f(curva([(.0, 0), (.11, .13), (.215, .10), (.245, 0), (.215, -.10), (.11, -.13)], 8, True) @ np.array([[cos(a), sin(a)], [-sin(a), cos(a)]]) + [q, q], c, True) for a, c in zip(np.arange(4) * pi / 2 + pi / 4, (V, A, V, A))]; T.d(q, q, .07, O, True); [T.d(x, y, .045, O) for x in (0, u) for y in (0, u)]
    def lir(): caixa(V); [T.l(fo, .012, '#5d7d55') for fo in (curva([(q, .04), (q + .01, .18), (q, .30)], 5), curva([(q, .05), (q - .07, .15), (q - .15, .20)], 5), curva([(q, .05), (q + .07, .15), (q + .15, .20)], 5))]; lirio(T, q, .29, .235, 0, C, O, seed=5); lirio(T, q - .15, .19, .16, .45, C, O, seed=6); lirio(T, q + .15, .19, .16, -.45, C, O, seed=7)
    def qes(): caixa(C); [T.l(mo.espiral(x, y, .125, .012, a, 1.9 * g, 70), .026, c) for x, y, a, g, c in ((.15, .15, 0, 1, A), (.45, .15, pi, -1, V), (.15, .45, 0, -1, V), (.45, .45, pi, 1, A))]
    def lis():  # (the plain ones: the slab's own clouds, a thin line inside it, a dot at each corner)
        caixa('#ded0b4' if next(vez) % 2 else '#e6dabf'); r = np.random.default_rng(next(vez) + 90); [T.lava(curva([(x + .11 * cos(a) * g, y + .06 * sin(a) * g) for a, g in zip(np.linspace(0, tau, 9)[:-1], r.uniform(.6, 1.3, 8))], 5, True), '#c9b394', .30, .03) for x, y in r.uniform(.08, .52, (4, 2))]
        T.l([(.075, .075), (u - .075, .075), (u - .075, u - .075), (.075, u - .075), (.075, .075)], .007, '#b9744f'); [T.d(x, y, .016, V) for x in (.075, u - .075) for y in (.075, u - .075)]
    vez = itertools.count()
    for i, linha in enumerate(((esp, lis, pei, lis), (lis, qua, lis, tre), (ros, lis, qes, lis), (lis, lir, lis, ond))):
        for j, d in enumerate(linha):
            with T.em(j * u, i * u), T.corte([(0, 0), (u, 0), (u, u), (0, u)]): d()
    for k in range(5): [T.l([a, b], w, c) for a, b in (((-.1, k * u), (L + .1, k * u)), ((k * u, -.1), (k * u, L + .1))) for w, c in ((.046, C), )]
    for k in range(5): [T.l([a, b], .020, '#8f3324') for a, b in (((-.1, k * u), (L + .1, k * u)), ((k * u, -.1), (k * u, L + .1)))]
    T.assenta(vario=.12, treme=0, ang=.4, seed=1); F.tempo(.25, .12, .0, .5); F.z *= .4; F.r = np.clip(F.r - .32, .30, 1); P.tile('quadros', 'quadros', (L, L)); return F.assa(raios=(.004, .012))


def teto_espiral(P):
    """The ceiling: spirals of four arms, every arm rolling out of one and into the next, a rosette in each space between."""
    L, u = 1.6, .4; F = Folha(L, L, 1024 / L, 1 if MEIO else 2, True, True, '#7fa9b8', .7, 81, W=1024, H=1024); n = 4; q = np.linspace(0, 1.004, 92); rr = .034 + (u / 2 - .034) * q; th = -tau * 1.0 * (1 - q); F.c *= (1 + ruido(F.ny, F.nx, .12 * F.px, 3, 3, wy=True) * .10)[..., None]
    A = [np.stack([i * u + np.cos(th + k * pi / 2) * rr, j * u + np.sin(th + k * pi / 2) * rr], 1) for i in range(n + 1) for j in range(n + 1) for k in range(4)]; e = F.mascara(lambda c, p: [c.drawPath(fita(a, [.021, .024, .026, .026], (1, 0)), p) for a in A]); F.poe(e, .013, 'cordao', .012, 'soma'); F.pinta(e, '#f3ead6', .98, .6); o = discos_(F, [(i * u, j * u, .046) for i in range(n + 1) for j in range(n + 1)]); F.poe(o, .014, 'redondo', .03, 'sobre', .010); F.pinta(o, VERM, .98, .6); o = discos_(F, [(i * u, j * u, .020) for i in range(n + 1) for j in range(n + 1)]); F.poe(o, .008, 'redondo', .018, 'soma'); of.ouro(F, o)
    xs = [((i + .5) * u, (j + .5) * u) for i in range(n) for j in range(n)]; z0 = F.z.copy()
    for par, c, al in ((0, '#e0b566', .010), (1, '#c25a42', .013)): m = F.mascara(lambda c_, p: [mo.roseta(c_, p, x, y, .092, 8, 0, par) for x, y in xs]) * (1 - e); F.z = np.where(m > .5, z0 + (.002, .006)[par] + F.secao(m, 'folha', .02) * al, F.z); F.pinta(m, c, .97, .62)
    m = discos_(F, [(x, y, .023) for x, y in xs]); F.poe(m, .010, 'redondo', .02, 'sobre', .017); F.pinta(m, '#f3ead6', .98, .6); F.mao(.0003, .02); F.gasta(k_po=.30, k_qu=.15); P.tile('teto-espiral', 'teto-espiral', (L, L)); return F.assa()


# ------------------------------ the bearers ------------------------------
CABELO, REFLEXO = '#231c1d', '#4a6b80'
PELES = [('#a85a34', '#7d3b22', '#c47a4c'), ('#c98a5e', '#9c5c38', '#dfa87e'), ('#8a4a2c', '#63301c', '#a8643e'), ('#dba67c', '#b0744c', '#eec49c')]


def fecha_(a, b): return np.vstack([a, np.asarray(b)[::-1]])


def bordado(T, P, w, tipo, c1, c2, c3=CREME):
    """A woven border along a line: its ground between two selvedges, and a run of small figures in it."""
    P = np.asarray(P, float); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); L = s[-1]; at = lambda d: np.array([np.interp(d, s, P[:, 0]), np.interp(d, s, P[:, 1])]); T.l(P, [w * 1.14] * 2, T.linha); T.l(P, [w] * 2, c1); n = max(3, int(round(L / (w * 1.05)))); u = L / n
    for i in range(n):
        d = (i + .5) * u; c = at(d); t = at(min(L, d + u * .3)) - at(max(0, d - u * .3)); t /= hypot(*t) + 1e-9; nn = np.array([-t[1], t[0]])
        if tipo == 'roseta': [T.d(*(c + (t * cos(a) + nn * sin(a)) * w * .22), w * .12, c2) for a in np.linspace(0, tau, 7)[:-1]]; T.d(*c, w * .11, c3)
        if tipo == 'dente': T.f([c - t * u * .5 - nn * w * .40, c + t * u * .5 - nn * w * .40, c + nn * w * .38], c2, None); T.d(*(c - nn * w * .18), w * .07, c3)
        if tipo == 'rede': T.f([c - t * u * .46, c + nn * w * .36, c + t * u * .46, c - nn * w * .36], c2, None); T.d(*c, w * .10, c3)
        if tipo == 'espiral': E = mo.espiral(0, 0, w * .33, w * .06, 0, 1.5, 26); T.l(np.array([c + t * e[0] + nn * e[1] for e in E]), w * .10, c2)
    for sg in (1, -1): Q = P + np.stack([-np.gradient(P[:, 1]), np.gradient(P[:, 0])], 1) / np.maximum(np.hypot(np.gradient(P[:, 0]), np.gradient(P[:, 1])), 1e-9)[:, None] * w * .46 * sg; T.l(Q, w * .09, c3)


def mao(T, x, y, g, pele, jeito='pega', vira=False, k=1.):
    """A hand at the wrist (x, y), the fingers along g: pega — closed on a shaft that runs across it —, palma — flat, holding up —, ponta — thumb and finger."""
    with T.em(x, y, k, vira, g):
        if jeito == 'palma':
            T.f(curva([(-.05, .085), (.12, .125), (.30, .10), (.52, .065), (.60, .03), (.54, .0), (.34, -.035), (.12, -.085), (-.05, -.085)], 6, True), pele[0], True, .022); T.l(curva([(.30, .02), (.44, .02), (.56, .02)], 5), .012, pele[1]); T.f(curva([(.06, .08), (.16, .19), (.30, .22), (.33, .175), (.22, .10)], 5, True), pele[0], True, .020)
        elif jeito == 'ponta':
            T.f(curva([(-.05, .08), (.14, .12), (.28, .06), (.26, -.10), (.10, -.12), (-.05, -.08)], 6, True), pele[0], True, .022)
            for q in (-.07, -.01): T.f(fita(curva([(.20, q), (.34, q - .06), (.30, q - .16)], 6), [.075, .068, .045]), pele[0], True, .016)
            T.f(fita(curva([(.16, .06), (.36, .11), (.52, .08)], 6), [.085, .070, .045]), pele[0], True, .018); T.f(fita(curva([(.06, .06), (.22, .02), (.42, .03)], 6), [.08, .075, .05]), pele[0], True, .018)
        else:
            T.f(curva([(-.05, .085), (.10, .14), (.27, .155), (.37, .10), (.38, -.06), (.30, -.155), (.12, -.13), (-.05, -.085)], 6, True), pele[0], True, .022)
            for q in (.075, .0, -.075): T.l(curva([(.17, q), (.28, q + .008), (.375, q - .005)], 5), .014, pele[1])
            T.f(fita(curva([(.05, .06), (.19, .115), (.24, .02)], 6), [.09, .085, .06]), pele[0], True, .018)


def braco(T, o, c, p, pele, manga=None, fim=.55, borda=None, larg=1., pulso=OCRE):
    """An arm from the shoulder o by the elbow c to the wrist p; manga: its sleeve's colour, down to fim of the upper arm."""
    o, c, p = (np.asarray(q, float) for q in (o, c, p)); P = np.vstack([o + (c - o) * np.linspace(0, .84, 7)[:, None], bez(o + (c - o) * .90, c, c, c + (p - c) * .12, 8), c + (p - c) * np.linspace(.2, 1, 9)[:, None]]); W = np.interp(np.linspace(0, 1, len(P)), [0, .16, .32, .47, .60, .72, 1], [.34, .36, .29, .245, .275, .25, .155]) * larg
    T.f(skia.Simplify(fita(P, W)), pele[0], True, .026); lado = np.sign((c - o)[0] * (p - c)[1] - (c - o)[1] * (p - c)[0]) or 1
    with T.corte(fita(P, W)): N = np.stack([-np.gradient(P[:, 1]), np.gradient(P[:, 0])], 1); N /= np.hypot(*N.T)[:, None]; T.lava(fita(P - N * W[:, None] * .36 * lado, W * .4), pele[1], .55, .04); T.lava(fita(P + N * W[:, None] * .25 * lado, W * .22), pele[2], .7, .03)
    if pulso: d = (p - c) / hypot(*(p - c)); n = np.array([-d[1], d[0]]); [T.l([p - d * q + n * .10, p - d * q - n * .10], [.055, .055], cr) for q, cr in ((.10, pulso), (.17, AZUL))]
    if manga:
        d = (c - o) / hypot(*(c - o)); n = np.array([-d[1], d[0]]); e = o + d * hypot(*(c - o)) * fim; m = np.vstack([curva([o - d * .34, o + n * .20 - d * .20, o + n * .27 + d * .22, e + n * .235], 5), curva([e - n * .235, o - n * .25 + d * .22, o - n * .20 - d * .20, o - d * .34], 5)]); T.f(m, manga, True, .026); bordado(T, [e + n * .225 - d * .07, e - n * .225 - d * .07], .13, 'dente', borda or VERM, OCRE)


def rosto(T, x, y, k, pele, vira=False, seed=0, cabelo='longo', fita_=VERM, enfeite=None, barba=False):
    """A head in profile as this people paints it: the long eye seen from before, the brow, the locks that run down like water."""
    r = np.random.default_rng(seed); n_ = r.uniform(-.02, .03)
    with T.em(x, y, k, vira):
        # the locks behind, down the back
        if cabelo == 'longo':
            for i, (x0, dx, L) in enumerate(((-.30, -.50, 1.75), (-.22, -.30, 1.95), (-.34, -.68, 1.42), (-.12, -.12, 1.80))):
                t = np.linspace(0, 1, 40); P = np.stack([x0 + dx * t ** .8 + .055 * np.sin(t * 15 + i * 1.7) * (.3 + t), .55 - L * t], 1); T.f(fita(P, [.20, .19, .16, .12, .03]), CABELO, None); T.l(P[3:-4] + [.02, 0], [.006, .022, .004], REFLEXO, .8)
        T.f(np.vstack([[(-.23, .36)], curva([(-.215, .1), (-.22, -.16), (-.36, -.32), (-.02, -.50), (.44, -.32), (.275, -.18), (.25, .05)], 7)]), pele[0], True, .022); T.lava([(.02, .08), (.30, .04), (.26, -.14), (.02, -.08)], pele[1], .6, .05)
        P = np.vstack([curva([(.10, .98), (.30, .90), (.40, .74), (.432, .60)], 6), curva([(.44, .555), (.50, .45), (.585 + n_, .355), (.575 + n_, .315), (.485, .305)], 6), curva([(.52, .275), (.525, .245), (.475, .222)], 4), curva([(.50, .205), (.495, .165), (.445, .145)], 4), curva([(.475, .105), (.465, .045), (.39, -.005), (.24, .035), (.08, .13), (-.02, .26), (-.15, .5), (-.10, .85), (.10, .98)], 7)]); T.f(P, pele[0], True, .024)
        with T.corte(P): T.lava(curva([(.05, .10), (.30, .0), (.46, .02), (.30, .12), (.12, .26)], 6, True), pele[1], .55, .045); T.lava(curva([(.24, .30), (.36, .30), (.36, .21), (.24, .21)], 6, True), '#b8503a', .38, .05); T.lava(curva([(.40, .7), (.46, .5), (.56, .36), (.44, .42)], 6, True), pele[2], .8, .03)
        T.l(curva([(.43, .222), (.49, .226), (.515, .24)], 4), [.018, .022, .008], '#6e2418'); T.f(curva([(.45, .262), (.52, .275), (.525, .245), (.47, .226)], 4, True), '#a8432e', None); T.f(curva([(.45, .212), (.50, .200), (.49, .165), (.45, .175)], 4, True), '#a8432e', None); T.l(curva([(.50, .375), (.475, .335), (.505, .312)], 4), .015, pele[1])
        T.f(curva([(.155, .525), (.24, .585), (.34, .575), (.405, .515), (.33, .475), (.24, .478)], 6, True), '#fbf3e2', None); T.d(.305, .528, .046, '#2a1a16'); T.d(.316, .540, .013, '#fbf3e2'); T.l(curva([(.05, .53), (.155, .528), (.24, .590), (.34, .580), (.415, .512)], 7), [.010, .024, .030, .026, .012]); T.l(curva([(.155, .522), (.24, .474), (.33, .470), (.40, .505)], 6), [.014, .014, .010]); T.l(curva([(.08, .655), (.22, .715), (.36, .69), (.425, .625)], 7), [.010, .034, .030, .012], CABELO)
        if barba: T.f(np.vstack([curva([(.02, .40), (.10, .24), (.30, .15), (.42, .135), (.47, .08)], 6), curva([(.52, -.06), (.44, -.34), (.30, -.30), (.10, -.06), (-.02, .16)], 7)]), CABELO, None); [T.l(curva([(.14 + i * .07, .10), (.20 + i * .07, -.04), (.30 + i * .04, -.18 - .02 * i)], 5), [.004, .016, .004], REFLEXO) for i in range(4)]
        # the hair: the cap, the curls over the brow, a lock before the ear
        top = np.vstack([curva([(.385, .80), (.33, .97), (.14, 1.09), (-.12, 1.07), (-.34, .90), (-.42, .62), (-.36, .34), (-.24, .20)], 8), curva([(-.10, .22), (-.03, .36), (-.045, .50), (.03, .66), (.20, .79), (.385, .80)], 7)]); T.f(top, CABELO, None)
        with T.corte(top):
            for i in range(7): q = i / 6; T.l(curva([(.30 - .06 * i, .84 + .02 * i), (.05 - .06 * i, .98 - .05 * i), (-.22 - .02 * i, .80 - .09 * i), (-.30 + .02 * i, .40 - .03 * i)], 8), [.004, .017, .004], REFLEXO, .85)
        if cabelo != 'curto':
            for i in range(4): e = (.36 - .13 * i, .86 + .10 * sin(i * 1.0 + .3)); E = mo.espiral(e[0], e[1] + .05, .075, .016, -pi / 2 + .4 * i, 1.35, 30); T.l(E, .050, CABELO); T.l(E, .012, REFLEXO)
            t = np.linspace(0, 1, 30); Q = np.stack([-.03 + .10 * t + .035 * np.sin(t * 13), .46 - 1.12 * t], 1); T.f(fita(Q, [.10, .115, .10, .02]), CABELO, None); T.l(Q[2:-3], [.004, .018, .003], REFLEXO)
        else: [T.d(.33 - .115 * i, .83 + .13 * sin(i * .62), .062, CABELO) for i in range(7)]
        T.f(curva([(-.13, .52), (-.06, .56), (-.02, .48), (-.05, .37), (-.10, .35)], 5, True), pele[0], True, .018); T.l(curva([(-.10, .50), (-.055, .49), (-.075, .42)], 4), .012, pele[1])
        if fita_: B = curva([(.40, .765), (.20, .845), (-.08, .80), (-.30, .66), (-.40, .55)], 8); T.l(B, .085, T.linha); T.l(B, .060, fita_); [T.d(*B[i], .021, OCRE) for i in range(3, len(B), 4)]
        T.d(-.075, .30, .040, OCRE, True, .014)
        if enfeite == 'lirio': lirio(T, -.28, .92, .42, .5, CREME, OCRE, seed=seed)
        if enfeite == 'plumas': [T.l(curva([(-.02, 1.0), (-.10 - .12 * i, 1.35 + .05 * i), (-.42 - .20 * i, 1.55 - .16 * i)], 8), [.03, .055, .075, .02], (AZUL, VERM, OCRE)[i]) for i in range(3)]


def colares(T, k=1.): [T.l(curva([(-.38, 6.22 - .02 * i), (.02, 6.02 - .13 * i), (.40, 6.22 - .02 * i)], 9), .055, c) and [T.d(*q, .034, CREME if j % 2 else c) for j, q in enumerate(curva([(-.38, 6.22 - .02 * i), (.02, 6.02 - .13 * i), (.40, 6.22 - .02 * i)], 9)[1:-1:2])] for i, c in enumerate((OCRE, AZUL, VERM))]


def pe_(T, x, y, pele, bota=None, k=1.):
    P = np.vstack([curva([(-.17, .42), (-.20, .14), (-.21, .03)], 5), [(-.18, 0), (.68, 0)], curva([(.71, .06), (.60, .14), (.34, .22), (.15, .42)], 6)])
    with T.em(x, y, k):
        T.f(P, bota or pele[0], True, .026)
        if bota: T.l([(-.2, .035), (.69, .035)], .05, VERM); [T.l([(-.17, .16 + q * .13), (.30 - q * .08, .20 + q * .13)], .022, VERM) for q in range(3)]
        else: [T.l(curva([(.52 + q * .06, .03), (.54 + q * .06, .08), (.51 + q * .06, .12)], 3), .012, pele[1]) for q in range(3)]


def perna(T, x0, x1, x2, pele, y0=3.4, bota=CREME):
    P = curva([(x0, y0), ((x0 + x1) / 2 + .04, 2.8), (x1, 2.12), (x1 * .55 + x2 * .45 - .05, 1.45), (x2, .40)], 9); W = np.interp(np.linspace(0, 1, len(P)), [0, .25, .43, .52, .66, .85, 1], [.62, .56, .40, .37, .42, .27, .24]); T.f(fita(P, W, (0, 0)), pele[0], True, .026)
    with T.corte(fita(P, W, (0, 0))): T.lava(fita(P - [.17, 0], .16), pele[1], .55, .05); T.l(curva([(x1 + .10, 2.26), (x1 + .13, 2.10), (x1 + .04, 1.98)], 5), .018, pele[1])
    pe_(T, x2, 0, pele, bota)
    if bota: a = P[P[:, 1] < 1.35]; wa = W[P[:, 1] < 1.35]; T.f(fita(a, wa * 1.12, (0, 0)), bota, True, .026); [T.l([(np.interp(-q, -a[:, 1], a[:, 0]) - .19, q + .05), (np.interp(-q, -a[:, 1], a[:, 0]) + .19, q - .05)], .045, VERM) for q in np.arange(.55, 1.3, .2)]


def tronco(T, cor, faixa=VERM, tipo='espiral', y0=4.45):
    """The body of a garment closed to the neck: broad shoulders, the waist drawn in, its border down the middle."""
    P = np.vstack([curva([(-.36, 6.30), (-.72, 6.20), (-.98, 6.02), (-.92, 5.66), (-.66, 5.15), (-.45, y0)], 7), curva([(.45, y0), (.62, 5.15), (.84, 5.66), (.96, 6.02), (.72, 6.20), (.38, 6.30)], 7), curva([(.2, 6.14), (0, 6.10), (-.2, 6.14)], 4)]); T.f(P, cor, True, .026)
    with T.corte(P): T.lava(curva([(-1.0, 6.1), (-.95, 5.3), (-.5, 4.3), (-.25, 4.4), (-.55, 5.4)], 6), PRETO, .22, .10); [T.l(curva([(sx * .55, 5.55), (sx * .42, 5.0), (sx * .28, 4.5)], 6), [.004, .024, .008], PRETO, .4) for sx in (1, -1, .5, -.5)]; bordado(T, curva([(-.62, 6.35), (-.28, 5.7), (.05, 5.0), (.12, 4.3)], 8), .24, tipo, faixa, OCRE)
    return P


def cinto(T, y=4.42, cor=OCRE, w=.47): [T.f(curva([(-w, y + d), (0, y + d - .06), (w, y + d), (w, y + d - .13), (0, y + d - .19), (-w, y + d - .13)], 5, True), c, True, .024) for d, c in ((.13, cor), (.0, AZUL if cor != AZUL else VERM))]


def saia(T, paleta, seed=0, n=7, balanco=.12):
    """The flounced skirt: tiers sewn one over the other, each hanging a little lower in front, woven in blocks of colour."""
    r = np.random.default_rng(seed); y0, y1 = 4.36, .26; f = lambda t: .44 + .95 * t ** .72; ys = y0 + (y1 - y0) * np.linspace(0, 1, n + 1) ** .92
    pe_(T, .62, 0, PELES[1]); pe_(T, -.22, 0, PELES[1])
    for i in range(n - 1, -1, -1):
        ta, tb = i / n, (i + 1) / n; wa, wb = f(ta), f(tb) + .05; q = np.linspace(-1, 1, 41); cx = balanco * tb; cai = .20 + .10 * tb; A = np.stack([q * wa + balanco * ta, ys[i] - (.14 + .08 * ta) * (1 - q ** 2)], 1); w_ = .022 * np.cos(np.pi * q * (5 + i)); B = np.stack([q * wb + cx, ys[i + 1] - cai * (1 - q ** 2) - w_], 1); P = fecha_(A, B); c = paleta[i % len(paleta)]; T.f(P, c[0], None)
        with T.corte(P):
            m = c[2]; k = 9 + 2 * i
            for j in range(k):  # (the blocks fan out with the cloth)
                u0, u1 = -1 + 2 * j / k, -1 + 2 * (j + 1) / k; g = lambda u, v: np.array([np.interp(u, q, A[:, 0]) * (1 - v) + np.interp(u, q, B[:, 0]) * v, np.interp(u, q, A[:, 1]) * (1 - v) + np.interp(u, q, B[:, 1]) * v])
                if m == 'bloco' and j % 2: T.f([g(u0, .12), g(u1, .12), g(u1, .80), g(u0, .80)], c[1], None); T.l([g((u0 + u1) / 2, .2), g((u0 + u1) / 2, .72)], .05, c[3])
                if m == 'fio': T.l([g((u0 + u1) / 2, .08), g((u0 + u1) / 2, .95)], .030, c[1]); T.l([g(u1, .08), g(u1, .95)], .030, c[3])
                if m == 'dente': T.f([g(u0, .82), g((u0 + u1) / 2, .22), g(u1, .82)], c[1], None); T.d(*g((u0 + u1) / 2, .62), .035, c[3])
                if m == 'ponto': T.d(*g((u0 + u1) / 2, .46), .075, c[1]); T.d(*g((u0 + u1) / 2, .46), .034, c[3])
            T.l(B + [0, .055], .055, c[3]); T.l(B + [0, .105], .018); T.lava(fecha_(A, A - [0, .13]), PRETO, .42, .05); T.lava(np.vstack([A[:7], B[:7][::-1]]), PRETO, .26, .10)
        T.l(fecha_(A, B), .024); T.l(np.vstack([fecha_(A, B)[-3:], fecha_(A, B)[:2]]), .024)


def manto(T, cor, faixa, tipo='rede', c2=OCRE, bainha=AZUL):
    """The long robe to the ankles, a woven band down its front and round its hem."""
    pe_(T, .52, 0, PELES[0]); pe_(T, -.34, 0, PELES[0])
    P = np.vstack([curva([(-.45, 4.5), (-.66, 3.8), (-.74, 2.4), (-.80, .42)], 8), curva([(-.80, .42), (.0, .28), (.86, .40)], 6), curva([(.86, .40), (.74, 2.4), (.66, 3.8), (.45, 4.5)], 8)]); T.f(P, cor, True, .026)
    with T.corte(P):
        T.lava(curva([(-.9, 4.4), (-.9, .2), (-.45, .2), (-.42, 4.2)], 6), PRETO, .24, .12)
        for i, (a, b) in enumerate(((-.30, -.52), (-.16, -.24), (.24, .42), (-.05, .02))): T.l(curva([(a, 4.2), ((a + b) / 2 - .02, 2.4), (b, .5)], 8), [.004, .030, .018], PRETO, .38)
        bordado(T, curva([(.16, 4.5), (.30, 3.4), (.42, 1.9), (.52, .3)], 8), .30, tipo, faixa, c2); bordado(T, curva([(-.86, .60), (0, .47), (.92, .58)], 8), .22, 'dente', bainha, c2)


def tunica(T, cor, faixa, tipo='roseta', c2=OCRE):
    P = np.vstack([curva([(-.45, 4.5), (-.70, 3.9), (-.88, 3.1), (-.95, 2.42)], 7), curva([(-.95, 2.42), (.0, 2.22), (1.0, 2.46)], 6), curva([(1.0, 2.46), (.86, 3.2), (.66, 3.9), (.45, 4.5)], 7)]); T.f(P, cor, True, .026)
    with T.corte(P):
        T.lava(curva([(-1.0, 4.4), (-1.1, 2.2), (-.5, 2.2), (-.40, 4.2)], 6), PRETO, .24, .12); [T.l(curva([(a * .4, 4.2), (a * .75, 3.3), (a, 2.4)], 6), [.004, .030, .016], PRETO, .38) for a in (-.62, -.22, .2, .62)]
        bordado(T, curva([(-1.0, 2.62), (0, 2.42), (1.05, 2.66)], 8), .26, tipo, faixa, c2)


# what they carry
def jarro(T, x, y, k, g=0., cor=CREME, tipo='polvo'):
    """A great jar painted with what lives in the sea, or with spirals."""
    with T.em(x, y, k, False, g):
        for s in (1, -1): T.l(curva([(s * .20, .92), (s * .46, .93), (s * .47, .70), (s * .34, .60)], 7), .085); T.l(curva([(s * .20, .92), (s * .46, .93), (s * .47, .70), (s * .34, .60)], 7), .05, OCRE)
        d = [(.14, -.62), (.17, -.55), (.13, -.48), (.30, -.16), (.46, .20), (.47, .45), (.36, .68), (.17, .82), (.15, .98), (.25, 1.06)]; e = curva(d, 6); P = np.vstack([e, e[::-1] * [-1, 1]]); T.f(P, cor, True, .026)
        with T.corte(P):
            T.lava(np.vstack([e * [-1, 1], (e * [-.55, 1])[::-1]]), '#8a5a34', .45, .06)
            for q, w in ((.72, .05), (-.30, .07), (-.42, .04)): T.l([(-.6, q), (.6, q)], w, VERM if w > .04 else AZUL)
            if tipo == 'polvo':
                T.f(curva([(-.12, .44), (0, .60), (.12, .44), (.09, .28), (-.09, .28)], 6, True), VERM, None); [T.d(s * .055, .36, .035, CREME) and T.d(s * .055, .36, .016, PRETO) for s in (1, -1)]
                for s in (1, -1):
                    for i, (a, b) in enumerate((((.26, .34), (.36, .50)), ((.30, .12), (.42, .20)), ((.16, -.02), (.26, -.12)))): c_ = mo.espiral(a[0], a[1], .075, .02, -.8, 1.2, 20) * [1, 1]; T.l(np.vstack([[(.05, .28)], [(.14, .2 - i * .05)], c_]) * [s, 1], [.05, .04, .03, .015], VERM)
            else:
                for i in range(-1, 2): T.l(mo.espiral(i * .30, .24, .13, .025, 0, 1.9, 40), .040, AZUL); T.d(i * .30, .24, .03, VERM)


def rhyton(T, x, y, k, g=0.):
    with T.em(x, y, k, False, g):
        P = np.vstack([curva([(-.27, 1.0), (-.25, .6), (-.13, 0), (-.04, -.62), (0, -.98)], 7), curva([(0, -.98), (.04, -.62), (.13, 0), (.25, .6), (.27, 1.0)], 7)]); T.l(curva([(-.24, .86), (-.50, 1.02), (-.44, .66), (-.22, .50)], 7), .10); T.l(curva([(-.24, .86), (-.50, 1.02), (-.44, .66), (-.22, .50)], 7), .06, OCRE); T.f(P, AZUL, True, .026)
        with T.corte(P): T.lava(curva([(-.3, 1.0), (-.12, -.1), (0, -1), (-.05, 0), (-.12, 1.0)], 6), PRETO, .4, .05); [T.l([(-.4, q), (.4, q)], w, c) for q, w, c in ((.90, .10, OCRE), (.42, .06, CREME), (.36, .03, VERM), (-.05, .05, OCRE), (-.40, .05, CREME))]; [T.l(mo.espiral(i * .20, .64, .085, .02, 0, 1.6, 26), .028, CREME) for i in (-1, 0, 1)]
        T.f(curva([(-.31, 1.0), (.31, 1.0), (.29, 1.09), (-.29, 1.09)], 3, True), OCRE, True, .026)


def arca(T, x, y, k):
    with T.em(x, y, k): T.f([(-.52, 0), (.52, 0), (.56, .50), (-.56, .50)], '#b8743a', True, .03); T.l([(-.53, .06), (.53, .06)], .06, VERM); T.l([(-.55, .44), (.55, .44)], .06, VERM); [T.l(mo.espiral(i * .27, .25, .11, .02, 0, 1.7, 26), .030, CREME) for i in (-1, 0, 1)]; T.f(curva([(-.60, .50), (-.40, .66), (0, .74), (.40, .66), (.60, .50)], 6), OCRE, True, .03); T.d(0, .78, .06, VERM, True, .026)


def lira(T, x, y, k, g=0.):
    with T.em(x, y, k, False, g):
        for i in range(7): X = -.24 + i * .08; T.l([(X * .55, .10), (X, 1.42)], .016, CREME); 
        for s in (1, -1): Q = curva([(s * .16, .02), (s * .46, .28), (s * .30, .74), (s * .46, 1.08), (s * .36, 1.44)], 9); T.f(fita(Q, [.15, .13, .11, .10, .08]), CREME, True, .026); T.l(Q[4:-6], .024, VERM); T.d(s * .46, 1.08, .04, VERM)
        T.f(curva([(-.27, .20), (0, .28), (.27, .20), (.20, -.10), (0, -.20), (-.20, -.10)], 6, True), '#b8743a', True, .028); T.l(curva([(-.18, .05), (0, .12), (.18, .05)], 5), .035, OCRE); T.l([(-.52, 1.40), (.52, 1.40)], .11); T.l([(-.52, 1.40), (.52, 1.40)], .07, VERM); [T.d(s * .54, 1.40, .07, OCRE, True, .026) for s in (1, -1)]


def peixe(T, x, y, k, g=0., cor=AZUL, vira=False, barriga=CREME, listra=OCRE):
    """A fish: the back dark, the flank striped, the belly pale; the fins with their rays."""
    with T.em(x, y, k, vira, g):
        T.f(np.vstack([curva([(-.40, .02), (-.56, .16), (-.68, .24)], 5), curva([(-.60, .0), (-.68, -.22)], 4), curva([(-.68, -.22), (-.54, -.13), (-.40, -.02)], 5)]), cor, True, .018)
        T.f(curva([(-.06, .15), (.02, .30), (.20, .25), (.26, .13)], 6), cor, True, .016); T.f(curva([(-.10, -.12), (-.14, -.24), (.02, -.17)], 5), listra, True, .014)
        P = curva([(.52, .0), (.36, .13), (.10, .185), (-.20, .11), (-.44, .03), (-.44, -.03), (-.20, -.11), (.10, -.155), (.36, -.10)], 7, True); T.f(P, barriga, True, .018)
        with T.corte(P): T.f(curva([(.60, .04), (.2, .05), (-.2, .04), (-.5, 0), (-.5, .3), (.6, .3)], 6, True), cor, None); T.l(curva([(.36, .03), (0, .035), (-.42, .0)], 6), [.02, .04, .015], listra); [T.l(curva([(.18 - i * .085, .15), (.15 - i * .085, .10), (.17 - i * .085, .06)], 3), .010, '#a9c9d2') for i in range(6)]; T.l(curva([(.27, .14), (.22, .02), (.28, -.12)], 6), .016)
        T.f(curva([(.16, -.03), (.02, -.12), (.10, -.14), (.20, -.07)], 5, True), listra, True, .012); T.d(.385, .035, .038, '#fbf3e2', True, .012); T.d(.392, .037, .018, PRETO); T.l([(.52, -.005), (.44, -.03)], .012)


def cabrito(T, x, y, k, vira=False):
    """A young wild goat, led: the horns just curving, the black line down its back, one foreleg lifted."""
    pelo, esc, L2 = '#c98f52', '#8a5a34', '#4a2f20'
    with T.em(x, y, k, vira):
        def perna_(P, W, c): T.f(fita(curva(P, 7), W, (1, 0)), c, True, .018); q = P[-1]; T.f([(q[0] - .045, q[1] + .02), (q[0] + .045, q[1] + .02), (q[0] + .075, q[1] - .07), (q[0] - .045, q[1] - .07)], '#2a2220', None)
        perna_([(-.58, .92), (-.52, .66), (-.62, .42), (-.56, .07)], [.20, .13, .075, .07], esc); perna_([(.40, .88), (.44, .56), (.42, .30), (.43, .07)], [.14, .085, .07, .065], esc)
        T.f(np.vstack([curva([(-.80, 1.06), (-.92, 1.18), (-.90, 1.02)], 5), [(-.78, .98)]]), pelo, True, .018)
        P = np.vstack([curva([(-.80, 1.02), (-.60, 1.16), (-.10, 1.12), (.28, 1.18), (.48, 1.44), (.60, 1.66)], 8), curva([(.78, 1.50), (.72, 1.26), (.62, 1.00), (.40, .82), (.0, .74), (-.36, .80), (-.52, .66), (-.76, .70), (-.80, 1.02)], 8)]); T.f(P, pelo, True, .020)
        with T.corte(P): T.lava(curva([(-.6, .78), (0, .72), (.5, .84), (.2, .92), (-.4, .92)], 6), '#f1e2c0', .9, .05); T.l(curva([(-.80, 1.04), (-.60, 1.15), (-.10, 1.11), (.28, 1.17), (.48, 1.44)], 8), .07, L2); T.lava(curva([(-.86, 1.0), (-.70, .7), (-.5, .7), (-.6, 1.0)], 6), esc, .5, .05); T.l(curva([(.30, 1.10), (.36, .94), (.30, .84)], 5), [.004, .02, .004], L2); T.l(curva([(-.44, 1.02), (-.36, .88), (-.46, .76)], 5), [.004, .02, .004], L2)
        perna_([(-.66, .86), (-.60, .62), (-.74, .40), (-.70, .07)], [.26, .14, .08, .07], pelo); perna_([(.46, .92), (.62, .66), (.56, .44), (.60, .36)], [.17, .095, .075, .07], pelo)
        for dx in (.03, -.03): T.f(np.vstack([curva([(.62 + dx, 1.80), (.52 + dx, 2.06), (.28 + dx, 2.16), (.08 + dx, 2.04)], 7), curva([(.08 + dx, 2.04), (.30 + dx, 2.08), (.46 + dx, 1.98), (.54 + dx, 1.78)], 7)]), '#8d8a84' if dx > 0 else '#6d6a64', True, .018)
        T.f(curva([(.56, 1.76), (.40, 1.82), (.30, 1.74), (.44, 1.68)], 6, True), pelo, True, .018)
        h = curva([(.52, 1.70), (.64, 1.84), (.78, 1.80), (.94, 1.66), (1.05, 1.56), (1.03, 1.48), (.92, 1.46), (.76, 1.48), (.62, 1.52)], 7, True); T.f(h, pelo, True, .020)
        with T.corte(h): T.lava([(.7, 1.46), (1.05, 1.46), (1.05, 1.54), (.8, 1.54)], '#f1e2c0', .9, .03); T.l([(.74, 1.80), (.96, 1.60)], .04, L2)
        T.f(curva([(.745, 1.70), (.80, 1.73), (.84, 1.68), (.79, 1.665)], 4, True), '#fbf3e2', True, .012); T.d(.795, 1.70, .022, PRETO); T.l([(1.03, 1.51), (.95, 1.52)], .014); T.f(fita(curva([(.80, 1.47), (.80, 1.38), (.76, 1.30)], 5), [.06, .05, .01]), L2, None)
        T.l(curva([(.50, 1.46), (.62, 1.38), (.75, 1.36)], 6), .075, VERM); [T.d(*q, .026, CREME) for q in curva([(.50, 1.46), (.62, 1.38), (.75, 1.36)], 6)[1::3]]


PALETA_1 = [(CREME, VERM, 'bloco', AZUL), (AZUL, CREME, 'ponto', OCRE), (OCRE, VERM, 'fio', CREME), (VERM, CREME, 'dente', OCRE)]
PALETA_2 = [(AZUL, CREME, 'dente', VERM), (CREME, AZUL, 'fio', OCRE), (VERM, OCRE, 'bloco', CREME)]
PALETA_3 = [(CREME, OCRE, 'dente', VERM), (VERM, CREME, 'ponto', AZUL), (CREME, AZUL, 'bloco', VERM), (OCRE, CREME, 'fio', AZUL)]


def procissao(P):
    """Seven who bring what the country gives, walking to the throne: a tall cup for pouring, lilies, a jar from the sea, a chest, a lyre, fish, and a child with a young goat."""
    w, h = 7.0, 3.8; F = parede(w, h, 2048, 1024, 17); ondas_de(F, w); T = Tela(F)
    for x, H, cor, s in ((.16, 1.7, CREME, 41), (1.42, 1.0, CREME, 42), (2.42, 1.5, CREME, 43), (3.44, 1.15, CREME, 44), (4.52, 1.45, CREME, 45), (5.55, 1.15, CREME, 46), (6.86, 1.55, CREME, 47)): (papiro(T, x, .28, H, 3, s) if s % 3 == 0 else touceira(T, x, .28, H, 2, cor, seed=s))
    andorinha(T, 5.12, 3.18, .26, .25, False, 0); andorinha(T, 1.52, 3.22, .24, -.3, False, -.2); andorinha(T, 3.02, 3.16, .22, .5, True, .1); T.assenta(ang=.9, seed=1)
    T = Tela(F); rochas(T, 0, w, .36, 0, 31, .42); T.assenta(ang=.2, seed=2); T = Tela(F); u = .318; y = .30
    # 1 — the old man with the tall cup
    with T.em(6.10, y, u):
        braco(T, (.82, 6.02), (1.38, 5.10), (1.82, 5.62), PELES[0], CREME, .6, VERM); mao(T, 1.82, 5.62, .8, PELES[0]); manto(T, CREME, VERM, 'rede'); tronco(T, CREME, VERM, 'rede'); cinto(T, cor=VERM); rosto(T, .02, 6.50, 1.05, PELES[0], seed=1, barba=True, fita_=OCRE); rhyton(T, 2.06, 5.42, 1.42, -.10); braco(T, (-.78, 5.98), (-.12, 4.80), (1.48, 4.98), PELES[0], CREME, .62, VERM); mao(T, 1.50, 4.98, .1, PELES[0], 'palma')
    # 2 — a woman with lilies
    with T.em(5.12, y, u * .97):
        braco(T, (.82, 6.02), (1.30, 5.02), (1.62, 5.72), PELES[1], AZUL, .6, VERM)
        for i in range(5): a = -.42 + i * .21; P_ = curva([(1.62, 4.55), (1.72, 5.6), (1.72 + a * 1.5, 6.9 + .22 * cos(a * 4))], 9); T.l(P_, .055, '#41603f'); lirio(T, *P_[-1], .62, -a * 1.1, VERM if i % 2 else CREME, OCRE, seed=60 + i)
        mao(T, 1.62, 5.72, 1.1, PELES[1]); saia(T, PALETA_1, 2); tronco(T, AZUL, CREME, 'dente'); cinto(T); colares(T); rosto(T, .02, 6.50, 1.05, PELES[1], seed=2, enfeite='lirio'); braco(T, (-.78, 5.98), (-1.02, 4.78), (-.62, 3.72), PELES[1], AZUL, .6, VERM); mao(T, -.62, 3.72, -1.2, PELES[1], 'ponta')
    # 3 — the young man with the jar on his shoulder
    with T.em(4.16, y, u):
        perna(T, -.25, -.42, -.78, PELES[2]); perna(T, .22, .46, .72, PELES[2]); braco(T, (.82, 6.02), (1.22, 5.0), (1.72, 4.44), PELES[2], OCRE, .5, AZUL); mao(T, 1.72, 4.44, -.6, PELES[2], 'palma'); tunica(T, OCRE, AZUL, 'roseta', CREME); tronco(T, OCRE, AZUL, 'roseta'); cinto(T, cor=VERM); rosto(T, .12, 6.48, 1.03, PELES[2], seed=3, cabelo='curto', fita_=CREME); jarro(T, -.98, 6.98, 1.18, .16); braco(T, (-.80, 5.98), (-1.62, 6.05), (-1.46, 7.02), PELES[2], OCRE, .5, AZUL); mao(T, -1.46, 7.02, 1.2, PELES[2], 'palma')
    # 4 — a woman with a chest, who looks back at the player
    with T.em(3.20, y, u * .97):
        braco(T, (.82, 6.02), (1.15, 5.0), (1.60, 5.06), PELES[3], VERM, .6, AZUL); mao(T, 1.60, 5.06, .1, PELES[3], 'palma'); saia(T, PALETA_2, 5, 6); tronco(T, VERM, AZUL, 'espiral'); cinto(T); colares(T); rosto(T, -.04, 6.50, 1.05, PELES[3], vira=True, seed=4, fita_=AZUL); arca(T, 1.72, 5.18, 1.02); braco(T, (-.78, 5.98), (-.30, 4.92), (1.20, 5.04), PELES[3], VERM, .6, AZUL); mao(T, 1.20, 5.04, .05, PELES[3], 'palma')
    # 5 — the player of the lyre, in his long robe
    with T.em(2.24, y, u):
        braco(T, (.82, 6.02), (1.20, 5.15), (1.42, 5.95), PELES[1], AZUL, .6, OCRE); manto(T, AZUL, CREME, 'espiral', VERM, VERM); tronco(T, AZUL, CREME, 'espiral'); cinto(T, cor=VERM); rosto(T, .02, 6.50, 1.05, PELES[1], seed=6, enfeite='plumas'); lira(T, 1.42, 5.02, 1.28, -.08); mao(T, 1.42, 5.95, 1.2, PELES[1], 'ponta'); braco(T, (-.78, 5.98), (-.25, 4.88), (.98, 5.32), PELES[1], AZUL, .62, OCRE); mao(T, .98, 5.32, .35, PELES[1], 'ponta')
    # 6 — the child, a hand on the young goat's back (both within the wall's 6.3 m: the door's frame hides what is over)
    with T.em(1.28, y, u * .64):
        perna(T, -.25, -.40, -.70, PELES[2], bota=None); perna(T, .22, .44, .68, PELES[2], bota=None); tunica(T, CREME, VERM, 'dente'); tronco(T, CREME, VERM, 'dente'); cinto(T, cor=AZUL); braco(T, (.80, 6.0), (1.35, 5.2), (1.55, 6.15), PELES[2], CREME, .6, AZUL); mao(T, 1.55, 6.15, 1.1, PELES[2]); rosto(T, .02, 6.42, 1.28, PELES[2], seed=9, cabelo='curto', fita_=VERM)
        P_ = curva([(1.62, 5.6), (1.72, 6.6), (2.0, 7.5)], 8); T.l(P_, .07, '#41603f'); lirio(T, *P_[-1], .95, -.35, VERM, OCRE, seed=77)
    cabrito(T, 1.32, y - .02, .60)
    with T.em(1.28, y, u * .64): braco(T, (-.78, 5.98), (-1.12, 4.95), (-.62, 4.12), PELES[2], CREME, .6, AZUL); mao(T, -.62, 4.12, -.5, PELES[2], 'palma')
    T.assenta(vario=.11, ang=1.1, seed=3); T = Tela(F)
    for x, H, s in ((.62, .42, 51), (2.42, .55, 52), (3.42, .40, 53), (4.44, .52, 54), (5.50, .46, 55), (6.80, .60, 56)): touceira(T, x, .02, H, 3 if s % 2 else 2, VERM, VERDE if s % 2 else '#7d9460', seed=s)
    T.assenta(ang=.9, seed=4); F.tempo(.35, .12, .14, .8); F.r = np.clip(F.r, .5, 1); P.mural('procissao', 'procissao', (0, 0, 1, 1), (w, h)); return F.assa(raios=(.004, .012))


def volta(P):
    """The other wall's: they come from the other side of the sea and walk to the left, to the same throne; no gift nor garment of the first is seen again."""
    w, h = 7.0, 3.8; F = parede(w, h, 2048, 1024, 23); ondas_de(F, w); T = Tela(F)
    for x, H, cor, s in ((.20, 1.5, CREME, 61), (1.40, 1.1, CREME, 62), (2.44, 1.45, CREME, 63), (3.52, 1.1, CREME, 64), (4.60, 1.55, CREME, 65), (5.72, 1.2, CREME, 66), (6.84, 1.6, CREME, 67)): (papiro(T, x, .28, H, 3, s) if s % 3 == 0 else touceira(T, x, .28, H, 2, cor, seed=s))
    andorinha(T, 1.10, 3.20, .25, .3, False, .1); andorinha(T, 3.62, 3.18, .24, -.2, True, 0); andorinha(T, 5.86, 3.12, .23, .4, False, -.2); T.assenta(ang=.9, seed=1)
    T = Tela(F); rochas(T, 0, w, .36, 0, 47, .42); T.assenta(ang=.2, seed=2); T = Tela(F); u = .318; y = .30
    def em(x, k): return T.em(w - x, y, k, True)
    # 1 — the young man with a string of fish in each hand
    with em(6.02, u):
        perna(T, -.25, -.44, -.80, PELES[2]); perna(T, .22, .48, .74, PELES[2]); braco(T, (.82, 6.02), (1.42, 5.35), (1.92, 5.92), PELES[2], VERM, .5, CREME); T.l([(1.92, 5.95), (1.94, 4.0)], .05, '#7a5a34'); [peixe(T, 1.94 + .05 * (i % 2), 5.05 - i * .52, 1.05, 1.45 + .1 * (i % 2), (AZUL, VERM, OCRE)[i], False, CREME, (OCRE, CREME, AZUL)[i]) for i in range(3)]; mao(T, 1.92, 5.92, 1.2, PELES[2])
        tunica(T, VERM, CREME, 'dente', AZUL); tronco(T, VERM, CREME, 'dente'); cinto(T, cor=OCRE); rosto(T, .02, 6.50, 1.03, PELES[2], seed=12, cabelo='curto', fita_=AZUL); T.l([(-.92, 3.60), (-.90, 1.9)], .05, '#7a5a34'); [peixe(T, -.92 + .04 * i, 3.0 - i * .62, 1.05, 1.5, (VERM, AZUL)[i], False, CREME, (CREME, OCRE)[i]) for i in range(2)]; braco(T, (-.78, 5.98), (-1.10, 4.78), (-.92, 3.66), PELES[2], VERM, .5, CREME); mao(T, -.92, 3.66, -1.3, PELES[2])
    # 2 — a woman who pours from a jar of spirals held before her
    with em(4.86, u * .97):
        braco(T, (.82, 6.02), (1.20, 5.0), (1.50, 4.62), PELES[3], OCRE, .6, AZUL); saia(T, PALETA_2, 13, 7); tronco(T, OCRE, AZUL, 'roseta'); cinto(T, cor=VERM); colares(T); rosto(T, .02, 6.50, 1.05, PELES[3], seed=14, enfeite='lirio', fita_=VERM); jarro(T, 1.52, 5.30, 1.05, -.06, CREME, 'espiral'); mao(T, 1.50, 4.62, .2, PELES[3], 'palma'); braco(T, (-.78, 5.98), (-.10, 5.00), (1.12, 5.55), PELES[3], OCRE, .6, AZUL); mao(T, 1.12, 5.55, .5, PELES[3], 'palma')
    # 3 — the bearded man with the bull's horn cup and, on his arm, the robe of state
    with em(3.80, u):
        braco(T, (.82, 6.02), (1.30, 5.05), (1.66, 5.42), PELES[1], CREME, .6, AZUL); mao(T, 1.66, 5.42, .7, PELES[1]); manto(T, CREME, AZUL, 'espiral', OCRE, VERM); tronco(T, CREME, AZUL, 'espiral'); cinto(T, cor=AZUL); rosto(T, .02, 6.50, 1.05, PELES[1], seed=15, barba=True, fita_=VERM); rhyton(T, 1.88, 5.30, 1.25, -.12); braco(T, (-.78, 5.98), (-.35, 4.85), (.62, 4.70), PELES[1], CREME, .62, AZUL); mao(T, .62, 4.70, .1, PELES[1], 'palma')
    # 4 — a woman with the blue flowers of the river
    with em(2.74, u * .97):
        braco(T, (.82, 6.02), (1.25, 5.05), (1.58, 5.70), PELES[0], CREME, .6, VERM)
        for i in range(3): a = -.30 + i * .30; P_ = curva([(1.58, 4.6), (1.66, 5.7), (1.70 + a * 1.4, 6.85 + .2 * cos(a * 4))], 9); T.l(P_, .06, '#41603f'); T.f(curva([(P_[-1][0] - .40, P_[-1][1] + .52), (P_[-1][0], P_[-1][1] + .68), (P_[-1][0] + .40, P_[-1][1] + .52), (P_[-1][0] + .07, P_[-1][1] - .04), (P_[-1][0] - .07, P_[-1][1] - .04)], 5), AZUL, True, .024); [T.l([(P_[-1][0], P_[-1][1] + .02), (P_[-1][0] + b, P_[-1][1] + .56 - abs(b) * .2)], .022, CREME) for b in (-.24, -.12, 0, .12, .24)]
        mao(T, 1.58, 5.70, 1.1, PELES[0]); saia(T, PALETA_1, 17, 6); tronco(T, CREME, VERM, 'espiral'); cinto(T, cor=AZUL); colares(T); rosto(T, .02, 6.50, 1.05, PELES[0], seed=18, enfeite='plumas', fita_=AZUL); braco(T, (-.78, 5.98), (-1.02, 4.78), (-.62, 3.72), PELES[0], CREME, .6, VERM); mao(T, -.62, 3.72, -1.2, PELES[0], 'ponta')
    # 5 — the young man with the painted chest on his shoulder
    with em(1.66, u):
        perna(T, -.25, -.42, -.78, PELES[1]); perna(T, .22, .46, .72, PELES[1]); braco(T, (.82, 6.02), (1.30, 5.10), (1.62, 5.86), PELES[1], AZUL, .5, OCRE); mao(T, 1.62, 5.86, 1.0, PELES[1]); P_ = curva([(1.60, 5.2), (1.72, 6.3), (1.95, 7.1)], 8); T.l(P_, .06, '#41603f'); lirio(T, *P_[-1], .8, -.3, VERM, OCRE, seed=91)
        tunica(T, AZUL, OCRE, 'espiral', CREME); tronco(T, AZUL, OCRE, 'espiral'); cinto(T, cor=VERM); rosto(T, .12, 6.48, 1.03, PELES[1], seed=21, cabelo='curto', fita_=OCRE); arca(T, -1.02, 6.42, 1.15); braco(T, (-.80, 5.98), (-1.66, 5.85), (-1.42, 6.50), PELES[1], AZUL, .5, OCRE); mao(T, -1.42, 6.50, 1.2, PELES[1], 'palma')
    T.assenta(vario=.11, ang=1.1, seed=3); T = Tela(F)
    for x, H, s in ((.42, .56, 71), (1.62, .42, 72), (2.66, .54, 73), (3.70, .42, 74), (4.82, .55, 75), (6.50, .56, 76)): touceira(T, x, .02, H, 3 if s % 2 else 2, VERM, VERDE if s % 2 else '#7d9460', seed=s)
    T.assenta(ang=.9, seed=4); F.tempo(.35, .12, .14, .8); F.r = np.clip(F.r, .5, 1); P.mural('procissao-2', 'procissao-2', (0, 0, 1, 1), (w, h)); return F.assa(raios=(.004, .012))



# ------------------------------ the palm in its grotto ------------------------------
def tamareira(T, x, y0, y1, R, seed=0, cachos=4, inclina_=0., n=15):
    """A date palm: the trunk in its scales of old leaves, the crown of fronds that rise and bend, the fruit hung in long heads."""
    r = np.random.default_rng(seed); H = y1 - y0; tr = curva([(x - inclina_ * H, y0), (x - inclina_ * H * .55 + R * .03, y0 + H * .35), (x - inclina_ * H * .1, y0 + H * .72), (x, y1)], 14); wt = np.interp(np.linspace(0, 1, len(tr)), [0, .08, .5, .9, 1], [.25, .19, .145, .150, .20]) * R; V_ = fita(tr, wt, (0, 0))
    def fronde(a, L, cai, cor, claro):
        m = 34; t = np.linspace(0, 1, m); an = a + np.sign(cos(a) or 1) * -cai * t ** 1.35; P = np.stack([x + np.cumsum(np.cos(an)) * L / m, y1 + np.cumsum(np.sin(an)) * L / m], 1)
        for j in range(3, m):
            tt = np.array([cos(an[j]), sin(an[j])]); nn = np.array([-tt[1], tt[0]]); l = L * .30 * np.sin(np.clip(t[j] * .90 + .10, 0, 1) * pi) ** .55 * (1 - .25 * t[j]); ab = .95 - .45 * t[j]
            for sg in (1, -1): d = tt * cos(ab) + nn * sg * sin(ab); q = P[j] + d * l + np.array([0, -l * .16]); T.f(fita(curva([P[j], P[j] + d * l * .5 + tt * l * .04, q], 5), [L * .012, L * .026, L * .002], (0, 0)), claro if (j + (sg > 0)) % 2 else cor, True, .0035)
        T.l(P, [L * .026, L * .016, L * .006], '#2f4a30'); T.l(P[1:-3], [L * .010, L * .006, L * .002], '#b9c98f')
    for i in range(n // 2): q = i / (n // 2 - 1) * 2 - 1; fronde(pi / 2 - q * 1.95, R * r.uniform(.84, .95), .95, '#41603f', '#54744c')
    for sg in np.linspace(-1, 1, cachos):
        c = np.array([x + sg * R * .24, y1 - R * (.44 + .06 * (1 - abs(sg)))]); T.l(curva([(x, y1 - R * .02), (x + sg * R * .13, y1 - R * .04), (x + sg * R * .22, y1 - R * .17), c + [0, R * .16]], 7), [R * .034, R * .026, R * .020], '#d08f3a')
        for k in range(38): u = r.uniform(0, 1); w_ = sin(pi * (u * .85 + .1)) * R * .098; T.d(c[0] + r.uniform(-1, 1) * w_, c[1] + (.5 - u) * R * .40, R * .026, (VERM, '#c98a3c', '#8a3020', OCRE)[k % 4], True, .0035)
    T.f(V_, '#c08a4a', True, .009)
    with T.corte(V_):
        k = int(H / (R * .085))
        for j in range(k + 1):
            q = j / k; i = int(q * (len(tr) - 1)); w_ = wt[i]; Y = y0 + H * q
            for m in range(-2, 3): X = tr[i, 0] + (m + .5 * (j % 2)) * w_ * .42; T.f(curva([(X - w_ * .22, Y), (X, Y - R * .10), (X + w_ * .22, Y), (X, Y + R * .02)], 5, True), ('#d9a869', '#a8702c', '#c98a4a')[(j + m) % 3], '#4a2f1c', .0045)
        T.lava(fita(tr - [R * .07, 0], wt * .5), '#4a2f1c', .5, .02)
    for i in range(n): q = i / (n - 1) * 2 - 1; fronde(pi / 2 - q * 1.62 + r.uniform(-.05, .05), R * r.uniform(.93, 1.08), .55 + .55 * abs(q), VERDE, '#7d9a62')


def palmeira(P):
    """Behind the throne: a hollow in the painted rock, and in its pale light the date palm between two young ones."""
    w, h = 3.0, 3.6; F = parede(w, h, 1024, 1024, 23) if MEIO else parede(w, h, 1024, 2048, 23); X = (np.arange(F.nx) + .5) / F.px; Y = ((F.ny - np.arange(F.ny) - .5) / F.py)[:, None]; cheio = np.ones_like(F.z); F.chapa(cheio, '#f1e6cc', .1, vario=.09, cobre=1.08, passo=.012, grosso=.0001)
    luz = np.exp(-(((X[None] - w / 2) / 1.15) ** 2 + ((Y - 2.35) / 1.0) ** 2)); F.c *= (.90 + .14 * luz)[..., None]; on = lambda y, A, f: y + A * np.sin(tau * X / 1.5 + f); q = lambda a, b: np.clip(np.minimum(Y - a, b - Y) * F.py + .5, 0, 1).astype(np.float32)
    for y, c, d in ((on(1.18, .07, .5), '#e3b765', 9), (on(.78, .06, 2.4), '#d39a6a', 9)): F.chapa(q(-1, y), c, .08, vario=.12, cobre=1.08, passo=.012, grosso=.0001); F.chapa(q(y - .006, y + .010), PRETO, .1); F.chapa(q(y - .034, y - .020), AZUL, .1)
    T = Tela(F); tamareira(T, .74, .42, 1.42, .50, 5, 2, .10, 11); tamareira(T, 2.28, .42, 1.62, .56, 8, 2, -.12, 11); andorinha(T, .56, 2.98, .21, .3, False, -.1); andorinha(T, 2.44, 3.02, .20, .15, True, .1); T.assenta(ang=.9, seed=1)
    T = Tela(F, larg=.008); tamareira(T, 1.5, .34, 2.30, 1.02, 11, 5, 0., 17); T.assenta(ang=1.2, seed=2); T = Tela(F); OU = Tela(F); r = np.random.default_rng(3); cores = [('#6f9aab', '#2e6c8e'), ('#2e6c8e', '#1f4358'), ('#e6d6b4', '#c98a3c'), ('#8fb0ba', '#2e6c8e'), ('#d39a86', '#a63a2a')]
    for lado in range(3):  # (the rock hangs in from both sides and from above)
        L = (h, w, h)[lado]; s_ = -.05
        while s_ < L + .1:
            b = r.uniform(.30, .50); a = r.uniform(.15, .27) * (1.15 if lado == 1 else 1); c1, c2 = cores[int(r.integers(0, 5))]; x, y, g = ((0, s_, -pi / 2), (s_, h, pi), (w, s_, pi / 2))[lado]
            with T.em(x, y, 1, False, g), OU.em(x, y, 1, False, g): lobo(T, r, b, a, c1, c2, OU)
            s_ += b * r.uniform(.70, .92)
    rochas(T, 0, w, .46, 0, 33, .42, cores, OU); T.assenta(ang=.2, seed=3); oira(F, OU); T = Tela(F); [touceira(T, x, .06, H, k, c, seed=s_) for x, H, k, c, s_ in ((.50, .66, 3, VERM, 61), (1.12, .46, 2, CREME, 62), (1.98, .50, 3, CREME, 63), (2.56, .72, 3, VERM, 64))]; T.assenta(ang=.9, seed=4)
    F.tempo(.30, .10, .0, .8); F.r = np.where(F.m > .5, .40, np.clip(F.r, .5, 1)); P.mural('palmeira', 'palmeira', (0, 0, 1, 1), (w, h)); return F.assa(raios=(.004, .012))


# ------------------------------ the sea on the floor ------------------------------
def mar(F, claro, linha, passo=.15, w_=.010, seed=0):
    """Water as these people draw it: a net of slack lines over a ground that deepens and pales."""
    F.chapa(np.ones_like(F.z), claro, .1, vario=.16, cobre=1.08, passo=.012, grosso=.0001); T = Tela(F); r = np.random.default_rng(seed); n = int(F.w / passo) + 1; m = int(F.h / (passo * .62)) + 1
    for j in range(-1, m + 1):
        for i in range(-1, n + 1): x, y = (i + .5 * (j % 2)) * passo + r.normal(0, passo * .05), j * passo * .62 + r.normal(0, passo * .04); T.l(curva([(x - passo * .52, y + passo * .10), (x - passo * .22, y - passo * .13), (x + passo * .14, y - passo * .12), (x + passo * .50, y + passo * .10)], 7), [w_ * .25, w_, w_ * .9, w_ * .2], linha, .8)
    T.assenta(ang=.2, seed=9)


def concha(T, x, y, k, g=0., cor=ROSA):
    with T.em(x, y, k, False, g):
        P = curva([(.55, .02), (.30, .22), (.02, .40), (-.30, .34), (-.42, .10), (-.38, -.16), (-.12, -.30), (.24, -.16)], 7, True); T.f(P, cor, True, .035)
        for a, L in ((1.2, .24), (1.9, .28), (2.6, .28), (3.4, .24)): T.f(fita([(cos(a) * .34 - .05, sin(a) * .30 + .05), (cos(a) * (.34 + L) - .05, sin(a) * (.30 + L) + .05)], [.13, .01], (0, 0)), cor, True, .03)
        T.l(mo.espiral(-.08, .04, .24, .03, .6, 1.6, 40), .055, VERM); T.f(curva([(.10, -.04), (.40, .04), (.56, .02), (.24, -.12)], 5, True), CREME, True, .025)


def ourico(T, x, y, k, cor='#5a3040'):
    for i in range(26): a = tau * i / 26; T.l([(x + cos(a) * k * .4, y + sin(a) * k * .4), (x + cos(a) * k * (1.0 - .12 * (i % 2)), y + sin(a) * k * (1.0 - .12 * (i % 2)))], [k * .09, k * .02], cor)
    T.d(x, y, k * .56, cor, True, k * .05); [T.d(x + cos(a) * k * q, y + sin(a) * k * q, k * .05, CREME) for q, n in ((.18, 5), (.38, 11)) for a in np.linspace(0, tau, n + 1)[:-1]]


def alga(T, x, y, H, a, cor=VERDE, seed=0):
    """A branch of weed: a stem that sways, its fronds rounded at the tip."""
    r = np.random.default_rng(seed); n = 26; t = np.linspace(0, 1, n); an = a + .55 * np.sin(t * 5 + r.uniform(0, 3)); P = np.stack([x + np.cumsum(np.cos(an)) * H / n, y + np.cumsum(np.sin(an)) * H / n], 1)
    for j in range(3, n, 3):
        for sg in (1, -1): b = an[j] + sg * .75; l = H * .24 * (1.1 - t[j] * .6); Q = curva([P[j], P[j] + np.array([cos(b), sin(b)]) * l * .55, P[j] + np.array([cos(b - sg * .5), sin(b - sg * .5)]) * l], 6); T.f(fita(Q, [H * .015, H * .035, H * .055, H * .030]), cor, True, .005)
    T.l(P, [H * .035, H * .022, H * .02], T.linha); T.l(P, [H * .022, H * .012, H * .008], cor)


def moldura_mar(F, w, h, b, fundo, onda):
    """The frame of a painted floor: a red band, a dark line, a row of running waves turned round the four sides."""
    from oficina import volta
    X, Y = (np.arange(F.nx) + .5) / F.px, (F.ny - np.arange(F.ny) - .5) / F.py; d = np.minimum.outer(np.minimum(Y, h - Y), np.minimum(X, w - X)); fx = lambda a, c: np.clip(np.minimum(d - a, c - d) * F.px + .5, 0, 1).astype(np.float32); F.chapa(fx(-1, b), fundo, .3, vario=.12, cobre=1.08, passo=.012)
    F.chapa(volta(F, w, h, b, lambda c, p, L: mo.onda(c, p, L, b * .30, b * .84, int(round(L / (b * .82))))), onda, .5, cobre=1.05, passo=.012); F.chapa(fx(-1, b * .17), VERM, .4, vario=.12, cobre=1.08, passo=.012); F.chapa(fx(b * .17, b * .22), PRETO, .4, cobre=1.08); F.chapa(fx(b * .92, b), PRETO, .4, cobre=1.08)
    for x in (b / 2, w - b / 2):
        for y in (b / 2, h - b / 2): F.chapa(((np.abs(X - x)[None] < b * .5) & (np.abs(Y - y)[:, None] < b * .5)).astype(np.float32), VERM, .4, cobre=1.08, passo=.012); [F.chapa(F.mascara(lambda c, p: mo.roseta(c, p, x, y, b * .36, 8, .2, q)), k, .5, cobre=1.05) for q, k in ((0, CREME), (1, '#e6c98a'), (2, AZUL))]


def polvo(P):
    """The octopus on the floor before the throne: every arm rolled at its end like the spirals on the wall."""
    w = 1.8; F = parede(w, w, 1024, 1024, 29); mar(F, '#2f6f90', '#5f9ab0', .15, .010, 1); T = Tela(F, larg=.007)
    for x, y, H, a, s_ in ((.17, .20, .52, 1.2, 1), (1.62, .22, .46, 1.9, 2), (.22, 1.62, .40, -.75, 3), (1.60, 1.60, .42, -2.3, 4), (.90, .16, .24, 1.5, 5)): alga(T, x, y, H, a, ('#7fa06a', '#5d8a6a')[s_ % 2], s_)
    concha(T, .36, 1.22, .13, .5); concha(T, 1.50, .92, .12, 2.6, '#e6c98a'); ourico(T, 1.28, 1.60, .085); ourico(T, .52, .20, .075); peixe(T, .72, 1.60, .17, -.2, OCRE, False, CREME, VERM); peixe(T, 1.40, .24, .15, .35, VERM, True, CREME, OCRE); T.assenta(ang=.4, seed=1)
    T = Tela(F, '#2a1a18', .009); corpo, esc, luz = '#e9b98c', '#a63a2a', '#f8e6c8'; ox, oy = .90, .90
    B = [(.25, 1.18, 1.0, 8.6, 1), (.25, 1.18, 1.0, 8.6, -1), (-.30, 1.26, 1.5, 8.4, 1), (-.34, 1.22, 1.6, 8.2, -1), (-.80, 1.12, .9, 9.2, 1), (-.84, 1.10, 1.0, 9.0, -1), (-1.28, .92, -.6, -9.4, 1), (-1.32, .96, -.5, -8.8, -1)]
    for a0, L, k1, k2, lado in B:
        n = 90; t = np.linspace(0, 1, n); an = a0 + k1 * t + k2 * t ** 3.4; Q = np.stack([np.cumsum(np.cos(an)) * L / n + .045, np.cumsum(np.sin(an)) * L / n - .02], 1) * [lado, 1] + [ox, oy]; W = .098 * (1 - t) ** .72 + .012; p_ = fita(Q, W); T.f(p_, corpo, True); N = np.stack([-np.gradient(Q[:, 1]), np.gradient(Q[:, 0])], 1); N /= np.hypot(*N.T)[:, None]; s_ = -lado * np.sign(k2)
        with T.corte(p_): T.lava(fita(Q + N * W[:, None] * .34 * s_, W * .34), esc, .75, .010); T.lava(fita(Q - N * W[:, None] * .20 * s_, W * .20), luz, .8, .008)
        j = 14.
        while j < n - 4: i = int(j); c = Q[i] - N[i] * W[i] * .28 * s_; T.d(*c, W[i] * .20, luz, '#7a2c20', .0045); T.d(*c, W[i] * .07, '#7a2c20'); j += max(2.2, W[i] * .50 / (L / n))
    m = curva([(0, .06), (-.10, .09), (-.145, .17), (-.172, .28), (-.160, .39), (-.105, .49), (.0, .54), (.105, .49), (.160, .39), (.172, .28), (.145, .17), (.10, .09)], 9, True) + [ox, oy - .06]; T.f(m, corpo, True)
    with T.corte(m): T.lava(m[:len(m) // 2] - [.02, 0], esc, .55, .035); [T.d(ox + r_[0], oy + r_[1], r_[2], esc) for r_ in ((-.03, .43, .018), (.06, .38, .022), (-.07, .33, .016), (.03, .29, .015), (.10, .29, .014), (-.02, .36, .012))]; T.lava(m[len(m) // 2:len(m) // 2 + 20] - [.03, .02], luz, .8, .02)
    for sg in (1, -1): x, y = ox + sg * .092, oy + .085; T.d(x, y, .070, corpo, True); T.d(x, y, .052, '#fbf3e2', True, .006); T.d(x, y, .036, '#c98a3c', True, .005); T.f(curva([(x - .026, y), (x, y + .013), (x + .026, y), (x, y - .013)], 6, True), PRETO, None)
    T.assenta(vario=.12, ang=1., seed=2); moldura_mar(F, w, w, .13, CREME, AZUL); F.tempo(.22, .10, .0, .6); F.z *= .5; F.r = np.clip(F.r - .32, .30, 1); P.mural('polvo', 'polvo', (0, 0, 1, 1), (w, w)); return F.assa(raios=(.004, .012))


def golfinho(T, x, y, k, g=0., vira=False, curvo=.55):
    """A dolphin in its leap: the back blue, the wavering ochre line along the flank, the belly pale, the beak in its smile."""
    B = lambda p: (lambda p: np.stack([(1 / curvo + p[:, 1]) * np.sin(p[:, 0] * curvo), (1 / curvo + p[:, 1]) * np.cos(p[:, 0] * curvo) - 1 / curvo], 1))(np.asarray(p, float)); sm = lambda p, n=8: B(curva(p, n)); ln = .016
    with T.em(x, y, k, vira, g):
        for a, c in ((-1, '#24566f'), (1, AZUL)): T.f(np.vstack([sm([(-.86, .0), (-1.00, .07 * a + .01), (-1.13, .22 * a), (-1.27, .27 * a)]), sm([(-1.27, .27 * a), (-1.18, .10 * a), (-1.12, .0), (-.86, -.02)])]), c, True, ln)
        T.f(np.vstack([sm([(.16, .24), (.02, .44), (-.18, .53), (-.30, .50)]), sm([(-.30, .50), (-.20, .40), (-.18, .24)])]), AZUL, True, ln)
        P = np.vstack([sm([(1.02, -.035), (.90, .02), (.77, .07), (.66, .185), (.42, .27), (.10, .295), (-.25, .24), (-.60, .10), (-.90, .03)], 9), sm([(-.90, -.03), (-.60, -.075), (-.25, -.185), (.12, -.245), (.45, -.20), (.68, -.115), (.80, -.085), (.98, -.080), (1.02, -.035)], 9)]); T.f(P, '#f4ead4', True, ln)
        cima = np.vstack([sm([(1.05, -.03), (.90, .0), (.76, .02), (.60, .015), (.40, .055), (.10, .075), (-.25, .05), (-.60, .015), (-.95, .0)], 9), B([(q, .45) for q in np.linspace(-.95, 1.05, 24)])])
        with T.corte(P):
            T.f(cima, AZUL, None); T.lava(np.vstack([sm([(.52, .225), (.10, .270), (-.30, .205)], 8), sm([(-.30, .185), (.10, .235), (.50, .195)], 8)]), '#8fbccd', .75, .012); T.lava(sm([(.9, -.11), (.4, -.26), (-.2, -.24), (-.6, -.10), (-.1, -.13), (.4, -.14)]), '#c99a6c', .55, .04)
            q = np.linspace(-.92, .66, 80); T.l(B(np.stack([q, .036 + .055 * np.exp(-((q - .12) / .5) ** 2) - .045 + .014 * np.sin(q * 17)], 1)), [.012, .046, .050, .044, .012], OCRE); T.l(B(np.stack([q, .036 + .055 * np.exp(-((q - .12) / .5) ** 2) - .085 + .014 * np.sin(q * 17)], 1)), [.004, .013, .013, .004], VERM)
        T.l(sm([(1.0, -.042), (.86, -.032), (.72, -.042), (.63, -.012)], 7), [.010, .014, .012, .005]); T.d(*B([(.60, .058)])[0], .036, '#fbf3e2', True, .012); T.d(*B([(.605, .058)])[0], .018, PRETO)
        T.f(np.vstack([sm([(.36, -.10), (.28, -.30), (.10, -.44), (-.02, -.46)]), sm([(-.02, -.46), (.04, -.32), (.16, -.13)])]), '#2b6484', True, ln)


def golfinhos(P):
    """The dolphins at play over the net of the sea, the shoal of little fish between them, the rocks of the bottom and the shore."""
    w, h = 3.6, 1.8; F = parede(w, h, 2048, 1024, 37); mar(F, '#ecdfc3', '#6fa0b2', .17, .012, 3); T = Tela(F); cores = [('#6f9aab', '#2e6c8e'), ('#e0b566', '#a8702c'), ('#d39a86', '#a63a2a'), ('#e6d6b4', '#c98a3c')]
    rochas(T, 0, w, .33, .06, 5, .36, cores)
    with T.em(w, h, 1, False, pi): rochas(T, 0, w, .29, .06, 8, .36, cores)
    for x, y, H, a, s_ in ((.38, .28, .44, 1.4, 1), (1.72, .26, .40, 1.7, 2), (3.20, .28, .48, 1.5, 3), (2.52, 1.54, .30, -1.5, 4), (1.22, 1.56, .26, -1.7, 6)): alga(T, x, y, H, a, ('#7fa06a', '#5d8a6a')[s_ % 2], s_)
    concha(T, 1.12, .30, .10, .4); ourico(T, 2.62, .28, .075); concha(T, 2.94, .28, .09, 2.2, '#e6c98a'); T.assenta(ang=.3, seed=1); T = Tela(F, larg=.007)
    for x, y, k, g, c, v, l_ in ((.44, 1.24, .20, .3, VERM, 0, OCRE), (1.40, .56, .19, .15, OCRE, 0, VERM), (2.36, 1.42, .17, -.3, VERM, 1, OCRE), (1.62, .88, .16, .1, '#24566f', 0, VERM), (3.18, .82, .18, .35, OCRE, 1, VERM), (.36, .86, .15, -.2, '#24566f', 1, VERM), (2.84, .50, .15, -.15, VERM, 1, OCRE), (1.36, 1.46, .14, .4, '#24566f', 1, OCRE)): peixe(T, x, y, k, g, c, bool(v), '#fbf3e2', l_)
    T.assenta(ang=.5, seed=2); T = Tela(F, larg=.009); golfinho(T, .92, 1.06, .50, .30, False, .62); golfinho(T, 2.38, .86, .52, -.10, False, .66); golfinho(T, 1.74, 1.32, .29, -.25, False, .6); golfinho(T, 3.06, 1.30, .30, .20, True, .6); T.assenta(vario=.11, ang=.8, seed=3)
    moldura_mar(F, w, h, .13, CREME, AZUL); F.tempo(.22, .10, .0, .6); F.z *= .5; F.r = np.clip(F.r - .32, .30, 1); P.mural('golfinhos', 'golfinhos', (0, 0, 1, 1), (w, h)); return F.assa(raios=(.004, .012))



FAZ = {'lirios': lirios, 'procissao': procissao, 'procissao-2': volta, 'palmeira': palmeira, 'polvo': polvo, 'golfinhos': golfinhos, 'baixas': baixas, 'altas': altas, 'gesso': gesso, 'ortostato': ortostato, 'ondas-fresco': ondas_fresco, 'jardim': jardim, 'quadros': quadros, 'teto-espiral': teto_espiral}
w_, j_ = (lambda q, *f: ('webp', q, *f)), (lambda q: ('jpeg', q)); mural_ = dict(heroi=1, a=w_(78), n=w_(72), o=w_(40)); faixa_ = dict(a=w_(70), n=w_(50), o=w_(36)); pedra_ = dict(a=w_(84), n=w_(66), o=w_(50))
GUARDA = {'lirios': mural_, 'procissao': mural_, 'procissao-2': mural_, 'palmeira': dict(mural_, a=w_(70)), 'polvo': mural_, 'golfinhos': mural_, 'baixas': dict(faixa_, heroi=1), 'altas': dict(faixa_, heroi=1), 'gesso': pedra_, 'ortostato': pedra_, 'ondas-fresco': pedra_, 'jardim': dict(mural_, heroi=0), 'quadros': pedra_, 'teto-espiral': faixa_}

if __name__ == '__main__':
    if MEIO:                                             # (a quick look at half the size: nothing kept)
        os.makedirs(DIR, exist_ok=True)
        for nome in [a for a in sys.argv[1:] if not a.startswith('--')] or FAZ: t = time.time(); a = FAZ[nome](Pacote('classico')); ver(a, os.path.join(DIR, nome + '-meio.png')); print('%s: %s, %.1f s' % (nome, a[0].shape, time.time() - t), flush=True)
    else: of.banca(FAZ, GUARDA, '-2')
