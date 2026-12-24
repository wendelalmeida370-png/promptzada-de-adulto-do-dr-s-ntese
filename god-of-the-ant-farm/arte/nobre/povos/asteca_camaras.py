# asteca_camaras: what is painted in the lesser rooms of the Aztec house — the tributes, for the council that counts them; the garden at
# night, for who sleeps under it; the waves and the stars, for the house of the rain. All on the white lime (D-1269).
from asteca_gente import *
from asteca_codice import arvore, cacaueiro

TH, TL = 1.9, 7.2
def manta(L, w, h, jeito, ln=.011):
    """A mantle of cotton hung by its upper corners: w × h, the origin the middle of its top."""
    l = (ln, TINTA); f = cv([(-w / 2, .0), (-w * .25, -.020), (0, -.028), (w * .25, -.020), (w / 2, .0), (w * .49, -h * .5), (w * .515, -h), (w * .25, -h * 1.012), (0, -h), (-w * .25, -h * 1.012), (-w * .515, -h), (-w * .49, -h * .5)], 5); c0, c1, c2 = ((CREME, VERM, TURQ), ('#3a6f78', CREME, OCRE2), (OCRE2, '#7c2a1f', TURQ))[jeito]; L.forma(f, c0, .012, .014, .04, linha=l)
    with L.dentro(f):
        if jeito == 0: [voluta(L, ab([(x - .10, y - .045), (x, y - .050), (x + .055, y)]), .040, c1 if (i + j) % 2 else c2, 1.2, .040, 1, .016, ln * .8) for j, y in enumerate(np.arange(-.16, -h + .16, -.20)) for i, x in enumerate(np.arange(-w / 2 + .14 + .10 * (j % 2), w / 2 - .04, .24))]
        elif jeito == 1: [joia(L, x + (.09 if j % 2 else 0), y, .046, .016, (c2, c1, VERM), w=ln * .7) for j, y in enumerate(np.arange(-.14, -h + .16, -.13)) for x in np.arange(-w / 2 + .09, w / 2, .18)]
        else: [L.forma(mo.poe([(-.075, -.05), (.075, -.05), (.075, -.02), (.045, -.02), (.045, .012), (.018, .012), (.018, .045), (-.018, .045), (-.018, .012), (-.045, .012), (-.045, -.02), (-.075, -.02)], x + (.1 if j % 2 else 0), y), c1 if (i + j) % 2 else c2, .016, .003, .01, linha=(ln * .7, TINTA)) for j, y in enumerate(np.arange(-.15, -h + .15, -.15)) for i, x in enumerate(np.arange(-w / 2, w / 2 + .1, .20))]
        L.forma(caixa(-w, -h - .1, w, -h + .115), c1, .020, .004, .012, linha=(ln * .8, TINTA)); [L.mancha(bola(x, -h + .062, .017), CREME if c1 != CREME else VERM) for x in np.arange(-w / 2 + .05, w / 2, .072)]; [L.linha(ab([(x, -.02), (x + .012, -h * .5), (x - .008, -h)]), ln * .55, mix(c0, TINTA, .45), .5) for x in np.linspace(-w * .34, w * .34, 5)]
    [L.linha([(x, -h - .004), (x + .004, -h - .050)], .010, c1 if c1 != CREME else OCRE) for x in np.linspace(-w * .49, w * .49, 22)]; [L.forma(bola(s * w / 2, .012, .030), VERM, .026, .008, .02, linha=l) for s in (-1, 1)]


