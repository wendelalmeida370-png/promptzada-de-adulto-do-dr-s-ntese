# asteca_gente: the people of the march — the warriors of the eagle and of the jaguar, the captains with their standards at the back, the one who
# blows the shell, the drum, the priest with the smoke, the lord with his flowers, the lady with the maize —, each dressed from head to foot
# in what is his. A figure walks to the right, a unit high to the crown (what it wears goes above); every plume, strap and seam is drawn.
from asteca_figuras import *

LN = .0105


def rosto(H, pele=PELE, pint=None, ln=.052, cabelo=True, brinco=TURQ, fala=False, mulher=False):
    """A face from the side, a unit from the chin to the crown: the strong nose, the heavy lid, the ear's great spool, the paint across it."""
    l = (ln, TINTA)
    if cabelo: H.forma(cv([(-.02, .98), (.24, .90), (.30, .76), (.10, .70), (-.04, .52), (-.06, .30), (-.14, .06 if not mulher else -.30), (-.34, .02 if not mulher else -.36), (-.46, .28), (-.47, .62), (-.30, .90)], 7), '#1a1413', .020, .02, .1, linha=l)
    F_ = cv([(.18, .92), (.32, .74), (.355, .62), (.42, .54), (.56, .42), (.55, .36), (.42, .345), (.475, .285), (.455, .235), (.40, .225), (.455, .175), (.43, .115), (.36, .10), (.385, .02), (.27, -.05), (.06, -.02), (-.12, .10), (-.14, .40), (-.06, .72), (.04, .88)], 6); H.forma(F_, pele, .024, .03, .14, linha=l)
    if pint:
        with H.dentro(F_): [H.mancha(caixa(-.4, a, .7, b), c) for a, b, c in pint]
    H.linha(ab([(.44, .235), (.34, .235), (.29, .26)]), ln * .9, TINTA); H.linha(ab([(.46, .36), (.40, .40), (.43, .46)]), ln * .7, mix(pele, TINTA, .6)); E = cv([(.125, .555), (.21, .625), (.33, .585), (.35, .545), (.24, .515)], 6); H.forma(E, '#efe6d2', .028, .002, .02, linha=(ln * .8, TINTA)); H.mancha(bola(.265, .567, .042, .048), TINTA); H.linha(ab([(.07, .56), (.20, .650), (.36, .590)]), [ln * .8, ln * 1.7, ln], TINTA); H.linha(ab([(.10, .70), (.22, .745), (.35, .69)]), [ln * .7, ln * 1.5, ln * .8], TINTA)
    if brinco: H.forma(bola(-.09, .36, .115), brinco, .032, .014, .05, linha=l); H.forma(bola(-.09, .36, .050), CREME, .038, .006, .03, linha=(ln * .7, TINTA))
    if cabelo and not mulher: H.linha(ab([(.23, .90), (.10, .76), (-.05, .66)]), ln * .8, '#4a3a34')


def perna(L, hx, kx, ax, pele, som, ln=LN, perneira=None, alto=0., pata=None):
    """A leg from the side, its sandal tied, its band under the knee (pata: the pelt's own foot, or the eagle's)."""
    k = mix(pele, TINTA, .30) if som else pele; z = .005 if som else .012; l = (ln, TINTA); y = alto; f = une(mo.fita(ab([(hx, .50), (kx, .285 + y * .5), (ax, .055 + y)], 9), [.135, .118, .080, .088, .064, .046]), cv([(ax - .036, .062 + y), (ax + .022, .064 + y), (ax + .064, .040 + y), (ax + .122, .024 + y), (ax + .124, .006 + y), (ax + .02, .004 + y), (ax - .042, .007 + y)], 5)); L.forma(f, k, z, .012, .035, linha=l)
    if pata == 'onca' and not som: manchas(L, f, (min(hx, ax) - .08, .05, max(hx, ax) + .14, .52), .052, .018, 3, a=1.4)
    if perneira:
        c0, c1 = perneira; q = np.array([kx + (ax - kx) * .22, .285 + y * .5 - .052]); G = L.em(q[0], q[1], 1, atan2(ax - kx, .23) * 1.); G.z0 = z - .004
        for i in range(5): pena(G, ((i - 2) * .020, -.004), -pi / 2 + (i - 2) * .10, .080, .026, c1[i % len(c1)], .006, 0, (ln * .75, TINTA), CREME)
        G.forma(caixa(-.050, -.014, .050, .014), c0, .012, .006, .012, linha=(ln * .85, TINTA)); [G.mancha(bola(x, 0, .006), CREME) for x in (-.030, 0, .030)]
    G = L.em(ax, y); G.z0 = z - .004; G.forma(cv([(-.046, .004), (.128, .004), (.128, -.010), (-.046, -.010)], 3), '#d9b26a', .006, .003, .006, linha=(ln * .8, TINTA)); G.forma(cv([(-.050, .0), (-.052, .058), (-.020, .066), (-.004, .012)], 5), VERM if not som else VINHO, .010, .004, .01, linha=(ln * .75, TINTA)); G.linha(ab([(-.02, .052), (.022, .058), (.044, .036)]), .012, VERM); G.linha(ab([(.044, .036), (.078, .008)]), .009, VERM); G.forma(cv([(.030, .062), (.052, .078), (.062, .050), (.044, .040)], 5), VERM2, .012, .004, .01, linha=(ln * .6, TINTA))


