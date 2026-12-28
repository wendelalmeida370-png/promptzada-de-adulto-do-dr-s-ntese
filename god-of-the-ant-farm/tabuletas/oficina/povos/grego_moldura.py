# grego_moldura: the frame, the back and the medallion of the Greek tablets — «o vaso»: fired clay under a band of glossy black glaze, the key
# running up its sides, palmettes and lotuses over the name; the owl on the back; a bronze shield's rim for the force.  python … [moldura verso medalha]
import os, sys; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from carta import *

BARRO, BARRO2, BARRO3 = '#c8682f', '#dd8d4e', '#a24c22'               # (the clay, its lit side, its shade)
NEGRO, NEGRO2, VINHO, BRANCO = '#14100e', '#2a201b', '#7d2027', '#efe0c4'
LISO, FOSCO = .22, .82                                                 # (the glaze shines, the clay does not)


# ------------------------------ paths ------------------------------
def traco(pts, w, fecha=False, reto=True):
    """The outline of a line of even width (square at its corners), as a shape that can be laid."""
    p = skia.Paint(Style=skia.Paint.kStroke_Style, StrokeWidth=float(w), StrokeJoin=skia.Paint.kMiter_Join if reto else skia.Paint.kRound_Join)
    p.setStrokeCap(skia.Paint.kButt_Cap if reto else skia.Paint.kRound_Cap); p.setStrokeMiter(8)
    q = skia.Path(); p.getFillPath(mo.via(pts, fecha), q); return skia.Simplify(q)


def motivo(f, *a, **k):
    """A motif of the workshop (which draws on a canvas) as shapes: → the list of its paths."""
    class Pena:
        def __init__(s): s.v = []
        def drawPath(s, path, p): q = skia.Path(); p.getFillPath(path, q); s.v.append(q)
        def drawRect(s, r, p): q = skia.Path(); q.addRect(r); s.v.append(q)
        def drawCircle(s, x, y, r, p): q = skia.Path(); q.addCircle(x, y, r); s.v.append(q)
    c = Pena(); f(c, skia.Paint(AntiAlias=True), *a, **k); return c.v


def janela_de(x0, y0, x1, y1, r):
    """An opening whose four corners are bitten round, like the panel of a jar."""
    p = []
    for cx, cy, a in ((x0, y0, 90), (x1, y0, 180), (x1, y1, 270), (x0, y1, 360)):
        t = np.radians(np.linspace(a, a - 90, 12)); p.append(np.stack([cx + r * np.cos(t), cy + r * np.sin(t)], 1))
    return np.concatenate(p)


def oval_reto(x0, y0, x1, y1, r):
    q = skia.Path(); q.addRoundRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), r, r); return q


def oval_pts(x0, y0, x1, y1, r):
    """The same opening with round corners, as points."""
    return np.concatenate([bola(x, y, r, n=25)[i * 6:i * 6 + 7] for i, (x, y) in enumerate(((x1 - r, y1 - r), (x0 + r, y1 - r), (x0 + r, y0 + r), (x1 - r, y0 + r)))])


def chave(x0, y0, x1, y1, n, w, em_pe=False):
    """The running key between two lines, n hooks: one unbroken line. em_pe: running up instead of along."""
    L, h = (y1 - y0, x1 - x0) if em_pe else (x1 - x0, y1 - y0); u = L / n; a = w / 2
    for i in range(n):
        o = i * u; b = u - w * 1.9; f = lambda s, t: (o + a + s * b, a + t * (h - w))
        P = np.array([f(0, 0), f(0, 1), f(1, 1), f(1, .34), f(.45, .34), f(.45, .66)]); yield (P[:, ::-1] if em_pe else P) + [x0, y0]
    yield np.array([(0, a), (L, a)] if not em_pe else [(a, 0), (a, L)]) + [x0, y0]


# ------------------------------ the frame ------------------------------
JAN = janela_de(.0635, .3900, .9365, 1.3365, .030)


