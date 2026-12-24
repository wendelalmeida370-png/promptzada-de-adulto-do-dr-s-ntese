# classico_c: the nine new tablets of the First Cities — the Lady of the serpents, Pazuzu, Talos, Dumuzi, the Fish-Sage, Nisaba, Urshanabi, the
# Ziggurat, and the relic, the First Tablet —, in inlay (the bench: classico_moldura; the faces: classico_rostos).
from classico_rostos import *
from classico_moldura import _anel, _canto

BRONZE, BRONZE2 = '#b9793c', '#6e4019'


# ------------------------------ limbs, hands, cloth ------------------------------
def quadro(x0, y0, x1, y1, r=.1):
    """A box with soft corners."""
    return cv([(x0, y0 + r), (x0 + r, y0), (x1 - r, y0), (x1, y0 + r), (x1, y1 - r), (x1 - r, y1), (x0 + r, y1), (x0, y1 - r)], 4)


def membro(L, pts, w, cor, z=.012, mat='concha', fio=.0036, sombra=None, musc=0., red=.007, lado=1):
    """A limb along its line, w its widths: round, its under side in shade; musc swells its first half."""
    P = ab(pts, 10); f = mo.fita(P, w); L.peca(f, cor, z, mat, fio, tomba=0, red=red, omb=.016); wm = float(np.max(w))
    if sombra:
        T_ = np.gradient(P, axis=0); T_ /= np.maximum(np.hypot(*T_.T)[:, None], 1e-9); N = np.stack([-T_[:, 1], T_[:, 0]], 1)
        with L.dentro(f): L.sombra(mo.fita(P - N * lado * wm * .36, [x * .5 for x in (w if np.ndim(w) else [w, w])]), sombra, .55, wm * .16)
    if musc: q = P[int(len(P) * .08):int(len(P) * .55)]; L.incha(mo.fita(q, [wm * .2, wm * .5, wm * .2]), musc, wm * .22)
    return f


def punho_(L, x, y, k, pele, g=0., vira=False, z=.024, cor=None):
    """A fist round a shaft that stands along its own y: the block of the hand, four fingers wrapped, the thumb over them. One unit wide."""
    c, s, _ = PELE[pele] if cor is None else cor; P = L.em(x, y, k, g, vira)
    P.peca(cv([(-.30, .56), (.30, .60), (.58, .30), (.60, -.20), (.42, -.58), (-.20, -.60), (-.46, -.2), (-.44, .3)], 6), mix(c, s, .30), z, 'concha', .0026, tomba=0, red=.005, omb=.010)
    for i in range(4):
        yy = .43 - .285 * i
        P.peca(mo.fita(ab([(.44, yy + .03), (.02, yy + .035), (-.42 + .05 * abs(i - 1.2), yy - .01)], 6), [.27, .285, .24]), mix(c, s, .05 * i), z + .004, 'concha', .0022, tomba=0, red=.0045,
                omb=.007)
    P.peca(mo.fita(ab([(.54, .02), (.34, .36), (-.02, .50)], 6), [.30, .29, .22]), c, z + .008, 'concha', .0022, tomba=0, red=.0045, omb=.008); return P


def onda_(T, x0, x1, y0, h, n, cor, cor2, z=.003):
    """A band of running waves, each crest its own piece with its curl."""
    e = (x1 - x0) / n; T.peca(caixa(x0, y0 - .02, x1, y0 + h * .34), cor2, z, 'pedra', .0030, tomba=0)
    [T.linha([(x, y0 + h * k_ + .003 * sin(x * 50)) for x in np.linspace(x0, x1, 60)], .0022, mix(cor2, '#ffffff', .30), .3) for k_ in (.08, .20)]
    for i in range(-1, n + 1):
        x = x0 + i * e; cx, cy, r = x + e * .60, y0 + h * .64, h * .33
        sobe = mo.bez((x - e * .30, y0 + h * .16), (x + e * .08, y0 + h * .12), (cx - r * 1.5, cy - r * .1), (cx - r * .72, cy + r * .72), 20)
        P = np.vstack([sobe[:-1], mo.espiral(cx, cy, r * 1.02, r * .18, 3 * pi / 4, -1.45, 50)])
        T.peca(mo.fita(P, lambda t: h * .30 * (.30 + .70 * min(1, t / .30)) * (1 if t < .40 else max(.22, 1 - (t - .40) / .60 * .80))), cor, z + .003, 'concha' if cor in (CONCHA, NACAR) else 'pedra',
                .0030, tomba=0, red=.004, omb=.008)


def babados(L, y0, y1, w0, w1, n, paineis, cores, sag=.022, z=.010, curva_=.78, cordao=True, cx=0.):
    """A flounced skirt from the waist (y0, w0 wide) to the foot (y1, w1): n flounces, each cut in panels, the upper over the lower."""
    W = lambda y: (w0 + (w1 - w0) * np.clip((y0 - y) / (y0 - y1), 0, 1.2) ** curva_) / 2; e = (y0 - y1) / n
    for j in range(n - 1, -1, -1):
        a, b = y0 - j * e + e * .16, y0 - (j + 1) * e; wa, wb = W(min(a, y0)), W(b) * 1.03; S = lambda u, y, w, k=1.: (cx + u * w, y - sag * (1 - u * u) * k * (.4 + .6 * w / (w1 / 2)))
        m = paineis + j // 2
        for i in range(m):
            u0, u1 = -1 + 2 * i / m, -1 + 2 * (i + 1) / m
            q = [S(u0, a, wa)] + [S(u, a, wa) for u in np.linspace(u0, u1, 4)[1:]] + [S(u, b - .003 * sin((u - u0) / (u1 - u0) * pi), wb) for u in np.linspace(u1, u0, 5)]
            c = cores[(i + j * 2) % len(cores)]
            L.peca(q, c, z + (n - j) * .0022, 'lapis' if c in (LAPIS, LAPIS2) else 'concha' if c in (CONCHA, NACAR, CONCHA2) else 'pedra', .0026, tomba=.06, red=.0034, omb=.010)
            for k in (.33, .67): u = u0 + (u1 - u0) * k; L.risca([S(u, a - e * .30, wa + (wb - wa) * .3), S(u, b + e * .10, wb)], [.0006, .0022, .0010], mix(c, FIO, .6), .6)
        if cordao: L.ouro(mo.fita([S(u, b + .002, wb) for u in np.linspace(-1, 1, 40)], .0075), z + (n - j) * .0022 + .003, .0018, tomba=0, red=.003, omb=.004)


def serpe(L, pts, w, cor, cor2, z=.028, barriga=CONCHA2, cab=1., lingua=1, passo=None, olho=FOLHA_OURO):
    """A living serpent along its line, tail first: rings, a back of diamonds, a head with its eye and its tongue."""
    P = ab(pts, 14); n = len(P); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); W = np.interp(s / s[-1], [0, .25, .6, .92, 1], [w * .16, w * .62, w, w * .86, w * .66])
    T_ = np.gradient(P, axis=0); T_ /= np.maximum(np.hypot(*T_.T)[:, None], 1e-9); N = np.stack([-T_[:, 1], T_[:, 0]], 1)
    f = mo.fita(P, W); L.peca(f, cor, z, 'pedra', .0032, tomba=0, red=.006, omb=.014)
    at = lambda u: (np.array([np.interp(u, s, P[:, k]) for k in (0, 1)]), np.array([np.interp(u, s, N[:, k]) for k in (0, 1)]), float(np.interp(u, s, W)))
    with L.dentro(f):
        L.sombra(mo.fita(P - N * W[:, None] * .40, W * .42), mix(cor, '#000000', .6), .6, w * .10); e = passo or w * .62; m = int(s[-1] / e)
        for i in range(m):
            p, v, ww = at((i + .5) * e); t = np.array([v[1], -v[0]])
            L.peca([p - t * e * .44, p + v * ww * .30, p + t * e * .44, p - v * ww * .30], cor2, z + .0008, 'ouro' if cor2 == FOLHA_OURO else 'concha', .0012, tomba=.05, red=.0016, omb=.004)
            L.risca(ab([p + v * ww * .5 - t * e * .1, p + t * e * .52, p - v * ww * .5 - t * e * .1], 5), w * .045, mix(cor, '#000000', .6), .5)
    a = atan2(T_[-1, 1], T_[-1, 0]); H = L.em(P[-1, 0], P[-1, 1], w * 1.25 * cab, a)
    if lingua: H.linha(ab([(.95, -.05), (1.25, -.02), (1.42, .06)], 5), [.06, .05, .03], '#a8281a', .3); H.linha(ab([(1.25, -.02), (1.48, -.12)], 4), [.05, .03], '#a8281a', .3)
    h = cv([(-.18, .30), (.18, .44), (.55, .36), (.92, .12), (1.02, -.06), (.86, -.22), (.45, -.34), (.05, -.36), (-.18, -.28)], 6)
    H.peca(h, mix(cor, '#ffffff', .12), z + .003, 'pedra', .0030, tomba=0, red=.007, omb=.014)
    H.linha(ab([(1.0, -.08), (.70, -.13), (.35, -.10), (.12, -.20)], 6), [.02, .05, .05, .02], mix(cor, '#000000', .75), .7)
    H.forma(bola(.40, .13, .145), BREU, z + .003, .001, .003); H.forma(bola(.405, .135, .110), '#f0b23c', z + .0034, .003, .006); H.linha([(.42, .04), (.41, .23)], .05, BREU)
    H.mancha(bola(.36, .18, .03), '#fffdf0'); H.linha(ab([(.18, .24), (.42, .33), (.62, .22)], 5), [.02, .06, .02], mix(cor, '#000000', .7), .5); H.mancha(bola(.88, .05, .03), BREU); return P


def busto(L, x, y, k, pele, g=0., vira=False, z0=.008):
    """Where a figure's head goes: a place one head high, thin seams."""
    H = L.em(x, y, k, g, vira); H.z0 = L.z0 + z0; H.f = .62; return H


# ------------------------------ the tablets ------------------------------
def senhora():
    """The Lady of the serpents: a ground of shell, the sea at her hem; one arm up, one out, a serpent waking in each hand, the cat on the crown."""
    T = Embutido(BETUME, 31); r = T.rng; fundo_(T, '#fbf0d8', '#d3a26c', (.40, .66), .0245, 'concha')
    [T.peca(_anel(bola(.40, .66, R_ + .009, n=90), .018), FAIANCA, .003, 'pedra', .0030, 0, .004, .008) for R_ in (.330, .455)]
    [T.peca(mo.poe([(-.016, 0), (0, .013), (.016, 0), (0, -.013)], .40 + cos(a) * .392, .66 + sin(a) * .392, a + pi / 2), (CORNAL, LAPIS)[i % 2], .003, 'pedra', .0026, .05) for i,
            a in enumerate(np.arange(40) * pi / 20)]
    onda_(T, -.02, .82, .02, .135, 6, '#fbf4e2', '#2f7f98'); L = T.em(.40, 0, 1); L.f = .85; c, s, sg = PELE['mel']; cab, luz = '#241612', '#6a4630'
    babados(L, .408, .010, .130, .640, 6, 9, (FAIANCA, CORNAL, CONCHA, LAPIS, '#d8952e'), .024, .006)
    # the apron, a netted leaf of shell
    A = cv([(-.092, .395), (-.112, .330), (-.092, .262), (-.045, .215), (0, .202), (.045, .215), (.092, .262), (.112, .330), (.092, .395), (0, .410)], 8)
    L.peca(A, CONCHA, .022, 'concha', .0036, tomba=0, red=.005, omb=.014)
    with L.dentro(A):
        [L.risca([(x - .12, .20), (x + .12, .44)], .0026, '#2f6f92', .7) for x in np.arange(-.24, .25, .032)]
        [L.risca([(x + .12, .20), (x - .12, .44)], .0026, '#2f6f92', .7) for x in np.arange(-.24, .25, .032)]
    L.ouro(_anel(A, .0085), .024, .0018, tomba=0, red=.003, omb=.004)
    # hair behind the shoulders
    for sx in (-1, 1):
        for i in range(4):
            x = sx * (.050 + i * .020)
            L.peca(mo.fita(ab([(x * .9, .72), (x * 1.25, .64), (x * 1.5 + sx * .008, .575), (x * 1.55 - sx * .006, .52), (x * 1.7, .465 + .012 * i)], 10), [.034, .038, .034, .026, .008]), cab,
                    .010 + .0006 * i, 'pedra', .0030, tomba=0, red=.005, omb=.012)
            L.risca(ab([(x * .9, .71), (x * 1.25, .64), (x * 1.5 + sx * .008, .575), (x * 1.55 - sx * .006, .52)], 9), [.001, .004, .001], luz, .7)
    # the arms: hers to our right goes up, the other out; the serpents pass behind the fingers
    E1, H1, E2, H2 = (.208, .468), (.238, .650), (-.222, .480), (-.268, .612)
    membro(L, [(.150, .505), E1, (.226, .560), H1], [.056, .058, .048, .036], c, .016, sombra=s)
    membro(L, [(-.150, .515), E2, (-.252, .545), H2], [.056, .056, .046, .036], c, .016, sombra=s, lado=-1)
    serpe(L, [(.325, .400), (.352, .470), (.318, .545), (.268, .590), (.236, .655), (.206, .730), (.232, .790), (.288, .792), (.318, .752)], .036, '#2f7d62', FOLHA_OURO, .024)
    serpe(L, [(-.180, .388), (-.262, .372), (-.318, .425), (-.300, .515), (-.272, .600), (-.288, .672), (-.250, .712), (-.200, .700), (-.168, .672)], .036, '#2f7d62', FOLHA_OURO, .024)
    punho_(L, H1[0], H1[1] + .008, .056, 'mel', .38, z=.030); punho_(L, H2[0], H2[1] + .006, .056, 'mel', .15, True, z=.030)
    for (x, y), g in (((.224, .545), 1.38), ((-.250, .540), 1.86)): L.ouro(mo.poe([(-.007, -.027), (.007, -.027), (.007, .027), (-.007, .027)], x, y, g), .025, .002, tomba=0)
    # the jacket, closed to the neck and laced; its sleeves
    az, az2 = '#2a5a9c', '#152f5c'
    for sx in (1, -1):
        f = cv([(sx * .070, .588), (sx * .135, .572), (sx * .188, .515), (sx * .205, .452), (sx * .160, .438), (sx * .120, .470), (sx * .080, .500)], 8)
        pano(L, f, az, .018, ([(sx * .10, .56), (sx * .15, .53), (sx * .18, .47)], [(sx * .10, .52), (sx * .14, .49)]), az2)
        L.ouro(mo.fita([(sx * .206, .466), (sx * .156, .447)], .014), .021, .002, tomba=0)
        [L.mancha(mo.poe([(-.006, 0), (0, .009), (.006, 0), (0, -.009)], sx * (.122 + .02 * i), .552 - .024 * i), FOLHA_OURO) for i in range(3)]
    B = cv([(-.075, .592), (0, .578), (.075, .592), (.108, .560), (.098, .500), (.072, .440), (.062, .405), (0, .398), (-.062, .405), (-.072, .440), (-.098, .500), (-.108, .560)], 8)
    pano(L, B, az, .020, ([(-.075, .545), (-.060, .48), (-.05, .42)], [(.075, .545), (.060, .48), (.05, .42)]), az2, .005)
    L.incha(bola(-.046, .505, .034, .034), .007, .016); L.incha(bola(.046, .505, .034, .034), .007, .016)
    F_ = cv([(-.030, .584), (.030, .584), (.026, .50), (.020, .405), (-.020, .405), (-.026, .50)], 6); L.peca(F_, CONCHA, .021, 'concha', .0024, tomba=0, red=.003, omb=.008)
    L.incha(bola(-.03, .505, .03, .03), .004, .012); L.incha(bola(.03, .505, .03, .03), .004, .012)
    for i in range(6): y = .565 - i * .028; L.linha([(-.024, y), (.022, y - .016)], .0042, FOLHA_OURO, .4); L.linha([(.024, y), (-.022, y - .016)], .0042, FOLHA_OURO, .4)
    for sx in (1, -1): L.ouro(mo.fita(ab([(sx * .036, .588), (sx * .031, .50), (sx * .025, .405)], 8), .007), .025, .0015, tomba=0)
    for d, cr in ((.0, LAPIS), (-.020, FOLHA_OURO), (-.038, CORNAL)):
        L.peca(mo.fita(ab([(-.078, .418 + d), (0, .404 + d), (.078, .418 + d)], 9), .022), cr, .028 + abs(d) * .02, 'ouro' if cr == FOLHA_OURO else 'pedra', .0026, tomba=0, red=.006, omb=.010)
    # the head: calm, she has no need to speak
    H = busto(L, .0, .690, .172, 'mel', -.03); q = PELE['mel']
    H.peca(cv([(-.20, -.24), (-.24, -.58), (-.30, -.70), (.26, -.70), (.18, -.56), (.15, -.26)], 7), c, .004, 'concha', .0036, tomba=0, red=.006, omb=.014)
    H.sombra(cv([(-.24, -.25), (-.1, -.5), (.16, -.54), (.2, -.3)], 6), s, .8, .05)
    contas_(H, [(-.29, -.60), (-.02, -.70), (.24, -.60)], .040, (LAPIS, FOLHA_OURO, CORNAL), .012)
    H.peca(cv([(-.05, .58), (-.36, .50), (-.50, .22), (-.50, -.10), (-.40, -.40), (-.28, -.30), (.32, -.05), (.40, .22), (.34, .48), (.16, .58)], 8), cab, .002, 'pedra', .004, tomba=0, red=.006,
            omb=.02)
    rosto(H, 'mel', .97, (.10, .08), .86, .88, (.012, .010, .008, .006), 'reta', .0, .92, .9, '#4a2a14', .92, cab, '#a83a28', .032)
    H.peca(np.vstack([ab([(.355, .10), (.30, .27), (.12, .36), (-.08, .33), (-.24, .20), (-.30, .0), (-.32, -.22)], 8),
            ab([(-.44, -.20), (-.46, .10), (-.36, .40), (-.08, .56), (.22, .53), (.36, .38)], 8)]), cab, .018, 'pedra', .004, tomba=0, red=.006, omb=.02)
    for i in range(7): u = i / 6; cacho(H, np.interp(u, [0, .5, 1], [-.29, -.02, .33]), np.interp(u, [0, .35, .7, 1], [.10, .30, .36, .20]), .062, cab, 1 if i % 2 else -1, .021, i, luz)
    H.peca(mo.fita(ab([(-.42, .32), (-.10, .455), (.16, .465), (.375, .355)], 9), .165), LAPIS, .026, 'lapis', .004, tomba=0, red=.004, omb=.010)
    [H.ouro(mo.fita(ab([(-.42, .32 + d), (-.10, .455 + d), (.16, .465 + d), (.375, .355 + d)], 9), .034), .029, .003, tomba=0, red=.003, omb=.005) for d in (-.085, .085)]
    for i in range(6):
        u = (i + .5) / 6; p = H.p([(np.interp(u, [0, .4, .7, 1], [-.40, -.10, .16, .365]), np.interp(u, [0, .4, .7, 1], [.33, .455, .465, .36]))])[0]
        roseta_(T, p[0], p[1], .0105, 7, z=.040, miolo=CORNAL, fio=.0012)
    E = H.em(-.335, -.10, .10); E.ouro(_anel(bola(0, 0, .8, n=30), .34), .024, .003, tomba=0)
    gato(L.em(.008, .774, .112)); return pronta(T)


