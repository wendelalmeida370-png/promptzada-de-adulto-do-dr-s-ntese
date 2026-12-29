# olhar: a quick, honest look at the furniture and the things of the insides, without Blender's own renderer (the wave B, the front B5) — a model
# as moveis.py or deco.py builds it, its light and its soot baked, each part in its people's colour and a plain picture of its stuff (the wood's
# grain, the clay's unevenness, the weave), drawn by the noble bench's page of C (arte/nobre/ver.py): a second a view, on a busy machine too.
#   VENV/bin/python arte/blender/olhar.py SAIDA.png peça:povo[:rico] [peça:povo ...]     a tile or two a model, its triangles written under it
#   … deco:coisa a thing of the decoration (deco.py), in its own points' colours
#   … --noite the fire's light instead of the window's; --longe the middle level; --vistas 28,14;-140,30 (turn, height); --lado 360
import os, sys, math
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(os.path.dirname(AQUI), 'nobre')]
import ver
from PIL import Image, ImageDraw

N = 128
def _ruido(s, fx, fy, k=4):
    r = np.random.default_rng(s); x, y = np.meshgrid(np.arange(N) / N, np.arange(N) / N); o = np.zeros((N, N))
    for i in range(k):
        for _ in range(3): o += np.sin(2 * math.pi * (r.integers(-fx, fx + 1) * 2 ** i * x + r.integers(1, fy + 1) * 2 ** i * y) + r.uniform(0, 6.28)) / 1.7 ** i
    return o / 5
