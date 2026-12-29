# classico_festa_mao: the bench of the first cities' feast — what its wall (classico_festa_tacas.py) and all the rest (classico_festa.py) are made
# with: the pieces of a set, each with its name, its place in every model and its way to the far level (Obra); the painter who takes a piece by
# its name (Mao); the hands these people draw with everywhere — the running wave, the myrtle, the starfish, the weeds, the great octopus —; and the
# boards cut from a drawing (chapa). Everything drawn is a sheet in metres, read by the place on the piece and never by the uv.
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(AQUI), AQUI]
import forma as f, tinta as t, motivos as mo
from classico_plano import M, forma, discos_, borra, curva, fita, poe_oval, VERM, AZUL, OCRE, PRETO
from forma import Peca, TAU, mat, rot_x, rot_y, rot_z
from relevo import lin, hexa, srgb
from afresco import Mural
from scipy import ndimage as nd
from atelie import Atelie

TAM = next((int(a[4:]) for a in sys.argv if a.startswith('tam=')), 1024); sys.argv = [a for a in sys.argv if not a.startswith('tam=')]
A = Atelie('classico', grupo='corte', herois=('festa_tacas',), relevo=dict(festa_tacas=.4, festa_mesa=.45, festa_aparador=.45, festa_casa=.5, festa_barro=.5),
           Q=dict(festa_tacas=dict(a=62, n=('webp', 72), o=48), festa_mesa=dict(a=76, n=('webp', 72), o=56), festa_aparador=dict(a=76, n=('webp', 72), o=56), festa_casa=dict(a=66, n=('webp', 66), o=50), festa_barro=dict(a=78, n=('webp', 80), o=56)))
feito, assado, guarda = A.feito, A.assado, A.guarda
lin_ = lambda h: lin(hexa(h)); via = mo.via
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
    def grava(s, tam, longe=.45, perto=.022, mascaras=()):
        n = {m: sum(len(s.p[i].leve.tri()) * len(v) for i, v in l) for m, l in s.de.items()}; print('  triângulos', n, flush=True); d = f.empacota(s.p, tam, 4); print('  densidade %.0f' % d, flush=True); return s, f.grava(s.p, tam, mascaras, ao_longe=longe, ao_perto=perto), d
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
    """The painter's canvas, that takes a piece by its name (PP: each point's place and, fourth, how far along its line it lies on a thing thrown on the wheel)."""
    def __init__(s, O, m, d): super().__init__(m, d); s.O = O; s.PP = np.concatenate([s.P, m['s'][..., None].astype(F32)], -1) if 's' in m else s.P
    def de(s, *nomes): return np.isin(s.ids, [s.O.id[n] for n in nomes])
    def cola(s, nome, F, xy, onde=None, luz=1.0, rug=None):
        """The sheet F laid on a piece: xy(P, N) → where on it, metres."""
        m = s.de(nome); P, N = s.PP[m], s.NO[m]
        if onde is not None: q = onde(P, N); m[m] = q; P, N = P[q], N[q]
        if not len(P): return s
        x, y = xy(P, N); g = getattr(F, '_lida', None); k = .42 * F.px / s.dens
        if g is None: b = lambda a: nd.gaussian_filter(a, (k, k) + (0,) * (a.ndim - 2)) if k > .45 else a; g = F._lida = (b(F.c), F.r, F.m, b(F.z))
        X = np.asarray(x, F32) * F.px - .5; Y = np.clip((F.h - np.asarray(y, F32)) * F.py - .5, 0, F.ny - 1); X = np.mod(X, F.nx) if F.em_x else np.clip(X, 0, F.nx - 1); q = lambda I: nd.map_coordinates(I, [Y, X], order=1, mode='grid-wrap' if F.em_x else 'nearest')
        s.cor[m] = np.stack([q(g[0][..., j]) for j in range(3)], -1) * luz; s.rug[m] = q(g[1]) if rug is None else rug; s.met[m] = q(np.asarray(g[2], F32)) > .5; s.alt[m] = q(g[3]); return s
    def pinta(s, cor, *nomes, rug=.62, gasto=.12, sob='#d8c7a2', seed=0, onde=None):
        """Earth paint on whole pieces (onde(P, N) a part of them)."""
        m = s.de(*nomes).astype(F32); m = m if onde is None else m * onde(s.PP, s.NO); return s.poe(t.tinta_terra(s, cor, rug, gasto, sob, seed), m)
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


