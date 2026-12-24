# classico_fim3: four pictures of classico_a set on the finisher's bench — Gilgamesh with the lion alive in his arm, Nanna leaning in the boat that is
# the moon, Ereshkigal in the seventh gate, Utnapishtim at the window of the ark — with the faces, the beards and the hands of the whole set.
from classico_a import *
from classico_a import PEDRAS
import classico_fim_corpo as FC
from classico_fim_corpo import (Mesa, PELE as PELES, rosto, barba_, busto, coroa, contas_, cacho, tecido, manga, segmento, braco_dobrado, braco_nu, punho_, dedos_em,
                                costa_mao, mao_, leao_perfil, pata, PELO, velo, trama, rumo, bainha, losangos, _anel)

OURO_F, pronta = FC.FOLHA_OURO, FC.pronta


PELES['cinza'] = ('#d6cfc6', '#7d7896', '#9a7480')
PELES['velho'] = ('#b98560', '#744526', '#a8553a')


def nova_emb(seed=1): return Mesa(BETUME, seed)


def gilgamesh():
    T = nova_emb(seed=11); O = T.em(0, 0, 1); sx, sy = .40, .62; PELE = '#b87a4c'; PEDRAS[PELE] = 'pele'
    campo(T, lambda x, y, r: tons(LAPIS, LAPIS2, LAPIS4)(x, y, r) if hypot(x - sx, y - sy) > .30 else None, .026, ('aro', sx, sy))
    # the sun behind his head: rays in turn of gold and carnelian, a rim of beads
    for i in range(32):
        a = 2 * pi * (i + .5) / 32; q = lambda t, r: (sx + cos(t) * r, sy + sin(t) * r); R = .385 if i % 2 else .345
        O.pc([q(a - .092, .20), q(a - .060, .30), q(a, R), q(a + .060, .30), q(a + .092, .20)], OURO_ if i % 2 else CORN2, .004 if i % 2 else .003, red=.004, omb=.014)
    O.pc(bola(sx, sy, .245, n=80), OURO_, .005, red=.003); contas(O, bola(sx, sy, .232, n=60), .0085, 44, (CORN, CONCHA), .007); O.pc(bola(sx, sy, .215, n=80), OURO_, .006, red=.006, omb=.05, tom=.05)
    for i in range(48): a = 2 * pi * i / 48; O.gr([(sx + cos(a) * .125, sy + sin(a) * .125), (sx + cos(a) * .200, sy + sin(a) * .200)], [.0006, .0022], '#7a5420', .8)
    # the wall of Uruk
    for a, b, y, n, s in ((-.04, .30, .30, 4, 1), (.52, .84, .30, 4, 2)):
        tijolos(T, [(a, -.02)] + ameias(a, b, y, n, h=.045) + [(b, -.02)], (TERRA, '#b4703f', '#8a4a2c'), .027, .004, s); barra(O, [(a, y - .045), (b, y - .045)], .034, 14, (LAPIS3, CONCHA), .008, 'losango')
    for a, b, s in ((.0, .125, 3), (.695, .83, 4)):
        tijolos(T, [(a, -.02)] + ameias(a, b, .40, 2, h=.05) + [(b, -.02)], ('#c07a45', TERRA, '#a55a35'), .027, .007, s); barra(O, [(a, .352), (b, .352)], .034, 6, (LAPIS3, CONCHA), .011, 'losango')
    # the kilt of tufts, the tunic, the belt
    fiadas(O, [(.235, .235), (.215, .10), (.19, -.06)], [(.590, .235), (.620, .10), (.64, -.06)], 5, 8, 'tufo', lambda i, j: CONCHA if (i + j) % 3 else CONCHA2, .009, .10)
    tun = cv([(.33, .575), (.26, .565), (.185, .520), (.190, .42), (.232, .32), (.240, .21), (.42, .195), (.585, .21), (.592, .32), (.625, .42), (.625, .52), (.55, .565), (.47, .575), (.40, .555)], 8)
    O.pc(tun, LAPIS, .010, red=.010, omb=.05, vol=.55, larg=.035, til=.2)
    with T.dentro(tun):
        for i in range(8):
            for j in range(9):
                x, y = .20 + j * .055 + .0275 * (i % 2), .53 - i * .044; O.pc(bola(x, y, .0075, n=10), OURO_, .0135, fio=.0014, red=.003)
                [O.pc(bola(x + cos(a) * .0145, y + sin(a) * .0145, .0042, n=7), CONCHA, .013, fio=0, red=.002) for a in np.linspace(0, 6.28, 7)[:-1]]
    barra(O, ab([(.300, .570), (.335, .545), (.40, .532), (.47, .545), (.505, .570)], 6), .034, 13, (CORN, OURO_, LAPIS3), .015); barra(O, ab([(.236, .225), (.41, .208), (.590, .225)], 8), .048, 15, (CORN, CONCHA, LAPIS3), .015)
    # the far arm, that comes round the lion; the sword of the kings, straight and then one curve
    c, sc, sg = PELES['mel']; lam = np.vstack([ab([(.098, .470), (.084, .545), (.078, .585)], 6)[:-1], ab([(.078, .585), (.030, .625), (.030, .690), (.082, .745)], 12)])
    O.ouro(mo.fita(lam, lambda u: .016 + .030 * sin(pi * min(1, max(0, u - .22) * 1.30)) ** .8, (0, 1)), .020, tomba=0, red=.007, omb=.012); O.gr(lam[3:-5], .0016, alfa=.7)
    O.peca(mo.fita([(.112, .385), (.100, .465)], .019), EBANO, .022, 'pedra', .003, tomba=0); O.ouro(mo.fita([(.078, .464), (.122, .472)], .014), .024, tomba=0, red=.004)
    braco_dobrado(O, (.225, .505), (.120, .330), (.112, .400), (.064, .047, .034), 'mel', .026, LAPIS, '#0b1a48', '#c8452a', -1, mat='lapis'); punho_(O, .107, .425, .082, 'mel', .17, True, z=.044); bracelete(O, (.115, .372), 1.68, .038, .016, z=.040)
    # the lion, alive, hung in the crook of his arm: its long back, the legs loose, the tail
    P_, P2, P3 = PELO['filhote']; PEDRAS[P_] = PEDRAS[P2] = 'pele'; esc = mix(P_, P2, .45)
    rabo = ab([(.500, .160), (.430, .120), (.360, .150), (.335, .215), (.360, .250)], 12); O.peca(mo.fita(rabo, [.030, .026, .022, .020]), esc, .024, 'pedra', .0034, tomba=0, red=.007, omb=.014)
    for i in range(6): O.peca(mo.poe(cv([(0, -.011), (.032, -.018), (.074, .004), (.032, .016), (0, .011)], 5), .358, .244, 1.0 - i * .32), ('#6d2a16', '#a8481f')[i % 2], .025 + .0004 * i, 'pedra', .0024, tomba=0, red=.005, omb=.010)
    def perna(Q, w, cr, z, g, k): O.peca(mo.fita(ab(Q, 9), w), cr, z, 'pedra', .0038, tomba=0, red=.010, omb=.025); pata(O, *Q[-1], k, g, 'filhote', z + .001)
    perna([(.590, .200), (.640, .150), (.625, .110), (.650, .075)], [.090, .062, .040, .036], esc, .025, -.35, .066)
    B = cv([(.400, .430), (.405, .340), (.420, .250), (.430, .180), (.480, .125), (.560, .120), (.612, .165), (.618, .250), (.612, .340), (.640, .430), (.560, .500), (.460, .500)], 8); O.peca(B, P_, .027, 'pedra', .0042, tomba=0, red=.014, omb=.05)
    with O.dentro(B):
        O.sombra(cv([(.40, .44), (.42, .30), (.43, .18), (.46, .12), (.38, .10), (.36, .44)], 6), P2, .85, .018); O.sombra(cv([(.555, .36), (.60, .34), (.60, .20), (.56, .15), (.53, .20), (.535, .30)], 6), P3, .95, .016)
        for j in range(5):
            for i in range(6): x, y = .428 + .018 * i + .009 * (j % 2), .290 - .026 * j; O.gr(ab([(x, y), (x + .003, y - .010), (x - .001, y - .019)], 4), [.0004, .0022, .0004], P2, .5)
        [O.gr(ab([(.545, .315 - .030 * i), (.570, .305 - .030 * i), (.598, .312 - .030 * i)], 5), [.0004, .0022, .0004], P2, .5) for i in range(5)]
    C = cv([(.420, .205), (.455, .245), (.515, .240), (.555, .185), (.548, .130), (.510, .095), (.455, .105), (.420, .150)], 8); O.peca(C, P_, .032, 'pedra', .0038, tomba=0, red=.012, omb=.04)
    with O.dentro(C): O.sombra(cv([(.54, .20), (.57, .14), (.52, .08), (.48, .12)], 5), P2, .7, .014); O.gr(ab([(.440, .215), (.490, .222), (.530, .180)], 6), [.0006, .003, .0006], P2, .5)
    perna([(.520, .150), (.560, .125), (.535, .090), (.555, .060)], [.070, .050, .036, .034], P_, .033, -.30, .072)
    # his arm round its ribs, under the forelegs, the fingers deep in the fur
    segmento(O, (.705, .340), (.590, .252), .050, .034, c, .038, sombra=sc, lado=-1, ponta=(.95, .3)); manga(O, (.590, .520), (.692, .378), .064, LAPIS, .040, 3, '#0b1a48', '#c8452a', 1.1, 'lapis')
    bracelete(O, (.612, .270), .62, .040, .018, z=.046); mao(O, .582, .245, 3.45, .135, 'segura', c, .046, vira=True, vol=.10)
    perna([(.500, .400), (.560, .330), (.620, .305), (.655, .205)], [.070, .058, .046, .038], P_, .054, -1.10, .080); perna([(.430, .405), (.395, .365), (.345, .372), (.300, .345)], [.066, .054, .042, .036], P_, .050, -2.85, .078)
    leao_perfil(O.em(.425, .418, .250, .08), z=.058, tom='filhote', ruge=.0, olhar=(.2, .1))
    # the head: the king looks down at what he holds
    O.peca(cv([(.325, .645), (.320, .580), (.285, .555), (.385, .520), (.475, .560), (.455, .585), (.455, .645)], 6), c, .020, 'concha', .0032, tomba=0, red=.007, omb=.03); L = busto(O, .390, .700, .226, 'mel', -.03, False, .022); L.f = .75
    L.peca(cv([(-.05, .5), (-.40, .42), (-.52, .10), (-.56, -.30), (-.50, -.62), (-.30, -.70), (-.2, -.3), (.3, .0), (.36, .3)], 8), '#1c120e', -.002, 'pedra', .0036, tomba=0, red=.007, omb=.02)
    for i in range(7): y = .06 - .115 * i; cacho(L, -.44 + .02 * (i % 2), y, .066, '#2a1a13', 1, .006, i, '#8a6238'); cacho(L, -.34 + .02 * (i % 2), y - .05, .060, '#2a1a13', -1, .008, i, '#8a6238')
    rosto(L, 'mel', 1.0, (.35, -.55), .60, .60, (.004, .010, .010, .004), 'meio', .22, 1.06, 1.15, '#4a2a14', .98, '#1c120e', None, .046); barba_(L, '#2a1a13', -1.02, 4, .058, .020, 1.0, '#a87a44')
    zl = L.z0; L.z0 += .024; L.peca(np.vstack([ab([(-.42, .24), (-.10, .38), (.16, .39), (.40, .28)], 8), ab([(.40, .52), (.30, .66), (-.04, .72), (-.36, .60), (-.44, .46)], 8)]), '#c23a22', .0, 'pedra', .0036, tomba=0, red=.010, omb=.04)
    q = ab([(-.44, .24), (-.12, .39), (.16, .40), (.41, .27)], 10); L.peca(mo.fita(q + [0, .085], .175, (0, 0)), CONCHA, .003, 'concha', .0034, tomba=0, red=.006, omb=.014)
    for i in range(8): u = q[int((i + .5) / 8 * len(q))]; FC.roseta_(T, *L.p([(u[0], u[1] + .085)])[0], .0145, 6, OURO_F, L.z0 + .012, LAPIS if i % 2 else FC.CORNAL, fio=.0014)
    [L.ouro(mo.fita(q + [0, d], .034, (0, 0)), .007, .0026, tomba=0, red=.004, omb=.006) for d in (.0, .175)]; L.z0 = zl
    return pronta(T)


