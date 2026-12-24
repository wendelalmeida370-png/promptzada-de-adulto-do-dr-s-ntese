# asteca_rostos: the four who play for the Aztecs — Tochtli the cacao merchant, Xoco the feather weaver, Itzli the ball player, Citlali who reads the
# stars —, busts in the codex's manner; and the large head they are made with (rosto_lado), which asteca_c borrows.
#   bash py.sh oficina/povos/asteca_rostos.py [tochtli xoco itzli citlali] [--meio | --folha]      → arte/gente/asteca
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(AQUI)); sys.path.insert(1, AQUI)
from asteca_liso import *
from asteca_a import *

LR = .0046                                                            # (the line of a bust, in the sheet's metres)
CX, CY, RAIO = .40, .4875, .375                                       # (the circle the game shows)


def esp(pts):
    """A half of an outline and its mirror."""
    P = np.asarray(pts, float); return np.vstack([P, (P * [-1, 1])[::-1]])


# the front of a face, from the hairline to under the jaw, the chin at 0 and the crown at 1
FRENTES = dict(
    tochtli=[(.17, .95), (.30, .86), (.375, .74), (.392, .650), (.366, .585), (.440, .505), (.530, .425), (.545, .380), (.500, .342), (.420, .336), (.424, .300), (.478, .262), (.470, .236),
            (.410, .222),
             (.448, .186), (.436, .142), (.392, .118), (.425, .070), (.405, -.005), (.30, -.050), (.12, -.030), (-.06, .110)],
    xoco=[(.15, .96), (.290, .865), (.362, .74), (.376, .635), (.360, .572), (.408, .490), (.476, .412), (.472, .370), (.392, .344), (.402, .306), (.462, .268), (.446, .236), (.396, .224),
          (.446, .200), (.434, .150), (.380, .126), (.396, .074), (.356, .010), (.24, -.020), (.08, .045), (-.07, .19)],
    itzli=[(.16, .97), (.305, .87), (.385, .73), (.405, .625), (.392, .565), (.468, .480), (.540, .395), (.528, .352), (.432, .330), (.440, .294), (.486, .258), (.468, .230), (.420, .216),
           (.468, .190), (.464, .146), (.408, .120), (.440, .066), (.408, -.014), (.27, -.046), (.08, .010), (-.07, .145)],
    # (one who shouts: the lips drawn apart, the jaw dropped; what is inside the mouth is drawn before the head)
    grito=[(.17, .96), (.305, .87), (.385, .73), (.400, .625), (.385, .560), (.462, .485), (.535, .410), (.532, .368), (.440, .345), (.446, .318), (.492, .292), (.480, .258), (.400, .246),
           (.290, .222), (.262, .150), (.300, .082), (.395, .058), (.448, .040), (.438, -.004), (.392, -.022), (.418, -.070), (.385, -.135), (.27, -.160), (.09, -.070), (-.07, .120)])


