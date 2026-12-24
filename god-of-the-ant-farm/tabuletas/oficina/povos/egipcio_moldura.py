# egipcio_moldura: what every Egyptian tablet wears — the frame (gilt and gessoed wood: two bound papyrus stems, the cavetto, the winged disc, the
# two plates), the back (the great scarab lifting the disc in a night of stars) and the medallion of the force (two cobras round a lapis field).
#   bash py.sh oficina/povos/egipcio_moldura.py [moldura] [verso] [medalha]        (with no name: the three)
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from carta import *
from egipcio_fim import acaba                                        # (the finish of the whole people)
from egipcio_plano import AZUL, GESSO, VERM, OURO, TURQ, OCRE, VERDE, TINTA, VERDE2, AZUL2, OCRE2, VERM2, lotus, botao
from egipcio_plano import umbela

NOITE, PAPEL = '#16295a', '#ecdcb4'                                   # (the lapis of the deep fields; the calm papyrus of the plate of the name)
CORES = (AZUL, VERM, TURQ, OCRE)


def blocos(T, x0, y0, x1, y1, n, deitado=True, z=.004, cores=CORES, ar=.12):
    """Blocks of colour between white bars, as on every painted wall: n of them, along x (deitado) or along y. → the dark seams, that can glow."""
    T.forma(caixa(x0, y0, x1, y1), TINTA, z, .0008, .003, tom=0); fendas = []
    for i in range(n):
        a, b = i / n, (i + 1) / n; m = ar / n
        q = (x0 + (x1 - x0) * (a + m), y0 + .0025, x0 + (x1 - x0) * (b - m), y1 - .0025) if deitado else (x0 + .0025, y0 + (y1 - y0) * (a + m), x1 - .0025, y0 + (y1 - y0) * (b - m))
        c = cores[i % len(cores)]; T.forma(caixa(*q), GESSO if c == 'w' else c, z + .0016, .0022, .006, tom=0)
        if i: f = (x0 + (x1 - x0) * (a - m), y0, x0 + (x1 - x0) * (a + m), y1) if deitado else (x0, y0 + (y1 - y0) * (a - m), x1, y0 + (y1 - y0) * (a + m)); fendas.append(caixa(*f))
    return fendas


def haste(T, x0, x1, y0, y1, vira=False):
    """One side: three papyrus stems bound together, sheathed in leaves at the foot, tied with gold and colour. → the seams between the stems."""
    w = (x1 - x0) / 3; m = (x0 + x1) / 2; fendas = []
    T.forma(caixa(x0, y0, x1, y1), '#1c3324', .002, .001, .004, tom=0)
    for i, c in enumerate((VERDE, TURQ, VERDE)):
        a = x0 + i * w; T.forma(caixa(a + .0012, y0, a + w - .0012, y1), (mix(c, '#d9e0b0', .22), mix(c, '#101c28', .22), (a, 0), (a + w, 0)), .005, .010, w * .52, tom=0)
        T.linha([(a + w * .34, y0), (a + w * .34, y1)], .0016, mix(c, '#f0ecc4', .65), alfa=.8)
        if i: fendas.append(caixa(a - .0014, y0, a + .0014, y1))
    # the leaves at the foot
    for d, h, c in ((-.36, .115, VERDE2), (.36, .115, VERDE2), (0, .15, VERDE)):
        X = m + d * (x1 - x0); r = .017
        with T.dentro(caixa(x0 - .001, y0 - .02, x1 + .001, y0 + .3)): T.forma(cv([(X - r, y0 - .01), (X - r * .96, y0 + h * .45), (X, y0 + h), (X + r * .96, y0 + h * .45), (X + r, y0 - .01)], 6), (mix(c, OCRE2, .5), c, (X, y0), (X, y0 + h)),
            .014, .004, .014, linha=(.0024, TINTA))
        T.linha([(X, y0 + .01), (X, y0 + h * .85)], [.0028, .0012], TINTA, .4)
    # the bindings: a band of gold between two of colour
    n = 4
    for j in range(n):
        y = y0 + .245 + j * (y1 - y0 - .33) / (n - 1)
        for d, h, c in ((-.026, .008, GESSO), (-.0135, .0125, (VERM, AZUL)[j % 2]), (.0135, .0125, (VERM, AZUL)[j % 2]), (.026, .008, GESSO)):
            T.forma(caixa(x0 - .001, y + d - h / 2, x1 + .001, y + d + h / 2), c, .014, .003, .006, linha=(.0018, TINTA), tom=0)
        T.ouro(caixa(x0 - .001, y - .0065, x1 + .001, y + .0065), .016, .004, .007, linha=(.0018, TINTA), tom=0)
    return fendas


