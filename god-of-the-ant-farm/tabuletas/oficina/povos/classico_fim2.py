# classico_fim2: more tablets of the First Cities thought anew by the finisher — the Lady of the serpents, Dumuzi, the spearmen, Humbaba, the Flood —,
# on the bench of classico_fim_corpo.
from classico_fim_corpo import *
from classico_moldura import _anel, _canto


def gata(L, z=.05):
    """A cat crouched on its paws, awake, looking to +x: one unit from haunch to nose."""
    c, e, cl = '#d58a3a', '#7a3d16', '#f3dfb4'; L.peca(mo.fita(ab([(-.42, .12), (-.70, .02), (-.80, -.24), (-.66, -.46), (-.50, -.38)], 10), [.13, .12, .10, .09]), c, z, 'pedra', .0028, tomba=0, red=.005, omb=.010)
    B = cv([(-.52, .0), (-.50, .30), (-.28, .46), (.02, .36), (.24, .34), (.36, .14), (.34, -.02), (-.1, -.04)], 7); L.peca(B, c, z + .002, 'pedra', .0032, tomba=0, red=.009, omb=.02)
    with L.dentro(B): [L.risca(ab([(-.40 + .13 * i, .46), (-.36 + .13 * i, .28), (-.42 + .13 * i, .12)], 6), [.010, .045, .008], e, .7) for i in range(5)]
    for x in (.20, .38): L.peca(cv([(x - .14, .10), (x + .02, .12), (x + .12, .02), (x + .10, -.05), (x - .14, -.05)], 5), c, z + .004, 'pedra', .0024, tomba=0, red=.005, omb=.01)
    H = L.em(.34, .44, .52, .08); [H.peca(P, c, z + .005, 'pedra', .0026, tomba=0, red=.006, omb=.01) for P in ([(-.40, .20), (-.36, .66), (-.04, .38)], [(.08, .38), (.40, .62), (.42, .16)])]
    [H.peca(P, '#b5634a', z + .007, 'pedra', .0010, tomba=0, red=.002) for P in ([(-.32, .28), (-.30, .52), (-.14, .38)], [(.18, .38), (.35, .50), (.36, .26)])]
    f = cv([(-.44, .06), (-.34, .34), (.0, .42), (.36, .32), (.46, .04), (.32, -.24), (.04, -.36), (-.28, -.26)], 7); H.peca(f, c, z + .008, 'pedra', .0030, tomba=0, red=.010, omb=.02)
    with H.dentro(f): H.sombra(bola(.10, -.20, .20, .13), cl, .95, .02); [H.risca([(x * .5 + .02, .40), (x * .3 + .03, .24)], [.05, .02], e, .8) for x in (-.4, 0, .4)]
    for x in (-.16, .22):
        H.forma(bola(x, .06, .115, .100), BREU, z + .0165, .001, .004); H.forma(bola(x, .06, .094, .080), '#d8e24a', z + .017, .002, .006); H.mancha(bola(x + .02, .06, .028, .072), BREU); H.mancha(bola(x - .02, .09, .018), '#ffffff')
    H.peca([(.0, -.08), (.12, -.08), (.06, -.15)], '#8a3a2a', z + .018, 'pedra', .0010, tomba=0, red=.002); H.risca(ab([(-.06, -.24), (.02, -.21), (.06, -.15), (.10, -.21), (.18, -.24)], 5), .022, e, .9)
    [H.risca([(.06 + s * .14, -.14 - .03 * i), (.06 + s * .56, -.08 - .09 * i)], [.014, .004], CONCHA, .2) for s in (-1, 1) for i in range(2)]


def acafrao(L, cor='#8a5ac0', z=.01):
    """A crocus, one high: its blades, its cup, three red threads."""
    for a in (-.42, -.18, .22, .46): L.peca(mo.fita(ab([(0, 0), (a * .45, .32), (a * 1.1, .52 - abs(a) * .3)], 7), [.05, .06, .01]), MALAQ, z, 'pedra', .0020, tomba=0, red=.003, omb=.005)
    L.peca(mo.fita([(0, 0), (.0, .56)], .05), '#8fae6a', z, 'pedra', .0018, tomba=0)
    for i, a in enumerate((.62, -.62, .30, -.30, 0)):
        L.peca(mo.poe(cv([(0, -.05), (.20, -.13), (.44, .0), (.20, .13), (0, .05)], 5), 0, .54, pi / 2 + a), mix(cor, '#ffffff', .12 * (i % 3)), z + .001 + .0008 * i, 'pedra', .0022, tomba=0, red=.005, omb=.010)
    [L.linha([(0, .72), (.05 * d, 1.02)], .022, '#d8501c', .2) for d in (-1.2, 0, 1.2)]


