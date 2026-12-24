# egipcio_rostos: the four people of the Two Lands one sits down to play with — Ipi the brewer, Nefret of the perfumes, Hori the scribe whose
# mind is elsewhere, Merit who keeps the seals. Busts in the canon (the face from the side, the eye and the shoulders from the front), each its own face.
#   bash py.sh oficina/povos/egipcio_rostos.py ipi nefret hori merit [--meio | --folha]      → arte/gente/egipcio/
# Measures: the bust in squares of the canon (B, .118 m a square, its origin at the pit of the neck); the head in its own height (H: 0 the chin, 1 the crown).
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from carta import *
from egipcio_fim import acaba, MARCAS                                        # (the finish of the whole people)
from egipcio_a import f, ou, l, ct, ao_longo, pregas, braco, mao, linho, colar, faixa, folha_nova, LN, LF, LA, PREGA
from egipcio_plano import AZUL, GESSO, VERM, OURO, TURQ, OCRE, VERDE, TINTA, SANG, VERDE2, AZUL2, OCRE2, VERM2, lotus, botao, borboleta

Q = .118                                                              # (metres a square of the bust)


# ------------------------------ what every face has ------------------------------
def sombra(T, forma, cor, x, y, r, alfa=.4, ry=1., g=0.):
    """A soft tone within a shape: the blood in a cheek, the hollow under it."""
    c = T.cs[0]; c.save(); c.clipPath(T._p(forma), skia.ClipOp.kIntersect, True); c.translate(float(x), float(y)); c.rotate(g * 180 / pi); c.scale(1, ry)
    k = [int(round(float(v) * 255)) for v in hexa(cor)]; a = [skia.ColorSetARGB(int(255 * alfa * q), *k) for q in (1, .55, 0)]
    c.drawCircle(0, 0, float(r), skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(skia.Point(0, 0), float(r), a, [0, .5, 1]))); c.restore()


def olho(H, x, y, w, pele, z, iris='#5a3018', abre=1., olhar=(.10, .02), palp=.0, cauda=1., g=0., pinta=TINTA, grosso=1.):
    """An eye that is alive: the ball under its lids, the ring of the iris, the light in it, the kohl drawn out toward the ear. palp: how far the lid falls."""
    O = H.em(x, y, w, g); a = abre; esc = mix(pele, TINTA, .55)
    f(O, ct([(-.66, .02), (-.35, .34 * a), (.08, .44 * a), (.46, .26 * a), (.66, -.06), (.36, -.31 * a), (-.06, -.36 * a), (-.44, -.22 * a)], 7), pele, z, .0032, .012, None, tom=0)
    al = ct([(-.50, .03, 1), (-.24, .23 * a), (.08, .275 * a), (.36, .15 * a), (.55, -.08, 1), (.28, -.175 * a), (-.08, -.20 * a), (-.34, -.10 * a)], 7)
    f(O, al, '#f7efdd', z + .003, .0030, .010, None, tom=0)
    with O.dentro(al):
        O.mancha(ct([(-.6, .4), (.6, .4), (.56, .02 * a), (.10, .165 * a), (-.30, .10 * a)], 6), '#b9a58c', .55); O.mancha([(.44, -.3), (.62, -.3), (.62, .1), (.50, .0)], '#b5674a', .8)
        ix, iy = olhar; O.mancha(bola(ix, iy, .205), mix(iris, '#120c0a', .65)); O.mancha(bola(ix, iy, .180), (mix(iris, '#f0b060', .38), iris, (ix + .03, iy - .08), .22)); O.mancha(bola(ix, iy, .092), '#0e0908')
        O.mancha(bola(ix - .070, iy + .085, .046), '#fffaf0'); O.mancha(bola(ix + .075, iy - .085, .020), '#f3d9b0', .8)
        if palp: O.mancha(ct([(-.6, .5), (.7, .5), (.60, .06 - palp * .10), (.12, .275 * a - palp * .20), (-.30, .20 * a - palp * .12), (-.56, .04)], 6), pele)
    s = 1 - palp * .72; c = .275 * a - (palp * .20)
    topo = ab([(-1.06 * cauda, .02), (-.74, .05), (-.50, .06), (-.24, .23 * a - palp * .12), (.08, c), (.36, .15 * a - palp * .10), (.58, -.10)], 8)
    l(O, topo, np.array([.0018, .0042, .0050, .0058, .0062, .0050, .0020]) * grosso, pinta, .4)
    l(O, ab([(-1.04 * cauda, -.05), (-.60, -.03), (-.34, -.115 * a), (-.06, -.215 * a), (.28, -.19 * a), (.56, -.10)], 8), np.array([.0010, .0026, .0030, .0030, .0026, .0014]) * grosso, pinta, .4)
    l(O, ab([(-.42, .24 * a), (-.10, .385 * a + .02), (.20, .37 * a + .02), (.50, .16 * a)], 7), [.0004, .0016, .0016, .0004], esc, .5)


