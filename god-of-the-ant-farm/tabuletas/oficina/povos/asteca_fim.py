# asteca_fim: the finisher's hand of the Aztec tablets — the pictures thought anew (the New Fire, Xolotl, the warrior of the obsidian blades, Huitzilopochtli),
# and what the others borrow for them: a great fire, a line of light, five collars that are not each other's.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from asteca_liso import *
from asteca_a import *
import asteca_rostos as ro
import importlib.util
_e = importlib.util.spec_from_file_location('tab_asteca_b_kit', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'asteca_b.py')); ab_ = importlib.util.module_from_spec(_e); _e.loader.exec_module(ab_)

LF = .0044                                                            # (the line of these pictures)
l_ = (LF, TINTA)
lingua, estrela, brasa = ab_.lingua, ab_.estrela, ab_.brasa
V = lambda p: np.asarray(p, float)


# ------------------------------ what they borrow ------------------------------
def fogo(T, x, y, k, z=.040, ln=LF, larg=1.):
    """A great fire whose root is at (x, y) and whose highest tongue is k high: deep red behind, then orange, then maize, the heart almost white."""
    for d, a, K, W, c, m, s, dz in (
            (-.165, 1.78, .50, .15, '#a8261a', '#e2622a', 1, 0), (.165, 1.36, .54, .15, '#a8261a', '#e2622a', -1, 0), (-.10, 1.98, .74, .19, '#c8341f', '#f08a2e', 1, .002),
            (.10, 1.20, .70, .19, '#c8341f', '#f08a2e', -1, .002), (.01, 1.86, 1.02, .24, '#d8431f', '#f7a32e', 1, .004), (-.115, 1.62, .40, .14, '#e8702a', '#ffd46a', 1, .008),
            (.115, 1.50, .43, .14, '#e8702a', '#ffd46a', -1, .008), (.035, 1.28, .74, .20, '#f39a30', '#ffe08a', -1, .011), (-.055, 1.84, .53, .16, '#f7b840', '#fff0b0', 1, .015),
            (.065, 1.34, .36, .13, '#ffd05a', '#fff6cc', -1, .019), (-.02, 1.72, .33, .13, '#ffe28e', '#ffffff', 1, .022)):
        lingua(T, (x + d * k * larg, y), a, K * k, W * k * larg, c, z + dz, s, ln, m, .9)


def cravo(L, x, y, r, a0=0., cores=('#e2702a', '#f29a35', '#ffc85a'), z=.03, ln=LF):
    """The flower of the dead and of the feasts, from above: three rounds of cut petals."""
    c = L.em(x, y, r, a0)
    for j, (R, n_) in enumerate(((1, 11), (.70, 9), (.40, 6))):
        a = np.arange(n_ * 3) * 2 * pi / n_ / 3; q = np.where(np.arange(n_ * 3) % 3 == 2, .80, 1.) * R; c.forma(cv(np.stack([np.cos(a) * q, np.sin(a) * q], 1), 3), cores[j], z + .004 * j, .006, .008, linha=(ln * .7 / c.k, TINTA))


def colar_(L, P, jeito, larg=.030, z=.030, ln=LF, n=11, fora=1):
    """A collar along a line, in one of five ways: 'jade' (great beads, a gold one in the middle), 'conchas' (shells on a red cord), 'guizos' (gold bells),
    'flores' (open flowers), 'algodao' (a plain woven band with a fringe)."""
    P = ab(P, 12); A = ao_longo(P, n, .5); w = ln * .8
    if jeito == 'algodao':
        f = mo.fita(P, larg, (1, 1)); [L.linha([p + vet(sin(a), -cos(a)) * fora * larg * .4, p + vet(sin(a), -cos(a)) * fora * larg * .95], larg * .20, VERM2) for p, a in ao_longo(P, n * 2, .4)]
        L.forma(f, CREME, z, .006, .010, linha=(ln, TINTA)); L.forma(mo.fita(P, larg * .34, (1, 1)), VERM, z + .004, .002, .004, linha=(w * .7, TINTA)); return
    L.linha(P, larg * .22, VERM if jeito != 'flores' else PLUMA)
    for i, (p, a) in enumerate(A):
        meio = i == n // 2; G = L.em(p[0], p[1], 1, a - fora * pi / 2)
        if jeito == 'jade':
            r = larg * (.62 if meio else .46); (L.ouro(bola(*p, r, n=30), z + .003, .008, .012, (w, TINTA)) if meio else L.forma(bola(*p, r, n=26), (JADE, JADE2)[i % 2], z, .009, .013, linha=(w, TINTA)))
            L.mancha(bola(p[0] - r * .3, p[1] + r * .35, r * .2, n=10), '#eaf6df', .8); meio and L.forma(bola(*p, r * .45, n=20), TURQ, z + .012, .003, .006, linha=(w * .8, TINTA))
        elif jeito == 'conchas': concha(L.em(p[0], p[1], larg * .62, a - fora * pi / 2 + pi / 2), 1., z + .001 * (i % 2), w / larg / .62)
        elif jeito == 'guizos':
            G.linha([(0, 0), (larg * .3, 0)], larg * .2, OCRE2); G.ouro(bola(larg * .62, 0, larg * .40, larg * .36, n=24), z, .008, .012, (w, TINTA))
            G.linha([(larg * .62, 0), (larg * .98, 0)], w * 1.2, TINTA, .5); G.mancha(bola(larg * .62, 0, larg * .09, n=10), TINTA)
        else: cravo(L, p[0], p[1], larg * .52, i * .4, ((VERM2, '#e0533a', OCRE2), (OCRE, OCRE2, VERM2), (ROSA, '#f0a0b0', OCRE2))[i % 3], z + .002 * (i % 2), ln)


def quente(H, box, x, y, r, k=.55, cor='#ffb452'):
    """The light of a flame on what is drawn there (call it inside the shape)."""
    for i in range(10): H.mancha(bola(x, y, r * (1 - i * .09), n=40), cor, k * .16)


# ------------------------------ the New Fire ------------------------------
def fogonovo():
    """Every flame in the land is out. On the hill a priest holds the wood where the first one is born; down in the dark the runners already carry it."""
    T = nova('#0f2342', 71); T.pena = .30; g = np.random.default_rng(9); fx, fy = .575, .215
    T.mancha(caixa(-1, -1, 2, 2), ('#2a55a0', '#091538', (fx, .52), .66)); brasa(T, fx, .46, .36, '#f0803a', 6, .10)
    for i in range(70):
        x, y = g.uniform(.01, .79), g.uniform(.44, .89)
        if hypot(x - fx, y - .5) > .22: T.mancha(bola(x, y, g.uniform(.0015, .0042), n=8), '#f0e2c0')
    for x, y, r in ((.715, .770, .021), (.755, .735, .015), (.690, .725, .015), (.735, .690, .017), (.770, .660, .013), (.675, .680, .012), (.745, .640, .012), (.355, .845, .013), (.420, .800, .010)):
        estrela(T, x, y, r, .008)
    # the dark vale: far mountains, the lake, the road of torches
    x = np.linspace(-.05, .85, 160); chao = lambda f, c, z: T.forma(np.vstack([np.stack([x, f], 1), [(.85, -.1), (-.05, -.1)]]), c, z, .008, .02, linha=(LF * .8, TINTA), tom=0)
    chao(.455 + .035 * np.abs(np.sin(x * 9 + .9)) + .012 * np.sin(x * 23), '#1b3766', .002); chao(.405 + .012 * np.sin(x * 12 + 1), '#152c52', .003)
    T.forma(caixa(-.05, .300, .85, .385), '#1f4a7c', .001, .001, .01, linha=(LF * .7, TINTA), tom=0)
    for y in np.arange(.312, .384, .014): T.linha(np.stack([x, y + .0025 * np.sin(x * 60 + y * 200)], 1), .0024, '#4a80b0', alfa=.7)
    M = np.vstack([ab([(.50, .345), (.60, .335), (.68, .290), (.76, .215), (.86, .15)], 10), [(.86, -.1), (.30, -.1), (.30, .345)]]); T.forma(M, '#122546', .010, .014, .05, linha=l_)
    R_ = ab([(.710, .235), (.765, .275), (.715, .315), (.700, .345), (.745, .380), (.765, .410), (.725, .440)], 12); T.linha(R_, np.linspace(.024, .005, len(R_)), '#54516a', alfa=.8)
    for i, (p, a) in enumerate(ao_longo(R_, 8, .25)):
        r = .034 * (1 - i * .075); brasa(T, p[0], p[1] + r * .8, r * 1.5, '#ff9a3a', 3, .16)
        T.linha([(p[0], p[1] - r * .1), (p[0], p[1] + r * .7)], r * .22, '#3a2418'); lingua(T, (p[0], p[1] + r * .6), 1.75, r * 1.7, r * .62, '#f08a2e', .022, 1, LF * .55, '#ffe08a', .7)
    # the priest: the mantle, the hair, the face that the fire lights
    pele = '#8f4f30'; C = cv([(-.06, .36), (.02, .425), (.12, .455), (.26, .425), (.345, .345), (.375, .20), (.36, -.04), (-.06, -.04)], 8)
    pano(T, C, '#27407c', ([(.06, .43), (.03, .24), (.05, -.02)], [(.12, .43), (.125, .24), (.16, -.02)], [(.20, .42), (.235, .27), (.27, -.02)], [(.26, .40), (.315, .26), (.335, .02)]), .018, LF,
         .022, .08, .016)
    with T.dentro(C):
        T.mancha(cv([(.26, .44), (.36, .36), (.40, .1), (.33, .1), (.30, .30)], 7), '#e08a4a', .55)
        for x_, y_ in ((.015, .335), (.085, .235), (.020, .130), (.150, .150), (.240, .200), (.095, .045)): estrela(T, x_, y_, .015, .034, LF * .7)
    k = .355; H = T.em(.155, .425, k, -.04); n = LF / k
    f = cv([(.20, .99), (.02, 1.06), (-.24, 1.0), (-.46, .78), (-.52, .40), (-.50, .0), (-.46, -.24), (-.20, -.27), (-.08, -.10), (-.04, .20), (.04, .60)], 8)
    H.forma(f, '#23232f', .030, .022, .06, linha=l_)
    with H.dentro(f):
        for i in range(8): H.linha(ab([(.10 - i * .06, 1.02 - i * .03), (-.18 - i * .042, .72 - i * .05), (-.14 - i * .046, .05), (-.12 - i * .045, -.24)]), [n * .4, n * 1.3, n * .4], '#7e86a0', .4)
    T.forma(cv([(.060, .400), (.072, .50), (.10, .56), (.20, .52), (.262, .470), (.262, .425), (.285, .395), (.18, .36)], 8), pele, .034, .010, .03, linha=l_); T.mancha(cv([(.09, .40), (.10, .5), (.17, .47), (.25, .455), (.20, .39)], 6), '#3a1a14', .4)
    def luz_(h):
        quente(h, None, .62, .25, .52); h.mancha(mo.fita(ab([(.30, .87), (.375, .73), (.392, .57), (.47, .48), (.535, .40)], 8), [.02, .05, .035, .05, .03]), '#ffd07a', .55)
        for y0, y1, c in ((.335, .400, '#1b2a58'), (.415, .435, '#d9b25c')): h.mancha([(-.2, y0 + .06), (.36, y0), (.36, y1), (-.2, y1 + .06)], c, .9)
    ro.rosto_lado(H, 'itzli', pele, LF, .040, 'fala', idade=.9, pint=luz_, alta=.7)
    ro.orelha_(H, pele, LF, .062); brinco(H, 3, LF, .066, r=.115, x=-.075, y=.385)
    B_ = ab([(-.46, .70), (-.22, .86), (.08, .885), (.335, .800)], 9); H.forma(mo.fita(B_, [.13, .15, .15, .115]), VERM, .062, .016, .04, linha=l_)
    for p, a in ao_longo(B_, 5, .5): estrela(H, p[0], p[1], .046, .080, n * .8)
    for a, c, K in ((2.75, CREME, .50), (2.45, TURQ, .58), (2.15, CREME, .54)): pena(H, (-.30, .86), a, K, .13, c, .054, .15, (n * .9, TINTA), VERM2, esc(c, .5))
    # the wood in his hands, and in another's; the fire that is born
    S_ = cv([(.055, .375), (.115, .418), (.180, .405), (.222, .330), (.238, .215), (.170, .195), (.098, .215), (.066, .290)], 8)
    braco_(T, (.150, .330), (.205, .105), (.360, .128), .118, mix(pele, '#ffb452', .10), .056, 1); pulseira(T, (.300, .119), (.334, .124), .082, z=.074)
    pano(T, S_, '#2f4c90', ([(.12, .40), (.115, .31), (.125, .21)], [(.165, .39), (.185, .31), (.190, .21)]), .062, LF, .014, .04, .012)
    barra(T, [(.092, .222), (.165, .200), (.242, .224)], .026, ((0, 1, CREME), (.3, .7, VERM)), .080, LF)
    M_ = T.em(.356, .128, .150, .08); mao(M_, 'concha', mix(pele, '#ffb452', .22), LF, .064)
    b2 = '#6f3b26'; braco_(T, (.98, -.30), (.89, -.08), (.765, .118), .110, b2, .050, -1); pulseira(T, (.800, .062), (.782, .092), .078, z=.068, ouro=False, cor=TURQ, contas=CREME)
    mao(T.em(.762, .122, .145, -.10, True), 'concha', mix(b2, '#ffb452', .22), LF, .058)
    W_ = T.em(fx, .188, 1, .015); f = cv([(-.215, -.026), (-.225, .022), (-.10, .030), (.10, .028), (.200, .024), (.205, -.022), (.06, -.030), (-.10, -.031)], 6); W_.forma(f, '#7e4a2a', .078, .014, .022, linha=l_)
    with W_.dentro(f):
        for j in range(5): W_.linha(ab([(-.24, -.024 + j * .011), (-.05, -.020 + j * .010), (.22, -.022 + j * .011)]), LF * .5, '#4a2614', .5)
        W_.mancha(bola(0, .03, .10, .035, n=30), '#ffb452', .75)
    for q in (-.150, .145): W_.forma(bola(q, .004, .017, n=24), '#2a1610', .086, .003, .006, linha=(LF * .8, TINTA))
    brasa(T, fx, fy + .02, .13, '#ffe08a', 4, .30); fogo(T, fx, fy - .004, .600, .086, LF)
    for x_, y_, r in ((.430, .560, .005), (.455, .650, .004), (.690, .560, .005), (.660, .640, .0035), (.480, .745, .0035), (.640, .500, .004), (.415, .470, .0035)): T.mancha(bola(x_, y_, r, n=10), '#ffd46a')
    return acaba(T, .15)


