# nordico_moldura: the bench of the carved oak — `Entalhe`, a board in which each shape is cut at its own level and painted, the paint rubbed off its
# ridges at the end (nordico_rostos.py and nordico_c.py carve with it) — and, made with it, the frame, the back and the medallion of the Norse tablets.
#   E = Entalhe('#7d2b20', seed=3)                          the sheet of a picture (0.80 × 0.90 m, y UP); w, h, W, H: another
#   E.forma(outline, colour, z=.008, alto=.010, larg=.02)   a shape whose edge stands z over the ground and swells to z + alto, larg metres in from its edge
#   E.risco(line, w, colour, funda=.002)                    a cut line;  E.mancha(outline, colour, alfa, borra)  paint alone, soft if told
#   E.incha(outline, alto, borra)                           a swelling in what is there (a cheek, a muscle; a minus sign hollows it)
#   L = E.em(x, y, k, g, vira)                              a figure's own place, with the same doors;  return E.fim()
#   VENV/bin/python oficina/povos/nordico_moldura.py moldura verso medalha
import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from carta import *
from carta import NOBRE
import nordico_plano as np_
from entrelaco import Trama, liso
from contextlib import contextmanager
C = np_.C
OSSO, TREVA, MEL, FERRO, PRATA = '#e2d3ae', '#1a100b', '#a06c3a', '#4a4b4e', '#cdd0cf'
VERM_, AZUL_, AMAR, MUSGO, NEVE = '#a5382a', '#33587a', '#d3a043', '#55713f', '#dfe4e0'


def mistura(a, b, k): return mix(a, b, k)
def _rgb(c): return lin(hexa(c)).astype(np.float32)


