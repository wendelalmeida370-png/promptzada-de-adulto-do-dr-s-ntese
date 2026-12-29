# classico_estado: the furniture of the state and of the chamber of the first cities' palace that is lived in — the archive of the clay
# tablets between its red columns, the coffer on whose lid an octopus sleeps, the tables, the niches of the treasure, the great jar, the
# ruler's bed, the shrine of the horns, the strong door; what the family has in its rooms; and the small things (the group «corte» of
# the pack, its third file).
#   VENV/bin/python arte/nobre/povos/classico_estado.py est_arquivo [est_cofre est_mesas est_camara est_cama est_familia est_arca est_porta est_tesouro] [ver] [tinta]   sculpts, bakes, paints (kept in NOBRE_RASCUNHO)
#   VENV/bin/python arte/nobre/povos/classico_estado.py pacote      writes js/nobre-classico-corte-3.js
# TAM=512 a quick bake. All of it is made empty: what stands on it, or in it, is the world's to say (the anchors tell where: apoio, a flat
# place [x, y, z, w, d]; nicho, a hole [x, y of its floor, z, w, h, d]; gancho, a peg). The bench — the pieces, the bake, the far level,
# the drawing laid on a face — is asteca_estado's; the hand is this people's own: the running spiral, the half rosette, bands that wave,
# the garden and the sea painted by the hand of the hall's frescoes (classico_plano), and the red column that is thinner at its foot.
import math, os, sys, copy, functools
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.dirname(AQUI)]
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from scipy.interpolate import LinearNDInterpolator
import forma as f, tinta as t, tela as tl, roupas as ro, visto, classico_plano as cp, asteca_estado as ae
from atelie import Atelie
from forma import TAU, passo, v3, u
from tela import bola, mix, caixa
from asteca_estado import assa, niveis, Des, M, vira, quatro, R_, T_, C_, E_, TAM, PPM, PI, q90
from cores import CLASSICO as K
mo = tl.mo; VERM, CREME, AZUL, OCRE, PRETO, GESSO, ROSA, VERDE, CINZA = (K[k] for k in ('vermelho', 'creme', 'azul', 'ocre', 'preto', 'gesso', 'rosa', 'verde', 'cinza')); AZUL2, MARE, BRANCO, RISCO = '#1f4b66', '#7fb0c4', '#f4ecd9', '#2a211c'
# (everything goes by the packer's fine press: the lilies stay red on the blue, the carved edges keep their own slope. In WebP a relief of a JPEG of 15's weight errs a quarter less and has no blocks — on the octopus's gold every
# block was a facet; the wool bears a harder press than the metal, and what is drawn thin asks for more than what is broad)
q_ = lambda a, n, o: dict(a=('fino', a), n=('fino', n), o=o)
A = Atelie('classico', herois=('est_arquivo',), grupo='corte', sufixo='-3', Q=dict(est_arquivo=q_(48, 50, 28), est_cofre=q_(48, 54, 24), est_porta=q_(46, 54, 24), est_camara=q_(33, 22, 16), est_cama=q_(33, 22, 16), est_arca=q_(44, 40, 18), est_familia=q_(36, 34, 18)), Q0=q_(40, 42, 18)); feito, assado, guarda = A.feito, A.assado, A.guarda


# (what a piece lies on, or hangs from: the faces between the two are nobody's to see, and they do not go to the pack — visto.py)
SOBRE = {'cama-casal-roupa': 'cama-casal', 'cama-roupa': 'cama', 'cama-roupa-2': 'cama', 'berco-roupa': 'berco', 'banco-cama-roupa': 'banco-cama', 'banco-cama-roupa-2': 'banco-cama', 'tabletes-prateleira': ('estante-arquivo', (.49, -.565, 0)),
         'folha-tesouro': ([[0, 0, -.002], [.9, 0, -.002], [.9, 2.6, -.002], [0, 2.6, -.002]], [[0, 1, 2], [0, 2, 3]])}


# (the far level serves a palace looked at from the street, never the next room: what is all curves may be leaner than the bench's 22 %; the sawn legs may not)
LONGE = {'cofre': .13, 'oratorio': .14, 'mesa-gabinete': .14, 'folha-tesouro': .13, 'pithos': .19, 'cama-casal-roupa': .13, 'cama-roupa': .13, 'cama-roupa-2': .13, 'tabletes': .14, 'tabletes-prateleira': .14, 'sinete': .12}


def entrega(set_, r, T):
    [visto.fecha(q) for v in r[0].values() for q in v]  # (the game draws a face from in front alone: no box goes out without a side)
    d = visto.enxuga(dict(tex={set_: dict(t=T.fim(ao=.92))}, modelos={k: dict(lods=niveis(v, LONGE.get(k, .22)), anc={a: [round(float(x), 4) for x in c] for a, c in (r[3][k] or {}).items()} or None) for k, v in r[0].items()}), SOBRE); guarda(set_, d['tex'], d['modelos'])


@functools.lru_cache(3)
def grao_de(D, r):
    """The same drawing as a picture r of its points to one of its own sees it."""
    if r < 1.2: return D
    d = copy.copy(D); s = .42 * math.sqrt(r * r - 1); [setattr(d, a, np.stack([nd.gaussian_filter(I[..., i], s, mode=('nearest', 'wrap' if D.x else 'nearest')) for i in range(I.shape[2])], -1) if I.ndim > 2 else nd.gaussian_filter(I, s, mode=('nearest', 'wrap' if D.x else 'nearest'))) for a, I in ((a, getattr(D, a)) for a in ('c', 'z', 'r', 'k', 'ao', 'm'))]; return d


class Tinta(ae.Tinta):
    """The painter's table with this people's cypress, its gypsum, its wool."""
    def brando(self, m):
        """A mask cut by a line had teeth a point long: its edge is eased, within its island."""
        m = np.broadcast_to(np.asarray(m, np.float32), self.rug.shape); v = self.vale if hasattr(self, 'vale') else (self.id(*self.n.values()) > .5).astype(np.float32); self.vale = v; return np.where(m == nd.uniform_filter(m, 3), m, nd.gaussian_filter(m * v, .75) / np.maximum(nd.gaussian_filter(v, .75), .05) * v)
    def tin(self, m, *a, **k): super().tin(self.brando(m), *a, **k)
    def papel(self, D, x, y, m, *a, **k):
        """The drawing is finer than the picture that takes it: it is brought to the picture's own grain first, or every line of it comes out in teeth."""
        m = self.brando(m); x, y = np.broadcast_to(x, m.shape), np.broadcast_to(y, m.shape); q = (m[:, 1:] > .5) & (m[:, :-1] > .5)
        if not q.any(): return
        super().papel(grao_de(D, round(float(np.median(np.hypot(np.diff(x, axis=1), np.diff(y, axis=1))[q])) * D.z.shape[1] / D.w, 1)), x, y, m, *a, **k)
    def risco(self, d, e):
        """A line 2e broad, d its distance: how much of each point it covers (cut hard, one a point broad came and went)."""
        return np.clip(np.minimum((e - np.abs(d)) * self.dens + .5, 2 * e * self.dens), 0, 1).astype(np.float32)
    def pau(self, n, eixo=(0, 1, 0), tom='cipreste', so=1.0): n = (n,) if isinstance(n, str) else n; cl, es, ru = dict(cipreste=('#a8713f', '#5c3217', .46), escuro=('#5d3322', '#2a150c', .42), claro=('#c79a62', '#875a30', .50))[tom]; self.so(self.i(*n) * so, lambda V: t.madeira(V, eixo, cl, es, rug=ru))
    def gesso(self, m, base='#eadfca'):
        """Gypsum: milk with broad bands of honey and thin grey threads."""
        self.so(m, lambda V: t.marmore(V, base, '#a98f72', .30, .55, .40, .7, 4, .035))
    def corda(self, n, cor):
        """A twisted cord: its colour, and the dark between its strands."""
        m = self.i(n); self.tin(m, cor, .85, .05); self.tin(m * passo(-.02, -.30, self.C), mix(cor, '#1a0e05', .6), .9, .05)
    def cal(self, m, c=GESSO, g=.12): self.tin(m, c, .62, g, '#b98a62')
    def la(self, m, x, y, w=.0042, forca=.10):
        """The loom over what is painted: each thread over and under, and the nap of the wool."""
        q = np.sin(x * TAU / w) * np.sin(y * TAU / w); n = t.ruido(self.P, .05, 6, 4); k = 1 + (forca * q + (n - .5) * .22) * m; self.cor = self.cor * k[..., None]; self.rug = self.rug * (1 - m) + .90 * m; self.alt = self.alt + q * .0004 * m
    def fecha(self, k=.55, pano=()):
        """(cloth is not rubbed pale at its folds as wood is at its edges)"""
        if not pano: return super().fecha(k)
        m = self.i(*pano)[..., None]; c, r = self.cor.copy(), self.rug.copy(); super().fecha(k); q = self.fundo * k * .7 + (1 - self.AO) * k * .3; self.cor = self.cor * (1 - m) + c * (1 - .55 * np.clip(q, 0, .9)[..., None]) * m; self.rug = self.rug * (1 - m[..., 0]) + r * m[..., 0]; return self
    def coluna(self, n, h, r):
        """The red column of the hall made small: its black cushion, the ring of blue under it, the pale foot."""
        m = self.i(*((n,) if isinstance(n, str) else n)); y = self.Y; self.tin(m, VERM, .44, .06, '#5a2a22'); a = np.arctan2(self.X, self.Z); self.tin(m * (y > h - r * 1.25), PRETO, .36, .05, VERM); self.tin(m * (np.abs(y - (h - r * 1.55)) < r * .28), AZUL, .46, .04); self.tin(m * (np.abs(y - (h - r * 1.93)) < r * .10), CREME, .5, .03); self.tin(m * (y < r * .55), CREME, .5, .1)
        self.tin(m * (np.abs(((y - a / TAU * r * 5) / (r * 5)) % 1 - .5) < .07) * (y > r * .8) * (y < h - r * 2.2), OCRE, .46, .06)


# ------------------------------ the hand of the hall, on the carver's sheet ------------------------------
class Mao:
    """The doors of the fresco painter's sheet (classico_plano.Tela) over the one that paints and cuts at once: his lilies, swallows, dolphins drawn here as they are on the walls."""
    def __init__(s, T, z=.0012, red=.0007): s.T, s.F, s.L, s.z, s.red, s.linha, s.larg, s.fila, s.troca = T, T.F, T.em(0, 0), z, red, RISCO, .0030, [], {}
    def em(s, x=0, y=0, k=1, vira=False, g=0):
        class C:
            def __enter__(_): s.fila.append(s.L); s.L = s.L.em(float(x), float(y), float(k), float(g), bool(vira))
            def __exit__(_, *a): s.L = s.fila.pop()
        return C()
    def corte(s, p): return s.L.dentro(s.via(p))
    def via(s, p): return p if isinstance(p, tl.skia.Path) else mo.via(p, True)
    def f(s, p, cor, linha=True, larg=None, a=1.):
        p = s.via(p); cor = s.troca.get(cor, cor)
        if a < 1: s.L.mancha(p, cor, a)
        else: s.L.forma(p, cor, s.z, s.red, .006, linha=(larg or s.larg, s.linha if linha is True else linha) if linha else None, cava=.35, tom=0)
        return p
    def l(s, pts, w, cor=None, a=1.): s.L.linha(pts, w, s.troca.get(cor, cor) or s.linha, pontas=(0, 0) if np.ndim(w) else (1, 1), alfa=a); return s
    def lava(s, p, cor, a=.5, r=.03): s.L.mancha(s.via(p), cor, a * .6); return s
    def d(s, x, y, r, cor, linha=None, larg=None): return s.f(bola(x, y, r, n=20), cor, linha, larg)
    def delfim(s, *a): s.troca = {AZUL: '#173f58'}; cp.golfinho(s, *a); s.troca = {}  # (on the blue of the sea, not on the wall's cream: its back is the deep one, or it is lost)


def orla(T, q=0., w=.012, cor=VERM, cor2=CREME, z=.004): return ae.moldura(T, q, w, cor, False, z, cor2)
def risca(T, y0, y1, cor, z=.002, x0=0., x1=None): R_(T, x0, y0, T.w if x1 is None else x1, y1, cor, z, .0008, .003)


def rosa(T, x, y, r, n=8, c1=BRANCO, c2=VERM, z=.002, meia=None):
    """A rosette: long petals each with its line, the red heart, its yellow point."""
    for i in range(n): a = TAU * (i + .5) / n; T.forma(bola(x + math.cos(a) * r * .60, y + math.sin(a) * r * .60, r * .42, r * min(.30, 1.9 / n), a, 18), c1, z, .0014, .004, linha=(max(r * .035, .0010), RISCO), cava=.5, tom=0)
    T.forma(bola(x, y, r * .34, n=22), c2, z + .001, .0016, .005, linha=(max(r * .035, .0010), RISCO), tom=0); T.forma(bola(x, y, r * .14, n=14), OCRE, z + .002, .0010, .003, tom=0)


def corre(T, x0, x1, y0, y1, n, cor=CREME, olho=OCRE, z=.002, w=None):
    """The running spiral, hand in hand along a band: a cord that winds in at each eye and out to the next."""
    L = (x1 - x0) / n; h = y1 - y0; r = min(L * .47, h * .46); w = w or r * .21; cy = (y0 + y1) / 2
    with T.dentro(caixa(x0, y0, x1, y1)):
        for i in range(-1, n + 1):
            cx = x0 + (i + .5) * L; a, b = mo.espiral(cx, cy, r, w * .9, -PI / 2, -1.5, 46), mo.espiral(cx + L, cy, r, w * .9, PI / 2, -1.5, 46); s = mo.bez((cx, cy - r), (cx + L * .52, cy - r), (cx + L * .48, cy + r), (cx + L, cy + r), 18); T.forma(mo.fita(np.vstack([a[::-1], s[1:-1], b]), w), cor, z, .0012, .004, linha=(w * .10, RISCO), cava=.4, tom=0)
        for i in range(n): T.forma(bola(x0 + (i + .5) * L, cy, r * .20, n=16), olho, z + .001, .0010, .003, tom=0)


def ondas(T, x0, x1, y0, y1, n, cores=(OCRE, CREME, AZUL), z=.001, fase=.5):
    """Bands that wave, one over the other, a dark hair between them."""
    x = np.linspace(x0, x1, int(24 * n) + 1); m = len(cores); h = (y1 - y0) / m; R_(T, x0, y0, x1, y1, cores[-1], z, .0004)
    with T.dentro(caixa(x0, y0, x1, y1)):
        for i in range(m - 1, 0, -1): y = y0 + h * i + h * .30 * np.sin((x - x0) / (x1 - x0) * TAU * n + i * fase); T.forma(np.vstack([np.stack([x, y], 1), [(x1, y0), (x0, y0)]]), cores[i - 1], z + .0006 * (m - i), .0006, .004, linha=(min(.0020, h * .07), RISCO), cava=.4, tom=0)


def meias(T, x0, x1, y0, y1, n, c=(CREME, AZUL, VERM), z=.0015):
    """The frieze of half rosettes: two that turn their backs, and the bars between them."""
    L = (x1 - x0) / n; cy = (y0 + y1) / 2; h = y1 - y0; R = min(h * .47, L * .37); bw = max(L - 2 * R, 0) * .5
    for i in range(n):
        X = x0 + i * L
        with T.dentro(caixa(X, y0, X + L, y1)):
            for s in (0, 1):
                ox = X + L * s; T.forma(bola(ox, cy, R, R, n=40), c[0], z, .0014, .005, linha=(h * .018, RISCO), tom=0)
                for k in range(9): a = TAU * k / 18 + (PI * .5 if s else -PI * .5) + PI / 18; T.linha([(ox + math.cos(a) * R * .52, cy + math.sin(a) * R * .52), (ox + math.cos(a) * R * .95, cy + math.sin(a) * R * .95)], [h * .008, h * .022], RISCO, .5)
                T.forma(bola(ox, cy, R * .50, n=30), c[1], z + .0008, .0012, .004, linha=(h * .018, RISCO), tom=0); T.forma(bola(ox, cy, R * .22, n=20), OCRE, z + .0016, .0010, .003, tom=0)
            for k in (-1, 1): R_(T, X + L / 2 + k * bw * .5 - bw * .22, y0, X + L / 2 + k * bw * .5 + bw * .22, y1, c[2], z, .0010, .003)


def vigas(T, x0, x1, y, r, n, cores=(AZUL, CREME, VERM), z=.003):
    """The ends of the beams: a row of discs, ring in ring."""
    for i in range(n): x = x0 + (x1 - x0) * (i + .5) / n; [T.forma(bola(x, y, r * q, n=30), c, z + .001 * k, .0014, .004, linha=(r * .06, RISCO), cava=.6, tom=0) for k, (q, c) in enumerate(((1, cores[0] if i % 2 else VERM), (.72, cores[1]), (.40, cores[2] if i % 2 else AZUL)))]


