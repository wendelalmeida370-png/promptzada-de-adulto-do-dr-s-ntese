# asteca_a: the kit of the Aztec tablets' people (membro_, braco_, perna_, mao, pe, cara, cabelo, brinco, pano, barra, avental, colar, pulseira, plumas,
# mosaico, cobra …; joints in metres of the sheet, a head, a hand, a foot a unit long, heights always in metres) and ten pictures, eight gods and two warriors.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import carta
from asteca_liso import *
from asteca_figuras import *
import asteca_gente as ag
import asteca_figuras as af
from contextlib import contextmanager

LN = .0044                                                            # (the line of a figure, metres of the sheet)
PELES = dict(cobre='#a8643e', barro='#8a4c2f', mel='#c08050', sol='#b96f3f', noite='#5b382a', azul='#2f7fa6', cal='#e9dfc8', ouro='#d9a441')
NOITE, JADE, JADE2, AGUA_, AGUA2_, ROSA2 = '#1f2c4a', '#1f8a6a', '#6cc49a', '#2a8f9d', '#9ad3c8', '#e58f8a'
PRATA, OBSID, OSSO = '#cfd3cf', '#23222b', '#efe4c8'
esc = lambda c, k=.3: mix(c, TINTA, k)
cla = lambda c, k=.3: mix(c, '#fff4da', k)
vet = lambda *p: np.array(p, float)
ang = lambda a, b: atan2(b[1] - a[1], b[0] - a[0])


# ------------------------------ limbs ------------------------------
def osso(P, canto=.20, n=14):
    """The middle line of a limb through its joints: straight bones, a short bend at each → points, and where each lies (0 the first joint, 1 the second…)."""
    P = [np.asarray(p, float) for p in P]; pts, us = [P[0]], [0.]
    for i in range(1, len(P) - 1):
        a, b, c = P[i] + (P[i - 1] - P[i]) * canto, P[i], P[i] + (P[i + 1] - P[i]) * canto
        for t in np.linspace(0, 1, 9): pts.append(a * (1 - t) ** 2 + 2 * b * t * (1 - t) + c * t * t); us.append(i - canto + 2 * canto * t)
    pts.append(P[-1]); us.append(len(P) - 1.); Q, U = [pts[0]], [us[0]]
    for a, b, u, v in zip(pts[:-1], pts[1:], us[:-1], us[1:]):
        m = max(1, int(np.hypot(*(b - a)) / .008))
        for k in range(1, m + 1): Q.append(a + (b - a) * k / m); U.append(u + (v - u) * k / m)
    return np.array(Q), np.array(U)


def sombreia(L, f, cor, lado, w, som=.22, luz=.24):
    """The shade of a rounded thing on the side away from the light, a gleam along the other (lado: where the light is; w: how thick the thing is)."""
    p = f if isinstance(f, skia.Path) else mo.via(np.asarray(f, float), True); n = np.asarray(lado, float); n = n / max(np.hypot(*n), 1e-6)
    def lua(d): q = skia.Path(p); q.offset(float(n[0] * d * w), float(n[1] * d * w)); return skia.Op(p, q, skia.PathOp.kDifference_PathOp)
    with L.dentro(p):
        if som: L.mancha(lua(.26), esc(cor, .5), som); L.mancha(lua(.13), esc(cor, .5), som * .8)
        if luz: L.mancha(lua(-.12), cla(cor, .5), luz)


def inteiro(P):
    """The outline of a bent ribbon without the little loop it makes inside its bend."""
    p = P if isinstance(P, skia.Path) else mo.via(np.asarray(P, float), True); p.setFillType(skia.PathFillType.kWinding); q = skia.Simplify(p); return q if q is not None else p


def membro_(L, P, W, cor, z=.014, bojo=None, ln=LN, red=.008, omb=.022, luz=1, som=.22, pontas=(1, 1), canto=.20):
    """A limb: joints P, widths W [(u, w) …] along them (u: 0 the first joint, 1 the next), bojo [(u, d) …]: how far the flesh leans to its left.
    luz: the side the light is on (+1 left of its way) → its outline, its middle line and the places along it."""
    C, U = osso(P, canto); w = np.interp(U, *zip(*W)); T = np.gradient(C, axis=0); T /= np.maximum(np.hypot(*T.T)[:, None], 1e-9); N = np.stack([-T[:, 1], T[:, 0]], 1)
    if bojo: C = C + N * np.interp(U, *zip(*bojo))[:, None]
    f = inteiro(mo.fita(C, w, pontas)); L.forma(f, cor, z, red, omb, linha=(ln, TINTA)); base = cor if isinstance(cor, str) else cor[0]
    sombreia(L, f, base, (N * luz).mean(0), float(np.max(w)), som)
    L.risco(f, ln, TINTA, .5)
    return f, C, U, w, N


def braco_(L, S, E, M, g, cor, z=.018, luz=1, ln=LN, **k):
    """An arm: shoulder, elbow, wrist; g: how thick at the shoulder → the angle of the forearm."""
    f, C, U, w, N = membro_(L, (S, E, M), [(0, g * 1.12), (.22, g * 1.16), (.55, g), (.88, g * .80), (1.08, g * .82), (1.30, g * .88), (1.65, g * .68), (2, g * .50)], cor, z, None, ln, luz=luz, **k)
    base = cor if isinstance(cor, str) else cor[0]
    q = lambda u, d: np.array([np.interp(u, U, C[:, 0]), np.interp(u, U, C[:, 1])]) + np.array([np.interp(u, U, N[:, 0]), np.interp(u, U, N[:, 1])]) * d * g
    L.linha(ab([q(.30, -.36 * luz), q(.52, -.10 * luz), q(.78, -.12 * luz)]), [ln * .3, ln * .9, ln * .3], esc(base, .6))
    L.linha(ab([q(1.12, .12 * luz), q(1.35, .08 * luz), q(1.62, .12 * luz)]), [ln * .3, ln * .8, ln * .2], esc(base, .6))
    return ang(E, M)


def perna_(L, H, K, A, g, cor, z=.014, tras=1, luz=1, ln=LN, **k):
    """A leg: hip, knee, ankle; g: the thigh's thickness; tras: the side the calf is on (+1 left of its way down) → the angle of the shin."""
    f, C, U, w, N = membro_(L, (H, K, A), [(0, g * 1.10), (.35, g), (.80, g * .70), (1.0, g * .68), (1.15, g * .62), (1.40, g * .70), (1.72, g * .44), (2, g * .34)], cor, z,
        [(0, 0), (1.05, 0), (1.38, g * .10 * tras), (1.7, g * .03 * tras), (2, 0)], ln, luz=luz, **k)
    base = cor if isinstance(cor, str) else cor[0]
    q = lambda u, d: np.array([np.interp(u, U, C[:, 0]), np.interp(u, U, C[:, 1])]) + np.array([np.interp(u, U, N[:, 0]), np.interp(u, U, N[:, 1])]) * d * g
    L.linha(ab([q(.45, -.14 * tras), q(.70, -.22 * tras), q(.88, -.14 * tras)]), [ln * .3, ln * .9, ln * .3], esc(base, .6))
    L.linha(ab([q(1.02, -.20 * tras), q(1.08, -.02), q(1.04, .14 * tras)]), [ln * .3, ln * .8, ln * .3], esc(base, .6))
    L.linha(ab([q(1.22, .10 * tras), q(1.45, .16 * tras), q(1.66, .04 * tras)]), [ln * .3, ln * .9, ln * .3], esc(base, .6)); return ang(K, A)


def mao(L, jeito='punho', cor=PELES['cobre'], ln=LN, z=.024, unhas=True):
    """A hand, a unit from the wrist (the origin) to the finger tips, going along +x, its thumb up (+y).
    punho: closed round a shaft that crosses it at x = .50, upright; aberta: held up, the fingers a little spread; concha: under a thing, the palm up;
    pinca: thumb and forefinger meet at (.92, .10) on something thin; plana: laid flat over a thing."""
    k = L.k; l = (ln / k, TINTA); s = esc(cor, .55); h = lambda pts: cv(pts, 7); un = lambda x, y, r, g=0.: unhas and L.mancha(bola(x, y, r, r * .70, g, 12), cla(cor, .55))
    def dedo(P, w, dz=.004, unha=None):
        f = mo.fita(ab(P, 9), w, (1, 1)); L.forma(f, cor, z + dz, .005, .010, linha=l); q = ab(P, 9); e, d = q[-1], q[-1] - q[-4]; a = atan2(d[1], d[0])
        unhas and unha is not False and L.mancha(bola(e[0] - cos(a) * w[-1] * .05, e[1] - sin(a) * w[-1] * .05, w[-1] * .30, w[-1] * .24, a, 12), cla(cor, .55)); return f
    if jeito == 'punho':
        L.forma(h([(-.08, -.17), (.14, -.24), (.40, -.38), (.62, -.40), (.72, -.10), (.70, .28), (.48, .40), (.26, .36), (.10, .22), (-.08, .18)]), cor, z, .008, .016, linha=l)
        for i, (y, x0, x1, w) in enumerate(((-.335, .44, .80, .170), (-.150, .38, .88, .195), (.050, .36, .91, .205), (.245, .38, .87, .200))):
            dedo([(x1 - .02, y + .01), ((x0 + x1) / 2, y + .015), (x0, y)], [w * .92, w, w * .90], .005 + .0004 * i)
        dedo([(.06, .20), (.24, .40), (.44, .44), (.62, .40)], [.22, .23, .19, .17], .0085)
    elif jeito == 'aberta':
        for b, (a, c, w) in enumerate(((-.42, .40, .135), (-.17, .50, .150), (.05, .54, .155), (.27, .49, .150))):
            o = vet(.46, -.215 + b * .145); e = o + vet(cos(a), sin(a)) * c; dedo([o - vet(.08, 0), o + (e - o) * .5 + vet(.012, -.012), e], [w * 1.08, w, w * .80], .002 + .0004 * b)
        dedo([(.14, .14), (.30, .36), (.40, .56)], [.22, .17, .125], .002)
        L.forma(h([(-.08, -.16), (.12, -.20), (.36, -.30), (.52, -.27), (.56, .0), (.52, .27), (.34, .30), (.12, .22), (-.08, .17)]), cor, z + .004, .008, .02, linha=l)
        L.linha(ab([(.16, .20), (.28, .06), (.24, -.12)]), [.012, .035, .010], s); L.linha(ab([(.50, .20), (.40, .02), (.46, -.18)]), [.010, .026, .010], s)
    elif jeito == 'concha':
        for b, (y, c) in enumerate(((.10, .92), (.035, .99), (-.035, 1.0), (-.11, .93))): dedo([(.30, y - .06), (.62, y - .10), (c, y + .10)], [.17, .155, .115], .001 + .0012 * b)
        L.forma(h([(-.08, -.16), (.20, -.27), (.46, -.27), (.56, -.10), (.46, .06), (.20, .16), (-.08, .17)]), cor, z + .005, .008, .02, linha=l)
        dedo([(.12, .12), (.28, .30), (.46, .38)], [.20, .165, .125], .007)
    elif jeito == 'pinca':
        for b, (y, r) in enumerate(((-.30, .30), (-.18, .36), (-.05, .40))):
            dedo([(.40, y * .8), (.40 + r, y - .02), (.36 + r * .8, y - .17), (.36, y - .13)], [.16, .155, .14, .12], .002 + .0008 * b, False)
        L.forma(h([(-.08, -.16), (.12, -.22), (.38, -.30), (.50, -.16), (.48, .14), (.30, .22), (.12, .20), (-.08, .17)]), cor, z + .004, .008, .02, linha=l)
        dedo([(.40, .06), (.66, .20), (.90, .12)], [.17, .155, .105], .0055); dedo([(.16, .10), (.42, .02), (.66, -.02), (.90, .06)], [.20, .18, .15, .105], .0075)
    else:                                                             # (plana: seen from its back, the fingers together)
        for b, (y, c, w) in enumerate(((-.21, .80, .145), (-.075, .95, .155), (.07, 1.0, .16), (.215, .92, .155))):
            dedo([(.44, y), (.70, y * .95), (c, y * .80)], [w * 1.06, w, w * .80], .002 + .0004 * b)
        dedo([(.12, .12), (.30, .34), (.50, .42)], [.21, .17, .125], .001)
        L.forma(h([(-.08, -.16), (.12, -.20), (.38, -.29), (.54, -.26), (.57, .0), (.54, .29), (.36, .31), (.12, .21), (-.08, .17)]), cor, z + .004, .008, .02, linha=l)
        [L.linha([(.50, y), (.57, y)], .030, s) for y in (-.18, -.05, .08, .21)]


def pe(L, cor=PELES['cobre'], tira=VERM, ln=LN, z=.016, sola='#d9b26a'):
    """A foot in its sandal, a unit from the heel to the toe, the ankle at the origin, the toes along +x: the heel-guard of its colour, the knot over the instep."""
    l = (ln / L.k, TINTA)
    L.forma(cv([(-.17, .12), (.15, .14), (.30, -.02), (.56, -.13), (.77, -.18), (.84, -.27), (.80, -.35), (.40, -.36), (-.12, -.36), (-.25, -.30), (-.23, -.08)], 8), cor, z, .008, .018, linha=l)
    for i, x in enumerate((.60, .69, .77)):
        L.linha(ab([(x - .05, -.17 - i * .02), (x, -.24), (x - .02, -.33)]), .022, esc(cor, .6))
        L.forma(cv([(-.30, -.35), (.30, -.36), (.88, -.35), (.90, -.43), (.30, -.45), (-.30, -.44)], 5), sola, z + .002, .004, .006, linha=l)
    G = cv([(-.24, -.36), (-.27, -.10), (-.20, .10), (.02, .08), (.06, -.10), (.0, -.36)], 7); L.forma(G, tira, z + .004, .005, .012, linha=l)
    L.linha(ab([(-.16, -.30), (-.18, -.10), (-.12, .04)]), .035, cla(tira, .45))
    for P in ([(.02, .02), (.18, .05), (.30, -.05)], [(.04, -.14), (.22, -.10), (.40, -.22), (.52, -.35)]): L.linha(ab(P), .085, TINTA); L.linha(ab(P), .055, cla(tira, .20))
    for s in (-1, 1): L.forma(cv([(.27, -.01), (.27 + s * .10, .14), (.27 + s * .22, .12), (.27 + s * .14, -.02)], 6), cla(tira, .2), z + .009, .004, .008, linha=l)
    L.forma(bola(.27, .01, .06), OCRE2, z + .011, .004, .008, linha=l)


# ------------------------------ the head ------------------------------
PERFIL = dict(                                                        # (the front of a face, from the brow's top down to the jaw; each a person)
    nobre=[(.16, .97), (.30, .86), (.375, .72), (.400, .615), (.392, .560), (.470, .475), (.548, .392), (.530, .350), (.432, .330), (.445, .292), (.492, .256), (.474, .226), (.424, .214),
        (.474, .192), (.470, .148), (.412, .122), (.426, .072), (.388, .008), (.27, -.026), (.09, .030), (-.07, .165)],
    moca=[(.14, .97), (.295, .865), (.370, .73), (.384, .62), (.372, .560), (.425, .475), (.484, .402), (.470, .366), (.392, .346), (.402, .308), (.452, .270), (.440, .238), (.394, .226),
        (.444, .206), (.436, .158), (.380, .132), (.392, .082), (.350, .018), (.24, -.012), (.08, .055), (-.07, .20)],
    velho=[(.16, .96), (.31, .86), (.395, .72), (.418, .625), (.385, .565), (.488, .485), (.585, .385), (.560, .335), (.430, .318), (.432, .282), (.468, .250), (.440, .222), (.392, .212),
        (.446, .186), (.446, .146), (.404, .128), (.450, .078), (.430, .006), (.29, -.040), (.10, .020), (-.07, .165)],
    bruto=[(.16, .96), (.33, .85), (.415, .72), (.440, .625), (.415, .570), (.480, .490), (.560, .405), (.555, .345), (.450, .318), (.468, .284), (.520, .248), (.500, .212), (.436, .200),
        (.504, .176), (.500, .128), (.430, .100), (.460, .050), (.424, -.030), (.27, -.070), (.05, -.010), (-.10, .150)])


def cara(H, pele=PELES['cobre'], tipo='nobre', ln=LN, z=.024, pint=None, olho='#5a2f1c', labio=None, brava=0., boca=0., idade=0., fundo=OSSO, baixo=0., sobr=TINTA):
    """A face from the side looking along +x, a unit from the chin to the crown, its neck to be drawn before it. pint(H): the paint over the skin (cut by the
    face); brava: 0 calm … 1 the brow drawn down; boca: 1 open (it speaks, it shouts); idade: 1 the lines of the years; baixo: 1 the eye looks down."""
    k = H.k; w = ln / k; l = (w, TINTA); F_ = cv(PERFIL[tipo] + [(-.13, .34), (-.10, .62), (-.02, .86)], 7); fem = tipo == 'moca'
    H.forma(F_, pele, z, .010, .10 * k, linha=l)
    with H.dentro(F_):
        H.mancha(cv([(-.16, .40), (.02, .32), (.10, .20), (.26, .06), (.46, .02), (.30, -.10), (-.2, -.1)], 7), esc(pele, .45), .26)
        H.mancha(cv([(.38, .56), (.42, .46), (.50, .38), (.40, .35), (.32, .42), (.33, .52)], 6), esc(pele, .45), .16)
        H.mancha(cv([(.20, .90), (.33, .80), (.36, .68), (.22, .72), (.12, .82)], 6), cla(pele, .5), .22)
        H.mancha(bola(.20, .36, .105, .070, .3), cla(pele, .5) if not fem else mix(pele, VERM2, .55), .30)
        if pint: pint(H)
        L1 = labio or mix(pele, '#8c2f28', .55); H.mancha(cv([(.30, .222), (.38, .262), (.46, .282), (.54, .256), (.50, .222), (.40, .216)], 6), L1)
        H.mancha(cv([(.31, .218), (.42, .212), (.54, .200), (.50, .140), (.42, .134), (.35, .170)], 6), cla(L1, .16))
    H.risco(F_, w, TINTA, .5)
    if boca:
        H.forma(cv([(.28, .226), (.40, .246), (.50, .240), (.49, .185), (.40, .168), (.31, .190)], 6), '#4a1614', z + .001, .0, .004, linha=(w * .8, TINTA))
        H.mancha([(.37, .243), (.485, .240), (.480, .222), (.375, .224)], CREME)
    else: H.linha(ab([(.275, .232), (.34, .216), (.42, .220), (.485, .222)]), [w * .5, w * 1.1, w * .8, w * .5], TINTA)
    H.linha(ab([(.455, .345), (.405, .362), (.395, .405), (.430, .436)]), [w * .4, w, w * .9, w * .3], esc(pele, .72)); H.mancha(bola(.462, .358, .026, .013, -.3, 10), TINTA)
    # the eye: the almond seen from the side, the lid heavy over it, the iris at its front
    dy = -.030 * baixo; E = cv([(.115, .530), (.195, .598 - .02 * brava), (.292, .612 - .022 * brava), (.362, .566 + dy * .5), (.338, .510), (.232, .488)], 7)
    H.forma(E, fundo, z + .003, .002, .01, linha=(w * .7, TINTA))
    with H.dentro(E):
        H.mancha(bola(.284, .546 + dy, .056, .062, n=22), olho); H.mancha(bola(.290, .546 + dy, .031, .036, n=16), '#0f0b0a'); H.mancha(bola(.308, .570 + dy, .014, .014, n=10), '#fff6e0')
    H.linha(ab([(.078, .522 - .012 * fem), (.135, .556), (.205, .608 - .02 * brava), (.292, .624 - .024 * brava), (.376, .570)]), [w * .5, w * 1.2, w * 1.9, w * 1.6, w * .7], TINTA)
    H.linha(ab([(.15, .500), (.24, .470), (.33, .492)]), [w * .3, w * .7, w * .3], esc(pele, .7))
    H.linha(ab([(.115, .622), (.205, .664), (.30, .666 - .02 * brava), (.362, .636)]), [w * .3, w * .7, w * .3], esc(pele, .55))
    H.linha(ab([(.070, .705 + .02 * brava), (.17, .765), (.278, .752 - .045 * brava), (.380, .690 - .045 * brava)]), [w * .8, w * (1.6 if fem else 2.8), w * (1.5 if fem else 2.6), w * .8], sobr)
    if brava: H.linha(ab([(.385, .690), (.365, .640), (.385, .600)]), [w * .4, w * .9, w * .4], esc(pele, .7))
    if idade:
        for P in ([(.36, .33), (.29, .27), (.265, .16)], [(.10, .50), (.04, .47), (.0, .42)], [(.10, .54), (.03, .54), (-.03, .51)], [(.15, .82), (.24, .805), (.31, .77)],
                    [(.17, .87), (.24, .86), (.29, .83)], [(.17, .465), (.24, .448), (.31, .468)], [(.34, .10), (.24, .04), (.12, .07)]):
            H.linha(ab(P), [w * .3, w * .9 * idade, w * .3], esc(pele, .62))
    H.linha(ab([(-.03, .22), (.06, .13), (.16, .07)]), [w * .2, w * .7, w * .2], esc(pele, .55))