def estrela(T, x, y, R, g, cor=VERM, n=5):
    """A sea star, its arms a little bent, a row of beads down each."""
    p = []
    for i in range(n): a = g + TAU * i / n; p += [(x + R * math.cos(a) * 1.0 + R * .10 * math.cos(a + PI / 2), y + R * math.sin(a) + R * .10 * math.sin(a + PI / 2)), (x + R * .34 * math.cos(a + PI / n), y + R * .34 * math.sin(a + PI / n))]
    T.f(curva(p, 6, True), cor, True, R * .055)
    for i in range(n):
        a = g + TAU * i / n
        for q in (.25, .45, .64): T.d(x + R * q * math.cos(a + .05 * q), y + R * q * math.sin(a + .05 * q), R * .055 * (1.25 - q), CAL2, None)
# ---- against a wall ----
FOLGA = .065   # (how far off a room's wall a piece set against it stands: its plinth, its slabs and its bands come out of it up to 7 cm — inside a row of shelves with its back on the plaster one saw them, among the cups)


def afasta(L, fecha=None):
    """The levels of a piece, moved FOLGA off the wall. fecha(P): of the edges at its very back (their points), those that go on to the wall and close the slit; the colour is the edge's."""
    r = []
    for V, N, U, F in L:
        V, F = np.array(V, float), np.asarray(F).reshape(-1, 3); z0 = V[:, 2].min(); n = len(V)
        if fecha is None: r.append((V + [0, 0, FOLGA], N, U, F)); continue
        _, w = np.unique(np.round(V, 5), axis=0, return_inverse=True); w = w.ravel(); E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); a, b = w[E].T; k = np.minimum(a, b) * n + np.maximum(a, b); _, i, c = np.unique(k, return_inverse=True, return_counts=True)
        e = E[(c[i.ravel()] == 1) & (V[E][..., 2] < z0 + .009).all(1) & (N[E][..., 2] > -.5).all(1)]; e = e[fecha(V[e])]; u, j = np.unique(e, return_inverse=True); j = j.reshape(-1, 2) + n; P = V[u] * [1, 1, 0] + [0, 0, z0 - FOLGA]; q = N[u] * [1, 1, 0]
        r.append((np.concatenate([V, P]) + [0, 0, FOLGA], np.concatenate([N, f.nrm(q + 1e-12)]), np.concatenate([U, U[u]]), np.concatenate([F, np.stack([e[:, 1], e[:, 0], j[:, 0]], 1), np.stack([e[:, 1], j[:, 0], j[:, 1]], 1)])))
    return r
# ============================== THE WALL OF A THOUSAND CUPS (2.4 × 0.35 × 2.1) ==============================
# Six rows of plastered boards in three bays between four red columns that taper downward; under every board the edge hangs in a wave turned
# over — each hollow of it one cup's place —, along every board the running spiral with its eyes of gold; the two sides deep as the sea, the
# middle red as earth, and in the middle, at the eye's height, the great niche in its grotto of wavy bands. On top, two birds in the myrtle
# before a lily. Behind the cups that stand, the shapes of others are painted: a wall of cups before the first one is laid.
W_, D_, H_ = 2.40, .35, 2.10; PAS = .110; BL, BC, PO = 6 * PAS, 7 * PAS, .0775; XL = (BC + BL) / 2 + PO     # (one cup's place; a side bay, the middle one, a post; the side bays' middles)
baixo, cima = (lambda x, y, z: at(x, y, z, 0, PI / 2)), (lambda x, y, z: at(x, y, z, 0, -PI / 2))


