# classico_festa_tacas: THE WALL OF A THOUSAND CUPS — 2.40 × 0.35 × 2.10, the whole back of the banquet room. Red posts that taper downward and
# go forward of the boards; six rows of plastered shelves, the running wave along each front and hollows hung under it, one over every cup; in the
# middle of the fifth row a deep niche where a great octopus holds the wall with its arms; and over the cornice a crest sawn out of one board: the
# sea that breaks on both sides, birds that come up from it, lilies. EMPTY: the cups are laid by the room, where lugares_tacas() says.
#   … classico_festa.py festa_tacas [ver] [tinta] [tam=2048]
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(AQUI), AQUI]
import forma as f, tinta as t, motivos as mo, classico_plano as cp
from classico_plano import Tela, forma, discos_, of, borra, curva, fita, andorinha, poe_oval, VERM, AZUL, OCRE, PRETO
from forma import TAU
from scipy import ndimage as nd
from classico_festa_mao import (BC, BL, BRASA, CAL, CAL2, CEU, D_, EX, F32, FOLGA, I4, MAR, MEL, PAS, PI, PO, S2, TAM, W_, XL, _alto, _doura, _fio, _onde,
                                _risca, _tinge, _vaga, afasta, assado, at, baixo, chapa, cima, corrida, erva, estrela, feito, fitas, folha, guarda, lascas,
                                lin_, Mao, mistura, murta, Obra, polvo, quina, rosa, terra, teto, velha, via)
VAO = (.325, .265, .235, .215, .190, .170); TB = .050; Y0 = .100; YP = [Y0 + sum(VAO[:i]) + TB * i for i in range(6)]; YC = YP[5] + VAO[5]    # (the rows, the greatest pots at the foot; their floors; the head of the columns)
ZT, ZF = -.165, .100; ZP = ZF - .012; XC, ZC = (-1.144, -.42375, .42375, 1.144), .119; NG = 3; HG = VAO[NG] + TB + VAO[NG + 1]                 # (the plastered back, the boards' fronts, their floors' end; the columns; the great niche: the fourth row and the fifth in one)
AB0, AB1 = .012, .050; CRW, CRH, CRE, CRY, CRZ = 2.36, .250, .020, YC + .100, .134                                                             # (the hanging edge at its hollows, at its drips; the crest: its sheet, its thickness, its foot, its depth)
RF, RT, RB, RA = .0385, .0445, .0540, 2.42                                                                                                     # (the shaft at its foot and at its top, the cushion; how far round it is made: behind is the post)


def aba(n, k):
    """The hanging edge under a board, n waves long: a sea wave upside down, broad round hollows and narrow drips. → x, how far it hangs."""
    a = np.linspace(0, TAU * n, k * n + 1); return PAS * (a - .50 * np.sin(a)) / TAU - n * PAS / 2, AB0 + (AB1 - AB0) * ((1 + np.cos(a)) / 2) ** 1.25


def _aba(n, k, fina=0, so=0):
    """Its front and the underside of it, in two sheets that share no point (a sharp edge stays sharp); fina: the edge rounded, for the sculpted one; so: the front alone, all that is seen from afar."""
    x, d = aba(n, k); s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(d)))]); e = [0, .0010, .0030, .0060] if fina else [0]; z = [-.0050, -.0024, -.0006, 0] if fina else [0]
    a = np.stack([np.stack([x, np.minimum(-d + q, -.0005), 0 * x + w], 1) for q, w in zip(e, z)] + [np.stack([x, 0 * x, 0 * x], 1)], 1); b = np.stack([np.stack([x, -d, 0 * x - .024], 1), np.stack([x, -d, 0 * x + z[0]], 1)], 1); l = np.concatenate([[0], np.cumsum(np.hypot(np.diff(e), np.diff(z)))]) if fina else np.zeros(1)
    A_ = f.grade(a, uv=np.stack([a[..., 0], a[..., 1] + AB1], -1)); B_ = f.grade(b, uv=np.stack([np.stack([s, s], 1) - s[-1] / 2, np.broadcast_to([[.060, .084 - l[-1]]], (len(s), 2))], -1)); return A_ if so else f.junta(A_, B_)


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
    P = f.suave([(.268, 0), (.290, .085), (.287, .185), (.246, .285), (.130, .362), (0, .392)], 500); P = np.concatenate([P, (P * [-1, 1])[::-1][1:]]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); L = s[-1]; T_ = f.nrm(np.gradient(P, axis=0)); N = np.stack([T_[:, 1], -T_[:, 0]], 1); N *= np.sign((N * (P - [0, .16])).sum(1))[:, None]; e = np.minimum(s, L - s); N[:, 1] *= f.passo(0, .055, e); N = f.nrm(N)
    a = TAU * 13 * s / L; w = .0120 * (((1 + np.cos(a)) / 2) ** 1.3 * -1.6 + .65) * np.clip(np.minimum(s, L - s) / .03, 0, 1) * onda_; Q = P + N * w[:, None]; i = np.linspace(0, len(Q) - 1, k); g = lambda A_: np.stack([np.interp(i, np.arange(len(Q)), A_[:, j]) for j in (0, 1)], 1); return g(Q), f.nrm(g(N)), L


