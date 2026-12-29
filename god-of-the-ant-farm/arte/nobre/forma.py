# forma: the sculptor's workshop of the noble art — shapes with their relief as true geometry (the high model), the light
# model the game draws, and the bake from one to the other (forno.py): relief, shade of the hollows, curvature, masks.
# Metres, Y up, the front toward +Z (the pack's frame: planos/vitrine.md §3). Deterministic: no chance drawn anywhere but
# from seeded tables. How to make a model with it, the times and the traps: arte/nobre/LEIA.md.
#
#   Malha          points, faces, attributes (masks), uv — high and light alike
#   torno, varre, placa, folha, voluta…   analytic shapes, high (with a relief) or light (with their uv in metres)
#   barro, tubo…   clay (distance fields, ../corpo_sdf.py), then esculpe / desloca / remalha / decima
#   Peca           a piece: its high, its light, how many times it stands and where
#   grava          pieces → one atlas of baked maps; Peca's light with their uv in it → lods() for pacote.py
import math, os, sys, time
import numpy as np
from scipy import ndimage as nd, sparse as sp, spatial

AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (AQUI, os.path.dirname(AQUI)) if p not in sys.path]
import corpo_sdf as CS
from corpo_sdf import Sphere, Ellipsoid, RoundCone, RBox, Plane, Torus, Custom, Prim, rot_x, rot_y, rot_z, frame_from, smin, smax  # noqa: F401 (the ateliers' clay)
TAU = 2 * math.pi


# ------------------------------ small tools ------------------------------
def v3(*a): return np.array(a, float)
def nrm(a): a = np.asarray(a, float); return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)
def passo(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)  # (smoothstep)
def mat(R=None, t=(0, 0, 0), s=1.0):
    M = np.eye(4); M[:3, :3] = (np.eye(3) if R is None else np.asarray(R, float)) * s if np.isscalar(s) else (np.eye(3) if R is None else np.asarray(R, float)) @ np.diag(s); M[:3, 3] = t; return M
ESPELHO = np.diag([-1.0, 1, 1, 1])  # (the other side: x → −x)
def giros(n, ini=0.0): return [mat(rot_y(ini + TAU * k / n)) for k in range(n)]


def suave(pts, n, fecha=False):
    """A smooth line (Catmull-Rom, centripetal enough) through the points, n samples evenly spaced along it."""
    p = np.asarray(pts, float); k = len(p); q = np.concatenate([p[-1:], p, p[:2]]) if fecha else np.concatenate([2 * p[:1] - p[1:2], p, 2 * p[-1:] - p[-2:-1]])
    out = []; m = 24
    for i in range(k if fecha else k - 1):
        a, b, c, d = q[i], q[i + 1], q[i + 2], q[i + 3]; t = np.linspace(0, 1, m, endpoint=False)[:, None]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(p[:1] if fecha else p[-1:]); return reparte(np.concatenate(out), n)


def reparte(p, n):
    """A line sampled again at n even steps of its length."""
    p = np.asarray(p, float); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); t = np.linspace(0, s[-1], n)
    return np.stack([np.interp(t, s, p[:, k]) for k in range(p.shape[1])], 1)


def perfil(*passos, h=.002):
    """A moulding's profile [(r, y), …] from its parts, in order from the first point: ('p', r, y) a corner; ('r', r, y) a rounded
    way there bulging outward (a torus, an ovolo), ('c', r, y) a hollow (a scotia, a cavetto), ('s', r, y) an S (a cyma), each
    sampled every h metres. Returns (dense, corners): the high's line, and the few points a light model needs."""
    P = [np.array(passos[0][1:], float)]; Q = [P[0]]; cant = [0]
    for q in passos[1:]:
        k, b = q[0], np.array(q[1:3], float); a = P[-1]; L = np.linalg.norm(b - a); n = max(2, int(L * 1.6 / h)); t = np.linspace(0, 1, n + 1)[1:]
        if k == 'p': new = a + (b - a) * t[:, None]; few = [b]
        else:
            d = b - a; f = q[3] if len(q) > 3 else .5; o = np.array([d[1], -d[0]]) * (1 if k == 'r' else -1)  # (outward: the right of the way up)
            def curva(t):
                if k == 's': return a + d * t[:, None] + np.outer(np.sin(t * TAU) * .16 * f * 2, [d[1], -d[0]])
                # (half an ellipse over the chord, its height f times the chord)
                th = t * math.pi; return a + np.outer((1 - np.cos(th)) / 2, d) + np.outer(np.sin(th) * f, o)
            new = curva(t); m = q[4] if len(q) > 4 else (4 if k != 's' else 5); few = list(curva(np.linspace(0, 1, m + 1)[1:]))
        P += list(new); Q += few; cant.append(len(Q) - 1)
    return np.array(P), np.array(Q)


# ------------------------------ a mesh ------------------------------
class Malha:
    """V (n, 3); F (m, 3) or (m, 4); A: name → a number a point (a mask); uv (n, 2) and N (n, 3) when it is a light one."""
    def __init__(self, V, F, A=None, uv=None, N=None):
        self.V = np.asarray(V, float); self.F = np.asarray(F, np.int64); self.A = {k: np.broadcast_to(np.asarray(v, np.float32), (len(self.V),)).copy() for k, v in (A or {}).items()}
        self.uv = None if uv is None else np.asarray(uv, float); self.N = None if N is None else np.asarray(N, float)
    def copia(self): return Malha(self.V.copy(), self.F.copy(), {k: v.copy() for k, v in self.A.items()}, None if self.uv is None else self.uv.copy(), None if self.N is None else self.N.copy())
    def tri(self):
        if self.F.shape[1] == 3: return self.F
        a, b, c, d = self.F.T; V = self.V; s = np.einsum('ij,ij->i', V[a] - V[c], V[a] - V[c]) <= np.einsum('ij,ij->i', V[b] - V[d], V[b] - V[d])
        T = np.where(s[:, None], np.stack([a, b, c], 1), np.stack([a, b, d], 1)); U = np.where(s[:, None], np.stack([a, c, d], 1), np.stack([b, c, d], 1)); return np.concatenate([T, U])
    def move(self, M):
        M = np.asarray(M, float); o = self.copia(); o.V = self.V @ M[:3, :3].T + M[:3, 3]
        if np.linalg.det(M[:3, :3]) < 0: o.F = o.F[:, ::-1]
        if self.N is not None: o.N = nrm(self.N @ np.linalg.inv(M[:3, :3]))
        return o
    def t(self, x=0, y=0, z=0): return self.move(mat(t=(x, y, z)))
    def r(self, R): return self.move(mat(R))
    def s(self, *k): return self.move(np.diag([*(k if len(k) == 3 else k * 3), 1.0]))
    def marca(self, **k):
        for n, v in k.items(): self.A[n] = np.broadcast_to(np.asarray(v, np.float32), (len(self.V),)).copy()
        return self
    def normais(self):
        T = self.tri(); V = self.V; n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N = np.zeros_like(V)
        for k in range(3): N += np.stack([np.bincount(T[:, k], n[:, a], len(V)) for a in range(3)], 1)
        return nrm(N)
    def desloca(self, f, N=None):
        """Every point moved along its normal by f(V, N) metres (the sculptor's chisel: a relief as true geometry)."""
        N = self.normais() if N is None else N; d = np.asarray(f(self.V, N) if callable(f) else f, float); o = self.copia(); o.V = o.V + N * d.reshape(-1, 1); return o
    def arestas(self):
        F = self.F; E = np.concatenate([F[:, [k, (k + 1) % F.shape[1]]] for k in range(F.shape[1])]); E = np.sort(E, 1); return np.unique(E, axis=0)
    def viz(self):
        F = self.F.astype(np.int32); n = len(self.V); k = F.shape[1]; i = np.concatenate([F[:, q] for q in range(k)]); j = np.concatenate([F[:, (q + 1) % k] for q in range(k)])
        A = sp.csr_matrix((np.ones(len(i) * 2, np.float32), (np.concatenate([i, j]), np.concatenate([j, i]))), (n, n)); g = np.maximum(np.asarray(A.sum(1)).ravel(), 1); A.data /= np.repeat(g, np.diff(A.indptr)); return A
    def suaviza(self, it=3, k=.5, peso=None):
        """Laplace, with Taubin's way back: rounder, not smaller."""
        W = self.viz(); o = self.copia(); p = 1.0 if peso is None else np.asarray(peso)[:, None]
        for _ in range(it): o.V += k * p * (W @ o.V - o.V); o.V -= (k * 1.04) * p * (W @ o.V - o.V)
        return o
    def curva(self, r=2):
        """The curvature at each point, about −1 (a hollow) to 1 (an edge), over r rings of neighbours."""
        W = self.viz(); N = self.normais(); q = self.F[::max(1, len(self.F) // 20000)]; h = np.median(np.linalg.norm(self.V[q[:, 0]] - self.V[q[:, 1]], axis=1)); B = self.V
        for _ in range(r): B = W @ B
        c = np.einsum('ij,ij->i', self.V - B, N) / (h * math.sqrt(r)); 
        for _ in range(max(1, r // 2)): c = W @ c
        return np.clip(c * 3.0, -1, 1)


def junta(*ms):
    ms = [m for q in ms for m in (q if isinstance(q, (list, tuple)) else [q])]; q4 = all(m.F.shape[1] == 4 for m in ms); n = 0; F = []; ks = {k for m in ms for k in m.A}
    for m in ms: F.append((m.F if q4 else m.tri()) + n); n += len(m.V)
    uv = np.concatenate([m.uv for m in ms]) if all(m.uv is not None for m in ms) else None; N = np.concatenate([m.N for m in ms]) if all(m.N is not None for m in ms) else None
    return Malha(np.concatenate([m.V for m in ms]), np.concatenate(F), {k: np.concatenate([m.A.get(k, np.zeros(len(m.V), np.float32)) for m in ms]) for k in ks}, uv, N)


# ------------------------------ analytic shapes ------------------------------
# (each gives a grid of points and its uv in metres; the high takes a relief, the light goes with few steps; the same uv in both, so a relief
# and its mask may be drawn once, as a picture)
def grade(P, fecha_u=False, fecha_v=False, vira=False, uv=None, A=None):
    """A grid of points P[i (u), j (v), 3] sewn in quads, facing u × v. fecha: the last meets the first."""
    nu, nv = P.shape[:2]; id = np.arange(nu * nv).reshape(nu, nv)
    a = np.concatenate([id, id[:1]]) if fecha_u else id; a = np.concatenate([a, a[:, :1]], 1) if fecha_v else a
    F = np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1, 4)
    return Malha(P.reshape(-1, 3), F[:, ::-1] if vira else F, A, None if uv is None else uv.reshape(-1, 2))


def le_img(H, u, v, w, h, rep=True, ordem=1):
    """A picture H (its first row the top) of w × h metres read at (u, v) metres, v up; it repeats along u."""
    n, m = H.shape[:2]; x = np.asarray(u, float) / w * m - .5; y = (1 - np.asarray(v, float) / h) * n - .5
    if rep: x = np.mod(x, m)
    y = np.clip(y, 0, n - 1); return nd.map_coordinates(H, [y.ravel(), x.ravel()], order=ordem, mode='grid-wrap' if rep else 'nearest').reshape(np.shape(x)).astype(np.float32)


def torno(prof, n, relevo=None, arco=(0, TAU), A=None):
    """A turned shape, high: prof [(r, y)] from the foot up (the outside to the right of the way), n steps round.
    relevo(u, v, ang, y) → metres outward, or (metres, {mask: number}); u metres round at the widest, v metres along the profile."""
    p = np.asarray(prof, float); full = arco[1] - arco[0] >= TAU - 1e-6; a = np.linspace(arco[0], arco[1], n, endpoint=not full); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    t = np.gradient(p, axis=0); t = nrm(t); nn = np.stack([t[:, 1], -t[:, 0]], 1); R = p[:, 0].max(); U, V = np.meshgrid(a * R, s, indexing='ij'); d = 0; dr = 0; A = dict(A or {})
    if relevo is not None:
        d = relevo(U, V, U / R, np.broadcast_to(p[:, 1], U.shape))
        if isinstance(d, tuple): d, B = d; B = dict(B); dr = B.pop('raio', 0); A.update({k: np.broadcast_to(q, U.shape).ravel() for k, q in B.items()})  # (raio: straight out from the axis — flutes, whatever the moulding under them does)
    d = np.broadcast_to(np.asarray(d, float), U.shape); r = p[:, 0] + nn[:, 0] * d + dr; y = p[:, 1] + nn[:, 1] * d; P = np.stack([r * np.sin(a)[:, None], np.broadcast_to(y, r.shape), r * np.cos(a)[:, None]], -1); A = {k: np.broadcast_to(q, (P.shape[0] * P.shape[1],)) for k, q in A.items()}
    return grade(P, fecha_u=full, uv=np.stack([U, V], -1), A=A)


def torno_leve(prof, n, arco=(0, TAU), quina=42, folga=.004, m=None):
    """The turned shape's light one: the profile's few corners, n steps round, its uv in metres (split where the profile turns sharp)."""
    p = np.asarray(prof, float); a = np.linspace(arco[0], arco[1], n + 1); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); R = p[:, 0].max(); t = nrm(np.diff(p, axis=0)); out = []; i0 = 0; off = 0
    cut = [i for i in range(1, len(p) - 1) if math.degrees(math.acos(np.clip(t[i - 1] @ t[i], -1, 1))) > quina] + [len(p) - 1]
    for k in cut:
        q = p[i0:k + 1]; tt = t[i0:k]; ts = nrm(np.concatenate([tt[:1], tt[:-1] + tt[1:], tt[-1:]])) if len(tt) > 1 else np.repeat(tt, 2, 0); nn = np.stack([ts[:, 1], -ts[:, 0]], 1)
        P = np.stack([np.outer(np.sin(a), q[:, 0]), np.broadcast_to(q[:, 1], (len(a), len(q))), np.outer(np.cos(a), q[:, 0])], -1); N = np.stack([np.outer(np.sin(a), nn[:, 0]), np.broadcast_to(nn[:, 1], (len(a), len(q))), np.outer(np.cos(a), nn[:, 0])], -1)
        U, V = np.meshgrid((a - a[0]) * R, s[i0:k + 1] + off, indexing='ij'); g = grade(P, uv=np.stack([U, V], -1)); g.N = N.reshape(-1, 3); out.append(limpa(g)); i0 = k; off += folga
    return junta(out)


def torneado(prof, n, quina=72):
    """The turned light piece, its flat rings laid flat in the picture — one frame for all their faces, no star of creases on a dish — and its steep walls
    unrolled, each at its own girth; its corners sharp only where the profile turns more than quina."""
    p = np.asarray(prof, float); d = np.diff(p, axis=0); g = nrm(d); a = np.linspace(0, TAU, n + 1); s = np.r_[0, np.cumsum(np.linalg.norm(d, axis=1))]; m = len(d); pl = np.where(np.abs(d[:, 1]) < .8 * np.abs(d[:, 0]), np.sign(d[:, 0]), 0); L = []; k = 0
    vivo = lambda i: i in (0, m) or math.degrees(math.acos(np.clip(g[i - 1] @ g[i], -1, 1))) > quina; tg = lambda i, e: g[e] if vivo(i) else nrm(g[i - 1] + g[i])
    while k < m:
        j = k
        while j + 1 < m and pl[j + 1] == pl[k]: j += 1
        r = p[k:j + 2, 0].mean()
        for e in range(k, j + 1):
            q = p[e:e + 2]; ts = np.stack([tg(e, e), tg(e + 1, e)]); X = lambda R, Y: np.stack([np.outer(np.sin(a), R), np.broadcast_to(Y, (len(a), 2)), np.outer(np.cos(a), R)], -1); P = X(q[:, 0], q[:, 1]); uv = P[..., [0, 2]] + [k, 0] if pl[k] else np.stack(np.meshgrid(a * r, s[e:e + 2] + k, indexing='ij'), -1); G = grade(P, uv=uv); G.N = X(ts[:, 1], -ts[:, 0]).reshape(-1, 3); L.append(G)
        k = j + 1
    G = junta(*L); w = np.unique(np.round(np.concatenate([G.V / 1e-6, G.N * 1e4, G.uv * 1e6], 1)).astype(np.int64), axis=0, return_index=True, return_inverse=True); return limpa(Malha(G.V[w[1]], w[2].ravel()[G.F], None, G.uv[w[1]], G.N[w[1]]))


def limpa(m, eps=1e-9):
    """Without its faces of no area (a pole of a turned shape)."""
    T = m.tri(); a = np.linalg.norm(np.cross(m.V[T[:, 1]] - m.V[T[:, 0]], m.V[T[:, 2]] - m.V[T[:, 0]]), axis=1); o = m.copia(); o.F = T[a > eps]; return enxuga(o)


def partes(m):
    """Which loose part each face is of."""
    F = m.F; n = len(m.V); E = np.concatenate([F[:, [0, k]] for k in range(1, F.shape[1])]); return sp.csgraph.connected_components(sp.coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (n, n)), directed=False)[1][F[:, 0]]


def grandes(m, frac=.01):
    """Without the crumbs: only the loose parts with at least frac of the faces."""
    F = m.F; k = partes(m); c = np.bincount(k); o = m.copia(); o.F = F[c[k] >= frac * len(F)]; return enxuga(o)


def tampa(m):
    """A cut shape closed: each open rim filled from its middle. (A skin laid over an open shell — leve_de — also lines its inside, and the two sides, cut down to a few triangles, show through each other.)"""
    T = m.tri(); n = len(m.V); E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]).astype(np.int64); k, inv = E[:, 0] * n + E[:, 1], E[:, 1] * n + E[:, 0]; B = E[~np.isin(k, inv)]
    if not len(B): return m
    u = np.unique(B); q = np.full(n, -1); q[u] = np.arange(len(u)); a, b = q[B[:, 0]], q[B[:, 1]]; k = sp.csgraph.connected_components(sp.coo_matrix((np.ones(len(a)), (a, b)), (len(u), len(u))), directed=False)[1]; c = np.stack([np.bincount(k, m.V[u, j]) for j in range(3)], 1) / np.bincount(k)[:, None]
    return Malha(np.concatenate([m.V, c]), np.concatenate([T, np.stack([B[:, 1], B[:, 0], n + k[a]], 1)]), {j: np.concatenate([v, np.zeros(len(c), v.dtype)]) for j, v in m.A.items()})


