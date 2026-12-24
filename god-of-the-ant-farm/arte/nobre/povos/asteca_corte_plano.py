# asteca_corte_plano: the flat art of the Aztec palace that is lived in — «o jaguar e as plumas» (planos/interiores-3-onda-a.md §8): the frieze of
# the hummingbirds, the wall of the lake where the lord eats, the wheel of the study, the woven mat.
#   VENV/bin/python arte/nobre/povos/asteca_corte_plano.py [what …] [--meio] [--pesa | --grava]
# what: colibris lago roda petate (all of them by default). Each is made and kept in $NOBRE_RASCUNHO as numbers and as a lit look at it;
# --meio: at half its pixels, only to look; --grava makes what is still missing there and writes js/nobre-asteca-corte-2.js.
#
# The hand is that of the halls (asteca_plano, asteca_figuras, asteca_gente): a flat colour shut in a brown line that swells to one side,
# every plume counted. What is new is the place: a room to eat and to talk in, so nothing is told but the garden, the water and who lives by them.
from asteca_gente import *
from asteca_codice import AGUA, AGUA2, AGUA3
from asteca_plano import _fibra

of = Oficina('asteca', grupo='corte'); DIR = of.dir
# (the line of the walls where one lives is burnt earth, not the scribe's soot: seen across a room, soot shuts every shape in the same black wire)
TINTA = '#54291a'
for _m in [m for n, m in sys.modules.items() if n.startswith('asteca_') and hasattr(m, 'TINTA')]: _m.TINTA = TINTA
CAL, CAL2 = '#efe6d2', '#e6d9bd'                                      # (the lime of these walls: under the white of the plaster, never over it)
LILAS, LILAS2, ROXO, AMAR, VERDE2, LARANJA = '#8d6a9c', '#b69ac0', '#5b3f6e', '#efc04a', '#6fae62', '#d9772c'
vai = lambda a, b, n=60: np.linspace(a, b, n)


# ------------------------------ the hummingbirds ------------------------------
BEIJA = [dict(dorso='#2a9d9a', d2='#8fd6c4', ventre=CREME, gola='#c23a2c', g2='#f08a5a', coroa='#1f7a55', rem=['#41516e', '#5a6d8c'], cob=['#2a9d9a', '#227f88'], cob2=['#8fd6c4'], cauda=['#1f7a55', '#a12d22']),
         dict(dorso='#d9772c', d2='#f4c25e', ventre=CREME, gola='#a12d22', g2='#e8604a', coroa='#d9772c', rem=['#5b3a2e', '#7a5140'], cob=['#d9772c', '#c4602a'], cob2=['#efc04a'], cauda=['#a24a22', '#2c211d']),
         dict(dorso='#1f7a55', d2='#8cc97c', ventre='#e6d6a8', gola='#7c4f94', g2='#c59ad0', coroa='#1f7a55', rem=['#33443c', '#4c6357'], cob=['#1f7a55', '#3f9a68'], cob2=['#8cc97c'], cauda=['#5b3f6e', '#1f7a55']),
         dict(dorso='#2b5f94', d2='#86b7dc', ventre=CREME, gola='#e0a32e', g2='#f7dc8a', coroa='#2b5f94', rem=['#2f3b5a', '#475a80'], cob=['#2b5f94', '#3f7cb4'], cob2=['#86b7dc'], cauda=['#1d3f68', '#c4523a']),
         dict(dorso='#3f9a68', d2='#b8dc8a', ventre=CREME, gola='#2a9d9a', g2='#a5e4d4', coroa='#a12d22', rem=['#4a3a34', '#6b564a'], cob=['#3f9a68', '#2f8058'], cob2=['#b8dc8a'], cauda=['#c4523a', '#efc04a']),
         dict(dorso='#a9486f', d2='#eaa0b4', ventre=CREME, gola='#1f7a55', g2='#9ad68a', coroa='#7d2f52', rem=['#4b3448', '#6b4c66'], cob=['#a9486f', '#8a3a5c'], cob2=['#eaa0b4'], cauda=['#5b3f6e', '#2a9d9a'])]


def asa_fina(L, c, ln, z, escuro=False, k=1.):
    """The narrow blade of a wing: its shoulder at the origin, its tip up, the long quills laid back to the left."""
    e = (lambda q: [mix(x, TINTA, .30) for x in q]) if escuro else (lambda q: q)
    asa(L, (0, 0), (-.015 * k, .15 * k), (-.13 * k, .40 * k), (pi + .12, pi / 2 + .26), (.17 * k, .27 * k, .33 * k), (5, 8), dict(rem=e([mix(q, CREME, .22) for q in c['rem']]), ponta=None, cob=e(c['cob']), cob2=e(c['cob2']), braco=e([c['dorso']])[0], fio=c['d2'], raque=mix(c['rem'][1], CREME, .55)), z, 1.12, (ln * .72, TINTA), not escuro, (.04, -.16))


def beija(L, c, g=.55, w1=.35, w2=-.25, ln=.013, cabeca=None, cauda=0.):
    """A hummingbird on the wing, .95 from the bill's tip to the tail's: c its plumage; g how it leans, w1 and w2 how the near and the far wing are turned; the bill keeps level (cabeca: its angle)."""
    l = (ln, TINTA); z = .012; B = L.em(0, 0, 1, g); hz = -g * .9 if cabeca is None else cabeca - g
    for i, d in enumerate((-.42, .42, -.22, .22, 0)): pena(B, (-.24, -.012), pi + .10 + cauda + d, .34 - abs(d) * .10, .088, c['cauda'][i % 2], z - .005 + .0008 * i, .20 + cauda * .4, l, CREME, mix(c['cauda'][i % 2], TINTA, .5), .74)
    asa_fina(B.em(.085, .085, .96, w2), c, ln, z - .003, True)
    for s in (0, .05): B.linha(ab([(-.02 + s, -.10), (-.05 + s, -.145), (-.015 + s, -.165)]), [ln * 1.3, ln * .8], TINTA)
    C = cv([(-.31, -.012), (-.20, .062), (-.02, .122), (.14, .128), (.225, .075), (.215, -.03), (.10, -.112), (-.08, -.108), (-.22, -.062)], 9); B.forma(C, c['dorso'], z, .016, .07, linha=l)
    with B.dentro(C):
        B.forma(cv([(-.34, -.03), (-.16, .0), (.04, -.012), (.24, .035), (.34, -.06), (.10, -.18), (-.16, -.16)], 8), c['ventre'], z + .004, .008, .05); [B.linha(ab([(x, -.045 - .02 * (i % 2)), (x - .028, -.060 - .02 * (i % 2)), (x - .050, -.054 - .02 * (i % 2))]), [ln * .3, ln * .5, ln * .2], mix(c['ventre'], '#6a4a34', .65)) for i, x in enumerate(np.linspace(-.12, .16, 9))]
    escamas_em(B, cv([(-.30, -.005), (-.20, .058), (-.02, .117), (.14, .123), (.20, .085), (.05, .012), (-.16, .012)], 8), (-.3, -.02, .24, .14), .034, c['d2'], ln * .45, 1, .75)
    H = B.em(.195, .072, 1, hz)
    H.forma(cv([(-.12, -.10), (-.115, .045), (-.02, .122), (.085, .098), (.135, .030), (.115, -.020), (.02, -.10)], 9), c['coroa'], z + .008, .014, .05, linha=l); escamas_em(H, cv([(-.11, .02), (-.02, .115), (.08, .092), (.10, .06), (-.02, .05)], 7), (-.12, .0, .12, .13), .026, c['d2'], ln * .4, 1, .75)
    G = cv([(.118, .012), (.05, .004), (-.03, -.030), (-.078, -.085), (-.070, -.168), (.02, -.162), (.085, -.092), (.120, -.022)], 9); H.forma(G, c['gola'], z + .013, .009, .03, linha=(ln * .8, TINTA)); escamas_em(H, G, (-.09, -.18, .13, .02), .024, c['g2'], ln * .55, 1, .75)
    P = ab([(.112, .024), (.26, .034), (.42, .020)], 12); H.forma(mo.fita(P, [.036, .024, .017, .007]), '#2a1f1c', z + .012, .005, .01, linha=(ln * .5, TINTA)); H.linha(P[2:-3] + [0, .003], [.004, .003], '#a08a70')
    H.forma(bola(.050, .050, .029, n=22), CREME, z + .016, .003, .01, linha=(ln * .6, TINTA)); H.mancha(bola(.055, .050, .020, n=18), '#1a1210'); H.mancha(bola(.062, .058, .006, n=10), CREME); H.linha(ab([(.010, .058), (-.030, .050), (-.058, .030)]), [.003, .012, .003], CREME)
    asa_fina(B.em(.060, .095, 1, w1), c, ln, z + .018)


# ------------------------------ flowers seen near ------------------------------
def coroa_(L, r0, r1, n, larg, cor, z, ln, giro=0., bico=.0, risco=None, cor2=None):
    """A ring of petals about the origin, every other one over its neighbours."""
    for i in list(range(0, n, 2)) + list(range(1, n, 2)):
        a = 2 * pi * i / n + giro; f = cv(mo.poe([(r0, 0), (r0 + (r1 - r0) * .35, larg * .42), (r0 + (r1 - r0) * .74, larg * .50), (r1 * (.97 - .10 * (bico == 0)), larg * .16), (r1 * (1 + bico), 0), (r1 * (.97 - .10 * (bico == 0)), -larg * .16), (r0 + (r1 - r0) * .74, -larg * .50), (r0 + (r1 - r0) * .35, -larg * .42)], 0, 0, a), 5)
        L.forma(f, cor, z + .0022 * (i % 2), .006, larg * .5, linha=(ln, TINTA)); risco and L.linha(mo.poe([(r0 + (r1 - r0) * .12, 0), (r0 + (r1 - r0) * .80, 0)], 0, 0, a), [larg * .05, larg * .16, larg * .03], risco)
        if cor2: L.linha(mo.poe([(r0 + (r1 - r0) * .55, 0), (r1 * .92, 0)], 0, 0, a), [larg * .05, larg * .30, larg * .08], cor2)


