"""relevo: what thirty thousand triangles cannot say. A triangle of the page's hide is two to four centimetres wide, and a vein three millimetres: from a metre away the face showed its net, not its bones.
The hide is unfolded on one sheet, as a tanner would — cut along the back and the belly, down the front and the back of each leg, the head apart and larger —, and on the sheet is written, at each place, how the fine skin turns there the light that the triangle would give (red, green: along the coat and across it) and how much of the sky it sees (blue).
It also gives each point of the skin the way its coat runs: from the muzzle to the dock, the hooves and the tips of the ears, with a whorl where two ways part, as on a horse.
    python arte/gente/cavalo/relevo.py PASTA [tmp=PASTA] [lado=1024]      (pele.py calls it when it makes a page) PASTA: cavalo-pagina.npz and cavalo-estudio.npz (pele.py); tmp: where forma-0.0034.npz is. Writes the page's file again, and cavalo-relevo.png."""
import json, os, sys, time
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.dirname(AQUI)]
import cavalo as C, pele as P, lampada
from barro import nrm
from scipy.sparse import coo_matrix, csr_matrix, diags
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
F32 = np.float32


def _arestas(f): e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); return np.sort(e, 1), np.tile(np.arange(len(f)), 3)  # (each side of each triangle, and whose it is)
def _pares(f):
    """The triangles that share a side, two by two, and that side."""
    e, t = _arestas(f); u, i, c = np.unique(e, axis=0, return_inverse=True, return_counts=True); i = i.ravel(); o = np.argsort(i, kind='stable'); k = np.cumsum(c)[c == 2] - 2; return t[o[k]], t[o[k + 1]], u[c == 2]
def _media(f, n):
    e = np.unique(_arestas(f)[0], axis=0); a, b = np.concatenate([e, e[:, ::-1]]).T; A = csr_matrix((np.ones(len(a)), (a, b)), (n, n)); return diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A


ONDE = [('cabeca', ('cabeca', 'mandibula', 'lingua', 'palpebra', 'orelha', 'focinho', 'topete')), ('pescoco', ('pescoco', 'crina')), ('perna', ('antebraco', 'canela', 'quartela', 'casco', 'tibia'))]
def retalhos(v, n, f, i, w):
    """The pieces the hide is cut into, a number for each triangle: by where it is (head, neck, trunk, each leg), by side, and by whether it looks out or in at the middle of the horse."""
    M = _media(f, len(v)); x = n[:, 0] * np.where(v[:, 0] >= 0, 1, -1)
    for _ in range(4): x = .4 * x + .6 * (M @ x)
    z = np.zeros((len(v), len(ONDE) + 1)); dono = np.full(len(P.NOMES), len(ONDE))
    for k, (_, nomes) in enumerate(ONDE):
        for b, a in enumerate(P.NOMES):
            if a.startswith(nomes): dono[b] = k
    np.add.at(z, (np.repeat(np.arange(len(v)), i.shape[1]), dono[i.astype(int)].ravel()), w.ravel())
    for _ in range(4): z = .4 * z + .6 * (M @ z)
    c = v[f].mean(1); onde = z[f].mean(1).argmax(1); sola = nrm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]))[:, 1] < -.75; sola &= c[:, 1] < .02
    r = onde * 8 + (c[:, 0] >= 0) * 4 + (x[f].mean(1) < 0) * 2 * ~sola + sola; r[onde == 2] += 100 * (c[onde == 2, 2] > .1); return r
def _inteiros(r, a, b): s = r[a] == r[b]; return connected_components(coo_matrix((np.ones(s.sum()), (a[s], b[s])), (len(r),) * 2), directed=False)[1]
def junta_miudos(r, a, b, area, menos):
    """A scrap is sewn to the neighbour it has most seam with."""
    for _ in range(12):
        r = _inteiros(r, a, b); A = np.bincount(r, area); m = np.flatnonzero(A < menos); s = r[a] != r[b]
        if not len(m) or not s.any(): break
        x, y = np.concatenate([np.stack([r[a[s]], r[b[s]]], 1), np.stack([r[b[s]], r[a[s]]], 1)]).T; k = np.isin(x, m); K, q = np.unique(np.stack([x[k], y[k]], 1), axis=0, return_counts=True); o = np.lexsort((-q, K[:, 0])); K = K[o]; p = np.unique(K[:, 0], return_index=True)[1]; para = np.arange(len(A)); vai = K[p]; vai = vai[A[vai[:, 0]] <= A[vai[:, 1]]]; para[vai[:, 0]] = vai[:, 1]; r = para[r]
    return _inteiros(r, a, b)


