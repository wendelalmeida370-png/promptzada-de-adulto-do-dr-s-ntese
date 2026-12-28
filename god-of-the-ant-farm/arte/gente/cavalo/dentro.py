"""Two questions to a skin in movement. Does the tail go through the horse? The hair's points of the page model, posed, against the skin nearest them: the share that lies deeper than 4 mm and the deepest (mm), hour by hour.
Is the skin turned in upon itself, and does one see it? The triangles that look the other way than the bones that carry them; how much of the hide they are; and, from forty places all round the horse, how much of the hide one sees is their wrong side (what lies shut in a fold of the flank nobody sees: that is a fold).
venv/bin/python dentro.py cavalo-pagina.npz [so=rabo|viradas]"""
import ctypes, os, sys, tempfile
import numpy as np
VISTO = 250  # (a fine line, one thickness of the lens's grain, as long as a hand)
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.dirname(AQUI)]
import barro, lampada, pele as P
from scipy.spatial import cKDTree


def rabo(m, q, i):
    """(per cent of the tail's points inside, the deepest of them in mm)"""
    p = m['partes'][0]; f = np.arange(m['partes'].sum(), len(m['v'])); c = [P.IDX['cauda%d' % k] for k in range(1, 7)]; T = f[(np.where(np.isin(m['i'][f], c), m['w'][f], 0).sum(1) > .9) & (m['v'][f][:, 1] < 1.27)]  # (below the dock: the root of the hair stands in the skin)
    r = P.veste(m, q['R'][i], q['t'][i], q['ajuste'][i]); V = r['v']; d, j = cKDTree(V[:p]).query(V[T], 4); s = np.einsum('nkj,nkj->nk', V[T][:, None] - V[j], r['n'][j]); fundo = np.where((s < 0).all(1) & (d[:, 0] < .09), -s.max(1), 0); return round(100 * (fundo > .004).mean()), round(1000 * fundo.max())


def viradas(m, q, i, lado=1600):
    """(how many triangles of the skin are turned over, their share of the hide in millionths, how much of the hide seen from the worst of forty places is their wrong side: millionths)"""
    p = m['partes'][0]; F = np.ascontiguousarray(m['f'], np.int32); f = F[(F < p).all(1)]; V = P.veste(m, q['R'][i], q['t'][i], q['ajuste'][i])['v']; B = P.mistura(m['_W'], q['R'][i], q['t'][i])[:, :9].reshape(-1, 3, 3)[f].mean(1); g = lambda x: np.cross(x[f[:, 1]] - x[f[:, 0]], x[f[:, 2]] - x[f[:, 0]]); a = g(m['v'].astype(float)); b = g(V); v = (b * np.einsum('nij,nj->ni', B, a)).sum(1) < 0; A = np.linalg.norm(a, axis=1)
    if not v.any(): return 0, 0., 0.
    D = barro.esfera(40).astype(np.float32); b2 = np.linalg.norm(b, axis=1); n = b / (b2[:, None] + 1e-20); c = V[f].mean(1); meio = (V.min(0) + V.max(0)) / 2; X = np.concatenate([V, c, c[v]]) - meio; R = 1.01 * np.linalg.norm(X, axis=1).max(); O = np.empty((len(X), len(D)), np.uint8); k = len(V); u = lambda x, t=np.float32: np.ascontiguousarray(x, t); d = [u(X), u(np.concatenate([np.zeros_like(V), n, -n[v]])), D]
    lampada.lib().olha(*[ctypes.c_void_p(x.ctypes.data) if isinstance(x, np.ndarray) else x for x in (d[0], d[1], ctypes.c_long(len(X)), F, ctypes.c_long(len(F)), d[2], ctypes.c_long(len(D)), ctypes.c_long(lado), ctypes.c_float(R), ctypes.c_float(2.2 * R / lado), O)]); certo = (O[k:k + len(f)] * b2[:, None]).sum(0); return int(v.sum()), 1e6 * A[v].sum() / A.sum(), 1e6 * float(((O[k + len(f):] * b2[v][:, None]).sum(0) / certo).max())


if __name__ == '__main__':
    m = P.abre(sys.argv[1]); t = os.path.join(tempfile.mkdtemp(), 'q.f32'); mau = 0; so = [a[3:] for a in sys.argv[2:] if a.startswith('so=')]
    for nome, v, n in (('walk', 1.7, 24), ('trot', 3.6, 24), ('gallop', 11, 24), ('standing', 0, 60)):
        if v: S = P.quadros(t, v=v, n=2, fps=1)['passada']; q = P.quadros(t, v=v, n=n, fps=n * v / S); I = range(n)
        else: q = P.quadros(t, v=0, n=740 + n, fps=12); I = range(740, 740 + n)  # (the strokes of the 62nd second)
        if so != ['rabo'] and v: o = [viradas(m, q, i) for i in I[::2]]; a, b, c = np.max(o, 0); mau += c > VISTO; print('%-9s' % nome, 'turned in, at most: %d triangles of the skin, %.0f millionths of the hide; seen, %.0f millionths of what one sees' % (a, b, c), flush=True)
        if so == ['viradas']: continue
        o = [rabo(m, q, i) for i in I]; mau += max(a for a, _ in o) > 1; print('%-9s' % nome, 'inside, at most: %d %% of the tail, %d mm deep' % (max(a for a, _ in o), max(b for _, b in o)))
    print('FAILS' if mau else 'passes'); sys.exit(1 if mau else 0)
