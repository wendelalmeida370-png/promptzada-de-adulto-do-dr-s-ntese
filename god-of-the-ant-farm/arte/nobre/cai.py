# cai: a cloth that falls — wool let down on a couch, a bed or a bench: it sags where nothing bears it, runs over the edge and hangs in folds by its
# own weight (position-based steps on a grid: the threads keep their length, a bend is resisted a little, what is under it is a distance
# field). Then the same cloth fine, for the high model, and in few triangles, for the light one: one drawing (s across, t down) serves both.
#
#   import cai
#   d = cai.uniao(cai.bloco((0, .2, 0), (.9, .3, .4), .04, afunda=lambda x, z: …), …)      what bears it
#   S = cai.solta(ini, .010, d, passos=420)          ini (nu, nv, 3): where its points begin; largura, altura: how long the cloth itself is
#   alta, leve = cai.pele(S, tri=1300, esp=.006, relevo=lambda s, t: …)
import ctypes, math, os, subprocess, tempfile
import numpy as np
from scipy import ndimage as nd
import forma as f


# (the threads: each point drawn to its neighbours along, down and across — their length kept —, to the next but one a little: that is the bend)
C = r"""
#include <math.h>
static void puxa(double *Q, const double *W, long a, long b, double L, double k) { double *A = Q + 3 * a, *B = Q + 3 * b, x = B[0] - A[0], y = B[1] - A[1], z = B[2] - A[2], l = sqrt(x * x + y * y + z * z), w = W[a] + W[b]; if (l < 1e-9 || w < 1e-9) return; double s = k * (l - L) / l / w, p = s * W[a], q = s * W[b]; A[0] += p * x; A[1] += p * y; A[2] += p * z; B[0] -= q * x; B[1] -= q * y; B[2] -= q * z; }
void voltas(double *Q, const double *W, int n, int m, double du, double dv, double dobra, int voltas) { double dg = sqrt(du * du + dv * dv);
  for (int v = 0; v < voltas; v++) for (int i0 = 0; i0 < n; i0++) for (int j0 = 0; j0 < m; j0++) { int i = v & 1 ? n - 1 - i0 : i0, j = v & 1 ? m - 1 - j0 : j0; long a = (long)i * m + j;
    if (i + 1 < n) puxa(Q, W, a, a + m, du, 1); if (j + 1 < m) puxa(Q, W, a, a + 1, dv, 1); if (i + 1 < n && j + 1 < m) puxa(Q, W, a, a + m + 1, dg, .45); if (i + 1 < n && j > 0) puxa(Q, W, a, a + m - 1, dg, .45); if (i + 2 < n) puxa(Q, W, a, a + 2 * m, 2 * du, dobra); if (j + 2 < m) puxa(Q, W, a, a + 2, 2 * dv, dobra); } }
"""
_fio = None
def fio():
    global _fio
    if _fio is None:
        d = tempfile.mkdtemp(prefix='cai'); c, so = os.path.join(d, 'cai.c'), os.path.join(d, 'cai.so'); open(c, 'w').write(C); subprocess.run(['gcc', '-O3', '-ffast-math', '-shared', '-fPIC', c, '-o', so, '-lm'], check=True); _fio = ctypes.CDLL(so); os.remove(c); os.remove(so); os.rmdir(d)
    return _fio


def bloco(c, m, r, afunda=None):
    """A box of half sizes m round c, its edges round by r; afunda(x, z): how deep its top is pressed. → d(P): (distance, the way out)"""
    c, q = np.asarray(c, float), np.asarray(m, float) - r
    def d(P):
        p = P - c
        if afunda is not None: p = p + np.stack([0 * p[..., 0], afunda(P[..., 0], P[..., 2]), 0 * p[..., 0]], -1)
        e = np.abs(p) - q; g = np.maximum(e, 0); L = np.linalg.norm(g, axis=-1); k = e.argmax(-1); den = np.eye(3)[k] * np.sign(p); n = np.where((L > 1e-9)[..., None], g * np.sign(p) / np.maximum(L, 1e-9)[..., None], den); return L + np.minimum(e.max(-1), 0) - r, n
    return d


def uniao(*ds):
    def d(P):
        a, n = ds[0](P)
        for g in ds[1:]: b, m = g(P); k = b < a; a, n = np.where(k, b, a), np.where(k[..., None], m, n)
        return a, n
    return d


