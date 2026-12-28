# classico_estado: the furniture of the state and of the chamber of the first cities' palace that is lived in — the archive of the clay
# tablets between its red columns, the coffer on whose lid an octopus sleeps, the tables, the niches of the treasure, the great jar, the
# ruler's bed, the shrine of the horns, the strong door; what the family has in its rooms; and the small things (the group «corte» of
# the pack, its third file).
#   VENV/bin/python arte/nobre/povos/classico_estado.py est_arquivo [est_cofre est_mesas est_camara est_familia est_porta] [ver] [tinta]   sculpts, bakes, paints (kept in NOBRE_RASCUNHO)
#   VENV/bin/python arte/nobre/povos/classico_estado.py pacote      writes js/nobre-classico-corte-3.js
# TAM=512 a quick bake. All of it is made empty: what stands on it, or in it, is the world's to say (the anchors tell where: apoio, a flat
# place [x, y, z, w, d]; nicho, a hole [x, y of its floor, z, w, h, d]; gancho, a peg). The bench — the pieces, the bake, the far level,
# the drawing laid on a face — is asteca_estado's; the hand is this people's own: the running spiral, the half rosette, bands that wave,
# the garden and the sea painted by the hand of the hall's frescoes (classico_plano), and the red column that is thinner at its foot.
import math, os, sys, functools
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.dirname(AQUI)]
import forma as f, tinta as t, tela as tl, classico_plano as cp, asteca_estado as ae
from atelie import Atelie
from forma import TAU, passo, v3, u
from tela import bola, mix, caixa
from asteca_estado import Banca, assa, niveis, Des, M, vira, cantos, quatro, R_, T_, C_, E_, por_pele, travesseiro, colcha, ruido_, TAM, PPM, PI, q90
from cores import CLASSICO as K
mo = tl.mo; VERM, CREME, AZUL, OCRE, PRETO, GESSO, ROSA, VERDE, CINZA = (K[k] for k in ('vermelho', 'creme', 'azul', 'ocre', 'preto', 'gesso', 'rosa', 'verde', 'cinza')); AZUL2, MARE, BRANCO, RISCO = '#1f4b66', '#7fb0c4', '#f4ecd9', '#2a211c'
A = Atelie('classico', herois=('est_arquivo',), grupo='corte', sufixo='-3', Q=dict(a=46, n=40, o=42), Q0=dict(a=22, n=15, o=20)); feito, assado, guarda = A.feito, A.assado, A.guarda


def entrega(set_, r, T): tex = T.fim(ao=.92); guarda(set_, {set_: dict(t=tex)}, {k: dict(lods=niveis(v), anc={a: [round(float(x), 4) for x in c] for a, c in (r[3][k] or {}).items()} or None) for k, v in r[0].items()})


class Tinta(ae.Tinta):
    """The painter's table with this people's cypress, its gypsum, its wool."""
    def pau(self, n, eixo=(0, 1, 0), tom='cipreste', so=1.0): n = (n,) if isinstance(n, str) else n; cl, es, ru = dict(cipreste=('#a8713f', '#5c3217', .46), escuro=('#5d3322', '#2a150c', .42), claro=('#c79a62', '#875a30', .50))[tom]; self.so(self.i(*n) * so, lambda V: t.madeira(V, eixo, cl, es, rug=ru))
    def gesso(self, m, base='#eadfca'):
        """Gypsum: milk with broad bands of honey and thin grey threads."""
        self.so(m, lambda V: t.marmore(V, base, '#a98f72', .30, .55, .40, .7, 4, .035))
    def cal(self, m, c=GESSO, g=.12): self.tin(m, c, .62, g, '#b98a62')
    def la(self, m, x, y, w=.0042, forca=.10):
        """The loom over what is painted: each thread over and under, and the nap of the wool."""
        q = np.sin(x * TAU / w) * np.sin(y * TAU / w); n = t.ruido(self.P, .05, 6, 4); k = 1 + (forca * q + (n - .5) * .22) * m; self.cor = self.cor * k[..., None]; self.rug = self.rug * (1 - m) + .90 * m; self.alt = self.alt + q * .0004 * m
    def coluna(self, n, h, r):
        """The red column of the hall made small: its black cushion, the ring of blue under it, the pale foot."""
        m = self.i(*((n,) if isinstance(n, str) else n)); y = self.Y; self.tin(m, VERM, .44, .06, '#5a2a22'); a = np.arctan2(self.X, self.Z); self.tin(m * (y > h - r * 1.25), PRETO, .36, .05, VERM); self.tin(m * (np.abs(y - (h - r * 1.55)) < r * .28), AZUL, .46, .04); self.tin(m * (np.abs(y - (h - r * 1.93)) < r * .10), CREME, .5, .03); self.tin(m * (y < r * .55), CREME, .5, .1)
        self.tin(m * (np.abs(((y - a / TAU * r * 5) / (r * 5)) % 1 - .5) < .07) * (y > r * .8) * (y < h - r * 2.2), OCRE, .46, .06)


# ------------------------------ the hand of the hall, on the carver's sheet ------------------------------
class Mao:
    """The doors of the fresco painter's sheet (classico_plano.Tela) over the one that paints and cuts at once: his lilies, swallows, dolphins drawn here as they are on the walls."""
    def __init__(s, T, z=.0012, red=.0007): s.T, s.F, s.L, s.z, s.red, s.linha, s.larg, s.fila = T, T.F, T.em(0, 0), z, red, RISCO, .0030, []
    def em(s, x=0, y=0, k=1, vira=False, g=0):
        class C:
            def __enter__(_): s.fila.append(s.L); s.L = s.L.em(float(x), float(y), float(k), float(g), bool(vira))
            def __exit__(_, *a): s.L = s.fila.pop()
        return C()
    def corte(s, p): return s.L.dentro(s.via(p))
    def via(s, p): return p if isinstance(p, tl.skia.Path) else mo.via(p, True)
    def f(s, p, cor, linha=True, larg=None, a=1.):
        p = s.via(p)
        if a < 1: s.L.mancha(p, cor, a)
        else: s.L.forma(p, cor, s.z, s.red, .006, linha=(larg or s.larg, s.linha if linha is True else linha) if linha else None, cava=.35, tom=0)
        return p
    def l(s, pts, w, cor=None, a=1.): s.L.linha(pts, w, cor or s.linha, pontas=(0, 0) if np.ndim(w) else (1, 1), alfa=a); return s
    def lava(s, p, cor, a=.5, r=.03): s.L.mancha(s.via(p), cor, a * .6); return s
    def d(s, x, y, r, cor, linha=None, larg=None): return s.f(bola(x, y, r, n=20), cor, linha, larg)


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
        l = f.torno_leve(C, lados, quina=quina); t_ = np.linspace(0, PI / 2, m + 1); an = np.linspace(0, TAU, lados + 1); Q = arco(t_); nn = np.stack([np.cos(t_) / R, np.sin(t_) / (y1 - y0)], 1); nn /= np.linalg.norm(nn, axis=1, keepdims=True); G = lambda q: np.stack([np.outer(np.sin(an), q[:, 0]), np.broadcast_to(q[:, 1], (len(an), len(q))), np.outer(np.cos(an), q[:, 0])], -1); g = f.grade(G(Q), uv=np.stack([np.outer(np.sin(an), Q[:, 0]) + R, np.outer(np.cos(an), Q[:, 0]) + R + l.uv[:, 1].max() + .01], -1)); g.N = G(nn).reshape(-1, 3); g = f.limpa(g)     # (the cap's picture is seen from above: rolled round its pole it made a star)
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
    def _grade(l, j, u, v):
        U, W = np.meshgrid(u, v, indexing='ij'); d, i = __import__('scipy.spatial', fromlist=['x']).cKDTree(l.uv[j]).query(np.stack([U, W], -1).reshape(-1, 2)); assert d.max() < 1e-5; i = j[i].reshape(U.shape); a, b, c_, e = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel(); F = np.concatenate([np.stack([a, b, c_], 1), np.stack([a, c_, e], 1)]); g = np.cross(l.V[F[:, 1]] - l.V[F[:, 0]], l.V[F[:, 2]] - l.V[F[:, 0]]); vira_ = (g * l.N[F].sum(1)).sum(1) < 0; F[vira_] = F[vira_][:, ::-1]; F = F[np.linalg.norm(g, axis=1) > 1e-10]; w, inv = np.unique(F, return_inverse=True); return f.Malha(l.V[w], inv.reshape(-1, 3), None, l.uv[w], l.N[w])
    def longe_pele(self, n, pu, pv):
        """A skin from afar: every pu-th line of its net and every pv-th."""
        l = self.p[n].leve; u, v = np.unique(l.uv[:, 0].round(6)), np.unique(l.uv[:, 1].round(6)); self.p[n].de_longe(self._grade(l, np.arange(len(l.V)), np.unique(np.r_[u[::pu], u[-1]]), np.unique(np.r_[v[::pv], v[-1]])))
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


def testa(w, h, alto=.0):
    """The outline of a head-board: a wave that rises at both ends and curls over a low middle."""
    x = np.linspace(0, 1, 60); y = h * (.70 + .30 * np.cos((x - .5) * TAU) ** 2 * (np.abs(x - .5) < .25) + .30 * np.sin(np.clip((np.abs(x - .5) - .25) / .25, 0, 1) * PI) ** 1.2 * .9); return lambda c, p: c.drawPath(mo.via(np.vstack([[(0, 0)], np.stack([x * w, y], 1), [(w, 0)]]), True), p)


CC = colcha(.655, -.50, .905, .500, .165, amp=.020, seed=3); CS = [colcha(.425, -.50, .925, .466, .140, .040, seed=5), colcha(.425, -.50, .925, .466, .140, .040, seed=8)]
def cama_casal(b):
    """The ruler's bed: four small red columns, the head-board that waves with its birds in the myrtle, the foot in three painted panels; the striped cover apart."""
    poste(b, 'b-poste', .550, .034, peso=.8, voltas=120); poste(b, 'b-poste2', .335, .034, peso=.7, voltas=120)
    b.corte('b-testa', 1.27, .40, testa(1.27, .40), .036, 40, 9, 700, .003, peso=.9); b.parte('b-barra', .052, .115, 1.82, 1, 2, r=.004, faces='xXyYZ', peso=.62); b.cx('b-pe', 1.27, .270, .036, .004, 'zZyY', peso=.95); b.cx('b-lastro', 1.24, .020, 1.80, .004, 'YyZz', peso=.30)
    b.cx('b-colchao', 1.275, .150, 1.79, .045, 'xXzZY', b=.030, passo_=.012, peso=.45, g=.02); por_pele(b, 'b-colcha', CC, g=.020, peso=.98); travesseiro(b, 'b-travesseiro', .54, .095, .34, peso=.8)
    b.monta('cama-casal', ('b-poste', M(.660, 0, -.925), M(-.660, 0, -.925)), ('b-poste2', M(.660, 0, .925), M(-.660, 0, .925)), ('b-testa', M(0, .145, -.935)), ('b-barra', *[q for s in (1, -1) for q in (M(s * .660, .265), vira(M(s * .660, .265), 2))]), ('b-pe', M(0, .185, .930)), ('b-lastro', M(0, .332)), anc=dict(apoio1=(0, .342, 0, 1.2, 1.7)))
    b.monta('cama-casal-roupa', ('b-colchao', M(0, .403)), ('b-colcha', M()), ('b-travesseiro', M(-.32, .500, -.70, .05, -.10), M(.33, .500, -.71, -.06, -.10)), anc=dict(apoio1=(0, .50, .2, 1.1, 1.0)))   # (the clothes apart: only where the people has cloth)


