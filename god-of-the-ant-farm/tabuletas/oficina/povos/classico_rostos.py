# classico_rostos: the four who sit across the table in the First Cities — Zizi, Puzur, Adad, Kubau —, busts in shell, stone and gold,
# and the bench for a face seen three quarters (rosto), for curls, tufted cloth and strings of beads.
from classico_moldura import *
from classico_moldura import _anel, _canto

# (skin, its shade, its blood)
PELE = dict(clara=('#ecd3aa', '#b98a5c', '#c9603e'), mel=('#cf9862', '#8d5730', '#b04e30'), morena=('#a5683e', '#643819', '#8f3a22'), escura=('#7d4a2c', '#43230f', '#7c2f1c'), trigo=('#dcb27e', '#99653a', '#b8543a'))
OLHO, IRIS, BREU = '#f6eedb', '#5a3216', '#120c09'


def rosto(L, pele='mel', larg=1., olhar=(.0, .0), abre=1., abre2=None, sobr=(0, 0, 0, 0), boca='meio', idade=0., nariz=1., macas=1., iris=IRIS, queixo=1., cor_sobr=BREU, labio=None, sobr_w=.030):
    """A face three quarters to the right, its head one unit high (chin −.50, crown +.50): a thick plate of shell, carved and rubbed with
    colour, the eyes set in it. sobr: how much each brow rises (near outer, near inner, far inner, far outer); abre: how open the eyes."""
    c, s, sg = PELE[pele]; labio = labio or mix(sg, c, .25); abre2 = abre if abre2 is None else abre2; w = lambda P: [(x * larg if y > -.30 else x * (larg * .5 + .5 * queixo), y) for x, y in P]
    q = queixo
    f = cv(w([(.335, .17), (.312, .05), (.338, -.07), (.312, -.21), (.245, -.36), (.175, -.468), (.085, -.505), (-.02, -.480), (-.150, -.390), (-.270, -.225), (-.325, -.02), (-.345, .20),
            (-.26, .42), (-.03, .52), (.20, .46), (.315, .32)]), 8)
    L.peca(f, c, .014, 'concha', .0046, tomba=0, red=.010, omb=.045)
    with L.dentro(f):
        L.sombra(w([(-.40, .4), (-.30, .1), (-.22, -.2), (-.05, -.42), (.1, -.47), (.1, -.6), (-.5, -.6)]), s, .75, .05); L.sombra(bola(-.12 * larg, -.13, .11, .07), sg, .28 * macas, .05)
        L.sombra(bola(.275 * larg, -.12, .05, .07), sg, .26 * macas, .03)
        L.sombra(cv([(.02, .11), (.10, .10), (.10, -.04), (.04, -.10), (.045, .02)]), s, .42, .022); L.sombra(bola(-.055, .058, .125, .055), s, .55, .024)
        L.sombra(bola(.230, .062, .080, .050), s, .50, .020); L.sombra(bola(.12, -.335, .09, .020), s, .6, .018); L.sombra(bola(.02, .33, .20, .09), mix(c, '#ffffff', .35), .35, .06)
    # the carving: brow, sockets, nose, cheeks, muzzle, chin
    n = nariz; I = L.incha; I(bola(.0, .30, .22, .11), .005, .05); I(mo.fita(ab([(-.18, .13), (-.06, .165), (.05, .13)]), [.03, .05, .04]), .0050, .016)
    I(mo.fita(ab([(.16, .135), (.24, .155), (.30, .12)]), [.04, .045, .03]), .0045, .014)
    I(bola(-.055, .035, .12, .055), -.0075, .022); I(bola(.230, .04, .072, .050), -.0070, .018); I(mo.fita([(.112, .14), (.135, .02), (.165, -.085)], [.045, .055 * n, .095 * n]), .0150, .015)
    I(bola(.172, -.092, .046 * n, .038 * n), .0100, .015); I(bola(.075, -.112, .034 * n, .028), .0075, .011)
    I(bola(-.10 * larg, -.10, .12, .075), .0085 * macas, .036); I(bola(.272 * larg, -.085, .045, .055), .0075 * macas, .022); I(bola(.115, -.235, .125, .075), .0060, .030)
    I(bola(.105, -.415, .085, .050), .0080, .026); I(mo.fita([(-.02, -.335), (.11, -.345), (.21, -.33)], .03), -.0040, .014)
    if idade:
        for P, k in ((ab([(.045, -.130), (-.030, -.190), (-.055, -.275), (-.040, -.340)]), 1.), (ab([(.225, -.140), (.262, -.200), (.262, -.275)]), .8),
                (ab([(-.145, -.030), (-.06, -.048), (.02, -.025)]), .55), (ab([(-.16, .285), (.0, .305), (.17, .28), (.25, .29)]), .55), (ab([(-.12, .235), (.02, .252), (.20, .232)]), .5),
                (ab([(-.20, .05), (-.245, .075)]), .7), (ab([(-.20, .025), (-.255, .015)]), .7), (ab([(-.195, .0), (-.235, -.035)]), .6), (ab([(.105, .175), (.10, .215)]), .5),
                (ab([(.135, .175), (.142, .21)]), .5)):
            if k * idade > .12: L.linha(P, [.002, .010 * k, .002], s, alfa=min(1, idade * 1.1)); I(mo.fita(P, .012), -.0050 * idade * k, .006)
    # the eyes: shell, the stone of the iris under the lid, its light
    for (cx, cy, a, b, ab_, lado) in ((-.055, .033, .100, .052, abre, -1), (.231, .036, .064, .049, abre2, 1)):
        ext = (cx + lado * a, cy + .006); inn = (cx - lado * a, cy - .012); t = .062 * ab_
        O = np.vstack([ab([inn, (cx - lado * a * .45, cy + t * .72), (cx + lado * a * .12, cy + t), (cx + lado * a * .68, cy + t * .66), ext], 6),
                ab([ext, (cx + lado * a * .4, cy - .034), (cx - lado * a * .35, cy - .034), inn], 6)[1:-1]])
        L.forma(O, OLHO, .0140, .0050, .020, mat='concha'); ix, iy, r = cx + (-.004 if lado < 0 else -.010) + olhar[0] * a * .55, cy + .010 + olhar[1] * .028, .0465 if lado < 0 else .0425
        with L.dentro(O):
            L.sombra(mo.fita(ab([inn, (cx, cy + t), ext]), .036), '#5b4130', .55, .010); L.forma(bola(ix, iy, r, n=30), BREU, .0150, .0020, .010)
            L.forma(bola(ix, iy, r * .84, n=30), (mix(iris, '#f0b860', .45), iris, (ix, iy - r * .5), r * 1.3), .0152, .0030, .016); L.forma(bola(ix, iy, r * .42, n=20), BREU, .0156, .001, .005)
            L.mancha(bola(ix - r * .36, iy + r * .38, r * .25, n=14), '#fffdf2'); L.mancha(bola(ix + r * .35, iy - r * .40, r * .12, n=10), '#ffe9c0', .8)
        L.linha(ab([(inn[0] - lado * .010, inn[1] - .004), (cx - lado * a * .45, cy + t * .74), (cx + lado * a * .12, cy + t * 1.02), (cx + lado * a * .68, cy + t * .70),
                (ext[0] + lado * .022, ext[1] + .004)], 7), [.006, .015, .021, .020, .006], BREU, .7)
        L.linha(ab([inn, (cx, cy - .037), ext], 7), [.003, .006, .004], mix(s, BREU, .3), .3)
        L.linha(ab([(cx - lado * a * .7, cy + t * .9 + .012), (cx + lado * a * .15, cy + t + .026), (cx + lado * a * .95, cy + t * .7 + .014)], 7), [.002, .007, .002], s, .3)
    L.linha(ab([(-.200, .100 + sobr[0]), (-.105, .150 + sobr[0] * .6 + sobr[1] * .4), (.0, .147 + sobr[1]), (.056, .118 + sobr[1])], 8), [.008, sobr_w, sobr_w * 1.05, sobr_w * .6], cor_sobr, .35)
    L.linha(ab([(.158, .120 + sobr[2]), (.205, .146 + sobr[2]), (.262, .146 + sobr[3]), (.312, .108 + sobr[3])], 8), [sobr_w * .6, sobr_w, sobr_w * .85, .007], cor_sobr, .35)
    # the nose's own line, its wings
    L.linha(ab([(.158, .100), (.166, .040), (.187 + .010 * n, -.020), (.206 + .016 * n, -.078), (.200 + .012 * n, -.118), (.165, -.138)], 8), [.003, .008, .010, .013, .013, .006], mix(s, BREU, .35),
            .5)
    L.linha(ab([(.062, -.082), (.036 - .010 * n, -.112), (.052, -.142), (.086, -.140)], 7), [.003, .011, .011, .004], mix(s, BREU, .3), .5)
    L.forma(bola(.112, -.139, .022, .009, .18, 14), mix(s, BREU, .7), .013, 0, .002); L.forma(bola(.178, -.136, .012, .007, -.3, 12), mix(s, BREU, .7), .013, 0, .002)
    # the mouth
    if boca == 'ri':
        B = np.vstack([ab([(-.030, -.205), (.045, -.222), (.120, -.226), (.190, -.216), (.250, -.196)], 6),
                ab([(.250, -.196), (.232, -.270), (.175, -.330), (.105, -.345), (.030, -.312), (-.012, -.255), (-.030, -.205)], 6)[1:-1]])
        L.peca(np.asarray(cv([(-.052, -.196), (.045, -.203), (.115, -.198), (.190, -.196), (.268, -.186), (.250, -.285), (.180, -.355), (.105, -.372), (.015, -.336), (-.032, -.270)], 6)), labio,
                .0165, 'concha', .0016, tomba=0, red=.004, omb=.016)
        L.forma(B, '#3a0f0a', .011, 0, .004)
        with L.dentro(B):
            L.forma(bola(.11, -.350, .085, .045), '#b5533c', .012, .003, .02); D = np.vstack([ab([(-.05, -.18), (.12, -.20), (.27, -.17)], 5), ab([(.262, -.232), (.12, -.268), (-.02, -.240)], 5)])
            L.forma(D, '#fbf2dc', .0135, .002, .010)
            for i in range(7): x = -.010 + i * .040; L.linha([(x, -.19), (x + .004 * (i - 3), -.272)], .0035, '#8d6d4a')
        L.linha(ab([(-.062, -.180), (-.040, -.215), (-.045, -.255)], 6), [.003, .010, .002], s, .5); L.linha(ab([(.272, -.165), (.268, -.205)], 4), [.003, .009], s, .5)
    else:
        e, d, m = {'meio': (-.252, -.222, -.262), 'reta': (-.258, -.255, -.252), 'sorri': (-.228, -.218, -.268), 'bico': (-.262, -.262, -.246)}[boca]
        x0, x1 = (.002, .232) if boca != 'bico' else (.040, .200); mid = [(x0, e), (.065, m - .001), (.122, m + .003), (.175, m), (x1, d)]
        L.forma(np.vstack([ab(mid, 6), ab([(x1, d), (.170, m + .036), (.138, m + .042), (.120, m + .034), (.098, m + .042), (.055, m + .030), (x0, e)], 6)[1:-1]]), labio, .0165, .003, .012,
                mat='concha')
        L.forma(np.vstack([ab(mid, 6), ab([(x1, d), (.185, m - .040), (.120, m - .056), (.055, m - .040), (x0, e)], 6)[1:-1]]), mix(labio, '#ffffff', .12), .0165, .004, .020, mat='concha')
        L.linha(ab([(x0 - .012, e + .008)] + mid + [(x1 + .010, d + .010)], 7), [.004, .010, .008, .010, .009, .010, .004], mix(s, BREU, .6), .8)
        if boca != 'bico': L.linha(ab([(x0 - .022, e + .036), (x0 - .032, e + .004), (x0 - .024, e - .024)], 5), [.002, .009, .002], s, .5)
    return f