def orelha(H, x, y, k, pele, z, brinco=None, g=0.):
    """The ear, drawn whole: the rim, the fold, the hollow, the lobe."""
    E = H.em(x, y, k, g); esc = mix(pele, TINTA, .6)
    o = ct([(.16, .60), (.02, .98), (-.30, 1.0), (-.52, .70), (-.48, .30), (-.30, -.02), (-.14, -.26), (.06, -.24), (.14, .04), (.20, .30)], 7); f(E, o, pele, z, .0050, .012, LF)
    f(E, ct([(.05, .62), (-.06, .82), (-.26, .82), (-.38, .62), (-.34, .34), (-.18, .10), (.02, .16), (.04, .40)], 7), mix(pele, SANG, .35), z + .0005, .001, .008, None)
    l(E, ab([(.08, .56), (-.04, .80), (-.26, .82), (-.39, .60), (-.33, .28), (-.14, .05)], 7), [.0008, .0022, .0024, .0020, .0008], esc, .6)
    l(E, ab([(-.20, .66), (-.18, .44), (-.04, .34)], 6), [.0008, .0020, .0008], esc, .6); f(E, ct([(.14, .46), (.02, .42), (.0, .28), (.12, .20), (.20, .30)], 5), pele, z + .003, .003, .006, .0012)
    if brinco: brinco(E, z + .006)


def cara(H, pts, pele, z, labio, boca=(.355, .285), nar=(.392, .425), rubor=.30, idade=0., sorri=.3, meio=None):
    """The face within its outline: cheek and brow swell, the blood shows, the nostril, the two lips. boca: the corner of the mouth."""
    T = H.T; c = ct(pts, 9); p = H.p(c); esc = mix(pele, TINTA, .60); f(H, c, pele, z, .0110, .045, LN)
    at = lambda x, y: H.p([(x, y)])[0]; k = H.k
    sombra(T, p, mix(pele, '#ffd9a8', .6), *at(.24, .76), .22 * k, .32); sombra(T, p, mix(pele, '#4a1c10', .55), *at(.02, .16), .30 * k, .45, .8); sombra(T, p, mix(pele, '#3a160c', .6), *at(.36, .60), .10 * k, .35)
    sombra(T, p, '#c0432c', *at(.185, .345), .135 * k, rubor, .85); sombra(T, p, mix(pele, '#ffe0b0', .7), *at(.40, .50), .07 * k, .35, 1.8)
    sombra(T, p, mix(pele, '#ffdcae', .7), *at(.17, .425), .10 * k, .38, .55, .1); sombra(T, p, mix(pele, '#4a1a10', .5), *at(.10, .23), .15 * k, .30, .5, .5)
    bx, by = boca
    with H.dentro(c):
        l(H, ab([(nar[0] - .060, nar[1] + .012), (nar[0] - .035, nar[1] + .040), (nar[0] - .002, nar[1] + .022), (nar[0] - .012, nar[1] - .030), (nar[0] - .046, nar[1] - .030)], 6), [.0006, .0022, .0022, .0020, .0006], esc, .6)
        l(H, ab([(nar[0] + .022, nar[1] - .030), (nar[0] + .055, nar[1] - .018), (nar[0] + .080, nar[1] - .024)], 5), [.0010, .0034, .0010], SANG, .7)
        if idade:
            for P, w in (([(nar[0] - .07, nar[1] - .01), (bx - .045, by + .07), (bx - .055, by - .03)], 1.), ([(.09, .475), (.17, .432), (.27, .438)], .8), ([(-.055, .60), (-.11, .625), (-.15, .665)], .8),
                ([(-.06, .56), (-.12, .55), (-.17, .565)], .8), ([(-.055, .52), (-.10, .49), (-.14, .475)], .7), ([(.31, .80), (.19, .825), (.06, .81)], .8), ([(.30, .855), (.19, .88), (.08, .865)], .7)): l(H, ab(P, 6),
                    [.0004, .0022 * w * idade, .0006], esc, .55)
    return c, p


def boca_(H, C, cor, z, canto, s1, s2, c1, e1, d1, aberta=0.):
    """The two lips from the outline's own points: canto the corner; s1, s2 the upper lip's peak and fullest; c1 where they meet; e1, d1 the lower lip's fullest and foot."""
    x, y = canto; esc = mix(cor, TINTA, .55)
    with H.dentro(C):
        a = ct([(x, y, 1), (x + (s1[0] - x) * .45, y + (s1[1] - y) * .72), (*s1, 1), (s2[0] + .02, s2[1]), (c1[0] + .02, c1[1], 1), (x + (c1[0] - x) * .5, y + (c1[1] - y) * .5 + .010 + aberta * .3)], 7)
        f(H, a, mix(cor, TINTA, .16), z + .002, .0050, .009, None)
        b = ct([(x + .004, y - .003, 1), (x + (c1[0] - x) * .5, y + (c1[1] - y) * .5 + .004 - aberta), (c1[0] + .02, c1[1] - .004 - aberta, 1), (e1[0] + .02, e1[1]), (*d1, 1), (x + (d1[0] - x) * .45, y + (d1[1] - y) * .72)], 7)
        f(H, b, cor, z + .002, .0062, .010, None)
        H.mancha(bola((x + e1[0]) / 2 + .02, (c1[1] + d1[1]) / 2 - aberta * .3, .022, .010, -.2), mix(cor, '#fff0dc', .65), .55)
        if aberta: H.mancha(ct([(x + .01, y - .002, 1), (x + (c1[0] - x) * .5, y + (c1[1] - y) * .5 + .010 + aberta * .3), (c1[0] + .02, c1[1], 1), (c1[0] + .02, c1[1] - aberta, 1), (x + (c1[0] - x) * .5, y + (c1[1] - y) * .5 - aberta)], 6),
            '#4a1712'); H.mancha(ct([(x + .035, y + .006), (c1[0] + .02, c1[1] + .004), (c1[0] + .02, c1[1] - aberta * .5), (x + .05, y - aberta * .35)], 5), '#f6ead2')
        l(H, ab([(x - .012, y + .012), (x, y), (x + (c1[0] - x) * .5, y + (c1[1] - y) * .5 + .008 + aberta * .3), (c1[0] + .01, c1[1])], 7), [.0012, .0028, .0024, .0014], esc, .6)
    H.risco(C, LN / H.k, TINTA)