def pescoco(L, a, b, g, cor, z=.018, ln=LN):
    L.forma(mo.fita(ab([a, b]), [g * 1.25, g, g * 1.02], (0, 0)), cor, z, .007, .02, linha=(ln, TINTA)); L.mancha(mo.fita(ab([a, b]), [g * .5, g * .4], (0, 0)), esc(cor, .5), .18)


def orelha(H, cor, ln=LN, z=.036):
    w = ln / H.k; H.forma(cv([(-.12, .56), (-.03, .60), (.035, .54), (.01, .43), (-.04, .36), (-.10, .40)], 6), cor, z, .004, .008, linha=(w, TINTA))
    H.linha(ab([(-.075, .55), (-.01, .55), (-.03, .45)]), w * .8, esc(cor, .65))


def brinco(H, tipo=0, ln=LN, z=.040, c=(TURQ, CREME, VERM), r=.100, x=-.055, y=.345):
    """The ear's great spool and what hangs from it (tipo 0: nothing, 1: a drop of gold and jade, 2: a tassel of plumes, 3: gold altogether)."""
    w = ln / H.k * .8
    if tipo == 2: [pena(H, (x, y - r * .6), -pi / 2 + d, .34, .075, q, z - .003, 0, (w, TINTA), CREME) for d, q in ((-.22, PLUMA), (.22, VERM2), (0, OCRE))]
    if tipo == 1:
        H.linha([(x, y), (x, y - r * 2.4)], .03, OCRE2); H.ouro(bola(x, y - r * 1.75, r * .34), z, .003, .006, (w, TINTA))
        H.forma(cv([(x, y - r * 2.0), (x + r * .42, y - r * 2.9), (x, y - r * 3.5), (x - r * .42, y - r * 2.9)], 6), JADE, z, .005, .008, linha=(w, TINTA))
    if tipo == 3:
        H.ouro(bola(x, y, r, n=36), z, .005, .010, (w, TINTA)); H.forma(bola(x, y, r * .62), c[0], z + .003, .003, .008, linha=(w, TINTA))
        H.ouro(bola(x, y, r * .30), z + .005, .004, .006, (w, TINTA)); return
    joia(H, x, y, r, z, c, True, .8, w)


def cabelo(H, jeito='curto', cor='#1c1517', ln=LN, z=.020, seed=1):
    """The hair, in the face's measures. atras (before the face): curto, longo, manto (down the back); frente (after it): franja, risca (parted, over the ear),
    chifres (the married woman's: two rolled horns over the brow)."""
    w = ln / H.k; l = (w, TINTA); g = np.random.default_rng(seed); br = mix(cor, '#7d8fa8', .42)
    def massa(P, zz, fios, red=.010):
        f = cv(P, 8); H.forma(f, cor, zz, red, .03, linha=l)
        with H.dentro(f): [H.linha(ab(q), [w * .3, w * .85, w * .3], br, .3) for q in fios]
    if jeito == 'curto':
        massa([(.20, .97), (.02, 1.04), (-.24, .98), (-.42, .78), (-.46, .50), (-.40, .22), (-.26, .10), (-.08, .16), (.02, .40), (.06, .70)], z,
            [[(.10 - i * .05, 1.0 - i * .03), (-.22 - i * .035, .80 - i * .06), (-.30 - i * .02 + i * i * .004, .20)] for i in range(6)])
    if jeito in ('longo', 'manto'):
        y1 = -.55 if jeito == 'longo' else -1.25
        massa([(.20, .97), (.02, 1.05), (-.24, 1.0), (-.44, .80), (-.52, .45), (-.56, .0), (-.60, y1 * .7), (-.50, y1), (-.18, y1 * 1.02), (-.06, y1 * .6), (-.04, .10), (.04, .60)], z,
            [[(.10 - i * .05, 1.0 - i * .03), (-.18 - i * .045, .75 - i * .05), (-.14 - i * .062, .05), (-.16 - i * .058, y1 * .96)] for i in range(7)])
    if jeito == 'franja':
        massa([(.18, 1.0), (.33, .90), (.395, .76), (.33, .735), (.18, .765), (.05, .72), (-.02, .60), (-.12, .56), (-.22, .66), (-.24, .90), (-.06, 1.03)], z,
            [[(-.06, 1.0), (.10 + i * .05, .93 - i * .02), (.06 + i * .055, .77)] for i in range(5)] + [[(-.10, 1.0), (-.10, .80), (-.10 - i * .04, .60)] for i in range(3)], .006)
    if jeito == 'risca':
        massa([(.17, .985), (.30, .90), (.345, .80), (.22, .82), (.09, .73), (.02, .58), (-.02, .40), (-.10, .16), (-.24, .14), (-.36, .50), (-.28, .88), (-.06, 1.03)], z,
            [[(.20, .92), (.02 - i * .045, .84 - i * .01), (-.06 - i * .045, .55), (-.10 - i * .04, .20)] for i in range(6)], .006)
    if jeito == 'chifres':
        massa([(.17, .985), (.31, .88), (.355, .78), (.22, .80), (.09, .72), (.02, .58), (-.04, .42), (-.20, .40), (-.36, .60), (-.28, .90), (-.06, 1.03)], z,
            [[(.20, .92), (.02 - i * .045, .84 - i * .01), (-.12 - i * .04, .48)] for i in range(6)], .006)
        for x, s in ((-.20, -1), (.16, 1)): voluta(H, ab([(x - .10 * s, .90), (x - .02 * s, 1.08), (x + .06 * s, 1.20)]), .20, cor, .9, .12, -s, z + .004, w, br)


# ------------------------------ cloth, jewels, plumes ------------------------------
def pano(L, contorno, cor, pregas=(), z=.016, ln=LN, red=.007, omb=.02, larg=.012, fundo=.22, linha_=.6):
    """A cloth: its outline, and its folds, each a line from where it is held to where it falls — a shadow on one side, a ridge on the other."""
    f = contorno if isinstance(contorno, skia.Path) else mo.via(np.asarray(contorno, float), True); L.forma(f, cor, z, red, omb, linha=(ln, TINTA)); base = cor if isinstance(cor, str) else cor[0]
    with L.dentro(f):
        for P in pregas:
            q = ab(P, 9); n = len(q); T = np.gradient(q, axis=0); T /= np.maximum(np.hypot(*T.T)[:, None], 1e-9); N = np.stack([-T[:, 1], T[:, 0]], 1)
            W = larg * (.35 + .65 * np.linspace(0, 1, n))[:, None]
            L.forma(mo.fita(q + N * W * .5, [larg * .35, larg], (1, 0)), None if fundo is None else mix(base, TINTA, fundo * .5), z + .0005, .003, larg * .6, tom=0)
            L.mancha(mo.fita(q - N * W * .45, [larg * .2, larg * .7], (1, 0)), cla(base, .4), .35); L.linha(q, [ln * .3, ln * linha_ * 1.3, ln * linha_], esc(base, .62), .7)
    L.risco(f, ln, TINTA, .5); return f


def avental(L, P, w0, w1, cor=CREME, z=.030, faixas=((.60, .66, VERM), (.70, .86, TURQ), (.90, .95, VERM)), n=7, ln=LN, franja=.018):
    """The broad end of a sash, hanging along P (from its top down), w0 wide above and w1 below: its folds, its woven bands, its square fringe."""
    Q = ab(P, 12); u = np.linspace(0, 1, len(Q)); T = np.gradient(Q, axis=0); T /= np.maximum(np.hypot(*T.T)[:, None], 1e-9); N = np.stack([-T[:, 1], T[:, 0]], 1); W = w0 + (w1 - w0) * u
    em_ = lambda t, d: np.array([np.interp(t, u, Q[:, k]) + np.interp(t, u, N[:, k]) * d * np.interp(t, u, W) * .5 for k in (0, 1)])
    quad = lambda a, b, x=-1, y=1: np.array([em_(t, x) for t in np.linspace(a, b, 8)] + [em_(t, y) for t in np.linspace(b, a, 8)])
    for i in range(n):
        d = -1 + (i + .5) * 2 / n; p, q = em_(.98, d), em_(.98, d) + T[-1] * franja; L.linha([p, q], w1 / n * .86, TINTA)
        L.linha([p, q], w1 / n * .86 - ln * .9, cla(cor, .3) if i % 2 else faixas[0][2])
    f = quad(0, 1); L.forma(f, cor, z, .007, .014, linha=(ln, TINTA)); [L.linha(np.array([em_(t, d) for t in np.linspace(.04, faixas[0][0], 8)]), ln * .7, esc(cor, .45), .4) for d in (-.45, .1, .55)]
    for a, b, c in faixas:
        L.forma(quad(a, b), c, z + .003, .002, .004, linha=(ln * .7, TINTA))
        if b - a > .10: [L.mancha([em_(a + .02, d - .16), em_((a + b) / 2, d + .16) * 0 + em_(b - .02, d), em_(a + .02, d + .16)], cla(cor, .4)) for d in (-.66, -.22, .22, .66)]


def barra(L, P, larg, faixas, z=.020, ln=LN):
    """A border along a line: faixas [(from, to, colour) …] in parts of its width."""
    P = np.asarray(P, float); W = np.full(len(P), larg / 2)
    for a, b, c in faixas: L.forma(fio(P, W, a * 2 - 1, b * 2 - 1), c, z, .003, larg * .2, linha=(ln * .7, TINTA))


def ao_longo(P, n, m=.5):
    """n places at even steps along a line → [(point, its angle) …]."""
    P = np.asarray(P, float); d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); T = np.gradient(P, axis=0); r = []
    for i in range(n): u = (i + m) / (n - 1 + 2 * m) * d[-1]; r.append((np.array([np.interp(u, d, P[:, 0]), np.interp(u, d, P[:, 1])]), atan2(np.interp(u, d, T[:, 1]), np.interp(u, d, T[:, 0]))))
    return r


def greca_(L, P, n, larg, cor, z=.022, ln=LN):
    """The stepped fret along a line, painted."""
    for p, a in ao_longo(P, n):
        G = L.em(p[0], p[1], larg, a)
        G.forma([(-.5, -.4), (.5, -.4), (.5, -.12), (.22, -.12), (.22, .14), (-.06, .14), (-.06, .40), (-.5, .40)], cor, z, .002, larg * .1, linha=(ln * .5 / larg, TINTA))


def pulseira(L, A, B, g, cor=OCRE, z=.030, ln=LN, ouro=True, contas=JADE):
    """A bracelet across a limb between two points of its axis (its width g)."""
    A, B = vet(*A), vet(*B); m = (A + B) / 2; d = B - A; c = np.hypot(*d); G = L.em(m[0], m[1], 1, atan2(d[1], d[0])); f = caixa(-c / 2, -g / 2, c / 2, g / 2)
    G.ouro(f, z, .005, .008, (ln, TINTA)) if ouro else G.forma(f, cor, z, .005, .008, linha=(ln, TINTA))
    n = max(2, int(g / (c * .62))); [G.forma(bola(0, -g / 2 + g * (i + .5) / n, c * .22, n=14), contas, z + .003, .003, .005, linha=(ln * .6, TINTA)) for i in range(n)]


def joelheira(L, K, a, g, c0=OCRE, c1=(VERM2, CREME), z=.024, ln=LN, comp=.050):
    """The band under a knee with its fringe of plumes (a: which way the shin goes)."""
    G = L.em(K[0], K[1], 1, a); [pena(G, (.006, y), y * -4, comp, g / 5.5, c1[i % len(c1)], z - .002, 0, (ln * .7, TINTA), CREME) for i, y in enumerate(np.linspace(-g * .46, g * .46, 7))]
    G.ouro(caixa(-.012, -g * .56, .012, g * .56), z + .002, .005, .008, (ln, TINTA))
    [G.forma(bola(0, y, .006, n=12), c0 if c0 != OCRE else TURQ, z + .004, .002, .004, linha=(ln * .5, TINTA)) for y in np.linspace(-g * .38, g * .38, 4)]


def colar(L, P, larg=.034, z=.030, ln=LN, contas=6, cores=(PLUMA2, OCRE, VERM2), franja=.045, ouro=True, fora=1):
    """The broad collar along a line (from the back of the neck round to the front): a fringe of plumes under a band of mosaic and ringed discs."""
    P = ab(P, 12); A = ao_longo(P, max(9, int(len(P) / 2.4)), .3)
    for i, (p, a) in enumerate(A): pena(L, p, a - fora * pi / 2, larg * .5 + franja, franja * .48, cores[i % len(cores)], z - .003 + .0003 * (i % 2), 0, (ln * .75, TINTA), CREME)
    f = mo.fita(P, larg, (1, 1)); L.forma(f, TURQ, z, .006, .012, linha=(ln, TINTA)); mosaico(L, f, larg * .20, (TURQ, TURQ2, '#1f7f86', '#3fb0a8'), z + .002, ln * .4); L.risco(f, ln, TINTA, .6)
    [joia(L, p[0], p[1], larg * .38, z + .005, (OCRE, CREME, VERM), ouro, .8, ln * .7) for p, a in ao_longo(P, contas)]


def cravo(L, x, y, r, a0=0., cores=('#e2702a', '#f29a35', '#ffc85a'), z=.03, ln=LN):
    """The flower of the dead and of the feasts, from above: three rounds of cut petals."""
    c = L.em(x, y, r, a0)
    for j, (R, n_) in enumerate(((1, 11), (.70, 9), (.40, 6))):
        a = np.arange(n_ * 3) * 2 * pi / n_ / 3; q = np.where(np.arange(n_ * 3) % 3 == 2, .80, 1.) * R; c.forma(cv(np.stack([np.cos(a) * q, np.sin(a) * q], 1), 3), cores[j], z + .004 * j, .006, .008, linha=(ln * .7 / c.k, TINTA))


def fumaca(T, P, w, r, lado, cor, dentro_, z=.05, volta=1.5, ln=LN):
    """A living breath of smoke along P: born of nothing, it swells, and rolls itself up at its end. w: its greatest width; r: the radius of the roll."""
    P = ab(P, 14); d = P[-1] - P[-3]; a = atan2(d[1], d[0]); c = P[-1] + r * vet(-sin(a), cos(a)) * lado; t = np.linspace(.04, 1, 60); b = a - lado * pi / 2 + lado * t * 2 * pi * volta; R = r * (1 - t) ** .75 + r * .05
    Q = np.vstack([P, np.stack([c[0] + np.cos(b) * R, c[1] + np.sin(b) * R], 1)]); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]); u = s / s[-1]; m = len(P); W = w * np.minimum(1, .06 + u / .30) ** .9 * np.where(
        u > u[m - 1], 1 - .78 * np.clip((u - u[m - 1]) / (1 - u[m - 1]), 0, 1) ** .55, 1.)
    q = np.linspace(0, 1, 110); Q = np.stack([np.interp(q, u, Q[:, k]) for k in (0, 1)], 1); W = np.interp(q, u, W)
    T.forma(mo.fita(Q, W, (0, 0)), cor, z, .012, .026, linha=(ln, TINTA))
    T.linha(Q[8:100], W[8:100] * .34, dentro_)


def colar_(L, P, jeito, larg=.030, z=.030, ln=LN, n=11, fora=1):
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


def mosaico(L, f, passo, cores=(TURQ, TURQ2, '#1f7f86', '#3fb0a8'), z=.020, ln=LN * .4, seed=3, junta=TINTA, red=.0014):
    """Small cut stones set side by side inside an outline, each its own tone and lean."""
    path = f if isinstance(f, skia.Path) else mo.via(np.asarray(f, float), True); b = path.getBounds(); g = np.random.default_rng(seed)
    nx, ny = int((b.right() - b.left()) / passo) + 2, int((b.bottom() - b.top()) / passo) + 2; X = np.arange(nx + 1) * passo + b.left() - passo * .5
    Y = np.arange(ny + 1) * passo + b.top() - passo * .5
    J = np.stack(np.meshgrid(X, Y, indexing='ij'), -1) + g.uniform(-.24, .24, (nx + 1, ny + 1, 2)) * passo
    with L.dentro(path):
        L.mancha(path, junta)
        for i in range(nx):
            for j in range(ny):
                Q = np.array([J[i, j], J[i + 1, j], J[i + 1, j + 1], J[i, j + 1]]); c = Q.mean(0); Q = c + (Q - c) * .86
                L.forma(Q, cores[int(g.integers(len(cores)))], z + g.uniform(0, .0012), red, passo * .3)


def plumas(L, a0, a1, filas, z=.004, ln=LN, dobra=0.):
    """A fan of plumes about the origin in tiers, the long ones behind: filas [(root, length, how many, colours, tip, width) …], each plume with its shaft."""
    for q, (r0, K, n, cores, ponta, larg) in enumerate(filas):
        cores = cores if isinstance(cores, (tuple, list)) else (cores,)
        for i in list(range(0, n, 2)) + list(range(1, n, 2)):
            t = i / max(1, n - 1); a = a0 + (a1 - a0) * t; c = cores[i % len(cores)]
            pena(L, (cos(a) * r0, sin(a) * r0), a, K * (1 + .14 * sin(pi * t)), larg, c, z + q * .003 + .001 * (i % 2), dobra * (1 - 2 * t), (ln * .8, TINTA), ponta, esc(c, .55), .74)


def olho_solto(L, x, y, r, z=.012, ln=LN, cor=VERM):
    """A star, as the scribe writes it: an eye, its lid red."""
    L.forma(bola(x, y, r), CREME, z, .004, r * .5, linha=(ln, TINTA))
    L.forma(cv([(x - r * 1.02, y + r * .1), (x - r * .6, y + r * .95), (x + r * .6, y + r * .95), (x + r * 1.02, y + r * .1), (x, y + r * .30)], 6), cor, z + .003, .003, r * .3,
        linha=(ln * .8, TINTA))
    L.mancha(bola(x, y - r * .18, r * .34), TINTA)


def raios(T, x, y, r0, r1, n, cor, larg=.5, a=0., alfa=1.):
    [T.mancha([(x + r0 * cos(b - w), y + r0 * sin(b - w)), (x + r1 * cos(b - w), y + r1 * sin(b - w)), (x + r1 * cos(b + w), y + r1 * sin(b + w)), (x + r0 * cos(b + w), y + r0 * sin(b + w))], cor,
        alfa) for i in range(n) for b, w in ((a + 2 * pi * i / n, pi / n * larg),)]


def escudo_(L, r, z=.030, ln=LN, desenho=0, campo=OCRE, aro=TURQ, franja=(PLUMA, PLUMA2), comp=.075):
    """The round shield of plumes and gold: its rim a mosaic, its device, the long fringe under it."""
    for i, x in enumerate(np.linspace(-.92, .92, 13)):
        y = -max(.02, 1 - x * x) ** .5 * .9 * r
        pena(L, (x * r, y), -pi / 2 + x * .30, comp * (1.1 - .25 * abs(x)), r * .20, franja[i % len(franja)], z - .006 + .001 * (i % 2), 0, (ln * .8, TINTA), CREME)
    f = bola(0, 0, r, n=60); L.forma(f, aro, z, .008, .016, linha=(ln, TINTA)); mosaico(L, f, r * .085, (aro, cla(aro, .3), esc(aro, .25)), z + .004, ln * .4); L.risco(f, ln, TINTA)
    L.ouro(bola(0, 0, r * .83, n=56), z + .007, .004, .006, (ln, TINTA)); g = bola(0, 0, r * .76, n=54); L.forma(g, campo, z + .009, .006, .03, linha=(ln * .9, TINTA)); return g