def cesto(L, w, h, cor=JUNCO, ln=.011):
    """A basket of split reed, the origin the middle of its foot."""
    f = cv([(-w * .40, 0), (w * .40, 0), (w * .50, h * .55), (w * .46, h), (-w * .46, h), (-w * .50, h * .55)], 6); L.forma(f, cor, .022, .018, .06, linha=(ln, TINTA))
    with L.dentro(f): [L.linha(ab([(-w, y), (0, y - .014), (w, y)]), ln * .6, mix(cor, TINTA, .5), .4) for y in np.arange(.03, h, .036)]; [L.linha([(x, y), (x + .014, y + .036)], ln * .55, mix(cor, TINTA, .45), .4) for j, y in enumerate(np.arange(.0, h, .036)) for x in np.arange(-w / 2 + .02 * (j % 2), w / 2, .040)]; L.forma(caixa(-w, h * .42, w, h * .62), VERM, .028, .004, .01, linha=(ln * .7, TINTA)); [L.mancha(mo.poe([(-.03, 0), (0, .026), (.03, 0), (0, -.026)], x, h * .52), CREME) for x in np.arange(-w / 2 + .05, w / 2, .085)]
    L.forma(mo.fita([(-w * .49, h), (w * .49, h)], .038), mix(cor, TINTA, .18), .030, .010, .018, linha=(ln, TINTA))


def tributos(P=None):
    """What the towns send, told as it is told in the books, one thing large on the white wall: the shield before its fan and the darts; the mantles; the cacao
    and the maize; the long plumes tied with their disc. A cord of two strands between one and the next. 7.2 m, closed on itself."""
    T = Tela(TL, TH, 2048, 512, '#efe5d0', 2, True, False, 61); T.pena = .22; R(T, 0, .055, '#2a1d1a', .010, linha=(.006, TINTA)); R(T, .055, .072, OCRE, .012); R(T, TH - .055, TH, '#2a1d1a', .010, linha=(.006, TINTA)); R(T, TH - .072, TH - .055, TURQ, .012); u = TL / 4; ln = .011
    for i in range(4):                                                 # (the cord between, a ringed disc at its middle)
        for k in range(17): T.forma(cv(mo.poe([(-.050, -.022), (-.018, -.034), (.034, .008), (.050, .022), (.018, .034), (-.034, -.008)], i * u, .15 + k * .100, pi / 2), 5), (CREME, '#9c3a2a')[k % 4 == 1], .012, .010, .018, linha=(.005, TINTA))
        joia(T, i * u, .95, .085, .022, (TURQ, CREME, VERM), False, 1.5, .009)
    c = lambda i: (i + .5) * u
    # the shield
    L = T.em(c(0), .88, .84); [lanca(L.em(0, 0, 1, g), .94, .013, c_, .82) for g, c_ in ((.62, VERM), (-.62, VERM))]; leque(L, .20, pi - .20, .30, .72, 17, (PLUMA, PLUMA2), OCRE2, .115, .004, ln, None, 1.08); leque(L, .10, pi - .10, .28, .50, 15, (VERM2, CREME), None, .095, .010, ln * .9, None, 1.05); G = L.em(0, 0, .40); G.z0 = .02; escudo(G, 0, ln / .40)
    # the mantles
    L = T.em(c(1), 1.66); L.forma(mo.fita([(-.80, 0), (.80, 0)], .036), '#8a5a34', .010, .010, .018, linha=(ln, TINTA)); [L.forma(bola(s * .80, 0, .034), OCRE, .016, .008, .02, linha=(ln, TINTA)) for s in (-1, 1)]; manta(L.em(-.36, -.02), .60, 1.30, 0); manta(L.em(.36, -.02), .60, 1.16, 1)
    # the cacao and the maize
    L = T.em(c(2), .11, 1.10)
    for x, y, a, k_, co in ((-.60, .98, .50, .34, BARRO), (-.45, 1.16, .20, .38, VERM2), (-.26, 1.10, -.15, .36, OCRE), (-.12, .96, -.45, .33, BARRO), (-.36, .92, .05, .34, '#8c4a2c')): cacau(L.em(x, y, k_, a), co, .032)
    cesto(L.em(-.35, .02), .64, .56); [folha(L, (.36 + d * .15, .52), pi / 2 - d * .34, .74 - abs(d) * .10, .085, (PLUMA2, PLUMA)[int(d * 2) % 2], .008, -d * .3, ln * .8) for d in (-1.1, -.55, 0, .55, 1.1)]
    for i, x in enumerate((-.22, -.11, 0, .11, .22)):
        E = L.em(.36 + x, .50 + .05 * (i % 2), .50, -x * 1.1); f = cv([(-.12, 0), (-.16, .32), (-.09, .66), (0, .76), (.09, .66), (.16, .32), (.12, 0)], 6); E.forma(f, (OCRE, OCRE2, '#a8402f')[i % 3], .02 + .004 * (i % 2), .03, .10, linha=(ln / .5, TINTA))
        with E.dentro(f): [E.linha([(-.2, y), (.2, y)], .008, mix(OCRE, TINTA, .5), .4) for y in np.arange(.05, .75, .065)]; [E.linha([(q, 0), (q * .7, .75)], .008, mix(OCRE, TINTA, .5), .4) for q in (-.09, -.03, .03, .09)]
    cesto(L.em(.36, .02), .62, .52, '#c2945a')
    # the plumes
    L = T.em(c(3), .72); [pena(L, (cos(a) * .06, sin(a) * .06), a, .98 - .12 * abs(a - pi / 2), .135, (PLUMA, '#2f7a72', PLUMA2)[i % 3], .004 + .0012 * (9 - abs(i - 9)), (a - pi / 2) * -.5, (ln, TINTA), OCRE2 if i % 2 else '#2f5f8a', '#a7d08a', .84) for i, a in sorted(enumerate(np.linspace(pi / 2 - .80, pi / 2 + .80, 19)), key=lambda q: -abs(q[1] - pi / 2))]
    [pena(L, (cos(a) * .05, sin(a) * .05), a, .46, .10, (VERM2, CREME)[i % 2], .022, 0, (ln * .9, TINTA), None, None, .7) for i, a in enumerate(np.linspace(pi / 2 - .85, pi / 2 + .85, 11))]; [L.forma(cv([(s * .02, -.05), (s * .13, -.08), (s * (.20 + q), -.52), (s * (.07 + q), -.50)], 4), co, .024 + q * .02, .008, .02, linha=(ln, TINTA)) for s in (-1, 1) for q, co in ((.10, VERM2), (0, CREME))]; joia(L, 0, 0, .155, .036, (TURQ, CREME, VERM), False, 2, ln)
    F = T.folha(vario=.10, mao=.0005, corte=.0013); F.z *= .7; tempo(F, .18, .015, .08, '#cbb284', .42, .18); a = F.assa(raios=(.004, .012, .035))
    if P: P.trim('tributos', 'tributos', (0, 1), TH, TL)
    return a


