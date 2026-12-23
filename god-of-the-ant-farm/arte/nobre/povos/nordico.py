# nordico: the Norse hall's heroes — «a floresta entalhada» (planos/vitrine-pecas.md §4): the post carved with beasts from its iron foot to the
# wall-plate, the dragon's head that holds each beam, the ship's prow behind the throne, the high seat, its two pillars. Oak darkened with
# tar where the hand never comes and honey where it does, deep red and black in the grounds, ochre in the beasts, gold only in beads and eyes.
#   VENV/bin/python arte/nobre/povos/nordico.py coluna [proa …] [ver] [tinta]     (arte/nobre/LEIA.md; NOBRE_RASCUNHO: the draft folder)
#   … nordico.py pacote | mais
import math, os, sys, time
import numpy as np
from scipy import ndimage as nd
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (AQUI, os.path.dirname(AQUI)) if p not in sys.path]
import forma as f, tinta as t
import nordico_talha as nt
from atelie import Atelie
from cores import NORDICO as COR
from forma import mat, Peca, rot_x, rot_y, rot_z, v3, u, tira, le_img, nrm, passo
TAU = 2 * math.pi
A = Atelie('nordico', herois=('trono',), Q=dict(deus=dict(a=36, n=34, o=50), trono=dict(a=25, n=23, o=38), proa=dict(a=42, n=40, o=58)), Q0=dict(a=48, n=50, o=68), relevo=dict(trono=.85, coluna=.35, proa=.35))  # (the seat at the full measure, coarser on the wire; the others at half of it)
feito, assado, guarda = A.feito, A.assado, A.guarda
AMAR, VERM, PRET, AZUL = '#a8742a', '#641d12', COR['preto'], '#29435e'  # (the red as it is after a winter of smoke)


# ------------------------------ the post ------------------------------
RF, HF = .262, 3.30; WF = math.pi * RF  # (the shaft's radius; a length of it: one on the outer posts, two on the inner ones; half its round — the picture comes twice)


def desenho_fuste(ppm):
    """Half the round of the post, 3.14 tall: two great beasts, one over the other, each with a serpent at its throat."""
    w, h = WF, HF - .16; T = nt.Talha(w, h, ppm, True, fundo_cor=VERM, alto=.027); T.recheio = (.040, .0105, None)
    nt.fera(T, w * .50, .76, 1.04, cor=AMAR, pele='escama', mole=1.12); nt.fera(T, w * .50, 2.34, 1.04, True, cor=AMAR, pele='escama', mole=1.12)
    nt.serpe(T, [(w * .95, .03), (w * .55, .09), (w * .10, .26), (w * -.12, .50), (w * .20, .78), (w * .62, .86), (w * .95, 1.04), (w * .98, 1.28), (w * .66, 1.50), (w * .22, 1.53), (w * -.02, 1.36), (w * .02, 1.16), (w * .18, 1.06)], .030, AZUL, 'perola', .17, True)
    nt.serpe(T, [(w * .10, 1.60), (w * .45, 1.67), (w * .92, 1.86), (w * 1.10, 2.10), (w * .80, 2.36), (w * .38, 2.44), (w * .05, 2.62), (w * .02, 2.88), (w * .34, 3.08), (w * .78, 3.10), (w * 1.02, 2.94), (w * .98, 2.74), (w * .82, 2.64)], .030, AZUL, 'perola', .17)
    return T.campos()


def corda(ang, y, y0, y1, n=22, alto=.017):
    """A twisted rope round a post between two heights → (metres out, 0..1 where it is)."""
    k = np.clip((y - y0) / (y1 - y0), 0, 1); d = np.sqrt(np.clip(1 - (2 * k - 1) ** 2, 0, 1)); s = np.abs(np.sin(ang * n / 2 + (k - .5) * 2.2)) ** .6; return alto * d * (.30 + .70 * s), (d > 0).astype(np.float32)


def casca(fn, u, v, uv, A=None, fecha=False):
    """A skin from its points fn(u, v) → (P, masks): facing u × v. uv(u, v) metres."""
    U, V = np.meshgrid(u, v, indexing='ij'); P, M = fn(U, V); return f.grade(P, uv=uv(U, V), A={k: np.broadcast_to(q, U.shape).ravel() for k, q in M.items()})


def macio(c, r):
    """A board's drawing without its small cuts: what a light model keeps of it (r metres of blur)."""
    return dict(c, h=nd.gaussian_filter(c['h'], r * c['h'].shape[0] / c['alt'], mode=('nearest', 'wrap' if c['roda'] else 'nearest')))


def talhado(m, tri, peso=None):
    """The light one of a carved skin: the same skin with its relief, cut down to tri triangles, its uv kept."""
    return f.fecha_normais(f.decima(f.Malha(m.V, m.tri(), uv=m.uv), tri, uv='mantem', peso=peso), 110)


MK = ('r', 'g', 'b', 'pt', 'ouro', 'ferro', 'pedra')
def _zeros(M, sh): return {k: np.broadcast_to(M.get(k, 0.), sh) for k in MK}


def mascarao(ppm):
    """The capital's face, a quarter of its round: a bearded beast-man of the woods, eyes wide, his moustache growing into the knot that holds the beam."""
    w, h = .52, .74; T = nt.Talha(w, h, ppm, False, fundo_cor=VERM, alto=.030); c = w / 2; T.recheio = (.016, .006, None)
    for s in (-1, 1):
        X = lambda q: [(c + s * a, b) for a, b in q]
        T.fio(X([(.014, .300), (.065, .288), (.140, .252), (.205, .190), (.212, .110), (.140, .066), (.060, .100), (-.030, .185), (-.095, .150), (-.085, .060), (-.02, .030)]), np.array([.020, .030, .032, .028, .024, .022, .021, .020, .018, .013, .004]), AMAR, 'risca')
        T.fio(X([(.03, .245), (.05, .16), (.10, .11), (.165, .035), (.225, .060), (.246, .17), (.240, .30), (.238, .42), (.20, .50)]), np.array([.017, .018, .018, .017, .016, .015, .014, .012, .004]), AZUL, 'perola')
        T.fio(X([(.012, .415), (.040, .495), (.10, .535), (.175, .530), (.222, .485), (.236, .55), (.21, .635), (.14, .675), (.075, .655), (.072, .60), (.115, .592)]), np.array([.024, .031, .034, .031, .023, .021, .022, .021, .019, .016, .005]), AMAR, 'risca', nivel=1.15)
        olho = f.suave(X([(.040, .432), (.085, .470), (.135, .478), (.178, .452), (.135, .428), (.085, .420)]), 50, True); T.forma(X([(.022, .425), (.08, .492), (.14, .502), (.200, .455), (.14, .405), (.08, .398)]), None, 1.0, .010, .016); T.forma(olho, '#cfa24a', 1.2, .014, .012); a = np.linspace(0, TAU, 40, endpoint=False); T.forma(np.stack([c + s * (.098 + .021 * np.cos(a)), .448 + .021 * np.sin(a)], 1), PRET, 1.3, .017, .014)
        T.forma(X([(.055, .395), (.12, .385), (.175, .40), (.19, .36), (.15, .318), (.09, .31), (.05, .335)]), None, .95, .013, .025, sulcos=[(np.array(X([(.07, .372), (.12, .36), (.165, .375)])), .003, .5)])
    T.forma([(c - .020, .50), (c - .030, .42), (c - .052, .345), (c - .040, .312), (c, .300), (c + .040, .312), (c + .052, .345), (c + .030, .42), (c + .020, .50), (c, .525)], None, 1.3, .020, .026, sulcos=[(np.array([(c - .030, .322), (c - .040, .345)]), .006, .8), (np.array([(c + .030, .322), (c + .040, .345)]), .006, .8), (np.array([(c, .36), (c, .50)]), .0025, .35)]); T.voluta(c, .60, .040, 1, 0, AMAR, 1.2, 1.3, True); T.voluta(c, .690, .024, 1, 0, None, 1.1, 1.2, True); return T.campos()