def braco(L, S, M, lado, pele, som, ln=LN, manga=None, mao_=True, a=.170, b=.165, pulso=None):
    """An arm from the shoulder S to the hand M, its elbow on the side told; manga: the suit's sleeve. → the hand, and its angle."""
    S, M = np.array(S), np.array(M); d = M - S; l_ = min(hypot(*d), (a + b) * .985); u = d / max(hypot(*d), 1e-6); h = max(0, a * a - ((l_ * l_ + a * a - b * b) / (2 * l_)) ** 2) ** .5; E = S + u * (l_ * l_ + a * a - b * b) / (2 * l_) + np.array([-u[1], u[0]]) * h * lado; M = S + u * l_; v = (M - E) / max(hypot(*(M - E)), 1e-6); n = np.array([-v[1], v[0]]); z = .008 if som else .030; k = mix(pele, TINTA, .28) if som else pele; l = (ln, TINTA)
    if mao_: L.forma(cv([M - n * .026 - v * .008, M - n * .032 + v * .026, M - n * .018 + v * .054, M + n * .016 + v * .056, M + n * .032 + v * .028, M + n * .026 - v * .008], 6), PELE if not som else mix(PELE, TINTA, .28), z + .004, .010, .02, linha=l); [L.linha([M + n * t + v * .020, M + n * t + v * .050], ln * .55, TINTA) for t in (-.010, .008)]
    f = mo.fita(ab([S, E, M], 9), [.088, .078, .062, .062, .050, .040]); L.forma(f, k, z, .014, .035, linha=l)
    if manga == 'onca' and not som: manchas(L, f, (min(S[0], E[0], M[0]) - .05, min(S[1], E[1], M[1]) - .05, max(S[0], E[0], M[0]) + .05, max(S[1], E[1], M[1]) + .05), .050, .017, 5)
    if manga == 'aguia': [pena(L, E + (S - E) * t, atan2(*(-v[::-1])) if 0 else atan2(-1, -.4 if lado > 0 else .2) + (t - .5) * .5, .15 - .02 * abs(t - .5), .034, (('#5b3b28', '#7a5233')[i % 2] if not som else '#4a3022'), z - .003, .2, (ln * .75, TINTA), CREME, None) for i, t in enumerate(np.linspace(-.3, 1., 8))]
    if pulso and not som: q = M - v * .022; L.forma(mo.fita([q - n * .030, q + n * .030], .034, (0, 0)), pulso, z + .006, .006, .012, linha=(ln * .8, TINTA)); L.mancha(bola(q[0], q[1], .008), CREME)
    return M, atan2(v[1], v[0])


# ------------------------------ what they carry ------------------------------
def escudo(L, tipo=0, ln=.05):
    """The round shield, a unit across its radius: its device of plume-work, the fringe that hangs."""
    l = (ln, TINTA)
    for i in range(9): x = -.86 + i * .215; y = -(max(.02, 1 - x * x)) ** .5 * .94; pena(L, (x, y + .06), -pi / 2 + x * .10, .62 + .06 * (i % 2), .20, ((PLUMA, PLUMA2), (OCRE, CREME), (VERM2, CREME), (TURQ, CREME))[tipo % 4][i % 2], -.004, 0, (ln * .7, TINTA), CREME if tipo % 2 == 0 else VERM, None)
    c = ((OCRE, VERM), (CREME, TURQ), (TURQ, OCRE), (VERM, CREME))[tipo % 4]; L.forma(bola(0, 0, 1, n=48), c[1], .006, .010, .10, linha=l); f = bola(0, 0, .84, n=44); L.forma(f, c[0], .012, .010, .16, linha=(ln * .8, TINTA))
    with L.dentro(f):
        if tipo % 4 == 0: [L.forma(une(caixa(-1, y, 1, y + .16), caixa(-.46, y + .14, .46, y + .29), caixa(-.20, y + .27, .20, y + .42)), VERM, .018, .004, .03, linha=(ln * .7, TINTA)) for y in (-.62, .12)]
        elif tipo % 4 == 1: [L.forma(cv(mo.poe([(.10, -.16), (.70, -.26), (.92, 0), (.70, .26), (.10, .16)], 0, 0, a), 5), (VERM, OCRE)[k % 2], .016, .010, .08, linha=(ln * .7, TINTA)) for k, a in enumerate(np.arange(4) * pi / 2 + pi / 4)]; joia(L, 0, 0, .24, .024, (TURQ, CREME, VERM), w=ln * .7)
        elif tipo % 4 == 2: [L.forma(cv([(-1, y), (-.4, y + .20), (.3, y + .02), (1, y + .20), (1, y + .46), (.3, y + .28), (-.4, y + .46), (-1, y + .26)], 6), CREME, .016, .008, .05, linha=(ln * .7, TINTA)) for y in (-.72, -.12, .48)]
        else: [L.forma(bola(x, y, .19), OCRE, .018, .014, .10, linha=(ln * .7, TINTA)) for x, y in ((0, .02), (-.46, .30), (.46, .30), (-.40, -.40), (.40, -.40), (0, .60), (0, -.66))]
    [L.mancha(bola(cos(a) * .92, sin(a) * .92, .035, n=8), CREME) for a in np.arange(16) * pi / 8]


def espada(L, k=1., ln=.010):
    """The wooden blade edged with chips of dark stone, held at the origin, .52 up."""
    [L.forma([(s * .028, y - .030), (s * .062, y - .018), (s * .062, y + .018), (s * .028, y + .030)], '#2c2a30', .020, .004, .01, linha=(ln * .6, TINTA)) for s in (-1, 1) for y in np.linspace(.17, .47, 5)]; L.forma(cv([(-.012, -.10), (.012, -.10), (.014, .09), (.036, .14), (.036, .50), (0, .53), (-.036, .50), (-.036, .14), (-.014, .09)], 4), '#b8794a', .022, .008, .02, linha=(ln, TINTA)); [L.linha([(-.034, y), (.034, y + .03)], .010, VERM) for y in (.20, .30, .40)]; L.forma(bola(0, -.11, .018), OCRE, .024, .006, .01, linha=(ln * .8, TINTA))


