# obra: the plasterer's bench — the pieces of a POOR house made with the palaces' hand (planos/interiores-3-onda-b.md §5.2; the front B5, D-1543): lime over mud,
# raw clay, split wood, soot, and colours made of earth. No sculpture and no oven: such a piece is a few plain solids, its edges rounded by the palm, and all its richness
# is what was painted and what the years did — so every face is a wall of its own (afresco.Mural: the brush, the cracks, the worn places, the relief of the coat), in
# metres, and the shapes say, face by face, which wall they wear. Seconds, where a sculpture takes minutes.
#   A = Atlas('cama', 1024, 1024, 620)                     # a set of pictures, at so many points a metre
#   M = A.poe('frente', cal(1.7, .6, A.ppm, seed=3)); M.chapa(…)        # a wall in it; what is painted on it is painted in its own metres, y up
#   q = bloco((-.85, 0, -.4), (.85, .67, .4), .04, dict(Z='frente', Y='tampo', x='lado', X='lado'))        # a solid: a list of leaves
#   guarda(P, A, {'cama-altar': (perto, longe, anc)})      # into the people's pack (pacote.Pacote(povo, 'casa')): each level the leaves of its solid
# A level is made by calling the same function with d = 1 (near) and d = 0 (far): the same solids with fewer cells, never a decimation — the outline stays.
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, 'povos')]
from scipy import ndimage as nd
from relevo import Folha, borra, hexa, lin, ruido, srgb, suave, horizonte
from afresco import Mural, rumo, veios
import motivos as mo

TAU = 2 * math.pi; F32 = np.float32
# (the earths: what a street's painter has in his pots. The blue is the Nile's own, fired from sand and copper)
CAL, BARRO, ALMAGRE, OCRE, FULIGEM, AZUL, VERDE, OSSO = '#e4dac4', '#b08a5e', '#8c3a28', '#c08c42', '#2b2019', '#3d7488', '#6d7a4c', '#efe6d2'


# ------------------------------ the stuffs: a wall of each ------------------------------
def cal(w, h, ppm, seed=1, cor=CAL, velho=.5, mao=1.0, ss=2, sujo=.22, anos=True):
    """Lime over mud: forty thin coats, the wide brush crossing itself, the palm's slow swell under it, hair cracks, yellower where it is old. (anos=False: what is painted on it comes first, then its years: M.anos())"""
    M = Mural(w, h, ppm, cor, ss=ss, seed=seed); px = M.px; n = ruido(M.ny, M.nx, .26 * px, seed + 3, 4); m = ruido(M.ny, M.nx, .035 * px, seed + 5, 3); b = M.pincel(.05, .35) * .6 + M.pincel(.045, 1.9) * .5
    M.c *= (1 + b * .055 + n * .075 + m * .035)[..., None]; M.c *= (1 - np.clip(n, 0, 1)[..., None] * np.array([.02, .06, .16], F32) * velho); M.z += (ruido(M.ny, M.nx, .16 * px, seed + 7, 3) * .0030 * mao + b * .00030 + m * .0007).astype(F32); M.r = np.clip(.86 + b * .05, .5, 1).astype(F32); M.alma = np.broadcast_to(lin(hexa('#cdbb98')), M.c.shape).copy(); M._velho, M._sujo = velho, sujo
    return M.anos() if anos else M


def _anos(M): return M.tempo(trincas=.42 * M._velho, gasto=.30 * M._velho, sujo=M._sujo, passo=.42)
Mural.anos = _anos


