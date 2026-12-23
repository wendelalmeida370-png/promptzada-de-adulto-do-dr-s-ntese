# egipcio_b: the beasts, the heroes and the omens of the Egyptian tablets — anubis ammit bastet esfinge bennu uraeus nilo khepri apofis carro.
# First the hand they share (the hand itself, the collar bead by bead, pleated linen, gold, light), then each picture, one function each.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from carta import *
import egipcio_plano as ep
from egipcio_plano import AZUL, GESSO, VERM, TURQ, OCRE, VERDE, AZUL2, OCRE2, VERM2, VERDE2, umbela, papiro, lotus, botao, garca, ibis

TINTA = '#241a17'
LINHO, PREGA, SOMBRA = '#f3ecda', '#b9a987', '#8a7658'                # (linen, its pleats, the deep of a fold)
NOITE, LAPIS, LAPIS2 = '#0f1a3c', '#22407f', '#3f69a8'
LN, LF = .0036, .0022                                                # (the sure line, the fine one)


# ------------------------------ the hand they share ------------------------------
def sopro(T, cor, x, y, r, alfa=.5, ry=None, g=0., meio=0., dentro=None):
    """A breath of colour that fades away from (x, y): light on a flank, the glow of a lamp. meio: how far in it stays whole."""
    a = lambda k: skia.ColorSetA(_cor(cor), int(255 * k)); c = T.cs[0]; ry = ry or r; c.save()
    if dentro is not None: c.clipPath(T._p(dentro), skia.ClipOp.kIntersect, True)
    c.translate(x, y); c.rotate(g * 180 / pi); c.scale(1, ry / r)
    sh = skia.GradientShader.MakeRadial(skia.Point(0, 0), float(r), [a(alfa), a(alfa * .98), a(alfa * .45), a(0)], [0, meio, (1 + meio) / 2, 1])
    c.drawCircle(0, 0, float(r), skia.Paint(AntiAlias=True, Shader=sh)); c.restore()


def _cor(h): return skia.Color(*(int(round(float(v) * 255)) for v in hexa(h)))


def faixa_cor(T, cores, x0, y0, x1, y1, dentro=None, alfa=1.):
    """A run of many colours along a line, over the whole sheet or within a shape. cores: [(where 0…1, colour, alpha), …]"""
    c = T.cs[0]; c.save()
    if dentro is not None: c.clipPath(T._p(dentro), skia.ClipOp.kIntersect, True)
    q = [skia.ColorSetA(_cor(k[1]), int(255 * alfa * (k[2] if len(k) > 2 else 1))) for k in cores]
    sh = skia.GradientShader.MakeLinear([skia.Point(x0, y0), skia.Point(x1, y1)], q, [k[0] for k in cores])
    c.drawRect(skia.Rect.MakeLTRB(-1, -1, 2, 2), skia.Paint(AntiAlias=True, Shader=sh)); c.restore()


def massa(L, f, cor, z, red=.006, omb=.03, linha=LN, tinta=TINTA, **k):
    """A mass of the body: rounded far in, its line round it. Gives back the tone the painter's hand took, for what swells on it."""
    L.forma(f, cor, z, red, omb, linha=linha and (linha / L.k, tinta), **k); return L.T.tom[-1]


def musculo(L, f, z, tom=0., red=.003, omb=.02):
    """A swelling under the skin: only relief, no paint."""
    L.forma(f, None, z, red, omb, tom=tom)


def traco(L, pts, w=LF, cor=TINTA, cava=.4, n=8, **k):
    """A line of the brush through points, thin at its ends."""
    L.linha(ab(pts, n), np.array([.35, 1., .8, .25]) * w / L.k, cor, cava, **k)


def fio(L, pts, w=LF, cor=TINTA, cava=.4, n=8, **k): L.linha(ab(pts, n), w / L.k, cor, cava, **k)


