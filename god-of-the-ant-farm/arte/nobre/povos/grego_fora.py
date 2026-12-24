# grego_fora: what the Greek palace wears outside — «o marfim e o mar» (planos/vitrine.md §9): the pediment where riders and
# lions converge on a chariot, the carved metopes, the gilded acroterion and the antefixes, the bronze door with its lions' heads,
# the couched lion that keeps the steps, the drafted blocks of the walls and the tiles of the roofs.
#   VENV/bin/python arte/nobre/povos/grego_fora.py [what …] [--pesa | --grava]
# what: timpano metopas ouro porta leao telha bloco liso (all of them by default). Each is made and kept in $NOBRE_RASCUNHO (or the
# machine's scratch folder); --grava writes js/nobre-grego-3.js with what is there; --pesa writes it beside them, only to weigh it.
# The relief is drawn once as heights (relevo.py, figura.py): its large forms go into the mesh, the fine ones stay in the normal map.
import os, pickle, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.dirname(AQUI)]
import grego_plano as gp
from grego_plano import *
import figura as fg
import forma as f
from pacote import Pacote, vetores

DIR = os.path.join(os.environ.get('NOBRE_RASCUNHO') or os.path.join(tempfile.gettempdir(), 'nobre-grego'), 'fora')
BRONZE = '#7d5634'


# ------------------------------ heights into shapes ------------------------------
def fino(z, px, r):
    """The heights in two: the large forms (for the mesh) and what is left (for the normal map)."""
    b = nd.gaussian_filter(z, r * px); return b, z - b


def mapas(F, r):
    """A sheet's pictures, its normal map only of what the mesh does not carry (r: how large a form the mesh carries, metres; 0: all in the map)."""
    a, n, o = F.assa()
    if r:
        g = F.z; F.z = fino(g, F.px, r)[1]; n = F.assa()[1]; F.z = g
    return a, n, o


def _le(I, x, y, px, py): return nd.map_coordinates(I, [I.shape[0] - .5 - np.asarray(y) * py, np.asarray(x) * px - .5], order=1, mode='nearest')


def pano_(F, r, passo, uv, dentro=None, tri=None, meio=True):
    """The heights of a sheet as a skin in front of its wall (z 0): cells of passo metres, those of dentro(x, y); tri: thinned to so many."""
    b = fino(F.z, F.px, r)[0]; nx, ny = max(1, int(round(F.w / passo))), max(1, int(round(F.h / passo))); X, Y = np.meshgrid(np.linspace(0, F.w, nx + 1), np.linspace(0, F.h, ny + 1)); X, Y = X.ravel(), Y.ravel()
    if dentro is not None: Y = np.minimum(Y, dentro(X))
    Z = _le(b, X, Y, F.px, F.py); V = np.stack([X, Y, Z], 1); i = (np.arange(ny)[:, None] * (nx + 1) + np.arange(nx)).ravel(); T = np.concatenate([np.stack([i, i + 1, i + nx + 2], 1), np.stack([i, i + nx + 2, i + nx + 1], 1)])
    A = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1); T = T[A > 1e-7]; m = f.enxuga(f.Malha(V, T))
    if tri and len(T) > tri: m = f.decima(m, tri, uv=False)
    V = m.V; T = m.tri(); gx = nd.sobel(b, 1)[::2, ::2] / 8 * F.px; gy = -nd.sobel(b, 0)[::2, ::2] / 8 * F.py; N = f.nrm(np.stack([-_le(gx, V[:, 0], V[:, 1], F.px / 2, F.py / 2), -_le(gy, V[:, 0], V[:, 1], F.px / 2, F.py / 2), np.ones(len(V))], 1))
    U = np.stack([uv[0] + V[:, 0] / F.w * (uv[2] - uv[0]), uv[1] + V[:, 1] / F.h * (uv[3] - uv[1])], 1); return V - [F.w / 2 if meio else 0, 0, 0], N, U, T


def recorte(F, m, uv, frente=.03, atras=.03, voxel=.008, tri=3000, r=.006, dupla=False, borda=.02):
    """A shape cut out along the mask m, solid: its relief before, a softly rounded back (dupla: the relief on both faces)."""
    from skimage import measure
    q = max(1, int(round(voxel * F.px))); b = fino(F.z, F.px, r)[0]; sd = (nd.distance_transform_edt(m > .5) - nd.distance_transform_edt(m <= .5)) / F.px; b, sd = b[::q, ::q], sd[::q, ::q]; b, sd = np.pad(b, 3), np.pad(sd, 3, constant_values=-.03); h = q / F.px; dm = f.domo(np.maximum(sd, 0), borda)
    zf = dm * (frente + b); zb = zf if dupla else dm * atras; top = float(max(zf.max(), zb.max())) + 3 * h; Z = np.arange(-top, top, h); V3 = np.minimum(sd[..., None], np.minimum(zf[..., None] - Z, Z + zb[..., None])); V, T, _, _ = measure.marching_cubes(V3, 0.)
    P = np.stack([(V[:, 1] - 3) * h, F.h - (V[:, 0] - 3) * h, V[:, 2] * h - top], 1); c = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); vol = (P[T].mean(1) * c).sum()
    if vol < 0: T = T[:, ::-1]
    mm = f.Malha(P, T).suaviza(1, .4); mm = f.decima(mm, tri, uv=False); mm = f.fecha_normais(mm, 58); T = mm.tri(); V = mm.V; U = np.stack([uv[0] + np.clip(V[:, 0] / F.w, .004, .996) * (uv[2] - uv[0]), uv[1] + np.clip(V[:, 1] / F.h, .004, .996) * (uv[3] - uv[1])], 1)
    return V - [F.w / 2, 0, 0], mm.N, U, T


def longe(M, tri):
    V, N, U, T = M; m = f.decima(f.Malha(V, T, uv=U), tri, uv='mantem'); m = f.fecha_normais(m, 70); return m.V, m.N, m.uv, m.tri()


# ------------------------------ the sheet of the front (2048 × 1024): where each thing stands in it ------------------------------
W, H = 2048, 1024
LUG = dict(timpano=(0, 0, 2048, 456), **{'metopa-%d' % i: (i * 192, 456, 192, 224) for i in range(8)}, antefixa=(1536, 456, 192, 224), console=(1728, 456, 128, 224), marmore=(1856, 456, 192, 112), folha=(1856, 568, 192, 112), acroterio=(0, 680, 344, 344), escudo=(344, 680, 344, 344))
def uvde(n): x, y, w, h = LUG[n]; return ((x + .6) / W, 1 - (y + h - .6) / H, (x + w - .6) / W, 1 - (y + .6) / H)


def azul(F, m=None, k=.97):
    m = np.ones_like(F.z) if m is None else m; F.pinta(m, AZUL, k, .72); F.c *= (1 + ruido(F.ny, F.nx, 60, 7, 3) * .22 * m)[..., None]


def espelhada(F, faz):
    """What faz lays on the sheet seen in a glass: the ones that come from the other side."""
    for k in 'zrmc': setattr(F, k, getattr(F, k)[:, ::-1].copy())
    faz()
    for k in 'zrmc': setattr(F, k, getattr(F, k)[:, ::-1].copy())


def cavalga(F, cena, ec, nome, nua):
    a = gp.EC; gp.EC = ec
    try: return gp._cavalgada(cena, F, os.path.join(DIR, 'g-' + nome), nua)
    finally: gp.EC = a


def fera(F, nua, x, y, e, passo, cabeca='leao', asas=None, alto=.040, cor=None, **k):
    P = fg.molda(fg.felino(passo, cabeca, asas, **k), F.px * e); y0 = P.y0 + (P.m.shape[0] - 1 - np.nonzero(P.m.any(1))[0][-1]) / P.px
    fg.Cena(F, nua).por(P, x, y - y0 * e, e, alto, .006, {'juba': cor or ('#d9b271', .9, .6), 'crista': (OURO, 1, OURO_ASP, 1), 'bico': (OURO, 1, OURO_ASP, 1), 'asa-braco': (OURO, 1, OURO_ASP, 1), 'olho': ('#33251c', .9, .3), 'dente': ('#fff8e8', .8, .4), '*': (MARMORE, .35, .5)})