def ereshkigal():
    T = nova_emb(seed=61); O = T.em(0, 0, 1); PE = '#d3cdbd'; PEDRAS[PE] = 'nacar'; cx = .40; LEAO = '#33487a'; PEDRAS[LEAO] = 'lapis'
    campo(T, lambda x, y, r: None if y < .5 or hypot(x - cx, y - .5) < .42 else tons(LAPIS4, ARDOSIA2)(x, y, r), .027, ('aro', cx, .5))
    # seven gates, one inside the other, each darker than the last
    r = np.random.default_rng(4); TOM = ['#4f86d8', '#3468c4', '#2450a4', '#1a3d86', '#122c66', '#0c1f49', '#07122e']
    for c in TOM: PEDRAS[c] = 'lapis'
    for k in range(7):
        w, h = .455 - .046 * k, .955 - .052 * k; w2, h2 = w - .040, h - .040; P = lambda s, a, b: (cx + s * a, b)
        def anel_(a, h_, t):                                          # (a point of the arch: up one side, round, down the other)
            reto = h_ - a; L_ = 2 * reto + pi * a; q = t * L_; return (cx - a, q) if q < reto else (cx + a, L_ - q) if q > L_ - reto else (cx - a * cos((q - reto) / a), reto + a * sin((q - reto) / a))
        m = int(60 - 5 * k)
        for i in range(m):
            t0, t1 = i / m, (i + 1) / m; q = np.array([anel_(w, h, t0), anel_(w, h, t1), anel_(w2, h2, t1), anel_(w2, h2, t0)]); c = q.mean(0)
            T.forma(c + (q - c) * .90, mix(TOM[k], TOM[min(6, k + 1)], .5 * r.random()), .012 - .0016 * k, .0024, .007, tom=r.normal(0, .10))
        O.pc(mo.fita(np.array([anel_(w2 - .003, h2 - .003, t) for t in np.linspace(0, 1, 80)]), .0075), OURO_, .0125 - .0016 * k, red=.003, fio=.0018)
        [O.pc(bola(*anel_(w - .02, h - .02, t), .0095, n=12), CORN if k % 2 else TURQ_, .0145 - .0016 * k, red=.004, fio=.002) for t in ((.5,) if k > 3 else (.36, .5, .64))]
    # the throne
    enc = np.vstack([[(.235, .10), (.235, .50)], mo.curva([(.235, .50), (.265, .585), (.33, .600), (.40, .605), (.47, .600), (.535, .585), (.565, .50)], 6), [(.565, .50), (.565, .10)]])
    O.pc(enc, OURO_, .004, red=.004); O.pc((enc - [cx, .3]) * [.90, .95] + [cx, .3], CORN3, .005, red=.003)
    for s in (1, -1):
        O.pc(caixa(cx + s * .185 - .02, .10, cx + s * .185 + .02, .585), LAPIS2, .007, red=.006, omb=.016, vol=.4)
        [O.pc(caixa(cx + s * .185 - .025, y, cx + s * .185 + .025, y + .016), OURO_, .009, red=.004) for y in (.17, .30, .43, .565)]
        coruja(O.em(cx + s * .200, .580, .170, 0, s < 0), ARDOSIA, .013)
    O.pc([(.04, .055), (.76, .055), (.80, -.03), (.0, -.03)], ARDOSIA2, .010, red=.004); barra(O, [(.045, .040), (.755, .040)], .034, 30, (OURO_, LAPIS3, CORN), .013, 'losango')
    # the robe of feathers of those who live below
    PN = (LAPIS2, ARDOSIA, '#24386e', MADREP); PEDRAS['#24386e'] = 'lapis'; O.pc(cv([(.30, .36), (.235, .30), (.215, .18), (.165, .035), (.40, .02), (.635, .035), (.585, .18), (.565, .30), (.50, .36)], 6), LAPIS4, .013, fio=0)
    fiadas(O, [(.290, .345), (.238, .285), (.215, .18), (.170, .060)], [(.510, .345), (.562, .285), (.585, .18), (.630, .060)], 7, lambda i: 9, 'pena', lambda i, j: PN[3] if i % 3 == 2 else PN[(i + j) % 3], .014, .06, red=.0035, vol=.3, larg=.007)
    [O.modela(bola(cx + s * .085, .300, .060, .050), .0080, .045) for s in (1, -1)]
    # the breast, the belt, a mantle of small scales
    tor = cv([(.355, .560), (.290, .545), (.252, .500), (.278, .42), (.300, .335), (.40, .318), (.50, .335), (.522, .42), (.548, .500), (.510, .545), (.445, .560)], 7); pano(O, tor, LAPIS2, .018, larg=.022)
    with T.dentro(tor): fiadas(O, [(.25, .56), (.25, .33)], [(.55, .56), (.55, .33)], 9, 12, 'escama', lambda i, j: (LAPIS, LAPIS3, '#24386e')[(i + 2 * j) % 3], .021, fio=.0016, dz=.0002)
    [O.modela(bola(cx + s * .055, .448, .038), .0055, .022) for s in (1, -1)]; barra(O, ab([(.292, .345), (.40, .326), (.508, .345)], 8), .038, 13, (CORN, MADREP, TURQ_), .0245)
    # the lions of the arms of the throne
    for s in (1, -1):
        q = O.em(cx + s * .275, .02, 1, 0, s < 0)
        q.pc(cv([(-.075, .20), (-.02, .26), (.045, .20), (.060, .10), (.055, .02), (-.07, .02), (-.095, .10)], 6), LEAO, .016, red=.009, omb=.03, vol=.4)
        [q.gr(ab([(.02 - .02 * i, .13), (.022 - .02 * i, .05)], 3), [.0004, .0018], OURO_) for i in range(2)]; pata_leao(q, .045, .022, 0, .070, LEAO, .018)
        pata_leao(q, -.015, .020, 0, .070, LEAO, .020)
        C = q.em(-.050, .225, .155, .05); juba(C, .05, .05, (.22, .54, .80, .98), .7, 5.4, 15, ('#24386e', LAPIS3, MADREP, '#24386e', LAPIS3, LAPIS2, OURO_), .019); leao_cara(C, LEAO, .026, boca=.7)
    # she leans on the beast of her right hand; one finger of the other is up: silence
    c, sc, sg = PELES['cinza']; lp, lp2 = '#2a4f9c', '#0a1536'
    braco_dobrado(O, (.500, .515), (.612, .405), (.612, .312), (.052, .037, .025), 'cinza', .030, lp, lp2, '#e9c26a', 1, mat='lapis'); bracelete(O, (.612, .330), -1.55, .027, .012, z=.046)
    mao(O, .612, .312, -1.45, .100, 'segura', c, .048, vira=True, vol=.10)
    braco_dobrado(O, (.298, .515), (.140, .385), (.118, .485), (.052, .037, .025), 'cinza', .030, lp, lp2, '#e9c26a', -1, mat='lapis'); bracelete(O, (.121, .468), 1.75, .027, .012, z=.046)
    PO = O.em(.112, .528, .080, .10); f_ = lambda P, w, z: PO.peca(mo.fita(ab(P, 7), w), c, z, 'concha', .0026, tomba=0, red=.006, omb=.010)
    f_([(-.25, .30), (-.28, .80), (-.25, 1.35)], [.27, .25, .20], .046); PO.peca(cv([(-.42, .30), (.30, .34), (.46, .0), (.34, -.50), (-.26, -.52), (-.46, -.1)], 6), c, .048, 'concha', .0030, tomba=0, red=.007, omb=.02)
    [f_([(-.02 + .20 * i, .36), (.0 + .20 * i, .10), (-.05 + .18 * i, -.12)], [.24, .25, .20], .050 - .0006 * i) for i in range(3)]; f_([(-.36, -.20), (-.14, .02), (.16, .02)], [.24, .25, .19], .053)
    PO.peca(bola(-.252, 1.30, .070, .085), '#3a2a44', .049, 'pedra', .0014, tomba=0, red=.003); PO.gr(ab([(-.37, .82), (-.27, .79), (-.17, .82)], 4), .0016, sc, .4)
    # the neck, her necklaces; her face turned a little from the one who comes in; the crown of bone and gold
    O.peca(cv([(cx - .038, .640), (cx - .040, .590), (cx - .085, .565), (cx, .520), (cx + .085, .565), (cx + .042, .590), (cx + .040, .640)], 6), c, .030, 'concha', .0032, tomba=0, red=.007, omb=.03)
    O.sombra(bola(cx, .605, .045, .020), sc, .8, .012)
    [contas_(O, ab([(cx - .062 - .010 * i, .572 - .008 * i), (cx, .532 - .020 * i), (cx + .062 + .010 * i, .572 - .008 * i)], 8), .0072, cr, .034 + .001 * i) for i, cr in enumerate(((CONCHA, FC.CORNAL), (OURO_F, LAPIS3), (CONCHA, TURQ_)))]
    L = busto(O, cx, .678, .188, 'cinza', .0, False, .032); L.f = .72; cab = '#141019'
    L.peca(cv([(-.02, .56), (-.38, .48), (-.50, .10), (-.52, -.35), (-.46, -.70), (-.24, -.74), (-.24, -.3), (.24, -.25), (.30, -.72), (.46, -.70), (.46, -.30), (.42, .1), (.34, .45)], 8), cab, -.003, 'pedra', .004, tomba=0, red=.008, omb=.03)
    for x0, x1 in ((-.37, -.42), (-.29, -.30), (.355, .38)):
        P = ab([(x0, .10), (x1, -.20), (x1 + .02, -.70)], 14); trama(L, P, [.085, .095, .060], cab, '#8f86a8', .010); L.ouro(mo.poe([(-.05, -.02), (.05, -.02), (.05, .02), (-.05, .02)], *P[-4], 0), .016, .002, tomba=0)
    rosto(L, 'cinza', .97, (.30, -.10), .62, .62, (-.004, .0, .0, -.004), 'meio', .0, .95, .9, '#c9962a', .94, cab, '#7a2438', .036)
    L.peca(np.vstack([ab([(.355, .13), (.27, .29), (.11, .36), (-.08, .33), (-.25, .20), (-.32, .0)], 8), ab([(-.46, .0), (-.42, .34), (-.14, .54), (.16, .54), (.36, .42), (.41, .22)], 8)]), cab, .018, 'pedra', .0036, tomba=0, red=.007, omb=.02)
    coroa(L, '#24386e', 4, .100); K = L.em(-.0, .885, .20); K.peca(bola(0, .15, .34), CONCHA, .034, 'concha', .003, tomba=0, red=.008); K.peca(bola(0, .15, .17), FC.CORNAL, .040, 'pedra', .002, tomba=0, red=.006)
    return pronta(T)