def enxuga(m):
    """Without the points no face uses."""
    u = np.unique(m.F); k = np.full(len(m.V), -1); k[u] = np.arange(len(u)); return Malha(m.V[u], k[m.F], {q: v[u] for q, v in m.A.items()}, None if m.uv is None else m.uv[u], None if m.N is None else m.N[u])


def quadros(C, up=None, fecha=False):
    """The frames along a path C (n, 3): T along it, N and B across, carried without twist (or N kept toward up)."""
    C = np.asarray(C, float); T = np.gradient(C, axis=0) if not fecha else (np.roll(C, -1, 0) - np.roll(C, 1, 0)); T = nrm(T); N = np.zeros_like(T)
    if up is not None:
        U = np.broadcast_to(np.asarray(up, float), T.shape); N = nrm(U - T * np.einsum('ij,ij->i', U, T)[:, None])
    else:
        a = np.eye(3)[np.argmin(np.abs(T[0]))]; N[0] = nrm(a - T[0] * (a @ T[0]))
        for i in range(1, len(T)): q = N[i - 1] - T[i] * (N[i - 1] @ T[i]); N[i] = nrm(q)
    return T, N, np.cross(T, N)


def varre(sec, C, escala=None, up=None, giro=None, fecha=False, sec_fecha=True, relevo=None, A=None, tampas=True, emenda=False):
    """A section sec [(n, b)] (counter-clockwise seen against the way: its outside outward) swept along the path C: a stem, a
    volute's band, a moulding. escala a number (or (sn, sb)) a point of the path; giro an angle; relevo(u, v) metres outward.
    emenda (for a light one): where the section closes, and the path, the first point is said again — the strip that closes them has then a place of its
    own in the picture; without it that strip reads the whole picture backwards, and the oven lays it over all the others (L-2689)."""
    C = np.asarray(C, float); s = np.asarray(sec, float); T, N, B = quadros(C, up, fecha); k = len(C); e = np.ones((k, 2)) if escala is None else np.broadcast_to(np.asarray(escala, float).reshape(k, -1), (k, 2))
    if giro is not None: g = np.broadcast_to(np.asarray(giro, float), (k,)); N, B = N * np.cos(g)[:, None] + B * np.sin(g)[:, None], B * np.cos(g)[:, None] - N * np.sin(g)[:, None]
    q = s[None] * e[:, None]; dv = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); ss = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(s, axis=0), axis=1))]); U, V = np.meshgrid(dv, ss, indexing='ij')
    if relevo is not None:
        t = nrm(np.roll(s, -1, 0) - np.roll(s, 1, 0)) if sec_fecha else nrm(np.gradient(s, axis=0)); o = np.stack([t[:, 1], -t[:, 0]], 1); q = q + o[None] * np.asarray(relevo(U, V))[..., None]
    P = C[:, None] + N[:, None] * q[..., :1] + B[:, None] * q[..., 1:]
    if emenda: return _emenda(P, dv, ss, s, C, fecha, sec_fecha, tampas)
    m = grade(P, fecha_u=fecha, fecha_v=sec_fecha, vira=True, uv=np.stack([U, V], -1), A={k2: np.broadcast_to(v if np.ndim(v) != 1 or len(v) != k else np.asarray(v)[:, None], U.shape).ravel() for k2, v in (A or {}).items()})
    if tampas and sec_fecha and not fecha:
        c = [P[0].mean(0), P[-1].mean(0)]; n = len(m.V); ns = len(s); i = np.arange(ns); j = (i + 1) % ns; l = (k - 1) * ns
        F = np.concatenate([m.tri(), np.stack([np.full(ns, n), j, i], 1), np.stack([np.full(ns, n + 1), l + i, l + j], 1)])
        m = Malha(np.concatenate([m.V, c]), F, {q2: np.concatenate([v, [v[0], v[-1]]]) for q2, v in m.A.items()}, np.concatenate([m.uv, m.uv[[0, -1]]]))
    return m


def vara(sec, C, escala=None, up=None, giro=None, fecha=False, pontas=False):
    """The light one of what varre sweeps — a rope, a handle, a ring —: its picture unrolled once round from an open seam. (varre sews its last side to its
    first, and in the picture that side lies back over all the others: every side then wore the last one's relief — L-2345.) pontas: its two ends closed,
    each in its own place of the picture."""
    s = np.asarray(sec, float); C = np.asarray(C, float); k, n = len(C), len(s); P = varre(s, C, escala, up, giro, fecha, tampas=False).V.reshape(k, n, 3); P = np.concatenate([P, P[:, :1]], 1)
    if fecha: P = np.concatenate([P, P[:1]])
    passo_ = lambda e: np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=e), axis=2).mean(1 - e))]); m = [grade(P, vira=True, uv=np.stack(np.meshgrid(passo_(0), passo_(1), indexing='ij'), -1))]
    if pontas and not fecha:
        for a, z in ((0, 1), (-1, -2)):
            R = P[a, :-1]; c = R.mean(0); t = nrm(c - P[z, :-1].mean(0)); x = nrm(R[0] - c); y = np.cross(t, x); i = np.arange(n); F = np.stack([np.full(n, n), i, (i + 1) % n], 1); V = np.concatenate([R, [c]])
            if np.cross(R[0] - c, R[1] - c) @ t < 0: F = F[:, ::-1]
            m.append(Malha(V, F, uv=np.stack([(V - c) @ x, (V - c) @ y], 1) - [1.0 + a, 1.0]))
    return m[0] if len(m) == 1 else junta(*m)


