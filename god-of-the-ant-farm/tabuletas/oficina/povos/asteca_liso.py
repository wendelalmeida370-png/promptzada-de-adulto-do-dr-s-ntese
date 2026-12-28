# asteca_liso: the sheet of the Aztec tablets — the bench's own (carta.py), with a smooth swelling under its broad shapes (no crease along their middle),
# what is sewn on a cloth riding on its curve instead of lying in a pit, and the years kept off faces, hands, night skies: they gnaw the borders only.
#   from asteca_liso import *                             # in the place of `from carta import *`
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import carta
from carta import *
from contextlib import contextmanager
from relevo import borra, ruido, lin, hexa, nd
from afresco import veios

LARGO = .017                                                          # (a shape whose edge is rounded further in than this is a broad one)


def _incha(m, lam):
    """The smooth swelling of a mask (True inside): u − λ²∇²u = 1 within, nothing at its edge (λ in cells), by conjugate gradients."""
    M = m.astype(np.float32); k = float(lam) ** 2
    def A(u):
        v = u * (1 + 4 * k); v[1:] -= k * u[:-1]; v[:-1] -= k * u[1:]; v[:, 1:] -= k * u[:, :-1]; v[:, :-1] -= k * u[:, 1:]; return v * M
    x = M * .5; r = M - A(x); p = r.copy(); rs = float((r * r).sum()); alvo = 1e-5 * max(1., float(M.sum()))
    for _ in range(400):
        if rs < alvo: break
        q = A(p); a = rs / max(1e-12, float((p * q).sum())); x += a * p; r -= a * q; rn = float((r * r).sum()); p = r + (rn / rs) * p; rs = rn
    return np.clip(x, 0, 1)


