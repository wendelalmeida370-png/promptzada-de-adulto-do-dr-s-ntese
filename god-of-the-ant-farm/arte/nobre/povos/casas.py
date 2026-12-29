# casas: the one great piece of each people's house (planos/interiores-3-onda-b.md §2, §5.2; the front B5, D-1543) — the Roman's painted altar over the fire, the
# Greek's round hearth and the black cups, the Egyptian's bed that is an altar, with the niche of those who were, the Aztec's three stones and the little altar of
# steps with a small one for each child, the northerner's two carved posts, the wall and the platform of the first cities. POOR pieces, by the palaces' hand: lime,
# clay, wood, soot, a colour made of earth. No gold, no mosaic, no polished stone; no skull, no bone, no captive (rule 982); nothing written.
# Each people's pack is js/nobre-<povo>-casa.js, a group that comes alone (D-1540): a house asks for it and for nothing else of its people. Its models are drawn
# by js/casa-assina.js in the place of the workshop's own (arte/blender/moveis_povo.py), in the same box, foot and front (+Z). The bench: obra.py.
#   VENV/bin/python casas.py <povo> [modelo …] ver [FOLHA.png]     the models of a people on a sheet (NOBRE_RASCUNHO: at half its pictures' samples, quick)
#   VENV/bin/python casas.py <povo> tinta FOLHA.png                its pictures alone
#   VENV/bin/python casas.py <povo> | todos                        the pack
import math, os, sys, time
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.dirname(AQUI)]
import obra as ob, motivos as mo, pacote
from obra import (Atlas, Mural, cal, barro, lenho, recorte, cola, pintado, mat, move, placa, bloco, torno, varre, bola, figura, rede, veste, lin, hexa, ruido, borra,
                  CAL, BARRO, ALMAGRE, OCRE, FULIGEM, AZUL, VERDE, OSSO, F32, TAU)
PI = math.pi; S2 = (-1, 1); RAPIDO = bool(os.environ.get('NOBRE_RASCUNHO')); SS = 1 if RAPIDO else 2
RASC = os.environ.get('NOBRE_RASCUNHO') or os.path.join(os.environ.get('TMPDIR', '/tmp'), 'nobre-casas')
def T(M, fn, cor, k=1.0, seco=.20): return M.tinta(M.mascara(fn), cor, k, seco)
def menos(a, b): return np.clip(a - b, 0, 1)
def tuf(pts, w, n=10): return lambda c, p: c.drawPath(mo.fita(mo.curva(np.asarray(pts, float), n), w), p)   # (a stroke through points, w its widths)
def cheio(pts, n=8): return lambda c, p: c.drawPath(mo.via(mo.curva(np.asarray(pts, float), n, True), True), p)
def varios(*f): return lambda c, p: [q(c, p) for q in f]


# =============================== ROMANO: the altar over the fire ===============================
# Four painters went round the city's streets with the same three pots; one knows two serpents face to face, another the one that winds round the altar. The Genius has
# the age of the master of the house: his head is a small painting of its own, laid over the first, black, grey or white (D-1543).
LAR = (1.084, .984)
MAOS = (dict(cor='#e9dfca', arcos=3, serpes='frente', oferta='ovos', lares=('rubro', 'verde'), grama=26, seed=41), dict(cor='#e7dabd', arcos=5, serpes='volta', oferta='pinha', lares=('ocre', 'ocre'), grama=34, seed=48),
        dict(cor='#ebe3d0', arcos=5, serpes='frente', oferta='pinha', lares=('verde', 'rubro'), grama=18, seed=55), dict(cor='#e3d5ba', arcos=3, serpes='volta', oferta='ovos', lares=('rubro', 'ocre'), grama=30, seed=62))
PELOS = ('preto', 'cinza', 'branco')
def _tintas():
    import cortejo as co
    return dict(co.TINTAS, pele='#ab7048', panos=dict(toga=('#d3bb93', .95), marfim=('#f4ecda', .92), rubro=(ALMAGRE, .95), ocre=('#c8923f', .95), verde=('#7d8a55', .95), mar=('#8f9a78', .9)), cabelos=dict(co.TINTAS['cabelos'], preto=('#33261f', '#17100c', '#5a4638'), cinza=('#9a9084', '#5e564d', '#cfc6b8'), branco=('#efe8da', '#b3a895', '#ffffff')))


def _serpe(M, L, larg, cor, ventre, escura, cab, s_):
    """A garden serpent along a line: its belly lighter, its back barred, a crest, a beard, a forked tongue. s_: the side its head looks to."""
    P = mo.curva(np.asarray(L, float), 16); W = np.array([.004, .020, .030, .036, .038, .036, .031, .026, .022, .015]) * larg; k = larg
    M.tinta(M.mascara(lambda c, p: c.drawPath(mo.fita(P, W + .010 * k), p)), escura, .75, .25); M.tinta(M.mascara(lambda c, p: c.drawPath(mo.fita(P, W), p)), cor, 1, .15)
    q = M.mascara(lambda c, p: c.drawPath(mo.fita(P + [0, -.0045 * k], W * .42), p)); M.tinta(q, ventre, .9, .25)
    n = len(P); passo = max(2, int(n / 46)); T(M, lambda c, p: [c.drawPath(mo.fita([P[i] + (P[i + 1] - P[i]) * 0 + np.array([-(P[i + 1] - P[i])[1], (P[i + 1] - P[i])[0]]) / max(np.hypot(*(P[i + 1] - P[i])), 1e-6) * W0, P[i]], [.0035 * k, .0055 * k]), p) for i in range(int(n * .12), int(n * .93), passo) for W0 in [np.interp(i / n, np.linspace(0, 1, len(W)), W) * .46]], escura, .85)
    x, y = P[-1]; e = .021 * k; T(M, lambda c, p: mo.oval(c, p, x + s_ * .006 * k, y + .002 * k, e * 1.22, e * .80, s_ * .25), escura, .8); T(M, lambda c, p: mo.oval(c, p, x + s_ * .006 * k, y + .002 * k, e * 1.05, e * .64, s_ * .25), cor, 1, .1)
    T(M, lambda c, p: mo.disco(c, p, x + s_ * .008 * k, y + .008 * k, .0046 * k), OSSO); T(M, lambda c, p: mo.disco(c, p, x + s_ * .0095 * k, y + .008 * k, .0024 * k), '#17100c')
    T(M, lambda c, p: [c.drawPath(mo.fita(mo.bez((x - s_ * (.004 + .008 * i) * k, y + .014 * k), (x - s_ * (.004 + .009 * i) * k, y + .028 * k), (x - s_ * (.010 + .010 * i) * k, y + .036 * k), (x - s_ * (.017 + .011 * i) * k, y + (.040 - .004 * i) * k), 8), [.0085 * k, .0065 * k, .0012 * k]), p) for i in range(3)], '#a3392c')
    T(M, lambda c, p: [c.drawPath(mo.fita([(x + s_ * .026 * k, y - .001 * k), (x + s_ * .046 * k, y + (j - .5) * .013 * k)], [.0030 * k, .0010 * k]), p) for j in (0, 1)], '#a3392c'); T(M, lambda c, p: c.drawPath(mo.fita(mo.bez((x + s_ * .012 * k, y - .013 * k), (x + s_ * .013 * k, y - .022 * k), (x + s_ * .010 * k, y - .029 * k), (x + s_ * .006 * k, y - .033 * k), 8), [.007 * k, .005 * k, .001 * k]), p), '#a3392c')


def _altar_pintado(M, x, y0, h, larg, oferta, seed):
    r = np.random.default_rng(seed); a, b = larg / 2, y0 + h
    q = varios(lambda c, p: mo.ret(c, p, x - a - .012, y0, x + a + .012, y0 + .018), lambda c, p: mo.ret(c, p, x - a, y0, x + a, b), lambda c, p: mo.ret(c, p, x - a - .016, b - .016, x + a + .016, b + .008)); T(M, q, '#d8b676', 1, .15)
    # (veined with a feather, as if it were marble: everybody in the street knows it is not)
    T(M, lambda c, p: [c.drawPath(mo.fita(mo.curva([(x - a + .004, y0 + .03 + i * h / 5.4), (x - a * .3, y0 + .045 + i * h / 5.4 + r.uniform(-.01, .01)), (x + a * .3, y0 + .03 + i * h / 5.4 + r.uniform(-.012, .012)), (x + a - .004, y0 + .05 + i * h / 5.4)], 8), [.002, .0045, .002, .0035]), p) for i in range(4)], '#a3552f', .75, .4)
    T(M, lambda c, p: [mo.ret(c, p, x - a - .012, y0, x - a - .009, y0 + .018), mo.ret(c, p, x + a - .010, y0 + .02, x + a, b - .018)], '#8a6a3a', .6); T(M, lambda c, p: [mo.ret(c, p, x - a - .016, b - .019, x + a + .016, b - .015), mo.ret(c, p, x - a, y0 + .018, x + a, y0 + .021)], '#7d4a2a', .8)
    if oferta == 'ovos':
        for dx, k in ((-.024, 1), (.024, 1), (0, 1.12)): T(M, lambda c, p: mo.oval(c, p, x + dx, b + .008 + .017 * k, .0155 * k, .0205 * k), '#8a6a3a', .8); T(M, lambda c, p: mo.oval(c, p, x + dx, b + .008 + .017 * k, .0130 * k, .0180 * k), OSSO, 1, .08)
    else:
        T(M, lambda c, p: mo.oval(c, p, x, b + .036, .024, .034), '#4f3018'); T(M, lambda c, p: [mo.oval(c, p, x + ((j + .5 * (i % 2)) - 1.25) * .0145 * math.cos((i - 2.2) * .42), b + .014 + i * .0105, .0062, .0048) for i in range(5) for j in range(3 if i < 4 else 2)], '#b07a3c'); T(M, lambda c, p: [c.drawPath(mo.fita([(x + s * .015, b + .010), (x + s * .052, b + .016)], [.006, .001]), p) for s in S2], '#6d7a4c')


