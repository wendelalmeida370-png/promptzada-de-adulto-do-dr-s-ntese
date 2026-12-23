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
A = Atelie('nordico', herois=('trono',), Q=dict(trono=dict(a=50, n=50, o=70)), relevo=dict(trono=.45, coluna=.5, proa=.5))
feito, assado, guarda = A.feito, A.assado, A.guarda
AMAR, VERM, PRET, AZUL = '#a8742a', '#641d12', COR['preto'], '#29435e'  # (the red as it is after a winter of smoke)


# ------------------------------ the post ------------------------------
RF, HF = .262, 3.30; WF = math.pi * RF  # (the shaft's radius; a length of it: one on the outer posts, two on the inner ones; half its round — the picture comes twice)


def desenho_fuste(ppm):
    """Half the round of the post, 3.14 tall: two great beasts, one over the other, each with a serpent at its throat."""
    w, h = WF, HF - .16; T = nt.Talha(w, h, ppm, True, fundo_cor=VERM, alto=.027); T.recheio = (.034, .0095, None)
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
    fino = tam >= 1536; k = 1. if fino else .5; ppm = int(1000 * (1 if fino else .55)); c = desenho_fuste(ppm); W = WF; cm = macio(c, .0045); g = .004  # (the halves overlap a hair: no light through the seam)
    def fuste(a, y, c=c):  # (a: metres round, from the back seam)
        an = a / RF; h, M = nt.le(c, a, y - .08); d = nt.passo(.078, .083, y) * nt.passo(HF - .078, HF - .083, y); r1, _ = corda(an, y, .0, .078); r2, _ = corda(an, y, HF - .078, HF, 22); r = RF + h * d + r1 + r2 + .004; M = {q: v * (d > .5) for q, v in M.items()}; P = np.stack([r * np.sin(an), y, r * np.cos(an)], -1); return P, _zeros(M, a.shape)
    nu, nv = int(W * 1150 * k), int(HF * 1000 * k); uvf = lambda a, y: np.stack([a, y], -1); al = casca(fuste, np.linspace(-g * 2, W + g * 2, nu), np.linspace(0, HF, nv), uvf); le = talhado(casca(lambda a, y: fuste(a, y, cm), np.linspace(-g, W + g, 150), np.linspace(0, HF, 520), uvf), 1800); p1 = Peca('fuste', al, le, [np.eye(4), mat(rot_y(math.pi))], id=1, gaiola=.016, modelo='coluna')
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
    Lc = .345 * math.pi / 2; al = casca(cap, np.linspace(0, Lc, int(640 * k)), np.linspace(0, .875, int(950 * k)), uvb); le = talhado(casca(lambda a, v: cap(a, v, mkm), np.linspace(0, Lc, 90), np.linspace(0, .875, 150), uvb), 560); p3 = Peca('mascara', al, le, f.giros(4), id=1, gaiola=.016, modelo='capitel')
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
    for n, q in (('dente', D), ('lingua', L), ('olho', O)): m.marca(**{n: (f.campo(q, V) < cw + .0003).astype(np.float32) if q else 0.})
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
LP = f.suave([(.00, .20), (.60, .17), (1.20, .17), (1.75, .21), (2.18, .31), (2.48, .44), (2.70, .56)], 400)  # (its neck's way: y, z)
def desenho_pescoco(ppm):
    w, h = .47, 2.85; T = nt.Talha(w, h, ppm, False, fundo_cor=VERM, alto=.021); c = w / 2; T.recheio = (.020, .0065, None)
    nt.corrente(T, c, .02, 1.52, .135, 3, .024, (AZUL, AMAR), cabecas=.13); nt.fera(T, c + .012, 2.02, .60, cor=AMAR, mole=1.15, cauda=None); nt.serpe(T, [(.44, 1.62), (.30, 1.58), (.10, 1.66), (.03, 1.86), (.16, 2.04), (.36, 2.10), (.44, 2.28), (.33, 2.46), (.14, 2.50), (.05, 2.62), (.12, 2.76), (.28, 2.78)], .019, AZUL, 'perola', .10); return T.campos()


def _pescoco(ppm, k):
    c = desenho_pescoco(ppm); cm = macio(c, .004); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(LP, axis=0), axis=1))]); T = nrm(np.gradient(LP, axis=0)); H = L[-1]
    def fn(a, v, c=c):
        an = a / .47 * math.pi; i = lambda q: np.interp(v, L, q); y, z, ty, tz = i(LP[:, 0]), i(LP[:, 1]), i(T[:, 0]), i(T[:, 1]); rx = np.interp(v, [0, 1.2, 2.1, H], [.165, .150, .128, .125]); rz = np.interp(v, [0, .8, 1.6, 2.3, H], [.165, .165, .185, .165, .150])
        h, M = nt.le(c, a, v * 2.85 / H, ); bo = nt.passo(.0, .012, a) * nt.passo(.47, .458, a); d = h * bo; ca, sa = np.cos(an), np.sin(an); e = .82; sx = np.sign(sa) * np.abs(sa) ** e; cz = np.sign(ca) * np.abs(ca) ** e
        ro = np.sqrt(np.clip(1 - (a / .030) ** 2, 0, 1)); d = d * (a > .030) + ro * (.022 + .006 * np.abs(np.sin(v * 70 + a * 60)) ** .6); M = {q: x * (a > .032) for q, x in M.items()}; M['ouro'] = np.maximum(M['ouro'], 0)
        fx = (rx + d) * sx; fn_ = (rz + d) * cz; return np.stack([fx, y - tz * fn_, z + ty * fn_], -1), _z(M, a.shape)
    uv = lambda a, v: np.stack([a, v], -1); al = casca(fn, np.linspace(0, .47, int(480 * k)), np.linspace(0, H, int(2700 * k)), uv); le = talhado(casca(lambda a, v: fn(a, v, cm), np.linspace(0, .47, 64), np.linspace(0, H, 340), uv), 620); return al, le


