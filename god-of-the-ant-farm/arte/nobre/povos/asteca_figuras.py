# asteca_figuras: the living things of the Aztec walls, as their painter-scribe would write them — each from the side that says most, its
# anatomy its own (the jaguar's short broad muzzle, the quetzal's streaming coverts, the monkey's hand of a tail), flat colour in a black
# line. Every figure is drawn in a Lugar (tela.py), looking along +x, in its own measures, said at its door.
#   VENV/bin/python arte/nobre/povos/asteca_figuras.py [--meio]        → a sheet with all of them, to look at
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(AQUI)); sys.path.insert(0, AQUI)
from asteca_plano import *

COURO, COURO2, MANCHA = '#d3953f', '#b9762c', '#2a1c16'              # (the jaguar's coat, its shade, its spots)


def membro(L, pts, larg, cor, z=.006, ln=.014, red=.008, omb=.04): f = mo.fita(ab(pts, 9), larg, (1, 1)); L.forma(f, cor, z, red, omb, linha=(ln, TINTA)); return f


def folha(L, b, a, comp, larg, cor, z=.006, curva_=.5, ln=.010, nervo=None):
    """A leaf from its root, bending as it goes."""
    t = np.linspace(0, 1, 16); an = a + curva_ * t; P = np.stack([b[0] + np.concatenate([[0], np.cumsum(np.cos(an[1:]))]) * comp / 15, b[1] + np.concatenate([[0], np.cumsum(np.sin(an[1:]))]) * comp / 15], 1); L.forma(mo.fita(P, lambda u: larg * (sin(pi * min(1, .08 + u * .92) ** .8) + .02), (0, 0)), cor, z, .004, larg * .4, linha=(ln, TINTA)); L.linha(P[:14], [larg * .10, larg * .04], nervo or mix(cor, TINTA, .45)); return P[-1]


def manchas(L, f, box, passo, r, seed=1, miolo='#a8651f', cor=MANCHA, a=1.2):
    """The rosettes of the coat inside an outline: broken rings of black drawn out along the body (a: its way), a darker heart, no two the same; between them plain spots."""
    g = np.random.default_rng(seed); x0, y0, x1, y1 = box
    with L.dentro(f):
        for j in range(int((y1 - y0) / passo) + 2):
            for i in range(int((x1 - x0) / passo) + 2):
                x, y = x0 + (i + .5 * (j % 2)) * passo + g.normal(0, passo * .13), y0 + j * passo * .92 + g.normal(0, passo * .13); q = r * g.uniform(.72, 1.2); e = a + g.normal(0, .35); P = lambda t, k: mo.poe(np.stack([np.cos(t) * q * k * 1.18, np.sin(t) * q * k * .86], 1), x, y, e)
                L.mancha(P(np.linspace(0, 6.1, 14), .72), miolo); n = int(g.integers(2, 5)); t = g.uniform(0, 6)
                for k in range(n): c = 2 * pi / n * g.uniform(.66, .92); L.linha(P(np.linspace(t, t + c, 9), .86), [q * .22, q * g.uniform(.42, .62), q * .5, q * .20], cor); t += 2 * pi / n
                if g.random() < .45: L.mancha(P(np.linspace(0, 6.1, 8), .16), cor)
                u, v = x + passo * .5, y + passo * g.normal(.02, .08); L.mancha(mo.poe(np.stack([np.cos(np.linspace(0, 6, 9)) * r * .26, np.sin(np.linspace(0, 6, 9)) * r * .17], 1), u, v, e), cor)


# ------------------------------ the jaguar ------------------------------
class _curto(Lugar):
    """A place whose front is pressed back: the short broad muzzle of a great cat."""
    def __init__(self, L, de=.34, k=.80): self.__dict__.update(L.__dict__); self.de, self.f = de, k
    def p(self, pts):
        if isinstance(pts, skia.Path): return Lugar.p(self, pts)
        P = np.array(pts, float); P[:, 0] = np.where(P[:, 0] > self.de, self.de + (P[:, 0] - self.de) * self.f, P[:, 0]); return Lugar.p(self, P)