def quina(h, r, z=0., n=6):
    """The front of a board h high, its two edges eased by r: (dense, few)."""
    a = np.linspace(0, PI / 2, n + 1); de = np.concatenate([[(-h, z - .024)], np.stack([-h + r - r * np.cos(a), z - r + r * np.sin(a)], 1), np.stack([-r + r * np.sin(a), z - r + r * np.cos(a)], 1), [(0, z - .012)]]); po = [(-h, z - .012), (-h, z - r), (-h + r * .29, z - r * .29), (-h + r, z), (-r, z), (-r * .29, z - r * .29), (0, z - r), (0, z - .012)]; return de, po


def _onde(m, folga=3):
    """The box a mask fills (a small figure on a long sheet: only there is there work)."""
    L, C = np.any(m > 0, 1).nonzero()[0], np.any(m > 0, 0).nonzero()[0]; return None if not len(L) else (slice(max(0, L[0] - folga), L[-1] + folga + 1), slice(max(0, C[0] - folga), C[-1] + folga + 1))


def _tinge(F, m, cor, k=1., asp=.5, metal=0.):
    g = _onde(m)
    if g is None: return m
    q = m[g] * k; F.c[g] += (lin_(cor) - F.c[g]) * q[..., None]; F.r[g] += (asp - F.r[g]) * q; F.m[g] = np.where(q > .5, metal, F.m[g]); return m


def _doura(F, m): return _tinge(F, m, '#f2c25c', 1, .30, 1.)


def _alto(F, m, h, larg, jeito='redondo', base=0., sombra=.35):
    """A thing laid on the crest: raised with its own section, a dark hair about it where it covers what is under."""
    e = int(.0040 * F.px) + 3; g = _onde(m, e)
    if g is None: return m
    q = m[g]; d = nd.distance_transform_edt(q > .5) / F.px
    if sombra: roda = np.clip(nd.gaussian_filter(q, .0016 * F.px) * 2, 0, 1) * (1 - q); F.c[g] *= (1 - roda * sombra)[..., None]
    x = np.clip(d / larg, 0, 1); s = dict(redondo=np.sqrt(np.clip(1 - (1 - x) ** 2, 0, 1)), folha=np.sqrt(np.clip(1 - (1 - x) ** 2, 0, 1)) * (.55 + .45 * x), cordao=np.sin(np.clip(d / (2 * larg), 0, 1) * PI / 2) ** .7)[jeito]; F.z[g] = np.where(q > .5, base + s * h, F.z[g]); return m


def _risca(F, m, fundo, cor=None, k=.9, asp=.5): g = _onde(m); F.z[g] -= m[g] * fundo; return _tinge(F, m, cor, k, asp) if cor else m
_fio = lambda F, q, w, pontas=(1, 1): F.mascara(lambda C, P: C.drawPath(fita(q, w, pontas), P))


def _vaga(F, cx, cy, r, vira):
    """A wave that breaks: its body, the thread that winds into the gilt eye."""
    s = -1 if vira else 1; t_ = np.vstack([mo.bez((-2.9, -1.05), (-1.9, -1.02), (-1.42, -.30), (-.80, .42), 24)[:-1], mo.espiral(0, 0, .904, .17, 2.658, -1.55, 90)]); p = lambda q: np.asarray(q, float) * [s * r, r] + [cx, cy]
    corpo = np.maximum(discos_(F, [(cx, cy, r * .99)]), forma(F, p(np.vstack([mo.bez((-2.9, -1.12), (-1.9, -1.02), (-1.42, -.30), (-.80, .42), 24), [(0, 0), (.9, -.4), (1.35, -1.12)]])))); _alto(F, corpo, .0055, .010, base=.003); _tinge(F, corpo, '#2e6c8e'); w = np.interp(np.linspace(0, 1, len(t_)), [0, .22, .5, 1], [.05, .34, .27, .12]) * r; m = _fio(F, p(t_), w); _alto(F, m, .0062, r * .11, 'cordao', .0070); _tinge(F, m, '#f3e7cb', 1, .45); o = discos_(F, [(cx, cy, r * .20)]); _alto(F, o, .0055, r * .18, base=.0080); _doura(F, o); return np.maximum(corpo, m)