def noite(P=None):
    """The lord's garden at night: the moon with the rabbit in it, the pond that holds them both, the tree in flower, the maguey, the heron asleep on one leg, the pale moths. 3.2 × 2.2 m."""
    w, h = 3.2, 2.2; T = Tela(w, h, 1024, 704, '#24405a', 2, False, False, 62); T.pena = .24; ln = .012; l = (ln, TINTA); T.mancha(caixa(0, 0, w, h), ('#5c7f8c', '#1d3650', (0, .5), (0, 2.1))); mx, my = 2.02, 1.50; g = np.random.default_rng(12)
    [T.mancha(bola(mx, my, r, n=70), c, a) for r, c, a in ((.74, '#87a2a2', .28), (.60, '#b9c2ae', .35))]; T.forma(bola(mx, my, .47, n=80), '#f2e6c6', .010, .020, .08, linha=l); T.forma(bola(mx, my, .40, n=70), '#e6d3a0', .014, .004, .02, linha=(ln * .6, '#9a7a48')); C = T.em(mx + .06, my - .27, .58, 0, True); C.z0 = .014; coelho(C, .024, '#b9a37c')
    for i in range(46):                                                # (the stars, eyes that look down)
        x, y = g.uniform(.12, w - .12), g.uniform(1.12, h - .16)
        if hypot(x - mx, y - my) > .66: T.mancha(bola(x, y, .017 if i % 4 else .030, n=12), '#efe2bd'); i % 4 or T.mancha(bola(x, y - .008, .013, n=10), '#8a3426')
    q = np.linspace(-.1, w + .1, 300); M = lambda y0, a, n, f: y0 + a * np.sin(q / w * 2 * pi * n + f)
    for y0, a, n, f, c in ((.98, .10, 1.4, .5, '#48707a'), (.80, .07, 2.2, 2.1, '#365a62')): T.forma(np.vstack([np.stack([q, M(y0, a, n, f)], 1), [(w + .1, 0), (-.1, 0)]]), c, .002, .003, .02, tom=0, linha=(ln * .5, '#1c3540'))
    arvore(T, .62, .50, .98, .013, 4); milho(T.em(2.94, .46, .66), .020); milho(T.em(2.72, .48, .56, 0, True), .020)
    T.forma(np.vstack([np.stack([q, M(.48, .022, 2, 1)], 1), [(w + .1, 0), (-.1, 0)]]), '#4d6a48', .008, .012, .03, linha=l, tom=0); la = cv([(1.02, .32), (1.30, .42), (1.90, .45), (2.55, .41), (2.78, .30), (2.40, .17), (1.80, .13), (1.24, .19)], 8); T.forma(la, '#2d6675', .010, .004, .03, linha=l)
    with T.dentro(la): T.mancha(bola(2.0, .30, .24, .055, n=30), '#e9dcb4', .9); [T.linha(np.stack([np.linspace(.9, 2.9, 60), y + .008 * np.sin(np.linspace(0, 30, 60) + i * 2)], 1), .007, '#8fc0bb', .3) for i, y in enumerate(np.arange(.16, .44, .045))]
    maguey(T.em(.22, .34, .56), 2, 9, .022); garca(T.em(1.14, .30, .66), .018); juncos(T.em(2.62, .34, .52), 6, 3, .016); nopal(T.em(2.98, .28, .46), .026); tagete(T.em(1.62, .10, .36), 5, .016, CREME); tagete(T.em(.62, .16, .34, 0, True), 4, .016, OCRE2); sapo(T.em(2.18, .12, .17, 0, True), .06); [borboleta(T.em(x, y, k, a), CREME, '#c9a878', '#7fb0aa', .046) for x, y, k, a in ((1.62, .86, .20, .3), (2.62, 1.00, .19, -.4), (1.30, 1.66, .16, -.2))]
    for a, b, c, z in ((0, .050, '#2a1d1a', .02), (.050, .066, OCRE, .016)): [T.forma(f, c, z, .006, .014, tom=0, linha=(.005, TINTA)) for f in (caixa(-.1, a, w + .1, b), caixa(-.1, h - b, w + .1, h - a), caixa(a, -.1, b, h + .1), caixa(w - b, -.1, w - a, h + .1))]
    F = T.folha(vario=.10, mao=.0005, corte=.0012); F.z *= .6; tempo(F, .15, .012, .06, '#c9b48c', .4, .16); a = F.assa(raios=(.004, .012, .035))
    if P: P.mural('noite', 'noite', (0, 0, 1, 1), (w, h))
    return a


