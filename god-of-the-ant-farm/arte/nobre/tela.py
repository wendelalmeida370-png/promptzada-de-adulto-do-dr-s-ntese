# tela: the sheet on which a thing is painted and carved at once — for the peoples who draw by the outline (the Egyptians made it; D-1216):
# each shape lays its flat paint, its level of the stone and how its edge is rounded together; a line is painted and cut. A figure is
# drawn once, in its own measures, in a Lugar (its place, size, turn, side). `folha` gives back the Folha of relevo.py with the
# painter's hand in it; `tempo` lays the years over it.
#   T = Tela(w, h, W, H, '#efe6d0', em_x=True); L = T.em(1.2, .4, .8)            # metres; a place at (1.2, .4), .8 of its size
#   L.forma(cv([(0, 0), …]), '#a4452c', z=.004, linha=(.006, TINTA)); F = tempo(T.folha()); return F.assa()
import sys
from contextlib import contextmanager
from math import pi, sin, cos, atan2, hypot
from relevo import *
import skia
from scipy import ndimage as nd
import motivos as mo
from afresco import veios

MEIO = '--meio' in sys.argv                           # (a quick look at half the pixels)
FOLHA_OURO, OURO_ASP = '#f0c674', .33                 # (leaf as the material reads it: see js/nobre3d.js, the precious)
GESSO, TINTA = '#efe6d0', '#241a17'                   # (the lime under the paint, the soot of the line)
AZUL2, TURQ, PRETO, VERM, OCRE, OURO = '#4d74a8', '#2f7f8f', '#1c1a18', '#a4452c', '#d9a441', '#c9983f'  # (a wing's colours, unless told)


def mix(a, b, k): A, B = hexa(a), hexa(b); return '#%02x%02x%02x' % tuple(int(round(float(v) * 255)) for v in A + (B - A) * k)
def _c(cor, k=1.): r, g, b = (int(round(min(1, float(v) * k) * 255)) for v in hexa(cor)); return skia.Color(r, g, b)


# ------------------------------ the sheet on which a thing is painted and carved at once ------------------------------
class Tela:
    """w × h metres at W × H pixels. Each `forma` lays its paint, its level (z, metres over the ground), how it is rounded at its edge
    (red, the height of the rounding; omb, how far in it goes), its roughness and its metal; a line is painted and cut (cava)."""
    def __init__(self, w, h, W, H, fundo=GESSO, ss=2, em_x=True, em_y=False, seed=1, asp=.74):
        if MEIO: W, H, ss = W // 2, H // 2, 2
        self.F = Folha(w, h, W / w, ss, em_x, em_y, fundo, asp, seed, W=W, H=H); F = self.F; self.w, self.h = w, h; self.rng = np.random.default_rng(seed)
        self.sup = [skia.Surface(F.nx, F.ny) for _ in range(3)]; self.cs = [s.getCanvas() for s in self.sup]; self.niv, self.red, self.omb, self.asp, self.met, self.tom = [0.], [0.], [.01], [asp], [0.], [0.]; self.pena = 0.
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
        """A line round a shape: even — or, where the sheet's `pena` is told, swelling to one side as under a brush held aslant."""
        path = self._p(path); f = dict(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=float(w), StrokeJoin=skia.Paint.kRound_Join, StrokeCap=skia.Paint.kRound_Cap)
        if cor: self._d(0, path, skia.Paint(Color=_c(cor), **f), w)
        if cor and self.pena: q = skia.Path(path); q.offset(float(w * self.pena), float(-w * self.pena)); self._d(0, q, skia.Paint(Color=_c(cor), **dict(f, StrokeWidth=float(w * .8))), w)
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
