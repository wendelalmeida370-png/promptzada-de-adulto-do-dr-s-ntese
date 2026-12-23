# asteca_codice: the great wall of the Aztec hall — the rain is called. In the middle the mountain that is full of water, its mouth the
# mouth of the earth, a tree in flower on its top and the sun behind; the river runs out of it both ways along the whole foot. From the
# left the feathered serpent comes, coil over coil, with the wind and the rain clouds; from the right the jaguar answers with the shell, its voice
# in scrolls. Between them what the rain is for: the maize, the maguey, the prickly pear, the cacao, the beasts and birds of the place.
# 7.0 × 3.6 m, and it closes on itself: a wall may take it from anywhere.
from asteca_figuras import *

W_, H_ = 7.0, 3.6
# (painted on the white lime itself, as a book is: the hall's walls are light, and its red is kept for the floor and the throne — D-1269)
CEU0, CEU1, LONGE, LONGE2, SOL0, SOL1, SOL2, RISCO = '#e6d3a4', '#efe5cf', '#dcc596', '#cfb27e', '#efdcae', '#e0a650', '#b0462e', '#a9743f'
AGUA, AGUA2, AGUA3 = '#2f8f93', '#1c5f6c', '#8fcfc2'


def chao(x): return .60 + .035 * np.sin(2 * pi * x / W_ * 3 + .5) + .018 * np.sin(2 * pi * x / W_ * 7 + 2)