def dalia(L, c=VERM2, c2=VERM, c3=OCRE2, ln=.05): coroa_(L, .30, 1., 14, .42, c, .004, ln, 0, .02, c2); coroa_(L, .20, .74, 11, .36, mix(c, CREME, .22), .010, ln * .9, .2, .02, c2); coroa_(L, .10, .48, 8, .30, mix(c, CREME, .45), .016, ln * .8, .1, .02, c2); L.forma(bola(0, 0, .19, n=26), c3, .024, .012, .1, linha=(ln * .8, TINTA)); [L.mancha(bola(cos(a) * .10, sin(a) * .10, .024, n=8), c2) for a in np.arange(7) * 2 * pi / 7]
def girassol(L, ln=.05):
    coroa_(L, .42, 1.02, 18, .30, AMAR, .004, ln, 0, .10, LARANJA); coroa_(L, .40, .86, 18, .26, OCRE, .009, ln * .9, pi / 18, .08, None); L.forma(bola(0, 0, .46, n=40), '#7a4526', .016, .014, .16, linha=(ln, TINTA))
    for i in range(46): r = .40 * ((i + .5) / 46) ** .5; a = i * 2.39996; L.forma(bola(cos(a) * r, sin(a) * r, .030, n=8), (OCRE2, OCRE, '#4a2a1a')[i % 3 if i > 14 else 2], .026, .005, .02, linha=(ln * .35, TINTA))
def estrela(L, ln=.05):
    """The flower of many threads: ten petals, the ring of filaments banded in two colours, the raised heart."""
    coroa_(L, .16, 1., 10, .44, '#e8d2dc', .004, ln, 0, .03, LILAS2); L.forma(bola(0, 0, .60, n=44), CAL, .010, .003, .06)
    for i in range(44): a = 2 * pi * i / 44; [L.linha([(cos(a) * r0, sin(a) * r0), (cos(a + .05 * (i % 2)) * r1, sin(a + .05 * (i % 2)) * r1)], .034, c, .5) for r0, r1, c in ((.24, .42, ROXO), (.42, .54, CREME), (.54, .66 + .05 * (i % 2), LILAS))]
    L.forma(bola(0, 0, .25, n=28), '#b8cf7a', .018, .010, .08, linha=(ln * .8, TINTA)); [L.forma(cv(mo.poe([(.05, -.035), (.22, -.05), (.34, -.075), (.36, .0), (.34, .075), (.22, .05), (.05, .035)], 0, 0, a), 4), AMAR, .024, .006, .03, linha=(ln * .7, TINTA)) for a in np.arange(5) * 2 * pi / 5 + .3]; L.forma(bola(0, 0, .085, n=16), VERM2, .032, .008, .05, linha=(ln * .7, TINTA))
def coracao(L, ln=.05):
    """The heart-flower, half open, from the side: thick cream petals turned at the lip, rose within."""
    l = (ln, TINTA)
    for s in (-1, 1): L.forma(cv([(s * .04, .02), (s * .56, .10), (s * .98, .44), (s * 1.02, .80), (s * .74, .74), (s * .44, .60), (s * .16, .40)], 8), CREME, .004, .012, .2, linha=l); L.linha(ab([(s * .20, .20), (s * .60, .36), (s * .88, .66)]), [.02, .07, .02], '#d9a98c')
    L.forma(cv([(0, .05), (.42, .30), (.50, .82), (.22, 1.14), (0, 1.0), (-.22, 1.14), (-.50, .82), (-.42, .30)], 9), ROSA, .008, .006, .1, linha=l); [L.forma(mo.fita(ab([(x * .4, .40), (x, .74), (x * 1.15, .98)]), [.06, .05, .035]), AMAR, .012, .004, .02, linha=(ln * .6, TINTA)) for x in (-.24, .24, -.08, .08)]
    for s in (-1, 1): L.forma(cv([(s * -.10, .0), (s * .30, .14), (s * .56, .50), (s * .46, .92), (s * .24, .78), (s * .02, .46)], 9), CREME, .016, .014, .2, linha=l); L.linha(ab([(s * .08, .16), (s * .32, .42), (s * .40, .74)]), [.02, .07, .02], '#d9a98c')
    L.forma(cv([(-.30, .16), (-.12, .02), (0, -.14), (.12, .02), (.30, .16), (0, .22)], 6), PLUMA2, .022, .010, .08, linha=l)