def cabeca_onca(L, ln=.030, z=.03, aberta=0., cocar=False):
    """Its head, a unit from the nape to the nose; aberta: the jaws apart (the helmet of a warrior, the maw)."""
    l = (ln, TINTA); L = _curto(L)
    if aberta: L.forma(cv([(-.10, -.10), (.60, -.06), (.62, -.40), (.10, -.52), (-.24, -.40)], 6), VINHO, z, .002, .05, linha=l)
    def orelha(x, y, s, zz): L.forma(cv([(x - .17, y - .16), (x - .20, y + .08), (x - .06, y + .20), (x + .11, y + .13), (x + .15, y - .06)], 7), COURO, zz, .02, .08, linha=l); L.forma(cv([(x - .10, y - .10), (x - .11, y + .05), (x - .03, y + .11), (x + .05, y + .04), (x + .06, y - .08)], 6), '#c8785c' if s else MANCHA, zz + .004, .001, .04)
    orelha(.05, .42, 0, z - .004)
    if aberta:                                                        # (the lower jaw, dropped)
        J = cv([(-.40, -.20), (-.10, -.26), (.24, -.40), (.50, -.52), (.62, -.50), (.66, -.60), (.52, -.72), (.24, -.68), (-.10, -.58), (-.38, -.46)], 8); [L.forma(cv([(x - .035, y - .04), (x + .035, y - .04), (x + .01, y + h)], 4), CREME, z + .004, .004, .02, linha=(ln * .7, TINTA)) for x, y, h in ((.20, -.38, .07), (.30, -.43, .07), (.40, -.47, .08), (.53, -.49, .19))]; L.forma(J, COURO, z + .006, .02, .12, linha=l); L.forma(cv([(.20, -.44), (.46, -.55), (.60, -.54), (.62, -.60), (.50, -.70), (.20, -.65)], 6), CREME, z + .008, .012, .10)
        C = cv([(-.48, -.24), (-.46, .10), (-.34, .33), (-.08, .42), (.12, .40), (.28, .31), (.44, .22), (.62, .20), (.75, .16), (.80, .08), (.77, -.02), (.80, -.12), (.70, -.18), (.48, -.17), (.28, -.10), (.10, -.12), (-.06, -.22), (-.24, -.36)], 8)
    else: C = cv([(-.48, -.20), (-.46, .10), (-.34, .33), (-.08, .42), (.12, .40), (.28, .31), (.44, .22), (.62, .18), (.75, .13), (.80, .05), (.77, -.05), (.80, -.16), (.72, -.25), (.69, -.37), (.52, -.44), (.26, -.44), (.0, -.47), (-.26, -.42)], 8)
    if aberta: [L.forma(cv([(x - .035, -.10), (x + .035, -.10), (x, -.10 - h)], 4), CREME, z + .008, .004, .02, linha=(ln * .7, TINTA)) for x, h in ((.36, .13), (.46, .14), (.56, .14))]; L.forma(mo.fita(ab([(.66, -.10), (.68, -.24), (.63, -.38)]), [.11, .08, .01], (0, 0)), CREME, z + .009, .008, .04, linha=(ln * .8, TINTA))
    L.forma(C, COURO, z + .010, .030, .20, linha=l)
    with L.dentro(C):
        L.forma(cv([(.40, .04), (.58, .11), (.74, .03), (.90, -.10), (.80, -.60), (.30, -.60), (.10, -.46), (.24, -.20)] if not aberta else [(.38, .02), (.58, .10), (.76, .02), (.90, -.10), (.80, -.24), (.40, -.26), (.22, -.16)], 7), CREME, z + .014, .016, .12); L.mancha(cv([(.10, -.06), (.24, -.05), (.30, -.12), (.18, -.20)], 6), '#e6c48c')
        for x, y, r in ((-.30, .16, .055), (-.36, -.02, .06), (-.18, .28, .05), (-.02, .30, .045), (.10, .33, .035), (-.20, .08, .05), (-.08, .16, .045), (.05, .22, .036), (.17, .27, .030), (-.26, -.16, .06), (-.12, -.10, .045), (-.34, -.32, .06), (-.16, -.30, .055), (.02, -.32, .05), (.27, .25, .022), (.16, -.36, .04)): L.mancha(bola(x, y, r, r * .72, .5, 12), MANCHA)
    orelha(-.20, .46, 1, z + .016)
    L.forma(cv([(.62, .185), (.76, .14), (.81, .05), (.75, -.02), (.66, .04), (.60, .11)], 6), '#8c4a3c', z + .024, .012, .05, linha=(ln * .8, TINTA)); L.mancha(bola(.755, .045, .022, .016), TINTA); L.linha(ab([(.75, -.02), (.73, -.10), (.75, -.16)]), ln * .9, TINTA)
    if not aberta: L.linha(ab([(.78, -.17), (.66, -.245), (.50, -.225), (.36, -.14), (.31, -.06)]), [.03, .045, .040, .02], TINTA, .8); L.forma(cv([(.575, -.215), (.655, -.225), (.615, -.355)], 4), CREME, z + .026, .008, .03, linha=(ln * .7, TINTA))
    else: L.linha(ab([(.77, -.15), (.62, -.185), (.44, -.17), (.27, -.09), (.12, -.10)]), [.02, .05, .05, .02], VERM)
    for k, (x, y) in enumerate(((.48, -.02), (.56, -.05), (.64, -.08), (.46, -.09), (.55, -.13))): L.mancha(bola(x, y, .014), TINTA)
    for d in ((.36, .02), (.33, -.08), (.36, -.18)): L.linha(ab([(.52, -.06), (.52 - .20, -.06 + d[1] * .9), (.52 - .20 - d[0] * .8, -.02 + d[1] * 2.0)]), [.014, .008, .003], '#f6ecd2')
    # the eye: amber, a heavy lid, the dark tear toward the nose, the pale patch over it
    L.mancha(cv([(.14, .22), (.30, .235), (.42, .17), (.30, .19)], 6), CREME); E = cv([(.155, .105), (.225, .175), (.325, .165), (.405, .080), (.310, .060), (.215, .065)], 7); L.forma(E, OCRE2, z + .024, .012, .05, linha=(ln, TINTA)); L.mancha(bola(.292, .118, .046, .050), TINTA); L.linha(ab([(.10, .125), (.22, .205), (.34, .190), (.43, .075), (.52, .035)]), [.02, .050, .045, .03, .012], TINTA)


def buzio(L, ln=.022, z=.02):
    """The shell that is blown: its mouthpiece at the origin, its flare .75 away."""
    F_ = cv([(-.02, -.045), (-.02, .045), (.13, .095), (.23, .165), (.36, .235), (.55, .27), (.73, .23), (.80, .10), (.70, -.02), (.62, -.18), (.44, -.23), (.26, -.155), (.12, -.085)], 8); L.forma(F_, '#f1e2c4', z, .03, .14, linha=(ln, TINTA))
    with L.dentro(F_): [L.linha(ab([(x - .03, -h), (x + .035, 0), (x - .01, h)]), [.012, .020, .012], '#b8794e', .7) for x, h in ((.09, .09), (.16, .13), (.25, .19), (.36, .25))]; [L.mancha(mo.poe([(0, 0), (.10, .022), (.10, -.022)], .40, y, .15 * k), '#d9a06a') for k, y in enumerate((-.12, -.04, .05, .13, .20))]
    for x, y in ((.24, .175), (.36, .245), (.49, .272)): L.forma(cv([(x - .04, y - .02), (x, y + .055), (x + .04, y - .01)], 5), '#f1e2c4', z + .01, .012, .03, linha=(ln * .8, TINTA))
    L.forma(cv([(.52, .15), (.66, .205), (.765, .12), (.69, .0), (.62, -.14), (.50, -.17), (.47, -.02)], 7), ROSA, z + .012, .010, .08, linha=(ln, TINTA)); L.forma(cv([(.55, .10), (.64, .14), (.69, .09), (.62, -.02), (.56, -.10), (.51, -.06)], 6), '#6e2a28', z + .008, .004, .05)
    L.forma(caixa(.02, -.075, .07, .085), TURQ, z + .012, .01, .02, linha=(ln * .8, TINTA))


def leque(L, a0, a1, r0, K, n, cor, ponta, larg, z, ln=.010, raque=None, meio=1.18, dobra=0.):
    """Plumes side by side about the origin, the longest in the middle."""
    for i in list(range(0, n, 2)) + list(range(1, n, 2)): t = i / (n - 1); a = a0 + (a1 - a0) * t; c = cor[i % len(cor)] if isinstance(cor, (list, tuple)) else cor; pena(L, (cos(a) * r0, sin(a) * r0), a, K * (1 + (meio - 1) * sin(pi * t)), larg, c, z + .001 * (i % 2), dobra * (1 - 2 * t), (ln, TINTA), ponta, raque or mix(c, TINTA, .5), .74)