def _emenda(P, dv, ss, s, C, fecha, sec_fecha, tampas):
    """The swept light one whose closing strips have their own uv (varre)."""
    if sec_fecha: P = np.concatenate([P, P[:, :1]], 1); ss = np.r_[ss, ss[-1] + np.linalg.norm(s[0] - s[-1])]
    if fecha: P = np.concatenate([P, P[:1]]); dv = np.r_[dv, dv[-1] + np.linalg.norm(C[0] - C[-1])]
    k, n = P.shape[:2]; m = grade(P, vira=True, uv=np.stack(np.meshgrid(dv, ss, indexing='ij'), -1))
    if not (tampas and sec_fecha and not fecha): return m
    i = np.arange(n - 1); c = len(m.V); l = (k - 1) * n; return Malha(np.concatenate([m.V, [P[0, :-1].mean(0), P[-1, :-1].mean(0)]]), np.concatenate([m.tri(), np.stack([np.full(n - 1, c), i + 1, i], 1), np.stack([np.full(n - 1, c + 1), l + i, l + i + 1], 1)]), None, np.concatenate([m.uv, m.uv[[0, l]]]))


def redonda(n, r=1.0, r2=None): a = np.arange(n) * TAU / n; return np.stack([np.cos(a) * r, np.sin(a) * (r2 or r)], 1)


def placa(w, h, nx, ny, relevo=None, A=None, borda=0.0):
    """A panel w × h facing +Z, its middle at the origin: relevo(x, y) metres out, or (metres, {mask}). borda: its edge folded back."""
    x = np.linspace(-w / 2, w / 2, nx); y = np.linspace(-h / 2, h / 2, ny); X, Y = np.meshgrid(x, y, indexing='ij'); d = np.zeros_like(X); A = dict(A or {})
    if relevo is not None:
        d = relevo(X, Y)
        if isinstance(d, tuple): d, B = d; A.update(B)
    P = np.stack([X, Y, np.broadcast_to(d, X.shape)], -1); uv = np.stack([X + w / 2, Y + h / 2], -1)
    if borda:
        P = np.pad(P, ((1, 1), (1, 1), (0, 0)), mode='edge'); P[0, :, 2] = P[-1, :, 2] = -borda; P[:, 0, 2] = P[:, -1, 2] = -borda; uv = np.pad(uv, ((1, 1), (1, 1), (0, 0)), mode='edge'); A = {k: np.pad(np.broadcast_to(v, X.shape), 1, mode='edge') for k, v in A.items()}
    return grade(P, uv=uv, A={k: np.broadcast_to(v, P.shape[:2]).ravel() for k, v in A.items()})


def caixa(w, h, d, r=0.0, folga=.004, faces='xXyYzZ'):
    """A light box (its middle at the origin), each face its own island of uv in metres; r: a bevel all round (its faces with the big ones)."""
    out = []; u0 = 0
    for f in faces:
        ax = 'xyz'.index(f.lower()); sg = 1 if f.isupper() else -1; D = np.array([w, h, d]) / 2; n = np.zeros(3); n[ax] = sg; a, b = {0: (2, 1), 1: (0, 2), 2: (0, 1)}[ax]; ua = np.zeros(3); ua[a] = 1; ub = np.zeros(3); ub[b] = 1
        if np.dot(np.cross(ua, ub), n) < 0: ua = -ua
        c = n * D[ax]; xs = [-D[a], -D[a] + r, D[a] - r, D[a]] if r else [-D[a], D[a]]; ys = [-D[b], -D[b] + r, D[b] - r, D[b]] if r else [-D[b], D[b]]; X, Y = np.meshgrid(xs, ys, indexing='ij'); P = c + X[..., None] * ua + Y[..., None] * ub; N = np.broadcast_to(n, P.shape).copy()
        if r:  # (the bevel: the rim of the face drawn in by half of it, its normal leaning out — two neighbours meet in a round edge)
            rim = (np.abs(X) > D[a] - 1e-9).astype(float), (np.abs(Y) > D[b] - 1e-9).astype(float); k = r * (1 - 1 / math.sqrt(2)); P = P - n * (np.maximum(*rim) * k)[..., None] - ua * (np.sign(X) * rim[0] * k)[..., None] - ub * (np.sign(Y) * rim[1] * k)[..., None]; N = nrm(N + ua * (np.sign(X) * rim[0])[..., None] + ub * (np.sign(Y) * rim[1])[..., None])
        g = grade(P, uv=np.stack([X + D[a] + u0, Y + D[b]], -1)); g.N = N.reshape(-1, 3); out.append(g); u0 += 2 * D[a] + folga
    return junta(out)


def caixa_alta(w, h, d, r=.003, passo=.004, relevo=None, max_n=600):
    """A high box: rounded by r, its faces fine enough for a relief: relevo(face, a, b) with face in 'xXyYzZ', a and b metres on it."""
    out = []
    for f in 'xXyYzZ':
        ax = 'xyz'.index(f.lower()); sg = 1 if f.isupper() else -1; D = np.array([w, h, d]) / 2; n = np.zeros(3); n[ax] = sg; a, b = {0: (2, 1), 1: (0, 2), 2: (0, 1)}[ax]; ua = np.zeros(3); ua[a] = 1; ub = np.zeros(3); ub[b] = 1
        if np.dot(np.cross(ua, ub), n) < 0: ua = -ua
        def eixo(L): m = int(min(max_n, max(4, 2 * L / passo))); q = np.linspace(-L + r, L - r, m) if L > r else np.array([0.0]); t = np.linspace(0, 1, 5)[:-1]; return np.concatenate([-L + r * t, q, L - r * t[::-1]])
        xs, ys = eixo(D[a]), eixo(D[b]); X, Y = np.meshgrid(xs, ys, indexing='ij'); cx, cy = np.clip(X, -D[a] + r, D[a] - r), np.clip(Y, -D[b] + r, D[b] - r); q = nrm((X - cx)[..., None] * ua + (Y - cy)[..., None] * ub + n * r)
        P = cx[..., None] * ua + cy[..., None] * ub + n * (D[ax] - r) + q * r; A = {}
        if relevo is not None:
            e = relevo(f, X, Y); 
            if isinstance(e, tuple): e, A = e
            P = P + q * np.asarray(e)[..., None]
        out.append(grade(P, A={k: np.broadcast_to(v, X.shape).ravel() for k, v in A.items()}))
    return junta(out)


# ------------------------------ leaves and volutes ------------------------------
def folha(L, w, curva, n=(60, 25), lobos=0, fundo=.35, nervura=.12, esp=.0, ponta=1.4, A=None, base=.25):
    """A leaf along +Y from the origin, facing +Z, L long, w wide; curva(t) → (y, z) of its midrib in units of L, or an array; lobos
    cut its rim (an acanthus); fundo: how hollow it is across (in w); nervura: the rib's height (in w). Its two faces if esp."""
    nt, ns = n; t = np.linspace(0, 1, nt); s = np.linspace(-1, 1, ns); C = np.array([curva(q) for q in t]) if callable(curva) else reparte(curva, nt); C = C * L
    larg = (np.sin(np.pi * np.clip(t, 0, 1) ** (1 / ponta)) ** .8) * (1 - base * (1 - t)) + base * (1 - t) ** 2 * .6
    if lobos: q = np.abs(np.sin(t * math.pi * lobos)); larg = larg * (.72 + .28 * q ** .6)
    T, S = np.meshgrid(t, s, indexing='ij'); ti = np.gradient(C, axis=0); ti = nrm(ti); nn = np.stack([-ti[:, 1], ti[:, 0]], 1)
    hz = -fundo * w * .5 * S ** 2 * larg[:, None] + nervura * w * np.exp(-(S / .09) ** 2) * (1 - T) ** .5
    if lobos: hz = hz + .07 * w * np.abs(np.sin((T * lobos - np.abs(S) * .9) * math.pi)) * np.abs(S) ** .5
    P = np.stack([S * larg[:, None] * w / 2, C[:, :1] + nn[:, :1] * hz, C[:, 1:] + nn[:, 1:] * hz], -1); uv = np.stack([S * w / 2, T * L], -1); m = grade(P, vira=True, uv=uv, A={k: np.broadcast_to(v, T.shape).ravel() for k, v in (A or {}).items()})
    if not esp: return m
    Q = P.copy(); e = esp * (1 - .7 * np.abs(S) ** 2) * (1 - .6 * T); Q[..., 1] -= nn[:, :1] * e; Q[..., 2] -= nn[:, 1:] * e; b = grade(Q, uv=uv, A=m.A)
    k = nt * ns; id = np.arange(k).reshape(nt, ns); rim = np.concatenate([id[:, -1], id[-1, ::-1][1:], id[::-1, 0][1:], id[0, 1:]]); o = junta(m, b); r2 = np.roll(rim, -1); o.F = np.concatenate([o.F, np.stack([rim, r2, r2 + k, rim + k], 1)]); return o


def espiral(R, voltas=2.75, r_olho=.16, n=240, gira=1):
    """A volute's spiral in its plane [(x, y)], from its outermost point (at the top, (0, R)) in to its eye, radius R·r_olho; gira +1 clockwise."""
    a = np.linspace(0, voltas * TAU, n); k = math.log(1 / r_olho) / (voltas * TAU); r = R * np.exp(-k * a); return np.stack([gira * r * np.sin(a), r * np.cos(a)], 1), r


# ------------------------------ ornaments as pictures of height ------------------------------
# (0..1, the first row the top, w × h in points; one repeat; read by le_img in a relief. Drawn with distances, so sharp at any size)
def _xy(w, h, asp): y, x = np.mgrid[0:h, 0:w]; return (x + .5) / w * asp, 1 - (y + .5) / h  # (x in 0..asp, y in 0..1 up)
def domo(d, r): t = np.clip(d / r, 0, 1); return np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1))   # (inside by d: a round shoulder r wide)
def ell(x, y, cx, cy, a, b): q = np.hypot((x - cx) / a, (y - cy) / b); return (1 - q) * min(a, b)


def ovos(w=256, h=256, asp=.8):
    """Egg and dart: one egg in its shell and half a dart on each side."""
    x, y = _xy(w, h, asp); c = asp / 2; ov = domo(ell(x, y, c, .57, .225, .53), .22) * .95; q = ell(x, y, c, .62, .335, .68); casca = domo(.05 - np.abs(q - .045), .05) * .66
    d = np.minimum(x, asp - x); t = np.clip((y - .03) / .97, 0, 1); dardo = domo(.012 + .062 * t - d, .05) * .78 * (y > .03); dardo = dardo * (1 - .35 * np.exp(-(d / .012) ** 2)); return np.maximum.reduce([ov, casca, dardo]).astype(np.float32)


def contas(w=256, h=128, asp=2.0):
    """Bead and reel."""
    x, y = _xy(w, h, asp); b = domo(ell(x, y, asp * .36, .5, .58, .48), .45); f = lambda cx: domo(np.minimum(.055 * 2 - np.abs(x - cx), .47 - np.abs(y - .5)), .1) * .86
    d = np.maximum(f(asp * .76), f(asp * .90)); return np.maximum(b, d).astype(np.float32)