def barro(w, h, ppm, seed=1, cor=BARRO, palha=1.0, ss=2):
    """Clay and chopped straw, smoothed wet: the straws show, the drying cracked it."""
    M = Mural(w, h, ppm, cor, ss=ss, seed=seed); px = M.px; r = np.random.default_rng(seed + 11); n = ruido(M.ny, M.nx, .18 * px, seed, 5); g = ruido(M.ny, M.nx, .006 * px, seed + 2, 2); M.c *= (1 + n * .20 + g * .10)[..., None]; M.z += (n * .0022 + g * .0004).astype(F32); M.r[:] = .92
    k = int(w * h * 900 * palha); P = [(r.uniform(0, w), r.uniform(0, h), r.uniform(0, 3.14), r.uniform(.006, .020)) for _ in range(k)]
    for i, cr in ((0, '#d8bd86'), (1, '#8a6a42')): q = M.mascara(lambda c, p: [c.drawPath(mo.fita([(x, y), (x + math.cos(a) * L, y + math.sin(a) * L)], .0016), p) for x, y, a, L in P[i::2]]); M.pinta(q, cr, .55); M.z += q * .0005 * (1 - 2 * i)
    t = veios(M.ny, M.nx, .20 * px, seed + 9, .010, 2, .9, ((1., 1.), (.5, .6)), .55); M.c *= (1 - t * .55)[..., None]; M.z -= t * .0014; return M


def lenho(w, h, ppm, seed=1, clara='#8c6440', escura='#4a2f1c', ao='x', velho=.5, nos=2, ss=2, fuligem=0.0):
    """Split wood, never planed smooth: its fibre along x or along y, a knot or two that bend it, checks that opened as it dried, its edges rubbed pale."""
    M = Mural(w, h, ppm, clara, ss=ss, seed=seed); px = M.px; r = np.random.default_rng(seed + 21); X, Y = np.meshgrid((np.arange(M.nx) + .5) / M.px, (M.ny - np.arange(M.ny) - .5) / M.py); L, C = (X, Y) if ao == 'x' else (Y, X); Lm, Cm = (w, h) if ao == 'x' else (h, w); d = np.zeros_like(X); no = np.zeros_like(X)
    for _ in range(nos): a, b, s = r.uniform(.08, .92) * Lm, r.uniform(.18, .82) * Cm, r.uniform(.010, .018); q = np.hypot((L - a) / 2.6, C - b); d += np.sign(C - b) * s * np.exp(-(q / (s * 2.4)) ** 2) * .9; no = np.maximum(no, np.exp(-(q / (s * .62)) ** 4))
    U = C + d + .010 * np.sin(L * 2.1 + seed) + .004 * np.sin(L * 5.3 + seed * 2); T = rng_linhas(U, .0052, seed) * .55 + rng_linhas(U, .0016, seed + 1) * .30 + rng_linhas(U, .017, seed + 2) * .55; F_ = rumo(M.ny, M.nx, .055 * px, .0011 * px, 0 if ao == 'x' else math.pi / 2, seed + 4) * .5
    k = np.clip(.46 + T * .42 + F_ * .35, 0, 1); M.c = (lin(hexa(escura)) + (lin(hexa(clara)) - lin(hexa(escura))) * k[..., None]).astype(F32); M.c *= (1 - no * .62)[..., None]; M.c *= (1 + ruido(M.ny, M.nx, .2 * px, seed + 6, 3) * .14)[..., None]; M.z += ((T * .00055 + F_ * .00030) - no * .0010).astype(F32); M.r = np.clip(.66 + (1 - k) * .16, .3, 1).astype(F32)
    for _ in range(int(1 + 2.4 * velho * Lm)):  # (the checks)
        a, b, c_ = r.uniform(0, .8) * Lm, r.uniform(.08, .92) * Cm, r.uniform(.10, .42) * Lm; P = [(a + c_ * t, b + .0035 * math.sin(t * 6 + a * 9)) for t in np.linspace(0, 1, 9)]; P = P if ao == 'x' else [(y, x) for x, y in P]; q = M.mascara(lambda c, p: c.drawPath(mo.fita(P, [.0004, .0024 * r.uniform(.6, 1.3), .0016, .0003]), p)); M.pinta(q, '#1d130b', .85); M.z -= q * .0020
    g = M.beira(.012); M.c *= (1 + g * .20 * velho)[..., None]; M.r -= g * .08
    if fuligem: M.c *= (1 - fuligem * np.clip(.62 + ruido(M.ny, M.nx, .3 * px, seed + 8, 3) * .5, 0, 1))[..., None]
    M.alma = M.c.copy(); return M


