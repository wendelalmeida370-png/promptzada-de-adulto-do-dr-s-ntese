# classico_b_pecas: the inlayer's bench — every shape is a PIECE of shell, lapis, carnelian or gold set in black bitumen: its own stone, its own tilt,
# its rounded back, the dark seam round it; bodies swell under their pieces (`corpo`), lines are engraved and filled dark. Then the hand that all share.
#   T = Peca(seed); with T.corpo((outline, height, reach)): T.peca(outline, 'concha', z=.010); T.risco(line, w); T.sombra(outline, colour, alpha, blur)
#   with T.em(x, y, k, turn, mirrored): the same doors in a figure's own measures.  return T.pronta()  → what the bench of carta.py saves
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from carta import *

A = np.array
BETUME = '#17110d'
RISCO = '#2a1c14'                                                     # (the filling of an engraved line)

# the stones: (how it is grained, its colour, how rough). Any '#rrggbb' is a plain stone of that colour.
PEDRAS = dict(
    concha=('concha', '#eee0c2', .34), concha2=('concha', '#dcc7a0', .38), concha3=('concha', '#c2a67c', .42), osso=('concha', '#f4ead4', .36),
    nacar=('nacar', '#dfe0d6', .22), nacar2=('nacar', '#a9b6bf', .24), nacar3=('nacar', '#7f8ca3', .26),
    lapis=('lapis', '#2450a4', .30), lapis2=('lapis', '#183a80', .30), lapis3=('lapis', '#112857', .32), lapis4=('lapis', '#3f74c0', .30),
    cornalina=('agata', '#b5371d', .24), cornalina2=('agata', '#7f2114', .26), cornalina3=('agata', '#d8652e', .24), ambar=('agata', '#dd9428', .22),
    ouro=('metal', FOLHA_OURO, .30), ouro2=('metal', '#d9a653', .36), cobre=('metal', '#d98a58', .34), prata=('metal', '#cfd2d2', .32),
    turquesa=('veio', '#3f9a98', .36), turquesa2=('veio', '#246f78', .36), turquesa3=('veio', '#134c58', .36), turquesa4=('veio', '#76bfb4', .36),
    verde=('veio', '#4b8550', .36), verde2=('veio', '#2d6040', .36), verde3=('veio', '#1a4130', .38), verde4=('veio', '#86ad62', .36),
    ametista=('agata', '#5b3f74', .28), ametista2=('agata', '#3d2a56', .28), ametista3=('agata', '#281c3e', .30),
    betume=('liso', BETUME, .42), obsidiana=('liso', '#221c1e', .20), ebano=('liso', '#3a2519', .36))
TIPOS = ('concha', 'nacar', 'lapis', 'agata', 'metal', 'veio', 'liso')