def disco_alado(T, x, y, E, r, h):
    """The winged disc: three rows of feathers hung level from the arm, a cobra on each side of the sun. E: half the span; h: the longest feather."""
    for s in (-1, 1):
        L = T.em(x, y, 1, 0, s < 0); n = 15
        braco = lambda f: np.array([r * .72 + (E - r * .72) * f, .010 + .010 * sin(f * pi * .9) - .012 * f * f])
        comp = lambda f: h * (1 - .30 * f - .22 * f ** 4)
        for k, z, cor, pt, lg in ((1., .012, (AZUL, TURQ), OCRE, 1.), (.62, .0165, (VERM,), GESSO, 1.02), (.33, .021, (OCRE2, TURQ), None, 1.)):
            for i in range(n - 1, -1, -1):
                f = (i + .5) / n; a = -pi / 2 + .10 + .62 * f ** 1.6; w = (E - r * .7) / n * 1.16 * lg
                pena(L, braco(f), a, comp(f) * k, w, cor[i % len(cor)], z + (n - i) * .00012, 0, (.0020, TINTA), pt, None, .74, red=.0016, omb=.004)
        L.ouro(mo.fita([braco(f) for f in np.linspace(0, 1, 9)], [.016, .015, .012, .006]), .0245, .003, .007, linha=(.0020, TINTA))
    for s in (-1, 1):                                                 # (the two cobras: their tails under the disc, their hoods out)
        L = T.em(x, y, r, 0, s < 0)
        L.ouro(mo.fita(ab([(.30, -.95), (.85, -1.12), (1.22, -.80), (1.16, -.25), (1.34, .16)], 8), [.20, .24, .30, .46, .40, .18]), .027, .004, .008, linha=(.09, TINTA))
        L.ouro(cv([(1.18, .06), (1.24, .36), (1.44, .46), (1.72, .30), (1.70, .16), (1.42, .08)], 5), .029, .003, .007, linha=(.08, TINTA)); L.mancha(bola(1.44, .29, .06), TINTA)
    T.ouro(bola(x, y, r), .028, .006, .012, linha=(.003, TINTA)); T.forma(bola(x, y, r * .78), ('#cf5a36', '#8f2f1c', (x - r * .25, y + r * .25), r), .031, .009, r * .72, asp=.4, linha=(.002, TINTA), tom=0)
    return bola(x, y, r * .80)