HB, HC = .62, 1.02
def _coluna(tam):
    fino = tam >= 1024; k = 1. if fino else .5; ppm = int(1000 * (1 if fino else .55)); c = desenho_fuste(ppm); W = WF; cm = macio(c, .0045); g = .004  # (the halves overlap a hair: no light through the seam)
    def fuste(a, y, c=c):  # (a: metres round, from the back seam)
        an = a / RF; h, M = nt.le(c, a, y - .08); d = nt.passo(.078, .083, y) * nt.passo(HF - .078, HF - .083, y); r1, _ = corda(an, y, .0, .078); r2, _ = corda(an, y, HF - .078, HF, 22); r = RF + h * d + r1 + r2 + .004; M = {q: v * (d > .5) for q, v in M.items()}; P = np.stack([r * np.sin(an), y, r * np.cos(an)], -1); return P, _zeros(M, a.shape)
    nu, nv = int(W * 1150 * k), int(HF * 1000 * k); uvf = lambda a, y: np.stack([a, y], -1); al = casca(fuste, np.linspace(-g * 2, W + g * 2, nu), np.linspace(0, HF, nv), uvf); le = talhado(casca(lambda a, y: fuste(a, y, cm), np.linspace(-g, W + g, 150), np.linspace(0, HF, 520), uvf), 1420); p1 = Peca('fuste', al, le, [np.eye(4), mat(rot_y(math.pi))], id=1, gaiola=.016, modelo='coluna')
    # --- the foot: a stone under it, the oak that swells, two iron hoops and the straps that tie them, a knot in every field
    kn = nt.Talha(.255, .24, ppm, False, fundo_cor=VERM, alto=.016); q = f.suave([(.128, .222), (.052, .165), (.032, .085), (.090, .030), (.150, .080), (.205, .165), (.235, .105), (.190, .035), (.110, .075), (.060, .175), (.030, .200), (.022, .150), (.075, .105), (.165, .120), (.220, .200), (.170, .215)], 300, True); kn.fio(q, .0125, AMAR, 'veio', fecha=True, liso=False); kn.recheio = (.014, .005, None); kn = kn.campos()
    PB, CB = f.perfil(('p', .372, 0), ('p', .372, .070), ('r', .352, .100, .35), ('p', .322, .100), ('r', .312, .36, .10), ('r', .276, .56, .06), ('p', .274, HB))
    def pe(a, v): return a
    nv = int(900 * k) + 200; s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(PB, axis=0), axis=1))]); R0 = .352; NG = 8; arco = TAU / 4
    def base(a, vv):
        an = a / R0 - arco / 2; r = np.interp(vv, s, PB[:, 0]); y = np.interp(vv, s, PB[:, 1]); w = TAU / NG; q = ((an + w / 2) % w) / w; x = (q - .5) * w * .312; ped = y < .0995; d = np.zeros_like(y); fe = np.zeros_like(y); M = {}
        d += np.where(ped, .0025 * np.sin(an * 40 + y * 90) * np.sin(y * 60 + an * 9), 0)
        for y0, y1 in ((.118, .178), (.452, .512)): b = nt.passo(y0, y0 + .003, y) * nt.passo(y1, y1 - .003, y) * (~ped); d = np.maximum(d, b * (.0085 + .002 * (np.abs(y - (y0 + y1) / 2) > .022))); fe = np.maximum(fe, b > .4)
        larg = .017 + .010 * np.exp(-((y - .315) / .035) ** 2); st = nt.passo(larg, larg - .003, np.abs(np.abs(x) - .312 * w / 2)) * (y > .16) * (y < .47); d = np.maximum(d, st * .0065); fe = np.maximum(fe, st > .4)
        for yy in (.148, .482, .315): rr = np.hypot(np.abs(x) - .312 * w / 2, y - yy); d = d + .008 * np.sqrt(np.clip(1 - (rr / .011) ** 2, 0, 1)); rr = np.hypot(x, y - yy) + (.0 if yy != .315 else 9); d = d + .008 * np.sqrt(np.clip(1 - (rr / .009) ** 2, 0, 1))
        h, K = nt.le(kn, x + .1275, y - .192); lim = (np.abs(x) < .312 * w / 2 - larg - .004) & (y > .184) & (y < .446); d = np.where(lim, h + .000, d); M = {q_: v * lim for q_, v in K.items()}; r1, on = corda(an, y, .535, HB, 22, .014); d = d + r1; M['ferro'] = fe * (fe > .5); M['pedra'] = ped.astype(np.float32); rr = r + d; return np.stack([rr * np.sin(an), y, rr * np.cos(an)], -1), _zeros(M, y.shape)
    uvb = lambda a, v: np.stack([a, v], -1); La = arco * R0; vs = np.unique(np.concatenate([np.linspace(0, s[-1], nv), s[[np.abs(PB - c_).sum(1).argmin() for c_ in CB]]])); al = casca(base, np.linspace(0, La, int(700 * k)), vs, uvb); le = talhado(casca(base, np.linspace(0, La, 60), np.unique(np.concatenate([np.linspace(0, s[-1], 170), s[[np.abs(PB - c_).sum(1).argmin() for c_ in CB]]])), uvb), 400); p2 = Peca('pe', al, le, f.giros(4), id=2, gaiola=.012, modelo='base')
    # --- the capital: round where it leaves the shaft, square under the beam; the four faces; the block over them, notched
    mk = mascarao(ppm); PC = np.array([(.0, .264), (.09, .266), (.16, .280), (.40, .322), (.66, .345), (.86, .352), (.875, .352)]); yc = f.suave(PC, 200)
    mkm = macio(mk, .0045)
    def cap(a, v, mk=mk):
        an = a / .345 - math.pi / 4; b = np.interp(v, yc[:, 0], yc[:, 1]); e = np.interp(v, [0, .10, .5, .86], [2, 2, 3.4, 7]); r = b / (np.abs(np.cos(an)) ** e + np.abs(np.sin(an)) ** e) ** (1 / e); h, M = nt.le(mk, a / (.345 * math.pi / 2) * .52, v - .115); d = nt.passo(.112, .118, v) * nt.passo(.858, .852, v); lado = nt.passo(0, .012, a) * nt.passo(.345 * math.pi / 2, .345 * math.pi / 2 - .012, a); r1, _ = corda(an, v, .0, .078); r1b, _ = corda(an, v, .080, .112, 30, .009); r = r + h * d * lado + r1 + r1b; M = {q_: x * d for q_, x in M.items()}; return np.stack([r * np.sin(an), v, r * np.cos(an)], -1), _zeros(M, a.shape)
    Lc = .345 * math.pi / 2; al = casca(cap, np.linspace(0, Lc, int(640 * k)), np.linspace(0, .875, int(950 * k)), uvb); le = talhado(casca(lambda a, v: cap(a, v, mkm), np.linspace(0, Lc, 90), np.linspace(0, .875, 150), uvb), 480); p3 = Peca('mascara', al, le, f.giros(4), id=1, gaiola=.016, modelo='capitel')
    def aba(face, a_, b_):
        if face in 'yY': return 0 * a_, _zeros({}, a_.shape)
        z = np.abs(((a_ + .39) / .078) % 1 - .5) * 2; q = (b_ + .05) / .10; de = (np.abs(b_) < .030); v = nt.passo(.10, .0, np.abs(z - (b_ / .030 * .5 + .5))); d = -.007 * v * de - .003 * (np.abs(np.abs(b_) - .038) < .0022); ve = de & ((((a_ + .39) / .078 + .0) % 1 < .5) == (b_ > -9)); am = lin3(VERM); on = de * (z > b_ / .030 * .5 + .5); return d, _zeros(dict(r=am[0], g=am[1], b=am[2], pt=on.astype(np.float32)), a_.shape)
    ab = f.caixa_alta(.78, .10, .78, .006, .0026 / k, aba, max_n=420); p4 = Peca('aba', ab, f.caixa(.78, .10, .78, .006), [mat(t=(0, .875 + .05, 0))], id=3, gaiola=.010, modelo='capitel', peso=.8); ab2 = f.caixa_alta(.62, .05, .62, .006, .02, lambda q, a_, b_: (0 * a_, _zeros({}, a_.shape))); p5 = Peca('calco', ab2, f.caixa(.62, .05, .62, .006, faces='xXzZY'), [mat(t=(0, .975 + .022, 0))], id=3, gaiola=.008, modelo='capitel', peso=.5)
    L = [p1, p2, p3, p4, p5]; dens = f.empacota(L, tam, 5); print('  %.0f pontos/m' % dens); return L, f.grava(L, tam, MK, ao_longe=.35), dens
def lin3(c): return t.lin(c)


def carvalho(T, eixo=(0, 1, 0), s=0, clara='#80542f', escura='#40260f', breu=1.0):
    """Oak: honey where hands and smoke have polished it, tar gathered in every cut."""
    T.poe(t.madeira(T, eixo, clara, escura, esc=.009, rug=.46, s=s)); n = t.ruido(T.P, .30, s + 9, 3); T.cor *= (.72 + .5 * n)[..., None]; g = t.passo(.30, 1., T.fundo) * .60 * breu; T.cor = T.cor * (1 - g[..., None]); return T


def pinta(T, gasto=.22, s=0):
    """The colours in the grounds and the fields: earth paint, thin at the edges; the beads and the eyes in gold."""
    ou = T['ouro'] > .5; m = np.stack([T['r'], T['g'], T['b']], -1); pt = np.clip(T['pt'], 0, 1); m = m / np.maximum(pt, .25)[..., None]; k = t.passo(.42, .60, T.sob(pt, ou.astype(np.float32)))
    m = m * (1 - .30 * (m[..., :1] > 2.5 * m[..., 1:2]))  # (the red older than it was baked)
    P = T.P; n = t.ruido(P, .05, s, 4); b = t.ruido(P, .006, s + 1, 2); c = np.clip(m, 0, 1) * (1 + (n[..., None] - .5) * .55) * (1 + (b[..., None] - .5) * .2); w = np.clip(T.aresta * 1.1 + t.passo(.70, .80, t.ruido(P, .03, s + 2, 4)) * .8, 0, 1) * t.passo(.35, .65, t.ruido(P, .2, s + 3, 2) + gasto - .25); T.poe((c, .62 + .1 * n, 0., .0002), k * (1 - .75 * t.passo(.3, .6, w))); return ou.astype(np.float32)


# ------------------------------ the beast's head in the round ------------------------------
def rolo(c, r, ang, sg, z, voltas=1.25, plano='zy', n=26):
    """A curl's line, closing on c = (x, y, z): in the plane named, z its depth across."""
    e, q = f.espiral(r, voltas, .26, n, sg); k, s = math.cos(ang), math.sin(ang); e = e @ np.array([[k, s], [-s, k]]); O = np.zeros((n, 3)); a, b = ['xyz'.index(h) for h in plano]; o = 3 - a - b; O[:, a] = e[:, 0]; O[:, b] = e[:, 1]; O[:, o] = np.linspace(0, z, n); return O + np.asarray(c, float)


def cabeca_fera(abre=.34, lingua=True, chifre=True):
    """The dragon of the prow and of the beams' ends, its skull at the origin, looking to +Z, one metre from the nape to the nose: a lion's breadth, a wolf's
    muzzle, the nostrils and the brows drawn out in curls. → (wood, teeth, tongue, eyes): lists of clay."""
    E = lambda x, y, z, a, b, c, k=0., R=None: u(f.Ellipsoid(v3(x, y, z), (a, b, c), R), k); C = lambda a, b, ra, rb, k=0.: u(f.RoundCone(v3(*a), v3(*b), ra, rb), k); TT = lambda p, r, k=0., **q: u(f.Tubo(p, r, **q), k); dois = (1, -1)
    P = [E(0, .03, -.06, .205, .195, .270), C((0, .045, .10), (0, .005, .56), .150, .112, .08), E(0, .005, .60, .128, .088, .090, .05), TT([(0, .20, -.10), (0, .195, .08), (0, .145, .24), (0, .115, .42), (0, .110, .58)], [.030, .040, .034, .030, .030], .03)]
    boca = [E(0, -.112, .36, .105, .048, .34, 0, rot_x(-.10)), E(0, -.13, .56, .120, .040, .12)]
    for p_ in boca: p_.set('s', .03)
    for s_ in dois:
        q = lambda *a: [(x * s_, y, z) for x, y, z in a]
        P += [TT(q((.040, -.085, .690), (.095, -.070, .640), (.122, -.055, .50), (.150, -.040, .34), (.180, -.045, .18), (.195, -.085, .05)), [.030, .036, .032, .030, .034, .040], .015)]
        P += [TT(q((.030, .040, .670), (.080, .062, .690), (.134, .085, .660), (.152, .122, .600), (.138, .140, .545), (.118, .115, .530), (.122, .096, .560)), [.036, .043, .040, .034, .027, .019, .012], .012)]
        P += [TT(q((.045, .150, .400), (.105, .200, .270), (.185, .225, .110), (.255, .215, -.060), (.290, .220, -.220), (.265, .250, -.350), (.205, .245, -.375), (.180, .200, -.335), (.200, .175, -.290)), [.022, .042, .062, .058, .048, .040, .032, .022, .014], .014)]
        P += [E(.172 * s_, .085, .150, .050, .058, .075, .02), E(.185 * s_, -.055, -.03, .055, .115, .120, .05)]
        P += [TT(rolo((.232 * s_, -.040, -.03), .078, 2.2, s_, .012 * s_), np.linspace(.024, .012, 26), .008)]
        P += [TT(q((.17, .06, -.18), (.27, .06, -.34), (.34, .10, -.52), (.36, .17, -.66)), [.055, .075, .058, .010], .02, achata=((s_ * .75, 0, .66), .45)), tira(f.Tubo(q((.25, .055, -.24), (.335, .085, -.42), (.385, .14, -.58)), [.018, .032, .006]), .010)]
        if chifre: P += [TT(q((.10, .17, -.18), (.13, .27, -.30), (.14, .33, -.46), (.12, .33, -.60), (.10, .27, -.66), (.10, .23, -.61)), [.050, .048, .040, .032, .024, .012], .02)]
        for i in range(4): z = .47 - .062 * i; P += [tira(f.Tubo(q((.070, .135 + .006 * i, z + .02), (.118 + .006 * i, .085 + .004 * i, z + .035), (.135 + .008 * i, .022, z + .01)), [.004, .0085, .004]), .006)]
    J0 = v3(0, -.095, .02); R = rot_x(abre); J = lambda pr: f.Movido(pr, mat(J0 - 0) @ mat(R) @ mat(t=-J0)) if 0 else f.Movido(pr, mat(t=J0) @ mat(R) @ mat(t=-J0)); QJ = [C((0, -.185, .02), (0, -.165, .50), .098, .062), E(0, -.150, .555, .080, .048, .060, .03), TT([(0, -.225, .10), (0, -.225, .35), (0, -.205, .54), (0, -.155, .640), (0, -.095, .655), (0, -.085, .615)], [.030, .030, .032, .032, .024, .012], .02), E(0, -.095, .32, .070, .030, .30, .02).set('s', .02)]
    for s_ in dois: q = lambda *a: [(x * s_, y, z) for x, y, z in a]; QJ += [TT(q((.170, -.130, .02), (.128, -.125, .20), (.092, -.118, .42), (.066, -.112, .565), (.02, -.115, .610)), [.044, .034, .026, .026, .026], .012), TT(rolo((.112 * s_, -.200, .16), .058, .4, -s_, .008 * s_), np.linspace(.018, .010, 26), .006)]
    P = P[:4] + P[4:] + boca + [u(J(QJ), .025)]
    # the teeth: the fangs crossing, the small ones in their row; the tongue thrown out and curled
    D = []
    for s_ in dois:
        D += [C((.088 * s_, -.085, .600), (.092 * s_, -.235, .625), .027, .004), u(J([C((.068 * s_, -.120, .530), (.076 * s_, .020, .560), .024, .004)]))]
        for i in range(5): z = .50 - .075 * i; x = .112 + .010 * i; D += [C((x * s_, -.085, z), (x * s_, -.140 + .004 * i, z + .006), .020, .004)]
        for i in range(4): z = .43 - .075 * i; D += [u(J([C(((.085 + .008 * i) * s_, -.120, z), ((.088 + .008 * i) * s_, -.072, z + .004), .017, .004)]))]
    for i in (-1.5, -.5, .5, 1.5): D += [C((.030 * i, -.080, .668 - .006 * i * i), (.030 * i, -.128, .672 - .006 * i * i), .015, .005)]
    L = [TT([(0, -.170, .08), (0, -.190, .30), (0, -.225, .50), (0, -.255, .68), (0, -.330, .80), (0, -.400, .775), (0, -.385, .705), (0, -.345, .715)], [.040, .042, .038, .034, .030, .024, .018, .009], achata=((1, 0, 0), 1.45))] if lingua else []
    P += [u(f.Sphere(v3(0, .150 + .050 * math.exp(-((z - .10) / .16) ** 2) + .018 * nt.passo(.2, .0, z), z), .0125), .002) for z in np.linspace(.03, .52, 13)] if 0 else []; O = [u(f.Sphere(v3(.176 * s_, .098, .205), .058)) for s_ in dois]
    for s_ in dois: q = lambda *a: [(x * s_, y, z) for x, y, z in a]; P += [TT(q((.150, .080, .262), (.200, .128, .232), (.232, .135, .175), (.228, .105, .120)), [.010, .016, .016, .010], .006), TT(q((.150, .080, .262), (.200, .055, .236), (.232, .060, .180), (.228, .095, .120)), [.010, .014, .014, .010], .006)]
    return P, D, L, O


