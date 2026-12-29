# roupas: the clothes of a bed, let fall by their own weight — the cover whose sides are gathered in folds, its head turned back; the cushion, a
# bag of wool drawn in at its seams. cai.py lets any cloth fall as it is woven; here a cloth may be cut wider at
# its hem (each thread has its own length), so that a short fall has folds too.
#
#   S = cobre(meia, alto, pe, cabeca, quadro, …)    → Pano: the cover over a bed; .vira(aba) its head turned back; .pele(tri, …) → (high, light)
#   almofada(w, d, alto, seed, …)                   → (high, light)
import ctypes, hashlib, math, os, subprocess, tempfile
import numpy as np
from scipy import ndimage as nd
import cai, forma as f
TAU, passo = 2 * math.pi, f.passo
# (each point drawn to its neighbours along and across, their own length kept; askew a little; to the next but one and the fourth: that is the wool's stiffness)
C = r"""
#include <math.h>
static void puxa(double *Q, const double *W, long a, long b, double L, double k) { if (W[a] < 0 || W[b] < 0) return; double *A = Q + 3 * a, *B = Q + 3 * b, x = B[0] - A[0], y = B[1] - A[1], z = B[2] - A[2], l = sqrt(x * x + y * y + z * z), w = W[a] + W[b]; if (l < 1e-9 || w < 1e-9) return; double s = k * (l - L) / l / w, p = s * W[a], q = s * W[b]; A[0] += p * x; A[1] += p * y; A[2] += p * z; B[0] -= q * x; B[1] -= q * y; B[2] -= q * z; }
void fios(double *Q, const double *W, int n, int m, const double *U, const double *V, double vies, double dobra, int voltas) {
  for (int v = 0; v < voltas; v++) for (int i0 = 0; i0 < n; i0++) for (int j0 = 0; j0 < m; j0++) { int i = v & 1 ? n - 1 - i0 : i0, j = v & 1 ? m - 1 - j0 : j0; long a = (long)i * m + j; double u = U[a], w = V[a], g = sqrt(u * u + w * w);
    if (i + 1 < n) puxa(Q, W, a, a + m, u, 1); if (j + 1 < m) puxa(Q, W, a, a + 1, w, 1); if (i + 1 < n && j + 1 < m) puxa(Q, W, a, a + m + 1, g, vies); if (i + 1 < n && j > 0) puxa(Q, W, a, a + m - 1, g, vies);
    if (i + 2 < n) puxa(Q, W, a, a + 2 * m, u + U[a + m], dobra); if (j + 2 < m) puxa(Q, W, a, a + 2, w + V[a + 1], dobra); if (i + 4 < n) puxa(Q, W, a, a + 4 * m, 4 * u, dobra * .5); if (j + 4 < m) puxa(Q, W, a, a + 4, 4 * w, dobra * .5); } }
"""
_fio = None
def fio():
    global _fio
    if _fio is None:
        so = os.path.join(tempfile.gettempdir(), 'nobre-roupas-%s.so' % hashlib.md5(C.encode()).hexdigest()[:10])
        if not os.path.exists(so): c, tmp = '%s.%d.c' % (so, os.getpid()), '%s.%d' % (so, os.getpid()); open(c, 'w').write(C); subprocess.run(['cc', '-O3', '-march=native', '-ffast-math', '-shared', '-fPIC', c, '-o', tmp, '-lm'], check=True); os.remove(c); os.replace(tmp, so)
        _fio = ctypes.CDLL(so)
    return _fio


def solta(P, U, V, chao, passos, preso=None, vies=.35, dobra=.2, atrito=.5, esp=.004, ar=.985, voltas=14, ate=None, falta=None):
    """The net P (n, m, 3) let go over chao(P) → (distance, way out); U, V: how long each thread is from a point to its next across and down; preso: 1 where it is held; falta: where there is no cloth, cut away; ate(P): the place it may not leave."""
    P = P.copy(); Ve = P * 0; dt = 1 / 90; g = np.array([0, -9.8, 0]); W = np.ascontiguousarray(np.ones(P.shape[:2]) if preso is None else 1. - preso); W = W if falta is None else np.ascontiguousarray(np.where(falta, -1., W)); w = np.maximum(W, 0)[..., None]; p = lambda a: a.ctypes.data_as(ctypes.c_void_p); U, V = np.ascontiguousarray(np.broadcast_to(U, W.shape), float).copy(), np.ascontiguousarray(np.broadcast_to(V, W.shape), float).copy()
    for t in range(passos):
        X = np.ascontiguousarray(P + (Ve * dt * ar + g * dt * dt) * w); fio().fios(p(X), p(W), P.shape[0], P.shape[1], p(U), p(V), ctypes.c_double(vies), ctypes.c_double(dobra), voltas); e, n = chao(X); toca = np.clip(esp - e, 0, None)[..., None]; X = X + n * toca * w
        if ate is not None: X = ate(X)
        mv = X - P; tg = mv - (mv * n).sum(-1, keepdims=True) * n; X = X - tg * np.where(toca > 0, atrito, 0) * w; Ve = (X - P) / dt; Ve = Ve * np.minimum(1, 1. / np.maximum(np.linalg.norm(Ve, axis=-1, keepdims=True), 1e-9)); P = X
        if t > passos * .7: Ve *= .92
    return P