def montanha(T, x, y, k=1., ln=.013):
    """The water mountain, 1.5 high: its green net of fields, its knobs of stone, the maw of the earth at its foot with the water in it."""
    L = T.em(x, y, k); l = (ln, TINTA); F_ = cv([(-1.02, -.02), (-.98, .26), (-.80, .50), (-.62, .84), (-.44, 1.20), (-.24, 1.44), (0, 1.52), (.24, 1.44), (.44, 1.20), (.62, .84), (.80, .50), (.98, .26), (1.02, -.02)], 9)
    B = mo.curva([(-.99, .24), (-.80, .50), (-.62, .84), (-.44, 1.20), (-.24, 1.44), (0, 1.52), (.24, 1.44), (.44, 1.20), (.62, .84), (.80, .50), (.99, .24)], 12); s = np.linspace(0, len(B) - 1, 17).astype(int)
    for i, q in enumerate(s): b = B[q]; d = np.array([b[0] * .55, b[1] - .60]); d /= hypot(*d); L.forma(bola(b[0] + d[0] * .025, b[1] + d[1] * .025, .085, .075, n=20), (OCRE, TURQ)[i % 2], .004, .008, .05, linha=l); o = b + d * .030; L.forma(bola(o[0], o[1], .048, .042, n=18), CREME, .008, .003, .02, linha=(ln * .7, TINTA)); L.mancha(bola(o[0], o[1], .026, .022, n=14), VERM)
    L.forma(F_, '#2c7d56', .010, .03, .22, linha=l)
    with L.dentro(F_):
        for i in range(-9, 10):                                        # (the net of the fields, and in each a seed)
            for s_ in (-1, 1): L.linha(ab([(i * .17, -.1), (i * .17 + s_ * .42, .75), (i * .17 + s_ * .84, 1.7)]), .017, PLUMA3, .5)
        for j in range(12):
            for i in range(-7, 8): px, py = (i + .5 * (j % 2)) * .17, .125 + j * .150; L.mancha(bola(px, py, .022, .030, n=12), (OCRE2, CREME, TURQ2)[(i + j) % 3]); L.linha([(px, py - .012), (px, py + .012)], .010, VERM)
        for y0, y1, c in ((-.1, .115, VERM), (.115, .165, OCRE), (.165, .185, CREME)): L.forma(caixa(-1.2, y0, 1.2, y1), c, .012, .006, .02, linha=(ln * .8, TINTA))
        for i in range(-8, 9): L.forma(bola(i * .135, .050, .038, n=18), CREME, .016, .008, .03, linha=(ln * .8, TINTA)); L.mancha(bola(i * .135, .050, .014, n=10), TINTA)
    # the maw of the earth: the lip that is a frame of jade, its fangs, the dark, the water that comes; over it the two ringed eyes under their plumed brows
    C_ = cv([(-.46, -.10), (-.47, .28), (-.38, .47), (-.18, .55), (.18, .55), (.38, .47), (.47, .28), (.46, -.10)], 8); L.forma(cv([(-.70, -.02), (-.70, .34), (-.56, .64), (-.26, .77), (.26, .77), (.56, .64), (.70, .34), (.70, -.02)], 8), VERM, .020, .022, .06, linha=l); L.forma(cv([(-.61, -.02), (-.61, .33), (-.49, .58), (-.23, .69), (.23, .69), (.49, .58), (.61, .33), (.61, -.02)], 8), CREME, .026, .012, .05, linha=l); L.forma(C_, '#140e0f', -.012, .0, .02, linha=l)
    V0, V1 = (mo.curva([(-k_ * .66, -.02), (-k_ * .655, .335), (-k_ * .525, .61 * h_), (-.245, .73 * h_), (.245, .73 * h_), (k_ * .525, .61 * h_), (k_ * .655, .335), (k_ * .66, -.02)], 12) for k_, h_ in ((1., 1.), (.80, .845)))
    for i in range(15): p = V0[int((i + .5) / 15 * (len(V0) - 1))]; joia(L, p[0], p[1], .036, .034, (TURQ, CREME, OCRE), w=ln * .6)
    for i in range(1, 28): p, q = (V[int(i / 28 * (len(V) - 1))] for V in (V0 * [.90, .92], V1 * [.985, 1.0])); L.linha([p, q], ln * .7, TINTA, .5)
    with L.dentro(C_): [L.linha(np.stack([q * .46 * np.sin(np.linspace(-1.5, 1.5, 40)), .30 * q * np.cos(np.linspace(-1.5, 1.5, 40)) + .16], 1), .016, '#5a1a18', alfa=.8) for q in (.75, .95, 1.15)]
    for i, a in enumerate((.20, .275, .34, .42, .5, .58, .66, .725, .80)): p = V1[int(a * (len(V1) - 1))]; g_ = i in (1, 7); h = (.30 if g_ else .115 - .02 * abs(i - 4) / 4); s_ = 1 if i > 4 else -1; L.forma(cv([(p[0] - .040, p[1] + .025), (p[0] + .040, p[1] + .025), (p[0] + .028 - s_ * .0, p[1] - h * .55), (p[0] + s_ * .035 * g_, p[1] - h), (p[0] - .028, p[1] - h * .55)], 5), OCRE2 if g_ else CREME, .036, .012, .03, linha=(ln * .9, TINTA))
    for s_ in (-1, 1):
        E = L.em(s_ * .30, .93)
        for i in list(range(0, 9, 2)) + list(range(1, 9, 2)): b_ = pi / 2 + (i - 4) * .30 - s_ * .10; pena(E, (cos(b_) * .10, sin(b_) * .10), b_, .19 - .012 * abs(i - 4), .062, (TURQ, OCRE)[i % 2], .030 + .001 * (i % 2), 0, (ln * .8, TINTA), CREME, None, .66)
        E.forma(bola(0, 0, .135, n=40), TURQ, .036, .014, .05, linha=l); E.forma(bola(0, 0, .092, n=36), CREME, .042, .004, .02, linha=(ln * .8, TINTA)); E.forma(bola(0, 0, .064, n=30), VERM, .044, .010, .05, linha=(ln * .8, TINTA)); E.forma(cv([(-.150, .02), (-.10, .145), (.10, .145), (.150, .02), (.07, .045), (-.07, .045)], 7), AZUL, .056, .012, .03, linha=l); [E.mancha(bola(q, .088 - abs(q) * .18, .011), CREME) for q in (-.08, -.027, .027, .08)]; E.mancha(bola(0, -.012, .026), TINTA)
        voluta(L, ab([(s_ * .64, .02), (s_ * .80, .10), (s_ * .86, .24)]), .105, OCRE, 1.15, .075, -s_, .038, ln, VERM)
    L.forma(cv([(-.09, .76), (-.075, .90), (-.035, 1.02), (.035, 1.02), (.075, .90), (.09, .76), (0, .73)], 7), OCRE, .036, .020, .05, linha=l); [voluta(L, ab([(s_ * .015, .775), (s_ * .070, .785)]), .055, OCRE2, 1.0, .040, -s_, .046, ln * .9) for s_ in (-1, 1)]; joia(L, 0, 1.10, .062, .036, (TURQ, CREME, VERM), True, 1.6, ln * .8)