def mao(L, x, y, s, g, cor, z, jeito='aberta', vira=False, tinta=TINTA, unha='#e8c9a0'):
    """A hand from the wrist at (x, y), s long, along the angle g. 'aberta': flat, the fingers together, the thumb apart; 'punho': closed round a shaft
    that crosses it; 'pega': the fingertips brought together on a thin thing; 'concha': cupped upward."""
    H = L.em(x, y, s, g, vira); ln = (LF * 1.25 / H.k, tinta)
    if jeito == 'aberta':
        H.forma(cv([(.10, .16), (.26, .27), (.44, .40), (.56, .45), (.585, .39), (.48, .28), (.38, .14), (.22, .06)], 6), cor, z, .002, .02 * H.k, linha=ln)
        for k, (a, b, c_) in enumerate(((-.155, .84, .09), (-.07, .96, .095), (.02, 1.0, .10), (.11, .94, .10))):
            H.forma(mo.fita([(.34, a * .95), (.62, a * 1.0 + .02), (b, a * .82 + .02)], [.115, .108, .070]), cor, z + .0006 * (k + 1), .0022, .02 * H.k, linha=ln)
            H.mancha(bola(b - .015, a * .82 + .03, .030, .022), unha, .8)
        H.forma(cv([(-.04, .13), (.20, .18), (.42, .17), (.46, .02), (.44, -.18), (.24, -.20), (-.04, -.13)], 6), cor, z + .003, .0025, .05 * H.k)
        H.linha(ab([(.0, .135), (.20, .185), (.36, .19)]), LF / H.k, tinta); H.linha(ab([(.0, -.135), (.24, -.205), (.42, -.20)]), LF / H.k, tinta)
    elif jeito == 'punho':
        H.forma(cv([(-.05, .14), (.12, .20), (.34, .26), (.52, .20), (.60, .02), (.54, -.20), (.34, -.28), (.10, -.20), (-.05, -.13)], 6), cor, z, .003, .05 * H.k, linha=ln)
        for k, a in enumerate((.19, .065, -.06, -.18)):
            H.forma(mo.fita([(.30, a + .01), (.45, a + .005), (.60 - .035 * abs(k - 1), a)], [.120, .128, .115]), cor, z + .002, .0025, .03 * H.k, linha=ln)
        H.forma(mo.fita(ab([(.10, .17), (.24, .30), (.42, .33), (.56, .26)]), [.13, .13, .11, .085]), cor, z + .004, .0025, .03 * H.k, linha=ln)
        H.mancha(bola(.53, .275, .034, .026, -.3), unha, .8)
    elif jeito == 'pega':
        H.forma(cv([(-.05, .13), (.18, .19), (.38, .20), (.46, .10), (.44, -.08), (.28, -.20), (.10, -.18), (-.05, -.13)], 6), cor, z, .003, .05 * H.k, linha=ln)
        for k, (P, w) in enumerate((([(.30, -.14), (.44, -.20), (.50, -.08), (.42, .0)], .10), ([(.36, -.08), (.54, -.12), (.60, .02), (.52, .10)], .105), ([(.38, .02), (.58, .02), (.68, .12), (.72, .22)], .105))):
            H.forma(mo.fita(ab(P), [w, w, w * .7]), cor, z + .001 * (k + 1), .0022, .02 * H.k, linha=ln)
        H.forma(mo.fita(ab([(.10, .15), (.30, .29), (.50, .31), (.70, .27)]), [.13, .125, .105, .065]), cor, z + .005, .0025, .03 * H.k, linha=ln)
        H.mancha(bola(.665, .275, .032, .022), unha, .8)
    elif jeito == 'concha':
        for k, a in enumerate((.10, .055, .01, -.035)):
            H.forma(mo.fita(ab([(.30, -.05 + a), (.56, -.10 + a), (.80 - .03 * k, -.02 + a), (.95 - .06 * k, .12 + a)]), [.12, .11, .10, .06]), cor, z + .0008 * k, .0022, .02 * H.k, linha=ln)
        H.forma(cv([(-.05, .13), (.20, .13), (.40, .10), (.46, -.02), (.40, -.18), (.18, -.19), (-.05, -.13)], 6), cor, z + .004, .003, .05 * H.k)
        H.forma(mo.fita(ab([(.10, .10), (.26, .24), (.40, .34)]), [.13, .115, .07]), cor, z + .005, .0025, .03 * H.k, linha=ln)
        H.linha(ab([(.0, -.135), (.20, -.20), (.42, -.18)]), LF / H.k, tinta)


def braco(L, S, E, M, W, cor, z, tinta=TINTA, incha=.25):
    """An arm from the shoulder S by the elbow E to the wrist M: the upper arm full in its middle, the forearm full under the elbow. W: shoulder, wrist."""
    S, E, M = (np.array(q, float) for q in (S, E, M)); a, b = W; c = a + (b - a) * .42
    P = np.vstack([S + (E - S) * np.linspace(0, .80, 6)[:, None], E + ((S - E) * .035 + (M - E) * .035), E + (M - E) * np.linspace(.20, 1, 6)[:, None]])
    w = [a, a * (1 + incha * .3), a * (1 + incha * .4), a * (1 + incha * .1), c * 1.08, c * 1.0, c * .98, c * 1.10, c * 1.10, c * .98, b * 1.25, b * 1.06, b]
    f = mo.fita(ab(P, 5), np.interp(np.linspace(0, 1, 5 * 12 + 1), np.linspace(0, 1, 13), w)); t = massa(L, f, cor, z, .005, .022 * L.k, tinta=tinta); return f, t


