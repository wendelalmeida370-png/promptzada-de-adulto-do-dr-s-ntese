# massa: the sculptor's few tools, for any beast — the masses (a loft, a muscle, a cord, an ovoid, a relief), the skeleton they hang from, the pose, and
# the skin drawn over them all (campo.c). A mass is written once, in the standing square; every one of its points says from which bones it hangs, so that a
# pose moves the points and the skin is made again over them: a joint that bends keeps its flesh. The left side (+x) is written, the right is its mirror.
import ctypes, hashlib, math, os, re, subprocess, tempfile
import numpy as np
from scipy.interpolate import Akima1DInterpolator
AQUI = os.path.dirname(os.path.abspath(__file__)); F32 = np.float32; LOFT, OVO, CORDA, RELEVO, ABRE, FECHA = range(6)
nrm = lambda a: np.asarray(a, float) / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)
_LIB = None
def lib():
    global _LIB
    if _LIB is None:
        c = open(os.path.join(AQUI, 'campo.c')).read(); so = os.path.join(tempfile.gettempdir(), 'campo-%s.so' % hashlib.md5(c.encode()).hexdigest()[:10])
        if not os.path.exists(so): t = '%s.%d' % (so, os.getpid()); subprocess.run(['cc', '-O3', '-ffast-math', '-march=native', '-fopenmp', '-shared', '-fPIC', os.path.join(AQUI, 'campo.c'), '-o', t, '-lm'], check=True); os.replace(t, so)
        _LIB = ctypes.CDLL(so); _LIB.rede.restype = ctypes.c_long
    return _LIB
_p = lambda a: None if a is None else a.ctypes.data_as(ctypes.c_void_p)


def outro(n):
    """The bone of the other side: ombroE → ombroD, orelhaE1 → orelhaD1."""
    return re.sub(r'E(?=\d*$)', 'D', n)


class Massa:
    """kind, name, the joint k, sign, and its points in the bind pose; ossos: for each point a dict bone → weight."""
    def __init__(s, tipo, nome, k=.01, sinal=1, P=None, ossos=None, **m): s.tipo, s.nome, s.k, s.sinal, s.P, s.ossos = tipo, nome, k, sinal, None if P is None else np.asarray(P, float), ossos; s.m = m
    def espelho(s):
        """The same mass on the right side."""
        m = dict(s.m)
        for a in ('u', 'v', 'eixos', 'fora', 'lat', 'proj'):
            if m.get(a) is not None: m[a] = np.asarray(m[a], float) * (-1, 1, 1)
        P = None if s.P is None else s.P * (-1, 1, 1); return Massa(s.tipo, s.nome + "'", s.k, s.sinal, P, None if s.ossos is None else [{outro(b): w for b, w in o.items()} for o in s.ossos], **m)


def pesos(osso, n):
    """'ulna' for all the points, or one entry a point: a name, or 'a:.3 b:.7'."""
    um = lambda o: o if isinstance(o, dict) else {k.split(':')[0]: float(k.split(':')[1]) if ':' in k else 1. for k in o.split()}
    return [um(osso)] * n if isinstance(osso, (str, dict)) else [um(o) for o in osso]


def secao(pts, q=64):
    """A closed section from the points of its half (x ≥ 0, from the top to the bottom), seen from its centre (0, 0): the radius at every angle, 0 at the top."""
    p = np.asarray(pts, float); a = np.arctan2(p[:, 0], p[:, 1]); r = np.hypot(p[:, 0], p[:, 1]); i = np.argsort(a); a, r = a[i], r[i]; a[0] = 0.; a[-1] = math.pi
    A = np.concatenate([-a[1:4][::-1], a, 2 * math.pi - a[-4:-1][::-1]]); R = np.concatenate([r[1:4][::-1], r, r[-4:-1][::-1]]); t = np.linspace(0, 2 * math.pi, q, endpoint=False); t = np.where(t > math.pi, 2 * math.pi - t, t); return Akima1DInterpolator(A, R)(t)


def quadrantes(F, B, L, M, e=2., q=64):
    """A section by its four half-breadths: before (v), behind, to the side (u), to the inside; e: 2 an ellipse, more squarer (or four numbers: front-side, side-back, back-in, in-front)."""
    t = np.linspace(0, 2 * math.pi, q, endpoint=False); s, c = np.sin(t), np.cos(t); V = np.where(c >= 0, F, B); U = np.where(s >= 0, L, M); e = np.broadcast_to(e, (4,)); n = np.where(s >= 0, np.where(c >= 0, e[0], e[1]), np.where(c >= 0, e[3], e[2]))
    return (np.abs(c / V) ** n + np.abs(s / U) ** n) ** (-1 / n)