def desdobra(v, f, r, a, b, pares, peso, arruma=True):
    """Each piece laid flat (Blender's angles), as large as peso says, and all of them put away in one square (arruma). Returns the place of each corner of each triangle."""
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); me = bpy.data.meshes.new('couro'); me.from_pydata(v.tolist(), [], f.tolist()); me.update(); ob = bpy.data.objects.new('couro', me); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.objects.active = ob; ob.select_set(True)
    E = np.empty(2 * len(me.edges), np.int32); me.edges.foreach_get('vertices', E); E = np.sort(E.reshape(-1, 2), 1); K = len(v) + 1; s = pares[r[a] != r[b]]; me.edges.foreach_set('use_seam', np.isin(E[:, 0] * K + E[:, 1], s[:, 0] * K + s[:, 1])); me.uv_layers.new(name='folha')
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=0); bpy.ops.object.mode_set(mode='OBJECT'); q = np.empty(2 * len(me.loops), F32); le = lambda: (me.uv_layers[0].data.foreach_get('uv', q), q.reshape(-1, 3, 2).astype(float))[1]; U = le(); assert len(me.loops) == 3 * len(f)
    A3, A2 = _area3(v, f), _area2(U); k = np.sqrt(np.bincount(r, A3 * peso ** 2) / np.maximum(np.bincount(r, np.abs(A2)), 1e-12)); g = np.stack([np.bincount(r, U[:, :, j].mean(1)) / np.bincount(r) for j in (0, 1)], 1); U = (U - g[r][:, None]) * k[r][:, None, None] + np.stack([r % 40, r // 40], 1)[:, None] * 3.
    if not arruma: return U
    me.uv_layers[0].data.foreach_set('uv', U.astype(F32).ravel()); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.0035, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT'); return le()
def _area3(v, f): return .5 * np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1)
def _area2(U): a, b = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]; return .5 * (a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0])


def pinta(U, lado):
    """Which triangle each square of the sheet lies on (-1: none), its three shares there, and how many squares two of them want."""
    T = np.full((lado, lado), -1, np.int32); B = np.zeros((lado, lado, 3), F32); dois = 0; X = U * lado - .5
    for t in range(len(U)):
        p = X[t]; x0, y0 = np.maximum(np.ceil(p.min(0) - 1e-6), 0).astype(int); x1, y1 = np.minimum(np.floor(p.max(0) + 1e-6), lado - 1).astype(int)
        if x1 < x0 or y1 < y0: continue
        d = (p[1, 0] - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[1, 1] - p[0, 1]) * (p[2, 0] - p[0, 0])
        if abs(d) < 1e-12: continue
        gx, gy = np.arange(x0, x1 + 1)[None] - p[0, 0], np.arange(y0, y1 + 1)[:, None] - p[0, 1]; b1 = (gx * (p[2, 1] - p[0, 1]) - gy * (p[2, 0] - p[0, 0])) / d; b2 = (gy * (p[1, 0] - p[0, 0]) - gx * (p[1, 1] - p[0, 1])) / d; m = (b1 >= -1e-6) & (b2 >= -1e-6) & (b1 + b2 <= 1 + 1e-6); S = T[y0:y1 + 1, x0:x1 + 1]; dois += int((m & (S >= 0)).sum()); S[m] = t; B[y0:y1 + 1, x0:x1 + 1][m] = np.stack([(1 - b1 - b2)[m], b1[m], b2[m]], 1)
    return T, B, dois


def para_onde(v, n, f, i, w):
    """The way the coat runs at each point: down the slope of a height that is nothing at the muzzle and one at the dock and the hooves, even everywhere between (the hair lies as water would run)."""
    a, b, c = v[f].transpose(1, 0, 2); K = len(v); fn = np.cross(b - a, c - a); A2 = np.maximum(np.linalg.norm(fn, axis=1), 1e-12); fn /= A2[:, None]; cot = lambda p, q, s: np.clip(((q - p) * (s - p)).sum(1) / np.maximum(np.linalg.norm(np.cross(q - p, s - p), axis=1), 1e-12), .02, 8); W = [cot(a, b, c), cot(b, c, a), cot(c, a, b)]; I = np.concatenate([f[:, 1], f[:, 2], f[:, 0]]); J = np.concatenate([f[:, 2], f[:, 0], f[:, 1]]); G = np.concatenate(W) / 2; L = coo_matrix((np.concatenate([G, G, -G, -G]), (np.concatenate([I, J, I, J]), np.concatenate([I, J, J, I]))), (K, K)).tocsr()
    de = lambda nome: np.where(i == P.IDX[nome], w, 0).sum(1); u = np.full(K, np.nan); u[np.argsort(-(v[:, 2] - .5 * v[:, 1]))[:20]] = 0; u[v[:, 1] < .02] = 1; u[np.linalg.norm(v - np.array(C.OSSOS[P.IDX['cauda1']][2]), axis=1) < .05] = 1
    for o in ('orelhaE2', 'orelhaD2'): q = np.flatnonzero(de(o) > .8); u[q[np.argsort(-v[q, 1])[:4]]] = .55
    fixo = ~np.isnan(u); from scipy.sparse.linalg import spsolve; u[~fixo] = spsolve(L[~fixo][:, ~fixo].tocsc(), -L[~fixo][:, fixo] @ u[fixo]); g = (u[f[:, 0], None] * np.cross(fn, c - b) + u[f[:, 1], None] * np.cross(fn, a - c) + u[f[:, 2], None] * np.cross(fn, b - a)) / A2[:, None]; g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-9; T = np.stack([np.bincount(f.ravel(), np.repeat(g[:, j] * A2, 3), K) for j in range(3)], 1); M = _media(f, K); chao = lambda t: nrm(t - n * (t * n).sum(1)[:, None]); T = chao(T)
    for _ in range(3): T = chao(T + M @ T)
    return T