def gato(G):
    """The small cat on the crown, awake: gold, its eyes of lapis."""
    G.z0 = .030; G.ouro(mo.fita(ab([(.20, .10), (.46, .06), (.50, .28), (.38, .40)], 8), [.09, .10, .09, .06]), .000, .0026, tomba=0, red=.004, omb=.006)
    G.ouro(cv([(-.24, .0), (-.27, .22), (-.18, .46), (-.06, .60), (.12, .58), (.24, .38), (.30, .14), (.26, .0)], 7), .002, .0028, tomba=0, red=.006, omb=.014)
    [G.ouro(mo.fita(ab([(x, .40), (x - .01, .18), (x - .03, .02)], 6), [.11, .10, .12]), .005, .0022, tomba=0, red=.004, omb=.006) for x in (-.13, .02)]
    G.ouro(np.vstack([ab([(-.27, .70), (-.30, .82), (-.27, 1.02)], 5), ab([(-.13, .92), (.03, .92)], 3), ab([(.17, 1.02), (.20, .82), (.17, .68), (.06, .56), (-.05, .53), (-.17, .57)], 6)]), .008,
            .0028, tomba=0, red=.006, omb=.012)
    for x in (-.155, .055):
        G.peca(cv([(x - .062, .765), (x, .800), (x + .062, .765), (x, .735)], 4), LAPIS, .013, 'pedra', .0014, tomba=0, red=.001, omb=.002); G.mancha(bola(x - .01, .775, .014), '#fffdf0')
    G.linha([(-.08, .69), (-.05, .665), (-.02, .69)], .024, BREU); [G.linha([(-.05 + a * .05, .645), (-.05 + a * .20, .66 + d)], .010, '#6b4a1c') for a in (-1, 1) for d in (-.03, .02)]
    G.linha(ab([(-.17, .48), (-.04, .43), (.13, .47)], 5), .045, CORNAL, .3)


def pluma(L, a, b, w, cor, z, ponta=None, curva_=.10, mat='pedra'):
    """One long feather from a to b, its shaft and its barbs cut in it."""
    a, b = np.array(a, float), np.array(b, float); d = b - a; n = np.array([-d[1], d[0]]); P = ab([a, a + d * .5 + n * curva_, b], 10)
    f = mo.fita(P, lambda t: w * (.45 + .55 * min(1, t * 2.4)) * max(0, 1 - max(0, (t - .84) / .16) ** 2) ** .5 + w * .03, (0, 0)); L.peca(f, cor, z, mat, .0028, tomba=.05, red=.0040, omb=.008)
    if ponta:
        with L.dentro(f): L.sombra(mo.fita(P[int(len(P) * .70):], w * 1.2), ponta, .95, w * .10)
    L.risca(P[1:-2], [w * .08, w * .12, w * .04], mix(cor, '#000000', .55), .8); u = np.gradient(P, axis=0); u /= np.hypot(*u.T)[:, None]; v = np.stack([-u[:, 1], u[:, 0]], 1)
    for i in range(3, len(P) - 3, 2):
        for s_ in (-1, 1): L.risca([P[i], P[i] + v[i] * s_ * w * .36 + u[i] * w * .42], w * .035, mix(cor, '#000000', .5), .5)


def asa_(L, O, C, P_, a0, a1, comp, cores, n=11, w=.034, z=.006, ponta=None, cob=None):
    """A wing in plates: the arm from the shoulder O by the bend C to the wrist P_; the long feathers fan from angle a0 (near) to a1 (far)."""
    B = ab([O, C, P_], 14); at = lambda t: np.array([np.interp(t, np.linspace(0, 1, len(B)), B[:, k]) for k in (0, 1)])
    for fila, (k, m, wd, dz, cs) in enumerate(((1., n, w, 0, cores), (.60, n, w * .95, .0035, cob or cores[::-1]), (.33, n + 2, w * .86, .0070, cores))):
        for i in range(m - 1, -1, -1):
            t = (i + .4) / m; q = at(t); g = a0 + (a1 - a0) * t ** .9; l = np.interp(t, [0, .5, .9, 1], [comp[0], comp[1], comp[2], comp[2] * .85]) * k
            pluma(L, q, q + np.array([cos(g), sin(g)]) * l, wd, cs[i % len(cs)], z + dz + (m - i) * .00022, ponta if fila == 0 else None, .06 if a1 > a0 else -.06)
    f = mo.fita(B, [w * 1.7, w * 1.5, w * .8]); L.peca(f, cores[0], z + .0115, 'pedra', .0032, tomba=0, red=.006, omb=.014); escamas_c(L, B, w * 1.5, w * .42, mix(cores[0], '#000000', .55))


def escamas_c(L, B, larg, passo, cor):
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(B, axis=0).T))]); d = np.gradient(B, axis=0); n = max(2, int(s[-1] / passo)); m = max(1, int(larg / passo / 2.2))
    for i in range(n):
        u = (i + .5) / n * s[-1]; c = np.array([np.interp(u, s, B[:, k]) for k in (0, 1)]); t = atan2(np.interp(u, s, d[:, 1]), np.interp(u, s, d[:, 0]))
        for j in range(-m, m + 1):
            o = c + np.array([-sin(t), cos(t)]) * (j + .5 * (i % 2)) * passo; q = np.linspace(-1.3, 1.3, 7) + t
            L.risca(np.stack([o[0] + np.cos(q) * passo * .5, o[1] + np.sin(q) * passo * .5], 1), passo * .13, cor, .6)


def garra(L, x, y, k, g, cor, unha='#e9c26a', vira=False, z=.026, dedos=4, abre=.95):
    """A clawed hand or foot, its fingers spread: one long, seen from its back."""
    G = L.em(x, y, k, g, vira); G.z0 += z
    for i in range(dedos):
        a = (i - (dedos - 1) / 2) / max(1, dedos - 1) * 2 * abre; b = np.array([cos(a), sin(a) * .9]); P = ab([b * .20, b * .62 + [0, .08], b * .98 + [.04, .02]], 7)
        G.peca(mo.fita(P, [.30, .25, .22]), cor, .001, 'pedra', .0024, tomba=0, red=.004, omb=.007); u = P[-1] - P[-3]; u /= hypot(*u); v = np.array([-u[1], u[0]])
        G.peca(cv([P[-1] + v * .10, P[-1] + u * .22 + v * .10, P[-1] + u * .46 - v * .10, P[-1] + u * .15 - v * .10], 5), unha, .003, 'ouro' if unha == FOLHA_OURO else 'concha', .0022, tomba=0,
                red=.003, omb=.004)
    G.peca(cv([(-.34, .26), (.10, .40), (.40, .20), (.40, -.22), (.10, -.38), (-.34, -.26)], 6), cor, .003, 'pedra', .0026, tomba=0, red=.005, omb=.010)


def pazuzu():
    """Pazuzu inside his amulet: he blows, and the fever flees in red spirals. The ugliest of the winds, on the good side."""
    T = Embutido('#2a1c12', 32); r = T.rng; L = T.em(0, 0, 1); esc, claro, fio = '#33504d', '#5d8078', '#101a19'
    # the plaque: an arch rimmed with gold, hung by its ring; its ground a sick yellow
    for i in range(40): x, y = r.uniform(0, .8), r.uniform(.70, .9); T.mancha(bola(x, y, r.uniform(.01, .03)), '#3a281a', .4)
    arco = lambda e: np.vstack([[(.045 + e, -.1)], [(.40 - cos(a) * (.355 - e), .575 + sin(a) * (.285 - e)) for a in np.linspace(0, pi, 40)], [(.755 - e, -.1)]])
    T.peca(arco(0), FOLHA_OURO, .003, 'ouro', .004, 0, .005, .008); T.forma(arco(.012), BETUME, .001, 0, .004)
    with T.dentro(arco(.014)):
        tesselas(T, 0, -.02, .8, .9, .0235, '#b3a94f', .001, (.36, .55), mat='pedra', troca=lambda x,
                y: (mix('#d6c866', '#5a672e', float(np.clip((hypot(x - .42, y - .46) - .18) / .36 + r.normal(0, .10), 0, 1))), 'pedra'))
    losangos(T, arco(.030)[1:-1], .030, .017, (CONCHA, LAPIS), .004)
    T.ouro(_anel(bola(.40, .888, .030), .014), .006, linha=(.003, BETUME))
    # four wings: the far pair, the near pair
    pt = '#e8dcbc'; c1 = ['#2f7f86', '#24506f']; c2 = ['#a5432a', '#c77a3a']
    asa_(L, (.395, .520), (.475, .640), (.560, .735), -.15, .95, (.13, .17, .19), c1, 9, .034, .005, pt, c2)
    asa_(L, (.385, .400), (.480, .375), (.560, .300), -1.75, -.55, (.15, .18, .19), c1, 9, .034, .005, pt, c2)
    asa_(L, (.285, .520), (.190, .655), (.130, .690), pi + .55, pi - .55, (.12, .15, .14), c1, 10, .036, .008, pt, c2)
    asa_(L, (.290, .400), (.185, .385), (.110, .300), pi + 1.60, pi + .65, (.16, .19, .17), c1, 10, .036, .008, pt, c2)
    # the legs of a bird of prey, the feet on the rim's foot
    for x, dx, z in ((.385, .075, .010), (.290, -.050, .013)):
        J = (x + dx * .4, .150); L.peca(mo.fita(ab([J, (x + dx * .62, .085), (x + dx * .70, .055)], 6), [.034, .028, .030]), '#d09a3c', z, 'pedra', .003, tomba=0, red=.005, omb=.008)
        [L.risca([(x + dx * .55 - .013, .066 + .018 * i), (x + dx * .55 + .017, .070 + .018 * i)], .0024, '#6b4214') for i in range(4)]
        garra(L, x + dx * .74, .052, .050, -.25 if dx > 0 else pi + .25, '#d09a3c', BREU, dx < 0, z, 3, .7)
        for q in range(9, -1, -1):
            t = q / 9; o = np.array([x + dx * .4 * t, .285 - .125 * t])
            [pluma(L, o + [e * (.030 - .012 * t), .0], o + [e * (.036 - .014 * t), -.052], .022, esc if (q + e) % 2 else claro, z + .003 + (9 - q) * .0003, None, 0) for e in (-1, 0, 1)]
    # the far arm hangs crooked, the trunk of a lean dog, the fringed kilt
    membro(L, [(.262, .500), (.176, .452), (.205, .345)], [.050, .042, .030], esc, .018, 'pedra', .0034, fio, .004); garra(L, .211, .325, .050, -1.35, esc, FOLHA_OURO, True, .018, 4, .8)
    B = cv([(.265, .560), (.345, .575), (.425, .545), (.440, .485), (.412, .420), (.392, .355), (.400, .300), (.268, .300), (.272, .360), (.258, .430), (.240, .500)], 8)
    L.peca(B, esc, .017, 'pedra', .0044, tomba=0, red=.010, omb=.035)
    with L.dentro(B): L.sombra(cv([(.23, .56), (.27, .50), (.285, .40), (.28, .30), (.2, .3), (.2, .55)], 6), fio, .6, .018); L.sombra(bola(.36, .50, .04, .035), claro, .55, .02)
    for i in range(6):
        y = .468 - i * .021; q = ab([(.292 + .003 * i, y + .012), (.345, y - .010), (.408 - .004 * i, y + .014)], 7); L.risca(q, [.001, .0044, .001], fio, .9)
        L.incha(mo.fita(q + [0, .009], .008), .0045, .004)
    L.incha(bola(.310, .515, .030, .024), .007, .012); L.incha(bola(.382, .512, .030, .024), .007, .012); L.risca(ab([(.346, .545), (.344, .48), (.342, .33)], 6), [.001, .003, .001], fio, .8)
    K = cv([(.255, .325), (.335, .310), (.412, .325), (.440, .205), (.345, .185), (.235, .210)], 6); L.peca(K, '#d9c08a', .020, 'pedra', .0034, tomba=0, red=.005, omb=.012)
    [L.peca(mo.fita(ab([(x, .238), (x + (x - .34) * .12, .200), (x + (x - .34) * .20, .168 - .006 * (i % 2))], 5), [.013, .014, .006]), CONCHA if i % 2 else '#b98a4a', .023, 'concha', .0022,
            tomba=.05, red=.003, omb=.005) for i, x in enumerate(np.linspace(.250, .428, 14))]
    contas_(L, [(.254, .322), (.335, .306), (.414, .322)], .0085, (CORNAL, FOLHA_OURO, LAPIS), .024)
    L.peca(mo.fita(ab([(.246, .250), (.34, .230), (.430, .250)], 8), .016), CORNAL, .0225, 'pedra', .0024, tomba=0)
    # the near arm: the open claw that says no further
    membro(L, [(.405, .520), (.470, .425), (.555, .455)], [.056, .046, .030], esc, .021, 'pedra', .0036, fio, .004); garra(L, .578, .466, .062, .42, esc, FOLHA_OURO, False, .022, 4, .85)
    [L.ouro(mo.poe([(-.006, -.021), (.006, -.021), (.006, .021), (-.006, .021)], .528 + .014 * i, .444 + .006 * i, .3), .025, .002, tomba=0) for i in (0, 1)]
    # the head
    H = L.em(.345, .650, .235, .04); H.f = .9; H.z0 = .016
    for x, g, l in ((-.18, .52, .40), (.10, .12, .42)):
        q = mo.poe(ab([(0, 0), (.05, l * .5), (-.10, l)], 8), x, .34, g); H.peca(mo.fita(q, [.15, .11, .03]), '#d9c08a', .003, 'concha', .0032, tomba=0, red=.007, omb=.012)
        [H.risca([q[i] + [-.07, -.01], q[i] + [.07, .015]], .014, '#5b4220') for i in range(2, 14, 2)]
    H.peca(cv([(.08, -.12), (.24, -.21), (.42, -.23), (.55, -.17), (.62, -.24), (.52, -.37), (.26, -.44), (.02, -.44), (-.10, -.30)], 7), esc, .000, 'pedra', .0034, tomba=0, red=.007, omb=.016)
    H.forma(cv([(.10, -.08), (.30, -.04), (.62, -.02), (.56, -.19), (.42, -.22), (.22, -.20)], 5), '#7c1d12', .0035, .001, .004)
    H.peca(cv([(.20, -.16), (.42, -.13), (.60, -.10), (.70, -.13), (.56, -.18), (.36, -.21)], 5), '#c8553c', .004, 'pedra', .0018, tomba=0)
    for x, l in ((.52, .13), (.44, .07), (.36, .06), (.28, .05)): H.peca([(x - .030, -.225), (x + .004, -.225 + l), (x + .030, -.220)], CONCHA, .0055, 'concha', .0016, tomba=0, red=.002, omb=.004)
    for i in range(6):
        x = .30 - i * .072
        H.peca(mo.fita(ab([(x + .03, -.40), (x, -.52), (x + .05, -.64 + .02 * (i % 2)), (x + .01, -.72 + .03 * i)], 7), [.09, .08, .05, .012]), claro if i % 2 else esc, .0015 + .0004 * i, 'pedra',
                .0024, tomba=0, red=.004, omb=.007)
    for i in range(8):
        t = i / 7; a = 1.95 + 2.05 * t; o = np.array([-.16, .02]) + np.array([cos(a), sin(a)]) * [.30, .36]
        pluma(H, o, o + np.array([cos(a + .25), sin(a + .25) - .25]) * (.34 - .10 * abs(t - .4)), .15, ('#a5432a', '#c77a3a')[i % 2], .0045 + .0003 * i, None, .12)
    C = cv([(-.40, -.42), (-.42, .0), (-.34, .28), (-.12, .44), (.08, .40), (.20, .33), (.28, .24), (.40, .20), (.58, .22), (.70, .17), (.745, .06), (.66, -.02), (.50, -.05), (.34, -.075),
            (.20, -.10), (.10, -.18), (.04, -.36), (-.16, -.50)], 8)
    H.peca(C, esc, .008, 'pedra', .0044, tomba=0, red=.010, omb=.030)
    with H.dentro(C):
        H.sombra(cv([(-.5, .1), (-.3, .0), (-.1, -.25), (.1, -.3), (.0, -.6), (-.6, -.6)], 6), fio, .6, .07); H.sombra(bola(.50, .13, .12, .05), claro, .6, .04)
        H.sombra(bola(.0, .30, .14, .07), claro, .45, .05)
    H.incha(mo.fita(ab([(-.08, .22), (.10, .29), (.26, .17)], 6), [.05, .11, .07]), .009, .018); H.incha(bola(.02, -.06, .14, .10), .007, .035); H.incha(bola(.64, .13, .05, .05), .006, .014)
    [H.risca(ab([(.32 + .07 * i, .19), (.345 + .07 * i, .11), (.325 + .07 * i, .02)], 5), [.004, .018, .004], fio, .9) for i in range(4)]
    for x, l in ((.62, .15), (.54, .07), (.46, .065), (.38, .06), (.30, .05)):
        H.peca([(x - .034, -.030), (x + .030, -.030), (x + .006, -.03 - l)], CONCHA, .012, 'concha', .0018, tomba=0, red=.002, omb=.004)
    H.risca(ab([(.70, -.03), (.50, -.055), (.32, -.080), (.18, -.11), (.10, -.20)], 7), [.008, .018, .018, .010], fio, .8); H.forma(bola(.69, .09, .030, .020, .5), fio, .010, 0, .003)
    H.peca(bola(.115, .135, .120, .098, -.15), OLHO, .013, 'concha', .0028, tomba=0, red=.006, omb=.014); H.forma(bola(.140, .130, .068), ('#ffd36a', '#c4531a', (.14, .14), .07), .0165, .003, .010)
    H.forma(bola(.152, .128, .030), BREU, .017, .001, .003); H.mancha(bola(.128, .155, .016), '#fffdf0')
    H.peca(cv([(-.10, .20), (.04, .275), (.20, .24), (.295, .155), (.28, .215), (.16, .325), (.0, .345), (-.10, .29)], 6), claro, .017, 'pedra', .0028, tomba=0, red=.007, omb=.010)
    H.peca(cv([(-.20, .10), (-.34, .20), (-.46, .12), (-.40, -.06), (-.24, -.08)], 6), claro, .014, 'pedra', .0030, tomba=0, red=.005, omb=.010)
    H.sombra(cv([(-.24, .06), (-.34, .12), (-.38, .06), (-.30, -.02)], 6), fio, .8, .02)
    # his breath in ropes of shell, and the fever: red spirals with frightened eyes
    for P, w in (([(.515, .625), (.585, .642), (.640, .602), (.690, .612)], .024), ([(.515, .610), (.580, .606), (.625, .560), (.690, .556)], .028),
            ([(.510, .596), (.560, .575), (.590, .520), (.645, .500)], .022)):
        q = ab(P, 12); e = q[-1]
        L.peca(mo.fita(np.vstack([q[:-1], mo.espiral(e[0] + .002, e[1] - .024, .024, .006, pi / 2, -1.2, 36)]), [w * .3, w * .8, w, w * .8, w * .6, w * .4]), NACAR, .026, 'concha', .0026, tomba=0,
                red=.005, omb=.009)
    for x, y, R, g in ((.655, .385, .056, .3), (.690, .262, .046, 2.), (.600, .185, .042, 1.), (.690, .135, .038, 0.), (.615, .075, .030, 2.6)):
        P = mo.espiral(x, y, R, R * .16, g, 1.7, 60)
        q = np.vstack([ab([P[0] + np.array([cos(g + 1.2), sin(g + 1.2)]) * -R * .9, P[0] + np.array([cos(g + 1.5), sin(g + 1.5)]) * -R * .4, P[0]], 6)[:-1], P])
        L.peca(mo.fita(q, [R * .06, R * .38, R * .34, R * .30, R * .22]), '#c2341a', .022, 'pedra', .0028, tomba=0, red=.005, omb=.008)
        [(L.forma(bola(x + d * R * .26, y + R * .08, R * .20, n=14), OLHO, .028, .001, .003, linha=(.0016, BETUME)),
                L.mancha(bola(x + d * R * .26 + R * .07, y + R * .06, R * .09, n=10), BREU)) for d in (-1, 1)]
    return pronta(T)


