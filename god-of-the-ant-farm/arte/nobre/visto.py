# visto: what no eye can ever reach goes out of a piece before it is packed — a board's end inside another board, the belly of an arm that lies on a
# lid, the back of a mattress on its reeds: a third of a chest, a fifth of a shelf, and it weighs in the file and on the card all the same. The surface
# proposes: every ray of every one of the face's samples is stopped, by the oven's own rays. The eyes have the last word: from some hundreds of places
# round the piece, near and far, none of them ever met a face that goes. Then the pictures go quiet where no face is left — the mean of what is near,
# not streaks that nobody sees and the press pays for.
#   d = visto.enxuga(d, {'cama-roupa': 'cama'})     d: what a workshop keeps of a set (tex, modelos: Atelie.guarda); the second: what a piece lies on —
#                                                   another model of the set, ('model', (x, y, z)) one set apart from it, or a shape (V, F)
import ctypes, math
import numpy as np
import scipy.ndimage as nd
import forno as fo, ver as w
_p = fo._p
CHAO = .05  # (no eye goes lower than this: what looks down from under it is the floor's)


def _amostras(k=5):
    """The samples of a face: a net over it that stops a hair before its edges, where the neighbours begin."""
    b = np.array([(1 - (i + j) / k, i / k, j / k) for i in range(k + 1) for j in range(k + 1 - i)]); return 1 / 3 + (b - 1 / 3) * .94


def _junta(partes):
    V, F, k = [], [], 0
    for v, f in partes: V.append(np.asarray(v, float)); F.append(np.asarray(f, np.int64).reshape(-1, 3) + k); k += len(v)
    return np.concatenate(V), np.concatenate(F)


def fechadas(V, F, outro=None, raios=48):
    """The faces whose every ray is stopped — by the piece, by what it lies on (outro), and near the ground by the floor."""
    B = _amostras(); T = V[F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); P = np.einsum('ij,kjd->kid', B, T).reshape(-1, 3); N = np.repeat(n, len(B), 0); A = fo.Arvore(V, F); I34 = np.eye(4)[:3].copy()
    piso = (np.array([[-20, -.003, -20], [20, -.003, -20], [20, -.003, 20], [-20, -.003, 20]], float), [[0, 1, 2], [0, 2, 3]]); s = np.zeros(len(P), np.float32); baixo = P[:, 1] < CHAO
    for q, partes in ((baixo, [piso] + ([outro] if outro else [])), (~baixo, [outro] if outro else [])):
        if not q.any(): continue
        b = fo.Arvore(*_junta(partes)) if partes else None; M = np.eye(4); PP, NN = (np.ascontiguousarray(x[q], np.float32) for x in (P - A.c, N)); r = np.empty(len(PP), np.float32); um = np.ones(len(PP), np.int32)
        if b: M[:3, 3] = A.c - b.c
        M = np.ascontiguousarray(M[:3], float); fo.lib().sombra(A.h, _p(I34), b.h if b else None, _p(M), _p(PP), _p(NN), _p(NN), _p(um), ctypes.c_long(len(PP)), ctypes.c_int(raios), ctypes.c_double(30.), ctypes.c_double(3e-4), ctypes.c_uint(7), _p(r), ctypes.c_int(fo.FIOS)); s[q] = r
    return s.reshape(len(F), -1).max(1) <= 0


def _diante(P, F, perto=.01):
    """The faces of a scene in the eye's own space (x, y, depth), cut at the near plane: a floor that passes under the eye still hides what is below it."""
    dentro = P[F, 2] > perto; n = dentro.sum(1); V, G, dono, k = [P], [F[n == 3]], [np.nonzero(n == 3)[0]], len(P)
    for c, so in ((1, True), (2, False)):  # (one corner before the plane: a smaller face; two: two of them)
        q = np.nonzero(n == c)[0]
        if not len(q): continue
        a = np.argmax(dentro[q] if so else ~dentro[q], 1); A, B, C = (P[F[q, (a + e) % 3]] for e in range(3)); corta = lambda X, Y: X + (Y - X) * ((perto - X[:, 2]) / (Y[:, 2] - X[:, 2]))[:, None]; AB, AC = corta(A, B), corta(A, C); m = len(q); i = np.arange(m)
        if so: V.append(np.concatenate([A, AB, AC])); G.append(np.stack([i, i + m, i + 2 * m], 1) + k); dono.append(q); k += 3 * m
        else: V.append(np.concatenate([AB, B, C, AC])); G += [np.stack([i, i + m, i + 2 * m], 1) + k, np.stack([i, i + 2 * m, i + 3 * m], 1) + k]; dono += [q, q]; k += 4 * m
    return np.concatenate(V), np.concatenate(G), np.concatenate(dono)


