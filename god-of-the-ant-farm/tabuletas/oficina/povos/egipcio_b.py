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


def monte(L, x, y, r, h=.003, ry=None, g=0.):
    """A swelling with no edge at all — a cheek, a muscle, a hollow (h < 0): it lifts only the shape that is uppermost there now."""
    T = L if isinstance(L, Tela) else L.T; k = 1. if T is L else L.k; p = np.array([x, y]) if T is L else L.p([(x, y)])[0]; ry = ry or r; g = g if T is L else (-g if L.v else g) + L.g
    T.__dict__.setdefault('montes', []).append((p[0], p[1], r * k, ry * k, g, h, len(T.niv) - 1))


def _alisa(F, i, niv, red, omb):
    """The dome of a mass drawn anew without the creases its outline leaves in it (the engine rounds by the distance to the nearest edge)."""
    m = F.ids == i; ys, xs = np.where(m.any(1))[0], np.where(m.any(0))[0]
    if len(ys) < 4 or len(xs) < 4: return
    q = (slice(max(0, ys[0] - 2), ys[-1] + 3), slice(max(0, xs[0] - 2), xs[-1] + 3)); m = m[q]; d = nd.distance_transform_edt(np.pad(m, 1), sampling=(1 / F.py, 1 / F.px))[1:-1, 1:-1]
    s = red * np.sqrt(np.maximum(1 - (1 - np.clip(d / omb, 0, 1)) ** 2, 0)); e = min(omb, d.max()) * F.px * .30; w = nd.gaussian_filter(m.astype(np.float32), e)
    b = nd.gaussian_filter((s * m).astype(np.float32), e) / np.maximum(w, 1e-3)
    k = np.clip(d / (omb * .55), 0, 1); F.z[q] += np.where(m, (b - s) * k, 0)


def acaba(T, anos=1., vario=.10, corte=.0013, mao=.0005, **k):
    """The bench's own finish, after the masses are made smooth and the swellings raised."""
    F = T.folha(vario=vario, mao=mao, corte=corte)
    for i in getattr(T, 'macios', []): _alisa(F, i, T.niv[i], T.red[i], T.omb[i])
    X = (np.arange(F.nx) + .5) / F.px; Y = F.h - (np.arange(F.ny) + .5) / F.py
    for x, y, r, ry, g, h, i in getattr(T, 'montes', []):
        R = 2.4 * max(r, ry); a = np.where(abs(X - x) < R)[0]; b = np.where(abs(Y - y) < R)[0]
        if not len(a) or not len(b): continue
        q = (slice(b[0], b[-1] + 1), slice(a[0], a[-1] + 1)); dx, dy = X[q[1]][None] - x, Y[q[0]][:, None] - y
        u, v = (dx * cos(g) + dy * sin(g)) / r, (dy * cos(g) - dx * sin(g)) / ry; F.z[q] += np.where(F.ids[q] == i, h * np.exp(-1.6 * (u * u + v * v)), 0)
    return _acaba(F, anos, **k)


def _grava(q, base, q_cor=84, q_rel=86):
    """The three files, never over what a page may carry: the relief gives way first, then the colour, a step at a time."""
    for c, r in ((q_cor, q_rel), (82, 83), (80, 80), (77, 77), (74, 74)):
        b = _grava0(q, base, c, r)
        if b <= 228 * 1024: break
    return b


import carta
_acaba, _grava0 = carta.acaba, carta.grava; carta.grava = _grava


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
    L.forma(f, cor, z, red, omb, linha=linha and (linha / L.k, tinta), **k); macio(L.T); return L.T.tom[-1]


def macio(T): T.__dict__.setdefault('macios', []).append(len(T.niv) - 1)   # (the last shape is to be a smooth mass)


def musculo(L, f, z, tom=0., red=.003, omb=.02):
    """A swelling under the skin: only relief, no paint."""
    p = np.asarray(f if not isinstance(f, skia.Path) else [(q.x(), q.y()) for q in f.getPoints(f.countPoints())]); a, b = p.min(0), p.max(0)
    c, d = (a + b) / 2, (b - a) / 2; monte(L, c[0], c[1], d[0] * .95, red * .32, d[1] * .95)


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
        for k, (P, w) in enumerate((([(.30, -.14), (.44, -.20), (.50, -.08), (.42, .0)], .10), ([(.36, -.08), (.54, -.12), (.60, .02), (.52, .10)], .105),
                ([(.38, .02), (.58, .02), (.68, .12), (.72, .22)], .105))):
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
            y = -w / 2 + w * (i + .5) / n
            B.forma(caixa(-esp * .20 + esp * .12, y - w / n * .36, esp * .20 + esp * .12, y + w / n * .36), pedra[i % len(pedra)], z + .001, .0012, .003, linha=(LF * .5 / L.k, TINTA))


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
        q.forma(cv([(-.24, -.4), (.24, -.4), (.36, .30), (0, .62), (-.36, .30)], 4), gotas if not isinstance(gotas, tuple) else gotas[i % len(gotas)], z + .002, .0018, .004,
                linha=(LF * .55 / q.k, TINTA))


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
    canela = une(mo.fita(ab([(.375, .118), (.26, .116), (.135, .118)], 8), [.070, .074, .050]),
            cv([(.145, .145), (.105, .150), (.074, .175), (.052, .172), (.050, .130), (.062, .086), (.085, .074), (.108, .080), (.120, .096)], 6))
    t = massa(L, canela, (PT, PT2, (.2, .15), (.2, .08)), .010); [traco(L, [(.055 + i * .010, .092 - i * .004), (.064 + i * .010, .078 - i * .001)], LF, FIO) for i in range(3)]
    aro(L, (.140, .119), 0, .054, .016, .016)
    # the kilt over both thighs, its pleats running from the belt
    saia = cv([(.150, .350), (.215, .340), (.285, .350), (.335, .378), (.420, .395), (.474, .362), (.462, .292), (.430, .262), (.440, .190), (.425, .092), (.330, .086),
            (.240, .130), (.130, .165), (.108, .230), (.122, .300)], 7)
    massa(L, saia, (LINHO, '#d9caa4', (.30, .36), (.22, .10)), .014, .007, .035)
    pregas(L, saia, entre([(.165, .345), (.120, .26), (.130, .16)], [(.27, .345), (.33, .22), (.40, .08)], 12))
    pregas(L, saia, entre([(.25, .345), (.38, .285), (.45, .25)], [(.29, .352), (.36, .385), (.47, .385)], 7))
    pregas(L, saia, entre([(.300, .285), (.318, .19), (.325, .09)], [(.432, .262), (.428, .18), (.424, .09)], 7))
    traco(L, [(.255, .325), (.34, .275), (.435, .258)], LN, TINTA, .8); L.linha(ab([(.128, .172), (.24, .137), (.332, .095), (.425, .101)]), .0065, LAPIS)
    L.linha(ab([(.432, .268), (.462, .298), (.466, .355)]), .0065, LAPIS)
    # the apron of gold and stones
    av = cv([(.205, .345), (.262, .345), (.300, .24), (.322, .150), (.262, .132), (.225, .22)], 6); L.ouro(av, .019, .003, .012, linha=(LN, TINTA))
    with L.dentro(av):
        for j in range(9):
            for i in range(4): x = .216 + i * .0135 + j * .0088; y = .325 - j * .0205; L.forma(caixa(x - .0052, y - .0076, x + .0052, y + .0076),
                    (LAPIS, TURQ, VERM, TURQ)[(i + j) % 4], .021, .0014, .003, linha=(LF * .5, TINTA))
    # the breast: a corselet of scales, as the gods wear it
    tronco = cv([(.145, .345), (.130, .410), (.098, .470), (.088, .525), (.135, .552), (.235, .562), (.330, .552), (.378, .522), (.360, .462), (.318, .405), (.292, .345), (.22, .335)], 7)
    massa(L, tronco, ('#2f7f8f', '#1d5a70', (.25, .5), (.15, .35)), .015, .008, .05)
    with L.dentro(tronco):
        for j in range(13):
            for i in range(16):
                x = .085 + (i + .5 * (j % 2)) * .0195; y = .545 - j * .0165; c = (LAPIS, TURQ, OCRE, TURQ)[(j + (i % 2)) % 4]
                L.forma(cv([(x - .0098, y + .012), (x + .0098, y + .012), (x + .009, y - .003), (x, y - .012), (x - .009, y - .003)], 4),
                        (c, mix(c, '#0f1a3c', .35), (x, y + .01), (x, y - .01)), .0155 + (13 - j) * .0001, .0018, .006, linha=(LF * .7, TINTA))
    cinto = mo.fita(ab([(.142, .352), (.215, .338), (.292, .352)]), .024, (0, 0)); L.ouro(cinto, .021, .003, .010, linha=(LN * .8, TINTA))
    for i in range(9): L.forma(bola(.153 + i * .0162, .3485 - .010 * sin(i / 8 * pi), .0052), (VERM, LAPIS)[i % 2], .0225, .0018, .004, linha=(LF * .5, TINTA))
    # the farther arm goes up to the cord
    f, t = braco(L, (.352, .512), (.424, .455), (.4605, .594), (.062, .031), PT, .012, incha=.35); aro(L, (.392, .485), -.58, .064, .020, .0185, (LAPIS, VERM, TURQ))
    aro(L, (.4535, .566), 1.28, .040, .020, .0175, (TURQ, VERM))
    mao(L, .4600, .592, .098, 1.20, PT, .0185, 'aberta', False, '#6d7080', '#a9adba')
    # the nearer arm rests on the thigh with the sign of life
    f, t = braco(L, (.112, .508), (.088, .375), (.222, .352), (.066, .032), PT, .0235, incha=.35)
    musculo(L, cv([(.085, .50), (.135, .49), (.128, .43), (.095, .42)]), .024, t); aro(L, (.0985, .440), 1.38, .070, .021, .030, (LAPIS, VERM, TURQ))
    aro(L, (.196, .355), -.17, .040, .020, .029, (TURQ, VERM))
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
            J.forma(cv([(.20, .36), (.225, .36), (.30, .62), (.33, .82), (.25, .90), (.16, .80), (.155, .58)], 5), '#e2b868', .0012, .0012, .005, linha=(w, d))
            J.linha(ab([(.212, .38), (.23, .62), (.27, .84)]), w, d)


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
        L.ouro(cv([(x - .066, y + .006), (x + .066, y + .006), (x + .046, y - .020), (x, y - .032), (x - .046, y - .020)], 5), .012, .005, .014, linha=(LN, TINTA))
        L.linha([(x - .062, y + .002), (x + .062, y + .002)], .0035, '#8a5a20', .5)
        if not q:                                                     # the heart, a little jar of red stone with its two ears
            _coracao(T, x + .004, y + .006, .108, .012)
        else: _pluma(L.em(x - .002, y + .004, .185, -.05), .013)


def _pluma(L, z, c0='#fbf4e0', c1='#4f86a8'):
    """The feather of the truth: an ostrich plume standing, its tip bent over by its own lightness."""
    q = ab([(.0, .0), (-.01, .35), (.0, .68), (.06, .92), (.17, .97)], 9)
    f = cv([(-.02, .0), (.02, .0), (.055, .14), (.125, .40), (.150, .66), (.225, .80), (.265, .93), (.205, 1.04), (.09, 1.06), (-.04, .98), (-.125, .78), (-.155, .50), (-.095, .22)], 7)
    L.forma(f, (c0, '#d8e3e0', (-.05, .7), (.12, .3)), z, .004, .02 * L.k * 4, linha=(LN / L.k, TINTA))
    with L.dentro(f):
        n = 22
        for i in range(n):
            u = .10 + .88 * i / n; k = int(u * (len(q) - 1)); p = q[k]
            for s in (-1, 1): L.linha(ab([p, p + [s * .07, .045], p + [s * .17, .035 - .03 * u]]), [.004, .014, .006], c1 if i % 2 else mix(c1, c0, .45), .25)
    L.linha(q, [.034, .026, .012], '#c98f3c', .4)


def _vida(L, z):
    """The sign of life, a unit high, held by its foot's top."""
    f = une(mo.fita(cv([(0, .10), (.14, .26), (.17, .42), (0, .56), (-.17, .42), (-.14, .26)], 7)[[*range(42), 0]], .085), mo.fita([(0, .12), (0, -.42)], [.075, .13], (0, 0)),
            mo.fita([(-.27, .06), (0, .06), (.27, .06)], [.13, .075, .13], (0, 0)))
    L.ouro(f, z, .0035, .008, linha=(LN * .8 / L.k, TINTA))


def _chacal(L, z):
    """The head of the jackal, a unit from the skull's middle to the nose, in the striped headcloth: ears like two leaves, the eye rimmed with gold."""
    PT, LUZ_, FIO = '#26242a', '#565a6c', '#8d90a3'; ln = LN / L.k
    orelha = lambda d, c, zz: (L.forma(cv([(-.23 + d, .22), (-.27 + d, .52), (-.21 + d, .84), (-.10 + d, 1.10), (.02 + d, .86), (.09 + d, .58), (.08 + d, .26)], 7), c, zz, .005, .02, linha=(ln, '#0e0d10')),
                               L.forma(cv([(-.14 + d, .28), (-.17 + d, .55), (-.13 + d, .80), (-.09 + d, .96), (-.02 + d, .78), (.025 + d, .56), (.02 + d, .30)], 7),
                                       '#8f5a44' if zz > z else '#6a4234', zz + .002, -.003, .012, linha=(LF / L.k, '#0e0d10')))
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
    hd = cv([(-.16, .16), (-.06, .31), (.10, .345), (.25, .30), (.36, .225), (.50, .165), (.70, .118), (.88, .088), (.975, .075), (1.025, .035), (1.015, -.010), (.965, -.030),
            (.955, -.050), (.93, -.085), (.86, -.118), (.70, -.150), (.52, -.190), (.36, -.265), (.20, -.33), (.06, -.31), (-.08, -.16)], 7)
    L.forma(hd, (PT, '#1a191d', (.3, .3), (.3, -.3)), z + .013, .012, .045, linha=(ln, '#0e0d10'))
    t = L.T.tom[-1]; T = L.T; w = lambda x, y: L.p([(x, y)])[0]
    for x, y, r, ry, a in ((.62, .115, .34, .07, -.25), (.12, .25, .20, .08, 0.), (.22, -.12, .22, .10, .3)): p = w(x, y); sopro(T, LUZ_, p[0], p[1], r * L.k, .75, ry * L.k, a, dentro=L.p(hd))
    traco(L, [(.10, -.02), (.20, -.12), (.33, -.16)], LF, '#4a4c5a', .3)
    orelha(.0, PT, z + .012)
    fio(L, [(.965, -.036), (.80, -.058), (.62, -.078), (.48, -.095), (.415, -.075)], LF * 1.1, FIO, .8)
    L.mancha(cv([(.955, .078), (1.02, .040), (1.005, .0), (.955, .010), (.93, .05)], 5), '#0b0a0c'); L.mancha(bola(.972, .040, .017, .010), '#5a5d6c')
    for i, (x, y) in enumerate(((.80, .0), (.74, -.012), (.77, .028), (.70, .022), (.67, -.02))): L.mancha(bola(x, y, .0085), '#6d7080')
    # the eye, from the front, ringed with gold leaf
    E = (.315, .118)
    L.ouro(cv([(E[0] - .30, E[1] + .02), (E[0] - .13, E[1] + .055), (E[0] - .02, E[1] + .105), (E[0] + .10, E[1] + .055), (E[0] + .165, E[1] - .045), (E[0] + .06, E[1] - .070),
            (E[0] - .06, E[1] - .070), (E[0] - .15, E[1] - .025)], 7), z + .024, .0015, .008, linha=(LF * .8 / L.k, '#0e0d10'))
    olho_deus(L, E[0], E[1], .185, '#b5531f', '#fbf3de', '#0b0a0c')
    traco(L, [(E[0] - .20, E[1] + .115), (E[0] - .02, E[1] + .165), (E[0] + .14, E[1] + .105)], LN, FIO, .5)


# ------------------------------ ammit ------------------------------
def mecha(L, b, a, comp, larg, cor, z, curva_=.5, linha=LF, ponta=None):
    """A lock of a mane: broad near its root, bent, ending in a point; two hairs drawn in it."""
    t = np.linspace(0, 1, 12); an = a + curva_ * (t - .3) * np.abs(1.6 * t); d = comp / 11
    P = np.stack([b[0] + np.concatenate([[0], np.cumsum(np.cos(an[1:]))]) * d, b[1] + np.concatenate([[0], np.cumsum(np.sin(an[1:]))]) * d], 1)
    W = lambda u: larg * (.62 + .38 * min(1, u * 4)) * max(0, 1 - u ** 2.6) ** .8 + larg * .02
    f = mo.fita(P, W, (0, 0)); L.forma(f, (cor, ponta or mix(cor, '#4a2410', .35), tuple(P[2]), tuple(P[-1])), z, .0035, .012, linha=(linha / L.k, '#4a2410'))
    for s in (-.22, .16): L.linha(P[1:10] + np.array([-sin(a), cos(a)]) * larg * s, [larg * .07, larg * .05, larg * .02], mix(cor, '#4a2410', .6), .3)


def dente(L, x, y, h, w, z, g=0.):
    q = L.em(x, y, 1., g)
    q.forma(cv([(-w / 2, 0), (-w * .32, -h * .55), (0, -h), (w * .32, -h * .55), (w / 2, 0)], 4), ('#fbf3dc', '#d9c492', (0, 0), (0, -h)), z, .003, .006, linha=(LF * .8 / L.k, TINTA))


def _crocodilo(L, z, abre=.26):
    """The head of the crocodile, a unit from the hinge of the jaw to the snout's end, looking to the right; abre: how far the lower jaw hangs."""
    V, V2, CL = '#5d8c55', '#2f5b41', '#d5cb8d'; ln = LN / L.k; lf = LF / L.k
    # the lower jaw, its teeth, the tongue
    J = L.em(-.02, -.04, 1., -abre)
    boca = cv([(-.02, .10), (.20, .22), (.40, .17), (.46, .06), (.62, -.02), (.90, -.03), (.90, -.12), (.60, -.16), (.25, -.22), (.0, -.20)], 6)
    J.forma(boca, ('#7a1f1a', '#2c0a0a', (.40, .05), (.05, .05)), z - .004, .004, .03, linha=(lf, '#2c0a0a'))
    J.forma(cv([(.12, -.02), (.34, .055), (.58, .045), (.76, .0), (.62, -.05), (.3, -.07)], 6), ('#cf6a5a', '#93342c', (.4, .05), (.4, -.06)), z - .002, .008, .03, linha=(lf, '#4a100e'))
    for x, h in ((.33, .05), (.42, .058), (.51, .05), (.60, .066), (.70, .052), (.79, .062), (.87, .078)): dente(J, x, -.045 + .02 * (x > .8), h * 1.15, .040, z + .002, pi)
    q = cv([(-.10, .04), (.10, -.035), (.24, -.055), (.40, -.050), (.56, -.070), (.72, -.055), (.86, -.040), (.955, -.030), (.985, -.075), (.93, -.125), (.76, -.150), (.52, -.175),
            (.28, -.225), (.06, -.27), (-.10, -.25), (-.16, -.10)], 7)
    J.forma(q, ('#a9b26c', CL, (.4, -.05), (.4, -.21)), z + .004, .008, .035, linha=(ln, TINTA))
    with J.dentro(q):
        for j in range(4):
            for i in range(20): x = -.12 + i * .058 + .029 * (j % 2); y = -.085 - j * .047 - .05 * max(0,
                    .4 - x); J.linha(ab([(x - .026, y + .016), (x - .004, y - .014), (x + .026, y + .012)], 4), lf * .8, '#77803f', .5)
    # the upper jaw and the skull
    c = cv([(-.20, -.02), (-.18, .14), (-.08, .235), (.02, .265), (.09, .325), (.17, .335), (.235, .280), (.32, .205), (.46, .160), (.62, .135), (.78, .125), (.875, .145), (.93, .190), (1.00, .180), (1.045, .115), (1.04, .040), (.975, .005), (.90, .030),
            (.82, .040), (.74, -.005), (.65, .000), (.56, .032), (.46, .015), (.37, -.030), (.27, -.015), (.17, -.020), (.06, -.085), (-.08, -.12)], 7)
    for x, y, h in ((.98, .02, .085), (.905, .03, .055), (.76, .005, .075), (.68, .005, .060), (.60, .025, .046), (.52, .025, .046), (.40, -.015, .070), (.325, -.015, .055),
            (.25, -.010, .046)): dente(L, x, y, h, .042, z + .006)
    L.forma(c, (V, '#a8b36a', (.3, .25), (.36, -.03)), z + .008, .012, .05, linha=(ln, TINTA)); t = L.T.tom[-1]
    with L.dentro(c):
        faixa = lambda x: np.interp(x, [-.2, 0, .24, .46, .78, .93, 1.05], [.10, .23, .25, .14, .105, .15, .1])
        for j in range(6):
            for i in range(26):
                x = -.18 + i * .049 + .024 * (j % 2); y = faixa(x) - .012 - j * .040
                if y < -.10 or (hypot(x - .145, (y - .245) * 1.2) < .10): continue
                w = .023 * (1.05 - .08 * j)
                L.forma(cv([(x - w, y + .004), (x - w * .3, y + .019), (x + w * .8, y + .012), (x + w, y - .008), (x, y - .019), (x - w * .9, y - .012)], 3),
                        mix((V2, V, '#79a35f', '#93ad66', '#a8b36a', '#bcc07a')[j], V2, .18 * ((i * 7 + j) % 3)), z + .0085, .0035, .008, linha=(lf * .55, '#24402c'))
        L.linha(ab([(-.10, -.10), (.06, -.07), (.17, -.005), (.27, .0), (.37, -.015), (.46, .030), (.56, .046), (.65, .016), (.74, .012), (.82, .055), (.90, .045), (.98, .020)],
                7), lf * 1.6, '#e2dca4', .3)
    # the nostril, the lump of the eye
    L.forma(cv([(.915, .165), (.955, .182), (.995, .165), (.975, .140), (.93, .142)], 5), '#1a2a1c', z + .012, .001, .01, linha=(lf, '#24402c'))
    L.forma(cv([(.02, .215), (.045, .30), (.12, .350), (.20, .335), (.250, .270), (.215, .205), (.12, .185)], 6), ('#79a35f', V2, (.12, .33), (.12, .19)), z + .016, .010, .03, linha=(ln, TINTA))
    olho = cv([(.055, .245), (.095, .295), (.155, .305), (.210, .270), (.190, .232), (.125, .218)], 6)
    L.forma(olho, ('#ffd35a', '#e0791e', (.15, .28), .08), z + .020, .006, .02, linha=(lf * 1.6, '#140d0a'))
    L.mancha(cv([(.150, .300), (.168, .262), (.150, .224), (.136, .262)], 5), '#120a08'); L.mancha(bola(.128, .285, .012), '#fff8e2')
    fio(L, [(.02, .245), (.06, .305), (.13, .335), (.20, .315), (.245, .262)], LN * 1.1, TINTA, .6)