def timpano():
    F = Folha(8.96, 2.0, 228, 2, em_x=False, W=2048, H=456, seed=7); pedra(F, 5, .2); nua = F.c.copy(); azul(F); g = F.faixa(0, .062); F.c += (nua - F.c) * g[..., None]; F.z += g * .012; m = 4.48
    fera(F, nua, m - 2.80, .062, .325, 'anda', seed=3, boca=.5); cavalga(F, [('cav', m - 1.78, cv('galope', 12, 'branco', 'rubro', cabeca=.05, crina='#d9b271'), gt(capa='rubro', vento=.5, comp=.26, cor='marfim', veste=['saiaC', 'bata', 'galea'], lanca=.50, la=(.30, .30), pose=dict(shRp=-1.0, elR=1.25)))], .365, 't1', nua)
    def outro():
        n2 = nua[:, ::-1].copy(); fera(F, n2, m - 2.80, .062, .325, 'pata', seed=8, boca=.4)
        cavalga(F, [('cav', m - 1.80, cv('canter', 13, 'tordo', 'mar', crina='#e9e4da', pescoco=.12), gt(capa='ocre', vento=.45, comp=.26, cor='marfim', veste=['saiaC', 'bata', 'elmo'], lanca=.70, la=(.30, .30), pose=dict(neck=-.1, lean=.05)))], .365, 't2', n2)
    espelhada(F, outro)
    cavalga(F, [('carro', m + .19, cv('canter', 3, 'isabel', crina='#f0e6d0', pescoco=.10), cv('galope', 4, 'branco', cabeca=-.10, crina='#d9b271'), dict(capa='rubro', cor='marfim', cor2='mar', couro='rubro'))], .535, 't3', nua)
    ou = lambda q, a, l: (F.poe(q, a, 'redondo', l, 'soma'), F.pinta(q, OURO, 1, OURO_ASP, 1))
    ou(F.mascara(lambda c, p: [mo.disco(c, p, m + .02, 1.60, .088)] + [c.drawPath(mo.fita([(m + .02 + np.cos(a) * .10, 1.60 + np.sin(a) * .10), (m + .02 + np.cos(a) * (.19 if i % 2 else .155), 1.60 + np.sin(a) * (.19 if i % 2 else .155))], [.030, .002], (0, 0)), p) for i in range(16) for a in [i * np.pi / 8]]), .014, .02)
    for s in (-1, 1):
        for R, x0 in ((.085, 3.42), (.055, 3.72), (.034, 3.93)): S_ = mo.espiral(m + s * x0, .075 + R, R, R * .16, -np.pi / 2, 1.9 * s); ou(F.mascara(lambda c, p: c.drawPath(mo.fita(S_, [R * .34, R * .16]), p)), .012, .012)
        ou(F.mascara(lambda c, p: mo.palmeta(c, p, m + s * 3.57, .16, .13, 7, -s * .9)), .012, .012)
    F.z *= 4.3; gp.acaba(F, .45, .18); mp = mapas(F, .022); teto = lambda x: 2.0 * np.clip(1 - np.abs(x - 4.48) / 4.48, 0, 1)
    A = pano_(F, .016, .024, uvde('timpano'), teto, 9000); return dict(mapa=mp, modelos={'timpano': [A, longe(A, 1700)]})


def coruja():
    B = fg.Barro(); B.elip((0, .50, 0), (.25, .37, .20), -.06, .05, 'corpo'); B.elip((.02, .93, .06), (.235, .20, .20), 0, .06, 'corpo'); B.cap((-.02, .22, -.04), (-.13, -.04, -.06), .11, .05, .04, 'rabo', .5)
    for s in (-1, 1):
        B.elip((.02 + s * .095, .95, .20), (.098, .100, .06), 0, .012, 'disco'); B.anel((.02 + s * .095, .95, .235), .080, .012, .004, 'aro'); B.elip((.02 + s * .095, .95, .25), (.040, .040, .03), 0, .003, 'olho'); B.cap((.02 + s * .05, 1.04, .22), (.02 + s * .20, 1.12, .14), .030, .008, .012, 'corpo')
        for i in range(6): B.elip((s * (.215 - i * .012), .66 - i * .085, .10 - i * .005), (.060, .115, .06), s * .16, .006, 'asa-p%d' % (i % 3))
        for t in (-.04, 0, .04): B.cap((s * .09 + t, .16, .16), (s * .09 + t * 1.3, .085, .19), .022, .012, .006, 'bico')
    B.cap((.02, .93, .25), (.02, .85, .27), .024, .006, .006, 'bico')
    for j in range(5):
        for i in range(5 - j % 2): B.elip((-.12 + .06 * i + .03 * (j % 2), .72 - j * .085, .200 - abs(i - 2) * .02), (.032, .045, .02), 0, .004, 'escama')
    return B


def navio():
    B = fg.Barro(); casco = [(-1.05, .52), (-.86, .24), (-.40, .13), (.20, .12), (.66, .17), (.98, .20)]; C = mo.curva(casco, 8); B.fio([(x, y, 0) for x, y in C], [.05, .11, .155, .16, .13, .05], .02, 'casco_', .8); B.fio([(x, y + .125 - abs(x) * .02, .08) for x, y in C[4:-3]], .022, .006, 'aro')
    B.fio([(-1.02, .50, .02), (-1.14, .78, .02), (-1.02, 1.02, .02), (-.86, 1.04, .02), (-.82, .92, .02)], [.05, .042, .034, .028, .012], .01, 'aro'); B.cap((.86, .19, 0), (1.18, .14, 0), .05, .022, .02, 'aro'); B.fio([(.86, .26, .02), (1.00, .48, .02), (1.02, .66, .02), (.92, .74, .02)], [.055, .036, .028, .012], .01, 'casco_'); B.elip((.80, .235, .13), (.050, .032, .02), .1, .002, 'olho')
    B.cap((-.02, .22, -.02), (-.02, 1.42, -.02), .024, .018, .01, 'mastro'); B.cap((-.62, 1.30, .04), (.60, 1.30, .04), .020, .020, .006, 'mastro')
    for i in range(7): x = -.52 + i * .172; B.fio([(x, 1.27, .03), (x + .05, 1.00, .11), (x + .06, .74, .10), (x + .02, .52, .03)], [.085, .098, .098, .080], .014, 'vela%d' % (i % 2), .7)
    for i in range(9): x = -.56 + i * .145; B.cap((x, .20, .12), (x - .16, -.10, .16), .012, .012, .003, 'mastro'); B.elip((x - .175, -.13, .16), (.030, .055, .012), -.5, .004, 'mastro')
    return B


def anfora():
    B = fg.Barro(); B.elip((0, .62, 0), (.30, .34, .26), 0, .05, 'vaso'); B.cap((0, .34, 0), (0, .12, 0), .13, .05, .05, 'vaso'); B.cap((-.10, .08, 0), (.10, .08, 0), .045, .045, .02, 'vaso'); B.cap((0, .92, 0), (0, 1.16, 0), .115, .095, .04, 'vaso'); B.cap((-.11, 1.22, 0), (.11, 1.22, 0), .042, .042, .01, 'vaso')
    for s in (-1, 1): B.fio([(s * .09, 1.17, .02), (s * .26, 1.18, .02), (s * .30, 1.02, .02), (s * .24, .84, .02)], [.026, .024, .024, .034], .012, 'vaso')
    for y, r in ((.50, .285), (.74, .275)): B.fio([(-r, y, .06), (-r * .5, y - .015, .21), (0, y - .02, .262), (r * .5, y - .015, .21), (r, y, .06)], .012, .004, 'aro')
    for i in range(7): a = -.9 + i * .3; B.elip((np.sin(a) * .20, .62, .245 - abs(a) * .06), (.026, .075, .02), 0, .004, 'aro')
    return B