def pedra_(L, a, cor, z, seed=0, fio=.0034):
    """A block of cliff: its upper edge lit, its bands."""
    r = np.random.default_rng(seed); p = L.peca(a, cor, z, 'pedra', fio, tomba=.05, red=.008, omb=.020); b = mo.via(L.p(a), True).getBounds()
    return p


def talo():
    """Talos on his cliff: a ship too near, a rock over his head, one vein of fire from the neck to the heel."""
    T = Embutido(BETUME, 33); r = T.rng; L = T.em(0, 0, 1); bz, b2 = '#eba75c', '#4a2810'
    ceu = lambda x, y: (mix('#f0d9ae', '#5fa3ad', float(np.clip((y - .30) / .46 + r.normal(0, .08), 0, 1))), 'pedra'); tesselas(T, 0, .27, .8, .9, .026, '#7fb3b5', .0, None, mat='pedra', troca=ceu)
    for j, (y, c) in enumerate(((.262, '#3b93a5'), (.205, '#2b7c9b'), (.142, '#22618f'), (.070, '#1c4c80'), (.0, '#173c6b'))):
        onda_(T, -.05 + .04 * (j % 2), .85, y, .082 + .004 * j, 8 - j, mix('#f4ead6', c, .05 + .05 * j), c, .003 + j * .0016)
    # the ship: a curled hull, a square sail, small men who have just looked up
    N = T.em(.635, .185, .20, -.13); N.z0 = .012; N.f = .8
    N.peca(cv([(-.62, .42), (-.54, .16), (-.36, .0), (.0, -.05), (.36, .0), (.56, .18), (.66, .46), (.56, .30), (.36, .16), (.0, .11), (-.36, .16), (-.52, .28)], 7), '#7a4422', .004, 'pedra', .0030,
            tomba=0, red=.006, omb=.010)
    N.peca(mo.fita(ab([(-.46, .10), (.0, .03), (.46, .11)], 7), .055), LAPIS, .008, 'pedra', .002, tomba=0)
    [N.mancha(bola(x, .035 + .24 * x * x, .017), FOLHA_OURO) for x in np.linspace(-.38, .38, 8)]
    N.peca(mo.fita([(.02, .08), (.0, 1.0)], .040), '#6b3f20', .002, 'pedra', .002, tomba=0)
    N.peca(cv([(-.36, .94), (.36, .98), (.40, .66), (.34, .36), (-.32, .30), (-.30, .62)], 6), CONCHA, .005, 'concha', .0030, tomba=0, red=.007, omb=.03)
    [N.peca(q, CORNAL, .007, 'pedra', .0016, tomba=0) for q in ([(-.345, .84), (.375, .875), (.395, .745), (-.325, .71)], [(-.305, .56), (.385, .60), (.365, .47), (-.31, .43)])]
    for i, x in enumerate((-.34, -.20, .22, .36)):
        N.peca(bola(x, .235 + .02 * (i % 2), .048), PELE[('mel', 'morena', 'escura', 'mel')[i]][0], .008, 'concha', .0016, tomba=0, red=.003, omb=.005)
        N.peca(cv([(x - .06, .19), (x + .06, .19), (x + .05, .09), (x - .05, .09)], 4), (CONCHA, CORNAL, FAIANCA, CONCHA)[i], .007, 'concha', .0016, tomba=0)
        N.linha(ab([(x + .03, .17), (x + .08, .25), (x + .03, .33)], 5), .024, PELE['mel'][0], .2)
    # the cliff
    for i, (a, c) in enumerate((([(-.05, .20), (.10, .235), (.30, .225), (.47, .205), (.545, .150), (.52, .06), (.56, -.05), (-.05, -.05)], '#8a5a3a'),
            ([(-.05, .20), (.05, .228), (.16, .222), (.20, .14), (.13, .07), (-.05, .09)], '#c79a62'), ([(.18, .222), (.33, .222), (.40, .150), (.33, .085), (.215, .120)], '#b07a4c'),
            ([(.35, .215), (.47, .203), (.535, .148), (.47, .095), (.415, .135)], '#d3ab74'), ([(.13, .060), (.21, .110), (.32, .075), (.30, .01), (.20, -.05), (.06, -.05)], '#c2905c'),
            ([(.34, .072), (.46, .085), (.51, .05), (.545, -.05), (.32, -.05)], '#9a6840'), ([(-.05, .08), (.11, .062), (.04, -.05), (-.05, -.05)], '#a8744a'))):
        pedra_(L, cv(a, 5), c, .012 + .002 * (i > 0), i)
    for x, y, h in ((.045, .222, .05), (.09, .226, .035), (.505, .172, .035)):
        [L.peca(mo.fita(ab([(x, y - .006), (x + d * .3, y + h * .6), (x + d, y + h)], 6), [.008, .009, .002]), MALAQ, .017, 'pedra', .0018, tomba=0) for d in (-.018, .0, .016)]
    MB = 'bronze'; cx = .315
    reb = lambda P: [L.peca(bola(x, y, .0055, n=14), '#f0c08a', .034, MB, .0016, tomba=0, red=.004, omb=.0055) for x, y in P]
    def placa(a, z, k=0., **q): L.peca(a, mix(bz, b2, k), z, MB, .0038, tomba=.03, red=q.pop('red', .009), omb=q.pop('omb', .022), **q)
    # the far leg, the near leg
    placa(cv([(.330, .400), (.405, .395), (.432, .330), (.430, .300), (.375, .295), (.352, .330)], 7), .018, .16)
    placa(cv([(.374, .290), (.432, .297), (.450, .255), (.440, .212), (.398, .212), (.380, .250)], 7), .017, .12)
    placa(cv([(.392, .222), (.440, .222), (.500, .205), (.508, .186), (.394, .186)], 5), .021, .1)
    placa(cv([(.215, .400), (.318, .400), (.300, .335), (.262, .290), (.196, .296), (.196, .345)], 7), .021)
    placa(cv([(.196, .290), (.262, .284), (.262, .250), (.238, .205), (.190, .205), (.178, .250)], 7), .022); placa(cv([(.186, .218), (.240, .216), (.300, .198), (.306, .178), (.180, .178)], 5), .025)
    placa(bola(.230, .293, .030, .023), .026, .0, red=.007); placa(bola(.404, .297, .027, .021), .023, .1, red=.007)
    # the kilt of strips, the belly's bands, the chest
    for i, x in enumerate(np.linspace(-.105, .105, 8)):
        placa(cv([(cx + x * .82 - .013, .432), (cx + x * .82 + .013, .432), (cx + x * 1.08 + .016, .352 + .20 * abs(x)), (cx + x * 1.08, .342 + .20 * abs(x)),
                (cx + x * 1.08 - .016, .352 + .20 * abs(x))], 4), .027 + .0004 * i, .10 * (i % 2), red=.005, omb=.010)
    for j in range(3):
        y = .418 + j * .027
        placa(np.vstack([ab([(cx - .080 - .004 * j, y + .004), (cx, y - .008), (cx + .080 + .004 * j, y + .004)], 6),
                ab([(cx + .084 + .004 * j, y + .030), (cx, y + .020), (cx - .084 - .004 * j, y + .030)], 6)]), .028 + .001 * j, .06 * j, red=.005, omb=.010)
    P_ = cv([(cx - .085, .492), (cx, .482), (cx + .085, .492), (cx + .122, .560), (cx + .118, .615), (cx + .060, .632), (cx - .060, .632), (cx - .118, .615), (cx - .122, .560)], 8)
    placa(P_, .030, red=.011, omb=.035); L.incha(bola(cx - .052, .565, .044, .036), .008, .018); L.incha(bola(cx + .052, .565, .044, .036), .008, .018)
    L.risca(ab([(cx, .625), (cx, .55), (cx, .49)], 6), [.002, .004, .002], b2)
    # arms up, the great rock over them
    R_ = cv([(.205, .810), (.230, .755), (.330, .742), (.430, .745), (.520, .752), (.560, .805), (.545, .870), (.470, .925), (.330, .930), (.240, .880)], 8)
    L.peca(R_, '#a39a8c', .016, 'pedra', .005, tomba=0, red=.016, omb=.06)
    [L.peca(cv(a, 5), c, .024, 'pedra', .0032, tomba=.09, red=.006, omb=.016) for a, c in (([(.232, .805), (.262, .755), (.332, .745), (.345, .805), (.290, .850)], '#b9ae9a'),
            ([(.345, .745), (.430, .752), (.455, .815), (.400, .850), (.355, .815)], '#8d8478'), ([(.445, .755), (.505, .762), (.550, .808), (.535, .855), (.470, .825)], '#c4b8a2'),
            ([(.300, .860), (.395, .860), (.465, .840), (.525, .872), (.470, .915), (.330, .920)], '#9a9082'))]
    for sx, S, C, M_ in ((-1, (.215, .592), (.140, .664), (.222, .762)), (1, (.418, .592), (.520, .650), (.505, .757))):
        placa(mo.fita(ab([S, (S[0] * .45 + C[0] * .55 + sx * .006, S[1] * .45 + C[1] * .55 - .008), C], 8), [.066, .062, .050]), .032, red=.010, omb=.025)
        placa(mo.fita(ab([C, (C[0] * .5 + M_[0] * .5 + sx * .010, C[1] * .5 + M_[1] * .5), M_], 8), [.050, .056, .040]), .033, red=.009, omb=.022); placa(bola(*C, .031), .036, red=.007, omb=.016)
        placa(bola(S[0], S[1] + .004, .046, .040), .036, red=.011, omb=.03); reb([(S[0] + cos(a) * .033, S[1] + .004 + sin(a) * .028) for a in np.arange(6) * pi / 3 + .3])
        for i in range(4):
            x = M_[0] + sx * (.030 - .021 * i)
            placa(mo.fita(ab([(x, M_[1] - .006), (x + sx * .004, M_[1] + .020), (x - sx * .002, M_[1] + .042)], 5), [.021, .021, .016]), .036 - .0003 * i, .05 * i, red=.005, omb=.008)
        placa(mo.fita([(M_[0] - .036, M_[1] - .010), (M_[0] + .036, M_[1] - .008)], .034), .037, red=.006, omb=.012)
    reb([(cx + s_ * (.100 - .004 * i), .520 + .030 * i) for s_ in (-1, 1) for i in range(3)] + [(cx + x, .432 + .10 * abs(x)) for x in (-.07, -.035, .0, .035, .07)] + [(.196, .325), (.200, .360),
            (.290, .335), (.192, .262), (.250, .258)])
    # the vein, from the neck to the heel: it glows
    V = ab([(cx + .010, .628), (cx + .040, .585), (cx - .010, .520), (cx - .020, .455), (cx - .050, .400), (cx - .070, .340), (cx - .098, .290), (cx - .092, .240), (cx - .110, .192)], 12)
    L.sombra(mo.fita(V, .040), '#ff7a1a', .55, .014); L.peca(mo.fita(V, .0150), '#e8431a', .040, 'pedra', .0024, tomba=0, red=.005, omb=.008, tom=0); L.linha(V, .0055, '#ffd98a')
    L.ouro(bola(V[-1, 0], V[-1, 1], .013), .044, .0024, tomba=0, red=.005, omb=.010); L.ouro(bola(V[0, 0], V[0, 1], .010), .044, .0024, tomba=0)
    # the head: a mask of bronze, brow heavy, the eyes two lamps
    placa(mo.fita([(cx, .625), (cx + .004, .665)], .070), .030, .25); H = L.em(cx + .012, .706, .200, -.06); H.z0 = .018
    H.peca(cv([(.33, .17), (.315, .05), (.335, -.08), (.30, -.25), (.25, -.42), (.12, -.52), (-.06, -.50), (-.23, -.34), (-.32, -.12), (-.35, .16), (-.28, .42), (-.05, .54), (.18, .48), (.31, .34)],
            8), bz, .022, MB, .0040, tomba=0, red=.010, omb=.03)
    H.incha(mo.fita([(.10, .14), (.17, -.10)], [.07, .11]), .010, .014); H.incha(bola(-.12, -.10, .10, .08), .007, .025); H.incha(bola(.26, -.10, .05, .07), .006, .02)
    H.incha(bola(.09, -.42, .10, .06), .006, .02)
    for a, x in (((-.19, .015, .120, .058), 0), ((.165, .025, .085, .054), 0)):
        q = [(a[0] - .02, a[1] - .01), (a[0] + a[2] * .5, a[1] + a[3]), (a[0] + a[2] * 1.7, a[1] - .005), (a[0] + a[2] * .8, a[1] - a[3] * .9)]; H.forma(cv(q, 5), BREU, .024, 0, .003)
        H.sombra(bola(a[0] + a[2] * .85, a[1], .062), '#ff6a1a', .75, .018)
        H.forma(bola(a[0] + a[2] * .85, a[1] + .002, .036, .040), ('#fffbe0', '#ff9a24', (a[0] + a[2] * .85, a[1]), .036), .026, .003, .006)
    H.peca(np.vstack([ab([(-.27, .06), (-.10, .15), (.06, .085), (.115, .06), (.17, .09), (.25, .14), (.33, .09)], 6), ab([(.34, .19), (.20, .235), (.10, .19), (-.10, .25), (-.30, .16)], 6)]),
            mix(bz, '#ffffff', .15), .027, MB, .0026, tomba=0, red=.006, omb=.008)
    H.risca(ab([(.17, .06), (.215, -.08), (.20, -.13), (.12, -.145), (.06, -.12)], 7), [.006, .016, .016, .006], b2); H.risca([(-.03, -.27), (.11, -.262), (.235, -.27)], [.012, .026, .012], b2)
    [H.risca([(x, -.23), (x, -.30)], .010, b2) for x in (.02, .07, .12, .17)]
    H.peca(np.vstack([ab([(-.36, .14), (-.20, .24), (.05, .255), (.33, .21)], 6), ab([(.33, .33), (.05, .40), (-.20, .38), (-.35, .30)], 6)]), mix(bz, b2, .2), .0275, MB, .0028, tomba=0, red=.006,
            omb=.010)
    [H.peca(cv([(-.33, .18 - .11 * i), (-.50, .16 - .12 * i), (-.56, .02 - .13 * i), (-.46, .0 - .12 * i), (-.30, .06 - .11 * i)], 5), CORNAL, .019 - .0004 * i, 'pedra', .0030, tomba=0, red=.006,
            omb=.012) for i in range(4)]
    return pronta(T)


def espiga(L, x, y, H, g=0., cor='#e9b944', z=.020, cai=.35, n=8, k=1.):
    """An ear of barley on its stalk: grains two by two, their long beards."""
    t = np.linspace(0, 1, 16); a = pi / 2 + g - cai * t ** 2
    P = np.stack([x + np.concatenate([[0], np.cumsum(np.cos(a[1:]))]) * H / 15, y + np.concatenate([[0], np.cumsum(np.sin(a[1:]))]) * H / 15], 1)
    L.peca(mo.fita(P, [.0065 * k, .005 * k]), mix(cor, '#6d7a34', .55), z, 'pedra', .0016, tomba=0, red=.002, omb=.003); at = lambda u: np.array([np.interp(u, t, P[:, j]) for j in (0, 1)])
    e = .42 / n; w = H * e * .62 * (k + 1) / 2
    for i in range(n):
        u = .58 + i * e; o = at(u); d = at(min(1, u + .05)) - at(u - .05); b = atan2(d[1], d[0])
        for s_ in (-1, 1):
            L.linha(ab([o, o + np.array([cos(b + s_ * .25), sin(b + s_ * .25)]) * H * .15, o + np.array([cos(b + s_ * .16), sin(b + s_ * .16)]) * H * .29], 5), [.0018 * k, .0008 * k],
                    mix(cor, '#ffffff', .35))
        for s_ in (-1, 1):
            L.peca(mo.poe(cv([(-.2, 0), (.25, .42), (1.0, .38), (1.45, .05), (.9, -.18), (.2, -.2)], 4), o[0], o[1], b + s_ * .42, w * 1.05, s_ < 0), mix(cor, '#a8641c', .28 * (i % 2)),
                    z + .002 + .0003 * i, 'pedra', .0018, tomba=.08, red=.0036, omb=.005)
    return P


