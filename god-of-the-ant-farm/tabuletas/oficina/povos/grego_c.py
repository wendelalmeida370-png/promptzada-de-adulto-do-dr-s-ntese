# grego_c: seven tablets of the Greeks — cronos prometeu nix atlas quimera ariadne golfinho — drawn with the kits of the other two hands:
# the bodies, heads and cloth of grego_a (M: heads, looking right), the snakes, wings, horses and beasts of grego_b (N: metres of the sheet).
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from carta import *
from grego_a import *
from grego_a import _cacho, _uni
import grego_a as ga
import grego_b as gb

G = '#4a2a10'                                                          # (the line of the needle on gold)
FAZ = {}


# ------------------------------ what they share ------------------------------
_de0, _braco0 = ga._de, ga.braco
ga._de = lambda *a: list(_de0(*a))                                     # (a list has a truth value, an array has none: the leg in a mirrored place)


def braco(M, S, E, W, z=.016, cor=None, k=1., nu=True, dobra_=None):
    """The arm of the first kit; bent sharp, its muscles would cross one another: then only the shoulder's cap and the forearm are cut."""
    S, E, W = N2(S), N2(E), N2(W); u, v = _uni(E - S), _uni(W - E)
    if not nu or u @ v > -.12: return _braco0(M, S, E, W, z, cor, k, nu, dobra_)
    a = _braco0(M, S, E, W, z, cor, k, False, dobra_); l = 1 if u[0] * v[1] - u[1] * v[0] >= 0 else -1; s = ga._lado
    M.r([s(S, E, .0, .02 * l * k), s(S, E, .30, .06 * l * k), s(S, E, .46, -.04 * l * k), s(S, E, .34, -.16 * l * k)], [.3, 1, 1, .3])
    M.r([s(E, W, .30, -.06 * l * k), s(E, W, .55, -.03 * l * k), s(E, W, .86, .0)], [.4, 1, .3])
    return a


ga.braco = braco


def arco(cx, cy, r, a, b, n=40, k=1.):
    t = np.linspace(a, b, n); return np.stack([cx + np.cos(t) * r, cy + np.sin(t) * r * k], 1)


def tom(cor, p, r):
    """Two colours become a light at p that dies at r."""
    return (*cor, tuple(p), r) if isinstance(cor, tuple) and len(cor) == 2 else cor


def estrela(T, x, y, r, cor='#f4ead0', n=4, alfa=1., g=0.):
    """A star of the vases: points and the small round of its heart."""
    a = np.arange(2 * n) * pi / n + pi / 2 + g; q = np.where(np.arange(2 * n) % 2, r * .30, r); T.mancha(np.stack([x + np.cos(a) * q, y + np.sin(a) * q], 1), cor, alfa)


def ceu(T, seed, n, area, cor='#f4ead0', fora=None):
    """Stars strewn over the night: many small, few great."""
    r = np.random.default_rng(seed); x0, y0, x1, y1 = area
    for i in range(n):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        if fora is not None and fora(x, y): continue
        q = r.uniform(.0022, .0048) * (2. if i % 9 == 0 else 1.); estrela(T, x, y, q, cor, 4 if i % 3 else 6, r.uniform(.6, 1.))


def halo(T, x, y, r, cor, forca=.10, n=9):
    """A glow with no edge."""
    k = 1 - (1 - forca) ** (n * .55); gb.suave(T, bola(x, y, r * .62, n=48), cor, k * .75, r * .24); gb.suave(T, bola(x, y, r * .28, n=48), cor, k * .6, r * .14)


def ondas(T, y, amp, passo, cor, z, espuma=None, x0=-.02, x1=.82, fase=0., linhas=2, w=.0022):
    """A row of the sea: crests that all lean the same way, and under each its lines."""
    n = int((x1 - x0) / passo) + 2; P = []
    for i in range(n):
        x = x0 + (i + fase) * passo
        P += [(x, y), (x + passo * .34, y + amp * .55), (x + passo * .62, y + amp), (x + passo * .80, y + amp * .92), (x + passo * .74, y + amp * .52),
            (x + passo * .84, y + amp * .12)]
    P = ab(P, 5); T.forma(np.vstack([P, [(x1 + .1, y - .30), (x0 - .1, y - .30)]]), tom(cor, (.4, y + amp), .5), z, .006, .014)
    if espuma:
        T.linha(P + [0, -.0022], w * 1.5, espuma, .5)
        for j in range(1, linhas + 1): T.linha(P * [1, .72] + [0, y * .28 - .011 * j], w * .55, espuma, .4, alfa=.75)