def esculpe(partes, h):
    """The clay of a head in one skin with its matters marked — dente, lingua, olho, iris, boca, and am (the ochre of its brows and curls) —, then the chisel: ribs across
    the curls, scales on the skull and down the nape, a hollow line down the tongue."""
    W, D, L, O = partes; tudo = W + O + L + D; m = f.barro(tudo, h); V = m.V; cw = f.campo(W, V)
    perto = np.stack([cw - .0004] + [f.campo(q, V) if q else np.full(len(V), 9.) for q in (D, L, O)]).argmin(0); m.marca(**{n: (perto == i + 1).astype(np.float32) for i, n in enumerate(('dente', 'lingua', 'olho'))})  # (each point is of the matter nearest to it)
    x, y, z = V.T; X = np.abs(x); liv = (1 - m.A['dente']) * (1 - m.A['olho']) * (1 - m.A['lingua'])
    curl = ((y > .165) & (X > .045)) | ((z > .50) & (y > .045) & (X > .06)); curl = curl * liv; rib = np.abs(np.sin((z * 1.0 + X * .55 - y * .5) * 62)) ** .7; d = -.0085 * (1 - rib) * curl
    cr = (1 - curl) * liv * nt.passo(.02, -.06, z + .4 * y) * (y > -.16); lin_ = np.floor((z + .5 * y) / .046); e = ((z + .5 * y) / .046) % 1; w = np.abs((np.arctan2(x, y + .02) * 4.2 + .5 * (lin_ % 2)) % 1 - .5) * 2; d = d - .012 * ((e + .55 * w ** 2) % 1) ** 1.5 * cr
    d = d - .008 * np.exp(-(x / .009) ** 2) * m.A['lingua'] * (z > .15); face = (z > .10) * (z < .56) * (y > .035) * (y < .12) * liv * (1 - curl); d = d - .005 * np.exp(-((np.sin((y - .10 * z) * 150)) / .35) ** 2) * face * nt.passo(.10, .16, z) * (z < .44)
    A = dict(m.A); m = m.desloca(d); A['am'] = nd_mask(curl); A['iris'] = A['olho'] * (np.hypot(y - .098, z - .222) < .024); A['boca'] = ((y < -.075) & (z < .60) & (X < .115) & (m.normais()[:, 1] < .9) & (f.campo([u(f.Ellipsoid(v3(0, -.15, .32), (.110, .13, .36)))], V) < 0) & (cw < .002)).astype(np.float32) * liv; m.A = {k: np.asarray(v, np.float32) for k, v in A.items()}; return m
def nd_mask(m): return np.asarray(m, np.float32)


MD = MK + ('dente', 'lingua', 'olho', 'iris', 'boca', 'am')
def zera(m):
    for k in MD: m.A.setdefault(k, np.zeros(len(m.V), np.float32))
    return m
def _z(M, sh): return {k: np.broadcast_to(M.get(k, 0.), sh) for k in MD}


# ------------------------------ the prow, the beams' heads, the high-seat pillars ------------------------------
KP = .66  # (the prow's head: how long, nape to nose)
LP = f.suave([(.00, .040), (.60, .040), (1.20, .040), (1.70, .055), (2.02, .15), (2.32, .32), (2.55, .46), (2.72, .57)], 400)  # (its neck's way: y, z — flat to the wall while the seat's back hides it, bursting forward over it)
def desenho_pescoco(ppm):
    w, h = .47, 2.85; T = nt.Talha(w, h, ppm, False, fundo_cor=VERM, alto=.021); c = w / 2; T.recheio = (.030, .008, None)
    nt.corrente(T, c, .02, 1.52, .128, 4, .038, (AZUL, AMAR), cabecas=.13); nt.fera(T, c + .012, 2.02, .60, cor=AMAR, mole=1.15, cauda=None); nt.serpe(T, [(.44, 1.62), (.30, 1.58), (.10, 1.66), (.03, 1.86), (.16, 2.04), (.36, 2.10), (.44, 2.28), (.33, 2.46), (.14, 2.50), (.05, 2.62), (.12, 2.76), (.28, 2.78)], .019, AZUL, 'perola', .10); return T.campos()


def _pescoco(ppm, k):
    c = desenho_pescoco(ppm); cm = macio(c, .004); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(LP, axis=0), axis=1))]); T = nrm(np.gradient(LP, axis=0)); H = L[-1]
    def fn(a, v, c=c):
        an = a / .47 * math.pi; i = lambda q: np.interp(v, L, q); y, z, ty, tz = i(LP[:, 0]), i(LP[:, 1]), i(T[:, 0]), i(T[:, 1]); rx = np.interp(v, [0, 1.2, 2.1, H], [.165, .160, .140, .125]); rz = np.interp(v, [0, 1.3, 1.7, 2.2, H], [.058, .058, .085, .150, .150])
        h, M = nt.le(c, a, v * 2.85 / H, ); bo = nt.passo(.0, .012, a) * nt.passo(.47, .458, a); d = h * bo; ca, sa = np.cos(an), np.sin(an); e = .82; sx = np.sign(sa) * np.abs(sa) ** e; cz = np.sign(ca) * np.abs(ca) ** e
        ro = np.sqrt(np.clip(1 - (a / .030) ** 2, 0, 1)); d = d * (a > .030) + ro * (.022 + .006 * np.abs(np.sin(v * 70 + a * 60)) ** .6); M = {q: x * (a > .032) for q, x in M.items()}; M['ouro'] = np.maximum(M['ouro'], 0)
        fx = (rx + d) * sx; fn_ = (rz + d) * cz; return np.stack([fx, y - tz * fn_, z + ty * fn_], -1), _z(M, a.shape)
    uv = lambda a, v: np.stack([a, v], -1); al = casca(fn, np.linspace(0, .47, int(480 * k)), np.linspace(0, H, int(2700 * k)), uv); le = talhado(casca(lambda a, v: fn(a, v, cm), np.linspace(0, .47, 64), np.linspace(0, H, 340), uv), 520); return al, le


CAB = mat(rot_x(.16), (0, 2.80, .60), KP)  # (the head on it: a little bent, to look at who comes in)
def _crina():
    """Where the curls of the mane stand, each side: up the nape, the greatest in the middle, thrown out and up as a crest is."""
    out = []; T = nrm(np.gradient(LP, axis=0))
    for i, (q, e, g) in enumerate(((.62, .80, -.50), (.70, .98, -.36), (.78, 1.08, -.20), (.86, 1.06, .02), (.93, .92, .26), (.985, .74, .55))): j = int(q * 399); y, z = LP[j]; ty, tz = T[j]; out.append(mat(rot_x(math.atan2(tz, ty) * .8) @ rot_z(g) @ rot_y(.30), (.075, y + tz * .10, max(z - ty * .10, .035)), e))
    return out
CRINA = _crina()