class Entalhe:
    """A board that is carved and painted at once. Everything is done in the window of the shape, so a beard of three hundred locks costs a second."""
    def __init__(self, fundo='#7d2b20', seed=1, w=LARG, h=ALTO, W=PX, H=PY, ss=2, tabuas=(.0,), em_pe=True, alma='#a8743f', veio=1., rel=.0010, asp=.66, pintada=1.):
        if MEIO: W, H = W // 2, H // 2
        self.F = F = Folha(w, h, W / w, ss, False, False, fundo, asp, seed, W=W, H=H)
        self.w, self.h, self.seed, self.rel = w, h, seed, rel
        self.rng = np.random.default_rng(seed)
        self.clip = None
        n, m = (F.nx // ss, F.ny // ss) if em_pe else (F.ny // ss, F.nx // ss); t, fi, no, _ = np_.lenho(n, m, F.px / ss, F.py / ss, seed + 3, .017 * w / .8, (), veio, .75)
        q = [np.repeat(np.repeat(a.T if em_pe else a, ss, 0), ss, 1).astype(np.float32) for a in (t, fi)]; self.t, self.fi = q
        self.alma = (_rgb(alma)[None, None] * (1 - self.t * .52)[..., None] * (1 + self.fi * .14)[..., None]).astype(np.float32)
        self.pig = np.full(F.z.shape, float(pintada), np.float32)
        self.gr = np.ones_like(F.z)
        if not pintada: F.c[:] = self.alma
        for x in tabuas:                                              # (the joints between the planks of the ground)
            if x > 0:
                a = np.array([(x, -.1), (x + .002, h * .4), (x - .001, h * .7), (x + .001, h + .1)]) if em_pe else np.array([(-.1, x), (w * .4, x + .002), (w * .7, x - .001), (w + .1, x)])
                self.risco(ab(a), .0045, '#120b08', .0045)

    # -- the window of a shape
    def _via(self, a, fecha=True): return a if isinstance(a, skia.Path) else mo.via(a, fecha)
    def _jan(self, p, folga=0.):
        b = p.getBounds()
        F = self.F
        x0 = max(0, int((b.left() - folga) * F.px) - 2)
        x1 = min(F.nx, int((b.right() + folga) * F.px) + 3)
        y0 = max(0, F.ny - int((b.bottom() + folga) * F.py) - 3)
        y1 = min(F.ny, F.ny - int((b.top() - folga) * F.py) + 2)
        return None if x1 <= x0 or y1 <= y0 else (slice(y0, y1), slice(x0, x1))

    def _tinta(self, cor):
        q = skia.Paint(AntiAlias=True); sk = lambda c: skia.Color(*(int(round(float(v) * 255)) for v in hexa(c)))
        if isinstance(cor, str): q.setColor(sk(cor)); return q
        a, b, u, v = cor; u = skia.Point(float(u[0]), float(u[1])); s = [sk(a), sk(b)]
        q.setShader(skia.GradientShader.MakeRadial(u, float(v), s) if np.ndim(v) == 0 else skia.GradientShader.MakeLinear([u, skia.Point(float(v[0]), float(v[1]))], s)); return q

    def _pinta(self, p, J, cor=None):
        """The shape in its window: its cover (0…1) and, with a colour, its paint (linear)."""
        F = self.F
        h, w = J[0].stop - J[0].start, J[1].stop - J[1].start
        s = skia.Surface(w, h)
        c = s.getCanvas()
        c.clear(skia.ColorTRANSPARENT)
        c.translate(-J[1].start, F.ny - J[0].start)
        c.scale(F.px, -F.py)
        c.drawPath(p, self._tinta(cor) if cor else skia.Paint(AntiAlias=True, Color=skia.ColorWHITE))
        a = s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType).astype(np.float32) / 255
        m = a[..., 3] if self.clip is None else a[..., 3] * self.clip[J]; return m, (_rgb(cor) if isinstance(cor, str) else lin(a[..., :3]).astype(np.float32) if cor else None)

    # -- what is cut and painted
    def forma(self, a, cor, z=.006, alto=.009, larg=.016, jeito='redondo', sombra=.55, asp=.60, metal=0, linha=.0, tom=None, sobre=False, cai=.006, veia=1.):
        """sombra: the shade it throws on what is under it (cai: how far); veia: how much of the wood's grain shows through (0: iron, ice); linha: a dark line at its edge, so wide; sobre: z is counted from what is already there."""
        p = self._via(a); J = self._jan(p, cai * 3 + .004)
        if J is None: return p
        F = self.F; m, c = self._pinta(p, J, cor); b = m >= .5
        if sombra:
            k = cai * F.px
            q = nd.shift(m, (k * .55, k * .30), order=0) if k > 1 else m
            q = np.clip(borra(q, k * .55, False) * 1.15 + borra(m, .0012 * F.px, False) * .5, 0, 1) * (1 - m) * sombra
            q = q if self.clip is None else q * self.clip[J]
            F.c[J] *= (1 - q)[..., None]
        if not b.any(): return p
        d = np.maximum(nd.distance_transform_edt(np.pad(b, 1))[1:-1, 1:-1] / F.px - .5 / F.px, 0); t = np.clip(d / larg, 0, 1)
        s = dict(redondo=lambda: np.sqrt(np.maximum(1 - (1 - t) ** 2, 0)), chanfro=lambda: t, suave=lambda: t * t * (3 - 2 * t),
                folha=lambda: .35 + .65 * np.sin(t * pi / 2), quilha=lambda: .25 + .75 * t ** .8, reto=lambda: np.clip(t * 6, 0, 1), cova=lambda: 1 - np.sin(t * pi / 2) * .75)[jeito]()
        z0 = (F.z[J] if sobre else 0) + z; F.z[J] = np.where(b, z0 + s * alto, F.z[J])
        if cor is not None:
            tom = self.rng.normal(0, .035) if tom is None else tom
            F.c[J] += (c * (1 + tom) - F.c[J]) * m[..., None]
            F.m[J] = np.where(b, float(metal), F.m[J])
            F.r[J] += (asp - F.r[J]) * m
            self.pig[J] += ((0 if metal else 1) - self.pig[J]) * m
            self.gr[J] += (veia - self.gr[J]) * m
        if linha: q = np.clip(1 - np.abs(d - linha * .6) / (linha * .6), 0, 1) * m; F.c[J] *= (1 - q * .72)[..., None]
        return p

    def ouro(self, a, z=.010, alto=.004, larg=.006, cor=FOLHA_OURO, asp=.32, **k): return self.forma(a, cor, z, alto, larg, metal=1, asp=asp, tom=0, **k)
    def prata(self, a, z=.010, alto=.004, larg=.006, asp=.30, **k): return self.forma(a, PRATA, z, alto, larg, metal=1, asp=asp, tom=0, **k)

    def risco(self, pts, w, cor=TREVA, funda=.0016, alfa=.85, pontas=(1, 1), metal=None):
        """A cut line (or many: a list of lines), as wide as told (a number, or some along it)."""
        varias = pts if isinstance(pts, list) and np.ndim(pts[0]) == 2 else [pts]; p = skia.Path()
        for q in varias: p.addPath(q if isinstance(q, skia.Path) else mo.fita(np.asarray(q, float), w, pontas))
        self.corte(p, cor, funda, alfa, metal)

    def corte(self, p, cor=TREVA, funda=.0016, alfa=.85, metal=None):
        J = self._jan(p, .002)
        if J is None: return
        F = self.F; m, _ = self._pinta(p, J); F.z[J] -= borra(m, .7, False) * funda
        if cor:
            F.c[J] += (_rgb(cor) - F.c[J]) * (m * alfa)[..., None]
            F.m[J] = np.where(m > .5, float(metal or 0), F.m[J])
            F.r[J] += ((.32 if metal else .72) - F.r[J]) * m * alfa
            self.pig[J] = np.where(m > .5, 0 if metal else 1, self.pig[J])

    def fio(self, pts, w, cor=PRATA, alto=.0012, **k):
        """A wire of silver or gold let into the wood."""
        p = mo.fita(np.asarray(pts, float), w); J = self._jan(p, .004)
        if J is None: return
        F = self.F
        m, _ = self._pinta(p, J)
        r = np.clip(borra(m, .0012 * F.px, False) * 2, 0, 1) * (1 - m)
        F.c[J] *= (1 - r * .6)[..., None]
        F.z[J] += m * alto - r * .001
        F.c[J] += (_rgb(cor) - F.c[J]) * m[..., None]
        F.m[J] = np.where(m > .5, 1., F.m[J])
        F.r[J] += (.30 - F.r[J]) * m
        self.pig[J] *= 1 - m

    def mancha(self, a, cor, alfa=1., borra_=0.):
        p = self._via(a); J = self._jan(p, borra_ * 2.5)
        if J is None: return
        F = self.F; m, c = self._pinta(p, J, cor)
        if borra_: m = borra(m, borra_ * F.px, False); c = _rgb(cor if isinstance(cor, str) else cor[0]); m = m if self.clip is None else m * self.clip[J]
        F.c[J] += (c - F.c[J]) * (m * alfa * (F.m[J] < .5))[..., None]

    def incha(self, a, alto, borra_=.01):
        p = self._via(a); J = self._jan(p, borra_ * 2.5)
        if J is None: return
        m, _ = self._pinta(p, J); m = borra(m, borra_ * self.F.px, False); self.F.z[J] += (m if self.clip is None else m * self.clip[J]) * alto

    def luz(self, x, y, r, cor, k=.5, modo='soma', g=0., r2=None):
        """Light painted on what is there: a glow round (x, y)."""
        F = self.F
        r2 = r if r2 is None else r2
        X = (np.arange(F.nx) + .5) / F.px - x
        Y = ((F.ny - np.arange(F.ny) - .5) / F.py - y)[:, None]
        u, v = X * cos(g) + Y * sin(g), -X * sin(g) + Y * cos(g)
        q = np.exp(-((u / r) ** 2 + (v / r2) ** 2)) * k
        q = q if self.clip is None else q * self.clip
        c = _rgb(cor)
        F.c[:] = F.c + c * q[..., None] if modo == 'soma' else F.c + (c - F.c) * np.clip(q, 0, 1)[..., None] if modo == 'cobre' else F.c * (1 - np.clip(q, 0, 1)[..., None] * (1 - c))

    @contextmanager
    def dentro(self, a, folga=0.):
        """What is cut within is held by a shape."""
        antes = self.clip
        J = (slice(0, self.F.ny), slice(0, self.F.nx))
        self.clip = None
        m, _ = self._pinta(self._via(a), J)
        self.clip = m if antes is None else m * antes
        try: yield
        finally: self.clip = antes

    def em(self, x, y, k=1., g=0., vira=False, z=0.): return Lugar_(self, x, y, k, g, vira, z)

    # -- a weave of ribbons (entrelaco.Trama), dressed
    def trama(self, T, estilos, base=.004, alto=.010, sobe=.009, secao=.6, primeiro=1, sombra=.55):
        """Lays a weave: estilos {the beginning of a ribbon's name: dict(cor, jeito='borda'|'escama'|'ripa'|'conta'|'veio'|'pelo', cor2, metal)}."""
        F = self.F
        T.tece(alto, sobe, secao, primeiro)
        d = T.cheio > .5
        cl = np.ones_like(F.z) if self.clip is None else self.clip
        d &= cl > .5
        q = nd.shift(T.cheio, (.0035 * F.px, .002 * F.px), order=0)
        r = np.clip(borra(q, .0035 * F.px, False) * 1.2 + borra(T.cheio, .0012 * F.px, False) * .5, 0, 1) * (1 - T.cheio) * sombra * cl
        F.c *= (1 - r)[..., None]
        F.z = np.where(d, base + T.z, F.z)
        W = T.larg()
        at = np.abs(T.t)
        borda = (1 - at) * W
        fio_ = lambda x, l: np.clip(1.25 - np.abs(x) / (l * .5), 0, 1)
        for n, e in estilos.items():
            m = T.m(n) * cl
            if not m.any(): continue
            c = _rgb(e['cor'])[None, None]
            if e.get('ate'): L_ = max(f['s'][-1] for f in T.fios if f['nome'].startswith(n)); k = np.clip(T.s / L_, 0, 1)[..., None]; c = c + (_rgb(e['ate']) - c) * k
            F.c += (c - F.c) * m[..., None]
            F.m = np.where(m > .5, float(e.get('metal', 0)), F.m)
            F.r += (e.get('asp', .56) - F.r) * m
            self.pig += ((0 if e.get('metal') else 1) - self.pig) * m
            j = e.get('jeito', 'borda')
            lw = e.get('linha', .0026)
            def cort(q, f=.0016, k=.75, cor=TREVA): q = np.clip(q, 0, 1) * m; F.z -= q * f; F.c += (_rgb(cor) - F.c) * (q * k)[..., None]
            if j != 'liso': cort(fio_(borda - W * .20, lw) * (W > .0045))
            if j == 'escama':
                p = e.get('passo', .016)
                a1, b1 = T.s / p, T.t * W / (p * .62)
                f = np.floor(b1 + .5)
                x_ = (a1 + (f % 2) * .5) % 1 - .5
                h_ = np.hypot(x_ * p, (b1 - f) * p * .62)
                dn = borda > W * .24
                F.z += np.clip(x_ + .5, 0, 1) * .0016 * dn * m
                cort(fio_(h_ - p * .40, lw) * (x_ > -.12) * dn, .0012, .62)
                if e.get('cor2'):
                    v = np.clip((T.t * e.get('lado', 1) - .30) * 30, 0, 1) * m * (borda > W * .20)
                    F.c += (_rgb(e['cor2']) - F.c) * v[..., None]
                    cort(fio_(((T.s / (p * .7)) % 1 - .5) * p * .7, lw) * v, .001, .5)
            if j == 'ripa': p = e.get('passo', .014); cort(fio_(((T.s / p + at * .35) % 1 - .5) * p, lw) * (borda > W * .26), .0014, .60)
            if j == 'conta':
                p = e.get('passo', .014)
                q = np.clip(1.3 - np.hypot(((T.s / p) % 1 - .5) * p, T.t * W) / (p * .30), 0, 1) * m
                F.z += q * .0022
                F.c += (_rgb(e.get('cor2', OSSO)) - F.c) * q[..., None]
            if j == 'veio': cort(fio_(T.t * W, lw), .0018, .7)
            if j == 'pelo': p = e.get('passo', .012); cort(fio_(((T.s / p - at * W / p * 1.6) % 1 - .5) * p, lw * .9) * (borda > W * .1), .0012, .55)
        F.c *= (1 - T.junta(.004) * .55 * cl)[..., None]; F.c *= (1 - np.clip(at - .80, 0, 1) * 2.2 * T.cheio * cl)[..., None]; return T

    def fim(self, gasto=.5, po=.42, mao=.0004, raios=(.003, .008, .022, .05), forca=1., cru=False):
        """The grain through the paint, the paint rubbed off the ridges, the dust in the cuts → [colour, relief, AO/roughness/metal, height]."""
        F = self.F
        mt = F.m > .5
        F.c *= np.where(mt, 1, (1 - self.t * .20 * self.gr) * (1 + self.fi * .07 * self.gr))[..., None]
        F.z += (self.t * self.rel + self.fi * self.rel * .35) * (~mt) * self.gr
        n = ruido(F.ny, F.nx, .10 * F.px, F.seed + 77, 4, False, False)
        F.c *= (1 + n * .16)[..., None]
        if gasto:
            f = ruido(F.ny, F.nx, .022 * F.px, F.seed + 78, 3, False, False)
            q = np.clip(F.quinas(.0045) * 1.3 - .25 + n * .5 + f * .5 - self.t * .1, 0, 1) * gasto * self.pig
            q = q + np.clip((n * .7 + f * .9 - .62) * 4, 0, 1) * .16 * gasto * self.pig
            q = np.clip(q, 0, .9)
            F.c += (self.alma * 1.05 - F.c) * q[..., None]
            F.r += q * .06
        if mao: F.mao(mao, .03)
        F.gasta('#5b4a38', po, .26); F.c = np.clip(F.c, 0, .82)
        if cru: return F
        a, nn, o = F.assa(forca=forca, raios=raios); z = F.z.reshape(F.H, F.ss, F.W, F.ss).mean((1, 3)); return [a, nn, o, z]


