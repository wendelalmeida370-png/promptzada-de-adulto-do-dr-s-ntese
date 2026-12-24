# egipcio_cacho: what hangs free under the painted vine of the Egyptian feast — two bunches with their leaves (cacho, cacho-2), small models that
# take their colour from the picture of the arbour itself (the set 'parreira', egipcio_corte_plano.py): a grape from a grape, a leaf from a leaf.
#   VENV/bin/python arte/nobre/povos/egipcio_cacho.py            # the two models go over what js/nobre-egipcio-corte-2.js has
# y = 0 is where the stalk leaves the pole; it hangs down 0.36 m.
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(AQUI)); sys.path.insert(0, AQUI)
import numpy as np
from math import pi, sin, cos
from pacote import Pacote

F_ = (1 + 5 ** .5) / 2; ICO = np.array([(-1, F_, 0), (1, F_, 0), (-1, -F_, 0), (1, -F_, 0), (0, -1, F_), (0, 1, F_), (0, -1, -F_), (0, 1, -F_), (F_, 0, -1), (F_, 0, 1), (-F_, 0, -1), (-F_, 0, 1)]); ICO /= np.linalg.norm(ICO[0])
TRI = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
# (in the picture, 1024 a side: the middle and the radius of a leaf seen whole, its tip up; and where the grapes are)
FOLHAS = [(650, 295, 40), (486, 388, 40), (465, 508, 40), (112, 42, 38), (435, 795, 42)]; UVAS = [(225, 130, 34), (795, 140, 30), (612, 655, 34), (660, 945, 30)]
uv = lambda x, y: (x / 1024, 1 - y / 1024)


def junta(L):
    n = 0; V, N, U, F = [], [], [], []
    for v, m, t, f in L: V.append(v); N.append(m); U.append(t); F.append(np.asarray(f) + n); n += len(v)
    return np.vstack(V), np.vstack(N), np.vstack(U), np.vstack(F)


def folha(p, a, tomba, r, q):
    """A vine leaf, five lobes, hanging from p, turned a about the stalk: a fan from its middle, the lobes bent back."""
    ang = np.linspace(0, 2 * pi, 21)[:-1]; raio = np.array([1.0, .80, .60, .86, .92, .62, .58, .72, .60, .38, .16, .38, .60, .72, .58, .62, .92, .86, .60, .80]); x, y = np.sin(ang) * raio, np.cos(ang) * raio; x, y = np.r_[0, x], np.r_[0, y]; z = -.22 * (x ** 2 + y ** 2) + .05 * np.cos(np.r_[0, ang] * 5)
    P = np.stack([x, -y - .35, z], 1) * r; c, s = cos(tomba), sin(tomba); P = np.stack([P[:, 0], P[:, 1] * c - P[:, 2] * s, P[:, 1] * s + P[:, 2] * c], 1); m = np.stack([x * .4, -y * .4, np.ones(21)], 1); m /= np.linalg.norm(m, axis=1)[:, None]; m = np.stack([m[:, 0], m[:, 1] * c - m[:, 2] * s, m[:, 1] * s + m[:, 2] * c], 1)
    ca, sa = cos(a), sin(a); g = lambda A: np.stack([A[:, 0] * ca + A[:, 2] * sa, A[:, 1], -A[:, 0] * sa + A[:, 2] * ca], 1); T = np.array([uv(q[0] + i * q[2] * .92, q[1] - j * q[2] * .92) for i, j in zip(x, y)]); F = [(0, 1 + (k + 1) % 20, 1 + k) for k in range(20)]
    return g(P) + p, g(m), T, F


