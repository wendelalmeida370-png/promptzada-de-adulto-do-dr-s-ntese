# classico_c: the nine new tablets of the First Cities — the Lady of the serpents, Pazuzu, Talos, Dumuzi, the Fish-Sage, Nisaba, Urshanabi, the
# Ziggurat, and the relic, the First Tablet —, in inlay (the bench: classico_moldura; the faces: classico_rostos).
from classico_rostos import *
from classico_moldura import _anel, _canto

BRONZE, BRONZE2 = '#b9793c', '#6e4019'


# ------------------------------ limbs, hands, cloth ------------------------------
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
    c, s, _ = PELE[pele] if cor is None else cor; P = L.em(x, y, k, g, vira); P.peca(cv([(-.30, .56), (.30, .60), (.58, .30), (.60, -.20), (.42, -.58), (-.20, -.60), (-.46, -.2), (-.44, .3)], 6), mix(c, s, .30), z, 'concha', .0026, tomba=0, red=.005, omb=.010)
    for i in range(4): yy = .43 - .285 * i; P.peca(mo.fita(ab([(.44, yy + .03), (.02, yy + .035), (-.42 + .05 * abs(i - 1.2), yy - .01)], 6), [.27, .285, .24]), mix(c, s, .05 * i), z + .004, 'concha', .0022, tomba=0, red=.0045, omb=.007)
    P.peca(mo.fita(ab([(.54, .02), (.34, .36), (-.02, .50)], 6), [.30, .29, .22]), c, z + .008, 'concha', .0022, tomba=0, red=.0045, omb=.008); return P


def onda_(T, x0, x1, y0, h, n, cor, cor2, z=.003):
    """A band of running waves, each crest its own piece with its curl."""
    e = (x1 - x0) / n; T.peca(caixa(x0, y0 - .02, x1, y0 + h * .34), cor2, z, 'pedra', .0030, tomba=0); [T.linha([(x, y0 + h * k_ + .003 * sin(x * 50)) for x in np.linspace(x0, x1, 60)], .0022, mix(cor2, '#ffffff', .30), .3) for k_ in (.08, .20)]
    for i in range(-1, n + 1):
        x = x0 + i * e; cx, cy, r = x + e * .60, y0 + h * .64, h * .33; sobe = mo.bez((x - e * .30, y0 + h * .16), (x + e * .08, y0 + h * .12), (cx - r * 1.5, cy - r * .1), (cx - r * .72, cy + r * .72), 20)
        P = np.vstack([sobe[:-1], mo.espiral(cx, cy, r * 1.02, r * .18, 3 * pi / 4, -1.45, 50)]); T.peca(mo.fita(P, lambda t: h * .30 * (.30 + .70 * min(1, t / .30)) * (1 if t < .40 else max(.22, 1 - (t - .40) / .60 * .80))), cor, z + .003, 'concha' if cor in (CONCHA, NACAR) else 'pedra', .0030, tomba=0, red=.004, omb=.008)


def babados(L, y0, y1, w0, w1, n, paineis, cores, sag=.022, z=.010, curva_=.78, cordao=True, cx=0.):
    """A flounced skirt from the waist (y0, w0 wide) to the foot (y1, w1): n flounces, each cut in panels, the upper over the lower."""
    W = lambda y: (w0 + (w1 - w0) * np.clip((y0 - y) / (y0 - y1), 0, 1.2) ** curva_) / 2; e = (y0 - y1) / n
    for j in range(n - 1, -1, -1):
        a, b = y0 - j * e + e * .16, y0 - (j + 1) * e; wa, wb = W(min(a, y0)), W(b) * 1.03; S = lambda u, y, w, k=1.: (cx + u * w, y - sag * (1 - u * u) * k * (.4 + .6 * w / (w1 / 2))); m = paineis + j // 2
        for i in range(m):
            u0, u1 = -1 + 2 * i / m, -1 + 2 * (i + 1) / m; q = [S(u0, a, wa)] + [S(u, a, wa) for u in np.linspace(u0, u1, 4)[1:]] + [S(u, b - .003 * sin((u - u0) / (u1 - u0) * pi), wb) for u in np.linspace(u1, u0, 5)]; c = cores[(i + j * 2) % len(cores)]
            L.peca(q, c, z + (n - j) * .0022, 'lapis' if c in (LAPIS, LAPIS2) else 'concha' if c in (CONCHA, NACAR, CONCHA2) else 'pedra', .0026, tomba=.06, red=.0034, omb=.010)
            for k in (.33, .67): u = u0 + (u1 - u0) * k; L.risca([S(u, a - e * .30, wa + (wb - wa) * .3), S(u, b + e * .10, wb)], [.0006, .0022, .0010], mix(c, FIO, .6), .6)
        if cordao: L.ouro(mo.fita([S(u, b + .002, wb) for u in np.linspace(-1, 1, 40)], .0075), z + (n - j) * .0022 + .003, .0018, tomba=0, red=.003, omb=.004)


def serpe(L, pts, w, cor, cor2, z=.028, barriga=CONCHA2, cab=1., lingua=1, passo=None, olho=FOLHA_OURO):
    """A living serpent along its line, tail first: rings, a back of diamonds, a head with its eye and its tongue."""
    P = ab(pts, 14); n = len(P); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); W = np.interp(s / s[-1], [0, .25, .6, .92, 1], [w * .16, w * .62, w, w * .86, w * .66]); T_ = np.gradient(P, axis=0); T_ /= np.maximum(np.hypot(*T_.T)[:, None], 1e-9); N = np.stack([-T_[:, 1], T_[:, 0]], 1)
    f = mo.fita(P, W); L.peca(f, cor, z, 'pedra', .0032, tomba=0, red=.006, omb=.014); at = lambda u: (np.array([np.interp(u, s, P[:, k]) for k in (0, 1)]), np.array([np.interp(u, s, N[:, k]) for k in (0, 1)]), float(np.interp(u, s, W)))
    with L.dentro(f):
        L.sombra(mo.fita(P - N * W[:, None] * .40, W * .42), mix(cor, '#000000', .6), .6, w * .10); e = passo or w * .62; m = int(s[-1] / e)
        for i in range(m):
            p, v, ww = at((i + .5) * e); t = np.array([v[1], -v[0]]); L.peca([p - t * e * .44, p + v * ww * .30, p + t * e * .44, p - v * ww * .30], cor2, z + .0008, 'ouro' if cor2 == FOLHA_OURO else 'concha', .0012, tomba=.05, red=.0016, omb=.004); L.risca(ab([p + v * ww * .5 - t * e * .1, p + t * e * .52, p - v * ww * .5 - t * e * .1], 5), w * .045, mix(cor, '#000000', .6), .5)
    a = atan2(T_[-1, 1], T_[-1, 0]); H = L.em(P[-1, 0], P[-1, 1], w * 1.25 * cab, a)
    if lingua: H.linha(ab([(.95, -.05), (1.25, -.02), (1.42, .06)], 5), [.06, .05, .03], '#a8281a', .3); H.linha(ab([(1.25, -.02), (1.48, -.12)], 4), [.05, .03], '#a8281a', .3)
    h = cv([(-.18, .30), (.18, .44), (.55, .36), (.92, .12), (1.02, -.06), (.86, -.22), (.45, -.34), (.05, -.36), (-.18, -.28)], 6); H.peca(h, mix(cor, '#ffffff', .12), z + .003, 'pedra', .0030, tomba=0, red=.007, omb=.014); H.linha(ab([(1.0, -.08), (.70, -.13), (.35, -.10), (.12, -.20)], 6), [.02, .05, .05, .02], mix(cor, '#000000', .75), .7)
    H.forma(bola(.40, .13, .145), BREU, z + .003, .001, .003); H.forma(bola(.405, .135, .110), '#f0b23c', z + .0034, .003, .006); H.linha([(.42, .04), (.41, .23)], .05, BREU); H.mancha(bola(.36, .18, .03), '#fffdf0'); H.linha(ab([(.18, .24), (.42, .33), (.62, .22)], 5), [.02, .06, .02], mix(cor, '#000000', .7), .5); H.mancha(bola(.88, .05, .03), BREU); return P


def busto(L, x, y, k, pele, g=0., vira=False, z0=.008):
    """Where a figure's head goes: a place one head high, thin seams."""
    H = L.em(x, y, k, g, vira); H.z0 = L.z0 + z0; H.f = .62; return H


