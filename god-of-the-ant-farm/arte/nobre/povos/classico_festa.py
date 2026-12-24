# classico_festa: the feast of the first cities — the wall of a thousand cups (its red posts that taper downward, six rows of plastered
# boards with the running spiral along their fronts), the three-legged tables, the folding stools, the gypsum sideboard with its two wells, the
# musician's dais, the pottery (the tall cup, the plain cone, the beaked jug, the bull's head, the dish), and what a house of theirs sits, eats
# and weaves on. Each empty: what stands on them is another's to lay (planos/vitrine.md §3, the group «corte»).
#   NOBRE_RASCUNHO=/tmp/x VENV/bin/python arte/nobre/povos/classico_festa.py festa_tacas [festa_mesa festa_casa festa_barro] [ver] [tinta] [tam=512]
#   … pacote      writes js/nobre-classico-corte.js («mais»: only its list of the group's other files)
# The shape is sculpted plain — steps, curves, joints —; all that is drawn (the paint and the hand's breadth of relief under it) is a sheet in
# metres made with the hall's own brushes (classico_plano.py), read by the place on the piece, never by the uv: sharp at the picture's own size.
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(AQUI), AQUI]
TAM = next((int(a[4:]) for a in sys.argv if a.startswith('tam=')), 1024); sys.argv = [a for a in sys.argv if not a.startswith('tam=')]
import forma as f, tinta as t, motivos as mo, classico_plano as cp
from classico_plano import (Tela, Folha, M, forma, discos_, barra, fio, of, borra, curva, fita, lirio, touceira, papiro, andorinha, folha_doce, poe_oval,
                            VERM, CREME, AZUL, OCRE, PRETO, GESSO, ROSA, VERDE)
from afresco import Mural
from atelie import Atelie
from scipy import ndimage as nd
from forma import Peca, TAU, mat, rot_x, rot_y, rot_z, v3

A = Atelie('classico', grupo='corte', herois=('festa_tacas',), Q=dict(festa_tacas=dict(a=80, n=70, o=66), festa_mesa=dict(a=78, n=66, o=62), festa_casa=dict(a=68, n=54, o=54), festa_barro=dict(a=78, n=56, o=58)), relevo=dict(festa_tacas=.4, festa_mesa=.45, festa_casa=.5, festa_barro=.5))
feito, assado, guarda = A.feito, A.assado, A.guarda
PI = math.pi; F32 = np.float32; I4 = np.eye(4); P_ = f.passo; S2 = (1, -1); EX, EZ = np.diag([-1., 1, 1, 1]), np.diag([1., 1, -1, 1])
CAL, CAL2, MEL, CEU, CASTANHO, OSSO = '#f1e6cc', '#f3ead6', '#e0a446', '#7fa9b8', '#5a2a1c', '#e9dcbd'   # (the lime, the thread of the spirals, honey ochre, a thin blue, the pot's dark slip, a pale clay)
at = lambda x=0, y=0, z=0, r=0., rx=0., rz=0.: mat(rot_y(r) @ rot_x(rx) @ rot_z(rz), (x, y, z))


# ------------------------------ the bench ------------------------------
class Obra:
    """The pieces of one set: each with its name (the painter calls it by it), its models and where it stands in each; longe — how it goes to
    the far level: 'caixa' (a whole box in its place), 'igual', 'nada' (dropped), a mesh of the light one's own points, or None (thinned)."""
    def __init__(s): s.p, s.de, s.id, s.lg = [], {}, {}, {}
    def __iter__(s): return iter(s.p)
    def add(s, modelos, nome, al, lv, vezes=None, longe=None, **q):
        modelos = modelos if isinstance(modelos, dict) else {modelos: vezes or [I4]}; m0 = next(iter(modelos)); p = Peca(nome, al, lv, [np.asarray(v, float) for v in modelos[m0]], id=len(s.p) + 1, modelo=q.pop('sombra_de', m0), **{**dict(gaiola=.010), **q}); s.p.append(p); s.id[nome] = p.id
        if isinstance(longe, f.Malha): p.de_longe(longe)
        else: s.lg[p.id] = longe
        for m, v in modelos.items(): s.de.setdefault(m, []).append((len(s.p) - 1, [np.asarray(x, float) for x in v]))
        return p
    def caixa(s, modelos, nome, w, h, d, vezes=None, r=.004, biz=.003, faces='xXyYzZ', passo=.006, em=None, segue=(0, 0, 0), **q):
        """A board, its middle at the origin (em: moved there), its edges eased; segue: how much longer the sculpted one runs, where another goes on from it."""
        al, lv, lo = f.caixa_alta(w + segue[0], h + segue[1], d + segue[2], r, passo, None, 400), f.caixa(w, h, d, biz, faces=faces), f.caixa(w, h, d, 0, faces=faces)
        if em is not None: al, lv, lo = al.move(em), lv.move(em), lo.move(em)
        return s.add(modelos, nome, al, lv, vezes, longe=q.pop('longe', lo), **q)
    def grava(s, tam, longe=.45, perto=.022):
        n = {m: sum(len(s.p[i].leve.tri()) * len(v) for i, v in l) for m, l in s.de.items()}; print('  triângulos', n, flush=True); d = f.empacota(s.p, tam, 4); print('  densidade %.0f' % d, flush=True); return s, f.grava(s.p, tam, (), ao_longe=longe, ao_perto=perto), d
    def lods(s, modelo, frac=.235, limpa=0):
        """Both levels: the far one of whole boxes where the piece is made of boards, thinned only where it is one round thing."""
        a = f.junta([s.p[i].leve.move(M_) for i, v in s.de[modelo] for M_ in v]); a = f.Malha(a.V, a.tri(), uv=a.uv, N=a.N); b, resto = [], []
        for i, v in s.de[modelo]:
            p = s.p[i]; lg = s.lg.get(p.id)
            if p.longe is not None: b += [p.longe.move(M_) for M_ in v]
            elif isinstance(lg, str) and lg == 'igual': b += [p.leve.move(M_) for M_ in v]
            elif lg is None: resto += [p.leve.move(M_) for M_ in v]
        b = [q if q.N is not None else f.fecha_normais(q, 50) for q in b]; n = sum(len(q.tri()) for q in b)
        if resto: r = f.junta(resto); b.append(f.fecha_normais(f.decima(f.Malha(r.V, r.tri(), uv=r.uv), max(60, int(len(a.F) * frac) - n), uv='mantem'), 70))
        b = f.junta(b); return [(a.V, a.N, a.uv, a.F), (b.V, b.N, b.uv, b.tri())]


class Mao(t.Tela):
    """The painter's canvas, that takes a piece by its name."""
    def __init__(s, O, m, d): super().__init__(m, d); s.O = O
    def de(s, *nomes): return np.isin(s.ids, [s.O.id[n] for n in nomes])
    def cola(s, nome, F, xy, onde=None, luz=1.0, rug=None):
        """The sheet F laid on a piece: xy(P, N) → where on it, metres."""
        m = s.de(nome); P, N = s.P[m], s.NO[m]
        if onde is not None: q = onde(P, N); m[m] = q; P, N = P[q], N[q]
        if not len(P): return s
        x, y = xy(P, N); g = getattr(F, '_lida', None); k = .42 * F.px / s.dens
        if g is None: b = lambda a: nd.gaussian_filter(a, (k, k) + (0,) * (a.ndim - 2)) if k > .45 else a; g = F._lida = (b(F.c), F.r, F.m, b(F.z))
        X = np.asarray(x, F32) * F.px - .5; Y = np.clip((F.h - np.asarray(y, F32)) * F.py - .5, 0, F.ny - 1); X = np.mod(X, F.nx) if F.em_x else np.clip(X, 0, F.nx - 1); q = lambda I: nd.map_coordinates(I, [Y, X], order=1, mode='grid-wrap' if F.em_x else 'nearest')
        s.cor[m] = np.stack([q(g[0][..., j]) for j in range(3)], -1) * luz; s.rug[m] = q(g[1]) if rug is None else rug; s.met[m] = q(np.asarray(g[2], F32)) > .5; s.alt[m] = q(g[3]); return s
    def pinta(s, cor, *nomes, rug=.62, gasto=.12, sob='#d8c7a2', seed=0, onde=None):
        """Earth paint on whole pieces (onde(P, N) a part of them)."""
        m = s.de(*nomes).astype(F32); m = m if onde is None else m * onde(s.P, s.NO); return s.poe(t.tinta_terra(s, cor, rug, gasto, sob, seed), m)
    def cal(s, *nomes, cor=CAL, rug=.60, seed=0): return s.pinta(cor, *nomes, rug=rug, gasto=.06, sob='#e2d2ae', seed=seed)
    def pau(s, eixo, *nomes, clara='#9a6338', escura='#5a3018', rug=.44): return s.poe(t.madeira(s, eixo, clara, escura, .0075, rug), s.de(*nomes).astype(F32))
    def fecha(s, sujo=.45, quina=.22, ao=.8, cor='#2a1a10'):
        s.suja(cor, sujo, .08); s.gasta(quina, 1.25); s.cor = teto(s.cor); return s.fim(ao=ao)


def teto(c, m=.80): return c / np.maximum(1, c.max(-1, keepdims=True) / m)   # (no colour brighter than plaster by a fire — and none that loses its warmth on the way down)
def folha(w, h, ppm, cor=CAL, em_x=False, seed=1, asp=.62): F = Mural(w, h, ppm, cor, 2, seed, em_x, False); F.r[:] = asp; return F
def velha(F, k=.10, trincas=.25): F.mao(.0002); F.gasta('#6d5f4c', .30, .10); F.c = teto(F.c); F.z -= np.median(F.z); return F


# ------------------------------ what these people draw everywhere ------------------------------
def corrida(F, y0, y1, fundo=AZUL, linha=CAL2, cantos=VERM, olho=1, alto=1.0, n=None):
    """The running spiral in low relief between two heights (the hall's own thread: classico_plano.espiral)."""
    h = y1 - y0; n = n or max(1, round(F.w / (h * 1.034))); u = F.w / n; F.pinta(F.faixa(y0, y1), fundo, .97, .60); e = M(F, mo.espirais, F.w, y0 + .02 * h, y1 - .02 * h, n, .092 * h, 1.45); T_ = lambda x, s, y: [(x - .17 * h * s, y), (x + .17 * h * s, y), (x, y + (.27 * h if y < (y0 + y1) / 2 else -.27 * h))]
    if cantos: k = forma(F, *[T_(i * u, 1, y) for i in range(0, n + 1) for y in (y0, y1)]) * (1 - np.clip(borra(e, .02 * h * F.px, F.em_x) * 3, 0, 1)); F.poe(k, .0010 * alto, 'redondo', .06 * h, 'soma'); F.pinta(k, cantos, .97, .6)
    F.poe(e, .0022 * alto, 'cordao', .04 * h, 'soma'); F.pinta(e, linha, .98, .5); o = discos_(F, [((i + .5) * u, (y0 + y1) / 2, .085 * h) for i in range(-1, n + 1)]); F.poe(o, .0022 * alto, 'redondo', .07 * h, 'soma'); F.pinta(o, OCRE, 1, .5); return F


def fitas(F, *l):
    """Flat bands: (y0, y1, colour) …"""
    for a, b, c in l: F.pinta(F.faixa(a, b), c, .97, .6)
    return F


def onda(F, y, amp, passo_, f0=0.):
    """A rolling edge: where the sheet is below it (0..1)."""
    X = (np.arange(F.nx) + .5) / F.px; Y = ((F.ny - np.arange(F.ny) - .5) / F.py)[:, None]; L = y + amp * np.sin(TAU * X / passo_ + f0) + amp * .35 * np.sin(2 * TAU * X / passo_ + f0 * 1.7 + .6); return L, lambda a, b: np.clip(np.minimum(Y - (L + a), (L + b) - Y) * F.py + .5, 0, 1).astype(F32)


def terra(F, y, amp, passo_, cor, f0=0., k=1.0):
    """The rolling country of the hall's walls, small: a colour under a wavy edge, and the edge's three lines."""
    _, q = onda(F, y, amp, passo_, f0); F.pinta(q(-9, 0), cor, .95, .66); F.pinta(q(-.005 * k, .005 * k), CAL2, 1, .6); F.pinta(q(-.0012 * k, .0022 * k), PRETO, .9, .6); F.pinta(q(-.0125 * k, -.0085 * k), VERM if cor != VERM else CAL2, .9, .6); F.poe(q(-9, 0), .0006, 'redondo', .004, 'soma'); return F


def rosa(T, x, y, R, c1=CAL2, c2=OCRE, fundo=None, n=8, g=0., linha=None):
    """A flat rosette of round petals."""
    if fundo: T.d(x, y, R * 1.10, fundo, linha or T.linha, R * .09)
    for i in range(n): a = g + TAU * i / n; T.f(poe_oval(x + math.cos(a) * R * .60, y + math.sin(a) * R * .60, R * .38, R * min(.27, 1.55 / n), a), c1, linha or T.linha, R * .06)
    T.d(x, y, R * .27, c2, linha or T.linha, R * .07); T.d(x, y, R * .10, VERM, None)


def murta(T, L, passo_, tam, seed=1, bagas=1, haste='#5a6b3f', cores=('#6f8a5a', '#8aa069')):
    """A sprig of myrtle along a line: pairs of small pointed leaves, a red berry here and there."""
    L = np.asarray(L, float); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]); r = np.random.default_rng(seed + 9); T.l(L, max(tam * .10, .0012), haste); n = max(2, int(s[-1] / passo_))
    for i in range(1, n + 1):
        q = s[-1] * i / n; p = np.array([np.interp(q, s, L[:, 0]), np.interp(q, s, L[:, 1])]); d = np.array([np.interp(min(q + 1e-3, s[-1]), s, L[:, k]) - np.interp(min(q, s[-1]) - 1e-3, s, L[:, k]) for k in (0, 1)]); a = math.atan2(d[1], d[0])
        for sd in ((1, -1) if i < n else (0,)):
            b = a + sd * (.78 + .12 * r.normal()); e = tam * (1 - .25 * abs(sd) * (i % 2) * .5) * (1 + .08 * r.normal()); T.f(mo.poe(curva([(0, 0), (.42, .17), (1, 0), (.42, -.17)], 8, True), *p, b, e), cores[(i + (sd > 0)) % 2], '#33452f', tam * .055); T.l(mo.poe([(.12, 0), (.86, 0)], *p, b, e), tam * .035, '#c6d0a4')
        if bagas and i % 3 == 1: b = a + PI / 2 * (1 if i % 2 else -1); T.d(p[0] + math.cos(b) * tam * .42, p[1] + math.sin(b) * tam * .42, tam * .13, VERM, PRETO, tam * .04)