def lanca(L, comp=1.0, ln=.010, cor=VERM, abaixo=.45):
    """A spear, its leaf of flaked stone and a tuft of plumes under it."""
    [pena(L, (0, comp - .16), -pi / 2 + a, .13, .032, c, .018, 0, (ln * .7, TINTA), CREME) for a, c in ((-.75, PLUMA), (.75, PLUMA), (-.38, cor), (.38, cor), (0, OCRE))]; L.forma(mo.fita([(0, -abaixo), (0, comp - .12)], .020), '#b8794a', .022, .006, .01, linha=(ln, TINTA)); L.forma(cv([(-.016, comp - .13), (-.040, comp - .06), (0, comp + .05), (.040, comp - .06), (.016, comp - .13)], 5), '#d9cdb8', .026, .008, .02, linha=(ln, TINTA)); [L.linha([(-.02, comp - .02 - i * .03), (.004, comp - .035 - i * .03)], .005, PEDRA) for i in range(3)]; L.forma(caixa(-.018, comp - .16, .018, comp - .125), cor, .028, .004, .01, linha=(ln * .8, TINTA))


def dardos(L, ln=.009):
    """Three darts and the thrower."""
    for d in (-.07, 0, .07): a = pi / 2 + d; u = np.array([cos(a), sin(a)]); L.forma(mo.fita([-u * .16, u * .40], .013), '#c99a5c', .016, .004, .008, linha=(ln * .8, TINTA)); L.forma(cv([u * .40 + [-.016, 0], u * .47, u * .40 + [.016, 0]], 4), '#d9cdb8', .020, .004, .008, linha=(ln * .7, TINTA)); [pena(L, -u * (.06 + q * .05), a + s * 2.5, .055, .020, (PLUMA2, VERM2)[q], .018, 0, (ln * .6, TINTA)) for q in (0, 1) for s in (-1, 1)]


def bandeira(L, jeito=0, ln=.010):
    """The standard worn at the back: a pole, its panel of plumes and gold (jeito 0), the fan of long plumes round a disc (1), the butterfly (2)."""
    L.forma(mo.fita([(0, -.25), (0, .30)], .020), '#b8794a', -.004, .004, .008, linha=(ln, TINTA))
    if jeito == 0: L.forma(caixa(-.035, .20, .185, .54), OCRE, -.002, .006, .01, linha=(ln, TINTA)); [L.forma(caixa(-.035, y, .185, y + .055), VERM, .002, .004, .01, linha=(ln * .7, TINTA)) for y in (.235, .345, .455)]; [pena(L, (x, .53), pi / 2 + (x - .075) * 1.6, .15, .046, (PLUMA, PLUMA2)[i % 2], -.006, 0, (ln * .8, TINTA), OCRE2) for i, x in enumerate(np.linspace(-.02, .17, 6))]; [pena(L, (.185, y), -.2, .085, .036, CREME, -.006, 0, (ln * .7, TINTA), VERM) for y in np.linspace(.23, .51, 6)]
    elif jeito == 1: G = L.em(.02, .32); leque(G, -.45, pi + .45, .06, .30, 15, (PLUMA, PLUMA2), OCRE2, .062, -.006, ln * .85, None, 1.15); leque(G, -.45, pi + .45, .05, .15, 13, (VERM2, CREME), None, .048, -.003, ln * .75, None, 1.1); joia(G, 0, 0, .070, .002, (TURQ, CREME, OCRE), True, 1.5, ln * .9)
    else: G = L.em(.03, .40, .40, .15); borboleta(G, OCRE, VERM, TURQ, ln / .40); [pena(L, (.03 + d, .42), pi / 2 - d * 5, .20, .044, PLUMA, -.007, 0, (ln * .8, TINTA), OCRE2) for d in (-.05, -.018, .018, .05)]


def tambor(L, ln=.011):
    """The standing drum, .48 high, its feet cut in steps, the jaguar's hide drawn over it."""
    L.forma(une(caixa(-.13, .11, .13, .44), caixa(-.13, 0, -.06, .12), caixa(.06, 0, .13, .12), caixa(-.13, .08, -.03, .13), caixa(.03, .08, .13, .13)), '#9c5c34', .010, .020, .06, linha=(ln, TINTA)); L.forma(caixa(-.135, .30, .135, .335), VERM, .016, .008, .012, linha=(ln * .8, TINTA)); L.forma(caixa(-.135, .135, .135, .165), TURQ, .016, .008, .012, linha=(ln * .8, TINTA)); joia(L, 0, .232, .050, .016, (OCRE, CREME, VERM), w=ln * .7); [L.linha(ab([(s * .06, .18), (s * .105, .23), (s * .06, .285)]), [.006, .018, .006], OCRE2) for s in (-1, 1)]; f = cv([(-.145, .40), (-.145, .455), (.145, .455), (.145, .40), (.07, .375), (0, .395), (-.07, .375)], 4); L.forma(f, COURO, .022, .010, .02, linha=(ln, TINTA)); manchas(L, f, (-.15, .37, .15, .46), .045, .014, 2)