class Lugar_:
    """A figure's own place: the doors of Entalhe in its own measures (heights stay metres: k scales them too)."""
    def __init__(self, E, x, y, k=1., g=0., vira=False, z=0.): self.E, self.x, self.y, self.k, self.g, self.v, self.z = E, x, y, k, g, vira, z
    def p(self, pts):
        if isinstance(pts, skia.Path):
            m = skia.Matrix()
            s = -1 if self.v else 1
            c, n = cos(self.g), sin(self.g)
            m.setAll(self.k * s * c, -self.k * n, self.x, self.k * s * n, self.k * c, self.y, 0, 0, 1)
            q = skia.Path()
            pts.transform(m, q)
            return q
        return mo.poe(np.asarray(pts, float), self.x, self.y, self.g, self.k, self.v)
    def _c(self, cor):
        if cor is None or isinstance(cor, str): return cor
        a, b, u, v = cor; return (a, b, self.p([u])[0], v * self.k if np.ndim(v) == 0 else self.p([v])[0])
    def _l(self, w): return np.asarray(w, float) * self.k if np.ndim(w) else w * self.k
    def forma(self, a, cor, z=.006, alto=.009, larg=.016, jeito='redondo', sombra=.55, linha=0., cai=.006, **q):
        return self.E.forma(self.p(a), self._c(cor), z + (0 if q.get('sobre') else self.z), alto, larg * self.k, jeito, sombra, linha=linha * self.k, cai=cai * max(self.k, .5), **q)
    def ouro(self, a, z=.010, alto=.004, larg=.006, **q): return self.E.ouro(self.p(a), z + (0 if q.get('sobre') else self.z), alto, larg * self.k, **q)
    def prata(self, a, z=.010, alto=.004, larg=.006, **q): return self.E.prata(self.p(a), z + (0 if q.get('sobre') else self.z), alto, larg * self.k, **q)
    def risco(self, pts, w, cor=TREVA, funda=.0016, alfa=.85, pontas=(1, 1), metal=None):
        v = pts if isinstance(pts, list) and np.ndim(pts[0]) == 2 else [pts]
        self.E.risco([self.p(q) for q in v], self._l(w), cor, funda, alfa, pontas, metal)
    def fio(self, pts, w, cor=PRATA, alto=.0012): self.E.fio(self.p(pts), self._l(w), cor, alto)
    def mancha(self, a, cor, alfa=1., borra_=0.): self.E.mancha(self.p(a), self._c(cor), alfa, borra_ * self.k)
    def incha(self, a, alto, borra_=.01): self.E.incha(self.p(a), alto, borra_ * self.k)
    def luz(self, x, y, r, cor, k=.5, modo='soma', g=0., r2=None): q = self.p([(x, y)])[0]; self.E.luz(q[0], q[1], r * self.k, cor, k, modo, self.g + g, None if r2 is None else r2 * self.k)
    def dentro(self, a): return self.E.dentro(self.p(a))
    def em(self, x, y, k=1., g=0., vira=False, z=0.): q = self.p([(x, y)])[0]; return Lugar_(self.E, q[0], q[1], self.k * k, self.g + (-g if self.v else g), self.v ^ vira, self.z + z)


# ------------------------------ what every hand of this wood needs ------------------------------
def onda_(P, n, amp, fase=0.):
    """A line made to wave across its own way, n times."""
    P = np.asarray(P, float)
    T = np.gradient(P, axis=0)
    T /= np.maximum(np.hypot(*T.T)[:, None], 1e-9)
    s = np.linspace(0, 1, len(P))
    return P + np.stack([-T[:, 1], T[:, 0]], 1) * (np.sin(s * 2 * pi * n + fase) * amp)[:, None]


