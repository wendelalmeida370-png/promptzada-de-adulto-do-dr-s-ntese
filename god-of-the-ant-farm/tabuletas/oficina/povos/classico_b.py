# classico_b: the beasts, the heroes and the omens of the First Cities, inlaid in shell, lapis, carnelian and gold — tiamat humbaba anzu touroceu
# escorpiao lamassu lanceiro cobra destino diluvio. One function each; the stones, the seams and the hand they share are in classico_b_pecas.py.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from classico_b_pecas import *

TUDO = caixa(-.02, -.02, LARG + .02, ALTO + .02)


# ------------------------------ Tiamat ------------------------------
def _dragoa(T, x, y, k, g):
    """The head of the mother of dragons, looking to +x (one unit long): the frill of fins, the horns, the open jaws."""
    with T.em(x, y, k, g, True):
        for a, L in ((2.30, .52), (2.66, .62), (3.02, .64), (3.38, .60), (3.74, .52), (4.10, .42)):   # (the frill: a web between ribs)
            b = a + .38; e = lambda q, l: (.02 + l * cos(q), .02 + l * sin(q)); m = (a + b) / 2
            T.peca(ab([e(a, .05), e(a, L * .6), e(a, L), e(m, L * .80), e(b, L * .92), e(b, L * .5), e(b, .05)], 6), 'turquesa' if L > .5 else 'turquesa2', .006, .004, .05)
            for q in (.33, .66): T.risco([e(a + .38 * q, L * .28), e(a + .38 * q, L * .78)], [.006, .010], RISCO, .5, .6)
        for a, L in ((2.30, .58), (2.66, .70), (3.02, .73), (3.38, .68), (3.74, .60), (4.10, .50), (4.46, .38)):
            T.peca(fita([(.02 + .10 * cos(a), .02 + .10 * sin(a)), (.02 + L * .6 * cos(a + .03), .02 + L * .6 * sin(a + .03)), (.02 + L * cos(a), .02 + L * sin(a))], [.050, .036, .008]), 'cornalina', .009, .004, .012)
        T.peca(fita([(.16, .24), (-.02, .36), (-.24, .40), (-.50, .33)], [.12, .10, .07, .010]), 'ouro2', .010, .005, .03)
        boca = [(.10, -.02), (.40, .02), (.95, .03), (.90, -.22), (.60, -.26), (.30, -.18), (.08, -.10)]
        T.peca(cv(boca, 6), 'cornalina2', .004, .001, .02)
        T.peca(fita([(.20, -.10), (.45, -.15), (.66, -.13), (.86, -.17), (1.02, -.08)], [.09, .09, .07, .045, .008]), 'cornalina3', .007, .004, .03)
        mand = [(-.04, -.06), (.00, -.17), (.16, -.265), (.42, -.345), (.66, -.385), (.80, -.42), (.90, -.385), (.965, -.265), (.88, -.262), (.66, -.285), (.44, -.23), (.24, -.14), (.10, -.06)]
        for t, q in ((.90, .15), (.79, .075), (.70, .07), (.61, .07), (.52, .065), (.43, .05)):  # (the lower teeth stand behind the lip)
            b = -.285 + (.90 - t) * .20; T.peca([(t - .026, b - .03), (t + .014, b + q), (t + .026, b - .03)], 'osso', .008, .002, .012, .0008)
        for t, L in ((.20, .16), (.40, .20), (.60, .17)): b = -.27 - (t - .16) * .27; T.peca(fita([(t, b + .03), (t - .05, b - L * .5), (t - .16, b - L)], [.075, .050, .006]), 'cornalina3', .006, .003, .02)
        with T.corpo((cv(mand, 6), .014, .06)):
            T.peca(cv(mand, 6), 'concha2', .008, .002, .02)
            with T.dentro(cv(mand, 6)):
                for j in range(-3, 9): T.peca(mo.poe(cv(lingua(.13, .10, .3), 4), .70 - j * .080, max(-.40, -.355 + j * .026) + (.012 if j % 2 else 0), pi - .22), 'concha' if j % 2 else 'nacar', .0094 + j * .0003, .003, .02, .0009)
        face = [(-.10, .06), (-.02, .22), (.12, .30), (.27, .315), (.42, .275), (.56, .205), (.70, .185), (.82, .215), (.94, .20), (1.02, .11), (1.02, .02), (.96, -.055), (.88, -.02), (.80, .005),
               (.66, .02), (.48, -.02), (.30, -.07), (.14, -.11), (.0, -.10)]
        for t, q in ((.955, .17), (.84, .075), (.75, .095), (.66, .075), (.57, .08), (.48, .07), (.39, .065), (.30, .05)):
            b = float(np.interp(t, [.3, .48, .66, .80, .92, 1.], [-.05, .0, .035, .02, .0, .0])); T.peca([(t - .030, b + .03), (t - .012, b - q), (t + .028, b + .03)], 'osso', .009, .002, .012, .0008)
        with T.corpo((cv(face, 8), .022, .13), (cv([(.70, .10), (.80, .20), (.94, .18), (1.0, .10), (.90, .04)], 6), .008, .05)):
            T.peca(cv(face, 8), 'concha', .010, .003, .02)
            with T.dentro(cv(face, 8)):                                 # (scales over the cheek and up the muzzle)
                for i in range(6):
                    for j in range(5): T.peca(mo.poe(cv(lingua(.135, .098, .3), 4), .22 - (4 - j) * .082 + .03 + (i % 2) * .035, -.09 + i * .068, pi + .1), ('concha', 'nacar', 'concha2')[(i + j) % 3], .0110 + j * .0003, .003, .02, .0009)
                for i in range(3):
                    for j in range(6 - i): T.peca(mo.poe(cv(lingua(.10, .072, .3), 4), .80 - j * .075 - i * .03, .155 - i * .048 + j * .010, pi), 'concha' if (i + j) % 2 else 'nacar', .0125 + j * .0004, .002, .010, .0008)
            beico = ab([(1.02, .05), (.96, -.030), (.88, .0), (.80, .022), (.66, .037), (.48, -.0), (.30, -.05), (.14, -.09), (.0, -.08)], 6); T.peca(mo.fita(beico, .036), 'concha2', .0145, .004, .012)
            T.peca(cv([(.86, .12), (.90, .185), (.965, .165), (.965, .10), (.91, .085)], 6), 'concha2', .0145, .005, .015); T.tinta(mo.poe(bola(0, 0, .032, .014), .925, .130, .6), BETUME, 1, 1)
        T.peca(cv([(.10, .05), (.20, .24), (.42, .23), (.60, .10), (.42, .03), (.22, .0)], 6), 'turquesa2', .0155, .003, .02)
        olho(T, .355, .115, .125, -.20, 'ambar', .0185, 'osso', abre=.50, olhar=(.12, .02), fenda=.10, ir=.42)
        T.peca(cv([(.06, .16), (.18, .28), (.38, .275), (.54, .175), (.66, .065), (.54, .115), (.38, .165), (.20, .175)], 6), 'ouro', .022, .005, .02)   # (the brow, drawn down)
        for q in (.24, .34, .44): T.risco(ab([(q, .275 - (q - .24) * .3), (q + .03, .215 - (q - .24) * .3)], 3), [.006, .012], RISCO, .8, .8)
        H = [(.20, .27), (.06, .44), (-.18, .53), (-.52, .50)]; T.peca(fita(H, [.15, .125, .085, .010]), 'ouro', .017, .007, .04)
        for t in np.linspace(.12, .75, 8): q = ab(H, 10); i = int(t * 29); d, N = normal(q); w = .068 * (1 - t * .6); T.risco(ab([q[i] - N[i] * w, q[i] + d[i] * .02, q[i] + N[i] * w], 4), [.005, .012, .005], RISCO, .8, .8)
        T.peca(fita([(.97, .02), (1.08, -.02), (1.14, -.14), (1.10, -.26)], [.030, .024, .018, .006]), 'cornalina3', .020, .002, .01)     # (a barbel)


def _bicho(T, x, y, k, jeito, vira=False, g=0.):
    """One of the eleven: a small monster out of the foam, looking to +x (one unit from throat to snout)."""
    c1, c2, tipo = jeito; f = dict(red=.0024, jun=.0010)
    with T.em(x, y, k, g, vira):
        T.peca(fita([(-.30, -.75), (-.34, -.28), (-.12, .10), (.12, .22)], [.62, .50, .42, .40]), c1, .0, omb=.10, **f)
        for j in range(3): T.risco(ab([(-.60 + j * .10, -.46 + j * .20), (-.40 + j * .10, -.38 + j * .22), (-.20 + j * .10, -.44 + j * .20)], 4), .03, RISCO, .5, .8)
        if tipo in ('chifre', 'touro', 'dragao'): T.peca(fita([(.02, .36), (-.06, .66), (-.30, .84)] if tipo != 'touro' else [(.06, .36), (-.12, .62), (.10, .92)], [.16, .12, .03]), 'ouro', .0005, omb=.04, **f)
        if tipo in ('leao', 'cao'):
            for a in np.linspace(1.4, 3.9, 6) if tipo == 'leao' else (): T.peca(mo.poe(cv(lingua(.46, .26, .7), 4), .04 + .16 * cos(a), .14 + .16 * sin(a), a), 'cornalina', .0002, omb=.05, **f)
            T.peca(cv([(-.10, .34), (-.16, .70), (.14, .42)], 3), c2, .001, omb=.05, **f)
        if tipo == 'peixe': T.peca(cv([(-.05, .34), (-.42, .74), (-.44, .40), (-.62, .22), (-.36, .02)], 4), 'turquesa4', .0002, omb=.05, **f)
        if tipo == 'ave': [T.peca(fita([(-.02, .34), (-.12 - i * .14, .60), (-.34 - i * .16, .74 - i * .20)], [.10, .11, .04]), 'lapis4', .0002, omb=.04, **f) for i in range(3)]
        T.peca(cv([(-.18, .14), (-.06, .40), (.20, .44), (.50, .30), (.80, .24), (.84, .10), (.50, .08), (.20, .04), (-.05, -.02)] if tipo != 'ave' else [(-.16, .12), (-.04, .40), (.22, .42), (.44, .30), (.40, .10), (.10, .0)], 5), c1, .002, omb=.09, **f)
        if tipo == 'ave': T.peca(cv([(.38, .34), (.66, .30), (.84, .06), (.60, .12), (.36, .10)], 5), 'ouro', .0022, omb=.05, **f)
        else: T.peca(cv([(-.04, .0), (.24, .02), (.72, -.02), (.70, -.14), (.36, -.18), (.04, -.14)], 5), c2, .001, omb=.06, **f); [T.peca([(t - .05, .09), (t, -.05), (t + .05, .09)], 'osso', .0024, .001, .02, .0006) for t in (.42, .56, .70)]
        T.peca(bola(.20, .25, .080), 'osso', .004, .002, .03, .0008); T.tinta(bola(.225, .25, .044), BETUME)


def _onda(T, P, larg, pedras, z, crista=None):
    """A wave in bands: strips one under the other along its crest P, each of its own stone; crista: the stone of its foam edge."""
    P = ab(P, 14); N = normal(P)[1]; y = 0.
    base = np.vstack([P, [(P[-1][0], -.1), (P[0][0], -.1)]])
    T.peca(base, pedras[-1], z - .002, .001, .01)
    for i, w in reversed(list(enumerate(larg))):
        o = sum(larg[:i]) + w / 2; Q = P - N * o
        with T.dentro(base): T.peca(mo.fita(Q, w * 1.04, (0, 0)), pedras[i % len(pedras)], z + .0004 * (len(larg) - i), .003, w * .5)
    if crista: T.peca(mo.fita(P, .013), crista, z + .006, .004, .006)