def nascente(T, x, y, ln=.012):
    """The water comes out of the maw and over the bank."""
    L = T.em(x, y); f = cv([(-.40, .02), (-.36, .16), (-.12, .235), (.12, .235), (.36, .16), (.40, .02), (.46, -.12), (.62, -.24), (-.62, -.24), (-.46, -.12)], 8); L.forma(f, AGUA, .006, .012, .05, linha=(ln, TINTA))
    with L.dentro(f):
        for i in range(7): q = np.linspace(-1, 1, 40); u = .30 + i * .10; L.linha(np.stack([q * u, .30 - i * .075 - .07 * (1 - q * q) * -1 + .010 * np.cos(q * 18 + i * pi)], 1), (.016, .009)[i % 2], (AGUA2, AGUA3)[i % 2], .3)
        for k in (-.26, -.09, .09, .26): L.linha(ab([(k * .8, .20), (k * 1.05, .02), (k * 1.7, -.22)]), .010, AGUA3, .2)
    for k, s_ in ((-.44, -1), (.44, 1)): voluta(L, ab([(k * .84, .0), (k * 1.0, -.055), (k * 1.24, -.05)]), .055, AGUA3, 1.15, .045, s_, .016, ln * .9, AGUA2)


def arvore(T, x, y, k=1., ln=.012, seed=2):
    """The tree in flower, 1.35 high and wider than that: two trunks wound one on the other, boughs that end in flowers, one leaf over another."""
    L = T.em(x, y, k); g = np.random.default_rng(seed); l = (ln, TINTA); tr = '#7e4a2a'
    ramos = [[(-.02, .20), (-.22, .46), (-.60, .52), (-.98, .40)], [(.02, .22), (.24, .46), (.60, .56), (1.0, .46)], [(-.03, .40), (-.20, .72), (-.56, .86), (-.86, .98)], [(.03, .42), (.18, .74), (.54, .92), (.84, 1.0)], [(0, .44), (-.08, .82), (-.24, 1.06), (-.36, 1.28)], [(0, .44), (.08, .84), (.22, 1.10), (.34, 1.30)]]
    for q, r in enumerate(ramos):
        P = ab(r, 14); n = len(P); d = np.gradient(P, axis=0)
        for i in range(8, n, 3):
            for s in (-1, 1): a = atan2(d[i][1], d[i][0]) + s * g.uniform(.8, 1.2); folha(L, P[i], a, g.uniform(.17, .24), .068, (PLUMA2, PLUMA, '#5aa06a')[int(g.integers(3))], .010 + .001 * (i % 3), -s * .5, ln * .75)
        f = mo.fita(P, [.085, .060, .045, .026]); L.forma(f, tr, .014, .012, .03, linha=l)
        for i, s in ((int(n * .45), 1), (int(n * .62), -1), (int(n * .999), 1))[:2]: a = atan2(d[i][1], d[i][0]) + s * .9; e = P[i] + np.array([cos(a), sin(a)]) * .13; L.linha([P[i], e], [.026, .014], tr, .4); G = L.em(e[0], e[1], .135, a - pi / 2); G.z0 = .014; flor(G, 1, (VERM2, CREME, ROSA)[(q + i) % 3], (OCRE2, VERM)[(q + i) % 3 == 1], CREME, .008, ln * .8 / .135)
        a = atan2(d[-1][1], d[-1][0]); G = L.em(P[-1][0], P[-1][1], .200, a - pi / 2); G.z0 = .016; flor(G, 1, VERM2 if q % 2 else CREME, OCRE2 if q % 2 else VERM, CREME, .008, ln / .200)
    for s in (-1, 1): t = np.linspace(0, 1, 40); P = np.stack([s * .055 * np.cos(t * 2 * pi * 1.25), -.12 + t * .60], 1); L.forma(mo.fita(P, [.15, .105, .095, .085]), tr if s < 0 else '#99602f', .018 + .004 * (s > 0), .016, .045, linha=l); L.linha(P[4:-3], [.010, .014, .008], mix(tr, TINTA, .5), .5)