# ------------------------------ serpents ------------------------------
def cabeca_cobra(L, cor=PLUMA2, ventre=OCRE, z=.026, ln=LN, boca=.0, sobr=VERM, lingua=True, dentes=True):
    """A rattlesnake's head from the side, a unit from the nape (the origin) to the snout along +x: the pit, the brow's shield, the plates of its lips; boca: 0 shut … 1 the jaws wide."""
    w = ln / L.k; l = (w, TINTA); b = boca
    if lingua:
        P = mo.bez((.70, -.10 - .08 * b), (1.05, -.10 - .12 * b), (1.20, -.02 - .2 * b), (1.38, -.14 - .16 * b), 14)
        L.forma(mo.fita(P, [.055, .05, .045], (0, 0)), VERM2, z - .002, .003, .006, linha=l); e = P[-1]
        [L.forma(mo.fita(ab([e - vet(.02, 0), e + vet(.10, s * .04), e + vet(.20, s * .15)]), [.045, .035, .010], (0, 0)), VERM2, z - .002, .003, .006, linha=l) for s in (-1, 1)]
    J = cv(mo.poe([(-.06, -.20), (.20, -.20), (.60, -.13), (.90, -.13), (.97, -.20), (.88, -.28), (.50, -.36), (.12, -.38), (-.10, -.32)], 0, 0, -.38 * b), 7)
    if b: L.forma(cv([(.05, -.10), (.60, .0), (.92, -.02), (.92 * cos(.38 * b) - .1, -.20 - .34 * b), (.40, -.30 - .10 * b), (.0, -.25)], 6), VINHO, z - .001, .001, .01, linha=l)
    L.forma(J, ventre, z, .008, .02, linha=l); [L.linha(mo.poe([(x, -.15 - .02 * i), (x - .02, -.30)], 0, 0, -.38 * b), w * .8, esc(ventre, .6), .5) for i, x in enumerate((.18, .34, .50, .66))]
    if dentes and b:
        [L.forma(mo.fita(ab([(x, -.05), (x + .03, -.05 - h * .6), (x - .02, -.05 - h)]), [.075, .055, .008], (0, 0)), CREME, z + .002, .003, .008, linha=(w * .8, TINTA)) for x,
            h in ((.78, .30 * b), (.62, .16 * b))]
    C = cv([(-.12, -.18), (-.16, .12), (.0, .27), (.24, .33), (.46, .29), (.66, .20), (.88, .18), (1.02, .08), (1.02, -.06), (.92, -.14), (.62, -.115), (.34, -.13), (.10, -.24)], 8)
    L.forma(C, cor, z + .004, .012, .03, linha=l)
    with L.dentro(C):
        L.mancha(cv([(.06, -.26), (.34, -.15), (.62, -.135), (.92, -.17), (1.1, -.05), (.92, -.04), (.62, -.035), (.34, -.04), (.0, -.12)], 6), cla(cor, .35))
        [L.linha([(x, -.15), (x - .01, -.035)], w * .8, esc(cor, .6), .5) for x in (.22, .36, .50, .64, .78, .90)]
        for i in range(4):
            for j in range(3): L.linha(ab([(-.10 + i * .11 + j * .05, .02 + j * .10), (-.05 + i * .11 + j * .05, .06 + j * .10), (-.02 + i * .11 + j * .05, .0 + j * .10)]), w * .8, esc(cor, .55), .4)
        L.mancha(cv([(.05, .22), (.30, .30), (.60, .20), (.90, .17), (.70, .13), (.40, .20)], 6), cla(cor, .5), .4)
    L.mancha(bola(.93, .06, .024, .017), TINTA); L.linha(ab([(.0, -.12), (.18, -.02), (.34, .02)]), [w * .5, w * 1.6, w * .5], esc(cor, .7))
    L.forma(bola(.50, .085, .082, .076), OCRE2, z + .012, .006, .012, linha=l); L.mancha(bola(.505, .085, .022, .062), TINTA); L.mancha(bola(.475, .115, .014), '#fff6e0')
    L.forma(cv([(.32, .14), (.40, .22), (.54, .225), (.68, .14), (.72, .10), (.60, .145), (.46, .165)], 6), sobr, z + .016, .005, .01, linha=l)


def cobra(L, P, W, cor=PLUMA2, ventre=OCRE, marca=VERM, z=.014, ln=LN, lado=1, guizo=True, cabeca_=0., passo=1.5, sobr=VERM, lingua=True, boca=.0):
    """A rattlesnake along P (from the tail to the neck), W its half width: diamonds down its back, scales between, the belly's plates at the side told; cabeca_: how big the head is (0: none)."""
    P = np.asarray(P, float); d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); t = d / d[-1]
    ww = np.array([W * min(1, .35 + u * 3.5) for u in t]) if guizo else np.full(len(P), W); f = fio(P, ww, -1, 1); L.forma(f, cor, z, .010, W * .8, linha=(ln, TINTA))
    A = lambda s, m=.5: ao_longo(P, max(3, int(d[-1] / (W * s))), m)
    with L.dentro(f):
        L.mancha(fio(P, ww, -lado * 1.05, -lado * .62), ventre); L.linha(fio(P, ww, -lado * .62), ln * .7, TINTA, .5)
        for p, a in A(.55): n = vet(-sin(a), cos(a)) * -lado; L.linha([p + n * W * .62, p + n * W * 1.05], ln * .6, esc(ventre, .7), .5)
        for i, (p, a) in enumerate(A(.62)):
            for j in (-.35, 0, .35, .7):
                o = p + vet(-sin(a), cos(a)) * lado * W * (j + .17 * (i % 2)); q = np.linspace(-1.4, 1.4, 6)
                L.linha(np.stack([o[0] - np.cos(q + a) * W * .20, o[1] - np.sin(q + a) * W * .20], 1), ln * .5, esc(cor, .55), .3)
        for p, a in A(passo):
            G = L.em(p[0], p[1], W, a); o = lado * .18; G.forma([(-.62, o), (0, o + .56), (.62, o), (0, o - .56)], marca, z + .0015, .003, .008, linha=(ln * .7 / W, TINTA))
            G.forma([(-.30, o), (0, o + .27), (.30, o), (0, o - .27)], CREME, z + .002, .002, .004, linha=(ln * .5 / W, TINTA))
    L.risco(f, ln, TINTA)
    if guizo:
        a = ang(P[1], P[0]); G = L.em(P[0][0], P[0][1], W * .8, a)
        [G.forma(bola(.2 + i * .42, 0, .34, .62 - i * .10, n=18), (OCRE, OCRE2)[i % 2], z + .001 * (4 - i), .004, .006, linha=(ln / W / .8, TINTA)) for i in range(4, -1, -1)]
    if cabeca_:
        a = ang(P[-3], P[-1]); cabeca_cobra(L.em(P[-1][0], P[-1][1], cabeca_, a, False) if lado > 0 else L.em(P[-1][0], P[-1][1], cabeca_, a + pi, True), cor, ventre, z + .006, ln, boca, sobr, lingua)


# ------------------------------ the pictures ------------------------------
def _xiuh(T, P, W, z):
    """The serpent of fire, thrown: a body of joints of turquoise and gold, flames down its back, the star's tail."""
    A = ao_longo(P, 11, .4); L = T.em(0, 0)
    for i, (p, a) in enumerate(ao_longo(P, 12, .3)):
        for s in (1,):
            o = p + vet(-sin(a), cos(a)) * W * .8 * s
            voluta(T.em(o[0], o[1], 1, a + 1.95), ab([(0, 0), (.022, .006), (.042, .002)]), .026, (VERM2, OCRE2)[i % 2], 1.1, .016, -1, z - .003, LN * .85, (OCRE2, VERM)[i % 2])
    p, a = P[0], ang(P[1], P[0]); G = T.em(p[0], p[1], 1, a)
    [pena(G, (.0, y), y * 14, .085, .026, c, z - .002, 0, (LN * .8, TINTA), CREME) for y, c in ((-.034, VERM2), (.034, VERM2), (-.017, OCRE), (.017, OCRE), (0, TURQ))]
    for i, (p, a) in enumerate(A):
        G = T.em(p[0], p[1], W, a); f = [(-.98, -.86), (-.86, -1.0), (.80, -.84), (.92, -.70), (.92, .70), (.80, .84), (-.86, 1.0), (-.98, .86)]
        G.forma(f, VERM if i % 2 else TURQ, z, .008, .012, linha=(LN / W, TINTA))
        if i % 2 == 0: mosaico(G, [(-.8, -.86), (.62, -.72), (.62, .72), (-.8, .86)], .42, z=z + .003, ln=0, red=.001)
        else: G.forma(bola(-.05, 0, .42), CREME, z + .004, .003, .006, linha=(LN * .8 / W, TINTA)); G.mancha(bola(-.05, 0, .20), TINTA)
        G.ouro([(.62, -.80), (.95, -.76), (.95, .76), (.62, .80)], z + .004, .004, .005, (LN * .8 / W, TINTA))


def _capacete_colibri(H, l):
    """The helmet: the head of a hummingbird closed over his, its bill a long needle of gold."""
    w = l[0]; G = cv([(.44, .90), (.38, 1.10), (.16, 1.27), (-.14, 1.26), (-.40, 1.06), (-.52, .74), (-.50, .40), (-.36, .16), (-.24, .20), (-.20, .46), (-.10, .68), (.08, .78), (.28, .80)], 8)
    H.forma(G, PLUMA2, .036, .014, .028, linha=l)
    with H.dentro(G):
        for j in range(7):
            for i in range(11):
                x, y = -.62 + i * .115 + .057 * (j % 2), 1.27 - j * .13
                pena(H, (x + .1, y + .05), pi + .55 + i * -.03 + j * .10, .19, .105, (PLUMA2, JADE2, TURQ, PLUMA)[(i * 2 + j) % 4], .037 + .0002 * j, 0, (w * .55, TINTA), None)
    H.risco(G, w, TINTA); H.forma(cv([(.05, .84), (.22, .86), (.40, .88), (.42, .80), (.26, .76), (.06, .74)], 6), VERM2, .044, .004, .008, linha=l)
    H.ouro(cv([(.38, 1.05), (.70, 1.00), (1.10, .98), (1.62, 1.00), (1.10, .93), (.70, .88), (.42, .86)], 7), .042, .008, .012, l)
    H.linha(ab([(.44, .955), (.80, .945), (1.45, .985)]), .018, TINTA, .8)
    joia(H, .20, 1.03, .092, .044, (CREME, OCRE, TINTA), False, .8, w * .8); H.mancha(bola(.225, 1.055, .017), '#fff6e0')


def huitzilopochtli():
    """The sun that was born armed: he throws the serpent of fire from the mountain of the serpent."""
    T = nova('#e9b84c', 11); T.pena = .30; T.mancha(caixa(-1, -1, 2, 2), ('#f3cf72', '#d98c2f', (.42, .50), .70))
    raios(T, .42, .50, .20, 1.2, 18, '#f7dd94', .5, .06, .75); T.mancha(bola(.42, .50, .335, n=90), '#d9622f'); T.mancha(bola(.42, .50, .318, n=90), '#f2c55e')
    T.mancha(bola(.42, .50, .270, n=90), '#f8e2a4')
    for i in range(20): T.mancha(mo.poe([(.278, -.014), (.312, 0), (.278, .014)], .42, .50, 2 * pi * (i + .5) / 20), VERM if i % 2 else '#e08a32')
    # the mountain of the serpent
    M = cv([(-.10, -.05), (-.04, .08), (.10, .118), (.24, .138), (.42, .145), (.60, .138), (.74, .110), (.90, .06), (.92, -.05)], 9); T.forma(M, '#2c7d56', .004, .012, .05, linha=(LN, TINTA))
    with T.dentro(M):
        for i in range(-3, 24):
            for s in (-1, 1): T.linha([(i * .05, -.05), (i * .05 + s * .22, .22)], .0045, PLUMA3, .5)
        for j in range(6):
            for i in range(20): T.mancha(bola((i + .5 * (j % 2)) * .05 + .0, .006 + j * .0307, .0055, .008, n=10), (OCRE2, CREME, TURQ2)[(i + j) % 3])
    for s, x, y, g in ((1, .60, .058, .32), (-1, .20, .058, -.32)): cobra(T, ab([(x - s * .16, -.02), (x - s * .06, .035), (x, y)], 8), .040, JADE, OCRE, VERM, .016, LN, s, False, .150, boca=.75)
    pele = PELES['azul']; vs = '#e8c04a'
    # the plumes of the helmet, streaming down his back
    plumas(T.em(.335, .660), 2.95, 4.35, ((.03, .240, 9, (PLUMA, PLUMA2), OCRE2, .044), (.03, .155, 8, (TURQ, AZUL), CREME, .036), (.02, .085, 7, (VERM2, OCRE), None, .028)), .004, LN, -.30)
    # the far leg, the far arm
    a = perna_(T, (.39, .300), (.565, .288), (.530, .162), .108, esc(pele, .16), .008, -1, 1); pe(T.em(.530, .162, .118, .0), esc(pele, .16), VERM, z=.010); joelheira(T, (.561, .256), a, .068)
    braco_(T, (.44, .505), (.550, .455), (.600, .420), .070, esc(pele, .16), .010)
    a = perna_(T, (.345, .300), (.245, .226), (.140, .164), .114, pele, .014, -1, 1); pe(T.em(.140, .164, .120, -.10), pele, VERM); joelheira(T, (.222, .208), a, .072)
    # the sleeveless coat of white cotton, the kilt of plumes, the belt of jewels
    B = [(.292, .530), (.345, .552), (.440, .548), (.482, .505), (.468, .430), (.452, .350), (.455, .285), (.282, .285), (.290, .360), (.280, .440), (.268, .495)]
    pano(T, cv(B, 8), '#f1e6cc', ([(.330, .50), (.345, .42), (.335, .31)], [(.400, .50), (.405, .42), (.398, .31)], [(.445, .49), (.440, .42), (.432, .33)],
        [(.300, .47), (.310, .40), (.302, .32)]), .014, LN, .014, .05, .016)
    for j, (y, n, c, p) in enumerate(((.232, 10, (PLUMA, PLUMA2), OCRE2), (.258, 9, (VERM2, OCRE), CREME))):
        [pena(T, (x, y + .055), -pi / 2 + (x - .37) * 2.6, .078, .030, c[i % 2], .018 + .002 * j, 0, (LN * .8, TINTA), p) for i, x in enumerate(np.linspace(.278, .462, n))]
    S = [(.262, .292), (.355, .280), (.468, .300)]; T.forma(mo.fita(ab(S), .048), VERM, .026, .007, .012, linha=(LN, TINTA))
    [joia(T, p[0], p[1], .018, .031, (TURQ, CREME, OCRE), True, .7, LN * .6) for p, a in ao_longo(ab(S), 5)]
    avental(T, [(.400, .295), (.406, .215), (.412, .140)], .056, .088)
    pescoco(T, (.385, .535), (.402, .585), .072, pele); colar(T, [(.292, .533), (.345, .490), (.415, .480), (.474, .518)], .038, .028, contas=5)
    # the serpent of fire, over all of it
    P = ab([(.020, .612), (.095, .622), (.180, .652), (.265, .735), (.375, .790), (.480, .778), (.545, .792)], 16); _xiuh(T, P, .029, .032)
    cabeca_serpente(T.em(.545, .792, .138, -.10), .036, VERM, (OCRE, VERM2), LN / .138)
    H = T.em(.402, .552, .158, -.10); cabelo(H, 'curto')
    cara(H, pele, 'nobre', pint=lambda h: [h.mancha(caixa(-.4, y0, .8, y1), vs) for y0, y1 in ((.02, .10), (.285, .385), (.69, .80))], brava=.8, boca=1); brinco(H, 1)
    _capacete_colibri(H, (LN / .158, TINTA))
    # the shield, the near arm that throws
    g = escudo_(T.em(.640, .385), .125, .032); G = T.em(.640, .385)
    for a in np.arange(5) * 2 * pi / 5 + pi / 2:
        x, y = cos(a) * .054, sin(a) * .054; [pena(G, (x, y), b, .024, .013, CREME, .044, 0, (LN * .5, TINTA)) for b in np.arange(8) * pi / 4 + a]
        G.ouro(bola(x, y, .009), .048, .003, .005, (LN * .6, TINTA))
    a = braco_(T, (.305, .500), (.172, .480), (.196, .580), .084, pele, .034)
    [pena(T, (.250 - i * .012, .445 + i * .004), -pi / 2 - .1 - i * .1, .070, .024, c, .040, 0, (LN * .7, TINTA), CREME) for i, c in enumerate((VERM2, OCRE, PLUMA2))]
    pulseira(T, (.250, .492), (.222, .488), .092, z=.044); pulseira(T, (.184, .540), (.191, .567), .060, z=.044)
    mao(T.em(.196, .584, .108, a + .42), 'punho', pele, z=.042)
    return acaba(T)


# ------------------------------ Tlaloc ------------------------------
def jarro(L, cor='#c8743f', z=.020, ln=LN, cara_=True, cor2=TURQ):
    """One of the four jars, a unit high about its belly, the mouth at +y: on its belly the ringed eyes and the fangs of its lord."""
    w = ln / L.k; l = (w, TINTA); C = cv([(-.15, .34), (-.40, .18), (-.48, -.08), (-.36, -.34), (-.14, -.47), (.14, -.47), (.36, -.34), (.48, -.08), (.40, .18), (.15, .34)], 8)
    L.forma(bola(0, .50, .25, .07), '#3a2018', z - .002, .002, .01, linha=l); L.forma(C, (cla(cor, .22), esc(cor, .18), (-.15, .1), .75), z, .016, .045, linha=l)
    with L.dentro(C):
        for y0, y1, c in ((.17, .23, cor2), (.23, .25, CREME), (-.36, -.30, cor2), (-.41, -.38, CREME)): L.forma(caixa(-.6, y0, .6, y1), c, z + .012, .002, .004, linha=(w * .6, TINTA))
    L.risco(C, w, TINTA)
    L.forma(cv([(-.16, .28), (-.14, .40), (-.27, .50), (-.24, .54), (0, .49), (.24, .54), (.27, .50), (.14, .40), (.16, .28), (0, .25)], 6), cla(cor, .12), z + .010, .007, .014, linha=l)
    if cara_:
        for s in (-1, 1):
            L.forma(bola(s * .165, -.02, .125), cor2, z + .016, .005, .008, linha=l); L.forma(bola(s * .165, -.02, .078), CREME, z + .019, .003, .006, linha=(w * .8, TINTA))
            L.mancha(bola(s * .165, -.02, .036), TINTA)
        L.forma(cv([(-.24, -.185), (0, -.155), (.24, -.185), (.22, -.235), (0, -.215), (-.22, -.235)], 6), VERM, z + .016, .004, .006, linha=(w * .8, TINTA))
        [L.forma(cv([(x - .035, -.215), (x + .035, -.215), (x, -.215 - h)], 4), CREME, z + .017, .003, .006, linha=(w * .7, TINTA)) for x, h in ((-.15, .11), (-.05, .08), (.05, .08), (.15, .11))]


def rosto_tlaloc(H, pele, ln=LN, z=.024):
    """The lord of the rain from the front, a unit from chin to crown: rings of serpents round the eyes, the lip that is a scroll, the long fangs."""
    w = ln / H.k; l = (w, TINTA); F_ = cv([(-.36, .98), (-.44, .66), (-.41, .30), (-.27, .03), (0, -.07), (.27, .03), (.41, .30), (.44, .66), (.36, .98)], 8); H.forma(F_, pele, z, .014, .045, linha=l)
    with H.dentro(F_):
        [H.mancha(bola(s * .30, .30, .11, .085), cla(pele, .3), .45) for s in (-1, 1)]; [H.linha(ab([(-.22, y), (0, y + .025), (.22, y)]), [w * .4, w, w * .4], esc(pele, .7)) for y in (.90, .955)]
    H.forma(cv([(-.24, .28), (0, .34), (.24, .28), (.20, .10), (0, .06), (-.20, .10)], 7), '#3c1215', z + .002, .0, .006, linha=l)
    for x, h, g in ((-.185, .30, -.02), (-.065, .20, 0), (.065, .20, 0), (.185, .30, .02)):
        H.forma(mo.fita(ab([(x, .30), (x + g, .30 - h * .55), (x + g * 2.2, .30 - h)]), [.092, .080, .012], (0, 0)), OSSO, z + .008, .005, .010, linha=l)
        H.linha([(x - .012, .24), (x + g - .012, .30 - h * .6)], .012, '#fffaf0')
    for s in (-1, 1): voluta(H, ab([(s * .02, .345), (s * .17, .350), (s * .30, .290), (s * .385, .335)]), .115, VERM2, .95, .085, s, z + .012, w, OCRE2)
    [H.linha(ab([(s * .03, .325), (s * .15, .322), (s * .27, .268)]), [.012, .022, .010], OCRE2) for s in (-1, 1)]
    # the nose: two cords twisted, that run up into the brow
    N_ = np.linspace(0, 1, 40); P0, P1 = (np.stack([s * (.030 + .020 * (1 - N_)) * np.cos(N_ * 2 * pi * 1.5), .37 + N_ * .52], 1) for s in (1, -1))
    H.forma(mo.fita(P0, [.085, .075, .06]), TURQ2, z + .014, .008, .012, linha=l); H.forma(mo.fita(P1, [.085, .075, .06]), OCRE, z + .016, .008, .012, linha=l)
    for a, b in ((0, 14), (27, 40)): H.forma(mo.fita(P0[a:b], .073, (0, 0)), TURQ2, z + .018, .008, .012, linha=(w * .8, TINTA))
    H.forma(cv([(-.10, .40), (-.06, .47), (.06, .47), (.10, .40), (.06, .355), (-.06, .355)], 6), OCRE, z + .020, .008, .014, linha=l)
    [H.mancha(bola(s * .040, .388, .017, .012), TINTA) for s in (-1, 1)]
    for s in (-1, 1):
        c = (s * .205, .635); H.forma(bola(*c, .205, n=50), TURQ, z + .012, .010, .012, linha=l); mosaico(H, bola(*c, .195, n=50), .046, (TURQ, TURQ2, '#1f7f86', '#3fb0a8'), z + .017, ln * .4, 5 + s)
        H.risco(bola(*c, .205, n=50), w, TINTA)
        H.forma(bola(*c, .145, n=44), OCRE2, z + .012, .003, .004, linha=l); H.forma(bola(*c, .118, n=40), '#f8efd8', z + .011, .006, .02, linha=(w * .8, TINTA))
        H.mancha(bola(c[0], c[1] - .012, .066, n=28), '#8c3a22'); H.mancha(bola(c[0], c[1] - .012, .040, n=22), '#120c0c'); H.mancha(bola(c[0] + .024, c[1] + .020, .017, n=12), '#fffaf0')
        with H.dentro(bola(*c, .118, n=40)):
            H.forma(cv([(c[0] - .14, c[1] + .030), (c[0], c[1] + .050), (c[0] + .14, c[1] + .030), (c[0] + .14, c[1] + .2), (c[0] - .14, c[1] + .2)], 5), esc(pele, .15), z + .016, .004, .008, linha=l)