def convexo(planos, k):
    """The body that planes bound, its edges eased by k: planos [(normal, distance)], each a function of P or a constant normal."""
    def d(P):
        D = np.stack([q(P) for _, q in planos], -1); m = D.max(-1, keepdims=True); w = np.exp((D - m) / k); s = w.sum(-1, keepdims=True); N = sum(w[..., i:i + 1] / s * (n(P) if callable(n) else np.broadcast_to(np.asarray(n, float), P.shape)) for i, (n, _) in enumerate(planos)); return m[..., 0] + k * np.log(s[..., 0]), N / np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-9)
    return d


def em(S, u, v):
    """The net S's surface at the lines u, v (0..1 of its breadth and of its length)."""
    q = np.meshgrid(np.asarray(u) * (S.shape[0] - 1), np.asarray(v) * (S.shape[1] - 1), indexing='ij'); return np.stack([nd.map_coordinates(S[..., k], q, order=3, mode='nearest') for k in range(3)], -1)
def linhas(passo_, *q): q = [x for i, x in enumerate(q) if not i or x > q[i - 1] + 1e-6]; return np.concatenate([[q[0]]] + [np.linspace(a, b, max(1, int(round((b - a) / passo_))) + 1)[1:] for a, b in zip(q, q[1:])])   # (even steps, with a line where each of q is)


