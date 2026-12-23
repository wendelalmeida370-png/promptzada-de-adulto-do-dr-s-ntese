# egipcio_plano: the flat art of the Egyptian hall — «a noite de estrelas sobre o papiro» (planos/vitrine.md §9): the marsh with
# its birds, the palace-front dado, the procession of the offerings, the invented signs, the kheker, the night ceiling, the pool, the nine
# bows, the great falcon.
#   VENV/bin/python arte/nobre/povos/egipcio_plano.py [what …] [--meio] [--pesa | --grava]
# what: see FAZ (all of them by default). Each is made and kept in $NOBRE_RASCUNHO (or the machine's own scratch folder) as numbers and as
# a lit look at it; --meio: at half its pixels, only to look; --grava makes what is still missing there and writes
# js/nobre-egipcio-2.js; --pesa writes it beside them, only to weigh it.
#
# The hand is one for all of it, and it is the Egyptians' own: a thing is its outline — each part from the side where it says most —,
# filled with flat paint, its feathers and scales counted inside it, and a sure line round it; the stone under it is carved low, each figure
# rounded at its edge. So the drawing is made once (Tela): each shape lays its paint and its level of the stone together.
import json, os, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(AQUI)); sys.path.insert(0, AQUI)
from contextlib import contextmanager
from math import pi, sin, cos, atan2, radians, hypot
from relevo import *
import skia
from scipy import ndimage as nd
import motivos as mo
from afresco import marmore, veios, Mural
from pacote import Pacote
from oficina import Oficina
from PIL import Image
from cores import EGIPCIO as C

of = Oficina('egipcio'); DIR = of.dir                 # (the bench all the peoples share: made, checked, weighed, written — D-1216)
MEIO = '--meio' in sys.argv
AZUL, GESSO, VERM, OURO, TURQ, OCRE, VERDE, PRETO, CALC, ALAB = (C[k] for k in ('azul', 'gesso', 'vermelho', 'ouro', 'turquesa', 'ocre', 'verde', 'preto', 'calcario', 'alabastro'))
FOLHA_OURO, OURO_ASP = '#f0c674', .33                                # (leaf as the material reads it: see js/nobre3d.js, the precious)
TINTA, SANG = '#241a17', '#5e2a1e'                                   # (the two lines: soot, and the red of the first drawing)
VERDE2, AZUL2, OCRE2, VERM2 = '#6f9a58', '#4d74a8', '#e6c27a', '#c4694a'


def mix(a, b, k): A, B = hexa(a), hexa(b); return '#%02x%02x%02x' % tuple(int(round(float(v) * 255)) for v in A + (B - A) * k)
def _c(cor, k=1.): r, g, b = (int(round(min(1, float(v) * k) * 255)) for v in hexa(cor)); return skia.Color(r, g, b)