# ------------------------------ the tablets ------------------------------
def senhora():
    """The Lady of the serpents: red ground, the sea at her hem; one arm up, one out, a serpent waking in each hand, the cat on the crown."""
    T = Embutido(BETUME, 31); r = T.rng; fundo_(T, '#b03a20', '#5c150c', (.40, .66), .0235); onda_(T, -.02, .82, .02, .125, 7, NACAR, FAIANCA); L = T.em(.40, 0, 1); L.f = .85; c, s, sg = PELE['mel']; cab, luz = '#241612', '#6a4630'
    babados(L, .408, .010, .130, .640, 6, 9, (FAIANCA, CONCHA, '#c98a34', CONCHA2, LAPIS), .024, .006)
    # the apron, a netted leaf of shell
    A = cv([(-.092, .395), (-.112, .330), (-.092, .262), (-.045, .215), (0, .202), (.045, .215), (.092, .262), (.112, .330), (.092, .395), (0, .410)], 8); L.peca(A, CONCHA, .022, 'concha', .0036, tomba=0, red=.005, omb=.014)
    with L.dentro(A): [L.risca([(x - .12, .20), (x + .12, .44)], .0026, '#2f6f92', .7) for x in np.arange(-.24, .25, .032)]; [L.risca([(x + .12, .20), (x - .12, .44)], .0026, '#2f6f92', .7) for x in np.arange(-.24, .25, .032)]
    L.ouro(_anel(A, .0085), .024, .0018, tomba=0, red=.003, omb=.004)
    # hair behind the shoulders
    for sx in (-1, 1):
        for i in range(4): x = sx * (.050 + i * .020); L.peca(mo.fita(ab([(x * .9, .72), (x * 1.25, .64), (x * 1.5 + sx * .008, .575), (x * 1.55 - sx * .006, .52), (x * 1.7, .465 + .012 * i)], 10), [.034, .038, .034, .026, .008]), cab, .010 + .0006 * i, 'pedra', .0030, tomba=0, red=.005, omb=.012); L.risca(ab([(x * .9, .71), (x * 1.25, .64), (x * 1.5 + sx * .008, .575), (x * 1.55 - sx * .006, .52)], 9), [.001, .004, .001], luz, .7)
    # the arms: hers to our right goes up, the other out; the serpents pass behind the fingers
    E1, H1, E2, H2 = (.208, .468), (.238, .650), (-.222, .480), (-.268, .612)
    membro(L, [(.150, .505), E1, (.226, .560), H1], [.056, .058, .048, .036], c, .016, sombra=s); membro(L, [(-.150, .515), E2, (-.252, .545), H2], [.056, .056, .046, .036], c, .016, sombra=s, lado=-1)
    serpe(L, [(.325, .400), (.352, .470), (.318, .545), (.268, .590), (.236, .655), (.206, .730), (.232, .790), (.288, .792), (.318, .752)], .036, '#2f7d62', FOLHA_OURO, .024); serpe(L, [(-.180, .388), (-.262, .372), (-.318, .425), (-.300, .515), (-.272, .600), (-.288, .672), (-.250, .712), (-.200, .700), (-.168, .672)], .036, '#2f7d62', FOLHA_OURO, .024)
    punho_(L, H1[0], H1[1] + .008, .056, 'mel', .38, z=.030); punho_(L, H2[0], H2[1] + .006, .056, 'mel', .15, True, z=.030)
    for (x, y), g in (((.224, .545), 1.38), ((-.250, .540), 1.86)): L.ouro(mo.poe([(-.007, -.027), (.007, -.027), (.007, .027), (-.007, .027)], x, y, g), .025, .002, tomba=0)
    # the jacket, closed to the neck and laced; its sleeves
    az, az2 = '#2a5a9c', '#152f5c'
    for sx in (1, -1): f = cv([(sx * .070, .588), (sx * .135, .572), (sx * .188, .515), (sx * .205, .452), (sx * .160, .438), (sx * .120, .470), (sx * .080, .500)], 8); pano(L, f, az, .018, ([(sx * .10, .56), (sx * .15, .53), (sx * .18, .47)], [(sx * .10, .52), (sx * .14, .49)]), az2); L.ouro(mo.fita([(sx * .206, .466), (sx * .156, .447)], .014), .021, .002, tomba=0); [L.mancha(mo.poe([(-.006, 0), (0, .009), (.006, 0), (0, -.009)], sx * (.122 + .02 * i), .552 - .024 * i), FOLHA_OURO) for i in range(3)]
    B = cv([(-.075, .592), (0, .578), (.075, .592), (.108, .560), (.098, .500), (.072, .440), (.062, .405), (0, .398), (-.062, .405), (-.072, .440), (-.098, .500), (-.108, .560)], 8); pano(L, B, az, .020, ([(-.075, .545), (-.060, .48), (-.05, .42)], [(.075, .545), (.060, .48), (.05, .42)]), az2, .005)
    L.incha(bola(-.046, .505, .034, .034), .007, .016); L.incha(bola(.046, .505, .034, .034), .007, .016); F_ = cv([(-.030, .584), (.030, .584), (.026, .50), (.020, .405), (-.020, .405), (-.026, .50)], 6); L.peca(F_, CONCHA, .021, 'concha', .0024, tomba=0, red=.003, omb=.008); L.incha(bola(-.03, .505, .03, .03), .004, .012); L.incha(bola(.03, .505, .03, .03), .004, .012)
    for i in range(6): y = .565 - i * .028; L.linha([(-.024, y), (.022, y - .016)], .0042, FOLHA_OURO, .4); L.linha([(.024, y), (-.022, y - .016)], .0042, FOLHA_OURO, .4)
    for sx in (1, -1): L.ouro(mo.fita(ab([(sx * .036, .588), (sx * .031, .50), (sx * .025, .405)], 8), .007), .025, .0015, tomba=0)
    for d, cr in ((.0, LAPIS), (-.020, FOLHA_OURO), (-.038, CORNAL)): L.peca(mo.fita(ab([(-.078, .418 + d), (0, .404 + d), (.078, .418 + d)], 9), .022), cr, .028 + abs(d) * .02, 'ouro' if cr == FOLHA_OURO else 'pedra', .0026, tomba=0, red=.006, omb=.010)
    # the head: calm, she has no need to speak
    H = busto(L, .0, .690, .172, 'mel', -.03); q = PELE['mel']; H.peca(cv([(-.20, -.24), (-.24, -.58), (-.30, -.70), (.26, -.70), (.18, -.56), (.15, -.26)], 7), c, .004, 'concha', .0036, tomba=0, red=.006, omb=.014); H.sombra(cv([(-.24, -.25), (-.1, -.5), (.16, -.54), (.2, -.3)], 6), s, .8, .05)
    contas_(H, [(-.29, -.60), (-.02, -.70), (.24, -.60)], .040, (LAPIS, FOLHA_OURO, CORNAL), .012)
    H.peca(cv([(-.05, .58), (-.36, .50), (-.50, .22), (-.50, -.10), (-.40, -.40), (-.28, -.30), (.32, -.05), (.40, .22), (.34, .48), (.16, .58)], 8), cab, .002, 'pedra', .004, tomba=0, red=.006, omb=.02)
    rosto(H, 'mel', .97, (.10, .08), .86, .88, (.012, .010, .008, .006), 'reta', .0, .92, .9, '#4a2a14', .92, cab, '#a83a28', .032)
    H.peca(np.vstack([ab([(.355, .10), (.30, .27), (.12, .36), (-.08, .33), (-.24, .20), (-.30, .0), (-.32, -.22)], 8), ab([(-.44, -.20), (-.46, .10), (-.36, .40), (-.08, .56), (.22, .53), (.36, .38)], 8)]), cab, .018, 'pedra', .004, tomba=0, red=.006, omb=.02)
    for i in range(7): u = i / 6; cacho(H, np.interp(u, [0, .5, 1], [-.29, -.02, .33]), np.interp(u, [0, .35, .7, 1], [.10, .30, .36, .20]), .062, cab, 1 if i % 2 else -1, .021, i, luz)
    H.peca(mo.fita(ab([(-.42, .32), (-.10, .455), (.16, .465), (.375, .355)], 9), .165), LAPIS, .026, 'lapis', .004, tomba=0, red=.004, omb=.010); [H.ouro(mo.fita(ab([(-.42, .32 + d), (-.10, .455 + d), (.16, .465 + d), (.375, .355 + d)], 9), .034), .029, .003, tomba=0, red=.003, omb=.005) for d in (-.085, .085)]
    for i in range(6): u = (i + .5) / 6; p = H.p([(np.interp(u, [0, .4, .7, 1], [-.40, -.10, .16, .365]), np.interp(u, [0, .4, .7, 1], [.33, .455, .465, .36]))])[0]; roseta_(T, p[0], p[1], .0105, 7, z=.040, miolo=CORNAL, fio=.0012)
    E = H.em(-.335, -.10, .10); E.ouro(_anel(bola(0, 0, .8, n=30), .34), .024, .003, tomba=0)
    gato(L.em(.008, .774, .112)); return pronta(T)