def orelha(L, x, y, k, pele, g=0.):
    c, s, sg = PELE[pele]; E = L.em(x, y, k, g)
    E.peca(cv([(.02, .50), (-.24, .44), (-.32, .14), (-.22, -.18), (-.08, -.48), (.06, -.42), (.10, .0)], 7), c, .012, 'concha', .0026, tomba=0, red=.005, omb=.012)
    E.linha(ab([(.02, .34), (-.16, .32), (-.20, .08), (-.10, -.10), (-.08, -.24)], 7), [.01, .035, .035, .02], s, .8); E.linha(ab([(-.02, .16), (-.09, .06), (.0, -.06)], 6), [.01, .03, .02], s, .6)


def cacho(L, x, y, r, cor, s=1, z=.012, a0=0., risco_=None):
    """A curl: a round stone, its spiral cut in it."""
    L.peca(bola(x, y, r, n=22), cor, z, 'pedra', .0020, tomba=.08, red=.0045, omb=r * L.k * .8)
    L.risca(mo.espiral(x, y, r * .78, r * .12, a0, 1.35 * s, 26), [r * .10, r * .24, r * .20], risco_ or mix(cor, '#000000', .55), .9)


def tufos(L, linhas, h, larg=.075, cor=CONCHA, z=.010, seed=1, ponta=None, mat='concha'):
    """The tufted cloth of these people: rows of long tongues, each over the next below. linhas: the hems from the foot up, each a line; h: a tongue's length."""
    r = np.random.default_rng(seed)
    for j, H in enumerate(linhas):
        P = ab(H, 10); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); n = max(2, int(round(s[-1] / larg))); e = s[-1] / n
        for i in range(n + 1):
            u = (i + .5 * (j % 2)) * e
            if u > s[-1] + e * .3: continue
            x, y = np.interp(u, s, P[:, 0]), np.interp(u, s, P[:, 1])
            d = np.array([np.interp(u + e * .4, s, P[:, 0]) - np.interp(u - e * .4, s, P[:, 0]), np.interp(u + e * .4, s, P[:, 1]) - np.interp(u - e * .4, s, P[:, 1])])
            a = atan2(d[1], d[0]) + r.normal(0, .05); w = e * .50; hh = h * r.uniform(.94, 1.06)
            q = mo.poe([(-w, 0), (-w * .98, -hh * .55), (-w * .62, -hh * .90), (0, -hh), (w * .62, -hh * .90), (w * .98, -hh * .55), (w, 0)], x, y, a)
            L.peca(cv(q, 4), mix(cor, '#7a5a34', r.uniform(0, .16)), z + j * .0022, mat, .0024, tomba=.05, red=.0035, omb=.010, ang=a)
            for k in (-.5, 0, .5): L.risca(mo.poe(ab([(k * w, -hh * .22), (k * w * 1.1 + w * .10, -hh * .55), (k * w * .95, -hh * .84)], 5), x, y, a), [.001, e * .075, .001], mix(cor, FIO, .72), .7)