class TelaLisa(Tela):
    """The bench's sheet; every shape also remembers its own whole outline and what it was laid upon."""
    def __init__(self, *a, **k):
        super().__init__(*a, **k); F = self.F; self._ids = np.zeros((F.ny, F.nx, 4), np.uint8); self.sup[1] = skia.Surface(self._ids, colorType=skia.kRGBA_8888_ColorType)
        c = self.cs[1] = self.sup[1].getCanvas(); c.clear(skia.ColorBLACK); c.translate(0, F.ny); c.scale(F.px, -F.py)
        self.cortes, self.vias, self.pai, self.com_linha = [], [None], [(0, 0.)], [False]

    @contextmanager
    def dentro(self, a):
        p = self._p(a); self.cortes.append(p)
        try:
            with Tela.dentro(self, p): yield
        finally: self.cortes.pop()

    def _sob(self, path):
        """What lies under a shape that is about to be drawn → (its number, how much of the shape it is under)."""
        F = self.F; b = path.getBounds(); n = 9; v = []
        P = [(b.left() + (b.right() - b.left()) * (i + .5) / n, b.top() + (b.bottom() - b.top()) * (j + .5) / n) for i in range(n) for j in range(n)]
        P = [p for p in P if path.contains(*p)] if b.width() > 0 else []
        if len(P) < 6: P = P + [(q.x(), q.y()) for q in path.getPoints()][::3]
        for x, y in P:
            if not (0 <= x < self.w and 0 <= y < self.h) or any(not c.contains(x, y) for c in self.cortes): continue
            q = self._ids[min(F.ny - 1, int(F.ny - y * F.py)), min(F.nx - 1, int(x * F.px))]; v.append(int(q[0]) + int(q[1]) * 256)
        if not v: return 0, 0.
        u, c = np.unique(v, return_counts=True); k = int(c.argmax()); return int(u[k]), float(c[k]) / len(v)

    def forma(self, a, cor, z=0., red=.0022, omb=.014, asp=None, metal=0, linha=None, cava=.6, tom=None):
        path = self._p(a); self.pai.append(self._sob(path)); self.vias.append((path, tuple(self.cortes))); self.com_linha.append(bool(linha) or bool(metal))
        return super().forma(path, cor, z, red, omb, asp, metal, linha, cava, tom)

    def _domo(self, i):
        """The dome of a broad shape over its own whole outline → (rows, columns, 0…1 at the sheet's samples)."""
        F = self.F; path, cortes = self.vias[i]; ppm = F.W / F.w; b = path.getBounds(); g = int(.05 * ppm)     # (it goes on past the sheet's end: no false edge there)
        x0 = max(-g, int(b.left() * ppm) - 3); x1 = min(F.W + g, int(b.right() * ppm) + 4); y0 = max(-g, int((self.h - b.bottom()) * ppm) - 3); y1 = min(F.H + g, int((self.h - b.top()) * ppm) + 4)
        x0, y0 = x0 - (x0 % 2), y0 - (y0 % 2); x1, y1 = x1 + (x1 - x0) % 2, y1 + (y1 - y0) % 2
        if x1 - x0 < 4 or y1 - y0 < 4: return None
        s = skia.Surface(x1 - x0, y1 - y0); c = s.getCanvas(); c.clear(skia.ColorBLACK); c.translate(-x0, F.H - y0); c.scale(ppm, -F.H / F.h)
        for q in cortes: c.clipPath(q, skia.ClipOp.kIntersect, True)
        c.drawPath(path, skia.Paint(AntiAlias=True, Color=skia.ColorWHITE)); m = s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., 0].astype(np.float32) / 255
        M = m > .5
        if not M.any(): return None
        lam = self.omb[i] / 2.2 * ppm; d = nd.distance_transform_edt(np.pad(M, 1)).astype(np.float32)[1:-1, 1:-1]
        d = np.clip(d - .5, 0, None); k = max(2, 2 * int(round(lam / 10))); h, w = M.shape; H, W = -(-h // k), -(-w // k)
        P = np.pad(m, ((0, H * k - h), (0, W * k - w))); mc = P.reshape(H, k, W, k).mean((1, 3)) > .5; u = _incha(np.pad(mc, 1), lam / k)[1:-1, 1:-1]
        dc = np.clip(nd.distance_transform_edt(np.pad(mc, 1))[1:-1, 1:-1] - .0, 0, None) * k; q = 1 - np.exp(-dc / lam); r = np.where(mc, u / np.maximum(q, 1e-3), 0)
        pes = nd.gaussian_filter(mc.astype(np.float32), 1.2); r = np.clip(nd.gaussian_filter(r.astype(np.float32), 1.2) / np.maximum(pes, 1e-3), 0, 1.2)
        e = F.ss * k; yy = (np.arange(h * F.ss) + .5) / e - .5; xx = (np.arange(w * F.ss) + .5) / e - .5; R = _bi(r, yy, xx)
        D = _bi(d, (np.arange(h * F.ss) + .5) / F.ss - .5, (np.arange(w * F.ss) + .5) / F.ss - .5); S = np.sqrt(np.clip(R * (1 - np.exp(-D / lam)), 0, 1))
        a, b_, c_, d_ = max(0, -y0) * F.ss, max(0, -x0) * F.ss, min(F.H, y1), min(F.W, x1); Y, X = max(0, y0), max(0, x0)
        if c_ <= Y or d_ <= X: return None
        return slice(Y * F.ss, c_ * F.ss), slice(X * F.ss, d_ * F.ss), S[a:a + (c_ - Y) * F.ss, b_:b_ + (d_ - X) * F.ss].astype(np.float32)

    def folha(self, fundo=0., corte=.0011, mao=.0004, vario=.10, grao=.03, afunda=0., luva=.0035):
        F = self.F; niv, red, omb = self.niv, self.red, self.omb; n = len(niv); ids = self._ids[..., 0].astype(np.int32) + self._ids[..., 1].astype(np.int32) * 256
        ids = np.minimum(ids, n - 1); caixas = nd.find_objects(ids, n); F = Tela.folha(self, fundo, corte, 0., vario, grao, 0., luva)
        g = lambda v: np.array(v, np.float32)[ids]; nz = g(niv); bd = np.zeros(ids.shape, bool)
        m = ids[:, 1:] != ids[:, :-1]; bd[:, 1:] |= m; bd[:, :-1] |= m; m = ids[1:] != ids[:-1]; bd[1:] |= m; bd[:-1] |= m
        d = nd.distance_transform_edt(~bd, sampling=(1 / F.py, 1 / F.px)).astype(np.float32); t = np.clip(d / g(omb), 0, 1); s = np.sqrt(np.maximum(1 - (1 - t) ** 2, 0))
        velho = nz + g(red) * s; novo = velho.copy(); campo, monta, sobe = {}, {}, {0: 0.}    # (campo: the surface of a broad shape; monta: on which one a shape rides, and how high; sobe: a plain lift)
        for i in range(1, n):
            if caixas[i - 1] is None: continue
            cx = caixas[i - 1]; v = ids[cx] == i; p, quanto = self.pai[i]; w, delta, cova, extra = None, 0., False, 0.
            if p in campo or p in monta:
                w, base = (p, None) if p in campo else monta[p]; sy, sx, S = campo[w]
                yy, xx = np.nonzero(v[::3, ::3]) if v.sum() > 60 else np.nonzero(v); k = 3 if v.sum() > 60 else 1; yy = yy * k + cx[0].start - sy.start; xx = xx * k + cx[1].start - sx.start
                ok = (yy >= 0) & (xx >= 0) & (yy < S.shape[0]) & (xx < S.shape[1]); med = float(S[yy[ok], xx[ok]].mean()) if ok.any() else niv[w]
                rel = niv[i] - med if base is None else base + niv[i] - niv[p]
                if quanto >= .72 and rel < .007:
                    if self.com_linha[i] or rel >= 0: delta = max(rel, .0010 if self.com_linha[i] else 0.)
                    else: delta, cova = -min(-rel, .0045) * .62, True
                else:
                    extra = max(0., med + .0012 - niv[i]) if quanto > .30 and self.com_linha[i] else sobe.get(p, 0.); w = None
            elif quanto > .6: extra = sobe.get(p, 0.)
            largo = omb[i] >= LARGO and red[i] >= .003 and v.sum() > 900; D = self._domo(i) if largo else None
            if w is not None: monta[i] = (w, delta)
            elif extra: sobe[i] = extra
            if D is None:
                if w is None: novo[cx][v] += extra; continue
                B = self._leva(campo[w], cx, v); q = s[cx][v]; novo[cx][v] = B + (delta * q if cova else delta + red[i] * q); continue
            sy, sx, S = D; S = S * red[i]
            if w is None: S += niv[i] + extra
            else:
                a, b, C = campo[w]; B = np.full(S.shape, niv[w], np.float32); y0, y1, x0, x1 = max(sy.start, a.start), min(sy.stop, a.stop), max(sx.start, b.start), min(sx.stop, b.stop)
                if y1 > y0 and x1 > x0: B[y0 - sy.start:y1 - sy.start, x0 - sx.start:x1 - sx.start] = C[y0 - a.start:y1 - a.start, x0 - b.start:x1 - b.start]
                S += B + max(delta, 0.)
            campo[i] = (sy, sx, S); novo[cx][v] = self._leva(campo[i], cx, v); monta.pop(i, None)
        F.z += borra(novo, luva * .30 * F.px, False, False) - borra(velho, luva * .30 * F.px, False, False)
        up = lambda A: np.repeat(np.repeat(A, F.ss, 0), F.ss, 1); fi = up(ruido(F.H, F.W, .012 * F.W / F.w, F.seed + 6, 3)); F.z += up(ruido(F.H, F.W, .16 * F.W / F.w, F.seed + 7, 4)) * mao * 2 + fi * mao * .5
        F.ids = ids; return F

    @staticmethod
    def _leva(c, cx, v):
        """The surface c at the marked places v of a box."""
        sy, sx, S = c; yy, xx = np.nonzero(v); return S[np.clip(yy + cx[0].start - sy.start, 0, S.shape[0] - 1), np.clip(xx + cx[1].start - sx.start, 0, S.shape[1] - 1)]


def _bi(a, y, x):
    """A grid read between its cells, by rows and then by columns."""
    y, x = np.clip(y, 0, a.shape[0] - 1), np.clip(x, 0, a.shape[1] - 1); i, j = np.minimum(y.astype(int), max(0, a.shape[0] - 2)), np.minimum(x.astype(int), max(0, a.shape[1] - 2))
    f, g = (y - i)[:, None].astype(np.float32), (x - j)[None].astype(np.float32); i1, j1 = np.minimum(i + 1, a.shape[0] - 1), np.minimum(j + 1, a.shape[1] - 1); b = a[i] * (1 - f) + a[i1] * f
    return b[:, j] * (1 - g) + b[:, j1] * g


# ------------------------------ the bench's doors, with this sheet ------------------------------
def nova(fundo='#efe6d0', seed=1, w=LARG, h=ALTO, W=PX, H=PY, asp=.74): return TelaLisa(w, h, W, H, fundo, 2, False, False, seed, asp)
def nova_moldura(fundo='#c8b48a', seed=1, asp=.74): return TelaLisa(1.0, 1.4, 800, 1120, fundo, 2, False, False, seed, asp)
def nova_medalha(fundo='#caa04a', seed=1): return TelaLisa(.24, .24, 256, 256, fundo, 3, False, False, seed)


def anos_(F, k=1., alma='#c9b48a', sujo=.05, trincas=.12, borda=.028):
    """A little time: small chips along the borders of the sheet alone, the edges of the paint rubbed a breath, a hair crack, dust in the cuts."""
    h, w, px = F.H, F.W, F.W / F.w; up = lambda A: np.repeat(np.repeat(A, F.ss, 0), F.ss, 1); s = F.seed
    y, x = (np.arange(h) + .5) / h * F.h, (np.arange(w) + .5) / w * F.w; e = np.minimum(np.minimum(y, F.h - y)[:, None], np.minimum(x, F.w - x)[None]); perto = np.clip(1 - e / borda, 0, 1)
    fino = ruido(h, w, .030 * px, s + 62, 4, k=.62); g = up(np.clip((fino * .8 + perto * .62 - 1.16) / .10, 0, 1) * (perto > .25)) * .45 * k
    q = F.quinas(.004) * up(np.clip(.25 + fino * 1.3, 0, 1)); g = np.clip(g + q * .10 * k, 0, 1) * (F.m < .5); al = lin(hexa(alma)); F.c += (al - F.c) * g[..., None]
    F.r = np.clip(F.r + g * .08, .05, 1); F.z -= np.clip(g - .4, 0, 1) * .0008
    t = veios(h, w, .5 * px, s + 71, .0032, 0, .9, ((1., 1.), (.5, .5)), .75); t = up(np.where(t > .3, t, 0)) * trincas * k; F.c *= (1 - t * .6)[..., None]; F.z -= t * .0008
    d = up(np.clip(ruido(h, w, .5 * px, s + 81, 4) + .25, 0, 1)) * sujo * k; F.c = F.c * (1 - d[..., None] * .55) + lin(hexa('#6a5434')) * d[..., None] * .15
    F.gasta('#6d5f4c', .28, .10); F.c = np.clip(F.c, 0, .80); return F


def acaba(T, anos=1., vario=.10, corte=.0013, mao=.0005, raios=(.003, .008, .022, .05), alma='#c9b48a', sujo=.05, forca=1., **k):
    """The painter's hand and a little time over the sheet, baked → [colour, relief, AO/roughness/metal, height]."""
    F = T.folha(vario=vario, mao=mao, corte=corte, **k)
    if anos: anos_(F, min(1., anos), alma, sujo)
    a, n, o = F.assa(forca=forca, raios=raios); z = F.z.reshape(F.H, F.ss, F.W, F.ss).mean((1, 3)); return [a, n, o, z]


def leve(q, base, *_, _g=carta.grava):
    """The three files as fine as 230 KB allows."""
    for a, b in ((84, 86), (80, 83), (76, 80), (72, 77), (68, 74), (64, 70), (58, 66), (52, 62)):
        t = _g(q, base, a, b)
        if t <= 228 * 1024: return t
    return t


carta.grava = leve
