# nordico_b: ten tablets of the northern carvers, «o entalhe» — the beasts and the omens (Fenrir, Jörmungandr, Sleipnir, the ravens, the frost
# giant, the draugr, Ragnarök, Yggdrasil, the runes, the great winter) — and the carver's bench they are cut on (Talho), which any hand may borrow.
#   bash …/py.sh oficina/povos/nordico_b.py fenrir      # one picture;  --meio: half size;  --folha: the sheet of all
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from carta import *
from entrelaco import Trama
from afresco import rumo
import skia
from scipy import ndimage as nd

TREVA, OSSO, CARVALHO = '#170f0b', '#e2d3ae', '#7a4e2a'                # (the dark of a cut, bone, the oak under every paint)
OURO_, PRATA = '#f0c674', '#d9dad6'                                    # (leaf and silver as the material reads them)
bz = lambda a, b, c, d, n=20: mo.bez(a, b, c, d, n)
u01 = lambda n: np.linspace(0, 1, n)


# ------------------------------ the carver's bench ------------------------------
class Talho:
    """A board of oak, 0.80 × 0.90 m, cut and painted piece by piece: every `forma` is laid over what is there, with its own height and its own
    rounding, the shade it throws, its paint darker at the rim. All in metres, y up. Only the window a piece needs is touched, so hundreds are cheap."""
    def __init__(self, seed=1, cor=CARVALHO):
        W, H = (320, 360) if MEIO else (640, 720)
        self.F = F = Folha(LARG, ALTO, W / LARG, 2, False, False, cor, .66, seed, W=W, H=H)
        self.rng = np.random.default_rng(seed)
        self.seed = seed
        self.p = F.px
        self.fino = np.clip(ruido(F.ny, F.nx, .05 * F.px, seed + 77, 4, False, False) * 1.2, 0, 1); self.largo = ruido(F.ny, F.nx, .22 * F.px, seed + 78, 4, False, False)
        self.X = ((np.arange(F.nx) + .5) / F.px)[None].astype(np.float32); self.Y = ((F.ny - np.arange(F.ny) - .5) / F.py)[:, None].astype(np.float32)

    # -- the ground
    def tabuas(self, cor, n=5, pe=True, fundo=.0022, escuro=None, tinta_=None, k=.85, tortas=.004, z=.0009):
        """The board's face: n planks (pe: standing), each with its own grain; tinta_: the paint over them, thin, the grain through it."""
        F = self.F
        h, w = F.ny, F.nx
        lado = w if pe else h
        compr = h if pe else w
        cortes = np.linspace(0, lado, n + 1) + np.r_[0, self.rng.normal(0, .10, n - 1) * lado / n, 0]
        T = np.zeros((lado, compr), np.float32)
        B = np.zeros((lado, compr), np.float32)
        for i in range(n):
            a, b = int(cortes[i]), int(cortes[i + 1])
            t, fi, no = lenha(b - a, compr, F.px, self.seed + 11 * i, .013 + .006 * self.rng.random())
            T[a:b] = t * .75 - fi * .18
            y = np.arange(b - a) / F.px
            d = np.minimum(y, y[-1] - y)
            B[a:b] = np.clip(d / .004, 0, 1)[:, None] ** .5
            T[a:b] += self.rng.normal(0, .06)
        if pe: T, B = T.T, B.T
        a, b = lin(hexa(cor)), lin(hexa(cor)) * .36; c = a + (b - a) * np.clip(T, -.1, 1)[..., None]
        if tinta_:
            q = lin(hexa(tinta_)) * (1 - .42 * np.clip(T, 0, 1) + .22 * self.largo)[..., None]
            g = np.clip(k * (1 - self.fino * .55) , 0, 1)[..., None]
            c = c + (q - c) * g
        F.c[:] = np.clip(c * (.45 + .55 * B)[..., None], 0, 1); F.z[:] = (B - 1) * fundo * 1.4 - np.clip(T, 0, 1) * z; return self

    def _jan(self, x0, y0, x1, y1, pad):
        p = self.p
        F = self.F
        a, b = max(0, int((x0 - pad) * p)), min(F.nx, int((x1 + pad) * p) + 2)
        c, d = max(0, int(F.ny - (y1 + pad) * p) - 1), min(F.ny, int(F.ny - (y0 - pad) * p) + 2)
        return (slice(c, d), slice(a, b)) if a < b and c < d else None

    def masc(self, a, pad=.012):
        """The mask of an outline (points, a path, a list of either) in its own window → (window, mask)."""
        ps = a if isinstance(a, list) and len(a) and (isinstance(a[0], skia.Path) or np.ndim(a[0]) == 2) else [a]
        ps = [q if isinstance(q, skia.Path) else mo.via(q, True) for q in ps]
        bs = [q.getBounds() for q in ps]
        I = self._jan(min(b.left() for b in bs), min(b.top() for b in bs), max(b.right() for b in bs), max(b.bottom() for b in bs), pad)
        if I is None: return None
        h, w = I[0].stop - I[0].start, I[1].stop - I[1].start
        s = skia.Surface(w, h)
        c = s.getCanvas()
        c.clear(skia.ColorBLACK)
        c.translate(-I[1].start, self.F.ny - I[0].start)
        c.scale(self.p, -self.p)
        t = skia.Paint(AntiAlias=True, Color=skia.ColorWHITE)
        for q in ps: c.drawPath(q, t)
        return I, s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., 0].astype(np.float32) / 255

    def _corta(self, I, m, dentro):
        if dentro is None: return m
        J, q = dentro
        o = np.zeros_like(m)
        a, b = max(I[0].start, J[0].start), min(I[0].stop, J[0].stop)
        c, d = max(I[1].start, J[1].start), min(I[1].stop, J[1].stop)
        if a < b and c < d: o[a - I[0].start:b - I[0].start, c - I[1].start:d - I[1].start] = q[a - J[0].start:b - J[0].start, c - J[1].start:d - J[1].start]
        return m * o

    def _cor(self, cor, I):
        """A colour, or a run of them along a line: (c0, c1, (x0, y0), (x1, y1)); or from a centre: (c0, c1, (x, y), r)."""
        if isinstance(cor, str): return lin(hexa(cor))
        a, b, u, v = cor; X, Y = self.X[:, I[1]], self.Y[I[0]]; a, b = lin(hexa(a)), lin(hexa(b))
        t = np.hypot(X - u[0], Y - u[1]) / v if np.ndim(v) == 0 else ((X - u[0]) * (v[0] - u[0]) + (Y - u[1]) * (v[1] - u[1])) / ((v[0] - u[0]) ** 2 + (v[1] - u[1]) ** 2)
        t = np.clip(t, 0, 1)[..., None]; return a + (b - a) * t * t * (3 - 2 * t)

    def forma(self, a, cor, z=.004, alto=.010, omb=None, jeito='redondo', sombra=.5, sr=.006, borda=.35, tom=.05, asp=.58, metal=0, dentro=None, soma=False, seco=.10,
        k=1., vale=0.):
        """Lays a piece. z: its foot; alto: how much it swells above it; omb: over how many metres from its edge (none told: to its middle). soma: it swells on
        what is under it instead. sombra, sr: the shade it throws. borda: how much its paint darkens at the rim. dentro: only inside this other piece. → itself."""
        F = self.F; r = self.masc(a, sr * 3 + .004)
        if r is None: return None
        I, m = r; m = self._corta(I, m, dentro); q = m > .5
        if not q.any(): return I, m
        d = nd.distance_transform_edt(np.pad(q, 1, mode='edge'))[1:-1, 1:-1].astype(np.float32) / self.p
        omb = omb or max(float(d.max()), .001)
        t = np.clip(d / omb, 0, 1)
        s = np.sqrt(np.maximum(1 - (1 - t) ** 2,
            0)) if jeito == 'redondo' else .35 + .65 * np.sin(t * pi / 2) if jeito == 'folha' else t if jeito == 'chanfro' else t * t * (3 - 2 * t) if jeito == 'suave' else np.ones_like(t)
        if sombra:
            e = sr * self.p
            sh = nd.gaussian_filter(m, e * .55, mode='constant')
            sh = nd.shift(sh, (e * .55, e * .40), order=1, mode='constant')
            sh = np.clip(sh * 1.25, 0, 1) * (1 - m) * sombra
            if dentro is not None: sh = self._corta(I, sh, dentro)
            F.c[I] *= (1 - sh)[..., None]; F.m[I] = np.where(sh > .75, 0, F.m[I])
        Z = F.z[I]
        F.z[I] = np.where(q, (Z if soma else z) + alto * s, Z)
        c = self._cor(cor, I)
        kk = (1 + (self.rng.normal(0, tom) if tom else 0)) * (1 + self.largo[I] * .16) * (1 - borda * (1 - t) ** 2.2)
        if metal:
            F.c[I] += (lin(hexa(cor if isinstance(cor, str) else cor[0])) * (1 - borda * .5 * (1 - t) ** 2)[..., None] - F.c[I]) * m[..., None]
            F.r[I] = np.where(q, asp if asp != .58 else .33, F.r[I])
            F.m[I] = np.where(q, 1, F.m[I])
        else:
            g = m * k
            kk = kk * (1 - self.fino[I] * seco * 1.2)                  # (dry paint is thinner of its own colour: what is under a piece never shows)
            F.c[I] += (c * kk[..., None] - F.c[I]) * g[..., None]
            F.r[I] = np.where(q, asp, F.r[I])
            F.m[I] = np.where(q, 0, F.m[I])
        return I, m

    def ouro(self, a, z=.004, alto=.004, cor=OURO_, **k): return self.forma(a, cor, z, alto, metal=1, **dict(dict(borda=.4), **k))

    def corta(self, linhas, w=.003, fundo=.0016, escuro=.75, cor=TREVA, dentro=None, asp=None):
        """Lines cut (fundo < 0: left standing), all at once: each a run of points, or (points, widths)."""
        ps = [mo.fita(np.asarray(l[0], float), np.asarray(l[1], float) if np.ndim(l[1]) else float(l[1])) if isinstance(l, tuple) else mo.fita(np.asarray(l, float), w,
            (1, 1)) for l in linhas]
        r = self.masc(ps, .004) if ps else None
        if r is None: return
        I, m = r
        m = self._corta(I, m, dentro)
        F = self.F
        F.z[I] -= nd.gaussian_filter(m, .5) * fundo
        if cor:
            g = m * escuro
            F.c[I] += (lin(hexa(cor)) - F.c[I]) * g[..., None]
            F.m[I] = np.where(g > .4, 0, F.m[I])
            F.r[I] = np.where(g > .4, asp or .62, F.r[I])

    def mancha(self, a, cor, k=.8, borra_=.0, dentro=None):
        """Only paint, no cut; borra_: its edge melts over so many metres."""
        r = self.masc(a, borra_ * 3 + .004)
        if r is None: return
        I, m = r
        m = nd.gaussian_filter(m, borra_ * self.p) if borra_ else m
        m = self._corta(I, m, dentro) * k
        F = self.F
        F.c[I] += (self._cor(cor, I) - F.c[I]) * m[..., None]
        F.m[I] = np.where(m > .5, 0, F.m[I])

    # -- locks, feathers, scales: many small pieces in their order
    def mechas(self, ms, cores, z=.006, alto=.006, dz=0., linha=True, sombra=.55, tom=.10, dentro=None, asp=.60, borda=.5):
        """Locks of hair: ms = [(x, y, angle, length, width, bend)], the last over the first; cores: one for each, in turn or at random."""
        for i, (x, y, g, l, w, b) in enumerate(ms):
            P = mecha(x, y, g, l, b)
            cor = cores[int(self.rng.integers(len(cores)))] if not callable(cores) else cores(x, y)
            f = mo.fita(P, [w * .55, w * .95, w, w * .82, w * .5, w * .06], (1, 0))
            o = self.forma(f, cor, z + dz * i, alto, None, 'redondo', sombra, .004, borda, tom, asp, dentro=dentro)
            if linha and o:
                N = np.stack([-np.gradient(P[:, 1]), np.gradient(P[:, 0])], 1)
                N /= np.maximum(np.hypot(*N.T)[:, None], 1e-9)
                self.corta([(P[2:-3] + N[2:-3] * w * e, [w * .05, w * .11, w * .03]) for e in ((-.17, .17) if w > .012 else (0,))], fundo=.0010, escuro=.55,
                    dentro=dentro)

    def pena(self, x, y, g, l, w, cor, b=0., z=.006, alto=.004, ponta=None, barbas=6, eixo=None, sombra=.5, tom=.06, asp=.52, redonda=.80):
        """One feather: its blade rounded at the end, its shaft standing, a few barbs cut."""
        P = mecha(x, y, g, l, b, 16)
        W = lambda t: w * (.50 + .50 * min(1, t * 2.6)) * max(1 - (max(0, t - redonda) / (1 - redonda)) ** 2.2, .0) ** .5 + w * .03
        o = self.forma(mo.fita(P, W, (0, 0)), cor, z, alto, None, 'folha', sombra, .004, .40, tom, asp)
        if ponta: self.mancha(mo.fita(P[10:], [W(t) * .92 for t in u01(16)[10:]], (0, 0)), ponta, .8, .002, o)
        N = np.stack([-np.gradient(P[:, 1]), np.gradient(P[:, 0])], 1)
        N /= np.maximum(np.hypot(*N.T)[:, None], 1e-9)
        T = np.gradient(P, axis=0)
        T /= np.maximum(np.hypot(*T.T)[:, None], 1e-9)
        if barbas:
            self.corta([(np.stack([P[j], P[j] + T[j] * w * .42 + N[j] * s * w * .46]), [w * .07, w * .03]) for j in np.linspace(3, 13, barbas).astype(int)
                for s in (1, -1)], fundo=.0009, escuro=.5, dentro=o)
        self.corta([(P[:-2], [w * .11, w * .05])], fundo=-.0010, escuro=.9, cor=eixo or mix(cor, '#d8d0c0', .35), dentro=o); return o

    def escamas(self, dentro, P, larg, passo, cor, fundo=.0013, escuro=.6, claro=None):
        """Scales in rows along a line P, over a piece as wide as larg (its half)."""
        P = np.asarray(P)
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
        T = np.gradient(P, axis=0)
        n = int(s[-1] / passo)
        ls, cs = [], []
        q = np.linspace(-1.45, 1.45, 8)
        for i in range(n):
            u = (i + .5) / n * s[-1]
            c = np.array([np.interp(u, s, P[:, j]) for j in (0, 1)])
            t = atan2(np.interp(u, s, T[:, 1]), np.interp(u, s, T[:, 0]))
            L = np.interp(u / s[-1], np.linspace(0, 1, len(larg)), larg)
            m = int(L / passo / 1.05) + 1
            for j in range(-m, m + 1):
                o = c + np.array([-sin(t), cos(t)]) * (j + .5 * (i % 2)) * passo * 1.05
                ls.append((np.stack([o[0] + np.cos(q + t) * passo * .60, o[1] + np.sin(q + t) * passo * .60], 1), [passo * .05, passo * .17, passo * .05]))
                cs.append((np.stack([o[0] + np.cos(q[2:6] + t) * passo * .40, o[1] + np.sin(q[2:6] + t) * passo * .40], 1), passo * .10))
        self.corta(ls, fundo=fundo, escuro=escuro, cor=cor, dentro=dentro)
        if claro: self.corta(cs, fundo=-.0004, escuro=.35, cor=claro, dentro=dentro)

    # -- ribbons over and under
    def trama(self, fios, z=.004, alto=.012, sobe=.012, secao=.6, primeiro=1, sombra=.55, borda=.35, seco=.1, asp=.56):
        """fios: [(name, points, width(s), colour, closed)], woven by entrelaco.Trama and laid on the board → the Trama (its masks, its lengths)."""
        F = self.F; T = Trama(F)
        for f in fios: T.fio(f[0], f[1], f[2], fecha=len(f) > 4 and f[4])
        T.tece(alto, sobe, secao, primeiro)
        d = T.cheio > .5
        e = .006 * self.p
        sh = np.clip(nd.shift(nd.gaussian_filter(T.cheio, e * .55), (e * .5, e * .4), order=1) * 1.25, 0, 1) * (1 - T.cheio) * sombra
        F.c *= (1 - sh)[..., None]
        F.z = np.where(d, z + T.z, F.z)
        for f in fios:
            m = T.m(f[0])
            if f[3]: g = m * .97 * (1 - self.fino * seco * 2.2); F.c += (lin(hexa(f[3])) * (1 + self.largo * .16)[..., None] - F.c) * g[..., None]
        F.r = np.where(d, asp, F.r)
        F.m = np.where(d, 0, F.m)
        F.c *= (1 - T.junta(.005) * .66)[..., None]
        F.c *= (1 - np.clip(np.abs(T.t) - .70, 0, 1) * 1.6 * borda * T.cheio)[..., None]
        return T

    # -- the light the scene has of its own
    def acende(self, x, y, h, r, cor, k=1., difuso=.35, pot=1.6, liso=.0012, mascara=None):
        """A light in the picture at (x, y), h over the board: what is turned to it takes its colour, less the further it is (r: where it is halved)."""
        F = self.F
        z = nd.gaussian_filter(F.z, liso * self.p)
        gx = np.gradient(z, axis=1) * self.p
        gy = -np.gradient(z, axis=0) * self.p
        dx, dy, dz = x - self.X, y - self.Y, h - z
        D = np.sqrt(dx * dx + dy * dy + dz * dz)
        nl = np.clip((-gx * dx - gy * dy + dz) / D / np.sqrt(1 + gx * gx + gy * gy), 0, 1)
        g = k * (difuso + (1 - difuso) * nl) / (1 + (np.hypot(dx, dy) / r) ** pot)
        g = g * (F.m < .5) * (1 if mascara is None else mascara)
        c = lin(hexa(cor))
        F.c[:] = np.clip(F.c * (1 + g[..., None] * c * 3.2) + c * (g * .16)[..., None], 0, .86)
        return self

    def halo(self, x, y, r, cor, k=.8, pot=2.):
        g = np.exp(-(np.hypot(self.X - x, self.Y - y) / r) ** pot) * k * (self.F.m < .5)
        self.F.c += (lin(hexa(cor)) - self.F.c) * g[..., None]
        return self
    def escurece(self, x, y, r, k=.6, pot=2., rx=1., cor=None):
        g = np.clip(np.hypot((self.X - x) / rx, self.Y - y) / r - .55, 0, 1) ** pot * k
        g = np.clip(g, 0, 1) * (self.F.m < .5)
        self.F.c += ((lin(hexa(cor)) if cor else 0) - self.F.c) * g[..., None]
        return self

    def fim(self, gasto=.5, po=.34, alma='#a4703e', quina=.30, mao=.0004, forca=1., lascas=.25):
        """The years: the paint rubbed off the ridges so the oak shows, chipped here and there, the dust in the cuts; then the four pictures."""
        F = self.F
        nu = ruido(F.ny, F.nx, .035 * F.px, self.seed + 62, 4, False, False, .62)
        q = np.clip(F.quinas(.0035) * 1.2 - .25, 0, 1) * np.clip(.30 + nu * 1.5, 0, 1) * gasto
        las = np.clip((nu + ruido(F.ny, F.nx, .16 * F.px, self.seed + 63, 3, False, False) * .8 - 1.22 + lascas * .30) / .05, 0, 1) * min(1, lascas * 3) * .75
        g = np.clip(q + las, 0, .85) * (F.m < .5)
        w = lin(hexa(alma)) * (1 + self.largo * .3)[..., None]
        F.c += (w - F.c) * g[..., None]
        F.z -= las * .0006
        F.mao(mao, .03)
        F.gasta('#5b4a3a', po, quina, .010)
        F.c = np.clip(F.c, 0, .82).astype(np.float32)
        F.m = np.where(F.m > .5, 1, 0).astype(np.float32); return acaba(F, 0, forca=forca)


def lenha(h, w, px, seed, anel):
    """One plank's face, its grain along x: the late wood, the fibres, a knot or two."""
    r = np.random.default_rng(seed)
    Y = (np.arange(h) / px)[:, None].astype(np.float32)
    X = (np.arange(w) / px)[None].astype(np.float32)
    phi = Y / anel + ruido(h, w, .30 * px, seed, 2, False, False) * .9 + rumo(h, w, .30 * px, .05 * px, 0, seed + 1, 2)[:h, :w] * .8
    no = np.zeros((h, w), np.float32)
    for _ in range(r.integers(0, 2)):
        x, y, q = r.uniform(.1, .8), r.uniform(.25, .75) * h / px, r.uniform(.005, .008)
        d = np.hypot((X - x) / 1.6, Y - y) / q
        phi = phi + np.exp(-(np.hypot((X - x) / 5, (Y - y) / 1.5) / q) ** 2 * .6) * 3 * np.sign(Y - y + 1e-6)
        no = np.maximum(no, np.clip((1.1 - d) * 5, 0, 1))
        phi = np.where(d < 1, d * 4, phi)
    f = phi % 1; fi = rumo(h, w, .04 * px, .0016 * px, 0, seed + 5, 2)[:h, :w]; return f ** 2.2 * (1 - suave(.92, 1, f)) + no * .5, fi, no


def mecha(x, y, g, l, b=0., n=12):
    """The way of a lock or a feather: from its root, l long, leaving at angle g, bending b by its end."""
    t = u01(n); a = g + b * t; return np.stack([x + np.r_[0, np.cumsum(np.cos(a[1:]))] * l / (n - 1), y + np.r_[0, np.cumsum(np.sin(a[1:]))] * l / (n - 1)], 1)


class Eixo:
    """A figure's own measures: at (x, y), k its size, g its turn, s = −1: mirrored under its own axis; vira: looking the other way."""
    def __init__(self, x, y, k=1., g=0., s=1, vira=False): self.x, self.y, self.k, self.g, self.s, self.vira = x, y, k, g, s, vira
    def __call__(self, pts): return mo.poe(np.asarray(pts, float) * [1, self.s], self.x, self.y, self.g, self.k, self.vira)
    def cv(self, pts, n=8): return self(mo.curva(np.asarray(pts, float), n, True))
    def ab(self, pts, n=8): return self(mo.curva(np.asarray(pts, float), n))
    def pt(self, x, y): return self([(x, y)])[0]
    def fita(self, pts, larg, n=8, pontas=(1, 1)): return mo.fita(self.ab(pts, n), np.asarray(larg, float) * self.k, pontas)


def dente(b, t, w, c=0.):
    """A fang: from the middle b of its root to its tip t, w wide at the root, bent c to a side."""
    b, t = np.asarray(b, float), np.asarray(t, float)
    d = t - b
    n = np.array([-d[1], d[0]]) / max(np.hypot(*d), 1e-9)
    m = (b + t) / 2 + n * c
    return np.vstack([bz(b + n * w / 2, b + n * w * .5 + d * .35 + n * c * .6, m + n * w * .22 + d * .2, t, 10),
        bz(t, m - n * w * .18 + d * .2, b - n * w * .5 + d * .35 + n * c * .6, b - n * w / 2, 10)])