def moldura():
    T = nova_moldura('#d9c596', 3); x0, y0, x1, y1 = JANELA; arde = []
    ln = (.0024, TINTA); b = .009                                     # (b: the bead of bare gessoed wood that runs round the whole tablet)
    T.forma(caixa(-.1, -.1, 1.1, 1.5), '#e2d1a4', 0, 0, .004, tom=0); T.forma(caixa(b, b, 1 - b, 1.4 - b), '#7c2f1f', -.002, .001, .004, tom=0)
    # the sides
    arde += haste(T, b + .002, x0 - .009, y0, 1.312); arde += haste(T, x1 + .009, 1 - b - .002, y0, 1.312)
    # the cornice: the roll, the hollow with its upright leaves, the lintel of gold
    T.forma(caixa(b, 1.300, 1 - b, 1.4 - b), '#ead9ae', .008, .001, .004, tom=0)
    n = 48; u = (1 - 2 * b) / n
    for i in range(n):
        c = (AZUL, VERM, AZUL, VERDE)[i % 4]; X = b + (i + .5) * u; k = .0076
        T.forma([(X - k, 1.330), (X + k, 1.330)] + [(X + k * cos(a), 1.372 + k * 1.2 * sin(a)) for a in np.linspace(0, pi, 9)], (mix(c, '#101626', .30), c, (X, 1.33), (X, 1.375)), .010, .003, .006, linha=(.0018, TINTA), tom=0)
    T.forma(caixa(b, 1.312, 1 - b, 1.330), OCRE, .012, .009, .009, linha=ln, tom=0)
    with T.dentro(caixa(b, 1.31, 1 - b, 1.332)):
      for i in range(33): X = b + (i + .5) * (1 - 2 * b) / 33; T.forma(mo.fita([(X - .006, 1.311), (X + .006, 1.331)], .0075, (0, 0)), (VERM, AZUL, GESSO)[i % 3], .0125, .009, .009, tom=0)
    # the plates: papyrus for the name, lapis for the power; coloured blocks round them
    N, P = NOME, PODER; q = .007
    T.forma(caixa(b, P[1] - q, 1 - b, y0 - .002), '#3b1b14', .001, .001, .004, tom=0)
    arde += blocos(T, b + .002, P[1] - q, N[0] - q - .003, y0 - .004, 9, False, .004, (AZUL, GESSO, VERM, GESSO, TURQ, GESSO))
    arde += blocos(T, N[2] + q + .003, P[1] - q, 1 - b - .002, y0 - .004, 9, False, .004, (AZUL, GESSO, VERM, GESSO, TURQ, GESSO))
    for R, cor, z in ((N, (PAPEL, '#dcc48e', ((N[0] + N[2]) / 2, (N[1] + N[3]) / 2), .55), .010), (P, ('#1c3470', '#12224c', ((P[0] + P[2]) / 2, (P[1] + P[3]) / 2), .55), .008)):
        T.ouro(caixa(R[0] - q, R[1] - q, R[2] + q, R[3] + q), .012, .003, .004, linha=ln, tom=0)
        T.forma(caixa(R[0] + .001, R[1] + .001, R[2] - .001, R[3] - .001), cor, z - .004, .0005, .003, linha=(.0030, TINTA), asp=.62, tom=0)
        T.risco(caixa(R[0] + .010, R[1] + .010, R[2] - .010, R[3] - .010), .0022, '#a4452c' if R is N else '#c9983f', .25)
    # the foot: blocks of colour, and the setting of the gem between two lotuses
    X, Y, r = PEDRA_RARA; arde += blocos(T, b + .002, b + .002, X - .098, P[1] - q - .004, 10, True, .003); arde += blocos(T, X + .098, b + .002, 1 - b - .002, P[1] - q - .004, 10, True, .003, CORES[::-1])
    T.forma(caixa(X - .096, b, X + .096, P[1] - q - .002), NOITE, .002, .001, .004, tom=0)
    for s in (-1, 1): lotus(T.em(X + s * .026, Y, .062, -s * pi / 2), 'azul' if s < 0 else 'azul', 7, .52)
    T.ouro(bola(X, Y, r * 1.28), .014, .006, .010, linha=(.003, TINTA)); T.forma(bola(X, Y, r * .92), '#1a1210', .006, .000, .004, linha=(.002, TINTA), tom=0)
    # the fillet round the window: gold, over a groove that can glow
    jan = caixa(x0, y0, x1, y1); T.forma(une(caixa(x0 - .012, y0 - .001, x0, 1.312), caixa(x1, y0 - .001, x1 + .012, 1.312)), TINTA, .003, 0, .003, tom=0)
    for a in (caixa(x0 - .009, y0, x0 + .004, 1.316), caixa(x1 - .004, y0, x1 + .009, 1.316), caixa(x0 - .009, y0 - .001, x1 + .009, y0 + .009), caixa(x0 - .009, 1.303, x1 + .009, 1.314)): T.ouro(a, .016, .005, .006, linha=ln, tom=0)
    # the winged disc before the cornice, hanging a hand's breadth into the picture
    d = disco_alado(T, .5, 1.330, .275, .039, .076); arde.append(d)
    J = skia.Op(mo.via(caixa(x0 + .004, y0 + .009, x1 - .004, 1.303), True), _asas(.5, 1.330, .275, .039, .076), skia.PathOp.kDifference_PathOp)
    print(grava_moldura(acaba(T, .8, sujo=.05), 'egipcio', J, arde))