def rosto_lado(H, quem, pele, ln=LR, z=.022, boca='leve', olho='#6a3a1c', riso=0., idade=0., pint=None, sobr=TINTA, alta=0., labio=None, fem=False, grossa=1., brava=0.):
    """A head from the side at the size of a portrait, looking along +x, a unit from the chin to the crown. boca: leve (shut, content), canto (the corner drawn up),
    riso (a grin, its teeth, one of them gone), fala (open); riso: how far the eye narrows with it; alta: how far the brow is lifted."""
    k = H.k; w = ln / k; l = (w, TINTA); R = .020; F_ = cv(FRENTES[quem] + [(-.13, .34), (-.10, .62), (-.02, .86)], 7 if quem == 'grito' else 9); e5, e7 = esc(pele, .45), esc(pele, .70)
    H.forma(F_, pele, z, R, .15 * k, linha=l, tom=0); topo = z + R
    vulto = lambda a, r, o: H.forma(a, None, topo, r, o * k, tom=0)
    with H.dentro(F_):
        H.mancha(cv([(-.16, .42), (.00, .34), (.10, .20), (.24, .07), (.46, .03), (.30, -.12), (-.2, -.12)], 7), e5, .30)
        H.mancha(cv([(-.16, .36), (-.02, .25), (.10, .10), (.26, -.01), (.40, -.02), (.30, -.12), (-.2, -.12)], 7), e5, .25)
        H.mancha(cv([(.385, .57), (.44, .47), (.53, .40), (.52, .34), (.40, .34), (.33, .40), (.34, .52)], 7), e5, .18)
        H.mancha(cv([(.18, .92), (.32, .82), (.355, .70), (.24, .72), (.11, .82)], 7), cla(pele, .5), .26)
        H.mancha(mo.fita(ab([(.380, .600), (.440, .515), (.515, .425)], 8), [.012, .034, .030]), cla(pele, .6), .55)
        H.mancha((mix(pele, '#d2443a' if fem else '#b8442c', .55), pele, (.185, .375), .150), None, 0) if 0 else H.mancha(bola(.185, .375, .125, .085, .35, 26), mix(pele, '#c8463a', .50), .34)
        H.mancha(bola(.200, .410, .070, .036, .35, 20), cla(pele, .55), .40)
        if pint: pint(H)
        vulto(bola(.180, .370, .150, .115, .3, 30), .011, .12)
        vulto(cv([(.05, .69), (.18, .76), (.32, .75), (.40, .68), (.38, .62), (.22, .68), (.08, .64)], 7), .006, .05)
        vulto(bola(.355, .040, .085, .070, 0, 24), .008, .07)
        vulto(cv([(.350, .60), (.40, .56), (.50, .46), (.58, .40), (.54, .33), (.41, .335), (.375, .42)], 7), .010, .05)
        L1 = labio or mix(pele, '#962e26', .60)
        if boca == 'riso':
            # (a laugh: the dark of the mouth, one row of teeth hung from the upper lip — one of them stayed in some market —, the two lips, the fold at the corner)
            cima = ab([(.196, .312), (.250, .272), (.330, .254), (.430, .262), (.54, .262)], 9); baixo = ab([(.196, .312), (.222, .232), (.300, .164), (.405, .142), (.54, .165)], 9)
            B = np.vstack([cima, baixo[::-1]]); H.forma(B, '#43100f', topo - .004, 0, .01, linha=(w * .7, TINTA), tom=0)
            with H.dentro(B):
                H.mancha(cv([(.30, .13), (.36, .196), (.47, .190), (.56, .12)], 6), '#c8564a'); H.forma(np.vstack([cima, cima[::-1] - [0, .058]]), '#f6eed8', topo + .001, .005, .012 * k, linha=(w * .7, TINTA), tom=0)
                [H.linha([(x, .30), (x + .002, .16)], w * .6, '#8a6a50', .4) for x in (.266, .306, .348, .392, .436, .476)]; H.mancha([(.350, .262), (.390, .262), (.391, .16), (.350, .16)], '#43100f')
            H.forma(mo.fita(cima + [0, .010], [.012, .034, .044, .040], (0, 0)), L1, topo + .001, .008, .03 * k, tom=0,
                    linha=(w * .7, e7)); H.forma(mo.fita(baixo - [0, .012], [.012, .036, .048, .044], (0, 0)), cla(L1, .14), topo + .001, .009, .03 * k, tom=0, linha=(w * .7, e7))
            H.linha(ab([(.166, .345), (.160, .300), (.186, .252)]), [w * .4, w * 1.6, w * .4], e7, .5)
        elif boca:
            H.mancha(cv([(.27, .226), (.36, .254), (.45, .288), (.54, .262), (.50, .222), (.40, .214)], 7), L1)
            H.mancha(cv([(.27, .224), (.40, .214), (.54, .206), (.50, .140), (.42, .124), (.34, .160)], 7), cla(L1, .16))
            vulto(cv([(.31, .232), (.40, .262), (.47, .286), (.54, .250), (.40, .222)], 6), .005, .025)
            vulto(cv([(.32, .215), (.42, .210), (.54, .200), (.48, .135), (.38, .140)], 6), .006, .03)
            H.mancha(mo.fita(ab([(.40, .176), (.45, .186)]), [.012, .020, .010]), cla(L1, .55), .7)
    H.risco(F_, w * 1.15, TINTA, .5)
    if boca == 'fala':
        H.forma(cv([(.28, .228), (.40, .250), (.49, .244), (.48, .184), (.40, .162), (.31, .186)], 6), '#4a1614', topo - .002, 0, .004, linha=(w * .8, TINTA))
        H.mancha([(.36, .246), (.475, .243), (.470, .222), (.37, .222)], CREME)
    elif boca == 'leve':
        H.linha(ab([(.262, .250), (.300, .226), (.36, .214), (.42, .219), (.482, .222)]), [w * .4, w * 1.2, w * 1.3, w, w * .5], TINTA, .6)
        H.linha(ab([(.248, .272), (.262, .246), (.258, .222)]), [w * .3, w * .8, w * .3], e7)
    elif boca == 'canto':
        H.linha(ab([(.232, .292), (.268, .250), (.33, .220), (.41, .216), (.482, .222)]), [w * .5, w * 1.5, w * 1.4, w, w * .5], TINTA, .6)
        H.linha(ab([(.205, .315), (.226, .282), (.222, .246)]), [w * .4, w, w * .3], e7, .4)
    # the nostril, its wing, the fold that runs down from it
    H.linha(ab([(.470, .345), (.414, .352), (.384, .378), (.392, .425), (.428, .446)]), [w * .4, w, w * 1.2, w, w * .3], e7, .6); H.mancha(bola(.462, .357, .030, .013, -.25, 14), TINTA)
    if fem: H.mancha(mo.fita(ab([(.365, .395), (.290, .345), (.225, .305), (.190, .245)]), [.01, .040, .036, .01]), e5, .22)
    elif boca in ('riso', 'canto') or idade: H.linha(ab([(.365, .395), (.290, .345), (.225, .315 - .05 * (boca == 'leve')), (.190, .245)]), [w * .3, w * 1.2, w * 1.1, w * .3], e7, .5)
    if boca == 'riso': H.linha(ab([(.200, .310), (.186, .278), (.200, .250)]), [w * .4, w * 1.1, w * .4], TINTA, .4)
    # the eye
    up = .020 * riso
    E = cv([(.118, .540), (.180, .592 - .010 * riso), (.262, .612 - .016 * riso), (.340, .578 - .008 * riso), (.352, .545), (.312, .512 + up), (.215, .502 + up)], 8)
    H.forma(E, '#f4ead2', topo + .001, .004, .03 * k, linha=(w * .7, TINTA), tom=0)
    with H.dentro(E):
        ix, iy, r = .274, .556, .058; H.mancha(bola(ix, iy, r, r * 1.08, n=30), esc(olho, .45))
        H.mancha(bola(ix, iy, r * .84, r * .92, n=28), (cla(olho, .35), olho, (ix + .01, iy - .02), r)); H.mancha(bola(ix + .004, iy, r * .46, r * .50, n=20), '#0c0807')
        H.mancha(bola(ix + .022, iy + .024, .0145, n=14), '#fffaf0'); H.mancha(bola(ix - .020, iy - .026, .007, n=10), '#fff0d0', .8)
        H.mancha(cv([(.08, .57), (.18, .582), (.27, .598), (.37, .565), (.37, .66), (.08, .66)], 6), e5, .55)
    H.linha(ab([(.080, .528 - .016 * fem), (.128, .554), (.195, .604 - .010 * riso), (.272, .624 - .016 * riso), (.350, .586), (.366, .556)]),
            [w * .4, w * 1.5, w * 2.5, w * 2.3, w * 1.4, w * .5], TINTA, .5)
    H.linha(ab([(.13, .528), (.21, .492 + up), (.31, .502 + up), (.35, .530)]), [w * .3, w * .8, w * .8, w * .3], e7)
    H.linha(ab([(.110, .612), (.190, .655 + .01 * alta), (.285, .662 + .01 * alta), (.355, .625)]), [w * .3, w * .8, w * .8, w * .3], esc(pele, .55))
    if fem: [H.linha(ab([(.108 + i * .030, .552 + i * .019), (.080 + i * .028, .566 + i * .026), (.068 + i * .028, .590 + i * .030)]), [w * .9, w * .3], TINTA) for i in range(3)]
    if riso: H.linha(ab([(.14, .500), (.22, .468), (.32, .482)]), [w * .3, w * .9, w * .3], esc(pele, .55), .4)
    if brava: H.linha(ab([(.392, .690), (.372, .640), (.388, .595)]), [w * .4, w * 1.1, w * .4], e7, .5)
    H.linha(ab([(.052, .700 + .02 * alta + .02 * brava), (.150, .768 + .035 * alta + .01 * brava), (.275, .765 + .03 * alta - .045 * brava), (.385, .690 + .01 * alta - .045 * brava)]),
            [w * .8, w * (1.9 if fem else 3.8) * grossa, w * (1.8 if fem else 3.6) * grossa, w * .8], sobr, .5)
    if idade:
        for P in ([(.092, .512), (.035, .488), (-.015, .440)], [(.088, .535), (.025, .530), (-.035, .505)], [(.095, .558), (.035, .572), (-.02, .570)],
                [(.16, .850), (.245, .838), (.325, .800)], [(.17, .895), (.245, .890), (.305, .860)], [(.34, .085), (.24, .030), (.12, .055)]):
            H.linha(ab(P), [w * .3, w * idade, w * .3], esc(pele, .62), .4)
    H.linha(ab([(-.03, .22), (.06, .12), (.16, .055)]), [w * .2, w * .7, w * .2], esc(pele, .55)); return F_