# ------------------------------ the warrior ------------------------------
def grita(H, pele, ln=LF, z=.030, **k):
    """A head from the side that shouts: the dark of the mouth, the teeth, the tongue, then the face round them."""
    w = ln / H.k; B = cv([(.20, .26), (.46, .275), (.455, .15), (.44, .035), (.20, .05)], 6); H.forma(B, '#4a1212', z - .004, .001, .004, linha=(w, TINTA))
    H.forma(cv([(.24, .045), (.30, .125), (.40, .125), (.425, .040)], 6), '#c8564a', z - .002, .008, .02, linha=(w * .7, TINTA))
    for i, x in enumerate((.300, .345, .390, .432)): H.forma(cv([(x - .023, .300), (x + .023, .300), (x + .020, .222), (x, .208), (x - .020, .222)], 5), '#f6eed8', z + .001, .006, .01, linha=(w * .6, TINTA))
    for i, x in enumerate((.335, .378, .418)): H.forma(cv([(x - .021, .040), (x + .021, .040), (x + .018, .090), (x - .018, .092)], 5), '#ece0c4', z + .001, .006, .01, linha=(w * .6, TINTA))
    F_ = ro.rosto_lado(H, 'grito', pele, ln, z + .002, None, **k); L1 = mix(pele, '#8e2a22', .62); y = z + .024
    H.forma(mo.fita(ab([(.245, .200), (.300, .243), (.395, .268), (.482, .276)], 8), [.020, .040, .048, .030]), L1, y, .008, .015, linha=(w * .7, TINTA))
    H.forma(mo.fita(ab([(.245, .120), (.300, .068), (.385, .040), (.446, .022)], 8), [.020, .044, .052, .030]), cla(L1, .12), y, .008, .015, linha=(w * .7, TINTA))
    H.linha(ab([(.365, .405), (.270, .360), (.205, .260), (.195, .130), (.225, .040)]), [w * .3, w * 1.4, w * 1.6, w * 1.3, w * .3], esc(pele, .68), .5); return F_


def acolchoa(L, f, cor=CREME, passo=.047, k=.8):
    """The quilting of the cotton coat, cut by its outline."""
    with L.dentro(f):
        for i in range(-20, 44):
            for s in (-1, 1): L.linha([(i * passo - .2, -.05), (i * passo - .2 + s * .62, .95)], LF * .8, esc(cor, .52), .9)
        for i in range(-2, 30):
            for j in range(26): (i + j) % 2 and L.mancha(bola(i * passo / 2, .012 + j * passo * .762 / 1.0 * .5 * 1.27, .0030, n=8), '#fffaf0', .8)


def macuahuitl():
    """The blow already given to the air: the blade of black glass across all the card, the wind behind it, the shout before."""
    T = nova('#d9713a', 41); T.pena = .30; T.mancha(caixa(-1, -1, 2, 2), ('#f4ab58', '#bf4a26', (.42, .56), .62)); pele = PELES['cobre']; alg = '#f1e8d0'
    raios(T, .30, .34, .10, 1.4, 15, '#f7bd6e', .40, .05, .5)
    # the wind of the blade: it is born at the edge of the glass and dies high behind him
    o = vet(.275, .330)
    for r, w, c, a1 in ((.500, .085, '#fbe3b4', 2.55), (.418, .036, '#fff2d4', 2.25), (.585, .026, '#fff2d4', 2.05)):
        t = np.linspace(.50, a1, 50); T.mancha(mo.fita(np.stack([o[0] + np.cos(t) * r, o[1] + np.sin(t) * r], 1), w * np.linspace(1, .02, 50) ** .8, (0, 0)), c, .80)
    for r, a1 in ((.470, 2.5), (.505, 2.4), (.532, 2.3)): t = np.linspace(.50, a1, 50); T.linha(np.stack([o[0] + np.cos(t) * r, o[1] + np.sin(t) * r], 1), [.0045, .003, .0008], '#e08a44', alfa=.8)
    # the shield, low, cut by the frame, and the far arm that pulls it back
    braco_(T, (.420, .400), (.560, .330), (.640, .230), .098, esc(pele, .16), .008)
    G = T.em(.690, .150); g = escudo_(G, .165, .016, campo=VERM, aro=TURQ, franja=(OCRE, CREME), comp=.10)
    with G.dentro(g): [G.forma(une(caixa(-.2, y, .2, y + .034), caixa(-.074, y + .032, .074, y + .062), caixa(-.034, y + .060, .034, y + .088)), OCRE2, .032, .004, .006, linha=l_) for y in (-.105, .012)]
    # the chest turned to us, the hips going the other way: quilted cotton, a sash, the panel
    f = cv([(.085, .355), (.150, .430), (.255, .455), (.380, .440), (.455, .385), (.470, .300), (.440, .180), (.455, -.04), (.110, -.04), (.145, .130), (.125, .240)], 8)
    T.forma(f, alg, .018, .020, .08, linha=l_); acolchoa(T, f, alg); T.risco(f, LF, TINTA)
    S = ab([(.128, .118), (.230, .080), (.350, .078), (.450, .112)]); T.forma(mo.fita(S, .062), TURQ, .034, .010, .016, linha=l_); barra(T, S, .062, ((.06, .22, CREME), (.78, .94, CREME)), .040)
    [joia(T, p[0], p[1], .018, .044, (VERM, OCRE, CREME), True, .7, LF * .7) for p, a in ao_longo(S, 6)]
    pescoco(T, (.250, .420), (.292, .500), .122, pele, .026)
    colar_(T, [(.140, .428), (.215, .372), (.310, .360), (.395, .410)], 'conchas', .044, .040, n=10, fora=-1)
    # the head
    k = .285; H = T.em(.262, .475, k, -.09); n = LF / k; cabelo(H, 'curto', z=.026)
    def pint(h):
        h.mancha(cv([(-.2, .50), (.20, .49), (.42, .47), (.62, .46), (.62, .30), (.30, .335), (.0, .36), (-.2, .36)], 5), VERM)
        [h.mancha(bola(x, .425 + (x - .1) * -.02, .020), CREME) for x in (.0, .08, .16, .24)]
        h.mancha(cv([(-.2, .20), (.05, .06), (.16, -.02), (.6, -.05), (.6, -.3), (-.2, -.3)], 5), '#2b2426')
    grita(H, pele, LF, .034, brava=1., pint=pint); cabelo(H, 'franja', z=.056); ro.orelha_(H, pele, LF, .058); brinco(H, 1, LF, .064, r=.110, x=-.075, y=.385)
    # the top-knot of the ones who swore not to step back, thrown behind by the blow
    for x, a, c, t, K in ((-.14, 3.05, PLUMA, OCRE2, .62), (-.10, 2.72, VERM2, CREME, .70), (-.05, 2.40, PLUMA2, OCRE2, .66), (-.0, 2.10, TURQ, CREME, .50)):
        pena(H, (-.16 + x, 1.10), a, K, .150, c, .034, .30, (n * .9, TINTA), t, esc(c, .5))
    Q = cv([(-.18, .95), (-.24, 1.08), (-.40, 1.18), (-.46, 1.32), (-.28, 1.38), (-.06, 1.30), (.06, 1.16), (.05, 1.00)], 8); H.forma(Q, '#1c1517', .044, .020, .05, linha=(n, TINTA))
    with H.dentro(Q): [H.linha(ab([(-.10 + i * .03, .98), (-.14 + i * .04, 1.12), (-.36 + i * .06, 1.36)]), [n * .3, n, n * .3], '#5c5a70', .4) for i in range(-2, 6)]
    H.forma(mo.fita(ab([(-.22, 1.01), (-.08, .98), (.09, 1.04)]), .13), VERM, .058, .012, .02, linha=(n, TINTA)); H.ouro(bola(-.07, .99, .050), .066, .006, .01, (n * .8, TINTA))
    # the shout
    voluta(T, ab([(.424, .512), (.474, .546), (.524, .600)], 10), .032, CREME, 1.6, .036, 1, .030, LF, VERM2); voluta(T, ab([(.420, .528), (.452, .574), (.468, .630)], 8), .022, CREME, 1.5, .026, 1, .029, LF, VERM2)
    # the blade across everything, the near arm behind it
    g0 = vet(.215, .185); A_ = .69; macua(T.em(g0[0], g0[1], .655, A_ - pi / 2), LF, .060, n=8)
    a = braco_(T, (.150, .375), (.050, .235), (.150, .185), .128, pele, .050, -1)
    f = cv([(.075, .390), (.130, .452), (.215, .440), (.245, .370), (.205, .290), (.110, .262), (.040, .300)], 7); T.forma(f, alg, .066, .018, .045, linha=l_); acolchoa(T, f, alg); T.risco(f, LF, TINTA)
    barra(T, [(.040, .305), (.110, .262), (.212, .296)], .026, ((0, 1, VERM), (.30, .70, OCRE2)), .078, LF)
    pulseira(T, (.108, .206), (.142, .188), .088, z=.074); mao(T.em(.152, .182, .150, A_ - pi / 2 + .42), 'punho', pele, LF, .070)
    return acaba(T, .4)