def tiamat():
    T = Peca(11)
    def ceu(x, y, r):
        d = hypot(x - .36, y - .60); k = d + r.normal(0, .05)
        return ('turquesa4', .1) if k < .20 else ('turquesa', 0) if k < .30 else ('lapis4', 0) if k < .40 else ('lapis', 0) if k < .54 else 'lapis2' if r.random() < .8 else 'lapis3'
    fiadas(T, arco(.36, .60), (0, tau_), (.04, .90), .036, .022, ceu, 0., raio=True)
    # the coils that rise behind
    esc = lambda a, b, c: lambda u, v, i, j: (a if v < .35 else b, -.02) if (i + j) % 5 else (c, 0)
    C1 = ab([(-.10, .10), (-.02, .34), (.10, .44), (.22, .36), (.26, .10)], 16); W1 = lambda u: .125
    nad = lambda P, w, c, z, n, s_=1: [T.peca(mo.poe(cv([(-.030, -.012), (-.004, c * .7), (.026, c), (.022, c * .4), (.026, -.012)], 4), *(q + A([-d[1], d[0]]) * w(u) * .46 * s_),
           atan2(d[1], d[0]) + (0 if s_ > 0 else pi)), 'cornalina' if i % 2 else 'cornalina3', z, .004, .010) for i, (q, d, u) in enumerate(zip(*anda(P, n=n)))]
    nad(C1, W1, .050, .004, 13)
    with T.corpo((mo.fita(C1, .125), .014, .06)): escamado(T, C1, W1, esc('nacar2', 'nacar3', 'turquesa'), .003, .021, .22, lado=1, pv='nacar2')
    C2 = ab([(.90, .20), (.80, .50), (.70, .62), (.66, .50), (.70, .10)], 16)
    # the neck, from the wave to the head
    P = ab([(.52, -.06), (.655, .12), (.675, .30), (.56, .44), (.485, .56), (.50, .675), (.465, .745)], 18); W = lambda u: .185 - .070 * u
    nad(P[8:-6], lambda u: .180 - .060 * u, .070, .006, 17, -1)
    with T.corpo((mo.fita(P, [W(t) for t in np.linspace(0, 1, 9)]), .022, .085)): escamado(T, P, W, esc('concha', 'concha', 'nacar'), .008, .026, .26, lado=-1, pv='nacar')
    _dragoa(T, .47, .655, .335, .30)
    # the wave, the foam, the eleven
    _onda(T, [(-.05, .33), (.10, .27), (.26, .19), (.42, .17), (.60, .22), (.74, .30), (.86, .33)], [.022, .020, .026, .020, .034, .03], ['nacar', 'turquesa4', 'turquesa', 'turquesa2', 'lapis', 'turquesa3'], .012, 'osso')
    for x, y, R, s_ in ((.24, .205, .040, 1), (.115, .275, .058, 1), (.60, .235, .040, -1), (.725, .315, .058, -1)): onda_garra(T, x, y, R, s_, 'turquesa2', .019)
    J = [('cornalina', 'cornalina2', 'dragao'), ('ambar', 'cornalina', 'leao'), ('verde4', 'verde', 'peixe'), ('osso', 'cornalina3', 'chifre'), ('lapis4', 'lapis', 'ave'), ('cornalina3', 'cornalina', 'touro'),
         ('concha', 'cornalina2', 'cao'), ('ametista', 'ametista2', 'chifre'), ('ambar', 'cornalina3', 'dragao'), ('verde', 'verde2', 'peixe'), ('cornalina', 'cornalina2', 'leao')]
    for i in (0, 10, 2, 8, 4, 6, 1, 9, 3, 7, 5):
        x = .055 + i * .069; y = .165 - .050 * sin(i / 10 * pi) + (.022 if i % 2 else 0); T.z0 = .020 + (.003 if i % 2 == 0 else 0); _bicho(T, x, y, .062 + (.006 if i % 3 == 0 else 0), J[i], True, .15 * ((i % 3) - 1)); T.z0 = 0
    _onda(T, [(-.05, .115), (.06, .125), (.16, .085), (.27, .095), (.38, .06), (.50, .085), (.61, .07), (.72, .115), (.85, .11)], [.018, .018, .022, .03], ['turquesa4', 'turquesa', 'turquesa2', 'lapis2'], .030, 'osso')
    for x, y, R, s_ in ((.10, .085, .030, 1), (.24, .060, .026, 1), (.40, .040, .024, 1), (.56, .055, .026, -1), (.70, .080, .030, -1)): onda_garra(T, x, y, R, s_, 'turquesa', .035)
    return T.pronta()


# ------------------------------ Humbaba ------------------------------
def _cedro(T, x, y0, y1, w, z, seed=0):
    """A cedar's trunk: long plates of bark, two and three abreast."""
    r = np.random.default_rng(seed)
    with T.corpo((caixa(x - w / 2, y0, x + w / 2, y1), .016, w * .5)):
        for i in range(3):
            y = y0 - r.uniform(0, .10); a = x - w / 2 + w * i / 3
            while y < y1:
                h = r.uniform(.12, .20); q = cv([(a + .002, y), (a + w / 3, y + .012), (a + w / 3 + r.uniform(-.006, .006), y + h * .5), (a + w / 3, y + h), (a, y + h - .012), (a + r.uniform(-.006, .006), y + h * .5)], 5)
                T.peca(q, ('#6b4028', '#7a4a2c', '#573222')[r.integers(3)], z, .003, .012); T.risco(ab([(a + w * .16, y + h * .15), (a + w * .19, y + h * .5), (a + w * .15, y + h * .85)], 5), [.001, .003, .001], RISCO, .8, .8); y += h


def _galho(T, x, y, L, g, z, vira=False, k=1.):
    """A bough of cedar: flat shelves of short needles hung from a drooping stem."""
    with T.em(x, y, 1, g, vira):
        P = ab([(0, 0), (L * .4, L * .05), (L * .8, -.01), (L, -L * .10)], 10); Q, d, U = anda(P, n=int(L / (.019 * k)))
        for i in range(len(Q) - 1, -1, -1):
            c = .075 * k * (1 - U[i] * .45)
            for s_, a in ((1, .95), (-1, -1.05)):
                T.peca(mo.poe(cv(lingua(c, .024 * k, .8), 4), Q[i][0], Q[i][1], atan2(d[i][1], d[i][0]) + a), ('verde', 'verde2', 'verde4')[(i * 2 + (s_ > 0)) % 3]
                       if (i + s_) % 4 else 'verde2', z + .0002 * (len(Q) - i), .002, .008, .0009)
        T.peca(mo.fita(P, [.012 * k, .004 * k]), '#6a3d26', z + .010, .002, .004)


def humbaba():
    T = Peca(23); cx, cy = .425, .50
    veus = ['osso', 'ambar', 'ouro2', 'verde4', 'verde', 'verde2', 'verde3']                 # (seven veils of light, from the head outward)
    T.peca(TUDO, 'betume', 0, 0, .01, 0)
    for i, v in enumerate(veus):
        a = .236 + i * .050
        fiadas(T, lambda u, w: (cx + w * np.cos(u) * (1 + .035 * np.cos(9 * u)), cy + w * np.sin(u) * 1.06 * (1 + .035 * np.cos(9 * u))), (0, tau_), (a, a + .036), .034, .036, v, .0100 - i * .0012,
               raio=True, junta=.0010, solta=.03, red=.0018, omb=.010)
        n = int(tau_ * a / .030)
        [T.peca(bola(cx + (a + .043) * (1 + .035 * cos(9 * q)) * cos(q), cy + (a + .043) * 1.06 * (1 + .035 * cos(9 * q)) * sin(q), .0060), 'ouro'
               if i % 2 == 0 else 'nacar', .010 - i * .0012, .002, .005, .0007) for q in np.arange(n) * tau_ / n]
    # the mane and the great coat, tuft over tuft
    T.z0 = .010
    for R, n, L, c in ((.205, 30, .100, 'verde3'), (.185, 27, .088, 'ebano'), (.165, 24, .078, 'verde2')):
        for i in range(n): q = tau_ * (i + .5 * (n % 2)) / n; T.peca(mo.poe(cv(lingua(L, .042, .8), 4), cx + R * .92 * cos(q), cy + .02 + R * 1.08 * sin(q), q), c, .002 + (.21 - R) * .06, .004, .016)
    ombro = cv([(.02, -.05), (.06, .13), (.18, .25), (.30, .30), (.55, .30), (.68, .25), (.80, .14), (.84, -.05)], 8)
    with T.corpo((ombro, .016, .12)):
        T.peca(ombro, 'ebano', .003, .001, .02)
        tufos(T, ombro, [ab([(-.02, .30 - i * .052 + .0), (.20, .33 - i * .052), (.42, .27 - i * .052), (.64, .33 - i * .052), (.86, .30 - i * .052)], 10) for i in range(7)], .046, .085,
              lambda i, j, u: ('verde2', 'verde3', 'ebano', 'verde')[(i * 2 + j) % 4], .004, ponta=.7)
    # the face, all one winding: brow, cheek, moustache, chin
    T.z0 = .020
    rosto = cv([(0, .275), (.12, .265), (.205, .19), (.235, .06), (.225, -.09), (.175, -.215), (.09, -.285), (0, -.300), (-.09, -.285), (-.175, -.215), (-.225, -.09), (-.235, .06), (-.205, .19), (-.12, .265)], 8)
    with T.em(cx, cy + .015, .83):
        with T.corpo((rosto, .020, .13)):
            T.peca(rosto, '#5a2015', 0, .002, .02); m, z, w = '#b9a877', .003, .036; m2 = '#d2c597'
            boca = cv([(-.135, -.175), (-.075, -.118), (0, -.108), (.075, -.118), (.135, -.175), (.095, -.215), (0, -.222), (-.095, -.215)], 7); T.peca(boca, 'betume', .001, .001, .02)
            with T.dentro(boca):
                for i in range(8): a = -.105 + i * .030; T.peca(cv([(a - .014, -.105), (a + .014, -.105), (a + .012, -.150 - (.022 if i in (1, 6) else 0)), (a, -.158 - (.030 if i in (1, 6) else 0)), (a - .012, -.150)], 4), 'osso', .003, .003, .01, .0008)
                for i in range(7): a = -.09 + i * .030; T.peca(cv([(a - .013, -.225), (a + .013, -.225), (a + .011, -.186 + (.018 if i in (0, 6) else 0)), (a, -.180 + (.026 if i in (0, 6) else 0)), (a - .011, -.186)], 4), 'osso', .0025, .003, .01, .0008)
            for v in (False, True):
                with T.em(0, 0, 1, 0, v):
                    olho(T, .096, .026, .052, .24, 'cornalina3', .004, 'ouro', abre=.50, olhar=(-.06, -.04), ir=.50)
                    voltas_ = [  # (each a winding of the one thread)
                        [(.012, .235), (.045, .262), (.075, .240), (.070, .200), (.045, .180), (.040, .150), (.065, .130), (.105, .135), (.115, .165), (.105, .200), (.120, .235), (.150, .225), (.160, .190), (.150, .155), (.165, .125), (.200, .120)],
                        [(.016, .034), (.040, .062), (.090, .088), (.150, .104), (.192, .070), (.195, .010), (.180, -.035), (.140, -.052), (.095, -.040), (.060, -.030), (.036, -.010)],
                        [(.022, -.082), (.062, -.094), (.110, -.112), (.150, -.150), (.158, -.190), (.130, -.232), (.090, -.244), (.045, -.250), (0, -.254)],
                        [(.215, .085), (.226, .020), (.218, -.060), (.180, -.082), (.150, -.090), (.166, -.120), (.194, -.140), (.186, -.210), (.120, -.268), (.050, -.288), (0, -.292)]]
                    for i, q in enumerate(voltas_):
                        q = ab(q, 7); T.peca(mo.fita(q, w * (1. if i < 3 else .85), (1, 0 if i > 1 else 1)), (m, m2, m2, m)[i], z + (.001 if i == 1 else 0), .0055, w * .5, .0012); T.risco(q[2:-2], .0022, '#4a3a20', .7, .7)
                    T.peca(cv([(.0, -.040), (.030, -.030), (.052, -.050), (.048, -.080), (.020, -.090), (0, -.085)], 5), m2, z + .004, .006, .02); T.tinta(bola(.024, -.080, .010, .006), BETUME, 1, 1)
            T.peca(fita([(0, .20), (.012, .165), (-.010, .13), (.008, .095), (0, .05), (0, -.03)], [.030, .034, .036, .038, .040, .052]), m, z + .003, .007, .02)
            [T.risco(ab([(-.016, .17 - i * .034), (0, .163 - i * .034), (.016, .17 - i * .034)], 4), [.001, .003, .001], '#4a3a20', .7, .8) for i in range(5)]
    # the hands that part the cedars
    T.z0 = .016
    for x, v, h in ((.040, False, .37), (.775, True, .45)):
        _cedro(T, x, -.02, .92, .105, .002, 5 + v)
        T.z0 = .032; s_ = -1 if v else 1
        with T.em(x + s_ * .088, h, 1, 0, v):
            for i, L in enumerate((.92, 1.08, 1.02, .82)):              # (four fingers round the trunk, their claws)
                y = .062 - i * .043; g_ = .10 - i * .07; P = [(.040, y - .006), (.0, y + .004), (-.052 * L, y + g_ * .05), (-.088 * L, y - .010 + g_ * .08)]
                unha = fita([(-.070 * L, y - .004), (-.096 * L, y - .014), (-.108 * L, y - .042)], [.030, .023, .004])
                T.peca(fita(P, [.046, .047, .041, .032]), '#a89c6e', .0012, .008, .02); T.peca(unha, 'ouro', .0032, .005, .012)
                for t in (-.046, -.040): T.risco(ab([(t * L, y + .016), (t * L - .005, y), (t * L, y - .016)], 4), .0022, RISCO, .7, .7)
            dorso = cv([(.004, .066), (.030, .088), (.085, .078), (.130, .020), (.110, -.080), (.045, -.100), (.006, -.080), (.016, -.050), (.004, -.028), (.014, -.006), (.002, .016), (.014, .040)], 6)
            with T.corpo((dorso, .010, .04)):
                T.peca(dorso, '#b3a778', .0024, .004, .02)
                for i in range(4): y = .058 - i * .043; T.risco(ab([(.020, y), (.055, y - .006 - i * .004), (.095, y * .6 - .014)], 5), [.002, .005, .002], RISCO, .6, .7)
            linhas = [ab([(.070 + i * .006, .056 - i * .030), (.108 + i * .006, .044 - i * .030), (.150 + i * .006, .041 - i * .03)], 5) for i in range(10)]
            tufos(T, None, linhas, .034, .060, lambda i, j, u: ('verde2', 'verde3', 'ebano', 'verde')[(i * 2 + j) % 4], .0045, -pi / 2 + .20)
        T.z0 = .016
    T.z0 = .034
    for x, y, L, g, v in ((-.02, .115, .26, .10, False), (.82, .125, .27, -.08, True), (.10, .035, .24, .05, False), (.72, .030, .25, -.02, True), (.84, .80, .22, -.30, True), (.84, .885, .30, -.10, True)): _galho(T, x, y, L, g, 0, v)
    return T.pronta()


