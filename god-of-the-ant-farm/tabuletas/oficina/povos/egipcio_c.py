# egipcio_c: the nine new tablets of the Two Lands — Maat, Hathor, Ptah, Bes, Imhotep, Taweret, the guardian of the tomb, the boat of the night,
# and the relic, the Eye of Horus.      bash py.sh oficina/povos/egipcio_c.py maat olho … [--meio | --folha]      → arte/cartas/egipcio/
# Measures: metres of the sheet, y up; the people in squares of the canon (18 to the hairline), with the hand of egipcio_a; O = the sheet itself as a place.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from carta import *
from egipcio_fim import acaba                                        # (the finish of the whole people)
import egipcio_a as _a; _a.mix = lambda a, b, k: mix(FOLHA_OURO if a == 'ouro' else a, FOLHA_OURO if b == 'ouro' else b, k)          # (so a face may be of gold leaf too)
from egipcio_a import f, ou, l, ct, ao_longo, pregas, braco, mao, perna, pe, linho, colar, faixa, tronco, cabeca, manga, folha_nova, ankh, estrelas, LN, LF, LA, PREGA, HOMEM, MULHER, NEGRO, VELHO
from egipcio_plano import AZUL, GESSO, VERM, OURO, TURQ, OCRE, VERDE, TINTA, SANG, VERDE2, AZUL2, OCRE2, VERM2, lotus, botao, umbela, papiro, ziguezague, vaso, borboleta
NOITE = '#0f1a3c'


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


def membro(P, n=6):
    """A limb from its steps (x, y, how wide to the left of the way, to the right): one clean outline, even where it bends hard."""
    for k in range(n, n + 6):
        q = mo.curva(np.asarray(P, float), k); t = np.gradient(q[:, :2], axis=0); t /= np.maximum(np.hypot(*t.T)[:, None], 1e-9); m = np.stack([-t[:, 1], t[:, 0]], 1); c = q[:, :2] + m * (q[:, 2:3] - q[:, 3:4]) / 2; h = (q[:, 2] + q[:, 3]) / 2
        pecas = []
        for i in range(len(c)):
            i in (0, len(c) - 1) or pecas.append(bola(*c[i], h[i], n=40))
            if i: pecas.append([c[i - 1] + m[i - 1] * h[i - 1], c[i] + m[i] * h[i], c[i] - m[i] * h[i], c[i - 1] - m[i - 1] * h[i - 1]])
        try: return une(*pecas)
        except RuntimeError: pass                                              # (the union of paths gives up now and then: other steps, and it goes)
    return mo.fita(c, 2 * h)


def nuca(L, H, x, y, m, pele, z):
    """The neck of a shaven head H, from inside the skull down to (x, y) of L, m to each side."""
    a, b = H.p([(-.29, .47), (.24, .06)]); c, d = np.asarray(L.p([(x - m, y), (x + m, y)])); T = L.T
    T.forma(ct([(*a, 1), tuple(a * .5 + c * .5 + (b - a) * [.13, 0]), (*c, 1), (*d, 1), tuple(b * .5 + d * .5 - (b - a) * [.05, 0]), (*b, 1)], 6), pele, z, .006, .02, linha=(LN, TINTA))


def fogo(L, x, y, h, w=.5, seed=1, z=.01, g=0., fio='#7a2412'):
    """A flame h high from its root: three tongues one in the other, each with its own bend."""
    r = np.random.default_rng(seed)
    for k, c, e in ((1., ('#d8452a', '#8f2418', (0, .2), (0, 1)), .0), (.72, ('#f3922e', '#d4481f', (0, .1), (0, .8)), .001), (.42, ('#fff0b0', '#f7bc45', (0, .1), (0, .5)), .002)):
        q = L.em(x, y, h, g); a, b = r.normal(0, .10), r.normal(0, .06); s = 1 if seed % 2 else -1
        f(q, ct([(0, -.03), (w * .42 * k, .10 * k), (w * .50 * k, .34 * k), (w * .22 * k + a, .62 * k), (s * .10 + a + b, 1.0 * k, 1), (-w * .10 * k + a, .66 * k), (-w * .44 * k, .40 * k), (-w * .46 * k, .12 * k)], 7), c, z + e, .004, .02,
            LF * .8 if k == 1 else None, fio, asp=.5)


def joia(O, P, W, cor, z=.012, borda=.0065, celas=0, fio='#3a2408'):
    """A ribbon of goldsmith's work along a line: a raised rim of gold, and in it the stone, cut in cells."""
    W = np.asarray(W, float); q = mo.fita(P, W, (0, 0)); O.ouro(q, z, .005, .010, linha=(LN, TINTA)); g = np.maximum(W - 2 * borda, .001); d = mo.fita(P[2:-2] if len(P) > 12 else P, g[2:-2] if len(P) > 12 else g, (0, 0))
    O.forma(d, cor, z + .001, .003, .008, linha=(LF * .7, fio), asp=.36)
    if celas:
        C = ao_longo(P, celas); D = np.gradient(C, axis=0); D /= np.hypot(*D.T)[:, None]; w = np.interp(np.linspace(0, 1, celas), np.linspace(0, 1, len(W)), W)
        for c, t, e in list(zip(C, D, w))[1:-1]:
            if e > borda * 3: n = np.array([-t[1], t[0]]); O.ouro(mo.fita([c - n * e * .46, c + n * e * .46], .0034, (0, 0)), z + .0045, .002, .003, linha=None)


# ------------------------------ the relic: the Eye ------------------------------
def olho():
    """Alone over the river of night, made of gold and lapis; the full moon stands in its pupil, and one drop of gold has just touched the water."""
    T = folha_nova('#0b1436', 41); O = T.em(0, 0); g = np.random.default_rng(2)
    faixa_cor(T, [(0, '#07103c'), (.24, '#143099'), (.55, '#1a49c4'), (1, '#081048')], 0, 0, 0, .9); cx, cy = .405, .555
    sopro(T, '#2f86ff', cx, cy, .56, .62); sopro(T, '#4fb4ff', cx, cy, .46, .62, .36); sopro(T, '#c4eaff', cx, cy, .35, .70, .27)
    for i in range(72):                                               # (its light: rays as fine as hairs, every third of leaf)
        a = 2 * pi * (i + .5) / 72; r0, r1 = .30 + .03 * (i % 2), .60 + .10 * sin(i * 2.1); p = lambda r: (cx + r * cos(a) * 1.10, cy + r * sin(a) * .92)
        T.linha([p(r0), p((r0 + r1) / 2), p(r1)], [.0004, .0024 if i % 3 else .0042, .0004], '#8fc4ff' if i % 3 else '#ffdf9a', .0, alfa=.40 if i % 3 else .80)
    E = []
    while len(E) < 46:
        x, y = g.uniform(.03, .77), g.uniform(.28, .86); d = (((x - cx) / .37) ** 2 + ((y - cy) / .25) ** 2) ** .5
        if d > 1.08 and all(hypot(x - e[0], y - e[1]) > .040 for e in E): E.append((x, y, .0045 + .0065 * g.random() ** 2, g.uniform(-.3, .3)))
    estrelas(T, E)
    # the far bank and the river
    T.mancha(ct([(-.1, .235), (.05, .262), (.16, .248), (.30, .240), (.52, .238), (.66, .252), (.78, .266), (.9, .24), (.9, .15), (-.1, .15)], 7), '#0b1535')
    for x, h in ((.055, .085), (.105, .060), (.705, .070), (.752, .095)):
        T.linha(ab([(x, .24), (x + .006, .24 + h * .6), (x + .002, .24 + h)]), .0045, '#0b1535')
        [T.linha(ab([(x + .002, .24 + h), (x + .024 * cos(a), .243 + h + .020 * sin(a)), (x + .040 * cos(a), .234 + h + .010 * sin(a))]), [.004, .003, .001], '#0b1535') for a in np.linspace(-.3, pi + .3, 8)]
    T.forma(caixa(-.1, -.1, .9, .235), ('#1747ad', '#060d3a', (0, .23), (0, .02)), .001, .0006, .003, tom=0)
    ziguezague(T, -.05, .85, .006, .228, .0172, .046, .0052, .0024, '#5fa0f0', 5, .75)
    gx = .352
    for j in range(13):                                               # (the moon's road on the water)
        y = .216 - j * .0165; w = .030 + .0105 * j
        T.linha(ab([(cx - w + .006 * sin(j * 2.), y), (cx - w * .3, y + .004), (cx + w * .3, y - .003), (cx + w + .006 * cos(j * 1.7), y + .001)]), [.0008, .0062, .0062, .0008], '#e9f2ff', .2, alfa=.72 - .035 * j)
    for r in (.030, .062, .100): T.linha([(gx + r * cos(a), .105 + r * .30 * sin(a)) for a in np.linspace(0, 2 * pi, 60)], .0034 - r * .012, FOLHA_OURO, .3, alfa=.95 - r * 3.5)
    # the brow
    P = ab([(.058, .640), (.120, .728), (.235, .790), (.380, .800), (.530, .768), (.655, .704), (.752, .628)], 10)
    joia(O, P, np.interp(np.linspace(0, 1, len(P)), [0, .12, .5, .85, 1], [.040, .056, .062, .044, .012]), ('#2f56b0', '#1a2f78', (.4, .8), (.1, .64)), .014, .0078, 26)
    # the cheek of the falcon: the tear, and the curl that ends in itself
    Q = ab([(.318, .470), (.330, .395), (.346, .300), (.352, .232)], 10); W = np.interp(np.linspace(0, 1, len(Q)), [0, .45, .9, 1], [.100, .070, .024, .006]); joia(O, Q, W, ('#2e8fa0', '#1b4f78', (.3, .47), (.35, .25)), .012, .0075, 12)
    th = np.linspace(0, 1, 60); esp = [(.452 + .0, .482), (.500, .428), (.562, .376), (.632, .340)]; c0 = np.array([.655, .386]); a0 = -2.02
    volta = [tuple(c0 + (.0505 * (1 - .74 * t)) * np.array([cos(a0 + t * 2 * pi * 1.42), sin(a0 + t * 2 * pi * 1.42)])) for t in np.linspace(0, 1, 34)]; S = np.concatenate([ab(esp, 10)[:-1], volta])
    joia(O, S, np.interp(np.linspace(0, 1, len(S)), [0, .25, .5, 1], [.056, .040, .032, .020]), ('#2f56b0', '#1a2f78', (.45, .48), (.66, .35)), .012, .0062, 24)
    # the lids: a band of lapis in gold, drawn out to the ear
    cima = [(.050, .528), (.115, .600), (.220, .668), (.365, .700), (.505, .678), (.610, .618), (.690, .574), (.775, .562)]; baixo = [(.775, .528), (.690, .528), (.590, .520), (.480, .478), (.350, .455), (.220, .468), (.120, .498)]
    fora = ct([(*cima[0], 1), *cima[1:-1], (*cima[-1], 1), (*baixo[0], 1), *baixo[1:]], 9); O.ouro(fora, .018, .006, .012, linha=(LN * 1.2, TINTA))
    m1 = ct([(.076, .532, 1), (.130, .592), (.228, .655), (.365, .686), (.498, .664), (.602, .604), (.690, .562), (.764, .552, 1), (.764, .539, 1), (.690, .539), (.590, .534), (.478, .492), (.350, .469), (.222, .482), (.128, .508)], 9)
    O.forma(m1, ('#3560bd', '#182a6c', (.36, .68), (.36, .46)), .020, .003, .008, linha=(LF * .8, '#3a2408'), asp=.34)
    # the white: shell, with a breath of rose at its two ends
    al = ct([(.128, .538, 1), (.220, .612), (.360, .648), (.490, .622), (.592, .556, 1), (.480, .518), (.350, .500), (.225, .510)], 10)
    O.ouro(ct([(.108, .537, 1), (.212, .624), (.360, .663), (.500, .636), (.622, .553, 1), (.484, .505), (.350, .486), (.218, .496)], 10), .024, .003, .006, linha=(LF, TINTA))
    O.forma(al, ('#fdfbf4', '#d3d6dc', (.36, .60), .24), .027, .006, .030, linha=(LF, TINTA), asp=.28)
    ic = (.362, .572); R = .0755
    with T.dentro(al):
        for x in (.128, .592): sopro(T, '#c9694f', x, .545, .06, .55)
        sopro(T, '#2b3a66', ic[0], ic[1] - .004, .125, .45); T.ouro(bola(*ic, R + .007, n=72), .029, .003, .005, linha=(LF, TINTA)); T.forma(bola(*ic, R, n=72), ('#3fb0b4', '#12467c', ic, R), .030, .006, .03, asp=.25, tom=0)
        for i in range(60): a = 2 * pi * i / 60; T.linha([(ic[0] + r * cos(a + d), ic[1] + r * sin(a + d)) for r, d in ((.050, 0), (.062, .02), (R * .96, .0))], [.0005, .0020, .0006], ('#f3d58a', '#9fe0dc', '#0f2f5c')[i % 3], .2, alfa=.85)
        T.forma(bola(*ic, .0530, n=64), ('#13204c', '#050814', ic, .053), .033, -.002, .006, linha=(LF, TINTA), asp=.3, tom=0)
        sopro(T, '#cfe4ff', ic[0], ic[1], .060, .75, meio=.45)
    lua = bola(*ic, .0375, n=64); T.forma(lua, ('#ffffff', '#cfe2ff', (ic[0] - .008, ic[1] + .010), .05), .037, .008, .036, linha=(.0010, '#8f97a8'), asp=.35, tom=0)
    with T.dentro(lua): [T.mancha(bola(ic[0] + x, ic[1] + y, r, r * .8, .5), '#a9b1bf', .55) for x, y, r in ((-.010, .012, .0095), (.010, .006, .0075), (-.002, -.012, .0090), (.016, -.012, .0050), (-.020, -.004, .0045))]
    T.mancha(bola(ic[0] - .040, ic[1] + .046, .0085, .006, .6), '#ffffff', .95)
    # studs of gold on the lid, the drop, the splash it makes
    for q, n in (([(.128, .570), (.222, .6395), (.362, .6745), (.500, .650), (.612, .581), (.690, .5505), (.752, .5455)], 27), ([(.128, .5225), (.221, .489), (.350, .4775), (.452, .4895)], 16)):
        for i, p in enumerate(ao_longo(q, n)): O.ouro(bola(*p, .0058 if i % 3 == 0 else .0032), .024, .004, .005, linha=(.0012, '#1a1330'))
    # the moon's breath over the iris, and the wake of gold where its light falls on the metal
    sopro(T, '#dff0ff', *ic, .110, .42, meio=.30); [T.linha([(ic[0] + r * cos(a), ic[1] + r * sin(a)) for r in (.042, .056, .070)], [.0006, .0030, .0004], '#ffffff', alfa=.75) for a in np.arange(pi / 8, 6.28, pi / 4)]
    d = ct([(gx, .226, 1), (gx - .013, .188), (gx - .010, .170), (gx, .164), (gx + .010, .170), (gx + .013, .188)], 6); sopro(T, '#ffdf90', gx, .185, .055, .7); T.ouro(d, .016, .007, .014, linha=(LF, TINTA))
    T.mancha(bola(gx - .004, .184, .0028, .006), '#fff8dc')
    for s in (-1, 1): T.linha(ab([(gx + s * .012, .108), (gx + s * .020, .128), (gx + s * .030, .132)]), [.0035, .0025, .001], FOLHA_OURO, .3)
    return acaba(T, 0)


