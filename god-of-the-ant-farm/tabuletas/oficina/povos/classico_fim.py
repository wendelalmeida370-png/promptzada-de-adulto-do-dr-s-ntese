# classico_fim: the tablets of the First Cities thought anew by the finisher — Talos, Siduri, Inanna, Enki, the Lady of the serpents, the spearmen,
# Dumuzi —, on the bench of classico_fim_corpo.
#   bash …/tab/py.sh oficina/povos/classico_fim.py talo [--meio]
from classico_fim_corpo import *
from classico_moldura import _anel, _canto

CORN2_ = '#8a2a1c'


def pedregulho(L, x, y, R, z):
    """A torn rock: its ridges meet inside it, each face its own stone, those that look up the lightest."""
    P = np.array([(-.98, .10), (-.80, -.52), (-.30, -.88), (.22, -.80), (.74, -.92), (1.04, -.30), (.88, .26), (1.0, .56), (.44, .90), (-.06, .78), (-.52, .94), (-.86, .62)])
    a, b, c = np.array([(-.42, .22), (.34, .30), (.12, -.38)]); q = lambda *v: np.array(v) * R + [x, y]; L.peca(P * R + [x, y], '#4a433c', z, 'pedra', .0050, tomba=0, red=.004, omb=.01)
    F_ = [(P[0], P[1], a), (P[1], P[2], c, a), (P[2], P[3], c), (P[3], P[4], c), (P[4], P[5], b, c), (P[5], P[6], b), (P[6], P[7], P[8], b), (P[8], P[9], b), (P[9], P[10], a), (P[9], a, b), (P[10], P[11], a), (P[11], P[0], a), (a, b, c)]
    for f, cr in zip(F_, ('#8a7a68', '#6f6053', '#574a40', '#4d423a', '#65574a', '#94826a', '#bda98a', '#cdb996', '#c3b08e', '#d6c4a2', '#c9b693', '#a8967b', '#9d8b73')):
        L.peca(q(*f), cr, z + .012, 'pedra', .0026, tomba=.14, red=.004, omb=.010)
        m = np.mean(f, 0); [L.risca(q(m + [d, -.08], m + [d + .06, .02], m + [d + .02, .10]), [.0004, .0020, .0004], '#4a433c', .7) for d in (-.08, .08)]