_L = {}
def rng_linhas(U, passo, seed):
    """Lines of the wood read across it: a noise of one dimension, −1..1, a step every passo metres."""
    if seed not in _L: _L[seed] = np.random.default_rng(seed * 7 + 5).uniform(-1, 1, 4096)
    x = U / passo + 700; i = np.floor(x).astype(np.int64); f = x - i; f = f * f * (3 - 2 * f); t = _L[seed]; return (t[i % 4096] * (1 - f) + t[(i + 1) % 4096] * f).astype(F32)


def _beira(M, larg=.012):
    """0..1 toward the four edges of a wall: where a solid's corner takes the hand and the hip."""
    x = (np.arange(M.nx) + .5) / M.px; y = (np.arange(M.ny) + .5) / M.py; d = np.minimum(np.minimum(x, M.w - x)[None], np.minimum(y, M.h - y)[:, None]); return np.clip(1 - d / larg, 0, 1).astype(F32) ** 1.5
Mural.beira = _beira


def _fumo(M, x, y, rx, ry, k=.7, seed=0, sobe=1.0):
    """Soot on a wall over a fire at (x, y): it climbs (sobe times ry above, a third of it below), never with an edge."""
    X = (np.arange(M.nx) + .5) / M.px - x; Y = (M.ny - np.arange(M.ny) - .5) / M.py - y; q = np.hypot(X[None] / rx, np.where(Y > 0, Y / (ry * sobe), Y / (ry * .35))[:, None]); n = ruido(M.ny, M.nx, .09 * M.px, seed + 51, 4); a = np.clip(1 - q + n * .28, 0, 1); a = a * a * (3 - 2 * a) * k
    M.c = (M.c * (1 - a[..., None]) + lin(hexa(FULIGEM)) * .55 * a[..., None]).astype(F32); M.r = np.clip(M.r + a * .1, 0, 1); return M
Mural.fumo = _fumo


def _lasca(M, larg=.02, seed=0, k=.45, cor=None, poupa=None):
    """The lime broken: bites at the edges, where hips and jars knock (larg: how deep), a few scabs on its face (k: how many); the mud under it, with its own broken lip. poupa: a mask of what the family has always mended."""
    x = (np.arange(M.nx) + .5) / M.px; y = (np.arange(M.ny) + .5) / M.py; d = np.minimum(np.minimum(x, M.w - x)[None], np.minimum(y, M.h - y)[:, None]); f = ruido(M.ny, M.nx, .022 * M.px, seed + 61, 4); g = ruido(M.ny, M.nx, .13 * M.px, seed + 62, 2); m = (d < larg * np.clip((g + .30 * f - .62 + k) * 2.6, 0, 1.7)) | (f + .55 * g > 1.72 - k)
    if poupa is not None: m &= poupa < .3
    m = nd.gaussian_filter(m.astype(F32), .7); b = np.clip(nd.gaussian_filter(m, .0035 * M.px) * 2, 0, 1) * (1 - m)
    c = lin(hexa(cor or BARRO)) * (1 + ruido(M.ny, M.nx, .02 * M.px, seed + 63, 3)[..., None] * .22); M.c = (M.c + (c - M.c) * m[..., None]).astype(F32); M.c *= (1 + b * .10)[..., None]; M.z -= m * .0030; M.r += (.93 - M.r) * m; return M
Mural.lasca = _lasca