# ------------------------------ the guardian of the tomb ------------------------------
def tiras(O, forma, corpo, z, cor=('#efe2c0', '#cdb88a'), seed=1, w=.022, sombra_='#6d5a38'):
    """Bandages wound over a limb: strips laid across its way, one over the other, now one slant, now the other. corpo: a line (x, y, half width)."""
    r = np.random.default_rng(seed); C = mo.curva(np.asarray(corpo, float), 14); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(C[:, :2], axis=0).T))]); n = max(3, int(s[-1] / (w * .72)))
    T = O.T; T.forma(forma, cor[1], z, .008, .030, linha=(LN, TINTA))
    with T.dentro(forma):
        for i in list(range(0, n, 2)) + list(range(1, n, 2)):
            u = (i + .5) / n * s[-1]; c = np.array([np.interp(u, s, C[:, k]) for k in (0, 1, 2)]); k = min(len(C) - 2, max(1, int(np.searchsorted(s, u)))); t = C[k + 1, :2] - C[k - 1, :2]; t /= np.hypot(*t); m = np.array([-t[1], t[0]])
            h = c[2] * 1.5
            e = (.30 + .16 * r.random()) * (1 if i % 2 else -1) * h; a, b = c[:2] - m * h - t * e * .5, c[:2] + m * h + t * e * .5; q = mo.fita(ab([a, c[:2] - t * w * .35, b]), w * (.90 + .3 * r.random()), (0, 0))
            k_ = mix(cor[0], cor[1], r.random() * .7)
            T.linha(ab([a - t * w * .55, c[:2] - t * w * .92, b - t * w * .55]), .005, sombra_, .5, alfa=.55); T.forma(q, k_, z + .0006 * (1 + i % 2), .0035, .012, linha=(.0014, sombra_))
            T.linha(ab([a, c[:2] - t * w * .25, b]), .0009, sombra_, .2, alfa=.35)
    T.risco(forma, LN, TINTA)


def mumia():
    """The lid is off. He sits up in his painted coffin, wound in linen, two coals for eyes; on the floor the intruder's lamp still burns."""
    T = folha_nova('#12302b', 42); O = T.em(0, 0); g = np.random.default_rng(6)
    faixa_cor(T, [(0, '#0a1a1a'), (.35, '#1d4a40'), (.7, '#2a6152'), (1, '#0c211f')], 0, 0, 0, .9); sopro(T, '#c98a3a', .60, .16, .55, .55); sopro(T, '#8fc79a', .43, .66, .34, .42)
    # the wall: a frieze of doors that lead nowhere, hardly to be seen
    for x in (.02, .60, .735):
        for k, c in ((.052, '#17403a'), (.036, '#24564a'), (.018, '#102e2b')): T.forma(caixa(x - k, .30, x + k, .66 + k * .8), c, .001, .0015, .004, linha=(.0016, '#0a1f1d'))
    T.linha([(-.1, .755), (.9, .755)], .004, '#0a1f1d')
    [T.forma(ct([(x - .011, .762, 1), (x - .006, .80), (x - .012, .83), (x, .85), (x + .012, .83), (x + .006, .80), (x + .011, .762, 1)], 4), '#2f6a54', .001, .002, .004, linha=(.0014, '#0a1f1d')) for x in np.arange(-.01, .85, .031)]
    # the lid, pushed off and leaning on the wall: a calm gilt face that never saw this
    L = T.em(.128, .150, 1., .13); c = ct([(-.115, .0, 1), (-.125, .22), (-.118, .36), (-.092, .43), (-.075, .52), (-.045, .575), (0, .592), (.045, .575), (.075, .52), (.092, .43), (.118, .36), (.125, .22), (.115, .0, 1)], 8)
    L.forma(c, ('#c07a34', '#7a4620', (0, .5), (0, .0)), .004, .010, .05, linha=(LN, TINTA))
    n = ct([(-.090, .37, 1), (-.088, .47), (-.055, .562), (0, .580), (.055, .562), (.088, .47), (.090, .37, 1), (.046, .36, 1), (.044, .45), (-.044, .45), (-.046, .36, 1)], 7); L.forma(n, '#27457f', .008, .005, .02, linha=(LF, TINTA))
    with L.dentro(n): [L.linha([(-.1, .375 + i * .022), (.1, .375 + i * .022)], .0050, OCRE, .3) for i in range(10)]
    r_ = ct([(-.045, .515), (-.047, .462), (-.026, .418), (0, .407), (.026, .418), (.047, .462), (.045, .515), (0, .535)], 7); L.ouro(r_, .012, .006, .03, linha=(LF, TINTA))
    for s in (-1, 1): L.forma(ct([(s * .009, .478, 1), (s * .022, .488), (s * .036, .478, 1), (s * .022, .470)], 5), GESSO, .017, .001, .003, linha=(.0016, TINTA)); L.mancha(bola(s * .022, .479, .0062),
        TINTA); L.linha(ab([(s * .007, .494), (s * .022, .502), (s * .040, .491)]), .0030, TINTA)
    L.linha(ab([(.002, .482), (.007, .458), (-.003, .455)]), .0018, '#6a3c14'); L.linha(ab([(-.013, .436), (0, .433), (.013, .436)]), .0026, '#6a3c14')
    for j, k in enumerate((TURQ, VERM, AZUL, OCRE, TURQ)): L.forma(mo.fita(ab([(-.105 + j * .003, .362 - j * .016), (0, .322 - j * .022), (.105 - j * .003, .362 - j * .016)]), .0135), k, .008 + j * .0002, .003, .006, linha=(.0014, TINTA))
    # he: the trunk, then the head
    peito = ct([(.300, .30, 1), (.288, .40), (.238, .478), (.232, .535), (.300, .572), (.385, .592, 1), (.475, .592, 1), (.560, .574), (.628, .540), (.622, .480), (.572, .40), (.562, .30, 1)], 8)
    tiras(O, peito, [(.430, .27, .17), (.430, .40, .17), (.430, .50, .20), (.430, .60, .18)], .012, seed=3, w=.034)
    # the arm that takes hold of the coffin's edge
    bra = membro([(.262, .535, .040, .040), (.205, .455, .038, .036), (.170, .385, .034, .034), (.185, .335, .030, .030), (.215, .292, .026, .028)])
    tiras(O, bra, [(.262, .55, .045), (.205, .455, .042), (.170, .385, .040), (.185, .335, .036), (.22, .28, .034)], .018, seed=5, w=.022)
    v = lambda P: mo.poe(np.asarray(P, float) - [.43, .60], .43, .60, -.09)
    cab = v(ct([(.352, .640), (.346, .700), (.362, .762), (.398, .797), (.440, .802), (.484, .790), (.514, .752), (.522, .695), (.510, .640), (.482, .596), (.440, .580), (.392, .594)], 8))
    pes = ct([(.380, .565, 1), (.376, .625), (.490, .625), (.486, .565, 1)], 5); tiras(O, pes, [(.43, .55, .06), (.43, .60, .06), (.43, .64, .06)], .014, seed=8, w=.020)
    tiras(O, cab, [(.425, .56, .10), (.440, .66, .10), (.450, .74, .10), (.46, .82, .09)], .020, seed=12, w=.028)
    # the gap between two strips, and what looks out of it
    fenda = v(ct([(.350, .702), (.395, .716), (.436, .704), (.480, .717), (.520, .708), (.517, .684), (.476, .678), (.440, .686), (.392, .675), (.353, .682)], 7)); T.forma(fenda, '#0a0a0c', .026, -.004, .008, linha=(LN * .8, TINTA), asp=.9)
    with T.dentro(fenda): T.mancha(caixa(.3, .6, .6, .8), ('#5a1c08', '#0a0608', tuple(v([(.435, .695)])[0]), .10))
    for x, q in ((.393, 1), (.476, -1)):
        cx, cy = v([(x, .695)])[0]; sopro(T, '#ff9a1e', cx, cy, .085, .80, meio=.05)
        T.forma(v(ct([(x - q * .023, .7055, 1), (x, .703), (x + q * .022, .689, 1), (x, .682), (x - q * .017, .686)], 6)), ('#fff6b8', '#ff7a12', (cx, cy), .021), .028, .003, .008, asp=.3, tom=0); sopro(T, '#fffbe0', cx, cy, .013, .95)
    f(O, mo.fita(v(ab([(.338, .733), (.392, .738), (.450, .716), (.505, .722), (.530, .716)], 8)), .017, (0, 0)), '#f3e7c8', .031, .003, .008, LF * .8, '#6d5a38')
    f(O, mo.fita(v(ab([(.340, .672), (.400, .660), (.455, .672), (.522, .664)], 8)), .018, (0, 0)), '#e6d6ae', .031, .003, .008, LF * .8, '#6d5a38')
    T.linha(v(ab([(.396, .628), (.430, .634), (.478, .624)])), [.001, .0065, .001], '#3a2a18', .8)                 # (where a mouth was)
    # loose ends, hanging and flying
    for P, w in (([(.514, .752), (.560, .768), (.600, .742), (.645, .758), (.690, .742)], .018), ([(.35, .655), (.318, .632), (.322, .598), (.292, .575)], .016), ([(.615, .50), (.628, .45), (.610, .405), (.630, .36)], .018)): p = ab(P,
        10); T.forma(mo.fita(p, np.linspace(w, w * .7, len(p)), (0, 0)), ('#efe2c0', '#bfa878', tuple(p[0]), tuple(p[-1])), .024, .003, .008, linha=(LF, TINTA)); T.linha(p, .0009, '#6d5a38', .2, alfa=.6)
    # the arm stretched toward who came in, and its open hand
    bra = membro([(.600, .535, .040, .038), (.655, .500, .036, .036), (.690, .478, .032, .034), (.690, .530, .028, .030), (.694, .590, .024, .026)])
    tiras(O, bra, [(.585, .54, .045), (.655, .500, .042), (.700, .478, .040), (.69, .53, .036), (.694, .60, .032)], .026, seed=9, w=.021)
    H = T.em(.694, .588, .104, pi / 2 - .1)
    q_ = [((.30, .17), (.52, .30), (.74, .36), (.90, .28)), ((.38, .08), (.66, .13), (.92, .15), (1.10, .05)), ((.40, -.03), (.68, -.04), (.95, -.05), (1.12, -.14)), ((.36, -.13), (.62, -.20), (.84, -.25), (.98, -.34)),
        ((.10, -.18), (.26, -.34), (.46, -.42), (.60, -.36))]
    f(H, ct([(-.05, .15), (.20, .20), (.46, .19), (.52, .0), (.44, -.18), (.20, -.20), (-.05, -.15)], 6), '#dccb9f', .029, .004, .012)
    for i, P in enumerate(q_): p = ab(P, 7); f(H, mo.fita(p, np.linspace(.165, .105, len(p))), '#e8dab4', .030 + i * .0003, .004, .008); [l(H, [p[k] + [.0, .06], p[k] + [.03, -.06]], .0012, '#6d5a38', .4) for k in range(4, len(p) - 2, 4)]
    # the coffin: its rim, its side with bands and eyes and invented marks
    T.forma(caixa(-.1, .062, .9, .300), ('#c98a3c', '#6f3f1c', (.62, .10), .62), .030, .004, .010, linha=(LN, TINTA)); T.ouro(caixa(-.1, .286, .9, .318), .036, .007, .010, linha=(LN, TINTA))
    [T.forma(bola(x, .302, .0072), (VERM, TURQ)[i % 2], .043, .003, .004, linha=(.0014, TINTA)) for i, x in enumerate(np.arange(.02, .82, .036))]
    for y0, y1, n_ in ((.262, .280, 26), (.070, .088, 26)): T.forma(caixa(-.1, y0, .9, y1), TINTA, .031, 0,
        .002); [T.forma(caixa(i * .031 + .002, y0 + .003, i * .031 + .029, y1 - .003), (AZUL, GESSO, VERM, GESSO, TURQ, GESSO)[i % 6], .032, .002, .004) for i in range(n_)]
    for x in (.020, .250, .480, .710):
        T.forma(caixa(x, .094, x + .050, .256), '#e6d6ab', .032, .002, .005, linha=(LF, TINTA)); marcas(T, x + .025, .240, 6, .025, int(x * 100))
    for x in (.160, .390, .620):
        T.forma(caixa(x - .078, .100, x + .078, .250), ('#1f5a58', '#123a40', (x, .24), (x, .1)), .032, -.001, .004, linha=(LF, TINTA)); figura_da_arca(T, x, int(x * 100))
    faixa_cor(T, [(0, '#0a1a1a', .75), (.45, '#0a1a1a', .15), (.75, '#0a1a1a', 0), (1, '#0a1a1a', .25)], 0, 0, .8, 0, caixa(-.1, .062, .9, .32)); sopro(T, '#ffb64a', .60, .10, .26, .45, .16)
    M = ct([(.196, .322), (.214, .334), (.246, .330), (.262, .316), (.262, .296), (.24, .29), (.20, .296)], 6); f(O, M, '#dccb9f', .043, .004, .010)
    [f(O, mo.fita(ab([(.206 + i * .0155, .322), (.207 + i * .0160, .298), (.209 + i * .0155, .268 + .004 * abs(i - 1))], 6), [.0160, .0155, .0110]), '#e8dab4', .044 + i * .0002, .004, .007) for i in range(4)]
    # the floor, the lamp on its side, its oil alight
    T.forma(caixa(-.1, -.1, .9, .062), ('#7a5630', '#1c2620', (.62, .05), .45), .010, .002, .006, linha=(LN, TINTA)); sopro(T, '#ffcf6a', .615, .055, .20, .7, .07)
    T.forma(ct([(.44, .040), (.52, .052), (.62, .050), (.69, .042), (.72, .030), (.62, .020), (.50, .022)], 7), ('#ffcf5a', '#c25a18', (.58, .04), .14), .012, .002, .006, linha=(LF, '#5a2408'))
    J = T.em(.690, .046, .150, .30); f(J, ct([(-.42, .12, 1), (-.20, .20), (.14, .22), (.34, .10), (.36, -.06), (.20, -.20), (-.10, -.20), (-.42, -.02, 1)], 7), ('#b9683a', '#6a3018', (0, .1), .4), .018, .012, .030)
    f(J, bola(.02, .16, .13, .035, -.05), '#3a1a10', .028, -.002, .004, LF); l(J, ab([(-.36, .04), (-.05, -.06), (.30, -.04)], 6), .0022, OCRE2, .4)
    for x, h, s in ((.500, .070, 3), (.545, .115, 4), (.596, .085, 7), (.460, .042, 5), (.632, .050, 8)): sopro(T, '#ffb040', x, .045 + h * .4, h * 1.1, .30); fogo(T, x, .036, h, .52, s, .020)
    return acaba(T, .7, sujo=.06)


MARCAS = [[[(-.3, -.3), (0, .3), (.3, -.3)], [(-.15, -.05), (.15, -.05)]], [[(-.3, .1), (0, .3), (.3, .1), (0, -.1), (-.3, .1)], [(0, -.1), (0, -.4)]], [[(-.3, .2), (.3, .2)], [(-.3, 0), (.3, 0)], [(-.2, -.2), (.2, -.2)]],
    [[(-.3, -.2), (-.3, .2), (.3, .2)], [(.05, .2), (.05, -.3)]],
          [[(-.3, 0), (-.15, .2), (0, 0), (.15, .2), (.3, 0)], [(-.3, -.25), (.3, -.25)]], [[(0, .35), (0, -.35)], [(0, .1), (.25, .25)], [(0, -.1), (-.25, .05)]], [[(-.2, -.3), (-.2, .3), (.2, .3), (.2, -.3), (-.2, -.3)]],
              [[(-.3, -.25), (.05, .3), (.3, .1)], [(.1, -.2), (.2, -.2)]]]
def marcas(T, x, y, n, passo, seed=1, cor=TINTA, k=.026, alfa=.9):
    """A column of invented marks: no writing of anybody."""
    r = np.random.default_rng(seed)
    for i in range(n): M = T.em(x, y - i * passo, k); [M.linha(np.array(q, float), .085, cor, .3, alfa=alfa) for q in MARCAS[int(r.integers(0, 8))]]


def figura_da_arca(T, x, seed):
    """On the coffin's side: a winged disc over an open eye."""
    T.ouro(bola(x, .222, .0130), .034, .003, .006, linha=(LF, TINTA)); [T.linha(ab([(x + s * .016, .224), (x + s * .040, .230), (x + s * .066, .220)]), [.008, .006, .002], OCRE2, .3) for s in (-1, 1)]
    E = T.em(x - .004, .160, .092); f(E, ct([(-.46, .0, 1), (-.20, .20), (.10, .22), (.42, -.02, 1), (.10, -.15), (-.2, -.13)], 6), GESSO, .034, .002, .004, LF); E.mancha(bola(.0, .03, .165), TINTA); E.mancha(bola(.05, .08, .04), GESSO)
    l(E, ab([(-.58, .02), (-.22, .27), (.12, .29), (.44, .06), (.74, .02)], 6), .0040, OCRE2, .3); l(E, ab([(-.56, .20), (-.2, .44), (.14, .46), (.56, .26)], 6), .0036, OCRE2, .3); l(E, [(-.02, -.18), (-.05, -.52)], .0045, OCRE2, .3)
    l(E, ab([(.12, -.18), (.32, -.42), (.52, -.44), (.54, -.28), (.42, -.28)], 6), .0032, OCRE2, .3)