def senhora():
    """She turns between two serpents, skirts and hair still following: one winds down her raised arm to look at the cat, the other she holds out, reared toward us."""
    T = Mesa(BETUME, 61); L = T.em(0, 0, 1); c, s, sg = PELE['mel']; cab, luz = '#1c1210', '#6b3a26'; vm, vm2 = '#c0451f', '#561408'
    faixas(T, -.02, .92, .036, lambda x, y, r: mix('#2c7fa6', '#bfe0d8', float(np.clip(1 - hypot(x - .42, (y - .60) * .9) / .52 + r.normal(0, .05), 0, 1))), (.08, .20), onda=lambda x, y: .010 * np.sin(x * 20 - y * 16), seed=8)
    for x, k, cr in ((.070, .150, '#8a5ac0'), (.725, .165, '#8a5ac0'), (.660, .115, '#d8a02c'), (.025, .105, '#d8a02c'), (.775, .110, '#d8a02c'), (.125, .100, '#d8a02c')): acafrao(L.em(x, .040, k), cr, .008)
    # the locks, flung to the left by the turn
    for i in range(7):
        y = .73 - .012 * i; P = [(.385, y), (.300 - .008 * i, .700 - .030 * i), (.215 - .004 * i, .690 - .052 * i), (.150 + .012 * i, .655 - .058 * i), (.105 + .020 * i, .690 - .072 * i)]
        trama(L, P, [.026, .028, .022, .010], cab, luz, .010 + .0008 * i)
    # the skirt: seven flounces that swing out to one side
    E = [(.352, .452), (.300, .392), (.225, .305), (.130, .235), (.045, .185)]; D = [(.462, .452), (.520, .385), (.562, .270), (.600, .150), (.650, .050)]
    [(segmento(L, (x - .01, .16), (x, y + .05), .034, .020, c, .008, sombra=s), pe_sandalia(L, x - .012, y, .085, g, 'mel', .010)) for x, y, g in ((.300, .038, -.1), (.480, .024, 0))]
    folhos(L, E, D, 7, 9, ('#e2a83a', vm, CONCHA2, '#1f6a8c', '#e2a83a', vm, CONCHA2), .018, .10)
    # the apron, a tongue of cream with embroidered waves
    A = cv([(.358, .450), (.405, .435), (.458, .450), (.492, .380), (.490, .290), (.440, .235), (.375, .245), (.338, .310), (.336, .390)], 9); L.peca(A, CONCHA, .040, 'concha', .0036, tomba=0, red=.008, omb=.03)
    with L.dentro(A):
        for j in range(4):
            y = .275 + .047 * j
            for i in range(-1, 5):
                x = .335 + .042 * i + .012 * (j % 2)
                L.linha(np.vstack([ab([(x - .022, y - .010), (x + .004, y - .010)], 4)[:-1], mo.espiral(x + .010, y, .0105, .002, -pi / 2, 1.2, 24)]), [.0034, .0046, .0030], ('#1f6a8c', vm)[j % 2], .5)
    L.ouro(_anel(A, .0085), .043, .0020, tomba=0, red=.004, omb=.005)
    [L.peca(mo.fita(ab([(.352 + .030 * i, .243 + .012 * abs(i - 1.8)), (.350 + .032 * i, .205 + .012 * abs(i - 1.8))], 4), [.012, .016]), (vm, '#1f6a8c')[i % 2], .038, 'pedra', .0020, tomba=0, red=.004, omb=.006) for i in range(5)]
    # the serpent on the high arm, behind it
    serpe(L, [(.500, .405), (.560, .420), (.640, .460), (.705, .530), (.700, .610), (.640, .650), (.598, .705), (.640, .760), (.690, .800), (.660, .850), (.590, .848), (.545, .815)], .034, '#2f7d62', '#e9c26a', .048, cab=1.15)
    # the trunk, laced and closed to the neck
    B = cv([(.338, .640), (.312, .610), (.325, .560), (.352, .510), (.355, .440), (.408, .425), (.462, .440), (.460, .505), (.492, .560), (.500, .610), (.472, .640), (.405, .625)], 9)
    tecido(L, B, vm, .050, [(.36, .64), (.46, .64)], [(.365, .44), (.39, .43), (.43, .43), (.45, .44)], vm2, .010, .004, .012, .035)
    L.incha(bola(.370, .568, .036, .034), .008, .016); L.incha(bola(.455, .565, .034, .034), .008, .016); F_ = cv([(.385, .632), (.432, .632), (.428, .55), (.420, .440), (.398, .440), (.392, .55)], 6)
    L.peca(F_, CONCHA, .052, 'concha', .0026, tomba=0, red=.004, omb=.010)
    [(L.linha([(.390, .606 - .026 * i), (.428, .592 - .026 * i)], .0046, '#1f6a8c', .5), L.linha([(.428, .606 - .026 * i), (.390, .592 - .026 * i)], .0046, '#1f6a8c', .5)) for i in range(6)]
    [L.ouro(mo.fita(ab([(x0, .635), (x1, .550), (x2, .442)], 8), .0075), .056, .0018, tomba=0, red=.003, omb=.004) for x0, x1, x2 in ((.380, .388, .396), (.438, .431, .422))]
    for d, cr in ((.0, '#1f6a8c'), (-.019, FOLHA_OURO), (-.036, vm)):
        L.peca(mo.fita(ab([(.346, .458 + d), (.408, .444 + d), (.470, .458 + d)], 8), .021), cr, .056 + abs(d) * .02, 'ouro' if cr == FOLHA_OURO else 'pedra', .0028, tomba=0, red=.006, omb=.009)
    # neck, head
    L.peca(cv([(.368, .690), (.366, .650), (.340, .636), (.405, .610), (.470, .634), (.446, .650), (.442, .690)], 7), c, .054, 'concha', .0032, tomba=0, red=.007, omb=.03)
    L.sombra(cv([(.37, .68), (.41, .650), (.45, .68), (.42, .70)], 5), s, .8, .010)
    contas_(L, [(.358, .640), (.405, .618), (.456, .638)], .0085, ('#1f6a8c', FOLHA_OURO, vm), .060)
    H = busto(L, .412, .728, .160, 'mel', .06, False, .054); H.f = .7
    H.peca(cv([(-.05, .56), (-.40, .46), (-.52, .10), (-.46, -.30), (-.24, -.30), (.30, .0), (.38, .36)], 8), cab, -.003, 'pedra', .004, tomba=0, red=.008, omb=.03)
    rosto(H, 'mel', .98, (.42, .22), .80, .80, (.004, .010, .010, .004), 'sorri', .12, .98, 1.0, '#3a2412', .96, cab, '#a83a28', .038)
    H.peca(np.vstack([ab([(.355, .12), (.29, .27), (.12, .35), (-.08, .32), (-.25, .19), (-.31, .0), (-.33, -.22)], 8), ab([(-.44, -.20), (-.46, .10), (-.36, .40), (-.08, .56), (.22, .53), (.36, .38)], 8)]), cab, .018, 'pedra', .004,
            tomba=0, red=.007, omb=.02)
    for i in range(6): u = i / 5; cacho(H, np.interp(u, [0, .5, 1], [-.27, -.0, .32]), np.interp(u, [0, .35, .7, 1], [.12, .30, .36, .22]), .064, cab, 1 if i % 2 else -1, .022, i, luz)
    e_ = H.p([(-.37, -.16)])[0]; L.ouro(_anel(bola(e_[0], e_[1], .013, n=30), .0055), .080, .0020, tomba=0, red=.004, omb=.004)
    q = lambda d: ab([(-.44, .30 + d), (-.12, .44 + d), (.16, .45 + d), (.39, .33 + d)], 9); H.peca(mo.fita(q(.02), .17, (0, 0)), '#1f6a8c', .028, 'pedra', .004, tomba=0, red=.005, omb=.012)
    [H.ouro(mo.fita(q(d), .036, (0, 0)), .032, .0026, tomba=0, red=.004, omb=.005) for d in (-.065, .105)]
    for i in range(5): w = q(.02)[int((i + .5) / 5 * len(q(0)))]; g = H.p([w])[0]; roseta_(T, g[0], g[1], .0115, 7, z=.086, miolo=vm, fio=.0012)
    gata(L.em(.405, .812, .088, .02), .092)
    # the high arm, the coil that crosses it
    braco_nu(L, (.482, .615), (.592, .590), (.622, .700), (.038, .031, .021), 'mel', .062, 1); manga(L, (.470, .622), (.552, .604), .043, vm, .066, 3, vm2, '#e9c26a', 1.12); punho_(L, .630, .735, .054, 'mel', -.35, z=.076)
    L.ouro(mo.poe([(-.006, -.024), (.006, -.024), (.006, .024), (-.006, .024)], .617, .690, 1.3), .074, .0022, tomba=0)
    # the arm held out, its serpent reared at us
    serpe(L, [(.330, .330), (.250, .330), (.180, .370), (.150, .440), (.175, .500), (.150, .560), (.110, .600), (.075, .640), (.085, .690), (.130, .712), (.172, .690)], .036, '#2f7d62', '#e9c26a', .060, cab=1.25)
    braco_nu(L, (.332, .612), (.232, .535), (.150, .535), (.038, .031, .021), 'mel', .070, -1); manga(L, (.342, .622), (.272, .562), .043, vm, .074, 3, vm2, '#e9c26a', 1.12); punho_(L, .128, .545, .054, 'mel', .75, True, z=.084)
    L.ouro(mo.poe([(-.006, -.024), (.006, -.024), (.006, .024), (-.006, .024)], .168, .535, .0), .082, .0022, tomba=0)
    return pronta(T)


