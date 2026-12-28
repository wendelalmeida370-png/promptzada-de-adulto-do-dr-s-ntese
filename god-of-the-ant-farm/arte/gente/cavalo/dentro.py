"""Two questions to a skin in movement. Does the tail go through the horse? The hair's points of the page model, posed, against the skin nearest them: the share that lies deeper than 4 mm and the deepest (mm), hour by hour.
Is the skin turned in upon itself? The triangles that look the other way than the bones that carry them, and how much of the hide they are.
venv/bin/python dentro.py cavalo-pagina.npz [so=rabo|viradas]"""
import os, sys, tempfile
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.dirname(AQUI)]
import pele as P
from scipy.spatial import cKDTree


def rabo(m, q, i):
    """(per cent of the tail's points inside, the deepest of them in mm)"""
    p = m['partes'][0]; f = np.arange(m['partes'].sum(), len(m['v'])); c = [P.IDX['cauda%d' % k] for k in range(1, 7)]; T = f[(np.where(np.isin(m['i'][f], c), m['w'][f], 0).sum(1) > .9) & (m['v'][f][:, 1] < 1.27)]  # (below the dock: the root of the hair stands in the skin)
    r = P.veste(m, q['R'][i], q['t'][i], q['ajuste'][i]); V = r['v']; d, j = cKDTree(V[:p]).query(V[T], 4); s = np.einsum('nkj,nkj->nk', V[T][:, None] - V[j], r['n'][j]); fundo = np.where((s < 0).all(1) & (d[:, 0] < .09), -s.max(1), 0); return round(100 * (fundo > .004).mean()), round(1000 * fundo.max())


def viradas(m, q, i):
    """(how many triangles of the skin are turned over, their share of the hide in millionths)"""
    p = m['partes'][0]; f = m['f'][(m['f'] < p).all(1)]; V = P.veste(m, q['R'][i], q['t'][i], q['ajuste'][i])['v']; B = P.mistura(m['_W'], q['R'][i], q['t'][i])[:, :9].reshape(-1, 3, 3)[f].mean(1); g = lambda x: np.cross(x[f[:, 1]] - x[f[:, 0]], x[f[:, 2]] - x[f[:, 0]]); a = g(m['v'].astype(float)); v = (g(V) * np.einsum('nij,nj->ni', B, a)).sum(1) < 0; A = np.linalg.norm(a, axis=1); return int(v.sum()), 1e6 * A[v].sum() / A.sum()


if __name__ == '__main__':
    m = P.abre(sys.argv[1]); t = os.path.join(tempfile.mkdtemp(), 'q.f32'); mau = 0; so = [a[3:] for a in sys.argv[2:] if a.startswith('so=')]
    for nome, v, n in (('walk', 1.7, 24), ('trot', 3.6, 24), ('gallop', 11, 24), ('standing', 0, 60)):
        if v: S = P.quadros(t, v=v, n=2, fps=1)['passada']; q = P.quadros(t, v=v, n=n, fps=n * v / S); I = range(n)
        else: q = P.quadros(t, v=0, n=740 + n, fps=12); I = range(740, 740 + n)  # (the strokes of the 62nd second)
        if so != ['rabo'] and v: o = [viradas(m, q, i) for i in I[::2]]; mau += max(b for _, b in o) > 3000; print('%-9s' % nome, 'turned in, at most: %d triangles of the skin, %.0f millionths of the hide' % (max(a for a, _ in o), max(b for _, b in o)), flush=True)
        if so == ['viradas']: continue
        o = [rabo(m, q, i) for i in I]; mau += max(a for a, _ in o) > 1; print('%-9s' % nome, 'inside, at most: %d %% of the tail, %d mm deep' % (max(a for a, _ in o), max(b for _, b in o)))
    sys.exit(mau > 0)
