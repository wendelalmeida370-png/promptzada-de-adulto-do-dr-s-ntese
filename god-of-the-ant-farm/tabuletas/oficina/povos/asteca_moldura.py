# asteca_moldura: the frame, the back and the medallion of the Aztec tablets — painted stucco: the stepped fret in white over red, the
# ringed discs of turquoise and shell, the fan of short plumes over the name; behind, the sun wheel of eight rays and its plumes.
#   bash py.sh oficina/povos/asteca_moldura.py [moldura] [verso] [medalha]      → arte/molduras, arte/versos, arte/medalhas (asteca)
import os, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(AQUI))
from asteca_liso import *
from asteca_figuras import *

FUNDO, FUNDO2, CAL = '#9c2416', '#5e120d', '#f0e4c8'                  # (the red of the walls, its deep, the white lime)
GREGA = '#cdbfa2'                                                      # (the lime of the fret, a step quieter than the plate's)
FIO = .0042                                                           # (the line of soot, in the frame's metres)
PASSO = 7.75                                                          # (cells from one turn of the fret to the next)


def subtrai(a, *bs):
    """One outline less others."""
    a = a if isinstance(a, skia.Path) else mo.via(a, True)
    for b in bs: a = skia.Op(a, b if isinstance(b, skia.Path) else mo.via(b, True), skia.PathOp.kDifference_PathOp)
    return a


def contas_(T, x, y, r, z=.012, cor=TURQ, w=.0028):
    """A bead of stone, its light on it."""
    T.forma(bola(x, y, r, n=30), cor, z, r * .55, r * .9, asp=.42, linha=(w, TINTA)); T.mancha(bola(x - r * .30, y + r * .34, r * .24, r * .16, .6, 12), mix(cor, '#ffffff', .55), .8)


# ------------------------------ the stepped fret ------------------------------
def greca_unidade(c):
    """One turn of the fret on a net of cells of side c, 8 long (u) and 5 across (v): the stair of three steps, the wall, the hook that turns in."""
    q = lambda a, b, d, e: caixa(a * c, b * c, d * c, e * c)
    return une(q(0, 0, 1.02, 1), q(1, 0, 2.02, 2), q(2, 0, 3.02, 3), q(3, 0, 4.02, 5), q(3, 4, 7, 5), q(6, 1.35, 7, 5), q(5, 1.35, 7, 2.35))


def greca_faixa(T, x, y, n, c, lado=0, z=.014):
    """n turns of the fret climbing from (x, y), its hooks turned to the edge of the tablet (lado 1: the right side, the mirror of the left at 1 − x)."""
    saida = []
    for i in range(n):
        m = skia.Matrix(); k = -1 if lado else 1; m.setAll(0, -k, (1 - x) if lado else x, 1, 0, y + i * PASSO * c, 0, 0, 1); f = skia.Path(); greca_unidade(c).transform(m, f)
        T.forma(f, GREGA, z, .0045, .0055, linha=(.0030, TINTA), tom=0); saida.append(f)
    return saida


def greca_deitada(T, y, n, c, x0=.118, lados=(0, 1), vira=False, z=.014):
    """The fret laid along the top (vira: along the foot), its two halves running to the middle."""
    saida = []
    for s in lados:
        for i in range(n):
            m = skia.Matrix(); x = x0 + i * PASSO * c; m.setAll(-1 if s else 1, 0, 1 - x if s else x, 0, -1 if vira else 1, y + (5 * c if vira else 0), 0, 0, 1)
            f = skia.Path(); greca_unidade(c).transform(m, f)
            T.forma(f, GREGA, z, .0045, .0055, linha=(.0030, TINTA), tom=0); saida.append(f)
    return saida


# ------------------------------ the frame ------------------------------
B, B2 = .064, .0775                                                   # (where the band ends and the metal fillet begins; where the window begins)
JX0, JX1, JY0, JY1 = B2, 1 - B2, .3635, 1.4 - B2
DEG = .030                                                            # (a step of the window's corners)


