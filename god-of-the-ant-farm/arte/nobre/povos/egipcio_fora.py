# egipcio_fora: what the Egyptian palace wears outside — «a noite de estrelas sobre o papiro» (planos/vitrine.md §9): the king before
# the falcon god in giant sunk relief on the pylon, the winged sun of its gate, the seated colossi, the sphinxes, the cedar doors
# banded with bronze, the feathered cornice, the bound torus, the strips of (invented) signs, the painted limestone of the walls.
#   VENV/bin/python arte/nobre/povos/egipcio_fora.py [what …] [--pesa | --grava]
# what: rei sol porta faixas bloco liso colosso esfinge (all of them by default). Each is made and kept in $NOBRE_RASCUNHO; --grava writes
# js/nobre-egipcio-3.js with what is there; --pesa writes it beside them, only to weigh it. A relief is drawn once as heights
# (relevo.py): its large forms go into the mesh, the fine ones stay in the normal map — the mould is grego_fora.py's.
import os, pickle, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.dirname(AQUI)]
import grego_fora as gf
from grego_fora import f, mo, nd, np, skia, Folha, Pacote, ruido, lin, hexa, ver, mapas, pano_, recorte, longe, leves, tempfile
from cores import EGIPCIO as C_

DIR = os.path.join(os.environ.get('NOBRE_RASCUNHO') or os.path.join(tempfile.gettempdir(), 'nobre-egipcio'), 'fora')
AZUL, GESSO, VERM, TURQ, OCRE, VERDE, PRETO, CALC = (C_[k] for k in ('azul', 'gesso', 'vermelho', 'turquesa', 'ocre', 'verde', 'preto', 'calcario'))
OURO, OURO_ASP, BRONZE, CEDRO = '#e9bb62', .34, C_['bronze'], '#6b3a20'
via, cur, bez, fita = mo.via, mo.curva, mo.bez, mo.fita
P_ = lambda pts: (lambda c, p: c.drawPath(via(np.asarray(pts, float), True), p))          # (a shape by its corners)
S_ = lambda pts, n=10: (lambda c, p: c.drawPath(via(cur(np.asarray(pts, float), n, True), True), p))  # (a shape by a smooth line)


def calcario(F, seed=1, forca=.16):
    """Limestone under a thin wash: the grain of the stone, a warm cloud, the chisel's hand."""
    F.c[:] = lin(hexa(CALC)); n = ruido(F.ny, F.nx, .9 * F.px, seed, 5, F.em_x, F.em_y); g = ruido(F.ny, F.nx, max(4, .02 * F.px), seed + 5, 3, F.em_x, F.em_y); F.c *= (1 + n * forca + g * .07)[..., None]; F.r[:] = np.clip(.80 + n * .05 + g * .05, .5, 1); F.z += g * .0009; return F


def tinge(F, m, cor, k=.93, asp=.72, seed=3, vario=.20):
    """Paint of earth on stone: its tone moves, it is thin where the hand lifted."""
    if not hasattr(F, '_n') or F._n.shape != F.z.shape: F._n = ruido(F.ny, F.nx, .10 * F.px, 71, 4, F.em_x, F.em_y); F._g = ruido(F.ny, F.nx, max(3, .012 * F.px), 73, 3, F.em_x, F.em_y)
    F.pinta(m, cor, k, asp, 0); F.c *= (1 + (F._n * vario + F._g * .08) * (m > .3))[..., None]; return F
def doura(F, m, k=1.): F.pinta(m, OURO, k, OURO_ASP, 1); return F


# ------------------------------ the figures: men and gods as the canon draws them (units: eighteen from the sole to the brow) ------------------------------
class Risco:
    """A figure drawn part over part, facing right or left (vira): each a shape in the canon's units, its colour, its height over the sunk ground. (Each mask is kept by its box only.)"""
    def __init__(self, F, x, y, u, vira=False): self.F, self.x, self.y, self.u, self.v = F, x, y, u, vira; self.tudo = np.zeros(F.z.shape, np.uint8); self.lay = []
    def mask(self, d):
        def g(c, p): c.save(); c.translate(self.x, self.y); c.scale(-self.u if self.v else self.u, self.u); d(c, p); c.restore()
        return self.F.mascara(g)
    def guarda(self, m):
        b = m > .02; L, C = np.where(b.any(1))[0], np.where(b.any(0))[0]
        if not len(L): return None
        g = np.s_[max(0, L[0] - 3):L[-1] + 4, max(0, C[0] - 3):C[-1] + 4]; return g, (m[g] * 255).astype(np.uint8)
    def poe(self, d, cor, alto=.5, larg=.45, dentro=None, jeito='redondo', ouro=False, conta=True):
        m = self.mask(d); r = np.zeros(m.shape, np.uint8)
        if dentro is not None: m = m * (dentro > 127)
        k = self.guarda(m)
        if k is None: return r
        self.lay.append((*k, cor, alto, larg, jeito, ouro)); r[k[0]] = k[1]
        if conta: np.maximum(self.tudo, r, out=self.tudo)
        return r
    def risca(self, pts, w, m=None, cor=None, fundo=.10):
        q = self.mask(lambda c, p: [c.drawPath(fita(q, w, (1, 1)), p) for q in pts]) * (1 if m is None else (m > 127)); k = self.guarda(q)
        if k: self.lay.append((*k, cor, -fundo, w * .5, 'risco', False))
    def talha(self, fundo):
        """Cut into the wall: the outline deep and sheer, the bodies swelling inside it, never above the wall's face."""
        F, u = self.F, self.u; z = np.zeros_like(F.z); n = ruido(F.ny, F.nx, .10 * F.px, 71, 4); g_ = ruido(F.ny, F.nx, max(3, .012 * F.px), 73, 3)
        for g, m, cor, a, l, j, o in self.lay:
            m = m.astype(np.float32) / 255; d = np.maximum(nd.distance_transform_edt(np.pad(m > .5, 1))[1:-1, 1:-1] - .5, 0) / F.px; t = np.clip(d / (l * u), 0, 1); s = np.sqrt(np.maximum(1 - (1 - t) ** 2, 0)); zz = z[g]
            if cor: k = (m * (.90 if o else .93))[..., None]; c = lin(hexa(OURO if o else cor)) * (1 + (0 if o else (n[g] * .20 + g_[g] * .08))[..., None] if not o else 1); F.c[g] = F.c[g] * (1 - k) + c * k; F.r[g] = F.r[g] * (1 - k[..., 0]) + (OURO_ASP if o else .72) * k[..., 0]; F.m[g] = F.m[g] * (1 - k[..., 0]) + (1 if o else 0) * k[..., 0]
            z[g] = zz + s * a * u if j == 'risco' else np.where(m > .5, zz * .12 + (.25 + .75 * s) * a * u, zz)
        T = self.tudo.astype(np.float32) / 255; b = (T > .5); d = F.dist(T, teto=.35 * u); alto = float(np.percentile(z[b], 99.5)); z = np.minimum(z, alto) - alto; cont = np.interp(d, [0, .05 * u, .22 * u], [1, .8, 0]).astype(np.float32); F.z = np.where(b, -fundo * .22 + z * (fundo * .62 / alto) - cont * fundo * .40, F.z).astype(np.float32); self.lay = []


def perna(dx, topo=0.):
    a = np.array([(.22, 7.4), (.10, 6.2), (.16, 5.45), (-.14, 4.5), (-.40, 3.2), (-.62, 2.0), (-.60, 1.35), (.05, .96), (.85, .62), (1.38, .34), (1.42, .02), (.2, .0), (-1.62, .0), (-1.84, .30), (-1.56, .95), (-1.34, 1.7), (-1.52, 2.7), (-1.78, 3.8), (-1.70, 4.7), (-1.48, 5.5), (-1.60, 7.4)]); a[:, 0] += dx + topo * np.clip(a[:, 1] / 7.4, 0, 1); return a
def braco(o, c, m, r=(.56, .46, .30)): return fita(np.concatenate([bez(o, np.add(o, np.subtract(c, o) * .4), np.add(c, np.subtract(o, c) * .25), c, 14), bez(c, np.add(c, np.subtract(m, c) * .2), np.add(m, np.subtract(c, m) * .3), m, 14)[1:]]), [r[0] * 2, r[0] * 1.9, r[1] * 2, r[1] * 2.1, r[2] * 2], (1, 0))
TRONCO = [(-1.10, 11.0), (-1.22, 12.2), (-1.60, 13.6), (-2.15, 14.5), (-3.05, 14.9), (-3.18, 15.7), (-2.6, 16.25), (-1.0, 16.55), (-.62, 17.2), (.42, 17.2), (.9, 16.55), (2.6, 16.25), (3.18, 15.7), (3.05, 14.9), (2.1, 14.6), (1.78, 13.7), (1.35, 12.4), (1.12, 11.0)]


def corpo(R, pele, saia, faixa, peito, colar):
    """Legs, tail, kilt, corselet, broad collar: what the king and the god have the same."""
    R.poe(P_(np.concatenate([bez((-1.1, 11), (-2.4, 10.6), (-2.5, 7), (-2.35, 3.4), 20), bez((-2.75, 3.3), (-2.9, 7), (-2.8, 11), (-1.0, 11.4), 20)])), OCRE, .30, .2)  # (the bull's tail, from the belt)
    R.poe(S_(perna(3.05, -1.35)), pele, .42, .7); R.poe(S_(perna(0)), pele, .55, .7)
    for d in (1.90, 0): R.risca([bez((d - .02, 5.75), (d - .42, 5.55), (d - .45, 5.1), (d - .12, 4.95), 10), bez((d - 1.30, 4.6), (d - .95, 3.8), (d - 1.0, 2.9), (d - 1.02, 2.2), 12)], .07, None, '#5e2416', .06)
    for d in (3.05, 0): R.risca([[(d - 1.95, .28), (d + 1.3, .10)], bez((d - .3, 1.35), (d + .1, .9), (d + .5, .8), (d + .55, .15), 10)], .14, cor=GESSO, fundo=.05)  # (sandals)
    k = [(-1.18, 11.2), (-1.62, 10.0), (-1.95, 8.6), (-2.05, 6.9), (-1.9, 6.55), (1.2, 6.6), (3.55, 6.95), (3.35, 7.6), (2.2, 9.6), (1.15, 11.2)]; m = R.poe(P_(cur(k, 6, True)), saia, .72, .8)
    R.risca([bez((-.9 + i * .22, 11), (-1.2 + i * .30, 9.6), (-1.75 + i * .42, 8), (-2.0 + i * .52, 6.5), 12) for i in range(1, 7)] , .07, m, '#b9a98a', .07); R.risca([bez((.75, 11), (1.4 + i * .12, 9.6), (1.9 + i * .27, 8.2), (1.75 + i * .42, 6.4), 12) for i in range(5)], .07, m, '#b9a98a', .07)
    a = R.poe(P_([(-.05, 11.0), (.55, 11.0), (1.45, 6.5), (.10, 6.35)]), faixa, .82, .15)  # (the apron with its bars, two cobras at its foot)
    for i in range(7): y = 10.4 - i * .58; R.poe(P_([(-.4, y), (1.8, y), (1.8, y - .22), (-.4, y - .22)]), (OCRE, GESSO, VERM)[i % 3], .88, .08, a, conta=False)
    R.poe(P_([(-.02, 6.4), (1.5, 6.55), (1.55, 7.0), (0, 6.85)]), OURO, .95, .12, ouro=True)
    t = R.poe(P_(cur(TRONCO, 5, True)), pele, .66, .9); c = R.poe(P_([(-1.3, 11), (1.3, 11), (1.75, 13.4), (1.55, 14.5), (.9, 14.7), (-1.0, 14.7), (-1.9, 14.3), (-1.6, 13.4)]), peito[0], .80, .5, t)
    for j in range(9):  # (its feathers, laid like scales)
        for i in range(9): x, y = -1.85 + i * .44 + .22 * (j % 2), 11.55 + j * .37; R.poe(lambda q, p, x=x, y=y: mo.oval(q, p, x, y, .20, .30), peito[1 + (i + j) % 2], .90, .16, c, conta=False)
    for s in (-1, 1): R.poe(P_(np.add([(-.16, 14.5), (.16, 14.5), (.16, 16.4), (-.16, 16.4)], (s * 1.05, 0))), peito[1], .86, .12, t, conta=False)
    b = R.poe(P_([(-1.32, 10.75), (1.26, 10.75), (1.3, 11.5), (-1.32, 11.5)]), faixa, .95, .2); R.risca([[(-1.3 + i * .32, 10.8), (-1.3 + i * .32, 11.45)] for i in range(9)], .08, b, OCRE, .05); R.poe(lambda q, p: mo.oval(q, p, -.02, 11.12, .52, .30), OURO, 1.05, .2, ouro=True)
    for r, cor, au in ((2.75, colar[0], 0), (2.36, OURO, 1), (2.16, colar[1], 0), (1.76, GESSO, 0), (1.62, colar[2], 0), (1.18, OURO, 1)):  # (the broad collar: rows of drops)
        m = R.poe(lambda q, p, r=r: mo.oval(q, p, -.05, 16.75, r * 1.02, r * .92), cor, .90 + (2.75 - r) * .05, .16, t, ouro=bool(au), conta=False)
    R.risca([[(-.05 + np.cos(a) * 2.2, 16.75 + np.sin(a) * 2.0), (-.05 + np.cos(a) * 2.72, 16.75 + np.sin(a) * 2.48)] for a in np.linspace(-np.pi + .1, -.1, 26)], .07, t, OURO, .06)