def _n(h, k): gx, gy = np.roll(h, -1, 1) - np.roll(h, 1, 1), np.roll(h, -1, 0) - np.roll(h, 1, 0); n = np.stack([-gx * k, gy * k, np.ones_like(h)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True)
_T = {}
def textura(part, cor):
    k = (part, tuple(cor))
    if k in _T: return _T[k]
    x, y = np.meshgrid(np.arange(N) / N, np.arange(N) / N); c = np.array(cor, float) / 255; rug = {'ferro': .45, 'bronze': .4, 'liquido': .2}.get(part, .85); met = 1.0 if part in ('ferro', 'bronze') else 0.0
    if part in ('madeira', 'madeira2', 'pintura'): h = _ruido(3, 7, 1) + .35 * np.sin(2 * math.pi * 26 * x + 2 * np.sin(2 * math.pi * y)); v = 1 + .13 * h; n = _n(h, .35)
    elif part in ('palha',): h = np.sin(2 * math.pi * 16 * x) * np.sign(np.sin(2 * math.pi * 16 * y)); v = 1 + .13 * h; n = _n(h, .5)
    elif part in ('pano', 'pano2'): h = np.sin(2 * math.pi * 48 * x) * .5 + np.sin(2 * math.pi * 48 * y) * .5; v = 1 + .06 * h + .05 * _ruido(5, 2, 2); n = _n(h, .3)
    else: h = _ruido(7, 3, 3, 5); v = 1 + .10 * h; n = _n(h, .7)
    a = np.clip(c[None, None] * v[..., None], 0, 1).astype('f4'); o = np.stack([np.ones((N, N)), np.full((N, N), rug), np.full((N, N), met)], -1).astype('f4'); _T[k] = (a, (n * .5 + .5).astype('f4'), o); return _T[k]

def cenas(M, cor, em=(0, 0, 0), niveis=9):
    """a model as ver.py's scenes: each part split by how much light it gives itself (the page of C has no colour a point)"""
    out = []
    for nome, q in M.parts.items():
        if not q.T: continue
        F = np.array(q.T); C = np.array(q.C); k = np.clip(np.rint(C[F].mean(1) * niveis), 1, niveis).astype(int); V = np.array(q.P) + np.array(em); Nn = np.array(q.N); UV = np.array(q.UV); a, n, o = textura(nome, cor(nome))
        for v in np.unique(k): out.append(((V, Nn, UV, F[k == v]), (np.clip(a * ((v / niveis) ** (1 / 2.2) if nome != 'brasa' else 1.25), 0, 1), n, o)))
    return out

# (what a people says of a part: the blade's stuff, the wool's vat, its ware — a plain one here, only to see the shape by)
DECO_COR = {'metal': (112, 108, 104), 'tinto': (178, 160, 128), 'louca': (178, 98, 58), 'moeda': (150, 120, 70), 'papel': (206, 186, 142), 'madeira': (128, 88, 54), 'madeira2': (92, 62, 40), 'corda': (160, 126, 76), 'pano': (206, 192, 164), 'pano2': (150, 84, 60)}
def cenas_cor(M, passo=14.0):
    """a thing of deco.py as ver.py's scenes: each part split by the colour of its own points, its baked light in it"""
    out = []
    for nome, q in M.parts.items():
        if not q.T: continue
        F = np.array(q.T); K = list(q.__dict__.get('K') or []); K += [None] * (len(q.P) - len(K)); C = np.array([(255.0,) * 3 if k is None else k[:3] for k in K], float) * np.clip(np.array(q.C, float), 0, 1)[:, None] ** (1 / 2.2)
        base = np.array(DECO_COR.get(nome, (255, 255, 255)), float) / 255; c = np.rint(C[F].mean(1) / passo) * passo * base; V = np.array(q.P); Nn = np.array(q.N); UV = np.array(q.UV); u, inv = np.unique(c, axis=0, return_inverse=True); inv = inv.ravel()
        for i, cc in enumerate(u): out.append(((V, Nn, UV, F[inv == i]), textura('ferro' if nome in ('metal', 'moeda') else nome, tuple(cc))))
    return out

def chao(R): V = np.array([[-R, -0.001, -R], [R, -0.001, -R], [R, -0.001, R], [-R, -0.001, R]], float); return ((V, np.tile([0., 1, 0], (4, 1)), V[:, [0, 2]], np.array([[0, 2, 1], [0, 3, 2]])), textura('reboco', (128, 106, 82)))

def folha(saida, L, vistas, lado, noite, colunas=4, com_chao=False):
    """L: [(name, cenas)] — a sheet of tiles"""
    T = []
    for nome, c in L: tmp = saida + '.tmp.png'; ver.folha(tmp, c, vistas=vistas, lado=lado, noite=noite, colunas=len(vistas), luz=1.15, legenda=nome); T.append(Image.open(tmp).convert('RGB').copy()); os.remove(tmp)
    porlin = max(1, colunas // len(vistas)); W = max(t.width for t in T); linhas = [T[i:i + porlin] for i in range(0, len(T), porlin)]; H = [max(t.height for t in l) for l in linhas]; im = Image.new('RGB', (W * porlin, sum(H)), (20, 18, 16)); y = 0
    for l, h in zip(linhas, H): [im.paste(t, (i * W, y)) for i, t in enumerate(l)]; y += h
    im.save(saida, quality=92); print(saida, im.size)

if __name__ == '__main__':
    A = sys.argv[1:]; noite = '--noite' in A; longe = '--longe' in A; lado = int(A[A.index('--lado') + 1]) if '--lado' in A else 330; vs = A[A.index('--vistas') + 1] if '--vistas' in A else '30,16;-34,34'; col = int(A[A.index('--colunas') + 1]) if '--colunas' in A else 4
    vistas = tuple((float(a), float(b), 1.0) for a, b in (v.split(',') for v in vs.split(';'))); tira = {A.index(k) + 1 for k in ('--lado', '--vistas', '--colunas') if k in A}; P = [a for i, a in enumerate(A) if not a.startswith('--') and i not in tira]
    import moveis as MV, moveis_tabela as TB
    esp = TB.specs(); al = TB.alias(); L = []
    for w in P[1:]:
        if w.startswith('deco:'):
            import deco as DC
            for r in DC.TABLE:
                if r[0] == w[5:]: s = DC.spec(r); M = DC.build(s, 1 if longe else 0); L.append((f"{r[0]} {s['w']}x{s['d']}x{s['h']}  {M.ntri} tri", cenas_cor(M)))
            continue
        k, _, c = w.partition(':'); c, _, var = c.partition(':'); povos = [c] if c and c != 'todos' else TB.CIVS if c == 'todos' else [s['civ'] for s in esp if s['kind'] == k and not s['var']]
        for p in dict.fromkeys(povos):
            tag = p + ('~' + var if var else ''); own = al.get(k, {}).get(tag, tag); oc, _, ov = own.partition('~'); sel = [s for s in esp if s['kind'] == k and s['civ'] == oc and s['var'] == ov]
            if not sel: print('sem', w, own); continue
            for s in sel[:1] if '--um' in A else sel:
                M = MV.build(s, 1 if longe else 0); cor = lambda n, p=p: MV.CIV_COR.get(p, {}).get(n) or {'ferro': (70, 66, 62), 'bronze': (150, 108, 56), 'pano': (206, 192, 164), 'pano2': (150, 84, 60), 'couro': (118, 80, 50), 'palha': (196, 170, 110), 'liquido': (64, 30, 24), 'brasa': (236, 104, 40)}.get(n, (160, 140, 110))
                L.append((f"{k} {p}{'~' + var if var else ''} {s['w']}x{s['d']}x{s['h']}  {M.ntri} tri, {len([1 for q in M.parts.values() if q.T])} partes", cenas(M, cor)))
    folha(P[0], L, vistas, lado, noite, col)