# ------------------------------ Bes ------------------------------
def espirito(T, x, y, k, vira):
    """A bad spirit in flight: a shadow all ears and elbows that runs one way and looks back the other."""
    S = T.em(x, y, k, .12, vira); c = ('#5a3a5c', '#22172c', (.0, 1.0), (.0, .1)); z = .004
    f(S, mo.fita(ab([(-.10, .36), (-.30, .44), (-.42, .60), (-.56, .58), (-.60, .70)], 8), [.07, .06, .05, .04, .008]), c, z, .004, .012, LF, '#140c1a')
    for P in ([(.10, .60, .045, .045), (.30, .50, .035, .035), (.50, .62, .022, .022)], [(-.04, .36, .065, .065), (-.26, .28, .045, .045), (-.40, .06, .030, .030)], [(-.02, .36, .070, .070), (.24, .30, .050, .050), (.20, .03, .030, .030)],
        [(-.06, .30, .060, .060), (.02, .46, .085, .085), (.10, .64, .080, .080), (.12, .74, .045, .045)], [(.12, .62, .045, .045), (-.06, .54, .035, .035), (-.20, .68, .022, .022)]):
        f(S, membro(P), c, z + .001, .006, .016, LF, '#140c1a')
    for px, py, d in ((.20, .02, 1), (-.41, .05, .2)): f(S, ct([(px - .04, py + .04), (px + .10 * d + .06, py + .01), (px + .17 * d + .04, py - .05, 1), (px + .02, py - .045), (px - .05, py - .03)], 5), c, z + .001, .004, .010, LF, '#140c1a')
    for px, py in ((.50, .62), (-.20, .68)): [l(S, [(px, py), (px + .09 * cos(a), py + .09 * sin(a))], [.0050, .0012], '#22172c') for a in (.2, .9, 1.7, 2.5)]
    f(S, ct([(.22, .74), (.24, .88), (.44, 1.16, 1), (.16, .98), (.20, 1.24, 1), (.05, .97), (-.14, .90), (-.28, .82), (-.27, .78), (-.12, .775), (-.22, .72), (-.18, .69), (.0, .70), (.12, .68)], 7), c, z + .003, .006, .016, LF, '#140c1a')
    f(S, ct([(-.055, .875, 1), (.02, .925), (.085, .875, 1), (.02, .845)], 5), '#ffd94e', z + .008, .002, .004, None); S.mancha(bola(.035, .885, .024), '#7a1408'); [S.linha([(p, .782), (p - .008, .755)], .012, '#f3e6c8') for p in (-.22, -.17, -.12)]


def bes():
    """He dances: squat, bow-legged, his tongue out, drum in one hand and knives in the other, and whatever was hiding in the corners runs."""
    T = folha_nova('#eab044', 43); O = T.em(0, 0); T.mancha(caixa(-1, -1, 2, 2), ('#f8d77c', '#d07a22', (.40, .48), .58)); P, P2 = '#8f4526', '#6f3019'; g = np.random.default_rng(3)
    for i in range(28):                                               # (the noise he makes, round him)
        a = 2 * pi * (i + .5) / 28; T.linha([(.40 + r * cos(a), .46 + r * sin(a) * 1.05) for r in (.33 + .02 * (i % 2), .36, .46 + .05 * (i % 3))], [.001, .0065, .002], '#b85a18', .3, alfa=.45)
    # what runs away: shadows with round eyes, half out of the picture
    for x, y, k, v in ((.080, .150, .235, True), (.720, .150, .235, False), (.050, .345, .170, True), (.752, .335, .170, False)): espirito(T, x, y, k, v)
    # the floor he stamps
    T.forma(caixa(-.1, -.1, .9, .070), '#9c3f22', .002, .002, .01, linha=(LN, TINTA)); [T.linha([(x, .066), (x - .012, .0)], .0022, '#6a2612', .4) for x in np.arange(-.02, .84, .019)]; T.linha([(-.1, .0705), (.9, .0705)], .0055, OCRE2, .3)
    sopro(T, '#5a1c08', .36, .072, .22, .55, .022)
    for x, s in ((.215, -1), (.29, -.6), (.475, 1), (.40, .5)): T.linha(ab([(x, .080), (x + s * .030, .098), (x + s * .052, .092)]), [.004, .003, .001], '#fff0c0', .2)
    # the lion's tail and skin behind him
    T.forma(mo.fita(ab([(.41, .26), (.455, .20), (.50, .155), (.545, .175), (.565, .225), (.60, .235)], 9), [.034, .028, .022, .018, .016, .014]), '#d9983a', .004, .006, .012, linha=(LN, TINTA))
    f(T.em(.605, .238, .05, .1), ct([(-.2, -.25), (.35, -.35), (.95, .05, 1), (.4, .38), (-.2, .28)], 6), '#5a2c18', .006, .004, .01)
    # legs: one stamps, one flies up
    coxa = membro([(.360, .262, .055, .060), (.262, .235, .058, .056), (.225, .180, .046, .050), (.268, .130, .036, .040), (.286, .102, .030, .032)]); f(O, coxa, P, .010, .012, .035)
    f(O, ct([(.262, .118), (.250, .092), (.200, .080), (.168, .078), (.166, .070, 1), (.320, .070, 1), (.322, .095), (.310, .118)], 7), P, .011, .008, .018)
    [l(O, [(.178 + i * .013, .084 + i * .002), (.176 + i * .013, .073)], .0016, P2, .5) for i in range(4)]
    coxa = membro([(.440, .262, .060, .055), (.545, .262, .052, .058), (.606, .222, .044, .048), (.578, .168, .034, .036), (.560, .140, .028, .030)]); f(O, coxa, P, .010, .012, .035); Q = T.em(.560, .138, 1., -.42)
    f(Q, ct([(-.022, .012), (-.034, -.014), (.0, -.036), (.060, -.042), (.112, -.046, 1), (.116, -.030), (.075, -.014), (.028, .010)], 7), P, .011, .008, .018)
    [l(Q, [(.106 - i * .012, -.030 + i * .002), (.107 - i * .012, -.043)], .0016, P2, .5) for i in range(4)]
    for x, y, a in ((.279, .116, 0.), (.565, .152, .32)): ou(O, mo.fita([(x - .036 * cos(a), y - .036 * sin(a)), (x + .036 * cos(a), y + .036 * sin(a))], .018, (0, 0)), .024, .004, .008)
    # the raised arms
    braL = membro([(.300, .425, .046, .048), (.205, .400, .044, .046), (.140, .405, .038, .042), (.138, .470, .030, .034), (.150, .520, .024, .026)])
    braR = membro([(.500, .425, .048, .046), (.600, .400, .046, .044), (.665, .408, .042, .038), (.664, .475, .034, .030), (.650, .530, .026, .024)]); [f(O, b, P, .012, .011, .032) for b in (braL, braR)]
    # belly and breast, the leopard skin tied on it
    corpo = ct([(.285, .455), (.268, .400), (.262, .330), (.285, .265), (.340, .225), (.400, .215), (.460, .225), (.515, .265), (.538, .330), (.532, .400), (.515, .455), (.40, .475)], 9); f(O, corpo, P, .016, .018, .075)
    T.linha(ab([(.335, .300), (.400, .278), (.465, .300)]), [.001, .003, .001], P2, .5)
    pele = ct([(.300, .470, 1), (.292, .400), (.330, .345), (.400, .318), (.470, .345), (.508, .400), (.500, .470, 1)], 8); f(O, pele, ('#e6ab4e', '#c47c2c', (.4, .44), (.4, .32)), .026, .006, .025)
    with T.dentro(pele):
        for i in range(58): x, y = .29 + .22 * ((i * .7549) % 1), .315 + .150 * ((i * .5698) % 1); [T.mancha(bola(x + .0070 * cos(a), y + .0070 * sin(a), .0036), '#4a2412') for a in np.arange(0, 6, 1.55) + i]
    saia = ct([(.268, .278, 1), (.250, .205), (.232, .170, 1), (.32, .150), (.40, .142), (.48, .150), (.565, .170, 1), (.550, .205), (.532, .278, 1), (.46, .238), (.40, .228), (.34, .238)], 7)
    linho(O, saia, [(.275, .270), (.245, .175)], [(.527, .270), (.558, .175)], 20, z=.028, w=.0020, barra=([(.23, .176), (.40, .148), (.57, .176)], AZUL))
    ou(O, mo.fita(ab([(.262, .286), (.33, .246), (.40, .234), (.47, .246), (.538, .286)], 7), .026, (0, 0)), .034, .005, .010)
    [f(O, bola(x, y, .0068), (VERM, TURQ)[i % 2], .040, .003, .004, .0013) for i, (x, y) in enumerate(ao_longo([(.275, .276), (.33, .246), (.40, .234), (.47, .246), (.525, .276)], 12))]
    # the drum, the knives
    D = T.em(.138, .600, .105, .12); f(D, bola(0, 0, .98, n=48), '#8a2f1c', .020, .008, .012); f(D, bola(0, 0, .84, n=48), ('#fbf0d4', '#dcc089', (-.2, .3), 1.1), .024, .003, .02, LF); D.linha(bola(0, 0, .62, n=48), .035, VERM, .3)
    f(D, bola(0, 0, .22), TURQ, .026, .001, .004, LF); [ou(D, bola(.91 * cos(a), .91 * sin(a), .055), .029, .003, .005, .0012) for a in np.arange(0, 6.2, .52)]
    for a, z in ((.38, .019), (-.12, .021)):
        K = T.em(.655, .545, .165, a); lam = ct([(-.10, .18, 1), (-.16, .55), (-.10, .95), (.12, 1.28, 1), (.16, .85), (.10, .18, 1)], 7); f(K, lam, ('#eef0ea', '#9aa7ac', (-.1, .8), (.15, .5)), z, .005, .012, asp=.25)
        l(K, ab([(.04, .22), (.07, .8), (.10, 1.18)], 6), .0018, '#6a7a80', .5); f(K, mo.fita([(0, -.30), (0, .18)], .13), '#5a2c18', z + .001, .005, .010, LF); ou(K, mo.fita([(-.12, .18), (.12, .18)], .07, (0, 0)), z + .003, .003, .006)
    def punho(x, y, a, v):
        M = T.em(x, y, .054, a, v); f(M, ct([(-.45, -.45), (-.50, .35), (-.1, .60), (.45, .50), (.60, .0), (.42, -.50), (0, -.62)], 7), P, .030, .010, .020)
        [f(M, mo.fita(ab([(-.40, .36 - i * .27), (.05, .42 - i * .27), (.52, .34 - i * .26)], 5), [.26, .28, .22]), P, .033 + i * .0002, .006, .010, LF) for i in range(4)]
    punho(.152, .535, .1, True); punho(.652, .545, -.1, False)
    for x, y, a in ((.147, .488, .12), (.658, .492, -.12)): ou(O, mo.fita([(x - .031 * cos(a), y - .031 * sin(a)), (x + .031 * cos(a), y + .031 * sin(a))], .020, (0, 0)), .030, .004, .008); f(O,
        mo.fita([(x - .030 * cos(a), y - .021 - .031 * sin(a)), (x + .030 * cos(a), y - .021 + .031 * sin(a))], .010, (0, 0)), TURQ, .029, .003, .005, LF)
    # the crown of plumes
    for i, a in ((0, .62), (4, -.62), (1, .32), (3, -.32), (2, 0)):
        q = T.em(.400 - a * .115, .628, .205 - .020 * abs(a), a); c = ct([(-.05, .0, 1), (-.17, .30), (-.18, .72), (-.10, .95), (.02, 1.0), (.17, .90), (.20, .70), (.16, .30), (.05, .0, 1)], 7); k = (AZUL, TURQ, GESSO, TURQ, AZUL)[i]
        f(q, c, (mix(k, '#ffffff', .25), k, (0, .9), (0, .1)), .012 + .001 * (2 - abs(i - 2)), .006, .015); l(q, ab([(0, .0), (-.01, .5), (.03, .92)], 6), [.0040, .0030, .0010], OCRE2 if i != 2 else VERM, .4)
        with q.dentro(c): [l(q, ab([(0, y), (s * .10, y + .05), (s * .20, y + .04)], 5), .0010, mix(k, TINTA, .45), .4, alfa=.7) for y in np.arange(.12, .95, .075) for s in (-1, 1)]
    f(O, ct([(.318, .640, 1), (.40, .622), (.482, .640, 1), (.486, .664, 1), (.40, .648), (.314, .664, 1)], 7), OCRE, .020, .004, .008)
    [f(O, caixa(.324 + i * .0195, .637 - .010 * sin((i + .5) / 8 * pi), .338 + i * .0195, .653 - .010 * sin((i + .5) / 8 * pi)), (VERM, AZUL)[i % 2], .023, .002, .004, .0012) for i in range(8)]
    # the mane: locks curled at the end, two rounds
    cc = (.40, .535)
    for R, n, w, cor, z in ((.172, 22, .046, '#7a3a18', .022), (.142, 18, .046, '#a85a22', .026)):
        for i in range(n):
            a = -pi / 2 + 2 * pi * (i + .5) / n; s = 1 if cos(a) > 0 else -1; q = T.em(cc[0], cc[1], 1., a); r0 = .07
            f(q, mo.fita(ab([(r0, 0), (R * .62, s * .010), (R * .90, -s * .002), (R * 1.0, -s * .020)], 7), [w * .9, w, w * .72, w * .16], (0, 0)), (mix(cor, '#f0b050', .28), cor, (R, 0), (r0, 0)), z + .0002 * (i % 2), .006, .014, LF)
            l(q, ab([(r0 + .03, s * .006), (R * .75, s * .010), (R * .92, -s * .004)], 6), .0013, '#3a1a0c', .5)
    # the lion's round ears, the face
    for s in (-1, 1): f(O, bola(cc[0] + s * .108, cc[1] + .072, .036, .040, -s * .5), P, .031, .009, .016); f(O, bola(cc[0] + s * .110, cc[1] + .072, .020, .024, -s * .5), '#c9805a', .036, -.003, .008, None)
    q = T.em(cc[0], cc[1]); e = lambda pts: [(-x, *r) for x, *r in pts]
    rosto = ct([(-.098, .040), (-.084, .078), (-.045, .094), (0, .088), (.045, .094), (.084, .078), (.098, .040), (.104, -.010), (.092, -.058), (.055, -.094), (0, -.104), (-.055, -.094), (-.092, -.058), (-.104, -.010)], 8)
    f(q, rosto, ('#a5552f', P, (0, .02), .11), .034, .016, .05)
    # the beard in curls, below the mouth
    for i, (x, y) in enumerate(((-.080, -.052), (-.062, -.078), (-.038, -.098), (-.013, -.110), (.013, -.110), (.038, -.098), (.062, -.078), (.080, -.052))): B = q.em(x, y, .034, -x * 9); f(B,
        ct([(-.42, .45), (-.42, -.15), (-.15, -.75), (.25, -.72), (.35, -.40), (.12, -.38), (.40, .10), (.42, .45)], 6), '#7a3a18', .038, .006, .010, LF)
    for s in (-1, 1):
        w = lambda P: [(s * p[0], *p[1:]) for p in P]
        f(q, ct(w([(.012, .008), (.036, -.006), (.074, -.012), (.082, -.030), (.052, -.046), (.018, -.036)]), 7), ('#b56238', P, (s * .045, -.015), .05), .042, .010, .025, LF)          # (the cheeks he puffs)
        f(q, ct(w([(.014, .030, 1), (.030, .050), (.056, .052), (.078, .034, 1), (.058, .020), (.032, .018)]), 6), '#fbf2dc', .044, .004, .010, LN); q.mancha(bola(s * .045, .034, .0135), '#2a5a3a')
        q.mancha(bola(s * .045, .034, .0078), '#0e0908'); q.mancha(bola(s * .045 - .004, .0395, .0032), '#fffdf0')
        l(q, ab(w([(.010, .032), (.030, .054), (.056, .056), (.086, .034)]), 6), [.002, .0050, .0055, .002], TINTA, .4)
        f(q, ct(w([(.008, .058), (.026, .074), (.060, .082), (.088, .062), (.074, .064), (.046, .062), (.020, .050)]), 6), '#3a1a0c', .046, .006, .010, LF)                              # (the brows)
    f(q, ct([(-.014, .042), (-.012, .014), (-.034, -.002), (-.036, -.020), (-.016, -.026), (0, -.022), (.016, -.026), (.036, -.020), (.034, -.002), (.012, .014), (.014, .042)], 7), '#b0603a', .050, .012, .018, LF)
    [q.mancha(bola(s * .018, -.018, .0075, .0050), '#3a140a') for s in (-1, 1)]
    boca = ct([(-.060, -.040, 1), (-.030, -.034), (0, -.040), (.030, -.034), (.060, -.040, 1), (.042, -.066), (0, -.080), (-.042, -.066)], 7); f(q, boca, '#4a1210', .050, -.004, .008)
    with q.dentro(boca): q.mancha(caixa(-.07, -.050, .07, -.03), '#f8efd8'); [q.linha([(x, -.03), (x, -.051)], .0013, '#a89878') for x in np.arange(-.05, .055, .0125)]
    f(q, ct([(-.024, -.050), (0, -.046), (.024, -.050), (.026, -.090), (.012, -.112), (-.012, -.112), (-.026, -.090)], 7), ('#e0705a', '#b83a30', (0, -.06), (0, -.11)), .054, .008, .015, LF)
    l(q, ab([(0, -.056), (.001, -.08), (0, -.098)], 5), .0016, '#8a2420', .4); [l(q, ab([(s * .046, -.030), (s * .064, -.024), (s * .092, -.030)], 5), [.002, .004, .001], '#3a1a0c', .5) for s in (-1, 1)]
    ou(O, mo.fita(ab([(.325, .432), (.360, .408), (.40, .400), (.44, .408), (.475, .432)], 7), .020, (0, 0)), .040, .004, .008)
    [f(O, bola(x, y, .010, .013), k, .040, .005, .008, LF) for (x, y), k in zip(ao_longo([(.338, .404), (.40, .378), (.462, .404)], 7), (TURQ, VERM, AZUL, OCRE, AZUL, VERM, TURQ))]
    return acaba(T, .7, sujo=.05)