def gotas(T, seed, n, cor, cor2, box=(0, 0, .8, .9), k=.012, alfa=.8):
    """The rain on strings, behind all the rest."""
    g = np.random.default_rng(seed); x0, y0, x1, y1 = box
    for i in range(n):
        x = x0 + (i + .5) * (x1 - x0) / n; y = y1 + g.uniform(0, .1); T.linha([(x, y1 + .1), (x - .012, y0)], .0022, cor2, alfa=alfa * .7)
        while y > y0:
            y -= g.uniform(.07, .13); q = k * g.uniform(.8, 1.25)
            T.forma(cv([(x, y + q * 1.8), (x + q * .8, y - q * .2), (x, y - q), (x - q * .8, y - q * .2)], 6), (cor, cor2)[int(g.integers(2))], .002, .004, .006, linha=(LN * .6, TINTA))


def ondas(T, y, cor=AGUA_, cor2=AGUA2_, n=6, h=.045, z=.020, fundo=-.1, lado=1, w=.8):
    """Water across the foot of a picture: its crest thrown up in curls, its current in lines."""
    x = np.linspace(-.1, w + .1, 160); t = lambda q: y + h * .16 * np.sin(q * 2 * pi * n / w); f = np.vstack([np.stack([x, t(x)], 1), [(w + .1, fundo), (-.1, fundo)]])
    T.forma(f, cor, z, .006, .02, linha=(LN, TINTA))
    with T.dentro(f):
        [T.linha(np.stack([x, t(x) - .017 - i * .021 + .005 * np.sin(x * 34 + i * 1.8)], 1), (.0045, .0028)[i % 2], (cor2, mix(cor, TINTA, .35))[i % 2],
            .3) for i in range(int((y - max(fundo, -.01)) / .021) + 1)]
    for i in range(n):
        c = T.em((i + .5) * w / n, y - .004, 1, 0, lado < 0); voluta(c, ab([(-.050, -.026), (-.020, -.012), (.0, .012), (.004, h * .75)]), .026, cor2, 1.2, .016, -1, z + .004, LN * .9, cor)
    return t


def tlaloc():
    """The lord of the rain pours the jar of the good water; the other three — frost, wind, thunder — stand open round him."""
    T = nova('#8fd0c4', 21); T.pena = .30; T.mancha(caixa(-1, -1, 2, 2), ('#b4e2d2', '#4fa9ab', (.40, .60), .66)); pele = '#2c4c78'; pe_ = '#35588a'
    gotas(T, 4, 15, '#2f8f9f', '#e4f3e6')
    # clouds under the three jars, and what each lets out
    def nuvem_(x, y, k, v=False):
        L = T.em(x, y, k, 0, v)
        [voluta(L, ab(P), w_, c, 1.25, r, s, .006 + q * .002, LN / k, TURQ) for q,
            (P, w_, r, s, c) in enumerate((([(-.10, -.1), (-.34, .0), (-.40, .14)], .24, .13, 1, '#cfe6da'), ([(.10, -.1), (.34, .0), (.40, .12)], .24, .13, -1, '#cfe6da'),
            ([(-.04, -.12), (-.12, .10), (-.08, .24)], .26, .13, 1, CREME)))]
    nuvem_(.115, .435, .19); nuvem_(.690, .455, .19, True); nuvem_(.10, .120, .19)
    G = T.em(.085, .555, .155, .42)                                    # (frost: stars of ice)
    for x, y, r in ((-.10, .80, .17), (.26, .98, .12), (-.42, .98, .11), (.05, 1.26, .10)):
        for a in np.arange(6) * pi / 3 + .2:
            G.linha([(x, y), (x + cos(a) * r, y + sin(a) * r)], .042, TINTA)
            [G.linha([(x + cos(a) * r * .6, y + sin(a) * r * .6), (x + cos(a + s * .5) * r * .95, y + sin(a + s * .5) * r * .95)], .030, TINTA) for s in (-1, 1)]
        for a in np.arange(6) * pi / 3 + .2: G.linha([(x, y), (x + cos(a) * r * .97, y + sin(a) * r * .97)], .022, '#ffffff')
    jarro(G, '#e8ecdf', .014, cor2=AZUL2)
    G = T.em(.715, .570, .155, -.38)                                   # (thunder: the serpent of light)
    for d, c in ((.0, OCRE2), (.30, VERM2)):
        G.forma(cv([(-.10 + d, .45), (.02 + d, .45), (-.06 + d, .72), (.10 + d, .72), (-.10 + d, 1.18), (-.06 + d, .86), (-.22 + d, .86)], 1), c, .010, .004, .006, linha=(LN / .155, TINTA))
    jarro(G, '#d9a441', .014, cor2=VERM)
    G = T.em(.085, .225, .155, .30)
    [voluta(G, ab([(x * .4, .42), (x, .70), (x * 1.3 + .02, .95)]), .13, c, 1.3, .13, s, .010, LN / .155, TURQ) for x, s, c in ((-.22, 1, CREME), (.24, -1, '#cfe6da'))]
    jarro(G, '#6f7f8f', .014, cor2=CREME)
    # the crown of heron's plumes
    C = T.em(.405, .690)
    plumas(C, .02, pi - .02, ((.10, .205, 17, ('#f7f0de', '#e8e2cf'), '#cfe0d8', .050), (.09, .135, 15, (PLUMA, PLUMA2), OCRE2, .042), (.08, .075, 13, (VERM2, OCRE), CREME, .036)), .006)
    # the mantle, the collar, the arms
    M = [(.330, .500), (.205, .455), (.150, .330), (.135, .150), (.125, -.03), (.685, -.03), (.675, .150), (.655, .330), (.600, .455), (.480, .500)]
    f = pano(T, cv(M, 7), '#e6dcc0', ([(.235, .43), (.200, .28), (.185, .02)], [(.285, .44), (.262, .25), (.255, .02)], [(.575, .43), (.612, .28), (.625, .02)],
        [(.525, .44), (.548, .25), (.555, .02)]), .012, LN, .016, .06, .022)
    with T.dentro(f):
        for j in range(12):
            for i in range(15):
                x, y = .11 + (i + .5 * (j % 2)) * .042, .47 - j * .042
                T.forma(cv([(x, y + .013), (x + .008, y - .002), (x, y - .009), (x - .008, y - .002)], 5), (TURQ, AZUL2)[(i + j) % 2], .020, .002, .003, linha=(LN * .5, TINTA))
    for s in (-1, 1):
        e = ab([(.405 + s * .195, .458), (.405 + s * .250, .330), (.405 + s * .268, .150), (.405 + s * .278, -.03)], 12); barra(T, e, .034, ((0, 1, AZUL), (.70, .90, CREME)), .020)
        [T.mancha(bola(p[0] - s * .004, p[1], .0065), OCRE2) for p, a in ao_longo(e, 12)]
    # the river that comes out of the jar
    A_ = cv([(.500, .262), (.535, .300), (.600, .268), (.655, .190), (.700, .080), (.740, -.04), (.420, -.04), (.455, .060), (.505, .150)], 9)
    T.forma(A_, (AGUA2_, AGUA_, (.55, .30), (.58, .03)), .022, .012, .03, linha=(LN, TINTA))
    with T.dentro(A_):
        [T.linha(ab([(.522 + d * .06, .285 - abs(d - .5) * .03), (.545 + d * .105, .190), (.500 + d * .215, .030)]), [.003, .0055, .004], c, .4) for d,
            c in ((.08, '#1f6f80'), (.25, '#e9f6ea'), (.42, '#1f6f80'), (.58, '#e9f6ea'), (.75, '#1f6f80'), (.92, '#e9f6ea'))]
    ondas(T, .070, AGUA_, '#dff1e4', 6, .045, .028)
    for x, y, s, c in ((.27, .028, 1, (OCRE, VERM)), (.52, .022, -1, (VERM2, CREME)), (.11, .026, 1, (VERM2, OCRE))): peixe(T.em(x, y, .085, 0, s < 0), *c, LN * .8 / .085)
    [concha(T.em(x, y, .024, g), 1, .034, LN / .024 * .7) for x, y, g in ((.575, .150, -.5), (.640, .115, .4))]
    colar(T, [(.275, .455), (.330, .415), (.405, .400), (.480, .415), (.535, .455)], .046, .026, contas=7, franja=.05)
    a = braco_(T, (.245, .425), (.170, .285), (.268, .235), .092, pele, .022); pulseira(T, (.216, .262), (.243, .248), .062, z=.034); G = T.em(.405, .285, .270, -1.80)
    jarro(G, '#c8643a', .030, cara_=False, cor2=TURQ); greca_(G, [(-.40, .03), (.40, .03)], 4, .19, OCRE2, .044, LN / .27); greca_(G, [(-.38, -.17), (.38, -.17)], 4, .19, CREME, .044, LN / .27)
    mao(T.em(.272, .234, .098, .10), 'concha', pele, z=.042)
    a = braco_(T, (.570, .430), (.668, .315), (.572, .338), .088, pele, .022, -1); pulseira(T, (.625, .325), (.598, .332), .062, z=.034)
    for a, b, q in ((vet(.222, .378), vet(.206, .350), -1), (vet(.603, .392), vet(.624, .368), 1)):
        [pena(T, b + vet(q * (.022 - i * .016), -.004), -pi / 2 + q * .18, .066, .024, c, .030, 0, (LN * .7, TINTA), CREME) for i, c in enumerate((TURQ, CREME, OCRE))]; pulseira(T, a, b, .100, z=.036)
    mao(T.em(.568, .340, .100, 2.98).em(0, 0, 1, pi, True), 'plana', pele, z=.046)
    # the head
    H = T.em(.405, .480, .215)
    for s in (-1, 1):
        G = H.em(s * .50, .46); [G.forma(mo.fita([(x, -.15), (x * 1.1, -.52)], .062, (0, 1)), c, .024, .004, .006, linha=(LN / .215, TINTA)) for x, c in ((-.07, OCRE), (.0, VERM2), (.07, OCRE))]
        G.ouro(caixa(-.155, -.17, .155, .17), .028, .008, .012, (LN / .215, TINTA)); joia(G, 0, 0, .115, .036, (TURQ, CREME, VERM), False, .8, LN / .215 * .8)
    rosto_tlaloc(H, pele)
    B = ab([(-.47, .93), (-.25, 1.02), (0, 1.055), (.25, 1.02), (.47, .93)], 10); f = mo.fita(B, .20, (0, 0)); H.forma(f, AZUL, .042, .010, .016, linha=(LN / .215, TINTA))
    barra(H, B, .20, ((.0, .16, OCRE), (.84, 1., OCRE)), .046, LN / .215); [joia(H, p[0], p[1], .062, .046, (CREME, TURQ, OCRE), True, .8, LN / .215 * .7) for p, a in ao_longo(B, 7)]
    G = H.em(0, 1.20, .30); G.forma(cv([(-.72, -.42), (-.50, .10), (-.18, .56), (.18, .56), (.50, .10), (.72, -.42)], 8), JADE, .044, .012, .02, linha=(LN / G.k, TINTA))
    joia(G, 0, -.02, .26, .052, (CREME, TURQ, OCRE), True, .8, LN / G.k * .8); [G.mancha(bola(x, y, .06), OCRE2) for x, y in ((-.40, -.24), (.40, -.24), (0, .40))]
    return acaba(T)


# ------------------------------ Tezcatlipoca ------------------------------


@contextmanager
def tingida(**c):
    """The beasts of the walls in other colours while it lasts (COURO, COURO2, MANCHA, CREME, OCRE2 …)."""
    v = {k: getattr(af, k) for k in c}; [setattr(af, k, q) for k, q in c.items()]
    try: yield
    finally: [setattr(af, k, q) for k, q in v.items()]


def espelho_(L, r, z=.028, ln=LN, dentro_=None):
    """The mirror of dark stone: a rim of turquoise, a hoop of gold, the black that shines; dentro_(L): what is seen in it."""
    f = bola(0, 0, r, n=60); L.forma(f, TURQ, z, .010, .014, linha=(ln, TINTA)); mosaico(L, f, r * .13, z=z + .006, ln=ln * .4); L.risco(f, ln, TINTA)
    for a in np.arange(8) * pi / 4: x, y = cos(a) * r * .87, sin(a) * r * .87; L.ouro(bola(x, y, r * .085), z + .012, .004, .006, (ln * .8, TINTA))
    L.ouro(bola(0, 0, r * .74, n=54), z + .008, .005, .006, (ln, TINTA)); g = bola(0, 0, r * .64, n=50)
    L.forma(g, ('#4a4a66', '#0e0d16', (-r * .2, r * .25), r * .9), z + .007, .004, .03, asp=.16, linha=(ln, TINTA))
    with L.dentro(g):
        if dentro_: dentro_(L)
        L.mancha(cv([(-r * .60, r * .1), (-r * .30, r * .52), (r * .02, r * .60), (-r * .22, r * .40), (-r * .44, r * .02)], 7), '#aeb6d8', .45)
    L.risco(g, ln, TINTA)


def fumo(T, P, w, r, lado, cor='#b9b4d2', cor2='#6f6a9c', z=.012, volta=1.35, ln=LN): return voluta(T, ab(P, 12), w, cor, volta, r, lado, z, ln, cor2)


def tezcatlipoca():
    """The Smoking Mirror sits in the night with his mirror for a foot; behind him, and he is it, the jaguar."""
    T = nova('#27355e', 31); T.pena = .30; T.mancha(caixa(-1, -1, 2, 2), ('#4b5f9a', '#18203f', (.56, .52), .62)); g = np.random.default_rng(6)
    for x, y, r in ((.70, .73, .020), (.60, .835, .015), (.715, .585, .014), (.055, .60, .018), (.10, .47, .012), (.735, .43, .013), (.045, .33, .014)): olho_solto(T, x, y, r, .003, LN * .8)
    for i in range(40): x, y = g.uniform(0, .8), g.uniform(.2, .9); T.mancha(bola(x, y, g.uniform(.0015, .0035), n=8), '#e8e6d0', .8)
    # the jaguar of the night, his back an arch over the god
    with tingida(COURO='#4a5b99', COURO2='#364581', MANCHA='#131a35', CREME='#8f9cc8', OCRE2='#ffcf4a'):
        B = cv([(.30, .86), (.14, .76), (.035, .55), (-.03, .30), (-.03, -.05), (.34, -.05), (.36, .25), (.38, .48), (.46, .66)], 9); T.forma(B, '#43538f', .004, .016, .07, linha=(LN, TINTA))
        manchas(T, B, (-.05, -.05, .48, .88), .082, .034, 9, '#7487c9', '#131a35', 1.2); cabeca_onca(T.em(.345, .735, .385, -.10), LN / .385, .008)
    # the ground
    M = cv([(-.1, -.05), (-.1, .085), (.15, .105), (.45, .080), (.70, .095), (.90, .08), (.9, -.05)], 8); T.forma(M, '#5b2a4a', .010, .010, .04, linha=(LN, TINTA))
    [T.linha(ab([(x, .045 + .015 * (i % 2)), (x + .012, .035 + .015 * (i % 2)), (x + .026, .045 + .015 * (i % 2))]), .003, '#a5688a') for i, x in enumerate(np.linspace(.02, .76, 13))]
    pele = '#4a3330'; am = '#e2b23c'
    def listra(f, P, n, larg, cor=am):
        with T.dentro(f):
            for p, a in ao_longo(P, n): T.mancha(mo.fita(ab([p + vet(-sin(a), cos(a)) * -.08, p + vet(cos(a), sin(a)) * .008, p + vet(-sin(a), cos(a)) * .08]), larg, (0, 0)), cor)
        T.risco(f, LN, TINTA)
    # the smoke of the mirror
    for P, w, r, s, c in (([(.665, .27), (.700, .40), (.640, .52), (.665, .625)], .050, .042, 1, '#b9b4d2'), ([(.700, .26), (.755, .36), (.730, .46)], .038, .030, -1, '#8f8ab8'),
                ([(.640, .28), (.590, .36), (.600, .435)], .034, .026, 1, '#8f8ab8')):
        fumo(T, P, w, r, s, c)
    # the farther leg drawn up, the farther arm on its knee, the hand in the smoke
    a = perna_(T, (.300, .150), (.485, .300), (.440, .110), .110, esc(pele, .2), .014, -1); pe(T.em(.440, .115, .115), esc(pele, .2), TURQ, z=.018); joelheira(T, (.476, .262), a, .070)
    a = braco_(T, (.380, .365), (.480, .345), (.560, .425), .070, esc(pele, .15), .020); pulseira(T, (.528, .392), (.546, .410), .048, z=.030)
    mao(T.em(.563, .428, .100, a + .25), 'aberta', esc(pele, .15), z=.028)
    # the mantle of the night behind his back
    pano(T, cv([(.335, .440), (.250, .430), (.165, .330), (.110, .200), (.075, .085), (.200, .070), (.330, .085), (.335, .25)], 8), '#1d1a2a',
        ([(.255, .41), (.190, .28), (.135, .09)], [(.29, .41), (.235, .27), (.195, .085)], [(.315, .40), (.285, .25), (.260, .085)]), .016, LN, .016, .05, .018)
    e = ab([(.250, .430), (.165, .330), (.110, .200), (.075, .085)], 12); barra(T, e, .030, ((0, 1, VERM), (.36, .64, OCRE2)), .026)
    [olho_solto(T, x, y, .013, .028, LN * .7) for x, y in ((.205, .300), (.160, .185), (.245, .195), (.225, .115), (.145, .115), (.265, .300))]
    # the trunk in a coat of dark cotton, the belt
    f = cv([(.290, .425), (.350, .440), (.405, .405), (.405, .310), (.380, .200), (.365, .110), (.215, .105), (.225, .200), (.255, .300), (.262, .380)], 8)
    pano(T, f, '#a12d22', ([(.33, .41), (.335, .30), (.320, .20)], [(.37, .39), (.370, .30), (.350, .20)], [(.29, .38), (.290, .29), (.275, .20)]), .022, LN, .014, .05)
    S = ab([(.268, .190), (.320, .176), (.382, .190)]); T.forma(mo.fita(S, .042), OCRE, .030, .007, .012, linha=(LN, TINTA))
    [joia(T, p[0], p[1], .015, .036, (TURQ, CREME, VERM), False, .7, LN * .6) for p, a in ao_longo(S, 5)]
    # the nearer leg stretched, and at its end the mirror
    P = ((.270, .140), (.455, .165), (.610, .145))
    f, C_, U, w_, N = membro_(T, P, [(0, .125), (.35, .115), (.80, .080), (1., .078), (1.4, .080), (1.75, .050), (2, .042)], pele, .028, [(0, 0), (1.05, 0), (1.4, -.010), (2, 0)])
    listra(f, C_[20:-6], 6, .016); joelheira(T, (.500, .160), -.12, .080, z=.036)
    f = cv([(.225, .195), (.310, .205), (.390, .195), (.402, .130), (.375, .082), (.300, .078), (.215, .080), (.205, .135)], 7)
    pano(T, f, '#a12d22', ([(.29, .19), (.300, .14), (.285, .085)], [(.34, .19), (.352, .14), (.335, .085)]), .034, LN, .010, .03)
    e = ab([(.396, .190), (.402, .130), (.375, .084), (.300, .080), (.215, .082)], 10); barra(T, e, .026, ((0, 1, OCRE2), (.35, .65, TURQ)), .040)
    def visto(L): G = L.em(-.018, -.004, .118); G.z0 = .010; cabeca_onca(G, LN * .8 / .118, .0)
    with tingida(CREME='#efe0b8'): espelho_(T.em(.665, .185), .125, .036, LN, visto)
    # the head: black and yellow across, the mirror at the temple
    pescoco(T, (.340, .420), (.352, .480), .074, pele, .024); colar(T, [(.262, .418), (.320, .380), (.372, .372), (.410, .398)], .034, .034, contas=4)
    G = T.em(.330, .335); G.linha(ab([(-.03, .05), (0, .0), (.04, .045)]), .006, CREME); joia(G, .004, -.012, .032, .036, (CREME, '#d9cdb0', TINTA), False, 1, LN)
    H = T.em(.368, .452, .185, .02); C = H.em(-.10, .88); plumas(C, 1.75, 3.5, ((.05, .95, 7, ('#f4ecd8', '#3a3550'), VERM2, .17), (.05, .50, 7, (VERM2, OCRE), CREME, .13)), .022, LN / .185, -.25)
    cabelo(H, 'curto', z=.024); cara(H, pele, 'nobre', z=.030, pint=lambda h: [h.mancha(caixa(-.4, a, .8, b), am) for a, b in ((-.1, .115), (.300, .435), (.70, .80))], olho='#d9a02c', brava=.55)
    brinco(H, 2, z=.046); cabelo(H, 'franja', z=.040); f = mo.fita(ab([(-.43, .74), (-.22, .88), (.06, .90), (.33, .83)]), .125); H.forma(f, VERM, .046, .008, .014, linha=(LN / .185, TINTA))
    [H.mancha(bola(p[0], p[1], .028), OCRE2) for p, a in ao_longo(ab([(-.40, .76), (-.22, .88), (.06, .90), (.30, .84)]), 8)]
    G = H.em(-.13, .87); fumo(H, [(-.10, 1.0), (-.02, 1.22), (.10, 1.33)], .11, .10, 1, '#d5d0e6', z=.048, ln=LN / .185)
    fumo(H, [(-.18, 1.0), (-.26, 1.20), (-.24, 1.38)], .10, .09, 1, '#b9b4d2', z=.048, ln=LN / .185); G.ouro(bola(0, 0, .165), .052, .006, .008, (LN / .185, TINTA))
    G.forma(bola(0, 0, .115), '#15131d', .056, .003, .02, asp=.16, linha=(LN / .185, TINTA)); G.mancha(cv([(-.08, .01), (-.02, .08), (.03, .085), (-.03, .03)], 5), '#aeb6d8', .7)
    # the nearer arm, resting on the thigh with a flower of the night
    a = braco_(T, (.285, .372), (.205, .255), (.345, .225), .080, pele, .036); pulseira(T, (.290, .238), (.318, .232), .054, z=.048); G = T.em(.400, .230, .062, -.35); G.z0 = .046
    flor(G, 1, '#d9cdee', '#8f8ab8', CREME, .004, LN / .062); mao(T.em(.346, .224, .092, a + .02), 'pinca', pele, z=.046)
    return acaba(T)