def camas(b):
    """The single bed: the same red columns, shorter, a rail of running spirals, the little head-board with its swallow; one bed, two covers."""
    poste(b, 'f-poste', .498, .030, 10, peso=.6, voltas=120); poste(b, 'f-poste2', .310, .030, 10, peso=.6, voltas=120); b.corte('f-testa', .78, .33, testa(.78, .33), .032, 30, 6, 700, .003, peso=.85); b.parte('f-barra', .046, .085, 1.84, 1, 2, r=.004, faces='xXyYZ', peso=.62); b.cx('f-pe', .78, .190, .032, .004, 'zZyY', peso=.85); b.cx('f-lastro', .78, .016, 1.80, .003, 'YyZz', peso=.28)
    b.cx('f-colchao', .83, .135, 1.79, .042, 'xXzZY', b=.028, passo_=.012, peso=.42, g=.02); por_pele(b, 'f-colcha', CS[0], g=.018, peso=.74); por_pele(b, 'f-colcha2', CS[1], g=.018, peso=.74); travesseiro(b, 'f-travesseiro', .56, .090, .32, peso=.75)
    b.monta('cama', ('f-poste', M(.415, 0, -.935), M(-.415, 0, -.935)), ('f-poste2', M(.415, 0, .935), M(-.415, 0, .935)), ('f-testa', M(0, .165, -.940)), ('f-barra', *[q for s in (1, -1) for q in (M(s * .418, .255), vira(M(s * .418, .255), 2))]), ('f-pe', M(0, .195, .940)), ('f-lastro', M(0, .300)), anc=dict(apoio1=(0, .308, 0, .70, 1.7)))
    for nome, c in (('cama-roupa', 'f-colcha'), ('cama-roupa-2', 'f-colcha2')): b.monta(nome, ('f-colchao', M(0, .378, .005)), (c, M()), ('f-travesseiro', M(0, .456, -.73, .03, -.10)), anc=dict(apoio1=(0, .466, .2, .70, 1.0)))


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
            with T.dentro(caixa(x0, T0, x1, h - T0)): ondas(T, x0, x1, T0 - H * .08, T0 + H * .24, 2, (OCRE, CREME)); cp.golfinho(P, (x0 + x1) / 2, h * .50, min(W * .40, H * .72), .06 * (1 if i < n / 2 else -1), i >= n / 2 if n > 1 else False)
        for i in range(n + 1): R_(T, i * L, 0, i * L + T0, h, VERM, .007); [rosa(T, i * L + T0 / 2, y, T0 * .42, 6, z=.008) for y in (h * .25, h * .5, h * .75)]
        risca(T, 0, T0, VERM, .007); risca(T, h - T0, h, VERM, .007)
    return Des(w, h, fn, VERM, 33, corte=.0010)


def d_manta(w, L, jeito):
    """A woven cover: broad stripes across it, blue and red, thin ones of cream and ochre; on the blue the spiral runs, on the red the rosettes; a knotted fringe at its foot and its sides."""
    def fn(T):
        y = L; i = 0; r = np.random.default_rng(jeito + 3)
        if jeito == 0: seq = [(AZUL, .150, 'corre'), (CREME, .016, ''), (VERM, .024, ''), (OCRE, .012, ''), (VERM, .130, 'rosa'), (OCRE, .012, ''), (VERM, .024, ''), (CREME, .016, '')]
        elif jeito == 1: seq = [(OCRE, .115, 'liso'), (VERM, .020, ''), (CREME, .014, ''), (AZUL, .080, 'dente'), (CREME, .014, ''), (VERM, .020, '')]
        else: seq = [(CREME, .150, 'corre2'), (AZUL, .022, ''), (OCRE, .010, ''), (VERM, .070, 'liso'), (OCRE, .010, ''), (AZUL, .022, '')]
        while y > 0:
            c, h, m = seq[i % len(seq)]; i += 1; y0 = y - h; risca(T, y0, y, c, .0)
            if m == 'corre': corre(T, 0, w, y0 + .012, y - .012, round(w / .142), CREME, VERM, .0004)
            if m == 'corre2': corre(T, 0, w, y0 + .014, y - .014, round(w / .138), AZUL, OCRE, .0004)
            if m == 'rosa': n = round(w / .150); [rosa(T, w * (k + .5) / n, y0 + h / 2, .050, 8, CREME, AZUL, .0004) for k in range(n)]
            if m == 'dente': n = round(w / .052); [T.forma([(w * k / n, y0), (w * (k + .5) / n, y0 + h * .46), (w * (k + 1) / n, y0)], CREME, .0004, .0004, .003, tom=0) for k in range(n)]; [T.forma([(w * k / n, y), (w * (k + .5) / n, y - h * .46), (w * (k + 1) / n, y)], VERM, .0004, .0004, .003, tom=0) for k in range(n)]
            if m == 'liso': [T.linha([(0, y0 + h * q), (w, y0 + h * q)], .0030, mix(c, PRETO, .22)) for q in (.22, .5, .78)]
            y = y0
        for a, b_ in (((0, 0), (w, .030)), ((0, 0), (.030, L)), ((w - .030, 0), (w, L))): R_(T, *a, *b_, mix(VERM, PRETO, .15), .0006)
        for x in np.arange(.004, w, .012): T.linha([(x, 0), (x + r.uniform(-.002, .002), .024)], .0055, CREME if int(x / .012) % 3 else OCRE)
        for q in np.arange(.004, L, .012): [T.linha([(X, q), (X + s * .022, q)], .0055, CREME if int(q / .012) % 3 else OCRE) for X, s in ((0, 1), (w, -1))]
    return Des(w, L, fn, VERM, 40 + jeito, corte=.0004, vario=.14, ppm=min(PPM, 640))


@feito
def est_camara(tam=TAM):
    r = assado('est_camara', lambda: assa((cama_casal, camas), tam)); T = Tinta(r); X, Y, Z = T.X, T.Y, T.Z; N = T.N; ax, az = np.abs(N[..., 0]), np.abs(N[..., 2])
    T.pau(('b-barra', 'f-barra'), (0, 0, 1)); T.pau(('b-testa', 'f-testa', 'b-pe', 'f-pe'), (1, 0, 0)); T.coluna('b-poste', .55, .034); T.coluna('b-poste2', .335, .034); T.coluna('f-poste', .498, .030); T.coluna('f-poste2', .31, .030)
    T.face('b-barra', faixa(1.82, .115, 'corre'), 'X'); T.face('f-barra', faixa(1.84, .085, 'onda'), 'X')
    for n, w, h, c in (('b-testa', 1.27, .40, True), ('f-testa', .78, .33, False)): D = d_testa(w, h, c); T.face(n, D, 'Z', 0, h / 2); T.tin(T.i(n) * (az < .55), VERM, .46)
    T.face('b-pe', d_paineis(1.27, .27, 3, 'g'), 'Z'); T.face('f-pe', d_paineis(.78, .19, 2, 'g'), 'Z'); T.tin(T.i('b-pe', 'f-pe', 'b-barra', 'f-barra') * (np.abs(N[..., 1]) > .6), VERM, .46)
    m = T.i('b-lastro', 'f-lastro'); T.esteira(m, X, Z, .030, '#c9a566', '#7d5a30')                                         # (the straps the mattress lies on)
    lad = lambda n: (np.where(ax > .6, Y, X), np.where(az > .6, Y, Z)); a, c = lad(0); T.pano(T.i('b-colchao', 'f-colchao'), a, c, '#e2d2b0', listras=lambda x, y: {mix(AZUL, CREME, .25): np.abs((x + 10) % .11 - .055) < .006}); T.pano(T.i('b-travesseiro', 'f-travesseiro'), X, Z, '#efe4cc', listras=lambda x, y: {VERM: np.abs(np.abs(x) - .185) < .013, AZUL: np.abs(np.abs(x) - .158) < .006, OCRE: np.abs(np.abs(x) - .210) < .006})
    for n, Q, j in (('b-colcha', CC, 0), ('f-colcha', CS[0], 1), ('f-colcha2', CS[1], 2)): _, _, _, S, L = Q; m = T.i(n); T.papel(d_manta(round(2 * S, 3), round(L, 3), j), T['u'], L / 2 - (T['v'] + .50), m); T.la(m, T['u'], T['v'])
    T.fecha(.55); entrega('est_camara', r, T)


# ------------------------------ what the family has in its rooms ------------------------------
def berco(b):
    """The cradle: a little boat on two rockers, its high stern over the child's head, the sea and its dolphins painted along it, a red rope for its gunwale."""
    ry_ = lambda s: .285 + .185 * np.maximum(-s, 0) ** 2.6 + .075 * np.maximum(s, 0) ** 2.6                              # (the line of its rim, s from the bow, 1, to the stern, −1)
    def casco(e):
        def P(U, V): a = (U - .5) * PI; c, s = np.cos(a), np.sin(a); n = 2.15; k = (np.abs(c) ** n + np.abs(s) ** n) ** (-1 / n); q = (np.clip(V, 0, 1) + .03) ** .42 / 1.03 ** .42; q = .30 + .70 * q; y = .085 + e * .6 + (ry_(s * k) - .085 - e * .6) * V; return np.stack([(.232 - e) * q * k * c, y, (.430 - e) * (q * .82 + .18 * V) * k * s], -1), np.stack([U * 1.1, V * .33], -1)
        return P
    b.pele('c-casco', casco(0), 14, 3, 300, 80, ref=(0, .3, 0), peso=1.25); b.pele('c-dentro', casco(.016), 11, 2, 140, 40, ref=(0, .3, 0), dentro=True, peso=.5); b.cx('c-fundo', .22, .016, .48, .003, 'Y', peso=.3)
    aro = lambda n: casco(.007)(np.linspace(0, 2, n + 1)[:-1][:, None], np.ones((n, 1)))[0][:, 0]; b.add('c-borda', f.varre(f.redonda(20, .0125), aro(260), None, (0, 1, 0), fecha=True, relevo=lambda U, V: .0020 * np.sin(U * 240 + V * 160)), f.fecha_normais(f.varre(f.redonda(5, .0130), aro(28), None, (0, 1, 0), fecha=True), 80), peso=.8)
    arco = lambda c, p: c.drawPath(mo.via(np.vstack([[(x, .062 * abs((x - .265) / .265) ** 2.2) for x in np.linspace(0, .53, 20)], mo.curva([(.53, .062), (.520, .098), (.470, .095), (.390, .088), (.330, .118), (.200, .118), (.140, .088), (.060, .095), (.010, .098), (0, .062)], 5)]), True), p); b.corte('c-balanco', .53, .125, arco, .036, 30, 4, 800, .003, peso=.8)
    larg = lambda z, V: .232 * (.30 + .70 * ((V + .03) / 1.03) ** .42) * np.clip(1 - (np.abs(z) / .430) ** 2.15, 0, 1) ** (1 / 2.15)
    def manta(U, V): x = U * 2 - 1; z = -.13 + V * .37; k = np.sqrt(np.clip(1 - np.abs(x) ** 2.6, 0, 1)); return np.stack([x * (larg(z, .50) - .034), .205 + .070 * k * (1 - .55 * V) + .004 * np.sin(z * 40 + x * 5), z], -1), np.stack([x * .24, z], -1)
    b.pele('c-manta', manta, 8, 5, 160, 160, peso=.8); b.cx('c-lencol', .23, .02, .50, .004, 'Y', peso=.25); travesseiro(b, 'c-travesseiro', .24, .070, .18, peso=.7)
    b.monta('berco', ('c-casco', M(), vira(M())), ('c-dentro', M(), vira(M())), ('c-borda', M()), ('c-fundo', M(0, .165)), ('c-balanco', M(0, 0, .22), M(0, 0, -.22))); b.monta('berco-roupa', ('c-manta', M()), ('c-lencol', M(0, .186)), ('c-travesseiro', M(0, .238, -.22, 0, -.14)))