def murta(P, x, y, L, a, seed=0, dobra=.5, cor=VERDE):
    """A branch of myrtle: the stem that bends, its pairs of pointed leaves, the white flower and the dark berry at the tips."""
    r = np.random.default_rng(seed); n = 22; q = np.linspace(0, 1, n); an = a + dobra * q ** 1.3; S = np.stack([x + np.cumsum(np.cos(an)) * L / n, y + np.cumsum(np.sin(an)) * L / n], 1); P.l(S, [L * .024, L * .012], '#6a4a2c')
    for j in range(3, n, 2):
        for s in (1, -1): b = an[j] + s * r.uniform(.75, 1.05); l = L * .19 * (1.15 - .5 * q[j]); e = S[j] + np.array([math.cos(b), math.sin(b)]) * l; nn = np.array([-math.sin(b), math.cos(b)]) * l * .20; m = (S[j] + e) / 2; P.f(mo.curva([S[j], m + nn, e, m - nn], 5, True), cor if (j // 2 + (s > 0)) % 3 else '#87a06a', True, L * .008)
    for j, s in ((8, 1), (15, -1), (n - 1, 1)): b = an[j] + s * .8; c = S[j] + np.array([math.cos(b), math.sin(b)]) * L * .13; [P.d(c[0] + math.cos(k) * L * .030, c[1] + math.sin(k) * L * .030, L * .024, BRANCO, True, L * .005) for k in np.arange(5) * TAU / 5]; P.d(*c, L * .015, OCRE)


def ave(P, x, y, k, vira_=False, cor=AZUL, peito=OCRE, g=0.):
    """A small bird on its branch: the round breast, the barred wing, the long tail, a crest of three plumes."""
    with P.em(x, y, k, vira_, g):
        P.f(mo.curva([(-.30, .16), (-.62, -.02), (-1.02, -.20), (-1.06, -.30), (-.66, -.18), (-.26, -.02)], 7, True), AZUL2, True, .022); P.l(mo.curva([(-.55, -.40), (-.10, -.47), (.35, -.44), (.72, -.34)], 6), [.06, .075, .05, .02], '#6a4a2c'); [P.f(mo.curva([(x, y), (x + .10, y + .10), (x + .24, y + .10), (x + .12, y)], 4, True), VERDE, True, .014) for x, y in ((.42, -.42), (.62, -.36), (-.52, -.40))]; [P.l([(.02 + d, -.24), (.03 + d, -.42), (.12 + d, -.43)], .030, '#8a4a2a') for d in (-.04, .10)]
        [P.f(mo.curva([(.40, .50), (.30 - .10 * i, .74 + .02 * i), (.22 - .14 * i, .84 - .05 * i), (.30 - .05 * i, .62)], 5, True), VERM if i % 2 else OCRE, True, .016) for i in range(3)]
        C = mo.curva([(.66, .38), (.58, .53), (.42, .56), (.28, .44), (.06, .30), (-.30, .17), (-.42, .02), (-.18, -.18), (.10, -.26), (.34, -.12), (.48, .12), (.56, .28)], 8, True); P.f(C, cor, True, .026)
        with P.corte(C): P.f(mo.curva([(.60, .30), (.42, .22), (.24, .02), (-.05, -.14), (-.3, -.14), (.1, -.4), (.7, -.1)], 7, True), peito, None)
        W = mo.curva([(.26, .28), (.02, .30), (-.34, .10), (-.66, -.10), (-.30, -.12), (.04, -.06), (.24, .08)], 8, True); P.f(W, MARE, True, .022)
        with P.corte(W): [P.l(mo.curva([(.16 - .13 * i, .34), (.08 - .13 * i, .08), (-.04 - .13 * i, -.20)], 5), .034, VERM if i % 3 == 1 else AZUL2) for i in range(7)]
        P.f([(.64, .42), (.88, .33), (.63, .33)], '#c98a3c', True, .014); P.d(.50, .43, .052, BRANCO, True, .014); P.d(.51, .43, .026, PRETO)


def polvo(P, x, y, k, g=0., cor=VERM, sucos=BRANCO):
    """The octopus, his eight arms curling to every side, his two great eyes."""
    BR = [((-.05, -.10), (-.22, -.30), (-.48, -.22), (-.56, -.44), .115, 1), ((.05, -.10), (.22, -.31), (.48, -.22), (.56, -.42), .112, -1), ((-.09, -.04), (-.34, -.08), (-.42, .20), (-.68, .10), .112, -1), ((.09, -.04), (.34, -.08), (.42, .22), (.68, .13), .112, 1), ((-.02, -.12), (-.08, -.44), (-.30, -.48), (-.25, -.76), .105, 1), ((.02, -.12), (.08, -.46), (.30, -.48), (.26, -.74), .102, -1), ((-.09, .0), (-.24, .12), (-.20, .34), (-.42, .46), .088, 1), ((.09, .0), (.24, .12), (.20, .34), (.42, .46), .088, -1)]
    with P.em(x, y, k, False, g):
        for a, b, c, d, R, gi in BR:
            L = mo.bez(a, b, c, d, 34); v = L[-1] - L[-2]; a0 = math.atan2(v[1], v[0]); o = L[-1] + R * np.array([-math.sin(a0), math.cos(a0)]) * gi; Q = np.vstack([L[:-1], mo.espiral(*o, R, R * .20, a0 - gi * PI / 2, gi * 1.5, 44)]); W = [.105 * (1 - q) ** .7 + .022 for q in np.linspace(0, 1, len(Q))]; P.f(mo.fita(Q, W, (0, 1)), cor, True, .014)
            for j in range(5, len(Q) - 6, 5): w = W[j]; n_ = Q[j + 1] - Q[j - 1]; n_ = np.array([-n_[1], n_[0]]) / max(math.hypot(*n_), 1e-9); P.d(*(Q[j] + n_ * gi * w * .20), w * .20, sucos)
        P.f(mo.curva([(-.09, -.12), (-.15, .06), (-.20, .24), (-.15, .42), (0, .50), (.15, .42), (.20, .24), (.15, .06), (.09, -.12), (0, -.17)], 7, True), cor, True, .018)
        for s in (1, -1): P.d(s * .085, .03, .068, BRANCO, True, .014); P.d(s * .085, .03, .034, PRETO); P.l(mo.curva([(s * .04, .20), (s * .09, .32), (s * .05, .42)], 5), .018, sucos)


def mar(T, x0, y0, x1, y1, cor=AZUL, seed=1, passo_=.055):
    """The sea: the blue, and the small pale lines the wind makes on it."""
    R_(T, x0, y0, x1, y1, cor, .0004, .0004); r = np.random.default_rng(seed); n, m = max(1, int((x1 - x0) / passo_)), max(1, int((y1 - y0) / (passo_ * .72)))
    for j in range(m):
        for i in range(n): x, y = x0 + (i + .5 + .5 * (j % 2) - .25 + r.uniform(-.12, .12)) * (x1 - x0) / n, y0 + (j + .5 + r.uniform(-.12, .12)) * (y1 - y0) / m; w = passo_ * r.uniform(.22, .34); T.linha(mo.curva([(x - w, y - w * .18), (x - w * .4, y + w * .22), (x + w * .3, y - w * .20), (x + w, y + w * .15)], 5), [.0004, .0020, .0004], '#9cc3d0', alfa=.75)


@functools.lru_cache(None)
def faixa(w, h, tipo='corre', n=0, fundo=AZUL, borda=VERM):
    """The painted edge of a board: a frame line above and below, and between them the running spiral, the waves, the half rosettes or the beam ends."""
    def fn(T):
        e = min(h * .13, .010); risca(T, 0, e, borda, .003); risca(T, h - e, h, borda, .003); risca(T, e, e * 1.5, CREME, .002); risca(T, h - e * 1.5, h - e, CREME, .002); a, b = e * 1.5 + h * .04, h - e * 1.5 - h * .04; k = b - a
        if tipo == 'corre': corre(T, 0, w, a, b, n or max(2, round(w / (k * 1.12))))
        if tipo == 'onda': ondas(T, 0, w, e * 1.5, h - e * 1.5, n or max(2, round(w / (h * 1.9))))
        if tipo == 'meia': meias(T, 0, w, e * 1.5, h - e * 1.5, n or max(1, round(w / (h * 1.9))))
        if tipo == 'viga': vigas(T, 0, w, h / 2, k * .46, n or max(2, round(w / (h * 1.12))))
        if tipo == 'rosa': m = n or max(1, round(w / (h * 1.25))); [rosa(T, w * (i + .5) / m, h / 2, k * .47) for i in range(m)]
    return Des(w, h, fn, fundo, 11, corte=.0008)


# ------------------------------ the beds, and what covers them ------------------------------
class Banca(ae.Banca):
    """The bench with two turned things more: a dome that closes without a dimple ('d', y, k: the last step), a belly drawn as one line (ventre)."""
    def torno(self, n, *pf, lados=16, h=.0014, relevo=None, voltas=0, quina=48, **k):
        if pf[-1][0] != 'd': return super().torno(n, *pf, lados=lados, h=h, relevo=relevo, voltas=voltas, quina=quina, **k)
        P, C = f.perfil(*pf[:-1], h=h); (R, y0), y1, m = P[-1], pf[-1][1], pf[-1][2]; arco = lambda t: np.stack([np.maximum(R * np.cos(t), 1e-5), y0 + (y1 - y0) * np.sin(t)], 1); L = max(R, abs(y1 - y0)); alta = f.torno(np.vstack([P, arco(np.linspace(0, PI / 2, max(8, int(L * 1.6 / h))))[1:]]), voltas or 180, relevo)
        l = f.torno_leve(C, lados, quina=quina); t_ = np.linspace(0, PI / 2, m + 1); an = np.linspace(0, TAU, lados + 1); Q = arco(t_); Q[-1, 0] = 0; nn = np.stack([np.cos(t_) / R, np.sin(t_) / (y1 - y0)], 1); nn /= np.linalg.norm(nn, axis=1, keepdims=True); G = lambda q: np.stack([np.outer(np.sin(an), q[:, 0]), np.broadcast_to(q[:, 1], (len(an), len(q))), np.outer(np.cos(an), q[:, 0])], -1); g = f.grade(G(Q), uv=np.stack([np.outer(np.sin(an), Q[:, 0]) + R, np.outer(np.cos(an), Q[:, 0]) + R + l.uv[:, 1].max() + .01], -1)); g.N = G(nn).reshape(-1, 3); g = f.limpa(g)     # (the cap's picture is seen from above: rolled round its pole it made a star)
        self.add(n, alta, f.junta(l, g), **k)
    def corte(self, n, w, h, forma, esp=.02, quinas=80, miolo=8, ppm=900, alto=.005, verso=True, **k):
        """(a painted board's light one is a flat plate as thick as the board: bellied, its picture was thrown sideways at the rim and ran in streaks)"""
        self.chapa = esp if alto <= .0035 else 0; super().corte(n, w, h, forma, esp, quinas, miolo, ppm, alto, verso, **k); self.chapa = 0
    def add(self, n, alta, leve, *a, **k):
        if getattr(self, 'chapa', 0): leve = f.Malha(leve.V * [1, 1, 0] + np.outer(np.sign(leve.V[:, 2]), [0, 0, self.chapa * .47]), leve.F, None, leve.uv); leve = f.fecha_normais(leve, 50)
        super().add(n, alta, leve, *a, **k)
    def ventre(self, n, pts, fim, corte, lados, voltas, relevo, h=.004, quina=48, **k):
        """pts: the belly's points (r, y), one line through them all; fim: the rim's steps after it; corte: how many rings the light one keeps of the belly."""
        L = f.suave(np.c_[np.array(pts, float), np.zeros(len(pts))], 400)[:, :2]; Q, C = f.perfil(('p', *pts[-1]), *fim, h=h); i = np.linspace(0, 399, corte).astype(int); P = np.vstack([L, Q[1:]]); s_ = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; t_ = np.arange(0, s_[-1], h); P = np.stack([np.interp(t_, s_, P[:, j]) for j in (0, 1)], 1); self.add(n, f.torno(P, voltas, relevo), f.torno_leve(np.vstack([L[i], C[1:]]), lados, quina=quina), **k)
    # (the far ones laid by hand of some of the near one's points: decimated, a column went dark, a wave a spike, the baskets of the archive were left out)
    def longe_torno(self, n, passo_u, *ilhas_):
        """A turned one from afar: of its islands (the greatest first) these, each by its first, its last and so many rings between."""
        l = self.p[n].leve; T = l.tri(); I = f.ilhas(l.uv, T); ks = sorted(np.unique(I), key=lambda k: -np.ptp(l.V[I == k][:, 1])); out = []
        for k, m in ilhas_:
            j = np.where(I == ks[k])[0]; u, v = np.unique(l.uv[j, 0].round(6)), np.unique(l.uv[j, 1].round(6)); u = u[::passo_u]; v = v[np.unique(np.linspace(0, len(v) - 1, m + 2).round().astype(int))]; out.append(self._grade(l, j, u, v))
        self.p[n].de_longe(f.junta(out))
    @staticmethod
    def _rede(l, j, W):
        """The net W (n, m, 2: uv) laid on the light one's own points j."""
        d, i = cKDTree(l.uv[j]).query(W.reshape(-1, 2)); assert d.max() < 1e-5; i = j[i].reshape(W.shape[:2]); a, b, c_, e = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel(); F = np.concatenate([np.stack([a, b, c_], 1), np.stack([a, c_, e], 1)]); g = np.cross(l.V[F[:, 1]] - l.V[F[:, 0]], l.V[F[:, 2]] - l.V[F[:, 0]]); vira_ = (g * l.N[F].sum(1)).sum(1) < 0; F[vira_] = F[vira_][:, ::-1]; F = F[np.linalg.norm(g, axis=1) > 1e-10]; w, inv = np.unique(F, return_inverse=True); return f.Malha(l.V[w], inv.reshape(-1, 3), None, l.uv[w], l.N[w])
    def _grade(self, l, j, u, v): return self._rede(l, j, np.stack(np.meshgrid(u, v, indexing='ij'), -1))
    def pele(self, n, P, nu, nv, fu, fv, ref=(0, -5, 0), dentro=False, ang=70, us=None, vs=None, **k):
        self.redes = getattr(self, 'redes', {}); self.redes[n] = (P, np.linspace(0, 1, nu + 1) if us is None else np.asarray(us), np.linspace(0, 1, nv + 1) if vs is None else np.asarray(vs)); super().pele(n, P, nu, nv, fu, fv, ref, dentro, ang, us, vs, **k)
    def longe_pele(self, n, pu, pv):
        """A skin from afar: every pu-th line of its net and every pv-th, its first and its last."""
        P, us, vs = self.redes[n]; l = self.p[n].leve; corta = lambda a, p: np.unique(np.r_[a[::p], a[-1]]); self.p[n].de_longe(self._rede(l, np.arange(len(l.V)), P(*np.meshgrid(corta(us, pu), corta(vs, pv), indexing='ij'))[1]))
    def longe_corte(self, n, tol):
        """A sawn board from afar: its two faces, their outline by its few points."""
        from skimage.measure import approximate_polygon; l = self.p[n].leve; T = l.tri(); h = l.V[:, 1].max(); out = []
        for lado in (1, -1):
            q = T[((l.V[T][..., 2] * lado > 0) & (l.uv[T][..., 1] < h * 1.1)).all(1)]; E = np.concatenate([q[:, [0, 1]], q[:, [1, 2]], q[:, [2, 0]]]); S_ = {(a, b) for a, b in E}; nx = {a: b for a, b in S_ if (b, a) not in S_}; a0 = next(iter(nx)); c_ = [a0]
            while nx[c_[-1]] != a0: c_.append(nx[c_[-1]])
            P = l.V[c_ + [a0]][:, :2]; k = [c_[int(np.linalg.norm(P[:-1] - x, axis=1).argmin())] for x in approximate_polygon(P, tol)[:-1]]; F = []; r = list(k); X = l.V[:, :2]; cr = lambda a, b, d: (X[b] - X[a])[0] * (X[d] - X[a])[1] - (X[b] - X[a])[1] * (X[d] - X[a])[0]
            sg = np.sign(sum(cr(r[0], a, b) for a, b in zip(r[1:-1], r[2:])))
            while len(r) > 3:                                          # (ear by ear: the wave curls over, no fan would do)
                for i in range(len(r)):
                    a, b, d = r[i - 1], r[i], r[(i + 1) % len(r)]
                    if cr(a, b, d) * sg > 1e-9 and not any(cr(a, b, e) * sg >= 0 and cr(b, d, e) * sg >= 0 and cr(d, a, e) * sg >= 0 for e in r if e not in (a, b, d)): F.append((a, b, d)); r.pop(i); break
                else: raise ValueError(n + ': um contorno que se cruza')
            F = np.array(F + [tuple(r)]); w, inv = np.unique(F, return_inverse=True); out.append(f.Malha(l.V[w], inv.reshape(-1, 3), None, l.uv[w], np.repeat([[0, 0, float(lado)]], len(w), 0)))
        self.p[n].de_longe(f.junta(out))
ae.Banca = Banca                                                      # (assa sets this one up)


def poste(b, n, h, r, lados=12, **k):
    """The hall's column made small: thinner at its foot, the fat cushion, the square slab over it is another piece's."""
    b.torno(n, ('p', r * 1.18, 0), ('p', r * 1.18, r * .45), ('p', r * .80, r * .55), ('p', r * 1.02, h - r * 1.9), ('p', r * 1.10, h - r * 1.75), ('p', r * 1.04, h - r * 1.3), ('r', r * 1.42, h - r * .62, .62, 3), ('r', r * 1.02, h - r * .22, .62, 3), ('p', r * 1.36, h - r * .20), ('p', r * 1.36, h), ('p', .001, h), lados=lados, h=.002, **k)
    l = b.p[n].leve; I = f.ilhas(l.uv, l.tri()); l.uv[I == I[np.abs(l.V[:, 1] - r * .55).argmin()], 0] *= .62     # (its picture was as wide as the cushion is round: the shaft's points were long ones)
    b.longe_torno(n, 2, (0, 0), (1, 0), (2, 0), (3, 0), (4, 0), (6, 0), (-1, 0))                                  # (the black cushion stays: without it, from afar, a red pole stood in the air)


def testa(w, h, alto=.0):
    """The outline of a head-board: a wave that rises at both ends and curls over a low middle."""
    x = np.linspace(0, 1, 60); y = h * (.70 + .30 * np.cos((x - .5) * TAU) ** 2 * (np.abs(x - .5) < .25) + .30 * np.sin(np.clip((np.abs(x - .5) - .25) / .25, 0, 1) * PI) ** 1.2 * .9); return lambda c, p: c.drawPath(mo.via(np.vstack([[(0, 0)], np.stack([x * w, y], 1), [(w, 0)]]), True), p)


@functools.lru_cache(None)
def beira(am, y0, y1):
    """A mattress's section, from the foot of its side over the top to the other: its line, the metres along it, the way out, where its two cords are sewn (metres from the middle of the top)."""
    H = mo.curva([(am - .040, y0), (am - .010, y0 + .012), (am + .008, (y0 + y1) / 2), (am - .003, y1 - .034), (am - .030, y1 - .005), (am - .10, y1), (am * .4, y1 + .003), (0, y1 + .003)], 14); H = np.vstack([H, H[-2::-1] * [-1, 1]]); s_ = np.r_[0, np.cumsum(np.hypot(*np.diff(H, axis=0).T))]; T = np.gradient(H, s_, axis=0); m = len(H) // 2; return H, s_, np.stack([T[:, 1], -T[:, 0]], 1), *[s_[-1] / 2 - s_[np.argmin(np.hypot(H[:m, 0] - am + .012, H[:m, 1] - y))] for y in (y1 - .013, y0 + .010)]


def colchao(b, n, am, y0, y1, z0, z1, r=.040, **k):
    """The mattress, as much of it as its cover leaves to be seen: the head end, round at its edges, a sewn cord along each of them, the wool tied down at its side."""
    H, s_, NN, e1, e2 = beira(am, y0, y1); S = s_[-1]; yc = (y0 + y1) / 2; L = z1 - z0
    def P(U, V):
        q = U * S; a = np.abs(q - S / 2); z = V * L; X, Y = np.interp(q, s_, H[:, 0]), np.interp(q, s_, H[:, 1]); nx, ny = np.interp(q, s_, NN[:, 0]), np.interp(q, s_, NN[:, 1]); d = .0050 * sum(np.exp(-((a - e) / .0065) ** 2) for e in (e1, e2)) * (1 + .22 * np.sin(z * TAU / .011)) + .0022 * np.sin(z * 34 + X * 9) * np.sin(z * 13 + 1) - .006 * np.exp(-((a - (e1 + e2) / 2) / .012) ** 2 - (((z + .02) % .13 - .065) / .012) ** 2)
        X, Y = X + nx * d, Y + ny * d; k_ = np.sqrt(np.clip(1 - (1 - np.clip(z / r, 0, 1)) ** 2, 0, 1)); return np.stack([X * (1 - .045 * (1 - k_)), yc + (Y - yc) * k_, z0 + z], -1), np.stack([q - S / 2, z], -1)
    A = [S / 2 + g * x for g in (1, -1) for x in (S / 2, e2, (e1 + e2) / 2, e1 + .020, e1, e1 - .022, e1 - .060)] + [S / 2]; b.pele(n, P, 0, 0, 760, 260, ref=(0, yc, (z0 + z1) / 2), us=np.sort(A) / S, vs=np.array([0, .004, .014, r, .16, .33, L]) / L, g=.012, **k)


def quina_colchao(b, n, am, y0, y1, R=.050, reto=.045, **k):
    """The mattress's corner at the foot, seen where the cover is cut for the post: its point is the corner of its two faces. (It stands two millimetres under: the light cover goes over the edge in a straight line, and the cord came through it.)"""
    H, s_, NN, e1, e2 = beira(am, y0, y1); S = s_[-1]; m = len(H) // 2; fim = np.interp(-(am - R + .002), -H[m // 3:m, 0], s_[m // 3:m]); arco = R * PI / 2; L = 2 * reto + arco
    def P(U, V):
        q, p_ = V * fim, U * L; a = np.abs(q - S / 2); o = np.interp(q, s_, H[:, 0]) - (am - R); y = np.interp(q, s_, H[:, 1]); d = .0050 * sum(np.exp(-((a - e) / .0065) ** 2) for e in (e1, e2)) * (1 + .22 * np.sin(p_ * TAU / .011)); o = o + np.interp(q, s_, NN[:, 0]) * d; y = y + np.interp(q, s_, NN[:, 1]) * d
        g = np.clip((p_ - reto) / R, 0, PI / 2); return np.stack([-R + o * np.cos(g) - np.clip(p_ - reto - arco, 0, None), y, -R + o * np.sin(g) - np.clip(reto - p_, 0, None)], -1), np.stack([q - S / 2, p_], -1)
    b.pele(n, P, 0, 0, 90, 140, ref=(-R, (y0 + y1) / 2, -R), us=np.r_[0, (reto + arco * np.linspace(0, 1, 4)) / L, 1], vs=np.r_[0, np.sort([S / 2 - x for x in (e2, (e1 + e2) / 2, e1, e1 - .020)]) / fim, 1], g=.012, **k)


@functools.lru_cache(None)
def pano(qual):
    """The covers as they fell: the ruler's, and two of the single bed's."""
    if qual == 'b': return ro.cobre(.605, .478, .895, -.46, (.656, .946, .3225), .172, .176, seed=5, cava=((-.30, .25, .20, .55, .012), (.31, .20, .20, .55, .011)), postes=POSTES_B, caixa=(.688, .975), corta=(.582, .858)).vira(.17)
    return ro.cobre(.385, .466, .895, dict(f=-.47, g=-.41)[qual], (.414, .956, .2975), .178, .180, seed=dict(f=8, g=23)[qual], lam=dict(f=.17, g=.20)[qual], cava=((.02, .20, .20, .60, .013),), postes=POSTES_F, caixa=(.438, .975), corta=(.350, .866)).vira(.15 if qual == 'f' else .24)
POSTES_B = [(x * .636, .17, .912, .049, .172, .049, .042) for x in (1, -1)]; POSTES_F = [(x * .396, .155, .920, .042, .157, .042, .036) for x in (1, -1)]
def manta(b, n, qual, tri, **k): S = pano(qual); a, l = S.pele(tri, relevo=lambda s, t_: .0006 * np.sin(s * 900) * np.sin(t_ * 900)); b.add(n, a, l, g=.022, **k)


def cama_casal(b):
    """The ruler's bed: four small red columns, the head-board that waves with its birds in the myrtle, the foot in three painted panels. Its clothes apart: the mattress, the cover that fell, its head turned back, two cushions."""
    poste(b, 'b-poste', .550, .034, 14, peso=1.1, voltas=120); poste(b, 'b-poste2', .335, .028, 12, peso=1.0, voltas=120)
    b.corte('b-testa', 1.25, .40, testa(1.25, .40), .036, 44, 9, 700, .003, peso=.9); b.longe_corte('b-testa', .012); b.parte('b-barra', .044, .115, 1.80, 1, 2, r=.004, faces='xXyYZ', peso=.66); b.cx('b-pe', 1.23, .270, .036, .004, 'zZyY', peso=.85); b.cx('b-lastro', 1.24, .020, 1.80, .004, 'YyZz', peso=.30)
    b.monta('cama-casal', ('b-poste', M(.640, 0, -.918), M(-.640, 0, -.918)), ('b-poste2', M(.636, 0, .912), M(-.636, 0, .912)), ('b-testa', M(0, .145, -.930)), ('b-barra', *[q for s in (1, -1) for q in (M(s * .634, .265), vira(M(s * .634, .265), 2))]), ('b-pe', M(0, .185, .926)), ('b-lastro', M(0, .332)), anc=dict(apoio1=(0, .342, 0, 1.2, 1.7)))
    colchao(b, 'b-colchao', .600, .342, .477, -.898, -.36, peso=.55); manta(b, 'b-colcha', 'b', 1700, peso=.98); [b.add('b-almofada' + q, *ro.almofada(.55, .35, .130, seed=g, dente=d, tri=300), g=.02, peso=.95) for q, g, d in (('', 2, (.02, .01, .13, .09, .022)), ('2', 9, (-.04, .02, .12, .08, .030)))]
    quina_colchao(b, 'b-canto', .600, .342, .477, peso=.7); b.monta('cama-casal-roupa', ('b-canto', M(.5985, -.002, .8905), M(-.5985, -.002, .8905, -q90)), ('b-colchao', M()), ('b-colcha', M()), ('b-almofada', M(-.305, .503, -.700, .05, -.07)), ('b-almofada2', M(.305, .503, -.706, -.07, -.05)), anc=dict(apoio1=(0, .49, .2, 1.1, 1.0)))   # (the clothes apart: only where the people has cloth)


def camas(b):
    """The single bed: the same red columns, shorter, a rail of waves, the little head-board with its birds; one bed, two sets of clothes."""
    poste(b, 'f-poste', .498, .030, 12, peso=.9, voltas=120); poste(b, 'f-poste2', .310, .025, 10, peso=.9, voltas=120); b.corte('f-testa', .77, .33, testa(.77, .33), .032, 34, 6, 700, .003, peso=.95); b.longe_corte('f-testa', .010); b.parte('f-barra', .040, .085, 1.82, 1, 2, r=.004, faces='xXyYZ', peso=.70); b.cx('f-pe', .755, .190, .032, .004, 'zZyY', peso=.85); b.cx('f-lastro', .76, .016, 1.80, .003, 'YyZz', peso=.28)
    b.monta('cama', ('f-poste', M(.398, 0, -.925), M(-.398, 0, -.925)), ('f-poste2', M(.396, 0, .920), M(-.396, 0, .920)), ('f-testa', M(0, .165, -.935)), ('f-barra', *[q for s in (1, -1) for q in (M(s * .394, .255), vira(M(s * .394, .255), 2))]), ('f-pe', M(0, .195, .936)), ('f-lastro', M(0, .300)), anc=dict(apoio1=(0, .308, 0, .70, 1.7)))
    colchao(b, 'f-colchao', .378, .310, .465, -.898, -.34, peso=.55); manta(b, 'f-colcha', 'f', 1250, peso=.90); manta(b, 'f-colcha2', 'g', 1250, peso=.90); b.add('f-almofada', *ro.almofada(.56, .35, .125, seed=4, dente=(.03, .01, .13, .09, .026), tri=300), g=.02, peso=.95)
    quina_colchao(b, 'f-canto', .378, .310, .465, peso=.7)
    for nome, c, g in (('cama-roupa', 'f-colcha', .04), ('cama-roupa-2', 'f-colcha2', -.07)): b.monta(nome, ('f-canto', M(.3765, -.002, .8905), M(-.3765, -.002, .8905, -q90)), ('f-colchao', M()), (c, M()), ('f-almofada', M(0, .491, -.700, g, -.06)), anc=dict(apoio1=(0, .478, .2, .66, 1.0)))


def d_testa(w, h, casal=True):
    """The head-board: cream wall, the myrtle that comes from both sides, two birds that look at each other and a swallow over the low middle."""
    def fn(T):
        P = Mao(T, .0012); q = min(.026, h * .1); ondas(T, 0, w, 0, h * .20, max(3, round(w / .16)), (VERM, OCRE, AZUL)); k = h
        for s in (0, 1): S = lambda x: w - x if s else x; [murta(P, S(X * k), Y * k, L * k, (PI - a) if s else a, 3 + i + s * 5, -.55 if s else .55) for i, (X, Y, L, a) in enumerate(((.10, .20, .80, 1.05), (.55, .18, .70, .75), (1.02, .17, .52, .85)) if casal else ((.08, .20, .74, .95), (.50, .18, .56, .75)))]
        for s in (1, -1): ave(P, w / 2 + s * k * (.62 if casal else .50), h * .42, h * .30, s > 0, AZUL if casal else VERM, OCRE if casal else CREME)
        if casal: cp.andorinha(P, w / 2 + .02, h * .62, h * .17, .25)
        else: rosa(T, w / 2, h * .42, h * .12)
    return Des(w, h, fn, '#f1e4c6', 31 + casal, corte=.0008)


def d_paineis(w, h, n, tipo):
    """Panels in their red frames: a dolphin that leaps in each, over the waves, or a lily."""
    def fn(T):
        P = Mao(T, .0020); T0 = .020; L = (w - T0) / n
        for i in range(n):
            x0, x1 = T0 + i * L, (i + 1) * L; mar(T, x0, T0, x1, h - T0, AZUL, i + 2); W, H = x1 - x0, h - 2 * T0
            with T.dentro(caixa(x0, T0, x1, h - T0)): ondas(T, x0, x1, T0 - H * .08, T0 + H * .24, 2, (OCRE, CREME)); P.delfim((x0 + x1) / 2, h * .50, min(W * .40, H * .72), .06 * (1 if i < n / 2 else -1), i >= n / 2 if n > 1 else False)
        for i in range(n + 1): R_(T, i * L, 0, i * L + T0, h, VERM, .007); [rosa(T, i * L + T0 / 2, y, T0 * .42, 6, z=.008) for y in (h * .25, h * .5, h * .75)]
        risca(T, 0, T0, VERM, .007); risca(T, h - T0, h, VERM, .007)
    return Des(w, h, fn, VERM, 33, corte=.0010)


def bainha(T, w, L, B, n, m, cores=(VERM, CREME, OCRE, AZUL), jeito='corre'):
    """A cover's border at its two sides and its foot, B wide: the running spiral (or the waves) between its lines, a rosette at each corner, the knotted fringe at the hem."""
    g, a, o, l = cores; faixas = [(T.em(B, B, 1, PI / 2), L - B, m, False, (1, 0)), (T.em(w - B, L, 1, -PI / 2), L - B, m, False, (0, 1)), (T.em(B, B, 1, 0, False), w - 2 * B, n, True, (1, 1))]; r = np.random.default_rng(int(w * 1000))
    for S, C, k, pe, (e0, e1) in faixas:                                       # (each drawn from the field outwards: y from 0, the field's edge, to B, the hem; along it, x)
        y = (lambda q: -q) if pe else (lambda q: q); R = lambda a_, b_, c, z=.0004, S=S, C=C, y=y: S.forma(caixa(-.004 - e0 * b_ * B, min(y(a_ * B), y(b_ * B)), C + .004 + e1 * b_ * B, max(y(a_ * B), y(b_ * B))), c, z, .0004, .003, tom=0)
        R(0, 1, g, .0002); R(.82, .845, l, .0006); R(.75, .82, o, .0006); R(.72, .75, a, .0006); R(0, .72, g, .0006) if pe else None; R(.055, .085, a, .0008); R(0, .055, l, .0008); lo, hi = sorted((y(.13 * B), y(.675 * B)))
        if jeito == 'corre': corre(S, 0, C, lo, hi, k, a, o, .0006)
        elif jeito == 'dente': [S.forma([(C * i / k, y(.13 * B)), (C * (i + .5) / k, y(.60 * B)), (C * (i + 1) / k, y(.13 * B))], a, .0006, .0004, .003, tom=0) for i in range(k)]; [S.forma([(C * (i + .2) / k, y(.13 * B)), (C * (i + .5) / k, y(.41 * B)), (C * (i + .8) / k, y(.13 * B))], o, .0008, .0004, .003, tom=0) for i in range(k)]; [S.forma(bola(C * i / k, y(.55 * B), B * .055, n=12), o, .0008, .0004, .002, tom=0) for i in range(k + 1)]
        else: x = np.linspace(0, C, 30 * k); [S.linha(np.stack([x, np.full_like(x, y(q * B)) + B * .10 * np.sin(x / C * TAU * k)], 1), B * e, c) for q, e, c in ((.27, .085, a), (.40, .050, o), (.53, .085, a))]
        for q in np.arange(.003 - e0 * B, C + e1 * B, .0105): S.linha([(q, y(.86 * B)), (q + r.uniform(-.002, .002), y(1.0 * B))], .0058, (a, a, o)[int(q / .0105) % 3])
    for x in (B / 2 + B * .12, w - B / 2 - B * .12):
        c = (x, B / 2 + B * .12); k = B * .35; T.forma(caixa(c[0] - k * 1.06, c[1] - k * 1.06, c[0] + k * 1.06, c[1] + k * 1.06), g, .0004, .0004, .003, linha=(B * .045, l), tom=0); rosa(T, *c, k * .86, 10, a, l, .0008)


def flor(T, x, y, k, a, b, c, d=1):
    """A lily of the garden, as a weaver makes it: three petals that open, two that curl, its foot."""
    S = T.em(x, y, k); [S.forma(mo.curva([(0, -.30), (s * .20, .02), (s * .50, .20), (s * .46, .40), (s * .30, .30), (s * .06, .06)], 6, True), a, .0008, .0004, .003, tom=0) for s in (1, -1)]; S.forma(mo.curva([(0, -.28), (.15, .10), (0, .56), (-.15, .10)], 7, True), b, .0010, .0004, .003, tom=0); S.linha([(0, -.62), (0, -.24)], .055, c); [S.forma(bola(s * .15, -.50, .15, .055, s * .7, 14), c, .0008, .0004, .003, tom=0) for s in (1, -1)]; [S.forma(bola(s * .27, .50, .050, n=10), b, .0008, .0004, .002, tom=0) for s in (1, -1)]


def d_manta(w, L, jeito):
    """A woven cover, its head at the top of the sheet. 0, the ruler's: over the deep blue lines that swell and meet, in each of their eyes a rosette or a lily, the running spiral on the red of its border. 1: ochre, thin stripes along it, a border of teeth. 2: the undyed wool sown with small blue rosettes, a border of waves."""
    def fn(T):
        B = (.172, .150, .150)[jeito]; x0, x1 = B, w - B
        if jeito == 0:
            n = 12; a = (x1 - x0) / n; P = .262; m = int(np.ceil((L - B) / P)) + 1; y = np.linspace(B, L, 420); f_ = (y - B) / P * TAU; o_ = (np.cos(f_) - .13 * np.cos(3 * f_)) / .87
            with T.dentro(caixa(x0, B, x1, L)):
                for e, c in ((.0130, mix(AZUL, PRETO, .45)), (.0085, OCRE), (.0024, CREME)): [T.linha(np.stack([x0 + (i + .5) * a + (-1) ** i * a * .455 * o_, y], 1), e, c) for i in range(-1, n + 1)]
                for i in range(n + 1):
                    for j in range(m + 1):
                        X, Y = x0 + i * a, B + (j + (.5 if i % 2 else 0)) * P                                       # (the eye of each pair of lines)
                        if (i // 2 + j) % 2: rosa(T, X, Y, a * .40, 8, CREME, VERM, .0008)
                        else: flor(T, X, Y, a * .92, CREME, '#e08a62', '#7fae88')
                [T.forma(bola(x0 + (i + .5) * a + (-1) ** i * a * .455 * g, B + j * P + (0 if g > 0 else P / 2), .0115, n=14), VERM, .0010, .0004, .002, linha=(.0030, CREME), tom=0) for i in range(-1, n + 1) for j in range(m + 1) for g in (1, -1)]
            bainha(T, w, L, B, round((w - 2 * B) / .150), round((L - B) / .150))
        elif jeito == 1:
            n = 5; a = (x1 - x0) / n
            for i in range(n):
                X = x0 + (i + .5) * a; [T.linha([(X + d, B), (X + d, L)], e, c) for d, e, c in ((0, .026, VERM), (-.0165, .0035, CREME), (.0165, .0035, CREME), (-.040, .0045, AZUL), (.040, .0045, AZUL), (a / 2, .0032, mix(OCRE, PRETO, .35)))]; [T.forma([(X - .0085, y), (X, y + .013), (X + .0085, y), (X, y - .013)], CREME, .0006, .0004, .002, tom=0) for y in np.arange(B + .02, L, .046)]
            bainha(T, w, L, B, round((w - 2 * B) / .062), round((L - B) / .062), (AZUL, CREME, OCRE, VERM), 'dente')
        else:
            n = 8; a = (x1 - x0) / n; h = .078; [(rosa(T, x0 + (i + (.5 if j % 2 else 1.)) * a, B + (j + .5) * h, .0195, 6, AZUL, OCRE, .0006) if (i + j // 2) % 3 else T.forma([(x0 + (i + (.5 if j % 2 else 1.)) * a + p * .017, B + (j + .5) * h + q * .021) for p, q in ((-1, 0), (0, 1), (1, 0), (0, -1))], VERM, .0006, .0004, .002, tom=0)) for j in range(int((L - B) / h) + 1) for i in range(n if j % 2 else n - 1)]
            bainha(T, w, L, B, 5, 10, (VERM, CREME, OCRE, AZUL), 'onda')
    return Des(w, L, fn, (mix(AZUL, PRETO, .22), '#cf9440', '#e9dcbd')[jeito], 40 + jeito, corte=.0004, vario=.14, ppm=min(PPM, 640))


def leito(T, p, w, L, hb, hp, pe, barra, am, y0, y1, tipo):
    """A bed's wood and its mattress: the letter of its pieces; the head-board w × hb, the foot pe wide and hp high in so many panels, the rail (long, high)."""
    X, Y, Z = T.X, T.Y, T.Z; N = T.N; az = np.abs(N[..., 2]); u_, v_ = T['u'], T['v']; n = lambda q: p + '-' + q
    T.pau(n('barra'), (0, 0, 1)); T.pau((n('testa'), n('pe')), (1, 0, 0)); T.face(n('barra'), faixa(*barra, tipo), 'X'); T.face(n('testa'), d_testa(w, hb, p == 'b'), 'Z', 0, hb / 2); T.tin(T.i(n('testa')) * (az < .93), VERM, .46, .06, '#5a2a22'); T.face(n('pe'), d_paineis(pe[0], hp, pe[1], 'g'), 'Z'); T.tin(T.i(n('pe'), n('barra')) * (np.abs(N[..., 1]) > .6), VERM, .46, .06, '#5a2a22'); T.esteira(T.i(n('lastro')), X, Z, .030, '#c9a566', '#7d5a30')   # (the straps the mattress lies on)
    m = T.i(n('colchao'), n('canto')); a = np.abs(u_); e1, e2 = beira(am, y0, y1)[3:]; T.pano(m, u_, v_, '#e6d8b8', w=.007, listras=lambda x, y: {mix(AZUL, CREME, .12): T.risco((x + 10) % .072 - .036, .0075), mix(VERM, CREME, .10): T.risco(np.abs((x + 10) % .072 - .036) - .0135, .0018)}); [T.tin(m * T.risco(a - e, .0062), VERM, .85, .08) for e in (e1, e2)]


FIO = .0046                                                            # (the weaver's thread, half a step of the loom)
def pinta_manta(T, n, S, D, forro='#eadbb8', c1=VERM, c2=AZUL):
    """A cover: its drawing on the face of it, a plain lining with two lines where its head is turned back, the loom over all."""
    m = T.i(n); u_, v_ = T['u'], T['v']; aba = S.aba; H = S.H - aba; T.papel(D, u_, H / 2 - (v_ - aba), m * (v_ > aba)); q = m * (v_ <= aba + .001); T.tin(q, forro, .88, .08); [T.tin(q * T.risco(v_ - y, e), c, .88, .08) for y, e, c in ((.030, .0085, c1), (.048, .0035, c2), (.012, .0030, c2))]; b_ = S.L / 2 - np.abs(u_); T.tin(q * T.risco(b_ - .020, .006), c1, .88, .08); T.tin(m * (v_ > aba) * (S.recorte(u_, v_) < .0085), c1, .9, .08); T.la(m, u_, v_, FIO * 2, .13)


def pinta_acolchoado(T, n, w, d):
    """The cradle's quilt: blue wool sewn in lozenges, a small flower in each, a red border."""
    m = T.i(n); x = (T['u'] + 9 * (w + .02) + w / 2) % (w + .02) - w / 2; y = T['v']; b_ = np.minimum(w / 2 - np.abs(x), d / 2 - np.abs(y)); T.pano(m, x, y, mix(AZUL, CREME, .10), w=.007); k = PONTO / .7071; i, j = np.floor((x + y) / k), np.floor((x - y) / k); p_, q_ = ((i + .5) + (j + .5)) * k / 2, ((i + .5) - (j + .5)) * k / 2; R = np.hypot(x - p_, y - q_); a = np.arctan2(y - q_, x - p_); cor = (i + j) % 2 > .5
    T.tin(m * (R < .0125 + .0032 * np.cos(a * 6)) * cor, CREME, .88, .06); T.tin(m * (R < .0125 + .0032 * np.cos(a * 6)) * ~cor, OCRE, .88, .06); T.tin(m * (R < .0050), VERM, .88, .06); T.tin(m * (b_ < .026), VERM, .88, .08); T.tin(m * T.risco(b_ - .026, .0024), CREME, .88, .06); T.tin(m * (np.abs(b_ - .013) + np.abs((np.where(w / 2 - np.abs(x) < d / 2 - np.abs(y), y, x) + 5) % .030 - .015) * .6 < .0060), CREME, .88, .06); T.la(m, x, y, .0085, .07)


def pinta_almofada(T, ns, w, d, c1, c2, c3='#f0e4c8'):
    """A cushion: cream, at each end a band between its lines, a row of lozenges down its middle, a red cord where it is sewn."""
    m = T.i(*ns); x = (T['u'] + 9 * (w + .02) + w / 2) % (w + .02) - w / 2; y = T['v']; a = np.abs(x); T.pano(m, x, y, c3, w=.007); b_ = np.minimum(w / 2 - a, d / 2 - np.abs(y))
    for q, e, c in ((.190, .0200, c1), (.158, .0035, c2), (.222, .0035, c2)): T.tin(m * T.risco(a - q * w / .55, e), c, .88, .08)
    T.tin(m * (np.abs(a - .190 * w / .55) + np.abs((y + 5) % .044 - .022) * .7 < .0125), c3, .88, .05); T.tin(m * (np.abs(x) + np.abs((y + 5) % .062 - .031) * .8 < .0165), c1, .88, .08); T.tin(m * (np.abs(x) + np.abs((y + 5) % .062 - .031) * .8 < .0070), c2, .88, .08); T.tin(m * (b_ < .0065), c1, .85, .08); T.la(m, x, y, .0085, .07)


@feito
def est_camara(tam=TAM):
    r = assado('est_camara', lambda: assa((cama_casal,), tam)); T = Tinta(r); T.coluna('b-poste', .55, .034); T.coluna('b-poste2', .335, .028); leito(T, 'b', 1.25, 1.8, .40, .27, (1.23, 3), (1.80, .115), .600, .342, .477, 'corre'); S = pano('b')
    pinta_manta(T, 'b-colcha', S, d_manta(round(S.L, 3), round(S.H - S.aba, 3), 0)); pinta_almofada(T, ('b-almofada', 'b-almofada2'), .55, .35, VERM, AZUL); T.fecha(.55, ('b-colcha', 'b-almofada', 'b-almofada2', 'b-colchao', 'b-canto')); entrega('est_camara', r, T)


@feito
def est_cama(tam=TAM):
    r = assado('est_cama', lambda: assa((camas,), tam)); T = Tinta(r); T.coluna('f-poste', .498, .030); T.coluna('f-poste2', .31, .025); leito(T, 'f', .77, 1.8, .33, .19, (.755, 2), (1.82, .085), .378, .310, .465, 'onda')
    for n, q, j, f_, a, c in (('f-colcha', 'f', 1, '#eadbb8', VERM, AZUL), ('f-colcha2', 'g', 2, '#d9a441', AZUL, VERM)): S = pano(q); pinta_manta(T, n, S, d_manta(round(S.L, 3), round(S.H - S.aba, 3), j), f_, a, c)
    pinta_almofada(T, ('f-almofada',), .56, .35, AZUL, VERM); T.fecha(.55, ('f-colcha', 'f-colcha2', 'f-almofada', 'f-colchao', 'f-canto')); entrega('est_cama', r, T)


# ------------------------------ what the family has in its rooms ------------------------------
PONTO = .056
def losango(s, t):
    """How far a point of a quilt is from its seams, which cross in lozenges."""
    d = lambda q: np.abs((q * .7071 / PONTO) % 1 - .5) * PONTO; return PONTO / 2 - np.maximum(d(s + t), d(s - t))


def berco(b):
    """The cradle: a little boat on two rockers, its high stern over the child's head, the sea and its dolphins painted along it, a red rope for its gunwale."""
    ry_ = lambda s: .285 + .185 * np.maximum(-s, 0) ** 2.6 + .075 * np.maximum(s, 0) ** 2.6                              # (the line of its rim, s from the bow, 1, to the stern, −1)
    def casco(e):
        def P(U, V): a = (U - .5) * PI; c, s = np.cos(a), np.sin(a); n = 2.15; k = (np.abs(c) ** n + np.abs(s) ** n) ** (-1 / n); q = (np.clip(V, 0, 1) + .03) ** .42 / 1.03 ** .42; q = .30 + .70 * q; y = .085 + e * .6 + (ry_(s * k) - .085 - e * .6) * V; return np.stack([(.232 - e) * q * k * c, y, (.430 - e) * (q * .82 + .18 * V) * k * s], -1), np.stack([U * 1.1, V * .33], -1)
        return P
    b.pele('c-casco', casco(0), 14, 3, 300, 80, ref=(0, .3, 0), g=.020, peso=1.25); b.pele('c-dentro', casco(.016), 11, 2, 140, 40, ref=(0, .3, 0), dentro=True, g=.020, peso=.5); b.cx('c-fundo', .22, .016, .48, .003, 'Y', peso=.3)
    aro = lambda n: casco(.007)(np.linspace(0, 2, n + 1)[:-1][:, None], np.ones((n, 1)))[0][:, 0]; C = aro(260); b.add('c-borda', f.varre(f.redonda(20, .0125), C, None, (0, 1, 0), fecha=True, relevo=lambda U, V: .0020 * np.sin(U * 240 + V * 160)), f.fecha_normais(f.varre(f.redonda(6, .0130), C[aneis(np.vstack([C, C[:1]]), 41, .085)[:-1]], None, (0, 1, 0), fecha=True, emenda=True), 80), peso=.8)
    arco = lambda c, p: c.drawPath(mo.via(np.vstack([[(x, .062 * abs((x - .265) / .265) ** 2.2) for x in np.linspace(0, .53, 20)], mo.curva([(.53, .062), (.520, .098), (.470, .095), (.390, .088), (.330, .118), (.200, .118), (.140, .088), (.060, .095), (.010, .098), (0, .062)], 5)]), True), p); b.corte('c-balanco', .53, .125, arco, .036, 30, 4, 800, .003, peso=.8)
    U, V = np.meshgrid(np.linspace(0, 1, 260), np.linspace(0, 1, 110), indexing='ij'); H = casco(.016)(U, V)[0].reshape(-1, 3); meia = LinearNDInterpolator(H[:, 1:], H[:, 0], 0.)
    def cabe(m, w, y, z, rx=0):
        """What lies in the boat has the boat's shape: it is drawn in where the hull is narrower than it (the light one's normals with it)."""
        c, s_ = math.cos(rx), math.sin(rx); k = np.maximum(meia(y + m.V[:, 1] * c - m.V[:, 2] * s_, z + m.V[:, 1] * s_ + m.V[:, 2] * c) - .007, .02) * 2 / w; r = (1 + k ** -8.) ** -.125; m.V = m.V * np.c_[r, r * 0 + 1, r * 0 + 1]
        if m.N is not None: m.N = f.nrm(m.N / np.c_[r, r * 0 + 1, r * 0 + 1])
        return m
    a, l = ro.almofada(.33, .385, .110, 31, (0, -.10, .10, .07, .016), 330, (.10, .08), relevo=lambda s, t_: -.0050 * np.exp(-(losango(s, t_) / .0052) ** 2), baixo=.34); b.add('c-manta', cabe(a, .33, .214, .068), cabe(l, .33, .214, .068), g=.02, peso=.95)
    a, l = ro.almofada(.225, .150, .085, 32, (0, 0, .060, .045, .018), 170); b.add('c-travesseiro', cabe(a, .225, .236, -.188, .30), cabe(l, .225, .236, -.188, .30), g=.016, peso=.8); b.cx('c-lencol', .17, .02, .42, .004, 'Y', peso=.12)
    b.monta('berco', ('c-casco', M(), vira(M())), ('c-dentro', M(), vira(M())), ('c-borda', M()), ('c-fundo', M(0, .165)), ('c-balanco', M(0, 0, .22), M(0, 0, -.22))); b.monta('berco-roupa', ('c-manta', M(0, .214, .068)), ('c-lencol', M(0, .186, -.02)), ('c-travesseiro', M(0, .236, -.188, 0, .30)))


def banco_cama(b):
    """A place of the sleeping bench, .7 wide: the plastered bench, its waves and half rosettes, the slab of gypsum. (Its neighbours stand against it: it is repeated, never stretched.)"""
    b.cx('n-corpo', .70, .375, .012, .002, 'Z', peso=1.0); b.cx('n-lado', .70, .375, .80, .002, 'xXz', peso=.25); b.cx('n-laje', .70, .040, .85, .004, 'xXzZY', peso=.6); b.cx('n-sob', .698, .004, .846, .001, 'y', peso=.10); colchao(b, 'n-colchao', .336, .415, .505, 0, .825, .045, peso=.75)
    for i, sd in enumerate((41, 47)): a, l = ro.almofada(.52, .33, .135, sd, (.03 - .07 * i, .02, .12, .08, .018), 300); b.add('n-almofada%d' % i, a, l, g=.02, peso=.85)
    b.monta('banco-cama', ('n-corpo', M(0, .1875, .374)), ('n-lado', M(0, .1875, -.02)), ('n-laje', M(0, .395)), ('n-sob', M(0, .3765)), anc=dict(apoio1=(0, .415, 0, .62, .75)))
    for i in range(2): b.monta('banco-cama-roupa' + '-2' * i, ('n-colchao', M(0, 0, .404, PI)), ('n-almofada%d' % i, M(.02 - .04 * i, .664, -.352, .05 - .11 * i, 1.24)), anc=dict(apoio1=(0, .505, .12, .5, .45)))


def pe_c(w, h, cinta=.62):
    """A board sawn for a foot: broad below and above, drawn in at the waist by two curves."""
    y = np.linspace(0, 1, 26); x = w / 2 * (1 - (1 - cinta) * np.sin(np.clip((y - .08) / .84, 0, 1) * PI) ** .8); return lambda c, p: c.drawPath(mo.via(np.vstack([np.stack([w / 2 + x, y * h], 1), np.stack([w / 2 - x, y * h], 1)[::-1]]), True), p)


def mesa_casa(b):
    """The family's table, its two benches with it: a border let in the board, feet drawn in at the waist."""
    b.cx('h-tampo', .57, .038, 1.00, .005, 'xXyYzZ', peso=.78); b.cx('h-aba', .46, .070, .88, .003, 'xXzZ', peso=.8); b.corte('h-pe', .46, .615, pe_c(.46, .615), .050, 26, 5, 700, .003, peso=.75); b.cx('h-pe2', .50, .045, .11, .005, 'xXzZY', peso=.6); b.cx('h-trava', .032, .06, .70, .004, 'xXY', peso=.5)
    b.cx('h-banco', .30, .040, 1.00, .006, 'xXyYzZ', peso=.7); b.corte('h-bpe', .27, .365, pe_c(.27, .365), .045, 22, 4, 700, .003, peso=.7); b.cx('h-bpe2', .29, .045, .09, .005, 'xXzZY', peso=.6); X = .475
    b.monta('mesa-casa', ('h-tampo', M(0, .731)), ('h-aba', M(0, .677)), ('h-pe', M(0, .040, .34), M(0, .040, -.34)), ('h-pe2', M(0, .0225, .34), M(0, .0225, -.34)), ('h-trava', M(0, .20, 0)), ('h-banco', *[M(s * X, .430) for s in (1, -1)]), ('h-bpe', *[M(s * X, .045, z) for s in (1, -1) for z in (.35, -.35)]), ('h-bpe2', *[M(s * X, .0225, z) for s in (1, -1) for z in (.35, -.35)]), anc=dict(apoio1=(0, .75, 0, .48, .90)))


def cordao(b, n, C, r, peso=.8, lados=6, k=1):
    """A cord along a way: its three strands twisted in the bake, six sides in the light one."""
    C = np.asarray(C, float); i = np.unique(np.linspace(0, len(C) - 1, max(8, len(C) // (5 * k))).astype(int)); L = np.linalg.norm(np.diff(C, axis=0), axis=1).sum(); b.add(n, f.varre(f.redonda(24, r), f.suave(C, int(L / r * 3.4)), None, (0, 1, .1), relevo=lambda U, V: r * .32 * (np.abs(np.cos(1.5 * U / r + 1.37 * V / r)) - .7)), f.fecha_normais(f.varre(f.redonda(lados, r * 1.05), C[i], None, (0, 1, .1), emenda=True), 80), g=.006, peso=peso)


def arca(b):
    """The chest: four painted posts, a garden with a bird on each side, the lid in two steps, a cord from knob to knob."""
    b.cx('q-corpo', .82, .374, .014, .003, 'Z', peso=1.05); b.cx('q-lado', .42, .374, .014, .003, 'Z', peso=.95); b.cx('q-canto', .060, .450, .060, .005, 'xXzZ', peso=.8); b.cx('q-chao', .82, .012, .42, .002, 'yY', peso=.12); b.cx('q-barra', .80, .030, .45, .004, 'xXzZy', peso=.5); b.cx('q-tampa', .90, .060, .50, .006, 'xXyYzZ', peso=.85); b.cx('q-tampa2', .76, .040, .37, .008, 'xXzZY', peso=.8); b.torno('q-botao', ('p', .012, 0), ('p', .012, .010), ('r', .021, .022, .5, 2), ('d', .034, 2), lados=10, peso=.8)
    a = np.linspace(0, TAU, 70); cordao(b, 'q-corda', np.stack([.026 * np.sin(a) * np.sin(a * .5) ** .3, .046 * np.cos(a), .004 * np.cos(a * 2)], 1)[1:-1], .0045); b.torno('q-selo', ('p', .014, 0), ('p', .015, .006), ('r', .010, .012, .5, 2), ('d', .0130, 1), lados=12, peso=1.0)
    b.monta('arca', ('q-corpo', M(0, .267, .203), M(0, .267, -.203, PI)), ('q-lado', M(.403, .267, 0, q90), M(-.403, .267, 0, -q90)), ('q-chao', M(0, .080)), ('q-canto', *[M(x, .225, z) for x in (.400, -.400) for z in (.205, -.205)]), ('q-barra', M(0, .085)), ('q-tampa', M(0, .480)), ('q-tampa2', M(0, .530)), ('q-botao', M(0, .482, .249, 0, q90), M(0, .390, .209, 0, q90)), ('q-corda', M(0, .436, .246, 0, .36)), ('q-selo', M(0, .432, .242, 0, q90 - .30)), anc=dict(apoio1=(0, .55, 0, .70, .32)))


def onda_p(x, L, h, k=1.):
    """One wave that climbs and curls over (k: the same drawn in, to paint its inside)."""
    P = mo.curva([(-L * .62, h * .16), (-L * .30, h * .34), (-L * .12, h * .70), (L * .08, h * .97), (L * .30, h * .92), (L * .41, h * .66), (L * .34, h * .46), (L * .21, h * .50), (L * .20, h * .64), (L * .11, h * .58), (L * .10, h * .38), (L * .24, h * .22), (L * .44, h * .20), (L * .44, -h * .1), (-L * .62, -h * .1)], 7, True); c = np.array([L * .06, h * .52]); return (P - c) * [k, k] + c + [x, 0]


def onda_c(b, n, L, h, **k):
    """One wave sawn out of a board, to be set in a row (crista)."""
    b.corte(n, L * 1.12, h, lambda c, p: c.drawPath(mo.via(onda_p(L * .56 + L * .06, L, h), True), p), .034, 38, 5, 900, .003, g=.009, **k); b.longe_corte(n, h * .055)
def crista(n, k, L, y, z): return (n, *[M((i - (k - 1) / 2) * L - L * .06, y, z) for i in range(k)])


def d_crista(L, h):
    """The wave painted: blue in a rim of foam, its eye ochre, its foot red."""
    def fn(T): x = L * .62; T.mancha(onda_p(x, L, h, .80), AZUL); T.linha(mo.espiral(x + L * .16, h * .74, L * .15, L * .03, 2.6, -1.3, 40), h * .05, CREME); T.forma(bola(x + L * .17, h * .74, h * .075, n=16), OCRE, .001, .001, .003, tom=0); risca(T, 0, h * .20, VERM, .002)
    return Des(L * 1.12, h, fn, CREME, 64, corte=.0010)


def armario(b):
    """The cupboard: two red columns before it, the beam ends over them, two doors where the lilies grow and the swallows fly, a crest of waves."""
    b.cx('r-base', 1.10, .080, .50, .006, 'xXzZY', peso=.6); b.cx('r-lado', .012, 1.42, .40, .003, 'X', peso=.55); b.cx('r-fundo', 1.02, 1.42, .012, .003, 'zZ', peso=.28); b.cx('r-porta', .492, 1.40, .026, .005, 'xXyYZ', peso=1.15); poste(b, 'r-coluna', 1.42, .034, 12, peso=.62, voltas=100); b.cx('r-verga', 1.10, .110, .48, .005, 'xXyYzZ', peso=.85); onda_c(b, 'r-crista', .209, .170, peso=.9); b.torno('r-botao', ('p', .013, 0), ('p', .012, .012), ('r', .022, .026, .5, 2), ('d', .040, 2), lados=10, peso=.7)
    b.monta('armario', ('r-base', M(0, .040)), ('r-lado', M(.504, .79, -.030), M(-.504, .79, -.030, PI)), ('r-fundo', M(0, .79, -.225), M(0, .79, .130)), ('r-porta', M(.2495, .79, .157), vira(M(-.2495, .79, .157))), ('r-coluna', *[M(x, .080, .205) for x in (.500, -.500)]), ('r-verga', M(0, 1.555, -.005)), crista('r-crista', 5, .209, 1.606, .10), ('r-botao', M(.040, .78, .168, 0, q90), M(-.040, .78, .168, 0, q90)), anc=dict(apoio1=(0, 1.61, -.10, .95, .24)))


def d_arca(w, h, lado=False):
    """The chest's side: the myrtle and a bird in a frame of red."""
    def fn(T):
        P = Mao(T, .0014); q = orla(T, 0, .014, VERM, CREME, .006); ondas(T, q, w - q, q, q + h * .20, max(3, round(w / .11)), (VERM, OCRE, AZUL)); k = h
        if lado: murta(P, w * .20, h * .24, k * .72, 1.0, 4, .5); murta(P, w * .84, h * .24, k * .66, PI - 1.1, 7, -.4); ave(P, w * .56, h * .50, k * .30, True, VERM, CREME)
        else:
            for s in (0, 1): S = lambda x: w - x if s else x; [murta(P, S(x_ * k), h * .24, l * k, PI - a if s else a, 2 + i + 6 * s, -.5 if s else .5) for i, (x_, l, a) in enumerate(((.16, .70, 1.1), (.52, .72, .80)))]; ave(P, w / 2 + (1 if s else -1) * k * .42, h * .50, k * .30, bool(s), AZUL, OCRE)
            rosa(T, w / 2, h * .74, h * .11, 10)
    return Des(w, h, fn, '#f1e4c6', 50 + lado, corte=.0008)


def d_portas(w, h):
    """The cupboard's leaf (the other is the same seen in a glass): from the waves at its foot the lilies rise, the swallows over them, in a red frame with rosettes."""
    def fn(T):
        P = Mao(T, .0016); q = .034; x0, x1 = q, w - q - .030; L = x1 - x0; ce = (x0 + x1) / 2                                    # (the column stands before the outer edge)
        with T.dentro(caixa(x0, 0, x1, h)):
            X = np.linspace(x0, x1, 60); y = h * .60 + .03 * np.sin((X - x0) / L * TAU + 1); T.forma(np.vstack([np.stack([X, y], 1), [(x1, h * .15), (x0, h * .15)]]), '#dcab52', .0004, .0006, .006, linha=(.0024, RISCO), tom=0); ondas(T, x0, x1, q, h * .17, 3, (VERM, OCRE, CREME, AZUL))
            cp.touceira(P, x0 + L * .82, h * .165, h * .42, 2, CREME, seed=9); cp.touceira(P, ce - L * .10, h * .165, h * .56, 3, VERM, seed=12); cp.touceira(P, x0 + L * .16, h * .165, h * .20, 2, AZUL, seed=10); cp.andorinha(P, ce, h * .87, L * .30, .22); cp.andorinha(P, x0 + L * .74, h * .75, L * .17, -.3, True)
        for a in ((0, 0, q, h), (x1, 0, w, h), (0, 0, w, q), (0, h - q, w, h)): R_(T, *a, VERM, .008)
        for a in ((x0, q, x0 + .004, h - q), (x1 - .004, q, x1, h - q), (x0, q, x1, q + .004), (x0, h - q - .004, x1, h - q)): R_(T, *a, CREME, .006)
        [rosa(T, q / 2, y, .0125, 8, z=.009) for y in np.linspace(q / 2, h - q / 2, 13)]; [rosa(T, x, y, .0125, 8, z=.009) for x in np.linspace(q / 2, w - q, 5)[1:] for y in (q / 2, h - q / 2)]
    return Des(w, h, fn, '#f1e4c6', 55, corte=.0010, ppm=min(PPM, 700))


def d_casco(w=1.1, h=.33):
    """The boat's side, from the stern to the bow: three dolphins on the sea, the waves under them, the red gunwale."""
    def fn(T): P = Mao(T, .0016); mar(T, 0, 0, w, h, AZUL, 4, .06); ondas(T, 0, w, 0, h * .24, 8, (OCRE, CREME)); [P.delfim(x, h * .53, .128, g) for x, g in ((.22, .14), (.55, 0.), (.88, -.12))]; risca(T, h * .80, h * .84, CREME, .002); ondas(T, 0, w, h * .84, h, 11, (VERM, OCRE))
    return Des(w, h, fn, AZUL, 58, corte=.0008)


def canto(T, n, h):
    """A small square post: red, its rings of ochre, cream and blue, on each of its faces."""
    m = T.i(n); T.tin(m, VERM, .46, .08); y = T.Y
    for q, w_, c in ((.36, .034, AZUL), (.36, .040, CREME), (-.36, .034, AZUL), (-.36, .040, CREME)): d = np.abs(y - q * h); T.tin(m * (d < w_ / 2) * (1 if c == AZUL else d > .0145), c, .46, .05)
    T.tin(m * (np.abs(((y + np.abs(T.X) * .0) / .056) % 1 - .5) < .10) * (np.abs(y) < h * .30), OCRE, .46, .06)


def d_banco(w, h):
    def fn(T): risca(T, 0, h * .16, VERM, .001); ondas(T, 0, w, h * .16, h * .46, 4, (OCRE, CREME, AZUL)); risca(T, h * .46, h * .50, VERM, .003); meias(T, 0, w, h * .52, h * .86, 3); risca(T, h * .50, h * .52, CREME, .002); risca(T, h * .86, h * .90, CREME, .002); risca(T, h * .90, h, VERM, .003)
    return Des(w, h, fn, GESSO, 57, corte=.0010)


def d_tampo(w, h, q=.066, fundo=None, corda=True):
    """A table's top: the border let in the dark wood — a pale line, the running spiral, a rosette in each corner — round the bare board."""
    def fn(T):
        for a, e, c in ((.008, .0045, CREME), (q - .010, .0045, CREME)): [R_(T, *b_, c, .0006, .0006, .002) for b_ in ((a, a, w - a, a + e), (a, h - a - e, w - a, h - a), (a, a, a + e, h - a), (w - a - e, a, w - a, h - a))]
        a, b_ = .016, q - .014; k = b_ - a; nx, ny = round((w - 2 * q) / (k * 1.3)), round((h - 2 * q) / (k * 1.3)); [corre(T, q, w - q, y, y + k, nx, CREME, VERM, .0006, k * .11) for y in (a, h - b_)]
        for s in (0, 1): X0 = w - q / 2 - .001 if s else q / 2 + .001; [(T.forma(bola(X0, q + (h - 2 * q) * (i + .5) / ny, k * .42, n=20), CREME, .0006, .0008, .003, tom=0), T.forma(bola(X0, q + (h - 2 * q) * (i + .5) / ny, k * .24, n=16), VERM if i % 2 else AZUL, .0012, .0008, .003, tom=0)) for i in range(ny)]
        [rosa(T, X, Y, q * .36, 8, CREME, VERM, .0008) for X in (q / 2, w - q / 2) for Y in (q / 2, h - q / 2)]
    return Des(w, h, fn, '#4a2a1c', 60, cobre=False, corte=.0006, ppm=min(PPM, 800))


@feito
def est_familia(tam=TAM):
    r = assado('est_familia', lambda: assa((berco, banco_cama, mesa_casa), tam)); T = Tinta(r); X, Y, Z = T.X, T.Y, T.Z; N = T.N; ax, ay, az = (np.abs(N[..., i]) for i in range(3)); u_, v_ = T['u'], T['v']
    # the boat
    m = T.i('c-casco'); T.pau('c-casco', (0, 0, 1)); T.papel(d_casco(), u_, v_, m, .55, .165); T.pau(('c-dentro', 'c-fundo'), (0, 0, 1)); m = T.i('c-borda'); a = np.arctan2(X, Z); T.tin(m, VERM, .8, .08); T.tin(m * (np.sin(a * 60 + Y * 200) > .55), OCRE, .8, .05); T.pau('c-balanco', (1, 0, 0)); m = T.i('c-balanco'); T.tin(m * (az < .93), VERM, .46); T.tin(m * (az > .55) * (np.abs(np.abs(X) - .115) < .030) * (Y > .04), OCRE, .46, .05)
    pinta_acolchoado(T, 'c-manta', .33, .385); pinta_almofada(T, ('c-travesseiro',), .225, .150, AZUL, VERM); T.pano(T.i('c-lencol'), X, Z, '#e8dabd')
    # the bench of the wall
    T.cal(T.i('n-corpo', 'n-lado')); T.gesso(T.i('n-laje')); T.face('n-corpo', d_banco(.70, .375), '+Z'); T.cal(T.i('n-sob')); m = T.i('n-colchao'); a = np.abs(u_); T.pano(m, u_, v_, '#a83a2b', w=.007, listras=lambda x, y: {CREME: np.maximum(T.risco(np.abs((x + 10) % .112 - .056) - .017, .0042), T.risco(np.abs((x + 10) % .112 - .056) - .031, .0018)), AZUL: T.risco((x + 10) % .112 - .056, .0085)}); [T.tin(m * T.risco(a - e, .0062), OCRE, .85, .08) for e in beira(.336, .415, .505)[3:]]
    for i, (c1, c2, c3) in enumerate(((CREME, OCRE, AZUL), (VERM, AZUL, '#dfa648'))): pinta_almofada(T, ('n-almofada%d' % i,), .52, .33, c1, c2, c3)
    # the table and its benches
    T.pau(('h-tampo', 'h-trava', 'h-banco'), (0, 0, 1), 'cipreste'); T.pau(('h-aba', 'h-pe2', 'h-bpe2'), (1, 0, 0), 'escuro'); T.pau(('h-pe', 'h-bpe'), (0, 1, 0)); D = d_tampo(.57, 1.00); T.tin(T.i('h-tampo') * (N[..., 1] > .6) * ((np.abs(X) > .285 - .064) | (np.abs(Z) > .50 - .064)), '#5a3020', .42, .05); T.face('h-tampo', D, '+Y'); T.tin(T.i('h-tampo', 'h-banco') * (ay < .5), VERM, .46); [T.face('h-aba', Des(w, .070, lambda q, w=w, k=k: (risca(q, 0, .005, VERM, .002), risca(q, .065, .070, VERM, .002), corre(q, 0, w, .007, .063, k, CREME, OCRE, .002)), AZUL, 59), e) for w, k, e in ((.88, 13, 'X'), (.46, 7, 'Z'))]
    T.tin(T.i('h-banco') * (N[..., 1] > .6) * (np.abs(np.abs(X) - .112) < .008), CREME, .5, .1); T.tin(T.i('h-banco') * (N[..., 1] > .6) * (np.abs(X) > .124), AZUL, .5, .12)
    for n, h, w in (('h-pe', .615, .46), ('h-bpe', .365, .27)): m = T.i(n) * (az > .55); T.face(n, Des(w, h, lambda q, w=w, h=h: (ondas(q, 0, w, 0, h * .20, 2, (VERM, OCRE, CREME)), ondas(q, 0, w, h * .80, h, 2, (CREME, OCRE, VERM)), rosa(q, w / 2, h / 2, w * .20, 10)), AZUL, 61), 'Z', 0, h / 2); T.tin(T.i(n) * (az < .93), VERM, .46)
    T.fecha(.55, ('c-manta', 'c-travesseiro', 'c-lencol', 'n-colchao', 'n-almofada0', 'n-almofada1')); entrega('est_familia', r, T)


@feito
def est_arca(tam=TAM):
    r = assado('est_arca', lambda: assa((arca, armario), tam)); T = Tinta(r); X, Y, Z = T.X, T.Y, T.Z; N = T.N; ax, ay = (np.abs(N[..., i]) for i in (0, 1))
    # the chest
    T.pau(('q-corpo', 'q-lado', 'q-chao', 'q-barra', 'q-tampa', 'q-tampa2'), (1, 0, 0)); T.face('q-corpo', d_arca(.76, .374), '+Z'); T.face('q-lado', d_arca(.36, .374, True), '+Z'); canto(T, 'q-canto', .45); T.tin(T.i('q-barra') * (ay < .5), OCRE, .46); T.face('q-tampa', faixa(.90, .060, 'corre'), 'Z'); T.face('q-tampa', faixa(.50, .060, 'corre'), 'X'); m = T.i('q-tampa') * (N[..., 1] > .6); T.tin(m, VERM, .46, .10); T.tin(T.i('q-tampa2'), VERM, .46, .10); m = T.i('q-tampa2') * (N[..., 1] > .6); q = np.maximum(np.abs(X) - .38, np.abs(Z) - .185); T.tin(m * (np.abs(q + .022) < .006), CREME, .46, .08); T.tin(m * (q < -.040), AZUL, .46, .14)
    T.face('q-tampa2', Des(.66, .27, lambda q: corre(q, 0, .66, .02, .25, 3, CREME, OCRE, .0010), AZUL, 62), '+Y'); T.tin(T.i('q-tampa2') * (ay < .5), OCRE, .46); T.tin(T.i('q-botao', 'r-botao'), PRETO, .34, .04, OCRE); T.corda('q-corda', '#c9a566'); T.tin(T.i('q-selo'), '#9a5a3c', .7, .05); m = T.i('q-selo') * (N[..., 1] > .6); T.tin(m * (np.abs(np.hypot(X, Z) - .007) < .0012), '#6a3826', .7, 0)
    # the cupboard
    T.pau(('r-lado', 'r-fundo', 'r-porta'), (0, 1, 0)); T.pau(('r-base', 'r-verga', 'r-crista'), (1, 0, 0), 'escuro'); T.tin(T.i('r-porta', 'r-lado'), VERM, .46); T.face('r-porta', d_portas(.492, 1.40), '+Z'); m = T.i('r-fundo'); T.tin(m, VERM, .50, .16); q = np.maximum(np.abs(X) - .51, np.abs(Y) - .71); T.tin(m * (np.abs(q + .055) < .016), OCRE, .5, .12); D = Des(.40, 1.42, lambda q: (ondas(q, 0, .40, 0, .24, 2, (VERM, OCRE, CREME, AZUL)), cp.papiro(Mao(q, .0014), .20, .22, .86, 3, 7), corre(q, .02, .38, 1.24, 1.39, 2, CREME, OCRE), orla(q, 0, .016, VERM, CREME, .006)), MARE, 63, ppm=min(PPM, 500)); T.face('r-lado', D, '+X'); T.coluna('r-coluna', 1.42, .034)
    T.face('r-base', faixa(1.10, .080, 'onda'), 'Z'); T.face('r-base', faixa(.50, .080, 'onda'), 'X'); T.face('r-verga', faixa(1.10, .110, 'viga', fundo=OCRE), 'Z'); T.face('r-verga', faixa(.48, .110, 'viga', fundo=OCRE), 'X'); tinta_crista(T, 'r-crista', .209, .170); T.fecha(.55); entrega('est_arca', r, T)


# ------------------------------ the archive of the clay tablets, the hero of the study ------------------------------
INCL = .46                                                             # (how its shelves slant: a tablet lies on them and is read from the floor)
def cesta(b, n, a, c, h, tampa=True):
    """A basket of reed, a little wider at its mouth, and its lid."""
    def P(e):
        def g(U, V): an = U * TAU; co, si = np.cos(an), np.sin(an); k = (np.abs(co) ** 3.2 + np.abs(si) ** 3.2) ** (-1 / 3.2); w = .84 + .16 * V ** .7; return np.stack([(a - e) * w * k * co, V * h, (c - e) * w * k * si], -1), np.stack([U * 2 * (a + c) * 1.7, V * h], -1)
        return g
    b.pele(n, P(0), 20, 2, 300, 60, ref=(0, h / 2, 0), peso=.8)
    def T(U, V): an = U * TAU; co, si = np.cos(an), np.sin(an); k = (np.abs(co) ** 3.2 + np.abs(si) ** 3.2) ** (-1 / 3.2); q, e = np.interp(V, [0, .12, 1], [1.04, 1.04, .02]), np.interp(V, [0, .12], [1.18, 1]); return np.stack([a * q * k * co, np.interp(V, [0, .12, .3, .6, 1], [0, .026, .036, .046, .052]), c * q * k * si], -1), np.stack([a * q * e * k * co, c * q * e * k * si], -1)
    b.pele(n + 't', T, 20, 0, 300, 90, vs=(0, .12, .45, 1), ref=(0, -.3, 0), ang=50, peso=.8)


def d_tabuinha(w, h, s):
    """A tablet: lines ruled in the wet clay, and on them strokes and dots of nobody's writing, in heaps of two and three as one counts sheep."""
    def fn(T):
        r = np.random.default_rng(s); n = max(2, round(h / .017)); lt = '#6d3e26'
        for i in range(n + 1): y = .006 + (h - .012) * i / n; T.linha([(.005, y), (w - .005, y)], .0008, lt, .8)
        for i in range(n):
            y = .006 + (h - .012) * (i + .5) / n; x = .010; e = (h - .012) / n * .30
            while x < w - .012:
                k, m = r.integers(0, 4), int(r.integers(2, 4))
                if k == 0: [T.linha([(x + j * .0032, y - e), (x + j * .0032, y + e)], .0011, lt, .9) for j in range(m)]; x += .0032 * m + .004
                elif k == 1: [T.linha([(x + j * .0040, y - .0004), (x + j * .0040 + .0006, y + .0004)], .0026, lt, .9) for j in range(m)]; x += .0040 * m + .004
                elif k == 2: T.linha(np.stack([x + .003 + np.cos(np.linspace(0, TAU, 14)) * .0030, y + np.sin(np.linspace(0, TAU, 14)) * .0036], 1), .0010, lt, .9); x += .010
                else: T.linha([(x, y - e * .7), (x + .0050, y - e * .7)], .0010, lt, .9); T.linha([(x, y + e * .3), (x + .0050, y + e * .3)], .0010, lt, .9); x += .009
    return Des(w, h, fn, '#b9764c', 70 + s, corte=.0011, vario=.16, ppm=1600)
TAB = ((.082, .120), (.080, .108), (.112, .046))


def tabuinhas(b):
    """Three shapes of tablet; a row of them on a reed tray, and the same as they lie on the archive's slanting shelves."""
    b.DT = [d_tabuinha(*q, i) for i, q in enumerate(TAB)]
    for i, (w, h) in enumerate(TAB): b.cx('k-tab%d' % i, w, h, .020, .007, 'xXyYzZ', b=.0045, passo_=.0016, des=dict(Z=b.DT[i]), g=.006, peso=(1.6, 1.6, 1.5)[i])
    b.cx('k-bandeja', .380, .012, .170, .003, 'xXYzZ', peso=.8); d = lambda x, z, y, ry, rx=-q90: M(x, y, z, ry, rx)
    b.monta('tabletes', ('k-bandeja', M(0, .006)), ('k-tab0', d(-.128, 0, .022, .05), d(.045, .004, .022, -.04)), ('k-tab1', d(-.038, .002, .022, -.03), d(-.030, .010, .042, .22)), ('k-tab2', d(.146, .032, .022, .06), d(.146, -.030, .022, -.05)))
    cs, sn = math.cos(INCL), math.sin(INCL)
    def na(x, s, g=0., y=.0105): return M(x, y * cs + s * sn, .165 + y * sn - s * cs, 0, INCL - q90, g)                 # (on the slope, s metres up from the lip)
    b.monta('tabletes-prateleira', ('k-tab0', na(-.143, .068), na(.040, .068, .03)), ('k-tab1', na(-.053, .062, -.03), na(-.045, .186, .03)), ('k-tab2', na(.144, .032, .02), na(.144, .086, -.05), na(-.148, .160, -.05), na(.052, .166, .06)))


def arquivo(b):
    """The archive: four red columns on a plinth of gypsum, a wall of plaster behind each; in the three bays the shelves that slant for the tablets, below them the baskets with their tags of clay; the half rosettes, the beam ends, the waves over all."""
    b.cx('a-base', 1.60, .10, .45, .006, 'xXzZY', peso=.62); b.cx('a-muro', .050, 1.60, .36, .004, 'xXZ', peso=.5); b.cx('a-lado', .050, 1.60, .37, .004, 'xXzZ', peso=.80); b.cx('a-fundo', 1.50, 1.60, .016, .002, 'zZ', peso=.40); poste(b, 'a-coluna', 1.60, .038, 14, peso=1.2, voltas=140)
    b.cx('a-piso', .44, .030, .37, .004, 'yYZ', peso=.45); b.cx('a-tabua', .44, .016, .385, .003, 'yY', peso=.75); b.cx('a-labio', .440, .062, .026, .004, 'yYzZ', peso=1.7); b.cx('a-friso', 1.60, .185, .43, .005, 'xXyzZ', peso=1.0); b.cx('a-viga', 1.60, .090, .45, .005, 'xXyYzZ', peso=.85); onda_c(b, 'a-crista', .195, .125, peso=.9)
    cesta(b, 'a-cesta', .180, .150, .235); b.cx('a-placa', .058, .040, .010, .003, 'xXyYzZ', passo_=.002, peso=1.5); a = np.linspace(0, TAU, 60); cordao(b, 'a-corda', np.stack([.010 * np.sin(a), .040 * np.cos(a) + .038, .004 * np.sin(a)], 1)[2:-2], .0030)
    b.longe_pele('a-cesta', 2, 2); b.longe_pele('a-cestat', 2, 2)
    xs = (-.735, -.245, .245, .735); bx = (-.49, 0, .49); y0 = .10; pr = [.560 + .365 * j for j in range(3)]; zl = .165; cs, sn = math.cos(INCL), math.sin(INCL); L = .385
    b.monta('estante-arquivo', ('a-base', M(0, .05)), ('a-lado', M(-.735, y0 + .80, -.020), vira(M(.735, y0 + .80, -.020))), ('a-muro', M(-.245, y0 + .80, -.025), M(.245, y0 + .80, -.025)), ('a-fundo', M(0, y0 + .80, -.161)), ('a-coluna', *[M(x, y0, .178) for x in xs]), ('a-piso', *[M(x, .450, -.015) for x in bx]),
        ('a-tabua', *[M(x, y - .008 * cs + L / 2 * sn, zl - .008 * sn - L / 2 * cs, 0, INCL) for x in bx for y in pr]), ('a-labio', *[M(x, y + .003, zl + .012) for x in bx for y in pr]), ('a-friso', M(0, 1.7925, -.005)), ('a-viga', M(0, 1.930)), crista('a-crista', 8, .195, 1.971, .13),
        ('a-cesta', *[M(x, y0, -.005) for x in bx]), ('a-cestat', *[M(x, y0 + .232, -.005) for x in bx]), ('a-placa', *[M(x + .02, y0 + .150, .152, .12, -.05) for x in bx]), ('a-corda', *[M(x + .02, y0 + .165, .152, 0, -.10) for x in bx]),
        anc={**{'nicho%d' % (3 * j + i + 1): (bx[i], pr[j], .006, .40, .20, .318) for j in range(3) for i in range(3)}, 'apoio1': (-.49, .465, -.02, .40, .10), 'apoio2': (0, 1.975, -.08, 1.4, .24)})


def d_murol(w, h, vi=False):
    """The archive's outer side: lilies and reeds that rise from the waves, two swallows."""
    def fn(T):
        P = Mao(T, .0016); X = np.linspace(0, w, 70); y = h * .58 + .05 * np.sin(X / w * TAU + 1); T.forma(np.vstack([np.stack([X, y], 1), [(w, 0), (0, 0)]]), '#dcab52', .0004, .0006, .008, linha=(.003, RISCO), tom=0); ondas(T, 0, w, 0, h * .17, 2, (VERM, OCRE, CREME, AZUL))
        cp.papiro(P, w * .62, h * .165, h * .56, 3, 4); cp.touceira(P, w * .34, h * .165, h * .40, 3, VERM, seed=13); cp.andorinha(P, w * .46, h * .90, w * .30, .2); cp.andorinha(P, w * .58, h * .78, w * .22, -.3, True); orla(T, 0, .016, VERM, CREME, .006)
    return Des(w, h, fn, '#f1e4c6', 72, corte=.0010, ppm=min(PPM, 640))


@feito
def est_arquivo(tam=TAM):
    r = assado('est_arquivo', lambda: assa((arquivo, tabuinhas), tam)); T = Tinta(r); X, Y, Z = T.X, T.Y, T.Z; N = T.N; ax, ay, az = (np.abs(N[..., i]) for i in range(3)); u_, v_ = T['u'], T['v']
    T.gesso(T.i('a-base')); m = T.i('a-base') * (az > .6); T.tin(m * (Y < -.028), VERM, .5, .15); T.cal(T.i('a-muro', 'a-lado', 'a-fundo')); T.tin(T.i('a-muro', 'a-lado') * (az > .6), VERM, .5, .1); T.tin(T.i('a-fundo') * (N[..., 2] > .6), AZUL2, .55, .10, GESSO); T.tin(T.i('a-fundo') * (N[..., 2] < -.6) * (Y < -.45), VERM, .55, .12); T.tin(T.i('a-fundo') * (N[..., 2] < -.6) * (np.abs(Y + .43) < .012), PRETO, .55, .1)
    T.face('a-lado', d_murol(.37, 1.60), '-X'); T.coluna('a-coluna', 1.60, .038)
    T.pau(('a-tabua', 'a-labio', 'a-friso', 'a-viga', 'a-crista'), (1, 0, 0)); T.cal(T.i('a-piso')); T.tin(T.i('a-piso') * (az > .6), OCRE, .5, .1); T.face('a-labio', faixa(.44, .062, 'corre', 6), 'Z'); T.tin(T.i('a-labio') * (ay > .6), VERM, .46, .1); T.face('a-friso', faixa(1.60, .185, 'meia', 6, CREME), 'Z'); T.face('a-friso', faixa(.43, .185, 'meia', 2, CREME), 'X'); T.face('a-viga', faixa(1.60, .090, 'viga', 18, OCRE), 'Z'); T.face('a-viga', faixa(.45, .090, 'viga', 5, OCRE), 'X'); T.tin(T.i('a-viga') * (ay > .6), VERM, .5, .15); tinta_crista(T, 'a-crista', .195, .125)
    fx = lambda c1, c2, p: (lambda i, j, so: {c1: ((i + j + 200) % p == 1) * so, c2: ((i - j + 200) % p == 2) * ~so}); T.esteira(T.i('a-cesta'), u_, v_, .017, '#d8b271', '#8d6a3a', faixas=fx(VERM, AZUL, 9)); T.esteira(T.i('a-cestat'), u_, v_, .017, '#d8b271', '#8d6a3a', faixas=fx(VERM, AZUL, 9)); T.tin(T.i('a-placa'), '#c07f55', .7, .05); m = T.i('a-placa') * (N[..., 2] > .6); [T.tin(m * (np.abs(Y - y) < .0013) * (np.abs(X) < .020) * (np.sin(X * 1500 + y * 900) > -.2), '#6d3e26', .8, 0) for y in (-.010, 0, .010)]; T.tin(T.i('a-corda'), '#b98f52', .85, .05)
    for i, (w, h) in enumerate(TAB): m = T.i('k-tab%d' % i); c = ('#b9764c', '#c58a5e', '#a5633f')[i]; T.tin(m, c, .72, .05, '#dcb088'); T.face('k-tab%d' % i, d_tabuinha(w, h, i), '+Z', alto=0)
    T.esteira(T.i('k-bandeja'), np.where(ax > .6, Y, X), np.where(az > .6, Y, Z), .012, '#d8b271', '#8d6a3a'); T.fecha(.55); entrega('est_arquivo', r, T)


def tinta_crista(T, n, L, h): T.tin(T.i(n), VERM, .46); T.face(n, d_crista(L, h), 'Z', 0, h / 2)


# ------------------------------ the coffer of the octopus, the shrine ------------------------------
def d_cofre(w, h):
    """Two rows of great spirals hand in hand, the one the other's glass, rosettes in the lap between them; the red frame with its gilt studs."""
    def fn(T):
        q = .026; R_(T, 0, 0, w, h, VERM, .003); T.forma(caixa(q, q, w - q, h - q), AZUL, -.003, .001, .004, tom=0); W, m = w - 2 * q, h / 2; n = round(W / .160); L = W / n; e = .020
        corre(T, q, w - q, m + e, h - q - .012, n, CREME, OCRE, .004)
        with T.dentro(caixa(q, q, w - q, m - e)): corre(T, q, w - q, q + .012, m - e, n, CREME, OCRE, .004)
        for x in np.linspace(q, w - q, 2 * n + 1)[1:-1]: rosa(T, x, m, .0165, 8, BRANCO, VERM, .004)
        for y in (m - e, m + e): T.linha([(q, y), (w - q, y)], .0045, VERM)
        for x in np.linspace(q / 2, w - q / 2, 8 if w > .5 else 7): [T.ouro(bola(x, y, .0062, n=14), .006, .002, .004) for y in (q / 2, h - q / 2)]
        for y in np.linspace(q / 2, h - q / 2, 6)[1:-1]: [T.ouro(bola(x, y, .0062, n=14), .006, .002, .004) for x in (q / 2, w - q / 2)]
    return Des(w, h, fn, VERM, 80, corte=.0012)


ARMS = [((-.05, -.10), (-.22, -.30), (-.48, -.20), (-.62, -.40), .105, 1), ((.05, -.10), (.22, -.31), (.48, -.20), (.62, -.36), .100, -1), ((-.09, -.04), (-.34, -.08), (-.42, .18), (-.70, .06), .105, -1), ((.09, -.04), (.34, -.08), (.42, .20), (.70, .10), .105, 1), ((-.02, -.12), (-.08, -.40), (-.24, -.40), (-.20, -.58), .095, 1), ((.02, -.12), (.08, -.40), (.26, -.38), (.21, -.55), .092, -1), ((-.09, .0), (-.26, .10), (-.24, .30), (-.44, .40), .085, 1), ((.09, .0), (.26, .12), (.24, .32), (.46, .42), .085, -1)]
def aneis(C, n, passo_):
    """Which points of a path get a ring of the light sweep: evenly along it (passo_: as good as a turn of 19 degrees), and closer where it turns."""
    d = np.diff(C, axis=0); l = np.linalg.norm(d, axis=1); d /= l[:, None]; w = np.r_[0, np.cumsum(l / passo_ + np.r_[0, np.arccos(np.clip((d[1:] * d[:-1]).sum(1), -1, 1))] / .33)]; return np.unique(np.searchsorted(w, np.linspace(0, w[-1], n)).clip(0, len(C) - 1))


def octopode(b, k=.385):
    """The octopus asleep on the lid: the great soft head thrown back, the eyes under heavy lids (turned by themselves: they are looked into), the arms that wander to the corners and curl there, their suckers along one side."""
    b.barro('o-corpo', [E_((0, .040, -.052), (.056, .044, .078)), E_((0, .034, .020), (.044, .032, .040), .022), E_((0, .016, .020), (.066, .020, .056), .016), *[E_((s * .031, .051, .032), (.0205, .0215, .0205), .004) for s in (1, -1)]], .0018, 760, .0028, g=.007, peso=1.3); b.torno('o-olho', ('p', .0122, -.006), ('p', .0132, 0), ('d', .0066, 4), lados=18, h=.0006, peso=5)
    for i, (a, c, d, e, R, gi) in enumerate(ARMS):
        L = mo.bez(a, c, d, e, 60); v = L[-1] - L[-2]; a0 = math.atan2(v[1], v[0]); o = L[-1] + R * np.array([-math.sin(a0), math.cos(a0)]) * gi; Q = np.vstack([L[:-1], mo.espiral(*o, R, R * .24, a0 - gi * PI / 2, gi * 1.35, 80)]) * k; q = np.linspace(0, 1, len(Q)); r_ = .0195 * (1 - q) ** .62 + .0050
        fora = np.clip(np.maximum(np.abs(Q[:, 0]) - .292, np.abs(Q[:, 1] + .0) - .240) / .02, 0, 1); y = r_ * .62 - .038 * fora + .010 * np.sin(q * 9 + i) * (1 - q) * passo(.03, .24, q); C = np.stack([Q[:, 0], y, -Q[:, 1]], 1)
        def rel(U, V, r_=r_, C=C): v = V / V.max(); j = np.abs(v - (.5 if gi > 0 else .0)) if gi > 0 else np.minimum(v, 1 - v); w = np.exp(-(j / .07) ** 2); return w * .0022 * (np.abs(np.sin(U / .0062)) - .3)
        s = aneis(C, 33, .034)
        b.add('o-braco%d' % i, f.varre(f.redonda(30, .014), C, r_ / .014, (0, 1, 0), relevo=rel), f.fecha_normais(f.varre(f.redonda(8, .014 * 1.04), C[s], r_[s] / .014, (0, 1, 0), emenda=True), 80), g=.007, peso=1.35)


def cofre(b):
    """The hero of the treasury: four red posts, the great spirals on its sides, a cord from the lid to the front under a seal of clay — and on the lid the octopus keeps it."""
    b.Dc = {'Z': d_cofre(.51, .400), 'z': d_cofre(.51, .400), 'X': d_cofre(.41, .400), 'x': d_cofre(.41, .400)}
    b.cx('c-frente', .51, .400, .48, .003, 'zZ', passo_=.0024, des=b.Dc, g=.03, peso=1.05); b.cx('c-lado', .56, .400, .41, .003, 'xX', passo_=.0024, des=b.Dc, g=.03, peso=.95); b.cx('c-canto', .066, .500, .066, .006, 'xXzZ', peso=.8); b.parte('c-tampa', .70, .055, .60, 2, 2, r=.006, faces='XYyZ', peso=1.1); b.parte('c-tampa2', .60, .040, .50, 2, 2, r=.008, faces='XZY', peso=1.1); b.cx('c-fundo', .54, .012, .46, .002, 'y', peso=.2)
    octopode(b); b.torno('c-botao', ('p', .014, 0), ('p', .013, .014), ('r', .026, .030, .5, 3), ('d', .046, 3), lados=12, peso=.9); a = np.linspace(0, TAU * 2.0, 150); cordao(b, 'c-corda', np.stack([(.019 + .004 * np.sin(a * .5)) * np.sin(a), .062 * np.cos(a), .003 * np.sin(a * 1.5)], 1), .0050, 1.0); b.torno('c-selo', ('p', .024, 0), ('p', .027, .008), ('r', .020, .017, .5, 3), ('p', .018, .015), ('d', .0164, 1), lados=16, peso=1.4)
    b.monta('cofre', ('c-frente', M(0, .300)), ('c-lado', M(0, .300)), ('c-fundo', M(0, .1095)), ('c-canto', *[M(x, .250, z) for x in (.290, -.290) for z in (.240, -.240)]), ('c-tampa', *quatro(.5275)), ('c-tampa2', *quatro(.575)), ('o-corpo', M(0, .592, .012)), *[('o-braco%d' % i, M(0, .592, .012)) for i in range(8)], ('o-olho', *[M(s * .0419, .592 + .0562, .012 + .0435, s * .711, 1.265) for s in (1, -1)]), ('c-botao', M(0, .528, .294, 0, q90), M(0, .405, .236, 0, q90)), ('c-corda', M(0, .468, .290, 0, .42)), ('c-selo', M(0, .468, .292, 0, q90 - .40)), anc=None)


def chifres(w, h):
    """The horns of the altars: a stone cut like the horizon between two hills."""
    P = mo.curva([(-w * .40, 0), (-w * .46, h * .45), (-w * .50, h), (-w * .36, h * .78), (-w * .24, h * .44), (0, h * .30), (w * .24, h * .44), (w * .36, h * .78), (w * .50, h), (w * .46, h * .45), (w * .40, 0)], 7); return lambda c, p: c.drawPath(mo.via(P + [w / 2, 0], True), p)


def figura(b):
    """The small lady of the shrine, a hand and a half high: the bell of her skirt in five flounces, a shawl crossed on her breast, both arms raised, on her head a crown with a shell in it."""
    def rel(U, V, an, y): q = np.clip(y / .205, 0, 1) * 5; k = q - np.floor(q); return .0030 * (1 - k) ** 1.5 * (y < .205) + .0012 * (1 - k) * np.cos(an * 26 + np.floor(q) * 2) * (y < .205)
    b.torno('s-saia', ('p', .088, 0), ('p', .090, .006), ('c', .040, .205, -.10, 5), ('p', .037, .222), ('p', .001, .222), lados=24, relevo=rel, voltas=420, h=.0016, peso=2.2)
    P = [E_((0, .262, 0), (.040, .046, .027)), C_((0, .215, 0), (0, .24, 0), .034, .034, .012), E_((0, .292, 0), (.050, .019, .024), .010), C_((0, .305, .0), (0, .325, .002), .013, .012, .006), E_((0, .350, .005), (.0235, .0295, .0255), .004), E_((0, .347, .030), (.0040, .0062, .0050), .002), E_((0, .352, -.010), (.0285, .032, .0245), .004), C_((0, .335, -.022), (0, .270, -.028), .017, .012, .006)]
    for s in (1, -1): P += [T_([(s * .044, .294, 0), (s * .082, .288, .006), (s * .100, .325, .010), (s * .104, .372, .010)], [.0135, .0115, .0100, .0085], .006), E_((s * .105, .392, .011), (.0100, .0175, .0050), .003), T_([(s * .024, .344, .006), (s * .029, .322, .012), (s * .031, .300, .018), (s * .027, .284, .021)], [.0050, .0048, .0044, .0030], .001)]
    P += [f.u(f.Tubo([(math.sin(a) * .0265, .375, math.cos(a) * .0255) for a in np.linspace(0, TAU, 17)], [.0058] * 17), .002)] + [E_((math.sin(a) * .012, .398 + .004 * math.cos(a * 2), .010), (.0050, .020, .0045), .002) for a in (0,)] + [T_([(math.sin(a) * .010, .382, .010), (math.sin(a) * .030, .382 + math.cos(a) * .032, .008)], [.0050, .0075], .0015) for a in (-1.15, -.6, .6, 1.15)]
    b.barro('s-corpo', P, .0013, 1800, .0021, g=.004, peso=3.7)


def oratorio(b):
    """The shrine: a bench of plaster with its waves, two red columns that hold the beam ends and the horns of the altar, the garden behind; between two pairs of stone horns the small lady, shells before her."""
    b.parte('t-banco', .88, .340, .43, 2, 1, r=.004, faces='XZz', peso=.95); b.parte('t-laje', .90, .040, .45, 2, 1, r=.006, faces='XzZyY', peso=.7); b.parte('t-parede', .84, .860, .067, 2, 1, r=.003, faces='XZ', peso=1.35); b.cx('t-tras', .84, .860, .008, .002, 'z', peso=.25); b.cx('t-degrau', .30, .100, .20, .004, 'xXZY', peso=.8); poste(b, 't-coluna', .860, .031, 12, peso=.75, voltas=110); b.parte('t-verga', .90, .100, .30, 2, 1, r=.005, faces='XyYzZ', peso=1.0)
    b.corte('t-chifre', .30, .150, chifres(.30, .150), .044, 46, 13, 1000, .005, peso=1.3); b.corte('t-chifre2', .20, .165, chifres(.20, .165), .046, 44, 11, 1000, .005, peso=1.4); concha = lambda c, p: c.drawPath(mo.via(np.vstack([[(.040, .004)], [(.045 + math.sin(a) * .043 * (1 + .05 * math.cos(a * 9)), .028 + math.cos(a) * .040 * (1 + .05 * math.cos(a * 9))) for a in np.linspace(-1.9, 1.9, 40)], [(.050, .004)]]), True), p); b.corte('t-concha', .09, .075, concha, .016, 22, 4, 1100, .010, verso=False, peso=1.0); figura(b)
    b.monta('oratorio', ('t-banco', M(0, .170, -.005), vira(M(0, .170, -.005))), ('t-laje', M(0, .360), vira(M(0, .360))), ('t-parede', M(0, .810, -.1865), vira(M(0, .810, -.1865))), ('t-tras', M(0, .810, -.2155)), ('t-degrau', M(0, .430, -.060)), ('t-coluna', M(.375, .380, .020), M(-.375, .380, .020)), ('t-verga', M(0, 1.290, -.065), vira(M(0, 1.290, -.065))), ('t-chifre', *[M(x, 1.338, -.040) for x in (-.29, 0, .29)]), ('t-chifre2', M(-.245, .380, -.055, .10), M(.245, .380, -.055, -.10)), ('s-saia', M(0, .480, -.065, 0, 0, 0, (.98, .98, .98))), ('s-corpo', M(0, .480, -.065, 0, 0, 0, (.98, .98, .98))),
        ('t-concha', *[M(x, .384, z, g, -1.25) for x, z, g in ((-.13, .135, .3), (-.045, .160, -.1), (.050, .158, .12), (.135, .130, -.35))]), anc=dict(apoio1=(0, .38, .085, .56, .10), apoio2=(-.27, .38, .130, .14, .12), apoio3=(.27, .38, .130, .14, .12)))


def d_jardim(w, h):
    """The shrine's wall: lilies on both sides of the empty middle, two birds, a sky of cream over the ochre hill."""
    def fn(T):
        P = Mao(T, .0014); X = np.linspace(0, w, 80); ondas(T, 0, w, 0, h * .14, 4, (OCRE, CREME)); y = h * .60 + .04 * np.cos(X / w * TAU); T.forma(np.vstack([np.stack([X, y], 1), [(w, h * 1.1), (0, h * 1.1)]]), '#f1e4c6', .0004, .0006, .008, linha=(.003, RISCO), tom=0)
        for s in (0, 1): S = lambda x: w - x if s else x; cp.touceira(P, S(w * .24), h * .13, h * .62, 3, CREME, seed=21 + s); cp.touceira(P, S(w * .40), h * .13, h * .30, 2, VERM, seed=25 + s); cp.andorinha(P, S(w * .33), h * .86, w * .085, .25 * (1 - 2 * s), bool(s))
        rosa(T, w / 2, h * .80, .060, 14); orla(T, 0, .014, VERM, CREME, .005)
    return Des(w, h, fn, AZUL, 84, corte=.0010, ppm=min(PPM, 700))


@feito
def est_cofre(tam=TAM):
    r = assado('est_cofre', lambda: assa((cofre, oratorio), tam)); T = Tinta(r); X, Y, Z = T.X, T.Y, T.Z; N = T.N; ax, ay, az = (np.abs(N[..., i]) for i in range(3))
    T.pau(('c-tampa', 'c-tampa2', 'c-fundo'), (1, 0, 0)); T.tin(T.i('c-frente', 'c-lado'), VERM); T.face('c-frente', d_cofre(.51, .400), 'Z', alto=0); T.face('c-lado', d_cofre(.41, .400), 'X', alto=0); canto(T, 'c-canto', .50); T.face('c-tampa', faixa(.70, .055, 'corre', 13), 'Z'); T.face('c-tampa', faixa(.60, .055, 'corre', 11), 'X'); T.tin(T.i('c-tampa') * (ay > .6), VERM, .44, .08); T.tin(T.i('c-tampa2'), OCRE, .46, .08); m = T.i('c-tampa2') * (N[..., 1] > .6); q = np.maximum(np.abs(X) - .30, np.abs(Z) - .25); T.tin(m, AZUL, .44, .08, CREME); T.la(m * 0, X, Z); T.tin(m * (q > -.024), VERM, .46, .08); T.tin(m * (np.abs(q + .029) < .005), CREME, .46, .05); w = .5 + .5 * np.sin(Z * 95 + 1.2 * np.sin(X * 30)); T.tin(m * (q < -.036) * (w > .955), '#9cc3d0', .46, .05)
    o = T.i('o-corpo', *['o-braco%d' % i for i in range(8)]); T.tin(o, '#8a4a2a'); T.ouro(o); m = T.i('o-olho'); q = np.hypot(X, Z); v = -Z; pal = .0034 - .0052 * (X / .0132) ** 2; T.tin(m, BRANCO, .22, 0)
    T.tin(m * (np.hypot(X, v + .0026) < .0068), OCRE, .20, 0); T.tin(m * T.risco(np.hypot(np.maximum(np.abs(X) - .0032, 0), v + .0026), .0023), PRETO, .14, 0); T.tin(m * T.risco(v - pal + .0010, .0010), PRETO, .4, 0); T.tin(m * T.risco(q - .0112, .0008), PRETO, .4, 0); T.ouro(m * ((v > pal) | (q > .0118)))    # (half asleep: the lid is the head's own gold)
    T.tin(T.i('c-botao'), PRETO, .34, .04, OCRE); T.corda('c-corda', '#cfa964'); m = T.i('c-selo'); T.tin(m, '#a5633f', .7, .05); R = np.hypot(X, Z); a = np.arctan2(X, Z); T.poe((t.lin('#8a4e31')[None, None], .75, 0., -.0012), m * (N[..., 1] > .6) * (R < .0150) * ((np.abs(np.sin(a * 4)) * .012 + .003 > R) | (np.abs(R - .0135) < .0009)))
    # the shrine
    T.cal(T.i('t-banco', 't-degrau', 't-parede', 't-tras')); T.tin(T.i('t-tras') * (Y > .36), VERM); T.tin(T.i('t-tras') * (np.abs(Y - .34) < .008), OCRE); T.gesso(T.i('t-laje', 't-chifre2'), '#efe6d4'); T.face('t-banco', Des(.88, .34, lambda q: (risca(q, 0, .05, VERM, .001), ondas(q, 0, .88, .05, .15, 4.5, (OCRE, CREME, AZUL), fase=0), risca(q, .15, .162, VERM, .003), meias(q, 0, .88, .168, .296, 4), risca(q, .162, .168, CREME, .002), risca(q, .296, .304, CREME, .002), risca(q, .304, .34, VERM, .003)), GESSO, 85, corte=.0010), '+Z'); T.face('t-banco', Des(.43, .34, lambda q: (risca(q, 0, .05, VERM, .001), ondas(q, 0, .43, .05, .15, 2, (OCRE, CREME, AZUL)), risca(q, .15, .162, VERM, .003), risca(q, .304, .34, VERM, .003), corre(q, 0, .43, .175, .292, 3, AZUL, VERM)), GESSO, 86, corte=.0010), 'X'); T.tin(T.i('t-banco') * (N[..., 2] < -.6) * (Y < -.10), VERM)
    T.face('t-parede', d_jardim(.84, .86), '+Z'); T.tin(T.i('t-parede') * (ax > .6), VERM); T.coluna('t-coluna', .86, .031); T.face('t-degrau', faixa(.30, .10, 'rosa', 3), '+Z'); T.face('t-degrau', faixa(.20, .10, 'rosa', 2), 'X'); T.pau('t-verga', (1, 0, 0)); T.face('t-verga', faixa(.90, .10, 'viga', 9, OCRE), 'Z'); T.face('t-verga', faixa(.30, .10, 'viga', 3, OCRE), 'X'); T.tin(T.i('t-verga') * (ay > .6), VERM, .5, .12); T.cal(T.i('t-chifre'), '#f1e8d6', .08); T.tin(T.i('t-chifre') * (Y < .022), VERM, .5, .1)
    m = T.i('t-concha'); R = np.hypot(X, Y - .012); a = np.arctan2(X, Y - .012); T.tin(m, '#efd9c4', .45, .06, ROSA); T.tin(m * (np.abs((a / .46) % 1 - .5) < .13) * (R > .012), VERM, .45, .06, ROSA)
    # the small lady
    m = T.i('s-saia'); q = np.clip(Y / .205, 0, .999) * 5; i = np.floor(q); k = q - i
    for j, c in enumerate((AZUL, OCRE, VERM, AZUL, OCRE)): T.tin(m * (i == j), c, .5, .05)
    T.tin(m * (k < .20) * (Y < .205), CREME, .5, .04); T.tin(m * (np.abs(k - .24) < .045) * (Y < .205), PRETO, .5, .02); T.tin(m * (Y > .205), VERM, .5, .03)
    m = T.i('s-corpo'); aX = np.abs(X); T.tin(m, '#d9a07c', .5, .03); vest = ((Y < .298) & (aX < .078)) | ((aX > .034 - .0) & (aX < .078) & (Y < .325)); T.tin(m * vest, AZUL, .5, .04); T.tin(m * vest * (np.abs(aX - .012 - (Y - .235) * .45) < .0052) * (Z > 0), CREME, .5, .03); T.tin(m * vest * (np.abs(aX - .012 - (Y - .235) * .45) < .0022) * (Z > 0), VERM, .5, .02); T.tin(m * (np.abs(aX - .0755) < .0045) * (Y < .325), CREME, .5, .03); T.tin(m * (np.abs(Y - .362) < .0036) * (aX > .085), OCRE, .5, .02)
    cab = (Y > .268) * ((Z < .012) | (Y > .366)) * (aX < .036) * ((Y > .318) | (Z < -.012)); T.tin(m * cab, PRETO, .45, .03); T.tin(m * (aX > .0215) * (aX < .037) * (Y > .280) * (Y < .352) * (Z > .001), PRETO, .45, .03); T.tin(m * (Y > .3685) * (Y < .3815) * (aX < .036), OCRE, .45, .03); T.tin(m * (Y > .3815) * (aX < .05), ROSA, .45, .03); T.tin(m * (Y > .3815) * (aX < .05) * (np.abs(np.sin(np.arctan2(X, Y - .372) * 7)) < .3), VERM, .45, .03)
    fr = m * (Z > .012) * (Y > .325) * (Y < .3675); k = T.dens * 3.2; oval = lambda cx, cy, rx, ry: np.clip((1 - np.hypot((aX - cx) / rx, (Y - cy) / ry)) * min(rx, ry) * k + .5, 0, 1); fio = lambda d, e: np.clip((e - np.abs(d)) * k + .5, 0, 1)
    T.tin(fr * oval(.0094, .3537, .0067, .0039), PRETO, .4, 0); T.tin(fr * oval(.0094, .3535, .0053, .0026), BRANCO, .35, 0); T.tin(fr * oval(.0090, .3536, .0024, .0027), PRETO, .3, 0); T.tin(fr * fio(Y - .3617 + (aX - .009) ** 2 * 40, .0010) * (aX > .003) * (aX < .0175), PRETO, .4, 0); T.tin(fr * oval(0, .3366, .0066, .0021), VERM, .4, 0); T.tin(fr * fio(Y - .3366, .0004) * (aX < .0060), '#6d2a20', .4, 0); T.tin(fr * oval(.0165, .3440, .0042, .0036) * .45, '#cf7a5c', .5, 0); T.fecha(.55); entrega('est_cofre', r, T)


# ------------------------------ the tables ------------------------------
@functools.lru_cache(None)
def perna_c():
    """The way of the table's leg, from the apron down: it bends in, comes out and curls up in an open scroll about its eye (and how far along each point is)."""
    sp = mo.espiral(.050, .066, .060, .012, 3.53, 1.30, 110); k = mo.curva([(.0, .64), (-.012, .50), (-.045, .34), (-.048, .20), (-.030, .105), sp[0]], 22); C = np.vstack([k[:-1], sp]); C = f.suave(np.c_[C, 0 * C[:, 0]], 300); q = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; return C, q / q[-1]


def gabinete(b):
    """The ruler's: a top of dark wood with the spiral let in all round it, on four legs that bend in and curl at the foot, the rosettes under the edge."""
    b.parte('g-tampo', 1.60, .045, .80, faces='XyYzZ', peso=.95); b.parte('g-aba', 1.44, .085, .64, 2, 2, r=.004, faces='XZ', peso=1.05); C, q = perna_c(); e = np.stack([np.interp(q, [0, .12, .6, 1], [.036, .032, .028, .026]), np.interp(q, [0, .12, .5, .66, .82, .92, 1], [.036, .030, .026, .019, .0125, .0105, .0080])], 1); sec = f.redonda(40); sec = sec * (np.abs(sec[:, :1]) ** 5 + np.abs(sec[:, 1:]) ** 5) ** (-1 / 5); s8 = f.redonda(8) * 1.0; s8 = np.array([(1, .72), (.72, 1), (-.72, 1), (-1, .72), (-1, -.72), (-.72, -1), (.72, -1), (1, -.72)]); i = aneis(C, 46, .085)
    k_ = .030; alta = f.varre(sec * k_, C, e / k_, (0, 0, 1)); b.add('g-perna', alta, f.fecha_normais(f.varre(s8 * k_, C[i], e[i] / k_ * 1.02, (0, 0, 1), emenda=True), 50), g=.012, peso=1.05)
    b.cx('g-trava', 1.18, .040, .036, .005, 'yYzZ', peso=.6); b.cx('g-trava2', .036, .040, .50, .005, 'xXyY', peso=.6); b.torno('g-olho', ('p', .0150, 0), ('p', .0150, .029), ('p', .0125, .0315), ('d', .0370, 2), lados=12, h=.0006, peso=1.5); b.torno('g-disco', ('p', .070, 0), ('p', .070, .010), ('r', .058, .018, .5, 3), ('p', .054, .014), ('p', .026, .018), ('d', .034, 3), lados=24, peso=1.1)
    b.monta('mesa-gabinete', ('g-tampo', M(0, .7375), vira(M(0, .7375))), ('g-aba', *quatro(.675)), ('g-perna', *[M(sx * .640, -b.p['g-perna'].leve.V[:, 1].min(), sz * .270, 0 if sx > 0 else PI) for sx in (1, -1) for sz in (1, -1)]), ('g-olho', *[M(sx * .640 + sx * .050, .066 - b.p['g-perna'].leve.V[:, 1].min(), sz * .270, 0 if o > 0 else PI, q90) for sx in (1, -1) for sz in (1, -1) for o in (1, -1)]), ('g-trava', M(0, .200, .0)), ('g-trava2', M(.592, .200), M(-.592, .200)), ('g-disco', M(0, .200, .016, 0, q90), M(0, .200, -.016, PI, q90)), anc=dict(apoio1=(0, .76, -.02, 1.38, .60), apoio2=(-.52, .76, .16, .40, .30), apoio3=(.52, .76, .16, .40, .30)))


def mapa(b):
    """The map's: a clear top of gypsum on one great foot whose four sides bend in, the bands of the sea about its waist."""
    b.parte('m-tampo', 1.80, .075, 1.20, 2, 1, r=.008, faces='XYzZ', peso=.66); b.cx('m-sob', 1.788, .004, 1.188, .001, 'y', peso=.12); b.parte('m-friso', 1.62, .070, 1.02, 2, 2, r=.005, faces='XZy', peso=.95); b.parte('m-base', 1.50, .085, .92, 2, 2, r=.008, faces='XZY', peso=.65)
    A = np.linspace(PI, 0, 4000); C, S = np.cos(A), np.sin(A); K = (np.abs(C) ** 7 + np.abs(S) ** 7) ** (-1 / 7); s_ = np.r_[0, np.cumsum(np.hypot(np.diff(.576 * K * C), np.diff(.320 * K * S)))]; s_ /= s_[-1]    # (even steps round its waist: a dolphin is as long at the corner as in the middle)
    def P(U, V): a = np.interp(U, s_, A); c, s = np.cos(a), np.sin(a); n = 7; k = (np.abs(c) ** n + np.abs(s) ** n) ** (-1 / n); w = 1 - .30 * np.sin(np.clip(V, 0, 1) * PI) ** .85; y = .085 + V * .620; return np.stack([.720 * (1 - (1 - w) * .72) * k * c, y, .430 * w * k * s], -1), np.stack([U * 1.8, V * .62], -1)
    b.pele('m-pe', P, 20, 7, 360, 140, ref=(0, .4, 0), peso=1.35, us=np.interp(-np.radians([180, 160, 146, 141, 138, 135, 132, 129, 124, 108, 90, 72, 56, 51, 48, 45, 42, 39, 34, 20, 0]), -A, s_)); b.monta('mesa-mapa', ('m-tampo', M(0, .8125), vira(M(0, .8125))), ('m-sob', M(0, .778)), ('m-friso', *quatro(.740)), ('m-pe', M(), vira(M(), 2)), ('m-base', *quatro(.0425)), anc=dict(apoio1=(0, .85, 0, 1.70, 1.10)))


def escriba(b):
    """The scribe's: a slab of gypsum on two feet drawn in at the waist, let in it a basin where the dry tablets are softened, under it a shelf."""
    b.cx('e-tampo', 1.00, .060, .60, .008, 'xXYzZ', peso=.85); b.cx('e-sob', .99, .004, .59, .001, 'y', peso=.14); b.corte('e-pe', .54, .640, pe_c(.54, .640, .56), .050, 28, 5, 700, .003, peso=.8); b.cx('e-pe2', .110, .050, .58, .006, 'xXzZY', peso=.6); b.cx('e-aba', .74, .100, .040, .004, 'yzZ', peso=1.0); b.cx('e-prat', .76, .030, .36, .004, 'yYzZ', peso=.55); b.cx('e-regua', .46, .014, .022, .005, 'xXzZY', peso=.7)
    b.torno('e-bacia', ('p', .125, 0), ('p', .140, .030), ('r', .150, .045, .5, 3), ('r', .132, .046, .5, 3), ('c', .062, .010, -.25, 4), ('p', .001, .006), lados=28, peso=1.0)
    b.monta('mesa-escriba', ('e-tampo', M(0, .720)), ('e-sob', M(0, .693)), ('e-pe', M(.400, .050, 0, q90), M(-.400, .050, 0, q90)), ('e-pe2', M(.400, .025), M(-.400, .025)), ('e-aba', M(0, .640, .215), M(0, .640, -.215, PI)), ('e-prat', M(0, .215)), ('e-regua', M(-.17, .757, -.245)), ('e-bacia', M(.310, .750, -.080)), anc=dict(apoio1=(-.16, .75, .04, .56, .42), apoio2=(0, .23, 0, .68, .32)))


@functools.lru_cache(None)
def d_mar_pe(w=1.8, h=.62):
    """Round the foot: sand and foam below, the dolphins that go about the table two by two, then the bands of the sky."""
    def fn(T):
        P = Mao(T, .0030, .0020); mar(T, 0, .16, w, .45, AZUL, 6, .07); ondas(T, 0, w, .012, .17, 7, (OCRE, CREME)); risca(T, 0, .012, VERM, .002); [P.delfim(w * (i + .5) / 6, .300 + .014 * (-1) ** i, .118, (.14, -.10)[i % 2]) for i in range(6)]; risca(T, .445, .457, VERM, .002); risca(T, .457, .463, CREME, .002)
        L = w / 24; [rosa(T, (i + .5) * L, .500, .030, 8, CREME, VERM, .002) for i in range(24)]; risca(T, .463, .468, VERM, .001); ondas(T, 0, w, .535, .62, 12, (VERM, OCRE, CREME))
    return Des(w, h, fn, AZUL, 92, corte=.0012, em_x=True, ppm=min(PPM, 560))


@feito
def est_mesas(tam=TAM):
    r = assado('est_mesas', lambda: assa((gabinete, mapa, escriba), tam)); T = Tinta(r); X, Y, Z = T.X, T.Y, T.Z; N = T.N; ax, ay, az = (np.abs(N[..., i]) for i in range(3)); u_, v_ = T['u'], T['v']
    T.pau(('g-tampo', 'g-aba', 'g-trava'), (1, 0, 0), 'escuro'); T.pau(('g-perna',), (0, 1, 0), 'escuro'); T.pau(('g-trava2',), (0, 0, 1), 'escuro'); T.face('g-tampo', d_tampo(1.60, .80, .092), '+Y'); T.face('g-tampo', Des(1.6, .045, lambda q: [rosa(q, (i + .5) * 1.6 / 28, .0225, .0165, 6, CREME, VERM, .001) for i in range(28)], '#4a2a1c', 90, cobre=False), 'Z'); T.face('g-tampo', Des(.8, .045, lambda q: [rosa(q, (i + .5) * .8 / 14, .0225, .0165, 6, CREME, VERM, .001) for i in range(14)], '#4a2a1c', 90, cobre=False), 'X')
    T.face('g-aba', faixa(1.44, .085, 'corre', 15), 'Z'); T.face('g-aba', faixa(.64, .085, 'corre', 7), 'X'); m = T.i('g-perna'); T.tin(m * (np.abs(Y - .560) < .014), CREME, .45, .05); T.tin(m * (np.abs(Y - .560) < .007), VERM, .45, .05); T.tin(m * (np.abs(Y - .520) < .010), AZUL, .45, .05); C, q = perna_c(); T.tin(m * (az > .7) * (Y < .13) * T.risco(cKDTree(C[(q > .60) & (q < .93), :2]).query(np.stack([X, Y], -1), distance_upper_bound=.05)[0].clip(0, 1), .0016), CREME, .45, .05); T.tin(T.i('g-olho'), OCRE, .4, .04); T.tin(T.i('g-olho') * T.risco(np.hypot(X, Z) - .0138, .0012), VERM, .4, .04); T.tin(m * (Y > .12) * (Y < .50) * (np.abs(((Y - .12) / .076) % 1 - .5) < .070), CREME, .45, .06); T.tin(m * (Y > .12) * (Y < .50) * (np.abs(((Y - .12) / .076) % 1 - .5) < .026), VERM, .45, .06)
    m = T.i('g-disco'); R = np.hypot(X, Z); a = np.arctan2(X, Z); T.tin(m, VERM, .44, .05); T.tin(m * (R < .056) * (R > .026) * (np.abs(np.sin(a * 5)) > .30), CREME, .44, .05); T.tin(m * (R > .055) * (R < .062), PRETO, .44, .03); T.tin(m * (R < .026), OCRE, .4, .04)
    T.gesso(T.i('m-sob', 'm-tampo', 'm-pe', 'm-base', 'e-tampo', 'e-sob', 'e-pe', 'e-pe2')); T.face('m-tampo', Des(1.8, .075, lambda q: (risca(q, 0, .012, VERM, .002), risca(q, .063, .075, VERM, .002), corre(q, 0, 1.8, .013, .062, 25, AZUL, VERM, .0014, .0055)), GESSO, 91), 'Z'); T.face('m-tampo', Des(1.2, .075, lambda q: (risca(q, 0, .012, VERM, .002), risca(q, .063, .075, VERM, .002), corre(q, 0, 1.2, .013, .062, 17, AZUL, VERM, .0014, .0055)), GESSO, 91), 'X'); m = T.i('m-tampo') * (N[..., 1] > .6); q = np.maximum(np.abs(X) - .9, np.abs(Z) - .6); T.tin(m * (np.abs(q + .030) < .0045), VERM, .45, .1); T.tin(m * (np.abs(q + .044) < .0022), AZUL, .45, .1); T.pau('m-friso', (1, 0, 0)); T.face('m-friso', faixa(1.62, .070, 'viga', 20, OCRE), 'Z'); T.face('m-friso', faixa(1.02, .070, 'viga', 13, OCRE), 'X')
    T.papel(d_mar_pe(), u_, v_, T.i('m-pe'), .9, .310); T.tin(T.i('m-base') * (ay < .6) * (Y < -.012), VERM, .5, .12)
    m = T.i('e-tampo') * (ay < .5); T.tin(m * (np.abs(np.abs(Y) - .022) < .005), VERM, .5, .08); T.face('e-pe', Des(.54, .64, lambda q: (ondas(q, 0, .54, 0, .13, 2, (VERM, OCRE, CREME)), ondas(q, 0, .54, .51, .64, 2, (CREME, OCRE, VERM)), polvo(Mao(q, .0030, .0020), .27, .335, .130)), AZUL, 93, corte=.0012), 'Z', 0, .32); T.tin(T.i('e-pe') * (az < .93), VERM, .5, .1); T.face('e-aba', faixa(.74, .100, 'onda', 5), 'Z'); T.pau('e-prat', (1, 0, 0)); T.tin(T.i('e-prat') * (ay < .5), OCRE, .46, .08); T.tin(T.i('e-regua'), VERM, .46, .08)
    m = T.i('e-bacia'); R = np.hypot(X, Z); T.tin(m, '#b9764c', .62, .06, '#8a4e31'); T.tin(m * (R > .127) * (Y > .024), VERM, .5, .08); T.tin(m * (R > .122) * (Y < .018) * (Y > .008), CREME, .5, .08); T.tin(m * (R < .110) * (Y < .034), '#7d5038', .60, 0); T.fecha(.50); entrega('est_mesas', r, T)


# ------------------------------ the niches of the treasure, the great jar, the strong door, the small things ------------------------------
def tesouro(b):
    """The treasure's: nine deep niches in the plaster, their lintels painted, the beam ends over them."""
    b.cx('t-base', 1.60, .090, .50, .006, 'xXzZY', peso=.55); b.cx('t-muro', .100, 1.62, .42, .004, 'xXZ', peso=.62); b.cx('t-lado', .100, 1.62, .42, .004, 'xXZ', peso=.72); b.cx('t-fundo', 1.50, 1.62, .016, .002, 'zZ', peso=.60); b.cx('t-piso', 1.414, .030, .450, .004, 'yYZ', peso=.45); b.cx('t-lintel', 1.41, .095, .050, .004, 'yYzZ', peso=1.05); b.cx('t-viga', 1.60, .105, .48, .005, 'xXyzZ', peso=.85); b.cx('t-capa', 1.56, .085, .46, .012, 'xXzZY', peso=.7)
    y = [.090, .660, 1.200]; h = [.445, .415, .385]; xs = (-.750, -.255, .255, .750); bx = (-.5025, 0, .5025); w = (.395, .410, .395)
    b.monta('estante-tesouro', ('t-base', M(0, .045)), ('t-lado', M(-.750, .900, .0), vira(M(.750, .900, 0))), ('t-muro', M(-.255, .900, .0), M(.255, .900, 0)), ('t-fundo', M(0, .900, -.186)), ('t-piso', M(0, y[1] - .015, .015), M(0, y[2] - .015, .015)), ('t-lintel', *[M(0, y[i] + h[i] + .0475 + .015, .212) for i in range(3)]), ('t-viga', M(0, 1.7625)), ('t-capa', M(0, 1.8575)), anc={'nicho%d' % (3 * j + i + 1): (bx[i], y[j], .0035, w[i], h[j], .363) for j in range(3) for i in range(3)})


def d_pilastra(w, h):
    """The front of a pier: the running spiral that climbs, between two red lines."""
    def fn(T):
        n = round(h / .115); L = h / n; r = w * .29; x = w / 2
        for i in range(-1, n + 1): cy = (i + .5) * L; a, c = mo.espiral(x, cy, r, r * .30, 0, -1.4, 40), mo.espiral(x, cy + L, r, r * .30, PI, -1.4, 40); s = mo.bez((x + r, cy), (x + r, cy + L * .55), (x - r, cy + L * .45), (x - r, cy + L), 16); T.forma(mo.fita(np.vstack([a[::-1], s[1:-1], c]), r * .24), AZUL, .001, .0012, .004, linha=(.0014, RISCO), tom=0); T.forma(bola(x, cy, r * .22, n=14), VERM, .0018, .001, .003, tom=0)
        R_(T, 0, 0, .010, h, VERM, .003); R_(T, w - .010, 0, w, h, VERM, .003)
    return Des(w, h, fn, GESSO, 95, corte=.0008, ppm=min(PPM, 640))


@functools.lru_cache(None)
def d_jarro():
    """Round the jar: waves at its foot and at its neck, the medallions, the spiral between them."""
    return Des(1.8, 1.5, lambda q: (ondas(q, 0, 1.8, .02, .16, 12, (VERM, '#c58a5e')), [mancha_onda(q, y, 1.8) for y in (.30, 1.36)], [rosa(q, 1.8 * (i + (.25, .5)[j]) / 8, y, .070, 8, CREME, VERM, .006) for j, y in enumerate((.58, 1.125)) for i in range(8)], corre(q, 0, 1.8, .790, .930, 13, CREME, VERM, .004)), '#c07f55', 96, corte=.0014, em_x=True, ppm=min(PPM, 560))


def pithos(b):
    """The great jar, as high as a man's shoulder: bands like ropes about it, medallions between them, handles in two rows, a lid of clay tied down with a cord."""
    H = 1.50; ys = (.19, .44, .72, 1.00, 1.25); D = d_jarro()
    def rel(U, V, an, y): d = sum(np.exp(-((y - q) / .017) ** 2) * (.011 + .003 * np.sin(an * 60 + (y - q) * 260)) for q in ys); return d + D.le(D.z, (an / TAU % 1) * 1.8 - .9, y - .75) * (y < 1.44)
    b.ventre('j-corpo', [(.130, 0), (.158, .12), (.215, .36), (.258, .66), (.270, .90), (.252, 1.16), (.212, 1.34), (.192, 1.415)], (('r', .220, 1.445, .30, 2), ('p', .222, 1.50), ('p', .180, 1.50)), 9, 26, 720, rel, g=.03, peso=.72); b.torno('j-tampa', ('p', .226, 0), ('p', .228, .020), ('r', .206, .034, .5, 3), ('p', .196, .034), ('d', .066, 3), lados=26, peso=.7); b.torno('j-pega', ('p', .040, 0), ('p', .031, .014), ('r', .050, .036, .5, 3), ('d', .056, 3), lados=18, peso=.8)
    a = np.linspace(0, PI, 40); C = np.stack([0 * a, .068 * np.cos(a), .062 * np.sin(a)], 1); b.add('j-asa', f.varre(f.redonda(18, .016), C, None, (1, 0, 0), relevo=lambda U, V: .0015 * np.sin(U * 300)), f.fecha_normais(f.varre(f.redonda(7, .0168), C[np.linspace(0, 39, 10).astype(int)], None, (1, 0, 0), emenda=True), 80), peso=.7); anel = lambda k: np.stack([np.sin(np.arange(k) * TAU / k) * .231, 0 * np.arange(k), np.cos(np.arange(k) * TAU / k) * .231], 1); b.add('j-corda', f.varre(f.redonda(24, .0092), anel(690), None, (0, 1, 0), fecha=True, relevo=lambda U, V: .0030 * (np.abs(np.cos(1.5 * U / .0092 + V / .231 * 34.5)) - .7)), f.fecha_normais(f.varre(f.redonda(6, .0097), anel(30), None, (0, 1, 0), fecha=True, emenda=True), 80), g=.008, peso=1.0)
    g = [(TAU * (i + .5) / 4) for i in range(4)]; rr = lambda y: np.interp(y, [.33, 1.12], [.208, .256]); b.monta('pithos', ('j-corpo', M(0, 0, 0, PI)), ('j-tampa', M(0, 1.498)), ('j-pega', M(0, 1.498 + .058)), ('j-corda', M(0, 1.478)), ('j-asa', *[M(math.sin(q) * (rr(y) - .012), y, math.cos(q) * (rr(y) - .012), q, i_) for y, i_ in ((1.12, -.12), (.33, .16)) for q in g]))


def mancha_onda(T, y, w): x = np.linspace(0, w, 400); [T.linha(np.stack([x, y + d + .012 * np.sin(x / w * TAU * 14)], 1), e, c) for d, e, c in ((0, .014, CREME), (.022, .005, VERM), (-.022, .005, VERM))]


def porta(b):
    """The strong door of the treasury, one face of it: red planks in a frame of cypress, four straps of bronze with their studs, a great rosette of bronze, and the cord wound from the post to the leaf under its seal of clay."""
    W, H = .90, 2.60; b.cx('p-tabuas', W, H, .018, .002, 'Z', peso=.9); b.cx('p-mont', .080, H, .030, .004, 'xXZ', peso=.62); b.cx('p-trav', W - .16, .110, .030, .004, 'yYZ', peso=.7); b.cx('p-cinta', W, .100, .010, .003, 'yYZxX', peso=1.0); b.torno('p-cravo', ('p', .025, 0), ('p', .025, .003), ('d', .022, 2), lados=10, peso=1.0)
    def rel(U, V, an, y): return 0 * U
    n = 12; R = .215; g = f.grade; r_, a_ = np.linspace(0, R, 260), np.linspace(0, TAU, 721); Rr, An = np.meshgrid(r_, a_, indexing='ij'); q = np.abs(((An / TAU * n) % 1) - .5) * 2; pet = np.clip(1 - (np.abs(Rr - .118) / .066) ** 2, 0, 1) ** .5 * np.clip(1 - q ** 2 * 1.15, 0, 1) ** .5; z = .010 + .016 * pet + .012 * np.exp(-((Rr - .200) / .008) ** 2) + .020 * np.sqrt(np.clip(1 - (Rr / .046) ** 2, 0, 1)) - .010 * passo(.208, .215, Rr); alta = g(np.stack([np.sin(An) * Rr, np.cos(An) * Rr, z], -1), vira=False, uv=np.stack([Rr, An], -1)); alta = alta if alta.normais()[:, 2].mean() > 0 else g(np.stack([np.sin(An) * Rr, np.cos(An) * Rr, z], -1), vira=True, uv=np.stack([Rr, An], -1))
    rl, al = np.array([0, .030, .048, .118, .185, .202, .216]), np.linspace(0, TAU, 37); zl = np.array([.031, .024, .012, .022, .012, .022, .002]); Rl, Al = np.meshgrid(rl, al, indexing='ij'); lv = g(np.stack([np.sin(Al) * Rl, np.cos(Al) * Rl, np.broadcast_to(zl[:, None], Rl.shape)], -1), uv=np.stack([np.sin(Al) * Rl, np.cos(Al) * Rl], -1)); lv = lv if lv.normais()[:, 2].mean() > 0 else f.Malha(lv.V, lv.F[:, ::-1], uv=lv.uv); b.add('p-rosa', alta, f.fecha_normais(f.limpa(lv), 80), g=.02, peso=1.2); rl, al = rl[[0, 3, 6]], al[::2]; Rl, Al = np.meshgrid(rl, al, indexing='ij'); q = np.stack([np.sin(Al) * Rl, np.cos(Al) * Rl], -1); m = f.limpa(g(np.concatenate([q, np.broadcast_to(zl[[0, 3, 6]][:, None], Rl.shape)[..., None]], -1), uv=q)); m = m if m.normais()[:, 2].mean() > 0 else f.Malha(m.V, m.F[:, ::-1], uv=m.uv); b.p['p-rosa'].de_longe(m)
    b.torno('p-botao', ('p', .020, 0), ('p', .018, .018), ('r', .034, .036, .5, 3), ('d', .052, 3), lados=12, peso=.8); a = np.linspace(0, TAU * 3, 200); cordao(b, 'p-corda', np.stack([.125 * np.cos(a), .030 * np.sin(a) * (1 + .15 * np.sin(a * .5)), .004 * np.sin(a * 1.5)], 1), .0060, .9); b.torno('p-selo', ('p', .036, 0), ('p', .040, .010), ('r', .030, .024, .5, 3), ('p', .027, .021), ('d', .0226, 1), lados=18, peso=1.3); xs = np.linspace(.080, .820, 6)
    b.monta('folha-tesouro', ('p-tabuas', M(W / 2, H / 2, .009)), ('p-mont', M(.040, H / 2, .015), M(W - .040, H / 2, .015)), ('p-trav', M(W / 2, .055, .015), M(W / 2, H - .055, .015)), ('p-cinta', *[M(W / 2, y, .034) for y in (.27, .95, 1.33, 2.33)]), ('p-cravo', *[M(x, y, .038, 0, q90) for y in (.27, .95, 1.33, 2.33) for x in xs]), ('p-rosa', M(W / 2, 1.83, .018)), ('p-botao', M(.600, 1.14, .017, 0, q90), M(.850, 1.14, .029, 0, q90)), ('p-corda', M(.725, 1.14, .052)), ('p-selo', M(.725, 1.14, .048, 0, q90)), anc=dict(argola=(.725, 1.10, .06)))


def d_folha(w, h):
    """The planks: red, the sea and an octopus in the low panel, the rosettes of the corners in the high one."""
    def fn(T):
        P = Mao(T, .0040, .0025); x0, x1 = .080, w - .080; orla_ = lambda a, c, cor: (R_(T, x0, a, x1, c, cor, .0), [R_(T, *q, OCRE, .003) for q in ((x0 + .014, a + .014, x1 - .014, a + .020), (x0 + .014, c - .020, x1 - .014, c - .014), (x0 + .014, a + .014, x0 + .020, c - .014), (x1 - .020, a + .014, x1 - .014, c - .014))])
        mar(T, x0, .32, x1, .90, AZUL, 6, .07); ondas(T, x0, x1, .32, .42, 3, (OCRE, CREME)); polvo(P, w / 2, .665, .30); orla_(1.38, 2.28, mix(VERM, PRETO, .12)); [rosa(T, x, y, .062, 8, CREME, AZUL, .003) for x in (x0 + .085, x1 - .085) for y in (1.47, 2.19)]; [T.forma(bola(w / 2 + math.cos(a) * .262, 1.83 + math.sin(a) * .262, .011, n=14), CREME, .002, .001, .003, tom=0) for a in np.arange(28) * TAU / 28]; T.linha(np.stack([w / 2 + np.cos(np.linspace(0, TAU, 90)) * .242, 1.83 + np.sin(np.linspace(0, TAU, 90)) * .242], 1), .012, AZUL)
        for x in np.linspace(x0, x1, 6)[1:-1]: T.linha([(x, 0), (x, h)], .0028, '#1a0d08', 1.)
    return Des(w, h, fn, VERM, 97, corte=.0016, ppm=min(PPM, 620))


def gravado(T):
    """The bird cut in the seal's stone, of the stone's own colour: the cut is sunk, pale and dull, the rest dark and polished."""
    P = Mao(T, -.0009, .0004); P.linha = '#4f1c12'; tom = lambda k: mix('#8a3a2c', '#ecc4b0', k); P.troca = {AZUL2: tom(.34), MARE: tom(.62), VERM: tom(.30), OCRE: tom(.75), VERDE: tom(.5), '#6a4a2c': tom(.45), '#8a4a2a': tom(.5), '#c98a3c': tom(.75), BRANCO: tom(.95), PRETO: '#4f1c12'}; ave(P, .023, .021, .0165, False, tom(.5), tom(.8))


def miudos(b):
    """An ingot of copper cast like a hide; a sealstone on its cord, a bird cut in it."""
    hide = lambda c, p: c.drawPath(mo.via(mo.curva([(.030, .012), (.075, .036), (.215, .046), (.355, .036), (.400, .012), (.424, .036), (.396, .080), (.388, .140), (.396, .200), (.424, .244), (.400, .268), (.355, .244), (.215, .234), (.075, .244), (.030, .268), (.006, .244), (.034, .200), (.042, .140), (.034, .080), (.006, .036)], 7, True), True), p); b.corte('l-pele', .43, .28, hide, .036, 44, 7, 800, .004, peso=1.1); b.monta('lingote', ('l-pele', M(0, .022, .14, 0, -q90)))
    b.torno('l-selo', ('p', .001, 0), ('r', .021, .0075, .5, 3), ('p', .021, .0085), ('d', .0165, 4), lados=22, h=.0005, peso=8)
    a = np.linspace(.06, TAU - .06, 160); cordao(b, 'l-cordao', np.stack([.016 + .046 * (1 - np.cos(a)) * .9 + .004 * np.sin(a * 3), .0040 + .0040 * np.exp(-(np.minimum(a, TAU - a) / .5) ** 2) + 0 * a, .036 * np.sin(a) * (1 + .2 * np.sin(a * 2))], 1), .0026, 1.0); b.torno('l-conta', ('p', .001, 0), ('r', .0062, .005, .5, 2), ('d', .010, 2), lados=8, peso=1.4)
    b.monta('sinete', ('l-selo', M(0, .0068)), ('l-cordao', M()), ('l-conta', M(.094, .0005, .016), M(.100, .0005, -.006)))


@feito
def est_porta(tam=TAM):
    r = assado('est_porta', lambda: assa((porta, miudos), tam)); T = Tinta(r); X, Y, Z = T.X, T.Y, T.Z; N = T.N; BZ = lambda V: t.bronze(V, (.74, .46, .20), .34, quanto=.22)
    T.pau(('p-tabuas', 'p-mont'), (0, 1, 0)); T.pau('p-trav', (1, 0, 0)); T.face('p-tabuas', d_folha(.90, 2.60), '+Z'); T.face('p-trav', faixa(.74, .110, 'corre', 6), '+Z'); m = T.i('p-mont') * (N[..., 2] > .5); T.tin(m * (np.abs(np.abs(X) - .030) < .004), OCRE, .46, .08)
    T.so(T.i('p-cinta', 'p-cravo', 'p-rosa'), BZ); m = T.i('p-cinta') * (N[..., 2] > .5); fio = lambda d, e, z: z * np.clip(1 - (d / e) ** 2, 0, 1); T.alt = T.alt + m * (fio(np.abs(Y) - .040, .0060, .0020) + fio((Y - .012 * np.sin(X * 70)) / np.hypot(1, .84 * np.cos(X * 70)), .0056, .0020)); T.tin(T.i('p-botao'), PRETO, .32, .04, OCRE); T.corda('p-corda', '#cfa964'); m = T.i('p-selo'); T.tin(m, '#a5633f', .7, .05); R = np.hypot(X, Z); a = np.arctan2(X, Z); T.poe((t.lin('#8a4e31')[None, None], .75, 0., -.0014), m * (N[..., 1] > .6) * (R < .023) * ((np.abs(np.sin(a * 4)) * .017 + .004 > R) | (np.abs(R - .0205) < .0012)))
    # the small things
    T.so(T.i('l-pele'), lambda V: t.bronze(V, (.72, .36, .18), .42, quanto=.35)); T.tin(T.i('l-selo'), '#8a3a2c', .22, 0); T.face('l-selo', Des(.044, .044, gravado, '#8a3a2c', 98, corte=.0008, ppm=3200), '+Y'); T.rug = np.where(T.i('l-selo') > .5, .22 + .34 * passo(.10, .16, T.cor @ np.float32([.2126, .7152, .0722])), T.rug); T.corda('l-cordao', VERM); T.tin(T.i('l-conta'), AZUL, .3, 0)
    T.fecha(.55); entrega('est_porta', r, T)


def d_vaga():
    """The back of the nine niches: the deep blue, and along the top of each row, over whatever is set down, two lines of the sea."""
    def fn(q):
        x = np.linspace(-.02, 1.52, 220)
        for y, h in ((.090, .445), (.660, .415), (1.200, .385)):
            c = y + h - .090 - .062; [q.linha(np.stack([x, c + d + .011 * np.sin(x * TAU / .13)], 1), w, k) for d, w, k in ((0, .017, CREME), (-.026, .008, MARE))]
    return Des(1.50, 1.62, fn, AZUL2, 96, ppm=min(PPM, 560))


@feito
def est_boi(tam=512):
    """The treasure's keeper, on the wall over the chests: a bull's head of black hide dappled with cream, a rosette on its brow, its horns thick and
    painted with burnished ochre (the colour of gold: no gold is spent). It is the porch's bull (classico_fora.py) in another coat, on its own small picture."""
    import classico_fora as cf
    from relevo import Folha, hexa, lin
    s, e, x, y = .93, .52, .465, .385; F = Folha(s, s, tam / s, 2, em_x=False, W=tam, H=tam, seed=61); F.c[:] = lin(hexa('#1d1715')); cf.cabeca_boi(F, x, y, e, cores=dict(pelo='#1d1715', crina='#352a26', focinho='#a9705c', chifre='#d39a2e', astro=CREME), grosso=1.62)
    man = [[(-.255, .33), (-.17, .375), (-.075, .345), (-.095, .285), (-.165, .235), (-.250, .245)], [(.020, .125), (.075, .165), (.110, .080), (.095, -.020), (.140, -.110), (.075, -.200), (.030, -.120), (.045, -.010)], [(-.180, -.130), (-.115, -.090), (-.060, -.180), (-.085, -.290), (-.140, -.330), (-.165, -.240)], [(.045, -.300), (.110, -.280), (.150, -.350), (.115, -.415), (.050, -.390)], [(.420, .115), (.500, .165), (.560, .120), (.500, .092)], [(-.300, .180), (-.380, .235), (-.440, .190), (-.360, .130)]]
    m = F.mascara(lambda c, p: (c.save(), c.translate(x, y), c.scale(e, e), [c.drawPath(cf.via(cf.curva(q, 10, True), True), p) for q in man], c.restore())); cf.tinta_(F, m * (F.z > .0015), CREME, .97, gasto=.08)
    m = F.mascara(lambda c, p: (c.save(), c.translate(x, y), c.scale(e, e), [c.drawPath(cf.fita(np.array(cf.curva([(k * .300, .262), (k * .322, .338), (k * .310, .410)], 8)), .026), p) for k in (1, -1)], c.restore())); cf.tinta_(F, m * (F.z > .0015), VERM, .95, gasto=.05)  # (a red band where each horn leaves the head)
    m = (F.z > .0015).astype(np.float32); cf.acaba(F, .35, .25, 0); uv = (.6 / tam, .6 / tam, 1 - .6 / tam, 1 - .6 / tam); k = dict(frente=.024, atras=.010, r=.008, borda=.022); L = [visto_de_frente(cf.recorte(F, m, uv, voxel=v, tri=n, **k)) for v, n in ((.0075, 2300), (.013, 560))]
    guarda('est_boi', {'est_boi': dict(t=cf.mapas(F, .008))}, {'cabeca-boi-malhado': dict(lods=L, anc=None)})


def visto_de_frente(q):
    """What hangs flat on a wall, without the faces that look at the wall."""
    V, N, U, T = q; n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); T = T[(n[:, 2] > -.35) | (V[T][:, :, 2].min(1) > .004)]; k = np.unique(T); m = np.zeros(len(V), int); m[k] = np.arange(len(k)); return V[k], N[k], U[k], m[T]


@feito
def est_tesouro(tam=TAM):
    r = assado('est_tesouro', lambda: assa((tesouro, pithos), tam)); T = Tinta(r); X, Y, Z = T.X, T.Y, T.Z; N = T.N; ax, ay, az = (np.abs(N[..., i]) for i in range(3))
    # the niches
    T.cal(T.i('t-muro', 't-lado', 't-fundo', 't-piso', 't-capa')); T.gesso(T.i('t-base')); [T.tin(T.i(n) * m, AZUL2, .60, .10, '#4d7f98') for n, m in (('t-fundo', N[..., 2] > .6), ('t-muro', ax > .6), ('t-lado', N[..., 0] > .6))]; T.face('t-fundo', d_vaga(), '+Z'); D = d_pilastra(.100, 1.62); T.face(('t-muro', 't-lado'), D, '+Z'); D = Des(.42, 1.62, lambda q: (ondas(q, 0, .42, 0, .30, 2, (VERM, OCRE, CREME, AZUL)), cp.papiro(Mao(q, .0016), .21, .29, .95, 3, 8), cp.andorinha(Mao(q, .0016), .20, 1.42, .11, .2), orla(q, 0, .014, VERM, CREME, .005)), '#f1e4c6', 94, ppm=min(PPM, 560)); T.face('t-lado', D, '-X'); T.face('t-lintel', faixa(1.41, .095, 'meia', 9, CREME), 'Z'); T.tin(T.i('t-lintel') * (ay > .6), VERM, .5, .1)
    T.pau('t-viga', (1, 0, 0)); T.face('t-viga', faixa(1.60, .105, 'viga', 15, AZUL2), 'Z'); T.face('t-viga', faixa(.48, .105, 'viga', 4, AZUL2), 'X'); m = T.i('t-capa') * (ay < .6); T.tin(m * (Y < .020), VERM, .5, .1); T.tin(m * (np.abs(Y - .012) < .006), CREME, .5, .08); T.tin(T.i('t-base') * (ay < .6) * (Y < -.005), VERM, .5, .12)
    # the jar
    m = T.i('j-corpo'); D = d_jarro(); T.tin(T.i('j-corpo', 'j-asa', 'j-tampa', 'j-pega'), '#c07f55', .66, .08, '#e0b48c'); an = np.arctan2(X, Z); T.papel(D, (an / TAU % 1) * 1.8, Y, m * (Y < 1.44), .9, .75, 0)
    for q in (.19, .44, .72, 1.00, 1.25): T.tin(m * (np.abs(Y - q) < .022), '#a5633f', .7, .08, '#e0b48c'); T.tin(m * (np.abs(Y - q) < .012) * (np.sin(an * 60 + (Y - q) * 260) > .2), CREME, .6, .1, '#c07f55')
    T.tin(m * (Y > 1.44), VERM, .55, .1); m = T.i('j-tampa'); R = np.hypot(X, Z); T.tin(m * (R > .19), VERM, .55, .1); T.tin(m * T.risco(R - .150, .010), CREME, .55, .1); T.tin(m * T.risco(R - .128, .004), VERM, .55, .1); T.tin(m * T.risco(R - .080 - .010 * np.sin(np.arctan2(X, Z) * 10), .007), CREME, .55, .1); T.tin(T.i('j-pega'), VERM, .5, .08, '#7a3524'); T.tin(T.i('j-pega') * T.risco(Y - .036, .006), CREME, .5, .08); T.tin(T.i('j-asa') * (np.sin(np.arctan2(Y, Z) * 16) > .3), CREME, .6, .12, '#c07f55'); T.corda('j-corda', '#c39a5c')
    T.fecha(.55); entrega('est_tesouro', r, T)


if __name__ == '__main__': A.main()