def pescoco(B, pele, x0, x1, H, a=(-.19, .20), b=(.20, .03), z=.012):
    """The neck, from under the jaw to the shoulders."""
    p, q = B_de(B, H, a), B_de(B, H, b); c = ct([(*p, 1), (p[0] - .05, (p[1] + .0) * .45), (x0, -.30), (x0 + .25, -.82), (0, -.98), (x1 - .25, -.82), (x1, -.30), (q[0] - .12, q[1] * .45), (*q, 1)], 8); f(B, c, pele, z, .0090, .035)
    with B.dentro(c): sombra(B.T, B.p(ct([(*p, 1), (x0, -.35, 1), (x1, -.35, 1), (*q, 1)], 5)), mix(pele, '#2a0f08', .7), *H.p([(.10, -.02)])[0], .16, .6, .6)


def B_de(B, H, p): q = H.p([p])[0]; return ((q[0] - B.x) / B.k, (q[1] - B.y) / B.k)


OMBROS = [(-.75, .20), (-1.70, -.10), (-2.70, -.42), (-3.20, -1.05), (-3.35, -2.2), (-3.3, -4.2, 1), (3.3, -4.2, 1), (3.35, -2.2), (3.20, -1.05), (2.70, -.42), (1.70, -.10), (.75, .20)]
def ombros(B, pano=LA, larg=1., cai=0., n=26, z=.010, prega=PREGA):
    """The shoulders from the front, in linen: its pleats gather to the neck."""
    c = ct([(p[0] * larg, p[1] - cai * abs(p[0]) * .1, *p[2:]) for p in OMBROS], 9); f(B, c, (pano, mix(pano, '#a08a64', .45), (-.6, .2), (1.6, -3.0)), z, .0110, .050)
    with B.dentro(c): pregas(B, [(-.9, .25), (0, -.2), (.9, .25)], [(-3.6 * larg, -1.2), (-2.4, -4.0), (0, -4.6), (2.4, -4.0), (3.6 * larg, -1.2)], n, .0018, prega, .5, .75)
    return c


def fundo(T, c0, c1, alvo=(.40, .52)): T.mancha(caixa(-1, -1, 2, 2), (c0, c1, alvo, .52))