def cordeiro(L, x, y, k, vira=False, g=0., la='#efe4cc', z=.0, boca=0.):
    """A lamb's head and neck, wool in curls, looking to +x."""
    K = L.em(x, y, k, g, vira); K.z0 += z; r = np.random.default_rng(3); pele, esc = '#d8c3a0', '#7a5a3c'
    K.peca(cv([(-.05, .20), (-.26, .30), (-.48, .20), (-.50, .06), (-.30, .02), (-.08, .06)], 6), pele, .004, 'concha', .0026, tomba=0, red=.004, omb=.008)
    K.sombra(cv([(-.16, .18), (-.32, .22), (-.42, .14), (-.26, .09)], 6), '#c9705a', .5, .03)
    h = cv([(-.18, .30), (.06, .36), (.26, .26), (.50, .02), (.62, -.12), (.64, -.24), (.52, -.32), (.30, -.28), (.02, -.22), (-.20, -.10)], 7)
    K.peca(h, pele, .006, 'concha', .0030, tomba=0, red=.007, omb=.022); K.incha(mo.fita([(.10, .18), (.52, -.16)], [.08, .10]), .004, .02)
    with K.dentro(h): K.sombra(cv([(-.2, -.1), (.2, -.22), (.5, -.3), (.3, -.5), (-.3, -.3)], 5), esc, .5, .04); K.sombra(bola(.58, -.18, .07, .07), '#c98a7a', .6, .03)
    K.forma(bola(.14, .10, .072, .060, -.4), BREU, .009, .002, .004); K.mancha(bola(.12, .125, .022), '#fffdf2'); K.mancha(bola(.165, .080, .012), '#e8b070')
    K.linha(ab([(.05, .11), (.12, .175), (.22, .13)], 5), [.01, .026, .01], esc); K.linha(ab([(.60, -.13), (.565, -.175), (.60, -.20)], 5), .022, esc)
    K.linha(ab([(.62, -.26), (.50, -.245), (.38, -.225)], 5), [.018, .014, .004], esc)
    for i in range(8): K.peca(bola(-.26 + .050 * i, .36 + .045 * sin(i * 1.3), .060), mix(la, '#a9946f', r.uniform(0, .3)), .010 + .0002 * i, 'concha', .0020, tomba=.06, red=.004, omb=.007)
    return K


def velo(L, P, r_, la='#efe4cc', z=.012, seed=1):
    """A fleece: the area P in curls."""
    q = np.random.default_rng(seed); via_ = mo.via(P, True); b = via_.getBounds(); L.peca(P, mix(la, '#6d5a44', .55), z - .001, 'concha', .0032, tomba=0, red=.008, omb=.02); y = b.top() + r_ * .4
    j = 0
    while y < b.bottom():
        x = b.left() + r_ * (j % 2)
        while x < b.right() + r_:
            if via_.contains(float(x), float(y)):
                cacho(L, x + q.normal(0, r_ * .08), y + q.normal(0, r_ * .08), r_ * q.uniform(.95, 1.15), mix(la, '#a9946f', q.uniform(0, .35)), 1 if q.random() < .5 else -1,
                        z + .001 + .0002 * (j % 3), q.uniform(0, 6))
            x += r_ * 1.9
        y += r_ * 1.62; j += 1


def dumuzi():
    """Dumuzi between his two half-years: the green side and the dry one; the lamb on his shoulders, the pipes at his lips."""
    T = Embutido(BETUME, 34); r = T.rng; L = T.em(0, 0, 1); meio = lambda y: .405 + .018 * sin(y * 11 + .6)
    def troca(x, y):
        v = r.normal(0, .07)
        if x < meio(y): return ((mix('#f2d58a', '#8fb7a0', float(np.clip((y - .42) / .42 + v, 0, 1))) if y > .36 else mix('#7fa04a', '#4c7a3c', float(np.clip((.36 - y) / .3 + v, 0, 1)))), 'pedra')
        return ((mix('#8a4a3a', '#352040', float(np.clip((y - .40) / .40 + v, 0, 1))) if y > .36 else mix('#b98a4c', '#7a5230', float(np.clip((.36 - y) / .3 + v, 0, 1)))), 'pedra')
    tesselas(T, 0, -.02, .8, .9, .0245, '#7fa04a', .0, None, mat='pedra', troca=troca)
    # above: a sun on one side, on the other the gate of the ground, dark, with its star gone out
    S = (.205, .700)
    for i in range(16): a = i * pi / 8; L.peca(mo.poe([(.050, -.010), (.092 - .018 * (i % 2), 0), (.050, .010)], S[0], S[1], a), '#e8a02c', .004, 'pedra', .0024, tomba=.04)
    L.ouro(bola(*S, .044), .005, .003, tomba=0, red=.006, omb=.02); L.ouro(_anel(bola(*S, .028), .004), .012, .0015, tomba=0)
    for i in range(3):
        L.peca(_anel(np.vstack([[(.622 - .026 * i, .355)], ab([(.622 - .026 * i, .50), (.660, .575 + .022 * i), (.698 + .026 * i, .50)], 8), [(.698 + .026 * i, .355)]]), .013),
                ('#1c1226', '#5a2f4a', '#8a4a3a')[i], .004 - .0004 * i, 'pedra', .0026, tomba=0)
    L.forma(np.vstack([[(.629, .355)], ab([(.629, .50), (.660, .565), (.691, .50)], 8), [(.691, .355)]]), '#0e0812', .001, 0, .004)
    # what grows and what does not
    for x, H, g in ((.040, .33, .10), (.085, .42, .02), (.130, .30, -.05), (.020, .22, .15), (.175, .36, -.04), (.115, .22, .1), (.215, .24, -.05)):
        espiga(L, x, .02, H, g, '#cfc048' if x < .1 else '#b7bd4a', .008 + .001 * (x > .1), .3 if x > .06 else -.2, 8)
    for x, y, R in ((.060, .080, .022), (.150, .060, .020), (.205, .100, .018), (.100, .125, .016)):
        roseta_(T, x, y, R, 7, CORNAL if x < .1 else CONCHA, .014, '#e9b944', mat='pedra' if x < .1 else 'concha', fio=.0018)
    for i in range(16):
        a = r.uniform(0, pi); x, y = r.uniform(.50, .79), r.uniform(.02, .30); L.risca(np.cumsum(np.vstack([[(x, y)], r.normal(0, .020, (5, 2))]), 0), [.004, .003, .001], '#2f1c10', .9)
    for x, H, g in ((.735, .30, -.10), (.690, .22, .16), (.765, .20, -.2)):
        P = ab([(x, .03), (x + g * .2, .03 + H * .5), (x + g * .1 + .02, .03 + H)], 8); L.peca(mo.fita(P, [.009, .006, .003]), '#4a3020', .010, 'pedra', .0020, tomba=0)
        [L.peca(mo.fita(ab([P[j], P[j] + [d * .030, .022], P[j] + [d * .050, .012 + .02 * (j % 3)]], 5), [.005, .004, .001]), '#4a3020', .0095, 'pedra', .0016, tomba=0) for j,
                d in zip(range(5, len(P), 4), (1, -1, 1, -1, 1))]
    c, s, sg = PELE['mel']; cab, luz = '#231511', '#6b4630'
    # the robe: tufts below, a green mantle over them
    L = T.em(-.045, -.10, 1.13)
    R_ = cv([(.255, .520), (.330, .560), (.480, .560), (.560, .520), (.570, .400), (.600, .200), (.625, -.05), (.185, -.05), (.210, .200), (.235, .400)], 8)
    L.peca(R_, '#dcc99c', .010, 'pedra', .0044, tomba=0, red=.010, omb=.035)
    with L.dentro([(.0, -.1), (.402, -.1), (.402, .45), (.0, .45)]):
        tufos(L, [[(.19, .070), (.40, .052), (.62, .070)], [(.195, .135), (.40, .115), (.615, .135)], [(.20, .200), (.40, .180), (.61, .200)], [(.212, .262), (.40, .245), (.595, .262)],
                [(.252, .322), (.40, .306), (.552, .322)]], .085, .046, '#cfd59a', .012, 9)
    with L.dentro([(.402, -.1), (.8, -.1), (.8, .45), (.402, .45)]):
        tufos(L, [[(.19, .070), (.40, .052), (.62, .070)], [(.195, .135), (.40, .115), (.615, .135)], [(.20, .200), (.40, .180), (.61, .200)], [(.212, .262), (.40, .245), (.595, .262)],
                [(.252, .322), (.40, .306), (.552, .322)]], .085, .046, '#c98a52', .012, 9)
    for d, cr in ((.0, CORNAL), (-.018, FOLHA_OURO), (.018, LAPIS)):
        L.peca(mo.fita(ab([(.262, .345 + d), (.40, .328 + d), (.542, .345 + d)], 9), .019), cr, .028, 'ouro' if cr == FOLHA_OURO else 'pedra', .0024, tomba=0, red=.004, omb=.008)
    P_ = cv([(.250, .525), (.325, .562), (.485, .562), (.565, .525), (.560, .430), (.536, .352), (.40, .336), (.268, .352), (.250, .430)], 8)
    pano(L, P_, '#7e9c56', .014, ([(.285, .52), (.300, .43), (.290, .36)], [(.360, .53), (.365, .44), (.350, .35)], [(.520, .52), (.510, .43), (.525, .36)]), '#33451f', .005)
    with L.dentro(P_): L.sombra([(.415, .3), (.7, .3), (.7, .6), (.400, .6)], '#a4552e', .85, .010)
    L.peca(mo.fita(ab([(.404, .352), (.410, .44), (.402, .530)], 7), .012), FOLHA_OURO, .024, 'ouro', .0026, tomba=0, red=.004, omb=.006)
    # the lamb across his shoulders: body behind the neck, legs down the chest, the head on the green side
    K_ = cv([(.180, .565), (.260, .625), (.400, .640), (.540, .625), (.625, .575), (.640, .515), (.585, .495), (.480, .535), (.330, .535), (.235, .500), (.175, .520)], 7)
    velo(L, K_, .0165, z=.018, seed=4)
    for P, z in (([(.250, .535), (.285, .470), (.318, .415)], .024), ([(.215, .530), (.238, .455), (.262, .385)], .025), ([(.560, .525), (.530, .460), (.500, .415)], .024),
            ([(.598, .520), (.585, .445), (.566, .380)], .025)):
        q = ab(P, 8); L.peca(mo.fita(q, [.036, .026, .021]), '#e6d6b6', z, 'concha', .0030, tomba=0, red=.005, omb=.010)
        L.peca(mo.fita(q[-4:], [.022, .024]), '#4a3020', z + .001, 'pedra', .0022, tomba=0)
    cordeiro(L, .185, .590, .175, True, .18, z=.022)
    # the head: young, dark curls, a short beard; it leans to the pipes
    H = busto(L, .405, .690, .190, 'mel', -.10, z0=.022); H.peca(cv([(-.18, -.24), (-.22, -.52), (.22, -.52), (.16, -.26)], 6), c, .002, 'concha', .003, tomba=0)
    for i in range(26):
        a = pi * (.02 + 1.32 * i / 25)
        cacho(H, -.02 + cos(a) * .40, .20 + sin(a) * .37 - (.16 if a > pi else 0) * (a - pi) * 2, .085, mix(cab, luz, (i % 3) * .12), 1 if i % 2 else -1, .006, i * 1.1, luz)
    rosto(H, 'mel', .97, (.10, -.45), .62, .62, (.025, .040, .040, .020), 'bico', .0, 1.0, 1.1, '#5a3216', .96, cab, '#9a4a36', .036)
    for i in range(13): a = -2.72 + 2.62 * i / 12; x, y = .02 + cos(a) * .315, -.20 + sin(a) * .300; cacho(H, x, y, .056, cab, 1 if i % 2 else -1, .018, i, luz)
    for i in range(9): a = -2.45 + 2.05 * i / 8; cacho(H, .05 + cos(a) * .215, -.215 + sin(a) * .215, .050, cab, 1 if i % 2 else -1, .0185, i, luz)
    for i in range(11):
        u = i / 10
        cacho(H, np.interp(u, [0, .5, 1], [-.33, -.01, .335]), np.interp(u, [0, .25, .6, 1], [.02, .28, .39, .23]), .078, mix(cab, luz, (i % 2) * .15), 1 if i % 2 else -1, .020, i * 2., luz)
    orelha(H, -.325, -.04, .17, 'mel'); f = ab([(-.40, .26), (-.12, .45), (.14, .475), (.36, .345)], 9); H.peca(mo.fita(f, .075), CORNAL, .030, 'pedra', .003, tomba=0, red=.004, omb=.008)
    [H.mancha(bola(*f[int(i / 9 * (len(f) - 1))], .020, n=10), CONCHA) for i in range(10)]
    # the pipes, two reeds bound in gold, and the hands that play
    b = H.p([(.140, -.255)])[0]; e1, e2 = np.array([.560, .395]), np.array([.500, .370])
    for e, z in ((e1, .044), (e2, .045)):
        L.peca(mo.fita([b, e], [.013, .017]), '#d9a653', z, 'pedra', .0026, tomba=0, red=.006, omb=.008); d = (e - b)
        [L.ouro(mo.fita([b + d * u, b + d * (u + .045)], .020), z + .002, .0016, tomba=0, red=.003, omb=.004) for u in (.16, .92)]
        [L.mancha(bola(*(b + d * u), .0036, n=10), BREU) for u in np.linspace(.32, .84, 6)]
    for O, C, u, e, lado in (((.250, .500), (.262, .405), .56, e2, -1), ((.560, .505), (.612, .410), .60, e1, 1)):
        M_ = b + (e - b) * u
        membro(L, [O, ((O[0] + C[0]) / 2 + lado * .008, (O[1] + C[1]) / 2), C], [.070, .066, .056], '#7e9c56' if lado < 0 else '#b0623a', .030, 'pedra', .0036, '#33451f' if lado < 0 else '#4a2010',
                lado=lado)
        membro(L, [C, ((C[0] + M_[0]) / 2, (C[1] + M_[1]) / 2 - .010), M_ + [lado * .030, -.012]], [.046, .040, .032], c, .032, sombra=s, lado=-lado)
        g = atan2(e[1] - b[1], e[0] - b[0]); d = np.array([cos(g), sin(g)]); n_ = np.array([-d[1], d[0]]) * (1 if lado > 0 else -1)
        L.peca(cv([M_ + n_ * .012 - d * .030, M_ + n_ * .040 - d * .024, M_ + n_ * .046 + d * .020, M_ + n_ * .012 + d * .034], 6), c, .040, 'concha', .0026, tomba=0, red=.005, omb=.010)
        for i in range(4):
            q = M_ + d * (.026 - i * .0175)
            L.peca(mo.fita(ab([q + n_ * .030, q + n_ * .012 + d * .002, q - n_ * .009], 6), [.0165, .0165, .0135]), c, .0475 - .0003 * i, 'concha', .0018, tomba=0, red=.004, omb=.006)
    # dusk over the dry half: the same man, already going down
    T.sombra(np.vstack([[(meio(y), y) for y in np.linspace(-.05, .95, 40)], [(.85, .95), (.85, -.05)]]), '#2a1638', .30, .012); return pronta(T)


def escamado(L, C, W, passo, cor, cor2, z, seed=0, mat='pedra', borda=None):
    """Scales down a line C (from head to tail), W its half width at each point: one piece each, those near the head over the others."""
    r = np.random.default_rng(seed); P = ab(C, 14); s_ = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); at = lambda q, u: np.interp(u, s_, q)
    w_ = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(W)), W); d = np.gradient(P, axis=0); d /= np.maximum(np.hypot(*d.T)[:, None], 1e-9); m = int(s_[-1] / (passo * .74))
    for i in range(m, -1, -1):
        u = i * passo * .74; o = np.array([at(P[:, 0], u), at(P[:, 1], u)]); t = np.array([at(d[:, 0], u), at(d[:, 1], u)]); n = np.array([-t[1], t[0]]); hw = at(w_, u)
        k = max(1, int(round(2 * hw / passo))); e = 2 * hw / k
        for j in range(k + i % 2):
            v = -hw + e * (j + .5 - .5 * (i % 2)); q = lambda a, b: o + n * np.clip(v + a * e, -hw, hw) + t * b * passo
            a = [q(-.5, -.15), q(-.52, .45), q(-.34, .88), q(0, 1.08), q(.34, .88), q(.52, .45), q(.5, -.15)]
            L.peca(a, mix(cor, cor2, float(np.clip(abs(v) / hw * .75 + r.uniform(-.12, .25), 0, 1))), z, mat, .0026, tomba=.07, red=.0042, omb=.009)
            L.risca(ab([q(-.24, .50), q(0, .74), q(.24, .50)], 4), passo * .05, borda or mix(cor2, '#000000', .4), .7)


