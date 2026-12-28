"""lampada: the horse's own studio light. One broad lamp, high and well to the side, so that muscle and bone throw their own small shadow (a lamp before the face makes any hide porcelain).
More than half of the directions the studio looks along are spent inside the lamp itself and inside the light from behind: their shadows come soft and whole, not as a stair of three or four hard ones."""
import ctypes, hashlib, math, os, subprocess, sys, tempfile
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.dirname(AQUI)]  # (this folder first: beside the studio stands the people's pele.py)
import barro
from PIL import Image
de = lambda az, el: np.array([math.sin(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el)), math.cos(math.radians(az)) * math.cos(math.radians(el))])
LUZ = {'picadeiro': dict(k=(-72, 44), raio=20, c=(2.20, 2.08, 1.91), base=(.040, .066), volta=(98, 24), v=(.44, .51, .62)), 'sela': dict(k=(-62, 44), raio=17, c=(2.05, 1.95, 1.80), base=(.044, .072), volta=(112, 24), v=(.46, .52, .62))}
for n in LUZ: barro.FUNDO[n] = ((.105, .112, .125), (.038, .039, .042))
# A fire at night is not a lamp far away: it stands somewhere (onde: metres to the right of what the lens looks at, up from the ground, toward the lens), its light opens out from there and falls with the square of the way; the moon is behind.
LUZ['fogueira'] = dict(k=(-34, -2), raio=36, onde=(-1.50, .95, 2.15), chama=(5, 16), c=(13.5, 5.9, 2.0), base=(.0035, .008), volta=(138, 34), v=(.72, .98, 1.50)); barro.FUNDO['fogueira'] = ((.0105, .0125, .0185), (.0045, .0045, .0055))
_esfera, _luz = barro.esfera, barro.luz; MIRA, LAMP = [None], [None]


def mira(nome=None, giro=0, alto=0, lamp=None):
    """The lamp goes with the lens: say where the lens will stand before the scene is made. No name: the old even sphere. lamp: another place for it (degrees round, degrees up)."""
    a, e = math.radians(giro), math.radians(alto); z = np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)]); x = barro.nrm(np.cross([0, 1, 0], z)); L = np.stack([x, np.cross(z, x), z]); LAMP[0] = lamp or LUZ.get(nome, {}).get('k'); MIRA[0] = None if nome not in LUZ else (nome, de(*LAMP[0]) @ L, de(*LUZ[nome]['volta']) @ L)