class Peca:
    def __init__(s, seed=1, ss=2):
        W, H = (PX // 2, PY // 2) if MEIO else (PX, PY)
        s.F = Folha(LARG, ALTO, W / LARG, ss, False, False, BETUME, .45, seed, W=W, H=H)
        s.rng = np.random.default_rng(seed); s.seed = seed; F = s.F
        s.sup = [skia.Surface(F.nx, F.ny) for _ in range(3)]          # (which piece; the ink and the shade over it; how deep it is cut)
        s.cs = [q.getCanvas() for q in s.sup]
        for c, k in zip(s.cs, (skia.ColorBLACK, skia.ColorTRANSPARENT, skia.ColorTRANSPARENT)): c.clear(k); c.translate(0, F.ny); c.scale(F.px, -F.py)
        s.M = [(0., 0., 1., 0., False)]; s.k = 1.; s.grupos = [None]; s.pai = [0]; s.g = 0; s.z0 = 0.
        s.d = [dict(z=0., red=0., omb=.01, jun=.0, pedra=BETUME, tom=0., incl=0., g=0)]

    # -- where
    def p(s, a, fecha=True):
        """An outline (points or a path) taken through the places it is drawn in."""
        if isinstance(a, skia.Path):
            for x, y, k, g, v in reversed(s.M):
                m = skia.Matrix(); e = -1 if v else 1; c, n = cos(g), sin(g); m.setAll(k * e * c, -k * n, x, k * e * n, k * c, y, 0, 0, 1); q = skia.Path(); a.transform(m, q); a = q
            return a
        return mo.via(s.pts(a), fecha)

    def pts(s, a):
        a = np.asarray(a, float).reshape(-1, 2)
        for x, y, k, g, v in reversed(s.M): a = mo.poe(a, x, y, g, k, v)
        return a

    @contextmanager
    def em(s, x=0., y=0., k=1., g=0., vira=False):
        s.M.append((x, y, k, g, vira)); s.k *= k
        try: yield s
        finally: s.M.pop(); s.k /= k

    @contextmanager
    def nivel(s, dz):
        s.z0 += dz
        try: yield s
        finally: s.z0 -= dz

    @contextmanager
    def corpo(s, *vols):
        """What is set within lies on a body: volumes (outline, height, reach inward), added up. Heights in metres of the sheet."""
        s.grupos.append([(s.p(a), h, r * s.k) for a, h, r in vols]); s.pai.append(s.g); velho = s.g; s.g = len(s.grupos) - 1
        try: yield s
        finally: s.g = velho

    @contextmanager
    def dentro(s, a, op=skia.ClipOp.kIntersect):
        q = s.p(a)
        for c in s.cs: c.save(); c.clipPath(q, op, False)
        try: yield s
        finally:
            for c in s.cs: c.restore()

    def fora(s, a): return s.dentro(a, skia.ClipOp.kDifference)

    # -- what
    def peca(s, a, pedra='concha', z=0., red=.0016, omb=.007, jun=.0013, tom=None, incl=1., fecha=True):
        """A piece: its stone, its level, how its back is rounded (red high, omb far), the seam round it (jun, half of it)."""
        q = s.p(a, fecha); i = len(s.d); tom = s.rng.normal(0, .07) if tom is None else tom
        s.d.append(dict(z=z + s.z0, red=red, omb=omb * s.k ** .5, jun=jun, pedra=pedra, tom=tom, incl=incl, g=s.g))
        s.cs[0].drawPath(q, skia.Paint(AntiAlias=False, Color=skia.Color(i & 255, (i >> 8) & 255, i >> 16)))
        for c in s.cs[1:]: c.drawPath(q, skia.Paint(AntiAlias=False, BlendMode=skia.BlendMode.kClear))
        return a

    def ouro(s, a, z=0., **k): return s.peca(a, 'ouro', z, **k)

    def risco(s, linha, w=.0016, cor=RISCO, cava=.8, alfa=1., pontas=(1, 1)):
        """An engraved line, filled dark: w a width, or the widths along it (in the measures of the place it is drawn in)."""
        P = s.pts(linha); w = np.asarray(w, float) * s.k; q = mo.fita(P, w if np.ndim(w) else float(w), pontas)
        p = skia.Paint(AntiAlias=True, Color=_cor(cor)); p.setAlphaf(float(alfa)); s.cs[1].drawPath(q, p)
        if cava: s.cs[2].drawPath(q, skia.Paint(AntiAlias=True, Color=skia.Color(255, 255, 255, int(255 * min(1, cava)))))

    def tinta(s, a, cor, alfa=1., cava=0.):
        """A flat filling inside a piece (a pupil, a mark)."""
        q = s.p(a); p = skia.Paint(AntiAlias=True, Color=_cor(cor)); p.setAlphaf(float(alfa)); s.cs[1].drawPath(q, p)
        if cava: s.cs[2].drawPath(q, skia.Paint(AntiAlias=True, Color=skia.Color(255, 255, 255, int(255 * cava))))

    def sombra(s, a, cor=BETUME, alfa=.4, borra_=.02, dentro=None):
        """A soft shade or light laid over what is there (inside `dentro` when told)."""
        q = s.p(a); p = skia.Paint(AntiAlias=True, Color=_cor(cor)); p.setAlphaf(float(alfa)); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, float(borra_ * s.k)))
        c = s.cs[1]; c.save()
        if dentro is not None: c.clipPath(s.p(dentro), True)
        c.drawPath(q, p); c.restore()

    # -- the sheet
    def pronta(s, anos=.5, fio=.0011, **k):
        F = s.F; h, w, px = F.ny, F.nx, F.px
        a = [q.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType, alphaType=skia.kUnpremul_AlphaType) for q in s.sup]; s.sup = s.cs = None
        ids = a[0][..., 0].astype(np.int32) + (a[0][..., 1].astype(np.int32) << 8) + (a[0][..., 2].astype(np.int32) << 16); n = len(s.d)
        g = lambda nome, t=np.float32: np.array([d[nome] for d in s.d], t)
        b = np.zeros(ids.shape, bool); m = ids[:, 1:] != ids[:, :-1]; b[:, 1:] |= m; b[:, :-1] |= m; m = ids[1:] != ids[:-1]; b[1:] |= m; b[:-1] |= m
        d = nd.distance_transform_edt(~b, sampling=1 / px).astype(np.float32)
        # each piece's own colour, grain and polish
        ped = [PEDRAS.get(q['pedra']) or ('veio', q['pedra'], .40) for q in s.d]; tp = np.array([TIPOS.index(q[0]) for q in ped]); base = lin(np.stack([hexa(q[1]) for q in ped])).astype(np.float32)
        base *= np.exp(g('tom'))[:, None] * (1 + s.rng.normal(0, .02, (n, 3)).astype(np.float32))
        c = base[ids]; r = np.array([q[2] for q in ped], np.float32)[ids]; mt = np.zeros(ids.shape, np.float32); dz = np.zeros(ids.shape, np.float32); tt = tp[ids]
        ox, oy = s.rng.integers(0, w, n), s.rng.integers(0, h, n); ang = s.rng.uniform(0, pi, n)
        for t in np.unique(tp):
            m = tt == t; iy, ix = np.nonzero(m)
            if not len(iy): continue
            i = ids[iy, ix]; am = lambda q: q[(iy + oy[i]) % h, (ix + ox[i]) % w]; k_ = TIPOS[t]
            ns = lambda passo, sd, o=3: ruido(h, w, passo * px, s.seed + sd, o)
            if k_ in ('concha', 'nacar'):
                q = am(ns(.05, 11)); u = (ix * np.cos(ang[i]) + iy * np.sin(ang[i])) / px; f = np.sin((u + q * .006) * tau_ / .0055); L = 1 + .05 * q + .022 * f
                fase = u / (.10 if k_ == 'concha' else .055) + q * .45; A_ = .022 if k_ == 'concha' else .105; iri = np.stack([np.cos(tau_ * (fase + e)) for e in (0, .36, .68)], -1)
                c[m] *= (L[:, None] * (1 + iri * A_)).astype(np.float32); dz[m] = f * .00003
                if k_ == 'concha': v = np.clip(am(ns(.09, 12)) - .35, 0, 1); c[m] *= 1 - v[:, None] * A([.10, .22, .38])
            elif k_ == 'lapis':
                q = am(ns(.035, 13, 4)); fi = am(ns(.007, 14, 2)); c[m] *= (np.exp(q * .55 + fi * .22))[:, None]
                v = np.clip(am(ns(.06, 15)) - .70, 0, .4) * .55; c[m] += (lin(hexa('#9db4d6')) - c[m]) * v[:, None]
                p = am(ns(.0060, 16, 1)) > 1.22; c[iy[p], ix[p]] = lin(hexa('#e3b75e')); mt[iy[p], ix[p]] = 1.
            elif k_ == 'agata':
                q = am(ns(.045, 17)); f = np.sin((q * 1.3 + am(ns(.02, 18, 2)) * .3) * 9); e = np.clip(d[iy, ix] / .010, 0, 1); c[m] *= (np.exp(q * .38 + f * .07) * (1.22 - .30 * e))[:, None]
            elif k_ == 'metal':
                q = am(ns(.010, 19, 2)); c[m] *= (1 + am(ns(.05, 20)) * .10)[:, None]; dz[m] = q * .00022; mt[m] = 1.
            elif k_ == 'veio':
                q = am(ns(.05, 21, 4)); v = np.clip(1 - np.abs(am(ns(.07, 22, 3))) * 16, 0, 1); c[m] *= (np.exp(q * .24) * (1 - v * .22))[:, None]
            else: c[m] *= (1 + am(ns(.05, 23)) * .25)[:, None]
        # the height: the level, the body under it, the rounded back, the tilt
        z = g('z')[ids]; gr = g('g', np.int32); V = s._corpos(); Zg = np.stack(V) if len(V) > 1 else V[0][None]
        gi = gr[ids]; yy, xx = np.mgrid[0:h, 0:w]; z += Zg[gi, yy // 2, xx // 2] if len(V) > 1 else 0
        om = g('omb')[ids]; t = np.clip(d / om, 0, 1); z += g('red')[ids] * np.sqrt(np.maximum(1 - (1 - t) ** 2, 0)) + dz
        fl = ids.ravel(); ct = np.maximum(np.bincount(fl, minlength=n), 1); cx, cy = np.bincount(fl, xx.ravel(), n) / ct, np.bincount(fl, yy.ravel(), n) / ct; tam = np.sqrt(ct) / px
        inc = s.rng.normal(0, .075, (n, 2)) * np.minimum(1, .020 / tam)[:, None] * g('incl')[:, None]; inc[0] = 0; z += (((xx - cx[ids]) * inc[ids, 0] + (yy - cy[ids]) * inc[ids, 1]) / px).astype(np.float32)
        # the ink, the shade, the cuts; then the seam
        al = a[1][..., 3:4].astype(np.float32) / 255; ov = lin(a[1][..., :3].astype(np.float32) / 255); c += (ov - c) * al; r += (.5 - r) * al[..., 0] * .5; mt *= al[..., 0] < .55
        cava = borra(a[2][..., 3].astype(np.float32) / 255, .5, False, False); z -= cava * fio
        j = g('jun')[ids]; k_ = np.clip((j - d) * px + .5, 0, 1) * (j > 0); c += (lin(hexa(BETUME)) - c) * (k_ * .96)[..., None]; z -= k_ * .0011; r += (.5 - r) * k_; mt *= k_ < .5
        F.c, F.r, F.m, F.ids = c.astype(np.float32), r.astype(np.float32), mt, ids; F.z = borra(z.astype(np.float32), .55, False, False); F.c = np.clip(F.c, 0, .80)
        q = acaba(F, anos, **dict(dict(raios=(.003, .008, .020, .045), sujo=.05, alma='#8d7a5c'), **k)); m = q[1]     # (the slope a breath softer: it weighs a quarter less, and does not sparkle)
        for e in (0, 1): m[..., e] = borra(m[..., e], .5, False, False)
        q[1] = m / np.linalg.norm(m, axis=-1, keepdims=True); return q

    def _corpos(s):
        F = s.F; h, w = F.ny // 2, F.nx // 2; px = F.px / 2; V = []
        for vols, pai in zip(s.grupos, s.pai):
            Z = V[pai].copy() if V else np.zeros((h, w), np.float32)
            for q, alto, r in vols or ():
                S = skia.Surface(w, h); c = S.getCanvas(); c.clear(skia.ColorBLACK); c.translate(0, h); c.scale(px, -px); c.drawPath(q, skia.Paint(AntiAlias=False, Color=skia.ColorWHITE))
                d = np.pad(S.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., 0] > 127, 1, mode='edge'); d = nd.distance_transform_edt(d)[1:-1, 1:-1] / px; t = np.clip(d / r, 0, 1)
                Z += borra((np.sqrt(np.maximum(1 - (1 - t) ** 2, 0)) * alto).astype(np.float32), r * px * .16, False, False)
            V.append(Z)
        return V