# ------------------------------ the boat of the night ------------------------------
def carneiro(H, z, pele='#2f7f78'):
    """The ram's head of the sun by night, looking right, in its own height (0 the jaw, 1 the brow): the long bent nose, the wave of the horns, the beard."""
    H.ouro(mo.fita(ab([(.10, 1.02), (.36, 1.10), (.60, 1.02), (.86, 1.10), (1.12, 1.04)], 8), [.15, .13, .11, .08, .03]), z - .002, .005, .010, linha=(LF / H.k, TINTA))
    H.ouro(mo.fita(ab([(.02, 1.02), (-.26, 1.10), (-.50, 1.02), (-.76, 1.10), (-1.02, 1.04)], 8), [.15, .13, .11, .08, .03]), z - .002, .005, .010, linha=(LF / H.k, TINTA))
    w = ct([(.10, 1.0), (-.22, .98), (-.42, .74), (-.44, .30), (-.52, -.45), (-.50, -.90, 1), (-.02, -.90, 1), (.05, -.45), (.10, .05), (.12, .5)], 8); f(H, w, '#27457f', z, .006, .02)
    with H.dentro(w): [H.linha(ab([(-.62, y + .10), (-.2, y), (.2, y + .06)], 5), .045, OCRE2, .3) for y in np.arange(-.88, 1.0, .125)]
    H.risco(w, LN / H.k, TINTA)
    c = ct([(.04, .98), (.24, .98), (.46, .84), (.66, .62), (.80, .40), (.82, .24), (.74, .12), (.60, .08), (.44, .04), (.24, -.02), (.04, .06), (-.08, .30), (-.10, .70)], 8)
    f(H, c, (mix(pele, '#ffffff', .16), pele, (.25, .7), .6), z + .003, .008, .03)
    f(H, mo.fita(ab([(.34, .05), (.38, -.14), (.46, -.36), (.56, -.42)], 6), [.15, .13, .09, .05]), '#1f2c52', z + .001, .004, .008, LF)
    l(H, ab([(.80, .20), (.66, .22), (.50, .20)], 5), [.001, .0022, .0008], TINTA, .5); l(H, ab([(.70, .42), (.75, .36), (.70, .31)], 5), [.0008, .0022, .0008], TINTA, .5)
    f(H, ct([(-.02, .80), (-.24, .82), (-.42, .66), (-.24, .60), (-.02, .68)], 6), pele, z + .006, .004, .008, LF)
    e = ct([(.10, .68, 1), (.22, .77), (.36, .72), (.44, .60, 1), (.28, .60)], 6); H.mancha(e, '#fbf2dc'); H.mancha(bola(.28, .68, .062), '#1a1210'); l(H, ab([(-.02, .66), (.10, .69), (.22, .78), (.37, .73), (.47, .59)], 6), .0030, TINTA, .4)
    l(H, ab([(-.0, .63), (.12, .65), (.28, .59), (.45, .59)], 6), .0018, TINTA, .4)
    # the curled horn over the ear, of gold
    t = np.linspace(0, 1, 30); q = np.stack([.0 + (.30 - .20 * t) * np.cos(1.9 + t * 5.0), .56 + (.30 - .20 * t) * np.sin(1.9 + t * 5.0)], 1); H.ouro(mo.fita(q, np.linspace(.15, .05, 30)), z + .010, .006, .012, linha=(LF / H.k, TINTA))
    [l(H, [q[i] * 1. + (q[i] - [0, .56]) * .20, q[i] - (q[i] - [0, .56]) * .20], .0012, '#7a4a12', .6) for i in range(2, 26, 3)]


def porta(T, s, seed):
    """One jamb of the gate of fire: a dark tower with its bands, coals along its top, tongues of flame above them."""
    x = lambda q: .40 + s * q; P = [(x(.215), .16), (x(.232), .655), (x(.46), .655), (x(.46), .16)]; T.forma(P, ('#4a1a1c', '#1d0c16', (x(.22), .62), (x(.40), .3)), .004, .006, .02, linha=(LN, TINTA))
    with T.dentro(P):
        for i, y in enumerate(np.arange(.20, .66, .052)): T.linha([(0, y), (.8, y)], .0024, '#120810', .5); [T.linha([(x(.20 + j * .062 + .031 * (i % 2)), y), (x(.20 + j * .062 + .031 * (i % 2)), y + .052)], .0020, '#120810', .5) for j in range(5)]
        for y in (.585, .30): T.forma([(x(.0), y - .017), (x(.5), y - .017), (x(.5), y + .017), (x(.0), y + .017)], '#120810', .008, .001,
            .003); [T.forma(bola(x(.250 + i * .034), y, .0125), ('#c8431f', OCRE)[i % 2], .010, .004, .006, linha=(.0014, TINTA)) for i in range(6)]
        faixa_cor(T, [(0, '#ff8a2a', .75), (.55, '#ff6a1a', .15), (1, '#ff6a1a', 0)], 0, .66, 0, .36)
    T.forma([(x(.205), .652), (x(.196), .688), (x(.48), .688), (x(.48), .652)], ('#7a2a1c', '#3a1218', (0, .69), (0, .65)), .012, .004, .008, linha=(LN, TINTA))
    for i, (d, h) in enumerate(((.225, .135), (.268, .175), (.318, .150), (.362, .190), (.405, .15))): fogo(T, x(d), .690, h, .42, seed + i, .014)


def barca():
    """The old sun goes home by the river underneath: ram-headed, in the boat of gold; the gate of fire opens, and the golden rope draws him on."""
    T = folha_nova('#1a0a18', 44); O = T.em(0, 0); g = np.random.default_rng(8); C = (.392, .600)
    faixa_cor(T, [(0, '#0b0a1c'), (.28, '#2a0f22'), (.60, '#6a1c1c'), (.85, '#3a0f1a'), (1, '#160812')], 0, 0, 0, .9); sopro(T, '#ff7a24', *C, .50, .75); sopro(T, '#ffc45a', *C, .30, .6)
    for i in range(40): a = 2 * pi * (i + .5) / 40; T.linha([(C[0] + r * cos(a), C[1] + r * sin(a)) for r in (.185, .23, .30 + .06 * (i % 3))], [.001, .0055, .001], '#ffb34a', .1, alfa=.42)
    T.ouro(bola(*C, .172, n=80), .003, .006, .018, linha=(LN, TINTA)); T.forma(bola(*C, .156, n=80), ('#f0642c', '#8c1f1c', (C[0], C[1] + .03), .165), .006, .010, .09, linha=(LF, TINTA), tom=0, asp=.45)
    [T.forma(bola(C[0] + .164 * cos(a), C[1] + .164 * sin(a), .0052), '#7a1c1a', .010, .002, .004) for a in np.arange(0, 6.28, 2 * pi / 44)]
    porta(T, -1, 3); porta(T, 1, 12)
    # the water: black, the fire walking on it, drowned stars
    T.forma(caixa(-.1, -.1, .9, .232), ('#4a1a2a', '#0a0c22', (0, .23), (0, .03)), .010, .001, .004, tom=0)
    faixa_cor(T, [(0, '#ff8a2a', 0), (.35, '#ff7a24', .45), (.5, '#ffb34a', .55), (.65, '#ff7a24', .45), (1, '#ff8a2a', 0)], .05, 0, .75, 0, caixa(-.1, .17, .9, .232))
    ziguezague(T, -.05, .85, .010, .224, .0190, .050, .0056, .0026, '#c4642f', 9, .8)
    for i in range(9): x, y = .06 + .085 * i + g.uniform(-.02, .02), g.uniform(.03, .12); T.forma([(x + r * cos(pi / 2 + k * pi / 5), y + r * sin(pi / 2 + k * pi / 5)) for k in range(10) for r in ((.0125 if k % 2 == 0 else .0045),)], '#8fa7d8',
        .012, .002, .004, linha=(.0010, '#0a0c22'))
    # the boat
    topo = [(.066, .500), (.062, .420), (.100, .338), (.180, .292), (.290, .276), (.400, .272), (.510, .276), (.620, .292), (.700, .338), (.738, .420), (.734, .500)]
    fundo_ = [(.758, .500), (.772, .405), (.735, .290), (.640, .222), (.520, .196), (.400, .190), (.280, .196), (.160, .222), (.065, .290), (.028, .405), (.042, .500)]
    for x in (.150, .190): T.forma(mo.fita([(x + .055, .47), (x - .045, .085)], .0105), '#9a5530', .016, .004, .005, linha=(LF, TINTA)); q = T.em(x - .047, .085, 1., -.25); f(q,
        ct([(0, .07, 1), (-.022, .02), (-.018, -.045), (.018, -.045), (.022, .02)]), OCRE2, .017, .004, .008); [l(q, [(k, .035 - abs(k)), (k, -.04)], .0014, VERM) for k in (-.008, .0, .008)]
    casco = ct([(*topo[0], 1), *topo[1:-1], (*topo[-1], 1), (*fundo_[0], 1), *fundo_[1:-1], (*fundo_[-1], 1)], 9); T.ouro(casco, .020, .012, .030, linha=(LN * 1.2, TINTA)); t_, b_ = ao_longo(topo, 60), ao_longo(fundo_[::-1], 60)
    with T.dentro(casco):
        for k, w, c in ((.22, .0085, '#27457f'), (.80, .0075, '#8c2c1b')): T.linha(t_ + (b_ - t_) * k, w, c, .5)
        for i in range(4, 57, 2): T.linha([t_[i] + (b_[i] - t_[i]) * .32, t_[i] + (b_[i] - t_[i]) * .70], .0028, '#6b3c16', .6)
        for i in (9, 50): T.forma(mo.fita([t_[i], b_[i]], .036, (0, 0)), '#27457f', .034, .003, .006, linha=(LF, TINTA)); T.forma(mo.fita([t_[i], b_[i]], .012, (0, 0)), TURQ, .036, .002, .004)
        faixa_cor(T, [(0, '#2a0c14', .55), (1, '#2a0c14', 0)], 0, .19, 0, .26)
    E = T.em(.618, .262, .036, .22); f(E, ct([(-1.0, .02, 1), (-.4, .42), (.3, .44), (1.0, -.08, 1), (.3, -.32), (-.4, -.28)], 6), GESSO, .036, .002, .005, LF); E.mancha(bola(.05, .06, .34), '#2a1512')
    l(E, ab([(-1.5, .05), (-.5, .55), (.3, .58), (1.15, -.1)], 6), .0040, TINTA, .4)
    umbela(T, .054, .496, .082, .55, 1., .95, .022); umbela(T, .746, .496, .082, -.55, 1., .95, .022)
    # the rope: gold, twisted, taut from the prow out of the picture
    r_ = ab([(.700, .318), (.742, .270), (.790, .226), (.85, .185)], 12); sopro(T, '#ffd27a', .76, .25, .10, .5); T.ouro(mo.fita(r_, .0165, (0, 0)), .040, .007, .008, linha=(LF, TINTA))
    [T.linha([p + [-.006, -.010], p + [.007, .006]], .0022, '#6b3c16', .7) for p in r_[1:-1]]; T.ouro(bola(.700, .320, .0165), .042, .006, .010, linha=(LF, TINTA))
    # the helmsman and the one who looks ahead, small as men are beside him
    for x, v in ((.172, False), (.600, False)):
        u = .0128; L = T.em(x, .284 if x < .4 else .286, u); perna(L, (-.5, 8.6), (-.8, 4.6), (-1.2, .5), HOMEM, .030, -1, .95, 0, None); perna(L, (.5, 8.6), (1.2, 4.7), (1.5, .5), HOMEM, .031, -1, .95, 0, None)
        linho(L, ct([(-1.5, 9.8, 1), (1.4, 9.8, 1), (2.6, 5.2, 1), (-1.9, 5.0, 1)], 6), [(-1.2, 9.6), (-1.6, 5)], [(1.2, 9.6), (2.4, 5.2)], 6, z=.033, w=.0010); B = tronco(L, 0, 9.6, 0, 'tunica', cinta=VERM, z=.034)
        colar(L, 0, 14.0, [(1.6, [TURQ]), (2.2, [VERM, OCRE])], z=.037, gotas=None, fio=OCRE, conta=.006)
        if x < .4: braco(L, (2.4, 13.1), (3.4, 10.6), (2.6, 13.4), HOMEM, 'punho', .038, 1, pulso=None); braco(L, (-2.4, 13.1), (-3.0, 10.6), (.6, 11.4), HOMEM, 'punho', .038, 1, pulso=None)
        else: braco(L, (2.4, 13.1), (4.0, 12.2), (6.0, 14.0), HOMEM, 'aberta', .038, -1, pulso=None); braco(L, (-2.4, 13.1), (-3.1, 10.4), (-2.9, 8.0), HOMEM, 'punho', .038, 1, pulso=None)
        cabeca(L, .1, 14.6, 3.7, HOMEM, 'curta', z=.038, pescoco=(0, 13.7, .8), fita_=OCRE)
    # the god: wrapped to the feet in white and gold, his disc behind him, the staff before him
    u = .0236; L = T.em(.385, .276, u); sopro(T, '#5a1410', .385, .30, .13, .5, .03)
    man = ct([(-1.5, 13.3), (-2.35, 12.0), (-2.45, 9.6), (-1.75, 7.6), (-1.95, 5.0), (-1.45, 2.4), (-1.35, .5, 1), (-1.2, 0, 1), (2.5, 0, 1), (2.3, .55), (1.35, 1.0), (1.55, 3.0), (1.85, 5.2), (1.45, 7.6), (2.15, 9.8), (2.35, 12.0), (1.5, 13.3)],
        8); linho(L, man, None, None, 0, z=.040, red=.011, omb=.05, cor=('#f6ecd4', '#cdb68a', (-.8, 9), (1.9, 3)))
    with L.dentro(man):
        for k in range(-4, 14): [l(L, ab([(-3, k * .95 + (0 if s > 0 else 1.9)), (0, k * .95 + .95), (3, k * .95 + (1.9 if s > 0 else 0))], 4), .0020, (VERM, TURQ)[(k + (s > 0)) % 2], .4, alfa=.85) for s in (-1, 1)]
    L.risco(man, LN / u, TINTA); faixa(L, [(.35, 8.2), (.45, 4.5), (.55, .5)], .82, OURO, .047, None, ouro=True); marcas(T, .385 + .45 * u, .276 + 7.6 * u, 7, .023, 5, '#5a2c12', .020)
    colar(L, 0, 13.2, [(1.35, [VERM]), (1.85, [TURQ, AZUL]), (2.35, ['ouro', VERM]), (2.85, [AZUL, TURQ])], z=.048)
    braco(L, (-1.9, 10.6), (-1.7, 8.9), (1.7, 9.3), '#2f7f78', 'punho', .050, 1, pulso=OURO, esc=.9); C_ = L.em(2.75, 0, 1.); f(C_, caixa(-.13, .1, .13, 16.6), 'ouro', .049, .003, .005, LF)
    f(C_, ct([(-.13, 16.4, 1), (-.25, 17.2), (-.6, 18.1, 1), (-.1, 17.75), (.25, 17.45), (.85, 17.2), (1.5, 16.6), (1.55, 16.3, 1), (.8, 16.5), (.13, 16.4, 1)], 6), 'ouro', .050, .004, .008, LF); mao(L, 1.75, 9.3, .06, 'punho', '#2f7f78', .053)
    f(L, ct([(-.9, 12.9, 1), (-.75, 14.8), (.9, 14.8), (.95, 12.9, 1)], 6), '#2f7f78', .046, .006, .02); H = L.em(-.05, 14.3, 3.15); carneiro(H, .054)
    d = L.em(.35, 18.55); d.ouro(bola(0, 0, .95), .056, .005, .014, linha=(LF / u, TINTA)); d.forma(bola(0, 0, .72), ('#f0642c', '#a32a1c', (0, .2), .9), .059, .005, .014, asp=.4)
    return acaba(T, .5, sujo=.05)