# ------------------------------ what several pictures share ------------------------------
def raios(E, x, y, n, r0, r1, w, cores, alfa=.4, fundo=.0020, a0=0.):
    """Rays cut in the board from a light, one broad, one thin."""
    for i in range(n):
        a = 2 * pi * i / n + a0
        q = np.array([[x + r * cos(a), y + r * sin(a)] for r in (r0 * (1 + .18 * (i % 2)), r1)])
        E.corta([(q, [.003, w * (1 if i % 2 else .55)])], fundo=fundo, escuro=alfa, cor=cores[i % len(cores)])


def pinheiros(E, xs, cor='#1c1412', z=.012):
    """Small pines on a sky line: (x, foot, height)."""
    for x, y, h in xs:
        w = h * .24; n = 4; pts = [(x, y + h)]
        for i in range(n): b = (i + 1) / n; pts += [(x + w * b, y + h * (1 - b * .92)), (x + w * b * .45, y + h * (1 - b * .88))]
        E.forma(pts + [(2 * x - a, b) for a, b in pts[:0:-1]], cor, z, .004, sombra=.5, sr=.003, borda=.2)


def casa_miuda(E, x, y, w, cor, z, luz='#ffb84a'):
    """A long hall seen from far: a roof like an upturned boat, its two horns, a lit door."""
    E.forma(caixa(x - w * .42, y - .02, x + w * .42, y + w * .16), cor, z, .002, sombra=.4, sr=.003)
    E.forma([(x - w * .54, y + w * .14), (x - w * .40, y + w * .46), (x - w * .47, y + w * .56), (x - w * .36, y + w * .50), (x, y + w * .44), (x + w * .36, y + w * .50),
        (x + w * .47, y + w * .56), (x + w * .40, y + w * .46), (x + w * .54, y + w * .14)], mix(cor, '#5a2a18', .5), z + .002, .003, sombra=.4, sr=.003)
    E.forma(caixa(x - w * .06, y - .02, x + w * .06, y + w * .12), luz, z + .004, .001, sombra=0, borda=0, tom=0)


def filete(E, trama_, nome, w=.0022, em=.62, cor=TREVA, fundo=.0015, k=.7):
    """A line cut along both edges of a woven ribbon."""
    m = trama_.sulco(em, w) * trama_.m(nome)
    F = E.F
    F.z -= m * fundo
    F.c += (lin(hexa(cor)) - F.c) * (m * k)[..., None]


# ------------------------------ fenrir ------------------------------
def fenrir():
    """The wolf has burst his ribbon; his jaws go from the ground to the sky, and the little sun is between his teeth. Red rules."""
    E = Talho(11); E.tabuas('#6e3f22', 6, False, tinta_='#a83420', k=.93, z=.0006); sx, sy = .565, .470
    E.escurece(sx, sy, .50, .85, 1.3, cor='#2a0a0c'); E.halo(sx, sy, .22, '#f08a2c', .85); raios(E, sx, sy, 34, .12, 1., .045, ('#4a0f10', '#e06a26'), .38)
    U = Eixo(.262, .405, .475, .84); L = Eixo(.262, .405, .50, -.62)                      # (the upper jaw's frame and the lower one's: both start at the hinge)
    PELO = ['#25262f', '#2e303b', '#1c1d25', '#383a47']; CLARO = ['#5b5d6b', '#4b4d5a', '#6a6b76']; NEGRO = '#23242c'
    # the mountains and the hall under him, small: his chin lies on them
    E.forma(cv([(-.1, -.1), (-.1, .10), (.12, .13), (.30, .085), (.52, .10), (.70, .13), (.9, .10), (.9, -.1)]), ('#3a1210', '#1c0a0a', (.6, .14), (.2, 0)), .003, .006,
        .03, sombra=.4)
    casa_miuda(E, .70, .030, .13, '#1a0d0a', .012); pinheiros(E, [(.44, .02, .06), (.49, .02, .045), (.585, .02, .05), (.785, .02, .06)], '#1a0d0a')
    # the neck, all of it, dark under the locks
    E.forma(cv([(-.1, .0), (.06, -.02), (.20, .06), (.33, .16), (.36, .32), (.30, .48), (.16, .62), (.0, .68), (-.1, .7)]), '#17171d', .004, .012, .05, sombra=.5)
    # the throat, the ridges of the palate, the far teeth
    poco = np.vstack([U.ab([(-.04, .06), (.30, .08), (.60, .06)]), bz(U.pt(.60, .06), (.42, .60), (.42, .34), L.pt(.56, 0), 20),
        L.ab([(.56, 0), (.2, -.03), (-.04, -.03)])])
    g = E.forma(poco, ('#12060a', '#8a2015', (.27, .42), (.50, .47)), .001, .003, .02, sombra=0, borda=.5)
    E.corta([(bz(U.pt(.12 + .085 * i, .05), (.33 + .035 * i, .56 - .004 * i), (.32 + .035 * i, .36), L.pt(.12 + .085 * i, -.01), 20), [.004, .009, .004])
        for i in range(6)], fundo=.0016, escuro=.6, cor='#0c0304', dentro=g)
    for x, h in ((.50, .07), (.62, .08), (.74, .08)): E.forma(U(dente((x, .03), (x + .02, -h), .055, .01)), '#a88c5c', .003, .004, sombra=.3)
    for x, h in ((.42, .07), (.55, .08), (.68, .08)): E.forma(L(dente((x, -.01), (x + .01, h), .05, -.01)), '#a88c5c', .003, .004, sombra=.3)
    # the sun: a disc of gold in a crown of flames
    for i in range(16):
        a = 2 * pi * i / 16
        f = np.array([(.060, -.017), (.095, -.012), (.128, .016), (.098, .010), (.060, .017)])
        E.forma(mo.poe(ab(f, 6), sx, sy, a), '#f6b03c' if i % 2 else '#e8641e', .009, .004, sombra=.35, sr=.004)
    E.ouro(bola(sx, sy, .076, n=60), .011, .006, omb=.012, sombra=.5)
    E.forma(bola(sx, sy, .062, n=60), ('#ffd873', '#f09a2a', (sx - .02, sy + .02), .08), .014, .010, sombra=.3, sr=.003, tom=0, borda=.2)
    for a in (.35, pi - .35):
        E.corta([(mo.poe(cv([(-.012, 0), (0, .006), (.012, 0), (0, -.005)]), sx + .026 * cos(a), sy + .026 * sin(a), 0), .003)], fundo=.002, escuro=.85, cor='#5a200c')
    E.corta([(ab([(sx - .018, sy - .022), (sx, sy - .029), (sx + .018, sy - .022)]), [.002, .005, .002]),
        (ab([(sx - .003, sy + .004), (sx - .007, sy - .010), (sx + .004, sy - .011)]), .0028)], fundo=.002, escuro=.85, cor='#5a200c')
    # the tongue goes under it, for it
    ling = ab([(.30, .385), (.37, .355), (.46, .345), (.545, .345), (.620, .335), (.690, .375), (.712, .440), (.690, .480), (.662, .462)], 10)
    o = E.forma(mo.fita(ling, [.060, .078, .080, .074, .062, .050, .038, .024, .004]), '#c03a22', .010, .012, sombra=.7, sr=.010)
    E.corta([(ling[4:-14], [.003, .006, .003])], fundo=.003, escuro=.6, cor='#4a0d0c', dentro=o)
    # the lower jaw: gum, teeth, then the jaw itself
    for x, h, w in ((.30, .075, .062), (.39, .095, .068), (.485, .10, .068), (.575, .085, .058), (.655, .070, .05), (.80, .230, .085), (.895, .085, .042),
        (.945, .075, .036)):
        E.forma(L(dente((x, -.012), (x + (.03 if x == .80 else .0), h), w, -.025 if x == .80 else -.008)), ('#f0e4c4', '#b89a64', L.pt(x, h), L.pt(x, 0)), .012, .006,
            sombra=.5, sr=.004, borda=.45)
    q = L.cv([(-.10, .06), (.10, -.015), (.30, -.045), (.52, -.045), (.70, -.035), (.84, .000), (.965, .005), (1.03, -.055), (1.01, -.150), (.90, -.205), (.72, -.215),
        (.48, -.255), (.24, -.330), (.02, -.420), (-.20, -.430), (-.26, -.15)])
    m = E.forma(q, (NEGRO, '#4a4c59', L.pt(.2, -.1), L.pt(1, -.1)), .010, .016, .034, sombra=.6, sr=.010)
    E.corta([(L.ab([(.16, -.055), (.40, -.090), (.66, -.085), (.86, -.050), (.97, -.052)]), [.003, .008, .008, .004])], fundo=.0030, escuro=.8, dentro=m)
    E.corta([(L.ab([(.93, -.10), (.80, -.140), (.62, -.150)]), [.003, .006, .002])], fundo=.002, escuro=.7, dentro=m)
    E.mancha(L.cv([(.18, -.035), (.45, -.052), (.70, -.045), (.86, -.012), (.70, -.066), (.42, -.075)]), '#7d2a22', .8, .002, m)
    fila = [(x, y) for x in np.arange(.66, -.05, -.055) for y in np.arange(-.36, -.085, .050)]
    fila = [(x + E.rng.normal(0, .012), y + E.rng.normal(0, .010)) for x, y in fila if y > -.215 - (.66 - x) * .26]
    E.mechas([(*L.pt(x, y), L.g + pi + .30 + E.rng.normal(0, .08), .070 + .05 * (1 - x), .019 + .008 * (1 - x), .25) for x, y in fila], PELO + CLARO[:1], .022, .005, 0,
        dentro=None)
    # the upper jaw: teeth, lip, muzzle, brow
    for x, h, w in ((.30, .08, .062), (.39, .10, .07), (.485, .105, .07), (.575, .09, .06), (.80, .270, .095), (.905, .10, .045), (.955, .085, .038)):
        E.forma(U(dente((x, .02), (x + (.0 if x == .80 else -.005), -h), w, .03 if x == .80 else .008)), ('#f6ebcd', '#b89a64', U.pt(x, -h), U.pt(x, .02)), .014, .006,
            sombra=.5, sr=.004, borda=.45)
    q = U.cv([(-.16, -.06), (.06, .000), (.26, .022), (.46, .022), (.64, .012), (.80, .000), (.93, -.022), (1.01, .020), (1.055, .110), (1.05, .205), (.965, .262),
        (.86, .246), (.72, .240), (.58, .262), (.45, .310), (.32, .375), (.18, .410), (.0, .420), (-.2, .40), (-.30, .1)])
    m = E.forma(q, (NEGRO, '#555866', U.pt(.35, .2), U.pt(1, .12)), .014, .018, .040, sombra=.6, sr=.010)
    E.mancha(U.cv([(.16, .000), (.45, .022), (.70, .008), (.90, -.020), (.70, .036), (.42, .050)]), '#7d2a22', .8, .002, m)
    E.corta([(U.ab([(.14, .055), (.36, .070), (.60, .062), (.80, .050), (.95, .050)]), [.003, .008, .008, .004])], fundo=.003, escuro=.8, dentro=m)
    # (the snarl: folds that climb the muzzle, each a cut and a swelling beside it)
    for i in range(5):
        x = .50 + .085 * i
        E.corta([(U.ab([(x, .085), (x + .035, .125), (x + .010, .175), (x - .045, .200)]), [.002, .008, .002])], fundo=.0032, escuro=.6, dentro=m)
        E.corta([(U.ab([(x + .022, .085), (x + .057, .125), (x + .032, .175)]), [.001, .006, .001])], fundo=-.0016, escuro=.25, cor='#8a8c98', dentro=m)
    n = E.forma(U.cv([(.945, .245), (.925, .170), (.975, .110), (1.050, .085), (1.085, .150), (1.075, .235), (1.02, .275)]), '#121116', .028, .008, sombra=.4, sr=.004,
        asp=.35)
    E.corta([(U.ab([(1.055, .135), (1.010, .150), (.985, .190), (1.010, .215)]), [.004, .013, .004])], fundo=.004, escuro=.9, cor='#050506', dentro=n)
    for x, y in ((.60, .115), (.68, .105), (.76, .095), (.64, .150), (.72, .140)): E.forma(bola(*U.pt(x, y), .0032, n=10), '#121116', .030, .001, sombra=0)
    # the locks of the brow and the cheek, going back from the face
    ps = [(x, y) for x in np.arange(-.02, .50, .060) for y in np.arange(.06, .46, .052)]
    ps = sorted([(x + E.rng.normal(0, .010), y + E.rng.normal(0, .010)) for x, y in ps if y < .42 - max(0, x - .14) * .55 and hypot((x - .30) / 1.35, y - .225) > .095],
        key=lambda p: p[0])
    E.mechas([(*U.pt(x, y), U.g + pi - .55 + 1.05 * (.42 - y) / .4 + E.rng.normal(0, .08), .085 + .045 * (.5 - x), .020 + .010 * (.5 - x), -.25) for x, y in ps], PELO
        + CLARO[:2], .027, .005, .00002, dentro=None)
    # the eye: a long almond of silver, red about it, the brow standing over it
    E.forma(U.cv([(.165, .165), (.245, .285), (.375, .265), (.475, .160), (.36, .150)]), '#0d0c10', .029, .004, sombra=.4, sr=.004)
    olho = E.forma(U.cv([(.200, .180), (.265, .255), (.360, .240), (.445, .166), (.340, .166)]), ('#ffe08a', '#f08a1c', U.pt(.33, .20), .05), .031, .005, borda=.4,
        sombra=.2)
    E.forma(bola(*U.pt(.330, .203), .0125, .0150, n=24), '#140a08', .036, .003, sombra=0, asp=.3)
    E.forma(bola(*U.pt(.342, .215), .0036, n=12), '#fff4d8', .039, .001, sombra=0, tom=0)
    E.forma(U.fita([(.14, .190), (.185, .285), (.290, .325), (.405, .270), (.520, .185)], [.02, .042, .050, .040, .008]), CLARO[0], .034, .008, sombra=.6, sr=.005)
    # the mane, from the edge of the picture up to the cheek
    ju = []
    for x in np.arange(-.02, .24, .036):
        for y in np.arange(-.02, .70, .040):
            if x < .235 - .75 * max(0, y - .47) - .10 * max(0, .30 - y) and y < .66 - x * .2: ju.append((x + E.rng.normal(0, .010), y + E.rng.normal(0, .010)))
    ju.sort(key=lambda p: p[0])
    E.mechas([(x, y, pi + .95 - 1.25 * (y - .05) / .6 + E.rng.normal(0, .10), .115, .034, .45 * (1 if y < .4 else -1)) for x, y in ju], lambda x,
        y: (PELO + CLARO[:1])[int(E.rng.integers(5))], .024, .008, .00002)
    # the ears, laid back over the mane
    for dx, dy, c in ((-.075, .055, '#1b1c24'), (0, 0, '#2b2d38')):
        q = lambda P: cv(np.asarray(P, float) + [dx, dy])
        E.forma(q([(.195, .600), (.165, .690), (.085, .745), (-.020, .770), (.020, .690), (.075, .610), (.135, .560)]), c, .036, .010, .018, sombra=.7, sr=.008)
        E.forma(q([(.160, .625), (.130, .690), (.060, .730), (.010, .745), (.055, .690), (.105, .625)]), ('#8a3022', '#2a1014', (.15, .62), (.03, .74)), .040, .003,
            sombra=.2, borda=.6)
        E.mechas([(.150 + dx - .012 * i, .612 + dy - .002 * i, 2.45 + .10 * i, .070, .014, .1) for i in range(4)], CLARO[:2], .044, .004)
    # Gleipnir, thin as silk, burst: it still goes round the neck, its ends fly
    fa, fb = [(.0, .20), (.12, .28), (.20, .25), (.205, .165), (.13, .135), (.09, .21), (.15, .33), (.225, .40), (.30, .385), (.345, .335)], [(.0, .33), (.10, .255),
        (.17, .17), (.27, .125), (.36, .175), (.42, .105), (.50, .060), (.58, .075), (.62, .135)]
    T = E.trama([('fa', fa, .0185, '#e9e4d2'), ('fb', fb, .0185, '#e9e4d2')], .034, .0035, .006, .12); filete(E, T, 'f', .0020, .52, '#a83420', .0008, .95)
    for x, y, g in ((*fa[-1], -.9), (*fb[-1], 1.05)):
        E.mechas([(x - .006 * cos(g), y - .006 * sin(g), g + a, .040 + .012 * abs(a), .0060, a * .9) for a in (-.7, -.35, 0, .35, .7)], ['#e9e4d2'], .037, .002,
            linha=False, tom=.02)
    E.acende(sx, sy, .10, .17, '#ff8a2e', 1.15, .10, 2.0)
    return E.fim(.30, quina=.24, lascas=.0)


# ------------------------------ the serpent, the sea ------------------------------
def lado_de(P, d):
    """The line beside a line, d to its left."""
    P = np.asarray(P, float)
    T = np.gradient(P, axis=0)
    T /= np.maximum(np.hypot(*T.T)[:, None], 1e-9)
    return P + np.stack([-T[:, 1], T[:, 0]], 1) * np.reshape(d, (-1, 1))


def serpente(E, pts, W, z=.006, alto=.016, cor='#4f8a78', dorso='#2b5a58', ventre='#d9c48a', lado=-1, passo=.026, crista=None, fios=True, lisa=False, sombra=.65):
    """A serpent's length: pts its way, W its widths, lado: on which side its belly lies (+1 the left). A crest of thorns behind, the back darker, scales, the
    barred belly. → its line, evenly sampled."""
    P = np.asarray(pts, float) if lisa else ab(pts, 14)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    n = max(24, int(s[-1] / .006))
    q = np.linspace(0, s[-1], n)
    P = np.stack([np.interp(q, s, P[:, j]) for j in (0, 1)], 1)
    w = np.interp(u01(n), u01(len(W)), W)
    T = np.arctan2(*np.gradient(P, axis=0).T[::-1])
    if crista:
        a = 0.
        while a < s[-1] - .03:
            i = min(n - 1, int(a / s[-1] * n))
            l = w[i] * .42 + .006
            r = P[i] - np.array([-sin(T[i]), cos(T[i])]) * lado * w[i] * .40
            g = T[i] - lado * (pi / 2 + .55)
            E.forma(mo.fita(mecha(*r, g, l, lado * .7), [w[i] * .24, w[i] * .20, w[i] * .10, .001], (0, 0)), crista, z, alto * .45, sombra=.5, sr=.004)
            a += w[i] * .20 + .006
    f = mo.fita(P, w, (1, 1)); o = E.forma(f, cor, z, alto, None, sombra=sombra, sr=.012, borda=.45)
    E.mancha(mo.fita(lado_de(P, -lado * w * .36), w * .42, (1, 1)), dorso, .75, .004, o)
    vt = mo.fita(lado_de(P, lado * w * .36), w * .34, (1, 1))
    E.mancha(vt, ventre, .92, .0008, o)
    E.escamas(o, lado_de(P, -lado * w * .20), w * .40, passo, '#10201e', claro=mix(cor, '#e8e6c0', .5))
    v = E.masc(vt)
    v = (v[0], E._corta(v[0], v[1], o)) if v else None
    E.corta([(np.stack([P[i] + np.array([-sin(T[i]), cos(T[i])]) * lado * w[i] * .20, P[i]
        + np.array([-sin(T[i] - lado * .4),
        cos(T[i] - lado * .4)]) * lado * w[i] * .54]), [.0016, .0030]) for i in np.linspace(0, n - 1, int(s[-1] / (passo * .62))).astype(int)], fundo=.0018, escuro=.7, cor='#5a4420', dentro=v)
    E.corta([(lado_de(P, lado * w * .19), [.002, .004, .004, .002])], fundo=.0022, escuro=.8, dentro=o); return P, w


def cabeca_serpe(E, x, y, g, k, s=1, abre=.35, cor='#4f8a78', escura='#2b5a58', ventre='#d9c48a', z=.022, olho=('#fff0a0', '#e8a020'), alto=.016, meio=None, orelha=True,
    lingua=None):
    """A northern serpent's head in profile, k from its nape at (x, y) to its nose, turned to g; s = -1: its chin upward. meio(): what is drawn between its jaws."""
    U = Eixo(x, y, k, g, s); c, n_ = cos(-abre), sin(-abre); J = lambda P: [(.28 + (a - .28) * c - (b + .07) * n_, -.07 + (a - .28) * n_ + (b + .07) * c) for a, b in P]
    E.forma(U.cv([(.10, -.10), (.40, -.0), (.9, .06)] + J([(.92, -.04), (.5, -.12), (.1, -.14)])), '#2a0c10', z - .012, .002, sombra=0)
    for a, h in ((.62, .09), (.74, .10)): E.forma(U(dente((a, .04), (a + .01, -h), .06)), '#a8946a', z - .010, .003, sombra=.3)
    if lingua: E.forma(U.fita(J(lingua), [.075, .065, .05, .035, .006]), '#c23a2a', z - .008, .005, sombra=.5)
    q = U.cv(J([(.20, -.05), (.42, -.055), (.66, -.050), (.84, -.040), (.93, .005), (1.02, -.015), (1.04, -.105), (.95, -.185), (.76, -.205), (.48, -.255), (.20, -.310),
        (-.10, -.300), (-.22, -.20), (.0, -.06)]))
    m = E.forma(q, (cor, escura, U.pt(.4, -.1), U.pt(.4, -.34)), z - .004, alto * .9, .10 * k, sombra=.6, sr=.008)
    E.mancha(U.cv(J([(1.0, -.12), (.76, -.165), (.48, -.205), (.1, -.24), (-.2, -.24), (-.2, -.36), (.5, -.32), (.98, -.24)])), ventre, .85, .003, m)
    E.corta([(U.ab(J([(.30, -.10), (.55, -.105), (.80, -.090), (.97, -.075)])), [.008 * k, .022 * k, .010 * k])], fundo=.0026, escuro=.8, dentro=m)
    for a, h, w in ((.60, .10, .055), (.86, .17, .07)):
        E.forma(U(dente(J([(a, -.05)])[0], J([(a + .01, h)])[0], w, .01)), ('#f3e6c4', '#b89a64', U.pt(*J([(a, h)])[0]), U.pt(*J([(a, -.05)])[0])), z - .003, .004,
            sombra=.4, sr=.003)
    if meio: meio()
    for a, h, w in ((.50, .08, .05), (.62, .10, .055), (.90, .22, .075), (.985, .10, .04)):
        E.forma(U(dente((a, .04), (a - .02, -h), w, .015)), ('#f6ebcd', '#b89a64', U.pt(a, -h), U.pt(a, .04)), z + .002, .005, sombra=.5, sr=.003)
    if orelha:
        for P, cc in (([(.06, .22), (-.10, .40), (-.34, .50), (-.56, .44), (-.52, .36)], escura),
            ([(.02, .12), (-.18, .26), (-.42, .30), (-.60, .20), (-.52, .14)], cor)):
            E.forma(U.fita(P, [.12, .13, .10, .055, .008]), cc, z + .002, .008, sombra=.6, sr=.006)
            E.corta([(U.ab(P)[4:-8], [.010 * k, .022 * k, .008 * k])], fundo=.002, escuro=.7)
    q = U.cv([(-.22, -.12), (.05, -.12), (.26, -.075), (.42, -.005), (.62, .030), (.82, .030), (.96, .020), (1.05, .060), (1.085, .160), (1.02, .270), (.93, .305),
        (.86, .250), (.74, .195), (.58, .200), (.46, .270), (.34, .345), (.18, .350), (.02, .315), (-.18, .300), (-.30, .200), (-.24, .08), (-.32, -.02)])
    m = E.forma(q, (escura, cor, U.pt(.3, .36), U.pt(.4, .02)), z, alto, .12 * k, sombra=.65, sr=.010)
    E.corta([(U.ab([(.26, -.045), (.44, .030), (.62, .068), (.82, .070), (1.0, .075)]), [.008 * k, .022 * k, .012 * k]),
        (U.ab([(1.03, .19), (.985, .165), (.950, .195), (.975, .235)]), [.008 * k, .030 * k, .010 * k]),
        (U.ab([(.12, -.06), (.17, .05), (.12, .17), (.02, .24)]), [.006 * k, .024 * k, .008 * k])], fundo=.0032, escuro=.85, dentro=m)
    E.corta([(U.ab([(a, .11 - .0 * a), (a + .03, .145), (a + .01, .19)]), [.004 * k, .014 * k, .004 * k]) for a in (.62, .70, .78, .86)], fundo=.002, escuro=.6, dentro=m)
    E.escamas(m, U.ab([(-.2, .10), (.10, .08)]), [.17 * k, .17 * k], .085 * k, '#10201e', claro=mix(cor, '#e8e6c0', .5))
    E.forma(U.cv([(.215, .120), (.30, .245), (.42, .225), (.545, .120), (.40, .098)]), '#0c1210', z + alto * .85, .003, sombra=.3, sr=.003)
    E.forma(U.cv([(.248, .132), (.31, .216), (.405, .200), (.505, .126), (.39, .114)]), (olho[0], olho[1], U.pt(.38, .16), .11 * k), z + alto * .98, .004, sombra=0,
        borda=.3, tom=0)
    E.forma(cv([U.pt(.375, .215), U.pt(.395, .16), U.pt(.375, .110), U.pt(.355, .16)]), '#0a0808', z + alto * 1.2, .002, sombra=0, asp=.3)
    E.forma(bola(*U.pt(.415, .180), .012 * k, n=10), '#ffffff', z + alto * 1.35, .001, sombra=0, tom=0)
    E.forma(U.fita([(.18, .16), (.23, .275), (.34, .310), (.47, .235), (.60, .135)], [.03, .055, .065, .05, .01]), mix(cor, '#e8e6c0', .25), z + alto, .006, sombra=.5,
        sr=.004)
    return U