tau_ = 2 * pi
def _cor(c): r, g, b = (int(round(float(v) * 255)) for v in hexa(c)); return skia.Color(r, g, b)


# ------------------------------ lines and outlines ------------------------------
def tiras(P, larg, m=.5):
    """A limb: the outline round a line, widths told along it (a list), its ends round."""
    return mo.fita(ab(P, 10), larg)


def fita(P, larg, pontas=(1, 1), n=10): return mo.fita(ab(P, n), larg, pontas)
def normal(P): d = np.gradient(np.asarray(P, float), axis=0); d /= np.maximum(np.hypot(*d.T)[:, None], 1e-9); return d, np.stack([-d[:, 1], d[:, 0]], 1)


def anda(P, passo=None, n=None):
    """A line walked in even steps → points, directions (unit), how far along (0…1)."""
    P = np.asarray(P, float); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); n = n or max(2, int(round(s[-1] / passo)) + 1); u = np.linspace(0, s[-1], n)
    Q = np.stack([np.interp(u, s, P[:, k]) for k in (0, 1)], 1); d, _ = normal(np.stack([np.interp(np.linspace(0, s[-1], n * 4 - 3), s, P[:, k]) for k in (0, 1)], 1)); return Q, d[::4], u / max(s[-1], 1e-9)


def subtrai(a, *bs):
    a = a if isinstance(a, skia.Path) else mo.via(a, True)
    for b in bs: a = skia.Op(a, b if isinstance(b, skia.Path) else mo.via(b, True), skia.PathOp.kDifference_PathOp)
    return a


def corta(a, b): return skia.Op(*(q if isinstance(q, skia.Path) else mo.via(q, True) for q in (a, b)), skia.PathOp.kIntersect_PathOp)


# ------------------------------ fields of small stones ------------------------------
def reta(g=0., x=0., y=0.): return lambda u, v: (x + u * cos(g) - v * sin(g), y + u * sin(g) + v * cos(g))
def arco(cx, cy): return lambda u, v: (cx + v * np.cos(u), cy + v * np.sin(u))
def ondas(amp, comp, fase=0., cresce=0.): return lambda u, v: (u, v + (amp + cresce * v) * np.sin(tau_ * u / comp + fase))