def loft(nome, est, osso, k=.02, sinal=1, passo=.012, **m):
    """Stations: (centre, u, v, radii)."""
    return Massa(LOFT, nome, k, sinal, [e[0] for e in est], pesos(osso, len(est)), u=np.array([e[1] for e in est], float), v=np.array([e[2] for e in est], float), R=np.array([e[3] for e in est], float), passo=passo, **m)


def musculo(nome, pts, osso, fora=(1, 0, 0), k=.012, sinal=1, e=2., passo=.012, tampa=1.5, mergulho=.9, **m):
    """A fusiform mass along a line. Each point: x, y, z, how thick (half, along «fora»), how broad (half); or x, y, z, F, B, L, M: four half-breadths, «fora» the front."""
    P = np.array([p[:3] for p in pts], float); O = pesos(osso, len(P)); R = [quadrantes(p[3], p[3], p[4], p[4], e) if len(p) == 5 else quadrantes(*p[3:7], p[7] if len(p) > 7 else e) for p in pts]; f = np.asarray(fora, float); f = np.broadcast_to(f, P.shape).copy()
    if tampa:  # (the ends rounded, as deep as the end is thin)
        for i, j in ((0, 1), (-1, -2)):
            d = nrm(P[i] - P[j]); r = np.min(R[i]); m_ = nrm(f[i] - d * (f[i] @ d)); C = [(P[i] + d * r * tampa * t - m_ * r * mergulho * t * t, R[i] * w) for t, w in ((.5, .87), (.80, .6), (.95, .31), (1., .05))]; Q, S = [c[0] for c in C], [c[1] for c in C]
            if i == 0: P = np.concatenate([Q[::-1], P]); R = S[::-1] + list(R); O = [O[0]] * 4 + O; f = np.concatenate([f[:1]] * 4 + [f])
            else: P = np.concatenate([P, Q]); R = list(R) + S; O = O + [O[-1]] * 4; f = np.concatenate([f] + [f[-1:]] * 4)
    return Massa(LOFT, nome, k, sinal, P, O, fora=f, R=np.array(R), passo=passo, lat=m.pop('lat', (1, 0, 0)), **m)


def ovo(nome, c, r, osso, eixos=None, k=.012, sinal=1, **m): return Massa(OVO, nome, k, sinal, [c], pesos(osso, 1), r=r, eixos=np.eye(3) if eixos is None else nrm(eixos), **m)
def corda(nome, pts, osso, k=.006, sinal=1, **m): return Massa(CORDA, nome, k, sinal, [p[:3] for p in pts], pesos(osso, len(pts)), w=[(p[3], 0) for p in pts], **m)
def relevo(nome, pts, osso, h=.003, w=.006, proj=None, **m):
    """A soft ridge (h > 0) or furrow (h < 0) along a line; proj: the way along which its points are carried onto the skin before anything else. A point may bring its own h and w."""
    return Massa(RELEVO, nome, 0, 1, [p[:3] for p in pts], pesos(osso, len(pts)), w=[(p[3], p[4]) if len(p) > 4 else (h, w) for p in pts], proj=proj, **m)
def abre(nome): return Massa(ABRE, nome)
def fecha(nome, k=.02, sinal=1): return Massa(FECHA, nome, k, sinal)


# ---------------------------------------------------------------------------------------------------------------- the skeleton and the pose
class Esqueleto:
    """ossos: [(name, parent, head, tail)] in the bind pose, in the order of the contract."""
    def __init__(s, ossos): s.nomes = [o[0] for o in ossos]; s.pai = {o[0]: o[1] for o in ossos}; s.cab = {o[0]: np.array(o[2], float) for o in ossos}; s.fim = {o[0]: np.array(o[3], float) for o in ossos}
    def quadros(s, pose=None):
        """pose: bone → (rx, ry, rz) in degrees about the body's own axes at the bone's head, after its parent's (or a dict with giro and leva: a shift in metres). Returns bone → (R, t): x' = R x + t."""
        pose = pose or {}; M = {}
        def de(n):
            if n in M: return M[n]
            g = pose.get(n, (0, 0, 0)); l = np.zeros(3)
            if isinstance(g, dict): l = np.asarray(g.get('leva', l), float); g = g.get('giro', (0, 0, 0))
            a, b, c = np.radians(g); X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]); Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]]); Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
            r = Y @ X @ Z; h = s.cab[n]; t = h + l - r @ h
            if s.pai[n] is not None: R0, t0 = de(s.pai[n]); r, t = R0 @ r, R0 @ t + t0
            M[n] = (r, t); return M[n]
        for n in s.nomes: de(n)
        return M