# ------------------------------ Taweret ------------------------------
def taweret():
    """Blue as glazed clay, belly and all, she fills the doorway of the lit room and leans on the sign of shelter; nothing gets by."""
    T = folha_nova('#b05a38', 45); O = T.em(0, 0); A1, A2 = '#3fa3a0', '#1f6a78'; T.mancha(caixa(-1, -1, 2, 2), ('#c76a42', '#8a3c26', (.4, .5), .6))
    # the room behind her: warm, a bed made up, the lamp on its stand
    T.forma(caixa(.110, .062, .690, .770), ('#f0b04e', '#6a2f16', (.215, .545), .46), .001, -.002, .02, linha=(LN, TINTA)); sopro(T, '#ffe9a0', .205, .560, .22, .85)
    with T.dentro(caixa(.110, .062, .690, .770)):
        T.forma(caixa(0, 0, .8, .125), ('#8a4a24', '#5a2a14', (.2, .12), .4), .002, .001, .004, linha=(LF, '#4a2010')); [T.linha([(.10 + i * .06, .125), (.06 + i * .066, .06)], .0016, '#4a2010', .4, alfa=.7) for i in range(11)]
        for x in np.arange(.13, .70, .036): T.forma(ct([(x - .012, .715, 1), (x - .006, .740), (x - .012, .757), (x, .768), (x + .012, .757), (x + .006, .740), (x + .012, .715, 1)], 4), '#b5622c', .002, .002, .004, linha=(.0014, '#5a2a14'))
        T.linha([(0, .708), (.8, .708)], .004, '#5a2a14')
        for y, c in ((.205, '#e9dcc0'), (.186, VERM2)): T.forma(ct([(.520, y - .016, 1), (.520, y + .010), (.60, y + .014), (.72, y + .012), (.72, y - .016, 1)], 5), c, .003, .005, .010, linha=(LF, '#5a2a14'))
        T.forma(caixa(.505, .158, .72, .172), '#7a4020', .004, .003, .006, linha=(LF, '#4a2010'))
        [T.forma(mo.fita(ab([(x, .160), (x + .006, .13), (x, .10)], 5), [.022, .015, .020]), '#7a4020', .003, .003, .006, linha=(LF, '#4a2010')) for x in (.530, .67)]
        T.forma(mo.fita(ab([(.545, .222), (.575, .236), (.605, .222)], 5), .012, (0, 0)), '#7a4020', .006, .003, .005, linha=(LF, '#4a2010'))
    T.forma(caixa(.198, .130, .212, .520), '#7a4020', .004, .004, .006, linha=(LF, '#4a2010')); T.forma(ct([(.165, .128, 1), (.198, .150), (.212, .150), (.245, .128, 1)], 5), '#7a4020', .004, .004, .008, linha=(LF, '#4a2010'))
    T.ouro(ct([(.150, .542, 1), (.170, .520), (.205, .512), (.240, .520), (.262, .545, 1), (.205, .536)], 6), .006, .006, .012, linha=(LF, TINTA)); fogo(T, .205, .538, .105, .50, 4, .010); fogo(T, .250, .545, .060, .50, 5, .010)
    # the door's frame: white posts, blocks of colour, the hollow cornice over it
    for x0 in (.044, .690):
        T.forma(caixa(x0, .040, x0 + .066, .775), ('#efe2c4', '#cdb688', (x0, .5), (x0 + .066, .3)), .008, .005, .010, linha=(LN, TINTA))
        for i, y in enumerate(np.arange(.062, .75, .0365)): T.forma(caixa(x0 + .013, y, x0 + .053, y + .027), (AZUL, VERM, TURQ, OCRE)[i % 4], .012, .003, .006, linha=(LF * .8, TINTA))
    T.forma(ct([(.028, .775, 1), (.034, .800), (.010, .845, 1), (.790, .845, 1), (.766, .800), (.772, .775, 1)], 5), '#efe2c4', .012, .006, .012, linha=(LN, TINTA))
    [T.forma(ct([(.030 + i * .0375 + .004, .782, 1), (.030 + i * .0375 + .002, .84, 1), (.030 + i * .0375 + .033, .84, 1), (.030 + i * .0375 + .031, .782, 1)], 3), (AZUL, VERM, VERDE)[i % 3], .015, .004, .006,
        linha=(LF * .7, TINTA)) for i in range(20)]
    T.forma(caixa(-.1, -.1, .9, .062), '#7a3420', .010, .003, .008, linha=(LN, TINTA)); [T.linha([(x, .058), (x - .01, 0)], .002, '#4a1c10', .4) for x in np.arange(.02, .82, .04)]; sopro(T, '#3a120a', .40, .062, .28, .65, .024)
    # the crocodile's back that hangs down hers
    p = ab([(.300, .640), (.238, .540), (.205, .420), (.200, .300), (.196, .190), (.165, .105), (.105, .078)], 9); w = np.interp(np.linspace(0, 1, len(p)), [0, .2, .6, .85, 1], [.05, .085, .080, .050, .012])
    D = np.gradient(p, axis=0); D /= np.hypot(*D.T)[:, None]; N = np.stack([D[:, 1], -D[:, 0]], 1)
    for i in range(4, len(p) - 3, 3): b = p[i] + N[i] * w[i] * .42; T.forma([b - D[i] * .017, b + N[i] * .030 + D[i] * .008, b + D[i] * .020], '#3f7d4e', .013, .004, .008, linha=(LF, TINTA))
    q = mo.fita(p, w, (0, 0)); T.forma(q, ('#6fa35c', '#2f6440', (.25, .5), (.17, .2)), .014, .010, .035, linha=(LN, TINTA))
    with T.dentro(q):
        for i in range(2, len(p) - 1, 2): T.linha([p[i] - N[i] * w[i] * .6, p[i] + D[i] * .006, p[i] + N[i] * w[i] * .6], .0020, '#1f4a30', .6)
        for k in (-.22, .08, .32): T.linha(p + N * (w * k)[:, None], .0018, '#1f4a30', .5)
    # legs: thick as posts, a lion's toes
    def pata(x, y, z, c):
        P = ct([(x - .058, y + .12), (x - .060, y + .03), (x - .064, y, 1), (x + .096, y, 1), (x + .106, y + .022), (x + .080, y + .044), (x + .056, y + .060), (x + .056, y + .12)], 7)
        f(O, P, (c, mix(c, TINTA, .28), (x - .02, y + .08), .12), z, .012, .030)
        [l(O, ab([(x + .040 + i * .021, y + .040 - i * .004), (x + .050 + i * .021, y + .020), (x + .046 + i * .021, y + .003)], 5), [.0008, .0026, .001], TINTA, .6) for i in range(3)]
        [f(O, ct([(x + .056 + i * .020, y + .010, 1), (x + .070 + i * .020, y + .008), (x + .066 + i * .020, y - .003, 1)], 4), GESSO, z + .008, .002, .004, .0012) for i in range(3)]
        ou(O, mo.fita(ab([(x - .064, y + .074), (x, y + .066), (x + .062, y + .078)], 5), .020, (0, 0)), z + .010, .004, .008)
    pata(.465, .062, .014, mix(A1, A2, .55)); pata(.335, .062, .018, A1)
    # the body in its linen: a belly like a full jar
    v = ct([(.300, .500), (.262, .430), (.246, .330), (.252, .220), (.262, .135, 1), (.38, .118), (.545, .138, 1), (.598, .205), (.622, .290), (.602, .375), (.545, .440), (.470, .500)], 9)
    linho(O, v, None, None, 0, z=.022, red=.018, omb=.085, cor=('#f8efd9', '#cdb485', (.45, .35), .26))
    with T.dentro(v):
        pregas(O, [(.30, .47), (.36, .30), (.33, .12)], [(.52, .46), (.64, .30), (.56, .13)], 13, .0019); pregas(O, [(.25, .40), (.24, .28), (.27, .13)], [(.30, .47), (.355, .30), (.325, .12)], 5, .0017)
        T.linha(ab([(.25, .152), (.38, .134), (.56, .154)]), .014, AZUL, .4); T.linha(ab([(.25, .166), (.38, .148), (.565, .168)]), .0035, OCRE)
        sopro(T, '#8a6a3a', .30, .22, .10, .28, .20)
    T.risco(v, LN, TINTA); faixa(O, [(.262, .415), (.36, .392), (.47, .405), (.566, .428)], .036, VERM, .034, OCRE2)
    [f(O, ct([(x, .400, 1), (x + .036, .392, 1), (x + .036 + d, y, 1), (x - .004 + d, y + .006, 1)], 4), VERM, z, .004, .008) for x, d, y, z in ((.425, .030, .205, .0325), (.440, -.012, .235, .034))]
    [T.linha([(x + d - .003, y + .012 + k), (x + .034 + d, y + .008 + k)], .0026, OCRE2, .3) for x, d, y in ((.425, .030, .205), (.440, -.012, .235)) for k in (0, .009, .018)]
    # the sign of shelter: a mat of reeds rolled and bound, in lapis and gold
    a = np.linspace(-pi / 2 + .34, 3 * pi / 2 - .34, 40); la = np.stack([.640 + .052 * np.cos(a), .322 + .072 * np.sin(a)], 1)
    esq, dir_ = ab([(.590, .066), (.606, .150), (.650, .235), tuple(la[0])], 8), ab([(.692, .066), (.676, .150), (.630, .235), tuple(la[-1])], 8)
    q = np.concatenate([dir_[:-1], la[::-1], esq[::-1][1:]])
    joia(O, q, np.full(len(q), .036), ('#2f56b0', '#1a2f78', (.62, .38), (.65, .08)), .036, .0055, 40)
    ou(O, mo.fita([(.606, .222), (.674, .222)], .032, (0, 0)), .044, .006, .010); [f(O, bola(.616 + i * .012, .222, .0050), (VERM, TURQ)[i % 2], .050, .003, .004, .0012) for i in range(5)]
    # her arms, a paw on it
    b = membro([(.500, .455, .034, .036), (.560, .405, .032, .036), (.612, .405, .028, .028), (.640, .420, .024, .022)]); f(O, b, mix(A1, A2, .55), .033, .008, .022)
    b = membro([(.352, .470, .046, .050), (.388, .380, .044, .046), (.440, .335, .040, .042), (.530, .362, .032, .034), (.590, .392, .027, .028)]); f(O, b, (A1, A2, (.40, .42), .20), .046, .012, .034)
    M = ct([(.572, .418), (.606, .432), (.650, .424), (.672, .400), (.664, .376), (.630, .366), (.584, .364)], 7); f(O, M, A1, .048, .010, .020)
    for i in range(3): l(O, ab([(.640 + i * .001, .412 - i * .014), (.660, .408 - i * .014), (.672, .402 - i * .013)], 4), [.0008, .0024, .0008], TINTA, .6)
    ou(O, mo.fita(ab([(.562, .412), (.574, .384), (.578, .352)], 5), .022, (0, 0)), .056, .004, .008); lotus_linha(O, .335, .150, .040, .1, '#123c58')
    # the collar, the wig, the head
    colar(T.em(.405, .548, .052), 0, 0, [(1.20, [VERM]), (1.62, [TURQ, AZUL]), (2.04, ['ouro', VERM]), (2.46, [AZUL, TURQ, GESSO])], z=.040, conta=.0085, fy=.98)
    c = ct([(.330, .690), (.370, .694), (.420, .680), (.462, .676), (.492, .652), (.520, .640), (.560, .648), (.594, .652), (.628, .640), (.652, .604), (.650, .566), (.622, .538), (.570, .522), (.500, .512), (.430, .505), (.350, .52), (.31, .60)],
        9); f(O, c, ('#56b5ae', A2, (.50, .62), .20), .050, .016, .050)
    T.linha(ab([(.648, .578), (.610, .566), (.560, .562), (.505, .570), (.478, .590)]), [.002, .0045, .0045, .003, .001], TINTA, .7)
    for x, y, h in ((.612, .565, .024), (.560, .562, .018)): f(O, ct([(x - .009, y, 1), (x - .006, y + h * .7), (x, y + h, 1), (x + .008, y + h * .6), (x + .009, y, 1)], 5), GESSO, .066, .004, .006, LF)
    f(O, ct([(.592, .650), (.606, .668), (.628, .664), (.636, .644), (.614, .636)], 6), '#56b5ae', .064, .007, .012, LF); T.mancha(bola(.616, .652, .0095, .0055, -.3), '#0c2a34')
    for x, y in ((.560, .618), (.582, .606), (.604, .616), (.572, .592), (.598, .594), (.622, .602)): T.mancha(bola(x, y, .0028), '#123c58')
    e = ct([(.420, .634, 1), (.438, .650), (.462, .650), (.484, .632, 1), (.460, .622), (.438, .624)], 7); f(O, ct([(.408, .634), (.432, .664), (.470, .664), (.496, .632), (.466, .610), (.430, .612)], 7), '#56b5ae', .062, .008, .014, LF)
    f(O, e, '#fbf2dc', .070, .003, .006, LF); T.mancha(bola(.456, .636, .0135), '#a8641e'); T.mancha(bola(.457, .636, .0082), '#0e0908'); T.mancha(bola(.4525, .6405, .0030), '#fffdf0')
    T.linha(ab([(.372, .632), (.402, .634), (.424, .640), (.442, .654), (.464, .654), (.490, .630)]), [.003, .0055, .0050, .0050, .0050, .002], TINTA, .4)
    T.linha(ab([(.408, .682), (.440, .694), (.476, .684), (.502, .662)]), [.002, .006, .006, .002], '#12303a', .4)
    W = '#1f2f5e'; pe_ = ct([(.415, .700, 1), (.352, .712), (.292, .690), (.258, .630), (.244, .540), (.236, .440), (.240, .372, 1), (.345, .372, 1), (.352, .450), (.372, .520), (.386, .580), (.392, .640)], 9); f(O, pe_, W, .058, .012, .040)
    with T.dentro(pe_):
        for i in range(13): u_ = i / 12; T.linha(ab([(.415 - .10 * u_, .705 - .01 * u_), (.385 - .110 * u_, .60), (.365 - .118 * u_, .48), (.345 - .108 * u_, .37)]), .0030, OCRE2 if i % 3 == 1 else '#4d6aa8', .5)
        for y in (.380, .398): T.linha([(.2, y), (.4, y)], .0075, OCRE, .4)
    T.risco(pe_, LN, TINTA); f(O, ct([(.342, .672), (.330, .706), (.348, .728), (.374, .722), (.380, .690), (.366, .668)], 7), '#56b5ae', .068, .007, .012)
    f(O, ct([(.350, .680), (.344, .704), (.356, .714), (.368, .706), (.368, .684)], 6), '#b5674a', .072, -.002, .004, None)
    # her crown: a ring of cobras, a disc between two plumes
    for s in (-1, 1): q = T.em(.395 + s * .020, .722, .125, -s * .16 - .10); c = ct([(-.12, 0, 1), (-.20, .5), (-.12, .95), (.04, 1.02), (.18, .85), (.20, .45), (.12, 0, 1)], 6); f(q, c, (TURQ, AZUL, (0, 1), (0, 0)), .062, .005, .012); l(q,
        [(0, 0), (0, .95)], .0024, OCRE2, .4); [l(q, [(0, y), (k * .2, y + .08)], .0010, '#12303a', .4) for y in np.arange(.1, .9, .11) for k in (-1, 1)]
    ou(O, bola(.398, .770, .030), .068, .006, .014); f(O, bola(.398, .770, .0225), ('#ec8234', '#a92f1c', (.395, .775), .025), .072, .005, .012, LF)
    T.ouro(ct([(.345, .700, 1), (.340, .734, 1), (.450, .728, 1), (.444, .692, 1), (.395, .704)], 5), .070, .006, .010, linha=(LN, TINTA))
    [f(O, bola(.352 + i * .0150, .7165 - .0006 * i, .0050), (VERM, TURQ)[i % 2], .076, .003, .004, .0012) for i in range(7)]
    return acaba(T, .7, sujo=.05)