# ------------------------------ the warrior of the obsidian blade ------------------------------
def macua(L, ln=LN, z=.030, n=7, cor='#b8794a'):
    """The blade: a unit long, its grip at the origin, up along +y; two rows of dark glass set in the wood, a stepped fret painted down it."""
    w = ln / L.k; l = (w, TINTA)
    for i in range(n):
        y = .17 + i * (.72 / (n - 1))
        for s in (-1, 1):
            L.forma([(s * .055, y - .050), (s * .108, y - .044), (s * .135, y - .010), (s * .118, y + .040), (s * .055, y + .050)], '#2b2a38', z - .002, .004, .012, asp=.14, linha=(w * .8, TINTA))
            L.linha([(s * .075, y - .032), (s * .118, y - .008)], .009, '#9fa6c4'); L.linha([(s * .072, y + .012), (s * .108, y + .026)], .006, '#767c9c')
    L.forma(cv([(-.034, -.16), (.034, -.16), (.036, .06), (.070, .115), (.077, .60), (.080, .84), (.080, .90), (.076, .945), (.050, .968), (0, .972), (-.050, .968), (-.076, .945), (-.080, .90), (-.080, .84), (-.077, .60), (-.070, .115), (-.036, .06)], 5), cor, z, .009, .02, linha=l)
    [L.linha([(x, .14), (x * 1.05, .93)], w * .5, esc(cor, .4), .4) for x in (-.05, .052)]
    for i in range(4):
        y = .20 + i * .19
        L.forma([(-.050, y), (.050, y), (.050, y + .035), (.018, y + .035), (.018, y + .075), (-.018, y + .075), (-.018, y + .115), (-.050, y + .115)], (VERM, TURQ)[i % 2], z + .008, .002, .004,
            linha=(w * .6, TINTA))
    [L.linha([(-.036, y), (.036, y + .022)], .013, VERM) for y in np.linspace(-.125, .035, 6)]; L.forma(bola(0, -.175, .048), OCRE, z + .004, .006, .01, linha=l)


def macuahuitl():
    """The warrior in his quilted cotton: the blade is up, the wind of it still turning."""
    T = nova('#d9713a', 41); T.pena = .30; T.mancha(caixa(-1, -1, 2, 2), ('#f0a04e', '#c24f2b', (.40, .56), .62)); F = T.em(.80, 0, 1, 0, True)
    raios(T, .37, .56, .34, 1.3, 14, '#f6bd6c', .42, .1, .45)
    # the wind the blade leaves
    for r, w, c, a0, a1 in ((.43, .030, '#f8d9a0', .55, 2.35), (.37, .018, '#fbe9c6', .75, 2.30), (.475, .012, '#fbe9c6', .50, 2.0)):
        t = np.linspace(a0, a1, 40); F.linha(np.stack([.40 + np.cos(t) * r, .44 + np.sin(t) * r * .92], 1), [w * .1, w, w * .8, w * .4], c, alfa=.85)
    pele = PELES['cobre']; algodao = '#f1e8d0'
    # far arm, behind the shield
    braco_(F, (.470, .410), (.600, .350), (.600, .270), .088, esc(pele, .15), .008)
    # the body in quilted cotton
    f = [(.235, .420), (.300, .470), (.400, .478), (.490, .455), (.535, .385), (.520, .270), (.510, .150), (.525, -.04), (.205, -.04), (.225, .150), (.222, .270), (.205, .350)]; f = cv(f, 8)
    F.forma(f, algodao, .014, .018, .07, linha=(LN, TINTA))
    with F.dentro(f):
        for i in range(-14, 26):
            for s in (-1, 1): F.linha([(i * .047, -.05), (i * .047 + s * .34, .55)], LN * .8, esc(algodao, .55), .9)
        for i in range(-2, 24):
            for j in range(13): F.linha(ab([(i * .0235, .010 + j * .0415), (i * .0235 + .007, .016 + j * .0415)]), .0022, '#fffaf0', alfa=.0 if (i + j) % 2 else .8)
        F.forma(caixa(.15, -.04, .60, .055), VERM, .022, .006, .012, linha=(LN, TINTA))
        [F.forma(bola(x, .010, .014), CREME, .027, .003, .006, linha=(LN * .7, TINTA)) for x in np.linspace(.22, .52, 9)]
        F.forma(caixa(.15, .055, .60, .072), OCRE, .023, .004, .006, linha=(LN * .8, TINTA))
    F.risco(f, LN, TINTA)
    S = ab([(.216, .185), (.330, .160), (.440, .160), (.522, .185)]); F.forma(mo.fita(S, .052), TURQ, .028, .008, .014, linha=(LN, TINTA))
    barra(F, S, .052, ((.08, .22, CREME), (.78, .92, CREME)), .034); [F.forma(bola(p[0], p[1], .010), VERM, .036, .003, .005, linha=(LN * .7, TINTA)) for p, a in ao_longo(S, 9)]
    avental(F, [(.395, .180), (.400, .070), (.398, -.05)], .078, .118, '#efe2c2', .032, ((.40, .45, VERM), (.50, .66, TURQ), (.71, .76, VERM)))
    pescoco(F, (.375, .455), (.392, .520), .100, pele, .020)
    colar(F, [(.262, .448), (.330, .405), (.410, .392), (.485, .425)], .040, .030, contas=5, cores=(CREME, VERM2, TURQ), franja=.040)
    # the head: young, the hair tied up on the crown, the paint of the campaign
    H = T.em(.80 - .400, .490, .225, .0, True); w = LN / .225; l = (w, TINTA)
    cabelo(H, 'curto', z=.026)
    cara(H, pele, 'bruto', z=.032, pint=lambda h: (h.mancha(cv([(.02, .50), (.40, .46), (.62, .42), (.62, .30), (.40, .33), (.02, .38)], 5), VERM),
        [h.mancha(bola(x, .42 + (x - .1) * -.05, .018), CREME) for x in (.06, .14, .22, .30)], h.mancha(caixa(-.3, -.2, .8, .085), '#2b2426')), brava=.9, boca=1)
    cabelo(H, 'franja', z=.040); orelha(H, pele); brinco(H, 3, z=.048)
    Q = cv([(-.20, .98), (-.26, 1.14), (-.40, 1.28), (-.30, 1.42), (-.06, 1.40), (.08, 1.24), (.04, 1.04)], 8); H.forma(Q, '#1c1517', .038, .012, .03, linha=l)
    with H.dentro(Q): [H.linha(ab([(-.08 + i * .03, 1.0), (-.12 + i * .045, 1.16), (-.24 + i * .07, 1.40)]), [w * .3, w, w * .3], '#4b4a5c', .4) for i in range(-3, 5)]
    [pena(H, (-.10 + x, 1.08), a, .62, .125, c, .034, .25, (w * .8, TINTA), t, esc(c, .5)) for x, a, c, t in ((-.05, 2.75, PLUMA, OCRE2), (.0, 2.35, VERM2, CREME), (.05, 1.98, PLUMA2, OCRE2))]
    H.forma(mo.fita(ab([(-.22, 1.03), (-.08, 1.00), (.07, 1.05)]), .115), VERM, .050, .008, .014, linha=l); H.forma(bola(-.08, 1.01, .042), OCRE2, .056, .004, .006, linha=(w * .7, TINTA))
    H.forma(mo.fita(ab([(-.44, .72), (-.22, .86), (.06, .88), (.36, .80)]), .070), OCRE, .046, .006, .010, linha=l)
    # the shield low in front, the arm that brings the blade over
    G = F.em(.610, .235); g = escudo_(G, .155, .036, campo=VERM, aro=TURQ, franja=(OCRE, CREME), comp=.095)
    with G.dentro(g):
        [G.forma(une(caixa(-.2, y, .2, y + .034), caixa(-.074, y + .032, .074, y + .062), caixa(-.034, y + .060, .034, y + .088)), OCRE2, .050, .004, .006, linha=(LN, TINTA)) for y in (-.105, .012)]
    macua(F.em(.084, .388, .415, -.31), LN, .036); a = braco_(F, (.262, .400), (.182, .278), (.138, .368), .098, pele, .034)
    f = cv([(.215, .455), (.285, .472), (.335, .420), (.310, .340), (.235, .315), (.180, .360)], 7); F.forma(f, algodao, .040, .014, .035, linha=(LN, TINTA))
    with F.dentro(f):
        for i in range(-14, 26):
            for s in (-1, 1): F.linha([(i * .047 + .02, -.05), (i * .047 + .02 + s * .34, .55)], LN * .8, esc(algodao, .55), .9)
    F.linha(ab([(.176, .365), (.230, .318), (.305, .338)]), .016, TINTA); F.linha(ab([(.176, .365), (.230, .318), (.305, .338)]), .009, VERM)
    pulseira(F, (.156, .331), (.144, .355), .066, z=.046); mao(F.em(.136, .372, .112, pi - .31).em(0, 0, 1, pi, True), 'punho', pele, z=.044)
    return acaba(T)


# ------------------------------ Coatlicue ------------------------------
def chocalho(L, z=.012, cor=OCRE2, ln=LN):
    """The rattle at the end of a serpent, hanging, a unit long."""
    l = (ln * .9 / L.k, TINTA); L.forma(caixa(-.12, -.06, .12, .10), JADE, z, .004, .006, linha=l)
    for i, (y, w, h) in enumerate(((-.16, .23, .13), (-.38, .25, .13), (-.60, .22, .12), (-.79, .16, .11))):
        L.forma(bola(0, y, w, h), cla(cor, .15 * (i % 2)), z + .001 + .001 * i, .006, .008, linha=l); L.linha(ab([(-w * .6, y + .01), (0, y - .03), (w * .6, y + .01)]), l[0] * .6, TINTA)


def saia_de_cobras(T, f, box, passo, W, cores, m=.62):
    """The skirt of serpents: two ways of them, woven one over, one under."""
    x0, y0, x1, y1 = box; h = y1 - y0; d = m * h; A = [x0 - d + i * passo for i in range(int((x1 - x0 + d) / passo) + 2)]; B = [x0 + i * passo for i in range(int((x1 - x0 + d) / passo) + 2)]
    linhaA = lambda a: np.array([(a + d * t, y0 + h * t) for t in np.linspace(0, 1, 60)]); linhaB = lambda b: np.array([(b - d * t, y0 + h * t) for t in np.linspace(0, 1, 60)]); a_, b_ = cores
    with T.dentro(f):
        T.forma(caixa(x0 - .1, y0 - .1, x1 + .1, y1 + .1), '#3a1412', .010, 0, .01)
        for a in A: cobra(T, linhaA(a), W, *a_, z=.014, guizo=False, passo=3.4)
        for b in B: cobra(T, linhaB(b), W, *b_, z=.018, guizo=False, passo=3.4)
        cel = skia.Path()
        for i, a in enumerate(A):
            for j, b in enumerate(B):
                if (i + j) % 2: continue
                t = (b - a) / (2 * d); cx, cy = a + d * t, y0 + h * t; q = passo * .52; cel.addPath(mo.via([(cx - q, cy), (cx, cy + q / m), (cx + q, cy), (cx, cy - q / m)], True))
        with T.dentro(cel):
            for a in A: cobra(T, linhaA(a), W, *a_, z=.021, guizo=False, passo=3.4)
    T.risco(f, LN * 1.2, TINTA)


def coatlicue():
    """The mother of the earth: two serpents rise from her collar and look at each other, and their two profiles are her face."""
    T = nova('#a83a28', 51); T.pena = .30; T.mancha(caixa(-1, -1, 2, 2), ('#d4543a', '#7a1c1c', (.40, .58), .60)); T.mancha(bola(.40, .66, .305, n=90), '#e6a63c')
    T.mancha(bola(.40, .66, .285, n=90), '#f3d58c'); T.mancha(bola(.40, .66, .228, n=90), ('#6e1a26', '#3c0e1c', (.40, .70), .22))
    for i in range(28): T.mancha(mo.poe([(.232, -.011), (.276, 0), (.232, .011)], .40, .66, 2 * pi * i / 28), VERM if i % 2 else '#c9702c')
    for x, k, v in ((.045, .40, False), (.760, .42, True)): milho(T.em(x, .02, k, 0, v), LN / k)
    M = cv([(-.1, -.05), (-.1, .060), (.12, .085), (.40, .070), (.66, .088), (.90, .06), (.9, -.05)], 8); T.forma(M, '#5e2f22', .006, .012, .04, linha=(LN, TINTA))
    [T.forma(bola(x, y, .0075, .0055), c, .012, .003, .004, linha=(LN * .6, TINTA)) for x, y,
        c in ((.03, .045, OCRE), (.09, .025, CREME), (.21, .018, OCRE), (.31, .035, CREME), (.49, .030, OCRE), (.58, .020, CREME), (.70, .045, OCRE), (.765, .022, CREME))]
    pele = '#9a5a38'
    # the feet: great, the claws of the earth
    for v in (True, False):
        G = T.em(.400 + (.105 if v else -.105), .072, .115, 0, not v); l = (LN / .115, TINTA)
        G.forma(cv([(-.62, .55), (-.66, .05), (-.60, -.30), (.62, -.30), (.70, .02), (.58, .55)], 8), pele, .012, .012, .025, linha=l)
        for i in range(3):
            x = -.40 + i * .40; G.forma(cv([(x - .18, .14), (x - .20, -.24), (x + .20, -.24), (x + .18, .14), (x, .24)], 6), cla(pele, .12), .018, .008, .014, linha=l)
            G.forma(cv([(x - .12, -.12), (x - .10, -.36), (x + .02, -.50), (x + .12, -.34), (x + .12, -.12)], 6), OSSO, .024, .006, .010, linha=l)
    # the skirt, the rattles of its hem
    f = cv([(.292, .340), (.400, .348), (.508, .340), (.580, .250), (.668, .160), (.570, .138), (.400, .128), (.230, .138), (.132, .160), (.220, .250)], 9)
    for i, x in enumerate(np.linspace(.172, .628, 11)): chocalho(T.em(x, .152 - .020 * sin(pi * (i + .5) / 11), .062, (x - .40) * .8), .010, (OCRE2, OCRE)[i % 2])
    saia_de_cobras(T, f, (.12, .120, .68, .352), .083, .0245, ((JADE, '#c98a2a', VERM), ('#b9772a', '#d9b98a', '#6a1818')))
    # the trunk in its blouse, the arms open, the palms that guard
    f = cv([(.222, .470), (.262, .512), (.330, .528), (.400, .520), (.470, .528), (.538, .512), (.578, .470), (.566, .425), (.522, .405), (.510, .328), (.290, .328), (.278, .405), (.234, .425)], 8)
    pano(T, f, '#efe2c2', ([(.310, .48), (.318, .40), (.312, .34)], [(.490, .48), (.482, .40), (.488, .34)]), .022, LN, .016, .055, .016)
    with T.dentro(f): barra(T, [(.24, .356), (.56, .356)], .030, ((0, 1, TURQ), (.36, .64, CREME)), .030)
    for v in (False, True):
        L = T.em(.80 if v else 0, 0, 1, 0, v); a = braco_(L, (.262, .462), (.192, .352), (.112, .322), .092, pele, .026)
        [pena(L, (.205 - i * .014, .368 - i * .010), -pi / 2 - .15, .062, .022, c, .030, 0, (LN * .7, TINTA), CREME) for i, c in enumerate((VERM2, OCRE, PLUMA2))]
        g_ = cv([(.215, .450), (.226, .490), (.270, .520), (.310, .500), (.300, .440), (.262, .404), (.226, .414)], 7); L.forma(g_, '#efe2c2', .032, .010, .025, linha=(LN, TINTA))
        sombreia(L, g_, '#efe2c2', (-.5, .8), .09); barra(L, ab([(.216, .432), (.240, .410), (.274, .410)]), .020, ((0, 1, VERM),), .036)
        pulseira(L, (.144, .335), (.120, .326), .066, z=.036); mao(L.em(.110, .322, .118, -.16, True), 'concha', pele, z=.030)
    # the belt: two serpents tied at the back, a head on either hip
    P = ab([(.262, .338), (.330, .319), (.400, .313), (.470, .319), (.538, .338)], 12); T.forma(mo.fita(P, .046), VERM2, .034, .010, .016, linha=(LN, TINTA)); barra(T, P, .046, ((.0, .16, OCRE2), (.84, 1, OCRE2)), .038)
    for i, (p, a) in enumerate(ao_longo(P, 7)): T.forma(mo.poe([(-.017, 0), (0, .013), (.017, 0), (0, -.013)], p[0], p[1], a), ('#5b1a16', CREME)[i % 2], .044, .003, .005, linha=(LN * .7, TINTA))
    for v in (False, True):
        L = T.em(.80 if v else 0, 0, 1, 0, v); cobra(L, ab([(.330, .322), (.278, .330), (.238, .312), (.222, .276)], 12), .022, VERM2, OCRE2, '#5b1a16', .042, LN, 1, False, 0, 3.)
        cabeca_cobra(L.em(.226, .280, .115, -2.25), VERM2, OCRE2, .050, LN, .10, OCRE, True)
    # the necks that are serpents: up out of the collar, outward and in again
    for v in (True, False):
        L = T.em(.80 if v else 0, 0, 1, 0, v); P = ab([(.378, .430), (.352, .505), (.285, .552), (.200, .585), (.148, .655), (.154, .735), (.206, .772)], 14)
        cobra(L, P, .040, JADE if not v else OCRE, OCRE if not v else CREME, VERM, .028, LN, 1, False, 0, 2.6)
    # the collar: ears of maize, shells; the jewels
    Q = ab([(.262, .492), (.315, .446), (.400, .430), (.485, .446), (.538, .492)], 12)
    for i, (p, a) in enumerate(ao_longo(Q, 11, .35)):
        G = T.em(p[0], p[1], .062, a - pi)
        if i % 2:
            G.forma(cv([(-.16, 0), (-.24, .5), (-.14, .92), (0, 1.06), (.14, .92), (.24, .5), (.16, 0)], 6), OCRE2, .036, .007, .010, linha=(LN / .062, TINTA))
            [G.linha([(x, .1), (x * .8, .95)], .025, COURO2) for x in (-.10, 0, .10)]; [G.linha([(-.2, y), (.2, y)], .020, COURO2) for y in np.linspace(.15, .9, 7)]
        else: concha(G.em(0, .48, .42, pi), 1, .036, LN / .062 / .42 * .8)
    ft = mo.fita(Q, .044); T.forma(ft, TURQ, .040, .007, .012, linha=(LN, TINTA)); mosaico(T, ft, .0085, z=.043); T.risco(ft, LN, TINTA)
    [joia(T, p[0], p[1], .018, .046, (OCRE, CREME, VERM), True, .7, LN * .7) for p, a in ao_longo(Q, 7)]
    # the two heads
    for v in (True, False): L = T.em(.80 if v else 0, 0, 1, 0, v); cabeca_cobra(L.em(.186, .768, .196, -.12), JADE if not v else OCRE, OCRE if not v else CREME, .030, LN, .30, VERM, False)
    for s in (-1, 1):                                                 # (the two tongues cross: what one says the other has heard)
        Q = ab([(.40 + s * .034, .716), (.40 + s * .006, .694), (.40 - s * .020, .650), (.40 - s * .014, .612)], 10); T.forma(mo.fita(Q, [.016, .017, .015, .012]), (VERM2, '#f08a5a')[s > 0], .046 + .003 * s, .005, .007, linha=(LN, TINTA))
        for q in (-1, 1): T.forma(mo.fita(ab([Q[-1] + [0, .004], Q[-1] + [q * .008, -.022], Q[-1] + [q * .022, -.036]]), [.010, .008, .001], (0, 0)), (VERM2, '#f08a5a')[s > 0], .046 + .003 * s, .004, .005, linha=(LN * .8, TINTA))
    return acaba(T)