def _posa(P, ossos, M, vetor=False):
    out = np.zeros_like(P)
    for i, o in enumerate(ossos):
        S = sum(o.values())
        for b, w in o.items(): R, t = M[b]; out[i] += w / S * (R @ P[i] + (0 if vetor else t))
    return nrm(out) if vetor else out


# ---------------------------------------------------------------------------------------------------------------- the field
class Campo:
    def __init__(s, massas, M=None):
        """M: the frames of a pose (none: the bind)."""
        I, K, B, D, n = [], [], [], [], 0; pilha = []; s.nomes = [m.nome for m in massas]
        P_ = lambda m: m.P if M is None else _posa(m.P, m.ossos, M); V_ = lambda m, a: np.asarray(m.m[a], float) if M is None else _posa(np.asarray(m.m[a], float), m.ossos, M, True)
        for g, m in enumerate(massas):
            if m.tipo == ABRE: pilha.append(g); I.append([ABRE, 1, 0, 0, 0, 0]); K.append(0); B.append([1e9] * 3 + [-1e9] * 3); continue
            if m.tipo == FECHA: a = pilha.pop(); b = np.array(B[a + 1:g]); q = np.concatenate([b[:, :3].min(0) - m.k, b[:, 3:].max(0) + m.k]); B[a] = list(q); B.append(list(q)); I.append([FECHA, m.sinal, 0, 0, 0, 0]); K.append(m.k); continue
            P = P_(m); f = m.k; nt = nq = 0
            if m.tipo == LOFT:
                R = m.m['R']; dl = np.linalg.norm(np.diff(P, axis=0), axis=1); t = np.concatenate([[0], np.cumsum(np.maximum(dl, 1e-5))])
                if 'fora' in m.m: v = V_(m, 'fora'); T = None
                else: v, u = V_(m, 'v'), V_(m, 'u'); T = True
                x = np.concatenate([np.linspace(a, b, max(int((b - a) / m.m['passo'] + .999), 1), endpoint=False) for a, b in zip(t[:-1], t[1:])] + [t[-1:]]); nt = len(x); lin = len(t) < 3; it = (lambda A: np.stack([np.interp(x, t, A[:, j]) for j in range(A.shape[1])], 1)) if lin else (lambda A: Akima1DInterpolator(t, A)(x))
                C, Rr, v = it(P), np.maximum(it(R), .0008), nrm(it(v)); tg = nrm(np.gradient(C, x, axis=0))
                if T is None: v = nrm(v - (v * tg).sum(1, keepdims=True) * tg); u = np.cross(tg, v); u *= np.sign((u @ np.asarray(m.m.get('lat', (1, 0, 0)), float)).sum() or 1); nn = tg
                else: u = it(u); u = nrm(u - (u * v).sum(1, keepdims=True) * v); nn = np.cross(u, v); nn *= np.sign((nn * tg).sum(1, keepdims=True))
                nq = Rr.shape[1]; d = np.concatenate([np.concatenate([C, nn, u, v], 1).ravel(), Rr.ravel()]); rm = Rr.max(1)[:, None]; b = np.concatenate([(C - rm).min(0) - f, (C + rm).max(0) + f])
            elif m.tipo == OVO: e = np.asarray(m.m['eixos'], float); e = e if M is None else _posa(e, m.ossos * 3, M, True); r = np.asarray(m.m['r'], float); d = np.concatenate([P[0]] + [np.append(e[j], r[j]) for j in range(3)]); a = np.sqrt(((e * r[:, None]) ** 2).sum(0)); b = np.concatenate([P[0] - a - f, P[0] + a + f])
            else:
                w = np.asarray(m.m['w'], float)
                if len(P) > 2: t = np.concatenate([[0], np.cumsum(np.maximum(np.linalg.norm(np.diff(P, axis=0), axis=1), 1e-5))]); x = np.linspace(0, t[-1], max(int(t[-1] / .008) + 2, 2 * len(P))); P = Akima1DInterpolator(t, P)(x); w = np.stack([np.interp(x, t, w[:, j]) for j in (0, 1)], 1)
                nt = len(P); d = np.concatenate([P, w], 1).ravel(); rm = (w[:, 0] if m.tipo == CORDA else 3 * w[:, 1])[:, None]; b = np.concatenate([(P - rm).min(0) - f, (P + rm).max(0) + f])
            I.append([m.tipo, m.sinal, n, nt, nq, 0]); K.append(max(m.k, 1e-5)); B.append(list(b)); D.append(d); n += len(d)
        s.I = np.ascontiguousarray(I, np.int32); s.K = np.ascontiguousarray(K, F32); s.B = np.ascontiguousarray(B, F32); s.D = np.ascontiguousarray(np.concatenate(D), F32)
    @property
    def _a(s): return _p(s.I), _p(s.K), _p(s.B), _p(s.D), ctypes.c_long(len(s.I))
    def mede(s, P): P = np.ascontiguousarray(P, F32).reshape(-1, 3); O = np.zeros(len(P), F32); lib().mede_pontos(*s._a, _p(P), ctypes.c_long(len(P)), _p(O)); return O
    def pele(s, h, lo=None, hi=None, eps=.0008, voltas=2):
        """The skin as a net of quads h apart: v, f, n."""
        lo = s.B[:, :3][s.I[:, 0] != RELEVO].min(0) if lo is None else np.asarray(lo); hi = s.B[:, 3:][s.I[:, 0] != RELEVO].max(0) if hi is None else np.asarray(hi); lo, hi = np.ascontiguousarray(lo - 2 * h, F32), np.ascontiguousarray(hi + 2 * h, F32); mv = int(16 / h ** 2) + 100000; V = np.zeros((mv, 3), F32); F = np.zeros((mv, 4), np.int32); nf = ctypes.c_long()
        nv = lib().rede(*s._a, _p(lo), _p(hi), ctypes.c_float(h), _p(V), ctypes.c_long(mv), _p(F), ctypes.c_long(mv), ctypes.byref(nf)); assert nv <= mv and nf.value <= mv, (nv, nf.value)
        V = V[:nv].copy(); F = F[:nf.value].copy(); F = F[(F >= 0).all(1)][:, ::-1].copy(); N = np.zeros_like(V); lib().assenta(*s._a, _p(V), _p(N), ctypes.c_long(nv), ctypes.c_float(h), ctypes.c_float(eps), voltas); return V.astype(float), F, N.astype(float)