# ------------------------------ Anzu ------------------------------
def _leao(T, x, y, k, g=0., vira=False, juba=('cornalina2', 'cornalina', 'ambar'), pele='ambar', z=.012, boca_=1., colar=True):
    """The head of a roaring lion looking to +x, from the nape to the nose one unit; its mane in three rows of flames."""
    with T.em(x, y, k, g, vira):
        for R, n, L, c, a0, a1 in ((.30, 15, .46, juba[0], 1.00, 5.35), (.24, 13, .38, juba[1], 1.05, 5.2), (.18, 11, .30, juba[2], 1.10, 5.0)):
            for i in range(n):
                a = a0 + (a1 - a0) * i / (n - 1)
                T.peca(mo.poe(cv([(-.06, -.07), (L * .4, -.095), (L * .8, -.035), (L * 1.02, .035), (L * .72, .055), (L * .36, .085), (-.06, .07)], 4), .10 + R * cos(a) * .9, .08 + R * sin(a),
                       a + .10), c, z + (.30 - R) * .03 + (i % 2) * .0006, .006, .035, .0011)
        T.peca(cv([(.24, -.02), (.56, .06), (.80, .06), (.72, -.32), (.46, -.30), (.26, -.16)], 6), 'cornalina2', z + .004, .001, .03)
        T.peca(cv([(.28, -.13), (.46, -.18), (.62, -.17), (.76, -.13), (.72, -.22), (.52, -.29), (.32, -.22)], 6), 'cornalina3', z + .0055, .005, .03)
        for i in range(4): T.peca(mo.poe(cv(lingua(.19, .080, .9), 4), .28 + i * .090, -.33 - i * .020, -1.95 + i * .10), juba[i % 2], z + .0045, .003, .02, .0009)
        mand = cv([(.08, -.04), (.08, -.22), (.22, -.38), (.44, -.47), (.62, -.475), (.715, -.41), (.722, -.325), (.67, -.285), (.55, -.285), (.41, -.21), (.30, -.10), (.20, -.02)], 6)
        for t, L in ((.655, .135), (.58, .05), (.52, .045), (.455, .04)): T.peca([(t - .030, -.31), (t + .004, -.285 + L), (t + .028, -.31)], 'osso', z + .0068, .003, .015, .0008)
        with T.corpo((mand, .014 * k / .25, .09)):
            T.peca(mand, pele, z + .0055, .003, .02)
            with T.dentro(mand):
                T.peca(fita([(.30, -.09), (.42, -.215), (.55, -.292), (.67, -.295), (.74, -.33)], [.02, .032, .036, .030]), 'ebano', z + .0062, .002, .012, .0008)
                T.peca(cv([(.50, -.34), (.62, -.325), (.74, -.33), (.76, -.46), (.60, -.52), (.48, -.44)], 5), 'concha', z + .0060, .003, .03)
                T.risco(ab([(.20, -.16), (.30, -.27), (.44, -.36)], 6), [.003, .010, .003], RISCO, .6, .6)
            for i in range(9):
                a = i / 8; b = (.10 + .54 * a, -.20 - .215 * sin(min(1, a * 1.15) * pi / 2))
                T.peca(mo.poe(cv(lingua(.15 - .03 * a, .070, .9), 4), b[0], b[1], -2.15 + a * .55), (juba[1], pele, juba[2])[i % 3] if a < .8 else juba[i % 2], z + .0064 + i * .0002, .004, .02, .0009)
        face = cv([(.0, .10), (.03, .26), (.14, .36), (.28, .365), (.39, .31), (.50, .275), (.68, .265), (.80, .225), (.865, .14), (.86, .05), (.80, -.005), (.70, .0), (.60, .035), (.50, .02), (.38, -.04), (.26, -.10), (.10, -.10)], 7)
        for t, L in ((.765, .175), (.70, .06), (.63, .055), (.56, .055), (.49, .05)):
            b = float(np.interp(t, [.4, .5, .6, .7, .8], [-.01, .04, .055, .03, .02])); T.peca([(t - .032, b), (t - .004, b - L), (t + .032, b)], 'osso', z + .007, .003, .015, .0008)
        with T.corpo((face, .022 * k / .25, .15)):
            T.peca(face, pele, z + .008, .003, .02)
            with T.dentro(face):
                T.peca(cv([(.52, .235), (.68, .245), (.84, .19), (.88, .05), (.78, -.03), (.64, .02), (.53, .04), (.47, .12)], 6), 'concha', z + .009, .006, .05)
                for i in range(3): T.risco(ab([(.44 - i * .055, .26 - i * .03), (.36 - i * .05, .16 - i * .05), (.40 - i * .05, .04 - i * .05)], 5), [.006, .012, .004], RISCO, .5, .6) if i else None
            for i, (a, b) in enumerate(((.60, .10), (.66, .075), (.72, .10), (.61, .155), (.68, .14))): T.tinta(bola(a, b, .011), RISCO, .9, .8)
            for i in range(3): T.risco(ab([(.55, .215 + i * .024), (.60, .232 + i * .022), (.67, .228 + i * .018)], 4), [.003, .009, .003], RISCO, .7, .8)     # (the snarl folds)
        T.peca(cv([(.74, .255), (.83, .235), (.885, .165), (.865, .10), (.80, .125), (.75, .18)], 6), 'ebano', z + .013, .006, .03); T.tinta(mo.poe(bola(0, 0, .028, .012), .845, .135, .5), '#000000', 1, 1)
        olho(T, .375, .185, .085, -.22, 'verde4', z + .012, 'osso', abre=.55, olhar=(.16, .0), fenda=.12, ir=.46)
        T.peca(cv([(.20, .22), (.28, .305), (.40, .29), (.50, .205), (.40, .240), (.28, .245)], 6), pele, z + .0145, .006, .025); T.risco(ab([(.24, .275), (.33, .315), (.42, .275)], 4), [.004, .010, .004], RISCO, .6, .7)
        T.peca(cv([(.02, .24), (-.04, .40), (.04, .50), (.15, .45), (.17, .33), (.10, .26)], 6), pele, z + .012, .006, .03); T.peca(cv([(.045, .29), (.02, .39), (.06, .44), (.115, .40), (.115, .33)], 5), 'cornalina2', z + .0135, .002, .02, .0008)


def _tabua(T, x, y, w, h, g=0., z=.02, brilho=True, barro='#c8703a'):
    """The Tablet of Destinies: pillow of clay, rows of marks nobody ever wrote."""
    with T.em(x, y, 1, g):
        c = cv([(-w * .49, -h * .40), (-w * .50, 0), (-w * .48, h * .42), (-w * .36, h * .50), (0, h * .515), (w * .36, h * .50), (w * .48, h * .42), (w * .50, 0), (w * .48, -h * .42), (w * .36, -h * .50), (0, -h * .515), (-w * .36, -h * .50)], 6)
        with T.corpo((c, .014 * w / .2, w * .22)):
            T.peca(c, barro, z, .004, .02)
            if brilho: T.sombra(bola(0, 0, w * .40, h * .40), '#ffd77a', .75, w * .10, c)
            r = np.random.default_rng(4); n = 6
            for i in range(n):
                yy = h * (.36 - i * .72 / (n - 1)); T.risco([(-w * .42, yy - h * .062), (w * .42, yy - h * .062)], w * .008, '#7a2c12', .6, .7); xx = -w * .38
                while xx < w * .36: e = w * r.uniform(.055, .075); _sinal(T, xx + e / 2, yy, e, r.integers(6), r); xx += e * 1.25 + w * .012


def _sinal(T, x, y, e, qual, r, cor='#5c1c0c'):
    """An invented mark: a comb, a drop, an eye, a wave, a star, a gate."""
    L = lambda P, w=.16: T.risco(ab(A(P) * e + A([x, y]), 4) if len(P) > 2 else A(P) * e + A([x, y]), [w * e * 1.2, w * e * .7], cor, 1.)
    if qual == 0: L([(-.4, .3), (.4, .3)]); [L([(q, .3), (q, -.4)]) for q in (-.3, 0, .3)]
    elif qual == 1: T.tinta(bola(x, y - e * .1, e * .24, e * .30), cor, 1, 1); L([(0, .1), (0, .5)])
    elif qual == 2: L([(-.45, 0), (0, .32), (.45, 0)]); L([(-.45, 0), (0, -.32), (.45, 0)]); T.tinta(bola(x, y, e * .12), cor, 1, 1)
    elif qual == 3: [L([(-.4, b), (-.15, b + .18), (.12, b - .12), (.4, b + .06)]) for b in (-.22, .18)]
    elif qual == 4: [L([(0, 0), (.45 * cos(a), .45 * sin(a))]) for a in np.arange(5) * tau_ / 5 + .3]
    else: L([(-.35, -.4), (-.35, .1), (0, .42), (.35, .1), (.35, -.4)]); L([(0, -.4), (0, .05)])


def _colar(T, P, r, pedras, z):
    """Beads along a line."""
    q, d, _ = anda(ab(P, 12), passo=r * 1.75)
    for i, (a, e) in enumerate(zip(q, d)): s_ = pedras[i % len(pedras)]; g = atan2(e[1], e[0]); T.peca(bola(a[0], a[1], r * .92, r * (1.0 if i % 2 else .8), g), s_, z, r * .5, r * .8, .0010)


def anzu():
    T = Peca(31)
    def ceu(x, y, r):
        k = hypot(x - .42, y - .40) + r.normal(0, .05); return '#8d74a8' if k < .22 else '#6f5490' if k < .36 else 'ametista' if k < .52 else 'ametista2'
    fiadas(T, reta(-1.05, 0, .9), (-1.2, 1.2), (-.5, 1.2), .060, .020, ceu, 0., solta=.2)
    r = np.random.default_rng(3)                                          # (the clouds wound up, the lightning, the rain)
    for x, y, R, s_ in ((.60, .84, .075, 1), (.46, .87, .060, -1), (.73, .77, .062, -1), (.33, .85, .070, 1), (.21, .87, .058, -1)):
        e = mo.espiral(x, y, R, R * .14, .4 if s_ > 0 else 2.7, s_ * 1.6, 60); T.peca(bola(x, y, R * 1.10), 'ametista2', .003, .004, .03); T.peca(mo.fita(e, np.linspace(.32, .16, len(e)) * R), '#9a86b4', .006, .005, R * .15)
    raio = lambda k: [(.055 + (x - .055) * 1, y) for x, y in ((.150 + k, .50), (.060 - k, .325), (.110 - k, .318), (.020 - k, .135), (.075 - k, .128), (.010, -.03), (.135 + k, .150), (.085 + k, .160), (.170 + k, .345), (.118 + k, .352), (.215 + k, .50))]
    T.peca(raio(.010), 'ouro', .003, .003, .01); T.peca(raio(-.006), 'osso', .0045, .003, .01)
    for i in range(120):
        x, y, L = r.uniform(-.05, .85), r.uniform(-.02, .80), r.uniform(.045, .100); d = A([cos(-1.95), sin(-1.95)])
        T.peca(mo.fita([(x, y), (x + d[0] * L * .5, y + d[1] * L * .5), (x + d[0] * L, y + d[1] * L)], [.0030, .0060, .0085]), 'nacar' if i % 3 else 'turquesa4', .002, .003, .004, .0007)
    # the mountain it flies to
    _monte(T, .60, -.05, .20, .27, ('lapis3', 'lapis2', 'ametista'), .003, .046); _monte(T, .775, -.05, .17, .40, ('lapis2', 'turquesa3', 'lapis3'), .005, .046)
    # the bird: far wing, tail, near wing, body, claws, head
    pn = dict(rem=('concha', 'osso'), ponta='ebano', cob=('ambar', 'cornalina3'), cob2=('cornalina', 'cornalina2'), braco='cornalina2')
    with T.nivel(.004): asa_pecas(T, (.47, .52), (.62, .72), (.80, .80), (-1.05, .10), (.20, .26, .30), (6, 7), z=0, **dict(pn, rem=('concha3', 'concha2'), cob=('cornalina3', 'ambar')))
    for i, a in enumerate(np.linspace(3.45, 4.35, 7)): pluma(T, (.27 + .004 * i, .30), a, .27 - .025 * abs(i - 3), .056, ('concha', 'osso')[i % 2], .008 + .0005 * (3 - abs(i - 3)), 0, 'ebano', 'ouro', 5)
    corpo = cv([(.20, .27), (.23, .36), (.32, .48), (.42, .56), (.53, .57), (.57, .50), (.53, .40), (.42, .29), (.30, .235)], 8)
    with T.corpo((corpo, .022, .10)):
        T.peca(corpo, 'ambar', .010, .003, .02)
        escamado(T, ab([(.215, .275), (.34, .385), (.46, .50), (.53, .57)], 10), lambda u: .12 + .15 * sin(u * 2.6), lambda u, v, i, j: ('ambar', 'cornalina3', 'concha')[(i + 2 * j) % 3], .011, .027, risca=True)
    for x, y, g in ((.335, .245, -.28), (.455, .325, -.18)):                       # (the legs, the claws upon the tablet's rim)
        with T.em(x, y, 1, g):
            for i in range(5): T.peca(mo.poe(cv(lingua(.070, .040, .7), 4), (i - 2) * .018, .035, -pi / 2 + (i - 2) * .16), ('cornalina', 'cornalina2')[i % 2], .018 + (i == 2) * .001, .004, .014)
    _tabua(T, .425, .125, .205, .175, -.16, .020)
    _colar(T, [(.335, .19), (.25, .13), (.20, .03), (.10, -.01), (.03, .04)], .011, ('lapis', 'ouro', 'cornalina'), .020)
    for x, y, g in ((.350, .200, -.28), (.487, .245, -.16)):
        with T.em(x, y, 1, g):
            T.peca(fita([(0, .075), (.0, .02)], [.034, .030]), 'ouro', .022, .005, .015)
            for a in (-.045, .0, .045):
                T.peca(fita([(a * .3, .025), (a * 1.0, .012), (a * 1.25, -.030)], [.026, .026, .022]), 'ouro', .024, .006, .012)
                T.peca(fita([(a * 1.25, -.024), (a * 1.3, -.050), (a * 1.05, -.074)], [.018, .013, .002]), 'obsidiana', .026, .004, .008)
    with T.nivel(.016): asa_pecas(T, (.40, .50), (.215, .705), (-.02, .66), (-1.75, -3.02), (.24, .30, .30), (7, 8), z=0, **pn)
    _leao(T, .520, .585, .290, -.10, z=.022)
    return T.pronta()