def tranca(w=512, h=256, asp=2.0, fios=3, olho=.12):
    """The guilloche: two bands of fios threads winding over and under round their eyes."""
    x, y = _xy(w, h, asp); H = np.zeros((h, w)); k = TAU / asp
    amp = .25
    for s, ph in ((0, 0.0), (1, math.pi)):
        yc = .5 + amp * np.sin(k * x + ph); sl = amp * k * np.cos(k * x + ph); d = (y - yc) / np.sqrt(1 + sl ** 2 * .82); hw = .185
        rib = np.abs(np.cos(np.clip(d / hw, -1, 1) * math.pi * fios / 2 * 1.0)) ** .7 if fios % 2 else np.abs(np.sin(np.clip(d / hw, -1, 1) * math.pi * fios / 2)) ** .7
        body = np.where(np.abs(d) < hw, .45 + .4 * rib * domo(hw - np.abs(d), .03), 0)  # (over where it climbs)
        H = np.maximum(H, body * (.8 + .2 * np.clip(np.cos(k * x + ph) * 3, -1, 1)))
    for cx in (asp * .25, asp * .75):
        yy = .5; H = np.maximum(H, domo(ell(x, y, cx, yy, olho, olho), olho) * .95)
    return H.astype(np.float32)


def cordao(w=256, h=128, asp=1.0, n=2):
    """A rope."""
    x, y = _xy(w, h, asp); t = (x / asp * n + (y - .5) * 1.1) % 1; return (domo(.5 - np.abs(y - .5), .5) * (.55 + .45 * np.sqrt(np.clip(1 - (2 * t - 1) ** 2, 0, 1)))).astype(np.float32)


def _petala(x, y, ox, oy, ang, L, w, gordo=.62):
    """How deep inside a petal of length L, width w from (ox, oy) toward ang (from the up): widest at gordo of its length; and t along it."""
    c, s = math.cos(ang), math.sin(ang); a = (x - ox) * s + (y - oy) * c; b = (x - ox) * c - (y - oy) * s; t = np.clip(a / L, 0, 1)
    p = math.log(.5) / math.log(gordo); larg = w / 2 * np.sin(math.pi * t ** p) ** .75; return np.where((a > 0) & (a < L), larg - np.abs(b), -1), t, b


def palmeta(w=256, h=256, asp=1.0, n=9, abre=1.5, y0=.2, oco=True, rolos=True):
    """A palmette over its two scrolls: n petals from a heart, the middle one the tallest, each with its hollow."""
    x, y = _xy(w, h, asp); cx = asp / 2; H = np.zeros((h, w)); m = n // 2
    for i in sorted(range(n), key=lambda i: -abs(i - m)):
        f = (i - m) / m; an = f * abre; L = min((.95 - y0 - .05) * (1 - .30 * abs(f) ** 1.3), (asp / 2 - .06) / max(abs(math.sin(an)), .01)); d, t, b = _petala(x, y, cx + math.sin(an) * .05, y0 + math.cos(an) * .05, an, L, .205 - .05 * abs(f), .74)
        k = domo(d, .034) * (.60 + .28 * t); k = k - (np.exp(-(b / .022) ** 2) * .30 * passo(.1, .3, t) if oco else 0) * (d > 0); H = np.where(d > 0, k, H)
    H = np.maximum(H, domo(ell(x, y, cx, y0 + .01, .085, .075), .07) * .95)
    for sg in ((1, -1) if rolos else ()):  # (its scrolls)
        e, r = espiral(.13, 1.6, .22, 90, -sg); e = e + [cx + sg * .19, y0 - .06]; e = np.concatenate([suave([[cx + sg * .02, y0 - .02], [cx + sg * .1, y0 + .055]], 12), e]); H = np.maximum(H, risco(x, y, e, np.linspace(.026, .016, len(e))) * .75)
    return H.astype(np.float32)


def risco(x, y, L, r):
    """A round line along L [(x, y)] of half-width r (a number a point): its height at (x, y), 0..1."""
    L = np.asarray(L, float); r = np.broadcast_to(np.asarray(r, float), (len(L),)); s = reparte(np.concatenate([L, r[:, None]], 1), max(60, len(L) * 3)); T = spatial.cKDTree(s[:, :2]); P = np.stack([x.ravel(), y.ravel()], 1); d, i = T.query(P, distance_upper_bound=float(r.max()) * 1.6)
    ok = np.isfinite(d); o = np.zeros(len(P)); ri = s[np.minimum(i, len(s) - 1), 2]; o[ok] = np.sqrt(np.clip(1 - (d[ok] / ri[ok]) ** 2, 0, 1)); return o.reshape(x.shape)


def lotus(w=256, h=256, asp=.8, y0=.2):
    """A lotus: its great petals opening, thin ones between them, a calyx."""
    x, y = _xy(w, h, asp); cx = asp / 2; H = np.zeros((h, w)); X = np.abs(x - cx); k = min(1, asp / .8)
    for an, L, l, cv in ((.62, .66, .09, .0), (.95, .50 * k, .20, .14), (.30, .70, .085, .0), (.60, .62 * k, .19, .15), (0, .95 - y0, .24, 0)):  # (cv: the petal's tip turned out)
        c, s = math.cos(an), math.sin(an); a = X * s + (y - y0 + .03) * c; X2 = X - cv * np.clip(a / L, 0, 1) ** 3 * L * c; Y2 = y + cv * np.clip(a / L, 0, 1) ** 3 * L * s; d, t, b = _petala(X2, Y2, 0, y0 - .03, an, L, l, .52); q = domo(d, .045) * (.55 + .32 * t) - np.exp(-(b / .013) ** 2) * .22 * (d > 0) + (d > 0) * passo(.75, 1, t) * .12; H = np.where(d > 0, q, H)
    d, t, b = _petala(x, y, cx, y0 - .13, 0, .32, .26, .5); return np.where(d > 0, domo(d, .05) * .95, H).astype(np.float32)


def antemio(w=1024, h=256, asp=4.0, pares=2, y0=.26):
    """Palmettes and lotuses by turns on linked scrolls: a neck's band, a cornice's; pares of them a repeat."""
    H = np.zeros((h, w), np.float32); u = w // (2 * pares); a = asp / (2 * pares); P, L = palmeta(u, h, a, y0=y0, rolos=False), lotus(u, h, a, y0=y0)
    for k in range(pares): H[:, 2 * k * u:(2 * k + 1) * u] = P; H[:, (2 * k + 1) * u:(2 * k + 2) * u] = L
    x, y = _xy(w, h, asp); c = np.zeros((h, w)); e, r = espiral(.105, 1.7, .22, 90, 1)  # (the stem: from under each palmette out and down, rising into the lotus, a scroll at each side of the palmette's foot)
    for k in range(-1, 2 * pares + 1):
        cx = (k + .5) * a
        if k % 2 == 0:
            for sg in (1, -1): q = np.stack([-sg * e[:, 0], e[:, 1]], 1) + [cx + sg * a * .30, y0 - .075]; j = suave([[cx + sg * a * .98, y0 - .08], [cx + sg * a * .78, y0 - .19], [cx + sg * a * .52, y0 - .10], [cx + sg * a * .30, y0 + .03]], 40); c = np.maximum(c, risco(x, y, np.concatenate([j, q]), np.concatenate([np.linspace(.018, .026, 40), np.linspace(.026, .015, 90)])) * .8)
    return np.maximum(H, c).astype(np.float32)


def folhas_agua(w=256, h=256, asp=.7):
    """The heart-and-dart (the Lesbian leaf)."""
    x, y = _xy(w, h, asp); c = asp / 2; X = np.abs(x - c) / asp; f = .46 * np.sqrt(np.clip(1 - (1 - np.clip(y / .92, 0, 1)) ** 2.4, 0, 1)) * (y < .94); d = (f - X) * asp; k = domo(d, .1) * .8; k -= np.exp(-((d - .075) / .018) ** 2) * .22 * (d > 0); k += np.exp(-(X / .03) ** 2) * .25 * (y < .8) * (d > 0)
    e = np.minimum(x, asp - x); return np.maximum(k, domo(.035 + .03 * (1 - y) - e, .04) * .5 * (y < .8)).astype(np.float32)


def roseta(w=256, h=256, n=8, camadas=2):
    """A rosette: layers of n petals round a button."""
    x, y = _xy(w, h, 1.0); x, y = x - .5, y - .5; r = np.hypot(x, y); a = np.arctan2(x, y); H = np.zeros((h, w))
    for c in range(camadas):
        R = .47 - .17 * c; ph = c * math.pi / n; q = np.abs(((a + ph) * n / TAU) % 1 - .5) * 2; rr = R * (1 - .28 * q ** 2.4); d = rr - r; k = domo(d, .06) * (.45 + .22 * c) * (.55 + .45 * np.clip(r / R, 0, 1)); k = k - np.exp(-(((1 - q)) * r * 6 / .10) ** 2) * .28 * (d > 0) * (r > .08); k += np.exp(-(q * r * 9 / .16) ** 2) * .06; H = np.where(d > 0, k, H)
    return np.maximum(H, domo(.1 - r, .1) * .9).astype(np.float32)


def ondas_v(w=256, h=128, asp=2.0):
    """The running wave."""
    x, y = _xy(w, h, asp); e, r = espiral(.36, 1.35, .25, 120, 1); L = np.concatenate([suave([[-1.1, .07], [-.45, .08], [.25, .22], [.62, .72], [1.0, .86]], 40), e + [1.0, .5]]); H = 0
    for k in (-asp, 0, asp): H = np.maximum(H, risco(x, y, L + [k * 1.0, 0], np.concatenate([np.linspace(.09, .075, 40), np.linspace(.075, .05, 120)])))
    return np.maximum(H * .85, domo(.12 - y, .1) * .7).astype(np.float32)


def meandro(w=256, h=256, asp=1.0, t=.115):
    """The Greek key, one repeat."""
    x, y = _xy(w, h, asp); L = [(0, .06), (.06, .06), (.06, .94), (.94, .94), (.94, .30), (.42, .30), (.42, .62), (.66, .62)]; L = [(a * asp * 1.0, b) for a, b in L]; d = np.full(x.shape, 9.0)
    for k in (-asp, 0, asp):
        for (a, b), (c, e) in list(zip(L[:-1], L[1:])) + [((L[4][0], .30), (L[4][0], .06)), ((L[4][0], .06), (asp, .06))]:
            x0, x1, y0, y1 = min(a, c) + k, max(a, c) + k, min(b, e), max(b, e); d = np.minimum(d, np.maximum(np.maximum(x0 - x, x - x1), np.maximum(y0 - y, y - y1)))
    return (np.clip((t / 2 - d) / .022, 0, 1) * .9).astype(np.float32)


# ------------------------------ clay ------------------------------
# (the prims of corpo_sdf, a list in order, each with .set(op, k); evaluated only where each can matter: a figure of 200 prims at 4 mm in seconds)
def u(p, k=0.0): return p.set('u', k)
def tira(p, k=0.0): return p.set('s', k)
def corta(p, k=0.0): return p.set('i', k)


class Tubo(Prim):
    """A limb, a lock, a stem: round along a smooth line of points, its radius a number a point; achata: (axis, factor) flattens it."""
    def __init__(self, pts, raios, n=0, achata=None, liso=True):
        p = np.asarray(pts, float); r = np.broadcast_to(np.asarray(raios, float), (len(p),)); q = np.concatenate([p, r[:, None]], 1)
        if liso and len(p) > 2: q = suave(q, n or max(8, 6 * (len(p) - 1)))
        self.a, self.r = q[:, :3], np.maximum(q[:, 3], 1e-4); self.ach = achata
    def bbox(self): r = self.r[:, None]; return (self.a - r).min(0), (self.a + r).max(0)
    def sdf(self, P):
        A, B = self.a[:-1], self.a[1:]; ba = B - A; L2 = np.maximum((ba * ba).sum(1), 1e-12); out = np.full(len(P), 1e3); ra, rb = self.r[:-1], self.r[1:]
        for s in range(0, len(P), 60000):
            p = P[s:s + 60000]; best = None
            for i in range(len(A)):
                pa = p - A[i]; t = np.clip(pa @ ba[i] / L2[i], 0, 1); d = pa - t[:, None] * ba[i]
                if self.ach is not None: ax = nrm(self.ach[0]); q = d @ ax; d = d + np.outer(q * (1 / self.ach[1] - 1), ax)
                e = np.sqrt((d * d).sum(1)) - (ra[i] + (rb[i] - ra[i]) * t); best = e if best is None else np.minimum(best, e)
            out[s:s + 60000] = best
        return out