def bracadeira(R, m, a, b, w=1.3): d = np.subtract(b, a); d = d / np.hypot(*d); n = np.array([-d[1], d[0]]); R.poe(P_([np.add(a, n * w / 2), np.add(b, n * w / 2), np.subtract(b, n * w / 2), np.subtract(a, n * w / 2)]), OURO, .92, .14, m, ouro=True, conta=False)


def rei(R):
    pele = '#a2502f'; fa = braco((2.75, 15.45), (3.9, 13.1), (6.5, 14.0)); m = R.poe(lambda c, p: c.drawPath(fa, p), pele, .40, .5); bracadeira(R, m, (5.4, 13.6), (6.0, 13.8))
    corpo(R, pele, GESSO, AZUL, (TURQ, AZUL, VERDE), (AZUL, TURQ, VERM))
    # what he brings: a tall bunch of papyrus and lotus bound with ribbons
    B = (6.75, 14.1)
    for i, (a, L, t) in enumerate(((-.36, 4.6, 0), (.36, 4.6, 0), (-.18, 5.6, 1), (.18, 5.6, 1), (0, 6.5, 0))):
        T = np.array([B[0] + np.sin(a) * L, B[1] + np.cos(a) * L]); R.poe(lambda c, p, T=T: c.drawPath(fita([(B[0] - np.sin(a) * 2.2, B[1] - 2.6), B, T], .24), p), VERDE, .42, .12)
        if t: R.poe(lambda c, p, T=T: mo.lotus(c, p, T[0], T[1] - .2, 1.5, -a, 1), AZUL, .55, .2); R.poe(lambda c, p, T=T: mo.lotus(c, p, T[0], T[1] - .2, 1.5, -a, 0), GESSO, .62, .15)
        else: R.poe(P_(mo.poe([(0, 0), (.35, .45), (.95, 1.45), (.55, 1.62), (0, 1.68), (-.55, 1.62), (-.95, 1.45), (-.35, .45)], T[0], T[1] - .1, -a)), TURQ, .58, .25); R.risca([mo.poe([(0, .1), (k * .24, 1.55)], T[0], T[1] - .1, -a) for k in range(-3, 4)], .06, None, OCRE, .05)
    m = R.poe(lambda c, p: c.drawPath(braco((-2.7, 15.45), (-.1, 12.75), (6.35, 13.7)), p), pele, .92, .5); bracadeira(R, m, (4.9, 13.3), (5.5, 13.45)); bracadeira(R, m, (-1.9, 14.7), (-1.45, 14.3), 1.5); R.poe(P_(cur([(6.1, 13.35), (6.9, 13.45), (7.15, 13.8), (7.05, 14.25), (6.4, 14.3), (6.05, 14.0)], 6, True)), pele, 1.0, .25); R.risca([[(6.45, 13.5 + k * .2), (7.05, 13.62 + k * .2)] for k in range(3)], .05, None, '#6d2f1c', .06)
    # the head: the face from the side, the eye from the front, the blue crown of war with its cobra, two ribbons behind
    for k in (0, 1): R.poe(P_(np.concatenate([bez((-1.1, 17.6), (-1.9, 17.2), (-1.8 - k * .5, 15.6), (-2.3 - k * .55, 14.2 + k * .5), 14), bez((-1.95 - k * .55, 14.0 + k * .5), (-1.45 - k * .4, 15.4), (-1.5, 16.8), (-.9, 17.2), 14)])), (VERM, GESSO)[k], .50, .12)
    R.poe(P_(cur([(1.02, 19.1), (1.12, 18.55), (1.10, 18.30), (1.34, 17.95), (1.62, 17.62), (1.52, 17.46), (1.24, 17.42), (1.42, 17.25), (1.36, 17.10), (1.40, 16.95), (1.20, 16.82), (1.20, 16.55), (.95, 16.38), (.35, 16.55), (-.65, 16.7), (-.95, 17.4), (-1.0, 18.6), (-.6, 19.4)], 5, True)), pele, .95, .55)
    R.poe(P_(np.concatenate([bez((.82, 16.55), (1.0, 16.0), (1.05, 15.5), (1.35, 14.9), 10), bez((1.80, 14.95), (1.6, 15.5), (1.5, 16.1), (1.22, 16.5), 10)])), AZUL, 1.0, .15)
    c = R.poe(P_(cur([(1.16, 18.62), (1.28, 19.3), (1.15, 20.3), (.45, 21.55), (-.35, 21.95), (-1.25, 21.55), (-1.75, 20.55), (-1.55, 19.7), (-1.25, 18.9), (-1.15, 17.5), (-.80, 17.3), (-.55, 17.7), (-.62, 18.25), (-.2, 18.55), (.4, 18.5)], 6, True)), AZUL, 1.15, .7)
    for j in range(8):
        for i in range(8): x, y = -1.6 + i * .42 + .21 * (j % 2), 18.95 + j * .37; R.poe(lambda q, p, x=x, y=y: mo.disco(q, p, x, y, .085), OCRE, 1.28, .08, c, conta=False)
    b = R.poe(P_([(1.20, 18.45), (1.30, 18.80), (-.6, 18.55), (-1.22, 18.75), (-1.2, 18.4), (-.6, 18.2)]), OURO, 1.25, .12, ouro=True)
    R.poe(P_(np.concatenate([bez((1.15, 18.6), (1.75, 18.7), (1.7, 19.4), (1.35, 19.55), 10), bez((1.45, 19.95), (2.1, 19.7), (2.05, 18.6), (1.2, 18.35), 10)])), OURO, 1.2, .1, ouro=True)
    olho(R); R.poe(lambda q, p: mo.oval(q, p, -.45, 17.85, .24, .42, .15), pele, 1.15, .15); R.risca([bez((-.55, 18.1), (-.2, 18.1), (-.25, 17.7), (-.45, 17.6), 8)], .06, None, '#6d2f1c', .06); R.risca([[(1.08, 17.22), (1.40, 17.24)], bez((1.22, 17.62), (1.3, 17.5), (1.42, 17.5), (1.5, 17.52), 6)], .06, None, '#5e2416', .07)


def olho(R, x=.72, y=18.02, k=1.):
    o = lambda s: P_(np.concatenate([bez((x - .42 * s, y), (x - .15, y + .24 * s), (x + .2, y + .20 * s), (x + .40 * s, y - .04), 10), bez((x + .40 * s, y - .04), (x + .1, y - .16 * s), (x - .2, y - .14 * s), (x - .42 * s, y), 10)]))
    R.poe(o(1.3), PRETO, 1.10, .06, conta=False); R.poe(o(.95), '#f4ecd8', 1.16, .06, conta=False); R.poe(lambda c, p: mo.disco(c, p, x + .04, y + .02, .135), PRETO, 1.18, .06, conta=False); R.risca([[(x - .4, y), (x - 1.0, y + .02)], bez((x - .55, y + .36), (x - .1, y + .55), (x + .2, y + .5), (x + .42, y + .30), 10)], .10, None, PRETO, .03)


def deus(R):
    pele = '#b98a3c'; m = R.poe(lambda c, p: c.drawPath(braco((2.75, 15.45), (3.7, 13.2), (5.3, 13.9)), p), pele, .40, .5); bracadeira(R, m, (4.4, 13.5), (4.9, 13.7))
    # the sceptre: a straight staff, forked at its foot, a beast's long ears and snout for a head
    X = 5.45; R.poe(P_([(X - .13, .1), (X + .13, .1), (X + .13, 17.6), (X - .13, 17.6)]), OCRE, .62, .12); R.poe(P_(np.concatenate([bez((X - .13, 17.2), (X - .1, 18), (X + .1, 18.3), (X + .9, 18.0), 10), bez((X + 1.0, 18.35), (X + .4, 18.75), (X + .2, 18.9), (X - .1, 19.6), 10), [(X - .35, 19.5), (X - .22, 18.6), (X - .4, 18.0)]])), OCRE, .62, .12); R.poe(P_([(X - .4, 0), (X - .12, 0), (X, .55), (X + .12, 0), (X + .4, 0), (X + .13, 1.0), (X - .13, 1.0)]), OCRE, .62, .12)
    corpo(R, pele, OCRE, VERM, (VERDE, TURQ, AZUL), (TURQ, AZUL, VERM)); m = R.poe(lambda c, p: c.drawPath(braco((-2.75, 15.4), (-3.35, 12.6), (-2.95, 9.9)), p), pele, .92, .5); bracadeira(R, m, (-3.15, 10.9), (-3.1, 10.35)); bracadeira(R, m, (-3.05, 14.2), (-3.15, 13.6), 1.5)
    R.poe(P_(cur([(-3.35, 9.95), (-2.6, 10.0), (-2.5, 9.4), (-2.75, 9.05), (-3.25, 9.05), (-3.45, 9.4)], 6, True)), pele, 1.0, .25); R.poe(lambda c, p: mo.oval(c, mo.traca(p, .26), -2.95, 8.75, .28, .46), OURO, .85, .12, ouro=True); R.poe(P_([(-3.09, 8.3), (-2.81, 8.3), (-2.72, 6.5), (-3.18, 6.5)]), OURO, .85, .12, ouro=True); R.poe(P_([(-3.75, 8.35), (-2.15, 8.35), (-2.15, 8.02), (-3.75, 8.02)]), OURO, .85, .12, ouro=True)
    m = R.poe(P_(cur([(5.05, 13.6), (5.8, 13.65), (5.95, 14.0), (5.85, 14.4), (5.1, 14.45), (4.9, 14.0)], 6, True)), pele, 1.0, .25)
    # the head of a falcon in a long wig, the sun upon it
    w = R.poe(P_(cur([(.4, 19.35), (-.5, 19.45), (-1.3, 18.9), (-1.6, 17.8), (-1.75, 16.2), (-1.9, 14.7), (-.75, 14.6), (-.5, 16.2), (.35, 16.4), (.55, 15.6), (.35, 14.5), (1.35, 14.45), (1.4, 16.0), (1.05, 17.2)], 6, True)), AZUL, 1.10, .5); R.risca([bez((.3 - i * .28, 19.4 - i * .06), (-.5 - i * .2, 18.6), (-1.0 - i * .1, 17), (-.85 - i * .13, 14.6), 12) for i in range(8)] + [bez((.62 + i * .2, 17), (.6 + i * .2, 16.2), (.5 + i * .22, 15.4), (.5 + i * .22, 14.5), 8) for i in range(4)], .09, w, OCRE, .06)
    h = R.poe(P_(cur([(-.25, 19.35), (.55, 19.42), (1.15, 19.0), (1.75, 18.55), (2.10, 18.0), (1.95, 17.45), (1.72, 17.75), (1.35, 17.65), (.95, 17.2), (.2, 16.75), (-.55, 17.0), (-.85, 18.1)], 6, True)), GESSO, 1.2, .5); R.poe(P_(cur([(1.30, 18.88), (1.75, 18.55), (2.10, 18.0), (1.95, 17.45), (1.72, 17.75), (1.40, 17.80)], 6, True)), PRETO, 1.28, .2, conta=False)
    R.poe(P_(cur([(.55, 18.1), (.75, 17.2), (.35, 16.9), (.15, 17.4), (.25, 18.0)], 6, True)), PRETO, 1.24, .1, h, conta=False); R.poe(P_(cur([(-.8, 18.1), (.1, 18.5), (.2, 19.4), (-.4, 19.5), (-1, 18.9)], 6, True)), TURQ, 1.24, .2, h, conta=False); R.poe(lambda c, p: mo.disco(c, p, .62, 18.45, .34), PRETO, 1.3, .06, conta=False); R.poe(lambda c, p: mo.disco(c, p, .62, 18.45, .24), OURO, 1.34, .06, ouro=True, conta=False); R.poe(lambda c, p: mo.disco(c, p, .64, 18.45, .13), PRETO, 1.36, .06, conta=False)
    R.poe(lambda c, p: mo.disco(c, p, -.1, 21.15, 1.72), OURO, 1.1, .3, ouro=True); R.poe(lambda c, p: mo.disco(c, p, -.1, 21.15, 1.42), VERM, 1.3, 1.2, conta=False); R.poe(lambda c, p: c.drawPath(fita(bez((1.35, 20.2), (2.4, 20.3), (1.7, 21.3), (2.05, 21.9), 16), [.2, .3, .42, .5, .2]), p), OURO, 1.2, .15, ouro=True)