def solta(ini, du, dv, chao, passos=420, voltas=9, esp=.004, dobra=.18, atrito=.35, preso=None, ar=.985):
    """The points ini, du apart in the cloth along the first way and dv along the second, let go over chao. preso: a mask of the points held where they begin. → (nu, nv, 3)"""
    P = ini.astype(float).copy(); V = P * 0; dt = 1 / 90; g = np.array([0, -9.8, 0]); livre = np.ones(P.shape[:2]) if preso is None else 1.0 - preso; w = livre[..., None]; W = np.ascontiguousarray(livre); ponta = lambda a: a.ctypes.data_as(ctypes.c_void_p)
    for t in range(passos):
        X = np.ascontiguousarray(P + (V * dt * ar + g * dt * dt) * w); fio().voltas(ponta(X), ponta(W), P.shape[0], P.shape[1], ctypes.c_double(du), ctypes.c_double(dv), ctypes.c_double(dobra), voltas)
        e, n = chao(X); toca = np.clip(esp - e, 0, None)[..., None]; X = X + n * toca * w; mv = X - P; tg = mv - (mv * n).sum(-1, keepdims=True) * n; X = X - tg * np.where(toca > 0, atrito, 0) * w
        V = (X - P) / dt; vm = np.linalg.norm(V, axis=-1, keepdims=True); V = V * np.minimum(1, 1.2 / np.maximum(vm, 1e-9)); P = X
        if t > passos * .7: V *= .93
    return P


def fina(S, nu, nv):
    """The same cloth with nu × nv points (a cubic surface through the net's)."""
    n, m = S.shape[:2]; q = np.meshgrid(np.linspace(0, n - 1, nu), np.linspace(0, m - 1, nv), indexing='ij'); return np.stack([nd.map_coordinates(S[..., k], q, order=3, mode='nearest') for k in range(3)], -1)


def pele(S, L, H, tri, passo=.0026, esp=.005, relevo=None, mascaras=None, verso=True, rede=(26, 34)):
    """The cloth's two faces: L × H metres of it, relevo(s, t) metres out of its face, mascaras(s, t) → {name: 0..1}. The light one a net thinned to tri triangles, its picture the cloth itself. → (high, light)"""
    a, b = int(L / passo), int(H / passo); A = fina(S, a, b); s, t = np.meshgrid(np.linspace(0, L, a), np.linspace(0, H, b), indexing='ij'); up = f.grade(A).normais()[:, 1].reshape(a, b); vira = np.median(up) < 0
    def face(P, s, t, sg, cheia): uv = np.stack([s, -t] if not vira else [s, t], -1) + (0 if sg > 0 else [L + .02, 0]); return f.grade(P, vira=vira if sg > 0 else not vira, uv=uv, A=({k: v.ravel() for k, v in mascaras(s, t).items()} if cheia and mascaras and sg > 0 else None))
    N = f.grade(A, vira=vira).normais().reshape(a, b, 3); beira = np.minimum(np.minimum(s, L - s), np.minimum(t, H - t)); vira_b = f.domo(beira, esp * 1.2); alta = face(A + N * (esp * vira_b + (relevo(s, t) * vira_b if relevo else 0))[..., None], s, t, 1, True)
    r = fina(S, *rede); s1, t1 = np.meshgrid(np.linspace(0, L, rede[0]), np.linspace(0, H, rede[1]), indexing='ij'); n1 = f.grade(r, vira=vira).normais().reshape(*rede, 3); l = face(r + n1 * esp * .8, s1, t1, 1, False); leve = f.decima(f.Malha(l.V, l.tri(), uv=l.uv), tri, uv='mantem') if len(l.tri()) > tri else f.Malha(l.V, l.tri(), uv=l.uv)
    if verso: b_ = 4; q = (slice(None, None, 2), slice(None, None, 2)); alta = f.junta(alta, face(A[::b_, ::b_], s[::b_, ::b_], t[::b_, ::b_], -1, False)); v = face(r[q], s1[q], t1[q], -1, False); leve = f.junta(f.Malha(leve.V, leve.tri(), uv=leve.uv), f.Malha(v.V, v.tri(), uv=v.uv))
    return alta, f.fecha_normais(leve, 75)