def ondas(E, y, x0, x1, amp, passo, cor, z, crista='#dfe6df', caracol=True, fase=0., fundo=.25, sr=.008, sombra=.5, alto=.007, dentro=None):
    """One row of the sea: its crests lean over and curl, a white lip on them; it goes down to the foot of the board."""
    n = int((x1 - x0) / passo) + 2
    t = np.linspace(-1, n, (n + 1) * 26)
    X = x0 + (t + fase) * passo + passo * .20 * np.sin(2 * pi * t)
    Y = y + amp * (.5 + .5 * np.cos(2 * pi * t)) ** 1.5
    P = np.stack([X, Y], 1)
    o = E.forma(np.vstack([P, [(P[-1, 0], y - fundo), (P[0, 0], y - fundo)]]), (cor[0], cor[1], (0, y + amp), (0, y - amp * 1.8)), z, alto, amp * .8, 'folha', sombra, sr,
        .15, dentro=dentro)
    E.corta([(P - [0, amp * .10], amp * .11)], fundo=-.0012, escuro=.85, cor=crista, dentro=o)
    E.corta([(P - [0, amp * (.42 + .30 * i)], amp * (.07 - .015 * i)) for i in range(3)], fundo=.0014, escuro=.55, cor=mix(cor[1], '#05080c', .5), dentro=o)
    if caracol:
        E.corta([(mo.espiral(x0 + (j + fase) * passo + passo * .05, y + amp * .52, amp * .36, amp * .07, .9, 1.25), [amp * .05, amp * .12, amp * .08])
            for j in range(-1, n + 1)], fundo=-.0010, escuro=.85, cor=crista, dentro=o)
    return o


def jormungandr():
    """The serpent lies round the whole sea and has its own tail in its teeth; in the middle, one small boat is fishing at dawn. Sea green on deep blue."""
    E = Talho(23)
    E.tabuas('#4a3a26', 6, False, tinta_='#1f3a56', k=.95, z=.0005)
    cx, cy = .405, .498
    E.escurece(cx, cy, .62, .8, 1.3, cor='#081424')
    for i in range(11): ondas(E, .84 - .088 * i, -.05, .85, .022, .115, ('#2c4f6e', '#16304a'), .001 + .0006 * i, '#5f87a0', False, .5 * (i % 2), .10, .004, .35, .004)
    # the world within: a dawn, a dark sea, the boat
    dentro = E.forma(bola(cx, cy, .262, .272, n=90), ('#ffd98a', '#c96a3a', (cx + .02, cy + .01), .27), .006, .002, .01, sombra=.6, tom=0)
    raios(E, cx + .02, cy + .02, 0, .03, .3, .02, ('#e88a3a',))
    for i in range(18):
        a = pi * (i + .5) / 18
        E.corta([(np.array([[cx + .02 + .06 * cos(a), cy + .02 + .06 * sin(a)], [cx + .02 + .4 * cos(a), cy + .02 + .4 * sin(a)]]), [.002, .020])], fundo=.0012,
            escuro=.35, cor='#b8502c' if i % 2 else '#ffedb0', dentro=dentro)
    E.forma(bola(cx + .02, cy + .012, .046, n=40), '#fff0b8', .0085, .0008, sombra=.2, tom=0, dentro=dentro, borda=0)
    for x, h in ((.17, .045), (.24, .075), (.31, .040), (.55, .055), (.62, .085)):
        E.forma([(x - h * .9, cy), (x - h * .2, cy + h * .8), (x, cy + h), (x + h * .3, cy + h * .6), (x + h * .9, cy)], '#7a4a4a', .009, .003, sombra=.3, dentro=dentro)
    for i, y in enumerate((.468, .424)): ondas(E, y, .10, .72, .020, .062, ('#3a7a80', '#1c4a5a'), .010 + .002 * i, '#cfe6da', True, .35 * i, .3, .005, .45, .005, dentro)
    barco_de_pesca(E, cx - .010, .428, .250, dentro)
    for i, y in enumerate((.374, .322, .270, .218)):
        ondas(E, y, .10, .72, .022 + .003 * i, .070 + .008 * i, ('#2f6e78', '#143a4a'), .018 + .002 * i, '#bfdcd2', True, .5 * (i % 2) + .2, .3, .006, .5, .005, dentro)
    # the serpent: from its neck, clockwise round the world, and its tip hangs from its own mouth. It is laid over its lower jaw, under its upper one
    a = np.radians(np.linspace(246, -58, 60))
    rx, ry = np.linspace(.300, .312, 60), np.linspace(.292, .312, 60)
    P = np.stack([cx + rx * np.cos(a), cy + ry * np.sin(a)], 1)
    P = np.vstack([ab([(.430, .165), (.350, .165), P[1]], 6), P[2:], ab([P[-1], (.515, .175), (.455, .128), (.395, .072), (.330, .045), (.272, .055), (.262, .100),
        (.292, .110)], 10)[1:]])
    larg = [.150, .160, .160, .155, .152, .148, .142, .134, .124, .112, .098, .082, .062, .040, .008]
    corpo = lambda: serpente(E, P, larg, .024, .020, lado=-1, passo=.027, crista='#c0492e')
    cabeca_serpe(E, .285, .172, -.04, .345, 1, .36, z=.038, meio=corpo); fora = np.clip((np.hypot(E.X - cx, (E.Y - cy) * .96) - .245) / .02, 0, 1)
    E.acende(cx, cy, .09, .22, '#ffb060', .8, .05, 2.2, mascara=fora)
    return E.fim(.32, quina=.22, lascas=.0)


def barco_de_pesca(E, x, y, w, dentro=None):
    """Two in a small boat: one rows, the other, on his feet, has something heavy on his line."""
    B = Eixo(x, y, w); z = .018; f = lambda q, c, dz=0, a=.004: E.forma(q, c, z + dz, a, sombra=.7, sr=.004, borda=.06, tom=.02)
    f(B.cv([(-.13, .06), (-.19, .24), (-.17, .38), (-.09, .45), (-.01, .38), (.04, .06)]), '#8a2c1a')
    f(bola(*B.pt(-.075, .50), .070 * w, .082 * w), '#c98e62', .002)
    f(B.cv([(-.165, .50), (-.14, .60), (-.07, .635), (.0, .59), (.01, .52), (-.08, .55)]), '#3e2413', .005, .003)
    f(B.cv([(-.145, .48), (-.075, .455), (-.005, .48), (-.03, .36), (-.075, .30), (-.12, .36)]), '#d9cfb4', .005, .003)
    E.corta([(B.ab([(-.38, -.10), (-.06, .27)]), .026 * w), (B.ab([(-.14, .33), (-.06, .24), (.04, .27)]), .070 * w)], fundo=-.003, escuro=.98, cor='#5a2a16')
    f(B.cv([(.13, .04), (.13, .34), (.17, .56), (.25, .62), (.33, .56), (.36, .34), (.36, .04)]), '#18305c', 0, .003)
    E.corta([(B.ab([(.13, .29), (.25, .26), (.36, .29)]), .030 * w)], fundo=-.001, escuro=.98, cor='#c98a34')
    f(bola(*B.pt(.265, .695), .074 * w, .086 * w), '#c98e62', .002)
    f(B.cv([(.195, .68), (.27, .645), (.345, .68), (.345, .57), (.28, .47), (.21, .55)]), '#a8401a', .005, .003)
    f(B.cv([(.175, .71), (.20, .81), (.27, .86), (.34, .81), (.36, .71), (.27, .745)]), '#7a2418', .005, .003)
    E.corta([(B.ab([(.24, .52), (.40, .47), (.50, .56)]), .080 * w)], fundo=-.003, escuro=.98, cor='#2a4c7c')
    E.corta([(B.ab([(.36, .42), (.52, .62), (.70, .74)]), [.034 * w, .014 * w]), (B([(.70, .74), (.74, -.10)]), .012 * w)], fundo=-.001, escuro=.98, cor='#1a0e0a')
    f(bola(*B.pt(.505, .575), .042 * w, n=14), '#c98e62', .006, .003)
    m = E.forma(B.cv([(-.50, .24), (-.44, .10), (-.36, .02), (-.18, -.05), (.18, -.05), (.38, .02), (.46, .10), (.52, .26), (.42, .14), (.30, .11), (-.28, .11),
        (-.40, .14)]), '#6a3a1c', z + .006, .005, sombra=.7, sr=.005, borda=.12, dentro=dentro)
    E.corta([(B.ab([(-.44, .08), (-.2, .03), (.2, .03), (.44, .09)]), .014 * w), (B.ab([(-.36, .035), (-.2, -.01), (.2, -.01), (.38, .04)]), .012 * w)], fundo=.0014,
        dentro=m)


# ------------------------------ the ravens ------------------------------
class Lado:
    """One side of a picture, or the same seen in a mirror whose line is x = m."""
    def __init__(self, m=None): self.m = m
    def p(self, P): P = np.asarray(P, float); return P if self.m is None else np.stack([2 * self.m - P[..., 0], P[..., 1]], -1)
    def a(self, g): return g if self.m is None else pi - g
    def b(self, b): return b if self.m is None else -b
    def cv(self, P, n=8): return self.p(cv(P, n))
    def ab(self, P, n=8): return self.p(ab(P, n))
    def fita(self, P, w, n=8, pontas=(1, 1)): return mo.fita(self.ab(P, n), w, pontas)
    def ms(self, ms): return [(*self.p([(x, y)])[0], self.a(g), l, w, self.b(b)) for x, y, g, l, w, b in ms]


def fila_de_penas(E, M, raiz, g, l, w, cores, z, alto=.004, b=0., ponta=None, barbas=5, volta_=False, **k):
    """A row of feathers along a line of roots: angle, length and width go from the first value to the last (or through a list)."""
    n = len(raiz); f = lambda v, t: float(np.interp(t, u01(len(v)), v)) if np.ndim(v) else float(v)
    for i in (range(n - 1, -1, -1) if volta_ else range(n)):
        t = i / max(1, n - 1)
        x, y = M.p([raiz[i]])[0]
        E.pena(x, y, M.a(f(g, t) + E.rng.normal(0, .015)), f(l, t) * (1 + E.rng.normal(0, .02)), f(w, t), cores[i % len(cores)], M.b(f(b, t)), z, alto, ponta, barbas,
            **k)


def ao_longo(P, n, a=0., b=1.):
    P = np.asarray(P, float)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    q = np.linspace(a, b, n) * s[-1]
    return [(np.interp(v, s, P[:, 0]), np.interp(v, s, P[:, 1])) for v in q]


def um_corvo(E, M, iris):
    """A raven that comes down with its wing thrown up behind it, seen from its side; it looks to the middle of the board."""
    NOITE, BRILHO = ['#20222e', '#282c3b', '#1a1b25'], ['#36405a', '#2e3547', '#3f4b66']
    # the tail, the leg that holds the ring
    fila_de_penas(E, M, [(.150 + .013 * i, .262 - .003 * i) for i in range(7)], [-2.30, -1.35], [.21, .26, .25], .044, NOITE, .008, b=[-.1, .12], ponta='#3a4560',
        volta_=True)
    E.forma(M.fita([(.245, .370), (.295, .330), (.333, .318)], [.070, .042, .020]), '#23252f', .014, .008, sombra=.5)
    E.corta([(M.ab([(.322, .322), (.352, .312)]), .013)], fundo=-.004, escuro=.95, cor='#4a4038')
    # the wing: the long quills opened like a hand from the wrist, two rows of coverts, small ones on the arm
    br = ab([(.232, .500), (.175, .580), (.140, .680), (.150, .775)], 10); g = [3.75, 3.45, 3.05, 2.50, 1.95, 1.62]
    fila_de_penas(E, M, ao_longo(br, 17), g, [.17, .21, .25, .27, .25, .21], [.040, .042, .046, .046], NOITE, .014, .005, [.10, .10, .0, -.12], '#3f4d6b', 7)
    fila_de_penas(E, M, ao_longo(br, 14), g, [.11, .135, .155, .165, .150, .120], .037, BRILHO, .021, .004, .05, '#1d202b', 4)
    fila_de_penas(E, M, ao_longo(br, 13), g, [.065, .075, .085, .090, .080, .070], .032, NOITE, .026, .004, .05, '#46536f', 3)
    E.mechas(M.ms([(x + .006, y, float(np.interp(i / 13, u01(6), g)), .042, .024, .1) for i, (x, y) in enumerate(ao_longo(br, 14))]), BRILHO, .031, .004)
    # the body, all small feathers
    E.forma(M.cv([(.300, .640), (.324, .560), (.318, .470), (.285, .375), (.225, .290), (.165, .245), (.135, .262), (.145, .350), (.170, .440), (.190, .540),
        (.205, .620), (.240, .690)]), '#1c1e28', .024, .018, sombra=.75, sr=.014)
    ms = [(x + E.rng.normal(0, .005), y + E.rng.normal(0, .005)) for y in np.arange(.270, .640, .028) for x in np.arange(.140, .335, .028)]
    e_ = lambda x, y: ((x - .235) * .93 - (y - .45) * .36, (x - .235) * .36 + (y - .45) * .93)
    ms = [(x, y) for x, y in ms if (e_(x, y)[0] / .070) ** 2 + (e_(x, y)[1] / .205) ** 2 < 1]
    E.mechas(M.ms([(x, y, -1.95 + (x - .24) * 3.0, .058, .024, .1) for x, y in ms]), NOITE + BRILHO[:2], .034, .004, .00004)
    # the neck and its shaggy throat, the head
    E.forma(M.cv([(.178, .560), (.185, .650), (.215, .715), (.262, .735), (.300, .715), (.312, .670), (.322, .600), (.300, .530), (.240, .510)]), '#20222e', .032, .012,
        sombra=.6, sr=.010)
    ms = [(x, y) for y in np.arange(.535, .700, .026) for x in np.arange(.190, .322, .024)]
    ms = [(x + E.rng.normal(0, .004), y) for x, y in ms if y < .70 - abs(x - .235) * .5 and x > .175 + max(0, y - .64) * .5]
    E.mechas(M.ms([(x, y, -1.95 + (x - .19) * 5.5, .052 + .02 * (x > .28), .019, .15) for x, y in ms]), NOITE + BRILHO[:1], .036, .004, .00004)
    c = E.forma(M.cv([(.205, .690), (.222, .735), (.262, .752), (.298, .738), (.316, .712), (.312, .680), (.290, .655), (.240, .650)]),
        ('#39435a', '#1c1e28', M.p([(.25, .75)])[0], M.p([(.26, .67)])[0]), .044, .010, sombra=.45, sr=.005)
    E.mechas(M.ms([(.285 - .017 * i, .728 - .003 * i * i * .4, 2.9 + .12 * i, .038, .013, .2) for i in range(4, -1, -1)]), BRILHO, .049, .002)
    # the bill: heavy, hooked, the bristles at its root
    E.forma(M.cv([(.300, .690), (.340, .683), (.372, .672), (.350, .664), (.300, .664)]), '#15151b', .042, .005, sombra=.5, asp=.35)
    b = E.forma(M.cv([(.296, .722), (.330, .722), (.364, .704), (.386, .672), (.380, .654), (.370, .676), (.340, .686), (.298, .688)]),
        ('#4c4f5e', '#14141a', M.p([(.34, .72)])[0], M.p([(.35, .68)])[0]), .045, .007, sombra=.5, asp=.32)
    E.corta([(M.ab([(.306, .704), (.330, .703), (.352, .694)]), [.002, .004, .001])], fundo=.002, dentro=b)
    E.mechas(M.ms([(.292, .714 - .009 * i, -.05 - .2 * i, .034, .008, 0) for i in range(3)]), BRILHO[2:], .053, .002, linha=False)
    x, y = M.p([(.272, .706)])[0]
    E.forma(bola(x, y, .0165, n=26), '#0c0c10', .051, .002, sombra=0)
    E.forma(bola(x, y, .0125, n=26), (iris[0], iris[1], (x, y + .004), .014), .053, .003, sombra=0, tom=0)
    E.forma(bola(x, y, .0062, n=20), '#09090c', .056, .002, sombra=0, asp=.3)
    E.forma(bola(x - .003, y + .004, .0022, n=10), '#ffffff', .058, .001, sombra=0, tom=0)


def corvos():
    """Thought and Memory come down together, black on bare honey oak: one brings an eye, the other a mark cut in a splinter; between them, the ring they hold."""
    E = Talho(31)
    E.tabuas('#d09a54', 5, True, z=.0011)
    E.escurece(.40, .46, .60, .55, 1.4, cor='#4a2a12')
    E.halo(.40, .60, .26, '#f0c67c', .55)
    raios(E, .40, .62, 28, .13, .62, .020, ('#7c4a20',), .40, .0016)
    # two knots, each through its ring, above and below
    t = np.linspace(0, 2 * pi, 180, endpoint=False)
    no = lambda x, y, k, g: mo.poe(np.stack([(np.sin(t) + 2 * np.sin(2 * t)) * k, (np.cos(t) - 2 * np.cos(2 * t)) * k], 1), x, y, g)
    a_ = np.linspace(0, 2 * pi, 160, endpoint=False)
    T = E.trama([('ra', no(.40, .775, .0245, 0), .017, '#a5372a', True), ('rb', np.stack([.40 + .046 * np.cos(a_), .775 + .046 * np.sin(a_)], 1), .012, '#2c3c52', True),
        ('rc', no(.40, .108, .0265, pi), .018, '#a5372a', True), ('rd', np.stack([.40 + .050 * np.cos(a_), .108 + .050 * np.sin(a_)], 1), .013, '#2c3c52',
        True)], .003, .006, .007)
    filete(E, T, 'r', .0018, .45, '#f0d6a0', .0008, .7)
    for M, iris in ((Lado(), ('#ffd45a', '#c8801c')), (Lado(.40), ('#f4f2ea', '#8fa6bc'))): um_corvo(E, M, iris)
    # the ring of nine nights, gold, held by both
    a = np.linspace(0, 2 * pi, 60)
    an = np.stack([.40 + .058 * np.cos(a), .278 + .058 * np.sin(a)], 1)
    E.forma(mo.fita(an, .026), TREVA, .022, .004, sombra=.6)
    E.ouro(mo.fita(an, .021), .026, .009, sombra=0)
    E.corta([(np.stack([.40 + np.array([.049, .067]) * cos(q), .278 + np.array([.049, .067]) * sin(q + .22)], 1), .003)
        for q in np.linspace(0, 2 * pi, 30, endpoint=False)], fundo=.002, escuro=.7, cor='#6a4210')
    for M in (Lado(), Lado(.40)):
        E.mechas(M.ms([(.338, .326, g, .036, .011, b) for g, b in ((-.75, -1.2), (-.30, -1.2), (.15, -1.4))]), ['#4a4038'], .036, .004, linha=False)
    # the eye
    x, y = .362, .628
    E.forma(cv([(x - .052, y), (x - .024, y + .031), (x + .010, y + .033), (x + .046, y + .004), (x + .014, y - .028), (x - .022, y - .026)]), '#1a1210', .050, .003,
        sombra=.7, sr=.008)
    E.forma(cv([(x - .045, y), (x - .021, y + .025), (x + .009, y + .027), (x + .038, y + .004), (x + .012, y - .022), (x - .019, y - .020)]), '#f2ead6', .052, .006,
        sombra=0, tom=0, asp=.35)
    E.forma(bola(x - .002, y + .002, .0205, n=30), ('#7cc0dc', '#1f5a86', (x - .002, y - .008), .024), .058, .003, sombra=.2, sr=.002, tom=0, asp=.3)
    E.corta([(np.array([[x - .002 + r_ * cos(q), y + .002 + r_ * sin(q)] for r_ in (.010, .019)]), .0016) for q in np.linspace(0, 2 * pi, 14, endpoint=False)],
        fundo=.0008, escuro=.5, cor='#0e2e48')
    E.forma(bola(x - .002, y + .002, .0092, n=20), '#080a0e', .061, .001, sombra=0, asp=.25)
    E.forma(bola(x - .009, y + .010, .0042, n=12), '#ffffff', .063, .001, sombra=0, tom=0)
    # the splinter and its mark, alight (no letter of anyone's)
    R = Eixo(.446, .585, 1, .10)
    o = E.forma(R.cv([(-.026, .080), (.020, .086), (.027, .02), (.022, -.070), (-.004, -.088), (-.028, -.066), (-.024, .01)]), '#e8c48a', .050, .006, .010, sombra=.7,
        sr=.008)
    marca = [R(np.asarray(q) * [.066, .150]) for q in ([(-.25, .40), (-.25, .06), (.25, .06), (.25, .40)], [(0, .32), (0, -.42)], [(-.24, -.38), (0, -.18), (.24, -.38)])]
    E.corta([(m_, .0085) for m_ in marca], fundo=.004, escuro=1, cor='#5a120a', dentro=o)
    E.corta([(m_, .0045) for m_ in marca], fundo=-.0010, escuro=1, cor='#ff6a24', dentro=o)
    return E.fim(.30, quina=.22, lascas=.0)