def talo():
    """Seen from the sea: the giant of bronze pushes off the cliff, knee-deep in the waves, a rock drawn back over his shoulder; the ship is a toy below him."""
    T = Mesa(BETUME, 33); L = T.em(0, 0, 1); bz, b2, vd = '#c08040', '#6e4019', '#4f8a6c'
    ceu = lambda x, y, r: mix(mix('#f6dfae', '#e79a56', float(np.clip((.40 - y) / .2, 0, 1))), mix('#5fa9ac', '#22606f', float(np.clip((y - .66) / .24, 0, 1))),
            float(np.clip((y - .36 + .10 * (x - .4) + r.normal(0, .03)) / .34, 0, 1)))
    faixas(T, .14, .92, .036, ceu, (.12, .30), onda=lambda x, y: .012 * np.sin(x * 8 + y * 5), seed=4)
    for x, y, R, s in ((.655, .735, .030, 1), (.735, .690, .024, -1), (.060, .640, .026, 1), (.020, .560, .020, 1)):       # (small clouds, a potter's scroll each)
        P = np.vstack([ab([(x - s * R * 4.2, y - R * .95), (x - s * R * 1.6, y - R * 1.0), (x, y - R)], 8)[:-1], mo.espiral(x, y, R, R * .2, -pi / 2, 1.35 * s, 40)])
        T.peca(mo.fita(P, [R * .15, R * .6, R * .55, R * .3]), '#f6ead0', .003, 'concha', .0026, tomba=0)
    # the far sea, the ship on it
    for j, (y, c) in enumerate(((.245, '#4a9aa6'), (.205, '#2f7f9a'), (.165, '#23678f'))): onda_(T, -.05 + .05 * j, .86, y, .052 + .008 * j, 13 - 2 * j, mix('#f6ecd6', c, .10), c, .002 + .001 * j)
    N = T.em(.712, .188, .125, -.07); N.z0 = .008; N.f = .75; navio(N)
    # the cliff in cut layers
    ys = np.array([-.03, .030, .062, .104, .132, .172, .200, .228]); x1 = (.300, .345, .318, .372, .330, .352, .318)
    onda = lambda j, x: ys[j] + (.006 * np.sin(x * 26 + j * 2.3) + .004 * np.sin(x * 61 + j) if 0 < j < 7 else 0 * x)
    for j, c in enumerate(('#7d4329', '#a9643b', '#c98f58', '#8f5233', '#bd8049', '#d9a468', '#c58a55')):
        cortes = [-.03] + [(.11, .20)[k] + .03 * sin(j * 2.7 + k) for k in range(1 + j % 2)] + [x1[j]]
        for k, (a, b) in enumerate(zip(cortes[:-1], cortes[1:])):
            u = np.linspace(a, b, 12); q = np.vstack([np.stack([u, onda(j, u)], 1), np.stack([u[::-1] + .006 * (1 - k), onda(j + 1, u[::-1])], 1)])
            f = L.peca(q, mix(c, '#f0c890', .06 * k), .010 + .0016 * (j % 3), 'pedra', .0036, tomba=.03, red=.009, omb=.016)
            with L.dentro(f): [L.risca(np.stack([u, onda(j, u) + (ys[j + 1] - ys[j]) * v + .002 * np.sin(u * 50 + v * 9)], 1), .0016, mix(c, '#2a140a', .6), .6) for v in (.38, .70)]
    for x, h in ((.030, .045), (.052, .030), (.100, .038)): [L.peca(mo.fita(ab([(x, .226), (x + d * .3, .226 + h * .6), (x + d, .226 + h)], 6), [.007, .008, .002]), MALAQ, .014, 'pedra', .0018, tomba=0) for d in (-.016, .0, .015)]
    def pl(a, z, k=0., red=.010, omb=.026, **q): return L.peca(a, mix(bz, b2, k), z, 'bronze', .0040, tomba=.02, red=red, omb=omb, **q)
    def osso(A_, B_, wa, wb, z, k=0., lado=1, bojo=(.10, .05)): f = segmento(L, A_, B_, wa, wb, mix(bz, b2, k), z, 'bronze', bojo, .34, '#2f1a0c', lado, .012, .030, .0040); return f
    def junta(x, y, R, z): L.peca(bola(x, y, R), vd, z, 'pedra', .0034, tomba=0, red=.006, omb=R); L.peca(_anel(bola(x, y, R * 1.12), R * .36), mix(bz, '#ffffff', .15), z + .001, 'bronze', .0028, tomba=0, red=.005, omb=.006)
    reb = lambda P, z: [L.peca(bola(x, y, .0050, n=12), '#f2c892', z, 'bronze', .0014, tomba=0, red=.0038, omb=.005) for x, y in P]
    # the leg in the sea (forward), the leg on the cliff (behind, pushing)
    osso((.485, .385), (.578, .300), .056, .044, .016, .10, -1); osso((.575, .285), (.590, .110), .040, .030, .017, .14, 1); junta(.578, .292, .030, .022)
    osso((.372, .392), (.290, .318), .058, .044, .020, .0, 1); osso((.282, .305), (.226, .245), .040, .028, .021, .05, -1, (.14, .02)); junta(.284, .310, .029, .027)
    pl(cv([(.196, .262), (.222, .282), (.262, .262), (.288, .242), (.335, .234), (.340, .216), (.200, .216), (.186, .236)], 7), .026, .03)
    [L.risca([(.245 + .028 * i, .262 - .008 * i), (.250 + .028 * i, .218)], .0030, b2, .8) for i in range(3)]
    with T.dentro([(.372, .30), (.350, .19), (.300, .15), (.330, .10), (.290, .06), (.31, .02), (.27, -.05), (.9, -.05), (.9, .30)]):
        for j, (y, c) in enumerate(((.105, '#1f5a86'), (.055, '#1b4a78'), (.0, '#173b66'))): onda_(T, .20 - .05 * j, .88, y, .078, 5 + (j == 0), mix('#f6ecd6', c, .06 + .05 * j), c, .022 + j * .0016)
    espumas(T, .590, .172, .062, 5, z=.030); [T.peca(bola(x, y, R), '#f7efdc', .031, 'concha', .0020, tomba=0, red=.004, omb=R) for x, y, R in ((.650, .240, .006), (.522, .235, .007), (.668, .215, .004), (.545, .262, .004), (.628, .265, .005))]
    # the kilt of strips, swung by the turn of the hips
    for i in range(8):
        t = i / 7; a = np.array([.352 + .150 * t, .398 - .010 * sin(t * pi)]); b = np.array([.285 + .262 * t, .322 - .012 * sin(t * pi) + .016 * t])
        pl(mo.fita(ab([a, (a + b) / 2 + [-.004, 0], b], 7), [.024, .030, .036], (0, 0)), .028 + .0005 * (i % 2), .10 * (i % 2), .006, .012)
        reb([b * .86 + a * .14], .036)
    # the trunk, turned: chest one way, hips the other; three bands between
    for j in range(3):
        y = .400 + j * .030; xc = .425 - .004 * j; h = .070 + .003 * j; g = .012 - .010 * j
        pl(np.vstack([ab([(xc - h, y - g), (xc, y - .010), (xc + h, y + g)], 7), ab([(xc + h * 1.03, y + g + .033), (xc, y + .023), (xc - h * 1.03, y - g + .033)], 7)]), .029 + .001 * j, .05 * j, .006, .012)
    X = cv([(.345, .478), (.420, .462), (.500, .492), (.542, .540), (.578, .610), (.548, .645), (.480, .652), (.420, .664), (.345, .682), (.290, .655), (.300, .590), (.326, .530)], 9); pl(X, .031, 0, .014, .045)
    for a, h in ((bola(.375, .590, .060, .042, .15), .010), (bola(.495, .580, .050, .040, .20), .009)): L.incha(a, h, .018)
    with L.dentro(X): L.sombra(cv([(.40, .46), (.52, .50), (.60, .62), (.55, .52), (.48, .47)], 6), '#2a1508', .6, .018); L.sombra(mo.fita(ab([(.315, .545), (.380, .540), (.438, .560), (.490, .535), (.540, .545)], 8), .012), '#2a1508', .6, .008)
    L.risca(ab([(.452, .655), (.440, .570), (.420, .475)], 7), [.002, .0044, .002], b2); reb([(.318 + .010 * i, .640 - .040 * i) for i in range(4)] + [(.560 - .016 * i, .615 - .036 * i) for i in range(4)], .046)
    # the arm that aims at the ship, its open hand
    osso((.565, .612), (.655, .535), .044, .034, .030, .06, 1); osso((.658, .528), (.716, .452), .034, .023, .031, .03, 1); junta(.656, .531, .023, .036)
    pl(bola(.556, .618, .050, .044, .3), .036, .0, .013, .032); reb([(.556 + cos(a) * .036, .618 + sin(a) * .030) for a in np.arange(7) * 2 * pi / 7], .050)
    M_ = L.em(.722, .444, .078, -.98)
    for a, y, l in ((.42, .20, .52), (.16, .09, .62), (-.08, -.03, .62), (-.34, -.14, .50)):
        q = ab([(.34, y), (.34 + l * .5 * cos(a), y + l * .5 * sin(a)), (.34 + l * cos(a * .7), y + l * sin(a * .7) - .04)], 6); M_.peca(mo.fita(q, [.17, .165, .12]), bz, .034, 'bronze', .0028, tomba=0, red=.005, omb=.007)
    M_.peca(mo.fita(ab([(.08, .10), (.20, .40), (.42, .58)], 6), [.20, .19, .13]), bz, .036, 'bronze', .0028, tomba=0, red=.005, omb=.008)
    M_.peca(cv([(-.10, .17), (.20, .28), (.44, .24), (.46, -.18), (.20, -.26), (-.10, -.17)], 6), bz, .037, 'bronze', .0030, tomba=0, red=.007, omb=.014)
    M_.peca(caixa(-.24, -.24, -.06, .24), mix(bz, '#ffffff', .2), .038, 'bronze', .0028, tomba=0, red=.004, omb=.007)
    # the arm drawn back, and the rock whole against the sky
    pedregulho(L, .268, .800, .100, .020)
    osso((.306, .640), (.190, .588), .048, .036, .034, .0, -1); osso((.182, .592), (.212, .690), .036, .025, .035, .0, 1); junta(.184, .588, .025, .040); pl(bola(.312, .642, .054, .046, -.2), .040, .0, .013, .034)
    reb([(.312 + cos(a) * .038, .642 + sin(a) * .031) for a in np.arange(7) * 2 * pi / 7], .054); H_ = L.em(.216, .706, .082, 1.30)
    H_.peca(caixa(-.26, -.23, -.08, .23), mix(bz, '#ffffff', .2), .042, 'bronze', .0028, tomba=0, red=.004, omb=.007)
    for a, y, l in ((.30, .23, .60), (.10, .10, .72), (-.10, -.03, .72), (-.30, -.16, .60)):
        q = ab([(.30, y), (.30 + l * .5 * cos(a), y + l * .5 * sin(a)), (.30 + l * cos(a * .4), y + l * sin(a * .4))], 6); H_.peca(mo.fita(q, [.17, .165, .13]), bz, .040, 'bronze', .0028, tomba=0, red=.006, omb=.008)
    H_.peca(cv([(-.12, .17), (.18, .28), (.42, .28), (.44, -.22), (.18, -.26), (-.12, -.17)], 6), bz, .043, 'bronze', .0030, tomba=0, red=.007, omb=.014)
    H_.peca(mo.fita(ab([(.10, -.12), (.30, -.42), (.56, -.56)], 6), [.20, .19, .14]), bz, .044, 'bronze', .0028, tomba=0, red=.006, omb=.008)
    # the one vein, neck to heel, along the whole turn of him
    V = ab([(.468, .668), (.452, .610), (.418, .545), (.412, .470), (.398, .410), (.345, .360), (.286, .312), (.250, .276), (.214, .240)], 14)
    L.sombra(mo.fita(V, .044), '#ff7a1a', .60, .014); L.peca(mo.fita(V, [.012, .019, .017, .018, .012]), '#e8431a', .050, 'pedra', .0026, tomba=0, red=.005, omb=.009, tom=0); L.linha(V, .0068, '#ffe09a')
    L.ouro(bola(.208, .236, .0145), .052, .0026, tomba=0, red=.006, omb=.012)
    # the head: a closed helmet, a slit where the fire looks out, a crest of red
    pl(cv([(.425, .640), (.520, .628), (.520, .690), (.435, .700)], 5), .033, .25); H = L.em(.482, .748, .196, -.16); H.z0 = .020; H.f = .9
    for i in range(9):
        a = 1.05 + i * .235; o = np.array([.0, .08]) + np.array([cos(a), sin(a)]) * [.40, .46]; u = np.array([cos(a + .55), sin(a + .55)]); q = ab([o, o + u * .13, o + u * .25 + np.array([-.05, -.02 * i])], 6)
        H.peca(mo.fita(q, [.13, .14, .04]), (CORNAL, '#d8652e')[i % 2], .016 - .0003 * i, 'pedra', .0030, tomba=.03, red=.007, omb=.012)
    D_ = cv([(-.40, -.02), (-.43, .20), (-.34, .44), (-.10, .58), (.16, .54), (.33, .38), (.40, .16), (.38, .02), (.0, .02), (-.20, -.26), (-.34, -.24)], 9); H.peca(D_, bz, .022, 'bronze', .0044, tomba=0, red=.014, omb=.045)
    F_ = cv([(-.20, .12), (.08, .09), (.39, .12), (.405, -.10), (.36, -.32), (.24, -.50), (.12, -.56), (-.02, -.46), (-.16, -.28)], 7); H.peca(F_, mix(bz, '#ffffff', .06), .026, 'bronze', .0042, tomba=0, red=.012, omb=.035)
    H.forma(cv([(-.10, .01), (.06, -.035), (.13, -.03), (.10, -.10), (.02, -.115), (-.10, -.06)], 5), '#2a0c04', .0265, 0, .003)
    H.forma(cv([(.225, -.03), (.30, -.035), (.385, .015), (.375, -.055), (.31, -.105), (.24, -.10)], 5), '#2a0c04', .0265, 0, .003)
    for a, b in ((bola(.02, -.052, .075, .030, -.25), (.025, -.052)), (bola(.305, -.050, .055, .028, .2), (.300, -.050))): H.forma(a, ('#fffce0', '#ff8a1c', b, .07), .030, .003, .01); H.sombra(a, '#ff8a1c', .5, .035)
    H.incha(mo.fita([(.165, .10), (.20, -.20)], [.09, .10]), .011, .016); H.risca(ab([(.21, .02), (.245, -.17), (.20, -.21), (.14, -.20)], 6), [.006, .018, .016, .006], b2)
    H.risca(ab([(.03, -.335), (.17, -.315), (.32, -.330)], 6), [.010, .026, .010], '#2a0c04', 1.); H.incha(bola(.18, -.44, .09, .05), .006, .02)
    H.peca(np.vstack([ab([(-.27, .15), (-.02, .10), (.17, .045), (.28, .09), (.41, .13)], 7), ab([(.40, .22), (.20, .22), (-.04, .24), (-.29, .27)], 7)]), mix(bz, '#ffffff', .18), .031, 'bronze', .0032, tomba=0, red=.007, omb=.010)
    H.peca(mo.fita(ab([(-.40, -.02), (-.30, .20), (-.24, .28)], 6), .05), mix(bz, '#ffffff', .18), .030, 'bronze', .0026, tomba=0, red=.004, omb=.007)
    [H.peca(bola(*p, .026, n=12), '#f2c892', .038, 'bronze', .0014, tomba=0, red=.004, omb=.006) for p in ((-.18, .205), (.02, .165), (.30, .17), (-.10, -.20), (-.02, -.38))]
    return pronta(T)


