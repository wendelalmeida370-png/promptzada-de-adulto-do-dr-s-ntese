# asteca_c: the new tablets of the Aztecs — the hunter of the Milky Way, the lady of the moon, the obsidian butterfly, the wind, the young maize, the
# ball player, the quetzal, the axolotl and the smoking mirror. Each a scene of its own, in the codex's manner.
#   bash py.sh oficina/povos/asteca_c.py KEY [KEY …] [--meio | --folha]      → arte/cartas/asteca
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(AQUI)); sys.path.insert(1, AQUI)
from asteca_liso import *
from asteca_a import *
import asteca_rostos as ro

l_ = (LN, TINTA)


def quieta(T, f, cor, z=.003, red=.006, omb=.03, w=.0022, linha_=None):
    """A thing of a plane behind: its colour, its low roundness, a thin line of its own darker tone."""
    T.forma(f, cor, z, red, omb, linha=(w, linha_ or esc(cor, .35)), tom=0)


def sopro(T, P, w, cor, r, lado=1, z=.006, volta=1.4, borda=None, ln=LN, tinta=TINTA):
    """A scroll of air or smoke along P."""
    voluta(T.em(0, 0), ab(P, 12), w, cor, volta, r, lado, z, ln if tinta == TINTA else ln * .7, borda)


# ------------------------------ the axolotl ------------------------------
def _nenufar(T, x, y, r, z=.006, botao=0):
    """A water lily's leaf seen from under the water, its stalk going down."""
    f = bola(x, y, r, r * .30, .0, 44); T.forma(f, '#2f7f5a', z, .006, .03, linha=l_)
    with T.dentro(f):
        for a in np.linspace(pi, 2 * pi, 9): T.linha([(x, y + r * .05), (x + cos(a) * r, y + sin(a) * r * .32)], .0030, '#7fc08a', alfa=.8)
        T.mancha(bola(x, y + r * .16, r * .9, r * .16), '#8fd09a', .35)


