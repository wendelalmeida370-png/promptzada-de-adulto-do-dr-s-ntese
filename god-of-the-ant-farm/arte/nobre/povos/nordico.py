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
AMAR, VERM, PRET, AZUL = '#b9822e', '#7d2618', COR['preto'], COR['azul']  # (the red as it is after a winter of smoke)


# ------------------------------ the post ------------------------------
RF, HF = .262, 3.30; WF = math.pi * RF  # (the shaft's radius; a length of it: one on the outer posts, two on the inner ones; half its round — the picture comes twice)


def desenho_fuste(ppm):
    """Half the round of the post, 3.14 tall: two great beasts, one over the other, each with a serpent at its throat."""
    w, h = WF, HF - .16; T = nt.Talha(w, h, ppm, True, fundo_cor=VERM, alto=.027); T.recheio = (.034, .0095, None)
    nt.fera(T, w * .50, .76, 1.04, cor=AMAR, pele='escama', mole=1.12); nt.fera(T, w * .50, 2.34, 1.04, True, cor=AMAR, pele='escama', mole=1.12)
    nt.serpe(T, [(w * .95, .03), (w * .55, .09), (w * .10, .26), (w * -.12, .50), (w * .20, .78), (w * .62, .86), (w * .95, 1.04), (w * .98, 1.28), (w * .66, 1.50), (w * .22, 1.53), (w * -.02, 1.36), (w * .02, 1.16), (w * .18, 1.06)], .030, AZUL, 'perola', .17, True)
    nt.serpe(T, [(w * .10, 1.60), (w * .45, 1.67), (w * .92, 1.86), (w * 1.10, 2.10), (w * .80, 2.36), (w * .38, 2.44), (w * .05, 2.62), (w * .02, 2.88), (w * .34, 3.08), (w * .78, 3.10), (w * 1.02, 2.94), (w * .98, 2.74), (w * .82, 2.64)], .030, AZUL, 'perola', .17)
    return T.campos()


def corda(ang, y, y0, y1, n=22, alto=.012):
    """A twisted rope round a post between two heights → (metres out, 0..1 where it is)."""
    k = np.clip((y - y0) / (y1 - y0), 0, 1); d = np.sqrt(np.clip(1 - (2 * k - 1) ** 2, 0, 1)); s = np.abs(np.sin(ang * n / 2 + (k - .5) * 2.6)) ** .55; return alto * d * (.55 + .45 * s), (d > 0).astype(np.float32)


def casca(fn, u, v, uv, A=None, fecha=False):
    """A skin from its points fn(u, v) → (P, masks): facing u × v. uv(u, v) metres."""
    U, V = np.meshgrid(u, v, indexing='ij'); P, M = fn(U, V); return f.grade(P, uv=uv(U, V), A={k: np.broadcast_to(q, U.shape).ravel() for k, q in M.items()})


def talhado(m, tri, peso=None):
    """The light one of a carved skin: the same skin with its relief, cut down to tri triangles, its uv kept."""
    return f.fecha_normais(f.decima(f.Malha(m.V, m.tri(), uv=m.uv), tri, uv='mantem', peso=peso), 60)


MK = ('r', 'g', 'b', 'pt', 'ouro', 'ferro', 'pedra')
def _zeros(M, sh): return {k: np.broadcast_to(M.get(k, 0.), sh) for k in MK}