def orelha_(H, pele, ln=LR, z=.044):
    """The ear, above its spool."""
    w = ln / H.k; f = cv([(-.150, .54), (-.120, .635), (-.040, .655), (.015, .590), (-.005, .490), (-.045, .410), (-.110, .405)], 8)
    H.forma(f, pele, z, .008, .02 * H.k, linha=(w, TINTA))
    H.linha(ab([(-.115, .56), (-.080, .610), (-.030, .600), (-.020, .545), (-.055, .490)]), [w * .5, w * 1.2, w * .6], esc(pele, .65), .6)
    H.mancha(bola(-.070, .520, .022, .034, 0, 12), esc(pele, .65), .7)


def fundo_(T, c0, c1, c2=None, n=0):
    """The ground of a portrait: a light behind the head, and round it a ring of rays or of small steps."""
    T.mancha(caixa(-1, -1, 2, 2), (c0, c1, (CX - .06, CY + .10), .52))
    if n:
        for i in range(n): a = 2 * pi * i / n; T.mancha(mo.poe([(.318, -.012), (.346, 0), (.318, .012)], CX, CY, a), c2)
        T.linha(bola(CX, CY, .306, n=120), .0050, c2, alfa=.85); T.linha(bola(CX, CY, .356, n=120), .0050, c2, alfa=.85)


def rosto_vivo(L, k, pele, z=.022, ln=LR, olho='#6a3a1c', boca='#8a2f26', riso=.5, torto=0., palpebra=.3, idade=0., alta=(0., 0.), pint=None, fino=0.):
    """A head from the front that looks at you: 1 from the chin to the hair, its middle at the origin, k its size. riso: how far the corners of the mouth go up; torto: one more
    than the other; palpebra: how far the lids fall; alta: how far each brow is lifted; fino: a narrower chin."""
    n = ln / k; l = (n, TINTA); R = .020; t = z + R; e5, e7 = esc(pele, .45), esc(pele, .70); c = 1 - fino; vulto = lambda a, r, o: L.forma(a, None, t, r, o * k, tom=0)
    F_ = cv(esp([(0, .52), (.17, .50), (.29, .40), (.350, .22), (.362, .02), (.340, -.16), (.270 * c + .01, -.345), (.150 * c, -.475), (.05, -.514)]), 8)
    L.forma(F_, pele, z, R, .17 * k, linha=l, tom=0)
    with L.dentro(F_):
        L.mancha(cv([(.42, .5), (.27, .34), (.275, .02), (.225, -.22), (.10, -.43), (.04, -.55), (.5, -.55)], 7), e5, .30)
        L.mancha(cv([(-.42, .5), (-.32, .30), (-.325, .02), (-.28, -.22), (-.14, -.46), (-.04, -.56), (-.5, -.55)], 7), e5, .16)
        for s in (-1, 1):
            L.mancha(bola(s * .205, -.105, .100, .070, s * .35, 26), mix(pele, '#c8463a', .50), .32)
            L.mancha(bola(s * .200, -.075, .062, .030, s * .30, 20), cla(pele, .55), .38); vulto(bola(s * .205, -.105, .120, .095, s * .3, 26), .011, .10)
        L.mancha(bola(-.03, .36, .16, .075, 0, 26), cla(pele, .5), .26); vulto(bola(0, -.425, .085, .060, 0, 24), .009, .06)
        if pint: pint(L)
    L.risco(F_, n * 1.2, TINTA)
    # the nose
    N_ = cv([(-.034, .14), (.034, .14), (.042, .00), (.074, -.085), (.082, -.135), (.052, -.160), (.0, -.172), (-.052, -.160), (-.082, -.135), (-.074, -.085), (-.042, .00)], 7); vulto(N_, .018, .045)
    with L.dentro(N_):
        L.mancha([(.012, .2), (.2, .2), (.2, -.3), (.030, -.3), (.022, -.05)], e5, .32); L.mancha(mo.fita(ab([(-.010, .12), (-.008, -.04), (-.012, -.110)]), [.012, .022, .034]), cla(pele, .6), .60)
    for s in (-1, 1):
        L.linha(ab([(s * .046, .07), (s * .046, .00), (s * .078, -.080), (s * .092, -.130), (s * .062, -.162), (s * .034, -.150)]), [n * .2, n * .6, n * .8, n * 1.3, n * 1.2, n * .6], e7, .5)
        L.mancha(bola(s * .040, -.153, .020, .009, -s * .2, 12), TINTA)
    L.linha(ab([(-.030, -.158), (0, -.176), (.030, -.158)]), n, e7, .5)
    # the mouth: its corners, the fold beside each
    q = lambda s: -.302 + .034 * riso + .030 * torto * s; g0, g1 = q(-1), q(1); W = .122 + .016 * riso
    vulto(cv([(-W, g0), (-.06, -.260), (0, -.262), (.06, -.260), (W, g1), (.06, -.358), (0, -.366), (-.06, -.358)], 7), .008, .04)
    L.mancha(cv([(-W, g0), (-.060, -.264), (-.020, -.254), (0, -.262), (.020, -.254), (.060, -.264), (W, g1), (.05, -.300), (-.05, -.300)], 6), boca)
    L.mancha(cv([(-W * .9, g0 - .004), (-.05, -.300), (.05, -.300), (W * .9, g1 - .004), (.055, -.348), (0, -.358), (-.055, -.348)], 6), mix(boca, '#e08a68', .35))
    L.mancha(mo.fita(ab([(-.045, -.326), (0, -.332), (.035, -.327)]), [.006, .016, .006]), cla(boca, .6), .6)
    L.linha(ab([(-W - .012, g0 + .006), (-.06, -.302), (0, -.308), (.06, -.302), (W + .012, g1 + .006)]), [n * .8, n * 1.4, n * 1.1, n * 1.4, n * .8], TINTA, .8)
    L.linha(ab([(-.050, -.392), (0, -.402), (.050, -.392)]), n * .7, e7, .4)
    for s, g in ((-1, g0), (1, g1)):
        L.linha(ab([(s * (W + .020), g + .034), (s * (W + .030), g + .006), (s * (W + .022), g - .020)]), [n * .3, n * (.8 + riso * .5), n * .3], e7, .4)
        if riso > .7 or idade: L.linha(ab([(s * .108, -.125), (s * .160, -.185), (s * (W + .052), g + .010)]), [n * .3, n * (.6 + .5 * idade), n * .3], e7, .4)
    # the eyes
    for j, s in enumerate((-1, 1)):
        ox, oy = s * .163, .045; p = palpebra; a = alta[j]
        E = cv([(s * .064, .022), (s * .112, .078 - .02 * p), (s * .175, .100 - .030 * p), (s * .235, .082 - .02 * p), (s * .272, .040), (s * .210, .002 + .012 * riso),
                (s * .130, -.006 + .010 * riso)], 8)
        vulto(cv([(s * .045, .02), (s * .10, .115), (s * .18, .145), (s * .26, .115), (s * .300, .035), (s * .215, -.035), (s * .115, -.038)], 8), .006, .03)
        L.forma(E, '#f4ead2', t + .007, .006, .04 * k, linha=(n * .7, TINTA), tom=0)
        with L.dentro(E):
            r = .056; L.mancha(bola(ox, oy, r, n=30), esc(olho, .5)); L.mancha(bola(ox, oy, r * .84, n=28), (cla(olho, .35), olho, (ox, oy - .02), r))
            L.mancha(bola(ox, oy, r * .47, n=20), '#0c0807'); L.mancha(bola(ox - .020, oy + .022, .0135, n=14), '#fffaf0')
            L.mancha(bola(ox + .020, oy - .024, .0065, n=10), '#fff0d0', .8)
            L.mancha(cv([(s * .05, .050), (s * .11, .070 - .02 * p), (s * .175, .088 - .030 * p), (s * .24, .068 - .02 * p), (s * .29, .04), (s * .29, .15), (s * .05, .15)], 6), e5, .55)
        L.linha(ab([(s * .050, .014), (s * .108, .080 - .02 * p), (s * .175, .106 - .030 * p), (s * .240, .086 - .02 * p), (s * .296, .034)]), [n * 1.0, n * 2.0, n * 2.6, n * 2.3, n * .7], TINTA, .6)
        L.linha(ab([(s * .085, -.002), (s * .15, -.018 + .010 * riso), (s * .22, -.006 + .010 * riso), (s * .265, .026)]), [n * .3, n * .8, n * .8, n * .3], e7)
        L.linha(ab([(s * .078, .098), (s * .13, .134), (s * .19, .142), (s * .255, .115), (s * .292, .075)]), [n * .3, n * .9, n, n * .8, n * .3], e7, .4)
        L.linha(ab([(s * .058, .158 + a * .02), (s * .13, .205 + a * .035), (s * .215, .212 + a * .045), (s * .305, .152 + a * .025)]), [n * 1.8, n * 3.0, n * 2.5, n * .7], '#1a1110', .5)
        if idade:
            [L.linha(ab(P), [n * .3, n * .9 * idade, n * .3], e7, .4) for P in ([(s * .10, -.038), (s * .16, -.056), (s * .225, -.036)], [(s * .290, .058), (s * .322, .078)],
                    [(s * .292, .034), (s * .332, .036)], [(s * .288, .012), (s * .322, -.006)], [(s * .03, .355), (s * .11, .372), (s * .19, .352)],
                    [(s * .03, .312), (s * .10, .326), (s * .16, .312)])]
    return F_