def assenta(massas):
    """Carries onto the skin the points of the reliefs that ask for it (proj: the way in), in the bind pose, and returns the masses."""
    c = Campo([m for m in massas if m.tipo != RELEVO])
    for m in massas:
        if m.tipo != RELEVO or m.m.get('proj') is None: continue
        d = nrm(np.asarray(m.m['proj'], float)); P = m.P.copy(); t = np.linspace(-.12, .12, 241); Q = P[:, None] - d * t[:, None]; f = c.mede(Q.reshape(-1, 3)).reshape(len(P), -1)
        for i in range(len(P)):  # (the crossing nearest to where the hand wrote the point)
            j = np.flatnonzero((f[i, :-1] < 0) != (f[i, 1:] < 0))
            if len(j): a = j[np.argmin(np.abs(t[j]))]; w = f[i, a] / (f[i, a] - f[i, a + 1]); P[i] = Q[i, a] + w * (Q[i, a + 1] - Q[i, a])
        m.P = P; m.m['proj'] = None
    return massas


def tensiona(v, f, w, L, h):
    """The skin drawn tight over the flesh: the net relaxed over a length of L metres where w is 1 and not at all where it is 0 (bone and tendon stay sharp)."""
    from scipy.sparse import coo_matrix, diags
    n = len(v); f = np.asarray(f); a = f.ravel(); b = np.roll(f, -1, 1).ravel(); A = coo_matrix((np.ones(2 * len(a), F32), (np.r_[a, b], np.r_[b, a])), (n, n)).tocsr(); A.data[:] = 1; g = np.maximum(np.asarray(A.sum(1)).ravel(), 1); A = diags((1 / g).astype(F32)) @ A
    x = v.astype(F32); k = (.5 * np.asarray(w, F32))[:, None]
    for _ in range(max(int(L * L / (.25 * h * h) + .5), 1)): x = x + k * (A @ x - x)
    return x.astype(float)