def agua(T, ln=.010):
    """The river along the foot: its crest thrown up in curls that end in shells and ringed discs, its current in lines, what lives in it."""
    x = np.linspace(-1.5 * W_, 2.5 * W_, 2400); topo = lambda x: .455 + .014 * np.sin(2 * pi * x / W_ * 9)
    T.forma(np.vstack([np.stack([x, topo(x)], 1), [(2.5 * W_, .1), (-1.5 * W_, .1)]]), AGUA, .004, .004, .02, linha=(ln, TINTA), tom=0); T.linha(np.stack([x, topo(x) - .020], 1), .014, AGUA3)
    for i in range(6): T.linha(np.stack([x, .400 - i * .052 + .013 * np.sin(2 * pi * x / W_ * (15 + i % 2) + i * 1.9)], 1), (.012, .007)[i % 2], (AGUA2, AGUA3)[i % 2], .3 * (i % 2 == 0), alfa=.85)
    n = 15
    for i in range(n):
        X = (i + .5) * W_ / n; v = 1 if X > 3.75 else -1; c = T.em(X, .445, 1, 0, v < 0); voluta(c, ab([(-.13, -.055), (-.05, -.015), (.0, .035), (.015, .070)]), .062, AGUA3, 1.25, .036, -1, .010, ln * .9, AGUA2); G = c.em(.135, .050, .034, -.7)
        if i % 2: concha(G, 1, .012, .22)
        else: joia(c, .130, .040, .026, .012, (CREME, TURQ, VERM), w=ln * .7)


def nuvem(T, x, y, k, ln=.011, vira=False, chuva=True):
    """A cloud of scrolls with the rain hung from it in strings, a drop at every end."""
    L = T.em(x, y, k, 0, vira)
    if chuva:
        for i in range(7): X = -.42 + i * .14; h = .30 + .10 * (i % 2) + .06 * sin(i * 2.1); L.linha([(X, -.06), (X - .02, -.06 - h)], .012, AGUA2, .3); [L.forma(cv([(X - .02, -.02 - q), (X + .012, -.075 - q), (X - .02, -.115 - q), (X - .052, -.075 - q)], 5), (TURQ, AGUA3)[(i + m) % 2], .006, .006, .02, linha=(ln * .8, TINTA)) for m, q in enumerate((h * .45, h))]
    for P_, w_, r, s, c, z in (([(-.32, -.04), (-.40, .06), (-.42, .14)], .17, .085, 1, '#cfdccc', .010), ([(.32, -.04), (.40, .06), (.42, .14)], .17, .085, -1, '#cfdccc', .010), ([(-.12, -.04), (-.16, .12), (-.14, .24)], .19, .095, 1, CREME, .014), ([(.12, -.04), (.18, .10), (.17, .19)], .18, .090, -1, CREME, .018)): voluta(L, ab(P_), w_, c, 1.3, r, s, z, ln, TURQ)
    L.forma(cv([(-.50, -.065), (-.46, .0), (.46, .0), (.50, -.065), (.46, -.095), (-.46, -.095)], 6), TURQ, .024, .010, .03, linha=(ln, TINTA)); [joia(L, X, -.045, .026, .030, (CREME, AZUL, OCRE), w=ln * .5) for X in np.linspace(-.38, .38, 7)]


