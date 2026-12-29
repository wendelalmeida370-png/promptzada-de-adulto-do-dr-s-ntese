# forno: the sculptors' oven — the high piece onto its light one, in the atlas: the relief, the place, the masks and the shades. What
# Cycles did in minutes, a page of C (forno.c, built once in the temporary folder: it needs cc) does in seconds, on a busy machine too:
# one ray a sample for the relief, in the very frame the game shades with (three.js takes it from the uv's slopes), and short skies of
# rays for the shades. Same call and same maps as before: forma.grava is this one.
import ctypes, hashlib, os, subprocess, tempfile, time
import numpy as np
import scipy.ndimage as nd
AQUI = os.path.dirname(os.path.abspath(__file__)); FIOS = int(os.environ.get('FORNO_FIOS', 3))
_LIB = None; _l, _d, _i = ctypes.c_long, ctypes.c_double, ctypes.c_int; _p = lambda a: None if a is None else a.ctypes.data_as(ctypes.c_void_p)


def lib():
    global _LIB
    if _LIB is None:
        fonte = os.path.join(AQUI, 'forno.c'); so = os.path.join(tempfile.gettempdir(), 'nobre-forno-%s.so' % hashlib.md5(open(fonte, 'rb').read()).hexdigest()[:10])
        if not os.path.exists(so): tmp = '%s.%d' % (so, os.getpid()); subprocess.run(['cc', '-O3', '-march=native', '-fno-math-errno', '-fno-trapping-math', '-shared', '-fPIC', '-pthread', fonte, '-o', tmp, '-lm'], check=True); os.replace(tmp, so)
        _LIB = ctypes.CDLL(so); _LIB.faz.restype = ctypes.c_void_p
    return _LIB


class Arvore:
    """The tree over a mesh's triangles. c: its middle (the C works about it)."""
    def __init__(self, V, F): self.V = np.ascontiguousarray(V, np.float64); self.F = np.ascontiguousarray(F, np.int64); self.h = ctypes.c_void_p(lib().faz(_p(self.V), _l(len(self.V)), _p(self.F), _l(len(self.F)))); self.c = np.zeros(3); lib().meio(self.h, _p(self.c))
    def __del__(self):
        if getattr(self, 'h', None) and _LIB is not None: _LIB.solta(self.h); self.h = None


def dilata(ok):
    """What lies outside the islands filled from the nearest point inside (the mip levels never drink the dark): → the filler."""
    if ok.all() or not ok.any(): return lambda I: I
    i = nd.distance_transform_edt(~ok, return_distances=False, return_indices=True); return lambda I: I[i[0], i[1]]