def banco_cama(b):
    """A place of the sleeping bench, .7 wide: the plastered bench, its waves and half rosettes, the slab of gypsum. (Its neighbours stand against it: it is repeated, never stretched.)"""
    b.cx('n-corpo', .70, .375, .012, .002, 'Z', peso=1.0); b.cx('n-lado', .70, .375, .80, .002, 'xXz', peso=.25); b.cx('n-laje', .70, .040, .85, .004, 'xXzZY', peso=.6); b.cx('n-colchao', .64, .055, .76, .024, 'xXzZY', b=.016, passo_=.008, peso=.7, g=.014); travesseiro(b, 'n-travesseiro', .46, .085, .18, peso=.8)
    b.monta('banco-cama', ('n-corpo', M(0, .1875, .374)), ('n-lado', M(0, .1875, -.02)), ('n-laje', M(0, .395)), anc=dict(apoio1=(0, .415, 0, .62, .75))); b.monta('banco-cama-roupa', ('n-colchao', M(0, .4425, .01)), ('n-travesseiro', M(0, .490, -.27)), anc=dict(apoio1=(0, .47, .1, .5, .4)))


def pe_c(w, h, cinta=.62):
    """A board sawn for a foot: broad below and above, drawn in at the waist by two curves."""
    y = np.linspace(0, 1, 26); x = w / 2 * (1 - (1 - cinta) * np.sin(np.clip((y - .08) / .84, 0, 1) * PI) ** .8); return lambda c, p: c.drawPath(mo.via(np.vstack([np.stack([w / 2 + x, y * h], 1), np.stack([w / 2 - x, y * h], 1)[::-1]]), True), p)


def mesa_casa(b):
    """The family's table, its two benches with it: a border let in the board, feet drawn in at the waist."""
    b.cx('h-tampo', .57, .038, 1.10, .005, 'xXyYzZ', peso=.74); b.cx('h-aba', .46, .070, .98, .003, 'xXzZ', peso=.7); b.corte('h-pe', .46, .615, pe_c(.46, .615), .050, 26, 5, 700, .003, peso=.75); b.cx('h-pe2', .50, .045, .11, .005, 'xXzZY', peso=.6); b.cx('h-trava', .032, .06, .76, .004, 'xXY', peso=.5)
    b.cx('h-banco', .30, .040, 1.10, .006, 'xXyYzZ', peso=.7); b.corte('h-bpe', .27, .365, pe_c(.27, .365), .045, 22, 4, 700, .003, peso=.7); b.cx('h-bpe2', .29, .045, .09, .005, 'xXzZY', peso=.6); X = .475
    b.monta('mesa-casa', ('h-tampo', M(0, .731)), ('h-aba', M(0, .677)), ('h-pe', M(0, .040, .37), M(0, .040, -.37)), ('h-pe2', M(0, .0225, .37), M(0, .0225, -.37)), ('h-trava', M(0, .20, 0)), ('h-banco', *[M(s * X, .430) for s in (1, -1)]), ('h-bpe', *[M(s * X, .045, z) for s in (1, -1) for z in (.38, -.38)]), ('h-bpe2', *[M(s * X, .0225, z) for s in (1, -1) for z in (.38, -.38)]), anc=dict(apoio1=(0, .75, 0, .48, 1.0)))