def lotus_linha(L, x, y, k, g, cor):
    """An open lotus in brush line alone, as they painted it on the glaze."""
    q = L.em(x, y, k, g); [l(q, ab([(0, 0), (a * .55 - .10, .5), (a * .95, 1. - abs(a) * .3), (a * .55 + .12, .45), (0, 0)], 6), .0019, cor, .4) for a in (-.9, -.45, 0, .45, .9)]; l(q, ab([(0, 0), (.06, -.5), (-.05, -1.0)], 5), .0020, cor, .4)


# ------------------------------ Maat ------------------------------
def pluma(L, z, c0='#fffaf0', c1='#cfe0e2', fio='#9a7a3a', barba='#7fa9b4'):
    """The ostrich feather, a unit high, its tip bent over: the barbs one by one."""
    e = ab([(0, 0), (-.02, .35), (.0, .68), (.08, .90), (.20, .97)], 9)
    c = ct([(-.03, .02, 1), (-.13, .20), (-.17, .48), (-.15, .76), (-.04, .97), (.14, 1.05), (.27, .98), (.27, .86), (.19, .80), (.20, .60), (.17, .34), (.10, .14), (.03, .02, 1)], 8); f(L, c, (c0, c1, (0, .9), (0, .1)), z, .006, .014)
    with L.dentro(c):
        for i in range(3, len(e) - 2):
            for s in (-1, 1): p = e[i]; l(L, ab([p, p + [s * .09, .045], p + [s * .20, .03]], 4), .0011, barba, .4, alfa=.8)
    l(L, e, np.linspace(.0052, .0014, len(e)), fio, .3)


def prato(T, x, y, r, y1, dx=0.):
    """One pan of the scale on its three cords from (x, y1)."""
    for d in (-1, 0, 1): T.linha([(x, y1), (x + d * r * .92, y + .004)], .0030, '#6b3c16', .4)
    O = T.em(0, 0); ou(O, ct([(x - r, y + .008, 1), (x, y + .003), (x + r, y + .008, 1), (x + r * .74, y - .020), (x, y - .034), (x - r * .74, y - .020)], 7), .010, .009, .020, LN)
    T.linha(ab([(x - r * .8, y - .010), (x, y - .018), (x + r * .8, y - .010)]), .0024, '#7a4a12', .5); ou(O, bola(x, y1, .0085), .012, .004, .006)


def maat():
    """She kneels on her own measure and opens her wings before the great scale: in one pan the sun, in the other the moon, and the beam does not stir."""
    T = folha_nova('#eadfc3', 46); O = T.em(0, 0); C = (.40, .555)
    T.mancha(caixa(-1, -1, 2, 2), ('#fbf4e0', '#cdb98d', (.40, .56), .62)); T.forma(bola(*C, .262, n=90), ('#f3cf82', '#e2b25a', C, .26), .001, .0015, .006, linha=(.0030, '#a8782e'), tom=0)
    [T.linha([(C[0] + .243 * cos(a + d), C[1] + .243 * sin(a + d)) for d in np.linspace(0, .085, 5)], .0040, '#a4452c', .3) for a in np.arange(0, 6.28, 2 * pi / 40)]
    for i, x in enumerate((.050, .135, .665, .750)): marcas(T, x, .84, 26, .031, 30 + i, ('#b98f55', '#b5653e')[i % 2], .024, .5); T.linha([(x + (.042 if i % 2 == 0 else -.040), .02), (x + (.042 if i % 2 == 0 else -.040), .88)], .0018, '#b98f55',
        .3, alfa=.6)
    # the ground, and the wedge that is her sign: she is set upon the straight and level
    T.forma(caixa(-.1, -.1, .9, .046), '#27457f', .002, .002, .008, linha=(LN, TINTA)); [T.forma(caixa(-.02 + i * .036, .010, .010 + i * .036, .034), (GESSO, VERM, GESSO, TURQ)[i % 4], .005, .003, .005, linha=(LF * .8, TINTA)) for i in range(24)]
    ou(O, ct([(.168, .046, 1), (.640, .046, 1), (.640, .098, 1), (.205, .098, 1)], 3), .008, .006, .012, LN); [f(O, caixa(.222 + i * .0345, .058, .246 + i * .0345, .086), (AZUL, TURQ, VERM)[i % 3], .014, .003, .005, LF) for i in range(12)]
    # the beam behind her, the pans
    yb = .318; ou(O, mo.fita(ab([(.040, yb + .016), (.10, yb + .006), (.40, yb), (.70, yb + .006), (.760, yb + .016)], 8), [.010, .020, .026, .020, .010]), .007, .006, .010, LN)
    [ou(O, bola(x, yb + .017, .012), .009, .005, .008) for x in (.040, .760)]
    prato(T, .102, .168, .072, yb); prato(T, .698, .168, .072, yb)
    T.ouro(bola(.102, .214, .043, n=48), .014, .007, .014, linha=(LF, TINTA)); T.forma(bola(.102, .214, .0345, n=48), ('#f0642c', '#a52c1c', (.098, .222), .036), .018, .009, .030, linha=(.0014, TINTA), asp=.4)
    T.forma(bola(.698, .214, .043, n=48), ('#ffffff', '#aebccb', (.690, .224), .05), .014, .010, .036, linha=(LF, TINTA), asp=.35)
    [T.mancha(bola(.698 + a, .214 + b, r, r * .8), '#98a8ba', .5) for a, b, r in ((-.014, .012, .010), (.012, .002, .012), (-.006, -.018, .009), (.020, .020, .005))]
    # the wings
    cw = dict(rem=[TURQ, '#27508f'], ponta='#152250', ponta1=OCRE, ponta1_de=.80, cob=[VERM], cob2=[OCRE2, TURQ], braco='#24497f', fio='#e6c27a', raque='#f3dca0')
    for s in (-1, 1): L = T.em(.40, .455, 1., 0, s < 0); L.z0 = .008; asa(L, (.100, .012), (.205, .105), (.228, .330), (-1.18, .95), (.205, .185, .165), (10, 13), cw, .010, .95, (.0030, TINTA), True, (.08, .20))
    u = .047; L = T.em(.40, .098, u); pele = 'ouro'
    # kneeling: one foot under her, one knee before her, the red net of beads over both
    f(L, ct([(-3.15, .28), (-2.9, .75), (-2.2, .9), (-1.7, .5), (-1.9, .02, 1), (-3.0, .02, 1)], 7), pele, .024, .006, .02); [l(L, [(-2.95 + i * .2, .32), (-3.0 + i * .2, .06)], .0016, '#8a5a1c', .5) for i in range(3)]
    pe(L, 2.55, .72, 0, pele, .024, .86, None)
    v = ct([(-1.28, 4.6, 1), (-1.75, 3.7), (-2.45, 2.5), (-2.70, 1.35), (-2.30, .42), (-1.6, .0, 1), (1.55, .0, 1), (1.95, .62), (2.02, 1.05, 1), (3.18, 1.02, 1), (3.35, 2.3), (3.45, 3.35), (3.05, 4.05), (2.2, 4.25), (1.28, 4.6, 1)], 8)
    f(L, v, ('#c9452e', '#8a2418', (.6, 3.4), (-1.0, .2)), .028, .010, .045)
    with L.dentro(v):
        for j in range(18):
            for i in range(-8, 10): X, Y = (i + .5 * (j % 2)) * .62, -.2 + j * .30; [l(L, [(X, Y), (X + s * .31, Y + .30)], .0030, (TURQ, '#27457f')[(i + (s > 0)) % 2], .4) for s in (-1, 1)]; L.mancha(bola(X, Y, .085), FOLHA_OURO)
        l(L, ab([(3.1, 2.9), (2.0, 2.75), (.6, 2.35), (-.4, 1.5), (-.9, .9)], 7), [.001, .0045, .0045, .001], '#5a140e', .8); l(L, [(-2.6, .22), (1.9, .22)], .0085, OCRE2, .4); l(L, [(1.95, 1.28), (3.3, 1.25)], .0085, OCRE2, .4)
    L.risco(v, LN / u, TINTA)
    B = tronco(L, 0, 4.6, 0, 'rede', cor='#c2402b', larg=.90, cint=1.22, cinta=OURO, z=.032, cores=(TURQ, '#27457f')); f(L, ct([(-.62, 8.8, 1), (-.52, 10.0), (.56, 10.0), (.62, 8.8, 1)], 5), pele, .040, .006, .02)
    colar(L, 0, 9.05, [(1.12, [VERM]), (1.52, [TURQ, AZUL]), (1.92, ['ouro', VERM]), (2.32, [AZUL, TURQ, GESSO])], z=.041)
    # the sash, its two ends falling
    for x, y1, c in ((.95, .9, '#27457f'), (.45, 1.5, TURQ)): faixa(L, [(.25, 4.35), (x * .8, 3.2), (x, y1)], [.45, .52, .62], c, .040, OCRE2)
    # the arms along the wings, open to both sides
    for s in (-1, 1): M = T.em(.40, .098, u, 0, s < 0); braco(M, (2.18, 8.02), (4.05, 8.55), (5.25, 10.75), pele, 'aberta', .046, -1, g=-.10, pulso=OURO, alto=AZUL, esc=.86)
    H = cabeca(L, .05, 9.55, 3.55, pele, 'longa', z=.050, fita_=VERM, cor_cab='#1f2f5e', labio='#a83a24', iris='#3a2217')
    q = H.p([(-.22, .90)])[0]; F = T.em(float(q[0]), float(q[1]), .140, -.06); pluma(F, .066)
    return acaba(T, .5, sujo=.04)


# ------------------------------ Hathor ------------------------------
def sistro(S, z):
    """The rattle, a unit high from its grip: the handle, the hoop of gold, the rods with their little discs."""
    f(S, mo.fita([(0, -.34), (0, .22)], .085), '#27457f', z, .006, .010); [ou(S, mo.fita([(-.05, y), (.05, y)], .035, (0, 0)), z + .004, .003, .006) for y in (-.32, .02, .19)]
    a = ct([(-.15, .24), (0, .20), (.15, .24), (.12, .32), (-.12, .32)], 6); ou(S, a, z + .003, .006, .012); h = ab([(-.115, .28), (-.175, .50), (-.165, .78), (0, .95), (.165, .78), (.175, .50), (.115, .28)], 9)
    ou(S, mo.fita(h, .050, (0, 0)), z + .002, .006, .009, LN * .9)
    for y, g in ((.44, .07), (.59, -.06), (.74, .05)):
        ou(S, mo.fita([(-.27, y - g * .27 / .3), (.27, y + g * .27 / .3)], .022, (0, 0)), z + .001, .003, .005); [ou(S, bola(s * .275, y + s * g * .9, .026), z + .003, .003, .005) for s in (-1, 1)]
        [f(S, bola(x, y + x * g * 3.2 - .008, .040, .052), VERM2 if i % 2 else OCRE, z + .004, .004, .006, LF) for i, x in enumerate((-.085, .0, .085))]


def musica_(T, x, y, u, toca, cor, vira=False, seed=1):
    """One of her players, small beside her: a harp on the shoulder, or the round drum."""
    L = T.em(x, y, u, 0, vira); P = MULHER; pe(L, .3, .55, 0, P, .040, .8, None); pe(L, -.6, .55, 0, P, .040, .8, None)
    v = ct([(-1.35, 9.7, 1), (-1.5, 6.5), (-1.55, 3.0), (-1.75, 1.0, 1), (1.75, .9, 1), (1.45, 3.4), (1.55, 6.6), (1.30, 9.7, 1)], 6)
    linho(L, v, [(-1.0, 9.6), (-1.5, 1)], [(1.0, 9.6), (1.5, 1)], 8, z=.043, cor=cor, prega=mix(cor, TINTA, .4), w=.0012, red=.008); B = tronco(L, 0, 9.6, 0, 'tunica', cor=cor, larg=.84, cint=1.25, z=.044, cinta=VERM, prega=mix(cor, TINTA, .4))
    colar(L, 0, 14.0, [(1.3, [TURQ]), (1.8, [OCRE, VERM]), (2.2, [AZUL])], z=.047, gotas=None, fio=OCRE, conta=.0055)
    if toca == 'harpa':
        c = ab([(5.6, 1.2), (6.1, 5.0), (5.3, 10.5), (2.6, 15.6)], 9); caixa_ = ct([(4.3, .3, 1), (6.6, .4, 1), (6.9, 2.6), (6.2, 5.2), (5.1, 5.0), (4.4, 2.5)], 6)
        [T.linha(L.p([c[int(27 * t)], (5.0 - .1 * i, 1.0 + i * .55)]), .0014, '#fff2c8', .2) for i, t in enumerate(np.linspace(.98, .35, 8))]; f(L, mo.fita(c, np.linspace(.85, .5, len(c))), '#8a4a2a', .049, .005, .010, LF)
        f(L, caixa_, ('#c9853e', '#8a4a2a', (5, 3), 3), .050, .008, .020, LF); ou(L, bola(2.55, 15.7, .42), .052, .004, .006)
        braco(L, (2.0, 13.1), (3.4, 10.9), (5.0, 8.2), P, 'aberta', .053, 1, pulso=OURO, esc=.85); braco(L, (-2.0, 13.1), (.0, 10.4), (4.2, 10.0), P, 'aberta', .054, 1, pulso=OURO, esc=.85)
    else:
        braco(L, (2.0, 13.1), (4.2, 12.0), (5.2, 13.6), P, 'aberta', .048, -1, pulso=OURO, esc=.85); f(L, bola(5.5, 14.6, 1.95, 2.0, n=40), '#8a3a22', .050, .006, .010)
        f(L, bola(5.5, 14.6, 1.6, 1.65, n=40), ('#fff4da', '#e0c48c', (5.1, 15.2), 2.), .053, .003, .02, LF); ou(L, bola(5.5, 14.6, .42), .055, .002, .004); braco(L, (-2.0, 13.1), (.2, 11.5), (3.6, 13.6), P, 'aberta', .057, 1, pulso=OURO, esc=.85)
    H = cabeca(L, .05, 14.5, 3.7, P, 'longa' if seed % 2 else 'curta', z=.056, fita_=VERM if seed % 2 else OCRE, pescoco=(0, 13.8, .62), cor_cab='#231c1c', labio='#a8402c'); q = H.p([(.10, 1.02)])[0]
    F = T.em(float(q[0]), float(q[1]), .028, -.5 if not vira else .5); F.z0 = .070; botao(F, 'rosa')