def grava(pecas, lado, mascaras=(), super=2, ao=20, ao_longe=.6, ao_perto=.03, diz=print, curva_r=2, casas=None):
    """The high onto the light, in the atlas: returns the maps (lado × lado, the first row the top): N (tangent, unit), AO, AOP (the near
    hollows alone), P (the place in metres, in the piece's own frame), NO (its normal there), C (curvature −1..1), id, and each mask by
    name; ok where a piece is. super: samples along a point's side; ao: twice the rays of the far shade (each point is given its neighbours' as well). casas: {a piece's name: [(what
    stands there — [(name, places)] —, which of its places is this one, the place)…]}: where the far shade of a piece that stands in several places is taken; without
    it, only where it first stands — and a bar of gold lying alone wore the shade of the heap it was baked in, its face black (T-2247)."""
    import sonda; sonda.talvez(pecas, lado)   # (SONDA=1: the set measured, not baked)
    t0 = time.time(); L = lib(); S = max(2, super) if lado <= 1024 else 2; G = lado * S; n2 = lado * lado; T = np.full(G * G, -1, np.int32); B1, B2 = np.zeros(G * G, np.float32), np.zeros(G * G, np.float32); ini = [0]; vi = [0]; Vs, Ns, Us, Fs = [], [], [], []
    for p in pecas:
        t = np.asarray(p.leve.tri(), np.int64); Vs.append(p.leve.V); Ns.append(p.leve.N); Us.append(p.leve.uv); Fs.append(t + vi[-1]); vi.append(vi[-1] + len(p.leve.V)); ini.append(ini[-1] + len(t))
    V, N, U, F = (np.ascontiguousarray(np.concatenate(q), y) for q, y in ((Vs, np.float64), (Ns, np.float64), (Us, np.float64), (Fs, np.int64))); L.risca(_p(U), _p(F), _l(len(F)), _l(G), _p(T), _p(B1), _p(B2))
    oN, oP, oNO, oNg = (np.zeros((n2, 3), np.float32) for _ in range(4)); nomes = ('C', *mascaras); oM = np.zeros((len(nomes), n2), np.float32); oK = np.zeros(n2, np.int32); ID = np.zeros(n2, np.int16); dono = np.full(n2, -1, np.int16); X = np.zeros((n2, 3), np.float32); tr = []; faces = 0
    for i, p in enumerate(pecas):
        h = p.alta; hf = np.asarray(h.tri(), np.int64); faces += len(hf); A = Arvore(h.V, hf); tr.append(A); cu = h.A['curva'] if 'curva' in h.A else h.curva(curva_r); HN = np.ascontiguousarray(h.normais(), np.float32); HM = np.stack([np.asarray(cu, np.float32), *[np.asarray(h.A[k], np.float32) if k in h.A else np.zeros(len(h.V), np.float32) for k in mascaras]], 1).copy(); k0 = oK.copy()
        L.assa(A.h, _p(HN), _p(A.F), _p(HM), _i(len(nomes)), _p(V), _p(N), _p(U), _p(F), _l(ini[i]), _l(ini[i + 1]), _p(T), _p(B1), _p(B2), _l(lado), _l(S), _d(p.gaiola), _d(p.gaiola * 2.6), _p(oN), _p(oP), _p(oNO), _p(oNg), _p(oM), _p(oK), _i(FIOS)); m = oK != k0; dono[m] = i; ID[m] = p.id; X[m] = oP[m] + A.c
    diz('  relevo: %.1f M faces, %.0f s' % (faces / 1e6, time.time() - t0)); q = T.reshape(lado, S, lado, S).transpose(0, 2, 1, 3).reshape(n2, -1); k = q.min(1) >= 0; q = np.searchsorted(ini, q[k, 0], 'right') - 1; sem = np.bincount(q[oK[k] == 0], minlength=len(pecas)) / np.maximum(np.bincount(q, minlength=len(pecas)), 1)
    if sem.max() > .02: diz('  sem raio (a gaiola é curta, ou a peça está aberta): ' + ', '.join('%s %.0f%%' % (pecas[i].nome, 100 * sem[i]) for i in np.argsort(-sem) if sem[i] > .02))  # (those points are filled from their neighbours in the atlas, whatever piece they are of: T-2534)
    ok = (oK > 0).reshape(lado, lado); enche = dilata(ok); q2 = lambda a: a.reshape(lado, lado, *a.shape[1:]); out = {'ok': ok, 'N': enche(np.where(ok[..., None], q2(oN), [0, 0, 1]).astype(np.float32)), 'P': enche(q2(X)), 'NO': enche(q2(oNO)), 'id': enche(q2(ID))}
    for k, a in zip(nomes, oM): out[k] = enche(q2(a))
    # the shades: the near hollows of the piece itself; and the whole, its high where it first stands among all the others' light ones
    per, lon = np.ones(n2, np.float32), np.ones(n2, np.float32); I34 = np.eye(4)[:3].copy(); lugar = {p.nome: i for i, p in enumerate(pecas)}
    for i, (p, A) in enumerate(zip(pecas, tr)):
        k = np.nonzero(dono == i)[0]
        if not len(k): continue
        P_, N_, G_ = (np.ascontiguousarray(a[k]) for a in (oP, oNO, oNg)); um = np.ones(len(k), np.int32); s = np.empty(len(k), np.float32)
        L.sombra(A.h, _p(I34), None, None, _p(P_), _p(N_), _p(G_), _p(um), _l(len(k)), _i(8), _d(ao_perto), _d(2e-4), ctypes.c_uint(11 + i), _p(s), _i(FIOS)); per[k] = s; S_ = []
        for c, (viz, qual, M) in enumerate((casas or {}).get(p.nome) or [([(o.nome, o.vezes) for o in pecas if o.modelo == p.modelo], 0, p.vezes[0])]):
            ov, of, n0 = [], [], 0; e = abs(np.linalg.det(M[:3, :3])) ** (1 / 3); s = np.empty(len(k), np.float32)
            for nome, vezes in viz:
                j = lugar[nome]; o = pecas[j]
                if not o.sombra: continue
                for w, Mo in enumerate(vezes if not o.inteira else vezes[:1]):
                    if j == i and w == qual: continue
                    ov.append(o.leve.V @ Mo[:3, :3].T + Mo[:3, 3]); of.append(Fs[j] - vi[j] + n0); n0 += len(o.leve.V)
            B = Arvore(np.concatenate(ov), np.concatenate(of)) if ov else None; Q = M.copy()
            if B: Q[:3, 3] = M[:3, :3] @ A.c + M[:3, 3] - B.c
            MB = np.ascontiguousarray(Q[:3], np.float64); L.sombra(A.h, _p(I34), B.h if B else None, _p(MB), _p(P_), _p(N_), _p(G_), _p(um), _l(len(k)), _i(max(8, ao // 2)), _d(ao_longe / e), _d(2e-4), ctypes.c_uint(97 + i + 1000 * c), _p(s), _i(FIOS)); S_.append(s)
        lon[k] = S_[0] if len(S_) == 1 else .65 * np.max(S_, 0) + .35 * np.mean(S_, 0)   # (what is seen of a thing is what no other hides: the lightest of its places counts most)
    w = ok.astype(np.float32)
    for k, a, sg in (('AOP', per, 1.0), ('AO', lon, 1.5)): out[k] = np.clip(enche(nd.gaussian_filter(q2(a) * w, sg) / np.maximum(nd.gaussian_filter(w, sg), 1e-4)), 0, 1).astype(np.float32)  # (a few rays a point, and the neighbours' too: some hundred each)
    diz('  sombras: %.0f s' % (time.time() - t0)); return out


def prova():
    """The oven against what is known without it: a fluted drum whose relief, undone by the game's own frame, gives its normals back; the foot of a wall, that sees half of the sky."""
    import forma as f
    u, v = np.meshgrid(np.linspace(0, 2 * np.pi, 421), np.linspace(1, -1, 320)); r = .20 + .012 * np.sin(u * 24) * np.cos(v * 9); a = f.grade(np.stack([r * np.sin(u), v * .4, r * np.cos(u)], -1)); a.A['alto'] = (v.ravel() > 0).astype(float); a.uv = None
    u, v = np.meshgrid(np.linspace(0, 2 * np.pi, 21), np.linspace(1, -1, 5)); l = f.grade(np.stack([.2 * np.sin(u), v * .4, .2 * np.cos(u)], -1)); l.uv = np.stack([u.ravel() * .2, v.ravel() * .4], 1); assert (a.normais() * a.V * [1, 0, 1]).sum() > 0, 'o tambor está do avesso'
    piso = lambda n: f.placa(1.2, 1.2, n, n).r(f.rot_x(-np.pi / 2)).t(4, 0, 0); muro = lambda n: f.placa(1.2, 1.2, n, n).t(4, .6, -.6); p = [f.Peca('tambor', a, l, gaiola=.03, id=1), f.Peca('piso', piso(40), piso(2), id=2), f.Peca('muro', muro(40), muro(2), id=3)]
    t0 = time.time(); f.empacota(p, 512, 4); m = grava(p, 512, ('alto',), ao_longe=.3, diz=lambda s: None); ok = m['ok']; l = p[0].leve; T = l.tri(); G = 512; R = np.full(G * G, -1, np.int32); B1, B2 = np.zeros(G * G, np.float32), np.zeros(G * G, np.float32); U = np.ascontiguousarray(l.uv, np.float64); lib().risca(_p(U), _p(np.ascontiguousarray(T, np.int64)), _l(len(T)), _l(G), _p(R), _p(B1), _p(B2))
    k = np.nonzero((R >= 0) & (m['id'].ravel() == 1) & ok.ravel())[0]; q = T[R[k]]; b = np.stack([1 - B1[k] - B2[k], B1[k], B2[k]], 1); N = np.einsum('ij,ijk->ik', b, l.N[q]); N /= np.linalg.norm(N, axis=1, keepdims=True); e1, e2 = l.V[q[:, 1]] - l.V[q[:, 0]], l.V[q[:, 2]] - l.V[q[:, 0]]; d1, d2 = l.uv[q[:, 1]] - l.uv[q[:, 0]], l.uv[q[:, 2]] - l.uv[q[:, 0]]
    c2, c1 = np.cross(e2, N), np.cross(N, e1); Tg, Bt = c2 * d1[:, :1] + c1 * d2[:, :1], c2 * d1[:, 1:] + c1 * d2[:, 1:]; s = np.sqrt(np.maximum((Tg * Tg).sum(1), (Bt * Bt).sum(1)))[:, None]; n = m['N'].reshape(-1, 3)[k]; w = Tg / s * n[:, :1] + Bt / s * n[:, 1:2] + N * n[:, 2:]; w /= np.linalg.norm(w, axis=1, keepdims=True); ang = np.degrees(np.arccos(np.clip((w * m['NO'].reshape(-1, 3)[k]).sum(1), -1, 1)))
    chao = ok & (m['id'] == 2) & (np.abs(m['P'][..., 0] - 4) < .3); z = m['P'][..., 2]; pe, longe = m['AO'][chao & (z < -.585)].mean(), m['AO'][chao & (z > -.1)].mean(); alto = m['alto'][ok & (m['id'] == 1)].mean()
    r = [('o relevo devolve as normais', np.median(ang) < .5 and np.percentile(ang, 95) < 4, 'metade abaixo de %.2f°, 95 %% abaixo de %.2f°' % (np.median(ang), np.percentile(ang, 95))), ('o pé do muro vê metade do céu', .46 < pe < .58 and longe > .985, '%.3f; longe dele %.3f' % (pe, longe)), ('as máscaras', abs(alto - .5) < .03, '%.3f' % alto)]
    for n_, b_, d_ in r: print('  %s %s (%s)' % ('ok   ' if b_ else 'FALHA', n_, d_))
    print('%s | o forno | %.1f s' % ('PASSOU' if all(q[1] for q in r) else 'FALHOU', time.time() - t0)); return 0 if all(q[1] for q in r) else 1


if __name__ == '__main__':
    import sys
    sys.path[:0] = [AQUI]; sys.exit(prova())