def gato(G):
    """The small cat on the crown, awake: gold, its eyes of lapis."""
    G.z0 = .030; G.ouro(mo.fita(ab([(.20, .10), (.46, .06), (.50, .28), (.38, .40)], 8), [.09, .10, .09, .06]), .000, .0026, tomba=0, red=.004, omb=.006); G.ouro(cv([(-.24, .0), (-.27, .22), (-.18, .46), (-.06, .60), (.12, .58), (.24, .38), (.30, .14), (.26, .0)], 7), .002, .0028, tomba=0, red=.006, omb=.014)
    [G.ouro(mo.fita(ab([(x, .40), (x - .01, .18), (x - .03, .02)], 6), [.11, .10, .12]), .005, .0022, tomba=0, red=.004, omb=.006) for x in (-.13, .02)]
    G.ouro(np.vstack([ab([(-.27, .70), (-.30, .82), (-.27, 1.02)], 5), ab([(-.13, .92), (.03, .92)], 3), ab([(.17, 1.02), (.20, .82), (.17, .68), (.06, .56), (-.05, .53), (-.17, .57)], 6)]), .008, .0028, tomba=0, red=.006, omb=.012)
    for x in (-.155, .055): G.peca(cv([(x - .062, .765), (x, .800), (x + .062, .765), (x, .735)], 4), LAPIS, .013, 'pedra', .0014, tomba=0, red=.001, omb=.002); G.mancha(bola(x - .01, .775, .014), '#fffdf0')
    G.linha([(-.08, .69), (-.05, .665), (-.02, .69)], .024, BREU); [G.linha([(-.05 + a * .05, .645), (-.05 + a * .20, .66 + d)], .010, '#6b4a1c') for a in (-1, 1) for d in (-.03, .02)]; G.linha(ab([(-.17, .48), (-.04, .43), (.13, .47)], 5), .045, CORNAL, .3)


def pluma(L, a, b, w, cor, z, ponta=None, curva_=.10, mat='pedra'):
    """One long feather from a to b, its shaft and its barbs cut in it."""
    a, b = np.array(a, float), np.array(b, float); d = b - a; n = np.array([-d[1], d[0]]); P = ab([a, a + d * .5 + n * curva_, b], 10); f = mo.fita(P, lambda t: w * (.45 + .55 * min(1, t * 2.4)) * max(0, 1 - max(0, (t - .84) / .16) ** 2) ** .5 + w * .03, (0, 0)); L.peca(f, cor, z, mat, .0028, tomba=.05, red=.0040, omb=.008)
    if ponta:
        with L.dentro(f): L.sombra(mo.fita(P[int(len(P) * .70):], w * 1.2), ponta, .95, w * .10)
    L.risca(P[1:-2], [w * .08, w * .12, w * .04], mix(cor, '#000000', .55), .8); u = np.gradient(P, axis=0); u /= np.hypot(*u.T)[:, None]; v = np.stack([-u[:, 1], u[:, 0]], 1)
    for i in range(3, len(P) - 3, 2):
        for s_ in (-1, 1): L.risca([P[i], P[i] + v[i] * s_ * w * .36 + u[i] * w * .42], w * .035, mix(cor, '#000000', .5), .5)


def asa_(L, O, C, P_, a0, a1, comp, cores, n=11, w=.034, z=.006, ponta=None, cob=None):
    """A wing in plates: the arm from the shoulder O by the bend C to the wrist P_; the long feathers fan from angle a0 (near) to a1 (far)."""
    B = ab([O, C, P_], 14); at = lambda t: np.array([np.interp(t, np.linspace(0, 1, len(B)), B[:, k]) for k in (0, 1)])
    for fila, (k, m, wd, dz, cs) in enumerate(((1., n, w, 0, cores), (.60, n, w * .95, .0035, cob or cores[::-1]), (.33, n + 2, w * .86, .0070, cores))):
        for i in range(m - 1, -1, -1): t = (i + .4) / m; q = at(t); g = a0 + (a1 - a0) * t ** .9; l = np.interp(t, [0, .5, .9, 1], [comp[0], comp[1], comp[2], comp[2] * .85]) * k; pluma(L, q, q + np.array([cos(g), sin(g)]) * l, wd, cs[i % len(cs)], z + dz + (m - i) * .00022, ponta if fila == 0 else None, .06 if a1 > a0 else -.06)
    f = mo.fita(B, [w * 1.7, w * 1.5, w * .8]); L.peca(f, cores[0], z + .0115, 'pedra', .0032, tomba=0, red=.006, omb=.014); escamas_c(L, B, w * 1.5, w * .42, mix(cores[0], '#000000', .55))


def escamas_c(L, B, larg, passo, cor):
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(B, axis=0).T))]); d = np.gradient(B, axis=0); n = max(2, int(s[-1] / passo)); m = max(1, int(larg / passo / 2.2))
    for i in range(n):
        u = (i + .5) / n * s[-1]; c = np.array([np.interp(u, s, B[:, k]) for k in (0, 1)]); t = atan2(np.interp(u, s, d[:, 1]), np.interp(u, s, d[:, 0]))
        for j in range(-m, m + 1): o = c + np.array([-sin(t), cos(t)]) * (j + .5 * (i % 2)) * passo; q = np.linspace(-1.3, 1.3, 7) + t; L.risca(np.stack([o[0] + np.cos(q) * passo * .5, o[1] + np.sin(q) * passo * .5], 1), passo * .13, cor, .6)


def garra(L, x, y, k, g, cor, unha='#e9c26a', vira=False, z=.026, dedos=4, abre=.95):
    """A clawed hand or foot, its fingers spread: one long, seen from its back."""
    G = L.em(x, y, k, g, vira); G.z0 += z
    for i in range(dedos):
        a = (i - (dedos - 1) / 2) / max(1, dedos - 1) * 2 * abre; b = np.array([cos(a), sin(a) * .9]); P = ab([b * .20, b * .62 + [0, .08], b * .98 + [.04, .02]], 7); G.peca(mo.fita(P, [.30, .25, .22]), cor, .001, 'pedra', .0024, tomba=0, red=.004, omb=.007); u = P[-1] - P[-3]; u /= hypot(*u); v = np.array([-u[1], u[0]]); G.peca(cv([P[-1] + v * .10, P[-1] + u * .22 + v * .10, P[-1] + u * .46 - v * .10, P[-1] + u * .15 - v * .10], 5), unha, .003, 'ouro' if unha == FOLHA_OURO else 'concha', .0022, tomba=0, red=.003, omb=.004)
    G.peca(cv([(-.34, .26), (.10, .40), (.40, .20), (.40, -.22), (.10, -.38), (-.34, -.26)], 6), cor, .003, 'pedra', .0026, tomba=0, red=.005, omb=.010)