def hathor():
    """The golden one among the papyrus: the sun between her horns, the rattle shaken high; the harp and the drum answer, and the marsh keeps time."""
    T = folha_nova('#7f9f58', 47); O = T.em(0, 0); g = np.random.default_rng(12); faixa_cor(T, [(0, '#3f6a42'), (.45, '#8fb067'), (.8, '#d5d999'), (1, '#b9cc86')], 0, 0, 0, .9); sopro(T, '#fff6c8', .36, .66, .36, .85)
    for x, y1, r, t, p in ((.055, .66, .115, -.02, .35), (.205, .80, .110, .01, .25), (.560, .76, .110, .02, .25), (.725, .60, .120, .03, .40), (.335, .84, .09, 0, .15), (.10, .82, .09, -.01, .2), (.735, .80, .095, .02, .2)): papiro(T, x, .0,
        y1 - r * .4, r, t, p, .95, int(x * 1000), .002)
    for x, y1, r, t in ((.030, .50, .125, -.03), (.765, .42, .115, .03)): papiro(T, x, .0, y1, r, t, 1., 1., int(x * 1000), .005)
    q = T.em(.155, .615, .085, .3); q.z0 = .008; borboleta(q, '#c9583a', '#f0c674')
    u = .0635; L = T.em(.365, .030, u); P = 'ouro'
    # her dress, coral, and the trunk
    v = ct([(-1.30, .3, 1), (-1.7, -1.5, 1), (1.7, -1.5, 1), (1.30, .3, 1)], 4); f(L, v, '#c9583a', .014, .008, .03); B = tronco(L, 0, 0, 0, 'rede', cor='#cf5f3e', larg=.92, cint=1.28, z=.016, cores=(TURQ, OCRE2), cinta=OURO)
    # the arm that holds the stalk of papyrus across her breast
    papiro_ = ab([(-.2, .2), (-1.0, 2.6), (-2.5, 6.2), (-3.5, 9.2)], 9); T.linha(L.p(papiro_), .0125, '#1f4a30', .2); T.linha(L.p(papiro_), .0085, '#6f9a4a', .3); qx = L.p([(-3.5, 9.2)])[0]
    umbela(T, float(qx[0]), float(qx[1]), .092, .30, 1., .95, .020)
    f(L, ct([(-.60, 4.0, 1), (-.50, 5.6), (.52, 5.6), (.60, 4.0, 1)], 5), P, .030, .006, .02); colar(L, 0, 4.42, [(1.10, [VERM]), (1.44, [TURQ, AZUL]), (1.78, ['ouro', VERM]), (2.12, [AZUL, TURQ, GESSO]), (2.44, ['ouro'])], z=.031, conta=.0085)
    # the raised arm and the rattle
    S = T.em(.668, .420, .285, -.13); sistro(S, .036); braco(L, (2.20, 3.35), (4.20, 2.75), (4.62, 5.45), P, 'punho', .034, -1, g=-.06, pulso=OURO, alto=AZUL, esc=.90)
    for i in range(3):
        for s in (-1, 1): r = .105 + i * .020; T.linha([(.640 + r * cos(a), .610 + r * 1.05 * sin(a)) for a in (np.linspace(-.42, .42, 9) if s > 0 else np.linspace(pi - .42, pi + .42, 9))], [.0008, .0034, .0008], '#fff6cf', .2, alfa=.9 - i * .22)
    braco(L, (-2.20, 3.35), (-3.05, .9), (-1.35, 2.55), P, 'punho', .038, 1, g=.30, pulso=OURO, alto=AZUL, esc=.90)
    # the head, the horns, the disc
    H = cabeca(L, .05, 4.95, 3.75, P, 'longa', z=.040, fita_=OURO, cor_cab='#1d2a55', labio='#b03a24', iris='#5a3018', sorri=.8); hx, hy = [float(k) for k in H.p([(-.10, 1.04)])[0]]
    f(T.em(hx, hy, .06), ct([(-.62, -.10, 1), (.62, -.02, 1), (.52, .30, 1), (-.52, .26, 1)], 4), OCRE, .058, .005, .010)
    [f(O, bola(hx - .026 + i * .0105, hy + .0045 + i * .0004, .0040), (VERM, TURQ)[i % 2], .063, .002, .003, .0012) for i in range(6)]
    dy = hy + .108; sopro(T, '#ffb347', hx, dy, .16, .5); T.ouro(bola(hx, dy, .077, n=64), .050, .007, .016, linha=(LN, TINTA))
    T.forma(bola(hx, dy, .066, n=64), ('#f0642c', '#a52c1c', (hx - .01, dy + .015), .07), .056, .012, .055, linha=(LF, TINTA), asp=.38, tom=0)
    for s in (-1, 1): c = ab([(hx + s * .016, hy + .018), (hx + s * .070, hy + .040), (hx + s * .108, hy + .100), (hx + s * .104, hy + .165), (hx + s * .076, hy + .212)], 10); T.forma(mo.fita(c, np.linspace(.030, .005, len(c))),
        ('#fff6e2', '#4a3a34', (hx + s * .1, hy + .08), (hx + s * .078, hy + .215)), .062, .008, .014, linha=(LN, TINTA)); T.linha(c + [s * -.004, .003], np.linspace(.004, .001, len(c)), '#ffffff', alfa=.6)
    # the two who play, before her in the reeds
    musica_(T, .078, -.040, .0138, 'harpa', '#f4ead2', False, 1); musica_(T, .752, -.040, .0138, 'tambor', '#e9c66e', True, 2)
    for x, h, k in ((.215, .10, 'azul'), (.285, .065, 'rosa'), (.500, .095, 'rosa'), (.575, .070, 'azul'), (.435, .055, 'azul'), (.355, .085, 'azul')):
        T.linha(ab([(x + .01, -.02), (x - .004, h * .5), (x, h)]), .0062, '#24563a', .3); q = T.em(x, h, .068, (x - .4) * -.7); q.z0 = .060; lotus(q, k, 9, .95)
    return acaba(T, .5, sujo=.04)


# ------------------------------ Ptah ------------------------------
def ptah():
    """Wrapped to the neck, in his blue cap, he turns the wheel; under his fingers the clay is already a man, and round the man there is a world."""
    T = folha_nova('#33241c', 48); O = T.em(0, 0); g = np.random.default_rng(5); W = (.585, .465)
    faixa_cor(T, [(0, '#24130f'), (.4, '#6a3c22'), (.75, '#6e3f26'), (1, '#2c1712')], 0, 0, 0, .9); sopro(T, '#ffb85a', *W, .52, .62); sopro(T, '#ffe9b0', *W, .24, .55)
    for i, a in enumerate(np.arange(.06, 6.28, 2 * pi / 26)): r = .95 if i % 2 else .62; T.mancha([(W[0] + .20 * cos(a - .010), W[1] + .20 * sin(a - .010)), (W[0] + r * cos(a - .042), W[1] + r * sin(a - .042)),
        (W[0] + r * cos(a + .042), W[1] + r * sin(a + .042)), (W[0] + .20 * cos(a + .010), W[1] + .20 * sin(a + .010))], '#ffc56a', .13)
    # a shelf of things not yet called to life, tone on tone
    T.forma(caixa(-.1, .708, .9, .724), '#5a3220', .002, .002, .006, linha=(LF * .8, '#2a140c'))
    for i, x in enumerate((.440, .520, .600, .700)): q = T.em(x, .724, .098); q.z0 = .002; vaso(q, ('bojo', 'alto', 'taca', 'bojo')[i], '#8a5636')
    T.mancha(caixa(-1, .7255, 2, 1), '#4a2a1c', .60); sopro(T, '#ffb85a', *W, .46, .30)
    # the seat, checkered
    u = .0590; L = T.em(.225, -.112, u); s_ = ct([(-3.1, 0, 1), (1.9, 0, 1), (1.9, 4.2, 1), (-2.2, 4.2, 1), (-2.4, 5.6), (-3.1, 5.7, 1)], 5); f(L, s_, '#e2c078', .012, .006, .012)
    with L.dentro(s_): [f(L, ct([(x, y, 1), (x + .55, y, 1), (x + .55, y + .30), (x + .28, y + .52), (x, y + .30)], 4), (AZUL, TURQ, VERM, TURQ)[(i + j) % 4], .014, .003, .006, LF * .8) for j, y in enumerate(np.arange(.42, 3.7, .60)) for i,
        x in enumerate(np.arange(-2.75, 1.4, .64))]
    L.risco(s_, LN / u, TINTA)
    # the god in his white wrapping: one clear shape, from the neck to the toes
    f(L, ct([(3.1, 1.1), (3.0, .3), (2.9, .0, 1), (6.2, .0, 1), (6.1, .45), (4.9, .8), (4.3, 1.4)], 7), '#e6d6b4', .018, .007, .02)
    m = ct([(-.75, 10.55, 1), (-1.7, 10.2), (-2.55, 9.3), (-2.65, 7.9), (-2.25, 6.6), (-2.45, 5.3), (-2.1, 4.35), (.0, 4.05), (2.35, 3.85), (2.75, 3.1), (2.75, 1.6), (2.95, .75, 1), (4.55, .85, 1), (4.75, 2.5), (5.10, 4.3), (4.95, 5.55),
        (4.0, 6.15), (2.5, 6.25), (1.75, 6.75), (1.95, 8.0), (2.35, 9.2), (1.8, 10.2), (.85, 10.55, 1)], 8)
    linho(L, m, None, None, 0, z=.022, red=.012, omb=.055, cor=('#fbf5e6', '#cdbb95', (1.6, 7.0), (-2.0, 5.0)))
    with L.dentro(m):
        pregas(L, [(-2.4, 9.4), (-1.6, 7.0), (-1.2, 4.6)], [(2.0, 9.6), (1.6, 7.4), (1.5, 5.6)], 7, .0014, alfa=.6); pregas(L, [(-.9, 4.4), (2.0, 4.3), (3.1, 3.6), (3.1, .9)], [(1.8, 6.4), (4.0, 6.0), (4.9, 5.0), (4.55, .9)], 9, .0016)
        [l(L, ab([(2.7, y), (3.7, y - .14), (4.9, y + .05)], 5), .0075, c, .4) for y, c in ((1.20, TURQ), (1.45, OCRE2))]
    L.risco(m, LN / u, TINTA)
    # the wheel: its foot, its table, the kick-stone
    X = W[0]; f(O, mo.fita([(X, -.03), (X, .250)], [.034, .028]), '#7a4a2a', .012, .006, .010)
    f(O, ct([(X - .105, .058), (X, .040), (X + .105, .058), (X + .105, .078), (X, .094), (X - .105, .078)], 7), ('#b98a54', '#6a4628', (X - .05, .08), .16), .016, .008, .020)
    f(O, ct([(X - .118, .262), (X, .240), (X + .118, .262), (X + .118, .280), (X, .300), (X - .118, .280)], 7), ('#d9a868', '#8a5a34', (X - .05, .29), .18), .018, .008, .018)
    T.linha(ab([(X - .112, .270), (X, .250), (X + .112, .270)]), .0026, '#4a2c1a', .5)
    for a0 in (.2, 2.6): T.linha([(X + .150 * cos(a), .272 + .030 * sin(a)) for a in np.linspace(a0 + pi, a0 + pi + 1.2, 14)], np.array([.0008, .004, .0008]), '#ffe2a8', .2, alfa=.8)
    # the small world: a night with its stars over a morning, green banks, a river, hills, a palm, an ox, a boat
    R = .186; cen = (X, .352); dome = np.concatenate([[(cen[0] + R * cos(a), cen[1] + R * 1.10 * sin(a)) for a in np.linspace(0, pi, 50)]]); sopro(T, '#ffd98a', X, .44, .235, .55)
    T.ouro(np.concatenate([[(cen[0] + (R + .010) * cos(a), cen[1] + (R * 1.10 + .010) * sin(a)) for a in np.linspace(0, pi, 50)]]), .010, .004, .006, linha=(LF, TINTA))
    T.forma(dome, ('#f6b45a', '#16265c', (X, .36), .185), .013, .002, .010, linha=(LF, TINTA), tom=0)
    estrelas(T, [(X + (R - .018) * cos(a), cen[1] + (R * 1.1 - .018) * sin(a), .0085 if i % 2 else .0060) for i,
        a in enumerate(np.linspace(.22, pi - .22, 13))] + [(X + (R - .046) * cos(a), cen[1] + (R * 1.1 - .048) * sin(a), .0045) for a in np.linspace(.55, pi - .55, 8)], .016)
    ou(O, bola(X + .118, .402, .025), .016, .005, .012); f(O, bola(X + .118, .402, .0175), '#e8632f', .019, .005, .010, None)
    ilha = ct([(X - R, .352, 1), (X - .10, .362), (X, .354), (X + .10, .360), (X + R, .352, 1), (X + .150, .315), (X + .095, .288), (X, .280), (X - .095, .288), (X - .150, .315)], 8)
    with T.dentro(dome):
        for q_, c, z in (([(X - .2, .34, 1), (X - .14, .395), (X - .09, .365), (X - .04, .385), (X + .02, .355), (X + .08, .372), (X + .14, .358), (X + .2, .36), (X + .2, .30, 1), (X - .2, .30, 1)], '#c98a4a', .018),): f(O, ct(q_, 7), c, z, .005,
            .010, LF)
    f(O, ilha, ('#9cc062', '#3f7d4e', (X, .36), (X, .285)), .024, .010, .025)
    with T.dentro(ilha):
        rio = ab([(X - .10, .372), (X - .055, .340), (X + .025, .325), (X + .055, .300), (X + .04, .27)], 9); T.linha(rio, np.linspace(.012, .040, len(rio)), '#2c7fa3', .4); [T.linha(rio + [d, 0], .0016, '#c9e6e0', alfa=.8) for d in (-.006, .005)]
        for i in range(26): x, y = g.uniform(X - .16, X + .16), g.uniform(.290, .345); T.linha([(x, y), (x + .002, y + .010)], .0018, '#24563a', .2, alfa=.7)
    for x, h in ((X - .128, .062), (X - .098, .046), (X + .160, .056)): T.linha(ab([(x, .345), (x + .004, .345 + h * .6), (x, .345 + h)]), .0052, '#6a4226',
        .4); [T.linha(ab([(x, .345 + h), (x + .014 * cos(a), .349 + h + .012 * sin(a)), (x + .026 * cos(a), .340 + h + .008 * sin(a))]), [.0045, .004, .0012], '#3f7d4e', .3) for a in np.linspace(-.2, pi + .2, 7)]
    bo = T.em(X + .108, .336, .036)
    f(bo, ct([(-.62, .0, 1), (-.60, .50), (-.25, .62), (.35, .60), (.55, .78), (.86, .66), (.98, .44), (.74, .36), (.55, .32), (.50, .0, 1), (.32, .0, 1), (.28, .26), (-.32, .24), (-.40, .0, 1)], 6), '#f3e6cc', .034, .005, .008, LF)
    [bo.mancha(bola(x, .46, .10, .07), '#8a4a2a') for x in (-.3, .1)]; l(bo, ab([(.62, .76), (.62, 1.0), (.82, 1.06)], 5), .0026, TINTA)
    # the man of clay at the middle of it, still damp
    c1, c2 = '#d98a5a', '#9a4e2c'; N = T.em(X + .026, .338, .190); k = (c1, c2, (-.1, .8), (.2, .1))
    for P_, z in (([(-.085, .46, .062, .060), (-.10, .25, .050, .046), (-.095, .04, .036, .036)], .030), ([(.060, .46, .060, .064), (.085, .25, .046, .050), (.090, .04, .036, .036)], .031),
        ([(-.165, .770, .036, .038), (-.245, .62, .034, .034), (-.120, .480, .026, .026)], .030), ([(.165, .770, .038, .036), (.270, .690, .032, .032), (.330, .800, .022, .022)], .030)): f(N, membro(P_), k, z, .006, .014, LF)
    f(N, ct([(-.13, .42), (-.12, .58), (-.19, .72), (-.18, .81), (-.06, .845), (.06, .845), (.18, .81), (.19, .72), (.12, .58), (.13, .42), (0, .385)], 7), k, .034, .008, .022, LF)
    f(N, mo.fita([(0, .83), (0, .90)], .085), c2, .035, .005, .01, None); f(N, ct([(-.085, .95), (-.075, 1.05), (0, 1.09), (.075, 1.05), (.090, .97), (.115, .945), (.085, .925), (.075, .885), (.0, .865), (-.06, .89)], 7), k, .038, .008, .018, LF)
    [N.mancha(bola(.045, .975, .013), '#5a2414')]; l(N, [(.055, .915), (.085, .915)], .0016, '#5a2414', .5); f(N, ct([(-.14, .47, 1), (.14, .47, 1), (.17, .28, 1), (-.17, .28, 1)], 3), mix(c1, '#fff0d0', .4), .040, .004, .010, LF)
    # his arms, green as what grows, out of the wrapping
    V = '#5f9a68'; braco(L, (1.55, 8.75), (2.95, 7.45), (4.55, 9.15), mix(V, TINTA, .18), 'aberta', .042, 1, g=-.10, pulso=OURO, esc=.86); braco(L, (1.05, 8.6), (2.35, 6.60), (4.45, 7.45), V, 'aberta', .046, 1, g=.10, pulso=OURO, esc=.92)
    f(L, ct([(.55, 9.2, 1), (1.7, 9.0), (2.35, 8.2), (2.2, 7.35), (1.25, 7.2), (.5, 7.9)], 7), ('#fbf5e6', '#d9caa4', (1, 9), 2.), .052, .006, .02)
    colar(L, -.05, 10.75, [(1.22, [VERM]), (1.62, [TURQ, AZUL]), (2.02, ['ouro', VERM]), (2.44, [AZUL, TURQ, GESSO])], z=.054, a=(pi * 1.0, pi * 2.0))
    nuca(L, L.em(-.02, 11.15, 4.05), -.05, 10.4, .85, V, .053); H = cabeca(L, -.02, 11.15, 4.05, V, 'calva', z=.056, brinco=None, iris='#5a3018', labio='#3f6a48', sorri=.4)
    c = ct([(.345, .840), (.20, .790), (.075, .740), (-.02, .665), (-.075, .625), (-.175, .600), (-.20, .46), (-.27, .36), (-.40, .42), (-.475, .66), (-.38, .92), (-.08, 1.06), (.20, 1.0), (.33, .90)], 8)
    f(H, c, ('#3f6fc0', '#1b2f78', (.0, .95), .75), .064, .012, .040, asp=.35); l(H, ab([(.345, .855), (.19, .805), (.06, .755), (-.04, .68), (-.10, .64), (-.19, .618)], 7), .0052, FOLHA_OURO, .3)
    b = ct([(.30, .03, 1), (.40, .03, 1), (.45, -.42, 1), (.30, -.42, 1)], 4); H.ouro(b, .058, .005, .008, linha=(LF / H.k, TINTA)); [l(H, [(.30, y), (.45, y - .01)], .0016, '#6b3c16', .6) for y in np.arange(-.38, .0, .055)]
    return acaba(T, .5, sujo=.05)