def _risco(M, pts, w, cor, k=1.0, seco=.25, seed=0, liso=True):
    """A painter's line through points, smooth unless told; w: a width or widths along it."""
    P = mo.curva(np.asarray(pts, float), 10) if liso and len(pts) > 2 else np.asarray(pts, float); q = M.mascara(lambda c, p: c.drawPath(mo.fita(P, w), p)); return M.tinta(q, cor, k, seco)
def _tinta(M, m, cor, k=1.0, seco=.22, relevo=.00030):
    """Earth laid on lime with a hair brush: thin where the brush ran dry, its edge a hair proud."""
    if not m.any(): return M
    b = M.pincel(.030, .62) * .55 + M.pincel(.014, .90) * .28; a = np.clip(m * k * (1 - seco * np.clip(.35 + b, 0, 1.4)), 0, 1); col = lin(hexa(cor)) * (1 + b * .16)[..., None]; M.c = (M.c + (np.clip(col, 0, 1) - M.c) * a[..., None]).astype(F32); M.z += (m * relevo).astype(F32); M.r += (.80 - M.r) * a * .6; return M
def _forma(M, pts, cor, k=1.0, linha=None, w=.0045, suave_=True, seco=.18):
    """A closed shape of one earth, its outline drawn after with a darker one."""
    P = mo.curva(np.asarray(pts, float), 8, True) if suave_ else np.asarray(pts, float); M.tinta(M.mascara(lambda c, p: c.drawPath(mo.via(P, True), p)), cor, k, seco)
    if linha: M.tinta(M.mascara(lambda c, p: c.drawPath(mo.via(P, True), mo.traca(p, w))), linha, .92, .2)
    return M
Mural.risco, Mural.tinta, Mural.forma = _risco, _tinta, _forma


def recorte(M, x0, y0, w, h):
    """A window of a wall at whole pixels, metres (x0, y0) its lower left: (the window, a wall of its own; where its corner fell; its rows and columns)."""
    s = M.ss; i0, W = int(round(x0 * M.px / s)), int(round(w * M.px / s)); H = int(round(h * M.py / s)); j0 = M.H - int(round(y0 * M.py / s)) - H; g = (slice(j0 * s, (j0 + H) * s), slice(i0 * s, (i0 + W) * s)); N = Mural(W * s / M.px, H * s / M.py, M.px / s, ss=s, seed=M.seed, W=W, H=H)
    for k in ('z', 'c', 'r', 'm', 'alma'): setattr(N, k, getattr(M, k)[g].copy())
    return N, (i0 * s / M.px, (M.H - j0 - H) * s / M.py), g
def cola(M, N, g):
    """The window back in its wall."""
    for k in ('z', 'c', 'r', 'm'): getattr(M, k)[g] = getattr(N, k)
def pintado(M, z0, k=.08, sombra=.45, linha='#5a3a26'):
    """What was laid in relief (figures, over a sheet whose own face z0 was put aside) becomes paint: its hollows are strokes of shade, its rim a thin brown line, a hair of its height stays."""
    q = (M.z > .0010).astype(F32); f = M.fundos(.006) * q; M.c *= (1 - sombra * f)[..., None]; r = max(1, int(round(.0016 * M.px))); g = nd.gaussian_filter(nd.grey_dilation(q, size=(2 * r + 1, 2 * r + 1)), .5) * (1 - q) * np.clip(.80 + M.pincel(.05, .9) * .4, 0, 1); M.c += (lin(hexa(linha)) - M.c) * (g * .62)[..., None]
    M.z = (z0 + M.z * k).astype(F32); return M