def lararo(i):
    """One painter's altar on the old lime: below, the serpents of the place come to the offering; above, the Genius in his toga between the two Lares who dance."""
    import cortejo as co, figura as fg, gente as ge
    from relevo import figuras
    q = MAOS[i]; W, H = LAR; M = cal(W, H, 512, q['seed'], q['cor'], .55, .7, SS, .16, False); z0 = M.z.copy(); M.z[:] = 0; r = np.random.default_rng(q['seed']); PAN = _tintas(); xc = W / 2
    # the frame: a broad line of madder, a thin one of ochre inside it, the ground between the two scenes
    f = lambda e, y0, y1: M.mascara(lambda c, p: mo.ret(c, p, e, y0, W - e, y1)); M.tinta(menos(f(.040, .092, H - .030), f(.056, .108, H - .046)), ALMAGRE, 1, .25); M.tinta(menos(f(.066, .118, H - .056), f(.0705, .1225, H - .0605)), '#c08c42', .9, .35); y1, y2 = .118, .386
    M.tinta(M.mascara(lambda c, p: mo.ret(c, p, .072, y1, W - .072, y1 + .030)), '#9a8a4e', .55, .5); M.risco([(.072, y2 - .006), (.40, y2 - .009), (.74, y2 - .004), (W - .072, y2 - .007)], [.007, .010, .008, .010], ALMAGRE, .95)
    # the garden
    def mato(n, k, sd):
        g = np.random.default_rng(sd)
        for cr in ('#56683f', '#7f8d4f', '#93884a'): X = g.uniform(.085, W - .085, n); T(M, lambda c, p: [c.drawPath(mo.fita(mo.bez((x, y1 + .004), (x + d * .2, y1 + h * .35), (x + d * .7, y1 + h * .8), (x + d, y1 + h), 9), [.0065, .0085, .0012]), p) for x, d, h in zip(X, g.uniform(-.035, .035, n), g.uniform(.04, .13, n) * k)], cr, .82, .35)
    mato(q['grama'], 1.0, q['seed'] + 1)
    if q['serpes'] == 'frente':
        _altar_pintado(M, xc, y1 + .004, .118, .088, q['oferta'], q['seed'] + 2); e = .016 * (i % 3)
        for s_ in S2: _serpe(M, [(xc + s_ * .440, y1 + .030), (xc + s_ * .405, y1 + .105 + e), (xc + s_ * .350, y1 + .075), (xc + s_ * .300, y1 + .022), (xc + s_ * .240, y1 + .075), (xc + s_ * .215, y1 + .140), (xc + s_ * .165, y1 + .180 + e * .5), (xc + s_ * .118, y1 + .172)], 1.08, '#5a6b3f' if s_ < 0 else '#96622c', '#d9b45f', '#2c2a18' if s_ < 0 else '#4f2c14', 0, -s_)
    else:
        _serpe(M, [(xc - .440, y1 + .040), (xc - .400, y1 + .125), (xc - .335, y1 + .100), (xc - .285, y1 + .030), (xc - .215, y1 + .040), (xc - .165, y1 + .120), (xc - .090, y1 + .085), (xc + .060, y1 + .040), (xc + .165, y1 + .055), (xc + .205, y1 + .125), (xc + .165, y1 + .188), (xc + .100, y1 + .196)], 1.18, '#8a5a2a' if i == 1 else '#5a6b3f', '#dcb765', '#47280f' if i == 1 else '#29290f', 0, -1)
        _altar_pintado(M, xc, y1 + .004, .128, .096, q['oferta'], q['seed'] + 2)
        for x, d in ((.86, 1), (.905, -1), (.945, 1)): T(M, tuf([(x, y1), (x + .008 * d, y1 + .09), (x + .02 * d, y1 + .17)], [.004, .003, .002]), '#6d7a4c'); T(M, lambda c, p: [mo.disco(c, p, x + .02 * d + a, y1 + .175 + b, .009) for a, b in ((0, 0), (.011, .008), (-.010, .009))], '#a3392c')
    mato(q['grama'] // 2, .55, q['seed'] + 3)
    # the garlands, and petals falling
    n = q['arcos']; X = np.linspace(.095, W - .095, n + 1); ya = H - .078; cai = .062 if n == 3 else .046; w = .034 if n == 3 else .028
    for j in range(n):
        for parte, cr in ((0, '#5f6d3c'), (1, '#808c4c'), (2, '#a3392c')): T(M, lambda c, p: mo.guirlanda(c, p, X[j], X[j + 1], ya, cai, w, parte, np.random.default_rng(q['seed'] + j)), cr, .95, .2)
    for x in X: T(M, tuf([(x, ya + .004), (x + .006, ya - .025), (x - .005, ya - .050), (x + .004, ya - .072)], [.008, .010, .006, .011]), ALMAGRE); T(M, lambda c, p: mo.disco(c, p, x, ya + .002, .0085), ALMAGRE)
    T(M, lambda c, p: [mo.oval(c, p, r.uniform(.09, W - .09), r.uniform(y2 + .03, ya - .10), .0052, .0032, r.uniform(0, 3)) for _ in range(46)], '#a3392c', .85); T(M, lambda c, p: [mo.oval(c, p, r.uniform(.09, W - .09), r.uniform(y2 + .03, ya - .10), .0050, .0024, r.uniform(0, 3)) for _ in range(30)], '#7f8d4f', .8)
    # the three: bodies of the game's own, dressed by the brush (relevo.figuras, gente.vulto)
    danca = dict(shRp=-2.70, elR=.75, shLp=.30, elL=.95, hipL=-.42, knL=.62, hipR=.38, knR=.55, lean=.05, neck=.12, grip=1, gripL=1); quieto = dict(shRp=-.95, elR=.65, shLp=-.35, elL=1.20, neck=-.04, grip=1, gripL=1); nua = np.broadcast_to(lin(hexa(q['cor'])), M.c.shape).copy()
    Fs = figuras([dict(id='l', gente='idle', t=.3, sp=0, fem=0, chao=0, pose=danca), dict(id='g', gente='idle', t=.6, sp=0, fem=0, chao=0, pose=quieto)], os.path.join(RASC, 'g-lar')); C = fg.Cena(M, nua); e = .212; chao = y2 + .012; cab = None
    for s_, k, g in ((-1, 'l', dict(cor=q['lares'][0], cinto='marfim', capa='marfim', pelo='castanho', cab=dict(cabelo='crespo', fita=1), ouro=0)), (1, 'l', dict(cor=q['lares'][1], cinto='marfim', capa='marfim', pelo='castanho', cab=dict(cabelo='crespo', fita=1), ouro=0)), (0, 'g', dict(cor='toga', cor3='rubro', cinto='rubro', cab=dict(cabelo='curto', barba=.30)))):
        vs = [co.T_(ate=.50, seed=4 + i, manga=.36), co.K_(vento=.12, comp=.42, largo=.30, seed=5)] if s_ else [co.T_(ate=.92, seed=5), co.M_(seed=3)]; ee = e * (1.0 if s_ else 1.10); x = xc + s_ * .318; vira = s_ > 0
        V, J = ge.vulto(Fs[k], M.px * ee, vs, (0, 0), 0., 1., 'tres', vira); y = chao - V.y0 * ee - .02 * ee; T(M, lambda c, p: mo.oval(c, p, x, chao - .001, .075 if s_ else .062, .008), '#8a7a58', .5, .5); C.por(V, x, y, ee, .030, .005, co._roupa(g, PAN)); c = J['cab']; at = (x + c[0] * ee, y + c[1] * ee, c[2], ee * 1.14, vira)
        if s_: C.cabeca(ge.poe_camadas(ge.cabeca(**dict(g['cab'], seed=7 + s_)), *at), co._cara(g, PAN), ee)
        else: cab = (at, g, ee, ge)
        for hn in (('punhoE', 'punhoD') if not s_ else ('punhoD',)):
            hx, hy = x + J[hn][0] * ee, y + J[hn][1] * ee
            if s_: P_ = mo.bez((hx - s_ * .036, hy + .024), (hx - s_ * .014, hy - .006), (hx + s_ * .024, hy - .002), (hx + s_ * .030, hy + .048), 24); T(M, lambda c, p: c.drawPath(mo.fita(P_, [.006, .015, .027]), p), '#6b3a1c', .9); T(M, lambda c, p: c.drawPath(mo.fita(P_, [.003, .011, .022]), p), '#d9b45f'); T(M, lambda c, p: mo.oval(c, p, hx + s_ * .030, hy + .050, .0125, .0050), ALMAGRE)
            elif hn == 'punhoD': T(M, lambda c, p: mo.oval(c, p, hx, hy + .004, .026, .0090), '#6b3a1c', .9); T(M, lambda c, p: mo.oval(c, p, hx, hy + .005, .023, .0065), '#c08c42')
            else:  # (the horn of plenty on his arm)
                P_ = mo.bez((hx - .004, hy - .040), (hx + .004, hy + .010), (hx + .018, hy + .045), (hx + .040, hy + .085), 24); T(M, lambda c, p: c.drawPath(mo.fita(P_, [.006, .022, .040]), p), '#6b3a1c', .9); T(M, lambda c, p: c.drawPath(mo.fita(P_, [.003, .017, .034]), p), '#c08c42'); T(M, lambda c, p: [mo.disco(c, p, hx + .040 + a, hy + .092 + b, .0095) for a, b in ((-.013, -.002), (.001, .006), (.013, -.004), (-.005, .016), (.009, .017))], '#a3392c'); T(M, lambda c, p: [mo.oval(c, p, hx + .040 + a, hy + .092 + b, .011, .005, g_) for a, b, g_ in ((-.018, .012, 2.2), (.020, .012, .8), (.002, .027, 1.5))], '#6d7a4c')
    # the little altar he pours on, its flame
    ax = xc + .174; T(M, varios(lambda c, p: mo.ret(c, p, ax - .031, chao, ax + .031, chao + .014), lambda c, p: mo.ret(c, p, ax - .023, chao, ax + .023, chao + .100), lambda c, p: mo.ret(c, p, ax - .031, chao + .090, ax + .031, chao + .106)), '#d8b676'); T(M, varios(lambda c, p: mo.ret(c, p, ax + .012, chao + .014, ax + .023, chao + .090), lambda c, p: mo.ret(c, p, ax - .031, chao + .086, ax + .031, chao + .090)), '#8f6a35', .8); T(M, lambda c, p: mo.louro(c, p, [(ax - .021, chao + .062), (ax, chao + .052), (ax + .021, chao + .062)], .016, .007), '#6d7a4c')
    for k_, cr in ((1., '#b8472a'), (.60, '#e8b04c')): T(M, lambda c, p: [c.drawPath(mo.fita(mo.bez((ax + dx, chao + .104), (ax + dx * 1.8, chao + .104 + .020 * k_), (ax + dx * .2, chao + .104 + .036 * k_), (ax + dx * .6 + .005, chao + .104 + .058 * k_), 14), [.017 * k_, .013 * k_, .001]), p) for dx in (-.010, 0, .010)], cr)
    pintado(M, z0, .08, .42); M.anos(); M._gx, M._gy = np.meshgrid((np.arange(M.nx) + .5) / M.px, (M.ny - np.arange(M.ny) - .5) / M.py); M.fumo(.30, -.03, .44, .80, .40, q['seed']); M.lasca(.034, q['seed'], .34, None, np.clip(1 - np.hypot((M._gx - xc) / .47, (M._gy - .62) / .30) ** 4, 0, 1))
    # the head of the master, at his three ages
    at, g, ee, ge = cab; hx, hy = at[0], at[1]; genios = []
    for k, pelo in enumerate(PELOS):
        N, (ox, oy), gg = recorte(M, hx - .058, hy - .062, .116, .128); zc = N.z.copy(); N.z[:] = 0; D = fg.Cena(N, N.c.copy()); D.cabeca(ge.poe_camadas(ge.cabeca(**dict(g['cab'], seed=7)), hx - ox, hy - oy, *at[2:]), co._cara(dict(g, pelo=pelo, ouro=0), PAN), ee); pintado(N, zc, .08, .35); genios.append((N, ox, oy))
        if k == 0: cola(M, N, gg)
    return M, genios


def romano():
    A = Atlas('morada', 2048, 1024, 512); pos = {}
    for i in range(4):
        M, G = lararo(i); A.poe('tela%d' % i, M)
        for k in (1, 2): N, ox, oy = G[k]; A.poe('genio%d%d' % (i, k), N); pos[i, k] = (ox, oy)
    A.poe('borda', cal(1.09, .05, 512, 71, '#e2d6bb', .7, .4, SS)); A.poe('prat', lenho(.95, .12, 620, 72, '#9a6e44', '#50331d', 'x', .7, 1, SS)); A.poe('beira', lenho(.95, .034, 620, 73, '#7e5634', '#3f2715', 'x', .9, 0, SS)); A.poe('peca', lenho(.24, .10, 620, 74, '#6a4629', '#33200f', 'x', .6, 0, SS))
    # the wood of who did well: white lime on it, its foot red, an ivy up the columns
    C = cal(.17, .80, 620, 75, '#e8dfcb', .35, .3, SS, .1, False); T(C, lambda c, p: mo.ret(c, p, -.1, 0, .3, .235), ALMAGRE); T(C, lambda c, p: [mo.ret(c, p, -.1, .238, .3, .244), mo.ret(c, p, -.1, .745, .3, .752)], '#c08c42'); y = np.linspace(.25, .735, 90)
    for a, cr in ((0, '#6d7a4c'),):
        L = lambda dx: np.stack([((y - .25) / .485 * 3 * .17 + dx) % .17, y], 1)
        T(C, lambda c, p: [mo.oval(c, p, x + s * .009, yy + .004 * s, .0095, .0056, .6 + s * .9) for x, yy in L(0)[::3] for s in S2], cr, .95); T(C, lambda c, p: [mo.disco(c, p, x, yy, .0022) for x, yy in L(0)], '#56683f'); T(C, lambda c, p: [mo.disco(c, p, x + .012, yy + .010, .0042) for x, yy in L(0)[4::11]], '#a3392c')
    A.poe('coluna', C.anos()); V = cal(1.09, .055, 620, 76, '#e8dfcb', .4, .3, SS, .1, False); T(V, lambda c, p: mo.ret(c, p, -1, .014, 2, .040), ALMAGRE); T(V, lambda c, p: [mo.ret(c, p, .012 + i * .0356, .0185, .028 + i * .0356, .0355) for i in range(31)], '#e2cfa0'); A.poe('trave', V.anos())
    G = cal(1.04, .19, 620, 77, ALMAGRE, .4, .3, SS, .1, False); xc = .52; T(G, lambda c, p: [mo.louro(c, p, [(xc + .052 * math.sin(a) * s, .078 - .052 * math.cos(a)) for a in np.linspace(.12, 2.9, 30)], .030, .012) for s in S2], '#9aa35e'); T(G, lambda c, p: mo.disco(c, p, xc, .080, .020), '#d9b45f'); T(G, lambda c, p: [c.drawPath(mo.fita(mo.curva([(xc + s * .05, .045), (xc + s * .13, .056), (xc + s * .20, .030), (xc + s * .30, .040), (xc + s * .38, .022)], 10), [.005, .014, .008, .012, .002]), p) for s in S2], '#e8dfcb')
    # (two doves come to it)
    for s in S2: x = xc + s * .205; T(G, varios(cheio([(x, .062), (x + s * .030, .058), (x + s * .062, .070), (x + s * .040, .082), (x + s * .008, .088), (x - s * .012, .096), (x - s * .024, .088), (x - s * .014, .078)]), tuf([(x + s * .045, .070), (x + s * .085, .056)], [.014, .004])), '#e8dfcb'); T(G, tuf([(x + s * .002, .082), (x + s * .030, .074), (x + s * .052, .070)], [.002, .006, .002]), '#8a7a62', .8); T(G, lambda c, p: mo.disco(c, p, x - s * .017, .0905, .0018), '#17100c')
    A.poe('fronte', G.anos())
    # ---- the shapes
    W, H = LAR; w2 = W / 2; zb = -.056
    def tela(i): return lambda d: bloco((-w2, 0, 0), (w2, H, .026), .010, dict(Z='tela%d' % i, x='borda', X='borda', Y='borda'), (2, 2, 1), 2)
    def genio(i, k): ox, oy = pos[i, k]; N = A['genio%d%d' % (i, k)]; m = .012; return lambda d: placa('genio%d%d' % (i, k), N.w - 2 * m, N.h - 2 * m, 1, 1, ox - w2 + N.w / 2, oy + m, .0272, m, m)
    def larario(d):
        L = bloco((-.46, .046, zb + .003), (.46, .072, .054), .006, dict(Y='prat', Z='beira', y='prat', x='peca', X='peca'), (3, 1, 1) if d else (1, 1, 1), 2 if d else 0)
        for s in S2: L += bloco((s * .36 - .022, .0, zb), (s * .36 + .022, .048, .020), .006, dict(Z='peca', x='peca', X='peca', y='peca'), (1, 1, 1), 1 if d else 0)
        if d:
            for k in range(6): x = -.40 + .16 * k; L += varre([(x, H + .012 - .034, zb + .024), (x + .001, H - .020, zb + .050), (x + .001, H - .012, zb + .060)], [.0058, .0052, .0064], 5, 'peca')
        return L
    yt = .86; zf, zt = .087, -.091; ang = math.atan2(.150, .520)
    def edicula(d):
        n = 12 if d else 5; a1 = 1 if d else 0; L = bloco((-.545, 0, zt), (.545, .032, zf), .006, dict(Y='prat', Z='beira', x='peca', X='peca'), (3, 1, 1) if d else (1, 1, 1), 2 * a1); L += bloco((-.530, .032, zt), (.530, .055, zf - .012), .005, dict(Y='prat', Z='beira', x='peca', X='peca'), (1, 1, 1), a1)
        for s in S2:
            P = [(.0, .034), (.018, .035), (.030, .027), (.040, .031), (.052, .0255), (.32, .0268), (yt - .055 - .072, .0215), (yt - .055 - .058, .027), (yt - .055 - .050, .0225), (yt - .055 - .026, .036), (yt - .055 - .012, .037), (yt - .055, .034)]; P = P if d else [P[0], P[4], P[6], P[9], P[11]]
            L += torno(P, n, 'coluna', s * .495, zf - .042, .055, volta=.17, sobe=.80); L += bloco((min(s * .47, s * .53), .055, zt), (max(s * .47, s * .53), yt, zt + .040), .005, dict(Z='coluna', x='coluna', X='coluna'), (1, 1, 1), a1)
        L += bloco((-.545, yt, zt), (.545, yt + .055, zf), .006, dict(Z='trave', x='trave', X='trave', y='prat'), (1, 1, 1), 2 * a1)
        L += figura([(-.50, yt + .055), (.50, yt + .055), (0, yt + .055 + .144)], 'fronte', zf - .034, em=(.52, -(yt + .055)))
        # (the two raking boards, meeting at the top: each runs on past the middle by what the other leans, one a hair before the other)
        f_ = .034 * math.tan(ang) + .001; c_ = math.hypot(.150, .545) + .006
        for s in S2: L += move(bloco((-f_ if s > 0 else -c_, 0, zt), (c_ if s > 0 else f_, .034, zf + .0008 * s), .005, dict(Z='beira', Y='prat', y='prat', X='peca', x='peca'), (1, 1, 1), a1), mat(0, 1.10 - .038, 0, rz=-s * ang))
        return L
    M = {'quadro-larario': (larario, dict(apoio1=(0, .074, .0, .80, .10))), 'edicula': (edicula, dict(apoio1=(0, .056, .02, .80, .12)))}
    for i in range(4):
        M['casa-tela-%d' % i] = (tela(i), {})
        for k in (1, 2): M['casa-genio-%d-%d' % (i, k)] = (genio(i, k), {})
    return A, M


# =============================== EGÍPCIO: the bed that is an altar ===============================
# The children of the house are born on it; so its front has Bes on it as tall as it is: the dwarf with a lion's mane who frightens away what frightens, his tongue out.
# One family has him dancing, another with Taueret and her lamp, another beating his drum. Blue is dear — sand and copper, fired —: it goes in three places.
def _membro(M, pts, larg, cor, linha, w=.004, k=1.0, so=None):
    """A limb: a ribbon as wide as told along a line, its outline first (so: 'linha' or 'cor' alone, for limbs that join)."""
    P = mo.curva(np.asarray(pts, float), 14); L = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(larg)), larg)
    if so != 'cor': M.tinta(M.mascara(lambda c, p: c.drawPath(mo.fita(P, L + 2 * w), p)), linha, .95, .1)
    if so != 'linha': M.tinta(M.mascara(lambda c, p: c.drawPath(mo.fita(P, L), p)), cor, k, .12)


