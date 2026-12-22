# afresco: painted plaster, veined marble, polished floors — what a flat wall is made of when it is not carved.
#   veios(h, w, …)          the veins of a marble slab: 0..1, branching, thick and thin, tiling
#   marmore(…)              a slab's colour (linear) and its roughness: clouds under the skin, veins, a crystal grain
#   Mural(w, h, ppm)        a wall painted by hand: flat grounds with the brush in them, lines that swell and fail, shade by
#                           strokes; and then time: cracks, worn places, the plaster's own uneven face
# Linear colour inside (relevo.lin / srgb at the doors), y UP in metres in what is drawn.
import numpy as np, skia
from scipy import ndimage as nd
from relevo import Folha, hexa, lin, srgb, ruido, borra, suave, misto, horizonte
import motivos as mo


def _pega(a, y, x):
    """A tiling picture read at moved places."""
    h, w = a.shape; return nd.map_coordinates(np.pad(a, 2, mode='wrap'), [y % h + 2, x % w + 2], order=1, mode='nearest')


def torce(h, w, passo, forca, seed, oit=3):
    """Two smooth pushes (pixels) that bend whatever is read through them."""
    return ruido(h, w, passo, seed, oit) * forca, ruido(h, w, passo, seed + 1, oit) * forca


def veios(h, w, passo, seed=1, larg=.05, inclina=1, torto=.5, redes=((1., 1.), (.45, .55), (.2, .3)), falha=.6, halo=.14):
    """Veins: the lines where a bent noise crosses nothing — each net finer and fainter than the last, broken where the stone healed.
    inclina: how many times the slab they climb (a whole number: it tiles)."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); out = np.zeros((h, w), np.float32)
    for i, (esc, k) in enumerate(redes):
        p = max(passo * esc, 4); dy, dx = torce(h, w, p * 1.3, p * torto, seed * 7 + i * 5, 4); ey, ex = torce(h, w, max(p * .16, 4), p * .05, seed * 19 + i, 3); dy, dx = dy + ey, dx + ex; n = ruido(h, w, p, seed * 11 + i, 2); q = _pega(n, yy + dy, xx + dx + (yy * w / h) * inclina); gy, gx = np.gradient(q); g = np.hypot(gx, gy) + .10 / p
        lw = larg * p * (.35 + 1.1 * np.clip(ruido(h, w, p * 1.7, seed * 13 + i, 2) + .45, 0, 1.4)); d = np.abs(q) / g; v = np.exp(-(d / np.maximum(lw, .7)) ** 1.25); v *= .62 + .38 * np.clip(ruido(h, w, max(p * .12, 4), seed * 23 + i, 3) * 2 + .8, 0, 1.2); v += halo * np.exp(-(d / (lw * 5)) ** 1.0) * (i == 0)
        out = np.maximum(out, v * k * np.clip(1 - falha + falha * 2.2 * (ruido(h, w, p * 1.1, seed * 17 + i, 2) + .35), 0, 1))
    return np.clip(out, 0, 1)


def marmore(h, w, ppm, cor='#e9e2d4', veio='#8d8a86', nuvem='#d8cfc0', seed=1, passo=.5, forca=.7, larg=.02, inclina=1, asp=.34, torto=.6, falha=.6, nuv=.55, redes=((1., 1.), (.45, .55), (.2, .3))):
    """→ colour (linear h, w, 3), roughness (h, w). ppm: pixels a metre; passo: metres between the great veins."""
    c = np.broadcast_to(lin(hexa(cor)), (h, w, 3)).copy(); n = ruido(h, w, passo * ppm * .8, seed + 3, 4); k = np.clip(n * .9 + .4, 0, 1) * nuv; c += (lin(hexa(nuvem)) - c) * k[..., None]
    v = veios(h, w, passo * ppm, seed, larg, inclina, torto, redes, falha) * forca; c += (lin(hexa(veio)) - c) * v[..., None]
    g = np.random.default_rng(seed + 9).standard_normal((h, w)).astype(np.float32); g = nd.gaussian_filter(g, .8, mode='wrap'); c *= (1 + g * .035)[..., None]
    return np.clip(c, 0, 1).astype(np.float32), np.clip(asp + v * .10 + n * .05, .05, 1).astype(np.float32)


class Mural(Folha):
    """A painted wall: a Folha whose relief is only the plaster and the paint."""
    def __init__(self, w, h, ppm, fundo='#d9cdb4', ss=2, seed=1, em_x=False, em_y=False, **k):
        super().__init__(w, h, ppm, ss, em_x, em_y, fundo, .78, seed, **k); self.alma = self.c.copy()

    def pincel(self, passo=.035, ang=0., k=1.):
        """The brush's own marks: long threads of thick and thin along an angle (radians from +x), −1..1."""
        s = max(1, int(self.ss)); h, w = self.ny // s, self.nx // s; r = np.random.default_rng(self.seed * 31 + int(ang * 100) + int(passo * 1e4)); a = r.standard_normal((h, w)).astype(np.float32); L = passo * self.px / s; fino = max(.6, .0011 * self.px / s)
        if abs(np.sin(ang)) < .3: b = nd.gaussian_filter(a, (fino, L), mode='wrap')
        elif abs(np.cos(ang)) < .3: b = nd.gaussian_filter(a, (L, fino), mode='wrap')
        else:
            b = np.zeros_like(a); m = int(L) + 1
            for t in np.linspace(-1.5, 1.5, 2 * m + 1): b += np.exp(-t * t) * nd.shift(a, (-np.sin(ang) * t * L, np.cos(ang) * t * L), order=1, mode='wrap')
        b /= b.std() + 1e-9; return np.repeat(np.repeat(b, s, 0), s, 1) * .33 * k

    def chapa(self, m, cor, ang=0., grosso=.0004, vario=.16, cobre=.96, asp=None, metal=None, passo=.035):
        """An area laid in with a wide brush: its colour never quite even, thin where the brush ran dry, its edge a little raised."""
        b = self.pincel(passo, ang); n = ruido(self.ny, self.nx, .22 * self.px, self.seed + 41, 3); k = np.clip(cobre + b * .10 - np.clip(n, 0, 1) * .10, 0, 1) * m; col = lin(hexa(cor)) * (1 + (b * .55 + n * .7) * vario)[..., None]
        self.c += (np.clip(col, 0, 1) - self.c) * k[..., None]; self.z += m * grosso * (1 + b * .5)
        if asp is not None: self.r += (asp - self.r) * m
        if metal is not None: self.m = np.where(m > .5, float(metal), self.m)
        return self

    def sombra(self, m, cor, k=.6, larg=.02, lado=(-1, 1), modo='borda'):
        """Shade inside a shape: along the edges that turn from the light (lado: where the light comes from), or all round."""
        s = borra(m, larg * self.px, self.em_x, self.em_y)
        if modo == 'borda': dx, dy = lado; q = np.clip(m * (1 - np.roll(s, (-int(dy * larg * self.py), int(dx * larg * self.px)), (0, 1))) * 1.6, 0, 1)
        else: q = np.clip(m * (1 - s) * 2, 0, 1)
        a = q * k * np.clip(.85 + self.pincel(.02, .9) * .5, 0, 1.2); self.c += (lin(hexa(cor)) - self.c) * np.clip(a, 0, 1)[..., None]; return self

    def linha(self, pts, w, cor, falha=.25, seed=0, k=1.):
        """A line by a hand: it swells, thins, and now and then the brush runs dry."""
        P = np.asarray(pts, float); n = max(8, len(P)); s = np.linspace(0, 1, n); r = np.random.default_rng(self.seed * 53 + seed); f = np.interp(s, np.linspace(0, 1, 9), r.uniform(.72, 1.22, 9)); f *= np.clip(np.minimum(s, 1 - s) * 14 + .35, 0, 1); Q = np.stack([np.interp(s, np.linspace(0, 1, len(P)), P[:, i]) for i in (0, 1)], 1)
        m = self.mascara(lambda c, p: c.drawPath(mo.fita(Q, w * f), p)); return self.chapa(m, cor, cobre=1 - falha * .4, vario=.12, grosso=.0003) if k == 1 else self.pinta(m, cor, k)

    def tempo(self, trincas=.5, gasto=.35, sujo=.25, passo=.5):
        """Time on a wall: fine cracks, the paint rubbed thin to the plaster in places, grime from below."""
        h, w, px = self.ny, self.nx, self.px; s = self.seed
        n = ruido(h, w, passo * .5 * px, s + 61, 5, k=.72); g = suave(.36, .62, n) * gasto; self.c += (self.alma * .92 - self.c) * (g * np.clip(.7 + self.pincel(.01, .7) * .8, 0, 1))[..., None]; self.r += g * .12; self.z -= g * .00035
        t = veios(h, w, passo * px, s + 71, .0035, 0, .9, ((1., 1.), (.5, .5)), .75); t = np.where(t > .3, t, 0) * trincas; self.c *= (1 - t * .62)[..., None]; self.z -= t * .0011
        y = np.linspace(1, 0, h)[:, None]; d = np.clip((ruido(h, w, .4 * px, s + 81, 4) + .3) * (.35 + .65 * (1 - y)) , 0, 1) * sujo; self.c *= (1 - d * .5)[..., None]; self.c = self.c * (1 - d[..., None] * .2) + lin(hexa('#6a5434')) * d[..., None] * .2
        self.z += ruido(h, w, .09 * px, s + 63, 4) * .0016; return self