def cacaueiro(T, x, y, k=1., ln=.012):
    """The cacao, 2.3 high: pods on the bare trunk, great hanging leaves, a bough held out for whoever hangs from it."""
    L = T.em(x, y, k); l = (ln, TINTA); tr = '#6e4630'; g = np.random.default_rng(8)
    ramos = ([(0, 1.35), (-.18, 1.72), (-.52, 1.92), (-.80, 1.90)], [(0, 1.30), (.20, 1.66), (.50, 1.84), (.78, 1.76)], [(0, 1.40), (-.04, 1.85), (-.20, 2.20)], [(0, 1.40), (.08, 1.80), (.28, 2.12)])
    for r in ramos:
        P = ab(r, 14); n = len(P)
        for i in range(12, n, 4):
            for s in (-1, 1): folha(L, P[i], (-pi / 2 + s * g.uniform(.3, .9)) if i % 8 else pi / 2 - s * .9, g.uniform(.28, .38), .105, ('#2c7d56', PLUMA2, '#5aa06a', '#8a6a34')[int(g.integers(4)) if g.random() < .9 else 3], .008 + .001 * (i % 4), s * .35, ln * .8)
        L.forma(mo.fita(P, [.095, .065, .045, .022]), tr, .014, .012, .03, linha=l)
    f = mo.fita(ab([(-.02, -.05), (.03, .45), (-.03, .95), (0, 1.42)], 10), [.21, .135, .120, .115]); L.forma(f, tr, .016, .022, .06, linha=l); [L.linha(ab([(a, y0), (a + .02, y0 + .12), (a - .01, y0 + .22)]), [.006, .012, .005], mix(tr, TINTA, .5), .6) for a, y0 in ((-.03, .1), (.03, .30), (-.03, .52), (.02, .75), (-.02, 1.0))]
    for x_, y_, a, k_, c in ((-.09, .62, -.5, .30, BARRO), (.09, .86, .5, .32, OCRE), (-.08, 1.12, -.42, .31, VERM2), (.08, 1.30, .45, .28, BARRO), (.09, .40, .6, .24, '#7fa04a')): cacau(L.em(x_, y_, k_, a), c, ln / k_)


def moldura(T):
    """The night sky over it, with its open eyes; the red foot below."""
    T.forma(caixa(-10.5, 3.385, 17.5, 3.7), '#1d3550', .010, .004, .01, linha=(.012, TINTA), tom=0); [T.forma(caixa(-10.5, a, 17.5, b), c, z, .004, .008, linha=(.007, TINTA), tom=0) for a, b, c, z in ((3.385, 3.415, VERM, .014), (3.560, 3.7, REB, .016), (.0, .085, VERM, .014), (.085, .110, CREME, .012))]; n = 14; u = W_ / n
    for i in range(n):
        x = (i + .5) * u
        if i % 2: T.forma(bola(x, 3.488, .050), CREME, .016, .010, .04, linha=(.009, TINTA)); T.forma(bola(x, 3.480, .024), VERM, .020, .006, .02, linha=(.006, TINTA)); T.linha(ab([(x - .066, 3.500), (x, 3.552), (x + .066, 3.500)]), [.010, .026, .010], VERM2, .4)
        else: joia(T, x, 3.488, .046, .014, (TURQ, CREME, OCRE), w=.008)
        for s in (-1, 1): T.linha([(i * u - s * .045, 3.437), (i * u + s * .045, 3.538)], .014, OCRE2, .5)
        for s in (0, .5): f = une(*[caixa((i + s) * u + .012 + q * .022, .020 + q * .018, (i + s) * u + .240 - q * .022, .040 + q * .018) for q in range(3)]); T.forma(f, (OCRE, TURQ)[int(s * 2)], .018, .004, .010, linha=(.006, TINTA))


def terra(T, ln=.011):
    """The bank they all stand on: earth, marked as they mark it, its grass."""
    x = np.linspace(-1.5 * W_, 2.5 * W_, 2600); T.forma(np.vstack([np.stack([x, chao(x)], 1), [(2.5 * W_, .3), (-1.5 * W_, .3)]]), '#b9773a', .004, .012, .04, linha=(ln, TINTA), tom=0); T.linha(np.stack([x, chao(x) - .022], 1), .016, OCRE2); g = np.random.default_rng(3)
    for i in range(46): X = (i + .5) * W_ / 46; Y = chao(X) - .062 - .030 * (i % 2); T.linha(np.stack([X + np.cos(np.linspace(pi, 2 * pi, 8)) * .026, Y + np.sin(np.linspace(pi, 2 * pi, 8)) * .020], 1), .009, '#5e3318', .4); T.mancha(bola(X, Y + .004, .008), VINHO)
    for i in range(58): X = g.uniform(0, W_); [T.linha(ab([(X + d * .012, chao(X) - .004), (X + d * .022, chao(X) + .035), (X + d * .045, chao(X) + g.uniform(.05, .09))]), [.012, .008, .003], (PLUMA2, PLUMA)[i % 2]) for d in (-1, 0, 1)]