CAB = mat(rot_x(.16), (0, 2.80, .60), KP)  # (the head on it: a little bent, to look at who comes in)
def _crina():
    """Where the curls of the mane stand, each side: up the nape, the greatest in the middle, thrown out and up as a crest is."""
    out = []; T = nrm(np.gradient(LP, axis=0))
    for i, (q, e, g) in enumerate(((.60, .80, -.55), (.685, .98, -.38), (.77, 1.08, -.20), (.85, 1.06, .0), (.925, .92, .24), (.985, .74, .55))): j = int(q * 399); y, z = LP[j]; ty, tz = T[j]; out.append(mat(rot_x(math.atan2(tz, ty) * .8) @ rot_z(g) @ rot_y(.30), (.075, y + tz * .10, z - ty * .10), e))
    return out
CRINA = _crina()


def cacho(k):
    """One curl of the mane, its root at the origin, thrown to +X and up, .40 long: a flat lock of three strands that ends in a scroll."""
    e, _ = f.espiral(.075, 1.35, .24, 60, 1); hst = f.suave([(-.06, -.10), (.06, -.045), (.16, .045), (.225, .150), (.262, .245)], 60)[:-1]; e = e @ np.array([[math.cos(.55), math.sin(.55)], [-math.sin(.55), math.cos(.55)]]); e = e - e[0] + [.262, .245]
    q = f.reparte(np.concatenate([hst, e[2:]]), 220); C = np.concatenate([q, (.030 * np.sin(np.linspace(0, 1, 220) * 2.2))[:, None]], 1); t_ = np.linspace(0, 1, 220); la = np.interp(t_, [0, .25, .5, .8, 1], [.048, .056, .044, .026, .012]); sec = f.redonda(60, 1, 1)
    r = lambda uu, vv: 0
    def monta(n, ns, rel):
        Q = f.reparte(C, n); l = np.interp(np.linspace(0, 1, n), t_, la); s = np.linspace(0, TAU, ns, endpoint=False); T_, N_, B_ = f.quadros(Q, up=(0, 0, 1)); nn, bb = np.cos(s), np.sin(s); g = (1 - rel * .30 * (.5 + .5 * np.cos(bb * math.pi * 3)) * (np.abs(bb) < .97)); P = Q[:, None] + N_[:, None] * (nn * g)[None, :, None] * l[:, None, None] * .55 + B_[:, None] * bb[None, :, None] * l[:, None, None]
        m = f.grade(P, fecha_v=True); c0, c1 = Q[0], Q[-1]; k0 = len(m.V); F = m.tri(); i = np.arange(ns); j = (i + 1) % ns; l0 = (n - 1) * ns; F = np.concatenate([F, np.stack([np.full(ns, k0), i, j], 1), np.stack([np.full(ns, k0 + 1), l0 + j, l0 + i], 1)]); m = f.Malha(np.concatenate([m.V, [c0, c1]]), F)
        if (m.normais()[:k0] * (P.reshape(-1, 3) - np.repeat(Q, ns, 0))).sum() < 0: m.F = m.F[:, ::-1]
        return m
    a = monta(int(420 * k), int(110 * k) + 8, 1); bb = np.abs(np.sin(a.V[:, 0] * 0)); a.marca(am=1.); return zera(a), f.fecha_normais(f.abre(monta(19, 7, 0), 60), 110)


def tabua(k, ppm):
    """One strake of the bow, from the stem out to the wall, and the one that ends them, carved: (high, light) twice. Clinker: its foot stands proud of the one below."""
    LX = np.array([(.085, .300, .0), (.20, .262, -.030), (.42, .175, -.085), (.68, .085, -.130), (.95, .012, -.160)]); C = f.suave(LX, 200); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); H = L[-1]; out = []; N = nrm(np.cross(np.gradient(C, axis=0), [0, 1, 0]) * -1); N = np.where(N[:, 2:] < 0, -N, N); bd = nt.Talha(H, .17, ppm, False, fundo_cor=PRET, alto=.013)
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


@feito
def coluna(tam=1024):
    p, m, dens = assado('coluna', lambda: _coluna(tam)); T = t.Tela(m, dens); carvalho(T); ou = pinta(T); T.poe(t.pedra(T, '#8d877c', '#5d5850', .14, .8), T['pedra'] > .5); T.suja('#160d07', .78, .10, 1 - .7 * ou, longe=.5); T.gasta(.55, 1.45); T.poe(t.ferro(T, (.13, .125, .12), .46), T['ferro'] > .5); T.poe(t.ouro(T, rug=.32), ou); tex = T.fim(ao=.95); q = lambda *n: [x for x in p if x.nome in n]
    guarda('coluna', dict(coluna=dict(t=tex)), {'coluna-base': f.lods(q('pe')), 'coluna-fuste': f.lods(q('fuste')), 'coluna-capitel': f.lods(q('mascara', 'aba', 'calco'))})


if __name__ == '__main__': A.main()