def moldura():
    T = nova_moldura(BARRO, 11, FOSCO); arde = []
    T.mancha(caixa(-1, -1, 2, 2), (BARRO2, BARRO3, (.30, 1.4), (.72, 0)), .55)
    T.forma(caixa(-.1, -.1, 1.1, 1.5), None, 0, 0, .01)
    # the body: the glazed band all round, a lip of bare clay outside it
    T.forma(oval_reto(.0065, .0065, .9935, 1.3935, .050), NEGRO, .0040, .0026, .010, LISO, tom=0)
    # the key up both sides, in clay left bare, standing a hair over the glaze
    for x in (.0125, .9500):
        for P in chave(x, .2320, x + .0375, 1.2920, 22, .0066, True):
            q = traco(P if x < .5 else P * [-1, 1] + [x * 2 + .0375, 0], .0066); T.forma(q, BARRO2, .0056, .0014, .004, FOSCO, tom=0); arde.append(q)
    # the tongues over the top
    n = 34
    for i in range(n):
        x = .0700 + (i + .5) * .860 / n; q = cv([(x - .0092, 1.3830), (x + .0092, 1.3830), (x + .0098, 1.3640), (x, 1.3500), (x - .0098, 1.3640)], 5)
        T.forma(q, (VINHO if i % 2 else BARRO2), .0052, .0022, .008, .5 if i % 2 else FOSCO, tom=0)
    # the panels: the chain, the name on pale clay, the power on glaze
    T.forma(caixa(.0635, .3345, .9365, .3850), BARRO, .0030, .0008, .004, FOSCO, tom=0)
    corrente(T, .0635, .9365, .3375, .3830, 10)
    T.forma(oval_reto(.0600, .2230, .9400, .3300, .012), NEGRO, .0036, .0010, .004, LISO, tom=0)
    T.forma(oval_reto(.0655, .2285, .9345, .3245, .009), '#d99a5c', .0075, .0032, .010, .78, tom=0)
    for g in (.0060, .0095):                                          # (a thin double line round the name)
        T.forma(traco(oval_pts(.0655 + g, .2285 + g, .9345 - g, .3245 - g, .006), .0011, True), NEGRO, .0110, .0004, .001, LISO, tom=0)
    T.forma(oval_reto(.0600, .0640, .9400, .2125, .012), BARRO2, .0052, .0020, .006, FOSCO, tom=0)
    T.forma(oval_reto(.0680, .0720, .9320, .2045, .008), '#191310', .0025, .0012, .006, .30, tom=0)
    for x in (.0315, .9685): roseta_(T, x, .2055, .0195); folhagem_pe(T, x)
    # the foot: running waves toward the gem, and the setting that waits for it
    for s in (1, -1):
        for q in motivo(mo.onda, .380, 0, .0290, 13, .30):
            m = skia.Matrix(); m.setScale(s, 1); m.postTranslate(.5 - s * .4330, .0205); q.transform(m)
            lado = caixa(.0670, .016, .4600, .056) if s > 0 else caixa(.5400, .016, .9330, .056)
            with T.dentro(lado): T.forma(q, BARRO2, .0050, .0012, .004, FOSCO, tom=0)
    x, y, r = PEDRA_RARA
    T.forma(bola(x, y, r + .0125, n=60), NEGRO, .0042, .0010, .004, LISO, tom=0); T.ouro(bola(x, y, r + .0072, n=60), .0070, .0040, .0060)
    T.forma(bola(x, y, r, n=60), '#100b09', .0012, 0, .004, .4, tom=0); arde.append(traco(bola(x, y, r - .002, n=60), .004, True))
    # round the opening: a line of clay, then the fillet of metal
    x0, y0, x1, y1 = .0635, .3900, .9365, 1.3365
    T.forma(janela_de(x0 - .0120, y0 - .0045, x1 + .0120, y1 + .0120, .023), NEGRO, .0056, .0012, .004, LISO, tom=0)
    T.ouro(janela_de(x0 - .0092, y0 - .0056, x1 + .0092, y1 + .0092, .0250), .0085, .0040, .0050)
    T.forma(JAN, '#0d0a08', .0010, 0, .004, .5, tom=0); arde.append(traco(janela_de(x0 - .0112, y0 - .0066, x1 + .0112, y1 + .0112, .0235), .0022, True))
    for x, y in ((.0315, 1.3185), (.9685, 1.3185)): roseta_(T, x, y, .0200)
    q = acaba(T, .25, .06, alma=BARRO2); print(grava_moldura(q, 'grego', JAN, arde))


def folhagem_pe(T, x):
    """A palmette standing at the foot of each side, under the key."""
    for parte in (0, 1, 2):
        for q in motivo(mo.palmeta, 0, 0, .112, 5, 0., .50, .10, .15, parte):
            m = skia.Matrix(); m.setTranslate(x, .0640); q.transform(m); T.forma(q, BARRO2 if parte < 2 else VINHO, .0050 + .0006 * parte, .0018, .006, FOSCO, tom=0)
    for s in (-1, 1): T.linha(mo.espiral(x + s * .0110, .0470, .0095, .0020, pi / 2, s * 1.3), [.0036, .0044, .0050], BARRO2, 0)