def contas_(L, pts, r, cores, z=.02):
    """A string of beads along a line."""
    P = ab(pts, 14); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); n = max(1, int(round(s[-1] / (2 * r * 1.02))))
    for i in range(n):
        u = (i + .5) * s[-1] / n; c = cores[i % len(cores)]; q = bola(np.interp(u, s, P[:, 0]), np.interp(u, s, P[:, 1]), r, n=16)
        if c == FOLHA_OURO: L.ouro(q, z, .0018, tomba=0, red=.0055, omb=r * L.k)
        else: L.peca(q, c, z, 'lapis' if c in (LAPIS, LAPIS2) else 'concha' if c in (CONCHA, NACAR) else 'pedra', .0018, tomba=0, red=.0055, omb=r * L.k)


def pescoco(L, pele, x0=-.20, x1=.12, larg=1.3, y=-.62):
    c, s, sg = PELE[pele]
    p = cv([(x0, -.24), (x0 - .02, -.50), (x0 - .10 * larg, y), (x0 - .30 * larg, y - .11), (x0 - .20 * larg, y - .45), (x1 + .20 * larg, y - .45), (x1 + .32 * larg, y - .11), (x1 + .10 * larg, y),
            (x1 + .02, -.46), (x1, -.26)], 8)
    L.peca(p, c, .006, 'concha', .0030, tomba=0, red=.007, omb=.03)
    with L.dentro(p): L.sombra(cv([(x0 - .1, -.2), (x0, -.44), (.0, -.54), (.13, -.56), (.3, -.45), (.3, -.2)], 7), mix(s, BREU, .3), .85, .035)
    L.incha(mo.fita([(x0 + .10, -.42), (.0, y - .06)], [.03, .05]), .004, .016); L.incha(mo.fita([(x1 + .02, -.52), (.06, y - .06)], [.03, .05]), .004, .016); return p


def fundo_(T, cor, cor2, centro=(.40, .52), passo=.027, mat='pedra', troca=None):
    """The ground of a portrait: stones in rings, darker as they go out."""
    r = T.rng; cx, cy = centro
    tesselas(T, 0, 0, .8, .9, passo, cor, .0, centro, mat=mat, troca=troca or (lambda x, y: (mix(cor, cor2, float(np.clip((hypot(x - cx, y - cy) - .20) / .28 + r.normal(0, .10), 0, 1))), mat)))


def barba_(L, cor='#e9dfcb', baixo=-.86, seed=1, r=.054, z=.017, larga=1., risco_=None, bigode=True):
    """The curled beard of these people, rows of small stones turning in and out by turns, on a face of `rosto`; its moustache."""
    P = cv([(-.345, .02), (-.27, -.16), (-.13, -.265), (.0, -.315), (.115, -.330), (.215, -.315), (.285, -.235), (.340, -.04), (.375 * larga, -.30), (.330 * larga, -.58), (.20, baixo * .94),
            (.07, baixo), (-.10, baixo * .95), (-.30 * larga, baixo * .74), (-.385 * larga, -.34)], 8)
    L.peca(P, mix(cor, '#6d5a44', .55), .0155, 'pedra', .003, tomba=0, red=.006, omb=.03); via_ = mo.via(P, True); j = 0; y = .02; rg = np.random.default_rng(seed)
    while y > baixo - r:
        for i in range(-9, 10):
            x = .02 + (i + .5 * (j % 2)) * r * 1.86; yy = y - .10 * (x - .02) ** 2 * 2
            if via_.contains(float(x), float(yy)): cacho(L, x, yy, r * rg.uniform(.95, 1.08), mix(cor, '#a9946f', rg.uniform(0, .35)), 1 if j % 2 else -1, z + .0004 * j, rg.uniform(0, 6), risco_)
        y -= r * 1.62; j += 1
    if bigode:
        for a, s in (([(.135, -.168), (.050, -.186), (-.030, -.232), (-.085, -.315), (-.060, -.330), (.020, -.286), (.090, -.244), (.135, -.232)], 1),
                ([(.140, -.168), (.200, -.186), (.250, -.232), (.285, -.300), (.262, -.316), (.215, -.274), (.175, -.244), (.140, -.232)], 1)):
            L.peca(cv(a, 6), cor, z + .006, 'pedra', .0024, tomba=0, red=.005, omb=.012); q = np.array(a)
            [L.risca(ab([q[0] + (q[7] - q[0]) * k, (q[1] + (q[6] - q[1]) * k), q[2] + (q[5] - q[2]) * k, q[3] + (q[4] - q[3]) * k], 6), [.002, .007, .002], risco_ or mix(cor, '#000000', .5),
                    .7) for k in (.3, .65)]


