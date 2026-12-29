# classico_festa_tacas: THE WALL OF A THOUSAND CUPS, the hero of the banquet room: the whole end of it, from corner to corner and from the plinth to
# the frieze. Ten rows of plastered boards between red columns that grow upward; along each front the running spiral, under it the edge that hangs in a
# wave; on every back the cups of the house, cream and clay with their dark outline on a ground as deep as the sea (by the great niche, as red as
# embers), and more of them behind, lost in the dark; at the eye's height, over four rows, the one great niche where the octopus holds the wall with its arms.
#   parede-tacas    2.40 × 0.35 × 2.91  the plan's own piece: two bays that hold real things, and the great niche at its right. EMPTY: the room lays the cups
#   asa-tacas[-b]   0.65 × 0.12 × 2.91  a bay of the same wall no deeper than a hand is wide (where a body walks nothing may come out more), its cups in low relief
#   pilar-tacas     0.11 × 0.12 × 2.91  the column between two such bays
#   canto-tacas     0.19 × 0.10 × 2.91  the pilaster that ends the wall at a corner: the myrtle that climbs
# A wider wall takes more bays: nothing of it is ever stretched. The four wear one picture.
#   … classico_festa.py festa_tacas [ver] [tinta] [tam=2048]
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(AQUI), AQUI]
import forma as f, tinta as t, motivos as mo, classico_plano as cp
from classico_plano import Tela, forma, discos_, of, borra, curva, andorinha, poe_oval, VERM, AZUL, OCRE, PRETO
from forma import TAU
from scipy import ndimage as nd
from classico_festa_mao import (CAL, CAL2, CEU, EX, F32, I4, MEL, PI, S2, TAM, afasta, assado, at, baixo, cima, corrida, erva, estrela, feito, FOLGA, fitas, folha, guarda, lascas, lin_, Mao,
                                mistura, murta, Obra, polvo, quina, rosa, teto, velha, via)
W_, D_, PO, EIXO = 2.40, .35, .0775, .65; BL = EIXO - PO; XP = (-1.16125, -.51125, .13875, 1.16125); BC = XP[3] - XP[2] - PO; XB, XG = ((XP[0] + XP[1]) / 2, (XP[1] + XP[2]) / 2), (XP[2] + XP[3]) / 2; XC = (-1.144, *XP[1:3], 1.144); NL, NC = 4, 6   # (the piece; a post; from the middle of one to the next; the bays and their middles; the columns; the cups of a row)
VAO = (.300, .270, .250, .235, .220, .210, .200, .195, .190, .180); TB = .050; Y0 = .100; YP = [Y0 + sum(VAO[:i]) + TB * i for i in range(10)]; YC = YP[9] + VAO[9]   # (the rows, the great pots at the foot; their floors; the head of the columns)
ZF = .100; ZP = ZF - .012; ZC = .119; ZT = (-.165,) * 2 + (-.095,) * 4 + (-.005,) * 4; Z0 = min(ZT); G0, G1 = 3, 7; HG = YP[G1] - TB - YP[G0]; LC = (0, 1, 2, 7, 8, 9)     # (the boards' fronts, the ends of their floors, the columns; each row's back, nearer the light the higher it is; the rows the great niche takes; the middle's own)
AB0, AB1 = .009, .036; ZW, ZK = .078, .064                                                                                                                              # (the hanging edge at its hollows, at its drips; the shallow bay: its boards' fronts, its columns, from the wall)
RF, RT, RB, RA = .0385, .0455, .0540, 2.42                                                                                                                               # (the shaft at its foot and at its top, the cushion; how far round it is made: behind is the post)


def aba(n, w, k):
    """The hanging edge under a board, n waves in the length w: a sea wave upside down, broad round hollows and narrow drips. → x, how far it hangs."""
    a = np.linspace(0, TAU * n, k * n + 1); return w / n * (a - .50 * np.sin(a)) / TAU - w / 2, AB0 + (AB1 - AB0) * ((1 + np.cos(a)) / 2) ** 1.25


def _aba(n, w, k, fina=0, so=0):
    """Its front and the underside of it, in two sheets that share no point (a sharp edge stays sharp); fina: the edge rounded, for the sculpted one; so: the front alone, all that is seen from afar."""
    x, d = aba(n, w, k); s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(d)))]); e = [0, .0010, .0030, .0060] if fina else [0]; z = [-.0050, -.0024, -.0006, 0] if fina else [0]
    a = np.stack([np.stack([x, np.minimum(-d + q, -.0005), 0 * x + v], 1) for q, v in zip(e, z)] + [np.stack([x, 0 * x, 0 * x], 1)], 1); b = np.stack([np.stack([x, -d, 0 * x - .024], 1), np.stack([x, -d, 0 * x + z[0]], 1)], 1); l = np.concatenate([[0], np.cumsum(np.hypot(np.diff(e), np.diff(z)))]) if fina else np.zeros(1)
    A_ = f.grade(a, uv=np.stack([a[..., 0], a[..., 1] + AB1], -1)); B_ = f.grade(b, uv=np.stack([np.stack([s, s], 1) - s[-1] / 2, np.broadcast_to([[.050, .074 - l[-1]]], (len(s), 2))], -1)); return A_ if so else f.junta(A_, B_)


def corrido(w, prof, nx=2):
    """A moulding run along x: prof [(y, z)] from its foot up."""
    p = np.asarray(prof, float); x = np.linspace(-w / 2, w / 2, nx); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); X, S_ = np.meshgrid(x, s, indexing='ij'); return f.grade(np.stack([X, np.broadcast_to(p[:, 0], X.shape), np.broadcast_to(p[:, 1], X.shape)], -1), uv=np.stack([X + w / 2, S_], -1))


def meia_volta(w, d, prof, nx=2):
    """Half of a moulding that turns the corner: from the middle of the front to the end of the side; prof [(y, how far out)] from its foot up. The other half is it, mirrored."""
    p = np.asarray(prof, float); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); q = np.linspace(0, 1, nx); o, y = p[:, 1], p[:, 0]; fr = np.stack([np.stack([k * (w / 2 + o), y, d / 2 + o], 1) for k in q]); la = np.stack([np.stack([w / 2 + o, y, (d / 2 + o) * (1 - k) - d / 2 * k], 1) for k in q])
    U = np.broadcast_to(s, (nx, len(s))); return f.junta(f.grade(fr, uv=np.stack([np.broadcast_to(q[:, None] * w / 2, U.shape), U], -1)), f.grade(la, uv=np.stack([w / 2 + np.broadcast_to(q[:, None] * d, U.shape), U], -1)))


def toma(lo, lv):
    """The far mesh lo, its points some of the light one's by their place: it takes their uv (of two in one place, the one that faces its way)."""
    from scipy.spatial import cKDTree; d, i = cKDTree(lv.V).query(lo.V, k=min(8, len(lv.V)), distance_upper_bound=2e-5); ok = np.isfinite(d); assert ok[:, 0].all(), 'a far point that the light one has not'; j = np.where(ok, i, 0); n = np.where(ok, np.einsum('ij,ikj->ik', lo.N, lv.N[j]), -9); return f.Malha(lo.V, lo.tri(), uv=lv.uv[j[np.arange(len(j)), n.argmax(1)]], N=lo.N)


def reboco(w, h, passo_=.012, onda_=.0011, s=0):
    """Plaster laid by hand: a plane that is never quite one (its light one: one quad)."""
    def rel(X, Y): P = np.stack([X, Y, 0 * X + .37 * s], -1).astype(F32); b = np.clip(np.minimum(w / 2 - np.abs(X), h / 2 - np.abs(Y)) / .03, 0, 1); return (t.ruido(P, .16, s % 9, 2) - .5) * 2 * onda_ * b
    return f.placa(w, h, max(4, int(w / passo_)), max(4, int(h / passo_)), rel), f.placa(w, h, 2, 2)


