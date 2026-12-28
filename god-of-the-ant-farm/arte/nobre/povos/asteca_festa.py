# asteca_festa: the lord's meal — the golden screen of the hummingbirds' tree, the seat of woven reed and the jaguar's hide laid on it, the
# guests' mats, the low table with stepped feet and its cloth, the tall painted jars on their ring stands, the little brazier that keeps a dish
# warm, and the small things (the chocolate's cup and its stirrer, the dish on rattle feet, the jug, the bouquet, the lacquered gourd); and the
# family's chair, bench, mat and loom. Each empty: what stands on them is another's to lay (planos/vitrine.md §3, the group «corte»).
#   NOBRE_RASCUNHO=/tmp/x VENV/bin/python arte/nobre/povos/asteca_festa.py festa_biombo [festa_assento festa_lenho festa_barro] [ver] [tinta] [tam=512]
#   … pacote      writes js/nobre-asteca-corte.js («mais»: only its list of the group's other files)
# What is painted is a drawing in metres (tela.Tela, with the figures of the hall's own painter) read by the place on the piece, never by the uv.
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(AQUI), AQUI]
TAM = next((int(a[4:]) for a in sys.argv if a.startswith('tam=')), 1024); sys.argv = [a for a in sys.argv if not a.startswith('tam=')]
import forma as f, tinta as t, motivos as mo, asteca_figuras as D
from tela import Tela, cv, ab, bola, caixa as ret, mix, pena, FOLHA_OURO
from atelie import Atelie
from cores import ASTECA as K
from scipy import ndimage as nd
from forma import Peca, TAU, mat, rot_x, rot_y, rot_z, v3

A = Atelie('asteca', grupo='corte', herois=('festa_biombo',), Q=dict(festa_biombo=dict(a=62, n=56, o=60), festa_assento=dict(a=44, n=42, o=46), festa_lenho=dict(a=54, n=46, o=50), festa_barro=dict(a=62, n=48, o=54)), relevo=dict(festa_biombo=.4, festa_assento=.5, festa_lenho=.5, festa_barro=.5))
feito, assado, guarda = A.feito, A.assado, A.guarda
VERM, REB, TURQ, OURO, OCRE, PLUMA, AZUL, PRETO, CEDRO, ROSA, JUNCO, BARRO = (K[k] for k in ('vermelho', 'reboco', 'turquesa', 'ouro', 'ocre', 'pluma', 'azul', 'preto', 'cedro', 'rosa', 'junco', 'barro'))
D.TINTA = '#3a1e14'; D.COLIBRI = dict(D.COLIBRI, rem=['#1f6f8a', TURQ], ponta='#2c5f9a')   # (feather and gold take a brown line, not the scribe's soot; the bird's quills in its own light)
TINTA, CREME, VERM2, TURQ2, PLUMA2, PLUMA3, OCRE2, VINHO = D.TINTA, D.CREME, D.VERM2, D.TURQ2, D.PLUMA2, D.PLUMA3, D.OCRE2, D.VINHO
MASC = ('r', 'g', 'b', 'pt', 'ou')   # (a colour, how much of it is paint, how much gold: what the oven carries from the sculpture to the painter; where neither is, the piece's wood)
F32 = np.float32; PI = math.pi; I4 = np.eye(4); P_ = f.passo; FINO = .0013 if TAM >= 1024 else .0026
T4 = lambda x=0, y=0, z=0, r=0.0, rx=0.0, rz=0.0, s=1.0: mat(rot_y(r) @ rot_x(rx) @ rot_z(rz), (x, y, z)) @ np.diag([s, s, s, 1.0]) if np.ndim(s) == 0 else mat(rot_y(r) @ rot_x(rx) @ rot_z(rz), (x, y, z)) @ np.diag([*s, 1.0])
EX, EZ = np.diag([-1.0, 1, 1, 1]), np.diag([1.0, 1, -1, 1])


# ------------------------------ colour carried by the sculpture ------------------------------
def tom(c, pt=1.0, ou=0.0):
    """The masks of a coloured relief: c (…, 3) linear."""
    c = np.asarray(c, F32); s = c.shape[:-1]; return dict(r=c[..., 0], g=c[..., 1], b=c[..., 2], pt=np.broadcast_to(np.asarray(pt, F32), s) * (1 - np.broadcast_to(np.asarray(ou, F32), s)), ou=np.broadcast_to(np.asarray(ou, F32), s))


class Cores:
    """The paint of a relief as it is laid: one colour after another by its mask, gold too."""
    def __init__(s, sh, c=None): s.c = np.zeros((*sh, 3), F32); s.pt = np.zeros(sh, F32); s.ou = np.zeros(sh, F32); c and s.poe(c)
    def poe(s, c, k=1.0, ouro=0): k = np.broadcast_to(np.asarray(k, F32), s.pt.shape); s.c += (t.lin(c) - s.c) * k[..., None]; s.pt += ((0 if ouro else 1) - s.pt) * k; s.ou += ((1 if ouro else 0) - s.ou) * k; return s
    def m(s): return dict(r=s.c[..., 0], g=s.c[..., 1], b=s.c[..., 2], pt=s.pt, ou=s.ou)


class Obra:
    """The pieces of one set, each to its models; the wood's way by piece."""
    def __init__(s): s.p, s.eixo, s.de = [], {}, {}
    def __iter__(s): return iter(s.p)
    def add(s, modelo, nome, al, lv, vezes=None, eixo=None, longe=None, **q):
        modelos = modelo if isinstance(modelo, dict) else {modelo: vezes or [I4]}; m0 = next(iter(modelos)); p = Peca(nome, al, lv, modelos[m0], id=len(s.p) + 1, modelo=q.pop('sombra_de', m0), **{**dict(gaiola=.010), **q}); s.p.append(p); s.eixo[p.id] = eixo
        for m, v in modelos.items(): s.de.setdefault(m, []).append((len(s.p) - 1, v))
        if longe is not None: p.de_longe(longe)
        return p
    def modelos(s):
        import copy; out = {}
        for m, l in s.de.items():
            out[m] = []
            for i, v in l: q = copy.copy(s.p[i]); q.vezes = [np.asarray(M, float) for M in v]; out[m].append(q)
        return out
    def grava(s, tam, longe=.35, perto=.022):
        n = {m: sum(len(q.leve.tri()) * len(q.vezes) for q in l) for m, l in s.modelos().items()}; print('  triângulos', n, flush=True); d = f.empacota(s.p, tam, 4); print('  densidade %.0f' % d, flush=True); m = f.grava(s.p, tam, MASC, ao_longe=longe, ao_perto=perto); return s, m, d


def lida(F, x, y, volta=False):
    """The drawing read at (x, y) metres → a painter's layer (colour, roughness, metal, height)."""
    x, y = np.asarray(x, F32), np.asarray(y, F32); X, Y = x * F.px - .5, np.clip((F.h - y) * F.py - .5, 0, F.ny - 1); X = np.mod(X, F.nx) if volta else np.clip(X, 0, F.nx - 1); q = lambda I: nd.map_coordinates(I, [Y.ravel(), X.ravel()], order=1, mode='grid-wrap' if volta else 'nearest').reshape(x.shape).astype(F32)
    return np.stack([q(F.c[..., k]) for k in range(3)], -1), q(F.r), (q(F.m.astype(F32)) > .5).astype(F32), q(F.z)


def acaba(O, T, m, rug=.62, gasto=.20, sujo=.55, quina=.28, clara='#8f5a34', escura='#4c2814', luz=1.0):
    """What every set takes: its woods by their own way, the sculpture's paint, dust and wear, the gold."""
    ids = T.ids; pau = [i for i, e in O.eixo.items() if e is not None]
    if pau: e = np.zeros((*ids.shape, 3), F32); [e.__setitem__(ids == i, np.asarray(O.eixo[i], F32)) for i in pau]; e[(e ** 2).sum(-1) < .1] = (0, 1, 0); T.poe(t.madeira(T, e, clara, escura, .0075, .40), T.id(*pau))
    P = T.P; n = t.ruido(P, .09, 0, 4); b = t.ruido(P, .006, 1, 2); c = np.stack([T[k] for k in 'rgb'], -1) * (1 + (n[..., None] - .5) * .42) * (1 + (b[..., None] - .5) * .22) * luz; w = np.clip(T.aresta * .9 + P_(.68, .74, t.ruido(P, .04, 2, 4)) * .8, 0, 1) * P_(.42, .60, t.ruido(P, .16, 3, 3)); w = P_(.45, .65, w) * gasto * 2
    T.poe((t.mist(c, t.lin('#cbb892') * (.7 + .4 * n[..., None]), np.clip(w, 0, .8)), rug + .12 * (n - .5), 0.0, (b - .5) * F32(.0002)), P_(.35, .65, T['pt'])); return T


def fecha(T, ouro=None, rug=.29, sujo=.60, quina=.28, menos=1.0): T.suja('#22150d', sujo, .10, menos); T.gasta(quina, 1.35); ou = P_(.45, .55, T['ou']) if ouro is None else ouro; T.poe(t.ouro(T, rug=rug, falha=.025, folha=.05), ou); return T


# ------------------------------ shapes ------------------------------
def pele_de(S, nu, nv, mu, mv, Lu, Lv, rel=None, vira=False, ang=75, folga=0.0):
    """A sheet S(u, v) → points, its relief along its own way out. mu, mv: how many steps the light one has (or its very steps). → (high, light)."""
    def um(us, vs, r_):
        U, V = np.meshgrid(us, vs, indexing='ij'); Q = S(U, V); du, dv = np.gradient(Q, axis=0), np.gradient(Q, axis=1); N = f.nrm(np.cross(du, dv)) * (-1 if vira else 1); A = None
        if r_ is not None: h = r_(U * Lu, V * Lv); h, A = h if isinstance(h, tuple) else (h, None); Q = Q + N * np.broadcast_to(h, U.shape)[..., None]
        else: Q = Q + N * folga
        return f.Malha((g := f.grade(Q, vira=vira, uv=np.stack([U * Lu, V * Lv], -1), A=None if A is None else {k: np.broadcast_to(a, U.shape).ravel() for k, a in A.items()})).V, g.F, g.A, g.uv)
    q = lambda k: np.linspace(0, 1, k + 1) if np.ndim(k) == 0 else np.asarray(k, float); al = um(np.linspace(0, 1, nu), np.linspace(0, 1, nv), rel); lv = um(q(mu), q(mv), None); return al, f.fecha_normais(f.Malha(lv.V, lv.tri(), uv=lv.uv), ang)


def tabua(O, modelo, nome, w, h, d, vezes=None, rel=None, r=.003, biz=.0, eixo=(1, 0, 0), faces='xXyYzZ', passo_=None, max_n=900, **k):
    """A board, its middle at the origin, its edges eased; rel(face, a, b) → metres, or (metres, masks)."""
    return O.add(modelo, nome, f.caixa_alta(w, h, d, r, passo_ or FINO * 1.25, rel, max_n), f.caixa(w, h, d, biz, faces=faces), vezes, eixo=eixo, **{**dict(gaiola=.008), **k})