def fiadas(T, mapa, us, vs, du, dv, pedra, z=0., meio=.5, junta=.0009, solta=.10, m=3, raio=False, red=.0009, omb=.005, tom=None):
    """Tesserae in courses: a strip of the plane (u, v) laid through a map, in rows dv high, stones du long, each row half a stone from the last.
    raio: u is an angle — the stones keep their length as the circle grows. pedra: a stone, or a function (x, y, rng) → a stone or (stone, tone)."""
    v = vs[0]; r = T.rng; j = 0
    while v < vs[1] - 1e-6:
        h = dv * r.uniform(.9, 1.1) if solta else dv; pu = du / max(v + h / 2, 1e-3) if raio else du; n = max(1, int(round((us[1] - us[0]) / pu))); pu = (us[1] - us[0]) / n; f = meio * (j % 2) * pu
        cortes = us[0] - f + np.arange(n + 2) * pu + r.normal(0, solta * pu, n + 2)
        for a, b in zip(cortes[:-1], cortes[1:]):
            q = np.linspace(a, b, m); e = np.concatenate([np.stack(mapa(q, np.full(m, v)), 1), np.stack(mapa(q[::-1], np.full(m, v + h)), 1)]); c = e.mean(0)
            if not T.livre(c): continue
            p = pedra(c[0], c[1], r) if callable(pedra) else pedra; p, t = p if isinstance(p, tuple) else (p, None)
            if p is None: continue
            T.peca(e, p, z, red, omb, junta, r.normal(0, .13) if t is None else t + r.normal(0, .06), 1.6)
        v += h; j += 1


def _livre(T, c, folga=.03): q = T.pts([c])[0]; return -folga < q[0] < LARG + folga and -folga < q[1] < ALTO + folga
Peca.livre = _livre


def losangos(T, P, larg, passo, pedras, z=.004, fundo='concha', beira=None):
    """A border of small lozenges along a line."""
    Q, d, _ = anda(P, passo); T.peca(mo.fita(np.asarray(P, float), larg, (0, 0)), fundo, z)
    for i, (q, e) in enumerate(zip(Q, d)):
        g = atan2(e[1], e[0]); T.peca(mo.poe([(-passo * .46, 0), (0, larg * .42), (passo * .46, 0), (0, -larg * .42)], q[0], q[1], g), pedras[i % len(pedras)], z + .0010, .0012, .004, .0010)
    if beira: N = normal(P)[1]; [T.peca(mo.fita(np.asarray(P, float) + N * s_ * larg * .62, larg * .16, (0, 0)), beira, z + .002, .0014, .003, .0008) for s_ in (-1, 1)]


# ------------------------------ what covers a body ------------------------------
def lingua(L, w, ponta=.5):
    """A scale or a tuft, its root at (0, 0), hanging toward +x: L long, w wide; ponta 0 blunt … 1 sharp."""
    return A([(-.12 * L, -w * .42), (.35 * L, -w * .52), ((.78 - ponta * .15) * L, -w * (.38 - .10 * ponta)), (L, 0), ((.78 - ponta * .15) * L, w * (.38 - .10 * ponta)), (.35 * L, w * .52), (-.12 * L, w * .42)])


def escamado(T, P, larg, pedra, z=.01, passo=.022, ventre=.0, sent=1, comp=1.7, ponta=.35, lado=1, pv='concha', risca=True, jun=.0010, red=.0018, beira=None):
    """A long round body in scales: along its line P (tail → head), widths larg (a function of 0…1), each row over the last. The scales point to the
    tail. ventre: how much of the width, on one side (lado), is the belly's cross plates. pedra(u, v, i, j) → a stone."""
    P = np.asarray(P, float); Q, D, U = anda(P, passo); n = len(Q)
    for i in range(n):
        u = U[i]; w = larg(u) if callable(larg) else float(np.interp(u, np.linspace(0, 1, len(larg)), larg)); d = D[i]; N = A([-d[1], d[0]]) * lado; g = atan2(d[1], d[0]) + pi; f = passo / .022
        v0 = -1. + 2 * ventre
        if ventre and i % 1 == 0:
            a, b, e = Q[i] - N * w * .5, Q[i] - N * w * .5 * (1 - 2 * ventre) + N * w * .03, d * passo; q = ab([a, (a + b) / 2 - d * passo * .30, b], 5); T.peca(np.vstack([q, (q + e * 1.25)[::-1]]), pv, z + .0003, red * .8, .005, jun)
        m = max(2, int(round(w * (1 - ventre * .8) / passo / .80)))
        for j in range(m + 1):
            th = -pi / 2 * .93 + pi * .93 * (j + .5 * (i % 2)) / m
            if th > pi / 2 * .95: continue
            v = sin(th); v = v0 + (v + 1) / 2 * (1 - v0); c = Q[i] + N * w * .5 * v; k = max(.34, cos(th)); L, W = passo * comp, passo * 1.02 * (.35 + .65 * k)
            e = mo.poe(cv(lingua(L, W, ponta), 3), c[0], c[1], g + lado * v * .22 * -sent * 0); s_ = pedra(u, v, i, j) if callable(pedra) else pedra; s_, t = s_ if isinstance(s_, tuple) else (s_, None)
            T.peca(e, s_, z + .0010 + .0006 * k, red, .006, jun, t if t is not None else T.rng.normal(0, .08) - (1 - k) * .30)
            if beira: q = mo.poe(cv(lingua(L * .55, W * .5, ponta), 3), c[0], c[1], g); T.peca(q, beira, z + .003, .0010, .004, jun * .8)
            elif risca and passo > .014: T.risco(mo.poe([(L * .30, 0), (L * .80, 0)], c[0], c[1], g), [passo * .05, passo * .02], RISCO, .5, .55)


def tufos(T, contorno, linhas, larg, comp, pedra, z=.01, dir_=-pi / 2, ponta=.6, risca=2, jun=.0011, red=.0022, treme=.10):
    """Tufted cloth or shaggy hair: rows of tongues, from the lowest row up; linhas: the rows as lines, top first; comp the tongue's length."""
    with (T.dentro(contorno) if contorno is not None else T.em()):
        for i in range(len(linhas) - 1, -1, -1):
            Q, D, U = anda(linhas[i], larg); f = .5 * (i % 2)
            for j, (q, d) in enumerate(zip(Q, D)):
                q = q + d * larg * f; g = (dir_(q[0], q[1]) if callable(dir_) else dir_) + T.rng.normal(0, treme); L = comp * T.rng.uniform(.92, 1.08); s_ = pedra(i, j, U[j]) if callable(pedra) else pedra
                T.peca(mo.poe(cv(lingua(L, larg * 1.12, ponta), 4), q[0], q[1], g), s_, z + (len(linhas) - i) * .0005, red, .007, jun)
                for e in np.linspace(-.22, .22, risca) if risca else (): T.risco(mo.poe([(L * .10, e * larg), (L * .5, e * larg * 1.15), (L * .82, e * larg * .5)], q[0], q[1], g), [larg * .05, larg * .07, larg * .02], RISCO, .6, .8)