def _asas(x, y, E, r, h):
    """The outline of the winged disc, a hair within it: what it covers is not window."""
    q = une(bola(x, y, r + .001))
    for s in (-1, 1):
        n = 24; f = np.linspace(0, 1, n); a = -pi / 2 + .10 + .62 * f ** 1.6; X = r * .72 + (E - r * .72) * f; c = h * (1 - .30 * f - .22 * f ** 4) - .003
        baixo = np.stack([X + np.cos(a) * c, .010 + .010 * np.sin(f * pi * .9) - .012 * f * f + np.sin(a) * c], 1); q = une(q, mo.poe(np.vstack([[(0, .03)], [(E, .03)], baixo[::-1], [(0, -r * .6)]]), x, y, 0, 1, s < 0))
        q = une(q, T_poe(mo.fita(ab([(.30, -.95), (.85, -1.12), (1.22, -.80), (1.16, -.25)], 8), [.22, .26, .32, .48]), x, y, r, s < 0))
    return q


def T_poe(p, x, y, k, vira): m = skia.Matrix(); m.setAll(-k if vira else k, 0, x, 0, k, y, 0, 0, 1); q = skia.Path(); p.transform(m, q); return q


# ------------------------------ the back ------------------------------
def estrela(T, x, y, r, z=.001, g=0., metal=True, cor=OCRE2):
    P = [(x + r * (1 if k % 2 == 0 else .38) * cos(pi / 2 + g + k * pi / 5), y + r * (1 if k % 2 == 0 else .38) * sin(pi / 2 + g + k * pi / 5)) for k in range(10)]
    T.ouro(P, z, .004, r * .35, linha=(r * .10, '#0c1636')) if metal else T.forma(P, cor, z, .003, r * .35, linha=(r * .10, '#0c1636'))


