# classico_fim4: four guardians thought again on the finisher's bench — Pazuzu, whose wings break the edge of his own amulet, the Lamassu with a face turned
# to who passes, the Scorpion Man at the gate of the sun, the Bull of Heaven that puts one foot on Uruk.
from classico_fim_corpo import *
from classico_fim_corpo import _anel, _canto
from classico_fim2 import corda

VENTO = ('#4d7d77', '#132c2e', '#a8c6ae')


def dedos_garra(L, x, y, k, g, cor, esc, unha='#e9c26a', z=.03, vira=False, abre=.95, n=4):
    """A hand that ends in talons, open: the palm, n long fingers with a knuckle, a hooked nail on each; k long."""
    H = L.em(x, y, k, g, vira)
    for i in range(n + 1):
        a = (abre * (1 - 2 * i / (n - 1)) if i < n else -1.75); o = np.array([.36 + .10 * cos(a), .30 * sin(a)]) if i < n else np.array([.12, -.24]); c = (.46, .52, .50, .42)[min(i, 3)] if i < n else .34
        u = np.array([cos(a * .8), sin(a * .8)]); m = np.array([-u[1], u[0]])
        P = ab([o, o + u * c * .55 + m * .05, o + u * c - m * .02], 7); e = P[-1]
        H.peca(cv([e - m * .065 - u * .05, e + u * .16 - m * .07, e + u * .34 - m * .13, e + u * .17 + m * .01, e + m * .065 - u * .04], 5), unha, z + .001, 'ouro' if unha == FOLHA_OURO else 'concha', .0022, tomba=0, red=.003, omb=.006)
        H.peca(mo.fita(P, [.19, .15, .165, .13]), cor, z + .002, 'pedra', .0028, tomba=0, red=.006, omb=.010); H.risca(ab([P[8] + m * .07, P[8] + u * .02, P[8] - m * .07], 4), .016, esc, .7)
    H.peca(cv([(-.12, .15), (.10, .27), (.38, .34), (.50, .10), (.48, -.16), (.30, -.32), (.06, -.26), (-.12, -.15)], 7), cor, z + .003, 'pedra', .0030, tomba=0, red=.008, omb=.018); return H


def cara_vento(H, z=.0):
    """The head of the wind, looking to +x, one unit from nape to nose: half lion, half dog, a brow like a roof and an ember under it, the mouth wide to blow."""
    c, e, cl = VENTO; H.z0 += z
    for i in range(11):
        a = 1.15 + 2.55 * i / 10; o = np.array([.20, .06]) + np.array([cos(a) * .24, sin(a) * .28]); g = a - .15
        pluma(H, o, o + np.array([cos(g), sin(g)]) * (.46 - .12 * abs(i / 10 - .45)), .150, ('#a8341f', '#d9822e')[i % 2], .000 + .0006 * (i % 2), None, .10)
    for x, g, l in ((.16, .30, .62), (.32, .02, .60)):
        q = mo.poe(ab([(0, 0), (.02, l * .40), (.13, l * .75), (.32, l * .92)], 9), x, .34, g); H.ouro(mo.fita(q, lambda u: .15 * (1 - u ** 1.6) ** .7 + .012, (0, 1)), .004, .003, tomba=0, red=.007, omb=.012)
        [H.risca([q[j] + [-.075, .0], q[j] + [.075, .015]], .014, '#5b4220', .8) for j in range(3, 18, 3)]
    # the mouth: its dark, the tongue, the jaw and its beard
    H.peca(cv([(.24, -.10), (.50, .02), (.84, .08), (.80, -.26), (.46, -.32), (.22, -.26)], 6), '#4a0f0c', .003, 'pedra', .003, tomba=0, red=.004)
    H.peca(cv([(.34, -.20), (.54, -.12), (.76, -.15), (.70, -.24), (.46, -.27)], 6), '#d0563a', .005, 'pedra', .002, tomba=0, red=.007, omb=.012)
    for i in range(6):
        x = .56 - .085 * i
        H.peca(mo.fita(ab([(x + .06, -.34), (x + .0, -.34 - .17 * (1 - .08 * i)), (x + .04, -.34 - .34 * (1 - .08 * i)), (x - .02, -.34 - .50 * (1 - .08 * i))], 7), [.12, .10, .075, .012]), ('#2b4f4e', '#6f978c')[i % 2],
                .0045 + .0004 * i, 'pedra', .0026, tomba=0, red=.005,
                omb=.010)
    J = cv([(.08, -.18), (.26, -.18), (.42, -.24), (.60, -.25), (.76, -.19), (.84, -.25), (.80, -.38), (.62, -.45), (.34, -.45), (.12, -.38)], 7); H.peca(J, mix(c, cl, .25), .008, 'pedra', .0040, tomba=0, red=.010, omb=.025)
    for x, l in ((.76, .17), (.66, .07), (.57, .07), (.48, .06)): H.peca([(x - .036, -.235), (x + .004, -.225 + l), (x + .036, -.230)], CONCHA, .0095, 'concha', .0020, tomba=0, red=.003, omb=.005)
    for x, l in ((.77, .20), (.67, .08), (.58, .075), (.49, .07), (.41, .06)): H.peca([(x - .042, .050), (x + .038, .055), (x + .004, .05 - l)], CONCHA, .0100, 'concha', .0020, tomba=0, red=.003, omb=.005)
    f = cv([(-.04, -.10), (-.06, .16), (.06, .38), (.24, .44), (.40, .37), (.50, .27), (.64, .26), (.80, .29), (.90, .21), (.90, .09), (.80, .03), (.62, .035), (.46, -.02), (.36, -.12), (.26, -.28), (.08, -.30)], 8)
    H.peca(f, c, .012, 'pedra', .0044, tomba=0, red=.014, omb=.045)
    with H.dentro(f):
        H.sombra(cv([(-.1, -.1), (.12, -.08), (.34, -.20), (.3, -.4), (-.1, -.4)], 5), e, .75, .06); H.sombra(bola(.36, .13, .15, .08), e, .85, .05)
        H.sombra(cv([(.55, .26), (.80, .28), (.92, .2), (.80, .16), (.60, .17)], 5), cl, .8, .03); H.sombra(bola(.18, .32, .16, .07), cl, .5, .04)
        [H.risca(ab([(.55 + .055 * i, .255), (.575 + .055 * i, .165), (.545 + .055 * i, .075)], 6), [.006, .020, .006], e, .9) for i in range(4)]
        [H.risca(ab([(.06 + .06 * i, -.02 - .06 * i), (.13 + .06 * i, -.08 - .05 * i), (.17 + .05 * i, -.17 - .03 * i)], 5), [.004, .016, .004], e, .7) for i in range(3)]
    H.incha(bola(.18, .02, .14, .12), .008, .035); H.incha(bola(.82, .19, .07, .07), .008, .018); H.incha(mo.fita([(.52, .20), (.76, .21)], .06), .006, .018)
    H.forma(bola(.845, .175, .030, .020, .6), BREU, .0245, 0, .003); H.risca(ab([(.90, .07), (.78, .035), (.62, .040), (.47, -.01), (.37, -.11)], 7), [.010, .022, .022, .022, .008], BREU, .9)
    # the ember under the brow
    H.sombra(bola(.40, .145, .13, .07), '#ff8a1c', .55, .035); O = cv([(.285, .105), (.34, .165), (.43, .180), (.515, .130), (.45, .090), (.36, .080)], 6)
    H.forma(O, ('#fff0a0', '#e2561a', (.41, .13), .11), .0215, .004, .012, linha=(.0028, BETUME)); H.mancha(mo.poe(bola(0, 0, .013, .046), .415, .130, .12), BREU)
    B = cv([(.19, .13), (.28, .23), (.42, .245), (.56, .165), (.60, .22), (.50, .34), (.32, .39), (.18, .31)], 7); H.peca(B, mix(c, cl, .35), .020, 'pedra', .0038, tomba=0, red=.012, omb=.025)
    [H.risca(ab([(.27 + .07 * i, .34 - .015 * i), (.31 + .07 * i, .28 - .02 * i)], 4), [.018, .006], e, .7) for i in range(4)]
    H.peca(cv([(.06, .02), (-.10, .10), (-.30, .30), (-.33, .44), (-.12, .36), (.06, .24), (.12, .12)], 7), mix(c, cl, .15), .021, 'pedra', .0038, tomba=0, red=.008, omb=.02)
    H.peca(cv([(.03, .07), (-.10, .16), (-.25, .35), (-.08, .27), (.05, .17)], 6), '#7a3a2a', .024, 'pedra', .0018, tomba=0, red=.005, omb=.012)


