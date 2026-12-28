"""lampada: the horse's own studio light. One broad lamp, high and well to the side, so that muscle and bone throw their own small shadow (a lamp before the face makes any hide porcelain).
Half of the directions the studio looks along are spent inside the lamp itself: its shadows come soft and whole, not as a stair of three or four hard ones."""
import ctypes, hashlib, math, os, subprocess, sys, tempfile
import numpy as np
sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
import barro
from PIL import Image
de = lambda az, el: np.array([math.sin(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el)), math.cos(math.radians(az)) * math.cos(math.radians(el))])
LUZ = {'picadeiro': dict(k=(-72, 44), raio=20, c=(2.20, 2.08, 1.91), base=(.040, .066), volta=(98, 24), v=(.44, .51, .62)), 'sela': dict(k=(-62, 44), raio=17, c=(2.05, 1.95, 1.80), base=(.044, .072), volta=(112, 24), v=(.46, .52, .62))}
for n in LUZ: barro.FUNDO[n] = ((.105, .112, .125), (.038, .039, .042))
_esfera, _luz = barro.esfera, barro.luz; MIRA, LAMP = [None], [None]


def mira(nome=None, giro=0, alto=0, lamp=None):
    """The lamp goes with the lens: say where the lens will stand before the scene is made. No name: the old even sphere. lamp: another place for it (degrees round, degrees up)."""
    a, e = math.radians(giro), math.radians(alto); z = np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)]); x = barro.nrm(np.cross([0, 1, 0], z)); LAMP[0] = lamp or LUZ.get(nome, {}).get('k'); MIRA[0] = None if nome not in LUZ else (nome, de(*LAMP[0]) @ np.stack([x, np.cross(z, x), z]))


def esfera(n):
    if MIRA[0] is None: return _esfera(n)
    nome, k = MIRA[0]; m = n // 2; i = np.arange(m) + .5; c = 1 - (1 - math.cos(math.radians(LUZ[nome]['raio']))) * i / m; s = np.sqrt(1 - c * c); a = math.pi * (1 + 5 ** .5) * i; x = barro.nrm(np.cross(k, (0, 1, .01))); y = np.cross(k, x)
    return np.concatenate([_esfera(n - m), c[:, None] * k + (s * np.cos(a))[:, None] * x + (s * np.sin(a))[:, None] * y]).astype(np.float32)


def luz(nome, D, R):
    if nome not in LUZ: return _luz(nome, D, R)
    q = LUZ[nome]; m = len(D) // 2; u = len(D) - m; y = np.maximum(D[:, 1], 0); L = D @ R.T; w = np.zeros((len(D), 3)); w[:u] = (q['base'][0] + q['base'][1] * y[:u])[:, None] * np.array([.90, 1., 1.14]) * 4 * math.pi / u + barro._disco(L[:u], de(*q['volta']), 18, q['v']); w[u:] = np.array(q['c']) / m; return w, R.T @ de(*LAMP[0]), q['c']


def chao(raio=4.2, de_=1.15, ate=3.5, centro=(0, .10), passo=.05, cor=(.30, .29, .28)):
    """The studio's floor: it has no edge, for it goes into the backdrop before it ends (foge: 0 floor, 1 backdrop)."""
    g = barro.chao(-raio, raio, -raio, raio, passo, cor=cor); d = np.hypot(g['v'][:, 0] - centro[0], g['v'][:, 2] - centro[1]); return dict(g, foge=some(d, de_, ate))