def ondas(ppm):
    """The water at the foot of the rain's house: the waves that roll one after the other, shells and fish in them, the drops over them on the white wall."""
    h, L_ = 1.0, 5.4; T = Tela(L_, h, 2048, int(round(ppm * h)) , '#f0e8d6', 2, True, False, 63); T.pena = .2; n = 9; u = L_ / n; ln = .011; q = np.linspace(-L_ * .5, L_ * 1.5, 900)
    T.forma(np.vstack([np.stack([q, .40 + .035 * np.sin(q * 2 * pi / u)], 1), [(L_ * 1.5, -.1), (-L_ * .5, -.1)]]), '#2f8088', .004, .008, .03, linha=(ln, TINTA), tom=0)
    for i in range(n): voluta(T, ab([(i * u - .22, .36), (i * u + .02, .43), (i * u + .20, .60)]), .135, ('#2f8088', '#7fbdb4')[i % 2], 1.3, .105, 1, .014, ln, CREME)
    [T.linha(np.stack([q, y + .012 * np.sin(q * 2 * pi / u * 2 + y * 40)], 1), .012, c, .3) for y, c in ((.13, '#7fbdb4'), (.21, '#1f5a66'), (.29, '#7fbdb4'))]
    for i in range(n): x = (i + .5) * u; (concha(T.em(x, .20, .085, .3 - .2 * (i % 3)), 1, .014, .10) if i % 3 != 1 else peixe(T.em(x, .20, .34), OCRE if i % 2 else CREME, VERM, .034)); [T.forma(cv([(x + d, y + .055), (x + d + .024, y), (x + d, y - .022), (x + d - .024, y)], 6), '#2f8088', .010, .008, .02, linha=(.006, TINTA)) for d, y in ((.16, .84), (.30, .76), (.02, .90))]
    R(T, 0, .055, '#241a18', .016, linha=(.005, TINTA)); R(T, .055, .070, OCRE, .014); return pronto(T, corte=.0014)