def roseta_(T, x, y, r):
    T.forma(bola(x, y, r, n=40), BARRO, .0058, .0016, .004, FOSCO, tom=0)
    for i in range(8): a = 2 * pi * i / 8 + pi / 8; T.forma(mo.poe(cv([(r * .28, 0), (r * .62, -r * .23), (r * .90, 0), (r * .62, r * .23)], 5), x, y, a), NEGRO, .0068, .0014, .004, LISO, tom=0)
    T.ouro(bola(x, y, r * .27), .0078, .0022, .0035)


def corrente(T, x0, x1, y0, y1, n):
    """Palmettes and lotuses by turns, joined by a looping stem."""
    u = (x1 - x0) / n; h = y1 - y0; t = np.linspace(0, 1, 40 * n)
    for s in (-1, 1): T.linha(np.stack([x0 + t * (x1 - x0), y0 + h * .10 + s * h * .050 * np.cos(t * n * pi * 2)], 1), .0030, NEGRO)
    for i in range(2 * n + 1):
        x = x0 + i * u / 2; lo = i % 2 == 0
        for parte in ((0, 1) if lo else (0, 1, 2)):
            fs = motivo(mo.lotus, 0, 0, h * .84, 0., parte) if lo else motivo(mo.palmeta, 0, 0, h * .88, 9, 0., 2.7, .9, .155, parte)
            for q in fs:
                m = skia.Matrix(); m.setTranslate(x, y0 + h * .12); q.transform(m)
                with T.dentro(caixa(x0, y0 - .004, x1, y1 + .002)):
                    T.forma(q, VINHO if (parte == 2 or (lo and parte == 0)) else NEGRO, .0040 + .0004 * parte, .0016, .005, LISO, tom=0)