# ------------------------------ the signs: birds, reeds, eyes, waves, suns — a hand's inventions, that say nothing ------------------------------
def signo(k, c, p):
    """One sign in a cell of 1 × 1, its foot at y 0."""
    k = k % 14; F_ = lambda pts, w, t=(1, 1): c.drawPath(fita(np.asarray(pts, float), w, t), p); S2 = lambda pts: c.drawPath(via(cur(np.asarray(pts, float), 8, True), True), p); r = lambda *a: mo.ret(c, p, *a)
    if k == 0: S2([(.28, .30), (.36, .62), (.42, .86), (.58, .95), (.72, .88), (.90, .80), (.70, .74), (.68, .60), (.66, .42), (.50, .26), (.20, .06), (.02, .02), (.12, .16)]); F_([(.48, .3), (.46, .02), (.64, .02)], .055); F_([(.58, .32), (.58, .10)], .05)                 # a bird that stands
    elif k == 1: S2([(.42, .30), (.30, .60), (.34, .88), (.52, .99), (.62, .82), (.60, .50), (.56, .30)]); F_([(.49, .4), (.49, .0)], .075)                                                                                                     # a reed
    elif k == 2: F_([(x, .50 + .10 * (1 if i % 2 else -1)) for i, x in enumerate(np.linspace(.02, .98, 11))], .10); F_([(x, .20 + .10 * (1 if i % 2 else -1)) for i, x in enumerate(np.linspace(.02, .98, 11))], .10)                          # water
    elif k == 3: F_(bez((.03, .46), (.25, .80), (.70, .78), (.97, .44), 14), .07); F_(bez((.03, .46), (.3, .26), (.65, .28), (.97, .44), 14), .06); mo.disco(c, p, .52, .52, .14); F_(bez((.45, .3), (.4, .15), (.25, .05), (.12, .16), 10), .055)                 # an eye
    elif k == 4: mo.disco(c, p, .5, .55, .30)                                                                                                                                                                                                     # the sun
    elif k == 5: S2([(.30, .05), (.70, .05), (.80, .45), (.62, .66), (.64, .82), (.36, .82), (.38, .66), (.20, .45)]); r(.30, .84, .70, .92)                                                                                                      # a jar
    elif k == 6: S2([(.05, .12), (.25, .22), (.38, .60), (.5, .22), (.62, .60), (.75, .22), (.95, .12), (.95, .02), (.05, .02)])                                                                                                                  # two hills
    elif k == 7: mo.lotus(c, p, .5, .18, .80); F_([(.5, .25), (.5, .0)], .07)                                                                                                                                                                    # a lotus
    elif k == 8: F_(bez((.05, .10), (.5, .02), (.75, .20), (.72, .50), 16), .10); F_(bez((.72, .50), (.70, .70), (.60, .80), (.64, .94), 10), .13); F_([(.62, .92), (.80, .90)], .07)                                                                  # a cobra
    elif k == 9: r(.08, .06, .92, .20); r(.08, .32, .20, .90); r(.80, .32, .92, .90); r(.44, .32, .56, .90)                                                                                                                                       # a door
    elif k == 10: mo.oval(c, p, .5, .62, .40, .20); [F_([(x, .5), (x - .04, .06)], .06) for x in (.24, .36, .66, .78)]; F_([(.86, .66), (.98, .86), (.90, .92)], .09)                                                                                  # a calf
    elif k == 11: F_(bez((.10, .15), (.40, .35), (.70, .35), (.95, .62), 14), .10); mo.oval(c, p, .22, .20, .16, .09, .3); S2([(.55, .42), (.35, .75), (.12, .92), (.20, .66)])                                                                       # a bird in flight
    elif k == 12: r(.44, .02, .56, .98); r(.28, .74, .72, .82); r(.28, .60, .72, .68); r(.28, .46, .72, .54)                                                                                                                                      # a pillar
    else: S2([(.10, .10), (.90, .10), (.84, .34), (.5, .46), (.16, .34)]); mo.disco(c, p, .5, .68, .14)                                                                                                                                             # a basket and its fruit
COR_S = (TURQ, VERDE, AZUL, PRETO, VERM, VERM, OCRE, AZUL, OCRE, VERM, '#7a4a2a', TURQ, AZUL, VERDE)


def signos(F, cel, fundo=.012, seed=1):
    """Signs cut in their cells [(x, y, side)], each its colour."""
    g = np.random.default_rng(seed); ant = -1; todos = np.zeros_like(F.z)
    por = {}
    for x, y, l in cel:
        k = int(g.integers(0, 14)); k = (k + 1) % 14 if k == ant else k; ant = k; por.setdefault(k, []).append((x, y, l))
    for k, L in por.items():
        def d(c, p):
            for x, y, l in L: c.save(); c.translate(x, y); c.scale(l, l); signo(k, c, p); c.restore()
        m = F.mascara(d); tinge(F, m, COR_S[k], .90); todos = np.maximum(todos, m)
    e = F.dist(todos, teto=.03); F.z = np.where(todos > .5, -fundo * (1 - .55 * np.clip(e / .022, 0, 1) ** .7), F.z).astype(np.float32); return todos


def acaba(F, po=.55, qu=.22, chuva=.12):
    F.mao(.0009, .05); F.gasta(poeira='#8a6a45', k_po=po, k_qu=qu, r=.014); g = np.clip(ruido(F.ny, F.nx, .25 * F.px, 41, 5, F.em_x, F.em_y) * 1.5 - .35, 0, .55); F.pinta(np.clip(g * 1.0, 0, .5) * (F.m < .5), CALC, .55); F.c *= (1 - chuva * np.clip(ruido(F.ny, F.nx, .12 * F.px, 43, 4, F.em_x, F.em_y), 0, 1))[..., None]


PW, PH = 5.0, 5.6
def painel():
    """The king brings papyrus and lotus to the god of the sun; over them the night with its stars and three columns of signs."""
    F = Folha(PW, PH, 180, 2, em_x=False, W=896, H=1004, seed=7); calcario(F, 4); u = .204; y0 = .36
    # the sky, bent down at its ends, the ground, a frame of coloured bars
    F.perfil([(0, 0)]); b = F.mascara(lambda c, p: (mo.ret(c, p, .20, PH - .42, PW - .20, PH - .14))); tinge(F, b, AZUL); F.cava(b, .018, 'chanfro', .02); est = F.mascara(lambda c, p: [mo.roseta(c, p, x, PH - .28, .085, 5, .3) for x in np.linspace(.38, PW - .38, 17)]); F.poe(est, .012, 'redondo', .02, 'soma'); doura(F, est)
    ch = F.mascara(lambda c, p: mo.ret(c, p, .20, .14, PW - .20, .32)); tinge(F, ch, VERM); F.cava(ch, .012, 'chanfro', .02); f2 = F.mascara(lambda c, p: [mo.ret(c, p, .20 + i * .40, .16, .20 + i * .40 + .18, .30) for i in range(12)]); tinge(F, f2, OCRE)
    for x in (.07, PW - .07):  # (the bars down its sides)
        for i in range(28): q = F.mascara(lambda c, p: mo.ret(c, p, x - .045, .10 + i * .197, x + .045, .10 + i * .197 + .17)); tinge(F, q, (AZUL, GESSO, VERM, GESSO, VERDE, GESSO)[i % 6]); F.cava(q, .008, 'chanfro', .01)
    A = Risco(F, 1.28, y0, u); rei(A); print('  rei', flush=True); B = Risco(F, 3.86, y0, u, True); deus(B)
    # signs in columns between rules: over the king's flowers, behind each
    T = nd.maximum_filter(np.maximum(A.tudo, B.tudo), int(.05 * F.px)).astype(np.float32) / 255; l = .235; cel = []
    livre = lambda x, y: T[max(0, int(F.ny - (y + l) * F.py)):int(F.ny - y * F.py), max(0, int(x * F.px)):int((x + l) * F.px)].max(initial=0) < .1
    for x in (.24, .50, 1.75, 2.02, 2.29, 2.56, 2.83, 4.28, 4.55):
        for j in range(17):
            y = PH - .76 - j * .27
            if y > .45 and livre(x, y): cel.append((x, y, l * .92))
    A.talha(.068); B.talha(.068); signos(F, cel, .016, 5); r = F.mascara(lambda c, p: [mo.ret(c, p, x - .022, PH - .50 - n, x - .012, PH - .50) for x, n in ((1.75, .55), (2.02, .55), (2.29, .55))]) * (T < .3); tinge(F, r, AZUL)
    acaba(F); return F


# ------------------------------ the sheet of the front (2048 × 1024) ------------------------------
W, H = 2048, 1024
LUG = {'painel-rei': (0, 0, 896, 1004), 'porta-folha': (904, 0, 292, 1020), 'portao-folha': (1204, 0, 484, 1020), 'sol-alado': (1696, 0, 256, 1020)}
def uvde(n): x, y, w, h = LUG[n]; return ((x + .6) / W, 1 - (y + h - .6) / H, (x + w - .6) / W, 1 - (y + .6) / H)
def deita(m): a, n, o = m; n = np.rot90(np.asarray(n), 1).copy(); n = np.stack([-n[..., 1], n[..., 0], n[..., 2]], -1); return [np.rot90(a, 1).copy(), n, np.rot90(o, 1).copy()]  # (a sheet laid on its side: its relief's arrows turn with it)