def febre(L, pts, x, y, R, s=1, z=.05):
    """A fever that runs: a red curl with a long tail torn by the wind, two slits for eyes."""
    e = mo.espiral(x, y, R, R * .14, atan2(pts[-1][1] - y, pts[-1][0] - x), 1.25 * s, 50); q = np.vstack([ab(pts, 8)[:-1], e]); n = len(q)
    L.peca(mo.fita(q, [R * .06, R * .30, R * .52, R * .50, R * .36, R * .2]), '#c8301a', z, 'pedra', .0034, tomba=0, red=.007, omb=.012)
    L.risca(q[2:int(n * .75)], [.0006, R * .10, R * .06], '#ff9a5c', .35); L.peca(bola(x, y, R * .46), '#e2482a', z + .004, 'pedra', .0028, tomba=0, red=.008, omb=.014)
    [L.linha([(x + d * R * .10, y + R * .02), (x + d * R * .32, y + R * .17)], [R * .03, R * .15, R * .04], '#2a0705', .4) for d in (-1, 1)]


def pazuzu():
    """The worst of the winds, on the good side: he stands in his amulet, too large for it, and blows; the fevers run off the plate."""
    T = Mesa(BETUME, 32); L = T.em(0, 0, 1); c, e, cl = VENTO; r = T.rng
    faixas(T, -.02, .92, .038, lambda x, y, r: mix('#23467f', '#101f46', float(np.clip(r.normal(.45, .22), 0, 1))), (.07, .16), mat='lapis', seed=4)
    arco = lambda d: np.vstack([[(.135 + d, .045 + d)], [(.40 - cos(a) * (.265 - d), .560 + sin(a) * (.265 - d)) for a in np.linspace(0, pi, 44)], [(.665 - d, .045 + d)]]); T.sombra(arco(-.02), '#050a1c', .7, .02)
    L.ouro(arco(0), .006, .0044, tomba=0, red=.007, omb=.012); T.forma(arco(.020), BETUME, .004, 0, .004)
    with T.dentro(arco(.023)): tesselas(T, .13, .04, .68, .84, .026, '#c79a3c', .0045, (.40, .56), mat='pedra', troca=lambda x, y: (mix('#ffd77a', '#a8501f', float(np.clip((hypot(x - .42, y - .56) - .06) / .34 + r.normal(0, .07), 0, 1))), 'pedra'))
    L.ouro(_anel(bola(.40, .855, .034), .014), .008, .0030, tomba=0); L.ouro(caixa(.372, .815, .428, .835), .010, .003, tomba=0, red=.005)
    # the four wings: they do not fit
    pt = '#efe2c2'; c1 = ['#2f7f86', '#24508a']; c2 = ['#b5432a', '#e09a3a']
    asa_(L, (.455, .520), (.565, .625), (.660, .665), -.55, .95, (.14, .17, .19), c1, 9, .043, .010, pt, c2); asa_(L, (.440, .405), (.555, .350), (.640, .270), -1.75, -.45, (.13, .17, .18), c1, 9, .042, .009, pt, c2)
    asa_(L, (.335, .520), (.215, .650), (.115, .700), pi + .75, pi - .85, (.15, .18, .18), c1, 10, .045, .012, pt, c2); asa_(L, (.335, .405), (.225, .365), (.130, .280), pi + 1.70, pi + .45, (.14, .18, .18), c1, 10, .044, .012, pt, c2)
    # the tail of a scorpion, up behind him
    Q = ab([(.350, .250), (.265, .165), (.165, .150), (.095, .205), (.085, .300), (.130, .370)], 12); s = np.linspace(0, len(Q) - 1, 9).astype(int)
    for i in range(8):
        a, b = Q[s[i]], Q[s[i + 1]]
        L.peca(mo.poe(cv([(-.040, 0), (-.024, .026 - .0012 * i), (.024, .030 - .0012 * i), (.040, 0), (.024, -.030 + .0012 * i), (-.024, -.026 + .0012 * i)], 5), *((a + b) / 2), rumo(a, b)), ('#8a2a1a', '#6d1f16')[i % 2],
                .026 + .0006 * i, 'pedra', .0034, tomba=0, red=.008, omb=.018)
    L.ouro(mo.fita(ab([(.122, .362), (.158, .400), (.205, .385), (.218, .345)], 8), [.036, .040, .022, .003], (1, 1)), .032, .003, tomba=0, red=.007, omb=.012)
    # the legs of a bird of prey; the talons close on the gold foot of the plate
    L.ouro(caixa(.120, .058, .680, .092), .030, .0040, tomba=0, red=.007, omb=.014); losangos(T, [(.135, .075), (.665, .075)], .036, .020, (CORNAL, LAPIS), .034)
    for x, k in ((.322, -1), (.462, 1)):
        P = ab([(x, .300), (x + k * .030, .225), (x + k * .012, .165), (x + k * .024, .105)], 8); L.peca(mo.fita(P[12:], [.036, .032, .036]), '#d9983a', .031, 'pedra', .0034, tomba=0, red=.007, omb=.012)
        [L.risca([P[j] + [-.018, .002], P[j] + [.018, -.002]], .003, '#6b4214') for j in range(15, len(P) - 1, 2)]
        for t in (-.036, .0, .036):
            d = np.array([x + k * .024 + t, .098]); L.peca(mo.fita(ab([(x + k * .024 + t * .4, .118), d + [t * .3, .006], d + [t * .4, -.022]], 7), [.026, .026, .020]), '#d9983a', .036, 'pedra', .0030, tomba=0, red=.007, omb=.010)
            L.peca(cv([d + [t * .4 - .009, -.018], d + [t * .4 + .009, -.018], d + [t * .3 + .002, -.048]], 4), BREU, .037, 'concha', .0022, tomba=0, red=.003)
        for q in range(4):
            for j in (-1, 1, 0): o = P[2 + 2 * (3 - q)] + [j * (.028 - .004 * (3 - q)), 0]; pluma(L, o + [0, .030], o + [j * .008, -.050], .036, (c, '#2f5a57')[(q + j) % 2], .034 + .0008 * q + .0004 * (j == 0), None, 0)
    # the arm raised: no further
    segmento(L, (.262, .530), (.165, .450), .042, .032, c, .034, 'pedra', (.10, .05), sombra=e, lado=-1); segmento(L, (.165, .450), (.150, .560), .034, .024, c, .037, 'pedra', (.12, .04), sombra=e, lado=1, ponta=(.8, .3))
    dedos_garra(L, .150, .568, .110, 1.62, c, e, z=.040)
    # the trunk of a lean dog: collar-bones, ribs that curve, the hollow of the belly
    B = cv([(.230, .540), (.300, .585), (.400, .590), (.500, .585), (.560, .540), (.530, .470), (.495, .410), (.470, .340), (.480, .290), (.310, .290), (.320, .345), (.300, .410), (.262, .470)], 9)
    L.peca(B, c, .040, 'pedra', .0044, tomba=0, red=.014, omb=.05)
    with L.dentro(B):
        L.sombra(cv([(.2, .56), (.29, .50), (.33, .40), (.33, .28), (.2, .28)], 6), e, .7, .022); L.sombra(cv([(.345, .395), (.395, .420), (.445, .395), (.450, .32), (.34, .32)], 6), e, .55, .018); L.sombra(bola(.45, .535, .07, .035), cl, .6, .025)
        for i in range(5):
            y = .500 - .027 * i; w = .098 - .009 * i
            for d in (-1, 1):
                q = ab([(.396 + d * .012, y - .018), (.396 + d * w * .62, y - .004), (.396 + d * w, y + .028)], 9); L.sombra(mo.fita(q - [0, .009], .010), e, .7, .005); L.linha(q - [0, .012], [.0014, .0046, .0016], e, .5)
                L.incha(mo.fita(q, [.010, .014, .010]), .0085, .005)
    for d in (-1, 1): L.incha(bola(.396 + d * .070, .535, .058, .026), .011, .018); L.linha(ab([(.396 + d * .020, .572), (.396 + d * .085, .562), (.396 + d * .135, .572)], 6), [.0012, .0046, .0012], e, .5)
    K = cv([(.300, .318), (.395, .300), (.492, .318), (.530, .215), (.395, .185), (.262, .215)], 7)
    tecido(L, K, '#dcc28a', .046, [(.33, .31), (.46, .31)], [(.29, .21), (.34, .20), (.395, .195), (.45, .20), (.50, .21)], '#6b4a24', .011, .004, .009, .025)
    [L.peca(mo.fita(ab([(x, .220 - .3 * (.09 - abs(x - .395)) * .8), (x + (x - .395) * .10, .175 - .2 * (.09 - abs(x - .395))), (x + (x - .395) * .18, .140 - .2 * (.09 - abs(x - .395)))], 5), [.017, .019, .008]),
            (CONCHA, '#c8452a')[i % 2], .049, 'pedra', .0024, tomba=.04, red=.004, omb=.007) for i, x in enumerate(np.linspace(.278, .512, 13))]
    contas_(L, [(.296, .320), (.395, .300), (.496, .320)], .0115, (CORNAL, FOLHA_OURO, LAPIS), .052)
    # the arm that pushes, the talons spread toward them
    segmento(L, (.535, .535), (.610, .420), .044, .034, c, .044, 'pedra', (.10, .05), sombra=e, lado=1); segmento(L, (.610, .420), (.655, .465), .035, .026, c, .047, 'pedra', (.10, .04), sombra=e, lado=-1, ponta=(.9, .3))
    dedos_garra(L, .660, .468, .110, .25, c, e, z=.050)
    for q in ([(.140, .528), (.170, .532)], [(.628, .458), (.652, .432)]): L.ouro(mo.fita(q, .016), .052, .0026, tomba=0, red=.004, omb=.006)
    H = L.em(.300, .655, .300, .02); H.f = .8; H.z0 = .046; cara_vento(H)
    # his breath, and what it drives away
    m = H.p([(.80, -.09)])[0]
    for (dx, dy, x, y, R, s, w) in ((0, .012, .690, .735, .034, 1, .022), (0, .0, .735, .640, .030, -1, .026), (0, -.012, .690, .585, .024, -1, .020)):
        a = np.array([x - s * 0, y - s * R]); q = np.vstack([ab([m + [dx, dy], m * .6 + a * .4 + [0, .016 * s], a - [R * .9, 0]], 9), mo.espiral(x, y, R, R * .2, -s * pi / 2, 1.25 * s, 36)])
        L.peca(mo.fita(q, [w * .35, w * .9, w, w * .9, w * .6, w * .35]), '#e6f0ea', .072, 'concha', .0032, tomba=0, red=.007, omb=.012)
    febre(L, [(.560, .200), (.610, .215), (.660, .190), (.700, .185)], .722, .160, .040, -1); febre(L, [(.590, .330), (.640, .350), (.690, .325), (.720, .335)], .748, .312, .034, -1)
    febre(L, [(.585, .130), (.620, .110), (.650, .125)], .668, .105, .028, -1)
    return pronta(T)