def cacho(k):
    """One curl of the mane, its root at the origin, thrown to +X and up, .40 long: a flat lock of three strands that ends in a scroll."""
    e, _ = f.espiral(.075, 1.35, .24, 60, 1); hst = f.suave([(-.06, -.10), (.06, -.045), (.16, .045), (.225, .150), (.262, .245)], 60)[:-1]; e = e @ np.array([[math.cos(.55), math.sin(.55)], [-math.sin(.55), math.cos(.55)]]); e = e - e[0] + [.262, .245]
    q = f.reparte(np.concatenate([hst, e[2:]]), 220); C = np.concatenate([q, (.030 * np.sin(np.linspace(0, 1, 220) * 2.2))[:, None]], 1); t_ = np.linspace(0, 1, 220); la = np.interp(t_, [0, .25, .5, .8, 1], [.056, .068, .056, .032, .014]); sec = f.redonda(60, 1, 1)
    r = lambda uu, vv: 0
    def monta(n, ns, rel):
        v_ = np.linspace(0, 1, n) if np.isscalar(n) else n; n = len(v_); Q = np.stack([np.interp(v_, t_, C[:, i]) for i in range(3)], 1); l = np.interp(v_, t_, la); s = np.linspace(0, TAU, ns, endpoint=False); T_, N_, B_ = f.quadros(Q, up=(0, 0, 1)); nn, bb = np.cos(s), np.sin(s); g = (1 - rel * .30 * (.5 + .5 * np.cos(bb * math.pi * 3)) * (np.abs(bb) < .97)); P = Q[:, None] + N_[:, None] * (nn * g)[None, :, None] * l[:, None, None] * .55 + B_[:, None] * bb[None, :, None] * l[:, None, None]
        m = f.grade(P, fecha_v=True); c0, c1 = Q[0], Q[-1]; k0 = len(m.V); F = m.tri(); i = np.arange(ns); j = (i + 1) % ns; l0 = (n - 1) * ns; F = np.concatenate([F, np.stack([np.full(ns, k0), i, j], 1), np.stack([np.full(ns, k0 + 1), l0 + j, l0 + i], 1)]); m = f.Malha(np.concatenate([m.V, [c0, c1]]), F)
        if (m.normais()[:k0] * (P.reshape(-1, 3) - np.repeat(Q, ns, 0))).sum() < 0: m.F = m.F[:, ::-1]
        return m
    a = monta(int(380 * k), int(100 * k) + 8, 1); bb = np.abs(np.sin(a.V[:, 0] * 0)); a.marca(am=1.); return zera(a), f.fecha_normais(f.abre(monta(np.concatenate([np.linspace(0, .46, 6), np.linspace(.52, 1, 17)]), 4, 0), 60), 110)


def tabua(k, ppm):
    """One strake of the bow, from the stem out to the wall, and the one that ends them, carved: (high, light) twice. Clinker: its foot stands proud of the one below."""
    LX = np.array([(.085, .098, .0), (.22, .090, -.030), (.44, .070, -.085), (.70, .038, -.130), (.95, .002, -.160)]); C = f.suave(LX, 200); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); H = L[-1]; out = []; N = nrm(np.cross(np.gradient(C, axis=0), [0, 1, 0]) * -1); N = np.where(N[:, 2:] < 0, -N, N); bd = nt.Talha(H, .17, ppm, False, fundo_cor=PRET, alto=.013)
    bd.fio([(H * u_, .085 + .040 * math.sin(u_ * math.pi * 7)) for u_ in np.linspace(.02, .97, 60)], .014, AMAR, 'veio', liso=False); bd.fio([(H * u_, .085 - .040 * math.sin(u_ * math.pi * 7)) for u_ in np.linspace(.02, .97, 60)], .014, None, 'quilha', liso=False); bd.recheio = (.011, .0045, None); bd = bd.campos()
    for rico, alt in ((0, .245), (1, .215)):
        def fn(a, v, alto=1):
            i = lambda q: np.interp(a, L, q); s = v / alt; x, z, y = i(C[:, 0]), i(C[:, 1]), i(C[:, 2]); nx, nz = i(N[:, 0]), i(N[:, 2]); d = .004 + .028 * (1 - np.clip(s, 0, 1)); M = {}
            if alto:
                if rico: h, M = nt.le(bd, a, v - .012); k_ = (v > .014) & (v < .178); d = d + h * k_; M = {q: w * k_ for q, w in M.items()}; r = np.sqrt(np.clip(1 - ((v - .198) / .017) ** 2, 0, 1)); d = d + r * (.012 + .007 * np.abs(np.sin(a * 95 + v * 60)) ** .6)
                else:
                    for q in (.030, .042): d = d - .004 * np.exp(-((v - q) / .0022) ** 2)
                    re = np.hypot((a + .07) % .14 - .07, v - .066); b = np.sqrt(np.clip(1 - (re / .0095) ** 2, 0, 1)); d = d + .006 * b; M = dict(ferro=(b > .1).astype(float))
            elif rico: d = d + .012 * nt.passo(.012, .02, v)
            return np.stack([x + nx * d, y + v, z + nz * d], -1), _z(M, a.shape)
        uv = lambda a, v: np.stack([a, v + .1 * rico], -1); vs = np.concatenate([[-.0], np.linspace(0.0005, alt, int(alt * 700 * k))]); al = casca(fn, np.linspace(0, H, int(H * 700 * k)), vs, uv); vl = np.array([0, alt]); le = casca(lambda a, v: fn(a, v, 0), np.linspace(0, H, 7), vl, uv)
        # (its foot, turned back to the one under it)
        q = le.V.reshape(7, 2, 3)[:, 0]; tr = q.copy(); a_ = np.linspace(0, H, 7); tr[:, 0] -= np.interp(a_, L, N[:, 0]) * .030; tr[:, 2] -= np.interp(a_, L, N[:, 2]) * .030; pe = f.grade(np.stack([tr, q], 1), uv=np.stack([np.stack([a_, a_ * 0 - .035], 1), np.stack([a_, a_ * 0 - .004], 1)], 1)); te = q + [0, alt, 0]; te[:] = le.V.reshape(7, 2, 3)[:, 1]; tt = te.copy(); tt[:, 0] -= np.interp(a_, L, N[:, 0]) * .03; tt[:, 2] -= np.interp(a_, L, N[:, 2]) * .03; to = f.grade(np.stack([te, tt], 1), uv=np.stack([np.stack([a_, a_ * 0 + alt + .004], 1), np.stack([a_, a_ * 0 + alt + .035], 1)], 1))
        le = f.junta([f.Malha(e.V, e.tri(), uv=e.uv) for e in (le, pe) + ((to,) if rico else ())]); qa = casca(lambda a, v: (np.stack([np.interp(a, a_, q[:, 0]) - v * np.interp(a, L, N[:, 0]), np.interp(a, a_, q[:, 1]), np.interp(a, a_, q[:, 2]) - v * np.interp(a, L, N[:, 2])], -1), _z({}, a.shape)), np.linspace(0, H, 60), np.linspace(.03, 0, 6), uv); qt = casca(lambda a, v: (np.stack([np.interp(a, a_, te[:, 0]) - v * np.interp(a, L, N[:, 0]), np.interp(a, a_, te[:, 1]), np.interp(a, a_, te[:, 2]) - v * np.interp(a, L, N[:, 2])], -1), _z({}, a.shape)), np.linspace(0, H, 60), np.linspace(0, .03, 6), uv); al = f.junta([al, qa] + ([qt] if rico else []))
        out.append((al, f.fecha_normais(le, 45)))
    return out


def filete(c, a=.0022, b=.0052, onde=None):
    """Gold laid in the groove that follows every carved thing, just inside its edge (metres from it)."""
    ppm = c['h'].shape[0] / c['alt']; D = nd.distance_transform_edt(c['corpo'] > .5) / ppm; g = nt.passo(a - .0006, a + .0004, D) * nt.passo(b + .0006, b - .0004, D); g = g * (c['grande'] > .5) * (onde if onde is not None else 1);  # (never on a tendril: gold is for the great bodies)
    return dict(c, ouro=np.maximum(c['ouro'], g), h=c['h'] - .0016 * g)


WA, HA = .45, 2.72
def desenho_alto(ppm):
    """Half the round of a high-seat pillar, from the middle of its front to the middle of its back: the chain of serpents, and the beast that holds it."""
    w, h, c = WA, HA, WA / 2; T = nt.Talha(w, h, ppm, False, fundo_cor=PRET, alto=.021); T.recheio = (.030, .008, None)
    nt.corrente(T, c, .02, 1.60, .122, 5, .040, (VERM, AMAR), ('risca', 'veio'), .12); nt.fera(T, c + .005, 2.14, .62, cor=AMAR, mole=1.2, cauda=None); nt.serpe(T, [(.42, 1.72), (.26, 1.67), (.07, 1.76), (.03, 1.98), (.15, 2.18), (.36, 2.22), (.42, 2.40), (.30, 2.58), (.12, 2.60), (.05, 2.46), (.10, 2.38)], .020, VERM, 'perola', .10, True)
    for y in (.0, HA): T.fio([(0, abs(y - .012)), (w, abs(y - .012))], .010, AMAR, 'risca', liso=False, solto=True) if 0 else None
    return filete(T.campos())


def _alto(ppm, k):
    c = desenho_alto(ppm); cm = macio(c, .004); H = 2.96; y0, y1 = .14, 2.82
    def fn(a, v, c=c):
        an = a / WA * math.pi; h, M = nt.le(c, a, (v - y0) / (y1 - y0) * HA); on = nt.passo(y0, y0 + .008, v) * nt.passo(y1, y1 - .008, v); ro = np.sqrt(np.clip(1 - (a / .016) ** 2, 0, 1)); d = h * on * (a > .015) + ro * .016 * on
        fe = nt.passo(.024, .028, v) * nt.passo(.112, .108, v); d = d + fe * .010; r1, _ = corda(an, v, .112, y0, 20, .014); r2, _ = corda(an, v, y1, y1 + .045, 20, .018); r3, _ = corda(an, v, y1 + .045, H, 16, .022); d = d + r1 + r2 + r3; M = {q: x * on * (a > .017) for q, x in M.items()}; M['ferro'] = fe; M['ouro'] = np.maximum(M['ouro'], (r2 > .004).astype(float))
        rx = .128 - .010 * v / H; rz = .108 - .008 * v / H; ca, sa = np.cos(an), np.sin(an); e = .62; return np.stack([(rx + d) * np.sign(sa) * np.abs(sa) ** e, v, (rz + d) * np.sign(ca) * np.abs(ca) ** e], -1), _z(M, a.shape)
    uv = lambda a, v: np.stack([a, v], -1); as_ = lambda n: WA / math.pi * np.arccos(np.clip(np.sign(np.cos(q := np.linspace(0, math.pi, n))) * np.abs(np.cos(q)) ** 1.0, -1, 1)); al = casca(fn, as_(int(460 * k)), np.linspace(0, H, int(2700 * k)), uv); le = talhado(casca(lambda a, v: fn(a, v, cm), as_(60), np.linspace(0, H, 330), uv), 1250); return al, le