def _bes(M, x, y, k, jeito):
    q = lambda L: [(x + a * k, y + b * k) for a, b in L]; pele, tinta, juba = '#b5633a', '#2a1710', '#84502a'; w = .0095 * k; F = lambda L, cor, l=tinta, k_=1.0, suave=True: M.forma(q(L), cor, k_, l, w, suave, .10)
    # the crown: seven ostrich plumes on a band
    for i in (-3, 3, -2, 2, -1, 1, 0):
        s = 1 if i >= 0 else -1; a = i * .125; ca, sa = math.cos(a), math.sin(a); L = 1 - .055 * abs(i); pl = [(-.020, 0), (-.030, .10), (-.033, .19), (-.016, .243), (.018, .258), (.046, .238), (.050, .212), (.032, .200), (.031, .10), (.020, 0)]
        F([(i * .036 + (s * u * ca + v * L * sa), .735 + (v * L * ca - s * u * sa)) for u, v in pl], (AZUL, OSSO, ALMAGRE, AZUL, ALMAGRE, OSSO, AZUL)[i + 3]); M.risco(q([(i * .036, .74), (i * .036 + .12 * sa, .74 + .12 * ca), (i * .036 + .215 * L * sa, .74 + .215 * L * ca)]), [.008 * k, .007 * k, .003 * k], OSSO if i % 2 else tinta, .8)
    F([(-.135, .705), (.135, .705), (.128, .750), (-.128, .750)], OCRE, suave=False); T(M, lambda c, p: [mo.disco(c, p, x + (j - 3) * .036 * k, y + .727 * k, .010 * k) for j in range(7)], ALMAGRE)
    # the mane, its locks; the ears of a lion
    J = [(.205 * math.cos(a), .585 + .178 * math.sin(a)) for a in np.linspace(0, TAU, 17)[:-1]]; T(M, lambda c, p: [mo.disco(c, p, x + a * k, y + b * k, (.052 * k)) for a, b in J], tinta); T(M, lambda c, p: [mo.disco(c, p, x + a * k, y + b * k, (.052 * k - w)) for a, b in J], juba, 1, .1); T(M, lambda c, p: mo.oval(c, p, x, y + .585 * k, .205 * k, .178 * k), juba, 1, .1)
    T(M, lambda c, p: [c.drawPath(mo.fita(mo.bez(*q([(.13 * math.cos(a), .59 + .11 * math.sin(a)), (.18 * math.cos(a + .10), .59 + .15 * math.sin(a + .10)), (.215 * math.cos(a + .05), .59 + .185 * math.sin(a + .05)), (.235 * math.cos(a - .06), .59 + .205 * math.sin(a - .06))]), 8), [.004 * k, .013 * k, .004 * k]), p) for a in np.linspace(-1.1, PI + 1.1, 25)], OCRE, .85)
    for s in S2: T(M, lambda c, p: mo.disco(c, p, x + s * .150 * k, y + .695 * k, .046 * k), tinta); T(M, lambda c, p: mo.disco(c, p, x + s * .150 * k, y + .695 * k, .036 * k), pele, 1, .1); T(M, lambda c, p: mo.disco(c, p, x + s * .146 * k, y + .690 * k, .018 * k), ALMAGRE)
    # the legs, bowed; the tail between them
    pes = [((-.075, .215), (-.200, .185), (-.185, .095), (-.150, .030)), ((.075, .215), (.200, .185), (.185, .095), (.150, .030))]; pe = [((-.135, .021), (-.262, .017)), ((.135, .021), (.262, .017))]
    if jeito == 'danca': pes[1], pe[1] = ((.075, .215), (.215, .245), (.262, .150), (.222, .082)), ((.205, .070), (.325, .092))
    _membro(M, q([(0, .175), (.016, .095), (-.008, .022)]), [v * k for v in (.034, .030, .046)], juba, tinta, w)
    for so in ('linha', 'cor'):
        for L in pes: _membro(M, q(L), [v * k for v in (.125, .112, .078, .060)], pele, tinta, w, so=so)
        for L in pe: _membro(M, q(L), [v * k for v in (.050, .030)], pele, tinta, w, so=so)
    # the body: a chest like a barrel, the belly over the belt; the kilt, white, its hem red
    F([(-.130, .455), (-.162, .370), (-.168, .285), (-.120, .205), (0, .180), (.120, .205), (.168, .285), (.162, .370), (.130, .455), (0, .475)], pele); M.risco(q([(-.105, .365), (-.050, .345), (-.012, .362)]), .0075 * k, tinta, .8); M.risco(q([(.105, .365), (.050, .345), (.012, .362)]), .0075 * k, tinta, .8); T(M, lambda c, p: mo.oval(c, p, x, y + .298 * k, .009 * k, .012 * k), tinta)
    F([(-.158, .262), (0, .236), (.158, .262), (.182, .152), (.090, .128), (0, .148), (-.090, .128), (-.182, .152)], OSSO); [M.risco(q([(a * .7, .245 - .01 * abs(a) * 0), (a, .150)]), [.004 * k, .008 * k], AZUL, .85) for a in (-.135, -.09, -.045, .045, .09, .135)]; M.risco(q([(-.180, .160), (-.090, .137), (0, .157), (.090, .137), (.180, .160)]), .014 * k, ALMAGRE); _membro(M, q([(-.160, .262), (0, .236), (.160, .262)]), [.032 * k] * 3, OCRE, tinta, w * .8); T(M, lambda c, p: [mo.disco(c, p, x + a * k, y + (.238 + .9 * a * a) * k, .0085 * k) for a in (-.12, -.08, -.04, 0, .04, .08, .12)], ALMAGRE)
    # the arms
    B = [((-.125, .425), (-.262, .372), (-.225, .268), (-.150, .262)), ((.125, .425), (.262, .372), (.225, .268), (.150, .262))]
    if jeito == 'danca':  # (a lotus in the hand he lifts)
        B[0] = ((-.125, .420), (-.268, .400), (-.318, .505), (-.296, .600)); M.risco(q([(-.300, .520), (-.292, .640), (-.310, .735)]), [.013 * k, .011 * k, .010 * k], VERDE); T(M, lambda c, p: mo.lotus(c, p, x - .312 * k, y + .730 * k, .115 * k, .10, 1), VERDE); T(M, lambda c, p: mo.lotus(c, p, x - .312 * k, y + .730 * k, .115 * k, .10, 0), AZUL)
    if jeito == 'tambor': B = [((-.125, .425), (-.235, .330), (-.095, .292), (.050, .345)), ((.125, .425), (.285, .400), (.318, .500), (.262, .545))]
    for so in ('linha', 'cor'):
        for L in B: _membro(M, q(L), [v * k for v in (.092, .080, .064, .056)], pele, tinta, w, so=so)
    if jeito == 'tambor':
        cx, cy = x + .165 * k, y + .425 * k; T(M, lambda c, p: mo.disco(c, p, cx, cy, .118 * k), tinta); T(M, lambda c, p: mo.disco(c, p, cx, cy, .109 * k), ALMAGRE); T(M, lambda c, p: mo.disco(c, p, cx, cy, .094 * k), OSSO, 1, .1); T(M, lambda c, p: [mo.disco(c, p, cx + .101 * k * math.cos(a), cy + .101 * k * math.sin(a), .006 * k) for a in np.linspace(0, TAU, 17)[:-1]], OSSO); T(M, lambda c, p: mo.roseta(c, p, cx, cy, .040 * k, 8), OCRE, .8)
        for L, D in ((B[0], ((.040, .340), (.085, .362))), (B[1], ((.262, .545), (.236, .500)))): _membro(M, q(D), [v * k for v in (.056, .040)], pele, tinta, w)
    # the beard, in curls; the face over it
    for i in (-3, 3, -2, 2, -1, 1, 0): a = i * .043; F([(a - .026, .535), (a - .030, .455 + .010 * abs(i)), (a - .004 + .010 * np.sign(i), .392 + .016 * abs(i)), (a + .024, .440 + .010 * abs(i)), (a + .026, .535)], '#6b3c1e'); M.risco(q([(a, .520), (a - .003, .455), (a + .006, .425 + .012 * abs(i))]), [.004 * k, .008 * k, .003 * k], OCRE, .8)
    F([(-.137, .610), (-.118, .690), (-.060, .722), (0, .712), (.060, .722), (.118, .690), (.137, .610), (.112, .540), (.050, .508), (-.050, .508), (-.112, .540)], pele)
    F([(-.074, .553), (0, .541), (.074, .553), (.050, .514), (0, .503), (-.050, .514)], '#5a1d18'); T(M, lambda c, p: mo.ret(c, p, x - .046 * k, y + .536 * k, x + .046 * k, y + .546 * k), OSSO); F([(-.027, .530), (.027, .530), (.022, .462), (0, .444), (-.022, .462)], '#c2452f'); M.risco(q([(0, .525), (0, .468)]), .005 * k, '#5a1d18', .8)
    for s in S2:
        F([(s * .012, .585), (s * .050, .600), (s * .108, .578), (s * .120, .548), (s * .078, .556), (s * .030, .566)], '#c57a4e', None, .9); M.risco(q([(s * .010, .575), (s * .055, .583), (s * .100, .560), (s * .128, .585)]), [.012 * k, .020 * k, .012 * k, .003 * k], '#6b3c1e')
        F([(s * .026, .634), (s * .052, .656), (s * .088, .650), (s * .104, .632), (s * .070, .620)], OSSO); T(M, lambda c, p: mo.disco(c, p, x + s * .066 * k, y + .637 * k, .0125 * k), tinta); M.risco(q([(s * .014, .668), (s * .050, .692), (s * .100, .676), (s * .124, .650)]), [.022 * k, .024 * k, .016 * k, .005 * k], tinta)
    F([(-.014, .660), (-.018, .610), (-.042, .592), (-.026, .578), (0, .584), (.026, .578), (.042, .592), (.018, .610), (.014, .660)], '#c57a4e'); T(M, lambda c, p: [mo.oval(c, p, x + s * .020 * k, y + .587 * k, .0072 * k, .0050 * k) for s in S2], tinta); [M.risco(q([(s * .008, .688), (s * .016, .668)]), .007 * k, tinta, .8) for s in S2]


def _taueret(M, x, y, k):
    """She who is great: the river's own beast on her hind legs, a striped wig, a lamp lifted against the dark; a crocodile down her back."""
    q = lambda L: [(x + a * k, y + b * k) for a, b in L]; pele, tinta = '#a9825c', '#2a1710'; w = .0085 * k; F = lambda L, cor, k_=1.0, suave=True: M.forma(q(L), cor, k_, tinta, w, suave, .10)
    _membro(M, q([(.075, .900), (.205, .800), (.258, .560), (.235, .310), (.285, .085), (.340, .030)]), [v * k for v in (.030, .062, .070, .058, .030, .010)], '#5f7044', tinta, w); T(M, lambda c, p: [c.drawPath(mo.via(q([(a - .012, b - .012), (a + .034, b + .006), (a - .006, b + .018)]), True), p) for a, b in ((.185, .85), (.238, .77), (.272, .68), (.287, .59), (.281, .50), (.268, .41), (.262, .32), (.272, .23), (.296, .15))], '#3f4c2c')
    for so in ('linha', 'cor'):
        for L in (((.075, .260), (.075, .130), (.085, .035)), ((-.075, .250), (-.115, .130), (-.105, .035))): _membro(M, q(L), [v * k for v in (.150, .105, .075)], pele, tinta, w, so=so)
        for L in (((.090, .024), (-.020, .018)), ((-.095, .024), (-.215, .018))): _membro(M, q(L), [v * k for v in (.054, .034)], pele, tinta, w, so=so)
    F([(-.005, .745), (-.085, .655), (-.185, .545), (-.245, .420), (-.220, .280), (-.085, .205), (.085, .222), (.165, .340), (.178, .500), (.130, .650), (.070, .755)], pele); F([(-.150, .560), (-.235, .425), (-.212, .295), (-.110, .240), (-.120, .400)], '#d6ad7c', .8)
    F([(-.232, .360), (-.020, .320), (.170, .390), (.172, .440), (-.020, .372), (-.242, .412)], ALMAGRE); F([(-.110, .335), (-.050, .330), (-.060, .150), (-.120, .160)], OSSO); M.risco(q([(-.118, .172), (-.062, .162)]), .012 * k, ALMAGRE)
    F([(.055, .750), (.040, .845), (-.030, .915), (-.105, .905), (-.175, .868), (-.265, .872), (-.312, .828), (-.300, .768), (-.215, .745), (-.110, .738), (-.030, .700)], pele); T(M, lambda c, p: [mo.oval(c, p, x - .282 * k, y + .852 * k, .012 * k, .008 * k)], tinta); M.risco(q([(-.300, .785), (-.215, .778), (-.130, .800)]), [.010 * k, .008 * k, .004 * k], tinta); T(M, lambda c, p: [c.drawPath(mo.via(q([(a - .010, .780), (a + .010, .780), (a, .758)]), True), p) for a in (-.268, -.236)], OSSO)
    F([(-.110, .858), (-.085, .878), (-.050, .872), (-.040, .855), (-.075, .846)], OSSO); T(M, lambda c, p: mo.disco(c, p, x - .074 * k, y + .861 * k, .011 * k), tinta); M.risco(q([(-.120, .890), (-.080, .905), (-.035, .895)]), .012 * k, tinta)
    F([(-.040, .905), (.030, .945), (.115, .915), (.152, .800), (.150, .600), (.050, .578), (.046, .690), (.010, .800)], AZUL); [M.risco(q([(-.020 + a, .915 - a * .10), (.045 + a * .75, .800), (.060 + a * .68, .600)]), .0065 * k, tinta, .8) for a in (.020, .048, .076, .104)]; T(M, lambda c, p: mo.disco(c, p, x + .018 * k, y + .925 * k, .026 * k), tinta); T(M, lambda c, p: mo.disco(c, p, x + .018 * k, y + .925 * k, .018 * k), pele); F([(-.030, .940), (.100, .940), (.108, .992), (-.036, .992)], OCRE, suave=False); T(M, lambda c, p: [mo.ret(c, p, x + (a - .006) * k, y + .950 * k, x + (a + .006) * k, y + .984 * k) for a in (-.015, .012, .039, .066, .093)], ALMAGRE)
    _membro(M, q([(.010, .620), (-.090, .515), (-.215, .480), (-.300, .520)]), [v * k for v in (.090, .076, .056, .050)], pele, tinta, w); _membro(M, q([(-.312, .440), (-.312, .590)]), [.022 * k, .026 * k], OCRE, tinta, w); F([(-.372, .592), (-.252, .592), (-.282, .560), (-.342, .560)], '#b8622f')
    for k_, cr in ((1, '#c2452f'), (.58, '#e8b04c')): T(M, lambda c, p: c.drawPath(mo.fita(mo.bez(*q([(-.312, .592), (-.340 * 1.0, .592 + .045 * k_), (-.290, .592 + .075 * k_), (-.306, .592 + .125 * k_)]), 14), [.030 * k_ * k, .046 * k_ * k, .028 * k_ * k, .002 * k]), p), cr)


def _corda_de_viola(M, x, y0, y1, s_, seed):
    """Bindweed up a wall: the plant of the birth bower, its leaves like hearts, its flowers white and blue."""
    r = np.random.default_rng(seed); n = 9; Y = np.linspace(y0, y1, 26); L = [(x + .020 * math.sin((yy - y0) * 21 + seed), yy) for yy in Y]; M.risco(L, [.0065, .0055, .0030], '#5d6b3a')
    for i in range(n):
        yy = y0 + (y1 - y0) * (i + .55) / n; s = 1 if i % 2 else -1; bx = x + .020 * math.sin((yy - y0) * 21 + seed); a = .35 + r.uniform(-.2, .3); tx, ty = bx + s * .040, yy + .014; M.risco([(bx, yy - .006), (bx + s * .020, yy + .006), (tx, ty)], .0030, '#5d6b3a')
        if i % 3 == 2: T(M, lambda c, p: mo.roseta(c, p, tx, ty, .0195, 5, .3 * i), AZUL); T(M, lambda c, p: mo.roseta(c, p, tx, ty, .0125, 5, .3 * i), OSSO); T(M, lambda c, p: mo.disco(c, p, tx, ty, .0035), OCRE)
        else: H = np.array([(0, -.004), (.013, -.013), (.024, -.002), (.017, .015), (0, .033), (-.017, .015), (-.024, -.002), (-.013, -.013)]) * (1.05 - .04 * i); g = -s * (1.1 - a); P = mo.curva(mo.poe(H, tx, ty, g), 6, True); T(M, lambda c, p: c.drawPath(mo.via(P, True), p), '#6d7a4c'); M.risco([tuple(mo.poe([(0, -.002)], tx, ty, g)[0]), tuple(mo.poe([(0, .026)], tx, ty, g)[0])], .0022, '#46532d', .9)


def palha(w, h, ppm, seed=1, cor='#c9ab6c', nu=None, faixas=(), passo=.020, ss=2):
    """A mat of reeds, over and under. faixas: bands [(x0, x1, colour)…] of dyed reed."""
    M = Mural(w, h, ppm, cor, ss=ss, seed=seed); X, Y = np.meshgrid((np.arange(M.nx) + .5) / M.px, (np.arange(M.ny) + .5) / M.py); nu = nu or max(2, int(round(w / passo))); nv = max(2, int(round(h / (passo * .62)))); U, V = X / w * nu, Y / h * nv; iu, iv = np.floor(U).astype(int), np.floor(V).astype(int); fu, fv = U - iu, V - iv; sobe = ((iu + iv) % 2) == 0; perto = np.where(sobe, 1 - (2 * fv - 1) ** 2, 1 - (2 * fu - 1) ** 2); arco = np.where(sobe, np.sin(np.pi * fu), np.sin(np.pi * fv)); r = np.random.default_rng(seed); tu, tv = r.uniform(-1, 1, nu + 1), r.uniform(-1, 1, nv + 1); tom = np.where(sobe, tv[iv], tu[iu])
    for a, b, cr in faixas: q = ((X >= a) & (X < b) & sobe).astype(F32); M.c += (lin(hexa(cr)) - M.c) * (q * .85)[..., None]
    M.c *= ((.50 + .50 * np.sqrt(np.clip(perto, 0, 1)) * (.62 + .38 * arco)) * (1 + tom * .13 + ruido(M.ny, M.nx, .12 * M.px, seed + 3, 3) * .12))[..., None].astype(F32); M.z += (np.sqrt(np.clip(perto, 0, 1)) * (.35 + .65 * arco) * .0022).astype(F32); M.r[:] = .74; M.alma = M.c.copy(); return M


def disco(nome, r, y, sobe, seg, aneis, x=0.0, z=0.0, centro=None, vira=False):
    """A round floor seen from above (vira: from under), its wall laid flat on it; sobe(t): its height from the middle (0) to the edge (1)."""
    A = np.linspace(0, TAU, seg + 1); R = np.linspace(1, 0, aneis + 1); a, k = np.meshgrid(A, R); cx, cy = centro or (r, r); G = np.stack([np.sin(a) * k * r + x, y + np.vectorize(sobe)(k), np.cos(a) * k * r + z], -1); return rede(G, nome, np.stack([cx + np.sin(a) * k * r, cy - np.cos(a) * k * r], -1), vira=vira)