def estrelas(P=None):
    """The night over the rain's house, 1.8 m square: flowers of four petals, few and as wide as a hand, stars of five sawn shells, and the small ones that
    are only light; cream and ochre on the blue, no line round them (a pale thing ringed in dark, with a dark heart, looks back at one: they were eyes)."""
    m = 1.8; T = Tela(m, m, 512, 512, '#274a66', 2, True, True, 64); g = np.random.default_rng(5); T.pena = .15; so = []
    for r, n in ((.062, 4), (.037, 11), (.018, 34)):
        for _ in range(6000):
            p = g.uniform(0, m, 2); d = [hypot(*(np.abs((p - s[:2] + m / 2) % m - m / 2))) - s[2] - r for s in so]
            if not d or min(d) > (.16 if r > .05 else .075): so.append((*p, r)); n -= 1
            if not n: break
    petala = lambda c, l: np.array([(c * t, l * sin(pi * t ** .8) * (1 + .25 * t)) for t in np.linspace(0, 1, 14)] + [(c * t, -l * sin(pi * t ** .8) * (1 + .25 * t)) for t in np.linspace(1, 0, 14)[1:-1]])
    for x, y, r in so:
        a0 = g.uniform(0, 1.2); cr, oc = mix('#f0e4c4', '#e2cf9c', g.uniform(0, 1)), '#d9a548'
        for dx in (-m, 0, m):
            for dy in (-m, 0, m):
                X, Y = x + dx, y + dy
                if not (-.2 < X < m + .2 and -.2 < Y < m + .2): continue
                poe = lambda P_, a: np.array([(X + u * cos(a) - v * sin(a), Y + u * sin(a) + v * cos(a)) for u, v in P_])
                if r > .05: [T.forma(poe(petala(r * .82, r * .17), a0 + pi / 4 + i * pi / 2), oc, .004, .003, .006) for i in range(4)]; [T.forma(poe(petala(r * 1.12, r * .30), a0 + i * pi / 2), cr, .007, .005, .012) for i in range(4)]; T.forma(bola(X, Y, r * .17, n=16), oc, .011, .004, .008)
                elif r > .03: [T.forma(poe(petala(r * 1.05, r * .24), a0 + i * 2 * pi / 5), cr, .005, .004, .008) for i in range(5)]
                else: T.forma(bola(X, Y, r * .46, n=14), cr if int(x * 97) % 3 else oc, .004, .003, .006)
    F = T.folha(vario=.14, mao=.0006, corte=.0010); tempo(F, .1, .02, .04, '#8fa5a5', .4, .16)
    if P: P.tile('estrelas', 'estrelas', (m, m))
    return F.assa(raios=(.004, .012))