def some(d, a, b): t = np.clip((d - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


# what a wet eye has in it: the lamp's window (half breadth and half height, degrees; how bright) and how much of an open sky over a dark ground
BRILHO = (-37, 34)  # (a portrait's lamp is too far to the side for its window to fall on the globe: a small one nearer the lens, for the eye alone, as every portrait maker has; degrees round and up from the lens)
JANELA = {'picadeiro': (13, 19, 21., 1.), 'sela': (12, 18, 21., 1.), 'atelie': (11, 15, 21., 1.), 'fogo': (9, 9, 17., .10), 'sol': (3.5, 3.5, 60., 1.6)}
_TOM = barro.tom((np.linspace(0, 1, 16384) ** 2) * 6.)  # (barro.tom out of a table)


_LIB = [None]
def lib():
    if _LIB[0] is None:
        a = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lampada.c'); so = os.path.join(tempfile.gettempdir(), 'lampada-%s.so' % hashlib.md5(open(a, 'rb').read()).hexdigest()[:10])
        if not os.path.exists(so): t = '%s.%d' % (so, os.getpid()); subprocess.run(['cc', '-O3', '-ffast-math', '-march=native', '-fopenmp', '-shared', '-fPIC', a, '-o', t, '-lm'], check=True); os.replace(t, so)
        _LIB[0] = ctypes.CDLL(so)
    return _LIB[0]


class Cena(barro.Cena):
    """The studio's scene, with what clay alone has not: hair, along which the light slides (and which the lens never lets grow thinner than it can draw), and eyes that are wet. A model says so by itself: tg, the way each point's strand runs; lg, how far the point stands from its strand's line; a roughness k under a fifth is water."""
    def __init__(s, modelos, dirs=512, *a, **k):
        super().__init__(modelos, dirs, *a, **k); res = k.get('res', a[0] if a else 900); nada = lambda m, q: np.asarray(m[q], float) if m.get(q) is not None else np.zeros((len(m['v']), 3)); m_ = [m if isinstance(m, dict) else dict(np.load(m)) for m in modelos]; s.tg, s.lg = [np.concatenate([nada(m, q) for m in m_]) for q in ('tg', 'lg')]; s.foge = np.concatenate([np.asarray(m['foge'], float) if m.get('foge') is not None else np.zeros(len(m['v'])) for m in m_])
        for a in ('v', 'n', 'c', 'k', 'tg', 'lg', 'foge'): setattr(s, a, np.asarray(getattr(s, a), np.float32))
        s._aquieta(res)
        if MIRA[0] is not None: u = dirs - dirs // 2; s.ao = np.clip(s.O[:, :u].sum(1, dtype=np.int64) / 255. * (4 / u), 0, 1)  # (how open a point is, is asked of the even half alone)

    def _aquieta(s, res, voltas=3):
        """Where the net is finer than the studio's own grain (its lamps see the scene in squares of 2 R / res) each point would take a shade of its own, and the skin would look scaly: there it is shared among neighbours that look the same way. Not on hair."""
        from scipy.sparse import csr_matrix; grao = 2.2 * s.R / res; f = s.f; e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); l = np.linalg.norm(s.v[e[:, 0]] - s.v[e[:, 1]], axis=1); N = len(s.v); g = np.maximum(np.bincount(e[:, 0], minlength=N), 1); miudo = (np.bincount(e[:, 0], l, N) / g < grao) & (np.abs(s.lg).sum(1) == 0) & (s.foge == 0); e = e[miudo[e].all(1)]
        if not len(e): return
        a, b = np.concatenate([e, e[:, ::-1]]).T; q, a = np.unique(a, return_inverse=True); b = np.searchsorted(q, b); p = np.maximum((s.n[q[a]] * s.n[q[b]]).sum(1), 0) ** 6; A = csr_matrix((p, (a, b)), (len(q), len(q)), np.float32); d = np.asarray(A.sum(1)).ravel(); A = A.multiply((1 / (d + 1.5))[:, None]).tocsr(); c = (1.5 / (d + 1.5)).astype(np.float32)[:, None]
        for j in range(0, s.O.shape[1], 64):
            O = s.O[q, j:j + 64].astype(np.float32)
            for _ in range(voltas): O = A @ O + c * O
            s.O[q, j:j + 64] = np.clip(O + .5, 0, 255)

    def foto(s, giro=0., alto=0., nome='atelie', w=420, h=520, alvo=None, campo=None, fov=16., ss=2, olho=None, fundo=None):
        """As barro.Cena.foto, and hair and water besides."""
        F32 = np.float32; nrm = barro.nrm; W, H = w * ss, h * ss; alvo = s.meio if alvo is None else np.asarray(alvo, float); campo = campo or 2 * s.R; a, e = math.radians(giro), math.radians(alto)
        if olho is None: olho = alvo + campo / 2 / math.tan(math.radians(fov) / 2) * np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)])
        olho = np.asarray(olho, float); z = nrm(olho - alvo); x = nrm(np.cross([0, 1, 0], z)); y = np.cross(z, x); R = np.stack([x, y, z]); foc = H / 2 / math.tan(math.radians(fov) / 2)
        def poe(p): q = p - olho; d = -(q @ z); ok = d > .02; d1 = np.where(ok, d, 1.); S = np.stack([W / 2 + (q @ x) / d1 * foc, H / 2 - (q @ y) / d1 * foc, -1 / d1], 1); S[~ok] = -1e6; return S, d1
        S, d1 = poe(s.v); fio = np.flatnonzero(np.abs(s.lg).sum(1) > 0)
        if len(fio): Sa = poe(s.v[fio] - s.lg[fio])[0]; d = S[fio, :2] - Sa[:, :2]; l = np.linalg.norm(d, axis=1); S[fio, :2] += d * np.clip(.62 / np.maximum(l, .02) - 1, 0, 30)[:, None]
        Z = np.full(W * H, 1e30, F32); T = np.full(W * H, -1, np.int32); B = np.zeros((W * H, 2), F32); p_ = barro._p; barro.lib().traca(p_(np.ascontiguousarray(S, F32)), p_(s.f), barro._l(len(s.f)), barro._l(W), barro._l(H), p_(Z), p_(T), p_(B))
        L, k, forca = barro.luz(nome, s.D, R); E = np.zeros_like(s.v)
        for i in range(0, len(E), 20000): E[i:i + 20000] = s.O[i:i + 20000].astype(F32) @ (L / 255.).astype(F32)
        def ve(k_): near = np.argsort(-(s.D @ k_))[:max(3, len(s.D) // 80)]; return np.clip(s.O[:, near].mean(1) / 255. / np.maximum(s.n @ k_, .06), 0, 1)
        vk = ve(k); media = (E * s.ao[:, None]).mean(0); E = E + (1 - s.ao)[:, None] * s.c * (media * .55 + E * .55)
        c0, c1 = [np.array(v, F32) for v in (fundo or barro.FUNDO[nome])]; q = LUZ.get(nome); tras = R.T @ de(*q['volta']) if q else k; vt = ve(tras) if q and s.tg.any() else vk; a, b, brilho, ceu = JANELA.get(nome, JANELA['atelie']); ko = R.T @ de(*BRILHO) if nome in ('picadeiro', 'sela', 'atelie') else k; xo = nrm(np.cross([0, 1, .001], ko))
        p = np.concatenate([olho, k, np.broadcast_to(forca, 3), tras, np.array(q['v']) * 1.5 if q else np.zeros(3), ko, xo, np.cross(ko, xo), [a, b, brilho, ceu, a > 10, q is not None]]).astype(F32); im = np.empty((H, W, 3), np.uint8); q_ = lambda a: p_(np.ascontiguousarray(a, F32))
        lib().pinta(barro._l(W), barro._l(H), p_(T), p_(B), p_(s.f), q_(d1), *[q_(a) for a in (s.v, s.n, s.c, s.k, E, vk, vt, s.ao, s.tg, s.foge, c0, c1, p)], p_(_TOM), p_(im)); im = Image.fromarray(im); return im.resize((w, h), Image.LANCZOS) if ss > 1 else im

barro.esfera, barro.luz, barro.Cena = esfera, luz, Cena