def egipcio():
    A = Atlas('morada', 2048, 1024, 470); W, H = 1.292, .637; ink = '#2a1710'
    for i, jeito in enumerate(('danca', 'taueret', 'tambor')):
        M = cal(W, H, 470, 81 + i * 5, ('#ece4d0', '#e9dfc7', '#eee6d3')[i], .45, .7, SS, .10, False); M.c += (M.c.mean((0, 1)) - M.c) * .55; T(M, lambda c, p: mo.ret(c, p, -1, 0, 2, .040), '#6b4a30', .85, .4); M.risco([(0, .043), (.5, .045), (.9, .042), (W, .044)], .006, ink, .8)
        M.risco([(0, H - .052), (.4, H - .050), (.9, H - .053), (W, H - .051)], .017, ALMAGRE); M.risco([(0, H - .032), (.5, H - .033), (.9, H - .031), (W, H - .032)], .015, OCRE); T(M, lambda c, p: [mo.disco(c, p, .02 + j * .0385, H - .070, .0048) for j in range(33)], AZUL)
        cx = W / 2 if jeito != 'taueret' else W / 2 - .150; _bes(M, cx, .048, .505, jeito)
        if jeito == 'taueret': _taueret(M, W / 2 + .255, .048, .475)
        for s in S2:
            _corda_de_viola(M, W / 2 + s * .545, .046, .520, s, 91 + i * 3 + s)
            if jeito != 'taueret': _corda_de_viola(M, W / 2 + s * .395, .046, .330 + .05 * i, -s, 95 + i * 3 + s)
        # (whoever sits on the edge wears it with the back of the legs; who climbs, at the foot)
        M.anos(); X = (np.arange(M.nx) + .5) / M.px; Y = (M.ny - np.arange(M.ny) - .5) / M.py; n = ruido(M.ny, M.nx, .06 * M.px, 7 + i, 4); g = np.clip(1 - np.abs(X[None] - .30) / .22, 0, 1) * np.clip((Y[:, None] - .42) / .14, 0, 1) * np.clip(.55 + n, 0, 1); M.c += (lin(hexa('#b59a72')) - M.c) * (g * .55)[..., None]; M.lasca(.034, 80 + i, .34, None, np.clip(1.4 - np.hypot((X[None] - (W / 2 if jeito != 'taueret' else W / 2 + .06)) / (.24 if jeito != 'taueret' else .46), (Y[:, None] - .32) / .30) ** 4, 0, 1)); A.poe('frente%d' % i, M)
    A.poe('topo', cal(1.70, .85, 250, 101, '#e2d7be', .7, 1, SS, .30)); A.poe('lado', cal(.86, .65, 380, 102, '#e2d7be', .8, 1.2, SS, .34).lasca(.05, 9, .46)); D = cal(.44, .44, 460, 103, '#ddd0b4', .7, 1, SS, .25); n = ruido(D.ny, D.nx, .05 * D.px, 5, 4); X, Y = np.meshgrid((np.arange(D.nx) + .5) / D.px, (np.arange(D.ny) + .5) / D.py); g = np.clip(1.15 - np.hypot((X - .22) / .15, (Y - .30) / .16) + n * .5, 0, 1); D.c += (lin(hexa('#a8875a')) - D.c) * (g * .75)[..., None]; D.z -= g * .003; D.r -= g * .22; A.poe('degrau', D.lasca(.045, 4, .46)); A.poe('espelho', cal(.44, .23, 460, 104, '#e2d7be', .8, 1, SS, .42).lasca(.040, 6, .42))
    A.poe('esteira', palha(1.52, .37, 420, 105, faixas=((.05, .13, ALMAGRE), (.15, .18, AZUL), (1.34, 1.37, AZUL), (1.39, 1.47, ALMAGRE)), ss=SS))
    # the niche: two bands round its arch, the dark of the lamp inside it
    WN, HN = 1.25, .80; N = cal(WN, HN, 440, 106, '#e4d9c0', .6, .9, SS, .16, False); a = WN / 2 - .10; ys = HN - .13 - a * .52; arc = lambda f: [(WN / 2 - a * f, .02), (WN / 2 - a * f, (.10 + ys) / 2)] + [(WN / 2 - a * f * math.cos(PI * j / 24), .10 + (ys - .10) * f + a * .52 * f * math.sin(PI * j / 24)) for j in range(25)] + [(WN / 2 + a * f, (.10 + ys) / 2), (WN / 2 + a * f, .02)]
    for f, w_, cr in ((1.030, .021, ALMAGRE), (1.070, .014, OCRE), (1.100, .0055, ink)): T(N, lambda c, p: c.drawPath(mo.via(arc(f)), mo.traca(p, w_, 1)), cr, .95, .3)
    T(N, lambda c, p: [mo.disco(c, p, x_, y_, .0058) for x_, y_ in arc(1.140)[2:-2][::1]], AZUL); N.anos(); N.fumo(WN / 2, HN - .10, .42, .22, .30, 3); A.poe('nicho', N.lasca(.035, 11, .32))
    I = cal(1.06, .62, 380, 107, '#e9dfc6', .4, .7, SS, .10, False); I.c += (I.c.mean((0, 1)) - I.c) * .5; T(I, lambda c, p: mo.ret(c, p, -1, 0, 2, .058), ALMAGRE, .9, .35); I.risco([(0, .066), (.5, .064), (1.06, .067)], .006, ink, .8); I.anos(); I.fumo(.53, .40, .30, .24, .20, 4); (Fl, (fx, fy), _) = recorte(I, .53 - .15, .045, .30, .36)
    T(Fl, tuf([(.15, .02), (.146, .09), (.152, .185)], [.010, .009, .010]), '#4f6a35'); [T(Fl, tuf([(.15, .02), (.15 + s * .040, .08), (.15 + s * .076, .135)], [.009, .007, .007]), '#4f6a35') for s in S2]
    [T(Fl, cheio([(.152 + dx * .30, .170), (.152 + dx * .92, .215), (.152 + dx * 1.18, .285), (.152 + dx * .78, .250 + abs(dx) * .1), (.152 + dx * .16, .180)]), cr, 1, .12) for dx, cr in ((-.100, '#33708a'), (.100, '#33708a'), (-.062, '#4f93a6'), (.062, '#4f93a6'))]; T(Fl, cheio([(.152, .172), (.180, .235), (.152, .318), (.124, .235)]), '#33708a', 1, .12); T(Fl, cheio([(.152, .180), (.166, .228), (.152, .285), (.138, .228)]), '#dfeae4', 1, .15); [T(Fl, cheio([(.152 + s * .012, .176), (.152 + s * .040, .205), (.152 + s * .062, .262), (.152 + s * .030, .225)]), '#dfeae4', .85, .2) for s in S2]
    T(Fl, cheio([(.120, .158), (.152, .148), (.184, .158), (.176, .180), (.128, .180)]), '#4f6a35'); [T(Fl, cheio([(.15 + s * .076, .128), (.15 + s * .056, .158), (.15 + s * .078, .205), (.15 + s * .100, .158)]), '#4f93a6', 1, .12) for s in S2]; [T(Fl, cheio([(.15 + s * .070, .126), (.15 + s * .062, .148), (.15 + s * .090, .148), (.15 + s * .084, .126)]), '#4f6a35') for s in S2]; A.poe('dentro', I); A.poe('flor', Fl); A.poe('soleira', cal(1.26, .09, 440, 108, '#e2d7be', .6, .8, SS, .3))
    # the trunk that holds the beam: palm wood under lime, its bands where a hand reaches
    K = lenho(.56, 2.40, 340, 109, '#8f6a44', '#4d3420', 'y', .8, 2, SS); yy = (K.ny - np.arange(K.ny) - .5) / K.py; f = lambda y0, y1, cr, k_=.95: T(K, lambda c, p: mo.ret(c, p, -1, y0, 2, y1), cr, k_, .35)
    for y0, y1, cr in ((.60, .76, '#e6dcc4'), (.775, .835, OCRE), (.85, .895, AZUL), (1.16, 1.30, '#e6dcc4'), (1.315, 1.385, AZUL), (1.40, 1.43, OCRE), (1.72, 1.87, '#e6dcc4'), (1.885, 1.93, ALMAGRE)): f(y0, y1, cr)
    [K.risco([(0, y0), (.28, y0 + .002), (.56, y0)], .006, ink, .8) for y0 in (.60, .767, .842, .90, 1.16, 1.307, 1.392, 1.435, 1.72, 1.877, 1.935)]; T(K, lambda c, p: [c.drawPath(mo.via([(x_ - .020, .640), (x_, .715), (x_ + .020, .640)], True), p) for x_ in np.arange(.035, .56, .07)], ALMAGRE); T(K, lambda c, p: [mo.lotus(c, p, x_, 1.185, .080, 0) for x_ in np.arange(.047, .56, .0933)], AZUL, .95); T(K, lambda c, p: mo.ret(c, p, -1, 0, 2, .11), '#a8875a', .8, .5); K.tempo(.4, .55, .3, .4); A.poe('tronco', K)
    # those who were: three heads on their shoulders, each with the wig of who it was
    for j, (pele, cr, col) in enumerate((('#a9603a', AZUL, (ALMAGRE, AZUL, OCRE)), ('#c89455', ink, (AZUL, ALMAGRE, OSSO)), ('#a9603a', '#3a2a1e', (OCRE, ALMAGRE, AZUL)))):
        R = cal(.24, .15, 900, 110 + j, pele, .15, .2, SS, .06, False); c_ = .12
        for s in S2:
            R.forma([(c_ + s * .0085, .078), (c_ + s * .0170, .0845), (c_ + s * .0275, .0805), (c_ + s * .0310, .0765), (c_ + s * .0185, .0735)], '#f2ead8', 1, None); T(R, lambda c, p: mo.disco(c, p, c_ + s * .0185, .0785, .0046), '#17100c'); R.risco([(c_ + s * .0065, .0785), (c_ + s * .0170, .0862), (c_ + s * .0285, .0815), (c_ + s * .0420, .0785)], [.0018, .0032, .0030, .0022], '#17100c'); R.risco([(c_ + s * .0070, .0775), (c_ + s * .0185, .0722), (c_ + s * .0310, .0765)], .0016, '#17100c'); R.risco([(c_ + s * .0065, .0935), (c_ + s * .0180, .0985), (c_ + s * .0340, .0935), (c_ + s * .0420, .0890)], [.0028, .0036, .0030, .0016], '#17100c')
        R.forma([(c_ - .0135, .0470), (c_ - .0045, .0500), (c_, .0488), (c_ + .0045, .0500), (c_ + .0135, .0470), (c_, .0412)], '#8c3a28', 1, None); R.risco([(c_ - .0130, .0468), (c_, .0458), (c_ + .0130, .0468)], .0012, '#4a1c14'); T(R, lambda c, p: [mo.oval(c, p, c_ + s * .0040, .0585, .0022, .0014) for s in S2], '#5a2c1a'); A.poe('rosto%d' % j, R)
        B = cal(.50, .13, 620, 114 + j, '#e2d7be', .5, .5, SS, .2, False); [T(B, lambda c, p: mo.ret(c, p, -1, y0, 2, y0 + .014), cr_) for y0, cr_ in zip((.066, .082, .098), col)]; T(B, lambda c, p: [mo.oval(c, p, x_, .058, .0052, .0105) for x_ in np.arange(.007, .5, .0139)], col[0]); T(B, lambda c, p: [mo.disco(c, p, x_, .089, .0038) for x_ in np.arange(.006, .5, .0125)], OSSO); [B.risco([(0, y0), (.25, y0), (.5, y0)], .0022, ink, .8) for y0 in (.066, .081, .097, .113)]; A.poe('peito%d' % j, B.anos())
        U = cal(.42, .16, 560, 118 + j, cr, .3, .3, SS, .1, False)
        if j == 1: T(U, lambda c, p: [mo.disco(c, p, x_ + .005 * (i % 2), y_, .0042) for i, y_ in enumerate(np.arange(.006, .16, .0095)) for x_ in np.arange(.005, .42, .0105)], '#5c4330', .9)
        else: T(U, lambda c, p: [mo.ret(c, p, x_, 0, x_ + .0038, .17) for x_ in np.arange(.003, .42, .0105)], ink if j == 0 else '#6d533a', .8)
        T(U, lambda c, p: mo.ret(c, p, 0, .0, .42, .011), OCRE); A.poe('peruca%d' % j, U.anos())
    # ---- the shapes
    w, d_, h = 1.70, .85, .67; zb, zf = -d_ / 2 + .004, d_ / 2 - .006; xs = w / 2 - .40; xa, xb = -w / 2 + .008, w / 2 - .008
    def cama(i):
        def fn(d):
            a = 3 if d else 1; V = lambda **k: dict(k)
            L = bloco((xa, 0, zb), (xs, h - .030, zf), .035, dict(Z='frente%d' % i, Y='topo', x='lado', X='lado'), (3, 2, 2) if d else (1, 1, 1), a, .004 if d else 0, 530); L += bloco((xs - .040, 0, zb), (xb, h - .030, zb + .46), .035, dict(Z='lado', Y='topo', X='lado'), (1, 1, 1), a, 0, 0, dict(Y=(1.29, .39)))
            L += bloco((xs - .02, 0, zb + .42), (xb, .43, zb + .655), .030, dict(Z='espelho', Y='degrau', X='lado'), (1, 1, 1), a, 0, 0, dict(Z=(0, 0))); L += bloco((xs - .02, 0, zb + .62), (xb, .215, zf), .030, dict(Z='espelho', Y='degrau', X='lado'), (1, 1, 1), a)
            L += bloco((xa, h - .06, zb), (xa + .070, h, zf - .010), .026, dict(X='soleira', x='soleira', Y='soleira', Z='soleira', z='soleira'), (1, 1, 2) if d else (1, 1, 1), 2 if d else 1); L += bloco((xa, h - .06, zb), (xb, h, zb + .060), .024, dict(Z='soleira', Y='soleira', X='soleira', x='soleira'), (3, 1, 1) if d else (1, 1, 1), 2 if d else 1)
            # (the mat, tucked under the lip at its head, its other end curling up a little)
            nx = 10 if d else 3; X, Y = np.meshgrid(np.linspace(0, 1.52, nx + 1), np.linspace(0, .37, (3 if d else 1) + 1)); alt = h - .0265 + .010 * np.clip((X - 1.36) / .16, 0, 1) ** 2 + (.0035 * np.sin(X * 9 + Y * 11) if d else 0); L += rede(np.stack([xa + .075 + X, alt, zb + .445 - Y], -1), 'esteira', np.stack([X, Y], -1)); return L
        return fn
    dn = .08; zn = -dn / 2 + .004; zt = zn + .045
    def nicho(d):
        n = 20 if d else 8; y0 = .10; arco = [(-a, y0)] + [(-a * math.cos(PI * j / n), ys + a * .52 * math.sin(PI * j / n)) for j in range(n + 1)] + [(a, y0)]; m = len(arco) - 1; Q = [(-WN / 2 + .010, y0 - .05), (-WN / 2 + .010, HN - .012), (WN / 2 - .010, HN - .012), (WN / 2 - .010, y0 - .05)]; C = [Q[0]] + [None] * (m - 1) + [Q[3]]
        for j in range(1, m):  # (the outer edge, met by a ray from the middle of the arch)
            x_, y_ = arco[j]; cx, cy = 0, .20; dx, dy = x_ - cx, y_ - cy; t_ = min([v for v in (((WN / 2 - .010) / abs(dx)) if abs(dx) > 1e-6 else 9, ((HN - .012 - cy) / dy) if dy > 1e-6 else 9)]); C[j] = (cx + dx * t_, cy + dy * t_)
        P, R = np.array(arco), np.array(C); K_ = (0, .05, .5, .93, 1) if d else (0, .1, 1); G = []; UV = []
        for k_ in K_: q_ = P + (R - P) * k_; z_ = zt - .006 * (k_ == 0) - .012 * max(0, k_ - .9) / .1; G.append(np.c_[q_, np.full(m + 1, z_)]); UV.append(np.c_[q_[:, 0] + WN / 2, q_[:, 1]])
        L = rede(np.array(G), 'nicho', np.array(UV), vira=False)
        J = np.array([np.c_[P, np.full(m + 1, zt - .006)], np.c_[P, np.full(m + 1, zn)]]); s_ = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); L += rede(J, 'dentro', np.array([np.c_[P[:, 0] * .9 + .53, P[:, 1] - y0 + .02], np.c_[P[:, 0] * .97 + .53, P[:, 1] - y0]]), vira=True)
        cy = (y0 + ys) / 2; Pf = np.vstack([P, P[:1]]); F_ = np.array([[(0, cy, zn + .001)] * (m + 2), np.c_[Pf, np.full(m + 2, zn + .001)]]); L += rede(F_, 'dentro', np.stack([F_[..., 0] + .53, F_[..., 1] - y0], -1), vira=False, N=np.broadcast_to([0, 0, 1.0], F_.shape))
        L += bloco((-WN / 2 + .012, y0 - .055, zn), (WN / 2 - .012, y0, dn / 2 - .004), .012, dict(Z='soleira', Y='soleira', x='soleira', X='soleira', y='soleira'), (2, 1, 1) if d else (1, 1, 1), 2 if d else 1); e_ = WN / 2 - .010
        for (p0, p1) in (((-e_, HN - .012), (-e_, y0 - .05)), ((e_, HN - .012), (-e_, HN - .012)), ((e_, y0 - .05), (e_, HN - .012))): p0, p1 = np.array(p0), np.array(p1); G2 = np.array([[[*p0, zn], [*p1, zn]], [[*p0, zt - .012], [*p1, zt - .012]]]); L += rede(G2, 'nicho', np.array([[[.02, .02], [.02, .6]], [[.03, .02], [.03, .6]]]), vira=False)
        return L
    def flor(d): m_ = .012; return placa('flor', .30 - 2 * m_, .36 - 2 * m_, 1, 1, fx - .53 + .15, .10 + fy + m_, zn + .0024, m_, m_)
    def tronco(d):
        r = .078; n = 12 if d else 6; ys_ = np.linspace(.05, 2.30, 11 if d else 3); P = [(yy_, r * (.96 + .05 * math.sin(yy_ * 4.1) - .03 * yy_ / 2.4)) for yy_ in ys_] + [(2.335, .070), (2.36, .086), (2.40, .088)]
        L = torno(P, n, 'tronco', volta=.56, sobe=2.30, ey=.05); Pm = [(0, .0895), (.030, .0885), (.065, .080), (.080, .072)]; L += torno(Pm, n, 'soleira', volta=.56, sobe=.08); return L
    def busto(j):
        def fn(d):
            k = .24; hb = .622; n = 14 if d else 7; P = [(0, .285), (.015, .300), (.13, .315), (.25, .300), (.335, .235), (.395, .130), (.44, .100)]; L = torno([(a_ * k, b_ * k) for a_, b_ in (P if d else P[::2])], n, 'peito%d' % j, volta=.50, sobe=.13, oval=.64); cy, cz = hb * k, .025 * k; L += torno([(.425 * k, .108 * k), (.455 * k, .090 * k), (.52 * k, .082 * k)], n, 'rosto%d' % j, volta=.24, sobe=.018, ey=.004, oval=.92); L += bola((0, cy, cz), (.140 * k, .190 * k, .150 * k), 'rosto%d' % j, n, 8 if d else 5, tam=(.24, .15))
            if d: V = np.array([(0, cy + .035 * k, cz + .146 * k), (-.024 * k, cy - .055 * k, cz + .142 * k), (.024 * k, cy - .055 * k, cz + .142 * k), (0, cy - .050 * k, cz + .186 * k)]); UVn = np.array([(.12, .070), (.115, .062), (.125, .062), (.12, .066)]); F_ = np.array([(0, 1, 3), (0, 3, 2), (1, 2, 3)]); N_ = V - np.array([0, cy, cz]); L.append((V, N_ / np.linalg.norm(N_, axis=1, keepdims=True), 'rosto%d' % j, UVn, F_))
            for s in S2: L += bola((s * .143 * k, cy - .010 * k, cz - .020 * k), (.022 * k, .046 * k, .032 * k), 'rosto%d' % j, 6 if d else 4, 3 if d else 2, em=(.005, .10), tam=(.02, .03))
            # (the wig: a shell open on the face, down to the shoulders, to the jaw, or close as a cap)
            fim = (.34, .52, .60)[j]; ab = (.80, .92, 1.10)[j]; Rx, Rz = ((.200, .195), (.215, .205), (.158, .172))[j]; m = 16 if d else 8; G = []
            for t_ in np.linspace(0, 1, 8 if d else 4):
                if t_ < .55: b_ = t_ / .55; h_ = hb + (.235 if j < 2 else .215) * math.cos(b_ * PI / 2); f_ = math.sin(b_ * PI / 2)
                else: b_ = (t_ - .55) / .45; h_ = hb + (fim - .02 - hb) * b_; f_ = 1 + ((.10, .06, -.04)[j]) * b_
                a_ = np.linspace(ab * min(1, f_ * 1.2) + (.0 if t_ > .3 else 0), TAU - ab * min(1, f_ * 1.2), m + 1); G.append(np.stack([np.sin(a_) * Rx * f_ * k, np.full(m + 1, h_ * k), np.cos(a_) * Rz * f_ * k + cz - .010 * k], -1))
            G = np.array(G); U_ = np.broadcast_to(np.linspace(0, .42, m + 1)[None], G.shape[:2]); V_ = np.broadcast_to(np.linspace(.16, 0, len(G))[:, None], G.shape[:2]); L += rede(G, 'peruca%d' % j, np.stack([U_, V_], -1), vira=True); L += rede(G, 'peruca%d' % j, np.stack([U_, V_], -1), vira=False)
            # (what closes the face under the fringe)
            return L
        return fn
    M = {'cama-altar-%d' % i: (cama(i), dict(apoio1=(xa + .3, h - .02, zf - .12, .30, .16))) for i in range(3)}
    M['nicho-bustos'] = (nicho, {'nicho%d' % (k + 1): (round(-.42 + .21 * k, 3), .10, 0, .17, .34, dn) for k in range(5)}); M['casa-flor'] = (flor, {}); M['tronco-pintado'] = (tronco, dict(gancho1=(0, 1.5, .078, .1, .1)))
    for j in range(3): M['casa-busto-%d' % j] = (busto(j), {})
    return A, M


