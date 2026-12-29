# avesso: the game draws only the faces turned to the eye; ver.py draws both sides, and so hides what the game will show — a strip sewn the other way, a board with
# no top, a cloth whose two sheets look inwards. Each model is seen from all round, both its levels: avesso — what part of it shows the wrong side of a face before any
# right one; furo — what part has no right one within two centimetres behind it: one sees through. (An inner wall that comes a hair out of the outer one is avesso
# and no furo: the game shows the outer one. A line of the list says from where to look: turn and height, degrees.)
#   python arte/nobre/avesso.py classico [model …] [limite=.3] [frente]      the models over the limit (per cent, avesso), worst first; with a limit, one over it
#   ends in 1; frente: only from the front half (±60°), which is all that a thing set against a wall ever shows
import math, os, sys
import numpy as np
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import pacote, ver


def mede(V, F, alturas=(4, 20, 45), voltas=12, n=440, frente=False):
    V = np.asarray(V, float); F = np.asarray(F).reshape(-1, 3); r = [(0, 0, 0), (0, 0, 0)]
    for e in alturas:
        for k in range(voltas):
            if frente and math.cos(2 * math.pi * k / voltas) < .49: continue
            g, h = 2 * math.pi * k / voltas, math.radians(e); z = np.array([math.sin(g) * math.cos(h), math.sin(h), math.cos(g) * math.cos(h)]); x = np.array([math.cos(g), 0, -math.sin(g)]); P = V @ np.stack([x, np.cross(z, x), z], 1)
            lo, hi = P[:, :2].min(0), P[:, :2].max(0); S = np.concatenate([(P[:, :2] - (lo + hi) / 2) * (n - 4) / max(hi - lo) + n / 2, -P[:, 2:]], 1); A = S[F]; q = (A[:, 1, 0] - A[:, 0, 0]) * (A[:, 2, 1] - A[:, 0, 1]) - (A[:, 2, 0] - A[:, 0, 0]) * (A[:, 1, 1] - A[:, 0, 1])
            a, b = (ver.raster(S, F[m], n, n, False)[3] for m in (q > 0, q < 0)); tudo = max(1, (np.minimum(a, b) < 1e298).sum())
            for i, d in enumerate((.0015, .02)): r[i] = max(r[i], (100 * (b < a - d).sum() / tudo, k * 360 // voltas, e))
    return r


if __name__ == '__main__':
    lim = [float(a[7:]) for a in sys.argv[2:] if a.startswith('limite=')]; fr = 'frente' in sys.argv[2:]; so = [a for a in sys.argv[2:] if '=' not in a and a != 'frente']; d = pacote.le(sys.argv[1]); L = []
    for nome, m in d['modelos'].items():
        if m.get('duplo') or (so and nome not in so): continue
        for l in range(len(m['lod'])): V, _, _, F = pacote.forma(m, l); a, f = mede(V, F, frente=fr); L.append((a[0], nome, l, a, f))
    L.sort(key=lambda q: -q[0])
    for a, nome, l, A, B in L:
        if so or a > (lim or [.3])[0]: print('%-24s %s  avesso %6.2f%% (de %d°, %d° de alto)   furo %6.2f%% (de %d°, %d°)' % (nome, ('perto', 'longe')[l > 0], *A, *B))
    ruins = sum(q[0] > (lim or [.3])[0] for q in L); print('%s: %d formas vistas %s, %d acima de %s%%' % (sys.argv[1], len(L), 'de frente' if fr else 'a toda a volta', ruins, (lim or [.3])[0])); sys.exit(1 if lim and ruins else 0)