def vidro(M):
    """The same skin seen in a glass (the other tower's)."""
    V, N, U, T = M; k = np.array([-1., 1, 1]); return V * k, N * k, U, np.asarray(T)[:, ::-1]


def faz_rei():
    F = painel(); mp = mapas(F, .045); uv = uvde('painel-rei'); A = pano_(F, .045, .060, uv, None, 3800); A = (A[0] - [0, 0, 0], *A[1:]); B = longe(A, 760); return dict(mapa=mp, modelos={'painel-rei': [A, B], 'painel-rei-2': [vidro(A), vidro(B)]})


def faz_sol():
    """The sun with its two cobras between spread wings, gilt and painted: 4.4 × 1.1 m."""
    F = Folha(4.4, 1.1, 232, 2, em_x=False, W=1020, H=256, seed=9, cor=OCRE); cx, cy = 2.2, .60; cam = []
    def poe(d, cor, a, l, au=False, jeito='redondo'):
        m = F.mascara(d); cam.append(m); F.poe(m, a, jeito, l, 'sobre', F.z * .35); (doura(F, m) if au else tinge(F, m, cor)); return m
    poe(lambda c, p: [c.drawPath(via(np.concatenate([bez((cx + s * .1, .92), (cx + s * .8, 1.10), (cx + s * 1.7, .95), (cx + s * 2.16, .72), 24), bez((cx + s * 2.12, .62), (cx + s * 1.4, .34), (cx + s * .8, .18), (cx + s * .1, .30), 24)]), True), p) for s in (-1, 1)], AZUL, .03, .06)
    for fila, (n, L0, y, cor, w) in enumerate(((15, .52, .70, (AZUL, TURQ), .135), (13, .30, .74, (VERM, OCRE), .12), (11, .17, .82, (TURQ, GESSO), .10))):
        for par in (0, 1):
            def d(c, p):
                for s in (-1, 1):
                    for i in range(n):
                        if i % 2 != par: continue
                        t = (i + .6) / n; X = .22 + t * (1.86 - fila * .22); y1 = y + .10 * np.sin(t * 2.6) - .10 * t * t * (1.6 - fila * .4); g = .10 + t * (.95 if fila == 0 else .6); L = L0 * (1 - .42 * t) * (1 if fila else (1.02 - .1 * t)); Q = bez((0, 0), (.02, -L * .35), (.0, -L * .7), (-.03, -L), 14); c.drawPath(fita(mo.poe(Q, cx + s * X, y1, 0, 1) @ np.eye(2) if False else np.array([[cx + s * (X + q[0] * np.cos(g) - q[1] * np.sin(g)), y1 + q[0] * np.sin(g) + q[1] * np.cos(g)] for q in Q]), [w * .7, w, w * .95, w * .55]), p)
            poe(d, cor[par], .040 + .016 * fila + .005 * par, .035)
    poe(lambda c, p: [c.drawPath(fita(bez((cx + s * .15, .84), (cx + s * .8, 1.02), (cx + s * 1.6, .94), (cx + s * 2.14, .70), 30), [.09, .08, .065, .03]), p) for s in (-1, 1)], None, .10, .04, True)
    for s in (-1, 1): poe(lambda c, p: c.drawPath(fita(np.concatenate([bez((cx + s * .10, .32), (cx + s * .30, .22), (cx + s * .46, .30), (cx + s * .40, .44), 14), bez((cx + s * .40, .44), (cx + s * .36, .54), (cx + s * .50, .56), (cx + s * .50, .68), 12)[1:]]), [.05, .07, .08, .12, .16, .13, .05]), p), None, .13, .05, True)
    poe(lambda c, p: mo.disco(c, p, cx, cy, .335), None, .15, .07, True); q = poe(lambda c, p: mo.disco(c, p, cx, cy, .275), VERM, .10, .26); F.r = np.where(q > .5, .42, F.r)
    m = nd.binary_closing(np.maximum.reduce(cam) > .5, iterations=int(.02 * F.px)); m = nd.binary_dilation(m, iterations=int(.008 * F.px)); F.mao(.0008, .03); F.gasta(k_po=.6, k_qu=.25); mp = deita(mapas(F, .012)); u0, v0, u1, v1 = uvde('sol-alado'); A = list(recorte(F, m, (0, 0, 1, 1), .035, .02, .014, 5200, .008, borda=.03)); U = A[2]; A[2] = np.stack([u0 + (1 - U[:, 1]) * (u1 - u0), v0 + U[:, 0] * (v1 - v0)], 1); return dict(mapa=mp, modelos={'sol-alado': [tuple(A), longe(tuple(A), 900)]}, ver=F.assa())