def onca(L, ln=.013, seed=4):
    """The jaguar that calls the rain: upright on its haunches (1.62 to the crown, the plumes 2.1), the shell at its mouth, dressed as for a feast."""
    l = (ln, TINTA); z = .008
    tail = ab([(-.36, .09), (-.62, .05), (-.84, .17), (-.86, .44), (-.70, .62), (-.55, .56)], 14); f = mo.fita(tail, [.12, .115, .105, .10, .095, .09]); L.forma(f, COURO, z - .004, .012, .05, linha=l)
    with L.dentro(f):
        for i in range(9, len(tail), 7): d = tail[min(i + 1, len(tail) - 1)] - tail[i - 1]; d /= hypot(*d); q = np.array([-d[1], d[0]]) * .07; L.linha([tail[i] - q, tail[i] + q], .030, MANCHA)
        L.mancha(mo.fita(tail[-10:], .14), MANCHA)
    # the farther limbs
    membro(L, [(.02, .30), (.20, .22), (.22, .06), (.40, .035)], [.24, .17, .11, .10], COURO2, z - .002, ln); membro(L, [(.16, .90), (.36, .72), (.60, .90), (.72, 1.12)], [.20, .15, .115, .11], COURO2, z - .002, ln)
    # the trunk
    T_ = cv([(-.10, 1.16), (-.26, .98), (-.38, .70), (-.46, .38), (-.44, .10), (-.30, .005), (.00, .005), (.16, .10), (.24, .36), (.29, .62), (.33, .84), (.28, 1.06), (.16, 1.20)], 9); L.forma(T_, COURO, z, .022, .14, linha=l); manchas(L, T_, (-.5, .0, .16, 1.2), .138, .062, seed, a=1.25)
    with L.dentro(T_): L.forma(cv([(.34, 1.10), (.20, .96), (.17, .66), (.12, .38), (.10, .10), (.30, .05), (.42, .60)], 7), CREME, z + .004, .010, .06); [L.linha(ab([(.155 + .012 * (k % 2), y), (.205, y - .02), (.24, y - .075)]), [.012, .008, .003], MANCHA) for k, y in enumerate(np.linspace(.92, .16, 13))]; L.linha(ab([(-.02, .92), (.02, .74), (-.06, .60)]), .010, MANCHA, .5)
    # the haunch, the long foot
    Q = cv([(-.40, .14), (-.36, .44), (-.12, .54), (.10, .40), (.12, .20), (.00, .08), (-.22, .02)], 8); P_ = une(Q, cv([(-.26, .10), (-.05, .115), (.12, .125), (.30, .13), (.385, .085), (.38, .02), (.20, .002), (-.10, .0), (-.30, .02)], 7)); L.forma(P_, COURO, z + .010, .020, .10, linha=l); manchas(L, Q, (-.42, .12, .06, .54), .130, .058, seed + 3, a=.6)
    for x in (.255, .315, .365): L.linha(ab([(x - .025, .118), (x - .005, .07), (x + .002, .02)]), ln * .8, TINTA, .6)
    for x in (.285, .340, .385): L.forma(cv([(x, .035), (x + .045, .022), (x + .05, .002), (x, .004)], 4), CREME, z + .014, .004, .01, linha=(ln * .6, TINTA))
    # the belt's ribbon, tied behind
    B = cv([(-.42, .60), (-.10, .565), (.18, .60), (.30, .64), (.31, .72), (.18, .685), (-.10, .65), (-.40, .69)], 7); [L.forma(cv([(-.38, .64), (-.38 - x, .64 + y), (-.42 - x * 1.5, .66 + y * 1.4), (-.46 - x, .60 + y)], 6), c, z + .012, .008, .03, linha=l) for x, y, c in ((.16, .12, VERM), (.20, -.06, TURQ), (.10, -.20, VERM))]; L.forma(B, TURQ, z + .016, .008, .03, linha=l); [L.mancha(bola(x, y, .018), CREME) for x, y in ((-.30, .645), (-.16, .62), (-.02, .612), (.12, .635), (.23, .665))]
    # the plumes of its head, streaming back
    H = L.em(.13, 1.40, .43, .10); C_ = L.em(.02, 1.62, 1, 0)
    leque(C_, 1.75, 3.55, .06, .60, 9, (PLUMA, PLUMA2), OCRE2, .115, z - .006, ln * .8, VERM, 1.25, -.35); leque(C_, 1.60, 3.55, .05, .34, 9, (VERM2, OCRE), CREME, .085, z - .002, ln * .8, None, 1.12, -.2)
    cabeca_onca(H, ln / .43, z + .014)
    # the band on its brow, the ear jewel, the collar of shells and discs
    L.forma(mo.fita(ab([(-.10, 1.52), (.01, 1.585), (.13, 1.590), (.235, 1.545)]), [.05, .062, .062, .045]), VERM, z + .050, .010, .02, linha=l); [joia(L, x, y, .024, z + .058, (CREME, TURQ, OCRE), w=ln * .5) for x, y in ((-.055, 1.553), (.035, 1.588), (.130, 1.590), (.205, 1.562))]
    G = ab([(-.175, 1.22), (-.04, 1.115), (.13, 1.09), (.275, 1.15)], 9)
    for i in range(13): p = G[int(i / 12 * (len(G) - 1))]; pena(L, p, -pi / 2 - .55 + i / 12 * 1.0, .17, .056, (PLUMA, TURQ, VERM2)[i % 3], z + .026, 0, (ln * .7, TINTA), CREME)
    L.forma(mo.fita(G, .085), OCRE, z + .032, .014, .03, linha=l); [joia(L, *G[int((i + .5) / 6 * (len(G) - 1))], .030, z + .044, (TURQ, CREME, VERM), w=ln * .6) for i in range(6)]
    # the nearer arm, and the shell in both paws
    b = L.em(.415, 1.305, .64, .34); buzio(b, ln / .62, z + .040)
    A = membro(L, [(.02, .98), (.17, .72), (.40, .82), (.60, 1.16)], [.23, .185, .135, .115], COURO, z + .036, ln, .018, .07); manchas(L, A, (-.10, .62, .60, 1.12), .100, .036, seed + 7, a=.5)
    L.forma(cv([(.545, 1.13), (.60, 1.24), (.71, 1.27), (.755, 1.20), (.70, 1.10), (.62, 1.065)], 7), COURO, z + .056, .014, .05, linha=l); [L.linha(ab([(x, y), (x + .035, y + .055), (x + .035, y + .10)]), ln * .7, TINTA, .5) for x, y in ((.60, 1.135), (.645, 1.125))]; [L.forma(cv([(x, y), (x + .022, y + .035), (x + .038, y - .004)], 4), CREME, z + .06, .004, .01, linha=(ln * .5, TINTA)) for x, y in ((.635, 1.255), (.682, 1.262), (.722, 1.235))]
    L.forma(mo.fita(ab([(.44, .925), (.49, .885), (.545, .855)]), [.056, .060, .056]), VERM, z + .056, .008, .02, linha=l); joia(L, .492, .886, .026, z + .062, (CREME, TURQ, OCRE), w=ln * .5)


# ------------------------------ birds, butterflies ------------------------------
QUETZAL = dict(rem=['#22332c', '#2b4a3c'], ponta='#141f1b', cob=[PLUMA], cob2=[PLUMA2], braco=PLUMA, fio='#a7d08a', raque=None)
ARARA = dict(rem=[AZUL, '#2f7f9f'], ponta='#17314f', cob=[OCRE], cob2=[VERM2], braco=VERM, fio='#f0c08a', raque=None)
COLIBRI = dict(rem=['#4a3a34', '#6a5a4c'], ponta=None, cob=[TURQ], cob2=[PLUMA2], braco=TURQ, fio=CREME, raque=None)


def _olhinho(L, x, y, r, cor=OCRE2, ln=.010): L.forma(bola(x, y, r, n=16), cor, .03, .002, .01, linha=(ln, TINTA)); L.mancha(bola(x + r * .1, y, r * .55, n=12), TINTA)