def metopas():
    out = {}; mod = {}
    for i in range(8):
        F = Folha(.45, .525, 427, 2, em_x=False, W=192, H=224, seed=40 + i); pedra(F, 20 + i, .2, passo=.3); nua = F.c.copy(); d = np.minimum.outer(np.minimum(np.arange(F.ny) + .5, F.ny - np.arange(F.ny) - .5) / F.py, np.minimum(np.arange(F.nx) + .5, F.nx - np.arange(F.nx) - .5) / F.px); den = (d > .022).astype(np.float32); F.pinta(den, '#7e2f22', .94, .72); F.c *= (1 + ruido(F.ny, F.nx, 60, 7, 3) * .2 * den)[..., None]; F.z += (1 - np.clip((d - .016) / .008, 0, 1)) * .016
        cn = fg.Cena(F, nua); po = lambda B, x, y, e, cores, alto=.038: cn.por(fg.molda(B, F.px * e), x, y, e, alto, .006, cores); ou = (OURO, 1, OURO_ASP, 1); barro_ = (MARMORE, .4, .5)
        if i == 0: cavalga(F, [('cav', .235, cv('empina', 14, 'branco', 'mar', pescoco=-.08, cabeca=-.25, cauda=.2, crina='#d9b271', y=-.035), gt(cor='marfim', veste=['saiaC', 'bata', 'galea'], gira=-.3, pose=dict(shLp=-1.0, elL=.45, shRp=.3, elR=.5)))], .168, 'm0', nua)
        elif i == 1: fera(F, nua, .225, .03, .235, 'senta', 'grifo', 'alta', seed=3, boca=.4)
        elif i == 2: po(navio(), .222, .10, .175, {'aro': ou, 'vela0': ('#efe4cc', .8, .7), 'vela1': ('#2a4f86', .9, .7), 'mastro': ('#d9b271', .8, .6), 'casco_': (MARMORE, .5, .5), 'olho': ('#1c2b4a', .9, .4)}); [F.poe(q, .008, 'redondo', .006, 'soma') or F.pinta(q, '#8fb0c8', 1.) for q in [F.mascara(lambda c, p: [c.drawPath(mo.fita([(x, .062 + dy + .010 * np.sin(x * 60 + dy * 90)) for x in np.linspace(.03, .42, 60)], .010), p) for dy in (0, -.026)])]]
        elif i == 3: fera(F, nua, .200, .03, .225, 'salto', seed=5, boca=.8)
        elif i == 4:
            G = mo.bez((.03, .13), (.16, .07), (.28, .10), (.43, .17), 40); q = F.mascara(lambda c, p: c.drawPath(mo.fita(G, [.016, .009]), p)); F.poe(q, .010, 'redondo', .006, 'soma'); F.pinta(q, '#8a5a34', .9)
            for k in range(13): a = .5 + .9 * (1 if k % 2 else -1); q = F.mascara(lambda c, p: c.drawPath(mo.fita(mo.poe(mo.bez((0, 0), (.02, .010), (.045, .012), (.066, .002), 12), *G[2 + k * 3], a * .8), [.003, .020, .018, .002], (0, 0)), p)); F.poe(q, .008, 'folha', .006, 'soma'); F.pinta(q, '#7f9160', .9)
            po(coruja(), .222, .105, .355, {'olho': ('#2a1d14', 1, .3), 'aro': ou, 'bico': ou, 'disco': ('#f6efe0', .8, .5), '*': barro_})
        elif i == 5: cavalga(F, [('cav', .235, cv('galope', 21, 'tordo', None, '#efe4cc', y=-.015, cabeca=.05), gt(capa='mar', vento=.6, comp=.14, cor='marfim', veste=['saiaC', 'bata', 'curto'], pose=dict(shRp=-1.4, elR=.5, lean=.15)))], .172, 'm5', nua)
        elif i == 6: po(anfora(), .225, .022, .375, {'aro': ou, 'vaso': (MARMORE, .3, .45)}); [(F.poe(q, .007, 'folha', .006, 'soma'), F.pinta(q, '#86975a', .9)) for q in [F.mascara(lambda c, p: [mo.louro(c, p, mo.bez((.225 + s * .05, .035), (.225 + s * .17, .05), (.225 + s * .20, .22), (.225 + s * .15, .40), 40), .040) for s in (-1, 1)])]]
        else: fera(F, nua, .205, .03, .222, 'pata', seed=9, boca=.3)
        F.z *= 1.35; gp.acaba(F, .45, .18); n = 'metopa-%d' % i; out[n] = mapas(F, .009); A = pano_(F, .008, .026, uvde(n)); mod['metopa-%d' % (i + 1)] = [A, pano_(F, .03, .11, uvde(n))]
    return dict(mapas=out, modelos=mod)


def _caixas(q, uv):
    """Straight pieces by their quads [(4 points)], in one patch of the sheet."""
    V, N, U, T = [], [], [], []
    for p in q:
        p = np.asarray(p, float); n = f.nrm(np.cross(p[1] - p[0], p[2] - p[0])); a = f.nrm(p[1] - p[0]); b = np.cross(n, a); e = np.stack([(p - p[0]) @ a, (p - p[0]) @ b], 1); e = e - e.min(0); e = e / max(e.max(), .6); k = len(V) * 4; V.append(p); N.append(np.repeat(n[None], 4, 0)); U.append(np.stack([uv[0] + .02 * (uv[2] - uv[0]) + e[:, 0] * .95 * (uv[2] - uv[0]), uv[1] + .02 * (uv[3] - uv[1]) + e[:, 1] * .95 * (uv[3] - uv[1])], 1)); T += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
    return np.concatenate(V), np.concatenate(N), np.concatenate(U), np.array(T)


def triglifo(uv, w=.33, h=.525, d=.055):
    """Two whole grooves and two halves at its edges, a fillet over them: its front to +z, its foot at the origin."""
    g = .030; s = w / 6; xs = [(-w / 2, d - g), (-w / 2 + s * .55, d), (-w / 2 + s * 1.45, d), (-w / 2 + s * 2, d - g), (-w / 2 + s * 2.55, d), (-w / 2 + s * 3.45, d), (-w / 2 + s * 4, d - g), (-w / 2 + s * 4.55, d), (-w / 2 + s * 5.45, d), (w / 2, d - g)]; y1 = h - .085; q = []
    for (a, za), (b, zb) in zip(xs[:-1], xs[1:]): q.append([(a, 0, za), (b, 0, zb), (b, y1, zb), (a, y1, za)]); q.append([(a, y1, za), (b, y1, zb), (b, y1, d + .010), (a, y1, d + .010)])
    e = w / 2 + .008; q += [[(-w / 2, 0, 0), (-w / 2, 0, d - g), (-w / 2, y1, d - g), (-w / 2, y1, 0)], [(w / 2, 0, d - g), (w / 2, 0, 0), (w / 2, y1, 0), (w / 2, y1, d - g)], [(-e, y1, d + .010), (e, y1, d + .010), (e, h, d + .010), (-e, h, d + .010)], [(-e, y1, 0), (-e, y1, d + .010), (-e, h, d + .010), (-e, h, 0)], [(e, y1, d + .010), (e, y1, 0), (e, h, 0), (e, h, d + .010)]]
    return _caixas(q, uv)


def dourado(F, k=1.):
    F.pinta(np.ones_like(F.z), OURO, 1, OURO_ASP, 1); fu = np.clip(F.fundos(.012), 0, 1); F.c *= (1 - .62 * fu * k)[..., None]; F.r = np.clip(F.r + fu * .25 + ruido(F.ny, F.nx, 40, 3, 3) * .08, .2, 1); return F