# ------------------------------ the four ------------------------------
def tochtli():
    """The cacao merchant: fifty, broad, a headcloth knotted in two ears like a rabbit's; he holds up a bean and grins — your turn."""
    T = nova('#e0a83c', 41); T.pena = .30; fundo_(T, '#f7d277', '#d98f2c', '#b9541f', 28); pele, l = '#a35d36', (LR, TINTA); k = .368
    # behind the shoulder, a sack of cacao, its pods
    T.forma(cv([(-.05, -.05), (-.02, .24), (.03, .36), (.09, .385), (.15, .33), (.20, .20), (.22, -.05)], 8), '#c9a468', .003, .016, .06, linha=l)
    T.forma(mo.fita(ab([(.015, .345), (.085, .325), (.155, .325)]), .026), VERM, .012, .006, .01, linha=l)
    for i in range(7): T.linha(ab([(.03 + i * .025, .31), (.01 + i * .030, .15), (.0 + i * .034, -.05)]), .0030, '#8a6430', .5, alfa=.7)
    [cacau(T.em(x, y, .17, a), c, LR / .17) for x, y, a, c in ((.045, .43, .55, BARRO), (.115, .475, -.10, VERM2), (.155, .425, -.65, OCRE))]
    # the mantle: turquoise, ringed discs, knotted at the shoulder; the neck
    pescoco(T, (.325, .18), (.365, .36), .185, esc(pele, .10), .010, LR)
    M = [(.02, -.05), (.04, .09), (.12, .185), (.235, .245), (.330, .235), (.400, .195), (.475, .205), (.570, .185), (.665, .120), (.715, .03), (.73, -.05)]
    pano(T, cv(M, 9), TURQ, ([(.30, .225), (.24, .12), (.17, -.05)], [(.36, .20), (.34, .10), (.30, -.05)], [(.47, .19), (.47, .10), (.45, -.05)], [(.56, .175), (.59, .08), (.60, -.05)]),
            .016, LR, .018, .06, .020)
    with T.dentro(cv(M, 9)):
        [joia(T, x, y, .024, .036, (CREME, VERM, OCRE), w=LR * .7) for x, y in ((.115, .115), (.225, .155), (.105, .010), (.205, .045), (.395, .045), (.395, .135), (.530, .115),
                (.520, .015), (.645, .075), (.640, -.02))]
    e = ab([(.225, .247), (.330, .200), (.400, .165), (.480, .172), (.565, .190)], 10); T.forma(mo.fita(e, .036), VERM, .034, .007, .012, linha=l)
    [T.mancha(bola(p[0], p[1], .0055), CREME) for p, a in ao_longo(e, 12)]
    # the headcloth behind, its two ears
    H = T.em(.350, .302, k, .06); w = LR / k
    for P, c, zz in (([(-.10, .92), (-.26, 1.12), (-.31, 1.32), (-.24, 1.45)], esc(CREME, .16), .012), ([(.02, .98), (-.01, 1.18), (.07, 1.35), (.20, 1.44)], CREME, .016)):
        f = mo.fita(ab(P, 10), [.15, .24, .23, .06], (0, 1)); H.forma(f, c, zz, .018, .05, linha=(w, TINTA))
        with H.dentro(f):
            Q = ab(P, 10); H.linha(Q, [.02, .09, .07, .01], '#d98a72', .3); [H.linha(ab([(q[0] - .14, q[1] - .02), (q[0], q[1] + .01), (q[0] + .14, q[1] - .02)]), .034, VERM) for q in (Q[6], Q[8])]
        H.risco(f, w, TINTA)
    H.forma(cv([(.06, .98), (-.18, 1.00), (-.42, .80), (-.47, .52), (-.40, .30), (-.22, .24), (-.06, .40), (.02, .70)], 8), '#2a2120', .014, .02, .06, linha=(w, TINTA))
    [H.linha(ab([(-.16 - i * .05, .70 - i * .04), (-.24 - i * .04, .48), (-.20 - i * .035, .30)]), [w * .4, w, w * .4], '#8d8580', .3) for i in range(5)]
    rosto_lado(H, 'tochtli', pele, boca='riso', riso=1., idade=1., sobr='#3a302c', alta=.7)
    # a few white hairs at the chin, the moustache no one asked for
    bb = cv([(.395, .035), (.415, -.045), (.385, -.130), (.330, -.215), (.285, -.150), (.245, -.075), (.300, -.030)], 7); H.forma(bb, '#cfc8ba', .046, .012, .04, linha=(w, TINTA))
    with H.dentro(bb): [H.linha(ab([(.380 - i * .026, .02 - i * .006), (.372 - i * .020, -.08), (.336 - i * .004, -.20)]), [w * .3, w * .9, w * .3], '#8f887c', .4) for i in range(6)]
    orelha_(H, pele); joia(H, -.055, .345, .115, .050, (TURQ, CREME, VERM), True, 1.4, w); H.linha([(-.055, .24), (-.055, .13)], .022, OCRE)
    H.forma(bola(-.055, .095, .045, .052), JADE, .046, .008, .014, linha=(w, TINTA))
    # the band of the cloth over his brow, the knot
    B = ab([(-.40, .60), (-.22, .80), (.02, .925), (.20, .935), (.335, .860)], 9); f = mo.fita(B, [.14, .17, .19, .17, .10]); H.forma(f, CREME, .048, .018, .03, linha=(w, TINTA))
    with H.dentro(f):
        [H.linha(B + [0, d], .026, c) for d, c in ((.058, VERM), (-.055, VERM), (.020, TURQ))]
        [H.linha(ab([(x, .6), (x + .05, .85), (x + .03, 1.05)]), w * .7, esc(CREME, .5), .5) for x in (-.30, -.12, .05, .20)]
    H.risco(f, w, TINTA); H.forma(cv([(-.14, .86), (-.02, .82), (.08, .92), (.05, 1.03), (-.08, 1.05), (-.17, .97)], 7), CREME, .058, .018, .03, linha=(w, TINTA))
    H.linha(ab([(-.10, .90), (-.03, .94), (.0, 1.02)]), [w, w * 1.3, w * .4], esc(CREME, .6), .5)
    # the bean, held where you can see it
    A_ = (.706, .235); braco_(T, (.800, -.10), (.752, .02), A_, .130, pele, .040, ln=LR); pulseira(T, (.722, .165), (.711, .214), .100, z=.052, ln=LR)
    g = T.em(A_[0], A_[1], .185, 1.80); mao(g, 'pinca', pele, LR, .046); G = T.em(.640, .428, .044, .35)
    G.forma(cv([(-.62, 0), (-.40, .40), (.10, .50), (.52, .34), (.66, 0), (.46, -.36), (.05, -.46), (-.42, -.36)], 8), '#6e3a22', .050, .016, .028, linha=(LR / .044, TINTA))
    G.linha(ab([(-.46, .06), (-.05, .14), (.44, .06)]), [.05, .10, .04], '#a8683e', .4); G.mancha(bola(-.10, .26, .16, .06, .2), '#d9a27a', .7)
    return acaba(T, .5)