def folha_porta(w, nome, px, tri):
    """A leaf of cedar boards under five bands of bronze, papyrus and lotus in the fields, a sun on the great band; the gate's (wider) the same, two thickets of papyrus. Reliefs to 6 cm."""
    h = 4.2 if nome == 'porta-folha' else 3.6; F = Folha(w, h, 244, 3, em_x=False, W=px, H=1020, seed=31, cor=CEDRO, asp=.55); X = (np.arange(F.nx) + .5) / F.px; Y = ((F.ny - np.arange(F.ny) - .5) / F.py)[:, None]; nb = 5 if w < 1.5 else 8; t = X / w * nb; i = t.astype(int); r = np.random.default_rng(4); fio = ruido(F.ny, F.nx, .012 * F.px, 5, 4) * .5 + ruido(F.ny, max(8, F.nx), .05 * F.px, 8, 3) * .5
    from scipy.ndimage import zoom
    g = ruido(max(16, F.ny // 14), F.nx, .010 * F.px, 6, 4); g = zoom(g, (F.ny / g.shape[0], 1), order=1)[:F.ny]; F.c *= (1 + g * .42 + r.uniform(-.14, .14, nb)[i])[..., None]; F.r = np.clip(F.r + g * .10, .3, 1); F.z += .024 + g * .0014; d = np.minimum(t - i, 1 - (t - i)) * w / nb; F.z -= np.clip(1 - d / .010, 0, 1) * .010
    br = lambda m, a, l, j='chanfro', cor=BRONZE: (F.poe(m, a, j, l, 'soma'), F.pinta(m, cor, 1, .36, 1)); ou = lambda m, a, l, j='redondo': (F.poe(m, a, j, l, 'soma'), doura(F, m))
    ys = [.0, h * .25, h * .50, h * .75, h - .24]; al = [.24, .20, .30, .20, .24]; faixas = F.mascara(lambda c, p: [mo.ret(c, p, 0, y, w, y + a) for y, a in zip(ys, al)] + [mo.ret(c, p, 0, 0, .075, h), mo.ret(c, p, w - .075, 0, w, h)]); br(faixas, .012, .008); n = ruido(F.ny, F.nx, .08 * F.px, 9, 4); F.c *= (1 + n * .22 * faixas)[..., None]
    cr = F.mascara(lambda c, p: [mo.disco(c, p, x, y + b, .019) for y, a in zip(ys, al) for b in (.035, a - .035) for x in np.linspace(.0375, w - .0375, int(w / .12))] + [mo.disco(c, p, x, y, .017) for x in (.0375, w - .0375) for y in np.arange(.3, h - .3, .115)]); ou(cr, .016, .018)
    for y, a in zip(ys, al):  # (waves and lotus along the bands)
        if a == .30: continue
        q = F.mascara(lambda c, p: [mo.lotus(c, p, x, y + .055, .125, 0, None) for x in np.linspace(.16, w - .16, max(3, int(w / .22)))]); F.poe(q, .010, 'redondo', .010, 'soma'); F.pinta(q, '#b98142', .9, .32, 1)
    y = ys[2] + .15; cx = [w / 2] if w < 1.5 else [w * .30, w * .70]
    for x in cx:  # (the sun over its two cobras)
        q = F.mascara(lambda c, p: mo.disco(c, p, x, y + .02, .185)); F.z = np.where(q > .5, .040, F.z); ou(q, .026, .05); q = F.mascara(lambda c, p: mo.disco(c, p, x, y + .02, .145)); F.poe(q, .012, 'redondo', .12, 'soma'); F.pinta(q, VERM, .85, .4, 0)
        for s in (-1, 1): ou(F.mascara(lambda c, p: c.drawPath(fita(np.concatenate([bez((x + s * .14, y - .11), (x + s * .26, y - .17), (x + s * .34, y - .10), (x + s * .31, y - .02), 12), bez((x + s * .31, y - .02), (x + s * .29, y + .06), (x + s * .36, y + .08), (x + s * .36, y + .16), 10)[1:]]), [.03, .04, .055, .085, .07, .03]), p)), .026, .025)
    for k in range(4):  # (the fields: papyrus standing in water, alternately in flower and in bud)
        a, b = ys[k] + al[k] + .05, ys[k + 1] - .05; hh = b - a; xs = np.linspace(.20, w - .20, 5 if w < 1.5 else 9); st = F.mascara(lambda c, p: [c.drawPath(fita([(x, a + .06), (x, a + hh * (.80 if (j + k) % 2 else .62))], [.030, .020]), p) for j, x in enumerate(xs)]); br(st, .014, .012, 'redondo', '#8f6a34')
        for par in (0, 1):
            q = F.mascara(lambda c, p: [c.drawPath(via(mo.poe([(0, 0), (.035, .05), (.095, hh * .17), (.06, hh * .185), (0, hh * .19), (-.06, hh * .185), (-.095, hh * .17), (-.035, .05)], x, a + hh * .78), True), p) if (j + k) % 2 else mo.oval(c, p, x, a + hh * .66, .034, .075) for j, x in enumerate(xs) if (j + k) % 2 == par]); ou(q, .024, .022) if par else br(q, .024, .022, 'redondo', '#a8783a')
        rv = F.mascara(lambda c, p: [c.drawPath(fita([(x, a + hh * .80), (x + d, a + hh * .955)], .008), p) for j, x in enumerate(xs) if (j + k) % 2 for d in (-.05, -.025, 0, .025, .05)]); F.cava(rv, .006, 'redondo', .004); F.pinta(rv, '#4a3318', .7)
        ag = F.mascara(lambda c, p: [c.drawPath(fita([(X_, a + .03 + dy + .012 * (1 if i % 2 else -1)) for i, X_ in enumerate(np.arange(.10, w - .08, .035))], .010), p) for dy in (0, .035)]); br(ag, .010, .005, 'redondo', '#a8783a')
    fu = F.fundos(.018); F.c *= (1 - .60 * fu)[..., None]; F.r = np.clip(F.r + fu * .28, 0, 1); qu = F.quinas(.006) * .5; F.c = F.c + (np.minimum(F.c * 1.6, 1) - F.c) * qu[..., None]; F.pinta(np.clip(fu * 1.2 - .55, 0, .4) * (F.m > .5), '#4f6f5c', .5); mp = mapas(F, .010); A = pano_(F, .012, .028, uvde(nome), None, tri, True); B = longe(A, 640); return dict(mapa=mp, modelos={nome: [A, B]})


# ------------------------------ what runs along a wall (one sheet of 1024 × 1024, 3.2 m round) ------------------------------
ALT = [('rodape-fora', 1.10), ('signos-fora', .56), ('kheker-fora', .56), ('toro-fora', .20), ('gola-fora', .78)]
def faixas():
    tot = sum(h for _, h in ALT); out = []; tr = {}; y = 0
    for i, (n, h) in enumerate(ALT):
        v0, v1 = round(y / tot * 1024), round((y + h) / tot * 1024); y += h; F = Folha(3.2, h, 320, 2, em_x=True, W=1024, H=v1 - v0, seed=10 + i); calcario(F, 14 + i); L = 3.2
        if n == 'rodape-fora':  # (the palace's face: tall niches between piers, each a door in little, over a black foot)
            F.perfil([(0, .03), (.17, .03), (.17, .012), (1.0, .012), (1.0, .03), (1.10, .03)]); tinge(F, F.faixa(0, .17), PRETO, .9); tinge(F, F.faixa(.165, .185), OCRE); N_ = 8; u = L / N_
            for q, (w, y0, y1, cor, fu) in enumerate(((.17, .21, .97, GESSO, .008), (.125, .21, .93, VERM, .022), (.088, .21, .89, GESSO, .010), (.058, .21, .84, AZUL, .022))): m = F.mascara(lambda c, p: [mo.ret(c, p, (j + .5) * u - w, y0, (j + .5) * u + w, y1) for j in range(N_)]); F.z -= F.secao(m, 'chanfro', .005) * fu; tinge(F, m, cor)
            m = F.mascara(lambda c, p: [mo.ret(c, p, (j + .5) * u - .05, .70 + k * .0, (j + .5) * u + .05, .82) for j in range(N_) for k in (0,)]); tinge(F, m, VERDE); F.poe(m, .010, 'chanfro', .006, 'soma'); m = F.mascara(lambda c, p: [mo.disco(c, p, (j + .5) * u, .76, .032) for j in range(N_)]); tinge(F, m, OCRE); F.poe(m, .010, 'redondo', .02, 'soma')
            for j in range(N_ + 1): 
                for k in range(9): m = F.mascara(lambda c, p: mo.ret(c, p, j * u - .021, .22 + k * .082, j * u + .021, .22 + k * .082 + .066)); tinge(F, m, (AZUL, VERM, VERDE)[(k + j) % 3]); F.cava(m, .005, 'chanfro', .006)
        elif n == 'signos-fora':
            F.perfil([(0, .006), (.03, .006), (.03, 0), (.53, 0), (.53, .006), (.56, .006)]); tinge(F, F.faixa(.035, .06), AZUL); tinge(F, F.faixa(.50, .525), AZUL); signos(F, [(j * .32 + .02, .10, .29) if j % 3 else (j * .32 + .05, .10 if k else .30, .165) for j in range(10) for k in ((0,) if j % 3 else (0, 1))], .013, 11)
        elif n == 'kheker-fora':  # (bundles of reeds tied near their heads)
            g = F.faixa(0, .56); tinge(F, g, GESSO); tinge(F, F.faixa(0, .035), AZUL); tinge(F, F.faixa(.035, .055), OCRE); N_ = 16; u = L / N_
            for d, cor, a in ((lambda c, p: [c.drawPath(via(cur(np.array([(-.075, .07), (-.062, .24), (-.040, .335), (-.088, .50), (-.05, .52), (0, .455), (.05, .52), (.088, .50), (.040, .335), (.062, .24), (.075, .07)]) + [(j + .5) * u, 0], 6, True), True), p) for j in range(N_)], AZUL, .016), (lambda c, p: [mo.oval(c, p, (j + .5) * u, .20, .032, .10) for j in range(N_)], VERDE, .010), (lambda c, p: [mo.ret(c, p, (j + .5) * u - .05, .315, (j + .5) * u + .05, .355) for j in range(N_)], VERM, .010), (lambda c, p: [mo.disco(c, p, (j + .5) * u, .425, .030) for j in range(N_)], OCRE, .010)): m = F.mascara(d); F.poe(m, a, 'redondo', .03, 'soma'); tinge(F, m, cor)
        elif n == 'toro-fora':
            F.perfil([(.10 + .10 * np.sin(a), .10 * np.cos(a) - .10) for a in np.linspace(-np.pi / 2, np.pi / 2, 20)]); F.z *= .15; N_ = 16; m = F.mascara(lambda c, p: [c.drawPath(fita([(j * .2 + s * .05, 0), (j * .2 - s * .05, .20)], .022), p) for j in range(N_ + 1) for s in (-1, 1)] + [mo.ret(c, p, j * .2 + .085, 0, j * .2 + .115, .20) for j in range(N_)]); F.poe(m, .006, 'redondo', .008, 'soma'); tinge(F, m, VERM); k = F.mascara(lambda c, p: [mo.ret(c, p, j * .2 + .062, 0, j * .2 + .082, .2) for j in range(N_)] + [mo.ret(c, p, j * .2 + .118, 0, j * .2 + .138, .2) for j in range(N_)]); tinge(F, k, AZUL)
        else:  # (the cavetto: palm leaves side by side, blue, red, green, a white rib between; the square lip over them)
            N_ = 32; u = L / N_; tinge(F, F.faixa(0, .60), GESSO)
            for q, cor in enumerate((AZUL, VERM, AZUL, VERDE)): m = F.mascara(lambda c, p: [c.drawPath(via(np.concatenate([[(j * u + .010, 0), (j * u + u - .010, 0)], bez((j * u + u - .010, .50), (j * u + u - .012, .555), (j * u + u * .7, .585), (j * u + u / 2, .585), 8), bez((j * u + u / 2, .585), (j * u + u * .3, .585), (j * u + .012, .555), (j * u + .010, .50), 8)]), True), p) for j in range(q, N_, 4)]); F.poe(m, .012, 'redondo', .035, 'soma'); tinge(F, m, cor); 
            v = F.mascara(lambda c, p: [mo.ret(c, p, j * u + u / 2 - .005, .02, j * u + u / 2 + .005, .54) for j in range(N_)]); F.cava(v, .005, 'redondo', .005); tinge(F, v, OCRE, .8); F.perfil([(0, 0), (.605, 0), (.605, .02), (.78, .02)]); tinge(F, F.faixa(.62, .645), AZUL, .9); m = F.faixa(.735, .78); tinge(F, m, OCRE, .85)
        F.z *= 1.25; acaba(F, .55, .22, .10); out.insert(0, F.assa()); tr[n] = (v0 / 1024, v1 / 1024, h)
    return dict(mapa=[np.concatenate([o[i] for o in out]) for i in range(3)], trims=tr)


def bloco():
    """Painted limestone in long courses: fine joints, a course a tone apart, the wash worn off here and there, a rare patch where a corner was set anew."""
    F = Folha(3.0, 1.5, 341, 2, em_x=True, em_y=True, W=1024, H=512, seed=21); calcario(F, 6, .13); r = np.random.default_rng(4); X, Y = np.meshgrid((np.arange(F.nx) + .5) / F.px, (F.ny - np.arange(F.ny) - .5) / F.py); pt = ruido(F.ny, F.nx, 9, 5, 2, True, True); cor = np.ones_like(F.z)
    for j in range(3):
        xs = np.array([(0, 1.05, 1.75), (.42, 1.12, 2.20), (.20, 1.30, 2.32)][j]); y0 = j * .5
        for a, b in zip(xs, np.append(xs[1:], xs[0] + 3.0)): q = (X - a) % 3.0; L = b - a; d = np.minimum(np.minimum(q, L - q), np.minimum(Y - y0, y0 + .5 - Y)); m = (q < L) & (Y >= y0) & (Y < y0 + .5); F.z = np.where(m, np.interp(d, [0, .003, .010, .03], [-.009, -.006, -.001, 0]) + pt * .0011, F.z).astype(np.float32); cor = np.where(m, 1 + r.uniform(-.06, .04), cor)
    F.c *= cor[..., None]; w = np.clip(ruido(F.ny, F.nx, .5 * F.px, 31, 6, True, True) * 1.4 + .35, 0, 1); F.pinta(w, '#e6d9bd', .55, .74); fu = F.fundos(.010); F.c *= (1 - .45 * fu)[..., None]; n = ruido(F.ny, F.nx, .7 * F.px, 33, 5, True, True); F.c *= (1 - .10 * np.clip(n, 0, 1))[..., None] * np.array([1, .985, .95]); F.gasta(poeira='#8a6a45', k_po=.45, k_qu=.2); return dict(mapa=F.assa())


def liso():
    """The same stone with no joint, near white: what is turned, a step, a mast, a roof's earth (its colour takes any tint)."""
    F = Folha(1.6, 1.6, 320, 2, em_x=True, em_y=True, W=512, H=512, seed=23); calcario(F, 4, .10); F.c[:] = F.c / F.c.mean((0, 1)) * lin(hexa('#e9e0cc')); F.z += ruido(F.ny, F.nx, 60, 3, 7, True, True) * .0004; F.gasta(k_po=.3, k_qu=.1); return dict(mapa=F.assa())


# ------------------------------ the guardians: the king enthroned, the lion with his face ------------------------------
def cabeca_rei(o, e, coroa=True):
    """The king's head in his striped cloth, o the middle of the skull, e its scale (metres a head of .68): (its prims, the cloth's, the gilded ones)."""
    from forma import Ellipsoid, RoundCone, RBox, Tubo, u, tira, rot_x, rot_y, rot_z
    o = np.asarray(o, float); H = lambda x, y, z: tuple(o + np.array([x, y, z]) * e); R_ = lambda *r: tuple(np.array(r) * e); E = lambda c, r, k=.05, R=None: u(Ellipsoid(H(*c), R_(*r), R), k * e); C = lambda a, b, ra, rb, k=.05: u(RoundCone(H(*a), H(*b), ra * e, rb * e), k * e); T = lambda L, r, k=.01: u(Tubo([H(*q) for q in L], [x * e for x in r]), k * e)
    F_ = [E((0, .02, 0), (.225, .30, .245)), E((0, -.13, .06), (.190, .165, .185), .07), E((0, .16, .05), (.200, .12, .19), .06), E((0, -.235, .155), (.075, .055, .06), .05), C((0, -.34, -.06), (0, -.15, -.03), .135, .14, .06)]
    F_ += [C((0, .085, .225), (0, -.045, .295), .026, .036, .030), E((0, -.052, .285), (.046, .030, .032), .02), C((-.050, -.118, .232), (.050, -.118, .232), .026, .026, .018), E((0, -.112, .246), (.052, .020, .024), .012), E((0, -.148, .240), (.046, .020, .024), .012)]
    F_ += [tira(Tubo([H(-.078, -.128, .222), H(0, -.131, .276), H(.078, -.128, .222)], [.004 * e, .006 * e, .004 * e]), .004 * e)]
    for s in (-1, 1):
        F_ += [tira(Ellipsoid(H(s * .088, .058, .235), R_(.062, .034, .030)), .030 * e), E((s * .086, .056, .200), (.047, .027, .030), .006), T([(s * .034, .052, .226), (s * .082, .090, .238), (s * .140, .062, .200), (s * .190, .052, .150)], [.006, .010, .010, .006], .006), T([(s * .036, .048, .226), (s * .084, .028, .230), (s * .138, .050, .198)], [.005, .008, .006], .006), T([(s * .030, .118, .236), (s * .090, .140, .232), (s * .165, .105, .175)], [.010, .014, .007], .010)]
        F_ += [E((s * .105, -.035, .150), (.075, .070, .070), .05), E((s * .238, .015, .005), (.030, .082, .048), .012, rot_z(-s * .25)), tira(Ellipsoid(H(s * .262, .025, .018), R_(.016, .050, .024), rot_z(-s * .25)), .010 * e)]
    B = [C((0, -.285, .165), (0, -.63, .230), .044, .064, .010)]  # (the beard, bound straight)
    N = [E((0, .150, -.055), (.275, .215, .260), .03), u(RBox(H(0, .180, .02), R_(.205, .045, .195), .035 * e), .05 * e)]
    for s in (-1, 1): N += [C((s * .218, .12, -.05), (s * .375, -.36, -.060), .078, .070, .05), C((s * .155, .08, -.14), (s * .235, -.38, -.13), .11, .10, .06), u(RBox(H(s * .182, -.555, .125), R_(.078, .220, .040), .034 * e, rot_x(-.20)), .030 * e), C((s * .30, -.33, -.04), (s * .20, -.42, .07), .055, .05, .04)]
    N += [C((0, -.05, -.20), (0, -.50, -.22), .15, .09, .08)]
    G = [T([(-.232, .128, .02), (-.170, .165, .165), (0, .180, .232), (.170, .165, .165), (.232, .128, .02)], [.020, .023, .024, .023, .020], .004), T([(0, .15, .245), (0, .20, .285), (0, .275, .262), (0, .33, .300)], [.020, .030, .048, .022], .010), T([(0, .33, .300), (0, .335, .335)], [.022, .014], .006)]
    K = []
    if coroa: K = [u(RoundCone(H(0, .30, -.05), H(0, .46, -.065), .200 * e, .238 * e), .02 * e), tira(RBox(H(0, .72, -.06), R_(.40, .12, .40), .0), .008 * e), E((0, .56, -.045), (.158, .28, .158), .008), E((0, .835, -.045), (.052, .050, .052), .03), u(RBox(H(0, .66, -.262), R_(.055, .24, .028), .015 * e, rot_x(-.08)), .03 * e)]
    return F_, B, N, G, K


def rosto_rei(o, e):
    """The face of the seated king, broad and calm: long eyes with heavy lids and the painted line drawn out to the temple, straight brows, a full mouth faintly smiling, the ears turned to the front. (its prims, where each eye is)"""
    from forma import Ellipsoid, RoundCone, Tubo, u, tira, rot_z
    o = np.asarray(o, float); H = lambda x, y, z: tuple(o + np.array([x, y, z]) * e); R_ = lambda *r: tuple(np.array(r) * e); E = lambda c, r, k=.05, R=None: u(Ellipsoid(H(*c), R_(*r), R), k * e); C = lambda a, b, ra, rb, k=.05: u(RoundCone(H(*a), H(*b), ra * e, rb * e), k * e); T = lambda L, r, k=.01: u(Tubo([H(*q) for q in L], [x * e for x in r]), k * e)
    F_ = [E((0, .02, -.01), (.226, .30, .240)), E((0, -.115, .06), (.196, .175, .185), .07), E((0, .16, .05), (.200, .12, .185), .06), E((0, -.248, .150), (.082, .056, .066), .05), C((0, -.34, -.06), (0, -.15, -.03), .140, .145, .06)]
    F_ += [C((0, .100, .222), (0, -.030, .284), .024, .034, .030), E((0, -.040, .284), (.038, .030, .032), .018), E((.040, -.046, .252), (.026, .022, .028), .014), E((-.040, -.046, .252), (.026, .022, .028), .014)]
    F_ += [E((0, -.108, .226), (.082, .020, .034), .014), E((.024, -.103, .250), (.028, .0135, .017), .010), E((-.024, -.103, .250), (.028, .0135, .017), .010), E((0, -.146, .232), (.060, .021, .030), .012)]
    F_ += [tira(Tubo([H(-.094, -.119, .196), H(-.050, -.126, .250), H(0, -.127, .268), H(.050, -.126, .250), H(.094, -.119, .196)], [.007 * e, .008 * e, .0075 * e, .008 * e, .007 * e]), .006 * e), tira(Ellipsoid(H(0, -.194, .236), R_(.060, .014, .020)), .020 * e), tira(Tubo([H(0, -.062, .284), H(0, -.092, .268)], [.007 * e, .009 * e]), .008 * e)]
    ol = []
    for s in (-1, 1):
        c = (s * .092, .050, .186); ol.append(H(*c)); F_ += [tira(Ellipsoid(H(s * .094, .054, .232), R_(.074, .040, .034)), .028 * e), E(c, (.058, .036, .038), .004)]
        F_ += [T([(s * .028, .040, .222), (s * .060, .078, .230), (s * .096, .087, .222), (s * .134, .070, .196), (s * .166, .046, .164)], [.007, .0125, .0135, .0115, .008], .005), T([(s * .028, .038, .222), (s * .064, .020, .226), (s * .100, .016, .218), (s * .140, .030, .188)], [.006, .010, .010, .007], .006)]
        F_ += [T([(s * .150, .044, .176), (s * .186, .040, .134), (s * .214, .038, .086)], [.008, .0085, .006], .005), T([(s * .024, .118, .232), (s * .078, .138, .230), (s * .140, .126, .194), (s * .200, .098, .120)], [.0115, .0145, .0125, .008], .007)]
        F_ += [E((s * .108, -.040, .146), (.078, .072, .072), .05), E((s * .246, .010, .020), (.028, .092, .058), .012, rot_z(-s * .20)), tira(Ellipsoid(H(s * .272, .022, .036), R_(.016, .056, .030), rot_z(-s * .20)), .010 * e), E((s * .250, -.076, .030), (.020, .024, .026), .012)]
    return F_, ol


def barro_colosso():
    """Seated, his hands flat on his thighs, his back to a pillar: 4.6 m with his two crowns, on his own base; 1.5 m before the wall, his back a hand into it (the strip before the palace is no deeper). Dressed
    as a king is: the pleated kilt to the knee, standing off the leg, its stiff apron between, the broad collar, the belt, the cloth of the head."""
    from forma import Ellipsoid, RoundCone, RBox, Tubo, Plane, Custom, u, tira, corta, rot_x, rot_y, rot_z
    E = lambda c, r, k=.05, R=None: u(Ellipsoid(c, r, R), k); C = lambda a, b, ra, rb, k=.05: u(RoundCone(a, b, ra, rb), k); X = lambda c, h, r=.02, k=0., R=None: u(RBox(c, h, r, R), k); T = lambda L, r, k=.01: u(Tubo(L, r), k)
    P = [X((0, .16, -.15), (.80, .16, .89), .015), X((0, .84, -.48), (.70, .54, .52), .012), X((0, 1.46, -.90), (.70, .22, .11), .012), X((0, 2.45, -.93), (.36, 1.52, .11), .02), X((0, 2.10, -.76), (.34, .70, .12), .02)]; zc = -.45
    for s in (-1, 1):  # (on the throne's sides the two plants tied round a stem; a border of rods)
        for L in ([(.46, -.88), (.46, -.04)], [(1.28, -.88), (1.28, -.04)], [(.46, -.88), (1.28, -.88)], [(.46, -.04), (1.28, -.04)]): P.append(tira(Tubo([(s * .70, *L[0]), (s * .70, *L[1])], [.016, .016], liso=False), .006))
        for q in (-1, 1): P += [tira(Tubo([(s * .70, .52, zc + q * .06), (s * .70, .76, zc + q * .09), (s * .70, .88, zc + q * .04), (s * .70, 1.02, zc + q * .17), (s * .70, 1.10, zc + q * .28)], [.018, .018, .020, .018, .030]), .008), tira(Tubo([(s * .70, .56, zc + q * .17), (s * .70, .72, zc + q * .25), (s * .70, .84, zc + q * .32)], [.012, .022, .034]), .008)]
        P += [tira(Tubo([(s * .70, .52, zc), (s * .70, 1.20, zc)], [.022, .022], liso=False), .006)]
    # the trunk: a wide chest over a narrow waist, the breast's two plates, the line down the middle
    B = [E((0, 1.70, -.52), (.40, .34, .30), .05), E((0, 2.02, -.52), (.345, .40, .245), .08), E((0, 2.42, -.52), (.50, .36, .27), .09), C((-.50, 2.665, -.52), (.50, 2.665, -.52), .172, .172, .10), C((0, 2.72, -.50), (0, 3.04, -.46), .185, .160, .06)]
    B += [tira(Tubo([(0, 2.50, -.225), (0, 2.24, -.262), (0, 1.99, -.262)], [.012, .016, .010]), .030), tira(Ellipsoid((0, 1.955, -.270), (.020, .026, .030)), .016)]
    for s in (-1, 1):
        B += [E((s * .230, 2.50, -.330), (.232, .150, .092), .07), T([(s * .06, 2.755, -.335), (s * .30, 2.790, -.360), (s * .56, 2.800, -.470)], [.022, .030, .024], .030), E((s * .150, 2.10, -.330), (.120, .200, .060), .06)]
        # the leg: the knee's cap, the shin's blade, the calf, the ankle, the foot with its toes
        B += [C((s * .245, 1.46, -.50), (s * .255, 1.44, .14), .225, .190, .06), C((s * .255, 1.42, .18), (s * .255, .56, .17), .170, .098, .05), E((s * .255, 1.08, .075), (.142, .30, .150), .06), E((s * .255, 1.44, .290), (.108, .118, .062), .035), T([(s * .255, 1.30, .335), (s * .255, 1.00, .305), (s * .255, .64, .262)], [.030, .024, .022], .040), T([(s * .175, 1.36, .300), (s * .160, 1.45, .290), (s * .195, 1.55, .280)], [.018, .022, .014], .02)]
        B += [E((s * .255, .47, .20), (.105, .13, .15), .05), E((s * (.255 - .098), .485, .20), (.030, .040, .042), .02), E((s * (.255 + .100), .470, .19), (.030, .038, .042), .02), C((s * .255, .455, .24), (s * .258, .385, .53), .112, .062, .05), X((s * .256, .348, .42), (.098, .024, .175), .022, .04)]
        B += [C((s * (.255 + x), .362, .560 - abs(x + .02) * .20), (s * (.255 + x * 1.04), .352, .668 - abs(x + .055) * .42), r, r * .92, .006) for x, r in ((-.082, .036), (-.028, .0265), (.018, .0255), (.060, .024), (.098, .022))]
        # the arm against the side, the stone left between; the forearm lying on the thigh, flat; the hand open, its fingers side by side
        B += [C((s * .10, 2.93, -.52), (s * .54, 2.72, -.53), .090, .105, .10), E((s * .605, 2.625, -.52), (.160, .185, .165), .10), C((s * .650, 2.56, -.52), (s * .668, 2.00, -.51), .146, .116, .07), E((s * .664, 2.34, -.450), (.110, .200, .112), .07), X((s * .52, 2.12, -.62), (.12, .42, .07), .02, .02), E((s * .660, 1.90, -.47), (.118, .125, .130), .06)]
        B += [u(RoundCone((s * .640, 1.875, -.42), (s * .390, 1.790, -.045), .112, .066, flat=((0, 1, 0), .82)), .04), X((s * .345, 1.764, .045), (.078, .025, .088), .024, .030, rot_y(-s * .30) @ rot_x(.06))]
        for i, L in enumerate((.165, .188, .180, .148)): x = .398 - .0385 * i; B += [T([(s * x, 1.764, .105), (s * (x - .018), 1.762, .105 + L * .5), (s * (x - .034), 1.744, .105 + L)], [.0215, .0210, .0175], .006)]
        B += [T([(s * .272, 1.764, .020), (s * .232, 1.758, .085), (s * .222, 1.746, .160)], [.027, .025, .019], .014)]
    # the kilt: a cloth over the two thighs to the knee, its hem a true edge; the apron standing out between, three-cornered, to the shins
    saia = [C((s * .245, 1.470, -.46), (s * .255, 1.452, .30), .268, .246, .05) for s in (-1, 1)] + [X((0, 1.46, -.18), (.26, .180, .42), .08, .05), E((0, 1.72, -.52), (.418, .24, .318), .06), corta(Plane((0, 0, .262), (0, 0, 1), ((-9, -9, -9), (9, 9, 9))), .010), corta(Plane((0, 1.905, 0), (0, 1, 0), ((-9, -9, -9), (9, 9, 9))), .006)]
    av = lambda Q: np.maximum.reduce([np.abs(Q[:, 0]) - np.interp(Q[:, 1], [.92, 1.60], [.150, .055]), Q[:, 1] - 1.62, .92 - Q[:, 1], np.abs(Q[:, 2] - np.interp(Q[:, 1], [.92, 1.60], [.345, .270])) - np.interp(Q[:, 1], [.92, 1.60], [.050, .060])]) * .9
    avental = [u(Custom(av, ((-.20, .88, .14), (.20, 1.66, .44))), .010)]
    cinto = [E((0, 1.870, -.52), (.402, .058, .300), .0)]
    aneis = [u(Tubo([(s * .665 + np.cos(a) * .142, y, -.515 + np.sin(a) * .142) for a in np.linspace(0, 2 * np.pi, 17)], [r] * 17), .0) for s in (-1, 1) for y, r in ((2.335, .020), (2.300, .024), (2.265, .020))] + [u(Tubo([(s * (.415 + np.cos(a) * .088 * .86), 1.80 + np.sin(a) * .074, -.075 + np.cos(a) * s * .0 - np.cos(a) * .088 * .5 * -1) for a in np.linspace(0, 2 * np.pi, 17)], [.017] * 17), .0) for s in (-1, 1)]
    # the cloth of the head: one surface, tight over the skull with a true edge above the brows, spreading in two wings from the temples to the shoulders, and falling before them in two lappets
    o, e = (0, 3.44, -.42), 1.13; _, bb, _, G, _ = cabeca_rei(o, e, False); c, ol = rosto_rei(o, e); H = lambda x, y, z: tuple(np.asarray(o) + np.array([x, y, z]) * e)
    def redondo(ds, r): D = np.stack(ds, -1) + r; return np.minimum(D.max(-1), 0) + np.sqrt((np.maximum(D, 0) ** 2).sum(-1)) - r
    def touca(Q): q = (Q - np.asarray(o)) / e; x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]; d = (np.sqrt((x / .262) ** 2 + ((y - .03) / .315) ** 2 + ((z + .015) / .275) ** 2) - 1) * .27; return np.maximum(d, (.128 + .02 * (x / .25) ** 2 - y) * np.where(z > -.02, 1., -1.) - np.where(z > -.02, 0, .5)) * e * .85
    def asas(Q): q = (Q - np.asarray(o)) / e; x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]; w = np.interp(y, [-.44, -.36, -.10, .10, .24, .34], [.375, .385, .325, .268, .205, .10]); zf = np.interp(y, [-.44, -.10, .12, .30], [.055, .010, .060, .02]) - .25 * np.maximum(x - .18, 0); zb = np.interp(y, [-.44, .10, .32], [-.20, -.255, -.17]) + .30 * np.maximum(x - .10, 0); return redondo([x - w, z - zf, zb - z, y - .33, -.43 - y], .035) * e * .8
    def pontas(Q): q = (Q - np.asarray(o)) / e; x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]; c = np.interp(y, [-.80, -.40, -.28], [.165, .190, .235]); w = np.interp(y, [-.80, -.36], [.072, .098]); zc = np.interp(y, [-.80, -.66, -.50, -.36, -.26], [.128, .150, .140, .075, .010]) - .22 * np.maximum(x - .16, 0); return redondo([np.abs(x - c) - w, np.abs(z - zc) - .036, -.79 - y, y + .26], .022) * e * .8
    N = [u(Custom(touca, (H(-.30, .08, -.32), H(.30, .37, .30))), .03), u(Custom(asas, (H(-.44, -.50, -.32), H(.44, .38, .16))), .035), u(Custom(pontas, (H(-.36, -.86, -.12), H(.36, -.20, .26))), .030), E(H(0, -.46, -.24), (.13, .16, .09), .08)]
    # the two crowns: the red one a flaring drum, open above, its tall back; out of it the white one, long, swelling, drawn in to a knob
    r_ = lambda t, a, b: np.interp(t, a, b)
    def rubra(Q): q = (Q - np.asarray(o)) / e; y = q[:, 1]; d = np.hypot(q[:, 0], (q[:, 2] + .05) / 1.04); fora_ = d - r_(y, [.24, .60], [.232, .292]); return np.maximum.reduce([fora_, y - .60, .20 - y, np.where(y > .50, r_(y, [.50, .60], [.18, .255]) - d, -1.)]) * e * .92
    def branca(Q): q = (Q - np.asarray(o)) / e; y = q[:, 1]; d = np.hypot(q[:, 0], q[:, 2] + .05 + .06 * np.clip(y - .3, 0, 1)); return np.maximum.reduce([d - r_(y, [.30, .45, .60, .72, .84, .925, .955], [.205, .214, .202, .168, .118, .080, .070]), y - .955, .30 - y]) * e * .86
    bx = (H(-.45, .15, -.45), H(.45, 1.10, .40)); K = [u(Custom(rubra, bx), .004), u(RBox(H(0, .69, -.292), (.072 * e, .30 * e, .012 * e), .020 * e, rot_x(-.10)), .018 * e)]; Kb = [u(Custom(branca, bx), .004), u(Ellipsoid(H(0, .985, -.090), (.082 * e, .072 * e, .082 * e)), .020 * e)]
    G = G + [u(Tubo([H(0, .46, .200), H(0, .58, .285), H(0, .70, .345), H(0, .775, .330), H(0, .775, .275), H(0, .725, .268), H(0, .715, .300)], [.018 * e, .018 * e, .017 * e, .016 * e, .015 * e, .014 * e, .013 * e]), .004)]
    return P, B, saia, avental, cinto + aneis, c, bb, N, G, K, Kb, ol