# ------------------------------ Ipi, the brewer ------------------------------
def ipi():
    """Broad and merry, shaven, two chins, foam on his lip: he lifts the cup before he has even looked at his tablets."""
    T = folha_nova('#d79a3c', 31); fundo(T, '#ecc06a', '#b06a24'); P = '#a85c38'
    # the shelf of jars behind him, tone on tone
    for y0, xs in ((.555, (.045, .175, .625, .755)), (.215, (.03, .77))):
        T.forma(caixa(-.1, y0 - .022, .9, y0), '#8a4a20', .002, .002, .005, linha=(.0024, '#5a2a14'))
        for i, x in enumerate(xs):
            J = T.em(x, y0, .235); c = ct([(-.13, 1.02, 1), (-.11, .90), (-.24, .72), (-.29, .48), (-.20, .16), (-.07, 0, 1), (.07, 0, 1), (.20, .16), (.29, .48), (.24, .72), (.11, .90), (.13, 1.02, 1)], 7)
            J.forma(c, ('#c9803e', '#96501f', (-.1, .6), (.3, .3)), .003, .006, .03, linha=(.011, '#5a2a14')); J.forma(ct([(-.13, .98), (0, 1.22), (.13, .98)], 6), '#d9b479', .004, .004, .012, linha=(.010, '#5a2a14'))
            [J.linha(ab([(-.27, y), (0, y - .05), (.27, y)]), .016, '#5a2a14', .4) for y in (.62, .56)]
    B = T.em(.375, .335, Q); H = B.em(-.62, .30, 3.35, -.03); ombros(B, '#efe4cb', 1.10, -.4, 26)
    colar(B, 0, .15, [(1.35, [VERM]), (1.72, [OCRE, GESSO]), (2.08, [TURQ, TURQ, AZUL])], fy=.80, z=.020, gotas=(VERDE2, TURQ), fio=OCRE)
    # the folds of the neck, the skull, the face
    pescoco(B, P, -1.55, 1.22, H, (-.36, .28), (.28, -.02), .026)
    f(H, ct([(-.47, .44), (-.475, .22), (-.36, .02), (-.16, -.085), (.10, -.140), (.29, -.100), (.350, .0), (.20, .10), (-.10, .3)], 8), P, .030, .010, .035)
    pts = [(.14, 1.0), (.30, .90), (.375, .77), (.385, .665), (.368, .608), (.405, .560), (.475, .492), (.520, .440), (.505, .388), (.440, .366, 1), (.446, .345), (.470, .322), (.458, .302), (.424, .294, 1), (.462, .238), (.455, .205),
        (.408, .180), (.432, .120), (.418, .045), (.340, -.018), (.18, -.045), (.0, -.005), (-.13, .10), (-.23, .28), (-.42, .32), (-.52, .52), (-.50, .78), (-.34, .97), (-.10, 1.05)]
    C, p = cara(H, pts, P, .036, None, (.300, .318), (.402, .432), .50, .9)
    with H.dentro(C):                                                 # (the shaven scalp, its stubble gone grey at the side)
        sombra(T, p, '#5a4038', *H.p([(-.34, .56)])[0], .20, .55, 1.2); g = np.random.default_rng(3)
        for i in range(240): a, b = g.normal(-.32, .10), g.normal(.58, .13); H.mancha(bola(a, b, .0045), '#e0d2c0' if i % 3 else '#3a2a26', .7)
        sombra(T, p, '#ffdcae', *H.p([(-.04, .97)])[0], .10, .5, .6, .2)
    boca_(H, C, '#b2503c', .038, (.285, .330), (.446, .345), (.470, .322), (.424, .294), (.462, .238), (.408, .180), .040)
    l(H, ab([(.255, .385), (.245, .335), (.265, .290)], 5), [.0006, .0028, .0008], mix(P, TINTA, .6), .6)
    olho(H, .222, .560, .230, P, .040, '#5a3018', .82, (.12, .03), .10, .75); l(H, ab([(.03, .66), (.14, .735), (.27, .735), (.365, .675)], 7), [.0026, .0070, .0076, .0030], '#4a3a34', .4)
    orelha(H, -.075, .44, .20, P, .041)
    H.mancha(mo.fita(ab([(-.110, .085), (-.17, .19), (-.24, .285), (-.33, .312), (-.445, .318)], 8), [.030, .040, .046, .046, .040]), mix(P, '#4a1c10', .10))   # (the jaw ends at the lobe: behind it, one soft nape)
    # the foam on his lip
    for x, y, r in ((.452, .372, .024), (.478, .352, .026), (.440, .350, .022), (.415, .362, .020), (.462, .390, .016), (.395, .350, .015)): f(H, bola(x, y, r), ('#fff8e4', '#e6d3a4', (x - r * .3, y + r * .4), r * 1.3), .046, .0030, .006, .0010,
        '#8a6a3c')
    # the cup lifted, the foam over its brim
    K = B.em(1.92, -1.30, 1.36, -.06); f(B, ct([(2.62, -1.30, 1), (2.30, -2.2), (2.20, -4.6, 1), (3.55, -4.6, 1), (3.55, -2.6), (3.22, -1.10, 1)], 8), P, .046, .0095, .035)
    copo = ct([(-.52, 1.12, 1), (-.47, .60), (-.40, .16), (-.28, .0, 1), (.28, .0, 1), (.40, .16), (.47, .60), (.52, 1.12, 1)], 7); f(K, copo, ('#3f93a0', '#1f5a70', (-.2, .7), (.5, .4)), .054, .012, .035)
    with K.dentro(copo): [f(K, caixa(-.6, y, .6, y + h), c, .055, .011, .035, .0014) for y, h, c in ((.92, .07, OCRE), (.82, .05, GESSO), (.12, .07, OCRE))]
    for i, (x, y, r) in enumerate(((-.40, 1.14, .15), (-.16, 1.20, .18), (.12, 1.22, .19), (.38, 1.15, .16), (-.02, 1.38, .13), (.24, 1.36, .11), (-.28, 1.33, .10), (-.46, .98, .09), (-.49, .84, .055))):
        f(K, bola(x, y, r), ('#fffaea', '#e4cf9c', (x - r * .3, y + r * .4), r * 1.3), .057 + .0003 * i, .005, .012, .0014, '#8a6a3c')
    dedos(K, P, .062); [ou(B, mo.fita(ab([(2.24, y - .02), (2.86, y + .04), (3.62, y - .05)], 6), .13, (0, 0)), .056, .003, .008) for y in (-2.02, -2.24)]
    return acaba(T, .25, sujo=.04)


def dedos(K, pele, z, n=4, y0=.20, passo=.165, x0=.40, comp=.66):
    """A hand closed round a cup from its right: the back of it, four fingers over the cup, their nails; the thumb is behind."""
    f(K, ct([(x0 - .04, y0 - .12), (x0 + .20, y0 - .24), (x0 + .56, y0 - .16), (x0 + .66, y0 + .20), (x0 + .52, y0 + .52), (x0 + .20, y0 + .66), (x0 - .06, y0 + .60)], 7), pele, z - .002, .0070, .020)
    for i in range(n):
        y, X = y0 + i * passo, x0 - comp + .05 * abs(i - 1.6); q = mo.fita(ab([(x0 + .30, y - .03 + .02 * i), (x0 + .02, y + .035), (X + .2, y + .02), (X, y)], 7), [.17, .195, .185, .15]); f(K, q, pele, z + .0004 * i, .0050, .010, LN * .8)
        f(K, bola(X + .015, y, .055, .045), mix(pele, '#f8e6cc', .6), z + .004, .0008, .004, .0010)