def dumuzi():
    """He plays with the lamb on his neck, its muzzle at his cheek; to his left the year is barley, to his right it dries as the leaves go by."""
    T = Mesa(BETUME, 34); L = T.em(0, 0, 1); r = T.rng; c, s, sg = PELE['mel']; cab, luz = '#231511', '#6b4630'; seco = lambda x, y: float(np.clip((x - .43 - .05 * sin(y * 9 + 1) - .10 * (y - .4)) / .17 + r.normal(0, .10), 0, 1))
    faixas(T, .285, .92, .036, lambda x, y, r: mix(mix('#f6dc92', '#86bfae', float(np.clip((y - .40) / .45, 0, 1))), mix('#c0683e', '#4a2a4c', float(np.clip((y - .36) / .42, 0, 1))), seco(x, y)), (.08, .18), seed=3, onda=lambda x,
            y: .010 * np.sin(x * 9 + y * 6))
    faixas(T, -.02, .285, .034, lambda x, y, r: mix('#5e8f3e', '#9a6a3c', seco(x, y)), (.06, .14), .001, seed=5, onda=lambda x, y: .012 * np.sin(x * 13 + y * 20))
    for i in range(14): a = 2 * pi * i / 14; L.peca(mo.poe([(.048, -.009), (.088 - .016 * (i % 2), 0), (.048, .009)], .110, .660, a), '#e8a02c', .004, 'pedra', .0024, tomba=.04)
    L.ouro(bola(.110, .660, .042), .005, .003, tomba=0, red=.006, omb=.02)
    for x, H, g, cai in ((.040, .50, .08, .3), (.085, .40, .02, .4), (.140, .46, -.04, .35), (.015, .34, .12, -.2), (.185, .36, -.06, .4), (.115, .30, .08, .4)): espiga(L, x, .0, H, g, '#dcbc44', .008 + .001 * (x > .1), cai, 8, 1.4)
    [roseta_(T, x, y, R, 7, cr, .016, '#e9b944', mat='pedra' if cr == CORNAL else 'concha', fio=.0018) for x, y, R, cr in ((.050, .075, .024, CORNAL), (.150, .065, .021, CONCHA), (.100, .130, .018, CONCHA), (.205, .110, .018, CORNAL))]
    # the dry side: cracked soil, a tree that has let go
    for i in range(11): x, y = r.uniform(.56, .79), r.uniform(.03, .25); L.risca(np.cumsum(np.vstack([[(x, y)], r.normal(0, .022, (5, 2))]), 0), [.005, .004, .001], '#2f1c10', .9)
    tr = lambda P, w: L.peca(mo.fita(ab(P, 9), w), '#4a2c22', .010, 'pedra', .0030, tomba=0, red=.005, omb=.010)
    tr([(.735, .05), (.722, .22), (.740, .40), (.728, .55), (.748, .68)], [.040, .030, .024, .016, .005]); [tr(P, w) for P, w in (([(.735, .38), (.690, .47), (.672, .57), (.640, .63)], [.018, .013, .009, .003]),
            ([(.730, .50), (.775, .57), (.785, .66)], [.014, .010, .003]), ([(.675, .55), (.690, .62), (.680, .69)], [.009, .007, .002]),
        ([(.732, .58), (.705, .65), (.710, .73)], [.010, .007, .002]))]
    for x, y, a, k, cr in ((.300, .860, .3, .040, '#6f9a3e'), (.180, .825, -.5, .036, '#8aa83e'), (.455, .845, 2.2, .040, '#c9a43a'), (.560, .800, -.7, .040, '#d8782c'), (.625, .735, .6, .036, '#c2502a'),
            (.580, .660, -1.3, .034, '#a8402a'), (.665, .425, .4, .036, '#c2502a'), (.700, .300, -.4, .034, '#8a3a26'), (.640, .100, .2, .038, '#a8402a'), (.760, .125, 2.6, .034, '#8a3a26')):
        F_ = L.em(x, y, k, a); F_.peca(cv([(-.7, 0), (-.2, .36), (.35, .30), (.9, .05), (.35, -.26), (-.2, -.34)], 6), cr, .012, 'pedra', .0024, tomba=.06, red=.004, omb=.010)
        F_.risca(ab([(-1.0, -.08), (-.2, .02), (.75, .04)], 6), [.07, .08, .02], mix(cr, BREU, .6), .8)
    # the tunic, its green going as it crosses him; the belt
    B = cv([(.130, -.05), (.150, .120), (.165, .290), (.180, .420), (.270, .480), (.430, .470), (.580, .480), (.655, .420), (.660, .280), (.650, .120), (.665, -.05)], 9)
    q = tecido(L, B, '#5f8f46', .014, [(.26, .47), (.57, .47)], [(.17, .10), (.24, .10), (.32, .10), (.42, .10), (.50, .10), (.58, .10), (.63, .10)], '#22381c', .015, .005, .014, .05)
    with L.dentro(B): L.sombra([(.47, .6), (.9, .6), (.9, -.1), (.44, -.1), (.50, .1), (.43, .25), (.50, .38)], '#8f4a24', .95, .035); L.sombra([(.56, .5), (.9, .5), (.9, -.1), (.60, -.1)], '#4d2116', .6, .05)
    tecido(L, cv([(.120, -.05), (.138, .100), (.40, .075), (.660, .100), (.680, -.05)], 7), '#e2cf9f', .018, [(.2, .1), (.6, .1)], [(.14, -.04), (.24, -.04), (.34, -.04), (.45, -.04), (.55, -.04), (.64, -.04)], '#6d5a34', .013, .004)
    L.peca(mo.fita(ab([(.134, .118), (.40, .092), (.664, .118)], 9), .044, (0, 0)), CORNAL, .024, 'pedra', .0036, tomba=0, red=.007, omb=.014)
    losangos(T, ab([(.144, .118), (.40, .093), (.654, .118)], 9), .036, .026, (CONCHA, FOLHA_OURO), .029, FOLHA_OURO)
    # the lamb round his neck
    W_ = cv([(.085, .520), (.120, .590), (.230, .620), (.400, .610), (.580, .610), (.690, .560), (.705, .490), (.650, .445), (.560, .460), (.420, .470), (.280, .455), (.160, .445)], 9); velo(L, W_, .024, z=.022, seed=4)
    for P in ([(.630, .480), (.585, .400), (.500, .335), (.420, .305)], [(.560, .480), (.520, .410), (.460, .350), (.405, .320)], [(.215, .465), (.245, .395), (.310, .340), (.385, .310)], [(.285, .470), (.310, .410), (.350, .350), (.400, .315)]):
        L.peca(mo.fita(ab(P, 10), [.052, .040, .028, .026]), '#d8c3a0', .030, 'concha', .0034, tomba=0, red=.007, omb=.018)
    for x, y, a in ((.445, .290, -.5), (.430, .275, -.9), (.360, .285, 3.7), (.380, .272, 4.1)):
        L.peca(mo.poe(cv([(-.02, -.014), (.022, -.016), (.030, .0), (.022, .014), (-.02, .013)], 4), x, y, a), '#4a3324', .031, 'pedra', .0026, tomba=0, red=.005, omb=.010)
    L.peca(mo.fita(ab([(.378, .322), (.402, .300), (.428, .322)], 6), .024), CORNAL, .040, 'pedra', .0030, tomba=0, red=.007, omb=.010)
    [L.peca(mo.fita(ab([(.402, .300), (.402 + d, .262), (.402 + d * 1.4, .225)], 6), [.014, .012, .010]), CORNAL, .042, 'pedra', .0024, tomba=0, red=.005, omb=.007) for d in (-.018, .014)]
    # neck and head
    L.peca(cv([(.355, .600), (.350, .530), (.320, .490), (.415, .455), (.510, .490), (.485, .530), (.485, .600)], 7), c, .030, 'concha', .0032, tomba=0, red=.007, omb=.03)
    L.sombra(cv([(.35, .59), (.42, .53), (.49, .58), (.46, .62)], 5), s, .85, .014)
    H = busto(L, .425, .690, .250, 'mel', .02, False, .034); H.peca(cv([(-.05, .52), (-.38, .44), (-.48, .12), (-.44, -.20), (-.34, -.30), (.3, .0), (.37, .3)], 8), cab, -.002, 'pedra', .004, tomba=0, red=.007, omb=.02)
    rosto(H, 'mel', .98, (-.25, -.35), .52, .52, (.026, .030, .030, .020), 'bico', .0, 1.0, 1.7, '#5a3216', .96, cab, '#b5503a', .042); barba_(H, '#3a231a', -.62, 5, .050, .018, .90, luz, False)
    for j, (n, y0, R) in enumerate(((7, .0, .092), (6, .10, .088), (5, .20, .080))):
        for i in range(n): u = (i + .5 * (j % 2)) / (n - 1); a = 2.95 - 2.55 * min(1, u); cacho(H, .0 + cos(a) * (.40 - .07 * j), .13 + sin(a) * (.30 - .0 * j) + y0 * .55, R, mix(cab, luz, .10 * (i % 3)), 1 if i % 2 else -1, .020 + .001 * j, i, luz)
    for i in range(4): cacho(H, -.40 + .03 * (i % 2), .06 - .11 * i, .072, cab, 1 if i % 2 else -1, .022, i, luz)
    H.peca(mo.fita(ab([(-.41, .19), (-.14, .335), (.14, .345), (.36, .235)], 9), .058), CORNAL, .030, 'pedra', .0032, tomba=0, red=.005, omb=.010)
    [H.peca(bola(x, y, .020), CONCHA, .034, 'concha', .0014, tomba=0, red=.003, omb=.005) for x, y in ((-.30, .26), (-.14, .335), (.02, .355), (.17, .335), (.30, .275))]
    cordeiro(L, .205, .600, .205, False, .10, z=.044)
    # the double pipe, the hands on it
    m = H.p([(.125, -.262)])[0]
    for d, l in ((-.10, .33), (.055, .35)):
        g = -1.02 + d; e = m + np.array([cos(g), sin(g)]) * l; L.peca(mo.fita([m, e], [.015, .020, .025], (.4, 0)), '#d9a75a', .058, 'pedra', .0034, tomba=0, red=.007, omb=.010); u = (e - m) / l
        for t in (.26, .60, .98): o = m + u * l * t; L.ouro(mo.poe([(-.006, -.015), (.006, -.015), (.006, .015), (-.006, .015)], o[0], o[1], g), .063, .0022, tomba=0, red=.003, omb=.004)
        [L.mancha(bola(*(m + u * l * t), .0040), BREU) for t in (.70, .77, .84, .91)]
    o = lambda t, d: m + np.array([cos(-1.02 + d), sin(-1.02 + d)]) * t
    P1, P2 = o(.165, -.10), o(.235, .055)
    braco_dobrado(L, (.222, .415), (.290, .225), P1 + [-.045, -.022], (.060, .044, .029), 'mel', .046, '#5f8f46', '#22381c', '#e9c26a', 1)
    braco_dobrado(L, (.628, .415), (.700, .235), P2 + [.030, -.040], (.058, .043, .029), 'mel', .046, '#a5542a', '#4d2116', '#e9c26a', -1)
    punho_(L, P1[0], P1[1], .070, 'mel', -1.02 - .10 + pi / 2, z=.066); punho_(L, P2[0], P2[1], .070, 'mel', -1.02 + .055 + pi / 2, True, z=.068)
    return pronta(T)