def pinta_guarda(m, lod1, tela, tri, dens_id, base_, tom, faz, **k):
    """Baked and painted: hard red stone polished by hands and wind, the colour still in its hollows."""
    from tinta import Tela, pedra, ouro as _our
    import tinta as t
    leve = f.decima(m, tri, uv=True, angulo=60); pc = [f.Peca(dens_id, m, leve, gaiola=.022, id=1)]; dens = f.empacota(pc, tela, 4); nomes = [q for q in m.A if q != 'x']; M_ = f.grava(pc, tela, tuple(nomes), ao=14, ao_longe=1.2, ao_perto=.06); T = Tela(M_, dens if np.isscalar(dens) else 300)
    g = t.ruido(T.P, .009, 3, 3); g2 = t.ruido(T.P, .5, 5, 3); cor = lin(hexa(base_)) * (1 + (g[..., None] - .5) * .40) * (1 + (g2[..., None] - .5) * .25); rosa = t.passo(.60, .80, g); cor = cor * (1 - rosa[..., None] * .38) + lin(hexa(tom)) * rosa[..., None] * .38; T.poe((cor, .52 + .12 * (g - .5), 0., g * .0006)); faz(T, t); T.suja('#3a281c', .8, .15, longe=.5); T.gasta(.55, 1.3); chuva = t.passo(.5, .78, t.ruido(T.P * [1, .22, 1], .09, 9, 4)); T.cor = T.cor * (1 - .16 * chuva[..., None]); a, n, o = T.fim(); l = f.lods(pc, None, .16); return dict(mapa=[a, n, o], lods=l)