def pano(L, a, cor, z=.010, dobras=(), escuro=None, h=.004, **k):
    """A piece of plain cloth and its folds (each a line: a furrow with a swell beside it)."""
    esc = escuro or mix(cor, '#1a0f0a', .55); q = L.peca(a, cor, z, 'pedra', .0032, tomba=0, red=.007, omb=.022, **k)
    with L.dentro(a):
        for d in dobras:
            P = ab(d, 8); L.sombra(mo.fita(P + [.012, -.008], [.012, .045, .012]), esc, .55, .014); L.linha(P, [.003, .011, .003], esc, .5)
            L.incha(mo.fita(P + [-.030, .018], [.02, .05, .02]), h, .014)
    return q


# ------------------------------ who they are ------------------------------
def kubau():
    """The taverner who became a queen: she already knows what you hold. Gold leaves in the hair, a cup, one brow up."""
    T = Embutido(BETUME, 21); fundo_(T, '#a5321c', '#5a140d', (.40, .55)); L = T.em(.390, .505, .405); cab, luz = '#2b1b14', '#6a4630'
    # the hair behind: a heavy roll, coiled over the nape
    L.peca(cv([(-.12, .60), (-.40, .52), (-.56, .26), (-.55, -.04), (-.44, -.28), (-.26, -.36), (-.05, -.2), (.30, .2), (.36, .44), (.20, .60)], 8), cab, .006, 'pedra', .008, tomba=0, red=.010,
            omb=.05)
    for i in range(7): L.risca(ab([(-.10 - i * .055, .56 - i * .012), (-.34 - i * .028, .36 - i * .02), (-.38 - i * .022, .05), (-.30 - i * .012, -.24)], 9), [.004, .013, .013, .004], luz, .8)
    p = pescoco(L, 'mel', larg=1.35)
    # the robe: tufts over one shoulder, a band of lapis and gold
    L.peca(cv([(-.34, -.68), (-.62, -.80), (-.86, -1.0), (-.95, -1.4), (.95, -1.4), (.80, -1.0), (.56, -.80), (.26, -.70), (.0, -.86)], 9), '#d9c39a', .007, 'concha', .007, tomba=0)
    tufos(L, [[(-1.0, -1.10), (0, -1.16), (1.0, -1.10)], [(-.95, -.95), (0, -1.03), (.95, -.95)], [(-.80, -.83), (-.40, -.86), (0, -.93), (.4, -.88), (.75, -.84)], [(-.62, -.735), (-.36, -.75)],
            [(.33, -.75), (.60, -.745)]], .20, .105, seed=3)
    for i, (d, c) in enumerate(((.0, (LAPIS, LAPIS, FOLHA_OURO)), (.062, (CORNAL, FOLHA_OURO)), (.122, (LAPIS, CONCHA, LAPIS, FOLHA_OURO)), (.184, (FOLHA_OURO, CORNAL, CORNAL)))):
        contas_(L, [(-.30 - d * .85, -.605 - d * .55), (-.20 - d * .3, -.70 - d), (.0, -.755 - d * 1.1), (.18 + d * .3, -.70 - d), (.26 + d * .9, -.605 - d * .55)], .0285, c, .020)
    rosto(L, 'mel', 1.0, (.18, .05), .80, .84, (.050, .040, -.006, -.004), 'meio', .44, .96, 1.15, '#6b3c14', .94, cab, '#a83c28', .030)
    # the hair over the brow, parted, and the ear with its great crescent
    f = np.vstack([ab([(.345, .16), (.300, .30), (.16, .385), (.06, .40)], 8), ab([(.02, .39), (-.14, .345), (-.26, .20), (-.30, .02), (-.33, -.10)], 8),
            ab([(-.44, -.10), (-.47, .15), (-.40, .42), (-.18, .585), (.08, .605), (.27, .52), (.375, .34)], 8)])
    L.peca(f, cab, .020, 'pedra', .007, tomba=0, red=.009, omb=.03)
    for i in range(6):
        k = i / 5; L.risca(ab([(.05, .43 + .15 * k), (-.16 - .04 * k, .385 + .14 * k), (-.31 - .07 * k, .22 + .10 * k), (-.35 - .09 * k, -.02 + .03 * k)], 9), [.003, .012, .012, .004], luz, .8)
    for i in range(3): k = i / 2; L.risca(ab([(.08, .43 + .13 * k), (.22, .39 + .11 * k), (.325 + .03 * k, .24 + .06 * k)], 8), [.003, .011, .004], luz, .8)
    orelha(L, -.325, -.02, .20, 'mel')
    E = L.em(-.335, -.23, .15); a = np.linspace(.30 + pi / 2, 2.5 * pi - .30, 40)
    E.ouro(np.vstack([np.stack([np.cos(a), np.sin(a)], 1) * [.98, 1.05], (np.stack([np.cos(a), np.sin(a)], 1) * .60 + [0, .30])[::-1]]), .022, red=.008, omb=.012, tomba=0)
    # the crown: a band of lapis and carnelian, a wreath of gold leaves, three flowers that nod on their stems
    B = ab([(-.475, .22), (-.32, .315), (-.08, .390), (.16, .395), (.362, .270)], 10)
    at = lambda q: np.array([np.interp(q, np.linspace(0, 1, len(B)), B[:, 0]), np.interp(q, np.linspace(0, 1, len(B)), B[:, 1])]); contas_(L, B, .027, (LAPIS, LAPIS, CORNAL), .026)
    contas_(L, B + [-.004, .052], .021, (FOLHA_OURO,), .026)
    for x, y, h, R in ((-.31, .42, .28, .105), (.19, .52, .24, .092), (-.08, .50, .31, .125)):
        L.ouro(mo.fita(ab([(x * .9, y), (x, y + h * .55), (x * 1.1, y + h)]), .018), .024, red=.004, omb=.006); q = L.p([(x * 1.1, y + h)])[0]; roseta_(T, q[0], q[1], R * L.k, 8, None, .028, LAPIS)
    for i in range(12):
        q = at((i + .5) / 12); g = -pi / 2 - .10 + (i - 5.5) * .045; F_ = L.em(q[0], q[1] - .015, .135, g)
        F_.ouro(cv([(0, 0), (.34, .24), (.74, .17), (1.06, 0), (.74, -.17), (.34, -.24)], 6), .029 + .0006 * (i % 2), red=.004, omb=.010, tomba=.12)
        F_.risca([(.12, 0), (.92, 0)], [.05, .02], '#7a5220', .9)
    # the cup she lifts, and the hand round it
    C = L.em(.52, -.66, .36, -.10)
    C.ouro(np.vstack([ab([(-.50, .52), (-.44, .08), (-.24, -.30), (-.10, -.46)], 8), ab([(.10, -.46), (.24, -.30), (.44, .08), (.50, .52)], 8)]), .026, tomba=0, red=.012, omb=.045)
    C.peca(bola(0, .52, .50, .115, n=40), FOLHA_OURO, .031, 'ouro', .012, tomba=0, red=.003, omb=.006); C.forma(bola(0, .515, .43, .082, n=36), ('#e9b04a', '#8a4a12', (-.1, .55), .5), .024, .001, .01)
    [C.mancha(bola(x, y, r_, r_ * .5), '#fff3d0', .9) for x, y, r_ in ((-.22, .53, .045), (-.12, .505, .03), (.05, .53, .038), (.16, .50, .028))]
    c, s, sg = PELE['mel']
    C.peca(cv([(.36, .16), (.62, .10), (.80, -.20), (.95, -.75), (.62, -.92), (.40, -.55), (.24, -.22)], 8), c, .020, 'concha', .010, tomba=0, red=.007, omb=.03)
    for i, (x, y, l) in enumerate(((-.30, .16, .72), (-.33, -.01, .76), (-.27, -.17, .72), (-.16, -.32, .60))):
        P = ab([(x + l, y - .05), (x + l * .45, y - .025), (x, y + .015)], 8); f = mo.fita(P, [.17, .165, .13]); C.peca(f, c, .033 - i * .0008, 'concha', .010, tomba=0, red=.007, omb=.022)
        C.peca(cv([(x - .045, y + .005), (x - .02, y + .055), (x + .055, y + .050), (x + .06, y - .02), (x - .01, y - .035)], 5), '#e6b48c', .036 - i * .0008, 'concha', .006, tomba=0)
        C.risca(ab([(x + l * .52, y + .035), (x + l * .55, y - .03), (x + l * .52, y - .085)], 5), .013, s, .5)
    C.ouro(mo.fita(ab([(.66, -.50), (.84, -.46), (.98, -.36)]), .12), .024, red=.005, omb=.012); return pronta(T)