def reparte(n): m, b = int(n * .42), max(n // 7, 3); return n - m - b, m, b  # (how many directions look all round, into the lamp, into the light from behind)
def _roda(k, raio, m):
    """m directions spread inside a round lamp that stands at k."""
    i = np.arange(m) + .5; c = 1 - (1 - math.cos(math.radians(raio))) * i / m; s = np.sqrt(1 - c * c); a = math.pi * (1 + 5 ** .5) * i; x = barro.nrm(np.cross(k, (0, 1, .01))); y = np.cross(k, x); return c[:, None] * k + (s * np.cos(a))[:, None] * x + (s * np.sin(a))[:, None] * y


def esfera(n):
    if MIRA[0] is None: return _esfera(n)
    nome, k, tras = MIRA[0]; u, m, b = reparte(n); return np.concatenate([_esfera(u), _roda(k, LUZ[nome]['raio'], m), _roda(tras, 18, b)]).astype(np.float32)


def luz(nome, D, R):
    if nome not in LUZ: w, k, c, *r = _luz(nome, D, R); return w + barro._disco(D, k, r[0], c) if r else w, k, c  # (a studio that gives its key lamp apart, and how wide it is: here it is seen with the others)
    q = LUZ[nome]; u, m, b = reparte(len(D)); y = np.maximum(D[:u, 1], 0); w = np.empty((len(D), 3)); w[:u] = (q['base'][0] + q['base'][1] * y)[:, None] * np.array([.90, 1., 1.14]) * 4 * math.pi / u; w[u:u + m] = 0 if 'onde' in q else np.array(q['c']) / m; w[u + m:] = np.array(q['v']) / b; return w, R.T @ de(*LAMP[0]), q['c']


def chao(raio=4.2, de_=1.15, ate=3.5, centro=(0, .10), passo=.05, cor=(.30, .29, .28)):
    """The studio's floor: it has no edge, for it goes into the backdrop before it ends (foge: 0 floor, 1 backdrop)."""
    g = barro.chao(-raio, raio, -raio, raio, passo, cor=cor); d = np.hypot(g['v'][:, 0] - centro[0], g['v'][:, 2] - centro[1]); return dict(g, foge=some(d, de_, ate))
def some(d, a, b): t = np.clip((d - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


# what a wet eye has in it: the lamp's window (half breadth and half height, degrees; how bright) and how much of an open sky over a dark ground
BRILHO = (-37, 34)  # (a portrait's lamp is too far to the side for its window to fall on the globe: a small one nearer the lens, for the eye alone, as every portrait maker has; degrees round and up from the lens)
JANELA = {'picadeiro': (13, 19, 21., 1.), 'sela': (12, 18, 21., 1.), 'atelie': (11, 15, 21., 1.), 'fogo': (9, 9, 17., .10), 'fogueira': (7, 10, 19., .03), 'sol': (3.5, 3.5, 60., 1.6)}
_TOM = barro.tom((np.linspace(0, 1, 16384) ** 2) * 6.)  # (barro.tom out of a table)


_LIB = [None]
def lib():
    if _LIB[0] is None:
        a = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lampada.c'); so = os.path.join(tempfile.gettempdir(), 'lampada-%s.so' % hashlib.md5(open(a, 'rb').read()).hexdigest()[:10])
        if not os.path.exists(so): t = '%s.%d' % (so, os.getpid()); subprocess.run(['cc', '-O3', '-ffast-math', '-march=native', '-fopenmp', '-shared', '-fPIC', a, '-o', t, '-lm'], check=True); os.replace(t, so)
        _LIB[0] = ctypes.CDLL(so)
    return _LIB[0]


_QUIETO = {}
def _tampa(v):
    """A flat floor told in few triangles: its outline, cut in halves and halves again."""
    from scipy.spatial import ConvexHull; h = ConvexHull(v[:, [0, 2]]).vertices; h = h[np.unique(np.linspace(0, len(h) - 1, min(len(h), 33)).astype(int))]
    def corta(i, j): m = (i + j) // 2; return [] if j - i < 2 else [(h[i], h[m], h[j])] + corta(i, m) + corta(m, j)
    return np.array(corta(0, len(h) - 1), np.int32)


class Cena(barro.Cena):
    """The studio's scene, with what clay alone has not: hair, along which the light slides (and which the lens never lets grow thinner than it can draw), and eyes that are wet. A model says so by itself: tg, the way each point's strand runs; lg, how far the point stands from its strand's line; a roughness k under a fifth is water."""
    def __init__(s, modelos, dirs=512, res=900, folga=None):
        F32 = np.float32; p, l, f_ = barro._p, barro._l, ctypes.c_float; m_ = [m if isinstance(m, dict) else dict(np.load(m)) for m in modelos]; L = [barro.leva(m) for m in m_]; o = np.cumsum([0] + [len(a[0]) for a in L]); s.v, s.n, s.c, s.k = [np.ascontiguousarray(np.concatenate([a[j] for a in L]), F32) for j in (0, 2, 3, 4)]; s.f = np.ascontiguousarray(np.concatenate([a[1] + b for a, b in zip(L, o)]), np.int32)
        nada = lambda m, q, d: np.asarray(m[q], F32) if m.get(q) is not None else np.zeros((len(m['v']),) + d, F32); s.tg, s.lg, s.foge = [np.concatenate([nada(m, q, d) for m in m_]) for q, d in (('tg', (3,)), ('lg', (3,)), ('foge', ()))]; s.meio = (s.v.min(0) + s.v.max(0)) / 2; s.R = float(np.linalg.norm(s.v - s.meio, axis=1).max()) * 1.01; s.D = barro.esfera(dirs)
        # (the lamps look at what stands on the floor, not at the floor's far ends: their squares are twice as small so. And a flat floor hides as much with a few big triangles as with its thousands)
        ch = [m.get('foge') is not None for m in m_]; v = np.concatenate([a[0] for a, c in zip(L, ch) if not c] or [a[0] for a in L]); meio = (v.min(0) + v.max(0)) / 2; R = float(np.linalg.norm(v - meio, axis=1).max()) * 1.01; F = np.ascontiguousarray(np.concatenate([(_tampa(a[0]) if c and np.ptp(a[0][:, 1]) < 1e-9 else a[1]) + b for a, b, c in zip(L, o, ch)]), np.int32)
        s.O = np.empty((len(s.v), dirs), np.uint8); lib().olha(p(np.ascontiguousarray(s.v - meio, F32)), p(s.n), l(len(s.v)), p(F), l(len(F)), p(s.D), l(dirs), l(res), f_(R), f_(folga or max(2.2 * R / res, .0006)), p(s.O))
        s._aquieta(2.2 * R / res, res); u = dirs if MIRA[0] is None else reparte(dirs)[0]; s.ao = np.clip(s.O[:, :u].sum(1, dtype=np.int64) / 255. * (4 / u), 0, 1)  # (how open a point is, is asked of the even ones alone)

    def _aquieta(s, grao, res, voltas=3):
        """Where the net is finer than the studio's own grain (the squares in which its lamps see the scene) each point would take a shade of its own, and the skin would look scaly: there it is shared among neighbours that look the same way. Not on hair. (Who shares with whom is found once for each net: a film has one.)"""
        from scipy.sparse import csr_matrix; f = s.f; chave = (len(s.v), len(f), res, hash(f[::211].tobytes()))
        if chave not in _QUIETO:
            e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); d = np.linalg.norm(s.v[e[:, 0]] - s.v[e[:, 1]], axis=1); N = len(s.v); g = np.maximum(np.bincount(e[:, 0], minlength=N), 1); miudo = (np.bincount(e[:, 0], d, N) / g < grao) & (np.abs(s.lg).sum(1) == 0) & (s.foge == 0); e = e[miudo[e].all(1)]; _QUIETO.clear(); _QUIETO[chave] = None
            if len(e): a, b = np.concatenate([e, e[:, ::-1]]).T; q, a = np.unique(a, return_inverse=True); b = np.searchsorted(q, b); w = np.maximum((s.n[q[a]] * s.n[q[b]]).sum(1), 0) ** 6; A = csr_matrix((w, (a, b)), (len(q), len(q)), np.float32); d = np.asarray(A.sum(1)).ravel(); _QUIETO[chave] = q, A.multiply((1 / (d + 1.5))[:, None]).tocsr(), (1.5 / (d + 1.5)).astype(np.float32)[:, None]
        if _QUIETO[chave] is None: return
        q, A, c = _QUIETO[chave]
        for j in range(0, s.O.shape[1], 64):
            O = s.O[q, j:j + 64].astype(np.float32)
            for _ in range(voltas): O = A @ O + c * O
            s.O[q, j:j + 64] = np.clip(O + .5, 0, 255)

    def _fogueira(s, q, alvo, x, E):
        """The fire's light, given to E: each point looks for the flames where they stand from there. Returns what of them each sees, and for the lens the way to them and their strength at what it looks at."""
        F32 = np.float32; h = barro.nrm(np.array([x[0], 0, x[2]])); u, m, _ = reparte(len(s.D)); a, b, c = q['onde']; P = np.array([alvo[0], 0, alvo[2]]) + a * h + np.array([0, b, 0]) + c * np.cross(h, [0, 1, 0]); D = s.D[u:u + m].T; r0, r1 = [math.cos(math.radians(g)) for g in q['chama']]; vk = np.empty(len(s.v), F32)
        for i in range(0, len(s.v), 20000):
            j = slice(i, i + 20000); d = (P - s.v[j]).astype(F32); r2 = (d * d).sum(1); d /= np.sqrt(r2)[:, None]; w = np.clip((d @ D - r1) / (r0 - r1), 0, 1); g = (s.O[j, u:u + m] / np.float32(255) * w).sum(1) / np.maximum(w.sum(1), .5); E[j] += (g / r2)[:, None] * np.array(q['c'], F32); vk[j] = np.clip(g / np.maximum((s.n[j] * d).sum(1), .06), 0, 1)
        k = P - alvo; l = np.linalg.norm(k); return vk, k / l, np.array(q['c']) / l ** 2

    def foto(s, giro=0., alto=0., nome='atelie', w=420, h=520, alvo=None, campo=None, fov=16., ss=2, olho=None, fundo=None):
        """As barro.Cena.foto, and hair and water besides."""
        F32 = np.float32; nrm = barro.nrm; W, H = w * ss, h * ss; alvo = s.meio if alvo is None else np.asarray(alvo, float); campo = campo or 2 * s.R; a, e = math.radians(giro), math.radians(alto)
        if olho is None: olho = alvo + campo / 2 / math.tan(math.radians(fov) / 2) * np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)])
        olho = np.asarray(olho, float); z = nrm(olho - alvo); x = nrm(np.cross([0, 1, 0], z)); y = np.cross(z, x); R = np.stack([x, y, z]); foc = H / 2 / math.tan(math.radians(fov) / 2)
        # (a triangle that goes by the eye, one corner behind it, is not drawn: a wide floor hid the horse from a near lens)
        def poe(p): q = p - olho; d = -(q @ z); ok = d > .02; d1 = np.where(ok, d, 1.); S = np.stack([W / 2 + (q @ x) / d1 * foc, H / 2 - (q @ y) / d1 * foc, -1 / d1], 1); S[~ok] = -1e6; return S, d1, ok
        S, d1, ok = poe(s.v); f = s.f if ok.all() else np.ascontiguousarray(np.where(ok[s.f].all(1)[:, None], s.f, 0), np.int32); fio = np.flatnonzero(np.abs(s.lg).sum(1) > 0)
        if len(fio): Sa = poe(s.v[fio] - s.lg[fio])[0]; d = S[fio, :2] - Sa[:, :2]; l = np.linalg.norm(d, axis=1); S[fio, :2] += d * np.clip(.62 / np.maximum(l, .02) - 1, 0, 30)[:, None]
        Z = np.full(W * H, 1e30, F32); T = np.full(W * H, -1, np.int32); B = np.zeros((W * H, 2), F32); p_ = barro._p; barro.lib().traca(p_(np.ascontiguousarray(S, F32)), p_(f), barro._l(len(f)), barro._l(W), barro._l(H), p_(Z), p_(T), p_(B))
        L, k, forca = barro.luz(nome, s.D, R); E = np.zeros_like(s.v)
        for i in range(0, len(E), 20000): E[i:i + 20000] = s.O[i:i + 20000].astype(F32) @ (L / 255.).astype(F32)
        def ve(k_): near = np.argsort(-(s.D @ k_))[:max(3, len(s.D) // 16)]; return np.clip(s.O[:, near].mean(1) / 255. / np.maximum(s.n @ k_, .06), 0, 1)
        vk = ve(k) if 'onde' not in LUZ.get(nome, {}) else None
        if vk is None: vk, k, forca = s._fogueira(LUZ[nome], alvo, x, E)
        media = (E * s.ao[:, None]).mean(0); E = E + (1 - s.ao)[:, None] * s.c * (media * .55 + E * .55)
        c0, c1 = [np.array(v, F32) for v in (fundo or barro.FUNDO[nome])]; q = LUZ.get(nome); tras = R.T @ de(*q['volta']) if q else k; vt = ve(tras) if q and s.tg.any() else vk; a, b, brilho, ceu = JANELA.get(nome, JANELA['atelie']); ko = R.T @ de(*BRILHO) if nome in ('picadeiro', 'sela', 'atelie') else k; xo = nrm(np.cross([0, 1, .001], ko))
        p = np.concatenate([olho, k, np.broadcast_to(forca, 3), tras, np.array(q['v']) * 1.5 if q else np.zeros(3), ko, xo, np.cross(ko, xo), [a, b, brilho, ceu, a > 10, q is not None]]).astype(F32); im = np.empty((H, W, 3), np.uint8); q_ = lambda a: p_(np.ascontiguousarray(a, F32))
        lib().pinta(barro._l(W), barro._l(H), p_(T), p_(B), p_(s.f), q_(d1), *[q_(a) for a in (s.v, s.n, s.c, s.k, E, vk, vt, s.ao, s.tg, s.foge, c0, c1, p)], p_(_TOM), p_(im)); im = Image.fromarray(im); return im.resize((w, h), Image.LANCZOS) if ss > 1 else im

barro.esfera, barro.luz, barro.Cena = esfera, luz, Cena