def elmo_(H, cor='#c4713a', crista='#8a2a1c', z=.024):
    """A helmet of copper on a head of `rosto`: pointed, a rim, a cheek-piece that leaves the ear."""
    H.peca(cv([(-.47, -.02), (-.50, .20), (-.42, .42), (-.20, .62), (-.04, .86), (.02, .92), (.07, .84), (.20, .60), (.36, .40), (.40, .20), (.10, .30), (-.18, .26), (-.33, .10), (-.36, -.10)], 8), cor, z, 'bronze', .0040, tomba=0, red=.014, omb=.05)
    H.peca(cv([(-.47, .02), (-.33, .08), (-.27, -.10), (-.245, -.30), (-.30, -.40), (-.41, -.30), (-.47, -.14)], 7), mix(cor, '#ffffff', .08), z + .003, 'bronze', .0034, tomba=0, red=.009, omb=.02)
    q = ab([(-.49, .06), (-.31, .20), (-.05, .31), (.20, .29), (.41, .18)], 9); H.peca(mo.fita(q, .075, (0, 0)), mix(cor, '#ffe0b0', .35), z + .006, 'bronze', .0030, tomba=0, red=.006, omb=.010)
    [H.peca(bola(*q[int((i + .5) / 9 * len(q))], .017, n=12), '#f2c892', z + .011, 'bronze', .0012, tomba=0, red=.0035, omb=.005) for i in range(9)]
    H.risca(ab([(.01, .86), (.06, .58), (.12, .34)], 7), [.006, .020, .012], mix(cor, BREU, .6), .8); H.peca(bola(-.37, -.18, .030), '#f2c892', z + .010, 'bronze', .0014, tomba=0, red=.004)