def mecha(L, pts, larg, cor, z=.010, alto=.007, fios=2, escuro=None, n=10, curva_=True, sombra=.45):
    """A lock of hair, carved: a ribbon that swells and ends in a point, its strands cut along it."""
    P = mo.curva(pts, n) if curva_ else np.asarray(pts, float)
    w = larg if np.ndim(larg) else [larg * .75, larg, larg * .95, larg * .70, larg * .10]
    L.forma(mo.fita(P, w), cor, z, alto, max(w) * .5, 'quilha', sombra, cai=.004)
    T = np.gradient(P, axis=0)
    T /= np.maximum(np.hypot(*T.T)[:, None], 1e-9)
    N = np.stack([-T[:, 1], T[:, 0]], 1)
    W = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(w)), w)
    m = int(len(P) * .90)
    if fios: L.risco([P[1:m] + N[1:m] * (W[1:m] * (.30 if fios == 1 else (j + 1) / (fios + 1) - .5) * .9)[:, None] for j in range(fios)], max(w) * .085, escuro or TREVA, .0014, .62)
    return P


def tranca_(L, pts, larg, cor, z=.014, alto=.008, passo=.62, ponta=None, escuro=None, fim=True):
    """A braid along a line: two rows of leaning locks that overlap, a band at its end, the loose tuft under it."""
    P = liso(pts, .002)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    n = max(3, int(s[-1] / (larg * passo)))
    w = lambda u: larg * (1 - .30 * u)
    if fim:
        q = P[-1]
        d = P[-1] - P[-6]
        g = atan2(d[1], d[0])
        [mecha(L, mo.poe([(0, a * .10), (.5, a * .30), (1.15, a * .16)], *q, g, larg), [larg * .3, larg * .42, larg * .06], cor, z - .002, alto * .8, 1, escuro) for a in (-1, 1, 0)]
    for i in range(n):
        u = (i + .5) / n
        k = np.searchsorted(s, u * s[-1])
        k = min(max(k, 3), len(P) - 4)
        d = P[k + 3] - P[k - 3]
        g = atan2(d[1], d[0])
        sg = 1 if i % 2 else -1
        a = w(u)
        q = mo.poe(cv([(-.62, sg * .42), (-.20, sg * .56), (.35, sg * .34), (.62, -sg * .10), (.55, -sg * .30), (.15, -sg * .20), (-.40, sg * .10)], 5), *P[k], g, a)
        L.forma(q, cor, z, alto, a * .30, 'redondo', .5, cai=.003)
        L.risco([mo.poe(mo.curva([(-.46, sg * (.34 - j * .12)), (0, sg * (.34 - j * .15)), (.45, sg * (.02 - j * .10))], 5), *P[k], g, a) for j in range(2)], a * .05, escuro or TREVA, .0012, .55)
    if fim:
        g = atan2(*(P[-1] - P[-6])[::-1])
        L.forma(mo.poe(caixa(-.16, -.42, .16, .42), *P[-1], g, larg), ponta or AMAR, z + .003, .006, larg * .14, 'redondo')
        L.risco([mo.poe([(x, -.40), (x, .40)], *P[-1], g, larg) for x in (-.05, .06)], larg * .05, TREVA, .001, .7)
    return P


def fera_(L, cor, x=0., y=0., g=0., k=.1, vira=False, boca=1., olho=OSSO, z=.016, alto=.012, dentes=OSSO, dentro=None, lingua=None, orelha=True, pupila=True, linha=TREVA, cor2=None, metal=0):
    """The head of a northern beast in profile (it looks to +x; k its length; vira: its chin upward): the curled lip, the long almond eye, the fangs, the ear."""
    Q = L.em(x, y, k, g)
    s = -1 if vira else 1
    S = lambda p: np.asarray(p, float) * [1, s]
    cu = lambda p, m=8: S(mo.curva(np.asarray(p, float), m))
    b = .10 * (boca - 1)
    f = lambda p, c, a, l=.10, **o: Q.forma(p, c, z, alto * a, l, 'folha', .6, **o)
    sup = np.vstack([S([(-.16, -.02), (-.16, .19)]), cu([(-.10, .205), (.10, .275), (.30, .295), (.44, .215), (.60, .150), (.78, .150), (.92, .215), (.97, .330),
            (.90, .420), (.79, .395), (.775, .320), (.835, .295)]), cu([(.86, .33), (.89, .36), (.935, .345), (.925, .27), (.985, .30), (1.06, .22), (1.05, .09),
            (.95, .02), (.80, .015), (.62, .005), (.46, -.045), (.36, -.10)]), S([(.10, -.16)])])
    inf = np.vstack([S([(-.16, .02), (-.16, -.19)]), cu([(-.05, -.205), (.10, -.27 - b), (.30, -.335 - b), (.52, -.345 - b), (.74, -.330 - b), (.92, -.345 - b),
            (1.0, -.43 - b), (.93, -.50 - b), (.86, -.455 - b)]), cu([(.90, -.44 - b), (.93, -.40 - b), (.86, -.375 - b)]),
            cu([(1.06, -.40 - b), (1.05, -.27 - b), (.95, -.225 - b), (.78, -.215 - b), (.60, -.205 - b), (.46, -.155 - b * .6), (.36, -.10)]), S([(.10, -.02)])])
    if dentro: Q.forma(S([(.30, -.10), (.46, -.02), (.92, .04), (.92, -.24 - b), (.46, -.18 - b)]), dentro, z * .4, .001, .02, sombra=0)
    if lingua: Q.forma(mo.fita(cu(lingua), [.07, .06, .035, .008]), VERM_, z * .7, alto * .5, .03)
    if orelha: f(cu([(.10, .20), (.02, .34), (-.16, .44), (-.36, .43), (-.25, .36), (-.17, .27), (-.10, .16)], 6), cor2 or cor, .8, metal=metal)
    for p, a in ([(.94, .03), (.905, -.03), (.86, -.13), (.875, -.03), (.85, .02)], .6), ([(.70, .012), (.675, -.03), (.64, -.10), (.64, -.02), (.62, .01)],
            .5), ([(.86, -.22 - b), (.82, -.17 - b), (.80, -.10 - b), (.785, -.17 - b), (.76, -.21 - b)], .55):
        f(cu(p, 5), dentes, a, .03)
    f(inf, cor, .9, metal=metal)
    f(sup, cor, 1., metal=metal)
    Q.forma(cu([(.235, .155), (.33, .225), (.45, .170), (.60, .070), (.46, .062), (.32, .075)], 6), olho, .0005, alto * .3, .03, sobre=True, sombra=0)
    if pupila: Q.mancha(bola(.385, s * .135, .046), TREVA)
    ris = lambda p, w: Q.risco(cu(p), w, linha, .0018, .85)
    ris([(.61, .066), (.46, .180), (.33, .238), (.225, .158), (.32, .064), (.47, .050), (.61, .066)], .020)
    ris([(.12, .13), (.20, .245), (.36, .272), (.50, .175)], .018)
    ris([(.62, .085), (.78, .070), (.94, .100), (.985, .17)], .018)
    ris([(.02, -.05), (.12, .04), (.10, .15)], .020)
    ris([(.40, -.235 - b), (.62, -.275 - b), (.88, -.275 - b)], .016)
    if orelha: ris([(-.02, .24), (-.12, .34), (-.24, .395)], .018)
    Q.contorno = une(*[Q.p(q) for q in (sup, inf)]); return Q