def cordao(b, n, C, r, peso=.8, lados=5, k=1):
    """A cord along a way: its strands in the bake, five sides in the light one."""
    C = np.asarray(C, float); i = np.unique(np.linspace(0, len(C) - 1, max(6, len(C) // (7 * k))).astype(int)); b.add(n, f.varre(f.redonda(18, r), C, None, (0, 1, .1), relevo=lambda U, V: r * .16 * np.sin(U / r * 1.4 + V / r * 2)), f.fecha_normais(f.varre(f.redonda(lados, r * 1.05), C[i], None, (0, 1, .1)), 80), g=.006, peso=peso)


def arca(b):
    """The chest: four painted posts, a garden with a bird on each side, the lid in two steps, a cord from knob to knob."""
    b.cx('q-corpo', .82, .374, .014, .003, 'Z', peso=1.05); b.cx('q-lado', .42, .374, .014, .003, 'Z', peso=.95); b.cx('q-canto', .060, .450, .060, .005, 'xXzZ', peso=.8); b.cx('q-chao', .82, .012, .42, .002, 'yY', peso=.12); b.cx('q-barra', .80, .030, .45, .004, 'xXzZy', peso=.5); b.cx('q-tampa', .90, .060, .50, .006, 'xXyYzZ', peso=.85); b.cx('q-tampa2', .76, .040, .37, .008, 'xXzZY', peso=.8); b.torno('q-botao', ('p', .012, 0), ('p', .012, .010), ('r', .021, .022, .5, 2), ('d', .034, 2), lados=10, peso=.8)
    a = np.linspace(0, TAU, 70); cordao(b, 'q-corda', np.stack([.026 * np.sin(a) * np.sin(a * .5) ** .3, .046 * np.cos(a), .004 * np.cos(a * 2)], 1)[1:-1], .0045); b.torno('q-selo', ('p', .014, 0), ('p', .015, .006), ('r', .010, .012, .5, 2), ('p', .001, .012), lados=9, peso=1.0)
    b.monta('arca', ('q-corpo', M(0, .267, .203), M(0, .267, -.203, PI)), ('q-lado', M(.403, .267, 0, q90), M(-.403, .267, 0, -q90)), ('q-chao', M(0, .080)), ('q-canto', *[M(x, .225, z) for x in (.400, -.400) for z in (.205, -.205)]), ('q-barra', M(0, .085)), ('q-tampa', M(0, .480)), ('q-tampa2', M(0, .530)), ('q-botao', M(0, .482, .249, 0, q90), M(0, .390, .209, 0, q90)), ('q-corda', M(0, .436, .246, 0, .36)), ('q-selo', M(0, .432, .242, 0, q90 - .30)), anc=dict(apoio1=(0, .55, 0, .70, .32)))


def onda_p(x, L, h, k=1.):
    """One wave that climbs and curls over (k: the same drawn in, to paint its inside)."""
    P = mo.curva([(-L * .62, h * .16), (-L * .30, h * .34), (-L * .12, h * .70), (L * .08, h * .97), (L * .30, h * .92), (L * .41, h * .66), (L * .34, h * .46), (L * .21, h * .50), (L * .20, h * .64), (L * .11, h * .58), (L * .10, h * .38), (L * .24, h * .22), (L * .44, h * .20), (L * .44, -h * .1), (-L * .62, -h * .1)], 7, True); c = np.array([L * .06, h * .52]); return (P - c) * [k, k] + c + [x, 0]


def onda_c(b, n, L, h, **k):
    """One wave sawn out of a board, to be set in a row (crista)."""
    b.corte(n, L * 1.12, h, lambda c, p: c.drawPath(mo.via(onda_p(L * .56 + L * .06, L, h), True), p), .034, 26, 5, 900, .003, **k); b.longe_corte(n, h * .055)
def crista(n, k, L, y, z): return (n, *[M((i - (k - 1) / 2) * L - L * .06, y, z) for i in range(k)])


def d_crista(L, h):
    """The wave painted: blue in a rim of foam, its eye ochre, its foot red."""
    def fn(T): x = L * .62; T.mancha(onda_p(x, L, h, .80), AZUL); T.linha(mo.espiral(x + L * .16, h * .74, L * .15, L * .03, 2.6, -1.3, 40), h * .05, CREME); T.forma(bola(x + L * .17, h * .74, h * .075, n=16), OCRE, .001, .001, .003, tom=0); risca(T, 0, h * .20, VERM, .002)
    return Des(L * 1.12, h, fn, CREME, 64, corte=.0010)


def armario(b):
    """The cupboard: two red columns before it, the beam ends over them, two doors where the lilies grow and the swallows fly, a crest of waves."""
    b.cx('r-base', 1.10, .080, .50, .006, 'xXzZY', peso=.6); b.cx('r-lado', .012, 1.42, .40, .003, 'X', peso=.55); b.cx('r-fundo', 1.02, 1.42, .012, .003, 'zZ', peso=.28); b.cx('r-porta', .492, 1.40, .026, .005, 'xXyYZ', peso=1.15); poste(b, 'r-coluna', 1.42, .034, 12, peso=.62, voltas=100); b.cx('r-verga', 1.10, .110, .48, .005, 'xXyYzZ', peso=.85); onda_c(b, 'r-crista', .212, .170, peso=.9); b.torno('r-botao', ('p', .013, 0), ('p', .012, .012), ('r', .022, .026, .5, 2), ('d', .040, 2), lados=10, peso=.7)
    b.monta('armario', ('r-base', M(0, .040)), ('r-lado', M(.504, .79, -.030), M(-.504, .79, -.030, PI)), ('r-fundo', M(0, .79, -.225), M(0, .79, .130)), ('r-porta', M(.2495, .79, .157), vira(M(-.2495, .79, .157))), ('r-coluna', *[M(x, .080, .205) for x in (.500, -.500)]), ('r-verga', M(0, 1.555, -.005)), crista('r-crista', 5, .212, 1.606, .10), ('r-botao', M(.040, .78, .168, 0, q90), M(-.040, .78, .168, 0, q90)), anc=dict(apoio1=(0, 1.61, -.10, .95, .24)))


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
    def fn(T): P = Mao(T, .0016); mar(T, 0, 0, w, h, AZUL, 4, .06); ondas(T, 0, w, 0, h * .24, 8, (OCRE, CREME)); [cp.golfinho(P, x, h * .53, .128, g) for x, g in ((.22, .14), (.55, 0.), (.88, -.12))]; risca(T, h * .80, h * .84, CREME, .002); ondas(T, 0, w, h * .84, h, 11, (VERM, OCRE))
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
    r = assado('est_familia', lambda: assa((berco, banco_cama, mesa_casa, arca, armario), tam)); T = Tinta(r); X, Y, Z = T.X, T.Y, T.Z; N = T.N; ax, ay, az = (np.abs(N[..., i]) for i in range(3)); u_, v_ = T['u'], T['v']
    # the boat
    m = T.i('c-casco'); T.pau('c-casco', (0, 0, 1)); T.papel(d_casco(), u_, v_, m, .55, .165); T.pau(('c-dentro', 'c-fundo'), (0, 0, 1)); m = T.i('c-borda'); a = np.arctan2(X, Z); T.tin(m, VERM, .8, .08); T.tin(m * (np.sin(a * 60 + Y * 200) > .55), OCRE, .8, .05); T.pau('c-balanco', (1, 0, 0)); m = T.i('c-balanco'); T.tin(m * (az < .55), VERM, .46); T.tin(m * (az > .55) * (np.abs(np.abs(X) - .115) < .030) * (Y > .04), OCRE, .46, .05)
    T.pano(T.i('c-manta'), u_, v_, '#d9a441', listras=lambda x, y: {VERM: np.abs((y + .02) % .13 - .03) < .020, CREME: np.abs((y + .02) % .13 - .058) < .006, AZUL: np.abs((y + .02) % .13 - .080) < .012}); T.pano(T.i('c-lencol'), X, Z, '#e8dabd')
    # the bench of the wall
    T.cal(T.i('n-corpo', 'n-lado')); T.gesso(T.i('n-laje')); T.face('n-corpo', d_banco(.70, .375), '+Z'); T.pano(T.i('n-colchao'), np.where(ax > .6, Y, X), np.where(az > .6, Y, Z), '#e2d2b0', w=.005, listras=lambda x, y: {VERM: np.abs((y + 5) % .19 - .095) < .026, CREME: np.abs(np.abs((y + 5) % .19 - .095) - .034) < .005, AZUL: np.abs((y + 5) % .19) < .015}); T.pano(T.i('n-travesseiro', 'c-travesseiro'), X, Z, '#efe4cc', listras=lambda x, y: {AZUL: np.abs(np.abs(x) - .150) < .012, VERM: np.abs(np.abs(x) - .128) < .005})
    # the table and its benches
    T.pau(('h-tampo', 'h-trava', 'h-banco'), (0, 0, 1), 'cipreste'); T.pau(('h-aba', 'h-pe2', 'h-bpe2'), (1, 0, 0), 'escuro'); T.pau(('h-pe', 'h-bpe'), (0, 1, 0)); D = d_tampo(.57, 1.10); T.tin(T.i('h-tampo') * (N[..., 1] > .6) * ((np.abs(X) > .285 - .064) | (np.abs(Z) > .55 - .064)), '#5a3020', .42, .05); T.face('h-tampo', D, '+Y'); T.tin(T.i('h-tampo', 'h-banco') * (ay < .5), VERM, .46); T.face('h-aba', faixa(.98, .070, 'corre'), 'X'); T.face('h-aba', faixa(.46, .070, 'corre'), 'Z')
    T.tin(T.i('h-banco') * (N[..., 1] > .6) * (np.abs(np.abs(X) - .112) < .008), CREME, .5, .1); T.tin(T.i('h-banco') * (N[..., 1] > .6) * (np.abs(X) > .124), AZUL, .5, .12)
    for n, h, w in (('h-pe', .615, .46), ('h-bpe', .365, .27)): m = T.i(n) * (az > .55); T.face(n, Des(w, h, lambda q, w=w, h=h: (ondas(q, 0, w, 0, h * .20, 2, (VERM, OCRE, CREME)), ondas(q, 0, w, h * .80, h, 2, (CREME, OCRE, VERM)), rosa(q, w / 2, h / 2, w * .20, 10)), AZUL, 61), 'Z', 0, h / 2); T.tin(T.i(n) * (az < .55), VERM, .46)
    # the chest
    T.pau(('q-corpo', 'q-lado', 'q-chao', 'q-barra', 'q-tampa', 'q-tampa2'), (1, 0, 0)); T.face('q-corpo', d_arca(.76, .374), '+Z'); T.face('q-lado', d_arca(.36, .374, True), '+Z'); canto(T, 'q-canto', .45); T.tin(T.i('q-barra') * (ay < .5), OCRE, .46); T.face('q-tampa', faixa(.90, .060, 'corre'), 'Z'); T.face('q-tampa', faixa(.50, .060, 'corre'), 'X'); m = T.i('q-tampa') * (N[..., 1] > .6); T.tin(m, VERM, .46, .10); T.tin(T.i('q-tampa2'), VERM, .46, .10); m = T.i('q-tampa2') * (N[..., 1] > .6); q = np.maximum(np.abs(X) - .38, np.abs(Z) - .185); T.tin(m * (np.abs(q + .022) < .006), CREME, .46, .08); T.tin(m * (q < -.040), AZUL, .46, .14)
    T.face('q-tampa2', Des(.66, .27, lambda q: corre(q, 0, .66, .02, .25, 3, CREME, OCRE, .0010), AZUL, 62), '+Y'); T.tin(T.i('q-tampa2') * (ay < .5), OCRE, .46); T.tin(T.i('q-botao', 'r-botao'), PRETO, .34, .04, OCRE); T.tin(T.i('q-corda'), '#c9a566', .85, .05); T.tin(T.i('q-selo'), '#9a5a3c', .7, .05); m = T.i('q-selo') * (N[..., 1] > .6); T.tin(m * (np.abs(np.hypot(X, Z) - .007) < .0012), '#6a3826', .7, 0)
    # the cupboard
    T.pau(('r-lado', 'r-fundo', 'r-porta'), (0, 1, 0)); T.pau(('r-base', 'r-verga', 'r-crista'), (1, 0, 0), 'escuro'); T.tin(T.i('r-porta', 'r-lado'), VERM, .46); T.face('r-porta', d_portas(.492, 1.40), '+Z'); m = T.i('r-fundo'); T.tin(m, VERM, .50, .16); q = np.maximum(np.abs(X) - .51, np.abs(Y) - .71); T.tin(m * (np.abs(q + .055) < .016), OCRE, .5, .12); D = Des(.40, 1.42, lambda q: (ondas(q, 0, .40, 0, .24, 2, (VERM, OCRE, CREME, AZUL)), cp.papiro(Mao(q, .0014), .20, .22, .86, 3, 7), corre(q, .02, .38, 1.24, 1.39, 2, CREME, OCRE), orla(q, 0, .016, VERM, CREME, .006)), MARE, 63, ppm=min(PPM, 500)); T.face('r-lado', D, '+X'); T.coluna('r-coluna', 1.42, .034)
    T.face('r-base', faixa(1.10, .080, 'onda'), 'Z'); T.face('r-base', faixa(.50, .080, 'onda'), 'X'); T.face('r-verga', faixa(1.10, .110, 'viga', fundo=OCRE), 'Z'); T.face('r-verga', faixa(.48, .110, 'viga', fundo=OCRE), 'X'); tinta_crista(T, 'r-crista', .212, .170)
    T.fecha(.55); entrega('est_familia', r, T)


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
    b.cx('a-base', 1.60, .10, .45, .006, 'xXzZY', peso=.62); b.cx('a-muro', .050, 1.60, .36, .004, 'xXZ', peso=.5); b.cx('a-lado', .050, 1.60, .37, .004, 'xXzZ', peso=.80); b.cx('a-fundo', 1.50, 1.60, .016, .002, 'zZ', peso=.40); poste(b, 'a-coluna', 1.60, .038, 14, peso=.80, voltas=140)
    b.cx('a-piso', .44, .030, .37, .004, 'yYZ', peso=.45); b.cx('a-tabua', .44, .016, .385, .003, 'yY', peso=.42); b.cx('a-labio', .440, .062, .026, .004, 'yYzZ', peso=1.05); b.cx('a-friso', 1.60, .185, .43, .005, 'xXyzZ', peso=1.0); b.cx('a-viga', 1.60, .090, .45, .005, 'xXyYzZ', peso=.85); onda_c(b, 'a-crista', .195, .125, peso=.9)
    cesta(b, 'a-cesta', .180, .150, .235); b.cx('a-placa', .058, .040, .010, .003, 'xXyYzZ', passo_=.002, peso=1.5); a = np.linspace(0, TAU, 60); cordao(b, 'a-corda', np.stack([.010 * np.sin(a), .040 * np.cos(a) + .038, .004 * np.sin(a)], 1)[2:-2], .0030)
    b.longe_torno('a-coluna', 2, (0, 0), (1, 1)); b.longe_pele('a-cesta', 2, 2); b.longe_pele('a-cestat', 2, 2)
    xs = (-.735, -.245, .245, .735); bx = (-.49, 0, .49); y0 = .10; pr = [.560 + .365 * j for j in range(3)]; zl = .165; cs, sn = math.cos(INCL), math.sin(INCL); L = .385
    b.monta('estante-arquivo', ('a-base', M(0, .05)), ('a-lado', M(-.735, y0 + .80, -.020), vira(M(.735, y0 + .80, -.020))), ('a-muro', M(-.245, y0 + .80, -.025), M(.245, y0 + .80, -.025)), ('a-fundo', M(0, y0 + .80, -.205)), ('a-coluna', *[M(x, y0, .178) for x in xs]), ('a-piso', *[M(x, .450, -.015) for x in bx]),
        ('a-tabua', *[M(x, y - .008 * cs + L / 2 * sn, zl - .008 * sn - L / 2 * cs, 0, INCL) for x in bx for y in pr]), ('a-labio', *[M(x, y + .003, zl + .012) for x in bx for y in pr]), ('a-friso', M(0, 1.7925, -.005)), ('a-viga', M(0, 1.930)), crista('a-crista', 8, .195, 1.971, .13),
        ('a-cesta', *[M(x, y0, -.005) for x in bx]), ('a-cestat', *[M(x, y0 + .232, -.005) for x in bx]), ('a-placa', *[M(x + .02, y0 + .150, .152, .12, -.05) for x in bx]), ('a-corda', *[M(x + .02, y0 + .165, .152, 0, -.10) for x in bx]),
        anc={**{'nicho%d' % (3 * j + i + 1): (bx[i], pr[j], 0, .40, .20, .33) for j in range(3) for i in range(3)}, 'apoio1': (-.49, .465, -.02, .40, .10), 'apoio2': (0, 1.975, -.08, 1.4, .24)})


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
def octopode(b, k=.385):
    """The octopus asleep on the lid: the great soft head thrown back, the eyes, the arms that wander to the corners and curl there, their suckers along one side."""
    b.barro('o-corpo', [E_((0, .040, -.052), (.056, .044, .078)), E_((0, .034, .020), (.044, .032, .040), .022), E_((0, .016, .020), (.066, .020, .056), .016), *[E_((s * .031, .051, .032), (.0205, .0215, .0205), .004) for s in (1, -1)], *[E_((s * .041, .056, .041), (.0115, .0130, .0115), .001) for s in (1, -1)]], .0018, 620, .0028, g=.007, peso=1.3)
    for i, (a, c, d, e, R, gi) in enumerate(ARMS):
        L = mo.bez(a, c, d, e, 60); v = L[-1] - L[-2]; a0 = math.atan2(v[1], v[0]); o = L[-1] + R * np.array([-math.sin(a0), math.cos(a0)]) * gi; Q = np.vstack([L[:-1], mo.espiral(*o, R, R * .24, a0 - gi * PI / 2, gi * 1.35, 80)]) * k; q = np.linspace(0, 1, len(Q)); r_ = .0195 * (1 - q) ** .62 + .0050
        fora = np.clip(np.maximum(np.abs(Q[:, 0]) - .292, np.abs(Q[:, 1] + .0) - .240) / .02, 0, 1); y = r_ * .62 - .038 * fora + .010 * np.sin(q * 9 + i) * (1 - q) * (q > .1); C = np.stack([Q[:, 0], y, -Q[:, 1]], 1)
        def rel(U, V, r_=r_, C=C): v = V / V.max(); j = np.abs(v - (.5 if gi > 0 else .0)) if gi > 0 else np.minimum(v, 1 - v); w = np.exp(-(j / .07) ** 2); return w * .0022 * (np.abs(np.sin(U / .0062)) - .3)
        s = np.unique(np.linspace(0, len(C) - 1, 27).astype(int)); b.add('o-braco%d' % i, f.varre(f.redonda(30, .014), C, r_ / .014, (0, 1, 0), relevo=rel), f.fecha_normais(f.varre(f.redonda(7, .014 * 1.05), C[s], r_[s] / .014, (0, 1, 0)), 80), g=.007, peso=.9)


def cofre(b):
    """The hero of the treasury: four red posts, the great spirals on its sides, a cord from the lid to the front under a seal of clay — and on the lid the octopus keeps it."""
    b.Dc = {'Z': d_cofre(.51, .400), 'z': d_cofre(.51, .400), 'X': d_cofre(.41, .400), 'x': d_cofre(.41, .400)}
    b.cx('c-frente', .51, .400, .48, .003, 'zZ', passo_=.0024, des=b.Dc, g=.03, peso=1.05); b.cx('c-lado', .56, .400, .41, .003, 'xX', passo_=.0024, des=b.Dc, g=.03, peso=.95); b.cx('c-canto', .066, .500, .066, .006, 'xXzZ', peso=.8); b.parte('c-tampa', .70, .055, .60, 2, 2, r=.006, faces='XYyZ', peso=1.1); b.parte('c-tampa2', .60, .040, .50, 2, 2, r=.008, faces='XZY', peso=1.1); b.cx('c-fundo', .54, .012, .46, .002, 'y', peso=.2)
    octopode(b); b.torno('c-botao', ('p', .014, 0), ('p', .013, .014), ('r', .026, .030, .5, 3), ('d', .046, 3), lados=12, peso=.9); a = np.linspace(0, TAU * 2.0, 150); cordao(b, 'c-corda', np.stack([(.019 + .004 * np.sin(a * .5)) * np.sin(a), .062 * np.cos(a), .003 * np.sin(a * 1.5)], 1), .0050, 1.0, 5, 1); b.torno('c-selo', ('p', .024, 0), ('p', .027, .008), ('r', .020, .017, .5, 3), ('p', .018, .015), ('p', .001, .016), lados=12, peso=1.4)
    b.monta('cofre', ('c-frente', M(0, .300)), ('c-lado', M(0, .300)), ('c-fundo', M(0, .102)), ('c-canto', *[M(x, .250, z) for x in (.290, -.290) for z in (.240, -.240)]), ('c-tampa', *quatro(.5275)), ('c-tampa2', *quatro(.575)), ('o-corpo', M(0, .592, .012)), *[('o-braco%d' % i, M(0, .592, .012)) for i in range(8)], ('c-botao', M(0, .528, .294, 0, q90), M(0, .405, .236, 0, q90)), ('c-corda', M(0, .468, .290, 0, .42)), ('c-selo', M(0, .468, .292, 0, q90 - .40)), anc=None)


def chifres(w, h):
    """The horns of the altars: a stone cut like the horizon between two hills."""
    x = np.linspace(-1, 1, 41); y = h * (.24 + .76 * np.abs(x) ** 3.0 * .0 + .0 * x); P = mo.curva([(-w * .40, 0), (-w * .46, h * .45), (-w * .50, h), (-w * .36, h * .78), (-w * .24, h * .44), (0, h * .30), (w * .24, h * .44), (w * .36, h * .78), (w * .50, h), (w * .46, h * .45), (w * .40, 0)], 7); return lambda c, p: c.drawPath(mo.via(P + [w / 2, 0], True), p)


def figura(b):
    """The small lady of the shrine, a hand and a half high: the bell of her skirt in five flounces, a shawl crossed on her breast, both arms raised, on her head a crown with a shell in it."""
    def rel(U, V, an, y): q = np.clip(y / .205, 0, 1) * 5; k = q - np.floor(q); return .0030 * (1 - k) ** 1.5 * (y < .205) + .0012 * (1 - k) * np.cos(an * 26 + np.floor(q) * 2) * (y < .205)
    b.torno('s-saia', ('p', .088, 0), ('p', .090, .006), ('c', .040, .205, -.10, 5), ('p', .037, .222), ('p', .001, .222), lados=20, relevo=rel, voltas=420, h=.0016, peso=1.9)
    P = [E_((0, .262, 0), (.040, .046, .027)), C_((0, .215, 0), (0, .24, 0), .034, .034, .012), E_((0, .292, 0), (.050, .019, .024), .010), C_((0, .305, .0), (0, .325, .002), .013, .012, .006), E_((0, .350, .005), (.0235, .0295, .0255), .004), E_((0, .347, .030), (.0040, .0062, .0050), .002), E_((0, .352, -.010), (.0285, .032, .0245), .004), C_((0, .335, -.022), (0, .270, -.028), .017, .012, .006)]
    for s in (1, -1): P += [T_([(s * .044, .294, 0), (s * .082, .288, .006), (s * .100, .325, .010), (s * .104, .372, .010)], [.0135, .0115, .0100, .0085], .006), E_((s * .105, .392, .011), (.0100, .0175, .0050), .003), T_([(s * .024, .344, .006), (s * .029, .322, .012), (s * .031, .300, .018), (s * .027, .284, .021)], [.0050, .0048, .0044, .0030], .001)]
    P += [f.u(f.Tubo([(math.sin(a) * .0265, .375, math.cos(a) * .0255) for a in np.linspace(0, TAU, 17)], [.0058] * 17), .002)] + [E_((math.sin(a) * .012, .398 + .004 * math.cos(a * 2), .010), (.0050, .020, .0045), .002) for a in (0,)] + [T_([(math.sin(a) * .010, .382, .010), (math.sin(a) * .030, .382 + math.cos(a) * .032, .008)], [.0050, .0075], .0015) for a in (-1.15, -.6, .6, 1.15)]
    b.barro('s-corpo', P, .0013, 1050, .0021, g=.004, peso=2.6)


def oratorio(b):
    """The shrine: a bench of plaster with its waves, two red columns that hold the beam ends and the horns of the altar, the garden behind; between two pairs of stone horns the small lady, shells before her."""
    b.parte('t-banco', .88, .340, .43, 2, 1, r=.004, faces='XZz', peso=.95); b.parte('t-laje', .90, .040, .45, 2, 1, r=.006, faces='XzZyY', peso=.7); b.parte('t-parede', .84, .860, .050, 2, 1, r=.003, faces='XZ', peso=1.35); b.cx('t-tras', .84, .860, .008, .002, 'z', peso=.25); b.cx('t-degrau', .30, .100, .20, .004, 'xXZY', peso=.8); poste(b, 't-coluna', .860, .031, 12, peso=.75, voltas=110); b.parte('t-verga', .90, .100, .30, 2, 1, r=.005, faces='XyYzZ', peso=1.0)
    b.corte('t-chifre', .30, .150, chifres(.30, .150), .044, 34, 7, 800, .005, peso=.8); b.corte('t-chifre2', .20, .165, chifres(.20, .165), .046, 32, 6, 800, .005, peso=.9); concha = lambda c, p: c.drawPath(mo.via(np.vstack([[(.040, .004)], [(.045 + math.sin(a) * .043 * (1 + .05 * math.cos(a * 9)), .028 + math.cos(a) * .040 * (1 + .05 * math.cos(a * 9))) for a in np.linspace(-1.9, 1.9, 40)], [(.050, .004)]]), True), p); b.corte('t-concha', .09, .075, concha, .016, 22, 4, 1100, .010, verso=False, peso=1.0); figura(b)
    b.monta('oratorio', ('t-banco', M(0, .170, -.005), vira(M(0, .170, -.005))), ('t-laje', M(0, .360), vira(M(0, .360))), ('t-parede', M(0, .810, -.195), vira(M(0, .810, -.195))), ('t-tras', M(0, .810, -.217)), ('t-degrau', M(0, .430, -.060)), ('t-coluna', M(.375, .380, .020), M(-.375, .380, .020)), ('t-verga', M(0, 1.290, -.065), vira(M(0, 1.290, -.065))), ('t-chifre', *[M(x, 1.338, -.040) for x in (-.29, 0, .29)]), ('t-chifre2', M(-.245, .380, -.055, .10), M(.245, .380, -.055, -.10)), ('s-saia', M(0, .480, -.065, 0, 0, 0, (.98, .98, .98))), ('s-corpo', M(0, .480, -.065, 0, 0, 0, (.98, .98, .98))),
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
    o = T.i('o-corpo', *['o-braco%d' % i for i in range(8)]); T.tin(o, '#8a4a2a'); T.ouro(o); m = T.i('o-corpo'); ce = np.array([.041, .056, .041]); d = np.stack([np.abs(X), Y, Z], -1) - ce; ol = m * (np.linalg.norm(d / [.0115, .0130, .0115], axis=-1) < 1.10); T.ou = T.ou * (1 - (ol > .5)); T.tin(ol, BRANCO, .25, 0); T.tin(ol * (np.einsum('...i,i', d, np.array([.62, .30, .72])) > .0098), PRETO, .2, 0)
    T.tin(T.i('c-botao'), PRETO, .34, .04, OCRE); T.tin(T.i('c-corda'), '#cfa964', .85, .05); m = T.i('c-selo'); T.tin(m, '#a5633f', .7, .05); R = np.hypot(X, Z); a = np.arctan2(X, Z); T.poe((t.lin('#8a4e31')[None, None], .75, 0., -.0012), m * (N[..., 1] > .6) * (R < .0150) * ((np.abs(np.sin(a * 4)) * .012 + .003 > R) | (np.abs(R - .0135) < .0009)))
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
    fr = m * (Z > .016) * (Y > .325) * (Y < .366); T.tin(fr * (np.hypot((aX - .0092) / .0050, (Y - .3535) / .0026) < 1), BRANCO, .35, 0); T.tin(fr * (np.hypot((aX - .0090) / .0024, (Y - .3535) / .0026) < 1), PRETO, .3, 0); T.tin(fr * (np.abs(Y - .3605 + (aX - .009) ** 2 * 40) < .0011) * (aX > .003) * (aX < .017), PRETO, .4, 0); T.tin(fr * (np.hypot(X / .0062, (Y - .3365) / .0018) < 1), VERM, .4, 0); T.fecha(.55); entrega('est_cofre', r, T)


# ------------------------------ the tables ------------------------------
def gabinete(b):
    """The ruler's: a top of dark wood with the spiral let in all round it, on four legs that bend in and curl at the foot, the rosettes under the edge."""
    b.parte('g-tampo', 1.60, .045, .80, faces='XyYzZ', peso=.95); b.parte('g-aba', 1.44, .085, .64, 2, 2, r=.004, faces='XZ', peso=1.05); k = mo.curva([(.0, .64), (-.012, .50), (-.045, .34), (-.040, .18), (.012, .075)], 22); sp = mo.espiral(.040, .066, .046, .013, 2.75, 1.10 * 1, 60); C = np.vstack([k[:-6], mo.curva([k[-7], (-.012, .100), sp[0]], 8)[1:], sp[1:]]); C = f.suave(np.c_[C, 0 * C[:, 0]], 200); q = np.linspace(0, 1, 200); e = np.stack([np.interp(q, [0, .12, .5, .75, 1], [.036, .030, .026, .024, .014]), np.interp(q, [0, .12, .6, 1], [.036, .032, .028, .026])], 1); sec = f.redonda(40); sec = sec * (np.abs(sec[:, :1]) ** 5 + np.abs(sec[:, 1:]) ** 5) ** (-1 / 5); s8 = f.redonda(8) * 1.0; s8 = np.array([(1, .72), (.72, 1), (-.72, 1), (-1, .72), (-1, -.72), (-.72, -1), (.72, -1), (1, -.72)]); i = np.unique(np.r_[np.linspace(0, 120, 9), np.linspace(120, 199, 13)].astype(int)); G = {}
    k_ = .030; alta = f.varre(sec * k_, C, e / k_, (0, 0, 1)); b.add('g-perna', alta, f.fecha_normais(f.varre(s8 * k_, C[i], e[i] / k_ * 1.02, (0, 0, 1)), 50), g=.012, peso=1.05)
    b.cx('g-trava', 1.18, .040, .036, .005, 'yYzZ', peso=.6); b.cx('g-trava2', .036, .040, .50, .005, 'xXyY', peso=.6); b.torno('g-disco', ('p', .070, 0), ('p', .070, .010), ('r', .058, .018, .5, 3), ('p', .054, .014), ('p', .026, .018), ('d', .034, 3), lados=24, peso=1.1)
    b.monta('mesa-gabinete', ('g-tampo', M(0, .7375), vira(M(0, .7375))), ('g-aba', *quatro(.675)), ('g-perna', *[M(sx * .640, 0, sz * .270, 0 if sx > 0 else PI) for sx in (1, -1) for sz in (1, -1)]), ('g-trava', M(0, .200, .0)), ('g-trava2', M(.592, .200), M(-.592, .200)), ('g-disco', M(0, .200, .016, 0, q90), M(0, .200, -.016, PI, q90)), anc=dict(apoio1=(0, .76, -.02, 1.38, .60), apoio2=(-.52, .76, .16, .40, .30), apoio3=(.52, .76, .16, .40, .30)))


def mapa(b):
    """The map's: a clear top of gypsum on one great foot whose four sides bend in, the bands of the sea about its waist."""
    b.parte('m-tampo', 1.80, .075, 1.20, 2, 1, r=.008, faces='XYzZ', peso=.66); b.cx('m-sob', 1.788, .004, 1.188, .001, 'y', peso=.12); b.parte('m-friso', 1.62, .070, 1.02, 2, 2, r=.005, faces='XZy', peso=.95); b.parte('m-base', 1.50, .085, .92, 2, 2, r=.008, faces='XZY', peso=.65)
    A = np.linspace(PI, 0, 4000); C, S = np.cos(A), np.sin(A); K = (np.abs(C) ** 7 + np.abs(S) ** 7) ** (-1 / 7); s_ = np.r_[0, np.cumsum(np.hypot(np.diff(.576 * K * C), np.diff(.320 * K * S)))]; s_ /= s_[-1]    # (even steps round its waist: a dolphin is as long at the corner as in the middle)
    def P(U, V): a = np.interp(U, s_, A); c, s = np.cos(a), np.sin(a); n = 7; k = (np.abs(c) ** n + np.abs(s) ** n) ** (-1 / n); w = 1 - .30 * np.sin(np.clip(V, 0, 1) * PI) ** .85; y = .085 + V * .620; return np.stack([.720 * (1 - (1 - w) * .72) * k * c, y, .430 * w * k * s], -1), np.stack([U * 1.8, V * .62], -1)
    b.pele('m-pe', P, 20, 7, 360, 140, ref=(0, .4, 0), peso=1.35, us=np.interp(-np.radians([180, 160, 146, 141, 138, 135, 132, 129, 124, 108, 90, 72, 56, 51, 48, 45, 42, 39, 34, 20, 0]), -A, s_)); b.monta('mesa-mapa', ('m-tampo', M(0, .8125), vira(M(0, .8125))), ('m-sob', M(0, .778)), ('m-friso', *quatro(.740)), ('m-pe', M(), vira(M(), 2)), ('m-base', *quatro(.0425)), anc=dict(apoio1=(0, .85, 0, 1.70, 1.10)))


def escriba(b):
    """The scribe's: a slab of gypsum on two feet drawn in at the waist, let in it a basin where the dry tablets are softened, under it a shelf."""
    b.cx('e-tampo', 1.00, .060, .60, .008, 'xXYzZ', b=.005, peso=.85); b.cx('e-sob', .99, .004, .59, .001, 'y', peso=.14); b.corte('e-pe', .54, .640, pe_c(.54, .640, .56), .050, 28, 5, 700, .003, peso=.8); b.cx('e-pe2', .110, .050, .58, .006, 'xXzZY', peso=.6); b.cx('e-aba', .74, .100, .040, .004, 'yzZ', peso=1.0); b.cx('e-prat', .76, .030, .36, .004, 'yYzZ', peso=.55); b.cx('e-regua', .46, .014, .022, .005, 'xXzZY', peso=.7)
    b.torno('e-bacia', ('p', .125, 0), ('p', .140, .030), ('r', .150, .045, .5, 3), ('r', .132, .046, .5, 3), ('c', .062, .010, -.25, 4), ('p', .001, .006), lados=28, peso=1.0)
    b.monta('mesa-escriba', ('e-tampo', M(0, .720)), ('e-sob', M(0, .693)), ('e-pe', M(.400, .050, 0, q90), M(-.400, .050, 0, q90)), ('e-pe2', M(.400, .025), M(-.400, .025)), ('e-aba', M(0, .640, .215), M(0, .640, -.215, PI)), ('e-prat', M(0, .215)), ('e-regua', M(-.17, .757, -.245)), ('e-bacia', M(.310, .750, -.080)), anc=dict(apoio1=(-.16, .75, .04, .56, .42), apoio2=(0, .23, 0, .68, .32)))


@functools.lru_cache(None)
def d_mar_pe(w=1.8, h=.62):
    """Round the foot: sand and foam below, the dolphins that go about the table two by two, then the bands of the sky."""
    def fn(T):
        P = Mao(T, .0030, .0020); mar(T, 0, .16, w, .45, AZUL, 6, .07); ondas(T, 0, w, .012, .17, 7, (OCRE, CREME)); risca(T, 0, .012, VERM, .002); [cp.golfinho(P, w * (i + .5) / 6, .300 + .014 * (-1) ** i, .118, (.14, -.10)[i % 2]) for i in range(6)]; risca(T, .445, .457, VERM, .002); risca(T, .457, .463, CREME, .002)
        L = w / 24; [rosa(T, (i + .5) * L, .500, .030, 8, CREME, VERM, .002) for i in range(24)]; risca(T, .463, .468, VERM, .001); ondas(T, 0, w, .535, .62, 12, (VERM, OCRE, CREME))
    return Des(w, h, fn, AZUL, 92, corte=.0012, em_x=True, ppm=min(PPM, 560))


@feito
def est_mesas(tam=TAM):
    r = assado('est_mesas', lambda: assa((gabinete, mapa, escriba), tam)); T = Tinta(r); X, Y, Z = T.X, T.Y, T.Z; N = T.N; ax, ay, az = (np.abs(N[..., i]) for i in range(3)); u_, v_ = T['u'], T['v']
    T.pau(('g-tampo', 'g-aba', 'g-trava'), (1, 0, 0), 'escuro'); T.pau(('g-perna',), (0, 1, 0), 'escuro'); T.pau(('g-trava2',), (0, 0, 1), 'escuro'); T.face('g-tampo', d_tampo(1.60, .80, .092), '+Y'); T.face('g-tampo', Des(1.6, .045, lambda q: [rosa(q, (i + .5) * 1.6 / 28, .0225, .0165, 6, CREME, VERM, .001) for i in range(28)], '#4a2a1c', 90, cobre=False), 'Z'); T.face('g-tampo', Des(.8, .045, lambda q: [rosa(q, (i + .5) * .8 / 14, .0225, .0165, 6, CREME, VERM, .001) for i in range(14)], '#4a2a1c', 90, cobre=False), 'X')
    T.face('g-aba', faixa(1.44, .085, 'corre', 15), 'Z'); T.face('g-aba', faixa(.64, .085, 'corre', 7), 'X'); m = T.i('g-perna'); T.tin(m * (np.abs(Y - .560) < .014), CREME, .45, .05); T.tin(m * (np.abs(Y - .560) < .007), VERM, .45, .05); T.tin(m * (np.abs(Y - .520) < .010), AZUL, .45, .05); T.tin(m * (az > .8) * (Y < .13) * (np.hypot(X - .040, Y - .066) < .016), OCRE, .4, .04); T.tin(m * (Y > .12) * (Y < .50) * (np.abs(((Y - .12) / .076) % 1 - .5) < .070), CREME, .45, .06); T.tin(m * (Y > .12) * (Y < .50) * (np.abs(((Y - .12) / .076) % 1 - .5) < .026), VERM, .45, .06)
    m = T.i('g-disco'); R = np.hypot(X, Z); a = np.arctan2(X, Z); T.tin(m, VERM, .44, .05); T.tin(m * (R < .056) * (R > .026) * (np.abs(np.sin(a * 5)) > .30), CREME, .44, .05); T.tin(m * (R > .055) * (R < .062), PRETO, .44, .03); T.tin(m * (R < .026), OCRE, .4, .04)
    T.gesso(T.i('m-sob', 'm-tampo', 'm-pe', 'm-base', 'e-tampo', 'e-sob', 'e-pe', 'e-pe2')); T.face('m-tampo', Des(1.8, .075, lambda q: (risca(q, 0, .012, VERM, .002), risca(q, .063, .075, VERM, .002), corre(q, 0, 1.8, .013, .062, 25, AZUL, VERM, .0014, .0055)), GESSO, 91), 'Z'); T.face('m-tampo', Des(1.2, .075, lambda q: (risca(q, 0, .012, VERM, .002), risca(q, .063, .075, VERM, .002), corre(q, 0, 1.2, .013, .062, 17, AZUL, VERM, .0014, .0055)), GESSO, 91), 'X'); m = T.i('m-tampo') * (N[..., 1] > .6); q = np.maximum(np.abs(X) - .9, np.abs(Z) - .6); T.tin(m * (np.abs(q + .030) < .0045), VERM, .45, .1); T.tin(m * (np.abs(q + .044) < .0022), AZUL, .45, .1); T.pau('m-friso', (1, 0, 0)); T.face('m-friso', faixa(1.62, .070, 'viga', 20, OCRE), 'Z'); T.face('m-friso', faixa(1.02, .070, 'viga', 13, OCRE), 'X')
    T.papel(d_mar_pe(), u_, v_, T.i('m-pe'), .9, .310); T.tin(T.i('m-base') * (ay < .6) * (Y < -.012), VERM, .5, .12)
    m = T.i('e-tampo') * (ay < .5); T.tin(m * (np.abs(np.abs(Y) - .022) < .005), VERM, .5, .08); T.face('e-pe', Des(.54, .64, lambda q: (ondas(q, 0, .54, 0, .13, 2, (VERM, OCRE, CREME)), ondas(q, 0, .54, .51, .64, 2, (CREME, OCRE, VERM)), polvo(Mao(q, .0030, .0020), .27, .335, .130)), AZUL, 93, corte=.0012), 'Z', 0, .32); T.tin(T.i('e-pe') * (az < .55), VERM, .5, .1); T.face('e-aba', faixa(.74, .100, 'onda', 5), 'Z'); T.pau('e-prat', (1, 0, 0)); T.tin(T.i('e-prat') * (ay < .5), OCRE, .46, .08); T.tin(T.i('e-regua'), VERM, .46, .08)
    m = T.i('e-bacia'); R = np.hypot(X, Z); T.tin(m, '#b9764c', .62, .06, '#8a4e31'); T.tin(m * (R > .127) * (Y > .024), VERM, .5, .08); T.tin(m * (R > .122) * (Y < .018) * (Y > .008), CREME, .5, .08); T.tin(m * (R < .110) * (Y < .034), '#7d5038', .60, 0); T.fecha(.50); entrega('est_mesas', r, T)


# ------------------------------ the niches of the treasure, the great jar, the strong door, the small things ------------------------------
def tesouro(b):
    """The treasure's: nine deep niches in the plaster, their lintels painted, the beam ends over them."""
    b.cx('t-base', 1.60, .090, .50, .006, 'xXzZY', peso=.55); b.cx('t-muro', .100, 1.62, .42, .004, 'xXZ', peso=.62); b.cx('t-lado', .100, 1.62, .42, .004, 'xXZ', peso=.72); b.cx('t-fundo', 1.50, 1.62, .016, .002, 'zZ', peso=.38); b.cx('t-piso', 1.44, .030, .40, .003, 'yY', peso=.38); b.cx('t-lintel', 1.41, .095, .050, .004, 'yYzZ', peso=1.05); b.cx('t-viga', 1.60, .105, .48, .005, 'xXyzZ', peso=.85); b.cx('t-capa', 1.56, .085, .46, .012, 'xXzZY', peso=.7)
    y = [.090, .660, 1.200]; h = [.445, .415, .385]; xs = (-.750, -.255, .255, .750); bx = (-.5025, 0, .5025); w = (.395, .410, .395)
    b.monta('estante-tesouro', ('t-base', M(0, .045)), ('t-lado', M(-.750, .900, .0), vira(M(.750, .900, 0))), ('t-muro', M(-.255, .900, .0), M(.255, .900, 0)), ('t-fundo', M(0, .900, -.212)), ('t-piso', M(0, y[1] - .015, -.010), M(0, y[2] - .015, -.010)), ('t-lintel', *[M(0, y[i] + h[i] + .0475 + .015, .212) for i in range(3)]), ('t-viga', M(0, 1.7625)), ('t-capa', M(0, 1.8575)), anc={'nicho%d' % (3 * j + i + 1): (bx[i], y[j], -.005, w[i], h[j], .38) for j in range(3) for i in range(3)})


def d_pilastra(w, h):
    """The front of a pier: the running spiral that climbs, between two red lines."""
    def fn(T):
        n = round(h / .115); L = h / n; r = w * .29; x = w / 2
        for i in range(-1, n + 1): cy = (i + .5) * L; a, c = mo.espiral(x, cy, r, r * .30, 0, -1.4, 40), mo.espiral(x, cy + L, r, r * .30, PI, -1.4, 40); s = mo.bez((x + r, cy), (x + r, cy + L * .55), (x - r, cy + L * .45), (x - r, cy + L), 16); T.forma(mo.fita(np.vstack([a[::-1], s[1:-1], c]), r * .24), AZUL, .001, .0012, .004, linha=(.0014, RISCO), tom=0); T.forma(bola(x, cy, r * .22, n=14), VERM, .0018, .001, .003, tom=0)
        R_(T, 0, 0, .010, h, VERM, .003); R_(T, w - .010, 0, w, h, VERM, .003)
    return Des(w, h, fn, GESSO, 95, corte=.0008, ppm=min(PPM, 640))


def pithos(b):
    """The great jar, as high as a man's shoulder: bands like ropes about it, medallions between them, handles in two rows, a lid of clay tied down with a cord."""
    H = 1.50; ys = (.19, .44, .72, 1.00, 1.25); D = Des(1.8, 1.5, lambda q: (ondas(q, 0, 1.8, .02, .16, 12, (VERM, '#c58a5e')), [mancha_onda(q, y, 1.8) for y in (.30, 1.36)], [rosa(q, 1.8 * (i + (.25, .5)[j]) / 8, y, .070, 8, CREME, VERM, .006) for j, y in enumerate((.58, 1.125)) for i in range(8)], corre(q, 0, 1.8, .790, .930, 13, CREME, VERM, .004)), '#c07f55', 96, corte=.0014, em_x=True, ppm=min(PPM, 560)); b.Dp = D
    def rel(U, V, an, y): d = sum(np.exp(-((y - q) / .017) ** 2) * (.011 + .003 * np.sin(an * 60 + (y - q) * 260)) for q in ys); return d + D.le(D.z, (an / TAU % 1) * 1.8 - .9, y - .75) * (y < 1.44)
    b.ventre('j-corpo', [(.130, 0), (.158, .12), (.215, .36), (.258, .66), (.270, .90), (.252, 1.16), (.212, 1.34), (.192, 1.415)], (('r', .220, 1.445, .30, 2), ('p', .222, 1.50), ('p', .180, 1.50)), 9, 26, 720, rel, g=.03, peso=.72); b.torno('j-tampa', ('p', .226, 0), ('p', .228, .020), ('r', .200, .034, .5, 3), ('p', .050, .046), ('p', .034, .056), ('r', .050, .078, .5, 3), ('d', .098, 3), lados=26, peso=.7)
    a = np.linspace(0, PI, 40); C = np.stack([0 * a, .068 * np.cos(a), .062 * np.sin(a)], 1); b.add('j-asa', f.varre(f.redonda(18, .016), C, None, (1, 0, 0), relevo=lambda U, V: .0015 * np.sin(U * 300)), f.fecha_normais(f.varre(f.redonda(6, .0168), C[::6], None, (1, 0, 0)), 80), peso=.7); an = np.linspace(0, TAU, 90)[:-1]; b.add('j-corda', f.varre(f.redonda(14, .009), np.stack([np.sin(an) * .231, .004 * np.sin(an * 5), np.cos(an) * .231], 1), None, (0, 1, 0), fecha=True, relevo=lambda U, V: .0015 * np.sin(U * 260 + V * 200)), f.fecha_normais(f.varre(f.redonda(5, .0095), np.stack([np.sin(an) * .231, 0 * an, np.cos(an) * .231], 1)[::4], None, (0, 1, 0), fecha=True), 80), peso=.6)
    g = [(TAU * (i + .5) / 4) for i in range(4)]; rr = lambda y: np.interp(y, [.33, 1.12], [.208, .256]); b.monta('pithos', ('j-corpo', M(0, 0, 0, PI)), ('j-tampa', M(0, 1.498)), ('j-corda', M(0, 1.478)), ('j-asa', *[M(math.sin(q) * (rr(y) - .012), y, math.cos(q) * (rr(y) - .012), q, i_) for y, i_ in ((1.12, -.12), (.33, .16)) for q in g]))


def mancha_onda(T, y, w): x = np.linspace(0, w, 400); [T.linha(np.stack([x, y + d + .012 * np.sin(x / w * TAU * 14)], 1), e, c) for d, e, c in ((0, .014, CREME), (.022, .005, VERM), (-.022, .005, VERM))]


def porta(b):
    """The strong door of the treasury, one face of it: red planks in a frame of cypress, four straps of bronze with their studs, a great rosette of bronze, and the cord wound from the post to the leaf under its seal of clay."""
    W, H = .90, 2.60; b.cx('p-tabuas', W, H, .018, .002, 'Z', peso=.9); b.cx('p-mont', .080, H, .030, .004, 'xXZ', peso=.62); b.cx('p-trav', W - .16, .110, .030, .004, 'yYZ', peso=.7); b.cx('p-cinta', W, .100, .010, .003, 'yYZxX', peso=1.0); b.torno('p-cravo', ('p', .025, 0), ('p', .025, .003), ('d', .022, 2), lados=8, peso=1.0)
    def rel(U, V, an, y): return 0 * U
    n = 12; R = .215; g = f.grade; r_, a_ = np.linspace(0, R, 260), np.linspace(0, TAU, 721); Rr, An = np.meshgrid(r_, a_, indexing='ij'); q = np.abs(((An / TAU * n) % 1) - .5) * 2; pet = np.clip(1 - (np.abs(Rr - .118) / .066) ** 2, 0, 1) ** .5 * np.clip(1 - q ** 2 * 1.15, 0, 1) ** .5; z = .010 + .016 * pet + .012 * np.exp(-((Rr - .200) / .008) ** 2) + .020 * np.sqrt(np.clip(1 - (Rr / .046) ** 2, 0, 1)) - .010 * passo(.208, .215, Rr); alta = g(np.stack([np.sin(An) * Rr, np.cos(An) * Rr, z], -1), vira=False, uv=np.stack([Rr, An], -1)); alta = alta if alta.normais()[:, 2].mean() > 0 else g(np.stack([np.sin(An) * Rr, np.cos(An) * Rr, z], -1), vira=True, uv=np.stack([Rr, An], -1))
    rl, al = np.array([0, .030, .048, .118, .185, .202, .216]), np.linspace(0, TAU, 25); zl = np.array([.031, .024, .012, .022, .012, .022, .002]); Rl, Al = np.meshgrid(rl, al, indexing='ij'); lv = g(np.stack([np.sin(Al) * Rl, np.cos(Al) * Rl, np.broadcast_to(zl[:, None], Rl.shape)], -1), uv=np.stack([np.sin(Al) * Rl, np.cos(Al) * Rl], -1)); lv = lv if lv.normais()[:, 2].mean() > 0 else f.Malha(lv.V, lv.F[:, ::-1], uv=lv.uv); b.add('p-rosa', alta, f.fecha_normais(f.limpa(lv), 80), g=.02, peso=1.2); rl, al = rl[[0, 3, 6]], al[::3]; Rl, Al = np.meshgrid(rl, al, indexing='ij'); q = np.stack([np.sin(Al) * Rl, np.cos(Al) * Rl], -1); m = f.limpa(g(np.concatenate([q, np.broadcast_to(zl[[0, 3, 6]][:, None], Rl.shape)[..., None]], -1), uv=q)); m = m if m.normais()[:, 2].mean() > 0 else f.Malha(m.V, m.F[:, ::-1], uv=m.uv); b.p['p-rosa'].de_longe(m)
    b.torno('p-botao', ('p', .020, 0), ('p', .018, .018), ('r', .034, .036, .5, 3), ('d', .052, 3), lados=12, peso=.8); a = np.linspace(0, TAU * 3, 200); cordao(b, 'p-corda', np.stack([.125 * np.cos(a), .030 * np.sin(a) * (1 + .15 * np.sin(a * .5)), .004 * np.sin(a * 1.5)], 1), .0060, .9, 5, 1); b.torno('p-selo', ('p', .036, 0), ('p', .040, .010), ('r', .030, .024, .5, 3), ('p', .027, .021), ('p', .001, .022), lados=14, peso=1.3); xs = np.linspace(.080, .820, 6)
    b.monta('folha-tesouro', ('p-tabuas', M(W / 2, H / 2, .009)), ('p-mont', M(.040, H / 2, .015), M(W - .040, H / 2, .015)), ('p-trav', M(W / 2, .055, .015), M(W / 2, H - .055, .015)), ('p-cinta', *[M(W / 2, y, .034) for y in (.27, .95, 1.33, 2.33)]), ('p-cravo', *[M(x, y, .038, 0, q90) for y in (.27, .95, 1.33, 2.33) for x in xs]), ('p-rosa', M(W / 2, 1.83, .018)), ('p-botao', M(.600, 1.14, .017, 0, q90), M(.850, 1.14, .029, 0, q90)), ('p-corda', M(.725, 1.14, .052)), ('p-selo', M(.725, 1.14, .048, 0, q90)), anc=dict(argola=(.725, 1.10, .06)))


def d_folha(w, h):
    """The planks: red, the sea and an octopus in the low panel, the rosettes of the corners in the high one."""
    def fn(T):
        P = Mao(T, .0040, .0025); x0, x1 = .080, w - .080; orla_ = lambda a, c, cor: (R_(T, x0, a, x1, c, cor, .0), [R_(T, *q, OCRE, .003) for q in ((x0 + .014, a + .014, x1 - .014, a + .020), (x0 + .014, c - .020, x1 - .014, c - .014), (x0 + .014, a + .014, x0 + .020, c - .014), (x1 - .020, a + .014, x1 - .014, c - .014))])
        mar(T, x0, .32, x1, .90, AZUL, 6, .07); ondas(T, x0, x1, .32, .42, 3, (OCRE, CREME)); polvo(P, w / 2, .665, .30); orla_(1.38, 2.28, mix(VERM, PRETO, .12)); [rosa(T, x, y, .062, 8, CREME, AZUL, .003) for x in (x0 + .085, x1 - .085) for y in (1.47, 2.19)]; [T.forma(bola(w / 2 + math.cos(a) * .262, 1.83 + math.sin(a) * .262, .011, n=14), CREME, .002, .001, .003, tom=0) for a in np.arange(28) * TAU / 28]; T.linha(np.stack([w / 2 + np.cos(np.linspace(0, TAU, 90)) * .242, 1.83 + np.sin(np.linspace(0, TAU, 90)) * .242], 1), .012, AZUL)
        for x in np.linspace(x0, x1, 6)[1:-1]: T.linha([(x, 0), (x, h)], .0028, '#1a0d08', 1.)
    return Des(w, h, fn, VERM, 97, corte=.0016, ppm=min(PPM, 620))


def miudos(b):
    """An ingot of copper cast like a hide; a sealstone on its cord, a bird cut in it."""
    hide = lambda c, p: c.drawPath(mo.via(mo.curva([(.030, .012), (.075, .036), (.215, .046), (.355, .036), (.400, .012), (.424, .036), (.396, .080), (.388, .140), (.396, .200), (.424, .244), (.400, .268), (.355, .244), (.215, .234), (.075, .244), (.030, .268), (.006, .244), (.034, .200), (.042, .140), (.034, .080), (.006, .036)], 7, True), True), p); b.corte('l-pele', .43, .28, hide, .036, 44, 7, 800, .004, peso=1.1); b.monta('lingote', ('l-pele', M(0, .019, .14, 0, -q90)))
    D = Des(.044, .044, lambda T: ave(Mao(T, .0), .022, .020, .0165, False, '#8a3a2c', '#8a3a2c'), '#8a3a2c', 98, corte=.0010, ppm=5000); b.Ds = D; rel = lambda U, V, an, y: 0 * U; b.torno('l-selo', ('p', .001, 0), ('r', .021, .0075, .5, 3), ('p', .021, .0085), ('d', .0165, 4), lados=22, h=.0005, peso=8)
    a = np.linspace(.06, TAU - .06, 160); cordao(b, 'l-cordao', np.stack([.021 + .044 * (1 - np.cos(a)) * .9 + .004 * np.sin(a * 3), .0040 + .0040 * np.exp(-(np.minimum(a, TAU - a) / .5) ** 2) + 0 * a, .036 * np.sin(a) * (1 + .2 * np.sin(a * 2))], 1), .0026, 1.0, 5, 1); b.torno('l-conta', ('p', .001, 0), ('r', .0062, .005, .5, 2), ('d', .010, 2), lados=8, peso=1.4)
    b.monta('sinete', ('l-selo', M(0, 0)), ('l-cordao', M()), ('l-conta', M(.094, .0005, .016), M(.100, .0005, -.006)))


@feito
def est_porta(tam=TAM):
    r = assado('est_porta', lambda: assa((porta, tesouro, pithos, miudos), tam)); T = Tinta(r); X, Y, Z = T.X, T.Y, T.Z; N = T.N; ax, ay, az = (np.abs(N[..., i]) for i in range(3)); BZ = lambda V: t.bronze(V, (.74, .46, .20), .34, quanto=.22)
    T.pau(('p-tabuas', 'p-mont'), (0, 1, 0)); T.pau('p-trav', (1, 0, 0)); T.face('p-tabuas', d_folha(.90, 2.60), '+Z'); T.face('p-trav', faixa(.74, .110, 'corre', 6), '+Z'); m = T.i('p-mont') * (N[..., 2] > .5); T.tin(m * (np.abs(np.abs(X) - .030) < .004), OCRE, .46, .08)
    T.so(T.i('p-cinta', 'p-cravo', 'p-rosa'), BZ); m = T.i('p-cinta') * (N[..., 2] > .5); T.alt = T.alt + m * (.0016 * (np.abs(np.abs(Y) - .040) < .004) + .0014 * (np.abs(Y - .012 * np.sin(X * 70)) < .0045)); T.tin(T.i('p-botao'), PRETO, .32, .04, OCRE); T.tin(T.i('p-corda'), '#cfa964', .85, .05); m = T.i('p-selo'); T.tin(m, '#a5633f', .7, .05); R = np.hypot(X, Z); a = np.arctan2(X, Z); T.poe((t.lin('#8a4e31')[None, None], .75, 0., -.0014), m * (N[..., 1] > .6) * (R < .023) * ((np.abs(np.sin(a * 4)) * .017 + .004 > R) | (np.abs(R - .0205) < .0012)))
    # the niches
    T.cal(T.i('t-muro', 't-lado', 't-fundo', 't-piso', 't-capa')); T.gesso(T.i('t-base')); T.tin(T.i('t-fundo') * (N[..., 2] > .6), '#8e2f23', .60, .10, GESSO); D = d_pilastra(.100, 1.62); T.face(('t-muro', 't-lado'), D, '+Z'); D = Des(.42, 1.62, lambda q: (ondas(q, 0, .42, 0, .30, 2, (VERM, OCRE, CREME, AZUL)), cp.papiro(Mao(q, .0016), .21, .29, .95, 3, 8), cp.andorinha(Mao(q, .0016), .20, 1.42, .11, .2), orla(q, 0, .014, VERM, CREME, .005)), '#f1e4c6', 94, ppm=min(PPM, 560)); T.face('t-lado', D, '-X'); T.face('t-lintel', faixa(1.41, .095, 'meia', 9, CREME), 'Z'); T.tin(T.i('t-lintel') * (ay > .6), VERM, .5, .1)
    T.pau('t-viga', (1, 0, 0)); T.face('t-viga', faixa(1.60, .105, 'viga', 15, AZUL2), 'Z'); T.face('t-viga', faixa(.48, .105, 'viga', 4, AZUL2), 'X'); m = T.i('t-capa') * (ay < .6); T.tin(m * (Y < .020), VERM, .5, .1); T.tin(m * (np.abs(Y - .012) < .006), CREME, .5, .08); T.tin(T.i('t-base') * (ay < .6) * (Y < -.005), VERM, .5, .12)
    # the jar
    m = T.i('j-corpo'); D = r_jarra(); T.tin(T.i('j-corpo', 'j-asa', 'j-tampa'), '#c07f55', .66, .08, '#e0b48c'); an = np.arctan2(X, Z); T.papel(D, (an / TAU % 1) * 1.8, Y, m * (Y < 1.44), .9, .75, 0)
    for q in (.19, .44, .72, 1.00, 1.25): T.tin(m * (np.abs(Y - q) < .022), '#a5633f', .7, .08, '#e0b48c'); T.tin(m * (np.abs(Y - q) < .012) * (np.sin(an * 60 + (Y - q) * 260) > .2), CREME, .6, .1, '#c07f55')
    T.tin(m * (Y > 1.44), VERM, .55, .1); m = T.i('j-tampa'); R = np.hypot(X, Z); T.tin(m * (R > .19), VERM, .55, .1); T.tin(m * (np.abs(R - .150) < .010), CREME, .55, .1); T.tin(m * (R < .05), VERM, .55, .1); T.tin(T.i('j-asa') * (np.sin(np.arctan2(Y, Z) * 16) > .3), CREME, .6, .12, '#c07f55'); T.tin(T.i('j-corda'), '#b98f52', .85, .05)
    # the small things
    T.so(T.i('l-pele'), lambda V: t.bronze(V, (.72, .36, .18), .42, quanto=.35)); T.tin(T.i('l-selo'), '#8a3a2c', .22, 0); D = Des(.044, .044, lambda q: ave(Mao(q, .0), .023, .021, .0165, False, '#a5503c', '#d08a6a'), '#8a3a2c', 98, corte=.0010, ppm=3200); T.face('l-selo', D, '+Y', 0, 0, .75); T.rug = np.where(T.i('l-selo') > .5, .24, T.rug); T.tin(T.i('l-cordao'), VERM, .85, .05); T.tin(T.i('l-conta'), AZUL, .3, 0)
    T.fecha(.55); entrega('est_porta', r, T)


@functools.lru_cache(None)
def r_jarra(): b = Banca(); pithos(b); return b.Dp


if __name__ == '__main__': A.main()