# ------------------------------ Nefret, of the perfumes ------------------------------
def nefret():
    """Slender, unhurried; the lotus at her nose, her eyes half closed — she has already smelt what you hold in your hand."""
    T = folha_nova('#24584f', 32); fundo(T, '#3f8f7c', '#133a3c'); P = '#c98a52'
    for x, h, s_ in ((.075, .56, 1), (.715, .50, -1), (.175, .34, 1)):                                   # (her flasks, tone on tone)
        J = T.em(x, .30, h); c = ct([(-.10, .92, 1), (-.055, .88), (-.05, .74), (-.15, .58), (-.17, .34), (-.10, .08), (-.06, 0, 1), (.06, 0, 1), (.10, .08), (.17, .34), (.15, .58), (.05, .74), (.055, .88), (.10, .92, 1)], 7)
        J.forma(c, ('#3a7f74', '#1c4c4a', (-.1, .5), (.2, .2)), .003, .006, .03, linha=(.0024 / h, '#0f3030')); [J.linha(ab([(-.2, y), (0, y - .02), (.2, y)]), .010, '#5fae98', .3) for y in (.50, .46, .40)]
    B = T.em(.385, .300, Q); H = B.em(-.50, .72, 3.20, .03); ombros(B, '#f4ecd8', .84, .5, 24)
    W = '#1d1a24'
    # the hair behind the neck
    f(H, ct([(-.10, .9), (-.50, .80), (-.60, .30), (-.66, -.30), (-.72, -1.5, 1), (.05, -1.5, 1), (.0, -.2)], 8), W, .016, .008, .03)
    for i in range(8):                                               # (braided too, each closed in gold)
        q = ao_longo([(-.20 - i * .040, .70), (-.30 - i * .036, .10), (-.06 - i * .088, -.62), (.0 - i * .092, -1.46)], 40)
        f(H, mo.fita(q, np.linspace(.050, .088, 40), (0, 0)), (mix(W, '#4b4a68', .22), W, q[4], q[30]), .0205 + .0004 * (i % 2), .0045, .010, .0014, '#0c0a10')
        for k in range(1, 39): p, w_ = q[k], .020 + k * .00045; l(H, [(p[0] - w_, p[1] + .016), (p[0], p[1] - .010), (p[0] + w_, p[1] + .016)], .0014, '#6a6a8c', .7, alfa=.8)
        for k in (22 + i % 3 * 5,): ou(H, mo.fita([q[k] - [.042, 0], q[k] + [.042, 0]], .055, (0, 0)), .0245, .003, .006)
    pescoco(B, P, -.92, .82, H, (-.17, .22), (.19, .04), .018)
    colar(B, 0, .10, [(1.02, [TURQ]), (1.36, [OCRE, VERDE2]), (1.70, [AZUL, AZUL, GESSO]), (2.04, [VERM2, VERM2, OCRE])], fy=.84, z=.022, gotas=(AZUL2, VERDE2), fio=OURO)
    pts = [(.17, .985), (.31, .885), (.372, .765), (.382, .665), (.372, .612), (.400, .560), (.450, .490), (.502, .432), (.488, .392), (.416, .372, 1), (.418, .352), (.443, .332), (.436, .312), (.406, .300, 1), (.436, .268), (.428, .238),
        (.388, .212), (.396, .160), (.386, .080), (.335, .005), (.20, -.005), (.02, .07), (-.10, .20), (-.22, .36), (-.36, .50), (-.42, .70), (-.32, .92), (-.06, 1.02)]
    C, p = cara(H, pts, P, .030, None, (.322, .312), (.388, .424), .42)
    boca_(H, C, '#b8402f', .032, (.322, .312), (.418, .352), (.443, .332), (.406, .300), (.436, .268), (.388, .212))
    H.mancha(bola(.262, .352, .0095), '#3a1a14')
    olho(H, .220, .555, .250, P, .034, '#2f6a4a', .74, (.13, -.04), .75, 1.25, pinta='#14202e'); H.mancha(ct([(.06, .585), (.14, .650), (.24, .672), (.33, .625), (.24, .622), (.14, .600)], 6), '#2f8f7f', .60)
    l(H, ab([(.015, .665), (.12, .738), (.25, .745), (.355, .680)], 7), [.0014, .0050, .0058, .0020], '#1a1620', .4)
    # the wig: thin braids that part at the brow, each closed by a tube of gold
    A = ao_longo([(.340, .852), (.20, .800), (.09, .715), (.055, .55), (.045, .30), (.09, .02), (.16, -.30), (.20, -.62)], 22)
    D = ao_longo([(.10, 1.075), (-.26, 1.0), (-.52, .78), (-.56, .44), (-.50, .10), (-.42, -.22), (-.36, -.50), (-.33, -.72)], 22)
    capa = np.concatenate([[(.352, .86), (.30, .955), (.20, 1.04)], D, A[::-1]]); f(H, capa, W, .034, .008, .03)
    for i in range(12):
        u = (i + .5) / 12; q = A + (D - A) * u; w = np.linspace(.030, .062, 22) if i else np.linspace(.03, .058, 22); g = mo.fita(q, w, (0, 0)); f(H, g, (mix(W, '#4b4a68', .25), W, q[4], q[14]), .036 + .0004 * (i % 2), .0045, .010, .0014, '#0c0a10')
        with H.dentro(g):
            m = ao_longo(q, 40); d = np.gradient(m, axis=0); d /= np.hypot(*d.T)[:, None]
            for a_, t in zip(m, d): n_ = np.array([-t[1], t[0]]); l(H, [a_ - n_ * .035 - t * .012, a_, a_ + n_ * .035 - t * .012], .0014, '#6a6a8c', .7, alfa=.8)
        t = q[-1] - q[-2]; t /= np.hypot(*t); ou(H, mo.fita([q[-1] - t * .05, q[-1] + t * .055], .066, (0, 0)), .040, .003, .006)
    # the fillet, a bud over the brow, the open flower at her temple
    faixa(H, [(.352, .850), (.08, .905), (-.24, .850), (-.545, .640)], .060, OURO, .044, None, ouro=True)
    for i in range(9): q = H.p(ao_longo([(.30, .862), (.08, .905), (-.24, .850), (-.50, .672)], 9))[i]; T.forma(bola(*q, .0070), (VERM, TURQ)[i % 2], .049, .002, .004, linha=(.0010, TINTA))
    q = H.p([(.24, .900)])[0]; T_lotus(T, q, .135, -1.95, 'botao'); q = H.p([(-.20, .80)])[0]; T_lotus(T, q, .150, .55, 'azul', .049)
    # the lotus at her nose, held by two fingers; its scent
    m = H.p([(.775, .085)])[0]; hx = T.em(m[0], m[1], .030); F = T.em(m[0] - .008, m[1] + .075, .108, .26); F.z0 = .05
    T.linha(ab([(m[0] - .008, m[1] + .080), (m[0] + .020, m[1] + .02), (.640, .372), (.676, .296), (.690, .235)], 8), .0085, '#22503a', .3)
    T.linha(ab([(m[0] - .008, m[1] + .080), (m[0] + .020, m[1] + .02), (.640, .372), (.676, .296), (.690, .235)], 8), .0050, '#5fa06a'); lotus(F, 'azul', 9, .92)
    f(B, ct([(2.62, -.62, 1), (2.28, -1.6), (2.02, -4.0, 1), (2.96, -4.0, 1), (3.02, -1.7), (3.12, -.72, 1)], 8), P, .046, .0085, .030)
    mao(T.em(0, 0), *B.p([(2.86, -.70)])[0], 2.02, 'pena', P, .052, True, .062); [ou(B, mo.fita(ab([(2.28, y), (2.66, y + .07), (3.10, y)], 6), w, (0, 0)), .056, .003, .007) for y, w in ((-1.22, .15), (-1.44, .07))]
    for i, (dx, a) in enumerate(((0, .9), (.022, .7), (.044, .5))): P_ = ab([(m[0] - .02 + dx, m[1] + .215), (m[0] + .02 + dx, m[1] + .27), (m[0] - .02 + dx * 1.3, m[1] + .33), (m[0] + .025 + dx, m[1] + .40)], 10); T.linha(P_,
        [.001, .0045, .0038, .0008], '#f0d79a', .3, alfa=a)
    return acaba(T, .25, sujo=.04)