def vao(d=0.):
    """The window: its four corners cut in two steps. d: how far it is grown outward."""
    a, b, x0, x1, y0, y1 = DEG, 2 * DEG, JX0 - d, JX1 + d, JY0 - d, JY1 + d; e = d * .0
    return [(x0 + b, y0), (x1 - b, y0), (x1 - b, y0 + a + e), (x1 - a, y0 + a + e), (x1 - a, y0 + b + e), (x1, y0 + b + e), (x1, y1 - b), (x1 - a, y1 - b), (x1 - a, y1 - a),
            (x1 - b, y1 - a), (x1 - b, y1),
            (x0 + b, y1), (x0 + b, y1 - a), (x0 + a, y1 - a), (x0 + a, y1 - b), (x0, y1 - b), (x0, y0 + b), (x0 + a, y0 + b), (x0 + a, y0 + a), (x0 + b, y0 + a)]


def plumas_leque(cx, cy, n=11, rx=.100, ry=.034, K=.040, a0=.12):
    """The short plumes of the fan: (outline, middle line) of each, root first."""
    s = []
    for i in range(n):
        t = i / (n - 1); a = a0 + (pi - 2 * a0) * t; b = np.array([cx + cos(a) * rx * .82, cy + sin(a) * ry * .8]); k = K * (.92 + .30 * sin(a)); g = a * .80 + pi / 2 * .20; q = np.linspace(0, 1, 14)
        P = np.stack([b[0] + cos(g) * q * k, b[1] + sin(g) * q * k], 1); s.append((mo.fita(P, lambda u: .0310 * (.60 + .40 * u) * max(.05, 1 - max(0, (u - .76) / .24) ** 2) ** .5, (0, 0)), P))
    return s