def boca(k, onda_=1.):
    """The mouth of the great niche, from its right foot over the top to its left foot: the rocks' own wave runs along it. → points, the outward way, the length."""
    P = f.suave([(.352, 0), (.378, .130), (.382, .300), (.352, .480), (.268, .645), (.140, .755), (0, .790)], 700); P = np.concatenate([P, (P * [-1, 1])[::-1][1:]]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); L = s[-1]; T_ = f.nrm(np.gradient(P, axis=0)); N = np.stack([T_[:, 1], -T_[:, 0]], 1); N *= np.sign((N * (P - [0, .30])).sum(1))[:, None]; e = np.minimum(s, L - s); N[:, 1] *= f.passo(0, .055, e); N = f.nrm(N)
    a = TAU * NO * s / L; w = .0150 * (((1 + np.cos(a)) / 2) ** 1.3 * -1.6 + .65) * np.clip(np.minimum(s, L - s) / .03, 0, 1) * onda_; Q = P + N * w[:, None]; i = np.linspace(0, len(Q) - 1, k); g = lambda A_: np.stack([np.interp(i, np.arange(len(Q)), A_[:, j]) for j in (0, 1)], 1); return g(Q), f.nrm(g(N)), L
NO = 19   # (the waves along the mouth)


def _gruta(k, fino):
    """The slab about the mouth: flat to the bay's four sides, a round cord along the mouth, the thickness of the wall within."""
    q, n, L = boca(k); w, h = BC / 2, HG; c = np.array([0., .28]); d = q - c; g = lambda a, b: np.where(b > 1e-9, a / np.maximum(b, 1e-9), 1e9); e = np.minimum(g(w, np.abs(d[:, 0])), np.where(d[:, 1] > 0, g(h - c[1], d[:, 1]), g(c[1], -d[:, 1]))); R = c + d * e[:, None]
    for cx in (w, -w): i = np.abs(R - [cx, h]).sum(1).argmin(); R[i] = [cx, h]
    R[0], R[-1] = [w, 0], [-w, 0]; se = [(.0180, 0.), (.0170, .0006), (.0148, .0052), (.0112, .0086), (.0076, .0094), (.0040, .0076), (.0012, .0040), (0, -.0010), (0, -.030)] if fino else [(.0180, 0.), (.0140, .0062), (.0076, .0096), (.0010, .0036), (0, -.030)]
    m0 = f.grade(np.stack([np.concatenate([R, 0 * R[:, :1]], 1), np.concatenate([q + n * .018, 0 * R[:, :1]], 1)], 1)); m0.uv = m0.V[:, :2] + [w, 0]; l = np.concatenate([[0], np.cumsum([math.hypot(a[0] - b[0], a[1] - b[1]) for a, b in zip(se[:-1], se[1:])])]); sq = np.linspace(0, L, k); U, V = np.meshgrid(sq, l + HG + .02, indexing='ij'); m1 = f.grade(np.stack([np.concatenate([q + n * o, np.full((k, 1), z)], 1) for o, z in se], 1), uv=np.stack([U, V], -1)); out = []
    for m in (m0, m1): T_ = m.tri(); nn = np.cross(m.V[T_[:, 1]] - m.V[T_[:, 0]], m.V[T_[:, 2]] - m.V[T_[:, 0]]); m.F = T_[:, ::-1] if nn[len(T_) // 2][2] < 0 else T_; out.append(f.limpa(m))
    return f.junta(*out)


def _concha(k, m, fundo=.205):
    """The vault behind it: a quarter of a shell of rock, from the mouth to one point of the floor at the back. Its uv is laid flat about that point, for one drawing over all of it."""
    q, n, L = boca(k, .35); q = q + n * .012; q[[0, -1], 1] = 0; a = np.linspace(0, PI / 2, m + 1); c, s = np.cos(a) ** .72, np.sin(a) ** .86; P = np.stack([np.stack([q[:, 0] * c_, q[:, 1] * c_, 0 * q[:, 0] - fundo * s_], 1) for c_, s_ in zip(c, s)], 1); l = np.linalg.norm(np.diff(P[:, ::-1], axis=1), axis=2); l = np.concatenate([np.zeros((k, 1)), np.cumsum(l, 1)], 1)[:, ::-1]; u = q / np.maximum(np.linalg.norm(q, axis=1), 1e-9)[:, None]; g = f.grade(P, uv=l[..., None] * u[:, None]); T_ = g.tri(); nn = np.cross(g.V[T_[:, 1]] - g.V[T_[:, 0]], g.V[T_[:, 2]] - g.V[T_[:, 0]]); g.F = T_[:, ::-1] if nn[(k // 2) * m * 0 + len(T_) // 2][2] < 0 else T_; return f.limpa(g)


def _tacas(tam):
    O = Obra(); P0, WA, WB, PL, CT = 'parede-tacas', 'asa-tacas', 'asa-tacas-b', 'pilar-tacas', 'canto-tacas'; fe = f.fecha_normais; par = lambda nome, al, lv, vz=None, lo='igual', **q: O.add(vz if isinstance(vz, dict) else {P0: vz or [I4]}, nome, al, lv if lv.N is not None else fe(lv, 60), None, longe=toma(lo, lv) if isinstance(lo, f.Malha) else lo, **{**dict(gaiola=.006), **q})
    raso = np.diag([1, 1, .20, 1.]); asa = lambda *m: {WA: list(m), WB: list(m)}; no_ = lambda x, y, z: at(x, y, z + ZW - ZF)     # (the shallow bay: what goes into the depth is a fifth of it; its boards' fronts, from the wall)
    # the foot, of gypsum: two halves of a moulding; the shallow bay's, straight, and the pilaster's
    pa = [(0, 0), (.046, 0), (.052, -.0050), (.060, -.0060), (.060, -.0100), (.086, -.0100), (.0955, -.0135), (.100, -.0220), (.100, -(D_ / 2 - ZP))]; pd = [(0, 0), (.044, 0), (.048, -.0010), (.051, -.0030), (.052, -.0055), (.0595, -.0058), (.0600, -.0100), (.084, -.0100), (.0890, -.0106), (.0940, -.0130), (.0980, -.0170), (.0997, -.0215), (.100, -.0260), (.100, -(D_ / 2 - ZP))]
    par('soco', meia_volta(W_, D_, pd, 90), fe(meia_volta(W_, D_, pa), 50), [I4, EX], fe(meia_volta(W_, D_, [pa[i] for i in (0, 1, 5, 7, 8)]), 50), peso=.55)
    ra = lambda l, z: [(y, max(z + q, .02)) for y, q in l]; par('soco-a', corrido(EIXO, ra(pd, .118), 60), fe(corrido(EIXO, ra(pa, .118)), 50), asa(I4), fe(corrido(EIXO, ra([pa[i] for i in (0, 1, 5, 7, 8)], .118)), 50), peso=.55)
    # the bays: the painted back of each row, the floors, their undersides, the fronts with the thread, the hanging edges
    for n, w, li, nc in (('a', BL, range(10), NL), ('b', BL, range(10), NL), ('c', BC, LC, NC)):
        x = dict(a=XB[0], b=XB[1], c=XG)[n]; W2 = dict(a=WA, b=WB, c=None)[n]
        for i in li: al, lv = reboco(w, VAO[i], s=i + 5 * 'abc'.index(n)); y = YP[i] + VAO[i] / 2; par('fundo-%s%d' % (n, i), al, lv, {P0: [at(x, y, ZT[i])], **({W2: [at(0, y, .024)]} if W2 else {})}, peso=1.0)
    for n, w, xs, pr, nc in (('l', BL, XB, range(10), NL), ('c', BC, (XG,), (0, 1, 2, 3, 7, 8, 9), NC)):
        l_ = n == 'l'; al, lv = reboco(w, ZP - Z0, onda_=.0006, s=3); zc = (ZP + Z0) / 2; zw = .024 + .20 * (ZP - Z0) / 2; par('chao-' + n, al, lv, {P0: [cima(x, YP[i], zc) for x in xs for i in pr], **(asa(*[at(0, YP[i], zw) @ raso @ cima(0, 0, 0) for i in pr]) if l_ else {})}, peso=.45); par('baixo-' + n, al, lv, {P0: [baixo(x, YP[i] - TB, zc) for x in xs for i in pr if i], **(asa(*[at(0, YP[i] - TB, zw) @ raso @ baixo(0, 0, 0) for i in pr if i]) if l_ else {})}, peso=.24)
        de, po = quina(TB, .0095)
        for k in (0, 1): iz = [i for i in pr if i and i % 2 == k]; par('frente-%s%d' % (n, k), corrido(w + .03, de, 60), fe(corrido(w + .03, po[1:]), 70), {P0: [at(x, YP[i], ZF) for x in xs for i in iz], **(asa(*[no_(0, YP[i], ZF) for i in iz]) if l_ else {})}, fe(corrido(w + .03, [po[j] for j in (1, 3, 4, 7)]), 70), peso=1.30, gaiola=.004)
        ab = [i for i in list(pr[1:]) + [10] if l_ or i != G1]; ya = lambda i: YP[i] - TB if i < 10 else YC; par('aba-' + n, _aba(nc, w, 64, 1), fe(_aba(nc, w, 6), 50), {P0: [at(x, ya(i), ZF - .010) for x in xs for i in ab], **(asa(*[no_(0, ya(i), ZF - .010) for i in ab]) if l_ else {})}, fe(_aba(nc, w, 2, so=1), 50), peso=1.30, gaiola=.004)
    # the posts, their cheeks, the outer sides, the soffit, the back
    hp = YC - Y0; al, lv = reboco(ZP - Z0, hp, s=7); zc = (ZP + Z0) / 2; ym = Y0 + hp / 2; e = lambda x, s, z=zc: at(x, ym, z, PI / 2) if s > 0 else EX @ at(-x, ym, z, PI / 2); par('meia', al, lv, {P0: [e(x + PO / 2, 1) for x in XP[:3]] + [e(x - PO / 2, -1) for x in XP[1:]], **asa(*[at(0, 0, .024 + .20 * (ZP - Z0) / 2) @ raso @ e(s * -BL / 2, s, 0) for s in S2])}, peso=.36); al, lv = reboco(PO, hp, .02, .0004); par('poste', al, lv, [at(x, ym, ZP - .001) for x in XP], peso=.24)
    al, lv = reboco(ZP + D_ / 2, hp, s=2); par('lado', al, lv, [at(1.1995, ym, (ZP - D_ / 2) / 2, PI / 2), EX @ at(1.1995, ym, (ZP - D_ / 2) / 2, PI / 2)], peso=.55); al, lv = reboco(2.38, .34, .03, .0004); par('teto', al, lv, [baixo(0, YC, -.004), cima(0, YC + .1105, -.006) @ np.diag([.994, .97, 1, 1])], peso=.14); al, lv = reboco(W_, .134, .03, .0006); par('costas', al, lv, [at(0, .067, -D_ / 2, PI)], peso=.10, sombra=False)
    # the columns: a stone foot, the red shaft that grows upward, a cord of gold, the black cushion, the blue slab
    y0, y1 = Y0 + .026, YC - .098; ar = (-RA, RA); co = {P0: [at(x, 0, ZC) for x in XC], PL: [at(0, 0, ZK)]}; P, C = f.perfil(('p', .030, Y0), ('p', .0470, Y0 + .001), ('r', .0455, Y0 + .022, .40, 3), ('p', RF + .0015, y0), h=.0010); par('pe-coluna', f.torno(P, 120, arco=ar), f.torno_leve(C[1:], 16, ar, 80), co, f.torno_leve(C[[1, 2, 4]], 8, ar, 99), peso=.7)
    Y_ = np.linspace(y0, y1, 130); q = (Y_ - y0) / (y1 - y0); R_ = RF + (RT - RF) * q ** .85; par('coluna', f.torno(np.stack([R_, Y_], 1), 140, arco=ar), f.torno_leve(np.stack([R_, Y_], 1)[[0, 43, 86, 129]], 16, ar, m=None), co, f.torno_leve(np.stack([R_, Y_], 1)[[0, 129]], 8, ar), peso=.72)
    P, C = f.perfil(('p', RT, y1), ('r', RT + .0002, y1 + .0105, .5, 3), ('p', RT + .0010, y1 + .013), ('c', RB - .0085, y1 + .027, .22, 2), ('r', RB - .0090, y1 + .064, .30, 4), ('p', .040, y1 + .069), h=.0008); par('capitel', f.torno(P, 140, arco=ar), f.torno_leve(C, 20, ar, 80), co, f.torno_leve(C[[0, 4, 6, 8, 10]], 10, ar, 99), peso=1.1)
    O.caixa({P0: [at(x, YC - .0125, ZC) for x in XC], PL: [at(0, YC - .0125, ZK)]}, 'abaco', .1085, .0350, .1080, None, faces='xXyZ', biz=.0045, r=.006, passo=.003, peso=.85)
    # the cornice: a blue fillet, the round heads of the beams, a slab of lime; half of it, and the other half mirrored; the shallow bay's, straight
    pd = [(0, 0), (.0170, 0), (.0195, -.0008), (.0205, -.0030), (.0210, -.0120), (.0820, -.0120), (.0825, -.0010), (.0835, .0030), (.0870, .0052), (.0920, .0060), (.1020, .0060), (.1070, .0048), (.1105, .0015), (.1120, -.0040), (.1120, -.070)]; pa = [(0, 0), (.0195, 0), (.0210, -.0120), (.0820, -.0120), (.0840, .0040), (.0920, .0060), (.1045, .0058), (.1120, -.0040), (.1120, -.070)]; CW, CD = W_ - .014, D_ - .014
    mv = at(0, YC, 0); lg = (0, 1, 2, 3, 5, 6, 7, 8); par('cornija', meia_volta(CW, CD, pd, 90).move(mv), fe(meia_volta(CW, CD, pa).move(mv), 40), [I4, EX], fe(meia_volta(CW, CD, [pa[i] for i in lg]).move(mv), 40), peso=1.15)
    par('cornija-a', corrido(EIXO, ra(pd, .113), 60).move(mv), fe(corrido(EIXO, ra(pa, .113)).move(mv), 40), asa(I4), fe(corrido(EIXO, ra([pa[i] for i in lg], .113)).move(mv), 40), peso=1.15); al, lv = reboco(EIXO, .10, .03, .0004); par('teto-a', al, lv, asa(baixo(0, YC, .068)), peso=.14)
    # the pilaster at a corner: a slab with its foot and its cap, a hand less than the shallow bay
    par('canto', *(lambda a, b: (a, b))(*reboco(PC, hp, .02, .0007, 8)), {CT: [at(0, ym, .092)]}, peso=.62); par('canto-pe', corrido(PC, ra(pd_pe := [(0, .012), (.050, .012), (.060, .004), (.0997, 0), (.100, -.06)], .096), 30), fe(corrido(PC, ra(pd_pe, .096)), 40), {CT: [I4]}, peso=.4); par('canto-cap', corrido(PC, ra(cp_ := [(0, 0), (.020, .006), (.082, .006), (.084, .018), (.110, .018), (.112, -.07)], .096), 30).move(mv), fe(corrido(PC, ra(cp_, .096)).move(mv), 40), {CT: [I4]}, peso=.8)
    al, lv = reboco(.075, YC + .112, .03, .0004, 9); par('canto-lado', al, lv, {CT: [at(PC / 2, (YC + .112) / 2, .056, PI / 2), EX @ at(PC / 2, (YC + .112) / 2, .056, PI / 2)]}, peso=.20)
    # the great niche: the grotto about its mouth, the vault of rock
    G_ = at(XG, YP[G0], ZF - .004); par('gruta', _gruta(640, 1).move(G_), fe(_gruta(116, 0).move(G_), 50), None, None, peso=.95); par('concha', _concha(240, 60).move(G_ @ at(0, 0, -.028)), fe(_concha(31, 6).move(G_ @ at(0, 0, -.028)), 80), None, fe(_concha(11, 3).move(G_ @ at(0, 0, -.028)), 80), peso=.92, gaiola=.012)
    return O
PC = .18875   # (the pilaster at a corner: from the middle of the last column to the wall)


def lugares_tacas():
    """Where the cups stand, bottom to top and left to right: each niche its floor's middle, its breadth, height and depth; each row whole. Only the six rows a hand reaches: over them the wall is painted."""
    a = {}; k = 0
    for i in range(6):
        zm, pr = (ZP + ZT[i]) / 2 + FOLGA, ZP - ZT[i]
        for x, w in ((XB[0], BL), (XB[1], BL), (XG, BC)):
            if x == XG and i > G0: continue
            k += 1; g = x == XG and i == G0; a['nicho%d' % k] = (round(x, 4), YP[i], FOLGA - .02 if g else zm, .60 if g else w, .60 if g else VAO[i] - AB1, .18 if g else pr)
        a['fila%d' % (i + 1)] = (0, YP[i], zm, XP[3] - XP[0] - PO, pr) if i < G0 else (round((XP[0] + XP[2]) / 2, 4), YP[i], zm, XP[2] - XP[0] - PO, pr)
    return a


def vaso(T, tp, x, y, h, corpo, tinta, claro, vira=False, r=None, fora=None, larg=.030):
    """A pot drawn as its painter would: the outline of one turn of the wheel, its handles, the bands and the figures of the slip, the light on one shoulder. x, y: the middle of its foot; h: its height; fora: its outline."""
    sx = dict(jarro=.60, anfora=.62, taca=.74, tigela=.86, copo=.80).get(tp, 1.); r = r or np.random.default_rng(1); X_ = lambda q: np.asarray(q, float) * [sx, 1]; par = lambda q: np.concatenate([np.asarray(q, float), (np.asarray(q, float) * [-1, 1])[::-1]]); cv = lambda q, n=8: curva(X_(q), n); o = fora or tinta
    F_ = dict(cone=[(.17, 0), (.185, .03), (.27, .36), (.36, .72), (.43, .97), (.43, 1)], xicara=[(.24, 0), (.27, .03), (.315, .30), (.37, .62), (.40, .84), (.45, .98), (.45, 1)], taca=[(.24, 0), (.25, .028), (.13, .065), (.062, .14), (.050, .26), (.056, .40), (.12, .48), (.27, .57), (.345, .72), (.355, .88), (.385, 1)], copo=[(.25, 0), (.27, .03), (.235, .22), (.245, .52), (.30, .86), (.36, .98), (.36, 1)],
              jarro=[(.17, 0), (.19, .025), (.29, .20), (.365, .40), (.345, .58), (.22, .72), (.125, .80), (.110, .86), (.130, .92)], anfora=[(.14, 0), (.16, .03), (.24, .16), (.38, .38), (.445, .58), (.40, .76), (.23, .87), (.10, .90), (.085, .93)], tigela=[(.20, 0), (.21, .05), (.34, .30), (.50, .66), (.56, .95), (.57, 1)])[tp]
    asa_ = lambda q, w: (T.l(cv(q), w + .040, o), T.l(cv(q), w, corpo))
    with T.em(x, y, h, vira):
        if tp in ('xicara', 'copo'): asa_([(.36, .86), (.60, .90), (.70, .70), (.58, .46), (.32, .38)] if tp == 'xicara' else [(.26, .88), (.48, .90), (.56, .70), (.46, .50), (.22, .44)], .075)
        if tp == 'jarro': asa_([(.10, .88), (.33, .93), (.46, .76), (.36, .54)], .065); T.f(cv([(.13, .84), (.13, .95), (.02, .985), (-.20, 1.10), (-.35, 1.12), (-.22, .98), (-.125, .84)], 8), corpo, o, .028)
        if tp == 'anfora': [asa_([(s * .08, .985), (s * .24, .98), (s * .30, .86), (s * .26, .80)], .050) for s in S2]; T.f(par(X_([(.10, .88), (.055, .93), (.085, .99), (.085, 1.0)])), corpo, o, .028)
        if tp == 'taca': [asa_([(s * .32, .84), (s * .47, .84), (s * .45, .68), (s * .27, .60)], .034) for s in S2]
        P = par(cv(F_)); T.f(P, corpo, None)
        with T.corte(P):
            k = int(r.integers(0, 5)); y0, y1 = dict(cone=(.30, .80), xicara=(.22, .80), taca=(.60, .92), jarro=(.18, .66), anfora=(.30, .72), tigela=(.30, .84), copo=(.24, .82))[tp]; b = lambda q, w=larg, c=tinta: T.l([(-.7, q), (.7, q)], w, c)
            b(y0 - .04); b(y1 + .04); b(y1 + .085, larg * .55); b(.03, .05)
            if tp == 'taca': b(.20, .02); b(.26, .02)
            m = (y0 + y1) / 2; e = y1 - y0
            if k == 0: [T.l(mo.espiral(q * sx, m, min(e * .40, .155 * sx + .02), .030, -PI / 2, -1.5, 40), larg * 1.15, tinta) for q in (-.52, -.175, .175, .52)]                                              # (spirals)
            elif k == 1: [T.l(cv([(q, y0), (q + .03 * (1 if q > 0 else -1), m), (q + .09 * (1 if q > 0 else -1), y1)], 6), [.050, .040, .006], tinta) for q in np.linspace(-.42, .42, 8)]    # (reeds)
            elif k == 2: [T.l(np.stack([np.linspace(-.6, .6, 60), q + e * .07 * np.sin(np.linspace(-.6, .6, 60) * 21 + j)], 1), larg * 1.0, tinta) for j, q in enumerate(np.linspace(y0 + e * .14, y1 - e * .14, 3))]   # (water)
            elif k == 3: [T.f(curva([(q, m - e * .38), (q + .085, m - e * .02), (q + .02, m + e * .40), (q - .02, m + e * .40), (q - .085, m - e * .02)], 6, True) * [sx, 1], tinta, None) for q in (-.42, -.14, .14, .42)]; [T.d(q * sx, m + e * .22, .028, claro, None) for q in (-.28, 0, .28)]   # (leaves)
            else: R = min(e * .36, .15); T.d(0, m, R, tinta, None); T.d(0, m, R * .62, corpo, None); T.d(0, m, R * .28, tinta, None); [T.d(s * .30 * sx * 1.2, m, R * .30, tinta, None) for s in S2]     # (one great disc)
            T.lava(np.array([(.10, -.1), (.7, -.1), (.7, 1.1), (.18, 1.1), (.26, .5)]) * [sx, 1], '#2a140c', .34, .06); T.lava(np.array([(-.30, .25), (-.16, .25), (-.13, .95), (-.27, .95)]) * [sx, 1], '#fff4dc', .38, .035)
        T.f(P, corpo, o, .036, 0.)     # (the outline, over it all)
        T.l(X_([F_[-1], (F_[-1][0] * -1, F_[-1][1])]), .040, o) if tp not in ('jarro', 'anfora') else None
FORNADA = (('jarro', 'anfora'), ('anfora', 'jarro'), ('taca', 'jarro'), ('copo', 'taca'), ('taca', 'copo'), ('jarro', 'taca'), ('taca', 'copo'), ('copo', 'taca'), ('taca', 'cone'), ('cone', 'copo')); LARGO = dict(jarro=.56, anfora=.60, taca=.74, copo=.80, cone=.90)     # (each row's two shapes; how wide each is for its height)
ALTO = dict(jarro=.245, anfora=.225, taca=.172, copo=.156, cone=.142); FUNDO = ('#143a50', '#163e55', '#18425a', '#1a465f', '#1c4a64', '#1e4e69', '#20526e', '#225673', '#245a78', '#265e7c'); FOGO = ('#651c13', '#6b1f15', '#712217', None, None, None, None, '#7a261a', '#80291c', '#862c1e')
BARRO = (('#f1e4c6', '#2a1712', .40), ('#dc9a63', '#3a1710', .26), ('#f1e4c6', '#8e2d1c', .20), ('#f3e9d2', '#24566f', .14))      # (the pots' clays: the body, the slip on it, how many of them)


def d_vao(n, i, dens):
    """The plaster behind a row: a ground as deep as the sea — by the great niche, as red as embers —, one cup under each hollow of the edge, cream or clay in its dark outline, and in the dark between them more of the house's, a breath lighter than the ground."""
    c_ = n == 'c'; w, h, nc = (BL, BC)[c_], VAO[i], (NL, NC)[c_]; cor = (FUNDO, FOGO)[c_][i]; F = folha(w, h, dens, cor, seed=20 + i + 13 * 'abc'.index(n), asp=.62); Y = ((F.ny - np.arange(F.ny) - .5) / F.ny)[:, None]; r = np.random.default_rng(40 + i + 17 * 'abc'.index(n)); p = w / nc; v = 'abc'.index(n)
    F.pinta(np.broadcast_to(np.clip(Y * 1.6 - .7, 0, 1), F.z.shape).astype(F32), mistura(cor, '#0c0a0a', .45), .8); a = Tela(F, larg=.0014); a_ = mistura(cor, ('#cfe0d8', '#f0c79a')[c_], .24); b_ = mistura(cor, '#0c0a0a', .40)
    for k in range(nc + 1): q = FORNADA[i][(k + i + v + 1) % 2]; e = min(h * .84, ALTO[q] * 1.04); vaso(a, q, k * p + r.uniform(-.006, .006), .006, e, a_, b_, a_, bool(r.integers(0, 2)), np.random.default_rng(k), b_)
    a.assenta(vario=.08, treme=.0008, grosso=.0002, seed=i); T = Tela(F, larg=.0014)
    for k in range(nc):
        q = FORNADA[i][(k + i + v) % 2]; e = min((h - AB1 * .55) * .97, ALTO[q], .94 * p / LARGO[q]) * r.uniform(.95, 1.0); u = r.random(); j = 0
        while j < 3 and u > sum(z[2] for z in BARRO[:j + 1]): j += 1
        x = (k + .5) * p + r.uniform(-.003, .003); T.lava(poe_oval(x + .010, .010, e * LARGO[q] * .42, .012), '#050404', .55, .006); vaso(T, q, x, .004, e, BARRO[j][0], BARRO[j][1], '#fff6e2', bool(r.integers(0, 2)) if q != 'anfora' else False, r, '#150c09')
    m = T.assenta(vario=.10, treme=.0008, grosso=.00020, seed=i); F.poe(m, .0034, 'redondo', .011, 'soma'); F.pinta(F.faixa(0, .0035), '#0c0a0a', .7); return velha(F, k=.06)


def d_frente(n, k, dens):
    """The front of a board: the running spiral, four to a cup's place, an eye of gold in each."""
    c_ = n == 'c'; w = (BL, BC)[c_]; F = folha(w, TB, dens * 1.05, CAL2, True, seed=31 + k, asp=.50); N_ = (NL, NC)[c_] * 4; a = (AZUL, VERM)[k]; corrida(F, .0076, TB - .0076, a, CAL2, OCRE, n=N_, alto=1.25); fitas(F, (.0064, .0080, OCRE), (TB - .0080, TB - .0064, OCRE)); o = discos_(F, [((i + .5) * w / N_, TB / 2, .0048) for i in range(-1, N_ + 1)]); F.poe(o, .0016, 'redondo', .0045, 'soma'); of.ouro(F, o); F.r = np.where(F.m > .5, .28, F.r); return velha(F, k=.06)


def d_aba(n, dens):
    """The hanging edge: a red lip along the wave, a drop in each drip."""
    c_ = n == 'c'; w, nc = (BL, BC)[c_], (NL, NC)[c_]; h = AB1 + .003; F = folha(w, h, dens * 1.05, CAL2, True, seed=36, asp=.55); x, d = aba(nc, w, 160); x = x + w / 2; m = forma(F, np.concatenate([np.stack([x, h - d], 1), [(w, h + .02), (0, h + .02)]])); D = F.dist(m, teto=.03) if 'teto' in F.dist.__code__.co_varnames else F.dist(m); b = lambda a, c: np.clip(np.minimum(D - a, c - D) * F.px + .5, 0, 1) * (m > .5); p = w / nc
    F.pinta(1 - m, VERM, 1); F.pinta(b(-1, .0044), VERM, 1); F.pinta(b(.0044, .0054), PRETO, .8); g = forma(F, *[curva([(k * p, h - AB1 + .0095), (k * p + .0052, h - AB1 + .0175), (k * p, h - AB1 + .0275), (k * p - .0052, h - AB1 + .0175)], 8, True) for k in range(nc + 1)]); F.poe(g, .0010, 'redondo', .004, 'soma'); F.pinta(g, AZUL, 1); return velha(F, k=.06)


def d_chao(n, dens):
    """A row's floor: burnished lime, a red lip in front, a ring for the foot of each cup, two deep; the marks that wet feet left."""
    c_ = n == 'c'; w, nc, h = (BL, BC)[c_], (NL, NC)[c_], ZP - Z0; F = folha(w, h, dens, '#ecdcb6', seed=44, asp=.40); fitas(F, (0, .009, VERM), (.012, .0145, AZUL)); T = Tela(F, larg=.0014); r = np.random.default_rng(9); arco = lambda x, y, R, a, b, W, c, al: T.l(np.stack([x + R * np.cos(np.linspace(a, b, 40)), y + R * np.sin(np.linspace(a, b, 40))], 1), W, c, al)
    for i in range(nc):
        for y in (.066, .176): arco((i + .5) * w / nc, y, .0300, 0, TAU, .0022, '#a8402c', .55); arco((i + .5) * w / nc, y, .0245, 0, TAU, .0010, '#a8402c', .45)
    for _ in range(14): a = r.uniform(0, TAU); arco(r.uniform(.03, w - .03), r.uniform(.03, h - .05), r.uniform(.016, .026), a, a + r.uniform(1.6, 5.6), r.uniform(.0012, .003), '#6d3a26', r.uniform(.12, .30))
    T.assenta(vario=.10, treme=.0008, grosso=.0001); return velha(F)


def d_coluna(dens):
    """The shaft: red, burnished; a blue band with flames of ochre at its foot and at its head, each between two cords of gold."""
    y0, y1 = Y0 + .026, YC - .098; h = y1 - y0; w = TAU * RT; F = folha(w, h, dens * 1.1, '#a8331f', True, 45, .40); X = (np.arange(F.nx) + .5) / F.px; Y = (np.arange(F.ny) + .5) / F.py; a = X / w * TAU; G = np.stack(np.broadcast_arrays((RT * np.sin(a))[None], Y[:, None], (RT * np.cos(a))[None]), -1).astype(F32); v = t.ruido(G, .0075, 3, 2, estica=((0, 1, 0), 26)); v2 = t.ruido(G, .030, 5, 3, estica=((0, 1, 0), 7)); F.z += (v - .5) * .0011 + (v2 - .5) * .0008; F.c *= (1 + (v - .5) * .30 + (v2 - .5) * .34)[..., None]; F.pinta(f.passo(.63, .75, v2).astype(F32), '#c24a2c', .55, .34); F.r += (v - .5) * .16
    for a, b, s in ((.012, .078, 1), (h - .086, h - .012, -1)):
        F.pinta(F.faixa(a, b), AZUL, 1, .5); q = forma(F, *[curva([((k + .5) * w / 9 - .0125, a if s > 0 else b), ((k + .5) * w / 9 - .0105, (a if s > 0 else b) + s * .020), ((k + .5) * w / 9, (a if s > 0 else b) + s * .054), ((k + .5) * w / 9 + .0105, (a if s > 0 else b) + s * .020), ((k + .5) * w / 9 + .0125, a if s > 0 else b)], 8) for k in range(-1, 10)]) * F.faixa(a, b); F.poe(q, .0012, 'redondo', .005, 'soma'); F.pinta(q, OCRE, 1, .5); d = F.dist(q); F.pinta(np.clip(np.minimum(d - .0022, .0036 - d) * F.px + .5, 0, 1) * (q > .5), '#8a2a1c', .9); p = discos_(F, [((k) * w / 9, (b if s > 0 else a) - s * .012, .0042) for k in range(10)]); F.poe(p, .0014, 'redondo', .004, 'soma'); F.pinta(p, CAL2, 1)
        for c in (a, b): g = F.faixa(c - .0045, c + .0045); F.poe(g, .0026, 'redondo', .0045, 'soma'); of.ouro(F, g); T_ = forma(F, *[[(k * w / 40, c - .0045), (k * w / 40 + .0012, c - .0045), (k * w / 40 + .0052, c + .0045), (k * w / 40 + .0040, c + .0045)] for k in range(-1, 41)]); F.z -= T_ * .0009; F.c *= (1 - T_ * .35)[..., None]
    F.r = np.where(F.m > .5, .30, F.r); return velha(F, k=.08)


def d_capitel(dens):
    """The cord of gold under the cushion; the black cushion with its dots and, at its foot, the ring of leaves."""
    w, h = TAU * RB, .072; F = folha(w, h, dens * 1.6, '#25201e', True, 47, .30); g = F.faixa(0, .0128); of.ouro(F, g); q = forma(F, *[[(k * w / 44, 0), (k * w / 44 + .0016, 0), (k * w / 44 + .0062, .0128), (k * w / 44 + .0046, .0128)] for k in range(-1, 45)]); F.z -= q * .0012; F.c *= (1 - q * .45)[..., None]
    l = forma(F, *[curva([((k + .5) * w / 14 - .0098, .0135), ((k + .5) * w / 14 - .0086, .0215), ((k + .5) * w / 14, .0315), ((k + .5) * w / 14 + .0086, .0215), ((k + .5) * w / 14 + .0098, .0135)], 8) for k in range(-1, 15)]); F.poe(l, .0012, 'redondo', .004, 'soma'); F.pinta(l, CAL2, 1, .5); d = F.dist(l); F.pinta(np.clip((d - .0028) * F.px + .5, 0, 1) * (l > .5), AZUL, 1)
    o = discos_(F, [((k + .5 * (j % 2)) * w / 13, .0415 + .0110 * j, .0026) for k in range(14) for j in range(2)]); F.poe(o, .0010, 'redondo', .003, 'soma'); of.ouro(F, o); F.r = np.where(F.m > .5, .28, F.r); return velha(F, k=.05)


def d_cornija(dens, w=W_ / 2 + D_, u=(W_ / 2 - .007) / 19.5, x0=0.):
    """The round heads of the beams between a blue fillet and the slab: a rosette on each, its heart of gold; u from one to the next, the first at x0."""
    F = folha(w, .112, dens * 1.05, CAL2, False, 51, .55); fitas(F, (0, .0170, AZUL), (.0205, .0825, '#6f2318'), (.0885, .0910, VERM), (.0925, .0935, AZUL)); g = F.faixa(.0170, .0205); of.ouro(F, g); p = discos_(F, [((k + .5) * u / 2, .0088, .0034) for k in range(int(w / u * 2) + 1)]); F.poe(p, .0008, 'redondo', .003, 'soma'); F.pinta(p, CAL2, 1)
    xs = [x0 + k * u for k in range(int(w / u) + 2)]; yc = .0515; o = discos_(F, [(x, yc, .0262) for x in xs]); F.poe(o, .0065, 'redondo', .010, 'soma'); F.pinta(o, CAL2, 1, .5); a = discos_(F, [(x, yc, .0215) for x in xs]) - discos_(F, [(x, yc, .0168) for x in xs]); F.pinta(np.clip(a, 0, 1), AZUL, 1); z0 = F.z.copy()
    pe = forma(F, *[poe_oval(x + math.cos(b) * .0098, yc + math.sin(b) * .0098, .0060, .0034, b) for x in xs for b in np.arange(8) * TAU / 8 + .39]); F.poe(pe, .0016, 'redondo', .003, 'soma'); F.pinta(pe, VERM, 1); e = discos_(F, [(x, yc, .0048) for x in xs]); F.poe(e, .0026, 'redondo', .004, 'soma'); of.ouro(F, e); q = forma(F, *[mo.poe(curva([(0, .5), (.30, 0), (0, -.5), (-.30, 0)], 6, True), x + u / 2, yc, 0, .046) for x in xs]) * (1 - np.clip(borra(o, 1.5, False) * 2, 0, 1)); F.pinta(q, OCRE, 1); F.r = np.where(F.m > .5, .28, F.r); return velha(F, k=.07)


def d_gruta(dens):
    """About the mouth of the great niche: bands that waver like water round a cave — red, lime, the blue sea with its foam, lime again —, then the honey of the wall; in the two corners over it a rosette, and the myrtle that grows from it both ways."""
    F = folha(BC, HG, dens * 1.15, MEL, False, 55, .55); q, n, L = boca(1200); q = q + [BC / 2, 0]; m = forma(F, np.concatenate([q, [(q[-1][0], -.02), (q[0][0], -.02)]])); D = nd.distance_transform_edt(m < .5) / F.px; from scipy.spatial import cKDTree; Y, X = np.mgrid[0:F.ny:2, 0:F.nx:2]; s = cKDTree(q).query(np.stack([(X.ravel() + .5) / F.px, (F.ny - Y.ravel() - .5) / F.py], 1))[1].reshape(X.shape) / 1199.; s = np.repeat(np.repeat(s, 2, 0), 2, 1)[:F.ny, :F.nx]
    b = lambda a, c, ka=0., kc=0., f0=0., n_=NO: np.clip(np.minimum(D - (a + ka * np.cos(TAU * n_ * s + f0)), (c + kc * np.cos(TAU * n_ * s + f0)) - D) * F.px + .5, 0, 1).astype(F32); F.pinta(b(.030, 9), '#e9b95c', .9)
    z = [(.016, .0305, 0, .0025, VERM), (.0305, .0350, .0025, .0030, CAL2), (.0350, .0600, .0030, .0055, AZUL), (.0600, .0645, .0055, .0060, CAL2), (.0645, .0720, .0060, .0062, VERM)]
    for a, c, ka, kc, cor in z: k = b(a, c, ka, kc); F.poe(k, .0016, 'redondo', .006, 'soma'); F.pinta(k, cor, 1, .5)
    k = b(.0455, .0482, .0040, .0040) ; F.pinta(k, CEU, .95); no = 2 * NO; i = (np.arange(no) + .5) / no * 1199; Q = np.stack([np.interp(i, np.arange(1200), q[:, j]) + np.interp(i, np.arange(1200), n[:, j]) * .0415 for j in (0, 1)], 1); o = discos_(F, [(x, y, .0042) for x, y in Q]); F.poe(o, .0016, 'redondo', .003, 'soma'); F.pinta(o, CAL2, 1)
    T = Tela(F, larg=.0016)
    for s_ in S2: g = lambda l: curva([(BC / 2 + s_ * (BC / 2 - x), HG - y) for x, y in l], 14); murta(T, g([(.105, .080), (.190, .060), (.300, .050), (.420, .040)]), .030, .040, 3 + s_); murta(T, g([(.075, .110), (.050, .200), (.048, .300), (.035, .400)]), .030, .038, 8 + s_)
    T.assenta(vario=.10, treme=.0008, grosso=.0009, seed=6); ro = [(BC / 2 + s_ * (BC / 2 - .075), HG - .078, .054) for s_ in S2]; pe = forma(F, *[poe_oval(x + math.cos(a) * R * .60, y + math.sin(a) * R * .60, R * .38, R * .205, a) for x, y, R in ro for a in np.arange(9) * TAU / 9 + .2]); F.poe(pe, .0030, 'redondo', .006, 'soma'); F.pinta(pe, CAL2, 1, .5); d = F.dist(pe); F.pinta(np.clip((.0020 - d) * F.px + .5, 0, 1) * (pe > .5), '#8a2a1c', .8); o = discos_(F, [(x, y, R * .26) for x, y, R in ro]); F.poe(o, .0040, 'redondo', .005, 'soma'); of.ouro(F, o)      # (white rosettes in the corners, their hearts of gold)
    F.pinta(F.faixa(HG - .0060, HG), VERM, 1); X = (np.arange(F.nx) + .5) / F.px; F.pinta(np.broadcast_to(np.clip((.0055 - np.minimum(X, BC - X)) * F.px + .5, 0, 1)[None], F.z.shape).astype(F32), VERM, 1); return velha(F, k=.08)


BRACOS = [((.10, .06), (.40, .10), (.78, .36), (1.02, .78), (.92, 1.16), 1.30, .17, .118), ((.12, -.04), (.52, -.12), (.94, -.06), (1.26, .16), (1.30, .44), 1.20, .13, .112), ((.10, -.14), (.42, -.40), (.84, -.52), (1.16, -.42), (1.28, -.20), 1.25, .12, .106), ((.05, -.18), (.12, -.56), (.34, -.88), (.70, -1.02), (.98, -.90), 1.30, .14, .104)]     # (the arms of one side: up by the head, out, down and out, down)


def d_concha(dens):
    """The vault, laid flat about the back of its floor: honey that deepens to the mouth, the octopus with open arms, weed and shells where it leaves room."""
    w, h = 1.10, .96; F = folha(w, h, dens * .95, '#f0c264', False, 57, .55); X = (np.arange(F.nx) + .5) / F.px - w / 2; Y = ((F.ny - np.arange(F.ny) - .5) / F.py)[:, None] - .02; R = np.hypot(X[None] / 1.05, Y - .42); F.pinta(np.clip(1 - R / .42, 0, 1).astype(F32), '#f7dc97', .80); F.pinta(np.clip((R - .34) / .16, 0, 1).astype(F32), '#dc9a45', .55); T = Tela(F, larg=.0026)
    for x, y, H, g, c, sd in ((-.360, .004, .170, 1.50, '#5d7d55', 1), (-.318, .004, .115, 1.80, '#7f9a5e', 2), (.362, .004, .165, 1.64, '#5d7d55', 3), (.322, .004, .110, 1.35, '#7f9a5e', 6), (-.300, .640, .105, -1.05, '#7f9a5e', 7), (.305, .636, .105, -2.05, '#5d7d55', 8)): erva(T, x + w / 2, y + .02, H, g, c, sd)
    [cp.ourico(T, x + w / 2, y + .02, R_, '#7a2c22') for x, y, R_ in ((-.225, .032, .023), (.215, .030, .021))]
    polvo(T, F, w / 2, .438, .305, '#1b4c67', '#f6e7c0', bracos=BRACOS); [estrela(T, x + w / 2, y + .02, R_, g, c, 5) for x, y, R_, g, c in ((-.105, .036, .027, .3, VERM), (.090, .034, .022, 1.1, VERM), (.395, .400, .022, .7, CAL2), (-.395, .395, .021, .2, CAL2))]
    T.assenta(vario=.10, treme=.0010, grosso=.0014, seed=3); X_, Y_ = X[None], Y; F.pinta((np.clip((.006 - Y_) * F.py + .5, 0, 1) * np.ones_like(X_)).astype(F32), VERM, 1); return velha(F, k=.08)
_TAB = {}


def xy_concha(P):
    """Where on the flat drawing a point of the vault lies (its own place: the mouth's plane at z 0)."""
    if not _TAB: q, n, L = boca(400, .35); q = q + n * .012; q[[0, -1], 1] = 0; _TAB.update(an=np.arctan2(q[:, 1], q[:, 0]), R=np.linalg.norm(q, axis=1))
    a = np.linspace(0, PI / 2, 200); rs = np.linspace(.30, .86, 80); c, s = np.cos(a) ** .72, np.sin(a) ** .86; d = np.hypot(rs[:, None] * np.diff(c)[None], .205 * np.diff(s)[None]); l = np.concatenate([np.cumsum(d[:, ::-1], 1)[:, ::-1], np.zeros((80, 1))], 1); an = np.arctan2(np.maximum(P[:, 1], 0), P[:, 0]); R = np.interp(an, _TAB['an'], _TAB['R']); k = np.clip(np.hypot(P[:, 0], P[:, 1]) / R, 0, 1); z = np.clip(-P[:, 2] / .205, 0, 1); A_ = np.arctan2(z ** (1 / .86), k ** (1 / .72)); L_ = nd.map_coordinates(l, [(R - .30) / .56 * 79, A_ / (PI / 2) * 199], order=1, mode='nearest'); return L_ * np.cos(an) + .55, L_ * np.sin(an) + .02


def _sobe(F, w, h, tam, passo_, ramos, aves, lad=1.):
    """Lime, two threads of red and blue down its sides, a sprig of myrtle that climbs it whole, the roses on its shoots, the swallows by it."""
    X = (np.arange(F.nx) + .5) / F.px; b = lambda a, c, cor: F.pinta(np.broadcast_to((np.clip(np.minimum(X - a, c - X) * F.px + .5, 0, 1))[None], F.z.shape).astype(F32), cor, .97, .6); [b(*q) for q in ((0, .012, VERM), (w - .012, w, VERM), (.018, .022, AZUL), (w - .022, w - .018, AZUL))]; F.pinta(F.faixa(0, .012), VERM, .97); F.pinta(F.faixa(h - .012, h), VERM, .97)
    T = Tela(F, larg=.0022); m = w / 2; n = max(4, round(h / .30)); L = curva([(m + lad * .030 * math.sin(k * 2.1 + .4), .05 + (h - .13) * k / n) for k in range(n + 1)], 24); murta(T, L, passo_, tam, 5); s = np.linspace(.10, .90, ramos)
    for j, q in enumerate(s): p = L[int(q * (len(L) - 1))]; g = .55 if j % 2 else PI - .55; a = w * .30; e = p + a * np.array([math.cos(g), math.sin(g)]); murta(T, curva([p, (p + e) / 2 + [0, .012], e], 10), .026, tam * .72, j + 2); rosa(T, *(e + .015 * np.array([math.cos(g), math.sin(g)])), .0135, CAL2, OCRE, None, 5, g)
    [andorinha(T, m + dx, y * h, .046, g, v) for dx, y, g, v in aves]; T.assenta(vario=.10, treme=.001, seed=3); return velha(F)


def d_lado(dens): w, h = ZP + D_ / 2, YC - Y0; return _sobe(folha(w, h, dens * .8, CAL, seed=41), w, h, .050, .040, 6, ((.06, .30, -.2, True), (-.06, .74, .3, False)))


def d_canto(dens): w, h = PC, YC - Y0; return _sobe(folha(w, h, dens * .9, CAL2, seed=43), w, h, .046, .038, 9, ((.040, .17, .3, False), (-.040, .52, -.2, True), (.040, .86, .3, False)), .8)


@feito
def festa_tacas(tam=TAM):
    O, m, d = assado('festa_tacas', lambda: _tacas(tam).grava(tam)); T = Mao(O, m, d); no = lambda p: [q for q in O.id if q.startswith(p)]; T.cal('teto', 'teto-a', 'costas', 'poste', 'lado', 'canto', 'canto-lado', 'cornija', 'cornija-a', *no('meia'), *no('baixo'), *no('fundo'), *no('chao'), *no('frente'), *no('aba'), 'pe-coluna'); T.poe(t.marmore(T, '#e9dcc4', '#a5835c', .34, .50, .34, .34, 3, .06), T.de('soco', 'soco-a', 'canto-pe', 'pe-coluna').astype(F32))
    for n, w, li in (('a', BL, range(10)), ('b', BL, range(10)), ('c', BC, LC)):
        for i in li: T.cola('fundo-%s%d' % (n, i), d_vao(n, i, d * .95), lambda P, N: (P[:, 0] + w / 2, P[:, 1] + VAO[i] / 2))
    for n, w in (('l', BL), ('c', BC)):
        T.cola('chao-' + n, d_chao(n, d * .6), lambda P, N: (P[:, 0] + w / 2, P[:, 1] + (ZP - Z0) / 2)); T.pinta('#cfae86', 'baixo-' + n, rug=.7); T.cola('aba-' + n, d_aba(n, d * 1.35), lambda P, N: (P[:, 0] + w / 2, P[:, 1] + AB1 + .003), lambda P, N: N[:, 2] > .55); T.pinta('#8f2f20', 'aba-' + n, onde=lambda P, N: (N[..., 2] < .55).astype(F32))
        for k in (0, 1): T.cola('frente-%s%d' % (n, k), d_frente(n, k, d * 1.35), lambda P, N: (P[:, 0] + w / 2, P[:, 1] + TB), lambda P, N: N[:, 2] > .25)
    T.pinta(VERM, 'poste'); T.cola('lado', d_lado(d * .62), lambda P, N: (P[:, 0] + (ZP + D_ / 2) / 2, P[:, 1] + (YC - Y0) / 2)); T.cola('canto', d_canto(d * .70), lambda P, N: (P[:, 0] + PC / 2, P[:, 1] + (YC - Y0) / 2)); T.pinta(VERM, 'meia', onde=lambda P, N: f.passo(-.1125, -.1145, P[..., 0]).astype(F32))
    T.pinta(VERM, 'canto-cap'); T.pinta(AZUL, 'canto-cap', onde=lambda P, N: ((P[..., 1] < YC + .019) | (P[..., 1] > YC + .086)).astype(F32)); T.pinta(CAL2, 'canto-cap', onde=lambda P, N: ((np.abs(P[..., 1] - YC - .024) < .0035) | (np.abs(P[..., 1] - YC - .080) < .0035)).astype(F32))
    y0, y1 = Y0 + .026, YC - .098; an = lambda P: np.arctan2(P[:, 0], P[:, 2]); T.cola('coluna', d_coluna(d * .74), lambda P, N: (np.mod(an(P), TAU) * RT, P[:, 1] - y0)); T.cola('capitel', d_capitel(d * 1.1), lambda P, N: (np.mod(an(P), TAU) * RB, P[:, 1] - y1)); T.pinta(AZUL, 'abaco', rug=.45); T.pinta(CAL2, 'abaco', rug=.45, onde=lambda P, N: (np.abs(np.abs(P[..., 1]) - .0092) < .0011).astype(F32))
    T.cola('cornija', d_cornija(d * 1.2), lambda P, N: (np.where(N[:, 0] > .7, W_ / 2 - .007 + (D_ / 2 - .007 - P[:, 2]), P[:, 0]), P[:, 1] - YC), lambda P, N: np.abs(N[:, 1]) < .75); T.cola('cornija-a', d_cornija(d * 1.2, EIXO, EIXO / 10, EIXO / 20), lambda P, N: (P[:, 0] + EIXO / 2, P[:, 1] - YC), lambda P, N: np.abs(N[:, 1]) < .75)
    G_ = (XG, YP[G0], ZF - .004); T.cola('gruta', d_gruta(d * 1.0), lambda P, N: (P[:, 0] - XG + BC / 2, P[:, 1] - G_[1])); T.poe(t.ouro(T, lin_('#f2c25c'), .26), (T.de('gruta') & (T.P[..., 2] > G_[2] + .0012)).astype(F32)); T.pinta('#8f2f20', 'gruta', onde=lambda P, N: (P[..., 2] < G_[2] - .0008).astype(F32)); T.cola('concha', d_concha(d * .95), lambda P, N: xy_concha(P - [XG, G_[1], G_[2] - .028]))
    lascas(T, 'abaco', 'cornija', 'canto-cap'); T.cor *= (1 - .30 * f.passo(.075, .0, T.P[..., 1]) * T.de('soco', 'soco-a', 'canto-pe') * f.passo(.30, .62, t.ruido(T.P, .045, 21, 4)))[..., None].astype(F32); a, n, o = T.fecha(.20, .16, ao=.5)     # (no chips on the boards of the shelves: one picture serves them all, and the same chip on ten boards is no wear)
    q = T.de(*no('chao'), *no('baixo'), *no('meia'), 'concha', 'teto', 'teto-a'); a[q] = teto(a[q] * F32((1.20, 1.19, 1.17))); o[q, 0] = .45 + .55 * o[q, 0]; q = T.de(*no('fundo')); a[q] = teto(a[q] * F32((1.12, 1.11, 1.10))); o[q, 0] = .62 + .38 * o[q, 0]   # (the light that the lime gives back within a niche; and the cups, that are the lightest thing of the room)
    L_ = {k: O.lods(k) for k in ('parede-tacas', 'asa-tacas', 'asa-tacas-b', 'pilar-tacas', 'canto-tacas')}; L_['parede-tacas'] = afasta(L_['parede-tacas'], lambda P: (np.abs(P[..., 0].sum(1)) > 2.34) | (P[..., 1] > 2.88).all(1))
    guarda('festa_tacas', dict(festa_tacas=dict(t=(a, n, o))), {k: dict(lods=v, **(dict(anc=lugares_tacas()) if k == 'parede-tacas' else {})) for k, v in L_.items()}); print('  níveis', {k: [len(q[3]) for q in v] for k, v in L_.items()}, flush=True)
