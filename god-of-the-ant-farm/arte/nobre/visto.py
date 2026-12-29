# visto: what no eye can ever reach goes out of a piece before it is packed — a board's end inside another board, the belly of an arm that lies on a
# lid, the back of a mattress on its reeds: a third of a chest, a fifth of a shelf, and it weighs in the file and on the card all the same. The surface
# proposes: every ray of every one of the face's samples is stopped, by the oven's own rays. The eyes have the last word: from some hundreds of places
# round the piece, near and far, none of them ever met a face that goes. Then the pictures go quiet where no face is left — the mean of what is near,
# not streaks that nobody sees and the press pays for.
# And what an eye would meet from behind is mended: the game draws a face from in front alone, so a box sewn without a side is a hole there, and an
# open cloth has no inside. The box is closed before its levels are made (fecha), the cloth lined by enxuga itself (forra). The proof: python visto.py.
#   d = visto.enxuga(d, {'cama-roupa': 'cama'})     d: what a workshop keeps of a set (tex, modelos: Atelie.guarda); the second: what a piece lies on —
#                                                   another model of the set, ('model', (x, y, z)) one set apart from it, or a shape (V, F)
#   visto.fecha(q)                                  q: a piece (forma.Peca), as the oven leaves it
import ctypes, math
import numpy as np
import scipy.ndimage as nd
import forno as fo, ver as w
_p = fo._p
CHAO, ALTO = .05, .30  # (no eye goes lower than the first: what looks down from under it is the floor's; and the game's, which walks with a body, stays over the second)


def _amostras(k=5):
    """The samples of a face: a net over it that stops a hair before its edges, where the neighbours begin."""
    b = np.array([(1 - (i + j) / k, i / k, j / k) for i in range(k + 1) for j in range(k + 1 - i)]); return 1 / 3 + (b - 1 / 3) * .94


def fecha(q):
    """A light box sewn without one of its sides gets it back. The bench is told which sides nobody will see, and now and then somebody does: over a
    chest's foot rail, between a bed's reeds and its side — and the game, which draws a face from in front alone, shows a hole there. The side is folded
    out of a neighbour and wears that one's rim, as in a glass: no new place in the picture, no new bake. It stands a tenth of a
    millimetre inside: where another board already lies on that side the two would fight for one place, and so enxuga finds it covered, and takes it out.
    q: a piece (forma.Peca), before its levels are made."""
    m = q.leve; F = m.F; D = np.ptp(m.V, axis=0)
    if getattr(m, 'fechada', 0) or F.shape[1] != 4 or len(m.V) != 4 * len(F) or len(F) > 5 or min(D) < 1e-6 or np.abs(m.N).max(1).min() < .9999: return q
    c = (m.V.min(0) + m.V.max(0)) / 2; lado = lambda k: (int(np.argmax(np.abs(m.N[F[k, 0]]))), int(np.sign(m.N[F[k, 0]][np.argmax(np.abs(m.N[F[k, 0]]))]))); tem = {lado(k): F[k] for k in range(len(F))}; V, N, U, G = [m.V], [m.N], [m.uv], [F]; k = len(m.V)
    for a in range(3):
        for s in (1, -1):
            if (a, s) in tem: continue
            b, t = max((v for v in tem if v[0] != a), key=lambda v: (round(D[3 - a - v[0]], 6), v[1], v[0])); e = 3 - a - b; viz = tem[b, t]; J = np.linalg.lstsq(np.c_[m.V[viz][:, [e, a]], np.ones(4)], m.uv[viz], rcond=None)[0]  # (the neighbour's picture, by its two axes)
            P = np.repeat(c[None], 4, 0); P[:, a] += s * (D[a] / 2 - min(1e-4, D[a] / 4)); P[:, e] += np.array([-1, 1, 1, -1]) * D[e] / 2; P[:, b] += t * (D[b] / 2 - np.array([0, 0, 1, 1]) * D[b]); g = min(D[b], D[a] * .9); u = np.c_[P[:, e], c[a] + s * (D[a] / 2 - np.array([0, 0, 1, 1]) * g), np.ones(4)] @ J
            n = np.zeros(3); n[a] = s; f = np.array([0, 1, 2, 3]); f = f if np.cross(P[1] - P[0], P[2] - P[0])[a] * s > 0 else f[::-1]; V.append(P); N.append(np.repeat(n[None], 4, 0)); U.append(u); G.append(f[None] + k); k += 4
    q.leve = type(m)(np.concatenate(V), np.concatenate(G), None, np.concatenate(U), np.concatenate(N)); q.leve.fechada = 1; return q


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