# =============================== GREGO: the round hearth and the black cups ===============================
# The middle of the house is a ring of clay with a goddess in it; behind it, on a rail, each one's cup by its handle. The black is not a paint: it is the clay's own
# skin, that three fires turned to glass — so a poor potter's cup shines as a rich man's does, and takes the red of the hearth on its lip.
def verniz(w, h, ppm, seed, ss=2):
    """Black gloss on red clay: thin and brown where the brush was dry, the wheel's fine rings under it."""
    M = Mural(w, h, ppm, '#15100e', ss=ss, seed=seed); px = M.px; n = ruido(M.ny, M.nx, .05 * px, seed, 4); b = M.pincel(.030, 0) * .6; q = np.clip(n * .9 + b * .5 - .30, 0, 1); M.c += (lin(hexa('#5e2a16')) - M.c) * (q * .55)[..., None]; M.r = np.clip(.17 + q * .16 + np.abs(b) * .04, .08, 1).astype(F32); y = (np.arange(M.ny) + .5)[:, None] / M.py; M.z += (np.sin(y * TAU / .0042 + n * 2) * .00005 + n * .00012).astype(F32); M.alma = np.broadcast_to(lin(hexa('#b5653a')), M.c.shape).copy(); return M
BARRO_G = '#bd6c3e'
def reserva(M, m, k=1.0):
    """Where the potter left the clay bare: its own red, dull."""
    n = ruido(M.ny, M.nx, .03 * M.px, M.seed + 7, 3); M.c += (lin(hexa(BARRO_G)) * (1 + n * .12)[..., None] - M.c) * (m * k)[..., None]; M.r += (.60 - M.r) * m * k; return M


def carvao(w, h, ppm, seed, ss=2):
    """A burnt stick: black, cracked in squares, white ash on its ridges toward its end (x: along it)."""
    M = Mural(w, h, ppm, '#1b1613', ss=ss, seed=seed); X, Y = np.meshgrid((np.arange(M.nx) + .5) / M.px, (np.arange(M.ny) + .5) / M.py); n = ruido(M.ny, M.nx, .02 * M.px, seed, 4); a, b = X / .021 + n * .55, Y / .013 + ruido(M.ny, M.nx, .025 * M.px, seed + 1, 3) * .5 + .5 * (np.floor(X / .021 + n * .55) % 2); d = np.minimum(np.abs(a % 1 - .5), np.abs(b % 1 - .5)); q = np.clip((.5 - np.maximum(np.abs(a % 1 - .5), np.abs(b % 1 - .5))) / .10, 0, 1); M.z += (np.sqrt(q) * .0022).astype(F32); M.c *= (.30 + .70 * q)[..., None]
    c = np.clip(X / w * 1.5 - .55 + n * .5, 0, 1) * q; M.c += (lin(hexa('#a39a8e')) - M.c) * (c * .75)[..., None]; M.r[:] = .88; return M


def cinzas(L, ppm, seed, ss=2, clara='#aba398'):
    """A bed of ash, L square: pale and soft in its middle, crumbs of coal in it, dark at the edge."""
    M = Mural(L, L, ppm, clara, ss=ss, seed=seed); X, Y = np.meshgrid((np.arange(M.nx) + .5) / M.px - L / 2, (np.arange(M.ny) + .5) / M.py - L / 2); d = np.hypot(X, Y) / (L / 2); n = ruido(M.ny, M.nx, .07 * M.px, seed, 5); g = ruido(M.ny, M.nx, .012 * M.px, seed + 1, 3); M.c *= np.clip(1.06 - .62 * np.clip(d + n * .3, 0, 1.2) ** 2 + g * .10, .12, 1.2)[..., None]; M.z += (n * .006 + g * .0016).astype(F32); M.r[:] = .94; r = np.random.default_rng(seed)
    P = [(r.normal(0, .30) * L / 2 + L / 2, r.normal(0, .30) * L / 2 + L / 2, r.uniform(.005, .016), r.uniform(0, 3)) for _ in range(70)]; q = M.mascara(lambda c, p: [c.drawPath(mo.via(mo.poe([(-1, -.5), (-.2, -.72), (.9, -.42), (1, .3), (.1, .62), (-.8, .45)], x, y, a, k), True), p) for x, y, k, a in P]); M.poe(q, .005, 'chanfro', .004, 'soma'); M.pinta(q, '#201a17', .92, .85); return M


def tocos(n, r0, r1, y0, y1, r, nome, lados, seg, gira=0.0, torto=.02):
    """Sticks lying star-wise in a fire, their ends together at its heart, their tails on the kerb."""
    L = []; g = np.random.default_rng(int(gira * 100) + n)
    for i in range(n):
        a = gira + TAU * i / n + g.uniform(-.42, .42); rr = r * g.uniform(.78, 1.22); c_ = 1.0 if i % 2 == 0 else g.uniform(.50, .72); P = [(math.sin(a + torto * 3 * math.sin(t * 4 + i)) * (r0 + (r1 - r0) * c_ * t), y0 + (y1 - y0) * (t if c_ == 1.0 else .12 * t) + rr * .4, math.cos(a + torto * 3 * math.sin(t * 4 + i)) * (r0 + (r1 - r0) * c_ * t)) for t in np.linspace(1, 0, seg + 1)]; L += varre(P, [rr * (1.0 - .32 * t) for t in np.linspace(0, 1, seg + 1)], lados, nome)
    return L


