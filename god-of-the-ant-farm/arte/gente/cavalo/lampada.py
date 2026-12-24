"""lampada: the horse's own studio light. One broad lamp, high and well to the side, so that muscle and bone throw their own small shadow (a lamp before the face makes any hide porcelain).
Half of the directions the studio looks along are spent inside the lamp itself: its shadows come soft and whole, not as a stair of three or four hard ones."""
import math, os, sys
import numpy as np
sys.path[:0] = [os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
import barro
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


class Cena(barro.Cena):
    def __init__(s, modelos, dirs=512, *a, **k):
        super().__init__(modelos, dirs, *a, **k)
        if MIRA[0] is not None: u = dirs - dirs // 2; s.ao = np.clip(s.O[:, :u].sum(1, dtype=np.int64) / 255. * (4 / u), 0, 1)  # (how open a point is, is asked of the even half alone)


barro.esfera, barro.luz, barro.Cena = esfera, luz, Cena