def zizi():
    """She treads clay all day and laughs louder than anyone: mud on her cheek, a brick on her shoulder, a knotted cloth."""
    T = Embutido(BETUME, 22); fundo_(T, '#4b9aa3', '#17474f', (.42, .55)); L = T.em(.435, .515, .415, 0, True); pn, pe, ps = '#d9912c', '#8f5414', '#f2c766'; c, s, sg = PELE['escura']
    G = L.em(0, 0, 1, .07)
    # the ends of the cloth, thrown out behind her as she laughs
    pano(L, cv([(-.30, .34), (-.56, .46), (-.80, .36), (-.96, .46), (-.90, .24), (-.62, .16), (-.36, .18)], 8), pn, .004, ([(-.36, .30), (-.60, .33), (-.86, .34)],), pe)
    pano(L, cv([(-.32, .24), (-.54, .10), (-.72, -.14), (-.88, -.18), (-.72, -.30), (-.50, -.12), (-.32, .06)], 8), pn, .005, ([(-.36, .16), (-.54, -.03), (-.74, -.21)],), pe)
    pescoco(L, 'escura', larg=1.5)
    # the smock, and the arm that steadies the bricks
    pano(L, cv([(-.40, -.76), (-.72, -.84), (-.98, -1.02), (-1.1, -1.5), (1.1, -1.5), (.92, -1.0), (.62, -.82), (.32, -.76), (.16, -.86), (-.04, -.92), (-.24, -.86)], 8), '#e4d3ae', .008,
            ([(-.66, -.90), (-.58, -1.10), (-.62, -1.4)], [(-.20, -.94), (-.22, -1.15), (-.30, -1.4)], [(.30, -.90), (.24, -1.1), (.28, -1.4)]), '#8a6a42')
    g = ab([(-.40, -.745), (-.24, -.845), (-.04, -.905), (.16, -.845), (.32, -.745)], 8); L.peca(mo.fita(g, .085), LAPIS, .012, 'lapis', .006, tomba=0); contas_(L, g, .021, (CORNAL, CONCHA), .017)
    rosto(G, 'escura', 1.07, (.10, -.05), .62, .60, (.035, .045, .045, .030), 'ri', .22, 1.12, 1.5, '#3a1d0c', .98, BREU, '#a8432c', .036)
    # what the work left on her: clay on the cheek, on the brow, on the chin
    for P in (mo.fita(ab([(-.250, -.150), (-.185, -.105), (-.100, -.085), (-.045, -.100)], 8), [.004, .026, .020, .003], (1, 1)), mo.fita(ab([(-.235, -.200), (-.175, -.155), (-.115, -.138)], 8), [.003, .017, .003], (1, 1)),
            cv([(.13, .30), (.22, .32), (.27, .265), (.20, .25)], 6),
            bola(-.02, -.20, .016, .012), bola(-.075, -.205, .010, .010), bola(.24, .215, .012, .010)):
        G.forma(P, '#c79a62', .0150, .0030, .006, mat='barro')
    # the cloth over her hair, tied in a big knot above the brow; curls that escaped
    for x, y, r in ((-.355, -.02, .042), (-.365, -.10, .040), (-.335, -.165, .034), (.350, .10, .030)): cacho(G, x, y, r, '#2a1a14', 1, .015, x * 9, '#7a5238')
    pano(G, cv([(.355, .20), (.26, .275), (.06, .325), (-.16, .285), (-.315, .16), (-.40, .04), (-.46, .22), (-.40, .47), (-.18, .63), (.08, .65), (.28, .55), (.375, .36)], 8), pn, .020,
            ([(.30, .36), (.10, .45), (-.20, .42), (-.40, .20)], [(.25, .46), (.02, .55), (-.24, .50), (-.42, .32)], [(.32, .285), (.08, .375), (-.18, .345), (-.36, .13)]), pe)
    for i in range(9): u = i / 8; x = np.interp(u, [0, .5, 1], [-.36, -.04, .32]); G.peca(bola(x, .505 - 1.05 * (x + .03) ** 2, .020), CORNAL if i % 2 else CONCHA, .024, 'pedra', .005, tomba=0)
    K = G.em(.17, .60, .23, -.25)
    [pano(K, cv([(0, -.15), (s_ * .35, .28), (s_ * .85, .62), (s_ * 1.02, .30), (s_ * .80, -.16), (s_ * .34, -.26)], 7), pn, .024, ([(s_ * .10, .0), (s_ * .5, .20), (s_ * .86, .28)],),
            pe) for s_ in (-1, 1)]
    K.peca(cv([(-.22, .20), (.20, .22), (.26, -.12), (.0, -.28), (-.26, -.14)], 6), ps, .029, 'pedra', .016, tomba=0, red=.006, omb=.02)
    orelha(G, -.375, -.075, .19, 'escura'); E = G.em(-.40, -.265, .105); E.ouro(_anel(bola(0, 0, .85, n=40), .26), .022, red=.006, omb=.012, tomba=0)
    # two bricks of mud and straw on the shoulder, the hand over them
    B = L.em(.76, -.83, 1, .10)
    for y, dx, cr in ((.0, .0, '#b5824a'), (.215, -.03, '#c2925a')):
        B.peca(_canto(-.30 + dx, y, .34 + dx, y + .200, .018), cr, .016, 'barro', .008, tomba=0, red=.007, omb=.022); r = np.random.default_rng(int(y * 100) + 3)
        for _ in range(17):
            x, yy, a = r.uniform(-.25, .29) + dx, y + r.uniform(.03, .17), r.uniform(-.7, .7); B.linha([(x, yy), (x + cos(a) * .055, yy + sin(a) * .055)], .008, '#f0d692' if _ % 3 else '#7a5026', .5)
    M_ = L.em(.60, -.60, 1, 0)
    for i, (x, l) in enumerate(((-.075, .23), (.020, .265), (.115, .255), (.200, .20))):
        P = ab([(x, .10), (x + .010, .0), (x + .012, .10 - l)], 7); M_.peca(mo.fita(P, [.088, .090, .074]), c, .028 + .0006 * i, 'concha', .007, tomba=0, red=.006, omb=.020)
        M_.peca(cv([(x - .018, .135 - l), (x + .040, .135 - l), (x + .038, .078 - l), (x + .012, .062 - l), (x - .016, .080 - l)], 5), '#c98d68', .031, 'concha', .004, tomba=0, red=.002)
        M_.risca(ab([(x - .034, .006), (x + .01, -.008), (x + .05, .004)], 5), .006, s, .5)
    # the back of the hand over the top brick, the thumb along its edge, the wrist with its bracelet
    M_.peca(mo.fita(ab([(.14, .12), (.36, .15), (.62, .10)], 8), [.150, .130, .160], (0, 0)), c, .0255, 'concha', .006, tomba=0, red=.008, omb=.030)
    M_.peca(mo.fita(ab([(-.07, .09), (-.160, .05), (-.205, -.05)], 7), [.095, .085, .060]), c, .0265, 'concha', .006, tomba=0, red=.007, omb=.018)
    M_.peca(cv([(-.128, -.005), (-.120, .09), (.0, .150), (.13, .175), (.245, .150), (.262, .02), (.20, -.020), (.155, -.005), (.105, -.035), (.060, -.012), (.010, -.030), (-.035, -.008), (-.085, -.030)], 6), c, .0292,
            'concha', .0050, tomba=0, red=.006, omb=.012)
    for x in (-.075, .020, .112, .205): M_.incha(bola(x, .010, .036, .030), .0045, .014); M_.risca(ab([(x - .004, .050), (x + .010, .085), (x + .030, .115)], 5), [.002, .006, .002], s, .4)
    M_.ouro(mo.fita([(.395, .222), (.385, .075)], .045), .031, .004, tomba=0, red=.006, omb=.010)
    return pronta(T)


