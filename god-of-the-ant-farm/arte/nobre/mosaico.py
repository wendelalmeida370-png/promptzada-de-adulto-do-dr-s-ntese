# mosaico: a coloured drawing laid in stones — river pebbles or cut tesserae. The stones follow what is drawn: rows along the
# outlines and the inner lines first, then the ground in quiet courses; each its own dome, tone, tilt and polish, set in dark
# mortar; here and there one is lost.
#   cor, fio = …                         # the drawing: colour in linear light (h, w, 3), and the lines the stones must follow (a mask)
#   A = assenta(cor, fio, ppm, passo=.014, em_x=True)      → a, n, o ready for a pack (relevo.ver to look)
import numpy as np
from scipy import ndimage as nd
from relevo import lin, srgb, hexa, ruido


def _normal(z, ppm, em_x, em_y):
    z = np.pad(z, ((1, 1), (0, 0)), mode='wrap' if em_y else 'edge'); z = np.pad(z, ((0, 0), (1, 1)), mode='wrap' if em_x else 'edge'); gx, gy = (z[1:-1, 2:] - z[1:-1, :-2]) * .5 * ppm, (z[2:, 1:-1] - z[:-2, 1:-1]) * .5 * ppm
    n = np.stack([-gx, gy, np.ones_like(gx)], -1); return (n / np.linalg.norm(n, axis=-1, keepdims=True)).astype(np.float32)


def linhas(cor, limiar=.10):
    """The outlines of a flat-coloured drawing: where one colour meets another."""
    g = srgb(np.clip(cor, 0, 1)); e = np.zeros(cor.shape[:2]); a = np.abs(np.diff(g, axis=1)).max(-1); b = np.abs(np.diff(g, axis=0)).max(-1); e[:, 1:] = a; e[1:] = np.maximum(e[1:], b); return e > limiar