def perna_boi(L, P, w, cor, esc, z, casco='#e9b944', mat='concha', n=0):
    """A leg of a bull from P[0] to the hoof P[-1]: muscle, knee, cannon, fetlock with its curls, the cloven hoof."""
    Q = ab(P, 10); f = mo.fita(Q, w); L.peca(f, cor, z, mat, .0040, tomba=0, red=.011, omb=.03)
    with L.dentro(f):
        L.sombra(mo.fita(desloca(Q, -max(w) * .42), [q * .5 for q in w]), esc, .65, .012); j = len(P) // 2 * 10
        L.risca(ab([Q[min(j, len(Q) - 1)] + [-.020, .010], Q[min(j, len(Q) - 1)] + [.0, .0], Q[min(j, len(Q) - 1)] + [.018, .012]], 5), [.001, .004, .001], esc, .6)
    x, y = P[-1]; k = w[-1]
    L.peca(cv([(x - k * .62, y + .010), (x + k * .60, y + .012), (x + k * .95, y - .040), (x - k * .75, y - .042)], 4), casco, z + .003, 'ouro' if casco == FOLHA_OURO else 'pedra', .0036, tomba=0, red=.008, omb=.014)
    L.risca([(x + k * .22, y - .002), (x + k * .30, y - .040)], .004, BREU, .9)
    for i in range(4): cacho(L, x - k * .60 + k * .42 * i, y + .016, k * .30, mix(cor, '#ffffff', .15), 1 if i % 2 else -1, z + .005, i, esc)