def ouro_():
    """The acroterion, the antefix, the console of the door's cornice, the shield of the side gables, the plain patches."""
    out, mod = {}, {}
    F = Folha(1.0, 1.0, 344, 2, em_x=False, W=344, H=344, seed=3); cam = []
    def poe(desenha, alto, larg, jeito='redondo'): q = F.mascara(desenha); cam.append(q); F.poe(q, alto, jeito, larg, 'sobre', F.z * .55); return q
    for s in (-1, 1):  # (the stems: from the foot they open, wind into two scrolls and send up a leaf)
        E1 = np.concatenate([mo.bez((.5 + s * .02, .02), (.5 + s * .20, .03), (.5 + s * .38, .06), (.5 + s * .40, .20), 26), mo.espiral(.5 + s * .265, .205, .135, .022, 0 if s > 0 else np.pi, 1.6 * s)[1:]]); poe(lambda c, p: c.drawPath(mo.fita(E1, [.10, .060, .050, .030]), p), .040, .024)
        E2 = np.concatenate([mo.bez((.5 + s * .03, .16), (.5 + s * .10, .24), (.5 + s * .13, .32), (.5 + s * .10, .38), 16), mo.espiral(.5 + s * .165, .40, .066, .014, np.pi if s > 0 else 0, -1.4 * s)[1:]]); poe(lambda c, p: c.drawPath(mo.fita(E2, [.060, .040, .022]), p), .040, .018)
    for par, al in ((0, .040), (1, .062), (2, .075)): poe(lambda c, p: mo.palmeta(c, p, .5, .335, .63, 11, 0, 2.25, .9, .19, par), al, .030)
    q = F.mascara(lambda c, p: mo.palmeta(c, p, .5, .335, .63, 11, 0, 2.25, .9, .19, None, True)); F.cava(q, .010, 'redondo', .006); poe(lambda c, p: mo.ret(c, p, .34, 0, .66, .075), .050, .02)
    m = nd.binary_closing(np.maximum.reduce(cam) > .5, iterations=int(.012 * F.px)); m = nd.binary_dilation(m, iterations=int(.006 * F.px)); m = nd.binary_fill_holes(m[:, :]) if False else m; F.mao(.0006, .03); dourado(F); out['acroterio'] = mapas(F, .010); A = recorte(F, m, uvde('acroterio'), .030, .035, .0075, 3200, .006); mod['acroterio'] = [A, longe(A, 420)]
    # the antefix: a leaf-shaped tile's end, its palmette in ivory and gold on the sea's blue
    F = Folha(.30, .35, 640, 2, em_x=False, W=192, H=224, seed=5); pedra(F, 9, .2, passo=.3); nua = F.c.copy(); corpo = F.mascara(lambda c, p: c.drawPath(mo.via(np.concatenate([[(.03, .0), (.27, .0)], mo.bez((.285, .06), (.31, .20), (.25, .27), (.15, .345), 24), mo.bez((.15, .345), (.05, .27), (-.01, .20), (.015, .06), 24)]), True), p)); azul(F)
    bo = corpo * (F.dist(corpo) < .013); F.pinta(bo, MARMORE, 1, .5); F.poe(bo, .008, 'redondo', .006, 'soma')
    for par in (0, 1, 2): q = F.mascara(lambda c, p: mo.palmeta(c, p, .15, .105, .205, 9, 0, 2.2, .9, .20, par)); F.poe(q, .016 + .005 * par, 'redondo', .010, 'sobre', F.z * .5); F.pinta(q, MARMORE if par < 2 else OURO, 1, .5 if par < 2 else OURO_ASP, 0 if par < 2 else 1)
    for s in (-1, 1): S_ = mo.espiral(.15 + s * .062, .062, .040, .008, np.pi / 2, -1.6 * s); q = F.mascara(lambda c, p: c.drawPath(mo.fita(S_, [.018, .010]), p)); F.poe(q, .016, 'redondo', .008, 'sobre', F.z * .5); F.pinta(q, OURO, 1, OURO_ASP, 1)
    F.z *= 1.3; gp.acaba(F, .45, .18); out['antefixa'] = mapas(F, .008); A = recorte(F, corpo, uvde('antefixa'), .022, .022, .010, 520, .005); mod['antefixa'] = [A, longe(A, 90)]
    # the console: a scroll seen from its side, thick as the hand's breadth
    F = Folha(.32, .56, 400, 2, em_x=False, W=128, H=224, seed=6); pedra(F, 11, .2, passo=.3); S1 = mo.espiral(.175, .415, .125, .020, np.pi / 2, 1.7); S2 = mo.espiral(.095, .095, .072, .014, -np.pi / 2, 1.5); liga = mo.bez((.05, .415), (.04, .28), (.15, .22), (.165, .095), 24); cheio = F.mascara(lambda c, p: [mo.disco(c, p, .175, .415, .128), mo.disco(c, p, .095, .095, .075), c.drawPath(mo.via(np.concatenate([[(0.0, .54), (.0, .06), (.095, .022)], mo.bez((.165, .095), (.15, .20), (.27, .26), (.300, .415), 20), [(.30, .54)]]), True), p)])
    q = F.mascara(lambda c, p: [c.drawPath(mo.fita(S1, [.030, .016]), p), c.drawPath(mo.fita(S2, [.022, .012]), p), c.drawPath(mo.fita(liga, .022), p)]); F.poe(q, .016, 'redondo', .010, 'soma'); F.pinta(q, OURO, 1, OURO_ASP, 1); gp.acaba(F, .5, .2); out['console'] = mapas(F, .010); V, N, U, T = recorte(F, cheio, uvde('console'), .085, .085, .011, 900, .006, True, .006); G = lambda P: np.stack([-P[:, 2], P[:, 1], P[:, 0]], 1); V = V + [.16, 0, 0]; A = (G(V), G(N), U, T); mod['console'] = [A, longe(A, 200)]
    # the shield of the side gables: the sun of the house, gilded on a blue field
    F = Folha(1.5, 1.5, 230, 2, em_x=False, W=344, H=344, seed=8); pedra(F, 12, .2); c0 = (.75, .75); disco = F.mascara(lambda c, p: mo.disco(c, p, *c0, .735)); azul(F, F.mascara(lambda c, p: mo.disco(c, p, *c0, .60)))
    d = np.hypot((np.arange(F.nx) + .5) / F.px - .75, ((F.ny - np.arange(F.ny) - .5) / F.py - .75)[:, None]); F.z += np.interp(d, [0, .56, .60, .64, .70, .735], [.10, .035, .02, .075, .06, .0]).astype(np.float32); dou = lambda q, a, l: (F.poe(q, a, 'redondo', l, 'soma'), F.pinta(q, OURO, 1, OURO_ASP, 1))
    for i in range(16): a = i * np.pi / 8; L = .53 if i % 2 == 0 else .40; dou(F.mascara(lambda c, p: c.drawPath(mo.fita([(.75 + np.cos(a) * t, .75 + np.sin(a) * t) for t in np.linspace(.17, L, 12)], np.interp(np.linspace(0, 1, 12), [0, .25, 1], [.03, .085, .002]), (0, 0)), p)), .030, .024)
    dou(F.mascara(lambda c, p: mo.roseta(c, p, *c0, .15, 8)), .035, .02); dou(F.mascara(lambda c, p: [mo.disco(c, p, .75 + np.cos(a) * .67, .75 + np.sin(a) * .67, .020) for a in np.linspace(0, 2 * np.pi, 48, endpoint=False)]), .014, .012); gp.acaba(F, .4, .2); out['escudo'] = mapas(F, .02); A = recorte(F, disco, uvde('escudo'), .02, .02, .022, 1100, .012, borda=.03); mod['escudo'] = [A, longe(A, 200)]
    # the plain patches: marble, gold
    F = Folha(.6, .35, 320, 2, W=192, H=112, seed=9); pedra(F, 13, .3, passo=.3); F.mao(.0008, .02); out['marmore'] = F.assa(); F = Folha(.6, .35, 320, 2, W=192, H=112, seed=9); F.mao(.0010, .02); dourado(F, .3); out['folha'] = F.assa(); mod['triglifo'] = [triglifo(uvde('marmore')), _caixas([[(-.165, 0, .05), (.165, 0, .05), (.165, .525, .05), (-.165, .525, .05)]], uvde('marmore'))]
    # the painted band under the eaves (a palmette and a lotus in turn on the sea), and the gutter of the raking cornice with its lions' heads' place left to the light
    F = Folha(3.2, .405, 320, 2, em_x=True, W=1024, H=128, seed=10); pedra(F, 14, .2); g = F.faixa(.05, .355); azul(F, g); F.perfil([(0, .012), (.05, .012), (.05, 0), (.355, 0), (.355, .016), (.405, .022)]); n = 8; u = 3.2 / n
    for i in range(n + 1):  # (the lotus first: the palmettes stand before it)
        for par, cor in ((0, '#e3c9a0'), (1, '#8f3a28')): q = F.mascara(lambda c, p: mo.lotus(c, p, i * u, .125, .165, 0, par)); F.poe(q, .008, 'redondo', .008, 'sobre', F.z * .5); F.pinta(q, cor, .95, .6)
    for i in range(n):
        x = (i + .5) * u
        for par in (0, 1, 2): q = F.mascara(lambda c, p: mo.palmeta(c, p, x, .135, .185, 9, 0, 2.0, .9, .19, par)); F.poe(q, .009, 'redondo', .008, 'sobre', F.z * .5); F.pinta(q, (MARMORE, '#d8a08a', OURO)[par] if par < 2 else OURO, 1, .55 if par < 2 else OURO_ASP, 0 if par < 2 else 1)
        for s in (-1, 1): S_ = np.concatenate([mo.bez((x, .085), (x + s * .05, .070), (x + s * .11, .070), (x + s * .15, .115), 16), mo.espiral(x + s * .118, .128, .034, .008, 0 if s > 0 else np.pi, 1.3 * s)[1:]]); q = F.mascara(lambda c, p: c.drawPath(mo.fita(S_, [.014, .010]), p)); F.poe(q, .008, 'redondo', .006, 'soma'); F.pinta(q, OURO, 1, OURO_ASP, 1)
    gp.acaba(F, .35, .15); out['beiral'] = F.assa()
    F = Folha(3.2, .405, 320, 2, em_x=True, W=1024, H=128, seed=11); pedra(F, 15, .25); F.perfil([(0, 0), (.03, .012), (.07, .016), (.085, .020), (.10, .020), (.15, .034), (.22, .055), (.30, .062), (.345, .075), (.345, .092), (.405, .092)]); q = F.mascara(lambda c, p: mo.folhas_agua(c, p, 3.2, .085, .30, 26)); F.poe(q, .008, 'folha', .010, 'soma'); q = F.mascara(lambda c, p: mo.folhas_agua(c, p, 3.2, .085, .30, 26, 'dardo')); F.pinta(q, AZUL, .9); q = F.faixa(.355, .372); F.pinta(q, OURO, 1, OURO_ASP, 1); gp.acaba(F, .45, .2); out['gola'] = F.assa()
    return dict(mapas=out, modelos=mod)