class Movido(Prim):
    """Prims turned and moved (a pose): M their frame in the world. As one prim (its own op, k)."""
    def __init__(self, P, M): self.P = P if isinstance(P, (list, tuple)) else [P]; self.M = np.asarray(M, float); self.I = np.linalg.inv(self.M); self.e = abs(np.linalg.det(self.M[:3, :3])) ** (1 / 3)
    def bbox(self):
        b = [p.bbox() for p in self.P if p.op == 'u']; lo, hi = np.min([q[0] for q in b], 0), np.max([q[1] for q in b], 0); c = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]) @ self.M[:3, :3].T + self.M[:3, 3]; return c.min(0), c.max(0)
    def sdf(self, P): return CS.field_at(self.P, P @ self.I[:3, :3].T + self.I[:3, 3]) * self.e


def espelha(P):
    """The same prims on the other side (x → −x)."""
    return [_op(Movido([_op(_so(p), 'u', 0)], ESPELHO), p.op, p.k) for p in P]
def _so(p): import copy; return copy.copy(p)
def _op(p, op, k): p.op, p.k = op, k; return p


def campo(prims, P):
    """The field at points near the skin: each prim only where its box, grown by its blend, reaches."""
    P = np.asarray(P, float); acc = np.full(len(P), 1e3)
    for p in prims:
        b0, b1 = p.bbox(); g = p.k + .03; m = np.all((P >= b0 - g) & (P <= b1 + g), axis=1)
        if not m.any(): continue
        d = p.sdf(P[m]); acc[m] = smin(acc[m], d, p.k) if p.op == 'u' else smax(acc[m], -d if p.op == 's' else d, p.k)
    return acc


def barro(prims, h, it=2, A=None, coarse=4, pad=.02):
    """The clay's skin at step h, its points laid on the field. A: {mask: f(V) or a number}."""
    b = [p.bbox() for p in prims if p.op == 'u']; lo = np.min([q[0] for q in b], 0) - pad; hi = np.max([q[1] for q in b], 0) + pad
    Fg, lo, _ = CS.band_field(prims, lo, hi, h, coarse); V, Q = CS.surface_nets(Fg, lo, h); T4 = np.array([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]], float); e = h * .3
    for _ in range(it):
        f = [campo(prims, V + t * e) for t in T4]; g = sum(np.outer(q, t) for q, t in zip(f, T4)) / (4 * e); f0 = sum(f) / 4; st = (f0 / np.maximum((g * g).sum(1), .25))[:, None] * g; L = np.linalg.norm(st, axis=1); V = V - st * np.minimum(1, h * .8 / np.maximum(L, 1e-12))[:, None]
    m = enxuga(Malha(V, Q))
    for k, f in (A or {}).items(): m.marca(**{k: f(m.V) if callable(f) else f})
    return m


def perto(prims, V, r=.01):
    """A mask: 1 on the skin of these prims, 0 r metres away."""
    return 1 - passo(0, r, campo(prims, V))


def na_pele(prims, pts, fora=0.0, it=14):
    """Points laid on the clay's skin, each at its nearest place: to draw a line on a cheek (tira(Tubo(na_pele(P, …), r)))."""
    P = np.asarray(pts, float).copy(); e = 1e-4
    for _ in range(it): d = campo(prims, P); g = np.stack([(campo(prims, P + v) - d) / e for v in np.eye(3) * e], 1); P -= .8 * (d - fora)[:, None] * g / np.maximum((g * g).sum(1, keepdims=True), .3)
    return P


def altura(prims, X, Y, topo, fundo=0.0, it=70):
    """The clay seen from +Z as a relief picture: its height over the plane z = fundo at each (X, Y), 0 where there is none."""
    sh = X.shape; x, y = X.ravel().astype(float), Y.ravel().astype(float); z = np.full(len(x), float(topo)); b = [p.bbox() for p in prims if p.op == 'u']; perto_ = np.zeros(len(x), bool)
    for lo, hi in b: perto_ |= (x > lo[0] - .012) & (x < hi[0] + .012) & (y > lo[1] - .012) & (y < hi[1] + .012)
    i = np.nonzero(perto_)[0]; z[~perto_] = fundo
    for _ in range(it):
        if not len(i): break
        d = campo(prims, np.stack([x[i], y[i], z[i]], 1)); z[i] -= d * .40; f = z[i] <= fundo; z[i[f]] = fundo; i = i[~f & (d > 1.5e-4)]
    return (z - fundo).reshape(sh)


def _costura(seg, pts, q):
    """The outlines (closed, each its points) and the points inside sewn in triangles that never cross an outline: where one would, the
    outline's edge is halved. → (outlines' points, [(first, how many)], triangles)."""
    from scipy.spatial import Delaunay
    for volta_ in range(7):
        n = [len(c) for c in pts]; ini = np.concatenate([[0], np.cumsum(n)[:-1]]); T = Delaunay(np.concatenate([*pts, q])).simplices; m = sum(n) + len(q); E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); tem = np.unique(np.minimum(E[:, 0], E[:, 1]).astype(np.int64) * m + np.maximum(E[:, 0], E[:, 1])); novo, falta = [], 0
        for c, i0 in zip(pts, ini):
            i = np.arange(len(c)); j = np.roll(i, -1); k = np.minimum(i, j).astype(np.int64) + i0; g = np.maximum(i, j) + i0; bad = ~np.isin(k * m + g, tem); falta += bad.sum(); novo.append(np.insert(c, i[bad] + 1, (c[i[bad]] + c[j[bad]]) / 2, axis=0))
        if not falta or volta_ == 6: break
        pts = novo
    return np.concatenate(pts), list(zip(ini, n)), T


def recorte(H, D, w, h, esp, quinas=60, miolo=26, passo_=.0016, verso=True, mascaras=None):
    """An openwork plate cut from a picture: H its relief (metres) and D how far inside its outline (metres, > 0 inside), both pictures w × h
    metres (the first row the top), esp thick; its middle at the foot. Returns (high, light): the front's relief, its back the same, a rim; the
    light one keeps the outline (quinas points) and the shape of the relief (miolo points a side)."""
    from skimage import measure; from scipy.spatial import Delaunay
    n, m = H.shape; k = max(1, int(round(passo_ / (w / m)))); X, Y = np.meshgrid((np.arange(0, m, k) + .5) / m * w - w / 2, h - (np.arange(0, n, k) + .5) / n * h, indexing='ij'); at = lambda I, P: le_img(I, P[:, 0] + w / 2, P[:, 1], w, h, False); hh, dd = H[::k, ::k].T, D[::k, ::k].T
    # (the outermost ring of points lies on the middle plane, in both faces: the round of the rim is so steep there that they stood a centimetre apart, and the rim showed the colours of the inside, L-2590)
    bo = np.sqrt(np.clip(1 - (1 - np.clip(dd / (esp * .5), 0, 1)) ** 2, 0, 1)); zz = esp / 2 * bo + hh * bo; P = np.stack([X, Y, np.where(dd > k * w / m * 1.05, zz, 0)], -1); g = grade(P, vira=True, A={q: v[::k, ::k].T.ravel() for q, v in (mascaras or {}).items()}); q = dd.ravel() > -passo_ * .2; g.F = g.F[q[g.F].all(1)]; frente = enxuga(g); tras = frente.move(np.diag([1.0, 1, -1, 1])) if verso else None; alta = junta([frente] + ([tras] if verso else []))
    out = []; cs = [c for c in measure.find_contours(np.pad(D, 1, constant_values=-1), 0) if len(c) > 24]; L = sum(len(c) for c in cs); pts, seg = [], []
    for c in cs: c = np.stack([(c[:, 1] - .5) / m * w - w / 2, h - (c[:, 0] - .5) / n * h], 1); a = measure.approximate_polygon(c, min(.0013, w * .0045)); nn = max(6, int(quinas * len(c) / L)); a = reparte(c, nn + 1) if len(a) > nn * 1.3 else a; seg.append((sum(map(len, pts)), len(a) - 1)); pts.append(a[:-1])
    bor = np.concatenate(pts); gx, gy = np.meshgrid(np.linspace(-w / 2, w / 2, miolo), np.linspace(0, h, max(3, int(miolo * h / w)))); q = np.stack([gx.ravel(), gy.ravel()], 1); q = q[at(D, q) > w / miolo * .42]; bor, seg, T = _costura(seg, pts, q); P = np.concatenate([bor, q]); T = T[at(D, P[T].mean(1)) > 0]; a, b = P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]; cr = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]; T, cr = T[np.abs(cr) > 1e-8], cr[np.abs(cr) > 1e-8]; T = np.where((cr < 0)[:, None], T[:, ::-1], T)
    z = np.zeros(len(P)); z[len(bor):] = esp / 2 + nd.gaussian_filter(H, 2)[tuple(np.clip(((1 - q[:, 1] / h) * n).astype(int), 0, n - 1) if j == 0 else np.clip(((q[:, 0] / w + .5) * m).astype(int), 0, m - 1) for j in (0, 1))]; z[:len(bor)] = esp * .28; F = Malha(np.concatenate([P, z[:, None]], 1), T, uv=P + [w / 2, 0]); out.append(F)
    if verso: V = F.V * [1, 1, -1]; out.append(Malha(V, T[:, ::-1], uv=F.uv))
    leve = Malha(np.concatenate([o.V for o in out]), np.concatenate([o.F + i * len(P) for i, o in enumerate(out)]), uv=np.concatenate([o.uv for o in out]))
    if verso:  # (the rim between the two faces: strips of its own in the picture — it had the border's line, no width at all, and a relief without a frame: black teeth round every leaf, L-2612)
        Vs, Us, Fs, n0, k0 = [leve.V], [leve.uv], [leve.F], len(leve.V), 0; al_ = esp * .56
        for i0, k_ in seg:
            i = np.concatenate([np.arange(k_) + i0, [i0]]); d = np.linalg.norm(np.diff(bor[i], axis=0), axis=1); s_ = np.concatenate([[0], np.cumsum(d)]); np_ = max(1, int(math.ceil(s_[-1] / (w * .45)))); co = np.unique(np.searchsorted(s_, np.linspace(0, s_[-1], np_ + 1)).clip(0, k_))
            for a, b in zip(co[:-1], co[1:]):
                q = i[a:b + 1]; m_ = len(q); x = s_[a:b + 1] - s_[a]; Vs += [leve.V[q], leve.V[q + len(P)]]; y0 = h * 1.2 + k0 * al_ * 1.5; Us += [np.stack([x, 0 * x + y0], 1), np.stack([x, 0 * x + y0 + al_], 1)]; e = np.arange(m_ - 1) + n0; R = np.concatenate([np.stack([e, e + 1, e + 1 + m_], 1), np.stack([e, e + 1 + m_, e + m_], 1)]); Vt = np.concatenate(Vs[-2:]); T_ = Vt[R - n0]; nr = np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]); c = T_.mean(1)
                fora = at(D, c[:, :2] + nrm(nr)[:, :2] * .002) < at(D, c[:, :2] - nrm(nr)[:, :2] * .002); Fs.append(np.where(fora[:, None], R, R[:, ::-1])); n0 += 2 * m_; k0 += 1
        leve = Malha(np.concatenate(Vs), np.concatenate(Fs), uv=np.concatenate(Us))
    return alta, leve