class Pano:
    """A cloth at rest: its net S (n, m, 3), L metres across and H down. corte (u, v): the two corners of its foot are cut away, beyond u from its middle and v from its head (a bed with posts wants them so: each side falls straight by its post)."""
    def __init__(self, S, L, H, corte=None): self.S, self.L, self.H, self.aba, self.corte = S, L, H, 0., corte
    def vira(self, aba, esp=.009):
        """Its head turned back over it: aba metres of it, its other face seen. (Down it goes on from there: 0 is the turned edge.)"""
        S, h = self.S, self.H / (self.S.shape[1] - 1); k = int(round(aba / h)); N = f.grade(S).normais().reshape(S.shape); N = N if np.median(N[..., 1]) > 0 else -N; N = nd.gaussian_filter(N, (2, 2, 0)); N /= np.linalg.norm(N, axis=-1, keepdims=True); d = S[:, 0] - S[:, 1]; d /= np.linalg.norm(d, axis=-1, keepdims=True)
        q = np.arange(k, 0, -1); a = S[:, q] + N[:, q] * (esp * (1.6 + .5 * passo(0, 4, q)[None, :, None] - .7 * passo(k - 3, k, q)[None, :, None])); m = S[:, :1] + N[:, :1] * esp * .9 + d[:, None] * esp * 1.1; r = Pano(np.concatenate([a, m, S[:, 1:]], 1), self.L, h * (S.shape[1] - 1 + k), self.corte and (self.corte[0], self.corte[1] + h * k)); r.aba = h * k; return r
    def recorte(self, s, t):
        """How far a point is from the cut corners."""
        return np.full(np.shape(s), 9.) if not self.corte else np.hypot(np.clip(self.corte[0] - np.abs(s), 0, None), np.clip(self.corte[1] - t, 0, None))
    def beira(self, s, t):
        """How far a point of the cloth is from its nearest edge."""
        return np.minimum(np.minimum(np.minimum(self.L / 2 - np.abs(s), t), self.H - t), self.recorte(s, t))
    def _redes(self):
        """The net with its cut corners filled twice: going on from the sides, going on from the foot."""
        S, (cu, cv) = self.S, self.corte; n, m = S.shape[:2]; u, v = np.linspace(-self.L / 2, self.L / 2, n), np.linspace(0, self.H, m); i0, i1 = np.where(np.abs(u) <= cu + 1e-9)[0][[0, -1]]; j0 = np.where(v <= cv + 1e-9)[0][-1]; A, B = S.copy(), S.copy(); d = np.arange(1, m - j0)[None, :, None]
        for q in (slice(0, i0), slice(i1 + 1, n)): A[q, j0 + 1:] = S[q, j0:j0 + 1] + (S[q, j0:j0 + 1] - S[q, j0 - 3:j0 - 2]) / 3 * d
        B[:i0, j0 + 1:] = S[i0:i0 + 1, j0 + 1:] + (S[i0:i0 + 1, j0 + 1:] - S[i0 + 3:i0 + 4, j0 + 1:]) / 3 * np.arange(i0, 0, -1)[:, None, None]; B[i1 + 1:, j0 + 1:] = S[i1:i1 + 1, j0 + 1:] + (S[i1:i1 + 1, j0 + 1:] - S[i1 - 3:i1 - 2, j0 + 1:]) / 3 * np.arange(1, n - i1)[:, None, None]; return A, B
    def pele(self, tri, relevo=None, passo_=.0032, esp=.007, rede=.025, sob=.05):
        """→ (the high, the light one thinned to tri triangles), uv = u, v: metres across from its middle, metres down from its head's edge. Where its head is turned back it is two
        skins, each seen from its own side: the turned one goes round the fold, the other begins sob metres under its edge."""
        L, H, dobra = self.L, self.H, self.aba; cu, cv = self.corte or (L, 2 * H); vira = np.median(f.grade(self.S).normais()[:, 1]) < 0; duas = self._redes() if self.corte else (self.S,); altas, leves = [], []
        def lado(p, y0, y1, k):
            u, v = linhas(p, -L / 2, *((-cu, cu) if y1 > cv else ()), L / 2), linhas(p, y0, *((cv,) if y0 < cv < y1 else ()), y1); s, t = np.meshgrid(u, v, indexing='ij'); q = [em(S, u / L + .5, v / H) for S in duas]; N = [f.grade(A, vira=vira).normais().reshape(A.shape) * k for A in q]
            if len(q) > 1: w = (t <= cv + 1e-9)[..., None]; q, N = [np.where(w, *q)], [np.where(w, *N)]
            return q[0], N[0], s, t, np.clip(self.beira(s, t), 0, None)
        def rede_(P, s, t, k, A=None):
            m = f.grade(P, vira=vira != (k < 0), uv=np.stack([s, t], -1), A=A); c = (np.abs((s[:-1, :-1] + s[1:, 1:]) / 2) > cu) & ((t[:-1, :-1] + t[1:, 1:]) / 2 > cv)
            if c.any(): m.F = m.F[~c.ravel()]; m = f.enxuga(m)
            return m
        for y0, y1, k in ([(2 * dobra - sob, H, 1), (0, dobra + .012, -1)] if dobra else [(0, H, 1)]):
            A, N, s, t, b_ = lado(passo_, y0, y1, k); e = f.domo(b_, esp * 1.1); altas.append(rede_(A + N * (esp * e + (relevo(s, t) * e if relevo else 0))[..., None], s, t, k, dict(u=s.ravel(), v=t.ravel())))
            A, N, s, t, b_ = lado(rede, y0, y1, k); l = rede_(A + N * esp * .8, s, t, k); leves.append(f.Malha(l.V, l.tri(), uv=l.uv))
        area = [np.linalg.norm(np.cross(l.V[l.F[:, 1]] - l.V[l.F[:, 0]], l.V[l.F[:, 2]] - l.V[l.F[:, 0]]), axis=1).sum() for l in leves]; leves = [f.decima(l, int(tri * a / sum(area)), uv='mantem') for l, a in zip(leves, area)]; return f.junta(*altas), f.fecha_normais(f.junta(*[f.Malha(l.V, l.tri(), uv=l.uv) for l in leves]), 80)