def quetzal(L, voa=True, ln=.012):
    """The quetzal, .55 from the beak to the rump and its train as long again and more; flying, or at rest on a branch."""
    l = (ln, TINTA); z = .012
    for k, (P, c) in enumerate((([(-.16, -.02), (-.50, -.10), (-.95, .02), (-1.32, -.16)], PLUMA), ([(-.16, .03), (-.48, .06), (-.92, .22), (-1.36, .10)], PLUMA2)) if voa else (([(-.10, -.14), (-.20, -.52), (-.12, -.95), (-.30, -1.34)], PLUMA), ([(-.05, -.15), (-.10, -.55), (.02, -.98), (-.12, -1.42)], PLUMA2))): Q = ab(P, 14); f = mo.fita(Q, [.05, .085, .085, .075, .02], (1, 0)); L.forma(f, c, z - .008 + .002 * k, .006, .03, linha=l); L.linha(Q, [.014, .006], OCRE2)
    [pena(L, (-.14, d) if voa else (-.08 + d, -.14), (pi if voa else -pi / 2 - .15) + d * 3, .30, .055, c, z - .004, 0, l, None) for d, c in ((-.04, REB), (.04, REB), (0, '#22332c'))]
    if voa: asa(L, (.06, .06), (-.02, .36), (-.26, .66), (pi + .30, pi / 2 + .55), (.24, .40, .46), (5, 6), QUETZAL, z - .003, 1.1, l, False)
    G = (0, 0, 0) if voa else (0, 0, 1.0); B = L.em(*G[:2], 1, G[2]) if not voa else L
    B.forma(cv([(-.20, .0), (-.06, .10), (.12, .125), (.26, .13), (.36, .06), (.30, -.05), (.14, -.11), (-.06, -.09)], 8), PLUMA2, z, .012, .06, linha=l)
    B.forma(cv([(-.16, -.02), (.02, .02), (.18, -.01), (.26, -.06), (.14, -.11), (-.06, -.09)], 7), VERM2, z + .004, .008, .05, linha=(ln * .7, TINTA)); [B.linha(ab([(.02 + i * .06, .055), (.045 + i * .06, .035), (.05 + i * .06, .005)]), ln * .5, PLUMA3) for i in range(4)]
    H = B.em(.32, .075, 1, 0 if voa else -.75); H.forma(cv([(-.09, -.04), (-.08, .06), (.0, .115), (.08, .07), (.09, .0), (.03, -.075)], 7), PLUMA2, z + .008, .012, .05, linha=l)
    for a in (1.0, 1.35, 1.7, 2.05, 2.4): pena(H, (cos(a) * .07, sin(a) * .07 + .02), a, .085, .036, PLUMA2, z + .006, .2, (ln * .7, TINTA))
    H.forma(cv([(.075, .045), (.14, .035), (.165, -.005), (.13, .0), (.075, -.02)], 5), OCRE, z + .012, .006, .02, linha=(ln * .8, TINTA)); _olhinho(H, .025, .030, .024, REB, ln * .6)
    if voa: asa(L, (.10, .05), (.20, .34), (.14, .74), (pi + .25, pi / 2 + .28), (.26, .44, .50), (6, 7), QUETZAL, z + .014, 1.1, l, True)
    else: B.forma(cv([(.20, .10), (.06, .09), (-.16, .02), (-.30, -.06), (-.10, -.04), (.10, -.01), (.22, .02)], 7), PLUMA, z + .012, .008, .04, linha=l); [B.linha(ab([(.14 - i * .08, .07 - i * .02), (.02 - i * .08, .02 - i * .02), (-.10 - i * .05, -.02 - i * .012)]), ln * .6, OCRE2) for i in range(3)]; [L.linha([(x, -.13), (x + .02, -.19)], .02, '#6a4a2c') for x in (.02, .07)]


def arara(L, ln=.012):
    """The scarlet macaw on the wing, .5 of body and .6 of tail."""
    l = (ln, TINTA); z = .012; [pena(L, (-.16, d * .5), pi + d * 2.2, k, .05, c, z - .006, 0, l, p) for d, k, c, p in ((-.06, .52, AZUL, None), (.06, .52, VERM, AZUL), (-.03, .62, VERM, AZUL), (.03, .66, VERM2, AZUL), (0, .74, VERM, AZUL2))]
    asa(L, (.08, .06), (.0, .34), (-.22, .62), (pi + .35, pi / 2 + .55), (.24, .38, .42), (5, 6), ARARA, z - .003, 1.1, l, False); L.forma(cv([(-.20, .0), (-.04, .10), (.14, .13), (.24, .15), (.30, .06), (.20, -.07), (.02, -.10), (-.12, -.06)], 8), VERM, z, .012, .06, linha=l)
    H = L.em(.30, .115); H.forma(cv([(-.11, -.06), (-.09, .07), (.0, .13), (.09, .08), (.10, -.01), (.04, -.09)], 7), VERM, z + .008, .012, .05, linha=l); H.forma(cv([(.0, .06), (.09, .07), (.095, -.01), (.05, -.07), (-.01, -.02)], 6), CREME, z + .012, .003, .02, linha=(ln * .6, TINTA)); [H.linha([(.015 + i * .02, .04 - i * .004), (.03 + i * .02, -.035)], ln * .4, VERM) for i in range(3)]
    H.forma(cv([(.06, .075), (.15, .07), (.19, .0), (.165, -.075), (.13, -.02), (.08, -.015)], 6), CREME, z + .016, .008, .03, linha=l); H.forma(cv([(.065, -.02), (.12, -.03), (.12, -.08), (.06, -.07)], 5), TINTA, z + .012, .004, .02); _olhinho(H, .035, .040, .020, OCRE2, ln * .6)
    asa(L, (.12, .06), (.20, .34), (.12, .72), (pi + .28, pi / 2 + .28), (.26, .42, .47), (6, 7), ARARA, z + .014, 1.1, l, True)


def colibri(L, ln=.022, cor=TURQ, garganta=VERM2):
    """The hummingbird at a flower, a unit from the bill's tip to the tail."""
    l = (ln, TINTA); z = .012; [pena(L, (-.20, -.10 + d * .3), pi + .75 + d, .30, .085, c, z - .003, 0, l, CREME) for d, c in ((-.22, '#3a2a26'), (.22, '#3a2a26'), (0, PLUMA))]
    asa(L, (.02, .06), (-.08, .26), (-.36, .52), (pi + .1, pi / 2 + .75), (.20, .34, .42), (4, 6), COLIBRI, z - .002, 1.2, l, False); L.forma(cv([(-.24, -.14), (-.10, .04), (.06, .13), (.18, .13), (.20, .0), (.08, -.10), (-.08, -.15)], 8), cor, z, .014, .08, linha=l); L.forma(cv([(-.16, -.13), (.0, -.04), (.14, .0), (.17, -.03), (.06, -.11), (-.08, -.145)], 7), CREME, z + .004, .006, .05)
    L.forma(cv([(.08, .10), (.12, .22), (.22, .25), (.30, .19), (.29, .11), (.18, .05)], 7), cor, z + .008, .012, .06, linha=l); L.forma(cv([(.14, .09), (.24, .13), (.30, .13), (.24, .05), (.14, .01)], 6), garganta, z + .012, .006, .03, linha=(ln * .6, TINTA)); L.forma(mo.fita(ab([(.29, .165), (.46, .19), (.62, .19)]), [.045, .026, .010]), TINTA, z + .010, .004, .01); _olhinho(L, .215, .185, .024, REB, ln * .6)
    asa(L, (.06, .08), (.08, .30), (-.08, .66), (pi + .1, pi / 2 + .40), (.20, .38, .46), (5, 6), COLIBRI, z + .014, 1.2, l, True)