def distancia(M, w):
    """How far inside (> 0) or out (< 0), metres, of a mask picture w metres wide."""
    k = w / M.shape[1]; return ((nd.distance_transform_edt(M) - nd.distance_transform_edt(~M)) * k).astype(np.float32)


def leve_de(alta, tri, voxel=.004, angulo=62, peso=None, suaviza=1):
    """A light model for a sculpture of many crossing shapes: one skin over them all, then simplified. The skins of the hollows sealed
    inside it go (they cost triangles, and show black where the outer one thins): their volume is negative."""
    r = remalha(alta, voxel, suaviza); r = grandes(r, .004); k = partes(r); T = r.V[r.tri()]; vol = np.bincount(np.tile(k, len(T) // len(k)), np.einsum('ij,ij->i', T[:, 0], np.cross(T[:, 1], T[:, 2]))); maior = np.sign(vol[np.abs(vol).argmax()]); r.F = r.F[vol[k] * maior > 0]; r = enxuga(r)
    return decima(r, tri, angulo=angulo, peso=None if peso is None else peso(r.V))


def grosso(m, forma, e):
    """A sheet of forma = (n, m) points made a leaf e thick, its back the same shape: closed, so it has two sides to shade and a skin can be laid over it."""
    P = m.V.reshape(*forma, 3); N = m.normais().reshape(*forma, 3); b = P - N * e; r = grade(np.concatenate([P, b[:, ::-1]], 1), fecha_v=True); a = r.normais().reshape(forma[0], -1, 3)[:, :forma[1]]
    if (a * N).sum() < 0: r.F = r.F[:, ::-1]
    return r


def pena(L, w, curva=0.0, arco=.10, n=(26, 7), esp=.0):
    """A feather along +Y from the origin, facing +Z: its rib, its two vanes a little hollow, its end round; curva bends it sideways (+X) in its
    plane, arco out of it (−Z at the tip)."""
    nt, ns = n; t = np.linspace(0, 1, nt); s = np.linspace(-1, 1, ns); la = np.sqrt(np.clip(1 - (np.clip(t - .80, 0, 1) / .20) ** 2, 0, 1)) * (.55 + .45 * passo(0, .35, t)); T, S = np.meshgrid(t, s, indexing='ij'); z = -arco * L * T ** 2 + w * (.17 * np.exp(-(S / .20) ** 2) - .13 * S ** 2) * la[:, None] + w * .02 * np.sin(T * 70 + np.abs(S) * 5) * (np.abs(S) > .25)
    return grade(np.stack([S * la[:, None] * w / 2 + curva * L * T ** 2, T * L * (1 - .15 * abs(curva)), z], -1), vira=True)


def asa(L, prim=9, sec=8, abre=1.15, ini=.15, w=.17, dobra=.35, ondas=3):
    """A wing in the plane x (out) y (up), its root at the origin, facing +Z, about L tall: long feathers fanned from its arm, two shorter rows over
    them, scales on the shoulder. A folded or open one by abre (radians between the first and the last feather). Returns the high's meshes."""
    out = []; br = suave([(0, 0, 0), (.16 * L, .20 * L, .02 * L), (.20 * L, .44 * L, .025 * L), (.10 * L, .62 * L, .01 * L)], 60)  # (the arm's line, feathers hang out of it)
    for fila, (n, a, b, l0, l1, larg, z) in enumerate(((prim + sec, .02, 1.0, .46, .92, w, 0), (prim + sec - 2, .02, .98, .28, .50, w * .92, .012), (prim + sec - 3, .0, .94, .15, .27, w * .80, .022))):
        for k in range(n):
            t = k / (n - 1); q = br[int((a + (b - a) * t) * 59)]; an = ini + abre * (1 - t) ** 1.05 + .10; l = (l0 + (l1 - l0) * t ** 1.3) * L; m = grosso(pena(l, larg * L, curva=-dobra * (.35 + .65 * t), arco=.05), (26, 7), .014 * L); m = m.r(rot_z(-an)).t(*(q + [0, 0, z * L + .0016 * k * (L / .4)])); out.append(m)
    e = varre(redonda(12, .030 * L), br, escala=np.stack([1.15 - .75 * np.linspace(0, 1, 60)] * 2, 1)); e.V[:, 2] += .014 * L; out.append(e)
    for r in range(4):  # (the scales over the arm)
        for k in range(12): t = (k + .5 * (r % 2)) / 12; q = br[int(t * 58)]; m = pena(.085 * L, .065 * L, 0, .12, (10, 5)); out.append(m.r(rot_z(-(ini + abre * (1 - t) + .15))).t(*(q + [(-.012 + .012 * r) * L, 0, (.046 - .006 * r) * L])))
    return out


def veste(ys, cx, cz, rx, rz, n=520, rel=None, A=None, tampa=False):
    """Cloth hung round a body: rings at the heights ys (from the hem up), each an ellipse (cx, cz, rx, rz: a number a ring), carved by
    rel(ang, y, t) metres outward (the folds), or (metres, {mask}); ang 0 in front (+Z), growing to +X. tampa: its two ends closed (a skin laid over an open cloth, leve_de, loses it)."""
    ys = np.asarray(ys, float); q = lambda v: np.broadcast_to(np.asarray(v, float), ys.shape); a = np.linspace(-math.pi, math.pi, n, endpoint=False); An, Y = np.meshgrid(a, ys, indexing='ij'); T = np.broadcast_to(np.linspace(0, 1, len(ys)), An.shape); d = np.zeros_like(An); A = dict(A or {})
    if rel is not None:
        d = rel(An, Y, T)
        if isinstance(d, tuple): d, B = d; A.update(B)
    P = np.stack([q(cx) + np.sin(An) * (q(rx) + d), Y, q(cz) + np.cos(An) * (q(rz) + d)], -1); A = {k: np.broadcast_to(v, An.shape) for k, v in A.items()}
    if tampa: P = np.concatenate([np.broadcast_to(P[:, :1].mean(0), (n, 1, 3)), P, np.broadcast_to(P[:, -1:].mean(0), (n, 1, 3))], 1); A = {k: np.concatenate([v[:, :1], v, v[:, -1:]], 1) for k, v in A.items()}
    return grade(P, fecha_u=True, A={k: v.ravel() for k, v in A.items()})


def dobras(ang, n, agudo=.75, fase=0.0):
    """Folds round a cloth, 0..1: round backs and narrow valleys, no two alike."""
    a = ang + .23 * np.sin(ang * 3 + fase) / n * 3 + .3 * np.sin(ang * 5 + 1.7 + fase) / n * 2; x = np.abs(((a * n / TAU + fase) % 1) - .5) * 2; k = np.floor(a * n / TAU + fase); alt = .72 + .28 * np.sin(k * 2.4 + fase); return (1 - x ** (1 / agudo)) ** .8 * alt


def mecha(C, N, w, alt, onda=.18, fase=0.0, sulcos=2, ponta=.35, n=(30, 13)):
    """A lock of hair or a tuft, carved: along the line C (points) lying on a skin whose normals are N, w wide, alt thick — broad after its root,
    grooved, its point curling up and aside (onda: the S it makes, in its own length)."""
    C = reparte(np.asarray(C, float), n[0]); N = nrm(np.asarray(N, float)); N = N if len(N) == n[0] else nrm(np.stack([np.interp(np.linspace(0, 1, n[0]), np.linspace(0, 1, len(N)), N[:, k]) for k in range(3)], 1)); t = np.linspace(0, 1, n[0]); s = np.linspace(-1, 1, n[1]); L = np.linalg.norm(np.diff(C, axis=0), axis=1).sum()
    T = nrm(np.gradient(C, axis=0)); B = nrm(np.cross(N, T)); C = C + B * (onda * L * np.sin(t * math.pi * 1.55 + fase) * t)[:, None]; T = nrm(np.gradient(C, axis=0)); B = nrm(np.cross(N, T)); la = (t + .06) ** .45 * np.clip(1 - t, 0, 1) ** .62; la = la / la.max(); Tt, S = np.meshgrid(t, s, indexing='ij'); La = la[:, None]
    h = alt * La ** .7 * (np.sqrt(np.clip(1 - S * S, 0, 1)) - .30 * (.5 - .5 * np.cos((S + .12 * np.sin(Tt * 4)) * math.pi * (sulcos + 1))) * np.clip(1.25 - Tt, 0, 1)) + alt * ponta * Tt ** 3 * 1.6 - alt * .25 * (1 - Tt) ** 4
    return grade(C[:, None] + B[:, None] * (S * La * w / 2)[..., None] + N[:, None] * h[..., None])


def juba(base, onde, rumo, passo_, L, w, alt, semente=1, ponta=.35, onda=.17):
    """Locks over a skin: base a mesh, onde(V) → how much hair (0..1), rumo(V) → which way it falls (any vector), a lock every passo_ metres
    ((V) → metres or a number), L, w, alt its size (numbers or functions of the root), ponta how far its
    point lifts from the skin, onda its S. The ones nearer the first root lie over the next. → [Malha]."""
    from scipy import spatial
    V, Nv = base.V, nrm(base.normais()); val = lambda q, P: q(P) if callable(q) else np.full(len(P), float(q)); rs = np.random.default_rng(semente); idx = np.nonzero(onde(V) > .5)[0]; idx = idx[rs.permutation(len(idx))[:24000]]; pas = val(passo_, V[idx]); tomado = np.zeros(len(idx), bool); kd = spatial.cKDTree(V[idx]); esc = []
    for i in range(len(idx)):
        if tomado[i]: continue
        esc.append(i); tomado[kd.query_ball_point(V[idx[i]], pas[i])] = True
    P0 = V[idx[esc]]; l, la, al = val(L, P0), val(w, P0), val(alt, P0); kt = spatial.cKDTree(V); n = 14; P = P0.copy(); Cs, Ns = [], []
    for k in range(n):
        _, j = kt.query(P, k=8); nn = nrm(Nv[j].mean(1)); q = V[j].mean(1); P = P - nn * ((P - q) * nn).sum(1, keepdims=True); Cs.append(P.copy()); Ns.append(nn); d = rumo(P); d = nrm(d - nn * (d * nn).sum(1, keepdims=True)); P = P + d * (l / (n - 1))[:, None]
    Cs, Ns = np.stack(Cs, 1), np.stack(Ns, 1); out = []; sg = rs.random(len(P0)) < .5; va = .85 + .3 * rs.random(len(P0)); fa = rs.random(len(P0)) * .6
    for i in range(len(P0)): out.append(mecha(Cs[i], Ns[i], la[i] * va[i], al[i], onda=(onda if sg[i] else -onda) * va[i], fase=fa[i] - .3, ponta=ponta, sulcos=2 if la[i] < .05 else 3))
    return out


def cabeca(orelha=True, forte=0.0):
    """A calm carved head: the chin at y 0, the crown at .25, facing +Z, the ears at x ± .08; forte 0 a woman's or a youth's, 1 a strong man's.
    Its hair, its neck (from about (0, .02, −.02), r .045) and what it wears are the sculptor's; pose it with Movido."""
    g = forte; E = lambda x, y, z, a, b, c, k, R=None: u(Ellipsoid(v3(x, y, z), (a, b, c), R), k); P = [E(0, .150, -.012, .079, .098, .100, 0), E(0, .092, .028, .063 + .004 * g, .088, .066, .03), E(0, .168, .042, .060, .040, .049, .03)]
    for s in (1, -1): P += [u(RoundCone(v3(.046 * s, .060, .004), v3(.014 * s, .015, .066), .023 + .003 * g, .017 + .003 * g), .03), E(.040 * s, .098, .064, .022, .020, .020, .03)]
    P += [E(0, .014, .077, .017 + .004 * g, .014, .015, .015), E(0, .060, .081, .027, .024, .020, .016)]
    for s in (1, -1):
        P += [u(Tubo([(.010 * s, .136, .0945), (.033 * s, .1435, .0905), (.057 * s, .1335, .066)], [.0050, .0058 + .001 * g, .004]), .012), tira(Ellipsoid(v3(.032 * s, .1235, .0985), (.0185, .0110, .0125)), .011)]
        c, r = v3(.0318 * s, .1225, .0765), .0165; P.append(u(Sphere(c, r), .0015)); no = lambda x, y, e: c + nrm(np.array([(x - .0318) * s, y - .1225, math.sqrt(max(1e-6, r * r - (x - .0318) ** 2 - (y - .1225) ** 2))])) * (r + e)
        P += [u(Tubo([no(x, y, .0004) for x, y in ((.0178, .1210), (.0245, .1282), (.0325, .1303), (.0400, .1270), (.0462, .1212))], [.0014, .0024, .0025, .0023, .0014]), .0012), u(Tubo([no(x, y, .0002) for x, y in ((.0178, .1205), (.0250, .1162), (.0325, .1148), (.0400, .1168), (.0462, .1212))], [.0012, .0018, .0019, .0018, .0012]), .0012)]
    P += [u(RoundCone(v3(0, .148, .0895), v3(0, .090, .1145), .0066, .0092), .014), E(0, .0855, .1160, .0092, .0082, .0092, .006)]
    for s in (1, -1): P += [u(Sphere(v3(.0102 * s, .0838, .1040), .0074), .006), tira(Sphere(v3(.0052 * s, .0768, .1090), .0028), .002)]
    P += [u(Tubo([(-.0215, .0552, .0895), (-.0075, .0606, .1010), (0, .0585, .1018), (.0075, .0606, .1010), (.0215, .0552, .0895)], [.0018, .0047, .0043, .0047, .0018]), .003), u(Tubo([(-.0190, .0535, .0895), (0, .0480, .0990), (.0190, .0535, .0895)], [.0020, .0060, .0020]), .003), tira(Tubo([(-.0235, .0553, .0905), (-.0070, .0548, .1040), (0, .0538, .1055), (.0070, .0548, .1040), (.0235, .0553, .0905)], .0012), .0015)]
    if orelha:
        for s in (1, -1): P += [E(.0785 * s, .105, -.012, .008, .027, .016, .006, rot_y(.35 * s)), tira(Ellipsoid(v3(.0865 * s, .107, -.007), (.005, .017, .009), rot_y(.35 * s)), .003)]
    return P


# ------------------------------ Blender ------------------------------
def bl():
    import bpy
    return bpy


def _limpo():
    bpy = bl(); bpy.ops.wm.read_factory_settings(use_empty=True); return bpy


def para_bl(m, nome='m', M=None, solda=False, cores=None, liso=True):
    """A Malha into Blender. solda: the points alike in place made one, the uv kept by corner."""
    bpy = bl(); V, F, F0 = m.V, m.F, m.F
    if solda: V, F, _ = solda_lugar(m)
    if solda and F.shape[1] == 3: ok = (F != np.roll(F, 1, 1)).all(1); F, F0 = F[ok], F0[ok]     # (a face whose points became one: Blender's decimator went round it for ever, L-2691)
    me = bpy.data.meshes.new(nome); k = F.shape[1]; me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, k, dtype=np.int32)); me.update(calc_edges=True)
    if m.uv is not None: L = me.uv_layers.new(name='uv'); L.data.foreach_set('uv', m.uv[F0.ravel()].astype(np.float32).ravel())
    if liso: me.polygons.foreach_set('use_smooth', np.ones(len(F), bool))
    for n, c in (cores or {}).items(): a = me.attributes.new(n, 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([c, np.ones((len(c), 1))], 1).astype(np.float32).ravel())
    if m.N is not None: me.normals_split_custom_set(m.N[m.F.ravel()].astype(np.float32))
    o = bpy.data.objects.new(nome, me); bpy.context.scene.collection.objects.link(o)
    if M is not None: import mathutils; o.matrix_world = mathutils.Matrix(np.asarray(M).tolist())
    return o