def T_lotus(T, q, k, g, cor, z=.047):
    L = T.em(float(q[0]), float(q[1]), k, g); L.z0 = z; botao(L, 'azul') if cor == 'botao' else lotus(L, cor, 9, 1.)


# ------------------------------ Hori, the absent-minded scribe ------------------------------
def hori():
    """Young, all nose and neck, three pens behind the ear and ink on his cheek; a butterfly has settled on a pen, and he has lost count of the points."""
    T = folha_nova('#e3d3a4', 33); fundo(T, '#f3e8c6', '#c9ac6c'); P = '#a9683e'; g = np.random.default_rng(9)
    # columns of invented marks behind him, in faint red and black, some of them blotted
    for i in range(7):
        x = .035 + i * .121; T.linha([(x - .055, 0), (x - .055, .9)], .0022, '#a5713f', .3, alfa=.7)
        for j in range(12): marca(T.em(x + .004, .85 - j * .072, .040), int(g.integers(0, 8)), '#8a4a2c' if g.random() < .2 else '#6a5638', .55)
    for x, y, r in ((.655, .80, .024), (.700, .765, .011), (.69, .83, .007)): T.mancha(bola(x, y, r, r * 1.12), '#2a2226', .75)
    B = T.em(.385, .255, Q); H = B.em(-.46, .86, 3.10, .10); ombros(B, '#f6efde', .80, .9, 18)
    pescoco(B, P, -.72, .66, H, (-.21, .36), (.17, .03), .018)
    q = H.p([(.110, -.10), (.135, -.17), (.120, -.24)]); T.linha(ab(q, 6), [.001, .003, .001], mix(P, TINTA, .6), .6)                    # (the apple of his throat)
    f(B, ct([(-.95, .32, 1), (-.62, -.30), (0, -.72), (.62, -.30), (.95, .32, 1), (1.22, .20, 1), (.80, -.62), (0, -1.10), (-.80, -.62), (-1.22, .20, 1)], 8), VERM, .022, .004, .012); f(B, bola(0, -1.12, .27, .20), TURQ, .027, .007, .012)
    l(B, [(-.2, -1.12), (.2, -1.12)], .0022, TINTA)
    pts = [(.17, .985), (.33, .885), (.402, .765), (.408, .672), (.396, .610), (.452, .560), (.535, .486), (.602, .400), (.590, .352), (.520, .340), (.436, .358, 1), (.446, .336), (.476, .314), (.462, .294), (.418, .284, 1), (.452, .236),
        (.440, .200), (.384, .176), (.388, .120), (.366, .048), (.300, .004), (.18, -.005), (.02, .07), (-.10, .20), (-.22, .36), (-.36, .48), (-.44, .68), (-.34, .92), (-.06, 1.02)]
    C, p = cara(H, pts, P, .030, None, (.320, .286), (.455, .400), .30)
    boca_(H, C, '#9c4a38', .032, (.325, .290), (.446, .336), (.476, .314), (.418, .284), (.452, .236), (.384, .176), .026)
    olho(H, .226, .560, .262, P, .034, '#4a2a16', 1.22, (.13, .10)); l(H, ab([(.02, .72), (.13, .815), (.27, .825), (.385, .745)], 7), [.0016, .0052, .0058, .0020], '#241c1a', .4)
    for x, y, r in ((.115, .372, .038), (.168, .350, .015), (.080, .328, .010), (.545, .432, .012)): H.mancha(bola(x, y, r, r * .85, .4), '#1d2238', .88)
    l(H, ab([(.12, .36), (.09, .30), (.095, .25)], 5), [.004, .003, .001], '#1d2238', .2)
    # his own hair, cropped, a tuft that never lies down
    c = ct([(.350, .862), (.25, .815), (.09, .785), (.045, .66), (.03, .52, 1), (-.055, .50), (-.10, .62), (-.20, .56), (-.235, .40), (-.36, .40), (-.485, .62), (-.44, .90), (-.26, 1.055), (-.10, 1.085),
        (.08, 1.075), (.26, 1.0)], 7); f(H, c, '#2a2020', .034, .007, .024)
    with H.dentro(c):
        for j in range(15):
            for i in range(20): x, y = -.52 + i * .050 + .025 * (j % 2), .40 + j * .052; H.forma(bola(x, y, .021, .018, .3), '#4d3c38', .0355, .0022, .004, linha=None)
    H.risco(c, LN / H.k, TINTA)
    orelha(H, -.070, .42, .235, P, .040, None, .18)
    # three pens behind the ear, one of them still wet
    for i, (a, b, cor) in enumerate((((-.36, .40), (.30, 1.13), '#d8b765'), ((-.44, .52), (.09, 1.20), '#b98a45'), ((-.30, .32), (.44, .98), '#e4cc88'))):
        R = [np.array(a), np.array(b)]; d = (R[1] - R[0]) / np.hypot(*(R[1] - R[0])); f(H, mo.fita([R[0], R[1]], .034, (0, 0)), cor, .046 + .001 * i, .0045, .008, LF)
        f(H, mo.fita([R[1] - d * .02, R[1] + d * .085], [.034, .008], (0, 0)), '#1d1a22' if i != 1 else VERM, .047 + .001 * i, .003, .006, LF)
        n = np.array([-d[1], d[0]]) * .016; [l(H, [R[0] + d * t - n, R[0] + d * t + n], .0016, '#7a5a2c', .5) for t in (.25, .28, .60)]
    orelha(H, -.070, .42, .235, P, .050, None, .18)
    q = H.p([(.515, 1.10)])[0]; L = T.em(float(q[0]), float(q[1]), .112, -.75); L.z0 = .05; borboleta(L, '#d2592f', '#f0c674')
    return acaba(T, .25, sujo=.05)