def vulto(h):
    """The one who watches from the top of a high-seat pillar: a strong man's face, wide-eyed, a helmet with its spectacles and its crest, his moustache curled, his beard in plaits that
    run down into the post. The chin at y 0 (in the head's own measure: × 1.6 on the post)."""
    P = f.cabeca(False, 1.); E = lambda x, y, z, a, b, c, k=0., R=None: u(f.Ellipsoid(v3(x, y, z), (a, b, c), R), k); T_ = lambda p, r, k=0., **q: u(f.Tubo(p, r, **q), k); P += [E(0, .10, -.02, .083, .11, .094, .02), E(0, -.02, -.02, .080, .10, .075, .04)]; EL = [E(0, .180, -.010, .094, .118, .114)]
    a = np.linspace(0, TAU, 40); EL += [T_(np.stack([.093 * np.sin(a), .166 + .010 * np.cos(a), -.010 + .112 * np.cos(a)], 1), .0105, .002), T_([(0, .180, .104), (0, .240, .092), (0, .300, .030), (0, .305, -.03), (0, .245, -.105), (0, .170, -.128)], [.010, .015, .021, .020, .016, .010], .003), T_([(0, .185, .106), (0, .150, .117), (0, .098, .128)], [.012, .010, .0085], .003)]
    for s in (1, -1): EL += [T_([(.008 * s, .150, .112), (.030 * s, .163, .106), (.060 * s, .150, .086), (.074 * s, .120, .062), (.064 * s, .092, .076)], [.008, .0095, .0095, .0085, .005], .002), E(.088 * s, .10, -.012, .012, .052, .040, .01)]
    # moustache and beard
    B = []
    B += [E(0, -.045, .050, .066, .080, .052, .02), E(0, .010, .070, .046, .038, .036, .02), u(f.RoundCone(v3(0, -.08, .066), v3(0, -.245, .088), .052, .019), .03)]
    for s in (1, -1):
        B += [T_([(.003 * s, .0725, .114), (.022 * s, .0690, .110), (.046 * s, .0565, .098), (.070 * s, .0530, .082), (.090 * s, .0660, .070), (.096 * s, .0870, .066), (.084 * s, .0960, .070), (.075 * s, .0870, .074)], [.0095, .0145, .0150, .0125, .0095, .0070, .0052, .003], .002), T_([(.076 * s, .095, .026), (.076 * s, .030, .044), (.074 * s, -.040, .062), (.066 * s, -.110, .078), (.062 * s, -.165, .086), (.078 * s, -.196, .086), (.092 * s, -.178, .086), (.082 * s, -.160, .086)], [.014, .022, .023, .019, .014, .012, .009, .005], .004)]
    a = np.linspace(0, TAU, 20); B.append(T_(np.stack([.024 * np.sin(a), a * 0 - .225, .086 + .024 * np.cos(a)], 1), .0060)); tudo = P + EL + B; m = f.barro(tudo, h); V = m.V; x, y, z = V.T; cp, ce, cb = (f.campo(q, V) for q in (P, EL, B)); el = (ce < np.minimum(cp, cb) + .0006); ba = (cb < cp + .0006) & ~el; nuca = ~el & ~ba & (z < .004) & (y < .170); ax = np.abs(x) - .0318; ol = (np.abs(np.hypot(np.hypot(ax, y - .1225), z - .0765) - .0165) < .0011) & (np.abs(y - .1225) < .0062 * np.sqrt(np.clip(1 - (ax / .0140) ** 2, 0, 1))) & ~el & ~ba  # (the ball of the eye between its lids)
    ir = ol & (np.hypot(ax, y - .1230) < .0052); big = np.abs(y - .068) < .034; sul = np.abs(np.sin(np.where(big & (z > .06), (y - .068) * 330 + ax * 60, (x + .010 * np.sin(y * 46 + np.abs(x) * 30)) * 250))) ** .55; sul = np.where(nuca, np.abs(np.sin(np.arctan2(x, -z) * 13 + .5 * np.sin(y * 40 + x * 30))) ** .55, sul); ba = ba | nuca; dom = el & (y > .185) & (np.abs(x) > .024); gr = np.minimum(np.abs(((np.arctan2(x, z + .01) * 8 / TAU) % 1) - .5), .5) * 2; crista = el & (np.abs(x) < .022) & (y > .19); d = -.0046 * (1 - sul) * ba + .0028 * dom * (gr > .78) - .0022 * crista * (np.abs(np.sin((y + z) * 260)) < .3); ouro = (el & ~dom & (((y < .187) & ~((np.abs(x) > .070) & (y < .150))) | crista)) | (dom & (gr > .80)); m = m.desloca(d); m.marca(olho=nd_mask(ol), iris=nd_mask(ir), am=nd_mask(ba), ferro=nd_mask(el & ~ouro), ouro=nd_mask(ouro)); return zera(m)


KD = .62
def _proa(tam):
    k = 1. if tam >= 1024 else .5; ppm = int(1000 * (1 if k == 1 else .55)); I = np.eye(4); E2 = f.ESPELHO; L = []; al, le = _pescoco(ppm, k); L.append(Peca('pescoco', al, le, [I, E2], id=1, gaiola=.014, modelo='proa'))
    ca = zera(esculpe(cabeca_fera(), .0045 if k == 1 else .009)); L.append(Peca('cabeca', ca, f.leve_de(ca, 2080, .009), [CAB], id=1, gaiola=.020, modelo='proa', peso=1.0)); al, le = cacho(k); L.append(Peca('cacho', al, le, [M for q in CRINA for M in (q, E2 @ q)], id=1, gaiola=.012, modelo='proa', peso=.9))
    tb = tabua(k, ppm); L += [Peca('tabua', *tb[0], [M @ mat(t=(0, i * .245, 0)) for i in range(8) for M in (I, E2)], id=2, gaiola=.012, modelo='proa', peso=.75), Peca('beira', *tb[1], [M @ mat(t=(0, 8 * .245, 0)) for M in (I, E2)], id=2, gaiola=.016, modelo='proa')]
    al, le = _alto(ppm, k); L.append(Peca('alto', al, le, [I, E2], id=3, gaiola=.012, modelo='alto')); vu = vulto(.0019 if k == 1 else .0036); L.append(Peca('vulto', vu, f.leve_de(vu, 2900, .0036), [mat(t=(0, 3.03, .0), s=1.56)], id=3, gaiola=.006, modelo='alto', peso=1.1 * 1.56))
    # the collar of a beam's end: where the head grows out of it (its axis +Z, its back at 0)
    tg = nt.Talha(.455, .20, ppm, True, fundo_cor=VERM, alto=.016); q = [(.455 * u_, .10 + .058 * math.sin(u_ * TAU * 2)) for u_ in np.linspace(0, 1, 90)]; tg.fio(q, .017, AMAR, 'risca', liso=False); tg.fio([(a, .20 - b) for a, b in q], .017, AZUL, 'perola', liso=False); tg.recheio = (.014, .005, None); tg = filete(tg.campos())
    def gola(a, v, c=tg, m=0):
        an = a / .455 * math.pi; r = np.interp(v, [0, .05, .30, .42], [.150, .150, .128, .112]); e = np.interp(v, [0, .06, .22], [.45, .5, 1.]); h, M = nt.le(c, a, v - .085); on = nt.passo(.085, .092, v) * nt.passo(.285, .278, v); fe = nt.passo(.004, .008, v) * nt.passo(.060, .056, v); r1, _ = corda(an, v, .060, .085, 26, .011); r2, _ = corda(an, v, .285, .315, 26, .012); d = h * on + fe * .009 + r1 + r2; M = {q: x * on for q, x in M.items()}; M['ferro'] = fe; ca_, sa_ = np.cos(an), np.sin(an); return np.stack([(r + d) * np.sign(sa_) * np.abs(sa_) ** e, (r + d) * np.sign(ca_) * np.abs(ca_) ** e, v], -1), _z(M, a.shape)
    uv = lambda a, v: np.stack([a, v], -1); vir = lambda m: f.Malha(m.V, m.F[:, ::-1], m.A, m.uv, None); q = vir(casca(gola, np.linspace(0, .455, int(420 * k)), np.linspace(0, .40, int(380 * k)), uv)); l = vir(casca(gola, np.linspace(0, .455, 34), np.linspace(0, .40, 44), uv)); L.append(Peca('gola', q, f.fecha_normais(f.decima(f.Malha(l.V, l.tri(), uv=l.uv), 460, uv='mantem'), 110), [I, E2], id=4, gaiola=.012, modelo='viga', peso=.8)); dens = f.empacota(L, tam, 5); print('  %.0f pontos/m' % dens); return L, f.grava(L, tam, MD, ao_longe=.4), dens


def carvalhos(T, deitado, fundo=()):
    """The oak, its grain up — and along x where the piece lies: deitado the pieces' numbers; fundo: along z."""
    E = np.broadcast_to(np.float32([0, 1, 0]), T.P.shape).copy()
    for q, e in ((deitado, (1, 0, 0)), (fundo, (0, 0, 1))):
        for i in q: E[T.id(i) > .5] = e
    return carvalho(T, E)


def bicho(T):
    """A beast in the round, its matters: the brows and curls ochre, the teeth old ivory, the tongue and the mouth red, the eyes gold round a black pupil. → its gold."""
    lim = lambda n: t.passo(.42, .60, T[n]); n = t.ruido(T.P, .04, 5, 4)[..., None]; T.poe((t.lin(AMAR) * (.72 + .55 * n), .55, 0., 0.), lim('am') * .80 * (1 - .75 * T.aresta)); T.poe((t.lin('#6b1a12') * (.8 + .4 * n), .5, 0., 0.), lim('boca')); T.poe((t.lin('#8e2417') * (.8 + .4 * n), .42, 0., 0.), lim('lingua')); T.poe((t.lin('#d9c69a') * (.75 + .4 * n), .40, 0., 0.), lim('dente')); T.poe((t.lin('#120d0b'), .28, 0., 0.), lim('iris')); return lim('olho') * (1 - lim('iris'))


def meia(tex):
    """A set baked at twice its measure brought down: finer edges than a bake at the half. A point is metal or paint by the most of its four, and takes the colour of those only."""
    a, n, o = (np.asarray(x) for x in tex); h, w = a.shape[0] // 2, a.shape[1] // 2; q = lambda x: x.astype(np.float32).reshape(h, 2, w, 2, -1).transpose(0, 2, 1, 3, 4).reshape(h, w, 4, -1)
    o4 = q(o); me = o4[..., 2:3] > (127 if o.dtype == np.uint8 else .5); sim = me.sum(2, keepdims=True) >= 2; p = (me == sim).astype(np.float32); d = lambda x: (x * p).sum(2) / p.sum(2)
    volta = lambda x, y: np.round(x).astype(y.dtype) if y.dtype == np.uint8 else x.astype(y.dtype)
    m = q(n).mean(2); m /= np.maximum(np.linalg.norm(m, axis=-1, keepdims=True), 1e-6); return volta(d(q(a)), a), m, volta(d(o4), o)


@feito
def proa(tam=2048):
    from types import SimpleNamespace as SN
    p, m, dens = assado('proa', lambda: _proa(tam)); T = t.Tela(m, dens); carvalhos(T, (2,)); k = T.id(2)[..., None] * .6; T.cor = T.cor * (1 - k) + t.lin('#6b4526') * (.75 + .5 * t.ruido(T.P, .12, 77, 3)[..., None]) * k;  # (the strakes calmer than what is carved)
    ou = np.maximum(pinta(T), 0); ou = np.maximum(ou, bicho(T)); T.poe((t.lin('#8a6c3e') * (.7 + .6 * t.ruido(T.P, .02, 9, 3)[..., None]), .6, 0., 0.), T.id(3) * t.passo(.42, .6, T['am'])); T.suja('#160d07', .78, .10, 1 - .7 * ou, longe=.5); T.gasta(.55, 1.45); T.poe(t.ferro(T, (.13, .125, .12), .46), t.passo(.42, .6, T['ferro'])); T.poe(t.ouro(T, rug=.32), ou); tex = T.fim(ao=.95); d = {x.nome: x for x in p}; q = lambda *n: [d[x] for x in n]
    cb = SN(leve=d['cabeca'].leve, longe=getattr(d['cabeca'], 'longe', None), vezes=[mat(rot_x(.10), (0, .02, .44), KD)])
    guarda('proa', dict(proa=dict(t=meia(tex))), {'proa': f.lods(q('pescoco', 'cabeca', 'cacho', 'tabua', 'beira')), 'cabeca-dragao': f.lods([cb] + q('gola')), 'poste-alto': f.lods(q('alto', 'vulto'))})