def aro(L, P, a, w, esp, z, pedra=None):
    """A bracelet of gold across a limb at P, whose way is the angle a; w wide across, esp long; a row of stones in it."""
    B = L.em(P[0], P[1], 1., a); f = mo.fita(ab([(-esp * .08, -w / 2), (esp * .16, 0), (-esp * .08, w / 2)]), esp, (0, 0)); B.ouro(f, z, .0022, .007, linha=(LF / L.k, TINTA))
    if pedra:
        n = max(3, int(w / (esp * .52)))
        for i in range(n):
            y = -w / 2 + w * (i + .5) / n; B.forma(caixa(-esp * .20 + esp * .12, y - w / n * .36, esp * .20 + esp * .12, y + w / n * .36), pedra[i % len(pedra)], z + .001, .0012, .003, linha=(LF * .5 / L.k, TINTA))


def colar(L, x, y, r0, r1, z, a0=pi, a1=2 * pi, filas=(TURQ, VERM, LAPIS, OCRE, TURQ), gotas=LAPIS, ry=.92, passo=.0125, fundo=OURO):
    """The broad collar, bead by bead: rows of little tubes between threads of gold, the drops at its rim."""
    A = lambda r, a: (x + r * cos(a), y + r * ry * sin(a)); t = np.linspace(a0, a1, 40); e = (r1 - r0) / (len(filas) + .9)
    L.ouro([A(r1, a) for a in t] + [A(r0, a) for a in t[::-1]], z, .003, .012, linha=(LN * .9 / L.k, TINTA))
    for j, c in enumerate(filas):
        ra, rb = r0 + e * (j + .16), r0 + e * (j + .84); n = max(6, int((a1 - a0) * rb / passo))
        for i in range(n):
            u, v = a0 + (a1 - a0) * (i + .12) / n, a0 + (a1 - a0) * (i + .88) / n
            k = c if not isinstance(c, tuple) else c[i % len(c)]
            L.forma([A(ra, u), A(rb, u), A(rb, v), A(ra, v)], k, z + .0012 + j * .0002, .0014, .003, linha=(LF * .42 / L.k, TINTA))
    n = max(6, int((a1 - a0) * r1 / (passo * 1.25)))
    for i in range(n):
        a = a0 + (a1 - a0) * (i + .5) / n; q = L.em(*A(r1 - e * .22, a), e * 1.0, a - pi / 2)
        q.forma(cv([(-.24, -.4), (.24, -.4), (.36, .30), (0, .62), (-.36, .30)], 4), gotas if not isinstance(gotas, tuple) else gotas[i % len(gotas)], z + .002, .0018, .004, linha=(LF * .55 / q.k, TINTA))


def pregas(L, f, linhas, cor=PREGA, w=LF, fundo=SOMBRA, a=.55):
    """The pleats of the linen within its outline: each a soft shade on one side and a cut line."""
    with L.dentro(f):
        for P in linhas:
            q = ab(P, 8); L.linha(q + [w * 1.1 / L.k, 0], np.array([.5, 2.2, 2.6]) * w / L.k, fundo, alfa=a * .32); L.linha(q, np.array([.5, 1., 1.1]) * w / L.k, cor, .5, alfa=a + .3)


def entre(A, B, n):
    """n lines between the line A and the line B (each a few points)."""
    A, B = np.array(A, float), np.array(B, float); return [A + (B - A) * k for k in np.linspace(0, 1, n)]


def estrela(T, x, y, r, z=.0, g=0., cor=None):
    P = [(x + q * cos(pi / 2 + g + k * pi / 5), y + q * sin(pi / 2 + g + k * pi / 5)) for k in range(10) for q in ((r if k % 2 == 0 else r * .34),)]
    if cor: T.mancha(P, cor)
    else: T.ouro(P, z, .002, .005, linha=(r * .06, NOITE))


