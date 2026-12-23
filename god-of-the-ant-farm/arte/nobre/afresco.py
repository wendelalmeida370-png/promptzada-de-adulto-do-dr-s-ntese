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


def rumo(h, w, longo, curto, ang, seed, oit=3):
    """Clouds drawn out along a direction (radians from +x, y up): −1..1, longo × curto pixels; it tiles."""
    r = np.random.default_rng(seed); fy, fx = np.meshgrid(np.fft.fftfreq(h), np.fft.rfftfreq(w), indexing='ij'); u, v = np.cos(ang) * fx - np.sin(ang) * fy, np.sin(ang) * fx + np.cos(ang) * fy; out = np.zeros((h, w), np.float32)
    for o in range(oit): k = .5 ** o; b = np.fft.irfft2(np.fft.rfft2(r.standard_normal((h, w))) * np.exp(-2 * np.pi ** 2 * ((u * longo * k) ** 2 + (v * curto * k) ** 2)), (h, w)); out += (b / (b.std() + 1e-12) * .55 ** o).astype(np.float32)
    return np.clip(out * .36, -1, 1)


def _angulo(inclina): return .16 if inclina == 0 else np.sign(inclina) * (.52 + .26 * min(abs(inclina), 2))


def veios(h, w, passo, seed=1, larg=.05, inclina=1, torto=.5, redes=((1., 1.), (.45, .55), (.2, .3)), falha=.6):
    """Veins as fractures: open lines that run in the stone's own direction, kink, fork, swell and die away to nothing, here and there healed
    over; each net finer and fainter than the last, the finest crossing the others at an angle. passo: pixels between the great ones;
    larg: their width, a part of that; inclina: which way they climb (0 along the slab, ±1, ±2 steeper); torto: how much they wander. It tiles."""
    import skia
    a0 = _angulo(inclina); S = skia.Surface(w, h); cv = S.getCanvas(); cv.clear(skia.ColorBLACK); r = np.random.default_rng(seed * 101 + 7); tinta = skia.Paint(AntiAlias=True, BlendMode=skia.BlendMode.kLighten)
    def corre(x, y, a, L, lw, k, fundo, volta):
        """One fracture from (x, y), and what forks from it."""
        ds = max(2., min(6., lw * 1.5 + 2)); n = max(6, int(L / ds)); s = np.linspace(0, 1, n); g = r.normal(0, 1, n); dev = np.zeros(n); d = 0.; quina = r.random(n) < ds / max(14., passo * .10)
        for i in range(n): d += -.05 * d + g[i] * .055 * torto * ds ** .5 + (r.normal(0, .42 * torto) if quina[i] else 0); dev[i] = d
        b = a + np.clip(dev, -.9, .9); P = np.stack([x + np.cumsum(np.cos(b)) * ds, y - np.cumsum(np.sin(b)) * ds], 1); f = np.interp(s, np.linspace(0, 1, 11), r.lognormal(0, .55, 11)); env = np.minimum(1, np.minimum((s + (.0 if volta else 1)) * 7, (1 - s) * 3.2)) ** .8; W = lw * f * env; A = k * np.clip(np.interp(s, np.linspace(0, 1, 9), r.uniform(1 - falha, 1.15, 9)), .04, 1) * np.clip(env * 1.6, 0, 1)
        T = np.gradient(P, axis=0); T /= np.maximum(np.hypot(*T.T)[:, None], 1e-6); N = np.stack([-T[:, 1], T[:, 0]], 1) * (W[:, None] / 2 + .35); E, D = P + N, P - N; x0, y0 = P.min(0) - 6; x1, y1 = P.max(0) + 6
        for ox in range(int(np.floor(x0 / w)), int(np.floor(x1 / w)) + 1):
            for oy in range(int(np.floor(y0 / h)), int(np.floor(y1 / h)) + 1):
                cv.save(); cv.translate(-ox * w, -oy * h)
                for i in range(0, n - 1, 4): q = slice(i, min(n, i + 6)); C = np.vstack([E[q], D[q][::-1]]); v = int(255 * min(1, float(A[q].mean()) * min(1., .55 + float(W[q].mean()) * .45))); tinta.setColor(skia.Color(v, v, v)); cv.drawPath(skia.Path().addPoly([skia.Point(float(p), float(t)) for p, t in C], True), tinta)
                cv.restore()
        if fundo:
            for i in np.nonzero(r.random(n) < ds / (passo * .55))[0]:
                if .06 < s[i] < .9: corre(*P[i], b[i] + r.choice((-1, 1)) * r.uniform(.22, .75), L * (1 - s[i]) * r.uniform(.25, .75), max(.5, W[i] * r.uniform(.35, .8)), A[i] * r.uniform(.6, 1), fundo - 1, False)
    for i, (esc, k) in enumerate(redes):
        p = max(passo * esc, 6); L = p * 3.4; n = max(1, int(round(h * w / (p * L) * 1.15)))
        for _ in range(n): cruza = i and r.random() < .30 + .12 * i; corre(r.uniform(0, w), r.uniform(0, h), a0 + r.normal(0, .13 + .05 * i) + (r.choice((-1, 1)) * r.uniform(.8, 1.25) if cruza else 0) + (np.pi if r.random() < .5 else 0), L * r.lognormal(0, .4), max(.5, 2 * larg * p * r.lognormal(-.1, .55)), k * r.uniform(.5, 1), max(0, 2 - i), True)
    v = S.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., 0].astype(np.float32) / 255; v = nd.gaussian_filter(v, .5, mode='wrap'); return np.clip(v * (.72 + .40 * ruido(h, w, max(passo * .05, 3), seed * 23, 3)), 0, 1)