def lamassu():
    """The guardian of the gate: he has five legs so as to stand and to walk, and he looks down at each one who goes in — today a man, a donkey."""
    T = Mesa(BETUME, 45); L = T.em(0, 0, 1); c, s, cl = '#ead9b8', '#9a7a52', '#fff6e0'; r = T.rng
    faixas(T, .085, .92, .044, lambda x, y, r: mix('#2450a4', '#143070', float(np.clip(r.normal(.4, .25), 0, 1))) if x < .60 else mix('#f8dc9a', '#7fb4bc', float(np.clip((y - .2) / .6, 0, 1))), (.09, .15), mat='lapis', seed=2)
    # the arch of the gate, its rosettes; the day beyond it
    A = lambda R: np.array([(.980 - cos(a) * R, .520 + sin(a) * R) for a in np.linspace(-.02, pi / 2, 40)]); V = np.vstack([[(.61, .06)], A(.37), [(.98, .06)]]); faixas_ = V
    L.peca(np.vstack([[(.610, .05)], A(.37), [(.99, .05)]]), '#f3d08a', .006, 'pedra', .004, tomba=0)
    with T.dentro(V): faixas(T, .08, .92, .034, lambda x, y, r: mix('#ffe3a0', '#86b8bc', float(np.clip((y - .22) / .5 + r.normal(0, .06), 0, 1))), (.05, .11), .007, x0=.58, seed=9)
    arco = np.vstack([[(.555, .06), (.555, .30)], A(.425)]); L.peca(mo.fita(arco, .098, (0, 0)), '#2f8f86', .010, 'pedra', .004, tomba=0, red=.006, omb=.02)
    [L.ouro(mo.fita(desloca(arco, d), .012, (0, 0)), .013, .0026, tomba=0, red=.004) for d in (-.049, .049)]
    for i in range(3): roseta_(T, .555, .13 + .105 * i, .030, 8, CONCHA, .014, FOLHA_OURO, mat='concha', fio=.002)
    for a in np.linspace(.22, 1.35, 5): roseta_(T, .980 - cos(a) * .425, .520 + sin(a) * .425, .030, 8, CONCHA, .014, FOLHA_OURO, mat='concha', fio=.002)
    # the road, the plinth with its bull-marks
    faixas(T, -.02, .085, .030, lambda x, y, r: mix('#b98a5a', '#8a5c38', r.random()), (.08, .18), .008, seed=7); L.peca(caixa(-.02, .052, .560, .086), CONCHA2, .016, 'concha', .004, tomba=0, red=.005, omb=.012)
    losangos(T, [(-.01, .069), (.550, .069)], .042, .024, (CORNAL, LAPIS), .020, FOLHA_OURO)
    # the traveller and his donkey, at the height of a hoof
    D = L.em(.700, .092, .150); tz = .018
    for x in (-.30, -.20, .16, .26): D.peca(mo.fita([(x, .36), (x + .02, .0)], [.09, .06]), '#6d5a4c', tz, 'pedra', .0022, tomba=0, red=.004)
    D.peca(cv([(-.38, .34), (-.36, .56), (-.10, .58), (.18, .56), (.34, .40), (.20, .30), (-.10, .30)], 6), '#8f7a68', tz + .002, 'pedra', .0028, tomba=0, red=.007, omb=.015)
    D.peca(cv([(.20, .48), (.30, .70), (.42, .86), (.62, .76), (.66, .66), (.54, .64), (.44, .62), (.36, .40)], 6), '#8f7a68', tz + .003, 'pedra', .0028, tomba=0, red=.006, omb=.012)
    [D.peca(cv([(x, .82), (x - .07, 1.04), (x + .03, 1.08), (x + .07, .86)], 4), '#7a6656', tz + .004, 'pedra', .0020, tomba=0, red=.004) for x in (.36, .43)]
    D.peca(cv([(-.26, .44), (-.24, .70), (.02, .74), (.12, .54), (.0, .40)], 6), '#c8452a', tz + .005, 'pedra', .0026, tomba=0, red=.007, omb=.014); D.linha([(-.25, .56), (.09, .60)], .03, '#f0d8a0', .4)
    M = L.em(.632, .090, .190); M.peca(cv([(-.14, .0), (-.16, .40), (-.12, .72), (.0, .78), (.13, .70), (.18, .40), (.17, .0)], 6), '#2f6a9a', tz + .006, 'pedra', .0028, tomba=0, red=.007, omb=.018)
    [M.risca([(x * .6, .66), (x, .02)], [.006, .018], '#0f2a4a', .7) for x in (-.09, .0, .09)]
    M.peca(bola(.02, .89, .105), PELE['morena'][0], tz + .008, 'concha', .0022, tomba=0, red=.006, omb=.012)
    M.peca(cv([(-.10, .86), (-.11, 1.0), (.0, 1.05), (.11, .98), (.04, .95), (-.02, .88)], 5), '#e8d6ae', tz + .010, 'pedra', .0022, tomba=0, red=.005)
    M.peca(mo.fita(ab([(.08, .62), (.26, .58), (.40, .66)], 6), [.09, .07, .05]), '#2f6a9a', tz + .009, 'pedra', .0022, tomba=0, red=.005)
    # the body: the far legs, the back and the belly, the haunch
    e = mix(c, s, .45); tail = ab([(.060, .430), (.010, .380), (.020, .260), (.030, .170)], 10); L.peca(mo.fita(tail, [.030, .026, .022, .020]), c, .020, 'concha', .0034, tomba=0, red=.006, omb=.012)
    [cacho(L, .026 + .010 * (i % 2), .160 - .018 * i, .017, s, 1, .022, i) for i in range(4)]
    perna_boi(L, [(.215, .300), (.255, .220), (.215, .160), (.235, .118)], [.090, .052, .038, .040], e, s, .018); perna_boi(L, [(.400, .310), (.400, .210), (.395, .118)], [.088, .050, .040], e, s, .018)
    perna_boi(L, [(.490, .320), (.545, .215), (.560, .118)], [.100, .054, .042], e, s, .020)
    B = cv([(.050, .420), (.095, .490), (.220, .495), (.340, .490), (.450, .540), (.545, .520), (.565, .400), (.520, .295), (.420, .255), (.300, .245), (.190, .262), (.085, .290), (.045, .350)], 9)
    L.peca(B, c, .024, 'concha', .0046, tomba=0, red=.016, omb=.06)
    with L.dentro(B):
        L.sombra(cv([(.05, .30), (.20, .27), (.40, .26), (.55, .32), (.55, .22), (.05, .22)], 6), s, .75, .022)
        [L.risca(ab([(.265 + .036 * i, .400), (.280 + .036 * i, .345), (.262 + .036 * i, .290)], 6), [.0008, .0040, .0008], s, .5) for i in range(4)]
    perna_boi(L, [(.130, .340), (.105, .235), (.070, .190), (.105, .118)], [.135, .070, .042, .044], c, s, .028); C = cv([(.050, .420), (.120, .470), (.205, .430), (.215, .335), (.160, .270), (.075, .270), (.045, .340)], 8)
    L.peca(C, c, .030, 'concha', .0040, tomba=0, red=.014, omb=.045)
    with L.dentro(C): L.sombra(cv([(.2, .42), (.23, .33), (.16, .26), (.2, .24), (.25, .3)], 5), s, .7, .016)
    perna_boi(L, [(.475, .330), (.485, .215), (.470, .118)], [.120, .058, .044], c, s, .030)
    # curls along the belly, on the breast
    [cacho(L, .235 + .030 * i, .262 - .006 * sin(i * .5), .0165, cl, 1 if i % 2 else -1, .033, i, s) for i in range(8)]
    velo(L, cv([(.420, .560), (.500, .590), (.570, .540), (.575, .420), (.530, .315), (.470, .310), (.440, .400)], 7), .021, '#f3e6c8', .034, 5)
    # the wing: lapis, shell, carnelian, gold — it leaves the shoulder and covers the wall
    asa_(L, (.470, .430), (.345, .585), (.150, .720), pi + .12, pi - .75, (.30, .30, .20), ['#2f62ae', '#2f8f86'], 12, .050, .038, FOLHA_OURO, ['#c8452a', '#f0e2c0'])
    for i in range(9):
        u = i / 8; o = np.array([.470, .425]) + np.array([-.075 * u, .115 * u])
        L.ouro(mo.poe(cv([(-.030, -.016), (.016, -.020), (.030, .0), (.016, .020), (-.030, .016)], 4), *o, 2.15), .055 + .0004 * i, .0024, tomba=.03, red=.005, omb=.008)
    # the face, turned to the one who goes by; the beard in rows, gold between them; the crown of a god
    cz = PELE['mel']; H = busto(L, .505, .672, .235, 'mel', -.05, False, .048); H.f = .8; cab, luz = '#1f2f5a', '#7f9fd8'
    H.peca(cv([(-.05, .5), (-.42, .40), (-.54, .05), (-.56, -.40), (-.44, -.66), (-.2, -.3), (.3, .0), (.36, .3)], 8), cab, -.002, 'pedra', .0036, tomba=0, red=.007, omb=.02)
    for i in range(6): y = .10 - .125 * i; cacho(H, -.46 + .02 * (i % 2), y, .070, cab, 1, .006, i, luz); cacho(H, -.35 + .02 * (i % 2), y - .05, .064, cab, -1, .008, i, luz)
    rosto(H, 'mel', 1.02, (.45, -.55), .62, .62, (.008, .014, .014, .008), 'sorri', .18, 1.05, 1.1, '#3a2412', 1., cab, None, .050)
    P = cv([(-.345, .02), (-.27, -.16), (-.13, -.265), (.0, -.315), (.115, -.330), (.215, -.315), (.285, -.235), (.340, -.04), (.40, -.30), (.38, -.70), (.34, -1.14), (-.20, -1.20), (-.36, -.74), (-.385, -.34)], 8)
    H.peca(P, cab, .0155, 'pedra', .0034, tomba=0, red=.007, omb=.03)
    with H.dentro(P):
        for j in range(10):
            y = -.10 - .115 * j
            if j in (4, 7): H.ouro(mo.fita(ab([(-.42, y + .02), (.02, y - .02), (.42, y + .04)], 8), .045, (0, 0)), .026, .0024, tomba=0, red=.004, omb=.005)
            else: [cacho(H, -.36 + .10 * i + .05 * (j % 2), y - .06 * (1 - ((i - 4) / 4) ** 2) * .5, .053, cab, 1 if j % 2 else -1, .018, i + j, luz) for i in range(9)]
    for v in (1, -1): H.peca(mo.fita(ab([(.13, -.205), (.13 + v * .10, -.225), (.13 + v * .20, -.300), (.13 + v * .23, -.345)], 8), [.050, .060, .045, .012]), cab, .034, 'pedra', .0026, tomba=0, red=.006, omb=.010)
    H.mancha(cv([(.055, -.262), (.12, -.250), (.195, -.262), (.12, -.292)], 5), '#a8503a'); coroa(H, '#f0e2c0', 3, .115); K = H.em(-.02, .80, 1, 0)
    [K.peca(mo.fita([(x, 0), (x * 1.35, .17)], [.055, .075]), ('#2f62ae', '#c8452a')[i % 2], .030 + .0004 * i, 'pedra', .0026, tomba=0, red=.004) for i, x in enumerate((-.24, -.12, .0, .12, .24))]
    L.ouro(_anel(bola(*H.p([(-.37, -.20)])[0], .017), .006), .085, .0022, tomba=0)
    return pronta(T)