def escaravelho(L, z=.012, corpo=(AZUL2, '#16295a'), peito=(TURQ, '#1c5560'), ln=(.012, TINTA)):
    """The great beetle from above, a unit from its rump to the rim of its head: ribbed wing cases, the shield, the toothed head, six feet."""
    ouro = '#e9b956'
    for s in (-1, 1):
        for P, W in (([(s * .22, .72), (s * .37, .86), (s * .37, 1.04), (s * .285, 1.20)], [.075, .070, .080, .046]), ([(s * .24, .52), (s * .47, .56), (s * .56, .40), (s * .60, .26)], [.070, .062, .060, .034]),
            ([(s * .20, .24), (s * .43, .16), (s * .40, -.06), (s * .30, -.24)], [.075, .066, .064, .034])):
            c = ab(P, 10); f = mo.fita(c, W); L.forma(f, corpo[1], z, .008, .03 * L.k, linha=ln)
            for k in range(13, len(c) - 3, 4): t = c[k + 1] - c[k - 1]; t /= hypot(*t); m_ = np.array([-t[1], t[0]]) * s; L.forma([c[k] + m_ * .02 - t * .02, c[k] + m_ * .075, c[k] + m_ * .02 + t * .02], corpo[1], z - .001, .002, .01 * L.k,
                linha=(.008, TINTA))
            L.linha(c[6:-4], [.010, .014, .006], ouro)
    caso = cv([(0, .0), (-.17, .035), (-.285, .19), (-.305, .38), (-.265, .56), (-.12, .605), (0, .61), (.12, .605), (.265, .56), (.305, .38), (.285, .19), (.17, .035)], 8)
    L.forma(caso, (corpo[0], corpo[1], (-.08, .42), .42), z + .004, .034 * min(1, L.k * 2), .26 * L.k, linha=ln, asp=.42)
    with L.dentro(caso):
        for s in (-1, 1):
            for q in (.075, .15, .222): L.linha(ab([(s * q * .75, .60), (s * q * 1.12, .34), (s * q * .72, .05)], 10), [.010, .014, .006], ouro, .45)
        L.linha([(0, .61), (0, .0)], .016, ouro, .7)
    esc = cv([(0, .60), (-.16, .595), (-.275, .565), (-.30, .66), (-.225, .775), (-.10, .815), (0, .82), (.10, .815), (.225, .775), (.30, .66), (.275, .565), (.16, .595)], 8)
    L.forma(esc, (peito[0], peito[1], (-.06, .73), .30), z + .010, .024 * min(1, L.k * 2), .12 * L.k, linha=ln, asp=.42)
    with L.dentro(esc):
        L.linha(ab([(-.30, .592), (-.16, .624), (0, .632), (.16, .624), (.30, .592)], 8), .020, ouro, .4)
        for s in (-1, 1): L.linha(ab([(s * .05, .67), (s * .13, .70), (s * .20, .67)], 6), [.004, .012, .004], ouro, .4)
    dentes = [(-.150, .80)] + [p for i in range(7) for p in ((-.150 + i * .05 - (.0 if i else .0), .885 + .042 * sin(pi * i / 6)), (-.125 + i * .05, .868 + .042 * sin(pi * min(i + .5, 6) / 6)))][:-1] + [(.150, .80)]
    L.forma(dentes, (corpo[0], corpo[1], (-.03, .86), .16), z + .014, .014 * min(1, L.k * 2), .05 * L.k, linha=ln, asp=.42)
    for s in (-1, 1): L.forma(bola(s * .118, .822, .022, .018), ouro, z + .020, .006, .02 * L.k, linha=(.008, TINTA)); L.mancha(bola(s * .118, .822, .009), TINTA)


def anel_eterno(L, r=.1):
    """The ring without end on its bar."""
    L.ouro(mo.fita([(-r * 1.25, -r * 1.16), (r * 1.25, -r * 1.16)], r * .28), .012, .004, .010, linha=(r * .09, TINTA)); L.ouro(bola(0, 0, r), .014, .006, r * .3 * L.k, linha=(r * .09, TINTA))
    L.forma(bola(0, 0, r * .60), VERM, .012, .008, r * .5 * L.k, linha=(r * .08, TINTA), asp=.4)


def livres(w, h, desenha, pontos, r):
    """Which of these points have nothing drawn within r of them: the drawing is made once, small, only to know where it is."""
    D = Tela(w, h, int(w * 300), int(h * 300), '#000000', 1, False, False, 1); desenha(D); A = np.concatenate([D.sup[k].makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3 - k] for k in (0, 1)], 2); H, W = A.shape[:2]
    d = nd.distance_transform_edt(A.max(2) == 0) * w / W; return [p for p in pontos if d[min(H - 1, max(0, int((1 - p[1] / h) * H))), min(W - 1, max(0, int(p[0] / w * W)))] > r]


def _borda(T):
    """The back's border: gessoed wood, blocks of colour between white, a line of gold, a gilt nail at each corner."""
    H = 1.4; ln = (.0026, TINTA); fora = lambda k: une(caixa(-.1, -.1, 1.1, k), caixa(-.1, H - k, 1.1, H + .1), caixa(-.1, -.1, k, H + .1), caixa(1 - k, -.1, 1.1, H + .1))
    T.forma(fora(.066), TINTA, .006, .001, .004, tom=0); T.ouro(fora(.063), .010, .004, .005, tom=0); T.forma(fora(.053), TINTA, .008, .001, .003, tom=0); c8 = (AZUL, GESSO, VERM, GESSO, TURQ, GESSO, OCRE, GESSO)
    for y in (.014, H - .050): blocos(T, .053, y, .947, y + .036, 21, True, .008, c8, .10)
    for x in (.014, .950): blocos(T, x, .053, x + .036, H - .053, 31, False, .008, c8, .10)
    for x in (.032, .968):
        for y in (.032, H - .032): T.forma(caixa(x - .019, y - .019, x + .019, y + .019), NOITE, .010, .002, .005, linha=ln, tom=0); T.ouro(bola(x, y, .0125), .013, .006, .012, linha=(.0022, TINTA))
    T.forma(fora(.010), '#e2d1a4', .012, .003, .008, tom=0)