# ------------------------------ sleipnir ------------------------------
def perna(E, M, P, w, cor, escura, z, anel=True, alto=.012):
    """A horse's leg: hip or shoulder, knee, fetlock, hoof (P: its line), the joints swelling; a hoof, a tuft, a silver ring."""
    L = ab(P, 10)
    f = mo.fita(M.p(L), w, (0, 0))
    o = E.forma(f, (cor, escura, M.p([P[0]])[0], M.p([P[-2]])[0]), z, alto, None, sombra=.6, sr=.008, borda=.5)
    a, b = L[-7], L[-1]
    g = atan2(b[1] - a[1], b[0] - a[0])
    n = L[int(len(L) * .52):-8]
    E.corta([(M.p(lado_de(n, w[-1] * .16)), [.001, .004, .001])], fundo=.002, escuro=.55, dentro=o)
    c, s = cos(g), sin(g)
    H = lambda q: M.p([(b[0] + x * c - y * s, b[1] + x * s + y * c) for x, y in q])
    E.forma(H(cv([(-.016, .018), (.004, .023), (.030, .031), (.042, .026), (.041, .0), (.034, -.022), (.008, -.022), (-.016, -.016)])),
        ('#3c3944', '#100e14', H([(0, .02)])[0], H([(.04, -.01)])[0]), z + .002, .007, sombra=.6, asp=.35)
    E.corta([(H([(-.012, .018), (-.014, -.016)]), .003)], fundo=.002, escuro=.7)
    E.mechas(M.ms([(*L[-6], g + s_ * .40, .030 + .012 * (1 - abs(s_)), .0135, -.25 * s_) for s_ in (-1.5, 1.5, -.75, .75, 0)]), ['#eeece2', '#d2d2cc'], z + .010, .003,
        linha=False)
    if anel:
        i = int(len(L) * .74)
        T = atan2(*(L[i + 1] - L[i - 1])[::-1])
        v = np.array([-sin(T), cos(T)]) * w[-1] * .60
        E.forma(mo.fita(M.p([L[i] - v, L[i] + v]), .0125), TREVA, z + .004, .003, sombra=.4, sr=.003)
        E.ouro(mo.fita(M.p([L[i] - v * .94, L[i] + v * .94]), .0085), z + .006, .005, sombra=0)


def sleipnir():
    """Odin's grey horse, eight legs over the crests of the sea, the wind behind him: a sky of worn ochre."""
    E = Talho(41)
    E.tabuas('#7a4e2a', 6, False, tinta_='#d89a34', k=.93, z=.0007)
    E.escurece(.40, .55, .56, .7, 1.4, cor='#7a3a14')
    M = Lado(.40)
    G, GE, GC = '#a9b2b8', '#5c6872', '#dfe3e2'
    E.halo(.24, .62, .24, '#fbe09a', .8); raios(E, .24, .60, 40, .02, 1., .030, ('#a8621c', '#f6cf7a'), .30, .0014)
    # the wind: long ribbons that curl at their ends
    for P, w in (([(-.02, .80), (.20, .855), (.42, .82), (.60, .84), (.70, .80), (.68, .765), (.645, .785)], .030),
        ([(-.02, .735), (.14, .775), (.30, .745), (.36, .700), (.32, .680), (.305, .705)], .024),
        ([(.82, .665), (.70, .70), (.60, .68), (.575, .64), (.60, .625), (.612, .645)], .024), ([(.82, .47), (.74, .50), (.70, .47), (.715, .45), (.73, .462)], .018)):
        o = E.forma(mo.fita(ab(P, 12), [w * .3, w, w, w * .9, w * .7, w * .4], (1, 1)), '#efe2bc', .004, .005, sombra=.45, sr=.006)
        E.corta([(ab(P, 12)[4:-4], [.002, .004, .002])], fundo=.0014, escuro=.5, cor='#8a5a24', dentro=o)
    ondas(E, .215, -.05, .85, .030, .098, ('#4a7fa0', '#234c70'), .003, '#dfeaea', True, .2, .3, .006)
    ondas(E, .165, -.05, .85, .040, .135, ('#3f6f92', '#1c3f60'), .004, '#e8f0ea', True, .7, .3)
    # the tail, streaming
    cr = [GC, '#c4cacb', '#f0efe6', '#9aa4aa']
    E.mechas(M.ms([(.120 + .006 * (i % 3), .520 - .010 * (i % 5), 2.62 + .11 * (i % 9) - .35 + E.rng.normal(0, .05), .21 + .05 * E.rng.random(), .030,
        .75 - .25 * (i % 4)) for i in range(20)]), cr, .008, .007, .0003)
    # the far legs, darker
    LW = [.095, .070, .046, .040, .027, .025, .034, .024]
    for P in ([(.505, .455), (.575, .478), (.650, .490), (.705, .462), (.752, .440), (.774, .420)],
        [(.470, .410), (.505, .345), (.522, .285), (.560, .235), (.598, .198), (.622, .176)],
        [(.215, .440), (.275, .385), (.262, .310), (.310, .272), (.352, .250), (.382, .236)],
        [(.170, .450), (.190, .360), (.120, .300), (.118, .235), (.120, .180), (.128, .148)]):
        perna(E, M, P, LW, '#75818a', '#46525c', .009)
    # the near legs, hind
    for P in ([(.180, .455), (.150, .370), (.075, .325), (.050, .262), (.030, .205), (.036, .172)],
        [(.190, .440), (.240, .350), (.185, .282), (.212, .222), (.238, .170), (.262, .148)]):
        perna(E, M, P, [.135, .098, .056, .046, .030, .027, .036, .025], G, GE, .014)
    # the body and the neck in one
    q = M.cv([(.560, .740), (.500, .715), (.450, .660), (.415, .600), (.350, .562), (.280, .566), (.200, .588), (.130, .565), (.096, .500), (.106, .430), (.160, .395),
        (.230, .398), (.300, .378), (.390, .352), (.480, .358), (.545, .395), (.578, .455), (.582, .520), (.598, .580), (.632, .620), (.640, .690)])
    m = E.forma(q, (GC, GE, (0, .62), (0, .33)), .018, .022, .075, sombra=.7, sr=.014)
    E.mancha(M.cv([(.24, .39), (.34, .385), (.46, .365), (.55, .42), (.50, .33), (.35, .32), (.22, .36)]), '#4c5862', .55, .012, m)
    for x, y, r_ in ((.150, .540, .020), (.200, .560, .016), (.245, .545, .018), (.170, .495, .022), (.225, .505, .020), (.270, .500, .015), (.135, .455, .017),
        (.300, .540, .013), (.185, .448, .016)):
        E.mancha(M.p(bola(x, y, r_, r_ * .9)), '#f2f3ee', .55, .004, m)
    E.corta([(M.ab(P), [.002, .007, .002]) for P in ([(.420, .575), (.455, .535), (.520, .520)], [(.560, .560), (.535, .500), (.545, .440)],
        [(.255, .400), (.262, .450), (.245, .500)], [(.110, .470), (.135, .420), (.185, .402)], [(.500, .690), (.545, .640), (.570, .590)],
        [(.470, .640), (.520, .600), (.552, .560)])], fundo=.0030, escuro=.34, cor='#33404a', dentro=m)
    E.corta([(M.ab([(.300 + .026 * i, .455 - .004 * i), (.296 + .026 * i, .420 - .004 * i), (.312 + .026 * i, .392 - .003 * i)]), [.001, .005, .001]) for i in range(5)],
        fundo=.0024, escuro=.26, cor='#33404a', dentro=m)
    # dapples, thick on the croup, thin on the neck
    for k in range(60):
        x, y = E.rng.uniform(.10, .62), E.rng.uniform(.40, .72)
        E.mancha(M.p(bola(x, y, E.rng.uniform(.006, .012), n=14)), '#f2f4f2', .42, .003, m)
    # the front near legs, over the chest
    for P in ([(.500, .420), (.560, .390), (.625, .392), (.668, .355), (.712, .318), (.738, .300)],
        [(.485, .410), (.545, .350), (.580, .300), (.545, .255), (.505, .218), (.480, .208)]):
        perna(E, M, P, [.120, .088, .052, .044, .029, .026, .036, .025], G, GE, .024)
    # shoulder and haunch: the northern spiral, cut in a boss
    for x, y, r_, a0, v in ((.480, .445, .066, 2.4, -1.7), (.170, .490, .070, .6, 1.7)):
        c_ = M.p([(x, y)])[0]
        o = E.forma(bola(*c_, r_, n=50), G, .030, .012, .040, sombra=.45, sr=.008)
        s_ = -1 if M.m else 1
        E.corta([(mo.espiral(*c_, r_ * .84, r_ * .16, M.a(a0), v * s_), [.005, .011, .010]), bola(*c_, r_ * .93, n=50)], .003, .0030, .8, '#26303a', dentro=o)
        E.forma(bola(*c_, r_ * .15, n=20), '#b23a26', .044, .004, sombra=.3)
        esp = mo.espiral(*c_, r_ * .70, r_ * .22, M.a(a0 + v * .28), v * .86 * s_, 20)
        [E.forma(bola(*k_, .0040, n=10), '#f6f2e2', .043, .002, sombra=0) for k_ in esp[1::2]]
    # the red cloth on his back
    pano = M.cv([(.290, .585), (.400, .600), (.415, .520), (.395, .440), (.345, .420), (.300, .450), (.282, .520)])
    o = E.forma(pano, '#a83422', .034, .006, .02, sombra=.6, sr=.008)
    E.corta([(M.ab([(.296, .570), (.294, .500), (.312, .455), (.350, .434), (.386, .454), (.402, .520), (.396, .585)]), .008)], fundo=-.0014, escuro=.95, cor='#e9b94a',
        dentro=o)
    for x, y in ((.345, .540), (.345, .490)):
        E.corta([(M.p(cv([(x - .022, y), (x, y + .020), (x + .022, y), (x, y - .020)])), .005)], fundo=-.001, escuro=.95, cor='#e9b94a', dentro=o)
    # the mane, blown back
    for k in range(3):
        E.mechas(M.ms([(x - .012 * k, y - .024 * k, 2.72 + .30 * (y - .60) / .14 + E.rng.normal(0, .08), .17 + .03 * E.rng.random() - .025 * k, .030, -.65
            + .5 * E.rng.random()) for x, y in ao_longo(ab([(.420, .612), (.468, .678), (.525, .728), (.582, .752)], 8), 9)]), cr, .034 + .003 * k, .006, .0002)
    # the head
    q = M.cv([(.560, .752), (.612, .762), (.652, .728), (.690, .668), (.728, .612), (.750, .572), (.744, .542), (.716, .532), (.694, .548), (.672, .584), (.640, .604),
        (.600, .604), (.568, .640), (.548, .700)])
    m = E.forma(q, (GC, '#87929a', M.p([(.67, .72)])[0], M.p([(.61, .60)])[0]), .040, .016, .036, sombra=.7, sr=.012)
    E.mancha(M.cv([(.735, .598), (.752, .565), (.742, .538), (.714, .530), (.700, .550), (.716, .580)]), '#4a4a52', .75, .005, m)
    E.corta([(M.ab([(.744, .556), (.722, .556), (.704, .566)]), [.002, .005, .002]), (M.ab([(.574, .690), (.592, .640), (.632, .622), (.656, .640)]), [.002, .005, .002]),
        (M.ab([(.700, .630), (.680, .660), (.662, .672)]), [.001, .004, .001])], fundo=.0026, escuro=.7, dentro=m)
    E.forma(M.cv([(.722, .590), (.736, .582), (.733, .570), (.722, .576)]), '#17141a', .056, .001, sombra=0)
    for P, c_, z in (([(.570, .748), (.562, .780), (.580, .812), (.596, .784), (.598, .752)], '#7d8890', .038),
        ([(.596, .752), (.592, .788), (.618, .822), (.632, .786), (.628, .748)], GC, .050)):
        E.forma(M.cv(P), c_, z, .007, sombra=.6, sr=.006)
    E.forma(M.cv([(.606, .758), (.606, .785), (.617, .806), (.623, .784), (.620, .756)]), '#a8776a', .057, .001, sombra=0)
    E.mechas(M.ms([(.606 + .006 * i, .764 - .006 * i, 2.95 + .42 * i, .085, .017, .8 - .3 * i) for i in range(4)]
        + [(.618, .760, -1.35, .075, .016, .4), (.612, .762, -1.7, .070, .014, .3)]), cr, .056, .004)
    x, y = M.p([(.640, .690)])[0]
    E.forma(M.cv([(.606, .688), (.622, .716), (.650, .714), (.672, .684), (.644, .670)]), '#0f0e14', .054, .004, sombra=.3, sr=.003)
    E.forma(M.cv([(.614, .689), (.628, .708), (.648, .706), (.663, .686), (.642, .676)]), '#efe9d6', .057, .002, sombra=0, tom=0)
    E.forma(bola(x, y + .001, .0165, .0150, n=26), ('#5a2c14', '#120808', (x, y - .008), .018), .058, .004, sombra=0, tom=0, asp=.28)
    E.forma(bola(x - .005, y + .006, .0040, n=12), '#ffffff', .063, .001, sombra=0, tom=0)
    E.forma(bola(x + .005, y - .005, .0020, n=10), '#ffcf7a', .063, .001, sombra=0, tom=0)
    E.corta([(M.ab([(.602, .702), (.624, .730), (.654, .726), (.676, .700)]), [.002, .009, .008, .002])], fundo=-.003, escuro=.8, cor='#eef0ea')
    # the bridle: red leather, gold at its joints; the reins loose on the wind
    for P in ([(.728, .612), (.706, .592), (.684, .566)], [(.704, .600), (.664, .640), (.604, .664), (.556, .700)], [(.628, .752), (.604, .706), (.604, .664)]):
        E.corta([(M.ab(P), .0115)], fundo=-.003, escuro=.95, cor='#a02a1c')
    E.corta([(M.ab([(.700, .580), (.640, .530), (.540, .520), (.440, .560), (.330, .600), (.270, .640), (.220, .620)]), [.009, .009, .009, .005])], fundo=-.003,
        escuro=.95, cor='#a02a1c')
    for x, y in ((.704, .594), (.604, .664), (.628, .748)): E.ouro(bola(*M.p([(x, y)])[0], .0115, n=20), .060, .005, sombra=.4, sr=.003)
    # the sea under him, and what his hooves throw up
    ondas(E, .080, -.05, .85, .062, .205, ('#35658a', '#163656'), .030, '#eef4ee', True, .45, .3, .010)
    ondas(E, -.005, -.05, .85, .082, .290, ('#2a5478', '#0c2540'), .036, '#eef4ee', True, .15, .3, .012)
    for x, y in ((.045, .16), (.255, .14), (.378, .225), (.62, .165), (.125, .14), (.48, .20), (.74, .29)):
        for j in range(6):
            g = pi * (.15 + .14 * j) + E.rng.normal(0, .08)
            d = .024 + .034 * E.rng.random()
            c_ = M.p([(x + d * cos(g), y + d * sin(g))])[0]
            E.forma(cv([(c_[0] - .0045, c_[1] - .004), (c_[0], c_[1] + .010), (c_[0] + .0045, c_[1] - .004), (c_[0], c_[1] - .008)]), '#f2f6f0', .044, .003, sombra=.4,
                sr=.003)
    return E.fim(.17, quina=.22, lascas=.0)


# ------------------------------ the frost giant ------------------------------
def lasca(E, x, y, g, l, w, cor=('#e6f4f8', '#6fa3bd'), z=.03, alto=.007, sombra=.5):
    """An icicle: a long crystal with a ridge, lit at its root."""
    U = Eixo(x, y, 1, g)
    q = U([(-.006, -w * .42), (l * .10, -w * .5), (l * .62, -w * .30), (l, 0), (l * .55, w * .34), (l * .10, w * .5), (-.006, w * .42)])
    o = E.forma(q, (cor[0], cor[1], (x, y), U.pt(l, 0)), z, alto, None, 'chanfro', sombra, .005, .40, .06, .30)
    E.corta([(U([(0, 0), (l * .9, 0)]), [w * .10, w * .05])], fundo=-.0008, escuro=.6, cor='#ffffff', dentro=o)