def lanca(L, x, y, g, l, z, cor='#7a4a26'):
    """A spear, its foot at (x, y), l long: ash, a gold collar, a leaf of copper."""
    S_ = L.em(x, y, 1, g - pi / 2); S_.peca(mo.fita([(0, 0), (0, l * .84)], .0165, (0, 0)), cor, z, 'pedra', .0030, tomba=0, red=.006, omb=.008)
    S_.peca(cv([(-.009, l * .83), (-.030, l * .88), (-.017, l * .95), (0, l), (.017, l * .95), (.030, l * .88), (.009, l * .83)], 6), '#c4713a', z + .003, 'bronze', .0030, tomba=0, red=.007, omb=.014)
    S_.risca([(0, l * .85), (0, l * .985)], [.003, .001], '#4a2410', .9); S_.ouro(caixa(-.0125, l * .79, .0125, l * .84), z + .004, .0022, tomba=0, red=.004, omb=.006)


def lanceiro():
    """The line at dawn, seen from inside it: the grey one lays his hand on the shoulder of the next, who turns to him; behind them, helmets and points of copper."""
    T = Mesa(BETUME, 71); L = T.em(0, 0, 1); r = T.rng
    faixas(T, .10, .92, .038, lambda x, y, r: mix('#fbe7b4', mix('#e9c892', '#8fb0ac', float(np.clip((y - .60) / .28, 0, 1))), float(np.clip((hypot(x - .06, (y - .45)) - .10) / .45 + r.normal(0, .06), 0, 1))), (.09, .2), seed=12)
    L.peca(bola(.045, .475, .085), '#f0a03c', .004, 'pedra', .0034, tomba=0, red=.006, omb=.02)
    # the ranks: points, helmets, one behind another, paler as they go
    for i in range(13): x = .045 + .062 * i; h = .60 + .05 * sin(i * 2.1) + .10 * (i % 3 == 0); lanca(L, x + .02, .20, pi / 2 - .07, h, .006, '#a98a60')
    for i, x in enumerate((.03, .125, .225, .325, .43, .535, .64, .745)):
        y = .450 + .014 * sin(i * 1.9); H = busto(L, x, y, .125, ('mel', 'escura', 'morena')[i % 3], 0, False, .008); H.f = .6
        L.peca(cv([(x - .070, .20), (x - .066, .355), (x - .02, .395), (x + .035, .395), (x + .070, .355), (x + .075, .20)], 6), ('#a8683c', '#8f4a34', '#b98a54')[i % 3], .008, 'pedra', .0030, tomba=0, red=.008, omb=.03)
        rosto(H, ('mel', 'escura', 'morena')[i % 3], 1., (.3, .1), .8, .8, (0, 0, 0, 0), 'reta', .0, 1., 1., '#3a2412'); barba_(H, '#241713', -.72, i, .070, .018, .92, None, i % 2 == 0); elmo_(H, mix('#b56a3a', '#8a6a5a', .25))
    # the wall of lapis the line stands on, its border
    T.forma(caixa(-.05, -.05, .85, .085), BETUME, .012, 0, .002)
    faixas(T, -.03, .070, .034, lambda x, y, r: mix(LAPIS, LAPIS2, r.uniform(0, .6)), (.05, .09), .012, 'lapis', seed=2)
    # the friend: grey, broad, his arm laid across
    homem(L, .215, .600, .235, 'escura', '#8a7a6c', ('#2f6a66', '#0f2a2c'), .06, False, (.35, .10), .55)
    lanca(L, .070, -.02, pi / 2 - .035, .93, .052)
    c, s, sg = PELE['escura']; braco_dobrado(L, (.075, .400), (.045, .200), (.070, .285), (.062, .046, .032), 'escura', .046, '#2f6a66', '#0f2a2c', '#c4713a', -1); punho_(L, .083, .322, .076, 'escura', -.035, z=.062)
    # the leader, turned back to him
    homem(L, .565, .640, .250, 'mel', '#2a1a14', ('#b8321f', '#4d0f0a'), -.04, True, (.75, -.20), .0)
    for x, y in ((.480, .285), (.655, .285), (.480, .165), (.655, .165)): L.peca(bola(x, y, .030), '#c4713a', .044, 'bronze', .0032, tomba=0, red=.007, omb=.014); L.peca(bola(x, y, .013), '#f2c892', .050, 'bronze', .0024, tomba=0, red=.006, omb=.010)
    T.sombra(mo.fita(ab([(.300, .395), (.42, .400), (.50, .425)], 8), .06), '#2a0806', .5, .02)
    braco_dobrado(L, (.295, .400), (.352, .268), (.386, .392), (.062, .047, .031), 'escura', .056, '#2f6a66', '#0f2a2c', '#c4713a', 1)
    L.peca(mo.fita([(.372, .350), (.381, .382)], .076, (0, 0)), '#c4713a', .072, 'bronze', .0030, tomba=0, red=.006, omb=.010)
    mao_(L, .388, .412, .12, .125, 'solta', 'escura', .074)
    lanca(L, .735, -.02, pi / 2 + .045, .95, .062); braco_dobrado(L, (.700, .420), (.745, .225), (.715, .290), (.064, .047, .032), 'mel', .056, '#b8321f', '#4d0f0a', '#c4713a', -1); punho_(L, .717, .330, .078, 'mel', .045, True, z=.074)
    return pronta(T)