# ------------------------------ the sun that was born armed ------------------------------
def capacete(H, l, z=.052, bico=1.20):
    """The hummingbird's head closed over his: scales of green light, the bill a long needle of gold."""
    w = l[0]; G = cv([(.44, .88), (.40, 1.08), (.18, 1.26), (-.14, 1.26), (-.42, 1.06), (-.55, .74), (-.53, .38), (-.38, .12), (-.27, .18), (-.23, .46), (-.12, .68), (.08, .78), (.28, .80)], 8)
    H.forma(G, PLUMA2, z, .026, .09, linha=l)
    with H.dentro(G):
        for j in range(8):
            for i in range(12):
                x, y = -.66 + i * .112 + .056 * (j % 2), 1.28 - j * .135
                f = cv(mo.poe([(.05, -.055), (.05, .055), (-.05, .062), (-.105, 0), (-.05, -.062)], x + .06, y + .03, .55 + i * -.03 + j * .10), 4)
                H.forma(f, (PLUMA2, JADE2, TURQ, PLUMA)[(i * 2 + j) % 4], z + .001 + .0002 * j, .004, .02, linha=(w * .6, TINTA)); H.mancha(bola(x - .01, y + .0, .016, n=8), '#d8f0b0', .55)
    H.risco(G, w, TINTA); H.forma(cv([(.05, .84), (.22, .865), (.40, .89), (.43, .80), (.26, .755), (.06, .735)], 6), VERM2, z + .010, .006, .012, linha=l)
    H.ouro(cv([(.38, 1.06), (.66, 1.01), (.95, .99), (bico, 1.02), (.95, .925), (.66, .875), (.42, .86)], 7), z + .006, .012, .02, l)
    H.linha(ab([(.44, .955), (.70, .945), (bico * .93, 1.0)]), .016, TINTA, .8)
    joia(H, .19, 1.03, .100, z + .012, (CREME, OCRE, TINTA), False, .8, w * .8); H.mancha(bola(.22, 1.06, .020), '#fff6e0')


def xiuh(T, P, W, z, n=15):
    """The serpent of fire as a whip: joints of turquoise mosaic between rings of gold, bent one after the other, the flames of its back in the colour of the sky's own fire."""
    A = ao_longo(P, n, .5)
    for i, (p, a) in enumerate(ao_longo(P, n, .5)):
        o = p + vet(-sin(a), cos(a)) * W * .86; lingua(T, (o[0], o[1]), a + 1.05, W * 1.55, W * .80, (VERM2, '#e8702a')[i % 2], z - .003, 1, LF * .85, OCRE2, .8)
    for i, (p, a) in enumerate(A):
        G = T.em(p[0], p[1], W, a); f = cv([(-1.0, -.90), (0, -1.04), (1.0, -.90), (1.10, 0), (1.0, .90), (0, 1.04), (-1.0, .90), (-.88, 0)], 5); G.forma(f, (TURQ, VERM)[i % 3 == 2], z, .016, .03, linha=(LF / W, TINTA))
        with G.dentro(f):
            for u in (-.45, .10): G.linha(ab([(u, -1.1), (u + .12, 0), (u, 1.1)]), LF * .6 / W, TINTA, .5)
            for v in (-.5, 0, .5): G.linha([(-1.1, v), (1.2, v)], LF * .5 / W, TINTA, .5)
            G.mancha(caixa(-1.2, .30, 1.2, .62), cla(TURQ2, .4), .45)
        G.ouro(cv([(.70, -.98), (1.02, -.96), (1.12, 0), (1.02, .96), (.70, .98), (.80, 0)], 5), z + .008, .006, .008, (LF * .8 / W, TINTA))


def huitzilopochtli():
    """He was born with his weapons on. The serpent of fire is in his fist, and the whole of it whips behind him before the throw."""
    T = nova('#edc05a', 11); T.pena = .30; T.mancha(caixa(-1, -1, 2, 2), ('#f8dc8c', '#e0a23c', (.46, .56), .70)); raios(T, .44, .48, .10, 1.3, 16, '#fae6ac', .5, .06, .55)
    pele = PELES['azul']; vs = '#e8c04a'; pe2 = esc(pele, .16)
    # the mountain of the serpent, low and dark
    x = np.linspace(-.05, .85, 120); T.forma(np.vstack([np.stack([x, .105 + .030 * np.sin(x * 5 + .4)], 1), [(.85, -.1), (-.05, -.1)]]), '#3f5a34', .004, .012, .05, linha=l_)
    for j in range(5):
        for i in range(24): T.linha(ab([((i + .5 * (j % 2)) * .038 - .019, .092 - j * .024), ((i + .5 * (j % 2)) * .038, .078 - j * .024), ((i + .5 * (j % 2)) * .038 + .019, .092 - j * .024)]), .0022, '#6f8a4c', alfa=.6)
    # the great S of the serpent: from the fist down behind his back, under his arm, out before him
    P = ab([(.735, .520), (.775, .430), (.725, .345), (.610, .320), (.480, .330), (.330, .285), (.190, .255), (.075, .315), (.042, .425), (.048, .520), (.100, .600)], 18); xiuh(T, P, .034, .010, 19)
    p, a = P[0], ang(P[3], P[0]); G = T.em(p[0], p[1], 1, a)
    [pena(G, (0, y), y * 13, .095, .030, c, .009, 0, (LF * .8, TINTA), CREME) for y, c in ((-.036, VERM2), (.036, VERM2), (-.018, OCRE), (.018, OCRE), (0, TURQ))]
    # the plumes of his back
    plumas(T.em(.415, .600), 2.62, 4.05, ((.03, .235, 9, (PLUMA, PLUMA2), OCRE2, .048), (.03, .150, 8, (TURQ, AZUL), CREME, .040), (.02, .085, 7, (VERM2, OCRE), None, .030)), .022, LF, -.22)
    # legs: the lunge, cut by the frame at the thighs
    membro_(T, ((.470, .200), (.600, .120), (.680, -.06)), [(0, .150), (.6, .145), (1, .110), (2, .09)], pe2, .024); membro_(T, ((.350, .190), (.250, .080), (.180, -.08)), [(0, .155), (.6, .150), (1, .115), (2, .09)], pele, .030)
    # the far arm and the shield, low, cut by the frame
    braco_(T, (.520, .410), (.640, .330), (.690, .230), .100, pe2, .026)
    # the coat of white cotton, twisted by the throw
    B = cv([(.265, .425), (.330, .470), (.450, .470), (.545, .440), (.560, .375), (.505, .300), (.490, .205), (.500, .165), (.320, .160), (.318, .240), (.290, .330)], 8)
    pano(T, B, '#f4ead2', ([(.330, .44), (.385, .34), (.375, .19)], [(.440, .44), (.445, .33), (.425, .19)], [(.525, .41), (.485, .32), (.465, .20)], [(.300, .38), (.345, .29), (.340, .19)]), .032, LF, .022, .07, .014)
    for j, (y, n_, c, p) in enumerate(((.110, 11, (PLUMA, PLUMA2), OCRE2), (.145, 10, (VERM2, OCRE), CREME))):
        [pena(T, (u, y + .055), -pi / 2 + (u - .41) * 2.2, .105, .038, c[i % 2], .036 + .002 * j, 0, (LF * .8, TINTA), p) for i, u in enumerate(np.linspace(.305, .515, n_))]
    S = [(.300, .190), (.405, .168), (.522, .198)]; T.forma(mo.fita(ab(S), .056), VERM, .046, .010, .016, linha=l_); [joia(T, p[0], p[1], .021, .053, (TURQ, CREME, OCRE), True, .7, LF * .7) for p, a in ao_longo(ab(S), 6)]
    avental(T, [(.430, .190), (.450, .090), (.448, -.03)], .070, .105, z=.050)
    pescoco(T, (.415, .440), (.450, .505), .098, pele, .040); colar_(T, [(.290, .440), (.360, .385), (.455, .372), (.545, .420)], 'guizos', .042, .044, n=11, fora=-1)
    # the head under the hummingbird's
    k = .232; H = T.em(.440, .478, k, -.12); cabelo(H, 'curto', z=.036)
    grita(H, pele, LF, .040, brava=.9, olho='#7a3a1c', pint=lambda h: [h.mancha(caixa(-.4, y0, .8, y1), vs, .95) for y0, y1 in ((-.10, -.01), (.40, .475), (.72, .83))])
    capacete(H, (LF / k, TINTA)); brinco(H, 1, LF, .066, r=.105, x=-.105, y=.385)
    [pena(H, (-.05 + i * .05, 1.24), 2.35 - i * .28, .34 + .03 * (i % 2), .11, (PLUMA, VERM2, OCRE)[i], .050, .25, (LF / k * .9, TINTA), CREME) for i in range(3)]
    G = T.em(.668, .140); g = escudo_(G, .150, .044, comp=.09)
    for a in np.arange(5) * 2 * pi / 5 + pi / 2:
        X, Y = cos(a) * .066, sin(a) * .066; [pena(G, (X, Y), b, .029, .016, CREME, .056, 0, (LF * .6, TINTA)) for b in np.arange(8) * pi / 4 + a]; G.ouro(bola(X, Y, .011), .060, .004, .006, (LF * .7, TINTA))
    # the head of the serpent over his fist, the arm drawn back
    cabeca_serpente(T.em(.168, .672, .180, .88), .060, VERM, (OCRE, VERM2), LF / .185)
    a = braco_(T, (.305, .405), (.178, .392), (.136, .520), .122, pele, .054); mg = cv([(.235, .455), (.300, .490), (.365, .450), (.365, .375), (.300, .325), (.225, .335)], 7)
    pano(T, mg, '#f4ead2', ([(.31, .47), (.285, .41), (.262, .35)], [(.34, .44), (.32, .39), (.30, .34)]), .064, LF, .016, .04, .012); barra(T, [(.238, .452), (.215, .395), (.228, .335)], .024, ((0, 1, VERM), (.3, .7, OCRE2)), .076, LF)
    pulseira(T, (.147, .485), (.138, .515), .088, z=.066); mao(T.em(.134, .528, .150, a - .05), 'punho', pele, LF, .070)
    return acaba(T, .5)