def carinha(L, pele, olhar=(.2, .25)):
    """A child's face, three quarters to the right: round, the eyes low and large, a button of a nose."""
    c, s, sg = PELE[pele]
    f = cv([(.30, .22), (.315, .02), (.345, -.12), (.31, -.28), (.20, -.41), (.05, -.45), (-.12, -.41), (-.27, -.27), (-.345, -.05), (-.34, .20), (-.24, .44), (.0, .53), (.20, .46)], 8)
    L.peca(f, c, .014, 'concha', .0046, tomba=0, red=.010, omb=.045)
    with L.dentro(f):
        L.sombra(cv([(-.42, .3), (-.30, .05), (-.24, -.22), (-.02, -.40), (.12, -.42), (.1, -.6), (-.5, -.6)], 5), s, .6, .06); L.sombra(bola(-.13, -.19, .10, .075), sg, .55, .045)
        L.sombra(bola(.275, -.18, .05, .07), sg, .5, .03)
    L.incha(bola(-.12, -.18, .11, .08), .008, .035); L.incha(bola(.26, -.17, .05, .06), .006, .022); L.incha(bola(.145, -.13, .042, .034), .012, .016); L.incha(bola(.08, -.36, .08, .05), .006, .025)
    for x, y, a, b in ((-.07, -.035, .098, .092), (.215, -.030, .066, .086)):
        O = cv([(x - a, y - .01), (x - a * .5, y + b * .75), (x + a * .2, y + b), (x + a * .9, y + b * .45), (x + a, y - .02), (x + a * .3, y - b * .62), (x - a * .5, y - b * .55)], 6)
        L.forma(O, OLHO, .016, .004, .016, mat='concha'); ix, iy = x + olhar[0] * a * .4, y + .012 + olhar[1] * b * .3
        with L.dentro(O):
            L.forma(bola(ix, iy, .066 if a > .08 else .056, .070), BREU, .017, .002, .01)
            L.forma(bola(ix, iy, .052 if a > .08 else .044, .056), ('#a8703a', '#4a2814', (ix, iy - .03), .06), .0174, .003, .012); L.forma(bola(ix, iy, .026), BREU, .0178, .001, .004)
            L.mancha(bola(ix - .020, iy + .026, .018), '#fffdf2')
        L.linha(ab([(x - a * 1.08, y - .005), (x - a * .5, y + b * .78), (x + a * .2, y + b * 1.04), (x + a * .9, y + b * .5), (x + a * 1.06, y)], 7), [.006, .018, .024, .018, .006], BREU, .6)
    L.linha(ab([(-.18, .135), (-.08, .175), (.02, .155)], 6), [.006, .022, .008], BREU, .3); L.linha(ab([(.165, .150), (.225, .170), (.285, .130)], 6), [.006, .020, .006], BREU, .3)
    L.linha(ab([(.125, -.160), (.155, -.178), (.185, -.158)], 6), [.004, .012, .004], mix(s, BREU, .3), .5)
    L.linha(ab([(.02, -.255), (.10, -.300), (.19, -.285), (.235, -.245)], 8), [.006, .020, .018, .006], '#7a2c20', .6); L.sombra(bola(.125, -.325, .05, .018), '#c0604e', .6, .012)


def crianca(L, x, y, k, pele, roupa, cab, vira, tab=True, menina=False):
    """A dressed child with a small tablet held up, looking to +x: its place is the head's."""
    c, s, _ = PELE[pele]; B = L.em(x, y, k, 0, vira); B.f = .7; B.z0 += .010
    B.peca(cv([(-.30, -.52), (.26, -.52), (.46, -.85), (.52, -2.0), (.66, -3.4), (-.72, -3.4), (-.60, -2.0), (-.52, -.90)], 7), roupa, .002, 'concha', .0034, tomba=0, red=.007, omb=.016)
    [B.risca(ab([(q, -1.3), (q * 1.15, -2.2), (q * 1.3, -3.2)], 6), [.01, .035, .01], mix(roupa, '#000000', .5), .7) for q in (-.35, -.05, .28)]
    for yy, cr in ((-2.35, CORNAL), (-2.52, FOLHA_OURO)):
        B.peca(mo.fita(ab([(-.64, yy), (0, yy - .06), (.58, yy)], 6), .13), cr, .005, 'ouro' if cr == FOLHA_OURO else 'pedra', .0022, tomba=0, red=.003, omb=.005)
    B.peca(cv([(-.15, -.35), (.15, -.35), (.2, -.62), (-.2, -.62)], 4), c, .003, 'concha', .0024, tomba=0)
    H = L.em(x, y, k, .16 * (-1 if vira else 1), vira); H.f = .55; H.z0 += .016
    H.peca(cv([(-.02, .56), (-.36, .46), (-.52, .14), (-.46, -.26), (-.26, -.30), (.30, .0), (.36, .34), (.18, .54)], 7), cab, .0, 'pedra', .0034, tomba=0, red=.007, omb=.018); carinha(H, pele)
    H.peca(cv([(.35, .16), (.20, .27), (-.04, .30), (-.26, .16), (-.33, -.10), (-.44, -.16), (-.50, .14), (-.34, .46), (.0, .57), (.24, .50), (.36, .34)], 6), cab, .010, 'pedra', .0030, tomba=0,
            red=.006, omb=.014)
    orelha(H, -.33, -.06, .17, pele)
    if menina:
        H.peca(mo.fita(ab([(-.40, .1), (-.66, -.05), (-.62, -.42), (-.72, -.72)], 7), [.16, .22, .16, .04]), cab, .009, 'pedra', .0028, tomba=0, red=.006, omb=.012)
        H.peca(bola(-.52, .02, .09), CORNAL, .012, 'pedra', .002, tomba=0)
    M = B.em(.42, -1.12, 1, .20); M.peca(quadro(-.34, -.30, .34, .30, .07), BARRO, .009, 'barro', .0030, tomba=0, red=.006, omb=.012)
    [M.risca([(x, yy), (x + .10 * cos(g), yy + .10 * sin(g))], [.045, .010], '#6e4a28', .8) for x, yy,
            g in ((-.22, .15, 0), (-.02, .16, -.8), (.15, .10, 0), (-.20, -.02, -.8), (.02, .0, 0), (.18, -.08, -1.5), (-.16, -.18, 0), (.06, -.18, -.8))]
    B.peca(mo.fita(ab([(-.36, -.86), (-.20, -1.36), (.14, -1.40)], 7), [.30, .26, .20]), mix(roupa, '#000000', .10), .010, 'concha', .0028, tomba=0, red=.006, omb=.012)
    B.peca(cv([(.10, -1.30), (.32, -1.28), (.36, -1.42), (.28, -1.52), (.10, -1.50)], 5), c, .014, 'concha', .0024, tomba=0, red=.004, omb=.008)
    [B.risca([(.20, -1.35 - .06 * i), (.34, -1.35 - .06 * i)], .014, s) for i in (0, 1)]


def apkallu():
    """The Fish-Sage: he comes up out of the water in his cloak of a carp, bucket and cone in hand; two children wait with their tablets."""
    T = Embutido(BETUME, 35); r = T.rng; L = T.em(0, 0, 1); fundo_(T, '#a9b9c6', '#4c627c', (.47, .62), .0245)
    # the beach, and the sea he stands in
    for j, (y, c) in enumerate(((.215, '#4a86a0'), (.130, '#356f92'), (.045, '#285a80'))): onda_(T, -.06 + .05 * (j % 2), .86, y, .085, 7 - j, mix(NACAR, c, .15), c, .003 + .0014 * j)
    A = cv([(.52, -.05), (.545, .07), (.60, .155), (.70, .205), (.86, .225), (.86, -.05)], 7); L.peca(A, '#d8b77a', .010, 'barro', .0044, tomba=0, red=.010, omb=.03)
    [L.mancha(bola(r.uniform(.56, .8), r.uniform(.0, .19), r.uniform(.0015, .004), n=8), r.choice(['#a07a44', '#f4e2b4', '#8a5a34'])) for _ in range(90)]
    L.linha(ab([(.505, -.05), (.532, .075), (.592, .168), (.70, .220), (.86, .240)], 8), .008, '#f6efe0', .4)
    # the carp: tail, fins, body in scales, the head for a hood
    co, co2 = '#e0603a', '#8c2416'
    for a in ([(.165, .24), (.095, .17), (.030, .155), (.055, .105), (.125, .095), (.200, .135)], ):
        L.peca(cv(a, 6), co2, .010, 'pedra', .0036, tomba=0, red=.006, omb=.014); [L.risca([(.17, .20), (.03 + .02 * i, .15 - .012 * i)], [.004, .002], '#f0a070', .6) for i in range(5)]
    for i in range(9):
        t = i / 8; o = np.array([np.interp(t, [0, .4, 1], [.155, .085, .080]), np.interp(t, [0, .4, 1], [.735, .56, .30])]); g = np.interp(t, [0, .5, 1], [2.35, 2.95, 3.5])
        l = .085 - .05 * abs(t - .35)
        L.peca(cv([o + [0, .026], o + np.array([cos(g), sin(g)]) * l, o + np.array([cos(g + .5), sin(g + .5)]) * l * .72, o - [0, .026]], 5), mix(co2, '#e8a040', .25 * (i % 2)), .009 + .0003 * i,
                'pedra', .0028, tomba=.05, red=.005, omb=.008)
    L.peca(cv([(.33, .82), (.20, .78), (.115, .66), (.075, .50), (.080, .30), (.130, .12), (.27, .12), (.275, .40), (.27, .60), (.36, .74)], 8), co2, .012, 'pedra', .0040, tomba=0, red=.010, omb=.03)
    escamado(L, [(.270, .765), (.205, .690), (.180, .580), (.172, .460), (.176, .320), (.190, .160)], [.060, .092, .098, .096, .088, .060], .036, co, co2, .016, 5, borda='#f7b48a')
    c, s, sg = PELE['mel']; cab, luz = '#1f1713', '#6a4c36'
    # the robe, in bands, down into the water
    R_ = cv([(.245, .500), (.330, .545), (.470, .535), (.515, .470), (.520, .33), (.530, .13), (.205, .13), (.225, .33)], 8)
    pano(L, R_, '#ece0c4', .018, ([(.33, .33), (.325, .24), (.31, .14)], [(.42, .33), (.43, .24), (.44, .14)]), '#8a7a5c', .006)
    tufos(L, [[(.205, .165), (.37, .150), (.53, .165)], [(.212, .225), (.37, .210), (.528, .225)], [(.22, .285), (.37, .270), (.524, .285)]], .075, .040, '#e6d9b8', .020, 6)
    for d, cr in ((.0, LAPIS), (-.018, FOLHA_OURO), (.018, CORNAL)):
        L.peca(mo.fita(ab([(.228, .345 + d), (.37, .332 + d), (.520, .345 + d)], 8), .019), cr, .031, 'ouro' if cr == FOLHA_OURO else 'pedra', .0024, tomba=0, red=.004, omb=.008)
    L.peca(mo.fita(ab([(.460, .540), (.400, .455), (.300, .385), (.232, .365)], 9), [.050, .060, .054, .040]), '#2f5f8f', .022, 'pedra', .0032, tomba=0, red=.005, omb=.012)
    [L.mancha(mo.poe([(-.007, 0), (0, .010), (.007, 0), (0, -.010)], *p), FOLHA_OURO) for p in ab([(.450, .525), (.400, .455), (.300, .385)], 6)[1::3]]
    # the head in the carp's mouth: eyes that saw the bottom of the sea
    H = busto(L, .385, .635, .205, 'mel', .0, z0=.024); H.peca(cv([(-.18, -.22), (-.24, -.60), (.24, -.60), (.18, -.26)], 6), c, .0, 'concha', .003, tomba=0)
    H.peca(cv([(.0, .56), (-.36, .48), (-.50, .10), (-.42, -.36), (-.24, -.26), (.30, .05), (.38, .34), (.2, .54)], 7), cab, .002, 'pedra', .004, tomba=0)
    rosto(H, 'mel', .97, (.10, .02), 1.02, 1.04, (.035, .035, .030, .025), 'meio', .55, 1.05, .9, '#3f7f8a', 1.0, cab, '#a0523e', .038); orelha(H, -.33, -.05, .18, 'mel')
    barba_(H, cab, -1.02, 4, .060)
    # the carp's head over his brow
    F_ = cv([(.255, .640), (.235, .720), (.262, .795), (.330, .850), (.420, .868), (.500, .842), (.548, .795), (.552, .772), (.530, .760), (.480, .752), (.430, .742), (.380, .738), (.325, .722),
            (.296, .675), (.285, .625)], 8)
    L.peca(F_, co, .034, 'pedra', .0044, tomba=0, red=.010, omb=.030)
    with L.dentro(F_):
        L.sombra(mo.fita(ab([(.28, .62), (.31, .71), (.38, .735), (.54, .765)], 8), .030), '#f6d9b4', .9, .008)
        L.sombra(mo.fita(ab([(.25, .74), (.33, .85), (.43, .87), (.54, .82)], 8), .030), co2, .8, .010)
    L.peca(mo.fita(ab([(.558, .782), (.520, .752), (.440, .735), (.360, .722)], 8), [.018, .020, .014, .006]), '#f3c9a0', .038, 'concha', .0030, tomba=0, red=.005, omb=.010)
    L.risca(ab([(.312, .845), (.296, .790), (.316, .740)], 6), [.002, .007, .002], '#4a120a'); L.risca(ab([(.292, .826), (.276, .780), (.292, .728)], 6), [.002, .005, .002], '#4a120a', .7)
    L.risca(ab([(.505, .812), (.516, .806), (.522, .796)], 4), [.002, .005, .002], '#4a120a')
    L.peca(bola(.408, .802, .034), FOLHA_OURO, .040, 'ouro', .0030, tomba=0, red=.007, omb=.014); L.forma(bola(.410, .802, .021), OLHO, .048, .002, .005, linha=(.002, BETUME))
    L.forma(bola(.413, .802, .012), BREU, .050, .001, .003); L.mancha(bola(.408, .807, .004), '#fffdf0')
    for q in ([(.548, .772), (.585, .752), (.596, .722)], [(.528, .757), (.548, .728), (.544, .704)]):
        L.peca(mo.fita(ab(q, 7), [.009, .007, .002]), '#f3c9a0', .037, 'concha', .0020, tomba=0, red=.003, omb=.005)
    # the arm that blesses, with the cone; the arm with the bucket
    membro(L, [(.470, .500), (.535, .430), (.585, .470)], [.074, .064, .054], '#ece0c4', .034, 'concha', .0036, '#8a7a5c', lado=1)
    membro(L, [(.578, .462), (.598, .520), (.602, .572)], [.044, .040, .032], c, .036, sombra=s)
    L.ouro(mo.poe([(-.024, -.008), (.024, -.008), (.024, .008), (-.024, .008)], .601, .550, .05), .044, .003, tomba=0)
    N = L.em(.612, .690, .072, -.10); N.z0 += .040
    N.peca(cv([(-.42, -.62), (.42, -.62), (.52, -.20), (.30, .40), (.0, .95), (-.30, .40), (-.52, -.20)], 7), '#8a4a22', .002, 'pedra', .0034, tomba=0, red=.010, omb=.02)
    for j in range(6):
        for i in range(-2, 3):
            w = (.46 - .07 * j) * (1.0 if j else .9); x = (i + .5 * (j % 2)) * w * .5; yy = -.45 + .25 * j
            abs(x) < w and N.peca(cv([(x - w * .26, yy), (x, yy + .20), (x + w * .26, yy), (x, yy - .14)], 4), mix('#d99a44', '#8a4a22', .25 * (i % 2)), .006 + .0004 * j, 'pedra', .0018, tomba=.08,
                    red=.003, omb=.005)
    punho_(L, .604, .612, .060, 'mel', -.05, z=.050)
    membro(L, [(.290, .485), (.300, .400), (.372, .352)], [.078, .066, .054], '#ece0c4', .036, 'concha', .0036, '#8a7a5c')
    membro(L, [(.368, .356), (.420, .342), (.452, .336)], [.042, .038, .032], c, .037, sombra=s)
    L.ouro(mo.poe([(-.007, -.022), (.007, -.022), (.007, .022), (-.007, .022)], .425, .341, -.15), .045, .003, tomba=0)
    Q = L.em(.468, .215, .075, .05); Q.z0 += .036
    Q.peca(mo.fita(ab([(-.52, .42), (-.44, 1.05), (.0, 1.42), (.44, 1.05), (.52, .42)], 9), .13), FOLHA_OURO, .002, 'ouro', .003, tomba=0, red=.005, omb=.008)
    Q.peca(cv([(-.58, .50), (.58, .50), (.54, -.10), (.40, -.62), (-.40, -.62), (-.54, -.10)], 6), FOLHA_OURO, .004, 'ouro', .0036, tomba=0, red=.010, omb=.025)
    Q.peca(cv([(-.56, .56), (0, .64), (.56, .56), (0, .42)], 6), '#2f6f92', .010, 'pedra', .0026, tomba=0)
    for i in range(5): x = -.40 + .20 * i; Q.peca([(x - .08, .0), (x, .16), (x + .08, .0), (x, -.16)], (LAPIS, CORNAL)[i % 2], .011, 'pedra', .0018, tomba=0)
    Q.linha(ab([(-.54, -.26), (0, -.33), (.54, -.26)], 7), .04, '#6b4a1c', .4); Q.linha(ab([(-.56, .24), (0, .18), (.56, .24)], 7), .04, '#6b4a1c', .4)
    punho_(L, .468, .328, .056, 'mel', 1.62, z=.046)
    crianca(L, .748, .318, .092, 'morena', '#3f8f86', '#20140f', True, menina=True); crianca(L, .640, .246, .096, 'mel', '#d08a3a', '#3a2416', True)
    # drops still falling from the carp
    for x, y in ((.09, .245), (.135, .215), (.06, .32), (.56, .69), (.605, .68), (.21, .10)):
        L.peca(cv([(x, y + .016), (x + .006, y), (x, y - .006), (x - .006, y)], 5), NACAR, .040, 'concha', .0016, tomba=0, red=.003, omb=.005)
    onda_(T, -.03, .50, -.01, .105, 4, NACAR, '#285a80', .046); return pronta(T)