def ammit():
    """The hall when the pan has gone down: she sits under it, jaws already open, and looks only at the heart."""
    T = nova('#7d241d', 33); g = np.random.default_rng(12)
    faixa_cor(T, [(0, '#3a0d10'), (.35, '#741d1a'), (.75, '#a03524'), (1, '#5a1614')], 0, .05, 0, .9); sopro(T, '#f0a04a', .56, .74, .42, .70)
    # the pillars of the hall, bundles of papyrus, dark on dark
    for x, w in ((.045, .062), (.245, .062), (.745, .066)):
        f = [(x - w, .07), (x + w, .07), (x + w * .82, .74), (x + w * 1.45, .92), (x - w * 1.45, .92), (x - w * .82, .74)]
        T.forma(f, ('#5c1715', '#3a0d10', (x - w, .5), (x + w, .5)), .0015, .006, .04, linha=(LF, '#2a0809'))
        with T.dentro(f):
            for i in range(-3, 4): T.linha([(x + i * w * .30, .06), (x + i * w * .25, .74), (x + i * w * .42, .92)], .0022, '#2a0809', .6)
            for i, y in enumerate((.715, .700, .685, .670)): T.forma(caixa(x - .1, y - .006, x + .1, y + .005), ('#8f3a22', '#54606a', '#a8702e', '#54606a')[i], .003, .002, .005,
                    linha=(LF * .7, '#2a0809'))
            for i in range(-2, 3): T.linha(ab([(x + i * w * .5, .16), (x + i * w * .5 - .012, .12), (x + i * w * .5 - .016, .07)]), .0022, '#2a0809', .5)
    # the floor: black slabs and gold
    T.forma(caixa(-.1, -.1, .9, .080), '#1d1416', .003, .002, .01, linha=(LN, '#0d0809')); T.ouro(caixa(-.1, .070, .9, .078), .004, .0015, .004)
    for i in range(9): T.forma([(i * .10 - .02, .012), (i * .10 + .03, .012), (i * .10 + .055, .062), (i * .10 + .005, .062)], '#6d2019', .0036, .001, .006)
    sopro(T, '#0d0506', .33, .078, .42, .8, .035); L = T.em(0, 0)
    # the hindquarters: the hippopotamus
    H, H2, HR = '#94838f', '#5e4d5c', '#c99a93'
    L.forma(mo.fita(ab([(.060, .300), (.030, .275), (.026, .225)]), [.030, .024, .018]), H2, .006, .004, .012, linha=(LN, TINTA))
    [L.linha([(.026 + d, .232), (.024 + d * 1.6, .200)], .003, TINTA) for d in (-.006, 0, .006)]
    garupa = cv([(.36, .52), (.22, .500), (.125, .435), (.062, .345), (.042, .240), (.060, .140), (.105, .088), (.200, .080), (.36, .080), (.47, .130), (.53, .24), (.52, .40)], 7)
    t = massa(L, garupa, (H, H2, (.20, .42), (.22, .08)), .010, .016, .10)
    sopro(T, HR, .36, .13, .15, .8, .07, .2, dentro=garupa); sopro(T, '#c7b8c0', .15, .38, .12, .65, .05, .9, dentro=garupa)
    coxa = cv([(.120, .300), (.200, .345), (.290, .325), (.345, .250), (.340, .165), (.300, .120), (.300, .084), (.100, .084), (.080, .16), (.088, .24)], 7)
    t = massa(L, coxa, (mix(H, '#d8cbd0', .25), H2, (.18, .30), (.26, .08)), .017, .014, .07); sopro(T, '#d8c9d0', .185, .285, .085, .6, .035, .2, dentro=coxa)
    pe = cv([(.215, .150), (.300, .150), (.360, .120), (.392, .096), (.392, .080), (.200, .080), (.190, .110)], 6); massa(L, pe, (H, H2, (.30, .14), (.30, .08)), .021, .007, .025)
    for x in (.300, .336, .370): L.forma(cv([(x - .013, .080), (x - .011, .100), (x + .004, .106), (x + .016, .096), (x + .017, .080)], 4), '#e0cdb4', .024, .003, .007, linha=(LF, TINTA))
    for P in ([(.340, .245), (.372, .235), (.392, .205)], [(.100, .130), (.140, .112), (.185, .115)], [(.105, .150), (.145, .132), (.188, .138)],
            [(.110, .395), (.150, .405), (.190, .395)], [(.090, .365), (.120, .378), (.155, .372)]): traco(L, P, LN * .8, H2, .7)
    for i in range(26): a, b = g.uniform(.07, .33), g.uniform(.12, .44); L.mancha(bola(a, b, .0022), mix(H2, H, .3), .8)
    # the forequarters: the lion. The far leg, the breast, the near leg
    P1, P2, P3 = '#d99c4b', '#a4642a', '#f0cf8e'
    def pata(x, y, k, c, z):
        q = L.em(x, y, k); q.forma(cv([(-.5, .45), (.0, .55), (.55, .42), (.95, .20), (1.0, .0), (-.55, .0), (-.62, .2)], 6), c, z, .006, .02, linha=(LN / k, TINTA))
        for i in (.30, .62): q.linha(ab([(i, .42 - i * .2), (i + .08, .20), (i + .03, .02)]), LF / k, TINTA, .6)
        for i in (.40, .70, .98): q.forma(cv([(i - .10, .10), (i + .02, .14), (i + .10, .0), (i - .02, .0)], 4), '#2a1a14', z + .003, .002, .005)
    f = mo.fita(ab([(.50, .42), (.575, .30), (.585, .20), (.590, .105)], 8), [.12, .078, .056, .054])
    massa(L, f, (mix(P1, P2, .5), P2, (.5, .4), (.6, .1)), .012, .006, .025); pata(.590, .078, .068, mix(P1, P2, .5), .013)
    peito = cv([(.32, .52), (.48, .53), (.555, .44), (.560, .340), (.520, .245), (.45, .205), (.370, .235), (.31, .33)], 7); t = massa(L, peito, (P1, P3, (.36, .45), (.55, .28)), .014, .012, .06)
    f = mo.fita(ab([(.415, .46), (.440, .345), (.482, .255), (.480, .18), (.486, .105)], 8), [.17, .155, .090, .062, .060])
    t = massa(L, f, (P1, mix(P1, P2, .6), (.40, .4), (.50, .1)), .021, .008, .03)
    sopro(T, P3, .425, .33, .07, .7, .035, -1.1, dentro=f); traco(L, [(.500, .295), (.492, .250), (.500, .205)], LN * .8, P2, .7); pata(.488, .078, .078, P1, .022)
    aro(L, (.483, .150), pi / 2, .072, .026, .030, (LAPIS, TURQ, VERM, TURQ))
    # the mane: rank over rank from the neck, and the collar on it
    C = np.array([.375, .545]); tons = ('#8a4a1e', '#a86024', '#c67d2e', '#dc9c40', '#e8b65c')
    for j, (R, comp, n) in enumerate(((.150, .150, 30), (.122, .140, 28), (.092, .130, 25), (.062, .118, 21), (.034, .100, 16))):
        A = np.linspace(pi * .58, pi * 1.95, n)
        for i in range(n)[::(1, -1)[j % 2]]:
            a = A[i] + g.normal(0, .035); cai = .62 * (1 if cos(a) < .25 else -1) * g.uniform(.75, 1.3)
            mecha(L, C + np.array([cos(a) * R * 1.02, sin(a) * R * 1.12]), a - .16 * np.sign(cai), comp * g.uniform(.85, 1.18), .031,
                    mix(tons[min(4, j)], tons[max(0, j - 1)], g.uniform(0, .8)), .0225 + .0012 * j + .00008 * (i % 5), cai, LF * .9)
    # the pan above, the heart in it that has weighed too much
    x, y = .600, .755; [L.linha([(x + d * .30, .92), (x + d, y + .004)], .0026, OCRE, .4) for d in (-.082, -.030, .030, .082)]
    _crocodilo(L.em(.392, .580, .345, .30), .030, .40)
    L.ouro(cv([(x - .094, y + .008), (x + .094, y + .008), (x + .066, y - .026), (x, y - .042), (x - .066, y - .026)], 6), .026, .007, .018, linha=(LN, TINTA))
    L.linha([(x - .088, y + .003), (x + .088, y + .003)], .0045, '#8a5a20', .5)
    _coracao(T, x, y + .004, .125, .026)
    return acaba(T, .5, vario=.08, mao=.00035)


def _coracao(T, x, y, s, z):
    """The heart, a little jar of red stone with its two ears."""
    h = T.em(x, y, s)
    h.forma(cv([(-.16, .74), (-.12, .66), (-.32, .58), (-.44, .40), (-.34, .16), (-.12, .02), (.12, .02), (.34, .16), (.44, .40), (.32, .58), (.12, .66), (.16, .74), (.10, .84),
            (-.10, .84)], 6), ('#d8492f', '#7c1c14', (-.12, .5), .55), z, .012, .035, linha=(LN / h.k, TINTA))
    for q in (-1, 1): h.forma(mo.fita(ab([(q * .30, .56), (q * .46, .66), (q * .44, .48)]), [.09, .09, .06]), '#a52f1f', z, .003, .01, linha=(LF / h.k, TINTA))
    h.linha(ab([(-.40, .44), (0, .36), (.40, .44)]), .035, '#7c1c14', .5); h.linha(ab([(-.12, .70), (0, .68), (.12, .70)]), .035, OCRE2, .4); sopro(T, '#ffb38a', x - s * .17, y + s * .48, s * .20, .8)


# ------------------------------ bastet ------------------------------
def chama(T, x, y, h, z=.012, cores=('#c8381a', '#f08a24', '#ffd35a', '#fff6cf'), g=0., w=.42):
    """A flame as they painted it: leaf within leaf, from red to white, its tip bent."""
    for k, c in enumerate(cores):
        e = h * (1, .78, .54, .30)[k]; q = T.em(x, y + h * .015 * k, e, g)
        q.forma(cv([(0, -.04), (w * .42, .05), (w * .56, .26), (w * .36, .52), (w * .10, .78), (w * .16, 1.04), (-w * .22, .80), (-w * .52, .50), (-w * .56, .24), (-w * .40, .04)],
                7), c, z + .0015 * k, .003, .012, asp=.6, linha=(LF * .8 / q.k, '#7a1f10') if k == 0 else None)


def pelagem(L, dentro, riscos, cor, w=.010):
    """The stripes of a coat: each a stroke that swells and thins."""
    with L.dentro(dentro):
        for P in riscos: L.linha(ab(P, 7), np.array([.15, 1., .85, .1]) * w, cor, .25)


def _gata_cabeca(L, z, filhote=False):
    """The head of the cat from the side, a unit from nape to nose, looking to the right."""
    PEL, SOM, RIS, VEN = '#dda55c', '#a86c34', '#5b321d', '#f6e3b8'; ln = LN / L.k; lf = LF / L.k
    def orelha(P, D, zz, c): L.forma(cv(P, 7), c, zz, .005, .02 * L.k * 4, linha=(ln, TINTA)); L.forma(cv(D, 7), ('#b5674a', '#7a3a2c', (D[0][0], .9), (D[0][0], .35)), zz + .002,
            -.003, .012, linha=(lf * .8, '#5b321d'))
    orelha([(.02, .34), (.02, .62), (.11, .92), (.22, .64), (.24, .32)], [(.10, .84), (.06, .62), (.08, .38), (.18, .36), (.17, .62)], z - .004, SOM)
    hd = cv([(-.34, .30), (-.18, .43), (.02, .455), (.18, .41), (.29, .31), (.37, .20), (.47, .115), (.545, .075), (.560, .035), (.530, -.005), (.520, -.045), (.530, -.085),
            (.500, -.150), (.42, -.205), (.28, -.255), (.10, -.33), (-.12, -.36), (-.36, -.24), (-.46, .02)], 7)
    L.forma(hd, (PEL, mix(PEL, VEN, .5), (.0, .30), (.25, -.25)), z, .011, .045, linha=(ln, TINTA)); w = lambda x, y: L.p([(x, y)])[0]; T = L.T
    for x, y, r, ry, a in ((.42, -.06, .20, .12, -.2), (.18, -.22, .22, .09, .2), (.30, .02, .12, .10, 0)): p = w(x, y); sopro(T, VEN, p[0], p[1], r * L.k, .95, ry * L.k, a, dentro=L.p(hd))
    pelagem(L, hd, [[(-.44, .02), (-.20, .03), (.0, .075)], [(-.42, -.10), (-.18, -.09), (.04, -.02)], [(-.36, -.21), (-.14, -.19), (.08, -.10)],
            [(.06, .46), (.12, .36), (.17, .30)], [(-.05, .46), (.02, .36), (.08, .30)], [(-.16, .44), (-.08, .34), (-.02, .27)], [(.17, .42), (.21, .34), (.24, .30)]], RIS, .042)
    # the cheek's ruff, the mouth, the nose
    for i in range(5): traco(L, [(-.02 + i * .07, -.24 + i * .012), (-.06 + i * .075, -.31 + i * .02), (-.10 + i * .078, -.35 + i * .028)], LF, SOM, .5)
    L.linha(ab([(.525, -.058), (.485, -.092), (.43, -.108), (.375, -.112)]), lf * 1.3, TINTA, .6); L.linha(ab([(.535, .0), (.51, -.03), (.522, -.058)]), lf * 1.2, TINTA, .5)
    L.forma(cv([(.565, .055), (.535, .088), (.488, .070), (.515, .020), (.55, .008)], 4), '#a84f3c', z + .009, .003, .01, linha=(lf, TINTA))
    [L.mancha(bola(x, y, .010), SOM) for x, y in ((.44, -.02), (.40, -.045), (.45, -.055), (.39, .0))]
    # the eye: green gold, a slit, the line of kohl
    al = cv([(.105, .175), (.17, .245), (.265, .245), (.345, .150), (.28, .105), (.18, .11)], 6)
    L.forma(al, ('#d8e26a', '#5f9a3f', (.24, .20), .10), z + .010, .005, .02, linha=(lf * 1.9, '#140d0a'))
    L.mancha(cv([(.252, .245), (.272, .18), (.250, .112), (.232, .18)], 5), '#100a08'); L.mancha(bola(.218, .212, .016), '#fffbe6')
    L.linha(ab([(.115, .178), (.0, .150), (-.10, .165)]), [lf * 2.2, lf * 1.6, lf * .4], '#140d0a', .3)
    L.linha(ab([(.34, .148), (.40, .085), (.405, .04)]), [lf * 1.8, lf, lf * .3], '#140d0a', .3); traco(L, [(.09, .27), (.20, .325), (.31, .27)], LN, RIS, .5)
    if not filhote:
        for a, b in ((.10, .05), (.02, .055), (-.07, .06), (-.15, .05)): L.linha(ab([(.43, -.035 + b * .2), (.62, -.02 + a * .45), (.84, -.04 + a)]), [lf * .9, lf * .7, lf * .2], '#fbf0d2')
    orelha([(-.36, .26), (-.38, .52), (-.25, .82), (-.17, .99), (-.05, .80), (.045, .56), (.05, .34), (-.12, .28)],
            [(-.17, .88), (-.27, .62), (-.27, .40), (-.13, .33), (-.02, .42), (-.05, .62)], z + .012, PEL)
    for d in (0, .05, .10): traco(L, [(-.23 + d, .34), (-.19 + d * .9, .47), (-.17 + d * .6, .60)], LF * .9, VEN, .3)


def _viborinha(T, P, w0, z, cor=('#b34a2c', '#e2b35c'), g=None):
    """A snake along the line P: the belly plates to one side, the back in lozenges. Gives back the line."""
    q = ab(P, 14); n = len(q); W = w0 * np.interp(np.linspace(0, 1, n), [0, .10, .55, .86, 1], [.10, .55, 1., .82, .62]); f = mo.fita(q, W); T.forma(f, cor[0], z, .009, w0 * .42, linha=(LN, TINTA))
    d = np.gradient(q, axis=0); d /= np.hypot(*d.T)[:, None]; m = np.stack([-d[:, 1], d[:, 0]], 1)
    with T.dentro(f):
        T.mancha(mo.fita(q - m * W[:, None] * .38, W * .42), cor[1])
        for i in range(2, n - 1, 2): T.linha([q[i] - m[i] * W[i] * .56, q[i] - m[i] * W[i] * .18 + d[i] * w0 * .06], LF * .9, '#7a4a20', .5)
        for i in range(4, n - 4, 5): r = W[i]; T.forma([q[i] + d[i] * r * .55 + m[i] * r * .12, q[i] + m[i] * r * .42, q[i] - d[i] * r * .55 + m[i] * r * .12,
                q[i] - m[i] * r * .10], '#3a1a16', z + .0006, .009, w0 * .42, linha=(LF * .6, '#e2b35c'))
    return q, W