def marmore(h, w, ppm, cor='#e9e2d4', veio='#8d8a86', nuvem='#d8cfc0', seed=1, passo=.5, forca=.7, larg=.02, inclina=1, asp=.34, torto=.6, falha=.6, nuv=.55, redes=((1., 1.), (.45, .55), (.2, .3))):
    """→ colour (linear h, w, 3), roughness (h, w). ppm: pixels a metre; passo: metres between the great veins. The clouds lie the way the veins run, and are darker beside them."""
    a = _angulo(inclina); p = passo * ppm; c = np.broadcast_to(lin(hexa(cor)), (h, w, 3)).copy(); n = rumo(h, w, p * .62, p * .13, a, seed + 3) * .75 + ruido(h, w, p * .5, seed + 4, 4) * .5; k = np.clip(n * .8 + .42, 0, 1) * nuv; v = veios(h, w, p, seed, larg, inclina, torto, redes, falha) * forca; c += (lin(hexa(nuvem)) - c) * k[..., None]
    c += (lin(hexa(veio)) - c) * v[..., None]; g = np.random.default_rng(seed + 9).standard_normal((h, w)).astype(np.float32); g = nd.gaussian_filter(g, .8, mode='wrap'); c *= (1 + g * .035 + rumo(h, w, p * .10, p * .012, a, seed + 5, 2) * .05)[..., None]
    return np.clip(c, 0, 1).astype(np.float32), np.clip(asp + v * .10 + n * .05, .05, 1).astype(np.float32)