def jotunn():
    """A giant of the frost comes down through the mountains, the fjord at his knees, one hand on a peak as on a doorpost. Ice blue on a teal night."""
    E = Talho(51)
    E.tabuas('#3a3a36', 6, False, tinta_='#164450', k=.95, z=.0006)
    E.escurece(.40, .56, .56, .8, 1.4, cor='#04141c')
    E.halo(.40, .62, .34, '#3f8c98', .55)
    r_ = np.random.default_rng(7)
    for _ in range(46):
        x, y = r_.uniform(0, .8), r_.uniform(.45, .9)
        w = r_.uniform(.0018, .0038)
        E.forma([(x - w, y), (x, y + w * 1.6), (x + w, y), (x, y - w * 1.6)], '#e8f4ee', .002, .001, sombra=0, tom=0)
    # the mountains behind, each a few planes, snow on its head
    for x, y0, h, w, c, c2, z in ((.12, .10, .56, .26, '#3b6e80', '#24505f', .003), (.70, .10, .62, .27, '#3b6e80', '#24505f', .003),
        (.42, .10, .44, .34, '#346474', '#1f4756', .002)):
        P = [(x - w, y0), (x - w * .62, y0 + h * .42), (x - w * .30, y0 + h * .66), (x, y0 + h), (x + w * .22, y0 + h * .74), (x + w * .55, y0 + h * .50), (x + w, y0)]
        o = E.forma(P, (c, c2, (0, y0 + h), (0, y0)), z, .010, .05, 'chanfro', .5, .010, .2)
        E.mancha([(x, y0 + h), (x + w * .22, y0 + h * .74), (x + w * .55, y0 + h * .50), (x + w, y0), (x + w * .10, y0), (x + w * .16, y0 + h * .5),
            (x + .01, y0 + h * .75)], '#16323e', .55, .002, o)
        E.mancha([(x - w * .34, y0 + h * .63), (x, y0 + h * 1.02), (x + w * .26, y0 + h * .71), (x + w * .14, y0 + h * .76), (x + w * .06, y0 + h * .66),
            (x - w * .06, y0 + h * .74), (x - w * .16, y0 + h * .60), (x - w * .24, y0 + h * .68)], '#dcebec', .92, .001, o)
    ondas(E, .175, -.05, .85, .016, .080, ('#2f7484', '#174a58'), .010, '#bfe0de', False, .3, .3, .006, .5, .004)
    PELE_, PE2, GEL = '#8fbccb', '#4a7f95', ('#eef8f9', '#74a8c0')
    # the legs in the water, the skirt of hides
    for x0, x1 in ((.285, .255), (.500, .545)):
        E.forma(mo.fita(ab([(x0, .30), (x1, .18), (x1 - .005, .08)], 10), [.165, .150, .135]), (PELE_, '#2f6276', (x0, .28), (x1, .10)), .012, .018, sombra=.7, sr=.012)
        E.corta([(ab([(x1 - .045, .205), (x1, .185), (x1 + .045, .205)]), [.002, .006, .002]),
            (ab([(x1 - .035, .175), (x1, .160), (x1 + .035, .175)]), [.002, .005, .002])], fundo=.002, escuro=.5, cor='#173a4a')
    # the body: a coat of dark hide
    q = cv([(.17, .56), (.28, .60), (.40, .61), (.52, .60), (.63, .56), (.645, .44), (.610, .33), (.640, .255), (.400, .215), (.165, .255), (.195, .33), (.155, .44)])
    m = E.forma(q, ('#34506c', '#182a3e', (.34, .56), (.44, .24)), .018, .020, .09, sombra=.75, sr=.014)
    E.mechas([(x + E.rng.normal(0, .004), y, -pi / 2 + (x - .40) * .9 + E.rng.normal(0, .08), .085, .036, .2 * (1 if x > .4 else -1))
        for y, n in ((.268, 14), (.300, 13)) for x in np.linspace(.180, .625, n)], ['#d3e6f2', '#9fc0d2', '#7fa6bd', '#bcd6e4'], .040, .006, .0001)
    E.corta([(ab([(x, .56), (x + d, .45), (x + d * .6, .36)]), [.002, .007, .003]) for x, d in ((.30, .012), (.355, .006), (.455, -.006), (.51, -.014))], fundo=.0024,
        escuro=.5, dentro=m)
    # the belt, its buckle a knot of silver
    E.forma(cv([(.180, .372), (.40, .345), (.625, .372), (.622, .318), (.40, .290), (.183, .318)]), '#6a2e20', .044, .008, .014, sombra=.6, sr=.007)
    [E.ouro(bola(x, .345 - .027 * (1 - ((x - .4) / .22) ** 2), .0095, n=18), .052, .004, PRATA, sombra=.4, sr=.003) for x in (.215, .255, .295, .505, .545, .585)]
    E.ouro(bola(.40, .318, .052, .046, n=50), .052, .005, PRATA, omb=.010, sombra=.6, sr=.006)
    E.forma(bola(.40, .318, .041, .035, n=40), '#1c3344', .054, .002, sombra=0)
    t = np.linspace(0, 2 * pi, 80)
    E.ouro(mo.fita(np.stack([.40 + .030 * np.sin(t), .318 + .024 * np.sin(2 * t)], 1), .0088), .057, .004, PRATA, sombra=.5, sr=.003)
    E.ouro(mo.fita(np.stack([.40 + .022 * np.sin(2 * t), .318 + .029 * np.sin(t)], 1), .0066), .059, .004, PRATA, sombra=.5, sr=.003)
    # the pine he carries, torn up by the root
    tr = ab([(.560, .300), (.625, .440), (.690, .600), (.745, .740), (.79, .86)], 10)
    o = E.forma(mo.fita(tr, [.046, .052, .056, .060, .066]), '#7d5636', .046, .012, sombra=.7, sr=.010)
    E.corta([(lado_de(tr, d)[2:-2], [.002, .005, .002]) for d in (-.014, .001, .015)], fundo=.0022, escuro=.6, dentro=o)
    for k in range(9):
        a = 1.15 + (k - 4) * .30
        c_ = (.735 + .012 * cos(k), .725 + .006 * k)
        E.forma(mo.fita(mecha(*c_, a, .10 + .02 * (k % 3), .9 * (1 if k % 2 else -1)), [.022, .016, .010, .002]), '#5e3c24' if k % 2 else '#7d5636', .050, .005,
            sombra=.5, sr=.004)
    # the arm that carries it, and the fist
    E.forma(mo.fita(ab([(.625, .530), (.690, .450), (.700, .380), (.655, .372)], 10), [.150, .130, .098, .080]), (PELE_, PE2, (.62, .52), (.72, .40)), .052, .018,
        sombra=.7, sr=.012)
    E.ouro(mo.fita(ab([(.650, .425), (.700, .395), (.742, .402)], 8), .020), .072, .005, PRATA, sombra=.5, sr=.005)
    E.corta([(ab([(.655, .424), (.700, .397), (.738, .403)]), .004)], fundo=.002, escuro=.7, cor='#2c4654')
    for i in range(4):
        x, y = .598 + .014 * i, .355 + .030 * i
        f = E.forma(mo.fita(ab([(x + .062, y - .012), (x + .028, y + .008), (x - .016, y + .004), (x - .022, y - .012)], 8), [.032, .036, .034, .026]),
            (GEL[0] if i > 3 else '#a9cfda', PE2, (x, y + .015), (x, y - .02)), .066 + .001 * (3 - i), .010, sombra=.6, sr=.005)
        E.forma(bola(x - .016, y - .007, .008, .010, n=14), '#dff0f3', .077, .001, sombra=0)
    E.forma(mo.fita(ab([(.668, .340), (.628, .334), (.596, .348)], 8), [.034, .036, .028]), '#9cc6d3', .074, .009, sombra=.6, sr=.005)
    # the other arm: out to the peak, the hand over it
    E.forma(cv([(-.06, .10), (-.03, .30), (.055, .42), (.100, .455), (.145, .40), (.205, .24), (.235, .10)]), ('#4a7f90', '#1f4452', (.08, .45), (.12, .12)), .030, .016,
        .06, 'chanfro', .7, .010, .2)
    E.mancha(cv([(.0, .33), (.055, .42), (.100, .458), (.145, .40), (.165, .345), (.130, .365), (.105, .325), (.075, .37), (.045, .315)]), '#e4f0f0', .95, .001)
    E.forma(mo.fita(ab([(.175, .540), (.085, .525), (.040, .470), (.070, .440)], 10), [.150, .128, .096, .082]), (PELE_, PE2, (.15, .57), (.03, .45)), .052, .018,
        sombra=.7, sr=.012)
    E.ouro(mo.fita(ab([(-.006, .505), (.036, .487), (.086, .500)], 8), .020), .072, .005, PRATA, sombra=.5, sr=.005)
    E.corta([(ab([(.0, .505), (.036, .489), (.082, .500)]), .004)], fundo=.002, escuro=.7, cor='#2c4654')
    E.forma(cv([(.030, .470), (.080, .492), (.128, .470), (.148, .430), (.120, .400), (.060, .400), (.030, .430)]), ('#a9cfda', PE2, (.08, .48), (.09, .39)), .066, .014,
        sombra=.6, sr=.008)
    for i, (x, dx, l) in enumerate(((.046, -.020, .072), (.076, -.004, .084), (.106, .012, .080), (.134, .028, .066))):
        f = E.forma(mo.fita(ab([(x, .425), (x + dx * .5, .400 - l * .35), (x + dx * 1.0, .405 - l)], 8), [.032, .035, .034, .026]), ('#b7d8e1', PE2, (x, .43), (x, .33)),
            .074, .010, sombra=.65, sr=.006)
        E.corta([(ab([(x + dx * .5 - .012, .402 - l * .35), (x + dx * .5, .398 - l * .35), (x + dx * .5 + .012, .402 - l * .35)]), .0028)], fundo=.0016, escuro=.5,
            cor='#24485a', dentro=f)
        E.forma(bola(x + dx, .412 - l, .009, .011, n=14), '#e6f4f6', .085, .001, sombra=0)
    # the collar of white bear, the shoulders
    for y, n, l in ((.515, 17, .115), (.548, 16, .105), (.578, 13, .090)):
        E.mechas([(x, y + .050 * (1 - ((x - .40) / .30) ** 2) + E.rng.normal(0, .004), -pi / 2 + (x - .40) * 2.6 + E.rng.normal(0, .10), l, .040,
            .35 * (1 if x > .4 else -1)) for x in np.linspace(.40 - .014 * n - .02, .40 + .014 * n + .02,
            n)], ['#e2f0fa', '#b4d0e0', '#8fb3c8', '#cfe3f0'], .074, .007, .0001)
    # the head: hair of rime, ear, face
    H = Eixo(.40, .672, .235)
    [lasca(E, *H.pt(.40 * cos(a) * .95, .16 + .30 * sin(a)), a + .10 * sin(9 * a), .235 * (.34 + .16 * (i % 2)), .042, ('#8cc0d6', '#e6f6ff'), .084, .007)
        for i, a in enumerate(np.linspace(-.25, pi + .25, 17))]
    for sg in (1, -1):
        E.forma(H.cv([(sg * .40, .10), (sg * .52, .16), (sg * .55, .02), (sg * .47, -.12), (sg * .38, -.10)]), PE2, .088, .008, sombra=.5)
        E.ouro(mo.fita(H(np.stack([sg * .50 + .055 * np.cos(np.linspace(0, 2 * pi, 24)), -.16 + .075 * np.sin(np.linspace(0, 2 * pi, 24))], 1)), .0055), .098, .004,
            PRATA, sombra=.5, sr=.003)
    f = E.forma(H.cv([(.0, .50), (.22, .46), (.38, .32), (.43, .10), (.42, -.12), (.36, -.32), (.20, -.44), (0, -.48), (-.20, -.44), (-.36, -.32), (-.42, -.12),
        (-.43, .10), (-.38, .32), (-.22, .46)]), ('#a9d0dc', '#5b90a6', H.pt(-.1, .3), H.pt(.2, -.4)), .092, .022, .055, sombra=.7, sr=.012)
    for sg in (1, -1):
        E.forma(H.cv([(sg * .07, .08), (sg * .20, .13), (sg * .36, .08), (sg * .34, -.02), (sg * .20, -.07), (sg * .09, -.01)]), '#0d2430', .112, .001, sombra=0,
            borda=.2)
        E.forma(H.cv([(sg * .16, -.05), (sg * .33, -.05), (sg * .39, -.17), (sg * .28, -.25), (sg * .14, -.18)]), '#9cc8d6', .108, .010, .02, sombra=.3)
        c_ = H.pt(sg * .205, .020)
        E.forma(bola(*c_, .0150, .0125, n=24), ('#ffffff', '#6fe0f0', c_, .016), .113, .004, sombra=0, tom=0)
        E.forma(bola(*c_, .0045, n=14), '#0a1c26', .118, .001, sombra=0)
        E.mechas([(*H.pt(sg * (.09 + .055 * i), .115 + .022 * i - .003 * i * i), (0 if sg > 0 else pi) + sg * (.45 - .10 * i), .055, .024, -.5 * sg) for i in range(6)],
            ['#f2f8f8', '#d3e6ea'], .124, .005)
    E.forma(H.cv([(-.36, .17), (-.20, .235), (-.05, .175), (.05, .175), (.20, .235), (.36, .17), (.30, .125), (.17, .135), (.06, .06), (-.06, .06), (-.17, .135),
        (-.30, .125)]), '#86b8c8', .112, .008, sombra=.55, sr=.006)
    E.corta([(H.ab([(-.24, .30), (-.10, .325), (.0, .30), (.10, .325), (.24, .30)]), [.002, .005, .002]),
        (H.ab([(-.18, .385), (0, .375), (.18, .385)]), [.002, .004, .002]), (H.ab([(-.030, .15), (-.022, .21), (-.040, .27)]), .004),
        (H.ab([(.030, .15), (.022, .21), (.040, .27)]), .004)], fundo=.0024, escuro=.55, cor='#214a5e')
    E.forma(H.cv([(-.055, .14), (.055, .14), (.075, .0), (.135, -.10), (.125, -.185), (.05, -.205), (0, -.220), (-.05, -.205), (-.125, -.185), (-.135, -.10),
        (-.075, .0)]), ('#b9dbe4', '#7db0c2', H.pt(-.06, .1), H.pt(.1, -.2)), .116, .014, .022, sombra=.6, sr=.007)
    [E.forma(bola(*H.pt(sg * .065, -.175), .0062, .0040, n=12), '#0d2430', .131, .001, sombra=0) for sg in (1, -1)]
    # the mouth and the beard: icicles, row upon row
    E.forma(H.cv([(-.15, -.295), (0, -.265), (.15, -.295), (.10, -.365), (0, -.380), (-.10, -.365)]), '#0a1a24', .114, .001, sombra=0)
    E.forma(H(caixa(-.085, -.330, .085, -.292)), '#e8f0ea', .115, .003, sombra=.2)
    E.corta([(H([(x, -.29), (x, -.335)]), .0022) for x in (-.055, -.028, 0, .028, .055)], escuro=.7, cor='#25404c')
    for n, y, l, a_, z in ((15, -.30, .64, .82, .112), (12, -.36, .54, .60, .116), (9, -.40, .42, .40, .120)):
        [lasca(E, *H.pt(.40 * sin(u) , y + .28 * (1 - cos(u))), -pi / 2 + u * .42, .235 * l * (1 - .45 * abs(u) / a_) * (1 + .12 * (i % 2)), .036,
            ('#e4f5ff', '#7fb4c9') if i % 2 else ('#bfe0ee', '#5f9ab4'), z, .008) for i, u in enumerate(np.linspace(-a_ * 1.4, a_ * 1.4, n))]
    for sg in (1, -1):
        E.mechas([(*H.pt(sg * (.03 + .022 * i), -.232 - .010 * i), (-.35 if sg > 0 else pi + .35), .105 - .008 * i, .030, -.75 * sg) for i in range(5)],
            ['#ffffff', '#d9ecf0'], .130, .006)
    # what is small: pines on his shoulders, a ship, a village with its fires lit
    pinheiros(E, [(.150, .580, .070), (.185, .592, .052), (.112, .560, .050), (.640, .588, .050), (.602, .600, .038)], '#14382f', .092)
    for i, y in enumerate((.105, .055, .005)):
        ondas(E, y, -.05, .85, .020 + .004 * i, .095 + .015 * i, ('#2a6c7c', '#113c4a'), .050 + .004 * i, '#cfe9e6', True, .4 * i, .3, .008, .55, .005)
    for x, y, d in ((.255, .135, .06), (.545, .135, .062)):
        E.corta([(np.stack([x + d * r * np.cos(np.linspace(pi * .05, pi * .95, 20)) * 1.6, y - .010 + d * .20 * r * np.sin(np.linspace(pi * .05, pi * .95, 20))], 1),
            [.001, .005, .001]) for r in (1, 1.35)], fundo=-.001, escuro=.9, cor='#eaf7f5')
    E.forma(cv([(.62, -.05), (.62, .05), (.66, .085), (.74, .10), (.86, .10), (.86, -.05)]), ('#e9f1ee', '#8fb0b8', (.7, .1), (.7, .0)), .070, .006, .02, sombra=.6)
    for x, y, w in ((.700, .080, .070), (.765, .070, .080)): casa_miuda(E, x, y, w, '#2a2018', .076)
    navio_miudo(E, .400, .052, .150, .072)
    E.acende(.735, .10, .05, .075, '#ff9a3a', 1.3, .15, 2.2); E.acende(.40, .10, .05, .05, '#ff9a3a', .7, .15, 2.4)
    return E.fim(.28, quina=.24, lascas=.05)


def navio_miudo(E, x, y, w, z, vela=('#c8442c', '#f0e4c4'), casco='#5e3a20'):
    """A longship as small as a toy: the striped sail, the two high ends, a row of shields."""
    B = Eixo(x, y, w)
    E.corta([(B([(0, .08), (0, .72)]), .022 * w)], fundo=-.002, escuro=.95, cor='#3a2412')
    v = E.forma(B.cv([(-.25, .66), (0, .68), (.25, .66), (.28, .40), (.24, .24), (0, .20), (-.24, .24), (-.22, .44)]), vela[1], z, .005, sombra=.5, sr=.004)
    [E.mancha(B([(a, .1), (a + .07, .1), (a + .07, .8), (a, .8)]), vela[0], .95, 0, v) for a in (-.22, -.075, .07, .215)]
    m = E.forma(B.cv([(-.56, .46), (-.52, .30), (-.46, .14), (-.34, .02), (0, -.04), (.34, .02), (.46, .14), (.52, .30), (.58, .48), (.62, .40), (.44, .16), (.32, .115),
        (0, .09), (-.32, .115), (-.42, .18), (-.48, .34)]), casco, z + .004, .005, sombra=.6, sr=.004)
    E.corta([(B.ab([(-.42, .10), (0, .02), (.42, .10)]), .012 * w)], fundo=.0014, dentro=m)
    for i in range(7):
        E.forma(bola(*B.pt(-.30 + .10 * i, .095 + .03 * ((i - 3) / 3) ** 2), .046 * w, n=14), ('#e8b84a', '#c8442c', '#e9e2cc')[i % 3], z + .009, .003, sombra=.4,
            sr=.002)


# ------------------------------ the draugr ------------------------------
def moedas(E, xs, z=.03, r=(.011, .016), prata=.12):
    """Coins, rings and cups heaped: xs, their places, the furthest first."""
    for i, (x, y) in enumerate(xs):
        a = E.rng.uniform(r[0], r[1])
        e = E.rng.uniform(.45, .95)
        g = E.rng.uniform(-.5, .5)
        o = E.ouro(bola(x, y, a, a * e, g, n=22), z + .00003 * i, .0040, PRATA if E.rng.random() < prata else OURO_, omb=.004, sombra=.6, sr=.004)
        E.corta([(np.vstack([q := bola(x, y, a * .70, a * e * .70, g, n=16), q[:1]]), .0016), (mo.poe([(-a * .32, 0), (a * .32, 0)], x, y, g + i), .0022),
            (mo.poe([(0, -a * e * .32), (0, a * e * .32)], x, y, g + i), .0022)], fundo=.0010, escuro=.6, cor='#5a3a10', dentro=o)


def draugr():
    """The dead man sits up on his gold in the ship they buried him in; his eyes are lit, and the thief's torch leans away from him."""
    E = Talho(61); E.tabuas('#2c2418', 7, True, tinta_='#18211f', k=.90, z=.0009); E.escurece(.40, .55, .50, .7, 1.3, cor='#050807')
    # the ship round him: the ribs, the planks, the high stern behind his head
    for i in range(6):
        r = .28 + .085 * i
        a = np.linspace(pi * 1.04, -pi * .04, 40)
        E.forma(mo.fita(np.stack([.40 + r * .94 * np.cos(a), .20 + r * .98 * np.sin(a)], 1), .030), ('#4a3a26', '#1c1810', (.40, .20 + r), (.40, .2)), .003 + .0012 * i,
            .006, sombra=.6, sr=.007)
    for x in (.06, .74):
        E.forma(mo.fita(ab([(x, -.02), (x * .96 + .016, .30), (x * .84 + .064, .60), (x * .55 + .18, .90)], 12), [.05, .046, .040, .034]), '#57442c', .012, .010,
            sombra=.6)
    for x, y0, l in ((.20, .90, .15), (.27, .90, .09), (.55, .90, .10), (.62, .90, .17), (.68, .9, .07)):
        E.forma(mo.fita(mecha(x, y0, -pi / 2 + .1 * sin(x * 40), l, .8 * cos(x * 50)), [.012, .008, .006, .001]), '#3e3524', .014, .004, sombra=.5)
    # the cloak behind, ragged
    E.forma(cv([(.40, .60), (.27, .57), (.17, .47), (.11, .30), (.05, .12), (.10, .02), (.40, .0), (.70, .02), (.75, .12), (.69, .30), (.63, .47), (.53, .57)]),
        ('#3d5a45', '#16251d', (.3, .55), (.5, .05)), .016, .016, .06, sombra=.7, sr=.014)
    E.corta([(ab([(.40 + s * a, .50), (.40 + s * (a + .05), .30), (.40 + s * (a + .10), .06)]), [.002, .010, .006]) for s in (1, -1) for a in (.15, .19, .225)],
        fundo=.0035, escuro=.55)
    # the knees, the hose, the mail to the thighs
    for s in (1, -1):
        E.forma(mo.fita(ab([(.40 + s * .075, .315), (.40 + s * .175, .270), (.40 + s * .180, .180), (.40 + s * .165, .05)], 10), [.120, .125, .095, .075]),
            ('#5a4a34', '#28201a', (.40 + s * .15, .32), (.40 + s * .15, .06)), .026, .018, sombra=.7, sr=.012)
        E.corta([(ab([(.40 + s * .235, .16 - .035 * i), (.40 + s * .175, .148 - .035 * i), (.40 + s * .125, .17 - .035 * i)]), .010) for i in range(4)], fundo=-.003,
            escuro=.95, cor='#8a7650')
    ML = '#7f8a8c'
    m = E.forma(cv([(.40, .575), (.30, .560), (.235, .500), (.250, .400), (.225, .285), (.30, .265), (.40, .285), (.50, .265), (.575, .285), (.550, .400), (.565, .500),
        (.50, .560)]), (ML, '#3a4444', (.33, .55), (.48, .28)), .034, .018, .07, sombra=.7, sr=.012, asp=.40)
    E.escamas(m, [(.40, .27), (.40, .60)], [.18, .18], .0175, '#12181a', .0016, .8, '#c8d2d0')
    E.forma(cv([(.232, .395), (.40, .372), (.568, .395), (.566, .362), (.40, .338), (.234, .362)]), '#5a3220', .054, .007, .012, sombra=.6, sr=.006, dentro=m)
    E.ouro(caixa(.365, .332, .435, .386), .061, .005, sombra=.6, sr=.005)
    E.forma(bola(.40, .359, .013, n=20), ('#e05038', '#7a1410', (.396, .364), .014), .066, .004, sombra=.3)
    # arms: thin blue forearms, then the mail sleeves over their elbows; both hands on the pommel
    MOR, MO2 = '#8fa6a4', '#42585c'; BR = [(.268, .520), (.178, .440), (.160, .350), (.212, .305), (.262, .312)]
    for s in (1, -1):
        L = Lado() if s < 0 else Lado(.40)
        E.forma(L.fita([(.215, .300), (.300, .330), (.360, .392)], [.056, .050, .040], 10), (MOR, MO2, L.p([(.28, .35)])[0], L.p([(.30, .30)])[0]), .054, .011, sombra=.6,
            sr=.007)
        E.corta([(L.ab([(.260, .312 + d), (.305, .333 + d), (.352, .384 + d)]), [.001, .003, .001]) for d in (-.007, .006)], fundo=.002, escuro=.6, cor='#1f3034')
        E.ouro(L.fita([(.300, .358), (.318, .338), (.322, .312)], .017), .064, .005, sombra=.6, sr=.004)
        E.forma(L.fita(BR, [.125, .118, .106, .092, .082], 10), (ML, '#38403f', L.p([(.23, .53)])[0], L.p([(.18, .33)])[0]), .058, .016, sombra=.75, sr=.012)
        m_ = E.masc(L.fita(BR, [.118, .110, .098, .085, .074], 10))
        E.escamas(m_, L.ab(BR), [.06, .055, .05, .045, .04], .0175, '#12181a', .0014, .75, '#c8d2d0')
        E.corta([(L.ab([(.259, .350), (.266, .312), (.259, .274)]), .008)], fundo=-.003, escuro=.95, cor='#5a3220')
    # the sword, on its point in the gold
    E.forma([(.372, .400), (.428, .400), (.421, .10), (.40, .04), (.379, .10)], '#9aa6aa', .068, .005, .010, 'chanfro', .7, .008, .3, 0, .30)
    E.mancha([(.393, .40), (.407, .40), (.404, .12), (.40, .10), (.396, .12)], '#4d5a5e', .8, .001)
    E.corta([(np.array([[.40 + (-1) ** i * .006, .365 - .030 * i], [.40 - (-1) ** i * .006, .350 - .030 * i]]), .0028) for i in range(8)], fundo=.001, escuro=.8,
        cor='#c9a04a')
    E.ouro(cv([(.322, .412), (.40, .404), (.478, .412), (.482, .388), (.40, .378), (.318, .388)]), .074, .007, sombra=.6, sr=.006)
    E.forma(caixa(.386, .406, .414, .485), '#4a2a1c', .072, .006, sombra=.4)
    E.ouro(cv([(.362, .482), (.374, .510), (.40, .522), (.426, .510), (.438, .482), (.40, .474)]), .084, .008, sombra=.6)
    for s in (-1, 1):
        for i in range(4):
            x, y = .40 + s * .008, .426 + .0165 * i + (.004 if s > 0 else 0)
            f = E.forma(mo.fita(ab([(x + s * .050, y - .010), (x + s * .026, y + .004), (x - s * .004, y + .002), (x - s * .014, y - .005)], 8),
                [.018, .020, .018, .012]), ('#b6c8c4', MO2, (x, y + .008), (x, y - .010)), .080 + (.003 if s > 0 else 0), .006, sombra=.6, sr=.004)
            E.corta([(np.array([[x + s * .022, y - .004], [x + s * .020, y + .009]]), .0022)], fundo=.0014, escuro=.6, cor='#1f3034', dentro=f)
        E.forma(cv([(.40 + s * .044, .405), (.40 + s * .066, .425), (.40 + s * .066, .465), (.40 + s * .050, .490), (.40 + s * .034, .478), (.40 + s * .034, .430)]), MOR,
            .082, .007, sombra=.5, sr=.005)
    # the head
    H = Eixo(.40, .690, .245)
    for sg in (1, -1):
        E.mechas([(*H.pt(sg * (.30 + .02 * i), .12 - .05 * i), -pi / 2 + sg * (.34 - .05 * i), .15 + .012 * i, .030, sg * .25 * (-1) ** i) for i in range(6)],
            ['#a9a794', '#8a8a7c', '#c4c0aa'], .062, .006)
    E.forma(H.cv([(0, .34), (.26, .30), (.34, .10), (.325, -.08), (.245, -.17), (.22, -.32), (.13, -.44), (0, -.48), (-.13, -.44), (-.22, -.32), (-.245, -.17),
        (-.325, -.08), (-.34, .10), (-.26, .30)]), ('#93aaa6', '#3f5558', H.pt(-.1, .1), H.pt(.15, -.45)), .072, .020, .05, sombra=.7, sr=.012)
    for sg in (1, -1):
        E.forma(H.cv([(sg * .10, -.12), (sg * .22, -.13), (sg * .215, -.30), (sg * .13, -.36), (sg * .13, -.24)]), '#22343a', .087, .001, .02, sombra=0, borda=.0, k=.75)
        E.forma(H.cv([(sg * .08, -.07), (sg * .20, -.055), (sg * .325, -.07), (sg * .27, -.155), (sg * .16, -.135)]), '#a3b8b2', .088, .010, sombra=.4, sr=.004)
        E.forma(bola(*H.pt(sg * .165, .015), .029, .024, n=30), '#06090c', .090, .001, sombra=0)
    E.forma(H.cv([(-.045, .06), (.045, .06), (.055, -.07), (.085, -.155), (.03, -.175), (0, -.15), (-.03, -.175), (-.085, -.155), (-.055, -.07)]),
        ('#a9bcb6', '#5c7473', H.pt(-.04, 0), H.pt(.05, -.17)), .092, .010, sombra=.5, sr=.005)
    [E.forma(cv([H.pt(sg * .018, -.158), H.pt(sg * .045, -.120), H.pt(sg * .058, -.160)], 5), '#0b1012', .101, .001, sombra=0) for sg in (1, -1)]
    # the teeth: the lips have long gone dry
    E.forma(H.cv([(-.135, -.235), (0, -.205), (.135, -.235), (.125, -.330), (0, -.355), (-.125, -.330)]), '#0c1112', .090, .001, sombra=0)
    for i in range(8):
        x = -.105 + .030 * i
        E.forma(H(cv([(x - .013, -.228 - .10 * x * x * 6), (x + .013, -.228 - .10 * x * x * 6), (x + .011, -.283), (x - .011, -.283)], 5)), '#d8cda4', .092, .004,
            sombra=.2, sr=.002)
        E.forma(H(cv([(x - .012, -.291), (x + .012, -.291), (x + .010, -.335 + x * x * 1.5), (x - .010, -.335 + x * x * 1.5)], 5)), '#c4b88e', .091, .004, sombra=.2,
            sr=.002)
    # the helm: iron, a gilt crest, the spectacles; behind them the light
    h = E.forma(H.cv([(-.345, .085), (-.345, .24), (-.25, .42), (-.10, .53), (0, .56), (.10, .53), (.25, .42), (.345, .24), (.345, .085), (.18, .105), (0, .085),
        (-.18, .105)]), ('#8d9899', '#2c3638', H.pt(-.14, .40), H.pt(.24, .12)), .092, .020, .05, sombra=.65, sr=.010, asp=.36)
    for P, w in (([(0, .56), (0, .36), (0, .10)], [.012, .022, .026]),):
        E.ouro(mo.fita(H.ab(P), w), .110, .006, sombra=.6, sr=.004)
        E.corta([(H.ab(P), [.004, .005, .004])], fundo=.002, escuro=.6, cor='#5a3a10')
    [E.forma(bola(*H.pt(x, y), .0052, n=12), '#d8b25c', .114, .003, sombra=.4, sr=.002)
        for x, y in ((-.27, .22), (-.20, .34), (-.12, .43), (.27, .22), (.20, .34), (.12, .43), (-.10, .24), (.10, .24))]
    for sg in (1, -1):
        c_ = np.array(H.pt(sg * .160, .000))
        a = np.linspace(pi * 1.02, 2 * pi * .99, 30)
        E.ouro(mo.fita(np.stack([c_[0] + .037 * np.cos(a), c_[1] + .004 + .031 * np.sin(a)], 1), .0095), .110, .006, sombra=.6, sr=.005)
        E.forma(H.cv([(sg * .03, .02), (sg * .10, .085), (sg * .22, .10), (sg * .31, .06), (sg * .29, -.03), (sg * .20, -.085), (sg * .09, -.07)]), '#05080c', .104, .001,
            sombra=0, borda=0)
        P = H.ab([(sg * .005, .015), (sg * .10, .085), (sg * .24, .155), (sg * .375, .175)])
        E.ouro(mo.fita(P, [.020, .032, .030, .016]), .112, .008, sombra=.8, sr=.007)
        E.corta([(P[2:-2], [.002, .005, .002])], fundo=.002, escuro=.65, cor='#5a3a10')
        E.ouro(bola(*H.pt(sg * .375, .180), .011, n=18), .118, .005, sombra=.5, sr=.003)
        E.halo(*c_, .030, '#2f9cf0', .85, 1.6)
        E.forma(bola(*c_, .0150, .0125, n=26), ('#f4ffff', '#3aa8f4', c_, .0145), .108, .003, sombra=0, tom=0, borda=0)
        E.forma(bola(*c_, .0050, n=14), '#ffffff', .111, .001, sombra=0, tom=0, borda=0)
    E.ouro(H.cv([(-.032, .10), (.032, .10), (.040, -.05), (0, -.11), (-.040, -.05)]), .114, .006, sombra=.6, sr=.004)
    # the beard, thin and long, two of its plaits still ringed
    for sg in (1, -1):
        E.mechas([(*H.pt(sg * (.16 - .024 * i), -.33 - .025 * i), -pi / 2 + sg * (.16 - .05 * i), .072 + .010 * i, .022, -.3 * sg) for i in range(6)],
            ['#b5b29c', '#98978a', '#cfcab4'], .098, .006)
        E.mechas([(*H.pt(sg * .03, -.200), (0 if sg > 0 else pi) - sg * .35, .062, .017, -.9 * sg),
            (*H.pt(sg * .05, -.195), (0 if sg > 0 else pi) - sg * .15, .060, .014, -.9 * sg)], ['#cfcab4', '#b5b29c'], .104, .004)
    # the gold: heaped over his feet
    r = np.random.default_rng(5)
    xs = [(x, y) for x, y in zip(r.uniform(-.02, .82, 760), r.uniform(-.01, .20, 760)) if y < .055 + .105 * abs((x - .40) / .40) ** 1.2 + .02 * sin(x * 23)]
    xs.sort(key=lambda q: -q[1])
    E.forma(cv([(-.1, -.1), (-.1, .15), (.10, .115), (.25, .065), (.40, .050), (.55, .065), (.70, .115), (.9, .15), (.9, -.1)]), '#8a6420', .040, .004, sombra=.7)
    moedas(E, xs, .046)
    copo(E, .175, .075, .115, .10)
    a = np.linspace(0, 2 * pi, 40)
    E.ouro(mo.fita(np.stack([.595 + .046 * np.cos(a), .062 + .032 * np.sin(a)], 1), .015), .066, .008, sombra=.7)
    E.corta([(np.stack([.595 + np.array([.039, .053]) * cos(q), .062 + np.array([.027, .037]) * sin(q + .25)], 1), .0026)
        for q in np.linspace(0, 2 * pi, 26, endpoint=False)], fundo=.002, escuro=.7, cor='#5a3a10')
    # the thief: only his fist and the torch, that leans away
    E.forma(mo.fita(ab([(.86, .16), (.775, .235), (.735, .290)], 8), [.13, .105, .080]), ('#8a4a2a', '#4a2416', (.76, .29), (.84, .2)), .084, .014, sombra=.8, sr=.014)
    E.corta([(ab([(.700, .265), (.735, .300), (.780, .315)]), .010)], fundo=-.003, escuro=.95, cor='#d8a850')
    E.forma(mo.fita([(.735, .235), (.700, .385)], [.024, .034]), '#6a4526', .092, .008, sombra=.7, sr=.008)
    E.corta([(np.array([[.690, .345 + .014 * i], [.722, .352 + .014 * i]]), .005) for i in range(4)], fundo=-.002, escuro=.9, cor='#c9b48a')
    for i in range(4):
        x, y = .724 - .0035 * i, .268 + .021 * i
        f = E.forma(mo.fita(ab([(x + .040, y - .006), (x + .014, y + .006), (x - .014, y + .002), (x - .020, y - .008)], 8), [.021, .024, .022, .014]),
            ('#e8b48a', '#a86a48', (x, y + .010), (x, y - .012)), .100, .007, sombra=.6, sr=.004)
    E.forma(mo.fita(ab([(.758, .330), (.730, .350), (.704, .345)], 8), [.024, .025, .018]), '#dca27a', .104, .006, sombra=.6, sr=.004)
    for g, l, w, b, c in ((1.60, .20, .070, -.9, '#c8401c'), (1.25, .18, .060, -1.0, '#c8401c'), (1.95, .15, .055, -1.1, '#e8641e'), (1.50, .165, .050, -1.0, '#f08a2a'),
        (1.75, .12, .040, -1.1, '#f6b03c'), (1.55, .10, .032, -.8, '#ffe28a')):
        E.forma(mo.fita(mecha(.697, .390, g, l, b), [w * .6, w, w * .8, w * .4, .002], (1, 0)), c, .098 + .002 * (l < .16) + .004 * (l < .13), .006, sombra=.2, tom=0,
            borda=.2)
    E.acende(.70, .45, .10, .125, '#ff8a34', 1.7, .06, 2.0); E.acende(.40, .70, .10, .055, '#3fb0ff', .9, .12, 2.2)
    return E.fim(.35, quina=.24, lascas=.08)