def cacho(T, x, y, r, pedra='lapis2', z=.014, sent=1, g=0., voltas=1.35, cor=RISCO, w=.17):
    """A curl: a round button with its spiral cut in it."""
    T.peca(bola(x, y, r, r * .96), pedra, z, r * .28, r * .8, .0011); e = mo.espiral(x, y, r * .78, r * .14, g, sent * voltas, 24); T.risco(e, [r * w, r * w * .7], cor, .9)


def cacheado(T, P0, P1, n, r, pedra='lapis2', z=.014, sent=1, **k):
    """A row of curls between two points."""
    for t in np.linspace(0, 1, n): cacho(T, P0[0] + (P1[0] - P0[0]) * t, P0[1] + (P1[1] - P0[1]) * t, r, pedra, z, sent, **k)


def pluma(T, b, a, comp, larg, pedra, z=.01, curva_=0., ponta=None, raque='ouro', barbas=5, jun=.0011, red=.0018, ponta_de=.70, fim=.86):
    """A feather from its root b: a long plate with a round end, its tip of another stone, its shaft, its barbs engraved."""
    t = np.linspace(0, 1, 16); an = a + curva_ * t; P = np.stack([b[0] + np.concatenate([[0], np.cumsum(np.cos(an[1:]))]) * comp / 15, b[1] + np.concatenate([[0], np.cumsum(np.sin(an[1:]))]) * comp / 15], 1)
    W = lambda u: larg * (.58 + .42 * min(1, u * 2.6)) * max(1 - (max(0, u - fim) / (1 - fim)) ** 2, 0) ** .5 + larg * .02; k = int(15 * ponta_de)
    T.peca(mo.fita(P, W, (0, 0)), pedra, z, red, larg * .42, jun)
    if ponta: T.peca(mo.fita(P[k:], [W(u) for u in t[k:]], (0, 0)), ponta, z + .0002, red, larg * .42, jun)
    D, N = normal(P)
    for i in range(1, barbas + 1):
        j = int(i / (barbas + 1) * 15)
        for s_ in (1, -1): w = W(t[j]) * .44; q = P[j]; T.risco([q, q + N[j] * s_ * w * .55 + D[j] * w * .55, q + N[j] * s_ * w + D[j] * w * 1.35], [larg * .035, larg * .045, larg * .02], RISCO, .5, .7)
    if raque: T.peca(mo.fita(P[:14], [larg * .13, larg * .05]), raque, z + red + .0004, .0008, .002, .0007)
    return P


# ------------------------------ eyes, stars, hands ------------------------------
def olho(T, x, y, r, g=0., iris='lapis', z=.02, branco='osso', pupila='betume', abre=.52, dentro_=0., cilio='betume', olhar=(0., 0.), fenda=0., ir=.50):
    """An eye in inlay: the dark almond, the shell, the stone of the iris, a point of light. r: half its length; dentro_: the inner corner's droop."""
    am = lambda k, e: cv([(-r * k, -r * dentro_ * .4), (-r * .45 * k, r * abre * e), (r * .25 * k, r * abre * 1.08 * e), (r * k, r * .08), (r * .40 * k, -r * abre * .82 * e), (-r * .35 * k, -r * abre * .80 * e)], 6)
    with T.em(x, y, 1, g):
        if cilio: T.peca(am(1.30, 1.42), cilio, z, .0014, .004, .0006)
        T.peca(am(1., 1.), branco, z + .0008, .0022, r * .6, .0007)
        with T.dentro(am(1., 1.)):
            T.peca(bola(olhar[0] * r, olhar[1] * r + r * .03, r * ir), iris, z + .0014, .0016, r * .3, .0008)
            T.peca(bola(olhar[0] * r, olhar[1] * r + r * .03, r * (.24 if not fenda else fenda), r * (.24 if not fenda else ir * .92)), pupila, z + .002, .001, r * .2, 0)
        T.tinta(bola((olhar[0] - .16) * r, (olhar[1] + .22) * r, r * .10), '#fffaf0')


def estrela(T, x, y, R, n=8, pedra='ouro', z=.004, r0=.42, g=0., miolo='cornalina', jun=.0010):
    """A star of n points in kites: a long plate for each, its ridge between two."""
    for i in range(n):
        a = g + tau_ * i / n; h = tau_ / n / 2; T.peca(mo.poe([(0, 0), (R * r0 * cos(h), -R * r0 * sin(h)), (R * (1 if i % 2 == 0 else .82), 0), (R * r0 * cos(h), R * r0 * sin(h))], x, y, a), pedra, z, R * .06, R * .12, jun)
    if miolo: T.peca(bola(x, y, R * .20), miolo, z + R * .05, R * .05, R * .15, jun)