# ------------------------------ the back ------------------------------
def coruja(T, x, y, k):
    """The owl, her wings lifted, looking you in the face. (0, 0) between her feet; 1 high from claw to horn."""
    L = T.em(x, y, k); ln = (.0080, NEGRO); fio = lambda P, w=.0065, c=NEGRO: L.linha(P, w, c, .5, pontas=(1, 1))
    for v in (False, True):
        A = L.em(0, 0, 1, 0, v)
        asa(A, (.14, .58), (.38, .86), (.47, 1.06), (-1.50, .98), (.32, .40, .335), (6, 7), dict(rem=[BARRO, BARRO2], ponta=NEGRO2, cob=[BARRO2, BRANCO], cob2=[VINHO], braco=BARRO2, fio=NEGRO, raque=NEGRO), .006, 1.0, (.0060, NEGRO), True, (.0, -.20))
    # the tail, the legs in their down, the claws on a branch of olive
    for i in (-2, 2, -1, 1, 0): pena(L, (i * .030, .22), -pi / 2 + i * .13, .24, .062, (BARRO2, BARRO)[abs(i) % 2], .010 - .001 * abs(i), 0, ln, VINHO, NEGRO)
    r = ab([(-.62, .030), (-.30, .045), (0, .020), (.32, .040), (.62, .015)], 10); L.forma(mo.fita(r, [.020, .034, .036, .032, .018]), BARRO3, .012, .006, .014, linha=ln)
    for f, a, c in ((.05, 2.6, 0), (.10, -2.6, 1), (.18, 2.2, 1), (.24, -2.2, 0), (.76, .9, 0), (.82, -.9, 1), (.90, .55, 1), (.95, -.5, 0)):
        p = r[int(f * (len(r) - 1))]; q = mo.poe(cv([(0, 0), (.06, .024), (.15, 0), (.06, -.024)], 6), p[0], p[1], a); L.forma(q, (BARRO2, BARRO)[c], .010, .003, .012, linha=(.006, NEGRO)); fio(mo.poe([(.01, 0), (.12, 0)], p[0], p[1], a), .0045)
    for f, s in ((.14, -1), (.86, 1)): p = r[int(f * (len(r) - 1))]; L.ouro(bola(p[0], p[1] - .052, .024, .031), .014, .008, .02, linha=(.006, NEGRO))
    C = cv([(-.175, .60), (-.200, .44), (-.150, .25), (-.060, .135), (.060, .135), (.150, .25), (.200, .44), (.175, .60), (0, .68)], 10)
    for s in (-1, 1):
        L.forma(cv([(s * .035, .22), (s * .040, .12), (s * .075, .070), (s * .125, .12), (s * .140, .24)], 8), BARRO2, .017, .008, .03, linha=ln)
        for d in (-.036, 0, .036): L.ouro(mo.fita(ab([(s * .080 + d * .6, .085), (s * .080 + d, .050), (s * .080 + d * 1.15, .012)], 6), [.026, .026, .006]), .021, .006, .010, linha=(.0055, NEGRO))
    L.forma(C, BARRO2, .020, .012, .10, linha=ln)
    # the breast: rows of small feathers, each with its dark drop
    with L.dentro(C):
        for j in range(8, -1, -1):
            for i in range(-4, 5):
                a, b = (i + .5 * (j % 2)) * .062, .20 + (8 - j) * .050 + abs(i) * .006
                L.forma(cv([(a - .030, b + .040), (a - .027, b + .006), (a, b - .022), (a + .027, b + .006), (a + .030, b + .040)], 6), (BARRO2, BRANCO)[(i + j) % 2 == 0], .026 - .0006 * (8 - j), .004, .014, linha=(.0050, NEGRO))
                L.mancha(mo.fita([(a, b + .026), (a, b - .006)], [.004, .013]), NEGRO)
    # the head: horns, the two round faces, the great eyes, the beak
    H = cv([(-.205, .775), (-.200, .655), (-.130, .560), (0, .530), (.130, .560), (.200, .655), (.205, .775), (.215, .940), (.120, .870), (0, .850), (-.120, .870), (-.215, .940)], 8); L.forma(H, BARRO, .030, .010, .05, linha=ln)
    with L.dentro(H):
        for i in range(-6, 7):
            for j in range(3): fio([(i * .030 + .012 * j, .85 - .030 * j + abs(i) * .012), (i * .027 + .012 * j, .822 - .030 * j + abs(i) * .012)], [.009, .003])
    for s in (-1, 1):
        o = (s * .097, .705); L.forma(bola(*o, .098, n=40), BRANCO, .037, .006, .03, linha=ln)
        for i in range(26): a = 2 * pi * i / 26; fio([(o[0] + cos(a) * .068, o[1] + sin(a) * .068), (o[0] + cos(a) * .091, o[1] + sin(a) * .091)], [.0035, .0075])
        L.forma(bola(*o, .064, n=40), NEGRO, .042, .004, .012, asp=.2); L.ouro(bola(*o, .054, n=40), .043, .008, .03); L.forma(bola(*o, .029, n=30), NEGRO, .049, .007, .02, asp=.10, tom=0); L.mancha(bola(o[0] - .011, o[1] + .012, .0085), '#fff4dc')
        b = ab([(0, .752), (s * .055, .812), (s * .125, .846), (s * .205, .920)], 8); L.forma(mo.fita(b, [.030, .046, .042, .006]), BARRO2, .047, .006, .018, linha=ln)
    L.forma(cv([(-.030, .735), (.030, .735), (.026, .680), (0, .612), (-.026, .680)], 7), NEGRO, .050, .012, .03, asp=.2); L.linha([(0, .725), (0, .650)], [.004, .008, .002], BARRO2)


def verso():
    T = nova_moldura(BARRO, 23, FOSCO); X, Y = .5, .7
    T.mancha(caixa(-1, -1, 2, 2), (BARRO2, BARRO3, (.35, 1.3), (.72, .1)), .5); T.forma(caixa(-.1, -.1, 1.1, 1.5), None, 0, 0, .01)
    T.forma(oval_reto(.0065, .0065, .9935, 1.3935, .050), NEGRO, .0040, .0026, .010, LISO, tom=0)
    w = .0098; N = 24
    for x in (.0190, .9270):
        for P in chave(x, .0780, x + .0540, 1.3220, N, w, True): T.forma(traco(P if x < .5 else P * [-1, 1] + [x * 2 + .0540, 0], w), BARRO2, .0056, .0016, .005, FOSCO, tom=0)
    for y in (.0190, 1.3270):
        for P in chave(.0780, y, .9220, y + .0540, 16, w): T.forma(traco(P if y < .5 else P * [1, -1] + [0, y * 2 + .0540], w), BARRO2, .0056, .0016, .005, FOSCO, tom=0)
    for x in (.046, .954):
        for y in (.046, 1.354): roseta_(T, x, y, .0280)
    T.ouro(oval_reto(.0840, .0840, .9160, 1.3160, .006), .0062, .0030, .005); T.forma(oval_reto(.0905, .0905, .9095, 1.3095, .004), BARRO, .0030, .0010, .004, FOSCO, tom=0)
    # palmettes grown out of the corners, above and below the disc
    for cy, s in ((1.3095, -1), (.0905, 1)):
        for v in (False, True): canto(T, .0905 if not v else .9095, cy, v, s)
        ramo_meio(T, X, cy, s)
    R = .400; T.forma(bola(X, Y, R + .018, n=160), BARRO2, .0050, .0014, .006, FOSCO, tom=0); T.forma(bola(X, Y, R + .008, n=160), NEGRO, .0070, .0040, .014, LISO, tom=0)
    ondas(T, X, Y, R - .048, R - .006, 24); T.ouro(bola(X, Y, R - .052, n=160), .0085, .0032, .005); T.forma(bola(X, Y, R - .058, n=160), NEGRO, .0040, 0, .02, LISO, tom=0)
    coruja(T, X, Y - .275, .590); q = acaba(T, 0, .06); grava_verso(q, 'grego')