def escada(T, y0, y1, passo, cores=(LAPIS, VERM, VERDE, OCRE), z=.006, x0=-.02, x1=.84):
    """The ladder of coloured blocks that closes a painted wall."""
    h = y1 - y0; T.forma(caixa(x0, y0, x1, y1), TINTA, z, .001, .004); T.forma(caixa(x0, y0 + h * .10, x1, y1 - h * .10), '#e6dabd', z + .0006, .0006, .003); n = int((x1 - x0) / passo)
    for i in range(n): T.forma(caixa(x0 + (i + .10) * passo, y0 + h * .2, x0 + (i + .90) * passo, y1 - h * .2), cores[i % len(cores)], z + .0014, .0014, .005, linha=(LF * .8, TINTA))


def olho_deus(L, x, y, s, iris='#7a3a1c', branco='#f6efdc', risco=TINTA, vira=False, z=None, brilho=True):
    """The painted eye, s wide: seen from the front on a face from the side, its line of kohl drawn out toward the ear, the brow over it."""
    E = L.em(x, y, s, 0, vira); al = cv([(-.50, .02), (-.28, .20), (.02, .27), (.30, .17), (.52, -.05), (.24, -.17), (-.10, -.19), (-.34, -.10)], 6)
    if z is None: E.mancha(al, branco)
    else: E.forma(al, branco, z, .002, .02 * E.k)
    with E.dentro(al): E.mancha(bola(.07, .055, .215), iris); E.mancha(bola(.07, .055, .12), '#120c0a'); brilho and E.mancha(bola(.13, .12, .045), '#fff8e6')
    E.linha(ab([(-1.02, -.10), (-.72, -.02), (-.48, .03), (-.26, .22), (.03, .30), (.32, .19), (.56, -.06)], 8), [.10, .11, .10, .11, .10, .06], risco, .4)
    E.linha(ab([(-.56, .0), (-.32, -.13), (-.08, -.215), (.24, -.195), (.55, -.05)], 8), [.05, .07, .075, .05], risco, .4)