def mao(T, x, y, k, g=0., vira=False, pose='agarra', pele='concha', z=.02, polegar=True, bra=None):
    """A hand k metres long from the wrist (at x, y) toward +x, seen from its back or its side. agarra: the fingers closed round a rod that runs up its palm (its
    middle at (.62, 0) of k); aberta: the fingers reaching, spread; aponta. bra: a bracelet's stone."""
    Lw = dict(jun=.0009, red=.0022 + .012 * k)
    with T.em(x, y, k, g + (pi if vira else 0), vira):
        if pose == 'agarra':
            if polegar: T.peca(fita([(.30, -.16), (.52, -.27), (.76, -.17), (.86, -.02)], [.17, .17, .15, .11]), pele, z - .002, omb=.05, **Lw)
            T.peca(cv([(-.06, -.17), (.26, -.21), (.52, -.24), (.62, -.05), (.58, .22), (.30, .24), (-.06, .17)], 6), pele, z, omb=.10, **Lw)
            for i in range(4): y0 = .23 - i * .135; T.peca(fita([(.50, y0 + .02), (.76, y0 + .015), (.86, y0 - .035), (.80, y0 - .075)], [.135, .145, .13, .10]), pele, z + .0015 - i * .0002, omb=.05, **Lw)
        elif pose == 'aberta':
            for a, y0, L in ((.34, .17, .50), (.12, .075, .60), (-.08, -.025, .58), (-.30, -.12, .46)):
                T.peca(fita([(.42, y0), (.42 + L * .5 * cos(a), y0 + L * .5 * sin(a)), (.42 + L * cos(a * .8), y0 + L * sin(a * .8))], [.15, .135, .085]), pele, z, omb=.05, **Lw)
            T.peca(fita([(.12, -.14), (.32, -.30), (.52, -.46), (.60, -.56)], [.18, .17, .14, .09]), pele, z + .0004, omb=.05, **Lw)
            T.peca(cv([(-.06, -.15), (.18, -.21), (.44, -.20), (.50, .02), (.46, .24), (.20, .22), (-.06, .15)], 6), pele, z + .001, omb=.10, **Lw); T.risco(ab([(.16, -.16), (.26, -.02), (.42, .06)], 5), [.012, .022, .008], RISCO, .5, .6)
        elif pose == 'aponta':
            T.peca(fita([(.44, .15), (.72, .16), (1.02, .15)], [.15, .13, .085]), pele, z, omb=.05, **Lw)
            T.peca(cv([(-.06, -.15), (.22, -.22), (.52, -.20), (.60, .0), (.54, .23), (.24, .23), (-.06, .15)], 6), pele, z + .001, omb=.10, **Lw)
            for i in range(3): y0 = .06 - i * .125; T.peca(fita([(.48, y0), (.70, y0), (.72, y0 - .07), (.56, y0 - .08)], [.13, .14, .12, .10]), pele, z + .002, omb=.05, **Lw)
        if bra: T.peca(cv([(-.16, -.20), (-.02, -.215), (-.02, .215), (-.16, .20)], 1), bra, z + .003, .0016, .05, .0010)


def asa_pecas(T, S, W, Tp, a, comp, n=(7, 8), rem=('concha',), ponta='ebano', cob=('ambar',), cob2=('cornalina',), braco='ouro', z=.006, larg=1., curva_=(0., -.12), barbas=5, raque='ouro', escama=.020):
    """A wing in plates: from the shoulder S to the wrist W and the hand's end Tp; the quills swing from angle a[0] at the body to a[1] at the tip, comp
    their lengths there (body, wrist, tip); two rows of coverts over them, then scales along the arm."""
    S, W, Tp = (A(q, float) for q in (S, W, Tp)); N = n[0] + n[1]; arc = lambda f: (S + (W - S) * f / .5) if f < .5 else W + (Tp - W) * (f - .5) / .5
    f_ = np.concatenate([np.linspace(.03, .5, n[0], endpoint=False), np.linspace(.5, 1, n[1])]); an = lambda f: a[0] + (a[1] - a[0]) * f ** 1.1; K = lambda f, e: np.interp(f, [0, .5, .85, 1], [comp[0], comp[1], comp[2], comp[2] * .86]) * e
    esp = (np.linalg.norm(W - S) + np.linalg.norm(Tp - W)) / N; lg = lambda f: esp * larg * (1.2 + .55 * abs(f - .35))
    for i in range(N - 1, -1, -1): f = f_[i]; pluma(T, arc(f), an(f), K(f, 1.), lg(f), rem[i % len(rem)], z + (N - i) * .0003, curva_[0] + (curva_[1] - curva_[0]) * f, ponta, raque, barbas)
    for i in range(N - 1, -1, -1): f = f_[i]; pluma(T, arc(f), an(f) * .97 + a[0] * .03, K(f, .54), lg(f) * 1.06, cob[i % len(cob)], z + .0062 + (N - i) * .00025, 0., None, None, 3)
    m = int(N * 1.25)
    for i in range(m - 1, -1, -1): f = (i + .3) / m; pluma(T, arc(f), an(f) * .95 + a[0] * .05, K(f, .31), esp * larg * 1.12, cob2[i % len(cob2)], z + .0105 + (m - i) * .0002, 0., None, None, 0)
    e = np.linalg.norm(W - S) * .125 * larg; sp = ab([S, S * .45 + W * .55, W, W * .4 + Tp * .6, Tp], 10); L = lambda u: e * (1.7 - 1.0 * u)
    with T.corpo((mo.fita(sp, [L(t) for t in np.linspace(0, 1, 9)]), .008, e * .7)): escamado(T, sp[::-1], lambda u: L(1 - u), braco, z + .015, escama, ponta=.2, risca=False)


# ------------------------------ people ------------------------------
PELE, PELE2, PELE3, PELE4 = '#c98f62', '#a86c44', '#dcb184', '#7e4a2f'  # (skins: limestones, light to dark)
PERFIL = [(.10, .57), (.24, .49), (.32, .36), (.335, .27), (.315, .205), (.36, .13), (.44, .055), (.485, .005), (.46, -.035), (.375, -.045), (.40, -.085), (.41, -.105),
          (.365, -.125), (.395, -.15), (.385, -.185), (.345, -.21), (.365, -.26), (.34, -.325), (.24, -.35), (.08, -.26), (-.03, -.10), (-.26, -.05), (-.36, .16), (-.30, .42), (-.12, .56)]