def siduri():
    """The alewife at the end of the world, fifty and laughing: she leans over the great jar and turns one of the straws toward us, a full cup in the other hand."""
    T = Mesa(BETUME, 41); L = T.em(0, 0, 1); r = T.rng; c, s, sg = PELE['mel']; cab, luz = '#2a1712', '#71462c'; vi, vi2, vi3 = '#8c2342', '#3f0d1f', '#b84a5e'
    # outside: the last light, the low sun, a strip of the green sea
    faixas(T, .40, .92, .034, lambda x, y, r: mix('#f3b562', '#a8506a', float(np.clip((y - .50) / .34 + r.normal(0, .08), 0, 1))), (.07, .16), x0=.62, seed=3)
    for i in range(9): a = pi * (i + .5) / 9; L.peca(mo.poe([(.052, -.007), (.088 - .016 * (i % 2), 0), (.052, .007)], .745, .470, a), '#f6cf6a', .004, 'pedra', .0024, tomba=.04)
    L.ouro(bola(.745, .470, .046), .005, red=.006, omb=.02)
    faixas(T, -.02, .432, .021, lambda x, y, r: mix('#174a58', '#6cb6a2', float(np.clip(y / .42 + r.normal(0, .06), 0, 1))), (.05, .15), .004, x0=.62, onda=lambda x, y: .004 * np.sin(x * 55 + y * 40), seed=9)
    for i in range(9): L.peca(mo.poe(bola(0, 0, (.034, .020, .028, .014, .024, .012, .018, .010, .012)[i], .0034, n=14), .745 + .008 * (-1) ** i, .418 - .022 * i, 0), '#f6d27a', .006, 'pedra', .0016, tomba=0, red=.002, omb=.003)
    for j, (y, cr) in enumerate(((.150, '#2b7c80'), (.055, '#1d5c68'))): onda_(T, .60 + .02 * j, .88, y, .085, 3, mix('#f4ead2', cr, .1), cr, .008 + .0012 * j)
    # inside: the lamp's gold, ring on ring; the wall, the arch of the door
    Pm = np.vstack([[(.075, -.05)], [(.365 - cos(a) * .290, .560 + sin(a) * .225) for a in np.linspace(0, pi, 40)], [(.655, -.05)]]); T.forma(Pm, BETUME, .004, 0, .003); lx, ly = .150, .610
    with T.dentro(Pm):
        tesselas(T, .05, -.03, .68, .82, .030, '#e2963a', .0045, (lx, ly), mat='pedra', troca=lambda x, y: (mix('#ffd884', mix('#d9822e', '#6d2a1c', float(np.clip((hypot(x - lx, y - ly) - .30) / .36, 0, 1))),
                float(np.clip(hypot(x - lx, y - ly) / .30 + r.normal(0, .06), 0, 1))), 'pedra'))
    with T.dentro(skia.Op(mo.via(caixa(-.05, -.05, .688, .95), True), mo.via(Pm, True), skia.PathOp.kDifference_PathOp)):
        T.forma(caixa(-.05, -.05, .688, .95), BETUME, .005, 0, .003); tesselas(T, -.03, -.03, .70, .92, .034, '#a5563a', .0055, None, mat='pedra', troca=lambda x, y: (mix('#b5654a', '#8d4a48', float(np.clip(y + r.normal(0, .15), 0, 1))), 'pedra'))
    Q = desloca(np.vstack([[(.075, y) for y in np.linspace(-.03, .54, 12)], Pm[1:-1], [(.655, y) for y in np.linspace(.54, -.03, 12)]]), .017); L.peca(mo.fita(Q, .034, (0, 0)), LAPIS, .008, 'lapis', .0034, tomba=0, red=.003, omb=.008)
    losangos(T, Q, .030, .020, (CONCHA, CORNAL, FOLHA_OURO), .010, FOLHA_OURO)
    L.risca([(lx, .90), (lx, .655)], .0026, '#5a3a14', .3); lampada(L, lx, ly, .062)
    # the vine of jewels over the lintel
    G = ab([(-.02, .800), (.13, .838), (.30, .820), (.46, .846), (.62, .822), (.82, .848)], 12); L.ouro(mo.fita(G, [.011, .013, .010]), .014, red=.004, omb=.005)
    for x, y, k, g, cr in ((.265, .845, .085, .5, MALAQ), (.350, .860, .080, 2.4, '#2f6a86'), (.455, .868, .088, 1.2, MALAQ), (.570, .866, .080, 2.0, '#2f6a86'), (.640, .855, .075, .4, MALAQ), (.710, .800, .07, -1.0, '#2f6a86')):
        DA.folha_v(L.em(x, y, k, g), cr, .017)
    for x, y, k, cr in ((.225, .815, .115, (LAPIS, '#3f72bd')), (.600, .825, .125, (CORNAL, '#c24c28')), (.680, .820, .135, (LAPIS, '#3f72bd')), (.758, .825, .115, ('#2c8f9e', '#79c3c2'))): DA.uvas(L.em(x, y, k), cr, .020)
    # the short veil behind her, the braid
    tecido(L, cv([(.440, .765), (.335, .745), (.310, .640), (.330, .545), (.300, .485), (.470, .460), (.600, .470), (.575, .560), (.580, .660), (.545, .745)], 9), '#efe0c2', .010, (.44, .76),
            [(.32, .47), (.52, .45), (.555, .46), (.59, .47)], '#9b7a55', .014)
    # her neck, the robe that is wide as a house; the shawl crossed over it
    H = busto(L, .440, .632, .238, 'mel', -.10, True, .018); L.peca(cv([(.385, .590), (.375, .515), (.340, .488), (.44, .44), (.545, .488), (.510, .515), (.505, .590)], 7), c, .012, 'concha', .0034, tomba=0, red=.007, omb=.03)
    L.sombra(cv([(.38, .54), (.45, .50), (.51, .55), (.50, .60), (.39, .60)], 6), s, .85, .014)
    R_ = cv([(.352, .505), (.262, .478), (.215, .420), (.228, .300), (.205, .160), (.190, -.05), (.665, -.05), (.660, .140), (.638, .280), (.668, .400), (.622, .472), (.532, .505), (.470, .455), (.440, .440), (.405, .455)], 9)
    tecido(L, R_, vi, .014, [(.33, .47), (.57, .47)], [(.225, .0), (.33, .0), (.42, .0), (.50, .0), (.58, .0), (.645, .0)], vi2, .016, .005, .012, .04)
    with L.dentro(R_): [T.mancha(mo.poe([(-.006, 0), (0, .006), (.006, 0), (0, -.006)], .215 + .040 * i + .02 * (j % 2), .02 + .040 * j), '#d9a648') for i in range(12) for j in range(11)]
    X = cv([(.348, .508), (.250, .470), (.222, .420), (.330, .385), (.470, .300), (.640, .190), (.655, .240), (.640, .300), (.540, .380), (.455, .440), (.400, .468)], 8)
    tecido(L, X, '#d9782e', .019, [(.29, .47), (.33, .49)], [(.62, .205), (.63, .235), (.62, .27)], '#6b2410', .010, .004, .009, .025)
    bainha(L, [(.246, .400), (.345, .366), (.475, .288), (.640, .184)], .024, LAPIS2, (FOLHA_OURO, CONCHA, CORNAL), .024)
    contas_(L, [(.372, .500), (.405, .466), (.445, .452), (.490, .466), (.522, .500)], .0098, (FOLHA_OURO, TURQUESA, CORNAL), .026); contas_(L, [(.358, .492), (.398, .447), (.447, .430), (.500, .447), (.536, .492)], .0078, (LAPIS, CONCHA), .026)
    # the head: cheeks, wrinkles of laughing, the veil's front and the band of coins
    H.peca(cv([(-.10, .56), (-.42, .42), (-.46, .05), (-.36, -.26), (-.2, -.1), (.36, .2), (.30, .5)], 7), cab, .000, 'pedra', .0036, tomba=0, red=.006, omb=.02)
    rosto(H, 'mel', 1.10, (.35, -.05), .50, .50, (.030, .040, .040, .028), 'ri', .50, 1.05, 1.7, '#5a3216', 1.12, cab, '#b04630', .030); orelha(H, -.365, -.05, .20, 'mel')
    H.peca(np.vstack([ab([(.375, .14), (.31, .285), (.12, .355), (-.10, .32), (-.27, .19), (-.335, .03)], 8), ab([(-.44, .02), (-.42, .30), (-.20, .50), (.12, .53), (.33, .42), (.40, .24)], 8)]), cab, .018, 'pedra', .0034, tomba=0, red=.007, omb=.02)
    for i in range(5): k = i / 4; H.risca(ab([(.13 - .02 * k, .37 + .13 * k), (-.10 - .05 * k, .335 + .13 * k), (-.29 - .07 * k, .19 + .14 * k), (-.36 - .06 * k, .04 + .05 * k)], 8), [.003, .013, .004], luz, .8)
    E = cv([(.385, .33), (.22, .44), (-.02, .44), (-.26, .34), (-.42, .12), (-.52, .00), (-.56, .22), (-.44, .50), (-.14, .67), (.16, .65), (.36, .50)], 8)
    tecido(H, E, '#f1e4c8', .023, (.05, .66), [(.36, .36), (.18, .44), (-.04, .44), (-.26, .34), (-.42, .14), (-.52, .06)], '#9b7a55', .035, .003, .010, .03)
    b = ab([(.392, .305), (.22, .415), (-.02, .415), (-.27, .31), (-.43, .10)], 9); H.peca(mo.fita(b, .070), CORNAL, .031, 'pedra', .0030, tomba=0, red=.003, omb=.008)
    for i in range(9): q = b[int((i + .5) / 9 * len(b))]; H.ouro(bola(q[0], q[1] - .045, .036, .042, n=20), .035, .0022, tomba=.05, red=.004, omb=.008)
    e_ = H.p([(-.40, -.20)])[0]; [L.ouro(_anel(bola(e_[0], e_[1] - .012 - .001 * i, .016 - .006 * i, n=30), .005), .040, .0020, tomba=0, red=.004, omb=.004) for i in (0, 1)]
    trama(L, [(.548, .600), (.566, .540), (.560, .470), (.532, .410), (.515, .345)], [.044, .046, .042, .030], cab, luz, .029); L.peca(mo.fita([(.516, .350), (.512, .326)], .034), CORNAL, .034, 'pedra', .0026, tomba=0, red=.004, omb=.007)
    L.peca(mo.fita(ab([(.512, .330), (.502, .300), (.508, .272)], 6), [.026, .030, .006]), cab, .031, 'pedra', .0026, tomba=0, red=.005, omb=.008)
    # the jar of beer, big as a child; the straws
    J = [(-.40, .96), (-.44, .88), (-.60, .74), (-.92, .44), (-1.0, .02), (-.86, -.42), (-.54, -.78), (-.2, -.92), (.2, -.92), (.54, -.78), (.86, -.42), (1.0, .02), (.92, .44), (.60, .74), (.44, .88), (.40, .96)]
    V = L.em(.262, .128, .172); V.f = 1.; Jc = cv(J, 6); V.peca(Jc, '#c78a50', .030, 'barro', .0044, tomba=0, red=.016, omb=.06)
    with V.dentro(Jc):
        V.sombra(cv([(.3, 1), (1.1, .5), (1.1, -.6), (.3, -1.), (.75, -.1)], 6), '#5a2a10', .6, .12); arcoj = lambda y, k=1: ab([(-1.02, y + .16), (-.5, y + .02), (0, y - .02), (.5, y + .02), (1.02, y + .16)], 8)
        for y, w, cr in ((.34, .05, '#5a2412'), (.26, .035, LAPIS), (-.28, .035, LAPIS), (-.36, .05, '#5a2412')): V.linha(arcoj(y), w, cr, .3)
        q = arcoj(-.01); n = len(q)
        for i in range(9):
            p = q[int((i + .5) / 9 * n)]; w = .115 * (1 - .35 * abs(p[0]))
            V.peca([(p[0] - w, p[1] - .19), (p[0], p[1] + .19), (p[0] + w, p[1] - .19)], vi if i % 2 else LAPIS, .0325, 'lapis' if i % 2 == 0 else 'pedra', .0026, tomba=.04, red=.003, omb=.006)
            V.peca(bola(p[0], p[1] - .09, .042, n=14), FOLHA_OURO, .035, 'ouro', .0016, tomba=0, red=.003, omb=.005)
    V.peca(bola(0, .95, .46, .125, n=44), '#d79a5e', .036, 'barro', .0038, tomba=0, red=.006, omb=.012); V.forma(bola(0, .955, .375, .085, n=40), ('#f0b850', '#8a4a14', (-.08, .98), .4), .034, .001, .01)
    for x, y, q in ((-.24, .97, .05), (-.13, .93, .04), (-.02, .985, .055), (.12, .94, .045), (.24, .97, .05), (.05, .915, .03), (-.17, 1.0, .03)): V.peca(bola(x, y, q, q * .62, n=16), '#fff3d6', .036, 'concha', .0014, tomba=0, red=.003, omb=.005)
    for P in ([(.285, .292), (.318, .385), (.360, .470)], [(.305, .290), (.385, .360), (.452, .392)]):
        q = ab(P, 8); L.peca(mo.fita(q, .0125), '#d9b458', .039, 'pedra', .0028, tomba=0, red=.005, omb=.006); [L.peca(mo.fita(q[k:k + 2], .0165), '#f3dc92', .041, 'pedra', .0018, tomba=0, red=.003, omb=.004) for k in (5, 11)]
    # the straw she turns to us, near and round at its mouth; the arm, the hand closed on it
    q = ab([(.240, .292), (.216, .370), (.182, .455), (.142, .512)], 10); L.peca(mo.fita(q, [.013, .015, .019, .027], (0, 0)), '#e6c268', .040, 'pedra', .0032, tomba=0, red=.007, omb=.010)
    [L.peca(mo.fita(q[k:k + 3], [.019 + .0004 * k] * 2, (0, 0)), '#f6e2a0', .043, 'pedra', .0020, tomba=0, red=.003, omb=.005) for k in (6, 24)]
    L.peca(bola(.139, .517, .0190, .0165, .5), '#f6e2a0', .046, 'pedra', .0028, tomba=0, red=.003, omb=.004); L.forma(bola(.139, .517, .0118, .0100, .5), '#3a1c0a', .040, 0, .003)
    braco_nu(L, (.262, .432), (.118, .322), (.182, .402), (.052, .040, .025), 'mel', .036, 1); manga(L, (.272, .448), (.172, .362), .054, vi, .040, 3, vi2, vi3, 1.08); punho_(L, .197, .421, .066, 'mel', .42, z=.046)
    a = rumo((.118, .322), (.182, .402)); [L.ouro(mo.poe([(-.005, -.028), (.005, -.028), (.005, .028), (-.005, .028)], .168 - .009 * i, .384 - .011 * i, a), .044, .0024, tomba=0, red=.004, omb=.005) for i in (0, 1)]
    # the cup in the other hand, the foam running over
    braco_nu(L, (.622, .420), (.700, .268), (.592, .226), (.052, .042, .026), 'mel', .036, 1); manga(L, (.616, .440), (.676, .330), .056, vi, .040, 3, vi2, vi3, 1.08); costa_mao(L, (.596, .228), (.562, .236), .066, 'mel', .036)
    C = L.em(.522, .238, .086, .06); C.ouro(np.vstack([ab([(-.62, .62), (-.54, .05), (-.34, -.42), (-.22, -.60)], 8), ab([(.22, -.60), (.34, -.42), (.54, .05), (.62, .62)], 8)]), .040, .0036, tomba=0, red=.010, omb=.030)
    C.peca(bola(0, .62, .62, .17, n=40), FOLHA_OURO, .044, 'ouro', .0030, tomba=0, red=.003, omb=.006)
    for x, y, q in ((-.40, .66, .15), (-.18, .74, .19), (.08, .76, .20), (.32, .70, .17), (.0, .60, .17), (-.28, .56, .12), (.24, .56, .13), (-.52, .48, .10), (-.55, .30, .075)):
        C.peca(bola(x, y, q, q * .85, n=20), '#fff3d9', .046, 'concha', .0020, tomba=0, red=.005, omb=.010)
    dedos_em(L, .540, .222, .072, .08, 'mel', z=.048, abraco=.66); a = rumo((.700, .268), (.592, .226)); L.ouro(mo.poe([(-.006, -.029), (.006, -.029), (.006, .029), (-.006, .029)], .613, .234, a), .044, .0024, tomba=0, red=.004, omb=.005)
    return pronta(T)