def longe(T):
    """What is far, in two tones of the ground itself: the sun coming up behind the mountain, hills, their trees."""
    X, Y = 3.75, 2.18
    for r, c in ((1.52, SOL0), (1.36, SOL1), (1.12, SOL2)): T.mancha(bola(X, Y, r, n=90), c)
    for i in range(24): a = 2 * pi * i / 24; T.mancha(mo.poe([(1.17, -.055), (1.31, 0), (1.17, .055)], X, Y, a), VERM if i % 2 else OCRE2)
    [T.linha(mo.poe(bola(0, 0, r, n=90), X, Y), .010, RISCO, alfa=.8) for r in (1.36, 1.12)]; x = np.linspace(-1.5 * W_, 2.5 * W_, 2000)
    for h, a, n, f, c in ((1.22, .20, 3, .9, LONGE), (.98, .15, 5, 2.2, LONGE2)):
        q = lambda x: h + a * np.sin(2 * pi * x / W_ * n + f) + a * .35 * np.sin(2 * pi * x / W_ * (n * 2 + 1) + f * 3); T.forma(np.vstack([np.stack([x, q(x)], 1), [(2.5 * W_, .3), (-1.5 * W_, .3)]]), c, .001, .002, .02, tom=0); T.linha(np.stack([x, q(x)], 1), .009, RISCO, alfa=.8)
        for i in range(13): X_ = (i + .3 * sin(i * 5.) + .5) * W_ / 13; y = q(X_); T.linha([(X_, y), (X_, y + .08)], .010, RISCO); T.mancha(bola(X_, y + .115, .045, .055), mix(c, '#4d6a3c', .45))