def grego():
    A = Atlas('morada', 1024, 1024, 440); slip = '#3a2018'
    F = barro(1.10, .27, 860, 201, '#a97a5b', .5, SS); T(F, lambda c, p: mo.onda(c, p, 1.10, .092, .172, 8), slip, .95, .3); [F.risco([(0, y0), (.35, y0 + .002), (.75, y0 - .002), (1.1, y0)], w_, slip, .9) for y0, w_ in ((.080, .008), (.184, .008), (.066, .003), (.198, .003))]; T(F, lambda c, p: [mo.disco(c, p, .069 + i * .1375, .198 + .016, .0058) for i in range(8)], OSSO, .9)
    [F.fumo(x, .235, .13, .10, k_, 5 + i) for i, (x, k_) in enumerate(((.25, .7), (.80, .5)))]; T(F, lambda c, p: mo.ret(c, p, -1, 0, 3, .014), '#6e4e34', .6, .5); A.poe('fora', F)
    B = barro(1.10, .20, 800, 202, '#77503a', .3, SS); Y = (B.ny - np.arange(B.ny) - .5) / B.py; X = (np.arange(B.nx) + .5) / B.px; k = np.clip((Y - .008) / .085, 0, 1)[:, None] + ruido(B.ny, B.nx, .10 * B.px, 6, 4) * .35; k = np.clip(k, 0, 1); B.c = (B.c * (1 - k[..., None] * .90) + lin(hexa(FULIGEM)) * .5 * k[..., None]).astype(F32); B.z -= (np.clip(np.cos(X[None] * TAU / .0733), 0, 1) ** 2 * np.exp(-((Y[:, None] - .022) / .014) ** 2) * .0042).astype(F32); A.poe('boca', B)
    A.poe('cinza', cinzas(.58, 640, 203, SS, '#5d5349')); A.poe('carvao', carvao(.30, .14, 760, 204, SS)); A.poe('regua', lenho(1.40, .085, 700, 205, '#a5774b', '#5c3b22', 'x', .7, 2, SS)); A.poe('cavilha', lenho(.12, .05, 620, 206, '#7e5634', '#3f2715', 'x', .5, 0, SS))
    # the cups, black from the lip to the foot, with one red line at each: on the tall one two eyes, on the deep one the owl between her sprigs, on the child's a hare, all of them small and left in the clay. (The clay bare over
    # half the body made orange lozenges of them, seen from the door: L-2959l)
    bl = '#15100e'; pinta = lambda M: (lambda fn, cor, k_=1.0: M.tinta(M.mascara(fn), cor, k_, .06, .0001))
    def fios(M, h): reserva(M, M.mascara(lambda c, p: [mo.ret(c, p, -1, h - .0085, 9, h - .0045), mo.ret(c, p, -1, .0045, 9, .0095)]))
    C = verniz(.36, .17, 1000, 211, SS); m = pinta(C); fios(C, .17)
    for x in (.09, .27):
        for s in S2: ox = x + s * .026; m(cheio([(ox - s * .019, .096), (ox - s * .006, .105), (ox + s * .009, .106), (ox + s * .022, .101), (ox + s * .010, .090), (ox - s * .005, .0885)]), BARRO_G); m(lambda c, p: mo.disco(c, p, ox + s * .001, .0975, .0060), bl); m(lambda c, p: mo.disco(c, p, ox + s * .001, .0975, .0020), BARRO_G); m(tuf([(ox - s * .022, .108), (ox - s * .004, .1135), (ox + s * .022, .110)], [.0014, .0034, .0014]), BARRO_G)
        m(lambda c, p: mo.louro(c, p, mo.curva([(x - .060, .060), (x - .02, .056), (x + .02, .062), (x + .060, .058)], 14), .017, .0062), BARRO_G, .92)
    C.r += (.17 - C.r) * (C.c.mean(-1) < .02); A.poe('alta', C)
    D = verniz(.46, .135, 1000, 212, SS); m = pinta(D); fios(D, .135)
    for x in (.115, .345):
        for s in S2: m(lambda c, p: mo.louro(c, p, mo.curva([(x + s * .044, .036), (x + s * .051, .062), (x + s * .042, .092)], 12), .019, .0066), BARRO_G, .92)
        m(cheio([(x - .005, .098), (x - .020, .093), (x - .022, .078), (x - .017, .060), (x - .006, .042), (x + .010, .040), (x + .019, .054), (x + .021, .076), (x + .020, .092), (x + .008, .098)]), BARRO_G); m(lambda c, p: [mo.disco(c, p, x + e * .0092, .083, .0070) for e in S2], bl); m(lambda c, p: [mo.disco(c, p, x + e * .0092, .083, .0026) for e in S2], BARRO_G); m(lambda c, p: c.drawPath(mo.via([(x - .0028, .080), (x + .0028, .080), (x, .072)], True), p), bl)
        m(lambda c, p: [mo.oval(c, p, x + (j - 1.5) * .0072 + .0034 * (i % 2), .066 - i * .0062, .0014, .0021) for i in range(4) for j in range(4 - i // 2)], bl); m(tuf([(x + .017, .074), (x + .012, .056), (x + .003, .042)], [.0018, .0034, .001]), bl); m(lambda c, p: [mo.ret(c, p, x + a - .0014, .032, x + a + .0014, .042) for a in (-.005, .005)], BARRO_G)
    A.poe('funda', D)
    E = verniz(.26, .105, 1100, 213, SS); m = pinta(E); fios(E, .105)
    for x in (.065, .195):
        m(varios(cheio([(x - .018, .034), (x - .021, .043), (x - .011, .050), (x + .005, .048), (x + .014, .044), (x + .016, .036), (x + .005, .034)]), cheio([(x + .010, .044), (x + .016, .052), (x + .024, .050), (x + .026, .045), (x + .018, .041)]), tuf([(x + .015, .051), (x + .008, .057), (x + .000, .059)], [.0024, .004, .0016]), tuf([(x + .018, .052), (x + .012, .060), (x + .006, .063)], [.0024, .004, .0016]), tuf([(x - .015, .036), (x - .021, .031), (x - .028, .032)], [.0055, .0032, .0024]), tuf([(x + .011, .036), (x + .019, .032), (x + .025, .034)], [.004, .0024, .0016]), lambda c, p: mo.disco(c, p, x - .022, .046, .0029)), BARRO_G); m(lambda c, p: mo.disco(c, p, x + .0195, .0475, .0011), bl)
    A.poe('crianca', E); A.poe('preto', verniz(.16, .16, 700, 214, SS))
    P = [(0, .322), (.010, .336), (.045, .332), (.185, .320), (.200, .326), (.212, .340), (.235, .349), (.256, .342)]; Q = [(.256, .342), (.267, .322), (.262, .300), (.240, .286), (.190, .280), (.150, .278)]
    def lareira(d): n = 14 if d else 7; L = []; [L.extend(torno(P if d else [P[0], P[2], P[4], P[6], P[7]], n, 'fora', a0=a_, a1=a_ + PI, volta=1.10, sobe=.27) + torno(Q if d else Q[::2] + [Q[-1]], n, 'boca', a0=a_, a1=a_ + PI, volta=1.10, sobe=.20)) for a_ in (0, PI)]; L += disco('cinza', .283, .160, lambda t: .030 * (1 - t * t), 2 * n, 3 if d else 1); return L + tocos(5, .030, .318, .192, .262, .0230, 'carvao', 6 if d else 4, 4 if d else 1, .4)
    yr = .186; zb = -.031
    def regua(d):
        L = bloco((-.692, yr - .038, zb), (.692, yr + .037, zb + .020), .006, dict(Z='regua', Y='regua', y='regua', x='cavilha', X='cavilha'), (6, 1, 1) if d else (1, 1, 1), 2 if d else 1, .0024 if d else 0, 21)
        for k_ in range(8): x = -.595 + 1.19 * k_ / 7; L += varre([(x, yr - .004, zb + .016), (x + .002, yr + .004, zb + .062), (x + .002, yr + .017, zb + .080)], [.0092, .0078, .0096], 6, 'cavilha') if d else varre([(x, yr - .002, zb + .016), (x + .002, yr + .013, zb + .080)], [.0092, .0096], 3, 'cavilha')
        return L
    def taca(nome, fora, dentro, alca, raio, tomba, volta, alto):
        """A cup, hung by its handle: made standing, the handle at its right; then turned about the peg till it hangs from it, its mouth to one side. Its place is the peg."""
        def fn(d):
            n = 18 if d else 9; L = torno(fora if d else fora[::2] + ([fora[-1]] if len(fora) % 2 == 0 else []), n, nome, a0=-PI / 2, a1=PI * 1.5, volta=volta, sobe=alto); L += torno(dentro if d else [dentro[0], dentro[2], dentro[-1]], n, 'preto', volta=.16, sobe=.15) + torno([(0, .0004), (0, fora[0][1])], n, 'preto', volta=.16, sobe=.03)
            H_ = mo.curva(alca, 5 if d else 2); L += varre([(x, y, 0) for x, y in H_], raio, 6 if d else 4, 'preto', oval=.62, tampa=False); t_ = max(alca, key=lambda a: a[0]); return move(move(L, mat(-t_[0] + raio, -t_[1], 0)), mat(rz=tomba))
        return fn
    alta = taca('alta', [(0, .036), (.004, .040), (.010, .0385), (.016, .036), (.032, .044), (.062, .053), (.092, .056), (.120, .053), (.142, .048), (.151, .050), (.154, .0485)], [(.154, .0485), (.151, .0450), (.120, .049), (.062, .048), (.030, .036), (.022, .0004)], [(.047, .138), (.066, .145), (.088, .128), (.095, .094), (.083, .058), (.050, .046)], .0062, 1.44, .36, .17)
    funda = taca('funda', [(0, .040), (.005, .044), (.012, .043), (.018, .042), (.042, .059), (.075, .071), (.102, .074), (.108, .0745), (.111, .073)], [(.111, .073), (.108, .0695), (.070, .064), (.030, .042), (.018, .0004)], [(.071, .096), (.088, .104), (.107, .092), (.108, .070), (.092, .054), (.066, .056)], .0064, 1.36, .46, .135)
    crianca = taca('crianca', [(0, .026), (.005, .030), (.014, .036), (.035, .041), (.058, .036), (.070, .031), (.082, .034), (.085, .033)], [(.085, .033), (.083, .030), (.070, .027), (.040, .036), (.014, .0004)], [(.030, .078), (.046, .084), (.059, .068), (.057, .046), (.038, .032)], .0044, 1.40, .26, .105)
    return A, {'lareira-redonda': (lareira, dict(fogo=(0, .19, 0, .3, .3))), 'regua-tacas': (regua, {'gancho%d' % (k_ + 1): (round(-.595 + 1.19 * k_ / 7, 3), yr + .011, zb + .069, .15, .05) for k_ in range(8)}), 'casa-taca-alta': (alta, {}), 'casa-taca-funda': (funda, {}), 'casa-taca-crianca': (crianca, {})}


# =============================== ASTECA: the three stones, and one small one for each child ===============================
def pedra(c, raio, seed, nome, seg=12, nv=7, bruto=.10, chao=0.0, em=(0.0, 0.0), tam=(.8, .4)):
    """A stone as the hill gave it: round, a face or two broken flat, its foot on the floor."""
    w = ob.onda3(seed, bruto, .28); g = np.random.default_rng(seed); pl = [(np.array([math.cos(t) * math.cos(e), math.sin(e), math.sin(t) * math.cos(e)]), k) for t, e, k in zip(g.uniform(0, TAU, 5), g.uniform(-.2, 1.4, 5), g.uniform(.72, .92, 5))]; a, b = np.meshgrid(np.linspace(-PI, PI, seg + 1), np.linspace(-PI / 2, PI / 2, nv + 1)); u = np.stack([np.sin(a) * np.cos(b), np.sin(b), np.cos(a) * np.cos(b)], -1); k = 1 + w(u); k[:, -1] = k[:, 0]
    for n, h in pl: d = (u * k[..., None]) @ n; k = np.where(d > h, k * h / np.maximum(d, 1e-6), k)
    G = u * k[..., None] * raio + c; G[..., 1] = np.maximum(G[..., 1], chao); return rede(G, nome, np.stack([(a / TAU + .5) * tam[0] + em[0], (b / PI + .5) * tam[1] + em[1]], -1))


def basalto(w, h, ppm, seed, ss=2, cor='#837668'):
    """A stone of the volcano: grey, full of small holes, its ridges paler."""
    M = Mural(w, h, ppm, cor, ss=ss, seed=seed); n = ruido(M.ny, M.nx, .12 * M.px, seed, 5); g = ruido(M.ny, M.nx, .008 * M.px, seed + 1, 2); r = np.random.default_rng(seed); M.c *= (1 + n * .24 + g * .16)[..., None]; M.z += (n * .004 + g * .0006).astype(F32); M.r[:] = .90; P = np.c_[r.uniform(0, w, 900), r.uniform(0, h, 900), r.lognormal(-6.35, .42, 900)]; q = M.mascara(lambda c, p: [mo.oval(c, p, x, y, k, k * .8, x * 9) for x, y, k in P]); M.z -= q * .0022; M.c *= (1 - q * .55)[..., None]; return M


def asteca():
    A = Atlas('morada', 1024, 1024, 600); ink = '#241812'; r = np.random.default_rng(301)
    W1, W2, W3 = 1.084, 1.014, .944
    def degrau(w, h, seed, jeito):
        M = cal(w, h, 740, seed, '#e6dcc6', .5, .8, SS, .2, False)
        if jeito == 0: n = 8; T(M, lambda c, p: mo.greca(c, p, w - .06, .040, .150, n) if False else (c.save(), c.translate(.03, 0), mo.greca(c, p, w - .06, .040, .150, n), c.restore()), ALMAGRE); T(M, lambda c, p: [mo.ret(c, p, 0, .022, w, .030), mo.ret(c, p, 0, .160, w, .166)], ink, .9, .3)
        if jeito == 1: T(M, lambda c, p: [mo.disco(c, p, .045 + i * (w - .09) / 11, .088, .034) for i in range(12)], OCRE); T(M, lambda c, p: [mo.disco(c, p, .045 + i * (w - .09) / 11, .088, .022) for i in range(12)], '#e6dcc6'); T(M, lambda c, p: [mo.disco(c, p, .045 + i * (w - .09) / 11, .088, .012) for i in range(12)], ALMAGRE); T(M, lambda c, p: [mo.ret(c, p, 0, .036, w, .042), mo.ret(c, p, 0, .134, w, .140)], ink, .9, .3)
        if jeito == 2: T(M, lambda c, p: [c.drawPath(mo.via([(.03 + i * (w - .06) / 13, .045), (.03 + (i + .5) * (w - .06) / 13, .125), (.03 + (i + 1) * (w - .06) / 13, .045)], True), p) for i in range(13)], AZUL, .9); T(M, lambda c, p: [mo.ret(c, p, 0, .030, w, .038), mo.ret(c, p, 0, .132, w, .138)], ink, .9, .3)
        # (the red of its edge, rubbed with a pebble till it shines a little)
        q = M.mascara(lambda c, p: mo.ret(c, p, -1, h - .036, 9, h + 1)); M.tinta(q, ALMAGRE, 1, .15); M.r += (.46 - M.r) * q; return M.anos()
    A.poe('d0', degrau(W1, .222, 302, 0)); A.poe('d1', degrau(W2, .205, 303, 1)); A.poe('d2', degrau(W3, .200, 304, 2)); Tp = cal(1.084, .17, 420, 305, '#e2d7be', .6, .8, SS, .3, False); T(Tp, lambda c, p: mo.ret(c, p, -1, -.1, 9, .016), ALMAGRE); A.poe('topo', Tp.anos()); A.poe('lado', cal(.45, .63, 330, 306, '#e2d7be', .8, 1.1, SS, .4).lasca(.02, 3, .5))
    A.poe('basalto', basalto(.80, .40, 420, 307, SS)); K = barro(.60, .60, 470, 308, '#6e4230', .0, SS); X, Y = np.meshgrid((np.arange(K.nx) + .5) / K.px - .30, (np.arange(K.ny) + .5) / K.py - .30); d = np.hypot(X, Y) / .30; n = ruido(K.ny, K.nx, .07 * K.px, 9, 4); q = np.clip(1.12 - d * 1.25 + n * .35, 0, 1); K.c += (lin(hexa('#2a1f1a')) - K.c) * (q * .80)[..., None]; q = np.clip((d + n * .10 - .82) / .14, 0, 1); K.c += (lin(hexa(FULIGEM)) - K.c) * (q * .85)[..., None]; q = np.clip(.62 - np.hypot((X - .04) / .17, (Y + .03) / .12) + n * 1.1 + ruido(K.ny, K.nx, .022 * K.px, 12, 3) * .45, 0, 1); K.c += (lin(hexa('#cdb890')) - K.c) * (q * .34)[..., None];  # (the flour of the last cakes, one stain with no line round it: two rings on it were an eight, L-2959l)
    K.r = np.clip(K.r - .22 * np.clip(1.1 - d, 0, 1), 0, 1); A.poe('comal', K)
    U = barro(.24, .24, 420, 309, '#3c2a22', 0, SS); A.poe('preto', U); A.poe('cinza', cinzas(.50, 420, 310, SS, '#5b5148')); A.poe('carvao', carvao(.30, .14, 520, 311, SS))
    # the small ones: seven of clay, one for each who was born here, each with the tool of who made it
    CORPO = (('#e6dcc6', ALMAGRE, ink), (ALMAGRE, '#e6dcc6', ink), ('#e6dcc6', AZUL, ALMAGRE), (OCRE, ALMAGRE, ink))
    for j, (cr, b1, b2) in enumerate(CORPO):
        M = cal(.30, .20, 640, 320 + j, cr, .3, .4, SS, .12, False); T(M, lambda c, p: [mo.ret(c, p, -1, .012, 1, .024), mo.ret(c, p, -1, .150, 1, .157)], b1); T(M, lambda c, p: mo.ret(c, p, -1, .028, 1, .031), b2)
        if j % 2: T(M, lambda c, p: [c.drawPath(mo.via([(i * .03, .050), (i * .03 + .015, .066), (i * .03 + .03, .050), (i * .03 + .015, .034)], True), p) for i in range(10)], b1); T(M, lambda c, p: [mo.disco(c, p, i * .03 + .015, .050, .0032) for i in range(10)], b2)
        else: T(M, lambda c, p: [mo.ret(c, p, .006 + i * .03, .036, .014 + i * .03, .060) for i in range(10)], b1); T(M, lambda c, p: [mo.ret(c, p, .021 + i * .03, .042, .025 + i * .03, .054) for i in range(10)], b2)
        T(M, lambda c, p: [mo.disco(c, p, .15 + a, .140 - .9 * abs(a), .0042) for a in np.linspace(-.036, .036, 9)], OCRE if j != 3 else OSSO); A.poe('corpo%d' % j, M.anos())
    for j, pele in enumerate(('#a9623e', '#bd7a4c')):
        M = cal(.20, .11, 800, 330 + j, pele, .2, .3, SS, .08, False); c_ = .10; T(M, lambda c, p: [mo.oval(c, p, c_ + s * .0165, .0600, .0082, .0048) for s in S2], OSSO); T(M, lambda c, p: [mo.disco(c, p, c_ + s * .0165, .0600, .0036) for s in S2], ink); [M.risco([(c_ + s * .0085, .0692), (c_ + s * .0165, .0704), (c_ + s * .0255, .0668)], .0021, ink) for s in S2]; T(M, lambda c, p: mo.oval(c, p, c_, .0370, .0085, .0038), ALMAGRE); T(M, lambda c, p: [mo.ret(c, p, c_ + s * .022 - .004, .044, c_ + s * .022 + .004, .0475) for s in S2], AZUL if j else ALMAGRE); A.poe('rosto%d' % j, M)
    A.poe('cabelo', cal(.20, .10, 500, 333, '#2a1d17', .1, .4, SS, .0)); A.poe('pau', lenho(.22, .06, 600, 334, '#8c6440', '#4a2f1c', 'x', .3, 0, SS)); Rd = Mural(.12, .12, 700, '#c9ab6c', ss=SS, seed=335); X, Y = np.meshgrid((np.arange(Rd.nx) + .5) / Rd.px, (np.arange(Rd.ny) + .5) / Rd.py); g_ = np.minimum(np.abs(((X + Y) / .012) % 1 - .5), np.abs(((X - Y) / .012) % 1 - .5)); Rd.c *= (.30 + .70 * np.clip((.17 - g_) / .05, 0, 1))[..., None]; Rd.z += np.clip((.17 - g_) / .05, 0, 1).astype(F32) * .001; A.poe('rede', Rd)
    zb = -.225 + .004
    def altar(d):
        L = []; F_ = ((W1, 0, .22, .217), (W2, .19, .42, .075), (W3, .39, .614, -.065))
        for k_, (w, y0, y1, z1) in enumerate(F_): L += bloco((-w / 2, y0, zb), (w / 2, y1, z1), .018, dict(Z='d%d' % k_, Y='topo', x='lado', X='lado'), (4, 1, 1) if d else (1, 1, 1), 3 if d else 1, .003 if d else 0, 350 + k_)
        return L
    def pedras(d):
        L = []; s_, v_ = (11, 7) if d else (6, 4)
        for i, a in enumerate((PI, PI + TAU / 3, PI - TAU / 3)): L += pedra((math.sin(a) * .200, .108, math.cos(a) * .200), ((.122, .134, .106), (.108, .128, .124), (.116, .136, .110))[i], 360 + i, 'basalto', s_, v_, .26)
        L += disco('cinza', .215, .004, lambda t: .030 * (1 - t * t), 18 if d else 8, 2 if d else 1); return L + tocos(3, .02, .325, .035, .030, .022, 'carvao', 6 if d else 4, 4 if d else 1, .02)
    def comal(d): n = 26 if d else 12; L = disco('comal', .247, .262, lambda t: .010 * t ** 3, n, 4 if d else 1); L += torno([(.246, .240), (.258, .251), (.270, .253), (.274, .248)][:: 1 if d else 3], n, 'preto', volta=.24, sobe=.03); L += torno([(.274, .248), (.272, .2455)], n, 'preto', volta=.24, sobe=.02); L += disco('preto', .240, .246, lambda t: -.008 * (1 - t * t), n, 1, centro=(.12, .12), vira=True); return L
    def boneco(j, corpo, rosto, alto, ferr):
        """A small one of clay: a body like a bell, a round head, the hair cut straight; in its hand the tool of who made it (.17 to .30 m)."""
        def fn(d):
            k = alto; n = 12 if d else 7; P = [(0, .185), (.03, .200), (.20, .180), (.42, .135), (.56, .150), (.62, .110), (.655, .055)]; L = torno([(a * k, b * k) for a, b in (P if d else [P[0], P[3], P[4], P[6]])], n, 'corpo%d' % corpo, volta=.30, sobe=.18, oval=.72); L += bola((0, .785 * k, .008 * k), (.135 * k, .150 * k, .125 * k), 'rosto%d' % rosto, n, 6 if d else 4, tam=(.20, .11))
            # (the hair: a cap open on the face)
            m = 10 if d else 6; G = []
            for t_ in np.linspace(0, 1, 5 if d else 3): b_ = t_ * 1.95; ab = 1.05 * min(1, max(0, (b_ - .55) / .45)); a_ = np.linspace(ab, TAU - ab, m + 1); G.append(np.stack([np.sin(a_) * math.sin(b_) * .152 * k, np.full(m + 1, (.785 + .176 * math.cos(b_)) * k), np.cos(a_) * math.sin(b_) * .150 * k + .002 * k], -1))
            G = np.array(G); Uv = np.stack([np.broadcast_to(np.linspace(0, .2, m + 1)[None], G.shape[:2]), np.broadcast_to(np.linspace(.1, 0, len(G))[:, None], G.shape[:2])], -1); L += rede(G, 'cabelo', Uv, vira=True) + rede(G, 'cabelo', Uv)  # (both its sides: from beside the face one looked into it and through: L-2958)
            for s in S2: L += varre([(s * .125 * k, .565 * k, .02 * k), (s * .205 * k, .470 * k, .060 * k), (s * .155 * k, .410 * k, .125 * k)], [.036 * k, .031 * k, .028 * k], 5 if d else 3, 'rosto%d' % rosto, volta=.05)
            hx, hy, hz = .160 * k, .415 * k, .135 * k; f = 5 if d else 3
            if ferr in ('machado', 'coa', 'fuso', 'martelo'): L += varre([(hx, hy - (.26 if ferr != 'fuso' else .16) * k, hz), (hx, hy + (.36 if ferr != 'fuso' else .20) * k, hz + .01 * k)], .017 * k if ferr != 'fuso' else .009 * k, f, 'pau')
            if ferr == 'machado' and not d: L += varre([(hx - .05 * k, hy + .285 * k, hz + .005 * k), (hx + .105 * k, hy + .285 * k, hz + .005 * k)], .045 * k, 4, 'basalto')
            if ferr == 'machado' and d: L += bloco((hx - .050 * k, hy + .24 * k, hz - .018 * k), (hx + .105 * k, hy + .33 * k, hz + .028 * k), .012 * k, dict(Z='basalto', x='basalto', X='basalto', Y='basalto', y='basalto', z='basalto'), (1, 1, 1), 1)
            if ferr == 'coa': L += figura([(hx - .012 * k, hy - .16 * k), (hx - .050 * k, hy - .24 * k), (hx - .030 * k, hy - .36 * k), (hx + .012 * k, hy - .38 * k), (hx + .022 * k, hy - .20 * k)], 'pau', hz + .012 * k, .022 * k, em=(.02, .02 - hy + .38 * k))
            if ferr == 'martelo' and not d: L += varre([(hx - .07 * k, hy + .29 * k, hz + .005 * k), (hx + .07 * k, hy + .29 * k, hz + .005 * k)], .045 * k, 4, 'pau')
            if ferr == 'martelo' and d: L += bloco((hx - .070 * k, hy + .25 * k, hz - .030 * k), (hx + .070 * k, hy + .33 * k, hz + .040 * k), .010 * k, dict(Z='pau', x='pau', X='pau', Y='pau', y='pau', z='pau'), (1, 1, 1), 1)
            if ferr == 'fuso': L += bola((hx, hy + .02 * k, hz), (.050 * k, .068 * k, .050 * k), 'corpo0', 7 if d else 4, 4 if d else 2, em=(.02, .10), tam=(.05, .03)); L += torno([(0, .046 * k), (.014 * k, .044 * k), (.018 * k, .008 * k)], 8 if d else 5, 'preto', hx, hz, hy - .10 * k)
            if ferr == 'rede': X_, Y_ = np.meshgrid(np.linspace(0, 1, (5 if d else 2) + 1), np.linspace(0, 1, (5 if d else 2) + 1)); G = np.stack([(-.02 + .20 * X_ + .03 * np.sin(Y_ * 5)) * k, (.10 + .36 * Y_) * k, (.150 + .055 * np.sin(X_ * PI) * (1 - .6 * Y_) + .012 * np.sin(X_ * 14)) * k], -1); L += rede(G, 'rede', np.stack([X_ * .10, Y_ * .11], -1)); L += rede(G, 'rede', np.stack([X_ * .10, Y_ * .11], -1), vira=True)
            if ferr == 'pote': L += torno([(a * k, b * k) for a, b in ((0, .03), (.04, .075), (.10, .078), (.135, .045), (.155, .058))], 9 if d else 5, 'corpo1', 0, .165 * k, .30 * k, volta=.30, sobe=.12); L += disco('preto', .050 * k, .448 * k, lambda t: 0, 8 if d else 5, 1, 0, .165 * k, centro=(.1, .1))
            if ferr == 'escudo': L += move(disco('corpo3', .125 * k, .010 * k, lambda t: -.020 * k * t * t, 12 if d else 7, 2 if d else 1, centro=(.15, .06)), mat(.150 * k, .36 * k, .170 * k, rx=PI / 2)); L += move(disco('preto', .125 * k, -.012 * k, lambda t: 0, 12 if d else 7, 1, centro=(.1, .1), vira=True), mat(.150 * k, .36 * k, .170 * k, rx=PI / 2))
            return L
        return fn
    M = {'altar-miniaturas': (altar, {}), 'tres-pedras': (pedras, dict(fogo=(0, .05, 0, .3, .3))), 'casa-comal': (comal, dict(apoio1=(0, .272, 0, .38, .38)))}
    n = 0
    for k_, (w, y, z, m) in enumerate(((.32, .22, .142, 3), (.42, .42, .005, 2), (.42, .614, -.140, 2))):
        for i in range(m): n += 1; M['altar-miniaturas'][1]['apoio%d' % n] = (round((i - (m - 1) / 2) * w, 3), y, z, .12, .11)
    for j, (corpo, rosto, ferr) in enumerate(((0, 0, 'machado'), (1, 1, 'fuso'), (2, 0, 'rede'), (3, 0, 'coa'), (1, 1, 'pote'), (0, 0, 'martelo'), (2, 0, 'escudo'))): M['casa-miniatura-' + ferr] = (boneco(j, corpo, rosto, .24, ferr), {}) + ((True,) if ferr == 'coa' else ())
    return A, M


# =============================== NÓRDICO: the two posts the fire burns between ===============================
def trancado(M, fios, alto=.0085, vao=1.42, cores=None, fundo=-.0062, veio=True):
    """Strands over and under one another, carved out of the wood: [(distance to its line, its width, how far to the front) …], each a field; at every point the foremost whose groove covers it is seen."""
    F_ = np.full(M.z.shape, -9., F32); D = np.ones_like(F_); C = np.zeros(F_.shape, np.int8)
    for f, (d, w, fr) in enumerate(fios): d = np.broadcast_to(d / (w / 2), F_.shape); g = (d < vao) & (np.broadcast_to(fr, F_.shape) > F_); F_ = np.where(g, fr, F_).astype(F32); D = np.where(g, d, D).astype(F32); C = np.where(g, f, C)
    g = F_ > -9; q = np.clip((1 - D) * 8, 0, 1) * g; h = np.sqrt(np.clip(1 - D * D, 0, 1)); h = h - (.16 * np.exp(-((D - .66) / .085) ** 2) if veio else 0); M.z = np.where(g, np.where(D < 1, -.0032 + F_ * .0011 + h * alto, np.minimum(M.z, fundo)), M.z).astype(F32)
    if cores: L = np.array([lin(hexa(c)) for c in cores], F32); b = (1 + M.pincel(.02, 1.4) * .20)[..., None]; M.c += (L[C % len(cores)] * b - M.c) * (q * .55 * np.clip(.78 + M.pincel(.012, 1.2) * .5 + (h - .6) * .3, 0, 1))[..., None]
    return M


def cordao(M, P, larg, alto, cor, vao=1.35, base=-.0032):
    """One strand along any line (a tendril, a wave): round, whole, its groove cut round it. larg: a width or widths along it."""
    P = np.asarray(P, float); larg = np.broadcast_to(np.asarray(larg, float), (len(P),)) if np.ndim(larg) == 0 else np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(larg)), larg); fita = lambda k: M.mascara(lambda c, p: c.drawPath(mo.fita(P, larg * k, (1, 1)), p)); g = fita(vao); M.z = np.where(g > .5, np.minimum(M.z, -.0062), M.z).astype(F32); z = np.full_like(M.z, -9.); m0 = None
    for i in range(7): u = 1 - i / 7; m = fita(u); m0 = m if m0 is None else m0; z = np.where(m > .5, base + alto * math.sqrt(max(0, 1 - u * u)), z)
    z = ob.borra(np.where(z < -8, base, z).astype(F32), max(.6, float(larg.mean()) * M.px / 16), False, False); M.z = np.where(m0 > .5, z, M.z).astype(F32); M.c += (lin(hexa(cor)) * (1 + M.pincel(.02, 1.4) * .20)[..., None] - M.c) * (m0 * .55 * np.clip(.80 + M.pincel(.012, 1.2) * .5, 0, 1))[..., None]; return M


def nordico():
    A = Atlas('morada', 1024, 2048, 1080); W, H = .146, 1.828; xc = W / 2
    def tronco_(seed, clara='#72503a', escura='#2f1e13'):
        M = lenho(W, H, 1080, seed, clara, escura, 'y', .7, 2, SS, .24); n = ob.rumo(M.ny, M.nx, .10 * M.px, .035 * M.px, PI / 2, seed + 3) if hasattr(ob, 'rumo') else 0; M.z += (n * .0022).astype(F32)
        # (the axe: long shallow facets, their edges)
        r = np.random.default_rng(seed + 9)
        for y0 in np.arange(.02, H, .062): x0 = r.uniform(0, W); q = M.mascara(lambda c, p: mo.oval(c, p, x0, y0, .034, .046, r.uniform(-.3, .3))); M.z -= M.secao(q, 'suave', .03) * .0014
        return M
    def aneis_(M, ys):
        for y0 in ys: q = M.mascara(lambda c, p: mo.ret(c, p, -1, y0, 1, y0 + .026)); M.z = np.where(q > .5, .0035, M.z).astype(F32); g = M.mascara(lambda c, p: [mo.ret(c, p, -1, y0 - .005, 1, y0), mo.ret(c, p, -1, y0 + .026, 1, y0 + .031)]); M.z = np.where(g > .5, -.005, M.z).astype(F32); c_ = M.mascara(lambda c, p: [c.drawPath(mo.fita([(x, y0), (x + .016, y0 + .026)], .0032), p) for x in np.arange(-.02, W, .0125)]); M.z -= c_ * .0030; M.c *= (1 - c_ * .45)[..., None]
    def fim(M):  # (what the smoke and thirty winters of hands left: dark in every hollow, the ridges rubbed pale)
        f_ = np.clip(M.fundos(.006) + .5 * M.fundos(.016), 0, 1); M.c *= (1 - .72 * f_)[..., None]; q = M.quinas(.004); M.c *= (1 + q * .32)[..., None]; M.r = np.clip(M.r - q * .16 + f_ * .12, .3, 1).astype(F32); g = M.beira(.010); M.c *= (1 + g * .22)[..., None]; return M
    y0, y1 = .455, 1.555; t = np.linspace(0, 1, 900); V_ = []; verm, ocre_, cru = '#9a3f2a', '#b98a45', '#8c6440'
    def olho(M, x, y, k): q = M.mascara(lambda c, p: mo.disco(c, p, x, y, .0062 * k)); M.z = np.where(q > .5, .0045, M.z).astype(F32); q = M.mascara(lambda c, p: mo.disco(c, p, x, y, .0030 * k)); M.z -= q * .004; M.c *= (1 - q * .7)[..., None]
    def talha(M, L, cor, alto=.0085, liso=True, r=.010, gr=.010):  # (a flat shape left standing, its edges rounded, its groove round it)
        P = mo.curva(np.asarray(L, float), 8, True) if liso else np.asarray(L, float); g = M.mascara(lambda c, p: c.drawPath(mo.via(P, True), p)); g2 = np.maximum(g, M.mascara(lambda c, p: c.drawPath(mo.via(P, True), mo.traca(p, gr)))); M.z = np.where(g2 > .5, np.minimum(M.z, -.0062), M.z).astype(F32); M.z = np.where(g > .5, -.0024 + M.secao(g, 'redondo', r) * alto, M.z).astype(F32); M.c += (lin(hexa(cor)) - M.c) * (g * .55)[..., None]; return g
    def cabeca_(M, x, y, w, ang, vira, cor):
        """A beast's head at the end of its own ribbon, w wide there, looking along ang: a long muzzle a little open, a curled nose, a pointed eye, the lock of its mane back over its neck."""
        ca, sa = math.cos(ang), math.sin(ang); q = lambda L: [(x + (a * ca - b * vira * sa) * w, y + (a * sa + b * vira * ca) * w) for a, b in L]
        cordao(M, mo.curva(q([(.75, .55), (.20, 1.05), (-.55, 1.15), (-1.05, .80), (-.80, .42), (-.42, .62)]), 10), [.42 * w, .40 * w, .30 * w, .16 * w], .0062, cor)
        talha(M, q([(-.25, -.50), (.55, -.58), (1.30, -.62), (2.15, -.56), (2.75, -.62), (3.05, -.44), (2.70, -.26), (1.95, -.22), (1.10, -.10), (.2, 0)]), cor, .0070, r=.007); talha(M, q([(-.30, .45), (.45, .70), (1.05, .88), (1.60, .72), (2.20, .42), (2.80, .36), (3.20, .62), (3.50, .52), (3.52, .18), (3.10, .02), (2.30, .02), (1.50, -.02), (.80, -.10), (-.25, -.30)]), cor, .0088, r=.009)
        e = M.mascara(cheio(q([(.95, .30), (1.35, .52), (1.80, .30), (1.35, .20)]))); M.z = np.where(e > .5, .0052, M.z).astype(F32); M.c += (lin(hexa('#e2cfa0')) - M.c) * (e * .6)[..., None]; e = M.mascara(lambda c, p: mo.disco(c, p, *q([(1.36, .34)])[0], .12 * w)); M.z -= e * .004; M.c *= (1 - e * .8)[..., None]; e = M.mascara(tuf(q([(3.18, .44), (3.02, .34), (3.16, .24), (3.28, .34)]), [.09 * w, .10 * w, .04 * w])); M.z -= e * .0028; e = M.mascara(tuf(q([(.70, .62), (.35, .20), (.62, -.40)]), [.05 * w, .10 * w, .05 * w])); M.z -= e * .0024
    def campo(M):  # (the sunk field the carving stands in)
        q = M.mascara(lambda c, p: c.drawRoundRect(__import__('skia').Rect.MakeLTRB(.010, y0, W - .010, y1), .016, .016, p)); M.z = np.where(q > .5, -.0060 + M.z * .3, M.z).astype(F32); M.c *= (1 - q * .30)[..., None]
    for j in range(4):
        M = tronco_(401 + j * 7); nua = M.c.copy(); campo(M); Y = ((M.ny - np.arange(M.ny) - .5) / M.py)[:, None]; X = ((np.arange(M.nx) + .5) / M.px)[None]; e0, e1 = y0 + .020, y1 - .100; u = (Y - e0) / (e1 - e0); fora = np.maximum(np.maximum(e0 - Y, Y - e1), 0)
        def fio(xf, w, fr, a=e0, b_=e1):  # (a strand that only climbs: its line's x at each height)
            yy = Y[:, 0]; x_ = xf(yy); dx = np.gradient(x_, yy); d = np.abs(X - x_[:, None]) / np.sqrt(1 + dx * dx)[:, None]; return np.hypot(d, np.maximum(np.maximum(a - Y, Y - b_), 0)), np.maximum(w(yy)[:, None] if callable(w) else w, 1e-4), fr(yy)[:, None]
        if j == 0:  # a braid of three
            f_ = lambda yy: (yy - e0) / (e1 - e0); trancado(M, [fio(lambda yy, f=f: xc + .040 * np.sin(TAU * (f_(yy) * 5.25 + f / 3)), .0220, lambda yy, f=f: np.cos(2 * TAU * (f_(yy) * 5.25 + f / 3))) for f in range(3)], cores=(verm, ocre_, cru)); cabeca_(M, xc + .040 * math.sin(TAU * 5.25), e1 + .002, .0220, 2.35, -1, verm)
        elif j == 1:  # the great beast in loops, and the thin one through them
            f_ = lambda yy: (yy - e0) / (e1 - e0); larga = lambda yy: np.interp(f_(yy), [0, .06, .5, .92, 1], [.008, .026, .036, .031, .027]); trancado(M, [fio(lambda yy: xc + .044 * np.sin(TAU * f_(yy) * 2.75 - .3), larga, lambda yy: .62 * np.cos(TAU * f_(yy) * 5.5)), fio(lambda yy: xc - .049 * np.sin(TAU * f_(yy) * 5.5 + .5), .0098, lambda yy: -.62 * np.cos(TAU * f_(yy) * 5.5), e0 + .03, e1 - .02)], cores=(verm, ocre_))
            for i in range(34): yy = e0 + .06 + i * .0268; x_ = xc + .044 * math.sin(TAU * f_(yy) * 2.75 - .3); g = M.mascara(tuf([(x_ - .005, yy - .004), (x_ + .001, yy), (x_ + .006, yy + .004)], [.001, .0024, .001])); M.z -= g * .0022
            cabeca_(M, xc + .044 * math.sin(TAU * 2.75 - .3), e1 + .002, .0270, .95, 1, verm)
        elif j == 2:  # the tree, its tendrils in pairs, two birds on it
            tr = np.linspace(0, 1, 60)
            for i in range(6):
                yy = y0 + .075 + i * .148
                for s in S2: S = mo.espiral(xc + s * .036, yy + .058, .0265, .0050, -PI / 2, s * 1.35, 60); cordao(M, np.vstack([mo.bez((xc + s * .004, yy - .022), (xc + s * .012, yy + .004), (xc + s * .020, yy + .026), S[0], 14)[:-1], S]), [.0135, .0110, .0095, .0080], .0070, (verm, ocre_)[i % 2]); talha(M, [(xc + s * .010, yy - .010), (xc + s * .034, yy - .002), (xc + s * .052, yy + .016), (xc + s * .034, yy + .018), (xc + s * .016, yy + .008)], cru, .0060, r=.006, gr=.004); e = M.mascara(tuf([(xc + s * .014, yy - .004), (xc + s * .032, yy + .008), (xc + s * .047, yy + .014)], [.0014, .0022, .0008])); M.z -= e * .0024
            cordao(M, np.stack([xc + .004 * np.sin(tr * 19), y0 + .015 + (y1 - y0 - .20) * tr], 1), [.0230, .0200, .0165, .0110], .0090, cru)
            for s in S2:
                x, y = xc + s * .036, y1 - .110; talha(M, [(x - s * .026, y + .060), (x - s * .046, y + .050), (x - s * .026, y + .047)], ocre_ if s < 0 else verm, .0050, False, r=.004, gr=.003); talha(M, [(x - s * .030, y + .052), (x - s * .020, y + .066), (x - s * .004, y + .060), (x + s * .012, y + .038), (x + s * .024, y + .008), (x + s * .030, y - .034), (x + s * .010, y - .006), (x - s * .012, y + .008), (x - s * .020, y + .030)], verm if s < 0 else ocre_, .0088, r=.011); olho(M, x - s * .018, y + .054, .75)
                n = M.mascara(lambda c, p: [c.drawPath(mo.fita(mo.bez((x - s * .004 + s * k_ * .007, y + .034 - k_ * .010), (x + s * .006 + s * k_ * .006, y + .018 - k_ * .011), (x + s * .012 + s * k_ * .005, y + .002 - k_ * .011), (x + s * .015 + s * k_ * .004, y - .012 - k_ * .009), 10), .0024), p) for k_ in range(3)]); M.z -= n * .0028
        else:  # a chain of rings, and over it the ship
            yc = [y0 + .070 + i * .098 for i in range(8)]; a_, b_ = .047, .058; An = []
            for yy in yc: ux, uy = (X - xc) / a_, (Y - yy) / b_; r_ = np.hypot(ux, uy) + 1e-6; gr = np.hypot(ux / a_, uy / b_) / r_; An.append((np.abs(r_ - 1) / np.maximum(gr, 1e-6), .0140, np.where(ux > 0, 1, -1) * uy / r_ * .9))
            trancado(M, An, .0084, cores=(verm, ocre_)); [talha(M, [(xc, yy + .017), (xc + .014, yy), (xc, yy - .017), (xc - .014, yy)], cru, .0075, False, r=.010, gr=.004) for yy in yc]; ys = y1 - .185; tr = np.linspace(0, 1, 60)
            for k_ in range(2): cordao(M, np.stack([.016 + (W - .032) * tr, ys - .024 - k_ * .016 + .0046 * np.sin(tr * 1.5 * TAU + .6 + k_ * .5)], 1), .0056, .0042, cru)  # (two long, low swells: three rows of five short ones read as five letters S from the door — no letter, no sign: L-2958b)
            g = talha(M, [(xc - .044, ys + .062), (xc + .044, ys + .062), (xc + .044, ys + .145), (xc - .044, ys + .145)], OSSO, .0062, False, r=.02, gr=.004); f_ = M.mascara(lambda c, p: [mo.ret(c, p, xc - .044 + i * .0176, ys + .062, xc - .044 + (i + .5) * .0176, ys + .145) for i in range(5)]); M.c += (lin(hexa(verm)) - M.c) * (f_ * g * .8)[..., None]; cordao(M, [(xc, ys + .02 + i * .0045) for i in range(31)], .0064, .0098, cru)
            for s in S2: cordao(M, [(xc + s * a, ys + .150 - abs(b) * .1) for a, b in ((-.050, 0), (.0, 0), (.050, 0))], .0052, .0070, cru)
            [cordao(M, np.vstack([[(xc + s * .044, ys + .030), (xc + s * .056, ys + .046)], mo.espiral(xc + s * .050, ys + .064, .0125, .0030, -PI / 2 + s * .5, s * 1.2, 40)]), [.0100, .0068, .0052], .0072, ocre_) for s in S2]; talha(M, [(xc - .056, ys + .050), (xc - .046, ys + .020), (xc - .026, ys + .002), (xc, ys - .004), (xc + .026, ys + .002), (xc + .046, ys + .020), (xc + .056, ys + .050), (xc + .036, ys + .030), (xc, ys + .022), (xc - .036, ys + .030)], ocre_, .0092, r=.010); g = M.mascara(varios(tuf([(xc - .046, ys + .030), (xc - .024, ys + .014), (xc, ys + .009), (xc + .024, ys + .014), (xc + .046, ys + .030)], .0016))); M.z -= g * .0024
        l_ = M.c.mean(-1) / np.maximum(nua.mean(-1), 1e-4); g_ = np.clip(.72 + .5 * ruido(M.ny, M.nx, .035 * M.px, 477 + j, 4) + .55 * M.quinas(.004), .38, 1)  # (the paint of a grandfather: rubbed off the ridges by hands and smoke, left in patches. Whole and bright on a black ground, the carving was a printed tape — L-2959o)
        M.c += (nua * np.clip(l_, .22, 1.5)[..., None] - M.c) * g_[..., None]; aneis_(M, (.402, 1.580)); A.poe('frente%d' % j, fim(M))
    for j in range(2): M = tronco_(441 + j * 5); aneis_(M, (.402, 1.580)); A.poe('lado%d' % j, fim(M))
    def poste(j):
        def fn(d): L = bloco((-.073, .020, -.073), (.073, 1.85, .073), .014, dict(Z='frente%d' % j, z='lado1', x='lado0', X='lado1'), (1, 1, 1), 2 if d else 1); return L + pe(d)
        return fn
    A.poe('pe', basalto(.30, .10, 520, 460, SS, '#7b776f')); A.poe('cavilha', lenho(.12, .05, 620, 461, '#8c6440', '#4a2f1c', 'x', .5, 0, SS))
    def pe(d): return pedra((0, .010, 0), (.0745, .034, .0745), 462, 'pe', 9 if d else 5, 4 if d else 2, .05, 0, tam=(.30, .10))
    def ganchos(d):
        L = []
        for i in range(6): s = 1 if i % 2 else -1; y = 1.56 + .05 * (i // 2) - (.0 if i < 2 else 0); z = (-.032, .032, .0)[i // 2]; L += varre([(s * .066, y, z), (s * .100, y + .010, z), (s * .118, y + .026, z)], [.0095, .0082, .0100], 6 if d else 4, 'cavilha')
        return L
    M = {'poste-entalhado-%d' % j: (poste(j), dict(riscos=(0, .3, -.074, .13, .02))) for j in range(4)}; M['casa-ganchos'] = (ganchos, {'gancho%d' % (i + 1): ((.106 if i % 2 else -.106), round(1.572 + .05 * (i // 2), 3), (-.032, .032, .0)[i // 2], .06, .06) for i in range(6)}); return A, M


# =============================== PRIMEIRAS CIDADES: the white wall, the white bed ===============================
def classico():
    A = Atlas('morada', 2048, 1024, 500); W, H = 1.80, 1.30
    P = cal(W, H, 500, 501, '#f5f0e4', .30, 1.6, SS, .06, False); P.c += (P.c.mean((0, 1)) - P.c) * .4; X, Y = np.meshgrid((np.arange(P.nx) + .5) / P.px, (P.ny - np.arange(P.ny) - .5) / P.py)
    # (a hundred coats: the finger tips of who spread it, in arcs; and under the last, the ghost of a painted net of lozenges that a grandmother made)
    g = np.random.default_rng(5); L = [(g.uniform(.1, W - .1), g.uniform(.05, H), g.uniform(.16, .34), g.uniform(.3, 1.2)) for _ in range(34)]; q = P.mascara(lambda c, p: [c.drawPath(mo.fita([(x + math.cos(a + t * 1.3) * r_ + dx, y + math.sin(a + t * 1.3) * r_) for t in np.linspace(0, 1, 16)], [.001, .009, .008, .001]), p) for x, y, r_, a in L for dx in (0, .016, .032)]); P.z -= borra(q, .002 * P.px, False, False) * .0010; k = .045
    q = P.mascara(lambda c, p: [c.drawPath(mo.via([(x, y), (x + k, y + k * .9), (x, y + 1.8 * k), (x - k, y + k * .9)], True), mo.traca(p, .011)) for i, x in enumerate(np.arange(.30, 1.5, .09)) for y in (.055, .055 + 1.8 * k)]); P.tinta(q, ALMAGRE, .62, .7); P.risco([(.22, .035), (.9, .038), (1.58, .034)], .010, ALMAGRE, .75, .6); P.risco([(.22, .238), (.9, .235), (1.58, .240)], .008, ALMAGRE, .70, .6); P.anos(); P.lasca(.02, 13, .22); A.poe('parede', P)
    F = cal(1.90, .30, 480, 502, '#ebe3d2', .8, 1.4, SS, .24, False); u = 1.90 / 21; T(F, lambda c, p: [c.drawPath(mo.via([(i * u, .055), ((i + .5) * u, .125), ((i + 1) * u, .055), ((i + .5) * u, .055 + .035)], True), p) for i in range(21)] + [c.drawPath(mo.via([(i * u, .205), ((i + .5) * u, .135), ((i + 1) * u, .205), ((i + .5) * u, .205 - .035)], True), p) for i in range(21)], ALMAGRE, .62, .6); T(F, lambda c, p: [mo.disco(c, p, i * u, .130, .0080) for i in range(22)], '#2b2019', .7, .5); T(F, lambda c, p: mo.ret(c, p, -1, .238, 3, .40), ALMAGRE, 1, .25); A.poe('frente', F.anos().lasca(.02, 14, .35))
    Sd = cal(.95, .30, 440, 503, '#ebe3d2', .8, 1.4, SS, .24, False); T(Sd, lambda c, p: mo.ret(c, p, -1, .238, 3, .40), ALMAGRE, 1, .25); A.poe('lado', Sd.anos().lasca(.02, 15, .4)); Tp = cal(1.90, .95, 270, 504, '#e8dfcc', .7, 1.4, SS, .26, False); T(Tp, lambda c, p: [mo.ret(c, p, -1, -1, 3, .034), mo.ret(c, p, -1, -1, .034, 2), mo.ret(c, p, 1.90 - .034, -1, 3, 2)], ALMAGRE, 1, .25); A.poe('topo', Tp.anos())
    A.poe('esteira', palha(1.66, .72, 360, 505, '#c8ab70', faixas=((.06, .12, ALMAGRE), (.15, .17, '#2b2019'), (1.49, 1.51, '#2b2019'), (1.54, 1.60, ALMAGRE)), passo=.026, ss=SS)); Pl = Mural(.40, .30, 420, '#a98a63', ss=SS, seed=506); n = ob.rumo(Pl.ny, Pl.nx, .030 * Pl.px, .0022 * Pl.px, .5, 5); m = ruido(Pl.ny, Pl.nx, .05 * Pl.px, 6, 4); Pl.c *= (1 + n * .55 + m * .25)[..., None]; Pl.z += (n * .0016 + m * .003).astype(F32); Pl.r[:] = .95; A.poe('pele', Pl)
    C = cal(.18, 1.20, 460, 507, '#ebe3d2', .7, 1.2, SS, .2, False); T(C, lambda c, p: [mo.ret(c, p, -1, .09, 1, .115), mo.ret(c, p, -1, .125, 1, .131)], ALMAGRE, .95, .35); T(C, lambda c, p: [mo.ret(c, p, -1, .985, 1, 1.01)], ALMAGRE, .9, .35); A.poe('pilar', C.anos()); Ch = cal(.30, .16, 560, 508, '#ebe3d2', .5, .8, SS, .15, False); T(Ch, lambda c, p: mo.ret(c, p, .205, -1, 1, 1), ALMAGRE, 1, .2); T(Ch, lambda c, p: [mo.ret(c, p, .175, -1, .182, 1), mo.ret(c, p, .190, -1, .197, 1)], '#2b2019', .85, .3); A.poe('chifre', Ch.anos())
    zb = -.035 + .003
    def parede(d):
        nx, ny = (12, 9) if d else (4, 3); w_ = ob.onda3(580, .0040, .5); e = lambda X_, Y_: np.minimum(1, 9 * np.minimum(np.minimum(X_, W - X_), np.minimum(Y_, H - Y_)) / .9)
        def f(X_, Y_): return .0065 * e(X_, Y_) + (np.abs(w_(np.stack([X_ * 2, Y_ * 2, 0 * X_], -1))) * e(X_, Y_) if d else 0)
        L = placa('parede', W, H - .004, nx, ny, 0, 0, zb + .002, 0, 0, f)
        for s in S2:
            x = s * (W / 2 - .075); L += bloco((x - .064, 0, zb), (x + .064, H - .15, zb + .042), .036, dict(Z='pilar', x='pilar', X='pilar', Y='chifre'), (1, 3, 1) if d else (1, 1, 1), 3 if d else 1, .003 if d else 0, 582 + s)
            # (horns of clay, limed, their ends red: made by the hand that made the wall)
            L += bola((x, H - .165, zb + .024), (.052, .040, .026), 'chifre', 10 if d else 6, 5 if d else 3, em=(.01, .01), tam=(.12, .10))
            for t in S2: Pt = mo.curva([(x + t * .020, H - .165), (x + t * .062, H - .162), (x + t * .083, H - .128), (x + t * .078, H - .072)], 5 if d else 2); L += varre([(a, b, zb + .026 + .008 * math.sin(i / max(1, len(Pt) - 1) * PI)) for i, (a, b) in enumerate(Pt)], np.interp(np.linspace(0, 1, len(Pt)), [0, .35, 1], [.024, .018, .0035]), 7 if d else 4, 'chifre') if False else _chifre(Pt, zb, d)
        return L
    def _chifre(Pt, zb, d):
        L = varre([(a, b, zb + .026 + .008 * math.sin(i / max(1, len(Pt) - 1) * PI)) for i, (a, b) in enumerate(Pt)], np.interp(np.linspace(0, 1, len(Pt)), [0, .35, 1], [.024, .018, .0035]), 7 if d else 4, 'chifre'); out = []
        for V, N, nome, uv, F_ in L: q_ = np.stack([.02 + uv[:, 1] / max(uv[:, 1].max(), 1e-6) * .26, .01 + uv[:, 0] / max(uv[:, 0].max(), 1e-6) * .13], 1); out.append((V, N, nome, q_, F_))
        return out
    w, dd, h = 1.90, .95, .30
    def plataforma(d):
        L = bloco((-w / 2 + .008, 0, -dd / 2 + .004), (w / 2 - .008, h - .010, dd / 2 - .008), .070, dict(Z='frente', Y='topo', x='lado', X='lado'), (6, 1, 3) if d else (1, 1, 1), 4 if d else 1, .006 if d else 0, 570); nx, nz = (12, 4) if d else (3, 1); X_, Z_ = np.meshgrid(np.linspace(0, 1.66, nx + 1), np.linspace(0, .72, nz + 1)); w_ = ob.onda3(571, .0035, .4); Yy = h - .0085 + (w_(np.stack([X_ * 3, Z_ * 3, 0 * X_], -1)) if d else 0) + .012 * np.clip((X_ - 1.50) / .16, 0, 1) ** 2 * (1 if d else 0); L += rede(np.stack([X_ - .83, Yy, .34 - Z_ - .015], -1), 'esteira', np.stack([X_, Z_], -1))
        return L + bloco((-.80, h - .012, -.33), (-.47, h + .052, .20), .032, dict(Y='pele', Z='pele', x='pele', X='pele', z='pele'), (2, 1, 3) if d else (1, 1, 1), 3 if d else 1, .008 if d else 0, 572)
    return A, {'parede-maos': (parede, dict(maos=(0, .0, zb + .010, 1.50, H))), 'plataforma': (plataforma, dict(apoio1=(w / 2 - .3, h, 0, .3, .4)))}


POVOS = dict(romano=romano, egipcio=egipcio, grego=grego, asteca=asteca, nordico=nordico, classico=classico)


# ------------------------------ the bench's own door ------------------------------
def monta(povo):
    t0 = time.time(); A, M = POVOS[povo](); k = A.arruma(); print('%s: %d figuras, %d %% da folha %d × %d; %.0f s' % (povo, len(A.M), round(k * 100), A.W, A.H, time.time() - t0)); return A, M


def folha_de(povo, nomes, saida, noite=False, longe=False):
    import ver; from PIL import Image; A, M = monta(povo); ano = A.figuras(); ims = []
    for n in nomes or list(M):
        fn = M[n][0]; L = fn(0 if longe else 1); perto, far = ob.tri(L), ob.tri(fn(0)); f = saida + '.%s.png' % n; s = ver.folha(f, ob.junta(L, A), *ano, vistas=((0, 6, 1), (32, 18, 1)), lado=560, noite=noite, colunas=2, legenda='%s  %d / %d tri' % (n, perto, far)); ims.append(Image.open(f).convert('RGB')); os.remove(f); print(n, perto, far, '%.0f s' % s)
    c = 1 if len(ims) < 3 else 2; w = max(i.width for i in ims); rows = [ims[i:i + c] for i in range(0, len(ims), c)]; H = sum(max(i.height for i in r) for r in rows); im = Image.new('RGB', (w * c, H), (20, 18, 16)); y = 0
    for r in rows: [im.paste(i, (k * w, y)) for k, i in enumerate(r)]; y += max(i.height for i in r)
    im.save(saida); print(saida, im.size)


def pinturas(povo, saida):
    from PIL import Image; A, M = monta(povo); a, n, o = A.figuras(); u = lambda x: Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)); im = Image.new('RGB', (A.W, A.H * 2)); im.paste(u(a), (0, 0)); im.paste(u(n * .5 + .5), (0, A.H)); im.save(saida); print(saida, im.size)


def grava(povo):
    A, M = monta(povo); P = pacote.Pacote(povo, 'casa'); q = ob.veste(P, A, M); P.grava(); print(povo, q)


if __name__ == '__main__':
    a = sys.argv[1:]; os.makedirs(RASC, exist_ok=True)
    if not a: sys.exit('diga um povo: ' + ', '.join(POVOS))
    if 'ver' in a: i = a.index('ver'); folha_de(a[0], a[1:i], a[i + 1] if len(a) > i + 1 else os.path.join(RASC, a[0] + '.png'), 'noite' in a, 'longe' in a)
    elif 'tinta' in a: pinturas(a[0], a[a.index('tinta') + 1])
    else: [grava(p) for p in (POVOS if a[0] == 'todos' else a)]