# ------------------------------ anubis ------------------------------
def anubis():
    """The hall of the scales, all gold and ochre: he kneels, black as the good silt, and stills with one hand the cord of the pan where the heart lies."""
    T = nova('#d9a647', 21); g = np.random.default_rng(4)
    faixa_cor(T, [(0, '#a8652b'), (.30, '#d08f3a'), (.62, '#e5b856'), (1, '#c98f3c')], 0, .05, 0, .9); sopro(T, '#ffe9a8', .52, .60, .46, .75)
    _juizes(T, g)
    faixa_cor(T, [(0, '#3a1408', .5), (.16, '#3a1408', 0), (.86, '#3a1408', 0), (1, '#3a1408', .4)], 0, 0, .8, 0)
    # the ground: a mat of reeds, the ladder under it
    T.forma(caixa(-.1, -.1, .9, .085), '#7c3a26', .002, .002, .01); escada(T, -.012, .044, .0705, z=.004)
    for i in range(60): T.linha([(i * .0142 - .01, .049), (i * .0142 - .005, .080)], .0018, '#4c2016', .4)
    T.linha([(-.1, .083), (.9, .083)], .004, OCRE2)
    _balanca(T)
    L = T.em(0, 0); PT, PT2, FIO = '#26242a', '#17161a', '#7d8091'
    sombra = lambda x, y, r, ry, g_=0: sopro(T, '#5a2f12', x, y, r, .5, ry, g_)
    sombra(.27, .088, .30, .035); sombra(.20, .44, .24, .30)
    # the far leg: the foot flat, the knee up
    pe = cv([(.395, .135), (.442, .135), (.470, .108), (.525, .093), (.552, .084), (.548, .072), (.45, .070), (.385, .072), (.380, .10)], 6)
    far = une(mo.fita(ab([(.20, .25), (.33, .315), (.445, .330)], 8), [.13, .125, .092]), mo.fita(ab([(.448, .338), (.446, .27), (.424, .19), (.415, .115)], 8), [.092, .084, .066, .046]), pe)
    t = massa(L, far, (PT, PT2, (.45, .33), (.40, .08)), .006); musculo(L, cv([(.415, .29), (.462, .27), (.452, .20), (.425, .16), (.412, .21)]), .0065, t)
    for i in range(4): traco(L, [(.505 + i * .012, .083 + .004 * (3 - i)), (.512 + i * .012, .073)], LF, FIO)
    aro(L, (.415, .132), pi / 2, .050, .016, .012)
    # the near leg folded under him: he sits on his heel
    canela = une(mo.fita(ab([(.375, .118), (.26, .116), (.135, .118)], 8), [.070, .074, .050]), cv([(.145, .145), (.105, .150), (.074, .175), (.052, .172), (.050, .130), (.062, .086), (.085, .074), (.108, .080), (.120, .096)], 6))
    t = massa(L, canela, (PT, PT2, (.2, .15), (.2, .08)), .010); [traco(L, [(.055 + i * .010, .092 - i * .004), (.064 + i * .010, .078 - i * .001)], LF, FIO) for i in range(3)]
    aro(L, (.140, .119), 0, .054, .016, .016)
    # the kilt over both thighs, its pleats running from the belt
    saia = cv([(.150, .350), (.215, .340), (.285, .350), (.335, .378), (.420, .395), (.474, .362), (.462, .292), (.430, .262), (.440, .190), (.425, .092), (.330, .086), (.240, .130), (.130, .165), (.108, .230), (.122, .300)], 7)
    massa(L, saia, (LINHO, '#d9caa4', (.30, .36), (.22, .10)), .014, .007, .035)
    pregas(L, saia, entre([(.165, .345), (.120, .26), (.130, .16)], [(.27, .345), (.33, .22), (.40, .08)], 12)); pregas(L, saia, entre([(.25, .345), (.38, .285), (.45, .25)], [(.29, .352), (.36, .385), (.47, .385)], 7))
    pregas(L, saia, entre([(.300, .285), (.318, .19), (.325, .09)], [(.432, .262), (.428, .18), (.424, .09)], 7))
    traco(L, [(.255, .325), (.34, .275), (.435, .258)], LN, TINTA, .8); L.linha(ab([(.128, .172), (.24, .137), (.332, .095), (.425, .101)]), .0065, LAPIS); L.linha(ab([(.432, .268), (.462, .298), (.466, .355)]), .0065, LAPIS)
    # the apron of gold and stones
    av = cv([(.205, .345), (.262, .345), (.300, .24), (.322, .150), (.262, .132), (.225, .22)], 6); L.ouro(av, .019, .003, .012, linha=(LN, TINTA))
    with L.dentro(av):
        for j in range(9):
            for i in range(4): x = .216 + i * .0135 + j * .0088; y = .325 - j * .0205; L.forma(caixa(x - .0052, y - .0076, x + .0052, y + .0076), (LAPIS, TURQ, VERM, TURQ)[(i + j) % 4], .021, .0014, .003, linha=(LF * .5, TINTA))
    # the breast: a corselet of scales, as the gods wear it
    tronco = cv([(.145, .345), (.130, .410), (.098, .470), (.088, .525), (.135, .552), (.235, .562), (.330, .552), (.378, .522), (.360, .462), (.318, .405), (.292, .345), (.22, .335)], 7)
    massa(L, tronco, ('#2f7f8f', '#1d5a70', (.25, .5), (.15, .35)), .015, .008, .05)
    with L.dentro(tronco):
        for j in range(13):
            for i in range(16):
                x = .085 + (i + .5 * (j % 2)) * .0195; y = .545 - j * .0165; c = (LAPIS, TURQ, OCRE, TURQ)[(j + (i % 2)) % 4]
                L.forma(cv([(x - .0098, y + .012), (x + .0098, y + .012), (x + .009, y - .003), (x, y - .012), (x - .009, y - .003)], 4), (c, mix(c, '#0f1a3c', .35), (x, y + .01), (x, y - .01)), .0155 + (13 - j) * .0001, .0018, .006, linha=(LF * .7, TINTA))
    cinto = mo.fita(ab([(.142, .352), (.215, .338), (.292, .352)]), .024, (0, 0)); L.ouro(cinto, .021, .003, .010, linha=(LN * .8, TINTA))
    for i in range(9): L.forma(bola(.153 + i * .0162, .3485 - .010 * sin(i / 8 * pi), .0052), (VERM, LAPIS)[i % 2], .0225, .0018, .004, linha=(LF * .5, TINTA))
    # the farther arm goes up to the cord
    f, t = braco(L, (.352, .512), (.424, .455), (.4605, .594), (.062, .031), PT, .012, incha=.35); aro(L, (.392, .485), -.58, .064, .020, .0185, (LAPIS, VERM, TURQ)); aro(L, (.4535, .566), 1.28, .040, .020, .0175, (TURQ, VERM))
    mao(L, .4600, .592, .098, 1.20, PT, .0185, 'aberta', False, '#6d7080', '#a9adba')
    # the nearer arm rests on the thigh with the sign of life
    f, t = braco(L, (.112, .508), (.088, .375), (.222, .352), (.066, .032), PT, .0235, incha=.35); musculo(L, cv([(.085, .50), (.135, .49), (.128, .43), (.095, .42)]), .024, t); aro(L, (.0985, .440), 1.38, .070, .021, .030, (LAPIS, VERM, TURQ)); aro(L, (.196, .355), -.17, .040, .020, .029, (TURQ, VERM))
    _vida(L.em(.292, .352, .150, -.02), .026); mao(L, .222, .352, .074, -.16, PT, .030, 'punho', False, '#6d7080', '#a9adba')
    colar(L, .236, .598, .070, .150, .0172, pi * 1.06, pi * 1.94, (TURQ, VERM, LAPIS, OCRE2, TURQ), LAPIS)
    _chacal(L.em(.262, .660, .168), .024)
    return acaba(T, .5, vario=.08, mao=.00035)