# ------------------------------ what repeats: the drafted blocks, the tiles ------------------------------
def bloco(dentro=False):
    """Drafted marble: three courses of long and short blocks, a smooth margin round each, the face within a hair proud and dressed with the point
    — within a hall (dentro) rubbed smooth: read at an arm's length, under a lamp, the point's bruises were the skin of an orange."""
    F = Folha(3.0, 1.5, 341, 2, em_x=True, em_y=True, W=1024, H=512, seed=21); pedra(F, 6, .5); r = np.random.default_rng(4); X, Y = np.meshgrid((np.arange(F.nx) + .5) / F.px, (F.ny - np.arange(F.ny) - .5) / F.py); pt = ruido(F.ny, F.nx, 9, 5, 2) * .0022 if not dentro else ruido(F.ny, F.nx, 3, 2, 2) * .0010 + ruido(F.ny, F.nx, 70, 2, 6) * .00022; cor = np.ones_like(F.z)
    for j in range(3):
        xs = np.array([(0, .95, 1.55), (.42, 1.02, 2.10), (.20, 1.30, 1.92)][j]); y0 = j * .5
        for a, b in zip(xs, np.append(xs[1:], xs[0] + 3.0)):
            u = (X - a) % 3.0; L = b - a; d = np.minimum(np.minimum(u, L - u), np.minimum(Y - y0, y0 + .5 - Y)); m = (u < L) & (Y >= y0) & (Y < y0 + .5); h = np.interp(d, [0, .005, .012, .042, .056], [-.012, -.004, 0, 0, .009]) + np.clip((d - .05) / .01, 0, 1) * pt; F.z = np.where(m, h, F.z).astype(np.float32); cor = np.where(m, 1 + r.uniform(-.075, .045), cor)
    F.c *= cor[..., None] * np.array([1.0, .995, .98]); fu = F.fundos(.012); F.c *= (1 - .42 * fu)[..., None]; F.gasta(k_po=.45, k_qu=.2); F.r = np.clip(F.r + .12, 0, 1); return dict(mapa=F.assa())


def liso():
    """The same marble with no joint: what is turned, a tread, the top of a base (its colour takes any tint)."""
    F = Folha(1.6, 1.6, 320, 2, em_x=True, em_y=True, W=512, H=512, seed=23); pedra(F, 4, .16); F.z = F.z * .3 + ruido(F.ny, F.nx, 5, 4, 5) * .00016 + ruido(F.ny, F.nx, 60, 3, 7) * .00016  # (as smooth as a painted wall is: deeper, a lamp beside it made an orange's peel of it)
    F.gasta(k_po=.3, k_qu=.1); F.r = np.clip(F.r + .12, .72, .9); return dict(mapa=F.assa())