def colosso():
    import ver as w
    P, B, S, V_, D, c, bb, N, G, K, Kb, ol = barro_colosso(); h = float(os.environ.get('PASSO', .009)); t0 = time.time(); tudo = S + V_ + P + B + D + c + bb + N + G + K + Kb; m = f.barro(tudo, h, coarse=6); V = m.V; print('  barro', len(m.F), '%.0f s' % (time.time() - t0), flush=True)
    X, Y, Z = V.T; q = lambda L, r=.006: f.perto(L, V, r); ps = f.passo; pano = np.maximum(q(S), q(V_)) * ps(.330, .340, Y); cara = q(c); nem = q(N, .010) * (1 - cara) * (1 - q(G)); tronco = q(B) * (1 - pano) * (1 - nem) * (1 - q(D))
    # the broad collar: from the root of the neck to the breast, six rings; the belt between two lines
    rg = np.hypot(X, np.where(Y < 2.90, (Y - 2.90) * .98, 0)); col = tronco * (Y > 2.30) * (Y < 2.96) * (Z > -.56) * ps(.560, .552, rg) * ps(.600, .560, np.abs(X)); ci = q(D[:1], .012) * (Y > 1.80) * (Y < 1.93)
    m.marca(nemes=nem, saia=pano, avental=q(V_), ouro=np.maximum(q(G), q(D[1:])), pele=tronco * (1 - col), rosto=cara, rubra=q(K) * (1 - q(Kb)) * (1 - q(G)), branca=q(Kb), barba=q(bb), col=col, cinto=ci, rg=rg, x=X, y=Y, z=Z, trono=q(P))
    ang = np.where(Z > -.38, Y * 24 + np.abs(X) * 6, Y * 24); lis = np.sin(ang * 2.4); ry = lambda n, fase=0: (np.abs(((n + fase) % 1) - .5) * 2)                       # (the cloth's stripes; the kilt's pleats running round each thigh to the hem, the apron's upright; the collar's rows; the belt's edges)
    perna = np.arctan2(Y - 1.46, (np.abs(X) - .25)) / np.pi * 21; preg = np.where(q(V_) > .5, X / np.interp(Y, [.92, 1.60], [.150, .055]) * 3.5, np.where(Z < -.16 , np.arctan2(X, Z + .52) * 13, perna)); m.desloca(nem * lis * .0060 + pano * (ry(preg) - .5) * .015 + col * (.010 + .006 * np.sqrt(np.maximum(1 - (2 * ((rg - .20) / .060 % 1) - 1) ** 2, 0))) + ci * .006); m.marca(risca=ps(-.15, .15, lis) * nem, preg=ry(preg))
    if '--argila' in sys.argv: w.argila(os.path.join(DIR, 'colosso-argila.png'), m, vistas=((0, 5, 1), (35, 8, 1), (90, 5, 1), (20, 25, 1)), lado=560, perto=[((0, 3.45, -.2), 1.1, 0, 2), ((0, 3.45, -.2), 1.1, 50, 5), ((0, 2.0, 0), 2.0, 25, 15), ((.25, .8, .3), 1.4, 30, 15)]); return None
    def faz(T, t):
        # rose granite, polished: black mica, grey quartz, pale rose feldspar, each grain its own; the paint worn thin by the wind, whole in the hollows
        P_, n1, n2, n3 = T.P, t.ruido(T.P, .0125, 3, 2), t.ruido(T.P, .0100, 13, 2), t.ruido(T.P, .30, 5, 3); cor = lin(hexa('#9c6a58')) * (1 + (n3[..., None] - .5) * .35); cor = t.mist(cor, lin(hexa('#c79c88')), t.passo(.56, .64, n1) * .75); cor = t.mist(cor, lin(hexa('#8d8580')), t.passo(.60, .67, n2) * .7); cor = t.mist(cor, lin(hexa('#2c2220')), t.passo(.40, .34, n2) * .80); T.poe((cor, .34 + .10 * (n1 - .5), 0., 0.))
        g = lambda k: np.clip(k * (.72 + .55 * t.ruido(P_, .11, 6, 4) + .5 * T.fundo), 0, .97); tin = lambda M_, h, k, r=.62: T.poe((lin(hexa(h)) * (1 + (t.ruido(P_, .05, 4, 3)[..., None] - .5) * .22), r, 0., 0.), M_ * g(k)); rg_ = T['rg']; x_, y, Z_ = P_[..., 0], P_[..., 1], P_[..., 2]; X_ = np.abs(x_)
        tin(T['nemes'], '#d9a441', .80); tin(T['risca'], AZUL, .92); tin(T['saia'], '#d9ccae', .95); tin(T['saia'] * t.passo(.35, .05, T['preg']), '#9d8a66', .55); tin(T['rubra'], '#a4452c', .90); tin(T['branca'], '#dfd5bd', .92); tin(T['barba'], AZUL, .85); an = np.floor((rg_ - .20) / .060)
        for i, cor in enumerate((OCRE, AZUL, TURQ, VERM, OCRE, AZUL, TURQ)): tin(T['col'] * (an == i - 1), cor, .94)
        tin(T['cinto'], OCRE, .92); tin(T['cinto'] * (np.abs(y - 1.866) < .030), AZUL, .92); tin(T['cinto'] * (np.abs(y - 1.866) < .030) * (np.sin(x_ * 90) > .3), VERM, .92); tin(T['avental'] * (y < 1.02) * (y > .95), AZUL, .9); tin(T['avental'] * (y < .985) * (y > .955), OCRE, .9)
        # the eye: its white, the brown iris, the black line drawn out to the temple, the brow
        r = T['rosto'] * (Z_ > -.33); ex, ey = (X_ - .104) / 1.13, (y - 3.4965) / 1.13; el = np.hypot(ex / .052, ey / np.where(ey > 0, .0285, .0215)); T.poe((lin(hexa('#e9e0cb')) * np.ones_like(P_), .30, 0., 0.), r * t.passo(1.02, .92, el)); ir = np.hypot(ex + .001, ey - .003); T.poe((lin(hexa('#2a160c')) * np.ones_like(P_), .16, 0., 0.), r * t.passo(.0245, .0225, ir) * t.passo(1.02, .92, el))
        kohl = np.maximum(t.passo(1.52, 1.34, el) * t.passo(.94, 1.03, el), t.passo(.0115, .0085, np.abs(ey + .008)) * t.passo(.040, .050, ex) * t.passo(.128, .118, ex)); fr = t.passo(.0140, .0100, np.abs(ey - np.interp(ex, [-.075, -.02, .045, .110], [.066, .087, .076, .046]))) * t.passo(-.080, -.070, ex) * t.passo(.112, .100, ex); T.poe((lin(hexa('#1b1a2a')) * np.ones_like(P_), .45, 0., 0.), r * np.clip(kohl + fr, 0, 1) * .93)
        T.poe((lin(hexa('#8c3f2e')) * np.ones_like(P_), .5, 0., 0.), T['rosto'] * (X_ < .105) * t.passo(.036, .028, np.abs(y - 3.300)) * (Z_ > -.185) * .55)
        T.poe(t.ouro(T, rug=.34, falha=.08), T['ouro'] * t.passo(.30, .42, t.ruido(P_, .10, 8, 3)))
    d = pinta_guarda(m, None, int(os.environ.get('TELA', 2048)), 11600, 'colosso', '#7d574a', '#b58a78', faz); w.folha(os.path.join(DIR, 'colosso-ver.png'), d['lods'][0], *d['mapa'], legenda='colosso', vistas=((25, 8, 1), (90, 5, 1), (200, 8, 1)), perto=[((0, 3.45, -.2), 1.3, 12, 2), ((0, 2.3, -.2), 1.7, 30, 10), ((0, 1.2, 0), 2.0, 25, 15)]); return d