def xoco():
    """The feather weaver: thirty, her hair rolled in two horns, three dots of turquoise on the cheek; she weighs a plume as she weighs you."""
    T = nova('#d9705a', 42); T.pena = .30; fundo_(T, '#f2a37e', '#c24f42', '#8c2a2a', 28); pele, l = '#b8703f', (LR, TINTA); k = .372
    # plumes in a jar behind her shoulder
    J = T.em(.690, .190); plumas(J, pi / 2 - .75, pi / 2 + .55, ((.02, .300, 9, (PLUMA, TURQ, OCRE), OCRE2, .046), (.02, .200, 7, (VERM2, AZUL), CREME, .042)), .004, LR)
    T.forma(cv([(.600, -.05), (.590, .09), (.630, .175), (.625, .215), (.760, .215), (.755, .175), (.80, .09), (.80, -.05)], 7), BARRO, .016, .018, .05, linha=l)
    T.forma(caixa(.612, .200, .770, .226), CREME, .022, .006, .01, linha=l)
    greca_(T, ab([(.60, .10), (.80, .10)]), 4, .046, CREME, .032, LR)
    # the long blouse: white cotton, its yoke of feather-work
    pescoco(T, (.485, .17), (.440, .35), .160, esc(pele, .10), .010, LR)
    B = [(.09, -.05), (.115, .06), (.180, .145), (.290, .185), (.400, .180), (.500, .195), (.590, .175), (.680, .110), (.725, .02), (.74, -.05)]; f = cv(B, 9)
    pano(T, f, '#f2e8d0', ([(.22, .15), (.19, .06), (.17, -.05)], [(.62, .15), (.66, .05), (.67, -.05)]), .016, LR, .018, .06, .018)
    with T.dentro(f):
        for j, (y, c) in enumerate(((.010, (PLUMA, PLUMA2)), (.052, (VERM2, '#a83a2c')), (.094, (OCRE, OCRE2)), (.136, (TURQ, TURQ2)))):
            for q in (0, 1):
                [pena(T, (x + .013 * (j % 2), y + .058 - .16 * (x - .42) ** 2), -pi / 2 + (x - .42) * .5, .070, .030, c[i % 2], .024 + .003 * j + .001 * q, 0, (LR * .7, TINTA),
                        CREME if j != 2 else VERM, None) for i, x in enumerate(np.arange(.21, .65, .026)) if i % 2 == q]
    e = ab([(.330, .172), (.400, .150), (.470, .150), (.560, .185)], 9); T.forma(mo.fita(e, .034), VERM, .044, .007, .012, linha=l)
    [T.forma(bola(p[0], p[1], .0085), OCRE2, .050, .004, .006, linha=(LR * .6, TINTA)) for p, a in ao_longo(e, 8)]
    # her head
    H = T.em(.455, .285, k, -.03, True); w = LR / k; H.z0 = 0
    H.forma(cv([(.16, .97), (-.06, 1.05), (-.32, .92), (-.45, .66), (-.42, .36), (-.30, .16), (-.12, .12), (-.02, .40), (.06, .74)], 8), '#1d1618', .014, .02, .06, linha=(w, TINTA))
    with H.dentro(cv([(.16, .97), (-.06, 1.05), (-.32, .92), (-.45, .66), (-.42, .36), (-.30, .16), (-.12, .12), (-.02, .40), (.06, .74)], 8)):
        [H.linha(ab([(-.10 - i * .045, .90 - i * .02), (-.20 - i * .035, .55), (-.14 - i * .04, .20)]), [w * .4, w * 1.1, w * .4], '#5c5a6e', .3) for i in range(6)]
    rosto_lado(H, 'xoco', pele, boca='canto', riso=.35, alta=1., fem=True, olho='#5a3418'); orelha_(H, pele)
    [H.forma(bola(x, y, .0235, n=20), TURQ, .050, .004, .006, linha=(w * .7, TINTA)) for x, y in ((.075, .430), (.140, .400), (.205, .372))]
    P = cv([(.17, .985), (.31, .89), (.360, .775), (.235, .805), (.10, .73), (.02, .62), (-.05, .60), (-.22, .56), (-.38, .66), (-.30, .92), (-.06, 1.05)], 8)
    H.forma(P, '#1d1618', .044, .014, .03, linha=(w, TINTA))
    with H.dentro(P): [H.linha(ab([(.24 - i * .015, .92 + i * .006), (.04 - i * .045, .86 - i * .012), (-.14 - i * .035, .62)]), [w * .4, w * 1.1, w * .4], '#5c5a6e', .3) for i in range(6)]
    for x0, s in ((-.215, -1), (.155, 1)):                             # (the two horns of hair, bound in red)
        Q = ab([(x0 - .03, .88), (x0 - .06 * s, 1.03), (x0 + .02 * s, 1.17), (x0 + .15 * s, 1.21)], 10); f = mo.fita(Q, [.23, .22, .19, .07], (0, 1))
        H.forma(f, '#1d1618', .050, .022, .05, linha=(w, TINTA))
        with H.dentro(f): [H.linha(Q + [d, d * .4], [w * .4, w * 1.1, w * .4], '#5c5a6e', .3) for d in (-.06, -.02, .03)]
        H.forma(mo.fita([(x0 - .135, .935), (x0 + .075, .965)], .055), VERM, .064, .010, .015, linha=(w, TINTA)); [H.mancha(bola(x0 - .03 + d, .950 + d * .14, .012), CREME) for d in (-.07, 0, .07)]
    for i, (a, c) in enumerate(((2.15, TURQ), (2.45, VERM2), (2.75, OCRE))): pena(H, (-.30, .86), a, .34, .085, c, .046 + .001 * i, .3, (w * .8, TINTA), CREME, esc(c, .5))
    joia(H, -.055, .345, .105, .052, (OCRE, CREME, VERM), True, 1.4, w)
    [pena(H, (-.055, .27), -pi / 2 + d, .22, .060, c, .048, 0, (w * .8, TINTA), CREME) for d, c in ((-.25, PLUMA2), (.25, TURQ), (0, VERM2))]
    # the plume she weighs, upright in her fingers; a hummingbird that thinks it is a friend
    A_ = (.150, .165); braco_(T, (.105, -.14), (.120, -.02), A_, .098, pele, .040, ln=LR); pulseira(T, (.140, .098), (.146, .142), .076, z=.052, ln=LR)
    q = T.em(.160, .335); pena(q, (0, -.045), pi / 2 + .30, .440, .084, PLUMA2, .042, -.72, l, TURQ, PLUMA3, .62); P = pena(q, (0, -.045), pi / 2 + .30, .440, .001, PLUMA2, .042, -.72, None)
    [q.linha([P[i], P[i] + np.array([d * .030, .020])], LR * .5, PLUMA3, .5) for i in range(4, 12) for d in (-1, 1)]
    for i, d in ((4, 1), (7, -1), (9, 1), (11, -1)):                  # (where the barbs have parted)
        a_ = atan2(*(P[i + 1] - P[i])[::-1]) + d * .75; o = P[i] + vet(cos(a_), sin(a_)) * .012; e_ = P[i] + vet(cos(a_), sin(a_)) * .062; q.forma(mo.fita([o, e_], [.001, .012], (0, 0)), '#e58468', .060, 0, .001, linha=(LR * .6, TINTA), tom=0)
    T.linha(ab([(.166, .300), (.160, .262), (.150, .215)]), [.012, .009, .005], CREME)
    mao(T.em(A_[0], A_[1], .135, 1.62 - pi, True), 'pinca', pele, LR, .046); colibri(T.em(.285, .772, .150, -.35, True), LR / .150)
    return acaba(T, .5)