def nisaba():
    """Nisaba: the tablet on her lap, the reed in her hand; her marks loosen from the clay and fall as seed. The field stands round her."""
    T = Embutido(BETUME, 36); r = T.rng; L = T.em(0, 0, 1); fundo_(T, '#f0bb46', '#b0701c', (.41, .66), .0245)
    for x, H, g, ca in ((.030, .62, .06, -.35), (.085, .72, .03, -.30), (.140, .60, .02, -.2), (.690, .66, -.03, .30), (.755, .58, -.05, .35), (.640, .52, .0, .2), (.185, .50, .02, -.1),
            (.720, .44, .02, .3), (.050, .42, .05, -.3)):
        espiga(L, x, .06, H, g, '#c98a24' if H > .6 else '#a86c1c', .006 + .002 * (H < .55), ca, 9, 2.1)
    # the furrows, with the seed and the first green
    for j, (y, c) in enumerate(((.150, '#6b3d20'), (.095, '#5a3018'), (.040, '#4a2614'))):
        L.peca(np.vstack([ab([(-.05, y - .01), (.2, y + .014), (.45, y - .004), (.65, y + .012), (.86, y - .008)], 8), [(.86, y - .12), (-.05, y - .12)]]), c, .010 + .002 * j, 'barro', .0040,
                tomba=0, red=.008, omb=.018)
    L = T.em(.0, -.040, 1)
    c, s, sg = PELE['morena']; vd, vd2 = '#2f8a5e', '#0f4a34'; cab, luz = '#1d1412', '#5b4030'
    # hair down her back, the throne of sheaves, the dress
    K = cv([(.150, .02), (.130, .20), (.150, .31), (.60, .31), (.640, .20), (.625, .02)], 6); L.peca(K, '#8a5a24', .014, 'pedra', .0040, tomba=0, red=.008, omb=.03)
    [L.peca(mo.fita(ab([(x, .00), (x + .004, .15), (x * .9 + .04, .315)], 6), [.024, .022, .026]), mix('#d9a040', '#8a5a24', .5 * (i % 2)), .016, 'pedra', .0026, tomba=.04, red=.005, omb=.010) for i,
            x in enumerate(np.linspace(.150, .620, 17))]
    for sx in (-1, 1):
        for i in range(3):
            x = sx * (.070 + .024 * i)
            L.peca(mo.fita(ab([(.41 + x * .8, .72), (.41 + x * 1.15, .62), (.41 + x * 1.25, .52), (.41 + x * 1.35, .43 + .02 * i)], 9), [.030, .036, .032, .014]), cab, .016 + .0008 * i, 'pedra',
                    .0030, tomba=0, red=.006, omb=.014)
            [L.ouro(bola(.41 + x * k_, yy, .010), .024, .002, tomba=0, red=.004, omb=.006) for k_, yy in ((1.18, .600), (1.27, .505))]
    J = cv([(.215, .345), (.330, .390), (.520, .385), (.615, .330), (.655, .235), (.640, .10), (.655, -.05), (.140, -.05), (.160, .10), (.165, .24)], 8)
    L.peca(J, vd2, .020, 'pedra', .0046, tomba=0, red=.012, omb=.04)
    tufos(L, [[(.145, .040), (.40, .005), (.65, .040)], [(.155, .108), (.40, .072), (.645, .108)], [(.160, .176), (.40, .140), (.648, .176)], [(.165, .242), (.40, .208), (.645, .242)],
            [(.180, .300), (.40, .272), (.632, .300)], [(.215, .350), (.40, .330), (.590, .348)]], .088, .046, vd, .024, 7, mat='pedra')
    B = cv([(.300, .545), (.355, .572), (.465, .572), (.525, .545), (.545, .47), (.520, .37), (.41, .345), (.295, .37), (.275, .47)], 8)
    L.peca(B, vd2, .026, 'pedra', .0040, tomba=0, red=.010, omb=.03)
    tufos(L, [[(.285, .425), (.41, .400), (.535, .425)], [(.280, .475), (.41, .452), (.542, .475)], [(.285, .522), (.41, .505), (.535, .522)], [(.315, .560), (.41, .552), (.505, .560)]], .062, .036,
            mix(vd, '#ffffff', .10), .030, 5)
    # the face, bent to the work and pleased with it
    H = busto(L, .405, .690, .215, 'morena', -.09, z0=.034); H.peca(cv([(-.18, -.24), (-.23, -.62), (.25, -.62), (.17, -.28)], 6), c, .0, 'concha', .003, tomba=0, red=.006, omb=.014)
    H.sombra(cv([(-.22, -.28), (-.1, -.52), (.18, -.55), (.18, -.32)], 6), s, .8, .05)
    for j, (yy, rr) in enumerate(((-.56, .034), (-.64, .040), (-.73, .044))):
        contas_(H, [(-.27 - .05 * j, yy + .12), (.0, yy), (.28 + .05 * j, yy + .12)], rr, (('#f2e6c8', CORNAL), (FOLHA_OURO, LAPIS), (CORNAL, '#f2e6c8'))[j], .010 + .001 * j)
    H.peca(cv([(.0, .54), (-.34, .46), (-.48, .14), (-.44, -.30), (-.28, -.34), (.32, .0), (.40, .26), (.24, .50)], 8), cab, .002, 'pedra', .004, tomba=0, red=.006, omb=.02)
    rosto(H, 'morena', 1.0, (.14, -.40), .72, .74, (.020, .020, .020, .012), 'sorri', .16, .98, 1.05, '#5a3216', .96, cab, '#a44a38', .032)
    H.peca(np.vstack([ab([(.355, .09), (.26, .28), (.04, .37), (-.16, .28), (-.29, .06), (-.33, -.20)], 8), ab([(-.46, -.22), (-.49, .10), (-.36, .42), (.0, .54), (.26, .46), (.38, .30)], 8)]), cab,
            .016, 'pedra', .004, tomba=0, red=.007, omb=.02)
    [H.risca(ab([(.04 + .04 * i, .42 - .01 * i), (-.18 + .02 * i, .36 - .03 * i), (-.38 + .02 * i, .02 - .02 * i)], 8), [.004, .012, .004], luz, .6) for i in range(4)]
    orelha(H, -.325, -.05, .16, 'morena'); H.ouro(cv([(-.33, -.14), (-.27, -.24), (-.33, -.36), (-.39, -.24)], 5), .024, .003, tomba=0, red=.006, omb=.010)
    # her crown: a gold band, two pairs of horns, and ears of grain for a crest
    for i, g in enumerate((.50, .28, .08, -.12, -.34)):
        p = H.p([(-.24 + .125 * i, .50 + .05 * (1 - abs(i - 2) / 2) - .05 * (abs(i - 2) == 2))])[0]
        espiga(T.em(0, 0, 1), p[0], p[1] - .012, .128 - .008 * abs(i - 2), g - .09, '#f2cf66', .046 + .0006 * i, .10 * (1 if i > 2 else -1 if i < 2 else 0), 6, 1.7)
    f = ab([(-.42, .26), (-.12, .435), (.14, .455), (.385, .315)], 9); H.peca(mo.fita(f, .115), FOLHA_OURO, .026, 'ouro', .004, tomba=0, red=.006, omb=.012)
    [H.peca(bola(*f[int((i + .5) / 7 * (len(f) - 1))], .034), (CORNAL, LAPIS)[i % 2], .032, 'pedra', .0022, tomba=0, red=.004, omb=.006) for i in range(7)]
    for sx, o in ((-1, (-.40, .30)), (1, (.37, .36))):
        H.ouro(mo.fita(ab([(o[0], o[1]), (o[0] + sx * .17, o[1] + .02), (o[0] + sx * .23, o[1] + .20), (o[0] + sx * .13, o[1] + .34)], 9), [.11, .10, .07, .015]), .024, .0034, tomba=0, red=.007,
                omb=.014)
    # the tablet on her knees, tipped to us, her two hands
    G_ = L.em(.470, .335, .20, -.20); G_.z0 += .046; G_.f = .9
    G_.peca(cv([(-.52, .36), (0, .41), (.52, .36), (.56, .0), (.52, -.36), (0, -.41), (-.52, -.36), (-.56, .0)], 7), BARRO, .002, 'barro', .0046, tomba=0, red=.012, omb=.03)
    for j in range(4): G_.risca([(-.46, .19 - .17 * j), (.46, .19 - .17 * j)], .008, '#7c5528', .7)
    for j in range(4):
        for i in range(8):
            x, y = -.40 + .112 * i + r.normal(0, .008), .27 - .17 * j; p = G_.p([(x, y)])[0]
            if j * 8 + i < 26: cunha(T, p[0], p[1], .017, r.choice([-.2, -.2, -1.77, -1.0]))
    grao = lambda x, y, g, k=1., q='#ffd95a': L.peca(mo.poe(cv([(-1.0, 0), (-.3, .48), (.5, .44), (1.0, 0), (.5, -.44), (-.3, -.48)], 5), x, y, g, .0115 * k), q, .056, 'pedra', .0020, tomba=0,
            red=.0045, omb=.008)
    for i in range(26):
        t = (i + r.random()) / 26; x = .545 + .085 * t + r.normal(0, .016) * (1 + t); y = .300 - .245 * t ** 1.1; grao(x, y, r.uniform(-1.9, -.9), 1.0 + .45 * t, mix('#e0b060', '#ffd95a', t))
    membro(L, [(.292, .520), (.248, .420), (.300, .345)], [.062, .058, .046], c, .042, sombra=s, lado=1); membro(L, [(.300, .345), (.345, .315), (.385, .300)], [.046, .040, .032], c, .043, sombra=s)
    L.ouro(mo.poe([(-.008, -.024), (.008, -.024), (.008, .024), (-.008, .024)], .352, .312, -.4), .052, .003, tomba=0)
    for i in range(4):
        q = np.array([.392, .312]) + np.array([-.006 * i, -.0165 * i])
        L.peca(mo.fita(ab([q + [-.018, .002], q + [.006, .006], q + [.026, .002]], 6), [.0165, .0165, .0130]), c, .056 - .0003 * i, 'concha', .0020, tomba=0, red=.004, omb=.007)
    membro(L, [(.530, .520), (.602, .455), (.578, .420)], [.062, .056, .046], c, .044, sombra=s, lado=-1)
    L.peca(mo.fita([(.470, .352), (.585, .500)], [.004, .012]), '#e9c98a', .062, 'pedra', .0024, tomba=0, red=.004, omb=.006)
    membro(L, [(.592, .428), (.560, .408), (.538, .404)], [.044, .038, .034], c, .058, sombra=s, lado=-1)
    for i in range(3):
        q = np.array([.530 - .003 * i, .416 - .014 * i])
        L.peca(mo.fita(ab([q + [.020, .0], q + [-.004, .004], q + [-.022, -.010 + .002 * i]], 6), [.0165, .0160, .0110]), c, .068 - .0004 * i, 'concha', .0020, tomba=0, red=.004, omb=.007)
    L.peca(mo.fita(ab([(.545, .424), (.524, .430), (.512, .414)], 5), [.016, .016, .011]), c, .070, 'concha', .0020, tomba=0, red=.004, omb=.007)
    L.ouro(mo.poe([(-.007, -.022), (.007, -.022), (.007, .022), (-.007, .022)], .570, .414, .45), .066, .003, tomba=0)
    for x, y in ((.612, .070), (.668, .055), (.735, .075), (.700, .110)):
        [L.peca(mo.fita(ab([(x, y), (x + d * .4, y + .020), (x + d, y + .034)], 5), [.005, .008, .002]), '#7fc04a', .030, 'pedra', .0016, tomba=0, red=.003, omb=.004) for d in (-.018, .018)]
    return pronta(T)


def urshanabi():
    """Urshanabi and the black water: he leans on the last pole; the passenger does not look at it; the boat stands on its own double."""
    T = Embutido(BETUME, 37); r = T.rng; L = T.em(0, 0, 1); hor = .420
    ceu = lambda x, y: (mix('#5b8292', '#111c3a', float(np.clip((y - hor) / .34 + r.normal(0, .09), 0, 1))) if y > hor else mix('#2a5064', '#0c1626',
            float(np.clip((hor - y) / .30 + r.normal(0, .10), 0, 1))), 'pedra')
    tesselas(T, 0, hor, .8, .9, .0225, '#1a2230', .0, None, mat='pedra', troca=ceu)
    # the other shore: two peaks, and the pale line where the light stops
    for a, c, z in (([(-.05, hor), (.05, .50), (.13, .475), (.24, .60), (.33, .50), (.41, .455), (.52, hor)], '#2c4358', .004),
            ([(.36, hor), (.50, .475), (.60, .565), (.70, .50), (.85, .47), (.85, hor)], '#1f3044', .005)):
        L.peca(a, c, z, 'pedra', .0034, tomba=0, red=.006, omb=.02)
    L.peca(caixa(-.02, hor - .004, .82, hor + .005), '#c9c6b4', .007, 'concha', .0024, tomba=0, red=.002, omb=.003)
    for x, y, q in ((.33, .84, .010), (.52, .80, .008), (.62, .72, .009), (.14, .68, .007), (.70, .66, .006), (.43, .70, .006), (.24, .76, .006)):
        L.peca(mo.poe([(0, q * 1.6), (q * .35, q * .35), (q * 1.2, 0), (q * .35, -q * .35), (0, -q * 1.6), (-q * .35, -q * .35), (-q * 1.2, 0), (-q * .35, q * .35)], x, y), '#d8d8cc', .003, 'concha',
                .0016, tomba=0, red=.002, omb=.003)
    # what the water gives back: the hull, the man, the lamp, broken in level strips
    casco = cv([(.035, .425), (.060, .330), (.130, .255), (.250, .215), (.430, .208), (.590, .220), (.680, .265), (.735, .345), (.752, .440), (.722, .372), (.660, .318), (.560, .296), (.250, .292),
            (.130, .325), (.080, .375)], 7)
    dobro = [(mo.via(np.asarray(q, float) * [1, -.62] + [0, .336], True), cc) for q, cc in ((caixa(.676, .40, .726, .53), '#ffb040'), (casco, '#9a6a3c'),
            (cv([(.17, .36), (.15, .50), (.20, .64), (.33, .64), (.36, .50), (.36, .30), (.19, .30)], 6), '#93382a'),
        (cv([(.44, .28), (.45, .44), (.53, .50), (.62, .43), (.65, .28)], 6), '#8194a8'))]
    for j in range(24):  # the water: courses laid level, without one wave; each gives back, a little moved, what stands above it
        y = hor - .0185 * (j + 1); xs = np.arange(-.01, .815, .004); de = .010 * sin(j * 2.3) * (.3 + j / 14)
        q = [next((i for i, (v, cc) in enumerate(dobro) if v.contains(float(x + de), y + .009)), -1) for x in xs]; i0 = 0; lim = r.uniform(.12, .30)
        for i in range(1, len(xs) + 1):
            if i < len(xs) and q[i] == q[i0] and xs[i] - xs[i0] < lim: continue
            c = ceu(xs[i0], y)[0]; c = mix(dobro[q[i0]][1], c, min(.75, .06 + .024 * j + .10 * r.random())) if q[i0] >= 0 else c
            T.peca(caixa(xs[i0], y + .0006, xs[min(i, len(xs) - 1)], y + .0180), c, .001, 'pedra', .0010, tomba=.012, red=.0014, omb=.0035); i0 = i; lim = r.uniform(.12, .30)
    for y, a, b in ((.196, .10, .70), (.172, .22, .52), (.146, .55, .73), (.118, .14, .33), (.094, .60, .72), (.070, .30, .46)):
        L.peca(mo.fita(ab([(a, y), ((a + b) / 2, y + .002), (b, y)], 8), lambda t: .0050 * sin(pi * t) ** .5), '#aab4b8', .004, 'concha', .0016, tomba=0, red=.0015, omb=.002)
    # the far wall of the boat, the passenger folded into his cloak
    c, s, sg = PELE['escura']; cl = '#cfc3a8'
    L.peca(cv([(.44, .27), (.425, .36), (.455, .445), (.500, .490), (.560, .490), (.610, .435), (.640, .35), (.650, .27)], 8), '#5d6a7a', .014, 'concha', .0042, tomba=0, red=.014, omb=.04)
    for q in ([(.470, .43), (.480, .36), (.470, .28)], [(.505, .46), (.530, .37), (.520, .28)], [(.560, .47), (.590, .38), (.590, .28)], [(.605, .42), (.625, .35), (.630, .28)]):
        L.risca(ab(q, 8), [.001, .0060, .002], '#252d38', .8); L.incha(mo.fita(ab(q, 8) + [.010, 0], .010), .004, .005)
    P = L.em(.532, .455, .125, -.34); P.z0 += .020; P.f = .7
    P.peca(cv([(-.18, -.70), (-.46, -.30), (-.50, .16), (-.28, .52), (.08, .60), (.36, .42), (.46, .10), (.42, -.24), (.20, -.62)], 8), '#5d6a7a', .0, 'concha', .0044, tomba=0, red=.012, omb=.035)
    P.forma(cv([(-.14, -.42), (-.26, -.10), (-.20, .24), (.04, .40), (.30, .30), (.38, .02), (.32, -.26), (.12, -.44)], 7), '#0b0f16', .010, .002, .008)
    P2 = P.em(.05, -.03, .82, .0); rosto(P2, 'clara', .94, (-.02, -.5), .50, .52, (.05, .02, .01, .03), 'meio', .3, 1., .9, '#33424a', .9, '#2a2420', '#a0685a', .03)
    P.peca(np.vstack([ab([(-.14, -.42), (-.26, -.10), (-.20, .24), (.04, .40), (.30, .30), (.38, .02), (.34, -.20)], 8),
            ab([(.45, -.20), (.48, .10), (.36, .44), (.06, .56), (-.30, .38), (-.40, -.05), (-.26, -.50)], 8)]), '#6b7888', .024, 'concha', .0036, tomba=0, red=.008, omb=.018)
    membro(L, [(.455, .365), (.520, .325), (.585, .345)], [.050, .048, .040], '#6b7888', .032, 'concha', .0034, '#252d38')
    membro(L, [(.632, .345), (.585, .312), (.515, .322)], [.046, .048, .042], '#6b7888', .034, 'concha', .0034, '#252d38')
    # the ferryman: legs braced, the cloak, the long pole in both hands
    pau = [(.418, .935), (.352, .02)]; at = lambda y: np.array([np.interp(y, [.02, .935], [.352, .418]), y])
    membro(L, [(.255, .40), (.225, .33), (.205, .26)], [.070, .052, .044], c, .018, sombra=s); membro(L, [(.300, .40), (.335, .335), (.340, .26)], [.072, .054, .044], c, .020, sombra=s)
    S_ = cv([(.215, .505), (.330, .500), (.352, .420), (.372, .345), (.290, .335), (.195, .348), (.198, .42)], 7)
    pano(L, S_, cl, .024, ([(.255, .49), (.245, .42), (.235, .35)], [(.290, .49), (.300, .42), (.300, .35)], [(.325, .48), (.340, .41), (.345, .36)]), '#6a5f4a')
    [L.peca(mo.fita([(x, .352 - .012 * sin((x - .195) / .177 * pi)), (x + (x - .28) * .08, .322 - .012 * sin((x - .195) / .177 * pi))], [.0125, .004]), (cl, '#9a8a68')[i % 2], .026, 'concha', .0020,
            tomba=.04, red=.003, omb=.004) for i, x in enumerate(np.linspace(.200, .368, 14))]
    membro(L, [(.215, .600), (.250, .545), (.330, .520), tuple(at(.525))], [.066, .056, .044, .034], c, .026, sombra=s)
    C_ = cv([(.180, .600), (.235, .655), (.310, .650), (.350, .600), (.345, .520), (.340, .480), (.215, .485), (.150, .400), (.125, .440), (.150, .53)], 8)
    pano(L, C_, '#7a2f22', .028, ([(.225, .63), (.200, .54), (.165, .44)], [(.262, .64), (.250, .55), (.235, .49)], [(.305, .63), (.310, .55), (.300, .49)]), '#34100c')
    [L.ouro(bola(x, y, .0052), .036, .002, tomba=0, red=.003, omb=.004) for x, y in ab([(.216, .492), (.280, .488), (.338, .488)], 5)]
    L.peca(mo.fita(ab([(.208, .497), (.285, .490), (.348, .497)], 7), .017), FOLHA_OURO, .034, 'ouro', .0024, tomba=0, red=.004, omb=.008)
    H = busto(L, .292, .732, .172, 'escura', -.10, z0=.026); H.peca(cv([(-.18, -.22), (-.26, -.60), (.22, -.60), (.17, -.26)], 6), c, .0, 'concha', .003, tomba=0, red=.006, omb=.012)
    rosto(H, 'escura', .98, (.14, -.10), .82, .84, (.05, .04, .025, .03), 'reta', .75, 1.12, 1.15, '#6b5638', 1.02, '#4a4540', '#8a4a3c', .040)
    for i in range(24):
        a = pi * (.10 + 1.24 * i / 23)
        cacho(H, -.03 + cos(a) * .355, .14 + sin(a) * .37 - max(0, a - pi) * .28, .066, mix('#3a3632', '#a8a298', (i * 37 % 10) / 14), 1 if i % 2 else -1, .016, i, '#b8b2a6')
    for lin in range(3):
        for i in range(12 - lin):
            a = -2.80 + (2.76 - .3 * lin) * i / (11 - lin) + .15 * lin
            cacho(H, .02 + cos(a) * (.315 - .075 * lin), -.20 + sin(a) * (.315 - .06 * lin) * (1 if lin < 2 else 1.05), .050, mix('#4a4540', '#c8c2b4', ((i * 13 + lin * 7) % 10) / 13),
                    1 if (i + lin) % 2 else -1, .018 + .0004 * lin, i, '#c8c2b4') if lin == 0 or abs(a + 1.45) < 1.05 else None
    orelha(H, -.33, -.05, .18, 'escura'); f = ab([(-.41, .22), (-.12, .37), (.16, .385), (.355, .27)], 9); H.peca(mo.fita(f, .085), '#c23a24', .026, 'pedra', .003, tomba=0, red=.004, omb=.009)
    H.peca(mo.fita(ab([(-.40, .22), (-.58, .10), (-.62, -.16)], 7), [.07, .09, .05]), '#c23a24', .010, 'pedra', .003, tomba=0, red=.005, omb=.009)
    L.peca(mo.fita(pau, [.0155, .0175]), '#a9793f', .046, 'pedra', .0034, tomba=0, red=.007, omb=.012)
    [L.risca([tuple(at(y) + [-.008, .0]), tuple(at(y + .006) + [.008, .0])], .0030, '#4a2c12') for y in np.arange(.06, .93, .062)]
    membro(L, [(.332, .612), (.392, .560), (.412, .615), tuple(at(.655) + [.012, -.010])], [.062, .056, .044, .034], c, .048, sombra=s, lado=-1)
    for y, z, g in ((.665, .054, .10), (.527, .050, -.05)): punho_(L, *at(y), .056, 'escura', g, z=z)
    # the near wall of the boat, sewn planks, a gold eye at the prow; the one lamp
    L.peca(casco, '#7a5230', .040, 'pedra', .0050, tomba=0, red=.012, omb=.035)
    with L.dentro(casco):
        [L.risca(ab([(.05, .33 - d), (.14, .272 - d), (.30, .245 - d), (.48, .243 - d), (.62, .262 - d), (.72, .33 - d)], 9), .0040, '#2c1a0c') for d in (.0, .026)]
        L.sombra(mo.fita(ab([(.05, .29), (.14, .235), (.30, .205), (.50, .200), (.66, .24), (.75, .33)], 9), .05), '#1c0f08', .6, .014)
    L.peca(mo.fita(ab([(.062, .372), (.130, .322), (.250, .291), (.420, .287), (.570, .292), (.665, .318), (.730, .380)], 10), .019), '#c9a468', .046, 'pedra', .0030, tomba=0, red=.006, omb=.010)
    [L.risca([(x, .284 + .9 * (x - .40) ** 2 * (1 if x > .4 else .75)), (x + .008, .264 + .9 * (x - .40) ** 2 * (1 if x > .4 else .75))], .0044, '#efe0b8') for x in np.arange(.14, .67, .030)]
    for sx, x in ((-1, .035), (1, .752)):
        L.peca(mo.fita(mo.espiral(x + sx * -.018, .436, .022, .006, 0 if sx > 0 else pi, 1.15 * sx, 40), [.018, .014, .010]), '#c9a468', .047, 'pedra', .0030, tomba=0, red=.005, omb=.008)
    L.forma(bola(.655, .287, .015, .010), CONCHA, .052, .002, .004, linha=(.0026, BETUME)); L.forma(bola(.657, .287, .007), LAPIS, .054, .001, .003)
    T.sombra(bola(.700, .452, .085), '#ff9a2e', .50, .035); L.peca(mo.fita(ab([(.735, .425), (.742, .49), (.720, .525), (.700, .515)], 7), .008), '#c9a468', .046, 'pedra', .0022, tomba=0)
    L.ouro(cv([(.672, .452), (.728, .452), (.720, .430), (.700, .420), (.680, .430)], 5), .050, .003, tomba=0, red=.006, omb=.010); L.linha([(.700, .515), (.680, .455)], .0024, FOLHA_OURO)
    L.linha([(.700, .515), (.721, .455)], .0024, FOLHA_OURO)
    for q, cc in ((1., '#f0761e'), (.62, '#ffc23e'), (.32, '#fff4c2')):
        L.forma(mo.poe(cv([(-.012, 0), (-.013, .012), (.0, .042), (.012, .014), (.011, 0), (0, -.006)], 6), .700, .456, 0, q), cc, .054, .002, .006)
    return pronta(T)