MAR = ('#2b5873', '#366882', '#477d93', '#6095a4', '#7eafb6', '#a0c6c3'); BRASA = ('#8a2c1e', '#a13a26', '#b44a30', None, None, '#d2764c')     # (the sides from the deep to the light, the middle from the ember to the clay)
mistura = lambda a, b, k: '#%02x%02x%02x' % tuple(int(round(float(q) * 255)) for q in srgb(lin_(a) * (1 - k) + lin_(b) * k))


def polvo(T, F, x, y, k, corpo, claro, seed=2, bracos=None):
    """The octopus of the great niche: its head like a pear, two eyes, eight arms that open and wind each its own way, the suckers along them (bracos: the four of one side — five points, the turn of the curl, its radius, the arm's width)."""
    r = np.random.default_rng(seed); fora = mistura(corpo, '#120d0b', .55)
    B = bracos or [((.10, .02), (.42, .12), (.80, .52), (1.18, .60), (1.42, .30), -1.25, .17, .115), ((.12, -.06), (.52, -.10), (.98, .06), (1.34, -.02), (1.50, -.30), 1.05, .15, .11), ((.10, -.14), (.36, -.34), (.80, -.36), (1.12, -.50), (1.02, -.72), -1.30, .14, .105), ((.05, -.18), (.14, -.46), (.42, -.66), (.62, -.70), (.70, -.52), 1.15, .125, .10)]
    bra = []
    for v in (0, 1):
        for j, (a, b, c, d, e, vo, R, w) in enumerate(B):
            p = curva([(q[0] + r.normal() * .02, q[1] + r.normal() * .02) for q in (a, b, c, d, e)], 16); t_ = p[-1] - p[-2]; an = math.atan2(t_[1], t_[0]); sg = np.sign(vo); ce = p[-1] + R * np.array([math.cos(an + sg * PI / 2), math.sin(an + sg * PI / 2)]); sp_ = mo.espiral(*ce, R, R * .16, an - sg * PI / 2, vo, 60); P = np.vstack([p, sp_[1:]]); P = P * [-1, 1] if v else P; w_ = np.interp(np.linspace(0, 1, len(P)), [0, .12, .5, .85, 1], [w * 1.25, w * 1.3, w * .95, w * .5, w * .22]); bra.append((P, w_, sg * (-1 if v else 1)))
    with T.em(x, y, k):
        for P, w_, sg in bra: T.l(P, w_ + .035, fora)
        for P, w_, sg in bra: T.l(P, w_, corpo)
        for P, w_, sg in bra:   # (the suckers, on the belly's side of each arm)
            s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); q = .16
            while q < s[-1] - .03: i = np.searchsorted(s, q); t_ = f.nrm((P[min(i + 1, len(P) - 1)] - P[i - 1])[None])[0]; c = P[i] + np.array([-t_[1], t_[0]]) * sg * w_[i] * .16; T.d(*c, w_[i] * .245, claro, None); T.d(*c, w_[i] * .10, fora, None); q += w_[i] * .66 + .008
        H = curva([(0, -.24), (.16, -.14), (.185, .04), (.135, .17), (.215, .36), (.20, .60), (.095, .80), (0, .86), (-.095, .80), (-.20, .60), (-.215, .36), (-.135, .17), (-.185, .04), (-.16, -.14)], 10, True); L_ = curva([(.150, .130), (.135, .17), (.215, .36), (.20, .60), (.095, .80), (0, .86), (-.095, .80), (-.20, .60), (-.215, .36), (-.135, .17), (-.150, .130)], 10); T.f(H, corpo, None); T.l(L_, .032, fora)
        with T.corte(H): T.lava(np.array([(-.5, -.3), (-.12, -.3), (-.16, .3), (-.10, .9), (-.5, .9)]), fora, .35, .06); T.lava(np.array([(.02, .42), (.14, .40), (.13, .62), (.03, .64)]), claro, .20, .05); [T.l(curva([(-a, b + .035), (0, b - .02), (a, b + .035)], 8), [.004, .017, .004], claro) for a, b in ((.075, .72), (.115, .63), (.135, .54), (.140, .45), (.130, .36), (.100, .28))]
        for s_ in S2: T.f(poe_oval(s_ * .098, .075, .078, .066, s_ * .5), claro, fora, .018); T.f(poe_oval(s_ * .098, .075, .050, .042, s_ * .5), '#c8862c', None); T.d(s_ * .098, .075, .026, '#1a1210', None)
    return bra