def itzli():
    """The ball player: twenty-five, a band of black paint across the eyes and a brow cut by an old scar; the ball sleeps on his shoulder as if it were tame."""
    T = nova('#4f9fb3', 43); T.pena = .30; fundo_(T, '#a5dcd6', '#2f7f9a', '#1c5570', 28); pele, l = '#8f4f2e', (LR, TINTA); k = .362
    # the shoulders: a quilted vest with its red edge, the thick strap of the hip-guard
    pescoco(T, (.400, .16), (.430, .36), .190, pele, .010, LR)
    B = [(.05, -.05), (.075, .08), (.145, .165), (.260, .200), (.350, .195), (.440, .160), (.530, .190), (.640, .165), (.725, .080), (.76, -.05)]; f = cv(B, 9)
    T.forma(f, '#eadbb8', .016, .020, .07, linha=l)
    with T.dentro(f):
        [T.linha([(x - .35, -.1), (x + .35, .6)], .0030, '#a88a58', .7) for x in np.arange(-.3, 1.1, .062)]
        [T.linha([(x + .35, -.1), (x - .35, .6)], .0030, '#a88a58', .7) for x in np.arange(-.3, 1.1, .062)]
    T.risco(f, LR, TINTA); e = ab([(.250, .203), (.340, .150), (.430, .108), (.520, .140), (.645, .165)], 10); T.forma(mo.fita(e, .044), VERM, .034, .009, .014, linha=l)
    [T.forma(bola(p[0], p[1], .0085), CREME, .042, .003, .005, linha=(LR * .6, TINTA)) for p, a in ao_longo(e, 11)]
    # the hip guard, carried on the shoulder like a yoke that was won: wood in hide, its face of turquoise
    S = ab([(.500, -.10), (.520, .030), (.585, .130), (.680, .165), (.765, .110), (.800, -.01), (.80, -.10)], 12); f = mo.fita(S, .092); T.forma(f, '#7a4526', .040, .030, .046, linha=(LR * 1.2, TINTA))
    f = mo.fita(S, .050); T.forma(f, TURQ, .066, .010, .02, linha=l); mosaico(T, f, .0125, z=.070, ln=LR * .4); T.risco(f, LR, TINTA); [T.ouro(bola(p[0], p[1], .015), .076, .006, .009, linha=(LR * .8, TINTA)) for p, a in ao_longo(S, 7)]
    # the head: temples cropped, the knot tied high
    H = T.em(.415, .300, k, .10); w = LR / k
    [H.forma(mo.fita(ab([(-.16, 1.02), (-.30 - i * .05, 1.24 - i * .05), (-.44 - i * .07, 1.20 - i * .16), (-.50 - i * .06, 1.02 - i * .22)], 9), [.12, .15, .11, .015], (0, 0)), '#1b1517',
            .016 + .003 * i, .014, .03, linha=(w, TINTA)) for i in range(3)]
    H.forma(cv([(.17, .96), (.02, 1.03), (-.20, .99), (-.38, .80), (-.44, .54), (-.38, .28), (-.24, .20), (-.06, .40), (.05, .72)], 8), '#33272a', .014, .02, .06, linha=(w, TINTA))
    g = np.random.default_rng(2)
    [H.linha([(x, y), (x - .025, y - .035)], w * .7, '#120d0e', .3) for x, y in zip(g.uniform(-.44, .10, 130), g.uniform(.22, 1.0, 130)) if (x + .12) ** 2 / .10 + (y - .62) ** 2 / .15 < 1]
    preto = lambda h: (h.mancha(cv([(-.2, .66), (.10, .655), (.45, .675), (.45, .515), (.36, .490), (.10, .465), (-.2, .44)], 7), '#1a1416'), h.mancha(caixa(-.2, .425, .37, .445), VERM))
    rosto_lado(H, 'itzli', pele, boca='canto', riso=.35, alta=2.6, pint=preto, olho='#a8661e'); orelha_(H, pele)
    H.linha([(.268, .905), (.226, .700)], [w * 1.2, w * 4.6, w * 1.4], '#e8bd98', .6); H.linha(ab([(.196, .318), (.176, .278), (.196, .232)]), [w * .4, w * 1.6, w * .4], esc(pele, .7), .5)      # (the scar that parts the brow)
    P = cv([(.165, .968), (.300, .880), (.255, .860), (.06, .880), (-.06, .76), (-.10, .62), (-.22, .66), (-.24, .90), (-.06, 1.03)], 8)
    H.forma(P, '#1b1517', .044, .012, .03, linha=(w, TINTA))
    [H.linha(ab([(.20 - i * .05, .93 + i * .008), (.0 - i * .03, .93), (-.17, 1.0)]), [w * .3, w, w * .4], '#5b5560', .3) for i in range(4)]
    H.forma(mo.fita(ab([(-.075, 1.075), (-.16, 1.00), (-.27, .965)]), .10), VERM, .056, .014, .02, linha=(w, TINTA))
    H.forma(mo.fita(ab([(-.055, 1.05), (-.145, .975), (-.255, .935)]), .030), CREME, .066, .005, .01, linha=(w * .7, TINTA))
    for a, c in ((1.75, PLUMA2), (1.35, VERM2)): pena(H, (-.13, 1.05), a, .32, .090, c, .050, .35, (w * .8, TINTA), CREME, esc(c, .5))
    joia(H, -.055, .345, .100, .052, (TINTA, TURQ, CREME), False, 1.4, w); H.forma(mo.fita(ab([(.515, .335), (.475, .310), (.505, .283)]), .034), JADE, .060, .006, .01, linha=(w * .8, TINTA))
    # the ball: black rubber wound in strips
    x, y, r = .168, .292, .120; b = bola(x, y, r, n=70); T.forma(b, '#2b2524', .036, .036, .10, asp=.5, linha=(LR * 1.2, TINTA))
    with T.dentro(b):
        for a, n in ((.5, 6), (2.0, 5), (3.6, 5)):
            u = np.array([cos(a), sin(a)]); v = np.array([-u[1], u[0]]); c = np.array([x, y]) + u * r * .60
            for i in range(n):
                d = (i - n / 2 + .5) * r * .24; q = np.linspace(-1, 1, 24); T.linha(c + np.outer(q, v) * r * 1.0 + np.outer(d + (1 - q * q) * r * .22, u), [.002, .0045, .002], '#6b5d58', .7)
        T.mancha(bola(x - .050, y + .062, .042, .022, .6, 24), '#a89a92', .45); T.mancha(cv([(x - .05, y - .15), (x + .15, y - .10), (x + .15, y + .08), (x + .085, y - .04)], 7), '#0c0908', .5)
    # what he is named for: a leaf of obsidian on a cord
    T.linha(ab([(.330, .190), (.400, .085), (.455, .052)]), .006, OCRE2, .4); T.linha(ab([(.545, .185), (.505, .090), (.465, .052)]), .006, OCRE2, .4)
    o = cv([(.460, .062), (.488, .015), (.478, -.04), (.442, -.04), (.432, .015)], 7); T.forma(o, '#22212b', .052, .010, .02, asp=.25, linha=l)
    T.linha(ab([(.448, .035), (.446, .0), (.452, -.04)]), .006, '#7d86a8')
    return acaba(T, .5)