def bastet():
    """The house at night: a lamp, a cushion, the cat with her ring of gold; what crept in for the little ones is cut in two by the edge of the light."""
    T = nova('#3d2140', 41); g = np.random.default_rng(3); L = T.em(.8, 0, 1, 0, True); X = lambda x: .8 - x                # (drawn looking right, then turned)
    faixa_cor(T, [(0, '#241129'), (.40, '#4a2848'), (1, '#2b1636')], 0, 0, 0, .9); fx, fy = .700, .615
    # the painted wall behind: tall lotus, only a shade over the plum; a shelf of jars in the dark
    for i in range(7):
        q = L.em(.01 + i * .125, .30, .20); c, d = '#5b3355', '#321a38'
        q.linha([(0, -1.2), (0, .10)], .05, c, .4)
        for a in (-.95, -.48, 0, .48, .95): p = q.em(0, .02, 1., -a); p.forma(cv([(0, 0), (.13, .40), (0, 1. - abs(a) * .12), (-.13, .40)], 6), c, .0008 + .0004 * (1 - abs(a)),
                .0014, .008, linha=(LF * .8 / q.k, d))
    T.linha([(-.1, .598), (.9, .598)], .004, '#5b3355', .5); T.linha([(-.1, .610), (.9, .610)], .002, '#5b3355', .5)
    # the light: a cone from the lamp over the cat and the floor, with an edge
    luz = [(fx + .03, fy + .06), (-.2, .98), (-.2, -.1), (.665, -.1)]
    with T.dentro(L.p(luz)): sopro(T, '#f0923c', X(fx), fy, .80, .50); sopro(T, '#ffc96a', X(fx), fy, .42, .55)
    sopro(T, '#ffe9a0', X(fx), fy + .02, .20, .9)
    # the floor of mats
    T.forma(caixa(-.1, -.1, .9, .070), '#2a1424', .001, .002, .01, linha=(LF, '#160a16'))
    for i in range(40): T.linha([(i * .021, -.01), (i * .021 - .010, .068)], .0016, '#160a16', .5)
    with T.dentro(L.p([(-.2, .068), (.655, .068), (.670, -.1), (-.2, -.1)])): sopro(T, '#e88a3a', X(.52), .04, .50, .55, .10)
    # the lamp on its foot
    L.forma(mo.fita([(fx, .066), (fx, .33), (fx, fy - .055)], [.020, .014, .020], (0, 0)), ('#8a5a34', '#3c2018', (fx - .008, .3), (fx + .010, .3)), .006, .005, .01, linha=(LN, TINTA))
    for y in (.20, .34, .48): L.ouro(mo.fita([(fx - .014, y), (fx + .014, y)], .014, (0, 0)), .009, .003, .006, linha=(LF, TINTA))
    L.forma(cv([(fx - .058, .066), (fx + .058, .066), (fx + .034, .088), (fx + .012, .110), (fx - .012, .110), (fx - .034, .088)], 5), '#7a4a2c', .008, .005, .014, linha=(LN, TINTA))
    chama(T, X(fx), fy - .002, .105, .010)
    L.ouro(cv([(fx - .072, fy + .002), (fx + .072, fy + .002), (fx + .052, fy - .034), (fx + .018, fy - .056), (fx - .018, fy - .056), (fx - .052, fy - .034)], 6), .014, .007, .018, linha=(LN, TINTA))
    L.linha([(fx - .066, fy - .004), (fx + .066, fy - .004)], .004, '#8a4a14', .5)
    # the snake, come along the floor: what the light touches burns, the rest is still night
    P = [(.80, .030), (.735, .024), (.665, .040), (.600, .030), (.565, .055), (.610, .085), (.665, .100), (.672, .150), (.640, .200), (.622, .250), (.640, .285)]
    sopro(T, '#120612', X(.66), .040, .14, .7, .03); q, W = _viborinha(T, L.p(P), .036, .012)
    cb = L.em(.640, .292, .085, .55 + pi / 2 + .9)
    cb.forma(cv([(-.32, -.20), (.0, -.27), (.34, -.20), (.60, -.08), (.62, .06), (.34, .19), (.0, .27), (-.32, .20)], 6), ('#c8582f', '#7a2a1c', (0, .2), (0, -.2)), .018, .007,
            .02, linha=(LN / cb.k, TINTA))
    cb.mancha(bola(.22, .10, .070), '#ffd35a'); cb.mancha(bola(.24, .10, .030, .062), '#120a08')
    cb.linha(ab([(.62, -.03), (.36, -.06), (.10, -.10)]), LF / cb.k, TINTA, .5)
    for d in (.10, -.12): cb.linha(ab([(.62, .0), (.86, .02), (1.02, .02 + d)]), LF / cb.k, '#d0452c')
    esc = L.p([(.652, .30), (.9, .42), (.9, -.1), (.668, -.1)])
    with T.dentro(mo.fita(q, W)): T.mancha(skia.Op(L.p(mo.via(caixa(.560, -.02, .82, .165), True)), mo.via(esc, True), skia.PathOp.kIntersect_PathOp), '#140818', .66)
    # the cushion
    sopro(T, '#120612', X(.30), .066, .36, .85, .028)
    al = cv([(.040, .150), (.030, .110), (.045, .072), (.20, .060), (.44, .060), (.560, .074), (.572, .112), (.560, .152), (.44, .166), (.16, .166)], 7)
    massa(L, al, ('#b23a2c', '#6a1a20', (.3, .16), (.3, .06)), .008, .010, .04)
    with L.dentro(al):
        for i in range(12):
            for j in range(3): x, y = .045 + i * .047 + .0235 * (j % 2), .078 + j * .036; L.forma([(x + .017, y), (x, y + .014), (x - .017, y), (x, y - .014)], (OCRE, TURQ)[j % 2],
                    .009, .010, .04, linha=(LF * .7, '#4a1016')); L.mancha(bola(x, y, .0045), LINHO)
    for x, y in ((.035, .148), (.035, .076), (.566, .150), (.566, .078)): L.ouro(bola(x, y, .012), .018, .005, .010, linha=(LF, TINTA))
    PEL, SOM, RIS, VEN = '#dda55c', '#a86c34', '#5b321d', '#f6e3b8'
    # the tail, its end in play; the little one behind it
    _gatinho(L.em(.115, .160, .185), .010, 'senta')
    rb = ab([(.215, .185), (.130, .165), (.060, .195), (.040, .270), (.075, .335), (.118, .325)], 10); f = mo.fita(rb, [.052, .046, .042, .040, .036, .024])
    massa(L, f, (PEL, SOM, (.1, .3), (.1, .16)), .017, .007, .018)
    with L.dentro(f):
        for i in range(6, len(rb) - 1, 6): d = rb[i + 1] - rb[i]; d /= hypot(*d); m = np.array([-d[1], d[0]]); L.linha([rb[i] - m * .03, rb[i] + m * .03], .0085, RIS, .3)
    # her body, sitting as a queen sits
    corpo = cv([(.365, .600), (.300, .520), (.232, .415), (.180, .305), (.160, .215), (.185, .165), (.30, .155), (.42, .160), (.445, .200), (.440, .245), (.505, .245),
            (.522, .360), (.525, .450), (.500, .540), (.470, .600)], 8)
    t = massa(L, corpo, (PEL, mix(PEL, SOM, .55), (.40, .5), (.20, .2)), .014, .014, .08); sopro(T, VEN, X(.485), .42, .085, .85, .16, dentro=L.p(corpo))
    pelagem(L, corpo, [[(.300, .530), (.345, .505), (.385, .515)], [(.268, .480), (.330, .450), (.385, .465)], [(.238, .432), (.305, .395), (.365, .412)],
            [(.212, .382), (.280, .345), (.335, .365)], [(.188, .330), (.240, .305), (.275, .330)], [(.340, .572), (.372, .553), (.40, .565)]], RIS, .012)
    pl = lambda x, y, k, zz, c: (L.forma(cv([(x - .030 * k, y + .030 * k), (x + .010 * k, y + .038 * k), (x + .052 * k, y + .022 * k), (x + .062 * k, y + .004 * k),
            (x + .050 * k, y - .006 * k), (x - .034 * k, y - .006 * k)], 6), c, zz, .005, .015, linha=(LN, TINTA)),
            [traco(L, [(x + d * k, y + .020 * k), (x + (d + .008) * k, y + .002 * k)], LF, TINTA) for d in (.018, .036)])
    # the forelegs, straight as two pillars
    f = mo.fita(ab([(.505, .40), (.512, .30), (.510, .185)]), [.080, .054, .046]); massa(L, f, (mix(PEL, SOM, .5), SOM, (.5, .4), (.5, .2)), .016, .006, .02)
    pl(.518, .170, .95, .017, mix(PEL, SOM, .4))
    f = mo.fita(ab([(.448, .46), (.462, .345), (.474, .26), (.472, .185)]), [.115, .100, .060, .050])
    t = massa(L, f, (PEL, mix(PEL, VEN, .3), (.42, .4), (.50, .3)), .021, .008, .03)
    pelagem(L, f, [[(.415, .40), (.455, .385), (.490, .400)], [(.420, .355), (.458, .338), (.49, .352)], [(.435, .305), (.465, .292), (.495, .303)],
            [(.44, .262), (.47, .250), (.50, .260)]], RIS, .010)
    pl(.480, .170, 1.05, .022, PEL)
    # the haunch
    f = cv([(.205, .335), (.290, .355), (.365, .315), (.395, .250), (.375, .195), (.330, .168), (.200, .158), (.165, .205), (.172, .280)], 8)
    t = massa(L, f, (PEL, SOM, (.27, .32), (.24, .17)), .023, .012, .06); sopro(T, VEN, X(.300), .295, .065, .55, .03, dentro=L.p(f))
    pelagem(L, f, [[(.180, .275), (.235, .290), (.285, .272)], [(.172, .235), (.232, .250), (.285, .232)], [(.180, .198), (.235, .208), (.280, .192)],
            [(.330, .345), (.335, .305), (.318, .270)]], RIS, .013)
    L.forma(mo.fita(ab([(.300, .175), (.365, .170), (.420, .168)]), [.040, .040, .034]), PEL, .025, .006, .018, linha=(LN, TINTA)); pl(.405, .168, .85, .026, PEL)
    # the broad collar, and the eye that keeps the house
    colar(L, .418, .585, .045, .098, .026, pi * 1.10, pi * 1.98, (TURQ, VERM, LAPIS, OCRE2), LAPIS2, ry=1.0, passo=.011)
    _gata_cabeca(L.em(.432, .650, .205, -.10), .030)
    q = L.em(.432, .650, .205, -.10)
    q.ouro(mo.fita(cv([(-.335, .36), (-.43, .28), (-.43, .17), (-.335, .12), (-.255, .19), (-.265, .30)], 7)[[*range(42), 0]], .045), .046, .003, .006, linha=(LF / q.k, TINTA))
    q.ouro(cv([(-.02, .455), (.05, .505), (.13, .47), (.12, .41), (.05, .395)], 6), .044, .005, .01, linha=(LF / q.k, TINTA)); q.linha([(.05, .50), (.06, .40)], LF / q.k, '#6a3c10', .5)
    p = L.em(.470, .458, .062); p.ouro(bola(0, 0, .55), .031, .004, .01, linha=(LF / p.k, TINTA)); p.forma(bola(0, 0, .42), LAPIS, .033, .002, .008)
    olho_deus(p, .02, .0, .56, LAPIS2, '#fbf3de', '#120a0c')
    # the other little one, between her and what is coming, twice its size with courage
    _gatinho(L.em(.500, .066, .150), .028, 'arrepia')
    return acaba(T, .5, vario=.08, mao=.00035)


def _gatinho(L, z, jeito):
    """A kitten a unit high: sitting with a paw at play, or bristling with its back like a bridge."""
    PEL, SOM, RIS, VEN = '#c98d4c', '#8f5a30', '#4a2818', '#f3deb0'; ln = LN * .9 / L.k
    if jeito == 'senta':
        c = cv([(-.05, .62), (-.24, .44), (-.32, .18), (-.26, .0), (.10, .0), (.26, .02), (.24, .30), (.20, .52)], 7); L.forma(c, (PEL, SOM, (.1, .5), (-.2, .1)), z, .010, .05, linha=(ln, TINTA))
        pelagem(L, c, [[(-.24, .42), (-.12, .42), (-.02, .48)], [(-.30, .30), (-.17, .30), (-.06, .36)], [(-.32, .16), (-.18, .17), (-.08, .23)]], RIS, .055)
        L.forma(mo.fita(ab([(.10, .42), (.16, .20), (.17, .02)]), [.17, .12, .12]), PEL, z + .002, .005, .02, linha=(ln, TINTA)); _gata_cabeca(L.em(.02, .76, .46, .10, True), z + .006, True)
    else:
        L.forma(mo.fita(ab([(-.52, .52), (-.70, .70), (-.70, .98), (-.60, 1.12)]), [.12, .16, .15, .04]), PEL, z, .006, .02, linha=(ln, TINTA))
        c = une(cv([(-.55, .50), (-.40, .76), (-.12, .88), (.16, .76), (.34, .58), (.36, .40), (.10, .42), (-.12, .48), (-.34, .38), (-.55, .36)], 7),
                mo.fita(ab([(-.46, .46), (-.42, .24), (-.50, .03)]), [.24, .13, .12]), mo.fita(ab([(-.30, .46), (-.24, .22), (-.28, .03)]), [.18, .12, .11]),
                mo.fita(ab([(.16, .50), (.16, .24), (.12, .03)]), [.18, .12, .11]), mo.fita(ab([(.28, .50), (.34, .26), (.38, .03)]), [.18, .12, .12]))
        L.forma(c, (PEL, SOM, (0, .75), (0, .1)), z + .001, .010, .05, linha=(ln, TINTA))
        pelagem(L, c, [[(x, .92 - abs(x + .1) * .6), (x + .02, .70 - abs(x + .1) * .3), (x - .01, .52)] for x in (-.42, -.30, -.18, -.06, .06, .18)], RIS, .055)
        for i in range(13): a = -.50 + i * .062; y = float(np.interp(a, [-.55, -.40, -.12, .16, .34], [.52, .77, .89, .77, .60])); L.linha([(a, y - .02), (a - .03, y + .09)], [.05, .008], PEL, .3)
        for x in (-.46, -.24, .16, .42): L.linha(ab([(x - .08, .02), (x + .0, .045), (x + .07, .02)]), .05, VEN, .4)
        _gata_cabeca(L.em(.44, .62, .46, -.05), z + .006, True)


# ------------------------------ esfinge ------------------------------
def esp(meio, n=8):
    """An outline that is the same on both sides, from its right half (top to bottom or bottom to top)."""
    P = np.array(meio, float); Q = P[::-1] * [-1, 1]; Q = Q[(Q[:, 0] < -1e-6)]; return cv(np.vstack([P, Q]), n)


def _dunas(T, X, topo, cor, sombra, z, linhas=0, seed=1, crista='#ffcf8a'):
    """A ridge of sand: its lit edge, the ripples of the wind in it."""
    g = np.random.default_rng(seed); P = ab(topo, 14); f = np.vstack([[(P[0, 0], -.2)], P, [(P[-1, 0], -.2)]])
    T.forma(f, (cor, sombra, (0, P[:, 1].max()), (0, P[:, 1].min() - .16)), z, .004, .03); T.linha(P - [0, .0016], .0032, crista, .3, alfa=.8)
    with T.dentro(f):
        for i in range(linhas):
            d = .012 + i * .0125 + g.uniform(0, .004); a, b = sorted(g.uniform(P[0, 0], P[-1, 0], 2)); k = (P[:, 0] > a) & (P[:, 0] < b)
            if k.sum() > 5: q = P[k] - [0, d]; q = q + np.stack([np.zeros(len(q)), np.sin(q[:, 0] * 60 + i) * .0016], 1); T.linha(q, [.0004, .0024, .0004], sombra, .5, alfa=.75)
    return P


def esfinge():
    """The hour the sun goes down behind her: the sand is at her breast, the tablets of the kings are far pyramids, and the shadow she throws is not hers — it is a man
    walking with a staff."""
    T = nova('#e08a4a', 52); g = np.random.default_rng(9); X = .40
    faixa_cor(T, [(0, '#f7c25e'), (.16, '#f29a4a'), (.42, '#cf5f4c'), (.72, '#7d3f68'), (1, '#35295a')], 0, .36, 0, .90)
    for x, y, r in ((.20, .862, .010), (.265, .80, .007), (.335, .868, .007), (.60, .855, .009), (.665, .79, .007), (.70, .72, .006), (.235, .735, .005), (.55, .80, .005),
            (.10, .70, .006), (.75, .77, .005)): estrela(T, x, y, r, .001, r * 50)
    # the sun, very large, behind the head: gold leaf, with its rings of heat
    sopro(T, '#ffd873', X, .60, .46, .75)
    for r, c, a in ((.352, '#f7a748', .35), (.320, '#ffc25a', .45)): T.mancha(bola(X, .600, r, n=90), c, a)
    for i in range(48): a = i * 2 * pi / 48 + .03; T.linha([(X + .300 * cos(a), .60 + .300 * sin(a)),
            (X + (.345 if i % 2 else .372) * cos(a), .60 + (.345 if i % 2 else .372) * sin(a))], [.0036, .0012], '#fff0b0', alfa=.8)
    T.ouro(bola(X, .600, .285, n=90), .002, .006, .08, linha=(LN, '#8a3a1c'))
    # the plateau: pyramids one behind the other, the last haze
    for x, w, h, c, d, z in ((.655, .115, .125, '#b3566a', '#7a3c62', .0025), (.785, .15, .165, '#94465f', '#5f3058', .0032), (.085, .16, .175, '#94465f', '#5f3058', .0032)):
        T.forma([(x - w, .345), (x + w * .18, .345), (x, .345 + h)], d, z, .002, .01); T.forma([(x + w * .18, .345), (x + w, .345), (x, .345 + h)], c, z, .002, .01)
        T.linha([(x, .345 + h), (x + w, .345)], .0022, '#ffc27a', .3)
        with T.dentro([(x - w, .345), (x + w, .345), (x, .345 + h)]): [T.linha([(x - w, y), (x + w, y)], .0012, '#4a2850', .3, alfa=.6) for y in np.arange(.35, .345 + h, .0125)]
    _dunas(T, X, [(-.1, .36), (.08, .372), (.22, .345), (.42, .36), (.62, .350), (.76, .372), (.95, .35)], '#d98048', '#a34a4a', .004, 6, 2)
    # the lion she is: the haunches behind the shoulders, the tail over the back
    ST, ST2, LZ, SB = '#cf8e58', '#8a4a44', '#ffcf86', '#5a2f4a'
    for s in (1, -1): f = cv([(X + s * .13, .30), (X + s * .20, .43), (X + s * .275, .445), (X + s * .335, .39), (X + s * .350, .31), (X + s * .33, .24), (X + s * .14, .24)],
            7); massa(T.em(0, 0), f, (ST, ST2, (0, .44), (0, .28)), .007, .012, .06); fio(T.em(0, 0),
            [(X + s * .19, .428), (X + s * .275, .442), (X + s * .334, .388), (X + s * .348, .32)], .0036, LZ, 0)
    f = mo.fita(ab([(X + .30, .33), (X + .352, .40), (X + .345, .475), (X + .318, .515)], 9), [.036, .030, .025, .022]); massa(T.em(0, 0), f, (ST, ST2, (.7, .5), (.72, .35)), .010, .008, .02)
    L = T.em(X + .322, .508, .085, .62); f = cv([(-.16, -.05), (-.30, .22), (-.30, .52), (-.14, .82), (.10, 1.10), (.16, .80), (.30, .50), (.28, .20), (.14, -.05)], 6)
    massa(L, f, ('#a9663f', ST2, (0, .9), (0, .1)), .012, .008, .02)
    [L.linha(ab([(x * .5, .05), (x, .40), (x * .6 + .05, .85)]), LF / L.k, SB, .8) for x in (-.15, 0, .15)]
    peito = cv([(X - .19, .20), (X - .235, .33), (X - .215, .42), (X - .10, .46), (X + .10, .46), (X + .215, .42), (X + .235, .33), (X + .19, .20)], 7); L0 = T.em(0, 0)
    massa(L0, peito, (mix(ST, ST2, .25), ST2, (0, .46), (0, .25)), .012, .014, .07)
    with T.dentro(peito):
        for j in range(5): T.linha(ab([(X - .25, .405 - j * .038 + .012), (X, .388 - j * .038), (X + .25, .405 - j * .038 + .012)]), .0024, SB, .7, alfa=.7)
        for i in range(30): x, y = X + g.uniform(-.22, .22), g.uniform(.22, .42); T.linha([(x, y), (x + g.normal(0, .003), y - .03)], .0014, SB, .4, alfa=.5)
    _rosto_rei(T.em(X, .610, .395), .018)
    # the paws, half out of the sand
    for s in (-1, 1):
        L = T.em(X + s * .205, .205, .13, 0, s < 0); f = cv([(-.52, -.35), (-.60, .25), (-.50, .62), (-.20, .82), (.22, .82), (.52, .60), (.60, .22), (.54, -.35)], 7)
        massa(L, f, ('#dc9a60', ST2, (0, .8), (0, -.1)), .024, .013, .05)
        for x in (-.30, .02, .33): L.linha(ab([(x, .62), (x + .03, .30), (x, -.2)]), [.02, .035, .03], SB, .9)
        for x in (-.44, -.14, .18, .46): L.forma(cv([(x - .075, .10), (x, .20), (x + .075, .10), (x + .05, -.1), (x - .05, -.1)], 5), '#8a4a44', .034, .003, .01, linha=(LF / L.k, SB))
        sopro(T, LZ, X + s * .205, .300, .06, .7, .018, 0, dentro=L.p(f))
    # the near sand, and on it the riddle
    P = _dunas(T, X, [(-.1, .200), (.05, .232), (.20, .238), (.32, .262), (.40, .270), (.48, .262), (.60, .238), (.75, .230), (.95, .20)], '#eeab62', '#b9604a', .038, 15, 5)
    chao = np.vstack([[(-.1, -.2)], P, [(.95, -.2)]])
    sopro(T, '#ffdf94', X, .24, .40, .5, .06, dentro=chao)
    pts_ = lambda a: [(q.x(), q.y()) for q in a.getPoints(a.countPoints())] if isinstance(a, skia.Path) else a
    H = lambda a: mo.via([(X + .006 + x * .30 * (1.06 - y * .16), .272 - y * .262) for x, y in pts_(a)], True); k = '#4a2652'      # (y: 0 at her breast … 1 at the crown of the shadow)
    perna = lambda s: H(cv([(s * .015, .40), (s * .20, .38), (s * .215, .25), (s * .245, .10), (s * .35, .035), (s * .34, -.01), (s * .16, -.01), (s * .135, .12), (s * .09, .24)], 5))
    corpo = une(perna(1), perna(-1), H(cv([(-.215, .30), (-.165, .47), (-.175, .58), (-.265, .665), (-.235, .715), (-.08, .745),
             (-.055, .80), (.055, .80), (.08, .745), (.235, .715), (.265, .665), (.175, .58), (.165, .47), (.215, .30)], 6)), H(bola(0, .872, .115, .108)),
                H(mo.fita(ab([(-.225, .685), (-.345, .565), (-.375, .44), (-.45, .50), (-.505, .58)], 7),
                        [.075, .062, .054, .048, .055])), H(mo.fita(ab([(.225, .685), (.315, .56), (.300, .42), (.270, .335)], 7), [.075, .060, .050, .060])),
                        H(mo.fita([(-.500, -.01), (-.512, .95)], [.026, .026])))
    with T.dentro(chao): T.mancha(corpo, k, .86); T.risco(corpo, .0016, '#3d1f48', .5); sopro(T, k, X, .275, .24, .75, .022)
    # one who has come to answer: very small, with his donkey
    _viajante(T.em(.655, .148, .062), .043)
    return acaba(T, .8, vario=.08, mao=.00035)


def _viajante(L, z):
    """A man and his donkey, a unit high, seen from far: a few strokes."""
    T = L.T; sopro(T, '#5a2f4a', L.x, L.y - .004, .062, .6, .010)
    for f, c in ((cv([(-.95, .62), (-.55, .66), (-.25, .62), (-.05, .88), (.10, .92), (.22, .74), (.10, .68), (-.05, .52), (-.15, .36), (-.80, .34), (-1.0, .45)], 6), '#6b4a4e'),
            (mo.fita([(-.18, .42), (-.20, .0)], .085), '#6b4a4e'), (mo.fita([(-.32, .42), (-.36, .0)], .085), '#54383f'), (mo.fita([(-.78, .42), (-.74, .0)], .085), '#6b4a4e'),
            (mo.fita([(-.90, .42), (-.94, .0)], .085), '#54383f'), (mo.fita([(-.02, .86), (-.10, 1.12)], .07), '#6b4a4e'),
            (cv([(-.72, .70), (-.36, .70), (-.34, .40), (-.74, .40)], 4), '#b5432f')): L.forma(f, c, z, .003, .006, linha=(LF * .7 / L.k, TINTA))
    for f, c in ((mo.fita([(.52, .5), (.42, .0)], .11), '#7a4030'), (mo.fita([(.58, .5), (.72, .0)], .11), '#7a4030'),
            (cv([(.42, 1.0), (.70, 1.0), (.76, .34), (.38, .34)], 4), LINHO), (bola(.57, 1.15, .12, .14), '#7a4030'),
            (cv([(.44, 1.10), (.44, 1.28), (.60, 1.32), (.66, 1.24), (.56, 1.20), (.52, 1.02)], 5), TINTA), (mo.fita([(.94, 1.3), (.94, .0)], .035), '#54383f'),
            (mo.fita([(.62, .92), (.92, .80)], .08), '#7a4030')): L.forma(f, c, z + .001, .003, .006, linha=(LF * .7 / L.k, TINTA))