def cabeca(T, x, y, k, g=0., vira=False, pele=PELE, cabelo='ebano', barba=None, comp=.62, iris='ebano', z=.014, touca=None, idade=0, perfil=None, sobr=None, coque=True, brinco='ouro', larga=1.):
    """A head in profile looking to +x: k the height of a face from under the chin to the crown, (x, y) the ear. barba: its stone (comp: how long, 0.2 a short
    one); touca: a function (T, z) that sets what it wears. idade 0…1 cuts the lines of the years."""
    sobr = sobr or barba or cabelo
    with T.em(x, y, k, g, vira):
        if barba and comp > .3:                                        # (the long beard: strands, their ends in curls, then rows of curls up to the cheek)
            c = cv([(-.06, -.02), (.04, -.24), (.10, -.34), (.06, -.34 - comp * .5), (.05, -.34 - comp), (.24, -.40 - comp), (.45, -.36 - comp), (.47, -.34 - comp * .5), (.47, -.26), (.42, -.16), (.30, -.14), (.12, -.06)], 6)
            with T.corpo((c, .012 * k / .2, .14)):
                T.peca(c, barba, z - .001, .002, .03)
                with T.dentro(c):
                    m = max(2, int(comp / .15))
                    for i in range(m):
                        ya = -.36 - i * comp / m
                        for j in range(6): xa = .06 + j * .074; T.peca(fita([(xa + .01, ya + .02), (xa - .012, ya - comp / m * .35), (xa + .012, ya - comp / m * .75)], [.066, .070, .060]), barba, z, .003, .03, .0009)
                        for j in range(6): cacho(T, .065 + j * .076, ya - comp / m * .80, .040, barba, z + .001, 1 if j < 3 else -1, w=.20)
                    for i in range(3):
                        for j in range(6 - (i == 2)): cacho(T, .015 + j * .078 + i * .008 - (i == 0) * .0, -.14 - i * .085 - j * .018 * (2 - i), .043, barba, z + .0015, 1, w=.20)
        f = [(a * (larga if a > .1 else 1), b) for a, b in (perfil or PERFIL)]
        with T.corpo((cv(f, 6), .016 * k / .2, .20)):
            T.peca(cv(f, 6), pele, z, .003, .03)
            T.sombra(bola(.20, .19, .16, .10), '#5a2f1c', .25, .05, cv(f, 6)); T.sombra(bola(.20, -.03, .09, .07), '#e0703a', .22, .05, cv(f, 6))
            T.risco(ab([(.375, -.123), (.31, -.120), (.265, -.135)], 5), [.010, .016, .004], '#4a1d14', .9)       # (the mouth)
            T.risco(ab([(.42, -.028), (.375, -.012), (.365, .03), (.39, .062)], 5), [.008, .012, .004], RISCO, .7, .8)     # (the wing of the nose)
            for i in range(int(idade * 4 + .5)):
                T.risco(ab([(.06 - i * .01, .17 - i * .045), (-.01, .185 - i * .055), (-.05, .21 - i * .07)], 4), [.006, .008, .002], RISCO, .5,
                       .6) if i < 2 else T.risco(ab([(.18 + (i - 2) * .05, .40 + (i - 2) * .03), (.26 + (i - 2) * .02, .36 + (i - 2) * .05)], 4), [.004, .008, .004], RISCO, .5, .6)
            if idade > .3: T.risco(ab([(.35, .01), (.29, -.04), (.265, -.10)], 5), [.004, .010, .004], RISCO, .5, .6)
        olho(T, .205, .150, .098, .04, iris, z + .004, 'osso', abre=.46, olhar=(.22, .02), ir=.46)
        T.peca(fita([(.07, .235), (.16, .285), (.27, .275), (.335, .235)], [.022, .050, .055, .036]), sobr, z + .005, .003, .02, .0008)
        if barba:                                                       # (the moustache, the row that borders the cheek)
            T.peca(fita([(.395, -.058), (.31, -.085), (.235, -.15), (.20, -.21)], [.030, .050, .050, .016]), barba, z + .004, .003, .02, .0009)
            Q = ab([(-.03, .02), (.01, -.10), (.09, -.19), (.19, -.235), (.30, -.215), (.37, -.20)], 8); q, d, _ = anda(Q, n=8 if comp > .3 else 9)
            for i, e in enumerate(q): cacho(T, e[0], e[1] - (.0 if comp > .3 else .03), .043, barba, z + .003, 1, w=.20)
            if comp <= .3:
                for i, e in enumerate(q[2:]): cacho(T, e[0] - .01, e[1] - .10, .046, barba, z + .0025, 1, w=.20)
        T.peca(cv([(-.055, .02), (-.075, .10), (-.045, .165), (.010, .16), (.020, .10), (-.005, .05), (-.02, .0)], 6), pele, z + .005, .004, .02); T.risco(ab([(-.045, .11), (-.02, .14), (.0, .11), (-.015, .06)], 5), [.008, .012, .006], RISCO, .7, .8)
        if brinco: T.peca(mo.poe(cv([(0, 0), (-.035, -.05), (-.03, -.10), (0, -.12), (.03, -.10), (.035, -.05)], 5), -.02, -.01), brinco, z + .006, .003, .02, .0009)
        if cabelo and touca is None or cabelo and coque:                # (the hair: waves down the nape)
            for i in range(5): T.peca(fita([(-.10 - i * .055, .30 - i * .03), (-.13 - i * .058, .10), (-.12 - i * .060, -.10 - i * .012), (-.16 - i * .055, -.24)], [.07, .075, .075, .05]), cabelo, z + .003 - i * .0004, .004, .03, .0010)
            for i in range(5): cacho(T, -.155 - i * .058, -.27 + i * .004, .040, cabelo, z + .0045, -1, w=.2)
        if touca is None and cabelo:
            c = cv([(-.40, .10), (-.42, .30), (-.30, .52), (-.06, .64), (.16, .60), (.31, .43), (.29, .37), (.14, .40), (.0, .30), (-.06, .16)], 7)
            with T.corpo((c, .012 * k / .2, .10)):
                T.peca(c, cabelo, z + .003, .002, .02)
                with T.dentro(c):
                    for i in range(5): q = ab([(.32 - i * .03, .36 + i * .055), (.10 - i * .03, .43 + i * .045), (-.12 - i * .03, .33 + i * .06), (-.30 - i * .03, .10 + i * .07)], 8); T.risco(q, [.010, .018, .010], '#000000', .9, .7)
            T.peca(fita([(.335, .33), (.15, .375), (-.06, .30), (-.34, .10)], .055), 'ouro', z + .006, .003, .02)
        if touca: touca(T, z + .004)