def mascarao(ppm):
    """The capital's face, a quarter of its round: a bearded beast-man of the woods, eyes wide, his moustache growing into the knot that holds the beam."""
    w, h = .52, .74; T = nt.Talha(w, h, ppm, False, fundo_cor=VERM, alto=.030); c = w / 2; T.recheio = (.016, .006, None)
    for s in (-1, 1):
        X = lambda q: [(c + s * a, b) for a, b in q]
        T.fio(X([(.018, .30), (.06, .262), (.13, .275), (.185, .33), (.225, .27), (.205, .18), (.13, .13), (.045, .16), (-.03, .225), (-.09, .15), (-.075, .06), (-.02, .035)]), np.array([.020, .027, .028, .025, .022, .021, .020, .020, .018, .016, .012, .004]), AMAR, 'risca')
        T.fio(X([(.05, .225), (.03, .15), (.075, .085), (.15, .05), (.215, .085), (.245, .17), (.243, .30), (.235, .42), (.20, .50)]), np.array([.017, .018, .018, .017, .016, .015, .014, .012, .004]), AZUL, 'perola')
        T.fio(X([(.012, .415), (.040, .495), (.10, .535), (.175, .530), (.222, .485), (.236, .55), (.21, .635), (.14, .675), (.075, .655), (.072, .60), (.115, .592)]), np.array([.024, .031, .034, .031, .023, .021, .022, .021, .019, .016, .005]), AMAR, 'risca', nivel=1.15)
        olho = f.suave(X([(.040, .432), (.085, .470), (.135, .478), (.178, .452), (.135, .428), (.085, .420)]), 50, True); T.forma(X([(.022, .425), (.08, .492), (.14, .502), (.200, .455), (.14, .405), (.08, .398)]), None, 1.0, .010, .016); T.forma(olho, '#cfa24a', 1.2, .014, .012); a = np.linspace(0, TAU, 40, endpoint=False); T.forma(np.stack([c + s * (.098 + .021 * np.cos(a)), .448 + .021 * np.sin(a)], 1), PRET, 1.3, .017, .014)
        T.forma(X([(.055, .395), (.12, .385), (.175, .40), (.19, .36), (.15, .318), (.09, .31), (.05, .335)]), None, .95, .013, .025, sulcos=[(np.array(X([(.07, .372), (.12, .36), (.165, .375)])), .003, .5)])
    T.forma([(c - .020, .50), (c - .030, .42), (c - .052, .345), (c - .040, .312), (c, .300), (c + .040, .312), (c + .052, .345), (c + .030, .42), (c + .020, .50), (c, .525)], None, 1.3, .020, .026, sulcos=[(np.array([(c - .030, .322), (c - .040, .345)]), .006, .8), (np.array([(c + .030, .322), (c + .040, .345)]), .006, .8), (np.array([(c, .36), (c, .50)]), .0025, .35)]); T.voluta(c, .60, .040, 1, 0, AMAR, 1.2, 1.3, True); T.voluta(c, .690, .024, 1, 0, None, 1.1, 1.2, True); return T.campos()