# ------------------------------ The Bull of Heaven ------------------------------
def _cabeca_touro(T, x, y, k, g, vira, z=.02):
    """A bull's head in profile from the poll to the muzzle (toward +x, one unit long), its beard of lapis hanging toward −y."""
    with T.em(x, y, k, g, vira):
        T.peca(fita([(.12, .20), (.12, .40), (.24, .58), (.42, .66), (.58, .62)], [.17, .165, .130, .075, .008]), 'osso', z - .006, .008, .05)       # (the far horn)
        b = cv([(.12, -.10), (.02, -.40), (.06, -.70), (.18, -.86), (.42, -.90), (.58, -.80), (.66, -.60), (.80, -.30), (.70, -.14), (.40, -.10)], 7)
        with T.corpo((b, .016, .12)):
            T.peca(b, 'lapis2', z - .003, .002, .03)
            for i in range(7):
                u = i / 6; P = ab([(.16 + u * .54, -.14 - .05 * u), (.10 + u * .54, -.36 - .03 * sin(u * 3)), (.17 + u * .44, -.60 + u * .02), (.14 + u * .40, -.80 + .18 * u ** 2 + .0)], 8)
                T.peca(mo.fita(P, [.085, .092, .080, .070]), ('lapis', 'lapis4')[i % 2], z - .001 + (i % 2) * .0008, .005, .035, .0011); d, N = normal(P)
                for q in (-.02, .02): T.risco(P[2:-2] + N[2:-2] * q, [.004, .009, .004], RISCO, .6, .7)
                cacho(T, P[-1][0], P[-1][1] - .035, .058, ('lapis', 'lapis4')[i % 2], z + .001, 1 if i < 4 else -1, w=.17)
        T.peca(cv([(-.04, .06), (-.20, .12), (-.36, .06), (-.42, -.06), (-.26, -.09), (-.08, -.04)], 6), 'ouro2', z - .002, .008, .04); T.peca(cv([(-.10, .035), (-.22, .065), (-.34, -.0), (-.22, -.035)], 5), 'cornalina2', z + .002, .002, .02)
        f = cv([(-.06, .10), (.02, .22), (.16, .245), (.34, .205), (.54, .150), (.70, .145), (.84, .175), (.965, .145), (1.035, .04), (1.035, -.09), (.97, -.185), (.84, -.235), (.68, -.235), (.50, -.255), (.28, -.300), (.07, -.24), (-.07, -.07)], 7)
        with T.corpo((f, .024, .15), (cv([(.76, .13), (.94, .13), (1.02, -.03), (.94, -.17), (.76, -.13)], 5), .012, .08)):
            T.peca(f, 'ouro', z, .003, .03)
            T.risco(ab([(1.02, -.110), (.90, -.118), (.77, -.145), (.70, -.185)], 5), [.012, .018, .006], RISCO, 1.)
            T.peca(cv([(.86, .065), (.925, .110), (.990, .060), (.965, -.010), (.890, .000)], 5), 'betume', z + .003, .001, .02); T.risco(ab([(.83, .03), (.865, .125), (.97, .125)], 5), [.005, .012, .005], RISCO, .8, .8)
            for i in range(4): T.risco(ab([(.60 + i * .05, .125 - i * .004), (.615 + i * .05, .06), (.60 + i * .05, .0)], 4), [.003, .008, .002], RISCO, .6, .6)
            T.risco(ab([(.10, -.17), (.30, -.10), (.50, -.12), (.62, -.16)], 6), [.004, .010, .003], RISCO, .6, .6)
            for i in range(3): T.risco(ab([(.40 + i * .035, .005 - i * .03), (.33 + i * .03, -.035 - i * .035), (.24 + i * .02, -.03 - i * .035)], 5), [.004, .009, .003], RISCO, .6, .7)
        olho(T, .315, .070, .090, -.16, 'cornalina', z + .006, 'osso', abre=.62, olhar=(.14, .0), ir=.52)
        T.peca(cv([(.18, .11), (.26, .185), (.38, .165), (.46, .08), (.37, .125), (.27, .130)], 6), 'ouro', z + .010, .006, .025)
        for i in range(4):
            for j in range(4 - i // 2): cacho(T, -.02 + j * .078 + i * .012, .255 - i * .070 + .010 * j, .043, 'lapis' if (i + j) % 2 else 'lapis4', z + .007 - i * .0006, 1, w=.18)
        P = ab([(.02, .20), (-.08, .40), (-.03, .62), (.16, .77), (.38, .78)], 10)
        with T.corpo((mo.fita(P, [.20, .195, .160, .09, .012]), .012, .07)): T.peca(mo.fita(P, [.20, .195, .160, .09, .010]), 'osso', z + .006, .004, .04)
        T.peca(mo.fita(P[:8], .22, (0, 0)), 'ouro2', z + .010, .003, .02); T.peca(mo.fita(P[-12:], [.092, .065, .010]), 'ouro2', z + .009, .003, .02)
        d, N = normal(P); [T.risco(ab([P[i] - N[i] * .07 * (1 - i / 45), P[i] + d[i] * .02, P[i] + N[i] * .07 * (1 - i / 45)], 4), [.004, .010, .004], RISCO, .6, .6) for i in range(11, 27, 3)]


def _torre(T, x, y, w, h, g=0., pedra='concha2', z=.0, porta=True):
    """A little tower of brick: courses, its toothed top, its dark door."""
    with T.em(x, y, 1, g):
        c = une(caixa(-w / 2, 0, w / 2, h), *[caixa(-w / 2 + (2 * i) * w / 5, h, -w / 2 + (2 * i + 1) * w / 5, h + w * .16) for i in range(3)])
        with T.dentro(c): fiadas(T, reta(0, -w / 2, 0), (0, w), (0, h + w * .2), .022, .0125, lambda x_, y_, r: (pedra, r.normal(0, .10)), z, junta=.0008, red=.0014, omb=.004)
        T.peca(caixa(-w / 2 - .003, h - .012, w / 2 + .003, h - .002), 'lapis', z + .003, .002, .004, .0008)
        if porta: T.peca(cv([(-w * .13, 0), (-w * .13, h * .30), (0, h * .40), (w * .13, h * .30), (w * .13, 0)], 3), 'betume', z + .002, .0005, .003, .0008)


def touroceu():
    T = Peca(41)
    def ceu(x, y, r):
        k = hypot(x - .24, (y - .12) * 1.0) + r.normal(0, .04); return 'ambar' if k < .20 else 'cornalina3' if k < .36 else 'cornalina' if k < .62 else 'cornalina2'
    fiadas(T, arco(.24, .12), (-.4, pi + .4), (.02, 1.10), .042, .024, ceu, 0., raio=True)
    T.peca(bola(.24, .12, .046), 'ambar', .0005, .004, .02)
    for x, y, R, n, c in ((.055, .60, .026, 8, 'ouro'), (.40, .845, .036, 8, 'ouro'), (.255, .815, .024, 6, 'osso'),
                          (.54, .815, .022, 6, 'osso'), (.655, .855, .018, 6, 'ouro'), (.765, .42, .022, 8, 'ouro'), (.70, .33, .016, 6, 'osso'),
                          (.36, .755, .015, 6, 'osso'), (.045, .47, .015, 6, 'osso'), (.475, .765, .013, 6, 'ouro')):
        estrela(T, x, y, R, n, c, .003, miolo=None, g=.2)
    # the body, dark as the night it comes from, its stars upon it
    T.M.append((.945, .615, .50, .35, True)); T.k *= .50; e = 'lapis3'; f = 'lapis2'
    def parte(q, c, z, h=.014, r=.07, n=0, sd=1):
        q = cv(q, 8) if not isinstance(q, skia.Path) else q
        with T.corpo((q, h, r)): T.peca(q, c, z, .003, .02)
    parte(fita([(.02, .24), (-.10, .36), (-.16, .50), (-.10, .62)], [.035, .026, .022, .020]), e, .004, .004, .015)
    [T.peca(mo.poe(cv(lingua(.13, .035, .8), 4), -.10, .61, 1.1 + i * .32), 'lapis' if i % 2 else 'lapis4', .005, .004, .014) for i in range(5)]
    parte(fita([(.70, .02), (.86, -.12), (1.02, -.13)], [.16, .11, .080]), e, .003); parte(fita([(1.02, -.12), (1.13, -.20), (1.12, -.32)], [.078, .060, .052]), e, .003, .006, .03)
    parte([(1.075, -.30), (1.155, -.30), (1.170, -.40), (1.06, -.40)], 'ouro2', .004, .006, .03)
    parte(fita([(.10, .10), (.13, -.08), (.03, -.20)], [.22, .13, .080]), e, .003); parte(fita([(.03, -.19), (-.02, -.30), (.05, -.42)], [.078, .058, .050]), e, .003, .006, .03)
    tronco = [(-.02, .10), (.02, .28), (.14, .355), (.32, .345), (.48, .40), (.62, .485), (.78, .47), (.90, .40), (.94, .24), (.88, .06), (.78, -.06), (.60, -.10), (.40, -.07), (.22, -.01), (.08, .0)]
    parte(tronco, e, .006, .020, .15)
    with T.corpo((cv(tronco, 8), .020, .15)):
        for q, h, r in (([(.52, .10), (.54, .32), (.64, .43), (.78, .38), (.82, .20), (.76, .02), (.62, -.04)], .010, .08), ([(-.01, .10), (.03, .26), (.14, .32), (.26, .24), (.26, .08), (.14, .0)], .010, .07)): parte(q, f, .008, h, r)
        for i in range(5): T.risco(ab([(.30 + i * .045, .26), (.285 + i * .045, .14), (.32 + i * .045, .02)], 6), [.003, .008, .003], '#0a1430', .8, .9)
        for i, (x, y, R) in enumerate(((.67, .22, .070), (.13, .17, .050), (.36, .24, .026), (.45, .05, .030), (.56, .42, .024), (.30, .06, .020), (.24, .31, .022), (.47, .27, .018), (.80, .10, .028), (.72, .39, .020))):
            estrela(T, x, y, R, 8 if R > .03 else 6, 'ouro' if i % 3 else 'osso', .0105, miolo='cornalina' if R > .04 else None, g=.3 * i)
        for a, b in (((.67, .22), (.80, .10)), ((.67, .22), (.56, .42)), ((.47, .27), (.36, .24)), ((.36, .24), (.24, .31)), ((.36, .24), (.30, .06)), ((.30, .06), (.45, .05)), ((.24, .31), (.13, .17))):
            u = A(b) - a; u /= np.hypot(*u); T.risco([A(a) + u * .05, A(b) - u * .03], .0035, '#d9b25c', .4, .9)
    parte(fita([(.64, .06), (.72, -.14), (.86, -.27)], [.19, .125, .085]), f, .010);
    colar_ = ab([(.86, .46), (.79, .30), (.79, .12), (.72, -.05)], 10); T.peca(mo.fita(colar_, .070, (0, 0)), 'ouro', .012, .005, .02)
    [T.peca(bola(q[0], q[1], .022), ('cornalina', 'lapis4')[i % 2], .016, .003, .01, .0008) for i, q in enumerate(anda(colar_, n=10)[0][1:-1])]
    T.M.pop(); T.k /= .50
    # the ground opens where it blows
    chao = cv([(-.05, -.05), (-.05, .10), (.10, .115), (.30, .10), (.50, .115), (.70, .10), (.85, .12), (.85, -.05)], 6)
    T.z0 = .008
    for i, (x, w, h, g, c) in enumerate(((.040, .062, .13, .13, 'concha2'), (.375, .060, .10, -.24, 'concha3'), (.445, .072, .165, -.15, 'concha2'),
                                         (.520, .058, .10, -.08, 'concha3'), (.590, .080, .150, -.09, 'concha2'), (.665, .062, .12, -.02, 'concha3'), (.745, .085, .16, .02, 'concha2'))):
        _torre(T, x, .085, w, h, g, c, .001 * (i % 2))
    with T.em(.945, .615, .50, .35, True), T.nivel(.010):                # (the hoof comes down on a tower)
        parte(fita([(.85, -.25), (.93, -.38), (.87, -.50)], [.086, .068, .062]), f, .001, .008, .03); parte([(.815, -.47), (.915, -.465), (.930, -.585), (.780, -.595)], 'ouro', .004, .008, .03)
        T.risco([(.862, -.585), (.866, -.50)], .008, RISCO, .9); T.peca(fita([(.815, -.465), (.918, -.460)], .030), 'cornalina', .006, .003, .01)
    for x, y, s_, g in ((.520, .262, .015, .3), (.655, .300, .017, 1.2), (.648, .258, .012, .7), (.535, .315, .011, 2.), (.685, .335, .010, .2)):
        T.peca(mo.poe([(-s_, -s_ * .6), (-s_ * .8, s_ * .6), (s_, s_ * .6), (s_ * .8, -s_ * .6)], x, y, g), 'concha2', .006, .003, .008)
    with T.dentro(chao): fiadas(T, reta(0, -.05, -.05), (0, .95), (0, .19), .055, .028, lambda x, y, r: ('#8a4a2c', r.normal(0, .1)), .003, red=.002)
    poco = [(.085, .115), (.130, .085), (.105, .05), (.150, .02), (.125, -.05), (.335, -.05), (.315, .03), (.360, .06), (.325, .095), (.375, .118), (.240, .105)]; T.peca(poco, 'betume', .004, .0005, .004, .002)
    for q in ([(.130, .085), (.07, .07), (.04, .03), (.01, .02)], [(.360, .06), (.44, .05), (.50, .015), (.60, .01)], [(.375, .118), (.46, .09), (.56, .085)]): T.risco(ab(q, 5), [.010, .006, .001], '#0c0806', 1.)
    for x, y, s_, g in ((.165, .055, .026, .4), (.290, .080, .030, 1.1), (.215, .015, .024, 2.), (.300, .010, .018, .9), (.105, .150, .016, .2), (.345, .170, .015, .6)):
        T.peca(mo.poe([(-s_, -s_ * .5), (-s_ * .3, s_ * .6), (s_, s_ * .4), (s_ * .6, -s_ * .6)], x, y, g), 'concha2', .010, .004, .01)
    T.z0 = 0
    _cabeca_touro(T, .430, .580, .315, .60, True, .024)
    for P, w in (([(.128, .372), (.085, .30), (.095, .22), (.060, .165), (.030, .190), (.050, .215)], .030), ([(.142, .366), (.140, .29), (.175, .22), (.150, .145), (.105, .150), (.118, .185)], .036),
                 ([(.150, .368), (.190, .30), (.215, .225), (.270, .165), (.315, .195), (.290, .225), (.268, .205)], .032), ([(.120, .385), (.060, .36), (.030, .305), (.050, .270), (.072, .290)], .022)):   # (the breath: it opens the ground)
        q = ab(P, 10); T.peca(mo.fita(q, np.interp(np.linspace(0, 1, len(q)), [0, .45, .75, 1], [.006, w, w * .9, w * .45])), 'nacar', .026, .006, .014); T.risco(q[8:-5], .0022, RISCO, .5, .6)
    return T.pronta()


# ------------------------------ The Scorpion Man ------------------------------
def _monte(T, x, y, w, h, pedra, z, passo=.050):
    """A mountain as the first cities drew it: scale over scale of stone."""
    m = cv([(x - w, y - .05), (x - w * .72, y + h * .42), (x - w * .30, y + h * .88), (x, y + h), (x + w * .28, y + h * .86), (x + w * .70, y + h * .45), (x + w, y - .05)], 7)
    with T.corpo((m, .012, w * .5)):
        T.peca(m, 'ebano', z, .001, .02)
        with T.dentro(m):
            for i in range(int(h / passo / .62) + 2):
                for j in range(int(2 * w / passo) + 2):
                    q = (x - w + (j + .5 * (i % 2)) * passo, y + h + passo * .3 - i * passo * .62)
                    T.peca(mo.poe(cv([(-.02, -passo * .52), (passo * .45, -passo * .46), (passo * .72, 0), (passo * .45, passo * .46), (-.02, passo * .52)], 5), *q, pi / 2),
                           pedra[(i * 2 + j) % len(pedra)], z + .001 + i * .0004, .003, .014)


def escorpiao():
    T = Peca(53); sx, sy = .40, .40
    def ceu(x, y, r):
        k = hypot(x - sx, y - sy) + r.normal(0, .03); return 'osso' if k < .27 else 'ambar' if k < .42 else 'cornalina3' if k < .56 else 'cornalina'
    fiadas(T, arco(sx, sy), (-.3, pi + .3), (.24, .80), .046, .026, ceu, 0., raio=True)
    sol = bola(sx, sy, .245, n=80)
    with T.corpo((sol, .010, .10)): T.peca(sol, 'ouro', .003, .004, .02)
    for i in range(24): a = tau_ * i / 24; T.peca(mo.poe([(.252, -.020), (.325 if i % 2 == 0 else .292, 0), (.252, .020)], sx, sy, a), 'ouro' if i % 2 == 0 else 'cornalina2', .004, .004, .012)
    for r_ in (.225, .175): T.risco(bola(sx, sy, r_, n=70), .0028, '#7a4a14', .7, .7)
    _monte(T, .40, -.05, .30, .27, ('turquesa3', 'lapis3', 'verde3'), .005)
    _monte(T, .045, .0, .20, .47, ('verde3', 'turquesa3', 'verde2'), .006); _monte(T, .765, .0, .19, .56, ('verde3', 'verde2', 'turquesa3'), .006)
    T.peca(cv([(-.05, -.05), (-.05, .09), (.2, .075), (.4, .085), (.6, .07), (.85, .09), (.85, -.05)], 5), '#7d5a34', .010, .003, .01)
    with T.dentro(cv([(-.05, -.05), (-.05, .09), (.2, .075), (.4, .085), (.6, .07), (.85, .09), (.85, -.05)], 5)):
        fiadas(T, ondas(.004, .5), (-.05, .85), (-.05, .11), .070, .030, lambda x, y, r: (('#8f6a3c', '#7d5a34', '#a37c48')[r.integers(3)], r.normal(0, .06)), .010, red=.003, omb=.01)
    c1, c2, au = 'obsidiana', '#4a2418', 'ouro'
    with T.em(LARG, 0, 1, 0, True):
        # the far legs, the far claw
        for P in ([(.30, .24), (.215, .30), (.155, .20), (.135, .075)], [(.36, .24), (.31, .235), (.285, .15), (.262, .07)], [(.45, .24), (.50, .215), (.515, .14), (.505, .07)], [(.50, .25), (.60, .25), (.655, .17), (.690, .085)]):
            T.peca(fita(P, [.030, .032, .022, .008]), c2, .012, .005, .014)
        def garra(P, x, y, g, k, z, cor):
            T.peca(fita(P, [.040, .044, .036]), cor, z, .006, .02)
            with T.em(x, y, k, g):
                T.peca(cv([(.38, .06), (.62, .26), (.98, .20), (1.10, .05), (.92, .08), (.66, .06), (.48, -.04)], 6), cor, z + .001, .006, .10)
                q = cv([(-.05, -.12), (.10, .20), (.40, .24), (.56, .10), (.74, -.02), (1.08, -.06), (.92, -.22), (.50, -.30), (.16, -.24)], 7)
                with T.corpo((q, .010, .15)): T.peca(q, cor, z + .002, .004, .05)
                T.risco(ab([(.02, .05), (.22, .10), (.44, .0), (.66, -.12)], 6), [.010, .026, .008], '#c98a3c', .7, .8)
                for t in (.72, .84, .96): T.peca(bola(t, .035 - (t - .72) * .12, .030), 'osso', z + .004, .002, .03, .0006)
        garra([(.53, .27), (.615, .31), (.665, .285)], .655, .285, -.25, .115, .013, c2)
        # the tail, over the back and above the head
        J = [(.150, .285, .060), (.088, .355, .055), (.062, .450, .052), (.078, .545, .049), (.125, .628, .046), (.196, .690, .043)]
        for i, (x, y, r) in enumerate(J):
            nx, ny = (J[i + 1][:2] if i < 5 else (.262, .725)); g = atan2(ny - y, nx - x); D = hypot(nx - x, ny - y); a_, b_ = -.36 * D, .78 * D
            q = mo.poe(cv([(a_, -r * .66), (a_ + D * .22, -r * .96), (D * .30, -r * .98), (b_, -r * .70), (b_ + D * .06, 0), (b_, r * .70), (D * .30, r * .98), (a_ + D * .22, r * .96), (a_, r * .66)], 6), x, y, g)
            with T.corpo((q, .013, r * .8)):
                T.peca(q, c1, .016 + .0010 * (6 - i), .004, .02)
                T.peca(fita(mo.poe([(b_ - r * .10, -r * .80), (b_ + r * .06, 0), (b_ - r * .10, r * .80)], x, y, g), r * .20), au, .017 + .0010 * (6 - i), .003, .01)
                T.risco(mo.poe(ab([(-r * .5, r * .42), (r * .1, r * .60), (r * .6, r * .44)], 4), x, y, g), .003, '#c98a3c', .8, .9)
        q = cv([(.225, .705), (.245, .755), (.300, .775), (.350, .750), (.385, .690), (.392, .640), (.360, .690), (.330, .705), (.290, .690), (.250, .680)], 7)
        with T.corpo((q, .012, .035)): T.peca(q, 'cornalina', .024, .004, .02)
        T.peca(cv([(.352, .748), (.386, .690), (.397, .622), (.362, .690), (.336, .704)], 6), au, .0275, .003, .01)
        # the plated body
        dorso = cv([(.13, .245), (.18, .325), (.30, .375), (.44, .390), (.555, .355), (.570, .275), (.50, .215), (.36, .195), (.22, .205)], 8)
        with T.corpo((dorso, .022, .09)):
            T.peca(dorso, c1, .016, .002, .02)
            for i in range(7):
                a = .165 + i * .058; q = corta(cv([(a - .016, .15), (a - .030, .28), (a - .012, .42), (a + .052, .42), (a + .034, .28), (a + .048, .15)], 6), dorso); T.peca(q, c1 if i % 2 == 0 else c2, .017 + i * .0006, .005, .018)
                with T.dentro(q): T.peca(fita([(a + .052, .42), (a + .036, .28), (a + .049, .15)], .010), au, .0185 + i * .0006, .002, .005); T.risco(ab([(a - .012, .33), (a + .008, .325), (a + .026, .33)], 4), .0028, '#c98a3c', .8, .8)
        for i, P in enumerate(([(.235, .235), (.160, .285), (.085, .185), (.050, .060)], [(.325, .220), (.258, .235), (.205, .145), (.180, .045)],
                               [(.420, .215), (.415, .165), (.405, .105), (.375, .040)], [(.505, .235), (.580, .225), (.612, .135), (.640, .045)])):
            for a, b, w in zip(P[:-1], P[1:], (.044, .036, .024)):
                m = (A(a) + b) / 2 + (0, .010); q = fita([a, m, b], [w, w * 1.05, w * (.70 if w > .03 else .20)])
                with T.corpo((q, .008, w * .5)): T.peca(q, c1, .021, .003, .012)
                T.peca(bola(a[0], a[1], w * .46), au, .024, .004, .01)
        garra([(.55, .255), (.610, .225), (.655, .185)], .645, .190, -.42, .140, .024, c1)
        # the archer
        arc_ = ab([(.590, .235), (.672, .315), (.704, .425), (.700, .535), (.704, .640), (.668, .712), (.612, .728)], 12); sobe = .528
        braco(T, [(.535, .515), (.610, .515), (.688, .530)], [.062, .052, .036], PELE2, .022, 'cornalina2', .42, au)
        for t in ((.590, .235), (.612, .728)): T.peca(mo.fita([t, (.468, .545)], .0042), 'osso', .023, .001, .002, .0006)
        T.peca(mo.fita([(.468, .546), (.742, .531)], .0085), '#c9a060', .024, .003, .004); T.peca([(.728, .515), (.790, .5285), (.729, .548), (.738, .5315)], 'cobre', .0245, .003, .008)
        tronco = cv([(.405, .335), (.385, .43), (.392, .515), (.435, .553), (.505, .557), (.560, .533), (.572, .465), (.555, .39), (.560, .335), (.48, .315)], 8)
        with T.corpo((tronco, .022, .08)):
            T.peca(tronco, 'cornalina', .022, .003, .02)
            with T.dentro(tronco):
                for i in range(9): T.risco(ab([(.375 + i * .025, .57), (.385 + i * .022, .44), (.395 + i * .021, .30)], 5), [.002, .004, .002], RISCO, .6, .6)
                faixa = ab([(.37, .565), (.46, .485), (.59, .405)], 10); tufos(T, None, [faixa - (.006, .020)], .0125, .036, lambda i, j, u: ('ambar', 'ouro2')[j % 2], .0232, -2.05, ponta=.4)
                T.peca(mo.fita(faixa, .046), 'lapis2', .0238, .003, .02)
                for i, q in enumerate(anda(faixa, n=9)[0]): T.peca(mo.poe([(-.011, 0), (0, .011), (.011, 0), (0, -.011)], *q, -.6), ('osso', 'ouro')[i % 2], .0262, .002, .005, .0007)
        T.peca(cv([(.385, .350), (.48, .322), (.575, .350), (.575, .318), (.48, .290), (.385, .318)], 7), au, .030, .004, .012)
        [T.peca(mo.poe([(-.013, 0), (0, .011), (.013, 0), (0, -.011)], .405 + i * .0375, .331 - .020 * sin((i + .5) / 5 * pi)), ('lapis4', 'cornalina')[i % 2], .034, .002, .005, .0007) for i in range(5)]
        with T.corpo((mo.fita(arc_, .022), .004, .01)): T.peca(mo.fita(arc_, np.interp(np.linspace(0, 1, len(arc_)), [0, .12, .5, .88, 1], [.010, .021, .024, .021, .010])), '#8a4a26', .025, .004, .008)
        for t in (.10, .30, .62, .80, .93): i = int(t * (len(arc_) - 1)); T.peca(mo.fita(arc_[max(0, i - 2):i + 3], .028, (0, 0)), au, .0275, .003, .006)
        mao(T, .672, .5285, .066, 0., False, 'agarra', PELE2, .029)
        cabeca(T, .468, .628, .172, .03, False, PELE2, 'ebano', 'ebano', .36, 'ambar', .026, lambda t, z: coroa_chifres(t, z, 3, 'ouro', .42, 'cornalina'), .5)
        braco(T, [(.430, .515), (.300, .552), (.445, .553)], [.074, .056, .036], PELE2, .032, 'cornalina', .40, au, .012)
        mao(T, .440, .5525, .066, -.05, False, 'agarra', PELE2, .036)
    return T.pronta()


# ------------------------------ Lamassu ------------------------------
def _roseta(T, x, y, R, z, petalas=8, c='osso', miolo='ouro', fundo=None):
    if fundo: T.peca(bola(x, y, R * 1.12), fundo, z - .001, .001, .004)
    for i in range(petalas): T.peca(mo.poe(cv([(R * .25, -R * .08), (R * .70, -R * .30), (R * .98, 0), (R * .70, R * .30), (R * .25, R * .08)], 4), x, y, tau_ * i / petalas), c, z, .003, R * .3, .0009)
    T.peca(bola(x, y, R * .28), miolo, z + .002, .003, R * .2, .0009)


def lamassu():
    T = Peca(61)
    fiadas(T, reta(0, -.02, -.02), (0, .90), (0, .96), .076, .036, lambda x, y, r: ('lapis4' if r.random() < .30 else 'lapis' if r.random() < .8 else 'lapis2', r.normal(0, .12)), 0., solta=.02, red=.0018)
    for R, w, c, z in ((.480, .016, 'osso', .003), (.505, .034, 'lapis3', .002), (.545, .052, 'turquesa2', .002), (.580, .018, 'ouro', .003)): T.peca(subtrai(bola(.44, .34, R + w / 2, n=110), bola(.44, .34, R - w / 2, n=110)), c, z, .003, .008)
    for a in np.arange(-.10, pi + .1, .118): _roseta(T, .44 + .545 * cos(a), .34 + .545 * sin(a), .023, .005, 8, 'osso', 'ouro')
    for a in np.arange(-.10, pi + .1, .070): T.peca(mo.poe([(-.010, 0), (0, .012), (.010, 0), (0, -.012)], .44 + .505 * cos(a), .34 + .505 * sin(a), a), 'ambar', .004, .002, .005, .0008)
    c1, c2, c3 = 'concha', 'osso', 'concha2'
    T.peca(caixa(-.02, -.02, .82, .082), '#6d4a30', .004, .002, .01); losangos(T, [(-.03, .035), (.83, .035)], .050, .050, ('lapis', 'cornalina'), .006, 'concha', 'ouro2')
    def perna(P, W, c, z, hz=.012):
        q = fita(P, W)
        with T.corpo((q, hz, max(W) * .42)):
            T.peca(q, c, z, .003, .014); T.risco(ab(A(P) + (W[1] * .16, 0), 8)[6:-6], [.001, .004, .001], RISCO, .5, .6)
        x, y = P[-1]; T.peca(cv([(x - .034, y - .020), (x - .028, y + .018), (x + .022, y + .020), (x + .048, y - .020)], 4), 'ouro2', z + .001, .006, .014); T.risco([(x + .010, y - .016), (x + .006, y + .012)], .0025, RISCO, 1)
        T.peca(mo.fita([(x - .030, y + .028), (x + .026, y + .028)], .014), c2, z + .0015, .004, .008)
    # the legs behind, the tail
    perna([(.225, .30), (.272, .225), (.244, .180), (.254, .140), (.284, .105)], [.120, .068, .050, .036, .044], c3, .008); perna([(.520, .30), (.500, .230), (.492, .195), (.484, .150), (.478, .105)], [.095, .060, .055, .036, .046], c3, .008)
    T.peca(fita([(.100, .425), (.045, .36), (.030, .24), (.040, .15)], [.034, .028, .024, .020]), c3, .010, .005, .012); [T.peca(mo.poe(cv(lingua(.085, .030, .8), 4), .040, .165, -1.9 + i * .30), 'ebano', .011, .004, .012) for i in range(3)]
    corpo = cv([(.080, .33), (.085, .415), (.150, .470), (.27, .465), (.40, .470), (.52, .520), (.62, .500), (.665, .410), (.645, .320), (.560, .265), (.42, .262), (.28, .275), (.18, .265), (.11, .275)], 9)
    with T.corpo((corpo, .026, .11)):
        T.peca(corpo, c1, .012, .003, .02)
        an = cv([(.082, .30), (.090, .41), (.160, .452), (.245, .420), (.265, .335), (.230, .262), (.14, .255)], 8)
        with T.corpo((an, .010, .06)): T.peca(an, c2, .0135, .003, .02); T.risco(ab([(.235, .40), (.20, .345), (.215, .285)], 6), [.002, .005, .002], RISCO, .6, .7)
        for i in range(5): T.risco(ab([(.300 + i * .036, .415), (.290 + i * .036, .355), (.312 + i * .036, .300)], 6), [.0015, .0042, .0015], RISCO, .6, .7)
        for j in range(12): cacho(T, .275 + j * .0265, .272 - .004 * sin(j) + max(0, j - 9) * .008, .0150, c3, .016, 1)       # (curls under the belly and over the breast)
        with T.dentro(corpo):
            for i in range(6):
                for j in range(5): cacho(T, .650 - i * .0290, .300 + j * .036 + (i % 2) * .018, .0175, (c3, 'concha3')[(i + j) % 2], .0165, 1)
    perna([(.165, .34), (.196, .235), (.146, .185), (.142, .145), (.150, .105)], [.150, .078, .056, .038, .048], c2, .018, .016)
    perna([(.640, .345), (.690, .250), (.706, .205), (.722, .160), (.742, .112)], [.100, .062, .058, .038, .046], c1, .015, .014); perna([(.590, .32), (.594, .235), (.592, .200), (.590, .155), (.590, .105)], [.110, .066, .062, .040, .050], c2, .018, .016)
    for x, y, g in ((.594, .198, 0.), (.708, .203, .3), (.494, .193, .1)): T.risco(mo.poe(ab([(-.020, .012), (-.004, -.010), (.018, .008)], 6), x, y, g), [.001, .004, .001], RISCO, .7, .7)
    for x, y in ((.148, .245), (.205, .250)): T.risco(ab([(x, y), (x + .014, y - .030), (x - .004, y - .058)], 5), [.001, .004, .001], RISCO, .6, .6)
    nuca = cv([(.455, .600), (.440, .500), (.470, .425), (.560, .400), (.640, .430), (.630, .540), (.585, .620)], 8)
    with T.corpo((nuca, .014, .06)):
        T.peca(nuca, c3, .0225, .003, .02)
        with T.dentro(nuca):
            for i in range(7):
                for j in range(8): cacho(T, .445 + j * .0290 + (i % 2) * .0145, .410 + i * .0310, .0165, (c3, 'concha3', c2)[(i + 2 * j) % 3], .0235, 1)
    # the wing, the head of a king
    with T.nivel(.018): asa_pecas(T, (.520, .430), (.420, .610), (.215, .760), (3.40, 2.78), (.330, .390, .330), (7, 8), ('osso', 'concha', 'turquesa'), 'ouro2', ('cornalina', 'osso'), ('turquesa', 'lapis2'), 'ouro', 0, 1., (.05, -.05), 5)
    cabeca(T, .560, .632, .215, 0, False, '#d9ab7a', 'ebano', 'ebano', .56, 'lapis', .030, lambda t, z: coroa_chifres(t, z, 3, 'ouro', .36, None), .2)
    return T.pronta()


# ------------------------------ The Spearmen of Uruk ------------------------------
def _lanceiro(T, x, z, pele, couro, barba, comp, idade, metal, y=0., k=1., feitio=0, giro=0., perfil=None):
    """One of the file, marching to +x: the copper helmet, the studded cloak, the spear on his shoulder, the fringed kilt."""
    with T.em(x, y, k), T.nivel(z):
        def perna(P, c, zz):
            q = fita(P, [.070, .056, .062, .036])
            with T.corpo((q, .010, .028)): T.peca(q, c, zz, .003, .012)
            a, b = P[-1]; T.peca(cv([(a - .026, b - .026), (a - .024, b + .008), (a + .006, b + .014), (a + .046, b - .006), (a + .058, b - .026)], 5), c, zz + .0008, .005, .012)
            T.peca(mo.fita([(a - .026, b - .024), (a + .056, b - .024)], .010), '#5f3520', zz + .001, .002, .004)
        perna([(-.010, .33), (-.050, .235), (-.078, .175), (-.112, .135)], pele, .0); perna([(.020, .33), (.060, .240), (.066, .180), (.070, .132)], pele, .003)
        saia = cv([(-.085, .43), (-.105, .30), (-.100, .235), (.0, .228), (.100, .235), (.098, .32), (.078, .43)], 6)
        with T.corpo((saia, .012, .05)): T.peca(saia, 'osso', .006, .002, .01); tufos(T, saia, [[(-.14, .43 - i * .044), (.14, .43 - i * .044)] for i in range(5)], .030, .062, lambda i, j, u: ('osso', 'concha')[(i + j) % 2], .0066, ponta=.75, treme=.04)
        lanca = [(-.035, .10), (.128, .835)]; g = atan2(lanca[1][1] - lanca[0][1], lanca[1][0] - lanca[0][0])
        manto = cv([(-.070, .575), (-.118, .50), (-.135, .36), (-.142, .225), (-.05, .205), (.045, .218), (.078, .34), (.090, .47), (.092, .555), (.03, .588)], 8)
        dobras = [([(-.030, .57), (-.050, .42), (-.070, .20)], .034), ([(-.085, .53), (-.108, .38), (-.120, .21)], .030), ([(.030, .57), (.030, .42), (-.010, .20)], .036)]
        with T.corpo((manto, .018, .07), *[(fita(p_, [w_ * .4, w_, w_ * 1.3]), .006, w_ * .5) for p_, w_ in dobras]):
            T.peca(manto, couro, .012, .003, .02)
            with T.dentro(manto):
                if feitio == 1:                                         # (an ox hide, its own patches on it)
                    for a, b, u, v, h in ((-.09, .49, .045, .030, .5), (-.02, .33, .040, .028, -.4), (-.115, .30, .030, .045, .1), (.055, .46, .028, .040, .2), (-.045, .235, .040, .022, .2), (.02, .55, .035, .020, 0)):
                        T.peca(mo.poe(cv([(-u, 0), (-u * .4, v), (u * .5, v * .7), (u, v * .1), (u * .3, -v), (-u * .6, -v * .7)], 6), a, b, h), 'concha', .0125, .0016, .008)
                if feitio == 2: tufos(T, None, [ab([(-.17, .30 - i * .030), (-.05, .275 - i * .030), (.10, .29 - i * .03)], 6) for i in range(3)], .026, .040, lambda i, j, u: ('ambar', 'cornalina3')[(i + j) % 2], .0125, ponta=.7, treme=.04)
            T.peca(fita([(-.138, .245), (-.05, .222), (.044, .234)], .012), 'cobre', .0135, .003, .006); T.peca(fita([(.082, .575), (.086, .45), (.074, .32), (.043, .222)], .015), 'cobre', .0135, .003, .008)
            T.peca(cv([(-.055, .600), (.030, .602), (.060, .560), (.0, .545), (-.070, .560)], 6), pele, .0128, .004, .02)
            for q in ([(-.052, .56), (-.075, .42), (-.094, .24)], [(.002, .57), (-.008, .42), (-.040, .24)]): T.risco(ab(q, 6), [.002, .005, .003], RISCO, .7, .7)
            for a, b in ((.030, .50), (.026, .405), (.014, .310), (-.055, .475), (-.066, .375), (-.080, .280)) if feitio == 0 else (): T.peca(bola(a, b, .021), 'cobre', .0140, .006, .016); T.peca(bola(a, b, .0075), 'ouro', .018, .003, .006, .0007)
        T.peca(mo.fita(lanca, .0135), '#a5713f', .017, .004, .006)
        with T.em(lanca[1][0], lanca[1][1], 1, g):
            T.peca([(-.012, -.010), (.010, -.024), (.090, 0), (.010, .024), (-.012, .010)], 'cobre', .018, .006, .02); T.peca(mo.fita([(-.030, 0), (.0, 0)], .020), 'ouro', .0195, .003, .006)
            T.risco([(.004, 0), (.075, 0)], .003, RISCO, .7, .7)
        cabeca(T, -.005, .652, .150, giro, False, pele, None, barba, comp, 'ebano', .020, lambda t, zz: elmo(t, zz, metal), idade, perfil, 'ebano')
        t = .575; t = .50; p = A(lanca[0]) + (A(lanca[1]) - lanca[0]) * t
        braco(T, [(-.045, .545), (-.052, .432), (p[0] - .024, p[1] - .006)], [.064, .050, .034], pele, .025, couro, .42, 'cobre'); mao(T, p[0] - .030, p[1] - .012, .058, g - pi / 2 + .1, False, 'agarra', pele, .028)


def lanceiro():
    T = Peca(71)
    def fundo(x, y, r): k = y + r.normal(0, .05); return ('osso' if k > .66 else 'concha' if k > .42 else 'concha2' if k > .24 else 'ambar', r.normal(-.05, .06))
    fiadas(T, ondas(.006, .42), (-.05, .85), (.10, .95), .044, .028, fundo, 0., red=.0014)
    T.peca(caixa(-.02, -.02, .82, .112), 'betume', .001, 0, .01, 0); fiadas(T, reta(0, -.02, -.02), (0, .84), (0, .118), .040, .026, lambda x, y, r: 'lapis2' if r.random() < .4 else 'lapis', .002)
    losangos(T, [(-.03, .108), (.83, .108)], .026, .036, ('cornalina', 'lapis'), .005, 'osso')
    aquil = [(a + (.03 if .0 <= b <= .14 and a > .3 else 0), b - (.012 if .03 > b > -.06 and a > .4 else 0)) for a, b in PERFIL]
    # (the rest of the file, far)
    for i in range(9):
        x = -.02 + i * .040; T.peca(mo.fita([(x, .3), (x + .075, .70)], .006), 'concha3', .0012, .002, .004); T.peca(mo.poe([(-.005, -.008), (.030, 0), (-.005, .008)], x + .075, .70, 1.385), 'cobre', .0014, .002, .005)
    _lanceiro(T, .050, .000, PELE3, '#a8683c', 'ebano', .25, 0, 'cobre', .085, .72, 2)
    _lanceiro(T, .190, .003, PELE4, '#6a3520', None, 0, 0, 'cobre', .058, .85, 1)
    _lanceiro(T, .375, .007, PELE2, '#9a5f34', '#a9a39a', .42, 1., 'cobre', .028, .98, 2, perfil=aquil)
    _lanceiro(T, .600, .011, PELE, '#9c3322', 'ebano', .36, .3, 'cobre', -.004, 1.10, 0)
    T.z0 = .018                                                         # (the old one's hand on his friend's shoulder)
    braco(T, [(.405, .540), (.470, .522), (.540, .588)], [.054, .044, .031], PELE2, .022, '#9a5f34', .30, 'ouro'); mao(T, .537, .585, .070, .10, False, 'aberta', PELE2, .026)
    T.z0 = 0
    return T.pronta()


# ------------------------------ The Snake of the Plant ------------------------------
def cobra():
    T = Peca(83); T.M.append((.012, .022, .965, 0, False)); T.k = .965; cx, cy = .405, .425; pol = lambda a, r: (cx + r * cos(radians_(a)), cy + r * sin(radians_(a)))
    fiadas(T, reta(.5, -.3, -.3), (-.3, 2.0), (-1.0, 1.7), .085, .060, lambda x, y, r: (('#c99a5a', '#b98548', '#d3aa6c')[r.integers(3)], r.normal(0, .06)), 0., red=.002, omb=.008)
    T.peca(bola(cx, cy, .400, n=90), 'betume', .001, .001, .01)
    fiadas(T, arco(cx, cy), (0, tau_), (.318, .392), .074, .074, lambda x, y, r: (('#b5613a', '#a4522e', '#c5764a')[r.integers(3)], r.normal(0, .08)), .006, raio=True, solta=.03, red=.005, omb=.016, m=5)
    fiadas(T, arco(cx, cy), (0, tau_), (.280, .318), .050, .038, lambda x, y, r: ('#8a4426', r.normal(0, .08)), .002, raio=True, solta=.03, red=.003, omb=.01, m=4)
    def agua(x, y, r): k = hypot(x - cx - .03, y - cy - .02) + r.normal(0, .012); return 'turquesa4' if k < .035 else 'turquesa' if k < .10 else 'turquesa2' if k < .17 else 'turquesa3' if k < .235 else 'lapis3'
    T.z0 = -.003; fiadas(T, arco(cx, cy), (0, tau_), (.006, .280), .040, .0195, agua, 0., raio=True)
    for x, y, R in ((.30, .56, .018), (.54, .33, .014), (.36, .29, .012), (.55, .55, .012)): estrela(T, x, y, R, 6, 'osso', .001, miolo=None)
    T.z0 = 0
    # the old skin, empty and pale, on the bricks
    V = ab([pol(a, r) for a, r in ((262, .46), (240, .395), (215, .365), (190, .362), (165, .368), (142, .362), (128, .355))], 14)
    larg = lambda u: .020 + .078 * min(1, u * 1.5)
    with T.corpo((mo.fita(V, [larg(t) for t in np.linspace(0, 1, 9)]), .006, .04)): escamado(T, V, larg, lambda u, v, i, j: (('nacar', 'concha', 'osso')[(i + j) % 3], -.06), .012, .021, .0, ponta=.2, red=.0012)
    for i in range(9): a = A(V[-1]); T.peca(mo.poe(cv(lingua(.070 + .022 * (i % 3), .030, .9), 4), a[0], a[1], radians_(38) + (i - 4) * .30), 'nacar' if i % 2 else 'osso', .0125 + (i % 2) * .0006, .003, .01)
    # the new one, out of its mouth and round the well
    P = ab([pol(a, r) for a, r in ((134, .355), (112, .362), (85, .368), (58, .362), (30, .362), (4, .358), (-22, .345), (-46, .315), (-72, .262), (-100, .215), (-128, .200))] + [(.235, .345), (.215, .435), (.262, .515), (.345, .540), (.415, .545)], 14)
    W = lambda u: .078 + .018 * sin(min(1, u * 1.2) * pi) - .010 * max(0, u - .8) * 5
    def pele(u, v, i, j):
        k = abs((i % 8) - 4) / 4; return 'ouro' if abs(abs(v) - k * .8) < .16 else ('verde2' if abs(v) < k * .8 else 'verde4') if v > -.9 else 'verde'
    T.sombra(mo.fita(P, .125), '#0a0c08', .45, .018)
    with T.corpo((mo.fita(P, [W(t) for t in np.linspace(0, 1, 9)]), .024, .046)): escamado(T, P, W, pele, .016, .0195, .0, ponta=.30, risca=False)
    _planta(T, .640, .520)
    with T.em(.385, .552, .250, -.02):
        mand = cv([(-.10, -.10), (.14, -.215), (.46, -.205), (.74, -.150), (.90, -.095), (.70, -.05), (.30, -.04)], 7)
        with T.corpo((mand, .010, .08)): T.peca(mand, 'ouro', .026, .003, .03)
        c = cv([(-.16, .10), (-.02, .27), (.20, .34), (.42, .30), (.66, .19), (.86, .11), (.97, .02), (.94, -.08), (.82, -.10), (.58, -.05), (.32, -.08), (.10, -.18), (-.10, -.14)], 8)
        with T.corpo((c, .026, .18)):
            T.peca(c, 'verde', .030, .004, .04)
            with T.dentro(c):
                for i in range(6):
                    for j in range(6): T.peca(mo.poe(cv(lingua(.15, .10, .3), 4), .34 - j * .088 + (i % 2) * .04, -.16 + i * .085, pi), ('verde', 'verde2', 'verde4')[(i + 2 * j) % 3], .031 + (6 - j) * .0001, .003, .03, .0009)
                T.peca(cv([(.40, .32), (.60, .24), (.80, .16), (.76, .06), (.58, .10), (.44, .20)], 6), 'verde4', .0315, .004, .04)
            T.risco(ab([(.94, -.055), (.80, -.075), (.58, -.025), (.34, -.055), (.14, -.13)], 7), [.010, .022, .018, .010], RISCO, 1.)
        T.tinta(mo.poe(bola(0, 0, .026, .013), .86, .055, .4), BETUME, 1, 1); T.peca(cv([(.26, .10), (.36, .26), (.54, .25), (.64, .13), (.52, .05), (.36, .04)], 6), 'ouro', .034, .003, .03)
        olho(T, .455, .150, .105, -.14, 'ambar', .037, 'ambar', abre=.62, fenda=.12, ir=.56)
        T.peca(cv([(.22, .20), (.36, .32), (.56, .28), (.68, .17), (.54, .225), (.38, .235)], 6), 'verde2', .040, .005, .03)
    _planta(T, .640, .520, True)
    return T.pronta()


def radians_(a): return a * pi / 180


def _planta(T, x, y, frente=False):
    """The plant of youth: a thorny stem, green leaves, buds of carnelian and one flower open. frente: only the part before the snake's lips."""
    with T.em(x, y, 1, -.10):
        T.z0 = .034 if frente else .022
        if frente:
            T.peca(fita([(-.052, .055), (-.046, .0), (-.052, -.055)], .015), 'verde2', .010, .004, .006)
        else:
            T.peca(fita([(-.080, -.230), (-.062, -.12), (-.047, .0), (-.055, .10), (-.020, .20)], [.012, .014, .015, .012, .008]), 'verde2', 0, .004, .006)
            for i, (a, b, g, L) in enumerate(((-.062, -.10, -.4, .110), (-.066, -.14, 3.4, .100), (-.054, .075, .25, .115), (-.056, .085, 2.75, .105), (-.045, .13, 1.9, .085), (-.072, -.19, -.7, .080), (-.040, .150, .7, .090))):
                q = mo.poe(cv([(0, -.004), (L * .4, -L * .24), (L, 0), (L * .4, L * .24), (0, .004)], 6), a, b, g); T.peca(q, ('verde4', 'verde')[i % 2], .001 + (i % 3) * .0006, .004, .012)
                T.risco(mo.poe(ab([(L * .08, 0), (L * .5, L * .02), (L * .88, 0)], 4), a, b, g), [.001, .003, .001], RISCO, .7, .7)
            for a, b, R in ((-.015, .205, .046),):
                for i in range(7):
                    g = tau_ * i / 7 + .2
                    T.peca(mo.poe(cv([(R * .2, -R * .12), (R * .8, -R * .34), (R * 1.12, 0), (R * .8, R * .34), (R * .2, R * .12)], 4), a, b, g), 'cornalina3' if i % 2 else 'cornalina', .006 + (i % 2) * .0006, .004, .012)
                T.peca(bola(a, b, R * .30), 'ouro', .010, .005, .01)
            for a, b, g in ((.058, .110, .6), (-.155, .130, 2.4), (.045, -.150, -.6)):
                T.peca(mo.poe(cv(lingua(.040, .030, .8), 4), a, b, g), 'cornalina', .004, .005, .012); T.peca(mo.poe(cv(lingua(.020, .032, .4), 4), a, b, g), 'verde2', .006, .004, .008)
        T.z0 = 0


# ------------------------------ The Tablets of Destiny ------------------------------
def destino():
    T = Peca(97); cx, cy = .410, .455
    def noite(x, y, r): k = hypot(x - cx, (y - cy) * .92) + r.normal(0, .03); return 'ambar' if k < .235 else 'cornalina3' if k < .275 else 'cornalina2' if k < .325 else 'ametista' if k < .39 else 'ametista2' if k < .50 else 'ametista3'
    fiadas(T, arco(cx, cy), (0, tau_), (.10, .80), .040, .026, noite, 0., raio=True)
    for i in range(20): a = tau_ * (i + .5) / 20; L = .30 if i % 2 else .345; T.peca(mo.poe([(.10, -.014), (L, 0), (.10, .014)], cx, cy, a), 'ouro' if i % 2 == 0 else 'ambar', .003, .004, .01)
    ped = ('lapis', 'ouro', 'cornalina', 'ouro', 'lapis4', 'ouro')
    _colar(T, [(cx - .070, cy + .20), (.27, .74), (.17, .92)], .0205, ped, .008); _colar(T, [(cx + .070, cy + .20), (.56, .74), (.66, .93)], .0205, ped, .008)
    T.peca(cv([(cx - .10, cy + .155), (cx - .085, cy + .215), (cx, cy + .235), (cx + .085, cy + .215), (cx + .10, cy + .155)], 6), 'ouro', .012, .006, .02)
    _tabua(T, cx, cy, .285, .345, .035, .012, True, '#d9803a')
    # hands from every side
    def chega(P, w, pele, k, manga, bra, z, pose='aberta', vira=False, corte_=.55):
        q = ab(P, 10); g = atan2(*(q[-1] - q[-4])[::-1]); braco(T, P, [w * 1.35, w * 1.1, w * .78], pele, z, manga, corte_, bra, .012); mao(T, *q[-1], k, g, vira, pose, pele, z + .003)
    chega([(-.06, .46), (.03, .47), (.115, .475)], .066, PELE, .150, 'lapis', 'ouro', .020)
    chega([(-.06, .10), (.06, .17), (.155, .245)], .070, PELE4, .155, 'osso', 'cornalina', .022, vira=True)
    chega([(.30, -.08), (.325, .03), (.350, .125)], .062, PELE3, .140, 'cornalina', 'ouro', .024)
    chega([(.70, -.06), (.640, .06), (.585, .160)], .064, '#8f6a50', .150, '#6d7f5a', None, .022, vira=True)
    chega([(.88, .33), (.79, .365), (.690, .390)], .068, PELE2, .150, 'turquesa2', 'ouro', .021, 'aponta')
    chega([(.50, .98), (.485, .87), (.465, .775)], .062, 'ouro', .140, 'lapis2', 'cornalina', .024, vira=True)
    with T.nivel(.020):                                                # (and the thief's own claw: the storm bird's)
        for i in range(6): T.peca(mo.poe(cv(lingua(.10, .060, .6), 4), .845 - i * .024, .690 - i * .010, 2.8 + (i % 2) * .5), ('cornalina', 'cornalina2', 'ambar')[i % 3], .001 * i, .005, .02)
        T.peca(fita([(.76, .655), (.70, .625), (.655, .60)], [.052, .046, .050]), 'ouro2', .007, .007, .02)
        for a, L in ((2.75, .125), (3.35, .140), (3.95, .125)):
            b = (.655, .600); m = (b[0] + L * .55 * cos(a), b[1] + L * .55 * sin(a) + .018); f = (b[0] + L * cos(a + .10), b[1] + L * sin(a + .10))
            T.peca(fita([b, m, f], [.040, .038, .028]), 'ouro2', .008, .007, .018); h = (f[0] + .040 * cos(a + .75), f[1] + .040 * sin(a + .75))
            T.peca(fita([f, ((f[0] + h[0]) / 2 - .003, (f[1] + h[1]) / 2 + .003), h], [.024, .017, .002]), 'obsidiana', .010, .005, .01)
    return T.pronta()


# ------------------------------ The Flood ------------------------------
def _corda(T, x, y, L, g, w, pedra, z):
    """A rope of rain: two strands wound."""
    d = A([cos(g), sin(g)]); N = A([-d[1], d[0]]); n = max(3, int(L / (w * 1.5)))
    for i in range(n):
        c = A([x, y]) + d * L * (i + .5) / n; e = L / n
        T.peca(cv([c - d * e * .72 - N * w * .42, c - d * e * .10 - N * w * .50, c + d * e * .72 + N * w * .42, c + d * e * .10 + N * w * .50], 5), pedra
               if isinstance(pedra, str) else pedra[i % len(pedra)], z, w * .22, w * .5, .0008)


def diluvio():
    T = Peca(103); r = np.random.default_rng(8); lx, ly = .440, .520
    def ceu(x, y, q): k = hypot(x - lx, y - ly) + q.normal(0, .04); return 'ametista' if k < .24 else 'lapis3' if k < .40 or q.random() < .5 else 'ametista3'
    fiadas(T, reta(-.35, -.4, .2), (-.3, 1.8), (-.5, 1.4), .060, .028, ceu, 0.)
    for x, y, R, s_ in ((.66, .80, .075, -1), (.50, .86, .060, 1), (.35, .83, .070, -1), (.20, .80, .065, 1), (.79, .74, .060, 1), (.09, .73, .060, -1)):   # (the clouds, wound up)
        e = mo.espiral(x, y, R, R * .14, .4 if s_ > 0 else 2.7, s_ * 1.6, 60); T.peca(bola(x, y, R * 1.10), '#3c4a66', .004, .004, .03); T.peca(mo.fita(e, np.linspace(.32, .16, len(e)) * R), 'nacar3', .007, .005, R * .15)
    for i, (x, y) in enumerate(((.30, .895), (.42, .905), (.58, .895), (.70, .885))): estrela(T, x, y, .016, 6, 'ouro', .012, miolo=None)
    G = -1.88
    for i in range(16): x = r.uniform(.0, .95); _corda(T, x, .80, r.uniform(.45, .62), G + r.normal(0, .02), .0095, ('nacar3', '#5d6f8c'), .003)
    # the city: what still stands
    T.z0 = .008
    def casa(x, y, w, h, c, jan=()):
        q = caixa(x - w / 2, y, x + w / 2, y + h)
        with T.corpo((q, .008, .03)):
            with T.dentro(q): fiadas(T, reta(0, x - w / 2, y), (0, w), (0, h + .02), .042, .024, lambda a, b, q_: (c, q_.normal(0, .08) + .55 * np.exp(-hypot(a - lx, b - ly) / .10) - .35), .002, red=.002, omb=.006)
        n = max(3, int(w / .046))
        [T.peca([(x - w / 2 + (i + a) * w / n, y + h + b) for a, b in ((.06, 0), (.06, .011), (.24, .011), (.24, .022), (.40, .022), (.40, .032), (.60, .032), (.60, .022), (.76, .022), (.76, .011),
               (.94, .011), (.94, 0))], c, .004, .003, .008, tom=-.15) for i in range(n)]
        T.peca(caixa(x - w / 2 - .006, y + h - .012, x + w / 2 + .006, y + h + .003), 'turquesa2', .005, .003, .005)
        for a, b in jan: T.peca(cv([(a - .014, b), (a - .014, b + .034), (a, b + .046), (a + .014, b + .034), (a + .014, b)], 3), 'betume', .006, .001, .004)
    casa(.095, .15, .19, .275, '#7a6a5c', ((.06, .36), (.125, .36))); casa(.730, .15, .20, .315, '#6f6258', ((.70, .40), (.765, .40)))
    T.z0 = .013
    casa(.430, .15, .42, .250, '#a08a70', ((.27, .335), (.60, .335)))
    T.z0 = .018; casa(.440, .39, .350, .292, '#b39a7a')
    for x in (.284, .596): T.peca(caixa(x - .012, .40, x + .012, .668), '#c9ae88', .0045, .004, .008)
    T.z0 = .022; casa(.440, .690, .180, .078, '#9c876c', ((.405, .706), (.475, .706)))
    # the one lamp
    T.z0 = .020
    J = lambda k: cv([(lx - .078 * k, ly - .098 * k), (lx - .078 * k, ly + .030 * k), (lx - .056 * k, ly + .088 * k), (lx, ly + .112 * k), (lx + .056 * k, ly + .088 * k), (lx + .078 * k, ly + .030 * k), (lx + .078 * k, ly - .098 * k)], 5)
    with T.em(-.2 * lx, -.2 * ly, 1.2):
        for i in range(16): a = tau_ * i / 16; T.peca(mo.poe([(.118, -.006), (.118 + (.058 if i % 2 else .036), 0), (.118, .006)], lx, ly + .004, a), 'ambar', .0052, .003, .004, .0008)
        T.peca(J(1.18), 'ouro2', .006, .005, .012); T.peca(J(1.), 'ambar', .007, .001, .01, tom=.10); T.sombra(bola(lx + .030, ly - .004, .040, .052), '#fff0b0', .9, .018, J(1.))
        with T.dentro(J(1.)):                                               # (she keeps the flame with her hand)
            T.peca(cv([(lx - .100, ly - .11), (lx - .092, ly - .040), (lx - .060, ly - .012), (lx - .022, ly - .030), (lx - .006, ly - .11)], 6), 'lapis2', .0095, .005, .02)
            T.peca(cv([(lx - .100, ly + .05), (lx - .060, ly + .092), (lx - .020, ly + .070), (lx - .022, ly + .040), (lx - .044, ly + .020), (lx - .030, ly - .020), (lx - .066, ly - .034), (lx - .100, ly - .06)], 7), 'cornalina2', .0098, .005, .02)
            cabeca(T, lx - .044, ly + .026, .098, -.10, False, PELE, 'ebano', None, 0, 'ebano', .0105, None, 0, [(a - (.045 if -.02 <= b <= .16 and a > .3 else 0), b) for a, b in PERFIL])
            T.peca(cv([(lx - .100, ly + .03), (lx - .092, ly + .080), (lx - .050, ly + .096), (lx - .010, ly + .076), (lx - .030, ly + .066), (lx - .058, ly + .050), (lx - .064, ly - .010), (lx - .100, ly - .03)], 7), 'cornalina2', .0135, .005, .016)
            braco(T, [(lx - .062, ly - .060), (lx - .030, ly - .096), (lx + .012, ly - .090)], [.030, .024, .016], PELE, .0125, 'lapis2', .55, 'ouro')
            mao(T, lx + .012, ly - .089, .042, .05, False, 'aberta', PELE, .0126)
        T.peca(cv([(lx + .000, ly - .062), (lx + .010, ly - .086), (lx + .044, ly - .086), (lx + .070, ly - .058), (lx + .042, ly - .064)], 5), '#8f451f', .013, .005, .012)
        T.peca(cv([(lx + .044, ly - .062), (lx + .020, ly - .024), (lx + .036, ly + .010), (lx + .050, ly + .056), (lx + .058, ly + .010), (lx + .070, ly - .024), (lx + .060, ly - .058)], 6), 'cornalina3', .014, .005, .014)
        T.peca(cv([(lx + .046, ly - .058), (lx + .030, ly - .028), (lx + .048, ly + .026), (lx + .062, ly - .026), (lx + .056, ly - .056)], 6), 'osso', .017, .002, .008, .0004)
        T.peca(caixa(lx - .112, ly - .120, lx + .112, ly - .100), '#c9ae88', .012, .005, .01)
    # palms and what floats
    for x, y, g in ((.235, .295, .25), (.640, .300, -.2)):
        T.peca(fita([(x, y - .10), (x - g * .04, y), (x - g * .12, y + .06)], [.024, .020, .016]), '#6a4a30', .004, .005, .01)
        for i in range(7):
            a = .15 + i * .46 - .2; q = ab([(0, 0), (.055 * cos(a), .055 * sin(a) + .010), (.105 * cos(a) - .025, .100 * sin(a) - .030)], 6) + (x - g * .12, y + .06)
            T.peca(mo.fita(q, [.012, .026, .004]), ('verde2', 'verde3', 'turquesa2')[i % 3], .008, .004, .01)
    # the water without end
    T.z0 = .020
    def mar(P, larg, ped, z, cr): _onda(T, P, larg, ped, z, cr)
    mar([(-.05, .285), (.08, .265), (.20, .285), (.33, .255), (.46, .272), (.60, .250), (.72, .282), (.86, .262)], [.020, .024, .03, .04], ['turquesa2', '#2f6076', 'lapis2', 'turquesa3'], .000, 'nacar')
    for i in range(7):
        b = .240 - i * .020; w = .055 - i * .005
        T.peca(cv([(lx - w, b), (lx - w * .3, b + .007), (lx + w * .4, b + .004), (lx + w, b - .002), (lx + w * .3, b - .008), (lx - w * .4, b - .005)], 5), 'ouro' if i % 2 == 0 else 'ambar', .006, .003, .005)
    onda_garra(T, .155, .245, .080, 1, '#2f6076', .008, 'nacar', 'turquesa'); onda_garra(T, .700, .235, .065, -1, '#2f6076', .008, 'nacar', 'turquesa')
    mar([(-.05, .15), (.10, .165), (.24, .12), (.40, .135), (.55, .105), (.70, .15), (.86, .135)], [.024, .026, .03, .05], ['turquesa', 'turquesa2', '#2f6076', 'lapis3'], .014, 'nacar')
    with T.em(.545, .130, 1, .30), T.nivel(.017):
        T.peca(cv([(-.050, .0), (-.038, .042), (.0, .058), (.036, .044), (.050, .0), (.03, -.03), (-.03, -.03)], 6), '#b5713f', .0, .010, .03)
        T.peca(cv([(-.018, .054), (-.024, .078), (.024, .078), (.018, .054)], 4), '#b5713f', .002, .005, .01)
        [T.risco(ab([(-.046, .012 + i * .014), (0, .004 + i * .016), (.046, .014 + i * .014)], 5), .003, RISCO, .7, .8) for i in range(2)]
    onda_garra(T, .330, .075, .050, 1, 'turquesa2', .019, 'nacar', 'turquesa'); onda_garra(T, .620, .070, .046, -1, 'turquesa2', .019, 'nacar', 'turquesa')
    T.z0 = 0
    for x, L in ((.13, .52), (.232, .60), (.365, .10), (.475, .08), (.70, .56), (.79, .50), (.89, .60), (.05, .40), (.98, .55)): _corda(T, x, .84 if L > .4 else .92, L, G, .0135, ('nacar', 'nacar2'), .042)
    return T.pronta()


FAZ = dict(tiamat=tiamat, humbaba=humbaba, anzu=anzu, touroceu=touroceu, escorpiao=escorpiao, lamassu=lamassu, lanceiro=lanceiro, cobra=cobra, destino=destino, diluvio=diluvio)
if __name__ == '__main__': banca('classico', FAZ)