class Mural(Folha):
    """A painted wall: a Folha whose relief is only the plaster and the paint."""
    def __init__(self, w, h, ppm, fundo='#d9cdb4', ss=2, seed=1, em_x=False, em_y=False, **k):
        super().__init__(w, h, ppm, ss, em_x, em_y, fundo, .78, seed, **k); self.alma = self.c.copy()

    def pincel(self, passo=.035, ang=0., k=1.):
        """The brush's own marks: long threads of thick and thin along an angle (radians from +x), −1..1."""
        g = self.__dict__.setdefault('_marcas', {}); kk = (round(passo, 4), round(ang, 3))
        if kk not in g:
            s = max(1, int(self.ss)); h, w = self.ny // s, self.nx // s; r = np.random.default_rng(self.seed * 31 + int(ang * 100) + int(passo * 1e4)); L = passo * self.px / s; fino = max(.6, .0011 * self.px / s)
            fy, fx = np.meshgrid(np.fft.fftfreq(h), np.fft.rfftfreq(w), indexing='ij'); u, v = np.cos(ang) * fx - np.sin(ang) * fy, np.sin(ang) * fx + np.cos(ang) * fy; b = np.fft.irfft2(np.fft.rfft2(r.standard_normal((h, w))) * np.exp(-2 * np.pi ** 2 * ((u * L) ** 2 + (v * fino) ** 2)), (h, w)).astype(np.float32); b /= b.std() + 1e-9; g[kk] = np.repeat(np.repeat(b, s, 0), s, 1) * .33
        return g[kk] * k

    def chapa(self, m, cor, ang=0., grosso=.0004, vario=.16, cobre=.96, asp=None, metal=None, passo=.035):
        """An area laid in with a wide brush: its colour never quite even, thin where the brush ran dry, its edge a little raised."""
        n = self.__dict__.get('_nuvem'); n = self._nuvem = ruido(self.ny, self.nx, .22 * self.px, self.seed + 41, 3) if n is None else n; b = self.pincel(passo, ang); L, C = np.any(m > 0, 1).nonzero()[0], np.any(m > 0, 0).nonzero()[0]
        if not len(L): return self
        g = (slice(L[0], L[-1] + 1), slice(C[0], C[-1] + 1)); m, b, n = m[g], b[g], n[g]  # (only the box it fills)
        k = np.clip(cobre + b * .10 - np.clip(n, 0, 1) * .10, 0, 1) * m; col = lin(hexa(cor)) * (1 + (b * .55 + n * .7) * vario)[..., None]
        self.c[g] += (np.clip(col, 0, 1) - self.c[g]) * k[..., None]; self.z[g] += m * grosso * (1 + b * .5)
        if asp is not None: self.r[g] += (asp - self.r[g]) * m
        self.m[g] = np.where(m * k > .5, float(metal or 0), self.m[g])  # (paint hides gold)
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

    def tempo(self, trincas=.5, gasto=.35, sujo=.25, passo=.5, pe=0.):
        """Time on a wall: fine cracks, the paint paler where it was rubbed, grime from below; pe: how much of the coat has fallen near the
        foot — few pieces, each with its broken edge, a step down to the bare plaster, a crack running from it."""
        h, w, px = self.ny, self.nx, self.px; s = self.seed
        n = ruido(h, w, passo * .5 * px, s + 61, 5, k=.72); g = suave(.30, .70, n) * gasto; self.c += (self.alma * .92 - self.c) * (g * np.clip(.42 + self.pincel(.006, .7) * .25, 0, 1))[..., None]; self.r += g * .10
        t = veios(h, w, passo * px, s + 71, .0035, 2, .9, ((1., 1.), (.5, .5)), .75); t = np.where(t > .2, t, 0) * trincas; self.c *= (1 - t * .62)[..., None]; self.z -= t * .0011; y = np.linspace(1, 0, h)[:, None]
        if pe:
            Y = y * self.h; X = (np.arange(w) + .5)[None] / px; r = np.random.default_rng(s + 5); m = np.full((h, w), 9., np.float32); q = ruido(h, w, .10 * px, s + 91, 5, k=.62) * .055
            for i in range(int(3 + 4 * pe)): cx, cy, R = r.uniform(0, self.w), r.beta(1., 5.) * self.h * .55, r.uniform(.022, .075) * (1.2 if i < 2 else .8); m = np.minimum(m, np.hypot((X - cx) / r.uniform(.9, 1.9), Y - cy) - R)
            m = (m + q) < 0; lb, k_ = nd.label(m); m = m & (np.bincount(lb.ravel())[lb] > (.012 * px) ** 2); f = m.astype(np.float32); f = nd.gaussian_filter(f, .6); d = nd.distance_transform_edt(m) / px; borda = np.exp(-((d - .0025) / .0022) ** 2) * m; clara = nd.gaussian_filter(nd.binary_dilation(m, iterations=max(1, int(.003 * px))).astype(np.float32), .7) * (1 - f)
            self.c += (lin(hexa('#efe6d2')) - self.c) * (clara * .55)[..., None]; massa = self.alma * (1 + ruido(h, w, .012 * px, s + 93, 4) * .28 + ruido(h, w, .08 * px, s + 94, 3) * .2)[..., None]; self.c += (massa - self.c) * f[..., None]; self.c *= (1 - borda * .45)[..., None]; self.z += -.0032 * f * np.clip(d / .004, 0, 1) + ruido(h, w, .010 * px, s + 95, 4) * .0009 * f; self.r += (.86 - self.r) * f; self.m = np.where(m, 0, self.m)
        d = np.clip((ruido(h, w, .4 * px, s + 81, 4) + .3) * (.35 + .65 * (1 - y)) , 0, 1) * sujo; self.c *= (1 - d * .5)[..., None]; self.c = self.c * (1 - d[..., None] * .2) + lin(hexa('#6a5434')) * d[..., None] * .2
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