def voluta_(L, x, y, r, cor, a0=0., voltas=1.6, z=.016, alto=.007, miolo=None, metal=0):
    """The spiral boss of a hip or a shoulder."""
    L.forma(bola(x, y, r), cor, z, alto, r * .9); L.risco(mo.espiral(x, y, r * .84, r * .16, a0, voltas), [r * .08, r * .13, r * .16], TREVA, .0022)
    if miolo: L.forma(bola(x, y, r * .17), miolo, .001, .003, r * .15, sobre=True, sombra=.2, metal=metal)


def prego_(L, x, y, r, cor=FERRO, z=.012, metal=0, alto=None): L.forma(bola(x, y, r), cor, z, alto or r * .55, r, 'redondo', .7, asp=.38, metal=metal, cai=.004, veia=0)


# ------------------------------ the frame ------------------------------
JAN = (.080, .366, .920, 1.324)                                       # (the opening: a breath smaller than JANELA, so the beasts have their width)
METAL = '#cbb588'                                                     # (the metal the game colours by the rarity: a pale one, that takes any)


def _janela():
    """The opening: round shoulders above; below, a bite out of each corner where the heads of the beasts lie."""
    x0, y0, x1, y1 = JAN
    r = .040
    a = np.linspace(0, pi / 2, 10)
    esq = [(x0 + r - r * cos(t), y1 - r + r * sin(t)) for t in a]
    pe = [(x0 + .118, y0), (x0 + .116, y0 + .012), (x0 + .104, y0 + .030), (x0 + .080, y0 + .050), (x0 + .046, y0 + .076), (x0 + .016, y0 + .104), (x0, y0 + .140)]
    E_ = pe + esq
    return E_ + [(1 - x, y) for x, y in E_[::-1]]


def moldura():
    E = Entalhe('#2a1a11', 41, 1.0, 1.4, 800, 1120, alma='#5b3a22', pintada=0., rel=.0012)
    jan = _janela()
    F = E.F
    Jp = mo.via(jan, True)
    # the field under the beasts: cut down, black with old tar, a little madder left in it
    campo = une(caixa(.010, .375, .074, 1.392), caixa(.926, .375, .990, 1.392), caixa(.010, 1.336, .990, 1.392)); E.forma(campo, '#5a1c13', -.006, .0005, .004, sombra=0); fora = np.array(jan)
    # the beasts: a thick body and a thin one down each side, their tails meeting over the window
    T = Trama(F)
    n = 13
    ys = np.linspace(.440, 1.364, 90)
    quina = lambda q: q
    for s in (0, 1):
        M_ = lambda P: np.stack([1 - P[:, 0], P[:, 1]], 1) if s else P
        for j, (nome, w, amp) in enumerate((('gordo', .0275, .0150), ('fino', .0165, .0205))):
            f = (ys - .440) / (1.364 - .440)
            lado = np.stack([.042 + (1 if j == 0 else -1) * amp * np.cos(f * pi * n + (0 if j == 0 else 0)), ys], 1)
            xs = np.linspace(.050, .452, 40)
            g = (xs - .05) / .402
            topo = np.stack([xs, 1.364 + (1 if j == 0 else -1) * (-1) ** n * .0135 * np.cos(g * pi * 6)], 1)[4:]
            fim_ = np.array([(.474, 1.352 + .024 * j), (.488, 1.364)]) if s == j else np.array([(.468, 1.352 + .024 * j), (.484, 1.364)])
            P = np.vstack([lado, topo, fim_]); T.fio(f'{nome}{s}', M_(P), [w * .9, w, w, w, w, w * .95, w * .85, w * .72, w * .60, w * .45])
    E.trama(T, dict(gordo=dict(cor='#b9813f', ate='#96652f', jeito='escama', passo=.0135, linha=.0021),
            fino=dict(cor='#5f8390', ate='#4a6a7c', jeito='veio', linha=.0022)), base=-.002, alto=.011, sobe=.010)
    E.forma(bola(.5, 1.364, .029, n=40), '#46474a', .006, .004, .006, sombra=.8, asp=.45, veia=0); voluta_(E, .5, 1.364, .023, '#b9813f', .8, 1.7, .009, .006, METAL, 1)
    # the inner fillet of metal all round the opening, between two dark grooves; the outer edge of the board
    q = skia.Paint(Style=skia.Paint.kStroke_Style, StrokeJoin=skia.Paint.kRound_Join); trac = lambda p, w: (q.setStrokeWidth(w), q.getFillPath(p, (o := skia.Path())), o)[2]
    E.forma(skia.Op(trac(Jp, .038), Jp, skia.PathOp.kDifference_PathOp), '#4a2d1a', .004, .003, .004, sombra=.5)
    E.forma(skia.Op(trac(Jp, .021), Jp, skia.PathOp.kDifference_PathOp), METAL, .007, .005, .0055, metal=1, asp=.34, tom=0, sombra=.6, cai=.003)
    for x0, y0, x1, y1 in ((0, 0, 1, .012), (0, 1.388, 1, 1.4), (0, 0, .010, 1.4), (.990, 0, 1, 1.4)):
        E.forma(caixa(x0 - .01 * (x0 == 0), y0 - .01 * (y0 == 0), x1 + .01 * (x1 == 1), y1 + .01 * (y1 == 1.4)), '#5d3a22', .004, .005, .008, sombra=.5)
    # beside the plates: a twisted cord; the two plates, calm
    for s in (0, 1):
        x = .033 if not s else .967; E.forma(caixa(x - .022, .060, x + .022, .420), '#2a120c', -.003, .001, .003, sombra=0)
        for i in range(17):
            yy = .072 + i * .0205
            E.forma(cv([(x - .018, yy - .004), (x - .008, yy + .013), (x + .012, yy + .021), (x + .019, yy + .014), (x + .008, yy - .002), (x - .012, yy - .010)],
                    5), '#8f6136' if i % 3 else '#94382a', .002, .007, .009, cai=.003)
    E.forma(caixa(.052, .054, .948, .356), '#3c2416', .002, .004, .006, sombra=.6)
    placa = lambda y0, y1, cor, z: E.forma(mo_rr(.066, y0, .934, y1, .014), cor, z, .0030, .007, asp=.70, sombra=.75, tom=0, cai=.004)
    placa(.234, .340, '#c29f68', .006)
    placa(.070, .206, '#33130e', .001)
    calma = [(slice(*(int((1.4 - v) / 1.4 * F.ny) for v in (b, a))), slice(int(.066 * F.nx), int(.934 * F.nx))) for a, b in ((.234, .340), (.070, .206))]
    [E.t.__setitem__(J, E.t[J] * .35) for J in calma]
    [E.pig.__setitem__(J, 0) for J in calma]
    [E.corte(trac(mo_rr(.066 + d, .234 + d, .934 - d, .340 - d, .014 - d), w), c, f, k) for d, w, c, f, k in ((.0065, .0026, '#4a2a12', .0016, .85), (.0105, .0012, '#f0d8a4', -.0004, .7))]     # (its carved edge)
    q.setStrokeWidth(.0035)
    E.corte(trac(mo_rr(.076, .080, .924, .196, .009), .0030), '#9a6c3a', .0006, .55)
    # the iron at the corners, and its nails
    cinta = lambda *a: cinta_(E, *a)
    cinta(.004, 1.396, 1, -1)
    cinta(.996, 1.396, -1, -1)
    cinta(.004, .004, 1, 1, .150, .130)
    cinta(.996, .004, -1, 1, .150, .130)
    # the foot: a slip of interlace either side of the setting of the gem
    for s in (0, 1):
        for j in (0, 1):
            t = np.linspace(0, 1, 40)
            P = np.stack([.165 + t * .270, .031 + (1 if j else -1) * .0095 * np.sin(t * pi * 6)], 1)
            P[:, 0] = 1 - P[:, 0] if s else P[:, 0]
            (T := Trama(F)) if j == 0 else None
            T.fio('ab'[j], P, [.004, .010, .010, .010, .010, .004])
        E.trama(T, dict(a=dict(cor='#a8743c', jeito='veio', linha=.0018), b=dict(cor='#94382a', jeito='veio', linha=.0018)), base=.001, alto=.006, sobe=.005)
    x, y, r = PEDRA_RARA
    E.forma(bola(x, y, r * 1.42, n=48), '#3a3b3e', .006, .004, .006, sombra=.8, asp=.45, veia=0)
    E.forma(bola(x, y, r * 1.18, n=48), METAL, .010, .005, .006, metal=1, asp=.32, tom=0, sombra=.6, cai=.002)
    E.forma(bola(x, y, r * .86, n=48), '#140c0a', .004, -.002, .010, 'redondo', 0, asp=.5)
    for i in range(4): a = pi / 4 + i * pi / 2; E.forma(bola(x + cos(a) * r * 1.02, y + sin(a) * r * 1.02, .0052, n=16), METAL, .013, .004, .005, metal=1, asp=.32, tom=0, sombra=.5, cai=.002)
    # the heads: out of the side, down on the plate of the name, which they hold in their teeth
    bocas = skia.Path()
    for s in (0, 1):
        L = E.em(1 if s else 0, 0, 1, 0, bool(s)); L.forma(mo.fita(ab([(.057, .505), (.046, .480), (.052, .452), (.078, .428)], 8), [.024, .034, .046, .056]), '#a8743c', .004, .012, .020, sombra=.7)
        Q = fera_(L, '#c08a44', .076, .414, -.62, .128, False, 1.15, olho=METAL, z=.014, alto=.013, dentro='#5e1c14', cor2='#9c6a34')
        bocas = une(bocas, Q.contorno)
        L.risco([ab([(.040 + i * .006, .492 - i * .017), (.052 + i * .007, .487 - i * .017), (.064 + i * .007, .492 - i * .015)], 5) for i in range(4)], .0024)
    J0 = Jp; Jp = skia.Op(Jp, bocas, skia.PathOp.kDifference_PathOp); q_ = E.fim(.55, .55)
    # what glows: the grooves round the opening, the eyes, the nails, the setting, the cuts of the thin beast
    olhos = [mo.poe(cv([(.235, .155), (.33, .225), (.45, .170), (.60, .070), (.46, .062), (.32, .075)], 6), .076, .414, -.62, .128)]
    olhos.append(np.array(olhos[0]) * [-1, 1] + [1, 0])
    ar = [skia.Op(trac(J0, .040), trac(J0, .021), skia.PathOp.kDifference_PathOp)] + olhos + [skia.Op(mo.via(bola(x, y, r * 1.18, n=40), True),
            mo.via(bola(x, y, r * .8, n=40), True), skia.PathOp.kDifference_PathOp)]
    ar[0] = skia.Op(ar[0], J0, skia.PathOp.kDifference_PathOp); ar += [mo.fita(f['P'][::6], .0055) for f in T_FINOS(T0=None, ys=ys, n=n)]
    ar += [skia.Op(trac(mo_rr(.066, a, .934, b, .014), .010), mo_rr(.066, a, .934, b, .014), skia.PathOp.kDifference_PathOp) for a, b in ((.234, .340), (.070, .206))]
    print(grava_moldura(q_, 'nordico', Jp, ar)); print('metal: %.1f %% da moldura' % (100 * (q_[2][..., 2] > .5).mean() / (1 - .84 * .958 / 1.4)))