def _olhos(lo, hi, roda, longe=False, anel=False):
    """Where the eyes stand round a box, what they look at, how wide, and how many points make a hole to them: from all round, near and far, and with the
    nose on it (longe: from afar alone). anel: and in three rings, the lowest a hair over the ground: under a hem one looks from the front, or not at all."""
    c = (lo + hi) / 2; R = np.linalg.norm(hi - lo) / 2
    k = np.arange(roda) + .5; y = 1 - 2 * k / roda; a = k * 2.399963; D = np.stack([np.sqrt(1 - y * y) * np.sin(a), y, np.sqrt(1 - y * y) * np.cos(a)], 1); olhos = [(c + d * R * z, c, 2.3 / z, 2 if longe else 8) for z in ((3.2,) if longe else (1.25, 3.2)) for d in D]
    if anel: olhos += [(c + z * R * np.array([math.sin(g) * math.cos(h), math.sin(h), math.cos(g) * math.cos(h)]), c, 2.3 / z, 2) for z in ((8.,) if longe else (3.2, 8.)) for h in np.radians((4, 20, 45)) for g in np.arange(12) * math.pi / 6]
    for d in () if longe else D:  # (the nose on it: a hand from the box, looking in, and across; never less than three fingers off a sheet's own plane)
        q = np.maximum(np.abs(d), 1e-6); t = (hi - lo) / 2 / q; m = np.argmin(t); t = t[m]; e = c + d * (t + max(.10, .05 / q[m])); olhos += [(e, c, 2.2, 8), (e, c + np.array([-d[2], 0, d[0]]) * t * .7 - d * t * .3, 2.2, 8)]
    for e, alvo, campo, k in olhos:
        if e[1] < CHAO:  # (there is no eye under the floor; and one that comes up inside the piece is none either)
            e = np.array([e[0], CHAO, e[2]])
            if (np.abs(e - c)[[0, 2]] < (hi - lo)[[0, 2]] / 2 + .06).all(): continue
        z = w.nrm(e - alvo); x = np.cross([0, 1, 0], z); x = w.nrm(x) if np.linalg.norm(x) > 1e-6 else np.array([1., 0, 0]); yield e, np.stack([x, np.cross(z, x), -z], 1), min(campo, 2.2), k


def _foto(V, F, e, B, campo, lado):
    """What an eye at e meets first of these faces: at each point the face's number (−1: none) and how far it is."""
    if not len(F): return np.full(lado * lado, -1), np.full(lado * lado, 1e9)
    P, G, dono = _diante((V - e) @ B, F); d = np.maximum(P[:, 2], 1e-3); foc = lado / 2 / math.tan(campo / 2); r = w.raster(np.stack([lado / 2 + P[:, 0] / d * foc, lado / 2 - P[:, 1] / d * foc, -1 / d], 1), G, lado, lado, False); T = r[0]; achou = T >= 0
    return np.where(achou, np.r_[dono, 0][T], -1), np.where(achou, -1 / np.where(achou, r[3], -1), 1e9)


def olhadas(V, F, outro=None, roda=64, lado=512, avesso=False, longe=False):
    """The faces some eye meets first, as the card draws them (a face from behind is not there). avesso: those the game's own eye meets from behind before
    any right one, by more than a speck — there it shows a hole —, each with the points of the largest; longe: only as it is seen from across the square."""
    n0 = len(F); V, F = _junta([(V, F)] + ([outro] if outro else [])); T = V[F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); q = V[F[:n0]].reshape(-1, 3); viu = np.zeros(len(F), np.int64 if avesso else bool)
    for e, B, campo, fura in _olhos(q.min(0), q.max(0), roda, longe, avesso):
        if avesso and e[1] < min(ALTO, q[:, 1].max()): continue
        f = ((e - T[:, 0]) * n).sum(1) > 0; frente, tras = np.nonzero(f)[0], np.nonzero(~f)[0]; a, d = _foto(V, F[frente], e, B, campo, lado)
        if not avesso: viu[frente[np.unique(a[a >= 0])]] = True; continue
        b, h = _foto(V, F[tras], e, B, campo, lado); m = nd.binary_opening(((b >= 0) & (h < d - .002)).reshape(lado, lado), np.ones((2, 2))).ravel()  # (a hair's line is no hole)
        if m.any(): u, k = np.unique(b[m], return_counts=True); u = tras[u]; viu[u] = np.maximum(viu[u], k * (k > fura))
    return viu[:n0]