def zigurate():
    """The house that goes up by seven colours: the people climb with lamps, the last fire burns among inlaid stars."""
    T = Embutido(BETUME, 38); r = T.rng; L = T.em(0, 0, 1)
    ceu = lambda x, y: (mix('#3563b8', '#0e1c4c', float(np.clip((hypot(x - .42, (y - .74) * 1.1) - .08) / .50 + r.normal(0, .07), 0, 1))), 'lapis')
    tesselas(T, 0, 0, .8, .9, .0245, LAPIS, .0, (.42, .74), mat='lapis', troca=ceu)
    est = [(.245, .815, .017), (.170, .660, .013), (.090, .560, .015), (.300, .700, .009), (.560, .835, .016), (.640, .735, .012), (.735, .640, .016), (.545, .690, .009), (.045, .440, .011),
            (.690, .520, .010), (.765, .455, .012), (.225, .560, .009), (.610, .610, .009), (.130, .775, .008)]
    for a, b in ((0, 1), (1, 2), (2, 8), (4, 5), (5, 6), (6, 9), (3, 1)): p, q = np.array(est[a][:2]), np.array(est[b][:2]); L.linha([p + (q - p) * .14, p + (q - p) * .86], .0022, '#9fb6d8', .3)
    for x, y, q in est:
        L.ouro([(x + cos(a) * q * (1 if i % 2 == 0 else .38), y + sin(a) * q * (1 if i % 2 == 0 else .38)) for i, a in enumerate(np.arange(16) * pi / 8 + pi / 2)], .005, .0024, tomba=0, red=.003,
                omb=.006)
    M = np.array([.690, .775]); a = np.linspace(-2.9, .35, 30)
    L.peca(np.vstack([np.stack([M[0] + np.cos(a) * .046, M[1] + np.sin(a) * .046], 1), np.stack([M[0] - .010 + np.cos(a[::-1]) * .034, M[1] + .016 + np.sin(a[::-1]) * .036], 1)]), NACAR, .006,
            'concha', .0034, tomba=0, red=.005, omb=.010)
    # the seven tiers: a corner towards us, the long face lit, the short one in shade
    cx, E_ = .415, .62; alt = [.118, .096, .086, .078, .070, .062, .054]; h = [.395, .325, .264, .210, .162, .120, .084]; z = np.concatenate([[.135], .135 + np.cumsum(alt)])
    cor = [('#efe3c6', 'concha'), ('#3a3230', 'pedra'), ('#c2412a', 'pedra'), ('#2f9aa6', 'pedra'), ('#e2892c', 'pedra'), ('#d5dbe0', 'concha'), (FOLHA_OURO, 'ouro')]
    canto = lambda i, j: (np.array([cx - h[i], z[j] + .02 * h[i]]), np.array([cx + .30 * h[i], z[j] - .30 * h[i]]), np.array([cx + h[i], z[j] + .10 * h[i]]))
    L.sombra(np.vstack([canto(0, 0)[0] - [.05, .02], canto(0, 0)[1] - [0, .05], canto(0, 0)[2] + [.05, -.02], canto(0, 0)[2] + [.0, .05], canto(0, 0)[0] + [0, .05]]), '#05070f', .8, .03)
    for i in range(7):
        A, B, C = canto(i, i); U = np.array([0, alt[i]]); Az, Bz, Cz = canto(i, i + 1); c, m = cor[i]; fio_ = mix(c, '#000000', .75) if m != 'ouro' else '#4a3210'
        L.peca([A, B, C, Cz, (A + C) / 2 + [(cx - (A + C)[0] / 2) * 0, alt[i] + .34 * h[i]], Az], mix(c, '#2a2030', .55), .010 + .003 * i, 'pedra', .0046, tomba=0, red=.004, omb=.02)
        n = 5 if i == 0 else 4 if i < 4 else 3
        for (P0, P1, esc, larg) in ((A, B, 0., .034), (B, C, .40, .030)):
            w = float(np.hypot(*(P1 - P0))); k = max(2, int(w / larg))
            for q in range(n):
                for t in range(k + q % 2):
                    u0, u1 = np.clip([(t - .5 * (q % 2)) / k, (t + 1 - .5 * (q % 2)) / k], 0, 1); f = lambda u, v: P0 + (P1 - P0) * u + U * (.02 + v * .84)
                    L.peca([f(u0 + .003, q / n + .012), f(u1 - .003, q / n + .012), f(u1 - .003, (q + 1) / n - .012), f(u0 + .003, (q + 1) / n - .012)],
                            mix(mix(c, ('#ffffff', '#5a3a20')[int(r.integers(2))], r.uniform(0, .16)), '#0c1030', esc), .013 + .003 * i, m, .0022, tomba=.05, red=.003, omb=.006)
            f = lambda u, v: P0 + (P1 - P0) * u + U * (.86 + v * .14)
            L.peca([f(0, 0), f(1, 0), f(1, 1.05), f(0, 1.05)], mix(('#c9a04a', CONCHA, '#c9a04a', CONCHA, LAPIS, CORNAL, CORNAL)[i], '#0c1030', esc * .8), .0145 + .003 * i, 'pedra', .0024, tomba=0,
                    red=.003, omb=.006)
        # little trees on the terraces, where there is room
        if i in (0, 1, 2):
            [(L.peca(mo.fita([p, p + [0, .024]], .005), '#5a3a1c', .020 + .003 * i, 'pedra', .0014, tomba=0),
                    L.peca(bola(p[0], p[1] + .032, .014 - .001 * i, .016), mix(MALAQ, '#0c2a1c', .2), .022 + .003 * i, 'pedra', .0022, tomba=0, red=.005, omb=.010)) for u in (.06, .17,
                    .88) for p in [Az + (Bz - Az) * u + [.004, .000]]]
    # the stair, straight up the long face
    meio = lambda i, j, u=.52: canto(i, j)[0] * (1 - u) + canto(i, j)[1] * u; p0 = meio(0, 0) + [-.034, -.105]; tr = [p0] + [meio(i, i + 1) + [-.004, -.010] for i in range(6)]; tr = np.array(tr)
    P = np.vstack([np.linspace(a, b, 40)[:-1] for a, b in zip(tr[:-1], tr[1:])] + [tr[-1:]]); s_ = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
    at = lambda t: np.array([np.interp(t * s_[-1], s_, P[:, k]) for k in (0, 1)]); lg = lambda t: .052 * (1 - t) + .013
    d = np.array([.93, -.20]); lado = lambda t, e: at(t) + d * lg(t) * e; tt = np.linspace(0, 1, 40)
    L.peca([lado(t, -1.22) for t in tt] + [lado(t, 1.22) for t in tt[::-1]], '#8a5a34', .036, 'pedra', .0040, tomba=0, red=.008, omb=.014); n = 44
    for i in range(n):
        a_, b_ = i / n, (i + .86) / n
        L.peca([lado(a_, -.86), lado(a_, .86), lado(b_, .86), lado(b_, -.86)], mix('#f0e2c0', '#c9a060', .5 * (i % 2)), .0385, 'concha', .0016, tomba=.03, red=.0022, omb=.004)
    for e in (-1.05, 1.05): L.peca(mo.fita([lado(t, e) for t in tt], lambda t: .012 * (1 - t) + .004), '#d9b06a', .040, 'pedra', .0022, tomba=0, red=.004, omb=.006)
    # the climbers, each with a lamp
    for t, e, c in ((.035, -.45, CORNAL), (.085, .42, '#2f8a5e'), (.165, -.20, LAPIS), (.25, .45, '#e2892c'), (.325, -.40, CONCHA), (.42, .25, CORNAL), (.52, -.25, FAIANCA), (.62, .2, '#e2892c'),
            (.73, .0, CORNAL), (.86, .1, CONCHA)):
        o = lado(t, e); k = .058 * (1 - t) + .021; K = L.em(o[0], o[1], k); K.z0 += .044; K.f = .7
        K.peca(cv([(-.24, .0), (.24, .0), (.20, .55), (.10, .74), (-.10, .74), (-.20, .55)], 6), c, .0, 'concha' if c == CONCHA else 'pedra', .0026, tomba=0, red=.005, omb=.010)
        K.peca(bola(0, .88, .15), '#2a1a12', .003, 'pedra', .0020, tomba=0, red=.004, omb=.007); K.peca(mo.fita([(.12, .60), (.36, .74)], .10), '#a86a40', .004, 'concha', .0016, tomba=0)
        q = K.p([(.40, .86)])[0]; T.sombra(bola(q[0], q[1], k * .55), '#ffb03a', .55, k * .16)
        K.forma(cv([(.30, .78), (.32, .92), (.41, 1.16), (.50, .92), (.51, .78)], 5), ('#fff6cc', '#f08a1e', (.41, .86), .20), .006, .002, .004)
    # the house of the top and its fire
    A, B, C = canto(6, 7); G_ = (A + C) / 2 + [.004, .0]; T.sombra(bola(G_[0], G_[1] + .100, .165), '#ff9a2e', .55, .050)
    for i in range(14):
        a = pi * (.02 + .96 * i / 13); L.peca(mo.poe([(.108, -.0050), (.150 + .024 * (i % 2), 0), (.108, .0050)], G_[0], G_[1] + .075, a), FOLHA_OURO, .008, 'ouro', .0022, tomba=0, red=.003, omb=.005)
    L.peca(cv([(G_[0] - .044, G_[1] - .012), (G_[0] + .044, G_[1] - .012), (G_[0] + .054, G_[1] + .030), (G_[0] - .054, G_[1] + .030)], 3), FOLHA_OURO, .034, 'ouro', .0036, tomba=0, red=.007,
            omb=.014)
    [L.peca(bola(G_[0] + x, G_[1] + .008, .0072), (CORNAL, LAPIS)[i % 2], .042, 'pedra', .0016, tomba=0, red=.003, omb=.004) for i, x in enumerate((-.030, -.010, .010, .030))]
    for q, cc, z_ in ((1., '#e2501a', .036), (.74, '#f7931e', .038), (.48, '#ffd04a', .040), (.24, '#fffbe0', .042)):
        L.peca(mo.poe(cv([(-.044, 0), (-.052, .030), (-.030, .062), (-.034, .092), (-.010, .078), (.004, .150), (.022, .090), (.038, .102), (.036, .062), (.052, .030), (.042, 0), (0, -.010)], 7),
                G_[0], G_[1] + .030, 0, q), cc, z_, 'pedra', .0024, tomba=0, red=.005, omb=.010)
    return pronta(T)