def pazuzu():
    """Pazuzu inside his amulet: he blows, and the fever flees in red spirals. The ugliest of the winds, on the good side."""
    T = Embutido('#2a1c12', 32); r = T.rng; L = T.em(0, 0, 1); esc, claro, fio = '#33504d', '#5d8078', '#101a19'
    # the plaque: an arch rimmed with gold, hung by its ring; its ground a sick yellow
    for i in range(40): x, y = r.uniform(0, .8), r.uniform(.70, .9); T.mancha(bola(x, y, r.uniform(.01, .03)), '#3a281a', .4)
    arco = lambda e: np.vstack([[(.045 + e, -.1)], [(.40 - cos(a) * (.355 - e), .575 + sin(a) * (.285 - e)) for a in np.linspace(0, pi, 40)], [(.755 - e, -.1)]])
    T.peca(arco(0), FOLHA_OURO, .003, 'ouro', .004, 0, .005, .008); T.forma(arco(.012), BETUME, .001, 0, .004)
    with T.dentro(arco(.014)):
        tesselas(T, 0, -.02, .8, .9, .0235, '#b3a94f', .001, (.36, .55), mat='pedra', troca=lambda x, y: (mix('#d6c866', '#5a672e', float(np.clip((hypot(x - .42, y - .46) - .18) / .36 + r.normal(0, .10), 0, 1))), 'pedra'))
    losangos(T, arco(.030)[1:-1], .030, .017, (CONCHA, LAPIS), .004)
    T.ouro(_anel(bola(.40, .888, .030), .014), .006, linha=(.003, BETUME))
    # four wings: the far pair, the near pair
    pt = '#e8dcbc'; c1 = ['#2f7f86', '#24506f']; c2 = ['#a5432a', '#c77a3a']
    asa_(L, (.395, .520), (.475, .640), (.560, .735), -.15, .95, (.13, .17, .19), c1, 9, .034, .005, pt, c2); asa_(L, (.385, .400), (.480, .375), (.560, .300), -1.75, -.55, (.15, .18, .19), c1, 9, .034, .005, pt, c2)
    asa_(L, (.285, .520), (.190, .655), (.130, .690), pi + .55, pi - .55, (.12, .15, .14), c1, 10, .036, .008, pt, c2); asa_(L, (.290, .400), (.185, .385), (.110, .300), pi + 1.60, pi + .65, (.16, .19, .17), c1, 10, .036, .008, pt, c2)
    # the legs of a bird of prey, the feet on the rim's foot
    for x, dx, z in ((.385, .075, .010), (.290, -.050, .013)):
        J = (x + dx * .4, .150); L.peca(mo.fita(ab([J, (x + dx * .62, .085), (x + dx * .70, .055)], 6), [.034, .028, .030]), '#d09a3c', z, 'pedra', .003, tomba=0, red=.005, omb=.008); [L.risca([(x + dx * .55 - .013, .066 + .018 * i), (x + dx * .55 + .017, .070 + .018 * i)], .0024, '#6b4214') for i in range(4)]
        garra(L, x + dx * .74, .052, .050, -.25 if dx > 0 else pi + .25, '#d09a3c', BREU, dx < 0, z, 3, .7)
        for q in range(9, -1, -1): t = q / 9; o = np.array([x + dx * .4 * t, .285 - .125 * t]); [pluma(L, o + [e * (.030 - .012 * t), .0], o + [e * (.036 - .014 * t), -.052], .022, esc if (q + e) % 2 else claro, z + .003 + (9 - q) * .0003, None, 0) for e in (-1, 0, 1)]
    # the far arm hangs crooked, the trunk of a lean dog, the fringed kilt
    membro(L, [(.262, .500), (.176, .452), (.205, .345)], [.050, .042, .030], esc, .018, 'pedra', .0034, fio, .004); garra(L, .211, .325, .050, -1.35, esc, FOLHA_OURO, True, .018, 4, .8)
    B = cv([(.265, .560), (.345, .575), (.425, .545), (.440, .485), (.412, .420), (.392, .355), (.400, .300), (.268, .300), (.272, .360), (.258, .430), (.240, .500)], 8); L.peca(B, esc, .017, 'pedra', .0044, tomba=0, red=.010, omb=.035)
    with L.dentro(B): L.sombra(cv([(.23, .56), (.27, .50), (.285, .40), (.28, .30), (.2, .3), (.2, .55)], 6), fio, .6, .018); L.sombra(bola(.36, .50, .04, .035), claro, .55, .02)
    for i in range(6): y = .468 - i * .021; q = ab([(.292 + .003 * i, y + .012), (.345, y - .010), (.408 - .004 * i, y + .014)], 7); L.risca(q, [.001, .0044, .001], fio, .9); L.incha(mo.fita(q + [0, .009], .008), .0045, .004)
    L.incha(bola(.310, .515, .030, .024), .007, .012); L.incha(bola(.382, .512, .030, .024), .007, .012); L.risca(ab([(.346, .545), (.344, .48), (.342, .33)], 6), [.001, .003, .001], fio, .8)
    K = cv([(.255, .325), (.335, .310), (.412, .325), (.440, .205), (.345, .185), (.235, .210)], 6); L.peca(K, '#d9c08a', .020, 'pedra', .0034, tomba=0, red=.005, omb=.012); [L.peca(mo.fita(ab([(x, .238), (x + (x - .34) * .12, .200), (x + (x - .34) * .20, .168 - .006 * (i % 2))], 5), [.013, .014, .006]), CONCHA if i % 2 else '#b98a4a', .023, 'concha', .0022, tomba=.05, red=.003, omb=.005) for i, x in enumerate(np.linspace(.250, .428, 14))]
    contas_(L, [(.254, .322), (.335, .306), (.414, .322)], .0085, (CORNAL, FOLHA_OURO, LAPIS), .024); L.peca(mo.fita(ab([(.246, .250), (.34, .230), (.430, .250)], 8), .016), CORNAL, .0225, 'pedra', .0024, tomba=0)
    # the near arm: the open claw that says no further
    membro(L, [(.405, .520), (.470, .425), (.555, .455)], [.056, .046, .030], esc, .021, 'pedra', .0036, fio, .004); garra(L, .578, .466, .062, .42, esc, FOLHA_OURO, False, .022, 4, .85); [L.ouro(mo.poe([(-.006, -.021), (.006, -.021), (.006, .021), (-.006, .021)], .528 + .014 * i, .444 + .006 * i, .3), .025, .002, tomba=0) for i in (0, 1)]
    # the head
    H = L.em(.345, .650, .235, .04); H.f = .9; H.z0 = .016
    for x, g, l in ((-.18, .52, .40), (.10, .12, .42)): q = mo.poe(ab([(0, 0), (.05, l * .5), (-.10, l)], 8), x, .34, g); H.peca(mo.fita(q, [.15, .11, .03]), '#d9c08a', .003, 'concha', .0032, tomba=0, red=.007, omb=.012); [H.risca([q[i] + [-.07, -.01], q[i] + [.07, .015]], .014, '#5b4220') for i in range(2, 14, 2)]
    H.peca(cv([(.08, -.12), (.24, -.21), (.42, -.23), (.55, -.17), (.62, -.24), (.52, -.37), (.26, -.44), (.02, -.44), (-.10, -.30)], 7), esc, .000, 'pedra', .0034, tomba=0, red=.007, omb=.016); H.forma(cv([(.10, -.08), (.30, -.04), (.62, -.02), (.56, -.19), (.42, -.22), (.22, -.20)], 5), '#7c1d12', .0035, .001, .004); H.peca(cv([(.20, -.16), (.42, -.13), (.60, -.10), (.70, -.13), (.56, -.18), (.36, -.21)], 5), '#c8553c', .004, 'pedra', .0018, tomba=0)
    for x, l in ((.52, .13), (.44, .07), (.36, .06), (.28, .05)): H.peca([(x - .030, -.225), (x + .004, -.225 + l), (x + .030, -.220)], CONCHA, .0055, 'concha', .0016, tomba=0, red=.002, omb=.004)
    for i in range(6): x = .30 - i * .072; H.peca(mo.fita(ab([(x + .03, -.40), (x, -.52), (x + .05, -.64 + .02 * (i % 2)), (x + .01, -.72 + .03 * i)], 7), [.09, .08, .05, .012]), claro if i % 2 else esc, .0015 + .0004 * i, 'pedra', .0024, tomba=0, red=.004, omb=.007)
    for i in range(8): t = i / 7; a = 1.95 + 2.05 * t; o = np.array([-.16, .02]) + np.array([cos(a), sin(a)]) * [.30, .36]; pluma(H, o, o + np.array([cos(a + .25), sin(a + .25) - .25]) * (.34 - .10 * abs(t - .4)), .15, ('#a5432a', '#c77a3a')[i % 2], .0045 + .0003 * i, None, .12)
    C = cv([(-.40, -.42), (-.42, .0), (-.34, .28), (-.12, .44), (.08, .40), (.20, .33), (.28, .24), (.40, .20), (.58, .22), (.70, .17), (.745, .06), (.66, -.02), (.50, -.05), (.34, -.075), (.20, -.10), (.10, -.18), (.04, -.36), (-.16, -.50)], 8); H.peca(C, esc, .008, 'pedra', .0044, tomba=0, red=.010, omb=.030)
    with H.dentro(C): H.sombra(cv([(-.5, .1), (-.3, .0), (-.1, -.25), (.1, -.3), (.0, -.6), (-.6, -.6)], 6), fio, .6, .07); H.sombra(bola(.50, .13, .12, .05), claro, .6, .04); H.sombra(bola(.0, .30, .14, .07), claro, .45, .05)
    H.incha(mo.fita(ab([(-.08, .22), (.10, .29), (.26, .17)], 6), [.05, .11, .07]), .009, .018); H.incha(bola(.02, -.06, .14, .10), .007, .035); H.incha(bola(.64, .13, .05, .05), .006, .014); [H.risca(ab([(.32 + .07 * i, .19), (.345 + .07 * i, .11), (.325 + .07 * i, .02)], 5), [.004, .018, .004], fio, .9) for i in range(4)]
    for x, l in ((.62, .15), (.54, .07), (.46, .065), (.38, .06), (.30, .05)): H.peca([(x - .034, -.030), (x + .030, -.030), (x + .006, -.03 - l)], CONCHA, .012, 'concha', .0018, tomba=0, red=.002, omb=.004)
    H.risca(ab([(.70, -.03), (.50, -.055), (.32, -.080), (.18, -.11), (.10, -.20)], 7), [.008, .018, .018, .010], fio, .8); H.forma(bola(.69, .09, .030, .020, .5), fio, .010, 0, .003)
    H.peca(bola(.115, .135, .120, .098, -.15), OLHO, .013, 'concha', .0028, tomba=0, red=.006, omb=.014); H.forma(bola(.140, .130, .068), ('#ffd36a', '#c4531a', (.14, .14), .07), .0165, .003, .010); H.forma(bola(.152, .128, .030), BREU, .017, .001, .003); H.mancha(bola(.128, .155, .016), '#fffdf0')
    H.peca(cv([(-.10, .20), (.04, .275), (.20, .24), (.295, .155), (.28, .215), (.16, .325), (.0, .345), (-.10, .29)], 6), claro, .017, 'pedra', .0028, tomba=0, red=.007, omb=.010)
    H.peca(cv([(-.20, .10), (-.34, .20), (-.46, .12), (-.40, -.06), (-.24, -.08)], 6), claro, .014, 'pedra', .0030, tomba=0, red=.005, omb=.010); H.sombra(cv([(-.24, .06), (-.34, .12), (-.38, .06), (-.30, -.02)], 6), fio, .8, .02)
    # his breath in ropes of shell, and the fever: red spirals with frightened eyes
    for P, w in (([(.515, .625), (.585, .642), (.640, .602), (.690, .612)], .024), ([(.515, .610), (.580, .606), (.625, .560), (.690, .556)], .028), ([(.510, .596), (.560, .575), (.590, .520), (.645, .500)], .022)):
        q = ab(P, 12); e = q[-1]; L.peca(mo.fita(np.vstack([q[:-1], mo.espiral(e[0] + .002, e[1] - .024, .024, .006, pi / 2, -1.2, 36)]), [w * .3, w * .8, w, w * .8, w * .6, w * .4]), NACAR, .026, 'concha', .0026, tomba=0, red=.005, omb=.009)
    for x, y, R, g in ((.655, .385, .056, .3), (.690, .262, .046, 2.), (.600, .185, .042, 1.), (.690, .135, .038, 0.), (.615, .075, .030, 2.6)):
        P = mo.espiral(x, y, R, R * .16, g, 1.7, 60); q = np.vstack([ab([P[0] + np.array([cos(g + 1.2), sin(g + 1.2)]) * -R * .9, P[0] + np.array([cos(g + 1.5), sin(g + 1.5)]) * -R * .4, P[0]], 6)[:-1], P]); L.peca(mo.fita(q, [R * .06, R * .38, R * .34, R * .30, R * .22]), '#c2341a', .022, 'pedra', .0028, tomba=0, red=.005, omb=.008); [(L.forma(bola(x + d * R * .26, y + R * .08, R * .20, n=14), OLHO, .028, .001, .003, linha=(.0016, BETUME)), L.mancha(bola(x + d * R * .26 + R * .07, y + R * .06, R * .09, n=10), BREU)) for d in (-1, 1)]
    return pronta(T)