def olhadas(V, F, outro=None, roda=64, lado=512):
    """The faces some eye meets first, as the card draws them (a face from behind is not there): from all round, near and far, and with the nose on it."""
    n0 = len(F); V, F = _junta([(V, F)] + ([outro] if outro else [])); T = V[F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); lo, hi = V[F[:n0]].reshape(-1, 3).min(0), V[F[:n0]].reshape(-1, 3).max(0); c = (lo + hi) / 2; R = np.linalg.norm(hi - lo) / 2; viu = np.zeros(len(F), bool)
    k = np.arange(roda) + .5; y = 1 - 2 * k / roda; a = k * 2.399963; D = np.stack([np.sqrt(1 - y * y) * np.sin(a), y, np.sqrt(1 - y * y) * np.cos(a)], 1); olhos = [(c + d * R * z, c, 2.3 / z) for z in (1.25, 3.2) for d in D]
    for d in D:  # (the nose on it: a hand from the box, looking in, and across)
        t = np.min(np.where(np.abs(d) > 1e-9, (hi - lo) / 2 / np.maximum(np.abs(d), 1e-9), 1e9)); e = c + d * (t + .10); olhos += [(e, c, 2.2), (e, c + np.array([-d[2], 0, d[0]]) * t * .7 - d * t * .3, 2.2)]
    for e, alvo, campo in olhos:
        if e[1] < CHAO:  # (there is no eye under the floor; and one that comes up inside the piece is none either)
            e = np.array([e[0], CHAO, e[2]])
            if (np.abs(e - c)[[0, 2]] < (hi - lo)[[0, 2]] / 2 + .06).all(): continue
        z = w.nrm(e - alvo); x = np.cross([0, 1, 0], z); x = w.nrm(x) if np.linalg.norm(x) > 1e-6 else np.array([1., 0, 0]); q = V - e; foc = lado / 2 / math.tan(min(campo, 2.2) / 2); frente = np.nonzero(((e - T[:, 0]) * n).sum(1) > 0)[0]
        if not len(frente): continue
        P, G, dono = _diante(np.stack([q @ x, q @ np.cross(z, x), -(q @ z)], 1), F[frente]); d = np.maximum(P[:, 2], 1e-3); achou = np.zeros(len(G) + 1, bool); achou[w.raster(np.stack([lado / 2 + P[:, 0] / d * foc, lado / 2 - P[:, 1] / d * foc, -1 / d], 1), G, lado, lado)[0]] = True; viu[frente[dono[achou[:-1]]]] = True
    return viu[:n0]


def tira(lod, fora):
    """A level without those faces, nor the points only they held."""
    V, N, U, F = [np.asarray(x) for x in lod]; F = F.reshape(-1, 3)[~fora]; u, i = np.unique(F, return_inverse=True); return V[u], N[u], U[u], i.reshape(-1, 3)


def cobre(tris, G):
    """The texels (G × G, the first row the top) that some face touches; tris: (uv, faces) of every level of every model."""
    U, F = _junta(tris); S = 2; T = np.full((G * S) ** 2, -1, np.int32); a, b = np.zeros((G * S) ** 2, np.float32), np.zeros((G * S) ** 2, np.float32); U = np.ascontiguousarray(U, np.float64); F = np.ascontiguousarray(F, np.int64); fo.lib().risca(_p(U), _p(F), ctypes.c_long(len(F)), ctypes.c_long(G * S), _p(T), _p(a), _p(b)); return (T.reshape(G, S, G, S) >= 0).any((1, 3))


def quieta(I, ok):
    """Outside ok the mean of what is inside, wider the farther (push and pull): the mip levels drink the right colour and the press has nothing to say."""
    J = np.asarray(I, np.float32); m = ok.astype(np.float32); a, p, pil = J * m[..., None], m, []
    while a.shape[0] > 1:
        pil.append((a, p)); h = a.shape[0] // 2; a = a.reshape(h, 2, h, 2, -1).sum((1, 3)); p = p.reshape(h, 2, h, 2).sum((1, 3)); q = np.minimum(1, 1 / np.maximum(p, 1e-9)); a, p = a * q[..., None], np.minimum(p, 1)
    b = a / np.maximum(p, 1e-9)[..., None]
    for a, p in pil[::-1]: b = a + (1 - p)[..., None] * nd.zoom(b, (2, 2, 1), order=1, mode='nearest', grid_mode=True)
    return np.where(ok[..., None], J, b).astype(np.asarray(I).dtype)


def enxuga(d, sobre=None, margem=6, diz=print):
    """A set as it goes to the pack: the faces nobody can see out of every level, the pictures quiet where none is left."""
    sobre = sobre or {}; novo = {}; tris = []; t0 = v0 = t1 = v1 = 0
    for m, x in d['modelos'].items():
        x = x if isinstance(x, dict) else dict(lods=x); L = []
        for k, l in enumerate(x['lods']):
            V, F = np.asarray(l[0], float), np.asarray(l[3], np.int64).reshape(-1, 3); o = sobre.get(m); de = (0, 0, 0)
            if isinstance(o, tuple) and isinstance(o[0], str): o, de = o
            if isinstance(o, str): q = d['modelos'][o]; q = q['lods'] if isinstance(q, dict) else q; q = q[min(k, len(q) - 1)]; o = (np.asarray(q[0], float) + de, np.asarray(q[3]).reshape(-1, 3))
            e = fechadas(V, F, o); veto = 0
            if e.any(): viu = olhadas(V, F, o); veto = int((e & viu).sum()); e &= ~viu
            n = tira(l, e); L.append(n); t0 += len(F); v0 += len(V); t1 += len(n[3]); v1 += len(n[0])
            if e.any() or veto: diz('  %-22s %d  %5d -> %5d tri%s' % (m, k, len(F), len(n[3]), '  (%d ficam: um olho achou-as)' % veto if veto else ''))
        novo[m] = dict(x, lods=L); tris += [(l[2], l[3]) for l in L]
    tex = {}
    for s, x in d['tex'].items():
        q = [l for m, l in ((m, l) for m in novo for l in novo[m]['lods']) if novo[m].get('set', s) == s]; I = [np.asarray(y) for y in x['t']]; ok = nd.binary_dilation(cobre([(l[2], l[3]) for l in q], I[0].shape[0]), iterations=margem); I = [quieta(y, ok) for y in I]; tex[s] = dict(x, t=tuple(I)); diz('  %s: %d -> %d tri, %d -> %d pontos; %.0f%% da figura em uso' % (s, t0, t1, v0, v1, 100 * ok.mean()))
    return dict(d, tex=tex, modelos=novo)