# ------------------------------ Mictlantecuhtli ------------------------------
def caveira(H, aberta=.6, ln=LN, z=.026, cor=OSSO):
    """The mask of bone from the side, a unit from the chin to the crown, looking along +x: the eye a star, the jaws apart (aberta: 0 … 1)."""
    w = ln / H.k; l = (w, TINTA); g = -.62 * aberta; vira = lambda P: mo.poe(np.asarray(P, float) - [-.02, .36], -.02, .36, g)
    H.forma(cv(np.vstack([[(-.12, .40), (.30, .345), (.42, .30)], vira([(.44, .22), (.16, .20), (-.05, .24)])]), 6), '#5a1f2c', z - .004, .0, .02, linha=l)
    J = cv(vira([(-.17, .44), (-.05, .46), (.02, .34), (.07, .215), (.17, .205), (.43, .225), (.475, .16), (.43, .02), (.28, -.04), (.04, .02), (-.12, .16)]), 7)
    for x in np.linspace(.13, .43, 6): H.forma(cv(vira([(x - .030, .19), (x - .028, .275), (x + .028, .278), (x + .030, .19)]), 4), '#fffaf0', z + .002, .005, .008, linha=(w * .8, TINTA))
    H.forma(J, (cla(cor, .2), esc(cor, .16), (.3, .1), .5), z, .012, .030, linha=l); H.linha(ab(vira([(.02, .10), (.18, .07), (.36, .10)])), [w * .3, w, w * .3], esc(cor, .55))
    H.mancha(bola(*vira([(.36, .06)])[0], .018), esc(cor, .7))
    for x in np.linspace(.15, .455, 6): H.forma(cv([(x - .031, .36), (x - .028, .262), (x + .028, .258), (x + .031, .36)], 4), '#fffaf0', z + .008, .005, .008, linha=(w * .8, TINTA))
    C = cv([(-.30, .40), (-.46, .56), (-.44, .82), (-.22, 1.0), (.06, 1.03), (.28, .93), (.385, .76), (.375, .645), (.420, .565), (.455, .455), (.500, .415), (.500, .335), (.30, .330),
        (.12, .335), (.05, .40), (-.04, .36), (-.16, .33)], 8)
    H.forma(C, (cla(cor, .35), esc(cor, .12), (.10, .75), .75), z + .010, .016, .06, linha=l)
    with H.dentro(C):
        H.mancha(cv([(-.5, .5), (-.2, .46), (.02, .40), (.02, .2), (-.5, .2)], 6), esc(cor, .5), .22)
        H.linha(ab([(-.36, .70), (-.28, .62), (-.30, .54), (-.20, .50)]), [w * .3, w * .8, w * .3], esc(cor, .55))
        H.linha(ab([(-.10, 1.0), (-.06, .92), (-.12, .86), (-.05, .80)]), [w * .3, w * .8, w * .3], esc(cor, .55))
        [H.linha(ab([(x, .345), (x + .004, .395)]), w * .7, esc(cor, .5)) for x in np.linspace(.18, .45, 5)]
    H.forma(mo.fita(ab([(-.12, .485), (.05, .475), (.20, .490), (.315, .545)]), [.06, .075, .08, .06]), cor, z + .018, .008, .016, linha=l)
    H.forma(cv([(.385, .575), (.345, .52), (.355, .455), (.425, .455), (.440, .50)], 6), '#2a1520', z + .012, .0, .008, linha=(w * .8, TINTA))
    E = bola(.205, .650, .135, .125, n=40); H.forma(E, '#1d1424', z + .012, .0, .010, linha=l)                                       # (the eye: a star in the dark of the bone)
    for a in np.arange(8) * pi / 4: H.forma(mo.poe([(.055, -.024), (.120, 0), (.055, .024)], .210, .648, a), ('#fff6d8', OCRE2)[int(a / pi * 4) % 2], z + .013, .002, .004)
    H.forma(bola(.210, .648, .072, n=30), '#fffaf0', z + .015, .005, .010, linha=(w * .8, TINTA)); H.forma(bola(.216, .645, .040, n=24), VERM, z + .018, .003, .006, linha=(w * .7, TINTA))
    H.mancha(bola(.220, .645, .016), TINTA)
    H.linha(ab([(.03, .74), (.14, .805), (.28, .800), (.36, .735)]), [w, w * 2.6, w * 2.2, w * .8], TINTA)


def coruja(L, ln=LN, z=.014, c1='#7a6a94', c2='#4b3d66', olho=OCRE2):
    """An owl from the front, a unit high: the two discs of its face, the ears of plume, the breast barred."""
    w = ln / L.k; l = (w, TINTA)
    for s in (-1, 1):
        L.forma(cv([(s * .20, .60), (s * .34, .42), (s * .33, .14), (s * .18, -.04), (s * .12, .30)], 7), c2, z, .010, .02, linha=l)
        [L.linha(ab([(s * (.17 + i * .045), .50 - i * .05), (s * (.17 + i * .045), .20 + i * .02), (s * (.15 + i * .02), .02 + i * .05)]), w * .7, TINTA, .5) for i in range(3)]
    B = cv([(-.22, .60), (-.26, .30), (-.14, .02), (.14, .02), (.26, .30), (.22, .60)], 7); [pena(L, (x, .04), -pi / 2 + x, .20, .09, c2, z - .002, 0, (w * .8, TINTA), OSSO) for x in (-.08, .08, 0)]
    L.forma(B, c1, z + .004, .012, .03, linha=l)
    with L.dentro(B):
        [pena(L, (x + .05 * (j % 2), .56 - j * .09), -pi / 2, .15, .10, (OSSO, cla(c1, .3))[(i + j) % 2], z + .008 + .0003 * (6 - j), 0, (w * .6, TINTA), None) for j in range(5, -1, -1) for i,
            x in enumerate(np.linspace(-.25, .2, 5))]
    [L.forma(cv([(s * .10 - .05, .06), (s * .10 - .03, -.04), (s * .10, .0), (s * .10 + .03, -.04), (s * .10 + .05, .06)], 4), OCRE, z + .010, .005, .006, linha=(w * .8, TINTA)) for s in (-1, 1)]
    H_ = cv([(-.30, 1.02), (-.20, .92), (0, .90), (.20, .92), (.30, 1.02), (.32, .74), (.20, .54), (0, .48), (-.20, .54), (-.32, .74)], 7); L.forma(H_, c1, z + .012, .012, .025, linha=l)
    for s in (-1, 1):
        for a in np.linspace(0, 2 * pi, 13)[:-1]: L.linha([(s * .135 + cos(a) * .09, .735 + sin(a) * .09), (s * .135 + cos(a) * .145, .735 + sin(a) * .145)], .016, OSSO)
        L.forma(bola(s * .135, .735, .095, n=30), olho, z + .018, .006, .012, linha=l); L.mancha(bola(s * .135, .735, .046), '#120c14'); L.mancha(bola(s * .135 + .02, .757, .016), '#fffaf0')
        L.linha(ab([(s * .03, .80), (s * .13, .885), (s * .28, .93)]), [w, w * 2.2, w], TINTA)
    L.forma(cv([(-.045, .72), (0, .76), (.045, .72), (.0, .60)], 5), OCRE, z + .022, .006, .010, linha=l)


def aranha(T, x, y, r, z=.014, ln=LN * .8, topo=.95, cor=PRATA):
    """A spider of silver on its thread."""
    T.linha([(x, topo), (x, y)], .0024, cor); L = T.em(x, y, r); w = ln / r
    for s in (-1, 1):
        for a, b, c in (((.55, .55), (1.05, .95), (1.25, .45)), ((.6, .25), (1.2, .45), (1.45, -.05)), ((.6, -.05), (1.15, -.05), (1.35, -.65)), ((.5, -.3), (.95, -.55), (.95, -1.15))):
            P = ab([(s * .15, .1), *[(s * q[0], q[1]) for q in (a, b, c)]], 6); L.linha(P, .24, TINTA); L.linha(P, .13, cor)
    L.forma(bola(0, -.42, .44, .54), cor, z, .008, .010, asp=.35, linha=(w, TINTA)); L.forma(bola(0, .20, .32, .28), cor, z + .003, .006, .008, asp=.35, linha=(w, TINTA))
    L.mancha(cv([(0, -.12), (.14, -.40), (0, -.72), (-.14, -.40)], 5), '#6a4f86'); [L.mancha(bola(s * .11, .28, .055), VERM) for s in (-1, 1)]


def mictlantecuhtli():
    """The lord of the dead leans from the throne of the owls and swallows the stars as the day comes."""
    T = nova('#4a3560', 61); T.pena = .30; T.mancha(caixa(-1, -1, 2, 2), ('#9a63b8', '#2b1550', (.30, .58), .66)); F = T.em(.80, 0, 1, 0, True); g = np.random.default_rng(2)
    for i in range(34): x, y = g.uniform(0, .8), g.uniform(.2, .9); T.mancha(bola(x, y, g.uniform(.0014, .003), n=8), '#e9dcf0', .7)
    T.mancha(cv([(-.1, -.1), (-.1, .16), (.10, .19), (.25, .13), (.44, .17), (.62, .12), (.9, .17), (.9, -.1)], 8), '#2c1d42')
    aranha(T, .235, .700, .030); aranha(T, .045, .760, .022); aranha(T, .330, .815, .020)
    pele = '#6d5a7c'; pano_ = '#1f1a2b'
    # the throne of steps, its two owls
    F.forma([(-.05, -.05), (-.05, .60), (.120, .60), (.120, .245), (.335, .245), (.335, .130), (.420, .130), (.420, -.05)], '#8a2f36', .006, .010, .02, linha=(LN, TINTA))
    for y in np.arange(.045, .56, .052):                               # (the throne is all of fretted stone, red over red, a bone in every other course)
        for X in np.arange(.0, .42, .066):
            if (X < .07 or y < .20) and X + .05 < (.120 if y > .23 else .335 if y > .11 else .42) and not (y < .13 and .05 < X < .36):
                F.forma(une(caixa(X, y, X + .046, y + .012), caixa(X + .012, y + .011, X + .046, y + .024), caixa(X + .026, y + .023, X + .046, y + .036)), '#a8444a', .010, .003, .006, linha=(LN * .5, '#5a1a22'))
    barra(F, [(-.05, .578), (.120, .578)], .044, ((0, 1, OCRE), (.3, .7, CREME)), .010); barra(F, [(.098, .555), (.098, .245)], .040, ((0, 1, TURQ),), .010)
    barra(F, [(.12, .228), (.335, .228)], .034, ((0, 1, OCRE), (.3, .7, CREME)), .010); barra(F, [(.335, .113), (.420, .113)], .034, ((0, 1, TURQ),), .010)
    caveirinha(F, .200, .062, .044); [coruja(F.em(x, .010, .108), LN * .8, .012, '#e0a83c', '#b8742c', CREME) for x in (.095, .305)]
    [F.forma(bola(.098, y, .010), CREME, .014, .003, .005, linha=(LN * .7, TINTA)) for y in np.linspace(.28, .53, 7)]
    coruja(F.em(.075, .605, .215), LN, .012)
    # the plumes and the paper rosette behind his nape
    H = F.em(.372, .500, .250, .02); C = F.em(.330, .705)
    plumas(C, .95, 3.30, ((.04, .165, 11, ('#8f7fb0', '#5a4a7a'), OSSO, .050), (.03, .095, 10, (VERM2, OCRE), CREME, .036)), .008, LN, -.2)
    # the farther arm, reaching to the stars
    a = braco_(F, (.440, .400), (.560, .330), (.650, .405), .070, esc(pele, .2), .012); pulseira(F, (.612, .372), (.634, .392), .050, z=.024)
    mao(F.em(.654, .410, .108, a + .20), 'aberta', esc(pele, .1), z=.022)
    # the lap and the legs under a skirt of paper and dark cotton
    pe(F.em(.470, .078, .108, .06), esc(pele, .30), VERM2, z=.004); perna_(F, (.300, .185), (.490, .215), (.462, .080), .096, esc(pele, .30), .003, 1)
    pe(F.em(.560, .070, .120), pele, VERM); perna_(F, (.300, .190), (.545, .215), (.555, .075), .105, pele, .012, 1)
    f = cv([(.190, .300), (.330, .290), (.500, .275), (.580, .245), (.590, .180), (.560, .115), (.480, .120), (.440, .160), (.300, .150), (.180, .165)], 8)
    pano(F, f, '#3a2a55', ([(.45, .265), (.505, .21), (.520, .125)], [(.38, .265), (.45, .215), (.480, .130)], [(.30, .27), (.37, .22), (.41, .165)]), .018, LN, .012, .04, .020)
    e = ab([(.585, .240), (.590, .180), (.560, .115), (.480, .120), (.440, .160), (.300, .150)], 10); barra(F, e[:42], .040, ((0, 1, CREME), (.12, .88, VERM)), .026); [F.forma(mo.poe([(-.015, -.011), (-.015, -.004), (-.005, -.004), (-.005, .003), (.005, .003), (.005, .011), (.015, .011), (.015, -.011)], p[0], p[1], a), CREME, .034, .002, .004, linha=(LN * .5, TINTA)) for p, a in ao_longo(e[:42], 9)]
    # the coat, dark as the ninth floor, sewn with bones and stars
    f = cv([(.225, .455), (.300, .500), (.420, .500), (.470, .440), (.450, .350), (.440, .260), (.175, .250), (.190, .350)], 8)
    pano(F, f, pano_, ([(.27, .44), (.265, .35), (.245, .27)], [(.35, .44), (.345, .35), (.340, .27)], [(.41, .43), (.405, .35), (.405, .28)]), .020, LN, .016, .06, .018)
    def osso_(L, z=.032):
        w = LN / L.k; [L.forma(bola(x, y, .17), OSSO, z, .003, .004, linha=(w, TINTA)) for x in (-.5, .5) for y in (-.12, .12)]; L.forma(caixa(-.5, -.12, .5, .12), OSSO, z, .003, .004)
        [L.linha([(-.42, s * .12), (.42, s * .12)], w, TINTA) for s in (-1, 1)]
    [osso_(F.em(x, y, .034, g_)) for x, y, g_ in ((.300, .300, .6), (.395, .315, -.6))]; [olho_solto(F, x, y, .012, .030, LN * .7) for x, y in ((.235, .325), (.345, .345), (.425, .375))]
    barra(F, ab([(.180, .262), (.310, .252), (.440, .268)]), .030, ((0, 1, CREME), (.3, .7, VERM)), .030)
    # the neck, the collar of paper and shells, the mask
    pescoco(F, (.355, .480), (.368, .545), .080, pele, .024)
    colar(F, [(.245, .488), (.310, .440), (.390, .428), (.462, .458)], .040, .034, contas=5, cores=(CREME, '#b9a9d0'), franja=.042)
    caveira(H, .85); brinco(H, 2, z=.046, c=(VERM, CREME, OCRE), r=.110, x=-.23, y=.42)
    G = H.em(-.10, .88); f = mo.fita(ab([(-.40, -.10), (-.18, .11), (.12, .14), (.40, .0)]), .15); G.forma(f, AZUL, .046, .008, .014, linha=(LN / .25, TINTA))
    [olho_solto(G, p[0], p[1], .050, .052, LN / .25 * .8) for p, a in ao_longo(ab([(-.40, -.10), (-.18, .11), (.12, .14), (.40, .0)]), 5)]
    G = F.em(.262, .640)
    [G.forma(cv(mo.poe([(.012, -.012), (.060, -.020), (.068, 0), (.060, .020), (.012, .012)], 0, 0, a), 4), (CREME, VERM2)[i % 2], .030, .005, .008, linha=(LN, TINTA)) for i,
        a in enumerate(np.arange(10) * pi / 5)]
    joia(G, 0, 0, .024, .036, (TURQ, CREME, VERM), True, 1, LN)
    # the nearer arm on the lap, holding the stair of the night
    a = braco_(F, (.285, .430), (.225, .275), (.385, .275), .092, pano_, .036); barra(F, [(.352, .310), (.352, .236)], .022, ((0, 1, CREME), (.3, .7, VERM)), .046)
    osso_(F.em(.243, .330, .040, 1.25), .046); [olho_solto(F, x, y, .013, .046, LN * .7) for x, y in ((.272, .398), (.228, .268), (.302, .270))]
    [olho_solto(F, x, y, .012, .030, LN * .7) for x, y in ((.250, .205), (.400, .205), (.530, .215))]
    mao(F.em(.372, .274, .105, a - .10), 'plana', pele, z=.040)
    # the stars that go in
    [F.mancha(bola(.700, .565, q, n=60), '#f7dfa0', .13) for q in (.15, .12, .09, .06)]; [F.mancha(bola(.672, .285, q, n=40), '#f7dfa0', .12) for q in (.075, .055, .038)]
    for x, y, r in ((.735, .560, .030), (.660, .610, .024), (.690, .500, .020), (.610, .565, .018), (.570, .592, .013), (.745, .655, .018), (.672, .285, .024)):
        for a in np.arange(8) * pi / 4 + .2:
            F.forma(mo.poe([(r * .7, -r * .30), (r * 1.65, 0), (r * .7, r * .30)], x, y, a), ('#fff3c4', OCRE2)[int(a / pi * 4) % 2], .008, .002, .004, linha=(LN * .6, TINTA))
        olho_solto(F, x, y, r * .86, .012, LN * .8)
    avental(F, [(.455, .300), (.500, .215), (.512, .150)], .050, .066, CREME, .040)
    return acaba(T, .12)


def caveirinha(L, x, y, r, z=.012, ln=LN * .8):
    """The small sign of the dead, from the front."""
    G = L.em(x, y, r); w = ln / r; G.forma(cv([(-.62, .30), (-.40, .86), (.40, .86), (.62, .30), (.40, -.10), (.34, -.62), (-.34, -.62), (-.40, -.10)], 6), OSSO, z, .006, .010, linha=(w, TINTA))
    [G.forma(bola(s * .27, .28, .18), '#2a1520', z + .003, 0, .004) for s in (-1, 1)]; G.mancha([(-.07, .02), (.07, .02), (0, .16)], '#2a1520')
    [G.linha([(q, -.18), (q, -.52)], w * .7, TINTA) for q in (-.2, -.07, .07, .2)]; G.linha([(-.33, -.35), (.33, -.35)], w * .7, TINTA)