HB, HC = .62, 1.02
def _coluna(tam):
    fino = tam >= 1536; k = 1. if fino else .5; ppm = int(1000 * (1 if fino else .55)); c = desenho_fuste(ppm); W = WF
    def fuste(a, y):  # (a: metres round, from the back seam)
        an = a / RF; h, M = nt.le(c, a, y - .08); d = nt.passo(.078, .083, y) * nt.passo(HF - .078, HF - .083, y); r1, _ = corda(an, y, .0, .078); r2, _ = corda(an, y, HF - .078, HF, 22); r = RF + h * d + r1 + r2 + .004; M = {q: v * (d > .5) for q, v in M.items()}; P = np.stack([r * np.sin(an), y, r * np.cos(an)], -1); return P, _zeros(M, a.shape)
    nu, nv = int(W * 1150 * k), int(HF * 1000 * k); uvf = lambda a, y: np.stack([a, y], -1); al = casca(fuste, np.linspace(0, W, nu), np.linspace(0, HF, nv), uvf); le = talhado(casca(fuste, np.linspace(0, W, 150), np.linspace(0, HF, 520), uvf), 1700); p1 = Peca('fuste', al, le, [np.eye(4), mat(rot_y(math.pi))], id=1, gaiola=.016, modelo='coluna')
    # --- the foot: a stone under it, the oak that swells, two iron hoops and the straps that tie them, a knot in every field
    kn = nt.Talha(.255, .24, ppm, False, fundo_cor=VERM, alto=.016); q = f.suave([(.128, .222), (.052, .165), (.032, .085), (.090, .030), (.150, .080), (.205, .165), (.235, .105), (.190, .035), (.110, .075), (.060, .175), (.030, .200), (.022, .150), (.075, .105), (.165, .120), (.220, .200), (.170, .215)], 300, True); kn.fio(q, .0125, AMAR, 'veio', fecha=True, liso=False); kn.recheio = (.014, .005, None); kn = kn.campos()
    PB, CB = f.perfil(('p', .372, 0), ('p', .372, .070), ('r', .352, .100, .35), ('p', .322, .100), ('r', .312, .36, .10), ('r', .276, .56, .06), ('p', .274, HB))
    def pe(a, v): return a
    nv = int(900 * k) + 200; s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(PB, axis=0), axis=1))]); R0 = .352; NG = 8; arco = TAU / 4
    def base(a, vv):
        an = a / R0 - arco / 2; r = np.interp(vv, s, PB[:, 0]); y = np.interp(vv, s, PB[:, 1]); w = TAU / NG; q = ((an + w / 2) % w) / w; x = (q - .5) * w * .312; ped = (y < .0995) | (r > .325); d = np.zeros_like(y); fe = np.zeros_like(y); M = {}
        d += np.where(ped, .0025 * np.sin(an * 40 + y * 90) * np.sin(y * 60 + an * 9), 0)
        for y0, y1 in ((.118, .178), (.452, .512)): b = nt.passo(y0, y0 + .003, y) * nt.passo(y1, y1 - .003, y) * (~ped); d = np.maximum(d, b * (.0085 + .002 * (np.abs(y - (y0 + y1) / 2) > .022))); fe = np.maximum(fe, b > .4)
        larg = .017 + .010 * np.exp(-((y - .315) / .035) ** 2); st = nt.passo(larg, larg - .003, np.abs(np.abs(x) - .312 * w / 2)) * (y > .16) * (y < .47); d = np.maximum(d, st * .0065); fe = np.maximum(fe, st > .4)
        for yy in (.148, .482, .315): rr = np.hypot(np.abs(x) - .312 * w / 2, y - yy); d = d + .008 * np.sqrt(np.clip(1 - (rr / .011) ** 2, 0, 1)); rr = np.hypot(x, y - yy) + (.0 if yy != .315 else 9); d = d + .008 * np.sqrt(np.clip(1 - (rr / .009) ** 2, 0, 1))
        h, K = nt.le(kn, x + .1275, y - .192); lim = (np.abs(x) < .312 * w / 2 - larg - .004) & (y > .184) & (y < .446); d = np.where(lim, h + .000, d); M = {q_: v * lim for q_, v in K.items()}; r1, on = corda(an, y, .535, HB, 22, .014); d = d + r1; M['ferro'] = fe * (fe > .5); M['pedra'] = ped.astype(np.float32); rr = r + d; return np.stack([rr * np.sin(an), y, rr * np.cos(an)], -1), _zeros(M, y.shape)
    uvb = lambda a, v: np.stack([a, v], -1); La = arco * R0; vs = np.unique(np.concatenate([np.linspace(0, s[-1], nv), s[[np.abs(PB - c_).sum(1).argmin() for c_ in CB]]])); al = casca(base, np.linspace(0, La, int(700 * k)), vs, uvb); le = talhado(casca(base, np.linspace(0, La, 60), np.unique(np.concatenate([np.linspace(0, s[-1], 170), s[[np.abs(PB - c_).sum(1).argmin() for c_ in CB]]])), uvb), 400); p2 = Peca('pe', al, le, f.giros(4), id=2, gaiola=.012, modelo='base')
    # --- the capital: round where it leaves the shaft, square under the beam; the four faces; the block over them, notched
    mk = mascarao(ppm); PC = np.array([(.0, .264), (.09, .266), (.16, .280), (.40, .322), (.66, .345), (.86, .352), (.875, .352)]); yc = f.suave(PC, 200)
    def cap(a, v):
        an = a / .345 - math.pi / 4; b = np.interp(v, yc[:, 0], yc[:, 1]); e = np.interp(v, [0, .10, .5, .86], [2, 2, 3.4, 7]); r = b / (np.abs(np.cos(an)) ** e + np.abs(np.sin(an)) ** e) ** (1 / e); h, M = nt.le(mk, a / (.345 * math.pi / 2) * .52, v - .115); d = nt.passo(.112, .118, v) * nt.passo(.858, .852, v); lado = nt.passo(0, .012, a) * nt.passo(.345 * math.pi / 2, .345 * math.pi / 2 - .012, a); r1, _ = corda(an, v, .0, .078); r1b, _ = corda(an, v, .080, .112, 30, .009); r = r + h * d * lado + r1 + r1b; M = {q_: x * d for q_, x in M.items()}; return np.stack([r * np.sin(an), v, r * np.cos(an)], -1), _zeros(M, a.shape)
    Lc = .345 * math.pi / 2; al = casca(cap, np.linspace(0, Lc, int(640 * k)), np.linspace(0, .875, int(950 * k)), uvb); le = talhado(casca(cap, np.linspace(0, Lc, 90), np.linspace(0, .875, 150), uvb), 560); p3 = Peca('mascara', al, le, f.giros(4), id=1, gaiola=.016, modelo='capitel')
    def aba(face, a_, b_):
        if face in 'yY': return 0 * a_, _zeros({}, a_.shape)
        z = np.abs(((a_ + .39) / .078) % 1 - .5) * 2; q = (b_ + .05) / .10; de = (np.abs(b_) < .030); v = nt.passo(.10, .0, np.abs(z - (b_ / .030 * .5 + .5))); d = -.007 * v * de - .003 * (np.abs(np.abs(b_) - .038) < .0022); ve = de & ((((a_ + .39) / .078 + .0) % 1 < .5) == (b_ > -9)); am = lin3(VERM); on = de * (z > b_ / .030 * .5 + .5); return d, _zeros(dict(r=am[0], g=am[1], b=am[2], pt=on.astype(np.float32)), a_.shape)
    ab = f.caixa_alta(.78, .10, .78, .006, .0026 / k, aba, max_n=420); p4 = Peca('aba', ab, f.caixa(.78, .10, .78, .006), [mat(t=(0, .875 + .05, 0))], id=3, gaiola=.010, modelo='capitel', peso=.8); ab2 = f.caixa_alta(.62, .05, .62, .006, .02, lambda q, a_, b_: (0 * a_, _zeros({}, a_.shape))); p5 = Peca('calco', ab2, f.caixa(.62, .05, .62, .006, faces='xXzZY'), [mat(t=(0, .975 + .022, 0))], id=3, gaiola=.008, modelo='capitel', peso=.5)
    L = [p1, p2, p3, p4, p5]; dens = f.empacota(L, tam, 5); print('  %.0f pontos/m' % dens); return L, f.grava(L, tam, MK, ao_longe=.35), dens