def codice(P=None):
    T = Tela(W_, H_, 2048, 1024, CEU0, 2, True, False, 21); T.pena = .30; T.mancha(caixa(-10.5, 0, 17.5, 3.6), (CEU0, CEU1, (0, .6), (0, 3.2))); ln = .012
    longe(T); terra(T); sobre = lambda x, k=1., v=False, d=0., g=0.: T.em(x, float(chao(x)) - .012 + d, k, g, v)
    cacaueiro(T, 6.72, float(chao(6.72)) - .03, 1.12); 
    # behind the mountain's shoulders
    milho(sobre(2.62, .84)); milho(sobre(2.40, .72, True)); juncos(sobre(4.98, .72), 6, 5); milho(sobre(4.80, .74, True))
    arvore(T, 3.75, 2.05, .93); montanha(T, 3.75, .60, 1.0)
    macaco(T.em(4.46, 2.475, .70), .017); arara(T.em(2.50, 2.84, .56, -.10), .018)
    # the serpent: up, over and down
    P_ = ab([(.06, .86), (.02, 1.22), (.10, 1.72), (.36, 2.24), (.80, 2.46), (1.18, 2.14), (1.30, 1.64), (1.46, 1.20), (1.80, 1.06), (2.04, 1.32), (2.04, 1.74), (2.22, 1.98), (2.44, 1.98)], 26)
    nuvem(T, 1.46, 2.97, .86); nuvem(T, .32, 3.03, .66, vira=True)
    maguey(sobre(.70, .74), 1, 9, .017); coelho(sobre(1.16, .46), .026); tagete(sobre(1.50, .50), 5, .013); borboleta(T.em(1.66, 1.86, .34, .25), OCRE, VERM, TURQ, .036); colibri(T.em(.52, 1.98, .36, .05), .032); borboleta(T.em(.86, 1.62, .30, -.3), CREME, AZUL, VERM2, .040)
    serpente(T, P_, .150, 1, .016, TURQ, TURQ2, (OCRE, VERM), (PLUMA, PLUMA2), CREME, 1.55, .44, .013, True, 4.7, True, True, 5)
    garca(sobre(2.26, .66), .018); sapo(sobre(2.62, .20, True), .045)
    # the jaguar and its voice
    nopal(sobre(6.38, .62), .021); tagete(sobre(4.96, .46, True), 4, .014, VERM2)
    onca(sobre(5.86, 1.02, True), .0135)
    quetzal(T.em(5.30, 2.87, .60, .12, True), True, .018); X, Y = 4.93, 2.06
    for a, b, c, r, w_, s, cor, bo in (((.02, -.04), (-.10, .14), (-.06, .40), .15, .125, 1, CREME, TURQ), ((.10, .0), (.14, .20), (.22, .36), .115, .095, -1, OCRE2, VERM)): voluta(T, ab([(X + a[0], Y + a[1]), (X + b[0], Y + b[1]), (X + c[0], Y + c[1])]), w_, cor, 1.2, r, s, .030, .012, bo)
    for x, y, g in ((4.66, 2.66, .5), (5.28, 2.60, -.5)): G = T.em(x, y, .095, g); flor(G, 1, VERM2, OCRE2, CREME, .01, .14)
    # the river before everything
    nascente(T, 3.75, .60); agua(T); [peixe(T.em(x, y, k, g, v), c, d, .034, j) for x, y, k, g, v, c, d, j in ((.62, .27, .36, .05, 1, OCRE, VERM, 0), (1.62, .24, .30, -.05, 1, TURQ2, OCRE, 1), (2.48, .30, .34, .04, 1, VERM2, OCRE2, 0), (4.72, .26, .36, .0, 0, CREME, VERM, 1), (5.52, .31, .28, .06, 0, OCRE, TURQ, 0), (6.72, .25, .34, -.04, 0, VERM2, CREME, 0))]; tartaruga(T.em(3.30, .275, .40, .05, True), .030); tartaruga(T.em(6.10, .27, .36, -.05), .032); [concha(T.em(x, .17, .055, g), 1, .010, .13) for x, g in ((1.12, .5), (2.02, -.6), (3.86, .3), (5.05, -.4), (.16, .2))]; juncos(T.em(3.02, .36, .50), 4, 9, .014)
    moldura(T)
    F = T.folha(vario=.12, mao=.0006, corte=.0011); F.z *= .55; tempo(F, .30, .035, .10, '#cda66c', .42, .20); a = F.assa(raios=(.004, .012, .035))
    if P: P.mural('codice', 'codice', (0, 0, 1, 1), (W_, H_)); P.trim('codice', 'codice', (0, 1), H_, W_)
    return a