def borboleta(L, c1=OCRE, c2=VERM, c3=TURQ, ln=.030):
    """A butterfly, its wings spread .9 across, seen from above; its tongue two little scrolls."""
    l = (ln, TINTA)
    for s in (-1, 1):
        L.forma(cv([(s * .03, .02), (s * .20, -.06), (s * .34, -.24), (s * .24, -.44), (s * .10, -.38), (s * .03, -.12)], 7), c3, .006, .006, .06, linha=l); L.forma(bola(s * .19, -.24, .055), CREME, .010, .004, .03, linha=(ln * .7, TINTA)); f = cv([(s * .03, .04), (s * .14, .26), (s * .36, .40), (s * .48, .32), (s * .42, .10), (s * .22, -.02)], 7); L.forma(f, c1, .010, .008, .06, linha=l)
        with L.dentro(f): L.linha(ab([(s * .36, .44), (s * .42, .26), (s * .50, .06)]), .10, c2); [L.mancha(bola(s * x, y, .022), CREME) for x, y in ((.365, .345), (.415, .25), (.425, .15))]; [L.linha(ab([(s * .04, .04), (s * a, b)]), ln * .6, TINTA) for a, b in ((.20, .24), (.30, .16), (.30, .06))]
        E = mo.espiral(s * .10, .27, .05, .012, -pi / 2 if s > 0 else -pi / 2, s * 1.2, 24); L.linha(np.vstack([[(s * .015, .12)], ab([(s * .02, .14), (s * .06, .205), E[0]])[:-1], E]), ln * .8, TINTA)
    L.forma(cv([(0, .14), (.045, .06), (.03, -.10), (0, -.30), (-.03, -.10), (-.045, .06)], 7), VERM, .016, .008, .03, linha=l); [L.linha([(-.04, y), (.04, y)], ln * .6, TINTA) for y in (.02, -.05, -.12)]


def garca(L, ln=.012):
    """A white heron, 1.0 to the crown, one foot lifted from the water."""
    l = (ln, TINTA); BR, SO = '#f0e8d6', '#c9c4b4'; pt = '#dba648'; pe = lambda P, w_, z=.006: L.forma(mo.fita(np.asarray(P, float), w_), pt, z, .004, .01, linha=(ln * .75, TINTA))
    [pe([(.10, .16), (.10 + x, .16 + y)], .016) for x, y in ((.07, -.04), (.02, -.07), (-.04, -.05))]; pe(ab([(.0, .42), (.10, .30), (.02, .20), (.10, .16)]), .024); [pe([(-.05, .010), (-.05 + x, .006)], .018) for x in (.11, -.06)]; pe(ab([(-.05, .42), (-.03, .22), (-.05, .0)]), .026)
    [pena(L, (-.20, .50), pi + .55 + d, .26, .06, SO, .008, 0, l) for d in (-.12, .10)]
    N = ab([(.12, .52), (.24, .60), (.20, .72), (.08, .78), (.07, .90), (.16, .955)], 10); L.forma(une(cv([(-.26, .46), (-.10, .60), (.08, .62), (.20, .56), (.12, .43), (-.06, .38)], 8), mo.fita(N, [.16, .10, .068, .058, .060, .085])), BR, .012, .014, .05, linha=l)
    L.forma(cv([(-.30, .42), (-.16, .55), (.04, .585), (.11, .54), (.0, .44), (-.16, .39)], 7), SO, .018, .010, .05, linha=l); [L.linha(ab([(.04 - i * .07, .55 - i * .012), (-.06 - i * .07, .50 - i * .015), (-.16 - i * .05, .435 - i * .006)]), ln * .7, TINTA, .5) for i in range(3)]
    L.forma(cv([(.19, .985), (.30, .965), (.46, .925), (.30, .925), (.19, .925)], 6), OCRE, .020, .006, .02, linha=l); L.linha([(.20, .947), (.42, .930)], ln * .5, TINTA); [L.linha(ab([(.13, .985), (.02, 1.0 - k * .03), (-.09, .95 - k * .05)]), [.016, .010, .003], TINTA) for k in (0, 1)]; _olhinho(L, .175, .958, .015, OCRE2, ln * .5)


# ------------------------------ beasts ------------------------------
def veado(L, ln=.013, cor='#b5693a'):
    """The white-tailed buck, 1.0 at the brow, looking back over its shoulder; its velvet horns."""
    l = (ln, TINTA); som = mix(cor, TINTA, .28); casco = lambda x, y=.0: L.forma([(x - .030, y + .05), (x + .026, y + .05), (x + .048, y), (x - .032, y)], TINTA, .014, .004, .01)
    membro(L, [(-.26, .52), (-.34, .34), (-.28, .22), (-.30, .04)], [.16, .09, .05, .038], som, .006, ln); casco(-.30); membro(L, [(.26, .50), (.28, .30), (.34, .24), (.27, .10)], [.12, .07, .045, .036], som, .006, ln); casco(.27, .06)
    L.forma(cv([(-.40, .60), (-.54, .66), (-.56, .52), (-.44, .50)], 6), CREME, .006, .006, .03, linha=l); B = cv([(-.44, .60), (-.24, .665), (.0, .64), (.20, .67), (.33, .64), (.36, .52), (.26, .42), (.04, .39), (-.18, .43), (-.38, .42)], 8); L.forma(B, cor, .010, .022, .12, linha=l)
    with L.dentro(B): L.mancha(cv([(-.30, .42), (.0, .43), (.28, .47), (.30, .34), (-.30, .34)], 6), CREME); [L.mancha(bola(x, y, .014, .011), '#e8c79a') for x, y in ((-.32, .60), (-.22, .62), (-.12, .605), (-.27, .555), (-.16, .56), (-.04, .565), (.05, .60))]
    membro(L, [(-.32, .52), (-.36, .34), (-.42, .23), (-.38, .04)], [.19, .10, .052, .040], cor, .016, ln); casco(-.375); membro(L, [(.22, .52), (.20, .32), (.21, .20), (.19, .04)], [.14, .075, .05, .038], cor, .016, ln); casco(.195)
    L.forma(mo.fita(ab([(.24, .58), (.36, .70), (.37, .84), (.30, .92)], 9), [.21, .145, .115, .11]), cor, .018, .016, .06, linha=l); H = L.em(.27, .925, 1, .06, True)
    for s, zz in ((-.03, .012), (.02, .030)): [H.linha(ab(q), w_, '#7a5233', .5) for q, w_ in (([(s, .05), (s - .05, .17), (s + .02, .30)], [.028, .022, .008]), ([(s - .045, .15), (s - .13, .21), (s - .13, .28)], [.020, .008]), ([(s - .02, .10), (s + .05, .15), (s + .07, .21)], [.018, .007]))]
    H.forma(cv([(-.08, .03), (-.20, .075), (-.24, .03), (-.15, -.02)], 6), cor, .022, .006, .03, linha=l); H.forma(cv([(-.09, -.05), (-.08, .05), (.0, .075), (.09, .04), (.19, .0), (.225, -.045), (.19, -.085), (.09, -.085), (-.02, -.09)], 8), cor, .026, .014, .05, linha=l); H.mancha(cv([(.10, -.08), (.20, -.03), (.215, -.06), (.18, -.08)], 5), CREME); H.mancha(bola(.212, -.035, .016), TINTA); _olhinho(H, .045, .012, .020, REB, ln * .6)


