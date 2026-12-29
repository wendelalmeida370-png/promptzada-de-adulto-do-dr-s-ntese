# sonda: a set measured before it is baked — the faults of a light piece that the eye finds only on the sheet, after the oven's half hour:
#   - its high piece out of the cage: the rays start above the light face by the cage and go down 2.6 times it, and what lies beyond is baked
#     as what is behind it, or as nothing (black heaps, patches of shade: L-2346, L-2348);
#   - two of its faces on the same part of the picture: one side goes out with the other's paint (a swept closed section: L-2345);
#   - a face with its back to the sculpture (a ribbon wound inward).
#   SONDA=1 FINO=3 python povos/<povo>.py <set>      one line a piece, no bake; its exit code says whether any is out (a leaf of two sheets shows its back: only told)
import os, sys, time
import numpy as np


def mede(pecas, lado, amostra=1500):
    """Every piece of a set, laid in its picture: how far its light faces lie from the high ones against the cage; how much of the picture two of them share."""
    import forno
    from scipy.spatial import cKDTree
    rng = np.random.default_rng(3); maus = 0; G = 1024; _p, _l = forno._p, forno._l
    for p in pecas:
        T = np.asarray(p.leve.tri(), np.int64); a, b, c = (p.leve.V[T[:, i]] for i in range(3)); n = np.cross(b - a, c - a); ar = np.linalg.norm(n, axis=1); n = n / np.maximum(ar, 1e-15)[:, None]; k = rng.choice(len(T), amostra, p=ar / ar.sum()); w = rng.dirichlet((1, 1, 1), amostra); X = a[k] * w[:, :1] + b[k] * w[:, 1:2] + c[k] * w[:, 2:]
        H = p.alta; Q = np.asarray(H.tri(), np.int64); a, b, c = (H.V[Q[:, i]] for i in range(3)); m = np.cross(b - a, c - a); ar = np.linalg.norm(m, axis=1); m = m / np.maximum(ar, 1e-15)[:, None]; q = rng.choice(len(Q), 300000, p=ar / ar.sum()); w = rng.dirichlet((1, 1, 1), 300000).astype(np.float32); C = a[q] * w[:, :1] + b[q] * w[:, 1:2] + c[q] * w[:, 2:]
        d, i = cKDTree(C).query(X, k=6); lado_ = np.einsum('ijk,ik->ij', m[q[i]], n[k]); costas = float((lado_.max(1) < 0).mean()); y = np.einsum('ij,ij->i', C[i[:, 0]] - X, n[k]); fora = float(((y > p.gaiola) | (y < -2.6 * p.gaiola) | (d[:, 0] > 2.7 * p.gaiola)).mean())   # (above it by more than the cage, or under it by more than the ray goes)
        uv = np.ascontiguousarray(p.leve.uv, np.float64); t = uv[T]; soma = float(np.abs((t[:, 1, 0] - t[:, 0, 0]) * (t[:, 2, 1] - t[:, 0, 1]) - (t[:, 2, 0] - t[:, 0, 0]) * (t[:, 1, 1] - t[:, 0, 1])).sum() / 2 * G * G); qual = np.full(G * G, -1, np.int32); b1, b2 = np.zeros(G * G, np.float32), np.zeros(G * G, np.float32); F = np.ascontiguousarray(T); forno.lib().risca(_p(uv), _p(F), _l(len(F)), _l(G), _p(qual), _p(b1), _p(b2)); dobra = soma / max(1, int((qual >= 0).sum()))
        mau = fora > .02 or (dobra > 1.12 and soma > 400); maus += mau
        print('  %s%-22s %5d tri | longe da esculpida: metade a %.1f, 95 %% a %.1f, a pior a %.1f mm; gaiola %.1f%s | figura %.2f×%s' % ('! ' if mau else '  ', p.nome, len(T), *(np.percentile(d[:, 0], z) * 1000 for z in (50, 95, 100)), p.gaiola * 1000, ' — fora dela %.0f %%' % (fora * 100) if fora > .002 else '', dobra, (' — dobrada' if dobra > 1.12 and soma > 400 else '') + (' — de costas %.0f %%' % (costas * 100) if costas > .02 else '')), flush=True)
    print('SONDA: %d peças, %d fora' % (len(pecas), maus), flush=True); return maus


def talvez(pecas, lado):
    """With SONDA=1, the measure in the oven's place, and the end of it."""
    if os.environ.get('SONDA'): sys.exit(1 if mede(pecas, lado) else 0)