def ninfa(L, c=LILAS2, c2=LILAS, ln=.045):
    """A water lily from the side: pointed petals, row before row."""
    l = (ln, TINTA)
    for fila, (n, K, W, cc, ab_) in enumerate(((9, 1.0, .26, c2, 1.42), (8, .84, .26, c, 1.22), (5, .66, .28, mix(c, CREME, .45), .80))):
        q = np.linspace(-ab_, ab_, n)
        for i in sorted(range(n), key=lambda i: -abs(q[i])): a = pi / 2 + q[i]; k = K * (1 - .16 * abs(q[i]) / 1.4); f = cv(mo.poe([(0, -W * .22), (k * .45, -W * .5), (k * .8, -W * .28), (k, 0), (k * .8, W * .28), (k * .45, W * .5), (0, W * .22)], 0, .02, a), 5); L.forma(f, cc, .004 + .004 * fila + .0004 * (n - abs(i - n // 2)), .006, .08, linha=l); L.linha(mo.poe([(k * .2, 0), (k * .8, 0)], 0, .02, a), [.012, .035, .008], mix(cc, ROXO, .35))
    [L.forma(bola(x, .26 + .05 * (i % 2), .045, n=10), AMAR, .022, .006, .03, linha=(ln * .6, TINTA)) for i, x in enumerate((-.16, -.08, 0, .08, .16))]; L.forma(cv([(-.46, .10), (-.24, .20), (0, .12), (.24, .20), (.46, .10), (.22, -.08), (-.22, -.08)], 6), PLUMA2, .024, .010, .06, linha=l)
def fada(L, ln=.05, c=VERM2):
    """The powder-puff: a fan of red threads, each with its grain of gold, out of a green cup."""
    for r, n, cc in ((1.02, 25, VERM), (.86, 21, c), (.66, 17, '#e88a5a')):
        for i in range(n): a = pi / 2 + (i / (n - 1) - .5) * 2.9; p = (cos(a) * r, sin(a) * r + .06); L.linha(ab([(cos(a) * .10, .08), (cos(a) * r * .6, sin(a) * r * .55 + .06), p]), [.030, .040, .024], TINTA, .5); L.linha(ab([(cos(a) * .10, .08), (cos(a) * r * .6, sin(a) * r * .55 + .06), p]), [.016, .024, .012], cc); L.forma(bola(*p, .036, n=9), AMAR, .014, .006, .03, linha=(ln * .45, TINTA))
    L.forma(cv([(-.26, .24), (-.12, .16), (0, .22), (.12, .16), (.26, .24), (.16, .0), (0, -.14), (-.16, .0)], 6), PLUMA2, .022, .012, .08, linha=(ln, TINTA))


# ------------------------------ the frieze ------------------------------
CL, CH = 3.6, .62
def colibris(P=None):
    """A vine that runs the whole wall and in every bend rolls itself about a flower; at each flower a hummingbird, no two of a feather nor of a gesture; between them
    the butterflies. 3.6 × 0.62 m, closed on itself, on the white lime. Bird and flower change places from bend to bend, so the frieze runs neither way and reads as well on either wall."""
    T = Tela(CL, CH, 2048, 512, CAL, 2, True, False, 71); T.pena = .26; ln = .0042; n = int(round(CL / .9)); u = CL / n; Y0 = .310; A = .150
    x = vai(-CL, 2 * CL, 3000); eixo = lambda x: Y0 + A * np.sin(pi * x / u); tr, tr2 = '#4f7a3c', '#7fa85a'
    # in each bend, turned one way and then the other: the scroll that leaves the stem, narrowing as it rolls up, its leaves great and small, a bud on a tendril of its own; the flower at its heart and the bird at the flower
    fl = (lambda L: dalia(L, VERM2, VERM, OCRE2, .040), lambda L: coracao(L.em(0, -.50, 1.08), .042), girassol, lambda L: ninfa(L.em(0, -.38, 1.22)), estrela, lambda L: fada(L.em(0, -.40, 1.16)))
    jeito = ((.62, .55, -.30, 0.), (.34, .72, -.20, .5), (.85, .85, .10, -.4), (.52, .62, -.05, .25), (.10, .10, -.60, .6), (.74, .70, -.10, -.3)); cen = []
    for i in range(n):
        s = 1 if i % 2 == 0 else -1; v = i % 2 == 1; M = T.em((i + .5) * u, Y0, 1, 0, v); cy = -.040 * s; r = .150; g = np.random.default_rng(70 + i)
        p0 = np.array([-u * .47, s * A * cos(.47 * pi)]); cx = -.158; E = np.array([[cx + cos(-pi * .98 * s + s * 2 * pi * 1.12 * tt) * r * (1 - .40 * tt ** 1.3), cy + sin(-pi * .98 * s + s * 2 * pi * 1.12 * tt) * r * (1 - .40 * tt ** 1.3)] for tt in vai(0, 1, 90)])
        Q = np.vstack([mo.bez(p0, p0 + [.03, -s * .10], E[0] + [0, s * .07], E[0], 20)[:-1], E]); d = np.gradient(Q, axis=0); m = len(Q); an = lambda j: atan2(d[j][1], d[j][0])
        # (the tendril with its bud, into the empty side of the bend)
        j = int(.34 * m); a0 = an(j) - s * .9; q1 = Q[j]; B = ab([q1, q1 + np.array([cos(a0), sin(a0)]) * .060, q1 + np.array([.150, -s * .056]), q1 + np.array([.225, -s * .026])], 12); M.linha(B, [.012, .009, .006], TINTA); M.linha(B, [.007, .005, .003], tr2)
        G = M.em(*B[-1], .040, -pi / 2 + s * .55); G.z0 = .012; G.forma(cv([(-.5, .0), (-.62, .8), (-.30, 1.5), (0, 1.75), (.30, 1.5), (.62, .8), (.5, .0)], 7), (VERM2, ROSA, AMAR, LILAS2, LILAS2, VERM2)[i], .008, .2, .4, linha=(ln / .040, TINTA)); G.forma(cv([(-.6, .1), (-.55, .9), (-.2, .5), (0, 1.0), (.2, .5), (.55, .9), (.6, .1), (0, -.3)], 5), PLUMA2, .012, .1, .2, linha=(ln / .040, TINTA)); [folha(M, B[k], atan2(*(B[k + 1] - B[k])[::-1]) + e * 1.1, .052, .024, (PLUMA2, VERDE2)[e > 0], .010, -e * .5, ln * .75, None) for k, e in ((14, 1), (20, -1))]
        for k, (tt, sg, c_) in enumerate(((.10, -1, .074), (.21, 1, .088), (.30, -1, .060), (.44, -1, .092), (.52, -1, .066), (.62, -1, .090), (.71, -1, .070), (.80, -1, .058))): j = int(tt * m); folha(M, Q[j], an(j) + sg * s * g.uniform(.75, 1.15), c_ * g.uniform(.92, 1.1), .036 * c_ / .08, (PLUMA2, PLUMA, VERDE2, '#5aa06a')[(k + i) % 4], .008 + .0004 * k, -sg * s * .5, ln * .75, OCRE2 if k % 3 == 0 else None)
        M.forma(mo.fita(Q, [.020, .016, .012, .008, .004]), tr, .012, .006, .010, linha=(ln, TINTA)); M.linha(Q[3:-10], [.004, .005, .001], tr2); cen.append((M, cx, cy))
    # the stem, its knots, its leaves two by two
    S = np.stack([x, eixo(x)], 1); f = mo.fita(S, .024); T.forma(f, tr, .016, .009, .014, linha=(ln, TINTA)); T.linha(S + [0, .004], .0055, tr2)
    for i in range(n):
        X = (i + .5) * u; s = 1 if i % 2 == 0 else -1; [folha(T, (X + q, eixo(X + q)), pi / 2 * s + g_, k_, .030, c, .020, g_ * .5, ln * .75, None) for q, g_, c, k_ in ((-.05, .95, PLUMA2, .064), (.05, -.95, PLUMA, .064), (0, 0, VERDE2, .058), (-.17, 1.25, VERDE2, .070), (.17, -1.25, PLUMA2, .070))]
        T.forma(bola(X, eixo(X), .020, n=16), OCRE, .026, .006, .012, linha=(ln * .8, TINTA)); X = i * u; T.forma(mo.fita([(X - .016, eixo(X - .016)), (X + .016, eixo(X + .016))], .034, (0, 0)), VERM, .024, .005, .008, linha=(ln * .8, TINTA))
    for i, (M, cx, cy) in enumerate(cen): G = M.em(cx, cy, .130, (.0, -.10, .1, .0, .2, -.06)[i]); G.z0 = .024; fl[i](G)
    for i, (M, cx, cy) in enumerate(cen): g, w1, w2, cd = jeito[i]; k = .365; B = M.em(cx + .300, cy + (.034, -.012, .036, .006, .012, .000)[i], k, 0, True); B.z0 = .030; beija(B, BEIJA[i], g, w1, w2, ln / k, None, cd)
    # the butterflies, small, in what is left
    for x_, y_, k, g, c in ((.03, .125, .150, .5, (OCRE, VERM, TURQ)), (.84, .500, .145, -.45, (TURQ2, AZUL, VERM2)), (1.80, .112, .150, .3, (CREME, VERM2, OCRE)), (2.62, .500, .150, -.3, (VERM2, OCRE, AZUL2))): G = T.em(x_, y_, k, g); G.z0 = .010; borboleta(G, *c, .032)
    for y0, y1, c in ((-.01, .020, VERM), (.029, .036, '#2f8f8c'), (.600, .63, VERM), (.584, .591, '#2f8f8c')): R(T, y0, y1, c, .006, .003, .008)
    F = T.folha(vario=.12, mao=.0005, corte=.0009); F.z *= .55; tempo(F, .16, .012, .06, '#d6c08e', .40, .15); a = F.assa(raios=(.002, .006)); a[2][..., 0] = 1 - (1 - a[2][..., 0]) * .55   # (paint on a wall throws no shadow to speak of: a dark breath round each bird was a halo)
    if P: P.trim('colibris', 'colibris', (0, 1), CH, CL)
    return a


# ------------------------------ the lake ------------------------------
LW, LH = 5.6, 2.6
HZ = 1.50                                                              # (where the water ends)
FUGA = np.array([2.86, 1.86])                                          # (where the rows of the gardens run to)
NEVE, SERRA, SERRA2, SERRA3 = '#f2ecdc', '#7f9fae', '#5f8496', '#a9bdb8'


def serra(T, x, y, k, pts, neve, ln=.011, gomos=(), cor=SERRA, cor2=SERRA2, luz=1):
    """A mountain of the snows: its outline, the shade down one side of every rib, the snow that ends in tongues."""
    L = T.em(x, y, k); f = cv(pts, 9); L.forma(f, cor, .004, .012, .10, linha=(ln, TINTA))
    with L.dentro(f):
        for (ax, ay), (bx, by), w in gomos:
            m = ((ax + bx) / 2 + (bx - ax) * .06 + .02, (ay + by) / 2); P = ab([(ax, ay), m, (bx, by)], 12); L.mancha(np.vstack([P, (P + np.stack([w * np.sin(pi * vai(.02, .98, len(P)) ** .8), 0 * P[:, 0]], 1))[::-1]]), cor2, .55); L.linha(P, [ln * .3, ln * .8, ln * .2], '#2c4250', .4)
        g = cv(neve, 7); L.forma(g, NEVE, .010, .008, .05, linha=(ln * .8, TINTA))
        with L.dentro(g):
            for (ax, ay), (bx, by), w in gomos: L.linha(ab([(ax, ay), ((ax + bx) / 2 + .02, (ay + by) / 2), (bx, by)]), [ln * .2, w * .30, w * .10], '#b9cad0', alfa=.9)


def ahuejote(L, seed=1, ln=.020, c=(PLUMA, PLUMA2, '#2c7d56')):
    """The willow that holds the bank of a garden: a unit high, narrow as a flame, all its boughs going up."""
    g = np.random.default_rng(seed); L.forma(mo.fita(ab([(0, 0), (.012, .2), (0, .55)]), [.050, .036, .016]), '#7a5233', .006, .008, .02, linha=(ln, TINTA)); n = 40
    for i in range(n - 1, -1, -1): t = i / n; h = .16 + t * .66; s = -1 if i % 2 else 1; folha(L, (s * .010, h), pi / 2 - s * (.62 - .50 * t) + g.normal(0, .05), .26 - .06 * t, .060, c[int(g.integers(3))], .010 + .0003 * (n - i), s * .30, ln * .65, None)


def canteiro(T, P, borda, planta, ln=.008, filas=6, terra_='#8a5a34', verde='#6d8a45'):
    """A garden made in the water: P its four corners (near left, near right, far right, far left), its edge of stakes and wattle toward us, its rows running to where all lines meet; planta(x, y, k, i): what grows."""
    P = np.asarray(P, float); T.forma(P, terra_, .006, .006, .02, linha=(ln, TINTA)); a, b, c, d = P
    with T.dentro(P):
        for i in range(filas): t0, t1 = i / filas, (i + .56) / filas; T.mancha([a + (b - a) * t0, a + (b - a) * t1, d + (c - d) * t1, d + (c - d) * t0], verde); T.linha([a + (b - a) * t1, d + (c - d) * t1], [ln * .7, ln * .3], '#4a2f1c', .4)
    e = np.array([0, -borda]); T.forma([a, b, b + e, a + e], '#a9763f', .012, .006, .012, linha=(ln, TINTA)); n = max(3, int((b[0] - a[0]) / (borda * .95)))
    with T.dentro([a, b, b + e, a + e]):
        for j in range(3): X = vai(a[0], b[0], n * 8); T.linha(np.stack([X, a[1] - borda * (.22 + .29 * j) + borda * .07 * np.sin((X - a[0]) / (b[0] - a[0]) * pi * n + j * pi)], 1), borda * .20, ('#c79a5a', '#8a5a30', '#b98a4c')[j], .4)
    for i in range(n + 1): q = a + (b - a) * i / n; T.forma(caixa(q[0] - borda * .11, q[1] - borda * 1.12, q[0] + borda * .11, q[1] + borda * .30), '#7a4a2a', .018, .005, .008, linha=(ln * .8, TINTA))


def garca_voa(L, ln=.016, asas=(.0, .0)):
    """A white heron on the wing, 1.2 from the bill to the feet: the neck folded, the legs trailing, the wide slow wings."""
    l = (ln, TINTA); BR, SO = '#f0e8d6', '#c9c4b4'; W = dict(rem=[BR, '#e2dac6'], ponta=SO, cob=[BR], cob2=['#e6dec8'], braco=BR, fio=SO, raque=SO)
    [L.linha(ab([(-.20, -.01 + d), (-.46, -.03 + d), (-.72, .0 + d * 2)]), [.022, .016, .012], '#a8791f', .4) for d in (.0, .02)]; [pena(L, (-.16, d), pi + d * 4, .20, .07, BR, .006, 0, l) for d in (-.04, .04, 0)]
    asa(L.em(.06, .05, 1, asas[1]), (0, 0), (.14, .26), (.02, .66), (pi + .2, pi / 2 + .20), (.30, .40, .36), (5, 6), W, .006, 1.15, l, False)
    N = ab([(.12, .02), (.26, -.06), (.30, .04), (.24, .12), (.32, .18)], 10); L.forma(une(cv([(-.22, .0), (-.06, .09), (.12, .10), (.24, .02), (.16, -.09), (-.06, -.08)], 8), mo.fita(N, [.13, .10, .075, .07, .075])), BR, .012, .014, .05, linha=l); L.forma(cv([(.27, .20), (.34, .235), (.42, .21), (.68, .165), (.42, .160), (.33, .14)], 6), OCRE, .016, .006, .02, linha=l); L.forma(cv([(.24, .16), (.28, .235), (.36, .235), (.40, .19), (.34, .14)], 6), BR, .018, .008, .02, linha=l); L.mancha(bola(.345, .195, .013, n=10), TINTA); [L.linha(ab([(.29, .23), (.18, .25 - d), (.08, .22 - d * 2)]), [.012, .008, .002], TINTA) for d in (0, .03)]
    asa(L.em(.04, .06, 1, asas[0]), (0, 0), (.04, .28), (-.20, .62), (pi + .1, pi / 2 + .42), (.30, .42, .40), (6, 7), W, .022, 1.15, l, False)


def pato(L, ln=.030, c='#8a5a3a', cab=PLUMA):
    """A duck on the water, a unit long."""
    l = (ln, TINTA); L.forma(cv([(-.46, .16), (-.60, .30), (-.36, .24), (-.08, .30), (.14, .24), (.24, .08), (.10, -.04), (-.28, -.04)], 7), c, .008, .016, .08, linha=l); L.forma(cv([(-.36, .20), (-.10, .27), (.08, .16), (-.08, .06), (-.30, .08)], 7), CREME, .014, .010, .05, linha=(ln * .8, TINTA)); [L.linha(ab([(-.30 + i * .10, .19), (-.24 + i * .10, .14), (-.26 + i * .10, .09)]), ln * .6, c) for i in range(3)]
    L.forma(mo.fita(ab([(.10, .12), (.20, .26), (.18, .40)]), [.17, .11, .11]), CREME, .012, .008, .04, linha=l); L.forma(bola(.21, .42, .115, .10), cab, .016, .012, .06, linha=l); L.forma(cv([(.30, .46), (.40, .42), (.50, .38), (.40, .35), (.30, .38)], 5), OCRE, .014, .006, .03, linha=l); _olhinho_(L, .235, .445, .026, ln * .7)
def _olhinho_(L, x, y, r, ln): L.forma(bola(x, y, r, n=14), OCRE2, .034, .002, .01, linha=(ln, TINTA)); L.mancha(bola(x + r * .1, y, r * .55, n=10), TINTA)


def folhas_dagua(T, x, y, k, seed=1, flores=(), ln=.007):
    """Lily pads lying on the water, their notch, their veins; the flowers over them."""
    g = np.random.default_rng(seed)
    for i in range(7):
        X, Y, r = x + g.uniform(-1, 1) * k, y + (g.uniform(-.34, .34) - .0) * k, k * g.uniform(.22, .34); a = g.uniform(-2.2, -.9); t = np.linspace(a + .22, a + 2 * pi - .22, 30); f = np.vstack([[(X, Y)], np.stack([X + np.cos(t) * r, Y + np.sin(t) * r * .40], 1)]); T.mancha(f + [0, -.012], '#2b6f74', .8); T.forma(f, (PLUMA2, VERDE2, PLUMA)[i % 3], .012 + .0008 * i, .003, .02, linha=(ln, TINTA)); [T.linha([(X, Y), (X + cos(b) * r * .82, Y + sin(b) * r * .33)], ln * .6, PLUMA3, .4) for b in np.linspace(a + .6, a + 2 * pi - .6, 7)]
    for dx, dy, kk, c in flores: G = T.em(x + dx * k, y + dy * k, kk); G.z0 = .02; (ninfa(G, LILAS2, LILAS, ln / kk) if c else ninfa(G, CREME, '#e8a8a0', ln / kk))


def canoa(T, x, y, comp, h, cor='#9a5f34', ln=.010, vira=False, faixa=VERM):
    """The dugout: a long log hollowed, square at the ends and a little raised, a painted line under its lip; what it lays on the water."""
    L = T.em(x, y, 1, 0, vira); c = comp / 2
    T.mancha(cv([(x - c * 1.04, y - .010), (x - c * .5, y - .055), (x + c * .5, y - .055), (x + c * 1.04, y - .010), (x + c * .5, y + .02), (x - c * .5, y + .02)], 8), '#236b72', .75)
    f = cv([(-c, h * 1.10), (-c * .985, h * .62), (-c * .86, h * .10), (-c * .60, -h * .06), (c * .60, -h * .06), (c * .88, h * .16), (c * .995, h * .78), (c * 1.02, h * 1.26), (c * .90, h * 1.12), (c * .60, h * .98), (0, h * .94), (-c * .6, h * .96), (-c * .9, h * 1.04)], 9); L.forma(f, cor, .034, .026, h * .55, linha=(ln, TINTA))
    with L.dentro(f):
        g = lambda d: ab([(-c * 1.02, h * (1.06 - d)), (-c * .6, h * (.93 - d)), (0, h * (.91 - d)), (c * .6, h * (.95 - d)), (c * 1.02, h * (1.22 - d))], 12); L.linha(g(.17), h * .15, faixa); L.linha(g(.275), h * .035, OCRE2); [L.linha(ab([(q - .10, h * v), (q, h * (v + .03)), (q + .16, h * (v - .02))]), [ln * .3, ln * .7, ln * .2], mix(cor, TINTA, .5), .5) for q, v in ((-c * .7, .42), (-c * .35, .22), (-c * .02, .40), (c * .30, .20), (c * .62, .44))]
        for i in range(int(comp / (h * 1.5))): q = -c * .9 + i * h * 1.5; Y = np.interp(q, *g(.17).T); L.mancha(bola(q, Y, h * .045, n=10), CREME)
    for i, (d, w) in enumerate(((1.10, .7), (1.22, .45))): [T.linha(ab([(x + s * c * (d - .16), y - .012 - i * .02), (x + s * c * d, y - .002 - i * .02), (x + s * c * (d + .14), y - .014 - i * .02)]), [.004, .010, .003], AGUA3) for s in (-1, 1)]


def sentada(L, cor=CREME, cor2=TURQ, mulher=True, pele=PELE, cocar='flores', maos=((.24, .42), (.20, .36)), dobra=(-1, -1), meio=None, frente=None, pint=None):
    """Who sits on the heels, looking to the right, .64 to the crown (in the measure of `anda`): the skirt or the mantle over the knees, the long blouse, the collar, the face."""
    l = (LN, TINTA); L.forma(cv([(-.215, .0), (-.225, .10), (-.150, .215), (.02, .235), (.170, .200), (.262, .110), (.268, .0)], 8), cor2, .012, .020, .07, linha=l)
    with L.dentro(cv([(-.215, .0), (-.225, .10), (-.150, .215), (.02, .235), (.170, .200), (.262, .110), (.268, .0)], 8)): [L.linha(ab([(-.12 + d, .20), (.03 + d * 1.2, .13), (.24 + d * .3, .075 - d * .3)]), [.004, .009, .003], mix(cor2, TINTA, .45), .6) for d in (-.02, .05)]; L.linha(ab([(-.24, .035), (.0, .045), (.28, .030)]), .030, VERM); [L.mancha(bola(q, .040, .008, n=8), OCRE2) for q in np.linspace(-.20, .25, 13)]
    U = L.em(0, -.36); M1, a1 = braco(U, (.070, .755), (maos[0][0], maos[0][1] + .36), dobra[0], pele, True); meio and meio(U.em(M1[0], M1[1]), a1)
    f = cv([(-.105, .800), (.0, .815), (.080, .795), (.125, .70), (.112, .60), (.135, .52), (-.165, .50), (-.130, .60), (-.140, .70)], 7); U.forma(f, cor, .018, .020, .06, linha=l)
    with U.dentro(f): U.forma(caixa(-.05, .665, .05, .735), VERM, .026, .005, .01, linha=(LN * .7, TINTA)); [U.linha(ab([(-.22, y), (0, y + .012), (.2, y + .018)]), w, c) for y, w, c in ((.525, .030, VERM), (.556, .010, TURQ))]; [U.mancha(bola(q, .532 + (q + .15) * .03, .008, n=8), OCRE2) for q in np.arange(-.14, .14, .032)]; [U.linha(ab([(q, .55), (q * .8, .66), (q * .9, .76)]), LN * .5, mix(cor, TINTA, .35), .6) for q in (-.085, .080)]
    for i in range(11): a = -pi / 2 + (i - 5) * .24; pena(U, (-.012 + cos(a) * .055, .800 + sin(a) * .020), a, .064, .028, (PLUMA2, OCRE, VERM2)[i % 3], .046, 0, (LN * .65, TINTA), CREME)
    U.forma(mo.fita(ab([(-.085, .808), (-.012, .768), (.066, .800)]), .036), TURQ, .052, .010, .014, linha=(LN * .85, TINTA)); U.forma(cv([(-.055, .80), (-.05, .87), (.04, .87), (.045, .795)], 4), pele, .040, .012, .03, linha=l); H = U.em(-.018, .838, .172); H.z0 = .022; rosto(H, pele, pint, LN / .172, True, TURQ, mulher=mulher); grinalda(H, LN / .172) if cocar == 'flores' else penacho_(H, cocar, LN / .172)
    if frente and getattr(frente, 'antes', False): frente(U.em(maos[1][0], maos[1][1] + .36), 0)
    M2, a2 = braco(U, (-.085, .750), (maos[1][0], maos[1][1] + .36), dobra[1], pele, False, pulso=OCRE)
    if frente and not getattr(frente, 'antes', False): G = U.em(*M2); G.z0 = .02; frente(G, a2)


def cravos(L, cor=LARANJA, ln=.015):
    """A tuft of marigolds, .7 high: feathered leaves, round heads of many petals."""
    [folha(L, (0, .04), pi / 2 + a, .42 - .10 * abs(a), .10, (PLUMA2, PLUMA, VERDE2)[i % 3], .006 + .001 * i, -a * .5, ln * .8) for i, a in enumerate((-1.15, 1.15, -.7, .7, -.25, .3))]
    for i, (x, y, r) in enumerate(((-.20, .36, .105), (.21, .40, .110), (.02, .30, .105), (-.06, .58, .115), (.13, .60, .095))):
        L.linha([(x * .3, .05), (x, y)], .020, PLUMA3); G = L.em(x, y, r); G.z0 = .012 + .002 * i; c = cor if i % 3 else mix(cor, AMAR, .4); G.forma(np.stack([np.cos(t_ := np.arange(60) * 2 * pi / 60) * (1 + .09 * np.cos(t_ * 11)), np.sin(t_) * .9 * (1 + .09 * np.cos(t_ * 11))], 1), c, .004, .06, .5, linha=(ln / r, TINTA)); G.mancha(np.stack([np.cos(t_) * .58 * (1 + .12 * np.cos(t_ * 9)), np.sin(t_) * .50 * (1 + .12 * np.cos(t_ * 9)) + .06], 1), mix(c, CREME, .35)); G.mancha(bola(0, .10, .22), mix(c, VERM, .5))


def grinalda(H, ln):
    """The wreath of who works among flowers, in the face's measures: each flower of five round petals, so that it is still a flower at two steps."""
    H.linha(ab([(-.52, .60), (-.24, .84), (.10, .92), (.40, .80)]), [.06, .12, .06], PLUMA)
    for x, y, r, c in ((-.44, .70, .15, AMAR), (.36, .86, .14, CREME), (-.20, .88, .17, CREME), (.10, .96, .19, VERM2)):
        for i in range(5): a = i * 2 * pi / 5 + pi / 2; H.forma(bola(x + cos(a) * r * .62, y + sin(a) * r * .62, r * .48, n=16), c, .030, .014, .05, linha=(ln * .42, TINTA))
        H.forma(bola(x, y, r * .38, n=14), OCRE if c != AMAR else VERM, .046, .010, .03, linha=(ln * .35, TINTA))


def balaio(L, w=.20, h=.11, cor=JUNCO, carga='flores', ln=.010, seed=1):
    """A basket of woven reed, w across its lip, with what it brings."""
    g = np.random.default_rng(seed)
    if carga == 'flores':
        for i, (q, y, r) in enumerate(((-.40, .10, .20), (.40, .10, .20), (-.20, .32, .21), (.20, .30, .21), (0, .10, .22), (-.02, .52, .20))): G = L.em(q * w, h + y * w, r * w, g.uniform(-.5, .5)); G.z0 = .010 + .004 * (i % 3); (lambda G, i=i: (dalia(G, (VERM2, VERM2, AMAR)[i % 3], VERM, OCRE2, .040) if i % 2 == 0 else roseta(G, 0, 0, 1, 8, CREME, VERM2, .004, .045)))(G)
        [folha(L, (q * w, h * .95), pi / 2 - q * 2.2, w * .45, w * .13, PLUMA2, .006, -q, ln * .7) for q in (-.56, .56, -.3, .3)]
    elif carga == 'milho':
        for i, q in enumerate((-.34, .34, -.12, .12)): G = L.em(q * w, h * .75, w * .62, -q * 1.1); G.z0 = .008; G.forma(cv([(-.14, 0), (-.18, .4), (-.10, .8), (0, .92), (.10, .8), (.18, .4), (.14, 0)], 7), (AMAR, OCRE)[i % 2], .01, .03, .12, linha=(ln / w / .62, TINTA)); [G.linha([(p, .1), (p * .7, .82)], .02, COURO2, .4) for p in (-.08, 0, .08)]; [folha(G, (s * .06, 0), pi / 2 + s * .7, .55, .17, PLUMA2, .03, -s * .9, ln / w / .62 * .8) for s in (-1, 1)]
    f = cv([(-w * .52, h), (w * .52, h), (w * .46, h * .3), (w * .34, 0), (-w * .34, 0), (-w * .46, h * .3)], 5); L.forma(f, cor, .026, .018, .04, linha=(ln, TINTA))
    with L.dentro(f): [L.linha([(-w, y), (w, y)], ln * .5, '#7a5a2c', .5) for y in np.linspace(h * .12, h * .88, 6)]; [L.linha([(q, y + h * .13 * (k % 2)), (q, y + h * .13 * (k % 2) + h * .09)], ln * .5, '#8a6a34', .4) for k, q in enumerate(np.arange(-w * .5, w * .5, w * .085)) for y in np.arange(0, h, h * .26)]
    L.forma(caixa(-w * .54, h * .92, w * .54, h * 1.10), VERM, .032, .006, .01, linha=(ln, TINTA))


def rocha(T, x, y, k=1., ln=.011):
    """The rock in the water where the cactus grew: knobs one over the other, banded as stone is written; the shell and the snail at its foot."""
    L = T.em(x, y, k); l = (ln, TINTA)
    for i, (px, py, a, b, c) in enumerate(((-.34, .10, .22, .14, '#8d8478'), (.36, .10, .22, .13, '#8d8478'), (.0, .30, .27, .16, '#9d9385'), (-.18, .16, .25, .17, '#aca191'), (.20, .15, .25, .17, '#a59a8a'), (.02, .07, .30, .14, '#bcb09c'))):
        f = bola(px, py, a, b, 0, 30); L.forma(f, c, .010 + .006 * i, .026, .08, linha=l)
        with L.dentro(f): [L.linha(ab([(px - a, py + b * q - .02), (px, py + b * (q + .28)), (px + a, py + b * q - .02)]), [.010, .020, .010], (VERM, OCRE)[j % 2], .4) for j, q in enumerate((-.55, .15))]; L.linha(ab([(px - a * .6, py + b * .62), (px, py + b * .80), (px + a * .5, py + b * .64)]), [.004, .014, .004], CREME)


def cacto(T, x, y, k=1., ln=.012):
    """The prickly pear upon it, 1 high and as wide: pads that stand on pads, fruit on every lip, two flowers open."""
    L = T.em(x, y, k); l = ln / k
    def pa(px, py, a, h, z, c, frutos=()):
        G = L.em(px, py, h, a); f = cv([(0, 0), (.20, .14), (.36, .46), (.33, .82), (0, 1.0), (-.33, .82), (-.36, .46), (-.20, .14)], 8); G.z0 = 0; G.forma(f, c, z, .022, .14, linha=(l / h, TINTA)); G.linha(ab([(-.23, .34), (-.24, .60), (-.16, .82)]), [.012, .05, .012], '#a9d68e')
        for j in range(5):
            for i in range(-2, 3):
                p, q = (i + .5 * (j % 2)) * .155, .20 + j * .160
                if (p / .33) ** 2 + ((q - .54) / .45) ** 2 < .86: [G.linha([(p - .028 * s, q - .022), (p + .028 * s, q + .026)], .013, CREME) for s in (-1, 1)]
        for t, tipo in frutos:
            b = pi / 2 + t; p, q = cos(b) * .34, .56 + sin(b) * .42; F = G.em(p, q, .20, t); F.z0 = z
            if tipo: flor(F.em(0, .10, 1.25), 1, AMAR, LARANJA, CREME, .010, l / h / .52)
            else: F.forma(cv([(-.24, -.06), (-.30, .42), (-.18, .72), (.18, .72), (.30, .42), (.24, -.06)], 6), VERM2, .010, .03, .1, linha=(l / h / .20, TINTA)); [F.linha([(d, .70), (d * 1.6, .94)], .07, OCRE2) for d in (-.12, 0, .12)]
        return lambda u, v: np.array([px, py]) + h * np.array([cos(a) * u - sin(a) * v, sin(a) * u + cos(a) * v])
    v1, v2, v3 = PLUMA2, '#57a56a', '#2f8a5c'
    A = pa(0, 0, .02, .40, .020, v1); q = A(-.30, .74); B = pa(q[0], q[1], .72, .31, .014, v3, ((.5, 0),)); q = A(.30, .76); C_ = pa(q[0], q[1], -.66, .32, .014, v2, ((-.55, 0),)); q = A(0, .97); D = pa(q[0], q[1], .05, .33, .016, v2)
    q = B(-.20, .84); pa(q[0], q[1], 1.10, .23, .012, v2, ((.3, 0), (-.4, 1))); q = B(.18, .92); pa(q[0], q[1], .18, .24, .010, v1, ((.35, 0), (-.35, 0))); q = C_(.20, .86); pa(q[0], q[1], -1.05, .23, .012, v1, ((-.35, 0), (.35, 0))); q = C_(-.16, .94); pa(q[0], q[1], -.16, .25, .010, v3, ((0, 1),)); q = D(-.24, .86); pa(q[0], q[1], .52, .24, .012, v1, ((.4, 0), (-.25, 0))); q = D(.24, .86); pa(q[0], q[1], -.46, .25, .012, v3, ((-.4, 0), (.2, 1)))


def casinhas(T, x, y, k, ln=.006):
    """What is far on the shore: white houses with a red line under the roof, the stairs of a house of the gods between them."""
    L = T.em(x, y, k); l = (ln / k, TINTA)
    for px, w, h, z in ((-.95, .34, .22, 0), (-.55, .30, .28, 0), (.62, .36, .26, 0), (1.02, .30, .20, 0), (-1.28, .24, .16, 0)): L.forma(caixa(px - w / 2, 0, px + w / 2, h), CREME, .003, .004, .03, linha=l); L.forma(caixa(px - w / 2 - .02, h - .07, px + w / 2 + .02, h - .02), VERM, .005, .003, .02, linha=(ln / k * .7, TINTA)); L.mancha(caixa(px - .04, 0, px + .04, h * .48), TINTA)
    for i in range(4): L.forma(caixa(-.36 + i * .07, i * .10, .36 - i * .07, (i + 1) * .10), (CREME, '#e2d2ac')[i % 2], .004 + .001 * i, .004, .03, linha=l)
    L.forma(caixa(-.09, 0, .09, .40), '#d8b98a', .009, .003, .02, linha=(ln / k * .7, TINTA)); [L.linha([(-.09, q), (.09, q)], ln / k * .5, TINTA) for q in np.arange(.05, .40, .05)]; L.forma(caixa(-.13, .40, .13, .58), CREME, .006, .004, .02, linha=l); L.forma([(-.15, .58), (.15, .58), (.11, .74), (-.11, .74)], VERM, .007, .004, .03, linha=l); L.mancha(caixa(-.045, .40, .045, .52), TINTA)


def lago(P=None):
    """The lake at the first light, 5.6 × 2.6 m, closed on itself and with its heart in the middle four metres: the two mountains of the snows, the towns on the far shore; the gardens that float,
    row behind row, their willows; the canals between; and near, as large as one who eats before it, the canoe that brings the flowers, the heron, the cactus on its rock."""
    T = Tela(LW, LH, 2048, 1024, CAL, 2, True, False, 72); T.pena = .42; ln = .0072; X = vai(-LW * 1.5, LW * 2.5, 2600)
    onda_ = lambda y, a, n, f: np.stack([X, y + a * np.sin(2 * pi * X / LW * n + f) + a * .45 * np.sin(2 * pi * X / LW * (n * 2 + 1) + f * 2.3)], 1); chao_ = lambda c, b: np.vstack([c, [(LW * 2.5, b), (-LW * 1.5, b)]])
    # the sky: the lime itself, warmed low; the light that comes up between the mountains
    T.mancha(caixa(-LW * 1.5, 1.2, LW * 2.5, LH), ('#f3dfae', '#efe7d4', (0, 1.55), (0, 2.35))); [T.mancha(bola(2.98, 1.70, r, n=80), c) for r, c in ((.80, '#f2dca6'), (.64, '#efce84'), (.47, '#e9b45c'))]; [T.linha(mo.poe(bola(0, 0, r, n=80), 2.98, 1.70), .006, '#c78a45', alfa=.8) for r in (.80, .64, .47)]
    [T.mancha(mo.poe([(.50, -.026), (.61, 0), (.50, .026)], 2.98, 1.70, a), (VERM2, OCRE)[i % 2]) for i, a in enumerate(np.linspace(.12, pi - .12, 17))]
    # the mountains: one a cone that smokes, one long and lying
    k = .92; serra(T, 1.82, 1.46, k, [(-1.10, -.05), (-.84, .13), (-.52, .40), (-.27, .68), (-.13, .86), (-.02, .845), (.12, .87), (.27, .66), (.55, .37), (.86, .13), (1.14, -.05)], [(-.30, .62), (-.22, .56), (-.19, .47), (-.13, .55), (-.075, .43), (-.01, .54), (.055, .40), (.10, .53), (.165, .45), (.20, .56), (.30, .60), (.24, .74), (.12, .90), (-.02, .86), (-.14, .89)], ln, [((-.10, .84), (-.50, .06), .10), ((-.02, .82), (-.13, .02), .12), ((.07, .84), (.26, .02), .13), ((.13, .82), (.64, .05), .12)])
    serra(T, 4.05, 1.46, k, [(-1.16, -.05), (-.92, .16), (-.70, .37), (-.58, .52), (-.45, .50), (-.33, .56), (-.13, .74), (.06, .76), (.20, .64), (.38, .60), (.56, .47), (.76, .38), (.98, .16), (1.22, -.05)], [(-.66, .43), (-.56, .40), (-.50, .33), (-.42, .42), (-.32, .38), (-.25, .47), (-.15, .43), (-.08, .52), (.0, .40), (.08, .51), (.16, .42), (.24, .49), (.36, .40), (.44, .45), (.56, .36), (.64, .44), (.44, .64), (.20, .74), (.0, .84), (-.30, .66), (-.58, .60)], ln, [((-.56, .48), (-.86, .02), .11), ((-.36, .52), (-.44, .02), .11), ((-.10, .72), (-.16, .02), .13), ((.08, .74), (.18, .02), .13), ((.36, .58), (.52, .02), .12), ((.60, .44), (.86, .02), .10)])
    for P_, w_, r, s, c in (([(1.80, 2.25), (1.74, 2.31), (1.62, 2.335)], .055, .045, -1, '#d9cfbd'), ([(1.84, 2.25), (1.86, 2.33), (1.95, 2.375)], .060, .050, 1, '#cfc4b0')): voluta(T, ab(P_), w_, c, 1.25, r, s, .010, ln * .8, '#a89a86')
    # clouds that lie across their feet, a scroll at each end
    for x, y, w, c, k_ in ((.98, 1.86, .34, CREME, .030), (3.08, 1.98, .30, CREME, .026), (4.98, 1.98, .36, CREME, .030), (.35, 2.22, .30, CREME, .028)):
        for j, (dx, dy, m, s) in enumerate(((.12, .050, .62, -1), (-.04, .004, 1., 1), (.02, -.044, .78, -1))): voluta(T, ab([(x + dx - s * w * m, y + dy - .004), (x + dx - s * w * m * .3, y + dy + .008), (x + dx + s * w * m * .5, y + dy + .003), (x + dx + s * w * m, y + dy)]), k_ * 2.2, (c, '#dfe3d2', c)[j], 1.2, k_ * 1.15, s, .010 + .003 * j, ln * .6)
    # the hills, their trees, the towns
    for y, a, n, f, c in ((1.60, .050, 3, 2.2, '#c3c59a'), (1.525, .030, 5, .4, '#a9b678')):
        q = onda_(y, a, n, f); T.forma(chao_(q, 1.3), c, .006, .004, .03, tom=0); T.linha(q, ln * .7, '#5d6a3a'); g = np.random.default_rng(int(n))
        for i in range(24): x = g.uniform(0, LW); yy = np.interp(x, *q.T); T.linha([(x, yy - .004), (x, yy + .026)], .006, '#6a4a2c'); T.forma(bola(x, yy + .042, .017, .024, n=12), '#7f9a58', .008, .003, .01, linha=(ln * .45, TINTA))
    # the water, its far edge pale; its lines draw together as they go away
    T.forma(caixa(-LW * 1.5, -.1, LW * 2.5, HZ), None, .004, .003, .01, linha=(ln * .7, TINTA), tom=0); T.mancha(caixa(-LW * 1.5, -.1, LW * 2.5, HZ), ('#3d9a9a', '#c2dfca', (0, .25), (0, 1.46)))
    casinhas(T, 3.26, HZ - .012, .30); casinhas(T, .42, HZ - .012, .24)
    for i in range(26):
        t = (i / 25) ** 1.55; y = 1.47 - t * 1.33; n = int(9 + 34 * (1 - t)); T.linha(np.stack([X, y + (.003 + .012 * t) * np.sin(2 * pi * X / LW * n + i * 1.9)], 1), .003 + .007 * t, mix(('#1f7078', '#d7ecd8')[i % 2], '#a9d4c6', .55 * (1 - t)), .3 * t, alfa=.75)
    # the gardens far off: three strips, then two
    def flores_longe(a, b, y, r, n, cs, seed):
        g = np.random.default_rng(seed); [T.forma(bola(a + (b - a) * (i + .5) / n, y + g.uniform(-.3, .3) * r, r * g.uniform(.8, 1.2), n=10), cs[int(g.integers(len(cs)))], .012, .004, .01, linha=(.0045, TINTA)) for i in range(n)]
    for x0, x1, y0, y1, e, cs in ((-.62, .62, 1.335, 1.395, .022, (VERDE2, PLUMA2)), (1.02, 2.16, 1.330, 1.390, .022, (AMAR, LARANJA)), (2.50, 3.52, 1.335, 1.395, .022, (VERDE2, PLUMA2, VERM2)), (3.86, 4.72, 1.330, 1.390, .022, (AMAR, VERM2))):
        f = lambda x, y, y0=y0: x + (FUGA[0] - x) * (y - y0) / (FUGA[1] - y0); canteiro(T, [(x0, y0), (x1, y0), (f(x1, y1), y1), (f(x0, y1), y1)], e, None, .0055, 8); [flores_longe(f(x0, y) + .02, f(x1, y) - .02, y, .013, int((x1 - x0) / .035), cs, int(y * 1000)) for y in (y1 - .012, y0 + .014)]; [ahuejote(T.em(x, y1 - .02, .25 + .04 * sin(x * 9)), int(abs(x) * 9), .024) for x in np.arange(f(x0, y1) + .05, f(x1, y1), .27)]
    canoa(T, 2.84, 1.262, .34, .034, ln=.006); [T.forma(cv([(x - .018, 1.295), (x - .016, 1.34), (x, 1.362), (x + .016, 1.34), (x + .018, 1.295)], 5), c, .02, .006, .01, linha=(.005, TINTA)) or T.forma(bola(x, 1.372, .012, n=12), PELE, .022, .004, .01, linha=(.004, TINTA)) for x, c in ((2.76, VERM2), (2.92, CREME))]; T.linha([(2.72, 1.42), (2.79, 1.23)], .006, '#5a3a24')
    # the middle distance: a garden at each hand, the maize standing in one, the marigolds in the other, two boats in the canal
    y0, y1 = 1.00, 1.14; f = lambda x, y, y0=y0: x + (FUGA[0] - x) * (y - y0) / (FUGA[1] - y0)
    canteiro(T, [(-.70, y0), (1.04, y0), (f(1.04, y1), y1), (f(-.70, y1), y1)], .050, None, .008, 9); [ahuejote(T.em(x, y1 - .015, .44 + .05 * sin(x * 7)), int(10 + x * 5), .020) for x in (-.30, .20, .60, .96)]
    canteiro(T, [(3.62, y0 - .02), (5.02, y0 - .02), (f(5.02, y1), y1), (f(3.62, y1), y1)], .050, None, .008, 7); [ahuejote(T.em(x, y1 - .015, .46 + .05 * sin(x * 5)), int(20 + x * 5), .020) for x in (3.60, 3.98, 4.86)]
    [milho(T.em(x, y, .27, 0, i % 2 == 1), .026) for i, (x, y) in enumerate([(x + d, y) for y, d in ((1.115, .05), (1.06, 0), (1.01, .06)) for x in np.arange(-.42, .30, .165)])]
    for y, r in ((1.115, .020), (1.075, .024), (1.03, .029)): flores_longe(f(.30, y), f(1.02, y), y, r, 12, (AMAR, LARANJA, AMAR, OCRE), int(y * 500)); flores_longe(f(3.66, y), f(5.0, y), y, r, 21, (VERM2, ROSA, CREME, VERM), int(y * 700))
    # the near garden, at the left hand: the lady with the basket among her flowers
    y0, y1 = .50, .74; f = lambda x, y, y0=y0: x + (FUGA[0] - x) * (y - y0) / (FUGA[1] - y0); canteiro(T, [(-1.02, y0), (1.10, y0), (f(1.10, y1), y1), (f(-1.02, y1), y1)], .085, None, .010, 8)
    ahuejote(T.em(-.36, .70, .98), 31, .014); ahuejote(T.em(.90, .71, .80), 33, .015); [milho(T.em(x, y, .56, 0, v), .017) for x, y, v in ((-.70, .70, False), (-.50, .66, True), (-.14, .71, False))]
    pes = [(x + d, y, h) for y, d, h in ((.70, .0, .30), (.63, .07, .33)) for x in np.arange(.10, 1.0, .19)]; [cravos(T.em(x, y, h * .92, 0, i % 2 == 0), (LARANJA, VERM2, AMAR)[i % 3], .015) for i, (x, y, h) in enumerate(pes)]
    def cesta(G, a): balaio(G.em(.03, -.02), .24, .10, JUNCO, 'flores', LN, 4)
    anda(T.em(.34, .575, .80), 'huipil', CREME, TURQ, '#b06c46', [(.14, .30, '#c98a5a')], None, ((.235, .60), (.215, .585)), (-1, -1), meio=cesta, mulher=True, perneira=None); H = T.em(.34, .575, .80).em(-.018, .838, .172); H.z0 = .022; grinalda(H, LN / .172)
    [cravos(T.em(x, .525, .36, 0, i % 2 == 0), (VERM2, AMAR, LARANJA)[i % 3], .013) for i, x in enumerate((-.86, -.62, -.38, -.10, .12, .62, .84, 1.02))]
    # the boat in the canal, on its way home
    meio_barco(T); 
    # the rock and the cactus, at the right hand
    rocha(T, 4.52, .26, .92, .012); cacto(T, 4.52, .60, .95, .010); 
    # the canoe of the flowers
    barco_das_flores(T)
    # what lives at the edge, before everything
    folhas_dagua(T, 1.56, .235, .30, 3, ((-.35, .10, .100, 0), (.50, -.05, .085, 1))); folhas_dagua(T, 3.62, .205, .26, 8, ((.15, .08, .090, 1),)); folhas_dagua(T, 5.28, .215, .22, 5, ((-.2, .1, .085, 0),))
    garca(T.em(4.12, .145, .52, 0, True), .013); pato(T.em(2.10, .185, .22), .034); pato(T.em(2.42, .165, .19), .038, '#9a6a44', VERM2); juncos(T.em(.10, .10, .92), 8, 4, .008); juncos(T.em(5.42, .08, .80), 7, 6, .008); juncos(T.em(1.02, .08, .52), 5, 9, .011); sapo(T.em(5.02, .30, .13, 0, True), .05)
    garca_voa(T.em(3.58, 1.93, .30, .10, True), .012, (.55, -.40)); garca_voa(T.em(3.94, 2.14, .24, .06, True), .014, (.95, -.10)); garca_voa(T.em(.92, 2.10, .22, .12), .015, (.75, -.55)); [peixe(T.em(x, y, k, g, v), c, d, .034, j) for x, y, k, g, v, c, d, j in ((2.88, .160, .17, .1, 0, OCRE, VERM, 0), (3.12, .125, .14, -.05, 0, VERM2, CREME, 1), (.62, .20, .17, .05, 1, OCRE, VERM, 0), (4.86, .150, .15, .08, 1, VERM2, OCRE2, 0))]
    beija(T.em(4.98, 1.20, .27, 0, True), BEIJA[1], .60, .5, -.3, .026); borboleta(T.em(3.62, .92, .13, .5), OCRE, VERM, TURQ, .035); borboleta(T.em(1.42, .86, .12, -.4), CREME, AZUL, VERM2, .035)
    # its frame: a line of red and one of blue, thin
    for a, b, c, z in ((-.02, .045, VERM, .030), (.045, .058, OCRE, .024), (LH - .045, LH + .02, VERM, .030), (LH - .058, LH - .045, TURQ, .024)): R(T, a, b, c, z, .004, .008, linha=(.006, TINTA))
    F = T.folha(vario=.12, mao=.0006, corte=.0010); F.z *= .50; tempo(F, .24, .016, .07, '#d3ba84', .38, .17); a = F.assa(raios=(.004, .012, .035))
    if P: P.mural('lago', 'lago', (0, 0, 1, 1), (LW, LH)); P.trim('lago', 'lago', (0, 1), LH, LW)
    return a


def meio_barco(T):
    """The smaller boat: one who paddles, the maize he takes to the market."""
    k = .40; L = T.em(1.44, 1.150, k); rem = lambda G, a: (G.linha([(.06, .30), (-.07, -.36)], .024, TINTA), G.linha([(.06, .30), (-.07, -.36)], .015, '#c99a5c'))
    sentada(L, CREME, VERM2, False, PELE, 'simples', ((.20, .50), (.13, .30)), (-1, 1), frente=antes(rem)); G = T.em(1.70, 1.175); G.z0 = .02; balaio(G, .13, .060, JUNCO, 'milho', .007, 2); G = T.em(1.83, 1.175, .9); G.z0 = .02; balaio(G, .12, .055, BARRO, 'milho', .007, 5); canoa(T, 1.55, 1.135, .84, .070, '#a86a3a', .008, faixa=TURQ)


def barco_das_flores(T):
    """The great canoe: who stands and poles it, she who sits among the flowers and holds one out, the baskets, the bow with its garland."""
    x, y = 2.76, .33; k = .86; M = T.em(x - .72, y + .070, k); M.z0 = .004
    vara = lambda G, a: [G.linha([(-.36, -.90), (.27, .80)], w, c, q) for w, c, q in ((.034, TINTA, .5), (.022, '#c99a5c', 0))]
    anda(M, 'manto', AZUL2, OCRE, PELE, None, 'cauda', ((.225, .86), (.135, .62)), (-1, 1), frente=antes(vara), perneira=(OCRE, (VERM2, CREME)), passo=.8)
    for i, (dx, w, c, s) in enumerate(((.62, .26, 'flores', 3), (.86, .20, 'milho', 2), (-.32, .24, 'flores', 7))): G = T.em(x + dx, y + .125 + .01 * i); G.z0 = .020; balaio(G, w, .13, (JUNCO, BARRO, JUNCO)[i], c, .010, s)
    def flor_(G, a): G.linha(ab([(0, -.06), (.02, .06), (.05, .13)]), .018, PLUMA3, .4); flor(G.em(.055, .13, .105, -.35), 1, VERM2, OCRE2, CREME, .02, LN * .8 / .105); folha(G, (.01, .03), 2.3, .10, .034, PLUMA2, .02, .4, LN * .7)
    D = T.em(x + .10, y + .115, .90); D.z0 = .016; sentada(D, CREME, TURQ, True, '#b06c46', 'flores', ((.27, .47), (.12, .27)), (-1, -1), meio=flor_, pint=[(.14, .30, '#c98a5a')])
    canoa(T, x, y, 2.20, .185, '#9a5f34', .011)
    for i in range(11): q = -.98 + i * .058; Y = y + .185 * (1.03 - .10 * (q + .98)) - .030 - .034 * sin(i * pi / 10 * 2) ** 2; 
    for i, q in enumerate(np.linspace(.70, 1.06, 6)): Y = y + .150 + .075 * ((q - .70) / .36) ** 2 - .035 * sin(i / 5 * pi); G = T.em(x + q, Y, .038); G.z0 = .050; (dalia(G, (VERM2, AMAR, ROSA)[i % 3], VERM, OCRE2, .11) if i % 2 == 0 else roseta(G, 0, 0, 1.05, 8, CREME, VERM2, .004, .11))


# ------------------------------ the wheel ------------------------------
def abobora(L, ln=.045):
    """A squash with its leaf and its flower."""
    l = (ln, TINTA); [L.forma(bola(x, -.12, .24, .34, 0, 26), c, z, .05, .16, linha=l) for x, c, z in ((-.30, LARANJA, .006), (.30, LARANJA, .006), (-.16, AMAR, .012), (.16, AMAR, .012), (0, LARANJA, .018))]; L.forma(mo.fita(ab([(0, .20), (.03, .34), (-.06, .46)]), [.11, .07, .06]), PLUMA2, .022, .01, .03, linha=l); folha(L, (.02, .30), .5, .56, .26, PLUMA2, .020, .5, ln * .8); flor(L.em(-.24, .34, .34, .5), 1, AMAR, LARANJA, CREME, .024, ln / .34 * .8)


def roda(P=None):
    """The wheel of the study, 1.8 m across, carved and painted: the sun, its rays and the wind between them; round it twenty small pictures, a plant and a beast in turn, of what lives in the valley; the stairs, the plumes, the
    rim of beads. It counts nothing: it is a garden bent into a ring. (What a recipe draws round takes only the disc; the corners are the wall's own lime.)"""
    w = 1.8; T = Tela(w, w, 1024, 1024, CAL, 2, False, False, 73); T.pena = .22; O = T.em(w / 2, w / 2); ln = .0055; l = (ln, TINTA); disco = lambda r, c, z, red=.004, omb=.012: O.forma(bola(0, 0, r, n=160), c, z, red, omb, linha=l, tom=0); G = lambda a, r, k=1., g=0.: O.em(-sin(a) * r, cos(a) * r, k, a + g)
    disco(.888, REB, .010, .008, .014); disco(.868, '#1f4a55', .004); n = 60; [joia(O, cos(a) * .845, sin(a) * .845, .0185, .008, ((OCRE, CREME, VERM), (TURQ2, CREME, VERM))[i % 2], w=ln * .55) for i, a in enumerate(np.arange(n) * 2 * pi / n)]; disco(.820, VERM, .010)
    n = 72
    for k in (0, 1): [pena(O, (cos(a) * .690, sin(a) * .690), a, .128, .064, (PLUMA, TURQ)[k], .014 + .002 * k, 0, (ln * .75, TINTA), (OCRE2, CREME)[k], '#a7d08a', .80) for a in np.arange(k, n, 2) * 2 * pi / n]
    disco(.752, OCRE, .024, .005, .012); disco(.738, '#7d2119', .016); n = 60
    for i in range(n): q = G(i * 2 * pi / n, .695); q.z0 = .0; f = [(-.034, 0), (-.034, .013), (-.022, .013), (-.022, .025), (-.010, .025), (-.010, .037), (.010, .037), (.010, .025), (.022, .025), (.022, .013), (.034, .013), (.034, 0)]; q.forma(f, (CREME, OCRE2)[i % 2], .022, .004, .008, linha=(ln * .75, TINTA))
    disco(.694, REB, .026, .005, .010); disco(.680, '#5a1a14', .010); n = 20
    fundo = ('#f0e4c6', '#a5d3c6'); u = 2 * pi / n; r0, r1 = .415, .672
    for i in range(n):
        a = -i * u; c = a + pi / 2; f = np.vstack([[(cos(c + t) * r1, sin(c + t) * r1) for t in vai(-u * .455, u * .455, 12)], [(cos(c + t) * r0, sin(c + t) * r0) for t in vai(u * .440, -u * .440, 10)]]); O.forma(f, fundo[i % 2], .018, .004, .010, linha=l)
        
    for i in range(n): q = G(-i * u, .545); q.z0 = .012; bichos_da_roda[i](q)
    disco(.405, REB, .026, .005, .010); disco(.392, TURQ, .018); n = 40; [O.forma(bola(cos(a) * .378, sin(a) * .378, .0095, n=14), CREME, .024, .004, .008, linha=(ln * .6, TINTA)) for a in np.arange(n) * 2 * pi / n]; disco(.360, OCRE, .024, .004, .010); disco(.348, '#8c2a20', .014, .004, .010)
    for i in range(8):                                                 # (the wind, turned both ways, and the great rays before it)
        q = G((i + .5) * pi / 4, .235); q.z0 = .006; [voluta(q, ab([(s * .006, -.070), (s * .012, .0), (s * .026, .040)]), .030, CREME if s > 0 else TURQ2, 1.15, .026, -s, .012, ln * .8, VERM if s > 0 else TURQ) for s in (-1, 1)]
    for i in range(8):
        q = G(i * pi / 4, .100); m = i % 2; q.forma(cv([(-.052, 0), (-.058, .090), (-.036, .160), (0, .238 if not m else .205), (.036, .160), (.058, .090), (.052, 0)], 6), (AMAR, VERM2)[m], .026, .012, .030, linha=l); q.forma(cv([(-.028, .02), (-.030, .090), (-.016, .140), (0, .185 if not m else .155), (.016, .140), (.030, .090), (.028, .02)], 6), (VERM, OCRE2)[m], .034, .006, .014, linha=(ln * .8, TINTA)); joia(q, 0, .076, .015, .042, (TURQ, CREME, VERM), w=ln * .5)
    disco(.142, TURQ, .040, .008, .016); n = 24; [O.forma(bola(cos(a) * .128, sin(a) * .128, .0085, n=12), CREME, .048, .003, .006, linha=(ln * .5, TINTA)) for a in np.arange(n) * 2 * pi / n]
    O.ouro(bola(0, 0, .114, n=90), .046, .012, .030, linha=l); C_ = O.em(0, 0, .098); C_.z0 = .050
    for i in list(range(0, 12, 2)) + list(range(1, 12, 2)): a = i * pi / 6; C_.ouro(cv(mo.poe([(.28, 0), (.56, .20), (.86, .16), (.98, 0), (.86, -.16), (.56, -.20)], 0, 0, a), 6), .002 + .002 * (i % 2), .006, .02, linha=(.045, '#6a3a14'))
    C_.forma(bola(0, 0, .36, n=40), VERM, .010, .012, .02, linha=(.05, TINTA)); C_.forma(bola(0, 0, .19, n=30), TURQ2, .020, .012, .015, linha=(.04, TINTA))
    F = T.folha(vario=.13, mao=.0004, corte=.0011); tempo(F, .14, .030, .09, '#c9ad7a', .55, .24); F.r = np.where(F.m < .5, F.r * .86 + .02, F.r); a = F.assa(raios=(.003, .010, .028))
    if P: P.mural('roda', 'roda', (0, 0, 1, 1), (w, w))
    return a


_l = lambda k, w=.0055: w / k
def _agua_(q, y=-.095): [q.linha(ab([(-.052, y - j * .013), (-.03, y + .005 - j * .013), (.015, y - j * .013), (.046, y + .005 - j * .013), (.056, y - .002 - j * .013)]), [.002, .006, .002], AGUA2) for j in (0, 1)]
bichos_da_roda = [
    lambda q: milho(q.em(0, -.108, .140), _l(.140)), lambda q: cabeca_onca(q.em(-.018, .0, .110, .0), _l(.110), .010),
    lambda q: nopal(q.em(-.010, -.104, .126), _l(.126)), lambda q: beija(q.em(-.008, -.022, .158), BEIJA[0], 1.0, .25, -.45, _l(.158), .15),
    lambda q: ninfa(q.em(0, -.050, .094), CREME, ROSA, _l(.094, .0035)), lambda q: coelho(q.em(-.004, -.095, .195), _l(.195)),
    lambda q: maguey(q.em(-.004, -.086, .098), 4, 7, _l(.098, .0042)), lambda q: borboleta(q.em(0, .010, .160), OCRE, VERM, TURQ, _l(.160)),
    lambda q: cacau(q.em(-.004, .092, .168, .08), BARRO, _l(.168)), lambda q: (_agua_(q, -.080), garca(q.em(-.012, -.098, .185), _l(.185, .0045))),
    lambda q: cravos(q.em(0, -.095, .230), LARANJA, _l(.230)), lambda q: macaco(q.em(.002, .086, .166), _l(.166, .0045)),
    lambda q: (estrela(q.em(0, .030, .066), _l(.066, .0045)), q.linha([(0, -.108), (0, -.036)], .010, PLUMA3, .4), [folha(q, (0, -.090), pi / 2 - s * .9, .070, .028, PLUMA2, .006, s * .5, .004) for s in (-1, 1)]), lambda q: tartaruga(q.em(-.004, -.004, .178, pi / 2), _l(.178)),
    lambda q: abobora(q.em(0, -.018, .118), _l(.118)), lambda q: arara(q.em(.018, .016, .136, 1.12), _l(.136, .0036)),
    lambda q: flor(q.em(0, -.055, .098), 1, VERM2, OCRE2, CREME, .006, _l(.098)), lambda q: sapo(q.em(-.004, -.050, .150), _l(.150)),
    lambda q: girassol(q.em(0, .030, .066), _l(.066)) or [q.linha([(0, -.112), (0, -.040)], .010, PLUMA3, .4)] and [folha(q, (0, -.095), pi / 2 - s * .9, .072, .028, PLUMA2, .006, s * .5, .004) for s in (-1, 1)], lambda q: veado(q.em(.004, -.098, .156), _l(.156, .0042), '#c07a48')]


# ------------------------------ the mat ------------------------------
def petate(P=None):
    """The woven mat: split reed three fingers' nail wide, each over four and under one; the dyed strands run one way, the pale ones the other, and where the dyed come up the diagonal climbs in steps. 1.2 m, closed both ways."""
    m, W, N, ss = 1.2, 1024, 60, 2; F = Folha(m, m, W / m, ss, True, True, JUNCO, .62, 74, W=W, H=W); h = W * ss; p = (np.arange(h) + .5) / h * N; i = p.astype(int); t = p - i; J, I = np.meshgrid(np.arange(N), np.arange(N)); g = np.random.default_rng(74)
    s = (I // 5 - J // 5) % 6; tinto = s <= 1; O = np.where(tinto, (I + 2 * J) % 5 != 0, (I + 2 * J) % 5 == 0)          # (True: the upright strand, the dyed one, is on top)
    ii, jj = i[:, None], i[None]; cima = O[ii, jj]; v = np.broadcast_to(t[:, None], (h, h)); u = np.broadcast_to(t[None], (h, h)); L_ = lambda M: M[ii, jj]
    def faixa_(lado, longo, ant, seg, fib, fila):                      # (a strand: its flat back, its edges, how it dives under the next, the fibres along it)
        e = np.clip(np.minimum(lado, 1 - lado) / .16, 0, 1); mergulha = np.where(ant, 1, np.clip(longo / .30, 0, 1)) * np.where(seg, 1, np.clip((1 - longo) / .30, 0, 1)); sm = lambda q: q * q * (3 - 2 * q); nerv = .5 + .5 * np.cos((lado * 5 + fila) * 2 * pi); return sm(e), sm(mergulha), nerv
    r1 = lambda M, d, ax: np.roll(M, d, ax); fx = up2(F, _fibra(F.H, F.W, 5)); fy = up2(F, _fibra(F.H, F.W, 6).T); tomV, tomH = g.normal(0, 1, N), g.normal(0, 1, N)
    a1, b1, n1 = faixa_(u, v, L_(r1(O, 1, 0)), L_(r1(O, -1, 0)), fy, np.broadcast_to((jj * .37) % 1, (h, h))); a2, b2, n2 = faixa_(v, u, ~L_(r1(O, 1, 1)), ~L_(r1(O, -1, 1)), fx, np.broadcast_to((ii * .37) % 1, (h, h)))
    e, d, nv, fi, tm = (np.where(cima, x, y) for x, y in ((a1, a2), (b1, b2), (n1, n2), (fy, fx), (np.broadcast_to(tomV[jj], (h, h)), np.broadcast_to(tomH[ii], (h, h)))))
    longa = up2(F, ruido(F.H, F.W, .16 * W / m, 9, 3)); ton = 1 + tm * .115 + fi * .18 + (nv - .5) * .10 + longa * .10; esc = (.30 + .70 * e) * (.42 + .58 * d); pal, tin = lin(hexa('#cfae72')), lin(hexa('#7d4529')); verde = lin(hexa('#b5a868'))
    c = np.where(cima[..., None], tin, pal + (verde - pal) * (np.clip(tm, 0, 1) * .5)[..., None]); F.c = np.clip(c * (ton * esc)[..., None], 0, .8).astype(np.float32); F.z = ((e * .0011 + nv * .00016 * e) * (.35 + .65 * d) + d * .0014 + fi * .00010 + longa * .0006).astype(np.float32); F.r = np.clip(.60 - .10 * d + fi * .05 + longa * .05 + cima * .04, .4, .9).astype(np.float32); F.m = np.zeros_like(F.r)
    if P: P.tile('petate', 'petate', (m, m))
    return F.assa(raios=(.003, .008))


FAZ = dict(colibris=colibris, lago=lago, roda=roda, petate=petate)
w = lambda q, *f: ('webp', q, *f)
GUARDA = dict(colibris=dict(a=w(86), n=w(64), o=w(30)), lago=dict(a=w(82), n=w(50), o=w(26), heroi=1), roda=dict(a=w(76), n=w(46), o=w(26)), petate=dict(a=w(56), n=w(46), o=w(22)))


if __name__ == '__main__':
    if MEIO:                                            # (a quick look at half the size: nothing kept)
        os.makedirs(DIR, exist_ok=True)
        for nome in [a for a in sys.argv[1:] if not a.startswith('--')] or FAZ: t = time.time(); a = FAZ[nome](Pacote('asteca')); ver(a, os.path.join(DIR, nome + '-meio.png')); print('%s: %s, %.1f s' % (nome, a[0].shape, time.time() - t), flush=True)
    else: of.banca(FAZ, GUARDA, sufixo='-2')