# ------------------------------ what they wear ------------------------------
def penacho_(H, tipo, ln):
    """What the head bears, in the face's measures."""
    l = (ln, TINTA); C = H.em(-.02, .74)
    if tipo == 'aguia':                                               # (the face looks out of the eagle's beak)
        for i in range(8): a = pi + .55 - i * .24; pena(H, (-.30 + i * .03, .50 + i * .075), a, .52, .15, ('#5b3b28', '#7a5233')[i % 2], .012 + .001 * (i % 2), .15, (ln * .8, TINTA), CREME)
        H.forma(cv([(-.50, .10), (-.56, .60), (-.34, 1.10), (.08, 1.28), (.42, 1.20), (.60, 1.02), (.42, .92), (.22, .84), (.08, .70), (-.02, .42), (-.10, .12), (-.28, -.04)], 8), '#7a4c2c', .034, .03, .14, linha=l); [H.linha(ab([(x, y), (x + .05, y + .03), (x + .08, y - .01)]), ln * .8, OCRE2) for x, y in ((-.42, .30), (-.40, .50), (-.36, .70), (-.24, .88), (-.30, .34), (-.26, .56), (-.18, .74), (-.06, 1.0), (.08, 1.08), (-.12, .90))]
        H.forma(cv([(.36, 1.16), (.60, 1.14), (.84, .96), (.92, .66), (.80, .74), (.66, .88), (.42, .92)], 8), OCRE, .042, .024, .08, linha=l); H.forma(cv([(-.06, .06), (.10, -.10), (.40, -.18), (.62, -.10), (.40, -.24), (.06, -.20), (-.16, -.06)], 6), OCRE, .034, .016, .05, linha=l); H.forma(bola(.27, 1.06, .072), OCRE2, .046, .010, .04, linha=l); H.mancha(bola(.285, 1.06, .036), TINTA); H.linha(ab([(.14, 1.12), (.28, 1.16), (.40, 1.08)]), ln * 1.4, TINTA); leque(H.em(-.06, 1.20), 1.75, 3.0, .04, .62, 7, (PLUMA, PLUMA2), OCRE2, .13, .020, ln * .8, None, 1.15, -.3)
    elif tipo == 'onca':
        leque(H.em(-.26, 1.10), 1.35, 3.05, .04, .66, 9, (PLUMA, VERM2), OCRE2, .13, .010, ln * .8, None, 1.15, -.25); G = H.em(.02, .72, 1.02, .16); H.forma(cv([(-.52, .10), (-.50, .62), (-.20, .80), (.02, .70), (-.06, .30), (-.14, .0), (-.34, -.10)], 7), COURO, .016, .02, .10, linha=l); manchas(H, cv([(-.52, .10), (-.50, .62), (-.20, .80), (.02, .70), (-.06, .30), (-.14, .0), (-.34, -.10)], 7), (-.55, -.1, 0, .8), .20, .075, 2); G.z0 = .010
        cabeca_meia(G, ln)
        H.forma(cv([(-.12, .02), (.10, -.12), (.40, -.16), (.58, -.06), (.62, -.18), (.42, -.28), (.06, -.26), (-.20, -.10)], 7), COURO, .034, .016, .05, linha=l); [H.forma(cv([(x - .03, -.13), (x + .03, -.13), (x + .01, -.13 + h)], 4), CREME, .032, .006, .02, linha=(ln * .7, TINTA)) for x, h in ((.34, .08), (.44, .09), (.54, .17))]
    elif tipo == 'leque': leque(C, .55, 3.35, .20, .80, 15, (PLUMA, PLUMA2), OCRE2, .15, .010, ln * .8, None, 1.15, -.15); leque(C, .60, 3.30, .20, .40, 13, (VERM2, CREME), None, .11, .014, ln * .75, None, 1.05); faixa_testa(H, ln, VERM)
    elif tipo == 'cauda': [pena(H, (-.20, .90 - i * .05), pi - .95 + i * .26, 1.15 - .07 * i, .13, (PLUMA, PLUMA2)[i % 2], .010 + .001 * i, .85, (ln * .8, TINTA), OCRE2, OCRE2) for i in range(6)]; leque(H.em(.10, .96), .85, 2.5, .02, .36, 7, (CREME, VERM2), None, .11, .014, ln * .8, None, 1.1); faixa_testa(H, ln, TURQ)
    elif tipo == 'coluna': H.forma(cv([(-.28, .84), (-.34, 1.30), (.24, 1.30), (.22, .84)], 3), VERM, .024, .02, .08, linha=l); [H.forma(caixa(-.33, y, .235, y + .06), OCRE, .032, .008, .03, linha=(ln * .7, TINTA)) for y in (.96, 1.14)]; leque(H.em(-.05, 1.28), .55, 2.6, .02, .50, 9, (PLUMA, PLUMA2), OCRE2, .13, .016, ln * .8, None, 1.12); faixa_testa(H, ln, TURQ)
    elif tipo == 'flores': faixa_testa(H, ln, VERM); [flor(H.em(x, y, .17, g), 1, c, c2, CREME, .034, ln * .8 / .17) for x, y, g, c, c2 in ((-.30, .86, .7, CREME, VERM), (.24, .92, -.5, CREME, VERM), (-.04, .96, .1, VERM2, OCRE2))]
    elif tipo == 'simples': faixa_testa(H, ln, VERM); [pena(H, (-.10, .92), pi / 2 + a, .62, .13, c, .018, .3, (ln * .8, TINTA), t, None) for a, c, t in ((.30, PLUMA, OCRE2), (.75, CREME, VERM2), (.52, VERM2, CREME))]