def cobre(meia, alto, pe, cabeca, quadro, lado, frente, abre=.19, seed=3, lam=.17, dobra=.2, h=.012, passos=260, cava=(), r=.045, postes=(), caixa=None, corta=None):
    """A cover over a bed: meia the half width of the mattress, alto its top, pe where it ends, cabeca where the cover begins; quadro the frame (half width, half length, top) that its sides hang before;
    lado, frente: how much cloth goes over the sides and the foot; abre: how much wider its hem is cut; lam: how broad its folds are; cava [(x, z, a, b, deep)]: where someone sleeps; postes [(x, y, z, half sizes, r)]: blocks it falls over too; caixa (x, z): what it may not go past; corta (x, z): its two corners cut away from there on (Pano.corte)."""
    fw, fz, fy = quadro[0] + .008, quadro[1] + .008, quadro[2] + .006; g = np.random.default_rng(seed); L = 2 * (meia + lado); H = pe - cabeca + frente; nu, nv = int(L / h) + 1, int(H / h) + 1; s, t = np.meshgrid(np.linspace(-L / 2, L / 2, nu), np.linspace(0, H, nv), indexing='ij'); du, dv = L / (nu - 1), H / (nv - 1); T = pe - cabeca
    qs, qz = np.clip((np.abs(s) - (meia - .02)) / lado, 0, 1), np.clip((t - (T - .02)) / frente, 0, 1); U, V = du * (1 + abre * qz * (1 - .75 * qs)), dv * (1 + abre * qs * (1 - .75 * qz)); fundo = lambda x, z: sum(q * np.exp(-((x - a) / b) ** 2 - ((z - c) / e) ** 2) for a, c, b, e, q in cava) if cava else 0 * x
    def rampa(A, B): dx, dy = B[0] - A[0], B[1] - A[1]; l = math.hypot(dx, dy); return -dy / l, dx / l
    n1, n2 = rampa((meia, alto - r), (fw, fy)); m1, m2 = rampa((pe, alto - r), (fz, fy)); O = lambda P: 0 * P[..., 0]; sx = lambda P: np.sign(P[..., 0])
    chao = convexo([((0, 1, 0), lambda P: P[..., 1] - alto + fundo(P[..., 0], P[..., 2])), (lambda P: np.stack([sx(P) * n1, O(P) + n2, O(P)], -1), lambda P: (np.abs(P[..., 0]) - meia) * n1 + (P[..., 1] - alto + r) * n2), ((0, m2, m1), lambda P: (P[..., 2] - pe) * m1 + (P[..., 1] - alto + r) * m2), (lambda P: np.stack([sx(P), O(P), O(P)], -1), lambda P: np.abs(P[..., 0]) - fw), ((0, 0, 1), lambda P: P[..., 2] - fz)], .012); chao = cai.uniao(chao, *[cai.bloco(q[:3], q[3:6], q[6]) for q in postes]) if postes else chao
    fx, fk = np.clip(np.abs(s) - meia, 0, None), np.clip(t - T, 0, None); fz_ = g.uniform(0, TAU, 24)
    def ondas(q, d, k): q = q + d * .035 * np.sin(q * 5.1 + fz_[k + 4]); a = q * TAU / lam + 1.7 * np.sin(q * 3.7 + fz_[k]) + 1.2 * np.sin(q * 8.9 + fz_[k + 1]) + fz_[k + 2]; return (np.sin(a) + .25 * np.sin(2 * a + fz_[k + 5])) * (1 + .55 * np.sin(q * 5.9 + fz_[k + 3]))
    A = lam / math.pi * math.sqrt(abre); o1 = np.where(s > 0, ondas(t, qs, 0), ondas(t, qs, 8)) * A * qs; o2 = ondas(s, qz, 16) * A * qz; X = np.sign(s) * (np.minimum(np.abs(s), meia) + fx * .42 + o1 * .9 + .012 * qs); Z = cabeca + np.minimum(t, T) + fk * .42 + o2 * .9 + .012 * qz; Y = alto + .0045 - (fx ** 1.5 + fk ** 1.5) ** (1 / 1.5) * .86 - fundo(X, Z) * (1 - np.maximum(qs, qz))
    ate = None if caixa is None else (lambda P: np.stack([np.clip(P[..., 0], -caixa[0] + .008, caixa[0] - .008), P[..., 1], np.minimum(P[..., 2], caixa[1] - .008)], -1)); preso = ((np.abs(s) < meia - .12) & (t < T - .12) & (t > .06)).astype(float); corta = corta and (corta[0], corta[1] - cabeca); falta = (np.abs(s) > corta[0] + 1e-9) & (t > corta[1] + 1e-9) if corta else None
    return Pano(solta(np.stack([X, Y, Z], -1), U, V, chao, passos, preso=preso, dobra=dobra, ate=ate, falta=falta), L, H, corta)