def canto(T, x, y, v, s):
    """A corner's spray: a volute, and the palmette that opens from it toward the middle."""
    a = pi / 4 if s > 0 else -pi / 4; L = T.em(x, y, 1, 0, v); f = lambda P, w: L.forma(mo.fita(P, w), NEGRO, .0044, .0018, .006, asp=LISO, tom=0)
    for parte in (0, 1, 2):
        for q in motivo(mo.palmeta, .040, s * .040, .150, 9, a - pi / 2, 1.75, .8, .16, parte): L.forma(q, NEGRO if parte < 2 else VINHO, .0044 + .0005 * parte, .0022, .008, asp=LISO, tom=0)
    f(mo.bez((.012, s * .012), (.10, s * .006), (.22, s * .020), (.300, s * .024)), [.012, .008, .005]); f(mo.bez((.012, s * .012), (.006, s * .10), (.020, s * .20), (.024, s * .280)), [.012, .008, .005])
    f(mo.espiral(.300, s * .048, .024, .005, -s * pi / 2, s * 1.35), [.005, .006, .008]); f(mo.espiral(.048, s * .280, .024, .005, pi, -s * 1.35), [.005, .006, .008])


def ramo_meio(T, x, y, s):
    for parte in (0, 1):
        for q in motivo(mo.lotus, x, y + s * .020, .125, 0 if s > 0 else pi, parte): T.forma(q, VINHO if parte == 0 else NEGRO, .0044 + .0005 * parte, .0022, .008, LISO, tom=0)


def ondas(T, X, Y, r0, r1, n, ouro=None):
    """Running waves round a ring, all thrown the same way."""
    poe_ = (lambda q: T.ouro(q, .0045, .0040, .0050)) if ouro else lambda q: T.forma(q, BARRO2, .0092, .0020, .006, FOSCO, tom=0)
    h = r1 - r0; u = 2 * pi * (r0 + h * .5) / n
    for q in motivo(mo.onda, u, 0, h, 1, .42)[1:2]:  # (one of them, whole)
        P = np.array([(p.x(), p.y()) for p in [q.getPoint(i) for i in range(q.countPoints())]])
        for i in range(n): a = pi / 2 - (P[:, 0] / u + i) * 2 * pi / n; r = r0 + P[:, 1]; poe_(np.stack([X + r * np.cos(a), Y + r * np.sin(a)], 1))
    a = np.linspace(0, 2 * pi, 200); poe_(traco(np.stack([X + (r0 + h * .05) * np.cos(a), Y + (r0 + h * .05) * np.sin(a)], 1), h * .13, True))


# ------------------------------ the medallion ------------------------------
def medalha():
    T = nova_medalha(FOLHA_OURO, 5); c = .12; T.forma(bola(c, c, .112, n=120), NEGRO, 0, .001, .004, .4, tom=0)
    T.ouro(bola(c, c, .111, n=120), .004, .0050, .008); T.forma(bola(c, c, .1015, n=120), '#4a2c12', .0030, .0005, .003, .5, tom=0)
    # the rim beaten in running waves, between two bright lips
    ondas(T, c, c, .0835, .1005, 20, 'ouro')
    T.ouro(bola(c, c, .0835, n=120), .0060, .0040, .0045); T.forma(bola(c, c, .0760, n=120), '#0f0b0a', .0015, .0030, .030, .20, tom=0)
    q = acaba(T, 0, .05); grava_medalha(q, 'grego')


if __name__ == '__main__':
    for k in [a for a in sys.argv[1:] if not a.startswith('--')] or ['moldura', 'verso', 'medalha']: globals()[k]()