def inanna():
    """She strides on the back of her lion, chin up and half a smile: the star of eight points in one hand, in the other the cord of the seven jewels she will leave at seven gates."""
    T = Mesa(BETUME, 23); L = T.em(0, 0, 1); c, s, sg = PELE['mel']; cab, luz = '#1d1310', '#5a3a24'; sx, sy = .652, .752
    def ceu(x, y, r=T.rng):
        d = hypot(x - sx, y - sy); return mix(mix('#f2a03c', '#c8432a', float(np.clip((d - .10) / .16 + r.normal(0, .07), 0, 1))), '#6d1a1c', float(np.clip((d - .24) / .42 + r.normal(0, .06), 0, 1))), 'pedra'
    tesselas(T, 0, 0, .8, .9, .032, '#a8321d', 0, (sx, sy), mat='pedra', troca=ceu)
    # the two wings, one cut by the edge
    asa_(L, (.345, .620), (.210, .745), (.020, .790), -1.75, -3.25, (.20, .34, .38), (LAPIS, '#24509e', LAPIS), 11, .042, .006, '#e9c26a', (TURQUESA, CONCHA))
    asa_(L, (.465, .615), (.610, .610), (.790, .500), -1.55, -.95, (.20, .30, .30), (LAPIS, '#24509e', LAPIS), 9, .042, .006, '#e9c26a', (TURQUESA, CONCHA))
    # the lion, turning its head up to her
    G = T.em(-.020, .012, 1.); leao_anda(G, 'leao', .012, cabeca=(.640, .225, .200, .50))
    # the leg that bears her, the leg that steps on the lion's neck
    segmento(L, (.330, .420), (.325, .290), .046, .026, c, .030, sombra=s); pe_sandalia(L, .312, .248, .100, .02, 'mel', .032)
    segmento(L, (.535, .448), (.500, .325), .044, .026, c, .038, sombra=s, lado=1); L.incha(bola(.532, .432, .024, .026), .005, .012); pe_sandalia(L, .492, .285, .095, .14, 'mel', .041)
    # the robe of flounces, open over the shin
    folhos(L, [(.340, .505), (.292, .450), (.262, .380), (.238, .300)], [(.420, .492), (.430, .420), (.440, .360), (.446, .300)], 7, 5, (CONCHA, LAPIS, CONCHA, TURQUESA), .034, .05)
    folhos(L, [(.372, .500), (.395, .440), (.440, .390), (.452, .310)], [(.442, .508), (.535, .490), (.574, .440), (.535, .385)], 6, 4, (LAPIS, CONCHA, TURQUESA, CONCHA), .050, .02)
    # trunk: the hip one way, the chest the other
    B = cv([(.322, .665), (.300, .630), (.318, .585), (.335, .545), (.332, .500), (.385, .482), (.446, .498), (.452, .545), (.482, .590), (.488, .632), (.458, .658), (.395, .640)], 9)
    tecido(L, B, LAPIS, .064, [(.35, .66), (.44, .655)], [(.345, .50), (.375, .49), (.41, .49), (.435, .50)], '#0c1c4c', .010, .004, .010, .03, 'lapis')
    L.incha(bola(.360, .588, .036, .034), .008, .016); L.incha(bola(.440, .585, .034, .034), .008, .016)
    with L.dentro(B): [T.mancha(mo.poe([(-.005, 0), (0, .005), (.005, 0), (0, -.005)], .30 + .024 * i + .012 * (j % 2), .49 + .022 * j), '#e9c26a') for i in range(9) for j in range(7)]
    bainha(L, [(.326, .512), (.386, .492), (.450, .510)], .030, CORNAL, (FOLHA_OURO, CONCHA), .072)
    for i, (d, r_, cs) in enumerate(((.0, .0085, (LAPIS, FOLHA_OURO, CORNAL)), (.017, .0080, (FOLHA_OURO, TURQUESA)), (.034, .0085, (CORNAL, CONCHA, FOLHA_OURO)))):
        contas_(L, [(.340 - d * .7, .662 - d * .3), (.372 - d * .2, .640 - d), (.408, .634 - d * 1.1), (.446 + d * .3, .645 - d), (.462 + d * .6, .658 - d * .3)], r_, cs, .076)
    # neck and head
    L.peca(cv([(.365, .700), (.362, .668), (.335, .655), (.40, .628), (.462, .652), (.438, .668), (.435, .700)], 7), c, .070, 'concha', .0032, tomba=0, red=.007, omb=.03)
    L.sombra(cv([(.36, .69), (.40, .665), (.44, .69), (.42, .71)], 5), s, .8, .010)
    H = busto(L, .405, .748, .154, 'mel', .10, False, .072); H.f = .7
    H.peca(cv([(-.05, .56), (-.40, .46), (-.52, .10), (-.50, -.28), (-.62, -.62), (-.45, -.80), (-.26, -.62), (-.24, -.20), (.30, .0), (.38, .36)], 8), cab, -.004, 'pedra', .004, tomba=0, red=.008, omb=.03)
    for i in range(5): H.risca(ab([(-.36 + .02 * i, .30), (-.46 + .035 * i, -.05), (-.44 + .04 * i, -.35), (-.56 + .055 * i, -.70)], 8), [.004, .016, .004], luz, .8)
    rosto(H, 'mel', .96, (.30, .25), .84, .84, (.020, .020, .014, .010), 'sorri', .0, .92, 1.05, '#7a4a1c', .94, cab, '#b03a2a', .036); orelha(H, -.350, -.03, .20, 'mel')
    H.peca(np.vstack([ab([(.345, .15), (.27, .30), (.10, .36), (-.10, .32), (-.26, .18), (-.32, .02)], 8), ab([(-.44, .05), (-.42, .32), (-.20, .52), (.12, .55), (.33, .42), (.38, .24)], 8)]), cab, .018, 'pedra', .004, tomba=0, red=.007, omb=.02)
    e_ = H.p([(-.40, -.20)])[0]; L.ouro(mo.poe(cv([(-.012, 0), (0, .010), (.012, 0), (.008, -.022), (-.008, -.022)], 5), e_[0], e_[1]), .094, .0020, tomba=0, red=.004, omb=.005)
    # crown of horns, the star of its top
    coroa(H, LAPIS)
    # the arm of the star, the star
    p = np.array([sx, sy]); g = 1.12; L.ouro(mo.fita([p - np.array([cos(g), sin(g)]) * .165, p], [.0135, .0135], (0, 0)), .076, .0028, tomba=0, red=.005, omb=.006)
    braco_nu(L, (.472, .625), (.578, .558), (.602, .620), (.036, .029, .019), 'mel', .070, 1); manga(L, (.462, .638), (.528, .592), .040, LAPIS, .074, 3, '#0c1c4c', FOLHA_OURO, 1.1, 'lapis')
    punho_(L, .611, .651, .050, 'mel', g - pi / 2, z=.082); L.ouro(mo.poe([(-.006, -.022), (.006, -.022), (.006, .022), (-.006, .022)], .600, .612, 1.2), .080, .0022, tomba=0)
    for i in range(16):
        a = g + pi / 8 * i + pi / 16; L.peca([(sx + cos(a + u) * q, sy + sin(a + u) * q) for u, q in ((-.06, .05), (0, .118), (.06, .05))], '#f6d27a', .078, 'pedra', .0018, tomba=0, red=.003, omb=.005)
    for i in range(8):
        a = g + pi / 4 * i; R = .112; P = lambda t, q: (sx + cos(t) * q, sy + sin(t) * q)
        for u in (-1, 1): L.ouro([(sx, sy), P(a, R), P(a + u * pi / 8, R * .42)], .082, .0024, tom=.18 * u, tomba=.10, red=.004, omb=.02)
    L.peca(bola(sx, sy, .026), LAPIS, .090, 'lapis', .0028, tomba=0, red=.006, omb=.014); L.ouro(bola(sx, sy, .011), .098, .0020, tomba=0, red=.005, omb=.010)
    # the cord and its seven jewels: a crown, two earrings, beads, a brooch, a girdle, a bracelet, a robe's pin
    C_ = ab([(.150, .478), (.118, .400), (.110, .310), (.160, .225), (.270, .168), (.390, .152), (.500, .160)], 14); L.peca(mo.fita(C_, .0085), FOLHA_OURO, .046, 'ouro', .0024, tomba=0, red=.004, omb=.004)
    sC = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(C_, axis=0).T))]) / 1.
    for i in range(7):
        u = sC[-1] * (.13 + .145 * i); x, y = np.interp(u, sC, C_[:, 0]), np.interp(u, sC, C_[:, 1]); joia(L.em(x, y - .004, .034), i, .050)
    braco_nu(L, (.330, .628), (.222, .572), (.166, .498), (.036, .029, .019), 'mel', .070, 1); manga(L, (.340, .642), (.268, .598), .040, LAPIS, .074, 3, '#0c1c4c', FOLHA_OURO, 1.1, 'lapis')
    a = rumo((.222, .572), (.166, .498)); L.ouro(mo.poe([(-.006, -.022), (.006, -.022), (.006, .022), (-.006, .022)], .172, .507, a), .080, .0022, tomba=0); punho_(L, .149, .474, .050, 'mel', -.35, True, z=.082)
    return pronta(T)