def pedra_(L, a, cor, z, seed=0, fio=.0034):
    """A block of cliff: its upper edge lit, its bands."""
    r = np.random.default_rng(seed); p = L.peca(a, cor, z, 'pedra', fio, tomba=.05, red=.008, omb=.020); b = mo.via(L.p(a), True).getBounds()
    return p


def talo():
    """Talos on his cliff: a ship too near, a rock over his head, one vein of fire from the neck to the heel."""
    T = Embutido(BETUME, 33); r = T.rng; L = T.em(0, 0, 1); bz, b2 = '#cf8a45', '#4a2810'
    ceu = lambda x, y: (mix('#f0d9ae', '#5fa3ad', float(np.clip((y - .30) / .46 + r.normal(0, .08), 0, 1))), 'pedra'); tesselas(T, 0, .27, .8, .9, .026, '#7fb3b5', .0, None, mat='pedra', troca=ceu)
    for j, (y, c) in enumerate(((.262, '#3b93a5'), (.205, '#2b7c9b'), (.142, '#22618f'), (.070, '#1c4c80'), (.0, '#173c6b'))): onda_(T, -.05 + .04 * (j % 2), .85, y, .082 + .004 * j, 8 - j, mix('#f4ead6', c, .05 + .05 * j), c, .003 + j * .0016)
    # the ship: a curled hull, a square sail, small men who have just looked up
    N = T.em(.635, .185, .20, -.13); N.z0 = .012; N.f = .8
    N.peca(cv([(-.62, .42), (-.54, .16), (-.36, .0), (.0, -.05), (.36, .0), (.56, .18), (.66, .46), (.56, .30), (.36, .16), (.0, .11), (-.36, .16), (-.52, .28)], 7), '#7a4422', .004, 'pedra', .0030, tomba=0, red=.006, omb=.010); N.peca(mo.fita(ab([(-.46, .10), (.0, .03), (.46, .11)], 7), .055), LAPIS, .008, 'pedra', .002, tomba=0); [N.mancha(bola(x, .035 + .24 * x * x, .017), FOLHA_OURO) for x in np.linspace(-.38, .38, 8)]
    N.peca(mo.fita([(.02, .08), (.0, 1.0)], .040), '#6b3f20', .002, 'pedra', .002, tomba=0); N.peca(cv([(-.36, .94), (.36, .98), (.40, .66), (.34, .36), (-.32, .30), (-.30, .62)], 6), CONCHA, .005, 'concha', .0030, tomba=0, red=.007, omb=.03); [N.peca(q, CORNAL, .007, 'pedra', .0016, tomba=0) for q in ([(-.345, .84), (.375, .875), (.395, .745), (-.325, .71)], [(-.305, .56), (.385, .60), (.365, .47), (-.31, .43)])]
    for i, x in enumerate((-.34, -.20, .22, .36)): N.peca(bola(x, .235 + .02 * (i % 2), .048), PELE[('mel', 'morena', 'escura', 'mel')[i]][0], .008, 'concha', .0016, tomba=0, red=.003, omb=.005); N.peca(cv([(x - .06, .19), (x + .06, .19), (x + .05, .09), (x - .05, .09)], 4), (CONCHA, CORNAL, FAIANCA, CONCHA)[i], .007, 'concha', .0016, tomba=0); N.linha(ab([(x + .03, .17), (x + .08, .25), (x + .03, .33)], 5), .024, PELE['mel'][0], .2)
    # the cliff
    for i, (a, c) in enumerate((([(-.05, .20), (.10, .235), (.30, .225), (.47, .205), (.545, .150), (.52, .06), (.56, -.05), (-.05, -.05)], '#8a5a3a'), ([(-.05, .20), (.05, .228), (.16, .222), (.20, .14), (.13, .07), (-.05, .09)], '#c79a62'), ([(.18, .222), (.33, .222), (.40, .150), (.33, .085), (.215, .120)], '#b07a4c'), ([(.35, .215), (.47, .203), (.535, .148), (.47, .095), (.415, .135)], '#d3ab74'), ([(.13, .060), (.21, .110), (.32, .075), (.30, .01), (.20, -.05), (.06, -.05)], '#c2905c'), ([(.34, .072), (.46, .085), (.51, .05), (.545, -.05), (.32, -.05)], '#9a6840'), ([(-.05, .08), (.11, .062), (.04, -.05), (-.05, -.05)], '#a8744a'))): pedra_(L, cv(a, 5), c, .012 + .002 * (i > 0), i)
    for x, y, h in ((.045, .222, .05), (.09, .226, .035), (.505, .172, .035)): [L.peca(mo.fita(ab([(x, y - .006), (x + d * .3, y + h * .6), (x + d, y + h)], 6), [.008, .009, .002]), MALAQ, .017, 'pedra', .0018, tomba=0) for d in (-.018, .0, .016)]
    MB = 'bronze'; cx = .315
    reb = lambda P: [L.peca(bola(x, y, .0055, n=14), '#f0c08a', .034, MB, .0016, tomba=0, red=.004, omb=.0055) for x, y in P]
    def placa(a, z, k=0., **q): L.peca(a, mix(bz, b2, k), z, MB, .0038, tomba=.03, red=q.pop('red', .009), omb=q.pop('omb', .022), **q)
    # the far leg, the near leg
    placa(cv([(.330, .400), (.405, .395), (.432, .330), (.430, .300), (.375, .295), (.352, .330)], 7), .018, .16); placa(cv([(.374, .290), (.432, .297), (.450, .255), (.440, .212), (.398, .212), (.380, .250)], 7), .017, .12); placa(cv([(.392, .222), (.440, .222), (.500, .205), (.508, .186), (.394, .186)], 5), .021, .1)
    placa(cv([(.215, .400), (.318, .400), (.300, .335), (.262, .290), (.196, .296), (.196, .345)], 7), .021); placa(cv([(.196, .290), (.262, .284), (.262, .250), (.238, .205), (.190, .205), (.178, .250)], 7), .022); placa(cv([(.186, .218), (.240, .216), (.300, .198), (.306, .178), (.180, .178)], 5), .025)
    placa(bola(.230, .293, .030, .023), .026, .0, red=.007); placa(bola(.404, .297, .027, .021), .023, .1, red=.007)
    # the kilt of strips, the belly's bands, the chest
    for i, x in enumerate(np.linspace(-.105, .105, 8)): placa(cv([(cx + x * .82 - .013, .432), (cx + x * .82 + .013, .432), (cx + x * 1.08 + .016, .352 + .20 * abs(x)), (cx + x * 1.08, .342 + .20 * abs(x)), (cx + x * 1.08 - .016, .352 + .20 * abs(x))], 4), .027 + .0004 * i, .10 * (i % 2), red=.005, omb=.010)
    for j in range(3): y = .418 + j * .027; placa(np.vstack([ab([(cx - .080 - .004 * j, y + .004), (cx, y - .008), (cx + .080 + .004 * j, y + .004)], 6), ab([(cx + .084 + .004 * j, y + .030), (cx, y + .020), (cx - .084 - .004 * j, y + .030)], 6)]), .028 + .001 * j, .06 * j, red=.005, omb=.010)
    P_ = cv([(cx - .085, .492), (cx, .482), (cx + .085, .492), (cx + .122, .560), (cx + .118, .615), (cx + .060, .632), (cx - .060, .632), (cx - .118, .615), (cx - .122, .560)], 8); placa(P_, .030, red=.011, omb=.035); L.incha(bola(cx - .052, .565, .044, .036), .008, .018); L.incha(bola(cx + .052, .565, .044, .036), .008, .018); L.risca(ab([(cx, .625), (cx, .55), (cx, .49)], 6), [.002, .004, .002], b2)
    # arms up, the great rock over them
    R_ = cv([(.205, .810), (.230, .755), (.330, .742), (.430, .745), (.520, .752), (.560, .805), (.545, .870), (.470, .925), (.330, .930), (.240, .880)], 8); L.peca(R_, '#a39a8c', .016, 'pedra', .005, tomba=0, red=.016, omb=.06); [L.peca(cv(a, 5), c, .024, 'pedra', .0032, tomba=.09, red=.006, omb=.016) for a, c in (([(.232, .805), (.262, .755), (.332, .745), (.345, .805), (.290, .850)], '#b9ae9a'), ([(.345, .745), (.430, .752), (.455, .815), (.400, .850), (.355, .815)], '#8d8478'), ([(.445, .755), (.505, .762), (.550, .808), (.535, .855), (.470, .825)], '#c4b8a2'), ([(.300, .860), (.395, .860), (.465, .840), (.525, .872), (.470, .915), (.330, .920)], '#9a9082'))]
    for sx, S, C, M_ in ((-1, (.215, .592), (.140, .664), (.222, .762)), (1, (.418, .592), (.520, .650), (.505, .757))):
        placa(mo.fita(ab([S, (S[0] * .45 + C[0] * .55 + sx * .006, S[1] * .45 + C[1] * .55 - .008), C], 8), [.066, .062, .050]), .032, red=.010, omb=.025); placa(mo.fita(ab([C, (C[0] * .5 + M_[0] * .5 + sx * .010, C[1] * .5 + M_[1] * .5), M_], 8), [.050, .056, .040]), .033, red=.009, omb=.022); placa(bola(*C, .031), .036, red=.007, omb=.016); placa(bola(S[0], S[1] + .004, .046, .040), .036, red=.011, omb=.03); reb([(S[0] + cos(a) * .033, S[1] + .004 + sin(a) * .028) for a in np.arange(6) * pi / 3 + .3])
        for i in range(4): x = M_[0] + sx * (.030 - .021 * i); placa(mo.fita(ab([(x, M_[1] - .006), (x + sx * .004, M_[1] + .020), (x - sx * .002, M_[1] + .042)], 5), [.021, .021, .016]), .036 - .0003 * i, .05 * i, red=.005, omb=.008)
        placa(mo.fita([(M_[0] - .036, M_[1] - .010), (M_[0] + .036, M_[1] - .008)], .034), .037, red=.006, omb=.012)
    reb([(cx + s_ * (.100 - .004 * i), .520 + .030 * i) for s_ in (-1, 1) for i in range(3)] + [(cx + x, .432 + .10 * abs(x)) for x in (-.07, -.035, .0, .035, .07)] + [(.196, .325), (.200, .360), (.290, .335), (.192, .262), (.250, .258)])
    # the head: a mask of bronze, brow heavy, the eyes two lamps
    placa(mo.fita([(cx, .625), (cx + .004, .665)], .070), .030, .25); H = L.em(cx + .010, .690, .200, -.06); H.z0 = .018
    H.peca(cv([(.33, .17), (.315, .05), (.335, -.08), (.30, -.25), (.25, -.42), (.12, -.52), (-.06, -.50), (-.23, -.34), (-.32, -.12), (-.35, .16), (-.28, .42), (-.05, .54), (.18, .48), (.31, .34)], 8), bz, .022, MB, .0040, tomba=0, red=.010, omb=.03)
    H.incha(mo.fita([(.10, .14), (.17, -.10)], [.07, .11]), .010, .014); H.incha(bola(-.12, -.10, .10, .08), .007, .025); H.incha(bola(.26, -.10, .05, .07), .006, .02); H.incha(bola(.09, -.42, .10, .06), .006, .02)
    for a, x in (((-.17, .03, .105, .042), 0), ((.17, .04, .075, .040), 0)): q = [(a[0] - .02, a[1] - .01), (a[0] + a[2] * .5, a[1] + a[3]), (a[0] + a[2] * 1.7, a[1] - .005), (a[0] + a[2] * .8, a[1] - a[3] * .9)]; H.forma(cv(q, 5), BREU, .024, 0, .003); H.sombra(cv(q, 5), '#ff7a1a', .8, .02); H.forma(mo.poe(cv(q, 5), a[0] * .22 + a[2] * .19, a[1] * .22, 0, .78), ('#fff6c8', '#ff8a24', (a[0] + a[2] * .85, a[1]), .12), .026, .003, .005)
    H.peca(np.vstack([ab([(-.27, .06), (-.10, .15), (.06, .085), (.115, .06), (.17, .09), (.25, .14), (.33, .09)], 6), ab([(.34, .19), (.20, .235), (.10, .19), (-.10, .25), (-.30, .16)], 6)]), mix(bz, '#ffffff', .15), .027, MB, .0026, tomba=0, red=.006, omb=.008)
    H.risca(ab([(.17, .06), (.215, -.08), (.20, -.13), (.12, -.145), (.06, -.12)], 7), [.006, .016, .016, .006], b2); H.risca([(-.03, -.27), (.11, -.262), (.235, -.27)], [.012, .026, .012], b2); [H.risca([(x, -.23), (x, -.30)], .010, b2) for x in (.02, .07, .12, .17)]
    H.peca(np.vstack([ab([(-.36, .14), (-.20, .24), (.05, .255), (.33, .21)], 6), ab([(.33, .33), (.05, .40), (-.20, .38), (-.35, .30)], 6)]), mix(bz, b2, .2), .0275, MB, .0028, tomba=0, red=.006, omb=.010); [H.peca(cv([(-.33, .18 - .11 * i), (-.50, .16 - .12 * i), (-.56, .02 - .13 * i), (-.46, .0 - .12 * i), (-.30, .06 - .11 * i)], 5), CORNAL, .019 - .0004 * i, 'pedra', .0030, tomba=0, red=.006, omb=.012) for i in range(4)]
    # the vein, from the neck to the heel: it glows
    V = ab([(cx + .010, .628), (cx + .040, .585), (cx - .010, .520), (cx - .020, .455), (cx - .050, .400), (cx - .070, .340), (cx - .098, .290), (cx - .092, .240), (cx - .110, .192)], 12); L.sombra(mo.fita(V, .040), '#ff7a1a', .55, .014); L.peca(mo.fita(V, .0150), '#e8431a', .040, 'pedra', .0024, tomba=0, red=.005, omb=.008, tom=0); L.linha(V, .0055, '#ffd98a'); L.ouro(bola(V[-1, 0], V[-1, 1], .013), .044, .0024, tomba=0, red=.005, omb=.010); L.ouro(bola(V[0, 0], V[0, 1], .010), .044, .0024, tomba=0)
    return pronta(T)