def campo(fio, ppm, em_x=False, em_y=False, fundo=None, suaviza=3):
    """Distance from the lines (metres) and the direction the stones run (radians, along the nearest line): the flow of a mosaic."""
    h, w = fio.shape; px, py = (w // 2 if em_x else 0), (h // 2 if em_y else 0); q = np.pad(fio > .5, ((py, py), (px, px)), mode='wrap') if px or py else fio > .5
    d = nd.distance_transform_edt(~q) / ppm if q.any() else np.full(q.shape, 9.); d = d[py:py + h, px:px + w]; g = nd.gaussian_filter(d, suaviza, mode=('wrap' if em_y else 'nearest', 'wrap' if em_x else 'nearest')); gy, gx = np.gradient(g); return d, np.arctan2(gy, gx) + np.pi / 2


def _sementes(d, ppm, passo, rng, em_x, em_y, irr, alcance):
    """Where the stones go: along rows at half a step, a step and a half… from the lines; beyond `alcance`, in level courses."""
    h, w = d.shape; P = []; ocupa = np.zeros((h, w), bool); r = max(1, int(passo * ppm * .84)); yy, xx = np.mgrid[-r:r + 1, -r:r + 1]; disco = yy * yy + xx * xx <= r * r; dy, dx = yy[disco], xx[disco]
    fila = np.abs((d / passo) % 1 - .5); perto = d < alcance; n = (d / passo).astype(int)
    cand = np.where(perto & (fila < .16)); ordem = np.lexsort((rng.random(len(cand[0])), n[cand])); todos = [np.stack([cand[0][ordem], cand[1][ordem]], 1)]
    # the ground: courses with their own small waver
    ky = passo * ppm * .97; kx = passo * ppm * 1.02; ny, nx = max(2, int(round(h / ky))), max(2, int(round(w / kx))); j, i = np.mgrid[0:ny, 0:nx]; Y = (j + .5 + rng.normal(0, irr, j.shape)) * h / ny; X = (i + .5 * (j % 2) + .25 + rng.normal(0, irr, j.shape)) * w / nx; G = np.stack([Y.ravel(), X.ravel()], 1).astype(int); G[:, 1] %= w; G[:, 0] = np.clip(G[:, 0], 0, h - 1); G = G[~perto[G[:, 0], G[:, 1]]]; todos.append(G)
    # and whatever is still open
    v = np.stack(np.where(rng.random((h, w)) < 6 / (passo * ppm) ** 2 * 3), 1); rng.shuffle(v); todos.append(v)
    for y, x in np.concatenate(todos).tolist():
        if ocupa[y, x]: continue
        Y, X = y + dy, x + dx
        if em_y: Y = Y % h
        if em_x: X = X % w
        k = (Y >= 0) & (Y < h) & (X >= 0) & (X < w); ocupa[Y[k], X[k]] = True; P.append((y, x))
    return np.array(P, float)


def assenta(cor, fio, ppm, passo=.014, tipo='seixo', junta=.0016, em_x=False, em_y=False, seed=1, vario=.13, perde=.004, massa='#3b352c', irr=.16, alcance=.06, alto=None, asp=.34, folga=1.25, sombra=.5, media=.35):
    """Lays the stones. cor: linear colour; fio: the lines they follow. tipo: 'seixo' (pebbles, long along the row, round-backed) or 'tessela' (cut
    squares, nearly flat). junta: the mortar between; perde: how many are gone. → a (sRGB), n, o."""
    from scipy.spatial import cKDTree
    h, w = fio.shape; rng = np.random.default_rng(seed); d, ang = campo(fio, ppm, em_x, em_y); S = _sementes(d, ppm, passo, rng, em_x, em_y, irr, alcance); n = len(S); iy, ix = S[:, 0].astype(int), S[:, 1].astype(int)
    a = ang[iy, ix]; longe = d[iy, ix] > alcance; a = np.where(longe, rng.normal(0, .35, n), a + rng.normal(0, .12, n)); p = passo * ppm; q = tipo == 'seixo'
    rx = p * (rng.uniform(.54, .74, n) if q else rng.uniform(.50, .56, n)); ry = p * (rng.uniform(.44, .56, n) if q else rng.uniform(.47, .53, n)); ex = 2.4 if q else 7.  # (how square)
    # each pixel asks the few nearest which it belongs to: the stone whose own oval it is deepest in
    cp = []; idx = []
    for ddy in ((-h, 0, h) if em_y else (0,)):
        for ddx in ((-w, 0, w) if em_x else (0,)): k = (S[:, 0] + ddy > -3 * p) & (S[:, 0] + ddy < h + 3 * p) & (S[:, 1] + ddx > -3 * p) & (S[:, 1] + ddx < w + 3 * p); cp.append(S[k] + [ddy, ddx]); idx.append(np.where(k)[0])
    C = np.concatenate(cp); I = np.concatenate(idx); Z = np.zeros((h, w), np.float32); D = np.full((h, w), 9., np.float32); J = np.zeros((h, w), np.int32); T = cKDTree(C); U = np.zeros((h, w), np.float32); V = np.zeros((h, w), np.float32); D2 = np.full((h, w), 9., np.float32)
    for y0 in range(0, h, 128):
        ys, xs = np.mgrid[y0:min(h, y0 + 128), 0:w]; X = np.stack([ys.ravel() + .0, xs.ravel() + .0], 1); _, k = T.query(X, k=min(7, len(C)), workers=2); b = np.full(len(X), 9., np.float32); b2 = b.copy(); j = np.zeros(len(X), np.int32); bu = b * 0; bv = b * 0
        for c in range(k.shape[1]):
            s = k[:, c]; i = I[s]; dy, dx = X[:, 0] - C[s, 0], X[:, 1] - C[s, 1]; ca, sa = np.cos(a[i]), np.sin(a[i]); u, v = dx * ca + dy * sa, -dx * sa + dy * ca; e = ((np.abs(u) / rx[i]) ** ex + (np.abs(v) / ry[i]) ** ex) ** (1 / ex); m = e < b; b2 = np.where(m, b, np.minimum(b2, e)); b = np.where(m, e, b); j = np.where(m, i, j); bu = np.where(m, u, bu); bv = np.where(m, v, bv)
        g = slice(y0, min(h, y0 + 128)); sh = ys.shape; D[g], D2[g], J[g], U[g], V[g] = b.reshape(sh), b2.reshape(sh), j.reshape(sh), bu.reshape(sh), bv.reshape(sh)
    jt = junta * ppm / (p * .5); vao = np.minimum((D2 - D) / 2, folga - D) / jt; cheia = rng.random(n) >= perde; M = np.clip(vao * 1.0, 0, 1) * cheia[J]; t = np.clip(D / 1.05, 0, 1)
    al = (alto or (passo * (.22 if q else .05))); domo = (np.sqrt(np.maximum(1 - t ** 2 * .92, 0)) if q else 1 - t ** 8 * .5); altura = rng.uniform(.8, 1.15, n) if q else rng.uniform(.9, 1.1, n); incl = rng.normal(0, .05 if q else .035, (n, 2)); borda = np.clip(vao / 1.6, 0, 1) ** .6
    Z = (domo * altura[J] * al * borda + (U * incl[J, 0] + V * incl[J, 1]) / ppm) * M
    # the colour of a stone is one: what the drawing says where it lies (a little of all it covers), a little of its own
    lbl = J + 1; soma = [np.bincount(lbl.ravel(), (cor[..., c] * M).ravel(), n + 1)[1:] / np.maximum(np.bincount(lbl.ravel(), M.ravel(), n + 1)[1:], 1e-3) for c in range(3)]; med = np.stack(soma, 1); no = cor[iy, ix]; K = no + (med - no) * media; K = K * np.exp(rng.normal(0, vario, n))[:, None] * (1 + rng.normal(0, vario * .22, (n, 3))); dentro = 1 + ruido(h, w, p * .5, seed + 4, 2) * (.16 if q else .07)
    c = K[J] * dentro[..., None]; mm = lin(hexa(massa)) * (1 + ruido(h, w, p * .3, seed + 5, 2) * .3)[..., None]; c = mm + (c - mm) * M[..., None]
    N = _normal(Z, ppm, em_x, em_y); ao = 1 - (1 - np.clip(vao / 2.2, 0, 1)) * sombra; r = np.clip(asp + rng.normal(0, .06, n)[J] + (1 - M) * .5 + (t ** 3) * .10, .08, 1); o = np.stack([ao * (.75 + .25 * M), r, 0 * r], -1).astype(np.float32); return srgb(np.clip(c, 0, 1)).astype(np.float32), N, o