# ------------------------------ the one who walks with the dead ------------------------------
def xolotl():
    """At dusk the sun goes down to the dark, and somebody must go with it. He goes; and with him, by the hand, whoever is afraid."""
    T = nova('#4a3a6c', 91); T.pena = .30; g = np.random.default_rng(4); ln = LF; hz = .285
    T.mancha(caixa(-1, -1, 2, 2), ('#f2a878', '#3a2c66', (.60, .30), .62)); T.mancha(bola(.60, .29, .60, .13, n=60), '#f8c890', .28)
    for i in range(46):
        X, Y = g.uniform(.02, .78), g.uniform(.58, .89); T.mancha(bola(X, Y, g.uniform(.0016, .0036), n=8), '#f4e6d4', .9)
    x = np.linspace(-.05, .85, 140); serra = ab_.serra; serra(T, .10, hz - .005, .46, .150, '#6d4a7e', .003, None, 21); serra(T, .52, hz - .005, .40, .080, '#835384', .003, None, 22)
    # the black water, and the road the star lays on it
    T.forma(caixa(-.05, -.05, .85, hz), '#221c44', .006, .002, .01, linha=l_, tom=0)
    for i in range(12): Y = hz - .010 - i * .013 - i * i * .0012; T.linha(np.stack([x, Y + .0028 * np.sin(x * (44 - 2 * i) + i * 2)], 1), .0024 + .0003 * i, ('#5a4a86', '#443870')[i % 2], .3)
    sx, sy = .690, .560
    for i in range(12): Y = hz - .012 - i * .023; w = .016 + .0065 * i; T.linha(ab([(sx - w - .010 * i, Y), (sx - .010 * i, Y + .004), (sx + w - .010 * i, Y)]), [.001, .0085, .001], '#ffdf9c', .5, alfa=.95)
    brasa(T, sx, sy, .150, '#ffe6b8', 4, .16); E = T.em(sx, sy)
    for i, a in enumerate(np.arange(16) * pi / 8 + pi / 2):
        R = (.105, .052, .078, .052)[i % 4]; E.forma([(cos(a - .20) * .034, sin(a - .20) * .034), (cos(a) * R, sin(a) * R), (cos(a + .20) * .034, sin(a + .20) * .034)], (CREME, OCRE2)[i % 2], .010, .006, .010, linha=(ln * .8, TINTA))
    estrela(E, 0, 0, .042, .018, ln * .9)
    # the bank they walk on
    B = np.vstack([np.stack([x, .092 + .012 * np.sin(x * 9) - .02 * x], 1), [(.85, -.1), (-.05, -.1)]]); T.forma(B, '#5a3f58', .012, .014, .04, linha=l_)
    with T.dentro(B): [T.mancha(bola(g.uniform(0, .8), g.uniform(.0, .085), g.uniform(.006, .014), .005, 0, 10), '#7a5870', .8) for i in range(40)]
    for X, Y, r in ((.050, .052, .030), (.125, .026, .026), (.205, .050, .022), (.330, .030, .030), (.425, .020, .024), (.500, .046, .021), (.600, .028, .032), (.685, .046, .025), (.750, .028, .028)):
        cravo(T, X, Y, r, X * 9, z=.024)
    PL, PS = '#b0946c', '#6f5848'; cam, man = '#f0e4c8', '#a3303c'
    # the soul: an old woman, small and pale, who has nothing more to carry
    A = T.em(.098, .085, .345); n = ln / .345; AP = '#e4ecf0'
    for q, al in ((1.40, .10), (1.22, .14)): A.mancha(cv([(-.26 * q, -.02), (-.24 * q, .5), (-.18 * q, .95 * q ** .3), (.02, 1.08 * q ** .4), (.22 * q, .95 * q ** .3), (.26 * q, .5), (.26 * q, -.02)], 7), '#dff0fa', al)
    for X, d in ((-.06, .0), (.10, .03)): A.forma(mo.fita(ab([(X, .12), (X + .02, .0), (X + .11 + d, -.015)]), [.09, .075, .05]), AP, .030, .012, .03, linha=(n, TINTA))
    f = cv([(-.115, .640), (-.170, .46), (-.215, .10), (-.05, .055), (.12, .060), (.225, .10), (.180, .40), (.120, .630)], 8); corpo_ = ab_.corpo; corpo_(A, f, AP, .034, .024, .12, n * 1.1, '#a9b8cc', None, .06)
    with A.dentro(f): [A.linha(ab([(X, .62), (X * 1.5, .35), (X * 2.0, .05)]), [n * .3, n, n * .4], '#8ea0ba', .5) for X in (-.07, -.02, .04, .09)]; A.forma(mo.fita(ab([(-.24, .135), (0, .095), (.25, .135)]), .045), '#b8cbe0', .046, .004, .01, linha=(n * .8, TINTA))
    h = A.em(.015, .655, .325, .10); ca = cv([(.20, 1.02), (-.02, 1.08), (-.28, 1.0), (-.44, .74), (-.42, .40), (-.50, .22), (-.42, .05), (-.26, .12), (-.14, .40), (-.02, .74)], 7); h.forma(ca, '#f4f2ee', .036, .014, .05, linha=(n / .325, TINTA))
    cara(h, '#dfe0e2', 'moca', ln * .85, .038, idade=.45, baixo=.2, fundo='#f4f4f2', labio='#a88f98', sobr='#9a96a4')
    [h.linha(ab([(-.02 - i * .05, 1.0 - i * .06), (-.16 - i * .05, .70 - i * .08), (-.26 - i * .04, .30 - i * .05)]), n / .325 * .7, '#b4b4c0', .4) for i in range(4)]
    # him: the far leg in front, the near one behind, the feet of a dog
    def pata(X, Y, c, z, s=1.):
        P_ = T.em(X, Y, .100 * s); m = ln / .1 / s; P_.forma(cv([(-.42, .26), (-.10, .52), (.30, .40), (.72, .16), (.86, -.10), (.70, -.28), (-.30, -.28), (-.50, -.05)], 7), c, z, .016, .05, linha=(m, TINTA))
        for i in range(3): P_.linha(ab([(.50 + i * .13, .22 - i * .06), (.55 + i * .13, -.02), (.52 + i * .13, -.24)]), m * .8, TINTA, .5)
    for K, c, z in ((((.475, .270), (.565, .185), (.545, .085)), PS, .018), (((.400, .270), (.405, .165), (.325, .085)), PL, .024)):
        membro_(T, K, [(0, .115), (.5, .105), (1, .080), (1.5, .072), (2, .055)], c, z); q = vet(*K[2]) + (vet(*K[1]) - vet(*K[2])) * .46; an = ang(K[1], K[2]); pata(K[2][0] + .018, K[2][1] - .010, c, z + .004)
        d = vet(-sin(an), cos(an)) * .036; T.forma(mo.fita([q - d, q + d], .022, (1, 1)), OCRE, z + .014, .008, .012, linha=l_); [T.ouro(bola(q[0] - d[0] * u + cos(an) * .022, q[1] - d[1] * u + sin(an) * .022, .0105, n=14), z + .016, .005, .006, (ln * .7, TINTA)) for u in (-.7, 0, .7)]
    # the coat, long, of cotton; its border
    C = cv([(.365, .560), (.440, .585), (.520, .560), (.545, .470), (.535, .360), (.575, .215), (.470, .190), (.345, .205), (.365, .340), (.345, .460)], 8)
    pano(T, C, cam, ([(.42, .54), (.410, .40), (.385, .22)], [(.47, .54), (.465, .38), (.450, .21)], [(.51, .52), (.505, .38), (.525, .23)]), .034, ln, .024, .07, .013)
    with T.dentro(C): barra(T, [(.33, .222), (.46, .206), (.59, .232)], .050, ((0, 1, TURQ), (.24, .36, CREME), (.62, .76, VERM2)), .046, ln)
    S = ab([(.352, .372), (.445, .352), (.542, .372)]); T.forma(mo.fita(S, .044), VERM2, .048, .010, .014, linha=l_); [T.forma(bola(p[0], p[1], .011), (CREME, OCRE)[i % 2], .056, .004, .006, linha=(ln * .7, TINTA)) for i, (p, a) in enumerate(ao_longo(S, 7))]
    avental(T, [(.492, .366), (.505, .280), (.512, .165)], .056, .084, OCRE, .050, ((.62, .68, VERM), (.74, .88, CREME), (.92, .96, VERM)), 7, ln)
    # the staff of bells that says the road, the far arm
    st = V([(.640, .060), (.615, .470)]); T.forma(mo.fita(st, .019), '#7a4426', .040, .010, .010, linha=l_)
    for i, (dx, dy) in enumerate(((-.030, -.030), (.030, -.036), (0, -.052))): T.linha([(.616, .462), (.616 + dx, .462 + dy)], .006, VERM); T.ouro(bola(.616 + dx, .455 + dy, .016, n=20), .046, .008, .010, (ln * .8, TINTA)); T.mancha(bola(.616 + dx, .450 + dy, .004), TINTA)
    roda = ab_.roda; roda(T, .614, .478, .010, 7, .060, .024, (VERM2, OCRE), .042, ln * .8, (CREME,), None, .2, pi - .4)
    a = braco_(T, (.500, .520), (.570, .405), (.618, .335), .078, PS, .036); mao(T.em(.606, .350, .090, a + .55), 'punho', PS, ln, .046)
    f = cv([(.470, .570), (.535, .555), (.590, .455), (.590, .400), (.530, .385), (.480, .450)], 7); pano(T, f, esc(cam, .12), ([(.51, .54), (.55, .47), (.565, .41)],), .042, ln, .014, .04, .010); barra(T, [(.532, .388), (.568, .388), (.594, .408)], .020, ((0, 1, VERM2),), .054, ln)
    # the mantle, knotted on the breast, heavy behind him; over it the arm that reaches back
    M = cv([(.300, .555), (.400, .600), (.470, .580), (.440, .510), (.395, .420), (.370, .260), (.340, .130), (.245, .105), (.235, .250), (.255, .420)], 8)
    pano(T, M, man, ([(.36, .57), (.325, .40), (.290, .13)], [(.41, .56), (.365, .40), (.325, .14)], [(.32, .54), (.285, .38), (.262, .15)]), .056, ln, .024, .07, .013)
    with T.dentro(M): barra(T, [(.225, .128), (.290, .128), (.36, .160)], .040, ((0, 1, TURQ), (.3, .7, CREME)), .072, ln)
    a = braco_(T, (.345, .500), (.262, .405), (.212, .295), .092, PL, .076, -1)
    f = cv([(.300, .555), (.365, .580), (.420, .530), (.375, .430), (.300, .385), (.245, .430)], 7); pano(T, f, man, ([(.37, .55), (.33, .49), (.28, .42)], [(.395, .52), (.36, .46), (.325, .41)]), .084, ln, .016, .05, .012); barra(T, [(.240, .428), (.290, .388), (.350, .398)], .024, ((0, 1, TURQ), (.3, .7, CREME)), .096, ln)
    pulseira(T, (.226, .326), (.214, .300), .066, z=.090)
    # the little hand in his
    membro_(T, ((.128, .270), (.158, .222), (.196, .242)), [(0, .050), (1, .040), (2, .030)], AP, .062); m_ = T.em(.206, .276, .098, a); mk = ln / .098
    m_.forma(cv([(-.10, -.26), (.20, -.34), (.46, -.28), (.52, .0), (.44, .30), (.14, .34), (-.10, .24)], 7), PL, .080, .018, .06, linha=(mk, TINTA))
    [T.forma(mo.fita(ab([(.186 + i * .0135, .222 - i * .001), (.190 + i * .013, .240), (.194 + i * .012, .250)]), [.0125, .012, .009]), AP, .094 + .0004 * i, .005, .008, linha=(ln * .75, TINTA)) for i in range(4)]
    for i in range(4): y = .27 - i * .165; m_.forma(mo.fita(ab([(.30, y * 1.0), (.62, y * .95), (.72, y * .7), (.60, y * .5 - .02)]), [.17, .165, .15, .12]), PL, .088 + .0006 * i, .012, .04, linha=(mk, TINTA)) if i in (0, 3) else None
    m_.forma(mo.fita(ab([(.02, .24), (.26, .40), (.52, .28), (.62, .08)]), [.19, .19, .16, .12]), PL, .098, .012, .05, linha=(mk, TINTA))
    # the shell cut like the wind on his breast, the collar of flowers, the dog's kind head
    colar_(T, [(.362, .562), (.415, .512), (.480, .505), (.532, .545)], 'jade', .034, .086, n=9, fora=-1)
    k = .270; H = T.em(.424, .648, k, .02); m = ln / k
    for i in (0, 2, 4, 6, 1, 3, 5): a = 2.62 + (i - 3) * .19; pena(H, (cos(a) * .22 - .14, .04 + sin(a) * .22), a, .66 - .035 * abs(i - 3), .165, (PLUMA, VERM2, PLUMA2)[i % 3], .070 + .001 * (i % 2), .15, (m * .9, TINTA), CREME)
    ab_.cabeca_cao(H, k, PL, .092, ln, 'alta', '#2a1c1a', '#ffc04a', False, True, '#d6bf94', .0, True)
    H.forma(mo.fita(ab([(-.42, .10), (-.30, .31), (-.10, .425), (.10, .41), (.24, .31)], 9), .10), TURQ, .152, .012, .04, linha=(m, TINTA)); [H.forma(bola(X, Y, .036, n=16), c, .164, .008, .02, linha=(m * .8, TINTA)) for X, Y, c in ((-.33, .27, CREME), (-.17, .395, VERM), (.02, .43, CREME), (.17, .365, VERM))]
    joia(H, -.27, -.07, .100, .150, (OCRE, CREME, TURQ), True, 1.3, m * .9)
    return acaba(T, .15)