# ------------------------------ the sheet ------------------------------
class Atlas:
    """The walls of a set packed into one picture W × H, at ppm points a metre: rows of them, the tallest first, each with a border of its own edge."""
    def __init__(s, nome, W, H, ppm): s.nome, s.W, s.H, s.ppm, s.M, s.em = nome, W, H, ppm, {}, None
    def poe(s, nome, M): assert nome not in s.M, nome; s.M[nome] = M; return M
    def __getitem__(s, k): return s.M[k]
    def arruma(s, pad=4):
        s.em = {}; livre = [(0, 0, s.W, s.H)]
        for n, M in sorted(s.M.items(), key=lambda q: (-(q[1].W + 8) * (q[1].H + 8), q[0])):
            w, h = M.W + 2 * pad, M.H + 2 * pad; c = [(min(r[2] - w, r[3] - h), r[1], r[0]) for r in livre if r[2] >= w and r[3] >= h]; assert c, '%s: «%s» (%d × %d) não cabe em %d × %d; livres: %s' % (s.nome, n, M.W, M.H, s.W, s.H, sorted(((r[2], r[3]) for r in livre), reverse=True)[:5])
            _, y, x = min(c); s.em[n] = (x + pad, y + pad); novo = []
            for a, b, W, H in livre:
                if x >= a + W or x + w <= a or y >= b + H or y + h <= b: novo.append((a, b, W, H)); continue
                novo += [r for r in ((a, b, x - a, H), (x + w, b, a + W - x - w, H), (a, b, W, y - b), (a, y + h, W, b + H - y - h)) if r[2] > 0 and r[3] > 0]
            novo = sorted(set(novo)); livre = [r for r in novo if not any(q != r and q[0] <= r[0] and q[1] <= r[1] and q[0] + q[2] >= r[0] + r[2] and q[1] + q[3] >= r[1] + r[3] for q in novo)]
        return sum(M.W * M.H for M in s.M.values()) / (s.W * s.H)
    def uv(s, nome, xy):
        """Metres of a wall → the picture's (0..1, v = 0 at its foot)."""
        M = s.M[nome]; x, y = s.em[nome]; xy = np.asarray(xy, float); u = (x + np.clip(xy[:, 0] / M.w, 0, 1) * M.W) / s.W; v = 1 - (y + M.H - np.clip(xy[:, 1] / M.h, 0, 1) * M.H) / s.H; return np.stack([u, v], 1)
    def figuras(s, forca=1.0, pad=4):
        if s.em is None: s.arruma(pad)
        a = np.full((s.H, s.W, 3), .5, F32); n = np.zeros((s.H, s.W, 3), F32); n[..., 2] = 1; o = np.ones((s.H, s.W, 3), F32); o[..., 2] = 0; o[..., 1] = .85; feito = np.zeros((s.H, s.W), bool)
        for k, M in s.M.items():
            A, N, O = M.assa(forca); x, y = s.em[k]; ys, xs = np.clip(np.arange(-pad, M.H + pad), 0, M.H - 1), np.clip(np.arange(-pad, M.W + pad), 0, M.W - 1); g = (slice(y - pad, y + M.H + pad), slice(x - pad, x + M.W + pad)); q = np.ix_(ys, xs); a[g], n[g], o[g] = A[q], N[q], O[q]; feito[g] = True
        if feito.any(): a[~feito] = a[feito].mean(0)
        return a, n, o


# ------------------------------ the shapes: leaves that wear a wall ------------------------------
# (a leaf: (V, N, name of its wall, metres in it, F). M: 4 × 4)
def mat(x=0.0, y=0.0, z=0.0, ry=0.0, rx=0.0, rz=0.0, s=1.0):
    c, d = math.cos(ry), math.sin(ry); Y = np.array([[c, 0, d], [0, 1, 0], [-d, 0, c]]); c, d = math.cos(rx), math.sin(rx); X = np.array([[1, 0, 0], [0, c, -d], [0, d, c]]); c, d = math.cos(rz), math.sin(rz); Z = np.array([[c, -d, 0], [d, c, 0], [0, 0, 1]]); M = np.eye(4); M[:3, :3] = Y @ X @ Z * s; M[:3, 3] = (x, y, z); return M