def coroa_chifres(T, z, pares=3, base='ouro', alto=.62, topo='cornalina'):
    """The horned crown of a god or a guardian: a tall cap, its horns climbing in pairs to the front."""
    c = cv([(-.38, .20), (-.40, .42), (-.30, .36 + alto * .7), (-.10, .40 + alto), (.10, .38 + alto), (.27, .34 + alto * .7), (.34, .40), (.32, .30), (.10, .36), (-.10, .28)], 7)
    with T.corpo((c, .010, .12)):
        T.peca(c, 'osso', z, .003, .03)
        with T.dentro(c):
            for i in range(4): T.peca(fita([(.36, .345 + i * .16 + .0), (.10, .40 + i * .16), (-.14, .33 + i * .16), (-.42, .19 + i * .16)], .040), ('lapis', 'cornalina')[i % 2], z + .0015, .002, .02, .0009)
    for i in range(pares):
        b = .40 + i * alto * .24
        T.peca(fita([(-.36 + i * .05, b - .10), (-.16, b - .025 + .02), (.10, b + .03), (.30 - i * .03, b + .05), (.43 - i * .05, b + .16), (.38 - i * .05, b + .28)],
               [.055, .075, .085, .080, .055, .010]), base, z + .005 + i * .0006, .005, .035)
    T.peca(fita([(.345, .315), (.15, .365), (-.06, .29), (-.37, .135)], .065), base, z + .004, .003, .02)
    for j in range(7): q = ab([(.335, .32), (.15, .365), (-.06, .29), (-.36, .14)], 8)[j * 4]; T.peca(bola(q[0], q[1], .021), 'lapis' if j % 2 else topo or 'cornalina', z + .008, .002, .01, .0007)
    if topo: T.peca(cv([(-.08, .39 + alto), (-.02, .52 + alto), (.06, .39 + alto)], 5), topo, z + .001, .003, .02)


def elmo(T, z, metal='cobre', crista=None):
    """The copper helmet of a foot soldier: a smooth dome that comes to a point, its nape and its brow band."""
    c = cv([(-.40, .10), (-.41, .32), (-.30, .55), (-.10, .72), (.0, .82), (.06, .73), (.22, .58), (.33, .42), (.345, .33), (.12, .38), (-.05, .28), (-.10, .10), (-.12, -.14), (-.28, -.17), (-.38, -.10)], 7)
    with T.corpo((c, .016, .16)): T.peca(c, metal, z, .003, .03)
    T.risco(ab([(.0, .80), (-.06, .60), (-.20, .40), (-.26, .10)], 6), [.004, .014, .010, .004], RISCO, .7, .6)
    T.peca(fita([(.355, .345), (.14, .395), (-.045, .30), (-.10, .14), (-.115, -.12)], .050), 'ouro2' if metal == 'cobre' else 'cobre', z + .003, .003, .02)
    q, d, _ = anda(ab([(.34, .35), (.14, .395), (-.045, .30), (-.10, .14), (-.115, -.12)], 8), n=11); [T.tinta(bola(a, b, .011), RISCO, .9, .8) for a, b in q]
    T.peca(bola(.0, .84, .035, .045), metal, z + .001, .004, .02)


def braco(T, P, larg, pele=PELE, z=.016, manga=None, corte_=.5, bra=None, alto=.010, w0=None):
    """An arm along P (shoulder, elbow, wrist): the flesh with its swell, a sleeve over part of it, a bracelet."""
    c = fita(P, larg)
    with T.corpo((c, alto, max(larg) * .5)): T.peca(c, pele, z, .003, .02)
    q = ab(P, 10); n = len(q)
    if manga:
        k_ = int(n * corte_); w = np.interp(np.linspace(0, corte_, 4), np.linspace(0, 1, len(larg)), larg) * 1.18; T.peca(mo.fita(q[:k_], w, (1, 0)), manga, z + .003, .004, .02); d, N = normal(q)
        T.peca(mo.fita(q[k_ - 2:k_ + 1], w[-1] * 1.06, (0, 0)), 'ouro', z + .0045, .003, .01)
    if bra: i = int(n * .86); T.peca(mo.fita(q[i - 1:i + 2], larg[-1] * 1.26, (0, 0)), bra, z + .004, .003, .01)


def onda_garra(T, x, y, R, sent=1, corpo='turquesa', z=.012, espuma='osso', veios_='turquesa4', voltas=1.35):
    """A breaking wave: its back climbs, its lip rolls over and in on itself. It runs to +x (sent -1: to −x)."""
    with T.em(x, y, R, 0, sent < 0):
        e = mo.espiral(0, 0, 1., .16, pi, -voltas, 50); L = ab([(-3.1, -1.30), (-2.1, -1.0), (-1.32, -.62), (-1.02, -.22)], 8); P = np.vstack([L, e])
        ventre = ab([e[20], (.55, -.25), (.30, -.85), (.75, -1.25), (-.40, -1.42), (-1.9, -1.45), (-3.1, -1.34)], 8); c = np.vstack([L, e[:20], ventre]); T.peca(c, corpo, z - .002, .004, .4 * R)
        with T.dentro(c):
            for i, (o, w) in enumerate(((.34, .16), (.72, .20))): T.peca(fita([(-3.0, -1.30 - o * .3), (-1.9, -1.02 - o * .5), (-1.02 + o * .1, -.62 - o * .5), (-.78 + o * .45, -.05 - o * .4)], [.04, w, w, .03]), veios_, z, .003, .05)
        T.peca(mo.fita(P, np.interp(np.linspace(0, 1, len(P)), [0, .25, .5, .8, 1], [.05, .20, .30, .22, .12])), espuma, z + .003, .006, .13)
        T.risco(P[6:-8], [.02, .045, .045, .015], RISCO, .5, .55); T.peca(bola(0, 0, .17), espuma, z + .003, .005, .1)


TETO = 226 * 1024                                                     # (what the three files of a picture may weigh)


def grava(q, base, *_):
    """The bench's files, their quality lowered only as far as the weight asks."""
    import carta
    for qc, qr in ((82, 84), (80, 78), (78, 72), (76, 67), (74, 62), (70, 57), (66, 52), (62, 47), (56, 42)):
        b = GRAVA(q, base, qc, qr)
        if b <= TETO: break
    print(f'   ({qc}/{qr})', end=' '); return b


import carta
GRAVA = carta.grava; carta.grava = grava