# ------------------------------ the ball game ------------------------------
def jogador():
    """The leap at its height: he lies on the air, all of him one bow, and the hip guard strikes the ball toward the ring of stone."""
    T = nova('#c2503a', 69); T.pena = .30; g = np.random.default_rng(21); ln = LF
    T.mancha(caixa(-1, -1, 2, 2), ('#f7d59a', '#e2a566', (.42, .86), .5))
    # the people, two dark rows with their arms up, no two heads the same
    for j, (y, c0, c1) in enumerate(((.775, '#a8674a', '#8a4f3e'), (.690, '#8c4a3c', '#6f3830'))):
        for i in range(13):
            X = -.01 + i * .068 + .034 * (j % 2) + g.normal(0, .005); q = y + g.normal(0, .006); c = (c0, c1)[i % 2]; li = (.0024, '#4a2420')
            for s in ((-1, 1), (1,), (-1,), ())[int(g.integers(4))]: T.forma(mo.fita(ab([(X + s * .018, q - .01), (X + s * .034, q + .030), (X + s * .026, q + .074)]), [.013, .011, .012]), c, .002, .003, .006, linha=li, tom=0)
            T.forma(cv([(X - .030, q - .055), (X - .025, q + .000), (X, q + .012), (X + .025, q + .000), (X + .030, q - .055)], 5), c, .003, .004, .012, linha=li, tom=0)
            t = int(g.integers(4)); hr = [(X - .019, q + .034), (X - .020, q + .052), (X, q + .062), (X + .020, q + .052), (X + .019, q + .034)]
            if t == 1: hr = [(X - .019, q + .034), (X - .024, q + .066), (X - .010, q + .054), (X + .010, q + .054), (X + .024, q + .066), (X + .019, q + .034)]
            if t == 2: hr = [(X - .019, q + .034), (X - .018, q + .054), (X - .004, q + .082), (X + .010, q + .078), (X + .018, q + .054), (X + .019, q + .034)]
            T.forma(bola(X, q + .032, .0185, .0215), mix(c, '#e0a070', .25), .004, .004, .008, linha=li, tom=0); T.forma(cv(hr, 5), '#3c211f', .005, .003, .006, linha=li, tom=0)
            if t == 3: [T.linha([(X + d, q + .055), (X + d * 2.6, q + .092)], .006, ('#d9a441', '#b3473a')[i % 2]) for d in (-.010, 0, .010)]
    # the wall of the court, its lime, its stepped fret; the floor far under him
    T.forma(caixa(-.1, .070, .9, .600), ('#c9553c', '#a63b2c', (.40, .45), .5), .006, .006, .02, linha=l_); T.forma(caixa(-.1, .588, .9, .628), CREME, .012, .010, .014, linha=l_)
    T.mancha(caixa(-.1, .070, .9, .135), '#8a2c22'); greca_(T, ab([(-.02, .102), (.82, .102)]), 10, .042, '#e0a45a', .012)
    T.mancha(caixa(-.1, -.1, .9, .070), ('#fbe9c8', '#dfba86', (.35, .06), .5)); T.linha([(-.1, .070), (.9, .070)], ln, TINTA); T.mancha(bola(.34, .032, .170, .012), '#a87a4a', .6)
    # the ring of stone: a serpent bites its tail round it; three quarters to us, so there is a way through
    R_ = T.em(.680, .655)
    R_.forma(cv([(-.02, .125), (.13, .130), (.16, .0), (.13, -.130), (-.02, -.125)], 7), '#8f8672', .014, .010, .02, linha=l_)
    f = bola(0, 0, .088, .124, 0, 60); R_.forma(f, '#cfc4a8', .024, .016, .035, linha=(ln * 1.2, TINTA)); q = np.arange(16) * 2 * pi / 16
    for i, a in enumerate(q):
        P = [(cos(a + d) * .088 * r, sin(a + d) * .124 * r) for d, r in ((-.16, .66), (-.17, .92), (0, .97), (.17, .92), (.16, .66), (0, .62))]; R_.forma(cv(P, 4), (TURQ, VERM2)[i % 2], .036, .006, .010, linha=(ln * .7, TINTA))
    v_ = bola(.004, 0, .046, .070, 0, 44); R_.forma(v_, '#5e4a3a', .016, 0, .01, linha=l_)
    with R_.dentro(v_): R_.mancha(bola(.020, .0, .040, .066, 0, 40), '#f4c878')
    R_.risco(v_, ln * 1.2, TINTA)
    # the ball leaves him: the blow, the way it will go
    bx, by, br = .628, .398, .078; hip = vet(.522, .372)
    for r, a1 in ((.150, .30), (.185, .24)): t = np.linspace(-.5, .5, 20) * 1.5 + 1.35; T.linha(np.stack([bx - .02 + np.cos(t) * r * .5, by + .02 + np.sin(t) * r], 1), [.001, .006, .001], CREME, .3)
    for i in range(9):
        a = .30 + (i - 4) * .36; T.forma([tuple(hip + vet(cos(a + d), sin(a + d)) * r) for d, r in ((-.13, .050), (0, .115 + .022 * (i % 2)), (.13, .050))], (OCRE2, CREME)[i % 2], .034, .004, .006, linha=(ln * .7, TINTA))
    b = bola(bx, by, br * .92, br * 1.04, -.4, 60); T.forma(b, '#322a29', .044, .036, .065, asp=.40, linha=(ln * 1.2, TINTA))
    with T.dentro(b):
        for a, n in ((.4, 5), (2.2, 5), (4.0, 5)):
            u = vet(cos(a), sin(a)); v = vet(-u[1], u[0]); c = vet(bx, by) + u * br * .55
            for i in range(n): d = (i - n / 2 + .5) * br * .26; w = np.linspace(-1, 1, 20); T.linha(c + np.outer(w, v) * br + np.outer(d + (1 - w * w) * br * .2, u), [.0015, .004, .0015], '#857168', .8)
        T.mancha(bola(bx - .026, by + .036, .024, .013, .6), '#c8b8ae', .6)
    # the player, one bow from the hair to the heel
    pele = '#9a5534'; pe2 = esc(pele, .16)
    braco_(T, (.330, .520), (.462, .560), (.540, .650), .084, pe2, .018); pulseira(T, (.512, .618), (.532, .642), .066, z=.028); mao(T.em(.544, .656, .108, .95), 'aberta', pe2, ln, .022)
    a = perna_(T, (.440, .325), (.560, .238), (.468, .158), .128, pe2, .020, -1, -1); pe(T.em(.464, .150, .122, -.62), pe2, TURQ, z=.024); joelheira(T, (.560, .228), a, .080, OCRE, (VERM2, CREME), .028)
    a = perna_(T, (.375, .310), (.372, .160), (.210, .140), .142, pele, .032, -1, 1); pe(T.em(.200, .134, .130, -2.25), pele, TURQ, z=.036); joelheira(T, (.364, .152), a, .088, OCRE, (VERM2, CREME), .044)
    B = cv([(.150, .505), (.200, .555), (.290, .570), (.375, .530), (.445, .455), (.480, .375), (.450, .310), (.345, .300), (.320, .365), (.262, .415), (.185, .450)], 9)
    T.forma(B, '#f3ead0', .036, .026, .08, linha=l_); acolchoa(T, B, '#f3ead0', .042); T.risco(B, ln, TINTA)
    # the apron of hide, broad, its fringe streaming behind
    A_ = [(.318, .345), (.470, .355), (.452, .262), (.402, .205), (.302, .238)]; Q = ab([(.302, .240), (.350, .214), (.402, .207), (.452, .262)], 12)
    for i, (p, a) in enumerate(ao_longo(Q, 11, .3)): T.forma(mo.fita(ab([p + vet(0, .01), p + vet(-.012 - .003 * i, -.034), p + vet(-.034 - .002 * i, -.062)]), [.013, .012, .007]), (COURO, '#c9934e')[i % 2], .048, .005, .007, linha=(ln * .7, TINTA))
    f = cv(A_, 7); T.forma(f, '#c98a48', .050, .016, .05, linha=l_)
    with T.dentro(f): T.linha(Q + [.006, .020], .010, VERM); T.linha(Q + [.012, .038], .005, CREME); [T.mancha(bola(p[0] + .02, p[1] + .062, .006), VERM) for p, a in ao_longo(Q, 5)]
    # the yoke of the hips: wood and hide, thick as an arm, thrust forward
    Y = ab([(.300, .318), (.370, .338), (.440, .362), (.505, .378)], 12); f = mo.fita(Y, [.092, .098, .104, .100], (1, 1)); T.forma(f, TURQ, .060, .034, .050, linha=(ln * 1.2, TINTA)); mosaico(T, f, .013, z=.066, ln=ln * .35); T.risco(f, ln * 1.2, TINTA)
    [T.linha(Y + vet(-.33, .94) * d, .008, OCRE2) for d in (-.030, .030)]; [joia(T, p[0], p[1], .025, .094, (VERM2, CREME, OCRE), True, 1, ln * .8) for p, a in ao_longo(Y, 4)]
    # the head, the eye on the ring; the plumes lag behind
    k = .215; T.forma(cv([(.165, .500), (.185, .600), (.280, .610), (.315, .545), (.240, .500)], 7), pele, .040, .012, .04, linha=l_); H = T.em(.215, .585, k, .30); n = ln / k; w = (n, TINTA)
    for i, (a, c) in enumerate(((2.15, PLUMA2), (2.50, VERM2), (2.85, PLUMA2), (3.20, OCRE))): pena(H, (-.20, .98), a, .62 - .05 * i, .17, c, .040 + .001 * i, .35, w, CREME, esc(c, .5), .74)
    cabelo(H, 'curto', z=.036)
    ro.rosto_lado(H, 'itzli', pele, ln, .046, 'fala', '#5a2f1c', pint=lambda h: (h.mancha(caixa(-.3, .46, .5, .64), '#e0a030'), h.mancha(caixa(-.3, .16, .6, .24), '#e0a030')), alta=.4, brava=.5); ro.orelha_(H, pele, ln, .066)
    joia(H, -.055, .345, .115, .074, (TURQ, CREME, VERM), True, 1.3, n)
    BF = ab([(-.42, .66), (-.22, .80), (.05, .87), (.315, .82)], 9); H.forma(mo.fita(BF, .115), VERM2, .074, .014, .03, linha=w); [H.forma(bola(p[0], p[1], .030), CREME, .084, .004, .01, linha=(n * .7, TINTA)) for p, a in ao_longo(BF, 6)]
    a = braco_(T, (.205, .500), (.085, .400), (.060, .270), .100, pele, .056, -1); f = cv([(.135, .500), (.190, .560), (.262, .545), (.270, .475), (.222, .418), (.150, .425)], 7); T.forma(f, '#f3ead0', .070, .018, .045, linha=l_); acolchoa(T, f, '#f3ead0', .042); T.risco(f, ln, TINTA)
    barra(T, [(.146, .432), (.205, .412), (.268, .470)], .022, ((0, 1, VERM), (.3, .7, OCRE2)), .082, ln); pulseira(T, (.066, .302), (.061, .276), .074, z=.068); mao(T.em(.059, .266, .120, a), 'aberta', pele, ln, .062)
    return acaba(T, .5)


