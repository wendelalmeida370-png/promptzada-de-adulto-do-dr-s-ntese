# classico_fim: the tablets of the First Cities thought anew by the finisher — Talos, Siduri, Inanna, Enki, the Lady of the serpents, the spearmen,
# Dumuzi —, on the bench of classico_fim_corpo.
#   bash …/tab/py.sh oficina/povos/classico_fim.py talo [--meio]
from classico_fim_corpo import *
from classico_moldura import _anel, _canto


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
        P = np.vstack([ab([(x - s * R * 4.2, y - R * .95), (x - s * R * 1.6, y - R * 1.0), (x, y - R)], 8)[:-1], mo.espiral(x, y, R, R * .2, -pi / 2, 1.35 * s, 40)]); T.peca(mo.fita(P, [R * .15, R * .6, R * .55, R * .3]), '#f6ead0', .003, 'concha', .0026, tomba=0)
    # the far sea, the ship on it
    for j, (y, c) in enumerate(((.245, '#4a9aa6'), (.205, '#2f7f9a'), (.165, '#23678f'))): onda_(T, -.05 + .05 * j, .86, y, .052 + .008 * j, 13 - 2 * j, mix('#f6ecd6', c, .10), c, .002 + .001 * j)
    N = T.em(.712, .188, .125, -.07); N.z0 = .008; N.f = .75; navio(N)
    # the cliff in cut layers
    ys = np.array([-.03, .030, .062, .104, .132, .172, .200, .228]); x1 = (.300, .345, .318, .372, .330, .352, .318)
    onda = lambda j, x: ys[j] + (.006 * np.sin(x * 26 + j * 2.3) + .004 * np.sin(x * 61 + j) if 0 < j < 7 else 0 * x)
    for j, c in enumerate(('#7d4329', '#a9643b', '#c98f58', '#8f5233', '#bd8049', '#d9a468', '#c58a55')):
        cortes = [-.03] + [(.11, .20)[k] + .03 * sin(j * 2.7 + k) for k in range(1 + j % 2)] + [x1[j]]
        for k, (a, b) in enumerate(zip(cortes[:-1], cortes[1:])):
            u = np.linspace(a, b, 12); q = np.vstack([np.stack([u, onda(j, u)], 1), np.stack([u[::-1] + .006 * (1 - k), onda(j + 1, u[::-1])], 1)]); f = L.peca(q, mix(c, '#f0c890', .06 * k), .010 + .0016 * (j % 3), 'pedra', .0036, tomba=.03, red=.009, omb=.016)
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
        t = i / 7; a = np.array([.352 + .150 * t, .398 - .010 * sin(t * pi)]); b = np.array([.285 + .262 * t, .322 - .012 * sin(t * pi) + .016 * t]); pl(mo.fita(ab([a, (a + b) / 2 + [-.004, 0], b], 7), [.024, .030, .036], (0, 0)), .028 + .0005 * (i % 2), .10 * (i % 2), .006, .012)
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
    for a, y, l in ((.42, .20, .52), (.16, .09, .62), (-.08, -.03, .62), (-.34, -.14, .50)): q = ab([(.34, y), (.34 + l * .5 * cos(a), y + l * .5 * sin(a)), (.34 + l * cos(a * .7), y + l * sin(a * .7) - .04)], 6); M_.peca(mo.fita(q, [.17, .165, .12]), bz, .034, 'bronze', .0028, tomba=0, red=.005, omb=.007)
    M_.peca(mo.fita(ab([(.08, .10), (.20, .40), (.42, .58)], 6), [.20, .19, .13]), bz, .036, 'bronze', .0028, tomba=0, red=.005, omb=.008); M_.peca(cv([(-.10, .17), (.20, .28), (.44, .24), (.46, -.18), (.20, -.26), (-.10, -.17)], 6), bz, .037, 'bronze', .0030, tomba=0, red=.007, omb=.014)
    M_.peca(caixa(-.24, -.24, -.06, .24), mix(bz, '#ffffff', .2), .038, 'bronze', .0028, tomba=0, red=.004, omb=.007)
    # the arm drawn back, and the rock whole against the sky
    pedregulho(L, .268, .800, .100, .020)
    osso((.306, .640), (.190, .588), .048, .036, .034, .0, -1); osso((.182, .592), (.212, .690), .036, .025, .035, .0, 1); junta(.184, .588, .025, .040); pl(bola(.312, .642, .054, .046, -.2), .040, .0, .013, .034)
    reb([(.312 + cos(a) * .038, .642 + sin(a) * .031) for a in np.arange(7) * 2 * pi / 7], .054); H_ = L.em(.216, .706, .082, 1.30)
    H_.peca(caixa(-.26, -.23, -.08, .23), mix(bz, '#ffffff', .2), .042, 'bronze', .0028, tomba=0, red=.004, omb=.007)
    for a, y, l in ((.30, .23, .60), (.10, .10, .72), (-.10, -.03, .72), (-.30, -.16, .60)): q = ab([(.30, y), (.30 + l * .5 * cos(a), y + l * .5 * sin(a)), (.30 + l * cos(a * .4), y + l * sin(a * .4))], 6); H_.peca(mo.fita(q, [.17, .165, .13]), bz, .040, 'bronze', .0028, tomba=0, red=.006, omb=.008)
    H_.peca(cv([(-.12, .17), (.18, .28), (.42, .28), (.44, -.22), (.18, -.26), (-.12, -.17)], 6), bz, .043, 'bronze', .0030, tomba=0, red=.007, omb=.014); H_.peca(mo.fita(ab([(.10, -.12), (.30, -.42), (.56, -.56)], 6), [.20, .19, .14]), bz, .044, 'bronze', .0028, tomba=0, red=.006, omb=.008)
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
    H.forma(cv([(-.10, .01), (.06, -.035), (.13, -.03), (.10, -.10), (.02, -.115), (-.10, -.06)], 5), '#2a0c04', .0265, 0, .003); H.forma(cv([(.225, -.03), (.30, -.035), (.385, .015), (.375, -.055), (.31, -.105), (.24, -.10)], 5), '#2a0c04', .0265, 0, .003)
    for a, b in ((bola(.02, -.052, .075, .030, -.25), (.025, -.052)), (bola(.305, -.050, .055, .028, .2), (.300, -.050))): H.forma(a, ('#fffce0', '#ff8a1c', b, .07), .030, .003, .01); H.sombra(a, '#ff8a1c', .5, .035)
    H.incha(mo.fita([(.165, .10), (.20, -.20)], [.09, .10]), .011, .016); H.risca(ab([(.21, .02), (.245, -.17), (.20, -.21), (.14, -.20)], 6), [.006, .018, .016, .006], b2)
    H.risca(ab([(.03, -.335), (.17, -.315), (.32, -.330)], 6), [.010, .026, .010], '#2a0c04', 1.); H.incha(bola(.18, -.44, .09, .05), .006, .02)
    H.peca(np.vstack([ab([(-.27, .15), (-.02, .10), (.17, .045), (.28, .09), (.41, .13)], 7), ab([(.40, .22), (.20, .22), (-.04, .24), (-.29, .27)], 7)]), mix(bz, '#ffffff', .18), .031, 'bronze', .0032, tomba=0, red=.007, omb=.010)
    H.peca(mo.fita(ab([(-.40, -.02), (-.30, .20), (-.24, .28)], 6), .05), mix(bz, '#ffffff', .18), .030, 'bronze', .0026, tomba=0, red=.004, omb=.007); [H.peca(bola(*p, .026, n=12), '#f2c892', .038, 'bronze', .0014, tomba=0, red=.004, omb=.006) for p in ((-.18, .205), (.02, .165), (.30, .17), (-.10, -.20), (-.02, -.38))]
    return pronta(T)


FAZ = dict(talo=talo)
if __name__ == '__main__': banca('classico', FAZ)