def _guelra(H, b, a, comp, curva_, z, n, c0='#c8305a', c1='#f0788c'):
    """A gill: a stalk that bends, fringed on both sides like a plume of coral."""
    t = np.linspace(0, 1, 26); an = a + curva_ * t; P = np.array(b) + np.stack([np.cumsum(np.cos(an)), np.sin(an).cumsum()], 1) * comp / 26
    for i in range(3, 26, 2):
        u = i / 25
        for s in (-1, 1):
            c = comp * (.34 - .22 * u) * (.55 + .45 * min(1, u * 4)); d = an[i] + s * (1.15 - .45 * u)
            Q = ab([P[i], P[i] + c * .55 * vet(cos(d), sin(d)), P[i] + c * vet(cos(d - s * .30), sin(d - s * .30))], 5)
            H.forma(mo.fita(Q, [comp * .058, comp * .070, comp * .030]), c1 if (i // 2) % 2 else '#e85a78', z, .004, .010, linha=(n * .6, TINTA))
    H.forma(mo.fita(P, [comp * .15, comp * .12, comp * .06]), c0, z + .004, .007, .014, linha=(n * .9, TINTA)); H.linha(P[2:-3], [n * .5, n * 1.2, n * .4], '#f6b0b4')


def axolote():
    """The one that would not be sacrificed: it smiles from the floor of the canal, and over it the water keeps the shadow of the dog who is its other self."""
    T = nova('#2f8f96', 61); T.pena = .30; T.mancha(caixa(-1, -1, 2, 2), ('#0f4557', '#5fc0b4', (.4, .10), (.4, .86)))
    for x, w, d in ((.10, .05, .16), (.26, .03, .12), (.45, .07, .10), (.62, .035, .05), (.76, .05, .02)):
        T.mancha([(x, .92), (x + w, .92), (x + w + d + .10, -.05), (x + d - .06, -.05)], '#b9ecd6', .16)
    # the dog of the twilight, a shadow in the mirror of the water
    S = '#1a5f70'; K = T.em(.405, .650, .37, 0, True); e = '#0f4354'
    f = [(-.46, -.62), (-.45, -.20), (-.38, .10), (-.30, .24), (-.36, .52), (-.30, .66), (-.16, .46), (-.10, .33), (-.04, .52), (.04, .67), (.12, .44), (.11, .27), (.19, .20), (.27, .09),
            (.50, .055), (.64, .055), (.70, -.01),
         (.66, -.085), (.42, -.115), (.24, -.110), (.40, -.185), (.55, -.215), (.54, -.275), (.36, -.315), (.16, -.335), (.10, -.45), (.12, -.62)]
    K.forma(cv(f, 6), S, .002, .005, .04, linha=(.008, e), tom=0); K.mancha(cv([(-.31, .50), (-.29, .30), (-.18, .42)], 4), '#2f8794', .8)
    K.mancha(cv([(.03, .53), (-.02, .33), (.08, .34)], 4), '#2f8794', .8)
    K.forma(cv([(.07, .11), (.13, .165), (.21, .145), (.25, .095), (.15, .085)], 6), '#f4cf62', .008, .002, .01, linha=(.010, e), tom=0)
    K.mancha(bola(.165, .12, .024), '#12303c'); K.mancha(bola(.655, .015, .035, .028), e)
    K.linha(ab([(.23, -.11), (.17, -.075), (.13, -.02)]), .010, e); [K.mancha([(p, -.112), (p + .05, -.112), (p + .022, -.175)], '#bfe6da', .8) for p in (.34, .46, .57)]
    for p, _ in ao_longo(ab([(-.44, -.23), (-.18, -.37), (.12, -.43)]), 6):
         K.forma(bola(p[0], p[1], .040), '#2f8794', .004, .003, .01, linha=(.008, e), tom=0); K.mancha(bola(p[0], p[1], .016), e)
    for y, a in ((.900, .010), (.560, .006), (.640, .007), (.725, .008), (.805, .009)):
        x = np.linspace(-.05, .85, 60); T.linha(np.stack([x, y + a * np.sin(x * 34 + y * 40)], 1), .0035, '#a6e4d2', alfa=.42)
    # the leaves of the lilies over it, two flowers let down
    for x, y, r in ((.215, .888, .100), (.610, .895, .080)): _nenufar(T, x, y, r)
    for x, y, d in ((.205, .862, .06), (.255, .862, -.05), (.620, .872, .04)):
        T.linha(ab([(x, y), (x + d * .3, y - .16), (x - d * .2, y - .33), (x + d * .4, y - .56)]), [.006, .005, .004], '#1f6a50', .3)
    G = T.em(.665, .800, .062, pi + .22)
    [G.forma(cv([(0, 0), (-.24, .45), (0, 1.0), (.24, .45)], 6) @ np.array([[cos(a), sin(a)], [-sin(a), cos(a)]]), c, .012 + .001 * i, .006, .02, linha=(.07, TINTA)) for i,
            (a, c) in enumerate(((-1.1, ROSA2), (1.1, ROSA2), (-.55, '#f6d8cc'), (.55, '#f6d8cc'), (0, CREME)))]
    T.linha(ab([(.665, .800), (.680, .86), (.66, .93)]), .006, '#1f6a50')
    # the roots of the willow, down both sides
    for P, w, c in (([(-.02, .90), (.05, .66), (.02, .44), (.08, .22), (.02, -.05)], [.09, .07, .06, .05, .06], '#5d3a2a'),
            ([(.02, .62), (.10, .50), (.115, .34), (.17, .20), (.15, -.05)], [.05, .04, .034, .03, .03], '#74492f'),
            ([(.83, .66), (.755, .52), (.77, .34), (.70, .18), (.74, -.05)], [.08, .06, .05, .045, .06], '#5d3a2a'),
            ([(.80, .50), (.70, .40), (.70, .28), (.635, .16)], [.04, .034, .03, .016], '#74492f')):
        Q = ab(P, 14); T.forma(mo.fita(Q, w, (0, 0)), c, .008, .014, .03, linha=l_)
        [T.linha(fio(Q, np.interp(np.linspace(0, 1, len(Q)), np.linspace(0, 1, len(w)), w) / 2, s), [.001, .003, .001], esc(c, .5), .4) for s in (-.45, .25)]
    # the mud, its stones and shells
    M = cv([(-.1, -.1), (-.1, .10), (.05, .135), (.22, .105), (.42, .120), (.62, .095), (.78, .135), (.9, .12), (.9, -.1)], 9); T.forma(M, '#8a6a48', .010, .016, .05, linha=l_)
    with T.dentro(M):
        [T.linha(ab([(x, y), (x + .025, y + .006), (x + .05, y)]), .003, '#5c4430', .5) for x, y in ((.04, .09), (.12, .05), (.24, .07), (.34, .03), (.55, .055), (.68, .07), (.70, .02), (.20, .015))]
    for x, y, r, c in ((.075, .120, .026, '#b8a88a'), (.125, .100, .018, '#6f8f8a'), (.700, .112, .028, '#b8a88a'), (.655, .088, .017, '#c98a6a'), (.755, .085, .020, '#6f8f8a')):
        T.forma(bola(x, y, r, r * .72), c, .016, .010, .02, linha=l_)
    concha(T.em(.255, .078, .030, .5), 1, .018, LN / .030)
    # the animal: the tail that comes round behind it, the back, the feet
    c, c2, e = '#f2a0a0', '#fbd3c6', '#d9707e'
    P = ab([(.520, .250), (.640, .235), (.705, .330), (.660, .450), (.560, .505), (.490, .470)], 14); w = np.interp(np.linspace(0, 1, len(P)), [0, .3, .7, 1], [.075, .060, .036, .006])
    T.forma(fio(P, w * 1.55, -1, 1), '#e88a98', .014, .006, .03, linha=l_)
    with T.dentro(fio(P, w * 1.55, -1, 1)):
        A, B = fio(P, w * 1.55, -1), fio(P, w * 1.55, -.4); [T.linha([A[i], B[i - 3]], .0025, '#b84a68', alfa=.8) for i in range(8, len(P), 2)]
        A, B = fio(P, w * 1.55, 1), fio(P, w * 1.55, .4); [T.linha([A[i], B[i - 3]], .0025, '#b84a68', alfa=.8) for i in range(8, len(P), 2)]
    T.forma(mo.fita(P, list(w * 1.35 * np.ones(1) * 1.0), (1, 0)), c, .018, .022, .05, linha=l_)
    T.forma(cv([(.250, .200), (.260, .330), (.400, .390), (.560, .350), (.610, .240), (.540, .150), (.400, .125), (.290, .140)], 9), c, .020, .028, .09, linha=l_)
    with T.dentro(cv([(.250, .200), (.260, .330), (.400, .390), (.560, .350), (.610, .240), (.540, .150), (.400, .125), (.290, .140)], 9)):
        T.mancha(cv([(.28, .17), (.40, .21), (.56, .18), (.54, .08), (.28, .08)], 7), c2)
    for s, x in ((-1, .265), (1, .545)):                              # (its hands, spread on the mud like a person's)
        T.forma(mo.fita(ab([(x - s * .035, .195), (x + s * .030, .165), (x + s * .062, .115)]), [.062, .046, .036]), c, .030, .012, .02, linha=l_)
        for i, a in enumerate((-2.55, -2.0, -1.45, -.85)):
            d = a if s < 0 else -pi - a; q = vet(x + s * .064, .112)
            T.forma(mo.fita(ab([q, q + .030 * vet(cos(d), sin(d)), q + .050 * vet(cos(d), sin(d) * .9)]), [.018, .014, .020]), c2, .032 + .0005 * i, .006, .008, linha=(LN * .8, TINTA))
    # the head: broad, with a smile that goes all the way round
    k = .325; H = T.em(.400, .345, k); n = LN / k
    for s in (-1, 1):
        for i, (a, L_, cu, y) in enumerate(((1.02, .54, -.55, .16), (.42, .58, -.45, .04), (-.18, .50, .35, -.09))): _guelra(H, (s * .47, y), a if s > 0 else pi - a, L_, cu * s, .022 + .003 * i, n)
    F = cv([(-.60, .02), (-.55, .22), (-.36, .345), (-.14, .375), (.14, .375), (.36, .345), (.55, .22), (.60, .02), (.52, -.17), (.30, -.29), (0, -.33), (-.30, -.29), (-.52, -.17)], 9)
    H.forma(F, c, .034, .034, .16, linha=(n * 1.1, TINTA))
    with H.dentro(F):
        H.mancha(cv([(-.7, -.10), (-.40, -.16), (0, -.19), (.40, -.16), (.7, -.10), (.6, -.5), (-.6, -.5)], 7), c2); H.mancha(bola(0, .27, .34, .09), c2, .55)
        for s in (-1, 1):
            H.mancha(bola(s * .40, -.045, .100, .062), '#e8627c', .55)
            [H.mancha(bola(s * x, y, r), e, .8) for x, y, r in ((.18, .30, .020), (.30, .27, .014), (.24, .23, .011), (.40, .235, .016), (.07, .31, .012), (.48, .14, .013))]
    H.linha(ab([(-.505, .035), (-.47, -.035), (-.30, -.105), (-.12, -.120), (0, -.110), (.12, -.120), (.30, -.105), (.47, -.035), (.505, .035)]),
            [n * .6, n * 2.1, n * 1.7, n * 1.5, n * 1.7, n * 2.1, n * .6], TINTA, .8)
    for s in (-1, 1):
        H.linha(ab([(s * .535, .045), (s * .510, .025), (s * .478, .035)]), [n * .4, n * 1.2, n * .4], TINTA); H.mancha(bola(s * .070, .015, .014, .009, s * .5), TINTA)
        H.forma(bola(s * .285, .115, .088, n=36), '#fff2dc', .062, .010, .02, linha=(n, TINTA)); H.mancha(bola(s * .285, .112, .067, n=30), '#8a5a1c')
        H.mancha(bola(s * .285, .112, .050, n=28), '#120c0e'); H.mancha(bola(s * .285 - .022, .142, .020, n=16), '#fffaf0')
        H.mancha(bola(s * .285 + .022, .088, .010, n=12), '#ffe8c8')
    for x, y, r in ((.180, .600, .015), (.200, .650, .010), (.170, .690, .019), (.600, .560, .013), (.625, .605, .018)):
        T.forma(bola(x, y, r), '#a8e6da', .016, .008, .012, asp=.3, linha=(LN * .7, TINTA)); T.mancha(bola(x - r * .3, y + r * .35, r * .28), '#ffffff')
    return acaba(T, .7)


# ------------------------------ the quetzal ------------------------------
def _orquidea(L, cor='#c4508c', z=.020, ln=LN):
    """An orchid from the front, 1 across."""
    n = ln / L.k; l = (n, TINTA)
    for a, w, c in ((pi / 2, .30, 1), (pi / 2 + 2.25, .28, 1), (pi / 2 - 2.25, .28, 1), (pi / 2 + 1.12, .46, 0), (pi / 2 - 1.12, .46, 0)):
        q = np.array([(.04, 0), (.24, w * .5), (.44, w * .38), (.54, 0), (.44, -w * .38), (.24, -w * .5)])
        L.forma(cv(mo.poe(q, 0, 0, a), 6), mix(cor, CREME, .55 if c else .22), z + (0 if c else .003), .006, .10, linha=l)
        L.linha(mo.poe([(.10, 0), (.42, 0)], 0, 0, a), [.02, .05, .01], cor)
    L.forma(cv([(-.10, .06), (-.22, -.14), (-.12, -.34), (0, -.28), (.12, -.34), (.22, -.14), (.10, .06), (0, .12)], 7), cor, z + .008, .010, .08, linha=l)
    L.mancha(bola(0, -.08, .07, .10), OCRE2); L.forma(bola(0, .06, .075), CREME, z + .014, .006, .03, linha=(n * .8, TINTA))


def _nuvem(T, x, y, k, c='#fbf6ff', fio_='#a79fd6'):
    """A bank of mist, flat and quiet: a straight foot, a back of round lobes, in each lobe a thin scroll."""
    N = T.em(x, y, k); lob = ((-.62, .10, .19), (-.26, .20, .27), (.20, .24, .31), (.62, .11, .20))
    for q, d in ((c, 0), ):
        N.mancha(cv([(-.98, .0), (-.80, .055), (.82, .055), (1.0, .0), (.80, -.04), (-.80, -.04)], 6), q); [N.mancha(bola(a, b, h, h * .86, n=34), q) for a, b, h in lob]
    for a, b, h in lob: t = np.linspace(.4, 4 * pi, 40); u = h * .80 * (1 - t / (4 * pi + 1.2)); N.linha(np.stack([a + u * np.cos(-t + 2.6), b + u * .86 * np.sin(-t + 2.6)], 1), [.010, .022, .012], fio_, .3)


def quetzal_():
    """The bird no one cages: it crosses the cloud forest, and its train goes on arriving after it has gone by."""
    T = nova('#cfc8ea', 62); T.pena = .30; T.mancha(caixa(-1, -1, 2, 2), ('#fff6f2', '#9485d8', (.50, .58), .78))
    # the trunks far off, in the mist; the hills of cloud
    for x, w, c in ((.08, .045, '#a99ede'), (.215, .030, '#bcb2e6'), (.335, .022, '#c9c0ec'), (.60, .026, '#bfb5e8'), (.735, .050, '#a297da')):
        Q = ab([(x - .02, -.05), (x + .006, .30), (x - .004, .60), (x + .02, .95)]); T.mancha(mo.fita(Q, [w * 1.3, w, w * .9, w], (0, 0)), c)
        [T.mancha(mo.fita(ab([(x, y), (x + s * .06, y + .06), (x + s * .13, y + .075)]), [w * .5, w * .35, .003]), c) for s, y in ((1, .52), (-1, .66), (1, .74), (-1, .38))]
    for x, y, r in ((.03, .60, .06), (.16, .74, .05), (.70, .56, .06), (.62, .82, .045), (.80, .74, .06)):
        [T.mancha(bola(x + r * dx, y + r * dy, r * q, r * q * .6), '#9fa4d8', .8) for dx, dy, q in ((-.8, 0, .8), (0, .3, 1), (.8, 0, .8))]
    for x, y, k in ((.09, .455, .15), (.735, .420, .17), (.515, .330, .19), (.27, .300, .15), (.76, .245, .13)): _nuvem(T, x, y, k)
    # the bough across the foot, moss and leaves, orchids
    Q = ab([(-.06, .215), (.12, .150), (.34, .115), (.58, .135), (.86, .060)], 14)
    T.forma(mo.fita(Q, [.085, .070, .060, .055, .045], (0, 0)), '#6b4a34', .008, .018, .04, linha=l_)
    T.forma(fio(Q, .034, .25, 1.05), '#6f9a4a', .016, .008, .015, linha=l_)
    for i, (p, a) in enumerate(ao_longo(Q, 15)): T.linha(ab([(p[0], p[1] - .02), (p[0] + .004, p[1] - .06), (p[0] - .004, p[1] - .075 - .02 * (i % 3))]), [.008, .006, .002], '#5b8440', .3)
    for x, y, a, c in ((.02, .20, 2.2, 1), (.06, .19, 1.3, 0), (.69, .13, 1.9, 0), (.76, .11, .9, 1), (.72, .12, 1.4, 1), (.0, .17, 2.9, 0)):
        folha(T, (x, y), a, .150, .050, (PLUMA2, '#2f7f5a')[c], .014, .5 if c else -.5, LN)
    # the train: two great plumes in one long S, two shorter ones inside
    B0 = vet(.375, .505)
    trem = (([(0, 0), (-.150, -.070), (-.265, -.190), (-.230, -.330), (-.060, -.372), (.130, -.330), (.300, -.350)], .052, '#1c7a50', .012),
            ([(.010, .012), (-.130, -.020), (-.300, -.110), (-.335, -.270), (-.200, -.395), (.010, -.420), (.180, -.405)], .050, '#2f9a5e', .015),
            ([(.01, -.01), (-.090, -.090), (-.150, -.200), (-.085, -.270), (.030, -.270)], .046, '#4fb878', .018))
    for P, w, c, z in trem:
        Q = ab([B0 + p for p in P], 16); t = np.linspace(0, 1, len(Q))
        W = w / 2 * np.minimum(1, .45 + t * 4) * (1 - np.clip((t - .55) / .45, 0, 1) ** 1.6) + .0012; f = fio(Q, W, -1, 1)
        T.forma(f, c, z, .007, .016, linha=l_)
        with T.dentro(f):
            for i in range(3, len(Q) - 3, 2): [T.linha([Q[i], fio(Q, W, s * 1.0)[max(0, i - 0)] + (Q[min(len(Q) - 1, i + 3)] - Q[i]) * .9], .0022, cla(c, .45), alfa=.75) for s in (-1, 1)]
        T.linha(Q[2:-6], [.0045, .0035, .0015], OCRE2)
    # the bird
    k = .435; B = T.em(.480, .555, k, .42); n = LN / k; l = (n, TINTA)
    QZ = dict(rem=['#1f2f2c', '#28443a'], ponta='#101a18', cob=['#1f8a5c', '#2f9a68'], cob2=['#5cc48a', '#3fae74'], braco='#1f8a5c', fio='#cdeaa0', raque=None)
    asa(B, (.04, .06), (-.16, .34), (-.06, .74), (pi + .55, pi / 2 + .35), (.28, .42, .46), (6, 7), dict(QZ, cob=['#1a7450', '#26855a'], cob2=['#3f9f70', '#318c60']), .010, 1.12, l, False)
    [pena(B, (-.12, d), pi + d * 3, .30, .060, c, .020, 0, l, None) for d, c in ((-.05, CREME), (.05, CREME), (0, '#1f2f2c'))]
    C = cv([(-.24, .0), (-.10, .115), (.10, .145), (.27, .14), (.38, .07), (.32, -.06), (.14, -.135), (-.08, -.105)], 9); B.forma(C, '#2f9a5e', .022, .030, .10, linha=l)
    with B.dentro(C):
        V = cv([(-.30, -.03), (-.06, .005), (.14, -.005), (.28, -.035), (.36, -.02), (.34, -.2), (-.2, -.2)], 7); B.mancha(V, '#c8342e')
        B.mancha(cv([(-.3, -.06), (-.1, -.07), (.1, -.09), (.2, -.15), (-.2, -.2)], 6), '#8f2020', .7)
        B.linha(ab([(-.30, -.03), (-.06, .005), (.14, -.005), (.28, -.035), (.36, -.02)]), n * 1.2, TINTA, .6)
        for j in range(4):
            for i in range(9): x, y = -.18 + i * .062 + .03 * (j % 2), .02 + j * .034; B.linha(ab([(x - .02, y + .02), (x - .032, y), (x - .012, y - .016)]), n * .55, '#0f5a3c', .5)
            for i in range(8): x, y = -.12 + i * .058 + .03 * (j % 2), -.035 - j * .026; B.linha(ab([(x - .016, y + .014), (x - .028, y), (x - .010, y - .012)]), n * .5, '#7a1818', .5)
    H = B.em(.385, .105, 1.12, -.12)
    for i, a in enumerate((.55, .85, 1.15, 1.45, 1.75, 2.05, 2.35, 2.65)):
        pena(H, (cos(a) * .06, sin(a) * .06 + .02), a, .115, .040, ('#5cc48a', '#3fae74')[i % 2], .030 + .0005 * i, .25, (n * .75, TINTA), OCRE2, None, .75)
    H.forma(cv([(-.12, -.06), (-.105, .06), (-.01, .125), (.09, .085), (.115, .0), (.05, -.085)], 8), '#2f9a5e', .034, .022, .06, linha=l)
    H.forma(cv([(.085, .055), (.155, .050), (.200, .005), (.175, -.035), (.13, -.030), (.085, -.030)], 6), OCRE2, .040, .014, .025, linha=(n * .9, TINTA))
    H.linha(ab([(.175, -.010), (.13, .002), (.095, -.004)]), n * .8, TINTA)
    H.forma(bola(.030, .030, .034, n=24), '#e85a34', .050, .006, .012, linha=(n * .7, TINTA)); H.mancha(bola(.034, .030, .021, n=20), '#120c0c'); H.mancha(bola(.026, .040, .008), '#ffffff')
    asa(B, (.12, .07), (.20, .40), (.06, .80), (pi + .30, pi / 2 + .20), (.30, .50, .56), (7, 8), QZ, .040, 1.12, l, True)
    # orchids before all
    ORQ = ((.115, .245, .125, .15, '#d0488c'), (.075, .345, .090, .45, '#e0762c'), (.690, .200, .110, -.25, '#d0488c'), (.755, .275, .080, -.5, '#e0762c'))
    for x, y, k, a, c in ORQ: T.linha(ab([(x, y), (x + (.05 if x < .4 else -.02), y - .06), (x + (.02 if x < .4 else .01), .13)]), .006, '#2f6a40', .3)
    for x, y, k, a, c in ORQ: _orquidea(T.em(x, y, k, a), c, .024)
    return acaba(T, .7)


# ------------------------------ the smoking mirror ------------------------------
def _onca_frente(L, k, seed=3):
    """A jaguar that looks out of black glass: only what the light finds of it — the brow, the muzzle, the whiskers —, and its eyes."""
    n = LN / k; chapa = lambda f, c, w=0: (L.mancha(f, c), L.risco(f, w, '#0a0b12') if w else None)
    a, b, c, d = '#2c3246', '#3d4660', '#59658a', '#8e9cc0'; ab_ = lambda P, w, co, m=1.: L.linha(ab(P), [w * .3, w, w * .3], co, .4, alfa=m)
    for s in (-1, 1):
        chapa(cv([(s * .30, .34), (s * .33, .60), (s * .46, .66), (s * .58, .54), (s * .55, .30)], 7), a)
        L.mancha(cv([(s * .37, .38), (s * .40, .55), (s * .49, .52), (s * .49, .36)], 6), '#161926')
    F = cv([(0, .52), (.26, .49), (.48, .34), (.58, .08), (.50, -.20), (.33, -.44), (.14, -.56), (0, -.59), (-.14, -.56), (-.33, -.44), (-.50, -.20), (-.58, .08), (-.48, .34), (-.26, .49)], 8)
    chapa(F, (b, '#161925', (0, .16), .62))
    with L.dentro(F):
        g = np.random.default_rng(seed)
        for s in (-1, 1):
            for x, y, r in ((.10, .42, .034), (.21, .40, .030), (.30, .33, .036), (.05, .33, .026), (.15, .31, .030), (.40, .24, .038), (.49, .10, .040), (.44, -.04, .036),
                    (.50, -.12, .030), (.38, -.18, .036), (.42, -.30, .034), (.27, .23, .022), (.30, -.33, .030)):
                L.mancha(bola(s * x, y, r, r * .72, s * -.6, 12), '#0c0e18')
            L.mancha(cv([(s * .10, .10), (s * .16, .23), (s * .34, .22), (s * .40, .10), (s * .24, .02)], 7), c, .55)
            L.mancha(cv([(s * .02, -.13), (s * .20, -.10), (s * .27, -.24), (s * .18, -.36), (s * .03, -.33)], 7), d, .62)
        L.mancha(cv([(-.10, .16), (-.07, -.04), (-.12, -.12), (.12, -.12), (.07, -.04), (.10, .16), (0, .30)], 7), c, .5)
        L.mancha(cv([(-.13, -.40), (0, -.43), (.13, -.40), (.08, -.54), (-.08, -.54)], 6), d, .5)
    chapa(cv([(-.125, -.075), (0, -.055), (.125, -.075), (.075, -.165), (0, -.205), (-.075, -.165)], 6), '#d07a6c', n)
    L.linha([(0, -.20), (0, -.27)], n * 1.4, '#0a0b12'); [L.linha(ab([(0, -.265), (s * .10, -.345), (s * .22, -.325), (s * .28, -.24)]), [n * 1.6, n * 2, n * .5], '#0a0b12', .5) for s in (-1, 1)]
    for s in (-1, 1):
        chapa(cv([(s * .10, -.315), (s * .165, -.325), (s * .135, -.43)], 4), '#efe6cc', n * .7)
        [L.mancha(bola(s * x, y, .010), '#0a0b12') for x, y in ((.11, -.21), (.17, -.19), (.13, -.27), (.20, -.25))]
        for y0, x1, y1 in ((-.18, .74, -.10), (-.22, .76, -.24), (-.26, .70, -.38)): ab_([(s * .16, y0), (s * .42, (y0 + y1) / 2 + .03), (s * x1, y1)], n * .9, '#dfe6f2', .85)
        E = cv([(s * .105, .055), (s * .165, .145), (s * .265, .175), (s * .365, .125), (s * .300, .060), (s * .20, .035)], 7)
        L.mancha(cv([(s * .06, .03), (s * .15, .19), (s * .28, .225), (s * .42, .13), (s * .32, .02), (s * .18, -.01)], 7), '#07080e')
        L.ouro(E, .048, .006, .012, (n * .8, '#0a0b12'))
        L.mancha(bola(s * .235, .105, .026, .058, 0, 18), '#07080e'); L.mancha(bola(s * .235 - .030, .138, .014), '#fffdf0')
        L.linha(ab([(s * .11, .175), (s * .22, .255), (s * .36, .225)]), [n * .5, n * 1.6, n * .4], d, .4, alfa=.8)


def espelho():
    """The smoking mirror: a disc of black glass alone in its own light. It smokes though nothing burns; look long enough and what looks back has whiskers."""
    T = nova('#4a1530', 63); T.pena = .30; x, y = .400, .455; T.mancha(caixa(-1, -1, 2, 2), ('#a8344a', '#260a22', (x, y + .02), .66))
    for i in range(36): a = 2 * pi * (i + .5) / 36; T.mancha(mo.poe([(.30, -.012), (1.0, -.040), (1.0, .040), (.30, .012)], x, y, a), '#e0605a', .20 if i % 2 else .0)
    # tassels of red cord, plumes at the sides
    O = T.em(x, y)
    for s in (-1, 1):
        for i, (a, c) in enumerate(((-.62, PLUMA2), (-.36, VERM2), (-.10, OCRE), (.16, TURQ), (-.88, OCRE))):
            d = a if s > 0 else pi - a; pena(O, (cos(d) * .235, sin(d) * .235), d, .125 - .012 * abs(i - 2), .048, c, .010 + .001 * (i % 2), 0, l_, CREME, esc(c, .5), .74)
        P = ab([(s * .165, -.215), (s * .215, -.275), (s * .190, -.345)]); O.forma(mo.fita(P, .016), VERM, .014, .008, .008, linha=l_)
        O.forma(bola(s * .190, -.350, .017), OCRE, .020, .010, .014, linha=l_)
        [O.forma(mo.fita(ab([(s * .190 + d * .3, -.360), (s * .190 + d, -.440)]), [.008, .011]), VERM2, .016, .005, .006, linha=(LN * .7, TINTA)) for d in (-.020, -.007, .007, .020)]
    # the ring of gold with its beads, the ring of turquoise cut small, the inner ring
    O.ouro(bola(0, 0, .285, n=120), .022, .010, .012, linha=l_); f = bola(0, 0, .268, n=110); O.forma(f, TURQ, .030, .006, .02, linha=l_); r0 = .2105
    for j, r in enumerate((.2605, .2425, .2245)):
        m = int(2 * pi * r / .0225)
        for i in range(m):
            a = 2 * pi * (i + .5 * (j % 2)) / m; da = pi / m * .86; h = .0078; g = np.random.default_rng(i * 7 + j)
            c = mix(('#2fa39a', '#6fcabb', '#1f7f86', '#48b8a8')[g.integers(4)], CREME, g.uniform(0, .16))
            O.forma([((r + u * h) * cos(a + v * da), (r + u * h) * sin(a + v * da)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], c, .033 + g.uniform(0, .0012), .0018, .003, asp=.42,
                    linha=(LN * .35, '#123c40'))
    for i in range(8): a = 2 * pi * i / 8 + pi / 8; joia(O, cos(a) * .2425, sin(a) * .2425, .0245, .038, (VERM, CREME, OCRE), True, 1.1, LN * .7)
    O.ouro(bola(0, 0, r0 + .004, n=110), .036, .008, .008, linha=l_)
    # the glass
    G = bola(0, 0, .202, n=110); O.forma(G, ('#232739', '#07080e', (-.03, .05), .24), .024, .020, .12, asp=.2, linha=(LN * 1.2, TINTA))
    with O.dentro(G):
        q = O.em(0, -.010, .262); _onca_frente(q, .262)
        for s, P in ((1, [(-.12, -.20), (-.05, -.155), (-.095, -.10), (-.17, -.115)]), (-1, [(.10, -.20), (.06, -.17), (.115, -.115), (.165, -.135)])):
            O.linha(ab(P, 12), [.004, .016, .010, .002], '#8f9dbc', .5, alfa=.55)
        O.mancha(cv([(-.185, .02), (-.150, .125), (-.05, .185), (.03, .192), (-.06, .150), (-.130, .07), (-.155, -.02)], 7), '#cfe0f2', .30)
        O.mancha(cv([(.10, -.165), (.165, -.10), (.185, -.03), (.165, -.12)], 6), '#9fb4d0', .30)
        for d, w_, m_ in ((.0, .026, .20), (.042, .010, .26)): O.mancha([(-.21 + d, .02), (-.21 + d + w_, .02), (.03 + d + w_, .26), (.03 + d, .26)], '#d8e6ff', m_)   # (the light that slides over the glass)
    # what holds it: a foot of white stone cut in steps
    for i, (w, y0, y1) in enumerate(((.250, -.03, .070), (.185, .060, .115), (.120, .105, .180))):
        T.forma(caixa(x - w, y0, x + w, y1), (CREME, '#dccca4', '#e8dab6')[i], .012 + .004 * i, .010, .016, linha=l_)
    greca_(T, ab([(x - .235, .040), (x + .235, .040)]), 9, .044, VERM, .026); [joia(T, x + d, .088, .016, .030, (TURQ, CREME, VERM), w=LN * .7) for d in (-.150, -.075, 0, .075, .150)]
    # the smoke is born inside the glass, comes out over the rim, and its two breaths cross
    fumaca(T, [(x + .070, y + .100), (x + .150, y + .175), (x + .120, y + .275), (x - .020, y + .310), (x - .150, y + .280)], .066, .056, -1, '#7e8cb6', '#aebbd8', .058)
    fumaca(T, [(x - .070, y + .105), (x - .145, y + .190), (x - .100, y + .290), (x + .040, y + .335), (x + .180, y + .310)], .080, .062, 1, '#d5dcea', '#93a2c8', .070)
    return acaba(T, .3)


# ------------------------------ the young maize ------------------------------
def _graos(T, f, x0, x1, y0, y1, nx, passo, z, curva_=.0, cores=('#f2c23e', '#f7d468', '#e8a92c', '#f9e08c')):
    """The grains of an ear inside an outline, in rows that bend with its roundness."""
    g = np.random.default_rng(5); ny = int((y1 - y0) / passo) + 1
    with T.dentro(f):
        for j in range(ny):
            for i in range(nx):
                u = -1 + 2 * (i + .5) / nx; x = (x0 + x1) / 2 + (x1 - x0) / 2 * sin(u * 1.35) / sin(1.35); w = (x1 - x0) / nx * .62 * cos(u * 1.25) ** .6
                y = y0 + (j + .5 * (i % 2)) * passo - curva_ * (1 - u * u)
                T.forma(cv([(x - w, y - passo * .40), (x + w, y - passo * .40), (x + w * 1.05, y + passo * .25), (x, y + passo * .50), (x - w * 1.05, y + passo * .25)], 4),
                        cores[g.integers(4)], z, .009, .012, linha=(LN * .6, '#7a4a12'))


def _palha(T, P, W, cor, z, ln=LN):
    """A leaf of the husk that opens: its ribs."""
    Q = ab(P, 14); f = mo.fita(Q, W, (0, 0)); T.forma(f, cor, z, .012, .03, linha=(ln, TINTA)); w = np.interp(np.linspace(0, 1, len(Q)), np.linspace(0, 1, len(W)), W) / 2
    with T.dentro(f): [T.linha(fio(Q, w, s), [.001, .0030, .0015], c, .4) for s, c in ((-.66, cla(cor, .4)), (-.33, esc(cor, .4)), (0, cla(cor, .5)), (.33, esc(cor, .4)), (.66, cla(cor, .4)))]
    return Q


def centeotl():
    """The young lord of the maize: the ear opens like a flower and he is in it, half grain still, and the first rain of the year is falling."""
    T = nova('#8fc3b4', 64); T.pena = .30; T.mancha(caixa(-1, -1, 2, 2), ('#d8f2e4', '#3c93ae', (.40, .52), .60)); x = .40
    # the rain, in fine strings; two clouds that let it go
    g = np.random.default_rng(4)
    for i in range(64):
        a, b = g.uniform(-.05, .85), g.uniform(.20, .92); T.linha([(a, b), (a - .018, b - .085)], [.0016, .0044], '#f4fbf4', alfa=.85)
        if i % 3 == 0: T.forma(cv(np.array([(0, .016), (.007, -.002), (0, -.012), (-.007, -.002)]) + [a - .020, b - .098], 5), '#2f8f9d', .003, .005, .008, linha=(LN * .6, TINTA))
    for X, s in ((.205, 1), (.600, -1)):
        L = T.em(X, .835, .30, 0, s < 0)
        [voluta(L, ab(P), w, c, 1.3, r, d, z, LN / .30, TURQ) for P, w, r, d, c, z in (([(-.34, -.04), (-.44, .05), (-.44, .12)], .17, .085, 1, '#dfe8dc', .004),
                ([(.30, -.04), (.42, .03), (.43, .09)], .17, .085, -1, '#dfe8dc', .004), ([(-.08, -.04), (-.13, .08), (-.11, .16)], .19, .095, 1, CREME, .006))]
    # young maize at both sides, far; the dark earth, its roots
    for s in (-1, 1):
        for d, h, c in ((.300, .30, '#4f9a72'), (.375, .22, '#5fa87e')):
            X = x + s * d; T.linha([(X, .08), (X + s * .004, .10 + h)], .010, '#3f7f58')
            [T.forma(mo.fita(ab([(X, y), (X + q * .035, y + .055), (X + q * .085, y + .045), (X + q * .110, y + .005)]), [.012, .022, .016, .002], (0, 0)), c, .003, .004, .01,
                    linha=(.0025, '#2a5f44'), tom=0) for y, q in ((.16, 1), (.21, -1), (.27, 1), (.31, -1)) if y < .06 + h]
    M = cv([(-.1, -.1), (-.1, .11), (.08, .150), (.25, .165), (.40, .175), (.55, .165), (.72, .150), (.9, .11), (.9, -.1)], 8); T.forma(M, '#3e281f', .008, .016, .04, linha=l_)
    with T.dentro(M):
        for s in (-1, 1):
            [T.linha(ab([(x + s * d, .16), (x + s * (d + .05), .11), (x + s * (d + .05 + q), .05), (x + s * (d + .09 + q), -.02)]), [.010, .007, .003], '#c9a06a', .4) for d,
                    q in ((.02, .0), (.07, .03), (.12, .06), (.17, .10))]
        [T.forma(bola(a, b, .008, .006), c, .012, .004, .006, linha=(LN * .6, TINTA)) for a, b, c in ((.10, .09, OCRE2), (.17, .05, VERM2), (.63, .05, OCRE2), (.70, .10, TURQ),
                (.06, .04, CREME), (.74, .04, CREME))]
    # the husk behind him
    for s in (-1, 1):
        _palha(T, [(x + s * .05, .15), (x + s * .20, .28), (x + s * .285, .50), (x + s * .235, .74)], [.06, .15, .12, .004], '#3f8a50', .010)
        _palha(T, [(x + s * .04, .15), (x + s * .17, .24), (x + s * .315, .36), (x + s * .375, .565)], [.06, .13, .10, .004], '#5fa858', .013)
    # the ear he comes out of
    E = cv([(x - .165, .40), (x - .175, .28), (x - .115, .17), (x, .130), (x + .115, .17), (x + .175, .28), (x + .165, .40), (x, .45)], 8)
    T.forma(E, '#c98a1f', .016, .022, .07, linha=l_); _graos(T, E, x - .178, x + .178, .13, .44, 11, .034, .026, .020)
    # his shoulders: a tunic of green plumes over the grain, the arms that hold two ears up
    pele, k = '#d9973c', .272; pescoco(T, (x, .43), (x, .53), .105, esc(pele, .14), .024)
    B = cv([(x - .185, .335), (x - .180, .415), (x - .120, .455), (x - .055, .470), (x + .055, .470), (x + .120, .455), (x + .180, .415), (x + .185, .335), (x + .09, .300), (x, .290),
            (x - .09, .300)], 8)
    T.forma(B, PLUMA2, .028, .016, .05, linha=l_)
    with T.dentro(B):
        for j, (y, c) in enumerate(((.335, (PLUMA, PLUMA2)), (.375, ('#6cb84e', '#8fcc5c')))):
            [pena(T, (X + .012 * (j % 2), y + .040 - .25 * (X - x) ** 2), -pi / 2 + (X - x) * 1.6, .080, .034, c[i % 2], .036 + .003 * j + .001 * (i % 2), 0, (LN * .7, TINTA), OCRE2,
                    None) for i, X in enumerate(np.arange(x - .19, x + .20, .029))]
    colar(T, [(x - .125, .478), (x - .075, .425), (x, .402), (x + .075, .425), (x + .125, .478)], .036, .044, LN, 7, (TURQ, VERM2, OCRE), .030)
    # his face, from the front; the silk and the plumes of his crown
    H = T.em(x, .630, k); n = LN / k; l = (n, TINTA)
    for s in (-1, 1):                                                 # (the silk of the ear is his hair)
        for i in range(7):
            T.forma(mo.fita(ab([(x + s * .055, .745), (x + s * (.128 + .006 * i), .700 - i * .010), (x + s * (.118 + .012 * i), .600), (x + s * (.150 + .014 * i), .520 - .012 * i)]),
                    [.016, .018, .014, .003]), ('#c8482e', '#e0823a', '#b8382a', '#eeb04a')[(i * 3) % 4], .026 + .0006 * i, .006, .008, linha=(LN * .7, TINTA))
    for a, c, L_ in ((-.95, PLUMA2, .40), (-.62, '#6cb84e', .50), (-.30, PLUMA2, .57), (.95, PLUMA2, .40), (.62, '#6cb84e', .50), (.30, PLUMA2, .57)):
        pena(H, (sin(a) * .30, .20 + cos(a) * .30), pi / 2 - a, L_, .20, c, .026, -a * .5, l, None, OCRE2)
    G = H.em(0, .50); f = cv([(-.155, -.06), (-.180, .14), (-.115, .36), (0, .49), (.115, .36), (.180, .14), (.155, -.06)], 8)
    G.forma(f, '#c98a1f', .038, .020, .06, linha=l); q = T.em(0, 0)
    _graos(q, x + f * k + np.array([[0, .630 + .5 * k - x]]), x - .180 * k, x + .180 * k, .630 + .43 * k, .630 + 1.02 * k, 6, .0215, .050, .008)
    risco_ = lambda h: (h.mancha(cv([(-.40, -.02), (-.12, -.075), (-.12, -.15), (-.36, -.12)], 5), '#8e2a1e', .9),
            h.mancha(cv([(.40, -.02), (.12, -.075), (.12, -.15), (.36, -.12)], 5), '#8e2a1e', .9), h.mancha(caixa(-.028, -.60, .028, -.37), '#8e2a1e', .9))
    for s in (-1, 1):
        H.forma(cv([(s * .33, .13), (s * .41, .12), (s * .43, .0), (s * .385, -.13), (s * .33, -.11)], 6), pele, .032, .012, .02, linha=l)
        joia(H, s * .43, -.13, .092, .048, (JADE, CREME, OCRE), True, 1.3, n)
        H.forma(mo.fita([(s * .43, -.22), (s * .43, -.34)], [.045, .060]), JADE2, .046, .010, .02, linha=(n * .8, TINTA))
    ro.rosto_vivo(H, k, pele, .034, LN, '#7a4a14', '#a83a2a', .58, 0., .04, 0., (1.1, 1.1), risco_, .12)
    H.forma(cv([(.075, .245), (.105, .185), (.082, .135), (.045, .135), (.040, .185)], 6), '#bfe9ee', .062, .012, .02, linha=(n * .8, TINTA)); H.mancha(bola(.062, .165, .012, n=10), '#ffffff')
    BF = ab([(-.36, .30), (-.21, .425), (0, .470), (.21, .425), (.36, .30)], 9); H.forma(mo.fita(BF, .10), VERM, .066, .014, .03, linha=l)
    [joia(H, p[0], p[1], .036, .080, (CREME, TURQ, OCRE), w=n * .7) for p, a in ao_longo(BF, 7)]
    for s in (-1, 1):                                                 # (his arms: each hand holds an ear that has just opened)
        a = braco_(T, (x + s * .165, .400), (x + s * .235, .330), (x + s * .250, .430), .066, pele, .044, s); pulseira(T, (x + s * .246, .385), (x + s * .249, .420), .056, z=.054)
        G = T.em(x + s * .262, .450, .62, -s * .10); f = cv([(-.045, -.02), (-.066, .11), (-.040, .24), (0, .285), (.040, .24), (.066, .11), (.045, -.02)], 7)
        [folha(G, (q * .030, -.03), pi / 2 + q * .42, .30, .10, ('#5fa858', '#3f8a50')[q > 0], .046, -q * .55, LN / .62) for q in (-1, 1)]
        G.forma(f, '#c98a1f', .052, .014, .04, linha=(LN / .62, TINTA))
        F_ = np.array([(p[0] * cos(-s * .10) - p[1] * sin(-s * .10), p[0] * sin(-s * .10) + p[1] * cos(-s * .10)) for p in f]) * .62 + [x + s * .262, .450]
        _graos(T, F_, F_[:, 0].min(), F_[:, 0].max(), .43, .64, 5, .019, .060, .004)
        mao(T.em(x + s * .250, .428, .072, pi / 2 - s * .2 - pi * (s > 0), s > 0), 'punho', pele, LN, .062)
    for s in (-1, 1):                                                 # (short sleeves of plumes tie the arms to the shoulders)
        for j in range(5): pena(T, (x + s * (.128 + .016 * j), .450 - .012 * j), -pi / 2 + s * (.25 + .16 * j), .088 - .006 * j, .032, (PLUMA, '#8fcc5c', OCRE2)[j % 3], .062 + .001 * j, 0, (LN * .7, TINTA), CREME, None, .74)
    # the earth broken open round the husk
    for i, (d, w_, h_, t_) in enumerate(((-.255, .034, .020, -.2), (-.205, .046, .040, .35), (-.150, .030, .024, -.3), (-.105, .044, .050, .25), (-.050, .034, .030, -.2), (.030, .036, .034, .3), (.090, .046, .052, -.3), (.150, .032, .026, .2),
            (.200, .046, .042, -.4), (.255, .030, .020, .3))):
        T.forma(mo.poe([(-w_, -.020), (-w_ * .8, h_ * .45), (-w_ * .15, h_), (w_ * .55, h_ * .62), (w_, -.014)], x + d, .118 + .008 * (i % 2), t_), ('#5e3d2c', '#4a2f24', '#54362a')[i % 3], .050 + .001 * (i % 3), .010, .02, linha=(LN, TINTA))
    # the husk before him, that lets him go: two leaves still crossed on his waist
    _palha(T, [(x - .085, .135), (x - .080, .225), (x + .010, .310), (x + .115, .350)], [.060, .110, .085, .004], '#7cbc5e', .045)
    _palha(T, [(x + .085, .135), (x + .080, .220), (x - .010, .300), (x - .110, .335)], [.060, .110, .085, .004], '#9ccb68', .048)
    for s in (-1, 1):
        _palha(T, [(x + s * .02, .130), (x + s * .12, .175), (x + s * .235, .235), (x + s * .300, .225), (x + s * .335, .165)], [.050, .105, .090, .055, .004], '#7cbc5e', .046)
        _palha(T, [(x + s * .01, .125), (x + s * .075, .205), (x + s * .155, .300), (x + s * .215, .305)], [.050, .085, .060, .004], '#9ccb68', .050)
    return acaba(T, .2)


# ------------------------------ the wind ------------------------------
def ehecatl():
    """The wind who pushed the sun: he fills his cheeks behind the red beak and blows, and the stubborn sun begins to roll."""
    T = nova('#b9cbe6', 65); T.pena = .30; T.mancha(caixa(-1, -1, 2, 2), ('#fffbe6', '#5f9be0', (.58, .62), .70)); az, l = '#5fbfc0', l_
    # far: hills, the grass and the trees all bent one way
    T.mancha(cv([(-.1, .16), (.12, .23), (.34, .185), (.58, .25), (.9, .18), (.9, -.1), (-.1, -.1)], 8), '#b5d3a4')
    T.mancha(cv([(-.1, .10), (.2, .15), (.5, .125), (.9, .165), (.9, -.1), (-.1, -.1)], 8), '#83b98c')
    for X, y, h in ((.50, .235, .09), (.59, .245, .11), (.70, .225, .10)):
        T.linha(ab([(X, y), (X + .012, y + h * .6), (X + .045, y + h)]), .006, '#4f8a68', .3)
        [T.mancha(mo.fita(ab([(X + .03, y + h * .9), (X + .075, y + h * (.95 + d)), (X + .115, y + h * (.80 + d * 1.6))]), [.010, .018, .002]), '#5c9c72') for d in (-.25, 0, .25)]
    # the sun, with a face that would rather not: it leaves its place and rolls
    sx, sy = .652, .668; S = T.em(sx, sy, .126, -.55); n = LN / .126
    for i in range(3):
        r = .143 + .026 * i; q = np.linspace(1.75 + .1 * i, 3.05 - .12 * i, 16)
        T.linha(np.stack([sx + r * np.cos(q), sy + r * np.sin(q)], 1), [.002, .007 - .0015 * i, .002], '#e8a23a', .4, alfa=.9 - .2 * i)
    for i in range(12):
        a = 2 * pi * i / 12
        S.forma(mo.poe([(.70, -.17), (1.02, 0), (.70, .17)] if i % 2 else [(.70, -.12), (.90, -.10), (.92, .10), (.70, .12)], 0, 0, a), (VERM2, OCRE)[i % 2], .008, .006, .06, linha=(n, TINTA))
    S.forma(bola(0, 0, .80, n=60), VERM, .012, .010, .10, linha=(n, TINTA)); S.forma(bola(0, 0, .64, n=54), '#f2bc3e', .018, .014, .20, linha=(n, TINTA))
    for s in (-1, 1):
        S.forma(cv([(s * .10, .10), (s * .20, .21), (s * .36, .20), (s * .44, .08), (s * .26, .03)], 6), CREME, .032, .004, .04, linha=(n * .8, TINTA))
        S.mancha(bola(s * .27 - .06, .11, .062), TINTA); S.linha(ab([(s * .08, .26 - .02 * s), (s * .24, .34), (s * .44, .26)]), n * 1.6, TINTA, .4)
        S.mancha(bola(s * .38, -.14, .10, .07), '#e2673a', .6)
    S.linha(ab([(-.02, .06), (-.09, -.10), (.04, -.12)]), n * 1.2, '#8a4a12', .4); S.forma(bola(.0, -.31, .105, .12), VINHO, .030, .002, .02, linha=(n, TINTA))
    # the great scroll of his breath, that takes it from below
    for P, w, r, c, z, s in (([(.505, .528), (.590, .478), (.690, .468), (.762, .520)], .066, .052, '#dff0ee', .010, 1),
            ([(.505, .520), (.585, .400), (.715, .345)], .060, .048, '#a6dcd8', .012, 1), ([(.508, .530), (.570, .490), (.640, .425)], .040, .032, '#ffffff', .016, 1),
            ([(.500, .512), (.535, .360), (.610, .230)], .054, .044, '#dff0ee', .014, 1)):
        sopro(T, P, w, c, r, s, z, 1.5, az)
    for i, (X, y, a) in enumerate(((.700, .425, .5), (.480, .440, .2), (.690, .255, -.3), (.745, .430, .9), (.500, .250, .1))):
        folha(T, (X, y), a, .050, .020, (PLUMA2, OCRE, VERM2)[i % 3], .022, .8, LN * .8)
    # the god, from the waist: a cloak of black and cream, the cut shell on his breast
    pele, k = '#3a2a2c', .274; H = T.em(.195, .418, k, .08); n = LN / k; w = (n, TINTA)
    for i, (a, c) in enumerate(((2.05, PLUMA2), (2.35, VERM2), (2.65, PLUMA2), (2.95, OCRE), (3.25, PLUMA2))):
        pena(T, (.130, .575), a, .23 - .012 * abs(i - 2), .058, c, .006 + .001 * (i % 2), .25, l, CREME, esc(c, .5), .74)
    braco_(T, (.260, .275), (.355, .195), (.415, .275), .085, esc(pele, .1), .016); pulseira(T, (.387, .237), (.409, .266), .068, z=.026); mao(T.em(.415, .277, .100, .85), 'aberta', pele, LN, .020)
    pescoco(T, (.165, .27), (.190, .45), .122, esc(pele, .12), .014); M = [(-.05, -.05), (-.05, .19), (.0, .285), (.080, .330), (.175, .325), (.265, .320), (.330, .265), (.362, .15), (.38, -.05)]
    f = cv(M, 8)
    pano(T, f, CREME, ([(.06, .29), (.02, .14), (.0, -.05)], [(.14, .31), (.12, .14), (.10, -.05)], [(.27, .29), (.28, .14), (.27, -.05)], [(.32, .27), (.35, .14), (.35, -.05)]), .018, LN,
            .018, .05, .016)
    with T.dentro(f):
        for j, (y, c) in enumerate(((.035, VERM2), (.105, TINTA), (.170, VERM2))):
            P = ab([(-.06, y + .01), (.10, y + .02), (.20, y), (.42, y - .02)]); T.linha(P, .020, c); T.linha(P + [0, .017], .004, OCRE2)
            [T.mancha(bola(p[0], p[1], .0055), CREME) for p, a in ao_longo(P, 14)]
    colar(T, [(.045, .340), (.095, .280), (.175, .257), (.255, .270), (.300, .315)], .038, .036, LN, 7, (JADE, VERM2, OCRE), .032)
    J = T.em(.185, .145, .115); m = LN / .115                         # (the shell cut across: the sign that he is the wind)
    J.forma(cv(ro.esp([(0, .58), (.20, .50), (.46, .56), (.50, .30), (.66, .06), (.48, -.16), (.40, -.44), (.18, -.40), (.05, -.58)]), 6), '#f6ecd6', .040, .014, .05, linha=(m * 1.1, TINTA))
    J.linha(mo.espiral(0, .02, .40, .05, .6, 2.1, 60), [m * 1.4, m * 2.6, m], '#c0603c'); J.mancha(bola(0, .02, .06), VERM)
    T.linha(ab([(.095, .295), (.140, .230), (.180, .207)]), .006, VERM2); T.linha(ab([(.265, .285), (.230, .230), (.190, .207)]), .006, VERM2)
    # the head: hair, the black skin with its band of yellow, the red beak he blows through
    cabelo(H, 'curto')
    H.forma(cv([(.17, .97), (.30, .86), (.375, .72), (.40, .60), (.40, .52), (.44, .38), (.42, .10), (.30, -.03), (.12, -.02), (-.07, .165), (-.13, .34), (-.10, .62), (-.02, .86)], 9), pele,
            .024, .024, .15, linha=w)
    with H.dentro(cv([(.17, .97), (.30, .86), (.375, .72), (.40, .60), (.40, .52), (.44, .38), (.42, .10), (.30, -.03), (.12, -.02), (-.07, .165), (-.13, .34), (-.10, .62), (-.02, .86)], 9)):
        H.mancha(caixa(-.3, .60, .6, .70), '#e0a83c'); H.mancha(cv([(.17, .92), (.31, .82), (.35, .72), (.22, .74)], 6), '#6f5552', .6); H.mancha(bola(.14, .33, .12, .09), '#6f4a46', .6)
    B0 = cv([(.20, .43), (.34, .52), (.50, .50), (.70, .40), (.93, .345), (1.10, .37), (1.16, .30), (1.02, .235), (.76, .215), (.50, .14), (.30, .05), (.17, .10), (.12, .26)], 9)
    H.forma(B0, VERM2, .044, .034, .12, linha=(n * 1.1, TINTA))
    with H.dentro(B0):
        H.mancha(cv([(.26, .44), (.40, .49), (.62, .42), (.90, .335), (.62, .36), (.40, .40)], 6), '#ee9a72', .7)
        H.mancha(cv([(.12, .12), (.40, .14), (.80, .24), (1.2, .26), (.9, .1), (.3, -.05)], 6), '#7f1c18', .6)
        H.linha(ab([(.13, .24), (.40, .27), (.70, .295), (1.18, .315)]), [n * 2, n * 2.4, n * 1.2], TINTA, .5)
        [H.linha(ab([(X, y), (X + .03, y - .04), (X + .01, y - .085)]), n * .9, '#7f1c18', .5) for X, y in ((.40, .45), (.50, .43), (.60, .39))]
    H.forma(bola(.68, .368, .030, .020, -.3), TINTA, .070, 0, .01); H.forma(mo.fita(ab([(.155, .47), (.10, .28), (.155, .06)]), .055), OCRE2, .058, .010, .02, linha=w)
    E = cv([(.130, .540), (.185, .610), (.275, .628), (.352, .580), (.360, .540), (.305, .505), (.215, .500)], 8)
    H.forma(E, '#fbf0d2', .052, .008, .03, linha=(n * .9, TINTA)); H.mancha(bola(.280, .562, .054), '#c8761c'); H.mancha(bola(.284, .562, .029), '#0c0807')
    H.mancha(bola(.302, .584, .014), '#ffffff'); H.linha(ab([(.09, .535), (.18, .625), (.275, .648), (.365, .590)]), [n, n * 2.6, n * 2.4, n], TINTA, .5)
    H.linha(ab([(.06, .70), (.18, .775), (.30, .755), (.40, .665)]), [n, n * 4, n * 3.6, n], '#f0d08a', .5)
    H.forma(cv([(-.16, .60), (-.04, .64), (.03, .55), (.0, .42), (-.09, .38), (-.16, .46)], 6), pele, .046, .010, .02, linha=w); V = H.em(-.085, .245, 1)
    V.forma(cv([(-.02, .16), (.09, .10), (.10, -.06), (.02, -.17), (-.10, -.18), (-.03, -.10), (.0, .0), (-.06, .10)], 7), CREME, .056, .012, .03, linha=w)
    V.mancha(bola(-.01, .10, .024), VERM)
    # the pointed cap of the jaguar's coat, its band knotted, a flower that the wind has not got yet
    C = cv([(.375, .80), (.28, .98), (.10, 1.22), (-.12, 1.42), (-.22, 1.46), (-.26, 1.36), (-.36, 1.10), (-.46, .82), (-.42, .68), (-.20, .76), (.06, .86)], 9)
    H.forma(C, COURO, .040, .026, .10, linha=w)
    with H.dentro(C): manchas(H, C, (-.48, .66, .42, 1.5), .115, .046, 3); H.mancha(cv([(.36, .82), (.14, 1.16), (-.18, 1.44), (-.02, 1.12), (.12, .92)], 7), '#f2c98a', .35)
    H.risco(C, n * 1.1, TINTA); BF = ab([(-.45, .70), (-.22, .78), (.06, .85), (.375, .785)], 9); H.forma(mo.fita(BF, .115), TURQ, .060, .014, .03, linha=w)
    [joia(H, p[0], p[1], .040, .074, (CREME, VERM, OCRE), w=n * .7) for p, a in ao_longo(BF, 6)]; H.forma(bola(-.225, 1.46, .062), VERM2, .066, .014, .03, linha=w)
    return acaba(T, .6)


# ------------------------------ the lady of the moon ------------------------------
ro.FRENTES['coyol'] = [(.16, .97), (.295, .87), (.372, .75), (.392, .645), (.382, .580), (.440, .495), (.512, .408), (.502, .366), (.414, .340), (.424, .302), (.480, .266), (.462, .236), (.412, .222),
                       (.460, .198), (.452, .150), (.396, .124), (.414, .070), (.376, .002), (.255, -.032), (.08, .030), (-.07, .170)]


def _guizo(L, x, y, r, z, ln):
    """A bell of gold: its slot, its ring."""
    L.ouro(bola(x, y, r, n=30), z, .014, r * .7, linha=(ln, TINTA))
    L.forma(mo.fita([(x - r * .60, y - r * .30), (x + r * .60, y - r * .30)], r * .16), TINTA, z + .014, 0, .01); L.mancha(bola(x, y - r * .52, r * .20), TINTA)
    L.linha(ab([(x - r * .8, y + r * .20), (x, y + r * .34), (x + r * .8, y + r * .20)]), ln, '#8a5a18')


def coyolxauhqui():
    """The lady with bells on her cheeks: she is whole, and she is the whole moon; behind her at the edge of the world the sun is getting up, and she has seen it."""
    T = nova('#3d2a55', 66); T.pena = .30; T.mancha(caixa(-1, -1, 2, 2), ('#e8825a', '#2c2350', (.80, .02), .80)); mx, my, R_ = .395, .500, .330
    g = np.random.default_rng(8)
    [T.mancha(bola(*p, r, n=8), CREME, .85) for p, r in ((g.uniform((0, .30), (.8, .9)), g.uniform(.0016, .0036)) for _ in range(70)) if hypot(p[0] - mx, p[1] - my) > R_ + .02]
    [olho_solto(T, x, y, .016, .004, LN * .8) for x, y in ((.045, .600), (.215, .865), (.655, .800), (.755, .640), (.040, .300))]
    # the sun at the edge, the mountains
    for i in range(9): a = pi * (.30 + .10 * i); T.mancha(mo.poe([(.09, -.012), (.34, -.034), (.34, .034), (.09, .012)], .730, .118, a), '#ffc06a', .0)
    sx, sy = .738, .272; [T.mancha(bola(sx, sy, q, n=70), '#ff9a4a', .09) for q in np.linspace(.17, .46, 9)]
    [T.forma(mo.poe([(.104, -.018), (.158, 0), (.104, .018)], sx, sy, 2 * pi * i / 16), (OCRE2, VERM2)[i % 2], .003, .005, .01, linha=(LN * .8, TINTA)) for i in range(16)]
    T.ouro(bola(sx, sy, .112, n=70), .004, .010, .02, linha=l_); T.forma(bola(sx, sy, .096, n=60), VERM2, .008, .004, .02, linha=(LN * .8, TINTA)); T.forma(bola(sx, sy, .076, n=60), '#ffd36a', .012, .010, .05, linha=(LN * .8, TINTA))
    # the moon: her disc, the rabbit in it, its rim of shell
    T.forma(bola(mx, my, R_ + .020, n=130), '#8f86b0', .006, .006, .02, linha=l_); m = 44
    [T.forma(cv(mo.poe([(R_ - .004, -.015), (R_ + .020, -.013), (R_ + .028, 0), (R_ + .020, .013), (R_ - .004, .015)], mx, my, 2 * pi * i / m), 4), (CREME, '#cfc9dc')[i % 2], .010, .005,
            .008, linha=(LN * .7, TINTA)) for i in range(m)]
    T.forma(bola(mx, my, R_ - .006, n=120), ('#fff9e8', '#d3cfe2', (mx - .06, my + .08), .36), .014, .010, .08, linha=l_)
    for x, y, r in ((.180, .400, .040), (.225, .330, .024), (.610, .420, .034), (.590, .660, .050), (.645, .560, .022), (.170, .640, .030)):
        T.mancha(bola(x, y, r, r * .82), '#bdb6d2', .55); T.linha(np.stack([x + r * np.cos(np.linspace(.3, 2.6, 12)), y + r * .82 * np.sin(np.linspace(.3, 2.6, 12))], 1), .003, '#9d95ba')
    # her crest behind: eagle's plumes, balls of down
    k = .372; H = T.em(.440, .345, k, .04, True); n = LN / k; w = (n, TINTA)
    for i, a in enumerate(np.linspace(1.25, 3.35, 11)):
        c = ('#f4eddc', '#5b86c8', '#f4eddc', VERM2)[i % 4]
        pena(H, (-.10 + cos(a) * .30, .66 + sin(a) * .30), a, .46 + .05 * sin((a - 1.2) * 1.5), .135, c, .018 + .001 * (i % 2), .10, w, '#2c2350' if i % 2 == 0 else CREME, esc(c, .35), .76)
    # the mantle, white and night-blue, the bells along its edge; her hair down her back
    pele = '#c98a62'; f = cv([(.545, .52), (.600, .42), (.625, .30), (.610, .19), (.560, .135), (.500, .20), (.500, .36)], 8); T.forma(f, '#1d1826', .020, .024, .05, linha=l_)
    with T.dentro(f): [T.linha(ab([(.53 + d * .4, .50), (.560 + d, .34), (.545 + d, .13)]), [.001, .0035, .001], '#5e5a80', .4) for d in (-.045, -.025, -.005, .015, .035)]
    T.forma(cv([(.265, .165), (.345, .215), (.385, .275), (.400, .345), (.495, .345), (.515, .270), (.545, .215), (.600, .165)], 7), pele, .023, .014, .04, linha=l_)
    pescoco(T, (.455, .24), (.430, .40), .120, pele, .024); T.mancha(cv([(.385, .300), (.395, .345), (.440, .335), (.500, .345), (.505, .30), (.450, .285)], 6), esc(pele, .5), .30)
    M = [(.045, -.05), (.080, .07), (.165, .150), (.280, .190), (.370, .195), (.470, .200), (.580, .185), (.655, .105), (.700, .01), (.715, -.05)]; f = cv(M, 9)
    pano(T, f, '#f0ead9', ([(.23, .165), (.19, .07), (.17, -.05)], [(.33, .185), (.31, .08), (.29, -.05)], [(.60, .165), (.63, .07), (.64, -.05)], [(.51, .19), (.51, .08), (.50, -.05)]),
            .030, LN, .018, .06, .016)
    with T.dentro(f):
        for p, q, r in ((.150, .105, .026), (.115, .030, .024), (.235, .060, .024), (.600, .120, .026), (.640, .035, .024), (.215, .135, .013), (.560, .050, .024)):
            T.forma(bola(p, q, r), '#2c2350', .036, .005, .01, linha=(LN * .8, TINTA))
            T.mancha(cv([(p + r * .1, q + r * .75), (p - r * .62, q + r * .30), (p - r * .55, q - r * .45), (p + r * .1, q - r * .75), (p - r * .12, q)], 6), CREME)
        for y, c in ((.0, '#3c4f94'),):
            P = ab([(.0, y - .03), (.20, y), (.40, y + .012), (.60, y), (.80, y - .03)]); T.linha(P, .024, c); [T.mancha(bola(p[0], p[1], .0065), CREME) for p, a in ao_longo(P, 24)]
    colar(T, [(.265, .205), (.325, .140), (.420, .110), (.510, .135), (.570, .200)], .042, .046, LN, 7, ('#3c4f94', OCRE, TURQ), .034)
    [_guizo(T, p[0], p[1] - .004, .0145, .054, LN * .8) for p, a in ao_longo(ab([(.250, .160), (.320, .092), (.420, .062), (.520, .088), (.590, .158)]), 9)]
    # the shield of the moon, that she lifts between herself and the day; the day already gilds her hair
    G = T.em(.672, .078); g_ = escudo_(G, .125, .062, campo='#2c3a86', aro=CREME, franja=('#f4eddc', '#5b86c8'), comp=.062)
    with G.dentro(g_): G.forma(cv([(.030, .072), (-.030, .072), (-.075, .020), (-.070, -.040), (-.020, -.078), (.040, -.070), (-.010, -.030), (-.018, .020)], 7), '#fbf6ea', .074, .010, .02, linha=l_)
    [G.mancha(mo.poe([(cos(q) * .015 * (1 if i % 2 == 0 else .4), sin(q) * .015 * (1 if i % 2 == 0 else .4)) for i, q in enumerate(np.arange(8) * pi / 4)], a, b), '#ffe9a8') for a, b in ((.045, .030), (.062, -.020), (.030, -.050))]
    T.linha(ab([(.612, .420), (.634, .320), (.622, .215)]), [.001, .007, .002], '#ffb866', .5)
    # her face; the hair over the brow
    H.forma(cv([(.16, .98), (-.06, 1.05), (-.32, .92), (-.45, .66), (-.42, .36), (-.30, .14), (-.12, .10), (-.02, .40), (.06, .74)], 8), '#1d1826', .028, .02, .06, linha=w)
    faixa = lambda h: (h.mancha(cv([(.10, .32), (.25, .295), (.60, .315), (.60, .180), (.26, .190), (.10, .20)], 5), '#3c4f94', .0),
            h.linha(ab([(.385, .56), (.26, .47), (.10, .44), (-.12, .47)]), .030, '#8e2a2a', .3))
    ro.rosto_lado(H, 'coyol', pele, LN, .034, 'leve', '#6a4a8a', 0., 0., faixa, TINTA, .5, '#a8322e', True); ro.orelha_(H, pele, LN, .056)
    P = cv([(.165, .985), (.31, .885), (.365, .765), (.22, .80), (.08, .74), (.0, .63), (-.06, .61), (-.22, .58), (-.38, .66), (-.30, .92), (-.06, 1.05)], 8)
    H.forma(P, '#1d1826', .056, .014, .03, linha=w)
    with H.dentro(P): [H.linha(ab([(.25 - i * .015, .92 + i * .006), (.04 - i * .045, .86 - i * .012), (-.14 - i * .035, .62)]), [n * .4, n * 1.1, n * .4], '#5e5a80', .3) for i in range(6)]
    for i, (x, y) in enumerate(((.02, 1.03), (-.13, .98), (-.26, .88), (-.34, .75), (.16, .96))): H.forma(bola(x, y, .052), '#fbf6ea', .068, .016, .03, linha=(n * .8, TINTA))
    BF = ab([(-.44, .62), (-.24, .79), (.04, .845), (.335, .80)], 9); H.forma(mo.fita(BF, .085), VERM, .072, .012, .02, linha=w)
    [joia(H, p[0], p[1], .030, .082, (OCRE, CREME, TURQ), True, 1, n * .7) for p, a in ao_longo(BF, 7)]
    # the bells of her name, on the cheek, one under another
    H.linha(ab([(.165, .455), (.170, .340), (.205, .200)]), n * 1.6, '#8e2a2a'); [_guizo(H, x, y, r, .066, n * .9) for x, y, r in ((.160, .435, .056), (.165, .310, .062), (.205, .175, .056))]
    joia(H, -.060, .350, .120, .066, ('#3c4f94', CREME, OCRE), True, 1.4, n); [_guizo(H, -.060 + d, .185 - .03 * (d == 0), .040, .066, n * .8) for d in (-.075, 0, .075)]
    [H.mancha(bola(-.060 + d - .012, .185 - .03 * (d == 0) + .012, .012, n=8), '#fff3c0') for d in (-.075, 0, .075)]
    H.ouro(mo.fita(ab([(.500, .345), (.462, .315), (.492, .285)]), .036), .070, .008, .01, linha=(n * .8, TINTA))
    return acaba(T, .15)


# ------------------------------ the obsidian butterfly ------------------------------
def _lamina(L, p, a, comp, larg, z=.020, ln=LN):
    """A flake of obsidian set in an edge: black glass, one face of it lit."""
    q = np.array([(0, -.5), (.35, -.62), (.75, -.40), (1, 0), (.70, .46), (.30, .60), (0, .5)]) * [comp, larg]; f = mo.poe(q, p[0], p[1], a)
    L.forma(f, '#22222e', z, .010, .012, linha=(ln, TINTA), asp=.30)
    L.mancha(mo.poe(np.array([(.06, .10), (.32, .44), (.68, .34), (.92, .02), (.55, .10)]) * [comp, larg], p[0], p[1], a), '#a9bae6', .9)
    L.linha(mo.poe(np.array([(.05, .02), (.55, .02), (.95, 0)]) * [comp, larg], p[0], p[1], a), ln * .7, '#ffffff'); L.mancha(mo.poe(np.array([(.40, .22), (.60, .36), (.70, .20), (.54, .12)]) * [comp, larg], p[0], p[1], a), '#ffffff', .9)


def itzpapalotl():
    """The butterfly with knives for a hem: she is the night of those who died brave, and she carries every one of them; the flowers she passes over fall already cut."""
    T = nova('#d24f63', 67); T.pena = .30; x = .400; T.mancha(caixa(-1, -1, 2, 2), ('#f7a98a', '#a32a52', (x, .52), .66)); L = T.em(x, .50)
    for i in range(24): a = 2 * pi * (i + .5) / 24; T.mancha(mo.poe([(.20, -.010), (.9, -.045), (.9, .045), (.20, .010)], x, .52, a), '#ffc9a0', .22 if i % 2 else 0)
    # the wings: the hind pair, the fore pair; bands of colour, eyes that look, their hem of flakes
    for s in (-1, 1):
        P1 = [(s * .040, -.02), (s * .150, -.015), (s * .265, -.060), (s * .325, -.160), (s * .285, -.265), (s * .185, -.300), (s * .095, -.225), (s * .045, -.110)]
        P0 = [(s * .040, .055), (s * .095, .190), (s * .190, .300), (s * .305, .345), (s * .365, .300), (s * .372, .180), (s * .335, .060), (s * .235, -.015), (s * .110, -.030), (s * .040, -.02)]
        for P, c, c1, z, ey, r, n, i0, i1 in ((P1, '#e08a34', '#7a1f3c', .008, (s * .205, -.165), .058, 11, .12, .78), (P0, '#3a2352', '#f0c060', .016, (s * .272, .212), .072, 15, .24, .80)):
            f = cv(P, 9); m = len(f); C = f.mean(0); A = [f[int(m * u) % m] for u in np.linspace(i0, i1, n)]
            for p in A: d = p - C; a = atan2(d[1], d[0]); _lamina(L, p - .016 * vet(cos(a), sin(a)), a, .060, .040, z - .002)
            L.forma(f, c, z, .012, .03, linha=l_)
            with L.dentro(f):
                g = C + (f - C) * .86; L.linha(np.vstack([g, g[:1]]), .012, c1); g = C + (f - C) * .74; L.linha(np.vstack([g, g[:1]]), .004, CREME)
                for i in range(7): q = f[int(m * (i0 + (i1 - i0) * (i + .5) / 7)) % m]; L.linha(ab([(s * .045, .0), (C + q) / 2 + (0, .01), q]), [.0045, .003], TINTA)
                for u in np.linspace(i0, i1, n * 2): q = C + (f[int(m * u) % m] - C) * .935; L.mancha(bola(q[0], q[1], .0050), CREME)
            L.risco(f, *l_); joia(L, ey[0], ey[1], r, z + .006, (CREME, VERM2, OCRE), w=LN)
            L.forma(bola(ey[0], ey[1], r * .52, n=36), OCRE2, z + .014, .012, .03, linha=l_); L.mancha(bola(ey[0], ey[1], r * .27, n=24), '#0e0a10')
            L.mancha(bola(ey[0] - r * .16, ey[1] + r * .18, r * .09), '#ffffff')
    # the cut flowers that fall
    for X, y, k, a, c in ((.120, .150, .054, .5, '#f0a030'), (.690, .160, .054, -.6, '#f0a030')):
        G = T.em(X, y, k, a); f = mo.fita(ab([(0, 0), (.08, -.55), (-.06, -1.95)]), .20); G.forma(f, '#5fae6a', .010, .006, .008, linha=(LN / k, TINTA)); G.forma(mo.fita([(-.20, -1.90), (.08, -1.98)], .10), '#d8f0b0', .014, .002, .004, linha=(LN / k, TINTA))
        folha(G, (.05, -1.0), .5, .75, .22, PLUMA2, .012, .3, LN / k); cravo(T, X, y, k, a, ('#c8341f', c, '#ffd46a'), .016)
    for i, (X, y, a) in enumerate(((.045, .235), (.155, .040), (.215, .150), (.058, .045), (.600, .165), (.655, .045), (.752, .060), (.765, .235), (.590, .060)) if 0 else ((.045, .235, .4), (.170, .045, 1.9), (.205, .165, 2.7),
            (.050, .040, 1.1), (.612, .170, .8), (.655, .050, 2.2), (.755, .050, .2), (.765, .235, 1.5))):
        T.forma(cv(mo.poe([(-.016, 0), (0, .009), (.016, .004), (.018, -.004), (0, -.009)], X, y, a), 5), ('#f0a030', '#c8341f', '#ffd46a')[i % 3], .010, .005, .008, linha=(LN * .7, TINTA))
    # her body: the skirt of hearts-of-flower and bells, the closed bodice, the belt with its shell
    pele = '#8f4a3c'; ba = lambda y: .034 * sin((-.115 - y) * 9.) ; S = cv([(s * (.075 + (-.115 - y) * .30 + .02 * ((-.115 - y) / .45) ** 2) + ba(y), y) for s, ys in ((-1, (-.115, -.22, -.33, -.44, -.57)), (1, (-.57, -.44, -.33, -.22, -.115))) for y in ys], 8)
    L.forma(S, '#3a2352', .026, .016, .04, linha=l_)
    with L.dentro(S):
        for j, (y, c, c2) in enumerate(((-.235, VERM2, OCRE2), (-.345, TURQ, CREME), (-.455, VERM2, OCRE2))):
            w = .075 + (-.115 - y) * .32; b_ = ba(y); L.linha(ab([(-w - .02 + b_, y + .014), (-w * .4 + b_, y - .006), (w * .4 + b_, y + .006), (w + .02 + b_, y - .010)]), .042, c)
            [L.forma([(X - .013, y), (X, y + .018), (X + .013, y), (X, y - .018)], c2, .030, .003, .005, linha=(LN * .6, TINTA)) for X in np.linspace(-w, w, 7) + b_]
    B = cv([(-.070, -.125), (-.075, -.04), (-.105, .055), (-.060, .085), (0, .092), (.060, .085), (.105, .055), (.075, -.04), (.070, -.125)], 8); L.forma(B, VERM, .030, .018, .04, linha=l_)
    with L.dentro(B): [L.linha(ab([(-.12, y), (0, y - .016), (.12, y)]), .010, OCRE2) for y in (-.085, -.05, -.015)]
    L.forma(mo.fita(ab([(-.082, -.122), (0, -.134), (.082, -.122)]), .036), OCRE, .044, .010, .016, linha=l_); concha(L.em(0, -.128, .030), 1, .054, LN / .030)
    [joia(L, d, -.126, .0125, .052, (TURQ, CREME, VERM), w=LN * .6) for d in (-.060, -.038, .038, .060)]
    # the arms, open, her fingers closed on a flower and a knife of glass
    for s in (-1, 1):
        a = braco_(L, (s * .090, .042), (s * .185, -.048), (s * .215, .062), .066, pele, .034, s); pulseira(L, (s * .206, .018), (s * .212, .046), .056, z=.044)
        if s > 0: _lamina(L, (.219, .080), pi / 2 - .12, .150, .056, .042)
        else: cravo(T, x - .222, .50 + .134, .050, .2, ('#c8341f', '#f0a030', '#ffd46a'), .046)
        mao(L.em(s * .215, .064, .080, pi / 2 - pi * (s < 0), s < 0), 'punho', pele, LN, .050)
    colar(L, [(-.080, .092), (-.050, .045), (0, .030), (.050, .045), (.080, .092)], .026, .044, LN, 6, (TURQ, OCRE, CREME), .024)
    # the crown of plumes and the feelers, her face
    k = .228; H = L.em(0, .168, k); n = LN / k; w = (n, TINTA)
    for i, a in enumerate(np.linspace(-.95, .95, 9)):
        c = ('#3a2352', TURQ, CREME)[i % 3]
        pena(H, (sin(a) * .34, .10 + cos(a) * .34), pi / 2 - a, .42 + .10 * cos(a * 1.4), .20, c, .036 + .001 * (i % 2), 0, w, OCRE2 if i % 3 != 2 else VERM2, esc(c, .4), .72)
    for s in (-1, 1): sopro(L, [(s * .026, .290), (s * .056, .352), (s * .118, .366)], .017, OCRE2, .020, -s if 0 else (1 if s < 0 else -1), .050, 1.3)
    H.forma(cv(ro.esp([(0, .60), (.22, .57), (.39, .42), (.44, .16), (.46, -.12), (.40, -.42), (.28, -.44)]), 7), '#1b1420', .040, .016, .06, linha=w)
    pint = lambda h: (h.mancha(caixa(-.5, -.60, .5, -.385), '#1b1420'), [h.mancha(cv([(s * .40, .02), (s * .10, -.07), (s * .14, -.15), (s * .40, -.14)], 5), '#e8b84a', .95) for s in (-1, 1)])
    ro.rosto_vivo(H, k, pele, .048, LN, '#d9701c', '#b3262a', .25, 0., .45, 0., (-.3, -.3), pint, .15)
    for s in (-1, 1): joia(H, s * .44, -.13, .110, .064, (TURQ, CREME, VERM), True, 1.3, n); _lamina(H, (s * .44, -.24), -pi / 2, .30, .13, .062, n)
    BF = ab([(-.37, .29), (-.21, .42), (0, .465), (.21, .42), (.37, .29)], 9); H.forma(mo.fita(BF, .105), VERM, .078, .012, .03, linha=w); G = H.em(0, .50)
    [_lamina(G, (sin(a) * .02, -.04 + cos(a) * .02), pi / 2 - a, .34 - abs(a) * .10, .13, .086 + .001 * (a == 0), n) for a in (-.75, .75, 0)]
    [joia(H, s * d, y, .034, .092, (CREME, TURQ, OCRE), w=n * .7) for s in (-1, 1) for d, y in ((.30, .355), (.17, .435))]
    return acaba(T, .3)


# ------------------------------ the hunter of the Milky Way ------------------------------
def mixcoatl():
    """The hunter runs on the back of the cloud serpent, which is the white road across the night; the stars before him are deer, and he has never lost one."""
    T = nova('#1c2150', 68); T.pena = .30; T.mancha(caixa(-1, -1, 2, 2), ('#4557b4', '#0f1546', (.44, .56), .68)); g = np.random.default_rng(12)
    for _ in range(120): p = g.uniform((0, .02), (.8, .9)); T.mancha(bola(*p, g.uniform(.0014, .0034), n=8), (CREME, '#ffd98a', '#c9d8ff')[g.integers(3)], .9)
    # the deer of stars: a line drawn from one star to the next
    def cervo(x, y, k, g_=0.):
        G = T.em(x, y, k, g_); a, b = '#6a7ae0', '#c3ccff'
        B = cv([(.63, .80), (.50, .93), (.40, .88), (.30, .72), (.14, .62), (-.30, .64), (-.44, .74), (-.47, .60), (-.42, .46), (-.60, .30), (-.84, .10), (-.80, .04), (-.54, .20),
                (-.32, .38), (-.02, .38), (.20, .36), (.46, .46),
                (.60, .26), (.66, .28), (.58, .55), (.40, .56), (.44, .72), (.60, .73)], 5)
        G.mancha(B, a, .85); G.risco(B, .022, b, 0); G.mancha(mo.fita(ab([(-.40, .44), (-.52, .22), (-.74, -.06)]), [.10, .06, .03]), a, .5)
        G.mancha(mo.fita(ab([(.26, .40), (.42, .28), (.40, .10)]), [.09, .06, .03]), a, .5)
        for P in ([(.44, .90), (.34, 1.10), (.42, 1.32)], [(.37, 1.04), (.20, 1.12), (.14, 1.26)], [(.50, .92), (.54, 1.08), (.68, 1.20)], [(.36, 1.16), (.50, 1.20), (.56, 1.32)]):
            G.linha(ab(P), [.05, .035, .012], b, .3)
        E = [(.60, .77), (.47, .88), (.42, 1.32), (.14, 1.26), (.68, 1.20), (.30, .66), (-.28, .60), (-.45, .72), (-.82, .07), (-.74, -.06), (.63, .27), (.40, .10), (.0, .50)]
        for a_, b_ in ((0, 1), (1, 5), (5, 6), (6, 7), (6, 8), (6, 9), (5, 10), (5, 11), (5, 12)): G.linha([E[a_], E[b_]], .008, '#dfe5ff', alfa=.8)
        for i, p in enumerate(E):
            r = (.042, .030, .036)[i % 3]
            G.forma([(p[0] + cos(q) * r * (1.7 if j % 2 == 0 else .6), p[1] + sin(q) * r * (1.7 if j % 2 == 0 else .6)) for j, q in enumerate(np.arange(8) * pi / 4)], '#fff3c8', .004, .004,
                    .01, linha=None)
    cervo(.692, .368, .112, .10)
    # the serpent of cloud under his feet: white, ringed with stars, scrolls of cloud along its back, its head thrust out before him
    P = ab([(-.060, .365), (.045, .235), (.190, .165), (.340, .200), (.470, .212), (.590, .180)], 16)
    for i, (p, a) in enumerate(ao_longo(P, 12, .4)):
        t, m = vet(cos(a), sin(a)), vet(-sin(a), cos(a)); o = p + m * .056
        sopro(T, [o - t * .010, o + m * .022, o + m * .034 - t * .020], .036, ('#cdd3ee', '#a9b2de')[i % 2], .022, 1, .008, 1.3, '#ffffff')
    f = fio(P, .064, -1, 1); T.forma(f, '#f4efe2', .016, .022, .05, linha=l_)
    with T.dentro(f):
        T.mancha(fio(P, .064, -1.1, -.45), '#b9c0e4')
        for p, a in ao_longo(P, 30): m = vet(-sin(a), cos(a)); T.linha([p - m * .034, p - m * .070], .0028, '#6a74b4')
        for i, (p, a) in enumerate(ao_longo(P, 9, .3)): q = p + .012 * vet(-sin(a), cos(a)); joia(T, q[0], q[1], .0225, .032, ('#2c3580', CREME, '#ffd36a'), w=LN * .7)
        for i, (p, a) in enumerate(ao_longo(P, 9, .8)):
            q = p + .012 * vet(-sin(a), cos(a))
            T.mancha(mo.poe([(cos(b) * (.013 if j % 2 == 0 else .005), sin(b) * (.013 if j % 2 == 0 else .005)) for j, b in enumerate(np.arange(8) * pi / 4)], *q), '#2c3580')
    K = T.em(.590, .185, .185, .02); w = LN / .185
    for i, a in enumerate((1.75, 2.10, 2.45, 2.80, 3.12)):
        pena(K, (.02, .05), a, .74 - .06 * abs(i - 1), .19, ('#f4efe2', '#6f7cc8')[i % 2], .030 + .001 * i, .3, (w, TINTA), '#ffd36a', '#2c3580', .74)
    cabeca_cobra(K, '#f4efe2', '#b9c0e4', .040, LN, .55, '#6f7cc8')
    # the hunter: his body striped in red and white, the black mask of stars round his eye
    pele = '#c0714a'; lis = '#f3ead6'
    def listra(L, P, g_, z, n=4):
        for p, a in ao_longo(np.asarray(P, float), n): m = vet(-sin(a), cos(a)); T.linha([p - m * g_ * .36, p + m * g_ * .36], .010, lis)
    # behind: quiver, plumes of the back
    plumas(T.em(.300, .560), 2.2, 3.7, ((.03, .200, 7, ('#f4eddc', VERM2), TINTA, .044), (.03, .120, 5, (TURQ, OCRE), CREME, .036)), .020)
    a = perna_(T, (.375, .400), (.270, .345), (.200, .400), .088, esc(pele, .14), .028, -1, 1); listra(T, [(.255, .352), (.205, .395)], .055, .03, 3)
    listra(T, [(.355, .390), (.285, .352)], .080, .03, 3); pe(T.em(.200, .400, .095, -1.35), esc(pele, .14), VERM, z=.030); joelheira(T, (.262, .350), a, .054)
    a = braco_(T, (.395, .565), (.510, .600), (.615, .612), .062, esc(pele, .10), .030); listra(T, [(.42, .572), (.585, .610)], .048, .03, 6)
    a = perna_(T, (.410, .395), (.525, .370), (.520, .270), .096, pele, .036, -1, 1); listra(T, [(.430, .392), (.505, .374)], .086, .04, 3)
    listra(T, [(.526, .345), (.521, .285)], .058, .04, 3); pe(T.em(.520, .270, .100, .10), pele, VERM, z=.038); joelheira(T, (.527, .360), a, .058)
    # the bow, great and red, drawn to his ear
    bx, by = .640, .612
    Q = ab([(bx - .075, by + .240), (bx - .020, by + .175), (bx + .004, by + .080), (bx + .012, by), (bx + .004, by - .080), (bx - .020, by - .175), (bx - .075, by - .240)], 9)
    mx, my = .375, .632
    T.linha([Q[0], (mx, my)], .0040, CREME); T.linha([Q[-1], (mx, my)], .0040, CREME)
    # the coat: jaguar's hide over white cotton, belt
    B = cv([(.335, .575), (.385, .592), (.440, .585), (.462, .545), (.455, .475), (.462, .395), (.440, .345), (.375, .340), (.335, .375), (.342, .450), (.325, .520)], 8)
    T.forma(B, COURO, .040, .018, .05, linha=l_)
    with T.dentro(B): manchas(T, B, (.31, .33, .48, .60), .034, .0125, 5)
    T.risco(B, *l_); T.forma(mo.fita(ab([(.332, .415), (.395, .400), (.465, .415)]), .040), VERM, .052, .008, .014, linha=l_)
    [joia(T, p[0], p[1], .0135, .058, (CREME, TURQ, OCRE), w=LN * .7) for p, a in ao_longo(ab([(.332, .415), (.395, .400), (.465, .415)]), 5)]
    A_ = cv([(.405, .402), (.455, .396), (.478, .330), (.492, .262), (.470, .254), (.446, .256), (.420, .320)], 4); T.forma(A_, CREME, .050, .008, .014, linha=l_)
    with T.dentro(A_): T.linha([(.41, .300), (.51, .285)], .012, VERM2); T.linha([(.41, .325), (.51, .310)], .006, TURQ); T.linha([(.41, .272), (.51, .262)], .008, OCRE2)
    T.risco(A_, *l_)
    T.forma(mo.fita(Q, [.012, .022, .026, .030, .026, .022, .012]), VERM2, .054, .010, .012, linha=l_)
    [T.linha([p - .013 * vet(-sin(a), cos(a)), p + .013 * vet(-sin(a), cos(a))], .006, OCRE2) for p, a in ao_longo(Q, 9)]
    # the arrow, long, its head of glass
    T.forma(mo.fita([(mx, my), (.735, .628)], .0095), OCRE2, .058, .005, .006, linha=(LN * .8, TINTA)); _lamina(T, (.732, .628), 0, .060, .036, .060)
    [T.forma(cv([(mx + .008, my), (mx + .050, my + s * .003), (mx + .036, my + s * .022), (mx - .006, my + s * .020)], 4), (VERM2, CREME)[s > 0], .060, .004, .008,
            linha=(LN * .7, TINTA)) for s in (-1, 1)]
    mao(T.em(.615, .612, .078, .05), 'punho', esc(pele, .06), LN, .062)
    # his head
    k = .150; pescoco(T, (.385, .580), (.402, .640), .060, pele, .046); H = T.em(.408, .625, k, .02); n = LN / k; w = (n, TINTA)
    colar(T, [(.340, .588), (.375, .555), (.425, .550), (.462, .575)], .028, .056, LN, 5, (TURQ, OCRE, CREME), .022)
    for i, a in enumerate((1.75, 2.10, 2.45, 2.80, 3.15)):
        c = ('#f4eddc', VERM2, TURQ)[i % 3]; pena(H, (-.18 + cos(a) * .2, .70 + sin(a) * .2), a, .80 - .07 * i, .19, c, .040 + .001 * i, .35, w, TINTA if i % 3 == 0 else CREME, esc(c, .4), .74)
    cabelo(H, 'longo')
    masc = lambda h: (h.mancha(cv([(-.2, .72), (.16, .73), (.45, .70), (.45, .50), (.34, .45), (.10, .44), (-.2, .46)], 6), '#1a1624'),
            [h.mancha(bola(p, q, .022), CREME) for p, q in ((.02, .66), (.12, .69), (.38, .66), (-.03, .54), (.07, .48), (.22, .455))], h.mancha(caixa(-.3, .12, .6, .20), '#8e2a1e'))
    cara(H, pele, 'nobre', LN, .048, masc, '#e8a030', '#8e2a1e', .8); brinco(H, 1, LN, .062)
    BF = ab([(-.43, .62), (-.23, .79), (.04, .84), (.315, .78)], 9); H.forma(mo.fita(BF, .13), VERM, .064, .012, .03, linha=w)
    [joia(H, p[0], p[1], .046, .074, (CREME, TURQ, OCRE), w=n * .7) for p, a in ao_longo(BF, 5)]
    # the near arm, its elbow high, the hand at his ear
    a = braco_(T, (.350, .562), (.235, .592), (.345, .630), .070, pele, .062); listra(T, [(.330, .567), (.265, .584)], .060, .07, 3)
    listra(T, [(.262, .601), (.315, .620)], .046, .07, 2); pulseira(T, (.318, .621), (.340, .628), .052, z=.074)
    mao(T.em(.345, .630, .070, .10), 'punho', pele, LN, .070)
    return acaba(T, .6)


# ------------------------------ the ball player ------------------------------
def jogador():
    """The leap, the hip, the whole city holding its breath: the ball has left him, and the ring of stone is waiting to say yes or no."""
    T = nova('#e9dcc0', 69); T.pena = .30; T.mancha(caixa(-1, -1, 2, 2), ('#fff3d2', '#e3a35c', (.36, .44), .66)); g = np.random.default_rng(21)
    # the steps with the people, in quiet colours; banners over them
    T.mancha(caixa(-.1, .82, .9, 1.0), '#8fc4cc'); tons = ('#c79a6e', '#b98660', '#d2a87c', '#a97852'); pan = ('#d98a6a', '#9cc0b0', '#e6cf9a', '#b9a0b0', '#cfd8c8')
    for j, y in enumerate((.790, .725, .660)):
        T.mancha(caixa(-.1, y - .075, .9, y - .020), ('#d9b98a', '#cfae80', '#c5a274')[j]); T.linha([(-.1, y - .020), (.9, y - .020)], .0030, '#9a7448')
        for i in range(17):
            X = -.02 + i * .0525 + .026 * (j % 2) + g.normal(0, .003); q = y + g.normal(0, .003); c = pan[g.integers(5)]
            T.forma(cv([(X - .023, q - .030), (X - .019, q + .004), (X, q + .012), (X + .019, q + .004), (X + .023, q - .030)], 5), c, .002, .003, .01, linha=(.0022, '#8a6444'), tom=0)
            T.forma(bola(X, q + .024, .0135, .0155), tons[g.integers(4)], .003, .004, .008, linha=(.0022, '#8a6444'), tom=0)
            T.mancha(bola(X, q + .034, .0145, .0085), '#5b4038'); T.mancha(bola(X + .003, q + .021, .004, .005), '#5b3426', .8) if g.uniform() < .5 else None
            if g.uniform() < .22: T.linha([(X + .016, q), (X + .026, q + .040)], .005, tons[1])
    # the wall of the court, its stepped fret, its floor of lime
    T.forma(caixa(-.1, .205, .9, .580), '#c2503a', .004, .006, .02, linha=l_); T.forma(caixa(-.1, .548, .9, .592), CREME, .010, .010, .014, linha=l_)
    T.mancha(caixa(-.1, .205, .9, .270), '#8e2f24'); greca_(T, ab([(-.02, .236), (.82, .236)]), 11, .040, '#e9b56a', .010)
    T.mancha(caixa(-.1, -.1, .9, .204), ('#fff1d4', '#e4c390', (.3, .14), .5)); T.linha([(-.1, .204), (.9, .204)], LN, TINTA)
    for a, b, c in ((.0, .165, .8), (-.1, .100, .9)): T.linha([(a, b), (c, b)], .0030, '#c99a62')
    T.mancha(bola(.415, .075, .170, .020), '#b98a5a', .55); T.mancha([(.44, .0), (.50, .0), (.56, .204), (.52, .204)], VERM2, .8)
    # the ring of stone, a serpent cut round it, set edge-on in the wall
    R_ = T.em(.665, .640, 1); [R_.forma(bola(.0 + d, -.004, .100, .108, 0, 60), '#8f8672', .012, .010, .02, linha=l_) for d in (.026,)]
    R_.forma(bola(0, 0, .100, .108, 0, 60), '#cfc4a8', .020, .014, .03, linha=l_)
    q = np.linspace(0, 2 * pi, 60)[:-1]
    [R_.forma(cv(mo.poe([(.060, -.013), (.090, -.017), (.094, .0), (.090, .017), (.060, .013)], 0, 0, a), 4), (TURQ, VERM2)[i % 2], .032, .005, .01, linha=(LN * .7, TINTA)) for i,
            a in enumerate(np.arange(14) * 2 * pi / 14)]
    R_.forma(bola(0, 0, .050, .056, 0, 44), '#3a2418', .010, 0, .01, linha=l_); R_.mancha(bola(.010, .0, .040, .050, 0, 40), '#f0c070'); R_.linha(bola(0, 0, .050, .056, 0, 44), .009, CREME)
    # the way the ball went: three arcs; the ball
    bx, by, br = .640, .452, .068
    for i, d in enumerate((-.022, 0, .022)):
        u = vet(.6, .8); v = vet(-.8, .6); s0 = vet(bx, by) - u * (br + .012) + v * d * 1.6
        T.linha(ab([s0, s0 - u * (.050 - abs(d)) + (-.004, 0), s0 - u * (.095 - abs(d) * 1.5) + (-.014, -.002)]), [.012, .008, .001], '#fff6de', .3)
    for i in range(7):
        a = -2.2 + (i - 3) * .42
        T.linha([vet(.503, .392) + vet(cos(a + 2.2 + .9), sin(a + 2.2 + .9)) * .050, vet(.503, .392) + vet(cos(a + 2.2 + .9), sin(a + 2.2 + .9)) * .086], [.011, .003], OCRE2)
    b = bola(bx, by, br, n=60); T.forma(b, '#2b2524', .034, .030, .055, asp=.45, linha=(LN * 1.2, TINTA))
    with T.dentro(b):
        for a, n in ((.4, 5), (2.2, 5), (4.0, 5)):
            u = vet(cos(a), sin(a)); v = vet(-u[1], u[0]); c = vet(bx, by) + u * br * .55
            for i in range(n):
                d = (i - n / 2 + .5) * br * .26; w = np.linspace(-1, 1, 20); T.linha(c + np.outer(w, v) * br + np.outer(d + (1 - w * w) * br * .2, u), [.0015, .0035, .0015], '#75665f', .8)
        T.mancha(bola(bx - .024, by + .030, .020, .011, .6), '#b8a89f', .55)
    # the player, thrown along the air: hips first (all of him in a place of his own, lifted and leaning)
    C_, g_, up = vet(.36, .30), .10, vet(.040, .062); o = C_ + up - vet(C_[0] * cos(g_) - C_[1] * sin(g_), C_[0] * sin(g_) + C_[1] * cos(g_)); T0, T = T, T.em(o[0], o[1], 1, g_)
    pele = '#9a5534'
    a = perna_(T, (.395, .335), (.505, .255), (.610, .235), .098, esc(pele, .15), .020, 1, 1); pe(T.em(.610, .235, .105, .75), esc(pele, .15), TURQ, z=.022)
    joelheira(T, (.508, .252), a, .062, OCRE, (VERM2, CREME), .026)
    a = braco_(T, (.200, .335), (.270, .235), (.235, .130), .066, esc(pele, .15), .020); mao(T.em(.235, .130, .080, -1.75 - pi, True), 'aberta', esc(pele, .15), LN, .022)
    pulseira(T, (.243, .160), (.237, .138), .052, z=.030)
    a = perna_(T, (.375, .310), (.420, .165), (.520, .110), .106, pele, .030, 1, 1); pe(T.em(.520, .110, .110, .45), pele, TURQ, z=.032)
    joelheira(T, (.424, .160), a, .068, OCRE, (VERM2, CREME), .038)
    B = cv([(.150, .400), (.200, .432), (.270, .425), (.350, .398), (.425, .372), (.440, .310), (.400, .262), (.330, .270), (.250, .300), (.175, .320), (.140, .355)], 9)
    T.forma(B, '#f3ead0', .034, .020, .05, linha=l_)
    with T.dentro(B):
        [T.linha([(X - .2, .1), (X + .2, .6)], .0028, '#c4a878') for X in np.arange(-.1, .8, .030)]; [T.linha([(X + .2, .1), (X - .2, .6)], .0028, '#c4a878') for X in np.arange(-.1, .8, .030)]
    T.risco(B, *l_)
    # the guard of the hips: the great yoke of wood and hide, painted; the skirt of hide flying
    T.forma(cv([(.350, .285), (.300, .215), (.275, .150), (.325, .165), (.345, .125), (.385, .175), (.420, .160), (.425, .240), (.440, .290)], 6), COURO, .040, .010, .02, linha=l_)
    T.linha(ab([(.305, .175), (.345, .165), (.420, .195)]), .008, VERM2)
    Y = ab([(.335, .262), (.352, .330), (.392, .398)], 10); T.forma(mo.fita(Y, .088), TURQ, .046, .022, .035, linha=(LN * 1.1, TINTA))
    [T.linha(fio(Y, .044, s), .007, OCRE2) for s in (-.62, .62)]; [joia(T, p[0], p[1], .021, .070, (VERM2, CREME, OCRE), True, 1, LN * .8) for p, a in ao_longo(Y, 3)]
    # the head, turned to the ball: his hair knotted, plumes that lag behind
    k = .170; pescoco(T, (.200, .395), (.180, .470), .070, pele, .042); H = T.em(.165, .455, k, .06); n = LN / k; w = (n, TINTA)
    for i, (a, c) in enumerate(((2.35, PLUMA2), (2.70, VERM2), (3.05, PLUMA2), (3.40, OCRE))): pena(H, (-.20, 1.00), a, .70 - .06 * i, .17, c, .036 + .001 * i, .35, w, CREME, esc(c, .5), .74)
    cabelo(H, 'curto')
    [H.forma(mo.fita(ab([(-.12, 1.00), (-.28 - i * .06, 1.20 - i * .05), (-.46 - i * .08, 1.10 - i * .14)], 8), [.13, .15, .02], (0, 0)), '#1c1517', .040 + .002 * i, .010, .03,
            linha=w) for i in range(2)]
    pint = lambda h: (h.mancha(caixa(-.3, .46, .5, .64), '#e0a030'), h.mancha(caixa(-.3, .16, .6, .24), '#e0a030'))
    ro.rosto_lado(H, 'itzli', pele, LN, .044, 'fala', '#5a2f1c', 0., 0., pint, TINTA, .9); ro.orelha_(H, pele, LN, .064)
    joia(H, -.055, .345, .115, .070, (TURQ, CREME, VERM), True, 1.3, n)
    BF = ab([(-.42, .66), (-.22, .80), (.05, .87), (.315, .82)], 9); H.forma(mo.fita(BF, .115), VERM2, .070, .012, .03, linha=w); [H.mancha(bola(p[0], p[1], .026), CREME) for p, a in ao_longo(BF, 6)]
    # the near arm flung back over him for balance
    a = braco_(T, (.185, .375), (.080, .330), (.045, .440), .074, pele, .054); pulseira(T, (.052, .418), (.046, .436), .058, z=.064)
    mao(T.em(.045, .440, .085, 1.85 - pi, True), 'aberta', pele, LN, .058)
    return acaba(T0, .6)


FAZ = dict(mixcoatl=mixcoatl, coyolxauhqui=coyolxauhqui, itzpapalotl=itzpapalotl, ehecatl=ehecatl, centeotl=centeotl, jogador=jogador, quetzal=quetzal_,
           axolote=axolote, espelho=espelho)
if __name__ == '__main__': banca('asteca', FAZ)