def assa(b, est, fina, U, lado, M):
    """The sheet: each of its squares goes to its place on the page's triangle and asks the fine skin there how it looks and how open it is."""
    p = int(b['partes'][0]); f = b['f'][(b['f'] < p).all(1)]; T, B, dois = pinta(U, lado); y, x = np.nonzero(T >= 0); t, c = T[y, x], B[y, x][..., None]; q8 = lambda a, um: np.round(a * um) / um; junto = lambda a: (a[f[t]] * c).sum(1)
    v, n, tg = junto(b['v'][:p].astype(float)), nrm(junto(q8(b['n'][:p].astype(float), 127))), junto(q8(b['pelame'].astype(float), 127)); tg = nrm(tg - n * (tg * n).sum(1)[:, None])
    def pergunta(de, *A): D, i = cKDTree(np.hstack([de['v'], .012 * de['n']])).query(np.hstack([v, .012 * n]), k=4, workers=2); w = 1 / (D + 4e-4) ** 2; w /= w.sum(1, keepdims=True); return [np.einsum('nk,nk...->n...', w, a[i]) for a in A]
    nf, = pergunta(fina, fina['n']); ne, ceu = pergunta(est, est['n'], est['ao']); w = np.clip(np.maximum(C._chifre(v, M) * 3, (.052 - C._dos_olhos(v, M)) / .012), 0, 1)[:, None]; N = nrm(nrm(nf) * (1 - w) + nrm(ne) * w)  # (the hooves and the lids were laid by hand on finer nets: theirs is the studio's)
    k = (N * n).sum(1); d = np.stack([(N * tg).sum(1), (N * np.cross(n, tg)).sum(1)], 1); s = np.linalg.norm(d, axis=1); s_ = np.where(k < .3, np.maximum(s, .954), s); d *= (np.minimum(s_, .954) / np.maximum(s, 1e-9))[:, None]; S = np.zeros((lado, lado, 3)); S[y, x] = np.concatenate([128 + 127 * d, 255 * ceu[:, None]], 1)
    from scipy.ndimage import distance_transform_edt; i, j = distance_transform_edt(T < 0, return_distances=False, return_indices=True); g = np.degrees(np.arcsin(np.clip(s, 0, 1))); print('  the sheet: %d of %d squares used (%.0f %%), %d wanted twice; the light turned by %.1f degrees on the mean, %.0f at the worst hundredth' % (len(t), lado * lado, 100 * len(t) / lado ** 2, dois, g.mean(), np.percentile(g, 99)), flush=True); return np.clip(np.round(S[i, j]), 0, 255).astype(np.uint8)