def forra(lod, outro=None, longe=False, teto=1 << 30):
    """An open sheet gets its back where an eye finds it from behind — a coverlet's hem beside the bed's post, a mattress curled off its bench: the
    same faces turned, in the same place, with the same picture (a woven thing is alike on both sides); up to teto faces in all, the largest slits first."""
    V, N, U, F = [np.asarray(x) for x in lod]; F = F.reshape(-1, 3); k = olhadas(np.asarray(V, float), F.astype(np.int64), outro, avesso=True, longe=longe); q = np.argsort(-k, kind='stable')[:max(0, teto - len(F))]; q = np.sort(q[k[q] > 0])
    if not len(q): return (V, N, U, F), 0
    u, i = np.unique(F[q], return_inverse=True); return (np.concatenate([V, V[u]]), np.concatenate([N, -N[u]]), np.concatenate([U, U[u]]), np.concatenate([F, i.reshape(-1, 3)[:, ::-1] + len(V)])), len(q)


def rentes(V, F, perto=4e-4):
    """What lies on a face, turned the same way: the faces that others cover whole, less than half a millimetre before them or, the first come staying, in
    the very same place (tapada); and those that still fight with one for theirs — the card draws now the one, now the other (luta; two waves of a crest
    may: they wear the same picture)."""
    T = V[F].astype(float); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); A = np.linalg.norm(n, axis=1); n /= np.maximum(A, 1e-12)[:, None]; lo, hi = T.min(1) - perto, T.max(1) + perto; tapada, luta = np.zeros((2, len(F)), bool); B = _amostras(); pares = {}
    for i in np.flatnonzero(A > 2e-6):
        q = np.flatnonzero((A > 2e-6) & (n @ n[i] > .9995) & (lo <= hi[i]).all(1) & (hi >= lo[i]).all(1)); q = q[q != i]
        if not len(q): continue
        D = T[q][None] - (B @ T[i])[:, None, None]; h = np.einsum('sqd,qd->sq', D[:, :, 0], n[q]); w = np.min([np.einsum('sqd,qd->sq', np.cross(D[:, :, k], D[:, :, (k + 1) % 3]), n[q]) for k in range(3)], 0) > -1e-9  # (a sample on the other's own diagonal is under it too)
        m = w & (np.abs(h) <= 5e-5); tapada[i] = (w & (h > 5e-5) & (h < perto) | m & (q < i)).any(1).all(); pares[i] = q, m
    for i, (q, m) in pares.items(): luta[i] = not tapada[i] and m[:, ~tapada[q]].any(1).mean() > .5
    return tapada, luta