def _gruta(k, fino):
    """The slab about the mouth: flat to the bay's four sides, a round cord along the mouth, the thickness of the wall within."""
    q, n, L = boca(k); w, h = BC / 2, HG; c = np.array([0., .10]); d = q - c; g = lambda a, b: np.where(b > 1e-9, a / np.maximum(b, 1e-9), 1e9); e = np.minimum(g(w, np.abs(d[:, 0])), np.where(d[:, 1] > 0, g(h - c[1], d[:, 1]), g(c[1], -d[:, 1]))); R = c + d * e[:, None]
    for cx in (w, -w): i = np.abs(R - [cx, h]).sum(1).argmin(); R[i] = [cx, h]
    R[0], R[-1] = [w, 0], [-w, 0]; se = [(.0180, 0.), (.0170, .0006), (.0148, .0052), (.0112, .0086), (.0076, .0094), (.0040, .0076), (.0012, .0040), (0, -.0010), (0, -.030)] if fino else [(.0180, 0.), (.0140, .0062), (.0076, .0096), (.0010, .0036), (0, -.030)]
    m0 = f.grade(np.stack([np.concatenate([R, 0 * R[:, :1]], 1), np.concatenate([q + n * .018, 0 * R[:, :1]], 1)], 1)); m0.uv = m0.V[:, :2] + [w, 0]; l = np.concatenate([[0], np.cumsum([math.hypot(a[0] - b[0], a[1] - b[1]) for a, b in zip(se[:-1], se[1:])])]); sq = np.linspace(0, L, k); U, V = np.meshgrid(sq, l + HG + .02, indexing='ij'); m1 = f.grade(np.stack([np.concatenate([q + n * o, np.full((k, 1), z)], 1) for o, z in se], 1), uv=np.stack([U, V], -1)); out = []
    for m in (m0, m1): T_ = m.tri(); nn = np.cross(m.V[T_[:, 1]] - m.V[T_[:, 0]], m.V[T_[:, 2]] - m.V[T_[:, 0]]); m.F = T_[:, ::-1] if nn[len(T_) // 2][2] < 0 else T_; out.append(f.limpa(m))
    return f.junta(*out)


def _concha(k, m, fundo=.205):
    """The vault behind it: a quarter of a shell of rock, from the mouth to one point of the floor at the back. Its uv is laid flat about that point, for one drawing over all of it."""
    q, n, L = boca(k, .35); q = q + n * .012; q[[0, -1], 1] = 0; a = np.linspace(0, PI / 2, m + 1); c, s = np.cos(a) ** .72, np.sin(a) ** .86; P = np.stack([np.stack([q[:, 0] * c_, q[:, 1] * c_, 0 * q[:, 0] - fundo * s_], 1) for c_, s_ in zip(c, s)], 1); l = np.linalg.norm(np.diff(P[:, ::-1], axis=1), axis=2); l = np.concatenate([np.zeros((k, 1)), np.cumsum(l, 1)], 1)[:, ::-1]; u = q / np.maximum(np.linalg.norm(q, axis=1), 1e-9)[:, None]; g = f.grade(P, uv=l[..., None] * u[:, None]); T_ = g.tri(); nn = np.cross(g.V[T_[:, 1]] - g.V[T_[:, 0]], g.V[T_[:, 2]] - g.V[T_[:, 0]]); g.F = T_[:, ::-1] if nn[(k // 2) * m * 0 + len(T_) // 2][2] < 0 else T_; return f.limpa(g)


def _tacas(tam, res=1.):
    O = Obra(); m = 'parede-tacas'; fe = f.fecha_normais; par = lambda nome, al, lv, vz=None, lo='igual', **q: O.add(m, nome, al, lv if lv.N is not None else fe(lv, 60), vz, longe=toma(lo, lv) if isinstance(lo, f.Malha) else lo, **{**dict(gaiola=.006), **q})
    # the foot, of gypsum: two halves of a moulding
    pa = [(0, 0), (.046, 0), (.052, -.0050), (.060, -.0060), (.060, -.0100), (.086, -.0100), (.0955, -.0135), (.100, -.0220), (.100, -(D_ / 2 - ZP))]; pd = [(0, 0), (.044, 0), (.048, -.0010), (.051, -.0030), (.052, -.0055), (.0595, -.0058), (.0600, -.0100), (.084, -.0100), (.0890, -.0106), (.0940, -.0130), (.0980, -.0170), (.0997, -.0215), (.100, -.0260), (.100, -(D_ / 2 - ZP))]
    par('soco', meia_volta(W_, D_, pd, 90), fe(meia_volta(W_, D_, pa), 50), [I4, EX], fe(meia_volta(W_, D_, [pa[i] for i in (0, 1, 5, 7, 8)]), 50), peso=.62)
    # the three bays: the painted back of each row, the floors, their undersides, the fronts with the thread, the hanging edges
    for n, w, xs, li in (('l', BL, (XL, -XL), range(6)), ('c', BC, (0.,), (0, 1, 2, 5))):
        for i in li: al, lv = reboco(w, VAO[i], s=i + (n == 'c') * 5); par('fundo-%s%d' % (n, i), al, lv, [at(x, YP[i] + VAO[i] / 2, ZT) for x in xs], peso=.70)
        pr = [i for i in range(6) if n == 'l' or i != NG + 1]; al, lv = reboco(w, ZP - ZT, onda_=.0006, s=3); par('chao-' + n, al, lv, [cima(x, YP[i], (ZP + ZT) / 2) for x in xs for i in pr], peso=.50); par('baixo-' + n, al, lv, [baixo(x, YP[i] - TB, (ZP + ZT) / 2) for x in xs for i in pr if i], peso=.26)
        de, po = quina(TB, .0095); nc = round(w / PAS)
        for k in (0, 1): iz = [i for i in pr if i and i % 2 == k]; par('frente-%s%d' % (n, k), corrido(w + .03, de, 60), fe(corrido(w + .03, po[1:]), 70), [at(x, YP[i], ZF) for x in xs for i in iz], fe(corrido(w + .03, [po[j] for j in (1, 3, 4, 7)]), 70), peso=1.5, gaiola=.004)
        ab = [i for i in pr[1:] + [6] if not (n == 'c' and i == NG + 2)]; par('aba-' + n, _aba(nc, 64, 1), fe(_aba(nc, 8), 50), [at(x, YP[i] - TB if i < 6 else YC, ZF - .010) for x in xs for i in ab], fe(_aba(nc, 4, so=1), 50), peso=1.45, gaiola=.004)
    # the posts, their cheeks, the outer sides, the soffit, the back
    hp = YC - Y0; al, lv = reboco(ZP - ZT, hp, s=7); zc = (ZP + ZT) / 2; e = lambda x, s: at(x, Y0 + hp / 2, zc, PI / 2) if s > 0 else EX @ at(-x, Y0 + hp / 2, zc, PI / 2); par('meia', al, lv, [e(x, 1) for x in (-1.1225, -BC / 2, BC / 2 + PO)] + [e(x, -1) for x in (1.1225, BC / 2, -BC / 2 - PO)], peso=.42); al, lv = reboco(PO, hp, .02, .0004); par('poste', al, lv, [at(x, Y0 + hp / 2, ZP - .001) for x in (BC / 2 + PO / 2, -BC / 2 - PO / 2, 1.16125, -1.16125)], peso=.30)
    al, lv = reboco(ZP + D_ / 2, hp, s=2); par('lado', al, lv, [at(1.1995, Y0 + hp / 2, (ZP - D_ / 2) / 2, PI / 2), EX @ at(1.1995, Y0 + hp / 2, (ZP - D_ / 2) / 2, PI / 2)], peso=.62); al, lv = reboco(2.38, .34, .03, .0004); par('teto', al, lv, [baixo(0, YC, -.004), cima(0, YC + .1105, -.006) @ np.diag([.994, .97, 1, 1])], peso=.16); al, lv = reboco(W_, CRY, .03, .0006); par('costas', al, lv, [at(0, CRY / 2, -D_ / 2, PI)], peso=.13, sombra=False)
    # the columns: a stone foot, the red shaft that grows upward, a cord of gold, the black cushion, the blue slab
    y0, y1 = Y0 + .026, YC - .098; ar = (-RA, RA); P, C = f.perfil(('p', .030, Y0), ('p', .0470, Y0 + .001), ('r', .0455, Y0 + .022, .40, 3), ('p', RF + .0015, y0), h=.0010); par('pe-coluna', f.torno(P, 120, arco=ar), f.torno_leve(C[1:], 16, ar, 80), [at(x, 0, ZC) for x in XC], f.torno_leve(C[[1, 2, 4]], 8, ar, 99), peso=.8)
    Y_ = np.linspace(y0, y1, 90); q = (Y_ - y0) / (y1 - y0); R_ = RF + (RT - RF) * q ** .85; par('coluna', f.torno(np.stack([R_, Y_], 1), 140, arco=ar), f.torno_leve(np.stack([R_, Y_], 1)[[0, 45, 89]], 16, ar, m=None), [at(x, 0, ZC) for x in XC], f.torno_leve(np.stack([R_, Y_], 1)[[0, 89]], 8, ar), peso=.86)
    P, C = f.perfil(('p', RT, y1), ('r', RT + .0002, y1 + .0105, .5, 3), ('p', RT + .0010, y1 + .013), ('c', RB - .0090, y1 + .027, .22, 2), ('r', RB - .0095, y1 + .064, .30, 4), ('p', .040, y1 + .069), h=.0008); par('capitel', f.torno(P, 140, arco=ar), f.torno_leve(C, 20, ar, 80), [at(x, 0, ZC) for x in XC], f.torno_leve(C[[0, 4, 6, 8, 10]], 10, ar, 99), peso=1.25)
    O.caixa(m, 'abaco', .1085, .0350, .1080, [at(x, YC - .0125, ZC) for x in XC], faces='xXyZ', biz=.0045, r=.006, passo=.003, peso=.95)
    # the cornice: a blue fillet, the round heads of the beams, a slab of lime; half of it, and the other half mirrored
    pd = [(0, 0), (.0170, 0), (.0195, -.0008), (.0205, -.0030), (.0210, -.0120), (.0820, -.0120), (.0825, -.0010), (.0835, .0030), (.0870, .0052), (.0920, .0060), (.1020, .0060), (.1070, .0048), (.1105, .0015), (.1120, -.0040), (.1120, -.070)]; pa = [(0, 0), (.0195, 0), (.0210, -.0120), (.0820, -.0120), (.0840, .0040), (.0920, .0060), (.1045, .0058), (.1120, -.0040), (.1120, -.070)]; CW, CD = W_ - .014, D_ - .014
    mv = at(0, YC, 0); par('cornija', meia_volta(CW, CD, pd, 90).move(mv), fe(meia_volta(CW, CD, pa).move(mv), 40), [I4, EX], fe(meia_volta(CW, CD, [pa[i] for i in (0, 1, 2, 3, 5, 6, 7, 8)]).move(mv), 40), peso=1.35)
    # the great niche: the grotto about its mouth, the vault of rock
    G_ = at(0, YP[NG], ZF - .004); par('gruta', _gruta(480, 1).move(G_), fe(_gruta(92, 0).move(G_), 50), None, None, peso=1.30); par('concha', _concha(200, 60).move(G_ @ at(0, 0, -.028)), fe(_concha(25, 6).move(G_ @ at(0, 0, -.028)), 80), None, fe(_concha(9, 3).move(G_ @ at(0, 0, -.028)), 80), peso=1.05, gaiola=.012)
    return O


def lugares_tacas():
    """Where the cups stand, bottom to top and left to right: each niche its floor's middle, its breadth, height and depth; each row whole; the great niche is the eleventh."""
    a = {}; k = 0; zm = (ZP + ZT) / 2 + FOLGA
    for i in range(6):
        for x, w in ((-XL, BL), (0, BC), (XL, BL)):
            if x == 0 and i == NG + 1: continue
            k += 1; g = x == 0 and i == NG; a['nicho%d' % k] = (x, YP[i], FOLGA - .02 if g else zm, .52 if g else w, .36 if g else VAO[i] - AB1 * (i < 5 or 1), .20 if g else ZP - ZT)
        a['fila%d' % (i + 1)] = (0, YP[i], zm, 2 * BL + BC + 2 * PO, ZP - ZT)
    return a
PASSARO = [(-1.66, 1.44), (-1.40, 1.60), (-1.17, 1.76), (-.90, 1.66), (-.66, 1.38), (-.20, 1.20), (.35, 1.02), (1.00, .78), (1.80, .60), (2.60, .56), (3.24, .66), (3.30, .56), (2.70, .32), (1.90, .24), (1.10, .26), (.45, .22), (-.20, .26), (-.72, .52), (-1.02, .92), (-1.20, 1.24), (-1.40, 1.40)]
ASA = [(-.80, .98), (-.62, 1.20), (-.22, 1.13), (.40, .94), (1.10, .72), (1.95, .55), (1.30, .48), (.60, .46), (-.05, .50), (-.55, .66)]


def _passaro(F, x, y, k, vira, seed):
    """A bird of the myrtle, sitting: the wing folded over a spiral at its shoulder, three rows of feathers, the long tail, a collar."""
    p = lambda q: mo.poe(np.asarray(q, float), x, y, 0, k, vira); c = lambda q, n=8, z=True: curva(p(q), n, z); B = forma(F, c(PASSARO)); _alto(F, B, .0125, .020, base=.004); _tinge(F, B, '#efe2c4'); dn = B > .5; g = lambda m, cor, a=1.: _tinge(F, m * dn, cor, a)
    b_ = forma(F, c([(-.95, .62), (-.98, 1.10), (-.60, 1.00), (-.20, .62), (-.30, .28), (-.66, .40)])); q = _onde(b_, int(.02 * F.px)); b_[q] = nd.gaussian_filter(b_[q], .0050 * F.px); g(b_, '#d98f70', .9); g(forma(F, c([(-1.78, 1.46), (-1.40, 1.72), (-1.10, 1.86), (-.72, 1.64), (-.70, 1.36), (-1.00, 1.38), (-1.22, 1.36), (-1.40, 1.32)])), '#2e6c8e')
    for i in range(5):   # (the tail: five long feathers, one over the other)
        t0 = i / 4; q = curva([(1.00, .66 - .30 * t0), (1.90, .52 - .22 * t0), (2.70, .50 - .14 * t0), (3.22, .62 - .06 * t0 - .10 * abs(t0 - .5))], 10); m = _fio(F, p(q), np.array([.09, .13, .15, .06]) * k, (0, 1)) * dn; _alto(F, m, .0035, .0022, 'folha', .010 - .0010 * i); g(m, ('#2e6c8e', '#efe2c4', '#a63a2a', '#efe2c4', '#2e6c8e')[i]); _risca(F, _fio(F, p(q[2:-3]), .018 * k), .0006, mistura(('#2e6c8e', '#efe2c4', '#a63a2a', '#efe2c4', '#2e6c8e')[i], '#1a1210', .45))
    A_ = forma(F, c(ASA)); da = A_ > .5; _alto(F, A_, .0058, .010, base=.0130); g(A_, '#3f86a6')
    for fila, (n, L, w, cor, y0, y1, x0, x1) in enumerate(((6, 1.45, .165, ('#24566f', '#efe2c4'), .60, .84, .45, .10), (7, .62, .19, ('#a63a2a', '#efe2c4'), .60, .98, .05, -.12))):
        for i in range(n):
            t0 = i / (n - 1); a = np.array([x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0]); q = curva([a, a + [L * .5, -.10 * t0 - .02], a + [L, -.26 * t0 + .0]], 8); m = _fio(F, p(q), np.array([.8, 1., .85, .30]) * w * k) * da; _alto(F, m, .0026, .0022, 'folha', .0185 + .0008 * fila); g(m, cor[i % 2]); _risca(F, _fio(F, p(q[1:-2]), .016 * k) * da, .0005, mistura(cor[i % 2], '#1a1210', .45))
    o = np.array([-.42, .86]); m = forma(F, p(poe_oval(*o, .34, .30, .2))); _alto(F, m, .0030, .004, base=.0205); g(m, '#d9a441'); s_ = F.mascara(lambda C, P: C.drawPath(via(p(mo.espiral(*o, .25, .035, 2.6, -1.9, 60))), mo.traca(P, .060 * k))); _alto(F, s_, .0016, .0012, 'cordao', .0230, .5); g(s_, '#7a2418')
    m = _fio(F, p(curva([(-1.10, 1.06), (-.86, 1.20), (-.62, 1.34)], 8)), .13 * k) * dn; _alto(F, m, .0024, .002, base=.0155); g(m, '#a63a2a'); q = discos_(F, [(*p([(-1.10 + .48 * j / 5, 1.06 + .28 * j / 5)])[0], .034 * k) for j in range(6)]); _alto(F, q, .002, .0012, base=.0170, sombra=0); _tinge(F, q, '#f0cf7c')      # (the collar and its beads)
    for q, w, cor, h in ((c([(-1.86, 1.42), (-1.62, 1.555), (-1.40, 1.575), (-1.42, 1.40)], 6), None, '#7a2418', .0125), (p([(-1.80, 1.44), (-1.44, 1.475)]), .018 * k, PRETO, None), (c([(-1.42, 1.60), (-1.22, 1.69), (-1.02, 1.58)], 8, False), .026 * k, PRETO, None)):
        m = forma(F, q) if w is None else _fio(F, q, w)
        if h: _alto(F, m, .0030, .003, base=h)
        _tinge(F, m, cor)
    e = p([(-1.20, 1.545)])[0]; s = 1 if vira else -1; [(_alto(F, m, h, r * k * .8, base=.0150, sombra=0) if h else m, _tinge(F, m, cor, 1, asp)) for r, cor, h, dx, asp in ((.120, PRETO, 0, 0, .5), (.100, '#f3ead6', .0016, 0, .4), (.055, PRETO, .0024, s * .012, .18)) for m in [discos_(F, [(e[0] + dx * k, e[1], r * k)])]]; return B


def _ramo(F, L, passo_, tam, seed, base=.0030):
    """A sprig of myrtle in relief: pointed leaves by pairs, each with its rib, and the red berries on their stalks."""
    L = np.asarray(L, float); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]); r = np.random.default_rng(seed); n = max(2, int(s[-1] / passo_)); cab = _fio(F, L, .0042); _alto(F, cab, .0030, .002, base=base); _tinge(F, cab, '#4e5f38'); tudo = cab; fr = []
    for i in range(1, n + 1):
        q = s[-1] * i / n; pt = np.array([np.interp(q, s, L[:, j]) for j in (0, 1)]); d = np.array([np.interp(min(q + 1e-3, s[-1]), s, L[:, j]) - np.interp(min(q, s[-1]) - 1e-3, s, L[:, j]) for j in (0, 1)]); a = math.atan2(d[1], d[0])
        for sd in ((1, -1) if i < n else (0,)):
            b = a + sd * (.80 + .10 * r.normal()); e = tam * (1.05 - .28 * i / n) * (1 + .06 * r.normal()); m = forma(F, mo.poe(curva([(0, 0), (.42, .185), (1, 0), (.42, -.185)], 10, True), *pt, b, e)); _alto(F, m, .0042, .0050, base=base + .0014 * ((i + (sd > 0)) % 2)); _tinge(F, m, ('#6f8a4e', '#8ea764')[(i + (sd > 0)) % 2]); _risca(F, _fio(F, mo.poe([(.05, 0), (.92, 0)], *pt, b, e), [.0016, .0006]), .0008, '#c9d3a0'); np.maximum(tudo, m, out=tudo)
        if i % 2 == 0: b = a + PI / 2 * (1 if i % 4 else -1); fr.append((*(pt + tam * .34 * np.array([math.cos(b), math.sin(b)])), tam * .125))
    q = discos_(F, fr); _alto(F, q, .0062, tam * .125, base=base + .002); _tinge(F, q, '#b03a2a', 1, .32); return np.maximum(tudo, q)


def _lirio_alto(F, x, y, H):
    """The lily between the birds: three petals thrown back in curls, the stamens with their heavy heads, a gilt lip to each."""
    p = lambda q, v=False: mo.poe(np.asarray(q, float), x, y, 0, H, v); tudo = np.zeros_like(F.z); lab = lambda m: _tinge(F, m * np.clip((.0024 - F.dist(m, teto=.004)) * F.px + .5, 0, 1), '#7a2c1a', .92, .5)
    for v in (0, 1): m = forma(F, curva(p([(0, .0), (.22, .16), (.50, .26), (.86, .20), (.56, .12), (.24, .0)], v), 8, True)); _alto(F, m, .0060, .008, base=.003); _tinge(F, m, '#6f8a4e'); _risca(F, _fio(F, p(curva([(.10, .06), (.48, .19), (.80, .195)], 8), v), .012 * H), .0009, '#c9d3a0'); np.maximum(tudo, m, out=tudo)     # (the two leaves at its foot)
    for q, L in ((-.30, .80), (-.11, .93), (.11, .93), (.30, .80)): m = _fio(F, p(curva([(0, .40), (q * .7, .66), (q * 1.25, L)], 8)), .022 * H); _alto(F, m, .0030, .002, base=.004); _tinge(F, m, '#a63a2a'); o = forma(F, p(poe_oval(q * 1.27, L + .012, .036, .062, -q * .9))); _alto(F, o, .0050, .006, base=.005); _doura(F, o); tudo = np.maximum.reduce([tudo, m, o])
    for v in (0, 1):   # (the side petals, each ending in a curl)
        t_ = np.vstack([curva([(.02, .10), (.10, .40), (.26, .62), (.50, .74), (.72, .70)], 10), mo.espiral(.70, .565, .135, .030, PI / 2, -1.25, 50)]); w = np.interp(np.linspace(0, 1, len(t_)), [0, .22, .45, .70, 1], [.10, .23, .20, .105, .045]); m = _fio(F, p(t_, v), w * H); _alto(F, m, .0100, .014, base=.005); _tinge(F, m, '#f3e7cb', 1, .45); lab(m); _risca(F, _fio(F, p(t_[:52], v), w[:52] * H * .15), .0014, '#a63a2a'); np.maximum(tudo, m, out=tudo)
    m = forma(F, curva(p([(0, .02), (.115, .22), (.150, .50), (.075, .78), (0, .90), (-.075, .78), (-.150, .50), (-.115, .22)]), 10, True)); _alto(F, m, .0105, .014, base=.0085); _tinge(F, m, '#f3e7cb', 1, .45); lab(m); _risca(F, _fio(F, p([(0, .12), (0, .46), (0, .74)]), np.array([.02, .045, .006]) * H), .0016, '#a63a2a'); np.maximum(tudo, m, out=tudo)
    m = forma(F, curva(p([(-.13, .0), (-.155, .12), (0, .20), (.155, .12), (.13, .0)]), 8, True)); _alto(F, m, .0090, .010, base=.0125); _tinge(F, m, '#2e6c8e'); lab(m); return np.maximum(tudo, m)


def crista(ppm):
    """The crest whole — two birds in the myrtle about a lily, the ground that rolls, the sea that breaks at the two ends —: its sheet, and how far inside its outline each point is."""
    F = folha(CRW, CRH, ppm, '#e0ab4e', False, 71, .5); w0 = CRW / 2; B0 = .012; X = (np.arange(F.nx) + .5) / F.px - w0; Y = ((F.ny - np.arange(F.ny) - .5) / F.py)[:, None] - B0; tudo = np.zeros_like(F.z)
    for s in S2:   # (the myrtle, behind)
        for j, L in enumerate(([(.63, .02), (.61, .095), (.51, .160), (.37, .190)], [(.65, .02), (.71, .080), (.690, .132)], [(.60, .02), (.565, .070), (.585, .118)], [(.170, .02), (.200, .070), (.185, .115)])): tudo = np.maximum(tudo, _ramo(F, curva([(w0 + s * a, b + B0) for a, b in L], 14), .021, (.040, .036, .032, .030)[j], 7 * j + (s > 0)))
    for s in S2:
        for a, r in ((.835, .0520), (.985, .0400), (1.098, .0300)): tudo = np.maximum(tudo, _vaga(F, w0 + s * a, B0 + .024 + r, r, s > 0))
    for s in S2: tudo = np.maximum(tudo, _passaro(F, w0 + s * .432, B0 + .032, .098, s < 0, 3 + s))
    tudo = np.maximum(tudo, _lirio_alto(F, w0, B0 + .018, .206))
    ch = .024 + .013 * np.exp(-((np.abs(X) - .43) / .17) ** 2) + .010 * np.exp(-(X / .10) ** 2); q = lambda a, b: np.clip(np.minimum(Y - a, b - Y) * F.py + .5, 0, 1).astype(F32); lado = np.clip((CRW / 2 - .002 - np.abs(X)) * F.px, 0, 1)[None].astype(F32); g = q(-1, ch) * lado
    pes = [];  [pes.append(curva([(w0 + s * .432 + s * (dx * .098), B0 + .064), (w0 + s * .432 + s * (dx - .06) * .098, B0 + .040), (w0 + s * .432 + s * (dx - .30) * .098, B0 + ch[int((w0 + s * .432) * F.px)] - .004)], 6)) for s in S2 for dx in (-.10, .22)]; m = F.mascara(lambda C, P: [C.drawPath(fita(z, .0072), P) for z in pes]); _alto(F, m, .0050, .003, base=.006); _tinge(F, m, '#a63a2a')
    _alto(F, g, .0110, .010, base=.004); _tinge(F, g, '#a63a2a'); _tinge(F, q(ch - .0105, ch - .0062) * lado, CAL2); _tinge(F, q(-1, .0060) * lado, '#2e6c8e'); _tinge(F, q(.0060, .0085) * lado, CAL2); tudo = np.maximum(tudo, np.maximum(g, m))
    # the field behind: what lies close about them all under one flowing line, its lip a cord of gold
    n = 3; e = lambda M_: nd.distance_transform_edt(M_) / (F.px / n); k = np.pad(tudo[::n, ::n] > .5, 70); f1 = e(e(~k) < .040) > .0290; f1 = f1[70:-70, 70:-70]; f1 = nd.zoom(f1.astype(F32), (F.ny / f1.shape[0], F.nx / f1.shape[1]), order=1) > .5; f1 |= Y < .012; f1 = f1 & (lado > .5) & (Y < CRH - B0 - .0015) & (Y > .0008 - B0); D = (nd.distance_transform_edt(np.pad(f1, 1)) - nd.distance_transform_edt(np.pad(~f1, 1, constant_values=True)))[1:-1, 1:-1] / F.px; D = nd.gaussian_filter(D, .0030 * F.px)
    lab, n_ = nd.label(D > 0); c_ = np.bincount(lab.ravel()); c_[0] = 0; D = np.where((lab == c_.argmax()) | (D <= 0), D, -.001); cam = (tudo < .5) & (D > 0); F.z = np.where(cam, .0030 * np.clip(D / .004, 0, 1), F.z)
    lb = np.clip(np.minimum(D - .0030, .0096 - D) * F.px + .5, 0, 1).astype(F32); F.z = np.where(lb > .5, np.maximum(F.z, .0030 + .0052 * np.sqrt(np.clip(1 - ((D - .0063) / .0034) ** 2, 0, 1))), F.z); _tinge(F, (np.clip(np.minimum(D - .0092, .0112 - D) * F.px + .5, 0, 1) * (tudo < .5)).astype(F32), PRETO, .9, .55); _doura(F, lb); return F, D


def vaso(T, tp, x, y, h, corpo, tinta, claro, vira=False, r=None, larg=.028):
    """A pot drawn as its painter would: the outline of one turn of the wheel, its handles, the bands and the figures of the slip. x, y: the middle of its foot; h: its height."""
    sx = dict(jarro=.60, anfora=.62, taca=.74, tigela=.86).get(tp, 1.); r = r or np.random.default_rng(1); X_ = lambda q: np.asarray(q, float) * [sx, 1]; par = lambda q: np.concatenate([np.asarray(q, float), (np.asarray(q, float) * [-1, 1])[::-1]]); cv = lambda q, n=8: curva(X_(q), n)
    F_ = dict(cone=[(.17, 0), (.185, .03), (.27, .36), (.36, .72), (.43, .97), (.43, 1)], xicara=[(.24, 0), (.27, .03), (.315, .30), (.37, .62), (.40, .84), (.45, .98), (.45, 1)], taca=[(.24, 0), (.25, .028), (.13, .065), (.062, .14), (.050, .26), (.056, .40), (.12, .48), (.27, .57), (.345, .72), (.355, .88), (.385, 1)],
              jarro=[(.17, 0), (.19, .025), (.29, .20), (.365, .40), (.345, .58), (.22, .72), (.125, .80), (.110, .86), (.130, .92)], anfora=[(.14, 0), (.16, .03), (.24, .16), (.38, .38), (.445, .58), (.40, .76), (.23, .87), (.10, .90), (.085, .93)], tigela=[(.20, 0), (.21, .05), (.34, .30), (.50, .66), (.56, .95), (.57, 1)])[tp]
    with T.em(x, y, h, vira):
        if tp == 'xicara': T.l(cv([(.36, .86), (.60, .90), (.70, .70), (.58, .46), (.32, .38)]), .085, corpo); T.l(cv([(.36, .86), (.60, .90), (.70, .70), (.58, .46), (.32, .38)]), .030, tinta)
        if tp == 'jarro': T.l(cv([(.10, .88), (.33, .93), (.46, .76), (.36, .54)]), .075, corpo); T.l(cv([(.12, .88), (.33, .93), (.46, .76), (.37, .56)]), .026, tinta); T.f(cv([(.13, .84), (.13, .95), (.02, .985), (-.20, 1.10), (-.35, 1.12), (-.22, .98), (-.125, .84)], 8), corpo, None); T.l(cv([(.13, .945), (.02, .975), (-.20, 1.09), (-.35, 1.12)]), .024, tinta)
        if tp == 'anfora': [T.l(cv([(s * .08, .985), (s * .24, .98), (s * .30, .86), (s * .26, .80)]), .06, corpo) for s in S2]; T.f(par(X_([(.10, .88), (.055, .93), (.085, .99), (.085, 1.0)])), corpo, None); T.l(X_([(-.085, .995), (.085, .995)]), .03, tinta)
        if tp == 'taca': [T.l(cv([(s * .32, .84), (s * .47, .84), (s * .45, .68), (s * .27, .60)]), .040, corpo) for s in S2]
        P = par(cv(F_)); T.f(P, corpo, None)
        with T.corte(P):
            T.lava(np.array([(-.7, -.1), (-.14, -.1), (-.24, .5), (-.12, 1.1), (-.7, 1.1)]), tinta, .16, .05); k = int(r.integers(0, 4)); y0, y1 = dict(cone=(.30, .80), xicara=(.22, .80), taca=(.60, .92), jarro=(.18, .66), anfora=(.30, .72), tigela=(.30, .84))[tp]; b = lambda q, w=larg, c=tinta: T.l([(-.7, q), (.7, q)], w, c)
            b(y0 - .04); b(y1 + .04); b(y1 + .085, larg * .55); b(.03, .05)
            if tp == 'taca': b(.20, .02); b(.26, .02)
            m = (y0 + y1) / 2; e = y1 - y0
            if k == 0: [T.l(mo.espiral(q * sx, m, min(e * .40, .155 * sx + .02), .030, -PI / 2, -1.5, 40), larg * 1.15, tinta) for q in (-.52, -.175, .175, .52)]                                              # (spirals)
            elif k == 1: [T.l(cv([(q, y0), (q + .03 * (1 if q > 0 else -1), m), (q + .09 * (1 if q > 0 else -1), y1)], 6), [.050, .040, .006], tinta) for q in np.linspace(-.42, .42, 8)]    # (reeds)
            elif k == 2: [T.l(np.stack([np.linspace(-.6, .6, 60), q + e * .07 * np.sin(np.linspace(-.6, .6, 60) * 21 + j)], 1), larg * 1.0, tinta) for j, q in enumerate(np.linspace(y0 + e * .14, y1 - e * .14, 3))]   # (water)
            else: [T.f(curva([(q, m - e * .38), (q + .085, m - e * .02), (q + .02, m + e * .40), (q - .02, m + e * .40), (q - .085, m - e * .02)], 6, True) * [sx, 1], tinta, None) for q in (-.42, -.14, .14, .42)]; [T.d(q * sx, m + e * .22, .028, claro, None) for q in (-.28, 0, .28)]   # (leaves)
        T.l(X_([F_[-1], (F_[-1][0] * -1, F_[-1][1])]), .030, tinta) if tp not in ('jarro', 'anfora') else None


def d_vao(n, i, dens):
    """The plaster behind a row: the depth of the sea at the sides, the ember in the middle, lighter row by row; under each hollow of the edge the shape of a cup, a breath lighter than the ground."""
    w, h = (BL, BC)[n == 'c'], VAO[i]; cor = (MAR, BRASA)[n == 'c'][i]; F = folha(w, h, dens, cor, seed=20 + i + 7 * (n == 'c'), asp=.66); Y = ((F.ny - np.arange(F.ny) - .5) / F.ny)[:, None]; r = np.random.default_rng(40 + i + 11 * (n == 'c')); nc = round(w / PAS)
    F.pinta(np.broadcast_to(np.clip(1 - Y * 2.4, 0, 1) ** 1.5, F.z.shape).astype(F32), mistura(cor, '#1a1512', .30), .8); F.pinta(np.broadcast_to(np.clip(Y * 1.4 - .4, 0, 1), F.z.shape).astype(F32), mistura(cor, CAL2, .16), .8); T = Tela(F, larg=.0014); fr = (n == 'c')
    cp_, ti, cl = mistura(cor, ('#f2e4c4', '#f6dcae')[fr], (.36, .36, .38, .36, .34, .34)[i]), mistura(cor, ('#1c4a66', '#6d2016')[fr], .60), mistura(cor, '#fff2d2', .62); tp = (('jarro', 'anfora'), ('taca', 'xicara'), ('taca', 'tigela'), ('xicara', 'cone'), ('cone', 'xicara'), ('cone', 'cone'))[i]; alt = dict(jarro=.80, anfora=.66, taca=.70, xicara=.50, tigela=.42, cone=.56)
    for k in range(nc):
        q = tp[(k + i) % 2]; e = min(h * alt[q], dict(jarro=.215, anfora=.175, taca=.165, xicara=.092, tigela=.088, cone=.092)[q]) * r.uniform(.94, 1.05); vaso(T, q, (k + .5) * PAS + r.uniform(-.004, .004), .003, e, cp_, ti, cl, bool(r.integers(0, 2)) if q != 'anfora' else False, r)
    T.assenta(vario=.12, treme=.0012, grosso=.00025, seed=i); F.pinta(F.faixa(0, .0035), ti, .8); return velha(F)


def d_frente(n, k, dens):
    """The front of a board: the running spiral, three to a cup's place, an eye of gold in each."""
    w = (BL, BC)[n == 'c']; F = folha(w, TB, dens * 1.05, CAL2, True, seed=31 + k, asp=.50); N_ = round(w / PAS) * 3; a = (AZUL, VERM)[k]; corrida(F, .0076, TB - .0076, a, CAL2, (OCRE, OCRE)[k], n=N_, alto=1.25); fitas(F, (.0064, .0080, OCRE), (TB - .0080, TB - .0064, OCRE)); o = discos_(F, [((i + .5) * w / N_, TB / 2, .0048) for i in range(-1, N_ + 1)]); F.poe(o, .0016, 'redondo', .0045, 'soma'); of.ouro(F, o); F.r = np.where(F.m > .5, .28, F.r); return velha(F, k=.06)


def d_aba(n, dens):
    """The hanging edge: a red lip along the wave, a thread of blue, a drop in each drip."""
    w = (BL, BC)[n == 'c']; nc = round(w / PAS); h = AB1 + .003; F = folha(w, h, dens * 1.05, CAL2, True, seed=36, asp=.55); x, d = aba(nc, 120); x = x + w / 2; m = forma(F, np.concatenate([np.stack([x, h - d], 1), [(w, h + .02), (0, h + .02)]])); D = F.dist(m, teto=.03) if 'teto' in F.dist.__code__.co_varnames else F.dist(m); b = lambda a, c: np.clip(np.minimum(D - a, c - D) * F.px + .5, 0, 1) * (m > .5)
    F.pinta(1 - m, VERM, 1); F.pinta(b(-1, .0042), VERM, 1); F.pinta(b(.0042, .0050), PRETO, .8); q = b(.0072, .0090) * (np.broadcast_to(((F.ny - np.arange(F.ny) - .5) / F.py)[:, None], F.z.shape) < h - .0045); F.pinta(q, AZUL, 1); g = forma(F, *[curva([(k * PAS, h - AB1 + .0125), (k * PAS + .0050, h - AB1 + .0215), (k * PAS, h - AB1 + .0335), (k * PAS - .0050, h - AB1 + .0215)], 8, True) for k in range(nc + 1)]); F.poe(g, .0010, 'redondo', .004, 'soma'); F.pinta(g, OCRE, 1); return velha(F, k=.06)


def d_chao(n, dens):
    """A row's floor: burnished lime, a red lip in front, a ring for the foot of each cup, two deep; the marks that wet feet left."""
    w, h = (BL, BC)[n == 'c'], ZP - ZT; F = folha(w, h, dens, '#ecdcb6', seed=44, asp=.40); fitas(F, (0, .009, VERM), (.012, .0145, AZUL)); T = Tela(F, larg=.0014); r = np.random.default_rng(9); arco = lambda x, y, R, a, b, W, c, al: T.l(np.stack([x + R * np.cos(np.linspace(a, b, 40)), y + R * np.sin(np.linspace(a, b, 40))], 1), W, c, al)
    for i in range(round(w / PAS)):
        for y in (.068, .176): arco((i + .5) * PAS, y, .0275, 0, TAU, .0022, '#a8402c', .55); arco((i + .5) * PAS, y, .0225, 0, TAU, .0010, '#a8402c', .45)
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


def d_cornija(dens):
    """The round heads of the beams between a blue fillet and the slab: a rosette on each, its heart of gold."""
    w = W_ / 2 + D_; u = (W_ / 2 - .007) / 19.5; F = folha(w, .112, dens * 1.05, CAL2, False, 51, .55); fitas(F, (0, .0170, AZUL), (.0205, .0825, '#6f2318'), (.0885, .0910, VERM), (.0925, .0935, AZUL)); g = F.faixa(.0170, .0205); of.ouro(F, g); p = discos_(F, [((k + .5) * u / 2, .0088, .0034) for k in range(int(w / u * 2) + 1)]); F.poe(p, .0008, 'redondo', .003, 'soma'); F.pinta(p, CAL2, 1)
    xs = [k * u for k in range(int(w / u) + 2)]; yc = .0515; o = discos_(F, [(x, yc, .0262) for x in xs]); F.poe(o, .0065, 'redondo', .010, 'soma'); F.pinta(o, CAL2, 1, .5); a = discos_(F, [(x, yc, .0215) for x in xs]) - discos_(F, [(x, yc, .0168) for x in xs]); F.pinta(np.clip(a, 0, 1), AZUL, 1); z0 = F.z.copy()
    pe = forma(F, *[poe_oval(x + math.cos(b) * .0098, yc + math.sin(b) * .0098, .0060, .0034, b) for x in xs for b in np.arange(8) * TAU / 8 + .39]); F.poe(pe, .0016, 'redondo', .003, 'soma'); F.pinta(pe, VERM, 1); e = discos_(F, [(x, yc, .0048) for x in xs]); F.poe(e, .0026, 'redondo', .004, 'soma'); of.ouro(F, e); q = forma(F, *[mo.poe(curva([(0, .5), (.30, 0), (0, -.5), (-.30, 0)], 6, True), x + u / 2, yc, 0, .046) for x in xs]) * (1 - np.clip(borra(o, 1.5, False) * 2, 0, 1)); F.pinta(q, OCRE, 1); F.r = np.where(F.m > .5, .28, F.r); return velha(F, k=.07)


def d_gruta(dens):
    """About the mouth of the great niche: bands that waver like water round a cave — red, lime, the blue sea with its foam, lime again —, then the honey of the wall, and lilies of lime in the corners."""
    F = folha(BC, HG, dens * 1.15, MEL, False, 55, .55); q, n, L = boca(900); q = q + [BC / 2, 0]; m = forma(F, np.concatenate([q, [(q[-1][0], -.02), (q[0][0], -.02)]])); D = nd.distance_transform_edt(m < .5) / F.px; from scipy.spatial import cKDTree; Y, X = np.mgrid[0:F.ny:2, 0:F.nx:2]; s = cKDTree(q).query(np.stack([(X.ravel() + .5) / F.px, (F.ny - Y.ravel() - .5) / F.py], 1))[1].reshape(X.shape) / 899.; s = np.repeat(np.repeat(s, 2, 0), 2, 1)[:F.ny, :F.nx]
    b = lambda a, c, ka=0., kc=0., f0=0., n_=13: np.clip(np.minimum(D - (a + ka * np.cos(TAU * n_ * s + f0)), (c + kc * np.cos(TAU * n_ * s + f0)) - D) * F.px + .5, 0, 1).astype(F32); F.pinta(b(.030, 9), '#e6b152', .9)
    z = [(.016, .0285, 0, .0025, VERM), (.0285, .0325, .0025, .0030, CAL2), (.0325, .0560, .0030, .0055, AZUL), (.0560, .0600, .0055, .0060, CAL2), (.0600, .0660, .0060, .0062, VERM)]
    for a, c, ka, kc, cor in z: k = b(a, c, ka, kc); F.poe(k, .0016, 'redondo', .006, 'soma'); F.pinta(k, cor, 1, .5)
    k = b(.0425, .0450, .0040, .0040) ; F.pinta(k, CEU, .95); i = (np.arange(26) + .5) / 26 * 899; Q = np.stack([np.interp(i, np.arange(900), q[:, j]) + np.interp(i, np.arange(900), n[:, j]) * .0385 for j in (0, 1)], 1); o = discos_(F, [(x, y, .0036) for x, y in Q]); F.poe(o, .0016, 'redondo', .003, 'soma'); F.pinta(o, CAL2, 1)
    ro = [(BC / 2 + s_ * (BC / 2 - x), HG - y, R) for s_ in S2 for x, y, R in ((.047, .047, .0330), (.104, .026, .0145), (.026, .104, .0145))]; pe = forma(F, *[poe_oval(x + math.cos(a) * R * .60, y + math.sin(a) * R * .60, R * .38, R * .205, a) for x, y, R in ro for a in np.arange(9) * TAU / 9 + .2]); F.poe(pe, .0030, 'redondo', .006, 'soma'); F.pinta(pe, CAL2, 1, .5); F.sombra(pe, '#7a3f1c', .35, .0025) if hasattr(F, 'sombra') else None; o = discos_(F, [(x, y, R * .26) for x, y, R in ro]); F.poe(o, .0040, 'redondo', .005, 'soma'); of.ouro(F, o)      # (white rosettes in the corners, their hearts of gold)
    F.pinta(F.faixa(HG - .0050, HG), VERM, 1); X = (np.arange(F.nx) + .5) / F.px; F.pinta(np.broadcast_to(np.clip((.0050 - np.minimum(X, BC - X)) * F.px + .5, 0, 1)[None], F.z.shape).astype(F32), VERM, 1); return velha(F, k=.08)


def d_concha(dens):
    """The vault, laid flat about the back of its floor: honey that deepens to the mouth, the octopus with open arms, weed and shells where it leaves room."""
    w, h = 1.06, .62; F = folha(w, h, dens * .95, '#eab553', False, 57, .50); X = (np.arange(F.nx) + .5) / F.px - w / 2; Y = ((F.ny - np.arange(F.ny) - .5) / F.py)[:, None] - .02; R = np.hypot(X[None] / 1.12, Y - .16); F.pinta(np.clip(1 - R / .30, 0, 1).astype(F32), '#cf8433', .55); F.pinta(np.clip((R - .22) / .20, 0, 1).astype(F32), '#f6d488', .55); T = Tela(F, larg=.0022)
    for x, y, H, g, c, sd in ((-.318, .004, .150, 1.45, '#5d7d55', 1), (-.285, .004, .100, 1.75, '#7f9a5e', 2), (.322, .004, .145, 1.68, '#5d7d55', 3), (.288, .004, .095, 1.35, '#7f9a5e', 6), (-.055, .468, .085, -1.75, '#5d7d55', 4), (.060, .468, .080, -1.40, '#7f9a5e', 5), (-.235, .415, .085, -1.0, '#7f9a5e', 7), (.240, .412, .085, -2.1, '#5d7d55', 8)): erva(T, x + w / 2, y + .02, H, g, c, sd)
    [cp.ourico(T, x + w / 2, y + .02, R_, '#7a2c22') for x, y, R_ in ((-.205, .026, .019), (.198, .024, .017))]
    polvo(T, F, w / 2, .205, .268, '#1f5673', '#f3e2b8'); [estrela(T, x + w / 2, y + .02, R_, g, c, 5) for x, y, R_, g, c in ((-.115, .030, .022, .3, VERM), (.10, .028, .018, 1.1, VERM), (.31, .33, .020, .7, CAL2), (-.325, .325, .018, .2, CAL2))]
    T.assenta(vario=.12, treme=.0012, grosso=.0011, seed=3); X_, Y_ = X[None], Y; F.pinta((np.clip((.006 - Y_) * F.py + .5, 0, 1) * np.ones_like(X_)).astype(F32), VERM, 1); return velha(F, k=.08)
_TAB = {}


def xy_concha(P):
    """Where on the flat drawing a point of the vault lies (its own place: the mouth's plane at z 0)."""
    if not _TAB: q, n, L = boca(400, .35); q = q + n * .012; q[[0, -1], 1] = 0; _TAB.update(an=np.arctan2(q[:, 1], q[:, 0]), R=np.linalg.norm(q, axis=1))
    a = np.linspace(0, PI / 2, 200); rs = np.linspace(.20, .50, 60); c, s = np.cos(a) ** .72, np.sin(a) ** .86; d = np.hypot(rs[:, None] * np.diff(c)[None], .205 * np.diff(s)[None]); l = np.concatenate([np.cumsum(d[:, ::-1], 1)[:, ::-1], np.zeros((60, 1))], 1); an = np.arctan2(np.maximum(P[:, 1], 0), P[:, 0]); R = np.interp(an, _TAB['an'], _TAB['R']); k = np.clip(np.hypot(P[:, 0], P[:, 1]) / R, 0, 1); z = np.clip(-P[:, 2] / .205, 0, 1); A_ = np.arctan2(z ** (1 / .86), k ** (1 / .72)); L_ = nd.map_coordinates(l, [(R - .20) / .30 * 59, A_ / (PI / 2) * 199], order=1, mode='nearest'); return L_ * np.cos(an) + .53, L_ * np.sin(an) + .02


def d_lado(dens):
    """The wall's outer sides: a tall panel, a sprig of myrtle climbing it, birds."""
    w, h = ZP + D_ / 2, YC - Y0; F = folha(w, h, dens * .8, CAL, seed=41); X = (np.arange(F.nx) + .5) / F.px; b = lambda a, c, cor: F.pinta(np.broadcast_to((np.clip(np.minimum(X - a, c - X) * F.px + .5, 0, 1))[None], F.z.shape).astype(F32), cor, .97, .6); [b(*q) for q in ((0, .012, VERM), (w - .012, w, VERM), (.018, .022, AZUL), (w - .022, w - .018, AZUL))]; F.pinta(F.faixa(0, .012), VERM, .97); F.pinta(F.faixa(h - .012, h), VERM, .97)
    terra(F, .30, .022, w, MEL, .5); terra(F, .16, .016, w / 1.5, CEU, 2.1); T = Tela(F, larg=.0022); m = w / 2; L = curva([(m + .005, .10), (m - .025, .40), (m + .03, .70), (m - .035, 1.00), (m + .02, 1.28), (m - .005, 1.52)], 30); murta(T, L, .036, .048, 5)
    for p, a, g in (((m - .008, .55), .085, .55), ((m - .003, .85), .08, 2.6), ((m, 1.13), .08, .55)): e = np.array(p) + a * np.array([math.cos(g), math.sin(g)]); murta(T, curva([p, (np.array(p) + e) / 2 + [0, .012], e], 10), .026, .034, int(p[1] * 9)); rosa(T, *(e + .016 * np.array([math.cos(g), math.sin(g)])), .0125, CAL2, OCRE, None, 5, g)
    andorinha(T, m + .05, 1.42, .050, .3); andorinha(T, m - .06, .78, .042, -.2, True); T.assenta(vario=.10, treme=.001, seed=3); return velha(F)


@feito
def festa_tacas(tam=TAM):
    O, m, d = assado('festa_tacas', lambda: _tacas_pronta(tam)); T = Mao(O, m, d); no = lambda p: [q for q in O.id if q.startswith(p)]; T.cal('teto', 'costas', 'poste', 'lado', *no('meia'), *no('baixo'), *no('fundo'), *no('chao'), *no('frente'), *no('aba'), 'pe-coluna'); T.poe(t.marmore(T, '#e9dcc4', '#a5835c', .34, .50, .34, .34, 3, .06), T.de('soco', 'pe-coluna').astype(F32))
    for n, w, li in (('l', BL, range(6)), ('c', BC, (0, 1, 2, 5))):
        for i in li: T.cola('fundo-%s%d' % (n, i), d_vao(n, i, d * .75), lambda P, N: (P[:, 0] + w / 2, P[:, 1] + VAO[i] / 2))
        T.cola('chao-' + n, d_chao(n, d * .6), lambda P, N: (P[:, 0] + w / 2, P[:, 1] + (ZP - ZT) / 2)); T.pinta('#cfae86', 'baixo-' + n, rug=.7); T.cola('aba-' + n, d_aba(n, d * 1.45), lambda P, N: (P[:, 0] + w / 2, P[:, 1] + AB1 + .003), lambda P, N: N[:, 2] > .55); T.pinta('#8f2f20', 'aba-' + n, onde=lambda P, N: (N[..., 2] < .55).astype(F32))
        for k in (0, 1): T.cola('frente-%s%d' % (n, k), d_frente(n, k, d * 1.5), lambda P, N: (P[:, 0] + w / 2, P[:, 1] + TB), lambda P, N: N[:, 2] > .25)
    T.pinta(VERM, 'poste'); T.cola('lado', d_lado(d * .62), lambda P, N: (P[:, 0] + (ZP + D_ / 2) / 2, P[:, 1] + (YC - Y0) / 2)); T.pinta(VERM, 'meia', onde=lambda P, N: f.passo(-.1125, -.1145, P[..., 0]).astype(F32))
    y0, y1 = Y0 + .026, YC - .098; an = lambda P: np.arctan2(P[:, 0], P[:, 2]); T.cola('coluna', d_coluna(d * .86), lambda P, N: (np.mod(an(P), TAU) * RT, P[:, 1] - y0)); T.cola('capitel', d_capitel(d * 1.25), lambda P, N: (np.mod(an(P), TAU) * RB, P[:, 1] - y1)); T.pinta(AZUL, 'abaco', rug=.45); T.pinta(CAL2, 'abaco', rug=.45, onde=lambda P, N: (np.abs(np.abs(P[..., 1]) - .0092) < .0011).astype(F32))
    T.cola('cornija', d_cornija(d * 1.35), lambda P, N: (np.where(N[:, 0] > .7, W_ / 2 - .007 + (D_ / 2 - .007 - P[:, 2]), P[:, 0]), P[:, 1] - YC), lambda P, N: np.abs(N[:, 1]) < .75); G_ = (0, YP[NG], ZF - .004); T.cola('gruta', d_gruta(d * 1.3), lambda P, N: (P[:, 0] + BC / 2, P[:, 1] - G_[1])); T.poe(t.ouro(T, lin_('#f2c25c'), .26), (T.de('gruta') & (T.P[..., 2] > G_[2] + .0012)).astype(F32)); T.pinta('#8f2f20', 'gruta', onde=lambda P, N: (P[..., 2] < G_[2] - .0008).astype(F32)); T.cola('concha', d_concha(d * 1.05), lambda P, N: xy_concha(P - [0, G_[1], G_[2] - .028]))
    _CRISTA[:] = _CRISTA or _folha_crista(); Fc = _CRISTA[0]; T.pinta('#e0ab4e', 'crista'); T.cola('crista', Fc, lambda P, N: (P[:, 0] + CRW / 2, P[:, 1] - CRY), lambda P, N: P[:, 2] > CRZ + .004); lascas(T, 'abaco', 'cornija', 'crista'); T.cor *= (1 - .30 * f.passo(.075, .0, T.P[..., 1]) * T.de('soco') * f.passo(.30, .62, t.ruido(T.P, .045, 21, 4)))[..., None].astype(F32); a, n, o = T.fecha(.24, .16, ao=.5)     # (no chips on the boards of the shelves: one picture serves them all, and the same chip on ten boards is no wear)
    q = T.de(*no('fundo'), *no('chao'), *no('baixo'), 'meia', 'concha', 'teto'); a[q] = teto(a[q] * F32((1.20, 1.19, 1.17))); o[q, 0] = .45 + .55 * o[q, 0]   # (the light that the lime gives back within a niche: the wall is the lightest thing of the room)
    anc = lugares_tacas(); guarda('festa_tacas', dict(festa_tacas=dict(t=(a, n, o))), {'parede-tacas': dict(lods=(L_ := afasta(O.lods('parede-tacas'), lambda P: (np.abs(P[..., 0].sum(1)) > 2.34) | (P[..., 1] > 1.83).all(1))), anc=anc)}); print('  níveis', [len(q[3]) for q in L_], flush=True)


def _folha_crista():
    """The crest's sheet: its broad relief (for the sculpted plate) apart from the fine one (for the paint)."""
    Fc, Dc = crista(1100); B_ = nd.gaussian_filter(Fc.z, .0030 * Fc.px); Fc.z = Fc.z - B_; velha(Fc, k=.05); Fc.r = np.where(Fc.m > .5, .28, Fc.r); return Fc, Dc, B_
_CRISTA = []


def _tacas_pronta(tam):
    O = _tacas(tam); _CRISTA[:] = _folha_crista(); s = max(1, int(_CRISTA[0].ss)); al, lv = chapa(_CRISTA[2][::s, ::s], _CRISTA[1][::s, ::s], CRW, CRH, CRE); M_ = at(0, CRY, CRZ); print('  crista', len(lv.tri())); O.add('parede-tacas', 'crista', al.move(M_), lv.move(M_), longe=None, gaiola=.016, peso=1.0); return O.grava(tam)