def articulo(L, P, w, cor, z, luz='#e9b944', n=0):
    """The leg of a scorpion: long plates from joint to joint, a gold ring at each joint, the last one a point."""
    for i in range(len(P) - 1):
        a, b = np.array(P[i], float), np.array(P[i + 1], float); u = w * (1 - .17 * i); l = hypot(*(b - a))
        q = [(-u * .5, 0), (l * .2, u * .95), (l * .75, u * .75), (l, u * .35 if i < len(P) - 2 else 0), (l * .75, -u * .6), (l * .2, -u * .8)]; g = rumo(a, b)
        L.peca(mo.poe(cv(q, 6), a[0], a[1], g), cor, z - .0008 * i, 'pedra', .0036, tomba=0, red=.009, omb=.016); L.risca(mo.poe(ab([(l * .15, u * .45), (l * .5, u * .42), (l * .8, u * .25)], 6), a[0], a[1], g), [.0006, .0030, .0006], luz, .4)
    [L.ouro(bola(*P[i], w * (.62 - .10 * i)), z + .004, .0026, tomba=0, red=.006, omb=.010) for i in range(1, len(P) - 1)]


def tenaz(L, P, k, g, cor, z, vira=False, luz='#e9b944'):
    """An arm and its claw: two fingers of a pincer, shut half way on nothing, small teeth of shell."""
    articulo(L, P, .034, cor, z); H = L.em(*P[-1], k, g, vira)
    H.peca(cv([(-.10, .0), (.10, -.22), (.45, -.30), (.80, -.20), (1.05, .02), (.80, -.03), (.52, -.05), (.34, .02)], 7), mix(cor, '#5a1f14', .35), z + .002, 'pedra', .0034, tomba=0, red=.009, omb=.018)
    H.peca(cv([(-.12, -.05), (.0, .24), (.30, .38), (.66, .32), (.94, .16), (1.08, .04), (.78, .10), (.50, .06), (.30, -.04), (.10, -.12)], 7), cor, z + .005, 'pedra', .0036, tomba=0, red=.011, omb=.022)
    H.risca(ab([(.06, .16), (.34, .27), (.70, .22)], 6), [.006, .028, .006], luz, .4)
    [H.peca(bola(.52 + .11 * i, .055 + .012 * i, .030), CONCHA, z + .007, 'concha', .0018, tomba=0, red=.004) for i in range(4)]