def espiga(L, x, y, H, g=0., cor='#e9b944', z=.020, cai=.35, n=8, k=1.):
    """An ear of barley on its stalk: grains two by two, their long beards."""
    t = np.linspace(0, 1, 16); a = pi / 2 + g - cai * t ** 2; P = np.stack([x + np.concatenate([[0], np.cumsum(np.cos(a[1:]))]) * H / 15, y + np.concatenate([[0], np.cumsum(np.sin(a[1:]))]) * H / 15], 1); L.peca(mo.fita(P, [.0065 * k, .005 * k]), mix(cor, '#6d7a34', .55), z, 'pedra', .0016, tomba=0, red=.002, omb=.003); at = lambda u: np.array([np.interp(u, t, P[:, j]) for j in (0, 1)])
    e = .42 / n; w = H * e * .62
    for i in range(n):
        u = .58 + i * e; o = at(u); d = at(min(1, u + .05)) - at(u - .05); b = atan2(d[1], d[0])
        for s_ in (-1, 1): L.linha(ab([o, o + np.array([cos(b + s_ * .25), sin(b + s_ * .25)]) * H * .15, o + np.array([cos(b + s_ * .16), sin(b + s_ * .16)]) * H * .29], 5), [.0018 * k, .0008 * k], mix(cor, '#ffffff', .35))
        for s_ in (-1, 1): L.peca(mo.poe(cv([(-.2, 0), (.25, .42), (1.0, .38), (1.45, .05), (.9, -.18), (.2, -.2)], 4), o[0], o[1], b + s_ * .42, w * 1.05, s_ < 0), mix(cor, '#a8641c', .28 * (i % 2)), z + .002 + .0003 * i, 'pedra', .0018, tomba=.08, red=.0036, omb=.005)
    return P


