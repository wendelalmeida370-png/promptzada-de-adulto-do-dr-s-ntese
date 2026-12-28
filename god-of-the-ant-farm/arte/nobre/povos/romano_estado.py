# romano_estado: the state's hand of the Roman palace that is lived in — «a aula do mármore» (planos/vitrine.md §9) —: the treasury (the iron
# strongbox, the shelves behind their folding grille, the lesser coffer, the strong door), the ruler's study (the marble desk on its winged
# lions, the table of the map, the archive, the scribe's desk), the chamber (the high bed, the household shrine) and the small things of the state.
#   VENV/bin/python arte/nobre/povos/romano_estado.py arca [cofres pedras lenhos camara porta] [ver] [tinta]     sculpts, bakes and paints a set (drafts in NOBRE_RASCUNHO)
#   SO=mesa-gabinete TAM=512 …                                                     a quick draft of one function alone (never packed)
#   VENV/bin/python arte/nobre/povos/romano_estado.py pacote                       writes js/nobre-romano-corte-3.js
# Every piece is drawn EMPTY: what it holds is the building's (anc: apoioN a free top [x, y, z, w, d], nichoN a compartment [x, y, z, w, h, d]).
import math, os, pickle, sys, time
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.dirname(AQUI)]
from scipy import ndimage as nd
import forma as f, tinta as t, motivos as mo, banca as bc, cai
from forma import Peca, TAU, le_img, mat, rot_x, rot_y, rot_z, v3, u, tira
from banca import Des, T, DG, ESP, q90, FINO, aneis, disco, OVO, CONTA, PALM, des_
from relevo import Folha, traco
from cores import ROMANO as C_
from atelie import Atelie
import grego as gr, romano_b as rb
from romano_b import E, K2, T_ as Tb, S2, _k
volta = gr.volta; PI = math.pi

A = Atelie('romano', grupo='corte', sufixo='-3', herois=(), Q0=dict(a=31, n=22, o=25), relevo={k: .85 for k in ('arca', 'cofres', 'pedras', 'lenhos', 'camara', 'panos')})
feito, assado, guarda = A.feito, A.assado, A.guarda
TAM = bc.TAM or 1024; MASC = ('ouro', 'marfim', 'porf', 'serp', 'bronze', 'escuro', 'purp')
# what each number is made of: 1 white marble, 2 veined marble, 3 dark wood along x, 4 along y, 8 along z, 5 gold, 6 bone, 7 cloth, 9 iron, 10 bronze, 11 yellow marble, 12 wax and paper, 13 fresco
LOURO = lambda: des_('louro', lambda: rb.louros(512, 512))
FOLHA = lambda: des_('agua', lambda: f.folhas_agua(384, 384, .7))
passo = f.passo


# ------------------------------ heads: the lion's, the two of the strongbox ------------------------------
def cara_de_leao(h=.0032, ouro_=False):
    """The hall's own lion, full face in the round, its mane in two coats: .37 across, +Z its nose; the back open and flat at z −.06. → high."""
    cb, _ = rb._cabeca(h); J = f.barro([E((0, .000, -.050), (.142, .150, .105), 0), E((0, -.100, -.030), (.115, .105, .085), .04)], .009, it=1)
    ro = lambda V: np.hypot(V[:, 0] / .118, (V[:, 1] + .010) / .124); rumo = lambda V: f.nrm(np.stack([V[:, 0], V[:, 1] + .03, 0 * V[:, 0]], 1)) + v3(0, -.28, -.22) + np.stack([np.sin(V[:, 1] * 40) * .25, 0 * V[:, 0], 0 * V[:, 0]], 1)
    ls = f.juba(J, lambda V: (ro(V) > .95) & (V[:, 2] > -.13), rumo, .040, .118, .058, .032, semente=4, ponta=.6, onda=.22) + f.juba(f.Malha(J.V + J.normais() * .012, J.F), lambda V: (ro(V) > .84) & (ro(V) < 1.12) & (V[:, 2] > -.06), rumo, .030, .082, .040, .024, semente=9, ponta=.55, onda=.2)
    m = f.junta(cb, J, *ls); k = m.V[m.tri()].mean(1)[:, 2] > -.085; return f.enxuga(f.Malha(m.V, m.tri()[k]))


def _colo():
    """Neck and shoulders under a mantle, for a bust seen from the front: y 0 the chin; its foot cut to the round it stands in."""
    return [K2((0, .050, -.022), (0, -.075, -.030), .043, .050, 0), E((0, -.112, -.045), (.150, .050, .062), .045), E((0, -.185, -.050), (.170, .075, .072), .03), f.corta(f.Ellipsoid(v3(0, .067, 0), (.226, .226, .60)), .008)]


def _afina(m):
    """The carver's thinner jaw: the calm head of forma.cabeca drawn in from the cheekbones down."""
    y = m.V[:, 1]; k = passo(.105, .020, y) * passo(-.055, -.005, y); m.V[:, 0] *= 1 - .17 * k; return m


def busto_mercurio(h=.0016):
    """A youth with the winged cap of the merchants' god, a mantle pinned at his shoulder."""
    P = f.cabeca(True, .55); ros = _afina(f.barro(P + _colo(), h, it=2)); V = ros.V; k = passo(-.085, -.110, V[:, 1]); ros = ros.desloca(k * .0085 * f.dobras(np.arctan2(V[:, 0] - .30, -(V[:, 1] - .12)) * 1.0, 78, .7))
    def cachos(P_): x, y, z = P_.T; q = np.linalg.norm((P_ - [0, .140, -.014]) / [.090, .100, .108], axis=1); zl = np.interp(y, [.06, .12, .17, .20], [-.055, .000, .052, .070]); return np.maximum((q - 1) * .098 - .007 * np.sin(x * 118 + y * 40) * np.sin(y * 105 + z * 60), (z - zl) * .6) * .8
    cab = f.barro([u(f.Custom(cachos, ((-.11, .02, -.13), (.11, .25, .10))))], h, it=1)
    ch = f.barro([E((0, .198, -.012), (.096, .062, .104), 0), u(f.Movido(E((0, 0, 0), (.134, .0095, .128)), mat(rot_x(-.10), (0, .186, -.008))), .010), E((0, .262, -.012), (.010, .010, .010), .008)], h, it=1).marca(ouro=0)
    aa, _ = gr.asa_plana(.120, 5, 4, esp=.012, quinas=30, miolo=5, larga=1.0, enrola=.10, px=.0006); asas = [aa.copia().move(M @ mat(rot_y(-.55) @ rot_z(-.20), (.085, .196, .035))).marca(ouro=1) for M in (np.eye(4), ESP)]
    fib = f.barro([E((.115, -.098, .012), (.020, .020, .012), 0)], h, it=1).marca(ouro=1); return [ros.marca(ouro=0), cab.marca(ouro=0), ch, *asas, fib]


def busto_fortuna(h=.0016):
    """Fortune of the city: the crown of towers over her veil."""
    P = f.cabeca(False, 0); ros = _afina(f.barro(P + _colo(), h, it=2)); V = ros.V; k = passo(-.080, -.105, V[:, 1]); q = np.hypot(V[:, 0], V[:, 1] + .02); ros = ros.desloca(k * .0085 * f.dobras(q * 9.0 + .3 * np.abs(V[:, 0]), 11, .7))
    cb = gr.cabelo(h, faixa=False, coque=False); a = np.linspace(-1.75, 1.75, 200); ys = np.linspace(-.13, .215, 120)
    def veu(det):
        A_, Y = np.meshgrid(a, ys, indexing='ij'); w = np.clip((Y + .13) / .345, 0, 1); rx = np.interp(Y, [-.13, -.03, .08, .17, .215], [.150, .128, .108, .098, .070]); rz = rx * .95; fr = f.dobras(A_ * 1.3 + .35 * w, 15, .6) * np.interp(Y, [-.13, .10, .20], [.014, .006, .002]); aa = PI + A_ * np.interp(Y, [-.13, .10, .215], [1.12, 1.02, 1.0]); return f.grade(np.stack([np.sin(aa) * (rx + fr), Y, np.cos(aa) * (rz + fr) - .020], -1))
    v_ = veu(1); v_ = f.junta(v_, f.Malha(v_.V + v_.normais() * .006, v_.F), f.Malha(v_.V - v_.normais() * .004, v_.tri()[:, ::-1]))
    def rel(U, V_, an, y): dn = ((an / TAU * 9) % 1 < .56) | (y < .052); ti = np.minimum(np.abs((y / .013) % 1 - .5), .5) > .43; ti2 = np.abs(((an / TAU * 36 + .5 * (np.floor(y / .013) % 2)) % 1) - .5) > .44; po = (np.abs((an / TAU * 9 - .28) % 1 - .5) > .47) & (y < .038) & (y > .014); return np.where(dn, 0, -.016) - .0020 * ((ti | ti2) & (y < .075)) - .005 * po, dict(ouro=1 + 0 * y)
    D, C = f.perfil(('p', .074, 0), ('p', .082, .004), ('p', .078, .010), ('p', .084, .052), ('p', .088, .054), ('p', .088, .078), ('p', .070, .078), ('p', .064, .050), h=.0012); co = f.torno(D, 720, rel).move(mat(rot_x(-.10), (0, .178, -.012), (1.0)))
    return [ros.marca(ouro=0), *[m.marca(ouro=0) for m in cb], v_.marca(ouro=0), co]


# ------------------------------ the strongbox ------------------------------
def ferrada(b):
    """The strongbox: 1.0 × .6 × .7, bolted to its step of stone — iron plates in a frame of bronze, rows of studs, Fortune and Mercury in their
    rounds, the lion between them, and over him the hasp in four parts coming down from the lid."""
    ys, y0, y1 = .070, .108, .592; W, D_ = .900, .450; zc = -.022; zf = zc + D_ / 2; h = y1 - y0
    a_, l_ = volta(1.0, .60, (('p', 0, 0), ('p', 0, .040), ('r', -.010, .058, .3), ('p', -.014, .060), ('p', -.014, ys)), h=.002 * FINO, passo_=.006); b.poe('soco', a_, l_, id=1, gaiola=.006, peso=.55); b.poe('soco-topo', f.placa(.972, .572, 160, 90).r(rot_x(-q90)), f.placa(.972, .572, 2, 2).r(rot_x(-q90)), id=1, peso=.35)
    BO = .052  # (the bronze frame's breadth)
    def face(w, tipo):
        D = Des(w, h, 900); D.cor(D.ret(0, 0, w, h), None); n = max(2, round((w - 2 * BO) / .205)); xs = np.linspace(BO, w - BO, n + 1)
        for x in xs[1:-1]: q = D.ret(x - .011, 0, x + .011, h); D.poe(q, .0028, None, .002, 'chanfro')
        q = np.clip(D.ret(-.1, -.1, w + .1, h + .1) - D.ret(BO, BO, w - BO, h - BO), 0, 1); D.F.z = np.where(q > .5, 0, D.F.z); D.poe(q, .0065, 'bronze', .003, 'chanfro')
        # laurel runs along the frame, from the foot's middle up to the lid's
        for x, y, L, rot in ((BO, .010, w - 2 * BO, 0), (BO, h - .042, w - 2 * BO, 0)): k_ = max(1, round(L / .032)); [D.img(LOURO(), x + i * L / k_, y, L / k_, .032, .0070, 'bronze', vira=x + (i + .5) * L / k_ > w / 2) for i in range(k_)]
        for x in (.010, w - .042): k_ = round((h - 2 * BO) / .032); I = np.rot90(LOURO(), 1); [D.img(I, x, BO + i * (h - 2 * BO) / k_, .032, (h - 2 * BO) / k_, .0070, 'bronze') for i in range(k_)]
        for x in (BO / 2, w - BO / 2):
            for y in (BO / 2, h - BO / 2): bc.roseta(D, x, y, .021, 8, 'ouro', 'ouro', alto=.0050)
        D.filete(BO - .0045, BO - .0045, w - BO + .0045, h - BO + .0045, .0045, .0020)
        if tipo == 'tras': D.discos([(x, y) for x in np.linspace(BO + .045, w - BO - .045, 11) for y in np.linspace(BO + .05, h - BO - .05, 5)], .0100, .0070, 'bronze')
        return D
    b.prancha('corpo', W, h, D_, {'Z': face(W, 'frente'), 'z': face(W, 'tras'), 'X': face(D_, 'lado'), 'x': face(D_, 'lado')}, r=.003, id=9, faces='xXzZ', passo=.0016, peso=.95, gaiola=.012)
    b.chapa('fundo', W, D_, None, id=9, peso=.05)
    # its feet: bronze plates spread on the stone, a bolt through each
    P = [u(f.RBox(v3(0, .005, 0), (.052, .005, .052), .003), 0), u(f.RoundCone(v3(0, .010, 0), v3(0, .034, 0), .036, .030), .012), u(f.RBox(v3(0, .036, 0), (.040, .006, .040), .002), .004)]; pe = f.barro(P, .0018, it=1).marca(bronze=1); b.poe('pe', pe, f.leve_de(pe, 60, .004), id=10, gaiola=.006, peso=.5)
    # the stud, one drawing for them all: a round cone on its washer
    Pr, C = f.perfil(('p', .0140, 0), ('r', .0130, .0028, .3), ('p', .0112, .0034), ('r', .0002, .0165, .30), h=.0006); pg = f.torno(Pr, 90).r(rot_x(q90)).marca(bronze=1); pl = f.torno_leve(np.array([[.0139, 0], [.0112, .0038], [.0002, .0170]]), 9).r(rot_x(q90)); b.poe('prego', pg, pl, id=10, gaiola=.003, peso=1.4)
    # the lid: a flat slab with a raised field, the four-part hasp
    LW, LD, Hl = .960, .530, .062
    def rb_(x, L, y, r): k = (y > .012) & (y < .046); H = le_img(LOURO(), np.abs(x) + .017, np.clip((y - .012) / .034, 0, 1) * 1.0, .034 * 1.0, 1.0) * k; fi = f.domo(.0022 - np.abs(np.abs(y - .029) - .0205), .0022); return H * .0060 + fi * .0012, dict(ouro=passo(.1, .4, fi), bronze=1 + 0 * y)
    a_, l_ = volta(LW, LD, (('p', -.014, 0), ('p', -.014, .006), ('p', -.004, .008), ('p', .0, .012), ('p', .0, .048), ('p', -.004, .056), ('p', -.012, Hl)), h=.0012 * FINO, passo_=.0014 * FINO, rel=rb_); b.poe('t-beira', a_, l_, id=10, gaiola=.007, peso=1.0)
    D = Des(LW - .024, LD - .024, 800); w, d = D.w, D.h; B2 = .050; q = np.clip(D.ret(-.1, -.1, w + .1, d + .1) - D.ret(B2, B2, w - B2, d - B2), 0, 1); D.cor(q, 'bronze'); fd = D.ret(B2, B2, w - B2, d - B2); D.F.z -= .004 * D.F.secao(fd, 'chanfro', .004); D.filete(B2 - .005, B2 - .005, w - B2 + .005, d - B2 + .005, .005, .0024)
    q = np.clip(D.ret(B2 + .055, B2 + .055, w - B2 - .055, d - B2 - .055) - D.ret(B2 + .085, B2 + .085, w - B2 - .085, d - B2 - .085), 0, 1); D.poe(q, .0036, 'bronze', .003, 'chanfro')
    for x in (w * .5,): D.poe(D.m(lambda c, p: c.drawCircle(x, d / 2, .070, traco(.010))), .0040, 'ouro', .005); bc.roseta(D, x, d / 2, .056, 12, 'bronze', 'ouro', alto=.0055)
    for s_ in S2: D.poe(D.m(lambda c, p: mo.louro(c, p, [(w / 2 + s_ * (.085 + .235 * q_), d / 2 + .018 * math.sin(q_ * 5)) for q_ in np.linspace(0, 1, 30)], .062)), .0055, 'bronze', .006, 'folha')
    b.poe('t-topo', f.placa(w, d, int(w / .0016 / FINO), int(d / .0016 / FINO), D.le).r(rot_x(-q90)), f.placa(w, d, 2, 2).r(rot_x(-q90)), id=9, gaiola=.010, peso=1.0)
    b.chapa('t-avesso', LW - .02, LD - .02, None, id=9, peso=.05)
    # the hasp: a strap upon the lid, its hinge at the edge, a second strap, the lock's plate with its two bolts — and the lion below
    D = Des(.090, .130, 1600); D.cor(D.ret(0, 0, 1, 1), 'bronze'); D.filete(.004, .004, .086, .126, .005, .0022); D.img(PALM(7), .018, .040, .054, .066, .0030, 'ouro'); D.discos([(.045, .024)], .0085, .0060, 'ouro'); b.prancha('f-tira', .090, .130, .010, {'Z': D}, r=.002, id=10, faces='xXYZ', passo=.0011, peso=1.1)
    P, C = f.perfil(('p', .0002, 0), ('p', .0125, 0), ('p', .0125, .030), ('p', .0108, .0305), ('p', .0108, .0330), ('p', .0125, .0335), ('p', .0125, .0635), ('p', .0108, .0640), ('p', .0108, .0665), ('p', .0125, .0670), ('p', .0125, .0970), ('p', .0002, .0970), h=.001); b.poe('f-gonzo', f.torno(P, 110).t(0, -.0485, 0).r(rot_z(q90)).marca(bronze=1), f.torno_leve(np.array([[.0002, 0], [.0125, 0], [.0125, .097], [.0002, .097]]), 10).t(0, -.0485, 0).r(rot_z(q90)), id=10, gaiola=.004, peso=1)
    D = Des(.170, .100, 1700); D.cor(D.ret(0, 0, 1, 1), 'bronze'); D.filete(.004, .004, .166, .096, .005, .0024); D.poe(D.ret(.018, .020, .152, .080), -.0022, None, .002, 'chanfro')
    for x in (.036, .134): D.discos([(x, .050)], .015, .0075, 'ouro', .012); D.poe(D.ret(x - .0022, .040, x + .0022, .060), -.0040, 'escuro', .0015, 'chanfro')
    D.poe(D.ret(.072, .010, .098, .090), .0060, 'bronze', .004); k_ = np.clip(D.m(lambda c, p: mo.disco(c, p, .085, .058, .0062)) + D.ret(.0825, .030, .0875, .058), 0, 1); D.F.z -= k_ * .006; D.cor(k_, 'escuro'); D.discos([(x, y) for x in (.012, .158) for y in (.012, .088)], .0045, .0035, 'ouro'); b.prancha('f-chapa', .170, .100, .016, {'Z': D}, r=.002, id=10, faces='xXyYZ', passo=.0010, peso=1.5)
    # the rounds: a rim of eggs, the ground dark, the bust; the lion on a rim of his own, the ring in his mouth
    R = .112; D = Des(2 * R, 2 * R, 1500); D.cor(D.ret(0, 0, 1, 1), 'bronze'); an = lambda r, w_, al, mt: D.poe(D.m(lambda c, p: c.drawCircle(R, R, r, traco(w_))), al, mt, w_ / 2); an(R - .008, .015, .0090, 'bronze'); an(R - .020, .004, .0025, 'ouro'); D.discos([(R + (R - .008) * math.sin(i * TAU / 36), R + (R - .008) * math.cos(i * TAU / 36)) for i in range(36)], .0052, .0050, 'ouro'); D.poe(D.m(lambda c, p: mo.disco(c, p, R, R, R - .022)), 0, None); disco(b, 'medalha', R, D, .006, 30, 2, id=10, peso=1.0, gaiola=.012)
    esc = .425
    for n_, fn in (('fortuna', busto_fortuna), ('mercurio', busto_mercurio)):
        m = f.junta(*[f.Malha(q.V, q.tri(), {'ouro': q.A.get('ouro', np.zeros(len(q.V)))}) for q in fn(.0017 * min(FINO, 1.8))]); m = m.move(mat(np.diag([esc, esc, esc * .62]), (0, -.028, .024))); k = np.hypot(m.V[:, 0], m.V[:, 1]) < R - .012; F_ = m.tri(); m = f.enxuga(f.Malha(m.V, F_[k[F_].all(1)], m.A)); b.poe(n_, m, f.leve_de(m, 560, .0026, peso=lambda V: np.where((V[:, 1] > -.03) & (np.abs(V[:, 0]) < .042) & (V[:, 2] > .03), .45, 1)), id=10, gaiola=.007, peso=1.9)
    le = cara_de_leao(.0030); esL = .545; le = le.move(mat(np.diag([esL, esL, esL * .60]), (0, .008, .030))); b.poe('leao', le, f.leve_de(le, 760, .0030, peso=lambda V: np.where(np.hypot(V[:, 0], V[:, 1]) < .065, .45, 1)), id=10, gaiola=.010, peso=2.0)
    ci = lambda n_, R_: np.stack([R_ * np.sin(np.arange(n_) * TAU / n_), R_ * np.cos(np.arange(n_) * TAU / n_), 0 * np.arange(n_)], 1); b.poe('argola', f.varre(f.redonda(18, .0070), ci(140, .046), fecha=True).marca(bronze=1), f.varre(f.redonda(6, .0073), ci(20, .046), fecha=True), id=10, gaiola=.004, peso=.9)
    D = Des(.07, .07, 1500); D.cor(D.ret(0, 0, 1, 1), 'bronze'); bc.roseta(D, .035, .035, .032, 8, 'ouro', 'ouro', alto=.004); disco(b, 'roseta', .034, D, .008, 16, 1, id=10, peso=.9)
    yt = y1 + Hl; yL = .338; ym = .345; xm = .285; zl = zc + LD / 2 + 0; G = lambda x, y, z=zf + .001: T(x, y, z)
    fr = [(x, y) for i, y in enumerate(np.linspace(y0 + .076, y1 - .076, 8)) for x in np.arange(-9, 10) * .0405 + (.02025 if i % 2 else 0) if abs(x) < .372]; fr = [(x, y) for x, y in fr if math.hypot(abs(x) - xm, y - ym) > R + .016 and math.hypot(x, y - yL) > .118 and not (abs(x) < .10 and y > .4)]
    la = [(z, y) for z in (-.150, -.075, 0, .075, .150) for y in (y0 + .080, y1 - .080)] + [(z, (y0 + y1) / 2) for z in (-.150, .150)]
    to = [(x, z) for x in np.linspace(-.40, .40, 13) for z in (-(LD / 2 - .078), LD / 2 - .078)] + [(s_ * .40, z) for s_ in S2 for z in np.linspace(-(LD / 2 - .078), LD / 2 - .078, 6)[1:-1]]
    to = [(x, z) for x, z in to if not (abs(x) < .06 and z > .1)]
    b.monta('arca-ferro', ('soco', T(0, 0, 0)), ('soco-topo', T(0, ys, 0)), ('corpo', T(0, (y0 + y1) / 2, zc)), ('fundo', T(0, y0, zc, 0, q90)), ('pe', *[T(sx * .405, ys, zc + sz * .180) for sx in S2 for sz in S2]), ('t-beira', T(0, y1, zc)), ('t-topo', T(0, yt, zc)), ('t-avesso', T(0, y1 + .001, zc, 0, q90)),
            ('prego', *[G(x, y) for x, y in fr], *[T(s_ * (W / 2 + .001), y, zc + z, s_ * q90) for s_ in S2 for z, y in la], *[T(x, yt - .003, zc + z, 0, -q90) for x, z in to], *[T(sx * .452, ys + .0, sz * .268 - .0, 0, -q90) for sx in S2 for sz in S2]),
            ('medalha', G(xm, ym), G(-xm, ym)), ('fortuna', G(-xm, ym)), ('mercurio', G(xm, ym)), ('leao', G(0, yL)), ('argola', T(0, yL - .078, zf + .060, 0, -.16)),
            ('f-tira', T(0, yt + .004, zc + LD / 2 - .066, 0, -q90) @ T(0, 0, 0, 0, 0, PI), T(0, y1 + .002, zc + LD / 2 + .008) @ T(0, 0, 0) @ DG(1, .86, 1)), ('f-gonzo', T(0, yt + .002, zc + LD / 2 + .008)), ('f-chapa', T(0, y1 - .076, zf + .008)),
            ('roseta', *[T(s_ * (W / 2 + .001), .400, zc, s_ * q90) for s_ in S2]), ('argola', *[T(s_ * (W / 2 + .016), .355, zc, s_ * q90, -.14) for s_ in S2]), anc=dict(apoio1=(0, round(yt, 3), round(zc - .05, 3), .60, .26)))
    b.perto['arca-ferro'] = [((0, .40, .22), .95, 8, 8), ((-xm, ym, .22), .42, -14, 4), ((0, yL, .22), .42, 22, 4), ((xm, ym, .22), .42, 14, 4), ((.2, .62, .1), .9, 40, 42), ((.45, .35, 0), 1.0, 70, 12)]