def _rosto_rei(L, z):
    """The king's face of the great stone from the front, a unit from the chin to the crown, in its cloth; every plane of it cut large."""
    T = L.T; ST, CL, SB, LZ = '#d08f5c', '#e6ac72', '#7a3f45', '#ffd592'; lf, ln = LF / L.k, LN / L.k; w = lambda x, y: L.p([(x, y)])[0]
    def ar(cor, x, y, r, a, ry=None, g=0., d=None): p = w(x, y); sopro(T, cor, p[0], p[1], r * L.k, a, None if ry is None else ry * L.k, g, dentro=d)
    # the cloth: wings of it at the sides, the two lappets
    toca = esp([(0, .60), (.17, .585), (.31, .50), (.395, .345), (.46, .13), (.555, -.10), (.640, -.29), (.625, -.375), (.50, -.40), (.36, -.36), (.0, -.34)])
    L.forma(toca, ('#c98650', '#8f5048', (0, .5), (0, -.35)), z, .012, .05, linha=(ln, TINTA))
    with L.dentro(toca):
        for i in range(24):                                          # the folds run out from the brow; the paint of the old kings still in some of them
            y = .56 - i * .040; q = ab([(-.72, y - .30), (-.45, y - .10), (-.20, y + .045), (0, y + .075), (.20, y + .045), (.45, y - .10), (.72, y - .30)], 6); c = ('#3d5a86', '#c98f4a')[i % 2]
            L.forma(mo.fita(q, .0205, (0, 0)), c if g_(i) > .25 else '#b87b50', z + .0016, .009, .05, linha=(lf * .6, '#6a3a40'))
    for s in (1, -1):
        f = [(s * a, b) for a, b in cv([(.300, -.20), (.395, -.29), (.405, -.60), (.400, -.90), (.20, -.92), (.185, -.62), (.200, -.36)], 6)]
        L.forma(f, '#c08050', z + .010, .008, .03, linha=(ln, TINTA))
        with L.dentro(f):
            for i in range(20): y = -.24 - i * .036; L.forma(mo.fita([(s * .15, y), (s * .30, y + .012), (s * .45, y)], .0185, (0, 0)),
                    ('#3d5a86', '#c98f4a')[i % 2] if g_(i + 40 * s) > .3 else '#b87b50', z + .0115, .006, .03, linha=(lf * .6, '#6a3a40'))
        o = [(s * a, b) for a, b in cv([(.300, .085), (.350, .150), (.405, .140), (.405, .050), (.370, -.045), (.325, -.105), (.298, -.05)], 7)]
        L.forma(o, (CL, SB, (s * .36, .12), (s * .33, -.1)), z + .014, .008, .02, linha=(ln, TINTA))
        L.linha(ab([(s * .325, .08), (s * .365, .112), (s * .378, .05), (s * .345, -.02), (s * .33, -.06)]), lf * 1.4, SB, .8)
    rosto = esp([(0, -.500), (.085, -.490), (.170, -.435), (.245, -.335), (.292, -.20), (.312, -.03), (.315, .13), (.300, .28), (.27, .36), (0, .39)])
    L.forma(rosto, (ST, mix(ST, SB, .45), (0, .25), (0, -.5)), z + .012, .022, .10, linha=(ln, TINTA)); t = T.tom[-1]; d = L.p(rosto)
    # planes: the brow, the hollows of the eyes, the cheeks, the light of the sand from below
    for s in (1, -1):
        ar(SB, s * .135, .125, .125, .55, .070, 0, d); ar(CL, s * .195, -.09, .105, .8, .075, s * .4, d); ar(SB, s * .30, -.10, .09, .50, .30, 0, d)
        ar(SB, s * .115, -.235, .055, .40, .085, s * -.5, d)
        musculo(L, [(s * a, b) for a, b in cv([(.075, .0), (.15, .035), (.255, .0), (.265, -.10), (.19, -.18), (.11, -.14)], 6)], z + .0125, t, .020, .05)
    ar(LZ, 0, .27, .20, .35, .07, 0, d); ar(LZ, 0, -.42, .14, .45, .05, 0, d)
    # the band on the brow
    fx = [(-.312, .245), (-.20, .285), (0, .300), (.20, .285), (.312, .245), (.303, .330), (.20, .368), (0, .384), (-.20, .368), (-.303, .330)]
    L.ouro(cv(fx, 5), z + .036, .005, .014, linha=(ln * .8, TINTA))
    # the eyes under their long brows
    for s in (1, -1):
        m = lambda P: [(s * a, b) for a, b in P]
        L.forma(m(cv([(.045, .165), (.10, .205), (.19, .215), (.275, .180), (.275, .162), (.19, .188), (.10, .176), (.05, .142)], 6)), '#3d3c5e', z + .035, .005, .012, linha=(lf, TINTA))
        al = m(cv([(.050, .070), (.095, .115), (.150, .128), (.210, .108), (.250, .068), (.200, .042), (.130, .034), (.085, .045)], 7))
        L.forma(al, ('#f2dcb0', '#c99a72', (0, .12), (0, .04)), z + .033, .006, .02, linha=(ln, '#2a1a24'))
        with L.dentro(al): L.mancha(bola(s * .150, .084, .043), '#5a3228'); L.mancha(bola(s * .150, .084, .024), '#1c1014'); L.mancha(bola(s * .150 + .016, .100, .009), '#fff2cc')
        L.linha(m(ab([(.040, .062), (.090, .118), (.150, .135), (.215, .113), (.262, .070), (.312, .062)])), [lf * 1.2, ln * 1.5, ln * 1.5, ln * 1.4, ln * 1.1, lf], '#2a1a24', .6)
        L.linha(m(ab([(.060, .050), (.130, .026), (.205, .034), (.258, .062)])), lf * 1.5, '#2a1a24', .5)
        L.linha(m(ab([(.075, .148), (.15, .163), (.235, .138)])), lf, SB, .6)
    # the nose, whole; the mouth that knows
    nz = esp([(0, .135), (.026, .10), (.030, .0), (.045, -.065), (.074, -.110), (.066, -.142), (.030, -.140), (0, -.152)])
    L.forma(nz, (CL, mix(ST, SB, .25), (0, .05), (0, -.15)), z + .034, .014, .035, linha=(lf, SB)); ar(LZ, 0, -.075, .032, .9, .055, 0, L.p(nz))
    for s in (1, -1): L.mancha(bola(s * .034, -.138, .016, .008, s * .3), '#4a2430'); L.linha(ab([(s * .070, -.105), (s * .086, -.125), (s * .070, -.148)]), lf * 1.3, SB,
            .7); L.linha(ab([(s * .092, -.150), (s * .135, -.205), (s * .142, -.250)]), [lf * .4, lf * 1.3, lf * .3], SB, .6)
    L.forma(esp([(0, -.203), (.022, -.196), (.060, -.204), (.112, -.228), (.05, -.236), (0, -.234)], 6), '#a5504a', z + .035, .006, .012, linha=(lf * .8, SB))
    L.forma(esp([(0, -.236), (.05, -.238), (.108, -.230), (.070, -.268), (0, -.282)], 6), '#c0685a', z + .035, .008, .015, linha=(lf * .8, SB))
    L.linha(ab([(-.122, -.222), (-.06, -.236), (0, -.235), (.06, -.236), (.122, -.222)]), lf * 2.0, '#4a2028', .8)
    ar(SB, 0, -.305, .05, .55, .016, 0, d)
    # the beard of the kings
    b = esp([(0, -.445), (.052, -.450), (.066, -.70), (.082, -.93), (0, -.955)], 6); L.forma(b, '#3d5a86', z + .036, .010, .03, linha=(ln, TINTA))
    with L.dentro(b):
        for i in range(15): y = -.47 - i * .034; L.ouro(mo.fita(ab([(-.10, y + .022), (0, y - .006), (.10, y + .022)], 5), .012, (0, 0)), z + .0375, .008, .02)
    # the years: courses of the stone, cracks, what the wind took
    with L.dentro(rosto):
        for y in (-.36, -.165, .02, .225): L.linha(ab([(-.34, y + .012), (-.1, y - .008), (.12, y + .006), (.34, y + .012)]), lf * .8, SB, .5, alfa=.35)
        L.linha([(-.30, .02), (-.245, -.02), (-.255, -.07), (-.215, -.115), (-.225, -.16)], [lf * 1.8, lf, lf * .4], SB, .9)
        L.linha([(.235, -.35), (.20, -.30), (.215, -.26)], [lf * 1.8, lf, lf * .4], SB, .9)
    # the cobra on the brow, gold
    c = L.em(0, .315, .30); c.ouro(mo.fita(ab([(0, -.22), (.05, -.10), (-.03, .02), (0, .16)]), [.10, .11, .11, .12]), z + .040, .005, .01, linha=(LF / c.k, TINTA))
    c.ouro(esp([(0, .02), (.12, .08), (.20, .26), (.17, .46), (.08, .58), (0, .60)], 6), z + .041, .006, .015, linha=(LF * 1.2 / c.k, TINTA))
    c.forma(esp([(0, .08), (.065, .14), (.10, .28), (.07, .44), (0, .48)], 6), LAPIS, z + .043, .003, .01, linha=(LF * .8 / c.k, TINTA))
    c.ouro(esp([(0, .46), (.075, .50), (.085, .60), (.045, .68), (0, .70)], 6), z + .046, .005, .012, linha=(LF / c.k, TINTA))
    [c.mancha(bola(s * .042, .60, .016), '#7a1410') for s in (1, -1)]


g_ = lambda i: float(np.random.default_rng(int(abs(i) * 7 + 3)).uniform())                                 # (a number of its own for each fold)


# ------------------------------ bennu ------------------------------
def bennu():
    """The first dawn: out of the still green water one stone of gold, and on it the heron of the sun, its quills already flame."""
    T = nova('#1f6a6a', 61); g = np.random.default_rng(14); AG = .235
    faixa_cor(T, [(0, '#f8d487'), (.12, '#a9cf9f'), (.38, '#3f9a94'), (.75, '#1c5f70'), (1, '#153c58')], 0, AG, 0, .9)
    # the edge of the sun on the water's rim, its rays through the whole sky
    for i in range(-9, 10): a = pi / 2 + i * .165; T.mancha([(.40 + .17 * cos(a - .016), AG + .17 * sin(a - .016)), (.40 + 1.2 * cos(a - .040), AG + 1.2 * sin(a - .040)),
            (.40 + 1.2 * cos(a + .040), AG + 1.2 * sin(a + .040)), (.40 + .17 * cos(a + .016), AG + .17 * sin(a + .016))], '#f6dd90', .17)
    sopro(T, '#ffe7a0', .40, AG, .40, .85); T.ouro(bola(.40, AG, .155, n=70), .001, .006, .06, linha=(LN, '#a5501f')); sopro(T, '#ffb14a', .42, .52, .40, .45)
    for x, y, r in ((.215, .845, .006), (.70, .80, .0065), (.755, .66, .005), (.055, .66, .005), (.60, .87, .005)): estrela(T, x, y, r, .001)
    # the water of the beginning
    T.forma(caixa(-.1, -.1, .9, AG), ('#2f8f8a', '#0f3f4c', (0, AG), (0, 0)), .001, .001, .01)
    sopro(T, '#ffd678', .40, AG, .30, .85, .050, 0, dentro=caixa(-.1, -.1, .9, AG)); sopro(T, '#ff9a42', .40, .13, .20, .55, .10, 0, dentro=caixa(-.1, -.1, .9, AG))
    ep.ziguezague(T, -.02, .82, .012, AG - .012, .0205, .040, .0042, .0026, '#0c3440', 3, .75)
    for i in range(16): y = AG - .008 - i * .0125; w = .13 * (1 - i / 22) * g.uniform(.5, 1.1); T.linha([(.40 - w, y), (.40 + w * g.uniform(.6, 1.1), y)], [.0005, .0030, .0005],
            '#ffe9ac', .2, alfa=.85)
    # the stone: a small pyramid of gold on its step, marks cut in it
    X = .405; pd = [(X - .185, .055), (X + .185, .055), (X + .060, .262), (X - .060, .262)]; sopro(T, '#08262e', X, .050, .26, .8, .030)
    T.forma([(X - .215, .030), (X + .215, .030), (X + .200, .066), (X - .200, .066)], '#c4814a', .010, .006, .015, linha=(LN, TINTA))
    T.ouro(pd, .014, .004, .012, linha=(LN, TINTA)); T.forma([(X + .035, .058), (X + .182, .058), (X + .058, .258), (X + .020, .258)], None, .0135, .004, .012)
    T.linha([(X + .035, .060), (X + .020, .258)], .0022, '#8a5a20', .5)
    for j in range(3):
        for i in range(3 + (2 - j)): L = T.em(X - .112 + .016 * j + i * .036, .082 + j * .055, .034); _marca(L, (i * 3 + j * 5) % 7, .0165)
    # the heron. The farther wing, the plumes of the tail
    L = T.em(X + .030, .262, .505, 0, True); L.z0 = 0
    _asa_fogo(L, (.05, .47), (.17, .74), (.02, 1.02), (2.75, 1.78), (.36, .44, .40), .010, True)
    for i, (a, c, w, k) in enumerate(((-2.62, .60, .085, 0), (-2.42, .66, .090, 1), (-2.22, .62, .085, 2), (-2.02, .52, .080, 0))): _pluma_fogo(L,
            (-.20 + i * .022, .33 - i * .012), a, c, w, k, .016 + i * .0006, -.5)
    # the legs, then the body with its long neck
    for hx, kx, px, c, z in ((.03, .075, .055, '#a8641f', .016), (-.02, .005, -.035, '#e09a35', .019)):
        L.forma(mo.fita([(hx, .30), (kx, .165), (px, .012)], [.048, .026, .026]), c, z, .003, .008, linha=(LN / L.k, TINTA))
        L.forma(bola(kx, .165, .021, .025), c, z + .001, .003, .01, linha=(LF / L.k, TINTA))
        [L.linha([(kx + (px - kx) * u - .012, .165 - .153 * u), (kx + (px - kx) * u + .012, .165 - .153 * u)], LF * .8 / L.k, TINTA, .4) for u in (.2, .35, .5, .65, .8)]
        for d in (.105, .060, -.055): L.forma(mo.fita(ab([(px, .016), (px + d * .6, .014), (px + d, -.008)]), [.026, .020, .008]), c, z + .001, .003, .006, linha=(LF / L.k, TINTA))
    pes = ab([(.10, .44), (.185, .545), (.175, .655), (.110, .735), (.120, .825), (.185, .865)], 9)
    corpo = une(cv([(.165, .50), (.03, .555), (-.13, .505), (-.27, .395), (-.33, .320), (-.20, .290), (-.05, .275), (.08, .300), (.165, .385)], 8), mo.fita(pes, [.19, .150, .098, .072, .064, .066]))
    t = massa(L, corpo, ('#ee7a2a', '#c2331c', (.10, .60), (-.15, .30)), .020, .014, .05); d = L.p(corpo); q = L.p([(.14, .42), (.17, .60), (.13, .78)])
    sopro(T, '#ffd45c', *q[0], .11, .9, .07, dentro=d); sopro(T, '#ffc04a', *q[1], .06, .8, .05, dentro=d); sopro(T, '#ffd45c', *q[2], .05, .9, .05, dentro=d)
    with L.dentro(corpo):
        for j in range(22):                                         # (breast and back in small feathers, row under row; the neck left smooth)
            for i in range(15):
                x, y = -.36 + (i + .5 * (j % 2)) * .044, .62 - j * .019
                if y > .56 + .1 * x or x > .20: continue
                L.linha(ab([(x - .019, y + .012), (x - .008, y - .010), (x + .014, y - .012), (x + .025, y + .006)], 4), LF * .9 / L.k, '#8f2418', .8)
    # the head, its two long plumes, the bill like a lance
    for k, (a, b) in enumerate(((.055, -.05), (.015, .02))): f = mo.fita(ab([(.165, .885), (.05, .900 + a * .4), (-.09, .860 + a), (-.215, .775 + a + b)], 9),
            [.020, .034, .030, .008]); L.ouro(f, .024 + .001 * k, .003, .008, linha=(LF / L.k,
            TINTA)); L.linha(ab([(.14, .888), (.04, .898 + a * .4), (-.09, .858 + a), (-.19, .785 + a + b)], 9), LF * .8 / L.k, '#a5501f', .4)
    hd = cv([(.110, .860), (.125, .905), (.175, .928), (.235, .915), (.285, .888), (.290, .862), (.240, .842), (.175, .832), (.130, .835)], 7)
    massa(L, hd, ('#f59a34', '#d2491f', (.2, .92), (.2, .84)), .027, .008, .02)
    L.ouro(cv([(.268, .896), (.38, .880), (.535, .852), (.385, .853), (.270, .850)], 6), .029, .004, .010, linha=(LN / L.k, TINTA))
    L.linha([(.285, .871), (.50, .855)], LF / L.k, '#6a3410', .6)
    olho_deus(L, .222, .884, .062, '#1f5f6a', '#fff3cf', '#1c0f0e')
    # the nearer wing, over all
    _asa_fogo(L, (.045, .475), (.035, .78), (-.17, 1.02), (3.35, 2.40), (.42, .56, .52), .024)
    # lotus that open because it has come
    for x, y, r, a, k in ((.085, .165, .085, .10, 'azul'), (.725, .150, .095, -.12, 'azul'), (.650, .100, .060, -.05, 'rosa'), (.165, .095, .062, .12, 'rosa')):
        T.linha(ab([(x - a * .1, -.02), (x, y * .5), (x, y)]), .0075, '#1d5a48', .4); q = T.em(x, y, r, a); q.z0 = .012; lotus(q, k, 7, 1.08)
    for x, y, r in ((.045, .075, .070), (.755, .055, .085), (.55, .025, .055)): f = cv([(x - r, y), (x - r * .5, y + r * .20), (x + r * .5, y + r * .20), (x + r, y),
            (x + r * .45, y - r * .20), (x - r * .45, y - r * .20)], 6); T.forma(f, ('#5fa06a', '#1f5a48', (x, y + r * .2), (x, y - r * .2)), .008, .003, .012,
            linha=(LF, '#0c3440')); [T.linha([(x, y - r * .12), (x + d * r, y + r * .10)], .0012, '#14483c', .4) for d in (-.7, -.35, 0, .35, .7)]
    for i in range(34): a, r = g.uniform(.2, 2.9), g.uniform(.20, .46); x, y = .44 + r * cos(a), .50 + r * sin(a) * .9; T.mancha([(x, y + .006), (x + .0026, y), (x, y - .005),
            (x - .0026, y)], ('#ffe9a0', '#ff9a42')[i % 2], .9)
    return acaba(T, .5, vario=.08, mao=.00035)


def _marca(L, k, z):
    """Marks that say nothing in any tongue: cut and filled with blue, red, green."""
    c = (LAPIS, VERM, TURQ)[k % 3]; ln = (LF * .6 / L.k, TINTA)
    f = [bola(0, .5, .34), une(caixa(-.36, .55, .36, .78), caixa(-.10, .1, .10, .6)), cv([(-.4, .3), (0, .75), (.4, .3), (0, .45)], 5),
            une(mo.fita([(-.35, .7), (0, .5), (.35, .7)], .16), mo.fita([(-.35, .35), (0, .15), (.35, .35)], .16)), cv([(-.12, .0), (.12, .0), (.2, .6), (.05, 1.), (-.2, .7)], 5),
            une(bola(0, .72, .2), caixa(-.07, 0, .07, .6), caixa(-.25, .30, .25, .42)), une(caixa(-.38, .62, .38, .76), caixa(-.38, .36, .38, .50), caixa(-.38, .10, .38, .24))][k % 7]
    L.forma(f, c, z, -.001, .004, linha=ln)


def _pluma_fogo(L, b, a, comp, larg, k, z, curva_):
    """A long quill that ends in fire: the feather with its shaft, its edge already in tongues."""
    c0, c1, c2 = (('#a3201c', '#ee6a24', '#ffd35a'), ('#8a1a22', '#e0521f', '#ffc04a'), ('#b5301a', '#f58a2a', '#ffe07a'))[k % 3]; t = np.linspace(0, 1, 16); an = a + curva_ * t ** 1.6; d = comp / 15
    P = np.stack([b[0] + np.concatenate([[0], np.cumsum(np.cos(an[1:]))]) * d, b[1] + np.concatenate([[0], np.cumsum(np.sin(an[1:]))]) * d], 1)
    n = np.stack([-np.sin(an), np.cos(an)], 1); lin_ = (LF / L.k, '#5a1216')
    W = lambda u: larg * (.50 + .50 * min(1, u * 3)) * max(0, 1 - u ** 3.2) ** .7 + larg * .015
    for j, (r, q) in enumerate(((-.42, .30), (.40, .26), (.02, .42))): mecha(L, P[12], an[12] + r, comp * q, larg * .60, (c1, c1, c2)[j], z - .0008 + j * .0001, (.9, -.9, .7)[j],
            LF * .8, ('#ffb03a', '#ffb03a', '#fff3b8')[j])   # (the end of it is fire)
    for u, s in ((.52, 1), (.60, -1), (.70, 1), (.78, -1)):                 # (tongues that leave the edge)
        i = int(u * 15); mecha(L, P[i] + n[i] * s * W(u) * .20, an[i] + s * .30, comp * .30 * (1.25 - u * .5), larg * .52, c1, z - .0004, -s * .65, LF * .8, c2)
    f = mo.fita(P, W, (0, 0)); L.forma(f, (c0, c2, tuple(P[2]), tuple(P[-1])), z, .0035, .010, linha=lin_)
    L.forma(mo.fita(P[5:15], [larg * .10, larg * .42, larg * .30, larg * .02], (0, 0)), (c1, '#fff0b0', tuple(P[5]), tuple(P[-1])), z + .0008, .002, .008)
    with L.dentro(f):
        for i in range(2, 13):
            for s in (1, -1): L.linha([P[i], P[i] + n[i] * s * larg * .5 + (P[i + 1] - P[i]) * 1.2], LF * .55 / L.k, '#7a1a16', .3, alfa=.7)
    L.linha(P[:13], [larg * .12, larg * .08, larg * .03], '#ffe9a8', .4)