def barro_esfinge():
    """The lion couched with the king's face: 3.3 m from the paws to the tail, facing +z. Long and lean, the haunch and the shoulder cut clean out of the flank."""
    from forma import Ellipsoid, RoundCone, RBox, Tubo, u, tira
    E = lambda c, r, k=.05: u(Ellipsoid(c, r), k); C = lambda a, b, ra, rb, k=.05: u(RoundCone(a, b, ra, rb), k); base = [u(RBox((0, .11, .02), (.64, .11, 1.64), .012), .0)]
    B = [C((0, .72, -.78), (0, .79, .30), .275, .305, .02), E((0, .92, -.86), (.17, .10, .36), .14), E((0, .80, .50), (.30, .50, .30), .10), C((0, 1.02, .50), (0, 1.42, .62), .27, .17, .10)]
    for s in (-1, 1):
        B += [E((s * .235, .70, .46), (.140, .40, .285), .035), C((s * .26, .345, .50), (s * .26, .325, 1.28), .130, .100, .04), E((s * .26, .305, 1.40), (.128, .090, .150), .04)]
        B += [E((s * (.26 + x), .285, 1.515 - abs(x) * .35), (.026, .058, .050), .008) for x in (-.084, -.028, .028, .084)]
        B += [E((s * .245, .58, -.74), (.155, .385, .420), .018), C((s * .375, .305, -.92), (s * .385, .300, -.22), .080, .070, .018), E((s * .385, .290, -.10), (.085, .072, .135), .02)] + [E((s * (.385 + x), .275, .005 - abs(x) * .3), (.019, .042, .036), .006) for x in (-.054, -.018, .018, .054)]
        for q in range(4): B.append(tira(Tubo([(s * (.310 - .010 * q), .98 - .012 * q, .10 - q * .125), (s * .325, .78, .07 - q * .125), (s * .295, .58, .02 - q * .125)], [.004, .013, .004]), .012))  # (the ribs, three strokes of the chisel)
    B.append(u(Tubo([(0, .84, -1.08), (.02, .66, -1.24), (.10, .40, -1.34), (.30, .285, -1.36), (.50, .270, -1.18), (.555, .270, -.85), (.545, .270, -.50)], [.060, .054, .048, .046, .046, .048, .062]), .03))
    c, bb, N, G, K = cabeca_rei((0, 1.80, .72), 1.16, False); return base, B, c, bb, N, G


def esfinge():
    import ver as w
    P, B, c, bb, N, G = barro_esfinge(); h = float(os.environ.get('PASSO', .014)); t0 = time.time(); m = f.barro(B + P + c + bb + N + G, h); V = m.V; print('  barro', len(m.F), '%.0f s' % (time.time() - t0), flush=True)
    m.marca(nemes=f.perto(N, V, .010) * (1 - f.perto(c, V, .012)), ouro=f.perto(G, V, .008)); nem = m.A['nemes']; ang = V[:, 1] * 27 + np.where(V[:, 2] > .85, np.abs(V[:, 0]) * 6, 0); m.desloca(np.where(nem > .5, np.sin(ang * 2.4) * .0065, 0) + np.where((nem < .3) & (V[:, 2] > .62) & (V[:, 1] > .55) & (V[:, 1] < 1.30) & (np.abs(V[:, 0]) < .24), np.sin(V[:, 1] * 62 + np.cos(V[:, 0] * 30) * 1.6) * .0055, 0)); m.marca(risca=(np.sin(ang * 2.4) > 0) * nem)
    if '--argila' in sys.argv: w.argila(os.path.join(DIR, 'esfinge-argila.png'), m, vistas=((0, 5, 1), (40, 10, 1), (90, 5, 1), (150, 25, 1)), lado=460); return None
    def faz(T, t):
        for q, cor, k in (('risca', AZUL, .50), ('ouro', '#c9983f', .55)): T.poe((lin(hexa(cor)) * (1 + (t.ruido(T.P, .05, 4, 3)[..., None] - .5) * .4), .6, 0., 0.), T[q] * k * (.35 + .8 * t.ruido(T.P, .16, 6, 4)))
    d = pinta_guarda(m, None, 1024, 6000, 'esfinge', '#c2a06e', '#dcc398', faz); w.folha(os.path.join(DIR, 'esfinge-ver.png'), d['lods'][0], *d['mapa'], legenda='esfinge'); return d


FAZ = dict(rei=faz_rei, sol=faz_sol, porta=lambda: folha_porta(1.2, 'porta-folha', 292, 2900), portao=lambda: folha_porta(1.985, 'portao-folha', 484, 3000), faixas=faixas, bloco=bloco, liso=liso, colosso=colosso, esfinge=esfinge)
NOME = dict(rei='painel-rei', sol='sol-alado', porta='porta-folha', portao='portao-folha')


def tom(m, *g):
    """The same picture in another light: its colour times g (in light, not in paint) — the front faces the north for half the world, and its stones are seen by the sky alone."""
    from tinta import srgb; a = np.asarray(m[0]); return [np.clip(srgb(lin(a) * np.float32(g)), 0, 1).astype(a.dtype), *m[1:]]


def meia(m):
    """The same pictures at half the size (the colossus is painted at 2048 and kept at 1024: the granite's grains weigh more than the rest of the front)."""
    r = []
    for k, i in enumerate(m):
        i = np.asarray(i, np.float32); i = (i[::2, ::2] + i[1::2, ::2] + i[::2, 1::2] + i[1::2, 1::2]) / 4; r.append(i / np.maximum(np.linalg.norm(i, axis=-1, keepdims=True), 1e-6) if k == 1 else i)
    r[2][..., 2] = np.where(r[2][..., 2] > .5, 1., 0.); return r  # (a point is metal or it is paint)


def monta(P):
    d = {k: pickle.load(open(os.path.join(DIR, k + '.pkl'), 'rb')) for k in FAZ if os.path.exists(os.path.join(DIR, k + '.pkl'))}; A = np.zeros((H, W, 3), np.float32) + .4; N = np.zeros((H, W, 3), np.float32) + [0, 0, 1]; O = np.zeros((H, W, 3), np.float32) + [1, .7, 0]
    for k, n in NOME.items():
        if k not in d: continue
        x, y, w, h = LUG[n]; g = np.s_[y:y + h, x:x + w]; A[g], N[g], O[g] = d[k]['mapa']
        if k == 'rei': b = np.s_[y:y + h // 12, x:x + w]; O[b][..., 2] *= .35; O[b][..., 1] = np.maximum(O[b][..., 1], .55)  # (the row of rosettes: gilt gone dull, or it burns white against the sky)
    P.tex('fora', *leves(*tom((A, N, O), 1.12, 1.05, .94)), heroi=True, q=dict(a=60, n=33, o=24))
    for k in NOME:
        for n, l in d.get(k, {}).get('modelos', {}).items(): P.modelo(n, 'fora', l)
    if 'faixas' in d:
        P.tex('faixa-fora', *leves(*tom(d['faixas']['mapa'], 1.12, 1.05, .94)), heroi=True, q=dict(a=66, n=38, o=28))
        for n, (a, b, h) in d['faixas']['trims'].items(): P.trim(n, 'faixa-fora', (a, b), h, 3.2)
    for n, q, m in (('bloco', dict(a=72, n=42, o=34), (3.0, 1.5)), ('liso', dict(a=66, n=38, o=30), (1.6, 1.6))):
        if n in d: P.tex(n + '-fora', *leves(*tom(d[n]['mapa'], *((1.16, 1.08, .94) if n == 'bloco' else (1, 1, 1)))), q=q); P.tile(n + '-fora', n + '-fora', m)
    for n in ('colosso', 'esfinge'):
        if n in d: P.tex(n, *leves(*tom(meia(d[n]['mapa']) if n == 'colosso' else d[n]['mapa'], *dict(colosso=(1.25, 1.18, 1.05), esfinge=(1.25, 1.22, 1.15))[n]), 1.0, 1.8), q=dict(a=44 if n == 'colosso' else 54, n=30, o=22)); P.modelo('estatua-' + n, n, d[n]['lods'])


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]; os.makedirs(DIR, exist_ok=True); leva = '--grava' in sys.argv or '--pesa' in sys.argv
    for nome in args or ([] if leva else list(FAZ)):
        t = time.time(); d = FAZ[nome]()
        if d is None: continue
        pickle.dump(d, open(os.path.join(DIR, nome + '.pkl'), 'wb')); print('%s: %.0f s' % (nome, time.time() - t), {k: [len(l[3]) for l in v] for k, v in d.get('modelos', {}).items()}, flush=True)
        if nome not in ('colosso', 'esfinge'): ver(d.get('ver') or d['mapa'], os.path.join(DIR, nome + '.png'))
    if leva: P = Pacote('egipcio'); monta(P); P.grava(sufixo='-3', pasta=None if '--grava' in sys.argv else DIR)