def cordeiro(L, x, y, k, vira=False, g=0., la='#efe4cc', z=.0, boca=0.):
    """A lamb's head and neck, wool in curls, looking to +x."""
    K = L.em(x, y, k, g, vira); K.z0 += z; r = np.random.default_rng(3); pele, esc = '#d8c3a0', '#7a5a3c'
    K.peca(cv([(-.05, .20), (-.26, .30), (-.48, .20), (-.50, .06), (-.30, .02), (-.08, .06)], 6), pele, .004, 'concha', .0026, tomba=0, red=.004, omb=.008); K.sombra(cv([(-.16, .18), (-.32, .22), (-.42, .14), (-.26, .09)], 6), '#c9705a', .5, .03)
    h = cv([(-.18, .30), (.06, .36), (.26, .26), (.50, .02), (.62, -.12), (.64, -.24), (.52, -.32), (.30, -.28), (.02, -.22), (-.20, -.10)], 7); K.peca(h, pele, .006, 'concha', .0030, tomba=0, red=.007, omb=.022); K.incha(mo.fita([(.10, .18), (.52, -.16)], [.08, .10]), .004, .02)
    with K.dentro(h): K.sombra(cv([(-.2, -.1), (.2, -.22), (.5, -.3), (.3, -.5), (-.3, -.3)], 5), esc, .5, .04); K.sombra(bola(.58, -.18, .07, .07), '#c98a7a', .6, .03)
    K.forma(bola(.14, .10, .072, .060, -.4), BREU, .009, .002, .004); K.mancha(bola(.12, .125, .022), '#fffdf2'); K.mancha(bola(.165, .080, .012), '#e8b070'); K.linha(ab([(.05, .11), (.12, .175), (.22, .13)], 5), [.01, .026, .01], esc); K.linha(ab([(.60, -.13), (.565, -.175), (.60, -.20)], 5), .022, esc); K.linha(ab([(.62, -.26), (.50, -.245), (.38, -.225)], 5), [.018, .014, .004], esc)
    for i in range(9): K.peca(bola(-.24 + .046 * i, .33 + .06 * sin(i * 1.1) - .007 * max(0, i - 5) ** 2, .058), mix(la, '#a9946f', r.uniform(0, .3)), .010 + .0002 * i, 'concha', .0020, tomba=.06, red=.004, omb=.007)
    return K