def homem(L, x, y, k, pele, barba, manto, g, vira, olhar, idade):
    """A soldier to the waist: the mantle of felt pinned on the breast, a band of lapis, the neck, the head under its helmet. (x, y): the middle of his head."""
    c, s, sg = PELE[pele]; w = k * .92; b = y - k * .86
    M = cv([(x - w * .95, -.05), (x - w * .92, b - .13), (x - w * .72, b - .015), (x - w * .30, b + .045), (x + w * .30, b + .045), (x + w * .72, b - .015), (x + w * .92, b - .13), (x + w * .95, -.05)], 9)
    tecido(L, M, manto[0], .026, [(x - w * .3, b + .04), (x + w * .3, b + .04)], [(x + w * u, .0) for u in (-.8, -.5, -.2, .15, .5, .8)], manto[1], .014, .005, .014, .05)
    bainha(L, [(x - w * .52, b + .030), (x - w * .1, b - .060), (x + w * .30, b - .16), (x + w * .80, b - .245)], k * .155, LAPIS, (FOLHA_OURO, CONCHA, CORNAL), .036)
    L.peca(cv([(x - k * .24, y - k * .30), (x - k * .26, b + .01), (x - k * .42, b + .035), (x, b - .02), (x + k * .42, b + .035), (x + k * .22, b + .01), (x + k * .18, y - k * .30)], 7), c, .038, 'concha', .0032, tomba=0, red=.007, omb=.03)
    H = busto(L, x, y, k, pele, g, vira, .040); H.f = .75
    rosto(H, pele, 1.02, olhar, .72, .72, (.012, .024, .018, .004), 'sorri', idade, 1.08, 1., '#4a2c14', 1.04, mix(barba, BREU, .4), None, .042); barba_(H, barba, -.84, int(x * 90), .054, .019, 1., None, True); elmo_(H)


def corda(T, a, b, w, cor, z, fio=.0016):
    """Rain as a rope: a thin twisted cord from a to b."""
    a, b = np.array(a, float), np.array(b, float); d = b - a; l = hypot(*d); d /= l; n = np.array([-d[1], d[0]]); T.peca(mo.fita([a, b], w, (0, 0)), cor, z, 'concha', fio, tomba=0, red=w * .42, omb=w * .8)
    for i in range(int(l / (w * 1.7))): o = a + d * w * 1.7 * (i + .5); T.linha([o - n * w * .42 - d * w * .5, o + n * w * .42 + d * w * .5], w * .20, mix(cor, '#0a0f22', .75), .8)


def predio(L, x0, x1, topo, cor, z, janela=None, seed=1):
    """A house of mud brick whose foot is under the water: its courses, its stepped crown."""
    r = np.random.default_rng(seed); faixas_ = int((topo + .05) / .034); L.peca(caixa(x0, -.05, x1, topo), mix(cor, BREU, .4), z, 'barro', .0036, tomba=0, red=.005, omb=.02)
    for j in range(faixas_):
        x = x0 + .002; y = topo - .034 * (j + 1)
        while x < x1 - .004: w = min(r.uniform(.045, .085), x1 - .002 - x); L.peca(caixa(x + .001, y + .001, x + w - .001, y + .033), mix(cor, '#2a1c18', r.uniform(0, .22)), z + .002, 'barro', .0020, tomba=.03, red=.004, omb=.008); x += w
    n = max(2, int(round((x1 - x0) / .062))); e = (x1 - x0 + .016) / n; L.peca(caixa(x0 - .010, topo - .004, x1 + .010, topo + .012), mix(cor, '#ffffff', .12), z + .004, 'barro', .0026, tomba=0, red=.004, omb=.008)
    for i in range(n):
        a = x0 - .008 + e * i
        L.peca([(a + e * .08, topo + .012), (a + e * .92, topo + .012), (a + e * .92, topo + .024), (a + e * .72, topo + .024), (a + e * .72, topo + .038), (a + e * .28, topo + .038), (a + e * .28, topo + .024),
                (a + e * .08, topo + .024)], mix(cor, '#ffffff', .06), z + .004, 'barro', .0024, tomba=.03, red=.004, omb=.008)
    if janela: x, y, h = janela; L.peca(np.vstack([[(x - h * .4, y)], ab([(x - h * .4, y + h * .6), (x, y + h), (x + h * .4, y + h * .6)], 7), [(x + h * .4, y)]]), '#0d0a14', z + .005, 'pedra', .0030, tomba=0, red=.002)