def almofada(w, d, alto, seed=1, dente=(0., 0., .13, .09, .022), tri=230, folga=(.065, .115), passo_=.0032, relevo=None, baixo=.42):
    """A cushion w × d, alto thick at its middle: a sheet hung by its seam like a hammock — the seam drawn in between its four corners, so that the wool puckers along it — and turned over; dente (x, z, a, b, deep): where a head has lain.
    Its uv: metres on its upper face, its under one beside it."""
    h = .0085; L, D = w * (1 + folga[0]), d * (1 + folga[1]); nu, nv = int(L / h) + 1, int(D / h) + 1; a, b = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(-1, 1, nv), indexing='ij'); g = np.random.default_rng(seed); fz = g.uniform(0, TAU, 6); beira = np.maximum(np.abs(a), np.abs(b)); topo = alto * .62
    X = a * w / 2 * (1 - .055 * (1 - b ** 2) - .012 * np.sin(b * 9 + fz[0]) * (np.abs(a) > .99)); Z = b * d / 2 * (1 - .085 * (1 - a ** 2) - .014 * np.sin(a * 11 + fz[1]) * (np.abs(b) > .99)); Y = -topo * np.clip((1 - a ** 2) * (1 - b ** 2), 0, 1) ** .5 * .9 + .0025 * np.sin(a * 60 + fz[2]) * np.sin(b * 41 + fz[3]) * (beira < 1)
    cx, cz, ra, rb, fu = dente; teto = lambda P: -topo * (1 - .20 * (P[..., 0] / (w / 2)) ** 2 - .34 * (P[..., 2] / (d / 2)) ** 2) + fu * np.exp(-((P[..., 0] - cx) / ra) ** 2 - ((P[..., 2] - cz) / rb) ** 2); chao = lambda P: ((P[..., 1] - teto(P)) * .98, np.broadcast_to(np.array([0., 1, 0]), P.shape))
    S = solta(np.stack([X, Y, Z], -1), L / (nu - 1), D / (nv - 1), chao, 170, preso=(beira > .999).astype(float), dobra=.10, vies=.30, atrito=.15, esp=.001, voltas=16) * [1, -1, 1]
    na, nb = int(w / passo_), int(d / passo_); s, t = np.meshgrid(np.linspace(-w / 2, w / 2, na), np.linspace(-d / 2, d / 2, nb), indexing='ij'); F = cai.fina(S, na, nb); vira = np.median(f.grade(F).normais()[:, 1]) < 0; N = f.grade(F, vira=vira).normais().reshape(na, nb, 3); b_ = np.minimum(w / 2 - np.abs(s), d / 2 - np.abs(t)); e = .004 * f.domo(b_, .006) + (relevo(s, t) if relevo else 0) * np.clip(b_ / .006, 0, 1)
    alta = f.grade(F + N * e[..., None], vira=vira, uv=np.stack([s, t], -1), A=dict(u=s.ravel(), v=t.ravel())); ra_, rb_ = 26, 18; s1, t1 = np.meshgrid(np.linspace(-w / 2, w / 2, ra_), np.linspace(-d / 2, d / 2, rb_), indexing='ij'); l = f.grade(cai.fina(S, ra_, rb_) + f.grade(cai.fina(S, ra_, rb_), vira=vira).normais().reshape(ra_, rb_, 3) * .003, vira=vira, uv=np.stack([s1, t1], -1)); leve = f.decima(f.Malha(l.V, l.tri(), uv=l.uv), tri, uv='mantem')
    G = F[::3, ::3] * [1, -baixo, 1]; alta2 = f.grade(G, vira=not vira, uv=np.stack([s[::3, ::3] + w + .02, t[::3, ::3]], -1), A=dict(u=s[::3, ::3].ravel(), v=t[::3, ::3].ravel())); q = [np.linspace(-1, 1, 7), np.linspace(-1, 1, 5)]; i, j = (np.round((x + 1) / 2 * (n - 1)).astype(int) for x, n in zip(q, (na, nb))); K = F[np.ix_(i, j)] * [1, -baixo, 1]; l2 = f.grade(K, vira=not vira, uv=np.stack([s[np.ix_(i, j)] + w + .02, t[np.ix_(i, j)]], -1))
    return f.junta(alta, alta2), f.fecha_normais(f.junta(f.Malha(leve.V, leve.tri(), uv=leve.uv), f.Malha(l2.V, l2.tri(), uv=l2.uv)), 80)