# ------------------------------ Imhotep ------------------------------
def imhotep():
    """The first to think in stone: the roll in one hand, the set-square lifted against the pyramid that still climbs, step on step, in the morning."""
    T = folha_nova('#e9c08a', 49); O = T.em(0, 0); g = np.random.default_rng(7)
    faixa_cor(T, [(0, '#e2a35a'), (.38, '#f3cf94'), (.60, '#f6dcb0'), (.85, '#a9cbd0'), (1, '#6fa6bd')], 0, 0, 0, .9); sopro(T, '#fff8dc', .60, .56, .42, .8)
    for x, y, r in ((.20, .80, .10), (.70, .66, .09)): [T.linha(ab([(x - r + i * .02, y + i * .012), (x, y + .006 + i * .012), (x + r - i * .03, y + i * .012)]), [.0008, .0065, .0008], '#fff6e0', alfa=.6) for i in range(3)]
    for i, (x, y) in enumerate(((.705, .775), (.735, .760), (.755, .782))): T.linha(ab([(x - .014, y + .004), (x - .005, y + .008), (x, y), (x + .006, y + .008), (x + .015, y + .003)], 5), [.001, .0030, .0036, .0030, .001], '#4a3a34')
    # the pyramid: six steps, white stone lit from the left; the top still open, ramps of earth against it
    cx, y0 = .600, .330; w, y = .300, y0; hs = (.082, .073, .066, .058, .051, .045)
    for i, h in enumerate(hs):
        w1 = w * .955; q = [(cx - w, y), (cx + w, y), (cx + w1, y + h), (cx - w1, y + h)]; T.forma(q, ('#fbeccb', '#d39a5c', (cx - w * .7, y + h), (cx + w, y)), .003 + i * .0005, .004, .014, linha=(LN, '#5a3418'))
        with T.dentro(q):
            n = 4 if i < 3 else 3
            for j in range(1, n + 1): T.linha([(cx - w, y + h * j / n), (cx + w, y + h * j / n)], .0014, '#a06a38', .5, alfa=.8)
            for j in range(n): [T.linha([(x, y + h * j / n), (x, y + h * (j + 1) / n)], .0012, '#a06a38', .5, alfa=.7) for x in np.arange(cx - w + (.012 if j % 2 else .030) + i * .007, cx + w, .037)]
            T.mancha([(cx + w * .42, y), (cx + w * 1.1, y), (cx + w * 1.1, y + h), (cx + w * .42, y + h)], '#8a5230', .22)
        T.linha([(cx - w1, y + h), (cx + w1, y + h)], .0040, '#fff8e4', .2); y += h; w -= .0465
    topo = y                                                          # (the last course, only half laid; a block in its sling, two masons)
    for i, x in enumerate((-.022, .006)): T.forma(caixa(cx + x, topo, cx + x + .026, topo + .016), '#fbeccb', .007, .003, .005, linha=(LF, '#5a3418'))
    rp = ct([(.93, .32, 1), (.752, .545, 1), (.722, .550, 1), (.63, .32, 1)], 3); T.forma(rp, ('#d9a05c', '#a8703a', (.68, .55), (.80, .36)), .008, .004, .012, linha=(LN, '#5a3418'))
    with T.dentro(rp): [T.linha([(.60, .345 + i * .024), (.95, .345 + i * .024)], .0020, '#7a4a24', .4, alfa=.7) for i in range(11)]
    for i, (x, y) in enumerate(((.708, .375), (.722, .424), (.732, .470), (.739, .512))): homenzinho(T, x, y, .0036 * (1 - i * .10), 'sobe', .012)
    # the plain, and the men who pull the stone across it
    T.forma(ct([(-.1, .352), (.2, .346), (.5, .352), (.9, .344), (.9, -.1, 1), (-.1, -.1, 1)], 6), ('#ecb972', '#b9743a', (.5, .35), (.5, .0)), .010, .003, .010, linha=(LF, '#7a4a24'))
    [T.linha(ab([(x, y), (x + .04, y + .004), (x + .09, y)]), [.0006, .0022, .0006], '#a5652e', .3, alfa=.6) for x, y in zip(g.uniform(.25, .75, 26), g.uniform(.02, .33, 26))]
    y = .110; T.linha([(.60, y - .004), (.86, y - .004)], .0050, '#8a5228', .4); f(O, ct([(.603, y, 1), (.622, y + .010), (.722, y + .010), (.722, y, 1)], 4), '#7a4a2a', .016, .003, .006, LF)
    f(O, caixa(.626, y + .010, .712, y + .080), ('#fdf2d8', '#d9ab74', (.63, .20), (.72, .12)), .018, .008, .014); [T.linha([(.626, y + k), (.712, y + k)], .0022, '#8a5a34', .5) for k in (.034, .057)]
    for q in MARCAS[5]: T.em(.669, y + .046, .026).linha(np.array(q, float), .09, VERM, .4)
    T.linha(ab([(.718, y + .018), (.77, y + .030), (.86, y + .036)]), .0040, '#5a3418', .5); [homenzinho(T, x, y - .002, .0066, 'puxa', .020 + i * .001, i) for i, x in enumerate((.752, .800))]; homenzinho(T, .672, y + .079, .0062, 'manda', .024, 1)
    # he, near and tall, in the linen and the leopard skin of those who serve the god
    u = .0590; L = T.em(.215, .100, u); P = '#a35f38'
    v = ct([(-1.45, 1.2, 1), (-1.85, -1.9, 1), (1.95, -1.9, 1), (1.45, 1.2, 1)], 4); linho(L, v, [(-1.2, 1), (-1.7, -1.9)], [(1.2, 1), (1.8, -1.9)], 14, z=.032, red=.010, omb=.05); B = tronco(L, 0, 1.1, 0, 'tunica', cinta=AZUL, z=.034, larg=.98)
    # the leopard skin of those who serve the god, over one shoulder and down to the hem
    pl = ct([(-2.55, 4.95), (-1.4, 5.35), (.2, 4.9), (1.3, 3.6), (1.7, 1.9), (1.75, -.1), (1.35, -1.9, 1), (.55, -1.2), (-.2, -1.9, 1), (-.4, .6), (-.9, 2.4), (-2.3, 3.4)], 8); f(L, pl, ('#ecb657', '#c27a2c', (-.5, 4.5), (1.2, -1)), .040, .006, .02)
    with L.dentro(pl):
        for i in range(74): x, y_ = -2.5 + 4.6 * ((i * .7549) % 1), -1.8 + 7.0 * ((i * .5698) % 1); [L.mancha(bola(x + .13 * cos(a), y_ + .13 * sin(a), .062, .050, a), '#4a2412') for a in np.arange(0, 6, 1.6) + i]; L.mancha(bola(x, y_, .06),
            '#a8601e', .8)
    L.risco(pl, LN / u, TINTA)
    # the far arm, out before him: the roll hangs open from its hand, and the pyramid is on it whole
    braco(L, (2.30, 4.35), (3.35, 2.35), (5.25, 2.75), mix(P, TINTA, .10), 'punho', .044, 1, g=.2, pulso=OURO); manga(L, (2.30, 4.35), (3.35, 2.35), .60, z=.046)
    R_ = T.em(.548, .262, 1., .04); f(R_, ct([(-.046, -.128, 1), (.050, -.128, 1), (.053, -.02), (.048, .076, 1), (-.046, .076, 1), (-.048, -.03)], 4), ('#fbf0ce', '#d9bf84', (0, .05), (.06, -.12)), .043, .003, .008, LF)
    for i in range(6): a, b_ = .038 - i * .0062, -.108 + i * .0165; [R_.linha(P_, .0026, '#a3341c', .3) for P_ in ([(-a, b_), (a, b_)], [(-a, b_), (-a, b_ + .0165)], [(a, b_), (a, b_ + .0165)])]
    R_.linha([(-.0070, -.009), (.0070, -.009)], .0026, '#a3341c', .3); [marcas(R_, x, .056, 2, .022, 3 + i, TINTA, .018) for i, x in enumerate((-.030, 0, .030))]
    for y_ in (.080, -.134): f(R_, mo.fita([(-.054, y_), (.058, y_)], .026), ('#e2c88c', '#a88548', (0, y_ + .01), (0, y_ - .01)), .047, .008, .012, LF); [f(R_, bola(x, y_, .010), '#7a4a2a', .051, .004, .006, LF) for x in (-.058, .062)]
    mao(L, 5.25, 2.75, .35, 'punho', mix(P, TINTA, .10), .053, k=1.)
    colar(L, 0, 5.62, [(1.30, [VERM]), (1.68, [TURQ, AZUL]), (2.06, [OCRE, VERM]), (2.44, [AZUL, TURQ])], z=.050, fio=OCRE)
    nuca(L, L.em(.02, 6.15, 3.85), 0, 5.2, .95, P, .049); H = cabeca(L, .02, 6.15, 3.85, P, 'calva', z=.052, idade=.55, brinco=None, iris='#4a2a18', nariz=1.12, queixo=1.02, sorri=.35, labio='#8c4030')
    manga_ = (-2.30, 4.35), (.3, 2.0)
    # the near arm lifts the square against the sky
    braco(L, (-2.30, 4.35), (.3, 2.0), (3.70, 5.9), P, 'punho', .058, 1, g=-.1, pulso=OURO); manga(L, *manga_, .42, z=.060); q = [float(k) for k in L.p([(4.05, 6.55)])[0]]; E = T.em(*q, 1., -.02)
    T.forma(E.p([(-.014, -.055), (.014, -.055), (.014, .176), (.150, .176), (.150, .204), (-.014, .204)]), ('#b57343', '#6a3a1c', (.45, .72), (.55, .50)), .056, .006, .008, linha=(LN, TINTA)); E.linha([(.004, .105), (.080, .184)], .013, TINTA)
    E.linha([(.004, .105), (.080, .184)], .008, '#8a5230', .3); [ou(E, bola(*p, .0060), .063, .003, .004) for p in ((0, .190), (.136, .190), (0, -.035))]; [E.linha([(.004, -.02 + i * .015), (.013, -.02 + i * .015)], .0018, OCRE2) for i in range(12)]
    E.linha([(.136, .180), (.136, .062)], .0016, '#4a2a18', .3); ou(E, ct([(.128, .062), (.144, .062), (.145, .048), (.136, .030, 1), (.127, .048)], 5), .058, .005, .006)          # (the plumb line)
    mao(L, 3.70, 5.9, .75, 'punho', P, .066)
    return acaba(T, .6, sujo=.05)


def homenzinho(T, x, y, u, faz, z, i=0):
    """A man an inch high, in his kilt: he climbs with a basket, he hauls on the rope, or he stands on the stone and beats time."""
    L = T.em(x, y, u); P = ('#8f4d2c', '#a8623a', '#7a3f24', '#9c5630')[i % 4]; ln = .0014; g = dict(sobe=0, puxa=-.42, manda=0)[faz]
    for a, b, c in (((-.4, 8.6), (-1.4, 4.6), (-3.2, .4)), ((.4, 8.6), (2.4, 5.0), (1.8, .4))) if faz != 'manda' else (((-.5, 8.6), (-.9, 4.6), (-1.4, .4)), ((.5, 8.6), (1.0, 4.6), (1.4, .4))): f(L,
        membro([(*a, 1.2, 1.2), (*b, .85, .85), (*c, .55, .55)], 5), P, z, .003, .005, ln); f(L, bola(c[0] + .9, .35, 1.5, .5), P, z, .002, .004, ln)
    M = L.em(0, 9., 1., g); f(M, ct([(-1.6, -.2, 1), (-2.4, 4.4), (-1.0, 5.2), (1.0, 5.2), (2.4, 4.4), (1.6, -.2, 1)], 4), P, z + .001, .004, .006, ln)
    f(L, ct([(-1.8, 9.6, 1), (1.8, 9.6, 1), (2.9, 5.0, 1), (-2.4, 5.0, 1)], 3), '#f6ecd6', z + .002, .003, .005, ln)
    f(M, bola(.4, 7.3, 1.75, 1.9), P, z + .003, .004, .006, ln); f(M, ct([(-1.6, 6.6), (-1.6, 8.6), (.2, 9.5), (1.9, 8.6), (.6, 8.1), (-.4, 6.6)], 5), '#1d1716', z + .004, .003, .005, ln)
    br = dict(sobe=[(1.6, 4.4), (3.0, 7.0), (1.0, 9.6)], puxa=[(1.4, 4.2), (3.8, 2.8), (6.2, 3.6)], manda=[(1.8, 4.4), (4.4, 5.8), (6.4, 8.6)])[faz]
    f(M, membro([(*br[0], .8, .8), (*br[1], .65, .65), (*br[2], .5, .5)], 5), P, z + .005, .003, .005, ln)
    if faz == 'sobe': f(M, ct([(-2.2, 9.6, 1), (2.6, 9.6, 1), (1.8, 12.2, 1), (-1.4, 12.2, 1)], 3), '#c98a4a', z + .005, .003, .005, ln)
    if faz == 'manda': f(M, membro([(-1.8, 4.4, .8, .8), (-4.2, 5.6, .65, .65), (-5.6, 8.4, .5, .5)], 5), P, z + .005, .003, .005, ln); f(M, mo.fita([(6.0, 7.0), (7.4, 12.4)], .6), '#6a3a1c', z + .005, .003, .004, ln)


FAZ = dict(maat=maat, hathor=hathor, ptah=ptah, bes=bes, imhotep=imhotep, taweret=taweret, mumia=mumia, barca=barca, olho=olho)
if __name__ == '__main__': banca('egipcio', FAZ)