def _asa_fogo(L, S, W, T_, a, comp, z, longe=False):
    """The wing of the bird of the sun: quills that burn, two rows of coverts in crimson and sea-green, gold scales on the arm."""
    S_, W_, T2 = (np.array(q, float) for q in (S, W, T_)); n = 13; arc = lambda f: S_ + (W_ - S_) * f / .55 if f < .55 else W_ + (T2 - W_) * (f - .55) / .45
    esc = (lambda c: mix(c, '#4a1a30', .30)) if longe else (lambda c: c)
    for i in range(n - 1, -1, -1): f = .02 + .98 * i / (n - 1); _pluma_fogo(L, arc(f), a[0] + (a[1] - a[0]) * f ** 1.15,
            np.interp(f, [0, .55, .85, 1], [comp[0], comp[1], comp[2], comp[2] * .9]), .072 + .018 * f, i, z + (n - i) * .00022, -.10 + .30 * (f - .5))
    if longe: L.T.mancha(L.p(caixa(-2, -2, 2, 2)), '#000000', 0.)
    cores = dict(rem=[esc('#c2331c'), esc('#e0621f')], ponta=esc('#ffc04a'), ponta1=esc('#ffd987'), ponta1_de=.72, cob=[esc('#a3201c'), esc('#1f7a78')],
            cob2=[esc('#f0a035'), esc('#2f9a90')], braco=esc('#b5301a'), fio='#ffd987', raque='#ffd987')
    asa(L, S, W, T_, a, [q * .56 for q in comp], (6, 8), cores, z + .004, 1.0, (LF / L.k, TINTA), True, (.0, .06))


# ------------------------------ uraeus ------------------------------
def perfil(L, z, pele, labio='#8f3a2a', iris='#5a3018', kohl=TINTA, sobr=TINTA, ouro=False, tinta=TINTA, pescoco=-.95, branco='#f8f0da', nuca=True):
    """A face from the side, a unit from the crown to the chin, the ear at (0, 0), looking to the right: straight brow, a nose with its bone, full lips, a firm chin."""
    ln, lf = LN / L.k, LF / L.k
    f = cv([(.05, .52), (.235, .47), (.305, .385), (.336, .285), (.334, .205), (.330, .160), (.360, .085), (.402, .005), (.443, -.062), (.448, -.095),
             (.425, -.117), (.386, -.126), (.384, -.146), (.402, -.170), (.428, -.190), (.427, -.210), (.396, -.226), (.420, -.246), (.412, -.278), (.374, -.300),
            (.384, -.335), (.388, -.378), (.362, -.418), (.310, -.432), (.225, -.418), (.150, -.395), (.118, -.47), (.110, -.62), (.120, pescoco), (-.36, pescoco), (-.32,
                    -.60), (-.30, -.2), (-.33, .15), (-.22, .42)], 6)
    if ouro: L.ouro(f, z, .014, .05, linha=(ln, tinta))
    else: L.forma(f, pele, z, .013, .05, linha=(ln, tinta))
    macio(L.T); h = L.k * .019
    for x, y, r, ry, g, a in ((.245, -.060, .115, .090, -.35, 1.), (.215, .205, .150, .045, .05, .55), (.395, -.055, .035, .100, .45, .8), (.365, -.355, .060, .070, 0, .7),
            (.300, .090, .040, .060, .2, -.55), (.265, -.235, .060, .060, 0, -.45), (.05, -.20, .10, .12, 0, .35)): monte(L, x, y, r, h * a, ry, g)
    for P, w in (([(.386, -.128), (.355, -.112), (.345, -.075), (.362, -.050)], 1.2), ([(.338, -.135), (.312, -.185), (.318, -.225)], .9),
            ([(.150, -.392), (.060, -.33), (.0, -.235), (-.02, -.16)], 1.)): L.linha(ab(P), np.array([1.2, 1., .3]) * lf * w, mix(tinta, '#8a5a20', .35) if ouro else tinta, .8)
    L.mancha(bola(.405, -.112, .017, .008, .25), '#3a1c10')
    # the lips
    L.forma(cv([(.330, -.218), (.372, -.193), (.402, -.176), (.428, -.190), (.427, -.210), (.396, -.225), (.36, -.224)], 5), labio, z + .003, .012, .03, linha=(lf * .8, tinta))
    L.forma(cv([(.330, -.220), (.37, -.229), (.396, -.228), (.420, -.246), (.408, -.274), (.372, -.268)], 5), mix(labio, '#f0b090', .22), z + .003, .012, .03, linha=(lf * .8, tinta))
    # the eye, long, and its brow
    al = cv([(.082, .082), (.125, .128), (.190, .146), (.255, .126), (.312, .078), (.250, .052), (.180, .046), (.120, .060)], 7); L.forma(al, branco, z + .004, .008, .03, linha=(ln, kohl))
    with L.dentro(al): L.mancha(bola(.208, .096, .049), iris); L.mancha(bola(.208, .096, .029), '#0e0a0a'); L.mancha(bola(.224, .114, .011),
            '#fffdf2'); L.mancha(cv([(.295, .09), (.32, .08), (.295, .066)], 4), '#c4694a')
    L.linha(ab([(-.110, .078), (-.02, .072), (.080, .082), (.125, .133), (.190, .152), (.258, .130), (.322, .074)], 8), np.array([1.6, 2.6, 2.2, 2.4, 2.6, 2.2, .8]) * lf, kohl, .6)
    L.linha(ab([(.075, .078), (.120, .054), (.180, .040), (.252, .046), (.318, .076)]), np.array([1.2, 1.7, 1.7, 1.4, .8]) * lf, kohl, .5)
    L.forma(mo.fita(ab([(-.110, .180), (.0, .195), (.110, .235), (.210, .248), (.318, .210)], 8), [.018, .032, .040, .038, .014]), sobr, z + .012, .003, .01, linha=(lf * .8, tinta))


def orelha(L, z, cor, ouro=False, tinta=TINTA):
    f = cv([(-.075, .07), (-.045, .125), (.02, .125), (.050, .065), (.040, -.01), (.015, -.065), (.0, -.130), (-.035, -.140), (-.055, -.08), (-.070, .0)], 7)
    if ouro: L.ouro(f, z, .010, .02, linha=(LN / L.k, tinta))
    else: L.forma(f, cor, z, .010, .02, linha=(LN / L.k, tinta))
    fio(L, [(-.045, .05), (-.02, .095), (.020, .085), (.025, .03), (-.005, -.02), (-.015, -.06)], LF * 1.4, mix(tinta, '#8a5a20', .3), .9); L.mancha(bola(-.018, -.108, .010), '#5a3010')


def uraeus():
    """The brow of the king: his face of gold, and over it she who stands awake for him — the hood wide, the fire already gone from her mouth."""
    T = nova('#123080', 71); g = np.random.default_rng(22); L = T.em(.235, .285, .520)
    faixa_cor(T, [(0, '#0b2064'), (.5, '#1c48a8'), (1, '#0c2470')], 0, 0, 0, .9)
    for i in range(24): x, y = g.uniform(.0, .8), g.uniform(.30, .88); estrela(T, x, y, g.uniform(.0045, .0085), .0008, g.uniform(-.2, .2))
    # the fire: great curls of it, down and to the right, over whatever dared
    sopro(T, '#ff8a2a', .66, .50, .42, .75); sopro(T, '#ffd35a', .60, .70, .22, .6)
    _jorro(T, g)
    # the headcloth, blue and gold; the face
    tras = cv([(.262, .425), (.20, .53), (.02, .615), (-.20, .585), (-.36, .44), (-.43, .20), (-.45, -.12), (-.52, -.42), (-.62, -.70), (.10, -.80), (.12, -.40), (.10, .1)], 7)
    L.forma(tras, LAPIS, .012, .012, .04, linha=(LN / L.k, TINTA))
    with L.dentro(tras):
        for i, P in enumerate(entre([(.32, .46), (.02, .66), (-.40, .66)], [(.16, -.52), (-.20, -.74), (-.80, -.86)], 19)): L.ouro(mo.fita(ab(P, 8), .0335, (0, 0)), .0145, .011,
                .04, linha=(LF * .7 / L.k, TINTA))
    colar(T.em(0, 0), .205, .100, .06, .205, .013, pi * 1.0, pi * 2.06, (TURQ, VERM, LAPIS2, OCRE2, TURQ, VERM), LAPIS2, ry=.85, passo=.016)
    perfil(L, .018, None, '#b5532e', '#2a1a14', LAPIS, LAPIS, True, '#2a160c'); T2 = L.T
    capuz = cv([(.345, .375), (.290, .485), (.15, .580), (-.04, .615), (-.24, .560), (-.375, .40), (-.43, .14), (-.46, -.16), (-.54, -.48), (-.64, -.78), (-.20, -.80),
            (-.18, -.40), (-.15, -.05), (-.125, .16), (-.10, .315), (.02, .395), (.18, .405)], 7)
    L.forma(capuz, LAPIS, .0305, .010, .045, linha=(LN / L.k, TINTA)); macio(T)
    with L.dentro(capuz):
        for i, P in enumerate(entre([(.36, .42), (.02, .66), (-.42, .64)], [(.04, -.40), (-.20, -.66), (-.80, -.90)], 23)): L.ouro(mo.fita(ab(P, 8), .0300, (0, 0)), .0320, .010,
                .045, linha=(LF * .7 / L.k, TINTA))
    frente = cv([(-.02, .06), (-.09, .10), (-.20, .0), (-.22, -.30), (-.24, -.60), (.02, -.64), (.055, -.40), (.02, -.15)], 7); L.forma(frente, LAPIS, .034, .009, .03, linha=(LN / L.k, TINTA))
    with L.dentro(frente):
        for i in range(12): y = .06 - i * .062; L.ouro(mo.fita(ab([(-.28, y - .012), (-.08, y + .012), (.10, y - .016)], 6), .029, (0, 0)), .0358, .007, .03, linha=(LF * .7 / L.k, TINTA))
    orelha(L.em(.015, .035, 1.12), .040, None, True, '#2a160c')
    L.ouro(mo.fita(ab([(-.12, .185), (-.10, .31), (.02, .385), (.18, .395), (.335, .340)], 8), [.050, .062, .066, .066, .060], (0, 0)), .038, .006, .014, linha=(LN / L.k, TINTA))
    fio(L, [(-.11, .22), (-.085, .31), (.03, .372), (.18, .380), (.32, .330)], LF, '#8a5a20', .5)
    for i in range(9): q = ab([(-.105, .245), (-.075, .325), (.03, .388), (.18, .398), (.31, .352)], 9)[2 + i * 4]; L.forma(bola(q[0], q[1], .0125), (VERM, TURQ, LAPIS2)[i % 3],
            .042, .003, .006, linha=(LF * .6 / L.k, TINTA))
    # the beard of the gods, tied under the chin
    b = cv([(.285, -.425), (.372, -.418), (.400, -.52), (.445, -.72), (.36, -.74), (.310, -.58)], 6); L.forma(b, LAPIS, .028, .009, .03, linha=(LN / L.k, TINTA))
    with L.dentro(b): [L.ouro(mo.fita(ab([(.24, y + .03), (.36, y), (.48, y + .035)], 5), .014, (0, 0)), .0295, .008, .02) for y in np.arange(-.76, -.40, .036)]
    fio(L, [(.300, -.420), (.190, -.360), (.080, -.200), (.045, -.085)], LN * 1.2, LAPIS, .5)
    _naja(T.em(.400, .462, .46), .042)
    return acaba(T, .5, vario=.08, mao=.00035)


def _lingua(T, O, a, comp, larg, onda, fase, cores, z, cai=0.):
    """One long tongue of fire from O: it waves as it goes, wide past its middle, and ends in a point; the same again within it, brighter, twice."""
    t = np.linspace(0, 1, 34); an = a + cai * t + onda * np.sin(fase + t * 7.2) * t ** .6; d = comp / 33
    P = np.array(O) + np.stack([np.concatenate([[0], np.cumsum(np.cos(an[1:]))]), np.concatenate([[0], np.cumsum(np.sin(an[1:]))])], 1) * d; n = np.stack([-np.sin(an), np.cos(an)], 1); L = T.em(0, 0)
    W = lambda k: lambda u: larg * k * (.10 + 1.55 * u ** .9) * max(0, 1 - u) ** .62 + .0014
    for u, s in ((.46, 1), (.58, -1), (.72, 1)):                      # (small ones that leave its edges)
        q = int(u * 33); mecha(L, P[q] + n[q] * s * W(1)(u) * .22, an[q] + s * .30, comp * .30, larg * .55, cores[0], z - .0003, s * 1.3, LF * .8, cores[1])
    T.forma(mo.fita(P, W(1)), (cores[0], cores[1], tuple(P[4]), tuple(P[-3])), z, .006, .018, linha=(LF, '#5a1012'))
    for k, m, c, e in ((.62, 30, cores[2], .0012), (.30, 26, cores[3], .0022)): T.forma(mo.fita(P[:m], lambda u, k=k, m=m: W(k)(u * m / 33) * max(0, 1 - u ** 4)), c, z + e, .004, .012)


def _jorro(T, g):
    """The fire she spits: long tongues out of one point, falling past the king's face on whatever dared."""
    O = (.546, .800); R, M, C = ('#8f1a1c', '#c8381a', '#ec6a22', '#ff9a30'), ('#b52a1a', '#e2571c', '#ff8f28', '#ffc850'), ('#d8481c', '#ff8a2a', '#ffc548', '#fff3b8')
    for a, comp, larg, onda, fase, c, z, cai in ((-.30, .40, .060, .55, 2.6, R, .012, -.10), (-1.36, .56, .066, .42, .4, R, .012, .14), (-.62, .62, .074, .50, .2, R, .0128, -.50),
             (-1.10, .66, .078, .46, 3.4, R, .0134, -.18), (-.46, .44, .058, .52, 5.0, M, .0170, -.35),
                                                    (-1.24, .46, .056, .46, 2.2, M, .0172, .10), (-.84, .56, .070, .50, 1.4, M, .0180, -.35), (-.68, .38, .050, .50, 3.6, C, .0215,
                                                            -.35), (-1.04, .36, .046, .48, 5.6, C, .0217, .0)): _lingua(T, O, a, comp, larg, onda, fase, c, z, cai)
    T.forma(mo.fita(ab([(.536, .806), (.575, .775), (.605, .730), (.622, .670)]), [.006, .018, .024, .003]), ('#fffbe2', '#ffd35a', (.54, .80), (.62, .68)), .0245, .003, .010)
    sopro(T, '#fff3b8', .556, .792, .045, .8)
    for i in range(34): r, a = g.uniform(.24, .70), g.uniform(-1.62, -.25); x, y = O[0] + r * cos(a), O[1] + r * sin(a); T.mancha([(x, y + .008), (x + .0034, y), (x, y - .006),
            (x - .0034, y)], ('#ffe07a', '#ff8a2a')[i % 2])


def _naja(L, z):
    """The cobra rearing, a unit high from the brow: the hood from the front, plate by plate, the head from the side, the jaws open."""
    ln, lf = LN / L.k, LF / L.k
    # her body goes back over the king's cloth, in two slow turns
    cd = ab([(-.80, .02), (-.66, .118), (-.50, .118), (-.34, .100), (-.20, .150), (-.08, .115), (.0, .01)], 10)
    f = mo.fita(cd, [.012, .040, .058, .070, .082, .095, .10]); L.ouro(f, z - .003, .009, .022, linha=(ln, TINTA))
    with L.dentro(f): [L.linha([cd[i] + [-.02, -.06], cd[i] + [.004, .0], cd[i] + [-.02, .06]], lf, '#7a4a18', .6) for i in range(4, len(cd) - 6, 2)]
    cap = cv([(-.045, -.03), (.065, -.03), (.095, .10), (.185, .24), (.235, .42), (.210, .60), (.130, .715), (.035, .745), (-.070, .710), (-.150, .595), (-.170, .42), (-.115, .24), (-.045, .10)], 8)
    L.ouro(cap, z, .012, .05, linha=(ln, TINTA))
    ve = ab([(.010, -.03), (.020, .12), (.034, .30), (.034, .48), (.030, .66)], 9)
    with L.dentro(cap):
        for s in (1, -1):                                           # (feather-shaped cells of stone set in gold, three deep on each side)
            for r in range(3):
                for i in range(14):
                    y = .085 + i * .046 + .012 * r; mx = np.interp(y, [.0, .24, .42, .60, .72], [.05, .165, .200, .175, .08]); x0 = .034 + s * (.052 + r * .050); x1 = x0 + s * .040
                    if .052 + r * .050 + .030 > mx: continue
                    L.forma(cv([(x0, y), (x1, y + .022), (x1, y + .052), (x0, y + .034)], 3), ((LAPIS, TURQ, VERM), (TURQ, LAPIS2, LAPIS), (VERM, TURQ, LAPIS2))[r][i % 3],
                            z + .006, .004, .008, linha=(lf * .6, TINTA))
    vf = mo.fita(ve, [.075, .082, .092, .094, .086], (0, 0)); L.ouro(vf, z + .010, .008, .025, linha=(lf, TINTA))
    with L.dentro(vf):
        for i in range(19): y = -.01 + i * .037; L.forma([(-.06, y), (.12, y + .006), (.12, y + .020), (-.06, y + .014)], (VERM if i % 3 == 1 else '#e8cf96'), z + .0115, .007, .02,
                linha=(lf * .6, TINTA))
    # the head
    qx = cv([(.02, .705), (.075, .690), (.130, .690), (.205, .660), (.262, .636), (.276, .650), (.225, .690), (.155, .728), (.08, .745)], 6)
    L.ouro(qx, z + .012, .006, .015, linha=(ln, TINTA))
    L.forma(cv([(.09, .735), (.17, .712), (.250, .655), (.225, .700), (.16, .745), (.10, .765)], 5), '#7a1512', z + .011, .002, .01)
    hd = cv([(-.075, .690), (-.080, .770), (-.030, .842), (.050, .868), (.130, .862), (.215, .846), (.285, .822), (.308, .795), (.290, .772), (.215, .765), (.150, .752),
            (.095, .735), (.030, .690)], 7)
    L.ouro(hd, z + .016, .012, .035, linha=(ln, TINTA))
    for x, y in ((.265, .775), (.232, .770)): dente(L, x, y, .055, .020, z + .017)
    with L.dentro(hd):
        for j in range(3):
            for i in range(6): x, y = -.055 + i * .034 + .017 * (j % 2), .835 - j * .034 - .002 * i; (.02 < x < .13 and j == 0) or L.linha(ab([(x - .014, y + .008), (x, y - .010),
                    (x + .014, y + .008)], 4), lf * .8, '#7a4a18', .5)
        L.linha(ab([(-.05, .720), (.02, .752), (.10, .775), (.20, .787), (.29, .790)]), lf * 1.3, '#7a4a18', .7)
    L.forma(cv([(.070, .806), (.098, .838), (.148, .838), (.180, .812), (.146, .796), (.102, .794)], 6), ('#ff5a2a', '#8a1010', (.13, .825), .05), z + .027, .006, .01, linha=(ln * .9, '#1c0f0e'))
    L.mancha(bola(.128, .817, .008, .018), '#1c0808'); L.mancha(bola(.116, .826, .006), '#fff2d0')
    traco(L, [(.045, .82), (.095, .858), (.160, .856), (.205, .825)], LN * 1.1, LAPIS, .6); L.mancha(bola(.278, .806, .007), '#3a1c0c')