def coelho(L, ln=.020, cor='#a98b63'):
    """The rabbit, sitting up, .9 with its ears."""
    l = (ln, TINTA); L.forma(bola(-.30, .13, .085), REB, .006, .012, .05, linha=l); [L.forma(mo.fita(ab(q), [.07, .115, .085, .02], (1, 0)), c, zz, .008, .04, linha=l) for q, c, zz in (([(.13, .58), (.06, .74), (.04, .92)], mix(cor, TINTA, .2), .006), ([(.10, .58), (-.02, .72), (-.10, .87)], cor, .020))]; L.linha(ab([(.07, .64), (-.01, .73), (-.07, .83)]), [.02, .04, .01], ROSA)
    L.forma(cv([(-.30, .06), (-.30, .28), (-.14, .44), (.04, .48), (.16, .40), (.18, .20), (.12, .02), (-.20, .0)], 8), cor, .010, .022, .10, linha=l); L.forma(cv([(.06, .46), (.17, .40), (.19, .22), (.12, .10), (.06, .26)], 6), CREME, .014, .010, .05); L.forma(cv([(-.26, .06), (-.22, .24), (-.06, .28), (.05, .16), (.02, .05), (.16, .045), (.16, .0), (-.20, .0)], 7), cor, .018, .014, .06, linha=l)
    membro(L, [(.08, .36), (.18, .28), (.27, .33)], [.09, .07, .055], cor, .022, ln, .008, .03); L.forma(cv([(-.02, .50), (.04, .62), (.16, .64), (.28, .57), (.335, .49), (.28, .42), (.14, .40), (.02, .42)], 8), cor, .024, .016, .07, linha=l); L.mancha(cv([(.20, .43), (.30, .47), (.30, .43), (.24, .41)], 5), CREME); L.mancha(bola(.325, .50, .018), '#7a3a34'); _olhinho(L, .175, .545, .030, REB, ln * .6); [L.linha(ab([(.27, .47), (.36, .46 + d), (.42, .45 + d * 2)]), [.008, .003], TINTA) for d in (-.02, .01)]


def macaco(L, ln=.014, cor='#5b4030'):
    """The spider monkey, hung by its tail from the origin, .95 down, a pod in its hand."""
    l = (ln, TINTA); cl = '#c79a6a'; E = mo.espiral(.06, .0, .07, .030, pi, 1.0, 26); L.forma(mo.fita(np.vstack([ab([(-.06, -.44), (-.20, -.34), (-.16, -.16), E[0]], 9)[:-1], E]), [.075, .065, .055, .045, .035]), cor, .020, .010, .03, linha=l)
    mao = lambda x, y, a, zz: [L.linha([(x, y), (x + cos(a + d) * .075, y + sin(a + d) * .075)], [.026, .014], cl) for d in (-.5, -.15, .2, .55)]
    membro(L, [(-.03, -.46), (-.20, -.52), (-.30, -.40), (-.40, -.46)], [.09, .062, .05, .04], mix(cor, TINTA, .3), .008, ln); mao(-.41, -.47, pi + .4, 0); membro(L, [(.10, -.78), (.26, -.74), (.36, -.60)], [.085, .06, .045], mix(cor, TINTA, .3), .008, ln); mao(.37, -.585, .9, 0)
    L.forma(cv([(-.10, -.40), (.02, -.40), (.10, -.52), (.15, -.70), (.10, -.82), (-.02, -.82), (-.10, -.68), (-.13, -.52)], 8), cor, .014, .020, .07, linha=l); L.forma(cv([(-.05, -.48), (.03, -.50), (.07, -.66), (.03, -.76), (-.04, -.66)], 7), cl, .018, .010, .05)
    membro(L, [(.0, -.44), (.17, -.46), (.24, -.33), (.35, -.36)], [.095, .065, .052, .042], cor, .024, ln); mao(.36, -.365, -.2, 0); membro(L, [(-.02, -.78), (-.20, -.80), (-.30, -.66)], [.09, .062, .046], cor, .024, ln); mao(-.305, -.645, 2.0, 0)
    H = L.em(.055, -.90, 1, .12); H.forma(cv([(-.10, -.02), (-.09, .08), (.0, .12), (.09, .08), (.105, -.01), (.05, -.09), (-.05, -.08)], 8), cor, .028, .018, .06, linha=l); H.forma(cv([(-.02, .055), (.05, .065), (.10, .02), (.115, -.045), (.06, -.095), (.0, -.06), (-.03, .0)], 7), cl, .034, .010, .04, linha=(ln * .7, TINTA)); H.forma(bola(-.075, .0, .032), cl, .034, .006, .02, linha=(ln * .7, TINTA)); _olhinho(H, .045, .022, .019, REB, ln * .6); H.linha(ab([(.05, -.055), (.08, -.062), (.11, -.045)]), ln * .8, TINTA); H.mancha(bola(.095, -.012, .008), TINTA); [H.linha(ab([(x, .10), (x + .01, .15), (x + .04, .17)]), [.022, .006], cor) for x in (-.04, 0, .04)]


def cacau(L, cor=BARRO, ln=.06):
    """A pod, a unit long, hung from its stalk at the origin."""
    L.linha([(0, .08), (0, -.06)], .08, '#5a3a24'); f = cv([(-.06, -.04), (-.24, -.24), (-.27, -.55), (-.12, -.88), (0, -1.0), (.12, -.88), (.27, -.55), (.24, -.24), (.06, -.04)], 7); L.forma(f, cor, .02, .02, .2, linha=(ln, TINTA)); [L.linha(ab([(0, -.06), (s * .15, -.45), (0, -.94)]), [.02, .05, .02], mix(cor, TINTA, .4), .7) for s in (-1, 0, 1)]


def peixe(L, c1=OCRE, c2=VERM, ln=.026, jeito=0):
    """A fish, a unit long."""
    l = (ln, TINTA); z = .008; L.forma(cv([(-.30, .0), (-.44, .12), (-.56, .20), (-.51, .0), (-.56, -.18), (-.44, -.10)], 6), c2, z, .006, .05, linha=l); [L.forma(cv(q, 6), c2, z, .006, .05, linha=l) for q in ([(-.14, .12), (-.10, .27), (.04, .29), (.14, .16)], [(-.08, -.12), (-.14, -.25), (.0, -.22), (.06, -.13)])]; f = cv([(-.34, .02), (-.16, .13), (.08, .18), (.28, .13), (.42, .02), (.30, -.10), (.08, -.15), (-.16, -.10), (-.34, -.04)], 8); L.forma(f, c1, z + .004, .016, .10, linha=l)
    with L.dentro(f): escamas_em(L, f, (-.36, -.16, .14, .18), .070, mix(c1, TINTA, .5), .010, -1); L.mancha(cv([(-.30, -.02), (.0, -.08), (.40, -.02), (.3, -.2), (-.3, -.2)], 6), CREME, .55); jeito and [L.linha(ab([(x, .2), (x - .03, 0), (x, -.2)]), .045, c2, alfa=.8) for x in (-.22, -.08, .06)]
    L.linha(ab([(.20, .15), (.155, .02), (.20, -.12)]), ln, TINTA, .6); L.forma(cv([(.10, .0), (-.02, -.02), (-.05, -.09), (.08, -.06)], 5), c2, z + .012, .006, .03, linha=(ln * .8, TINTA)); _olhinho(L, .30, .045, .034, REB, ln * .6); L.linha(ab([(.42, .015), (.36, -.02), (.33, -.05)]), ln * .8, TINTA)