def cabeca_meia(G, ln):
    """The jaguar's upper jaw and brow over a face (the helmet)."""
    l = (ln, TINTA); C = cv([(-.50, -.10), (-.46, .16), (-.32, .36), (-.06, .46), (.16, .42), (.34, .32), (.50, .28), (.62, .20), (.64, .06), (.54, -.02), (.36, -.02), (.18, -.06), (.02, -.02), (-.20, -.14)], 8); [G.forma(cv([(x - .03, .0), (x + .03, .0), (x, -h)], 4), CREME, .032, .006, .02, linha=(ln * .7, TINTA)) for x, h in ((.28, .10), (.38, .10), (.53, .22))]; G.forma(C, COURO, .036, .03, .14, linha=l)
    with G.dentro(C): G.mancha(cv([(.36, .0), (.46, .16), (.60, .16), (.70, .0), (.5, -.06)], 6), CREME); [G.mancha(bola(x, y, r, r * .7, .5, 10), MANCHA) for x, y, r in ((-.34, .10, .06), (-.22, .24, .055), (-.06, .32, .05), (.08, .34, .035), (-.14, .06, .055), (-.02, .16, .04), (.20, .30, .025))]
    G.forma(cv([(.54, .25), (.64, .20), (.66, .10), (.58, .08), (.52, .16)], 6), '#8c4a3c', .046, .012, .04, linha=(ln * .8, TINTA)); G.forma(cv([(.10, .12), (.20, .21), (.33, .17), (.30, .10), (.18, .08)], 6), OCRE2, .046, .010, .04, linha=(ln * .9, TINTA)); G.mancha(bola(.235, .14, .036, .042), TINTA); G.linha(ab([(.06, .14), (.18, .235), (.36, .16)]), [ln, ln * 1.8, ln], TINTA); [G.linha([(x, .02), (x + .012, .035)], ln, TINTA) for x in (.48, .54, .58)]; G.forma(cv([(-.34, .30), (-.38, .50), (-.24, .60), (-.10, .50), (-.10, .38)], 6), COURO, .042, .02, .06, linha=l); G.mancha(cv([(-.28, .36), (-.30, .47), (-.22, .52), (-.16, .45), (-.17, .38)], 6), VERM2)


def faixa_testa(H, ln, cor): H.forma(mo.fita(ab([(-.45, .62), (-.24, .80), (.04, .83), (.285, .77)]), [.11, .13, .13, .10]), cor, .034, .016, .05, linha=(ln, TINTA)); [joia(H, x, y, .048, .042, (CREME, OCRE, VERM), w=ln * .6) for x, y in ((-.32, .745), (-.12, .820), (.09, .828), (.24, .785))]