# ------------------------------ khepri ------------------------------
def khepri():
    """Morning, as it is made: the beetle of lapis, its wings open, puts the sun up from between the two hills."""
    T = nova('#f0cfae', 81); g = np.random.default_rng(31); X = .40
    faixa_cor(T, [(0, '#f29a72'), (.22, '#f7c49a'), (.60, '#f6dfc0'), (1, '#dcb9b4')], 0, .10, 0, .9); SX, SY = X, .715
    for i in range(36):
        a = i * 2 * pi / 36
        T.mancha([(SX + .13 * cos(a - .030), SY + .13 * sin(a - .030)), (SX + .9 * cos(a - .040), SY + .9 * sin(a - .040)), (SX + .9 * cos(a + .040), SY + .9 * sin(a + .040)),
                (SX + .13 * cos(a + .030), SY + .13 * sin(a + .030))], '#fff0c0', .30)
    sopro(T, '#fff2b0', SX, SY, .30, .9)
    # the two hills of the horizon, the desert's red, the green at their feet, the river
    for s in (-1, 1):
        f = cv([(X + s * .50, -.05), (X + s * .50, .25), (X + s * .40, .285), (X + s * .27, .270), (X + s * .17, .200), (X + s * .09, .135), (X + s * .03, .115), (X + s * .03, -.05)], 7)
        T.forma(f, ('#d9764c', '#a8432f', (0, .28), (0, .08)), .003, .008, .05, linha=(LN, TINTA))
        with T.dentro(f):
            for i in range(60): x, y = X + s * g.uniform(.06, .42), g.uniform(.08, .28); T.mancha(bola(x, y, .0026), ('#7a2a22', '#f2b27a')[i % 2], .9)
            T.linha(ab([(X + s * .45, .27), (X + s * .27, .255), (X + s * .17, .185), (X + s * .06, .118)]), .0045, '#ffc890', 0)
    T.forma(caixa(-.1, -.1, .9, .112), ('#3f9a9a', '#1f5f74', (0, .11), (0, 0)), .006, .002, .01, linha=(LN, TINTA))
    ep.ziguezague(T, -.02, .82, .012, .098, .0215, .044, .0045, .0028, '#174a5c', 3, .8); sopro(T, '#ffe2a0', X, .09, .16, .75, .05, dentro=caixa(-.1, -.1, .9, .112))
    for s in (-1, 1):
        for k, (d, y, r) in enumerate(((.355, .200, .046), (.305, .165, .040), (.395, .155, .040), (.262, .140, .034), (.345, .120, .034))): papiro(T, X + s * d, .060, y, r,
                s * .006, 1., .95, k + 3 * (s > 0), .008)
    # the wings: from the shoulders, their tips turned up; three ranks of feathers
    B = T.em(X, .360, 1.)
    for s in (-1, 1):
        L = T.em(X, .366, .462, 0, s < 0)
        cores = dict(rem=[LAPIS, '#2f7f8f'], ponta='#16223f', ponta1=OCRE2, ponta1_de=.80, cob=[VERM, '#c4694a'], cob2=[TURQ, OCRE2], braco=LAPIS, fio='#e6c27a', raque='#e6c27a')
        asa(L, (.13, .12), (.44, .20), (.735, .54), (-1.72, -.10), (.40, .50, .30), (10, 11), cores, .012, .96, (LF * 1.1 / L.k, TINTA), True, (.10, .42))
    # the legs
    for s in (-1, 1):
        perna = lambda P, W, z: (T.forma(mo.fita([(X + s * a, b) for a, b in P], W), ('#22346a', '#101a3c', (X + s * P[0][0], P[0][1]), (X + s * P[-1][0], P[-1][1])), z, .005,
                .010, linha=(LN, TINTA)))
        perna([(.055, .455), (.112, .520), (.125, .600), (.098, .668)], [.030, .032, .024, .012], .016)
        for u in (.25, .45, .65, .85): p = np.array([(.112, .520), (.125, .600)]); q = p[0] + (p[1] - p[0]) * u; T.forma([(X + s * (q[0] + .010), q[1] - .006),
                (X + s * (q[0] + .028), q[1] + .006), (X + s * (q[0] + .010), q[1] + .008)], '#16223f', .0155, .002, .004, linha=(LF * .7, TINTA))
        perna([(.075, .335), (.150, .270), (.168, .200), (.198, .170)], [.030, .030, .020, .009], .016); perna([(.045, .250), (.082, .190), (.066, .128), (.088, .098)], [.034, .034, .022, .009], .016)
    # the sun he pushes
    T.ouro(bola(SX, SY, .128, n=80), .020, .014, .09, linha=(LN, TINTA))
    T.forma(bola(SX, SY, .100, n=80), ('#ec6a34', '#b5301f', (SX - .03, SY + .04), .13), .027, .014, .09, linha=(LF, TINTA))
    sopro(T, '#ffd08a', SX - .035, SY + .045, .045, .8)
    for i in range(28): a = i * 2 * pi / 28; T.forma(bola(SX + .114 * cos(a), SY + .114 * sin(a), .0052), (LAPIS, TURQ)[i % 2], .035, .002, .004, linha=(LF * .5, TINTA))
    _besouro(T.em(X, .245, .335), .024)
    return acaba(T, .5, vario=.08, mao=.00035)


def _besouro(L, z):
    """The beetle from above, a unit long: the two shut cases with their gold threads, the shield, the head like a toothed spade."""
    ln, lf = LN / L.k, LF / L.k; A, A2, B = '#2a56a8', '#14265a', '#5f8fd0'; T = L.T
    def luz(x, y, r, ry, g_, d, a=.7, c=B): p = L.p([(x, y)])[0]; sopro(T, c, p[0], p[1], r * L.k, a, ry * L.k, g_, dentro=d)
    ab_ = cv([(-.24, .60), (-.32, .44), (-.325, .22), (-.245, .05), (-.10, -.025), (.0, -.035), (.10, -.025), (.245, .05), (.325, .22), (.32, .44), (.24, .60), (0, .63)], 8)
    L.ouro(ab_, z - .002, .010, .03, linha=(ln, TINTA))
    for s in (-1, 1):
        f = [(s * a, b) for a, b in cv([(.008, .595), (.215, .580), (.292, .43), (.295, .23), (.222, .075), (.09, .005), (.008, .0)], 8)]
        L.forma(f, (A, A2, (s * .10, .45), (s * .25, .08)), z, .020, .055, linha=(ln, TINTA)); d = L.p(f); luz(s * .11, .42, .16, .055, 1.45 + .12 * -s, d)
        with L.dentro(f):
            for i in range(1, 6): L.linha(ab([(s * i * .048, .60), (s * i * .054, .38), (s * i * .050, .18), (s * i * .022, .0)]), [lf * .8, lf * 1.3, lf * 1.3, lf * .6], '#e6c27a', .6)
    L.ouro(mo.fita([(0, .60), (0, .0)], [.030, .016], (0, 0)), z + .016, .004, .008, linha=(lf * .8, TINTA))
    f = cv([(-.255, .600), (-.285, .700), (-.215, .790), (-.09, .815), (.09, .815), (.215, .790), (.285, .700), (.255, .600), (.10, .575), (-.10, .575)], 8)
    L.forma(f, (A, A2, (0, .78), (0, .58)), z + .008, .018, .045, linha=(ln, TINTA)); luz(-.10, .735, .13, .035, .1, L.p(f), .75)
    fio(L, [(-.262, .640), (-.10, .612), (.10, .612), (.262, .640)], LF * 1.3, '#e6c27a', .5)
    [L.ouro(bola(x, y, .017), z + .026, .003, .006, linha=(lf * .7, TINTA)) for x, y in ((-.175, .69), (.175, .69), (0, .735))]
    f = cv([(-.150, .800), (-.185, .870), (-.150, .885), (-.135, .930), (-.090, .925), (-.060, .968), (-.020, .955), (0, .985), (.020, .955), (.060, .968), (.090, .925),
            (.135, .930), (.150, .885), (.185, .870), (.150, .800), (0, .785)], 4)
    L.forma(f, ('#2f62b4', A2, (0, .95), (0, .80)), z + .006, .014, .03, linha=(ln, TINTA)); L.linha(ab([(-.10, .835), (0, .868), (.10, .835)]), lf * 1.4, '#e6c27a', .5)
    for s in (-1, 1): L.forma(bola(s * .120, .850, .022, .017), '#ffc04a', z + .018, .004, .006, linha=(lf, TINTA)); L.mancha(bola(s * .120, .850, .009), TINTA)


# ------------------------------ nilo ------------------------------
def palmeira(T, x, y0, y1, r, z=.004, tomba=0., seed=0, cor=('#4f8a4a', '#2c5f3c'), tronco='#8a5f3a'):
    """A date palm: the trunk ring over ring, the fronds leaflet by leaflet, two bunches of dates."""
    g = np.random.default_rng(seed); P = ab([(x, y0), (x + tomba * .35, (y0 + y1) / 2), (x + tomba, y1)], 12); w = r * .16
    T.forma(mo.fita(P, [w * 1.25, w, w * .9], (0, 0)), (tronco, mix(tronco, '#3a2418', .5), (x - w, y0), (x + w * 1.4, y0)), z, .005, w * .5, linha=(LF, TINTA))
    n = int((y1 - y0) / (w * .62))
    for i in range(n): q = P[int((i + .5) / n * (len(P) - 1))]; T.linha([(q[0] - w * .5, q[1] + w * .16), (q[0], q[1] - w * .14), (q[0] + w * .5, q[1] + w * .16)], .0016, '#3a2418', .6)
    c = P[-1]
    for a, k in sorted(((a, g.uniform(.86, 1.08)) for a in np.linspace(-.42, pi + .42, 11)), key=lambda q: -abs(q[0] - pi / 2)):
        t = np.linspace(0, 1, 14); s = -1 if a > pi / 2 else 1; an = a - s * t * (1.15 - .25 * sin(a))
        q = c + np.stack([np.concatenate([[0], np.cumsum(np.cos(an[1:]))]), np.concatenate([[0], np.cumsum(np.sin(an[1:]))])], 1) * r * k / 13
        m = np.stack([-np.sin(an), np.cos(an)], 1); lado = []
        for f in (1, -1):
            for i in range(1, 14): lado.append((i, f))
        fo = [q[0]] + [q[i] + m[i] * r * .15 * sin(min(1., i / 13 * 1.15) * pi * .92) ** .6 for i in range(1,
                14)] + [q[i] - m[i] * r * .15 * sin(min(1., i / 13 * 1.15) * pi * .92) ** .6 for i in range(13, 0, -1)]
        T.forma(fo, (cor[0], cor[1], tuple(c), tuple(q[-1])), z + .002 + .0002 * k, .004, .008, linha=(LF * .8, '#17301f'))
        for i, f in lado: T.linha([q[i] - (q[i] - q[i - 1]) * .8, q[i] + m[i] * f * r * .125 * sin(min(1., i / 13 * 1.15) * pi * .92) ** .6 + (q[i] - q[i - 1]) * .3], .0013, '#17301f', .4)
        T.linha(q, .0024, '#b9c972', .2)
    for s in (-1, 1):
        for i in range(12): u = i / 11; T.forma(bola(c[0] + s * r * (.12 + .05 * (i % 3 - 1)), c[1] - r * (.08 + .30 * u), r * .036), '#a8452a', z + .006, .003, .004, linha=(LF * .5, TINTA))


def casa(T, x, y, w, h, z, gente_=0, cor='#efe2c2'):
    """A house of mud brick, whitewashed, the water already at its door; those who live there are on the roof, and glad."""
    T.forma([(x - w / 2, y - .10), (x + w / 2, y - .10), (x + w * .46, y + h), (x - w * .46, y + h)], (cor, '#c9b184', (x - w * .3, y + h), (x + w * .5, y)), z, .003, .01, linha=(LN * .8, TINTA))
    T.forma(caixa(x - w * .50, y + h - .003, x + w * .50, y + h + .012), '#f8efd6', z + .002, .002, .005, linha=(LF, TINTA))
    for i in range(3): u = x - w * .28 + i * w * .28; T.forma(caixa(u - .010, y + h * .52, u + .010, y + h * .78), '#4a3430', z + .001, -.001, .004,
            linha=(LF * .8, '#a8652b')); T.linha([(u, y + h * .52), (u, y + h * .78)], .0014, '#d9c08a')
    T.linha([(x - w * .47, y + h * .34), (x + w * .47, y + h * .34)], .004, VERM, .3); T.linha([(x - w * .47, y + h * .26), (x + w * .47, y + h * .26)], .003, AZUL2, .3)
    for i in range(gente_):
        u = x + (i - (gente_ - 1) / 2) * w * .34; e = (.050, .042, .052)[i % 3]; q = T.em(u, y + h + .011, e); pele = ('#9a5232', '#c98f58', '#8a4a2c')[i % 3]
        for s in (-1, 1): q.linha(ab([(s * .16, .80), (s * .34, .98), (s * .30, 1.26)]), .11, pele, .3)
        q.forma(cv([(-.20, .84), (.20, .84), (.17, .40), (.28, .0), (-.28, .0), (-.17, .40)], 4), LINHO, z + .003, .002, .005, linha=(LF * .7 / q.k, TINTA))
        q.forma(bola(0, 1.02, .16, .18), pele, z + .003, .003, .005, linha=(LF * .7 / q.k, TINTA))
        q.forma(cv([(-.20, .92), (-.20, 1.12), (0, 1.26), (.20, 1.12), (.14, 1.08), (-.02, 1.12), (-.10, .92)], 4), TINTA, z + .004, .002, .005)


def nilo():
    """He is broad, green as the water at midsummer, papyrus growing on his head; he tips his two jars, and the river comes up among the palms to the roofs."""
    T = nova('#b9c98a', 93); g = np.random.default_rng(17); X, AG = .405, .245
    faixa_cor(T, [(0, '#f1e2a0'), (.30, '#c3d491'), (.70, '#7fb184'), (1, '#4a8a74')], 0, AG, 0, .9); sopro(T, '#fff4be', X, .60, .34, .8)
    # the far bank: fields in strips, thin palms, a small temple; the birds that come with the water
    T.forma(cv([(-.1, .20), (-.1, .335), (.12, .350), (.35, .338), (.60, .352), (.9, .335), (.9, .20)], 7), ('#8fae5a', '#5f8a4a', (0, .35), (0, .25)), .001, .002, .02, linha=(LF, '#3a6a40'))
    for i in range(26): x = -.02 + i * .033; T.linha([(x, .25), (x + .010, .340)], .0018, '#4a7a40', .4)
    for x, y0, y1, r, t, k in ((.055, .24, .535, .115, .010, 3), (.745, .24, .560, .120, -.012, 4), (.165, .27, .435, .060, .006, 5),
            (.655, .27, .440, .062, -.004, 6)): palmeira(T, x, y0, y1, r, .0025, t, k)
    for x, y, k, a, v in ((.60, .800, .115, .30, 0), (.685, .715, .095, .20, 0), (.22, .790, .085, .25, 1)): ep.voa(T.em(x, y, k, -a if v else a, bool(v)), 'branca', 'sobe')
    # the river: up to the houses
    agua = caixa(-.1, -.1, .9, AG); T.forma(agua, ('#3f9f92', '#17586a', (0, AG), (0, .0)), .003, .002, .01, linha=(LN, '#12404c'))
    casa(T, .095, AG - .005, .150, .085, .005, 2); casa(T, .715, AG - .010, .160, .095, .005, 3)
    onda = lambda y: np.array([(x, y + .006 * sin(x * 34 + y * 90)) for x in np.linspace(-.1, .9, 60)])
    f = np.vstack([onda(.232), [(.9, -.1), (-.1, -.1)]]); T.forma(f, ('#3a9a90', '#144e62', (0, .23), (0, .0)), .009, .003, .012, linha=(LN, '#12404c'))
    # the god, out of the water from the belly up
    P1, P2, P3 = '#4f9c86', '#2a6660', '#9fd0a8'; L = T.em(0, 0)
    tras = cv([(X - .02, .770), (X + .070, .755), (X + .100, .690), (X + .102, .600), (X + .118, .515), (X + .04, .50), (X - .03, .58)], 7)
    L.forma(tras, '#1f3f78', .012, .008, .03, linha=(LN, TINTA))
    with L.dentro(tras): [L.linha(ab([(X - .04 + i * .017, .78), (X + .0 + i * .015, .66), (X + .012 + i * .016, .50)]), .0022, '#0f2048', .7) for i in range(10)]
    # the farther and the nearer arm hang from the same broad shoulders
    for s in (-1, 1):
        # the jar
        J = T.em(X + s * .205, .402, .215, s * -2.10)
        jar = cv([(-.115, .52), (-.070, .43), (-.085, .37), (-.205, .24), (-.235, .06), (-.160, -.22), (-.095, -.40), (-.120, -.47), (.120, -.47), (.095, -.40), (.160, -.22),
                (.235, .06), (.205, .24), (.085, .37), (.070, .43), (.115, .52)], 6)
        b = J.p([(0, .52)])[0]; _jorro_agua(T, b, s, AG - .035, .0165)
        J.forma(jar, ('#c9683a', '#7a2f22', (-.1, .1), (.24, 0)), .024, .014, .04, linha=(LN / J.k, TINTA))
        with J.dentro(jar):
            for y, c, e in ((.20, OCRE2, .030), (.135, LAPIS, .055), (.07, OCRE2, .030)): J.linha(ab([(-.3, y + .02), (0, y - .02), (.3, y + .02)]), e, c, .2)
            for i in range(7): x = -.18 + i * .06; J.forma(cv([(x, .0), (x + .026, -.08), (x, -.22), (x - .026, -.08)], 4), (LAPIS, OCRE2)[i % 2], .0245, .013, .04, linha=(LF * .5 / J.k, TINTA))
        J.ouro(mo.fita([(-.125, .505), (.125, .505)], .055, (0, 0)), .036, .004, .008, linha=(LF / J.k, TINTA))
    # the broad body in its linen, the belly that is the good year
    corpo = cv([(X, .592), (X + .085, .588), (X + .150, .566), (X + .172, .520), (X + .150, .455), (X + .146, .385), (X + .168, .310), (X + .160, .220), (X, .195),
            (X - .160, .220), (X - .172, .310), (X - .150, .385), (X - .148, .455), (X - .172, .520), (X - .150, .566), (X - .085, .588)], 7)
    t = massa(L, corpo, (LINHO, '#cfd9b2', (0, .55), (0, .22)), .016, .014, .08)
    sopro(T, P1, X, .30, .125, .34, .085, 0, dentro=corpo); sopro(T, P1, X, .47, .13, .22, .06, 0, dentro=corpo); musculo(L, bola(X, .305, .128, .092, n=40), .0165, t, .016, .09)
    pregas(L, corpo, [[(X + u * .055, .590), (X + u * .118, .450), (X + u * .125 * (1 + .25 * (1 - abs(u))), .330), (X + u * .15, .20)] for u in np.linspace(-1.15, 1.15, 17)])
    with L.dentro(corpo):                                          # (over the linen a net of beads, its meshes wider where the belly is)
        no = lambda i, j: (X + (i + .5 * (j % 2)) * .0370 * (1 + .30 * sin(max(0., min(1., j / 9)) * pi) ** 2 * (1 if j > 3 else .3)), .555 - j * .0335 - .012 * (1 - (i * .037 / .15) ** 2) * (j > 3))
        for j in range(10):
            for i in range(-6, 7):
                p = np.array(no(i, j))
                for k in ((0, -1) if j % 2 == 0 else (0, 1)):
                    q = np.array(no(i + k, j + 1)); c = (TURQ, LAPIS)[(i + j + (k != 0)) % 2]
                    for u, v in ((.13, .47), (.53, .87)): L.forma(mo.fita([p + (q - p) * u, p + (q - p) * v], .0052, (0, 0)), c, .0168, .0135, .08, linha=(LF * .5, TINTA))
        for j in range(11):
            for i in range(-6, 7): L.forma(bola(*no(i, j), .0056), (OCRE2, VERM)[j % 3 == 1], .0172, .0140, .08, linha=(LF * .6, TINTA))
    f = cv([(X - .175, .272), (X - .08, .238), (X, .230), (X + .08, .238), (X + .175, .272), (X + .172, .232), (X, .190), (X - .172, .232)], 6); L.forma(f, LAPIS, .034, .004, .014, linha=(LN, TINTA))
    with L.dentro(f): [L.forma(bola(X - .165 + i * .0275, .243 - .036 * (1 - ((i - 6) / 6.2) ** 2), .0095), (OCRE2, TURQ, VERM)[i % 3], .0355, .003, .006, linha=(LF * .6, TINTA)) for i in range(13)]
    # the arms, round and strong, each with its hand under a jar
    for s in (-1, 1):
        f, t = braco(L, (X + s * .150, .535), (X + s * .232, .505), (X + s * .212, .428), (.088, .044), P1 if s < 0 else mix(P1, P2, .25), .030, incha=.3)
        sopro(T, P3, X + s * .180, .535, .050, .7, .022, s * -.40, dentro=f)
        aro(L, (X + s * .186, .521), s * -.36 + (0 if s > 0 else pi), .094, .024, .038, (LAPIS, VERM, TURQ)); aro(L, (X + s * .2145, .440), -pi / 2 - s * .20, .054, .020, .038, (TURQ, VERM))
        mao(L, X + s * .211, .424, .084, (-pi / 2 if s > 0 else pi / 2) + .30 * s, P1 if s < 0 else mix(P1, P2, .25), .039, 'aberta', s < 0, '#143a38', '#cfe6c8')
    colar(L, X, .592, .062, .150, .036, pi * 1.0, pi * 2.0, (TURQ, OCRE2, VERM, LAPIS, OCRE2), VERDE, ry=.80, passo=.0135)
    # the head, looking to the left; an old god, heavy in the jaw
    H = T.em(X + .004, .652, .200, 0, True)
    perfil(H, .038, (P1, mix(P1, P2, .4), (.2, .3), (.1, -.5)), '#a8574a', '#6a3a1c', '#10262a', '#10262a', tinta='#143a38', pescoco=-.52)
    f = H.p(cv([(.10, .05), (.33, .02), (.30, -.18), (.14, -.18)])); q = H.p([(.235, -.045)])[0]; sopro(T, P3, q[0], q[1], .026, .8, .018)
    traco(H, [(.235, -.425), (.275, -.375), (.330, -.375)], LF * 1.2, '#143a38', .6); traco(H, [(.300, .025), (.262, -.005), (.225, .0)], LF, '#143a38', .5)
    b = cv([(.300, -.425), (.385, -.405), (.430, -.56), (.445, -.80), (.400, -.90), (.350, -.80), (.320, -.58)], 7); H.forma(b, '#1f3f78', .050, .008, .02, linha=(LN / H.k, TINTA))
    with H.dentro(b): [H.linha(ab([(.26, y + .04), (.37, y), (.48, y + .045)], 5), LF * 1.2 / H.k, '#0f2048', .7) for y in np.arange(-.90, -.42, .05)]
    pr = cv([(.340, .330), (.275, .300), (.130, .300), (.060, .20), (.055, .08), (-.085, .10), (-.110, -.10), (-.02, -.18), (.05, -.42), (.06, -.78), (-.30, -.86), (-.36, -.40),
            (-.40, .10), (-.30, .46), (-.02, .600), (.230, .545), (.335, .430)], 7)
    H.forma(pr, '#1f3f78', .052, .010, .03, linha=(LN / H.k, TINTA))
    with H.dentro(pr):
        for i in range(12): H.linha(ab([(.36 - i * .02, .33 + i * .026), (.10 - i * .022, .40 + i * .014), (-.12 - i * .024, .24), (-.18 - i * .016, -.2), (-.14 - i * .016, -.90)],
                6), LF * 1.1 / H.k, '#0f2048', .7)
        for i in range(7): H.linha(ab([(.05 - i * .024, .05 - i * .02), (.02 - i * .024, -.2), (.07 - i * .035, -.86)], 6), LF * 1.1 / H.k, '#0f2048', .7)
        for y in (-.62, -.69): H.linha([(-.4, y - .03), (.1, y + .02)], .034, OCRE2, .4)
    orelha(H.em(.008, .040, 1.0), .058, P1, tinta='#143a38')
    H.ouro(mo.fita(ab([(-.375, .215), (-.20, .335), (.06, .395), (.342, .375)], 8), .062, (0, 0)), .064, .003, .008, linha=(LF / H.k, TINTA))
    [H.forma(bola(*q, .020), (VERM, TURQ)[i % 2], .067, .002, .005, linha=(LF * .6 / H.k, TINTA)) for i, q in enumerate(ab([(-.32, .262), (-.18, .345), (.06, .397), (.30, .380)], 6)[::2])]
    # the papyrus on his head: three stalks, two buds bending
    c = H.p([(-.03, .56)])[0]
    for x1, y1, r, a, z in ((-.080, .046, .050, .60, .050), (.080, .046, .050, -.60, .050), (-.044, .068, .055, .28, .054), (.044, .068, .055, -.28, .054), (.0, .076, .060, 0, .058)):
        b = ab([(c[0] + x1 * .15, c[1] - .012), (c[0] + x1 * .5, c[1] + y1 * .55), (c[0] + x1, c[1] + y1)], 8)
        T.forma(mo.fita(b, [.012, .010]), '#4f8a4a', z, .003, .005, linha=(LF, '#17301f')); umbela(T, b[-1][0], b[-1][1], r, a, 1., 1.0, z + .001)
    T.ouro(mo.fita(ab([(c[0] - .034, c[1] - .008), (c[0], c[1] + .001), (c[0] + .034, c[1] - .008)]), .018), .062, .004, .008, linha=(LF, TINTA))
    # the near water, over his girdle: waves as they wrote them, fish, lotus, the young wheat already
    f = np.vstack([onda(.175), [(.9, -.1), (-.1, -.1)]]); T.forma(f, ('#46aa98', '#17586a', (0, .18), (0, .0)), .046, .003, .014, linha=(LN, '#12404c'))
    sopro(T, '#c8f0c8', .115, .165, .10, .7, .03, dentro=f if isinstance(f, skia.Path) else mo.via(f, True))
    sopro(T, '#c8f0c8', .695, .165, .10, .7, .03, dentro=mo.via(f, True))
    ep.ziguezague(T, -.02, .82, .012, .150, .0215, .044, .0046, .0029, '#10414f', 3, .8); T.linha(onda(.171), .0034, '#e4f5d6', .3)
    ep.peixe(T.em(.235, .082, .190, .10), 'tilapia'); ep.peixe(T.em(.560, .072, .175, -.06, True), 'tainha'); ep.peixe(T.em(.400, .040, .110, 0), 'tilapia')
    for x, y, r, a, k in ((.062, .125, .060, .10, 'azul'), (.735, .118, .066, -.10, 'azul'),
            (.680, .070, .046, -.05, 'rosa')): T.linha(ab([(x - a * .1, -.02), (x, y * .5), (x, y)]), .006, '#1d5a48', .4); q = T.em(x, y, r, a); q.z0 = .050; lotus(q, k, 7, 1.05)
    return acaba(T, .5, vario=.08, mao=.00035)