# ------------------------------ the lord who comes out of the husk ------------------------------
def xipe():
    """The dry husk stands in the earth like a seed; it opens because he opens it, and he comes out of it new, all leaves of gold."""
    T = nova('#9fd0a0', 71); T.pena = .30; ln = LF; T.mancha(caixa(-1, -1, 2, 2), ('#d9efc0', '#3f8f70', (.40, .56), .62)); raios(T, .40, .56, .10, 1.2, 16, '#e4f0c0', .42, .10, .5)
    T.mancha(bola(.40, .62, .245, n=90), '#fbf3c4', .8); T.mancha(bola(.40, .62, .200, n=90), '#ffe89a', .8); pele = '#b5402c'; am = '#f0c24e'
    for x, y, a, K, q in ((.045, .10, 1.75, .42, .4), (.030, .06, 2.05, .30, .6), (.760, .10, 1.35, .34, -.4), (.775, .06, 1.05, .26, -.6)): folha(T, (x, y), a, K, .080, (PLUMA2, '#5aa06a')[K < .32], .004, q, ln)
    # the two halves: what they are within, behind him
    foraE = ab([(.405, .035), (.285, .050), (.165, .130), (.090, .270), (.070, .430), (.092, .570), (.140, .690)], 12); bordaE = ab([(.405, .095), (.330, .118), (.262, .185), (.218, .300), (.198, .430), (.180, .560), (.140, .690)], 12)
    foraD = ab([(.395, .035), (.515, .050), (.632, .125), (.705, .250), (.728, .370), (.752, .455), (.792, .478)], 12); bordaD = ab([(.395, .095), (.470, .118), (.538, .185), (.584, .300), (.620, .415), (.690, .520), (.792, .478)], 12)
    fundoE = ab([(.405, .120), (.350, .180), (.312, .300), (.290, .430), (.240, .565), (.140, .690)], 12); fundoD = ab([(.395, .120), (.450, .180), (.490, .300), (.515, .420), (.600, .545), (.690, .550), (.792, .478)], 12)
    def meio(b, f, z):
        n = min(len(b), len(f)); u = np.linspace(0, 1, 60); I = lambda P: np.stack([np.interp(u, np.linspace(0, 1, len(P)), P[:, i]) for i in (0, 1)], 1); b, f = I(b), I(f)
        P = np.vstack([b, f[::-1]]); T.forma(P, ('#fff6d4', '#e8c88a', (.40, .50), .40), z, .014, .04, linha=(ln, TINTA))
        with T.dentro(P):
            for t in (.28, .54, .78): T.linha(b * (1 - t) + f * t, [ln * .4, ln * .9, ln * .3], '#c79a56', .5)
            for i in range(6, 52, 5):                                 # (the ribs where the seeds sat)
                for t in (.40, .66): p = b[i] * (1 - t) + f[i] * t; T.forma(bola(p[0], p[1], .0085, .0125, .3, 14), '#f0d294', z + .010, .004, .006, linha=(ln * .5, '#b08a48'))
    # his mantle: leaves of gold, row on row
    def manto(filas):
        for v in (False, True):
            L = T.em(.80 if v else 0, 0, 1, 0, v)
            for j in filas:
                n = 5 + j; R_ = .055 + j * .042
                for i in range(n):
                    a = 2.95 + (i + .5 * (j % 2)) / n * 1.55; b = (.365 + cos(a) * R_, .505 + sin(a) * R_ * 1.15)
                    if b[0] > .39: continue
                    t = np.linspace(0, 1, 12); K = .094; P = np.stack([b[0] + np.cos(a - .10) * t * K, b[1] + np.sin(a - .10) * t * K - .010 * t * t], 1); fo = mo.fita(P, lambda u: .054 * (sin(pi * min(1, .10 + u * .90) ** .75) + .02), (0, 0))
                    (L.ouro(fo, (.024 if j > 2 else .042) + (5 - j) * .0014, .006, .012, (ln * .8, TINTA)) if (i + j) % 3 else L.forma(fo, ('#e0a32e', '#f2cf72')[j % 2], (.024 if j > 2 else .042) + (5 - j) * .0014, .006, .012, linha=(ln * .8, TINTA))); L.linha(P[:10], [ln * .9, ln * .3], '#8a5418', .5)
    manto((4, 3, 2)); meio(bordaE, fundoE, .032); meio(bordaD, fundoD, .032); manto((2, 1, 0))
    # the thighs, the kilt, the tunic of new green
    for K in (((.360, .220), (.345, .120), (.350, .0)), ((.440, .220), (.462, .120), (.455, .0))): membro_(T, K, [(0, .105), (1, .092), (2, .08)], pele, .030)
    f = cv([(.290, .490), (.340, .518), (.460, .518), (.510, .490), (.498, .410), (.482, .330), (.515, .185), (.400, .165), (.285, .185), (.318, .330), (.302, .410)], 8)
    pano(T, f, '#1f7a58', ([(.350, .49), (.360, .38), (.335, .20)], [(.400, .49), (.402, .36), (.400, .19)], [(.450, .49), (.440, .38), (.465, .20)]), .036, ln, .022, .07, .014)
    with T.dentro(f): barra(T, [(.27, .208), (.40, .188), (.53, .208)], .040, ((0, 1, OCRE2), (.24, .34, VERM), (.66, .76, VERM)), .046, ln)
    S = ab([(.305, .318), (.400, .302), (.495, .318)]); T.forma(mo.fita(S, .050), VERM2, .050, .010, .014, linha=l_); [joia(T, p[0], p[1], .019, .058, (TURQ, CREME, OCRE), True, .7, ln * .6) for p, a in ao_longo(S, 5)]
    avental(T, [(.400, .310), (.400, .225), (.400, .125)], .078, .104, z=.052)
    # the husk without: straw, long veins, its lips torn by the birth
    for fora, borda, sd in ((foraE, bordaE, 3), (foraD, bordaD, 4)):
        g = np.random.default_rng(sd); u = np.linspace(0, 1, 60); I = lambda P: np.stack([np.interp(u, np.linspace(0, 1, len(P)), P[:, i]) for i in (0, 1)], 1); a, b = I(fora), I(borda); C_ = np.vstack([a, b[::-1]])
        T.forma(C_, ('#e9c878', '#a8692e', (.40, .60), .62), .060, .026, .09, linha=(ln * 1.1, TINTA))
        with T.dentro(C_):
            for t in np.linspace(.12, .88, 8): P = a * (1 - t) + b * t; T.linha(P, [ln * .7, ln * 1.1, ln * .3], '#7a4a20', .7, alfa=.85)
            for t in (.24, .50, .76): P = a * (1 - t) + b * t; T.linha(P + [.005, .003], [ln * .3, ln * .9, ln * .2], '#fbe6a8')
        T.risco(C_, ln * 1.1, TINTA)
    # the earth, the roots under it, the first blade
    x = np.linspace(-.1, .9, 60); T.forma(np.vstack([np.stack([x, .070 + .010 * np.sin(x * 14) + .012 * np.exp(-((x - .4) / .12) ** 2)], 1), [(.9, -.1), (-.1, -.1)]]), '#5e3322', .072, .010, .03, linha=l_)
    for a, K, s in ((3.60, .19, 1), (3.98, .13, -1), (4.71, .09, 1), (5.45, .13, 1), (5.82, .19, -1)):
        P = ab([(.40, .066), (.40 + cos(a) * K * .5, .058 + sin(a) * K * .22), (.40 + cos(a) * K, .050 + sin(a) * K * .40), (.40 + cos(a) * K * 1.4, .046 + sin(a) * K * .42)]); T.forma(mo.fita(P, [.015, .010, .006, .001], (0, 0)), '#ead2a0', .078, .005, .006, linha=(ln * .7, TINTA))
    for X, a, K, q in ((.105, 1.9, .085, .5), (.115, 1.3, .080, -.4), (.690, 1.8, .080, .4), (.700, 1.2, .090, -.5)): folha(T, (X, .070), a, K, .034, PLUMA2, .080, q, ln * .8)
    # the arms: he puts the two halves from him
    for v, mx, my, ga in ((False, .222, .388, 2.05), (True, 1 - .20 - .598, .378, 2.15)):
        L = T.em(.80 if v else 0, 0, 1, 0, v); S_, E_, M_ = (.305, .470), (.262, .345), (mx + .018, my - .024)
        braco_(L, S_, E_, M_, .088, pele, .070); f = cv([(.262, .470), (.300, .515), (.350, .490), (.340, .415), (.300, .385), (.258, .405)], 7); pano(L, f, '#1f7a58', ([(.31, .50), (.30, .44), (.29, .39)],), .082, ln, .016, .04, .010)
        barra(L, [(.256, .410), (.296, .386), (.342, .412)], .022, ((0, 1, OCRE2), (.3, .7, VERM)), .094, ln); d = (vet(*M_) - vet(*E_)); d = d / np.hypot(*d); q = vet(*M_) - d * .030
        pulseira(L, q, q + d * .024, .070, z=.088); mao(L.em(M_[0], M_[1], .128, atan2(d[1], d[0]) - .10).em(0, 0, 1, pi, True), 'plana', pele, ln, .080)
    # the head, turned to the light; the cone of his cap, its swallow's tail
    pescoco(T, (.398, .495), (.402, .575), .082, pele, .044); colar_(T, [(.300, .508), (.345, .455), (.400, .440), (.458, .455), (.502, .508)], 'flores', .046, .056, n=9, fora=-1)
    H = T.em(.410, .545, .188, .10, True); w = ln / .188; l = (w, TINTA)
    for y0, d, c in ((.72, .0, VERM2), (.62, -.05, CREME)): H.forma(cv([(-.28, y0 + .06), (-.70, y0 + .16 + d), (-1.02, y0 + .02 + d), (-.86, y0 - .04 + d), (-1.00, y0 - .20 + d), (-.66, y0 - .04 + d), (-.28, y0 - .08)], 5), c, .044, .006, .010, linha=l)
    cabelo(H, 'curto', z=.050); cara(H, pele, 'nobre', z=.054, pint=lambda h: [h.mancha(caixa(-.4, a, .8, b), am) for a, b in ((.30, .40), (.66, .73), (.76, .80))], olho='#6a3a1c'); brinco(H, 1, z=.070)
    f = cv([(-.42, .72), (-.36, .98), (-.20, 1.22), (.02, 1.52), (.20, 1.24), (.32, 1.02), (.37, .80), (.06, .90)], 7); H.forma(f, VERM, .062, .016, .04, linha=l)
    with H.dentro(f): [H.forma(mo.fita(ab([(-.6, y - .02), (0, y + .07), (.6, y - .02)]), .085), c, .066, .004, .006, linha=(w * .8, TINTA)) for y, c in ((1.00, CREME), (1.19, OCRE2), (1.36, CREME))]
    H.risco(f, w, TINTA); B_ = ab([(-.43, .72), (-.20, .86), (.08, .89), (.38, .80)]); H.ouro(mo.fita(B_, .115), .070, .007, .010, l)
    [H.forma(bola(p[0], p[1], .032), (TURQ, VERM)[i % 2], .076, .003, .005, linha=(w * .7, TINTA)) for i, (p, a) in enumerate(ao_longo(B_, 6))]; joia(H, .02, 1.52, .085, .066, (OCRE, CREME, VERM), True, .8, w * .8)
    return acaba(T, .5)