# ------------------------------ the treasury ------------------------------
def pingo(lados, *P): return f.torno_leve(np.array(P), lados)


def palma_(b, n, W_, H_, dentes=9, esp=.008, quinas=44, id=10, **k):
    """An upright palmette cut in bronze, W_ × H_, its foot at y 0, facing +Z: the acroterion of every roof of this hand."""
    PB = le_img(PALM(dentes), *np.meshgrid(np.linspace(0, 1, 280), np.linspace(1, 0, 280)), 1.0, 1.0, False) * .10 * H_; al, lv = f.recorte(PB, f.distancia(gr.cheia(PB, 12), W_), W_, H_, esp, quinas=quinas, miolo=6, passo_=.0010 * FINO); return b.poe(n, al.marca(ouro=1, bronze=0), f.fecha_normais(lv, 60), id=id, gaiola=.006, **k)


def alca(b, n, w, h, r=.0060, id=10, lados=6, gomos=16, **k):
    """A drop handle: a bow of bronze hung by its two eyes (y 0), w across and h deep, swelling in the middle."""
    a = lambda m: np.linspace(0, PI, m); C = lambda m: np.stack([-w / 2 * np.cos(a(m)) * (1 + .10 * np.sin(a(m)) ** 2), -h * np.sin(a(m)) ** .8, 0 * a(m)], 1); e = lambda m: np.stack([1 + .55 * np.exp(-((a(m) - q90) / .22) ** 2)] * 2, 1)
    al = f.varre(f.redonda(18, r), C(150), escala=e(150)); s = np.repeat(a(150), 18); s = np.concatenate([s, np.zeros(len(al.V) - len(s))]); al = al.marca(bronze=1, ouro=((np.abs(np.abs(s - q90) - .42) < .05)).astype(float)); return b.poe(n, al, f.varre(f.redonda(lados, r * 1.06), C(gomos), escala=e(gomos)), id=id, gaiola=.004, **k)


def cofrinho(b):
    """The lesser coffer: .7 × .6 × .7 — walnut in the shape of a small tomb-house: panels of porphyry red with swags of bone, a gabled lid scaled
    like leaves, a bronze palmette at each corner."""
    W, D_, y0, y1 = .600, .480, .108, .430; FE = des_('festao', rb.festao)
    pf, C = f.perfil(('p', .020, 0), ('p', .026, .004), ('r', .020, .018, .3), ('p', .016, .020), ('c', .022, .050, .2), ('p', .034, .053), ('p', .034, .070), h=.0012 * FINO); b.poe('pe', f.torno(pf, 140, lambda U, V, an, y: (-.0016 * (np.abs(np.sin(an * 6)) < .28) * (y > .021) * (y < .050), dict(bronze=1 + 0 * y))), f.torno_leve(C, 12), id=10, gaiola=.004, peso=.7)
    a_, l_ = volta(.652, .532, (('p', 0, 0), ('p', 0, .014), ('r', -.010, .030, .3), ('p', -.014, .031), ('p', -.024, .038)), h=.0014 * FINO, passo_=.003, rel=lambda x, L, y, r: (.0014 * f.domo(.0018 - np.abs(y - .007), .0018), dict(marfim=(np.abs(y - .007) < .0018).astype(float)))); b.poe('base', a_, l_, id=3, gaiola=.005, peso=.7)
    def face(w, n):
        D = Des(w, y1 - y0, 1000); h = D.h; st = .044; D.F.z += 0
        pw = (w - st * (n + 1)) / n
        for i in range(n):
            x0 = st + i * (pw + st); q = D.ret(x0, st, x0 + pw, h - st); D.F.z -= .0065 * D.F.secao(q, 'chanfro', .008); D.cor(D.ret(x0 + .010, st + .010, x0 + pw - .010, h - st - .010), 'porf'); D.filete(x0 + .010, st + .010, x0 + pw - .010, h - st - .010, .0040, .0016, 'marfim')
            gw = pw - .050; gh = gw / 2.26; m = max(1, round(gw / .20)); gw_ = gw / m; gh = gw_ / 2.26
            for j in range(m): D.img(FE[0], x0 + .025 + j * gw_, st + .070, gw_, gh, .0065, 'marfim')
            bc.roseta(D, x0 + pw / 2, st + .066 + gh + .030, .020, 10, 'marfim', 'ouro', alto=.0028); D.poe(D.m(lambda c, p: mo.louro(c, p, [(x0 + pw / 2 + (q_ - .5) * pw * .55, st + .040) for q_ in np.linspace(0, 1, 20)], .026)), .0018, 'marfim', .003, 'folha')
        D.filete(.012, .012, w - .012, h - .012, .0022, .0005, 'marfim'); return D
    F2 = face(W, 2); L1 = face(D_, 1); b.prancha('corpo', W, y1 - y0, D_, {'Z': F2, 'z': F2, 'X': L1, 'x': L1}, r=.003, id=3, faces='xXzZ', passo=.0015, peso=1.0, gaiola=.009); b.chapa('fundo', W, D_, None, id=3, peso=.05)
    n = lambda L: max(1, round(L / .026))
    def rc(x, L, y, r): k = (y > .008) & (y < .030); H = le_img(OVO(), (x / L + .5) * n(L) * .8, np.clip((y - .008) / .022, 0, 1), .8, 1.0) * k; fi = f.domo(.0020 - np.abs(y - .041), .0020); return H * .0045 + fi * .0010, dict(marfim=passo(.08, .25, H), ouro=passo(.1, .4, fi))
    a_, l_ = volta(.640, .520, (('p', -.018, 0), ('p', -.018, .007), ('r', -.004, .031, .2), ('p', 0, .033), ('p', 0, .050), ('p', -.02, .052)), h=.0011 * FINO, passo_=.0013 * FINO, rel=rc); b.poe('c-cornija', a_, l_, id=3, gaiola=.006, peso=.95)
    # the lid: two slopes of lapped leaves, a gable at each end
    LW, LD, Hg = .664, .544, .162; incl = math.atan2(Hg, LD / 2); Ls = math.hypot(Hg, LD / 2) + .010; D = Des(LW, Ls, 900); r_ = .034
    esc = D.m(lambda c, p: mo.escamas(c, p, .020, .020, LW - .020, Ls - .016, r_)); Y, X = np.mgrid[0:D.F.ny, 0:D.F.nx]; X = (X + .5) / D.F.px; Y = D.h - (Y + .5) / D.F.py
    fi = np.floor((Y - .020) / (r_ * .95)); ux = ((X - .020) / (r_ * 1.9) + .5 * (fi % 2)) % 1 - .5; uy = ((Y - .020) / (r_ * .95)) % 1; o = 1 - np.hypot(ux * 2, (1 - uy)) ; dentro = (X > .022) & (X < LW - .022) & (Y > .022) & (Y < Ls - .014)
    H = np.where(np.hypot(ux * 2, uy) < 1.0, .35 + .65 * (1 - uy), .30 * (1 - uy)); bo = np.exp(-((np.hypot(ux * 2, uy) - .93) / .07) ** 2); D.F.z += (dentro * (H * .0060 + np.exp(-(ux / .035) ** 2) * (uy < .85) * .0014)).astype(np.float32) + (.0070 * ~dentro).astype(np.float32); D.cor(((np.abs(np.where(X > LW / 2, LW - X, X) - .011) < .0032) | (np.abs(Y - .011) < .0032)).astype(np.float32), 'marfim')
    b.poe('agua', f.placa(LW, Ls, int(LW / .0015 / FINO), int(Ls / .0015 / FINO), D.le), f.placa(LW, Ls, 2, 2), id=3, gaiola=.010, peso=.95)
    D = Des(LD, Hg, 1100); D.cor(D.ret(0, 0, 1, 1), None); D.F.z += 0
    tri_ = lambda e: D.m(lambda c, p: c.drawPath(mo.via([(LD / 2 - (LD / 2 - e * 2.3), e), (LD / 2 + (LD / 2 - e * 2.3), e), (LD / 2, Hg - e * 1.25)], True), p)); q = tri_(.024); D.F.z -= .005 * D.F.secao(q, 'chanfro', .006); D.cor(q, 'porf'); q = np.clip(tri_(.020) - tri_(.0245), 0, 1); D.poe(q, .0014, 'marfim', .002); bc.roseta(D, LD / 2, .062, .034, 12, 'marfim', 'ouro', alto=.004)
    for s_ in S2: D.poe(D.m(lambda c, p: mo.louro(c, p, [(LD / 2 + s_ * (.045 + .115 * q_), .050 - .010 * q_) for q_ in np.linspace(0, 1, 16)], .026)) * tri_(.026), .0022, 'marfim', .003, 'folha')
    def frontao(det):
        nx, ny = (int(LD / .0015 / FINO), int(Hg / .0015 / FINO)) if det else (3, 2); X_, S_ = np.meshgrid(np.linspace(0, LD, nx), np.linspace(0, 1, ny), indexing='ij'); Y_ = S_ * Hg * (1 - np.abs(X_ / (LD / 2) - 1)); d, M = D.le(X_ - LD / 2, Y_ - Hg / 2) if det else (0 * X_, {}); return f.grade(np.stack([X_ - LD / 2, Y_, d], -1), uv=np.stack([X_, Y_], -1), A={k: v.ravel() for k, v in M.items()})
    b.poe('empena', frontao(True), frontao(False), id=3, gaiola=.008, peso=.8)
    b.prancha('beira', LW, .012, .010, None, r=.002, id=3, faces='yZ', passo=.004, peso=.2)
    cu = f.varre(f.redonda(20, .0125), np.stack([np.linspace(-.5, .5, 300) * (LW + .012), 0 * np.arange(300), 0 * np.arange(300)], 1), relevo=lambda U, V: .0016 * np.abs(np.sin(U / .026 * PI))).marca(bronze=1); b.poe('cumeeira', cu, f.varre(f.redonda(7, .0132), np.array([(-.338, 0, 0), (0, 0, 0), (.338, 0, 0)])), id=10, gaiola=.005, peso=.7)
    palma_(b, 'acroterio', .072, .078, 7, .010, 26, peso=1.1)
    D = Des(.110, .110, 1700); D.cor(D.ret(0, 0, 1, 1), 'bronze'); D.filete(.003, .003, .107, .107, .004, .0022); D.discos([(x, y) for x in (.015, .095) for y in (.015, .095)], .0060, .0045, 'ouro'); D.poe(D.m(lambda c, p: c.drawCircle(.055, .055, .034, traco(.006))), .0040, 'ouro', .003); k_ = np.clip(D.m(lambda c, p: mo.disco(c, p, .055, .062, .0075)) + D.ret(.0515, .036, .0585, .062), 0, 1); D.F.z -= .005 * k_; D.cor(k_, 'escuro'); b.prancha('fecho', .110, .110, .010, {'Z': D}, r=.002, id=10, faces='xXyYZ', passo=.0010, peso=1.2)
    D = Des(.046, .100, 1600); D.cor(D.ret(0, 0, 1, 1), 'bronze'); D.filete(.003, .003, .043, .097, .004, .0020, 'ouro'); D.discos([(.023, .050)], .010, .006, 'ouro'); b.prancha('lingua', .046, .100, .009, {'Z': D}, r=.002, id=10, faces='xXyYZ', passo=.0011, peso=.9)
    alca(b, 'alca', .110, .062, .0058, peso=.9); D = Des(.05, .05, 1500); D.cor(D.ret(0, 0, 1, 1), 'bronze'); bc.roseta(D, .025, .025, .022, 8, 'ouro', 'ouro', alto=.003); disco(b, 'boss', .023, D, .010, 14, 1, id=10, peso=.8)
    yl = y1 + .050; ycl = yl + Hg / 2 + .004; ag = T(0, ycl, LD / 4 + .001, 0, -(q90 - incl)); am = (T(0, 0, 0), T(0, 0, 0, PI))
    b.monta('cofre', ('pe', *[T(sx * .275, 0, sz * .215) for sx in S2 for sz in S2]), ('base', T(0, .070, 0)), ('corpo', T(0, (y0 + y1) / 2, 0)), ('fundo', T(0, .075, 0, 0, q90)), ('c-cornija', T(0, y1, 0)), ('agua', *[M @ ag for M in am]), ('beira', *[M @ T(0, yl + .000, LD / 2 + .001) for M in am]), ('empena', *[T(s_ * (LW / 2 - .014), yl + .002, 0, s_ * q90) for s_ in S2]), ('cumeeira', T(0, yl + Hg + .002, 0)),
            ('acroterio', *[T(sx * (LW / 2 - .012), yl + .012, sz * (LD / 2 - .024), sx * PI / 4 if sz > 0 else PI - sx * PI / 4) for sx in S2 for sz in S2], *[T(s_ * (LW / 2 - .010), .0 + yl + Hg - .062, 0, s_ * q90) @ DG(.85, .85, 1) for s_ in ()]),
            ('fecho', T(0, .335, D_ / 2 + .004)), ('lingua', T(0, .432, .268)), ('alca', *[T(s_ * (W / 2 + .014), .330, 0, s_ * q90, -.10) for s_ in S2]), ('boss', *[T(s_ * (W / 2), .332, z, s_ * q90) for s_ in S2 for z in (-.055, .055)]), anc=dict(gancho1=(0, .335, .26)))
    b.perto['cofre'] = [((0, .36, .24), .85, 12, 10), ((.3, .5, 0), .9, 62, 14), ((0, .6, 0), .9, 25, 45)]


def _consola(b):
    """An S-scroll that bears a shelf: .070 broad, .150 high, .150 deep; its back on the wall (z 0), its top at y 0."""
    P, H = .150, .150; px = 2600 / FINO; F_ = Folha(P, H, px, 1, em_x=False)
    e1 = mo.espiral(.098, .098, .040, .004, 0, 1.6); e2 = mo.espiral(.034, .030, .026, .003, PI, 1.4)
    corpo = F_.mascara(lambda c, p: [c.drawPath(mo.via(mo.curva([(0, .150), (.148, .150), (.150, .128), (.142, .096), (.118, .062), (.084, .044), (.064, .020), (.044, .002), (.010, .002), (0, .012)], 10), True), p)]); d = F_.dist(corpo, teto=.05)
    sul = F_.mascara(lambda c, p: [mo.traca(p, .0055), c.drawPath(mo.via(e1), p), c.drawPath(mo.via(e2), p), c.drawPath(mo.via(mo.curva([(.140, .100), (.112, .066), (.080, .048), (.060, .030)], 10)), p)]); Hh = (f.domo(np.clip(d, 0, 1), .008) * .004 - sul * .0055 * (d > .004) + .0); al, lv = f.recorte(np.maximum(Hh, 0) + .0001, f.distancia(corpo > .5, P), P, H, .056, quinas=26, miolo=3, passo_=.0014 * FINO)
    R = T(0, 0, 0, -q90); mv = lambda m: m.t(P / 2, -H, 0).move(R); return b.poe('consola', mv(al), mv(lv), id=1, gaiola=.006, peso=.8)