def citlali():
    """The champion, who reads the stars: sixty, two white locks, night-blue plumes with the stars in them; the lids half down, for she has seen this hand before."""
    T = nova('#1b2b52', 44); T.pena = .30; fundo_(T, '#3c5a92', '#101a36'); pele, l = '#a9653c', (LR, TINTA); k = .400
    g = np.random.default_rng(9); [T.mancha(bola(g.uniform(0, .8), g.uniform(.1, .9), g.uniform(.0015, .0035), n=8), CREME, .8) for _ in range(90)]
    for i in range(28): a = 2 * pi * i / 28; joia(T, CX + cos(a) * .335, CY + sin(a) * .335, .0115, .004, (OCRE, '#1b2b52', CREME), w=LR * .5)
    O = T.em(.40, .430)                                               # (the fan of her headdress)
    plumas(O, -.12, pi + .12, ((.170, .235, 19, ('#24508c', '#1c3a6c'), OCRE2, .062), (.160, .150, 17, (TURQ, CREME), None, .050)), .006, LR)
    [olho_solto(T, .40 + cos(a) * .325, .430 + sin(a) * .325, .0175, .024, LR * .8) for a in np.linspace(.30, pi - .30, 7)]
    # hair, mantle
    for s in (-1, 1):
        f = cv([(.40 + s * x, y) for x, y in ((.02, .66), (.13, .62), (.175, .50), (.185, .36), (.205, .22), (.190, .10), (.105, .10), (.09, .30))], 8); T.forma(f, '#1f1a22', .016, .022, .05, linha=l)
        with T.dentro(f):
            T.mancha(mo.fita(ab([(.40 + s * x, y) for x, y in ((.055, .66), (.138, .57), (.150, .42), (.158, .26), (.150, .08))]), [.03, .040, .036, .034, .03]), '#e4ddd0')
            [T.linha(ab([(.40 + s * (.10 + d), .62), (.40 + s * (.150 + d), .45), (.40 + s * (.150 + d), .10)]), [.001, .0035, .002], '#6a6880', .4) for d in (-.040, -.022, .0, .016, .034)]
    pescoco(T, (.40, .13), (.40, .30), .165, esc(pele, .12), .014, LR)
    M = [(.0, -.05), (.03, .06), (.10, .135), (.20, .175), (.305, .190), (.40, .105), (.495, .190), (.60, .175), (.70, .135), (.77, .06), (.80, -.05)]; f = cv(M, 8)
    pano(T, f, '#26477e', ([(.24, .175), (.20, .08), (.17, -.05)], [(.31, .18), (.33, .08), (.33, -.05)], [(.56, .175), (.60, .08), (.63, -.05)], [(.49, .18), (.47, .08), (.47, -.05)]),
            .020, LR, .018, .06, .018)
    with T.dentro(f):
        [olho_solto(T, x, y, .017, .040, LR * .8) for x, y in ((.105, .075), (.180, .125), (.165, .010), (.270, .040), (.695, .075), (.620, .125), (.635, .010), (.530, .040), (.085, -.01),
                (.715, -.01))]
    e = ab([(.285, .205), (.335, .140), (.40, .098), (.465, .140), (.515, .205)], 10)
    colar(T, [(.268, .200), (.320, .120), (.40, .078), (.480, .120), (.532, .200)], .040, .040, LR, 7, (TURQ, OCRE, '#24508c'), .040)
    # the face, a night of small stars painted over the cheeks
    def noite(h):
        h.mancha(cv([(-.4, -.02), (-.24, -.045), (-.10, -.055), (0, -.03), (.10, -.055), (.24, -.045), (.4, -.02), (.4, -.17), (.2, -.200), (0, -.165), (-.2, -.200), (-.4, -.17)], 7), '#1f3a6a', .92)
        [h.mancha(bola(s * x, y, r, n=12), CREME) for s in (-1, 1) for x, y, r in ((.115, -.105, .011), (.175, -.085, .008), (.215, -.135, .013), (.270, -.090, .008), (.300, -.140, .010),
                (.150, -.158, .008))]
        h.linha(ab([(0, -.40), (0, -.53)]), .016, '#1f3a6a')
    H = T.em(.40, .455); H = T.em(.40, .455, k); w = LR / k
    for s in (-1, 1):
        H.forma(cv([(s * .33, .13), (s * .41, .12), (s * .43, .0), (s * .385, -.13), (s * .33, -.11)], 6), pele, .020, .012, .02, linha=(w, TINTA))
    rosto_vivo(H, k, pele, .024, riso=.75, torto=.6, palpebra=1., idade=1., alta=(0., .9), pint=noite, olho='#7a4a1e')
    for s in (-1, 1):
        H.ouro(bola(s * .435, -.135, .098, n=40), .040, .008, .012, linha=(w, TINTA))
        H.forma(bola(s * .435, -.135, .066, n=36), '#1f3a6a', .046, .003, .008, linha=(w * .8, TINTA))
        H.ouro(mo.via(mo.poe([(cos(a) * (.052 if i % 2 == 0 else .024), sin(a) * (.052 if i % 2 == 0 else .024)) for i, a in enumerate(np.arange(16) * pi / 8)], s * .435, -.135), True),
                .049, .004, .004, linha=(w * .5, TINTA))
        [H.ouro(bola(s * .435 + d, -.262 - .02 * (d == 0), .020, .028, 0, 16), .040, .005, .008, linha=(w * .7, TINTA)) for d in (-.050, 0, .050)]
    # the parting, the band with the great star
    for s in (-1, 1):
        f = cv([(0, .555), (s * .16, .55), (s * .32, .43), (s * .405, .20), (s * .375, .06), (s * .335, .19), (s * .235, .335), (s * .11, .425), (0, .455)], 8)
        H.forma(f, '#1f1a22', .050, .014, .03, linha=(w, TINTA))
        [H.linha(ab([(s * .03, .53 - i * .02), (s * (.20 - i * .02), .47 - i * .035), (s * (.36 - i * .012), .20 - i * .02)]), [w * .4, w * 1.1, w * .4], '#6a6880', .3) for i in range(3)]
        H.linha(ab([(s * .02, .490), (s * .19, .425), (s * .355, .19)]), [.010, .040, .016], '#e4ddd0', .3)
    B = ab([(-.40, .345), (-.22, .500), (0, .555), (.22, .500), (.40, .345)], 10); H.forma(mo.fita(B, .115), '#1f3a6a', .060, .016, .03, linha=(w, TINTA))
    H.linha(B + [0, .040], .014, OCRE2); H.linha(B - [0, .040], .014, OCRE2)
    [joia(H, p[0], p[1], .034, .074, (TURQ, CREME, OCRE), w=w * .7) for i, (p, a) in enumerate(ao_longo(B, 7)) if i != 3]
    E = [(cos(a) * (.135 if i % 2 == 0 else .062), sin(a) * (.135 if i % 2 == 0 else .062)) for i, a in enumerate(np.arange(16) * pi / 8 + pi / 2)]
    H.ouro(mo.poe(E, 0, .555), .076, .010, .018, linha=(w, TINTA)); H.forma(bola(0, .555, .050, n=30), CREME, .086, .006, .015, linha=(w * .8, TINTA))
    H.mancha(bola(0, .550, .020, n=16), TINTA)
    return acaba(T, .5)


FAZ = dict(tochtli=tochtli, xoco=xoco, itzli=itzli, citlali=citlali)
if __name__ == '__main__': banca('asteca', FAZ, onde='gente')