def marca(M, n, cor, alfa=.8):
    """An invented mark, one of eight: no writing of anybody."""
    P = MARCAS[n]
    for q in P: M.linha(np.array(q, float), .075, cor, .2, alfa=alfa)


# ------------------------------ Merit, keeper of the seals: the champion ------------------------------
def merit():
    """Sixty years, white-haired, dark and straight as a door-post; the seals of every door hang at her breast, one brow up: she saw that."""
    T = folha_nova('#7a2a20', 34); fundo(T, '#b5482e', '#4a1614', (.46, .55)); P = '#6a3a26'
    # behind her a sealed door: its leaves, the cord, the lump of clay with a mark pressed in it
    for x in (.02, .20, .60, .78): T.linha([(x, 0), (x, .9)], .0045, '#3a100e', .5, alfa=.6)
    for y in (.80, .22): T.forma(caixa(-.1, y, .9, y + .055), '#8a3324', .002, .004, .012, linha=(.0022, '#3a100e'))
    B = T.em(.385, .310, Q); H = B.em(-.60, .60, 3.22, .0); ombros(B, '#efe3c8', .98, -.1, 28)
    pescoco(B, P, -1.05, .95, H, (-.23, .36), (.21, .03), .018)
    q = H.p([(-.02, -.02), (.02, -.14), (.05, -.27)]); T.linha(ab(q, 6), [.001, .0032, .001], mix(P, TINTA, .6), .6); q = H.p([(.12, -.06), (.14, -.14), (.15, -.22)]); T.linha(ab(q, 6), [.001, .0024, .001], mix(P, TINTA, .6), .6)
    colar(B, 0, .12, [(1.16, ['ouro']), (1.56, [AZUL, AZUL, TURQ]), (1.96, ['ouro', VERM])], fy=.82, z=.022, gotas=('ouro',), fio=OURO)
    pts = [(.17, .985), (.315, .895), (.385, .775), (.394, .670), (.378, .612), (.415, .556), (.468, .488), (.512, .428), (.500, .378), (.436, .358, 1), (.444, .338), (.474, .318), (.462, .298), (.420, .288, 1), (.468, .246), (.460, .208),
        (.404, .184), (.438, .128), (.432, .046), (.352, -.008), (.20, -.020), (.02, .045), (-.12, .18), (-.22, .36), (-.36, .48), (-.44, .68), (-.34, .92), (-.06, 1.02)]
    C, p = cara(H, pts, P, .030, None, (.300, .292), (.394, .412), .22, 1.)
    boca_(H, C, '#7e3428', .032, (.300, .284), (.444, .338), (.474, .318), (.420, .288), (.468, .246), (.404, .184))
    olho(H, .222, .550, .240, P, .034, '#6a3c14', .88, (.16, .02), .22, 1.0); l(H, ab([(.02, .690), (.12, .800), (.25, .800), (.365, .690)], 7), [.0024, .0064, .0066, .0024], '#d8cfc2', .5)
    # the white hair, cropped close
    c = ct([(.345, .868), (.24, .815), (.09, .775), (.04, .64), (.02, .50, 1), (-.055, .50), (-.11, .60), (-.20, .52), (-.235, .36), (-.37, .38), (-.500, .62), (-.45, .92), (-.22, 1.09), (.06, 1.10), (.26, 1.0)], 7)
    f(H, c, '#cfc6ba', .034, .009, .032)
    with H.dentro(c):
        for j in range(17):
            for i in range(24): x, y = -.54 + i * .042 + .021 * (j % 2), .36 + j * .045; H.forma(bola(x, y, .0195), ('#f4eee4', '#b9ada0', (x - .006, y + .008), .024), .0355, .0028, .004, linha=(.0007 / H.k, '#8a7d72'))
    H.risco(c, LN / H.k, TINTA)
    faixa(H, [(.362, .842), (.08, .905), (-.22, .860), (-.500, .690)], .058, OURO, .041, None, ouro=True)
    orelha(H, -.070, .42, .205, P, .042, lambda E, z: (ou(E, bola(-.02, -.62, .36), z, .006, .012), E.forma(bola(-.02, -.62, .22), '#6a2018', z + .001, .002, .006, linha=(.004, TINTA)), ou(E, bola(-.02, -.62, .09), z + .003, .004, .006)))
    # the cord of the seals across her breast, and the one she lifts
    fio = ab([(-2.75, -.95), (-1.95, -1.30), (-1.0, -1.72), (0, -1.90), (1.1, -1.75), (2.2, -1.25)], 8); l(B, fio, .0062, '#5a2c18', .5); l(B, fio, .0022, OCRE2)
    for i, (x, y, c_, a) in enumerate(((-1.98, -1.62, TURQ, -.42), (-1.12, -1.98, '#e6dabd', -.30), (-.18, -2.20, AZUL, -.08), (.80, -2.12, VERM, .14))): selo(B.em(x, y, .40, a), c_, .040)
    f(B, ct([(2.40, -.92, 1), (2.10, -2.0), (1.95, -4.2, 1), (3.15, -4.2, 1), (3.10, -2.1), (2.98, -.86, 1)], 8), P, .046, .0095, .034); m = B.p([(2.70, -.98)])[0]
    selo(B.em(2.12, .62, .64, .12), '#27457f', .050, True); mao(T.em(0, 0), m[0], m[1], 1.95, 'pena', P, .056, True, .070)
    for y, w, c_ in ((-1.62, .30, OURO), (-1.90, .11, TURQ), (-2.08, .15, OURO)): q = mo.fita(ab([(2.0, y - .04), (2.58, y + .06), (3.25, y - .03)], 6), w, (0, 0)); ou(B, q, .056, .0035, .009) if c_ == OURO else f(B, q, c_, .055, .003, .007, LF)
    return acaba(T, .25, sujo=.04)


def selo(L, cor, z, aneis=False):
    """A seal: the beetle in stone set in a hoop of gold, seen from above."""
    if aneis: ou(L, mo.fita(ab([(.78 * cos(a), -.30 + .95 * sin(a)) for a in np.linspace(-pi * 1.16, pi * .16, 24)], 3), .17, (0, 0)), z - .002, .005, .010)
    ou(L, bola(0, 0, .62, .80), z, .005, .012); c = bola(0, 0, .48, .66); f(L, c, (mix(cor, '#ffffff', .25), cor, (-.1, .2), .7), z + .002, .009, .022, LF)
    e = mix(cor, TINTA, .65); l(L, ab([(-.47, .22), (0, .12), (.47, .22)], 6), .0026, e, .6); l(L, [(0, .12), (0, -.65)], .0024, e, .6); l(L, ab([(-.36, .42), (0, .34), (.36, .42)], 6), .0022, e, .6)
    [l(L, ab([(s * .06, .10), (s * .20, -.2), (s * .20, -.58)], 6), .0014, e, .5) for s in (-1, 1)]


FAZ = dict(ipi=ipi, nefret=nefret, hori=hori, merit=merit)
if __name__ == '__main__': banca('egipcio', FAZ, 'gente')