# ------------------------------ the sheet on which a thing is painted and carved at once ------------------------------
class Tela:
    """w × h metres at W × H pixels. Each `forma` lays its paint, its level (z, metres over the ground), how it is rounded at its edge
    (red, the height of the rounding; omb, how far in it goes), its roughness and its metal; a line is painted and cut (cava)."""
    def __init__(self, w, h, W, H, fundo=GESSO, ss=2, em_x=True, em_y=False, seed=1, asp=.74):
        if MEIO: W, H, ss = W // 2, H // 2, 2
        self.F = Folha(w, h, W / w, ss, em_x, em_y, fundo, asp, seed, W=W, H=H); F = self.F; self.w, self.h = w, h; self.rng = np.random.default_rng(seed)
        self.sup = [skia.Surface(F.nx, F.ny) for _ in range(3)]; self.cs = [s.getCanvas() for s in self.sup]; self.niv, self.red, self.omb, self.asp, self.met, self.tom = [0.], [0.], [.01], [asp], [0.], [0.]
        for c, k in zip(self.cs, (_c(fundo), skia.ColorBLACK, skia.ColorBLACK)): c.clear(k); c.translate(0, F.ny); c.scale(F.px, -F.py)

    def _p(self, a, fecha=True): return a if isinstance(a, skia.Path) else mo.via(a, fecha)
    def _em(self, path, larg=0.):
        """The places it is drawn at: again a whole turn away when it passes an end."""
        b = path.getBounds(); x = [0]; y = [0]
        if self.F.em_x: x += [d for d in (-1, 1) if b.left() - larg + d * self.w < self.w and b.right() + larg + d * self.w > 0]
        if self.F.em_y: y += [d for d in (-1, 1) if b.top() - larg + d * self.h < self.h and b.bottom() + larg + d * self.h > 0]
        return [(i * self.w, j * self.h) for i in x for j in y]

    def _d(self, k, path, tinta_, larg=0.):
        c = self.cs[k]
        for dx, dy in self._em(path, larg): c.save(); c.translate(dx, dy); c.drawPath(path, tinta_); c.restore()

    def _tinta(self, cor, k=1.):
        """A colour, or a run of them: (c0, c1, (x0, y0), (x1, y1)) along a line; (c0, c1, (x, y), r) from a centre."""
        p = skia.Paint(AntiAlias=True)
        if isinstance(cor, str): p.setColor(_c(cor, k)); return p
        a, b, u, v = cor; u = skia.Point(float(u[0]), float(u[1])); q = [_c(a, k), _c(b, k)]
        p.setShader(skia.GradientShader.MakeRadial(u, float(v), q) if np.ndim(v) == 0 else skia.GradientShader.MakeLinear([u, skia.Point(float(v[0]), float(v[1]))], q)); return p

    def forma(self, a, cor, z=0., red=.0022, omb=.014, asp=None, metal=0, linha=None, cava=.6, tom=None):
        path = self._p(a); i = len(self.niv); self.niv.append(z); self.red.append(red); self.omb.append(omb); self.asp.append(self.asp[0] if asp is None else asp); self.met.append(metal); self.tom.append(self.rng.normal(0, .05) if tom is None else tom)
        if cor is not None: self._d(0, path, self._tinta(cor))
        q = skia.Paint(AntiAlias=False, Color=skia.Color(i & 255, i >> 8, 0)); self._d(1, path, q); self._d(2, path, skia.Paint(AntiAlias=True, Color=skia.ColorBLACK))
        if linha: self.risco(path, linha[0], linha[1], cava)
        return path

    def ouro(self, a, z=.002, red=.002, omb=.006, linha=None, **k): return self.forma(a, FOLHA_OURO, z, red, omb, OURO_ASP, 1, linha, **k)

    def risco(self, path, w, cor, cava=.6):
        """An even line round a shape."""
        path = self._p(path); f = dict(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=float(w), StrokeJoin=skia.Paint.kRound_Join, StrokeCap=skia.Paint.kRound_Cap)
        if cor: self._d(0, path, skia.Paint(Color=_c(cor), **f), w)
        if cava: g = int(255 * cava); self._d(2, path, skia.Paint(Color=skia.Color(g, g, g), **f), w)

    def linha(self, pts, w, cor, cava=0., pontas=(1, 1), alfa=1.):
        """A line by the brush, swelling as told (w: a number, a list); only paint, unless it is cut too."""
        path = mo.fita(np.asarray(pts, float), w, pontas); p = self._tinta(cor); p.setAlphaf(float(alfa)); self._d(0, path, p)
        if cava: g = int(255 * cava); self._d(2, path, skia.Paint(AntiAlias=True, Color=skia.Color(g, g, g)))

    def mancha(self, a, cor, alfa=1.): p = self._tinta(cor); p.setAlphaf(float(alfa)); self._d(0, self._p(a), p)

    @contextmanager
    def dentro(self, a):
        """What is drawn within is cut by a shape. (A shape that passes an end of the sheet is asked twice, so nothing is lost there.)"""
        path = self._p(a); todos = skia.Path()
        for dx, dy in self._em(path): todos.addPath(path, float(dx), float(dy))
        for c in self.cs: c.save(); c.clipPath(todos, skia.ClipOp.kIntersect, True)
        try: yield
        finally:
            for c in self.cs: c.restore()

    def em(self, x, y, k=1., g=0., vira=False): return Lugar(self, x, y, k, g, vira)

    def folha(self, fundo=0., corte=.0011, mao=.0004, vario=.10, grao=.03, afunda=0., luva=.0035):
        """→ the Folha: the paint with its hand, the stone with its levels. afunda: sunk relief — each figure lies in its own bed, this deep at its edge."""
        F = self.F; a = [s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType) for s in self.sup]; self.sup = self.cs = None; F.c = lin(a[0][..., :3].astype(np.float32) / 255).astype(np.float32); ids = a[1][..., 0].astype(np.int32) + a[1][..., 1].astype(np.int32) * 256; L = a[2][..., 0].astype(np.float32) / 255; del a
        n = len(self.niv); ids = np.minimum(ids, n - 1); g = lambda v: np.array(v, np.float32)[ids]; nz = g(self.niv); bd = np.zeros(ids.shape, bool); m = nz[:, 1:] != nz[:, :-1]; bd[:, 1:] |= m; bd[:, :-1] |= m; m = nz[1:] != nz[:-1]; bd[1:] |= m; bd[:-1] |= m; b2 = np.zeros_like(bd); m = ids[:, 1:] != ids[:, :-1]; b2[:, 1:] |= m; m = ids[1:] != ids[:-1]; b2[1:] |= m; bd |= b2
        p = min(int(.04 * F.px), F.nx // 4) if F.em_x else 0; q = np.pad(~bd, ((0, 0), (p, p)), mode='wrap') if p else ~bd; d = nd.distance_transform_edt(q, sampling=(1 / F.py, 1 / F.px)).astype(np.float32); d = d[:, p:p + F.nx] if p else d
        om = g(self.omb); t = np.clip(d / om, 0, 1); s = np.sqrt(np.maximum(1 - (1 - t) ** 2, 0)); F.z = nz + g(self.red) * s
        if afunda: F.z -= np.where(ids > 0, afunda, 0)
        F.ids = ids; F.z = borra(F.z, luva * .30 * F.px, F.em_x, F.em_y); F.z -= borra(L, .4, F.em_x, F.em_y) * corte; F.r = borra(g(self.asp), .6, F.em_x, F.em_y); F.m = g(self.met)
        # (the gold is metal only where its leaf is still what the eye meets: an ink line, a jewel painted over it is paint)
        k = np.clip(1.25 - np.abs(F.c - lin(hexa(FOLHA_OURO))).max(-1) / .22, 0, 1); F.r = np.where(F.m > 0, F.r * k + self.asp[0] * (1 - k), F.r); F.m = F.m * k
        # the painter's hand: each shape a breath lighter or darker than its neighbour, the brush in it, the grain of the plaster under it
        wx, wy = F.em_x, F.em_y; h, w_ = F.H, F.W; up = lambda A: np.repeat(np.repeat(A, F.ss, 0), F.ss, 1); nu = up(ruido(h, w_, .25 * F.W / F.w, F.seed + 5, 4)); fi = up(ruido(h, w_, .012 * F.W / F.w, F.seed + 6, 3)); k = 1 + g(self.tom) + nu * vario * 1.6 + fi * grao * 1.8; pig = F.m < .5; F.c *= np.where(pig, k, 1 + nu * .08)[..., None]
        F.r = np.where(pig, F.r + nu * .06, F.r + nu * .05 + fi * .04); F.z += up(ruido(h, w_, .16 * F.W / F.w, F.seed + 7, 4)) * mao * 2 + fi * mao * .5; F.c = np.clip(F.c, 0, .80); return F


def tempo(F, trincas=.4, gasto=.25, sujo=.12, alma='#d3c096', poeira=.40, quina=.18, passo=.7):
    """Time over it: the paint chipped to the plaster in few small places and thinned along the edges, hair cracks, dust in the cuts."""
    h, w, px = F.H, F.W, F.W / F.w; up = lambda A: up2(F, A); s = F.seed; n = ruido(h, w, passo * .5 * px, s + 61, 3, k=.6); fino = ruido(h, w, .035 * px, s + 62, 4, k=.62); q0 = n * .55 + fino * .75; t0 = np.quantile(q0[::4, ::4], 1 - .10 * gasto); g = up(np.clip((q0 - t0) / .07, 0, 1)) * .85 + up(np.clip((q0 - t0 + .55) / 1.2, 0, 1)) * gasto * .28
    q = F.quinas(.004) * up(np.clip(.35 + fino * 1.4, 0, 1)); g = np.clip(g + q * quina, 0, 1) * (F.m < .5); al = lin(hexa(alma)); F.c += (al - F.c) * g[..., None]; F.r = np.clip(F.r + g * .08, .05, 1); F.z -= np.clip(g - .4, 0, 1) * .0008
    if trincas: t = veios(h, w, passo * px, s + 71, .0035, 0, .9, ((1., 1.), (.5, .5)), .75); t = up(np.where(t > .3, t, 0)) * trincas; F.c *= (1 - t * .6)[..., None]; F.z -= t * .0010
    d = up(np.clip(ruido(h, w, .5 * px, s + 81, 4) + .25, 0, 1)) * sujo; F.c = F.c * (1 - d[..., None] * .55) + lin(hexa('#6a5434')) * d[..., None] * .15; F.gasta('#6d5f4c', poeira, .10); F.c = np.clip(F.c, 0, .80); return F


def up2(F, a): return np.repeat(np.repeat(a, F.ss, 0), F.ss, 1)


class Lugar:
    """A figure's own place on the sheet: its size, its turn, which way it looks. The same doors as the Tela, in its own measures."""
    def __init__(self, T, x, y, k=1., g=0., vira=False): self.T, self.x, self.y, self.k, self.g, self.v, self.z0 = T, x, y, k, g, vira, 0.
    def p(self, pts):
        if isinstance(pts, skia.Path): m = skia.Matrix(); s = -1 if self.v else 1; c, n = cos(self.g), sin(self.g); m.setAll(self.k * s * c, -self.k * n, self.x, self.k * s * n, self.k * c, self.y, 0, 0, 1); q = skia.Path(); pts.transform(m, q); return q
        P = np.asarray(pts, float); return mo.poe(P, self.x, self.y, self.g, self.k, self.v)
    def _cor(self, cor):
        if cor is None or isinstance(cor, str): return cor
        a, b, u, v = cor; u = self.p([u])[0]; return (a, b, u, v * self.k if np.ndim(v) == 0 else self.p([v])[0])
    def forma(self, a, cor, z=.004, red=.0022, omb=.014, linha=None, **q): return self.T.forma(self.p(a), self._cor(cor), z + self.z0, red, omb, linha=linha and (linha[0] * self.k, linha[1]), **q)
    def ouro(self, a, z=.004, red=.002, omb=.006, linha=None, **q): return self.T.ouro(self.p(a), z + self.z0, red, omb, linha and (linha[0] * self.k, linha[1]), **q)
    def linha(self, pts, w, cor, cava=0., **q): self.T.linha(self.p(pts), np.asarray(w) * self.k if np.ndim(w) else w * self.k, self._cor(cor), cava, **q)
    def risco(self, a, w, cor, cava=.6): self.T.risco(self.p(a), w * self.k, cor, cava)
    def mancha(self, a, cor, alfa=1.): self.T.mancha(self.p(a), self._cor(cor), alfa)
    def dentro(self, a): return self.T.dentro(self.p(a))
    def em(self, x, y, k=1., g=0., vira=False):
        q = self.p([(x, y)])[0]; L = Lugar(self.T, q[0], q[1], self.k * k, self.g + (-g if self.v else g), self.v ^ vira); L.z0 = self.z0; return L


cv = lambda pts, n=8: mo.curva(pts, n, True)                        # (a closed outline through points)
ab = lambda pts, n=8: mo.curva(pts, n)                              # (an open line)
def bola(x, y, r, r2=None, g=0., n=28): t = np.arange(n) * 2 * pi / n; r2 = r if r2 is None else r2; return mo.poe(np.stack([np.cos(t) * r, np.sin(t) * r2], 1), x, y, g)
def caixa(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def une(*ps):
    q = None
    for a in ps: a = a if isinstance(a, skia.Path) else mo.via(a, True); q = a if q is None else skia.Op(q, a, skia.PathOp.kUnion_PathOp)
    return q


# ------------------------------ feathers and scales ------------------------------
def pena(L, b, a, comp, larg, cor, z=.004, curva_=0., linha=(.006, TINTA), ponta=None, raque=None, ponta_de=.72, **q):
    """One feather from its root: a ribbon with a round end, its tip of another colour, its shaft."""
    t = np.linspace(0, 1, 14); an = a + curva_ * t; P = np.stack([b[0] + np.concatenate([[0], np.cumsum(np.cos(an[1:]))]) * comp / 13, b[1] + np.concatenate([[0], np.cumsum(np.sin(an[1:]))]) * comp / 13], 1); W = lambda u: larg * (.55 + .45 * min(1, u * 3)) * max(1 - (max(0, u - .82) / .18) ** 2, 0) ** .5 + larg * .02
    f = mo.fita(P, W, (0, 0)); L.forma(f, cor, z, linha=None, **q)
    if ponta: k = int(13 * ponta_de); L.mancha(mo.fita(P[k:], [W(u) for u in t[k:]], (0, 0)), ponta)
    if raque: L.linha(P[:12], [larg * .13, larg * .05], raque)
    if linha: L.risco(f, *linha)
    return P


def asa(L, S, W, T, a, comp, n=(7, 8), cores=None, z=.006, larg=1., linha=(.006, TINTA), fino=True, curva_=(.0, -.12)):
    """A wing: its arm from the shoulder S to the wrist W, its hand to T; the quills swing from angle a[0] at the body to a[1] at the
    tip, comp their lengths (body, wrist, tip); two rows of coverts, then scales over the arm. cores: rem (a list, in turn), ponta, cob, cob2, braco, fio."""
    c = dict(dict(rem=[AZUL2, TURQ], ponta=PRETO, cob=[VERM], cob2=[OCRE], braco=TURQ, fio=OURO, raque=None), **(cores or {})); S, W, T = (np.array(q, float) for q in (S, W, T)); N = n[0] + n[1]; arc = lambda f: (S + (W - S) * f / .55) if f < .55 else W + (T - W) * (f - .55) / .45; f_ = np.concatenate([np.linspace(.02, .55, n[0], endpoint=False), np.linspace(.55, 1, n[1])]); A = lambda f: a[0] + (a[1] - a[0]) * (f ** 1.15); K = lambda f, e=1.: np.interp(f, [0, .55, .85, 1], [comp[0], comp[1], comp[2], comp[2] * .86]) * e
    esp = (np.linalg.norm(W - S) + np.linalg.norm(T - W)) / N; lg = lambda f: esp * larg * (1.15 + .9 * np.interp(f, [0, .5, 1], [.45, .30, .55]))
    for i in range(N - 1, -1, -1): f = f_[i]; pena(L, arc(f), A(f), K(f), lg(f), c['rem'][i % len(c['rem'])], z + (N - i) * .00025, curva_[0] + (curva_[1] - curva_[0]) * f, linha, c['ponta'], c['raque'] if fino else None)
    for i in range(N - 1, -1, -1): f = f_[i]; pena(L, arc(f), A(f) * .97 + .03 * a[0], K(f, .50), lg(f) * 1.05, c['cob'][i % len(c['cob'])], z + .0045 + (N - i) * .0002, 0., linha, c.get('ponta1'), None, c.get('ponta1_de', .66))
    m = int(N * 1.3)
    for i in range(m - 1, -1, -1): f = (i + .3) / m; pena(L, arc(f), A(f) * .95 + .05 * a[0], K(f, .29), esp * larg * 1.25, c['cob2'][i % len(c['cob2'])], z + .008 + (m - i) * .0002, 0., linha)
    e = np.linalg.norm(W - S) * .16 * larg; sp = np.array([S, S * .45 + W * .55 + (W - S)[::-1] * [-.05, .05], W, W * .4 + T * .6, T]); f = mo.fita(ab(sp, 8), [e * 1.7, e * 1.5, e * 1.25, e * .9, e * .62]); L.forma(f, c['braco'], z + .012, .003, .012, linha=linha)
    if fino:
        with L.dentro(f): escama_linha(L, sp, e * 1.8, e * .42, c['fio'], linha[0] * .7)


def escama_linha(L, sp, larg, passo, cor, w):
    """Small scales running along a line, in rows: only their edges."""
    P = ab(sp, 10); d = np.gradient(P, axis=0); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); n = max(2, int(s[-1] / passo)); k = max(1, int(larg / passo / 1.1))
    for i in range(n):
        u = (i + .5) / n * s[-1]; c = np.array([np.interp(u, s, P[:, j]) for j in (0, 1)]); t = atan2(np.interp(u, s, d[:, 1]), np.interp(u, s, d[:, 0]))
        for j in range(-k, k + 1): o = c + np.array([-sin(t), cos(t)]) * (j + .5 * (i % 2)) * passo * 1.05; q = np.linspace(-1.35, 1.35, 7) + t; L.linha(np.stack([o[0] + np.cos(q) * passo * .55, o[1] + np.sin(q) * passo * .55], 1), w, cor)


def escamas_em(L, dentro, box, passo, cor, w, sent=1, alt=.8, alfa=1.):
    """Scales over an area, each row half a step from the last: their edges (sent: which way they lie, +1 to the left)."""
    x0, y0, x1, y1 = box; q = np.linspace(-1.5, 1.5, 8)
    with L.dentro(dentro):
        for i in range(int((x1 - x0) / (passo * alt)) + 2):
            for j in range(int((y1 - y0) / passo) + 2): cx, cy = x0 + i * passo * alt, y0 + (j + .5 * (i % 2)) * passo; L.linha(np.stack([cx - sent * np.cos(q) * passo * .5, cy + np.sin(q) * passo * .55], 1), w, cor, alfa=alfa)


# ------------------------------ the birds ------------------------------
ESPECIE = {   # head, collar (or None), breast, belly, back, wing (coverts …), tail, beak, legs
    'arrabio': dict(cab='#7b4128', col=GESSO, peito='#f1e7d2', ventre='#e9dcc0', dorso='#9fb0b4', cauda=PRETO, bico='#46505a', pata='#5a5f63', risca='#5b6f78', asa=dict(rem=['#8fa9ad', '#c9d3cd'], ponta='#2c2a2c', cob=[GESSO], cob2=['#7e9aa3'], braco='#a9bcbd', fio='#4c5f69')),
    'marreco': dict(cab='#a4552f', col='#2f6f5a', peito='#e8c99a', ventre='#f1e7d2', dorso='#b48a58', cauda='#6e4a2c', bico='#3b3431', pata='#c4743a', risca='#7a4a2a', asa=dict(rem=['#4f7f6a', '#2f5f7f'], ponta='#2c2320', cob=['#e6c27a'], cob2=['#b1663c'], braco='#c89a62', fio='#7a4a2a')),
    'ganso': dict(cab='#d9b98a', col='#8f3f28', peito='#d99a6a', ventre='#efe1c6', dorso='#a9764e', cauda='#33261f', bico='#c25a4a', pata='#c8583f', risca='#7a4429', asa=dict(rem=['#3d3a40', '#5a7f86'], ponta='#201b1c', cob=['#efe6d0'], cob2=['#a4552f'], braco='#c08a5a', fio='#6e3d26')),
    'azul': dict(cab=AZUL, col=OCRE, peito=TURQ, ventre='#dfe3cf', dorso=AZUL2, cauda=AZUL, bico='#d08a35', pata='#c4743a', risca='#19305e', asa=dict(rem=[AZUL, AZUL2], ponta='#16223f', cob=[TURQ], cob2=[OCRE], braco=AZUL2, fio='#d9c68c')),
    'branca': dict(cab='#f1ead8', col=None, peito='#f1ead8', ventre='#f1ead8', dorso='#e2dac6', cauda='#cfc5ae', bico='#33302e', pata='#2f2b2a', risca='#a99b80', asa=dict(rem=['#eee6d3', '#ddd3bd'], ponta='#8f8877', cob=['#f3ecda'], cob2=['#e6dcc6'], braco='#efe7d5', fio='#a99b80')),
}
LN = (.011, TINTA)


def _olho(L, x, y, r, iris='#c8792f', cor='#f3e8c9'):
    """The eye as they drew it: from the front, on a face seen from the side."""
    L.mancha(bola(x, y, r * 1.5, r * 1.15), cor); L.mancha(bola(x, y, r * .92), iris); L.mancha(bola(x + r * .1, y, r * .5), '#17110f'); L.linha(ab([(x - r * 1.8, y - r * .1), (x - r * .6, y + r * 1.15), (x + r * .9, y + r * 1.05), (x + r * 1.9, y - r * .2)]), r * .45, TINTA)


def voa(L, esp='arrabio', jeito='sobe', fino=True):
    """A duck or a goose on the wing: neck out, feet trailing. jeito: 'sobe' (both wings high), 'bate' (on the downstroke), 'plana' (one up, one down)."""
    e = ESPECIE[esp]; A = dict(cores=e['asa'], fino=fino, linha=(.009, TINTA)); esc = {k: ([mix(c, '#4a4038', .28) for c in v] if isinstance(v, list) else mix(v, '#4a4038', .28)) for k, v in e['asa'].items() if v}
    longe = dict(sobe=((.10, .05), (.26, .33), (.34, .60), (2.95, 1.95), (.30, .40, .42)), bate=((.10, .05), (.30, .22), (.46, .40), (2.9, 1.75), (.30, .36, .40)), plana=((.10, .05), (.28, .30), (.40, .56), (2.95, 1.9), (.30, .38, .42)))[jeito]
    perto = dict(sobe=((.04, .03), (.10, .36), (.02, .66), (3.25, 2.10), (.32, .42, .46)), bate=((.04, .03), (.16, -.26), (.02, -.52), (3.05, 4.25), (.32, .40, .42)), plana=((.04, .03), (.02, .34), (-.12, .60), (3.35, 2.25), (.32, .42, .46)))[jeito]
    asa(L, *longe, n=(5, 7), z=.002, **dict(A, cores=esc))
    for y in (0, -.03): L.linha(ab([(-.18, -.04 + y), (-.34, -.055 + y), (-.47, -.05 + y)]), .018, e['pata']); L.mancha(cv([(-.45, -.045 + y), (-.55, -.02 + y), (-.60, -.045 + y), (-.55, -.075 + y)], 4), e['pata']); L.risco(cv([(-.45, -.045 + y), (-.55, -.02 + y), (-.60, -.045 + y), (-.55, -.075 + y)], 4), .006, TINTA)
    if esp == 'arrabio': cd = [(-.24, .05), (-.44, .050), (-.68, .075), (-.46, .015), (-.26, -.03)]
    else: cd = [(-.24, .06), (-.40, .085), (-.52, .075), (-.50, .015), (-.40, -.02), (-.26, -.035)]
    L.forma(cv(cd, 6), e['cauda'], .004, linha=LN)
    corpo = cv([(.545, .125), (.505, .150), (.46, .135), (.40, .098), (.27, .080), (.05, .090), (-.16, .070), (-.30, .045), (-.36, .015), (-.27, -.040), (-.08, -.098), (.13, -.095), (.27, -.040), (.385, .025), (.47, .052), (.54, .072)])
    L.forma(corpo, (e['dorso'], e['ventre'], (0, .06), (0, -.05)), .007, .006, .03, linha=None)
    with L.dentro(corpo):
        L.mancha(cv([(.20, .12), (.30, .10), (.42, .10), (.42, .0), (.24, -.09), (.08, -.12), (.10, -.02)], 6), e['peito']); L.mancha(caixa(.375, -.1, .7, .3), e['cab'])
        if e['col']: L.mancha([(.335, -.1), (.375, -.1), (.385, .3), (.345, .3)], e['col'])
        if fino:
            for i in range(9):
                for j in range(3): x, y = -.24 + i * .052 + (j % 2) * .026, .055 - j * .030; L.linha([(x + .018, y + .010), (x, y), (x + .018, y - .010)], .0045, e['risca'])
            for i in range(7): x = .17 + i * .022; L.linha([(x, -.055 + i * .006), (x + .010, -.035 + i * .006)], .005, e['risca'], alfa=.7)
    L.risco(corpo, *LN)
    bi = cv([(.53, .128), (.58, .112), (.645, .100), (.665, .085), (.64, .072), (.59, .068), (.53, .070)], 5); L.forma(bi, e['bico'], .008, linha=(.008, TINTA)); L.linha([(.545, .090), (.65, .086)], .005, TINTA); _olho(L, .495, .112, .0135)
    asa(L, *perto, n=(6, 8), z=.010, **A)


def pousa(L, esp='marreco', jeito='nada', fino=True, cab=0.):
    """A duck at rest: afloat ('nada'), afoot ('anda'), feeding with its neck down ('come')."""
    e = ESPECIE[esp]
    if jeito != 'nada':
        for x, d in ((-.02, -.05), (.10, .06)): L.linha(ab([(x, .02), (x + d * .3, -.08), (x + d, -.17)]), .022, e['pata']); L.forma(cv([(x + d - .015, -.16), (x + d + .06, -.175), (x + d + .115, -.20), (x + d + .02, -.205), (x + d - .03, -.20)], 5), e['pata'], .004, linha=(.007, TINTA))
    if esp == 'arrabio': L.forma(cv([(-.26, .19), (-.44, .27), (-.66, .37), (-.46, .19), (-.32, .10)], 6), e['cauda'], .004, linha=LN)
    if jeito == 'come': pes = [(.30, .20), (.42, .25), (.52, .20), (.555, .08), (.57, .01)]; cb = (.585, -.055, -1.15)
    else: pes = [(.26, .14), (.335, .25), (.325, .36), (.355, .43)]; cb = (.40, .455, cab)
    corpo = une(cv([(.30, .22), (.12, .245), (-.10, .235), (-.30, .205), (-.50, .27), (-.45, .13), (-.30, .02), (-.04, -.035), (.20, -.01), (.33, .07), (.355, .16)]), mo.fita(ab(pes), [.20, .155, .115, .10, .10])); c = cb
    hd = L.em(c[0], c[1], 1., c[2]); L.forma(corpo, (e['dorso'], e['ventre'], (0, .19), (0, .02)), .007, .006, .03, linha=None)
    with L.dentro(corpo):
        L.mancha(cv([(.18, .3), (.42, .28), (.42, .0), (.20, -.05), (.12, .08)], 6), e['peito']); L.mancha(mo.fita(ab(pes[1:]), .2), e['cab'])
        if e['col']: q = ab(pes); i = int(len(q) * .42); L.mancha(mo.fita(q[i:i + 3], .22, (0, 0)), e['col'])
        if fino:
            for i in range(8): x = .14 + (i % 4) * .045; y = .02 + (i // 4) * .05; L.linha([(x + .012, y + .012), (x, y), (x + .016, y - .006)], .0045, e['risca'], alfa=.8)
            for i in range(9): x = -.34 + i * .055; L.linha([(x, .045 - .005 * i), (x + .022, .032 - .005 * i)], .0045, e['risca'], alfa=.7)
    L.risco(corpo, *LN); cb_ = cv([(.075, .02), (.045, .055), (-.01, .068), (-.06, .045), (-.075, -.01), (-.05, -.055), (.0, -.06), (.055, -.045), (.08, -.015)]); hd.forma(cb_, e['cab'], .008, .005, .03, linha=LN); hd.mancha(cv([(-.05, .03), (-.06, -.02), (-.045, -.075), (.0, -.075), (.02, -.05)], 5), e['cab'])
    bi = cv([(.066, .024), (.12, .004), (.18, -.010), (.205, -.026), (.175, -.040), (.12, -.040), (.066, -.036)], 5); hd.forma(bi, e['bico'], .009, linha=(.008, TINTA)); hd.linha([(.075, -.012), (.185, -.024)], .005, TINTA); _olho(hd, .022, .012, .014)
    # the folded wing: scales at the shoulder, two bars, the long quills crossing over the tail
    w = cv([(.215, .185), (.10, .235), (-.10, .232), (-.30, .225), (-.44, .215), (-.30, .135), (-.12, .070), (.08, .062), (.20, .105)]); q = e['asa']; L.forma(w, q['braco'], .012, .003, .014, linha=None)
    with L.dentro(w):
        for i in range(5): y = .215 - i * .032; L.mancha(mo.fita([(-.03 + i * .012, y - .01), (-.24, y + .010), (-.50, y + .022)], .032, (0, 0)), q['rem'][i % 2]); L.linha([(-.03 + i * .012, y - .026), (-.24, y - .006), (-.50, y + .006)], .006, TINTA)
        L.mancha(mo.fita([(-.02, .28), (-.055, .15), (.0, .02)], .055, (0, 0)), q['cob'][0]); L.mancha(mo.fita([(.03, .28), (-.005, .15), (.05, .02)], .040, (0, 0)), q['cob2'][0])
        for x in (.0, -.045, -.085): L.linha([(x + .01, .28), (x - .022, .15), (x + .03, .02)], .006, TINTA)
        if fino: escamas_em(L, w, (.045, .04, .24, .26), .034, q['fio'], .0055, 1)
    L.risco(w, *LN)


def garca(L, jeito='para', fino=True, cor='branca'):
    """A heron a unit high: one foot before the other in the water, the neck in its long curve; 'pesca': stooping."""
    A = dict(branca=('#f1ead8', '#d5cab2', '#8c7f69'), cinza=('#b9c4c4', '#7d9097', '#46565f'), rubra=('#b5674a', '#8f4a33', '#5a2a1e'))[cor]; pt = '#3b3330' if cor != 'cinza' else '#a9823f'
    for P, d in (([(-.06, .46), (-.045, .25), (-.075, .02)], 0), ([(.0, .46), (.045, .27), (.085, .02)], 0)):
        L.linha(P, [.026, .018, .016], pt); x, y = P[-1]; L.linha(P[1:2] + [(P[1][0] + .001, P[1][1] - .001)], .026, pt)
        for a in (-.08, .0, .07): L.linha([(x, y), (x + a + .02, y - .022)], [.014, .006], pt)
    for i, c in ((0, A[1]), (1, A[2])): L.forma(cv([(-.20, .50 - i * .03), (-.36, .40 - i * .02), (-.42, .345 - i * .02), (-.30, .38 - i * .03), (-.14, .42)], 5), c, .004, linha=(.007, TINTA))
    if jeito == 'pesca': N = [(.08, .52), (.19, .60), (.27, .56), (.27, .45), (.33, .385)]; h = (.355, .365, -.75)
    else: N = [(.06, .55), (.155, .60), (.165, .685), (.105, .765), (.105, .85), (.165, .905)]; h = (.185, .912, -.06)
    corpo = une(cv([(.13, .60), (.02, .635), (-.12, .585), (-.26, .485), (-.30, .435), (-.16, .425), (.0, .43), (.11, .485)]), mo.fita(ab(N), [.15, .115, .070, .050, .046, .050])); L.forma(corpo, (A[0], A[1], (0, .58), (0, .43)), .007, .006, .025, linha=None)
    if fino:
        with L.dentro(corpo):
            q = ab(N)
            for i in range(6, len(q) - 2, 3): L.linha([q[i] + (.0, -.004), q[i + 1] + (.004, -.012)], .006, A[2], alfa=.7)
    L.risco(corpo, .009, TINTA); w = cv([(.08, .575), (-.04, .600), (-.18, .535), (-.36, .415), (-.20, .435), (-.04, .465), (.05, .505)]); L.forma(w, A[0] if cor == 'branca' else A[1], .011, .003, .012, linha=None)
    with L.dentro(w):
        for i in range(6): L.linha(ab([(-.02 - i * .012, .60 - i * .027), (-.16, .52 - i * .022), (-.38, .405 - i * .012)]), .0055, A[2])
        escamas_em(L, w, (-.02, .45, .09, .61), .034, A[2], .005, 1)
    L.risco(w, .009, TINTA); hd = L.em(h[0], h[1], 1., h[2])
    for k in range(2): hd.linha(ab([(-.02, .018), (-.09, .012 - k * .02), (-.17, -.035 - k * .03)]), [.014, .010, .003], A[2] if cor != 'cinza' else '#26282c')
    hd.forma(cv([(.045, .012), (.0, .032), (-.045, .018), (-.05, -.014), (-.01, -.026), (.04, -.016)], 6), A[0], .008, linha=(.008, TINTA)); hd.forma([(.036, .014), (.13, .000), (.245, -.012), (.13, -.018), (.038, -.018)], '#d9a441' if cor != 'branca' else '#3a3430', .009, linha=(.006, TINTA)); hd.linha([(.05, -.004), (.23, -.012)], .004, TINTA); _olho(hd, .010, .004, .0105)


def ibis(L, fino=True, cor='#8f3a24'):
    for P in ([(-.05, .40), (-.03, .22), (-.07, .01)], [(.02, .40), (.06, .24), (.09, .01)]):
        L.linha(P, [.024, .017, .016], '#c4583c'); x, y = P[-1]
        for a in (-.07, .0, .06): L.linha([(x, y), (x + a + .02, y - .018)], [.014, .006], '#c4583c')
    N = [(.09, .53), (.19, .585), (.205, .67), (.18, .745)]; L.forma(cv([(-.18, .50), (-.33, .40), (-.38, .32), (-.26, .35), (-.10, .40)], 5), PRETO, .004, linha=(.007, TINTA)); corpo = une(cv([(.16, .56), (.03, .60), (-.12, .555), (-.27, .45), (-.29, .39), (-.14, .37), (.03, .375), (.14, .45)]), mo.fita(ab(N), [.15, .10, .062, .060])); L.forma(corpo, (cor, mix(cor, '#d99a6a', .5), (0, .55), (0, .38)), .007, .006, .025, linha=(.009, TINTA))
    w = cv([(.10, .55), (-.03, .575), (-.17, .51), (-.35, .375), (-.20, .40), (-.04, .42), (.07, .47)]); L.forma(w, mix(cor, '#2f5f5a', .55), .011, .003, .012)
    with L.dentro(w):
        for i in range(6): L.linha(ab([(-.02 - i * .012, .575 - i * .026), (-.15, .50 - i * .022), (-.37, .365 - i * .012)]), .0055, '#d9a441')
    L.risco(w, .009, TINTA); hd = L.em(.20, .775); hd.forma(cv([(.045, .01), (.0, .036), (-.045, .016), (-.045, -.022), (-.005, -.032), (.04, -.018)], 6), cor, .008, linha=(.008, TINTA)); hd.forma(mo.fita(ab([(.03, -.002), (.12, -.012), (.20, -.055), (.245, -.13)]), [.030, .024, .017, .008]), '#3a2f2b', .009, linha=(.005, TINTA)); _olho(hd, .006, .006, .0105)


# ------------------------------ fish, butterflies, the cat ------------------------------
def peixe(L, tipo='tilapia', fino=True):
    """A fish a unit long: the deep one with its long fin, the slender one, the whiskered one."""
    q = dict(tilapia=dict(c=[(.50, .0), (.40, .115), (.22, .205), (.02, .225), (-.18, .160), (-.34, .065), (-.40, .045), (-.40, -.045), (-.34, -.06), (-.18, -.15), (.02, -.21), (.24, -.175), (.42, -.075)], cor=('#6f8f86', '#e3c79a'), nad='#a4452c', ris='#33504e', dorso=[(.26, .19), (.20, .275), (.0, .300), (-.20, .245), (-.33, .145), (-.30, .08), (.0, .20)]),
             tainha=dict(c=[(.50, .0), (.38, .070), (.15, .110), (-.10, .095), (-.32, .045), (-.40, .032), (-.40, -.032), (-.30, -.045), (-.08, -.095), (.15, -.105), (.38, -.060)], cor=('#7f9aa8', '#efe3c8'), nad='#c98a3c', ris='#3f5a68', dorso=[(.12, .10), (.04, .20), (-.06, .205), (-.10, .09)]),
             bagre=dict(c=[(.48, -.01), (.40, .080), (.22, .130), (.0, .120), (-.22, .070), (-.38, .035), (-.38, -.035), (-.20, -.085), (.05, -.125), (.30, -.110), (.45, -.055)], cor=('#b58a58', '#ecdcb8'), nad='#7a4a2c', ris='#6a4226', dorso=[(.20, .12), (.12, .26), (.02, .20), (-.02, .11)]))[tipo]
    B = cv(q['c']); n_ = q['nad']; rab = cv([(-.37, .035), (-.47, .115), (-.60, .175), (-.545, .055), (-.53, .0), (-.545, -.055), (-.60, -.175), (-.47, -.115), (-.37, -.035)], 5); L.forma(rab, n_, .003, linha=LN)
    dr = cv(q['dorso'], 6); L.forma(dr, n_, .003, linha=LN)
    for P in ([(.12, -.17), (.02, -.27), (-.10, -.25), (-.05, -.15)], [(-.14, -.13), (-.22, -.22), (-.32, -.17), (-.27, -.07)]) if tipo == 'tilapia' else ([(.10, -.09), (.02, -.17), (-.07, -.15), (-.04, -.08)], [(-.16, -.07), (-.23, -.13), (-.30, -.09), (-.27, -.04)]): L.forma(cv(P, 5), n_, .003, linha=LN)
    if fino:
        with L.dentro(une(rab, dr)):
            for i in range(9): y = -.16 + i * .04; L.linha([(-.36, y * .22), (-.62, y)], .006, mix(n_, '#2a1a14', .5))
            for i in range(14): x = .24 - i * .045; L.linha([(x + .03, .08), (x - .03, .32)], .006, mix(n_, '#2a1a14', .5))
    L.forma(B, (*q['cor'], (0, .13), (0, -.13)), .007, .007, .035)
    if fino:
        if tipo != 'bagre': escamas_em(L, B, (-.42, -.24, .24, .24), .046 if tipo == 'tilapia' else .036, q['ris'], .0065, -1, .9, .85)
        else:
            with L.dentro(B):
                for i in range(26): a, b = L.T.rng.uniform(-.35, .25), L.T.rng.uniform(-.04, .11); L.mancha(bola(a, b, .011, .008), q['ris'], .7)
    L.linha(ab([(.31, .15 if tipo == 'tilapia' else .09), (.255, .03), (.30, -.12 if tipo == 'tilapia' else -.08)]), .010, TINTA, .5); L.mancha(cv([(.20, .0), (.12, .055), (.05, .05), (.09, .0), (.05, -.05), (.12, -.045)], 5), n_); L.risco(cv([(.20, .0), (.12, .055), (.05, .05), (.09, .0), (.05, -.05), (.12, -.045)], 5), .006, TINTA)
    L.risco(B, *LN); L.linha([(.495, -.004), (.445, -.022)], .008, TINTA); _olho(L, .385, .028, .017)
    if tipo == 'bagre':
        for d in (-.10, -.16, .02): L.linha(ab([(.45, -.04), (.52, -.05 + d * .4), (.60, d)]), [.010, .004], TINTA)


def borboleta(L, c1='#c4693a', c2='#e6c27a'):
    for s, g, k, c in ((1, .55, 1., c1), (1, 2.35, .92, c1), (1, -.45, .72, c2), (1, 3.55, .66, c2)):
        q = L.em(0, 0, k, g); w = cv([(.05, .0), (.30, .16), (.52, .14), (.55, -.02), (.36, -.13), (.14, -.10)], 6); q.forma(w, c, .003, linha=(.03, TINTA)); q.mancha(bola(.40, .03, .055), GESSO); q.mancha(bola(.40, .03, .026), TINTA)
    L.forma(mo.fita([(.0, .22), (.0, .0), (.0, -.30)], [.05, .075, .03]), '#4a3024', .005, linha=(.015, TINTA))
    for s in (-1, 1): L.linha(ab([(.0, .2), (.05 * s, .36), (.15 * s, .42)]), .014, TINTA)


def libelula(L):
    for y, g in ((.05, .28), (.05, 2.86), (-.04, -.22), (-.04, 3.36)): q = L.em(0, y, 1., g); w = cv([(.03, .02), (.30, .075), (.56, .055), (.58, .0), (.30, -.03)], 6); q.forma(w, '#cfe0d2', .002, linha=(.014, '#3f6a66')); q.linha([(.05, .01), (.54, .03)], .010, '#3f6a66')
    L.forma(mo.fita([(.0, .20), (.0, .05), (.0, -.10), (.0, -.62)], [.085, .10, .05, .04]), TURQ, .005, linha=(.014, TINTA))


def gato(L, fino=True):
    """The cat among the reeds, a unit from breast to rump: on three feet, one forepaw lifted, its eyes on the birds."""
    PEL, SOM, RIS, VEN = '#dcbb85', '#b28a55', '#553420', '#f2e5c6'
    perna = lambda P, W: mo.fita(ab(P, 7), W); pata = lambda x, y: cv([(x - .05, y + .035), (x + .02, y + .045), (x + .075, y + .018), (x + .078, y - .012), (x, y - .020), (x - .05, y - .012)], 5)
    cauda = mo.fita(ab([(-.40, .36), (-.56, .34), (-.68, .44), (-.66, .62), (-.53, .70), (-.46, .63)], 8), [.075, .062, .056, .054, .050, .036]); L.forma(cauda, PEL, .004, linha=LN)
    with L.dentro(cauda):
        q = ab([(-.40, .36), (-.56, .34), (-.68, .44), (-.66, .62), (-.53, .70), (-.46, .63)], 8); t = np.gradient(q, axis=0); t /= np.hypot(*t.T)[:, None]
        for i in range(4, len(q), 4): n = np.array([-t[i, 1], t[i, 0]]); L.linha([q[i] - n * .05, q[i] + n * .05], .017, RIS)
    for f in (une(perna([(-.24, .30), (-.13, .17), (-.24, .085), (-.17, .015)], [.16, .10, .055, .05]), pata(-.14, .0)), une(perna([(.26, .30), (.33, .17), (.37, .06), (.405, .01)], [.13, .075, .052, .05]), pata(.43, -.0))): L.forma(f, SOM, .004, linha=LN)
    tr = perna([(-.33, .34), (-.21, .17), (-.375, .085), (-.33, .015)], [.23, .14, .062, .055]); fr = perna([(.24, .34), (.40, .235), (.50, .30), (.585, .365)], [.15, .092, .066, .058])
    cab = cv([(.700, .610), (.675, .572), (.630, .553), (.56, .540), (.49, .560), (.445, .625), (.452, .700), (.462, .770), (.468, .822), (.505, .785), (.538, .738), (.575, .722), (.625, .690), (.672, .650)], 7)
    corpo = une(mo.fita(ab([(-.37, .33), (-.18, .385), (.06, .365), (.24, .39), (.37, .47)], 8), [.20, .285, .245, .275, .20]), mo.fita(ab([(.30, .44), (.44, .54), (.53, .63)], 8), [.22, .17, .15]), tr, pata(-.295, .0), fr, pata(.615, .375), cab)
    L.forma(corpo, (PEL, VEN, (0, .42), (0, .22)), .009, .008, .04)
    with L.dentro(corpo):
        L.mancha(perna([(-.33, .36), (-.21, .17), (-.375, .085), (-.33, .015)], [.20, .13, .05, .05]), PEL, .8); L.mancha(cv([(.70, .60), (.66, .545), (.56, .53), (.52, .57), (.60, .60)], 5), VEN)
        for i, x in enumerate(np.linspace(-.40, .28, 12)): y = .47 + .015 * sin(i * 2.1) + (.02 if x > .1 else 0); L.linha(ab([(x + .02, y + .05), (x + .005, y - .04), (x - .03 + .012 * (i % 2), y - .125 - .03 * (i % 3))], 5), [.012, .022, .015, .003], RIS)
        for P in ([(-.30, .27), (-.18, .235)], [(-.31, .20), (-.17, .185)], [(-.33, .14), (-.22, .125)], [(-.42, .115), (-.32, .085)], [(.34, .335), (.36, .235)], [(.42, .32), (.44, .225)], [(.49, .345), (.52, .265)], [(.33, .56), (.42, .47)], [(.38, .61), (.47, .52)]): L.linha(P, [.004, .018, .004], RIS)
        for P in ([(.47, .67), (.53, .655), (.575, .665)], [(.475, .635), (.53, .615), (.585, .632)], [(.545, .725), (.555, .69)], [(.575, .715), (.58, .68)]): L.linha(ab(P, 4), .011, RIS)
        L.mancha(cv([(.468, .80), (.482, .775), (.508, .74), (.478, .715), (.468, .74)], 5), '#b5674a')
    L.linha(ab([(-.24, .44), (-.13, .33), (-.145, .20), (-.20, .16)], 6), .010, TINTA, .5); L.linha(ab([(.165, .42), (.19, .32), (.27, .262)], 6), .009, TINTA, .5); L.risco(corpo, .012, TINTA)
    _olho(L, .612, .650, .019, '#4f7d3c', '#e8dc9a'); L.mancha(cv([(.705, .615), (.690, .635), (.672, .622), (.685, .598)], 4), '#8f4a38'); L.linha(ab([(.685, .600), (.655, .583), (.62, .585)], 4), .007, TINTA)
    for a in (-.02, .012, .045): L.linha([(.665, .597), (.80, .585 + a * 1.6)], [.005, .002], '#f3e8c9')
    for x, y in ((-.27, .0), (-.245, .002), (.65, .385), (.672, .378)): L.linha([(x, y + .012), (x + .012, y - .012)], .006, TINTA)


# ------------------------------ the plants of the marsh ------------------------------
def papiro(T, x, y0, y1, r, tomba=0., perto=1., aberto=1., seed=0, z=.002):
    """A stalk of papyrus: three-sided, thin at the top, and its umbel — a fan of threads out of green bracts. perto: 0 far (pale, plain) to 1 near."""
    g = np.random.default_rng(seed); far = lambda c: mix(c, '#bcae84', .62 * (1 - perto)); w = r * .17 * (.9 + .3 * perto); t = np.linspace(0, 1, 16); bal = g.normal(0, .02); P = np.stack([x + tomba * t ** 1.8 + bal * np.sin(t * pi), y0 + (y1 - y0) * t], 1); a = atan2(P[-1, 1] - P[-3, 1], P[-1, 0] - P[-3, 0]); vd = mix(VERDE, ('#5d8a4a', '#2f6a55', '#7a944c')[int(g.integers(3))], .45); f = mo.fita(P, [w, w * .92, w * .62], (0, 0))
    T.forma(f, far(vd), z, .003, w * .5, linha=(.0045 * perto + .001, far('#22382a')) if perto > .3 else None, tom=g.normal(0, .06)); T.linha(P + [w * .16, 0], [w * .20, w * .16, w * .06], far('#a9bd72'), alfa=.85)
    if perto > .3: T.linha(P - [w * .24, 0], [w * .07, w * .05, w * .03], far('#24452f'), alfa=.8)
    umbela(T, P[-1, 0], P[-1, 1], r, a - pi / 2, perto, aberto, z, g); return P


def umbela(T, x, y, r, a, perto=1., aberto=1., z=.002, g=None):
    """The papyrus' head: a fan of threads out of green bracts."""
    g = g or np.random.default_rng(5); far = lambda c: mix(c, '#c9c08e', .62 * (1 - perto)); L = T.em(x, y, r, a); L.z0 = z; ab_ = .95 * aberto; R = 1.0
    A = np.linspace(-ab_, ab_, 25); arco = np.stack([np.sin(A) * R, np.cos(A) * R * (1.02 - .10 * (A / ab_) ** 2)], 1); lad = lambda s: mo.bez((s * .07, .0), (s * .12, .28), (s * sin(ab_) * .55, cos(ab_) * .60 + .1), (s * sin(ab_) * R, cos(ab_) * R * .92), 10); fan = np.vstack([lad(-1), arco[1:-1], lad(1)[::-1]])
    L.forma(fan, (far('#3c7348'), far('#b9b85c'), (0, .12), (0, 1.0)), .003, .006, .06 * r, linha=None)
    with L.dentro(fan):
        n = 21 if perto > .3 else 11
        for i in range(n):
            q = -1 + 2 * (i + .5) / n; an = q * ab_ + g.normal(0, .012); b = mo.bez((q * .05, .03), (q * .10, .35), (sin(an) * .66, cos(an) * .62), (sin(an) * 1.02, cos(an) * 1.02), 8); L.linha(b, [.030, .020, .012], far('#234a34'), .25 if perto > .3 else 0, alfa=.85)
            if perto > .3 and i % 2: L.linha(b + [.022, 0], [.004, .018, .012], far('#d6cf7c'), alfa=.7)
        for i in range(n): q = -ab_ + 2 * ab_ * (i + .5) / n; e = 1.0 - .10 * (q / ab_) ** 2; L.mancha(bola(sin(q) * e * .95, cos(q) * e * .95, .040, .058, -q), far('#a65a34'), .9)
    for q in np.linspace(-.80, .80, 5)[[0, 4, 1, 3, 2]]:
        s = np.linspace(0, 1, 9); d = q * aberto; b = mo.bez((d * .06, -.03), (d * .20, .12), (d * .42, .24), (d * .52, .47 - abs(d) * .16), 9); L.forma(mo.fita(b, [.075, .115, .090, .010], (0, 0)), (far('#2f6242'), far('#7fa25a'), (0, 0), (0, .5)), .007, .003, .02 * r, linha=(.016, far('#22382a')) if perto > .3 else None)
    if perto > .3: L.risco(fan, .012, '#2c3f2a', .35); L.linha([(-.075, .0), (.075, .0)], .045, '#a4452c'); L.linha([(-.07, -.05), (.07, -.05)], .026, OCRE)


def lotus(L, cor='azul', n=9, aberto=1., fino=True):
    """The lotus from its side, a unit high: pointed petals in two ranks, the green sepals before them."""
    a, b = dict(azul=('#e9e3cf', '#3b63a0'), branco=('#dfe3c4', '#f1ead6'), rosa=('#efdcc0', '#b9604e'))[cor]; A = 1.15 * aberto
    def pet(g, comp, larg, c0, c1, z): q = L.em(0, 0, 1., g); f = mo.fita([(0, 0), (0, comp * .35), (0, comp * .70), (0, comp)], [larg * .45, larg, larg * .86, .004], (0, 0)); P = mo.curva([(0, 0), (larg * .5, comp * .42), (larg * .36, comp * .76), (0, comp), (-larg * .36, comp * .76), (-larg * .5, comp * .42)], 6, True); q.forma(P, (c0, c1, (0, comp * .15), (0, comp)), z, .003, .02 * L.k, linha=(.018, '#1d2a4a' if cor == 'azul' else '#6a4a34')); return fino and q.linha([(0, comp * .2), (0, comp * .82)], [.012, .004], mix(c1, '#1d2a4a', .4), alfa=.6)
    for i in list(range(0, n - 1)): g = -A * .92 + 2 * A * .92 * (i + .5) / (n - 1); pet(-g, .90 - .10 * abs(g), .21, a, mix(b, '#1d2a4a', .16), .001)
    for i in sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2)): g = -A + 2 * A * i / (n - 1); pet(-g, 1. - .14 * abs(g), .20, a, b, .003)
    for g in (-A * 1.02, A * 1.02, -A * .5, A * .5, 0): pet(-g, .84 - .05 * abs(g), .17, '#6f9a58', '#2f6a48', .006)
    L.forma(cv([(-.13, .05), (-.08, -.05), (.0, -.09), (.08, -.05), (.13, .05), (.0, .12)], 5), VERDE, .008, linha=(.016, TINTA))