# ------------------------------ the hunter on the cloud serpent ------------------------------
def astro(L, x, y, r, z=.02, a0=0., ln=LF * .6):
    """A star of gold with eight points."""
    L.ouro(mo.poe([(cos(q) * r * (1. if i % 4 == 0 else .72 if i % 2 == 0 else .36), sin(q) * r * (1. if i % 4 == 0 else .72 if i % 2 == 0 else .36)) for i, q in enumerate(np.arange(16) * pi / 8)], x, y, a0),
           z, .005, .008, (ln / getattr(L, 'k', 1), TINTA))


def cervo(T, x, y, k, a=0., fundo='#7f8ff0', luz='#dfe5ff'):
    """A deer that is a drawing between stars, running to the right."""
    G = T.em(x, y, k, a)
    B = cv([(.66, .80), (.60, .74), (.46, .74), (.42, .58), (.56, .54), (.72, .34), (.90, .30), (.88, .25), (.68, .26), (.46, .42), (.20, .36), (-.06, .37), (-.34, .34), (-.56, .14), (-.86, .10),
            (-.88, .15), (-.62, .24), (-.48, .42), (-.52, .60), (-.60, .72), (-.46, .70), (-.32, .64), (-.02, .60), (.20, .64), (.32, .80), (.40, .92), (.52, .95)], 5)
    G.mancha(mo.fita(ab([(-.36, .42), (-.44, .22), (-.66, -.04)]), [.12, .06, .035]), fundo, .55); G.mancha(mo.fita(ab([(.30, .40), (.48, .24), (.44, .04)]), [.10, .06, .035]), fundo, .55)
    G.mancha(B, fundo, .92); G.risco(B, .020, luz, 0)
    for P in ([(.44, .92), (.32, 1.10), (.38, 1.34)], [(.36, 1.04), (.18, 1.12), (.12, 1.28)], [(.50, .94), (.56, 1.10), (.70, 1.24)], [(.34, 1.18), (.50, 1.22), (.56, 1.36)]): G.linha(ab(P), [.055, .040, .015], luz, .3)
    for p in ((.60, .80), (.38, 1.34), (.70, 1.24), (.30, .62), (-.42, .56), (-.84, .13), (-.64, -.02), (.86, .28), (.44, .06)):
        G.mancha(mo.poe([(cos(q) * .075 * (1 if i % 2 == 0 else .38), sin(q) * .075 * (1 if i % 2 == 0 else .38)) for i, q in enumerate(np.arange(8) * pi / 4)], *p), '#ffe9a8')
    G.mancha(bola(.52, .84, .022), '#1b2256')