def cacho(seed, comp, gordo, ombro):
    g = np.random.default_rng(seed); B = []; r = .0215; n = 0
    # grape after grape down the stalk, each where there is room for it
    for _ in range(9000):
        t = g.uniform(0, 1) ** 1.15; R = gordo * (1 - t) ** .62 * (.55 + .45 * min(1, t * 6)) + .004; a = g.uniform(0, 2 * pi); d = R * g.uniform(.82, 1.); p = np.array([d * cos(a) + (ombro if t < .28 else 0) * (1 - t / .28 if t < .28 else 0), -.075 - comp * t, d * sin(a)]); q = r * g.uniform(.86, 1.1)
        if all(np.sum((p - b) ** 2) > (1.52 * r) ** 2 for b, _ in B): B.append((p, q))
        if len(B) >= 62: break
    out = []; lod = []
    for i, (p, q) in enumerate(B):
        c = UVAS[i % 4]; b = g.uniform(-.6, .6, 2) * c[2]; T = np.array([uv(c[0] + b[0] + e[0] * 7, c[1] + b[1] - e[1] * 7) for e in ICO]); eixo = np.array([p[0], 0, p[2]]); eixo = eixo / max(np.linalg.norm(eixo), 1e-6); N = ICO * .85 + eixo * .30; N /= np.linalg.norm(N, axis=1)[:, None]; out.append((ICO * q + p, N, T, TRI))
    # from afar: a dark drop of eight sides
    S = [(0, .3), (.06, .9), (.22, 1.), (.55, .74), (.85, .40), (1., .02)]; V = []; N = []; T = []
    for t, k in S:
        for j in range(8): a = j * pi / 4; V.append((gordo * 1.12 * k * cos(a) + ombro * max(0, .28 - t), -.065 - (comp + .02) * t, gordo * 1.12 * k * sin(a))); N.append((cos(a), .1 - .3 * t, sin(a))); T.append(uv(UVAS[0][0] - 22 + 44 * abs(j / 4 - 1), UVAS[0][1] - 20 + 40 * t))
    N = np.array(N); N /= np.linalg.norm(N, axis=1)[:, None]; F = [f for i in range(5) for j in range(8) for f in ((i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) * 8 + j), (i * 8 + (j + 1) % 8, (i + 1) * 8 + (j + 1) % 8, (i + 1) * 8 + j))]; lod.append((np.array(V), N, np.array(T), F))
    fo = [folha(np.array([.028 * sin(a), -.018 - .012 * k, .028 * cos(a)]), a, -t, s, FOLHAS[(k + seed) % 5]) for k, (a, t, s) in enumerate(((.4, .95, .105), (2.4, 1.15, .092), (4.4, .80, .085), (5.5, 1.35, .070)))]
    # the stalk, three-sided
    y = (.03, -.09); V = [(.005 * cos(a), h, .005 * sin(a)) for h in y for a in (0, 2.1, 4.2)]; N = [(cos(a), 0, sin(a)) for h in y for a in (0, 2.1, 4.2)]; T = [uv(300 + i % 3 * 3, 254 + 5 * (i > 2)) for i in range(6)]; talo = (np.array(V), np.array(N), np.array(T), [f for j in range(3) for f in ((j, (j + 1) % 3, 3 + j), ((j + 1) % 3, 3 + (j + 1) % 3, 3 + j))])
    def vira(m):  # (every face looks the way its normals do)
        V, N, U, F = m; F = np.array(F); c = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); k = (c * N[F].sum(1)).sum(1) < 0; F[k] = F[k][:, ::-1]; return V, N, U, F
    print('  %d bagos' % len(B)); return vira(junta(out + fo + [talo])), vira(junta(lod + fo[:3]))


if __name__ == '__main__':
    P = Pacote('egipcio', 'corte'); P.modelo('cacho', 'parreira', cacho(3, .27, .064, .02), duplo=True); P.modelo('cacho-2', 'parreira', cacho(8, .22, .075, -.035), duplo=True)
    for n, m in P.d['modelos'].items(): print(n, m['box'], [L['nt'] for L in m['lod']], '%.0f KB' % (sum(len(L[k]) for L in m['lod'] for k in 'pnti') / 1024))
    P.troca('-2')