def enki():
    """The old god of sweet water sits on his throne of the deep: two rivers full of fish leave his shoulders, and the goat-fish climbs to his knee to be scratched."""
    T = Mesa(BETUME, 57); L = T.em(0, 0, 1); c, s, sg = PELE['mel']; lp2 = '#0b1a48'
    faixas(T, -.02, .92, .040, lambda x, y, r: mix(mix('#0f4a5c', '#2f9a94', float(np.clip(y / .5 + r.normal(0, .06), 0, 1))), '#f0cf86', float(np.clip((y - .50) / .42 - abs(x - .40) * .9 + r.normal(0, .06), 0, 1))), (.09, .22),
           onda=lambda x, y: .013 * np.sin(x * 26 + y * 14), seed=6)
    # the throne: a house of the deep, its gate-posts and its water
    L.peca([(.085, .02), (.420, .02), (.420, .345), (.085, .345)], CORN2_, .008, 'pedra', .0040, tomba=0, red=.006, omb=.02)
    for i in range(4): x = .108 + .076 * i; L.peca(caixa(x, .045, x + .050, .285), LAPIS2, .012, 'lapis', .0028, tomba=.02, red=.004, omb=.008); L.ouro(caixa(x + .012, .060, x + .038, .272), .014, .0020, tomba=.02, red=.003, omb=.006)
    losangos(T, [(.090, .312), (.415, .312)], .030, .026, (CONCHA, LAPIS, FOLHA_OURO), .013, FOLHA_OURO); L.ouro(mo.fita([(.070, .345), (.430, .345)], .022, (0, 0)), .016, tomba=0, red=.005, omb=.008)
    # the two rivers
    rio(L, [(.300, .610), (.225, .680), (.140, .700), (.075, .620), (.060, .480), (.045, .300), (.050, .120), (.040, -.04)], [.030, .060, .080, .092, .096, .100, .110, .12], .018, -1)
    rio(L, [(.450, .605), (.520, .690), (.610, .715), (.690, .645), (.725, .510), (.735, .380), (.755, .220), (.760, .05)], [.030, .058, .078, .090, .092, .094, .10, .11], .018, 1)
    for x, y, k, g, cr, v in ((.090, .735, .115, 2.5, (FOLHA_OURO, CORNAL), 0), (.050, .390, .100, -1.4, (CORNAL, FOLHA_OURO), 0), (.075, .215, .095, -1.8, (CONCHA, CORNAL), 0), (.665, .700, .110, -.75, (CORNAL, FOLHA_OURO), 0),
            (.740, .420, .100, -1.75, (FOLHA_OURO, CORNAL), 0)): peixinho(L.em(x, y, k, g, bool(v)), cr[0], cr[1], .034)
    # the robe: the trunk, the far knee, the near knee, the hems, his feet
    B = cv([(.245, .630), (.215, .560), (.225, .460), (.235, .330), (.450, .330), (.490, .450), (.515, .560), (.495, .625), (.375, .640)], 8)
    tecido(L, B, LAPIS, .026, [(.30, .62), (.44, .62)], [(.25, .34), (.30, .34), (.36, .34), (.42, .34), (.46, .36)], lp2, .014, .005, .014, .05, 'lapis')
    far = cv([(.400, .420), (.520, .435), (.585, .410), (.590, .330), (.580, .200), (.590, .085), (.480, .085), (.470, .250), (.400, .320)], 8)
    tecido(L, far, mix(LAPIS, '#0b1a48', .25), .024, (.560, .400), [(.49, .09), (.515, .09), (.54, .09), (.565, .09)], lp2, .010, .004, .012, .04, 'lapis')
    pe_sandalia(L, .345, .052, .110, 0, 'mel', .026); pe_sandalia(L, .505, .060, .100, 0, 'mel', .025)
    per = cv([(.220, .400), (.320, .430), (.440, .415), (.500, .385), (.508, .320), (.480, .200), (.480, .070), (.310, .070), (.330, .200), (.320, .265), (.225, .285), (.200, .340)], 8)
    tecido(L, per, LAPIS, .034, (.470, .375), [(.325, .08), (.355, .08), (.385, .08), (.415, .08), (.445, .08)], lp2, .013, .005, .014, .05, 'lapis')
    with L.dentro(per):
        [(L.linha(ab([(.215, .300 + .03 * i), (.32, .330 + .02 * i), (.460, .372 + .008 * i)], 7), [.002, .005, .002], lp2, .6), L.incha(mo.fita(ab([(.215, .312 + .03 * i), (.32, .342 + .02 * i), (.45, .378 + .008 * i)], 7), .016),
                .004, .008)) for i in range(3)]
    bainha(L, [(.306, .082), (.395, .072), (.484, .082)], .030, FOLHA_OURO, (CORNAL, LAPIS), .044); bainha(L, [(.486, .096), (.545, .090), (.592, .098)], .024, FOLHA_OURO, (CORNAL, LAPIS), .032)
    # the red sash, from the shoulder round to the lap, its fringe
    F_ = cv([(.440, .635), (.505, .600), (.440, .500), (.330, .405), (.225, .350), (.215, .400), (.310, .470), (.400, .560)], 8)
    tecido(L, F_, '#b5321f', .040, [(.45, .62), (.49, .60)], [(.22, .365), (.22, .38), (.225, .395)], '#4d100c', .009, .004, .008, .02)
    for i in range(7): x = .214 + .014 * i; L.peca(mo.fita(ab([(x, .352 + .009 * i), (x + .002, .318 + .009 * i), (x - .002, .292 + .009 * i)], 5), [.011, .013, .010]), '#e9c26a', .039, 'pedra', .0018, tomba=0, red=.004, omb=.006)
    # head: the old man, his beard the colour of water in shell
    H = busto(L, .372, .722, .200, 'mel', -.10, True, .040); H.f = .7
    H.peca(cv([(-.05, .5), (-.42, .40), (-.52, .05), (-.50, -.35), (-.38, -.60), (-.20, -.3), (.3, .0), (.36, .3)], 8), '#8fb9b4', -.002, 'pedra', .0036, tomba=0, red=.007, omb=.02)
    for i in range(6): y = .10 - .115 * i; cacho(H, -.43 + .02 * (i % 2), y, .066, '#a9d0c8', 1, .006, i); cacho(H, -.33 + .02 * (i % 2), y - .05, .060, '#a9d0c8', -1, .008, i)
    rosto(H, 'mel', 1.02, (.10, -.35), .66, .66, (.010, .022, .022, .004), 'sorri', .70, 1.10, 1.1, '#2b5a72', 1., '#7ea39d', None, .044); barba_(H, '#b9dcd3', -1.12, 5, .058, .020, 1.05)
    H.peca(np.vstack([ab([(.36, .20), (.27, .31), (.10, .36), (-.10, .33), (-.28, .22), (-.35, .06)], 8), ab([(-.46, .06), (-.42, .32), (-.20, .52), (.12, .55), (.33, .42), (.39, .26)], 8)]), '#8fb9b4', .018, 'pedra', .0034, tomba=0,
            red=.007, omb=.02)
    coroa(H, '#b5321f', 3, .120)
    # the raised hand, a small fish leaping over its palm
    braco_nu(L, (.260, .585), (.165, .500), (.205, .590), (.040, .034, .022), 'mel', .048, 1); manga(L, (.268, .600), (.186, .515), .048, LAPIS, .052, 3, lp2, FOLHA_OURO, 1.1, 'lapis')
    mao_(L, .206, .598, 1.40, .108, 'aberta', 'mel', .056); peixinho(L.em(.235, .770, .070, .9), FOLHA_OURO, CORNAL, .040)
    [L.peca(bola(x, y, r_), '#dff0e6', .040, 'concha', .0018, tomba=0, red=.004, omb=r_) for x, y, r_ in ((.205, .745, .007), (.190, .722, .005), (.215, .722, .004))]
    # the goat-fish, its hoof on his knee, his other hand between its horns
    peixe_cabra(L.em(.640, .060, .370, 0, True), .044)
    braco_nu(L, (.485, .580), (.580, .478), (.522, .398), (.040, .034, .022), 'mel', .058, -1); manga(L, (.478, .596), (.562, .498), .048, LAPIS, .062, 3, lp2, FOLHA_OURO, 1.1, 'lapis'); mao_(L, .526, .402, -2.30, .098, 'solta', 'mel', .072)
    return pronta(T)