def moldura():
    T = nova_moldura(FUNDO, 21, .70); T.pena = .22; l = (FIO, TINTA)
    # the board: its worn rim of stucco, the red bed of the band
    T.forma(caixa(0, 0, 1, 1.4), CAL, .004, .006, .012, tom=0); T.forma(caixa(.009, .009, .991, 1.391), FUNDO2, .001, .002, .006, linha=l, tom=0)
    T.ouro(caixa(.0065, .0065, .9935, 1.3935), .003, .005, .0050, linha=(.0030, TINTA)); T.forma(caixa(.0135, .0135, .9865, 1.3865), FUNDO, .002, .001, .004, linha=(.0026, TINTA), tom=0)
    c = .0096; w = 5 * c; o = .0125 + (B - .0125 - w) / 2; frets = []
    # the fret climbs both sides to the middle disc and past it, and runs over the top to meet
    for lado in (0, 1):
        for y, n in ((.405, 5), (.8745, 6)): frets += greca_faixa(T, o + w, y, n, c, lado)
    frets += greca_deitada(T, 1.4 - o - w, 5, c, .084)
    for x in (.0385, .9615): contas_(T, x, .3835, .0085, .010, TURQ)
    # the discs: one in the middle of each side, one over the top
    discos = []
    aro_ = lambda x, y, r: (T.ouro(bola(x, y, r + .0045, n=50), .014, .008, .0090, linha=(.0032, TINTA)))
    for x, y, r in ((.0385, .828, .034), (.9615, .828, .034), (.5, 1.4 - .0385, .034), (.0435, 1.4 - .0435, .030), (1 - .0435, 1.4 - .0435, .030)):
        aro_(x, y, r); joia(T, x, y, r - .0065, .018, (TURQ, CAL, VERM), True, 1.5, .0038); discos.append(bola(x, y, r * .98, n=40)); mosaico_anel(T, x, y, (r - .0065) * .82, 14)
    # under the window: two columns of beads, the ground of the plates
    T.forma(caixa(.0125, .0125, .9875, .3635), FUNDO, .003, .002, .005, tom=0, linha=(FIO * .8, TINTA))
    for x in (.0365, .9635):
        for i, y in enumerate(np.linspace(.050, .335, 7)): joia(T, x, y, .0185, .010, ((TURQ, CAL, VERM), (CAL, VERM, OCRE2))[i % 2], w=.0030)
    # the metal: the fillet all round the window
    ext, inte = vao(.0125), vao(-.0055); T.ouro(ext, .018, .006, .0062, linha=(.0036, TINTA)); T.risco(vao(.0030), .0024, '#3a2408'); T.ouro(vao(.0020), .021, .005, .0050, linha=None)
    for sx in (-1, 1):                                                 # (and its corners filled with stairs of metal)
        for sy in (-1, 1):
            cx, cy = (JX0, JX1)[sx > 0] + sx * .0125, (JY0, JY1)[sy > 0] + sy * .0125; q = lambda a, b: caixa(min(cx, cx - sx * a), min(cy, cy - sy * b), max(cx, cx - sx * a), max(cy, cy - sy * b))
            f = subtrai(une(q(.0585, .0265), q(.0265, .0585)), vao(.0160)); T.ouro(f, .016, .005, .006, linha=(.0030, TINTA))
    T.forma(inte, '#1a1210', -.004, 0, .004, linha=(.0030, TINTA), tom=0)
    # the fan of short plumes over the name, its disc
    leque_ = plumas_leque(.5, .354); n = len(leque_)
    for i in list(range(0, n, 2)) + list(range(1, n, 2)):
        f, P = leque_[i]; cor = (PLUMA, VERM2)[i % 2]; T.forma(f, cor, .020 + .002 * (i % 2), .006, .010, linha=None)
        with T.dentro(f): T.mancha(bola(*P[-1], .0205, n=20), (OCRE2, CAL)[i % 2])
        T.linha(P[1:11], [.0036, .0016], mix(cor, TINTA, .55), .4); T.risco(f, .0036, TINTA, .5)
    boss = bola(.5, .352, .100, .036, n=60); T.forma(boss, OCRE, .025, .006, .012, linha=(.0038, TINTA))
    for i in range(8): a = .16 + (pi - .32) * i / 7; contas_(T, .5 + cos(a) * .080, .353 + sin(a) * .0215, .0100, .028, TURQ, .0026)
    # the plates: the name on white lime, the power on the dark
    borda_ = lambda P, d: T.ouro(_placa(P[0] - d, P[1] - d, P[2] + d, P[3] + d), .012, .006, .0060, linha=(.0034, TINTA)); borda_(NOME, .0085); borda_(PODER, .0085)
    T.forma(_placa(*NOME), CAL, .014, .005, .010, asp=.62, linha=(FIO, TINTA), tom=0); T.risco(_placa(NOME[0] + .009, NOME[1] + .009, NOME[2] - .009, NOME[3] - .009), .0028, VERM, .25)
    T.forma(_placa(*PODER), '#2b1512', .010, .004, .010, asp=.55, linha=(FIO, TINTA), tom=0); T.risco(_placa(PODER[0] + .009, PODER[1] + .009, PODER[2] - .009, PODER[3] - .009), .0028, OCRE, .25)
    joia(T, .5, .3530, .0235, .034, (TURQ, CAL, VERM), True, 1.2, .0036); discos.append(bola(.5, .3530, .023, n=30))
    # between the plates and at the foot: small stairs of turquoise; the setting of the gem
    x0, y0, r = PEDRA_RARA
    for s in (-1, 1):
        for i in range(8):
            cx = .5 + s * (.066 + i * .050)
            f = une(caixa(cx - .021, .016, cx + .021, .029), caixa(cx - .014, .028, cx + .014, .041), caixa(cx - .007, .040, cx + .007, .052))
            T.ouro(f, .010, .005, .007, linha=(.0030, TINTA)) if i % 2 else T.forma(f, TURQ, .010, .003, .006, linha=(.0030, TINTA))
    T.ouro(bola(x0, y0, r + .0065, n=44), .018, .007, .0075, linha=(.0036, TINTA)); T.forma(bola(x0, y0, r - .0035, n=40), '#20120f', .002, .000, .004, linha=(.0026, TINTA), tom=0)
    for x in (.0845, .9155): T.ouro(bola(x, .285, .0095, n=24), .020, .006, .008, linha=(.0028, TINTA)); T.ouro(bola(x, .1375, .0095, n=24), .016, .006, .008, linha=(.0028, TINTA))
    janela = subtrai(inte, *[f for f, _ in leque_], boss)
    leitos = [subtrai(caixa(.0135, .365, B - .001, .792), *frets), subtrai(caixa(.0135, .866, B - .001, 1.386), *frets), subtrai(caixa(1 - B + .001, .365, .9865, .792), *frets),
            subtrai(caixa(1 - B + .001, .866, .9865, 1.386), *frets),
              subtrai(caixa(B, 1.4 - B + .001, .464, 1.386), *frets), subtrai(caixa(.536, 1.4 - B + .001, 1 - B, 1.386), *frets)]
    q = acaba(T, .30, alma='#d9c69c', raios=(.003, .008, .022)); return grava_moldura(q, 'asteca', janela, leitos + discos)