def copa(L, k, z, g=0.):
    """What the water has left of a palm: its crown, blown one way."""
    for i, a in enumerate((2.9, .15, 2.35, .65, 1.85, 1.2)):
        P = ab([(0, 0), (cos(a) * .5, sin(a) * .5 + .12), (cos(a) * .95 + .10, sin(a) * .55 - .12)], 9) * k; f = mo.fita(P, [.05 * k, .20 * k, .15 * k, .02 * k])
        L.peca(f, ('#2f6f5a', '#3f8a66', '#265a50')[i % 3], z + .0006 * i, 'pedra', .0028, tomba=.03, red=.005, omb=.010)
        L.risca(P, [.001, .003, .001], '#0c2620', .8); t = np.gradient(P, axis=0); t /= np.hypot(*t.T)[:, None]
        [L.risca([P[j], P[j] + (np.array([-t[j, 1], t[j, 0]]) * s + t[j]) * .075 * k], .0016, '#0c2620', .7) for j in range(3, len(P) - 3, 3) for s in (-1, 1)]


def diluvio():
    """The last window above the water: a woman lifts a lamp to see how far it is; from the left the sea stands up."""
    T = Mesa(BETUME, 83); L = T.em(0, 0, 1); r = T.rng; wx, wy = .435, .475
    faixas(T, .24, .92, .040, lambda x, y, r: mix(mix('#3a3568', '#151a3c', float(np.clip((y - .3) / .5 + r.normal(0, .08), 0, 1))), '#6a4a78', float(np.clip(r.normal(.12, .14), 0, .6))), (.09, .22), seed=7)
    for x, y, R, s_ in ((.665, .815, .070, -1), (.500, .870, .062, -1), (.330, .850, .070, 1), (.775, .720, .050, -1)):
        for k_, cr in ((1.25, '#2c3050'), (1., '#4a5074')): L.peca(bola(x, y, R * k_, R * k_ * .92, .2 * s_), cr, .003 + .001 * (k_ < 1.1), 'pedra', .0034, tomba=0, red=.010, omb=.03)
        L.peca(mo.fita(mo.espiral(x, y, R * .82, R * .12, 2.2, 1.7 * s_, 70), [R * .10, R * .22, R * .18, R * .10]), '#8a90b0', .008, 'concha', .0026, tomba=0, red=.006, omb=.010)
    for i in range(13): x = .05 + .068 * i + r.normal(0, .008); corda(T, (x + .16, .93), (x - .04, .16), .0052, '#7f8ab0', .009)
    # the city that is left: roofs and crowns at their own heights
    predio(L, .655, .790, .470, '#6d5348', .010, (.725, .380, .055), 3); copa(L.em(.700, .310, .115), 1, .016); predio(L, .080, .205, .410, '#5d4a48', .009, (.140, .330, .050), 4); copa(L.em(.625, .275, .080), 1, .014)
    predio(L, .235, .640, .690, '#a37a58', .016, None, 5); predio(L, .335, .545, .800, '#8d6850', .014, None, 6)
    [L.peca(mo.fita([(x, .748), (x, .772)], .020, (0, 0)), '#120d16', .020, 'pedra', .0026, tomba=0) for x in (.395, .440, .485)]
    # the window: its light, its sill
    Pm = np.vstack([[(wx - .128, .285)], [(wx - cos(a) * .128, .515 + sin(a) * .128) for a in np.linspace(0, pi, 40)], [(wx + .128, .285)]]); T.sombra(mo.fita(Pm, .07), '#ffb84a', .75, .035)
    L.ouro(mo.fita(np.vstack([ab(Pm[:2], 10)[:-1], Pm[1:-1], ab(Pm[-2:], 10)[1:]]), .030, (0, 0)), .024, tomba=0, red=.006, omb=.010)
    lx, ly = .515, .415; T.forma(Pm, '#e08a2c', .018, 0, .004)
    with T.dentro(Pm):
        tesselas(T, .29, .27, .58, .66, .024, '#f0a83c', .0185, (lx, ly + .03), mat='pedra', troca=lambda x, y: (mix('#ffe8a4', mix('#eda23a', '#a8481f', float(np.clip((hypot(x - lx, y - ly) - .12) / .13, 0, 1))),
                float(np.clip(hypot(x - lx, y - ly) / .13, 0, 1))), 'pedra'))
        V = cv([(.375, .625), (.315, .580), (.300, .480), (.290, .360), (.285, .26), (.470, .26), (.480, .350), (.455, .420), (.440, .500), (.440, .590)], 9)
        tecido(L, V, '#a8321f', .026, (.375, .62), [(.30, .30), (.33, .29), (.37, .29), (.41, .29), (.45, .30)], '#3f0d0c', .011, .004, .010, .03)
        tecido(L, cv([(.355, .425), (.400, .405), (.445, .425), (.475, .390), (.480, .26), (.330, .26), (.330, .380)], 8), '#234a86', .030, (.405, .42), [(.35, .28), (.39, .28), (.43, .28), (.46, .29)], '#0c1c3c', .010, .004, .009, .02)
        c, s, sg = PELE['mel']; L.peca(cv([(.372, .470), (.368, .435), (.350, .420), (.400, .398), (.445, .420), (.430, .440), (.430, .470)], 6), c, .032, 'concha', .0030, tomba=0, red=.006, omb=.02)
        H = busto(L, .400, .520, .178, 'mel', -.10, False, .032); H.f = .7; rosto(H, 'mel', .98, (.35, -.25), .72, .72, (.0, .034, .034, .0), 'meio', .0, .94, 1., '#4a2a14', .95, '#1c1210', '#a8402c', .036)
        H.peca(np.vstack([ab([(.35, .15), (.28, .30), (.10, .36), (-.10, .32), (-.26, .18), (-.32, .02)], 7), ab([(-.44, .05), (-.40, .32), (-.18, .50), (.12, .53), (.33, .42), (.39, .26)], 7)]), '#1c1210', .018, 'pedra', .0034,
                tomba=0, red=.006, omb=.015)
        E = cv([(.385, .30), (.20, .43), (-.05, .42), (-.27, .30), (-.36, .05), (-.36, -.25), (-.30, -.50), (-.52, -.62), (-.62, -.20), (-.58, .22), (-.40, .52), (-.08, .68), (.20, .64), (.37, .48)], 8)
        tecido(H, E, '#c2452a', .024, (.05, .67), [(.34, .38), (.12, .44), (-.12, .42), (-.30, .28), (-.38, .0), (-.40, -.40)], '#4d100c', .035, .003, .010, .03); H.sombra(bola(.40, -.1, .25, .4), '#ffc05a', .35, .08)
    lampada(L, lx - .006, ly + .008, .058, .040)
    braco_dobrado(L, (.365, .365), (.415, .300), (.470, .352), (.040, .031, .021), 'mel', .036, '#234a86', '#0c1c3c', '#e9c26a', 1); mao_(L, .468, .356, .42, .080, 'aberta', 'mel', .050)
    L.peca(caixa(.285, .262, .590, .296), '#c79a72', .044, 'barro', .0040, tomba=0, red=.007, omb=.014)
    # the water: bands, the lamp's long reflection, the wave that stands
    ag = ('#1c5a6e', '#17475f', '#123650', '#0f2a44'); xs = np.linspace(-.05, .85, 60)
    for j, y in enumerate((.262, .200, .135, .070)):
        cr = lambda x: y + .012 * np.sin(x * (15 - j) + 1.7 * j) + .006 * np.sin(x * 31 + j); Q = np.stack([xs, cr(xs)], 1); L.peca(np.vstack([Q, [(.85, -.05), (-.05, -.05)]]), ag[j], .046 + .002 * j, 'pedra', .0036, tomba=0, red=.007, omb=.02)
        L.peca(mo.fita(Q, .0085), mix('#dfe8dc', ag[j], .12 + .10 * j), .050 + .002 * j, 'concha', .0022, tomba=0, red=.004, omb=.005); [L.linha(np.stack([xs, cr(xs) - .020 * k_ - .006], 1), .0024, mix(ag[j], '#9fd0cc', .45), .4) for k_ in (1, 2)]
    for i, (w, dx) in enumerate(((.082, 0), (.066, .010), (.074, -.008), (.052, .012), (.060, -.012), (.040, .006), (.030, -.004), (.020, .004))):
        L.peca(bola(lx - .035 + dx, .246 - .027 * i, w * .72, .0070), mix('#ffd468', '#d8742a', i / 9), .056, 'pedra', .0022, tomba=0, red=.004, omb=.005)
    O = ab([(-.06, .10), (.06, .16), (.115, .28), (.105, .42), (.085, .54), (.110, .635), (.175, .668), (.232, .630), (.238, .575), (.205, .550)], 14); N = np.gradient(O, axis=0); N /= np.hypot(*N.T)[:, None]
    N = np.stack([-N[:, 1], N[:, 0]], 1); u = np.linspace(0, 1, len(O))[:, None]
    dentro = np.vstack([O[14:], ab([(.205, .550), (.178, .470), (.190, .370), (.250, .262)], 10), [(.10, .16)]]); L.peca(dentro, '#0f3a52', .060, 'pedra', .0036, tomba=0, red=.010, omb=.05)
    with L.dentro(dentro): [L.linha(ab([(.120 + .020 * i, .24), (.122 + .014 * i, .40), (.118 + .020 * i, .54), (.150 + .016 * i, .640 - .008 * i)], 10), [.002, .0045, .002], '#4fa3a4', .5, alfa=.8) for i in range(5)]
    for j, cr in enumerate(('#e8ecda', '#6fc0b8', '#2f8f9a', '#1f6f88', '#174f70', '#123f60')):
        d = .012 + .026 * j; g = 1 - .0 * j; Q = (O + N * d * (1 - .75 * u ** 2.2))[: len(O) - 7 * j]
        L.peca(mo.fita(Q, (.022 if j == 0 else .029) * (1 - .55 * np.linspace(0, 1, len(Q)) ** 2)), cr, .068 - .0012 * j, 'concha' if j == 0 else 'pedra', .0032, tomba=0, red=.007, omb=.012)
    for x, y, R, s_ in ((.255, .560, .020, 1), (.215, .528, .015, 1), (.268, .610, .012, 1), (.150, .695, .016, 1), (.100, .672, .013, -1)):
        L.peca(mo.fita(mo.espiral(x, y, R, R * .2, -pi / 2, 1.3 * s_, 30), [R * .3, R * .65, R * .4]), '#f4f0de', .074, 'concha', .0026, tomba=0, red=.005, omb=.008)
    [L.peca(bola(x, y, R), '#f4f0de', .072, 'concha', .0020, tomba=0, red=.005, omb=R) for x, y, R in ((.285, .570, .006), (.248, .500, .007), (.275, .528, .004), (.195, .710, .005), (.225, .690, .007), (.230, .470, .004))]
    espumas(T, .690, .255, .075, 4, '#e8ecda', .060)
    # a few cords of rain before everything
    for a, b in (((.700, .93), (.600, .30)), ((.800, .80), (.690, .10)), ((.300, .93), (.215, .40)), ((.860, .62), (.780, .05)), ((.130, .93), (.020, .20)), ((.610, .93), (.575, .70)), ((.350, .24), (.310, -.02)),
            ((.62, .22), (.59, -.02))):
        corda(T, a, b, .0088, '#e6ead8', .080, .0024)
    return pronta(T)


FAZ = dict(senhora=senhora, dumuzi=dumuzi, lanceiro=lanceiro, diluvio=diluvio)
if __name__ == '__main__': banca('classico', FAZ)