def tubo(O, modelo, nome, C, r, lado=10, n=8, rel=None, vezes=None, eixo=None, cor=None, k=160, up=None, **q):
    """A rod along C (r: a number or one a point); rel(u, v) → metres (or with masks)."""
    C = np.asarray(C, float); C = f.suave(C, k) if len(C) > 2 else f.reparte(C, k); e = np.interp(np.linspace(0, 1, k), np.linspace(0, 1, np.size(r)), np.ravel(r)); al = f.varre(f.redonda(48, 1), C, escala=e, up=up); U = np.concatenate([np.repeat(np.linspace(0, 1, k), 48), [0, 1]]); V = np.concatenate([np.tile(np.arange(48) / 48, k), [0, 0]]); L = np.linalg.norm(np.diff(C, axis=0), axis=1).sum()
    if al.normais()[48 * (k // 2)] @ (al.V[48 * (k // 2)] - C[k // 2]) < 0: al.F = al.tri()[:, ::-1]
    if rel is not None: h = rel(U * L, V); h, a = h if isinstance(h, tuple) else (h, {}); al = al.desloca(h); al.A.update({x: np.broadcast_to(np.asarray(y, F32), (len(al.V),)).copy() for x, y in a.items()})
    if cor is not None: al.marca(**{x: y for x, y in tom(np.tile(t.lin(cor), (len(al.V), 1))).items()})
    i = np.round(np.linspace(0, k - 1, n + 1)).astype(int); s_ = np.concatenate([f.redonda(lado, 1), [[1, 0]]]); Ci = C[i]; T_, N, B = (x[i] for x in f.quadros(C, up, False)); Q = Ci[:, None] + (N[:, None] * s_[None, :, :1] + B[:, None] * s_[None, :, 1:]) * (e[i][:, None, None] + .0008); R0 = e.max(); d = i / (k - 1) * L; Ug, Vg = np.meshgrid(d, np.arange(lado + 1) / lado * TAU * R0, indexing='ij'); lv = f.grade(Q, uv=np.stack([Ug, Vg], -1), vira=True); caps = []
    for j, sg in ((0, -1), (-1, 1)):
        c_ = f.Malha(np.concatenate([Q[j, :-1], Ci[[j]]]), [[a, (a + 1) % lado, lado] for a in range(lado)], uv=np.concatenate([s_[:-1] * e[i][j], [[0, 0]]]) + [L + 2 * R0 + (3 * R0 if j else 0), R0])
        if c_.normais()[-1] @ T_[j] * sg < 0: c_.F = c_.F[:, ::-1]
        caps.append(c_)
    m0 = (lado + 1) * (n // 2)
    if lv.normais()[m0] @ (lv.V[m0] - Ci[n // 2]) < 0: lv.F = lv.F[:, ::-1]
    lv = f.junta(lv, *caps)
    return O.add(modelo, nome, al, f.fecha_normais(lv, 60), vezes, eixo=eixo, **{**dict(gaiola=.006), **q})


def curva(*trechos, h=.001):
    """A pot's profile as the hand draws it: stretches ([(r, y), …], how many steps the light one has), a corner only between them → (dense, corners)."""
    P, C = [], []
    for pts, k in trechos:
        pts = np.asarray(pts, float); L = np.linalg.norm(np.diff(pts, axis=0), axis=1).sum(); n = max(3, int(L / h)) * 4; d = f.suave(pts, n) if len(pts) > 2 else f.reparte(pts, n); i = np.round(np.linspace(0, n - 1, k + 1)).astype(int); d_ = d[::4]; d_ = np.concatenate([d_, d[-1:]]) if np.linalg.norm(d_[-1] - d[-1]) > 1e-6 else d_; j = 1 if P else 0; P.append(d_[j:]); C.append(d[i][j:])
    return np.concatenate(P), np.concatenate(C)


# ------------------------------ what is woven ------------------------------
def trama(a, b, p=.010, des=None, cores=(VERM,), seed=0, base='#cfae6c', fibra=1.0):
    """Split reed two over and two under, square to the edges: (height, colour). des(i, j) → −1 the bare reed, or the number of a dyed one: the
    weaver's drawing goes strand by strand, so its slants are stairs."""
    i, j = np.floor(a / p), np.floor(b / p); fa, fb = a / p - i - .5, b / p - j - .5; q = np.mod(i + j, 4); cima = q < 2; s = np.where(cima, (q + fb + .5) / 2, (q - 2 + fa + .5) / 2); x = np.where(cima, fa, fb); arc = np.sin(PI * np.clip(s, 0, 1)) ** .6; red = np.sqrt(np.clip(1 - (2.08 * x) ** 2, 0, 1)); h = p * (.12 + .30 * arc) * red; fi = .5 + .5 * np.sin(x * 34 + 2 * np.sin(np.where(cima, b, a) * 160)); h = h - .00022 * fi * fibra
    n = np.where(cima, i * 7 + 3, j * 13 + 5) + seed; k = np.mod(np.sin(n * 12.9898) * 43758.5453, 1); c = t.lin(base) * (.74 + .46 * k[..., None]) * np.stack([np.ones_like(k), 1 - .05 * k, 1 - .16 * k], -1)
    if des is not None:
        d = des(i, j).astype(int)
        for q_, co in enumerate(cores): c = np.where((d == q_)[..., None], t.lin(co) * (.84 + .30 * k[..., None]), c)
    return h, c * (.52 + .48 * (red * (.45 + .55 * arc))[..., None]) * (.90 + .12 * fi[..., None])


def escada(i, j, n=12):
    """The weaver's stepped diamond: how far a strand is from its middle, by stairs two strands wide."""
    return np.abs(np.mod(np.floor(i / 2) + n // 2, n) - n // 2) + np.abs(np.mod(np.floor(j / 2) + n // 2, n) - n // 2)


def feixe(cada=.12, fios=(VERM, VERM, TURQ), r=.02, k=15, base='#c9a463'):
    """A bundle of reeds bound by dyed cord, for tubo's rel."""
    def rel(U, a):
        L = U.max(); nf = max(2, round(L / cada)); q = np.abs(np.mod(U / L * nf, 1) - .5) * L / nf; am = q < .0115; g = np.sqrt(np.clip(1 - (2 * np.mod(a * k + .10 * np.sin(U * 9), 1) - 1) ** 2, 0, 1)); h = np.where(am, .0030 + .0018 * np.abs(np.sin(U / .0060 * PI + a * PI)), .0030 * g - .0042 * np.exp(-((q - .0115) / .010) ** 2)); i = np.floor(np.mod(a * k + .10 * np.sin(U * 9), k)); t_ = np.mod(np.sin(i * 78.2 + 1.3) * 4375.85, 1); c = t.lin(base) * (.66 + .55 * t_[:, None]) * (.62 + .38 * g[:, None]); w = np.floor(np.mod(U / L * nf, nf)).astype(int) % len(fios); return h, tom(np.where(am[:, None], np.stack([t.lin(x) for x in fios])[w] * (.7 + .3 * np.abs(np.sin(U / .0060 * PI + a * PI)))[:, None], c))
    return rel


# ------------------------------ the golden screen ------------------------------
BW, BH = 1.56, 1.56     # (the drawing: the four leaves side by side)


def galho(L, pts, w0, w1, ramos=(), n=5, seed=1, cor='#7b4425'):
    """A bough: its bark in a slow taper, leaves by turns on either side."""
    g = np.random.default_rng(seed); Q = ab(pts, 14); d = np.gradient(Q, axis=0)
    for k in range(n): u = (k + .8) / (n + .6); i = int(u * (len(Q) - 1)); a = math.atan2(d[i, 1], d[i, 0]); s = 1 if k % 2 else -1; D.folha(L, Q[i], a + s * g.uniform(.75, 1.05), g.uniform(.095, .125), g.uniform(.038, .046), (PLUMA, PLUMA2, '#2c7d5c')[k % 3], .006, -s * .55, .0022, '#a7d08a')
    f_ = mo.fita(Q, lambda u: w0 + (w1 - w0) * u ** .8, (1, 1)); L.forma(f_, cor, .009, .005, .016, linha=(.0024, TINTA))
    with L.dentro(f_): [L.linha(Q + np.stack([-d[:, 1], d[:, 0]], 1) / np.hypot(*d.T)[:, None] * w0 * k, w0 * .10, c, .4, alfa=.8) for k, c in ((-.22, '#4c2814'), (.18, '#a8683a'))]


def flor_grande(L, x, y, r, g=0.0, cor=VERM2, dentro=REB, n=8, z=.012):
    """The tree's flower, open: eight petals cleft at the tip, a second ring within, its eye beaded."""
    G = L.em(x, y, r, g); pe = lambda R_, w: cv([(R_ * .20, .05), (R_ * .62, w), (R_ * .96, w * .80), (R_ * .88, 0), (R_ * .96, -w * .80), (R_ * .62, -w), (R_ * .20, -.05)], 6)
    for k in (0, 1):
        for i in range(k, n, 2): a = TAU * i / n; G.forma(mo.poe(pe(1.0, .36), 0, 0, a), cor, z + .0015 * k, .004, .010, linha=(.032, TINTA)); G.linha(mo.poe([(.36, 0), (.80, 0)], 0, 0, a), [.05, .02], mix(cor, TINTA, .45), .5); [G.linha(mo.poe([(.42, s * .05), (.78, s * .20)], 0, 0, a), [.035, .015], mix(cor, CREME, .45)) for s in (-1, 1)]
    for i in range(n): G.forma(mo.poe(pe(.58, .20), 0, 0, TAU * (i + .5) / n), dentro, z + .004, .003, .006, linha=(.026, TINTA))
    G.forma(bola(0, 0, .26), OCRE, z + .006, .005, .008, linha=(.04, TINTA)); [G.forma(bola(.17 * math.cos(a), .17 * math.sin(a), .045, n=12), VERM, z + .009, .002, .002) for a in np.arange(8) * TAU / 8]; G.forma(bola(0, 0, .075, n=16), CREME, z + .010, .002, .003, linha=(.03, TINTA))


def botao(L, x, y, r, g, cor=VERM2): G = L.em(x, y, r, g); G.forma(cv([(0, -.1), (-.34, .25), (-.26, .72), (0, 1.0), (.26, .72), (.34, .25)], 6), cor, .012, .005, .012, linha=(.06, TINTA)); [G.linha(ab([(s * .02, .25), (s * .12, .6), (0, .95)]), .05, mix(cor, CREME, .4)) for s in (-1, 1)]; [G.forma(cv([(0, -.15), (s * .36, .10), (s * .30, .48), (s * .06, .22)], 5), PLUMA2, .014, .003, .006, linha=(.05, TINTA)) for s in (-1, 1)]


def beija(L, x, y, k, s=1, g=0.0, cor=TURQ, gar=VERM2): """The hummingbird, its bill's tip at (x, y); s 1: it looks to the right."""; c, n = math.cos(g), math.sin(g); D.colibri(L.em(x - s * (.60 * c - .19 * n) * k, y - (.60 * n * 1 + .19 * c) * k, k, s * g, s < 0), .011, cor, gar)


def martelo(F, passo=.021, fundo=.00042, seed=9):
    """The blows of the hammer on what is gold of a sheet."""
    from scipy.spatial import cKDTree
    g = np.random.default_rng(seed); w, h = F.nx / F.px, F.ny / F.py; n = int(w * h / passo ** 2 * 1.3); q = 2; y, x = np.mgrid[0:F.ny:q, 0:F.nx:q].astype(F32); d = cKDTree(np.stack([g.uniform(0, w, n), g.uniform(0, h, n)], 1)).query(np.stack([x.ravel() / F.px, y.ravel() / F.py], 1))[0].reshape(x.shape); z = nd.zoom((d / (passo * .7)) ** 2, q, order=1)[:F.ny, :F.nx]
    F.z += np.where(F.m > .5, fundo * np.clip(z, 0, 1), 0).astype(F32)


def cena():
    """The tree in flower over the water, one picture across the four leaves: the boughs open like arms from a low hill, so that the lord's seat has
    the foot of it behind and the flowers stand over his head and at his sides."""
    W = 1280 if TAM >= 1024 else 640; T = Tela(BW, BH, W, W, FOLHA_OURO, 2, False, False, 7, .33); T.pena = .25; T.ouro(ret(-.1, -.1, BW + .1, BH + .1), 0, 0, .01, tom=0); l = (.0024, TINTA); ln = .0024
    # (the ground is the leaf itself: beaten gold, that takes the room's light) clouds of gold wire laid on it
    for x, y, r, sg in ((.17, 1.27, .050, 1), (.565, .60, .046, -1), (1.41, 1.29, .040, -1), (.135, .60, .048, 1), (1.42, .735, .050, 1), (.92, .655, .040, 1), (.875, 1.42, .036, -1), (.605, .87, .036, 1), (1.09, .60, .036, -1)):
        E = mo.espiral(x, y, r, r * .18, PI * (.5 - .5 * sg), sg * 1.35, 60); T.ouro(mo.fita(E, .0062), .004, .003, .006); C_ = ab([(x - sg * r, y), (x - sg * r * 1.5, y - r * .9), (x - sg * r * 2.6, y - r * 1.0)], 14); T.ouro(mo.fita(C_, [.0062, .0062, .003]), .004, .003, .006); T.ouro(bola(x - sg * r * 2.9, y - r * .96, .005, n=12), .004, .003, .004)
    # the water, its three waves, shells and rings in it
    for k, (y, c) in enumerate(((.205, '#2f7f86'), (.150, TURQ), (.092, '#246f7c'))):
        n = 13; xs = np.linspace(-.06, BW + .06, n * 10 + 1); on = lambda q: y + .016 * np.sin(q / BW * TAU * 6.5 + k * 2.1); T.forma([(-.1, -.1), *[(q, on(q)) for q in xs], (BW + .1, -.1)], c, .003 + .0025 * k, .004, .014, linha=(ln * 1.2, TINTA)); [T.linha([(q, on(q) - d) for q in xs], w, co, .3) for d, w, co in ((.013, .0055, CREME), (.026, .0028, TURQ2))]
    for x, y, r in ((.10, .045, .022), (.40, .040, .020), (.69, .045, .022), (1.17, .042, .021), (1.47, .045, .022)): D.joia(T, x, y, r, .012, (TURQ2, CREME, VERM), w=ln)
    D.peixe(T.em(.555, .118, .17), OCRE, VERM, .022, 1); D.peixe(T.em(1.33, .108, .15, .08, True), '#e3d3ac', VERM2, .024); D.peixe(T.em(.94, .062, .12, 0, True), OCRE2, VERM2, .024, 1)
    # the hill it grows from, banded, and its spring
    M = cv([(.34, .16), (.37, .245), (.46, .275), (.52, .345), (.60, .365), (.69, .33), (.74, .27), (.83, .24), (.85, .16)], 8); T.forma(M, '#2f6e52', .010, .008, .03, linha=l)
    with T.dentro(M): [T.linha(ab([(.32, .185 + d), (.46, .235 + d), (.60, .295 + d), (.73, .235 + d), (.87, .185 + d)]), w, c, .4) for d, w, c in ((-.045, .016, OCRE), (-.020, .008, VERM), (.030, .006, '#a7d08a'))]
    # the tree: a trunk that sways as it rises, its boughs one after another, never two alike
    for q, a, b, n, s in (([(.595, .55), (.53, .62), (.43, .665), (.325, .77), (.26, .92), (.17, 1.03)], .034, .011, 7, 3), ([(.33, .765), (.235, .745), (.15, .79), (.105, .87)], .017, .008, 4, 4), ([(.47, .650), (.50, .76), (.475, .87), (.50, .965)], .017, .008, 4, 6),
        ([(.640, .72), (.78, .70), (.95, .735), (1.08, .81), (1.21, .90), (1.29, 1.02), (1.41, 1.11)], .034, .011, 9, 7), ([(1.20, .89), (1.32, .845), (1.43, .87), (1.475, .94)], .017, .008, 4, 8), ([(.88, .72), (.925, .83), (.895, .955)], .016, .008, 3, 10),
        ([(.735, .96), (.62, 1.01), (.50, 1.07), (.40, 1.16), (.29, 1.20)], .026, .010, 6, 5), ([(.52, 1.06), (.40, 1.05), (.305, 1.065)], .015, .008, 3, 12), ([(.80, 1.09), (.92, 1.105), (1.04, 1.15), (1.14, 1.20), (1.26, 1.215)], .024, .010, 6, 9), ([(.98, 1.125), (1.02, 1.21), (1.005, 1.315)], .016, .008, 4, 13)): galho(T, q, a, b, n=n, seed=s)
    galho(T, [(.605, .30), (.61, .42), (.585, .53), (.625, .68), (.70, .82), (.745, .95), (.81, 1.09), (.80, 1.20), (.70, 1.31)], .072, .013, n=0, seed=11); galho(T, [(.81, 1.10), (.80, 1.20), (.705, 1.30)], .020, .012, n=3, seed=14); galho(T, [(.805, 1.17), (.85, 1.27), (.90, 1.33)], .015, .008, n=3, seed=15)
    for x, y, r, a, c, d in ((.155, 1.06, .074, .1, VERM2, REB), (.10, .895, .050, .4, REB, OCRE), (.505, .985, .060, .2, REB, OCRE), (.265, 1.215, .070, .1, VERM, OCRE2), (.655, 1.335, .084, .3, REB, OCRE), (1.275, 1.225, .064, .1, VERM2, REB), (1.425, 1.115, .076, .2, VERM, OCRE2), (1.475, .955, .048, .0, REB, OCRE), (.895, .975, .058, .2, VERM2, REB), (1.01, 1.345, .062, .1, REB, OCRE), (.62, 1.09, .044, .1, VERM2, REB), (.95, 1.17, .040, .3, VERM, OCRE2)): flor_grande(T, x, y, r, a, c, d)
    for x, y, r, a in ((.33, .92, .044, -.4), (1.33, .925, .044, -.5), (.555, .79, .040, -.7), (.17, .72, .040, .8), (1.03, .86, .040, .3), (.905, 1.345, .042, -.5), (1.11, 1.255, .040, .1)): botao(T, x, y, r, a)
    # who lives in it
    beija(T, .610, 1.265, .255, 1, .55); beija(T, .955, .925, .235, -1, .30, PLUMA2, '#d9812a'); beija(T, .200, .965, .235, -1, .25, '#3a7fa6', VERM2); beija(T, 1.375, 1.055, .215, 1, .45, TURQ, VERM2); D.borboleta(T.em(1.33, .66, .13, .25), OCRE, VERM, TURQ, .024); D.borboleta(T.em(.95, .52, .11, -.4), REB, VERM2, OCRE, .026)
    G = T.em(.245, .150, .46); G.z0 = .012; D.garca(G, .007); D.juncos(T.em(1.36, .17, .50), 7, 4, .008); D.juncos(T.em(.075, .17, .42), 4, 2, .008); D.tagete(T.em(1.03, .20, .42), 4, .011); D.tagete(T.em(1.245, .19, .30), 3, .012); D.sapo(T.em(.745, .285, .085), .032)
    F = T.folha(vario=.10, mao=.0002, corte=.0016)
    # every paint laid as feather is: small ones over one another in rows, each paler at its tip, with its shaft
    F.z = .0056 * (1 - np.exp(-F.z / .0075)); y, x = np.mgrid[0:F.ny, 0:F.nx].astype(F32); x, y = x / F.px, F.h - y / F.py; a, b = .0135, .0105; j = np.floor(y / b); fx = np.mod(x / a + .5 * np.mod(j, 2), 1) - .5; fy = np.mod(y / b, 1); arco = np.mod(fy + 1.5 * fx ** 2, 1); pig = F.m < .5; k = np.clip(1.12 - .80 * arco ** 1.6, .3, 1.15) * (1 - .22 * (np.abs(fx) < .045)); claro = F.c.mean(-1) > .012; g_ = np.random.default_rng(3).uniform(.90, 1.08, (int(F.h / b) + 3, int(BW / a) + 3)).astype(F32); F.c *= np.where(pig & claro, (.66 + .42 * k) * g_[np.clip(j, 0, None).astype(int), np.clip(np.floor(x / a + .5 * np.mod(j, 2)), 0, None).astype(int)], 1)[..., None]; F.z += np.where(pig, .00045 * k, 0); F.r = np.where(pig, F.r * .80, F.r)
    # the leaf keeps the hammer: shallow round blows, one beside another, none in line
    martelo(F); return F


ALT = (1.385, 1.505, 1.505, 1.385); LF, ES, MO = .388, .030, .034     # (each leaf's rail top; a leaf's breadth, its frame's thickness, a stile's breadth)


def _biombo(tam, mod='biombo-festa', F=None, ALT=ALT, base=.03, soma=None):
    """The four leaves: their picture (F, the scene when none is told), the height of their rails, how much of the drawing's foot the rail covers.
    soma: what else is made in the same oven (js/nobre-asteca-corte-4: the low screen, the garlands)."""
    O = Obra(); F = F or cena(); np.savez(A.em('cena.npz'), c=F.c.astype(np.float16), r=F.r.astype(np.float16), m=F.m.astype(np.float16), z=F.z.astype(F32), d=np.array([F.px, F.py, F.h])); zf = lambda x, y: lida(F, x, y)[3]; an = .125; M = [T4((i - 1.5) * LF * .994, 0, 0, an * (1 if i % 2 else -1)) for i in range(4)]; duas = lambda i, q=I4: [M[i] @ q, M[i] @ EZ @ q]
    for i in range(4):
        w, h = LF - 2 * MO + .012, ALT[i] - .105; x0, y0 = (i + .5) * BW / 4, .075; q = f.placa(w, h, int(w / FINO), int(h / FINO), lambda x, y: zf(x + x0, y + h / 2 + y0 - base)); lv = f.placa(w, h, 2, 2); O.add(mod, 'folha%d' % i, f.Malha(q.V, q.tri()).t(0, y0 + h / 2, .002), f.Malha(lv.V, lv.tri(), uv=lv.uv).t(0, y0 + h / 2, .002), duas(i), gaiola=.022, sombra_de='q%d' % i)
    def liso(face, a, b, m=None):   # (the stile: gilded, a red channel down its middle, little discs let in)
        C = Cores(a.shape).poe(OURO, 1.0, 1); z = 0 * a
        if face in 'zZ':
            s = b if m == 'v' else a; d = np.hypot(a if m == 'v' else b, np.mod(s, .115) - .0575); e = np.abs((a if m == 'v' else b)); bo = np.exp(-((e - .0125) / .0022) ** 4); di = P_(.0088, .0078, d); an_ = P_(.0050, .0042, np.abs(d - .0105) * 4); ca = P_(.0098, .0090, e); z = -.0014 * ca + .0030 * np.sqrt(np.clip(1 - (d / .0088) ** 2, 0, 1)); C.poe(VERM, ca); C.poe(OURO, di, 1); C.poe(TURQ, P_(.0040, .0034, d))
        return z, C.m()
    for k, (h, i) in enumerate(((ALT[0], (0, 3)), (ALT[1], (1, 2)))): tabua(O, mod, 'montante%d' % k, MO, h - .035, ES, [M[j] @ T4(s * (LF / 2 - MO / 2), (h + .035) / 2, 0) for j in i for s in (-1, 1)], lambda q, a, b: liso(q, a, b, 'v'), biz=.0035, eixo=(0, 1, 0), faces='xXYzZ')
    for k, (yy, hh) in enumerate(((0, .075),)): pass
    def grega(face, a, b):  # (the foot rail: the stair and its hook, gilt on turquoise)
        C = Cores(a.shape, VERM); z = 0 * a
        if face in 'zZ': u = np.mod(a / .064 + .5, 1); v = (b + .024) / .048; e = lambda x0, x1, y0, y1: (u > x0) & (u < x1) & (v > y0) & (v < y1); k = e(.04, .17, 0, .95) | e(.17, .29, 0, .70) | e(.29, .41, 0, .45) | e(.41, .93, 0, .19) | e(.81, .93, 0, .95) | e(.56, .93, .76, .95) | e(.56, .68, .42, .95) ; c_ = P_(.028, .026, np.abs(b)); C.poe('#1f6f70', c_); C.poe(OURO, k * c_, 1); z = -.0022 * c_ + .0040 * k * c_
        return z, C.m()
    tabua(O, mod, 'pe', LF - 2 * MO + .004, .066, ES - .003, [M[i] @ T4(0, .069, 0) for i in range(4)], grega, faces='yYzZ', biz=.0035); tabua(O, mod, 'alto', LF - 2 * MO + .004, .036, ES - .003, [M[i] @ T4(0, ALT[i] - .018, 0) for i in range(4)], lambda q, a, b: liso(q, a, b, 'h'), faces='yYzZ', biz=.0035)
    def crista(face, a, b): C = Cores(a.shape).poe(OURO, 1.0, 1); d = np.hypot(np.mod(a + .023, .046) - .023, b); C.poe(VERM, P_(.0100, .0092, np.abs(b)) * (face in 'zZ')); C.poe(OURO, P_(.0105, .0095, d) * (face in 'zZ'), 1); C.poe(TURQ, P_(.0052, .0044, d) * (face in 'zZ')); return .0022 * np.sqrt(np.clip(1 - (d / .0105) ** 2, 0, 1)) * (face in 'zZ'), C.m()
    # the crest goes up by stairs toward the middle of the screen; a small open flower of gold on its last step
    [tabua(O, mod, 'degrau%d' % k, w, .031, ES - .004, [M[i] @ T4((-1 if i in (0,) else 1 if i == 3 else (.5 if i == 1 else -.5)) * -x, ALT[i] + .0145 + k * .030, 0) for i in range(4)], crista, faces='xXYzZ', biz=.003) for k, (w, x) in enumerate(((.274, .030), (.182, .076)))]
    # the pegs of the stiles' heads, turned; the cords that hinge the leaves; the feet
    P, C = f.perfil(('p', .0125, 0), ('p', .0125, .006), ('c', .0075, .013), ('r', .0135, .024, .3, 2), ('r', .0010, .042, .45, 5), h=.0006); O.add(mod, 'botao', f.torno(P, 72, lambda u_, v, a, y: (.0010 * np.abs(np.sin(a * 5)) * (y > .014), tom(np.broadcast_to(t.lin(OURO), (*a.shape, 3)), 0, 1.0))), f.torno_leve(C, 10), [M[i] @ T4(s * (LF / 2 - MO / 2), ALT[i], 0) for i in range(4) for s in (-1, 1)], gaiola=.004, peso=1.2)
    juntas = [(M[i] @ np.array([LF / 2, 0, 0, 1]))[:3] for i in range(3)]; P, C = f.perfil(('p', .0135, 0), ('r', .0135, .042, .16, 2), h=.0008); O.add(mod, 'corda', f.torno(P, 72, lambda u_, v, a, y: (.0016 * np.abs(np.sin(y / .0060 * PI + a * .5)), tom(np.broadcast_to(t.lin('#c7a363'), (*a.shape, 3)) * (.55 + .45 * np.abs(np.sin(y / .0060 * PI + a * .5)))[..., None]))), f.torno_leve(C, 8), [mat(t=(j[0], y, j[2])) @ np.diag([.75, 1, 1.18, 1]) for j in juntas for y in (.24, .70, 1.18) if y < ALT[0] - .06], gaiola=.004)
    def pe(face, a, b): C = Cores(a.shape, '#5b2a1c'); return 0 * a, C.m()
    tabua(O, mod, 'sapata', MO + .012, .036, .052, [M[i] @ T4(s * (LF / 2 - MO / 2 - .004), .018, 0) for i in range(4) for s in (-1, 1)], pe, faces='xXYzZ', biz=.004, peso=.6)
    if soma: soma(O)
    return O.grava(tam)


@feito
def festa_biombo(tam=TAM):
    from types import SimpleNamespace as N_; O, m, d = assado('festa_biombo', lambda: _biombo(tam)); T = t.Tela(m, d); q = np.load(A.em('cena.npz')); F = N_(c=q['c'].astype(F32), r=q['r'].astype(F32), m=q['m'].astype(F32), z=q['z'], px=q['d'][0], py=q['d'][1], h=q['d'][2], ny=q['c'].shape[0], nx=q['c'].shape[1]); acaba(O, T, m, .42); me = np.zeros(T.ids.shape, F32)
    for i in range(4):
        c, r, m_, z = lida(F, T.P[..., 0] + (i + .5) * BW / 4, T.P[..., 1] - .03); on = T.id(i + 1); T.poe((c, r, 0.0, 0.0), on); me = np.maximum(me, m_ * on)
    pl = T.id(1, 2, 3, 4); fecha(T, np.clip(me + P_(.45, .55, T['ou']) * (1 - pl), 0, 1), .31, .22, .12); mo_ = O.modelos(); guarda('festa_biombo', dict(festa_biombo=dict(t=T.fim())), {'biombo-festa': dict(lods=f.lods(mo_['biombo-festa']))})


# ------------------------------ the seat of reed, the hide, the mats ------------------------------
YS, FZ, LA = .300, .265, .295   # (the seat's top, its front, half the breadth of the back at its foot)
TOPO = lambda x: .953 - .060 * (np.abs(x) / LA) ** 2.2
def fundo_z(x, y): k = np.clip((y - .20) / .80, 0, 1.1); return -.165 - .085 * k ** 1.3 - .025 * P_(.80, 1.0, k) + .050 * (np.abs(x) / LA) ** 2      # (the back's middle surface: it leans, hugs a little and rolls away at its head)


def _costas(lado, desenho, seed):
    """One face of the seat's back, front (1) or behind (−1)."""
    def S(u, v): x = (u * 2 - 1) * (LA - .018 * v) * lado; y = .13 + v * (TOPO(x) - .13); return np.stack([x, y, fundo_z(x, y) + lado * .014], -1)
    def rel(a, b): h, c = trama(a, b, .0098, desenho, (VERM, TURQ, '#2a1c16'), seed); return h - .003, tom(c)
    return pele_de(S, int(.59 / FINO), int(.84 / FINO), 8, [0, .16, .32, .48, .62, .74, .86, 1], .59, .84, rel, vira=False, folga=-.0005)


def _pele(ns, nx, det):
    """The jaguar's hide: from behind the back's head down over it, across the seat, over its edge; its outline that of a beast laid open — the hind
    legs at the head, the flanks, the forelegs hanging before."""
    z = lambda y, d=.030: float(fundo_z(np.float64(0), np.float64(y))) + d
    L = f.suave([(.70, z(.70, -.034)), (.86, z(.86, -.036)), (.950, z(.950, -.036)), (.977, z(.965, -.026)), (.991, z(.965, .0)), (.977, z(.965, .027)), (.950, z(.950, .036)), (.80, z(.80, .024)), (.55, z(.55, .024)), (.38, z(.38, .030)), (.327, -.090), (.318, .02), (.319, .16), (.316, .245), (.290, .294), (.22, .306), (.12, .304)], 500); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]); LT = d[-1]
    U, X = np.meshgrid(np.linspace(0, 1, ns), np.linspace(-1, 1, nx) if det else np.array([-1, -.93, -.62, -.32, 0, .32, .62, .93, 1]), indexing='ij'); s_ = U * LT; c = np.stack([0 * U, np.interp(s_, d, L[:, 0]), np.interp(s_, d, L[:, 1])], -1); T_ = f.nrm(np.stack([0 * d, np.gradient(L[:, 0]), np.gradient(L[:, 1])], 1)); tt = np.stack([np.interp(s_, d, T_[:, k]) for k in range(3)], -1); N = np.stack([0 * U, -tt[..., 2], tt[..., 1]], -1); N = f.nrm(N); N *= np.sign(N[ns // 2, 0, 1])
    w = np.interp(U, [0, .05, .12, .20, .28, .36, .46, .56, .64, .72, .80, .86, .92, .97, 1], [.05, .085, .10, .20, .235, .19, .165, .185, .215, .245, .262, .235, .225, .19, .13]); w = w * (1 + .030 * np.sin(s_ * 37 + 1.7 * np.sign(X)) + .016 * np.sin(s_ * 83 + X)); V = X * w; per = P_(.84, .93, U)     # (before the seat it parts in two: the forelegs)
    onda = .0045 + .0040 * np.abs(np.sin(V * 16 + s_ * 7)) * np.abs(X) ** 1.5 + .0035 * np.sin(s_ * 24 + 1) * (1 - X ** 2); h = onda * np.sqrt(np.clip(1.0005 - np.abs(X) ** 12, 0, 1)); fim = np.minimum(P_(0, .012, U), P_(1, .988, U)); h = h * fim - .006 * (1 - fim); bz = fundo_z(np.abs(V), c[..., 1]) - fundo_z(0 * V, c[..., 1]); cima = P_(.33, .40, c[..., 1]); return c, N, V, X, U, s_, h, bz * cima, LT


def _pele_peca():
    c, N, V, X, U, s_, h, bz, LT = _pele(int(1.45 / FINO / 1.1), 340 if TAM >= 1024 else 170, True); g = np.random.default_rng(6); R = np.zeros(U.shape); mel = np.zeros(U.shape)
    # the coat: rows of broken rings along the spine, smaller to the edges and the legs; bars on the legs, plain drops between
    for j in range(-5, 6):
        for i in range(24):
            su, sv = (i + .5 * (j % 2) + g.uniform(-.16, .16)) * .066, (j + g.uniform(-.13, .13)) * .048; k = s_ - su; q0 = (np.abs(k) < .06) & (np.abs(V - sv) < .05)
            if not q0.any(): continue
            r = (.0275 - .0016 * abs(j)) * g.uniform(.85, 1.12); x, y = k / 1.16, V - sv; q = np.hypot(x, y); an = np.arctan2(y, x) + g.uniform(0, TAU); n = g.integers(3, 5); b = 1 + .10 * np.sin(an * 3 + j) + .06 * np.sin(an * 5 + i); anel = np.exp(-(((q / b - r * .76) / (r * (.24 + .06 * np.sin(an * n)))) ** 4)) * P_(-.86, -.66, np.cos(an * n)); R = np.maximum(R, np.where(q0, anel, 0)); mel = np.maximum(mel, np.where(q0, P_(r * .74, r * .60, q / b), 0))
            if g.uniform() < .45: R = np.maximum(R, np.where(q0, P_(r * .20, r * .13, np.hypot(x - g.uniform(-.3, .3) * r, y)), 0))
            du, dv = su + .033, sv + g.uniform(-.01, .012); e = np.hypot((s_ - du) / 1.5, V - dv); R = np.maximum(R, P_(.0062, .0045, e))
    P = np.stack([s_ * .13, V, 0 * V], -1); pelo = t.ruido(P, .0030, 3, 2) - .5; tufo = t.ruido(P, .012, 5, 2) - .5; b = np.abs(X); col = t.lin('#c48a42') * (1 + pelo[..., None] * .34) * (1 + tufo[..., None] * .22); col = t.mist(col, t.lin('#a9662a'), mel * .75); col = t.mist(col, t.lin('#8f5424'), np.exp(-(V / .020) ** 2) * .45); bar = P_(.80, 1.02, b + .20 * tufo + .10 * np.sin(s_ * 41 + 2 * np.sign(V))); col = t.mist(col, t.lin('#e9d8b4'), bar * .9); col = t.mist(col, t.lin('#17100d') * (1 + pelo[..., None] * .5), np.clip(R, 0, 1) * (1 - .25 * bar)); hh = h + (pelo * .0016 + tufo * .0014) * np.sqrt(np.clip(1 - b ** 10, 0, 1)); Q = c + np.stack([V, 0 * V, bz], -1) + N * hh[..., None]; al = f.grade(Q, A={k: np.asarray(v).ravel() for k, v in tom(np.clip(col, 0, 1)).items()})
    c, N, V, X, U, s_, h, bz, LT = _pele(37, 9, False); Q = c + np.stack([V, 0 * V, bz], -1) + N * (h + .0006)[..., None]; lv = f.grade(Q, uv=np.stack([V, s_], -1)); k = 9 * 27 + 4
    for m, i in ((al, len(al.V) * 3 // 4), (lv, k)):
        if m.normais()[i][1] + m.normais()[i][2] < 0: m.F = m.F[:, ::-1]
    return al, f.fecha_normais(f.Malha(lv.V, lv.tri(), uv=lv.uv), 85)


def coxim(w, d, h, rel, n=(10, 10), funda=.008, quina=5.0):
    """A low woven cushion, round at its edge, pressed where one sits; its under side is never seen. → (high, light)."""
    def S(u, v): a, b = np.sin((u * 2 - 1) * PI / 2), np.sin((v * 2 - 1) * PI / 2); y = ((1 - np.abs(a) ** quina) * (1 - np.abs(b) ** quina)).clip(0) ** .5 * h; x = a * w / 2 * (1 - .035 * (1 - b * b)); z = -b * d / 2 * (1 - .035 * (1 - a * a)); y = y - funda * np.exp(-((x / (w * .28)) ** 2 + (z / (d * .28)) ** 2) ** 1.3) * P_(0, h * .8, y); return np.stack([x, y, z], -1)
    return pele_de(S, int(w / FINO), int(d / FINO), *n, w, d, rel)


def esteira_q(w, d, borda, meio, cores, seed=0, p=.0105, e=.011):
    """A mat's slab: its ground plain reed with a drawing in it, a dyed border, its edge bound. rel for tabua."""
    def rel(face, a, b):
        if face not in 'yY': C = np.abs(np.sin((a if face in 'zZ' else a) / .0065 * PI)); return .0012 * C, tom(t.lin('#8f2c20') * (.55 + .45 * C[..., None]))
        def des(i, j): return np.where(borda(i, j, w / 2 / p, d / 2 / p) >= 0, borda(i, j, w / 2 / p, d / 2 / p), meio(i, j))
        h, c = trama(a, b, p, des, cores, seed); be = np.minimum(w / 2 - np.abs(a), d / 2 - np.abs(b)); am = be < .012; tw = np.abs(np.sin((a + b) / .0065 * PI)); return np.where(am, .0016 + .0016 * tw, h - .0012), tom(np.where(am[..., None], t.lin('#8f2c20') * (.55 + .45 * tw[..., None]), c))
    return rel


def _assento(tam):
    O = Obra(); a_ = 'assento-junco'
    # the back: on its face the weaver's great diamond, stair by stair, red and turquoise round a dark heart; behind, plain reed with a red line
    n = int(.59 / .0098); m_ = int(.84 / .0098)
    def grande(i, j): d = np.abs(np.floor((i - n / 2) / 2)) + np.abs(np.floor((j - m_ * .56) / 2)); return np.select([d < 2, d < 4, d < 6, (d >= 8) & (d < 10), (d >= 13) & (d < 14)], [1, 2, 0, 1, 0], -1)
    al, lv = _costas(1, grande, 3); O.add(a_, 'costas', al, lv, gaiola=.012, peso=1.0); al, lv = _costas(-1, lambda i, j: np.where((escada(i, j, 14) == 6), 0, -1), 9); O.add(a_, 'costas-tras', al, lv, gaiola=.012, peso=.55)
    # the seat: a block of matting on a low plinth, a stepped band along its sides
    B_ = .0098
    def banda(i, j): return np.where((j >= -5) & (j <= 5), np.select([escada(i, j + 0, 10) == 1, escada(i, j, 10) == 0, escada(i, j, 10) == 5, escada(i, j, 10) == 4], [0, 1, 2, 0], -1), -1)
    def bloco(face, a, b):
        h, c = trama(a, b, B_, (lambda i, j: np.where((escada(i, j, 16) == 8), 0, -1)) if face in 'yY' else banda, (VERM, TURQ, '#2a1c16'), ord(face)); return h - .003, tom(c)
    tabua(O, a_, 'bloco', .590, .235, .480, [T4(0, .1625, .012)], bloco, r=.006, biz=.008, eixo=None, faces='xXYzZ', gaiola=.010, max_n=1000); est = lambda *k, **q: tubo(O, a_, *k, rel=feixe(**{**dict(cada=.125), **q.pop('fx', {})}), **q)
    # the bundles that edge it, lashed with dyed cord, and the two that rise with the back
    x1, zf, zt = .300, .254, -.225; est('rolo-frente', [(-x1, .274, zf), (0, .278, zf + .008), (x1, .274, zf)], .021, 10, 6); est('rolo-lado', [(x1, .274, zf), (x1 + .006, .275, .02), (x1, .272, zt)], .021, 10, 6, vezes=[I4, EX]); est('rolo-chao', [(-x1 - .012, .023, zf + .006), (x1 + .012, .023, zf + .006)], .023, 10, 4, vezes=[I4, T4(0, 0, 2 * .012, PI)]); est('rolo-chao-lado', [(x1 + .010, .0235, zf), (x1 + .010, .0235, zt)], .0228, 10, 4, vezes=[I4, EX]); est('canto', [(x1, .03, zf), (x1, .285, zf)], .0205, 10, 3, vezes=[I4, EX], up=(0, 0, 1))
    ys = np.linspace(.03, .893, 12); C = [(LA - .018 * (y - .13) / .84 + .012, y, float(fundo_z(np.float64(LA), np.float64(max(y, .15))))) for y in ys]; est('montante', C, .023, 12, 9, vezes=[I4, EX], up=(0, 0, 1), peso=1.1); xs = np.linspace(-.285, .285, 13); est('cabeca', [(x, float(TOPO(x)), float(fundo_z(np.float64(x), np.float64(TOPO(x))))) for x in xs], .0245, 12, 12, up=(0, 0, 1), peso=1.1)
    # knobs of painted wood that close the bundles
    P, C = f.perfil(('p', .029, 0), ('r', .029, .012, .4, 2), ('p', .020, .015), ('c', .015, .018), ('r', .0008, .027, .45, 3), h=.0007); cab = lambda u_, v, a, y: (.0008 * (np.abs(np.sin(a * 6)) - .5) * (y > .001) * (y < .013), Cores(a.shape, TURQ).poe(VERM, P_(.014, .0155, y)).m()); bt = lambda x, y, z, M: T4(x, y, z) @ M; H = mat(rot_z(-PI / 2)); O.add(a_, 'botao', f.torno(P, 96, cab), f.torno_leve(C, 12), [bt(x1, .290, zf, I4), EX @ bt(x1, .290, zf, I4), bt(x1 - .002, .905, C[-1][0] * 0 + float(fundo_z(np.float64(LA), np.float64(.9))), H), EX @ bt(x1 - .002, .905, float(fundo_z(np.float64(LA), np.float64(.9))), H)], gaiola=.004)
    al, lv = _pele_peca(); O.add('assento-pele', 'pele', al, lv, gaiola=.010, peso=1.35)
    # the guest's mat: fine reed, a border of stairs, a low cushion of the same reed bound in red
    def bor(i, j, w, d): e = np.minimum(w - np.abs(i + .5), d - np.abs(j + .5)); s = np.where(w - np.abs(i + .5) < d - np.abs(j + .5), j, i); k = np.mod(np.floor(s / 2), 6); g = np.floor((e - 3) / 2); return np.where((e > 1.6) & (e < 13), np.select([(e < 3), (e > 11), g < np.minimum(k, 6 - k) + .5], [2, 2, 0], 1), -1)
    tabua(O, 'esteira-banquete', 'esteira', .796, .010, .796, [T4(0, .0050, 0)], esteira_q(.796, .796, bor, lambda i, j: -1 + 0 * i, (VERM, TURQ2, '#2a1c16')), r=.004, eixo=None, faces='xXYzZ', gaiola=.006, max_n=1000, peso=.62)
    def rc(a, b): i, j = np.floor((a - .25) / .0098), np.floor((b - .25) / .0098); h, c = trama(a - .25, b - .25, .0098, lambda i, j: np.select([escada(i, j, 24) == 0, escada(i, j, 24) == 4, escada(i, j, 24) == 5, escada(i, j, 24) == 9], [1, 0, 0, 2], -1), (VERM, TURQ, '#2a1c16'), 21); return h - .002, tom(c)
    al, lv = coxim(.50, .50, .034, rc, (9, 9)); O.add('esteira-banquete', 'coxim', al, lv, [T4(0, .0125, -.03)], gaiola=.007, peso=.80); q = lambda a: np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .30; r_ = lambda a: np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .30; an = np.linspace(0, PI / 2, 40)
    est('vivo', [(.246 * q(a), .0170, .246 * r_(a) - .03) for a in an], .0058, 6, 8, fx=dict(cada=.052, fios=(VERM, OCRE), k=7), vezes=[I4, EX, mat(t=(0, 0, -.06)) @ EZ, mat(t=(0, 0, -.06)) @ EZ @ EX], gaiola=.004); O.p[-1].modelo = 'esteira-banquete'; O.de['esteira-banquete'].append(O.de[a_].pop())
    # the family's mat: a coil of braids sewn round and round, a dyed round here and there
    def coil(a, b):
        x, y = a - .398, b - .398; r = np.hypot(x, y); an_ = np.arctan2(y, x); w = .0215; k = np.floor(r / w + an_ / TAU); v = r / w + an_ / TAU - k; s = an_ * np.maximum(r, .02) / .017; nn = np.maximum(np.round(TAU * (k + .5) * w / .017), 6); s = an_ / TAU * nn; tr = np.abs(np.sin((s + np.where(v < .5, 1, -1) * v * .9) * PI)); h = .0052 * np.sqrt(np.clip(1 - (2 * v - 1) ** 2, 0, 1)) * (.45 + .55 * tr); t_ = np.mod(np.sin((np.floor(s) + k * 17) * 12.9898) * 43758.5453, 1); c = t.lin('#cdaa66') * (.70 + .45 * t_[..., None]); c = np.where(np.isin(k, (4, 16))[..., None], t.lin(VERM) * (.8 + .4 * t_[..., None]), c); c = np.where(np.isin(k, (5, 10, 15))[..., None], t.lin(TURQ) * (.8 + .4 * t_[..., None]), c); return h, tom(c * (.50 + .50 * (tr * np.sin(PI * v))[..., None]))
    na = 28; q = f.placa(.80, .80, int(.80 / FINO / 1.1), int(.80 / FINO / 1.1), lambda x, y: coil(x + .398, y + .398)); V = q.V; ok = np.hypot(V[:, 0], V[:, 1]) < .3985; Fq = q.tri(); Fq = Fq[ok[Fq].all(1)]; G = mat(rot_x(-PI / 2), (0, .010, 0)); al = f.junta(f.enxuga(f.Malha(V, Fq, q.A)).move(G)); an = np.arange(na) * TAU / na; Pl = np.concatenate([np.stack([.3985 * np.cos(an), .3985 * np.sin(an), 0 * an], 1), np.stack([.3985 * np.cos(an), .3985 * np.sin(an), 0 * an - .010], 1), [[0, 0, 0]]]); Fl = [[2 * na, i, (i + 1) % na] for i in range(na)]; lv = f.Malha(Pl[[*range(na), 2 * na]], [[na, i, (i + 1) % na] for i in range(na)], uv=Pl[[*range(na), 2 * na], :2]).move(G); O.add('esteira-comer', 'roda', al, f.fecha_normais(lv, 50), gaiola=.010, peso=.55)
    bo_ = lambda u_, v, a, y: (.0014 * np.abs(np.sin(a * 74)), tom(np.broadcast_to(t.lin(VERM), (*a.shape, 3)) * (.5 + .5 * np.abs(np.sin(a * 74)))[..., None])); P, C = f.perfil(('p', .3955, 0), ('r', .3955, .0135, .35, 3), h=.0008); O.add('esteira-comer', 'orla', f.torno(P, 1500, bo_), f.torno_leve(C, na), gaiola=.004, peso=.8)
    return O.grava(tam)


@feito
def festa_assento(tam=TAM):
    O, m, d = assado('festa_assento', lambda: _assento(tam)); T = t.Tela(m, d); acaba(O, T, m, .60, .10, luz=1.12); pl = np.max([T.id(q.id) for q in O.p if q.nome == 'pele'], 0); T.rug = np.where(pl > .5, .78, T.rug); fecha(T, None, sujo=.50, quina=.22); mo_ = O.modelos(); L = {k: f.lods(v) for k, v in mo_.items()}
    anc = {'assento-junco': dict(assento=(0, .30, .03)), 'assento-pele': dict(assento=(0, .325, .03)), 'esteira-banquete': dict(assento=(0, .045, -.03)), 'esteira-comer': dict(assento=(0, .018, 0))}; guarda('festa_assento', dict(festa_assento=dict(t=T.fim())), {k: dict(lods=v, anc=anc[k]) for k, v in L.items()})



# ------------------------------ what is of wood and cloth ------------------------------
def painel(w, h, c, fundo=VERM):
    """A stepped fret w × h centred on (0, 0), for a carved face: c(a, b) → (height, colours)."""
    def rel(face, a, b):
        C = Cores(a.shape, fundo); z = 0 * a
        if face in c:
            dentro = P_(w / 2, w / 2 - .001, np.abs(a)) * P_(h / 2, h / 2 - .001, np.abs(b)); n = max(1, round(w / (h * 1.25))); u = np.mod(a / w * n + n / 2, 1); v = b / h + .5; e = lambda x0, x1, y0, y1: (u > x0) & (u < x1) & (v > y0) & (v < y1); k = e(.05, .17, .06, .94) | e(.16, .28, .06, .72) | e(.27, .39, .06, .50) | e(.38, .92, .06, .26) | e(.80, .92, .06, .94) | e(.54, .92, .76, .94) | e(.54, .66, .44, .94); f1 = P_(.0045, .0035, np.minimum(np.abs(np.abs(a) - w / 2 - .005), np.abs(np.abs(b) - h / 2 - .005))) * (np.abs(a) < w / 2 + .009) * (np.abs(b) < h / 2 + .009)
            C.poe('#2a1c16', dentro); C.poe(TURQ, dentro * k); C.poe(OCRE, f1); z = dentro * (.0032 * k - .0014) + .0012 * f1
        return z, C.m()
    return rel


def cru(face, a, b): return 0 * a      # (bare wood: the painter gives it its grain)


def barra(cores, y0, y1, passo_=.034):
    """A woven band across a cloth between two heights: stepped lozenges in colours. → f(a, b, C, height)."""
    def fa(a, b, C):
        h = y1 - y0; dentro = (b > y0) & (b < y1); u = np.abs(np.mod(a / passo_, 1) - .5) * passo_; q = .0040; e = np.floor(u / q) + np.floor(np.abs(b - (y0 + y1) / 2) / q); C.poe(cores[0], dentro * 1.0); m_ = h / 2 / q; C.poe(cores[1], dentro * (e < m_ * .92)); C.poe(cores[2], dentro * (e < m_ * .52)); C.poe(cores[0], dentro * (e < m_ * .22)); fi = (np.abs(b - y0) < .0028) | (np.abs(b - y1) < .0028); C.poe(cores[2], fi * 1.0); return .0006 * dentro
    return fa


def tecido(a, b, C, fio=.0017):
    """A cloth's own threads: a height, and its shade in the colours."""
    q = np.sin(a / fio * PI) * np.sin(b / fio * PI); C.c *= (.90 + .10 * np.abs(q))[..., None]; return .00028 * q


def _toalha(w, prof, cai, yt):
    """A runner laid over the table: down before and behind, its falls in slow folds, its ends a fringe."""
    La = prof / 2 + cai; Lt = 2 * La; e = .011
    def S(u, v):
        x = (u * 2 - 1) * w / 2; s_ = (v * 2 - 1) * La; k = np.abs(s_) - prof / 2; q = np.clip(k / e, 0, PI / 2); y = yt + .0026 + np.where(k > 0, -e * (1 - np.cos(q)) - np.maximum(k - e * PI / 2, 0), 0); z = np.sign(s_) * (np.minimum(np.abs(s_), prof / 2) + np.where(k > 0, e * np.sin(q), 0)); d = np.clip(k / cai, 0, 1); on = d ** 1.2 * (.0062 * np.sin(x * 34 + np.sign(s_)) + .0040 * np.sin(x * 57 + 2 + s_ * 3)); return np.stack([x * (1 - .012 * d), y + .0025 * d * np.sin(x * 21 + np.sign(s_)), z - np.sign(s_) * (on + .0085 * d)], -1)
    ba = barra((VERM, TURQ, OCRE), .062, .098); b2 = barra((TURQ, VERM, REB), .118, .130, .017)
    def rel(a, b):
        C = Cores(a.shape, '#ece3cd'); q = np.minimum(b, Lt - b); z = ba(a, q, C) + b2(a, q, C) + tecido(a, b, C); fr = q < .040; fio = np.mod(a / .0074, 1); g = np.sqrt(np.clip(1 - (2 * fio - 1) ** 2, 0, 1)); i = np.floor(a / .0074); no = np.exp(-((q - .034) / .004) ** 2); C.poe(VERM, fr * (np.mod(i, 4) == 0)); C.poe(OCRE, fr * (np.mod(i, 4) == 2)); C.c *= np.where(fr, .22 + .78 * g, 1)[..., None]; or_ = np.minimum(a, w - a) < .006; C.poe(VERM, or_ * ~fr); return z + np.where(fr, -.0016 + .0026 * g + .0012 * no, 0), C.m()
    k = cai / Lt; return pele_de(S, int(w / FINO), int(Lt / FINO), 16, [0, k * .32, k * .66, k * .95, k + .005, k + .5 * prof / Lt, 1 - k - .005, 1 - k * .95, 1 - k * .66, 1 - k * .32, 1], w, Lt, rel, vira=True, ang=60, folga=.0002)


def _lenho(tam):
    O = Obra(); m = 'mesinha-banquete'; est = lambda mo_, *k, **q: tubo(O, mo_, *k, rel=feixe(**q.pop('fx', {})), **q)
    # the lord's low table: a thick board on four feet cut like a stair, an apron painted with the fret; under it all as finished as above
    def tampo(face, a, b):
        if face in 'yY': e = np.minimum(.400 - np.abs(a), .225 - np.abs(b)); C = Cores(a.shape); fi = P_(.0052, .0040, np.abs(e - .021)); C.poe(VERM, P_(.0145, .0133, np.abs(e - .021)) * (face == 'Y')); C.poe(OCRE, fi * (face == 'Y')); return -.0010 * P_(.0145, .0133, np.abs(e - .021)) * (face == 'Y'), C.m()
        C = Cores(a.shape, VERM); d = np.hypot(np.mod(a, .05) - .025, b); C.poe(OCRE, P_(.0098, .0088, d)); C.poe(TURQ, P_(.0050, .0042, d)); return .0016 * P_(.0098, .0080, d), C.m()
    tabua(O, m, 'tampo', .800, .036, .450, [T4(0, .432, 0)], tampo, biz=.004, max_n=820, peso=1.0); tabua(O, m, 'saia', .56, .052, .020, [T4(0, .388, .196), T4(0, .388, -.196, PI)], painel(.520, .032, 'Z'), biz=.002); tabua(O, m, 'saia-lado', .29, .052, .020, [T4(.357, .388, 0, PI / 2), T4(-.357, .388, 0, -PI / 2)], painel(.250, .032, 'Z'), biz=.002)
    pes = lambda x, y, z: [T4(sx * x, y, sz * z, r) for sx, sz, r in ((1, 1, 0), (-1, 1, 0), (1, -1, PI), (-1, -1, PI))]
    def laca(w, h):     # (red lacquer, an ochre line a finger in from its edges)
        def rel(face, a, b): C = Cores(a.shape, VERM); e = np.minimum(w / 2 - np.abs(a), h / 2 - np.abs(b)); li = P_(.0028, .0018, np.abs(e - .0095)) * (face in 'zZxX'); C.poe(OCRE, li); return .0008 * li, C.m()
        return rel
    for k, (w, h, y) in enumerate(((.126, .062, .383), (.098, .062, .321), (.072, .066, .257), (.050, .224, .112))): tabua(O, m, 'pe%d' % k, w, h, w * .92, pes(.333 + (.126 - w) / 2, y, .163 + (.116 - w * .92) / 2), laca(w, h), biz=.003, eixo=(0, 1, 0), faces='xXyzZ', peso=1.0)
    al, lv = _toalha(.50, .452, .150, .450); O.add('mesinha-toalha', 'toalha', al, lv, gaiola=.012, peso=1.0)
    # the family's chair: four turned posts, a woven seat and back, rungs lashed with red cord
    c = 'cadeira'; an = .10; costa = lambda y: -.205 - max(0, y - .44) * an
    def poste(U, a): L = U.max(); q = np.abs(np.mod(U / L * 4 + .5, 1) - .5) * L / 4; am = q < .010; return np.where(am, .0022 + .0012 * np.abs(np.sin(U / .005 * PI + a * PI)), 0), tom(np.tile(t.lin(VERM), (len(U), 1)) * (.6 + .4 * np.abs(np.sin(U / .005 * PI + a * PI)))[:, None], am * 1.0)
    tubo(O, c, 'perna', [(.222, 0, .218), (.222, .445, .218)], [.0170, .0205, .0220, .0205], 10, 3, poste, [I4, EX], eixo=(0, 1, 0)); tubo(O, c, 'costa', [(.222, y, costa(y)) for y in np.linspace(0, .925, 10)], [.0170, .0205, .022, .0205, .0185], 10, 7, poste, [I4, EX], eixo=(0, 1, 0), up=(0, 0, 1)); P, C = f.perfil(('p', .017, 0), ('r', .021, .010, .5, 2), ('r', .0005, .026, .5, 3), h=.0007); O.add(c, 'topo', f.torno(P, 72, lambda u_, v, a, y: (0 * a, Cores(a.shape, TURQ).m())), f.torno_leve(C, 10), [M @ T4(.222, .922, costa(.925)) for M in (I4, EX)] + [M @ T4(.222, .443, .218, s=.72) for M in (I4, EX)], gaiola=.004)
    tubo(O, c, 'travessa', [(-.215, 0, 0), (.215, 0, 0)], .0125, 8, 2, None, [T4(0, .17, .218), T4(0, .17, -.205), T4(.222, .23, .006, PI / 2, s=(.95, 1, 1)), T4(-.222, .23, .006, PI / 2, s=(.95, 1, 1)), T4(0, .885, costa(.885), 0, s=(1, 1.35, 1.1)), T4(0, .545, costa(.545), 0, s=(1, 1.35, 1.1))], eixo=(1, 0, 0))
    def des_a(face, a, b):
        if face in 'xXzZ' and True: C = Cores(a.shape, VERM); tw = np.abs(np.sin(a / .0065 * PI + b * 200)); C.c *= (.55 + .45 * tw)[..., None]; return .0012 * tw, C.m()
        h, co = trama(a, b, .0105, lambda i, j: np.select([escada(i, j, 20) == 0, escada(i, j, 20) == 2, escada(i, j, 20) == 6], [1, 0, 0], -1), (VERM, TURQ), 5); return h - .003, tom(co)
    tabua(O, c, 'assento', .440, .028, .420, [T4(0, .436, .006)], des_a, r=.005, biz=.006, eixo=None, peso=.85, max_n=600); al = f.caixa_alta(.408, .318, .016, .004, FINO * 1.25, lambda q, a, b: (lambda h, co: (h - .003, tom(co)))(*trama(a, b, .0105, lambda i, j: np.select([escada(i, j + 1, 20) == 0, escada(i, j + 1, 20) == 2, escada(i, j + 1, 20) == 6], [1, 0, 0], -1), (VERM, TURQ), 8)) if q in 'zZ' else (0 * a, tom(np.broadcast_to(t.lin(JUNCO), (*a.shape, 3)))), 600); O.add(c, 'encosto', al, f.caixa(.408, .318, .016, .003, faces='xXyYzZ'), [T4(0, .715, costa(.715), rx=-math.atan(an))], peso=.85, gaiola=.008)
    # the bench: one plank on two stepped slabs, a long cushion of reed bound in red
    b = 'banco'; tabua(O, b, 'prancha', 1.100, .040, .340, [T4(0, .385, 0)], cru, biz=.005, max_n=1000, peso=.55); [tabua(O, b, 'pe%d' % k, w, h, .050, [T4(.40, y, 0, PI / 2), T4(-.40, y, 0, -PI / 2)], painel(w - .05, h - .05, 'zZ') if k == 1 else cru, biz=.003, eixo=(0, 1, 0), faces='xXyYzZ' if k == 2 else 'xXzZ', peso=.7) for k, (w, h, y) in enumerate(((.300, .070, .331), (.225, .180, .206), (.320, .116, .058)))]; tabua(O, b, 'barra', .76, .045, .034, [T4(0, .150, 0)], cru, biz=.003, peso=.5)
    def col(a, b_): h, co = trama(a - .5, b_ - .15, .0110, lambda i, j: np.select([escada(i, j, 24) == 0, escada(i, j, 24) == 3, escada(i, j, 24) == 9], [1, 0, 0], -1), (VERM, TURQ), 15); q = np.minimum(np.minimum(a, 1.0 - a), np.minimum(b_, .30 - b_)); am = q < .012; co = np.where(am[..., None], t.lin(VERM) * (.6 + .4 * np.abs(np.sin((a + b_) / .006 * PI)))[..., None], co); return h - .002, tom(co)
    al, lv = coxim(1.0, .30, .045, col, (14, 7), funda=.006); O.add(b, 'coxim', al, lv, [T4(0, .404, 0)], gaiola=.009, peso=.7)
    # the loom: two posts on long feet, two beams; the warp stretched, a hand's breadth of cloth begun at its foot, the heddle rods, the sword
    l = 'tear'; X, zt = .585, -.10; tabua(O, l, 'sapata', .070, .060, .740, [T4(X, .030, 0), T4(-X, .030, 0)], cru, biz=.006, eixo=(0, 0, 1), peso=.5); tubo(O, l, 'poste', [(X, .05, zt), (X, 1.575, zt)], [.031, .029, .026], 10, 3, None, [I4, EX], eixo=(0, 1, 0), peso=.7); tubo(O, l, 'escora', [(X, .058, .28), (X, .62, zt + .015)], .016, 8, 2, None, [I4, EX], eixo=(0, .8, -.6), peso=.6)
    P, C = f.perfil(('p', .024, 0), ('r', .036, .012, .5, 2), ('r', .0005, .034, .45, 3), h=.0009); O.add(l, 'topo', f.torno(P, 72, lambda u_, v, a, y: (.0010 * np.abs(np.sin(a * 5)), Cores(a.shape, VERM).m())), f.torno_leve(C, 10), [T4(X, 1.566, zt), T4(-X, 1.566, zt)], gaiola=.004); est(l, 'no', [(X - .036, 0, 0), (X + .036, 0, 0)], .040, 8, 2, fx=dict(cada=.02, fios=(VERM, VERM), k=9, base=VERM), vezes=[M @ T4(0, y, zt) for M in (I4, EX) for y in (1.44, .30)], peso=.5)
    tubo(O, l, 'viga', [(-.645, 0, 0), (.645, 0, 0)], .0225, 10, 2, None, [T4(0, 1.44, zt + .012), T4(0, .30, zt + .012)], eixo=(1, 0, 0), peso=.6); tubo(O, l, 'vareta', [(-.50, 0, 0), (.50, 0, 0)], .0105, 7, 1, None, [T4(0, 1.02, zt + .040), T4(0, .93, zt + .040), T4(0, 1.13, zt - .004)], eixo=(1, 0, 0), peso=.6)
    WL, HL, TE = .92, 1.12, .40; faixas = ((0, .05, VERM, None), (.05, .115, None, (VERM, TURQ, OCRE)), (.115, .145, TURQ, None), (.145, .255, None, ('#2a1c16', VERM, OCRE)), (.255, .285, OCRE, None), (.285, .35, None, (TURQ, VERM, REB)), (.35, .40, VERM, None))
    def teia(x, y):
        a, b_ = x + WL / 2, y + HL / 2; C = Cores(x.shape, '#efe6d0'); fio = np.mod(a / .0080, 1); g = np.sqrt(np.clip(1 - (2 * fio - 1) ** 2, 0, 1)) * P_(0, .28, np.minimum(fio, 1 - fio)); i = np.floor(a / .0080); C.poe(VERM, np.isin(np.mod(i, 23), (3, 4, 5)) * 1.0); C.poe(TURQ, np.isin(np.mod(i, 23), (14, 15)) * 1.0); C.c *= (.10 + .90 * g)[..., None]; z = .0030 * g; te = b_ < TE + .004 * np.sin(a * 40)
        K_ = Cores(x.shape, REB)
        for y0, y1, co, tr in faixas:
            if co: K_.poe(co, (b_ >= y0) & (b_ < y1))
            else: barra(tr, y0, y1, (y1 - y0) * .92)(a, b_, K_)
        zt_ = .0032 + tecido(a, b_, K_, .0026)
        for q in ('c', 'pt', 'ou'): setattr(C, q, np.where(te[..., None] if q == 'c' else te, getattr(K_, q), getattr(C, q)))
        return np.where(te, zt_, z), C.m()
    q = f.placa(WL, HL, int(WL / FINO / 1.2), int(HL / FINO / 1.2), teia); lv = f.placa(WL, HL, 4, 4); O.add(l, 'teia', f.Malha(q.V, q.tri()).marca(**q.A), f.Malha(lv.V, lv.tri(), uv=lv.uv), [T4(0, .87, zt + .034), T4(0, .87, zt + .031) @ EZ], gaiola=.008, peso=.62)
    al = f.junta(f.caixa_alta(.74, .046, .010, .004, FINO * 1.4)); O.add(l, 'espada', al, f.caixa(.74, .046, .010, .002), [T4(.05, .60, zt + .052, rz=.05)], eixo=(1, 0, 0), gaiola=.006, peso=.6)
    return O.grava(tam)


@feito
def festa_lenho(tam=TAM):
    O, m, d = assado('festa_lenho', lambda: _lenho(tam)); T = t.Tela(m, d); acaba(O, T, m, .58, .18, clara='#8a5230', escura='#54301a'); fecha(T, None, sujo=.55, quina=.30); mo_ = O.modelos()
    anc = {'mesinha-banquete': dict(apoio1=(0, .450, 0, .76, .42)), 'mesinha-toalha': dict(apoio1=(0, .4535, 0, .48, .42)), 'cadeira': dict(assento=(0, .45, .02)), 'banco': dict(assento1=(-.27, .445, 0), assento2=(.27, .445, 0)), 'tear': dict(gancho1=(.585, 1.50, -.07), gancho2=(-.585, 1.50, -.07))}; guarda('festa_lenho', dict(festa_lenho=dict(t=T.fim())), {k: dict(lods=f.lods(v), anc=anc[k]) for k, v in mo_.items()})


# ------------------------------ what is of clay ------------------------------
def pintado(w, h, des, fundo, px=1500):
    """A painter's drawing that goes round a pot: w round it, h up it."""
    W = int(w * (px if TAM >= 1024 else px / 2)); T = Tela(w, h, W, int(W * h / w), fundo, 2, True, False, 5, .4); T.pena = .2; des(T); F = T.folha(vario=.12, mao=.0002, corte=.0008); F.z = .0016 * (1 - np.exp(-F.z / .004)); return F


def pote(F, w, y0, rug=0, dentro='#3a241a', ybo=9.0, raiz=None):
    """rel for torno: the drawing F read round the pot; within its mouth (after the lip) the bare dark clay."""
    def rel(u, v, a, y): c, r, m_, z = lida(F, a / TAU * w, y - y0, True); den = v > ybo; c = np.where(den[..., None], t.lin(dentro), c); return np.where(den, 0, z), tom(c, 1, m_ * ~den)
    return rel


def faixa_onda(T, y, h, c1, c2, n): xs = np.linspace(0, T.w, n * 24 + 1); T.forma(ret(-T.w, y, T.w * 2, y + h), c1, .001, .001, .003, tom=0); T.linha([(x, y + h * .5 + h * .24 * math.sin(x / T.w * TAU * n)) for x in np.linspace(-T.w * .05, T.w * 1.05, n * 26)], h * .26, c2)
def faixa(T, y, h, c, z=.0016): T.forma(ret(-T.w, y, T.w * 2, y + h), c, z, .001, .003, tom=0)
def faixa_greca(T, y, h, n, c, fundo):
    faixa(T, y, h, fundo, .001); u = T.w / n
    for i in range(-1, n + 1): x = i * u; e = [(0, 0), (0, 1), (.14, 1), (.14, .75), (.27, .75), (.27, .5), (.40, .5), (.40, .22), (.80, .22), (.80, .78), (.62, .78), (.62, .5), (.50, .5), (.50, 1), (.93, 1), (.93, 0)]; T.forma([(x + (.04 + a * .96) * u, y + h * (.10 + .80 * b)) for a, b in e], c, .0022, .001, .002)


def _barro(tam):
    O = Obra(); j = 'jarros-pe'; CR = '#ecdcb8'
    # the tall jars: a slender one and two rounder, their bellies painted with the garden
    def des_a(T):
        W = T.w; faixa(T, 0, .10, VERM); faixa(T, .10, .012, CR); faixa_greca(T, .115, .062, 9, VERM, CR); faixa(T, .180, .010, TURQ)
        for i in range(3): x = (i + .5) * W / 3; galho(T, [(x - .10, .215), (x - .04, .30), (x - .065, .40), (x - .01, .47)], .014, .007, n=5, seed=i + 2); flor_grande(T, x + .0, .475, .056, .1 * i, VERM2, REB); botao(T, x - .125, .245, .036, .6); beija(T, x + .062, .430, .19, -1, .15, (TURQ, PLUMA2, '#3a7fa6')[i], VERM2)
        faixa(T, .565, .010, TURQ); faixa_onda(T, .578, .040, '#246f7c', CR, 12); faixa(T, .621, .010, VERM); [flor_grande(T, (i + .5) * W / 7, .690, .034, .2, OCRE if i % 2 else VERM2, REB) for i in range(7)]; faixa(T, .745, .012, VERM); faixa(T, .757, .14, CR); [T.forma([((i + .1) * W / 16, .80), ((i + .9) * W / 16, .80), ((i + .5) * W / 16, .757)], VERM, .002, .001, .002) for i in range(16)]; faixa(T, .80, .2, VERM)
    def des_b(T):
        W = T.w; faixa(T, 0, .085, TURQ); faixa(T, .085, .010, OCRE); faixa_onda(T, .097, .044, VERM, CR, 14); faixa(T, .143, .009, OCRE)
        for i in range(4): x = (i + .5) * W / 4; D.tagete(T.em(x, .160, .40), 3, .014); D.borboleta(T.em(x + W / 8, .325, .12, .3 - .2 * (i % 2)), OCRE, VERM, TURQ, .03)
        faixa(T, .425, .009, OCRE); faixa_greca(T, .436, .060, 11, '#ecdcb8', VERM); faixa(T, .498, .009, OCRE); faixa(T, .507, .30, TURQ); [T.forma(bola((i + .5) * W / 14, .575, .016), CR, .002, .001, .002) for i in range(14)]; faixa(T, .640, .012, OCRE); faixa(T, .652, .15, VERM)
    PA, CA = curva(([(.060, 0), (.064, .012), (.105, .075), (.152, .20), (.166, .34), (.150, .47), (.108, .58), (.074, .655), (.063, .715), (.066, .775), (.086, .835), (.113, .868)], 11), ([(.113, .868), (.108, .874), (.101, .870)], 1), ([(.101, .870), (.070, .800), (.055, .720)], 2), h=.0014); PB, CB = curva(([(.064, 0), (.070, .012), (.120, .070), (.172, .175), (.181, .275), (.158, .385), (.110, .475), (.077, .535), (.070, .585), (.080, .635), (.108, .688)], 11), ([(.108, .688), (.103, .694), (.096, .690)], 1), ([(.096, .690), (.072, .630), (.060, .570)], 2), h=.0014)
    for nome, P, C, des, vz in (('jarro-a', PA, CA, des_a, [T4(.0, .124, -.035, .35)]), ('jarro-b', PB, CB, des_b, [T4(-.395, .124, .045, .2), T4(.395, .124, .035, 2.4, s=(.95, .93, .95))])):
        w = P[:, 0].max() * TAU; H = P[:, 1].max(); F = pintado(w, .90 if nome[-1] == 'a' else .72, des, '#e9d6ae'); s_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); ib = int(np.argmax(P[:, 1])); O.add(j, nome, f.torno(P, int(w / FINO / 1.1), pote(F, w, 0, ybo=s_[ib] + .004)), f.torno_leve(C, 24, quina=80), vz, gaiola=.010, peso=.80)
    # their stands: a ring of clay pierced with stairs
    P, C = f.perfil(('p', .118, 0), ('r', .126, .010, .4, 1), ('c', .100, .075, .14, 2), ('c', .106, .138, .10, 1), ('r', .096, .146, .5, 2), ('p', .074, .120), h=.0011)
    def aro(u, v, a, y): C_ = Cores(a.shape, VERM); q = np.mod(a / TAU * 7, 1); s_ = np.floor((y - .038) / .0145); ab_ = (y > .038) & (y < .096) & (np.abs(q - .5) < .30 - .072 * s_); bo = (y > .031) & (y < .103) & (np.abs(q - .5) < .355 - .072 * np.floor((y - .031) / .0145).clip(0, 4)) & ~ab_; C_.poe('#ecdcb8', bo * 1.0); C_.poe('#120b08', ab_ * 1.0); C_.poe(TURQ, (y > .112) * 1.0); return np.where(ab_, -.007, .0008 * bo), C_.m()
    O.add(j, 'aro', f.torno(P, int(.79 / FINO), aro), f.torno_leve(C, 22), [T4(0, 0, -.035), T4(-.395, 0, .045, .7), T4(.395, 0, .035, 1.4)], gaiola=.010, peso=.7)
    # the little brazier: a bowl on three feet, its wall pierced, three horns that hold a dish over the embers
    b = 'braseirinho'; P, C = f.perfil(('p', .0008, .046), ('r', .070, .056, .20, 1), ('r', .112, .118, .28, 3), ('c', .122, .150, .10, 1), ('r', .116, .156, .5, 2), ('p', .100, .128), h=.0010)
    def tigela(u, v, a, y): C_ = Cores(a.shape, '#a8552f'); q = np.mod(a / TAU * 9, 1); fora = v < v.max() * .80; tri = np.abs(q - .5) < .30 * np.clip((.118 - y) / .034, 0, 1); ab_ = fora & (y > .084) & (y < .118) & tri; C_.poe('#ecdcb8', fora & (np.abs(y - .131) < .0060)); C_.poe(TURQ, fora & (y > .140)); C_.poe('#2a1a13', ~fora); C_.poe('#150b07', ab_); C_.poe('#c4380f', ab_ & (y < .094) & (np.abs(q - .5) < .12)); return np.where(ab_, -.006, 0), C_.m()
    O.add(b, 'tigela', f.torno(P, int(.76 / FINO), tigela), f.torno_leve(C, 24, quina=60), gaiola=.009, peso=1.2); tubo(O, b, 'pe', [(0, .082, .080), (0, .048, .099), (0, .018, .112), (0, .0, .114)], [.021, .017, .0145, .0165], 8, 4, lambda U, a: (.0010 * (np.abs(U - .070) < .006), Cores(a.shape, '#a8552f').poe(VERM, U > .070).m()), [T4(r=k * TAU / 3) for k in range(3)]); tubo(O, b, 'chifre', [(0, .140, .117), (0, .165, .112), (0, .186, .100), (0, .194, .086)], [.0135, .0125, .0100, .0060], 7, 4, lambda U, a: (0 * a, Cores(a.shape, TURQ).m()), [T4(r=k * TAU / 3 + PI / 3) for k in range(3)], up=(1, 0, 0))
    g = np.random.default_rng(4); cs = np.stack([g.uniform(-.095, .095, 60), g.uniform(-.095, .095, 60)], 1)
    def brasa(x, y): r = np.hypot(x, y); d = np.stack([np.hypot(x - a, y - c) for a, c in cs]); i = np.argsort(d, 0)[:2]; d1, d2 = np.take_along_axis(d, i, 0); k = np.clip((d2 - d1) / .010, 0, 1); q = np.mod(np.sin(i[0] * 12.99) * 43758.5, 1); n = t.ruido(np.stack([x, y, 0 * x], -1), .008, 2, 3); C_ = Cores(x.shape, '#1b1512'); C_.poe('#8f877c', P_(.46, .66, n) * P_(.35, .8, q) * k); C_.poe('#d2450f', (1 - P_(.10, .40, k)) * P_(.105, .06, r) * P_(.40, .55, n)); C_.poe('#7a1d08', P_(.80, .86, q) * k * .8); return .012 * k ** .6 * (.6 + .6 * q) - .10 * r ** 2 + (n - .5) * .003, C_.m()
    q = f.placa(.216, .216, int(.216 / FINO * 1.3), int(.216 / FINO * 1.3), brasa); V = q.V; ok = np.hypot(V[:, 0], V[:, 1]) < .106; Fq = q.tri(); al = f.enxuga(f.Malha(V, Fq[ok[Fq].all(1)], q.A)); an = np.arange(14) * TAU / 14; Pl = np.concatenate([np.stack([.1055 * np.cos(an), .1055 * np.sin(an), 0 * an], 1), np.stack([.055 * np.cos(an), .055 * np.sin(an), 0 * an + .012], 1), [[0, 0, .013]]]); Fl = [t_ for i in range(14) for t_ in ([i, (i + 1) % 14, 14 + (i + 1) % 14], [i, 14 + (i + 1) % 14, 14 + i], [14 + i, 14 + (i + 1) % 14, 28])]; G = mat(rot_x(-PI / 2), (0, .130, 0)); O.add(b, 'brasa', al.move(G), f.fecha_normais(f.Malha(Pl, Fl, uv=Pl[:, :2]).move(G), 80), gaiola=.012, peso=1.0)
    # the small things
    def vaso(modelo, nome, perf, n, des, fundo, lado, hF=None, extra=None, vz=None, q=70, **k):
        P, C = curva(*perf, h=.0008); w = P[:, 0].max() * TAU; F = pintado(w, hF or P[:, 1].max() + .01, des, fundo, 2400); s_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); O.add(modelo, nome, f.torno(P, max(240, int(w / FINO * 1.4)), pote(F, w, 0, ybo=s_[int(np.argmax(P[:, 1]))] + .002, **k)), f.torno_leve(C, lado, quina=q), vz, gaiola=.004, peso=2.1)
    def d_taca(T): W = T.w; faixa(T, 0, .022, VERM); faixa(T, .024, .005, OCRE); [flor_grande(T, (i + .5) * W / 3, .092, .036, .1, VERM2, REB) for i in range(3)]; [D.folha(T, (i * W / 3, .055), PI / 2 + s * .5, .062, .024, PLUMA2, .004, s * .3, .002) for i in range(4) for s in (-1, 1)]; faixa(T, .142, .005, OCRE); faixa_greca(T, .149, .034, 8, '#ecdcb8', VERM); faixa(T, .185, .06, TURQ)
    vaso('taca', 'copo', (([(.0385, 0), (.0405, .004), (.0365, .012), (.0320, .022)], 2), ([(.0320, .022), (.0325, .070), (.0385, .140), (.0530, .208)], 4), ([(.0530, .208), (.0505, .2105), (.0480, .208)], 1), ([(.0480, .208), (.0340, .140), (.0280, .070)], 2), ([(.0280, .070), (.0008, .066)], 1)), 0, d_taca, '#e9d6ae', 20, .215)
    vareta = lambda U, a: (.0016 * (np.sin(U * 330) > .2) * (U > .205) - .0004, Cores(a.shape).poe(VERM, (U > .205) & (np.sin(U * 330) > .2)).m()); tubo(O, 'taca', 'batedor', [(-.018, .076, .004), (.020, .170, -.006), (.066, .285, -.018)], [.0055, .0050, .0060], 7, 2, vareta, eixo=(.4, .9, -.1), gaiola=.004, peso=1.7); P, C = f.perfil(('p', .0008, 0), ('r', .010, .009, .5, 2), ('r', .0008, .020, .5, 2), h=.0006); O.add('taca', 'pomo', f.torno(P, 60, lambda u_, v, a, y: (.0008 * np.abs(np.sin(a * 3)), Cores(a.shape, TURQ).m())), f.torno_leve(C, 8), [T4(.064, .278, -.0175, rz=-.36)], gaiola=.004, peso=1.7)
    PR, CR_ = f.perfil(('p', .0008, .046), ('r', .076, .050, .12, 1), ('r', .118, .076, .20, 2), ('r', .113, .080, .5, 1), ('c', .074, .058, .20, 2), ('p', .0008, .056), h=.0008)
    def d_prato(T): faixa(T, 0, .2, REB); C0 = T.em(.12, .12, 1.0); [C0.forma(bola(0, 0, r, n=90), c, .001, .001, .002) for r, c in ((.119, VERM), (.108, '#ecdcb8'), (.082, VERM), (.077, TURQ), (.070, '#ecdcb8'))]; [C0.forma(mo.poe([(-.0075, 0), (.0075, 0), (.0075, .0055), (.0035, .0055), (.0035, .011), (-.0035, .011), (-.0035, .0055), (-.0075, .0055)], .084 * math.cos(a), .084 * math.sin(a), a - PI / 2), '#2a1c16', .002, .001, .002) for a in np.arange(24) * TAU / 24]; flor_grande(C0, 0, 0, .054, .1, VERM2, OCRE2)
    Tp = Tela(.24, .24, 560 if TAM >= 1024 else 300, 560 if TAM >= 1024 else 300, REB, 2, False, False, 5, .4); d_prato(Tp); Fp = Tp.folha(vario=.12, mao=.0002, corte=.0006); Fp.z = .0010 * (1 - np.exp(-Fp.z / .004)); sp = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(PR, axis=0), axis=1))]); vb = sp[int(np.argmax(PR[:, 1]))]
    def rp(u, v, a, y): r = np.interp(v.ravel(), sp, PR[:, 0]).reshape(v.shape); c, _, m_, z = lida(Fp, .12 + r * np.sin(a), .12 - r * np.cos(a)); f_ = v < vb; return np.where(f_, 0, z), tom(np.where(f_[..., None], t.lin(VERM), c))
    O.add('prato', 'prato', f.torno(PR, 560, rp), f.torno_leve(CR_, 26, quina=60), gaiola=.005, peso=1.9); P, C = f.perfil(('p', .0008, 0), ('r', .0165, .020, .55, 2), ('r', .009, .052, .40, 2), h=.0007); O.add('prato', 'pe', f.torno(P, 130, lambda u_, v, a, y: (np.where((np.abs(np.sin(a / 2 + .2)) < .10) & (y > .008) & (y < .036), -.0030, 0), Cores(a.shape, VERM).poe('#1a0f0a', (np.abs(np.sin(a / 2 + .2)) < .10) & (y > .008) & (y < .036)).poe(OCRE, np.abs(y - .042) < .003).m())), f.torno_leve(C, 8), [T4(.074 * math.sin(k * TAU / 3), 0, .074 * math.cos(k * TAU / 3), k * TAU / 3) for k in range(3)], gaiola=.005, peso=1.7)
    def d_jarra(T): W = T.w; faixa(T, 0, .030, VERM); faixa(T, .032, .006, '#2a1c16'); [D.borboleta(T.em((i + .5) * W / 3, .092, .078, .2), VERM, OCRE, TURQ, .035) for i in range(3)]; [flor_grande(T, i * W / 3, .078, .021, .2, VERM2, REB) for i in range(4)]; faixa(T, .128, .006, '#2a1c16'); faixa_onda(T, .136, .026, TURQ, '#ecdcb8', 11); faixa(T, .165, .012, VERM); faixa(T, .177, .10, '#ecdcb8'); faixa(T, .226, .05, VERM)
    vaso('jarra', 'corpo', (([(.045, 0), (.050, .006), (.076, .036), (.088, .078), (.076, .122), (.048, .154), (.034, .178), (.034, .208), (.047, .238)], 9), ([(.047, .238), (.044, .2425), (.040, .240)], 1), ([(.040, .240), (.027, .205), (.024, .180)], 2), ([(.024, .180), (.0008, .176)], 1)), 0, d_jarra, '#e6cf9f', 18, .25); tubo(O, 'jarra', 'asa', [(0, .226, -.038), (0, .236, -.066), (0, .196, -.090), (0, .140, -.082), (0, .122, -.066)], [.0085, .0085, .008, .0085, .0105], 7, 8, lambda U, a: (0 * a, Cores(a.shape, VERM).poe('#ecdcb8', np.abs(np.mod(U, .034) - .017) < .0022).m()), up=(1, 0, 0), gaiola=.004); tubo(O, 'jarra', 'bico', [(0, .112, .066), (0, .150, .096), (0, .204, .112)], [.0150, .0115, .0100], 8, 3, lambda U, a: (.0014 * (U > .090), Cores(a.shape, '#e6cf9f').poe(VERM, U > .090).poe('#1a0f0a', U > U.max() * .9995).m()), up=(1, 0, 0), gaiola=.004, peso=1.9)
    def d_cab(T): W = T.w; faixa(T, 0, .2, '#8f1f18'); [T.forma(bola((i + .5) * W / 26, .080, .0045, n=14), OCRE, .001, .001, .001) for i in range(26)]; [flor_grande(T, (i + .5) * W / 5, .044, .024, .2 * i, '#241512', OCRE, 8) for i in range(5)]; [D.folha(T, (i * W / 5, .030), PI / 2 + s * .7, .036, .014, OCRE, .003, s * .3, .001) for i in range(6) for s in (-1, 1)]; faixa(T, .088, .02, '#241512')
    vaso('cabaca', 'cuia', (([(.0008, .003), (.030, 0)], 1), ([(.030, 0), (.060, .012), (.081, .042), (.082, .068), (.074, .092)], 5), ([(.074, .092), (.0715, .094), (.069, .091)], 1), ([(.069, .091), (.076, .066), (.072, .040), (.050, .015), (.0008, .008)], 4)), 0, d_cab, '#8f1f18', 22, .10, dentro='#a8301f')
    # the hand's bouquet: domes of small petals, leaves among them, the stems bound in reed; it lies on its side
    P, C = curva(([(.0008, -.024), (.010, -.016), (.034, -.002)], 1), ([(.034, -.002), (.041, .003), (.035, .013), (.019, .019), (.0008, .021)], 3), h=.0006)
    def cempo(c1, c2):
        def r_(u, v, a, y): s_ = v / v.max(); s_ = s_ + .022 * np.sin(a * 5 + 1) + .016 * np.sin(a * 9); lin_ = np.floor(s_ * 7); n_ = np.select([lin_ < 3, lin_ < 5], [15, 11], 7); q = np.mod(a / TAU * n_ + .37 * lin_, 1); e = np.mod(s_ * 7, 1); pt_ = np.sqrt(np.clip(1 - (2 * q - 1) ** 2, 0, 1)) ** .6 * np.clip(1.25 - e * 1.1, 0, 1); ver_ = y < -.002; c = t.mist(t.lin(c1), t.lin(c2), np.clip(s_ * 2.0 - .9, 0, 1)) * (.48 + .62 * pt_)[..., None]; return np.where(ver_, 0, -.001 + .0052 * pt_), tom(np.where(ver_[..., None], t.lin(PLUMA) * (.7 + .3 * np.abs(np.sin(a * 6)))[..., None], c))
        return r_
    L_ = 'flores'; Mf = lambda x, y, z, s, ry, rx: T4(x, y, z, s=s) @ mat(rot_y(ry) @ rot_z(-PI / 2 + rx)); O.add(L_, 'flor-a', f.torno(P, 260, cempo('#e2731c', '#f4c04a')), f.torno_leve(C, 9, quina=70), [Mf(.128, .052, -.004, 1.10, .0, .30), Mf(.088, .034, -.062, .95, .85, .1), Mf(.092, .034, .058, .98, -.75, .1), Mf(.066, .078, .024, .86, -.35, .95)], gaiola=.006, peso=2.0); O.add(L_, 'flor-b', f.torno(P, 260, cempo('#c23a45', '#f2cfb8')), f.torno_leve(C, 9, quina=70), [Mf(.140, .030, .038, .84, -.35, .0), Mf(.076, .074, -.032, .92, .5, .85), Mf(.136, .027, -.042, .78, .35, .0)], gaiola=.006, peso=2.0)
    def folha_(U, a): return .0012 * np.abs(np.sin(U * 260)), tom(np.tile(t.lin(PLUMA2), (len(U), 1)) * (.6 + .4 * np.abs(np.sin(U * 260 + np.abs(a - .5) * 9)))[:, None])
    fo = lambda x, y, z, r, i: T4(x, y, z, r, rz=i) @ np.diag([1, .22, 1, 1]); tubo(O, L_, 'folha', [(0, 0, 0), (.050, .01, 0), (.105, -.02, 0)], [.004, .017, .024, .015, .001], 4, 4, folha_, [fo(.035, .030, -.030, .75, .05), fo(.035, .030, .030, -.75, .05), fo(.03, .062, .0, .15, .75), fo(.050, .018, .0, 1.15, -.02), fo(.050, .018, .0, -1.15, -.02)], gaiola=.004)
    tubo(O, L_, 'haste', [(-.165, .020, 0), (-.06, .022, 0), (.05, .034, 0), (.10, .042, 0)], [.0165, .0150, .0190, .0270], 9, 4, lambda U, a: (lambda h, m_: (h, m_))(*feixe(cada=.045, fios=(VERM, OCRE), k=11, base='#7d9a4e')(U, a)), gaiola=.005)
    return O.grava(tam)


@feito
def festa_barro(tam=TAM):
    O, m, d = assado('festa_barro', lambda: _barro(tam)); T = t.Tela(m, d); acaba(O, T, m, .46, .14); fecha(T, None, sujo=.55, quina=.25); mo_ = O.modelos()
    anc = {'jarros-pe': dict(boca1=(0, .992, -.035), boca2=(-.395, .815, .045), boca3=(.395, .77, .035)), 'braseirinho': dict(fogo=(0, .145, 0), apoio1=(0, .195, 0, .17, .17)), 'taca': dict(boca=(0, .200, 0)), 'prato': dict(apoio1=(0, .058, 0, .14, .14)), 'jarra': dict(boca=(0, .240, 0)), 'cabaca': dict(apoio1=(0, .012, 0, .07, .07)), 'flores': dict(mao=(-.10, .021, 0))}; guarda('festa_barro', dict(festa_barro=dict(t=T.fim())), {k: dict(lods=f.lods(v), anc=anc[k]) for k, v in mo_.items()})


if __name__ == '__main__': A.main()