def _placa(x0, y0, x1, y1, a=.016):
    """A plate whose four corners are cut in one step."""
    return [(x0 + a, y0), (x1 - a, y0), (x1 - a, y0 + a), (x1, y0 + a), (x1, y1 - a), (x1 - a, y1 - a), (x1 - a, y1), (x0 + a, y1), (x0 + a, y1 - a), (x0, y1 - a), (x0, y0 + a), (x0 + a, y0 + a)]


def mosaico_anel(T, x, y, r, n, w=.0016):
    """The joints of the small stones laid round a ring."""
    for i in range(n): a = 2 * pi * (i + .3 * (i % 3)) / n; T.linha([(x + cos(a) * r * .86, y + sin(a) * r * .86), (x + cos(a) * r * 1.13, y + sin(a) * r * 1.13)], w, mix(TURQ, TINTA, .6), .4)


# ------------------------------ the medallion ------------------------------
def dente(k, w):
    """A stepped tooth, its foot at the origin, pointing along +x: three stairs to each side."""
    return une(caixa(-.1 * k, -w, .36 * k, w), caixa(.30 * k, -w * .66, .70 * k, w * .66), caixa(.64 * k, -w * .32, k, w * .32))


def medalha():
    """A small sun: teeth of gold in steps and short plumes break its rim, a ring of turquoise laid stone by stone, the field of polished obsidian."""
    T = nova_medalha('#1d1310', 3); T.pena = .15; X = Y = .12; l = (.0020, TINTA); g = np.random.default_rng(4); fora = [bola(X, Y, .0955, n=96)]
    gira = lambda f, a: [mo.poe(np.asarray(p), X, Y, a) for p in (f if isinstance(f, list) else [f])]
    for i in range(8):
        a = 2 * pi * (i + .5) / 8
        for d in (-.19, .19, 0):
            f = mo.poe(cv([(.086, -.0070), (.1000, -.0078), (.1075, -.0048), (.1100, 0), (.1075, .0048), (.1000, .0078), (.086, .0070)], 5), X, Y, a + d); T.forma(f, (VERM2, PLUMA)[d == 0], .002, .004, .006, linha=l)
            with T.dentro(f): T.mancha(bola(X + cos(a + d) * .1095, Y + sin(a + d) * .1095, .0070), CAL)
            T.risco(f, *l); fora.append(f)
    for i in range(8):
        a = 2 * pi * i / 8
        for u, w in ((.0990, .0130), (.1050, .0085), (.1112, .0042)): f = mo.poe(caixa(.086, -w, u, w), X, Y, a); T.ouro(f, .004 + (u - .099) * .1, .005, .006, linha=l); fora.append(f)
    T.ouro(bola(X, Y, .0950, n=96), .007, .008, .0075, linha=(.0022, TINTA)); T.forma(bola(X, Y, .0872, n=90), '#0f3d42', .004, .001, .003, linha=l, tom=0)
    n = 30; cortes = [2 * pi * (i + g.uniform(-.18, .18)) / n for i in range(n)]
    for i in range(n):
        a0, a1 = cortes[i] + .012, (cortes[(i + 1) % n] + (2 * pi if i == n - 1 else 0)) - .012; m = .0786 + g.uniform(-.0022, .0022)
        for r0, r1 in ((.0722, m - .0005), (m + .0005, .0862)):
            t = np.linspace(a0, a1, 6); f = np.vstack([np.stack([X + np.cos(t) * r1, Y + np.sin(t) * r1], 1), np.stack([X + np.cos(t[::-1]) * r0, Y + np.sin(t[::-1]) * r0], 1)])
            T.forma(f, (TURQ, TURQ2, '#1f8a90', '#58c0b2', '#2a9d98')[int(g.integers(5))], .005 + g.uniform(0, .0010), .0022, .0026, linha=(.0009, '#0f2a2c'), tom=0, asp=.45)
    for i in range(4): a = pi / 4 + i * pi / 2; joia(T, X + cos(a) * .0790, Y + sin(a) * .0790, .0112, .010, (CAL, VERM, OCRE2), True, 1.2, .0016)
    T.ouro(bola(X, Y, .0725, n=80), .009, .006, .0055, linha=(.0018, TINTA)); f = bola(X, Y, .0662, n=80); T.forma(f, ('#2e221c', '#120c0a', (.105, .150), .085), .000, .002, .020, asp=.18, linha=l, tom=0)
    with T.dentro(f): T.mancha(cv([(.066, .118), (.078, .150), (.108, .172), (.134, .171), (.104, .158), (.084, .138)], 7), '#7c6a5c', .20)
    contorno = skia.Path()
    for f in fora: contorno = skia.Op(contorno, mo.via(f, True), skia.PathOp.kUnion_PathOp)
    return grava_medalha(acaba(T, .06, vario=.05, alma='#d9c69c'), 'asteca', contorno)