JH, JL = 1.35, 5.4
def jardim(P=None):
    """The lord's garden, for the other rooms: a frieze 1.35 m high on the pale lime, 5.4 m round and closed on itself — the tree in flower with the monkey
    under it, the buck that looks back, the maguey, the maize with its birds, the cacao, the heron at the ditch. Nobody in it; nothing is told: it is a place."""
    T = Tela(JL, JH, 2048, 512, '#ead9b4', 2, True, False, 22); T.pena = .28; T.mancha(caixa(-JL * 1.5, 0, JL * 2.5, JH), ('#e2c88f', '#f0e2c2', (0, .15), (0, 1.1))); x = np.linspace(-1.5 * JL, 2.5 * JL, 2200); c = lambda x: .215 + .020 * np.sin(2 * pi * x / JL * 2 + .8) + .010 * np.sin(2 * pi * x / JL * 5)
    q = lambda x: .50 + .060 * np.sin(2 * pi * x / JL * 3 + 2) + .025 * np.sin(2 * pi * x / JL * 7); T.forma(np.vstack([np.stack([x, q(x)], 1), [(2.5 * JL, .1), (-1.5 * JL, .1)]]), '#e0bd7c', .001, .002, .02, tom=0); T.linha(np.stack([x, q(x)], 1), .007, '#c08f4e')
    for i in range(17): X = (i + .5 + .25 * sin(i * 4.)) * JL / 17; T.linha([(X, q(X)), (X, q(X) + .04)], .006, '#a97c42'); T.mancha(bola(X, q(X) + .062, .024, .030), '#c3a964')
    em = lambda x, k=1., v=False, d=0., g=0.: T.em(x, float(c(x)) - .008 + d, k, g, v)
    arvore(T, 1.02, float(c(1.02)) + .045, .72, .016, 5); cacaueiro(T, 3.70, float(c(3.70)) - .02, .47, .020); milho(em(2.70, .62), .018); milho(em(2.94, .70, True), .017); milho(em(3.16, .60), .018); arvore(T, 4.86, float(c(4.86)) + .040, .62, .017, 9)
    T.forma(np.vstack([np.stack([x, c(x)], 1), [(2.5 * JL, 0), (-1.5 * JL, 0)]]), '#b9773a', .006, .010, .03, linha=(.009, TINTA), tom=0); T.linha(np.stack([x, c(x) - .016], 1), .010, OCRE2); g = np.random.default_rng(6)
    for i in range(60): X = g.uniform(0, JL); [T.linha(ab([(X + d * .008, c(X) - .004), (X + d * .014, c(X) + .024), (X + d * .030, c(X) + g.uniform(.03, .06))]), [.008, .006, .002], (PLUMA2, PLUMA)[i % 2]) for d in (-1, 0, 1)]
    macaco(T.em(1.44, .985, .46), .022); quetzal(T.em(.56, 1.045, .34, 0, True), False, .024); colibri(T.em(1.80, 1.02, .22, .1, True), .036); maguey(em(.20, .50), 3, 9, .022); coelho(em(.62, .27), .038); veado(em(2.12, .74), .017); tagete(em(1.60, .32), 5, .014); borboleta(T.em(2.02, .90, .18, .3), OCRE, VERM, TURQ, .044); arara(T.em(3.16, 1.10, .30, -.12), .026)
    nopal(em(4.24, .50), .025); tagete(em(3.98, .30, True), 4, .015, VERM2); garca(em(4.52, .56, True), .015); borboleta(T.em(4.36, 1.10, .18, -.4), CREME, AZUL, VERM2, .046); colibri(T.em(4.18, .92, .20, .15), .038, '#8f3f6a', OCRE); sapo(em(5.24, .15, True), .06); juncos(em(5.02, .40), 5, 4, .020); coelho(em(3.42, .25, True), .040); borboleta(T.em(5.30, 1.00, .17, .2), VERM2, CREME, TURQ, .048)
    n = 27; R = lambda a, b, c_, z, **k: T.forma(caixa(-JL * 1.5, a, JL * 2.5, b), c_, z, .003, .008, tom=0, **k); R(0, .022, VERM, .016, linha=(.005, TINTA)); R(.022, .034, CREME, .012); R(1.285, 1.35, VERM, .010, linha=(.006, TINTA)); R(1.272, 1.285, TURQ, .014, linha=(.005, TINTA))
    for i in range(n): X = (i + .5) * JL / n; joia(T, X, 1.319, .020, .014, ((CREME, TURQ, OCRE), (OCRE, CREME, TURQ))[i % 2], w=.004); L = T.em(X, .118, .050, (0, pi)[i % 2]); flor(L, 1, (CREME, OCRE)[i % 2], VERM, CREME, .010, .10)
    F = T.folha(vario=.12, mao=.0005, corte=.0010); F.z *= .55; tempo(F, .20, .015, .08, '#d9c08c', .42, .16); a = F.assa(raios=(.004, .012, .035))
    if P: P.trim('jardim', 'jardim', (0, 1), JH, JL); P.mural('jardim', 'jardim', (0, 0, 1, 1), (JL, JH))
    return a


if __name__ == '__main__':
    n = 'jardim' if 'jardim' in sys.argv else 'codice'; t = time.time(); a = (jardim if n == 'jardim' else codice)(); ver(a, os.path.join(DIR, n + '-olho.png')); print('%.1f s' % (time.time() - t))
