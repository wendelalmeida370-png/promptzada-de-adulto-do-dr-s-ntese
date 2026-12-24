# nordico_remenda: pieces of the Norse packs made again where they lie, without their benches' drafts (Pacote.troca keeps all the rest byte for
# byte; D-1251). What each does is what the generator now does too — nordico_b.py, nordico_fora.py, nordico_festa.py —, on what is in the file:
#   VENV/bin/python arte/nobre/povos/nordico_remenda.py escudos     the shields' faces (nordico_talha.escudo) in the hall's picture and in the front's
#   VENV/bin/python arte/nobre/povos/nordico_remenda.py trama       the household's cloth, from nordico_corte_plano.py's draft
#   VENV/bin/python arte/nobre/povos/nordico_remenda.py fogo        the cauldron, its chain, the pail, the horns' rack, from nordico_festa.py's draft
#   VENV/bin/python arte/nobre/povos/nordico_remenda.py portas      the leaves of the ruler's bed folded back along its two sides
import os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (AQUI, os.path.dirname(AQUI)) if p not in sys.path]
import nordico_talha as nt, pacote as pk, tinta as t
from PIL import Image
from scipy import ndimage as nd
passo = nt.passo
le8 = lambda a: np.where(a < .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
sr8 = lambda a: np.where(a < .0031308, a * 12.92, 1.055 * np.clip(a, 0, 1) ** (1 / 2.4) - .055)


def lugares(L, W, H, vale):
    """Where each point of a picture lies on a shape's face (x, y [m]) and whether it does: its triangles that face us, one by one."""
    V, N, uv, F = L; X = np.full((H, W, 2), 9., np.float32)
    for q in F:
        if N[q][:, 2].mean() < vale: continue
        P = uv[q] * [W, -H] + [0, H]; a, b = np.floor(P.min(0)).astype(int), np.ceil(P.max(0)).astype(int); a, b = np.maximum(a, 0), np.minimum(b, [W - 1, H - 1]); gx, gy = np.meshgrid(np.arange(a[0], b[0] + 1) + .5, np.arange(a[1], b[1] + 1) + .5)
        d = (P[1, 1] - P[2, 1]) * (P[0, 0] - P[2, 0]) + (P[2, 0] - P[1, 0]) * (P[0, 1] - P[2, 1])
        if abs(d) < 1e-9: continue
        u = ((P[1, 1] - P[2, 1]) * (gx - P[2, 0]) + (P[2, 0] - P[1, 0]) * (gy - P[2, 1])) / d; v = ((P[2, 1] - P[0, 1]) * (gx - P[2, 0]) + (P[0, 0] - P[2, 0]) * (gy - P[2, 1])) / d; w = 1 - u - v; m = (u > -.02) & (v > -.02) & (w > -.02)
        p = u[..., None] * V[q[0], :2] + v[..., None] * V[q[1], :2] + w[..., None] * V[q[2], :2]; Q = X[a[1]:b[1] + 1, a[0]:b[0] + 1]; Q[m] = p[m]
    return X


def repinta(arq, tex, nome, R, vale, sup=3):
    """The faces of the four shields in one picture: the drawing taken at sup x sup places of each point; the shade of the years, the seams and the light edges from the relief that stays."""
    d = pk._json(os.path.join(pk.JS, arq)); x = d['tex'][tex]; a, n, o = (pk.figura(x[c]) for c in 'ano'); H, W = a.shape[:2]; c = le8(a / 255.); nz = n[..., 2] / 127.5 - 1; met = o[..., 2] > 127
    for k in range(4):
        L = pk.forma(d['modelos'][nome % (k + 1)]); X = lugares(L, W, H, vale); r = np.hypot(X[..., 0], X[..., 1]); m = (r < R - .030) & (r > .118) & ~met; ys, xs = np.nonzero(m); print(nome % (k + 1), len(ys), 'pontos')
        gx = np.gradient(X, axis=1)[ys, xs]; gy = np.gradient(X, axis=0)[ys, xs]; big = (np.abs(gx).max(1) > .01) | (np.abs(gy).max(1) > .01); gx[big] = gy[big] = 0; px = np.median(np.hypot(*gx[~big].T)); s = 0
        for i in range(sup):
            for j in range(sup): p = X[ys, xs] + gx * ((i + .5) / sup - .5) + gy * ((j + .5) / sup - .5); s = s + nt.escudo(k, p[:, 0], p[:, 1], px / sup * .8, R)
        P3 = np.c_[X[ys, xs], np.full(len(ys), k * .7)].astype(np.float32); g = t.ruido(P3, .05, 21, 3); v = t.ruido(P3 * [14, 1.2, 1], .06, 24, 3); q = nd.gaussian_filter(nz, 1.2)[ys, xs]; junta = passo(.985, .90, nz[ys, xs]); gasto = np.clip(passo(.62, .80, v) * .45 + passo(.004, .03, nz[ys, xs] - q) * .3, 0, .7)[:, None]
        cor = s / sup ** 2 * (.58 + .46 * g[:, None]) * (1 - .18 * junta[:, None]); mad = t.lin('#6b4526') * (.7 + .5 * g[:, None]); f_ = passo(R - .030, R - .036, r[ys, xs])[:, None] * passo(.118, .124, r[ys, xs])[:, None]; c[ys, xs] = c[ys, xs] * (1 - f_) + (cor * (1 - gasto) + mad * gasto) * f_
    return d, np.round(np.clip(sr8(c), 0, 1) * 255).astype(np.uint8)


def poe(arq, tex, a, q):
    """The colour alone changed in its set, in the file."""
    import json, re
    f = os.path.join(pk.JS, arq); s = open(f, encoding='utf-8').read(); d = pk._json(f); velho = d['tex'][tex]['a']; novo = pk._uri(Image.fromarray(a), 'webp', q); assert s.count(velho) == 1; open(f, 'w', encoding='utf-8').write(s.replace(velho, novo)); print('%s %s: %d → %d KB' % (arq, tex, len(velho) // 1024, len(novo) // 1024))


def escudos():
    d, a = repinta('nobre-nordico-4.js', 'paredes-4', 'escudo-%d', .45, .3); poe('nobre-nordico-4.js', 'paredes-4', a, 62)
    d, a = repinta('nobre-nordico-3.js', 'fora', 'escudo-fora-%d', .43, .3); poe('nobre-nordico-3.js', 'fora', a, 78)


def portas():
    """The leaves of the ruler's bed on their hinges: each loose part that lies wholly in a leaf's place turned with it, in both levels."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    m = pk._json(os.path.join(pk.JS, 'nobre-nordico-corte.js'))['modelos']['cama-fechada']; L = []; c, s = np.cos(np.radians(82)), np.sin(np.radians(82))
    for k in range(len(m['lod'])):
        V, N, uv, F = pk.forma(m, k); V = V.copy(); _, g = np.unique(V.round(4), axis=0, return_inverse=True); g = g.ravel(); e = np.r_[g[F][:, :2], g[F][:, 1:]]; n = g.max() + 1; _, l = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), False); l = l[g]; conta = 0
        for i in np.unique(l):
            q = np.nonzero(l == i)[0]; a, b = V[q].min(0), V[q].max(0)
            if not (a[2] > .87 and a[1] > .45 and b[1] < 1.45 and b[0] - a[0] < .42 and b[1] - a[1] > .9): continue
            sx = 1 if a[0] + b[0] < 0 else -1; x, z = V[q, 0] * sx + .655, V[q, 2] - .900; V[q, 0], V[q, 2] = sx * (-.628 + x * c + z * s), .872 - x * s + z * c; x, z = N[q, 0] * sx, N[q, 2].copy(); N[q, 0], N[q, 2] = sx * (x * c + z * s), -x * s + z * c; conta += 1
        assert conta >= 4, 'nível %d: %d partes' % (k, conta); L.append((V, N, uv, F))
    P = pk.Pacote('nordico', 'corte'); P.modelo('cama-fechada', m['set'], L, m.get('anc')); P.troca()


def trama():
    """The household's cloth, from its bench's draft (nordico_corte_plano.py trama)."""
    import json, nordico_corte_plano as c
    P = pk.Pacote('nordico', 'corte'); d = json.load(open(os.path.join(c.of.dir, 'trama.json'))); c.of.guarda(P, 'trama', c.GUARDA['trama']); assert d['tiles'] and P.d['tiles'], 'sem o ladrilho'; P.troca('-2')


def fogo():
    """What serves the feast, from its bench's draft (nordico_festa.py fogo) into the first file; the long seats' three throws go out of the third (the recipe lays whole hides and bolsters: D-1094)."""
    from nordico_festa import A
    d = A.abre('fogo'); P = pk.Pacote('nordico', 'corte')
    for n, x in d['tex'].items(): P.tex(n, *A.leva(n, *x['t']), q=A.Q[n], leve=True)
    for n, x in d['modelos'].items(): P.modelo(n, x['set'], x['lods'], x['anc'])
    P.troca()
    if 'banco-la' in pk._json(os.path.join(pk.JS, 'nobre-nordico-corte-3.js'))['modelos']: pk.Pacote('nordico', 'corte').troca('-3', fora=('banco-la', 'banco-pele', 'banco-pele-2'))


FAZ = dict(escudos=escudos, portas=portas, trama=trama, fogo=fogo)
if __name__ == '__main__': [FAZ[q]() for q in sys.argv[1:] if q in FAZ]