def fogo(N, P, larg, z, cores=(('#e8582a', '#a32a18'), ('#f5a13a', '#e0702a'), ('#fff0b8', '#f7c860')), risco='#5a1410', w=.0020):
    """A tongue of fire along a line: the red outside, the gold in it, the white at its heart, its tip curled."""
    P = ab(P, 10)
    for i, c in enumerate(cores):
        k = (1., .62, .28)[i]; m = int(len(P) * (1., .84, .62)[i])
        N.forma(mo.fita(P[:m], [larg * k * .55, larg * k, larg * k * .72, larg * k * .30, .0008]), tom(c, P[len(P) // 3], larg * 1.6), z + .0014 * i, .006, larg * .4,
            linha=(w, risco) if i == 0 else None, asp=.4)


# ------------------------------ CRONOS: the sickle over the whole sky, and the stone he takes for a son ------------------------------
def cronos():
    s = .165; T = fundo(21, '#3a2c4a', '#0b090e', (.46, .56), .62, True); M = Mao(T.em(0, 0, s), dict(RUBRA, cab_risco='#4a3226')); vin, vin2, o = '#7e2230', '#54141f', '#e9b757'
    for i, q in enumerate((.30, .36, .425, .50)): T.linha(arco(.42, .48, q, -.4, pi + .4, 60), .0016, '#8a78a8', 0, alfa=.55)
    ceu(T, 3, 120, (.01, .22, .79, .89)); halo(T, .64, .56, .20, '#c98a4a', .05)
    # the cloak like a storm behind him
    pano(M, [(1.45, 3.0), (.9, 2.5), (.45, 1.6), (.10, .4)], [(2.0, 3.05), (1.9, 2.2), (1.7, 1.2), (1.6, .2)], 6, [vin, vin2], .004, .1, o)
    pano(M, [(2.7, 3.0), (2.9, 2.2), (3.0, 1.2), (3.0, .2)], [(3.1, 2.95), (3.9, 2.0), (4.4, 1.2), (4.75, .3)], 6, [vin2, vin], .004, .1, o)
    # the trunk in its long pleats, the mantle across it, the belt
    pano(M, [(1.28, 2.92), (1.30, 2.3), (1.42, 1.5), (1.2, .2)], [(3.05, 2.88), (3.02, 2.2), (2.84, 1.5), (3.2, .2)], 11, ['#e2924c', '#c4682e'], .010, 0, None, '#5a2412')
    M.f(cv([(1.18, 2.95), (1.62, 3.10), (2.05, 2.98), (2.75, 2.15), (3.0, 1.50), (2.85, 1.05), (2.2, 1.35), (1.55, 2.0), (1.22, 2.45)], 7), vin, .014, .014, .05)
    P = [(2.02, 2.98), (2.62, 2.22), (2.98, 1.52)]
    for i in range(6): M.r([(1.30 + .12 * i, 2.98 + .02 * i - .006 * i * i), (1.62 + .16 * i, 2.35 - .03 * i), (2.35 + .10 * i, 1.38 - .02 * i)], [.4, 1.3, .6])
    M.r(P, [5, 5], o, .2); bordado(M, [(q[0] - .06, q[1] - .05) for q in P], 'zig', .07, '#1a0c0c', .9)
    M.f(mo.fita(ab([(1.36, 1.30), (2.1, 1.14), (2.92, 1.28)]), .20, (0, 0)), None, .018, .006, .014, 1, G, metal=True)
    bordado(M, [(1.40, 1.23), (2.1, 1.07), (2.88, 1.20)], 'chave', .13, '#5a3410', 1.1, .20)
    # the arm that lifts the sickle, and the sickle
    H0, H1 = N2([.62, 3.50]), N2([1.02, 4.62]); an = atan2(*(H1 - H0)[::-1]); haste(M, H0, H1, .15, '#7a4220', .020)
    [M.f(mo.fita([H0 + (H1 - H0) * t, H0 + (H1 - H0) * (t + .06)], .19, (0, 0)), None, .022, .005, .01, .8, G, metal=True) for t in (.0, .72, .88)]
    S = ab([(.94, 4.45), (1.22, 4.92), (1.85, 5.17), (2.65, 5.20), (3.42, 5.02), (4.05, 4.70), (4.55, 4.20)], 14); d = np.gradient(S, axis=0); d /= np.hypot(*d.T)[:, None]
    nn = np.stack([d[:, 1], -d[:, 0]], 1)
    t = np.linspace(0, 1, len(S))
    W = np.interp(t, [0, .06, .22, .5, .8, 1], [.12, .26, .42, .46, .30, .015]); dente = np.where(np.arange(len(S)) % 4 < 2, 0., .045) * np.interp(t, [0, .12, .9, 1], [0, 1, 1, 0])
    I = S + nn * (W + dente)[:, None]
    lam = np.vstack([S, I[::-1]]); M.f(lam, ('#d5d6c6', '#6a7068', (2.2, 5.1), 2.6), .024, .012, .035, 1.1, '#17110e', asp=.30)
    with M.dentro(lam):
        r = np.random.default_rng(2)
        for i in range(4, len(S) - 4, 3):
            j = i + int(r.integers(-2, 3)); a, b = S[i] + nn[i] * W[i] * .16, I[min(len(S) - 1, max(0, j))]; m = (a + b) / 2 + d[i] * r.uniform(-.06, .06)
            M.r([a, m, b], [.3, 1.0, .5], '#474c46')
        M.r(S + nn * (W * .20)[:, None], [.4, 1.6, 1.6, .4], '#f2f0de', 0, reta=True)
    # the head: old, vast, its hair and beard thrown by the wind of the ages
    br, br2 = '#efe3c8', '#cdbb98'
    for i, (y, l, a) in enumerate(((4.10, 1.05, .42), (4.00, 1.20, .16), (3.85, 1.20, -.10), (3.66, 1.10, -.34), (3.45, .95, -.62))):
        p = N2([1.86, y]); u = N2([-cos(a), sin(a)]); q = N2([-u[1], u[0]])
        _cacho(M, [p, p + u * l * .35 + q * .10, p + u * l * .7 - q * .08, p + u * l + q * .12], [.24, .24, .17, .03], (br, br2)[i % 2], .022 + .0006 * i, 0, '#4a3226')
    pega(M, (1.42, 2.72), H0 + (H1 - H0) * .42, an, -1, 1.18, 1.10, z=.026, k=1.12)
    H = rosto(M, 2.10, 3.10, 1.26, .02, z=.030, cabelo='longo', barba='longa', idade=1, brava=True, fita='ouro', cor_cab=br, cor_barba=br, pesc=(2.06, 2.86), grosso=.30, olha=.02,
        nariz=.6)
    for i, (x, dx, l) in enumerate(((.02, -.10, .95), (.12, -.04, 1.12), (.22, .03, 1.18), (.32, .10, 1.05), (.41, .16, .82))):
        _cacho(H, [(x, .06), (x + dx * .3 - .06, -.25), (x + dx * .7 + .07, -.55), (x + dx, .06 - l)], [.17, .19, .15, .02], (br, br2)[i % 2], .006 + .0008 * i, 0, '#4a3226')
    # the stone in its swaddling, held up like a child
    E, Wr = (4.10, 1.40), (3.90, 2.28); braco(M, (2.90, 2.55), E, Wr, .024, k=1.04); B = M.em(3.92, 3.16, 1.02, .16, z=.030)
    M.f(mo.fita(ab([(4.18, 3.0), (4.42, 2.72), (4.32, 2.35), (4.52, 1.98), (4.42, 1.62)], 8), [.13, .15, .14, .15, .13], (0, 0)), '#f4e6c6', .028, .006, .015, .9, '#6a4a30')
    [M.r([(4.36 + d, 1.72), (4.35 + d, 1.60)], .8, '#6a4a30') for d in (0, .06, .12)]
    ovo = cv([(0, .66), (.27, .56), (.41, .22), (.40, -.16), (.24, -.50), (0, -.60), (-.24, -.50), (-.40, -.16), (-.41, .22), (-.27, .56)], 8)
    B.f(ovo, ('#f6ead0', '#c3a677', (-.12, .15), .8), .0, .030, .11)
    with B.dentro(ovo):
        for i in range(6):
            y = -.50 + .185 * i
            B.f(mo.fita(ab([(-.5, y - .10), (0, y + .05), (.5, y + .22)]), .145, (0, 0)), ('#f4e6c6', '#dcc59a')[i % 2], .001 + .0006 * i, .005, .012, .8, '#6a4a30')
        for i in range(3):
            y = -.42 + .36 * i; B.f(mo.fita(ab([(-.5, y + .24), (0, y + .07), (.5, y - .08)]), .105, (0, 0)), vin, .006, .005, .010, .8, '#2a0c10')
            bordado(B, [(-.44, y + .205), (0, y + .045), (.44, y - .085)], 'zig', .05, '#f0d6a0', .7, .09)
    pd = cv([(-.24, .30), (-.05, .24), (.18, .30), (.27, .48), (.16, .62), (-.02, .68), (-.20, .60), (-.28, .44)], 6)
    B.f(pd, ('#a7a99e', '#5a5d58', (-.05, .55), .4), .010, .018, .05, 1.1, '#17110e')
    [B.r(q, [.4, 1, .3], '#2e302d') for q in ([(-.10, .62), (-.02, .50), (-.08, .36)], [(-.02, .50), (.12, .46), (.20, .52)], [(.05, .30), (.10, .38)])]
    mao(M, (3.89, 2.24), 1.70, 'dedos', .066, k=.98, vira=True)
    # the world at his belt: ridges, a town, cypresses the size of a nail
    for j, (P, c, c2) in enumerate((([(-.2, .75), (.5, 1.02), (1.1, .72), (1.9, .98), (2.6, .70), (3.4, 1.0), (4.1, .74), (5.1, .95)], '#6a3a22', '#2a1610'),
        ([(-.2, .35), (.7, .62), (1.5, .36), (2.4, .60), (3.3, .34), (4.2, .60), (5.1, .36)], '#2c1a14', '#120c0a'))):
        A = ab(P, 8); M.f(np.vstack([A, [(5.2, -1), (-.3, -1)]]), (c, c2, (2.4, .8), 2.2), .036 + .003 * j, .010, .03, 1.1, '#d58343')
        for i in range(6, len(A) - 4, 7): M.r([A[i] - [0, .05], A[i] - [.06, .20], A[i] - [.02, .42]], [.8, .8, .2], '#b06a38', .3)
    for x, y in ((.42, .56), (.55, .60), (.66, .61), (2.18, .57), (2.32, .60), (4.05, .57), (4.36, .56), (4.48, .52)):
        M.f(cv([(x - .035, y), (x - .03, y + .14), (x, y + .27), (x + .03, y + .14), (x + .035, y)], 4), '#3f4a26', .044, .004, .008, .6, '#d58343')
    for x, y, w in ((3.02, .36, .24), (2.74, .42, .16)):
        M.f([(x - w / 2, y), (x + w / 2, y), (x + w / 2, y + .13), (x, y + .22), (x - w / 2, y + .13)], BRANCO, .044, .003, .008, .6, '#5a2a18')
        [M.r([(x + a * w, y), (x + a * w, y + .12)], .6, '#5a2a18', reta=True) for a in (-.25, 0, .25)]
    return fecha(T)


FAZ['cronos'] = cronos


# ------------------------------ PROMETEU: down the mountain by night, the fire hidden in a stalk of fennel ------------------------------
def casa(M, x, y, k, luz, z):
    """A hut of the first men, and what burns at its door."""
    if luz: [M.m(bola(x - .05 * k, y + .20 * k, k * q, n=30), '#f0923a', .10 * luz) for q in (1.15, .95, .78, .6, .45)]
    M.f([(x - .42 * k, y), (x + .42 * k, y), (x + .38 * k, y + .42 * k), (x - .38 * k, y + .42 * k)], '#6a3a22' if luz else '#2a1a14', z, .004, .01, .8,
        '#d58343' if luz else '#6a4a34')
    M.f([(x - .56 * k, y + .38 * k), (x + .56 * k, y + .38 * k), (x, y + .92 * k)], '#4a2a18' if luz else '#1e130f', z + .001, .005, .012, .8, '#d58343' if luz else '#6a4a34')
    M.m([(x - .13 * k, y), (x + .13 * k, y), (x + .10 * k, y + .32 * k), (x - .10 * k, y + .32 * k)], '#ffd98a' if luz else '#0c0806')
    if luz:
        [M.f(mo.fita(ab([(x - .55 * k + d, y - .06 * k), (x - .55 * k + d * 1.6, y + h * .5 * k), (x - .55 * k + d * .2, y + h * k)], 6), [.13 * k * e, .15 * k * e, .01]), c, z + .003 + i * .001, .003, .006, .5 if i == 0 else 0,
            '#7a1c10') for i, (d, h, e, c) in enumerate(((0, .52 * luz ** .5, 1.4, '#e8582a'), (.0, .34, .8, '#ffc84a')))]


def prometeu():
    # (the giver stands nearer than his valley)
    s = .135; T = fundo(23, '#3b2416', '#0b0809', (.22, .66), .66, True); M = Mao(T.em(0, 0, s), RUBRA); o, vin, vin2 = '#e9b757', '#8c2630', '#561420'; B = N2([4.72, 5.12])
    FG = (-.040, -.108, .152)
    ceu(T, 5, 90, (.02, .30, .79, .89)); bx, by = B * FG[2] + N2(FG[:2]); halo(T, bx, by, .34, '#d9702a', .075, 11); halo(T, bx, by, .13, '#ffc860', .10, 7)
    for i in range(22):
        a = i * 2 * pi / 22 + .1; u = N2([cos(a), sin(a)])
        Mao(T.em(*FG), RUBRA).r([B + u * (.62 + .10 * (i % 2)), B + u * (.95 + .55 * (i % 2))], [.3, 1.6, .3], '#f0a848', 0, reta=True, alfa=.75)
    # Olympus behind, shut in its clouds; the valley, its hearths waking one by one
    M.f(np.vstack([ab([(-.4, 4.6), (.35, 5.6), (.8, 5.2), (1.3, 4.3), (2.4, 3.6), (3.4, 2.6), (6.2, 2.1)], 7), [(6.2, -1), (-.4, -1)]]), ('#2f1f1c', '#140e0d', (.4, 5.2), 2.6),
        .001, .008, .04, 1., '#7a4a30')
    nuvem(M, [(-.05, 5.25, .36, 1.5, 1), (.55, 5.05, .30, 1.5, -1), (.05, 4.62, .32, 1.5, -1)], '#9a7a5e', .003, '#2a1c18', '#17110e')
    M.f(np.vstack([ab([(-.6, 1.9), (3.6, 1.95), (4.6, 1.75), (5.4, 1.85), (6.3, 1.7)], 7), [(6.3, -1), (-.6, -1)]]), ('#33211a', '#120c0a', (4.8, 1.2), 1.8), .004, .006, .03, 1.,
        '#a9683a')
    for x, y, k, l in ((5.62, 1.62, .40, .0), (5.10, 1.60, .42, .25), (4.60, 1.62, .42, .5), (5.42, 1.08, .56, 1.)): casa(M, x, y, k, l, .006)
    # the mountain he comes down
    M = Mao(T.em(*FG), RUBRA)
    R = [(-.4, 2.85), (.55, 2.60), (.75, 2.20), (1.50, 2.12), (2.15, 2.05), (2.35, 1.62), (2.95, 1.50), (3.15, 1.08), (3.60, .98), (4.35, .92), (4.55, .55), (5.0, .40),
        (5.15, -.05)]
    M.f(np.vstack([R, [(5.15, -1), (-.4, -1)]]), ('#8a4a28', '#24130d', (3.2, 1.6), 3.0), .010, .012, .05, 1.3, '#f0a25a')
    for q in ([(.55, 2.60), (.45, 2.0), (.62, 1.3), (.35, .5)], [(.75, 2.20), (1.05, 1.75), (.98, 1.2), (1.3, .4)], [(2.15, 2.05), (2.05, 1.55), (2.25, 1.0), (2.05, .2)], [(2.95, 1.50), (2.80, 1.1), (3.0, .6)],
        [(3.60, .98), (3.45, .55), (3.65, .1)], [(1.50, 2.12), (1.62, 1.7), (1.5, 1.3)], [(4.35, .92), (4.2, .5), (4.3, .1)]):
        M.r(q, [.8, 1.3, .3], '#d58343')
    for x, y in ((.15, 2.72), (1.15, 2.14), (2.62, 1.55)): [M.r([(x + d, y), (x + d * 2, y + .16), (x + d * 3.2, y + .24)], [1.8, 1.2, .4], '#8a7a3a', .2) for d in (-.05, .0, .06)]
    # the cloak the wind keeps for itself
    pano(M, [(2.30, 5.02), (1.65, 5.30), (1.05, 4.95), (.40, 5.35)], [(2.20, 4.15), (1.65, 4.05), (1.10, 3.55), (.25, 3.55)], 7, [vin, vin2], .012, .24, o, '#d98a6a')
    # the legs, the tunic to the knee
    H1, H2 = (2.38, 3.20), (2.74, 3.20); A1, A2 = (1.02, 2.74), (3.82, 1.30); perna(M, H1, (2.02, 2.36), A1, -.62, .014, som=True, calca='#4a2414')
    K2, _ = dobra(H2, A2, 1.26, 1.26, 1)
    perna(M, H2, K2, A2, -.10, .018, calca='#4a2414')
    pano(M, [(2.02, 3.45), (1.85, 2.95), (1.80, 2.50)], [(3.02, 3.42), (3.52, 3.05), (3.72, 2.50)], 9, ['#efdcb4', '#cda873'], .022, .16, vin, '#a8452c')
    pano(M, [(2.05, 4.95), (2.02, 4.3), (2.08, 3.40)], [(3.10, 4.82), (3.16, 4.2), (3.04, 3.38)], 8, ['#efdcb4', '#d4b27c'], .024, 0)
    M.f(mo.fita(ab([(2.03, 3.46), (2.55, 3.36), (3.08, 3.42)]), .17, (0, 0)), vin, .028, .005, .012)
    bordado(M, [(2.05, 3.42), (2.55, 3.32), (3.05, 3.38)], 'zig', .08, o, .9)
    # the hand that shields it, the stalk, the hand that carries it
    P0, P1 = N2([3.42, 3.05]), N2([4.62, 4.92]); an = atan2(*(P1 - P0)[::-1]); E, W = dobra((2.35, 4.62), (3.86, 5.22), 1.2, 1.05, -1); braco(M, (2.35, 4.62), E, W, .020)
    F = M.em(P0[0], P0[1], 1, an, z=.030); L_ = hypot(*(P1 - P0))
    F.f(mo.fita(N2([(0, 0), (L_ * .5, 0), (L_, 0)]), [.17, .19, .24]), ('#a9b06a', '#5d6a34', (L_ * .8, .1), 1.6), .0, .010, .03, 1., '#17110e')
    for t in (.12, .36, .62, .86):
        F.f(mo.fita([(L_ * t, 0), (L_ * t + .06, 0)], .25, (0, 0)), '#c8c486', .002, .004, .008, .8, '#17110e')
        [F.r([(L_ * t + .1, y), (L_ * t + .38, y)], .7, '#33401c', reta=True) for y in (-.045, .02)]
    for i, (a, l) in enumerate(((1.0, .60), (2.2, .52), (.6, .42))):
        q = N2([L_ * (.36 + .25 * (i % 2)), .08])
        F.f(mo.fita(ab([q, q + N2([cos(a), sin(a)]) * l * .5 + [.06, 0], q + N2([cos(a - .4), sin(a - .4)]) * l], 6), [.05, .06, .01]), '#7d8a44', -.002, .003, .006, .7, '#17110e')
    F.f(bola(L_, 0, .06, .125), '#3a1208', .003, .001, .01, 1., '#17110e')
    [F.f(bola(L_ + .02 + .05 * i, y, .055), c, .005, .008, .015, .6, '#7a1c10', asp=.3) for i, (y, c) in enumerate(((-.05, '#ff9a3a'), (.05, '#ffc84a'), (.0, '#fff0b8')))]
    mao(M, W, .20, 'aberta', .024, k=1.05, cor='#f0a060')
    V = M.em(P1[0] + .02, P1[1] + .04, 1.95, .12, z=.038)
    for i, (d, l, w) in enumerate(((-.10, .42, .18), (.12, .52, .20), (.02, .72, .26))):
        V.f(mo.fita(ab([(d * .4, 0), (d * 1.3, l * .4), (d * .4 + .05, l * .75), (d * .9 - .05, l)], 8), [w * .7, w, w * .5, .008]), ('#f0702a', '#d8482a', '#ff9d3a')[i],
            .001 * i, .006, .02, .9, '#7a1c10', asp=.35)
    V.f(mo.fita(ab([(.02, .02), (.07, .20), (.03, .46)], 8), [.13, .14, .006]), '#ffe9a0', .005, .004, .01, 0, asp=.3)
    r = np.random.default_rng(4); [M.m(bola(B[0] + r.normal(.15, .40), B[1] + r.uniform(.2, 1.15), r.uniform(.012, .034), n=8), ('#ffd98a', '#f0923a')[i % 2]) for i in range(26)]
    pega(M, (2.98, 4.52), P0 + (P1 - P0) * .30, an, -1, 1.18, 1.05, z=.036)
    # the face lit from below
    H = rosto(M, 2.78, 5.12, 1.12, -.10, z=.040, cabelo='longo', barba='curta', fita='ouro', pesc=(2.60, 4.84), cor_cab='#241511', olha=.02)
    H.m(cv([(.36, .01), (.44, .22), (.47, .42), (.42, .20), (.30, -.01), (.20, .02)], 5), '#ffd08a', .55)
    return fecha(T)


FAZ['prometeu'] = prometeu


# ------------------------------ NIX: she passes, and behind her there is no more day ------------------------------
def corcel(N, tom, juba, risco, patas=None, freio='#e9b757', olho_='#f4c65a'):
    """A whole horse in the leap (the measures of the winged one's body), its four legs, its mane like smoke. N: a place whose unit is the sheet's metre."""
    w = .0022 / N.k; far = tuple(mix(c, '#000000', .35) for c in tom); J = (juba, far)
    gb.crina(N, [(.165, .285), (.155, .262), (.158, .236)], [.26, .30, .24], [2.7, 3.0, 3.35], 9, J, .008, w, risco, .030, 1.0, 3)
    gb.pata(N, [(.545, .440), (.680, .505), (.735, .420), (.722, .385)], 1.05, .007, far, w, risco, '#c98a3c')
    gb.pata(N, [(.24, .20), (.225, .055), (.110, .000), (.090, -.035)], 1.25, .007, far, w, risco, '#c98a3c')
    C = gb.limpa(une(cv(gb.CAVALO, 7), gb.pata(N, [(.505, .395), (.655, .410), (.672, .305), (.655, .272)], 1.25, .010, tom, w, risco, '#e9b757', corpo_=1),
        gb.pata(N, [(.27, .21), (.315, .045), (.215, -.045), (.205, -.082)], 1.40, .010, tom, w, risco, '#e9b757', corpo_=1)))
    gb.verniz(N, C, .012, .020, .085, tom, w * 1.1, risco, (.62, .62))
    gb.incs(N, [[(.490, .350), (.520, .395), (.522, .450), (.500, .490)], [(.540, .378), (.560, .420), (.556, .462)], [(.420, .505), (.448, .478), (.490, .478)], [(.330, .238), (.300, .285), (.250, .312), (.215, .300)],
        [(.408, .298), (.430, .332)], [(.440, .318), (.460, .350)],
                [(.200, .330), (.230, .290), (.215, .240), (.235, .195)], [(.560, .598), (.545, .560), (.548, .520)], [(.606, .650), (.592, .676), (.600, .706), (.622, .708), (.634, .684), (.628, .656)],
                [(.690, .612), (.676, .620), (.668, .616)], [(.614, .742), (.630, .738), (.642, .724)]], w * 1.1, risco)
    N.forma(cv([(.611, .727), (.624, .739), (.639, .730), (.626, .718)], 5), olho_, .030, .004, .006, linha=(w, '#120c0a')); N.mancha(bola(.627, .7285, .0055, n=12), '#120c0a')
    N.mancha(cv([(.694, .636), (.702, .642), (.706, .630), (.697, .626)], 4), '#a33a30')
    gb.verniz(N, cv([(.566, .764), (.563, .800), (.577, .826), (.592, .800), (.594, .770)], 5), .028, .006, .012, tom, w, risco)
    gb.crina(N, [(.578, .780), (.530, .742), (.480, .672), (.444, .590), (.415, .512)], [.085, .115, .130, .125, .095], [2.6, 2.7, 2.75, 2.85, 3.05], 14, J, .022, w, risco, .027,
        1.1, 5)
    for P in ([(.598, .772), (.628, .700), (.622, .652)], [(.622, .690), (.660, .660), (.700, .612)], [(.676, .690), (.668, .640), (.664, .604)],
        [(.420, .560), (.450, .47), (.535, .385)]):
        N.linha(ab(P, 7), w * 2.2, freio, .3)


def nix():
    s = .125; T = fundo(27, '#f2a65c', '#c8602c', (.70, .30), .55); M = Mao(T.em(0, 0, s), dict(NEGRA, risco='#8f9ad8', cab_risco='#8f9ad8')); N = T.em(0, 0)
    noite, risca = ('#2a2f5e', '#0b0c18'), '#8f9ad8'
    # the last of the day, going down behind the hills
    halo(T, .690, .185, .20, '#ffe0a0', .08); T.forma(bola(.690, .185, .085, n=60), ('#fff0c0', '#f0b050', (.67, .21), .12), .002, .008, .03, linha=(.0024, '#a3401c'))
    for i in range(17):
        a = pi * i / 16; u = N2([cos(a), sin(a)]); T.linha([N2([.69, .185]) + u * .100, N2([.69, .185]) + u * (.128 if i % 2 else .150)], [.001, .005, .001], '#a3401c', .3)
    T.forma(np.vstack([ab([(.20, .10), (.34, .150), (.46, .115), (.58, .165), (.70, .120), (.84, .170)], 8), [(.84, -.1), (.2, -.1)]]), ('#a3401c', '#6a2414', (.6, .15), .4),
        .003, .008, .03, linha=(.0022, '#ffcf86'))
    # the veil: the whole night, and its hem
    borda = ab([(6.8, 6.05), (6.2, 5.75), (5.65, 5.98), (5.0, 5.62), (4.45, 5.92), (3.85, 5.62), (3.42, 5.86), (3.20, 5.30), (3.05, 4.4), (3.0, 3.4), (2.75, 2.5), (3.05, 1.7),
        (2.85, .95), (3.25, .35), (3.05, -.2)], 9)
    V = np.vstack([borda, [(-1, -.5), (-1, 8), (6.8, 8)]]); M.f(V, (*noite, (2.6, 4.6), 4.2), .005, .012, .05, 1.3, '#e8ecff')
    with M.dentro(V):
        for i in range(11):
            t = i / 10; M.r([borda[int((len(borda) - 1) * (.02 + .40 * t))], (3.0 - 2.6 * t + 2.2 * (1 - t), 6.9 - 1.1 * t), (-.6, 6.8 - 1.7 * t)], [1.8, 1.3, .4], '#4a5296', .6)
        for i in range(6): t = i / 5; M.r([borda[int((len(borda) - 1) * (.60 + .38 * t))], (1.6, 2.6 - 2.3 * t), (-.4, 2.9 - 2.4 * t)], [1.8, 1.2, .4], '#4a5296', .6)
    d = np.gradient(borda, axis=0); d /= np.hypot(*d.T)[:, None]; n_ = np.stack([d[:, 1], -d[:, 0]], 1) * -1
    M.r((borda - n_ * .13)[2:-2], [3.2, 3.2], '#e9b757', .3, reta=True); q = borda - n_ * .27; [M.ponto(*q[i], 2.0, '#e8ecff') for i in range(4, len(q) - 3, 3)]
    ceu(T, 8, 130, (.01, .02, .79, .89), '#f6f0dc', lambda x, y: x / s > np.interp(y / s, borda[::-1][np.argsort(borda[::-1][:, 1]), 1],
        borda[::-1][np.argsort(borda[::-1][:, 1]), 0]) - .5 if y / s < 5.4 else (y / s < np.interp(x / s, borda[::-1][:, 0][-60:], borda[::-1][:, 1][-60:]) + .45 if x / s > 3.2 else False))
    # the horses, black against the last light
    corcel(T.em(.315, .262, .58), ('#3c3a55', '#0d0c14'), ('#5a5f9a', '#20223f'), risca); corcel(T.em(.285, .105, .66), ('#3a3134', '#0a0809'), ('#8f2f3a', '#3a0f18'), '#e8904c')
    # the car: its pole, its rail, its wheel
    haste(M, (2.2, 1.75), (4.35, 2.45), .10, None, .034, True)
    M.f(cv([(.55, 1.75), (.62, 2.55), (.98, 2.92), (1.5, 2.72), (2.35, 2.78), (2.68, 3.02), (2.62, 2.2), (2.38, 1.70)], 6), ('#4a2a5a', '#1c1026', (1.4, 2.6), 1.6), .036, .014,
        .05, 1.2, '#e9b757')
    bordado(M, [(.72, 1.92), (1.5, 1.86), (2.36, 1.92)], 'chave', .24, '#e9b757', 1.2, .34)
    [estrela(T, x * s, y * s, .011, '#f6f0dc', 6) for x, y in ((.95, 2.48), (1.45, 2.42), (1.95, 2.44), (2.38, 2.56))]
    R = M.em(1.42, 1.22, .98, .2, z=.040); R.f(mo.via(bola(0, 0, .95, n=70), True), None, .0, .008, .02, 1., G, metal=True)
    R.f(bola(0, 0, .78, n=60), ('#23264a', '#0c0d1a', (0, .2), .9), .004, .001, .02, .8, G)
    for i in range(6):
        a = i * pi / 3
        R.f(mo.fita([(cos(a) * .10, sin(a) * .10), (cos(a) * .45, sin(a) * .45), (cos(a) * .82, sin(a) * .82)], [.13, .075, .13]), None, .006, .005, .01, .8, G, metal=True)
    R.f(bola(0, 0, .19, n=30), None, .010, .010, .03, 1., G, metal=True); [R.ponto(cos(a) * .865, sin(a) * .865, 1.8, G) for a in np.arange(18) * pi / 9]
    # the goddess: white of face and arm, her dress of stars
    pano(M, [(1.05, 4.32), (1.02, 3.7), (1.12, 3.1), (.95, 2.6)], [(2.32, 4.28), (2.36, 3.7), (2.18, 3.1), (2.42, 2.7)], 9, ['#4a2a5a', '#2e1a3c'], .028, 0, None, '#e9b757')
    M.f(mo.fita(ab([(1.08, 3.25), (1.65, 3.14), (2.22, 3.22)]), .15, (0, 0)), None, .032, .005, .01, .9, G, metal=True)
    P = dict(M.e, pele='#f6ead2', risco='#3a1a2a'); W = Mao(M.L, P); br = '#f6ead2'; braco(W, (1.18, 4.05), (1.95, 3.48), (2.98, 3.72), .038, br, .82)
    mao(W, (2.98, 3.72), .12, 'punho', .042, br, .85)
    for q in ([(3.25, 3.78), (4.2, 3.95), (.285 / s + .700 * .66 / s, .105 / s + .612 * .66 / s)],
        [(3.25, 3.70), (4.2, 3.80), (.285 / s + .665 * .66 / s, .105 / s + .604 * .66 / s)]):
        M.r(q, [2.2, 2.2], '#e9b757', .3)
    E, Wr = dobra((2.16, 4.08), (3.06, 5.52), 1.0, .92, -1); braco(W, (2.16, 4.08), E, Wr, .036, br, .82); mao(W, Wr, 1.35, 'punho', .044, br, .85, True)
    [M.f(mo.fita(N2(q), .11, (0, 0)), None, .046, .004, .01, .8, G, metal=True) for q in (((2.66, 3.62), (2.76, 3.65)), ((3.00, 5.18), (3.02, 5.28)))]
    M.f(cv([(.95, 4.45), (1.05, 5.55), (1.45, 6.10), (2.05, 6.18), (2.38, 5.92), (2.20, 5.72), (1.75, 5.35), (1.62, 4.85), (1.72, 4.42), (1.36, 3.95), (.98, 3.35), (.40, 2.95), (-.30, 2.75), (-.30, 3.55), (.30, 3.95)], 7),
        ('#3a4080', '#14162c', (1.4, 5.4), 1.8), .034, .014, .05, 1.2, '#e8ecff')
    rosto(W, 1.90, 4.62, 1.22, -.02, z=.040, cabelo='coque', fita='ouro', brinco='ouro', pele=br, cor_cab='#1a1220', pesc=(1.72, 4.30), grosso=.20, olha=.01)
    A = ab([(-.30, 3.35), (.42, 3.62), (.98, 4.35), (1.16, 5.40), (1.55, 5.98), (2.10, 6.08), (2.34, 5.90)], 9); f = mo.fita(A, [.75, .66, .60, .62, .50, .30, .10], (0, 1))
    M.f(f, ('#3a4080', '#14162c', (1.5, 5.8), 1.3), .052, .012, .04, 1.2, '#e8ecff')
    [estrela(T, A[i][0] * s, A[i][1] * s, .0075 if i % 2 else .0055, '#f6f0dc', 6) for i in range(4, len(A) - 5, 6)]
    L = M.em(2.10, 6.02, .42, -.30, z=.056); a = np.linspace(pi * 1.12, pi * 1.88 + .0, 24)
    L.f(np.vstack([np.stack([np.cos(a) * 1., np.sin(a) * 1. + .9], 1), np.stack([np.cos(a[::-1]) * .92, np.sin(a[::-1]) * .62 + .92], 1)]), None, .0, .010, .02, 1., G, metal=True)
    return fecha(T)


FAZ['nix'] = nix


# ------------------------------ ATLAS: the whole sky on a bent neck ------------------------------
def esfera(M, x, y, r, z):
    """The heaven as a ball of glaze: its bands, its zodiac of invented beasts joined star to star in gold."""
    E = M.em(x, y, r, -.32, z=z); B = bola(0, 0, 1., n=110); E.f(B, ('#34406e', '#0b0d18', (-.32, .42), 1.45), .0, .11 * .4, .20, 1.6, '#17110e', asp=.16)
    with E.dentro(B):
        for a, b, c, w in ((1., .16, 0, 1.6), (1., .30, .52, 1.), (1., .30, -.52, 1.)): E.r(arco(0, c, a, pi, 2 * pi, 40, b), [w, w], '#8fa0d8', .3, reta=True, alfa=.8)
        fx = np.vstack([arco(0, .10, 1.02, pi, 2 * pi, 40, .34), arco(0, -.10, 1.02, 2 * pi, pi, 40, .34)]); E.f(fx, None, .003, .004, .010, .9, G, metal=True)
        for i in range(16):
            a = pi + (i + .5) * pi / 16; q = N2([cos(a) * 1.02, sin(a) * 1.02 * .34])
            E.m(bola(*q, .035, .045, n=10), G) if i % 2 else E.r([q + [-.03, -.05], q + [.03, .05]], 1.2, G, reta=True)
        # constellations: a bull, a ship, a bird, a scorpion of nobody's sky
        for P, L in (([(-.62, .52), (-.44, .62), (-.26, .56), (-.12, .66), (.02, .58), (-.22, .40), (-.40, .38)], ((0, 1), (1, 2), (2, 3), (3, 4), (2, 5), (5, 6), (6, 1))),
            ([(.22, .74), (.38, .62), (.56, .60), (.50, .42), (.68, .34), (.30, .44)], ((0, 1), (1, 2), (2, 3), (3, 4), (3, 5), (5, 1))),
                     ([(-.70, .08), (-.54, .20), (-.36, .14), (-.20, .22), (-.08, .10)], ((0, 1), (1, 2), (2, 3), (3, 4))), ([(.14, .22), (.30, .12), (.46, .16), (.62, .06), (.74, .14)], ((0, 1), (1, 2), (2, 3), (3, 4))),
                     ([(-.48, -.50), (-.30, -.58), (-.12, -.50), (.06, -.62), (.24, -.52), (.36, -.68)], ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (1, 3)))):
            for i, j in L: E.r([P[i], P[j]], [1., 1.], '#e9b757', .2, reta=True, alfa=.9)
            for i, p in enumerate(P):
                q = .050 if i % 3 == 0 else .034; a = np.arange(8) * pi / 4
                E.m(np.stack([p[0] + np.cos(a) * np.where(np.arange(8) % 2, q * .35, q), p[1] + np.sin(a) * np.where(np.arange(8) % 2, q * .35, q)], 1), '#fff3cf')
        r = np.random.default_rng(6); [E.ponto(r.uniform(-.9, .9), r.uniform(-.9, .9), r.uniform(.7, 1.5), '#cfd6f4') for _ in range(110)]
    E.m(cv([(-.72, .36), (-.52, .66), (-.20, .84), (-.30, .72), (-.56, .50)], 6), '#dfe6ff', .16)
    return E


def atlas():
    s = .118; T = fundo(29, '#eb9a52', '#b2521f', (.42, .60), .60); M = Mao(T.em(0, 0, s), NEGRA); m = lambda x, y: N2([x / s, y / s]); vin, vin2 = '#7e2230', '#4f1420'
    for i in range(28):
        a = i * 2 * pi / 28; u = N2([cos(a), sin(a)])
        T.linha([N2([.41, .635]) + u * .262, N2([.41, .635]) + u * (.300 if i % 2 else .345)], [.001, .0042, .001], '#8a3a16', .3, alfa=.7)
    # the rim of the world: the sea far below, and the pillar of rock he kneels on
    ondas(T, .165, .016, .062, ('#8a3a1c', '#5a2010'), .002, '#ffd9a0', linhas=2); ondas(T, .110, .020, .078, ('#4a1c14', '#2a0f0c'), .004, '#ffd9a0', fase=.4, linhas=2)
    gb.barco(T, .690, .205, .085, .003)
    M.f(cv([m(-.03, .075), m(.10, .098), m(.30, .088), m(.52, .100), m(.70, .082), m(.76, .03), m(.70, -.06), m(-.05, -.06)], 6), ('#3a221a', '#120c0a', m(.35, .09), 3.2), .008,
        .012, .04, 1.2)
    [M.r([m(x, y), m(x + .02, y - .035), m(x - .01, y - .08)], [1, 1.2, .3]) for x, y in ((.12, .09), (.24, .083), (.36, .088), (.48, .092), (.60, .085))]
    # the back leg on its knee, the cloth, the front leg that would rise
    perna(M, m(.285, .215), m(.215, .112), m(.052, .128), -1.35, .012, k=1.12); esfera(M, *m(.41, .635), .232 / s, .010)
    pano(M, [m(.205, .285), m(.165, .22), m(.13, .13)], [m(.395, .275), m(.44, .20), m(.40, .125)], 9, [vin, vin2], .020, .20, '#e9b757', '#e8a07a')
    perna(M, m(.345, .225), m(.545, .265), m(.560, .112), 0, .024, k=1.15)
    pano(M, [m(.275, .285), m(.30, .25), m(.335, .15)], [m(.40, .285), m(.49, .31), m(.555, .235)], 6, [vin, vin2], .032, .16, '#e9b757', '#e8a07a')
    # the back, bowed; the far arm; the trunk
    braco(M, m(.380, .425), m(.630, .424), m(.660, .535), .016, k=1.15); mao(M, m(.660, .535), 1.85, 'dedos', .042, k=1.12)
    TR = cv([m(.205, .290), m(.185, .355), m(.205, .425), m(.270, .468), m(.360, .462), m(.420, .425), m(.425, .370), m(.405, .310), m(.385, .268), m(.29, .258)], 8)
    M.f(TR, ('#fff4d8', '#d9bd8e', m(.27, .41), 1.8), .026, .024, .08, 1.2)
    for i in range(9):                                               # (the tunic, drawn tight over the bowed back)
        t = i / 8; M.r([m(.225 + .180 * t, .425 - .015 * t), m(.205 + .190 * t, .355), m(.222 + .160 * t, .292 - .012 * t)], [.4, 1.3, .5], '#7a4a2c')
    M.f(mo.fita(ab([m(.330, .392), m(.392, .398), m(.440, .385), m(.490, .372)]), [.74, .60, .50, .46]), M.e['pele'], .030, .014, .05)
    M.r([m(.392, .425), m(.425, .412), m(.452, .395)], [.4, 1.2, .4])
    M.f(cv([m(.205, .440), m(.262, .474), m(.320, .455), m(.392, .345), m(.405, .270), m(.36, .262), m(.285, .335), m(.215, .395)], 7), vin, .034, .012, .04, 1.1)
    [M.r([m(.222 + .022 * i, .447 + .004 * i), m(.275 + .022 * i, .375 + .010 * i), m(.352 + .012 * i, .275)], [.4, 1.2, .5]) for i in range(5)]
    M.r([m(.318, .455), m(.390, .345), m(.403, .272)], [3.4, 3.4], '#e9b757', .3)
    M.f(mo.fita(ab([m(.205, .292), m(.30, .268), m(.398, .278)]), .20, (0, 0)), None, .040, .006, .012, .9, G, metal=True)
    braco(M, m(.262, .420), m(.130, .418), m(.140, .535), .044, k=1.18); mao(M, m(.140, .535), 1.05, 'dedos', .050, k=1.12, vira=True)
    H = rosto(M, *m(.476, .316), 1.42, -.22, z=.054, cabelo='curto', barba='curta', fita=BRANCO, cor_barba=vin, idade=1, brava=True)
    [H.f(cv([(x, y), (x + .035, y - .06), (x, y - .10), (x - .035, y - .06)], 5), '#f1e4c8', .012, .006, .01, .6) for x, y in ((.60, .74), (.66, .56))]
    return fecha(T)


FAZ['atlas'] = atlas


# ------------------------------ QUIMERA: lion before, goat amidst, serpent behind ------------------------------
def cabra(N, P, k, g, z, cor=(BRANCO, '#cbb48c'), risco='#3a1a12'):
    """A goat's neck and head that rise out of the beast's back: the bar in her eye, the ringed horns, the beard."""
    w = .0024; P = ab(P, 10); n = len(P); f = mo.fita(P, [k * 1.15, k * .86, k * .66, k * .56], (0, 1))
    gb.crina(N, P[int(n * .15):int(n * .92)] + gb.normais_(P)[int(n * .15):int(n * .92)] * k * .30, k * .55, [2.4, 2.9], 9, ('#c9a878', '#7a5636'), z - .002, w * .9, risco,
        k * .15, .7, 4)
    N.forma(f, (*cor, tuple(P[n // 2] + [.02, .03]), k * 1.4), z, .014, k * .3, linha=(w, risco))
    [gb.inc(N, gb.ao_lado(P, k * o)[int(n * .2):int(n * .8)], w * .9, risco) for o in (-.10, .12)]
    H = N.em(P[-1][0], P[-1][1], k, g); W = w / k
    for i, (o, c) in enumerate(((.10, '#8a6a42'), (.0, '#b8935c'))):
        q = ab([(.02 + o, .16), (-.06 + o, .48), (-.30 + o, .78), (-.66 + o, .88), (-.92 + o, .70)], 9)
        H.forma(mo.fita(q, [.20, .185, .14, .09, .02], (1, 0)), (mix(c, '#fff0c8', .35), c, tuple(q[8]), .5), z + .004 + .004 * i, .03, .06, linha=(W, risco))
        d = gb.normais_(q); [H.linha([q[j] - d[j] * .085 * (1 - j / len(q)), q[j] + d[j] * .085 * (1 - j / len(q))], W * 1.1, risco, .6) for j in range(3, len(q) - 5, 3)]
    H.forma(cv([(-.08, .02), (-.30, .10), (-.48, .02), (-.44, -.10), (-.24, -.12), (-.06, -.10)], 6), cor[1], z + .008, .02, .04, linha=(W, risco))
    H.forma(cv([(.48, -.30), (.62, -.40), (.58, -.72), (.46, -.92), (.40, -.66), (.36, -.40)], 6), ('#e8d2a4', '#a9804e', (.5, -.4), .5), z + .006, .02, .04, linha=(W, risco))
    gb.incs(H, [[(.52, -.42), (.52, -.60), (.47, -.80)], [(.44, -.42), (.46, -.60), (.45, -.76)]], W, risco)
    H.forma(cv([(.30, -.16), (.56, -.20), (.82, -.26), (.80, -.36), (.62, -.40), (.36, -.34)], 6), cor[1], z + .009, .03, .06, linha=(W, risco))
    H.mancha(cv([(.56, -.14), (.90, -.16), (.84, -.27), (.58, -.23)], 5), '#8c2a2a')
    H.forma(cv([(-.12, .10), (.06, .22), (.26, .20), (.52, .10), (.80, .03), (.96, -.02), (1.0, -.12), (.92, -.185), (.62, -.155), (.44, -.20), (.28, -.32), (.06, -.34), (-.12, -.20)], 7), (*cor, (.3, .08), .9), z + .012, .045, .10,
        linha=(W, risco))
    H.forma(cv([(.20, .045), (.31, .120), (.42, .070), (.32, .015)], 5), '#f2b83a', z + .020, .012, .02, linha=(W * 1.3, risco))
    H.mancha([(.255, .050), (.375, .050), (.375, .085), (.255, .085)], '#140e0b')
    gb.incs(H, [[(.14, .10), (.28, .185), (.44, .115)], [(.88, -.04), (.93, -.06), (.92, -.10)], [(.98, -.135), (.82, -.125), (.62, -.135)], [(.50, .02), (.66, .0), (.80, -.03)],
        [(.40, -.18), (.36, -.06), (.24, -.04)]], W * 1.2, risco)


def quimera():
    import grego_d as gd                                              # (the finisher's lion: his head, his paw)
    T = fundo(33, '#f0a14f', '#bf5a22', (.62, .46), .55); N = T.em(0, 0); ne, R = (gb.NEGRO, gb.NEGRO2), gb.RISCO; M = Mao(T.em(0, 0, .125), NEGRA, 1.05); LC = '#e8904c'
    halo(T, .70, .42, .24, '#ffe08a', .07); r = np.random.default_rng(3)
    # the burnt hills, the thicket that was
    T.forma(np.vstack([ab([(-.02, .30), (.12, .345), (.26, .30), (.42, .36), (.58, .31), (.72, .35), (.82, .32)], 8), [(.82, -.1), (-.02, -.1)]]),
        ('#c4622a', '#8a3616', (.6, .3), .5), .002, .008, .03, linha=(.0020, '#7a2c12'))
    for x, h in ((.745, .17),):
        P = ab([(x, .20), (x + .010, .22 + h * .5), (x - .006, .22 + h)], 8); T.forma(mo.fita(P, [.016, .010, .003]), '#5a2414', .003, .004, .01)
        for i in range(5):
            p = P[int(len(P) * (.35 + .13 * i))]; a = pi / 2 + (1 if i % 2 else -1) * r.uniform(.5, .9); l = r.uniform(.04, .085)
            T.forma(mo.fita(ab([p, p + N2([cos(a), sin(a)]) * l * .5, p + N2([cos(a) * .7, sin(a) * 1.1]) * l], 5), [.007, .005, .001]), '#5a2414', .003, .003, .006)
    T.forma(np.vstack([ab([(-.02, .105), (.20, .118), (.45, .100), (.70, .115), (.82, .105)], 8), [(.82, -.1), (-.02, -.1)]]), ('#5a2414', '#24110c', (.4, .1), .5), .006, .008,
        .03, linha=(.0024, '#ffb45a'))
    # the tail that is a serpent
    gb.cobra(N, [(.165, .330), (.085, .350), (.040, .410), (.060, .478), (.098, .522), (.066, .572), (.066, .618), (.100, .640)], [.066, .060, .054, .050, .046, .042, .038, .036], k=.118, vira=False, abre=.55,
        tom=('#6a7a3a', '#28331a'), z=.010, passo=.012, crista=['#c8503a', '#e8b25c'])
    # the far legs
    for P in ([(.200, .290), (.255, .190), (.215, .125), (.250, .098)], [(.450, .300), (.500, .205), (.520, .130), (.550, .104)]):
        gb.verniz(N, mo.fita(ab(P[:3], 8), [.088, .060, .042]), .012, .010, .03, ne)
        gd.pata_leao(M, [(P[1][0] * 8, P[1][1] * 8), (P[2][0] * 8, P[2][1] * 8), (P[2][0] * 8 + .22, .84)], [.44, .36, .34], .014, -.05, ne[0], LC)
    # the body: the haunch, the hollow flank, the chest
    C = cv([(.118, .330), (.138, .392), (.200, .420), (.290, .408), (.375, .420), (.460, .455), (.545, .430), (.565, .350), (.530, .275), (.460, .235), (.380, .245), (.300, .270),
        (.235, .238), (.160, .235), (.118, .280)], 9)
    gb.verniz(N, C, .016, .026, .10, ne, .0028, R, (.55, .75))
    with N.dentro(C):
        N.mancha(cv([(.22, .235), (.30, .272), (.38, .248), (.46, .238), (.53, .28), (.55, .24), (.40, .18), (.25, .19)], 6), '#f0dcb0', .9)
        [gb.inc(N, [(.245 + .024 * i, .262 - .006 * abs(i - 4)), (.250 + .024 * i, .243)], .0018, '#5a2414') for i in range(12)]
    gb.incs(N, [[(.440, .320), (.420, .350), (.424, .392)], [(.408, .305), (.390, .335), (.392, .375)], [(.376, .298), (.360, .325), (.362, .358)], [(.345, .300), (.332, .322), (.334, .348)],
        [(.270, .400), (.300, .360), (.296, .310), (.268, .280)], [(.190, .395), (.225, .375), (.250, .335)], [(.505, .420), (.480, .370), (.490, .315)]], .0026)
    # the near hind leg, drawn under it; the foreleg that strikes
    Q = cv([(.128, .330), (.165, .372), (.232, .372), (.268, .318), (.258, .255), (.215, .205), (.165, .185), (.135, .160), (.142, .125), (.180, .112), (.150, .098), (.100, .104),
        (.085, .150), (.095, .205), (.115, .262)], 8)
    gb.verniz(N, Q, .026, .018, .06, ne, .0026, R, (.45, .85))
    gb.incs(N, [[(.155, .335), (.205, .345), (.236, .310), (.228, .262)], [(.110, .190), (.125, .215), (.160, .225)], [(.110, .125), (.118, .155), (.128, .180)]], .0026)
    gd.pata_leao(M, [(1.08, 1.6), (1.08, 1.0), (1.32, .86)], [.46, .40, .38], .030, -.02, ne[0], LC)
    # the goat
    cabra(N, [(.318, .385), (.296, .490), (.306, .600), (.346, .688)], .172, .16, .022)
    # the lion: the mane in flames of wine and black, lit from before by its own fire
    cc = N2([3.72, 3.45]); g = np.random.default_rng(7)
    for w in (1, 0):
        for i, a in enumerate(np.linspace(-2.75, 2.05, 19) + .13 * w):
            u = N2([cos(a), sin(a)]); q = N2([-u[1], u[0]]); l = (1.62, 2.12)[w] * g.uniform(.92, 1.06) * (.62 if .6 < a < 2.2 else 1)
            _cacho(M, [cc + u * .35, cc + u * l * .55 + q * .14, cc + u * l * .85 - q * .04, cc + u * l + q * .12], [.46, .50, .32, .02],
                ('#a33a30', '#2a1c17', '#d0702c')[(i + w) % 3], .036 + .004 * (1 - w) + .0002 * i, 0, '#ffb45a')
    gd.pata_leao(M, [(4.05, 2.7), (4.55, 2.1), (5.0, 1.72), (5.32, 1.92)], [.95, .62, .44, .38], .044, .45, ne[0], LC)
    gd.cabeca_leao(M.em(3.50, 3.12, 1.62, .06, z=.050), *ne, LC, 1.35)
    # the fire: one long tongue that rolls over on itself, narrow at the throat, and what jumps off it
    halo(T, .72, .50, .15, '#ffd76a', .10)
    for P, l in (([(5.55, 3.55), (5.9, 3.95), (6.2, 4.5), (6.15, 5.1)], .050), ([(5.4, 3.2), (5.85, 2.95), (6.2, 2.5), (6.2, 2.0)], .046),
        ([(5.8, 4.4), (5.45, 5.0), (5.5, 5.55), (5.8, 5.9)], .040)):
        fogo(N, [(x * .125, y * .125) for x, y in P], l, .054)
    fogo(N, [(x * .125, y * .125) for x, y in ((4.72, 3.16), (5.25, 3.16), (5.75, 3.40), (6.02, 3.95), (5.85, 4.55), (5.35, 4.72), (5.02, 4.38), (5.18, 4.05), (5.42, 4.12))],
        .092, .058)
    for i in range(30): x, y = r.uniform(.60, .79), r.uniform(.12, .84); T.mancha(bola(x, y, r.uniform(.0014, .0036), n=8), ('#fff0b8', '#d8482a')[i % 2])
    for x in (.745, .785): fogo(N, [(x, .095), (x + .012, .125), (x - .006, .155), (x + .008, .19)], .030, .034)
    return fecha(T)


FAZ['quimera'] = quimera


# ------------------------------ ARIADNE: a house with no way out, and the thread ------------------------------
def labirinto(T, cx, cy, r0, r1, n, z, a0=-pi / 2):
    """A round labyrinth seen from the sky: n corridors and one way through them, there and back again. → the way, from the door to its heart.
    A wall runs from the rim to the heart at the angle a0; each corridor goes the whole turn from one side of it to the other, and there the next wall opens."""
    dr = (r0 - r1) / n; col = ('#4b403c', '#120d0c', (cx - r0 * .4, cy + r0 * .5), r0 * 1.5); w = dr * .36
    T.forma(bola(cx, cy, r0 + w * .5, n=150), ('#d9773a', '#9a431c', (cx - .08, cy + .12), r0 * 1.4), z, .008, .02, linha=(.0030, '#1c100c'), asp=.7)
    lado = -1; via = [N2([cx + cos(a0 + lado * dr * .5 / r0) * (r0 + dr * 1.1), cy + sin(a0 + lado * dr * .5 / r0) * (r0 + dr * 1.1)])]; muros = []
    for i in range(n + 1):                                            # (the wall outside corridor i opens on the side the way comes from)
        r = r0 - i * dr; g = dr * .98 / r; a, b = (a0, a0 + 2 * pi - g) if lado < 0 else (a0 + g, a0 + 2 * pi); muros.append(arco(cx, cy, r, a, b, int(30 + 200 * r / r0)))
        if i < n:
            q = r - dr / 2; h = dr * .5 / q; e, f = (a0 + 2 * pi - h, a0 + h) if lado < 0 else (a0 + h, a0 + 2 * pi - h); via += list(arco(cx, cy, q, e, f, int(20 + 120 * q / r0)))
            lado = -lado
    muros.append(N2([(cx + cos(a0) * r0, cy + sin(a0) * r0), (cx + cos(a0) * r1, cy + sin(a0) * r1)])); f = gb.limpa(une(*[mo.fita(p, w, (1, 1)) for p in muros]))
    T.forma(f, col, z + .010, .012, w * .5, linha=(.0017, '#f2b678'), asp=.20)
    return N2(via + [N2([cx, cy])])


def ariadne():
    s = .128; T = nova('#efdfbe', 35, asp=.62); T.mancha(caixa(-1, -1, 2, 2), ('#fbf0d6', '#dcc08c', (.40, .55), .66)); r = np.random.default_rng(5)
    [T.linha([(-.02, y), (.4, y + r.uniform(-.01, .01)), (.82, y)], [.001, .004, .001], '#d2b27c', alfa=.25) for y in r.uniform(0, .9, 30)]
    li = '#2a1510'; M = Mao(T.em(0, 0, s), dict(RUBRA, pele='#f7e6c8', risco=li, cabelo='#2a1712', cab_risco='#b9763a', pano='#7e2230', pano2='#5a1620', musc='#c99a6a'))
    vin, vin2, o = '#8c2a36', '#5a1620', '#e9b757'
    cx, cy = .515, .520; via = labirinto(T, cx, cy, .300, .076, 4, .004)
    # the beast at its heart, asleep yet; the one who goes in, no bigger than a finger
    C = T.em(cx, cy, .052)
    C.forma(cv([(-.30, .30), (.30, .30), (.36, .0), (.22, -.45), (0, -.62), (-.22, -.45), (-.36, .0)], 6), '#1d1512', .016, .010, .02, linha=(.03, '#f2b678'))
    [C.forma(mo.fita(ab([(d * .26, .26), (d * .62, .34), (d * .74, .66), (d * .56, .86)], 7), [.20, .17, .12, .02]), '#f1e4c8', .017, .006, .012,
        linha=(.025, '#1d1512')) for d in (-1, 1)]
    [C.mancha(bola(d * .16, .02, .055), '#e9b757') for d in (-1, 1)]
    # the thread: gold, from her hand down through the door and round, and round
    mao_ = N2([3.02, 3.02]) * s; ks = [q for q in range(8, len(via) - 8) if via[q][1] > via[q - 1][1] and via[q][1] >= via[q + 1][1]]
    j = min(ks, key=lambda q: abs(via[q][1] - cy - .216))
    fio = np.vstack([ab([mao_ + [.018, -.012], (.415, .300), (.445, .205), (.482, .170), tuple(via[0])], 10), via[1:j]])
    T.ouro(mo.fita(fio, .0125), .024, .004, .005, (.0012, G)); T.linha(fio, .0030, '#ffe9a0', .9)
    t = via[j]; d = _uni(via[j] - via[j - 3]); H = T.em(t[0], t[1] - .002, .044, atan2(d[1], d[0]) - (0 if d[0] > 0 else pi), d[0] < 0)
    K = Mao(H, dict(NEGRA, risco='#f2b678', pele='#1d1512'), .5)
    K.f(cv([(-.30, .10), (-.16, .62), (.10, .72), (.26, .40), (.30, .05)], 5), vin, .026, .006, .01)
    [K.f(mo.fita(N2(p), [.20, .15, .10]), '#1d1512', .025, .005, .008) for p in ([(-.1, .1), (-.30, -.25), (-.68, -.34)], [(.15, .1), (.42, -.18), (.40, -.60)])]
    K.f(mo.fita(N2([(.05, .55), (.45, .40), (.85, .58)]), [.16, .13, .10]), '#1d1512', .028, .005, .008); K.f(bola(.12, .98, .22), '#1d1512', .028, .008, .012)
    K.r([(.85, .20), (.95, 1.2)], 4, '#7a4220', reta=True)
    # her: the long dress of the island, bordered; the mantle; the other hand that lets the thread go
    pano(M, [(1.02, 3.55), (.70, 2.75), (.74, 1.3), (.52, .42)], [(2.02, 3.55), (2.12, 2.75), (2.40, 1.5), (2.48, .42)], 11, [vin, vin2], .018, .12, o, '#f0b48a')
    for x in (.95, 1.75):
        M.f(cv([(x - .12, .40), (x + .30, .42), (x + .66, .28), (x + .62, .20), (x - .10, .20)], 5), M.e['pele'], .016, .006, .012)
        M.r([(x - .10, .22), (x + .60, .22)], 2.6, '#7a4220', reta=True)
    for x in (.95, 1.75):
        [M.r([(x + p, .41 - .05 * i), (x + p + .10, .30), (x + p + .04, .21)], 2.0, vin) for i, p in enumerate((.08, .24))]
        [M.r([(x + .50 + .05 * i, .275 - .012 * i), (x + .60, .245 - .02 * i)], .6, '#7a4220') for i in range(3)]
    TI = cv([(1.38, 3.50), (1.66, 3.50), (1.72, 2.4), (1.80, 1.3), (1.90, .52), (1.18, .52), (1.24, 1.3), (1.32, 2.4)], 5); M.f(TI, '#e8b04a', .030, .005, .012, .9)
    for i in range(6):
        y = 3.20 - .47 * i; k = .13 + .025 * i; x = 1.52 + .002 * i; M.f([(x, y + k), (x + k * .8, y), (x, y - k), (x - k * .8, y)], vin, .033, .004, .008, .7)
        M.f(bola(x, y, k * .28, n=16), '#fbf0d6', .035, .003, .005, .5)
    [M.r([(1.52 - .10 - .045 * i, 2.965 - .47 * i), (1.52 + .11 + .045 * i, 2.965 - .47 * i)], 1.2, vin, reta=True) for i in range(5)]
    pano(M, [(1.00, 5.02), (.98, 4.4), (1.10, 3.55)], [(2.02, 4.96), (2.14, 4.35), (1.98, 3.55)], 8, ['#e8b04a', '#c98a34'], .024, 0, None, '#7e2230')
    PE = cv([(.98, 5.04), (1.5, 4.90), (2.04, 4.98), (2.20, 4.30), (2.10, 3.98), (1.52, 3.86), (.96, 3.98), (.90, 4.4)], 6)
    M.f(PE, '#e8b04a', .026, .010, .04); cruzes(M, PE, (.9, 3.9, 2.25, 5.0), .20, '#7e2230', .034)
    bordado(M, [(.95, 4.02), (1.52, 3.90), (2.10, 4.02)], 'chave', .13, '#7e2230', 1., .19)
    M.f(mo.fita(ab([(1.06, 3.58), (1.52, 3.50), (2.0, 3.58)]), .16, (0, 0)), None, .030, .005, .01, .9, G, metal=True)
    E, W = dobra((1.92, 4.62), (2.84, 3.14), .98, .90, 1); braco(M, (1.92, 4.62), E, W, .034, k=.78); mao(M, W, -.10, 'leve', .036, k=.82)
    B = M.em(3.08, 3.27, .27, .3, z=.042); B.f(bola(0, 0, 1., n=40), None, .0, .022, .05, 1., G, metal=True)
    with B.dentro(bola(0, 0, 1., n=40)):
        [B.r(mo.poe(ab([(-1, y - .1), (0, y + .18), (1, y - .1)], 8), 0, 0, a), [1., 1.], G, .6, reta=True) for a,
            ys in ((.5, np.arange(-1, 1.1, .24)), (-.9, np.arange(-.9, .2, .24))) for y in ys]
    E, W = dobra((1.20, 4.60), (2.62, 4.62), .98, .92, -1); braco(M, (1.20, 4.60), E, W, .044, k=.80); mao(M, W, .15, 'punho', .048, k=.80); G0 = (W + N2([.30, .04])) * s
    T.ouro(mo.fita(ab([mao_ + [.010, .050], mao_ * .5 + G0 * .5 + [.012, 0], G0, G0 + [.012, .045]], 8), .0110), .050, .003, .004, (.0012, G))
    
    H = rosto(M, 1.64, 5.22, 1.14, -.24, z=.052, cabelo='longo', fita=vin, brinco='ouro', pesc=(1.55, 4.94), grosso=.17, olha=.01, cor_cab='#3a2018')
    H.m(bola(.32, .36, .065), '#e08a6a', .35)
    # the floor of the palace and its horns
    T.forma(caixa(-.02, -.05, .82, .024), ('#2a1510', '#120d0c', (.3, .02), .6), .030, .004, .01)
    M.f([(-.2, .20), (6.8, .20), (6.8, .245), (-.2, .245)], vin, .031, .003, .006, .8)
    bordado(M, [(-.1, .05), (3, .05), (6.8, .05)], 'onda', .12, '#f2b678', 1.1, .24)
    return fecha(T, alma='#b98a5a')


FAZ['ariadne'] = ariadne


# ------------------------------ GOLFINHO: the song they granted him, and who heard it ------------------------------
def delfim(N, P, larg, z, tom=('#4f5a72', '#12141c'), ventre='#f6ead0', risco='#f0c890', olho_='#f4c65a', w=.0024, asas=True):
    """A dolphin along the line of its back, from tail to brow: the beak, the back fin, the pale belly parted from the dark by a wave. It looks right."""
    P = ab(P, 14); n = len(P); d = np.gradient(P, axis=0); d /= np.hypot(*d.T)[:, None]; nn = np.stack([-d[:, 1], d[:, 0]], 1); t = np.linspace(0, 1, n)
    lw = np.interp(t, [0, .10, .34, .62, .84, 1.], [.16, .26, .72, 1.0, .92, .50]) * larg
    up, dn = P + nn * (lw * .46)[:, None], P - nn * (lw * .54)[:, None]; e, g = P[-1], atan2(d[-1][1], d[-1][0]); H = N.em(e[0], e[1], larg, g)
    q = N.em(P[0][0], P[0][1], larg, atan2(d[0][1], d[0][0]))
    for s_ in (1, -1):
        gb.verniz(q, cv([(.10, s_ * .06), (-.22, s_ * .26), (-.44, s_ * .62), (-.62, s_ * .74), (-.52, s_ * .34), (-.30, s_ * .04), (-.02, -s_ * .06)], 7), z - .001, .05, .10,
            tom, w / larg, risco)
    i = int(n * .52); D = N.em(up[i][0], up[i][1], larg, atan2(d[i][1], d[i][0]))
    asas and gb.verniz(D, cv([(.26, -.12), (.10, .22), (-.16, .52), (-.40, .56), (-.26, .30), (-.24, -.08)], 7), z - .001, .05, .10, tom, w / larg, risco)
    no = lambda q: mo.poe(q, e[0], e[1], g, larg)
    bico = [tuple(x) for x in no(cv([(.0, .24), (.14, .20), (.24, .07), (.42, .045), (.54, .01), (.585, -.055), (.53, -.12), (.38, -.14), (.20, -.20), (.0, -.27)], 6))]
    c = gb.limpa(np.vstack([up, bico, dn[::-1]])); gb.verniz(N, c, z, .024, larg * .42, tom, w, risco, (.5, .8))
    with N.dentro(c):
        b = P - nn * (lw * (.16 + .05 * np.sin(t * 26)))[:, None]
        N.forma(np.vstack([b[int(n * .10):], no([(.10, -.16), (.8, -.10), (.8, -.5)]), (P - nn * larg)[::-1][:int(n * .90)]]), (ventre, '#d6b888', tuple(P[n // 2]), larg * 3),
            z + .001, .010, .03, linha=(w * .9, risco))
        gb.suave(N, mo.fita(P[8:-6] + nn[8:-6] * (lw[8:-6] * .26)[:, None], larg * .12), '#ffffff', .30, larg * .06)
    gb.incs(H, [[(.56, -.060), (.38, -.095), (.18, -.115), (.02, -.085), (-.05, .0)], [(.24, .07), (.20, -.01), (.10, .02)]], w / larg * 1.1, risco)
    H.forma(bola(.05, .055, .066, n=22), olho_, z + .010, .02, .03, linha=(w / larg, risco)); H.mancha(bola(.05, .055, .046, n=18), '#120c0a')
    H.mancha(bola(.066, .072, .015, n=10), '#ffffff')
    i = int(n * .74); F = N.em(dn[i][0] + nn[i][0] * larg * .22, dn[i][1] + nn[i][1] * larg * .22, larg, atan2(d[i][1], d[i][0]))
    gb.verniz(F, cv([(.12, .06), (.02, -.28), (-.26, -.58), (-.42, -.62), (-.32, -.30), (-.14, .04)], 7), z + .008, .05, .10, tom, w / larg, risco)
    gb.inc(F, [(.02, -.02), (-.10, -.26), (-.30, -.52)], w / larg, risco)
    return up, d


def golfinho():
    T = nova('#f0c987', 37, asp=.70); T.mancha(caixa(-1, -1, 2, 2), ('#ffe9b8', '#e09a4e', (.36, .62), .62)); r = np.random.default_rng(5)
    [T.linha([(-.02, y), (.4, y + r.uniform(-.01, .01)), (.82, y)], [.001, .005, .001], '#e8ac62', alfa=.22) for y in r.uniform(.3, .9, 26)]
    s = .112; N = T.em(.80, 0, 1, 0, True); M = Mao(T.em(.80, 0, s, 0, True), dict(NEGRA, risco='#f0b878', cab_risco='#f0b878')); vin, vin2, o = '#8c2a36', '#561620', '#e9b757'
    mar = ('#6a2234', '#2c0e18'); li = '#2a1510'
    # the ship of the thieves, going away
    S = Mao(T.em(.655, .395, .150), dict(NEGRA, risco='#f0b878'), .8)
    S.f(cv([(-.70, .30), (-.92, .62), (-.80, .66), (-.55, .22), (.0, .10), (.52, .16), (.80, .46), (.88, .42), (.66, -.06), (.2, -.16), (-.40, -.10)], 7),
        ('#4a3228', '#17100d', (0, .1), 1.), .004, .010, .03)
    S.r([(-.62, .16), (0, .02), (.62, .10)], 2, vin); haste(S, (-.02, .05), (.04, 1.62), .035, '#3a2018', .003)
    VL = cv([(-.62, 1.42), (.70, 1.50), (.62, 1.0), (.78, .52), (.0, .40), (-.66, .46), (-.48, .95)], 7); S.f(VL, ('#fff4d8', '#dcbc8a', (-.1, 1.), 1.), .005, .016, .05, 1., li)
    with S.dentro(VL): [S.m([(x, .3), (x + .13, .3), (x + .16, 1.6), (x + .02, 1.6)], vin, .9) for x in (-.52, -.14, .24, .60)]
    S.r([(-.72, 1.44), (0, 1.50), (.78, 1.52)], 3, '#3a2018'); [S.r([(.04, 1.62), q], .8, '#3a2018', reta=True) for q in ((-.86, .60), (.82, .44))]
    [S.f(bola(x, .26, .055), '#17120f', .003, .004, .008, .6) for x in (-.35, .32, .46)]
    ondas(T, .385, .012, .052, ('#8a3444', '#5a1e2c'), .006, '#f6dcae', fase=.2, linhas=1); ondas(T, .325, .016, .068, ('#7a2a3a', '#3e1420'), .008, '#f6dcae', fase=.6, linhas=2)
    # the dolphin in its leap
    up, d = delfim(N, [(.120, .175), (.165, .300), (.260, .400), (.400, .435), (.530, .385), (.615, .290)], .165, .016)
    # the singer: his long robe over the back of the beast, the mantle the wind takes
    m = lambda x, y: N2([x, y]) / s; b = m(.355, .500)
    pano(M, [m(.300, .735), m(.220, .760), m(.130, .705), m(.060, .745)], [m(.300, .640), m(.230, .615), m(.155, .550), m(.075, .560)], 6, [vin, vin2], .014, .20, o, '#e8a07a')
    perna(M, m(.345, .530), m(.480, .432), m(.446, .296), -.62, .032, calca='#8c2a36')
    pano(M, [m(.285, .565), m(.268, .500), m(.322, .440), m(.404, .398)], [m(.415, .585), m(.472, .548), m(.518, .482)], 11, ['#fdf0d2', '#e2c594'], .036, .14, vin, '#a8452c')
    pano(M, [m(.292, .735), m(.285, .65), m(.292, .565)], [m(.405, .728), m(.418, .65), m(.410, .575)], 8, ['#fdf0d2', '#e2c594'], .037, 0)
    M.f(mo.fita(ab([m(.288, .582), m(.35, .572), m(.412, .588)]), .16, (0, 0)), None, .040, .005, .01, .9, G, metal=True)
    M.f(cv([m(.285, .730), m(.330, .752), m(.362, .735), m(.420, .620), m(.455, .540), m(.420, .515), m(.350, .575), m(.300, .650)], 7), vin, .040, .012, .04)
    [M.r([m(.300 + .014 * i, .738), m(.338 + .014 * i, .655), m(.400 + .012 * i, .535)], [.4, 1.2, .5]) for i in range(4)]
    M.r([m(.360, .735), m(.418, .620), m(.452, .542)], [3, 3], o, .3)
    # the kithara, and the two hands that make the sea listen
    Lr = M.em(*m(.500, .572), 1.24, -.16, z=.044); braco(M, m(.390, .705), m(.455, .640), m(.532, .690), .042, k=.86); mao(M, m(.532, .690), .10, 'leve', .043, k=.86); lira(Lr)
    E, W = dobra(m(.302, .700), m(.468, .622), 1.0, .95, -1)
    braco(M, m(.302, .700), E, W, .052, k=.90); mao(M, W, .16, 'dedilha', .056, k=.92)
    H = rosto(M, *m(.372, .752), 1.14, .16, z=.052, cabelo='longo', barba='', fita='ouro', boca=1.1, pesc=m(.345, .728), grosso=.24, olha=.0, nariz=-.4)
    [H.f(mo.poe(cv([(0, 0), (.09, .045), (.20, 0), (.09, -.045)], 5), x, y, a), '#5d6a34', .012 + .0003 * i, .004, .008, .7) for i,
        (x, y, a) in enumerate(((.30, .82, 1.4), (.18, .85, 1.7), (.05, .84, 1.95), (-.08, .82, 2.2), (-.20, .78, 2.4), (-.32, .72, 2.6)))]
    # the sea dark as wine, its foam, a little one that follows
    ondas(T, .185, .030, .100, mar, .030, '#fdf0d2', fase=.3, w=.0026); delfim(N, [(.545, .030), (.585, .095), (.640, .125), (.700, .115), (.740, .075)], .062, .034, w=.0018)
    for (x, y), q in zip([(.120, .195), (.150, .215), (.095, .225), (.075, .195), (.170, .190), (.135, .245), (.060, .235), (.180, .225), (.11, .27), (.045, .205), (.690, .205),
        (.665, .192), (.715, .222), (.700, .250), (.735, .200), (.728, .262)], [.016, .012, .010, .013, .010, .007, .006, .006, .005, .007, .012, .009, .008, .006, .010, .005]):
        N.forma(bola(x, y, q, n=18), ('#fff8e6', '#d9b98a', (x - q * .3, y + q * .4), q * 1.6), .036, q * .5, q * .9, linha=(.0014, '#6a2234'))
    ondas(T, .095, .034, .116, ('#4a1626', '#1c0a12'), .038, '#fdf0d2', fase=.75, w=.0028); ondas(T, .030, .030, .100, ('#320f1c', '#12060c'), .042, '#e8c08a', fase=.2, w=.0024)
    return fecha(T, alma='#b9763a')


FAZ['golfinho'] = golfinho


if __name__ == '__main__': banca('grego', FAZ)