# ------------------------------ Xipe Totec ------------------------------
def xipe():
    """The lord of the spring steps out of the husk that opens like a seed, his mantle all leaves of gold."""
    T = nova('#9fd0a0', 71); T.pena = .30; T.mancha(caixa(-1, -1, 2, 2), ('#d9efc0', '#4f9f7c', (.40, .56), .60)); raios(T, .40, .54, .10, 1.2, 16, '#f0f6cf', .42, .10, .55)
    T.mancha(bola(.40, .60, .270, n=90), '#fbf3c4', .75); T.mancha(bola(.40, .60, .215, n=90), '#ffe89a', .8)
    # the new shoots behind the husk
    for x, y, a, K, c, q in ((.10, .30, 1.9, .30, PLUMA2, .5), (.70, .30, 1.2, .30, PLUMA2, -.5), (.05, .20, 2.3, .22, '#5aa06a', .6), (.75, .20, .85, .22, '#5aa06a', -.6),
                (.17, .34, 1.72, .30, PLUMA, .4), (.63, .34, 1.40, .30, PLUMA, -.4)):
        folha(T, (x, y), a, K, .070, c, .004, q, LN)
    pele = '#b5402c'; am = '#f0c24e'; w0 = LN
    # the mantle: leaves of gold from the shoulders to the elbows, row on row
    for v in (False, True):
        L = T.em(.80 if v else 0, 0, 1, 0, v); H_ = cv([(.375, .520), (.290, .515), (.200, .470), (.110, .440), (.060, .330), (.120, .240), (.230, .190), (.385, .180)], 8)
        L.forma(H_, '#a86a1e', .006, .012, .04, linha=(w0, TINTA))
        for j in range(5, -1, -1):
            n = 5 + j; R_ = .055 + j * .046
            for i in range(n):
                a = 2.98 + (i + .5 * (j % 2)) / n * 1.62; b = (.360 + cos(a) * R_, .520 + sin(a) * R_ * .98)
                if b[0] > .39 or b[1] < .17: continue
                t = np.linspace(0, 1, 12); K = .086; P = np.stack([b[0] + np.cos(a - .10) * t * K, b[1] + np.sin(a - .10) * t * K - .010 * t * t], 1)
                fo = mo.fita(P, lambda u: .050 * (sin(pi * min(1, .10 + u * .90) ** .75) + .02), (0, 0))
                (L.ouro(fo, .010 + (5 - j) * .0014, .005, .012, (w0 * .8, TINTA)) if (i + j) % 3 else L.forma(fo, ('#e0a32e', '#f2cf72')[j % 2], .010 + (5 - j) * .0014, .005, .012,
                    linha=(w0 * .8, TINTA)))
                L.linha(P[:10], [w0 * .9, w0 * .3], '#8a5418', .5)
    # the trunk in a red tunic
    f = cv([(.290, .500), (.340, .525), (.460, .525), (.510, .500), (.500, .420), (.485, .330), (.500, .170), (.300, .170), (.315, .330), (.300, .420)], 8)
    pano(T, f, '#1f7356', ([(.350, .50), (.360, .40), (.350, .20)], [(.400, .50), (.402, .38), (.400, .20)], [(.450, .50), (.440, .40), (.450, .20)]), .020, LN, .016, .06, .018)
    S = ab([(.305, .312), (.400, .298), (.495, .312)]); T.forma(mo.fita(S, .044), OCRE, .030, .007, .012, linha=(LN, TINTA))
    [joia(T, p[0], p[1], .016, .036, (TURQ, CREME, VERM), True, .7, LN * .6) for p, a in ao_longo(S, 5)]
    avental(T, [(.400, .305), (.400, .235), (.400, .165)], .075, .100)
    # the husk: two halves of a great seed, ribbed without, pale and torn within, their tips curling back
    fora = ab([(.394, .040), (.270, .020), (.140, .075), (.062, .190), (.034, .330), (.034, .460), (-.010, .590)], 10)
    borda = ab([(.394, .090), (.318, .112), (.232, .185), (.166, .290), (.122, .405), (.088, .500), (.012, .612)], 10)
    forro = ab([(.388, .125), (.340, .165), (.280, .235), (.222, .335), (.176, .440), (.128, .535), (.034, .622)], 10)
    forro = forro + np.stack([np.zeros(len(forro)), np.where(np.arange(len(forro)) % 5 == 2, .016, 0) * (np.arange(len(forro)) < len(forro) - 8)], 1)
    for v in (False, True):
        L = T.em(.80 if v else 0, 0, 1, 0, v); g = np.random.default_rng(3 + v); C_ = mo.via(np.vstack([fora, borda[::-1]]), True)
        L.forma(np.vstack([borda, forro[::-1]]), ('#fff3c8', '#e2bd78', (.12, .50), .34), .034, .010, .02, linha=(w0, TINTA))
        [L.linha([p, q], w0 * .5, '#b08a48', .5) for p, q in list(zip(borda, forro))[4:-6:4]]
        L.forma(C_, ('#d58a3a', '#8a4420', (.10, .42), (.34, .04)), .040, .016, .06, linha=(w0, TINTA))
        with L.dentro(C_):
            for k in (.18, .36, .54, .72, .88):
                P = fora * (1 - k) + borda * k; L.linha(P, [w0 * .8, w0 * 1.3, w0 * .5], '#5a2f18', .7); L.linha(P + [.004, .005], [w0 * .4, w0 * .9, w0 * .3], '#f0c070')
            [L.mancha(bola(g.uniform(.02, .38), g.uniform(.02, .45), .0035, .0025), '#f0cc90') for _ in range(40)]
        L.risco(C_, w0, TINTA)
    # the soil
    T.forma(cv([(-.1, -.05), (-.1, .030), (.12, .046), (.30, .030), (.40, .050), (.50, .030), (.68, .046), (.9, .030), (.9, -.05)], 8), '#5e3322', .046, .008, .02, linha=(LN, TINTA))
    [folha(T, (x, y), a, K, .040, c, .050, q, LN * .9) for x, y, a, K, c, q in ((.405, .110, 1.95, .115, PLUMA2, .5), (.395, .110, 1.15, .115, '#6fb05a', -.5), (.40, .110, 1.57, .090, PLUMA2, .1))]
    T.forma(bola(.40, .098, .030, .022), '#d9a441', .052, .008, .014, linha=(LN, TINTA))
    # the arms: one opens to the light, the other lifts the staff that rattles like the rain
    a = braco_(T, (.300, .480), (.180, .432), (.150, .545), .080, pele, .030); pulseira(T, (.228, .451), (.205, .442), .086, z=.040); pulseira(T, (.158, .512), (.152, .537), .058, z=.040)
    mao(T.em(.149, .550, .115, a + .12).em(0, 0, 1, pi, True), 'aberta', pele, z=.036)
    B = T.em(.655, .560, 1, -.05); B.forma(mo.fita([(0, -.300), (0, .165)], .017), '#7a4526', .024, .005, .008, linha=(LN, TINTA))
    [B.forma(caixa(-.0095, y, .0095, y + .012), OCRE2, .028, .002, .004, linha=(LN * .6, TINTA)) for y in np.linspace(-.27, .10, 7)]
    [pena(B, (0, y), -pi / 2 + s * d, .070, .022, c, .024, 0, (LN * .8, TINTA), CREME) for y in (.150,) for d, c in ((.9, PLUMA2), (.55, VERM2), (.2, OCRE)) for s in (-1, 1)]
    B.ouro(cv([(-.030, .150), (-.040, .200), (0, .285), (.040, .200), (.030, .150)], 6), .030, .008, .014, (LN, TINTA)); [B.linha([(0, .17), (0, .25)], .006, TINTA, .8)]
    [B.forma(bola(s * .034, .160, .010), OCRE2, .034, .004, .006, linha=(LN * .7, TINTA)) for s in (-1, 1)]
    a = braco_(T, (.500, .480), (.612, .420), (.652, .515), .080, pele, .030, -1); pulseira(T, (.568, .444), (.590, .432), .086, z=.040); pulseira(T, (.640, .487), (.650, .510), .058, z=.040)
    mao(T.em(.653, .518, .108, a - .02), 'punho', pele, z=.038)
    # the head, turned to the light, the cone of his cap, the ribbons that fork like a swallow's tail
    pescoco(T, (.398, .500), (.402, .560), .076, pele, .026); colar(T, [(.300, .512), (.340, .462), (.400, .444), (.460, .462), (.500, .512)], .042, .034, contas=5, cores=(PLUMA2, OCRE2, PLUMA))
    H = T.em(.408, .528, .178, .10, True); w = LN / .178; l = (w, TINTA)
    for y0, d, c in ((.72, .0, VERM2), (.62, -.05, CREME)):
        H.forma(cv([(-.28, y0 + .06), (-.70, y0 + .16 + d), (-1.02, y0 + .02 + d), (-.86, y0 - .04 + d), (-1.00, y0 - .20 + d), (-.66, y0 - .04 + d), (-.28, y0 - .08)], 5), c, .020, .006, .010,
            linha=l)
    cabelo(H, 'curto', z=.028); cara(H, pele, 'nobre', z=.034, pint=lambda h: [h.mancha(caixa(-.4, a, .8, b), am) for a, b in ((.30, .40), (.66, .73), (.76, .80))], olho='#6a3a1c')
    brinco(H, 1, z=.050)
    f = cv([(-.42, .72), (-.36, .98), (-.20, 1.32), (.02, 1.78), (.20, 1.36), (.32, 1.04), (.37, .80), (.06, .90)], 7); H.forma(f, VERM, .042, .014, .03, linha=l)
    with H.dentro(f): [H.forma(mo.fita(ab([(-.6, y - .02), (0, y + .07), (.6, y - .02)]), .085), c, .046, .004, .006, linha=(w * .8, TINTA)) for y, c in ((1.00, CREME), (1.20, OCRE2), (1.40, CREME))]
    H.risco(f, w, TINTA); B_ = ab([(-.43, .72), (-.20, .86), (.08, .89), (.38, .80)]); H.ouro(mo.fita(B_, .115), .050, .007, .010, l)
    [H.forma(bola(p[0], p[1], .032), (TURQ, VERM)[i % 2], .054, .003, .005, linha=(w * .7, TINTA)) for i, (p, a) in enumerate(ao_longo(B_, 6))]
    joia(H, .02, 1.78, .085, .046, (OCRE, CREME, VERM), True, .8, w * .8)
    return acaba(T)


# ------------------------------ Xochiquetzal ------------------------------
def xochiquetzal():
    """The lady of the flowers at her loom, tied to the tree in bloom; the birds and the butterflies bring her the thread."""
    T = nova('#f0b3a0', 81); T.pena = .30; T.mancha(caixa(-1, -1, 2, 2), ('#fbdcc4', '#e58f86', (.36, .62), .66)); T.mancha(bola(.300, .620, .255, n=90), '#fdf0d2')
    T.mancha(bola(.300, .620, .236, n=90), '#f9cdb0'); T.mancha(bola(.300, .620, .205, n=90), '#fdf0d2')
    M = cv([(-.1, -.05), (-.1, .085), (.20, .098), (.50, .085), (.90, .10), (.9, -.05)], 8); T.forma(M, '#7fb07a', .004, .010, .04, linha=(LN, TINTA))
    [T.linha(ab([(x, .055 - .02 * (i % 3)), (x + .004, .070 - .02 * (i % 3)), (x + .012, .076 - .02 * (i % 3))]), .003, '#2f6a45') for i, x in enumerate(np.linspace(.02, .78, 26))]
    # the tree, one bough out over her work
    tr = '#8a5230'; T.forma(mo.fita(ab([(.770, -.05), (.745, .18), (.765, .42), (.735, .64), (.755, .95)], 12), [.085, .062, .056, .050, .044]), tr, .008, .014, .03, linha=(LN, TINTA))
    [T.linha(ab(P), [.002, .005, .002], esc(tr, .5), .5) for P in ([(.755, .05), (.738, .18), (.750, .30)], [(.772, .22), (.768, .36), (.778, .46)], [(.735, .48), (.745, .56), (.728, .66)])]
    G = ab([(.750, .590), (.690, .660), (.610, .690), (.520, .760), (.440, .775)], 12); N = ao_longo(G, 9)
    for i, (p, a) in enumerate(N): [folha(T, p, a + s * 1.0, .085, .034, (PLUMA2, PLUMA, '#6fae62')[(i + (s > 0)) % 3], .010, -s * .5, LN * .9) for s in (-1, 1)]
    T.forma(mo.fita(G, [.040, .028, .022, .012]), tr, .014, .008, .014, linha=(LN, TINTA))
    for x, y, a, k, c, c2 in ((.440, .775, 1.9, .062, VERM2, OCRE2), (.560, .745, 2.4, .058, CREME, VERM), (.640, .700, .3, .060, VERM2, OCRE2), (.700, .640, -2.2, .054, CREME, VERM),
                (.715, .500, 1.2, .052, VERM2, OCRE2), (.735, .330, 1.1, .050, CREME, VERM), (.690, .735, .6, .050, ROSA, CREME)):
        F = T.em(x, y, k, a - pi / 2); F.z0 = .012; flor(F, 1, c, c2, CREME, .006, LN * .8 / k)
    pele = PELES['mel']; roupa = '#c8405a'; sai = '#f5ead0'
    # the hair down her back, the skirt folded under her knees
    H = T.em(.312, .560, .205, -.10); cabelo(H, 'longo', z=.012)
    f = cv([(.165, .290), (.120, .200), (.045, .105), (.050, .050), (.180, .038), (.350, .038), (.480, .045), (.512, .095), (.450, .170), (.350, .235), (.300, .290)], 9)
    pano(T, f, sai, ([(.215, .27), (.180, .17), (.100, .06)], [(.250, .27), (.260, .16), (.220, .05)], [(.285, .26), (.340, .17), (.360, .05)], [(.300, .25), (.400, .17), (.450, .06)]), .014, LN,
        .018, .06, .022)
    with T.dentro(f):
        e = ab([(.045, .070), (.180, .060), (.350, .060), (.480, .068), (.520, .105)], 10); barra(T, e, .036, ((0, 1, roupa), (.30, .70, OCRE2)), .024)
        [roseta(T, x, y, .024, 8, c, d, .022, LN * .8) for x, y, c,
            d in ((.130, .135, VERM2, OCRE2), (.225, .125, TURQ, CREME), (.325, .130, VERM2, OCRE2), (.425, .125, TURQ, CREME), (.185, .205, OCRE, VERM), (.290, .205, VERM2, OCRE2))]
    T.risco(f, LN, TINTA)
    # the loom: from the strap at her hips to the bough; the woven end, the threads
    B0, B1 = vet(.372, .262), vet(.640, .640); u = (B1 - B0) / np.hypot(*(B1 - B0)); n = vet(-u[1], u[0]); C = np.hypot(*(B1 - B0)); L = T.em(B0[0], B0[1], 1, atan2(u[1], u[0])); h = .082
    T.linha(ab([(.690, .690), (.665, .680), B1 + n * h * .8]), .006, OCRE); T.linha(ab([(.735, .600), (.690, .620), B1 - n * h * .8]), .006, OCRE)
    a = braco_(T, (.340, .478), (.430, .420), (.485, .470), .062, esc(pele, .12), .012); mao(T.em(.488, .473, .088, a + .1), 'plana', esc(pele, .1), z=.016)
    L.forma(caixa(0, -h, C, h), '#fbf1da', .020, .003, .004, linha=(LN * .8, TINTA))
    [L.linha([(0, y), (C, y)], .0032, c, .5) for y, c in zip(np.linspace(-h * .95, h * .95, 26), [roupa, '#e58f86', TURQ, '#e0a32e'] * 7)]
    tec = .235; L.forma(caixa(0, -h, tec, h), '#fdf3dc', .024, .004, .005, linha=(LN, TINTA))
    for x0, x1, c in ((.0, .018, VERM), (.018, .030, OCRE), (.108, .118, TURQ), (.118, .136, VERM), (.136, .146, TURQ), (.205, .217, OCRE), (.217, tec, VERM)):
        L.forma(caixa(x0, -h, x1, h), c, .027, .002, .003, linha=(LN * .6, TINTA))
    G = L.em(.069, 0, .072, -pi / 2); G.z0 = .022; borboleta(G, OCRE, VERM, TURQ, LN * .8 / .072); [roseta(L, .069, s * .058, .016, 8, VERM2, OCRE2, .028, LN * .6) for s in (-1, 1)]
    [roseta(L, .176, y, .022, 8, c, d, .028, LN * .7) for y, c, d in ((-.050, TURQ, CREME), (0, VERM2, OCRE2), (.050, TURQ, CREME))]
    for x, r, c in ((.300, .013, '#b8794a'), (.375, .010, '#d9a45a')): L.forma(mo.fita([(x, -h - .030), (x, h + .030)], r * 2), c, .030, .006, .008, linha=(LN, TINTA))
    for x in (0, C):
        L.forma(mo.fita([(x, -h - .034), (x, h + .034)], .028), '#9c5c34', .030, .008, .010, linha=(LN, TINTA))
        [L.forma(bola(x, s * (h + .036), .018), OCRE, .033, .006, .008, linha=(LN, TINTA)) for s in (-1, 1)]
    # the blouse, sewn with flowers; the strap at her hips
    f = cv([(.195, .510), (.250, .535), (.340, .530), (.385, .495), (.392, .430), (.355, .360), (.345, .270), (.160, .265), (.172, .350), (.168, .440)], 8)
    pano(T, f, roupa, ([(.24, .50), (.225, .40), (.205, .28)], [(.29, .50), (.285, .40), (.265, .28)], [(.34, .49), (.335, .40), (.315, .28)]), .026, LN, .016, .055, .018)
    with T.dentro(f):
        barra(T, ab([(.15, .282), (.25, .275), (.36, .285)]), .034, ((0, 1, CREME), (.3, .7, TURQ)), .032)
        [roseta(T, x, y, .019, 8, CREME, OCRE, .032, LN * .7) for x, y in ((.215, .345), (.285, .335), (.330, .400), (.255, .410))]
    T.risco(f, LN, TINTA)
    # the head
    pescoco(T, (.292, .505), (.306, .590), .066, pele, .024); colar(T, [(.205, .512), (.262, .468), (.330, .458), (.385, .488)], .034, .036, contas=5, cores=(CREME, PLUMA2, OCRE2), franja=.034)
    cara(H, pele, 'moca', z=.030, pint=lambda h: (h.mancha(bola(.20, .375, .080, .062), '#d9604e', .55), h.mancha(bola(.200, .375, .024), CREME)), baixo=.7, labio='#b83a3a')
    cabelo(H, 'risca', z=.036); brinco(H, 1, z=.046, r=.090)
    w = LN / .205
    [pena(H, (x, 1.0), a, .52, .115, c, .034, q, (w * .8, TINTA), t, esc(c, .5)) for x, a, c, q,
        t in ((-.10, 1.95, PLUMA, .5, OCRE2), (-.02, 1.72, PLUMA2, .5, OCRE2), (.10, 1.42, PLUMA2, -.4, OCRE2), (.18, 1.20, PLUMA, -.4, OCRE2))]
    f = mo.fita(ab([(-.42, .70), (-.24, .88), (.04, .945), (.33, .85)]), .10); H.forma(f, PLUMA, .042, .008, .012, linha=(w, TINTA))
    [roseta(H, x, y, r, 8, c, d, .046, w * .8) for x, y, r, c, d in ((-.40, .70, .10, CREME, VERM), (-.23, .885, .115, VERM2, OCRE2), (.03, .955, .125, CREME, VERM), (.27, .895, .105, VERM2, OCRE2))]
    # the nearer arm: the bobbin that goes through
    a = braco_(T, (.235, .460), (.262, .325), (.430, .330), .074, pele, .038); f = cv([(.180, .515), (.262, .505), (.300, .440), (.285, .395), (.205, .392), (.172, .440)], 7)
    T.forma(f, roupa, .042, .010, .025, linha=(LN, TINTA)); sombreia(T, f, roupa, (-.5, .8), .10); barra(T, ab([(.190, .400), (.245, .396), (.290, .412)]), .020, ((0, 1, OCRE2),), .046)
    pulseira(T, (.386, .329), (.412, .330), .054, z=.048); mao(T.em(.434, .331, .096, a + .10), 'pinca', pele, z=.046)
    fio_ = ab([(.520, .355), (.590, .300), (.640, .230), (.600, .160), (.560, .200), (.600, .260), (.668, .225)], 14); T.linha(fio_, .0062, TINTA); T.linha(fio_, .0036, '#f9d060')
    borboleta(T.em(.668, .215, .125, -.35), '#f3a83a', VERM, TURQ, LN / .125); colibri(T.em(.585, .845, .185, .10, True), LN / .185)
    fio_ = ab([(.505, .855), (.460, .84), (.430, .875), (.400, .92)], 12); borboleta(T.em(.555, .125, .085, .3), TURQ, AZUL, VERM2, LN / .085)
    G = T.em(.045, .06, .30); tagete(G, 3, LN / .30, '#e8942e')
    return acaba(T)