def faz(pasta, tmp=None, lado=1024, h=.0034):
    from PIL import Image; t0 = time.time(); fala = lambda s: print('%5.0f s  %s' % (time.time() - t0, s), flush=True); tmp = tmp or pasta; M = C.ESQ.quadros({}); b = P.abre(os.path.join(pasta, 'cavalo-pagina.npz')); assert 'uv' not in b, 'this page is unfolded already'; p = int(b['partes'][0]); K = len(b['v']); da_pele = (b['f'] < p).all(1); f = b['f'][da_pele]; v, n, i, w = b['v'][:p].astype(float), nrm(b['n'][:p].astype(float)), b['i'][:p], b['w'][:p]
    A, B_, pares = _pares(f); area = _area3(v, f); r = junta_miudos(retalhos(v, n, f, i, w), A, B_, area, .0012); c = v[f].mean(1); cab = np.zeros(p); np.add.at(cab, np.repeat(np.arange(p), i.shape[1]), np.where(np.isin(i, [P.IDX[a] for a in P.NOMES if a.startswith(ONDE[0][1])]), w, 0).ravel()); cab = cab[f].mean(1)
    for volta in range(4):
        g = np.bincount(r, area * cab) / np.bincount(r, area); y = np.bincount(r, area * c[:, 1]) / np.bincount(r, area); peso = np.where(g > .5, 2.2, np.where(y < .35, 1.25, 1.)); U = desdobra(v, f, r, A, B_, pares, peso[r], False); a2 = _area2(U); e = np.sqrt(np.abs(a2) / np.maximum(area, 1e-12)); meio = np.array([np.median(e[r == k]) for k in range(r.max() + 1)]); razao = e / meio[r]; mau = (a2 <= 0) | (razao < .38) | (razao > 2.6); fala('%d pieces; %d triangles badly laid (turned over: %d)' % (r.max() + 1, mau.sum(), (a2 <= 0).sum()))
        if volta == 3 or mau.sum() < 12: U = desdobra(v, f, r, A, B_, pares, peso[r]); fala('the sheet put in order'); break
        perto = np.zeros(p, bool); perto[f[mau]] = True; mau = perto[f].all(1) | mau; r = junta_miudos(r * 2 + mau, A, B_, area, .00015)  # (what does not lie flat is cut out and laid apart)
    # a point on a seam is as many points as pieces meet in it: the same place, the same bones; and the file says which are twins (gemeos), for their ways out are worked out together: apart, what works under the skin would push the two sides two ways, and the seam would open
    par, onde = np.unique(np.stack([f.ravel(), np.repeat(r, 3)], 1), axis=0, return_inverse=True); onde = onde.ravel(); velho = np.concatenate([par[:, 0], np.arange(p, K)]); p2 = len(par); novo = np.concatenate([np.full(p, -1), np.arange(p2, p2 + K - p)]); F = b['f'].copy(); F[da_pele] = onde.reshape(-1, 3); F[~da_pele] = novo[b['f'][~da_pele]]; assert F.min() >= 0
    tg = para_onde(v, n, f, i, w); d = {a: (x[velho] if a not in ('f', 'fita', 'partes') and not a.startswith('cham') else x) for a, x in b.items()}; d['f'] = np.concatenate([F[da_pele], F[~da_pele]]); d['pelame'] = tg[par[:, 0]].astype(F32); um = np.unique(par[:, 0], return_index=True)[1][np.unique(par[:, 0], return_inverse=True)[1].ravel()]; q = np.flatnonzero(um != np.arange(p2)); d['gemeos'] = np.stack([q, um[q]], 1).astype(np.int32); d['partes'] = np.array([p2, b['partes'][1]]); uv = np.zeros((len(velho), 2), F32); uv[onde] = U.reshape(-1, 2); d['uv'] = uv; d['fita'] = b['fita'].copy(); d['fita'][(d['fita'][:, 3] == 0), 3] = .002; fala('%d points more on the seams' % (p2 - p))  # (a lash is a hair by itself: the least breadth that is not nothing says that it is hair, and one)
    z = np.load(os.path.join(tmp, 'forma-%g.npz' % h)); fina = dict(v=z['f_v'], n=nrm(z['f_n'])); z = np.load(os.path.join(pasta, 'cavalo-estudio.npz')); q = int(z['partes'].sum()); e = {a: z[a][:q] for a in ('v', 'n', 'c', 'k')}; e['f'] = z['f'][(z['f'] < q).all(1)]; o = lampada.Cena([e], dirs=256, res=1100); q = int(z['partes'][0]); est = dict(v=e['v'][:q].astype(float), n=nrm(e['n'][:q].astype(float)), ao=o.ao[:q]); fala('how open each place is')
    Image.fromarray(assa(d, est, fina, uv[d['f'][:len(f)]].astype(float), lado, M)).save(os.path.join(pasta, 'cavalo-relevo.png'), optimize=True); np.savez_compressed(os.path.join(pasta, 'cavalo-pagina.npz.novo.npz'), **d); os.replace(os.path.join(pasta, 'cavalo-pagina.npz.novo.npz'), os.path.join(pasta, 'cavalo-pagina.npz')); P.escreve_pagina(pasta, d); fala('the page\'s model: %d points, %d triangles; the sheet %d bytes' % (len(d['v']), len(d['f']), os.path.getsize(os.path.join(pasta, 'cavalo-relevo.png'))))


if __name__ == '__main__': k = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a); r = [a for a in sys.argv[1:] if '=' not in a]; faz(r[0], k.get('tmp'), int(k.get('lado', 1024)))