def tartaruga(L, ln=.022):
    """A turtle swimming, a unit long."""
    l = (ln, TINTA); pl_ = PLUMA2; z = .006; L.forma(cv([(.28, .02), (.42, .10), (.55, .10), (.58, .03), (.50, -.04), (.32, -.08)], 7), pl_, z, .012, .05, linha=l); [L.forma(cv(q, 6), pl_, z, .008, .05, linha=l) for q in ([(.22, -.06), (.34, -.22), (.30, -.38), (.20, -.30), (.10, -.12)], [(-.24, -.05), (-.40, -.16), (-.48, -.28), (-.34, -.26), (-.14, -.12)], [(-.36, .02), (-.48, .02), (-.52, -.04), (-.36, -.06)])]
    f = cv([(-.38, -.06), (-.30, .16), (-.06, .28), (.18, .22), (.34, .04), (.32, -.08), (.0, -.13), (-.30, -.12)], 8); L.forma(f, OCRE, z + .006, .030, .16, linha=l)
    with L.dentro(f): [L.forma(cv(mo.poe([(cos(a) * .105, sin(a) * .098) for a in np.arange(6) * pi / 3], x, y), 2), COURO2, z + .016, .010, .04, linha=(ln * .8, TINTA)) for x, y in ((-.02, .09), (-.21, .05), (.17, .06))]; L.linha(ab([(-.40, -.04), (.0, -.075), (.36, -.02)]), .03, CREME); L.linha(ab([(-.40, -.02), (.0, -.055), (.36, .0)]), ln * .8, TINTA)
    _olhinho(L, .50, .055, .020, REB, ln * .6); L.linha([(.57, .02), (.50, .015)], ln * .7, TINTA)


def sapo(L, ln=.028, cor=PLUMA2):
    """A frog, sitting, a unit long."""
    l = (ln, TINTA); L.forma(cv([(.16, .30), (.24, .10), (.34, .02), (.22, .0), (.10, .10), (.06, .26)], 6), mix(cor, TINTA, .25), .006, .010, .04, linha=l); L.forma(cv([(-.46, .06), (-.38, .30), (-.10, .48), (.20, .60), (.44, .54), (.52, .42), (.38, .32), (.16, .24), (.02, .08), (-.20, .02)], 8), cor, .010, .026, .12, linha=l); L.forma(cv([(.50, .41), (.36, .32), (.16, .24), (.10, .16), (.26, .26), (.44, .34)], 6), CREME, .014, .006, .04); [L.mancha(bola(x, y, r), PLUMA3) for x, y, r in ((-.24, .30, .035), (-.08, .38, .04), (.06, .46, .03), (-.14, .22, .03))]
    L.forma(cv([(-.44, .04), (-.44, .20), (-.26, .28), (-.06, .16), (-.20, .06), (.08, .05), (.16, .0), (-.30, .0)], 7), cor, .020, .016, .06, linha=l); L.linha(ab([(.52, .43), (.38, .40), (.26, .42)]), ln * .8, TINTA, .5); L.forma(bola(.30, .60, .080), OCRE, .026, .014, .05, linha=l); L.mancha(bola(.32, .60, .036), TINTA)


# ------------------------------ plants ------------------------------
AGAVE = '#4f9a86'
def maguey(L, seed=1, n=9, ln=.014, flor_=False):
    """The maguey, 1 high: thick blue leaves out of one heart, each with its thorns."""
    g = np.random.default_rng(seed)
    if flor_: L.linha([(0, .5), (.02, 1.35)], [.05, .03], '#8a9a4a', .5); [folha(L, (.01, 1.05 + k * .09), pi / 2 + s * 1.1, .16, .05, OCRE, .008, -s * .5, ln * .8) for k in range(3) for s in (-1, 1)]
    ord_ = sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2) % 2 * 9 - abs(i - (n - 1) / 2) * 0 + (i % 2))
    for i in list(range(0, n, 2)) + list(range(1, n, 2)):
        a = .30 + (pi - .60) * i / (n - 1); c = (AGAVE, mix(AGAVE, CREME, .22))[i % 2]; K = (.92 + .16 * sin(a)) * g.uniform(.92, 1.06); s = 1 if a < pi / 2 else -1; b = (cos(a) * .10, .02); t = np.linspace(0, 1, 14); an = a - s * .10 + s * .42 * t; P = np.stack([b[0] + np.concatenate([[0], np.cumsum(np.cos(an[1:]))]) * K / 13, b[1] + np.concatenate([[0], np.cumsum(np.sin(an[1:]))]) * K / 13], 1); W = lambda u: .165 * (min(1, .72 + u * .9) if u < .4 else max(.012, 1 - ((u - .4) / .6) ** 1.6)) + .004
        A, B = fio(P, 1, .5), None; T_ = np.gradient(P, axis=0); T_ /= np.hypot(*T_.T)[:, None]; N_ = np.stack([-T_[:, 1], T_[:, 0]], 1)
        for q in (-1, 1): [L.forma([P[k] + N_[k] * q * W(t[k]) * .46 - T_[k] * .018, P[k] + N_[k] * q * (W(t[k]) * .46 + .030) + T_[k] * .012, P[k] + N_[k] * q * W(t[k]) * .46 + T_[k] * .018], '#7a3324', .006 + .002 * (i % 2), .002, .01) for k in range(2, 12)]
        L.forma(mo.fita(P, W, (1, 0)), c, .008 + .004 * (i % 2), .012, .06, linha=(ln, TINTA)); L.linha(P[1:12], [.012, .034, .010], mix(c, CREME, .35)); L.linha(P[-2:] + T_[-2:] * .01, [.020, .008], TINTA)