def escorpiao():
    """The man of the gate: half of him watches, half of him waits. Behind him, between the two mountains, the sun comes up as it does each day because he lets it."""
    T = Mesa(BETUME, 46); L = T.em(0, 0, 1); c, s, sg = PELE['morena']; pr, pr2 = '#2b2024', '#4a1f1c'; vm, vm2 = '#c23a22', '#4a100a'; r = T.rng; sx, sy = .455, .470
    tesselas(T, -.02, .06, .82, .92, .036, '#e8842c', .0, (sx, sy), mat='pedra', troca=lambda x, y: (mix(mix('#ffd070', '#e2672a', float(np.clip((hypot(x - sx, y - sy) - .26) / .20 + r.normal(0, .08), 0, 1))), '#7a2f4a',
            float(np.clip((hypot(x - sx, y - sy) - .42) / .22 + r.normal(0, .08), 0, 1))), 'pedra'))
    for i in range(26): a = 2 * pi * i / 26; L.ouro(mo.poe(cv([(.255, -.013), (.31 + .025 * (i % 2), 0), (.255, .013)], 3), sx, sy, a), .006, .0030, tomba=0, red=.004, omb=.008)
    L.ouro(bola(sx, sy, .245, n=80), .008, .0044, tomba=0, red=.010, omb=.05); L.peca(_anel(bola(sx, sy, .222, n=70), .018), CORNAL, .011, 'pedra', .0030, tomba=0, red=.005, omb=.008)
    [L.risca(ab([(sx + cos(a) * .10, sy + sin(a) * .10), (sx + cos(a) * .19, sy + sin(a) * .19)], 4), [.0008, .0030], '#8a5a1c', .7) for a in np.linspace(0, 2 * pi, 37)[:-1]]
    # the two mountains, in scales, a hinge of the gate on each
    for P, sd in (([(-.03, .04), (-.03, .47), (.040, .520), (.120, .440), (.200, .300), (.260, .160), (.30, .04)], 1), ([(.83, .04), (.83, .52), (.760, .560), (.700, .470), (.640, .330), (.600, .180), (.57, .04)], 2)):
        m = cv(P, 7); L.peca(m, '#1c4a4a', .012, 'pedra', .0044, tomba=0, red=.006, omb=.03)
        with L.dentro(m):
            for j in range(13, -1, -1):
                for i in range(12):
                    x = (-.04 if sd == 1 else .56) + .034 * i + .017 * (j % 2); y = .05 + .040 * j
                    L.peca(cv([(x - .017, y - .004), (x - .014, y + .022), (x, y + .032), (x + .014, y + .022), (x + .017, y - .004), (x, y - .012)], 4), mix(('#2f7a6a', '#1f5a6a', '#3f8f6a')[int(r.integers(3))], '#f0b060',
                            .22 * max(0, 1 - abs(x - sx) / .28)), .013 + .0004 * (13 - j), 'pedra', .0024, tomba=.03, red=.005, omb=.010)
    faixas(T, -.02, .085, .034, lambda x, y, r: mix('#c08a4e', '#8a5632', r.random()), (.08, .18), .020, seed=3)
    # the tail: from the last plate of the back up and over, the sting above his head
    Q = ab([(.620, .270), (.725, .330), (.755, .470), (.748, .600), (.722, .700), (.680, .770), (.630, .810)], 14); d_ = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(Q, axis=0).T))])
    at = lambda t: np.array([np.interp(t * d_[-1], d_, Q[:, j]) for j in (0, 1)])
    for i in range(7):
        a, b = at(i / 7), at((i + 1) / 7); w = .062 - .0045 * i; l = hypot(*(b - a))
        L.peca(mo.poe(cv([(-.010, .0), (.004, w * .92), (l * .5, w), (l * .95, w * .80), (l + .010, .0), (l * .95, -w * .66), (l * .5, -w * .78), (.004, -w * .72)], 6), *a, rumo(a, b)), (pr, pr2)[i % 2], .030 + .0008 * i, 'pedra',
                .0040, tomba=0, red=.013, omb=.03)
        L.risca(mo.poe(ab([(l * .15, -w * .45), (l * .5, -w * .55), (l * .85, -w * .42)], 6), *a, rumo(a, b)), [.0008, .0036, .0008], '#e9b944', .4)
        L.risca(mo.poe(ab([(l * .15, w * .50), (l * .5, w * .60), (l * .85, w * .46)], 6), *a, rumo(a, b)), [.0008, .0050, .0008], '#8a6a70', .3)
    L.peca(cv([(.655, .830), (.600, .862), (.545, .840), (.530, .795), (.560, .765), (.620, .775)], 7), CORNAL, .040, 'pedra', .0040, tomba=0, red=.014, omb=.03)
    L.ouro(mo.fita(ab([(.550, .825), (.508, .812), (.486, .765), (.500, .705)], 9), [.044, .032, .018, .002], (1, 0)), .043, .0030, tomba=0, red=.007, omb=.012)
    # the legs: the far row dark, the back in plates, the near row
    for P in ([(.36, .24), (.300, .285), (.255, .180), (.235, .085)], [(.44, .24), (.410, .300), (.365, .190), (.350, .090)], [(.53, .24), (.560, .300), (.610, .190), (.622, .090)],
            [(.60, .24), (.660, .290), (.715, .180), (.735, .085)]):
        articulo(L, P, .024, '#3a1c1c', .022, '#7a4a2a')
    for i in range(7, -1, -1):
        x = .300 + .046 * i; h = .098 - .006 * abs(i - 2.2)
        L.peca(cv([(x - .036, .262 + h * .72), (x, .262 + h), (x + .038, .262 + h * .66), (x + .044, .262), (x + .030, .262 - h * .62), (x - .004, .262 - h * .80), (x - .038, .262 - h * .5)], 6), (pr, pr2)[i % 2],
                .030 + .0006 * (7 - i), 'pedra', .0040, tomba=0, red=.013, omb=.035)
        L.risca(ab([(x + .010, .262 + h * .75), (x + .028, .262 + h * .1), (x + .012, .262 - h * .5)], 6), [.0008, .0036, .0008], '#e9b944', .4)
    for P in ([(.640, .215), (.690, .255), (.748, .165), (.765, .070)], [(.555, .200), (.590, .245), (.645, .150), (.660, .055)], [(.440, .195), (.425, .250), (.470, .140), (.475, .045)],
            [(.350, .200), (.290, .245), (.240, .140), (.215, .050)]):
        articulo(L, P, .033, pr, .044)
    tenaz(L, [(.330, .270), (.235, .325), (.165, .270)], .130, pi + .18, pr2, .032, True); tenaz(L, [(.320, .215), (.215, .190), (.140, .150)], .140, pi + .30, pr, .050, True)
    # the man: his tunic, the baldric, the belt of the gate
    B = cv([(.215, .560), (.270, .600), (.360, .610), (.450, .595), (.495, .550), (.475, .470), (.455, .390), (.450, .300), (.345, .275), (.245, .300), (.245, .390), (.230, .470)], 9)
    tecido(L, B, vm, .046, [(.28, .59), (.44, .59)], [(.26, .30), (.30, .29), (.345, .28), (.39, .29), (.43, .30)], vm2, .013, .005, .014, .05)
    for i in range(11):
        x = .248 + .0205 * i; y = .300 - .020 * sin(pi * i / 10)
        L.peca(mo.fita(ab([(x, y + .012), (x + .001, y - .020), (x - .001, y - .050)], 5), [.017, .020, .013]), (FOLHA_OURO, CONCHA)[i % 2], .050, 'pedra', .0024, tomba=.02, red=.005, omb=.008)
    L.peca(mo.fita(ab([(.238, .322), (.345, .292), (.458, .322)], 8), .044, (0, 0)), '#24508a', .053, 'pedra', .0036, tomba=0, red=.007, omb=.014)
    losangos(T, ab([(.246, .322), (.345, .293), (.450, .322)], 8), .034, .026, (CORNAL, CONCHA), .057, FOLHA_OURO)
    F_ = mo.fita(ab([(.460, .570), (.360, .470), (.250, .370)], 9), .046, (0, 0)); L.peca(F_, '#e6d3a6', .052, 'pedra', .0036, tomba=0, red=.007, omb=.014)
    losangos(T, ab([(.452, .562), (.36, .47), (.256, .376)], 9), .030, .024, (LAPIS, CORNAL), .056)
    # the bow at the full: the wood, the string to the fingers, the arrow
    W1, W2, G_ = np.array([.205, .775]), np.array([.165, .330]), np.array([.066, .560]); dr = np.array([.352, .562]); arc = ab([W1 + [.012, -.022], W1 + [-.030, .006], (.100, .690), G_, (.078, .430), W2 + [-.032, -.002], W2 + [.010, .020]], 10)
    [L.linha([w, dr], .0042, '#f6ead0', .35) for w in (W1, W2)]
    # the arm that holds it out, the arm that draws
    segmento(L, (.260, .565), (.160, .560), .040, .030, c, .056, sombra=s, lado=-1); segmento(L, (.170, .560), (.096, .560), .030, .022, c, .058, sombra=s, lado=1); manga(L, (.275, .570), (.190, .562), .050, vm, .060, 3, vm2, '#e9b944', 1.1)
    L.peca(mo.fita(arc, [.012, .022, .028, .030, .028, .022, .012]), '#a8602c', .062, 'pedra', .0036, tomba=0, red=.008, omb=.014)
    [L.ouro(mo.poe([(-.009, -.018), (.009, -.018), (.009, .018), (-.009, .018)], *arc[j], rumo(arc[j - 1], arc[j + 1])), .066, .0024, tomba=0, red=.004, omb=.006) for j in (12, 21, 39, 48)]
    L.peca([(-.004, .566), (.034, .584), (.026, .566), (.034, .548)], '#c4713a', .067, 'bronze', .0030, tomba=0, red=.005)
    [L.peca([(.300, .562 + d * .004), (.322, .562 + d * .022), (.350, .562 + d * .022), (.336, .562 + d * .004)], CORNAL, .066, 'pedra', .0024, tomba=0) for d in (-1, 1)]
    punho_(L, .070, .560, .072, 'morena', .02, True, z=.070)
    # the head, his eye down the arrow
    L.peca(cv([(.315, .640), (.312, .600), (.36, .575), (.405, .600), (.405, .640)], 6), c, .050, 'concha', .0032, tomba=0, red=.007, omb=.02); H = busto(L, .345, .700, .205, 'morena', .02, True, .054); H.f = .75; cab, luz = '#1a100c', '#8a5a34'
    H.peca(cv([(-.05, .5), (-.42, .40), (-.52, .05), (-.54, -.40), (-.42, -.62), (-.2, -.3), (.3, .0), (.36, .3)], 8), cab, -.002, 'pedra', .0036, tomba=0, red=.007, omb=.02)
    for i in range(6): y = .06 - .115 * i; cacho(H, -.44 + .02 * (i % 2), y, .066, cab, 1, .006, i, luz); cacho(H, -.34 + .02 * (i % 2), y - .05, .060, cab, -1, .008, i, luz)
    rosto(H, 'morena', 1.0, (.62, -.15), .62, .52, (.006, -.012, -.012, .010), 'meio', .25, 1.1, 1.1, '#b8701c', 1., cab, None, .052); barba_(H, '#241712', -.88, 7, .056, .020, 1.0, luz); coroa(H, '#f0e2c0', 3, .110)
    K = H.em(-.02, .80, .15); K.peca(bola(0, .1, .5), CORNAL, .034, 'pedra', .003, tomba=0, red=.008)
    # the arm that draws, over the beard
    L.peca(mo.fita([(.352, .563), (.108, .5655)], .0095, (0, 0)), '#e2c48a', .090, 'pedra', .0028, tomba=0, red=.004); [L.linha([dr, dr * .72 + w * .28], .0042, '#f6ead0', .35) for w in (W1, W2)]
    segmento(L, (.455, .565), (.545, .600), .042, .032, c, .078, sombra=s, lado=1); segmento(L, (.545, .602), (.405, .566), .032, .022, c, .084, sombra=s, lado=-1, ponta=(.8, .3))
    manga(L, (.440, .565), (.520, .592), .052, vm, .082, 3, vm2, '#e9b944', 1.1)
    L.ouro(mo.poe([(-.010, -.025), (.010, -.025), (.010, .025), (-.010, .025)], .428, .574, .20), .092, .0026, tomba=0, red=.005, omb=.008); punho_(L, .382, .564, .068, 'morena', -.05, z=.094)
    return pronta(T)