def tronco(L, traje, cor, cor2, ln=LN):
    """The dress from the neck to the knee."""
    l = (ln, TINTA); T0 = cv([(-.105, .795), (-.02, .815), (.075, .790), (.110, .72), (.095, .60), (.100, .50), (-.110, .50), (-.105, .60), (-.130, .72)], 8)
    def ponta(c0, c1, larg=.096, comp=.25, x=.030):                     # (the sash round the waist, its broad end hanging in front, fringed)
        F_ = [(x - larg * .46, .53), (x + larg * .46, .53), (x + larg * .60, .53 - comp), (x - larg * .60, .53 - comp)]; L.forma(F_, c0, .022, .006, .012, linha=l); [L.forma(caixa(x - larg * .59, .53 - comp + q, x + larg * .59, .53 - comp + q + h), c, .026, .003, .008, linha=(ln * .6, TINTA)) for q, h, c in ((.020, .022, c1), (.062, .012, OCRE), (.094, .022, c1))]; [L.linha([(x + d * larg, .53 - comp), (x + d * larg, .505 - comp)], .009, c1) for d in (-.5, -.25, 0, .25, .5)]
        L.forma(caixa(-.112, .505, .108, .548), c1, .030, .008, .014, linha=l); [L.mancha(bola(q, .526, .008), CREME) for q in np.linspace(-.095, .092, 7)]
    if traje in ('aguia', 'onca'):
        f = cv([(-.105, .795), (-.02, .815), (.075, .790), (.112, .72), (.100, .60), (.130, .46), (.110, .36), (-.120, .36), (-.140, .47), (-.108, .60), (-.132, .72)], 8); L.forma(f, COURO if traje == 'onca' else '#6b4329', .016, .020, .06, linha=l)
        if traje == 'onca': manchas(L, f, (-.15, .34, .15, .82), .066, .025, 7)
        else:
            with L.dentro(f): [pena(L, (x + (.013 if j % 2 else 0), .80 - j * .044), -pi / 2, .066, .036, ('#7a5233', '#5b3b28', '#8c6440')[(i + j) % 3], .020 + .0002 * (12 - j), 0, (ln * .6, TINTA), CREME, None, .60) for j in range(9, -1, -1) for i, x in enumerate(np.arange(-.14, .15, .034))]
        ponta(cor, cor2)
    elif traje == 'acolchoado':
        f = cv([(-.110, .800), (-.02, .818), (.080, .795), (.122, .72), (.106, .60), (.135, .40), (-.135, .40), (-.112, .60), (-.138, .72)], 7); L.forma(f, cor, .016, .020, .06, linha=l)
        with L.dentro(f): [L.linha([(x - .3, .3), (x + .3, .9)], ln * .55, mix(cor, TINTA, .45), .6) for x in np.arange(-.45, .46, .052)]; [L.linha([(x + .3, .3), (x - .3, .9)], ln * .55, mix(cor, TINTA, .45), .6) for x in np.arange(-.45, .46, .052)]; L.forma(caixa(-.2, .395, .2, .432), cor2, .024, .006, .012, linha=(ln * .8, TINTA))
        [pena(L, (x, .405), -pi / 2, .075, .034, (VERM2, OCRE, PLUMA2)[i % 3], .012, 0, (ln * .7, TINTA), CREME) for i, x in enumerate(np.linspace(-.115, .115, 8))]; ponta(CREME, cor2)
    elif traje == 'plumas':
        f = cv([(-.110, .800), (-.02, .818), (.080, .795), (.122, .72), (.106, .60), (.140, .42), (-.140, .42), (-.112, .60), (-.138, .72)], 7); L.forma(f, cor, .014, .018, .05, linha=l)
        with L.dentro(f): [pena(L, (x + (.018 if j % 2 else 0), .83 - j * .068), -pi / 2, .110, .042, (cor, cor2)[j % 2], .018 + .0003 * (8 - j), 0, (ln * .65, TINTA), CREME if j % 2 else OCRE2, None) for j in range(6, -1, -1) for x in np.arange(-.16, .17, .036)]
        ponta(CREME, VERM)
    elif traje == 'manto':                                             # (a long tunic, and the lord's mantle knotted on the shoulder)
        L.forma(T0, CREME, .012, .016, .05, linha=l); f = cv([(-.115, .805), (.0, .800), (.085, .800), (.070, .70), (.035, .55), (.030, .36), (.020, .20), (-.20, .175), (-.215, .36), (-.165, .60), (-.150, .74)], 8); L.forma(cv([(-.10, .55), (.10, .55), (.125, .30), (-.10, .28)], 5), CREME, .012, .014, .05, linha=l); ponta(VERM, OCRE); L.forma(f, cor, .028, .016, .024, linha=l)
        with L.dentro(f):
            [joia(L, x + (.05 if j % 2 else 0), .72 - j * .095, .027, .036, (cor2, CREME, VERM), w=ln * .6) for j in range(6) for x in (-.19, -.09, .01)]; e = ab([(.085, .800), (.070, .70), (.035, .55), (.030, .36), (.020, .20), (-.20, .175)], 10); L.linha(e, .040, VERM); L.linha(e, .012, OCRE2)
        [L.linha(ab([(-.10 + d, .70), (-.13 + d, .48), (-.14 + d, .22)]), ln * .6, mix(cor, TINTA, .5), .7) for d in (0, .07)]; L.forma(cv([(-.02, .80), (.02, .845), (.055, .81), (.02, .775)], 6), cor, .044, .012, .02, linha=l); L.forma(cv([(.02, .80), (.075, .765), (.055, .72), (.02, .77)], 5), cor, .042, .008, .02, linha=l)
    elif traje == 'sacerdote':
        f = cv([(-.110, .800), (-.02, .818), (.080, .795), (.122, .72), (.106, .60), (.135, .26), (-.150, .24), (-.115, .60), (-.138, .72)], 7); L.forma(f, '#2b2526', .016, .020, .06, linha=l)
        with L.dentro(f): [L.linha(ab([(x, .80), (x * 1.1, .5), (x * 1.35, .2)]), ln * .6, '#574b48', .6) for x in (-.08, -.03, .02, .07)]; [L.forma(caixa(-.2, y, .2, y + h), c, .024, .005, .01, linha=(ln * .7, TINTA)) for y, h, c in ((.275, .045, VERM), (.335, .018, OCRE))]; [L.mancha(bola(x, .298, .011), CREME) for x in np.arange(-.14, .15, .036)]
    elif traje == 'huipil':                                            # (the lady's long blouse over her skirt)
        L.forma(cv([(-.095, .50), (.095, .50), (.118, .062), (-.130, .062)], 4), cor2, .008, .012, .020, linha=l); [L.forma(caixa(-.125, y, .116, y + .026), c, .014, .005, .01, linha=(ln * .7, TINTA)) for y, c in ((.085, CREME), (.125, VERM), (.20, CREME))]; f = cv([(-.105, .800), (.0, .815), (.080, .795), (.125, .70), (.120, .55), (.125, .34), (-.135, .34), (-.130, .55), (-.140, .70)], 7); L.forma(f, cor, .016, .020, .06, linha=l)
        with L.dentro(f): L.forma(caixa(-.05, .58, .05, .66), VERM, .024, .005, .01, linha=(ln * .7, TINTA)); [L.forma(caixa(-.2, y, .2, y + h), c, .024, .004, .01, linha=(ln * .7, TINTA)) for y, h, c in ((.355, .036, VERM), (.405, .016, TURQ))]; [L.mancha(bola(x, .373, .009), OCRE2) for x in np.arange(-.12, .13, .032)]; [L.linha([(x, .345), (x, .70)], ln * .5, mix(cor, TINTA, .35), .6) for x in (-.085, .085)]
    # the collar
    if traje != 'sacerdote':
        for i in range(11): a = -pi / 2 + (i - 5) * .24; pena(L, (-.012 + cos(a) * .055, .800 + sin(a) * .020), a, .064, .028, (PLUMA2, OCRE, VERM2)[i % 3], .046, 0, (ln * .65, TINTA), CREME)
        L.forma(mo.fita(ab([(-.085, .808), (-.012, .768), (.066, .800)]), .036), TURQ, .052, .010, .014, linha=(ln * .85, TINTA)); [L.mancha(bola(x, y, .008), CREME) for x, y in ((-.066, .795), (-.040, .780), (-.012, .774), (.018, .778), (.045, .790))]