def telha():
    """Roof tiles of fired clay: four pans and their covers across, three courses up; each a tone of its own, its lip over the one below."""
    F = Folha(1.68, 1.65, 305, 2, em_x=True, em_y=True, W=512, H=512, seed=22, cor='#a4583a', asp=.82); r = np.random.default_rng(9); X, Y = np.meshgrid((np.arange(F.nx) + .5) / F.px, (F.ny - np.arange(F.ny) - .5) / F.py); u = X % .42; v = Y % .55; ci, cj = (X // .42).astype(int) % 4, (Y // .55).astype(int) % 3; capa = u > .27; tons = r.uniform(.80, 1.16, (4, 3, 2)); quente = r.uniform(-.06, .06, (4, 3, 2)); t = tons[ci, cj, capa.astype(int)]; q = quente[ci, cj, capa.astype(int)]
    F.c = (F.c * t[..., None] * np.stack([1 + q, 1 + 0 * q, 1 - q], -1)).astype(np.float32); n = ruido(F.ny, F.nx, 34, 3, 4); F.c *= (1 + n * .20)[..., None]; F.z += np.where(capa, .010, 0) + .016 * (1 - v / .55) - np.clip(1 - np.minimum(np.abs(u - .27), np.minimum(u, .42 - u)) / .010, 0, 1) * .012 + n * .0012; som = np.exp(-(.55 - v) / .022) * .55; F.c *= (1 - som)[..., None]; F.z = F.z.astype(np.float32); li = np.clip(ruido(F.ny, F.nx, 50, 12, 4) - .75, 0, 1) * 1.2; F.pinta(np.clip(li, 0, .4), '#c9b48e', .7); F.gasta(k_po=.4, k_qu=.2); return dict(mapa=F.assa())


# ------------------------------ the door ------------------------------
def cara_leao():
    """A lion's head from the front, a ring in its jaws."""
    B = fg.Barro(); g = np.random.default_rng(3)
    for fila, (R, L, z, n) in enumerate(((.60, .42, -.10, 22), (.48, .36, .02, 18), (.38, .24, .10, 14))):
        for i in range(n): a = 2 * np.pi * (i + .5 * (fila % 2)) / n; p = lambda q, b, zz: (np.cos(a + b) * q, np.sin(a + b) * q * 1.02, zz); w = .5 * (1 if np.cos(a) > 0 else -1) * g.uniform(.5, 1.1); B.fio([p(R * .62, 0, z), p(R * .62 + L * .4, w * .10, z + .03), p(R * .62 + L * .75, w * .28, z), p(R * .62 + L, w * .55, z - .05)], [.050, .058, .044, .008], .010, 'juba')
    B.elip((0, .02, .16), (.36, .40, .30), 0, .05, 'cara'); B.elip((0, .22, .32), (.26, .14, .15), 0, .05, 'cara'); B.cap((0, .20, .42), (0, -.06, .56), .070, .085, .05, 'cara')
    for s in (-1, 1):
        B.elip((s * .115, -.13, .46), (.125, .095, .12), s * -.15, .03, 'cara'); B.elip((s * .165, .125, .37), (.075, .038, .06), s * -.25, .012, 'olho'); B.cap((s * .06, .205, .45), (s * .26, .235, .33), .036, .024, .02, 'cara'); B.elip((s * .24, -.03, .28), (.12, .13, .10), 0, .04, 'cara'); B.elip((s * .33, .33, .12), (.105, .12, .07), s * -.5, .02, 'cara')
        for k in range(3): B.tira((s * (.13 + k * .045), -.11 - .03 * k, .575 - k * .02), (.030, .007, .02), s * -.35, .006)
    B.elip((0, -.045, .63), (.075, .048, .045), 0, .015, 'cara'); B.tira((0, -.225, .50), (.15, .045, .10), 0, .03); B.elip((0, -.30, .36), (.13, .075, .13), 0, .03, 'cara'); return B


def porta():
    """One leaf of the bronze door, 1.2 × 4.2 m: five framed panels, bosses on the rails, the lion's head with its ring."""
    F = Folha(1.2, 4.2, 244, 3, em_x=False, W=292, H=1024, seed=31, cor=BRONZE, asp=.44); F.m[:] = 1.; n = ruido(F.ny, F.nx, 110, 3, 5); F.c *= (1 + n * .28)[..., None]; F.r = np.clip(F.r + n * .14, .2, 1); ou = lambda q, a, l, jeito='redondo': (F.poe(q, a, jeito, l, 'soma'), F.pinta(q, OURO, 1, OURO_ASP, 1))
    pain = [(.17, .92), (1.10, 1.86), (2.04, 2.62), (2.80, 3.40), (3.58, 4.05)]; F.z += .030
    for a, b in pain: q = F.mascara(lambda c, p: mo.ret(c, p, .15, a, 1.05, b)); d = F.dist(q); F.z -= np.interp(d, [0, .012, .020, .034, .050, .056], [0, .004, .016, .010, .026, .030]) * (q > .5); r_ = q * (d > .018) * (d < .032); F.pinta(r_, OURO, .85, OURO_ASP, 1)
    crav = F.mascara(lambda c, p: [mo.disco(c, p, x, y, .026) for y in (.085, 1.01, 1.95, 2.71, 3.49, 4.125) for x in np.linspace(.09, 1.11, 7)] + [mo.disco(c, p, x, y, .020) for a, b in pain for y in np.linspace(a + .10, b - .10, 4) for x in (.075, 1.125)]); ou(crav, .026, .026)
    # below: the meander round a rosette; then the palmettes; the lion; the laurel; the lotus
    for (a, b), R in ((pain[0], .24), (pain[1], .0)):
        y = (a + b) / 2
        if R:
            for par, al in ((0, .012), (1, .020), (2, .030)): q = F.mascara(lambda c, p: mo.roseta(c, p, .6, y, R, 10, 0, par)); F.poe(q, al, 'folha' if par < 2 else 'redondo', .03, 'soma'); (F.pinta(q, OURO, 1, OURO_ASP, 1) if par == 2 else F.pinta(q, '#a87443', .8, .38))
            for sx in (-1, 1):
                for sy in (-1, 1): q = F.mascara(lambda c, p: mo.palmeta(c, p, .6 + sx * .30, y + sy * .255, .13, 7, np.arctan2(sy, sx) - np.pi / 2)); F.poe(q, .014, 'redondo', .010, 'soma'); F.pinta(q, '#a87443', .8, .38)
        else:
            for s, yy in ((1, a + .10), (-1, b - .10)):
                for par in (0, 1): q = F.mascara(lambda c, p: mo.palmeta(c, p, .6, yy, .29, 11, 0 if s > 0 else np.pi, 2.3, .9, .17, par)); F.poe(q, .014 + .010 * par, 'redondo', .016, 'soma'); F.pinta(q, '#a87443', .8, .38)
                ou(F.mascara(lambda c, p: mo.palmeta(c, p, .6, yy, .29, 11, 0 if s > 0 else np.pi, 2.3, .9, .17, 2)), .030, .02)
                for t in (-1, 1): S_ = mo.espiral(.6 + t * .27, yy + s * .035, .075, .014, 0 if t > 0 else np.pi, 1.7 * t * s); ou(F.mascara(lambda c, p: c.drawPath(mo.fita(S_, [.026, .014]), p)), .016, .010)
    a, b = pain[2]; y = (a + b) / 2 + .045; ou(F.mascara(lambda c, p: [c.drawPath(mo.fita(mo.espiral(.6 + t * .325, (a + b) / 2 + u * .165, .055, .012, 0 if t > 0 else np.pi, 1.6 * t * u), [.018, .010]), p) for t in (-1, 1) for u in (-1, 1)]), .012, .008)
    e = .275; P = fg.molda(cara_leao(), F.px * e); fg.Cena(F).por(P, .6, y, e, .085, .010, {'juba': ('#d9a552', 1, .36, 1), 'olho': ('#2a1a10', .9, .3, 0), '*': (OURO, 1, .34, 1)}, ref=np.percentile(P.h[P.m], 99))
    anel = F.mascara(lambda c, p: c.drawPath(mo.fita(mo.espiral(.6, y - .145, .100, .0999, 0, 1.0), .024, (0, 0)), p)); anel *= (((F.ny - np.arange(F.ny) - .5) / F.py)[:, None] < y - .068); F.poe(anel, .030, 'redondo', .014, 'soma'); F.pinta(anel, OURO, 1, .3, 1)
    a, b = pain[3]; y = (a + b) / 2
    for par, cor in ((0, '#a87443'), (1, '#7d5634'), (2, OURO)): L_ = [mo.bez((.6 + s * .02, a + .09), (.6 + s * .33, a + .10), (.6 + s * .34, b - .16), (.6 + s * .10, b - .08), 50) for s in (-1, 1)]; q = F.mascara(lambda c, p: [mo.louro(c, p, l, .125, None, par) for l in L_]); F.poe(q, .014, 'folha' if par == 0 else 'redondo', .012, 'soma'); F.pinta(q, cor, .85, .38 if par < 2 else OURO_ASP)
    ou(F.mascara(lambda c, p: mo.sol(c, p, .6, y, .085) if False else mo.roseta(c, p, .6, y, .10, 8)), .020, .016); a, b = pain[4]
    for x in (.33, .6, .87):
        for par in (0, 1): q = F.mascara(lambda c, p: mo.lotus(c, p, x, a + .09, .27 if x == .6 else .24, 0, par)); F.poe(q, .016, 'redondo', .014, 'soma'); F.pinta(q, '#a87443' if par else OURO, .85, .38)
    fu = F.fundos(.02); F.c *= (1 - .66 * fu)[..., None]; F.r = np.clip(F.r + fu * .3, 0, 1); qu = F.quinas(.006) * .5; F.c = F.c + (np.minimum(F.c * 1.7, 1) - F.c) * qu[..., None]; F.pinta(np.clip(fu * 1.2 - .55, 0, .4), '#4f6f5c', .5); mp = mapas(F, .012); uv = (0.5 / 1024, .5 / 1024, 291.5 / 1024, 1 - .5 / 1024); A = pano_(F, .010, .020, uv, None, 4600); return dict(mapa=mp, modelos={'porta-folha': [A, longe(A, 700)]})


# ------------------------------ the lion that keeps the steps ------------------------------
def barro_leao():
    """Couched, his head up, his paws stretched before him, the tail laid round his flank: 1.9 m of marble on its own plinth. (prims of the body, of the mane)"""
    from forma import Ellipsoid, RoundCone, RBox, Tubo, u, tira, rot_x, rot_y, rot_z
    E = lambda c, r, k=.05, R=None: u(Ellipsoid(c, r, R), k); C = lambda a, b, ra, rb, k=.05: u(RoundCone(a, b, ra, rb), k); g = np.random.default_rng(4); B = []; J = []
    B += [E((0, .42, -.15), (.245, .275, .62)), E((0, .53, .32), (.250, .36, .29), .08), E((0, .44, -.62), (.275, .285, .31), .08), E((0, .66, -.62), (.12, .08, .20), .08), E((0, .30, -.20), (.24, .18, .52), .06)]
    for s in (-1, 1):
        B += [E((s * .285, .37, -.56), (.125, .265, .315), .045, rot_x(.25)), E((s * .345, .24, -.36), (.075, .13, .13), .04), C((s * .365, .17, -.74), (s * .385, .155, -.26), .085, .058, .03), E((s * .385, .155, -.16), (.078, .060, .115), .03)]
        B += [E((s * .215, .47, .31), (.105, .27, .20), .05, rot_x(-.25)), C((s * .245, .36, .30), (s * .255, .205, .12), .105, .085, .04), C((s * .255, .195, .14), (s * .235, .170, .70), .086, .064, .035), E((s * .232, .160, .775), (.086, .063, .105), .025)]
        for i, x in enumerate((-.055, -.019, .019, .055)):  # (the toes and their claws)
            z = .845 - abs(x) * .35; B += [E((s * .232 + x, .148, z), (.0235, .036, .050), .010), C((s * .232 + x, .150, z + .040), (s * .232 + x, .122, z + .066), .010, .004, .003)]; z = -.075 - abs(x) * .35; B += [E((s * .385 + x * .9, .145, z), (.021, .033, .046), .010)]
        for i in range(5): B += [C((s * .205, .60 - .02 * i, .02 - i * .085), (s * .240, .36, .06 - i * .095), .014, .018, .04)]  # (the ribs)
        B += [C((s * .24, .52, -.40), (s * .20, .30, -.20), .03, .02, .05)]
    # the head
    e = 1.10; o = np.array([0, .985, .52]); H = lambda x, y, z: tuple(o + np.array([x, y, z]) * e); R_ = lambda *r: tuple(np.array(r) * e)
    B += [C((0, .62, .26), (0, .93, .46), .235, .175, .08), E(H(0, .01, .02), R_(.150, .145, .165), .04), E(H(0, .075, .09), R_(.115, .060, .095), .04), C(H(0, .034, .120), H(0, -.018, .262), .056 * e, .062 * e, .035), E(H(0, -.108, .165), R_(.080, .052, .105), .025), E(H(0, -.004, .305), R_(.050, .030, .026), .012), E(H(0, .150, -.02), R_(.10, .05, .10), .05)]
    for s in (-1, 1):
        B += [E(H(s * .050, -.055, .232), R_(.064, .050, .072), .022, rot_y(s * .2)), E(H(s * .095, -.045, .07), R_(.062, .080, .085), .04), C(H(s * .026, .082, .172), H(s * .118, .074, .112), .025 * e, .018 * e, .018), E(H(s * .062, .040, .146), R_(.026, .018, .020), .006), E(H(s * .132, .112, .010), R_(.044, .048, .022), .016, rot_z(-s * .7))]
        B += [tira(Ellipsoid(H(s * .132, .114, .036), R_(.024, .030, .014), rot_z(-s * .7)), .010), tira(Tubo([H(0, -.080, .310), H(s * .050, -.090, .288), H(s * .095, -.076, .205), H(s * .108, -.055, .130)], [.008, .011, .011, .004]), .008), tira(Tubo([H(s * .022, -.016, .330), H(s * .034, -.012, .308)], [.007, .003]), .004)]
        for k in range(3): B += [tira(Tubo([H(s * (.044 + .018 * k), -.044 - .012 * k, .302 - .012 * k), H(s * (.084 + .014 * k), -.042 - .013 * k, .262 - .018 * k)], [.0035, .0025]), .004)]
        B += [tira(Ellipsoid(H(s * .066, .040, .172), R_(.040, .022, .030), rot_y(s * .45)), .008), E(H(s * .064, .038, .146), R_(.027, .019, .021), .002), C(H(s * .022, .070, .190), H(s * .110, .072, .128), .018 * e, .012 * e, .010)]  # (the socket, the eye in it, the brow over it)
    B += [tira(Tubo([H(-.030, -.012, .322), H(0, -.030, .334), H(.030, -.012, .322)], [.005, .006, .005]), .004), tira(Tubo([H(0, -.030, .334), H(0, -.078, .316)], [.005, .006]), .004)]  # (under the nose)
    # the mane: rings of flames from round the face to the withers and the breast, each lying over the one behind
    eixo0, eixo1 = np.array([0, .98, .50]), np.array([0, .62, .10])
    for fila in range(6):  # (the first a crown standing round the face)
        t = max(0, fila - 1) / 4; c = eixo0 * (1 - t) + eixo1 * t; Rr = (.165 + .085 * t, .185 + .115 * t); n = 15 + fila * 2; fr = f.nrm(eixo0 - eixo1); coroa = fila == 0; c = c + (fr * .045 if coroa else 0)
        lado = np.array([1., 0, 0]); alto = np.cross(fr, lado)
        for i in range(n):
            a = 2 * np.pi * (i + .5 * (fila % 2)) / n + g.uniform(-.06, .06); d = lado * np.cos(a) + alto * np.sin(a); p = c + lado * np.cos(a) * Rr[0] + alto * np.sin(a) * Rr[1]; desce = max(0, -d[1]); L = (.17 + .05 * t + .13 * desce * (1 - .3 * t)) * g.uniform(.88, 1.14); vira = g.uniform(-.35, .35) + (.25 if i % 2 else -.25); tan = np.cross(fr, d); Q = [p - fr * .0]
            v = f.nrm(d * (1.25 if coroa else .75) - fr * ((.35 if coroa else .75) - (.0 if coroa else .55) * desce) + np.array([0, -.35, 0]) * (1 - .4 * abs(d[1])))
            for s_ in range(6): w = s_ / 5; Q.append(Q[-1] + f.nrm(v + tan * vira * np.sin(w * 3.2) * 1.0 - d * w * .55 + np.array([0, -.3 * w, 0])) * L / 6)
            J.append(u(Tubo(np.array(Q), np.array([.030, .036, .037, .032, .025, .015, .005]) * (1 + .12 * t)), .010))
    for i in range(7): x = (i - 3) * .048; J.append(u(Tubo(np.array([(x, .74 - abs(x) * .4, .545), (x * 1.2 + .010, .66, .600), (x * 1.3 - .012, .57, .605), (x * 1.1 + .008, .49, .585), (x, .43 + abs(x) * .3, .565)]), [.030, .037, .034, .024, .006]), .010))  # (the breast's locks)
    c = np.array([(0, .50, -.90), (.16, .36, -.98), (.36, .17, -.93), (.475, .145, -.70), (.485, .145, -.42), (.47, .15, -.22)]); B += [u(Tubo(f.suave(c, 22), np.linspace(.050, .030, 22)), .03)]
    for i in range(6): a = -.6 + i * .24; J.append(u(Tubo(np.array([(.47, .15, -.24), (.47 + a * .03, .165 + .012 * (i % 2), -.16), (.465 + a * .055, .160 + .014 * (i % 2), -.08), (.455 + a * .03, .150, .0)]), [.026, .034, .026, .005]), .010))
    P = [u(RBox((0, .045, -.05), (.50, .036, .925), .010), .0)]; return P, B, J


def leao():
    from tinta import Tela, marmore as _mar, ouro as _our, tinta_terra
    import tinta as t, ver as w
    P, B, J = barro_leao(); corpo = B + J; h = float(os.environ.get('PASSO', .0075)); t0 = time.time(); m = f.barro(corpo + P, h); V = m.V; m.marca(juba=f.perto(J, V, .012), base=1 - f.perto(corpo, V, .02)); print('  barro', len(m.F), '%.0f s' % (time.time() - t0), flush=True)
    if '--argila' in sys.argv: w.argila(os.path.join(DIR, 'leao-argila.png'), m); sys.exit()
    leve = f.decima(m, 6400, uv=True, angulo=60); pc = [f.Peca('leao', m, leve, gaiola=.022, id=1)]; dens = f.empacota(pc, 1024, 4, (300 / 1024, 0, 1, 1)); M_ = f.grava(pc, 1024, ('juba', 'base'), ao=14, ao_longe=.8, ao_perto=.05); print('  gravado %.0f s' % (time.time() - t0), flush=True)
    T = Tela(M_, dens if np.isscalar(dens) else 500); T.poe(_mar(T, MARMORE, '#a79c8d', .5, .35, .34)); T.poe((lin(hexa('#ead9b6')) * np.ones_like(T.P), .55, 0., 0.), .45 * (1 - T['base'])); T.poe((lin(hexa('#b8803a')) * (1 + (t.ruido(T.P, .03, 4, 3)[..., None] - .5) * .35), .62, 0., 0.), T['juba'] * (.62 + .30 * t.ruido(T.P, .10, 6, 3)))  # (the earth paint of a beast left out in the weather: a warm coat, the mane in ochre, worn thin at the edges); T.suja('#4a3b2a', .75, .15, longe=.5); T.gasta(.5, 1.25)
    e, o3 = 1.10, np.array([0, .985, .52]); X = (T.P - o3) / e; X[..., 0] = np.abs(X[..., 0]); bola = lambda c, r: np.sqrt((((X - np.array(c)) / np.array(r)) ** 2).sum(-1)); sem = 1 - T['juba']  # (the face as it was painted: the eye's dark line, its gold, the nose)
    T.poe((lin(hexa('#2b1d16')), .6, 0., 0.), t.passo(1.25, .95, bola((.066, .040, .160), (.046, .027, .036))) * .85 * sem); T.poe((lin(hexa('#d9a845')), .35, 0., 0.), t.passo(1.1, .85, bola((.064, .038, .164), (.021, .014, .020))) * sem); T.poe((lin(hexa('#1a1210')), .3, 0., 0.), t.passo(1.1, .8, bola((.064, .038, .168), (.008, .011, .016))) * sem); T.poe((lin(hexa('#5b3a30')), .5, 0., 0.), t.passo(1.1, .8, bola((0, -.002, .322), (.040, .024, .026))) * .7 * sem)
    chuva = t.passo(.5, .75, t.ruido(T.P * [1, .25, 1], .05, 9, 4)) * (1 - T['juba'] * .5); T.cor = T.cor * (1 - .13 * chuva[..., None]); a, n, o = T.fim(); l = f.lods(pc, None, .12); w.folha(os.path.join(DIR, 'leao-ver.png'), l[0], a, n, o, legenda='leao')
    return dict(mapa=[x[:, 300:] for x in (a, n, o)], lods=l)


def magro(d, nome=None, alvo=5900, leao=False):
    """The first level brought to its ceiling with its drawing kept; the lion's second level from a coarse clay (his mane does not come down by halves)."""
    L = d['lods'] if leao else d['modelos'][nome]; V, N, U, T = L[0]; a = f.fecha_normais(f.decima(f.Malha(V, T, uv=U), alvo, uv='mantem'), 60); L[0] = (a.V, a.N, a.uv, a.tri())
    if leao: from scipy.spatial import cKDTree; P, B, J = barro_leao(); b = f.fecha_normais(f.decima(f.barro(B + J + P, .034), 1000, uv=False), 70); L[1] = (b.V, b.N, np.asarray(U)[cKDTree(V).query(b.V)[1]], b.tri())
    return d


FAZ = dict(ouro=ouro_, bloco=bloco, muro=lambda: bloco(True), liso=liso, telha=telha, porta=porta, metopas=metopas, timpano=lambda: magro(timpano(), 'timpano'), leao=lambda: magro(leao(), alvo=5200, leao=True))


def leves(a, n, o, sn=.7, so=1.3):
    """The grain a file cannot afford taken out of the relief and of the shadows: a third of the weight, nothing that the eye finds at a pace."""
    from scipy.ndimage import gaussian_filter as g; from pacote import vetores; n = vetores(n); q = np.stack([g(n[..., i], sn) for i in range(3)], -1); q /= np.maximum(np.linalg.norm(q, axis=-1, keepdims=True), 1e-6)
    return a, q, np.stack([g(np.asarray(o, np.float32)[..., i], s_) for i, s_ in enumerate((so, so, .5))], -1)


def monta(P):
    d = {k: pickle.load(open(os.path.join(DIR, k + '.pkl'), 'rb')) for k in FAZ if os.path.exists(os.path.join(DIR, k + '.pkl'))}; A = np.zeros((H, W, 3), np.float32) + .5; N = np.zeros((H, W, 3), np.float32) + [0, 0, 1]; O = np.zeros((H, W, 3), np.float32) + [1, .6, 0]; mapa = {}
    for k, q in d.items():
        mapa.update(q.get('mapas', {}))
        if k == 'timpano': mapa['timpano'] = q['mapa']
    tr = [np.concatenate([mapa[k][i] for k in ('gola', 'beiral')]) for i in range(3)]; P.tex('faixa-fora', *leves(*tr), heroi=True, q=dict(a=74, n=55, o=45)); P.trim('gola', 'faixa-fora', (.5, 1), .405, 3.2); P.trim('beiral', 'faixa-fora', (0, .5), .405, 3.2)
    for n, m in mapa.items():
        if n not in LUG: continue
        x, y, w, h = LUG[n]; g = np.s_[y:y + h, x:x + w]; A[g], N[g], O[g] = m
    P.tex('fora', *leves(A, N, O), heroi=True, q=dict(a=70, n=44, o=34))
    for k in ('ouro', 'metopas', 'timpano'):
        for n, l in d.get(k, {}).get('modelos', {}).items(): P.modelo(n, 'fora', l)
    for n, q in (('bloco', dict(a=74, n=46, o=38)), ('muro', dict(a=60, n=32, o=26)), ('liso', dict(a=70, n=42, o=34)), ('telha', dict(a=70, n=48, o=38))):
        if n in d: P.tex(n, *leves(*d[n]['mapa']), q=q)
    if 'bloco' in d: P.tile('bloco', 'bloco', (3.0, 1.5))
    if 'muro' in d: P.tile('muro', 'muro', (3.0, 1.5))
    if 'liso' in d: P.tile('liso', 'liso', (1.6, 1.6))
    if 'telha' in d: P.tile('telha', 'telha', (1.68, 1.65))
    g = [np.zeros((1024, 1024, 3), np.float32) + c for c in ([.5, .4, .3], [0, 0, 1], [1, .6, 0])]
    if 'porta' in d:
        for a, b in zip(g, d['porta']['mapa']): a[:, :292] = b
        for n, l in d['porta']['modelos'].items(): P.modelo(n, 'guarda', l)
    if 'leao' in d:
        for a, b in zip(g, d['leao']['mapa']): a[:, 300:] = b
        P.modelo('leao', 'guarda', d['leao']['lods'])
    P.tex('guarda', *leves(*g, 1.0, 1.8), heroi=True, q=dict(a=66, n=42, o=32))


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]; os.makedirs(DIR, exist_ok=True); leva = '--grava' in sys.argv or '--pesa' in sys.argv
    for nome in args or ([] if leva else list(FAZ)):
        t = time.time(); d = FAZ[nome](); pickle.dump(d, open(os.path.join(DIR, nome + '.pkl'), 'wb')); print('%s: %.0f s' % (nome, time.time() - t), {k: [len(l[3]) for l in v] for k, v in d.get('modelos', {}).items()}, flush=True)
        for k, v in ([(nome, d['mapa'])] if 'mapa' in d else list(d.get('mapas', {}).items())): ver(v, os.path.join(DIR, k + '.png'))
    if leva: P = Pacote('grego'); monta(P); P.grava(sufixo='-3', pasta=None if '--grava' in sys.argv else DIR)