def _khepri(T):
    """The beetle lifts the disc, its wings bent up round it; under its hind feet the ring without end, and the lotus."""
    dx, dy, dr = .5, 1.105, .112; ln = (.0026, TINTA)
    cw = dict(rem=[TURQ, AZUL2], ponta='#0f1734', ponta1=OCRE, ponta1_de=.80, cob=[VERM], cob2=[OCRE2, TURQ], braco='#24497f', fio='#e6c27a', raque='#e6c27a')
    for s in (-1, 1):
        L = T.em(.5, .640, 1., 0, s < 0); L.z0 = .006
        asa(L, (.100, .030), (.218, .115), (.232, .500), (-1.30, 1.05), (.215, .205, .195), (11, 14), cw, .010, .92, (.0032, TINTA), True, (.10, .22))
    for i in range(48):
        a = 2 * pi * i / 48; r1 = dr * (1.55 if i % 2 == 0 else 1.32)
        if sin(a) > -.35: T.linha([(dx + dr * 1.10 * cos(a), dy + dr * 1.10 * sin(a)), (dx + r1 * cos(a), dy + r1 * sin(a))], [.0070, .0015], FOLHA_OURO, .4)
    T.ouro(bola(dx, dy, dr, n=64), .026, .010, .020, linha=(.004, TINTA)); T.forma(bola(dx, dy, dr * .80, n=64), ('#d8643a', '#8c2c1b', (dx - .02, dy + .025), dr), .030, .022, dr * .78, asp=.38, linha=(.003, TINTA), tom=0)
    for i in range(24): a = 2 * pi * i / 24; T.ouro(bola(dx + dr * .905 * cos(a), dy + dr * .905 * sin(a), .0056), .038, .003, .005, linha=(.0016, TINTA))
    L = T.em(.5, .515, .430); L.z0 = .012; escaravelho(L, .014)
    anel_eterno(T.em(.5, .375, .60), .1); T.linha(ab([(.5, .118), (.5, .305)]), .010, VERDE, .5)
    for s in (-1, 1):
        T.linha(ab([(.5, .125), (.5 + s * .06, .19), (.5 + s * .175, .245)], 10), .008, VERDE, .5); T.linha(ab([(.5, .118), (.5 + s * .09, .135), (.5 + s * .245, .160)], 10), .008, VERDE, .5)
        q = T.em(.5 + s * .170, .238, .105, -s * .42); q.z0 = .004; lotus(q, 'azul', 9); q = T.em(.5 + s * .243, .158, .115, -s * 1.05); q.z0 = .004; botao(q, 'branco')
    q = T.em(.5, .185, .135); q.z0 = .008; lotus(q, 'branco', 9); T.forma(mo.fita([(.480, .122), (.520, .122)], .022), VERM, .010, .003, .008, linha=ln)


def verso():
    T = nova_moldura(NOITE, 7); T.mancha(caixa(-1, -1, 2, 2), ('#24438c', '#101f4a', (.5, .80), .85)); g = np.random.default_rng(4)
    P = [(.5 + (j - 5) * .084 + (0 if i % 2 == 0 else .042), .112 + i * .0785) for i in range(16) for j in range(11 if i % 2 == 0 else 10)]
    for k, (x, y) in enumerate(livres(1., 1.4, lambda D: (_borda(D), _khepri(D)), P, .026)): estrela(T, x, y, .0165 + .004 * (k * 7 % 3 == 0), .001, g.normal(0, .10))
    _borda(T); _khepri(T); print(grava_verso(acaba(T, .7, sujo=.05), 'egipcio') and 'verso')