def anda(L, traje='onca', cor=CREME, cor2=VERM, pele=PELE, pint=None, cocar='onca', maos=((.27, .70), (.16, .60)), dobra=(-1, 1), atras=None, meio=None, frente=None, costas=None, passo=1., perneira=(OCRE, (VERM2, CREME)), fala=None, mulher=False, joelho=0.):
    """One of the march. maos: where the farther and the nearer hand are; atras(L), meio(L, hand), frente(L, hand): what goes behind it all, in the farther hand, in the nearer; costas: the standard at the back; fala: the scroll of the voice, its colour."""
    s = passo * (.42 if traje in ('manto', 'huipil', 'sacerdote') else 1.); pelo = {'onca': COURO, 'aguia': '#7a5233'}.get(traje); mg = traje if pelo else None; cp = pelo or pele; pulso = OCRE if traje != 'sacerdote' else None
    if atras: atras(L)
    if costas is not None: G = L.em(-.115, .70, .74, .10); bandeira(G, costas)
    perna(L, .030, .030 + .095 * s, .165 * s, cp, True, perneira=perneira if traje != 'huipil' else None, alto=joelho); perna(L, -.030, -.026 - .020 * s, -.160 * s, cp, False, perneira=perneira if traje != 'huipil' else None, pata=mg)
    M1, a1 = braco(L, (.070, .755), maos[0], dobra[0], cp, True, manga=mg)
    if meio: meio(L.em(M1[0], M1[1]), a1)
    tronco(L, traje, cor, cor2); L.forma(cv([(-.055, .80), (-.05, .87), (.04, .87), (.045, .795)], 4), pele, .040, .012, .03, linha=(LN, TINTA)); H = L.em(-.018, .838, .172); H.z0 = .022; rosto(H, pele, pint, LN / .172, cocar not in ('aguia', 'onca'), TURQ if traje != 'sacerdote' else OCRE, mulher=mulher); penacho_(H, cocar, LN / .172)
    if frente and getattr(frente, 'antes', False): frente(L.em(*maos[1]), 0)
    M2, a2 = braco(L, (-.085, .750), maos[1], dobra[1], cp if not mulher else pele, False, manga=mg, pulso=pulso)
    if frente and not getattr(frente, 'antes', False): G = L.em(M2[0], M2[1]); G.z0 = .02; frente(G, a2)
    if fala: G = L.em(.110, .905); voluta(G, ab([(0, 0), (.045, .012), (.080, .050)]), .040, fala, 1.25, .034, 1, .012, LN * .9, VERM if fala != VERM2 else OCRE2)
    return L


def antes(f): f.antes = True; return f
def pega(x, y, d=0): return lambda G, a: x(G.em(0, 0, 1, y), *([] if not d else d))