def copo(E, x, y, w, h, z=.066):
    """A gold cup lying in the heap."""
    B = Eixo(x, y, 1, .35)
    E.ouro(B.cv([(-.035, .075), (.035, .075), (.032, .035), (.010, .015), (.008, -.012), (.026, -.026), (-.026, -.026), (-.008, -.012), (-.010, .015), (-.032, .035)]), z,
        .012, sombra=.7)
    E.forma(B(bola(0, .075, .035, .009, n=24)), '#2a1a08', z + .012, .001, sombra=0)
    E.corta([(B.ab([(-.034, .055), (0, .046), (.034, .055)]), .003)], fundo=.0016, escuro=.6, cor='#5a3a10')
    [E.forma(bola(*B.pt(a, .035), .0055, n=12), c, z + .013, .003, sombra=.3, sr=.002) for a, c in ((-.018, '#c23a2a'), (0, '#2f6ea8'), (.018, '#c23a2a'))]


# ------------------------------ yggdrasil ------------------------------
def ninho(E, x, y, r, luz, funda, icone, aro=PRATA):
    """A world, small and lit, in its ring: icone(E, x, y, r, z) draws what is in it."""
    E.forma(bola(x, y, r * 1.22, n=44), TREVA, .024, .003, sombra=.75, sr=.010)
    E.ouro(bola(x, y, r * 1.15, n=44), .026, .005, aro, omb=r * .14, sombra=0)
    o = E.forma(bola(x, y, r * .96, n=44), (luz, funda, (x, y + r * .15), r * 1.05), .027, .005, omb=r * .5, sombra=0, tom=0, borda=.25)
    icone(E, x, y, r, .033)
    return o


def _sol(E, x, y, r, z):
    [E.forma(mo.poe([(r * .36, -r * .10), (r * .72, 0), (r * .36, r * .10)], x, y, a), '#fff3c0', z, .002, sombra=0, tom=0)
        for a in np.linspace(0, 2 * pi, 10, endpoint=False)]
    E.forma(bola(x, y, r * .32, n=24), '#fff6d0', z + .002, .003, sombra=.2, sr=.002, tom=0)
def _gelo(E, x, y, r, z):
    E.corta([(mo.poe([(0, 0), (r * .72, 0)], x, y, a), r * .11) for a in np.linspace(0, 2 * pi, 6, endpoint=False)]
        + [(mo.poe([(r * .62, s * r * .22), (r * .42, 0)], x, y, a), r * .09) for a in np.linspace(0, 2 * pi, 6, endpoint=False) for s in (1, -1)], fundo=-.002, escuro=1,
        cor='#ffffff')
def _fogo(E, x, y, r, z):
    [E.forma(mo.fita(mecha(x + dx * r, y - r * .62, g, l * r, b), [w * r * .7, w * r, w * r * .6, .001], (1, 0)), c, z, .003, sombra=.2, sr=.002, tom=0)
        for dx, g, l, b, w, c in ((-.22, 1.8, 1.0, -.6, .42, '#d8401c'), (.22, 1.35, 1.05, .6, .42, '#d8401c'), (0, 1.55, 1.35, .4, .46, '#f08a2a'),
        (0, 1.6, .8, -.3, .28, '#ffe28a'))]
def _folha(E, x, y, r, z):
    [E.pena(x - r * .05, y - r * .55, 1.57 + a, r * l, r * .40, '#d9f0a0', a * .3, z, .003, None, 4) for a, l in ((.85, .95), (-.85, .95), (0, 1.25))]
def _lua(E, x, y, r, z):
    E.forma(cv([(x + r * .15, y + r * .62), (x - r * .45, y + r * .30), (x - r * .45, y - r * .32), (x + r * .15, y - r * .62), (x - r * .08, y - r * .25),
        (x - r * .08, y + r * .25)]), '#f4f6ff', z, .003, sombra=.2, tom=0)
    [E.forma(bola(x + a * r, y + b * r, r * .07, n=8), '#ffffff', z, .001, sombra=0) for a, b in ((.35, .25), (.5, -.1), (.22, -.28))]
def _monte(E, x, y, r, z):
    E.forma([(x - r * .8, y - r * .35), (x - r * .3, y + r * .28), (x - r * .1, y + r * .05), (x + r * .22, y + r * .50), (x + r * .8, y - r * .35)], '#4a6a80', z, .003,
        sombra=.2, tom=0)
    E.forma([(x + r * .02, y + r * .22), (x + r * .22, y + r * .50), (x + r * .44, y + r * .18), (x + r * .22, y + r * .28)], '#ffffff', z + .003, .001, sombra=0)
def _martelo(E, x, y, r, z):
    E.corta([(np.array([[x, y - r * .60], [x, y + r * .2]]), r * .16)], fundo=-.003, escuro=1, cor='#7a4a22')
    E.forma([(x - r * .52, y + r * .12), (x - r * .46, y + r * .52), (x + r * .46, y + r * .52), (x + r * .52, y + r * .12)], '#5a6a74', z, .004, sombra=.3, sr=.002)
def _trevas(E, x, y, r, z):
    E.forma(cv([(x - r * .55, y + r * .05), (x, y + r * .42), (x + r * .55, y + r * .05), (x, y - r * .30)]), '#12303a', z, .002, sombra=0)
    E.forma(bola(x, y + r * .05, r * .24, n=18), '#a8f0e0', z + .002, .002, sombra=0, tom=0)
    E.forma(bola(x, y + r * .05, r * .09, n=12), '#0a1a20', z + .004, .001, sombra=0)
def _casa(E, x, y, r, z):
    E.forma(cv([(x - r * .85, y - r * .40), (x, y - r * .22), (x + r * .85, y - r * .40), (x + r * .5, y - r * .80), (x - r * .5, y - r * .80)]), '#4d6b3a', z, .003,
        sombra=.2, tom=0)
    casa_miuda(E, x, y - r * .36, r * 1.15, '#4a2c1a', z + .003, '#ffdf7a')
    E.forma(bola(x + r * .42, y + r * .50, r * .13, n=16), '#fff6d0', z, .002, sombra=0, tom=0)


def cervo(E, M, x, y, k):
    """A stag that lifts its head to the leaves, k tall to its back; its feet at (x, y)."""
    p = lambda P: M.p(np.asarray(P, float) * k + [x, y])
    c = lambda P: M.p(cv(np.asarray(P, float) * k + [x, y]))
    f = lambda P, w: mo.fita(M.p(ab(np.asarray(P, float) * k + [x, y], 8)), np.asarray(w) * k)
    C, CE, CC = '#b9713a', '#6e3c1e', '#e2a566'
    for P in ([(-.42, .75), (-.36, .45), (-.52, .28), (-.46, .02)], [(.30, .72), (.36, .40), (.34, .02)]):
        E.forma(f(P, [.26, .13, .075, .07]), CE, .034, .005, sombra=.4, sr=.005)
    for P in ([(-.36, .78), (-.22, .46), (-.36, .26), (-.28, .0)], [(.36, .74), (.52, .50), (.44, .28), (.54, .26)]):
        E.forma(f(P, [.34, .15, .080, .07]), (C, CE, p([(0, .8)])[0], p([(0, .1)])[0]), .038, .007, sombra=.5, sr=.005)
    m = E.forma(c([(-.56, .92), (-.40, 1.02), (.05, .98), (.30, 1.06), (.46, 1.36), (.60, 1.62), (.76, 1.60), (.74, 1.36), (.66, 1.02), (.52, .74), (.20, .62),
        (-.20, .62), (-.52, .66)]), (CC, CE, p([(0, 1.1)])[0], p([(0, .55)])[0]), .040, .012, sombra=.6, sr=.007)
    [E.mancha(M.p(bola(x + a * k, y + b * k, .030 * k, n=10)), '#f4dfb0', .8, 0, m)
        for a, b in ((-.40, .92), (-.26, .95), (-.10, .92), (-.32, .82), (-.16, .83), (.02, .84), (.08, .94))]
    a = p([(-.30, .82)])[0]; E.corta([(mo.espiral(*a, .15 * k, .03 * k, M.a(.6), 1.4 * M.b(1)), .020 * k)], fundo=.0016, escuro=.6, cor='#4a2410', dentro=m)
    for g in ([(.64, 1.66), (.52, 1.96), (.64, 2.24), (.56, 2.42)], [(.58, 1.90), (.40, 1.98), (.34, 2.14)], [(.60, 2.12), (.76, 2.22), (.80, 2.38)],
        [(.72, 1.66), (.88, 1.92), (1.06, 1.98), (1.08, 2.18)], [(.90, 1.93), (.90, 2.10), (.98, 2.24)]):
        E.forma(f(g, [.075, .06, .045, .015]), '#ecd9a8', .050, .004, sombra=.5, sr=.004)
    E.forma(f([(.58, 1.58), (.44, 1.66), (.34, 1.62)], [.12, .11, .02]), CE, .050, .003, sombra=.4, sr=.003)
    E.forma(c([(.52, 1.54), (.62, 1.72), (.80, 1.72), (.98, 1.62), (1.10, 1.56), (1.08, 1.46), (.94, 1.44), (.76, 1.40), (.60, 1.40)]),
        (CC, C, p([(.8, 1.7)])[0], p([(.8, 1.4)])[0]), .050, .007, sombra=.5, sr=.004)
    E.forma(bola(*p([(.78, 1.60)])[0], .034 * k, n=14), '#0e0a08', .058, .002, sombra=0, asp=.3)
    E.forma(bola(*p([(1.07, 1.53)])[0], .035 * k, n=12), '#1a120e', .057, .002, sombra=0)


def aguia(E, x, y, k):
    """An eagle with its wings open, seen from the front, its head turned."""
    A, A2, A3 = ['#7a5230', '#8f6438'], ['#5a3a20', '#6a4526'], ['#c99a52', '#b5843f']
    for M in (Lado(), Lado(x)):
        br = ab(np.array([(-.10, .20), (-.45, .42), (-.80, .34)]) * k + [x, y], 8)
        fila_de_penas(E, M, ao_longo(br, 10), [-1.45, -2.0, -2.75], [.46 * k, .60 * k, .62 * k], .115 * k, A2, .040, .003, ponta='#2c1a0e', barbas=0, volta_=True)
        fila_de_penas(E, M, ao_longo(br, 9), [-1.45, -2.0, -2.7], .30 * k, .11 * k, A, .044, .003, barbas=0, volta_=True)
        fila_de_penas(E, M, ao_longo(br, 8), [-1.45, -2.0, -2.7], .15 * k, .11 * k, A3, .047, .003, barbas=0, volta_=True)
    fila_de_penas(E, Lado(), [(x + (i - 2) * .05 * k, y - .22 * k) for i in range(5)], [-1.95, -1.2], .36 * k, .12 * k, A2, .040, ponta='#2c1a0e', barbas=0)
    o = E.forma(cv(np.array([(0, .42), (.15, .28), (.17, .02), (.09, -.26), (0, -.32), (-.09, -.26), (-.17, .02), (-.15, .28)]) * k + [x, y]), '#7a5230', .046, .010,
        sombra=.6, sr=.006)
    E.escamas(o, np.array([(0, -.3), (0, .4)]) * k + [x, y], [.17 * k, .17 * k], .085 * k, '#3a2210', claro='#d9b070')
    E.forma(cv(np.array([(-.13, .34), (-.12, .54), (.02, .63), (.14, .54), (.13, .36), (.0, .30)]) * k + [x, y]), '#f0e6cc', .056, .008, sombra=.5, sr=.005)
    E.forma(cv(np.array([(.10, .55), (.24, .52), (.30, .38), (.22, .42), (.11, .42)]) * k + [x, y]), '#e8a62e', .060, .005, sombra=.5, sr=.003)
    E.forma(bola(x + .055 * k, y + .50 * k, .028 * k, n=14), '#120c08', .065, .001, sombra=0)


def yggdrasil():
    """The ash of the world: six stems twisted into one, going off above in boughs and below in roots, nine small lit worlds held in their curls. Moss green rules."""
    E = Talho(71)
    E.tabuas('#3a3a22', 6, True, tinta_='#2f4a2c', k=.94, z=.0007)
    E.escurece(.40, .52, .54, .8, 1.3, cor='#0a160c')
    E.halo(.40, .58, .30, '#8fae52', .55)
    raios(E, .40, .60, 40, .05, .9, .016, ('#c9d47a', '#17301a'), .22, .0010)
    F_, LIM = ['#5a8232', '#7a9c3e', '#416a2a', '#93ab48'], '#d6de8c'
    tr = lambda i, a0: [(.40 + .050 * sin(a0 + i * 2 * pi / 6 + (y - .22) * 13), y) for y in np.linspace(.24, .50, 8)]
    ramos = [([(.02, .03), (.10, .035), (.185, .075), (.175, .150), (.095, .155), (.075, .105), (.13, .06), (.24, .10), (.33, .19)], [(.30, .555), (.19, .520), (.080, .530), (.045, .600), (.095, .665), (.160, .640), (.165, .590)]),
             ([(.235, .015), (.27, .06), (.34, .15)], [(.35, .60), (.255, .640), (.185, .700), (.205, .790), (.285, .810), (.325, .755), (.300, .705)]),
             ([(.335, -.02), (.35, .06), (.375, .16)], [(.36, .640), (.345, .720), (.385, .790), (.36, .86)]),
             ([(.465, -.02), (.45, .06), (.425, .16)], [(.44, .640), (.455, .720), (.415, .790), (.44, .86)]),
             ([(.565, .015), (.53, .06), (.46, .15)], [(.45, .60), (.545, .640), (.615, .700), (.595, .790), (.515, .810), (.475, .755), (.500, .705)]),
             ([(.78, .03), (.70, .035), (.615, .075), (.625, .150), (.705, .155), (.725, .105), (.67, .06), (.56, .10), (.47, .19)], [(.50, .555), (.61, .520), (.720, .530), (.755, .600), (.705, .665), (.640, .640), (.635, .590)])]
    fios = [('g%d' % i, a + tr([0, 1, 2, 3, 4, 5][i], 2.6) + b, [.010, .020, .028, .034, .046, .050, .050, .046, .034, .024, .018, .012])
        for i, (a, b) in enumerate(ramos)]
    pend = [('h0', [(.300, .560), (.262, .520), (.255, .485)], [.016, .012, .010]), ('h1', [(.500, .560), (.538, .520), (.545, .485)], [.016, .012, .010])]
    # leaves behind, the wood, leaves before
    def folhas(n, z, seed):
        r = np.random.default_rng(seed)
        for a, b in ramos:
            P = ab([(.40, .56)] + b, 12); T = np.gradient(P, axis=0)
            for j in r.integers(10, len(P) - 1, n):
                t = atan2(T[j, 1], T[j, 0])
                sd = r.choice((-1, 1))
                x, y = P[j]
                E.pena(x, y, t + sd * r.uniform(.6, 1.2), r.uniform(.046, .070), r.uniform(.019, .025), F_[int(r.integers(4))], -sd * .5, z, .004, None, 4, LIM, .6, .10,
                    .52, .30)
    folhas(34, .006, 3)
    T = E.trama([(n, P, w, '#a0906c') for n, P, w in fios] + [(n, P, w, '#a89a76') for n, P, w in pend], .012, .012, .012, .7)
    F = E.F
    q = (.5 + .5 * np.sin(T.t * 7.5 + T.s * 3)) ** 5 * T.m('g') * (T.larg() > .007)
    F.z -= q * .0018
    F.c *= (1 - q * .60)[..., None]
    folhas(18, .024, 9)
    # the nine worlds
    N = [(.110, .598, .040, '#fff0a8', '#c98a24', _sol), (.690, .598, .040, '#f0fbff', '#4f9ac0', _gelo), (.255, .752, .040, '#e9ffc0', '#5f9a34', _folha),
        (.545, .752, .040, '#eceaff', '#5a5ea8', _lua), (.128, .108, .036, '#ffd27a', '#a8331a', _fogo), (.672, .108, .036, '#7fd8c8', '#16404a', _trevas),
        (.255, .448, .037, '#e8f2f6', '#6f94a8', _monte), (.545, .448, .037, '#ffe6b0', '#a86a34', _martelo), (.40, .600, .064, '#ffe9a0', '#d08a2c', _casa)]
    for x, y, r_, a, b, f in N: E.halo(x, y, r_ * 1.9, a, .55); ninho(E, x, y, r_, a, b, f, OURO_ if f is _casa else PRATA)
    cervo(E, Lado(), .168, .163, .112); aguia(E, .40, .800, .135)
    serpente(E, [(.80, .33), (.72, .345), (.655, .300), (.690, .240), (.735, .200), (.690, .175), (.610, .205), (.560, .265)],
        [.010, .024, .034, .038, .038, .036, .034, .030], .040, .010, '#a8432c', '#6e2018', '#e2b56a', 1, .014)
    cabeca_serpe(E, .562, .262, 2.55, .115, -1, .45, '#a8432c', '#6e2018', '#e2b56a', .050, alto=.008)
    for x, y, r_, a, b, f in N: E.acende(x, y, .05, r_ * 1.25, a, .55, .12, 2.4)
    return E.fim(.32, quina=.24, lascas=.0)