def botao(L, cor='azul'):
    c = dict(azul='#4d74a8', branco='#efe6cf', rosa='#c0705c')[cor]; L.forma(cv([(0, 1.), (.10, .72), (.17, .40), (.12, .10), (0, .0), (-.12, .10), (-.17, .40), (-.10, .72)], 6), (GESSO, c, (0, .2), (0, 1.)), .002, .003, .03 * L.k, linha=(.020, TINTA))
    for s in (-1, 1): L.forma(cv([(s * .02, .0), (s * .15, .16), (s * .18, .42), (s * .10, .84), (s * .045, .5)], 6), (VERDE, VERDE2, (0, 0), (0, .8)), .004, linha=(.018, TINTA))


def ziguezague(T, x0, x1, y0, y1, passo, onda_, alt, w, cor, seed=1, alfa=.9):
    """Water as they wrote it: line under line of small sharp waves, drawn by hand."""
    g = np.random.default_rng(seed); n = int(round((x1 - x0) / onda_)) * 2; m = int((y1 - y0) / passo)
    for j in range(m + 1):
        y = y0 + j * (y1 - y0) / m; d = g.normal(0, alt * .10, n); d2 = g.normal(0, onda_ * .035, n); d, d2 = np.append(d, d[0]), np.append(d2, d2[0]); X = np.linspace(x0, x1, n + 1) + d2; Y = y + np.where(np.arange(n + 1) % 2 == 0, -alt, alt) + d; T.linha(np.stack([X, Y], 1), w * g.uniform(.85, 1.15), cor, .35, alfa=alfa)


# ------------------------------ the great mural: the marsh ------------------------------
def _sai(P, nome, F, w, h, **k): a = F.assa(raios=(.004, .012, .035)); P.mural(nome, nome, (0, 0, 1, 1), (w, h)); return a