def nanna():
    T = nova_emb(seed=71); O = T.em(0, 0, 1); PE = '#c08c5e'; PEDRAS[PE] = 'pele'; cx, cy, R0 = .405, .575, .350; N1, N2 = '#1a3270', '#0f2152'; PEDRAS[N1] = PEDRAS[N2] = 'lapis'
    disco = lambda x, y: hypot(x - cx, y - cy) < R0
    campo(T, lambda x, y, r: None if hypot(x - cx, y - cy) < R0 - .02 else tons(N1, N2, LAPIS4)(x, y, r), .026, ('aro', cx, cy))
    campo(T, lambda x, y, r: tons('#5f86bd', LAPIS3, '#7ea2cc')(x, y, r) if disco(x, y) else None, .024, ('aro', cx, cy), z=.002, mat='lapis', seed=9)
    r = np.random.default_rng(8)
    for x, y, q in ((.040, .660, .030), (.735, .715, .034), (.772, .590, .018), (.030, .530, .018), (.050, .330, .028), (.125, .280, .020), (.770, .420, .022), (.735, .320, .030), (.185, .235, .016), (.100, .640, .015),
        (.150, .725, .020), (.205, .815, .016), (.545, .835, .022), (.640, .745, .018), (.700, .640, .020), (.560, .640, .014), (.115, .560, .018)):
        estrela(O, x, y, q, 8 if q > .019 else 4, OURO_ if int(x * 1000) % 3 else NACAR, CORN if q > .025 else None, .006, .38, x * 9)
    # the city that sleeps: the ziggurat, the roofs
    ZC = ('#7484b8', '#8794c2', '#6273a8')
    for i in range(4):
        w, y = .200 - .042 * i, .050 + .058 * i
        tijolos(T, [(.60 - w, y - .06), (.60 + w, y - .06), (.60 + w - .012, y + .055), (.60 - w + .012, y + .055)], ZC, .018, .006 + .0012 * i, i, 2.0)
        O.pc(caixa(.60 - w + .004, y + .050, .60 + w - .004, y + .060), '#8d9cc4', .009 + .0012 * i, fio=.0018, mat='pedra')
    O.pc(caixa(.565, .272, .635, .325), LAPIS3, .0115, red=.004); O.pc(np.vstack([[(.588, .272), (.612, .272), (.612, .295)], [(.600, .308), (.588, .295)]]), OURO_, .013, red=.003)
    O.pc([(.575, -.02), (.625, -.02), (.610, .272), (.590, .272)], '#8d9cc4', .0112, mat='pedra')
    [O.gr([(.578 + .0011 * i, .01 + .020 * i), (.622 - .0011 * i, .01 + .020 * i)], .0015) for i in range(13)]
    casinhas(T, -.04, .50, .055, 7, 3, ('#46548a', '#5a4f7c', '#34427a'), .012, alto=(.05, .13)); casinhas(T, -.03, .84, -.02, 9, 5, ('#6b5f8c', '#4c5d95', '#7d6a8e'), .015, alto=(.045, .085))
    # his load: stars heaped at the bow and the stern, behind the hull
    def pilha(pts): [estrela(O, x, y, q, 8, c, m, .010 + .0008 * i, .42, .3 * i) for i, (x, y, q, c, m) in enumerate(pts)]
    pilha([(.120, .505, .052, OURO_, CORN), (.215, .430, .058, NACAR, LAPIS), (.105, .460, .044, OURO_, TURQ_), (.160, .440, .062, OURO_, LAPIS), (.190, .515, .046, NACAR, CORN), (.235, .500, .038, OURO_, TURQ_)])
    pilha([(.690, .505, .050, OURO_, CORN), (.625, .430, .056, NACAR, LAPIS), (.665, .450, .050, OURO_, TURQ_), (.590, .405, .050, OURO_, CORN)])
    # the god of the blue beard: a robe of tufts under a mantle that falls from the shoulder
    c, sc, sg = PELES['mel']; tq, tq2 = '#2f9a92', '#0c3a40'
    O.peca(cv([(.360, .600), (.290, .575), (.250, .520), (.255, .30), (.560, .30), (.565, .510), (.520, .570), (.450, .600)], 7), CONCHA2, .013, 'concha', .004, tomba=0, red=.010, omb=.04)
    fiadas(O, [(.270, .55), (.262, .42), (.255, .32)], [(.550, .55), (.560, .42), (.560, .32)], 5, 9, 'tufo', lambda i, j: CONCHA if i % 2 else CONCHA2, .015, .05)
    tecido(O, cv([(.330, .600), (.270, .580), (.225, .525), (.210, .41), (.195, .31), (.390, .31), (.425, .42), (.500, .515), (.540, .565), (.490, .600)], 8), tq, .022, [(.31, .585), (.46, .59)],
            [(.215, .32), (.26, .32), (.30, .32), (.345, .32), (.385, .33)], tq2, .014, .005, .014, .05)
    franja(O, ab([(.392, .312), (.428, .420), (.503, .513), (.548, .566)], 8), .026, 20, OURO_, .0245, .85, -.90)
    # the boat that is the moon: plates of nacre, ribs, a rail of gold
    q0 = lambda a: (cx + cos(a) * R0, cy + sin(a) * R0); a0, a1 = pi + .16, 2 * pi - .16; cc = np.array([cx, cy + .130]); r1 = hypot(q0(a0)[0] - cc[0], q0(a0)[1] - cc[1])
    b0, b1 = atan2(q0(a0)[1] - cc[1], q0(a0)[0] - cc[0]) + 2 * pi, atan2(q0(a1)[1] - cc[1], q0(a1)[0] - cc[0]) + 2 * pi; q1 = lambda b: (cc[0] + cos(b) * r1, cc[1] + sin(b) * r1)
    m = 13
    fora = np.array([q0(a) for a in np.linspace(a0, a1, 60)]); dentro_ = np.array([q1(b) for b in np.linspace(b0, b1, 60)]); O.pc(np.vstack([fora, dentro_[::-1]]), NACAR, .024, red=.004)
    F0, F1 = ao_longo(fora), ao_longo(dentro_)
    for i in range(m):
        u, v = i / m, (i + 1) / m
        for k in range(3):
            g = lambda t, s: F1(t) + (F0(t) - F1(t)) * s; s0, s1 = k / 3, (k + 1) / 3
            O.pc(np.vstack([[g(t, s0) for t in np.linspace(u, v, 5)], [g(t, s1) for t in np.linspace(v, u, 5)]]), (NACAR, CONCHA, MADREP)[(i + k) % 3], .0255 + .0008 * (1 - abs(k - 1)), red=.0045,
                omb=.014, fio=.0022, vol=.15)
    O.pc(mo.fita(dentro_, .0135), OURO_, .031, red=.004); O.pc(mo.fita(fora, .0095), OURO_, .0295, red=.004)
    [O.pc(bola(*(F1((i + .5) / 14) * .5 + F0((i + .5) / 14) * .5), .0105, n=14), LAPIS if i % 2 else CORN, .030, red=.004) for i in range(2, 12)]
    [estrela(O, *q0(a), .030, 8, OURO_, CORN, .031, .42) for a in (a0, a1)]
    # the pole he leans on, both hands closed round it
    va = ab([(.665, .870), (.592, .560), (.518, .235)], 8); O.peca(mo.fita(va, .0185), '#5a3420', .036, 'pedra', .0032, tomba=0, red=.006, omb=.010); g = rumo(va[-1], va[0]) - pi / 2
    [O.ouro(mo.poe([(-.012, -.009), (.012, -.009), (.012, .009), (-.012, .009)], *va[int(t * (len(va) - 1))], g), .0385, .0022, tomba=0, red=.004, omb=.005) for t in (.02, .13, .24, .56, .80, .97)]
    p1, p2 = np.array([.614, .652]), np.array([.560, .420])
    braco_dobrado(O, (.518, .545), (.665, .478), p1 + [.018, -.030], (.056, .041, .027), 'mel', .040, tq, tq2, '#e9c26a', 1); punho_(O, *p1, .072, 'mel', g, z=.058); bracelete(O, (.638, .590), 1.95, .030, .013, z=.054)
    braco_dobrado(O, (.262, .535), (.330, .385), p2 + [-.040, -.008], (.058, .042, .027), 'mel', .040, tq, tq2, '#e9c26a', 1); punho_(O, *p2, .074, 'mel', g, z=.058); bracelete(O, (.490, .406), .15, .030, .013, z=.054)
    # the head: his eyes on the roofs that sleep; a crescent stands on the crown
    O.peca(cv([(.360, .640), (.350, .585), (.40, .560), (.47, .585), (.465, .640)], 6), c, .030, 'concha', .0032, tomba=0, red=.007, omb=.03); L = busto(O, .405, .688, .196, 'mel', -.06, False, .036); L.f = .72
    L.peca(cv([(-.05, .5), (-.42, .40), (-.52, .05), (-.52, -.45), (-.38, -.62), (-.2, -.3), (.3, .0), (.36, .3)], 8), '#16305f', -.002, 'pedra', .0036, tomba=0, red=.007, omb=.02)
    for i in range(6): y = .06 - .115 * i; cacho(L, -.43 + .02 * (i % 2), y, .064, '#1f468c', 1, .006, i, '#9db8dc'); cacho(L, -.33 + .02 * (i % 2), y - .05, .058, '#1f468c', -1, .008, i, '#9db8dc')
    rosto(L, 'mel', 1.0, (.20, -.85), .40, .40, (.012, .018, .018, .010), 'sorri', .45, 1.05, 1.1, '#2a4f86', 1., '#16305f', None, .044); barba_(L, '#2f62ae', -1.12, 9, .058, .020, 1.02, '#c9dcf0')
    coroa(L, '#dfe6ea', 3, .110); K = L.em(.0, .895, .34, .0)
    K.peca(np.vstack([ab([(-.55, .40), (-.40, .06), (0, -.10), (.40, .06), (.55, .40)], 9), ab([(.55, .40), (.32, .20), (0, .12), (-.32, .20), (-.55, .40)], 9)]), NACAR, .034, 'concha', .0030, tomba=0, red=.006, omb=.010)
    return pronta(T)