def _deuses():
    """The first shapes of the gods, each cut from one leaf of gold: a drawing (K: a place two units high, its middle at 0) for each."""
    O = lambda K, a, z=.0: K.ouro(a, .001 + z, .0030, tomba=0, red=.0045, omb=.010); R_ = lambda K, pts, w=.07: K.linha(pts, w, '#5a3c12', .4)
    def estrela_(K):
        O(K, [(cos(a) * q, sin(a) * q) for i, a in enumerate(np.arange(16) * pi / 8 + pi / 2) for q in [1. if i % 4 == 0 else .82 if i % 2 == 0 else .34]])
        K.peca(bola(0, 0, .24), LAPIS, .004, 'pedra', .0018, tomba=0, red=.003, omb=.006)
    def lua(K):
        a = np.linspace(pi * 1.02, pi * 1.98, 30); O(K, np.vstack([np.stack([np.cos(a) * .95, .30 + np.sin(a) * .85], 1), np.stack([np.cos(a[::-1]) * .72, .42 + np.sin(a[::-1]) * .55], 1)]))
        O(K, bola(0, .38, .32)); R_(K, bola(0, .38, .20, n=20))
    def sol(K):
        O(K, bola(0, 0, .52)); [O(K, mo.poe(cv([(.56, -.14), (.72, -.05), (.98, 0), (.72, .05), (.56, .14)], 4), 0, 0, i * pi / 4)) for i in range(8)]
        [R_(K, mo.poe(ab([(.08, 0), (.20, .07), (.32, -.05), (.44, .02)], 5), 0, 0, i * pi / 2 + pi / 4)) for i in range(4)]
    def touro(K):
        O(K, cv([(.98, .28), (.92, .48), (.74, .56), (.80, .92), (.62, .60), (.40, .52), (-.30, .46), (-.72, .40), (-.80, -.10), (-.76, -.80), (-.54, -.80), (-.50, -.18), (.26, -.14), (.30, -.80),
                (.52, -.80), (.54, -.04), (.66, .16), (.84, .14)], 6))
        O(K, mo.fita(ab([(-.72, .36), (-.98, .10), (-.92, -.40)], 6), [.10, .08, .14])); R_(K, ab([(.50, .48), (.40, .20), (.50, -.10)], 6)); R_(K, bola(.76, .40, .03, n=8), .06)
    def aguia(K):
        for d in (-1, 1):
            O(K, [(d * .14, .30), (d * .50, .56), (d * .98, .62), (d * .94, .30), (d * .84, .34), (d * .80, .02), (d * .70, .08), (d * .62, -.20), (d * .50, -.12), (d * .40, -.36), (d * .14, -.20)])
            [R_(K, [(d * (.26 + .16 * i), .30 + .06 * i), (d * (.40 + .16 * i), -.04 + .10 * i)]) for i in range(4)]
            O(K, mo.fita(ab([(d * .10, -.40), (d * .22, -.70), (d * .34, -.92)], 5), [.14, .10, .16]))
        O(K, cv([(-.18, .30), (.18, .30), (.20, -.20), (.12, -.60), (.0, -.94), (-.12, -.60), (-.20, -.20)], 6))
        O(K, cv([(-.24, .30), (-.30, .66), (-.16, .90), (.16, .90), (.30, .66), (.24, .30), (.0, .20)], 6)); [R_(K, bola(d * .11, .62, .02, n=8), .07) for d in (-1, 1)]
        R_(K, [(-.10, .40), (.10, .40)], .06)
    def serpente(K):
        P = mo.espiral(-.05, -.25, .72, .16, -.55, 1.9, 90); O(K, mo.fita(np.vstack([P[::-1][:-1], ab([P[0], (.72, -.10), (.50, .42), (.42, .74)], 8)]), lambda t: .07 + .17 * min(1, t * 1.6)))
        O(K, cv([(.26, .66), (.40, .96), (.70, .92), (.98, .72), (.80, .62), (.55, .60)], 6)); O(K, mo.fita(ab([(.46, .88), (.30, 1.04), (.10, 1.02)], 5), [.10, .07, .02]))
        R_(K, bola(.60, .79, .03, n=8), .07)
    def coroa(K):
        [O(K, mo.fita(ab([(d * .04, -.34 + .34 * j), (d * (.62 - .10 * j), -.30 + .34 * j), (d * (.80 - .14 * j), .06 + .34 * j), (d * (.58 - .10 * j), .30 + .30 * j)], 9), [.20, .19, .14, .03]),
                .001 * j) for j in range(3) for d in (-1, 1)]
        O(K, cv([(-.22, -.40), (.22, -.40), (.18, .50), (0, .86), (-.18, .50)], 6), .004); O(K, quadro(-.72, -.82, .72, -.48, .06), .004)
        [K.peca(bola(x, -.65, .09), (CORNAL, LAPIS)[i % 2], .009, 'pedra', .0014, tomba=0, red=.002, omb=.004) for i, x in enumerate((-.5, -.25, 0, .25, .5))]
    def sabio(K):
        O(K, cv([(-.10, .98), (.30, .92), (.48, .74), (.30, .70), (.26, .46), (.34, .20), (.30, -.62), (-.10, -.62), (-.34, -.96), (-.62, -.90), (-.46, -.56), (-.44, .30), (-.36, .74)], 7))
        O(K, mo.fita(ab([(.24, .30), (.52, .14), (.74, .44)], 6), [.18, .14, .12])); O(K, cv([(.66, .44), (.76, .80), (.88, .46), (.77, .36)], 5))
        [R_(K, ab([(-.42, .30 - .24 * i), (-.18, .20 - .24 * i), (.02, .30 - .24 * i)], 5)) for i in range(4)]; R_(K, bola(.06, .80, .02, n=8), .07)
    def dama(K):
        O(K, [(-.12, .10), (.12, .10), (.62, -.92), (-.62, -.92)]); [R_(K, [(-.22 - .11 * i, -.14 - .22 * i), (.22 + .11 * i, -.14 - .22 * i)]) for i in range(4)]
        O(K, cv([(-.22, .46), (.22, .46), (.13, .06), (-.13, .06)], 4)); O(K, bola(0, .66, .16, .19)); O(K, [(-.20, .82), (.20, .82), (.24, 1.0), (.0, .92), (-.24, 1.0)])
        [O(K, mo.fita(ab([(d * .16, .40), (d * .50, .34), (d * .56, .66)], 7), [.14, .11, .10])) for d in (-1, 1)]
        [O(K, mo.fita(ab([(d * .44, .52), (d * .60, .74), (d * .46, .90), (d * .70, .98)], 8), [.05, .08, .07, .10])) for d in (-1, 1)]
    def trovao(K):
        O(K, cv([(-.20, .44), (.16, .44), (.16, .02), (.30, -.40), (-.36, -.40), (-.20, .02)], 5)); O(K, mo.fita([(-.18, -.38), (-.36, -.90), (-.16, -.92)], .16))
        O(K, mo.fita([(.10, -.38), (.36, -.86), (.56, -.88)], .16)); O(K, bola(.0, .64, .16, .18)); O(K, [(-.18, .76), (.18, .76), (.12, 1.0), (-.12, 1.0)])
        O(K, mo.fita(ab([(-.14, .38), (-.50, .40), (-.54, .74)], 7), [.15, .12, .11])); O(K, [(-.60, .70), (-.40, .98), (-.52, .98), (-.34, 1.26), (-.80, .92), (-.64, .92), (-.80, .70)])
        O(K, mo.fita(ab([(.12, .36), (.46, .20), (.78, .36)], 7), [.15, .12, .10])); [R_(K, [(-.28, -.10 - .14 * i), (.24, -.10 - .14 * i)]) for i in (0, 1)]
    def grao(K):
        O(K, mo.fita([(0, -.98), (0, .70)], .09)); [O(K, mo.poe(cv([(-.30, 0), (0, .15), (.36, 0), (0, -.13)], 5), d * .20, -.10 + .25 * i, pi / 2 - d * .60)) for i in range(4) for d in (-1, 1)]
        O(K, cv([(-.12, .78), (0, 1.12), (.12, .78), (0, .62)], 5)); [O(K, mo.fita(ab([(0, -.85), (d * .30, -.55), (d * .50, -.60)], 6), [.05, .14, .02])) for d in (-1, 1)]
    def torre(K):
        [O(K, caixa(-.92 + .19 * i, -.80 + .33 * i, .92 - .19 * i, -.52 + .33 * i), .0006 * i) for i in range(4)]; O(K, [(-.10, -.80), (.10, -.80), (.06, .50), (-.06, .50)], .005)
        O(K, cv([(-.18, .52), (0, 1.02), (.18, .52), (0, .44)], 5))
    def barca(K):
        O(K, cv([(-.98, .10), (-.76, -.34), (-.30, -.56), (.30, -.56), (.76, -.34), (.98, .10), (.70, -.12), (.0, -.22), (-.70, -.12)], 6))
        O(K, cv([(-.26, .44), (.06, .44), (.16, -.20), (-.36, -.20)], 4)); O(K, bola(-.10, .64, .16, .18)); O(K, mo.fita([(.34, 1.0), (.16, -.90)], .07))
        O(K, mo.fita(ab([(.0, .36), (.16, .22), (.26, .36)], 5), .10)); R_(K, ab([(-.66, -.30), (0, -.42), (.66, -.30)], 6))
    def leao(K):
        O(K, cv([(-.70, .30), (.10, .34), (.30, .20), (.34, -.80), (.56, -.80), (.60, .10), (.42, .42), (-.20, .50), (-.76, .44), (-.84, -.10), (-.80, -.80), (-.56, -.80), (-.52, -.12), (-.30, -.10),
                (.20, -.10)], 5))
        [O(K, mo.poe(cv([(.22, -.10), (.44, 0), (.22, .10)], 4), .50, .46, a)) for a in np.arange(9) * 2 * pi / 9]; O(K, bola(.50, .46, .28), .002); R_(K, bola(.44, .52, .02, n=8), .06)
        R_(K, bola(.58, .52, .02, n=8), .06); R_(K, ab([(.42, .36), (.50, .32), (.60, .36)], 5), .05); O(K, mo.fita(ab([(-.76, .34), (-1.0, .56), (-.80, .86)], 7), [.08, .07, .16]))
    return [barca, dama, touro, sabio, sol, trovao, estrela_, coroa, lua, aguia, serpente, torre, grao, leao]


def primeira():
    """The First Tablet: a lump of raw clay with one thumb in it, a grain beside it, on an open palm; out of the mark, in gold, all the gods."""
    T = Embutido('#0c0705', 39); r = T.rng; L = T.em(0, 0, 1); O_ = np.array([.405, .270]); C = (.405, .290)
    def raio(x, y):  # a sun laid in stone: long rays that die before they reach the gods
        d, a = hypot(x - C[0], y - C[1]), atan2(y - C[1], x - C[0]); v = float(np.clip(1 - (d - .13) / (.33 if cos(20 * a + .6) > 0 else .10) + r.normal(0, .06), 0, 1))
        return (mix('#1c0d08', '#b4521a', v * 2) if v < .5 else mix('#b4521a', '#ffd06a', v * 2 - 1)), 'pedra'
    fundo_(T, '#8a5428', '#120906', C, .0200, troca=raio)
    # the gods in their arch, each at the end of its thread
    D = [f for f in _deuses() if f.__name__ not in ('barca', 'torre', 'leao')]; n = len(D)
    for i, f in enumerate(D):
        a = pi * (1.06 - 1.12 * i / (n - 1)); p = np.array([C[0] + cos(a) * .325, C[1] + .035 + sin(a) * .432]); k = .062; d = p - O_; l = hypot(*d); m = int((l - .16) / .0150)
        for j in range(m):
            u = (.105 + j * .0150) / l; q = O_ + d * u + np.array([-d[1], d[0]]) * .06 * sin(u * pi) * (1 if a > pi / 2 else -1)
            T.peca(bola(q[0], q[1], .0028 + .0018 * u, n=10), FOLHA_OURO, .003, 'ouro', .0012, 0, .0018, .0035)
        T.sombra(bola(p[0], p[1], k * 1.15), '#1a0d06', .75, .018); T.sombra(bola(p[0], p[1], k * .95), '#d98a2a', .55, .018); K = T.em(p[0], p[1], k); K.z0 = .007; K.f = .72; f(K)
    # the hand, open; someone else's now
    H_ = lambda q: (np.asarray(q, float) - [.405, .10]) * [1.30, 1.04] + [.405, .07]
    c, s, sg = PELE['morena']; lz = mix(c, '#ffffff', .12)
    membro(L, [(.420, -.12), (.412, -.02), (.405, .10)], [.200, .185, .215], c, .014, sombra=s)
    dd = [((.318, .345), (.292, .445), (.282, .535), .050), ((.374, .372), (.366, .485), (.366, .592), .053), ((.432, .372), (.440, .480), (.448, .580), .052),
            ((.486, .345), (.510, .435), (.530, .515), .046)]
    for j, (P0, P1, P2, w) in enumerate(dd):
        P = ab([H_(P0), H_(P1), H_(P2)], 12); w *= 1.30; P0, P2 = H_(P0), H_(P2); f = mo.fita(P, [w * 1.04, w * 1.02, w * .98, w * .92, w * .80, w * .56])
        L.peca(f, c, .016 + .0004 * j, 'concha', .0044, tomba=0, red=.012, omb=.020); at = lambda u, P=P: P[int(np.clip(u, 0, 1) * (len(P) - 1))]; d = (np.array(P2) - P0) / hypot(*(np.array(P2) - P0))
        v = np.array([-d[1], d[0]])
        with L.dentro(f):
            L.sombra(mo.fita(P - v * w * .42 * (1 if j < 2 else -1) * -1, w * .30), s, .55, .006); [L.sombra(mo.fita([at(u) - v * w * .5, at(u) + v * w * .5], .012), s, .55, .004) for u in (.30, .64)]
            L.sombra(bola(*at(.88), w * .30), sg, .40, .006)
        for u in (.29, .31, .63, .65): L.risca(ab([at(u) - v * w * .36, at(u) - d * .0025, at(u) + v * w * .36], 5), [.0006, .0022, .0006], mix(s, FIO, .5), .8)
        for u in (.16, .46, .84): L.incha(bola(*at(u), w * .30, w * .38, atan2(d[1], d[0]) - pi / 2), .005, .009)
    M_ = cv(H_([(.330, .100), (.300, .170), (.278, .250), (.284, .330), (.330, .372), (.405, .392), (.480, .374), (.520, .330), (.520, .240), (.500, .160), (.478, .090), (.405, .070)]), 9)
    L.peca(M_, c, .020, 'concha', .0044, tomba=0, red=.014, omb=.040)
    pol = ab(H_([(.345, .130), (.275, .205), (.205, .285), (.170, .372)]), 12); fp = mo.fita(pol, [.110, .118, .090, .075, .067, .044])
    L.peca(fp, c, .022, 'concha', .0044, tomba=0, red=.014, omb=.026)
    with L.dentro(fp):
        L.sombra(mo.fita(pol + [-.022, -.010], .022), s, .6, .007); L.sombra(bola(*H_((.178, .345)), .020), '#c9a06a', .75, .008)
        L.sombra(mo.fita(H_([(.180, .292), (.225, .315)]), .012), s, .5, .004)
    for q in ([(.186, .296), (.214, .312)], [(.189, .290), (.217, .306)]): L.risca(H_(q), .0024, mix(s, FIO, .5), .7)
    with L.dentro(M_):
        L.sombra(ab(H_([(.33, .10), (.30, .20), (.27, .33), (.24, .2), (.28, .05)]), 5), s, .5, .012); L.sombra(bola(*H_((.50, .18)), .036, .070), sg, .35, .018)
        L.sombra(bola(*O_, .165, .135), s, .85, .014); L.sombra(mo.fita(ab(H_([(.30, .355), (.40, .378), (.51, .352)]), 7), .016), sg, .35, .007)
    for q, w in (([(.302, .300), (.350, .215), (.365, .110)], .0040), ([(.520, .305), (.440, .345), (.330, .352)], .0032), ([(.296, .290), (.420, .205), (.505, .175)], .0030),
            ([(.33, .085), (.40, .078), (.47, .088)], .0030), ([(.335, .072), (.40, .064), (.475, .074)], .0024)):
        L.risca(ab(H_(q), 10), [.0008, w * 1.2, .0008], mix(s, FIO, .45), .8)
    L.incha(bola(*H_((.325, .180)), .046, .062, .5), .007, .020); L.incha(bola(*H_((.485, .190)), .030, .072), .006, .016)
    # the tablet: raw, a little crooked, its edges pinched by fingers; the one mark in the middle
    A = np.array([(-.50, .30), (-.22, .385), (.12, .37), (.46, .35), (.545, .08), (.52, -.26), (.24, -.375), (-.14, -.36), (-.47, -.33), (-.55, -.02)]) * [.86, 1.02]; K = L.em(O_[0], O_[1], .285, .06)
    K.z0 += .032; q = cv(A, 8); T.sombra(K.p(q * 1.10 + [0, -.05]), '#1a0c06', .55, .010); K.peca(q, '#e9d3a4', .002, 'barro', .0052, tomba=0, red=.018, omb=.032)
    with K.dentro(q): K.sombra(mo.fita(cv(A * .97, 8), .10), '#a07a48', .45, .035); K.sombra(bola(-.10, .16, .30, .12), '#fff3d6', .55, .06)
    for a, l in (((-.44, .14), .10), ((.40, -.20), .12), ((.30, .27), .08), ((-.34, -.24), .09)):
        K.risca(ab([a, (a[0] + l * .5, a[1] + .015), (a[0] + l, a[1] - .02)], 5), [.002, .009, .002], '#7a4c24', .7)
    mk = cv([(-.17, -.02), (-.14, .17), (.0, .235), (.14, .17), (.17, -.02), (.12, -.21), (.0, -.265), (-.12, -.21)], 9); K.incha(mk, -.012, .030); K.incha(_anel(mk, -.05), .0035, .012)
    with K.dentro(mk): K.sombra(mk + [-.03, .05], '#6e4420', .75, .030); K.sombra(bola(.06, -.13, .09, .08), '#f0c07a', .5, .030)
    for i in range(6): # the ridges of the thumb, broken where the skin was cracked
        t = .16 + .155 * i
        for a0, a1 in ((-.35, 1.35), (1.55, 2.85), (3.05, 5.75)):
            a = np.linspace(a0 + .13 * (i % 3), a1 + .11 * (i % 2), 26)
            K.risca(np.stack([np.cos(a) * .160 * t + .012 * (1 - t), -.015 + np.sin(a) * .238 * t - .055 * (1 - t)], 1), [.003, .013, .003], '#4e2c12', .9)
    for t in (.24, .55, .86):  # and in three of its ridges the gold is already running
        a = np.linspace(.5, 2.7 + 2.2 * t, 30)
        K.ouro(mo.fita(np.stack([np.cos(a) * .160 * t + .012 * (1 - t), -.015 + np.sin(a) * .238 * t - .055 * (1 - t)], 1), [.006, .020, .006]), .005, .0006, tomba=0, red=.0022, omb=.004)
    T.sombra(K.p(mk), '#ffb648', .30, .012)
    # the grain of barley, the other half of the bargain
    g = L.em(.505, .098, .044, .62); g.z0 += .036; T.sombra(g.p(bola(.05, -.18, .95, .50)), '#3a1c0c', .55, .006)
    g.peca(cv([(-1.0, .0), (-.55, .36), (.10, .44), (.72, .26), (1.05, .0), (.72, -.26), (.10, -.44), (-.55, -.36)], 7), '#eab84a', .001, 'pedra', .0032, tomba=0, red=.010, omb=.016)
    g.risca(ab([(-.85, .02), (.0, .06), (.95, .0)], 7), [.02, .10, .02], '#7a4a14'); [g.risca(ab([(-.7, .14 * d), (.1, .30 * d), (.85, .10 * d)], 7), [.01, .04, .01], '#b07a24', .7) for d in (-1, 1)]
    [g.linha(ab([(1.0, .02), (1.5, .10 + e * .3), (2.1, .15 + e)], 6), [.07, .02], '#f6d98a') for e in (-.18, .08, .34)]
    return pronta(T)


FAZ = dict(senhora=senhora, pazuzu=pazuzu, talo=talo, dumuzi=dumuzi, apkallu=apkallu, nisaba=nisaba, urshanabi=urshanabi, zigurate=zigurate, primeira=primeira)
if __name__ == '__main__': banca('classico', FAZ)