# ============================== THE WALL OF A THOUSAND CUPS (2.4 × 0.35 × 2.1) ==============================
W_, D_, H_ = 2.40, .35, 2.10; VAO = (.340, .300, .270, .240, .220, .200); TB = .045; Y0 = .100; YP = [Y0 + sum(VAO[:i]) + TB * i for i in range(7)]; YC = YP[6] - TB   # (the six rows, the greatest pots at the foot; the boards' tops; where the cornice begins)
LB = .72; XB = (-.770, 0., .770); XP = (-1.165, -.385, .385, 1.165); ZF = -.170   # (a bay's breadth, the bays' middles, the posts, the plastered back)
HCR = .105; CRISTA = lambda x: .046 + .016 * np.cos(TAU * x / .48) + .040 * np.exp(-(x / .125) ** 2) - .030 * P_(1.10, 1.20, np.abs(x))


def _crista():
    """The crest's right half (the left is it, mirrored): one section — a gilt cord along the edge — drawn under the rolling line."""
    S_ = [(.0225, None), (.0225, .0115), (.0250, .0085), (.0262, .0055), (.0245, .0020), (.0190, 0), (-.0190, 0), (-.0230, .004), (-.0230, None)]
    def g(X, sec): h = CRISTA(X); return np.stack([np.stack([X, 0 * X if d is None else np.maximum(h - d, .001), 0 * X + z], -1) for z, d in sec], 1)
    def m(X, sec): P = g(X, sec); l = np.concatenate([[0], np.cumsum([math.hypot(a[0] - b[0], .034 if None in (a[1], b[1]) else a[1] - b[1]) for a, b in zip(sec[1:], sec[:-1])])]); U, V = np.meshgrid(X, l, indexing='ij'); q = f.grade(P, uv=np.stack([U, V], -1)); n = len(sec); k = q.normais()[n * (len(X) // 2) + 5 * (n - 1) // 8 - 0]; q.F = q.tri()[:, ::-1] if k[1] < 0 else q.tri(); return q
    xl = np.concatenate([np.linspace(0, .30, 11), np.linspace(.30, 1.10, 15)[1:], [1.135, 1.165, 1.196]]); lv = f.fecha_normais(m(xl, S_), 50); c = np.abs(lv.V[:, 0]) < 1e-9; lv.N[c, 0] = 0; lv.N = lv.N / np.linalg.norm(lv.N, axis=1, keepdims=True); fino = [S_[0]] + [(float(a), float(b)) for a, b in f.suave([(.0225, .0115), (.0250, .0085), (.0262, .0055), (.0245, .0020), (.0190, 0)], 13)] + S_[6:]
    b = m(np.array([1.196, 1.1961]), S_).V[:len(S_)]; tp = f.Malha(np.concatenate([b, [[1.196, .004, 0]]]), [[a, a + 1, len(S_)] for a in range(len(S_) - 1)], uv=np.concatenate([b[:, [2, 1]] + [1.3, 0], [[1.3, .004]]])); tp.F = tp.F if tp.normais()[0][0] > 0 else tp.F[:, ::-1]; return f.junta(m(np.linspace(-.02, 1.196, 500), fino), tp), f.junta(lv, f.fecha_normais(tp, 60))


def _tacas(tam):
    O = Obra(); m = 'parede-tacas'; bd = D_ - .035   # (the boards stop short of the posts' faces: the reds stand out before them)
    O.caixa(m, 'rodape', W_ / 3, Y0, D_, [at(x, Y0 / 2, 0) for x in (.8, 0, -.8)], faces='Z', biz=0, r=.004, peso=.95, segue=(.03, 0, 0)); O.caixa(m, 'soco', W_ - .001, Y0 - .001, D_ - .001, em=at(0, Y0 / 2, 0), faces='xXY', biz=0, r=.004, peso=.40)
    for i, h in enumerate(VAO): O.caixa(m, 'fundo%d' % i, LB, h, .01, [at(x, YP[i] + h / 2, ZF) for x in XB], faces='Z', biz=0, peso=1.0, gaiola=.004)
    fr = lambda i, z: [at(x, YP[i] - TB / 2, z) for x in XB]; zt = -D_ / 2; O.caixa(m, 'tabua', LB, TB, bd - .010, [M_ for i in range(1, 6) for M_ in fr(i, zt + (bd - .010) / 2)], faces='yY', biz=0, peso=.50)
    for n, k in (('a', (1, 3, 5)), ('b', (2, 4))): O.caixa(m, 'frente-' + n, LB, TB, .012, [M_ for i in k for M_ in fr(i, zt + bd - .005)], faces='yYZ', r=.005, biz=.0045, passo=.004, peso=2.3)   # (their fronts, with the thread, a picture of their own)
    O.caixa(m, 'teto', LB, .01, bd, [at(x, YC + .005, bd / 2 - D_ / 2) for x in XB], faces='y', biz=0, peso=.5)
    hp = YC - Y0; O.caixa(m, 'meia', .050, hp, .29, [at(x, Y0 + hp / 2, .29 / 2 - D_ / 2) for x in XP[1:3]], faces='xX', biz=0, peso=.42); O.caixa(m, 'cabo', .070, hp, .315, [at(XP[3], Y0 + hp / 2, .315 / 2 - D_ / 2), at(XP[0], Y0 + hp / 2, .315 / 2 - D_ / 2) @ EX], faces='xXZ', biz=.004, r=.005, peso=.62)
    # the post, turned: a stone foot, the red shaft that grows upward, the hanging collar, the black cushion, the blue slab
    P, C = f.perfil(('p', .0008, Y0), ('p', .0365, Y0), ('r', .0360, Y0 + .026, .4, 3), ('p', .0265, Y0 + .030), ('p', .0265, Y0 + .040), ('p', .0350, YC - .108), ('r', .0350, YC - .094, .5, 3), ('p', .0335, YC - .092), ('p', .0345, YC - .076), ('c', .0390, YC - .066, .25, 2), ('r', .0390, YC - .030, .42, 5), ('p', .0370, YC - .028), h=.0012)
    O.add(m, 'coluna', f.torno(P, 160), f.torno_leve(C, 20), [at(x, 0, .132) for x in XP], gaiola=.005, peso=.95); O.caixa(m, 'abaco', .084, .029, .078, [at(x, YC - .0145, .134) for x in XP], faces='xXyYzZ', biz=.003, r=.003, passo=.003, peso=.9)
    CW = (W_ - .02) / 3; O.caixa(m, 'cornija', CW, .088, .02, [at(x * CW, YC + .044, D_ / 2 - .025) for x in (0, 1, -1)], faces='yZ', biz=0, r=.004, peso=1.55, segue=(.03, 0, 0)); O.caixa(m, 'cornija-lado', .02, .088, D_ - .016, [at(1.18, YC + .044, -.0075), at(-1.18, YC + .044, -.0075, PI)], faces='yXz', biz=0, r=.004, peso=1.2, segue=(0, 0, .03)); O.caixa(m, 'cornija-tras', W_ - .02, .088, .02, em=at(0, YC + .044, -.165), faces='z', biz=0, peso=.2); O.caixa(m, 'laje', W_, .020, D_, em=at(0, YC + .098, 0), faces='xXyYZ', biz=.005, r=.007, peso=.40)
    al, lv = _crista(); M_ = at(0, YC + .106, .125); O.add(m, 'crista', al.move(M_), lv.move(M_), [I4, EX], longe=None, gaiola=.008, peso=1.3)
    O.caixa(m, 'costas', W_ - .04, YC, .01, em=at(0, YC / 2, -.170), faces='z', biz=0, peso=.12, sombra=False); return O.grava(tam)


def d_fundo(i, dens):
    """The plaster behind a row, blue, honey and rose by turns — a pale cup stands out on each —, a small rolling country at its foot; over it a festoon of myrtle, or lilies, or swallows."""
    h = VAO[i]; F = folha(LB, h, dens * 1.4, ('#a3c9d2', '#f3d391', '#efb692')[i % 3], seed=20 + i); T = Tela(F, '#4c5a38', .0013); terra(F, h * (.24, .20, .23, .20, .22, .20)[i], h * .045, LB / (2, 1.5, 2.5, 2, 1.5, 2.5)[i], ('#f3e3bb', '#d98f70', '#f3e3bb')[i % 3], i * 1.3, .8); r = np.random.default_rng(i)
    if i in (0, 3, 5):   # the festoon, hung from three studs
        for s in S2: a, b = np.array([s * .355 + LB / 2, h - .012]), np.array([LB / 2, h - .016]); L = np.stack([np.linspace(a[0], b[0], 40), np.linspace(a[1], b[1], 40) - (.115, .1, .1, .080, .1, .062)[i] * np.sin(np.linspace(1e-6, PI - 1e-6, 40)) ** .8 * .9], 1); murta(T, L, .017, (.030, .03, .03, .024, .02, .021)[i], i * 3 + s)
        for x in (0, .5, 1): T.d(np.clip(x * LB, .012, LB - .012), h - .014, .0085, OCRE, PRETO, .0016)
    elif i in (1, 4):    # lilies, three clumps
        for j, x in enumerate((.13, .36, .59)): touceira(T, x, h * .13, h * (.80, .74, .80)[j], 1 if i == 4 else 2, VERM if j % 2 == 0 else AZUL, '#7d9460', seed=i * 7 + j, botoes=1)
    else:
        for x, y, g, v in ((.15, .70, .25, 0), (.40, .56, -.12, 0), (.60, .74, .20, 1)): andorinha(T, x * LB / .72, y * h, .046, g, bool(v))
        for k in range(9): T.d(.05 + k * .078, h * (.90 + .03 * (k % 2)), .0035, VERM if k % 2 else AZUL, None)
    T.assenta(vario=.10, treme=.0008, grosso=.00012, seed=i); return velha(F)


def d_frente(dens, k):
    F = folha(LB, TB, dens * 1.5, CAL, seed=31 + k, asp=.55); a, b = ((AZUL, VERM), (VERM, AZUL))[k]; corrida(F, .0065, TB - .0065, a, CAL2, OCRE if k else VERM, n=18); fitas(F, (0, .0045, CAL2), (TB - .0045, TB, CAL2), (.0045, .0065, PRETO), (TB - .0065, TB - .0045, PRETO)); return velha(F)


def d_cabo(dens):
    """The wall's two cheeks: a tall panel, a sprig of myrtle climbing it, a bird on the wing."""
    w, h = .315, YC - Y0; F = folha(w, h, dens * 1.2, CAL, seed=41); fitas(F, (0, .012, VERM), (h - .012, h, VERM)); X = (np.arange(F.nx) + .5) / F.px; b = lambda a, c, cor: F.pinta(np.broadcast_to((np.clip(np.minimum(X - a, c - X) * F.px + .5, 0, 1))[None], F.z.shape).astype(F32), cor, .97, .6); [b(*q) for q in ((0, .012, VERM), (w - .012, w, VERM), (.018, .022, AZUL), (w - .022, w - .018, AZUL))]; F.pinta(F.faixa(0, .012), VERM, .97); F.pinta(F.faixa(h - .012, h), VERM, .97)
    terra(F, .30, .022, w, MEL, .5); terra(F, .16, .016, w / 1.5, CEU, 2.1); T = Tela(F, larg=.0022); L = curva([(.16, .10), (.13, .40), (.19, .70), (.12, 1.00), (.18, 1.30), (.15, 1.62)], 30); murta(T, L, .048, .066, 5)
    for p, a, g in (((.150, .55), .11, .55), ((.155, .92), .10, 2.6), ((.150, 1.18), .10, .55)): e = np.array(p) + a * np.array([math.cos(g), math.sin(g)]); murta(T, curva([p, (np.array(p) + e) / 2 + [0, .012], e], 10), .030, .046, int(p[1] * 9))
    andorinha(T, .215, 1.50, .055, .3); andorinha(T, .09, .80, .045, -.2, True); T.assenta(vario=.10, treme=.001, seed=3); return velha(F)


def d_coluna(dens):
    h = YC; w = TAU * .039; F = folha(w, h, dens * 1.3, VERM, True, 45, .46); fitas(F, (0, Y0 + .029, GESSO)); y1 = YC - .108
    e = forma(F, *[[(i * w / 14, Y0 + .001), (i * w / 14 + .006, Y0 + .001), (i * w / 14 + .012, Y0 + .028), (i * w / 14 + .006, Y0 + .028)] for i in range(14)]); F.pinta(e, '#8d5a45', .9)
    for y in (Y0 + .031, Y0 + .070, .82, y1 - .062): fitas(F, (y, y + .004, OCRE), (y + .004, y + .030, AZUL), (y + .030, y + .034, OCRE)); q = discos_(F, [((i + .5) * w / 10, y + .017, .0065) for i in range(10)]); F.poe(q, .0010, 'redondo', .004, 'soma'); F.pinta(q, CAL2, 1)
    fitas(F, (y1, y1 + .014, OCRE), (y1 + .014, YC - .074, AZUL), (YC - .074, YC - .064, OCRE), (YC - .064, YC, '#2a2422')); g = F.faixa(YC - .076, YC - .064); of.ouro(F, g); g = F.faixa(y1, y1 + .014); of.ouro(F, g)
    fo = forma(F, *[curva([(x - .011, YC - .078), (x - .009, YC - .086), (x, YC - .0935), (x + .009, YC - .086), (x + .011, YC - .078)], 6, True) for x in (np.arange(10) + .5) * w / 10]); F.pinta(fo, CAL2, 1); F.r = np.where(F.m > .5, .34, F.r); return velha(F)


def d_cornija(dens):
    F = folha((W_ - .02) / 3, .088, dens * 1.8, CAL, True, 51, .55); corrida(F, .012, .076, AZUL, CAL2, VERM, alto=1.3); fitas(F, (0, .009, VERM), (.079, .088, VERM), (.009, .012, PRETO), (.076, .079, PRETO)); return velha(F)


def d_crista(dens):
    F = folha(W_, HCR, dens * 1.3, CAL, False, 53, .5); x = np.linspace(-W_ / 2 + .004, W_ / 2 - .004, 700); m = forma(F, np.concatenate([np.stack([x, np.maximum(CRISTA(x), .002)], 1), [(W_ / 2 - .004, 0), (-W_ / 2 + .004, 0)]]) + [W_ / 2, 0]); Y = np.broadcast_to(((F.ny - np.arange(F.ny) - .5) / F.py)[:, None], F.z.shape); xs = (np.arange(F.nx) + .5) / F.px - W_ / 2; cu = CRISTA(xs); D = (cu[None] - Y) / np.sqrt(1 + np.gradient(cu, 1 / F.px)[None] ** 2); dn = lambda a, b: np.clip(np.minimum(D - a, b - D) * F.px + .5, 0, 1) * m
    F.pinta(dn(.0115, 9), VERM, .97, .6); F.pinta(dn(.0100, .0122), PRETO, .95); T = Tela(F, larg=.0014); [rosa(T, W_ / 2 + s * .48 * k, .027, .0165, CAL2, OCRE, AZUL, 8) for k in (1, 2) for s in S2]; [T.f(mo.poe(curva([(0, .5), (.35, 0), (0, -.5), (-.35, 0)], 6, True), W_ / 2 + s * .24 * k, .0165, 0, .016), OCRE, True) for k in (1, 3) for s in S2]
    lirio(T, W_ / 2, .004, .072, 0, CAL2, OCRE, seed=1); T.assenta(vario=.08, treme=.0004); g = dn(-.004, .0098); of.ouro(F, g); F.r = np.where(F.m > .5, .32, F.r); return velha(F)


@feito
def festa_tacas(tam=TAM):
    O, m, d = assado('festa_tacas', lambda: _tacas(tam)); T = Mao(O, m, d); T.cal('soco', 'cornija-tras', 'rodape', 'teto', 'meia', 'cabo', 'laje', 'costas', 'tabua', 'frente-a', 'frente-b'); T.poe(t.marmore(T, '#e8ddc8', '#a98d6c', .30, .45, .36, .4, 3, .06), T.de('soco', 'rodape', 'laje').astype(F32))
    T.pinta('#efe0bf', 'tabua', rug=.5, onde=lambda P, N: (N[..., 1] > .6).astype(F32))
    F = folha(W_, Y0, d * 1.3, GESSO, False, 61, .5); n = 42; u = W_ / n; F.pinta(F.faixa(.030, .076), VERM, .97); q = forma(F, *[[(i * u, .030), (i * u + u * .30, .030), (i * u + u * .72, .076), (i * u + u * .42, .076)] for i in range(-1, n + 1)]); F.pinta(q, CAL2, 1); q = forma(F, *[[(i * u + u * .50, .030), (i * u + u * .58, .030), (i * u + u, .076), (i * u + u * .92, .076)] for i in range(-1, n + 1)]); F.pinta(q, AZUL, 1); fitas(F, (0, .026, '#8a7a68'), (.027, .030, PRETO), (.076, .079, PRETO)); velha(F); T.cola('rodape', F, lambda P, N: (P[:, 0] + .4, P[:, 1] + Y0 / 2)); T.cola('soco', F, lambda P, N: (P[:, 2] + D_ / 2, P[:, 1]), lambda P, N: np.abs(N[:, 0]) > .7)
    for i in range(6): T.cola('fundo%d' % i, d_fundo(i, d), lambda P, N, h=VAO[i]: (P[:, 0] - XB[0] * 0 + LB / 2, P[:, 1] + h / 2))
    for k, n in enumerate(('frente-a', 'frente-b')): T.cola(n, d_frente(d, k), lambda P, N: (P[:, 0] + LB / 2, P[:, 1] + TB / 2), lambda P, N: N[:, 2] > .7)
    hp = YC - Y0; T.cola('cabo', d_cabo(d), lambda P, N: (P[:, 2] + .1575, P[:, 1] + hp / 2), lambda P, N: N[:, 0] > .7); T.pinta(VERM, 'cabo', onde=lambda P, N: (N[..., 2] > .7).astype(F32))
    T.cola('coluna', d_coluna(d), lambda P, N: (np.mod(np.arctan2(P[:, 0], P[:, 2]), TAU) * .039, P[:, 1])); T.poe(t.tinta_terra(T, AZUL, .5, .12), T.de('abaco').astype(F32)); Fc = d_cornija(d); T.cola('cornija', Fc, lambda P, N: (P[:, 0] + Fc.w / 2, P[:, 1] + .044), lambda P, N: N[:, 2] > .7); T.cola('cornija-lado', Fc, lambda P, N: (P[:, 2] + 1, P[:, 1] + .044), lambda P, N: N[:, 0] > .7)
    T.pinta(OCRE, 'crista', rug=.5); T.cola('crista', d_crista(d), lambda P, N: (P[:, 0] + W_ / 2, P[:, 1] - YC - .106), lambda P, N: P[:, 2] > .125 + .0192); a, n, o = T.fecha(.26, .18, ao=.5)
    q = T.de(*['fundo%d' % i for i in range(6)], 'meia', 'tabua', 'teto'); a[q] = teto(a[q] * F32((1.24, 1.24, 1.22))); o[q, 0] = .45 + .55 * o[q, 0]   # (the light that the lime gives back within a niche: the wall is the lightest thing of the room)
    anc = {'nicho%d' % (i * 3 + j + 1): (x, YP[i], .0, LB - .02, VAO[i] - .01, .28) for i in range(6) for j, x in enumerate(XB)}; anc.update({'fila%d' % (i + 1): (0, YP[i], .0, W_ - .20, .28) for i in range(6)}); guarda('festa_tacas', dict(festa_tacas=dict(t=(a, n, o))), {'parede-tacas': dict(lods=O.lods('parede-tacas'), anc=anc)})



# ============================== THE TABLES, THE STOOLS, THE SIDEBOARD, THE MUSICIAN'S DAIS ==============================
def tubo(O, modelos, nome, C, r, lado=10, n=8, vezes=None, k=90, up=None, achata=1.0, capa=True, **q):
    """A rod along C (r a number or one a point), its uv metres along and round."""
    C = np.asarray(C, float); C = f.suave(C, k) if len(C) > 2 else f.reparte(C, k); e = np.interp(np.linspace(0, 1, k), np.linspace(0, 1, np.size(r)), np.ravel(r)); up = v3(*(up or (0, 0, 1))); al = f.varre(f.redonda(40, 1, achata), C, escala=e, up=up); i = np.round(np.linspace(0, k - 1, n + 1)).astype(int); R0 = e.max(); L = np.linalg.norm(np.diff(C, axis=0), axis=1).sum(); T_, N, B = (x[i] for x in f.quadros(C, up)); s_ = np.concatenate([f.redonda(lado, 1, achata), [[1, 0]]])
    Q = C[i][:, None] + (N[:, None] * s_[None, :, :1] + B[:, None] * s_[None, :, 1:]) * (e[i][:, None, None] + .0004); Ug, Vg = np.meshgrid(i / (k - 1) * L, np.arange(lado + 1) / lado * TAU * R0, indexing='ij'); lv = f.grade(Q, uv=np.stack([Ug, Vg], -1), vira=True); caps = []
    for j, sg in ((0, -1), (-1, 1)) if capa else ():
        c_ = f.Malha(np.concatenate([Q[j, :-1], C[i][[j]]]), [[a, (a + 1) % lado, lado] for a in range(lado)], uv=np.concatenate([s_[:-1] * e[i][j], [[0, 0]]]) + [L + 2 * R0 + (3 * R0 if j else 0), R0]); c_.F = c_.F[:, ::-1] if c_.normais()[-1] @ T_[j] * sg < 0 else c_.F; caps.append(c_)
    m0 = (lado + 1) * (n // 2); lv.F = lv.F[:, ::-1] if lv.normais()[m0] @ (lv.V[m0] - C[i][n // 2]) < 0 else lv.F
    if al.normais()[40 * (k // 2)] @ (al.V[40 * (k // 2)] - C[k // 2]) < 0: al.F = al.tri()[:, ::-1]
    return O.add(modelos, nome, al, f.fecha_normais(f.junta(lv, *caps), 60), vezes, **{**dict(gaiola=.005), **q})


def torneado(O, modelos, nome, perfil, seg, vezes=None, k=140, mov=None, metade=False, **q):
    P, C = perfil; al, lv = f.torno(P, k), f.torno_leve(C, seg)
    if metade: al, lv, vezes = meio(al), meio(lv), [I4, at(r=PI)]
    if mov is not None: al, lv = al.move(mov), lv.move(mov)
    return O.add(modelos, nome, al, lv, vezes, **{**dict(gaiola=.005), **q})


def disco(O, modelos, nome, R0, y, seg, oval=1.0, **q):
    """A round flat field, its uv the plane's own: no seam runs across the drawing."""
    def d(aneis, n):
        an = np.arange(n) * TAU / n; V = np.concatenate([[[0, y, 0]]] + [np.stack([r * np.sin(an), 0 * an + y, r * np.cos(an) * oval], 1) for r in aneis]); T_ = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]
        for a in range(len(aneis) - 1): b = 1 + a * n; T_ += [t_ for k in range(n) for t_ in ((b + k, b + n + k, b + n + (k + 1) % n), (b + k, b + n + (k + 1) % n, b + (k + 1) % n))]
        return f.Malha(V, np.array(T_), uv=np.stack([V[:, 0] + R0, R0 - V[:, 2]], 1), N=np.tile([0., 1, 0], (len(V), 1)))
    return O.add(modelos, nome, d(np.linspace(.1, 1, 10) * R0, 96), d([R0], seg), **{**dict(gaiola=.006), **q})


def meio(m):
    """The half of a turned thing where x > 0, its picture unbroken; the other half is it, turned round."""
    T_ = m.tri(); return f.Malha(m.V, T_[m.V[T_][..., 0].mean(1) > 0], uv=m.uv, N=m.N)


def lamina(O, modelos, nome, S, Lu, Lv, mu, mv, vezes=None, k=70, ang=75, **q):
    """A sheet S(u, v) → points (u, v 0..1), both of its faces told by whoever closes it."""
    def um(a, b): U, V = np.meshgrid(np.linspace(0, 1, a + 1), np.linspace(0, 1, b + 1), indexing='ij'); return f.grade(S(U, V), uv=np.stack([U * Lu, V * Lv], -1))
    lv = um(mu, mv); return O.add(modelos, nome, um(k, k), f.fecha_normais(f.Malha(lv.V, lv.tri(), uv=lv.uv), ang), vezes, **{**dict(gaiola=.005), **q})


def tampo_furado(w, d, furos, y):
    """The slab's upper face, w × d, with round wells [(x, z, r)]: a square ring about each, plain quads between."""
    out = []; xs = [-w / 2]
    for x0, z0, r in furos:
        l = d / 2; c = np.unique(np.concatenate([np.linspace(0, TAU, 33)[:-1], np.arange(4) * TAU / 4 + PI / 4])); c = np.concatenate([c, [c[0] + TAU]]); s_, k_ = np.sin(c), np.cos(c); e = l / np.maximum(np.abs(s_), np.abs(k_)); A_ = np.stack([x0 + r * s_, 0 * c + y, r * k_], -1); B_ = np.stack([x0 + e * s_, 0 * c + y, e * k_], -1); g = np.stack([A_, B_], 1); out.append(f.grade(g, uv=np.stack([g[..., 0] + w / 2, d / 2 - g[..., 2]], -1))); xs += [x0 - l, x0 + l]
    xs.append(w / 2)
    for a, b in zip(xs[::2], xs[1::2]):
        if b - a > .002: X, Z = np.meshgrid([a, b], [d / 2, -d / 2], indexing='ij'); g = np.stack([X, 0 * X + y, Z], -1); out.append(f.grade(g, uv=np.stack([X + w / 2, d / 2 - Z], -1)))
    m = f.junta(out); T_ = m.tri(); n = np.cross(m.V[T_[:, 1]] - m.V[T_[:, 0]], m.V[T_[:, 2]] - m.V[T_[:, 0]]); m.F = np.where(n[:, 1:2] < 0, T_[:, ::-1], T_); m.N = np.tile([0., 1, 0], (len(m.V), 1)); return m


MA, MB, MH = .50, .35, .50; APW, APD, APH = 1.40, .45, 1.10; EW, ED, EH = 1.60, 1.20, .25
FUROS = ((-.430, 0., .105), (.430, 0., .105)); YL = .780          # (the wells of the sideboard; the slab's top)
ONDA_AP = lambda x: .245 + .030 * np.cos(TAU * x / .4667) * (1 - .0 * x) + .040 * np.exp(-(x / .16) ** 2) - .10 * P_(.62, .70, np.abs(x))


def _placa_onda(fn, w, h, esp, px=.001, q=140, mi=24, solta=.004): return _placa(lambda x, y: (y < fn(x)) & (np.abs(x) < w / 2 - solta) & (y > .001), w, h, esp, px, q, mi)


def _placa(dentro, w, h, esp, px=.001, q=110, mi=24):
    """A board cut along an outline: dentro(x, y) → what is board."""
    n, m = int(h / px), int(w / px); x = (np.arange(m) + .5) / m * w - w / 2; y = h - (np.arange(n) + .5) / n * h; k = np.broadcast_to(dentro(x[None], y[:, None]), (n, m)); D = nd.distance_transform_edt(np.pad(k, 1))[1:-1, 1:-1] * px - nd.distance_transform_edt(np.pad(~k, 1, constant_values=True))[1:-1, 1:-1] * px; return f.recorte(np.zeros_like(D), D, w, h, esp, quinas=q, miolo=mi, passo_=px * 3)


def _banquinho(O, onde, solto='banquinho'):
    """The folding stool: two pairs of crossed legs on a pin, rails at the head and the foot, a sling of plaited reed between."""
    ot = lambda v: {k: [m @ x for m in ms for x in v] for k, ms in onde.items()}
    A_ = [(-.168, .016, 0), (-.128, .072, 0), (-.030, .190, 0), (.038, .262, 0), (.120, .350, 0), (.163, .428, 0)]; r = [.0170, .0125, .0150, .0150, .0125, .0165]
    tubo(O, ot([at(0, 0, s * .166) for s in S2] + [at(0, 0, s * .141) @ EX for s in S2]), 'perna', A_, r, 10, 8, achata=.72, peso=1.25); tubo(O, ot([at(s * .166, .432, 0, PI / 2) for s in S2]), 'trave', [(-.197, 0, 0), (.197, 0, 0)], .0150, 10, 1, up=(0, 1, 0), peso=1.0); tubo(O, ot([at(s * .168, .0145, 0, PI / 2) for s in S2]), 'pe-pau', [(-.190, 0, 0), (.190, 0, 0)], .0140, 8, 1, up=(0, 1, 0), peso=.8)
    P = f.perfil(('p', .0008, -.0), ('p', .0150, 0), ('r', .0125, .007, .5, 2), ('r', .0008, .0115, .3, 2), h=.0006); torneado(O, ot([at(0, .226, s * .180, rx=s * PI / 2) for s in S2]), 'pino', P, 12, k=60, peso=1.5)
    def S(U, V): x = (U - .5) * .336; q = np.clip((np.abs(x) - .150) / .018, 0, 1); return np.stack([x, .4235 + .0245 * (np.abs(x) / .168) ** 2.2 - .008 * q ** 3, (.5 - V) * .318], -1)
    lamina(O, ot([I4]), 'assento', S, .345, .318, 10, 2, peso=1.35, longe='igual'); lamina(O, ot([I4]), 'assento-baixo', lambda U, V: S(1 - U, V) - [0, .007, 0], .345, .318, 8, 1, peso=.45)


def _almofada(O, modelo):
    """The cushion of the stool: wool about wool, its rim a corded seam, pressed where one sits."""
    w, d, h = .372, .352, .037; a = lambda q: np.sign(q) * np.abs(q) ** .92
    def S(sg):
        def g(U, V): m_ = lambda q: .5 * q + .5 * np.sin(q * PI / 2); x, z = m_(2 * U - 1), m_(1 - 2 * V) * sg; e = np.clip(np.maximum(np.abs(x), np.abs(z)), 0, 1); k = (1 - np.abs(x) ** 8) ** .5 * (1 - np.abs(z) ** 8) ** .5; X = x * w / 2 * (1 - .035 * z * z); Z = z * d / 2 * (1 - .035 * x * x); base = .4425 + .0105 * np.abs(x) ** 2.2; du = .0115 * np.exp(-((x / .62) ** 2 + ((z + .05) / .60) ** 2)) if sg > 0 else 0; rg = .0016 * np.sin(np.arctan2(z, x) * 22) * k * np.exp(-((e - .9) / .1) ** 2); return np.stack([X, base + sg * (h * k * (.80 if sg > 0 else .34) - du + rg), Z], -1)
        return g
    lamina(O, modelo, 'almofada', S(1), w, d, 12, 12, k=120, peso=1.8); lamina(O, modelo, 'almofada-baixo', S(-1), w, d, 8, 8, peso=.4, longe='nada')
    P = f.perfil(('p', .0008, -.034), ('p', .0100, -.034), ('p', .0082, -.022), ('p', .0052, -.013), ('r', .0085, -.004, .6, 2), ('r', .0008, .005, .5, 2), h=.0008); torneado(O, modelo, 'borla', P, 8, [at(sx * .183, .447, sz * .173, rz=-sx * .5, rx=sz * .5) for sx in S2 for sz in S2], k=64, longe='nada', peso=1.2)


def _mesa(tam):
    O = Obra(); E_ = np.diag([1., 1, MB / MA, 1]); mb, ap, es = 'mesa-banquete', 'aparador-tacas', 'estrado-musico'
    P, C = f.perfil(('p', .0008, .447), ('p', .400, .447), ('c', .470, .458, .18, 2), ('r', .4985, .474, .3, 2), ('r', .4900, .4995, .45, 3), ('p', .4760, .4998), ('c', .4640, .4935, .3, 2), ('p', .4600, .4930), h=.0014); torneado(O, mb, 'beira', (P, C), 40, k=300, mov=E_, metade=True, peso=1.9, gaiola=.006)
    disco(O, mb, 'tampo', .4605, .4930, 40, MB / MA, peso=1.25)
    P, C = f.perfil(('p', .405, .408), ('r', .405, .449, .12, 2), h=.0016); torneado(O, mb, 'saia', (P, C), 28, k=200, mov=E_, metade=True, peso=1.1); torneado(O, mb, 'saia-dentro', (P[::-1] - [.028, 0], C[::-1] - [.028, 0]), 20, k=120, mov=E_, peso=.25, longe='nada')
    L_ = [(0, .452, .022), (0, .360, .004), (0, .230, -.010), (0, .110, -.004), (0, .030, .010), (0, .000, .014)]; tubo(O, mb, 'pe', L_, [.090, .066, .049, .052, .071, .077], 14, 7, [at(-.255, 0, .110, -1.05), at(.255, 0, .110, 1.05), at(0, 0, -.215, PI)], up=(1, 0, 0), achata=.46, peso=1.0, gaiola=.006)
    _banquinho(O, {'banquinho': [I4], es: [at(0, EH, -.36)]}); _almofada(O, 'banquinho-almofada')
    # the sideboard: a gypsum bench with two wells for the tall jars, its back a wave
    O.caixa(ap, 'ap-pe', APW, .070, APD, em=at(0, .035, 0), faces='xXYZ', biz=.005, r=.006, peso=.5); O.caixa(ap, 'ap-corpo', APW - .05, YL - .150, APD - .035, em=at(0, .070 + (YL - .150) / 2, -.0175), faces='xXZ', biz=.004, r=.005, peso=.80); O.caixa(ap, 'ap-tras', APW - .05, YL - .150, .02, em=at(0, .070 + (YL - .150) / 2, -APD / 2 + .010), faces='z', biz=0, peso=.10); O.caixa(ap, 'ap-aba', APW, .080, APD, em=at(0, YL - .040, 0), faces='xXyZ', biz=.005, r=.006, peso=1.4)
    tp = tampo_furado(APW, APD, FUROS, YL); O.add(ap, 'ap-tampo', tp.copia(), tp, peso=.62, longe=None)
    P, C = f.perfil(('p', .122, YL - .002), ('r', .118, YL + .014, .45, 2), ('r', .100, YL + .010, .35, 2), ('p', .096, YL - .02), ('c', .066, YL - .150, -.12, 3), ('p', .0008, YL - .158), h=.0014); torneado(O, ap, 'ap-poco', (P[:, :], C), 26, [at(x) for x, _, _ in FUROS], k=180, peso=.8, gaiola=.006)
    al, lv = _placa_onda(ONDA_AP, APW, .32, .044); M_ = at(0, YL - .002, -APD / 2 + .024); O.add(ap, 'ap-costa', al.move(M_), lv.move(M_), longe=None, peso=.8)
    # the dais: a low step of plaster, waves round it; the stool stands on it
    O.caixa(es, 'es-base', EW - .03, .200, ED - .03, em=at(0, .100, 0), faces='xXzZ', biz=0, peso=.55); O.caixa(es, 'es-laje', EW, .050, ED, em=at(0, EH - .025, 0), faces='xXyYzZ', biz=.006, r=.008, peso=.50); return O.grava(tam)


def vaga(k, x0, y0, u, h):
    """One crest of a breaking wave."""
    return np.concatenate([curva([(0, 0), (.22, .10), (.40, .40), (.52, .78), (.74, .99), (.95, .84), (.97, .60), (.84, .47), (.72, .56), (.735, .68), (.80, .69)], 5), curva([(.80, .69), (.845, .62), (.875, .70), (.82, .82), (.70, .78), (.645, .52), (.74, .22), (1.0, .02)], 5)]) * [u, h] + [x0 + k * u, y0]


def mar(F, y0, h, n, fundo=AZUL, linha=CAL2, dois=CEU):
    """A band of waves breaking one after another, a lighter swell inside each."""
    u = F.w / n; F.pinta(F.faixa(y0, y0 + h), fundo, .97, .55); m = forma(F, *[np.concatenate([vaga(k, 0, y0 + .10 * h, u, h * .80), [((k + 1) * u, y0), (k * u, y0)]]) for k in range(-1, n + 1)]); F.poe(m, .0022, 'redondo', .10 * h, 'soma'); F.pinta(m, linha, .98, .5); q = forma(F, *[mo.poe(curva([(.10, .02), (.36, .22), (.52, .56), (.62, .40), (.80, .04)], 6, True) * [u, h * .7], k * u, y0 + .08 * h) for k in range(-1, n + 1)]); F.pinta(q, dois, 1, .5); return F


def estrela(T, x, y, R, g, cor=VERM, n=5):
    """A sea star, its arms a little bent, a row of beads down each."""
    p = []
    for i in range(n): a = g + TAU * i / n; p += [(x + R * math.cos(a) * 1.0 + R * .10 * math.cos(a + PI / 2), y + R * math.sin(a) + R * .10 * math.sin(a + PI / 2)), (x + R * .34 * math.cos(a + PI / n), y + R * .34 * math.sin(a + PI / n))]
    T.f(curva(p, 6, True), cor, True, R * .055)
    for i in range(n):
        a = g + TAU * i / n
        for q in (.25, .45, .64): T.d(x + R * q * math.cos(a + .05 * q), y + R * q * math.sin(a + .05 * q), R * .055 * (1.25 - q), CAL2, None)


def nautilo(T, x, y, k, g=0., vira=False):
    """An argonaut under way: the ribbed shell, the eye, the three arms that curl."""
    with T.em(x, y, k, vira, g):
        for j, (a, b) in enumerate((((.50, .34), (.80, .70)), ((.56, .20), (1.02, .34)), ((.52, .04), (.92, -.08)))): L = np.concatenate([curva([(.30, .20 - .08 * j), a, b], 8), mo.espiral(b[0] + .02, b[1] - .10 if j < 2 else b[1] + .09, .10, .025, PI / 2 if j < 2 else -PI / 2, -1.2 if j < 2 else 1.2, 18)]); T.l(L, .085, PRETO); T.l(L, .050, '#d98a6a')
        s = curva([(.36, .02), (.30, .34), (.02, .52), (-.32, .40), (-.50, .06), (-.38, -.30), (-.04, -.44), (.26, -.30)], 8, True); T.f(s, CEU, True, .045)
        with T.corte(s):
            for a in np.linspace(.2, PI + 1.5, 9): T.l(curva([(-.02 + .12 * math.cos(a), .02 + .10 * math.sin(a)), (-.05 + .34 * math.cos(a + .18), .02 + .32 * math.sin(a + .18)), (-.05 + .62 * math.cos(a + .22), .60 * math.sin(a + .22))], 6), [.02, .05, .06], CAL2)
        T.d(.20, .10, .135, CAL2, True, .035); T.d(.215, .10, .055, PRETO, None)


def coral(T, x, y, k, g=0., cor=VERDE, fora='#2b3a2c'):
    """A weed of the sea floor, three stems with their blunt fingers."""
    with T.em(x, y, k, False, g):
        for s, L in ((-1, .72), (1, .66), (0, 1.0)):
            c_ = curva([(0, 0), (s * .16, L * .42), (s * .34, L)], 14); T.l(c_, [.09, .07, .05], fora); T.l(c_, [.055, .045, .03], cor)
            for q in (5, 8, 11): p = c_[q * (len(c_) - 1) // 14]; [T.l([p, p + [e * .13, .10]], [.062, .075], fora) or T.l([p, p + [e * .125, .096]], [.035, .048], cor) for e in S2]


def d_tampo(dens):
    """The table's top: lime polished with oil; waves breaking round its rim, within them the shore's things about a rosette of the sea."""
    F = folha(1.0, .70, dens * 1.25, '#efe2c4', seed=71, asp=.42); T = Tela(F, larg=.0022); E = lambda q, a: np.stack([.5 + .5 * q * np.cos(a), .35 + .35 * q * np.sin(a)], -1); a = np.linspace(0, TAU, 200, endpoint=False); T.f(E(1.0, a), VERM, None); T.f(E(.925, a), CAL2, None); T.f(E(.905, a), AZUL, True, .003)
    k = 44; s = np.concatenate([[0], np.cumsum(np.hypot(.5 * np.sin(a) * TAU / 200, .35 * np.cos(a) * TAU / 200))]); an = lambda q: np.interp(np.mod(q, 1) * s[-1], s, np.linspace(0, TAU, 201)) + np.floor(q) * TAU
    for i in range(k): V = vaga(i, 0, 0, 1.0, 1.0); T.f(E(.735 + .150 * np.concatenate([V[:, 1], [-.12, -.12]]), an(np.concatenate([V[:, 0], [i + 1.02, i - .02]]) / k)), CAL2, True, .0018); V = curva([(.12, .02), (.38, .20), (.53, .50), (.62, .36), (.80, .04)], 5, True); T.f(E(.735 + .13 * V[:, 1], an((V[:, 0] + i) / k)), CEU, None)
    T.f(E(.728, a), '#efe2c4', True, .003); T.l(np.concatenate([E(.700, a), E(.700, a[:1])]), .004, VERM)
    for x, y, r, g, c in ((.30, .43, .042, .3, VERM), (.69, .27, .042, 1.0, VERM), (.50, .155, .028, .2, OCRE), (.505, .545, .028, .8, OCRE)): estrela(T, x, y, r, g, c)
    nautilo(T, .285, .285, .066, .1); nautilo(T, .715, .415, .066, .1, True); [coral(T, x, y, .070, g) for x, y, g in ((.395, .185, .25), (.615, .185, -.25), (.395, .515, PI - .25), (.615, .515, PI + .25))]; rosa(T, .5, .35, .075, CAL2, OCRE, AZUL, 12); [T.d(.5 + .097 * math.cos(b), .35 + .097 * math.sin(b), .0045, VERM, None) for b in np.arange(16) * TAU / 16]
    for x, y in ((.345, .355), (.655, .345), (.44, .475), (.56, .225), (.235, .37), (.765, .33)): T.d(x, y, .005, AZUL, None)
    T.assenta(vario=.10, treme=.0009, seed=7); return velha(F)


def d_pe_mesa(dens):
    F = folha(.24, .46, dens * 1.3, CAL, seed=72); terra(F, .055, .004, .12, VERM, .4, .8); T = Tela(F, larg=.0014); coral(T, .12, .085, .165, 0, AZUL, '#1f4c66'); [T.d(.12 + s * .040, .165, .0055, VERM, None) for s in S2]; [T.l(curva([(x, .30), (x + .012 * s, .325), (x, .35)], 5), .004, AZUL) for s, x in ((1, .06), (-1, .18))]; T.assenta(vario=.08, treme=.0006); fitas(F, (.284, .290, VERM), (.294, .322, MEL), (.326, .332, VERM), (.372, .46, AZUL), (.366, .372, PRETO)); q = forma(F, *[[(i * .024, .378), (i * .024 + .024, .378), (i * .024 + .012, .404)] for i in range(10)]); F.pinta(q, CAL2, 1); return velha(F)


def d_saia(dens): F = folha(TAU * .405, .048, dens, CAL, True, 73); n = 64; u = F.w / n; fitas(F, (0, .048, CAL2), (0, .006, VERM)); q = forma(F, *[[(i * u, .008), ((i + 1) * u, .008), ((i + .5) * u, .040)] for i in range(-1, n + 1)]); F.pinta(q, AZUL, 1); q = discos_(F, [(i * u, .031, .005) for i in range(n + 1)]); F.pinta(q, VERM, 1); return velha(F)
def d_beira(dens): F = folha(TAU * .5, .046, dens * 1.3, CAL2, True, 74); n = 66; u = F.w / n; [F.pinta(forma(F, *[[((i + a) * u, .009), ((i + b) * u, .009), ((i + b + .45) * u, .038), ((i + a + .45) * u, .038)] for i in range(-1, n + 1)]), c, 1) for a, b, c in ((0, .36, VERM), (.50, .72, AZUL))]; fitas(F, (0, .006, OCRE), (.006, .009, PRETO), (.038, .041, PRETO), (.041, .046, OCRE)); return velha(F)


def trama(F, p=.0065, fundo='#cda968', cores=(), des=None, alto=.0016, seed=0, sarja=2):
    """Split reed (or yarn) woven over the sheet: over `sarja`, under as many; des(i, j) → −1 bare, or which colour the strand is dyed."""
    X = (np.arange(F.nx) + .5) / F.px; Y = ((F.ny - np.arange(F.ny) - .5) / F.py); nx, ny = max(1, round(F.w / p)), max(1, round(F.h / p)); a, b = np.meshgrid(X / F.w * nx, Y / F.h * ny); i, j = np.floor(a), np.floor(b); fa, fb = a - i - .5, b - j - .5; q = np.mod(i + j, sarja * 2); cima = q < sarja; x = np.where(cima, fa, fb); s = np.where(cima, (np.mod(j + i, sarja * 2) + fb + .5) / sarja, (np.mod(i + j, sarja * 2) - sarja + fa + .5) / sarja); red = np.sqrt(np.clip(1 - (2.05 * x) ** 2, 0, 1)); arc = np.sin(PI * np.clip(s, 0, 1)) ** .5; h = red * (.35 + .65 * arc)
    n = np.where(cima, i * 7 + 3, j * 13 + 5) + seed; k = np.mod(np.sin(n * 12.9898) * 43758.5453, 1); c = t.lin(fundo) * (.80 + .36 * k[..., None])
    if des is not None:
        d = des(i, j, nx, ny).astype(int)
        for z, co in enumerate(cores): c = np.where((d == z)[..., None], t.lin(co) * (.86 + .26 * k[..., None]), c)
    F.c = np.clip(c * (.50 + .50 * h)[..., None], 0, .8).astype(F32); F.z = (h * alto).astype(F32); F.r = np.full_like(F.z, .72); F.m = np.zeros_like(F.z); return F


def d_assento(dens):
    """The sling: reed plaited close, bands of madder and of blue across it, a zigzag in the middle."""
    F = folha(.345, .318, dens * 1.5, seed=81)
    def des(i, j, nx, ny): x = np.abs(i - (nx - 1) / 2) / nx; z = np.abs(np.mod(j + 5, 12) - 6); r = np.full(i.shape, -1); r[(x > .40) & (x < .46)] = 0; r[(x > .33) & (x < .37)] = 1; k = np.abs(i - (nx - 1) / 2) - z; r[(k > 3) & (k < 7)] = 1; r[k < -1] = 0; return r
    return trama(F, .0062, '#d2b074', (VERM, AZUL), des)


def d_almofada(dens):
    """The cushion's wool: blue, the running spiral in white about it, a rosette in the middle, a red hem."""
    w, d = .372, .352; F = folha(w, d, dens * 1.4, AZUL, seed=82, asp=.92); T = Tela(F, larg=.0022); q = lambda e, c: T.f([(e, e), (w - e, e), (w - e, d - e), (e, d - e)], c, None); q(0, VERM); q(.030, CAL2); q(.035, '#2f6f90'); q(.081, CAL2); q(.086, VERM)
    for s, L, x0, y0, g in ((0, w - .116, .058, .058, 0), (1, w - .116, w - .058, d - .058, PI), (2, d - .116, w - .058, .058, PI / 2), (3, d - .116, .058, d - .058, -PI / 2)):
        n = 5; u = L / n
        for i in range(n):
            e = mo.poe(mo.espiral((i + .5) * u, 0, .0185, .004, PI / 2, 1.35, 30), x0, y0, g); T.l(e, .0044, CAL2); T.d(*mo.poe([((i + .5) * u, 0)], x0, y0, g)[0], .0042, OCRE, None)
            if i < n - 1: T.l(mo.poe(curva([((i + .5) * u, .0185), ((i + 1.0) * u - .002, .004), ((i + 1.5) * u - .0185, .0)], 6), x0, y0, g), .0046, CAL2)
    [rosa(T, x, y, .0185, CAL2, OCRE, None, 8, linha=CAL2) for x in (.058, w - .058) for y in (.058, d - .058)]; rosa(T, w / 2, d / 2, .060, CAL2, OCRE, '#2f6f90', 10); [T.d(w / 2 + x * .078, d / 2 + y * .068, .0075, OCRE, None) for x in S2 for y in S2]
    T.assenta(vario=.06, treme=.0006, grosso=.0); c, z = F.c.copy(), None; G = trama(folha(w, d, dens * 1.4, seed=83), .0036, '#ffffff', alto=.0007, sarja=1); lum = G.c.mean(-1, keepdims=True) / .62; F.c = np.clip(c * (.66 + .42 * lum), 0, .8); F.z = G.z; F.r = np.full_like(F.z, .92); return F


def d_perna(dens):
    """A leg by its own length: red, bound with rings of blue, cream and ochre at the head, the pin and the foot."""
    F = folha(.12, .52, dens * 1.3, VERM, seed=84, asp=.46)
    for y in (-.196, -.120, -.046, .046, .120, .196): fitas(F, (.26 + y - .011, .26 + y - .0075, OCRE), (.26 + y - .0075, .26 + y + .0075, '#2a7ba3' if abs(y) > .05 else CAL2), (.26 + y + .0075, .26 + y + .011, OCRE))
    fitas(F, (0, .026, '#2a2422'), (.026, .030, OCRE), (.490, .494, OCRE), (.494, .52, '#2a2422')); return velha(F)


def d_frente_ap(dens):
    """The sideboard's face: three panels in red frames — reeds and lilies by the water, a great double-curved arch between."""
    w, h = APW - .05, YL - .150; F = folha(w, h, dens * 1.3, VERM, seed=91); T = Tela(F, larg=.0030); cam = [(.040, .455), (.505, .845), (.895, 1.310)]
    for i, (a, b) in enumerate(cam): R = [(a, .040), (b, .040), (b, h - .040), (a, h - .040)]; T.f(R, CAL, True, .005); T.l([(a, .040), (b, .040), (b, h - .040), (a, h - .040), (a, .040)], .010, OCRE); T.l([(a + .011, .051), (b - .011, .051), (b - .011, h - .051), (a + .011, h - .051), (a + .011, .051)], .004, AZUL)
    T.assenta(vario=.10, treme=.0009, seed=1)
    for i, (a, b) in enumerate(cam):
        T = Tela(F, larg=.0030); c = (a + b) / 2
        with T.corte([(a + .015, .055), (b - .015, .055), (b - .015, h - .055), (a + .015, h - .055)]):
            if i == 1: [T.f(curva([(c - e * .15, .04), (c - e * .15, .26), (c - e * .075, .42), (c, .50 + .02 * (e > .9)), (c + e * .075, .42), (c + e * .15, .26), (c + e * .15, .04)], 10), co, True) for e, co in ((1.0, AZUL), (.80, CAL2), (.70, VERM))]; lirio(T, c, .16, .150, 0, CAL2, OCRE, seed=3); T.l([(c, .05), (c, .17)], .012, '#7d9460'); [T.l(curva([(c, .06), (c + s * .035, .11), (c + s * .060, .17)], 8), [.014, .012, .003], '#7d9460') for s in S2]
            else:
                x = np.linspace(a, b, 60); y = .135 + .012 * np.sin((x - a) * 26); T.f(np.concatenate([np.stack([x, y], 1), [(b, .04), (a, .04)]]), '#6f9fb4', True)
                for k in range(3): T.l(np.stack([x, y - .022 - .022 * k], 1), .004, CAL2)
                (papiro if i == 0 else touceira)(T, c + .02, .13, .40, 3, seed=6 + i); touceira(T, c - .13, .125, .22, 1, VERM if i == 0 else AZUL, seed=9); touceira(T, c + .135, .125, .20, 1, VERM, seed=12); andorinha(T, c + (.11 if i == 0 else -.12), .500, .062, .2, i == 0)
        T.assenta(vario=.11, treme=.0010, seed=2 + i)
    return velha(F)


def d_costa(dens):
    F = folha(APW, .32, dens * 1.2, CAL, seed=92); x = np.linspace(-APW / 2 + .004, APW / 2 - .004, 500); m = forma(F, np.concatenate([np.stack([x, ONDA_AP(x)], 1), [(APW / 2 - .004, 0), (-APW / 2 + .004, 0)]]) + [APW / 2, 0]); D = F.dist(m, teto=.08); dn = lambda a, b: np.clip(np.minimum(D - a, b - D) * F.px + .5, 0, 1) * m; Yk = F.faixa(.030, 9)
    F.pinta(dn(-.01, .013), OCRE); F.pinta(dn(.013, .034), AZUL); F.pinta(dn(.034, .038), CAL2); F.pinta(dn(.038, .054), VERM); F.pinta(dn(.054, .056), PRETO); T = Tela(F, larg=.0022); [touceira(T, .7 + s, .012, .165, 1 if abs(s) > .1 else 3, VERM if abs(s) > .3 or s == 0 else AZUL, seed=int(35 + s * 20)) for s in (-.52, -.36, -.20, 0, .20, .36, .52)]; T.assenta(vario=.08, treme=.0008); q = discos_(F, [(APW / 2 + a, ONDA_AP(np.array(a)) - .0235, .0065) for a in np.arange(-.58, .581, .058)]); F.pinta(q, CAL2, 1); return velha(F)


def d_estrado(dens):
    """The dais from above: a net of the hall's squares within a border of red and blue."""
    F = folha(EW, ED, dens * 1.2, CAL, seed=93, asp=.45); T = Tela(F, larg=.0045); q = lambda e, c: T.f([(e, e), (EW - e, e), (EW - e, ED - e), (e, ED - e)], c, None); q(0, CAL2); q(.030, VERM); q(.060, CAL2); q(.072, AZUL); q(.150, CAL2); q(.162, '#eadbb9'); n, m = 6, 4; ux, uy = (EW - .36) / n, (ED - .36) / m
    for s, L, x0, y0, g in ((0, EW - .22, .11, .111, 0), (1, EW - .22, EW - .11, ED - .111, PI), (2, ED - .22, EW - .111, .11, PI / 2), (3, ED - .22, .111, ED - .11, -PI / 2)):
        k = round(L / .085); u = L / k
        for i in range(k): T.f(mo.poe(vaga(i, 0, -.030, u, .058), x0, y0, g), CAL2, None)
    for i in range(n):
        for j in range(m):
            x, y = .18 + (i + .5) * ux, .18 + (j + .5) * uy; a = min(ux, uy) * .47; T.f([(x - a, y - a), (x + a, y - a), (x + a, y + a), (x - a, y + a)], (CAL, '#a9c6cc', '#e4c17c')[(i + 2 * j) % 3], VERM, .006); e = (i + 2 * j) % 3
            if e == 0: rosa(T, x, y, a * .62, VERM, OCRE, None, 8, linha=PRETO)
            elif e == 1: [T.l(np.stack([np.linspace(x - a * .85, x + a * .85, 30), y + a * (-.55 + .37 * k) + a * .11 * np.sin(np.linspace(0, 3 * TAU, 30))], 1), .0055, AZUL) for k in range(4)]
            else: T.f([(x, y - a * .8), (x + a * .8, y), (x, y + a * .8), (x - a * .8, y)], CAL2, VERM, .005); T.f([(x, y - a * .45), (x + a * .45, y), (x, y + a * .45), (x - a * .45, y)], AZUL, None)
    T.assenta(vario=.12, treme=.0012); F.gasta('#6d5f4c', .3); return velha(F)


@feito
def festa_mesa(tam=TAM):
    O, m, d = assado('festa_mesa', lambda: _mesa(tam)); T = Mao(O, m, d); GS = ('ap-pe', 'ap-tras', 'ap-corpo', 'ap-aba', 'ap-tampo', 'ap-poco', 'ap-costa'); T.cal('tampo', 'beira', 'saia', 'saia-dentro', 'pe', 'es-base', 'es-laje'); T.poe(t.marmore(T, '#eadfca', '#a98d6c', .26, .50, .34, .4, 3, .06), T.de(*GS).astype(F32))
    rho = lambda P: np.hypot(P[:, 0] / MA, P[:, 2] / MB); [T.cola(k, d_tampo(d), lambda P, N: (P[:, 0] + .5, .35 - P[:, 2]), lambda P, N: (P[:, 1] > .488) & (N[:, 1] > .3)) for k in ('tampo', 'beira')]; T.cola('beira', d_beira(d), lambda P, N: (np.arctan2(P[:, 0] / MA, P[:, 2] / MB) * .5 + PI * .5, P[:, 1] - .455), lambda P, N: (P[:, 1] > .456) & (N[:, 1] <= .3)); T.cola('saia', d_saia(d), lambda P, N: (np.arctan2(P[:, 0] / MA, P[:, 2] / MB) * .405 + 1.5, P[:, 1] - .404)); T.cola('pe', d_pe_mesa(d), lambda P, N: (.12 + P[:, 0], P[:, 1]))
    T.cola('assento', d_assento(d), lambda P, N: (P[:, 0] + .1725, .159 - P[:, 2])); T.cola('assento-baixo', d_assento(d), lambda P, N: (P[:, 0] + .1725, .159 - P[:, 2]), luz=.7); T.cola('perna', d_perna(d), lambda P, N: (.06 + P[:, 2], .26 + P[:, 0] * .627 + (P[:, 1] - .226) * .780)); T.pinta(VERM, 'trave', 'pe-pau', rug=.46); T.pinta('#2a2422', 'trave', 'pe-pau', rug=.4, onde=lambda P, N: (np.abs(P[..., 0]) > .168).astype(F32)); T.pinta(OCRE, 'trave', rug=.5, onde=lambda P, N: ((np.abs(P[..., 0]) > .163) & (np.abs(P[..., 0]) < .169)).astype(F32)); T.pinta(OCRE, 'pino', rug=.4)
    T.cola('almofada', d_almofada(d), lambda P, N: (P[:, 0] + .186, .176 - P[:, 2])); T.poe(t.pano(T, '#a0402e'), T.de('almofada-baixo').astype(F32)); T.poe(t.pano(T, '#a0402e'), T.de('borla').astype(F32)); T.poe(t.pano(T, '#d9a441'), T.de('borla') * (T.P[..., 1] < -.010) * (T.P[..., 1] > -.017)); T.poe(t.pano(T, '#6d2519'), T.de('borla') * (T.P[..., 1] < -.017) * (np.mod(np.arctan2(T.P[..., 0], T.P[..., 2]) * 9 / TAU, 1) < .3))
    fr = lambda P, N: N[:, 2] > .7; ld = lambda P, N: np.abs(N[:, 0]) > .7; Fa = d_frente_ap(d); T.cola('ap-corpo', Fa, lambda P, N: (P[:, 0] + (APW - .05) / 2, P[:, 1] - .070), fr); T.cola('ap-corpo', Fa, lambda P, N: (np.clip(P[:, 2] + .24, .005, .44) + .010, P[:, 1] - .070), ld); T.cola('ap-costa', d_costa(d), lambda P, N: (P[:, 0] + APW / 2, P[:, 1] - YL + .002), lambda P, N: (np.abs(N[:, 2]) > .5) & (P[:, 1] > YL)); T.pinta(OCRE, 'ap-costa', onde=lambda P, N: (np.abs(N[..., 2]) <= .5).astype(F32))
    Fb = folha(APW + .6, .080, d * 1.2, CAL, True, 94); corrida(Fb, .011, .069, AZUL, CAL2, VERM); fitas(Fb, (0, .008, VERM), (.072, .080, VERM), (.008, .011, PRETO), (.069, .072, PRETO)); velha(Fb); T.cola('ap-aba', Fb, lambda P, N: (P[:, 0] + .7, P[:, 1] - YL + .080), fr); T.cola('ap-aba', Fb, lambda P, N: (P[:, 2] + .3, P[:, 1] - YL + .080), ld)
    r2 = lambda P: np.minimum(np.hypot(np.abs(P[..., 0]) - .430, P[..., 2]), 9); T.pinta(VERM, 'ap-tampo', onde=lambda P, N: P_(.1285, .1345, r2(P)) * P_(.1490, .1430, r2(P))); T.pinta(AZUL, 'ap-tampo', onde=lambda P, N: P_(.1520, .1580, r2(P)) * P_(.1660, .1600, r2(P))); T.pinta(VERM, 'ap-poco', onde=lambda P, N: (P[..., 1] > YL + .001).astype(F32)); T.pinta('#d9b98e', 'ap-poco', onde=lambda P, N: (P[..., 1] < YL - .02).astype(F32))
    Fw = folha(4.8, .200, d * 1.2, CAL, True, 95); mar(Fw, .036, .118, 34); fitas(Fw, (0, .022, VERM), (.022, .026, PRETO), (.032, .036, PRETO), (.154, .158, PRETO), (.164, .184, VERM), (.184, .188, PRETO)); velha(Fw); [T.cola('es-base', Fw, (lambda P, N, e=e, s=s: (P[:, e] * s + 2.4, P[:, 1])), (lambda P, N, e=e, s=s: N[:, 2 - e] * s * (1 if e == 0 else -1) > .7)) for e in (0, 2) for s in S2]
    T.cola('es-laje', d_estrado(d), lambda P, N: (P[:, 0] + EW / 2, ED / 2 - P[:, 2]), lambda P, N: N[:, 1] > .7); a, n, o = T.fecha(.42, .20, ao=.75); L = O.lods; bo = lambda x: (x, YL - .150, 0, .17, .17, .15)
    guarda('festa_mesa', dict(festa_mesa=dict(t=(a, n, o))), {'mesa-banquete': dict(lods=L('mesa-banquete'), anc=dict(apoio1=(0, .493, 0, .62, .42))), 'banquinho': dict(lods=L('banquinho'), anc=dict(assento=(0, .424, 0, .30, .30))), 'banquinho-almofada': dict(lods=L('banquinho-almofada'), anc=dict(assento=(0, .450, 0, .30, .30))),
        'aparador-tacas': dict(lods=L('aparador-tacas'), anc=dict(apoio1=(0, YL, .02, .50, .36), nicho1=bo(FUROS[0][0]), nicho2=bo(FUROS[1][0]))), 'estrado-musico': dict(lods=L('estrado-musico'), anc=dict(assento=(0, .674, -.36, .30, .30), apoio1=(0, EH, .20, 1.30, .60)))})



# ============================== THE HOUSE'S OWN: THE CHAIR, THE BENCH, THE EATING MAT, THE LOOM ==============================
CADX = lambda x: .245 + .040 * np.exp(-(x / .085) ** 2) + .018 * np.cos(TAU * x / .21) * np.exp(-(x / .3) ** 2)
BW, BD, BH = 1.10, .36, .45; TEX = .555


def _casa(tam):
    O = Obra(); c, b, e, r, p_ = 'cadeira', 'banco', 'esteira-comer', 'tear', 'tear-pano'
    # the chair: legs that swell and taper, a seat of plaited reed, a back whose crest is a hill between two others
    tubo(O, c, 'cad-perna', [(0, 0, .010), (0, .06, .004), (0, .20, -.004), (0, .36, 0), (0, .452, 0)], [.0150, .0150, .0225, .0190, .0215], 10, 6, [at(s * .222, 0, .220) for s in S2], up=(1, 0, 0), peso=1.1); tubo(O, c, 'cad-costa', [(0, 0, -.010), (0, .20, .006), (0, .45, 0), (0, .68, -.020), (0, .900, -.030)], [.0160, .0215, .0215, .0170, .0125], 10, 8, [at(s * .222, 0, -.206) for s in S2], up=(1, 0, 0), peso=1.0)
    O.caixa(c, 'cad-trave', .41, .042, .026, [at(0, .422, .220), at(0, .422, -.206, PI), at(.222, .422, .007, PI / 2), at(-.222, .422, .007, -PI / 2)], faces='yYzZ', biz=.004, r=.005, peso=1.0); O.caixa(c, 'cad-travessa', .41, .020, .018, [at(.222, .165, .007, PI / 2), at(-.222, .165, .007, -PI / 2), at(0, .120, .220), at(0, .120, -.202, PI)], faces='yYzZ', biz=.003, r=.004, peso=.7)
    lamina(O, c, 'cad-assento', lambda U, V: np.stack([(U - .5) * .450, .4490 - .010 * np.sin(PI * U) * np.sin(PI * V), (.5 - V) * .448 + .007], -1), .432, .43, 6, 6, peso=1.0, longe='igual')
    al, lv = _placa_onda(CADX, .425, .310, .022, q=70, mi=12); M_ = at(0, .630, -.226, rx=-.085); O.add(c, 'cad-encosto', al.move(M_), lv.move(M_), longe=None, peso=1.25); O.caixa(c, 'cad-ripa', .41, .030, .018, em=at(0, .545, -.212, rx=-.05), faces='yYzZ', biz=.003, peso=.8)
    # the bench: a plank on two plastered feet drawn in at the waist
    O.caixa(b, 'ban-tabua', BW, .050, BD, em=at(0, BH - .025, 0), biz=.008, r=.010, peso=.9); O.caixa(b, 'ban-longa', .72, .040, .05, em=at(0, .335, 0), faces='yzZ', biz=.004, peso=.6)
    al, lv = _placa(lambda x, y: (np.abs(x) < .160 - .062 * np.sin(PI * np.clip((y - .05) / .32, 0, 1)) ** .9) & (y > .001) & (y < .4005), .33, .401, .085, q=72, mi=16); O.add(b, 'ban-pe', al, lv, [at(s * .40, 0, 0, PI / 2 * s) for s in S2], longe=None, peso=1.05)
    # the mat: thin where the dishes stand, a cord bound round it
    O.caixa(e, 'est-pano', .770, .021, .770, em=at(0, .0105, 0), faces='Y', biz=0, peso=.95); tubo(O, e, 'est-corda', [(-.388, 0, 0), (.388, 0, 0)], .0115, 12, 1, [at(0, .0125, .386), at(0, .0125, -.386, PI), at(.386, .0125, 0, PI / 2), at(-.386, .0125, 0, -PI / 2)], up=(0, 1, 0), peso=1.0, longe=None)
    # the loom: two posts on sledge feet, the beam in its forks, the rod that parts the threads and the one that lifts them
    O.caixa(r, 'tear-poste', .062, 1.50, .062, [at(s * TEX, .775, -.02) for s in S2], biz=.006, r=.007, faces='xXzZ', peso=.8); O.caixa(r, 'tear-pe', .075, .070, .780, [at(s * TEX, .035, 0) for s in S2], biz=.006, r=.008, faces='xXYzZ', peso=.7); [tubo(O, r, 'tear-escora', [(0, .06, .300), (0, .46, .012)], .0170, 8, 1, [at(s * TEX, 0, k * -.02, 0 if k > 0 else PI) for s in S2 for k in S2], up=(1, 0, 0), peso=.6)]
    tubo(O, r, 'tear-viga', [(-.645, 0, 0), (.645, 0, 0)], .0300, 14, 1, [at(0, 1.535, .012)], up=(0, 1, 0), peso=.95); O.caixa(r, 'tear-garfo', .058, .075, .022, [at(s * TEX, 1.545, z) for s in S2 for z in (-.032, .056)], biz=.004, faces='xXYzZ', peso=.8, longe='nada')
    tubo(O, r, 'tear-vara', [(-.60, 0, 0), (.60, 0, 0)], .0140, 8, 1, [at(0, .92, .150), at(0, .440, .032)], up=(0, 1, 0), peso=.7); O.caixa(r, 'tear-mao', .030, .032, .150, [at(s * TEX, .896, .080) for s in S2], biz=.004, faces='xXyYZ', peso=.6)
    P, C = f.perfil(('p', .0008, -.034), ('r', .033, -.034, .3, 3), ('p', .033, .024), ('p', .010, .034), ('p', .0008, .034), h=.001); torneado(O, r, 'tear-bola', (P, C), 10, [at(s * .650, 1.535, .012, rz=-s * PI / 2) for s in S2], k=60, longe='nada')
    TL = .94
    lamina(O, p_, 'pano', lambda U, V: np.stack([(U - .5) * TL * (1 - .018 * np.sin(PI * V)), 1.535 - .40 * V, .046 + .004 * np.sin(U * 9 * TAU) * V ** 2 + .0 * U], -1), TL, .40, 8, 3, peso=1.0, longe='igual'); lamina(O, p_, 'pano-tras', lambda U, V: np.stack([(.5 - U) * TL * (1 - .018 * np.sin(PI * V)), 1.535 - .40 * V, .042 + 0 * U], -1), TL, .40, 3, 1, peso=.6, longe='igual')
    N_ = 38; xs = [(k + .5) / N_ * TL - TL / 2 for k in range(N_)]; q = [(0, 1.14, .045), (0, .92, .052), (0, .44, .056), (0, .245, .058)]; O_ = [(0, 1.14, .040), (0, .60, .006), (0, .245, -.006)]
    tubo(O, p_, 'fio', q, .0044, 3, 1, [at(x) for x in xs[::2]], up=(1, 0, 0), k=24, peso=.6, longe=None, gaiola=.003, capa=False); tubo(O, p_, 'fio-tras', O_, .0044, 3, 1, [at(x) for x in xs[1::2]], up=(1, 0, 0), k=24, peso=.5, longe=None, gaiola=.003, capa=False)
    P, C = f.perfil(('p', .0008, -.014), ('p', .040, -.014), ('r', .046, 0, .5, 2), ('p', .040, .014), ('p', .0008, .014), h=.0012); torneado(O, p_, 'peso', (P, C), 9, [at(x, .205, .058, rx=PI / 2, rz=.0) for x in np.linspace(-.42, .42, 8)] + [at(x, .205, -.006, rx=PI / 2) for x in np.linspace(-.36, .36, 7)], k=60, peso=1.0); return O.grava(tam)


def d_encosto(dens):
    F = folha(.425, .310, dens * 1.4, CAL, seed=101); x = np.linspace(-.2085, .2085, 300); m = forma(F, np.concatenate([np.stack([x, CADX(x)], 1), [(.2085, 0), (-.2085, 0)]]) + [.2125, 0]); D = F.dist(m, teto=.05); dn = lambda a, b: np.clip(np.minimum(D - a, b - D) * F.px + .5, 0, 1) * m; F.pinta(dn(-.01, .012), VERM); F.pinta(dn(.012, .0145), PRETO); F.pinta(dn(.020, .024), AZUL); T = Tela(F, larg=.0018); papiro(T, .2125, .034, .190, 3, 3); touceira(T, .095, .034, .150, 1, VERM, seed=4); touceira(T, .330, .034, .150, 1, VERM, seed=8); T.assenta(vario=.09, treme=.0007); return velha(F)


def d_corrida(w, h, dens, fundo=AZUL, cantos=VERM, seed=110): F = folha(w, h, dens * 1.3, CAL, True, seed); corrida(F, h * .13, h * .87, fundo, CAL2, cantos); fitas(F, (0, h * .10, OCRE), (h * .90, h, OCRE)); return velha(F)


def d_pe_banco(dens):
    F = folha(.33, .401, dens * 1.3, CAL, seed=104); terra(F, .090, .010, .22, VERM, .5, .9); terra(F, .045, .008, .165, MEL, 1.5, .9); T = Tela(F, larg=.0020); lirio(T, .165, .110, .130, 0, AZUL, OCRE, seed=2); T.assenta(vario=.09, treme=.0007); fitas(F, (.285, .290, VERM), (.295, .325, AZUL), (.330, .335, VERM), (.345, .401, MEL)); q = forma(F, *[mo.poe(curva([(0, .010), (.012, 0), (0, -.010), (-.012, 0)], 6, True), .033 * i + .0165, .310) for i in range(10)]); F.pinta(q, CAL2, 1); return velha(F)


def d_esteira(dens):
    """The mat: two reeds, the pale and the madder; a field of lozenges, a rolling line about it."""
    def des(i, j, nx, ny):
        a, b = np.abs(i - (nx - 1) / 2), np.abs(j - (ny - 1) / 2); e = np.maximum(a, b); R = nx / 2; r = np.full(i.shape, -1); r[(e > R - 4) & (e <= R - 2)] = 0; r[(e > R - 14) & (e <= R - 12)] = 0; l = np.where(a > b, b, a); z = np.abs(np.mod(l, 8) - 4); r[(e > R - 12) & (e <= R - 4) & (np.abs(e - (R - 10) - z) < 1.2)] = 1; k = np.mod(a, 16); k = np.minimum(k, 16 - k); g = np.mod(b, 16); g = np.minimum(g, 16 - g); d = k + g; o = (e < R - 15); r[o & (np.abs(d - 8) < 1)] = 0; r[o & (d < 3)] = 1; r[o & (16 - d < 3)] = 2; return r
    return trama(folha(.77, .77, dens * 1.35, seed=105), .0085, '#d6b678', (VERM, AZUL, '#6b4a26'), des, .0022)


def d_pano(dens):
    """The web on the loom: madder, with bands of blue waves and small white barley."""
    F = folha(.94, .40, dens * 1.3, '#a8452f', seed=106, asp=.92); T = Tela(F, larg=.0016)
    for y, h, c in ((.352, .040, CAL2), (.150, .012, CAL2), (.128, .012, AZUL), (.022, .010, OCRE)): T.f([(0, y), (.94, y), (.94, y + h), (0, y + h)], c, None)
    T.f([(0, .185), (.94, .185), (.94, .325), (0, .325)], '#2f6f90', None); n = 9; u = .94 / n
    for i in range(-1, n + 1): e = mo.espiral((i + .5) * u, .255, .047, .010, PI / 2, 1.45, 44); T.l(e, .012, CAL2); T.l(curva([((i + .5) * u, .302), ((i + .5) * u + .040, .288), ((i + 1) * u + .012, .222), ((i + 1.5) * u, .208)], 8), .012, CAL2) if 0 else T.l(curva([((i + .5) * u, .302), ((i + 1.0) * u, .255), ((i + 1.5) * u - .047, .255)], 8), .011, CAL2); T.d((i + .5) * u, .255, .012, OCRE, None)
    for i in range(24): T.f(poe_oval((i + .5) * .94 / 24, .372, .013, .0065, .6 if i % 2 else -.6), VERM if i % 3 else AZUL, None); T.f(poe_oval((i + .5) * .94 / 24, .082, .014, .006, -.6 if i % 2 else .6), CAL2, None)
    T.assenta(vario=.05, treme=.0006, grosso=.0); G = trama(folha(.94, .40, dens * 1.3, seed=107), .0050, '#ffffff', alto=.0009, sarja=1); lum = G.c.mean(-1, keepdims=True) / .62; F.c = np.clip(F.c * (.66 + .42 * lum), 0, .8); F.z = G.z; F.r = np.full_like(F.z, .92); return F


@feito
def festa_casa(tam=TAM):
    O, m, d = assado('festa_casa', lambda: _casa(tam)); T = Mao(O, m, d); T.pau(1, 'tear-poste', 'tear-escora', 'tear-garfo', 'tear-bola'); T.pau(0, 'tear-viga', 'tear-vara', 'ban-tabua', 'ban-longa'); T.pau(2, 'tear-pe', 'tear-mao'); T.cal('ban-pe', 'cad-encosto')
    T.pinta(VERM, 'cad-perna', 'cad-costa', 'cad-travessa', 'cad-trave', 'cad-ripa', 'cad-encosto', rug=.46)
    for y, h, c in ((.045, .010, AZUL), (.200, .016, AZUL), (.392, .010, AZUL), (.560, .010, AZUL), (.590, .004, OCRE), (.905, .022, '#2a2422')): [T.pinta(co, 'cad-perna', 'cad-costa', rug=.5, onde=lambda P, N, y=y, e=e: P_(e + .0008, e, np.abs(P[..., 1] - y))) for co, e in ((OCRE, h + .004), (c, h))]
    T.cola('cad-encosto', d_encosto(d), lambda P, N: (P[:, 0] + .2125, (P[:, 1] - .630) / math.cos(.085)), lambda P, N: np.abs(N[:, 2]) > .6); T.cola('cad-trave', d_corrida(.41, .042, d), lambda P, N: (P[:, 0] + .205, P[:, 1] + .021), lambda P, N: N[:, 2] > .7); T.cola('cad-assento', d_assento(d), lambda P, N: ((P[:, 0] + .225) * .345 / .45, (.231 - P[:, 2]) * .318 / .448))
    fr = lambda P, N: np.abs(N[:, 2]) > .7; ld = lambda P, N: np.abs(N[:, 0]) > .7; Fb = d_corrida(1.1, .050, d, VERM, AZUL, 111); T.cola('ban-tabua', Fb, lambda P, N: (P[:, 0] + .55, P[:, 1] - BH + .05), fr); T.cola('ban-tabua', Fb, lambda P, N: (P[:, 2] + .55, P[:, 1] - BH + .05), ld); T.cola('ban-pe', d_pe_banco(d), lambda P, N: (P[:, 0] + .165, P[:, 1]), fr); T.pinta(OCRE, 'ban-pe', onde=lambda P, N: (np.abs(N[..., 2]) <= .6).astype(F32))
    for a, b, c in ((.120, .128, VERM), (.134, .150, AZUL), (.156, .164, VERM)): T.pinta(c, 'ban-tabua', rug=.5, gasto=.3, sob='#9a6338', onde=lambda P, N, a=a, b=b: (N[..., 1] > .7) * P_(a, a + .0006, np.abs(P[..., 2])) * P_(b, b - .0006, np.abs(P[..., 2])))
    T.cola('est-pano', d_esteira(d), lambda P, N: (P[:, 0] + .385, .385 - P[:, 2])); Fc = folha(.776, .075, d * 1.2, '#b98a4c', True, 112); k = 62; u = .776 / k; q = forma(Fc, *[[(i * u, 0), (i * u + u * .55, 0), (i * u + u * 1.55, .075), (i * u + u, .075)] for i in range(-2, k + 1)]); Fc.poe(q, .0016, 'redondo', .004, 'soma'); Fc.pinta(q, VERM, .9); velha(Fc); T.cola('est-corda', Fc, lambda P, N: (P[:, 0] + .388, np.mod(np.arctan2(P[:, 2], P[:, 1]), TAU) * .0115))
    for y, h in ((1.20, .012), (.70, .012), (.30, .012)): [T.pinta(co, 'tear-poste', rug=.5, gasto=.2, onde=lambda P, N, y=y, e=e: P_(e + .0008, e, np.abs(P[..., 1] + .775 - y))) for co, e in ((CAL2, h + .022), (VERM, h + .014), (CAL2, h), (AZUL, h - .006))]
    T.pinta(VERM, 'tear-bola', 'tear-garfo', rug=.5); T.cola('pano', d_pano(d), lambda P, N: (P[:, 0] + .47, P[:, 1] - 1.135)); T.cola('pano-tras', d_pano(d), lambda P, N: (P[:, 0] + .47, P[:, 1] - 1.135), luz=.6); T.poe(t.pano(T, '#dccba4'), T.de('fio', 'fio-tras').astype(F32)); T.pinta('#c08a5e', 'peso', rug=.75, gasto=.2); T.pinta(CASTANHO, 'peso', rug=.7, onde=lambda P, N: P_(.0165, .016, np.abs(np.hypot(P[..., 0], P[..., 2]) - .028) * 4))
    a, n, o = T.fecha(.42, .20, ao=.78); L = O.lods; guarda('festa_casa', dict(festa_casa=dict(t=(a, n, o))), {'cadeira': dict(lods=L('cadeira'), anc=dict(assento=(0, .445, .007, .40, .40))), 'banco': dict(lods=L('banco'), anc=dict(assento=(0, BH, 0, 1.04, .30), apoio1=(0, BH, 0, 1.04, .30))), 'esteira-comer': dict(lods=L('esteira-comer'), anc=dict(apoio1=(0, .022, 0, .72, .72))), 'tear': dict(lods=L('tear')), 'tear-pano': dict(lods=L('tear-pano'))})


# ============================== THE POTTERY ==============================
ER = .50                                                   # (the bull's head, of the size of the hall's: a drinking horn is half of it)


def torcido(k, *pts, n=2): return [('p', a, b) for a, b in f.suave(pts, (len(pts) - 1) * n * k + 1)[1:]]   # (a line through these, as the thumb draws it)
def pote(fn, h): return f.perfil(*fn(8), h=h)[0], f.perfil(*fn(1), h=h)[1]   # (the high one finely curved, the light one through the same points)


def alca(O, m, nome, C, r, vezes=None, **q): return tubo(O, m, nome, C, r, 5, 8, vezes, up=(1, 0, 0), achata=.62, **q)


def _barro(tam):
    O = Obra(); ta, co, ja, rh, pr = 'taca', 'copinho', 'jarra', 'rhyton', 'prato'
    PC = pote(lambda k: [('p', .0008, 0), ('p', .040, 0), ('p', .0405, .005), *torcido(k, (.0405, .005), (.026, .011), (.0125, .024), (.0088, .046), (.0110, .068), n=1), *torcido(k, (.0110, .068), (.040, .083), (.0665, .108), (.0785, .142), (.0850, .1785)), ('p', .0826, .1800), *torcido(k, (.0826, .1800), (.0755, .142), (.0560, .100), n=1), ('p', .0008, .084)], .0009); torneado(O, ta, 'taca-c', PC, 20, k=220, peso=1.0)
    alca(O, ta, 'taca-a', [(0, .162, .0800), (0, .176, .098), (0, .160, .114), (0, .130, .104), (0, .113, .066)], [.0055, .0060, .0055, .0050, .0060], [at(r=s * PI / 2) for s in S2], peso=1.0)
    P, C = f.perfil(('p', .0008, 0), ('p', .0200, 0), ('r', .0205, .003, .5, 1), ('c', .0445, .0690, .05, 3), ('p', .0425, .0700), ('c', .0185, .0075, -.05, 2), ('p', .0008, .0065), h=.0006); torneado(O, co, 'copo-c', (P, C), 24, k=160, peso=1.1)
    # the jug: thrown, then its mouth drawn up into a beak while the clay is soft
    P, C = pote(lambda k: [('p', .0008, 0), ('p', .0470, 0), ('p', .0470, .006), *torcido(k, (.0470, .006), (.0720, .056), (.0890, .110), (.0835, .150), (.0580, .182), (.0305, .204)), *torcido(k, (.0305, .204), (.0290, .214), (.0345, .246), n=1), ('p', .0325, .2475), ('p', .0265, .206), ('p', .0008, .150)], .0012)
    def bico(m): V = m.V.copy(); q = f.passo(.200, .250, V[:, 1]); z = V[:, 2] / .035; e = np.clip(z, 0, 1.2) ** 1.6 * q; V[:, 1] += e * .046 - np.clip(-z, 0, 1) * q * .006; V[:, 2] += e * .040; V[:, 0] *= 1 - .50 * e; m = m.copia(); m.V = V; m.N = None; return m
    O.add(ja, 'jarra-c', bico(f.torno(P, 220)), f.fecha_normais(bico(f.torno_leve(C, 22)), 60), gaiola=.005, peso=1.1); alca(O, ja, 'jarra-a', [(0, .236, -.030), (0, .262, -.052), (0, .240, -.090), (0, .192, -.104), (0, .160, -.092), (0, .138, -.070)], [.0075, .0080, .0070, .0070, .0085], peso=1.0)
    P = f.perfil(('p', .0008, -.003), ('r', .0070, 0, .5, 2), ('p', .0008, .003), h=.0006); torneado(O, ja, 'jarra-b', P, 5, [at(s * .0078, .243, -.036) for s in S2], k=40, longe='nada')
    # the bull's head: carved in a dark stone, its muzzle gilt; it stands on its neck, and is drunk from by the lips
    import classico_b as cb
    pr_ = lambda V: (V @ rot_x(.40).T) * ER; H = cb._cabeca(); cx = ((-.3, -.5, -.3), (.3, .3, .6)); Rb = rot_x(.40); nn = Rb.T @ v3(0, -1, 0); Y_ = -.205; PESC = [cb.u(f.RoundCone((0, -.060, .035), Rb.T @ v3(0, -.215, .010), .098, .108), .05)]
    g = f.barro(H + PESC + [f.corta(f.Plane(nn * -Y_, nn, cx), .004)], .0034, it=3, pad=.03); g.V = pr_(g.V) - [0, Y_ * ER, 0]; O.add(rh, 'touro', g, f.fecha_normais(f.leve_de(g, 560, .0034 * ER * 1.6), 70), gaiola=.007, peso=1.0)
    M_ = lambda q: tuple(Rb @ np.asarray(q, float) * ER - [0, Y_ * ER, 0]); ch = [(.050, .030, .010), (.110, .062, .005), (.150, .125, .020), (.140, .195, .050), (.105, .250, .070)]
    for s, n in ((1, 'chifre'), (-1, 'chifre-e')): tubo(O, rh, n, [M_((x * s, y, z)) for x, y, z in ch], np.array([.030, .027, .021, .013, .003]) * ER, 8, 6, k=60, peso=1.0); tubo(O, rh, 'orelha' + n[6:], [M_((x * s, y, z)) for x, y, z in ((.080, -.020, -.004), (.120, -.026, .002), (.170, -.040, .012), (.205, -.056, .020))], np.array([.022, .032, .026, .004]) * ER, 7, 3, achata=.45, up=tuple(Rb @ v3(0, .2, 1)), k=40, peso=.9)
    PC = pote(lambda k: [('p', .0008, 0), ('p', .0520, 0), ('p', .0540, .006), *torcido(k, (.0540, .006), (.090, .0125), (.119, .0245), (.1300, .0335)), ('p', .1268, .0348), *torcido(k, (.1268, .0348), (.113, .0265), (.088, .0165), (.060, .0125)), ('p', .0008, .0115)], .0011); torneado(O, pr, 'prato-c', PC, 28, k=240, peso=.9); return O.grava(tam)


def polvinho(T, x, y, k, cor=CASTANHO, claro='#efe0bf'):
    """The octopus of these cups: a sack with two great eyes, eight arms that run out and roll, a row of suckers on each."""
    with T.em(x, y, k):
        for sg in S2:
            for a0, L, k1, k2, w in ((.95, .62, -.9, -8.5, .085), (.28, .98, -.5, -9.5, .095), (-.35, 1.02, .5, 9.5, .095), (-1.05, .66, .6, 9.0, .085)):
                q = np.linspace(0, 1, 60); an = a0 + k1 * q + k2 * q ** 4; Q = np.stack([np.cumsum(np.cos(an)) * L / 60 + .06, np.cumsum(np.sin(an)) * L / 60 - .04], 1) * [sg, 1]; T.l(Q, w * (1 - q) ** .75 + .020, cor); N = np.stack([-np.gradient(Q[:, 1]), np.gradient(Q[:, 0])], 1); N /= np.hypot(*N.T)[:, None]
                for i in range(8, 46, 5): e = (w * (1 - q[i]) ** .75) * .24; p = Q[i] - N[i] * e * .4 * sg * np.sign(k2); T.d(p[0], p[1], max(e, .008), claro, None)
        T.f(curva([(-.11, -.06), (-.125, .05), (-.17, .20), (-.13, .36), (.02, .42), (.14, .34), (.165, .20), (.125, .05), (.11, -.06), (0, -.12)], 8, True), cor, None); [T.d(s * .082, .015, .058, claro, None) or T.d(s * .078, .015, .027, cor, None) for s in S2]; [T.d(x, y, .017, claro, None) for x, y in ((0, .36), (-.075, .30), (.075, .30), (0, .25), (-.085, .19), (.085, .19), (0, .14))]


def anel_barro(F, *l): return fitas(F, *l)


def d_taca(dens):
    w = TAU * .070; F = folha(w, .182, dens * 1.4, OSSO, True, 121, .40); fitas(F, (0, .006, CASTANHO), (.012, .015, VERM), (.030, .034, CASTANHO), (.038, .041, VERM), (.045, .049, CASTANHO), (.064, .074, CASTANHO), (.079, .082, VERM), (.171, .182, CASTANHO), (.166, .1685, VERM)); T = Tela(F, CASTANHO, .0012); [polvinho(T, w * q, .126, .098) for q in (.25, .75)]
    for q in (0, .5, 1.0): coral(T, w * q, .092, .040, .15, VERM); T.d(w * q + .018, .150, .003, CASTANHO, None); T.d(w * q - .016, .146, .0025, CASTANHO, None)
    T.assenta(vario=.07, treme=.0004, grosso=.0002, seed=2); return velha(F)


def d_jarra(dens):
    w = TAU * .078; F = folha(w, .30, dens * 1.4, OSSO, True, 122, .42); T = Tela(F, CASTANHO, .0011); r = np.random.default_rng(3); n = 13
    for i in range(-1, n + 1):
        x = (i + .5) * w / n; h = .150 + .018 * (i % 3) - .010 * (i % 2); d_ = .010 * (1 if i % 2 else -1); L = curva([(x, .016), (x + d_ * .3, .07), (x + d_, h)], 40); L = L[np.linspace(0, len(L) - 1, 15).astype(int)]; c = CASTANHO if i % 3 else VERM; T.l(L, [.0024, .0020, .0012], c)
        for j in range(3, 14, 2):
            for s in S2: p = L[j]; e = (.036 - .0016 * j); T.l(curva([p, p + [s * e * .36, e * .55], p + [s * e * .46, e * 1.15]], 6), [.0012, .0042, .0006], c)
    T.assenta(vario=.08, treme=.0005, grosso=.0002, seed=4); fitas(F, (0, .008, CASTANHO), (.010, .013, VERM), (.186, .189, VERM), (.192, .204, CASTANHO), (.207, .210, VERM)); q = discos_(F, [((i + .5) * w / 20, .198, .0032) for i in range(20)]); F.pinta(q, OSSO, 1); return velha(F)


def d_prato(dens):
    F = folha(.26, .26, dens * 1.3, OSSO, seed=123, asp=.42); T = Tela(F, CASTANHO, .0014); a = np.linspace(0, TAU, 120, endpoint=False); C_ = lambda r: np.stack([.13 + r * np.cos(a), .13 + r * np.sin(a)], 1); T.f(C_(.130), CASTANHO, None); T.f(C_(.120), OSSO, None); T.f(C_(.116), VERM, None); T.f(C_(.112), OSSO, None); n = 12
    for i in range(n): b = TAU * i / n; e = mo.poe(mo.espiral(0, 0, .0125, .003, b, 1.4, 24), .13 + .092 * math.cos(b), .13 + .092 * math.sin(b)); T.l(e, .0036, CASTANHO); c = b + TAU / n; T.l(curva([(.13 + .1045 * math.cos(b), .13 + .1045 * math.sin(b)), (.13 + .092 * math.cos(b + PI / n), .13 + .092 * math.sin(b + PI / n)), (.13 + .0795 * math.cos(c), .13 + .0795 * math.sin(c))], 8), .0030, CASTANHO)
    T.f(C_(.070), VERM, None); T.f(C_(.066), OSSO, None); rosa(T, .13, .13, .052, CAL2, OCRE, VERM, 10); T.assenta(vario=.07, treme=.0004, grosso=.0002, seed=5); return velha(F)


@feito
def festa_barro(tam=TAM):
    O, m, d = assado('festa_barro', lambda: _barro(tam)); T = Mao(O, m, d); T.pinta(OSSO, 'taca-c', 'copo-c', 'jarra-c', 'prato-c', rug=.44, gasto=.05, sob='#c99a6c'); T.pinta(CASTANHO, 'taca-a', 'jarra-a', 'jarra-b', rug=.40, gasto=.08, sob='#b98a5e'); ang = lambda P: np.mod(np.arctan2(P[:, 0], P[:, 2]) + PI / 2, TAU); fora = lambda P, N: N[:, 0] * P[:, 0] + N[:, 2] * P[:, 2] > -.0002 * 0
    fr = lambda q: lambda P, N: (np.hypot(P[:, 0], P[:, 2]) > q(P[:, 1])); T.cola('taca-c', d_taca(d), lambda P, N: (ang(P) * .070, P[:, 1]), lambda P, N: (P[:, 1] < .082) | (N[:, 0] * P[:, 0] + N[:, 2] * P[:, 2] > 0)); T.pinta(CASTANHO, 'taca-c', rug=.4, onde=lambda P, N: ((P[..., 1] > .160) & (N[..., 0] * P[..., 0] + N[..., 2] * P[..., 2] <= 0)).astype(F32))
    T.cola('jarra-c', d_jarra(d), lambda P, N: (np.mod(np.arctan2(P[:, 0], P[:, 2]), TAU) * .078, np.minimum(P[:, 1], .205)), lambda P, N: N[:, 0] * P[:, 0] + N[:, 2] * P[:, 2] > 0); T.pinta(CASTANHO, 'jarra-c', rug=.4, onde=lambda P, N: P_(.236, .239, P[..., 1] - np.clip(P[..., 2] / .035, 0, 2.2) ** 1.3 * .020)); T.pinta(OSSO, 'jarra-b', rug=.4); T.cola('prato-c', d_prato(d), lambda P, N: (P[:, 0] + .13, .13 - P[:, 2]), lambda P, N: N[:, 1] > .1); T.pinta(CASTANHO, 'prato-c', rug=.5, onde=lambda P, N: ((N[..., 1] <= .1) & (np.hypot(P[..., 0], P[..., 2]) > .118)).astype(F32))
    pinga = lambda P: .050 + .006 * np.sin(np.arctan2(P[..., 0], P[..., 2]) * 5 + .6) + .003 * np.sin(np.arctan2(P[..., 0], P[..., 2]) * 3 + 2); T.pinta('#a8432c', 'copo-c', rug=.42, onde=lambda P, N: P_(-.0004, .0004, P[..., 1] - pinga(P))); T.pinta(CASTANHO, 'copo-c', rug=.42, onde=lambda P, N: P_(.0668, .0674, P[..., 1]))
    # the bull: near-black stone, shell-white lines cut in the brow, eyes of ochre
    Rb = rot_x(.40); Q = ((T.P / ER + F32((0, -.205, 0))) @ Rb).astype(F32); tq = T.de('touro'); T.poe(t.pedra(T, '#2c2926', '#4a433c', .30, .55) if hasattr(t, 'pedra') else t.tinta_terra(T, '#2c2926', .34, .05), T.de('touro', 'orelha', 'orelha-e').astype(F32)); T.rug[T.de('touro', 'orelha', 'orelha-e')] = .30
    import classico_b as cb
    cx, cy, cz, r = cb.OLHO; ax = np.abs(Q[..., 0]); e_ = np.sqrt((ax - cx) ** 2 + (Q[..., 1] - cy) ** 2 + (Q[..., 2] - cz) ** 2); ol = tq & (e_ < r + .0012); T.poe(t.tinta_terra(T, '#efe0bf', .25, .0), ol.astype(F32)); dq = np.sqrt((ax - cx - r * .85) ** 2 + (Q[..., 1] - cy - .001) ** 2 + (Q[..., 2] - cz - r * .42) ** 2); T.poe(t.tinta_terra(T, '#8c2f1c', .22, 0.), (ol & (dq < r * .62)).astype(F32)); T.poe(t.tinta_terra(T, '#120e0c', .18, 0.), (ol & (dq < r * .32)).astype(F32))
    x, z = Q[..., 0], Q[..., 2]; rr = np.hypot(x, z - .115); an = np.arctan2(x, z - .115); topo = tq & (Q[..., 1] > .0); lin = np.minimum(np.abs(rr - .034), np.minimum(np.abs(rr - .012), np.where((rr > .012) & (rr < .034), np.abs(np.mod(an * 8 / TAU + .5 + (rr - .012) * 14, 1) - .5) * TAU * rr / 8, 9))); q = topo * P_(.0026, .0018, lin); T.poe(t.tinta_terra(T, '#efe6d2', .45, .05), q.astype(F32)); zz = np.abs(np.mod((z - .180) / .022, 1) - .5) * .022; tr = topo & (z > .172) & (z < .330); T.poe(t.tinta_terra(T, '#efe6d2', .45, .05), (tr * P_(.0024, .0017, np.abs(ax - .010 - zz * .9))).astype(F32))
    T.poe(t.ouro(T), (tq * P_(.3405, .3425, z - .10 * (Q[..., 1] + .05))).astype(F32)); T.poe(t.ouro(T), T.de('chifre', 'chifre-e').astype(F32)); T.poe(t.ouro(T), (tq * P_(.0145, .0125, T.P[..., 1])).astype(F32)); a, n, o = T.fecha(.42, .20, ao=.85)
    L = O.lods; guarda('festa_barro', dict(festa_barro=dict(t=(a, n, o))), {k: dict(lods=L(k)) for k in ('taca', 'copinho', 'jarra', 'rhyton', 'prato')})


if __name__ == '__main__': A.main()