@feito
def coluna(tam=1024):
    p, m, dens = assado('coluna', lambda: _coluna(tam)); T = t.Tela(m, dens); carvalho(T); ou = pinta(T); T.poe(t.pedra(T, '#8d877c', '#5d5850', .14, .8), T['pedra'] > .5); T.suja('#160d07', .78, .10, 1 - .7 * ou, longe=.5); T.gasta(.55, 1.45); T.poe(t.ferro(T, (.13, .125, .12), .46), T['ferro'] > .5); T.poe(t.ouro(T, rug=.32), ou); tex = T.fim(ao=.95); q = lambda *n: [x for x in p if x.nome in n]
    guarda('coluna', dict(coluna=dict(t=tex)), {'coluna-base': f.lods(q('pe')), 'coluna-fuste': f.lods(q('fuste')), 'coluna-capitel': f.lods(q('mascara', 'aba', 'calco'))})


# ------------------------------ the seat of honour ------------------------------
WB, YB = 1.03, .54  # (the board of its back: how wide, the height it starts at)
def cume(x): return 1.02 + .30 * np.cos(np.clip(np.abs(x) / (WB / 2), 0, 1) * math.pi / 2) ** 1.25  # (its top, over YB)


AMARC, VERMC = '#d09a45', '#74201a'  # (the seat's own beast: what the whole hall looks at, a tone and a half over the posts')


def desenho_costas(ppm):
    """The great beast of the back: it stands, its head thrown round over its shoulder, one paw raised, its mane and its tail in tendrils, and a serpent wound through all of it."""
    w, h = WB, 1.34; T = nt.Talha(w, h, ppm, False, fundo_cor=VERMC, alto=.034); T.recheio = (.034, .009, None); L = lambda *a: np.array(a)
    T.fio([(.215, .44), (.34, .56), (.52, .55), (.68, .62), (.775, .78), (.745, .95), (.60, 1.045), (.45, 1.035)], L(.066, .084, .074, .098, .094, .074, .062, .052), AMARC, 'escama')
    T.fio([(.23, .46), (.285, .30), (.40, .245), (.375, .13), (.49, .070)], L(.074, .050, .032, .029, .025), None, 'veio'); T.pata(.49, .070, -.15, .062)
    T.fio([(.20, .46), (.105, .34), (.165, .21), (.095, .12), (.17, .060)], L(.066, .046, .030, .027, .024), None, 'veio'); T.pata(.17, .060, -.15, .060)
    T.fio([(.70, .62), (.665, .44), (.755, .31), (.69, .17), (.79, .075)], L(.076, .052, .034, .030, .026), None, 'veio'); T.pata(.79, .075, -.15, .064)
    T.fio([(.72, .65), (.86, .60), (.945, .49), (.86, .40), (.90, .30)], L(.070, .048, .032, .028, .024), None, 'veio'); T.pata(.90, .30, -1.1, .058)
    T.fio([(.20, .48), (.085, .56), (.075, .72), (.20, .83), (.36, .78), (.45, .64), (.44, .46), (.56, .36), (.62, .24), (.56, .13)], L(.036, .032, .030, .028, .026, .025, .024, .022, .019, .005), None, 'quilha')
    for q in ([(.79, .80), (.90, .80), (.955, .70), (.90, .66)], [(.79, .90), (.90, .93), (.965, .86), (.93, .80)], [(.74, .98), (.84, 1.03), (.90, 1.00), (.875, .945)]): T.fio(q, L(.032, .025, .019, .005), AMARC, 'risca')
    nt.serpe(T, [(.50, .15), (.55, .10), (.60, .13), (.58, .20), (.66, .27), (.82, .25), (.965, .38), (.90, .72), (.66, .82), (.52, .70), (.33, .68), (.165, .64), (.045, .84), (.17, 1.00), (.33, .93), (.50, .88), (.64, .93), (.68, 1.10), (.56, 1.20), (.40, 1.20)], .032, AZUL, 'perola', .15, True)
    T.voluta(.222, .455, .098, -1, 0, AMARC, 1.12, ouro=True); T.voluta(.700, .635, .104, 1, 2., AMARC, 1.12, ouro=True); T.cabeca(.45, 1.035, math.pi - .12, .30, True, boca=.42); return filete(T.campos(), .0024, .0056)


def desenho_lado(ppm):
    w, h = .74, .60; T = nt.Talha(w, h, ppm, False, fundo_cor=PRET, alto=.022); T.recheio = (.026, .007, None); nt.fera(T, .37, .30, .53, gira=-1.25, cor=AMAR, mole=1.18); nt.serpe(T, [(.03, .10), (.16, .05), (.30, .16), (.46, .34), (.62, .40), (.70, .26), (.60, .10), (.44, .06)], .020, VERM, 'perola', .11); return filete(T.campos())


def desenho_frente(ppm):
    w, h = 1.02, .33; T = nt.Talha(w, h, ppm, False, fundo_cor=VERM, alto=.020); T.recheio = (.020, .006, None); x = np.linspace(.03, w - .10, 60)
    for s, c, e in ((1, AZUL, 'perola'), (-1, AMAR, 'risca')): nt.serpe(T, np.stack([x if s > 0 else w - x, h / 2 + s * .098 * np.sin((x - .03) / (w - .13) * math.pi * 6)], 1), .034, c, e, .12, s < 0)
    T.fio([(x_, h / 2) for x_ in np.linspace(.02, w - .02, 30)], .011, None, 'quilha', liso=False); return filete(T.campos())


def desenho_perna(ppm):  # (one face of it: its edges stay calm, so the leg stays square)
    w, h = .1175, .78; T = nt.Talha(w, h, ppm, False, fundo_cor=PRET, alto=.010); nt.corrente(T, w / 2, .02, h - .04, .027, 9, .0165, (AMAR, VERM), ('veio', 'risca'), .06, False); return filete(T.campos(), .0014, .0032)


def pelagem(w, h, ppm, L, fio, crespo, semente):
    """Fur as a picture (0..1, its first row the top): hair combed down and a little outward along one flow, gathered in tufts L long that taper to a point, each lying on the next.
    fio: a tuft's width; crespo: the crimp of wool (radians). Seeded."""
    n, m = int(h * ppm), int(w * ppm); rs = np.random.default_rng(semente); X, Y = np.meshgrid((np.arange(m) + .5) / ppm - w / 2, (np.arange(n) + .5) / ppm); liso = lambda sg, r: (lambda z: (z - z.mean()) / z.std())(nd.gaussian_filter(r.standard_normal((n, m)), sg * ppm, mode='nearest'))
    an = .55 * X / (w / 2) + .28 * liso(.075, rs) + .10 * liso(.022, rs) + crespo * np.sin(Y * TAU / (L * .30) + 2.2 * liso(.030, rs)); dx, dy = np.sin(an), np.cos(an)
    def penteia(z, comp):  # (the noise drawn out along the flow, both ways)
        k = 26; ps = comp * ppm / k; ac = z.copy()
        for sg in (1, -1):
            x, y = np.meshgrid(np.arange(m, dtype=np.float32), np.arange(n, dtype=np.float32))
            for _ in range(k): c = [y, x]; u_, v_ = nd.map_coordinates(dx, c, order=1, mode='nearest'), nd.map_coordinates(dy, c, order=1, mode='nearest'); x = x + sg * ps * u_; y = y + sg * ps * v_; ac = ac + nd.map_coordinates(z, [y, x], order=1, mode='nearest')
        return (ac - ac.mean()) / ac.std()
    from scipy.special import erf
    out = np.zeros((n, m)); fino = .5 + .5 * erf(penteia(rs.standard_normal((n, m)), L * .30) / 1.41)
    for c in range(2):  # (two coats: the one under fills what the other leaves)
        q = penteia(liso(fio * .42, rs), L * .9); q = (.5 + .5 * erf(q / 1.41)) * w / fio / 4.2; id_ = np.floor(q); lado = np.abs(q - id_ - .5) * 2; t_ = (np.sin(id_ * 12.9898 + c * 3.1) * 43758.5453 % 1 + (Y + .35 * L * liso(.012, rs) * .25) / L) % 1
        cor = np.clip(1 - (lado / np.clip(1.02 - t_ ** 2.2, .05, 1)) ** 2, 0, 1) ** .5; out = np.maximum(out, cor * (1. - .10 * t_) * (1 - .22 * c) * (.35 + .65 * np.clip(t_ * 5, 0, 1)))
    return np.clip(.66 * out + .34 * fino * (.35 + .65 * out), 0, 1)


def pele(cam, larg, tufo, k, semente, crespo=0.):
    """A fleece laid along a way (y, z): larg(s 0..1) its half width; tufo = (a tuft's length, its width, how thick the coat). → (high, light)."""
    C = f.suave(cam, 200); sL = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); H = sL[-1]; T = nrm(np.gradient(C, axis=0)); rs = np.random.default_rng(semente); fa = rs.random(12) * TAU; l, w, a = tufo; WX = 1.12; ph = pelagem(WX, H, 900 * k, l, w, crespo, semente)
    ond = lambda s, q: .030 * np.sin(s * 9 + fa[q]) + .018 * np.sin(s * 23 + fa[q + 1])
    def pt(u_, v, alto=0., pelo_=False):
        s = v * H; y, z = np.interp(s, sL, C[:, 0]), np.interp(s, sL, C[:, 1]); ty, tz = np.interp(s, sL, T[:, 0]), np.interp(s, sL, T[:, 1]); x = u_ * (larg(np.clip(v, 0, 1)) + ond(s, 0) * (u_ > 0) + ond(s, 3) * (u_ < 0)); b = .009 * np.sin(x * 17 + fa[6]) * np.sin(s * 13 + fa[7]) + alto
        if pelo_: hh = le_img(ph, x + WX / 2, H - s, WX, H, False); e = np.minimum(1 - np.abs(u_), np.minimum(v, 1 - v) * 4); b = b + a * 1.35 * hh * np.clip(e / .10, .12, 1) ** .5; A['fio'] = hh
        return np.stack([x, y + tz * b, z - ty * b], -1), np.stack([x, s], -1)
    A = {}
    def fecha(U, W, *q, **kw): P, uv = pt(U, W, *q, **kw); m = f.grade(P, uv=uv); return m if (m.normais() * (P.reshape(-1, 3) - pt(U, W, -.05)[0].reshape(-1, 3))).sum() > 0 else f.grade(P, uv=uv, vira=True)
    U, W = np.meshgrid(np.linspace(-1, 1, int(920 * k)), np.linspace(0, 1, int(H * 920 * k)), indexing='ij'); al = fecha(U, W, pelo_=True); al.marca(am=A['fio'].ravel().astype(np.float32))
    us = np.array([-1, -.93, -.78, -.6, -.4, -.2, 0, .2, .4, .6, .78, .93, 1]); vs = np.linspace(0, 1, 38); U, W = np.meshgrid(us, vs, indexing='ij'); e = np.minimum(1 - np.abs(U), np.minimum(W, 1 - W) * H / .3); cheio = a * .95 * np.clip(e / .10, .12, 1) ** .5; U2 = U * (1 + (np.abs(U) > .99) * np.where(np.arange(38) % 2, .026, -.012)[None]); W2 = np.where(W >= .999, W + np.where(np.arange(13) % 2, .012, -.012)[:, None], W); le = fecha(U2, W2, cheio)
    return zera(al), f.fecha_normais(f.Malha(le.V, le.tri(), uv=le.uv), 110)