def move(L, *a, **k):
    M = a[0] if a and np.ndim(a[0]) == 2 else mat(*a, **k); R = M[:3, :3]; out = []
    for V, N, n, uv, F in L: Q = N @ R.T; out.append((V @ R.T + M[:3, 3], Q / np.maximum(np.linalg.norm(Q, axis=1, keepdims=True), 1e-9), n, uv, F))
    return out


def rede(G, nome, UV, vira=False, N=None):
    """A grid of points (ny + 1, nx + 1, 3), its rows going up as its wall's do: a leaf with smooth normals. vira: seen from behind it."""
    G = np.asarray(G, float); h, w = G.shape[:2]; i = np.arange(h * w).reshape(h, w); a, b, c, d = i[:-1, :-1].ravel(), i[:-1, 1:].ravel(), i[1:, 1:].ravel(), i[1:, :-1].ravel(); F = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]); V = G.reshape(-1, 3)
    if vira: F = F[:, ::-1]
    f = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); bom = np.linalg.norm(f, axis=1) > 1e-12; F, f = F[bom], f[bom]
    if N is None:
        N = np.zeros_like(V)
        for k in range(3): np.add.at(N, F[:, k], f)
        # (points in the same place share their light: the seam of a round thing, the tip of a cone)
        _, inv = np.unique(np.round(V / 1e-5).astype(np.int64), axis=0, return_inverse=True); inv = inv.ravel(); S = np.zeros((inv.max() + 1, 3)); np.add.at(S, inv, N); N = S[inv]
    else: N = np.asarray(N, float).reshape(-1, 3)
    N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); return [(V, N, nome, np.asarray(UV, float).reshape(-1, 2), F)]


def placa(nome, w, h, nx=1, ny=1, x=0.0, y=0.0, z=0.0, ex=0.0, ey=0.0, f=None):
    """A wall alone, facing +Z: its foot at y, its middle at x; ex, ey: where in the wall it begins; f(X, Y): how far out each point is."""
    X, Y = np.meshgrid(np.linspace(0, w, nx + 1), np.linspace(0, h, ny + 1)); Z = f(X, Y) if f else 0 * X; return rede(np.stack([X - w / 2 + x, Y + y, Z + z], -1), nome, np.stack([X + ex, Y + ey], -1))


def onda3(seed, amp, f=1.0):
    r = np.random.default_rng(seed * 97 + 3); K = r.uniform(-1, 1, (4, 3)) * 9 * f; p = r.uniform(0, TAU, 4); w = 1 / (1 + .4 * np.arange(4)); return lambda P: amp * (np.sin(P @ K.T + p) * w).sum(-1) / w.sum()