def utnapishtim():
    T = nova_emb(seed=97); O = T.em(0, 0, 1); PE = '#b98d6b'; PEDRAS[PE] = 'pele'; MD = ('#6b4024', '#7d4d2c', '#5a341d', '#8a5a36'); [PEDRAS.setdefault(c, 'pele') for c in MD]
    # the first clear sky over water with no shore
    campo(T, lambda x, y, r: tons('#f0dcae', '#e6c68e')(x, y, r) if hypot(x - .70, (y - .37)) < .17 * r.uniform(.8, 1.2) else tons('#a9bdb4', '#c4cfbe', '#8fa9a6')(x, y, r)
        if y < .66 + r.uniform(-.05, .05) else tons('#6f8f93', '#5a7a83')(x, y, r), .027, ('aro', .70, .37), mat='concha')
    [O.pc(mo.poe(cv([(.055, -.0055), (.17, -.014), (.30, -.003), (.30, .003), (.17, .014), (.055, .0055)], 3), .70, .365, a), OURO_, .005, red=.003, fio=.0018) for a in np.linspace(.12, 2.4, 8)]
    O.pc(bola(.70, .365, .062, n=40), OURO_, .006, red=.008)
    for i, (y, c) in enumerate(((.350, '#3f6f74'), (.315, '#356167'), (.275, '#2b5560'), (.225, '#2f6068'), (.170, '#2b5560'))): PEDRAS[c] = 'faianca'; mar(T, y, .026 + .006 * i, 9 - i, c, .006 + .0012 * i, fase=.3 * i, x0=.40, x1=.88)
    # the ark: a cube of planks and pitch; the near wall, the far wall that goes away
    qx = .575
    for i in range(12): y0, y1 = .02 + i * .078, .02 + (i + 1) * .078; O.pc([(qx, y0), (qx + .085, .19 + (y0 - .19) * .86), (qx + .085, .19 + (y1 - .19) * .86), (qx, y1)], mix(MD[i % 4], '#160c08', .42), .011, red=.004, fio=.0030, mat='pele')
    r = np.random.default_rng(5)
    for i in range(12):
        y0, y1, x = .02 + i * .078, .02 + (i + 1) * .078, -.04 - r.uniform(0, .15)
        while x < qx:
            x2 = min(qx, x + r.uniform(.19, .30)); x2 = qx if qx - x2 < .06 else x2; c = MD[int(r.integers(4))]
            O.pc(caixa(x, y0, x2, y1), c, .012, red=.005, omb=.016, fio=.0034, vol=.15, mat='pele')
            [O.gr(ab([(x + .008, y0 + (y1 - y0) * v), ((x + x2) / 2, y0 + (y1 - y0) * v + r.uniform(-.007, .007)), (x2 - .008, y0 + (y1 - y0) * v)], 4), [.0004, .0013, .0004], alfa=.55)
                for v in (.25, .5, .76)]
            [O.pc(bola(X, y0 + (y1 - y0) * v, .0058, n=9), '#b87333', .0145, fio=.0014, red=.003, mat='ouro') for X in (max(x, 0) + .012, x2 - .012) for v in (.25, .75)]; x = x2
    O.pc(caixa(qx - .022, -.02, qx + .010, .93), '#4a2a18', .0155, red=.006, vol=.4, mat='pele'); [O.pc(caixa(qx - .026, y, qx + .014, y + .020), '#b87333', .018, red=.004, mat='ouro') for y in (.24, .46, .70)]
    # the window: the lamp's light inside, a frame of shell and lapis
    jx0, jx1, jy0, jy1 = .070, .510, .215, .800
    jan = np.vstack([[(jx0, jy0), (jx1, jy0)], mo.curva([(jx1, jy1 - .13), (jx1 - .05, jy1 - .03), ((jx0 + jx1) / 2, jy1), (jx0 + .05, jy1 - .03), (jx0, jy1 - .13)], 9)])
    O.pc((jan - [.29, .5]) * [1.13, 1.10] + [.29, .5], '#4a2a18', .0165, red=.005, mat='pele'); O.pc(jan, CORN3, .0135, red=0)
    with T.dentro(jan): campo(T, lambda x, y, r: (OURO_, '#e8a13f', '#d9812f', '#b85a24', '#8c3a1a')[int(np.clip(hypot(x - .22, y - .66) / .10 + r.uniform(-.4, .4), 0, 4))], .026, ('aro', .22, .66), (jx0, jy0, jx1, jy1), .0140, seed=3, mat='corn')
    cj = np.vstack([jan, jan[:1]]); barra(O, ((cj - [.29, .5]) * [1.065, 1.05] + [.29, .5])[1:-1], .026, 44, (CONCHA, LAPIS3, CONCHA, CORN), .0190, 'losango', borda='#b87333')
    # the old man: a cloak of plain wool over sea-green, the beard that saw the world before
    c, sc, sg = PELES['velho']; vd, vd2 = '#4f8a88', '#12333a'
    tecido(O, cv([(.235, .530), (.165, .505), (.110, .430), (.090, .310), (.085, .19), (.490, .19), (.480, .310), (.455, .430), (.395, .500), (.330, .530)], 8), vd, .0175, [(.23, .52), (.36, .52)],
            [(.14, .20), (.20, .20), (.27, .20), (.34, .20), (.40, .20), (.46, .20)], vd2, .013, .005, .013, .04)
    tecido(O, cv([(.285, .540), (.185, .515), (.105, .440), (.078, .310), (.076, .19), (.225, .19), (.250, .30), (.300, .42)], 8), '#efe2c6', .0215, (.24, .52), [(.09, .21), (.125, .20), (.16, .20), (.195, .20)], '#7a6a4c', .012, .005, .012, .04)
    franja(O, ab([(.298, .420), (.262, .32), (.236, .24), (.222, .20)], 7), .028, 13, OURO_, .023, .85, -.30)
    O.peca(cv([(.245, .580), (.240, .530), (.29, .500), (.355, .530), (.350, .580)], 6), c, .023, 'concha', .0032, tomba=0, red=.007, omb=.03); L = busto(O, .292, .625, .212, 'velho', .06, False, .024); L.f = .74
    L.peca(cv([(-.05, .5), (-.42, .40), (-.50, .05), (-.52, -.45), (-.38, -.60), (-.2, -.3), (.3, .0), (.36, .3)], 8), '#b9ac94', -.002, 'pedra', .0036, tomba=0, red=.007, omb=.02)
    for i in range(6): y = .06 - .115 * i; cacho(L, -.42 + .02 * (i % 2), y, .064, '#efe6d2', 1, .006, i, '#9c8d70'); cacho(L, -.33 + .02 * (i % 2), y - .05, .058, '#efe6d2', -1, .008, i, '#9c8d70')
    rosto(L, 'velho', 1.0, (.65, .60), .74, .74, (.030, .036, .036, .024), 'sorri', 1., 1.12, 1.1, '#2f6f78', 1., '#e9dfcb', None, .046); barba_(L, '#efe6d2', -1.22, 6, .058, .020, 1.02, '#9c8d70')
    # the cloth wound round his head, its fringe on the far side
    for i, (y, h) in enumerate(((.235, .15), (.345, .16), (.455, .16), (.545, .13))):
        q = ab([(-.45 + .055 * i, y - .02 + .02 * i), (-.10, y + .135), (.18, y + .125 - .01 * i), (.415 - .070 * i, y + .02 + .015 * i)], 10)
        L.peca(mo.fita(q, [h * .75, h, h, h * .7]), (vd, mix(vd, '#ffffff', .12))[i % 2], .024 + .0025 * i, 'pedra', .0034, tomba=0, red=.010, omb=.025)
        L.risca(q[3:-3] + [0, .02], [.006, .014, .006], vd2, .7)
    for i in range(6):
        L.peca(mo.fita(ab([(-.36 - .032 * i, .27 - .02 * i), (-.42 - .030 * i, .10 - .02 * i), (-.41 - .034 * i, -.04 - .015 * i)], 5), [.028, .036, .030]), OURO_ if i % 2 else '#efe2c6', .030, 'pedra', .002, tomba=0, red=.004,
                omb=.006)
    # the sill, the raven that will not come back, brooding on it
    O.pc(caixa(.030, .175, .550, .222), '#8a5a36', .024, red=.007, omb=.02, vol=.4, mat='pele'); barra(O, [(.036, .186), (.544, .186)], .020, 30, ('#b87333', LAPIS3, CONCHA), .0265)
    V = O.em(.118, .222, .185, 0, True); COR = '#1b2138'; PEDRAS[COR] = 'ebano'; [V.pc(mo.fita(ab([(x, .16), (x + .01, .0)], 3), .045), EBANO, .027, fio=.0016) for x in (.0, .12)]
    V.pc(cv([(-.30, .30), (-.66, .02), (-.74, -.10), (-.60, -.08), (-.30, .10)], 5), COR, .026, red=.005)
    V.pc(cv([(.30, .84), (.20, .95), (.04, .94), (-.06, .80), (-.16, .62), (-.34, .34), (-.28, .16), (-.06, .08), (.18, .14), (.33, .36), (.32, .58), (.27, .68)], 6), COR, .028, red=.009, omb=.03,
        vol=.45, larg=.014)
    V.pc(cv([(.26, .885), (.42, .87), (.58, .765), (.40, .755), (.28, .78)], 5), EBANO, .030, red=.005); V.gr(ab([(.29, .82), (.42, .815), (.55, .77)], 5), .0016, OURO_)
    [V.pc(cv([(.10 - .07 * i, .66 - .05 * i), (.02 - .10 * i, .42 - .08 * i), (-.22 - .13 * i, .10 - .06 * i), (-.10 - .10 * i, .36 - .03 * i)], 5), (LAPIS2, COR, LAPIS)[i % 3], .031 + .0006 * i,
        red=.004, fio=.0018) for i in range(4)]
    V.pc(bola(.175, .855, .042, n=14), OURO_, .031, fio=.0014, red=.002); V.pc(bola(.185, .855, .024, n=10), BETUME, .032, fio=0)
    # his hands: the far one has just opened; the near one lies on the sill, by the raven
    braco_dobrado(O, (.390, .455), (.470, .315), (.560, .420), (.056, .041, .026), 'velho', .030, vd, vd2, '#e9c26a', 1); mao(O, .562, .424, 1.02, .130, 'aberta', c, .050, vira=True, vol=.10)
    braco_dobrado(O, (.180, .450), (.232, .300), (.385, .262), (.058, .042, .026), 'velho', .032, '#efe2c6', '#7a6a4c', '#e9c26a', 1); mao(O, .386, .262, -.22, .118, 'solta', c, .050, vol=.10)
    # the dove goes; the swallow is already far
    ave(O.em(.655, .610, .215, .30), CONCHA, (CONCHA, NACAR), None, CORN2, z=.034, baixo=NACAR); ave(O.em(.722, .770, .085, .30), LAPIS2, (LAPIS, LAPIS2), LAPIS2, CORN, z=.012, levanta=1.0, baixo=CORN2, garfo=True)
    for i, (y, c) in enumerate(((.115, '#2f6068'), (.065, '#26525c'), (.012, '#1d434e'))): PEDRAS[c] = 'faianca'; mar(T, y, .040 + .006 * i, 7 - i, c, .026 + .002 * i, fase=.4 * i)
    return pronta(T)


FAZ = dict(gilgamesh=gilgamesh, nanna=nanna, ereshkigal=ereshkigal, utnapishtim=utnapishtim)
if __name__ == '__main__': banca('classico', FAZ)