def _trono(tam):
    k = 1. if tam >= 1024 else .45; ppm = int(1000 * (1 if k == 1 else .5)); L = []; E2 = f.ESPELHO; I = np.eye(4); uv = lambda a, v: np.stack([a, v], -1); Pc = lambda n, al, le, vz, id_, g=.012, **q: L.append(Peca(n, al, le, vz, id=id_, gaiola=g, **q))
    # the back: one board, carved on both faces; its frame is cut in it
    c = desenho_costas(ppm); cm = macio(c, .005)
    def costas(a, v, c=c):
        x = a - WB / 2; top = cume(x); y = v * top; h, M = nt.le(c, a, y); dy = (top - y) * .86; b = np.minimum(np.minimum(a, WB - a), np.minimum(y, dy)); on = nt.passo(.050, .056, b); d = h * on + (1 - on) * .016; r = np.sqrt(np.clip(1 - ((b - .036) / .011) ** 2, 0, 1)); d = d + r * (.003 + .008 * np.abs(np.sin((a + y) * 110)) ** .6); M = {q: w * (on > .5) for q, w in M.items()}; M['ouro'] = np.maximum(M['ouro'], (r > .15) * 1.); pr = nt.passo(.024, .020, b); rg = lin3(PRET)
        for q, w in zip('rgb', rg): M[q] = M[q] + w * pr
        M['pt'] = np.maximum(M['pt'], pr); return np.stack([x, y, .026 + d], -1), _z(M, a.shape)
    al = casca(costas, np.linspace(0, WB, int(1000 * k)), np.linspace(0, 1, int(1250 * k)), lambda a, v: uv(a, v * cume(a - WB / 2))); le = talhado(casca(lambda a, v: costas(a, v, cm), np.linspace(0, WB, 170), np.linspace(0, 1, 200), lambda a, v: uv(a, v * cume(a - WB / 2))), 1900); inc = rot_x(-.05); Pc('costas', al, le, [mat(inc, (0, YB, -.375)), mat(inc @ rot_y(math.pi), (0, YB, -.375))], 1, .016)
    # the sides, both faces; the front of the chest
    def quadro(c, w, h, bor=.028):
        def fn(a, v, c=c):
            H, M = nt.le(c, a, v); b = np.minimum(np.minimum(a, w - a), np.minimum(v, h - v)); on = nt.passo(bor, bor + .005, b); r = np.sqrt(np.clip(1 - ((b - bor * .55) / .0075) ** 2, 0, 1)); M = {q: x * (on > .5) for q, x in M.items()}; M['ouro'] = np.maximum(M['ouro'], (r > .2) * 1.); return np.stack([a - w / 2, v, .014 + H * on + (1 - on) * .010 + r * (.001 + .006 * np.abs(np.sin((a + v) * 150)) ** .6)], -1), _z(M, a.shape)
        return fn
    cl = desenho_lado(ppm); fn = quadro(cl, .74, .60); fl = quadro(macio(cl, .004), .74, .60); Pc('lado', casca(fn, np.linspace(0, .74, int(740 * k)), np.linspace(0, .60, int(600 * k)), uv), talhado(casca(fl, np.linspace(0, .74, 120), np.linspace(0, .60, 100), uv), 560), [q @ mat(rot_y(math.pi / 2) @ rot_y(g), (.555, .155, .01)) for q in (I, E2) for g in (0, math.pi)], 1)
    cf = desenho_frente(ppm); fn = quadro(cf, 1.02, .33, .022); fl = quadro(macio(cf, .004), 1.02, .33, .022); Pc('frente', casca(fn, np.linspace(0, 1.02, int(1000 * k)), np.linspace(0, .33, int(330 * k)), uv), talhado(casca(fl, np.linspace(0, 1.02, 150), np.linspace(0, .33, 50), uv), 460), [mat(t=(0, .115, .405)), mat(rot_y(math.pi), (0, .115, -.405))], 1)
    # the legs, square, carved on every face
    cp = desenho_perna(ppm)
    def perna(a, v, c=cp):
        an = a / .235 * math.pi; q_ = (a + .05875) % .1175; H, M = nt.le(c, q_, v - .035); qb = np.minimum(q_, .1175 - q_); on = nt.passo(.035, .041, v) * nt.passo(.79, .784, v) * nt.passo(.007, .0095, qb); r1, _ = corda(an, v, 0, .035, 14, .010); r2, _ = corda(an, v, .79, .82, 14, .012); d = H * on + r1 + r2; M = {q: x * on for q, x in M.items()}; M['ouro'] = np.maximum(M['ouro'], (r2 > .002) * 1.); d = d + .006 * (1 - on) * nt.passo(.035, .041, v) * nt.passo(.79, .784, v); ca, sa = np.cos(an), np.sin(an); e = .42; return np.stack([(.054 + d) * np.sign(sa) * np.abs(sa) ** e, v, (.054 + d) * np.sign(ca) * np.abs(ca) ** e], -1), _z(M, a.shape)
    as_ = lambda n: np.linspace(0, .235, n); al = casca(perna, as_(int(330 * k)), np.linspace(0, .82, int(900 * k)), uv); le = talhado(casca(lambda a, v: perna(a, v, macio(cp, .003)), as_(26), np.linspace(0, .82, 90), uv), 230); Pc('perna', al, le, [q @ mat(t=t_) @ g for q in (I, E2) for g in (I, E2) for t_ in ((.565, 0, .405), (.565, 0, -.405))] + [q @ mat(rot_x(-.05), (.565, .81, -.408)) @ g for q in (I, E2) for g in (I, E2)], 2, .010)
    # the rails: the arms, bowed, their grain along them; the arch over the back; the seat, its sill
    sec = lambda n, a, b: (lambda q: np.stack([np.sign(np.cos(q)) * np.abs(np.cos(q)) ** .7 * a, np.sign(np.sin(q)) * np.abs(np.sin(q)) ** .7 * b], 1))(np.arange(n) * TAU / n)
    def haste(C, a, b, n1, n2, nome, vz, rel, id_=3, **q):
        C = f.suave(C, 80); hi = f.varre(sec(int(150 * max(k, .6)), a, b), f.reparte(C, int(600 * k) + 60), up=(0, 1, 0), relevo=rel, tampas=False); lo = f.varre(sec(n1, a * 1.04, b * 1.04), f.reparte(C, n2), up=(0, 1, 0), tampas=False); Pc(nome, zera(hi), f.fecha_normais(f.Malha(lo.V, lo.tri(), uv=lo.uv), 70), vz, id_, .010, **q)
    haste([(.565, 1.02, -.42), (.590, .985, -.28), (.605, .915, -.06), (.590, .862, .18), (.565, .845, .37)], .030, .044, 12, 14, 'braco', [I, E2], lambda u_, v_: -.0035 * np.exp(-((np.abs(np.asarray(v_) % .5 - .25) - .12) / .012) ** 2), 7)
    xs = np.linspace(-WB / 2 - .02, WB / 2 + .02, 40); arc = np.stack([xs, YB + (cume(xs) + .012) * math.cos(.05), -.375 - (cume(xs)) * math.sin(.05)], 1); haste(arc, .044, .040, 12, 30, 'arco', [I], lambda u_, v_: .007 * np.abs(np.sin(np.asarray(u_) * 120 + np.asarray(v_) * TAU)) ** .6 if np.max(u_) > 1.2 else 0)
    bx = f.caixa_alta(1.06, .055, .80, .008, .004 / k, lambda q, a, b: 0 * a, max_n=300); Pc('assento', zera(bx), f.caixa(1.06, .055, .80, .008), [mat(t=(0, .485, 0))], 3, .008, peso=.45); bx = f.caixa_alta(1.05, .075, .82, .010, .004 / k, lambda q, a, b: -.004 * (np.abs(np.abs(b) - .022) < .002) * (q in 'xXzZ'), max_n=300); Pc('soleira', zera(bx), f.caixa(1.05, .075, .82, .010, faces='xXzZY'), [mat(t=(0, .075, 0))], 3, .008, peso=.45)
    # the beasts' heads: two that end the arms, two that watch over the back
    ca = zera(esculpe(cabeca_fera(), .0055 if k == 1 else .010)); Pc('cabeca', ca, f.leve_de(ca, 1500, .010), [q @ mat(rot_x(.10), (.565, .895, .405), .28) for q in (I, E2)] + [q @ mat(rot_y(.55) @ rot_x(.05), (.570, 1.725, -.355), .37) for q in (I, E2)], 4, .022, peso=.40)
    haste([(.565, .80, .395), (.565, .86, .385), (.565, .905, .400)], .050, .052, 10, 4, 'gola', [q @ g for q in (I, E2) for g in (I, mat(rot_x(-.05), (0, .845, .0)) @ mat(t=(0, -.01, -.79)))], lambda u_, v_: 0)
    # the furs: a bear's over the seat and down to the floor, a sheep's upon it, only over the seat: nothing hides the beast of the back
    al, le = pele([(.53, -.33), (.528, .0), (.532, .30), (.522, .42), (.455, .475), (.30, .480), (.12, .485), (.035, .535), (.022, .66)], lambda s: .47 - .05 * np.exp(-((s - .55) / .12) ** 2) - .10 * nt.passo(.80, 1., s), (.085, .017, .016), max(k, .5), 3); Pc('urso', al, le, [I], 5, .030, peso=.8)
    al, le = pele([(.600, -.300), (.578, -.24), (.565, -.10), (.565, .18), (.568, .36), (.545, .465), (.46, .520), (.36, .527), (.30, .530)], lambda s: (.300 + .05 * np.sin(s * math.pi)) * np.sqrt(np.clip(1 - np.clip((np.abs(s - .5) - .28) / .235, 0, 1) ** 2, .06, 1)), (.062, .021, .022), max(k, .5), 7, .55); Pc('ovelha', al, le, [I], 6, .034, peso=.9)
    dens = f.empacota(L, tam, 5); print('  %.0f pontos/m' % dens); return L, f.grava(L, tam, MD, ao_longe=.4), dens


def pelo(T, cor, raiz, s, claro=0.):
    """Hair: dark at its root and in the partings, pale at its points; every lock its own, and the hide's own darker saddle. claro: how pale the wool is all through."""
    n = t.ruido(T.P, .22, s, 3)[..., None]; q = t.ruido(T.P, .012, s + 1, 3)[..., None]; g = t.passo(.18, .88, T['am'])[..., None] * (.70 + .6 * q); g = claro + (1 - claro) * np.clip(g * (1 - .45 * T.fundo[..., None]), 0, 1); c = t.lin(raiz) * (1 - g) + t.lin(cor) * g; return c * (.62 + .75 * n), .86, 0., .0003