def _jorro_agua(T, b, s, y, z):
    """The water that leaves the jar: a band that widens, line by line, and breaks white where it meets the river."""
    P = lambda k: ab([(b[0] + s * .0 + k * .012, b[1]), (b[0] + s * .028 + k * .018, b[1] - .035), (b[0] + s * .040 + k * .026, (b[1] + y) / 2 - .01), (b[0] + s * .040 + k * .040, y - .02)], 9)
    f = np.vstack([P(-1), P(1)[::-1]]); T.forma(f, ('#7fd0c0', '#2f8f98', tuple(b), (b[0], y)), z, .006, .02, linha=(LN, '#12404c'))
    with T.dentro(f):
        for i, k in enumerate(np.linspace(-.8, .8, 6)): q = P(k); d = np.where(np.arange(len(q)) % 4 < 2, 1, -1) * .0022; T.linha(q + np.stack([d, d * 0], 1), .0024, ('#e9f8e0', '#1c6474')[i % 2], .5)


# ------------------------------ apofis ------------------------------
def serpente_grande(T, P, W, z, cores, centro, passo=.0165, filas=7):
    """The great serpent along the line P: rows of scales, each a little plate; the belly's bands on the side of `centro`, where the light is."""
    q = ab(P, 16); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))]); n = int(s[-1] / passo); u = np.linspace(0, s[-1], n)
    Q = np.stack([np.interp(u, s, q[:, j]) for j in (0, 1)], 1); D = np.gradient(Q, axis=0); D /= np.hypot(*D.T)[:, None]; N = np.stack([-D[:, 1], D[:, 0]], 1)
    lado = np.sign(((np.array(centro) - Q) * N).sum(1).mean()); N = N * lado; w = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(W)), W); f = mo.fita(Q, w, (1, 0))
    T.forma(f, cores[0], z, .020, max(W) * .46, linha=(LN * 1.2, '#050509')); T.linha(Q - N * w[:, None] * .46, .0022, cores[4], 0, alfa=.55)
    with T.dentro(f):
        for i in range(n - 1):                                         # (the bands of the belly)
            a, b = Q[i], Q[i + 1]
            T.forma([a + N[i] * w[i] * .24, a + N[i] * w[i] * .52, b + N[i + 1] * w[i + 1] * .52, b + N[i + 1] * w[i + 1] * .24], mix(cores[3], '#5a2418', .30 * (i % 2)),
                    z + .0004, .020, max(W) * .46, linha=(LF * .8, '#3a1410'))
        for j in range(filas):
            v = .20 - j * (.70 / filas); e = .70 / filas
            for i in range(1, n - 1):
                m = i + .5 * (j % 2); k = int(m); fr = m - k; k2 = min(n - 1, k + 1); c = Q[k] * (1 - fr) + Q[k2] * fr; t, nn, ww = D[k], N[k], w[k]; c = c + nn * ww * v
                h = passo * .62; d = ww * e * .60; lz = abs(((i + (3 if j % 2 else 0)) % 9) - 4.5) < (filas / 2 - abs(j - filas / 2 + .5)) * .9
                T.forma([c + t * h, c + t * h * .2 + nn * d, c - t * h * .9, c + t * h * .2 - nn * d], cores[2] if lz else mix(cores[0], cores[1], j / filas), z + .0006, .020,
                        max(W) * .46, linha=(LF * .55, '#05090c'))
    return Q, N, w, f


def _barca(L, z):
    """The boat of the sun, a unit long: the hull bound of papyrus and gold, its prow a lotus; the cabin with the disc; those who row, those who watch."""
    ln, lf = LN / L.k, LF / L.k; T = L.T
    casco = cv([(-.52, .33), (-.475, .285), (-.42, .15), (-.28, .055), (0, .015), (.28, .055), (.42, .16), (.485, .31), (.53, .37), (.515, .27), (.455, .08), (.30, -.045),
            (0, -.095), (-.30, -.045), (-.455, .08), (-.52, .22)], 7)
    L.ouro(casco, z, .010, .03, linha=(ln, TINTA))
    with L.dentro(casco):
        for i in range(27): u = -1 + 2 * i / 26; x = u * .50; y = -.05 + .33 * abs(u) ** 3; (L.linha([(x, y - .10), (x * .97, y + .12)], .016, (LAPIS, VERM)[i % 2], .4) if i % 3 == 0 else None)
        L.linha(ab([(-.50, .24), (-.40, .09), (-.25, .0), (0, -.035), (.25, .0), (.40, .10), (.50, .28)]), .020, TURQ, .3)
    for s in (-1, 1): q = L.em(s * .525, .345 if s < 0 else .375, .125, s * -.35); q.z0 = z; lotus(q, 'azul', 7, 1., False)
    # the oars and the ones who row
    for i, x in enumerate((-.34, -.25, .23, .32)):
        q = L.em(x, .02 + .28 * abs(x) ** 1.6, .185); pele = ('#9a5232', '#7a4028')[i % 2]
        q.forma(cv([(-.26, .72), (.22, .72), (.24, .30), (.34, .0), (-.34, .0), (-.24, .30)], 5), LINHO, z - .001, .004, .01, linha=(LF * .8 / q.k, TINTA))
        q.forma(cv([(-.12, .72), (.05, .72), (.09, .80), (.18, .82), (.185, .88), (.25, .925), (.18, 1.01), (.165, 1.12), (-.10, 1.18), (-.20, .95)], 5), pele, z, .004, .01,
                linha=(LF * .8 / q.k, TINTA))
        q.forma(cv([(.17, 1.09), (.03, 1.06), (-.02, .98), (-.01, .76), (-.26, .74), (-.29, 1.10), (-.06, 1.29), (.13, 1.22)], 5), '#1a1416', z + .001, .004, .01, linha=(LF * .8 / q.k, TINTA))
        q.linha([(.05, 1.0), (.155, .985)], .035, TINTA); q.linha(ab([(-.27, 1.02), (-.05, 1.13), (.17, 1.10)], 5), .045, OCRE2)
        L.linha([(x + .055, .16), (x - .10, -.20)], [.018, .020], '#c9843c', .5)
        L.forma(cv([(x - .075, -.13), (x - .13, -.22), (x - .155, -.33), (x - .10, -.31), (x - .065, -.20)], 5), '#c9843c', z + .009, .003, .008, linha=(lf, TINTA))
        q.linha(ab([(.05, .62), (.26, .46), (.30, .72)]), .13, pele, .4)
    # the shrine, the disc in it
    L.forma(caixa(-.165, .02, .165, .43), '#3a1a20', z + .001, .002, .01, linha=(ln, TINTA))
    for x in (-.158, .158): L.ouro(caixa(x - .020, .0, x + .020, .43), z + .008, .004, .008, linha=(lf, TINTA))
    L.ouro([(-.215, .425), (.215, .425), (.190, .485), (-.190, .485)], z + .010, .004, .010, linha=(ln, TINTA))
    [L.linha([(-.18 + i * .03, .43), (-.17 + i * .028, .48)], lf * 1.3, (LAPIS, VERM)[i % 2], .3) for i in range(13)]


def apofis():
    """The fifth hour of the night: he is all round the boat, and it is so small; but a knife of light has come down, and holds him."""
    T = nova('#10164e', 101); g = np.random.default_rng(5); C = (.365, .425)
    faixa_cor(T, [(0, '#0c1040'), (.45, '#20237c'), (1, '#0a0e3c')], 0, 0, 0, .9)
    for i in range(54):
        x, y, r = g.uniform(.0, .8), g.uniform(.10, .88), g.uniform(.003, .0075)
        if hypot(x - C[0], y - C[1]) > .12: estrela(T, x, y, r, .0005, g.uniform(-.3, .3))
    sopro(T, '#e0702a', C[0], C[1], .40, .55); sopro(T, '#ffc75a', C[0], C[1], .24, .75)
    # the black water under the boat
    f = cv([(.05, .250), (.20, .264), (.36, .268), (.52, .264), (.70, .250), (.70, .12), (.36, .08), (.10, .12)], 8); T.forma(f, ('#3a2f7a', '#141440', (0, .26), (0, .11)), .001, .002, .03)
    with T.dentro(f): ep.ziguezague(T, .0, .8, .11, .255, .020, .040, .0042, .0026, '#8a6a9a', 3, .7); sopro(T, '#ffb04a', C[0], .245, .17, .85, .035)
    B1 = ('#1b5a50', '#123a44', '#c4482c', '#dc9a4a', '#6fc0a0')
    # the hinder coil goes behind the boat, the rest comes round
    serpente_grande(T, [(.555, .425), (.640, .400), (.715, .330), (.730, .225), (.660, .130), (.520, .080), (.350, .068), (.190, .095), (.085, .185), (.062, .330), (.095, .480),
            (.170, .610), (.290, .705), (.430, .745), (.560, .725), (.640, .665)], [.008, .040, .066, .086, .100, .108, .114, .116, .116, .112, .108, .104, .102, .098, .090, .080], .006, B1, C)
    L = T.em(C[0], .300, .470); sol = L.p([(0, .235)])[0]
    _barca(L, .020); T.ouro(bola(sol[0], sol[1], .062, n=60), .030, .012, .05, linha=(LN, TINTA)); sopro(T, '#fff3b0', sol[0], sol[1], .030, .5)
    for i in range(20): a = i * 2 * pi / 20; T.linha([(sol[0] + .070 * cos(a), sol[1] + .070 * sin(a)),
            (sol[0] + (.105 if i % 2 else .088) * cos(a), sol[1] + (.105 if i % 2 else .088) * sin(a))], [.0030, .0008], '#ffe9a0')
    _cabeca_apofis(T.em(.640, .655, .285, .62, True), .034)
    # the knife of light
    K = T.em(.305, .705, .330, -.10); sopro(T, '#fff0b0', .31, .70, .17, .65)
    f = cv([(-.050, .235), (-.075, .08), (-.080, -.12), (-.045, -.33), (.03, -.505), (.070, -.36), (.090, -.10), (.075, .10), (.050, .235)], 8)
    K.ouro(f, .040, .008, .012, linha=(LN / K.k, '#7a3a10'))
    K.forma(cv([(-.050, .20), (-.062, .02), (-.055, -.18), (-.015, -.36), (.004, -.20), (.004, .20)], 7), ('#fffdf0', '#ffe28a', (0, .1), (0, -.4)), .046, .002, .01)
    K.ouro(cv([(-.090, .235), (.090, .235), (.075, .275), (-.075, .275)], 4), .048, .004, .01, linha=(LN / K.k, TINTA))
    K.forma(mo.fita([(0, .275), (0, .47)], [.075, .060, .080]), LAPIS, .044, .008, .02, linha=(LN / K.k, TINTA))
    [K.ouro(mo.fita([(-.036, y), (.036, y)], .018, (0, 0)), .050, .003, .006, linha=(LF * .7 / K.k, TINTA)) for y in (.30, .345, .39, .435)]
    for i in range(16): a = -pi / 2 + (i - 7.5) * .19; r = .085 + .02 * (i % 2); T.linha([(.318 + r * cos(a), .640 + r * sin(a)),
            (.318 + (r + .035) * cos(a), .640 + (r + .035) * sin(a))], [.0028, .0008], '#ffe9a0', alfa=.9)
    return acaba(T, .4, vario=.07, mao=.00035)