def _juizes(T, g):
    """The judges of the hall, seated one behind the other along the wall in a darker ochre, each with the feather on the knee: nobody looks at them."""
    c, d, e = '#bd8136', '#94602a', '#d9a652'
    for j, y in enumerate((.640, .420, .200)):
        T.linha([(-.05, y - .006), (.9, y - .006)], .0030, d, .4, alfa=.7)
        for i in range(6):
            J = T.em(.035 + i * .150, y, .178); w = LF * .8 / J.k
            J.forma(cv([(-.24, .0), (.27, .0), (.28, .10), (.25, .30), (.17, .37), (.02, .40), (.08, .52), (.07, .60), (-.07, .64), (-.22, .60), (-.25, .40)], 6), c, .0006, .0018, .010, linha=(w, d))
            J.forma(cv([(-.03, .62), (.07, .64), (.10, .70), (.135, .74), (.10, .77), (.11, .84), (.06, .92), (-.06, .93), (-.10, .75)], 5), e, .0010, .0014, .006, linha=(w, d))
            J.forma(cv([(.075, .90), (.03, .86), (-.02, .78), (-.01, .60), (-.09, .54), (-.20, .56), (-.19, .80), (-.12, .94), (.0, .97)], 5), d, .0014, .0014, .006)
            J.linha(ab([(.085, .655), (.115, .58), (.13, .56)]), .030, d); J.linha([(-.22, .16), (.26, .16)], w, d); J.linha([(-.23, .27), (.10, .27)], w, d)
            J.forma(cv([(.20, .36), (.225, .36), (.30, .62), (.33, .82), (.25, .90), (.16, .80), (.155, .58)], 5), '#e2b868', .0012, .0012, .005, linha=(w, d)); J.linha(ab([(.212, .38), (.23, .62), (.27, .84)]), w, d)


def _balanca(T):
    """The scales: the post of gilded wood with the feather's bearer on top, the beam level, the heart and the feather."""
    L = T.em(0, 0); X, Y = .610, .782
    L.forma([(X - .012, .08), (X + .012, .08), (X + .009, .80), (X - .009, .80)], ('#8a4a26', '#5e2d18', (X - .01, .5), (X + .012, .5)), .006, .005, .012, linha=(LN, TINTA))
    for y in np.linspace(.13, .73, 9): L.ouro(caixa(X - .0145, y - .006, X + .0145, y + .006), .010, .002, .005, linha=(LF, TINTA))
    L.ouro(cv([(X - .055, .083), (X + .055, .083), (X + .042, .104), (X + .016, .125), (X - .016, .125), (X - .042, .104)], 5), .010, .004, .012, linha=(LN, TINTA))
    L.ouro(une(mo.fita(ab([(.460, Y - .004), (.53, Y + .012), (X, Y + .016), (.69, Y + .012), (.762, Y - .004)]), [.011, .015, .020, .015, .011])), .012, .004, .008, linha=(LN, TINTA))
    for i in range(16): x = .465 + i * .0194; L.linha([(x, Y - .008), (x + .004, Y + .020)], LF, '#8a5a20', .5)
    c = L.em(X, Y + .015, .070); c.ouro(bola(0, .10, .30), .016, .004, .012, linha=(LF / c.k, TINTA)); c.forma(bola(0, .10, .16), VERM, .020, .004, .01, linha=(LF / c.k, TINTA))
    # the plummet: the word of the god is where it hangs
    T.linha([(X, Y), (X, .655)], .0024, TINTA, .3); L.ouro(cv([(X, .662), (X + .011, .640), (X + .008, .622), (X, .612), (X - .008, .622), (X - .011, .640)], 5), .012, .004, .008, linha=(LF, TINTA))
    for x, q in ((.505, 0), (.716, 1)):
        y = .455; L.ouro(bola(x, Y - .002, .009), .014, .003, .006, linha=(LF, TINTA))
        for d in (-.058, -.022, .022, .058): T.linha([(x, Y - .008), (x + d, y + .004)], .0022, '#5a2f18', .3)
        L.ouro(cv([(x - .066, y + .006), (x + .066, y + .006), (x + .046, y - .020), (x, y - .032), (x - .046, y - .020)], 5), .012, .005, .014, linha=(LN, TINTA)); L.linha([(x - .062, y + .002), (x + .062, y + .002)], .0035, '#8a5a20', .5)
        if not q:                                                     # the heart, a little jar of red stone with its two ears
            h = L.em(x + .004, y + .006, .108)
            h.forma(cv([(-.16, .74), (-.12, .66), (-.32, .58), (-.44, .40), (-.34, .16), (-.12, .02), (.12, .02), (.34, .16), (.44, .40), (.32, .58), (.12, .66), (.16, .74), (.10, .84), (-.10, .84)], 6), ('#d0452c', '#7c1c14', (-.12, .5), .55), .012, .012, .035, linha=(LN / h.k, TINTA))
            for s in (-1, 1): h.forma(mo.fita(ab([(s * .30, .56), (s * .46, .66), (s * .44, .48)]), [.09, .09, .06]), '#a52f1f', .012, .003, .01, linha=(LF / h.k, TINTA))
            h.linha(ab([(-.40, .44), (0, .36), (.40, .44)]), .035, '#7c1c14', .5); h.linha(ab([(-.12, .70), (0, .68), (.12, .70)]), .035, OCRE2, .4); sopro(T, '#ffb38a', x - .016, y + .052, .020, .8)
        else: _pluma(L.em(x - .002, y + .004, .185, -.05), .013)