def bloco(lo, hi, r, veste, n=(2, 2, 2), arco=3, amp=0.0, seed=0, em=None):
    """A block smoothed by hand, its edges round r wide. veste: {face: wall}: 'x','X' its left and right, 'y','Y' under and top, 'z','Z' back and front — only these are made.
    Each wall is read from its lower left corner as one stands before that face (em: {face: (dx, dy)} elsewhere); amp: how far the palm left it out of true."""
    lo, hi = np.asarray(lo, float), np.asarray(hi, float); S = hi - lo; r = min(r, S.min() * .49); w = onda3(seed, amp) if amp else None; em = em or {}; out = []
    def eixo(a):
        if not arco: return np.linspace(lo[a], hi[a], n[a] + 1)   # (arco = 0, far away: a plain box, two triangles a face)
        e = r * (1 - np.cos(np.pi / 2 * np.arange(arco + 1) / arco)); return np.concatenate([lo[a] + e, lo[a] + r + (S[a] - 2 * r) * np.arange(1, n[a]) / n[a], hi[a] - e[::-1]])
    E = [eixo(a) for a in range(3)]
    for fc, nome in veste.items():
        a = 'xyz'.index(fc.lower()); s = fc.isupper(); b1, b2 = {0: (2, 1), 1: (0, 2), 2: (0, 1)}[a]; U, W = np.meshgrid(E[b1], E[b2]); Q = np.zeros((*U.shape, 3)); Q[..., a] = hi[a] if s else lo[a]; Q[..., b1] = U; Q[..., b2] = W
        c = np.clip(Q, lo + r, hi - r); d = Q - c; L = np.linalg.norm(d, axis=-1, keepdims=True); u = np.where(L > 1e-9, d / np.maximum(L, 1e-9), 0); P = c + u * r
        if not arco: P = Q; u = np.zeros_like(Q); u[..., a] = 1 if s else -1
        if w is not None: P = P + u * ((w(P) - amp) * (P[..., 1] > lo[1] + 1e-6))[..., None]; P = np.clip(P, lo, hi)
        q = P
        uu = {'x': q[..., 2] - lo[2], 'X': hi[2] - q[..., 2], 'y': q[..., 0] - lo[0], 'Y': q[..., 0] - lo[0], 'z': hi[0] - q[..., 0], 'Z': q[..., 0] - lo[0]}[fc]; vv = {'x': q[..., 1] - lo[1], 'X': q[..., 1] - lo[1], 'y': q[..., 2] - lo[2], 'Y': hi[2] - q[..., 2], 'z': q[..., 1] - lo[1], 'Z': q[..., 1] - lo[1]}[fc]; dx, dy = em.get(fc, (0, 0))
        # (which way the grid turns: its first row and column as they lie on the face)
        g = rede(P, nome, np.stack([uu + dx, vv + dy], -1), vira=fc in ('X', 'Y', 'z'), N=u if w is None else None); out += g
    return out


def torno(perfil, lados, nome, x=0.0, z=0.0, y=0.0, a0=0.0, a1=TAU, volta=None, sobe=None, oval=1.0, ey=0.0):
    """A thing turned: [(height, radius)…]; its wall wound round it (volta metres of it for the whole turn; sobe: how much of its height the profile takes)."""
    P = np.asarray(perfil, float); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); A = np.linspace(a0, a1, lados + 1); R, H = P[:, 1][:, None], P[:, 0][:, None]; G = np.stack([np.sin(A)[None] * R + x, np.broadcast_to(H + y, (len(P), lados + 1)), np.cos(A)[None] * R * oval + z], -1)
    volta = volta or (a1 - a0) * P[:, 1].max(); U = np.broadcast_to((A - a0)[None] / (a1 - a0) * volta, (len(P), lados + 1)); W = np.broadcast_to((s / s[-1] * (sobe or s[-1]) + ey)[:, None], U.shape); return rede(G, nome, np.stack([U, W], -1))


def varre(pts, r, lados, nome, volta=None, oval=1.0, tampa=True, comeca=0.0):
    """A round thing along a line: r a radius, or one for each point; the wall's height runs along it."""
    P = np.asarray(pts, float); r = np.broadcast_to(np.asarray(r, float), (len(P),)); T = np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9); u = np.cross(T[0], (0, 0, 1) if abs(T[0][2]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); A = np.linspace(0, TAU, lados + 1); G = []
    for p, t, k in zip(P, T, r): u = u - t * (u @ t); u /= np.linalg.norm(u); v = np.cross(t, u); G.append(p + k * (np.cos(A)[:, None] * u + np.sin(A)[:, None] * v * oval))
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]) + comeca; volta = volta or TAU * r.max(); UV = np.stack([np.broadcast_to(A / TAU * volta, (len(P), lados + 1)), np.broadcast_to(s[:, None], (len(P), lados + 1))], -1); out = rede(np.array(G), nome, UV)
    if tampa:
        for k, sg in ((0, -1), (-1, 1)):
            if r[k] < 1e-4: continue
            q = G[k][:-1]; m = len(q); V = np.vstack([q, P[k][None]]); N = np.broadcast_to(T[k] * sg, V.shape); F = np.array([(i, (i + 1) % m, m) for i in range(m)]); F = F if sg > 0 else F[:, ::-1]; out.append((V, N, nome, np.stack([V[:, 0] * 0 + volta * .5 + (V - P[k]) @ u, V[:, 0] * 0 + s[k] + (V - P[k]) @ np.cross(T[k], u)], 1), F))
    return out