@feito
def trono(tam=2048):
    p, m, dens = assado('trono', lambda: _trono(tam)); T = t.Tela(m, dens); carvalhos(T, (3,), (7,)); ou = np.maximum(pinta(T), bicho(T)); T.suja('#160d07', .78, .10, 1 - .7 * ou, longe=.5); T.gasta(.55, 1.45); T.poe(t.ouro(T, rug=.32), ou); T.poe(pelo(T, '#6e4c30', '#140b07', 41), T.id(5)); T.poe(pelo(T, '#b9a37c', '#6b5840', 47, .34), T.id(6)); tex = T.fim(ao=.95)
    guarda('trono', dict(trono=dict(t=tex)), {'trono': dict(lods=f.lods(p), anc=dict(assento=(0, .56, .05)))})


# ------------------------------ the god of the temple ------------------------------
WI, HI, AI = 1.30, 1.36, math.radians(154)  # (the drawing round his body: its breadth, its height; how far round it goes — his back is to the wall)
def desenho_deus(ppm):
    """His tunic: two beasts that look at one another under the belt, the serpent of the deep wound between them; over it the plaits of his cloak's hems at the two sides."""
    w, h = WI, HI; c = w / 2; T = nt.Talha(w, h, ppm, False, fundo_cor=VERM, alto=.024); T.recheio = (.030, .008, None)
    nt.fera(T, c - .33, .30, .56, cor=AMARC, mole=1.12); nt.fera(T, c + .33, .30, .56, True, cor=AMARC, mole=1.12); nt.serpe(T, [(c - .02, .56), (c - .11, .47), (c + .09, .37), (c - .09, .27), (c + .08, .17), (c - .06, .09), (c - .20, .05), (c - .42, .06)], .030, AZUL, 'perola', .17)
    for s in (-1, 1): T.fio([(.015 + (w - .03) * q, .665 + s * .030 * math.sin(q * TAU * 6.5)) for q in np.linspace(0, 1, 150)], .017, AMARC if s > 0 else AZUL, 'risca' if s > 0 else 'perola', liso=False)
    for y in (.612, .718): T.fio([(.01, y), (w - .01, y)], .010, None, 'quilha', liso=False, solto=True)
    for s in (-1, 1): nt.corrente(T, c + s * .46, .75, 1.33, .070, 3, .024, (AZUL, AMARC), ('perola', 'risca'), .10)
    return T.campos()


def _deus(tam):
    k = 1. if tam >= 1024 else .5; ppm = int(900 * (1 if k == 1 else .55)); L = []; I = np.eye(4); E2 = f.ESPELHO; Y0 = .14; c = desenho_deus(ppm); cm = macio(c, .005); uv = lambda a, v: np.stack([a, v], -1)
    ys = [0, .10, .60, .70, 1.05, 1.24, 1.34, 1.42, 1.47]; rx_ = [.262, .250, .222, .222, .250, .252, .225, .165, .10]; rz_ = [.196, .188, .172, .172, .190, .188, .172, .135, .09]
    def fn(a, v, c=c):
        an = (a / WI * 2 - 1) * AI; h, M = nt.le(c, a, v - .035); on = nt.passo(.030, .040, v) * nt.passo(1.36, 1.30, v); r1, _ = corda(an, v, 0, .035, 30, .016); d = h * on + r1; M = {q: x * on for q, x in M.items()}; rx, rz = np.interp(v, ys, rx_), np.interp(v, ys, rz_); sa, ca = np.sin(an), np.cos(an); e = .82
        return np.stack([(rx + d) * np.sign(sa) * np.abs(sa) ** e, Y0 + v, (rz + d) * np.sign(ca) * np.abs(ca) ** e], -1), _z(M, a.shape)
    al = casca(fn, np.linspace(0, WI, int(1100 * k)), np.linspace(0, 1.47, int(1250 * k)), uv); le = talhado(casca(lambda a, v: fn(a, v, cm), np.linspace(0, WI, 200), np.linspace(0, 1.47, 220), uv), 3300); L.append(Peca('corpo', al, le, [I], id=1, gaiola=.016))
    vu = vulto(.0021 if k == 1 else .0040); L.append(Peca('rosto', vu, f.leve_de(vu, 3400, .0034), [mat(t=(0, 1.565, .012), s=2.02)], id=2, gaiola=.006, peso=1.25 * 2.02))
    # (an arm in its sleeve, ringed at the wrist, the fist shut round the haft: the other is the same, lower)
    T_ = lambda p, r, k=0., **q: u(f.Tubo(p, r, **q), k); E = lambda x, y, z, a, b, c_, k_=0.: u(f.Ellipsoid(v3(x, y, z), (a, b, c_)), k_)
    def braco(sx, my):
        P = [T_([(.205, 1.50, -.01), (.268, 1.44, .00), (.318, 1.26, .015), (.325, 1.12, .060), (.255, my + .035, .165), (.165, my + .005, .232)], [.072, .086, .072, .066, .060, .050], .02)]; mao = [E(.030, my, .262, .062, .046, .046, .01)] + [T_([(.066, my + .030 - i * .020, .286), (.020, my + .031 - i * .020, .314), (-.030, my + .031 - i * .020, .300), (-.046, my + .030 - i * .020, .262)], [.0100, .0125, .0125, .0100], .004) for i in range(4)] + [T_([(.055, my + .040, .250), (.012, my + .056, .290), (-.022, my + .046, .300)], [.016, .015, .012], .008)]
        an = lambda c_, r, e, d: T_(np.stack([c_[0] + r * (np.cos(q := np.linspace(0, TAU, 26)) * d[0][0] + np.sin(q) * d[1][0]), c_[1] + r * (np.cos(q) * d[0][1] + np.sin(q) * d[1][1]), c_[2] + r * (np.cos(q) * d[0][2] + np.sin(q) * d[1][2])], 1), e, .002); ax = nrm(v3(.090, .025, -.067)); d1 = nrm(np.cross(ax, [0, 1, 0])); d2 = np.cross(ax, d1); ouro = [an(v3(.150, my + .006, .238) + ax * q, .053, .010, (d1, d2)) for q in (0, .024, .048)]
        m = f.barro(P + mao + ouro, .0046 if k == 1 else .009); V = m.V; cp, cm_, co = (f.campo(q, V) for q in (P, mao, ouro)); o = co < np.minimum(cp, cm_) + .0008; man = (cp < cm_) & ~o; s_ = V[:, 1] * 1.0 - V[:, 2] * .9; pr = np.abs(np.sin(s_ * 70 + 1.2 * np.sin(V[:, 0] * 14))) ** .7; m = m.desloca(-.0075 * (1 - pr) * man); rg = lin3(AZUL); m.marca(ouro=o, r=man * rg[0], g=man * rg[1], b=man * rg[2], pt=man * 1.); m = zera(m); q = m.move(mat(np.diag([sx, 1, 1]))) if sx < 0 else m; return q, f.leve_de(q, 1250, .0085)
    for n, sx, my in (('braco-e', 1, 1.005), ('braco-d', -1, .915)): L.append(Peca(n, *braco(sx, my), [I], id=3, gaiola=.016, peso=1.05))
    # his hammer, head down: iron, its band and its knot inlaid with gold; the haft bound with cord
    w, h, d = .37, .175, .16; pn = nt.Talha(w - .05, h - .05, 1400, False, fundo_cor=PRET, alto=.008); x = np.linspace(.012, w - .062, 70)
    for s in (-1, 1): pn.fio(np.stack([x, (h - .05) / 2 + s * .040 * np.sin((x - .012) / (w - .074) * math.pi * 4)], 1), .015, AMARC, 'risca')
    pn = pn.campos(); fz = lambda a, b: nt.le(pn, a + w / 2 - .025, b + h / 2 - .025)
    bx = f.caixa_alta(w, h, d, .010, .0022 / k, lambda q, a, b: fz(a, b)[0] * (np.abs(a) < w / 2 - .026) * (np.abs(b) < h / 2 - .026) - .004 * (np.minimum(w / 2 - np.abs(a), h / 2 - np.abs(b)) > .022) if q in 'zZ' else 0 * a, max_n=400); V = bx.V; b_ = np.minimum(w / 2 - np.abs(V[:, 0]), h / 2 - np.abs(V[:, 1])); q, M = fz(V[:, 0], V[:, 1]); fr = np.abs(V[:, 2]) > d / 2 - .012
    bx.marca(ouro=((M['pt'] > .5) & (q > .0015) & (b_ > .026) | (b_ > .008) & (b_ < .019)) & fr); bx.marca(ferro=1 - bx.A['ouro']); L.append(Peca('martelo', zera(bx), f.caixa(w, h, d, .010), [mat(t=(0, .735, .262))], id=4, gaiola=.010, peso=1.3))
    C = np.array([(0, .80, .262), (0, .90, .262), (0, 1.0, .262), (0, 1.085, .262)]); sec = lambda n: f.redonda(n, .0245); hi = f.varre(sec(60), f.reparte(C, 160), up=(0, 0, 1), relevo=lambda u_, v_: .003 * np.abs(np.sin(np.asarray(u_) * 260 + np.asarray(v_) * TAU)), tampas=True); lo = f.varre(sec(8) * 1.05, f.reparte(C, 2), up=(0, 0, 1), tampas=True); L.append(Peca('cabo', zera(hi), f.fecha_normais(f.Malha(lo.V, lo.tri(), uv=lo.uv), 70), [I], id=5, gaiola=.008, peso=.6))
    bx = f.caixa_alta(.82, .14, .60, .010, .004 / k, lambda q, a, b: -.006 * (np.abs(np.abs(b) - .030) < .004) * (q in 'xXzZ') - .003 * (np.abs(np.sin(a * 22)) > .985) * (q in 'xXzZ'), max_n=400); L.append(Peca('plinto', zera(bx), f.caixa(.82, .14, .60, .010, faces='xXzZY'), [mat(t=(0, .07, .0))], id=6, gaiola=.010, peso=.5))
    dens = f.empacota(L, tam, 4); print('  %.0f pontos/m, %d tri' % (dens, sum(len(q.leve.tri()) for q in L))); return L, f.grava(L, tam, MD, ao_longe=.45), dens


@feito
def deus(tam=1024):
    p, m, dens = assado('deus', lambda: _deus(tam)); T = t.Tela(m, dens); carvalhos(T, (6,)); ou = np.maximum(pinta(T), bicho(T)); T.poe((t.lin('#a5793c') * (.66 + .68 * t.ruido(T.P, .02, 9, 3)[..., None]), .6, 0., 0.), T.id(2) * t.passo(.42, .6, T['am'])); T.suja('#160d07', .70, .10, 1 - .7 * ou, longe=.45); T.gasta(.6, 1.5)
    T.poe(t.ferro(T, (.17, .165, .16), .40), t.passo(.42, .6, T['ferro'])); T.poe(t.ouro(T, rug=.32), ou); guarda('deus', dict(deus=dict(t=T.fim(ao=.95))), {'estatua-deus': dict(lods=f.lods(p), anc=None)})


if __name__ == '__main__': A.main()