def cinta_(E, x, y, sx, sy, a=.150, b=.135, l=.056):
    """An iron strap round a corner, with its three round nails."""
    P = lambda p: np.array([(x + sx * u, y + sy * v) for u, v in p])
    f = [(0, 0), (a - .02, 0), (a, l * .5), (a - .02, l), (l + .014, l), (l, l + .014), (l, b - .02), (l * .5, b), (0, b - .02)]
    E.forma(P(f), '#46474a', .008, .004, .004, 'chanfro', .7, asp=.46, cai=.005, veia=0)
    bordas = [P([(.010, l - .009), (a - .024, l - .009)]), P([(.010, .009), (a - .024, .009)]), P([(l - .009, l + .010), (l - .009, b - .025)]), P([(.009, l), (.009, b - .025)])]
    E.risco(bordas, .0022, '#17171a', .0012, .8)
    for u, v in ((l * .5, l * .5), (a - .034, l * .5), (l * .5, b - .034)): prego_(E, *P([(u, v)])[0], .0125, METAL, .011, 1, .007)


def T_FINOS(T0, ys, n):
    """The way of the thin beasts, for what glows."""
    f = (ys - .440) / (1.364 - .440); P = np.stack([.042 - .0185 * np.cos(f * pi * n), ys], 1); return [dict(P=liso(P, .002)), dict(P=liso(np.stack([1 - P[:, 0], P[:, 1]], 1), .002))]


def mo_rr(x0, y0, x1, y1, r): p = skia.Path(); p.addRoundRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), r, r); return p


class Arco(Lugar_):
    """A place bent round a circle: what is drawn lying along x goes round (cx, cy) at the radius R, from the angle a0 on; up is outward. sent: 1 clockwise."""
    def __init__(self, E, cx, cy, R, a0, k=1., sent=1, vira=False): super().__init__(E, cx, cy, k, 0., vira); self.R, self.a0, self.sent = R, a0, sent
    def ang(self, x): return self.a0 - self.sent * x * self.k / self.R
    def p(self, pts):
        pts = np.array([[v.x(), v.y()] for v in pts.getPoints(pts.countPoints())]) if isinstance(pts, skia.Path) else pts
        q = np.asarray(pts, float) * [-1 if self.v else 1, 1]
        a = self.ang(q[:, 0])
        r = self.R + q[:, 1] * self.k
        return np.stack([self.x + r * np.cos(a), self.y + r * np.sin(a)], 1)
    def em(self, x, y, k=1., g=0., vira=False, z=0.):
        q = self.p([(x, y)])[0]
        a = self.ang(-x if self.v else x) - self.sent * pi / 2
        return Lugar_(self.E, q[0], q[1], self.k * k, a + g * (1 if self.sent > 0 else -1), (self.sent < 0) ^ vira, self.z + z)