# ------------------------------ ragnarök ------------------------------
def lingua_de_fogo(E, x, y, g, l, w, b, cores, z, dz=.0016):
    """A flame as a ribbon that curls at its tip, one inside the other, from dark to light."""
    for i, c in enumerate(cores):
        k = 1 - i * .24
        P = mecha(x, y, g, l * k, b, 24)
        d = np.sin(u01(24) * pi * 1.7) * w * .34 * k
        E.forma(mo.fita(lado_de(P, d), [w * .55 * k, w * k, w * .86 * k, w * .52 * k, w * .22 * k, .001], (1, 0)), c, z + dz * i, .005, sombra=.35 if not i else .15,
            sr=.006, tom=.03, borda=.3)


def cabeca_lobo(E, x, y, g, k, s=1, abre=.8, z=.030, pelo=('#25262f', '#2e303b', '#1c1d25', '#383a47'), claro=('#5b5d6b', '#4b4d5a'), olho=('#ffe08a', '#f07a1c')):
    """A wolf's head in profile with its jaws open, k from the hinge to the nose; (x, y): the hinge."""
    U = Eixo(x, y, k, g, s)
    L = Eixo(x, y, k * 1.02, g - s * abre, s)
    E.forma(np.vstack([U.ab([(-.05, .06), (.35, .08), (.62, .05)]), L.ab([(.60, .0), (.3, -.03), (-.05, -.05)])]), ('#14060a', '#7a1c12', U.pt(.1, 0), U.pt(.6, -.2)),
        z - .012, .003, sombra=0)
    for a, h, w in ((.36, .09, .07), (.50, .10, .07), (.78, .22, .09), (.92, .08, .045)):
        E.forma(L(dente((a, -.02), (a, h), w)), ('#f0e4c4', '#b89a64', L.pt(a, h), L.pt(a, 0)), z - .004, .004, sombra=.4, sr=.003)
    E.forma(L.fita([(.1, .05), (.45, .14), (.75, .20), (1.0, .10)], [.10, .13, .11, .02]), '#c03a22', z - .006, .006, sombra=.5, sr=.004)
    m = E.forma(L.cv([(-.10, .05), (.20, -.03), (.52, -.045), (.84, .0), (.99, -.01), (1.02, -.12), (.88, -.20), (.50, -.25), (.10, -.38), (-.22, -.40), (-.26, -.1)]),
        (pelo[0], claro[1], L.pt(.2, -.2), L.pt(1, -.1)), z - .003, .012, sombra=.6, sr=.007)
    E.corta([(L.ab([(.2, -.07), (.55, -.09), (.92, -.055)]), [.005 * k, .022 * k, .008 * k])], fundo=.002, dentro=m)
    for a, h, w in ((.36, .09, .07), (.50, .11, .075), (.79, .26, .10), (.93, .09, .05)):
        E.forma(U(dente((a, .03), (a, -h), w)), ('#f6ebcd', '#b89a64', U.pt(a, -h), U.pt(a, 0)), z, .004, sombra=.5, sr=.003)
    m = E.forma(U.cv([(-.18, -.06), (.10, .005), (.46, .022), (.80, .0), (.95, -.02), (1.05, .10), (1.04, .21), (.94, .262), (.72, .24), (.56, .262), (.42, .33),
        (.22, .40), (.0, .42), (-.24, .38), (-.30, .1)]), (pelo[0], claro[0], U.pt(.3, .2), U.pt(1, .1)), z + .002, .014, sombra=.65, sr=.008)
    E.corta([(U.ab([(.16, .055), (.5, .068), (.92, .050)]), [.005 * k, .022 * k, .008 * k])]
        + [(U.ab([(a, .10), (a + .035, .145), (a + .0, .20)]), [.004 * k, .020 * k, .004 * k]) for a in (.56, .67, .78)], fundo=.0024, escuro=.75, dentro=m)
    E.forma(U.cv([(.94, .24), (.93, .15), (1.02, .085), (1.085, .15), (1.06, .25)]), '#101014', z + .014, .005, sombra=.4, sr=.003)
    ps = sorted([(a + E.rng.normal(0, .012), b + E.rng.normal(0, .012)) for a in np.arange(-.16, .44, .085)
        for b in np.arange(-.02, .42, .075) if hypot((a - .30) / 1.3, b - .20) > .12], key=lambda q: q[0])
    E.mechas([(*U.pt(a, b), g + s * (pi - .45 + .9 * (.40 - b) / .4), k * (.24 - .1 * max(0, a)), k * .062, -.25 * s) for a, b in ps], list(pelo) + [claro[1]], z + .013,
        .004, .00002)
    for d, c in ((-.10, pelo[2]), (0, pelo[1])):
        E.forma(U.cv([(.12 + d, .34), (.16 + d, .46), (.02 + d, .62), (-.16 + d, .74), (-.16 + d, .56), (-.08 + d, .38)]), c, z + .018, .007, sombra=.6, sr=.006)
    E.forma(U.cv([(.05, .42), (.10, .47), (-.02, .59), (-.11, .65), (-.09, .53)]), '#7a2a20', z + .022, .002, sombra=.2)
    E.forma(U.cv([(.15, .16), (.24, .30), (.38, .275), (.49, .16), (.34, .14)]), '#0c0a0e', z + .019, .003, sombra=.3, sr=.003)
    E.forma(U.cv([(.19, .175), (.26, .262), (.36, .245), (.45, .165), (.33, .160)]), (*olho, U.pt(.32, .2), .11 * k), z + .021, .003, sombra=0, tom=0)
    E.forma(bola(*U.pt(.33, .205), .030 * k, n=14), '#120806', z + .025, .001, sombra=0)
    E.forma(U.fita([(.13, .20), (.20, .32), (.33, .34), (.53, .19)], [.03, .06, .055, .01]), claro[0], z + .022, .005, sombra=.5, sr=.003)
    return U


def ragnarok():
    """The twilight of the gods: their hall burns; the wolf from one side, the serpent from the other, the ship of the dead below, all in one plait. Fire rules."""
    E = Talho(81)
    E.tabuas('#4a2216', 6, True, tinta_='#30100f', k=.95, z=.0007)
    E.escurece(.40, .50, .54, .8, 1.3, cor='#0a0304')
    E.halo(.40, .50, .25, '#e0601a', .85)
    E.halo(.40, .48, .18, '#ffcf5a', .8)
    F1, F2, F3 = ('#8a1c10', '#c8401a', '#ee7c22'), ('#b8321a', '#ee7420', '#ffb83c'), ('#d8501c', '#f8a02c', '#ffe48a')
    # the fire behind the hall, ribbon over ribbon
    for x, g, l, w, b in ((.05, 1.75, .66, .13, -.5), (.75, 1.40, .62, .13, .5), (.17, 1.62, .74, .14, .6), (.63, 1.52, .72, .14, -.6), (.30, 1.72, .78, .15, -.5),
        (.50, 1.42, .80, .15, .6)):
        lingua_de_fogo(E, x, .22, g, l, w, b, F1, .003)
    for x, g, l, w, b in ((.11, 1.5, .50, .10, .7), (.69, 1.64, .48, .10, -.7), (.24, 1.75, .56, .10, -.6), (.56, 1.38, .58, .10, .7), (.40, 1.55, .66, .11, .4)):
        lingua_de_fogo(E, x, .24, g, l, w, b, F2, .009)
    for x, y, g, l, w, b in ((.33, .50, 1.75, .30, .075, .9), (.47, .50, 1.40, .32, .075, -.9), (.40, .52, 1.57, .36, .080, .5), (.255, .42, 1.85, .22, .06, -.8),
        (.545, .42, 1.30, .20, .06, .8)):
        lingua_de_fogo(E, x, y, g, l, w, b, F3, .015)
    # the hall: black gable, its shields still on it, fire in door and windows
    M0, X0 = '#1c1210', .40
    E.forma([(.235, .20), (.235, .43), (.40, .600), (.565, .43), (.565, .20)], ('#3a1e14', '#160c0a', (.40, .58), (.40, .22)), .022, .008, .02, sombra=.8, sr=.014)
    for i in range(11): x = .245 + .031 * i; E.corta([(np.array([[x, .20], [x, .43 + .165 * (1 - abs(x - .40) / .165) - .01]]), .0032)], fundo=.0022, escuro=.8)
    porta = [(.362, .20), (.362, .325), (.375, .355), (.40, .368), (.425, .355), (.438, .325), (.438, .20)]
    E.forma(porta, ('#fff0a0', '#f07a1c', (.40, .24), .15), .028, .001, sombra=0, tom=0, borda=0)
    E.corta([(np.array(porta), .010)], fundo=-.003, escuro=1, cor='#4a2412')
    for x, y in ((.300, .365), (.500, .365), (.40, .475)):
        E.forma(cv([(x - .020, y), (x, y + .026), (x + .020, y), (x, y - .026)], 6), ('#fff0a0', '#ee7a1c', (x, y), .026), .028, .001, sombra=0, tom=0, borda=0)
    for i, (x, c) in enumerate(((.270, '#c8402c'), (.325, '#e0a83a'), (.475, '#e0a83a'), (.530, '#c8402c'))):
        E.forma(bola(x, .285, .025, n=26), c, .030, .006, sombra=.6, sr=.004)
        E.corta([(mo.poe([(0, 0), (.022, 0)], x, .285, a + i), .006) for a in np.linspace(0, 2 * pi, 6, endpoint=False)], fundo=.001, escuro=.8, cor='#1c1210')
        E.ouro(bola(x, .285, .007, n=14), .037, .003, PRATA, sombra=.4)
    for s in (1, -1):
        P = np.array([(.40 - s * .055, .655), (.40 - s * .01, .600), (.40 + s * .10, .500), (.40 + s * .195, .395)])
        E.forma(mo.fita(P, [.030, .036, .036, .030]), '#5e3018', .034 + .002 * (s > 0), .007, sombra=.8, sr=.008)
        E.corta([(P, .004)], fundo=.002, escuro=.7)
        cabeca_serpe(E, *P[0], pi / 2 + s * .55, .085, -s, .3, '#7a4220', '#4a2412', '#c98a3a', .040, alto=.006)
        for i in range(4): t = (i + .7) / 4.4; q = P[1] + (P[3] - P[1]) * t; lingua_de_fogo(E, *q, 1.57 + s * .1, .165 - .016 * i, .050, s * .8, F3, .040)
    # the serpent out of the sea at the right, round under all; the wolf's long body from the left: they pass over and under
    sp = [(.055, .115), (.10, .195), (.22, .215), (.36, .160), (.50, .150), (.62, .200), (.715, .295), (.725, .420), (.660, .490), (.600, .455), (.620, .390),
        (.700, .370), (.755, .450), (.745, .570), (.690, .630)]
    lb = [(.02, .60), (.045, .50), (.03, .40), (.08, .30), (.20, .260), (.300, .205), (.330, .130), (.245, .100), (.150, .140), (.115, .235), (.155, .330), (.215, .365)]
    T = E.trama([('s', sp, [.012, .030, .046, .056, .064, .070, .074, .074, .070, .066, .066, .070, .074, .076, .074], '#3f7f72'),
        ('l', lb, [.15, .14, .13, .10, .070, .046, .040, .036, .034, .030, .024, .012], '#2b2d38')], .044, .012, .014, .75)
    F = E.F
    W = T.larg()
    e = .020
    a1, b1 = T.s / e, T.t * W / (e * .60)
    fb = np.floor(b1 + .5)
    x_ = (a1 + (fb % 2) * .5) % 1 - .5
    esc = np.clip(1.25 - np.abs(np.hypot(x_ * e, (b1 - fb) * e * .60) - e * .40) / .0015, 0, 1) * (x_ > -.12) * T.m('s') * (T.t < .30)
    F.z -= esc * .0014
    F.c *= (1 - esc * .60)[..., None]
    v = T.m('s') * (T.t > .34)
    F.c += (lin(hexa('#e0c07a')) - F.c) * (v * .9)[..., None]
    r_ = np.clip(1.3 - np.abs(T.t - .33) * W / .0016, 0, 1) * T.m('s') + np.clip(1.25 - np.abs((T.s / .013) % 1 - .5) * .013 / .0014, 0, 1) * v * .7
    F.z -= r_ * .0014
    F.c *= (1 - np.clip(r_, 0, 1) * .6)[..., None]
    fase = (T.s / .034 + np.abs(T.t) * .9 + np.floor(T.t * 3.2 + .5) * .37) % 1
    pl = T.m('l') * (W > .012)
    F.z += fase * .0026 * pl
    q = np.clip(1.3 - np.abs(fase - .02) * .034 / .0018, 0, 1) * pl
    F.c *= (1 + fase * .55 * pl)[..., None]
    F.c *= (1 - q * .7)[..., None]
    cabeca_lobo(E, .105, .600, .42, .270, 1, .95, .058)
    E.mechas([(x, y, pi + 1.0 + E.rng.normal(0, .15) - (y - .4) * 2, .085, .028, .3)
        for x, y in ((.02, .46), (.055, .47), (.09, .50), (.02, .52), (.05, .54), (.085, .56), (.02, .60), (.05, .62), (.03, .67), (.06, .68))], ['#25262f', '#2e303b',
        '#383a47', '#4b4d5a'], .070, .005)
    cabeca_serpe(E, .700, .640, 2.55, .235, -1, .55, '#4f9482', '#24554e', '#e0c07a', .058, lingua=[(.3, -.12), (.7, -.10), (1.05, -.16), (1.25, -.04)])
    # the sea and the ship of the dead
    ondas(E, .085, -.05, .85, .030, .110, ('#5a2a24', '#28100f'), .050, '#f0a050', True, .3, .3, .008); navio_dos_mortos(E, .400, .060, .52, .062)
    ondas(E, .012, -.05, .85, .036, .135, ('#4a2220', '#1c0b0c'), .080, '#f0a050', True, .7, .3, .010)
    for x, y in ((.22, .84), (.30, .74), (.52, .86), (.60, .72), (.47, .76), (.36, .82), (.15, .70), (.68, .80), (.57, .56), (.24, .52), (.43, .69)):
        E.forma([(x - .0036, y), (x, y + .0055), (x + .0036, y), (x, y - .0055)], '#ffd870', .06, .001, sombra=0, tom=0, borda=0)
    E.acende(.40, .40, .12, .22, '#ff7a24', 1.1, .10, 2.0)
    return E.fim(.32, quina=.24, lascas=.0)


def navio_dos_mortos(E, x, y, w, z):
    """The ship of the dead: a black hull, a torn sail furled, its crew grey, their eyes lit, their shields pale."""
    B = Eixo(x, y, w)
    for i in range(7):
        a = -.30 + .10 * i
        h = .175 + .012 * ((i * 5) % 3)
        E.forma(B.cv([(a - .045, .06), (a - .042, h - .035), (a, h - .015), (a + .042, h - .035), (a + .045, .06)]), '#3a4048', z, .004, sombra=.5, sr=.004)
        E.forma(bola(*B.pt(a, h + .012), .026 * w, .031 * w, n=18), '#a9b0a6', z + .003, .004, sombra=.5, sr=.003)
        E.forma(B.cv([(a - .029, h + .012), (a - .020, h + .042), (a, h + .066), (a + .020, h + .042), (a + .029, h + .012), (a, h + .024)]), '#565e64', z + .006, .003,
            sombra=.4, sr=.002)
        [E.forma(bola(*B.pt(a + d, h + .012), .0050 * w * 1.2, n=8), '#d8fbff', z + .009, .001, sombra=0, tom=0) for d in (-.010, .010)]
    m = E.forma(B.cv([(-.50, .36), (-.49, .22), (-.44, .10), (-.32, .0), (0, -.05), (.32, .0), (.44, .10), (.50, .24), (.52, .38), (.46, .30), (.40, .15), (.28, .085),
        (0, .06), (-.28, .085), (-.39, .15), (-.44, .26)]), ('#2c2220', '#0e0a0a', B.pt(0, .1), B.pt(0, -.05)), z + .008, .008, sombra=.7, sr=.006)
    E.corta([(B.ab([(-.42, .085), (0, -.005), (.42, .085)]), .008 * w), (B.ab([(-.36, .035), (0, -.032), (.36, .035)]), .007 * w)], fundo=.0018, escuro=.8, cor='#000000',
        dentro=m)
    E.corta([(B.ab([(-.40, .13), (-.28, .072), (0, .046), (.28, .072), (.40, .13)]), .010 * w)], fundo=-.001, escuro=.9, cor='#a8662c', dentro=m)
    cabeca_serpe(E, *B.pt(.515, .35), .25, .105, 1, .5, '#4a342a', '#241814', '#a8662c', z + .012, alto=.006)
    for i in range(7):
        c_ = B.pt(-.30 + .10 * i, .060 + .030 * ((i - 3) / 3) ** 2)
        E.forma(bola(*c_, .044 * w, n=22), ('#d8d2ba', '#8f8a78')[i % 2], z + .016, .005, sombra=.6, sr=.004)
        E.forma(bola(*c_, .014 * w, n=12), '#2c2a28', z + .021, .003, sombra=.3, sr=.002)
        E.corta([(mo.poe([(.016 * w, 0), (.040 * w, 0)], *c_, a), .004 * w) for a in np.linspace(.4, 2 * pi + .4, 5, endpoint=False)], fundo=.0012, escuro=.7)


# ------------------------------ the runes ------------------------------
_arco = lambda x, y, r, a, b, n=9: [(x + r * cos(t), y + r * sin(t)) for t in np.linspace(a, b, n)]
SINAIS = (  # the marks: invented for this board, nobody's letters
    [[(0, .42), (0, -.42)], _arco(0, .30, .25, pi, 2 * pi), [(-.17, -.30), (.17, -.30)]],
    [[(-.24, -.02), (0, .40), (.24, -.02), (-.24, -.02)], [(0, -.02), (0, -.42)]],
    [[(0, .42), (-.25, .10), (0, -.12), (.25, .10), (0, .42)], [(0, -.12), (0, -.42)]],
    [[(-.26, .16), (0, .40), (.26, .16)], [(-.26, -.08), (0, .16), (.26, -.08)], [(0, .16), (0, -.42)]],
    [_arco(0, .10, .25, 0, 2 * pi, 17), [(-.40, .10), (.40, .10)], [(0, -.15), (0, -.42)]],
    [[(-.25, .40), (-.25, .04), (.25, .04), (.25, .40)], [(0, .32), (0, -.42)], [(-.15, -.24), (.15, -.24)]],
    [[(-.24, -.42), (-.24, .34), (.24, .34), (.24, -.12), (-.02, -.12), (-.02, .10)]])


def varinha(E, x, y, g, l, w, sinais, z, cor=('#d8b07a', '#a87440'), tinta_='#8a2418', acesa=False, sombra=.6, sr=.010, casca=True):
    """A split twig with its marks cut in it, its bark left at the edges."""
    U = Eixo(x, y, 1, g)
    h = l / 2
    q = U(cv([(-h, -w * .40), (-h * .5, -w * .50), (0, -w * .46), (h * .5, -w * .52), (h, -w * .38), (h * 1.03, 0), (h, w * .42), (h * .5, w * .48), (0, w * .52),
        (-h * .5, w * .46), (-h, w * .40), (-h * 1.03, 0)], 5))
    if casca:
        E.forma(q, '#5e3c22', z, .008, sombra=sombra, sr=sr)
        q = U(cv([(-h * .98, -w * .26), (0, -w * .34), (h * .98, -w * .26), (h, w * .26), (0, w * .36), (-h * .98, w * .28)], 6))
    o = E.forma(q, (cor[0], cor[1], U.pt(0, w * .4), U.pt(0, -w * .4)), z + .005, .005, sombra=.3 if casca else sombra, sr=.003 if casca else sr)
    E.corta([(U.ab([(-h * .9, d * w), (0, d * w + .1 * w * sin(d * 9)), (h * .9, d * w)]), [.0008, .0016, .0008]) for d in (-.18, .02, .2)], fundo=.0006, escuro=.35,
        cor='#6a4020', dentro=o)
    n = len(sinais)
    L = []
    for i, s_ in enumerate(sinais):
        c = (i + .5) / n * l * .84 - l * .42
        k = w * .80
        L += [U(np.array([(b_, a_ * -1) for a_, b_ in S], float) * [k, k] * [1, 1] + [c, 0]) for S in SINAIS[s_]]
    if acesa:
        E.corta([(q_, w * .20) for q_ in L], fundo=.0042, escuro=1, cor='#8a1c08', dentro=o)
        E.corta([(q_, w * .11) for q_ in L], fundo=-.001, escuro=1, cor='#ffb43a', dentro=o)
        E.corta([(q_, w * .045) for q_ in L], fundo=-.0004, escuro=1, cor='#fff4b0', dentro=o)
    else: E.corta([(q_, w * .15) for q_ in L], fundo=.0030, escuro=.95, cor=tinta_, dentro=o)
    return o