def tira(lod, fora):
    """A level without those faces, nor the points only they held; and what is one point is one."""
    V, N, U, F = [np.asarray(x) for x in lod]; F = F.reshape(-1, 3)[~fora]; _, a, i = np.unique(np.round(np.c_[V, N, U][F.ravel()], 6), axis=0, return_index=True, return_inverse=True); a = F.ravel()[a]; o = np.argsort(a); r = np.empty(len(a), np.int64); r[o] = np.arange(len(a)); a = a[o]; return V[a], N[a], U[a], r[i.reshape(-1, 3)]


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
    """A set as it goes to the pack: the faces nobody can see out of every level, the open sheets lined (a far level no further than pacote.confere lets
    it grow), the pictures quiet where no face is left."""
    sobre = sobre or {}; novo = {}; tris = []; t0 = v0 = t1 = v1 = 0
    for m, x in d['modelos'].items():
        x = x if isinstance(x, dict) else dict(lods=x); L = []
        for k, l in enumerate(x['lods']):
            n0 = len(np.asarray(l[3]).reshape(-1, 3)); o = sobre.get(m); de = (0, 0, 0)
            if isinstance(o, tuple) and isinstance(o[0], str): o, de = o
            if isinstance(o, str): q = d['modelos'][o]; q = q['lods'] if isinstance(q, dict) else q; q = q[min(k, len(q) - 1)]; o = (np.asarray(q[0], float) + de, np.asarray(q[3]).reshape(-1, 3))
            l, mais = forra(l, o, k > 0, int(.3 * len(L[0][3]) + 60) if k else 1 << 30); V, F = np.asarray(l[0], float), np.asarray(l[3], np.int64).reshape(-1, 3); e = fechadas(V, F, o); veto = 0; tapa, luta = rentes(V, F)
            if e.any(): viu = olhadas(V, F, o); veto = int((e & viu).sum()); e &= ~viu
            n = tira(l, e | tapa); L.append(n); luta = int((luta & ~e & ~tapa).sum()); t0 += n0; v0 += len(V); t1 += len(n[3]); v1 += len(n[0])
            if len(n[3]) != n0 or veto or mais or luta: diz('  %-22s %d  %5d -> %5d tri%s%s%s' % (m, k, n0, len(n[3]), '  (%d ficam: um olho achou-as)' % veto if veto else '', '  (%d forradas: um olho via-lhes o avesso)' % mais if mais else '', '  (%d lutam pelo mesmo lugar)' % luta if luta else ''))
        novo[m] = dict(x, lods=L); tris += [(l[2], l[3]) for l in L]
    tex = {}
    for s, x in d['tex'].items():
        q = [l for m, l in ((m, l) for m in novo for l in novo[m]['lods']) if novo[m].get('set', s) == s]; I = [np.asarray(y) for y in x['t']]; ok = nd.binary_dilation(cobre([(l[2], l[3]) for l in q], I[0].shape[0]), iterations=margem); I = [quieta(y, ok) for y in I]; tex[s] = dict(x, t=tuple(I)); diz('  %s: %d -> %d tri, %d -> %d pontos; %.0f%% da figura em uso' % (s, t0, t1, v0, v1, 100 * ok.mean()))
    return dict(d, tex=tex, modelos=novo)