def pantano(P):
    """7.0 × 4.3, and it runs on: two thickets of papyrus and the clearings between them at the hour when the light goes low; the cat has come out on a bent
    stalk and the whole marsh takes to the wing; under it, as if nothing were happening, the ducks with their young, the herons, the fish."""
    w, h = 7.0, 4.3; T = Tela(w, h, 2048, 1024, '#e3cb95', 2, True, False, 101); g = np.random.default_rng(8); AG = 1.02
    T.mancha(caixa(-1, AG - .1, w + 1, 2.3), ('#d9995a', '#d8b782', (0, AG), (0, 2.3))); T.mancha(caixa(-1, 2.3, w + 1, 3.2), ('#d8b782', '#b5b0a0', (0, 2.3), (0, 3.2))); T.mancha(caixa(-1, 3.2, w + 1, h), ('#b5b0a0', '#7890a6', (0, 3.2), (0, h)))   # (the last light, low; the night coming from above)
    dx = lambda a, b: (a - b + w / 2) % w - w / 2; c1, c2 = 1.30, 5.05; env = lambda x: max(1.66 * np.exp(-np.abs(dx(x, c1) / 1.02) ** 2.7), 1.78 * np.exp(-np.abs(dx(x, c2) / 1.18) ** 2.7)) * (1 + .07 * sin(x * 7.3))
    # the far ranks, pale in the haze, all along
    n = 58
    for i in g.permutation(n): x = (i + g.uniform(.2, .8)) * w / n; y = 2.02 + .75 * env(x) / 1.7 + g.uniform(-.28, .34) + .16 * sin(x * 2 * pi / w * 3); papiro(T, x, AG - .05, y, g.uniform(.12, .165), g.normal(0, .05), 0., g.uniform(.85, 1.05), int(i), .0004)
    # the dark of the thickets: the reeds behind, seen as a green shade, lighter toward their tops
    X = np.linspace(-.2, w + .2, 140)
    for k in range(9): e = .10 + k * .055; T.mancha(np.vstack([[(-.2, AG - .1)], np.stack([X, [AG + max(0, env(x % w) - e) * 1.05 for x in X]], 1), [(w + .2, AG - .1)]]), ('#345c3e', '#9d9a72', (0, AG + .1), (0, AG + 1.75)), .10)
    # the water
    T.forma(caixa(-.5, 0, w + .5, AG), ('#2a6c84', '#57a3a0', (0, .0), (0, AG)), -.001, .001, .01, tom=0); ziguezague(T, 0, w, .115, AG - .045, .072, .125, .0145, .0075, '#1b4160', 3, .8); T.forma(caixa(-.5, 0, w + .5, .055), '#3a2c22', .001, .002, .01, tom=0)
    for x in np.arange(0, w, .083): T.mancha(bola(x + g.uniform(-.03, .03), .055, g.uniform(.022, .05), g.uniform(.012, .026)), '#3a2c22')
    def hastes(x, y, itens, seed=1):
        """Lotus from one root: flowers, buds and pads on their long stalks."""
        for k, (X, Y, r, q, cor) in enumerate(itens):
            b = mo.bez((x, .05), (x + (X - x) * .2, Y * .45), (x + (X - x) * .9, Y * .6), (X, Y), 22); T.linha(b, [.018, .015, .013], '#2b5f46', .4); T.linha(b + [.003, 0], .004, '#8fb072', alfa=.8); a = atan2(*(b[-1] - b[-4])[::-1]) - pi / 2
            if q == 'flor': lotus(T.em(X, Y, r, a * .7), cor)
            elif q == 'botao': botao(T.em(X, Y - .01, r, a * .7), cor)
            else: L = T.em(X, Y, r, a * .15); f = cv([(-1., .02), (-.6, .16), (0, .20), (.6, .16), (1., .02), (.55, -.13), (0, -.17), (-.55, -.13)], 6); L.forma(f, ('#7fa763', '#2f6a48', (0, .2), (0, -.17)), .005, .002, .02, linha=(.035, '#1d3a2c')); [L.linha([(0, -.10), (u, .13)], .02, '#2b5a40', alfa=.7) for u in (-.7, -.4, -.12, .15, .45, .72)]
    # the near thickets: rank before rank, each a little darker and lower than the one it stands before
    pes = [(x, p) for p, esp in ((.36, .105), (.62, .125), (.82, .145), (1., .175)) for x in np.arange(0, w, esp) if env(x) > .34]
    cheios = {}
    for k, (x, p) in enumerate(pes):
        x += g.uniform(-.035, .035); q = int(round((1 - p) / .19)); c = c1 if abs(dx(x, c1)) < abs(dx(x, c2)) else c2; y = 1.92 + env(x) * (.98 - .0 * q) - (1.02 if p == 1. else .55 if p > .7 else .10 if p > .5 else -.02) + g.uniform(-.16, .16); y = max(y, 1.50); cheios[k] = papiro(T, x, AG - .10 - .05 * p, y, g.uniform(.175, .225) * (.9 + .14 * p), dx(x, c) * .15 + g.normal(0, .04), p, g.uniform(.80, 1.02), 100 + k, .001 + .0022 * p)
    # the feet of the reeds: spears of new leaf, rings on the water; between the thickets, sedge and bindweed
    def tufo(x, y, k, n, cor=('#5d8a4a', '#3a6b45', '#8fa354'), abre=.5, seed=0):
        q = np.random.default_rng(seed)
        for i in range(n): a = q.uniform(-1, 1) * abre; c = q.uniform(.55, 1.) * k; b = mo.bez((x + a * .05, y), (x + a * .10, y + c * .5), (x + a * .30 * k, y + c * .85), (x + a * .85 * k, y + c * (1 - abs(a) * .35)), 14); T.forma(mo.fita(b, [.020, .028, .020, .002], (0, 0)), cor[i % 3], .006, .002, .01, linha=(.004, '#22382a'))
    for k, (x, p) in enumerate(pes):
        if p > .7: tufo(x + g.uniform(-.03, .03), AG - .15 + g.uniform(-.012, .012), (.34 if p < 1 else .42) * g.uniform(.6, 1.25), 3 + k % 2, ('#7a944c', '#4f7f4a', '#a08a4a'), .42, k); T.linha(ab([(x - .085, AG - .155), (x, AG - .185), (x + .085, AG - .155)]), .008, '#d6e3c8', alfa=.8)
    for k, (x, c, n) in enumerate(((2.62, .62, 9), (3.60, .50, 8), (6.32, .66, 9), (6.80, .46, 7), (.10, .70, 9), (3.02, .36, 6))): tufo(x, AG - .12, c, n, abre=.62, seed=40 + k)
    def corriola(x0, y0, x1, y1, n, seed):
        """The bindweed climbing a reed: heart leaves, white and violet bells."""
        q = np.random.default_rng(seed); t = np.linspace(0, 1, 40); b = np.stack([x0 + (x1 - x0) * t + .055 * np.sin(t * n * 3.1), y0 + (y1 - y0) * t], 1); T.linha(b, [.013, .011, .006], '#3a6b45', .3)
        for i in range(n):
            c = b[int((i + .5) / n * 39)]; s_ = 1 if i % 2 else -1; L = T.em(c[0] + s_ * .045, c[1] + .01, .085, s_ * -1.0 + q.normal(0, .2)); L.z0 = .006
            if i % 3 == 1: L.forma(cv([(0, -.3), (.25, .2), (.62, .62), (.30, .72), (0, .62), (-.30, .72), (-.62, .62), (-.25, .2)], 5), (GESSO, ('#8f6fa8', '#c0705c')[seed % 2], (0, 0), (0, .8)), .002, linha=(.06, TINTA)); L.mancha(bola(0, .5, .10), OCRE)
            else: L.forma(cv([(0, .95), (.30, .45), (.52, .02), (.30, -.22), (0, -.02), (-.30, -.22), (-.52, .02), (-.30, .45)], 5), VERDE2, .002, linha=(.055, '#22382a')); L.linha([(0, .0), (0, .8)], .05, '#2b5a40')
    corriola(.84, 1.15, .74, 2.60, 11, 2); corriola(5.92, 1.12, 6.02, 2.30, 9, 3); corriola(4.42, 1.15, 4.30, 2.25, 8, 5)
    # the nest in the second thicket, and the one who sits on it
    nx, ny = 5.18, 3.18
    L = T.em(nx, ny, .27); L.z0 = .006
    for k in range(26): a, b = g.uniform(-1, 1), g.uniform(-.28, .05); L.linha(ab([(a * .8 - .30, b + .04), (a * .8, b - .07), (a * .8 + .32, b + .07)]), .030, ('#a87a42', '#7a5430', '#cfa765')[k % 3], .3)
    pousa(T.em(nx - .02, ny + .03, .47, .04), 'ganso', 'nada'); L.forma(cv([(-1.02, .10), (-.5, .0), (0, -.05), (.5, .0), (1.02, .10), (.72, -.24), (0, -.38), (-.72, -.24)], 6), '#9a6e3c', .012, .005, .03, linha=(.03, TINTA))
    for k in range(20): a, b = g.uniform(-.8, .8), g.uniform(-.26, .0); L.linha(ab([(a - .22, b + .05), (a, b - .03), (a + .22, b + .04)]), .026, ('#d6b06c', '#6e4a28')[k % 2], .35)
    # the bent stalk and the cat on it
    b = ab([(1.92, AG - .1), (2.02, 1.45), (2.24, 1.80), (2.62, 1.925), (3.08, 1.90), (3.40, 1.74)], 8); T.forma(mo.fita(b, [.050, .046, .040, .034]), '#5f8f50', .009, .004, .02, linha=(.006, '#22382a')); T.linha(b + [0, .008], [.010, .006], '#b5c67c')
    umbela(T, b[-1][0], b[-1][1], .23, -2.05, z=.008)
    gato(T.em(2.545, 1.945, .80, .03))
    # the water's own: herons, ducks afloat with their young, the fish
    garca(T.em(6.60, .74, 1.30), 'para'); garca(T.em(3.86, .78, 1.02), 'pesca', True, 'cinza'); ibis(T.em(.16, .84, .90, 0, True), True)
    hastes(3.25, 0, [(3.02, 1.24, .15, 'flor', 'azul'), (3.28, 1.36, .16, 'botao', 'azul'), (3.46, 1.10, .13, 'flor', 'branco'), (3.13, 1.01, .15, 'folha', '')]); hastes(5.98, 0, [(5.86, 1.15, .13, 'folha', ''), (6.18, 1.28, .155, 'flor', 'rosa'), (5.80, 1.33, .15, 'botao', 'azul'), (6.02, 1.10, .14, 'flor', 'azul')])
    hastes(.62, 0, [(.50, 1.18, .14, 'flor', 'azul'), (.74, 1.31, .15, 'botao', 'rosa'), (.80, 1.02, .14, 'folha', '')]); hastes(4.28, 0, [(4.36, 1.22, .135, 'flor', 'azul'), (4.18, 1.00, .13, 'folha', '')])
    pousa(T.em(4.98, .985, .60, 0, True), 'marreco'); [pousa(T.em(5.42 + i * .20, .985 - .004 * i, .235, .03 * (i % 2), True), 'marreco', 'nada', True) for i in range(3)]; pousa(T.em(1.62, .985, .62), 'arrabio'); pousa(T.em(.98, .985, .53, -.02), 'azul', 'nada')
    for x, y, k, t, v, a in ((.55, .52, .56, 'tilapia', 0, .06), (1.36, .33, .54, 'tainha', 0, -.05), (2.02, .66, .43, 'tilapia', 1, .05), (2.62, .36, .60, 'bagre', 0, .04), (3.60, .52, .50, 'tilapia', 1, -.08), (4.52, .34, .58, 'tainha', 1, .03), (5.18, .62, .44, 'tilapia', 0, .10), (5.60, .28, .42, 'tainha', 1, 0), (6.22, .50, .58, 'tilapia', 1, .04), (6.88, .28, .50, 'bagre', 1, -.03), (2.95, .74, .30, 'tainha', 0, .1), (4.06, .20, .33, 'tilapia', 0, 0)): peixe(T.em(x, y, k, a, bool(v)), t)
    # the birds put up: out of the clearing, over the reeds
    for x, y, k, a, v, e, j in ((3.56, 2.56, .62, .52, 0, 'arrabio', 'sobe'), (4.20, 2.93, .58, .36, 0, 'marreco', 'plana'), (3.10, 3.14, .57, .62, 0, 'azul', 'sobe'), (3.72, 3.66, .58, .20, 0, 'ganso', 'sobe'), (2.34, 3.66, .55, .30, 0, 'marreco', 'sobe'), (6.42, 2.55, .60, .45, 1, 'azul', 'plana'), (6.92, 3.14, .64, .36, 1, 'arrabio', 'sobe'), (6.18, 3.60, .58, .18, 1, 'marreco', 'bate'), (.62, 3.72, .60, .12, 1, 'ganso', 'sobe'), (4.72, 3.86, .52, .10, 0, 'arrabio', 'plana')): voa(T.em(x, y, k, -a if v else a, bool(v)), e, j)
    for x, y, k, a in ((2.98, 2.62, .085, .4), (.30, 2.55, .08, -.5), (4.38, 2.42, .075, .9), (6.10, 1.98, .085, -.3), (3.60, 1.62, .08, .3), (1.98, 2.62, .07, -.2)): borboleta(T.em(x, y, k, a), *(('#c4693a', '#e6c27a'), ('#3f6fa0', '#efe6d0'), ('#d9a441', '#c4693a'))[int(x * 10) % 3])
    for x, y, a in ((2.78, 1.42, 1.9), (6.30, 1.72, -1.8), (.42, 1.62, 1.2)): libelula(T.em(x, y, .15, a))
    F = T.folha(corte=.0012, vario=.07); tempo(F, .30, .06, .04, '#cdbb8e', .35); return _sai(P, 'pantano', F, w, h)


# ------------------------------ people, the ox, what they bring ------------------------------
HOMEM, MULHER, LA, PREGA = '#a75c39', '#cf9258', '#f0e8d4', '#b9a987'


def pessoa(L, veste='saiote', mulher=False, maos=((.30, .62), (-.02, .50)), dobra=(1, 1), peruca='curta', cinta=VERM, passo=1., traz=None, antes=None, pano=LA):
    """One of the procession, a unit high, walking to the right: the legs and the face from the side, the shoulders from the front, dressed in white wool.
    maos: where the farther and the nearer hand are; antes(L) draws what goes behind the arms, traz(L) what the hands close over."""
    pele = MULHER if mulher else HOMEM; ln = (.0085, TINTA); s = passo * (.55 if veste == 'longa' else 1.)
    def perna(hx, kx, ax, som): k = mix(pele, '#5e2f1f', .22) if som else pele; f = une(mo.fita(ab([(hx, .50), (kx, .285), (ax, .045)], 9), [.115, .100, .072, .080, .060, .040]), cv([(ax - .034, .055), (ax + .020, .058), (ax + .062, .032), (ax + .112, .018), (ax + .112, .002), (ax + .02, .0), (ax - .040, .003)], 5)); L.forma(f, k, .004 if som else .006, .004, .02, linha=ln); L.linha([(ax - .036, .003), (ax + .114, .003)], .010, '#7a4a2a')
    perna(.022, .022 + .085 * s, .155 * s, True); perna(-.022, -.022 - .030 * s, -.150 * s, False)
    def braco(S, M, lado, som):
        S, M = np.array(S), np.array(M); d = M - S; l = min(hypot(*d), .318); a, b = .165, .160; u = d / max(hypot(*d), 1e-6); h = max(0, a * a - ((l * l + a * a - b * b) / (2 * l)) ** 2) ** .5; E = S + u * (l * l + a * a - b * b) / (2 * l) + np.array([-u[1], u[0]]) * h * lado; M = S + u * l; v = (M - E) / max(hypot(*(M - E)), 1e-6); k = mix(pele, '#5e2f1f', .12) if som else pele
        f = une(mo.fita(ab([S, E, M], 9), [.056, .052, .040, .042, .032, .026]), cv([M - v * .012 + [-v[1] * .018, v[0] * .018], M + v * .030 + [-v[1] * .021, v[0] * .021], M + v * .056, M + v * .030 - [-v[1] * .021, v[0] * .021], M - v * .012 - [-v[1] * .018, v[0] * .018]], 5)); L.forma(f, k, .013 if som else .015, .004, .02, linha=ln)
        man = mo.fita([S - u * .004, S + (E - S) * .40, S + (E - S) * .80], [.066, .072, .080], (1, 0)); L.forma(man, pano, .016, .003, .015, linha=(.007, TINTA)); [L.linha([S + (E - S) * .30 + [i * .018, 0], S + (E - S) * .76 + [i * .022, 0]], .0035, PREGA) for i in (-1, 0, 1)]
        p = E + (M - E) * .80; n = np.array([-v[1], v[0]]); L.ouro(mo.fita([p - v * .008, p + v * .008], .044, (0, 0)), .017, .002, .006, linha=(.004, TINTA)); return M, v
    tronco = cv([(-.026, .835), (-.095, .820), (-.132, .790), (-.122, .742), (-.088, .695), (-.060, .600), (-.070, .535), (.0, .52), (.066, .535), (.064, .600), (.098, .695), (.118, .742), (.134, .790), (.100, .820), (.030, .835)], 6)
    if veste == 'saiote': baixo = cv([(-.066, .585), (.0, .578), (.066, .585), (.088, .52), (.120, .42), (.158, .325), (.09, .300), (.0, .300), (-.098, .318), (-.096, .42), (-.084, .52)], 6)
    else: baixo = cv([(-.062, .585), (.0, .578), (.064, .585), (.080, .50), (.082, .34), (.100, .17), (.116, .085), (.0, .070), (-.122, .085), (-.098, .20), (-.090, .36), (-.088, .50)], 6)
    L.forma(baixo, (pano, mix(pano, PREGA, .35), (.04, .5), (-.10, .4)), .009, .005, .03, linha=ln)
    with L.dentro(baixo):
        for i in range(9): u = -1 + i * .25; y1 = .29 if veste == 'saiote' else .07; L.linha(ab([(u * .055, .585), (u * .080, .44), (u * (.135 if veste == 'saiote' else .115) + .012, y1)]), .0045, PREGA, .25)
        if veste == 'saiote': L.linha(ab([(-.09, .335), (.0, .318), (.16, .342)]), .010, cinta)
        else: L.linha(ab([(-.13, .10), (.0, .085), (.13, .10)]), .012, cinta)
    L.forma(tronco, (pano, mix(pano, PREGA, .30), (.05, .8), (-.11, .6)), .010, .005, .03, linha=ln)
    with L.dentro(tronco): [L.linha(ab([(-.13 + i * .030, .83), (-.08 + i * .018, .70), (-.065 + i * .013, .56)]), .004, PREGA, .2) for i in range(10)]
    L.forma(mo.fita([(-.070, .572), (.0, .562), (.069, .572)], .030, (0, 0)), cinta, .013, .003, .012, linha=(.006, TINTA)); L.forma(cv([(.030, .565), (.062, .565), (.088, .44), (.075, .36), (.050, .40)], 5), cinta, .013, .002, .01, linha=(.005, TINTA)); [L.linha([(.045, .55 - i * .034), (.072, .545 - i * .034)], .006, OCRE2) for i in range(5)]
    L.forma(mo.fita([(.004, .815), (.014, .895)], [.060, .052]), pele, .011, .004, .02, linha=(.007, TINTA))
    # the head
    c = L.em(.012, .932, .150); W = c.z0 + .013
    c.forma(cv([(.10, .52), (.26, .42), (.335, .28), (.355, .18), (.340, .115), (.40, .03), (.468, -.045), (.445, -.085), (.392, -.095), (.425, -.145), (.428, -.170), (.392, -.195), (.418, -.225), (.408, -.262), (.362, -.292), (.378, -.345), (.362, -.405), (.290, -.445), (.10, -.375), (-.06, -.25), (-.30, .0), (-.36, .28), (-.12, .52)], 5), pele, .013, .004, .022, linha=(.055, TINTA))
    c.linha([(.395, -.195), (.320, -.185)], .022, '#5e2a1e'); c.mancha(cv([(.05, .10), (.13, .155), (.235, .155), (.300, .095), (.215, .060), (.12, .055)], 5), '#f3ead6'); c.mancha(bola(.195, .108, .044), '#1a1210'); c.linha(ab([(-.085, .085), (.05, .095), (.13, .165), (.24, .165), (.312, .092)]), [.018, .030, .034, .020], TINTA); c.linha(ab([(-.02, .075), (.12, .045), (.22, .052), (.305, .090)]), .016, TINTA); c.linha(ab([(-.02, .215), (.12, .262), (.26, .250), (.330, .205)]), [.018, .034, .028], TINTA)
    fim = dict(curta=-.40, longa=-.86, touca=-.30)[peruca]; cr = '#1f1a1a' if peruca != 'touca' else pano
    pr = cv([(.265, .455), (.300, .330), (.215, .285), (.105, .245), (.075, .06), (.085, -.12), (.115 if peruca == 'longa' else .02, fim * .6), (.16 if peruca == 'longa' else -.03, fim), (-.20, fim - .03), (-.45, fim + .02), (-.50, -.06), (-.475, .28), (-.30, .52), (-.02, .615), (.18, .570)], 6); c.forma(pr, cr, .016, .005, .028, linha=(.045, TINTA))
    with c.dentro(pr):
        for i in range(15): y = .56 - i * .085; c.linha(ab([(-.60, y - .10), (-.20, y + .02), (.32, y - .05)]), .018, '#4a4246' if peruca != 'touca' else '#8a3a2a', .5)
        if peruca == 'longa': [c.linha(ab([(-.46 + i * .09, .0), (-.43 + i * .09, fim)]), .012, '#4a4246', .4) for i in range(7)]
    if peruca != 'touca': f = mo.fita(ab([(-.49, .24), (-.18, .375), (.12, .39), (.30, .345)], 6), .070, (0, 0)); (c.ouro if mulher else (lambda a, **k: c.forma(a, cinta, **k)))(f, z=.018, linha=(.022, TINTA)); mulher and lotus(c.em(.36, .40, .30, -.9), 'azul', 5, 1., False)
    # the broad collar over the shoulders: rows of beads
    for i, (r, k) in enumerate(((.092, AZUL), (.076, OCRE), (.061, TURQ), (.046, VERM))): L.forma(cv([(-r * 1.15, .836), (-r * .98, .836 - r * .55), (.004, .836 - r * 1.05), (r * 1.04, .836 - r * .55), (r * 1.2, .836), (.0, .846)], 6), k, .0135 + i * .0004, .002, .008, linha=(.0045, TINTA))
    if antes: antes(L)
    m1 = braco((.108, .785), maos[0], dobra[0], True); m2 = braco((-.108, .785), maos[1], dobra[1], False)
    if traz: traz(L)
    for M, v in (m1, m2): n = np.array([-v[1], v[0]]); [L.linha([M + v * .012 + n * t, M + v * .046 + n * t * .8], .0035, '#5e2a1e') for t in (-.008, .003)]


def boi(L, pelo='#c98d5a', mancha='#f0e6cf', cabeca=0., flor='azul', seed=1):
    """The ox of the feast, a unit from chest to rump: long lyre horns, a collar of petals, a cloth over the back, flowers between the horns."""
    ln = (.010, TINTA); so = mix(pelo, '#4a2c1c', .35); g = np.random.default_rng(seed)
    casco = lambda x, y: cv([(x - .032, y + .045), (x + .030, y + .045), (x + .052, y + .002), (x - .036, y + .002)], 4)
    for P, W, x in (([(.36, .44), (.44, .235), (.455, .045)], [.15, .085, .054, .056], .458), ([(-.36, .50), (-.245, .305), (-.315, .185), (-.255, .045)], [.24, .14, .066, .052, .056], -.250)): L.forma(mo.fita(ab(P, 8), W), so, .004, .005, .03, linha=ln); L.forma(casco(x, .0), '#3a2a22', .005, .002, .01, linha=(.007, TINTA))
    L.linha(ab([(-.505, .735), (-.560, .62), (-.548, .40), (-.565, .27)]), [.036, .022, .020, .022], pelo); L.forma(cv([(-.548, .33), (-.525, .22), (-.555, .10), (-.590, .20), (-.578, .31)], 6), '#33241d', .006, .004, .02, linha=(.006, TINTA))
    pf, pt = mo.fita(ab([(.33, .46), (.315, .24), (.285, .045)], 8), [.19, .090, .056, .058]), mo.fita(ab([(-.38, .52), (-.300, .305), (-.430, .195), (-.420, .045)], 8), [.29, .165, .072, .054, .058]); corpo = une(cv([(-.46, .765), (-.30, .748), (-.10, .728), (.12, .745), (.28, .800), (.42, .838), (.54, .880), (.62, .80), (.625, .69), (.560, .575), (.500, .455), (.430, .365), (.24, .318), (.0, .300), (-.20, .315), (-.36, .370), (-.50, .50), (-.535, .64), (-.52, .73)], 7), pf, pt)
    L.forma(corpo, (pelo, mix(pelo, '#f2e2c2', .45), (0, .62), (0, .30)), .008, .012, .07)
    with L.dentro(corpo):
        for x, y, r in ((-.33, .62, .13), (-.05, .60, .10), (.20, .55, .12), (.38, .70, .07), (-.40, .42, .07), (.05, .40, .06), (.48, .58, .06)): L.mancha(cv([(x + r * k * cos(a), y + r * k * .75 * sin(a)) for a, k in zip(np.linspace(0, 2 * pi, 9)[:-1], g.uniform(.65, 1.25, 8))], 6), mancha)
        for a in ([(-.27, .66), (-.215, .52), (-.24, .37)], [(.22, .72), (.255, .56), (.36, .42)], [(.50, .82), (.44, .66), (.46, .50)]): L.linha(ab(a), [.004, .010, .004], TINTA, .5)
        for i in range(5): L.linha(ab([(-.12 + i * .055, .58), (-.10 + i * .055, .48), (-.115 + i * .055, .40)]), [.003, .007, .003], mix(pelo, '#4a2c1c', .5), .3)
    L.risco(corpo, *ln)
    for x in (.283, -.425): L.forma(casco(x, .0), '#3a2a22', .010, .002, .01, linha=(.007, TINTA))
    # the cloth, with its fringe
    mt = cv([(-.27, .765), (-.05, .745), (.13, .765), (.150, .60), (.120, .455), (-.06, .435), (-.245, .455), (-.285, .60)], 6)
    with L.dentro(corpo):
        L.forma(mt, VERM, .021, .004, .02, linha=(.012, TINTA)); L.risco(cv([(-.245, .745), (-.05, .728), (.108, .745), (.122, .60), (.098, .49), (-.06, .470), (-.222, .49), (-.255, .60)], 6), .022, OCRE, 0)
        for i in range(4):
            for j in range(3): x, y = -.19 + i * .085 + .04 * (j % 2), .68 - j * .078; L.mancha(bola(x, y, .017), GESSO); L.mancha(bola(x, y, .008), AZUL)
    # neck and head
    c = L.em(.565, .800, 1., cabeca); hd = cv([(-.015, .085), (.055, .062), (.110, -.030), (.165, -.135), (.212, -.215), (.218, -.262), (.185, -.292), (.140, -.280), (.085, -.215), (.020, -.150), (-.045, -.060), (-.055, .035)], 6)
    for P in ([(-.030, .075), (-.085, .160), (-.100, .260), (-.050, .355), (-.060, .420)],): c.forma(mo.fita(ab(P, 8), [.040, .036, .030, .020, .004]), '#cfc3a4', .010, .005, .02, linha=(.007, TINTA))
    lotus(c.em(.012, .110, .15, .05), flor, 7, 1.05, False); c.forma(mo.fita(ab([(-.045, .040), (-.105, .030), (-.150, -.010)], 6), [.040, .058, .012]), so, .014, .003, .02, linha=(.007, TINTA)); c.forma(hd, (pelo, mix(pelo, '#f2e2c2', .6), (.0, .0), (.17, -.25)), .016, .008, .05, linha=ln); c.mancha(cv([(.050, .045), (.082, .0), (.062, -.055), (.030, -.02)], 5), mancha); c.mancha(cv([(.150, -.215), (.212, -.215), (.215, -.265), (.180, -.290), (.140, -.270)], 5), '#7a5040'); c.linha([(.200, -.235), (.190, -.248)], .012, TINTA, .5); c.linha(ab([(.205, -.272), (.165, -.262), (.130, -.268)]), .006, TINTA, .5)
    _olho(c, .070, -.052, .014, '#3a241a'); c.forma(mo.fita(ab([(.012, .078), (.070, .150), (.115, .245), (.075, .345), (.100, .425)], 8), [.044, .038, .032, .022, .004]), '#e6dcc0', .019, .006, .02, linha=(.007, TINTA)); c.ouro(mo.fita([(.088, .185), (.098, .208)], .046, (0, 0)), .022, .002, .006, linha=(.004, TINTA))
    # the collar of petals round the neck
    cl = lambda k: ab([(.455, .855 + 0 * k), (.405, .700), (.430, .560), (.520, .470)], 8)
    for j, (o, k, r) in enumerate(((.058, '#6f9a58', .042), (.030, OCRE, .036), (.0, AZUL2, .034))):
        q = cl(0) + [-o, -o * .4]
        for i in range(1, len(q), 2): L.forma(bola(q[i, 0], q[i, 1], r * .62, r * .48, .4), k, .019 + j * .002, .004, .012, linha=(.005, TINTA))
    L.forma(mo.fita(cl(0) + [.022, .008], .024, (0, 0)), VERM, .024, .003, .01, linha=(.005, TINTA))