def solda_lugar(m, casa=2e-5):
    _, i, inv = np.unique(np.round(m.V / casa).astype(np.int64), axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); return m.V[i], inv[m.F], inv


def de_bl(o, uv=True):
    """A Blender mesh back, its points split where the uv is (triangles)."""
    me = o.data; me.calc_loop_triangles(); n = len(me.vertices); V = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3).astype(float); t = len(me.loop_triangles); T = np.empty(t * 3, np.int32); me.loop_triangles.foreach_get('vertices', T)
    if not uv or not me.uv_layers: return Malha(V, T.reshape(-1, 3))
    L = np.empty(t * 3, np.int32); me.loop_triangles.foreach_get('loops', L); U = np.empty(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', U); U = U.reshape(-1, 2)[L]
    k = np.concatenate([T[:, None], np.round(U * 1e5).astype(np.int64)], 1); _, i, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); return Malha(V[T[i]], inv.reshape(-1, 3), uv=U[i])


def _so_um(o):
    bpy = bl(); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o


def _fora(o): bpy = bl(); me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)


def remalha(ms, voxel, suaviza=2):
    """Shapes that cross made one skin (OpenVDB): voxel the step. The masks come back by the nearest point."""
    bpy = bl(); m = junta(ms) if isinstance(ms, (list, tuple)) else ms; o = para_bl(Malha(m.V, m.F)); o.data.remesh_voxel_size = voxel; q = o.modifiers.new('r', 'REMESH'); q.mode = 'VOXEL'; q.voxel_size = voxel; q.use_smooth_shade = True; _so_um(o); bpy.ops.object.modifier_apply(modifier='r')
    k = len(o.data.vertices); V = np.empty(k * 3, np.float32); o.data.vertices.foreach_get('co', V); F = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get('vertex_index', F); nf = np.empty(len(o.data.polygons), np.int32); o.data.polygons.foreach_get('loop_total', nf)
    r = Malha(V.reshape(-1, 3), F.reshape(-1, 4) if (nf == 4).all() else de_bl(o, False).F); _fora(o); r = r.suaviza(suaviza) if suaviza else r
    if m.A: _, i = spatial.cKDTree(m.V).query(r.V, workers=2); r.A = {n: a[i] for n, a in m.A.items()}
    return r


def subdivide(m, n=1):
    """Each face in four (Catmull-Clark): a posed low mesh made fine enough to carve."""
    bpy = bl(); o = para_bl(m, solda=True); q = o.modifiers.new('s', 'SUBSURF'); q.levels = q.render_levels = n; _so_um(o); bpy.ops.object.modifier_apply(modifier='s'); r = de_bl(o, m.uv is not None); _fora(o)
    if m.A: _, i = spatial.cKDTree(m.V).query(r.V, workers=2); r.A = {k: a[i] for k, a in m.A.items()}
    return r


def decima(m, tri, uv=True, angulo=66, margem=.004, simetria=False, peso=None, plano=0):
    """The light model of a sculpted one: tri triangles, its silhouette kept (the quadrics), its uv laid by itself in metres (uv
    False: none; 'mantem': the ones it has, its seams respected). peso: a number a point, 0 where to spend more (a face)."""
    bpy = bl(); q = m if len(m.V) < 1.2e6 else m; o = para_bl(q if uv == 'mantem' else Malha(q.V, q.F), solda=uv == 'mantem'); nt = len(m.tri()); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, tri / nt); d.use_collapse_triangulate = True
    if simetria: d.use_symmetry = True; d.symmetry_axis = 'X'
    if peso is not None: g = o.vertex_groups.new(name='p'); w = np.clip(np.asarray(peso, float), 0, 1); [g.add(np.nonzero(np.round(w * 10) == k)[0].tolist(), k / 10, 'REPLACE') for k in range(11)]; d.vertex_group = 'p'; d.vertex_group_factor = 1.0
    _so_um(o); bpy.ops.object.modifier_apply(modifier='d')
    if uv is True: _abre(o, angulo, margem)
    r = limpa(de_bl(o, bool(uv)), 1e-10); _fora(o)
    if uv is True: r = desdobra(_metros(r))
    return r


def _abre(o, angulo, margem):
    bpy = bl(); _so_um(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(angulo), island_margin=margem, area_weight=.4); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')


def abre(m, angulo=66, margem=.004):
    """The uv of a light shape laid by itself, in metres."""
    o = para_bl(Malha(m.V, m.F), solda=True); _abre(o, angulo, margem); r = de_bl(o); _fora(o); return desdobra(_metros(r))


def desdobra(r):
    """An island that folds over itself gives two places of the piece the same points of the picture (a dark cut on a lion's shin, L-2610): the
    triangles that lie on another of their own island are cut out of it, each to be laid by itself."""
    T = r.F; k = ilhas(r.uv, T)[T[:, 0]]; B = np.array([(1, 1, 1), (4, 1, 1), (1, 4, 1), (1, 1, 4), (3, 3, .6), (.6, 3, 3), (3, .6, 3)], float); B /= B.sum(1)[:, None]; fora = []
    for q in np.unique(k):
        i = np.nonzero(k == q)[0]; t = r.uv[T[i]]; n = len(i)
        if n < 3: continue
        a, b, c = t[:, 0], t[:, 1], t[:, 2]; X = np.einsum('pj,ijk->ipk', B, t).reshape(-1, 2); cr = lambda p, o, d: (d[None, :, 0] - o[None, :, 0]) * (p[:, None, 1] - o[None, :, 1]) - (d[None, :, 1] - o[None, :, 1]) * (p[:, None, 0] - o[None, :, 0]); C = np.zeros((n, n), bool)
        for j in range(0, len(X), 7 * 512): x = X[j:j + 7 * 512]; s1, s2, s3 = cr(x, a, b), cr(x, b, c), cr(x, c, a); C[j // 7:(j + len(x)) // 7] = (((s1 > 0) & (s2 > 0) & (s3 > 0)) | ((s1 < 0) & (s2 < 0) & (s3 < 0))).reshape(-1, 7, n).any(1)
        C |= C.T; np.fill_diagonal(C, False); ar = np.abs((b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])); ar = ar / ar.max()
        while C.any(): j = int((C.sum(1) - .5 * ar - 9 * ~C.any(1)).argmax()); fora.append(i[j]); C[j] = False; C[:, j] = False
    if not fora: return r
    fora = np.array(fora); v = T[fora].ravel(); n0 = len(r.V); F = T.copy(); F[fora] = n0 + np.arange(len(v)).reshape(-1, 3); mx = r.uv.max(0); uv = np.concatenate([r.uv, r.uv[v] + np.repeat(np.arange(1, len(fora) + 1), 3)[:, None] * (mx - r.uv.min(0) + .01)]); return enxuga(Malha(np.concatenate([r.V, r.V[v]]), F, {q: np.concatenate([x, x[v]]) for q, x in r.A.items()}, uv))


def _metros(r):
    T = r.F; a3 = np.linalg.norm(np.cross(r.V[T[:, 1]] - r.V[T[:, 0]], r.V[T[:, 2]] - r.V[T[:, 0]]), axis=1).sum(); e1, e2 = r.uv[T[:, 1]] - r.uv[T[:, 0]], r.uv[T[:, 2]] - r.uv[T[:, 0]]; a2 = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]).sum(); r.uv = r.uv * math.sqrt(a3 / max(a2, 1e-12)); return r