def prova():
    from types import SimpleNamespace
    import forma as f
    ruim = []
    def ok(que, c): print('  %s %s' % ('ok   ' if c else 'FALHA', que)); ruim.append(que) if not c else None
    def cx(a, b, sem=()):  # (a box of quads, each side with its own picture, without some of its sides)
        V, F, U, N = [], [], [], []
        for e in range(3):
            for s in (0, 1):
                if (e, s) in sem: continue
                u, v = (e + 1) % 3, (e + 2) % 3; q = np.zeros((4, 3)); q[:, e] = (a, b)[s][e]; q[:, u] = [a[u], b[u], b[u], a[u]]; q[:, v] = [a[v], a[v], b[v], b[v]]; k = 4 * len(V); n = np.zeros(3); n[e] = 2 * s - 1; V.append(q); N.append([n] * 4); U.append(np.c_[q[:, u], q[:, v]] * .1 + [e * .3 + .02, s * .4 + .02]); F.append([k, k + 1, k + 2, k + 3] if s else [k + 3, k + 2, k + 1, k])
        return f.Malha(np.concatenate(V), F, None, np.concatenate(U), np.concatenate(N))
    lod = lambda m: (m.V, m.N, m.uv, m.tri()); so = lambda m: (m.V, m.tri()); de = lambda V, F: np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    V, F = _junta([so(cx((-.5, 0, -.3), (.5, .6, .3))), so(cx((-.2, .1, -.1), (.2, .4, .1))), so(cx((-.1, .6, -.1), (.1, .8, .1)))]); i = np.arange(36); quer = (i >= 12) & (i < 24) | (de(V, F)[:, 1] < 0); fora, viu = fechadas(V, F), olhadas(V, F)  # (one on the floor, one inside it, one on its lid)
    ok('fecha-se o que está dentro, o fundo no chão e o fundo pousado (%d de %d), e só isso' % (fora.sum(), quer.sum()), (fora == quer).all()); ok('nenhum olho achou uma delas, e acharam-se todas as outras (%d)' % viu.sum(), not (fora & viu).any() and viu[~quer].all())
    pano = (np.array([[-1, .9, -1], [1, .9, -1], [1, .9, 1], [-1, .9, 1]], float), np.array([[0, 2, 1], [0, 3, 2]])); ok('debaixo de um pano a um palmo nada mais se fecha', fechadas(*_junta([so(cx((-.5, 0, -.3), (.5, .6, .3))), pano])).sum() == 2)
    meia = cx((-.3, .2, -.2), (.3, .5, .2), {(1, 1)}); furo = lambda m: int((olhadas(*so(m), avesso=True) > 0).sum()); q = fecha(SimpleNamespace(leve=meia)).leve; ok('a caixa sem tampa mostra o avesso (%d faces), e com a tampa que se lhe dobra não (%d)' % (furo(meia), furo(q)), furo(meia) > 0 and furo(q) == 0 and len(q.F) == 6 and np.ptp(q.V, 0).max() < .6001 and .5 - q.V[-4:, 1].max() < .0002)
    tabua = lambda y, m=.1: _junta([so(q), so(cx((-.3 - m, y, -.2 - m), (.3 + m, y + .02, .2 + m)))]); a, b, c = ([x[[5, 11]] for x in rentes(*tabua(*y))] for y in ((.48,), (.51,), (.48, 0))); t, l = rentes(*_junta([so(meia), so(meia)])); ok('onde já há uma tábua rente, maior ou igual, a tampa dobrada fica por baixo e sai; onde não, fica; de duas iguais fica a primeira', a[0].all() and c[0].all() and not a[1].any() and not c[1].any() and not b[0].any() and t[10:].all() and not t[:10].any() and not l.any())
    x = lambda dx: so(cx((dx, 0, 0), (.4 + dx, .3, .1), {(0, 0), (0, 1), (1, 0), (1, 1), (2, 0)})); ok('duas folhas meio uma sobre a outra lutam, e conta-se', not rentes(*_junta([x(0), x(.1)]))[0].any() and rentes(*_junta([x(0), x(.1)]))[1].any())
    ok('a tampa traz a beira da vizinha', q.uv[-4:].min() >= 0 and any(np.ptp(np.r_[q.uv[4 * k:4 * k + 4], q.uv[-4:]], 0).max() < .07 for k in range(5))); ok('uma folha só não se fecha', len(fecha(SimpleNamespace(leve=cx((0, 0, 0), (1, 1, 0), {(0, 0), (0, 1), (1, 0), (1, 1), (2, 0)}))).leve.F) == 1)
    folha = (np.array([[-.4, .3, 0], [.4, .3, 0], [.4, .9, 0], [-.4, .9, 0]], float), np.tile([0, 0, 1.], (4, 1)), np.zeros((4, 2)), np.array([[0, 1, 2], [0, 2, 3]])); l, n = forra(folha); par = _junta([(folha[0], folha[3]), (folha[0] * .5 + [2, 0, 0], folha[3])]); par = (par[0], np.tile([0, 0, 1.], (8, 1)), np.zeros((8, 2)), par[1]); g = forra(par, teto=6); ok('com lugar para duas faces só, forra-se a folha maior', g[1] == 2 and (g[0][0][g[0][3][4:]][..., 0] < 1).all() and forra(par)[1] == 4)
    ok('a folha solta ganha o avesso (%d), a que tem parede atrás não' % n, n == 2 and (de(l[0], l[3])[2:, 2] < 0).all() and (l[1][4:, 2] == -1).all() and forra(folha, so(cx((-.6, 0, -.1), (.6, 1.2, -.002))))[1] == 0)
    t = np.zeros((64, 64), bool); t[10:20, 10:20] = True; I = np.zeros((64, 64, 3), np.uint8); I[t] = (200, 100, 50); J = quieta(I, t); ok('a figura quieta: dentro igual, fora a média', (J[t] == I[t]).all() and abs(J[50, 50].astype(int) - [200, 100, 50]).max() <= 2)
    print('PASSOU' if not ruim else 'FALHOU: ' + '; '.join(ruim)); return ruim


if __name__ == '__main__': raise SystemExit(1 if prova() else 0)