def _pluma(L, z, c0='#fbf4e0', c1='#4f86a8'):
    """The feather of the truth: an ostrich plume standing, its tip bent over by its own lightness."""
    q = ab([(.0, .0), (-.01, .35), (.0, .68), (.06, .92), (.17, .97)], 9); f = cv([(-.02, .0), (.02, .0), (.055, .14), (.125, .40), (.150, .66), (.225, .80), (.265, .93), (.205, 1.04), (.09, 1.06), (-.04, .98), (-.125, .78), (-.155, .50), (-.095, .22)], 7)
    L.forma(f, (c0, '#d8e3e0', (-.05, .7), (.12, .3)), z, .004, .02 * L.k * 4, linha=(LN / L.k, TINTA))
    with L.dentro(f):
        n = 22
        for i in range(n):
            u = .10 + .88 * i / n; k = int(u * (len(q) - 1)); p = q[k]
            for s in (-1, 1): L.linha(ab([p, p + [s * .07, .045], p + [s * .17, .035 - .03 * u]]), [.004, .014, .006], c1 if i % 2 else mix(c1, c0, .45), .25)
    L.linha(q, [.034, .026, .012], '#c98f3c', .4)


def _vida(L, z):
    """The sign of life, a unit high, held by its foot's top."""
    f = une(mo.fita(cv([(0, .10), (.14, .26), (.17, .42), (0, .56), (-.17, .42), (-.14, .26)], 7)[[*range(42), 0]], .085), mo.fita([(0, .12), (0, -.42)], [.075, .13], (0, 0)), mo.fita([(-.27, .06), (0, .06), (.27, .06)], [.13, .075, .13], (0, 0)))
    L.ouro(f, z, .0035, .008, linha=(LN * .8 / L.k, TINTA))