# ------------------------------ the back ------------------------------
def verso():
    T = nova_moldura(FUNDO, 33, .70); T.pena = .22; X, Y = .5, .7
    T.forma(caixa(0, 0, 1, 1.4), CAL, .004, .006, .012, tom=0); T.forma(caixa(.009, .009, .991, 1.391), FUNDO2, .001, .002, .006, linha=(FIO, TINTA), tom=0)
    T.forma(caixa(.0125, .0125, .9875, 1.3875), FUNDO, .002, .001, .004, tom=0)
    c = .0096; w = 5 * c; o = .0125 + (B - .0125 - w) / 2
    for lado in (0, 1): [greca_faixa(T, o + w, y, 7, c, lado) for y in (.1085, .7585)]
    greca_deitada(T, 1.4 - o - w, 5, c, .084); greca_deitada(T, o, 5, c, .084, vira=True)
    for x, y in ((.0385, .7), (.9615, .7), (.5, .0385), (.5, 1.3615), (.0445, .0445), (.9555, .0445), (.0445, 1.3555), (.9555, 1.3555)):
        joia(T, x, y, .034, .016, (TURQ, CAL, VERM), True, 1.5, .0042); mosaico_anel(T, x, y, .028, 14)
    T.ouro(caixa(B, B, 1 - B, 1.4 - B), .018, .006, .006, linha=(.0036, TINTA)); campo = caixa(B2, B2, 1 - B2, 1.4 - B2)
    T.forma(campo, ('#a32716', '#5f0f0c', (X, Y), .66), .000, .001, .006, linha=(.0036, TINTA), tom=0)
    # the field: small ringed eyes of the night, and in each corner the scrolls of a song, red on red
    for sx in (-1, 1):
        for sy in (-1, 1):
            G = T.em(X + sx * .285, Y + sy * .470, 1, 0 if sy > 0 else pi, (sx > 0) != (sy < 0))
            voluta(G, ab([(.09, -.085), (.045, -.045), (.0, .010)]), .044, '#b8412c', 1.5, .050, -1, .002, .0036, OCRE)
            voluta(G, ab([(.100, -.075), (.075, -.02), (.076, .040)]), .036, '#8f1f14', 1.3, .034, -1, .004, .0034, OCRE)
            for x, y in ((.395, .30), (.300, .345), (.395, .385)):
                T.forma(bola(X + sx * x, Y + sy * y, .0125, n=20), '#c04a30', .003, .002, .006, linha=(.0026, TINTA), tom=0); T.mancha(bola(X + sx * x, Y + sy * y, .0048, n=12), OCRE2)
    # the plumes: long and green, short and red, laid from the wheel outward
    W = T.em(X, Y, .92); n = 32
    for fila, (r0, K, larg, cores, pt, zz) in enumerate(((.24, .190, .060, (PLUMA, PLUMA2), OCRE2, .004), (.24, .082, .050, (VERM2, CAL), CAL, .010))):
        for i in list(range(0, n, 2)) + list(range(1, n, 2)):
            a = 2 * pi * (i + .5 * fila) / n + pi / 2; cor = cores[i % 2]
            pena(W, (cos(a) * r0, sin(a) * r0), a, K, larg, cor, zz + .0015 * (i % 2), 0, (.0038, TINTA), pt if cor != CAL else VERM2, mix(cor, TINTA, .5), .78)
            if not fila: q = r0 + K * .60; W.forma(mo.poe([(q - .010, 0), (q, .012), (q + .010, 0), (q, -.012)], 0, 0, a), CAL, zz + .008, .003, .006, linha=(.0028, TINTA))
    # the eight rays of the sun, over the plumes: four great ones, four with a stair
    for i in list(range(1, 8, 2)) + list(range(0, 8, 2)):
        a = 2 * pi * i / 8 + pi / 2; G = W.em(0, 0, 1, a - pi / 2)
        if i % 2 == 0:
            G.forma([(-.062, .22), (.062, .22), (.040, .33), (0, .405), (-.040, .33)], OCRE, .018, .008, .020, linha=(FIO, TINTA))
            G.forma([(-.036, .225), (.036, .225), (.022, .315), (0, .362), (-.022, .315)], VERM, .022, .004, .010, linha=(.0034, TINTA))
            joia(G, 0, .286, .0165, .028, (TURQ, CAL, VERM), w=.0030); G.ouro(bola(0, .415, .0135, n=26), .022, .007, .010, linha=(.0034, TINTA))
        else:
            G.forma(une(caixa(-.060, .20, .060, .275), caixa(-.040, .26, .040, .318), caixa(-.020, .30, .020, .362)), CAL, .018, .006, .008, linha=(FIO, TINTA))
            G.forma(une(caixa(-.036, .20, .036, .264), caixa(-.017, .25, .017, .305)), TURQ, .022, .004, .008, linha=(.0032, TINTA))
    # the wheel: ring on ring
    W.forma(bola(0, 0, .252, n=120), VERM, .024, .008, .012, linha=(FIO, TINTA)); W.ouro(bola(0, 0, .238, n=120), .026, .005, .0052, linha=(.0034, TINTA))
    W.forma(bola(0, 0, .229, n=120), '#1f4a5a', .024, .001, .004, linha=(.0032, TINTA), tom=0)
    for i in range(32):
        a = 2 * pi * (i + .5) / 32; x, y = cos(a) * .206, sin(a) * .206
        if i % 8 in (3, 4): joia(W, x, y, .0185, .026, (CAL, VERM, OCRE2), w=.0030)
        else: contas_(W, x, y, .0165, .025, (TURQ, TURQ2)[i % 2], .0030)
    W.forma(bola(0, 0, .184, n=110), OCRE, .026, .006, .010, linha=(FIO, TINTA)); W.forma(bola(0, 0, .170, n=110), CAL, .028, .002, .005, linha=(.0032, TINTA), tom=0)
    for i in range(24): a = 2 * pi * i / 24; W.forma(mo.poe([(.134, -.0185), (.166, 0), (.134, .0185)], 0, 0, a), (VERM, TURQ)[i % 2], .030, .003, .008, linha=(.0028, TINTA))
    W.forma(bola(0, 0, .134, n=100), FUNDO2, .026, .001, .006, linha=(FIO, TINTA), tom=0)
    # the heart: a flower of four and four petals, the eye of gold
    for k in (1, 0):
        for i in range(4):
            a = pi / 2 * i + (pi / 4 if k else 0); G = W.em(0, 0, 1, a); K = .120 if not k else .112; cor = (TURQ, OCRE2)[k]
            G.forma(cv([(.02, 0), (.05, .034), (K * .82, .036), (K, .0), (K * .82, -.036), (.05, -.034)], 8), cor, .030 + .004 * (1 - k), .008, .022, linha=(.0038, TINTA))
            G.linha([(.045, 0), (K * .80, 0)], [.004, .012, .003], (CAL, VERM)[k], .3)
    joia(W, 0, 0, .046, .040, (VERM, CAL, OCRE), True, 1.8, .0042); [W.mancha(bola(cos(a) * .0245, sin(a) * .0245, .0026, n=8), VERM) for a in np.arange(12) * pi / 6]
    # above and below: the butterfly that is a flame, twice, turned
    for s in (1, -1): borboleta(T.em(X, Y + s * .505, .250, 0 if s > 0 else pi), OCRE, VERM, TURQ, .0038 / .250)
    return grava_verso(acaba(T, .30, alma='#d9c69c'), 'asteca')


if __name__ == '__main__':
    faz = dict(moldura=moldura, verso=verso, medalha=medalha)
    for k in [a for a in sys.argv[1:] if not a.startswith('--')] or list(faz): t = time.time(); print(k, faz[k](), f'{time.time() - t:.0f} s', flush=True)