def verso():
    E = Entalhe('#1d2a35', 61, 1.0, 1.4, 800, 1120, tabuas=(.17, .345, .52, .70, .86), alma='#6b4527', rel=.0014)
    F = E.F
    E.luz(.5, .7, .62, '#40607a', .10)
    q = skia.Paint(Style=skia.Paint.kStroke_Style)
    # the ring chains over and under the shield, bare wood on the dark blue
    for s in (0, 1):
        M_ = lambda P: np.stack([P[:, 0], 1.4 - P[:, 1]], 1) if s else P
        T = Trama(F)
        t = np.linspace(0, 1, 160)
        x = .150 + t * .700
        y0 = .118
        for j in (0, 1): T.fio('fita%d' % j, M_(np.stack([x, y0 + (1 if j else -1) * .040 * np.sin(t * pi * 6)], 1)), [.012, .024, .026, .026, .026, .024, .012])
        for i in range(3): a = np.linspace(0, 2 * pi, 40, endpoint=False); T.fio('anel%d' % i, M_(np.stack([.500 + (i - 1) * .2333 + .072 * np.cos(a), y0 + .026 * np.sin(a)], 1)), .0125, fecha=True)
        E.trama(T, dict(fita0=dict(cor='#b07a40', jeito='conta', passo=.017, cor2='#d9c59c'), fita1=dict(cor='#a04030', jeito='ripa', passo=.012),
                anel=dict(cor='#cdb98c', jeito='veio', linha=.002)), .002, .010, .010)
    for x0, y0, x1, y1 in ((-.01, -.01, 1.01, .016), (-.01, 1.384, 1.01, 1.41), (-.01, -.01, .014, 1.41), (.986, -.01, 1.01, 1.41)):
        E.forma(caixa(x0, y0, x1, y1), '#5d3a22', .004, .006, .010, sombra=.6)
    # the shield: its planks, painted; its rim of iron
    cx, cy, R = .5, .7, .452; E.forma(bola(cx, cy, R, n=120), '#8e2c20', .010, .003, .03, sombra=.9, cai=.012)
    with E.dentro(bola(cx, cy, R - .01, n=90)):
        for i in range(4):
            a = i * pi / 2 + pi / 4
            E.mancha(np.vstack([[(cx, cy)], [(cx + .5 * cos(a + t), cy + .5 * sin(a + t)) for t in np.linspace(0, pi / 4, 12)],
                    [(cx + .30 * cos(a + t + .30), cy + .30 * sin(a + t + .30)) for t in (.45, .2, 0)]]), '#231613', .92)
        for x in (.13, .245, .37, .495, .615, .74, .865): E.risco(ab([(x, .2), (x + .002, .55), (x - .002, .9), (x, 1.2)]), .0042, '#120b08', .004)
    aro = lambda r0, r1: skia.Op(mo.via(bola(cx, cy, r1, n=140), True), mo.via(bola(cx, cy, r0, n=140), True), skia.PathOp.kDifference_PathOp)
    E.forma(aro(.420, .458), '#46474a', .014, .005, .008, sombra=.7, asp=.46, veia=0); E.forma(aro(.4125, .4195), METAL, .013, .004, .0035, metal=1, asp=.33, tom=0, sombra=.6, cai=.003)
    for i in range(24): a = 2 * pi * (i + .5) / 24; prego_(E, cx + .439 * cos(a), cy + .439 * sin(a), .0095, METAL, .018, 1, .005)
    # the wolf and the raven, each with the other's tail
    LOBO, L2, PENA_, P2 = '#cf9b4e', '#a87434', '#33465f', '#93a4b8'
    PT, P3 = '#232a38', '#6a83a0'; A = Arco(E, cx, cy, .262, pi * 1.93 - 3.16, .47, 1)   # (the raven: its fan of a tail, its long body, two wings laid back, the bill)
    for i, a in enumerate((.36, .19, 0., -.19, -.36)):
        P = mo.curva([(-.34, a * .10), (-.55, a * .42), (-.80, a * .86)], 8)
        A.forma(mo.fita(P, [.06, .105, .115, .06]), PENA_ if i % 2 else PT, .016 + (2 - abs(i - 2)) * .0012, .006, .05)
        A.risco(P[2:-2], .011, P2, .0012, .8)
    W = Arco(E, cx, cy, .262, pi * 1.93, .66, 1); T = Trama(F); b = lambda n, p, w: T.fio(n, W.p(mo.curva(p, 12)), np.array(w) * .66)
    b('corpo', [(-.46, .02), (-.38, .05), (-.18, .02), (.02, .03), (.22, .06), (.40, .05), (.54, .10), (.62, .15)], [.13, .185, .135, .115, .165, .20, .135, .115])
    b('perna1', [(-.40, .03), (-.34, -.10), (-.50, -.16), (-.60, -.13), (-.68, -.16)], [.13, .095, .055, .046, .040])
    b('perna2', [(-.36, .0), (-.20, -.13), (-.33, -.215), (-.44, -.205)], [.12, .080, .048, .040])
    b('mao1', [(.38, .0), (.50, -.08), (.62, -.05), (.74, -.11)], [.13, .080, .050, .040]); b('mao2', [(.34, -.02), (.32, -.15), (.18, -.19), (.08, -.17)], [.12, .080, .050, .040])
    b('rabo', [(-.48, .03), (-.60, .10), (-.58, .22), (-.40, .24), (-.24, .14), (-.12, -.04), (.00, -.13), (.12, -.05), (.14, .10), (.22, .22), (.36, .21),
            (.38, .12)], [.07, .056, .050, .046, .043, .042, .041, .040, .038, .034, .026, .010])
    E.trama(T, dict(corpo=dict(cor=LOBO, jeito='pelo', passo=.018), perna=dict(cor=L2, jeito='ripa', passo=.016), mao=dict(cor=L2, jeito='ripa', passo=.016),
            rabo=dict(cor='#d9c59c', jeito='veio')), .015, .012, .010)
    for x, y, r, v in ((-.36, .045, .078, 1.6), (.36, .055, .080, -1.6)): u = W.em(x, y); voluta_(u, 0, 0, r, LOBO, 1.2, v, .024, .006, METAL, 1)
    for x, y, g in ((-.68, -.16, 2.9), (-.44, -.205, 3.0), (.74, -.11, -.25), (.08, -.17, 3.1)):
        u = W.em(x, y, .085, g)
        [u.forma(mo.fita(mo.bez((-.1, i * .1), (.35, i * .28 + .05), (.70, i * .30), (.95, i * .28 - .22), 10), [.24, .28, .20, .03]), LOBO, .018, .008, .12) for i in (1, -1, 0)]
    fera_(W.em(.60, .150), LOBO, 0, 0, -.22, .215, False, 1.3, METAL, .024, .014, dentro='#5e1c14', cor2=L2)
    def asa_(sg, z, ab_=1.):                                                  # (a wing: the long quills, the short ones over them, its spiral shoulder)
        for i in range(6):
            a = i * .075 * ab_
            P = mo.curva([(.20, sg * .06), (-.10 + i * .02, sg * (.10 + a * 1.0)), (-.44 + i * .055, sg * (.09 + a * 1.05)), (-.60 + i * .070, sg * (.05 + a * .98))], 8)
            A.forma(mo.fita(P, [.05, .085, .090, .05]), (PENA_, PT)[i % 2], z + i * .0010, .006, .04)
            A.risco(P[8:-2], .009, P2, .0012, .75)
        for i in range(5):
            a = i * .070 * ab_
            P = mo.curva([(.24, sg * .07), (.06, sg * (.10 + a)), (-.12 + i * .03, sg * (.10 + a * 1.25))], 8)
            A.forma(mo.fita(P, [.06, .085, .075]), (P3, '#506886')[i % 2], z + .007 + i * .0010, .005, .04)
            A.risco(P[4:-2], .008, OSSO, .0010, .6)
        for i in range(5):                                                  # (the third row: small, dark again)
            a = i * .055 * ab_; P = mo.curva([(.27, sg * .065), (.16, sg * (.085 + a)), (.06 + i * .022, sg * (.095 + a * 1.2))], 8); A.forma(mo.fita(P, [.05, .070, .062]), (PENA_, PT)[i % 2], z + .013 + i * .0010, .005, .035)
    asa_(-1, .017, .85)
    A.forma(cv([(-.40, .01), (-.24, .095), (.04, .125), (.28, .12), (.46, .145), (.62, .155), (.66, .05), (.60, -.070), (.40, -.120), (.08, -.120), (-.20, -.080)], 8), PT, .021, .010, .09)
    asa_(1, .022, .60)
    for i in range(4):
        x = .02 + i * .10
        A.risco([mo.curva([(x + j * .025, -.075 + j * .050), (x + .035 + j * .025, -.055 + j * .050), (x + .040 + j * .025, -.030 + j * .050)], 5) for j in range(2)], .010, P2, .0010, .75)
    voluta_(A.em(.22, .070), 0, 0, .090, '#8aa0b8', .5, 1.6, .038, .006, METAL, 1); u = A.em(.655, .040, .74, -.10)
    # (its head: a round skull on a short neck, the throat shaggy, a black bill, heavy and hooked, shut on the wolf's tail)
    u.forma(cv([(-.26, .16), (-.06, .215), (.09, .195), (.19, .115), (.20, -.05), (.09, -.145), (-.10, -.20), (-.28, -.17)], 8), PT, .030, .012, .10)
    for k_, n_ in enumerate((5, 4, 3)):
        for i in range(n_):
            x = -.25 + i * .085 + k_ * .035
            y = -.155 + k_ * .062
            mecha(u, [(x + .05, y + .035), (x + .02, y - .015), (x - .055, y - .050)], [.040, .046, .004], (PENA_, PT, '#43587a')[(i + k_) % 3], .036 + k_ * .002, .005, 1, '#0c0f16', 5)
    u.forma(cv([(.15, -.010), (.29, -.010), (.405, -.050), (.32, -.080), (.15, -.080)], 6), '#0f1118', .032, .006, .03)
    b_ = cv([(.13, .125), (.27, .120), (.39, .068), (.462, -.030), (.452, -.115), (.418, -.050), (.31, -.004), (.14, -.018)], 7); u.forma(b_, ('#4a5162', '#12141c', (.28, .12), (.30, -.02)), .036, .010, .05, asp=.36)
    u.risco(ab([(.155, .060), (.23, .062), (.30, .045)]), [.004, .013, .003], '#05060a', .0016)
    [mecha(u, [(.10, .115 - .030 * i), (.16, .115 - .028 * i), (.225, .100 - .022 * i)], [.018, .018, .002], PENA_, .046, .002, 0, '#0c0f16', 5) for i in range(3)]
    u.forma(bola(.065, .070, .062), '#0b0d13', .042, .002, .02)
    u.ouro(bola(.065, .070, .046), .045, .003, .03, cor=METAL)
    u.mancha(bola(.075, .072, .024), TREVA)
    u.mancha(bola(.064, .088, .010), '#fff6e0')
    u.forma(mo.fita(ab([(-.01, .120), (.06, .145), (.135, .110)]), [.010, .034, .010]), PENA_, .046, .004, .02)
    # the boss
    E.forma(bola(cx, cy, .118, n=80), '#46474a', .016, .004, .006, asp=.46, sombra=.8, veia=0)
    E.forma(aro(.103, .110), METAL, .018, .003, .003, metal=1, asp=.33, tom=0, sombra=.4, cai=.002)
    [prego_(E, cx + .0885 * cos(a), cy + .0885 * sin(a), .0085, METAL, .019, 1, .005) for a in np.arange(8) * pi / 4]
    E.forma(bola(cx, cy, .070, n=60), '#5a5c60', .020, .024, .070, asp=.40, sombra=.7, veia=0); E.forma(bola(cx, cy, .016, n=24), METAL, .043, .005, .014, metal=1, asp=.32, tom=0, sombra=.5, cai=.003)
    for x, y, a, b_ in ((.004, 1.396, 1, -1), (.996, 1.396, -1, -1), (.004, .004, 1, 1), (.996, .004, -1, 1)): cinta_(E, x, y, a, b_, .130, .130)
    grava_verso(E.fim(.6, .5), 'nordico'); print(os.path.join(RASCUNHO, 'nordico', 'verso.png'))