def runas():
    """The old hand opens and the twigs fall on the white cloth; one of them lights. White linen rules."""
    E = Talho(91)
    E.tabuas('#5a3a24', 7, False, tinta_='#3a2a22', k=.55, z=.0010)
    E.escurece(.40, .5, .5, .5, 1.4, cor='#120a08')
    LN = '#f2f1ea'
    # the cloth, its folds, its woven border, its fringe
    for i in range(27):
        x = -.01 + .0315 * i
        y = .605 + .018 * sin(x * 9 + 1)
        E.forma(mo.fita(mecha(x, y - .01, pi / 2 + .25 * sin(i * 2.3), .045, .5 * cos(i * 1.7)), [.008, .010, .007, .003]), LN if i % 2 else '#d9ccb0', .003, .003,
            sombra=.5, sr=.004)
    topo = [(x, .605 + .018 * sin(x * 9 + 1)) for x in np.linspace(-.05, .85, 40)]
    m = E.forma(np.vstack([topo, [(.85, -.05), (-.05, -.05)]]), (LN, '#5f7090', (.41, .27), .56), .006, .005, .02, sombra=.7, sr=.010)
    for P, w, f in (([(.0, .52), (.12, .36), (.10, .15), (.18, -.02)], .030, 1), ([(.80, .50), (.68, .38), (.70, .20), (.60, -.02)], .032, 1),
        ([(.30, .60), (.26, .50), (.29, .42)], .022, .8), ([(.56, .60), (.60, .49), (.55, .41)], .024, .8),
        ([(-.02, .25), (.10, .20), (.20, .06), (.34, -.02)], .026, .9), ([(.82, .22), (.72, .12), (.52, .06), (.44, -.02)], .026, .9)):
        L = ab(P, 14)
        r_ = E.masc(mo.fita(L, [w * .2, w, w, w * .3]))
        g = nd.gaussian_filter(r_[1], .007 * E.p)
        E.F.z[r_[0]] += g * .010 * f
        r_ = E.masc(mo.fita(lado_de(L, w * .75), [w * .2, w * .9, w * .9, w * .2]))
        g = E._corta(r_[0], nd.gaussian_filter(r_[1], .006 * E.p), m)
        E.F.c[r_[0]] *= (1 - g * np.array([.42, .46, .50])[None, None][0, 0].mean() * f)[..., None]
    for d, w, c in ((.036, .034, '#a8301e'), (.036, .003, '#f0d9a0')): E.corta([(lado_de(topo[::-1], d), w)], fundo=-.0006, escuro=.96, cor=c, dentro=m)
    pz = ao_longo(lado_de(topo[::-1], .036), 24)
    E.corta([(np.array(cv([(x - .012, y), (x, y + .011), (x + .012, y), (x, y - .011)], 1)), .0036) for x, y in pz], fundo=-.0008, escuro=.95, cor='#f0d9a0', dentro=m)
    E.corta([(lado_de(topo[::-1], d), .004) for d in (.066, .074)], fundo=-.0006, escuro=.95, cor='#2c4a6e', dentro=m)
    E.halo(.410, .235, .17, '#ffe7a8', .80, 2.0); raios(E, .410, .235, 26, .10, .30, .012, ('#ffb84a', '#ffd98a'), .55, .0010)
    # those already down
    varinha(E, .150, .225, .62, .26, .058, (3, 0, 4), .014)
    varinha(E, .645, .115, -.40, .27, .058, (1, 5, 2), .014)
    varinha(E, .270, .062, -.10, .27, .056, (4, 1, 6), .014)
    varinha(E, .690, .330, 1.10, .23, .054, (2, 6), .014)
    # the one that lights
    varinha(E, .410, .235, .26, .42, .092, (0, 2, 5, 3), .026, ('#f2cf8e', '#c98c48'), acesa=True, sombra=.75, sr=.016)
    # those in the air: their shade falls far from them
    for x, y, g in ((.250, .430, 1.25), (.420, .405, -.62), (.585, .455, .35)):
        E.mancha(Eixo(x + .035, y - .055, 1, g)(caixa(-.10, -.018, .10, .018)), '#5a4a3a', .38, .010, m)
    varinha(E, .215, .455, 1.30, .23, .052, (5, 4), .044, sr=.014)
    varinha(E, .425, .425, -.55, .23, .052, (6, 1), .046, sr=.014)
    varinha(E, .600, .490, .38, .22, .050, (0, 3), .044, sr=.014)
    mao_velha(E, .405, .720)
    for x, y, g, l in ((.16, .36, .9, .03), (.52, .34, -.8, .03), (.33, .345, .2, .025), (.50, .53, .6, .025), (.34, .52, 1.4, .025)):
        E.corta([(mecha(x, y, g, l, .4), [.001, .003, .001])], fundo=0, escuro=.3, cor='#6a5a48', dentro=m)
    E.acende(.41, .24, .075, .110, '#ffa63a', 1.25, .10, 2.0)
    return E.fim(.22, quina=.16, lascas=.0, po=.24)


def mao_velha(E, x, y):
    """An old woman's hand, open, its back to us, the fingers down: the cords, the big knuckles, two rings, a wide sleeve with its braid."""
    P1, P2, P3 = '#dba684', '#9c6248', '#f0c8a4'
    D = [((-.070, -.045), (-.112, -.108), (-.146, -.160), (-.158, -.212), .036), ((-.028, -.060), (-.052, -.142), (-.062, -.214), (-.050, -.276), .038),
        ((.016, -.060), (.020, -.146), (.036, -.218), (.062, -.272), .037), ((.056, -.045), (.092, -.104), (.128, -.146), (.156, -.180), .033)]
    # the thumb, on the far side
    L = ab(np.array([(-.070, .046), (-.124, .012), (-.176, -.018), (-.204, -.072)]) + [x, y], 10)
    f = E.forma(mo.fita(L, [.062, .050, .046, .046, .038, .024]), (P1, P2, (x - .1, y), (x - .19, y - .09)), .060, .013, sombra=.75, sr=.012)
    t = atan2(*(L[19] - L[17])[::-1])
    E.corta([(mo.poe(ab([(o, -.014), (o + .004, 0), (o, .014)], 5), *L[18], t), [.001, .0030, .001]) for o in (-.007, 0, .007)], fundo=.0014, escuro=.5,
        cor='#5e2e20', dentro=f)
    t = atan2(*(L[-1] - L[-5])[::-1])
    E.forma(mo.poe(cv([(-.024, -.002), (-.008, -.004), (.006, -.002), (.008, .005), (-.004, .012), (-.022, .012)], 4), *L[-1], t), '#f3dcc0', .074, .002,
        sombra=.35, sr=.002)
    for a, b, c, d, w in D:
        L = ab(np.array([a, b, c, d]) + [x, y], 10)
        f = E.forma(mo.fita(L, [w * 1.05, w * 1.12, w * .94, w * 1.06, w * .90, w * .62]), (P1, P2, L[4], L[-1]), .064, .013, sombra=.75, sr=.012)
        for j, k in ((10, 1.), (20, .9)):
            t = atan2(*(L[j + 1] - L[j - 1])[::-1])
            E.forma(mo.poe(bola(0, 0, w * .46, w * .50, n=22), *L[j], t), P3, 0, .0030, jeito='suave', sombra=0, k=.30 * k, borda=0, tom=0, soma=True)
            E.corta([(mo.poe(ab([(o, -w * .32), (o + .004, 0), (o, w * .32)], 5), *L[j], t), [.001, .0030, .001]) for o in (-.007, 0, .007)], fundo=.0014, escuro=.5,
                cor='#5e2e20', dentro=f)
        t = atan2(*(L[-1] - L[-5])[::-1])
        E.forma(mo.poe(cv([(-.024, -w * .24), (-.008, -w * .29), (.006, -w * .20), (.009, 0), (.006, w * .20), (-.008, w * .29), (-.024, w * .24), (-.027, 0)], 4),
            *L[-1], t), '#f3dcc0', .078, .002, sombra=.35, sr=.002)
    m = E.forma(cv(np.array([(-.052, .190), (-.066, .100), (-.092, .040), (-.092, -.030), (-.062, -.074), (-.026, -.088), (.018, -.086), (.054, -.070), (.076, -.030),
        (.074, .040), (.056, .110), (.050, .190)]) + [x, y]), (P1, P2, (x - .03, y + .02), (x + .07, y + .13)), .068, .014, .05, sombra=.6, sr=.010)
    for a, b, c, d, w in D:
        E.corta([(ab(np.array([(a[0] * .35, .09), (a[0] * .70, .02), (a[0] * .98, a[1] - .008)]) + [x, y]), [.003, .008, .006])], fundo=-.0014, escuro=.22, cor=P3,
            dentro=m)
        kx, ky = x + a[0], y + a[1] - .010
        E.forma(bola(kx, ky, w * .66, w * .62, n=28), P3, 0, .0050, jeito='suave', sombra=0, k=.22, borda=0, tom=0, soma=True)
        E.corta([(ab([(kx - w * .30, ky + o), (kx, ky + o + .004), (kx + w * .30, ky + o)]), [.001, .0024, .001]) for o in (.006, -.002)], fundo=.0010,
            escuro=.38, cor='#6e3a28')
    E.corta([(ab(np.array(q) + [x, y]), [.001, .0045, .003, .001]) for q in ([(-.030, .10), (-.052, .05), (-.050, .0), (-.066, -.03)],
        [(.020, .11), (.004, .05), (.008, .005), (-.006, -.03)], [(.044, .08), (.038, .03), (.044, -.01)])], fundo=-.0014, escuro=.40, cor='#6f7f8c', dentro=m)
    for (a, b, c, d, w), t_ in ((D[1], .16), (D[3], .18)):
        L = ab(np.array([a, b, c, d]) + [x, y], 10)
        j = int(t_ * len(L)) + 1
        t = atan2(*(L[j + 1] - L[j - 1])[::-1])
        E.ouro(mo.poe(cv([(-.007, -w * .62), (.008, -w * .62), (.012, 0), (.008, w * .62), (-.007, w * .62), (-.003, 0)], 5), *L[j], t), .078, .005,
            PRATA if w > .035 else OURO_, sombra=.6, sr=.003)
    # the sleeve
    s = E.forma(cv([(x - .165, y + .26), (x - .125, y + .125), (x - .060, y + .108), (x + .010, y + .104), (x + .070, y + .112), (x + .125, y + .130),
        (x + .160, y + .26)]), ('#4a6a4a', '#24382a', (x - .04, y + .13), (x + .12, y + .2)), .086, .014, .05, sombra=.8, sr=.014)
    b = [(x - .124, y + .138), (x - .060, y + .122), (x + .010, y + .118), (x + .070, y + .126), (x + .124, y + .143)]
    E.corta([(ab(b), .026)], fundo=-.0016, escuro=.96, cor='#b8872e', dentro=s)
    E.corta([(np.array([[px_ - .006, py_ - .010], [px_, py_ + .010], [px_ + .006, py_ - .010]]), .0032) for px_, py_ in ao_longo(ab(b), 17)], fundo=.0014, escuro=.9,
        cor='#6a1c12', dentro=s)
    E.corta([(ab([(x + a, y + .15), (x + a * 1.3, y + .22)]), [.003, .010]) for a in (-.09, -.03, .035, .09)], fundo=.0030, escuro=.5, dentro=s)


# ------------------------------ the great winter ------------------------------
def neve(E, P, z, cor=('#dfe8fb', '#6d7eb8'), alto=.014, omb=.035, sombra=.6, sr=.012, dentro=None, fim_=.60):
    """Snow heaped along a line: rounded, blue in its shade, a few combed ridges the wind left."""
    P = np.asarray(P, float)
    y1 = P[:, 1].max()
    return E.forma(P, (cor[0], cor[1], (0, y1), (0, max(P[:, 1].min() - .02, y1 - fim_))), z, alto, omb, sombra=sombra, sr=sr, tom=.02, borda=.22, asp=.7, dentro=dentro)


def fimbulvetr():
    """The great winter: the hall under snow to its roof, the sun small and white, and in the one crack of the door somebody with a lamp."""
    E = Talho(95)
    E.tabuas('#5a5260', 7, False, tinta_='#545a86', k=.96, z=.0006)
    E.escurece(.58, .74, .60, .75, 1.2, cor='#1e2040')
    r = np.random.default_rng(4)
    sx, sy = .620, .765
    E.halo(sx, sy, .13, '#dfe0ec', .8)
    [E.corta([(np.vstack([q := bola(sx, sy, a, n=60), q[:1]]), .003)], fundo=.0014, escuro=.40, cor='#f4f4fa') for a in (.068, .094)]
    E.forma(bola(sx, sy, .042, n=40), '#ffffff', .004, .006, sombra=.2, tom=0, borda=.05, asp=.5)
    # the wind, in ribbons that pass over and under and end in curls
    v = [('a', [(-.05, .60), (.10, .66), (.25, .62), (.36, .70), (.50, .74), (.66, .66), (.85, .70)], [.004, .030, .034, .030, .024, .016, .004]),
        ('b', [(.85, .56), (.70, .61), (.56, .70), (.42, .66), (.30, .72), (.24, .80), (.32, .845), (.37, .80), (.335, .775)],
        [.026, .034, .036, .030, .026, .022, .016, .010, .004]), ('c', [(-.05, .74), (.14, .72), (.24, .66), (.18, .56), (.08, .56), (.07, .615), (.11, .625)],
        [.026, .032, .030, .024, .018, .012, .004]), ('d', [(.85, .84), (.72, .80), (.70, .70), (.76, .62), (.70, .56), (.655, .58), (.67, .61)],
        [.022, .028, .028, .022, .016, .010, .004])]
    T = E.trama([(n, P, w, c) for (n, P, w), c in zip(v, ('#9fa4c4', '#878db2', '#b4b9d4', '#959bbe'))], .003, .0045, .007, .25)
    [filete(E, T, n, .0020, .45, '#5f6080', .0010, .55) for n in 'abcd']
    # a pine bent under it, at the left; another, far, at the right
    for x, y, h, z in ((.725, .20, .36, .014), (.075, .16, .44, .014)):
        E.forma(mo.fita([(x, y), (x + .006, y + h)], [.022, .006]), '#3a2c2c', z, .004, sombra=.5)
        for i in range(6):
            b = 1 - i / 6.5
            yy = y + h * (.10 + .15 * i)
            w = h * .30 * b
            E.forma(cv([(x, yy + h * .17), (x + w * .5, yy + h * .04), (x + w, yy - h * .05), (x + w * .4, yy - h * .02), (x, yy - h * .035), (x - w * .4, yy - h * .02),
                (x - w, yy - h * .05), (x - w * .5, yy + h * .04)]), '#2e3a42', z + .001 * i, .006, sombra=.6, sr=.006)
            neve(E, cv([(x, yy + h * .19), (x + w * .5, yy + h * .065), (x + w * .98, yy - h * .035), (x + w * .55, yy + h * .005), (x + w * .15, yy + h * .03),
                (x - w * .2, yy + h * .015), (x - w * .6, yy + h * .0), (x - w * .98, yy - h * .035),
                (x - w * .5, yy + h * .065)]), z + .004 + .001 * i, alto=.006, omb=.012, sombra=.5, sr=.004)
    # the hall: its gable of tarred planks
    A = (.400, .600)
    EL, ER = (.120, .235), (.680, .235)
    parede = [(.165, .10), (.165, .27), A, (.635, .27), (.635, .10)]
    m = E.forma(parede, ('#6e4a34', '#3a2620', (.40, .56), (.40, .2)), .018, .006, .02, sombra=.7, sr=.014)
    for i in range(16): x = .175 + .030 * i; E.corta([(np.array([[x, .10], [x, .58 - abs(x - .40) * 1.30]]), .0036)], fundo=.0024, escuro=.75, dentro=m)
    E.forma(caixa(.18, .352, .62, .378), '#54362a', .026, .006, sombra=.6, dentro=m)
    T = E.trama([('p', [(.20 + .4 * t, .365 + .0055 * sin(t * 34)) for t in u01(90)], .0052, '#c98a34'),
        ('q', [(.20 + .4 * t, .365 - .0055 * sin(t * 34)) for t in u01(90)], .0052, '#a83a24')], .032, .003, .003)
    # the door, and the light in its crack: someone looks out
    E.forma([(.318, .08), (.318, .305), (.335, .335), (.40, .350), (.465, .335), (.482, .305), (.482, .08)], '#2a1812', .026, .003, sombra=.6)
    luz = E.forma([(.362, .08), (.362, .318), (.40, .334), (.440, .326), (.440, .08)], ('#fff3b0', '#f08c28', (.402, .215), .12), .028, .001, sombra=0, tom=0, borda=0)
    vulto_com_lampada(E, .402, .118, .185, .030, luz)
    d = E.forma([(.436, .08), (.436, .324), (.462, .316), (.474, .300), (.474, .08)], ('#8a5a38', '#4a2c1e', (.436, .2), (.474, .2)), .036, .006, .006, sombra=.7,
        sr=.008)
    E.forma([(.326, .08), (.326, .300), (.338, .316), (.364, .322), (.364, .08)], ('#7a4e32', '#4a2c1e', (.364, .2), (.326, .2)), .034, .005, .006, sombra=.5)
    [E.ouro(caixa(.440, y, .472, y + .010), .043, .003, '#6f6a66', sombra=.5, sr=.003) for y in (.18, .27)]
    # the snow on the roof, thick, its icicles; the two boards that cross and end in heads
    for s in (1, -1):
        X = lambda q: [(.40 + s * (a - .40), b) for a, b in q]; g = pi / 2 + s * .60
        for t in np.linspace(.06, .97, 15):
            x, y = .40 + s * .275 * t, .560 - .345 * t
            lasca(E, x, y, -pi / 2, .030 + .050 * abs(sin(t * 21)), .0135, ('#ffffff', '#93a3c4'), .034, .005)
        E.forma(mo.fita(X([(.350, .672), (.400, .605), (.540, .425), (.690, .232)]), [.024, .030, .030, .028]), '#8a4e2c', .040 + .003 * (s > 0), .008, sombra=.7,
            sr=.008)
        cabeca_serpe(E, *X([(.356, .664)])[0], pi / 2 + s * .52, .115, -s, .34, '#9a5a30', '#5e3018', '#d8a050', .046, alto=.008)
        neve(E, cv(X([(.405, .600), (.420, .668), (.470, .640), (.530, .570), (.590, .490), (.650, .410), (.705, .330), (.745, .262), (.752, .215), (.715, .205),
            (.672, .250), (.610, .335), (.545, .420), (.480, .505), (.430, .570)])), .048 + .002 * (s > 0), alto=.020, omb=.030, sr=.014)
        E.corta([(ab(X([(.435, .640 - .03 * i), (.53, .545 - .032 * i), (.63, .415 - .030 * i), (.70, .305 - .028 * i)])), [.001, .004, .003, .001]) for i in range(2)],
            fundo=.0016, escuro=.35, cor='#8f98b8')
    neve(E, cv([(.340, .625), (.365, .668), (.400, .682), (.438, .668), (.462, .625), (.430, .606), (.400, .614), (.368, .606)]), .054, alto=.014, omb=.025)
    # the drifts, one before the other; the light lies on them
    for P, z in (([(-.05, .235), (.06, .262), (.16, .235), (.27, .165), (.35, .118), (.42, .105), (.50, .125), (.58, .180), (.68, .240), (.78, .250), (.85, .235)], .056),
        ([(-.05, .150), (.05, .168), (.16, .130), (.28, .070), (.42, .045), (.54, .062), (.66, .125), (.76, .150), (.85, .135)], .064),
        ([(-.05, .060), (.10, .075), (.24, .040), (.38, .005), (.52, .012), (.68, .060), (.85, .075)], .072)):
        L = ab(P, 12)
        o = neve(E, np.vstack([L, [(.85, -.1), (-.05, -.1)]]), z, alto=.014, omb=.05, sr=.016, sombra=.65, fim_=.15)
        E.corta([(np.stack([L[8:-8, 0], L[8:-8, 1] - .022 - .020 * i + .004 * np.sin(L[8:-8, 0] * 30 + i)], 1), [.001, .004, .002, .004, .001]) for i in range(3)],
            fundo=.0018, escuro=.30, cor='#8590b4', dentro=o)
        for a in (.10, .72):
            i = int(len(L) * a)
            E.corta([(mo.espiral(L[i, 0], L[i, 1] - .035, .026, .005, 1.8, 1.4 if a < .5 else -1.4), [.002, .005, .003])], fundo=.0018, escuro=.32, cor='#8590b4',
                dentro=o)
    E.mancha(cv([(.366, .118), (.436, .118), (.500, .030), (.480, -.02), (.330, -.02), (.312, .030)]), '#ffc766', .55, .012)
    for _ in range(80):
        x, y = r.uniform(0, .8), r.uniform(.05, .9); w = r.uniform(.0025, .0062)
        if abs(x - .40) < .07 and .1 < y < .35 or hypot(x - sx, y - sy) < .05: continue
        E.forma(bola(x, y, w, w * .9, n=12), '#ffffff', .075, .003, sombra=.45, sr=.003, tom=0, borda=.1)
    E.acende(.402, .20, .07, .066, '#ff9a34', 1.35, .12, 2.5)
    return E.fim(.22, quina=.16, lascas=.0, po=.26)


def vulto_com_lampada(E, x, y, h, z, dentro=None):
    """Someone wrapped to the ears, a lamp held up, seen through a narrow door; h tall."""
    B = Eixo(x, y, h)
    E.forma(B.cv([(-.20, -.1), (-.21, .35), (-.17, .60), (0, .70), (.17, .60), (.21, .35), (.20, -.1)]), ('#8a3a28', '#4a1c18', B.pt(-.1, .6), B.pt(.2, .1)), z, .005,
        sombra=.5, sr=.004, dentro=dentro)
    E.corta([(B.ab([(a, .60), (a * 1.3, .3), (a * 1.4, 0)]), .012 * h * 2) for a in (-.09, 0, .09)], fundo=.0014, escuro=.5, dentro=dentro)
    E.forma(B.cv([(-.155, .74), (-.12, .95), (0, 1.02), (.12, .95), (.155, .74), (.12, .60), (0, .56), (-.12, .60)]), '#c9a878', z + .004, .006, sombra=.6, sr=.004,
        dentro=dentro)
    E.forma(B.cv([(-.095, .76), (-.07, .88), (0, .91), (.07, .88), (.095, .76), (.06, .66), (0, .63), (-.06, .66)]), '#eab890', z + .009, .004, sombra=.4, sr=.002,
        dentro=dentro)
    [E.forma(bola(*B.pt(s * .036, .775), .013 * h, .017 * h, n=10), '#1a0e0a', z + .013, .001, sombra=0, dentro=dentro) for s in (1, -1)]
    E.corta([(B.ab([(-.028, .69), (0, .682), (.028, .69)]), .008 * h * 1.4)], escuro=.8, cor='#7a3a28', dentro=dentro)
    E.forma(B.cv([(-.13, .36), (-.06, .44), (.06, .43), (.08, .36), (0, .33)]), '#eab890', z + .010, .004, sombra=.5, sr=.003, dentro=dentro)
    E.forma(B.cv([(-.10, .42), (.05, .42), (.03, .35), (-.08, .35)]), '#5a3a24', z + .013, .003, sombra=.4, sr=.002)
    E.forma(B.cv([(-.055, .42), (-.075, .50), (-.025, .62), (.020, .50), (.005, .42)]), '#fff6c0', z + .015, .003, sombra=0, tom=0, borda=0)


import carta
def grava_leve(q, base, _g=carta.grava):
    """The files of one picture, a little coarser if they weigh more than they may (230 KB the three)."""
    for c, r in ((84, 86), (82, 80), (80, 74), (78, 68), (74, 62), (70, 56)):
        b = _g(q, base, c, r)
        if b <= 228 * 1024: break
    return b
carta.grava = grava_leve
FAZ = dict(fenrir=fenrir, jormungandr=jormungandr, corvos=corvos, sleipnir=sleipnir, jotunn=jotunn, draugr=draugr,
           ragnarok=ragnarok, yggdrasil=yggdrasil, runas=runas, fimbulvetr=fimbulvetr)
if __name__ == '__main__': banca('nordico', FAZ)