def fecha_normais(m, angulo=60):
    """The light model's normals: smooth across the edges softer than angulo, sharp across the harder; its points split where they differ."""
    m = Malha(m.V, m.tri(), m.A, m.uv); W = solda_lugar(m)[1]; ok = (W[:, 0] != W[:, 1]) & (W[:, 1] != W[:, 2]) & (W[:, 0] != W[:, 2]); T, W = m.F[ok], W[ok]; fn = np.cross(m.V[T[:, 1]] - m.V[T[:, 0]], m.V[T[:, 2]] - m.V[T[:, 0]]); ar = np.linalg.norm(fn, axis=1); fu = fn / np.maximum(ar, 1e-15)[:, None]
    P = m.V[T]; e = [nrm(P[:, (k + 1) % 3] - P[:, k]) for k in range(3)]; an = np.stack([np.arccos(np.clip(-(e[k] * e[k - 1]).sum(1), -1, 1)) for k in range(3)], 1)
    c = W.ravel(); f = np.repeat(np.arange(len(T)), 3); w = an.ravel() * np.sqrt(np.repeat(ar, 3) + 1e-15); o = np.argsort(c, kind='stable'); st = np.concatenate([[0], np.nonzero(np.diff(c[o]))[0] + 1, [len(c)]]); n = np.diff(st); N = np.zeros((len(c), 3)); lim = math.cos(math.radians(angulo))
    for v in np.unique(n):  # (the corners of the points of the same valence, all their pairs at once)
        g = st[:-1][n == v][:, None] + np.arange(v); q = o[g]; fq = fu[f[q]]; ok = np.einsum('aik,ajk->aij', fq, fq) > lim; N[q] = np.einsum('aij,aj,ajk->aik', ok.astype(float), w[q], fq)
    N = nrm(N); uv = (m.uv if m.uv is not None else np.zeros((len(m.V), 2)))[T.ravel()]; Pc = m.V[T.ravel()]; k = np.concatenate([np.round(Pc / 2e-5), np.round(uv * 1e6), np.round(N * 400)], 1).astype(np.int64); _, i, inv = np.unique(k, axis=0, return_index=True, return_inverse=True)
    return Malha(Pc[i], inv.reshape(-1, 3), {q: a[T.ravel()][i] for q, a in m.A.items()}, uv[i], N[i])


# ------------------------------ pieces and their atlas ------------------------------
class Peca:
    """A piece of a model: alta — its high (a Malha or several) —, leve — its light one, its uv in metres —, vezes — where it stands (4 × 4
    each: the first is the one baked; a mirrored one shares its picture) —, peso — the density of its picture against the others' —, gaiola —
    how far out of the light one the high may stand —, id — its number for the painter (tinta.py), sombra False: it casts none in the bake; modelo: whose it is (only the pieces of the same one shade it)."""
    def __init__(self, nome, alta, leve, vezes=None, peso=1.0, gaiola=.02, id=0, angulo=60, inteira=False, sombra=True, lugar=None, longe=None, modelo=''):
        self.nome = nome; self.alta = junta(alta) if isinstance(alta, (list, tuple)) else alta; self.leve = leve if leve.N is not None else fecha_normais(leve, angulo); self.vezes = [np.eye(4)] if vezes is None else [np.asarray(M, float) for M in vezes]
        self.peso, self.gaiola, self.id, self.inteira, self.sombra, self.lugar, self.longe, self.modelo = peso, gaiola, id, inteira, sombra, lugar, longe, modelo; self._longe = None
        T, V, q = self.leve.tri(), self.leve.V, self.leve.uv; a = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1); e1, e2 = q[T[:, 1]] - q[T[:, 0]], q[T[:, 2]] - q[T[:, 0]]; b = np.abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]); k = np.sqrt(b / np.maximum(a, 1e-15)); sem = a[k < .2 * np.median(k)].sum() / a.sum()
        if sem > .2 or b.sum() == 0: raise ValueError('%s: %.0f %% da pele leve sem lugar na figura (junta de uma forma sem uv? abre() lhe dá uma)' % (nome, 100 * sem))

    def de_longe(self, m):
        """The far one laid by hand, its points some of the light one's (the same uv, in metres): the packing gives them the same place in the
        picture — a long moulding keeps its drawing from afar, where a decimation crushes it."""
        from scipy.spatial import cKDTree; m = m if m.N is not None else fecha_normais(m, 38); i = cKDTree(np.c_[self.leve.uv, self.leve.V * 1e-5]).query(np.c_[m.uv, m.V * 1e-5])[1]; assert np.abs(self.leve.uv[i] - m.uv).max() < 1e-6, self.nome; self._longe = (m, i); return self   # (the two faces of a board have the same metres and two places in the picture: the nearer point is its own, L-2690)


def ilhas(uv, F):
    """The islands of a uv: a number for each point."""
    n = len(uv); E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]]]); return sp.csgraph.connected_components(sp.coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (n, n)), directed=False)[1]


def _arruma(I, G, W, H, s, gira):
    """The islands [(uv from 0, faces)] at s cells a unit into W × H cells, the greatest first, each at the lowest free place: [(x, y, turned)] or None."""
    from PIL import Image, ImageDraw
    from scipy import fft
    N = [fft.next_fast_len(H, True), fft.next_fast_len(W, True)]; occ = np.zeros((H, W), np.float32); out = [None] * len(I); tam = [np.ptp(q[0], 0) * s for q in I]
    for i in sorted(range(len(I)), key=lambda i: -(tam[i].max() * 2 + tam[i].min())):
        best = None
        for g in ((0, 1) if gira and max(tam[i]) > 2 else (0,)):
            uv = I[i][0][:, ::-1] * [-1, 1] if g else I[i][0]; uv = (uv - uv.min(0)) * s + 1.5; w, h = (np.ceil(uv.max(0)) + 2).astype(int)
            if w > W or h > H: continue
            im = Image.new('L', (int(w), int(h))); d = ImageDraw.Draw(im); [d.polygon([tuple(q) for q in uv[t]], fill=1, outline=1) for t in I[i][1]]; m = nd.binary_dilation(np.asarray(im) > 0, iterations=1).astype(np.float32)
            c = fft.irfft2(fft.rfft2(occ, N) * np.conj(fft.rfft2(m, N)), N)[:H - h + 1, :W - w + 1]; ok = c < .5
            if not ok.any(): continue
            y, x = np.unravel_index(np.argmin(np.where(ok, (np.arange(ok.shape[0]) + h)[:, None] * 2.0 + np.arange(ok.shape[1]) * .5 + w * .5, 1e9)), ok.shape); k = (y + h) * 2.0 + (x + w) * .5
            if best is None or k < best[0]: best = (k, x, y, g, m)
        if best is None: return None
        _, x, y, g, m = best; occ[y:y + m.shape[0], x:x + m.shape[1]] = np.maximum(occ[y:y + m.shape[0], x:x + m.shape[1]], m); out[i] = (x, y, g)
    return out


def _estica(V, T, uv):
    """How much of its picture each triangle takes for its own size."""
    a = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1); e, g = uv[T[:, 1]] - uv[T[:, 0]], uv[T[:, 2]] - uv[T[:, 0]]; return np.sqrt(np.abs(e[:, 0] * g[:, 1] - e[:, 1] * g[:, 0]) / np.maximum(a, 1e-15))


def empacota(pecas, lado, margem=5, area=(0, 0, 1, 1), gira=True):
    """The pieces' uv laid in one square, the density the same in all (times each one's peso); a piece with lugar = (u0, v0, u1, v1) keeps that
    place whole. area: the part of the square the others may take; margem: points between two islands. Returns the density, points a metre."""
    for p in pecas:
        if p.lugar is not None: q = p.leve.uv; a, b = q.min(0), q.max(0); l = np.array(p.lugar, float); p.leve.uv = l[:2] + (q - a) / (b - a) * (l[2:] - l[:2])
    livres = [p for p in pecas if p.lugar is None]
    if not livres: return 0
    cel = max(2.0, margem / 1.5); G = int(lado / cel); W, H = int((area[2] - area[0]) * G), int((area[3] - area[1]) * G); I = []; onde = []
    for p in livres:
        # (a hard edge splits the points, not the picture: the points of one place and one uv stay in one island, so the far level finds its strips whole)
        T = p.leve.tri(); w = np.unique(np.concatenate([np.round(p.leve.V / 2e-5), np.round(p.leve.uv * 1e6)], 1).astype(np.int64), axis=0, return_inverse=True)[1].ravel(); k = ilhas(p.leve.uv, w[T])[w]; kf = k[T[:, 0]]; o = np.argsort(kf, kind='stable')
        for q, fs in zip(np.unique(kf), np.split(T[o], np.nonzero(np.diff(kf[o]))[0] + 1)): v = np.nonzero(k == q)[0]; back = np.full(len(k), -1); back[v] = np.arange(len(v)); I.append((p.leve.uv[v] * p.peso, back[fs])); onde.append((p, v))
    ar = sum(np.abs((q[t[:, 1], 0] - q[t[:, 0], 0]) * (q[t[:, 2], 1] - q[t[:, 0], 1]) - (q[t[:, 1], 1] - q[t[:, 0], 1]) * (q[t[:, 2], 0] - q[t[:, 0], 0])).sum() / 2 for q, t in I)
    hi = math.sqrt(W * H / ar); lo = 0; bom = None; s = hi * .82
    for _ in range(9):
        r = _arruma(I, G, W, H, s, gira)
        if r is not None: bom, lo = (r, s), s
        else: hi = s
        if bom and hi / lo < 1.02: break
        s = (lo + hi) / 2 if lo else s * .88
    r, s = bom
    for (uv, _), (p, v), (x, y, g) in zip(I, onde, r):
        q = uv[:, ::-1] * [-1, 1] if g else uv; p.leve.uv[v] = ((q - q.min(0)) * s + 1.5 + [x, y]) / G + [area[0], area[1]]
    for p in pecas:
        if getattr(p, '_longe', None):
            m, i = p._longe; dm = _estica(m.V, m.tri(), m.uv); m.uv = p.leve.uv[i]; p.longe = m; e = _estica(m.V, m.tri(), m.uv) / np.maximum(dm, 1e-9); e = e / np.median(e)
            if e.max() > 2 or e.min() < .5: raise ValueError('%s: o nível de longe lê a figura esticada (%.2f a %.2f vezes)' % (p.nome, e.min(), e.max()))
    return s / G * lado


def poucos(Q, tol):
    """The points of a line that keep its shape within tol (their numbers): Douglas–Peucker."""
    k = {0, len(Q) - 1}; fila = [(0, len(Q) - 1)]
    while fila:
        a, b = fila.pop()
        if b - a < 2: continue
        t = nrm(Q[b] - Q[a]); w = Q[a + 1:b] - Q[a]; d = np.linalg.norm(w - (w @ t)[:, None] * t, axis=1); j = int(d.argmax())
        if d[j] > tol: k.add(a + 1 + j); fila += [(a, a + 1 + j), (a + 1 + j, b)]
    return np.array(sorted(k))


from forno import grava  # noqa: E402,F401 (the oven: the high onto the light in the atlas — the relief, the place, the masks, the shades: grava(pecas, lado, mascaras, ao, ao_longe, ao_perto))


def lods(pecas, tri1=None, frac=.22):
    """The pieces' light ones, all their times, in one — and the far level: (V, N, UV, F) twice, as pacote.py takes them."""
    a = junta([p.leve.move(M) for p in pecas for M in p.vezes]); a = Malha(a.V, a.tri(), uv=a.uv, N=a.N); n = len(a.F)
    longe = [q for p in pecas for M in p.vezes for q in ([p.longe.move(M)] if p.longe is not None else [])]; resto = [p.leve.move(M) for p in pecas for M in p.vezes if p.longe is None]
    alvo = int(tri1 or n * frac) - sum(len(q.tri()) for q in longe); b = []
    if resto: r = junta(resto); b.append(fecha_normais(decima(Malha(r.V, r.tri(), uv=r.uv), max(alvo, 40), uv='mantem'), 70))
    b = junta(b + [q if q.N is not None else fecha_normais(q, 70) for q in longe]); return [(a.V, a.N, a.uv, a.F), (b.V, b.N, b.uv, b.tri())]