def touro_cara(L, z=0.):
    """The head of the Bull of Heaven, looking to +x, one unit from the nape to the nose: horns of shell tipped with gold, a brow of curls, a breath in the nostril."""
    a, a2, cl = '#2f5fb4', '#0c1c4c', '#a9c0e6'; L.z0 += z
    def chifre(P, w, dz):
        q = ab(P, 11); L.peca(mo.fita(q, lambda u: w * (1 - u ** 1.7) ** .7 + .012, (0, 1)), CONCHA, dz, 'concha', .0044, tomba=0, red=.012, omb=.022)
        L.ouro(mo.fita(q[-14:], lambda u: w * .46 * (1 - u ** 1.7) ** .7 + .010, (0, 1)), dz + .003, .003, tomba=0, red=.007, omb=.010)
        [L.risca(ab([q[j] + [-.06, .05], q[j] + [.0, .0], q[j] + [.06, .06]], 4), [.004, .018, .004], '#8a7a60', .6) for j in range(3, 16, 3)]
    chifre([(.24, .30), (.34, .52), (.56, .66), (.80, .62), (.96, .44)], .17, -.004)
    L.peca(cv([(-.02, .14), (-.20, .26), (-.42, .24), (-.52, .12), (-.32, .06), (-.10, .02)], 7), a, .002, 'pedra', .0038, tomba=0, red=.009, omb=.02)
    L.peca(cv([(-.10, .14), (-.26, .20), (-.42, .17), (-.28, .10)], 6), '#c8583a', .004, 'pedra', .002, tomba=0, red=.006)
    f = cv([(-.10, -.02), (-.06, .22), (.10, .36), (.30, .36), (.46, .27), (.64, .18), (.84, .10), (1.00, .02), (1.06, -.12), (1.00, -.26), (.84, -.32), (.64, -.27), (.46, -.27), (.28, -.36), (.10, -.38), (-.04, -.24)], 8)
    L.peca(f, a, .008, 'pedra', .0046, tomba=0, red=.016, omb=.05)
    with L.dentro(f):
        L.sombra(cv([(-.1, -.1), (.2, -.22), (.5, -.2), (.7, -.24), (.6, -.45), (-.1, -.45)], 6), a2, .8, .05); L.sombra(bola(.36, .10, .16, .10), a2, .55, .05)
        M = cv([(.74, .20), (.80, .02), (.76, -.14), (.80, -.38), (1.1, -.3), (1.12, .05)], 7); L.mancha(M, cl); L.sombra(cv([(.80, -.18), (.95, -.24), (1.06, -.16), (1.0, -.36), (.8, -.36)], 5), a2, .6, .03)
        [L.risca(ab([(.60 + .045 * i, .165 - .015 * i), (.63 + .045 * i, .08 - .01 * i), (.61 + .045 * i, .0)], 5), [.004, .014, .004], a2, .7) for i in range(3)]
    L.incha(bola(.28, -.12, .20, .15), .010, .05); L.incha(mo.fita(ab([(.40, .20), (.60, .12), (.80, .04)], 5), .09), .009, .03); L.incha(bola(.96, -.07, .10, .11), .010, .03)
    N = cv([(.905, -.02), (.96, .035), (1.03, -.01), (1.02, -.085), (.95, -.095)], 6); L.peca(N, mix(cl, a2, .25), .024, 'pedra', .0030, tomba=0, red=.008, omb=.014)
    L.forma(cv([(.935, -.02), (.975, .010), (1.01, -.02), (1.0, -.065), (.955, -.07)], 5), '#160a14', .028, 0, .004)
    L.risca(ab([(1.045, -.175), (.95, -.185), (.84, -.180), (.72, -.215), (.62, -.262)], 7), [.010, .024, .024, .022, .006], BREU, .9); L.risca(ab([(.66, -.15), (.61, -.20), (.59, -.26)], 4), [.004, .012, .004], a2, .6)
    O = cv([(.305, .070), (.36, .135), (.45, .145), (.535, .085), (.46, .045), (.37, .040)], 6); L.sombra(bola(.42, .09, .16, .09), a2, .5, .03); L.forma(O, '#f6e6c4', .026, .004, .012, linha=(.004, BETUME))
    with L.dentro(O): L.forma(bola(.435, .090, .052), ('#ffb03a', '#c8321a', (.42, .10), .05), .0265, .002, .008); L.mancha(bola(.445, .090, .026, .030), BREU); L.mancha(bola(.425, .110, .012), '#fffdf0')
    L.peca(cv([(.24, .15), (.33, .165), (.46, .140), (.575, .062), (.615, .115), (.50, .225), (.32, .250), (.22, .20)], 6), mix(a, cl, .25), .027, 'pedra', .0034, tomba=0, red=.009, omb=.018)
    for j, (n, y0, x0) in enumerate(((4, .20, .02), (4, .29, .04), (3, .38, .10))): [cacho(L, x0 + .090 * i, y0 + .03 * sin(i), .058, ('#1c3a80', '#24489a')[i % 2], 1 if i % 2 else -1, .030 + .001 * j, i, cl) for i in range(n)]
    chifre([(.10, .30), (.14, .58), (.34, .80), (.62, .82), (.84, .66)], .20, .034); L.ouro(mo.poe([(-.11, -.045), (.11, -.045), (.11, .045), (-.11, .045)], .105, .36, .06), .044, .003, tomba=0, red=.007)