H_M, CHAO = 1.0, os.environ.get('CHAO', '#1f4c5e')
def marcha(P=None):
    """The march to the throne: twelve who walk, no two alike, each with his own dress, arms and voice; between them the smoke, the flowers, the butterflies that are the dead who fought. 6.4 m, closed on itself, no one over its ends."""
    T = Tela(L_MARCHA, H_M, 2048, 512, CHAO, 2, True, False, 31); T.pena = .22; R(T, 0, .045, REB, .030, .010, .02, linha=(.006, TINTA)); R(T, .045, .070, OCRE, .022, .004, .01, linha=(.005, TINTA)); R(T, .070, .082, '#54160f', .008); R(T, .955, 1.0, REB, .030, .010, .02, linha=(.006, TINTA)); R(T, .940, .955, TURQ, .022, .004, .008, linha=(.005, TINTA)); y0 = .092; E = lambda x, k=.685: T.em(x, y0, k); u = L_MARCHA / 12; X = lambda i: (i + .5) * u - .05
    esc = lambda t, r=.150: (lambda G, a=0: escudo(G.em(.0, .0, r), t, LN / r)); g = np.random.default_rng(5)
    preto = [(.30, .50, '#2a2020')]; am = [(.44, .66, OCRE), (.16, .28, OCRE)]; ver = [(-.1, .24, VERM)]; az = [(.66, 1., AZUL), (.0, .16, AZUL)]
    # 1 the shell, 2 eagle, 3 jaguar, 4 the captain with his standard, 5 the priest with smoke, 6 quilted with darts, 7 the lord, 8 the drum, 9 the plumed one, 10 the lady with maize, 11 eagle with spear, 12 jaguar with the fan
    def concha_(G, a): b = G.em(.035, .035, .30, .25); b.z0 = .01; buzio(b, LN / .30)
    anda(E(X(0)), 'plumas', VERM2, OCRE, PELE, az, 'coluna', ((.215, .80), (.165, .825)), (-1, -1), frente=concha_, perneira=(TURQ, (OCRE, CREME)))
    voluta(T.em(X(0) + .30, .74, .9), ab([(0, 0), (.03, .05), (.02, .10)]), .05, CREME, 1.3, .035, -1, .010, .007, TURQ)
    anda(E(X(1)), 'aguia', CREME, VERM, PELE, am, 'aguia', ((.285, .60), (.17, .66)), (-1, 1), meio=lambda G, a: escudo(G.em(.02, .0, .155), 0, LN / .155), frente=pega(espada, -.18))
    anda(E(X(2)), 'onca', TURQ, CREME, PELE, ver, 'onca', ((.27, .74), (.03, .50)), (-1, 1), meio=pega(espada, -.42), frente=esc(1), fala=OCRE2, joelho=.03)
    anda(E(X(3)), 'acolchoado', CREME, TURQ, PELE, preto, 'leque', ((.26, .62), (.10, .555)), (-1, 1), meio=lambda G, a: lanca(G, .53), frente=esc(2), costas=0, fala=CREME, perneira=(VERM, (PLUMA2, CREME)))
    def fumo(G, a):
        G.linha([(-.10, -.012), (.12, .022)], .026, TINTA); G.linha([(-.10, -.012), (.12, .022)], .015, BARRO); G.forma(cv([(.09, .05), (.10, -.01), (.14, -.03), (.19, -.01), (.205, .05)], 6), BARRO, .02, .012, .03, linha=(LN, TINTA)); G.mancha(bola(.148, .050, .040, .012), '#f0a24a')
        for P_, w_, s, c in (([(.14, .07), (.12, .14), (.17, .20)], .044, 1, '#d9cdb8'), ([(.16, .07), (.21, .12), (.20, .19), (.25, .25)], .040, -1, '#b9ad9c')): voluta(G, ab(P_), w_, c, 1.3, .034, s, .012, LN * .85, '#8a7f72')
    def bolsa(G, a): G.linha([(0, .0), (0, -.07)], .014, OCRE); G.forma(cv([(-.05, -.06), (.05, -.06), (.066, -.18), (-.066, -.18)], 4), CREME, .02, .012, .03, linha=(LN, TINTA)); joia(G, 0, -.125, .028, .028, (VERM, OCRE, CREME), w=LN * .6); [G.linha([(x, -.18), (x, -.215)], .010, VERM2) for x in (-.05, -.025, 0, .025, .05)]
    anda(E(X(4)), 'sacerdote', pint=[(.26, 1., '#2f2422')], cocar='cauda', maos=((.27, .64), (.06, .50)), dobra=(-1, 1), meio=fumo, frente=bolsa, perneira=None)
    anda(E(X(5)), 'acolchoado', OCRE, VERM, PELE, am, 'simples', ((.27, .60), (.135, .70)), (-1, 1), meio=lambda G, a: escudo(G.em(.01, .0, .150), 3, LN / .150), frente=pega(dardos, -.10), costas=1, perneira=(VERM, (OCRE2, CREME)))
    def ramo(G, a): G.linha(ab([(0, -.05), (.01, .05), (.03, .10)]), .016, PLUMA3, .4); [flor(G.em(x, y, .062, g_), 1, c, c2, CREME, .02, LN * .8 / .062) for x, y, g_, c, c2 in ((-.01, .10, .5, VERM2, OCRE2), (.085, .085, -.7, CREME, VERM), (.04, .125, -.1, ROSA, OCRE2))]
    def abano(G, a): leque(G.em(.0, .10), .55, pi - .55, .03, .16, 9, (TURQ, OCRE), CREME, .046, .02, LN * .8, None, 1.1); G.forma(mo.fita([(0, -.12), (0, .10)], .018), '#b8794a', .024, .006, .01, linha=(LN * .8, TINTA)); joia(G, 0, .11, .034, .03, (VERM, CREME, OCRE), True, 1., LN * .7)
    anda(E(X(6)), 'manto', TURQ, OCRE, PELE, None, 'cauda', ((.255, .72), (.175, .58)), (-1, -1), meio=ramo, frente=abano, fala=CREME, perneira=(OCRE, (PLUMA2, CREME)))
    d = E(X(7) - .02); tambor(d.em(.255, 0, .98)); anda(d, 'plumas', TURQ, PLUMA2, PELE, ver, 'leque', ((.31, .665), (.235, .535)), (-1, 1), perneira=(OCRE, (VERM2, OCRE)), passo=.7)
    anda(E(X(8) + .03), 'acolchoado', VERM2, CREME, PELE, az, 'coluna', ((.27, .66), (.02, .52)), (-1, 1), meio=pega(espada, -.25), frente=esc(0), costas=2, fala=OCRE2, perneira=(TURQ, (CREME, OCRE)))
    def cesta(G, a):
        [G.forma(cv(mo.poe([(-.022, 0), (-.030, .06), (0, .13), (.030, .06), (.022, 0)], x, .015, -x * 4), 5), OCRE if i % 2 else OCRE2, .018, .010, .02, linha=(LN * .8, TINTA)) for i, x in enumerate((-.06, -.02, .02, .06))]; [folha(G, (x, .02), pi / 2 - x * 14, .11, .035, PLUMA2, .016, -x * 6, LN * .7) for x in (-.085, .085)]; G.forma(cv([(-.115, .03), (.115, .03), (.080, -.055), (-.080, -.055)], 5), BARRO, .026, .014, .04, linha=(LN, TINTA)); G.linha([(-.10, .0), (.10, .0)], .014, CREME); G.linha([(-.09, -.025), (.09, -.025)], .008, VERM)
    anda(E(X(9), .665), 'huipil', CREME, TURQ, '#b06c46', [(.14, .30, '#c98a5a')], 'flores', ((.235, .64), (.215, .625)), (-1, -1), meio=cesta, mulher=True, perneira=None)
    anda(E(X(10)), 'aguia', TURQ, CREME, PELE, preto, 'aguia', ((.27, .66), (.04, .52)), (-1, 1), meio=lambda G, a: lanca(G, .50, cor=VERM2), frente=esc(3))
    anda(E(X(11)), 'onca', VERM, OCRE, PELE, am, 'onca', ((.275, .60), (.16, .70)), (-1, 1), meio=lambda G, a: escudo(G.em(.01, .0, .155), 1, LN / .155), frente=pega(dardos, -.05), costas=1)
    F = T.folha(vario=.10, corte=.0016, mao=.0005); tempo(F, .15, .012, .06, '#a8926c', .5, .20); a = F.assa(raios=(.003, .010, .028))
    if P: P.trim('marcha', 'marcha', (0, 1), H_M, L_MARCHA)
    return a


if __name__ == '__main__': t = time.time(); a = marcha(); ver(a, os.path.join(DIR, 'marcha-olho.png')); print('%.1f s' % (time.time() - t))