def lajes(w, h, ppm, nu, nv, cores, seed=1, junta=.0018, asp=.12, **k):
    """A floor of polished slabs, nu × nv in w × h metres, each cut from another part of the block; → a Folha that tiles."""
    F = Folha(w, h, ppm, 1, True, True, cores[0], asp, seed, W=k.pop('W', None), H=k.pop('H', None)); ny, nx = F.ny, F.nx; r = np.random.default_rng(seed); jx = [round(i * nx / nu) for i in range(nu + 1)]; jy = [round(i * ny / nv) for i in range(nv + 1)]
    blocos = [marmore(ny, nx, F.px, cor=c, seed=seed * 3 + i, asp=asp, **k) for i, c in enumerate(cores)]
    for j in range(nv):
        for i in range(nu):
            q = (i + j) % len(blocos); c, a = blocos[q]; ys, xs = slice(jy[j], jy[j + 1]), slice(jx[i], jx[i + 1]); hh, ww = jy[j + 1] - jy[j], jx[i + 1] - jx[i]; oy, ox = int(r.integers(0, ny)), int(r.integers(0, nx)); g = r.integers(0, 2, 2)
            C = np.roll(c, (oy, ox), (0, 1))[:hh, :ww][::1 - 2 * int(g[0]), ::1 - 2 * int(g[1])]; A = np.roll(a, (oy, ox), (0, 1))[:hh, :ww]; F.c[ys, xs] = C * r.uniform(.93, 1.05); F.r[ys, xs] = A + r.uniform(-.02, .03); t = r.normal(0, .0011, 2)
            yy, xx = np.mgrid[0:hh, 0:ww]; F.z[ys, xs] = (yy / hh - .5) * t[0] + (xx / ww - .5) * t[1]
    # the joints: a hair of dark mortar, the slabs' edges eased
    x = (np.arange(nx) + .5) / F.px; y = (np.arange(ny) + .5) / F.py; dx = np.min([np.abs((x - k_ / F.px + w / 2) % w - w / 2) for k_ in jx[:-1]], 0); dy = np.min([np.abs((y - k_ / F.py + h / 2) % h - h / 2) for k_ in jy[:-1]], 0); d = np.minimum(dx[None], dy[:, None]); m = 1 - suave(junta * .4, junta * 1.2, d); F.c = F.c * (1 - m[..., None]) + lin(hexa('#4a4238')) * m[..., None]; F.r += m * .5
    F.z -= (1 - suave(0, junta * 2.4, d)) * .0016; gasto = np.clip(ruido(ny, nx, .5 * F.px, seed + 5, 3) + .2, 0, 1); F.r = np.clip(F.r + gasto * .10, .05, 1); return F