def velo(L, P, r_, la='#efe4cc', z=.012, seed=1):
    """A fleece: the area P in curls."""
    q = np.random.default_rng(seed); via_ = mo.via(P, True); b = via_.getBounds(); L.peca(P, mix(la, '#6d5a44', .55), z - .001, 'concha', .0032, tomba=0, red=.008, omb=.02); y = b.top() + r_ * .4; j = 0
    while y < b.bottom():
        x = b.left() + r_ * (j % 2)
        while x < b.right() + r_:
            if via_.contains(float(x), float(y)): cacho(L, x + q.normal(0, r_ * .08), y + q.normal(0, r_ * .08), r_ * q.uniform(.95, 1.15), mix(la, '#a9946f', q.uniform(0, .35)), 1 if q.random() < .5 else -1, z + .001 + .0002 * (j % 3), q.uniform(0, 6))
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
    for i in range(3): L.peca(_anel(np.vstack([[(.622 - .026 * i, .355)], ab([(.622 - .026 * i, .50), (.660, .575 + .022 * i), (.698 + .026 * i, .50)], 8), [(.698 + .026 * i, .355)]]), .013), ('#1c1226', '#5a2f4a', '#8a4a3a')[i], .004 - .0004 * i, 'pedra', .0026, tomba=0)
    L.forma(np.vstack([[(.629, .355)], ab([(.629, .50), (.660, .565), (.691, .50)], 8), [(.691, .355)]]), '#0e0812', .001, 0, .004)
    # what grows and what does not
    for x, H, g in ((.040, .33, .10), (.085, .42, .02), (.130, .30, -.05), (.020, .22, .15), (.175, .36, -.04), (.115, .22, .1), (.215, .24, -.05)): espiga(L, x, .02, H, g, '#cfc048' if x < .1 else '#b7bd4a', .008 + .001 * (x > .1), .3 if x > .06 else -.2, 8)
    for x, y, R in ((.060, .080, .022), (.150, .060, .020), (.205, .100, .018), (.100, .125, .016)): roseta_(T, x, y, R, 7, CORNAL if x < .1 else CONCHA, .014, '#e9b944', mat='pedra' if x < .1 else 'concha', fio=.0018)
    for i in range(16): a = r.uniform(0, pi); x, y = r.uniform(.50, .79), r.uniform(.02, .30); L.risca(np.cumsum(np.vstack([[(x, y)], r.normal(0, .020, (5, 2))]), 0), [.004, .003, .001], '#2f1c10', .9)
    for x, H, g in ((.735, .30, -.10), (.690, .22, .16), (.765, .20, -.2)):
        P = ab([(x, .03), (x + g * .2, .03 + H * .5), (x + g * .1 + .02, .03 + H)], 8); L.peca(mo.fita(P, [.009, .006, .003]), '#4a3020', .010, 'pedra', .0020, tomba=0); [L.peca(mo.fita(ab([P[j], P[j] + [d * .030, .022], P[j] + [d * .050, .012 + .02 * (j % 3)]], 5), [.005, .004, .001]), '#4a3020', .0095, 'pedra', .0016, tomba=0) for j, d in zip(range(5, len(P), 4), (1, -1, 1, -1, 1))]
    c, s, sg = PELE['mel']; cab, luz = '#231511', '#6b4630'
    # the robe: a green side in flower, a dry side
    R_ = cv([(.255, .520), (.330, .560), (.480, .560), (.560, .520), (.570, .400), (.600, .200), (.625, -.05), (.185, -.05), (.210, .200), (.235, .400)], 8); L.peca(R_, '#dcc99c', .010, 'pedra', .0044, tomba=0, red=.010, omb=.035)
    tufos(L, [[(.19, .070), (.40, .052), (.62, .070)], [(.195, .135), (.40, .115), (.615, .135)], [(.20, .200), (.40, .180), (.61, .200)], [(.212, .262), (.40, .245), (.595, .262)], [(.232, .322), (.40, .306), (.572, .322)]], .085, .046, '#e3d2a6', .012, 9)
    for d, cr in ((.0, CORNAL), (-.018, FOLHA_OURO), (.018, LAPIS)): L.peca(mo.fita(ab([(.236, .345 + d), (.40, .328 + d), (.566, .345 + d)], 9), .019), cr, .028, 'ouro' if cr == FOLHA_OURO else 'pedra', .0024, tomba=0, red=.004, omb=.008)
    P_ = cv([(.250, .525), (.325, .562), (.485, .562), (.565, .525), (.578, .430), (.562, .352), (.40, .336), (.240, .352), (.236, .430)], 8); pano(L, P_, '#7e9c56', .014, ([(.285, .52), (.300, .43), (.290, .36)], [(.360, .53), (.365, .44), (.350, .35)], [(.520, .52), (.510, .43), (.525, .36)]), '#33451f', .005)
    # the lamb across his shoulders: body behind the neck, legs down the chest, the head on the green side
    K_ = cv([(.180, .565), (.260, .625), (.400, .640), (.540, .625), (.625, .575), (.640, .515), (.585, .495), (.480, .535), (.330, .535), (.235, .500), (.175, .520)], 7); velo(L, K_, .0165, z=.018, seed=4)
    for P, z in (([(.250, .535), (.285, .470), (.318, .415)], .024), ([(.215, .530), (.238, .455), (.262, .385)], .025), ([(.560, .525), (.530, .460), (.500, .415)], .024), ([(.598, .520), (.585, .445), (.566, .380)], .025)): q = ab(P, 8); L.peca(mo.fita(q, [.036, .026, .021]), '#e6d6b6', z, 'concha', .0030, tomba=0, red=.005, omb=.010); L.peca(mo.fita(q[-4:], [.022, .024]), '#4a3020', z + .001, 'pedra', .0022, tomba=0)
    cordeiro(L, .185, .590, .175, True, .18, z=.022)
    # the head: young, dark curls, a short beard; it leans to the pipes
    H = busto(L, .405, .690, .190, 'mel', -.10, z0=.022); H.peca(cv([(-.18, -.24), (-.22, -.52), (.22, -.52), (.16, -.26)], 6), c, .002, 'concha', .003, tomba=0)
    for i in range(26): a = pi * (.02 + 1.32 * i / 25); cacho(H, -.02 + cos(a) * .40, .20 + sin(a) * .37 - (.16 if a > pi else 0) * (a - pi) * 2, .085, mix(cab, luz, (i % 3) * .12), 1 if i % 2 else -1, .006, i * 1.1, luz)
    rosto(H, 'mel', .97, (.10, -.45), .62, .62, (.025, .040, .040, .020), 'bico', .0, 1.0, 1.1, '#5a3216', .96, cab, '#9a4a36', .036)
    for i in range(13): a = -2.72 + 2.62 * i / 12; x, y = .02 + cos(a) * .315, -.20 + sin(a) * .300; cacho(H, x, y, .056, cab, 1 if i % 2 else -1, .018, i, luz)
    for i in range(9): a = -2.45 + 2.05 * i / 8; cacho(H, .05 + cos(a) * .215, -.215 + sin(a) * .215, .050, cab, 1 if i % 2 else -1, .0185, i, luz)
    for i in range(11): u = i / 10; cacho(H, np.interp(u, [0, .5, 1], [-.33, -.01, .335]), np.interp(u, [0, .25, .6, 1], [.02, .28, .39, .23]), .078, mix(cab, luz, (i % 2) * .15), 1 if i % 2 else -1, .020, i * 2., luz)
    orelha(H, -.325, -.04, .17, 'mel'); f = ab([(-.40, .26), (-.12, .45), (.14, .475), (.36, .345)], 9); H.peca(mo.fita(f, .075), CORNAL, .030, 'pedra', .003, tomba=0, red=.004, omb=.008); [H.mancha(bola(*f[int(i / 9 * (len(f) - 1))], .020, n=10), CONCHA) for i in range(10)]
    # the pipes, two reeds bound in gold, and the hands that play
    b = H.p([(.140, -.255)])[0]; e1, e2 = np.array([.560, .395]), np.array([.500, .370])
    for e, z in ((e1, .044), (e2, .045)):
        L.peca(mo.fita([b, e], [.013, .017]), '#d9a653', z, 'pedra', .0026, tomba=0, red=.006, omb=.008); d = (e - b); [L.ouro(mo.fita([b + d * u, b + d * (u + .045)], .020), z + .002, .0016, tomba=0, red=.003, omb=.004) for u in (.16, .92)]; [L.mancha(bola(*(b + d * u), .0036, n=10), BREU) for u in np.linspace(.32, .84, 6)]
    for O, C, u, e, lado in (((.250, .500), (.262, .405), .56, e2, -1), ((.560, .505), (.612, .410), .60, e1, 1)):
        M_ = b + (e - b) * u; membro(L, [O, ((O[0] + C[0]) / 2 + lado * .008, (O[1] + C[1]) / 2), C], [.070, .066, .056], '#7e9c56', .030, 'pedra', .0036, '#33451f', lado=lado); membro(L, [C, ((C[0] + M_[0]) / 2, (C[1] + M_[1]) / 2 - .010), M_ + [lado * .030, -.012]], [.046, .040, .032], c, .032, sombra=s, lado=-lado)
        g = atan2(e[1] - b[1], e[0] - b[0]); d = np.array([cos(g), sin(g)]); n_ = np.array([-d[1], d[0]]) * (1 if lado > 0 else -1); L.peca(cv([M_ + n_ * .012 - d * .030, M_ + n_ * .040 - d * .024, M_ + n_ * .046 + d * .020, M_ + n_ * .012 + d * .034], 6), c, .040, 'concha', .0026, tomba=0, red=.005, omb=.010)
        for i in range(4): q = M_ + d * (.026 - i * .0175); L.peca(mo.fita(ab([q + n_ * .030, q + n_ * .012 + d * .002, q - n_ * .009], 6), [.0165, .0165, .0135]), c, .0475 - .0003 * i, 'concha', .0018, tomba=0, red=.004, omb=.006)
    # dusk over the dry half: the same man, already going down
    T.sombra(np.vstack([[(meio(y), y) for y in np.linspace(-.05, .95, 40)], [(.85, .95), (.85, -.05)]]), '#2a1638', .30, .012); return pronta(T)


FAZ = dict(senhora=senhora, pazuzu=pazuzu, talo=talo, dumuzi=dumuzi)
if __name__ == '__main__': banca('classico', FAZ)