def lin3(c): return t.lin(c)


def carvalho(T, eixo=(0, 1, 0), s=0, clara='#a06a38', escura='#4a2a16', breu=1.0):
    """Oak: honey where hands and smoke have polished it, tar gathered in every cut."""
    T.poe(t.madeira(T, eixo, clara, escura, esc=.016, rug=.44, s=s)); g = t.passo(.35, 1., T.fundo) * .55 * breu; T.cor = T.cor * (1 - g[..., None]); return T


def pinta(T, gasto=.22, s=0):
    """The colours in the grounds and the fields: earth paint, thin at the edges; the beads and the eyes in gold."""
    ou = T['ouro'] > .5; m = np.stack([T['r'], T['g'], T['b']], -1); pt = np.clip(T['pt'], 0, 1); m = m / np.maximum(pt, .25)[..., None]; k = t.passo(.42, .60, T.sob(pt, ou.astype(np.float32)))
    P = T.P; n = t.ruido(P, .05, s, 4); b = t.ruido(P, .006, s + 1, 2); c = np.clip(m, 0, 1) * (1 + (n[..., None] - .5) * .55) * (1 + (b[..., None] - .5) * .2); w = np.clip(T.aresta * 1.1 + t.passo(.70, .80, t.ruido(P, .03, s + 2, 4)) * .8, 0, 1) * t.passo(.35, .65, t.ruido(P, .2, s + 3, 2) + gasto - .25); T.poe((c, .62 + .1 * n, 0., .0002), k * (1 - .75 * t.passo(.3, .6, w))); return ou.astype(np.float32)


@feito
def coluna(tam=1024):
    p, m, dens = assado('coluna', lambda: _coluna(tam)); T = t.Tela(m, dens); carvalho(T); ou = pinta(T); T.poe(t.pedra(T, '#8d877c', '#5d5850', .14, .8), T['pedra'] > .5); T.suja('#160d07', .78, .10, 1 - .7 * ou, longe=.5); T.gasta(.55, 1.45); T.poe(t.ferro(T, (.13, .125, .12), .46), T['ferro'] > .5); T.poe(t.ouro(T, rug=.32), ou); tex = T.fim(ao=.95); q = lambda *n: [x for x in p if x.nome in n]
    guarda('coluna', dict(coluna=dict(t=tex)), {'coluna-base': f.lods(q('pe')), 'coluna-fuste': f.lods(q('fuste')), 'coluna-capitel': f.lods(q('mascara', 'aba', 'calco'))})


if __name__ == '__main__': A.main()