def touroceu():
    """The Bull comes down out of the evening, one hoof already on the wall; it snorts, and the ground before the gate opens."""
    T = Mesa(BETUME, 44); L = T.em(0, 0, 1); r = T.rng; a, a2, cl = '#2f5fb4', '#0c1c4c', '#a9c0e6'; estr = lambda x, y, k, n=8, m=CORNAL: roseta_e(L, x, y, k, n, m)
    faixas(T, .10, .92, .038, lambda x, y, r: mix(mix('#f0a03a', '#c23a22', float(np.clip((y - .22) / .26 + r.normal(0, .08), 0, 1))), '#4a163a', float(np.clip((y - .46) / .40 + r.normal(0, .08), 0, 1))), (.08, .18), seed=6,
            onda=lambda x, y: .012 * np.sin(x * 7 + y * 9))
    for x, y, k in ((.070, .700, .022), (.170, .860, .026), (.300, .880, .016), (.050, .560, .015), (.755, .260, .014)): estr(x, y, k, 8 if k > .015 else 4)
    # Uruk under it: the wall, its towers, lamps at the slits
    from classico_fim2 import predio
    for x0, x1, t, cr, se in ((.300, .375, .235, '#e0c79a', 1), (.375, .505, .190, '#cdb084', 2), (.745, .82, .245, '#e0c79a', 4), (.650, .750, .185, '#cdb084', 5)):
        predio(L, x0, x1, t, cr, .012 + .001 * (se % 2), ((x0 + x1) / 2, t - .075, .035), se)
    # the body, that is the night: the far leg folded, the back, the shoulder, its stars
    e = mix(a, a2, .5); perna_boi(L, [(.560, .480), (.480, .400), (.500, .315), (.455, .285)], [.120, .074, .046, .042], e, a2, .020, '#c79a4a', 'pedra')
    B = cv([(.330, .560), (.400, .700), (.520, .760), (.650, .780), (.84, .84), (.86, .40), (.740, .420), (.640, .385), (.540, .400), (.430, .450)], 9); L.peca(B, a, .024, 'lapis', .0046, tomba=0, red=.018, omb=.07)
    with L.dentro(B): L.sombra(cv([(.45, .46), (.60, .41), (.74, .44), (.9, .42), (.9, .3), (.4, .34)], 6), a2, .85, .03); L.sombra(cv([(.42, .70), (.55, .755), (.70, .78), (.9, .84), (.9, .9), (.4, .9)], 6), cl, .4, .02)
    L.incha(cv([(.52, .70), (.62, .70), (.66, .58), (.60, .45), (.52, .46), (.49, .58)], 7), .016, .035)
    P_ = [(.700, .725), (.775, .690), (.745, .600), (.780, .520), (.700, .500)]; L.risca(P_, .0028, FOLHA_OURO, .3); [estr(x, y, .017 + .006 * (i % 2), 8) for i, (x, y) in enumerate(P_)]
    # the leg that has come down on the wall; the bricks that jump
    perna_boi(L, [(.600, .560), (.625, .420), (.585, .315), (.598, .205)], [.175, .100, .058, .060], a, a2, .030, FOLHA_OURO, 'pedra'); estr(.600, .555, .034)
    predio(L, .500, .555, .160, '#cdb084', .040, None, 7); predio(L, .640, .690, .150, '#cdb084', .040, None, 8)
    for x, y, g, k in ((.530, .205, .4, .026), (.660, .215, -.5, .028), (.505, .250, 1.1, .020), (.685, .262, .8, .020), (.545, .160, -.2, .030), (.640, .172, .3, .026), (.715, .215, .2, .018)):
        L.peca(mo.poe([(-k, -k * .5), (k, -k * .5), (k, k * .5), (-k, k * .5)], x, y, g), ('#e0c79a', '#b98a5a')[int(x * 1000) % 2], .050, 'barro', .0030, tomba=.06, red=.006, omb=.010)
    # the pit before the gate; the people who run, small
    faixas(T, -.02, .105, .036, lambda x, y, r: mix('#b0683a', '#7a4226', r.random()), (.08, .16), .030, seed=4)
    V = np.array([(.015, .100), (.060, .078), (.050, .050), (.110, .045), (.130, .015), (.190, .030), (.260, .005), (.300, .040), (.350, .050), (.335, .085), (.385, .108), (.300, .118), (.240, .108), (.150, .122), (.080, .112)])
    L.peca(V, '#120709', .034, 'pedra', .0046, tomba=0, red=.002)
    with L.dentro(V): L.sombra(bola(.20, .04, .13, .03), '#e2461a', .8, .02)
    for P in ([(.385, .100), (.44, .080), (.47, .090), (.53, .060)], [(.330, .045), (.40, .040), (.43, .015)], [(.02, .09), (-.02, .07)]): L.risca(P, [.007, .005, .001], '#120709', .9)
    for x, y, g, k in ((.085, .135, .6, .020), (.250, .140, -.4, .022), (.165, .165, .2, .015), (.315, .150, 1., .016)):
        L.peca(mo.poe([(-k, -k * .5), (k, -k * .5), (k, k * .5), (-k, k * .5)], x, y, g), '#b0683a', .040, 'barro', .0030, tomba=.06, red=.006, omb=.010)
    # the beard, squared like a lyre's; the collar; the head
    for i in range(8):
        x = .330 + .020 * i
        L.peca(mo.fita(ab([(x + .020, .470), (x + .008, .400), (x - .010 + .002 * i, .335 + .004 * i)], 7), [.022, .027, .024]), ('#1c3a80', '#24489a')[i % 2], .044 + .0004 * i, 'lapis', .0030, tomba=0, red=.007, omb=.012)
        cacho(L, x - .013 + .002 * i, .322 + .004 * i, .0165, '#2f62ae', 1 if i % 2 else -1, .050, i, cl)
    K = ab([(.455, .700), (.525, .620), (.545, .520), (.505, .430)], 9); L.peca(mo.fita(K, .044), CORNAL, .046, 'pedra', .0040, tomba=0, red=.009, omb=.02); contas_(L, desloca(K, .0), .012, (FOLHA_OURO, CONCHA, LAPIS), .050)
    [L.ouro(mo.fita(desloca(K, d), .008), .050, .0024, tomba=0, red=.004) for d in (-.024, .024)]
    H = L.em(.500, .560, .400, .46, True); H.z0 = .048; H.f = .85; touro_cara(H); n = H.p([(.99, -.045)])[0]
    # the breath: one cone, from the nostril into the pit
    cone = cv([n + [.012, .004], n + [-.030, -.030], (.075, .235), (.045, .130), (.150, .105), (.290, .112), (.235, .215), n + [.018, -.030]], 8); L.sombra(cone, '#fff0d8', .55, .02)
    for i, (x, y, R, s_) in enumerate(((.075, .150, .030, 1), (.265, .145, .030, -1), (.140, .135, .026, 1), (.205, .140, .026, -1), (.100, .215, .022, 1), (.215, .215, .022, -1))):
        b = np.array([x, y]) + [s_ * R * -.0, R]; q = np.vstack([ab([n, n * .5 + b * .5 + [-.012 * s_, .0], b + [s_ * R * .8, .010]], 9)[:-1], mo.espiral(x, y, R, R * .18, pi / 2, 1.3 * s_, 40)])
        L.peca(mo.fita(q, [.006, .017, .024, .022, .015, .008]), ('#fff6e6', '#f2dcc0')[i % 2], .078 - .0008 * i, 'concha', .0034, tomba=0, red=.007, omb=.012)
    return pronta(T)


def roseta_e(L, x, y, k, n=8, m=CORNAL):
    """A star of gold with its stone."""
    L.ouro([(x + cos(i * pi / n + pi / 2) * k * (1 if i % 2 == 0 else .42), y + sin(i * pi / n + pi / 2) * k * (1 if i % 2 == 0 else .42)) for i in range(2 * n)], .034, .0028, tomba=0, red=.005, omb=.008)
    if k > .015: L.peca(bola(x, y, k * .26), m, .038, 'pedra', .0020, tomba=0, red=.004)


FAZ = dict(pazuzu=pazuzu, lamassu=lamassu, escorpiao=escorpiao, touroceu=touroceu)
if __name__ == '__main__': banca('classico', FAZ)