class Quadro:
    """Figures drawn from the same clay as the reliefs, but as a painter or a mosaicist gives them: flat grounds of tone that follow
    the light, and a line where one thing passes before another. The colours go on a Folha (or a Mural); `fio` keeps the lines."""
    def __init__(self, F, luz=(-.52, .62, .58)): self.F = F; self.fio = np.zeros((F.ny, F.nx), np.float32); l = np.array(luz, float); self.l = l / np.linalg.norm(l); self.dono = np.zeros((F.ny, F.nx), np.int16); self.n = 0

    def por(self, P, x, y, e, cores, linha='#2a2024', larg=.008, degraus=(.42, .74), macio=.012, vira=False, relevo=1.6, contorno=True, dentro=.55, mistura=0., traco=0.):
        """A Peca at (x, y), e its scale. cores: { tag's beginning: (light, middle, dark) }. degraus: where one tone gives way to the next; mistura: 0 flat tones, 1 melted into each other; traco: how far the brush's strokes carry one tone into the next (a Mural only)."""
        F = self.F; H, W = P.h.shape; h, m, tags = P.h, P.m, P.tags; x0 = P.x0
        if vira: h, m, tags, x0 = h[:, ::-1], m[:, ::-1], {k: v[:, ::-1] for k, v in tags.items()}, -(P.x0 + W / P.px)
        ix = int(round((x + x0 * e) * F.px)); iy = F.ny - int(round((y + P.y0 * e) * F.py)) - H; j0, j1, i0, i1 = max(0, -iy), min(H, F.ny - iy), max(0, -ix), min(W, F.nx - ix)
        if j1 <= j0 or i1 <= i0: return self
        s = max(.6, macio * F.px); mf = m.astype(np.float32); hs = nd.gaussian_filter(h * mf, s) / np.maximum(nd.gaussian_filter(mf, s), .02); gy, gx = np.gradient(hs, 1 / P.px); n = np.stack([-gx * relevo, gy * relevo, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); t = np.clip(n @ self.l, 0, 1); t = nd.gaussian_filter(t, s * .7)
        # (the tones are asked of the figure's own range: every figure has its light and its dark)
        lo, hi = np.percentile(t[m], (4, 96)); t = np.clip((t - lo) / max(hi - lo, 1e-3), 0, 1); g_ = (slice(iy + j0, iy + j1), slice(ix + i0, ix + i1)); q_ = (slice(j0, j1), slice(i0, i1))
        if traco: b_ = np.zeros((H, W), np.float32); b_[q_] = (F.pincel(.030, 1.05) + F.pincel(.018, .75) * .7)[g_]; t = t + b_ * traco
        a, b = degraus; w = .02 + .30 * mistura; k1 = suave(a - w, a + w, t); k2 = suave(b - w, b + w, t); cor = np.zeros((H, W, 3), np.float32)
        for tg, M in tags.items():
            c = next((v for k, v in cores.items() if tg.startswith(k)), cores.get('*'))
            if c is None: continue
            c = [lin(hexa(q)) for q in ((c,) * 3 if isinstance(c, str) else c)]; q = c[2] + (c[1] - c[2]) * k1[..., None]; q = q + (c[0] - q) * k2[..., None]; cor = np.where(M[..., None], q, cor)
        # the lines: round it all, and wherever it steps before itself
        g = np.hypot(*np.gradient(np.where(m, h, 0), 1 / P.px)); salto = (g > 1.3 / dentro) & m; lb, nl = nd.label(salto, np.ones((3, 3))); salto = salto & (np.bincount(lb.ravel())[lb] > (.07 * F.px) * 1.5); borda = np.zeros_like(m); bd = max(1, int(round(larg * F.px * .5))); junto = nd.binary_dilation(salto, iterations=max(1, bd // 2)) & m; ids = np.zeros((H, W), np.int16)
        for i, M in enumerate(tags.values()): ids[M] = i + 1
        muda = np.zeros_like(m); muda[:, 1:] |= ids[:, 1:] != ids[:, :-1]; muda[1:] |= ids[1:] != ids[:-1]
        if contorno: cc = m & ~nd.binary_erosion(m, iterations=bd); junto = junto | cc
        if traco: M3 = np.maximum(nd.gaussian_filter(mf, .8), .02)[..., None]; cor = nd.gaussian_filter(cor * mf[..., None], (.8, .8, 0)) / M3  # (a brush leaves no staircase)
        L = junto.astype(np.float32); cl = lin(hexa(linha)); cor = cor + (cl - cor) * np.clip(nd.gaussian_filter(L, .85 if traco else .5) * (1.15 if traco else 1), 0, 1)[..., None]
        mm = nd.gaussian_filter(mf, .5)[q_] * m[q_]; F.c[g_] += (cor[q_] - F.c[g_]) * mm[..., None]; self.n += 1; self.dono[g_] = np.where(m[q_], self.n, self.dono[g_]); f = self.fio[g_]; self.fio[g_] = np.where(m[q_], 0, f); self.fio[g_] = np.maximum(self.fio[g_], ((junto | (muda & m)) | (nd.binary_dilation(m) & ~m))[q_]); return self

    def desenha(self, camadas, cores, linha='#2a1a18', larg=.006, contorno=('juba', 'crista', 'orelha', 'cara', 'pena', 'cabecag', 'bico', 'q', 'cob', 'braco', 'pele', 'cabelo', 'barba', 'dedo', 'veu', 'chapeu', 'aba', 'dente', 'cacho'), finos=False, k=1.):
        """Drawn layers (gente.cabeca, feras.*, set by gente.poe_camadas) in flat colour, the farthest first. cores: { a layer's name, or its
        beginning: colour }; contorno: which carry their outline; finos: the thin lines are given to the stones to follow too. → what they cover."""
        import gente as ge
        F = self.F; G, g, q = ge.janela(F, camadas); s = 2; S = skia.Surface(G.nx * s, G.ny * s); c = S.getCanvas(); c.clear(skia.ColorTRANSPARENT); c.translate(0, G.ny * s); c.scale(G.px * s, -G.py * s); cab = skia.Path(); fios = skia.Surface(G.nx, G.ny); cf = fios.getCanvas(); cf.clear(skia.ColorBLACK); cf.translate(0, G.ny); cf.scale(G.px, -G.py)
        for _, P in ge.dentro_do_cabelo(q): cab.addPath(mo.via(P, True)) if not isinstance(P, tuple) else cab.addCircle(float(P[0]), float(P[1]), float(P[2]))
        tinta = lambda cor: skia.Paint(AntiAlias=True, Color=skia.Color(*(int(round(v * 255)) for v in hexa(cor)))); branco, preto = skia.Paint(AntiAlias=False, Color=skia.ColorWHITE), skia.Paint(AntiAlias=False, Color=skia.ColorBLACK); achou = {}
        for n, P, w in q:
            if n == 'base': continue
            if n not in achou: b = [t for t in cores if n.startswith(t)]; achou[n] = cores[max(b, key=len)] if b else None
            cor = achou[n]
            if cor is None: continue
            d = skia.Path().addCircle(float(P[0]), float(P[1]), float(P[2])) if isinstance(P, tuple) else mo.via(P, True) if w is None else mo.fita(P, w)
            if n in ('mecha', 'claro'): c.save(); c.clipPath(cab, True); c.drawPath(d, tinta(cor)); c.restore(); continue
            com = w is None or n == 'dedo'
            if com and any(n.startswith(t) for t in contorno) and n[-1:] not in 'c': t = tinta(linha); t.setStyle(skia.Paint.kStroke_Style); t.setStrokeWidth(larg * 2 * k); t.setStrokeJoin(skia.Paint.kRound_Join); c.drawPath(d, t); t = skia.Paint(branco); t.setStyle(skia.Paint.kStroke_Style); t.setStrokeWidth(2 / G.px); cf.drawPath(d, preto); cf.drawPath(d, t)
            elif finos and w is not None: cf.drawPath(d, branco)
            c.drawPath(d, tinta(cor))
        A = S.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kPremul_AlphaType).astype(np.float32) / 255; al = A[..., 3:]; C = np.where(al > 0, lin(A[..., :3] / np.maximum(al, 1e-4)), 0) * al; dn = lambda a: a.reshape(G.ny, s, G.nx, s, -1).mean((1, 3)); al, C = dn(al), dn(C); fu = ge.funde(G, q, .03 * k)[..., None]; al, C = al * fu, C * fu
        F.c[g] = F.c[g] * (1 - al) + C; m = al[..., 0] > .5; f = self.fio[g]; fi = fios.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., 0] > 127; f = np.where(m, 0, f); self.fio[g] = np.maximum(f, (fi & (al[..., 0] > .3)) | (nd.binary_dilation(m) & ~m)); self.n += 1; o = self.dono[g]; self.dono[g] = np.where(m, self.n, o); M_ = np.zeros_like(F.z); M_[g] = al[..., 0]; return M_

    def traco(self, pts, larg, cor, pontas=(1, 1)):
        F = self.F; m = F.mascara(lambda c, p: c.drawPath(mo.fita(np.asarray(pts, float), larg, pontas), p)); F.pinta(m, cor); b = m > .5; self.fio = np.where(b, 0, self.fio); self.fio = np.maximum(self.fio, nd.binary_dilation(b) & ~b); return m

    def rosto(self, J, x, y, e, linha='#3a2622', branco='#f3ead8', iris='#4a3026', labio='#9a4a38', maior=1.25, larg=.0085):
        """The face over the clay: the eyes with their lids, the brows, the side of the nose, the mouth — each where the head turns it, and none on the side turned away."""
        F = self.F; g = lambda n: np.asarray(J[n])[:, :2] * e + [x, y]; z = lambda n: np.asarray(J[n])[:, 2].mean(); fundo = {l: z('olho' + l) - z('boca') for l in 'ED'}; olhos = [l for l in 'ED' if fundo[l] > -.045]; perto = max('ED', key=lambda l: fundo[l])
        for l in olhos:
            P = g('olho' + l); c = P.mean(0); P = c + (P - c) * maior; m = F.mascara(lambda q, p: q.drawPath(mo.via(mo.curva(P, 6, True), True), p)); F.pinta(m, branco); i = g('iris' + l)[0]; r = .0125 * e * maior; m2 = F.mascara(lambda q, p: mo.disco(q, p, *(c + (i - c) * maior), r)) * m; F.pinta(m2, iris)
            for pts, w in ((mo.curva(P[:5], 6), 1.15), (mo.curva(g('sobr' + l), 6), 1.25)): self.traco(pts, larg * w, linha)
        self.traco(mo.curva(g('asa' + perto), 6), larg * .8, '#8a5038'); self.traco(mo.curva(g('boca'), 6), larg * 1.1, labio); self.traco(mo.curva(g('queixo'), 6), larg * .7, '#a4674a'); return self