def vaso(L, tipo='alto', cor=TURQ):
    ln = (.014, TINTA)
    if tipo == 'alto': f = cv([(-.075, 1.), (-.055, .90), (-.060, .82), (-.165, .70), (-.185, .55), (-.110, .25), (-.060, .06), (-.075, .0), (.075, .0), (.060, .06), (.110, .25), (.185, .55), (.165, .70), (.060, .82), (.055, .90), (.075, 1.)], 5)
    elif tipo == 'bojo': f = cv([(-.12, .80), (-.10, .72), (-.24, .56), (-.30, .36), (-.20, .10), (-.10, .0), (.10, .0), (.20, .10), (.30, .36), (.24, .56), (.10, .72), (.12, .80)], 5)
    else: f = cv([(-.32, .52), (-.27, .28), (-.10, .16), (-.06, .06), (-.14, .0), (.14, .0), (.06, .06), (.10, .16), (.27, .28), (.32, .52)], 5)
    L.forma(f, (cor, mix(cor, '#17303a', .3), (-.1, .5), (.25, .4)), .006, .008, .05 * L.k, linha=ln)
    with L.dentro(f):
        for y, k in ((.62, OCRE), (.52, GESSO), (.42, VERM)): L.linha(ab([(-.4, y + .02), (0, y - .012), (.4, y + .02)]), .045, k); L.linha(ab([(-.4, y - .008), (0, y - .040), (.4, y - .008)]), .010, TINTA)
        for i in range(7): L.linha([(-.26 + i * .087, .36), (-.12 + i * .04, .05)], .012, mix(cor, '#f2e6c8', .5))


def bandeja(L, g):
    L.forma(cv([(-.26, .035), (.26, .035), (.22, -.02), (-.22, -.02)], 4), OCRE, .012, .003, .012, linha=(.007, TINTA)); [L.linha([(-.22 + i * .05, .03), (-.20 + i * .05, -.015)], .006, '#8a5a34') for i in range(9)]
    for i, (x, y, r, k) in enumerate(((-.17, .075, .048, '#8f4a6a'), (-.075, .080, .052, VERM2), (.03, .078, .050, '#d9a441'), (.13, .080, .052, '#8f4a6a'), (.20, .068, .040, VERDE2), (-.12, .150, .046, '#d9a441'), (-.02, .155, .050, '#8f4a6a'), (.08, .150, .046, VERM2), (-.05, .215, .040, VERDE2), (.035, .215, .038, '#d9a441'))): L.forma(bola(x, y, r), (mix(k, '#fff0d0', .25), k, (x - r * .3, y + r * .3), r * 1.2), .013 + .0002 * i, .006, .02, linha=(.006, TINTA))
    lotus(L.em(-.235, .045, .115, 1.25), 'azul', 7, 1., False); lotus(L.em(.21, .10, .16, -.7), 'azul', 7, 1., False)


def ramalhete(L, n=5, cor='azul', comp=.42):
    """A bunch: papyrus and lotus on long stalks, bound twice."""
    for i in np.argsort([-abs(i - (n - 1) / 2) for i in range(n)]):
        a = (i - (n - 1) / 2) * .17; P = np.array([(sin(a) * -.25, -.30), (0, 0), (sin(a) * comp, cos(a) * comp)]); L.linha(ab(P), .016, VERDE, .5); q = L.p([P[-1]])[0]; k = L.k
        if i % 2 == 0: umbela(L.T, q[0], q[1], .115 * k, L.g - a, z=.018 + L.z0)
        else: L2 = L.em(P[-1][0], P[-1][1], .13, -a); L2.z0 = .016 + L.z0; lotus(L2, cor, 7, 1., False)
    for y in (-.015, .03): L.forma(mo.fita([(-.03, y), (.03, y)], .022, (0, 0)), VERM, .020, linha=(.005, TINTA))


# ------------------------------ borders ------------------------------
def escada(T, y0, y1, passo=.115, cores=(AZUL, VERM, VERDE, OCRE), z=.002, x1=None):
    """The ladder: blocks of colour between thin white and black bars, a line above and below — the frame of every painted wall."""
    w = x1 or T.w; n = int(round(w / passo / len(cores))) * len(cores); u = w / n; e = (y1 - y0) * .16; T.forma(caixa(-.2, y0, w + .2, y1), TINTA, z, .0012, .004, tom=0); T.forma(caixa(-.2, y0 + e * .35, w + .2, y1 - e * .35), '#e6dabd', z + .0006, .0006, .003, tom=0)
    for i in range(n): T.forma(caixa(i * u + u * .13, y0 + e, (i + 1) * u - u * .13, y1 - e), cores[i % len(cores)], z + .0014, .0012, .006, linha=(.0028, TINTA)); T.linha([(i * u, y0 + e * .4), (i * u, y1 - e * .4)], .006, TINTA, .4)


def roseta(T, x, y, r, c0=GESSO, c1=VERM, n=12, z=.003, meio=OURO):
    T.forma(bola(x, y, r), AZUL, z, .001, .006, linha=(r * .05, TINTA))
    for i in range(n): a = i * 2 * pi / n; q = T.em(x, y, r, a); q.forma(cv([(0, .22), (.15, .60), (.13, .88), (0, .96), (-.13, .88), (-.15, .60)], 5), c0 if i % 2 == 0 else c1, z + .002, .002, .1 * r, linha=(.045, TINTA))
    T.ouro(bola(x, y, r * .30), z + .003, .004, r * .3, linha=(r * .05, TINTA))


# ------------------------------ the mouldings ------------------------------
L_BAIXO, L_ALTO, L_PROC = 4.8, 6.4, 9.4


def _tira(h, L, ppm, seed, fundo=GESSO, W=2048): t = Tela(L, h, W, int(round(ppm * h)), fundo, 2, True, False, seed) if not MEIO else Tela(L, h, W, int(round(ppm * h)) * 2, fundo, 2, True, False, seed); return t


def rodape(ppm):
    """The black foot of the wall: slabs of polished dark granite, and over them a red line between two white."""
    T = _tira(.25, L_BAIXO, ppm, 11, '#1f1c1b'); T.forma(caixa(-1, .196, 6, .25), '#e2d5b6', .003, .002, .006, tom=0); T.forma(caixa(-1, .207, 6, .238), VERM, .0036, .0014, .006, tom=0); F = T.folha(vario=.05)
    m = F.faixa(0, .194); g = F.rng; n = up2(F, ruido(F.H, F.W, .006 * F.W / F.w, 5, 2)); n2 = up2(F, ruido(F.H, F.W, .02 * F.W / F.w, 6, 3)); c = lin(hexa('#26221f')) * (1 + n2 * .7)[..., None]; c = misto(c, lin(hexa('#6b5046')), (suave(.35, .95, n) * .55)[..., None]); c = misto(c, lin(hexa('#5f5c56')), (suave(.35, 1., -n) * .5)[..., None]); F.c = np.where(m[..., None] > .5, c, F.c); F.r = np.where(m > .5, .26 + n2 * .10, F.r); x = (np.arange(F.nx) + .5) / F.px; d = np.min([np.abs((x - k + F.w / 2) % F.w - F.w / 2) for k in (.0, 1.25, 2.35, 3.70)], 0); j = (1 - suave(.0, .004, d))[None] * m; F.z -= j * .003; F.c *= (1 - j * .6)[..., None]
    F.gasta('#6d5f4c', .3, .12); return F