def bola(c, raio, nome, lados=10, nv=6, em=(0.0, 0.0), tam=None):
    """A round thing: raio (rx, ry, rz); its wall over it, front in the middle of the wall."""
    rx, ry, rz = np.broadcast_to(np.asarray(raio, float), (3,)); A = np.linspace(-math.pi, math.pi, lados + 1); B = np.linspace(-math.pi / 2, math.pi / 2, nv + 1); a, b = np.meshgrid(A, B); u = np.stack([np.sin(a) * np.cos(b), np.sin(b), np.cos(a) * np.cos(b)], -1); G = u * (rx, ry, rz) + np.asarray(c, float); N = u / np.array([rx, ry, rz]); w, h = tam or (TAU * max(rx, rz), math.pi * ry); return rede(G, nome, np.stack([(a / TAU + .5) * w + em[0], (b / math.pi + .5) * h + em[1]], -1), N=N)


def figura(pts, nome, z=0.0, esp=0.0, em=(0.0, 0.0), beira=None):
    """A flat shape cut out, facing +Z, fanned from its middle (a star shape); esp: its thickness toward the back, its rim made."""
    P = np.asarray(pts, float); a = np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]); P = P if a > 0 else P[::-1]; m = len(P); c = P.mean(0); V = np.vstack([np.c_[P, np.full(m, z)], [[c[0], c[1], z]]]); F = np.array([(i, (i + 1) % m, m) for i in range(m)]); out = [(V, np.tile([0, 0, 1.0], (m + 1, 1)), nome, V[:, :2] + em, F)]
    if esp:
        for i in range(m):
            p, q = P[i], P[(i + 1) % m]; d = q - p; n = np.array([d[1], -d[0], 0]); L = np.linalg.norm(n)
            if L < 1e-9: continue
            V = np.array([[*p, z], [*q, z], [*q, z - esp], [*p, z - esp]]); out.append((V, np.tile(n / L, (4, 1)), nome, np.array([p, q, q - n[:2] / L * esp * .5, p - n[:2] / L * esp * .5]) + em, np.array([(0, 2, 1), (0, 3, 2)])))
    return out


def junta(L, A):
    """The leaves of a level, whichever wall each wears, in one: (V, N, UV, F)."""
    V, N, U, F, k = [], [], [], [], 0
    for v, n, nome, uv, f in L: V.append(v); N.append(n); U.append(A.uv(nome, uv)); F.append(np.asarray(f) + k); k += len(v)
    return np.concatenate(V), np.concatenate(N), np.concatenate(U), np.concatenate(F)


def tri(L): return sum(len(f) for *_, f in L)


def veste(P, A, modelos, q=None, heroi=False):
    """A set into the pack: its pictures, and each model {name: (fn(d) → leaves, anchors[, duplo])}, near and far. q: the pictures' qualities."""
    A.arruma(); P.tex(A.nome, *A.figuras(), heroi=heroi, q=q or dict(a=62, n=('webp', 46), o=58), leve=True); conta = {}
    for nome, x in modelos.items():
        fn, anc, *mais = x; perto = fn(1); L = [junta(perto, A)]
        if tri(perto) > 260: longe = fn(0); L.append(junta(longe, A)); assert tri(longe) <= .3 * tri(perto) + 60, '%s: de longe %d de %d' % (nome, tri(longe), tri(perto))
        P.modelo(nome, A.nome, L, anc, duplo=bool(mais and mais[0])); conta[nome] = [tri(perto)] + ([tri(longe)] if len(L) > 1 else [])
    return conta
