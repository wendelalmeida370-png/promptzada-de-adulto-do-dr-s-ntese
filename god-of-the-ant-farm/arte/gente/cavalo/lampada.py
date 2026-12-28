"""lampada: the horse's own studio light. One broad lamp, high and well to the side, so that muscle and bone throw their own small shadow (a lamp before the face makes any hide porcelain).
Half of the directions the studio looks along are spent inside the lamp itself: its shadows come soft and whole, not as a stair of three or four hard ones."""
import math, os, sys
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


# what a wet eye has in it: the lamp's window (half breadth and half height, degrees; how bright) and how much of an open sky over a dark ground
JANELA = {'picadeiro': (13, 19, 21., 1.), 'sela': (12, 18, 21., 1.), 'atelie': (11, 15, 21., 1.), 'fogo': (9, 9, 17., .10), 'sol': (3.5, 3.5, 60., 1.6)}
def _em_volta(nome, r, k, forca):
    """The light that comes along each r: the window, the sky that is paler toward the horizon, the ground."""
    a, b, brilho, ceu = JANELA.get(nome, JANELA['atelie']); x = barro.nrm(np.cross([0, 1, .001], k)); y = np.cross(k, x); g = lambda e: np.degrees(np.arctan2(r @ e, r @ k)); u, v = g(x), g(y); s = lambda d, m, f=1.6: np.clip((m - np.abs(d)) / f + .5, 0, 1); w = s(u, a) * s(v, b) * (1 - .82 * np.maximum(s(u, .9, 1.), s(v - 2, .8, 1.)) * (a > 10)) * ((r @ k) > 0); h = np.clip(r[:, 1] / .10 + .5, 0, 1); z = np.clip(r[:, 1], 0, 1)[:, None] ** .6
    return (w * brilho)[:, None] * np.asarray(forca) / 2. + ceu * (h[:, None] * (np.array([1.45, 1.55, 1.70]) * (1 - z) + np.array([.70, .95, 1.35]) * z) + (1 - h)[:, None] * np.array([.17, .135, .105]))


class Cena(barro.Cena):
    """The studio's scene, with what clay alone has not: hair, along which the light slides (and which the lens never lets grow thinner than it can draw), and eyes that are wet. A model says so by itself: tg, the way each point's strand runs; lg, how far the point stands from its strand's line; a roughness k under a fifth is water."""
    def __init__(s, modelos, dirs=512, *a, **k):
        super().__init__(modelos, dirs, *a, **k); nada = lambda m, q: np.asarray(m[q], float) if m.get(q) is not None else np.zeros((len(m['v']), 3)); m_ = [m if isinstance(m, dict) else dict(np.load(m)) for m in modelos]; s.tg, s.lg = [np.concatenate([nada(m, q) for m in m_]) for q in ('tg', 'lg')]
        if MIRA[0] is not None: u = dirs - dirs // 2; s.ao = np.clip(s.O[:, :u].sum(1, dtype=np.int64) / 255. * (4 / u), 0, 1)  # (how open a point is, is asked of the even half alone)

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
        c0, c1 = [np.array(v) for v in (fundo or barro.FUNDO[nome])]; img = ((c0 + (c1 - c0) * np.linspace(0, 1, H)[:, None, None]) * np.ones((H, W, 1))).reshape(-1, 3); g = np.flatnonzero(T >= 0); t = s.f[T[g]]; b = np.stack([1 - B[g, 0] - B[g, 1], B[g, 0], B[g, 1]], 1) / d1[t]; b /= b.sum(1, keepdims=True); mix = lambda A, q=slice(None): np.einsum('nk,nk...->n...', b[q], A[t[q]])
        n = nrm(mix(s.n)); P = mix(s.v); v = nrm(olho - P); n = np.where(((n * v).sum(1) < 0)[:, None], nrm(n - v * (n * v).sum(1, keepdims=True) * 1.001), n); hh = nrm(v + k); nh = np.clip((n * hh).sum(1), 0, 1); rug = mix(s.k); r2 = np.clip(rug, .2, 1) ** 4; g_ = r2 / (math.pi * (nh * nh * (r2 - 1) + 1) ** 2); fr = .04 + .96 * (1 - np.clip((v * hh).sum(1), 0, 1)) ** 5
        cor = mix(s.c); luzes = (np.clip(n @ k, 0, 1) * mix(vk) * g_ * fr * .25)[:, None] * np.asarray(forca); pelo = np.flatnonzero((np.abs(s.tg[t[:, 0]]).sum(1) > 0) & (rug > .3)); agua = np.flatnonzero(rug < .2)
        if len(pelo):  # (two lights run along a strand: one white, off its skin, a little toward the root; one broad and of the hair's own colour, that has gone through it. From the lamp, and from the one behind)
            tg = nrm(mix(s.tg, pelo)); luzes[pelo] = 0; q = LUZ.get(nome)
            for k_, f_, vi in [(k, np.asarray(forca), vk)] + ([(R.T @ de(*q['volta']), np.array(q['v']) * 1.5, ve(R.T @ de(*q['volta'])))] if q else []):
                h_ = nrm(v[pelo] + k_); onda = lambda d, e: np.clip(1 - (nrm(tg + n[pelo] * d) * h_).sum(1) ** 2, 0, 1) ** (e / 2); luzes[pelo] += (mix(vi, pelo) * np.clip((n[pelo] @ k_) * .8 + .35, 0, 1))[:, None] * f_ * (.040 * onda(-.10, 90)[:, None] + .24 * cor[pelo] * onda(.14, 14)[:, None])
        img[g] = mix(E) * cor + luzes
        if len(agua): na, va = n[agua], v[agua]; c_ = np.clip((na * va).sum(1), 0, 1); r = 2 * c_[:, None] * na - va; img[g[agua]] += (.030 + .970 * (1 - c_) ** 5)[:, None] * _em_volta(nome, r, k, forca) * np.clip(mix(s.ao, agua) * 1.9 - .10, 0, 1)[:, None]
        im = barro.tom(img.reshape(H, W, 3)); return Image.fromarray(im).resize((w, h), Image.LANCZOS) if ss > 1 else Image.fromarray(im)


barro.esfera, barro.luz, barro.Cena = esfera, luz, Cena