def _trama(T, x0, y0, x1, y1, jeito, c, z):
    """A mat woven in colours, hung in a niche: squares, lozenges, a zigzag, scales."""
    a, b, d = c; f = caixa(x0, y0, x1, y1); T.forma(f, a, z, .0012, .006, linha=(.004, TINTA)); w, h = x1 - x0, y1 - y0
    with T.dentro(f):
        if jeito == 'xadrez':
            u = w / 4; [T.forma(caixa(x0 + i * u + .002, y0 + j * u + .002, x0 + (i + 1) * u - .002, y0 + (j + 1) * u - .002), (b, d)[(i + j) // 2 % 2], z + .0015, .001, .004) for i in range(4) for j in range(int(h / u) + 1) if (i + j) % 2 == 0]
        elif jeito == 'losango':
            u = w / 2
            for i in range(-1, 4):
                for j in range(int(h / u / .62) + 2):
                    x, y = x0 + (i + .5 * (j % 2)) * u, y0 + j * u * .62; [T.forma([(x + u * .46 * k, y), (x, y + u * .58 * k), (x - u * .46 * k, y), (x, y - u * .58 * k)], q, z + .0008 * n, .001, .004) for n, (k, q) in enumerate(((.92, b), (.58, GESSO), (.32, d)), 1)]
        elif jeito == 'zig':
            u = w / 3
            for j in range(int(h / .017) + 4): y = y0 + (j - 2) * .017; T.forma(mo.fita([(x0 + i * u / 2, y + (u * .36 if i % 2 else 0)) for i in range(7)], .0088, (0, 0)), (b, GESSO, d)[j % 3], z + .001, .001, .004)
        else:
            u = w / 3
            for j in range(int(h / (u * .55)), -2, -1): [T.forma(cv([(x0 + (i + .5 * (j % 2)) * u - u * .5, y0 + j * u * .55 + u * .8), (x0 + (i + .5 * (j % 2)) * u - u * .47, y0 + j * u * .55 + u * .28), (x0 + (i + .5 * (j % 2)) * u, y0 + j * u * .55), (x0 + (i + .5 * (j % 2)) * u + u * .47, y0 + j * u * .55 + u * .28), (x0 + (i + .5 * (j % 2)) * u + u * .5, y0 + j * u * .55 + u * .8)], 4), (b, GESSO, d)[j % 3], z + .001, .001, .006, linha=(.0025, TINTA)) for i in range(4)]


def nichos(ppm):
    """The palace front: a wall of recesses within recesses, three steps deep, each hung with a mat woven in colours, the rolled blind over it, two
    lotuses tied at its head; between them slender buttresses. Eight bays, four kinds."""
    H = 1.05; T = _tira(H, L_BAIXO, ppm, 12, '#d6c59c'); n = 8; u = L_BAIXO / n; b0, b1 = .085, .975
    T.forma(caixa(-1, b0, 6, b1), '#d6c59c', .034, .003, .012, tom=0)
    tip = (('losango', (GESSO, VERM, AZUL), AZUL, VERM), ('xadrez', (GESSO, VERDE, VERM), VERM, VERDE), ('zig', (GESSO, AZUL, OCRE), VERDE, AZUL), ('escama', (GESSO, TURQ, VERM), AZUL, OCRE))
    for i in range(n):
        cx = (i + .5) * u; j, c, k1, k2 = tip[(i + (i // 4) * 2) % 4]
        # the buttresses at the bay's sides: two slender strips and the wide one that two bays share
        for s in (1, -1):
            for x, w, k in ((.196, .030, k1), (.246, .030, GESSO)): X = cx + s * x; T.forma(caixa(X - w / 2 - .011, b0, X + w / 2 + .011, b1 - .11), '#2b2422', .014, .0, .004, tom=0); T.forma(caixa(X - w / 2, b0, X + w / 2, b1 - .125), k if k != GESSO else '#dccda6', .024, .004, .012, linha=(.003, TINTA)); [T.forma(caixa(X - w / 2, b1 - .16 - q * .045, X + w / 2, b1 - .16 - q * .045 + .017), (OCRE, AZUL, VERM)[q], .027, .002, .006, linha=(.0025, TINTA)) for q in range(3)]; T.linha([(X, b0 + .01), (X, b1 - .30)], .005, TINTA if k == GESSO else OCRE2)
        X = i * u; T.forma(caixa(X - .024, b0, X + .024, b1), VERM if i % 2 else VERDE, .037, .005, .016, linha=(.004, TINTA)); [T.forma(caixa(X - .024, y, X + .024, y + .020), k, .041, .002, .006, linha=(.0025, TINTA)) for y, k in ((.20, OCRE), (.225, GESSO), (.52, OCRE), (.545, GESSO), (.84, OCRE), (.865, GESSO))]
        # the recess: a frame, a frame, the shadowed door
        T.forma(caixa(cx - .152, b0, cx + .152, .915), '#2b2422', .022, .0, .004, tom=0); T.forma(caixa(cx - .143, b0, cx + .143, .905), k2, .024, .003, .008, linha=(.004, TINTA)); T.forma(caixa(cx - .118, b0, cx + .118, .880), '#dccca4', .015, .003, .008, linha=(.004, TINTA)); [T.mancha(caixa(cx + s * .1105 - .003, b0, cx + s * .1105 + .003, .87), TINTA) for s in (1, -1)]; T.forma(caixa(cx - .096, b0, cx + .096, .856), k1, .007, .003, .008, linha=(.004, TINTA)); T.forma(caixa(cx - .074, b0, cx + .074, .60), '#1d1a1b', -.010, .0, .01, tom=0)
        _trama(T, cx - .046, b0, cx + .046, .505, j, c, -.004); T.forma(caixa(cx - .070, .515, cx + .070, .582), OCRE, .000, .020, .034, linha=(.004, TINTA)); [T.linha([(cx - .070, y), (cx + .070, y)], .004, '#7a4a24', .6) for y in (.528, .541, .554, .567)]; [T.forma(caixa(cx + q - .008, .515, cx + q + .008, .582), VERM, .001, .020, .034, linha=(.002, TINTA)) for q in (-.045, 0, .045)]
        T.forma(caixa(cx - .078, .612, cx + .078, .672), '#efe5cc', .010, .003, .008, linha=(.003, TINTA)); [T.forma(caixa(cx - .070 + q * .0235, .620, cx - .058 + q * .0235, .664), (AZUL, VERM, VERDE)[q % 3], .012, .002, .005) for q in range(6)]
        T.forma(caixa(cx - .078, .686, cx + .078, .848), '#ddb765', .003, .001, .006, linha=(.003, TINTA))
        for s in (1, -1): L = T.em(cx + s * .012, .690, .001 + .148, -s * .42); T.linha(ab([(cx + s * .004, .688), (cx + s * .020, .725), (cx + s * .040, .765)]), .010, VERDE, .5); L2 = T.em(cx + s * .040, .762, .072, -s * .55); L2.z0 = .002; lotus(L2, 'azul' if k1 != AZUL else 'rosa', 7)
        T.forma(mo.fita([(cx - .014, .708), (cx + .014, .708)], .016), VERM, .010, linha=(.003, TINTA)); L2 = T.em(cx, .770, .068); botao(L2, 'azul')
    T.forma(caixa(-1, -.1, 6, .072), '#7d3324', .040, .004, .012, tom=0); T.forma(caixa(-1, .072, 6, b0), '#dccda6', .038, .003, .006, linha=None, tom=0); T.forma(caixa(-1, b1, 6, 1.0), '#dccda6', .040, .002, .006, tom=0); T.forma(caixa(-1, 1.0, 6, 1.034), AZUL, .043, .003, .008, tom=0); T.ouro(caixa(-1, 1.034, 6, 1.06), .046, .003, .008, tom=0); [T.linha([(-.1, y), (5, y)], .0035, TINTA, .5) for y in (.072, .085, .975, 1.0, 1.034)]
    F = T.folha(corte=.0014, mao=.0006); return tempo(F, .18, .16, .06, '#cdb98c', .55, .22)


def degrau(ppm):
    """The riser of a step: alabaster, a sunk band of petals between two fillets."""
    T = _tira(.15, L_BAIXO, ppm, 13, ALAB); T.forma(caixa(-1, .030, 6, .122), '#2c5b78', -.005, .001, .005, tom=0); n = 72; u = L_BAIXO / n
    for i in range(n): x = (i + .5) * u; T.forma(cv([(x, .118), (x - .012, .092), (x - .0145, .066), (x - .010, .040), (x, .031), (x + .010, .040), (x + .0145, .066), (x + .012, .092)], 5), (ALAB, '#e8caa0', (0, .04), (0, .115)), -.003, .005, .012, linha=(.0025, TINTA)); T.forma(cv([(x + u / 2, .118), (x + u / 2 - .010, .095), (x + u / 2, .072), (x + u / 2 + .010, .095)], 5), VERM2 if i % 2 else OCRE, -.004, .003, .008, linha=(.002, TINTA)); T.linha([(x, .104), (x, .050)], [.001, .003], '#b99a6a')
    F = T.folha(); m = np.maximum(F.faixa(0, .029), F.faixa(.123, .15)); c, r = _alabastro(F.ny // F.ss, F.nx // F.ss, F.px / F.ss, 5); c, r = np.repeat(np.repeat(c, F.ss, 0), F.ss, 1), up2(F, r); F.c = np.where(m[..., None] > .5, c, F.c); F.r = np.where(m > .5, r, F.r); y = (F.ny - .5 - np.arange(F.ny)) / F.py; F.z += (-.004 * (1 - suave(0, .006, y)) - .010 * suave(.142, .15, y) ** 2)[:, None]; F.gasta(k_po=.35, k_qu=.1); return F


def borda_piso(ppm):
    """The painted floor's border: open lotus and closed, hung on one looping stalk, a ladder of colours on each side."""
    T = _tira(.40, L_BAIXO, ppm, 14, '#e7d5a8'); escada(T, .0, .058, .10, z=.0004); escada(T, .342, .400, .10, z=.0004); n = 14; u = L_BAIXO / n; [T.forma(caixa(-1, y, 6, y + .012), VERM, .0004, .0004, .003, tom=0) for y in (.066, .322)]
    for i in range(n):
        x = (i + .5) * u; T.linha(mo.bez((x - u / 2, .106), (x - u * .35, .066), (x - u * .15, .070), (x, .108), 16), .010, VERDE, .3); T.linha(mo.bez((x, .108), (x + u * .15, .070), (x + u * .35, .066), (x + u / 2, .106), 16), .010, VERDE, .3)
        L = T.em(x, .118, .180); L.z0 = -.0035; lotus(L, ('azul', 'rosa')[i % 2], 9); L = T.em(x + u / 2, .112, .190); L.z0 = -.0035; botao(L, ('azul', 'branco')[i % 2]); [T.forma(bola(x + u / 2 + s * .052, .262 - .02 * abs(s), .015), (OCRE, VERM)[i % 2], .0006, .0006, .008, linha=(.003, TINTA)) for s in (-1, 1)]
    k = .32; T.niv = [min(v, .009) * k for v in T.niv]; T.red = [v * k for v in T.red]; F = T.folha(corte=.0006, mao=.0002); F.r = np.clip(F.r - .22, .3, 1); return tempo(F, .15, .22, .08, '#cdb98c', .35, .10)


def batente(ppm):
    """The door's frame: rosettes and lozenges on night blue between two ladders."""
    T = _tira(.30, L_BAIXO, ppm, 15, AZUL); escada(T, .0, .052, .10, z=.006); escada(T, .248, .300, .10, z=.006); [T.ouro(caixa(-1, y, 6, y + .010), .006, .002, .005, tom=0) for y in (.056, .234)]; n = 20; u = L_BAIXO / n
    for i in range(n):
        x = (i + .5) * u; roseta(T, x, .150, .064, GESSO, (VERM, TURQ)[i % 2])
        for k, c in ((.030, OCRE), (.019, (TURQ, VERM)[i % 2]), (.009, GESSO)): X = x + u / 2; T.forma([(X + k * .85, .15), (X, .15 + k * 1.9), (X - k * .85, .15), (X, .15 - k * 1.9)], c, .003 + (.03 - k) * .1, .002, .006, linha=(.003, TINTA))
    return tempo(T.folha(), .15, .14, .05, '#cbbd99', .45)


def toro(ppm):
    """The roll at the wall's head: a bundle of reeds lashed with ribbons — laid flat, to be run round its profile."""
    T = _tira(.16, L_ALTO, ppm, 16, OCRE); [T.linha([(-.1, y), (7, y)], .003, '#8a5a2c', .7) for y in np.linspace(.01, .15, 8)]; n = 16; u = L_ALTO / n
    for i in range(n):
        x = i * u
        for s, c in ((1, AZUL), (-1, VERM)): T.forma(mo.fita([(x + .10 - s * .058, -.01), (x + .10 + s * .058, .17)], .026, (0, 0)), c, .002 + .001 * s, .002, .006, linha=(.003, TINTA))
        for d, c, g in ((.215, AZUL, 0), (.243, None, 1), (.271, VERM, 0), (.299, None, 1), (.327, AZUL, 0)): (T.ouro if g else (lambda a, *z, **k: T.forma(a, c, *z, **k)))(caixa(x + d - .011, -.01, x + d + .011, .17), .002, .002, .005, linha=(.003, TINTA))
    return tempo(T.folha(), .1, .12, .05, '#c9b489', .4)


def gola(ppm):
    """The cavetto that crowns an Egyptian wall: tall leaves side by side, blue, green, blue, red, white between them, a gilt fillet above — flat, to be run on its hollow."""
    T = _tira(.45, L_ALTO, ppm, 17, '#eadfc5'); n = 64; u = L_ALTO / n; T.forma(caixa(-1, 0, 8, .022), VERM, .003, .002, .005, tom=0)
    for i in range(n):
        c = (AZUL, VERDE, AZUL, VERM)[i % 4]; x0, x1 = i * u + .009, (i + 1) * u - .009; m = (x0 + x1) / 2; r = (x1 - x0) / 2; arc = [(m + r * cos(a), .345 + r * 1.15 * sin(a)) for a in np.linspace(0, pi, 14)]; T.forma([(x0, .026), (x1, .026)] + arc, (c, mix(c, '#101626', .25), (0, .40), (0, .03)), .004, .005, .016, linha=(.004, TINTA)); T.linha([(m, .035), (m, .345)], [.004, .008, .004], mix(c, '#f0e2c0', .45), .3); T.forma([(m - .017, .30), (m, .285), (m + .017, .30), (m + .012, .345), (m, .362), (m - .012, .345)], OCRE if c != VERM else GESSO, .009, .002, .006, linha=(.003, TINTA))
    T.ouro(caixa(-1, .408, 8, .424), .006, .003, .007, tom=0); T.forma(caixa(-1, .424, 8, .46), '#eadfc5', .008, .002, .008, tom=0); [T.linha([(-.1, y), (7, y)], .004, TINTA, .5) for y in (.022, .408, .424)]
    return tempo(T.folha(), .2, .14, .06, '#cdb98c', .5)


def kheker(ppm):
    """The kheker: bundles of reeds tied at the neck, standing in a row along the top of the wall."""
    T = _tira(.60, L_ALTO, ppm, 18, '#e6d6ab'); escada(T, .0, .066, .115, z=.004); n = 28; u = L_ALTO / n
    for i in range(n):
        x = (i + .5) * u; a, b, c = ((AZUL, TURQ, VERM), (VERDE, OCRE, AZUL))[i % 2]; L = T.em(x, .082, 1.); H = lambda p: cv(p + [(-q, y) for q, y in p[::-1]], 5)
        L.forma(cv([(.030, .335), (.046, .385), (.082, .455), (.074, .490), (.0, .500), (-.074, .490), (-.082, .455), (-.046, .385), (-.030, .335)], 5), a, .004, .005, .02, linha=(.004, TINTA))
        for q in np.linspace(-.82, .82, 7): L.linha([(q * .026, .345), (q * .040, .40), (q * .078, .482)], [.003, .006, .008], '#eadfc5', .5)
        L.forma(cv([(.026, .345), (.060, .270), (.090, .170), (.094, .080), (.070, .0), (-.070, .0), (-.094, .080), (-.090, .170), (-.060, .270), (-.026, .345)], 6), a, .006, .009, .04, linha=(.005, TINTA))
        for k, q in ((.76, GESSO), (.68, b), (.50, GESSO), (.42, c), (.24, GESSO), (.17, a)): L.forma(cv([(.026 * k, .30 * k + .035), (.060 * k, .238 * k + .03), (.090 * k, .150 * k + .022), (.090 * k, .070 * k + .012), (.066 * k, .004), (-.066 * k, .004), (-.090 * k, .070 * k + .012), (-.090 * k, .150 * k + .022), (-.060 * k, .238 * k + .03), (-.026 * k, .30 * k + .035)], 5), q, .007 + (1 - k) * .003, .009, .04)
        L.ouro(bola(0, .046, .030), .013, .005, .02, linha=(.004, TINTA)); L.forma(caixa(-.031, .328, .031, .356), VERM, .015, .004, .010, linha=(.003, TINTA)); L.linha([(-.03, .342), (.03, .342)], .005, OCRE2); T.linha(ab([(x + u / 2, .085), (x + u / 2, .30)]), .010, c, .3); L2 = T.em(x + u / 2, .29, .10); botao(L2, 'azul' if i % 2 else 'rosa')
    F = T.folha(); return tempo(F, .25, .16, .06, '#cdb98c', .5)


# ------------------------------ the signs: invented, and saying nothing ------------------------------
def _sg(L, nome, c):
    """One sign in a box a unit wide and high (its foot at 0). c: its three colours."""
    a, b, d = c; ln = (.022, TINTA); z = .006
    if nome == 'pato': pousa(L.em(.04, .20, .92), 'arrabio', 'anda', False)
    elif nome == 'filhote': L.forma(cv([(-.30, .34), (-.10, .20), (.14, .22), (.24, .40), (.22, .60), (.30, .72), (.20, .86), (.02, .82), (.02, .62), (-.12, .56), (-.38, .60)], 6), OCRE2, z, .006, .05 * L.k, linha=ln); L.linha(ab([(-.24, .46), (-.08, .36), (.08, .44)]), .02, TINTA, .5); [L.linha([(x, .22), (x + .02, .02), (x + .12, .0)], .03, VERM) for x in (-.04, .10)]; L.mancha([(.28, .74), (.40, .70), (.27, .66)], VERM); _olho(L, .17, .74, .035)
    elif nome == 'ibis': ibis(L.em(-.04, .0, 1.10), False)
    elif nome == 'garca': garca(L.em(-.02, .0, 1.02), 'para', False)
    elif nome == 'junco': L.forma(cv([(-.02, .0), (.05, .0), (.06, .30), (.20, .62), (.16, .90), (.02, 1.), (-.13, .84), (-.10, .55), (-.03, .30)], 6), (a, b, (0, .3), (0, 1.)), z, .006, .05 * L.k, linha=ln); L.linha(ab([(.01, .05), (.0, .5), (.04, .94)]), .018, TINTA, .5); [L.linha([(.0, .34 + i * .10), (.13, .42 + i * .10)], .014, TINTA, .4) for i in range(5)]
    elif nome == 'olho': L.forma(cv([(-.46, .52), (-.20, .74), (.12, .76), (.46, .50), (.10, .34), (-.22, .36)], 6), GESSO, z, .006, .06 * L.k, linha=(.045, TINTA)); L.forma(bola(-.0, .555, .155), AZUL2, z + .004, .006, .05 * L.k, linha=ln); L.mancha(bola(.0, .555, .07), TINTA); L.linha(ab([(-.48, .74), (-.16, .93), (.22, .92), (.48, .74)]), [.03, .06, .05, .02], b, .4); L.linha(ab([(.08, .32), (.12, .14), (.30, .04), (.42, .13)]), [.05, .04, .02], a, .4); L.linha([(-.16, .34), (-.24, .10)], [.05, .02], a, .4)
    elif nome == 'onda': [L.forma(mo.fita([(-.48 + i * .12, y + (.09 if i % 2 else 0)) for i in range(9)], .062, (0, 0)), k, z, .005, .03 * L.k, linha=(.014, TINTA)) for y, k in ((.12, a), (.42, b), (.72, a))]
    elif nome == 'sol': L.forma(bola(0, .5, .40), VERM, z, .010, .10 * L.k, linha=ln); L.ouro(bola(0, .5, .27), z + .006, .006, .06 * L.k, linha=ln); L.mancha(bola(0, .5, .07), TINTA)
    elif nome == 'cesto':
        f = [(-.46, .62), (.46, .62)] + [(.46 * cos(t), .62 - .50 * sin(t)) for t in np.linspace(.0, pi, 18)][1:-1]; L.forma(f, a, z, .008, .07 * L.k, linha=ln)
        with L.dentro(f): [L.mancha([(x + .07, y), (x, y + .07), (x - .07, y), (x, y - .07)], (b, d)[(i + j) % 2]) for i, x in enumerate(np.linspace(-.42, .42, 7)) for j, y in enumerate((.55, .41, .27, .13))]
        L.linha([(-.46, .62), (.46, .62)], .06, OCRE, .3)
    elif nome == 'lotus': L.linha(ab([(0, .0), (-.03, .3), (.0, .5)]), .05, VERDE, .4); lotus(L.em(0, .45, .54), 'azul' if a != AZUL else 'branco', 7, 1., False)
    elif nome == 'papiro': q = L.p([(0, .60)])[0]; L.linha([(0, .0), (0, .62)], [.09, .06], VERDE2, .4); umbela(L.T, q[0], q[1], .42 * L.k, L.g, z=.006 + L.z0)
    elif nome == 'cobra': b_ = ab([(-.48, .10), (-.30, .26), (-.12, .10), (.08, .24), (.16, .50), (.10, .76), (.24, .90)], 9); f = mo.fita(b_, [.02, .08, .10, .12, .17, .19, .10]); L.forma(f, (a, OCRE2, (0, .2), (.2, .9)), z, .008, .05 * L.k, linha=ln); [L.linha([p + [-.05, .0], p + [.05, .015]], .014, TINTA, .4) for p in b_[24:48:4]]; L.forma(cv([(.16, .84), (.28, .97), (.44, .92), (.46, .85), (.30, .80)], 5), a, z + .003, .005, .03 * L.k, linha=ln); L.mancha(bola(.33, .90, .022), GESSO)
    elif nome == 'vaso': vaso(L.em(0, .02, .98), 'alto', a)
    elif nome == 'taca': vaso(L.em(0, .10, 1.35), 'taca', a)
    elif nome == 'barco': f = cv([(-.52, .62), (-.40, .30), (-.16, .16), (.18, .16), (.40, .30), (.52, .66), (.42, .50), (.18, .36), (-.18, .36), (-.42, .48)], 6); L.forma(caixa(-.14, .34, .14, .62), GESSO, z, .003, .03 * L.k, linha=ln); L.linha([(-.19, .64), (.19, .64)], .05, VERM, .3); [L.linha([(x, .36), (x, .60)], .02, b) for x in (-.07, 0, .07)]; L.forma(f, a, z + .003, .007, .05 * L.k, linha=ln); L.linha(ab([(-.40, .37), (0, .25), (.40, .38)]), .022, OCRE2)
    elif nome == 'besouro': [L.linha(ab([(s * .20, y), (s * .40, y + .10 * q), (s * .44, y + .22 * q)]), .04, TINTA, .4) for s in (1, -1) for y, q in ((.30, -1), (.48, .3), (.66, 1))]; L.forma(bola(0, .42, .27, .33), a, z, .012, .10 * L.k, linha=ln); L.linha([(0, .12), (0, .64)], .022, TINTA, .6); L.linha(ab([(-.25, .60), (0, .64), (.25, .60)]), .025, TINTA, .6); L.forma(cv([(-.18, .72), (0, .70), (.18, .72), (.14, .86), (0, .90), (-.14, .86)], 5), mix(a, '#101626', .3), z + .001, .006, .04 * L.k, linha=ln); L.ouro(bola(0, .95, .10), z, .006, .04 * L.k, linha=ln)
    elif nome == 'pena': f = cv([(-.06, .0), (.05, .0), (.10, .45), (.20, .82), (.08, .99), (-.12, .94), (-.16, .60)], 7); L.forma(f, GESSO, z, .006, .05 * L.k, linha=ln); L.linha(ab([(.0, .02), (.0, .5), (.05, .9)]), .03, b, .4); [L.linha([(-.14, .22 + i * .13), (-.0, .30 + i * .13), (.14, .24 + i * .13)], .014, TINTA, .3) for i in range(6)]
    elif nome == 'laco': L.forma(une(mo.fita(cv([(0, .46), (-.16, .72), (-.32, .86), (-.42, .74), (-.30, .56)], 7), .085), mo.fita(cv([(0, .46), (.16, .72), (.32, .86), (.42, .74), (.30, .56)], 7), .085), mo.fita(ab([(0, .46), (-.10, .26), (-.26, .02)]), [.10, .12, .15], (0, 0)), mo.fita(ab([(0, .46), (.10, .26), (.26, .02)]), [.10, .12, .15], (0, 0))), a, z, .008, .05 * L.k, linha=ln); L.forma(mo.fita([(-.15, .43), (.15, .43)], .11), VERM, z + .005, .006, .04 * L.k, linha=ln)
    elif nome == 'monte': L.forma(cv([(-.48, .10), (-.40, .42), (-.24, .60), (-.10, .40), (.0, .28), (.10, .40), (.24, .60), (.40, .42), (.48, .10)], 6), a, z, .008, .06 * L.k, linha=ln); [L.mancha(bola(x, y, .025), b) for x, y in ((-.3, .22), (-.2, .34), (.2, .34), (.3, .22), (-.1, .18), (.1, .18), (-.28, .45), (.28, .45))]; L.linha([(-.48, .10), (.48, .10)], .05, b, .3)
    elif nome == 'peixe': peixe(L.em(.04, .45, .88, .0), 'tilapia', False)
    elif nome == 'mao': L.forma(une(mo.fita([(-.50, .36), (-.12, .42)], [.15, .18]), cv([(-.16, .53), (.10, .56), (.44, .53), (.46, .47), (.42, .40), (.38, .33), (.10, .30), (-.16, .31)], 5), mo.fita(ab([(-.10, .50), (.02, .66), (.20, .68)]), [.09, .09, .06])), VERM2, z, .007, .05 * L.k, linha=ln); [L.linha([(.10, y), (.42, y)], .014, TINTA, .4) for y in (.375, .425, .48)]; L.ouro(mo.fita([(-.34, .30), (-.34, .48)], .06, (0, 0)), z + .003, .003, .02 * L.k, linha=(.012, TINTA))


def signos(ppm):
    """Invented signs, raised and painted on night blue: a frieze that looks like a prayer and says nothing. No group comes twice alike."""
    H = .60; T = _tira(H, L_ALTO, ppm, 19, AZUL); escada(T, .0, .062, .115, z=.006); escada(T, .538, .600, .115, z=.006); [T.ouro(caixa(-1, y, 8, y + .008), .004, .002, .004, tom=0) for y in (.070, .522)]
    y0, h = .098, .404; g = np.random.default_rng(23); cs = ((TURQ, GESSO, VERM), (OCRE, VERM, GESSO), (VERM2, OCRE2, GESSO), (VERDE2, OCRE2, VERM))
    A, La, P = ['pato', 'ibis', 'garca', 'junco', 'cobra', 'vaso', 'papiro', 'pena', 'laco', 'lotus'], ['olho', 'onda', 'cesto', 'barco', 'monte', 'peixe', 'mao'], ['sol', 'filhote', 'besouro', 'taca', 'sol', 'lotus']; usados = []; larga = dict(pato=.57, ibis=.37, garca=.33, junco=.15, cobra=.36, vaso=.17, papiro=.33, pena=.15, laco=.34, lotus=.30); meio = dict(olho=(.48, .90), onda=(.45, .72), cesto=(.36, .55), barco=(.40, .52), monte=(.34, .56), peixe=(.45, .50), mao=(.49, .42)); grupos = []
    def tira_(lista):
        c = [q for q in lista if q not in usados[-15:]] or lista; q = c[int(g.integers(len(c)))]; usados.append(q); return q
    def deitado(q, y, alto): k = min(.255, alto / meio[q][1]); return (q, 0, y - meio[q][0] * k, k)
    seq = [0, 1, 0, 2, 1, 0, 0, 1, 2, 0, 1, 0, 0, 2, 1, 0, 1, 0, 2, 0, 0, 1, 0, 1, 2, 0, 1, 0]; soma = 0.
    for t in seq:
        if t == 0: q = tira_(A); G = (larga[q], [(q, .05 if q == 'pato' else 0, 0, h * (.96 if q != 'pato' else 1.12))])
        elif t == 1: G = (.250, [deitado(tira_(La), h * .76, h * .43), deitado(tira_(La), h * .24, h * .43)])
        else: a, b = tira_(P), tira_(P); s_ = h * .46; G = (.330, [(a, -.088, h * .53, s_), (b, .088, h * .53, s_), deitado(tira_(La), h * .22, h * .42)])
        if soma + G[0] + .040 * (len(grupos) + 1) > L_ALTO: break
        grupos.append(G); soma += G[0]
    vao = (L_ALTO - soma) / len(grupos); x = vao / 2
    for i, (w, it) in enumerate(grupos):
        for q, dx, dy, k in it: _sg(T.em(x + w / 2 + dx, y0 + dy, k), q, cs[int(g.integers(4))])
        x += w + vao
    F = T.folha(vario=.12); return tempo(F, .15, .13, .05, '#cbbd99', .45)


def festao(T, y, n, queda):
    """A garland of petals hung along a wall, a bud at each nail."""
    u = T.w / n; cor = ('#6f9a58', GESSO, AZUL2, GESSO, '#6f9a58', VERM2)
    for i in range(n):
        x0 = (i + .5) * u; m = 22
        for k in range(m): t = (k + .5) / m; X, Y = x0 + t * u, y - .012 - queda * 4 * t * (1 - t); a = atan2(-queda * 4 * (1 - 2 * t), u); T.forma(cv([(X + p * cos(a) - q * sin(a), Y + p * sin(a) + q * cos(a)) for p, q in ((-.010, .010), (.010, .010), (.009, -.014), (0, -.026), (-.009, -.014))], 3), cor[k % 6], .004, .003, .008, linha=(.003, TINTA))
    for i in range(n): x0 = (i + .5) * u; L = T.em(x0, y - .018, .085, pi); lotus(L, ('azul', 'rosa')[i % 2], 5, .8, False); T.forma(bola(x0, y - .010, .014), OCRE, .010, .004, .012, linha=(.003, TINTA))


def procissao(P):
    """The offerings come in: bearers in white with their trays, jars and bunches, two garlanded oxen each led by a rope, the heron and the geese that
    walk among them. 9.4 m — a side wall — without two alike; nothing stands over its ends, nor where the back wall cuts it."""
    h = 1.60; T = Tela(L_PROC, h, 2048, 512, '#d9bd84', 2, True, False, 20); T.mancha(caixa(-1, 0, 11, 1.6), ('#bd8c4c', '#cfa869', (0, .1), (0, 1.5))); T.forma(caixa(-1, 1.556, 11, 1.70), AZUL, .010, .003, .008, linha=(.004, TINTA), tom=0); T.ouro(caixa(-1, 1.545, 11, 1.556), .010, .002, .004, tom=0); festao(T, 1.540, 20, .070); T.forma(caixa(-1, -.1, 11, .060), '#7d3324', .012, .003, .010, tom=0); T.forma(caixa(-1, .060, 11, .078), '#eadfc5', .010, .002, .005, tom=0); ch = .080; E = lambda x, k=1.27: T.em(x, ch, k); g = np.random.default_rng(2)
    for x, k in ((1.76, .72), (6.98, .74), (4.50, .52)): papiro(T, x, ch, ch + k, .11, .02, 1., .9, int(x * 10)); papiro(T, x + .07, ch, ch + k * .72, .09, .05, 1., .9, int(x * 10) + 1)
    def corda(L, M): a, b = L.p([(.745, .515)])[0], M.p([(-.262, .572)])[0]; T.linha(mo.bez(a, (a[0] + .10, a[1] - .12), (b[0] - .10, b[1] - .10), b, 20), .013, '#efe2c0', .5)
    vara = lambda L: L.linha(ab([(.250, .30), (.250, .560), (.27, .70), (.262, .84)]), [.014, .012, .010], '#7a4a2a', .5)
    pessoa(E(.48), 'longa', False, ((.265, .80), (.215, .64)), (-1, -1), 'touca', AZUL, 1., lambda L: ramalhete(L.em(.262, .735, .70, -.10), 7))
    pessoa(E(1.22), 'saiote', False, ((.300, .690), (.170, .690)), (-1, -1), 'curta', VERM, 1., None, lambda L: bandeja(L.em(.290, .725, .80), g))
    b1, m1 = T.em(2.62, ch, 1.02), E(3.86); boi(b1, '#b9683f', '#f0e6cf', .02, 'azul', 3); corda(b1, m1); pessoa(m1, 'saiote', False, ((.250, .560), (-.250, .575)), (-1, 1), 'curta', TURQ, 1., vara)
    pessoa(E(5.00, 1.15), 'longa', True, ((.250, .560), (.055, 1.03)), (-1, 1), 'longa', VERM, 1., lambda L: ramalhete(L.em(.262, .545, .50, -.35), 3, 'rosa'), lambda L: bandeja(L.em(.01, 1.025, .62), g))
    garca(T.em(5.74, ch, .74), 'para')
    pessoa(E(6.36), 'saiote', False, ((.300, .700), (.190, .660)), (-1, -1), 'curta', AZUL, 1., None, lambda L: vaso(L.em(.245, .700, .34), 'bojo', TURQ))
    pousa(T.em(6.86, ch + .08, .38), 'ganso', 'anda')
    b2, m2 = T.em(7.72, ch, .97), E(8.88, 1.20); boi(b2, '#4a3830', '#efe4cc', -.06, 'rosa', 8); corda(b2, m2); pessoa(m2, 'longa', True, ((.250, .560), (-.250, .575)), (-1, 1), 'longa', TURQ, 1., vara)
    for q in (.0, .018): T.linha([(-.1, .060 + q), (11, .060 + q)], .005, TINTA, .5)
    F = T.folha(vario=.08); tempo(F, .15, .14, .05, '#cdb98c', .4); a = F.assa(raios=(.003, .010, .028)); P.trim('procissao', 'procissao', (0, 1), h, L_PROC); return a


def empilha(nomes, H, L, set_, P, larg=8):
    """Strips one over the other in one picture (each its own rows, its edge rows repeated into the space between), and their names in the pack."""
    alto = [int(h * (H - larg * len(nomes)) / sum(h for _, h, _ in nomes)) for _, h, _ in nomes]; A = []; y = H; p = larg // 2
    for (nome, h, faz), n in zip(nomes, alto): F = faz(n / h); a = F.assa(raios=(.003, .009, .025)); assert MEIO or a[0].shape[0] == n, (nome, a[0].shape, n); print('  %-12s %4d linhas, %3.0f/m' % (nome, n, n / h)); A.append([np.pad(q, ((p, larg - p), (0, 0), (0, 0)), mode='edge') for q in a]); y0 = y - p; P.trim(nome, set_, ((y0 - n) / H, y0 / H), h, L); y -= n + larg
    out = [np.concatenate([q[k] for q in A], 0) for k in range(3)]; return [np.pad(q, ((0, max(0, H - q.shape[0])), (0, 0), (0, 0)), mode='edge') for q in out]


def baixas(P): return empilha([('nichos', 1.05, nichos), ('borda-piso', .40, borda_piso), ('batente', .30, batente), ('rodape', .25, rodape), ('degrau', .15, degrau)], 1024, L_BAIXO, 'baixas', P)
def altas(P): return empilha([('kheker', .60, kheker), ('signos', .60, signos), ('gola', .45, gola), ('toro', .16, toro)], 512, L_ALTO, 'altas', P)


# ------------------------------ the tiles ------------------------------
def _alabastro(h, w, ppm, seed):
    """→ colour, roughness: honey and milk in slow bands, as it lay in the ground."""
    n = ruido(h, w, .55 * ppm, seed, 4); n2 = ruido(h, w, .05 * ppm, seed + 1, 3); Y, X = np.mgrid[0:h, 0:w]; t = 2 * pi * (5 * Y / h + 2 * X / w) + n * 3.4 + n2 * .35; k = .5 + .5 * np.sin(t); k2 = .5 + .5 * np.sin(t * 3 + n * 5); c = lin(hexa('#efe4cd')) * np.ones((h, w, 1)); m = np.clip(k * .75 + k2 * .22 * k + n2 * .10, 0, 1)[..., None]; c += (lin(hexa('#d2b182')) - c) * m * .72; v = np.clip((k2 - .90) / .10, 0, 1)[..., None] * k[..., None]; c += (lin(hexa('#f7efdf')) - c) * v * .7; return c.astype(np.float32), (.30 + n2 * .05 + (1 - k) * .05).astype(np.float32)


def _ladrilho(P, nome, F, medida, **k): a = F.assa(**k); P.tile(nome, nome, medida); return a


def alabastro(P):
    """The floor and the dais: two slabs by two, each cut another way, a hair of a joint between them."""
    w = 2.4; F = Folha(w, w, 1024 / w, 2, True, True, ALAB, .3, 31, W=1024, H=1024) if not MEIO else Folha(w, w, 512 / w, 2, True, True, ALAB, .3, 31, W=512, H=512); a, b = _alabastro(F.H, F.W, F.W / w, 33), _alabastro(F.H, F.W, F.W / w, 38); a, b = [[up2(F, q) for q in u] for u in (a, b)]; y, x = np.mgrid[0:F.ny, 0:F.nx]; i, j = x * 2 // F.nx, y * 2 // F.ny; esc = np.array([[1., .94], [.965, 1.02]])[j, i]; m = ((i + j) % 2 == 0); F.c = np.where(m[..., None], a[0], b[0][::-1]) * esc[..., None]; F.r = np.where(m, a[1], b[1][::-1])
    d = np.minimum(*(np.abs((q / n * 2 + .5) % 1 - .5) / 2 * w for q, n in ((x, F.nx), (y, F.ny)))); g = 1 - suave(.0012, .0042, d); F.z -= g * .0035; F.c *= (1 - g * .55)[..., None]; F.r += g * .3; F.z += up2(F, ruido(F.H, F.W, .4 * F.px / F.ss, 3, 3)) * .0009; F.c = np.clip(F.c, 0, .8); return _ladrilho(P, 'alabastro', F, (w, w))


def reboco(P):
    """Bare plaster over mud: the float's long arcs, chopped straw, a warm uneven wash."""
    w = 2.4; n_ = 512; F = Folha(w, w, n_ / w, 2, True, True, '#d9c49c', .86, 41, W=n_, H=n_); up = lambda *a, **k: up2(F, ruido(n_, n_, *a, **k)); a, b, c = up(110, 1, 4), up(26, 2, 3), up(3, 3, 2); F.c *= (1 + a * .08 + b * .05 + c * .05)[..., None]; F.c += (lin(hexa('#c9a468')) - F.c) * np.clip(a * .8, 0, .22)[..., None]; g = np.random.default_rng(4); t = Tela(w, w, n_, n_, '#000000', 2, True, True, 4) if not MEIO else None
    F.z += a * .0035 + b * .0014 + c * .0004
    for k in range(260):
        x, y, a_, l = g.uniform(0, w), g.uniform(0, w), g.uniform(0, pi), g.uniform(.012, .035); m = F.mascara(lambda C_, p: C_.drawPath(mo.fita([(x, y), (x + cos(a_) * l, y + sin(a_) * l)], .0035), p)) if k < 90 else None
        if m is not None: F.c += (lin(hexa('#b98f4e' if k % 3 else '#efdfb8')) - F.c) * (m * .6)[..., None]; F.z += m * .0006 * (1 if k % 2 else -1)
    F.r += b * .05; F.c = np.clip(F.c, 0, .8); return _ladrilho(P, 'reboco', F, (w, w))


def ondas(P):
    """Water, as it is written: dark blue lines in points over blue."""
    w = 1.6; T = Tela(w, w, 512, 512, '#2f6f8e', 3, True, True, 43); g = np.random.default_rng(6); n, m = 14, 14; u = w / n
    for j in range(m):
        y = j * w / m
        for c, d, e in (('#173a5c', 0, .030), ('#7fb7b4', .030, .010)): T.linha([(i * u / 2, y + d + (.036 if i % 2 else 0) + .003 * sin(i * 2.4 + j)) for i in range(-1, 2 * n + 2)], e, c, .5)
    return _ladrilho(P, 'ondas', tempo(T.folha(corte=.002), 0, .12, .05, '#b9b48e', .4), (w, w))


def estrelas(P):
    """The night ceiling: gold stars of five long arms in quincunx on midnight blue, each cut a little differently, standing out of the plaster."""
    w = 3.6; T = Tela(w, w, 1024, 1024, '#1b3064', 2, True, True, 45, .82); n = 12; u = w / n; g = np.random.default_rng(9)
    for j in range(n):
        for i in range(n):
            x, y = (i + .5 * (j % 2) + .25) * u + g.normal(0, .004), (j + .5) * u + g.normal(0, .004); a0 = pi / 2 + g.normal(0, .05); R = .116 * g.uniform(.95, 1.05); p = []
            for q in range(5): a = a0 + q * 2 * pi / 5; e = R * g.uniform(.94, 1.05); p += [(x + e * cos(a - .055), y + e * sin(a - .055)), (x + e * 1.02 * cos(a), y + e * 1.02 * sin(a)), (x + e * cos(a + .055), y + e * sin(a + .055)), (x + R * .31 * cos(a + pi / 5), y + R * .31 * sin(a + pi / 5))]
            T.forma(bola(x, y, R * 1.02), None, -.0015, .0, .02); T.ouro(p, .001, .006, .013, linha=(.0045, '#0e1a3c')); T.forma(bola(x, y, R * .13), VERM, .007, .003, .012, linha=(.003, TINTA))
    F = T.folha(corte=.0018, mao=.0010, vario=.20, grao=.06, luva=.008); return _ladrilho(P, 'estrelas', tempo(F, .25, .035, .06, '#a9a698', .30, .06), (w, w), raios=(.004, .012, .035))


def espirais(P):
    """The aisles' ceiling: a net of spirals, every one led into its four neighbours, a flower in each space it leaves."""
    w = 2.4; T = Tela(w, w, 1024, 1024, '#254580', 2, True, True, 47); n = 4; u = w / n
    for j in range(n):
        for i in range(n): x, y = i * u, j * u; T.forma(bola(x + 1e-4, y + 1e-4, u * .232), (VERM, '#2f6d52')[(i + j) % 2], .001, .001, .01, linha=(.006, TINTA)); roseta(T, x, y, u * .190, GESSO, (OCRE, VERM2)[(i + j) % 2], 12, .003)
    t = np.linspace(0, 1.01, 40); cen = [((i + .5) * u, (j + .5) * u) for j in range(n) for i in range(n)]
    for esp, cor, z in ((.050, TINTA, .003), (.040, '#ecd9a4', .004)):
        b = skia.OpBuilder()
        for cx, cy in cen:
            for k in range(4): a = k * pi / 2 - (1 - t) * 4.9; r_ = .052 + (u / 2 - .052) * t ** 1.10; b.add(mo.fita(np.stack([cx + r_ * np.cos(a), cy + r_ * np.sin(a)], 1), esp, (0, 0)), skia.PathOp.kUnion_PathOp)
        T.forma(b.resolve(), cor, z, .005 if z > .003 else 0, .016, tom=0)
    for cx, cy in cen: T.forma(bola(cx, cy, .078), TINTA, z, 0, .01); T.ouro(bola(cx, cy, .068), z + .001, .006, .03); T.forma(bola(cx, cy, .026), VERM, z + .006, .002, .01, linha=(.004, TINTA))
    return _ladrilho(P, 'espirais', tempo(T.folha(vario=.12), .2, .07, .06, '#c9bd98', .4), (w, w))


# ------------------------------ the vulture, the falcon, the runner, the pool ------------------------------
def anel(L, r=.1):
    """The ring without end, tied to its bar, that the great birds carry."""
    L.ouro(une(bola(0, 0, r)), .012, .005, .02, linha=(r * .10, TINTA)); L.forma(bola(0, 0, r * .62), '#22407c', .010, .003, .02, linha=(r * .08, TINTA)); L.forma(mo.fita([(-r * 1.1, -r * 1.10), (r * 1.1, -r * 1.10)], r * .26, (0, 0)), VERM, .012, .004, .012, linha=(r * .08, TINTA))


def ave_real(T, x, y, E, ave='falcao', z=.010, abre=(.44, .215, .985, .120, .335, .37, .28)):
    """The great bird from the front, its head to the side, its wings laid out over the whole wall, each quill hung from them. E: half the span."""
    k = E; c = dict(falcao=dict(rem=[AZUL, '#2f7f8f'], ponta=TINTA, ponta1=OCRE, ponta1_de=.86, cob=[VERM], cob2=[OCRE2, TURQ], braco='#24497f', fio='#e6c27a', raque='#e6c27a'), abutre=dict(rem=['#8f3b28', '#d8b368'], ponta='#2a2430', ponta1=GESSO, cob=[TURQ, '#3b63a0'], cob2=[OCRE2], braco=VERM, fio='#f0d9a0', raque='#e9d6a4'))[ave]; ln = (.0052, TINTA)
    L0 = T.em(x, y, k)
    # the tail: a fan of long quills, banded
    for i in np.argsort([-abs(q) for q in range(-4, 5)]):
        a = (i - 4) * .105; pena(L0, ((i - 4) * .020, -.13), -pi / 2 + a, .40 - .012 * abs(i - 4), .066, c['rem'][i % 2], z - .001 + (4 - abs(i - 4)) * .0004, 0, ln, c['ponta'], c['raque'])
    for s in (-1, 1):
        L = T.em(x, y, k, 0, s < 0)
        asa(L, (.085, .115), abre[:2], abre[2:4], (-pi / 2 - .02, -.62), abre[4:], (11, 13), c, z, .98, ln, True, (.05, .16))
        # the leg and the ring it holds
        L.forma(mo.fita([(.045, -.085), (.095, -.155), (.150, -.205)], [.105, .078, .036]), GESSO if ave == 'falcao' else '#d8b368', z + .014, .005, .02, linha=ln); [L.linha([(.05 + i * .022, -.095 - i * .026), (.075 + i * .022, -.080 - i * .030)], .005, TINTA, .4) for i in range(4)]; anel(L.em(.215, -.262, .058 / .1), .1)
        for d in (-.030, .0, .030): L.forma(mo.fita([(.150, -.205), (.185 + d, -.215 + d * .3), (.205 + d, -.250)], [.022, .018, .007]), OCRE, z + .020, .004, .01, linha=(.004, TINTA))
    corpo = cv([(.0, .17), (.075, .150), (.115, .070), (.100, -.04), (.055, -.130), (.0, -.160), (-.055, -.130), (-.100, -.04), (-.115, .070), (-.075, .150)], 6); L0.forma(corpo, (GESSO, '#e3cfa2', (0, .1), (0, -.15)) if ave == 'falcao' else (VERM2, '#8f3b28', (0, .1), (0, -.15)), z + .016, .012, .06, linha=ln)
    with L0.dentro(corpo):
        for j in range(11):
            for i in range(-5, 6): px, py = (i + .5 * (j % 2)) * .026, .10 - j * .026; L0.forma(cv([(px - .010, py + .010), (px, py + .012), (px + .010, py + .010), (px, py - .014)], 4), (AZUL2 if ave == 'falcao' else OCRE2) if (i + j) % 2 else (TURQ if ave == 'falcao' else GESSO), z + .0165, .012, .06)
    # the collar, then the head to the side
    for i, (rr, q) in enumerate(((.125, AZUL), (.107, OCRE), (.090, VERM), (.073, TURQ), (.056, OCRE))): L0.forma([(rr * cos(a) * .95, .150 + rr * .92 * sin(a)) for a in np.linspace(pi * 1.0, pi * 2.0, 20)] + [(0, .165)], q, z + .020 + i * .0006, .004, .012, linha=(.0035, TINTA))
    if ave == 'falcao':
        hd = cv([(-.062, .135), (-.075, .20), (-.050, .262), (.010, .285), (.062, .262), (.090, .225), (.082, .185), (.066, .150), (.060, .130)], 6); L0.forma(hd, (AZUL2, '#24497f', (0, .28), (0, .14)), z + .024, .012, .05, linha=ln)
        with L0.dentro(hd): L0.mancha(cv([(.105, .235), (.055, .240), (.015, .215), (-.005, .165), (.010, .12), (.10, .12)], 6), '#f1e6cb'); L0.linha(ab([(.028, .205), (.018, .172), (.030, .140)], 5), [.016, .020, .004], TINTA, .4); L0.linha(ab([(.045, .205), (.058, .180), (.050, .158)], 5), [.010, .009, .003], TINTA, .4); [L0.linha(ab([(-.062 + i * .014, .15 + .02 * (i % 2)), (-.050 + i * .014, .20), (-.030 + i * .016, .25)], 4), .0035, '#d8c48c') for i in range(5)]
        L0.forma(cv([(.075, .250), (.105, .243), (.128, .212), (.124, .172), (.108, .196), (.078, .200)], 5), '#39424c', z + .026, .006, .02, linha=ln); L0.mancha(cv([(.074, .250), (.092, .247), (.092, .204), (.076, .202)], 4), OCRE); _olho(L0.em(.043, .222, .30), 0, 0, .050, '#b8752a')
    else:
        N = [(.0, .13), (-.012, .195), (.010, .250), (.050, .272)]; L0.forma(mo.fita(ab(N), [.085, .058, .046, .046]), '#c98a72', z + .024, .008, .03, linha=ln); [L0.linha(ab([(-.035, .150 + i * .018), (.0, .143 + i * .018), (.030, .152 + i * .018)], 4), .004, '#7d3324', .4) for i in range(5)]; hd = cv([(.030, .300), (.065, .304), (.100, .285), (.100, .258), (.060, .246), (.026, .258)], 6); L0.forma(hd, '#cf9680', z + .026, .007, .025, linha=ln); L0.forma(cv([(.092, .290), (.135, .283), (.164, .250), (.160, .215), (.145, .242), (.098, .256)], 5), '#3a3a40', z + .026, .005, .02, linha=ln); _olho(L0.em(.072, .280, .22), 0, 0, .050, '#3a241a')
    return L0


def _ceu(T, box, passo, r, seed, z=0.):
    g = np.random.default_rng(seed); x0, y0, x1, y1 = box; m = max(1, round((y1 - y0) / passo))
    for j in range(m):
        n = int((x1 - x0) / passo) - (j % 2)
        for i in range(n): x = x0 + (x1 - x0) * (i + .5 + .5 * (j % 2)) / (int((x1 - x0) / passo)); y = y0 + (j + .5) * (y1 - y0) / m; a0 = pi / 2 + g.normal(0, .06); T.ouro([(x + q * cos(a0 + k * pi / 5), y + q * sin(a0 + k * pi / 5)) for k in range(10) for q in ((r if k % 2 == 0 else r * .36),)], z, .004, .010, linha=(r * .035, '#0e1a3c'))


def abutre(P):
    """2.4 × 1.2: one of the vultures that fly along the nave's ceiling, on the same blue, between two bands."""
    w, h = 2.4, 1.2; T = Tela(w, h, 1024, 512, '#1b3064', 2, False, False, 51, .82); T.forma(caixa(-1, h - .066, 3, h + .1), OCRE, .003, .002, .006, tom=0); T.forma(caixa(-1, -.1, 3, .066), OCRE, .003, .002, .006, tom=0)
    for y in (.014, h - .052): T.forma(caixa(-1, y, 3, y + .038), VERM, .005, .002, .006, tom=0); [T.forma(caixa(i * .12 + .012, y + .007, i * .12 + .108, y + .031), (AZUL, VERDE)[i % 2], .006, .002, .005, linha=(.003, TINTA)) for i in range(20)]
    for x, y in ((.16, .22), (.42, .16), (2.24, .22), (1.98, .16), (.10, 1.02), (.62, 1.05), (.92, 1.03), (1.78, 1.05), (1.46, 1.05), (2.30, 1.02), (.80, .15), (1.60, .15), (.14, .55), (2.26, .55), (.36, 1.04), (2.04, 1.04)): T.ouro([(x + (.050 if k % 2 == 0 else .017) * cos(pi / 2 + k * pi / 5), y + (.050 if k % 2 == 0 else .017) * sin(pi / 2 + k * pi / 5)) for k in range(10)], .001, .004, .010, linha=(.004, '#0e1a3c'))
    ave_real(T, w / 2, .665, 1.02, 'abutre', .004); return _sai(P, 'abutre', tempo(T.folha(vario=.14), .2, .10, .05, '#b9ae96', .35), w, h)


def falcao(P):
    """5.0 × 2.6, behind the throne: the great falcon, its wings over the whole wall, the disc on its head — cut down into the stone, then painted."""
    w, h = 5.0, 2.6; T = Tela(w, h, 2048, 1024, '#1c3468', 2, False, False, 53, .80); cx = w / 2
    # the disc's light: long thin rays, only cut; the sky over it, the papyrus at its two sides, the ground
    for i in range(-9, 10): a = -pi / 2 + i * .155; T.linha([(cx + .46 * cos(a), 2.10 + .46 * sin(a)), (cx + 3.2 * cos(a), 2.10 + 3.2 * sin(a))], [.010, .022], '#b98a3e', .9)
    T.forma(caixa(-1, 2.40, 6, 2.7), '#122450', .001, .001, .006, tom=0); _ceu(T, (.0, 2.42, w, 2.585), .165, .062, 5, .002)
    for s in (0, 1):
        x0 = 0 if s == 0 else w - .075; T.forma(caixa(x0 - .01, -.1, x0 + .085, 2.40), TINTA, .001, .001, .004, tom=0); T.forma(caixa(x0 + .008, -.1, x0 + .067, 2.40), '#e6dabd', .0014, .001, .004, tom=0); [T.forma(caixa(x0 + .015, i * .125 + .022, x0 + .060, i * .125 + .120), (AZUL, VERM, VERDE, OCRE)[i % 4], .002, .0014, .006, linha=(.0035, TINTA)) for i in range(19)]
    T.forma(caixa(-1, -.1, 6, .10), '#122450', .001, .001, .006, tom=0); [T.linha([(.08 + i * .1, .022 + d + (.026 if i % 2 else 0)) for i in range(50)], .010, '#7fb7b4', .4) for d in (0, .036)]
    for s in (-1, 1):
        for d, y, r_, q in ((2.24, .98, .20, 1), (2.02, .72, .18, 2), (1.80, .92, .19, 3), (1.56, .62, .17, 4), (1.33, .74, .165, 5)): papiro(T, cx + s * d, .10, y, r_, s * .03, 1., .95, q + (7 if s > 0 else 0), .001)
        for d, r_, q in ((1.92, .15, 'azul'), (1.68, .14, 'rosa'), (1.44, .145, 'azul'), (1.20, .13, 'rosa'), (2.14, .13, 'azul')): T.forma(mo.fita([(cx + s * d, .09), (cx + s * d, .31)], .018), VERDE, .001, .002, .008, linha=(.003, TINTA)); lotus(T.em(cx + s * d, .30, r_), q, 7)
    ave_real(T, cx, 1.26, 2.00, 'falcao', .002, (.42, .265, .925, .325, .335, .43, .38)); d = (cx + .02, 2.105); T.ouro(bola(*d, .272), .012, .020, .16, linha=(.014, TINTA)); T.forma(bola(*d, .204), VERM, .020, .016, .16, linha=(.010, TINTA)); [T.ouro(bola(d[0] + .238 * cos(a), d[1] + .238 * sin(a), .014), .026, .006, .015, linha=(.004, TINTA)) for a in np.linspace(0, 2 * pi, 25)[:-1]]
    F = T.folha(corte=.0028, afunda=.016, vario=.10, luva=.003); f = F.ids == 0; rim = f & (nd.distance_transform_edt(f) < .0095 * f.shape[1] / w); g = nd.gaussian_filter(rim.astype(np.float32), .7)[..., None]; F.c = F.c * (1 - .9 * g) + lin(hexa('#d9ab55')) * .9 * g  # (the night behind it, as behind everything high in this hall; a line of ochre round each thing parts it from the dark)
    return _sai(P, 'falcao', tempo(F, .15, .12, .08, '#b9b48e', .35, .20), w, h)


def esteira(P):
    """2.4 × 2.4: the great mats of coloured reed that hung on the walls of the living rooms: nets of stepped lozenges between plain bands, every rush counted — quiet from afar."""
    w = 2.4; T = Tela(w, w, 1024, 1024, '#e2d0a2', 2, True, True, 61, .84); q = w / 160; X = lambda k: k * q  # (q: a rush, a centimetre and a half; everything stands on it)
    P_ = ((VERM, '#e2d0a2', AZUL, OCRE), (VERDE, '#e2d0a2', VERM, OCRE2)); faixa = 40                                             # (four mats side by side, each .60: a band, a net, a band)
    degrau = lambda cx, cy, r: [(cx + X(a), cy + X(b)) for a, b in sum(([(r - 2 * i, 2 * i), (r - 2 * i, 2 * i + 2)] for i in range(r // 2)), [])]
    def losango(cx, cy, r): d = [(x - cx, y - cy) for x, y in degrau(cx, cy, r)]; c = d + [(-x, y) for x, y in d[::-1]] + [(-x, -y) for x, y in d] + [(x, -y) for x, y in d[::-1]]; return [(cx + x, cy + y) for x, y in c]
    for m in range(4):
        x0 = X(m * faixa); C_ = P_[m % 2]
        for a, b, cor in ((0, 1, TINTA), (1, 4, C_[2]), (4, 5, '#efe3c4'), (5, 6, TINTA), (34, 35, TINTA), (35, 36, '#efe3c4'), (36, 39, C_[2]), (39, 40, TINTA)): T.forma(caixa(x0 + X(a), -1, x0 + X(b), 4), cor, .0006, .0006, .004, tom=0)
        for j in range(8):
            cy = X(20 * j + 10); cx = x0 + X(20)
            for r, cor, z in ((14, TINTA, .001), (12, C_[0], .0014), (8, C_[1], .0018), (6, C_[2], .0022), (2, C_[3], .0026)): T.forma(losango(cx, cy, r), cor, z, .0006, .004, tom=0)
            for s in (-1, 1): [T.forma(losango(cx + s * X(14), cy + X(10), r), cor, .001 + .0004 * i, .0006, .004, tom=0) for i, (r, cor) in enumerate(((4, TINTA), (2, C_[3])))]
    F = T.folha(corte=.0004, vario=.16); fios = lambda A: (lambda y, x: (np.abs(np.sin(np.pi * y * 160)) ** .5, np.sin(np.pi * x * 80) * np.where((y * 160).astype(int) % 2 == 0, 1, -1)))(*(np.mgrid[0:A.shape[0], 0:A.shape[1]] / A.shape[0])); a, b = fios(F.z); F.z = F.z + .0013 * a + .0003 * b; a, b = fios(F.c); F.c = F.c * (.80 + .22 * a + .05 * b)[..., None]
    return _ladrilho(P, 'esteira', tempo(F, 0, .05, .05, '#c9b98e', .25), (w, w))


def passadeira(P):
    """2.2 × 6.0, from the door to the throne: the nine bows laid under the feet, each in its own field, lotus between them, a border of buds."""
    w, h = 2.2, 6.0; T = Tela(w, h, 1024, 2048, '#e6d2a2', 2, False, False, 55, .60); bz = .0004
    for a, b, c in ((0, .030, TINTA), (.030, .070, VERM), (.070, .084, '#ecdfc0'), (.084, .27, '#ecd9ab'), (.27, .284, '#ecdfc0'), (.284, .30, TINTA)): T.forma(caixa(a, a, w - a, h - a), c, bz + a * .001, .0003, .003, tom=0)
    T.forma(caixa(.30, .30, w - .30, h - .30), '#22407c', .0008, .0003, .003, tom=0)
    def orla(x, y, g, i): L = T.em(x, y, .150, g); L.z0 = -.004; lotus(L, ('azul', 'rosa')[i % 2], 7, .92) if i % 2 == 0 else botao(L, ('azul', 'rosa', 'branco')[i % 3])
    ny, nx = 29, 9
    for i in range(ny): y = .30 + (h - .60) * (i + .5) / ny; orla(.262, y, pi / 2, i); orla(w - .262, y, -pi / 2, i)
    for i in range(nx): x = .30 + (w - .60) * (i + .5) / nx; orla(x, .262, pi, i); orla(x, h - .262, 0, i)
    # nine fields of dark blue scales with a bow in each; between one and the next, a red band of lotus open and shut
    H_ = (h - .60 - .04) / 9; hb = .185
    for i in range(9):
        y0 = .32 + i * H_; T.forma(caixa(.30, y0, w - .30, y0 + hb), '#8a3526', .0008, .0003, .003, tom=0); [T.forma(caixa(.30, y0 + d, w - .30, y0 + d + e), c, .0012, .0004, .003, linha=(.003, TINTA), tom=0) for d, e, c in ((.0, .014, OCRE), (hb - .014, .014, OCRE))]
        for q in range(11):
            x = .40 + (w - .80) * q / 10; L2 = T.em(x, y0 + .030, .125 if q % 2 == 0 else .120); L2.z0 = -.004; lotus(L2, ('azul', 'branco')[(q // 2 + i) % 2], 7) if q % 2 == 0 else botao(L2, 'branco')
        f = caixa(.30, y0 + hb, w - .30, y0 + H_); T.forma(f, '#1f3a72', .0008, .0003, .003, tom=0); escamas_em(T.em(0, 0), f, (.28, y0 + hb - .05, w - .26, y0 + H_ + .05), .060, '#3f64a0', .0045, 1, .62, .75)
        yc = y0 + hb + (H_ - hb) * .5; L = T.em(w / 2, yc - .055, 1.46); L.z0 = -.003; arco = ab([(-.50, -.035), (-.43, -.015), (-.30, .085), (-.12, .115), (.0, .085), (.12, .115), (.30, .085), (.43, -.015), (.50, -.035)], 10); L.linha([(-.485, -.030), (.485, -.030)], .010, '#efe2c0', .5); L.forma(mo.fita(arco, [.018, .034, .044, .044, .040, .044, .044, .034, .018]), (OCRE, '#b5713c')[i % 2], .0045, .0016, .012, linha=(.008, TINTA)); L.linha(arco + [0, .006], [.004, .010, .010, .004], '#f3dfae', alfa=.8)
        for x, y, d in ((-.30, .085, -.010), (.30, .085, .010), (-.12, .115, 0), (.12, .115, 0), (-.40, .015, -.02), (.40, .015, .02)): L.forma(mo.fita([(x - d * .6, y - .030), (x + d * .6, y + .030)], .026, (0, 0)), VERM if i % 3 else TURQ, .005, .0008, .006, linha=(.005, TINTA))
        L.forma(mo.fita([(-.038, .090), (.038, .090)], .052, (0, 0)), GESSO, .005, .0008, .006, linha=(.005, TINTA)); [L.linha([(x, .066), (x, .114)], .005, TINTA, .4) for x in (-.02, 0, .02)]
    T.niv = [v * .5 for v in T.niv]; T.red = [v * .5 for v in T.red]; F = T.folha(corte=.0006, mao=.0002); return _sai(P, 'passadeira', tempo(F, .30, .14, .08, '#cdb98c', .30, .08), w, h)


def tanque(P):
    """4.0 × 4.0: the garden pool painted on the floor, seen as they saw one — the water from above, and everything about it from where it looks best:
    the reeds lying outward on the four banks, the ducks and the fish from the side."""
    w = 4.0; T = Tela(w, w, 1024, 1024, '#dcbf83', 2, False, False, 57, .58); g = np.random.default_rng(12); A0, A1 = .66, w - .66
    for a, c in ((0, TINTA), (.018, VERM), (.055, '#ecdfc0'), (.068, '#d9bd80')): T.forma(caixa(a, a, w - a, w - a), c, .0004, .0003, .003, tom=0)
    # the four banks: reeds, poppies, cornflowers, mandrake with its yellow fruit
    for lado in range(4):
        a = lado * pi / 2; R = lambda x, y: (w / 2 + (x - w / 2) * cos(a) - (y - w / 2) * sin(a), w / 2 + (x - w / 2) * sin(a) + (y - w / 2) * cos(a)); n = 20
        for i in range(n):
            x = .62 + (w - 1.24) * (i + .5) / n; q = R(x, A1 + .06); k = (i * 7 + lado * 3) % 5; L = T.em(q[0], q[1], 1., a); L.z0 = -.002
            if k in (0, 3): L.linha(ab([(0, 0), (g.normal(0, .015), .20), (0, .34)]), [.024, .018, .014], VERDE, .4); q2 = L.p([(0, .33)])[0]; umbela(T, q2[0], q2[1], .125, a, 1., 1., .002, g)
            elif k == 1: L.linha(ab([(0, 0), (.01, .22), (0, .36)]), .012, VERDE, .4); L.forma(cv([(0, .34), (.055, .37), (.075, .44), (.03, .455), (0, .43), (-.03, .455), (-.075, .44), (-.055, .37)], 5), VERM, .003, .001, .01, linha=(.006, TINTA)); [L.linha(ab([(0, .06), (s * .05, .13), (s * .075, .22)]), [.016, .020, .004], VERDE2, .4) for s in (-1, 1)]
            elif k == 2: [L.forma(mo.fita(ab([(0, .0), (d * .5, .14), (d, .24)]), [.030, .046, .006], (0, 0)), VERDE2 if d > 0 else VERDE, .003, .001, .01, linha=(.006, TINTA)) for d in (-.11, .11, -.045, .045)]; [L.forma(bola(d, y, .030), OCRE, .005, .002, .02, linha=(.006, TINTA)) for d, y in ((-.05, .27), (.05, .28), (0, .20))]
            else: L.linha(ab([(0, 0), (-.01, .20), (0, .33)]), .012, VERDE, .4); [L.forma(mo.fita([(0, .32), (sin(b) * .075, .32 + cos(b) * .075)], [.010, .030], (0, 0)), AZUL2, .003, .001, .008, linha=(.005, TINTA)) for b in np.linspace(-1.1, 1.1, 5)]; [L.linha(ab([(0, .08), (s * .04, .15), (s * .05, .25)]), [.012, .014, .004], VERDE, .4) for s in (-1, 1)]
        q = R(w - .36, w - .36); L = T.em(q[0], q[1], 1., a - pi / 4); [L.forma(mo.fita(ab([(0, -.20), (sin(b) * .13, -.05 + cos(b) * .06), (sin(b) * .27, -.12 + cos(b) * .32)]), [.020, .034, .004], (0, 0)), (VERDE, VERDE2)[int(b * 10) % 2], .002, .001, .01, linha=(.006, TINTA)) for b in np.linspace(-1.2, 1.2, 9)]; [L.forma(bola(d, -.12, .030), '#9a4a2c', .004, .002, .02, linha=(.006, TINTA)) for d in (-.05, .0, .05)]
    # the kerb and the water
    for a, c, z in ((.0, TINTA, .001), (.012, '#e9dcc0', .002), (.105, TINTA, .0), (.115, '#2f6f8e', -.004)): T.forma(caixa(A0 - .10 + a, A0 - .10 + a, A1 + .10 - a, A1 + .10 - a), c, z, .001, .004, tom=0)
    ag = caixa(A0 + .016, A0 + .016, A1 - .016, A1 - .016)
    for i in range(23):
        for s in (0, 1): b = A0 - .06 + i * .122; [T.linha(q, .004, '#a08a62', .5) for q in ([(b, A0 - .088), (b, A0 + .003)], [(b, A1 - .003), (b, A1 + .088)], [(A0 - .088, b), (A0 + .003, b)], [(A1 - .003, b), (A1 + .088, b)])]
    with T.dentro(ag): ziguezague(T, A0, A1, A0 + .02, A1, .085, .150, .017, .010, '#17395a', 4, .9)
    c = w / 2
    for x, y, r_, a in ((c - .02, c + .05, .27, 0), (c - .30, c - .14, .20, .5), (c + .28, c - .18, .21, -.4)): L = T.em(x, y, r_, a); L.z0 = -.006; f = [(0, 0)] + [(cos(t), sin(t)) for t in np.linspace(.22 - pi / 2, 1.5 * pi - .22, 30)]; L.forma(f, ('#7fa763', '#3f7a50', (0, 0), 1.), .003, .001, .02, linha=(.028, '#1d3a2c')); [L.linha([(0, 0), (.86 * cos(t), .86 * sin(t))], [.03, .010], '#2b5a40', .4) for t in np.linspace(.5 - pi / 2, 1.5 * pi - .5, 9)]
    for x, y, r_, q in ((c + .02, c + .13, .26, 'azul'), (c - .36, c - .22, .20, 'rosa'), (c + .36, c - .26, .20, 'branco')): L = T.em(x, y - .08, r_); L.z0 = -.003; lotus(L, q, 9)
    for x, y, r_, q in ((A0 + .34, A1 - .30, .17, 'azul'), (A1 - .32, A1 - .34, .16, 'rosa'), (A0 + .30, A0 + .26, .16, 'branco'), (A1 - .34, A0 + .24, .17, 'azul')): T.linha(ab([(x + .02, y - .16), (x - .02, y - .08), (x, y)]), .014, '#2b5f46', .4); L = T.em(x, y, r_); L.z0 = -.003; lotus(L, q, 7); L = T.em(x + .16, y - .06, .12, -.4); L.z0 = -.003; botao(L, q); T.linha(ab([(x + .03, y - .16), (x + .12, y - .12), (x + .16, y - .06)]), .010, '#2b5f46', .4)
    for x, y, k, e, v in ((c - .72, c + .52, .52, 'marreco', 0), (c + .62, c + .62, .50, 'arrabio', 1), (c + .88, c - .06, .46, 'azul', 1), (c - .92, c - .32, .46, 'ganso', 0)): L = T.em(x, y, k, 0, bool(v)); L.z0 = -.003; pousa(L, e)
    for x, y, k, a, t, v in ((c - .05, c + .88, .46, .05, 'tilapia', 0), (c - .10, c - .62, .52, -.06, 'tilapia', 1), (c + .52, c - .82, .42, .05, 'tainha', 0), (c - .62, c - .86, .44, .08, 'bagre', 1), (c + .10, c + .50, .30, .1, 'tainha', 1), (c - 1.02, c + .12, .28, .1, 'tilapia', 0), (c + .98, c + .30, .28, -.1, 'tainha', 1)): L = T.em(x, y, k, a, bool(v)); L.z0 = -.003; peixe(L, t)
    T.niv = [v * .5 for v in T.niv]; T.red = [v * .45 for v in T.red]; F = T.folha(corte=.0007, mao=.0002, vario=.10); return _sai(P, 'tanque', tempo(F, .30, .12, .07, '#cdb98c', .30, .08), w, w)


FAZ = dict(pantano=pantano, baixas=baixas, falcao=falcao, estrelas=estrelas, altas=altas, procissao=procissao, passadeira=passadeira, tanque=tanque, espirais=espirais, abutre=abutre, alabastro=alabastro, reboco=reboco, ondas=ondas, esteira=esteira)
# (how each picture is kept: colour, relief, ORM — the quality, and how many times its fine grain is thinned first)
w = lambda q, *f: ('webp', q, *f)
GUARDA = dict(pantano=dict(heroi=1, a=w(67), n=w(38), o=w(26)), falcao=dict(heroi=1, a=w(58), n=w(38), o=w(24)), baixas=dict(a=w(66), n=w(44), o=w(28)), altas=dict(a=w(64), n=w(44), o=w(34)), procissao=dict(a=w(70), n=w(44), o=w(34)), estrelas=dict(a=w(70), n=w(46), o=w(20)), passadeira=dict(a=w(68), n=w(36, 1.4), o=w(28, 1.4)), tanque=dict(a=w(62), n=w(36, 1.4), o=w(30, 1.4)), espirais=dict(a=w(62), n=w(38), o=w(20)), abutre=dict(a=w(62), n=w(42), o=w(32)), alabastro=dict(a=w(72), n=w(34, 1.8), o=w(28, 1.8)), reboco=dict(a=w(84), n=w(74), o=w(40, 1.8)), ondas=dict(a=w(68), n=w(42), o=w(28)), esteira=dict(a=w(50), n=w(70), o=w(20)))


if __name__ == '__main__':
    if MEIO:                                            # (a quick look at half the size: nothing kept)
        os.makedirs(DIR, exist_ok=True)
        for nome in [a for a in sys.argv[1:] if not a.startswith('--')] or FAZ: t = time.time(); a = FAZ[nome](Pacote('egipcio')); ver(a, os.path.join(DIR, nome + '-meio.png')); print('%s: %s, %.1f s' % (nome, a[0].shape, time.time() - t), flush=True)
    else: of.banca(FAZ, GUARDA, '-2')