def medalha():
    E = Entalhe('#46474a', 71, .24, .24, 256, 256, 3, alma='#6a5a4a', veio=.3, rel=.0002, pintada=0.)
    E.F.c[:] = _rgb('#46474a')
    E.t *= 0
    c = .12
    E.forma(bola(c, c, .112, n=96), '#4b4c50', .004, .007, .016, asp=.44, sombra=0)
    anel = lambda a, b: skia.Op(mo.via(bola(c, c, b, n=96), True), mo.via(bola(c, c, a, n=96), True), skia.PathOp.kDifference_PathOp)
    E.forma(anel(.1035, .1085), METAL, .010, .002, .0025, metal=1, asp=.33, tom=0, sombra=.5, cai=.002)
    q = np.linspace(0, 2 * pi, 420, endpoint=False); T = Trama(E.F)     # (two thin serpents wound about each other, all the way round; four nails hold them)
    for k in (0, 1): R = .0943 + (1 - 2 * k) * .0050 * np.sin(q * 10); T.fio('ab'[k], np.stack([c + R * np.cos(q), c + R * np.sin(q)], 1), .0058, fecha=True)
    E.trama(T, dict(a=dict(cor='#b9853f', jeito='ripa', passo=.0046, linha=.0010), b=dict(cor='#8a9299', jeito='veio', linha=.0010)), .008, .004, .003)
    for a in np.arange(4) * pi / 2 + pi / 2: E.forma(bola(c + .0943 * cos(a), c + .0943 * sin(a), .0076, n=20), METAL, .014, .0045, .007, metal=1, asp=.34, tom=0, sombra=.8, cai=.002)
    E.forma(anel(.0775, .0850), METAL, .010, .004, .0035, metal=1, asp=.32, tom=0, sombra=.7, cai=.003)
    E.forma(bola(c, c, .0775, n=80), ('#a5342a', '#7d2119', (c, c + .02), .085), .003, -.0015, .02, 'suave', 0, asp=.62)
    E.risco([[(c + .046 * cos(a), c + .046 * sin(a)), (c + .073 * cos(a), c + .073 * sin(a))] for a in np.arange(36) * pi / 18], .0011, '#4a0f0a', .0008, .60)      # (short rays cut in the red, none under the number)
    E.risco([bola(c, c, .044, n=70)], .0010, '#4a0f0a', .0008, .5); E.mancha(anel(.071, .080), '#2a0c09', .55, .003)
    F = E.F
    F.mao(.0002, .02)
    F.gasta('#5b4a38', .3, .2)
    a, n, o = F.assa(raios=(.002, .005, .012))
    print(grava_medalha([a, n, o, F.z.reshape(F.H, F.ss, F.W, F.ss).mean((1, 3))], 'nordico'))


FAZ = dict(moldura=moldura, verso=verso, medalha=medalha)
if __name__ == '__main__':
    import time
    for k in [a for a in sys.argv[1:] if not a.startswith('--')] or FAZ: t = time.time(); FAZ[k](); print(k, f'{time.time() - t:.0f} s')