def nopal(L, ln=.016, seed=3):
    """The prickly pear, 1.1 high, its red fruit and yellow flower."""
    def pa(x, y, a, k, z): G = L.em(x, y, k, a); f = cv([(0, 0), (.12, .10), (.20, .28), (.17, .46), (0, .54), (-.17, .46), (-.20, .28), (-.12, .10)], 7); G.forma(f, (PLUMA2, '#5aa06a')[int(z * 1000) % 2], z, .016, .09, linha=(ln / k, TINTA)); [(G.linha([(px - .016, py - .012), (px + .016, py + .014)], .010, CREME), G.linha([(px - .016, py + .014), (px + .016, py - .012)], .010, CREME)) for px, py in ((0, .12), (-.08, .20), (.08, .20), (0, .28), (-.11, .33), (.11, .33), (0, .43), (-.07, .44), (.08, .43))]; return lambda t, r=.54: G.p([(sin(t) * .21, .28 + cos(t) * .26)])[0]
    a = pa(0, 0, 0, 1.0, .006); b = pa(-.13, .42, .62, .82, .009); c = pa(.12, .44, -.58, .86, .010); d = pa(-.34, .74, .25, .62, .013); e = pa(.36, .80, -.12, .66, .014); f_ = pa(-.02, .50, .05, .78, .017)
    def fruto(x, y, a, fl): G = L.em(x, y, 1, a); fl and [G.forma(cv([(0, .08), (s * .05, .15), (s * .02, .17), (0, .13)], 4), OCRE2, .018, .004, .01, linha=(ln * .7, TINTA)) for s in (-1, 1)]; G.forma(cv([(-.030, 0), (-.042, .05), (-.026, .095), (.026, .095), (.042, .05), (.030, 0)], 6), VERM, .022, .010, .03, linha=(ln * .9, TINTA))
    for x, y, a_, fl in ((-.48, 1.03, .45, 1), (-.38, 1.06, .1, 0), (.36, 1.13, -.05, 1), (.47, 1.10, -.4, 0), (.02, .92, 0, 1), (.12, .88, -.4, 0), (-.10, .89, .4, 0), (.56, .98, -.8, 0)): fruto(x, y, a_, fl)


def milho(L, ln=.012, vira=0):
    """The maize, 1.5 high: its hanging leaves, two ears with their silk, the tassel."""
    L.forma(mo.fita(ab([(0, 0), (.02, .7), (0, 1.30)]), [.056, .044, .024]), '#7fa04a', .008, .008, .02, linha=(ln, TINTA)); [L.linha(ab([(-.012, y), (.02, y - .01), (.045, y)]), .012, '#3f6a30') for y in (.3, .6, .9)]
    for y, s, K, c in ((.12, -1, .60, PLUMA2), (.30, 1, .66, '#5aa06a'), (.52, -1, .66, '#5aa06a'), (.74, 1, .58, PLUMA2), (.96, -1, .46, PLUMA2), (1.10, 1, .36, '#5aa06a')): folha(L, (.01, y), pi / 2 - s * .55, K, .085, c, .010, -s * 1.9, ln)
    for y, s in ((.56, 1), (.78, -1)): G = L.em(.02, y, 1, -s * .42); f = cv([(-.040, 0), (-.062, .11), (-.034, .24), (0, .275), (.034, .24), (.062, .11), (.040, 0)], 7); G.forma(f, OCRE, .018, .014, .04, linha=(ln, TINTA)); [G.linha([(x, .03), (x * .8, .23)], .006, COURO2) for x in (-.03, 0, .03)]; [G.linha([(-.05, yy), (.05, yy)], .005, COURO2) for yy in np.linspace(.04, .23, 9)]; [G.linha(ab([(0, .26), (k * .03, .32), (k * .06, .30 + .02 * abs(k))]), [.012, .006], VERM2) for k in (-1.4, -.6, .4, 1.3)]; [folha(G, (q * .015, -.01), pi / 2 + q * .55, .19, .055, PLUMA2, .022, -q * .75, ln * .9) for q in (-1, 1)]
    for k in (-.5, -.22, .06, .34, .6): L.linha(ab([(0, 1.28), (sin(k) * .10, 1.28 + cos(k) * .12), (sin(k * 1.4) * .22, 1.28 + cos(k * 1.4) * .20)]), [.034, .042, .020], TINTA); L.linha(ab([(0, 1.28), (sin(k) * .10, 1.28 + cos(k) * .12), (sin(k * 1.4) * .22, 1.28 + cos(k * 1.4) * .20)]), [.012, .022, .008], OCRE)


def tagete(L, n=3, ln=.012, cor='#d9812a'):
    """The marigolds, .6 high."""
    for i, (x, h) in enumerate(((-.12, .40), (.10, .52), (.0, .30), (.24, .34), (-.26, .28))[:n]): L.linha(ab([(x * .3, 0), (x * .6, h * .5), (x, h)]), .016, PLUMA3, .4); [folha(L, (x * .6, h * (.35 + .22 * k)), pi / 2 - s * 1.0, .10, .032, PLUMA2, .006, -s * .3, ln * .8) for k, s in enumerate((-1, 1))]; [L.forma(bola(x, h + .02 + r * .1, r, r * .86, n=18), c, z, .008, .02, linha=(ln, TINTA)) for r, c, z in ((.092, cor, .010), (.056, OCRE, .014), (.024, OCRE2, .018))]; [L.linha([(x + cos(a) * .054, h + .025 + sin(a) * .046), (x + cos(a) * .074, h + .025 + sin(a) * .064)], .004, TINTA) for a in np.arange(9) * pi / 4.5]


def juncos(L, n=6, seed=2, ln=.010, alto=1.):
    """Cattails at the water's edge."""
    g = np.random.default_rng(seed)
    for i in range(n): x = (i - n / 2) * .065 + g.normal(0, .01); h = alto * g.uniform(.65, 1.05); t = g.normal(0, .10); L.linha(ab([(x, 0), (x + t * .4, h * .55), (x + t, h)]), [.014, .010], PLUMA3, .4); folha(L, (x, 0), pi / 2 - t * 2 + g.normal(0, .12), h * .8, .030, (PLUMA2, '#5aa06a')[i % 2], .007, g.normal(0, .35), ln); i % 2 or L.forma(mo.fita([(x + t * .86, h * .86), (x + t, h * 1.04)], .036), '#7a4526', .012, .010, .02, linha=(ln, TINTA))


# ------------------------------ the sheet to look at ------------------------------
def folha_de_contato(arq):
    T = Tela(6.4, 4.4, 2048, 1408, '#e0bf86', 2, False, False, 3); T.pena = .3
    onca(T.em(1.1, .15)); quetzal(T.em(3.6, 3.4)); arara(T.em(5.2, 3.3)); quetzal(T.em(5.9, 2.9), False); colibri(T.em(2.6, 2.4, .5)); borboleta(T.em(3.4, 2.5, .45)); garca(T.em(2.5, .15)); veado(T.em(3.4, .15)); coelho(T.em(4.3, .15, .5)); macaco(T.em(4.4, 2.5)); cacau(T.em(3.95, 2.2, .3)); peixe(T.em(4.9, .3, .5)); peixe(T.em(4.9, .65, .4), TURQ, OCRE, jeito=1); tartaruga(T.em(5.6, .35, .55)); sapo(T.em(5.95, .7, .3)); maguey(T.em(5.6, 1.2, .8), flor_=True); nopal(T.em(4.9, 1.1, .8)); milho(T.em(2.3, 2.75, 1.)); tagete(T.em(3.0, 1.5), 5); juncos(T.em(4.0, .9, .8)); G = T.em(2.9, 3.7, .3); flor(G); roseta(T, 3.4, 3.95, .16)
    a = _pr(T).assa(); ver(a, arq)


def _pr(T): return pronto(T, .1, .08, .05)
if __name__ == '__main__': folha_de_contato(os.path.join(DIR, 'figuras.png'))