def tesouro(b):
    """The treasure's shelves: 1.6 × .5 × 1.9 — a niche of marble backed with porphyry, three shelves on scrolls, and the iron grille folded back at each side like a screen."""
    y0, y1, zb = .100, 1.640, -.225; n = lambda L: max(1, round(L / .046))
    a_, l_ = volta(1.60, .420, (('p', 0, 0), ('p', 0, .046), ('r', -.012, .066, .3), ('p', -.014, .068), ('c', -.030, .092, .2), ('p', -.032, y0)), faces=(0, 1, 3), retas=((1, 1), (3, 0)), h=.002 * FINO, passo_=.006, rel=None); b.poe('soco', a_, l_, id=1, gaiola=.005, peso=.6)
    def rc(x, L, y, r):
        k = (y > .046) & (y < .080); H = le_img(OVO(), (x / L + .5) * n(L) * .8, np.clip((y - .046) / .034, 0, 1), .8, 1.0) * k; k2 = (y > .012) & (y < .038); de = k2 * (np.abs((x / .046) % 1 - .5) < .30); return H * .0060 + de * .012, dict(ouro=passo(.88, .97, H) * 0, porf=(k2 & ~de).astype(float))
    a_, l_ = volta(1.548, .392, (('p', 0, 0), ('p', 0, .010), ('p', .0, .044), ('r', .018, .082, .22), ('p', .024, .084), ('p', .026, .112), ('p', .020, .120)), faces=(0, 1, 3), retas=((1, 1), (3, 0)), h=.0013 * FINO, passo_=.0016 * FINO, rel=rc); b.poe('t-cornija', a_, l_, id=1, gaiola=.014, peso=.85)
    b.prancha('teto', 1.590, .010, .420, None, r=.002, id=1, faces='Y', passo=.006, peso=.25)
    h = y1 - y0; D = Des(.74, h, 700); D.cor(D.ret(0, 0, 1, h), 'porf'); q = np.clip(D.ret(-1, -.1, 1, h + .1) - D.ret(-1, .05, .655, h - .05), 0, 1); D.cor(q, None); D.filete(-1, .05, .655, h - .05, .006, .002, 'ouro')
    for ya, yb in ((.085, .440), (.560, .935), (1.055, h - .085)): D.filete(-1, ya, .615, yb, .0035, .0012, 'ouro'); bc.roseta(D, .310, (ya + yb) / 2 - .02, .055, 12, 'ouro', None, alto=.0022); D.poe(D.m(lambda c, p: c.drawCircle(.310, (ya + yb) / 2 - .02, .072, traco(.0035))), .0012, 'ouro', .002)
    b.chapa('costas', .74, h, D, id=1, peso=.42, passo=.0024); b.chapa('tras', 1.54, h, None, id=1, peso=.08)
    # the piers: fluted, a small leaf capital; panelled on the outer side
    D = Des(.090, h, 1000); [D.poe(D.ret(.0135 + i * .0135, .070, .0215 + i * .0135, h - .115), -.0042, None, .004) for i in range(5)]; [D.poe(D.ret(0, y, .09, y + g_), .0035, None, .004) for y, g_ in ((.012, .018), (.040, .012), (h - .098, .010))]; D.img(np.concatenate([FOLHA()] * 1, 1), .0, h - .084, .045, .060, .0070, None); D.img(FOLHA(), .045, h - .084, .045, .060, .0070, None); D.poe(D.ret(0, h - .098, .09, h - .088), .0, 'ouro'); D.poe(D.ret(0, h - .020, .09, h), .0040, None, .004)
    E_ = Des(.330, h, 600); E_.F.z -= .006 * E_.F.secao(E_.ret(.050, .07, .280, h - .07), 'chanfro', .010); E_.cor(E_.ret(.075, .095, .255, h - .095), 'porf'); E_.filete(.075, .095, .255, h - .095, .005, .0016)
    b.prancha('pilar', .090, h, .330, {'Z': D, 'X': E_}, r=.003, id=1, faces='xXZ', passo=.0020, peso=.62)
    k_ = lambda x: (x / .040 % 1) * .040
    def pr(face, a, b_): z = 0 * a; return (z, {}) if face != 'Z' else (.0035 * f.domo(.009 - np.abs(b_ - .006), .009) - .003 * (np.abs(b_ + .010) < .0025), dict(ouro=0 * a))
    al = f.junta([q for q, fc in zip(bc.faces_altas(1.38, .040, .300, .003, .0024 * FINO, pr), 'xXyYzZ') if fc in 'yYZ']); b.poe('prateleira', al, f.caixa(1.38, .040, .300, 0, faces='yYZ'), id=2, gaiola=.006, peso=.75)
    _consola(b); palma_(b, 'antefixa', .090, .078, 9, .010, 24, peso=1.0)
    # one leaf of the grille: a flat iron frame, crossed bars, a bronze nail in each crossing and ring in the middle
    Lw, Lh, m = .176, 1.500, .015; al, lv = [], []; v_ = [0.0]
    def barra(M, L, l, e, ch=.6):
        a = np.arange(16) * TAU / 16; sec = np.stack([np.sign(np.cos(a)) * np.abs(np.cos(a)) ** ch * l / 2, np.sign(np.sin(a)) * np.abs(np.sin(a)) ** ch * e / 2], 1); k = max(3, int(L / .008)); q = f.varre(sec, np.stack([np.linspace(-L / 2, L / 2, k), 0 * np.arange(k), 0 * np.arange(k)], 1), up=(0, 1, 0)); al.append(q.move(M)); q = f.caixa(L, l, e, 0, faces='yYzZ'); q.uv = q.uv + [0, v_[0]]; v_[0] += l + .012 + e * 2; lv.append(q.move(M))
    w_, h_ = Lw - m, Lh - m; nn = 9; py = h_ / nn; an = math.atan2(py, w_); LL = math.hypot(py, w_)
    for i in range(nn): [barra(T(0, -h_ / 2 + (i + .5) * py, .003 * s_, 0, 0, s_ * an), LL, .0085, .0060) for s_ in S2]
    for s_ in S2: barra(T(s_ * w_ / 2, 0, 0, 0, 0, q90), Lh, m, .014, .35); barra(T(0, s_ * h_ / 2, 0), w_ - m, m, .014, .35)
    al = [q.marca(bronze=0) for q in al]; V, C = f.perfil(('p', .0130, 0), ('r', .0100, .0055, .3), ('r', .0003, .0095, .4), h=.0008); bt = f.torno(V, 40).marca(bronze=1); bl = f.torno_leve(np.array([[.0128, 0], [.0085, .0068], [.0003, .0096]]), 8)
    for i in range(nn):
        for s_ in S2: M = T(0, -h_ / 2 + (i + .5) * py, .004 * s_, 0, s_ * q90); al.append(bt.copia().move(M)); q = bl.copia(); q.uv = q.uv + [.30 + .10 * (i % 5), v_[0] * 0 + .02 * (s_ > 0) + .04 * (i // 5) + 1.9]; lv.append(q.move(M)) if s_ > 0 else None
    b.poe('grade', f.junta(al), f.junta(lv), id=9, gaiola=.005, peso=.80, angulo=80)
    ys = [y0 + .018, .600, 1.095]; zp = zb + .160; anc = {}; ab = 1.02
    for i, y in enumerate(ys): anc['apoio%d' % (i + 1)] = (0, round(y + (.020 if i else -.016), 3), round(zp, 3), 1.20, .26)
    x0 = .738; zg = .096; dz = Lw * math.sin(ab) / 2; dx = Lw * math.cos(ab); gr_ = [T(x0 - dx * (i + .5), (y0 + y1) / 2, zg + dz, (ab if i % 2 else -ab)) for i in range(3)]
    b.monta('estante-tesouro', ('soco', T(0, 0, -.040)), ('t-cornija', T(0, y1, -.040)), ('teto', T(0, y1 + .115, -.040)), ('costas', T(.37, (y0 + y1) / 2, zb), ESP @ T(.37, (y0 + y1) / 2, zb)), ('tras', T(0, (y0 + y1) / 2, -.235, PI)), ('pilar', T(.729, (y0 + y1) / 2, -.070), ESP @ T(.729, (y0 + y1) / 2, -.070)),
            ('prateleira', *[T(0, y, zp) for y in ys[1:]], T(0, y0 - .018, zp), T(0, y1 + .012, zp)), ('consola', *[T(x, y - .020, zb + .001) for y in ys[1:] for x in (-.42, 0, .42)]), ('antefixa', *[T(x, y1 + .120, .120) for x in np.linspace(-.70, .70, 7)], *[T(s_ * .758, y1 + .120, z, s_ * q90) for s_ in S2 for z in (-.05,)]), ('grade', *[E__ @ M for E__ in (np.eye(4), ESP) for M in gr_]), anc=anc)
    b.perto['estante-tesouro'] = [((.5, 1.5, .1), .95, 15, 4), ((0, .95, 0), 1.0, -15, 10), ((-.6, .7, .15), .9, -30, 6), ((.7, 1.0, 0), 1.8, 72, 6)]


def trocados(b):
    """The coins, with a wreath and an ear of wheat; the seal: a signet ring, the stamp of boxwood and bronze, the lump of wax already pressed."""
    R = .0150; Dv, De = Des(2 * R, 2 * R, 11000), Des(2 * R, 2 * R, 11000); Rr = [np.hypot((np.arange(D.F.nx)[None] + .5) / D.F.px - R, (np.arange(D.F.ny)[:, None] + .5) / D.F.py - R) for D in (Dv, De)]
    for D, r_ in zip((Dv, De), Rr): D.F.z += .0008 * f.domo(np.clip(.0010 - np.abs(r_ - R * .94), 0, 1), .0010)
    Dv.poe(Dv.m(lambda c, p: [mo.louro(c, p, [(R + s_ * .0098 * math.sin(a), R - .0098 * math.cos(a)) for a in np.linspace(.18, 2.72, 40)], .0066, .0036) for s_ in S2]), .0008, None, .0009); Dv.poe(Dv.m(lambda c, p: mo.sol(c, p, R, R, .0048, 8, 0, 0, .40, .8)), .0010, None, .0010)
    De.poe(De.m(lambda c, p: c.drawPath(mo.fita(np.array([(R, .0030 + q * .018) for q in np.linspace(0, 1, 9)]), .0009), p)), .0006, None, .0005); De.poe(De.m(lambda c, p: [mo.oval(c, p, R + s_ * .0021, .0125 + i * .0022, .0010, .0019, -s_ * .45) for i in range(6) for s_ in S2] + [mo.oval(c, p, R, .0265, .0010, .0020)]), .0012, None, .0010); De.poe(De.m(lambda c, p: [c.drawPath(mo.fita(np.array([(R, .0065), (R + s_ * .004, .0100), (R + s_ * .0085, .0095)]), [.0004, .0016, .0003]), p) for s_ in S2]), .0007, None, .0007)
    def moeda(D, nr, na, det):
        r_, a = np.meshgrid(np.linspace(0, R, nr), np.linspace(0, TAU, na + 1), indexing='ij'); X, Y = r_ * np.sin(a), r_ * np.cos(a); q = f.grade(np.stack([X, .0014 + (D.le(X, Y)[0] if det else 0 * X), -Y], -1), vira=True, uv=np.stack([X, Y], -1)); a = np.linspace(0, TAU, na + 1); A_, Y = np.meshgrid(a, np.linspace(-.0014, .0014, 2), indexing='ij'); return f.junta(q, f.grade(np.stack([R * np.sin(A_), Y, R * np.cos(A_)], -1), vira=True, uv=np.stack([A_ * R, Y + .024], -1)))
    for n_, D in (('moeda', Dv), ('moeda-espiga', De)): b.poe(n_, moeda(D, int(120 / FINO), int(420 / FINO), True).marca(ouro=1), moeda(D, 2, 16, False), id=5, gaiola=.0022, peso=3.4)
    rng = np.random.default_rng(7); L = [T(-.018, .0014 + i * .0029, .012, rng.uniform(0, TAU)) @ T(rng.uniform(-.0012, .0012), 0, rng.uniform(-.0012, .0012)) for i in range(5)] + [T(.022, .0014 + i * .0029, -.016, rng.uniform(0, TAU)) @ T(rng.uniform(-.0015, .0015), 0, rng.uniform(-.0015, .0015)) for i in range(3)]
    for x, z, y, inc, g_ in ((.026, .022, .0014, 0, .4), (.052, .004, .0014, 0, 1.2), (-.050, -.006, .0014, 0, 2.2), (-.028, -.028, .0014, 0, .9), (.004, .040, .0014, 0, 5), (.004, .004, .0046, .20, 2.6), (-.040, .020, .0075, .42, -2.4), (.040, -.010, .0062, .34, .9), (.010, -.034, .0014, 0, 0), (-.008, -.012, .0050, .22, 4.4)): L.append(T(x, y, z, g_) @ mat(rot_z(inc)) @ mat(rot_y(g_ * 1.7)))
    b.monta('moedas', ('moeda', *[M for i, M in enumerate(L) if i % 3]), ('moeda-espiga', *[M for i, M in enumerate(L) if i % 3 == 0]), anc=None, lod=220); b.perto['moedas'] = [((0, .01, 0), .28, 20, 40), ((-.01, .01, .01), .16, 0, 60)]
    # the seal
    C = lambda k: np.stack([.0105 * np.sin(np.arange(k) * TAU / k), .0105 * np.cos(np.arange(k) * TAU / k) + .0125, 0 * np.arange(k)], 1); e = lambda k: np.stack([1 + .9 * np.clip(np.cos(np.arange(k) * TAU / k), 0, 1) ** 2, 1 + .3 * np.clip(np.cos(np.arange(k) * TAU / k), 0, 1) ** 2], 1); b.poe('anel', f.varre(f.redonda(18, .0021, .0019), C(160), fecha=True, up=(0, 0, 1), escala=e(160)).marca(ouro=1), f.varre(f.redonda(6, .0022, .0020), C(22), fecha=True, up=(0, 0, 1), escala=e(22)), id=5, gaiola=.002, peso=2.6)
    D = Des(.016, .016, 12000); D.cor(D.ret(0, 0, 1, 1), 'porf'); q = D.m(lambda c, p: mo.palmeta(c, p, .008, .0045, .0072, 7)); D.F.z -= .0008 * q; disco(b, 'pedra', .0058, D, .0024, 18, 1, id=1, peso=3.0, gaiola=.003)
    P = (('p', .0002, 0), ('p', .0135, 0), ('p', .0145, .002), ('p', .0145, .008), ('p', .0095, .011), ('p', .0100, .0135), ('c', .0062, .024, .1), ('r', .0110, .040, .25), ('r', .0004, .054, .35)); b.torno('sinete', P, lambda U, V, an, y: (((y > .030) & (y < .048)) * -.0005 * np.abs(np.sin(an * 6)), dict(bronze=(y < .0132).astype(float))), 16, id=4, res=220, h=.0006, peso=2.4, gaiola=.003)
    Dc = Des(.044, .044, 8000); r_ = np.hypot((np.arange(Dc.F.nx)[None] + .5) / Dc.F.px - .022, (np.arange(Dc.F.ny)[:, None] + .5) / Dc.F.py - .022); an = np.arctan2(*np.mgrid[-1:1:Dc.F.ny * 1j, -1:1:Dc.F.nx * 1j]); Dc.F.z += -.0030 * passo(.0150, .0138, r_) + .0009 * np.sin(an * 5 + 1) * passo(.013, .018, r_); Dc.poe(Dc.m(lambda c, p: [mo.louro(c, p, [(.022 + s_ * .0095 * math.sin(a), .022 - .0095 * math.cos(a)) for a in np.linspace(.18, 2.72, 40)], .0064, .0036) for s_ in S2]), .0012, None, .0010); Dc.poe(Dc.m(lambda c, p: mo.sol(c, p, .022, .022, .0046, 8, 0, 0, .40, .8)), .0013, None, .0010); Dc.cor(Dc.ret(0, 0, 1, 1), 'purp')
    disco(b, 'lacre', .0205, Dc, .0060, 24, 2, id=12, peso=2.6, gaiola=.005)
    b.monta('selo', ('anel', T(-.030, .0022, .016, .5, -q90 * .90) @ T(0, -.0, 0)), ('pedra', T(-.030, .0022, .016, .5, -q90 * .90) @ T(0, .0248, 0, 0, -q90)), ('sinete', T(.006, .0145, -.020, .7, 0, 1.42)), ('lacre', T(.028, .0002, .018, 0, -q90)), anc=None, lod=190); b.perto['selo'] = [((0, .01, 0), .26, 15, 38), ((-.02, .01, .01), .15, 0, 50)]


# ------------------------------ the study: the ruler's desk, the table of the map ------------------------------
def leao_alado(h=.0026):
    """A winged lion that sits under a table (the hall's own body, without horns): → (body, head, wing high, wing light), +Z out, .635 to the board."""
    guarda_ = rb._cabeca; rb._cabeca = lambda q=.0038: (f.barro([E((0, 0, 0), (.05, .05, .05), 0)], .010, it=1), None)   # (its own head is not wanted: horned, and small)
    try: m, _, (aa, al) = rb._grifo_da_mesa(h)
    finally: rb._cabeca = guarda_
    cb, _ = rb._cabeca(.0034); J = f.barro([E((0, .000, -.060), (.148, .155, .120), 0), E((0, -.110, -.020), (.125, .115, .100), .04)], .009, it=1); q = lambda V: np.hypot(V[:, 0] / .118, (V[:, 1] + .01) / .122)
    ls = f.juba(J, lambda V: (q(V) > .92) & (V[:, 2] > -.16) & (V[:, 1] < .135), lambda V: f.nrm(V * [1, 1, 0]) + v3(0, -.35, -.35), .044, .130, .062, .034, semente=6, ponta=.6, onda=.22) + f.juba(f.Malha(J.V + J.normais() * .010, J.F), lambda V: (q(V) > .82) & (q(V) < 1.05) & (V[:, 2] > -.04), lambda V: f.nrm(V * [1, 1, 0]) + v3(0, -.30, -.30), .032, .085, .042, .024, semente=2, ponta=.55, onda=.2)
    return m, f.junta(cb, J, *ls).move(mat(rot_x(.10), (0, .540, .392), .50)).marca(ouro=0), aa, al


def ovado(L_, k0, k1, alto=.0055, passo_=.034, conta=None):
    """The ornament of an edge: a course of eggs between k0 and k1 of the profile's height; conta: a gilded bead course too. L_ kept for the corners."""
    def r_(x, L, y, r):
        n = max(1, round(L / passo_)); k = (y > k0) & (y < k1); H = le_img(OVO(), (x / L + .5) * n * .8, np.clip((y - k0) / (k1 - k0), 0, 1), .8, 1.0) * k; z = H * alto; M = dict(ouro=0 * y)
        if conta: a, b_ = conta; m = max(1, round(L / .064)); k2 = (y > a) & (y < b_); C = le_img(CONTA(), (x / L + .5) * m * 2, np.clip((y - a) / (b_ - a), 0, 1), 2.0, 1.0) * k2; z = z + C * .0035; M['ouro'] = passo(.06, .22, C)
        return z, M
    return r_


def gabinete(b):
    """The ruler's desk: 1.6 × .8 × .76 — a top of white marble with a border of porphyry between threads of gold, borne by two pairs of winged lions back to back."""
    W, D_, Hh, th = 1.60, .80, .76, .062; yt = Hh - th
    a_, l_ = volta(W, D_, (('p', -.040, 0), ('p', -.040, .010), ('p', -.034, .012), ('r', -.010, .036, .14, 4), ('p', -.008, .040), ('p', 0, .042), ('p', 0, .058), ('p', -.004, th)), rel=ovado(0, .013, .036, .0052, .030), h=.0011 * FINO, passo_=.0013 * FINO); b.poe('g-borda', a_, l_, id=1, gaiola=.007, peso=.85)
    D = Des(W / 2, D_ / 2, 1000); w, d = D.w, D.h; F_ = lambda e, l, mt, al=.0: D.poe(np.clip(D.ret(-1, -1, w - e, d - e) - D.ret(-1, -1, w - e - l, d - e - l), 0, 1), al, mt, .002)
    F_(.034, .0035, 'ouro', .0004); F_(.0375, .052, 'porf'); F_(.0895, .0035, 'ouro', .0004); F_(.112, .0022, 'porf')
    # in the porphyry lozenges of green stone in a thread of gold, a round of yellow light between each two
    nx, ny = 6, 3; pa = [(w * 0 + (i + .5) * (w - .0935) / nx, d - .0635, 0) for i in range(nx)] + [(w - .0635, (i + .5) * (d - .0935) / ny, 1) for i in range(ny)]; lz = lambda e: D.m(lambda c, p: [c.drawPath(mo.via([(x + (.012 + .5 * e if v else .036 + e), y), (x, y + (.036 + e if v else .012 + .5 * e)), (x - (.012 + .5 * e if v else .036 + e), y), (x, y - (.036 + e if v else .012 + .5 * e))], True), p) for x, y, v in pa])
    D.poe(lz(.0040), .0004, 'ouro', .002); D.cor(lz(0), 'serp'); D.poe(D.m(lambda c, p: [mo.disco(c, p, i * (w - .0935) / nx, d - .0635, .0085) for i in range(nx)] + [mo.disco(c, p, w - .0635, i * (d - .0935) / ny, .0085) for i in range(ny)]), .0004, 'ouro', .002); bc.roseta(D, w - .0635, d - .0635, .022, 8, 'ouro', None, alto=.0004)
    def tampo(det): nx, ny = (int(w / .0028 / FINO), int(d / .0028 / FINO)) if det else (2, 2); X, Y = np.meshgrid(np.linspace(0, w - .004, nx), np.linspace(0, d - .004, ny), indexing='ij'); q, M = D.le(X - w / 2, Y - d / 2) if det else (0 * X, {}); return f.grade(np.stack([X, q, -Y], -1), vira=False, uv=np.stack([X, Y], -1), A={k: v.ravel() for k, v in M.items()})
    # (a quarter of the top, laid four times: its picture is worth four)
    al, lv = tampo(True), tampo(False); al, lv = [m if m.normais()[:, 1].mean() > 0 else f.Malha(m.V, m.F[:, ::-1], m.A, m.uv) for m in (al, lv)]; b.poe('g-tampo', al, lv, id=1, gaiola=.004, peso=1.15); b.chapa('g-avesso', W - .08, D_ - .08, None, id=1, peso=.08, passo=.01)
    m, cb, aa, al_ = leao_alado(); K = DG(1.12, .905, .70); m, cb = (q.copia().move(K) for q in (m, cb)); aa, al_ = gr.asa_plana(.300, 8, 6, esp=.026, quinas=60, miolo=9, larga=.95, enrola=.16, px=.0007); RA = mat(rot_y(q90), (.090, .215, .245)) @ mat(rot_z(.10)); aa, al_ = aa.move(RA), al_.move(RA); cb = cb.move(T(0, .002, -.004))
    b.poe('g-leao', m, f.leve_de(m, 330, .0050), id=1, gaiola=.016, peso=.80); b.poe('g-cabeca', cb, f.leve_de(cb, 430, .0042, peso=lambda V: np.where(V[:, 2] > .30, .4, 1)), id=1, gaiola=.013, peso=1.35); b.poe('g-asa', aa.marca(ouro=0), al_, id=1, gaiola=.020, peso=.85)
    a_, l_ = volta(.200, .740, (('p', 0, 0), ('p', 0, .052), ('s', -.020, .088, .5), ('p', -.020, .094), ('p', -.099, .094)), h=.002 * FINO, passo_=.004); b.poe('g-sapata', a_, l_, id=1, gaiola=.006, peso=.55)
    b.prancha('g-miolo', .1195, .560, .070, None, r=.002, id=1, faces='xXzZ', passo=.004, peso=.30); b.prancha('g-friso', .1610, .100, .070, None, r=.002, id=1, faces='xX', passo=.004, peso=.5); b.prancha('g-viga', .130, .036, .660, None, r=.006, id=1, faces='xXzZ', passo=.004, peso=.30)
    y0 = .094; M_ = lambda s_, v: T(s_ * .520, y0, 0) @ T(0, 0, 0, v); LADOS = (np.eye(4), DG(-1, 1, 1), DG(1, 1, -1), DG(-1, 1, -1))
    b.monta('mesa-gabinete', ('g-borda', T(0, yt, 0)), ('g-tampo', *[T(0, Hh - .001, 0) @ q for q in LADOS]), ('g-avesso', T(0, yt + .001, 0, 0, q90)), ('g-leao', *[M_(s_, v) for s_ in S2 for v in (0, PI)]), ('g-cabeca', *[M_(s_, v) for s_ in S2 for v in (0, PI)]), ('g-asa', *[M_(s_, v) @ q for s_ in S2 for v in (0, PI) for q in (np.eye(4), DG(-1, 1, 1))]), ('g-miolo', *[T(s_ * .520, y0 + .285, 0) for s_ in S2]), ('g-friso', *[T(s_ * .520, y0 + .5328, 0) for s_ in S2]), ('g-sapata', *[T(s_ * .520, 0, 0) for s_ in S2]), ('g-viga', *[T(s_ * .520, yt - .018, 0) for s_ in S2]), anc=dict(apoio1=(0, Hh, 0, 1.34, .54)))
    b.perto['mesa-gabinete'] = [((.52, .55, .3), .75, 28, 4), ((.52, .35, 0), 1.3, 78, 6), ((.4, .74, .2), 1.0, 20, 34), ((-.2, .4, .3), 1.1, -40, -12)]


def _lira(b, W, H, esp):
    """A slab cut like a lyre — two lion's paws, two great scrolls, an acanthus between them and a palmette above —, carved on both its faces."""
    import romano as ro; px = 1500 / FINO; F_ = Folha(W, H, px, 1, em_x=False); m = lambda fn: F_.mascara(fn); c0 = W / 2; L_ = lambda s_, P: [(c0 + s_ * x, y) for x, y in P]
    meia = mo.curva([(0, .000), (.440, .000), (.466, .026), (.462, .062), (.428, .092), (.384, .096), (.340, .126), (.302, .180), (.292, .240), (.318, .300), (.368, .350), (.420, .400), (.448, .458), (.446, .520), (.424, .570), (.430, .606), (.462, .622), (.462, H), (0, H)], 10)
    corpo = m(lambda c, p: [c.drawPath(mo.via(L_(s_, meia), True), p) for s_ in S2]); d = F_.dist(corpo > .5, teto=.10); Z = np.zeros_like(F_.z); dentro = corpo > .5
    borda = f.domo(np.clip(d, 0, 1), .012); Z += .012 * borda; Z -= .0060 * f.passo(.020, .027, d)   # (a rounded border; the field sunk within)
    def soma(q, alto, larg, jeito='redondo'): nonlocal Z; Z = np.maximum(Z, .006 + F_.secao(q, jeito, larg) * alto) if alto > 0 else Z + F_.secao(q, jeito, larg) * alto
    AC1, AC2 = (ro.acanto(w_, l_, .0011 * FINO, 4)[0] for w_, l_ in ((.250, .340), (.130, .180))); Yq = (F_.ny - .5 - np.arange(F_.ny))[:, None] / F_.py; Xq = (np.arange(F_.nx) + .5)[None] / F_.px
    def por(I, x, y, w_, l_, vira, g_):   # (a leaf of the hall's own acanthus laid on the slab, its root at x, y)
        nonlocal Z; a = (Xq - x) * math.cos(g_) - (Yq - y) * math.sin(g_); c = (Xq - x) * math.sin(g_) + (Yq - y) * math.cos(g_); k = (np.abs(a) < w_ * .55) & (c > 0) & (c < l_ * 1.03); H_ = np.zeros_like(Z); A_, C_q = np.broadcast_to(a, Z.shape)[k], np.broadcast_to(c, Z.shape)[k]; H_[k] = le_img(I, (-A_ if vira else A_) + w_ * .55, C_q, w_ * 1.1, l_ * 1.03, False); Z = np.where(H_ > .002, np.maximum(Z, .006 + H_ * 1.15), Z)
    for s_ in S2:
        e = mo.espiral(c0 + s_ * .268, .455, .118, .010, PI / 2 - s_ * PI / 2, 1.9 * s_, 140); soma(m(lambda c, p: c.drawPath(mo.fita(e, np.linspace(.030, .012, len(e))), p)), .022, .013); soma(m(lambda c, p: mo.disco(c, p, c0 + s_ * .268, .455, .020)), .030, .020)
        t_ = mo.curva([(.395, .470), (.372, .395), (.300, .318), (.246, .250), (.244, .180), (.272, .125)], 12); soma(m(lambda c, p: c.drawPath(mo.fita(np.array(L_(s_, t_)), np.interp(np.linspace(0, 1, len(t_)), [0, .6, 1], [.032, .026, .010])), p)), .020, .012)
        e = mo.espiral(c0 + s_ * .412, .048, .040, .006, PI / 2 - s_ * PI / 2, -1.4 * s_, 90); soma(m(lambda c, p: c.drawPath(mo.fita(e, np.linspace(.015, .008, len(e))), p)), .020, .007); soma(m(lambda c, p: mo.disco(c, p, c0 + s_ * .412, .048, .009)), .026, .009)
        por(AC2, c0 + s_ * .218, .110, .130, .180, s_ < 0, -s_ * .30)
    por(AC1, c0, .026, .250, .340, False, 0); por(PALM(11) * .020, c0, .410, .210, .190, False, 0); soma(m(lambda c, p: [c.drawPath(mo.fita(mo.curva([(c0 + s_ * .006, .395), (c0 + s_ * .070, .372), (c0 + s_ * .125, .405), (c0 + s_ * .100, .440), (c0 + s_ * .078, .420)], 10), [.014, .016, .006]), p) for s_ in S2]), .020, .008)
    Z = np.where(d > .004, Z, np.minimum(Z, .012 * borda)); al, lv = f.recorte(np.maximum(Z, .0002), f.distancia(dentro, W), W, H, esp, quinas=180, miolo=15, passo_=.0022 * FINO, verso=True, mascaras=dict(serp=((d > .030) & (Z < .0066)).astype(np.float32), ouro=f.passo(.0205, .0220, d) * f.passo(.0270, .0255, d))); return b.poe('m-lira', al, lv, id=1, gaiola=.016, peso=.95)


def mapa(b):
    """The table of the map: 1.8 × 1.2 × .85, its top wide, flat and clear; two slabs carved like lyres and a beam of marble between them."""
    W, D_, Hh, th = 1.80, 1.20, .85, .075; yt = Hh - th
    a_, l_ = volta(W, D_, (('p', -.050, 0), ('p', -.050, .012), ('r', -.018, .040, .16, 4), ('p', -.016, .044), ('p', 0, .046), ('p', 0, .071), ('p', -.004, th)), rel=ovado(0, .014, .041, .0058, .036), h=.0013 * FINO, passo_=.0015 * FINO); b.poe('m-borda', a_, l_, id=1, gaiola=.007, peso=.75)
    D = Des(W / 2, D_ / 2, 700); w, d = D.w, D.h; F_ = lambda e, l, mt, al=0: D.poe(np.clip(D.ret(-1, -1, w - e, d - e) - D.ret(-1, -1, w - e - l, d - e - l), 0, 1), al, mt, .002); F_(.030, .030, 'serp'); F_(.060, .0035, 'ouro', .0004); F_(.0265, .0035, 'ouro', .0004)
    def tampo(det): nx, ny = (int(w / .004 / FINO), int(d / .004 / FINO)) if det else (2, 2); X, Y = np.meshgrid(np.linspace(0, w - .004, nx), np.linspace(0, d - .004, ny), indexing='ij'); q, M = D.le(X - w / 2, Y - d / 2) if det else (0 * X, {}); return f.grade(np.stack([X, q, -Y], -1), uv=np.stack([X, Y], -1), A={k: v.ravel() for k, v in M.items()})
    al, lv = tampo(True), tampo(False); al, lv = [m if m.normais()[:, 1].mean() > 0 else f.Malha(m.V, m.F[:, ::-1], m.A, m.uv) for m in (al, lv)]; b.poe('m-tampo', al, lv, id=2, gaiola=.004, peso=.62); b.chapa('m-avesso', W - .1, D_ - .1, None, id=1, peso=.08, passo=.01)
    H = yt - .070; _lira(b, .960, H, .085)
    a_, l_ = volta(.190, 1.080, (('p', 0, 0), ('p', 0, .042), ('s', -.018, .066, .5), ('p', -.018, .070), ('p', -.094, .070)), h=.002 * FINO, passo_=.005); b.poe('m-sapata', a_, l_, id=1, gaiola=.006, peso=.45)
    D = Des(1.06, .120, 1000); D.filete(-.1, .012, 2, .108, .0045, .0020, None); n = 8; [D.img(rb_onda(), i * 1.06 / n, .026, 1.06 / n, .068, .0060, None) for i in range(n)]; b.prancha('m-viga', 1.06, .120, .060, {'Z': D, 'z': D}, r=.003, id=1, faces='yYzZ', passo=.0022, peso=.55)
    b.monta('mesa-mapa', ('m-borda', T(0, yt, 0)), ('m-tampo', *[T(0, Hh - .001, 0) @ q for q in (np.eye(4), DG(-1, 1, 1), DG(1, 1, -1), DG(-1, 1, -1))]), ('m-avesso', T(0, yt + .001, 0, 0, q90)), ('m-lira', *[T(s_ * .575, .070, 0, s_ * q90) for s_ in S2]), ('m-sapata', *[T(s_ * .575, 0, 0) for s_ in S2]), ('m-viga', T(0, .345, 0)), anc=dict(apoio1=(0, Hh, 0, 1.62, 1.02)))
    b.perto['mesa-mapa'] = [((.6, .45, 0), 1.5, 82, 4), ((.5, .42, .2), 1.4, 48, 10), ((.4, .84, .3), 1.2, 20, 36), ((0, .35, 0), 1.6, 18, -4)]


def rb_onda(): return des_('ondaR', lambda: f.ondas_v(512, 256, 2.0))


# ------------------------------ the study: the archive, the scribe ------------------------------
def arquivo(b):
    """The archive: 1.6 × .45 × 2.1 — a walnut cupboard like a small temple front: closed panels below, above them the shelves with their leaves folded half open, a pediment with a wreath."""
    W, D_ = 1.480, .300; zc = -.070; zf = zc + D_ / 2; y0, ym, y1 = .110, .700, 1.770; e = .034
    a_, l_ = volta(1.60, .420, (('p', 0, 0), ('p', 0, .052), ('r', -.016, .072, .3), ('p', -.018, .074), ('c', -.040, .100, .25), ('p', -.044, .110)), faces=(0, 1, 3), retas=((1, 1), (3, 0)), h=.002 * FINO, passo_=.004, rel=lambda x, L, y, r: (.0012 * f.domo(.0024 - np.abs(y - .044), .0024), dict(marfim=(np.abs(y - .044) < .0024).astype(float)))); b.poe('q-soco', a_, l_, id=3, gaiola=.006, peso=.55)
    def porta_(w, h, rica):
        D = Des(w, h, 900); st = .026 if w < .2 else .040; D.F.z += 0
        def painel(x0, y0_, x1, y1_): q = D.ret(x0, y0_, x1, y1_); D.F.z -= .0075 * D.F.secao(q, 'chanfro', .010); q2 = D.ret(x0 + .016, y0_ + .016, x1 - .016, y1_ - .016); D.F.z += .0050 * D.F.secao(q2, 'chanfro', .010); D.filete(x0 + .006, y0_ + .006, x1 - .006, y1_ - .006, .0032, .0014, 'marfim')
        if rica: h1 = h * .30; painel(st, st, w - st, h1); painel(st, h1 + st, w - st, h - st); cy = (h1 + h) / 2; D.poe(D.m(lambda c, p: mo.losango(c, p, w / 2, cy, (w - 2 * st) * .30, .115) if hasattr(mo, 'losango') else c.drawPath(mo.via([(w / 2, cy + .115), (w / 2 + (w - 2 * st) * .30, cy), (w / 2, cy - .115), (w / 2 - (w - 2 * st) * .30, cy)], True), p)), .0030, 'marfim', .004); bc.roseta(D, w / 2, cy, .022, 8, 'ouro', 'ouro', alto=.004); bc.roseta(D, w / 2, (h1 + st) / 2, .030, 10, 'marfim', 'ouro', alto=.003)
        else:
            painel(st, st, w - st, h - st); cy = h / 2; lw = w - 2 * st - .070
            for s_ in S2: D.poe(D.m(lambda c, p: mo.louro(c, p, [(w / 2 + s_ * .078 * math.sin(a), cy - .078 * math.cos(a)) for a in np.linspace(.20, 2.80, 40)], .040)), .0045, 'marfim', .005, 'folha')
            bc.roseta(D, w / 2, cy, .034, 10, 'marfim', 'ouro', alto=.0040)
        D.discos([(x, y) for x in (.012, w - .012) for y in (.012, h - .012)], .0050, .0036, 'bronze'); return D
    wp = W / 4; hb = ym - y0; P = porta_(wp - .012, hb - .050, False); b.prancha('q-porta', wp - .012, hb - .050, .022, {'Z': P}, r=.002, id=4, faces='xXyYZ', passo=.0018, peso=1.0, gaiola=.010)
    b.prancha('q-lado', .030, y1 - y0, D_, {'X': porta_(D_, y1 - y0, False)}, r=.002, id=4, faces='xXzZ', passo=.0024, peso=.42); b.chapa('q-costas', W, y1 - y0, None, id=4, peso=.10, passo=.006); b.chapa('q-fundo', W - .06, y1 - ym, None, id=3, peso=.42, passo=.006)
    b.prancha('q-tabua', W - .050, .026, D_ - .030, None, r=.003, id=3, faces='yYZ', passo=.004, peso=.55); b.prancha('q-divisa', .018, .330, D_ - .045, None, r=.003, id=4, faces='xXZ', passo=.004, peso=.45)
    # between the two halves a bronze-capped pilaster; the shelf that juts over the lower doors
    hp = y1 - y0; D = Des(.062, hp, 900); [D.poe(D.ret(.012 + i * .0140, .070, .0205 + i * .0140, hp - .105), -.0032, None, .004) for i in range(3)]; D.poe(D.ret(0, .020, .062, .050), .0040, 'bronze', .006); D.img(FOLHA(), 0, hp - .090, .062, .070, .0070, 'bronze'); D.poe(D.ret(0, hp - .102, .062, hp - .092), .0030, 'ouro', .004)
    b.prancha('q-pilastra', .062, hp, .030, {'Z': D}, r=.002, id=4, faces='xXZ', passo=.0020, peso=.75)
    a_, l_ = volta(W + .012, .330, (('p', 0, 0), ('r', .010, .012, .3), ('p', .012, .014), ('p', .012, .026), ('p', 0, .030)), faces=(0, 1, 3), retas=((1, 1), (3, 0)), h=.0014 * FINO, passo_=.003); b.poe('q-cinta', a_, l_, id=3, gaiola=.004, peso=.6)
    wl, hl = .168, y1 - ym - .070; P = porta_(wl, hl, True); b.prancha('q-folha', wl, hl, .018, {'Z': P, 'z': P}, r=.002, id=4, faces='xXyYzZ', passo=.0018, peso=.95, gaiola=.010); b.torno('q-gonzo', (('p', .0002, 0), ('p', .0075, 0), ('r', .0075, .060, .2), ('p', .0002, .066)), None, 8, id=10, res=60, peso=.5)
    # its cornice and the pediment
    rel = ovado(0, .060, .090, .0060, .038); a_, l_ = volta(W + .02, .330, (('p', 0, 0), ('p', 0, .044), ('p', .006, .046), ('p', .006, .058), ('r', .030, .091, .22, 3), ('p', .034, .093), ('p', .034, .116), ('p', .028, .122)), faces=(0, 1, 3), retas=((1, 1), (3, 0)), h=.0013 * FINO, passo_=.0016 * FINO, rel=lambda x, L, y, r: (lambda z, M: (z + .0014 * f.domo(.0026 - np.abs(y - .022), .0026), dict(M, marfim=np.maximum(passo(.0004, .0012, z) * (y > .060), (np.abs(y - .022) < .0026).astype(float)))))(*rel(x, L, y, r))); b.poe('q-cornija', a_, l_, id=3, gaiola=.012, peso=.8)
    b.prancha('q-teto', 1.565, .008, .360, None, r=.002, id=3, faces='Y', passo=.008, peso=.2)
    Lf, Hf = 1.500, .185; D = Des(Lf, Hf, 800); q = D.m(lambda c, p: c.drawPath(mo.via([(.165, .026), (Lf - .165, .026), (Lf / 2, Hf - .026)], True), p)); D.F.z -= .010 * D.F.secao(q, 'chanfro', .010); D.cor(q, 'porf'); q2 = np.clip(D.m(lambda c, p: c.drawPath(mo.via([(.120, .020), (Lf - .120, .020), (Lf / 2, Hf - .018)], True), p)) - q, 0, 1); D.poe(q2, .003, 'marfim', .003)
    for s_ in S2: D.poe(D.m(lambda c, p: mo.louro(c, p, [(Lf / 2 + s_ * .042 * math.sin(a), .080 - .042 * math.cos(a)) for a in np.linspace(.15, 2.9, 40)], .024)), .0050, 'ouro', .004, 'folha'); D.poe(D.m(lambda c, p: c.drawPath(mo.fita(mo.curva([(Lf / 2 + s_ * .052, .052), (Lf / 2 + s_ * .13, .070), (Lf / 2 + s_ * .21, .046), (Lf / 2 + s_ * .31, .056), (Lf / 2 + s_ * .40, .036)], 12), [.006, .018, .012, .016, .004]), p)), .0045, 'marfim', .006)
    def frontao(det, verso=False):
        nx, ny = (int(Lf / .0022 / FINO), int(Hf / .0022 / FINO)) if det else (3, 2); X_, S_ = np.meshgrid(np.linspace(0, Lf, nx), np.linspace(0, 1, ny), indexing='ij'); Y_ = S_ * Hf * (1 - np.abs(X_ / (Lf / 2) - 1)); d, M = D.le(X_ - Lf / 2, Y_ - Hf / 2) if det else (0 * X_, {}); return f.grade(np.stack([X_ - Lf / 2, Y_, d], -1), uv=np.stack([X_, Y_], -1), A={k: v.ravel() for k, v in M.items()})
    b.poe('q-frontao', frontao(True), frontao(False), id=3, gaiola=.012, peso=1.0); al, lv = frontao(True), frontao(False); al.A = {}; al.V[:, 2] = 0; b.poe('q-frontao-tras', al, lv, id=3, gaiola=.006, peso=.15)
    inc = math.atan2(Hf, Lf / 2); Lr = math.hypot(Hf, Lf / 2) + .006; b.prancha('q-rampa', Lr, .022, .075, None, r=.004, ch=.006, id=3, faces='xXyYzZ', passo=.004, peso=.45); palma_(b, 'q-palma', .100, .096, 9, .012, 26, peso=1.0)
    al_ = {}; rows = [(ym + .030, 1.045), (1.071, 1.385), (1.411, y1 - .030)]; xs = np.linspace(-.71, .71, 5); xs = (-.345, .345); k_ = 0; i_ = 0
    for r_, (a, c) in enumerate(rows):
        for x, w_ in ((-.530, .330), (0, .660), (.530, .330)): i_ += 1; al_['nicho%d' % i_] = (x, round(a + .001, 3), round(zc, 3), w_, round(c - a, 3), .250)
    zq = zf; ab = .96; dx, dz = wl * math.cos(ab), wl * math.sin(ab); fo = []
    for s_ in S2:
        # two leaves a side, the first swung out from the pier, the second folded back toward it
        p0 = np.array([s_ * .700, zq + .012]); p1 = p0 + [-s_ * dx, dz]; p2 = p1 + [-s_ * dx, -dz + .010]
        for a, c in ((p0, p1), (p1, p2)): m = (a + c) / 2; v = c - a; fo.append(T(m[0], ym + .035 + hl / 2, m[1], math.atan2(-v[1], v[0]) if s_ < 0 else math.atan2(v[1], -v[0])))
    b.monta('estante-arquivo', ('q-soco', T(0, 0, -.015)), ('q-lado', T(W / 2 - .015, (y0 + y1) / 2, zc), ESP @ T(W / 2 - .015, (y0 + y1) / 2, zc)), ('q-costas', T(0, (y0 + y1) / 2, zc - D_ / 2 + .001, PI)), ('q-fundo', T(0, (ym + y1) / 2, zc - D_ / 2 + .012)), ('q-tabua', *[T(0, y, zc + .004) for y in (ym + .015, 1.058, 1.398)], T(0, y1 - .013, zc + .004)), ('q-divisa', *[T(x, (a + c) / 2, zc) @ DG(1, (c - a) / .330, 1) for a, c in rows for x in xs]),
            ('q-porta', *[T(-W / 2 + (i + .5) * wp, y0 + (hb - .02) / 2, zf - .010) for i in range(4)]), ('q-pilastra', T(W / 2 - .031, (y0 + y1) / 2, zf + .004), T(-W / 2 + .031, (y0 + y1) / 2, zf + .004)), ('q-cinta', T(0, ym - .020, zc)), ('q-folha', *fo), ('q-gonzo', *[T(s_ * .700, y, zq + .012) for s_ in S2 for y in (ym + .12, y1 - .19)]), ('q-cornija', T(0, y1, zc)), ('q-teto', T(0, y1 + .117, zc), T(0, .1045, -.015) @ DG(.965, 1, .92)), ('q-frontao', T(0, y1 + .120, .085)), ('q-frontao-tras', T(0, y1 + .120, .030, PI)), ('q-rampa', *[T(s_ * Lf / 4, y1 + .120 + Hf / 2 + .008, .058, 0, 0, -s_ * inc) for s_ in S2]),
            ('q-palma', T(0, y1 + .110 + Hf, .060) @ DG(1.15, 1.0, 1), *[T(s_ * .735, y1 + .118, .060) for s_ in S2]), anc=al_, lod=470)
    b.perto['estante-arquivo'] = [((0, 1.9, .1), 1.3, 0, 2), ((-.45, 1.25, .1), 1.2, 25, 8), ((.4, .42, .1), 1.0, -18, 6), ((.6, 1.3, 0), 1.7, 62, 4)]


def escriba(b):
    """The scribe's table: 1.0 × .6 × .75 — walnut on four turned legs ringed with bronze, tied by an H of rails; in the top two bronze-lipped wells for the ink and a groove for the pens, a low board along its back."""
    W, D_, Hh, th = 1.00, .60, .750, .034; yb = .700; yt = yb - th; D = Des(W, D_, 900); D.filete(.026, .026, W - .026, D_ - .026, .0035, .0003, 'marfim')
    D.poe(D.ret(.34, D_ - .098, .66, D_ - .074), -.0055, None, .010); D.filete(.334, D_ - .104, .666, D_ - .068, .0030, .0005, 'marfim'); wells = [(.80, D_ - .086), (.88, D_ - .086)]; D.poe(D.m(lambda c, p: [mo.disco(c, p, x, y, .027) for x, y in wells]), .0050, 'bronze', .004); q = D.m(lambda c, p: [mo.disco(c, p, x, y, .0195) for x, y in wells]); D.F.z = np.where(q > .5, -.012, D.F.z); D.cor(q, 'escuro')
    D.F.z += .0; b.poe('e-tampo', f.placa(W - .010, D_ - .010, int(W / .0020 / FINO), int(D_ / .0020 / FINO), D.le).r(rot_x(-q90)), f.placa(W - .010, D_ - .010, 2, 2).r(rot_x(-q90)), id=3, gaiola=.016, peso=.90)
    a_, l_ = volta(W, D_, (('p', -.012, 0), ('r', -.002, .010, .3), ('p', 0, .012), ('p', 0, .028), ('p', -.005, th)), h=.0012 * FINO, passo_=.003, rel=lambda x, L, y, r: (0 * x, dict(marfim=(np.abs(y - .020) < .0016).astype(float)))); b.poe('e-borda', a_, l_, id=3, gaiola=.004, peso=.6); b.chapa('e-avesso', W - .03, D_ - .03, None, id=3, peso=.08, passo=.01)
    D = Des(W - .16, .072, 1000); w = D.w; [D.img(rb_onda(), .012 + i * (w - .024) / 7, .020, (w - .024) / 7, .034, .0035, 'marfim') for i in range(7)]; D.filete(.004, .008, w - .004, .064, .0025, .0008, 'marfim'); D2 = Des(D_ - .14, .072, 1000); D2.filete(.004, .008, D2.w - .004, .064, .0025, .0008, 'marfim'); bc.roseta(D2, D2.w / 2, .036, .021, 8, 'marfim', 'ouro', alto=.003)
    b.prancha('e-saia', W - .16, .072, .022, {'Z': D}, r=.002, id=3, faces='yZz', passo=.0018, peso=.8); b.prancha('e-saia2', D_ - .14, .072, .022, {'Z': D2}, r=.002, id=3, faces='yZz', passo=.0020, peso=.7)
    P = (('p', .0002, 0), ('p', .018, 0), ('r', .026, .014, .4), ('r', .020, .030, .4), ('p', .017, .033), ('c', .024, .080, .1), ('p', .027, .083), ('p', .027, .100), ('p', .024, .103), ('s', .017, .190, .1), ('s', .030, .400, -.08), ('p', .0325, .404), ('r', .0325, .418, .5), ('p', .024, .421), ('c', .021, .470, .2), ('p', .031, .474), ('r', .031, .490, .5), ('p', .024, .493), ('p', .026, .594))
    def rp(U, V, an, y): w_ = np.clip((y - .215) / .180, 0, 1); q = np.abs((an * 7 / TAU) % 1 - .5) * 2; la = np.sqrt(np.clip(1 - np.clip((.35 - w_) / .35, 0, 1) ** 2, 0, 1)); L1 = f.domo(np.maximum(la * .92 - q, 0), .4) * ((y > .215) & (y < .398)); return L1 * .0040, dict(bronze=aneis(y, (-.01, .0315), (.081, .102), (.402, .420), (.472, .492)), ouro=0 * y)
    b.torno('e-perna', P, rp, 14, id=4, res=300, peso=.95, gaiola=.008)
    b.prancha('e-bloco', .058, .080, .058, None, r=.003, id=4, faces='xXyzZ', passo=.004, peso=.4, ch=.0)
    r1 = lambda L: (f.varre(f.redonda(20, .0125), np.stack([np.linspace(-L / 2, L / 2, 120), 0 * np.arange(120), 0 * np.arange(120)], 1), escala=np.stack([1 + .35 * np.exp(-(np.linspace(-1, 1, 120) / .10) ** 2)] * 2, 1)), f.varre(f.redonda(7, .0132), np.array([(-L / 2, 0, 0), (-L * .06, 0, 0), (0, 0, 0), (L * .06, 0, 0), (L / 2, 0, 0)]), escala=np.array([[1, 1], [1.05, 1.05], [1.35, 1.35], [1.05, 1.05], [1, 1]])))
    b.poe('e-travessa', *r1(.46), id=3, gaiola=.004, peso=.6); b.poe('e-trave', *r1(.84), id=3, gaiola=.004, peso=.6)
    D = Des(W - .06, .066, 1000); w = D.w; D.filete(.006, .008, w - .006, .058, .0030, .0010, 'marfim'); D.poe(D.m(lambda c, p: [mo.louro(c, p, [(w / 2 + s_ * (.040 + .36 * q), .033) for q in np.linspace(0, 1, 40)], .034) for s_ in S2]), .0030, 'marfim', .003, 'folha'); bc.roseta(D, w / 2, .033, .021, 8, 'marfim', 'ouro', alto=.003); b.prancha('e-encosto', W - .06, .066, .016, {'Z': D}, r=.004, id=3, faces='xXYzZ', passo=.0018, peso=.8)
    b.torno('e-pinha', (('p', .0002, 0), ('p', .011, 0), ('p', .011, .006), ('r', .016, .018, .4), ('r', .0004, .046, .3)), lambda U, V, an, y: (.0014 * np.abs(np.sin(an * 5 + y * 160) * np.sin(-an * 5 + y * 160)), dict(bronze=1 + 0 * y)), 10, id=10, res=160, peso=.7)
    P4 = [(sx * .440, sz * .240) for sx in S2 for sz in S2]
    b.monta('mesa-escriba', ('e-tampo', T(0, yb, 0)), ('e-borda', T(0, yt, 0)), ('e-avesso', T(0, yt + .001, 0, 0, q90)), ('e-saia', T(0, yt - .036, .243), T(0, yt - .036, -.243, PI)), ('e-saia2', T(.443, yt - .036, 0, q90), T(-.443, yt - .036, 0, -q90)), ('e-perna', *[T(x, 0, z) for x, z in P4]), ('e-bloco', *[T(x, yt - .040, z) for x, z in P4]), ('e-travessa', *[T(s_ * .440, .0915, 0, q90) for s_ in S2]), ('e-trave', T(0, .0915, 0)), ('e-encosto', T(0, yb + .0325, -D_ / 2 + .014)), ('e-pinha', *[T(s_ * (W / 2 - .018), yb - .001, -D_ / 2 + .018) @ DG(1, 1.05, 1) for s_ in S2]), anc=dict(apoio1=(0, yb, .06, .86, .36), apoio2=(-.30, yb, -.20, .26, .10)))
    b.perto['mesa-escriba'] = [((0, .7, 0), .95, 15, 38), ((.4, .35, .2), .9, 25, 6), ((0, .4, 0), 1.4, 20, -15)]


def escritos(b):
    """Four tablets of wax tied with a red cord, one open beside its stylus; a round box of rolls with its lid leaning on it."""
    w, h, e = .150, .110, .0085; D = Des(w, h, 1400); D.F.z -= 0; q = D.ret(.012, .012, w - .012, h - .012); D.F.z = np.where(q > .5, -.0022, D.F.z); D.cor(q, 'escuro')
    rng = np.random.default_rng(11); li = lambda c, p: [c.drawPath(mo.fita(np.array([(x, .088 - i * .0125 + .0008 * math.sin(x * 900 + i)) for x in np.linspace(.020, .020 + rng.uniform(.070, .108), 26)]), .0010), p) for i in range(6)]; D.poe(D.m(li), -.0007, None, .0006)  # (lines of a stylus, no letters: only the hand's tremble)
    P_ = (f.caixa_alta(w, e, h, .0012, .0012 * FINO, lambda fa, a, c: D.le(a, -c) if fa == 'Y' else (0 * a, {}), max_n=400), f.caixa(w, e, h, .0)); b.poe('l-aberta', *P_, id=3, gaiola=.004, peso=1.8); b.poe('l-fechada', f.caixa_alta(w, e, h, .0012, .0014 * FINO, lambda fa, a, c: (0 * a - .0009 * ((np.abs(np.abs(a) - .063) < .0011) | (np.abs(np.abs(c) - .043) < .0011)) * (fa == 'Y'), {}), max_n=300), f.caixa(w, e, h, .0), id=3, gaiola=.003, peso=1.1)
    hs = 3 * .0092 + .004; C = lambda n: (lambda a: np.stack([0 * a, np.clip(np.sin(a) * 9, -1, 1) * (hs / 2) + hs / 2, np.clip(np.cos(a) * 9, -1, 1) * (h / 2 + .003)], 1))(np.linspace(0, TAU, n, endpoint=False) + PI / 4 * 0 + .02); Cc = np.array([(0, -.001, h / 2 + .0025), (0, hs, h / 2 + .0025), (0, hs, -h / 2 - .0025), (0, -.001, -h / 2 - .0025)]); b.poe('l-cordao', f.varre(f.redonda(10, .0021), f.reparte(np.concatenate([Cc, Cc[:1]]), 260)[:-1], fecha=True, relevo=lambda U, V: .0006 * np.sin((U / .004 + V / .0021) * 2)).marca(purp=1), f.varre(f.redonda(6, .0022), Cc, fecha=True), id=7, gaiola=.003, peso=1.2)
    st = np.array([(-.070, 0, 0), (.040, 0, 0), (.055, .0004, 0), (.072, .0004, 0)]); s_ = np.array([[.25, .25], [1, 1], [.8, .8], [.45, 2.4]]); b.poe('l-estilo', f.varre(f.redonda(12, .0024), f.reparte(st, 60), escala=np.stack([np.interp(np.linspace(0, 1, 60), [0, .12, .80, .88, 1], s0) for s0 in ([.15, 1, .9, .8, .35], [.15, 1, .9, 1.6, 2.6])], 1)).marca(ouro=1), f.varre(f.redonda(6, .0025), st, escala=s_), id=5, gaiola=.002, peso=1.5)
    b.monta('tabuinhas', ('l-fechada', *[T(-.045 + dx, .0044 + i * .0092, -.020, dr) for i, (dx, dr) in enumerate(((0, .10), (.0015, .07), (-.001, .12)))]), ('l-cordao', T(-.045, .0, -.020, .10)), ('l-aberta', T(.078, .0044, .034, -.34)), ('l-estilo', T(.085, .0112, .040, .72)), anc=None, lod=90); b.perto['tabuinhas'] = [((0, .02, 0), .42, 18, 38), ((.07, .01, .03), .24, 0, 55)]
    # the box of the rolls
    R, H = .092, .215; pr = (('p', .0002, 0), ('p', R - .006, 0), ('r', R, .006, .4), ('p', R, H), ('p', R - .008, H), ('p', R - .008, .150), ('p', .0002, .150)); rp = lambda U, V, an, y: (np.where((y > .012) & (y < H - .004), -.0008 * (np.abs((an * 14 / TAU) % 1 - .5) > .475), 0) + .0022 * aneis(y, (.026, .042), (H - .040, H - .024)), dict(bronze=aneis(y, (.026, .042), (H - .040, H - .024)) * (U > -1), ouro=0 * y)); b.torno('r-caixa', pr, rp, 20, id=4, res=420, h=.0014, peso=.95, gaiola=.006)
    L_ = .250; r_ = .0165
    Pq, Cq = f.perfil(('p', r_, 0), ('p', r_, L_), ('p', r_ * .72, L_ + .0002), ('p', r_ * .70, L_ - .004), ('p', r_ * .40, L_ - .003), ('p', r_ * .38, L_ - .007), ('p', .0002, L_ - .006), h=.0012); b.poe('r-rolo', f.torno(Pq, 120, lambda U, V, an, y: (-.0006 * (np.abs(an - .5) < .03) * (y < L_ - .001), {})), f.torno_leve(np.array([[r_, 0], [r_, L_], [r_ * .4, L_ - .005], [.0002, L_ - .006]]), 9), id=12, gaiola=.004, peso=1.0)
    P2, C2 = f.perfil(('p', .0045, 0), ('p', .0045, .016), ('r', .0072, .022, .4), ('r', .0003, .030, .4), h=.0008); b.poe('r-botao', f.torno(P2, 60).marca(bronze=1), f.torno_leve(np.array([[.0045, 0], [.0072, .020], [.0003, .030]]), 7), id=10, gaiola=.003, peso=1.1)
    D = Des(.020, .060, 1600); D.cor(D.ret(0, 0, 1, 1), 'purp'); b.poe('r-fita', f.placa(.018, .055, 30, 90, lambda X, Y: (.0014 * np.sin(Y * 120), dict(purp=1 + 0 * X))), f.placa(.018, .055, 2, 2), id=7, gaiola=.003, peso=1.4)
    P3 = (('p', .0002, 0), ('p', R + .004, 0), ('p', R + .004, .026), ('r', R - .006, .034, .4), ('p', .020, .036), ('p', .016, .038), ('r', .020, .050, .4), ('r', .0004, .062, .4)); b.torno('r-tampa', P3, lambda U, V, an, y: (.0015 * aneis(y, (.006, .020)), dict(bronze=np.maximum(aneis(y, (.006, .020)), (y > .0372).astype(float)), ouro=0 * y)), 20, id=8, res=420, h=.0014, peso=.75, gaiola=.005)
    rol = []; bot = []; fit = []
    for i, (x, z) in enumerate([(0, 0)] + [(.050 * math.sin(a), .050 * math.cos(a)) for a in np.arange(7) * TAU / 7 + .3]):
        if i == 4: continue
        y = .020 + .030 * rng.uniform(0, 1) + (.030 if i == 0 else 0); gi = rng.uniform(0, TAU); M = T(x * .98, y, z * .98, gi) @ T(0, 0, 0, 0, x * 0 + .05 * rng.uniform(-1, 1), .05 * rng.uniform(-1, 1)); rol.append(M)
        if i % 2 == 0: bot.append(M @ T(0, L_ - .010, 0))
        else: fit.append(M @ T(0, L_ - .034, 0, math.atan2(x, z) - gi) @ T(0, 0, r_ + .0022))   # (the tag lies on its own roll, turned outward)
    b.monta('rolos', ('r-caixa', T(0, 0, 0)), ('r-rolo', *rol), ('r-botao', *bot), ('r-fita', *fit, *[M @ T(0, 0, 0, PI) for M in fit]), ('r-tampa', T(.150, R * .97 + .004, .030, .35) @ T(0, 0, 0, 0, 0, -q90 + .26) @ T(0, -.018, 0)), anc=None, lod=210); b.perto['rolos'] = [((.03, .2, 0), .5, 15, 30), ((0, .1, 0), .7, 40, 5)]


# ------------------------------ the cloths: let fall, not drawn (cai.py) ------------------------------
def _ondas(sx, tz, seed, passo_=.17, k=1.0):
    """How the cloth is let go: gathered across s, its ridges not all alike."""
    fz = np.random.default_rng(seed).uniform(0, TAU, 6); return k * np.sin(sx * TAU / passo_ + .9 * np.sin(sx * 7 + fz[0]) + .5 * np.sin(tz * 5 + fz[1]) + fz[2]) * (1 + .35 * np.sin(sx * 11 + fz[3]) + .25 * np.sin(tz * 6 + fz[4]))


def _solta(L, H, lugar, chao, seed, h=.012, franze=.80, passo_=.205, passos=330, **k):
    """A cloth L × H let go: lugar(a, t) → where its point a (across, already gathered) and t (down) begins."""
    nu, nv = int(L / h) + 1, int(H / h) + 1; s_, t_ = np.meshgrid(np.linspace(0, L, nu), np.linspace(0, H, nv), indexing='ij'); am = passo_ / TAU * 2 * math.sqrt(max(1 / franze - 1, 0)); P = lugar((s_ - L / 2) * franze, t_); P[..., 1] += .012 + am + am * _ondas(s_, t_, seed, passo_); return cai.solta(P, L / (nu - 1), H / (nv - 1), chao, passos=passos, voltas=14, atrito=.92, dobra=.03, **k)


def _colcha(x0, x1, yt, z0, z1, r):
    """The ruler's cover: purple, thrown over the bed — three broad folds across it —, down the open side in its own folds; gold woven in: a rose of eight and a small star by turns, a border of rounds."""
    W_ = x1 - x0 + .30; H = z1 - z0 + .10; fz = (.9, 2.1); nu, nv = int(W_ / .016) + 1, int(H / .016) + 1; s_, t_ = np.meshgrid(np.linspace(0, W_, nu), np.linspace(0, H, nv), indexing='ij'); k = (z1 - z0) / H; on = lambda q: np.exp(-((((t_ * k - .52 * s_ * .55) / .36) % 1 - .5) / .16) ** 2)
    P = np.stack([x0 + s_, yt + .012 + .060 * on(0) * passo(.02, .12, t_) + .022 * np.sin(t_ * 34 + s_ * 3 + fz[0]) * passo(x1 - x0 - .12, x1 - x0 + .06, s_), z0 + t_ * k + .010 * np.sin(s_ * 5) * passo(0, .1, t_)], -1); pr = (t_ < .03) & (s_ < x1 - x0 - r); P[pr, 1] = yt + .010; P[pr, 2] = z0 + t_[pr]
    fundo = lambda X, Z: .030 * np.exp(-((X + .28) / .26) ** 2 - ((Z - .22) / .42) ** 2) + .024 * np.exp(-((X - .28) / .24) ** 2 - ((Z - .15) / .40) ** 2)
    ch = cai.uniao(cai.bloco(((x0 + x1) / 2, yt - .11, (z0 + z1) / 2 - .10), ((x1 - x0) / 2, .110, (z1 - z0) / 2 + .10), r, fundo), cai.bloco((.0, .32, .0), (.603, .058, .94), .004)); S = cai.solta(P, W_ / (nu - 1), H / (nv - 1), ch, passos=300, voltas=14, atrito=.85, dobra=.03, preso=pr.astype(float))
    def cor(S_, Z):
        d = np.minimum(W_ - S_, H - Z); run = np.where(W_ - S_ <= H - Z, Z, S_); fx = np.clip(passo(.0045, .0030, np.abs(d - .014)) + passo(.0045, .0030, np.abs(d - .100)), 0, 1); ur = run % .072 - .036; Hh = np.maximum(passo(1.05, .95, np.hypot(ur / .0240, (d - .057) / .0240)) * passo(.40, .52, np.hypot(ur / .0240, (d - .057) / .0240)), passo(1.1, .9, np.hypot((np.abs(ur) - .036) / .0055, (d - .057) / .0055)))
        def flor(ox, oz, R, n, fo): gx, gz = (S_ - ox) / .17, (Z - oz) / .17; ex, ez = (gx - np.round(gx)) * .17, (gz - np.round(gz)) * .17; rr = np.hypot(ex, ez); an = np.arctan2(ex, ez); return rr, passo(.0009, -.0009, rr - R * (fo + (1 - fo) * np.abs(np.cos(an * n / 2)) ** .8))
        r1, f1 = flor(0, .06, .0270, 8, .45); f1 = f1 * passo(.0068, .0082, r1) + passo(.0050, .0040, r1); r2, f2 = flor(.085, .145, .0170, 4, .22); campo = d > .125; ou = np.maximum.reduce([fx, Hh, f1 * campo, f2 * campo]); return dict(ouro=np.clip(ou, 0, 1), purp=1 - np.clip(ou, 0, 1))
    return cai.pele(S, W_, H, 900, passo=.0023, esp=.006, relevo=lambda S_, Z: .0011 * cor(S_, Z)['ouro'] + .0006 * np.sin(S_ * 33 + 3 * np.sin(Z * 14)), mascaras=cor, verso=False, rede=(30, 26))


def berco(b):
    """The cradle, .50 × .90 on two rockers: at its ends a round board with the moon and her stars, laurel of bone down its sides; a mattress, a pillow, a small purple cover let fall over one edge."""
    import romano_festa as rf; HW, Hc, y0 = .235, .400, .075; TOP = lambda x: .245 + .155 * np.sqrt(np.clip(1 - (x / HW) ** 2, 0, 1)) ** .9
    D = Des(2 * HW, Hc, 1000); ny, nx = D.F.z.shape; X = ((np.arange(nx) + .5) / D.F.px)[None] - HW; Y = D.h - ((np.arange(ny) + .5) / D.F.py)[:, None]; de = np.minimum(np.minimum(HW - np.abs(X), TOP(X) - Y), Y); q = (de > .034).astype(np.float32)
    D.F.z -= .007 * f.passo(.030, .037, de); D.cor(q, 'porf'); fi = f.domo(.0026 - np.abs(de - .030), .0026); D.F.z += fi * .4; D.cor(passo(.1, .4, fi / .0026).astype(np.float32), 'ouro')
    cy = .245; lua = np.clip(D.m(lambda c, p: mo.disco(c, p, HW, cy, .058)) - D.m(lambda c, p: mo.disco(c, p, HW, cy + .026, .049)), 0, 1); D.poe(lua, .0060, 'marfim', .008)
    D.poe(D.m(lambda c, p: [mo.sol(c, p, HW + a, cy + e, r_, 6, 0, 0, .40, .8) for a, e, r_ in ((0, .036, .020), (.082, .040, .012), (-.082, .040, .012), (.050, .092, .009), (-.050, .092, .009))]), .0045, 'ouro', .003)
    for s_ in S2: D.poe(D.m(lambda c, p: mo.louro(c, p, [(HW + s_ * (.010 + .155 * k), .125 - .062 * math.sin(k * PI * .8) + .050 * k) for k in np.linspace(0, 1, 30)], .036)), .0050, 'marfim', .004, 'folha')
    def fundo(nx_, ny_, D_=None):
        xs = np.sin(np.linspace(-q90, q90, nx_ + 1)) * HW; X_, S_ = np.meshgrid(xs, np.linspace(0, 1, ny_ + 1), indexing='ij'); Y_ = S_ * TOP(X_); d, M = D_.le(X_, Y_ - Hc / 2) if D_ is not None else (0 * X_, {}); return f.grade(np.stack([X_, Y_, d], -1), uv=np.stack([X_, Y_], -1), A={k: v.ravel() for k, v in M.items()})
    b.poe('ber-tabua', fundo(int(.47 / .0014 / FINO), int(.40 / .0014 / FINO), D), fundo(12, 1), id=3, gaiola=.014, peso=1.15)
    cr = lambda n: np.array([(x, float(TOP(np.array(x))) + .003, 0) for x in np.sin(np.linspace(-q90, q90, n)) * HW]); ra = f.varre(f.redonda(20, .013, .017), cr(90), up=(0, 0, 1)); b.poe('ber-crista', ra, f.varre(f.redonda(6, .0135, .0175), cr(13), up=(0, 0, 1)), id=8, gaiola=.006, peso=.55)
    arc = lambda n: np.array([(x, .017 + .055 * (x / .27) ** 2, 0) for x in np.linspace(-.27, .27, n)]); b.poe('ber-arco', f.varre(f.redonda(20, .016, .018), arc(80), up=(0, 0, 1)), f.varre(f.redonda(6, .0165, .0185), arc(9), up=(0, 0, 1)), id=8, gaiola=.006, peso=.5)
    Ls, Hs = .800, .190; D = Des(Ls, Hs, 900); D.F.z -= .006 * D.F.secao(D.ret(.030, .028, Ls - .030, Hs - .030), 'chanfro', .008); D.cor(D.ret(.039, .037, Ls - .039, Hs - .039), 'porf'); D.filete(.040, .038, Ls - .040, Hs - .040, .0028, .0010, 'marfim')
    [D.poe(D.m(lambda c, p: mo.louro(c, p, [(Ls / 2 + s_ * (.036 + .30 * k), .094 + .024 * math.sin(k * PI * 1.6)) for k in np.linspace(0, 1, 40)], .036)), .0050, 'marfim', .004, 'folha') for s_ in S2]; bc.roseta(D, Ls / 2, .094, .027, 10, 'marfim', 'ouro', alto=.005)
    b.prancha('ber-lado', Ls, Hs, .022, {'Z': D}, r=.003, id=3, faces='YZz', passo=.0018, peso=.8)
    b.torno('ber-maca', (('p', .0002, 0), ('p', .012, 0), ('r', .021, .022, .5), ('p', .010, .042), ('p', .0002, .044)), lambda U, V, an, y: (.0016 * np.abs(np.sin(an * 6)), dict(bronze=1 + 0 * y)), 10, id=10, res=140, peso=.5)
    # what is laid in it
    A_, B_, ym = .205, .385, .150; Pm = np.concatenate([[[-.018, 0]], [[-.006 + .006 * math.sin(k * PI), .070 * k] for k in np.linspace(.05, .95, 26)], [[-.036 + .036 * math.cos(a), .066 + .036 * math.sin(a)] for a in np.linspace(0, q90 - .1, 20)]]); Cm = np.array([(-.014, .003), (0, .030), (-.002, .072), (-.036, .102)])
    tm = lambda X, Z: (.0024 * np.sin(X * 47 + 2 * np.sin(Z * 23)) * np.sin(Z * 39 + X * 9), dict(purp=0 * X)); dip = lambda X, Z: .016 * np.exp(-(X / .11) ** 2 - ((Z - .06) / .20) ** 2); dob = lambda V: V - np.stack([0 * V[:, 0], dip(V[:, 0], V[:, 2]) * passo(.02, .08, V[:, 1]), 0 * V[:, 0]], 1)
    b.poe('ber-colchao', rf.laje(A_, B_, .035, (150, 90, 12), Pm, tm, None, dob, baixo=False), rf.liso(rf.laje(A_, B_, .035, (5, 2, 1), Cm, None, None, dob, baixo=False), 80), id=7, gaiola=.018, peso=.6)
    ch = cai.uniao(cai.bloco((0, ym + .050, 0), (A_, .052, B_), .034, dip), cai.bloco((0, y0 + .105, 0), (.236, .100, .405), .004)); L, H = .62, .60; lug = lambda a_, t_: np.stack([.045 + a_ * .995 + (t_ - .3) * .06, ym + .150 + 0 * a_, -.110 + t_ * .995 - a_ * .05], -1); S = _solta(L, H, lug, ch, 33, h=.010, passo_=.15, passos=280)
    b.poe('ber-manta', *cai.pele(S, L, H, 620, passo=.0019, esp=.005, relevo=lambda s_, t_: .0007 * np.sin(s_ * 53 + 3 * np.sin(t_ * 19)) * np.sin(t_ * 27), mascaras=lambda s_, t_: (lambda o: dict(ouro=o, purp=1 - o))(_fios(s_, t_, L, H)), verso=False), id=7, gaiola=.013, peso=.95)
    pa, co_ = rf.coxim(.31, .19, .095, (130, 90), (6, 4), lambda x, z: .024 * np.exp(-(x / .07) ** 2 - ((z - .01) / .05) ** 2))
    for m in (pa[0], co_[0]): m.marca(ouro=0)
    on = [T(0, ym + .118, -.262, 0, .22)]; b.poe('ber-almofada', *pa, id=7, gaiola=.011, peso=.7)
    b.monta('berco', ('ber-tabua', T(0, y0, -.410), T(0, y0, -.424, PI), T(0, y0, .410, PI) @ DG(1, .82, 1), T(0, y0, .424) @ DG(1, .82, 1)), ('ber-crista', T(0, y0, -.417), T(0, y0, .417) @ DG(1, .82, 1)), ('ber-arco', T(0, 0, -.417), T(0, 0, .417)), ('ber-lado', T(.226, y0 + .110, 0, q90), T(-.226, y0 + .110, 0, -q90)), ('ber-maca', *[T(s_ * .228, y0 + .235, z) for s_ in S2 for z in (-.417, .417)]), ('ber-colchao', *[T(0, ym, 0) @ m for m in rf.TODOS4]), ('ber-manta', np.eye(4)), ('ber-almofada', *on), anc=dict(colchao=(0, .235, .02)))
    b.perto['berco'] = [((0, .28, 0), 1.2, 32, 22), ((0, .25, .2), 1.0, -25, 12)]


XCo, ACo, BCo = -.028, .955, .386   # (the couch's mattress, as romano_festa.py has it)
def _st(L, H): return lambda s_, t_: dict(s=s_, t=t_, ouro=_fios(s_, t_, L, H))
def _fios(s_, t_, L, H):
    """The gold of the cover of honour: two threads and a row of small roses at its hem, a thread down its sides."""
    d = H - t_; ur = s_ % .058 - .029; rr = np.hypot(ur, d - .075); an = np.arctan2(ur, d - .075); fl = passo(.0008, -.0008, rr - .0165 * (.5 + .5 * np.abs(np.cos(an * 3)))) * passo(.0036, .0050, rr) + passo(.0030, .0020, rr); la_ = np.minimum(s_, L - s_); return np.clip(fl + passo(.0036, .0024, np.abs(d - .040)) + passo(.0036, .0024, np.abs(d - .110)) + passo(.0030, .0018, np.abs(la_ - .016)) + passo(.0030, .0018, np.abs(d - .125)), 0, 1)


def mantas(b):
    """The covers thrown on the couches of the feast, each a cloth let fall from the seat's middle over its edge: the honour's purple with its gold, the others' the colour of the sea."""
    import romano_festa as rf; ch = cai.uniao(cai.bloco((XCo, .4355, 0), (ACo, .069, BCo), .046, rf.afunda), cai.bloco((0, .3525, 0), (1.024, .0375, .394), .003))
    for nome, L, H, x, g, seed, id_ in (('manta-honra', .92, .98, -.50, -.10, 4, 23), ('manta-leito', .80, .90, -.55, .13, 9, 22)):
        c, s1 = math.cos(g), math.sin(g); lug = lambda a, t_: np.stack([x + a * c + (t_ - .3) * s1, .515 + 0 * a, -.27 + t_ * c - a * s1], -1); S = _solta(L, H, lug, ch, seed); m = _st(L, H); mk = m if id_ == 23 else (lambda s_, t_: dict(m(s_, t_), ouro=0 * s_)); b.poe(nome + '-p', *cai.pele(S, L, H, 1050, passo=.0021, esp=.0055, relevo=lambda s_, t_: .0008 * np.sin(s_ * 41 + 3 * np.sin(t_ * 17)) * np.sin(t_ * 23), mascaras=mk), id=id_, gaiola=.016, peso=.80); b.monta(nome, (nome + '-p', np.eye(4)))
        b.perto[nome] = [((x, .4, .3), 1.3, 12, 18), ((x, .35, .4), .8, 50, 10)]


def _paineis(D, u0, y0, y1, n, pw, vao=.030):
    """n sunk fields of red stone in a row from u0, a thread of bone round each, in it a rose between two laurel sprays (a field taller than wide: a rose and the sprays standing)."""
    for i in range(n):
        a = u0 + i * (pw + vao); q = D.ret(a, y0, a + pw, y1); D.F.z -= .010 * D.F.secao(q, 'chanfro', .012); D.cor(D.ret(a + .012, y0 + .012, a + pw - .012, y1 - .012), 'porf'); D.filete(a + .012, y0 + .012, a + pw - .012, y1 - .012, .0036, .0014, 'marfim'); xm, ym = a + pw / 2, (y0 + y1) / 2; pe = y1 - y0 > pw; R_ = min(.036, min(pw, y1 - y0) * .24); bc.roseta(D, xm, ym, R_, 12, 'marfim', 'ouro', alto=.006)
        for s_ in S2:
            L_ = (max(pw, y1 - y0) / 2 - .040) - R_ - .012; lin = [(xm + s_ * (R_ + .014 + L_ * k), ym + .016 * math.sin(k * PI * 1.6) * (1 - .3 * k)) if not pe else (xm + .020 * math.sin(k * PI * 1.6) * (1 - .3 * k) * s_, ym + s_ * (R_ + .014 + L_ * k)) for k in np.linspace(0, 1, 60)]; D.poe(D.m(lambda c, p, lin=lin: mo.louro(c, p, lin, .044)), .0060, 'marfim', .005, 'folha')


def roupeiro(b):
    """A wardrobe of walnut, 1.10 × 1.80 × .50: two doors of two fields each between three slim posts, a cornice with the running wave in bone, a plinth."""
    b.prancha('g-soco', 1.06, .10, .47, None, r=.004, id=3, faces='xXYZ', passo=.006, peso=.35); W_, H_ = 1.04, 1.60; D = Des(W_, H_, 620)
    for x in (.026, W_ / 2, W_ - .026): q = D.ret(x - .020, .02, x + .020, H_ - .02); D.poe(q, .006, None, .003); D.filete(x - .013, .05, x + .013, H_ - .05, .0030, .0010, 'marfim')
    pw = (W_ / 2 - .052 - .060) ; [_paineis(D, u, y0, y1, 1, pw) for u in (.076, W_ / 2 + .050) for y0, y1 in ((.075, .62), (.70, H_ - .075))]
    for x in (W_ / 2 - .036, W_ / 2 + .036): bc.roseta(D, x, .66, .013, 8, 'ouro', 'ouro', alto=.010)
    b.prancha('g-corpo', W_, H_, .46, {'Z': D}, r=.004, id=3, faces='xXZ', passo=.0030, peso=.62); C = Des(1.10, .10, 700); n = 14; [C.img(rb_onda(), .012 + i * (1.076 / n), .030, 1.076 / n, .044, .0040, 'marfim') for i in range(n)]; C.filete(-.1, .010, 1.2, .090, .0036, .0014, 'marfim'); b.prancha('g-cornija', 1.10, .10, .50, {'Z': C}, r=.006, id=3, faces='xXyYZ', ch=.010, passo=.0030, peso=.6)
    b.monta('roupeiro', ('g-soco', T(0, .050, 0)), ('g-corpo', T(0, .90, -.004)), ('g-cornija', T(0, 1.75, 0)), anc=dict(apoio1=(0, 1.80, 0, .9, .34))); b.perto['roupeiro'] = [((0, 1.3, .2), 1.0, 14, 8)]


def arca_roupa(b):
    """The chest of the clothes, .90 × .55 × .50, of walnut: three fields before, one at each end, a lid a little rounded, four turned feet."""
    b.torno('h-pe', (('p', .001, 0), ('p', .024, 0), ('r', .030, .020, .3, 3), ('p', .016, .034), ('r', .034, .066, .4, 3), ('p', .034, .072)), None, 10, id=3, res=120, peso=.35); W_, H_ = .84, .40; pw = (W_ - .10 - .06) / 3; D = Des(W_, H_, 640); _paineis(D, .05, .05, H_ - .05, 3, pw); De = Des(.44, H_, 640); _paineis(De, .05, .05, H_ - .05, 1, .34)
    b.prancha('h-corpo', W_, H_, .44, {'Z': D}, r=.004, id=3, faces='yYZ', passo=.0028, peso=.62); b.chapa('h-lado', .44, H_, De, id=3, peso=.5); C = Des(.90, .055, 700); n = 14; [C.img(rb_onda(), .012 + i * (.876 / n), .012, .876 / n, .031, .0036, 'marfim') for i in range(n)]; C.filete(-.1, .004, 1.2, .051, .0030, .0012, 'marfim'); To = Des(.90, .50, 520); To.filete(.03, .03, .87, .47, .005, .0014, 'marfim'); To.filete(.05, .05, .85, .45, .0026, .0010, 'marfim'); bc.roseta(To, .45, .25, .050, 12, 'marfim', 'ouro', alto=.005); bc.roseta(C, .45, .0275, .020, 8, 'ouro', 'ouro', alto=.012)
    b.prancha('h-tampa', .90, .055, .50, {'Z': C, 'Y': To}, r=.006, id=3, faces='xXyYZ', ch=.012, passo=.0028, peso=.55); b.monta('arca-roupa', ('h-pe', *[T(x * .37, 0, z * .18) for x in S2 for z in S2]), ('h-corpo', T(0, .072 + H_ / 2, 0)), ('h-lado', *[T(s_ * W_ / 2, .072 + H_ / 2, 0, s_ * q90) for s_ in S2]), ('h-tampa', T(0, .5005, 0)), anc=dict(apoio1=(0, .528, 0, .78, .38))); b.perto['arca-roupa'] = [((0, .3, .2), .9, 24, 16)]


def banco_cama(b):
    """The family's bench along the wall, 2.10 long: a front of three panels of red stone in walnut, bone laid round them; a mattress that has taken the shape of who sits there, a cover that has slid over its edge, two cushions."""
    import romano_festa as rf; W_, Dp = 2.10, .85; b.prancha('n-soco', W_, .060, Dp - .05, None, r=.006, id=1, faces='xXYZ', ch=.006, passo=.004, peso=.35); D = Des(W_ - .03, .225, 800); pw = (W_ - .03 - .16) / 3
    _paineis(D, .05, .034, .191, 3, pw)
    for i in range(4): bc.roseta(D, .035 + i * (pw + .03) if i else .025, .1125, .014, 8, 'marfim', 'ouro', alto=.004)
    b.prancha('n-frente', W_ - .03, .225, .04, {'Z': D}, r=.003, id=3, faces='Z', passo=.0020, peso=1.0); De = Des(Dp - .07, .225, 700); De.F.z -= .010 * De.F.secao(De.ret(.05, .034, Dp - .12, .191), 'chanfro', .012); De.cor(De.ret(.062, .046, Dp - .132, .179), 'porf'); De.filete(.062, .046, Dp - .132, .179, .0036, .0014, 'marfim'); bc.roseta(De, (Dp - .07) / 2, .1125, .036, 12, 'marfim', 'ouro', alto=.006); b.chapa('n-lado', Dp - .07, .225, De, id=3, peso=.6)
    L_ = W_; D = Des(L_, .050, 900); [D.img(rb_onda(), .010 + i * (L_ - .02) / 26, .009, (L_ - .02) / 26, .032, .0036, 'marfim') for i in range(26)]; D.filete(-.1, .003, L_ + .1, .047, .0028, .0012, 'marfim'); b.prancha('n-barra', L_, .050, Dp, {'Z': D}, r=.004, id=3, faces='xXYZ', passo=.0022, peso=.8)
    ym = .335; A_, B_ = 1.022, .400; dip = lambda X, Z: .034 * np.exp(-((np.abs(X) - .42) / .22) ** 2 - ((Z - .03) / .20) ** 2); Pm = np.concatenate([[[-.018, 0]], [[-.018 + .018 * math.sin(a), .018 - .018 * math.cos(a)] for a in np.linspace(.2, q90, 10)], [[.008 * math.sin(k * PI), .018 + .058 * k] for k in np.linspace(.05, .95, 40)], [[-.044 + .044 * math.cos(a), .076 + .044 * math.sin(a)] for a in np.linspace(0, q90 - .1, 24)]]); Cm = np.array([(-.014, .003), (0, .018), (.008, .047), (0, .076), (-.013, .107), (-.044, .120)])
    def lm(S_, V, Y): c = f.domo(.0046 - np.abs(Y - .018), .0046) + f.domo(.0046 - np.abs(Y - .080), .0046); return c * .0055 + (1 - passo(0, .5, c)) * .0016 * np.abs(np.sin(S_ * 190 + 3 * np.sin(S_ * 41) + 5 * np.sin(Y * 40))), dict(escuro=0 * S_, bronze=0 * S_, s=S_, t=passo(.08, .3, c))
    def tm(X, Z): q = np.minimum(A_ - X, B_ - Z); k = passo(.012, .06, q); lx = np.abs(((X / .128) + .5) % 1 - .5) * .128; lz = np.abs((Z / .115 + .5) % 1 - .5) * .115; return k * (.0045 * np.sin(PI * lx / .128) - .0068 * np.exp(-(np.hypot(lx, lz) / .020) ** 2) + .0014 * np.sin(X * 61 + 2 * np.sin(Z * 29)) * np.sin(Z * 47 + X * 11)), dict(s=X, t=0 * X)
    dob = lambda V: V - np.stack([0 * V[:, 0], dip(V[:, 0], V[:, 2]) * passo(.02, .10, V[:, 1]), 0 * V[:, 0]], 1); n = (560, 240, 24) if FINO == 1 else (300, 140, 12); a = rf.laje(A_, B_, .045, n, Pm, tm, lm, dob, baixo=False); l = rf.liso(rf.laje(A_, B_, .045, (8, 3, 1), Cm, None, None, dob, baixo=False), 80); b.poe('n-colchao', a, l, id=20, gaiola=.022, peso=.75)
    ch = cai.uniao(cai.bloco((0, ym + .060, 0), (A_, .060, B_), .044, dip), cai.bloco((0, .30, 0), (W_ / 2, .036, Dp / 2), .003), cai.bloco((0, .15, 0), (W_ / 2 - .015, .115, .400), .003)); L, H = .86, .92; lug = lambda a_, t_: np.stack([.36 + a_ * .995 + (t_ - .3) * .10, ym + .135 + 0 * a_, -.24 + t_ * .995 - a_ * .10], -1); S = _solta(L, H, lug, ch, 21); b.poe('n-manta', *cai.pele(S, L, H, 1000, passo=.0021, esp=.0055, relevo=lambda s_, t_: .0008 * np.sin(s_ * 41 + 3 * np.sin(t_ * 17)) * np.sin(t_ * 23), mascaras=lambda s_, t_: dict(s=s_, t=t_), verso=False), id=21, gaiola=.016, peso=.80)
    ap = lambda x, z: .040 * np.exp(-((x + .03) / .10) ** 2 - ((z - .02) / .07) ** 2); pa, co_ = rf.coxim(.50, .34, .16, (210, 150), (8, 6), ap); on = [T(-.74, ym + .185, -.225, .10, .95), T(-.60, ym + .150, .02, -.45, .06) @ np.diag([.84, .9, .84, 1.0])]
    for m in (pa[0], co_[0]): m.marca(ouro=0)
    b.poe('n-almofada', *pa, id=24, gaiola=.017, peso=.9); b.poe('n-almofada-corda', *co_, id=25, gaiola=.0035, peso=.6)
    b.monta('banco-cama', ('n-soco', T(0, .030, -.01)), ('n-frente', T(0, .172, .380)), ('n-lado', *[T(s_ * (W_ / 2 - .015), .172, 0, s_ * q90) for s_ in S2]), ('n-barra', T(0, .310, 0)), ('n-colchao', *[T(0, ym, 0) @ m for m in rf.TODOS4]), ('n-manta', np.eye(4)), ('n-almofada', *on), ('n-almofada-corda', *on), anc=dict(assento1=(-.42, .43, .03), assento2=(.42, .43, .03)))
    b.perto['banco-cama'] = [((.36, .35, .3), 1.4, 14, 16), ((-.7, .45, 0), 1.0, -20, 24)]


def _panos(T_, k):
    """The wools of the lived rooms: bands woven across, each cloth in the metres of its own weaving (the masks s, t)."""
    _afrescos(T_, k)
    if k == 0: return
    import romano_festa as rf; s_, t_ = T_['s'], T_['t']; g = lambda *n: T_.id(*n); fx = rf.faixas; ou = T_['ouro']; x = np.abs(T_.P[..., 0])
    fa = []
    for c0, cor in ((.128, '#7d2f22'), (.384, '#3f5148'), (.640, '#7d2f22'), (.896, '#3f5148')): fa += [(c0 - .036, c0 + .036, cor), (c0 - .050, c0 - .044, '#b0803c'), (c0 + .044, c0 + .050, '#b0803c')]
    k_ = g(20); rf.la(T_, fx(T_, x, fa, '#d3c19a'), k_, .0026, 31); rf.la(T_, '#7d2f22', k_ * (t_ > .5) * (T_.NO[..., 1] < .7), .0016, 33)
    d = .92 - t_; rf.la(T_, fx(T_, d, [(.030, .042, '#d9b565'), (.052, .110, '#2f4640'), (.120, .132, '#d9b565'), (.30, .33, '#d9b565'), (.34, .43, '#2f4640'), (.44, .47, '#d9b565')], '#8c3524'), g(21), .0026, 41)
    dente = lambda d, s, a, b, p: ((d > a) & (d < b) & (np.abs((s / p) % 1 - .5) * 2 < (d - a) / (b - a)))[..., None]
    d = .90 - t_; c = fx(T_, d, [(.028, .038, '#e0c68c'), (.100, .110, '#e0c68c'), (.125, .150, '#a8472e'), (.30, .31, '#e0c68c'), (.325, .385, '#a8472e'), (.40, .41, '#e0c68c')], '#2f5a5c'); c = np.where(dente(d, s_, .044, .094, .046), t.lin('#e0c68c'), c).astype(np.float32); rf.la(T_, c, g(22), .0026, 43)
    rf.la(T_, C_['purpura'], g(23) * (1 - ou), .0024, 45); az = np.abs(T_.P[..., 0]); rf.la(T_, fx(T_, az, [(.10, .112, '#e0c68c'), (.120, .165, '#8c3524'), (.173, .185, '#e0c68c')], '#b98a3c'), g(24), .0024, 47); rf.la(T_, '#e0c68c', g(25), .0016, 49)


# ------------------------------ the chamber: the bed, the shrine ------------------------------
def cama(b):
    """The high bed: 1.40 × 1.95, the mattress at .52 — walnut and bone; at its head a carved board with a vine in every scroll and the moon among stars; a side board, bronze at every end, a step to climb by."""
    import romano as ro
    xL, xR, zH, zF = -.675, .600, -.945, .950; XC = (xL + xR) / 2
    # the legs, turned: bells and rings of bronze
    P = (('p', .0002, 0), ('p', .024, 0), ('r', .036, .016, .4), ('r', .026, .034, .4), ('p', .020, .038), ('c', .034, .090, .12), ('p', .040, .094), ('r', .040, .110, .5), ('p', .026, .114), ('s', .042, .190, .10), ('p', .045, .193), ('p', .045, .206), ('p', .030, .210), ('r', .038, .240, .3), ('p', .030, .262))
    def rp(U, V, an, y): w_ = np.clip((y - .118) / .068, 0, 1); q = np.abs((an * 8 / TAU) % 1 - .5) * 2; la = np.sqrt(np.clip(1 - np.clip((w_ - .35) / .65, 0, 1) ** 2, 0, 1)); L1 = f.domo(np.maximum(la * .92 - q, 0), .4) * ((y > .118) & (y < .186)); return L1 * .0045, dict(bronze=np.maximum(aneis(y, (-.01, .036), (.092, .1125), (.192, .208)), 0), marfim=passo(.08, .25, L1))
    b.torno('b-perna', P, rp, 13, id=4, res=320, peso=.85, gaiola=.008)
    # the rails, a wave of bone between two threads
    def longa(L, h, n): D = Des(L, h, 900); D.filete(.010, .014, L - .010, h - .014, .0032, .0010, 'marfim'); [D.img(rb_onda(), .020 + i * (L - .040) / n, .030, (L - .040) / n, h - .060, .0045, 'marfim') for i in range(n)]; return D
    b.prancha('b-pe', xR - xL, .115, .040, {'Z': longa(xR - xL, .115, 9)}, r=.003, id=3, faces='xXyYZ', passo=.0020, peso=.75); b.prancha('b-longa', .040, .115, zF - zH - .02, {'X': longa(zF - zH - .02, .115, 16)}, r=.003, id=8, faces='XyY', passo=.0024, peso=.60)
    # the headboard: the outline of a couch's end — two scrolls low at the sides, a round rise in the middle
    W_, h0, Hm = 1.340, .375, .790; HW = W_ / 2; TOP = lambda x: .455 + .100 * passo(.60, .40, np.abs(x)) + np.sqrt(np.clip(.260 ** 2 - x ** 2, 0, 1)) * .80 * (np.abs(x) < .260) * 1.0
    TOP2 = lambda x: np.maximum(.500 + .050 * np.cos(np.clip(np.abs(x) / HW, 0, 1) * PI), .555 + .205 * np.sqrt(np.clip(1 - (x / .285) ** 2, 0, 1)) * (np.abs(x) < .285) - 1.0 * (np.abs(x) >= .285))
    D = Des(W_, Hm, 800); ny, nx = D.F.z.shape; X = ((np.arange(nx) + .5) / D.F.px)[None] - HW; Y = D.h - ((np.arange(ny) + .5) / D.F.py)[:, None]; de = np.minimum(np.minimum(HW - np.abs(X), TOP2(X) - Y), Y + .05)
    q = ((de > .050) & (Y > .190)).astype(np.float32); D.F.z -= .009 * f.passo(.046, .054, de) * f.passo(.186, .194, Y); D.cor(q, 'porf'); fi = f.domo(.0032 - np.abs(np.where(Y > .190, np.minimum(de - .044, Y - .184), 1)), .0032); D.F.z += fi * .4; D.cor(passo(.1, .4, fi / .0032).astype(np.float32), 'ouro')
    # the vine: the hall's own scroll, cut in bone, one half to each hand
    vw, vh = 1.180, .262; R_ = des_('rinceau', lambda: ro.rinceau(vw, vh, .0010)); R_ = R_[0] if isinstance(R_, tuple) else R_; I = np.clip(R_ / max(R_.max(), 1e-6), 0, 1); D.img(I, HW - vw / 2, .206, vw, vh, .0130, 'marfim', corte=.05, so=(de > .056))
    # above it, the moon that rises between two poppies, and her stars
    cy = .628; D.poe(D.m(lambda c, p: mo.disco(c, p, HW, cy, .092)), .0120, 'bronze', .020); D.poe(np.clip(D.m(lambda c, p: mo.disco(c, p, HW, cy, .092)) - D.m(lambda c, p: mo.disco(c, p, HW, cy, .082)), 0, 1), .0050, 'ouro', .004)
    lua = np.clip(D.m(lambda c, p: mo.disco(c, p, HW, cy - .004, .054)) - D.m(lambda c, p: mo.disco(c, p, HW, cy + .022, .046)), 0, 1); D.poe(lua, .0070, 'ouro', .009); D.poe(D.m(lambda c, p: [mo.sol(c, p, HW + a, cy + e, r, 6, 0, 0, .40, .8) for a, e, r in ((0, .024, .017), (.040, .048, .010), (-.040, .048, .010))]), .0050, 'ouro', .003)
    for s_ in S2: D.poe(D.m(lambda c, p: mo.louro(c, p, [(HW + s_ * (.112 + .085 * k), cy - .006 - .085 * k ** 1.6) for k in np.linspace(0, 1, 20)], .040)), .0065, 'marfim', .005, 'folha')
    D.F.z -= .0060 * D.F.secao(D.ret(.050, .040, W_ - .050, .160), 'chanfro', .010); D.filete(.060, .050, W_ - .060, .150, .0035, .0012, 'marfim')
    def espelho(nx_, ny_, det, D_=None):
        xs = np.linspace(-HW, HW, nx_ + 1) if det else np.array([-HW, -.45, -.286, -.2849, -.245, -.17, -.09, 0, .09, .17, .245, .2849, .286, .45, HW]); X_, S_ = np.meshgrid(xs, np.linspace(0, 1, ny_ + 1), indexing='ij'); Y_ = S_ * TOP2(X_); d, M = D_.le(X_, Y_ - Hm / 2) if D_ is not None else (0 * X_, {}); return f.grade(np.stack([X_, Y_, d], -1), uv=np.stack([X_, Y_], -1), A={k: v.ravel() for k, v in M.items()})
    b.poe('b-espelho', espelho(int(W_ / .0018 / FINO), int(Hm / .0018 / FINO), True, D), espelho(0, 1, False), id=3, gaiola=.018, peso=1.15)
    D = Des(W_, Hm, 500); q = ((de > .060) & (Y > .100)).astype(np.float32); q = nd.zoom(q, (D.F.z.shape[0] / q.shape[0], D.F.z.shape[1] / q.shape[1]), order=1); D.F.z -= .006 * D.F.secao(q, 'chanfro', .010); b.poe('b-dorso', espelho(int(W_ / .004 / FINO), int(Hm / .004 / FINO), True, D), espelho(0, 1, False), id=3, gaiola=.008, peso=.28)
    xs = lambda n: np.concatenate([np.linspace(-HW - .004, -.286, n), np.linspace(-.284, .284, 2 * n + 1), np.linspace(.286, HW + .004, n)]); cr = lambda n: (lambda x: np.stack([x, TOP2(np.clip(x, -HW, HW)) + .004, 0 * x], 1))(xs(n)); ra = f.varre(f.redonda(22, .017, .024), cr(int(120)), up=(0, 0, 1)).marca(marfim=0); b.poe('b-crista', ra, f.varre(f.redonda(6, .018, .025), cr(4), up=(0, 0, 1)), id=3, gaiola=.007, peso=.55)
    # the bronze at every end: a scroll's eye with its rosette, a cup of leaves over a post
    De = Des(.10, .10, 1300); De.cor(De.ret(0, 0, 1, 1), 'bronze'); bc.roseta(De, .05, .05, .040, 10, 'ouro', 'ouro', alto=.006); De.poe(De.m(lambda c, p: c.drawCircle(.05, .05, .0445, traco(.005))), .005, 'bronze', .003); disco(b, 'b-olho', .048, De, .014, 20, 2, id=10, peso=.9)
    b.torno('b-tambor', (('p', .048, 0), ('p', .048, .052)), lambda U, V, an, y: (.0014 * np.abs(np.sin(an * 10)), dict(bronze=1 + 0 * y)), 20, id=10, res=300, peso=.4)
    b.prancha('b-poste', .062, .790, .058, None, r=.005, ch=.0, id=4, faces='xXyYzZ', passo=.004, peso=.35)
    # the side board, half as high, its end a bronze scroll
    Ls = 1.76; D = Des(Ls, .300, 800); D.F.z -= 0
    for i in range(3): x0 = .030 + i * (Ls - .030) / 3; x1 = x0 + (Ls - .030) / 3 - .030; q = D.ret(x0, .040, x1, .262); D.F.z -= .008 * D.F.secao(q, 'chanfro', .010); D.cor(D.ret(x0 + .010, .050, x1 - .010, .252), 'porf'); D.filete(x0 + .010, .050, x1 - .010, .252, .0032, .0012, 'marfim'); xm = (x0 + x1) / 2; [D.poe(D.m(lambda c, p: mo.louro(c, p, [(xm + s_ * (.040 + (x1 - x0 - .150) / 2 * k), .151 + .034 * math.sin(k * PI * 1.5) * (1 - .3 * k)) for k in np.linspace(0, 1, 60)], .046)), .0060, 'marfim', .005, 'folha') for s_ in S2]; bc.roseta(D, xm, .151, .032, 10, 'marfim', 'ouro', alto=.005)
    b.prancha('b-lado', .034, .300, Ls, {'X': D, 'x': D}, r=.003, id=8, faces='xXyYzZ', passo=.0024, peso=.62)
    # the step, tucked under the open side
    D = Des(.80, .150, 800); D.F.z -= .006 * D.F.secao(D.ret(.075, .035, .725, .120), 'chanfro', .008); D.filete(.085, .045, .715, .110, .0030, .0012, 'marfim'); [D.poe(D.m(lambda c, p: mo.louro(c, p, [(.40 + s_ * (.03 + .24 * k), .077) for k in np.linspace(0, 1, 30)], .036)), .0040, 'marfim', .004, 'folha') for s_ in S2]; bc.roseta(D, .40, .077, .022, 8, 'marfim', 'ouro', alto=.004)
    b.prancha('b-degrau', .240, .026, .820, None, r=.005, id=8, ch=.006, faces='xXyYzZ', passo=.004, peso=.5); b.prancha('b-espelhinho', .024, .150, .80, {'X': D, 'x': D}, r=.002, id=8, faces='xX', passo=.0020, peso=.6); b.prancha('b-cabeco', .210, .150, .024, None, r=.002, id=3, faces='zZ', passo=.004, peso=.35)
    # the bedding: the mattress under a purple cover; it falls over the open side and the foot; at the head the sheet turned back, two pillows
    x0, x1 = xL + .028, xR + .010; r = .060; Lx = x1 - x0; Ztop0, Zend = zH + .045, zF - .043; yt = .520; cai = .200; pl = Lx - r; arc = r * PI / 2; Sm = pl + arc + cai; ZD = -.330; rng = np.random.default_rng(5); fz = rng.uniform(0, TAU, 9)
    def pano(sx, sz, det, extra=0.0):
        S, Z = np.meshgrid(sx, sz, indexing='ij'); a = np.clip((S - pl) / r, 0, PI / 2); dq = np.maximum(S - pl - arc, 0); X_ = x0 + np.minimum(S, pl) + r * np.sin(a) * (S > pl); mid = np.sin(np.clip(S / pl, 0, 1) * PI); Y_ = yt - .022 + .024 * mid ** .5 - .020 * np.exp(-((S - .40) / .22) ** 2 - ((Z + .1) / .45) ** 2) - r * (1 - np.cos(a)) - dq
        on = (.55 * np.sin(Z * 17.5 + fz[0] + .8 * np.sin(Z * 4 + fz[1])) + .45 * np.sin(Z * 29 + fz[2] + 1.1 * np.sin(Z * 6 + fz[3]))) * np.clip(dq / .16, 0, 1) ** .8; X_ = X_ + on * .0140 + .006 * np.clip(dq / .1, 0, 1); Y_ = Y_ + .007 * on * np.clip(dq / .12, 0, 1); fim = np.clip((Z - (Zend - .075)) / .075, 0, 1); Y_ = Y_ - .070 * (1 - np.sqrt(np.clip(1 - fim ** 2, 0, 1)))
        if det: k = np.clip((pl - S) / .1, 0, 1) * np.clip(S / .05, 0, 1); Y_ = Y_ + (.0040 * np.sin(S * 19 + 2.2 * np.sin(Z * 5 + fz[4]) + Z * 9) * np.sin(Z * 7 + S * 4 + fz[5]) + .0026 * np.sin(Z * 33 + 3 * np.sin(S * 8 + fz[6]))) * k; dv = np.exp(-(((Z * .9 + S * .45 - .15 + .02 * np.sin(S * 9)) % .47 - .235) / .016) ** 2); Y_ = Y_ + dv * .0045 * k
        n = np.clip((S - pl) / r, 0, PI / 2); return X_ + np.sin(n) * extra, Y_ + np.cos(n) * extra, Z, S
    def cor(S, Z):
        dq = Sm - S; dz = Zend - .012 - Z; d = np.minimum(dq, dz); lado = dq <= dz; run = np.where(lado, Z, S); fx = f.passo(.0045, .0025, np.abs(d - .014)) + f.passo(.0045, .0025, np.abs(d - .104)); fx = np.clip(fx, 0, 1); ur = run % .066 - .033; H = np.maximum(f.passo(1.06, .94, np.hypot(ur / .0215, (d - .059) / .0150)), f.passo(1.1, .9, np.hypot((np.abs(ur) - .033) / .0045, (d - .059) / .0045))); gx, gz = S / .165, Z / .165; rr = np.hypot(gx - np.round(gx), gz - np.round(gz)) * .165; an = np.arctan2(gx - np.round(gx), gz - np.round(gz)); ro_ = f.passo(.0010, -.0010, rr - .0130 * (.72 + .28 * np.cos(an * 6))) * (d > .135); ou = np.maximum.reduce([fx, H, ro_]); return dict(ouro=ou.ravel(), purp=(1 - ou).ravel())
    def malha(sx, sz, det, extra=0.0, c_=None): X_, Y_, Z, S = pano(sx, sz, det, extra); G = np.stack([X_, Y_, Z], -1); m = f.grade(G, vira=True, uv=np.stack([S, -Z], -1), A=c_(S, Z) if det and c_ else None); return m if m.normais()[:, 1].mean() > 0 else f.Malha(m.V, m.F[:, ::-1], m.A, m.uv)
    ln = lambda a, c, p: np.linspace(a, c, int((c - a) / p / FINO)); leS = np.array([0, .10, .55, pl, pl + arc / 2, pl + arc, pl + arc + .09, Sm]); leZ = np.concatenate([np.linspace(ZD - .008, Zend - .075, 17), [Zend - .035, Zend - .010, Zend]]); b.poe('b-colcha', *_colcha(x0, x1, yt, ZD - .008, Zend, r), id=7, gaiola=.022, peso=.95)
    cl = lambda S, Z: dict(purp=(f.passo(.0060, .0040, np.abs(Z - ZD + .030)) + f.passo(.0028, .0014, np.abs(Z - ZD + .044))).clip(0, 1).ravel()); lz = np.linspace(Ztop0, ZD - .17, 6); b.poe('b-lencol', malha(ln(0, Sm - .01, .0040), ln(Ztop0, ZD - .17, .0040), True, 0, None), malha(np.append(leS[:-1], Sm - .01), lz, False), id=7, gaiola=.014, peso=.36)
    def virada(sx, sz, det): t_ = lambda Z: np.clip((Z - (ZD - .180)) / .186, 0, 1); S, Z = np.meshgrid(sx, sz, indexing='ij'); e = .010 + .010 * np.sqrt(np.clip(1 - (2 * t_(Z) - 1) ** 6, 0, 1)) + (.0030 * np.sin(S * 26 + 3 * np.sin(Z * 14 + S * 5)) if det else 0) * np.sin(t_(Z) * PI); X_, Y_, Z, S = pano(sx, sz, det, e); m = f.grade(np.stack([X_, Y_, Z], -1), vira=True, uv=np.stack([S, -Z], -1), A=cl(S, Z) if det else None); return m if m.normais()[:, 1].mean() > 0 else f.Malha(m.V, m.F[:, ::-1], m.A, m.uv)
    vz = np.array([ZD - .180, ZD - .172, ZD - .150, ZD - .08, ZD - .020, ZD + .002, ZD + .006]); b.poe('b-virada', virada(ln(0, Sm - .015, .0030), ln(ZD - .180, ZD + .006, .0026), True), virada(np.sort(np.concatenate([leS[:-1], [.20, .30, .42, .75, Sm - .015]])), vz, False), id=7, gaiola=.020, peso=.55)
    rb._almofada(b.poe, 'b-travesseiro', .540, .330, .165, .215, 26); mk = b['b-travesseiro'].alta; mk.marca(purp=(mk.A['ouro'] < .5).astype(float))
    XB = XC + .01; Mt = [T(XB + s_ * .295, yt + .062, zH + .245, s_ * .05, .38) for s_ in S2]; yr = .262
    b.monta('cama-casal', ('b-perna', *[T(x, 0, z) for x in (xL + .035, xR - .040) for z in (zH + .035, zF - .045)]), ('b-pe', T(XC, yr + .0575, zF - .022), T(XC, yr + .175, zF - .022), T(XC, yr + .0575, zH + .024, PI)), ('b-longa', T(xR - .020, yr + .0575, .0)), ('b-espelho', T(XC + .0, h0, zH + .030) @ DG(.955, 1, 1)), ('b-dorso', T(XC, h0, zH, PI) @ DG(.955, 1, 1)), ('b-crista', T(XC, h0, zH + .015) @ DG(.955, 1, 1)),
            ('b-tambor', *[T(XC + s_ * .625, h0 + .455, zH - .012, 0, q90) for s_ in S2]), ('b-olho', *[T(XC + s_ * .625, h0 + .455, zH + .040) for s_ in S2], *[T(XC + s_ * .625, h0 + .455, zH - .012, PI) for s_ in S2]), ('b-lado', T(xL + .016, .400 + .15, zH + .03 + Ls / 2)), ('b-tambor', T(xL - .010, .700, zH + .03 + Ls, 0, 0, -q90)), ('b-olho', T(xL + .042, .700, zH + .03 + Ls, q90), T(xL - .010, .700, zH + .03 + Ls, -q90)),
            ('b-colcha', np.eye(4)), ('b-lencol', np.eye(4)), ('b-virada', np.eye(4)), ('b-travesseiro', *Mt), ('b-travesseiro-corda', *Mt), ('b-degrau', T(.580, .163, .05)), ('b-espelhinho', T(.672, .075, .05), T(.500, .075, .05)), ('b-cabeco', T(.585, .075, .05 + .388), T(.585, .075, .05 - .388)), anc=dict(apoio1=(round(XC, 3), yt + .005, .30, 1.0, .9)))
    b.perto['cama-casal'] = [((XC, .85, zH), 1.35, 10, 6), ((.2, .55, -.55), 1.3, 40, 32), ((.6, .25, .1), 1.4, 62, 12), ((xL, .6, .7), 1.2, -40, 14), ((XC, .75, zH), 1.7, 190, 6)]


_PINT = {}
def lararo():
    """The shrine's fresco, .62 × .60: two dancing guardians in short tunics lift their drinking horns; between them the house's own spirit, veiled, pours from a dish at a little altar; garlands above. Our drawing."""
    if 'lar' in _PINT: return _PINT['lar']
    import cortejo as co, figura as fg, gente as ge; from relevo import figuras, lin, hexa
    F = Folha(.62, .60, 1240 / FINO, 2, em_x=False, seed=31, cor='#e9dcc0', asp=.75); nua = F.c.copy(); PI_ = lambda q, cor, k=.9: F.pinta(q, cor, k, .75, 0); m = lambda fn: F.mascara(fn)
    PI_(m(lambda c, p: mo.ret(c, p, 0, 0, .62, .072)), '#a9793f', .85); q = np.clip(1 - m(lambda c, p: mo.ret(c, p, .022, .022, .598, .578)), 0, 1); PI_(q, '#7d2a22', .95); q = np.clip(m(lambda c, p: mo.ret(c, p, .028, .028, .592, .572)) - m(lambda c, p: mo.ret(c, p, .0315, .0315, .5885, .5685)), 0, 1); PI_(q, '#c99a45', .9); nua = F.c.copy()
    PAN = dict(co.TINTAS, ouro='#d9ac55', panos=dict(marfim=('#f3ead6', .85), rubro=('#8a2f2a', .95), mar=('#4e7480', .95), ocre=('#cc9a48', .95), rosa=('#c48a70', .9), verde=('#6f8a58', .95), purp=('#5a1f3c', .95)))
    # (dancing: one leg back, the horn high in the outer hand; the two are one drawing and its mirror, their colours apart)
    danca = dict(shRp=-2.70, elR=.75, shLp=.30, elL=.95, hipL=-.42, knL=.62, hipR=.38, knR=.55, lean=.05, neck=.12, grip=1, gripL=1); quieto = dict(shRp=-.95, elR=.65, shLp=-.35, elL=1.20, neck=-.04, grip=1, gripL=1)
    Fs = figuras([dict(id='l', gente='idle', t=.3, sp=0, fem=0, chao=0, pose=danca), dict(id='g', gente='idle', t=.6, sp=0, fem=0, chao=0, pose=quieto)], os.path.join(A.DIR if hasattr(A, 'DIR') else os.path.dirname(A.em('x')), 'g-lar')); C = fg.Cena(F, nua); e = .212; chao = .064
    for s_, k, g in ((-1, 'l', dict(cor='rubro', cor3='verde', cinto='ocre', capa='mar', pelo='castanho', cab=dict(cabelo='crespo', fita=1))), (1, 'l', dict(cor='mar', cor3='ocre', cinto='ocre', capa='rubro', pelo='castanho', cab=dict(cabelo='crespo', fita=1))), (0, 'g', dict(cor='marfim', cor3='marfim', pelo='preto', cab=dict(cabelo='curto', barba=.35, veu=1) if False else dict(cabelo='curto', barba=.35, fita=1)))):
        vs = [co.T_(ate=.50, seed=4, manga=.36), co.K_(vento=.10, comp=.42, largo=.30, seed=5)] if s_ else [co.T_(ate=.92, seed=5), co.M_(seed=3)]; ee = e * (1.0 if s_ else 1.10); x = .310 + s_ * .172; vira = s_ > 0
        V, J = ge.vulto(Fs[k], F.px * ee, vs, (0, 0), 0., 1., 'tres', vira); y = chao - V.y0 * ee - .02 * ee; C.por(V, x, y, ee, .030, .005, co._roupa(g, PAN)); c = J['cab']; C.cabeca(ge.poe_camadas(ge.cabeca(**dict(g['cab'], seed=7 + s_)), x + c[0] * ee, y + c[1] * ee, c[2], ee * 1.14, vira), co._cara(g, PAN), ee); mk = m
        for hn in (('punhoE', 'punhoD') if not s_ else ('punhoD',)):
            hx, hy = x + J[hn][0] * ee, y + J[hn][1] * ee
            if s_: P_ = mo.bez((hx - s_ * .030, hy + .020), (hx - s_ * .012, hy - .006), (hx + s_ * .020, hy - .002), (hx + s_ * .026, hy + .040), 24); q = mk(lambda c, p: c.drawPath(mo.fita(P_, [.003, .010, .020]), p)); F.poe(q, .008, 'redondo', .006, 'soma'); PI_(q, '#e9cf9a', .95); PI_(mk(lambda c, p: mo.oval(c, p, hx + s_ * .026, hy + .042, .0115, .0045)), '#7d3b24', .9)
            else: q = mk(lambda c, p: mo.oval(c, p, hx, hy + .004, .022, .0065)); F.poe(q, .008, 'redondo', .004, 'soma'); PI_(q, '#d9ac55', .95)
    # the altar before the spirit, its little fire; garlands above, rose petals falling
    ax = .258; q = m(lambda c, p: [mo.ret(c, p, ax - .024, chao, ax + .024, chao + .010), mo.ret(c, p, ax - .018, chao, ax + .018, chao + .078), mo.ret(c, p, ax - .025, chao + .070, ax + .025, chao + .082)]); F.poe(q, .010, 'redondo', .006, 'soma'); PI_(q, '#d8cbb2', .95); PI_(m(lambda c, p: mo.ret(c, p, ax - .011, chao + .020, ax + .011, chao + .060)), '#8a2f2a', .85)
    for k_, cr in ((1., '#c8512a'), (.62, '#e8a13c')): PI_(m(lambda c, p: [c.drawPath(mo.fita(mo.bez((ax + dx, chao + .080), (ax + dx * 1.8, chao + .080 + .015 * k_), (ax + dx * .2, chao + .080 + .028 * k_), (ax + dx * .6 + .004, chao + .080 + .044 * k_), 14), [.014 * k_, .010 * k_, .001]), p) for dx in (-.008, 0, .008)]), cr, .95)
    for a, c_ in ((.040, .222), (.222, .398), (.398, .580)):
        L_ = [(a + (c_ - a) * t_, .566 - .034 * math.sin(PI * t_)) for t_ in np.linspace(0, 1, 40)]; q = m(lambda c, p: mo.louro(c, p, L_, .022, .0085)); F.poe(q, .004, 'folha', .003, 'soma'); PI_(q, '#5c7440', .95); q = m(lambda c, p: [mo.disco(c, p, *L_[i], .0058) for i in range(5, 37, 6)]); F.poe(q, .005, 'redondo', .005, 'soma'); PI_(q, '#a3392c', .95)
        PI_(m(lambda c, p: [c.drawPath(mo.fita(mo.curva([(a_, .566), (a_ + .005, .545), (a_ - .004, .525), (a_ + .003, .508)], 8), [.007, .005, .008, .002]), p) for a_ in (a, c_)]), '#7d2a22', .9)
    rng = np.random.default_rng(3); PI_(m(lambda c, p: [mo.oval(c, p, rng.uniform(.05, .57), rng.uniform(.10, .50), .0042, .0026, rng.uniform(0, 3)) for _ in range(34)]) * (F.z < .002), '#b5483a', .75)
    fu = F.fundos(.006); F.c *= (1 - .45 * fu)[..., None]; F.z *= .10; a, n, o = F.assa(); _PINT['lar'] = np.asarray(a, np.float32) if np.asarray(a).dtype != np.uint8 else np.asarray(a, np.float32) / 255; return _PINT['lar']


def serpentes():
    """The front of the chest, .74 × .42: two crested garden serpents come through the grass to an altar laid with figs, a pine cone and eggs."""
    if 'ser' in _PINT: return _PINT['ser']
    W_, H_ = .74, .42; F = Folha(W_, H_, 1100 / FINO, 2, em_x=False, seed=33, cor='#e9dcc0', asp=.75); m = lambda fn: F.mascara(fn); PI_ = lambda q, cor, k=.9: F.pinta(q, cor, k, .75, 0); PI_(np.clip(1 - m(lambda c, p: mo.ret(c, p, .020, .020, W_ - .020, H_ - .020)), 0, 1), '#7d2a22', .95); PI_(np.clip(m(lambda c, p: mo.ret(c, p, .026, .026, W_ - .026, H_ - .026)) - m(lambda c, p: mo.ret(c, p, .0295, .0295, W_ - .0295, H_ - .0295)), 0, 1), '#c99a45', .9); PI_(m(lambda c, p: mo.ret(c, p, .0295, .0295, W_ - .0295, .068)), '#8c8a4a', .75); c0 = W_ / 2; rng = np.random.default_rng(8)
    def mato(): 
        for cr in ('#4f6b3f', '#6f8a4c', '#8a9a58'): PI_(m(lambda c, p: [c.drawPath(mo.fita(mo.bez((x, .040), (x + d * .3, .075), (x + d * .8, .10 + h * .5), (x + d, .06 + h), 10), [.007, .006, .001]), p) for x, d, h in zip(rng.uniform(.04, W_ - .04, 34), rng.uniform(-.03, .03, 34), rng.uniform(.03, .11, 34))]), cr, .85)
    mato(); q = m(lambda c, p: [mo.ret(c, p, c0 - .058, .046, c0 + .058, .066), mo.ret(c, p, c0 - .044, .046, c0 + .044, .208), mo.ret(c, p, c0 - .062, .200, c0 + .062, .222)]); F.poe(q, .014, 'redondo', .010, 'soma'); PI_(q, '#ddd0b6', .97); PI_(m(lambda c, p: mo.ret(c, p, c0 - .030, .084, c0 + .030, .184)), '#8a2f2a', .9); PI_(m(lambda c, p: mo.roseta(c, p, c0, .134, .024, 8)), '#d9ac55', .95)
    for x, y, a, b_, cr in ((-.036, .238, .015, .016, '#5c3350'), (.036, .238, .015, .016, '#5c3350'), (-.013, .236, .012, .015, '#efe3c6'), (.013, .236, .012, .015, '#efe3c6'), (0, .264, .016, .026, '#8a5a34')): q = m(lambda c, p: mo.oval(c, p, c0 + x, y, a, b_)); F.poe(q, .012, 'redondo', .012, 'soma'); PI_(q, cr, .97)
    for s_ in S2:
        L_ = mo.curva([(c0 + s_ * .330, .070), (c0 + s_ * .295, .135), (c0 + s_ * .245, .090), (c0 + s_ * .195, .060), (c0 + s_ * .155, .125), (c0 + s_ * .195, .205), (c0 + s_ * .185, .275), (c0 + s_ * .130, .300), (c0 + s_ * .078, .278)], 16); q = m(lambda c, p: c.drawPath(mo.fita(L_, [.003, .016, .024, .030, .032, .030, .026, .022, .020, .010]), p)); F.poe(q, .020, 'redondo', .014, 'max'); PI_(q, '#4d6b4a' if s_ < 0 else '#86602f', .97); d = F.dist(q, teto=.02)
        q2 = m(lambda c, p: c.drawPath(mo.fita(np.asarray(L_) + [0, -.004], [.001, .005, .009, .011, .011, .010, .008, .006, .004]), p)) * q; PI_(q2, '#d9b45f', .85); PI_(m(lambda c, p: [mo.oval(c, p, *L_[i], .0036, .0060, i * .4) for i in range(8, len(L_) - 14, 4)]) * q, '#2c3f2e' if s_ < 0 else '#4f3216', .8)
        hx, hy = L_[-1]; q = m(lambda c, p: mo.oval(c, p, hx + s_ * .004, hy + .002, .020, .0125, s_ * .35)); F.poe(q, .024, 'redondo', .012, 'max'); PI_(q, '#4d6b4a' if s_ < 0 else '#86602f', .97); PI_(m(lambda c, p: mo.disco(c, p, hx + s_ * .002, hy + .006, .0030)), '#f0e4c8', 1); PI_(m(lambda c, p: mo.disco(c, p, hx + s_ * .001, hy + .006, .0016)), '#1a120c', 1)
        PI_(m(lambda c, p: [c.drawPath(mo.fita(mo.bez((hx + s_ * (.010 + .007 * i), hy + .012), (hx + s_ * (.012 + .007 * i), hy + .024), (hx + s_ * (.017 + .007 * i), hy + .030), (hx + s_ * (.022 + .007 * i), hy + .032 - .003 * i), 8), [.006, .005, .001]), p) for i in range(3)]), '#a3392c', .97); PI_(m(lambda c, p: [c.drawPath(mo.fita([(hx - s_ * .014, hy - .004), (hx - s_ * .028, hy - .008 + k)], [.0022, .0008]), p) for k in (.004, -.005)]), '#a3392c', .97)
    mato(); fu = F.fundos(.006); F.c *= (1 - .45 * fu)[..., None]; F.z *= .10; a, n, o = F.assa(); _PINT['ser'] = np.asarray(a, np.float32) if np.asarray(a).dtype != np.uint8 else np.asarray(a, np.float32) / 255; return _PINT['ser']


def oratorio(b):
    """The household's shrine: .9 × .45 × 1.5 — on a chest painted with two serpents a small temple of white marble and gold; within, painted on its wall, the two dancing guardians and the spirit of the house."""
    yB = .600; zc = -.0; a_, l_ = volta(.90, .450, (('p', 0, 0), ('p', 0, .040), ('r', -.014, .060, .3), ('p', -.016, .062), ('c', -.030, .080, .25), ('p', -.032, .086)), faces=(0, 1, 3), h=.0016 * FINO, passo_=.004, retas=((1, 1), (3, 0))); b.poe('o-soco', a_, l_, id=1, gaiola=.006, peso=.65)
    a_, l_ = volta(.90, .450, (('p', -.040, 0), ('p', -.040, .008), ('r', -.014, .034, .18, 3), ('p', -.012, .038), ('p', 0, .040), ('p', 0, .058), ('p', -.004, .062)), faces=(0, 1, 3), h=.0012 * FINO, passo_=.0016 * FINO, retas=((1, 1), (3, 0)), rel=ovado(0, .010, .034, .0050, .030)); b.poe('o-gola', a_, l_, id=1, gaiola=.007, peso=.8)
    h1 = yB - .062 - .086; b.chapa('o-frente', .820, h1, None, id=1, peso=.10); D = Des(.820, h1, 700); D.cor(D.ret(0, 0, 1, 1), None); b.chapa('o-pintura', .820, h1, D, id=14, peso=1.10, passo=.003); D = Des(.370, h1, 800); D.F.z -= .006 * D.F.secao(D.ret(.050, .050, .320, h1 - .050), 'chanfro', .010); D.cor(D.ret(.062, .062, .308, h1 - .062), 'porf'); D.filete(.062, .062, .308, h1 - .062, .0035, .0012, 'ouro'); D.img(PALM(9), .110, h1 / 2 - .075, .150, .150, .0045, 'ouro'); b.chapa('o-lado', .370, h1, D, id=1, peso=.7, passo=.0020)
    b.chapa('o-mesa', .890, .440, None, id=1, peso=.35, passo=.006)
    # the little temple: a step, two fluted columns, the side walls, the painted back
    yP = yB + .034; yC = 1.265; hC = yC - yP; b.prancha('o-degrau', .800, .034, .360, None, r=.004, id=1, faces='xXYZ', passo=.003, peso=.5)
    P = (('p', .040, 0), ('p', .040, .012), ('r', .038, .026, .5), ('p', .031, .029), ('r', .033, .040, .5), ('p', .0285, .044), ('c', .0235, hC - .104, .012), ('p', .030, hC - .100), ('r', .030, hC - .090, .5), ('c', .044, hC - .020, .30), ('p', .044, hC - .010))
    def rc(U, V, an, y):
        q = np.abs((an * 16 / TAU) % 1 - .5) * 2; fl = -.0024 * np.sqrt(np.clip(1 - (q / .80) ** 2, 0, 1)) * f.passo(.050, .056, y) * f.passo(hC - .112, hC - .118, y); w_ = np.clip((y - hC + .088) / .066, 0, 1); q2 = np.abs((an * 8 / TAU) % 1 - .5) * 2; la = np.sqrt(np.clip(1 - np.clip((w_ - .3) / .7, 0, 1) ** 2, 0, 1)); L1 = f.domo(np.maximum(la * .95 - q2, 0), .4) * (y > hC - .088) * (y < hC - .022); q3 = np.abs((an * 8 / TAU + .5) % 1 - .5) * 2; w3 = np.clip(w_ / .55, 0, 1); L2 = f.domo(np.maximum(np.sqrt(np.clip(1 - w3 ** 2, 0, 1)) * .8 - q3, 0), .4) * (y > hC - .088) * (w_ < .55)
        return fl + np.maximum(L1 * .006, L2 * .0075), dict(ouro=np.maximum(aneis(y, (hC - .101, hC - .0895)), passo(.55, .8, np.maximum(L1, L2)) * .0 + aneis(y, (.0285, .0415))), porf=0 * y)
    b.torno('o-coluna', P, rc, 24, id=1, res=520, peso=1.0, gaiola=.008); b.prancha('o-abaco', .096, .014, .096, None, r=.003, id=1, faces='xXyzZ', passo=.003, peso=.6)
    b.prancha('o-parede', .034, hC, .280, None, r=.003, id=1, faces='xXZ', passo=.004, peso=.55); D = Des(.660, hC, 600); b.chapa('o-nicho', .660, hC, D, id=13, peso=1.45, passo=.003); b.chapa('o-costas', .760, .815, None, id=1, peso=.10, passo=.01); b.chapa('o-costas2', .82, h1 + .10, None, id=1, peso=.08, passo=.01)
    D = Des(.740, .060, 1000); D.filete(-.1, .004, 2, .010, .003, .0014, 'ouro'); D.cor(D.ret(-.1, .016, 2, .052), 'porf'); D.discos([(.037 + i * .0740, .034) for i in range(10)], .0115, .0050, 'ouro'); D.poe(D.m(lambda c, p: [c.drawPath(mo.via([(.074 * i, .034 + .010), (.074 * i + .017, .034), (.074 * i, .034 - .010), (.074 * i - .017, .034)], True), p) for i in range(11)]), .0025, 'marfim', .004); b.prancha('o-arquitrave', .740, .060, .330, {'Z': D}, r=.002, id=1, faces='xXyZ', passo=.0018, peso=.95)
    a_, l_ = volta(.740, .330, (('p', 0, 0), ('p', .004, .002), ('p', .004, .010), ('r', .026, .028, .2, 3), ('p', .030, .030), ('p', .030, .040), ('p', .026, .044)), faces=(0, 1, 3), h=.0011 * FINO, passo_=.0016 * FINO, retas=((1, 1), (3, 0)), rel=ovado(0, .009, .029, .0042, .025)); b.poe('o-cornija', a_, l_, id=1, gaiola=.006, peso=.9)
    Lf, Hf = .800, .118; D = Des(Lf, Hf, 1200); tri_ = lambda e, g: D.m(lambda c, p: c.drawPath(mo.via([(e, g), (Lf - e, g), (Lf / 2, Hf - g * 1.05)], True), p)); q = tri_(.080, .016); D.F.z -= .006 * D.F.secao(q, 'chanfro', .006); D.cor(q, 'porf'); D.poe(np.clip(tri_(.062, .0125) - q, 0, 1), .0016, 'ouro', .002)
    for s_ in S2: D.poe(D.m(lambda c, p: mo.louro(c, p, [(Lf / 2 + s_ * .028 * math.sin(a), .049 - .028 * math.cos(a)) for a in np.linspace(.15, 2.9, 30)], .017)), .0045, 'ouro', .003, 'folha'); D.poe(D.m(lambda c, p: c.drawPath(mo.fita(mo.curva([(Lf / 2 + s_ * .034, .036), (Lf / 2 + s_ * .080, .048), (Lf / 2 + s_ * .13, .030), (Lf / 2 + s_ * .20, .034), (Lf / 2 + s_ * .26, .022)], 10), [.004, .012, .008, .010, .002]), p)), .0050, 'marfim', .004)
    def frontao(det, D_): nx, ny = (int(Lf / .0016 / FINO), int(Hf / .0016 / FINO)) if det else (3, 2); X_, S_ = np.meshgrid(np.linspace(0, Lf, nx), np.linspace(0, 1, ny), indexing='ij'); Y_ = S_ * Hf * (1 - np.abs(X_ / (Lf / 2) - 1)); d, M = D_.le(X_ - Lf / 2, Y_ - Hf / 2) if D_ is not None else (0 * X_, {}); return f.grade(np.stack([X_ - Lf / 2, Y_, d], -1), uv=np.stack([X_, Y_], -1), A={k: v.ravel() for k, v in M.items()})
    b.poe('o-frontao', frontao(True, D), frontao(False, None), id=1, gaiola=.008, peso=1.1); inc = math.atan2(Hf, Lf / 2); Lr = math.hypot(Hf, Lf / 2) + .004; b.prancha('o-rampa', Lr, .016, .350, None, r=.003, ch=.0, id=1, faces='xXyYzZ', passo=.004, peso=.35); palma_(b, 'o-palma', .066, .068, 7, .010, 26, peso=1.1)
    yT = yC + .014 + .060 + .044; k_ = np.eye(4)
    b.monta('oratorio', ('o-soco', T(0, 0, 0)), ('o-gola', T(0, yB - .062, 0)), ('o-pintura', T(0, .086 + h1 / 2, .186)), ('o-lado', *[T(s_ * .410, .086 + h1 / 2, 0, s_ * q90) for s_ in S2]), ('o-mesa', T(0, yB, 0, 0, -q90)), ('o-degrau', T(0, yB + .017, -.030)), ('o-coluna', *[T(s_ * .322, yP, .100) for s_ in S2]), ('o-abaco', *[T(s_ * .322, yC + .007, .100) for s_ in S2]), ('o-parede', *[T(s_ * .347, yP + hC / 2, -.075) for s_ in S2]), ('o-nicho', T(0, yP + hC / 2, -.190)), ('o-costas', T(0, .982, -.216, PI)), ('o-costas2', T(0, .3, -.200, PI)), ('o-arquitrave', T(0, yC + .044, -.030)), ('o-cornija', T(0, yC + .074, -.030)), ('o-frontao', T(0, yT, .150)), ('o-frontao', T(0, yT, -.205, PI)), ('o-rampa', *[T(s_ * Lf / 4, yT + Hf / 2 + .004, -.030, 0, 0, -s_ * inc) for s_ in S2]),
            ('o-palma', T(0, yT + Hf - .012, .135), *[T(s_ * .372, yT + .000, .135) @ DG(.8, .8, 1) for s_ in S2]), anc=dict(apoio1=(0, round(yB, 3), .185, .70, .06), apoio2=(0, round(yP, 3), -.03, .54, .20), nicho1=(0, round(yP, 3), -.05, .60, round(hC, 3), .26)))
    b.perto['oratorio'] = [((0, .95, -.1), .85, 0, 2), ((0, .32, .2), .9, 0, 4), ((.25, 1.35, .1), .7, 28, 8), ((.3, .9, 0), 1.3, 62, 10)]


def _afrescos(T_, k):
    """The two paintings laid on their walls by where each point stands."""
    if k: return
    for i, fn, w, h in ((13, lararo, .660, 1.265 - .634), (14, serpentes, .820, .600 - .062 - .086)):
        g = T_.id(i)
        if g.max() < .5: continue
        a = fn(); X = T_.P[..., 0] / w + .5; Y = T_.P[..., 1] / h + .5; c = np.stack([nd.map_coordinates(a[..., j], [(1 - Y) * a.shape[0] - .5, X * a.shape[1] - .5], order=1, mode='nearest') for j in range(3)], -1); n = t.ruido(T_.P, .010, 3, 3); T_.poe((t.lin(c) * (1 + .10 * (n[..., None] - .5)), .72 + .1 * n, 0.0, (n - .5) * .0002), g)


# ------------------------------ the strong door ------------------------------
@feito
def porta(tam=0):
    """The treasury's strong door, 1.2 × 2.6 m, the hinge at x = 0, all of it on +z: walnut boards bound in iron plates and rows of rivets; above, the eagle over his wreath; the lock's plate with the ring in it, two bars, bands crossed below."""
    from grego_fora import pano_, longe, mapas, leves; from grego_porta import tabua; from relevo import ruido, lin, hexa, borra; import romano_plano as rp
    L, H = 1.2, 2.6; RAPIDO = bool(bc.TAM) and bc.TAM < 1024; Hp = 512 if RAPIDO else 1024; Wp = Hp // 2; Wd = int(Hp * L / H); FE, FEC, BR, BRC, OU = '#3f3c3b', '#5d5957', '#87592f', '#b27d43', '#e9b45e'; F = Folha(L, H, Hp / H, 1 if RAPIDO else 3, em_x=False, W=Wd, H=Hp, seed=71, cor='#4a2b1a', asp=.50)
    R = lambda *b: F.mascara(lambda c, p: mo.ret(c, p, *b)); ds = lambda pts, r: F.mascara(lambda c, p: [mo.disco(c, p, x, y, r) for x, y in pts]); oc = lambda q, al, l, cor, asp=.42, jeito='redondo', met=1: (F.poe(q, al, jeito, l, 'soma'), F.pinta(q, cor, 1, asp, met)); F.z += .020; gr_ = 0; xs = np.linspace(0, L, 8)
    for i in range(7): gr_ = gr_ + tabua(F, R(xs[i], 0, xs[i + 1], H), False, 41 + i * 3, ('#5e3822', '#4d2c1a', '#573320')[i % 3])
    F.z += gr_
    for x in xs[1:-1]: F.cava(R(x - .0030, 0, x + .0030, H), .006, 'redondo', .003)
    n2 = ruido(F.ny, F.nx, .06 * F.px, 72, 4, wx=False, wy=False); n3 = ruido(F.ny, F.nx, .012 * F.px, 73, 3, wx=False, wy=False); yy = ((F.ny - .5 - np.arange(F.ny)) / F.py)[:, None]; xx = ((np.arange(F.nx) + .5) / F.px)[None]
    # the iron: a frame, a band at the lock's height, a narrower one above; hammered, a drawn line within every edge
    aro = np.clip(R(0, 0, .115, H) + R(L - .115, 0, L, H) + R(0, 0, L, .130) + R(0, H - .115, L, H) + R(0, .985, L, 1.265), 0, 1); F.z = np.where(aro > .5, .020, F.z); oc(aro, .010, .005, FE, .50, 'chanfro'); F.z += (n2 * .0014 + n3 * .0006) * aro; F.c *= (1 + n2 * .30 * aro)[..., None]; d = F.dist(aro, teto=.05); li = np.exp(-((d - .018) / .0028) ** 2) * aro; F.z -= li * .0032; F.c *= (1 - .35 * li)[..., None]
    q = np.clip(R(.115 - .009, .130 - .009, L - .106, .985 + .009) - R(.115, .130, L - .115, .985), 0, 1) + np.clip(R(.106, 1.256, L - .106, H - .106) - R(.115, 1.265, L - .115, H - .115), 0, 1); oc(q, .006, .004, BRC, .36)   # (a thread of bronze round both fields)
    al = [(x, y) for x in (.0575, L - .0575) for y in np.concatenate([np.linspace(.215, .900, 8), np.linspace(1.350, 2.400, 12)])] + [(x, y) for y in (.065, H - .0575) for x in np.linspace(.0575, L - .0575, 12)] + [(x, y) for y in (1.022, 1.228) for x in np.linspace(.0575, L - .0575, 12)]; q = ds(al, .0205); F.z = np.where(q > .5, .029, F.z); oc(q, .022, .0205, FEC, .40); oc(ds(al, .0075), .003, .0075, BRC, .32)
    # below: iron straps crossed in lozenges, a boss of bronze where they meet
    x0, x1, y0, y1 = .115, L - .115, .130, .985; nx, ny = 3, 3; px, py = (x1 - x0) / nx, (y1 - y0) / ny; campo = R(x0 + .002, y0 + .002, x1 - .002, y1 - .002)
    def tl(c, p): p.setStyle(p.Style.kStroke_Style); p.setStrokeWidth(.036); [c.drawLine(float(x0 + k * px), float(y0), float(x0 + (k + s_ * ny) * px), float(y1), p) for k in range(-3, 7) for s_ in S2]
    q = F.mascara(tl) * campo; F.z = np.where(q > .5, .020, F.z); oc(q, .0085, .004, FE, .48, 'chanfro'); F.c *= (1 + n2 * .28 * q)[..., None]; no = [(x0 + k * px, y0 + j * py) for k in range(nx + 1) for j in range(ny + 1)] + [(x0 + (k + .5) * px, y0 + (j + .5) * py) for k in range(nx) for j in range(ny)]; no = [(x, y) for x, y in no if x0 + .03 < x < x1 - .03 and y0 + .03 < y < y1 - .03]
    q = F.mascara(lambda c, p: [mo.roseta(c, p, x, y, .046, 8) for x, y in no]); oc(q, .010, .010, BRC, .36, 'folha'); oc(ds(no, .015), .012, .015, OU, .30)
    # above: a shield of bronze, a wreath of laurel, the eagle in it with open wings; a rosette in each corner
    cx, cy, RR = .600, 1.875, .392; Dd = np.hypot(xx - cx, yy - cy); q = (Dd < RR).astype(np.float32); F.z = np.where(q > .5, .022 + .010 * np.sqrt(np.clip(1 - (Dd / RR) ** 2, 0, 1)), F.z); F.pinta(q, BR, 1, .42, 1); F.c *= (1 + n2 * .26 * q)[..., None]; an = lambda r, w: np.sqrt(np.clip(1 - ((Dd - r) / w) ** 2, 0, 1))
    for r_, w_, a_, c_ in ((RR - .014, .014, .016, BRC), (.300, .0050, .006, OU)): k = an(r_, w_); F.z += k * a_; F.pinta((k > .15).astype(np.float32), c_, 1, .34, 1)
    q = F.mascara(lambda c, p: [mo.louro(c, p, [(cx + s_ * .340 * math.sin(a), cy - .340 * math.cos(a)) for a in np.linspace(.10, 3.02, 90)], .066) for s_ in S2]); oc(q, .012, .007, OU, .32, 'folha'); q = ds([(cx, cy - .340)], .030); oc(q, .012, .014, BRC, .34); c1 = F.c.copy()
    z0 = F.z.copy(); rp.talha(F); rp.aguia(F, cx, cy - .172, .352, base=.034); fora = Dd > RR; q = ((F.z > z0 + .002) & (Dd < RR) & (F.c.mean(-1) > 0)).astype(np.float32); lu = F.c.mean(-1); ga = (F.c[..., 0] > 1.9 * F.c[..., 2]) & (lu > .5); F.pinta(q * (1 - ga), '#c98f4a', 1, .33, 1)   # (the eagle in pale bronze over the dark)
    for a in (45, 135, 225, 315): x, y = cx + .455 * math.cos(math.radians(a)), cy + .545 * math.sin(math.radians(a)); q = F.mascara(lambda c, p: mo.roseta(c, p, x, y, .052, 8)); oc(q, .011, .010, BRC, .36, 'folha'); oc(ds([(x, y)], .017), .013, .017, OU, .30)
    # the bars, round, drawn through their staples
    for y in (1.125, 2.360):
        q = R(.040, y - .029, L - .040, y + .029) * (1 if y < 2 else fora); F.z = np.where(q > .5, np.maximum(.036 + .026 * np.sqrt(np.clip(1 - ((yy - y) / .029) ** 2, 0, 1)), F.z), F.z); F.pinta(q, FEC, 1, .38, 1); F.c *= (1 + n3 * .22 * q)[..., None]
        q = np.clip(R(.040, y - .034, .066, y + .034) + R(L - .066, y - .034, L - .040, y + .034), 0, 1); F.z = np.where(q > .5, .040, F.z); oc(q, .026, .016, BRC, .34)
        for x in (.235, .965): q = R(x - .030, y - .058, x + .030, y + .058); F.z = np.where(q > .5, .034 + .036 * np.sqrt(np.clip(1 - ((yy - y) / .044) ** 2, 0, 1)), F.z); F.pinta(q, FE, 1, .42, 1); oc(ds([(x, y + s_ * .050) for s_ in S2], .0070), .006, .0070, BRC, .34)
    # the lock: a plate of bronze over the bar, its keyhole, the ring that draws the leaf
    kx, ky = .820, 1.125; q = R(kx - .095, ky - .125, kx + .095, ky + .125); F.z = np.where(q > .5, .064, F.z); oc(q, .008, .005, BR, .38, 'chanfro'); q = np.clip(R(kx - .083, ky - .113, kx + .083, ky + .113) - R(kx - .077, ky - .107, kx + .077, ky + .107), 0, 1); oc(q, .003, .003, OU, .30); oc(ds([(kx + a * .068, ky + c_ * .098) for a in S2 for c_ in S2], .0085), .006, .0085, OU, .3); q = F.mascara(lambda c, p: c.drawCircle(kx, ky + .040, .036, traco(.010))); oc(q, .006, .005, OU, .30); q = np.clip(ds([(kx, ky + .046)], .0105) + R(kx - .0050, ky + .012, kx + .0050, ky + .046), 0, 1); F.z = np.where(q > .5, .050, F.z); F.pinta(q, '#0e0a08', 1, .8, 0)
    an_ = np.hypot(xx - kx, yy - (ky - .062)); k = np.sqrt(np.clip(1 - ((an_ - .046) / .0085) ** 2, 0, 1)); F.z = np.where(k > .05, np.maximum(.078 + .016 * k, F.z), F.z); F.pinta((k > .12).astype(np.float32), OU, 1, .30, 1); q = ds([(kx, ky - .016)], .015); F.z = np.where(q > .5, .078, F.z); oc(q, .018, .015, BRC, .32)
    F.z = np.where((F.z > .050) & (np.hypot(xx - kx, yy - ky) > .16), .050 + .022 * np.tanh((F.z - .050) / .045), F.z)   # (no relief of the leaf beyond seven centimetres; the ring, ten)
    fu = F.fundos(.016); F.c *= (1 - .58 * fu)[..., None]; F.r = np.clip(F.r + fu * .25, .05, 1); qu = F.quinas(.005) * .45; F.c = F.c + (np.minimum(F.c * 1.6, 1) - F.c) * qu[..., None]; fer = ruido(F.ny, F.nx, .03 * F.px, 81, 4, wx=False, wy=False); F.pinta(np.clip(fu * 1.2 - .75 + fer * .25, 0, .35) * aro, '#6b3a1e', .7)   # (rust where the damp sits)
    mp = mapas(F, .008); uv = (.5 / Wp, .5 / Hp, (Wd - .5) / Wp, 1 - .5 / Hp); near = pano_(F, .008, .014, uv, None, 2950, meio=False); mp = [np.concatenate([q, np.repeat(q[:, -1:], Wp - Wd, 1)], 1) for q in mp]
    A.guarda('porta', {'porta-forte': dict(t=leves(*mp, .5, 1.2))}, {'folha-tesouro': dict(lods=[near, longe(near, 700)], anc=None, set='porta-forte')}); pickle.dump({'folha-tesouro': [((.6, 1.85, .05), 1.2, 18, 0), ((.7, 1.1, .05), .8, -20, 6), ((.6, .6, .05), 1.2, 16, 10)]}, open(A.em('porta.perto'), 'wb')); print('porta-forte: z de %.3f a %.3f' % (near[0][:, 2].min(), near[0][:, 2].max()), [len(near[3])], flush=True)


# ------------------------------ sculpt, bake, paint ------------------------------
def lenhos_(T_):
    """The palace's dark wood, its grain along each piece (as the inner doors': '#5e3520')."""
    for i, e in ((3, (1, 0, 0)), (4, (0, 1, 0)), (8, (0, 0, 1))): T_.poe(t.madeira(T_, e, '#6b3d23', '#27120a', .0105, .36), T_.id(i))


# (what is laid on a bed is a model of its own in the bed's place: the recipe gives it the colour of what the people really weave)
ROUPA = {'cama-casal': ('cama-roupa', ('b-col', 'b-lencol', 'b-virada', 'b-travesseiro')), 'banco-cama': ('banco-roupa', ('n-colchao', 'n-manta', 'n-almofada')), 'berco': ('berco-roupa', ('ber-colchao', 'ber-manta', 'ber-almofada'))}
def separa(r):
    M = {}; anc = dict(r[3])
    for k, ps in r[0].items():
        if k not in ROUPA: M[k] = ps; continue
        nome, ini = ROUPA[k]; M[k] = [p for p in ps if not p.nome.startswith(ini)]; M[nome] = [p for p in ps if p.nome.startswith(ini)]; anc[nome] = ({}, None)
    return (M,) + tuple(r[1:3]) + (anc,) + tuple(r[4:])


def pinta(set_, r, extra=None):
    T_ = t.Tela(r[1], r[2]); um = np.ones_like(T_.P); ou, mf, po, se, br, es, pu = (T_[k] for k in MASC); g = lambda *k: T_.id(*k)
    so = lambda fn, m=1.0: T_.poe(fn(), m) if np.max(m) > .002 else None   # (a stone nobody has in this picture is not cut)
    if set_ == 'camara': z = T_.P[..., 2]; le = (z > -.512) & (z < -.341) & (g(7) > .5); fio = np.maximum(passo(.0062, .0040, np.abs(z + .360)), passo(.0030, .0014, np.abs(z + .374))); pu = np.where(le, fio, pu)   # (the sheet turned back keeps its own two threads: the dye of the cover under it came through)
    so(lambda: t.marmore(T_, '#e3dccf', '#7f766b', .34, .55, .30, .6)); lenhos_(T_)
    so(lambda: t.marmore(T_, C_['pavonazzetto'], '#6d4a63', .30, .75, .22, .2, s=3, fino=.07), g(2)); so(lambda: t.marmore(T_, C_['amarelo'], '#8a4a24', .16, .6, .24, .3, s=5), g(11)); so(lambda: t.marfim(T_), g(6)); so(lambda: t.pano(T_, '#d9cbb0', fio=.0016), g(7))
    so(lambda: t.pano(T_, C_['purpura'], fio=.0016), g(7) * T_.sob(pu, ou)); so(lambda: t.ferro(T_, rug=.46), g(9))
    so(lambda: t.marmore(T_, C_['porfiro'], '#b98f80', .035, .25, .26, .1, s=7), T_.sob(po, ou, mf) * (g(7) < .5)); so(lambda: t.marmore(T_, C_['serpentina'], '#93b08f', .04, .45, .24, .1, s=9), T_.sob(se, ou, mf))
    so(lambda: t.madeira(T_, (1, 0, 0), '#3a2014', '#120905', rug=.34), T_.sob(es, ou, mf) * g(3, 4, 8, 6)); so(lambda: t.marfim(T_, '#eadfc4'), mf * (g(12, 13) < .5))
    if extra: extra(T_, 0)
    T_.suja('#22170f', .72, .14, np.where(ou > .5, .3, 1) * (1 - .5 * g(1, 2, 13))); T_.gasta(.40, 1.25, mask=1 - .6 * g(1, 2, 13))
    b_ = np.maximum(br, g(10)) * (es < .5); so(lambda: t.bronze(T_, tom=(.50, .29, .135), rug=.34, quanto=.35), b_); T_.poe((t.lin('#120c08') * um, .7, 0.0, 0.0), es * g(9, 10)); so(lambda: t.ouro(T_, rug=.31, falha=.03), T_.sob(np.maximum(ou, g(5)), ou))
    if extra: extra(T_, 1)
    for ps in r[0].values():
        for p in ps:
            if p.nome in MAGRA: m = p.leve; p.leve = f.fecha_normais(f.decima(f.Malha(m.V, m.tri(), uv=m.uv), MAGRA[p.nome], uv='mantem'), 85)
    bc.guarda(A, set_, separa(r), T_.fim(ao=.94), LONGE); return T_


# (what is laid many times weighs as many: once baked, these lose the rings that nobody tells)
MAGRA = {'prego': 24, 'g-cabeca': 370, 'g-leao': 290, 'grade': 410, 'argola': 180, 'pe': 200, 'acroterio': 96, 'antefixa': 84, 'sinete': 340, 'anel': 190, 'g-asa': 190, 'e-perna': 690, 'e-pinha': 120, 'b-perna': 620, 'b-travesseiro-corda': 150, 'o-coluna': 860, 'r-tampa': 380, 'r-caixa': 270}
def _chapa_longe(m, quinas=44):
    """The far leaf of a cut-out plate: its outline with fewer corners, two flat faces, a rim of the border's own colour (the quadrics stop at
    half of it: the seams all round the edge hold them)."""
    from skimage import measure; _, i, k = np.unique(np.round(np.c_[m.V, m.uv], 5), axis=0, return_index=True, return_inverse=True); m = f.Malha(m.V[i], k.ravel()[m.tri()], uv=m.uv[i]); T = m.tri(); k = f.ilhas(m.uv, T)[T[:, 0]]; N = np.cross(m.V[T[:, 1]] - m.V[T[:, 0]], m.V[T[:, 2]] - m.V[T[:, 0]]); out = []; ks, c = np.unique(k, return_counts=True); lados = [F for F in (T[k == q] for q in ks[np.argsort(-c)[:2]])]; bordas = []
    for F in lados:
        s_ = np.sign(N[np.isin(T, F).all(1)][:, 2].sum()); e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); so = {tuple(x) for x in e.tolist()}; pr = {a: b for a, b in e.tolist() if (b, a) not in so}; i = next(iter(pr)); laco = [i]
        while pr[laco[-1]] != i: laco.append(pr[laco[-1]]); assert len(laco) <= len(pr), 'a borda não fecha'
        if not bordas: P = m.V[laco, :2]; P = P[::1 if s_ > 0 else -1]; tol = 5e-4; q = measure.approximate_polygon(np.concatenate([P, P[:1]]), tol)
        while not bordas and len(q) > quinas + 1: tol *= 1.15; q = measure.approximate_polygon(np.concatenate([P, P[:1]]), tol)
        bor, seg, D = f._costura([(0, len(q) - 1)], [q[:-1]], np.zeros((0, 2))); D = D[measure.points_in_poly(bor[D].mean(1), bor)]
        v = np.unique(F); A_ = np.linalg.lstsq(np.c_[m.V[v, :2], np.ones(len(v))], m.uv[v], rcond=None)[0]; de = lambda x: np.c_[x, np.ones(len(x))] @ A_; z = s_ * np.percentile(np.abs(m.V[v, 2]), 50); mi = bor.mean(0)
        a = bor[D]; cz = (a[:, 1] - a[:, 0])[:, 0] * (a[:, 2] - a[:, 0])[:, 1] - (a[:, 1] - a[:, 0])[:, 1] * (a[:, 2] - a[:, 0])[:, 0]; D = np.where((cz * s_ > 0)[:, None], D, D[:, ::-1]); out.append((np.c_[bor, np.full(len(bor), z)], de(bor), D)); bordas.append((z, de(mi + (bor - mi) * .99)))
    (z0, u0), (z1, u1) = bordas; n_ = len(bor); j = np.arange(n_); w = np.roll(j, -1); area = (bor[:, 0] * np.roll(bor[:, 1], -1) - np.roll(bor[:, 0], -1) * bor[:, 1]).sum(); R_ = np.concatenate([np.stack([j, j + n_, w + n_], 1), np.stack([j, w + n_, w], 1)]); fora = (z0 > z1) == (area > 0)
    V, U, F, n0 = [], [], [], 0
    for v, u, d in (*out, (np.concatenate([np.c_[bor, np.full(n_, z0)], np.c_[bor, np.full(n_, z1)]]), np.concatenate([u0, u0]), R_ if fora else R_[:, ::-1])): V.append(v); U.append(u); F.append(d + n0); n0 += len(v)
    return f.fecha_normais(f.Malha(np.concatenate(V), np.concatenate(F), uv=np.concatenate(U)), 50)


LONGE = {k: (lambda n: lambda m: f.fecha_normais(f.decima(f.Malha(m.V, m.tri(), uv=m.uv), n, uv='mantem'), 70))(n) for k, n in (('l-cordao', 16), ('l-estilo', 12), ('l-fechada', 10), ('l-aberta', 10))} | {'m-lira': _chapa_longe}   # (each thing of a handful has its own far leaf)


def _cera(T_, k):
    """Wax: red where it was coloured for sealing, honey in the tablets; paper a warm pale brown with its fibres."""
    if k: return
    g = T_.id(12); T_.poe(t.tinta_terra(T_, '#e0cfa6', .66, .08, '#b99f6c'), g); T_.poe(t.tinta_terra(T_, '#8c1f1a', .34, .04, '#5a120e', brilho=.06), g * T_['purp']); T_.poe(t.tinta_terra(T_, '#2c1a10', .36, .06, '#3a2416', brilho=.05), g * T_['escuro'])


@feito
def cofres(tam=TAM): pinta('cofres', assado('cofres', lambda: bc.assa((cofrinho, tesouro, trocados), tam, MASC)), _cera)


@feito
def pedras(tam=TAM): pinta('pedras', assado('pedras', lambda: bc.assa((gabinete, mapa), tam, MASC)))


@feito
def lenhos(tam=TAM): pinta('lenhos', assado('lenhos', lambda: bc.assa((arquivo, escriba, escritos), tam, MASC)), _cera)


@feito
def camara(tam=TAM): pinta('camara', assado('camara', lambda: bc.assa((cama, berco), tam, MASC)))


@feito
def panos(tam=TAM): pinta('panos', assado('panos', lambda: bc.assa((oratorio, banco_cama, mantas, roupeiro, arca_roupa), tam, MASC + ('s', 't'))), _panos)


@feito
def arca(tam=TAM): pinta('arca', assado('arca', lambda: bc.assa((ferrada,), tam, MASC)))


if __name__ == '__main__':
    a = [k for k in sys.argv[1:] if k != 'ver']; A.main(a) if a else None
    if 'ver' in sys.argv: [bc.olha(A, k) for k in A.FEITO if k in a]