def _cabeca_apofis(L, z):
    """The head of him, a unit long, the jaws wide: narrow behind, broad at the cheek, the eye a coal."""
    ln, lf = LN / L.k, LF / L.k; T = L.T; V1, V2, CR = '#237062', '#0f3038', '#dc9a4a'
    L.forma(cv([(-.02, .05), (.30, .10), (.52, .20), (.44, .0), (.62, -.26), (.30, -.22), (.0, -.12)], 6), ('#9a2418', '#2c0708', (.45, .0), (.05, .0)), z, .002, .02)
    J = L.em(.02, -.06, 1., -.42)
    J.forma(cv([(-.12, .10), (.10, .035), (.35, .010), (.60, .015), (.80, .045), (.84, .0), (.72, -.075), (.45, -.135), (.15, -.155), (-.10, -.12)], 7),
            (CR, '#8a4024', (.4, .0), (.4, -.13)), z + .003, .014, .04, linha=(ln, '#05090c'))
    for i in range(9): J.linha(ab([(.0 + i * .085, -.005), (.02 + i * .085, -.08), (.04 + i * .085, -.16)], 4), lf, '#5a2418', .6)
    dente(J, .68, .030, .105, .034, z + .004, pi); dente(J, .56, .012, .060, .028, z + .004, pi)
    L.linha(ab([(.18, -.06), (.50, -.07), (.80, -.02), (1.02, -.10)]), [.038, .034, .026], '#d8402c', .5)
    for d in (.10, -.08): L.linha(ab([(1.0, -.09), (1.10, -.12 + d * .4), (1.20, -.11 + d)]), [.024, .008], '#d8402c', .5)
    c = cv([(-.20, .19), (-.02, .255), (.16, .285), (.33, .270), (.50, .245), (.72, .225), (.90, .190), (.965, .130), (.945, .080), (.86, .070), (.70, .060), (.50, .020),
            (.30, -.035), (.12, -.110), (-.06, -.140), (-.20, -.10)], 8)
    for x, y, h, w in ((.80, .072, .235, .056), (.70, .062, .11, .036), (.52, .030, .075, .032), (.42, .005, .070, .032)): dente(L, x, y, h, w, z + .008, .08)
    L.forma(c, (V1, V2, (.3, .26), (.1, -.12)), z + .010, .022, .07, linha=(ln, '#05090c'))
    with L.dentro(c):
        for j in range(8):
            for i in range(21):
                x = -.20 + i * .057 + .028 * (j % 2); y = float(np.interp(x, [-.2, .16, .5, .9], [.19, .27, .23, .17])) - .010 - j * .046
                if hypot(x - .47, (y - .150) * 1.2) < .095: continue
                L.forma([(x + .034, y), (x, y + .024), (x - .034, y), (x, y - .024)], mix(('#2f8a74', V1, '#1b5a50', V2)[min(3, j // 2)], '#c4482c',
                        .75 if (i + j) % 7 == 0 else 0), z + .0104, .022, .07, linha=(lf * .55, '#05090c'))
        L.mancha(cv([(.96, .085), (.70, .072), (.50, .034), (.30, -.022), (.12, -.098), (.14, -.13), (.35, -.06), (.70, .03), (.97, .05)], 6), CR)
        L.linha(ab([(.95, .088), (.70, .078), (.50, .038), (.30, -.018), (.10, -.092)]), lf, '#5a2418', .6)
    L.forma(cv([(.375, .150), (.43, .205), (.51, .212), (.565, .170), (.52, .118), (.43, .110)], 6), ('#ffd24a', '#e0401a', (.48, .17), .08), z + .030, .008, .02, linha=(ln * 1.2, '#05090c'))
    L.mancha(cv([(.478, .208), (.492, .162), (.474, .114), (.460, .162)], 5), '#0a0505'); L.mancha(bola(.445, .185, .010), '#fff6d8')
    L.forma(mo.fita(ab([(.345, .175), (.43, .238), (.53, .235), (.61, .175)]), [.012, .040, .040, .010]), V2, z + .034, .006, .01, linha=(lf, '#05090c'))
    L.mancha(bola(.895, .150, .016, .010, -.4), '#05090c')


# ------------------------------ carro ------------------------------
def pluma_avestruz(L, z, cores, n=3):
    """The plumes on a horse's head."""
    for i in range(n):
        a = (i - (n - 1) / 2) * -.42 + .12; c = cores[i % len(cores)]
        f = cv([(-.03, .0), (.04, .0), (.09, .30), (.17, .62), (.30, .82), (.34, .98), (.18, 1.02), (-.02, .92), (-.15, .66), (-.12, .30)], 6)
        q = L.em(0, 0, 1. - .10 * abs(i - (n - 1) / 2), a); q.forma(f, (c, mix(c, '#3a1a18', .3), (0, 1.), (0, .1)), z + .0006 * i, .005, .015, linha=(LF / q.k, TINTA))
        with q.dentro(f):
            r = ab([(0, .0), (.0, .40), (.06, .72), (.20, .94)], 6)
            for k in range(2, len(r) - 1): [q.linha([r[k], r[k] + [s * .20, .10]], LF * .8 / q.k, mix(c, '#3a1a18', .55), .4) for s in (-1, 1)]
        q.linha(r, [.03, .012], '#f5e2b0', .3)


def cavalo(L, z, pelo, som, luz_, crina, longe=False):
    """The horse of the chariot, rearing, in the sheet's own measures: hind hooves on the ground, the neck an arch, the forelegs drawn up."""
    T = L.T; ln = LN / L.k; e = .25 if longe else 0.; pelo, som, luz_ = (mix(c, '#5a4038', e) for c in (pelo, som, luz_)); o = lambda x, y: L.p([(x, y)])[0]
    def casco(x, y, a, zz): q = L.em(x, y, 1., a); q.forma([(-.013, .012), (.013, .012), (.024, -.016), (-.018, -.016)], '#3a2c28', zz, .004, .008,
            linha=(LF / q.k, TINTA)); q.linha([(-.014, .012), (.014, .012)], .004, luz_)
    def pata(P, W, cc, zz, a, mus=None): f = mo.fita(ab(P, 9), W); L.forma(f, cc, zz, .008, .026, linha=(ln, TINTA)); casco(*P[-1], a, zz + .001); return f
    # the tail
    rb = ab([(.392, .395), (.335, .420), (.292, .360), (.285, .270), (.262, .190)], 9); f = mo.fita(rb, [.026, .046, .062, .058, .006]); L.forma(f, crina, z - .001, .008, .02, linha=(ln, TINTA))
    with L.dentro(f): [L.linha(rb + [d, -.004], [.003, .0024, .001], mix(crina, '#c98a5a', .35), .6) for d in (-.018, -.009, 0, .009, .018)]
    # the far legs
    pata([(.452, .300), (.500, .225), (.452, .165), (.480, .098), (.492, .078)], [.100, .068, .034, .025, .024, .026], som, z, .15)
    pata([(.640, .420), (.728, .430), (.752, .395), (.738, .318), (.722, .300)], [.075, .046, .034, .024, .024], som, z, -.75)
    # the body: rump, barrel, breast, the arch of the neck
    corpo = cv([(.392, .385), (.425, .425), (.470, .430), (.520, .448), (.560, .490), (.578, .560), (.604, .640), (.646, .705), (.690, .742), (.716, .735), (.722, .690),
            (.712, .640), (.700, .585), (.704, .520), (.700, .455), (.672, .400), (.620, .362), (.560, .325), (.505, .272), (.455, .225), (.405, .240), (.378, .300), (.376, .350)], 8)
    L.forma(corpo, (pelo, mix(pelo, som, .8), (.56, .52), (.60, .33)), z + .003, .018, .06, linha=(ln, TINTA)); t = T.tom[-1]; d = L.p(corpo)
    for x, y, r, ry, a, k in ((.445, .385, .055, .030, .3, .8), (.655, .610, .070, .024, 1.15, .75), (.672, .468, .045, .026, 1.1, .6), (.540, .405, .080, .020, .45, .5)): p = o(x,
            y); sopro(T, luz_, p[0], p[1], r * L.k, k, ry * L.k, a, dentro=d)
    p = o(.560, .335); sopro(T, luz_, p[0], p[1], .085 * L.k, .45, .016 * L.k, .62, dentro=d)
    musculo(L, cv([(.595, .47), (.640, .52), (.690, .50), (.690, .44), (.650, .395), (.605, .41)]), z + .0035, t, .018, .03)
    traco(L, [(.600, .485), (.612, .430), (.650, .392)], ln, som, .7); traco(L, [(.688, .560), (.672, .590), (.668, .640), (.690, .690)], LF, som, .6)
    for i in range(4): traco(L, [(.525 + i * .018, .400 + i * .008), (.530 + i * .018, .372 + i * .008), (.540 + i * .018, .350 + i * .010)], LF, som, .4)
    # the near hind leg, the thigh like a drum; the near foreleg
    f = pata([(.428, .345), (.462, .250), (.392, .178), (.418, .092), (.432, .074)], [.125, .098, .040, .027, .026, .028], (pelo, mix(pelo, som, .6), (.42, .36), (.41, .10)), z + .009, .10)
    p = o(.430, .325); sopro(T, luz_, p[0], p[1], .045 * L.k, .7, .024 * L.k, 1.9, dentro=L.p(f)); traco(L, [(.398, .180), (.408, .150), (.418, .118)], LF, som, .6)
    traco(L, [(.476, .300), (.480, .262), (.452, .222)], LF, som, .5)
    f = pata([(.632, .405), (.706, .372), (.722, .330), (.690, .262), (.674, .248)], [.082, .052, .038, .026, .026], (pelo, mix(pelo, som, .4), (.64, .42), (.69, .27)), z + .010, -.65)
    p = o(.668, .394); sopro(T, luz_, p[0], p[1], .035 * L.k, .7, .012 * L.k, -.4, dentro=L.p(f))
    # the mane, cropped and combed
    f = mo.fita(ab([(.535, .492), (.565, .575), (.598, .655), (.648, .728), (.694, .764)], 8), [.024, .044, .048, .044, .022]); L.forma(f, crina, z + .013, .008, .02, linha=(ln, TINTA))
    with L.dentro(f):
        for i, q in enumerate(ab([(.560, .492), (.590, .570), (.622, .642), (.664, .706), (.706, .744)], 6)): L.linha([q, q + [-.056, .034]], .0024, mix(crina, '#c98a5a', .4), .6)
    # the head
    H = L.em(.700, .716, .205, -.92)
    hd = cv([(-.10, .13), (.02, .175), (.18, .150), (.42, .105), (.70, .075), (.86, .070), (.945, .030), (.955, -.030), (.925, -.075), (.900, -.105), (.80, -.120), (.66, -.110),
            (.46, -.170), (.24, -.250), (.06, -.260), (-.08, -.18), (-.14, -.02)], 7)
    H.forma(cv([(-.10, .12), (-.17, .24), (-.12, .40), (-.02, .29), (.02, .16)], 6), som, z + .012, .006, .012, linha=(LN / H.k, TINTA))
    H.forma(hd, (pelo, mix(pelo, som, .7), (.2, .1), (.3, -.2)), z + .015, .014, .035, linha=(LN / H.k, TINTA)); dd = H.p(hd)
    for x, y, r, ry, a in ((.42, .06, .28, .05, -.12), (.10, -.12, .13, .10, 0)): p = H.p([(x, y)])[0]; sopro(T, luz_, p[0], p[1], r * H.k, .75, ry * H.k, H.g + a, dentro=dd)
    traco(H, [(.02, -.02), (.16, -.10), (.20, -.20), (.10, -.25)], LF * 1.2, som, .7); traco(H, [(.36, .02), (.55, -.005), (.72, .0)], LF, som, .4)
    H.forma(cv([(.835, .030), (.885, .040), (.905, .005), (.875, -.020), (.840, -.005)], 5), '#2a1414', z + .028, -.002, .006, linha=(LF / H.k, TINTA))
    H.linha(ab([(.955, -.045), (.86, -.050), (.78, -.035)]), LF * 1.4 / H.k, TINTA, .7)
    H.mancha(cv([(.19, .060), (.24, .098), (.31, .085), (.34, .050), (.26, .032)], 6), '#f8efd6'); H.mancha(bola(.268, .064, .034), '#2a120c')
    H.mancha(bola(.280, .078, .010), '#ffffff'); H.linha(ab([(.12, .055), (.20, .080), (.25, .108), (.33, .088), (.375, .040)]), LF * 1.6 / H.k, TINTA, .6)
    # the bridle, the ear, the plumes
    for P, w, c in (([(.62, .095), (.66, -.0), (.64, -.12)], .036, VERM), ([(.06, .175), (.14, .02), (.16, -.24)], .036, VERM),
            ([(.14, .02), (.40, -.03), (.655, -.02)], .030, LAPIS)): H.forma(mo.fita(ab(P), w), c, z + .030, .003, .008, linha=(LF / H.k, TINTA))
    for x, y in ((.14, .02), (.655, -.02), (.62, .085)): H.ouro(bola(x, y, .036), z + .034, .004, .008, linha=(LF / H.k, TINTA))
    H.forma(cv([(-.13, .10), (-.22, .22), (-.19, .40), (-.07, .30), (-.01, .15)], 6), pelo, z + .030, .006, .012, linha=(LN / H.k, TINTA))
    H.forma(cv([(-.13, .15), (-.18, .24), (-.165, .33), (-.09, .26), (-.06, .16)], 5), '#5a2a20', z + .032, -.002, .01)
    return H


def carro():
    """Two horses up on their hocks, the wheel off the ground, the reins tied at the waist so that both hands are for the bow."""
    T = nova('#ecdcb6', 111); g = np.random.default_rng(6)
    faixa_cor(T, [(0, '#e2b27a'), (.22, '#eed9ac'), (.70, '#f1e6c8'), (1, '#dfcfa4')], 0, .06, 0, .9)
    # the plain: far hills, the dust that stands behind the wheels
    T.mancha(cv([(-.1, .20), (-.1, .30), (.06, .335), (.20, .305), (.38, .33), (.56, .30), (.72, .335), (.9, .31), (.9, .20)], 7), '#d8a673', .75)
    T.mancha(cv([(-.1, .12), (-.1, .235), (.15, .25), (.40, .235), (.66, .255), (.9, .235), (.9, .12)], 7), '#c9875a', .65)
    T.forma(cv([(-.1, -.1), (-.1, .072), (.2, .078), (.5, .070), (.9, .078), (.9, -.1)], 6), ('#c0643e', '#8a3a28', (0, .08), (0, .0)), .002, .003, .02, linha=(LN, TINTA))
    for i in range(70): x, y = g.uniform(0, .8), g.uniform(.0, .062); T.mancha(bola(x, y, g.uniform(.0012, .0036), .0016), ('#e2a06a', '#6a2a20')[i % 2], .9)
    for x, y, r in ((.030, .115, .055), (.085, .100, .042), (.0, .185, .060), (.060, .180, .040), (.145, .088, .028), (.012, .255, .035)): P = ab(espiral_(x, y, r),
            2); T.forma(cv([(x + r * k * cos(a), y + r * k * sin(a)) for a, k in zip(np.linspace(0, 2 * pi, 9)[:-1], (1, .88, 1.05, .9, 1, .92, 1.04, .9))], 6),
            ('#f3dcae', '#d9a272', (x, y + r), (x, y - r)), .003, .005, .02, linha=(LF, '#a8653f')); T.linha(P, [.0008, .0026], '#a8653f', .5)
    for i, (x, y, a) in enumerate(((.62, .055, .3), (.30, .060, 2.7), (.70, .050, .5))): [T.forma(bola(x + g.normal(0, .02), y + .03 + g.uniform(0, .05), .005, .004), '#a8523a',
            .006, .003, .005, linha=(LF * .7, TINTA)) for _ in range(4)]
    L = T.em(.036, .007, .87)
    # the far horse, white; the near one, red
    F = T.em(.072, .022, .87); H = cavalo(F, .008, '#efe6d2', '#a99a88', '#fffaf0', '#6a5a58', False); pluma_avestruz(H.em(-.02, .20, .52, .92 + .10), .020, ('#3f69a8', '#f3ecda', '#c4482c'))
    # the shaft, the yoke
    T.forma(mo.fita(ab([(.225, .230), (.330, .238), (.430, .306), (.518, .422)]), [.016, .015, .013]), '#8a4a26', .017, .005, .008, linha=(LN, TINTA))
    [T.ouro(bola(x, y, .010), .020, .003, .006, linha=(LF, TINTA)) for x, y in ((.330, .238), (.430, .306))]
    H = cavalo(L, .022, '#b5532e', '#6a2618', '#eda36a', '#2a1a1a'); pluma_avestruz(H.em(-.02, .20, .56, .92 + .10), .044, ('#c4482c', '#f3ecda', '#3f69a8'))
    # the cloth on the back, the girth, the breast band
    ma = cv([(.440, .432), (.500, .440), (.548, .470), (.572, .430), (.565, .380), (.520, .345), (.470, .330), (.445, .370)], 7)
    L.forma(ma, LAPIS, .040, .008, .03, linha=(LN, TINTA))
    fio(L, [(.452, .425), (.500, .430), (.543, .456), (.561, .426), (.554, .388), (.517, .357), (.474, .343), (.455, .374), (.452, .425)], .006, OCRE2, .3)
    with L.dentro(ma): [L.ouro(bola(x, y, .007), .044, .003, .005, linha=(LF * .6, TINTA)) for x, y in ((.485, .405), (.520, .418), (.500, .378), (.532, .390), (.478, .372))]
    L.forma(mo.fita(ab([(.560, .478), (.610, .455), (.660, .470), (.702, .505)]), [.022, .024, .022]), VERM, .043, .004, .010, linha=(LN, TINTA))
    [L.ouro(bola(x, y, .0075), .047, .003, .005, linha=(LF * .7, TINTA)) for x, y in ((.585, .465), (.612, .456), (.640, .462), (.668, .476))]
    # reins, from both bits to his waist
    b = H.p([(.64, -.05)])[0]
    for d in (0, .012): T.linha(ab([(b[0], b[1] + d), (.545, .525 + d), (.430, .490 + d), (.285, .462 + d * .5)]), .0044, '#7a2a1c', .7)
    _arqueiro(T.em(.240, .200, 1.))
    # the car: the light rail, the skin of the ox, quivers crossing, the wheel of six spokes
    cx = cv([(.110, .195), (.108, .300), (.125, .372), (.200, .385), (.290, .378), (.322, .340), (.318, .240), (.300, .195)], 7)
    T.forma(cx, ('#d9683c', '#8a2f22', (.2, .38), (.2, .2)), .034, .006, .025, linha=(LN, TINTA))
    with T.dentro(cx):
        for i in range(6):
            for j in range(4): x, y = .130 + i * .036 + .018 * (j % 2), .225 + j * .042; [T.mancha(mo.poe([(0, 0), (.006, .008), (0, .017), (-.006, .008)], x, y, a), c) for a,
                    c in ((0, OCRE2), (pi / 2, TURQ), (pi, OCRE2), (-pi / 2, TURQ))]
    T.ouro(mo.fita(ab([(.108, .196), (.104, .300), (.122, .378), (.200, .392), (.294, .384), (.330, .340), (.322, .196), (.215, .190), (.108, .196)], 9), .013), .042, .005, .007, linha=(LF, TINTA))
    q = T.em(.262, .350, .200, .55); f = cv([(-.13, -.50), (.13, -.50), (.17, .45), (-.17, .45)], 4); q.forma(f, LAPIS, .044, .008, .02, linha=(LN / q.k, TINTA))
    [q.ouro(mo.fita([(-.17, y), (.17, y)], .07, (0, 0)), .049, .004, .008, linha=(LF / q.k, TINTA)) for y in (-.40, .0, .38)]
    for i in range(5): x = -.12 + i * .06; q.linha([(x, .45), (x * 1.15, .70)], .024, '#c98f4a',
            .5); q.forma(cv([(x * 1.1 - .035, .62), (x * 1.15 - .040, .80), (x * 1.15, .84), (x * 1.15 + .040, .80), (x * 1.1 + .035, .62)], 4), (VERM, LINHO)[i % 2], .044, .003,
            .006, linha=(LF * .8 / q.k, TINTA))
    _roda(T, .196, .170, .112, .050)
    return acaba(T, .6, vario=.08, mao=.00035)


def espiral_(x, y, r): return mo.espiral(x, y, r * .72, r * .14, -.6, 1.25, 22)


def _roda(T, x, y, r, z):
    """The wheel, caught in its turning."""
    sopro(T, '#5a2a1c', x + .008, y - .008, r * 1.12, .35)
    for i in range(6):
        a = .22 + i * pi / 3
        T.forma(mo.fita([(x, y), (x + r * .90 * cos(a), y + r * .90 * sin(a))], [r * .15, r * .10, r * .13]), ('#c98f4a', '#8a5a2a', (x, y), (x + r * cos(a), y + r * sin(a))), z,
                .005, .007, linha=(LF, TINTA))
        T.ouro(mo.fita([(x + r * .62 * cos(a), y + r * .62 * sin(a)), (x + r * .70 * cos(a), y + r * .70 * sin(a))], r * .15, (0, 0)), z + .003, .003, .005, linha=(LF * .8, TINTA))
    c = lambda k: bola(x, y, r * k, n=72); an = skia.Op(mo.via(c(1.), True), mo.via(c(.83), True), skia.PathOp.kDifference_PathOp)
    T.forma(an, '#7a3a20', z + .003, .008, .010, linha=(LN, TINTA)); T.risco(c(.915), .0050, '#d99a4a', .5)
    for i in range(12): a = .1 + i * pi / 6; T.forma(mo.fita([(x + r * .83 * cos(a), y + r * .83 * sin(a)), (x + r * cos(a), y + r * sin(a))], r * .10, (0, 0)), '#e8d6a8',
            z + .005, .006, .008, linha=(LF * .8, TINTA))
    T.ouro(bola(x, y, r * .185), z + .008, .010, .016, linha=(LN, TINTA)); T.forma(bola(x, y, r * .08), VERM, z + .016, .004, .008, linha=(LF, TINTA))


def _arqueiro(L):
    """The archer: young, broad, his hair in short curls, a coat of leather scales; the string at his ear."""
    T = L.T; P1, P2, P3 = '#a4552f', '#6a2f1c', '#e0956a'
    # the farther arm holds the bow out
    arco = ab([(.118, .640), (.186, .590), (.226, .510), (.246, .425), (.226, .335), (.180, .255), (.112, .215)], 10); mE, mD = (.236, .425), (.042, .468)
    L.linha([arco[0], mD, arco[-1]], .0026, '#f8efd6', .6); f = mo.fita(arco, [.007, .013, .016, .017, .016, .013, .007])
    L.forma(f, ('#9a4a22', '#5a2414', (.1, .6), (.25, .4)), .028, .007, .008, linha=(LN, TINTA))
    [L.ouro(mo.fita(arco[i:i + 4], .020, (0, 0)), .034, .003, .005, linha=(LF, TINTA)) for i in (3, 14, 40, 51)]
    f, t = braco(L, (.105, .438), (.165, .418), (.224, .424), (.058, .030), P1, .030, incha=.35); aro(L, (.200, .422), .05, .040, .034, .037, (LAPIS, TURQ))
    mao(L, .222, .424, .054, .05, P1, .036, 'punho', False, TINTA, '#eac09a')
    # the arrow, across it
    L.linha([mD, (.305, .410)], .0052, '#c98f4a', .6); L.forma([(.300, .400), (.340, .4078), (.300, .4205), (.308, .410)], '#5f6a78', .040, .003, .005, linha=(LF, TINTA))
    [L.forma([(.052, .468 + s * .002), (.060, .468 + s * .014), (.092, .465 + s * .012), (.096, .464 + s * .002)], (VERM, LINHO)[s > 0], .038, .002, .004, linha=(LF * .7, TINTA)) for s in (-1, 1)]
    # the coat of scales, the kilt under it
    sa = cv([(-.052, .262), (.050, .262), (.082, .160), (.088, .06), (-.080, .06), (-.082, .160)], 6)
    L.forma(sa, (LINHO, '#d0bd92', (0, .25), (0, .1)), .026, .006, .03, linha=(LN, TINTA))
    pregas(L, sa, entre([(-.045, .27), (-.07, .16), (-.075, .05)], [(.045, .27), (.07, .16), (.08, .05)], 9))
    tr = cv([(-.105, .452), (-.055, .474), (.0, .480), (.060, .474), (.115, .452), (.098, .390), (.066, .325), (.058, .255), (-.056, .255), (-.062, .325), (-.090, .390)], 7)
    L.forma(tr, '#5f8a4a', .030, .010, .05, linha=(LN, TINTA))
    with L.dentro(tr):
        for j in range(13):
            for i in range(15): x, y = -.115 + (i + .5 * (j % 2)) * .0170, .470 - j * .0170; L.forma(cv([(x - .0085, y + .011), (x + .0085, y + .011), (x + .008, y - .002),
                    (x, y - .0115), (x - .008, y - .002)], 4), ('#7fa05a', '#4f7a4a', OCRE2, '#4f7a4a')[(i + j) % 4], .0304 + (13 - j) * .0001, .002, .006, linha=(LF * .7, TINTA))
    L.forma(mo.fita(ab([(-.060, .262), (.0, .254), (.056, .262)]), .026, (0, 0)), VERM, .038, .004, .010, linha=(LN, TINTA))
    [L.ouro(bola(-.045 + i * .0225, .2585 - .004 * sin(i / 4 * pi), .0068), .042, .003, .005, linha=(LF * .7, TINTA)) for i in range(5)]
    # neck, collar, head
    L.forma(mo.fita([(.004, .452), (.010, .520)], [.062, .056]), P1, .036, .006, .02, linha=(LN, TINTA))
    colar(L, .004, .474, .028, .072, .040, pi * 1.0, pi * 2.0, (TURQ, VERM, OCRE2), LAPIS, ry=.85, passo=.011)
    H = L.em(.000, .562, .162); perfil(H, .042, (P1, mix(P1, P2, .3), (.25, .2), (.1, -.4)), '#8a3426', '#3a1c10', pescoco=-.42); p = H.p([(.235, -.045)])[0]; sopro(T, P3, p[0], p[1], .020, .8, .014)
    pr = cv([(.330, .300), (.250, .285), (.130, .270), (.075, .180), (.065, .10), (-.080, .13), (-.100, -.04), (-.03, -.15), (-.06, -.28), (-.25, -.30), (-.36, -.16), (-.41, .10),
            (-.33, .40), (-.12, .565), (.12, .570), (.290, .475), (.345, .385)], 7)
    H.forma(pr, '#231a1a', .056, .010, .03, linha=(LN / H.k, TINTA))
    with H.dentro(pr):
        for j in range(12):
            for i in range(11): x, y = -.42 + i * .078 + .039 * (j % 2), .56 - j * .078; H.linha(ab([(x - .03, y - .01), (x, y + .030), (x + .03, y), (x + .005, y - .022)], 4),
                    LF * 1.1 / H.k, '#5f4a44', .7)
    orelha(H.em(.0, .045, 1.02), .062, P1); fx = ab([(-.390, .180), (-.22, .315), (.06, .390), (.345, .355)], 8)
    H.forma(mo.fita(fx, .062, (0, 0)), VERM, .066, .003, .008, linha=(LF / H.k, TINTA))
    [H.forma(mo.fita(ab([(-.37, .19), (-.50, .10 - k * .06), (-.62 - k * .02, .10 - k * .18), (-.76, .04 - k * .22)]), [.05, .06, .075], (1, 0)), (VERM, '#c4694a')[k], .054, .003,
            .008, linha=(LF / H.k, TINTA)) for k in (1, 0)]
    # the nearer arm draws: the elbow high behind him
    f, t = braco(L, (-.082, .436), (-.176, .474), (.012, .476), (.064, .032), P1, .058, incha=.30); q = L.p([(-.115, .458)])[0]
    sopro(T, P3, q[0], q[1], .026, .6, .016, dentro=f); aro(L, (-.010, .4765), .0, .042, .028, .066, (LAPIS, TURQ, VERM))
    mao(L, .010, .4765, .052, .0, P1, .064, 'punho', False, TINTA, '#eac09a')


FAZ = dict(anubis=anubis, ammit=ammit, bastet=bastet, esfinge=esfinge, bennu=bennu, uraeus=uraeus, nilo=nilo, khepri=khepri, apofis=apofis, carro=carro)

if __name__ == '__main__': banca('egipcio', FAZ)