def erva(T, x, y, H, a, cor, seed=0):
    """A weed of the sea floor: two thin stems that sway, their narrow leaves by pairs, all of it bending one way."""
    r = np.random.default_rng(seed + 60); fora = mistura(cor, '#1d2418', .72); clara = mistura(cor, '#efe2b4', .55); s0 = 1 if r.random() < .5 else -1
    for j, (k, d) in enumerate(((1., 0.), (.66, .34 * s0))):
        n = 40; q = np.linspace(0, 1, n); an = a + d * (1 - q * .5) + .42 * s0 * np.sin(q * 3.6 + .4); P = np.stack([x + np.cumsum(np.cos(an)) * H * k / n, y + np.cumsum(np.sin(an)) * H * k / n], 1); T.l(P, [H * .026, H * .010], fora)
        for i in range(5, n, 4):
            for e in S2: b = an[i] + e * (.62 - .25 * q[i]); L = H * k * (.21 - .11 * q[i]); Q = curva([P[i], P[i] + np.array([math.cos(b), math.sin(b)]) * L * .55, P[i] + np.array([math.cos(b - e * .35), math.sin(b - e * .35)]) * L], 6); T.f(fita(Q, [H * .010, H * .040, H * .034, H * .003]), cor if (i // 4 + (e > 0)) % 2 else mistura(cor, clara, .45), fora, H * .008)


def lascas(T, *nomes, cor='#d9c7a0', k=1., seed=11):
    """Where the hands and the years took the paint: small chips, most of them along the edges, the lime under them, never on gold."""
    m = T.de(*nomes) & (T.met < .5); P = T.P[m]; n = t.ruido(P, .022, seed, 4, .6); g = t.ruido(P, .30, seed + 3, 2); e = nd.maximum_filter(T.aresta, 5)[m]; q = n + .16 * e + .16 * (g - .5); c = np.zeros(T.rug.shape, F32); c[m] = np.clip((q - .800 + .01 * (k - 1)) / .012, 0, 1); b = nd.gaussian_filter(c, 1.2); T.poe(t.tinta_terra(T, cor, .78, .02), c); T.alt -= c * F32(.00035); T.cor *= (1 - .30 * np.clip(b - c, 0, 1))[..., None]; print('  lascas %.2f%%' % (100 * c[m].mean()), flush=True); return T


def chapa(H, D, w, h, esp, quinas=300, miolo=60, passo_=.0020, tol=.0011):
    """A plate sawn along an outline, its edge square: H its relief, D how far inside each point is (both w × h metres, the first row the top), its foot at the
    origin. The light one's front faces straight out everywhere, so the drawing falls on it as it was drawn, to the very edge."""
    from skimage import measure; n, m = H.shape; px = m / w; le = lambda I, P: f.le_img(I, P[:, 0] + w / 2, P[:, 1], w, h, False); k = max(1, int(round(passo_ * px))); X, Y = np.meshgrid((np.arange(0, m, k) + .5) / px - w / 2, h - (np.arange(0, n, k) + .5) / px, indexing='ij'); g = f.grade(np.stack([X, Y, esp / 2 + H[::k, ::k].T], -1), vira=True); q = D[::k, ::k].T.ravel() > -.006; g.F = g.F[q[g.F].all(1)]; frente = f.enxuga(g)
    cs = [c for c in measure.find_contours(np.pad(D, 1, constant_values=-1), 0) if len(c) > 24]; L = sum(map(len, cs)); pts = []
    for c in cs: c = np.stack([(c[:, 1] - .5) / px - w / 2, h - (c[:, 0] - .5) / px], 1); a = measure.approximate_polygon(c, tol); nn = max(8, int(quinas * len(c) / L)); pts.append((f.reparte(c, nn + 1) if len(a) > nn * 1.15 else a)[:-1])
    gx, gy = np.meshgrid(np.linspace(-w / 2, w / 2, miolo), np.linspace(0, h, max(3, int(miolo * h / w)))); q = np.stack([gx.ravel(), gy.ravel()], 1); q = q[le(D, q) > w / miolo * .42]; bor, seg, T_ = f._costura([], pts, q); P = np.concatenate([bor, q]); T_ = T_[le(D, P[T_].mean(1)) > 0]; a, b = P[T_[:, 1]] - P[T_[:, 0]], P[T_[:, 2]] - P[T_[:, 0]]; cr = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]; T_, cr = T_[np.abs(cr) > 1e-10], cr[np.abs(cr) > 1e-10]; T_ = np.where(cr[:, None] < 0, T_[:, ::-1], T_)
    z = esp / 2 + le(nd.gaussian_filter(H, .004 * px), P); z[:len(bor)] = esp / 2; one = lambda V, s: np.tile([0., 0, s], (len(V), 1)); V = np.concatenate([P, z[:, None]], 1); fr = f.Malha(V, T_, uv=P + [w / 2, 0], N=one(V, 1)); Vb = np.concatenate([P, 0 * z[:, None] - esp / 2], 1); tr = f.Malha(Vb, T_[:, ::-1], uv=P + [w / 2, 0], N=one(Vb, -1)); be, y0 = [], h * 1.05
    for i0, k_ in seg:   # (the sawn edge: strips of its own in the picture)
        i = np.concatenate([np.arange(k_) + i0, [i0]]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(bor[i], axis=0), axis=1))]); co = np.unique(np.searchsorted(s, np.linspace(0, s[-1], max(1, math.ceil(s[-1] / (w * .45))) + 1)).clip(0, k_))
        for a, b in zip(co[:-1], co[1:]):
            e = i[a:b + 1]; Q = np.stack([np.concatenate([bor[e], np.full((len(e), 1), zz)], 1) for zz in (esp / 2, -esp / 2)], 1); r = f.grade(Q, uv=np.stack([np.stack([s[a:b + 1] - s[a]] * 2, 1), np.broadcast_to([y0 + esp, y0], (len(e), 2))], -1)); y0 += esp * 1.6; t_ = r.tri(); nr = np.cross(r.V[t_[:, 1]] - r.V[t_[:, 0]], r.V[t_[:, 2]] - r.V[t_[:, 0]]); c, u, l_ = r.V[t_].mean(1)[:, :2], f.nrm(nr)[:, :2] * .003, np.linalg.norm(nr, axis=1); fora = (l_ * (le(D, c - u) - le(D, c + u))).sum() > 0; r.F = t_ if fora else t_[:, ::-1]     # (which way is out, told by the whole strip: its first bit alone, where the board is cut for its mirrored half, reads nothing)
            be.append(f.fecha_normais(r, 50))
    al = f.junta(frente, frente.move(np.diag([1., 1, 0, 1])).move(at(z=-esp / 2)), *[f.Malha(b.V, b.F) for b in be]); return al, f.junta(fr, tr, *be)