def puzur():
    """He measures barley and doubts everything: a round bald head, a reed behind the ear, a brimming measure levelled with a stick."""
    T = Embutido(BETUME, 23); fundo_(T, '#4a7d58', '#16301f', (.40, .55)); L = T.em(.375, .520, .415); c, s, sg = PELE['trigo']
    pescoco(L, 'trigo', -.24, .18, 1.6)
    L.peca(cv([(-.24, -.30), (-.20, -.47), (-.04, -.575), (.13, -.585), (.25, -.50), (.30, -.36), (.10, -.30)], 8), mix(c, s, .18), .010, 'concha', .0028, tomba=0, red=.012, omb=.05)
    # the shawl of dark red wool, its fringe across the chest, a seal on its string
    pano(L, cv([(-.42, -.66), (-.80, -.78), (-1.05, -1.0), (-1.1, -1.5), (1.1, -1.5), (1.0, -1.0), (.72, -.76), (.42, -.66), (.20, -.80), (-.10, -.84), (-.30, -.76)], 8), '#e2cfa6', .008,
            ([(.52, -.78), (.46, -1.0), (.52, -1.4)], [(.72, -.86), (.70, -1.1), (.74, -1.4)]), '#8a6a42')
    ch = cv([(-.42, -.655), (-.80, -.775), (-1.05, -1.0), (-1.1, -1.5), (.36, -1.5), (.16, -1.14), (-.12, -.86), (-.30, -.70)], 8)
    pano(L, ch, '#8d2718', .011, ([(-.60, -.80), (-.40, -1.0), (-.20, -1.35)], [(-.78, -.86), (-.62, -1.08), (-.50, -1.4)], [(-.48, -.75), (-.24, -.93), (.02, -1.25)]), '#33100a')
    H = ab([(-.33, -.700), (-.12, -.875), (.15, -1.15), (.34, -1.48)], 10)
    for i in range(15):
        q = H[int(i / 14 * (len(H) - 1))]
        L.peca(mo.fita(ab([(q[0], q[1]), (q[0] + .035, q[1] + .030), (q[0] + .085, q[1] + .035 - .02 * (i % 2))]), [.030, .040, .018]), '#c9552f' if i % 2 else '#d9a441', .0135, 'pedra', .005,
                tomba=.05)
    contas_(L, [(-.34, -.655), (-.10, -.80), (.14, -.80), (.40, -.655)], .026, (LAPIS, CONCHA, CONCHA), .016)
    f = rosto(L, 'trigo', 1.13, (.55, -.10), .60, .78, (-.022, -.030, .050, .055), 'bico', .62, 1.18, 1.25, '#38502c', 1.22, '#4a2f1c', '#b4775a', .042)
    with L.dentro(f): L.sombra(bola(-.05, .40, .16, .06), '#fff3d8', .5, .04); L.sombra(bola(.0, .30, .34, .02), s, .22, .02)
    # (shaved this morning, by a hand that saves on razors)
    with L.dentro(f):
        L.sombra(cv([(-.36, -.02), (-.24, -.26), (-.06, -.40), (.14, -.42), (.28, -.26), (.34, -.30), (.2, -.6), (-.2, -.6), (-.42, -.3)], 7), '#6d6a66', .42, .030)
        L.sombra(mo.fita(ab([(.03, -.185), (.13, -.20), (.24, -.185)], 5), .035), '#6d6a66', .35, .016)
    [L.linha(ab(P, 6), [.002, .008, .002], s, .5) for P in ([(-.20, -.36), (-.10, -.435), (.02, -.47)], [(.02, -.455), (.10, -.468), (.18, -.445)])]
    orelha(L, -.385, -.02, .25, 'trigo'); L.peca(mo.fita([(-.62, -.17), (-.36, .135), (-.16, .365)], [.040, .036, .030]), '#d9b25c', .024, 'pedra', .006, tomba=0, red=.004, omb=.008)
    L.peca(cv([(-.62, -.17), (-.60, -.205), (-.665, -.245), (-.645, -.175)], 4), '#6b4a22', .025, 'pedra', .004, tomba=0)
    [L.risca([(-.375 + i * .1, .10 + i * .122), (-.350 + i * .1, .085 + i * .122)], .008, '#7a5a26') for i in range(3)]
    # the measure: a jar of clay ringed with blue, barley heaped and struck level; both hands at it
    V = L.em(.40, -.98, .46)
    V.peca(np.vstack([ab([(-.66, .60), (-.62, .10), (-.50, -.40), (-.40, -.80)], 8), ab([(.40, -.80), (.50, -.40), (.62, .10), (.66, .60)], 8)]), '#c08a52', .018, 'barro', .010, tomba=0, red=.012,
            omb=.06)
    with V.dentro(np.vstack([ab([(-.66, .60), (-.62, .10), (-.50, -.40), (-.40, -.80)], 8), ab([(.40, -.80), (.50, -.40), (.62, .10), (.66, .60)], 8)])):
        V.linha(ab([(-.7, .40), (0, .30), (.7, .40)]), .07, '#2a3f7c'); [V.linha(ab([(-.7, y + .10), (0, y), (.7, y + .10)]), .025, '#5b2f18') for y in (.20, .38, -.05)]
        [V.mancha(mo.poe([(-.05, 0), (0, .07), (.05, 0), (0, -.07)], x, .075 + .10 * x * x), CONCHA) for x in np.linspace(-.55, .55, 8)]
    V.peca(bola(0, .60, .665, .15, n=44), '#7a4f28', .020, 'barro', .010, tomba=0); r = np.random.default_rng(4)
    for i in range(150):
        a, q = r.uniform(0, 2 * pi), r.uniform(0, 1) ** .5; x, y = cos(a) * q * .59, .60 + sin(a) * q * .115 + .055 * (1 - q * q); g = r.uniform(-.8, .8)
        V.peca(mo.poe(cv([(-.052, 0), (0, .026), (.058, 0), (0, -.026)], 4), x, y, g), mix('#ffd968', '#d9982e', r.uniform(0, .6)), .021 + .003 * (1 - q), 'pedra', .005, tomba=.10, red=.003, omb=.006)
        V.linha(mo.poe([(-.03, 0), (.04, 0)], x, y, g), .004, '#a8702c')
    # (the stick throws a few grains back at him)
    for x, y, g in ((-.30, .92, .6), (.05, 1.02, -.3), (.34, .95, 1.1), (-.62, .84, -.7), (.18, .90, .2)):
        V.peca(mo.poe(cv([(-.060, 0), (0, .030), (.066, 0), (0, -.030)], 4), x, y, g), '#ffd968', .036, 'pedra', .005, tomba=.10, red=.003, omb=.006)
    V.peca(mo.fita([(-.92, .70), (.98, .82)], [.085, .075]), '#8a5a30', .028, 'pedra', .010, tomba=0, red=.006, omb=.010)
    from classico_c import membro, punho_
    A_ = T.em(0, 0, 1); m, w0, w1 = V.p([(.82, .80), (1.10, -.85), (.86, .55)]); membro(A_, [tuple(w0), tuple((w0 + w1) / 2 + [.010, .010]), tuple(w1)], [.082, .070, .050], c, .030, sombra=s, lado=-1)
    q = w0 + (w1 - w0) * .60; A_.ouro(mo.fita([q + [-.038, .004], q + [.038, -.004]], .017), .036, .003, tomba=0, red=.006, omb=.010); punho_(A_, m[0], m[1], .092, 'trigo', .10, z=.036)
    return pronta(T)