def joia(J, i, z):
    """One of the seven jewels, two units broad: each its own thing."""
    o = lambda P, d=0., **k: J.ouro(P, z + d, .0022, tomba=0, red=.004, omb=.006, **k); g = lambda P, cr, d=.003: J.peca(P, cr, z + d, 'lapis' if cr == LAPIS else 'concha' if cr == CONCHA else 'pedra', .0020, tomba=0, red=.005, omb=.008)
    if i == 0: o([(-.9, -.5), (.9, -.5), (1., .5), (.5, .1), (.0, .8), (-.5, .1), (-1., .5)]); [g(bola(x, -.18, .20), cr) for x, cr in ((-.5, CORNAL), (0, LAPIS), (.5, CORNAL))]
    elif i == 1: [(o(_anel(bola(x, .1, .42), .20)), g(cv([(x, -.35), (x + .2, -.75), (x, -1.), (x - .2, -.75)], 5), TURQUESA)) for x in (-.5, .5)]
    elif i == 2: contas_(J, [(-.9, .4), (-.6, -.3), (0, -.6), (.6, -.3), (.9, .4)], .20, (LAPIS, FOLHA_OURO, CONCHA), z)
    elif i == 3: roseta_(J.T, *J.p([(0, 0)])[0], .95 * J.k, 8, z=z, miolo=LAPIS)
    elif i == 4: [o(_canto(-.95 + .64 * k, -.42, -.35 + .64 * k, .42, .06)) for k in range(3)]; [g(caixa(-.80 + .64 * k, -.22, -.50 + .64 * k, .22), cr) for k, cr in enumerate((CORNAL, CONCHA, CORNAL))]
    elif i == 5: o(_anel(bola(0, 0, .70), .30)); [g(bola(.70 * cos(a), .70 * sin(a), .17), cr) for a, cr in ((.4, CORNAL), (2.5, LAPIS), (4.6, TURQUESA))]
    else: o(mo.fita([(-.9, -.8), (.5, .5)], [.12, .24])); g(bola(.55, .55, .46), LAPIS); o(bola(.55, .55, .18), .006)


FAZ = dict(talo=talo, siduri=siduri, inanna=inanna, enki=enki)
if __name__ == '__main__': banca('classico', FAZ)