def _chacal(L, z):
    """The head of the jackal, a unit from the skull's middle to the nose, in the striped headcloth: ears like two leaves, the eye rimmed with gold."""
    PT, LUZ_, FIO = '#26242a', '#565a6c', '#8d90a3'; ln = LN / L.k
    orelha = lambda d, c, zz: (L.forma(cv([(-.23 + d, .22), (-.27 + d, .52), (-.21 + d, .84), (-.10 + d, 1.10), (.02 + d, .86), (.09 + d, .58), (.08 + d, .26)], 7), c, zz, .005, .02, linha=(ln, '#0e0d10')),
                               L.forma(cv([(-.14 + d, .28), (-.17 + d, .55), (-.13 + d, .80), (-.09 + d, .96), (-.02 + d, .78), (.025 + d, .56), (.02 + d, .30)], 7), '#8f5a44' if zz > z else '#6a4234', zz + .002, -.003, .012, linha=(LF / L.k, '#0e0d10')))
    orelha(.23, mix(PT, '#0e0d10', .3), z - .004)
    # the headcloth: over the skull, down the back, one lappet over the breast
    tras = cv([(.12, .30), (-.06, .43), (-.28, .38), (-.44, .16), (-.50, -.20), (-.60, -.56), (-.66, -.90), (-.30, -.98), (-.10, -.60), (.10, -.2)], 7)
    L.forma(tras, LAPIS, z, .010, .035, linha=(ln, TINTA)); cor_ = OURO
    def listras(f, A, B, n):
        with L.dentro(f):
            for i, P in enumerate(entre(A, B, n)): q = mo.fita(ab(P, 7), (np.linalg.norm(np.array(B[1]) - A[1]) / n) * .52, (0, 0)); L.ouro(q, z + .0030, .008, .035, linha=(LF * .6 / L.k, TINTA))
    listras(tras, [(.22, .36), (-.05, .44), (-.34, .45)], [(.02, -1.02), (-.35, -.94), (-.75, -.98)], 15)
    frente = cv([(.10, .28), (-.10, .24), (-.17, .0), (-.10, -.35), (-.13, -.70), (-.12, -1.02), (.06, -1.06), (.25, -1.00), (.30, -.72), (.25, -.42), (.16, -.20), (.15, .05)], 7)
    L.forma(frente, LAPIS, z + .006, .008, .03, linha=(ln, TINTA))
    with L.dentro(frente):
        for i in range(17): y = .26 - i * .080; L.ouro(mo.fita(ab([(-.24, y - .015), (.03, y + .028), (.36, y - .015)], 6), .036, (0, 0)), z + .0078, .006, .03, linha=(LF * .6 / L.k, TINTA))
    L.ouro(mo.fita(ab([(-.125, -.93), (.06, -.965), (.265, -.92)]), .075, (0, 0)), z + .0145, .002, .01, linha=(LF / L.k, TINTA))
    # the head
    hd = cv([(-.16, .16), (-.06, .31), (.10, .345), (.25, .30), (.36, .225), (.50, .165), (.70, .118), (.88, .088), (.975, .075), (1.025, .035), (1.015, -.010), (.965, -.030), (.955, -.050), (.93, -.085), (.86, -.118), (.70, -.150), (.52, -.190), (.36, -.265), (.20, -.33), (.06, -.31), (-.08, -.16)], 7)
    L.forma(hd, (PT, '#1a191d', (.3, .3), (.3, -.3)), z + .013, .012, .045, linha=(ln, '#0e0d10'))
    t = L.T.tom[-1]; T = L.T; w = lambda x, y: L.p([(x, y)])[0]
    for x, y, r, ry, a in ((.62, .115, .34, .07, -.25), (.12, .25, .20, .08, 0.), (.22, -.12, .22, .10, .3)): p = w(x, y); sopro(T, LUZ_, p[0], p[1], r * L.k, .75, ry * L.k, a, dentro=L.p(hd))
    traco(L, [(.10, -.02), (.20, -.12), (.33, -.16)], LF, '#4a4c5a', .3)
    orelha(.0, PT, z + .012)
    fio(L, [(.965, -.036), (.80, -.058), (.62, -.078), (.48, -.095), (.415, -.075)], LF * 1.1, FIO, .8); L.mancha(cv([(.955, .078), (1.02, .040), (1.005, .0), (.955, .010), (.93, .05)], 5), '#0b0a0c'); L.mancha(bola(.972, .040, .017, .010), '#5a5d6c')
    for i, (x, y) in enumerate(((.80, .0), (.74, -.012), (.77, .028), (.70, .022), (.67, -.02))): L.mancha(bola(x, y, .0085), '#6d7080')
    # the eye, from the front, ringed with gold leaf
    E = (.315, .118); L.ouro(cv([(E[0] - .30, E[1] + .02), (E[0] - .13, E[1] + .055), (E[0] - .02, E[1] + .105), (E[0] + .10, E[1] + .055), (E[0] + .165, E[1] - .045), (E[0] + .06, E[1] - .070), (E[0] - .06, E[1] - .070), (E[0] - .15, E[1] - .025)], 7), z + .024, .0015, .008, linha=(LF * .8 / L.k, '#0e0d10'))
    olho_deus(L, E[0], E[1], .185, '#b5531f', '#fbf3de', '#0b0a0c')
    traco(L, [(E[0] - .20, E[1] + .115), (E[0] - .02, E[1] + .165), (E[0] + .14, E[1] + .105)], LN, FIO, .5)


FAZ = dict(anubis=anubis)

if __name__ == '__main__': banca('egipcio', FAZ)