def adad():
    """The shepherd who sleeps on the roof with his goats: white curls, a felt cap, a smile in one corner; the kid eats his hat."""
    T = Embutido(BETUME, 24); r0 = np.random.default_rng(8); fundo_(T, LAPIS, '#0e1c44', (.42, .55), mat='lapis')
    L = T.em(.360, .545, .385); c, s, sg = PELE['mel']; br = '#ece4d2'
    for x, y, R in ((.13, .62, .024), (.24, .81, .020), (.42, .845, .016), (.70, .60, .020), (.72, .42, .015), (.07, .44, .014), (.60, .80, .013)):
        for i in range(6): a = i * pi / 3 + x; T.peca(mo.poe([(R * .12, -R * .20), (R, 0), (R * .12, R * .20)], x, y, a), FOLHA_OURO, .004, 'ouro', .0016, .02, .003, .004)
        T.peca(bola(x, y, R * .30, n=14), FOLHA_OURO, .005, 'ouro', .0014, 0, .003, .004)
    pescoco(L, 'mel', larg=1.3)
    # the kid behind him: its neck, its collar and bell
    K = L.em(.735, .50, .60, .10, True); p, p2 = '#e8d8b8', '#9a7a50'
    ne = cv([(-.34, .10), (-.50, -.30), (-.66, -.62), (-1.05, -.90), (-1.5, -1.05), (-1.5, -2.6), (.30, -2.6), (.16, -1.5), (.02, -1.0), (.10, -.55), (.12, -.10)], 8)
    K.peca(ne, p, .006, 'concha', .0044, tomba=0, red=.014, omb=.06); rk = np.random.default_rng(2)
    with K.dentro(ne): K.sombra(cv([(.2, .0), (.0, -.5), (-.12, -1.0), (.05, -1.6), (.5, -1.6), (.5, .0)], 7), p2, .7, .07); K.sombra(bola(-.72, -1.05, .30, .22), '#a5673a', .8, .05)
    for _ in range(34): x, y = rk.uniform(-1.2, .0), rk.uniform(-1.5, -.2); K.risca(ab([(x, y), (x - .03, y - .10), (x + .03, y - .19)], 5), [.003, .020, .002], p2, .7)
    f = ab([(-.62, -.52), (-.30, -.70), (.10, -.62)], 8); K.peca(mo.fita(f, .11), CORNAL, .010, 'pedra', .004, tomba=0, red=.006, omb=.014)
    [K.ouro(bola(*f[i], .032), .015, .002, tomba=0) for i in (3, 7, 14)]; K.ouro(cv([(-.24, -.74), (-.12, -.74), (-.06, -.98), (-.30, -.98)], 5), .014, .004, tomba=0, red=.010, omb=.02)
    K.ouro(bola(-.18, -1.0, .045), .016, .003, tomba=0)
    # the sheepskin over his shoulders
    L.peca(cv([(-.36, -.66), (-.74, -.80), (-1.0, -1.08), (-1.0, -1.7), (1.3, -1.7), (1.05, -1.02), (.70, -.76), (.34, -.66), (0, -.86)], 9), '#8a6b44', .008, 'concha', .007, tomba=0, red=.01,
            omb=.04)
    tufos(L, [[(-1.0, -1.18), (0, -1.25), (1.2, -1.18)], [(-.98, -1.0), (0, -1.10), (1.05, -.98)], [(-.84, -.86), (0, -.96), (.86, -.84)], [(-.58, -.755), (0, -.86), (.58, -.745)]], .21, .125,
            '#d3a868', .010, 5)
    # hair behind, face, beard
    for i, (x, y) in enumerate(((-.42, .20), (-.46, .10), (-.42, .0), (-.47, -.10), (-.42, -.20), (-.48, -.29), (-.41, -.36), (-.38, .10), (-.37, -.10), (-.36, -.27))):
        cacho(L, x, y, .064, mix(br, '#a9946f', (i % 3) * .16), 1 if i % 2 else -1, .010, i * 1.3)
    rosto(L, 'mel', 1.0, (.42, .25), .70, .66, (.020, .030, .030, .010), 'sorri', 1., 1.16, 1.25, '#3f5f86', .95, br, '#a5523a', .044)
    L.risca(ab([(-.190, .115), (-.09, .160), (.02, .150)], 6), [.002, .006, .002], '#8d7a5c', .5); barba_(L, br, -.88, 6, .055)
    orelha(L, -.345, -.02, .19, 'mel')
    # the cap of felt, its rolled brim
    fe, fe2 = '#a3472a', '#5a2012'
    pano(L, cv([(.33, .28), (.10, .36), (-.18, .33), (-.40, .20), (-.46, .40), (-.40, .62), (-.24, .78), (-.02, .84), (.18, .74), (.34, .52)], 8), fe, .019,
            ([(.24, .44), (.12, .62), (-.02, .78)], [(-.08, .42), (-.12, .60), (-.08, .78)], [(-.32, .36), (-.32, .54), (-.20, .72)]), fe2)
    A = ab([(.385, .215), (.22, .325), (-.02, .355), (-.24, .295), (-.47, .135)], 9); L.peca(mo.fita(A, [.10, .125, .13, .125, .10]), '#c2703a', .024, 'pedra', .008, tomba=0, red=.010, omb=.028)
    [L.risca([A[i] + [-.018, .055], A[i] + [.018, -.055]], [.003, .012, .003], fe2, .6) for i in range(2, len(A) - 1, 3)]
    # the kid behind his shoulder, a mouthful of hat
    for x, g, l in ((-.24, .55, .42), (-.05, .28, .46)):
        h = mo.poe(ab([(0, 0), (.02, l * .5), (-.10, l)], 8), x, .36, g); K.peca(mo.fita(h, [.13, .10, .03]), '#8a7258', .012, 'pedra', .008, tomba=0, red=.007, omb=.015)
        [K.risca([h[i] + [-.06, .0], h[i] + [.06, .012]], .012, '#3f2d1c') for i in range(3, 12, 3)]
    K.peca(cv([(-.24, .24), (-.44, .34), (-.74, .24), (-.86, .06), (-.62, .04), (-.34, .08)], 7), p, .011, 'concha', .009, tomba=0, red=.006, omb=.02)
    K.sombra(cv([(-.36, .20), (-.60, .20), (-.76, .10), (-.56, .10)], 6), sg, .5, .03)
    ca = cv([(-.26, .34), (-.02, .42), (.18, .30), (.40, .04), (.60, -.22), (.655, -.36), (.58, -.46), (.40, -.44), (.16, -.32), (-.10, -.26), (-.30, -.06)], 8)
    K.peca(ca, p, .014, 'concha', .009, tomba=0, red=.010, omb=.05)
    with K.dentro(ca):
        K.sombra(cv([(-.30, -.10), (-.05, -.22), (.30, -.34), (.55, -.44), (.4, -.6), (-.4, -.4)], 6), p2, .7, .05)
        K.sombra(cv([(.05, .44), (.22, .28), (.12, .14), (-.06, .30)], 6), '#7a4a24', .75, .035); K.sombra(bola(.60, -.33, .09, .09), '#c98a6a', .6, .03)
    K.incha(mo.fita([(.10, .22), (.36, -.06), (.56, -.28)], [.10, .12, .10]), .007, .03); K.incha(bola(.02, .10, .09, .07), .007, .03); K.incha(bola(-.12, -.10, .13, .10), .006, .05)
    K.forma(bola(.07, .10, .082, .066, -.4), '#120c09', .0160, .001, .005); K.forma(bola(.072, .102, .066, .052, -.4), '#d9a03a', .0162, .003, .012)
    K.mancha(mo.poe(bola(0, 0, .050, .015), .076, .100, -.4), BREU); K.mancha(bola(.05, .125, .014), '#fffdf2')
    K.linha(ab([(-.03, .11), (.03, .185), (.13, .165), (.165, .10)], 6), [.01, .028, .01], '#3a2415', .6)
    K.linha(ab([(.585, -.255), (.560, -.285), (.585, -.315)], 5), [.006, .024, .008], '#4a2415', .7)
    K.linha(ab([(.62, -.405), (.50, -.385), (.38, -.35), (.30, -.33)], 6), [.010, .016, .012, .004], '#4a2415', .7)
    for i in range(4): K.peca(mo.fita(ab([(.10 - i * .05, -.33 + i * .01), (.08 - i * .05, -.44), (.11 - i * .05, -.55 + .03 * i)], 6), [.05, .045, .008]), p, .012, 'concha', .006, tomba=0)
    from classico_c import membro, punho_; A_ = T.em(0, 0, 1); membro(A_, [(.300, .02), (.240, .115), (.165, .205)], [.085, .070, .050], c, .024, sombra=s, lado=1)
    # the crook, before all; a hand of knots round it
    T.peca(mo.fita([(.115, -.05), (.150, .33)], .022), '#8a5a30', .026, 'pedra', .0040, 0, .006, .010)
    T.peca(mo.fita(np.vstack([[(.150, .32)], mo.espiral(.118, .362, .040, .022, -.3, .70, 24)]), [.022, .021, .017]), '#8a5a30', .0262, 'pedra', .0036, 0, .006, .010); punho_(A_, .140, .225, .086, 'mel', .05, z=.030); return pronta(T)


FAZ = dict(zizi=zizi, puzur=puzur, adad=adad, kubau=kubau)
if __name__ == '__main__': banca('classico', FAZ, onde='gente')
