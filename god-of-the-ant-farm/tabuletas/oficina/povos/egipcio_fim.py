# egipcio_fim: the one finish of every Egyptian tablet, face, frame and back — clean flat colour, no flake anywhere, half the smoke in the hollows, a warm leaf —
# and the one way of saving them (never over what a page may carry). Every file of this people takes its `acaba` from here; importing it sets carta.grava.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from carta import *
import carta

FOLHA_QUENTE, METAL = '#fdba54', .62                                 # (the leaf as the eye wants it by lamplight: never green in its shade; and so thin that its bole still colours it)
_grava0 = carta.grava


def _alisa(F, i, red, omb):
    """The dome of a mass drawn anew without the creases its outline leaves in it (the engine rounds by the distance to the nearest edge)."""
    m = F.ids == i; ys, xs = np.where(m.any(1))[0], np.where(m.any(0))[0]
    if len(ys) < 4 or len(xs) < 4: return
    q = (slice(max(0, ys[0] - 2), ys[-1] + 3), slice(max(0, xs[0] - 2), xs[-1] + 3)); m = m[q]; d = nd.distance_transform_edt(np.pad(m, 1), sampling=(1 / F.py, 1 / F.px))[1:-1, 1:-1]
    s = red * np.sqrt(np.maximum(1 - (1 - np.clip(d / omb, 0, 1)) ** 2, 0)); e = min(omb, d.max()) * F.px * .30; w = nd.gaussian_filter(m.astype(np.float32), e)
    b = nd.gaussian_filter((s * m).astype(np.float32), e) / np.maximum(w, 1e-3); k = np.clip(d / (omb * .55), 0, 1); F.z[q] += np.where(m, (b - s) * k, 0)


def _incha(F, montes):
    """The swellings with no edge (a cheek, a muscle, a hollow): each lifts only the shape it was laid on."""
    X = (np.arange(F.nx) + .5) / F.px; Y = F.h - (np.arange(F.ny) + .5) / F.py
    for x, y, r, ry, g, h, i in montes:
        R = 2.4 * max(r, ry); a = np.where(abs(X - x) < R)[0]; b = np.where(abs(Y - y) < R)[0]
        if not len(a) or not len(b): continue
        q = (slice(b[0], b[-1] + 1), slice(a[0], a[-1] + 1)); dx, dy = X[q[1]][None] - x, Y[q[0]][:, None] - y
        u, v = (dx * cos(g) + dy * sin(g)) / r, (dy * cos(g) - dx * sin(g)) / ry; F.z[q] += np.where(F.ids[q] == i, h * np.exp(-1.6 * (u * u + v * v)), 0)


def acaba(T, *_, viva=1.14, seda=.05, sombra=.62, corte=.0011, raios=(.003, .008, .022, .05), **__):
    """Flat clean colour, a firm cut, a breath of dust in the cuts, no wear at all; gold that stays warm in its shade. (What else a hand asks of a finish is not heard.)"""
    niv, red, omb = T.niv, T.red, T.omb; F = T.folha(vario=seda, mao=.00028, corte=corte)
    for i in getattr(T, 'macios', []): _alisa(F, i, red[i], omb[i])
    _incha(F, getattr(T, 'montes', [])); F.gasta('#6d5f4c', .10, .10); F.c = np.clip(F.c, 0, .80); a, n, o = F.assa(forca=.92, raios=raios)
    o[..., 0] = 1 - (1 - o[..., 0]) * sombra; c = a.mean(-1, keepdims=True); a = np.clip(c + (a - c) * viva, 0, 1); m = o[..., 2:3]
    q = lin(a) * (lin(hexa(FOLHA_QUENTE)) / lin(hexa(FOLHA_OURO))) * 1.04 * np.array([1, .86, .62]) ** ((1 - o[..., :1]) * 2.4)
    a = np.where(m > .5, srgb(np.clip(q, 0, 1)), a).astype(np.float32); o[..., 2] *= METAL
    return [a, n, o, F.z.reshape(F.H, F.ss, F.W, F.ss).mean((1, 3))]


def grava(q, base, *_, teto=228 * 1024):
    """The three files at the best quality that fits under a picture's ceiling (the finest pictures weigh the most)."""
    for a, b in ((84, 86), (83, 80), (82, 74), (80, 68), (78, 62), (74, 55), (68, 48)):
        n = _grava0(q, base, a, b)
        if n <= teto: break
    return n


carta.grava = grava


# ------------------------------ the marks ------------------------------
def _arco(x, y, r, a, b, n=9): return [(x + r * cos(a + (b - a) * i / (n - 1)), y + r * sin(a + (b - a) * i / (n - 1))) for i in range(n)]


# Eight invented marks, within ±.35 of their middle: little things and movements, nobody's letters (no strokes that meet as in an A, a T, an L or an E).
MARCAS = [[_arco(0, .17, .13, 0, 2 * pi, 14), [(-.32, -.22), (-.16, -.10), (0, -.22), (.16, -.10), (.32, -.22)]],
    [_arco(0, .06, .27, pi * 1.05, pi * 1.95), _arco(0, .16, .045, 0, 2 * pi, 8)],
    [[(.30 * (1 - t / 16) * cos(t * .75), .30 * (1 - t / 16) * sin(t * .75)) for t in range(15)]],
    [[(0, .34), (.20, .08), (0, -.18), (-.20, .08), (0, .34)], _arco(0, -.32, .035, 0, 2 * pi, 8)],
    [_arco(0, .20, .05, 0, 2 * pi, 8), _arco(-.20, -.14, .05, 0, 2 * pi, 8), _arco(.20, -.14, .05, 0, 2 * pi, 8)],
    [[(-.32, .10), (-.16, .22), (0, .10), (.16, .22), (.32, .10)], [(-.32, -.16), (-.16, -.04), (0, -.16), (.16, -.04), (.32, -.16)]],
    [_arco(0, -.16, .28, 0, pi), _arco(0, -.16, .13, 0, pi)],
    [[(-.30, .02), (-.08, .16), (.14, .10), (.30, .26)], [(-.30, -.20), (-.08, -.06), (.14, -.12), (.30, .04)]]]


def limpo(*M, passo=420):
    """Limbs (P, W) of half the widths W to each side of their ways P, melted into one clean outline: no line of their own shows where they bend hard or cross."""
    from skimage.measure import find_contours
    C = []
    for P, W in M:
        P = np.asarray(P, float); u = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; v = np.linspace(0, u[-1], 180); C.append(np.stack([np.interp(v, u, q) for q in (*P.T, np.asarray(W, float) / 2)], 1))
    C = np.concatenate(C); r = C[:, 2].max() * 1.15; x0, y0, x1, y1 = C[:, 0].min() - r, C[:, 1].min() - r, C[:, 0].max() + r, C[:, 1].max() + r; d = max(x1 - x0, y1 - y0) / passo
    X, Y = np.meshgrid(np.arange(x0, x1, d, np.float32), np.arange(y0, y1, d, np.float32)); F = np.full(X.shape, -9e9, np.float32)
    for x, y, w in C.astype(np.float32): np.maximum(F, w - np.hypot(X - x, Y - y), out=F)
    c = max(find_contours(F, 0), key=len)[:-1:2]; return np.stack([x0 + c[:, 1] * d, y0 + c[:, 0] * d], 1)