# ------------------------------ the medallion ------------------------------
CAPELO = [(-.10, -.66), (-.52, -.22), (-.62, .20), (-.40, .58), (-.16, .70), (.16, .70), (.40, .58), (.62, .20), (.52, -.22), (.10, -.66)]   # (the cobra's hood, open)
FACE = [(-.30, .46), (-.30, .78), (-.12, 1.00), (.18, 1.02), (.46, .93), (.60, .80), (.58, .66), (.40, .57), (.24, .46)]                      # (its blunt head, in profile, looking out of the ring)


def medalha():
    T = nova_medalha('#16295a', 4); c = .12; ln = (.0022, TINTA); R, r = .0985, .0745
    T.ouro(bola(c, c, .105, n=96), .002, .003, .004, tom=0); T.forma(bola(c, c, .1035, n=96), '#22407c', .003, 0, .002, linha=(.0015, TINTA), tom=0)
    # the two serpents that make the ring: crossed below, reared above
    for s in (-1, 1):
        L = T.em(c, c, 1, 0, s < 0); t = np.linspace(-pi / 2 - .30, pi / 2 - .62, 40); P = np.stack([np.cos(t) * .0890, np.sin(t) * .0890], 1)
        corpo = mo.fita(P, lambda u: .006 + .0125 * min(1, u * 3.2)); L.ouro(corpo, .008 + (.001 if s > 0 else 0), .007, .008, linha=ln, tom=0)
        with L.dentro(corpo):
            for i in range(3, 39, 2): a = t[i]; L.linha([(cos(a - .03) * .081, sin(a - .03) * .081), (cos(a + .03) * .089, sin(a + .03) * .089), (cos(a - .03) * .097, sin(a - .03) * .097)], .0016, '#6b3c16', .6)
        # the hood and the head, turned to the sun between them
        q = L.em(.0560, .0700, .0345, .50); q.ouro(cv(CAPELO, 6), .012, .008, .009, linha=(.07, TINTA), tom=0)
        for k, w, y in ((TURQ, .70, -.14), (VERM, .82, .08), (AZUL2, .72, .30)): q.forma(mo.fita(ab([(-w / 2, y + .04), (0, y - .03), (w / 2, y + .04)], 5), .15, (0, 0)), k, .019, .002, .003, tom=0)
        q.ouro(cv(FACE, 6), .021, .007, .008, linha=(.07, TINTA), tom=0); q.mancha(bola(.20, .84, .085), TINTA); q.linha(ab([(.62, .71), (.42, .69), (.22, .74)], 4), .045, TINTA)
    T.ouro(bola(c, c + .094, .0190), .016, .004, .005, linha=ln, tom=0); T.forma(bola(c, c + .094, .0132), ('#d8643a', '#8c2c1b', (c - .003, c + .098), .015), .019, .006, .012, asp=.4, tom=0)
    # the field: calm lapis, one breath of light in its middle
    T.ouro(bola(c, c, r + .0050, n=96), .010, .004, .004, linha=ln, tom=0); T.forma(bola(c, c, r, n=96), ('#1f3a7e', '#0f1e48', (c, c + .01), r * 1.05), .004, 0, .003, asp=.6, linha=(.002, '#0a1126'), tom=0)
    forma = une(bola(c, c, .1055, n=96), bola(c, c + .094, .0195), *[mo.poe(cv(P, 6), c + .0560, c + .0700, .50, .0352, False) for P in (CAPELO, FACE)])
    esq = skia.Path(); m = skia.Matrix(); m.setAll(-1, 0, 2 * c, 0, 1, 0, 0, 0, 1); forma.transform(m, esq)
    print(grava_medalha(acaba(T, 0, corte=.0008, raios=(.002, .005, .012)), 'egipcio', skia.Op(forma, esq, skia.PathOp.kUnion_PathOp)) and 'medalha')


FAZ = dict(moldura=moldura, verso=verso, medalha=medalha)
if __name__ == '__main__':
    for k in [a for a in sys.argv[1:] if not a.startswith('--')] or FAZ: FAZ[k]()