# ------------------------------ Chalchiuhtlicue ------------------------------
def chalchiuhtlicue():
    """The lady of the skirt of jade: the skirt is a river, with its fish, its reeds and one who paddles home; in her two hands the shell and the bead weigh the same."""
    T = nova('#f1e4c3', 91); T.pena = .30; T.mancha(caixa(-1, -1, 2, 2), ('#fbf3dc', '#e3cf9c', (.44, .66), .62)); T.mancha(bola(.440, .690, .235, n=90), '#e9b25a', .55)
    T.mancha(bola(.440, .690, .215, n=90), '#fbf3dc'); T.mancha(bola(.440, .690, .185, n=90), '#f3d9a0', .8)
    for P, c in (([(-.1, .30), (.08, .40), (.20, .345), (.34, .42), (.50, .34), (.66, .41), (.9, .33), (.9, .0), (-.1, .0)], '#cfd9a8'),
                ([(-.1, .22), (.10, .30), (.28, .25), (.56, .28), (.74, .30), (.9, .24), (.9, .0), (-.1, .0)], '#a8c78c')):
        T.forma(cv(P, 8), c, .002, .006, .03, linha=(LN * .7, esc(c, .5)))
    juncos(T.em(.725, .115, .36, 0), 6, 4, LN / .36, .95); juncos(T.em(.035, .175, .30, 0), 4, 8, LN / .30, .85)
    pele = PELES['sol']; blu = '#2f7f9f'
    # the fan of pleated paper behind her neck, the braids
    G = T.em(.440, .640)
    for i, a in enumerate(np.linspace(-.10, pi + .10, 17)):
        G.forma([(cos(a - .088) * .05, sin(a - .088) * .05), (cos(a - .088) * .180, sin(a - .088) * .150), (cos(a) * .196, sin(a) * .164), (cos(a + .088) * .180, sin(a + .088) * .150),
            (cos(a + .088) * .05, sin(a + .088) * .05)], (AZUL2, CREME)[i % 2], .006 + .001 * (i % 2), .005, .010, linha=(LN * .8, TINTA))
    for s in (-1, 1):                                                 # (the tassels)
        x = .440 + s * .128; T.linha(ab([(.440 + s * .08, .735), (x, .70), (x + s * .004, .63)]), .010, TINTA); T.linha(ab([(.440 + s * .08, .735), (x, .70), (x + s * .004, .63)]), .006, OCRE2)
        T.forma(cv([(x - .020, .640), (x - .028, .575), (x - .020, .560), (x + .024, .560), (x + .030, .575), (x + .022, .640)], 5), CREME, .014, .008, .012, linha=(LN, TINTA))
        [T.linha([(x + q, .632), (x + q * 1.25, .566)], LN * .6, '#a89468', .5) for q in (-.012, 0, .012)]; T.forma(bola(x, .644, .021), blu, .018, .007, .010, linha=(LN, TINTA))
    # the skirt that is a river
    E = ab([(.352, .392), (.335, .320), (.265, .245), (.120, .190), (-.10, .165)], 12); D = ab([(.90, .040), (.735, .110), (.625, .185), (.560, .290), (.532, .392)], 12)
    f = np.vstack([E, [(-.1, -.1), (.9, -.1)], D]); T.forma(f, ('#3fb59a', '#1c7f92', (.44, .36), (.36, .02)), .016, .016, .05, linha=(LN * 1.1, TINTA)); p = mo.via(f, True)
    with T.dentro(p):
        for i, k in enumerate(np.linspace(.04, .96, 12)):
            A = ab([(.352 + k * .180, .400), (.335 + k * .225, .30), (.255 + k * .37, .215 - k * .035), (.09 + k * .60, .165 - k * .085), (-.12 + k * .75, .135 - k * .20)], 12)
            w = .010 if i % 2 else .006; T.forma(mo.fita(A, [w * .5, w, w * 1.7, w * 1.3, .0004], (0, 0)), ('#8fd8c0', '#156a78')[i % 2], .019, .004, .004)
        for j, (y, r) in enumerate(((.372, .0085), (.345, .0085))):
            [T.forma(bola(x, y - .02 * (1 - ((x - .442) / .12) ** 2), r), (JADE2, CREME)[(i + j) % 2], .026, .004, .006, linha=(LN * .7, TINTA)) for i, x in enumerate(np.linspace(.350, .535, 10))]
    T.risco(p, LN * 1.1, TINTA)
    for x, y, k, g, v, c in ((.440, .215, .095, -.55, False, (OCRE, VERM)), (.330, .080, .120, .10, True, (VERM2, OCRE2)), (.560, .085, .100, .25, True, (OCRE2, VERM2)),
                (.170, .040, .085, .05, False, (CREME, VERM2))):
        F = T.em(x, y, k, g, v); F.z0 = .018; peixe(F, *c, LN / k)
    for x, y, s in ((.690, .030, -1), (.470, .035, 1), (.050, .085, 1)):
        c = T.em(x, y, 1, 0, s < 0); c.z0 = .018; voluta(c, ab([(-.050, -.020), (-.020, -.008), (.0, .014), (.004, .036)]), .024, '#dff3e2', 1.2, .015, -1, .006, LN * .9, '#2a8f9d')
    # the canoe on her skirt
    c = T.em(.205, .135, 1, .06); c.z0 = .022; c.forma(cv([(-.115, .040), (-.080, .008), (.075, .008), (.118, .044), (.075, .030), (-.075, .028)], 7), '#9c5c34', .012, .008, .012, linha=(LN, TINTA))
    c.forma(cv([(-.020, .024), (-.026, .075), (.004, .088), (.026, .070), (.022, .024)], 6), CREME, .006, .008, .012, linha=(LN * .9, TINTA))
    c.linha(ab([(.010, .070), (.040, .050), (.052, .060)]), .013, TINTA); c.linha(ab([(.010, .070), (.040, .050), (.052, .060)]), .009, pele)
    c.linha([(.040, .110), (.062, -.012)], .0085, TINTA); c.linha([(.040, .110), (.062, -.012)], .0045, OCRE2); c.forma(bola(.004, .105, .017), pele, .010, .006, .008, linha=(LN * .9, TINTA))
    c.forma(cv([(-.036, .108), (.004, .140), (.044, .108), (.004, .114)], 5), OCRE2, .014, .005, .008, linha=(LN * .9, TINTA))
    [c.forma(cv([(x, .028), (x + .008, .050), (x + .020, .028)], 4), g_, .010, .004, .006, linha=(LN * .7, TINTA)) for x, g_ in ((-.068, OCRE), (-.052, OCRE2), (.050, OCRE))]
    # the waist, the arms that weigh
    f = cv([(.350, .575), (.400, .600), (.485, .600), (.540, .575), (.545, .500), (.525, .385), (.358, .385), (.340, .500)], 7); T.forma(f, '#e9dfc0', .018, .014, .04, linha=(LN, TINTA))
    [T.linha(ab([(x, .47), (x, .39)]), LN * .7, '#a89468', .5) for x in (.39, .42, .46, .49)]
    S = ab([(.350, .398), (.442, .382), (.534, .398)]); T.forma(mo.fita(S, .042), VERM2, .030, .008, .012, linha=(LN, TINTA))
    [joia(T, p[0], p[1], .016, .035, (JADE, CREME, OCRE), True, .7, LN * .6) for p, a in ao_longo(S, 5)]
    a = braco_(T, (.350, .545), (.225, .440), (.165, .520), .072, pele, .022); pulseira(T, (.192, .485), (.176, .506), .052, z=.034); mao(T.em(.163, .524, .100, a + .55), 'concha', pele, z=.032)
    concha(T.em(.118, .590, .042, .15), 1, .040, LN / .040)
    a = braco_(T, (.538, .545), (.655, .445), (.690, .530), .072, pele, .022, -1); pulseira(T, (.673, .487), (.684, .512), .052, z=.034)
    mao(T.em(.691, .534, .100, a - .75).em(0, 0, 1, pi, True), 'concha', pele, z=.032)
    G = T.em(.730, .604); joia(G, 0, 0, .038, .036, (JADE, JADE2, '#0f5a48'), False, 1.4, LN); [G.mancha(cv([(-.026, .010), (-.010, .028), (.006, .030), (-.012, .018)], 5), '#e6fff0', .8)]
    # the poncho of jade, pointed before, its tassels
    f = cv([(.325, .560), (.385, .610), (.500, .610), (.562, .560), (.590, .505), (.520, .478), (.442, .420), (.362, .478), (.292, .505)], 5)
    pano(T, f, '#2a8f86', ([(.40, .58), (.38, .53), (.350, .49)], [(.48, .58), (.50, .53), (.535, .49)], [(.42, .57), (.425, .52), (.432, .44)], [(.46, .57), (.460, .52), (.452, .44)]), .030, LN,
        .014, .04, .015)
    e = ab([(.588, .508), (.520, .482), (.442, .426), (.364, .482), (.294, .508)], 10); barra(T, e, .032, ((0, 1, CREME), (.30, .70, VERM2)), .038)
    for p, a in ao_longo(e, 13):
        T.forma(cv([(p[0] - .005, p[1] - .012), (p[0] - .008, p[1] - .036), (p[0] + .008, p[1] - .036), (p[0] + .005, p[1] - .012)], 4), OCRE2, .040, .004, .005, linha=(LN * .8, TINTA))
    pescoco(T, (.440, .575), (.436, .640), .066, pele, .026)
    [T.forma(mo.fita(ab([(.372 - i * .010, .590 - i * .004), (.440, .545 - i * .024), (.508 + i * .010, .590 - i * .004)]), .020), c, .040 + .001 * i, .006, .008, linha=(LN, TINTA)) for i,
        c in enumerate((JADE, JADE2))]
    [T.forma(bola(p[0], p[1], .0115), (JADE, CREME)[i % 2], .046, .006, .008, linha=(LN * .8, TINTA)) for i, (p, a) in enumerate(ao_longo(ab([(.360, .588), (.440, .498), (.520, .588)]), 13))]
    # the head, looking to the shell
    H = T.em(.432, .606, .178, .04, True); w = LN / .178; cabelo(H, 'longo', z=.018)
    cara(H, pele, 'moca', z=.034, olho='#3a2a20', pint=lambda h: [h.mancha(caixa(-.1, y, .26, y + .035), '#1f5f86') for y in (.30, .37)], labio='#a83434', baixo=.2); cabelo(H, 'risca', z=.040)
    brinco(H, 1, z=.050, c=(JADE, CREME, OCRE))
    B_ = ab([(-.44, .70), (-.24, .88), (.05, .93), (.36, .84)]); f = mo.fita(B_, .20); H.forma(f, blu, .046, .010, .016, linha=(w, TINTA))
    barra(H, B_, .20, ((.0, .20, CREME), (.80, 1., CREME)), .050, w); [H.forma(bola(p[0], p[1], .042), OCRE2, .052, .005, .006, linha=(w * .8, TINTA)) for p, a in ao_longo(B_, 6)]
    [pena(H, (x, 1.0), a, .40, .10, c, .040, 0, (w * .8, TINTA), CREME, esc(c, .5)) for x, a, c in ((-.10, 1.95, PLUMA), (.10, 1.25, PLUMA), (.0, 1.6, PLUMA2))]
    H.forma(mo.fita(ab([(-.62, -.36), (-.36, -.41), (-.10, -.36)]), .085), VERM2, .046, .006, .010, linha=(w, TINTA))
    [H.forma(bola(x, -.39 + .06 * abs(x + .36), .030), OCRE2, .050, .004, .006, linha=(w * .7, TINTA)) for x in (-.50, -.36, -.22)]
    return acaba(T)


# ------------------------------ the eagle warrior ------------------------------
def _capacete_aguia(H, l, z=.040):
    """The helmet: the eagle's head closed over his, its beak hooked before his brow."""
    w = l[0]; [pena(H, (-.36 + i * .035, .34 + i * .10), pi + .62 - i * .20, .42, .13, ('#5b3b28', '#8a5c38')[i % 2], z - .008 + .001 * (i % 2), .12, (w * .8, TINTA), CREME) for i in range(9)]
    G = cv([(.42, .87), (.44, 1.04), (.26, 1.24), (-.04, 1.29), (-.34, 1.14), (-.52, .82), (-.52, .42), (-.38, .10), (-.24, .14), (-.20, .44), (-.10, .66), (.08, .78), (.26, .82)], 8)
    H.forma(G, '#8a5c38', z, .016, .03, linha=l)
    with H.dentro(G):
        for j in range(7):
            for i in range(11):
                x, y = -.62 + i * .115 + .057 * (j % 2), 1.27 - j * .13
                pena(H, (x + .1, y + .05), pi + .55 - i * .03 + j * .10, .20, .110, ('#f1e6cc', '#a87444', '#7a5233', '#d9b98a')[(i * 2 + j) % 4], z + .001 + .0002 * j, 0, (w * .55, TINTA), None)
    H.risco(G, w, TINTA); H.forma(cv([(.34, 1.13), (.54, 1.13), (.78, 1.02), (.90, .82), (.88, .62), (.78, .74), (.62, .85), (.44, .86), (.32, .84)], 8), OCRE, z + .008, .014, .03, linha=l)
    H.linha(ab([(.36, .935), (.56, .945), (.78, .83)]), [w, w * 1.3, w * .4], TINTA, .6); H.mancha(bola(.52, 1.05, .030, .018), TINTA)
    H.mancha(cv([(.42, 1.08), (.60, 1.09), (.76, .99), (.60, 1.05)], 5), cla(OCRE, .6), .8)
    H.forma(cv([(-.02, .13), (.12, -.03), (.34, -.11), (.56, -.08), (.70, .02), (.56, -.17), (.32, -.21), (.08, -.14), (-.10, .02)], 7), OCRE, z + .002, .008, .014, linha=l)
    H.forma(bola(.19, 1.02, .088), OCRE2, z + .010, .006, .010, linha=l); H.mancha(bola(.205, 1.02, .046), TINTA); H.mancha(bola(.225, 1.045, .016), '#fffaf0')
    H.linha(ab([(.04, 1.10), (.20, 1.145), (.36, 1.06)]), [w, w * 2.6, w], TINTA)


def aguia():
    """The soldier of the sun leaps from the height of the steps, the mantle of plumes open: for a moment he flies."""
    T = nova('#9ccdd2', 101); T.pena = .30; T.mancha(caixa(-1, -1, 2, 2), ('#d3ebe0', '#5aa3b4', (.46, .62), .62)); X, Y = .445, .600
    T.mancha(bola(X, Y, .292, n=90), '#e2703a'); T.mancha(bola(X, Y, .278, n=90), '#fdf3d4'); T.mancha(bola(X, Y, .215, n=90), '#fffbee'); T.risco(bola(X, Y, .212, n=90), .003, '#eec98a')
    [T.mancha(mo.poe([(.222, -.020), (.268, 0), (.222, .020)], X, Y, 2 * pi * (i + .5) / 18), ('#e2703a', '#f0a64a')[i % 2]) for i in range(18)]
    # the city far below, the steps he left
    [T.forma(P, c, .002, .004, .01, linha=(LN * .7, esc(c, .5))) for P,
        c in (([(.50, -.05), (.50, .060), (.55, .060), (.55, .085), (.60, .085), (.60, .110), (.68, .110), (.68, .085), (.73, .085), (.73, .060), (.78, .060), (.78, -.05)], '#c98f6a'),
        ([(.60, .110), (.60, .135), (.68, .135), (.68, .110)], VERM2))]
    P = [(-.05, .300)]; x, y = .060, .300
    for i in range(6): P += [(x, y), (x, y - .058)]; x += .058; y -= .058
    P += [(x, -.05), (-.05, -.05)]; T.forma(P, '#efe2c2', .006, .008, .012, linha=(LN, TINTA)); x, y = .060, .300
    for i in range(6):
        T.forma(caixa(-.05, y - .020, x, y), VERM, .010, .004, .006, linha=(LN * .8, TINTA))
        [T.forma(bola(q, y - .039, .0085), OCRE, .009, .003, .005, linha=(LN * .6, TINTA)) for q in np.arange(x - .022, -.02, -.040)]; x += .058; y -= .058
    pele = PELES['cobre']; pl = ['#7a5233', '#5b3b28']
    CORES = dict(rem=['#6a452c', '#8a5c38'], ponta='#241a17', cob=['#efe2c4'], cob2=[OCRE], braco='#a87444', fio=OCRE2, raque='#2a1c14', ponta1='#6a452c')
    # the wings of his mantle
    asa(T, (.420, .545), (.565, .690), (.735, .700), (-pi / 2 + .25, .05), (.250, .270, .190), (6, 7), CORES, .008, 1.05, (LN, TINTA))
    asa(T, (.360, .530), (.225, .645), (.085, .620), (-pi / 2 - .25, pi - .05), (.225, .235, .160), (6, 7), CORES, .008, 1.05, (LN, TINTA))
    # the farther leg behind him, the farther arm to the spear
    a = perna_(T, (.385, .300), (.250, .245), (.150, .330), .100, esc(pele, .18), .014, 1); pe(T.em(.147, .334, .110, a + pi / 2 + .1), esc(pele, .18), VERM, z=.018)
    joelheira(T, (.226, .262), a, .064)
    # the spear
    A_, B_ = vet(.235, .521), vet(.700, .188); d = B_ - A_; c = np.hypot(*d); G = T.em(A_[0], A_[1], 1, atan2(d[1], d[0]))
    a = braco_(T, (.455, .500), (.590, .430), (.582, .325), .070, esc(pele, .12), .030)
    # the nearer leg, the knee high
    a = perna_(T, (.400, .310), (.545, .305), (.520, .165), .112, pele, .024, -1); pe(T.em(.519, .160, .122, -.38), pele, VERM, z=.028); joelheira(T, (.538, .268), a, .072, z=.034)
    # the coat of plumes, the sash
    f = cv([(.318, .540), (.360, .560), (.440, .558), (.482, .530), (.475, .440), (.452, .350), (.465, .268), (.318, .255), (.335, .350), (.322, .450)], 8)
    T.forma(f, '#8a5c38', .028, .016, .05, linha=(LN, TINTA))
    with T.dentro(f):
        for j in range(8, -1, -1):
            [pena(T, (x + (.0125 if j % 2 else 0), .560 - j * .034), -pi / 2, .056, .029, ('#f1e6cc', '#a87444', '#7a5233')[(i + j) % 3], .030 + .0003 * (9 - j), 0, (LN * .7, TINTA),
                None if (i + j) % 3 == 0 else OCRE2, None, .72) for i, x in enumerate(np.arange(.300, .500, .025))]
        for i, (a, b) in enumerate(((.345, .520), (.445, .525), (.395, .470), (.350, .440), (.455, .455), (.400, .405), (.345, .385), (.448, .385))):   # (balls of white down)
            [T.forma(bola(a + cos(q) * .0085, b + sin(q) * .0085, .0085, n=12), '#fffaf0', .040, .004, .006, linha=(LN * .5, '#8a7a62')) for q in np.arange(5) * 2 * pi / 5 + i]; T.mancha(bola(a, b, .011, n=12), '#fffaf0')
    T.risco(f, LN, TINTA)
    [pena(T, (x, .335), -pi / 2 + (x - .40) * 3.4 - .15, .100, .034, ((VERM2, OCRE), (PLUMA, PLUMA2))[j][i % 2], .034 + .001 * j, .1, (LN * .8, TINTA), CREME) for j in (0,) for i,
        x in enumerate(np.linspace(.330, .458, 7))]
    S = ab([(.325, .345), (.392, .330), (.458, .345)]); T.forma(mo.fita(S, .042), VERM, .038, .007, .012, linha=(LN, TINTA))
    [joia(T, p[0], p[1], .014, .043, (TURQ, CREME, OCRE), True, .7, LN * .6) for p, a in ao_longo(S, 4)]
    avental(T, [(.388, .338), (.352, .262), (.282, .205)], .066, .100, z=.040)
    pescoco(T, (.402, .545), (.412, .600), .074, pele, .030); colar(T, [(.322, .540), (.372, .498), (.435, .490), (.482, .522)], .036, .040, contas=4, cores=(VERM2, CREME, TURQ), franja=.036)
    # the head
    H = T.em(.420, .568, .178, -.12); C = H.em(-.16, 1.16); plumas(C, 1.45, 2.95, ((.04, .66, 7, (PLUMA, PLUMA2), OCRE2, .15), (.03, .34, 6, (VERM2, CREME), None, .11)), .032, LN / .178, -.25)
    cara(H, pele, 'nobre', z=.034, pint=lambda h: (h.mancha(caixa(-.4, .285, .8, .44), '#e0a32e'), h.mancha(caixa(-.4, .275, .8, .295), TINTA)), brava=1, boca=1)
    _capacete_aguia(H, (LN / .178, TINTA), .042); brinco(H, 3, z=.054, r=.085, x=-.06, y=.31)
    G.forma(mo.fita([(-.05, 0), (c, 0)], .018), '#b8794a', .046, .006, .008, linha=(LN, TINTA)); [G.linha([(x, -.009), (x + .012, .009)], .006, VERM) for x in np.linspace(.0, .16, 6)]
    [pena(G, (c - .035, 0), pi + s * q, .085, .026, k, .045, 0, (LN * .8, TINTA), CREME) for q, k in ((.75, PLUMA2), (.40, VERM2)) for s in (-1, 1)]
    G.forma(cv([(c - .040, -.012), (c - .010, -.034), (c + .030, -.028), (c + .110, 0), (c + .030, .028), (c - .010, .034), (c - .040, .012)], 6), '#2b2a38', .050, .009, .014, asp=.14,
        linha=(LN, TINTA))
    [G.linha(ab(q), .0035, '#a9b0cc') for q in ([(c - .01, .020), (c + .03, .008), (c + .085, .002)], [(c + .0, -.020), (c + .02, -.006)])]
    G.forma(caixa(c - .052, -.014, c - .026, .014), OCRE, .052, .005, .006, linha=(LN, TINTA))
    # the nearer arm drives the spear
    a = braco_(T, (.345, .505), (.232, .390), (.345, .385), .082, pele, .044)
    [pena(T, (.290 - i * .014, .452 - i * .014), -pi / 2 - .35, .062, .022, c, .048, 0, (LN * .7, TINTA), CREME) for i, c in enumerate((VERM2, OCRE, TURQ))]
    pulseira(T, (.296, .455), (.278, .437), .088, z=.052); pulseira(T, (.300, .387), (.324, .386), .060, z=.052); mao(T.em(.348, .385, .100, a + .80), 'punho', pele, z=.052)
    mao(T.em(.582, .322, .096, -pi / 2 - .35), 'punho', esc(pele, .08), z=.052)
    return acaba(T, .4)


FAZ = dict(huitzilopochtli=huitzilopochtli, tlaloc=tlaloc, tezcatlipoca=tezcatlipoca, coatlicue=coatlicue, mictlantecuhtli=mictlantecuhtli, xipe=xipe, xochiquetzal=xochiquetzal,
    chalchiuhtlicue=chalchiuhtlicue, aguia=aguia, macuahuitl=macuahuitl)



if __name__ == '__main__': banca('asteca', FAZ)