def nuvem(T, x, y, r, z, lado=1, cor='#f6f1e4', som='#a9b4e2', a=0., ln=LF):
    """One curl of the cloud: a round of white with its spiral inside, the shade under it."""
    G = T.em(x, y, r, a); f = bola(0, 0, 1., n=40); G.forma(f, cor, z, .010, .024, linha=(ln / r, TINTA))
    with G.dentro(f):
        G.mancha(cv([(-1.1, -.35), (-.3, -.62), (.5, -.55), (1.1, -.2), (1.1, -1.2), (-1.1, -1.2)], 5), som, .75)
    t = np.linspace(0, 1, 60); q = lado * (1.1 + t * 2 * pi * 1.45); R = .80 * (1 - t) ** .80 + .03
    G.linha(np.stack([np.cos(q) * R, np.sin(q) * R], 1), np.linspace(.13, .05, 60), '#4a5aa8', .45)


def mixcoatl():
    """The hunter runs on the back of the cloud serpent, the white road across the night; the deer before him are stars, and he has never lost one."""
    T = nova('#1c2150', 68); T.pena = .30; T.mancha(caixa(-1, -1, 2, 2), ('#4c60c4', '#0d1340', (.46, .54), .66)); g = np.random.default_rng(12)
    for _ in range(110): p = g.uniform((0, .25), (.8, .9)); T.mancha(bola(*p, g.uniform(.0014, .0036), n=8), (CREME, '#ffd98a', '#c9d8ff')[g.integers(3)], .9)
    cervo(T, .672, .705, .108, .16); cervo(T, .712, .505, .100, .02); cervo(T, .700, .350, .092, -.10, '#6677d8')
    for x, y, r in ((.060, .640, .016), (.115, .555, .011), (.555, .840, .013), (.045, .500, .010)): astro(T, x, y, r, .004)
    # the serpent: every piece of it a curl of cloud, the stars sleep between them
    P = ab([(-.090, .310), (.010, .195), (.140, .130), (.290, .150), (.430, .182), (.540, .165)], 18); L_ = lambda n, m=.5: ao_longo(P, n, m)
    for i, (p, a) in enumerate(L_(8, .35)): m = vet(-sin(a), cos(a)); q = p + m * (.066 + .010 * (i % 2)); nuvem(T, q[0], q[1], .044 + .010 * (i % 2), .010 + .0004 * i, 1, '#f3f1ea', '#94a2dc')
    for i, (p, a) in enumerate(L_(10, .8)): m = vet(-sin(a), cos(a)); q = p - m * (.064 + .008 * (i % 2)); nuvem(T, q[0], q[1], .038 + .008 * (i % 2), .010 + .0004 * i, -1, '#cdd4f0', '#7582c6')
    f = fio(P, .054, -1, 1); T.forma(f, '#f6f1e4', .024, .024, .05, linha=l_)
    with T.dentro(f):
        T.mancha(fio(P, .054, -1.1, -.50), '#b4bee6'); T.linha(fio(P, .054, -.52, -.50)[:len(P)], .0030, '#5a69b8')
        for p, a in ao_longo(P, 34): m = vet(-sin(a), cos(a)); T.linha([p - m * .032, p - m * .066], .0028, '#5a69b8')
    for i, (p, a) in enumerate(L_(8, .3)):
        q = p + vet(-sin(a), cos(a)) * .016; T.forma(bola(q[0], q[1], .031, n=30), '#24307c', .042, .006, .012, linha=(LF * .8, TINTA)); astro(T, q[0], q[1], .024, .050, a)
    K = T.em(.545, .172, .235, -.06); w = LF / .235
    for i, a in enumerate((1.55, 1.90, 2.25, 2.60, 2.95, 3.30)): pena(K, (.04, .04), a, .66 - .05 * abs(i - 2), .20, ('#f6f1e4', '#6f7cd0')[i % 2], .036 + .001 * i, .3, (w, TINTA), '#ffd36a', '#2c3580', .74)
    cabeca_cobra(K, '#f6f1e4', '#b4bee6', .050, LF, .75, '#6f7cd0')
    # the hunter: striped in lime, the black mask of stars round his eye, one stride across half the sky
    pele = '#bd6b44'; lis = '#f3ead6'
    def listra(P, g_, n=4):
        for p, a in ao_longo(V(P), n): m = vet(-sin(a), cos(a)); T.linha([p - m * g_ * .37, p + m * g_ * .37], .011, lis)
    plumas(T.em(.275, .560), 2.25, 3.75, ((.03, .215, 7, ('#f4eddc', VERM2), TINTA, .048), (.03, .130, 5, (TURQ, OCRE), CREME, .040)), .020)
    a = perna_(T, (.345, .385), (.205, .315), (.085, .395), .104, esc(pele, .16), .026, -1, 1); listra([(.325, .375), (.235, .330)], .094, 3)
    pe(T.em(.082, .398, .112, -1.25), esc(pele, .16), VERM, z=.030); joelheira(T, (.178, .333), a, .066)
    a = braco_(T, (.385, .560), (.505, .590), (.605, .600), .076, esc(pele, .10), .030); listra([(.42, .568), (.575, .598)], .056, 5)
    a = perna_(T, (.385, .385), (.545, .405), (.560, .262), .116, pele, .040, -1, 1); listra([(.415, .388), (.515, .402)], .104, 3); listra([(.552, .325), (.558, .285)], .070, 2)
    pe(T.em(.562, .262, .122, .04), pele, VERM, z=.052); joelheira(T, (.550, .368), a, .074)
    # the quilted coat under a jaguar's hide, the sash, the panel that flies
    B = cv([(.285, .560), (.335, .592), (.410, .590), (.448, .552), (.440, .480), (.452, .400), (.430, .340), (.350, .325), (.290, .345), (.300, .430), (.278, .500)], 8)
    T.forma(B, CREME, .044, .020, .06, linha=l_); acolchoa(T, B); T.risco(B, *l_)
    M = cv([(.285, .560), (.335, .592), (.400, .592), (.420, .560), (.400, .500), (.372, .440), (.345, .375), (.295, .365), (.300, .430), (.278, .500)], 8)
    T.forma(M, COURO, .050, .012, .04, linha=l_)
    with T.dentro(M): manchas(T, M, (.26, .35, .44, .60), .040, .015, 5)
    T.risco(M, *l_); S = ab([(.290, .385), (.365, .368), (.446, .388)]); T.forma(mo.fita(S, .046), VERM, .058, .010, .016, linha=l_)
    [joia(T, p[0], p[1], .0155, .066, (CREME, TURQ, OCRE), w=LF * .7) for p, a in ao_longo(S, 5)]
    avental(T, [(.372, .368), (.366, .310), (.330, .252)], .078, .112, z=.060)
    # the bow, great and red, drawn to his ear; the arrow whose point is a star
    bx, by = .628, .604; mx, my = .352, .628
    Q = ab([(bx - .100, by + .245), (bx - .030, by + .180), (bx - .002, by + .085), (bx + .010, by), (bx - .002, by - .085), (bx - .030, by - .180), (bx - .100, by - .245)], 9)
    T.linha([Q[0], (mx, my)], .0042, CREME); T.linha([Q[-1], (mx, my)], .0042, CREME)
    T.forma(mo.fita(Q, [.013, .025, .030, .034, .030, .025, .013]), VERM2, .054, .012, .016, linha=l_)
    [T.linha([p - .015 * vet(-sin(a), cos(a)), p + .015 * vet(-sin(a), cos(a))], .008, OCRE2) for p, a in ao_longo(Q, 9)]
    T.forma(mo.fita([(mx, my), (.735, .600)], .011), OCRE2, .062, .006, .008, linha=(LF * .8, TINTA))
    T.ouro([(.712, .584), (.728, .602), (.714, .621), (.778, .597)], .066, .008, .012, (LF * .9, TINTA))
    mao(T.em(.604, .600, .092, .02), 'punho', esc(pele, .06), LF, .070)
    # his head
    k = .200; pescoco(T, (.355, .560), (.372, .625), .082, pele, .050); H = T.em(.368, .598, k, .02); n = LF / k
    colar_(T, [(.292, .578), (.335, .535), (.392, .532), (.440, .562)], 'conchas', .034, .060, n=8, fora=-1)
    for i, a in enumerate((1.72, 2.05, 2.38, 2.71, 3.04)):
        c = ('#f4eddc', VERM2, TURQ)[i % 3]; pena(H, (-.18 + cos(a) * .2, .72 + sin(a) * .2), a, .70 - .06 * i, .19, c, .044 + .001 * i, .35, (n, TINTA), TINTA if i % 3 == 0 else CREME, esc(c, .4), .74)
    cabelo(H, 'longo', z=.046)
    def pint(h):
        h.mancha(cv([(-.2, .74), (.16, .75), (.55, .72), (.55, .50), (.34, .46), (.10, .45), (-.2, .47)], 6), '#1a1624'); h.mancha(caixa(-.3, .10, .7, .19), '#8e2a1e')
        [h.mancha(bola(p, q, .021), CREME) for p, q in ((-.06, .66), (.03, .70), (.13, .715), (-.08, .55), (.0, .49), (.10, .478), (.22, .485))]
    ro.rosto_lado(H, 'itzli', pele, LF, .054, 'leve', brava=.8, pint=pint); ro.orelha_(H, pele, LF, .070); brinco(H, 1, LF, .076, r=.110, x=-.075, y=.385)
    BF = ab([(-.45, .72), (-.23, .87), (.06, .90), (.345, .83)], 9); H.forma(mo.fita(BF, .13), VERM, .078, .014, .03, linha=(n, TINTA)); [astro(H, p[0], p[1], .058, .090, a, LF * .6) for p, a in ao_longo(BF, 5)]
    # the near arm, its elbow high, the hand at his ear
    a = braco_(T, (.310, .548), (.180, .590), (.300, .628), .086, pele, .076); listra([(.285, .556), (.215, .578)], .070, 3); pulseira(T, (.262, .615), (.290, .625), .064, z=.090)
    mao(T.em(.305, .630, .090, .08), 'punho', pele, LF, .086)
    return acaba(T, .5)


FAZ = dict(fogonovo=fogonovo, macuahuitl=macuahuitl, huitzilopochtli=huitzilopochtli, xolotl=xolotl, jogador=jogador, xipe=xipe, mixcoatl=mixcoatl)
if __name__ == '__main__': banca('asteca', FAZ)
