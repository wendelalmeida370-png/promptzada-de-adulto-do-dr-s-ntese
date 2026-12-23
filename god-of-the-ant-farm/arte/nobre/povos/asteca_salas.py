# asteca_salas: what covers the great planes of the Aztec hall — the fan of plumes behind the throne, the disc of the sun before it, the
# burnished lime (red, white), the painted boards of the ceiling, the mat.
from asteca_figuras import *


def penacho(P=None):
    """The fan behind the throne, 4.4 × 3.0 m: two rows of the long green plumes laid one half over the next, then the short ones in bands — white
    from a dark root, blue, red with its little moons of gold — round the half sun at their root. The throne hides the root; the rest stands round who sits."""
    w, h = 4.4, 3.0; T = Tela(w, h, 2048, 1024, '#7a221b', 2, False, False, 41); T.pena = .22; ln = .010; CX, CY = w / 2, .60; L = T.em(CX, CY); A0, A1 = -.17, pi + .17; g = np.random.default_rng(4)
    # the panel: its frame, the corners where a scroll carries a flower
    T.forma(caixa(0, 0, w, h), REB, .014, .006, .016, linha=(.008, TINTA), tom=0); T.forma(caixa(.085, .085, w - .085, h - .085), OCRE, .004, .004, .010, linha=(.007, TINTA), tom=0); T.forma(caixa(.115, .115, w - .115, h - .115), '#8c2a20', -.006, .003, .012, linha=(.007, TINTA), tom=0)
    for s in (0, 1):
        n = 32 if s == 0 else 22; K = w if s == 0 else h
        for i in range(s, n - s):
            for lado in (0, 1): x = (i + .5) * K / n; p = (x, .042 if lado == 0 else h - .042) if s == 0 else (.042 if lado == 0 else w - .042, x); T.forma(bola(p[0], p[1], .020), (VERM, TURQ)[i % 2], .020, .006, .012, linha=(.004, TINTA))
    for s in (-1, 1):
        G = T.em(CX + s * 1.80, 2.62, 1, 0, s > 0); voluta(G, ab([(-.10, -.40), (-.13, -.12), (.02, .06)]), .085, OCRE, 1.25, .080, -1, .004, .009, VERM); voluta(G, ab([(.34, .10), (.16, .13), (.0, .07)]), .070, TURQ, 1.2, .070, -1, .006, .009, CREME); flor(G.em(-.10, .09, .13, .75), 1, CREME, VERM, OCRE, .012, .075); flor(G.em(.365, .10, .095, -1.35), 1, VERM2, OCRE2, CREME, .012, .09); concha(G.em(-.10, -.455, .075, .1), 1, .008, .10)
    def raio(a): return 1.98 + .26 * sin(max(0, min(pi, a))) ** 2
    def fila(n, r0, K, larg, cor, ponta, z, dobra=0., raque=None, de=.76, l=ln, meio=0.):
        for i in sorted(range(n), key=lambda i: (abs(i - (n - 1) / 2) * -1 if meio == 0 else i % 2)):
            a = A0 + (A1 - A0) * i / (n - 1); k = K(a) if callable(K) else K; pena(L, (cos(a) * r0, sin(a) * r0), a, k - r0 + g.normal(0, .006), larg, cor[i % len(cor)], z + .0009 * (n / 2 - abs(i - (n - 1) / 2)), dobra * (1 if i > (n - 1) / 2 else -1 if i < (n - 1) / 2 else 0), (l, TINTA), ponta, raque, de)
    def barbas(n, r0, K, larg, cor):                                   # (the light along the long plumes: their barbs, a few)
        for i in range(n): a = A0 + (A1 - A0) * i / (n - 1); k = K(a); [L.linha([(cos(a) * r - sin(a) * s * .008, sin(a) * r + cos(a) * s * .008), (cos(a) * (r + .045) - sin(a) * s * larg * .36, sin(a) * (r + .045) + cos(a) * s * larg * .36)], [.004, .008, .003], cor, alfa=.55) for r in np.arange(r0, k - .16, .052) for s in (-1, 1)]
    fila(56, .50, lambda a: raio(a) + .05, .112, [(PLUMA3, '#1d6e72', (0, 0), 2.3)], None, .002, .10, '#7fc0a0', .88); fila(57, .50, lambda a: raio(a) - .03, .118, [('#1b6a48', '#3fa58f', (0, 0), 2.15), ('#237a50', '#58b08a', (0, 0), 2.15)], None, .008, .0, OCRE2, .88); barbas(57, 1.50, lambda a: raio(a) - .03, .118, '#a5dcae')
    fila(45, .50, lambda a: raio(a) - .50, .116, [('#1c5f6c', '#3fa79f', (0, 0), 1.6), ('#1f4f74', '#4c8fb0', (0, 0), 1.6)], CREME, .016, .0, '#bfe6da', .92)
    fila(47, .45, 1.14, .088, ('#5b3b28', '#6e4a30'), CREME, .020, 0, None, .62)
    # the bands: blue under little steps of gold, red under moons, the white fillets between
    arco = lambda r, a0=A0, a1=A1, n=90: np.stack([np.cos(np.linspace(a0, a1, n)) * r, np.sin(np.linspace(a0, a1, n)) * r], 1); faixa_ = lambda r0, r1, c, z, **k: L.forma(np.vstack([arco(r1), arco(r0)[::-1]]), c, z, k.get('red', .006), .014, linha=(ln, TINTA))
    faixa_(.78, .90, AZUL, .030); faixa_(.755, .785, CREME, .036); faixa_(.60, .755, VERM, .032); faixa_(.575, .605, CREME, .038)
    for i in range(24): a = A0 + (A1 - A0) * (i + .5) / 24; f = mo.poe(une(caixa(.790, -.036, .820, .036), caixa(.815, -.022, .850, .022), caixa(.845, -.009, .880, .009)) if 0 else [(.792, -.036), (.822, -.036), (.822, -.022), (.850, -.022), (.850, -.009), (.880, -.009), (.880, .009), (.850, .009), (.850, .022), (.822, .022), (.822, .036), (.792, .036)], 0, 0, a); L.ouro(f, .036, .005, .010, linha=(ln * .6, TINTA))
    for i in range(17): a = A0 + (A1 - A0) * (i + .5) / 17; L.ouro(mo.poe(cv([(.632, -.040), (.655, -.030), (.690, 0), (.655, .030), (.632, .040), (.655, .046), (.705, .028), (.722, 0), (.705, -.028), (.655, -.046)], 5), 0, 0, a), .040, .006, .012, linha=(ln * .6, TINTA)); L.forma(mo.poe(bola(.655, 0, .013), 0, 0, a), CREME, .040, .004, .010)
    # the half sun at the root
    fila(19, .30, .585, .085, (TURQ, OCRE), VERM, .040, 0, None, .70, ln * .8); L.forma(np.vstack([arco(.40, -.2, pi + .2), [(0, -.02)]]), OCRE, .046, .012, .05, linha=(ln, TINTA)); L.forma(np.vstack([arco(.315, -.2, pi + .2), [(0, -.02)]]), VERM, .052, .008, .04, linha=(ln, TINTA)); joia(L, 0, .08, .16, .060, (TURQ, CREME, OCRE), True, 1.8, ln * .8)
    # the brow band it is bound to, its ties
    for s in (-1, 1):
        for k, (dx, c) in enumerate(((.0, VERM2), (.16, TURQ))): X = s * (.70 + dx); f = cv([(X - .06, -.10), (X + .06, -.10), (X + s * .07 + .075, -.40), (X + s * .07 - .075, -.40)], 3); L.forma(f, c, .020 + k * .004, .008, .02, linha=(ln, TINTA)); [L.forma(mo.fita([(X + s * .045 - .07, -.30 - q), (X + s * .045 + .07, -.30 - q)], .022, (0, 0)), CREME, .030, .003, .008, linha=(ln * .6, TINTA)) for q in (0, .045)]
    L.forma(caixa(-1.02, -.15, 1.02, .03), VERM, .050, .012, .025, linha=(ln, TINTA)); L.forma(caixa(-1.04, .012, 1.04, .040), CREME, .058, .006, .010, linha=(ln * .8, TINTA)); L.forma(caixa(-1.04, -.162, 1.04, -.134), CREME, .058, .006, .010, linha=(ln * .8, TINTA)); [joia(L, x, -.061, .050, .060, ((TURQ, CREME, OCRE), (OCRE, CREME, TURQ))[i % 2], i % 2 == 0, 1.2, ln * .7) for i, x in enumerate(np.linspace(-.90, .90, 11))]
    F = T.folha(vario=.12, mao=.0005, corte=.0014); tempo(F, .12, .03, .08, '#b99a68', .45, .16); a = F.assa(raios=(.004, .012, .035))
    if P: P.mural('penacho', 'penacho', (0, 0, 1, 1), (w, h))
    return a


def aguia(L, ln=.016):
    """The eagle that goes up with the day, seen from the front, its head to the side: 2 across its wings, a flower in each foot."""
    l = (ln, TINTA); A = dict(rem=['#7a4c2c', '#94643c'], ponta='#2a1c16', cob=[OCRE], cob2=[CREME], braco='#7a4c2c', fio=OCRE2, raque='#3a2418')
    for i, d in enumerate((-.42, .42, -.28, .28, -.14, .14, 0)): pena(L, (sin(d) * .12, -.34), -pi / 2 + d, .50 - abs(d) * .14, .125, ('#7a4c2c', '#94643c')[i % 2], .006 + .001 * i, 0, l, CREME, '#3a2418', .74)
    for s in (-1, 1): G = L.em(0, 0, 1, 0, s < 0); asa(G, (.12, .16), (.36, .52), (.66, .58), (-pi / 2 - .08, .22), (.56, .66, .36), (6, 8), A, .010, 1.05, l, True)
    for s in (-1, 1):                                                  # (the feet, and what they hold)
        G = L.em(s * .20, -.42, 1, 0, s < 0); flor(G.em(.13, -.20, .16, -.35), 1, VERM2, OCRE2, CREME, .012, .08); G.forma(cv([(-.10, .16), (.06, .16), (.08, -.02), (.02, -.10), (-.06, -.02)], 7), CREME, .022, .014, .04, linha=l); [G.forma(mo.fita(ab([(.02, -.07), (.02 + x, -.13), (.03 + x * 1.3, -.21)]), [.05, .045, .008], (1, 0)), OCRE, .026, .010, .02, linha=l) for x in (-.07, .0, .08)]
    B = cv([(0, .36), (.16, .26), (.21, .04), (.15, -.24), (0, -.44), (-.15, -.24), (-.21, .04), (-.16, .26)], 8); L.forma(B, '#7a4c2c', .024, .024, .12, linha=l)
    with L.dentro(B): [pena(L, (x + (.045 if j % 2 else 0), .34 - j * .095), -pi / 2, .15, .088, ('#94643c', CREME, OCRE)[j % 3], .030 + .0006 * (9 - j), 0, (ln * .7, TINTA), '#5b3b28', None, .66) for j in range(8, -1, -1) for x in np.arange(-.27, .28, .09)]
    H = L.em(.02, .44, 1, 0); [pena(H, (cos(a) * .10 - .05, sin(a) * .09 + .02), a, .24, .075, (CREME, OCRE)[i % 2], .026, .3, l, '#5b3b28') for i, a in enumerate(np.linspace(1.5, 4.4, 9))]; H.forma(cv([(-.16, -.10), (-.17, .08), (-.06, .20), (.10, .20), (.19, .10), (.14, -.04), (.02, -.14)], 8), CREME, .036, .020, .08, linha=l); H.forma(cv([(.12, .17), (.26, .15), (.35, .04), (.34, -.12), (.25, -.03), (.12, .0)], 7), OCRE, .044, .016, .05, linha=l); H.linha(ab([(.10, .055), (.20, .065), (.27, .02)]), ln * .9, TINTA, .6); H.forma(bola(.045, .085, .044), OCRE2, .046, .008, .02, linha=(ln * .8, TINTA)); H.mancha(bola(.052, .083, .022), TINTA); H.linha(ab([(-.03, .135), (.05, .155), (.13, .11)]), [ln, ln * 2, ln], TINTA)
    voluta(H, ab([(.34, .10), (.46, .14), (.52, .24)]), .060, TURQ2, 1.2, .050, 1, .030, ln, CREME)


def sol(P=None):
    """The disc of the sun, 3.2 m, let into the floor before the throne: the eagle that rises in the day; the ring of what is precious; eight stepped
    rays with the wind between them; the sixteen gifts of the light; its plumes; the beads of the rim. In the corners the floor's own red."""
    w = 3.2; T = Tela(w, w, 1024 * SOL_K, 1024 * SOL_K, '#8a2a20', 2, False, False, 51); T.pena = .2; O = T.em(w / 2, w / 2); ln = .009; l = (ln, TINTA); disco = lambda r, c, z, red=.006, omb=.02: O.forma(bola(0, 0, r, n=160), c, z, red, omb, linha=l, tom=0); G = lambda a, r, k=1., g=0.: O.em(-sin(a) * r, cos(a) * r, k, a + g)
    for i in range(4): a = i * pi / 2 + pi / 4; q = G(a, 1.90); [voluta(q, ab([(s * .02, .10), (s * .10, -.02), (s * .24, -.06)]), .075, OCRE, 1.2, .070, -s, .002, ln, VERM) for s in (-1, 1)]; joia(q, 0, .0, .070, .006, (TURQ, CREME, VERM), w=ln * .8)
    disco(1.585, REB, .002); disco(1.545, '#1f4a55', .000)
    n = 48; [joia(O, cos(a) * 1.492, sin(a) * 1.492, .038, .006, ((TURQ2, CREME, VERM), (OCRE, CREME, TURQ))[i % 2], w=ln * .55) for i, a in enumerate(np.arange(n) * 2 * pi / n)]; disco(1.440, VERM, .006)
    n = 64                                                             # (the plumes, long under short)
    for k in (0, 1): [pena(O, (cos(a) * 1.10, sin(a) * 1.10), a, .325 if k == 0 else .325, .112, (PLUMA, '#2c7d5c')[k], .008 + .002 * k, 0, (ln * .8, TINTA), OCRE2, '#a7d08a', .78) for a in (np.arange(k, n, 2) + .0) * 2 * pi / n]
    [pena(O, (cos(a) * 1.08, sin(a) * 1.08), a, .175, .100, (CREME, VERM2)[i % 2], .014 + .001 * (i % 2), 0, (ln * .7, TINTA), TURQ if i % 2 == 0 else OCRE2, None, .66) for i, a in enumerate((np.arange(64) + .5) * 2 * pi / 64)]
    disco(1.130, REB, .020, .010, .02); disco(1.098, '#8c2a20', .010); n = 16
    for i in range(n):
        a = i * 2 * pi / n; O.linha([(-sin(a + pi / n) * .84, cos(a + pi / n) * .84), (-sin(a + pi / n) * 1.09, cos(a + pi / n) * 1.09)], .022, OCRE); O.linha([(-sin(a + pi / n) * .84, cos(a + pi / n) * .84), (-sin(a + pi / n) * 1.09, cos(a + pi / n) * 1.09)], ln * .6, TINTA); q = G(a, .965); q.z0 = .004; j = i % 4
        if j == 0: borboleta(q.em(0, .005, .250), OCRE, CREME, TURQ, .034)
        elif j == 1: concha(q.em(0, -.005, .118), 1, .010, .07)
        elif j == 2: flor(q.em(0, -.050, .125), 1, CREME, VERM, OCRE, .010, .070)
        else: e = q.em(0, -.10, .235); e.forma(cv([(-.16, .05), (-.23, .40), (-.12, .80), (0, .92), (.12, .80), (.23, .40), (.16, .05)], 7), OCRE, .02, .05, .14, linha=(.036, TINTA)); [e.linha([(x, .1), (x * .8, .82)], .020, COURO2, .4) for x in (-.12, 0, .12)]; [e.linha([(-.2, y), (.2, y)], .018, COURO2, .4) for y in np.linspace(.12, .8, 8)]; [folha(e, (s * .05, .0), pi / 2 + s * .70, .62, .20, PLUMA2, .06, -s * .9, .034) for s in (-1, 1)]
    disco(.860, REB, .020, .010, .02); disco(.832, OCRE, .012); n = 8
    for i in range(n):                                                 # (between the rays, the wind turned both ways)
        q = G((i + .5) * 2 * pi / n, .70); [voluta(q, ab([(s * .012, -.09), (s * .020, -.01), (s * .035, .03)]), .046, TURQ if s > 0 else CREME, 1.1, .036, -s, .016, ln * .8, None) for s in (-1, 1)]
    for i in range(n): q = G(i * 2 * pi / n, .54); f = [(-.150, 0), (-.150, .060), (-.105, .060), (-.105, .125), (-.062, .125), (-.062, .190), (0, .272), (.062, .190), (.062, .125), (.105, .125), (.105, .060), (.150, .060), (.150, 0)]; q.forma(f, VERM, .024, .012, .022, linha=l); q.forma([(x * .60, y * .72 + .012) for x, y in f], CREME, .030, .006, .014, linha=(ln * .8, TINTA)); joia(q, 0, .062, .034, .036, (TURQ, CREME, VERM), w=ln * .5)
    disco(.600, TURQ, .034, .012, .03); disco(.565, CREME, .036, .004, .01); n = 40; [O.forma(bola(cos(a) * .546, sin(a) * .546, .0165), VERM, .040, .008, .014, linha=(ln * .5, TINTA)) for a in np.arange(n) * 2 * pi / n]; disco(.525, '#1f4a55', .024, .004, .02)
    with O.dentro(bola(0, 0, .520, n=120)): [O.linha([(cos(a) * .10, sin(a) * .10), (cos(a) * .56, sin(a) * .56)], [.006, .026], '#2f7f86') for a in np.arange(24) * pi / 12]
    A_ = O.em(0, .012, .535); A_.z0 = .026; aguia(A_, .020)
    F = T.folha(vario=.12, mao=.0004, corte=.0016); tempo(F, .15, .03, .10, '#b99a68', .5, .22); F.z *= .85; F.r = np.where(F.m < .5, F.r * .72 + .05, F.r); a = F.assa(raios=(.004, .012, .035))
    if P: P.mural('sol', 'sol', (0, 0, 1, 1), (w, w))
    return a


# ------------------------------ what covers a plane ------------------------------
def _cal(W, m, cor, cor2, seed, asp, laje=0, gasto=None):
    """Lime burnished with a stone: broad slow clouds, the arcs of the arm that rubbed it, a hair crack; a skin that shines unevenly. laje [m]: a floor laid in squares of that side — the joint, a narrow
    line of cream run in it, a small stepped stone where four meet, no two squares of quite one tone; gasto: the paler lime that shows where the oxide is walked off."""
    F = Folha(m, m, W / m, 2, True, True, cor, asp, seed, W=W, H=W); h, w = F.H, F.W; up = lambda a: up2(F, a); px = w / m; g = np.random.default_rng(seed); nu = ruido(h, w, .55 * px, seed + 1, 3, k=.42); me = ruido(h, w, .12 * px, seed + 2, 4); fi = ruido(h, w, .010 * px, seed + 3, 3)
    T = skia.Surface(w, h); c = T.getCanvas(); c.clear(skia.Color(128, 128, 128)); c.scale(px, px)
    for i in range(620):                                               # (the strokes of the stone, each a wide faint arc)
        x, y = g.uniform(0, m, 2); r = g.uniform(.35, .75); a = g.uniform(0, 2 * pi); d = g.uniform(.35, .8); v = int(128 + g.choice((-1, 1)) * g.uniform(8, 26)); t = np.linspace(a, a + d, 14); Q = mo.via(np.stack([np.cos(t) * r - cos(a) * r, np.sin(t) * r - sin(a) * r], 1), False); p = skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=float(g.uniform(.012, .05)), StrokeCap=skia.Paint.kRound_Cap, Color=skia.Color(v, v, v, 70)); p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, .003))
        for dx in (-m, 0, m):
            for dy in (-m, 0, m): q = skia.Path(Q); q.offset(float(x + dx), float(y + dy)); c.drawPath(q, p)
    ar = (T.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., 0].astype(np.float32) - 128) / 40; tr = veios(h, w, .85 * px, seed + 9, .0030, 0, .9, ((1., 1.), (.5, .4)), .70); tr = np.where(tr > .35, tr, 0); k = np.clip(.5 + nu * .55 + me * .40, 0, 1); C_ = lin(hexa(cor)) + (lin(hexa(cor2)) - lin(hexa(cor))) * k[..., None]; R_ = 0; Z_ = 0
    if gasto: q = np.clip((nu * .8 + me * .8 + fi * .25 - .42) * 2.2, 0, 1); C_ = C_ + (lin(hexa(gasto)) - C_) * (q * .55)[..., None]; R_ = R_ + q * .16; Z_ = Z_ - q * .0004
    if laje:
        N = int(round(m / laje)); y, x = np.mgrid[0:h, 0:w].astype(np.float32); x = (x + .5) / px; y = (y + .5) / px; tom = g.uniform(-.13, .13, (N, N)); C_ = C_ * (1 + tom[(y / laje).astype(int) % N, (x / laje).astype(int) % N])[..., None]; dx, dy = (np.abs((q_ + laje / 2) % laje - laje / 2) for q_ in (x, y)); d = np.minimum(dx, dy) + me * .0006; liso = lambda a, r: np.clip((r - a) * px * .8 + .5, 0, 1)
        for r0, r1, cc, zz in ((.066, .074, '#c9ab78', 0), (0, .0045, '#1c1210', -.0022)): s = np.clip(liso(d, r1) - liso(d, r0) * (r0 > 0), 0, 1) * np.clip(1 - fi * .35 * (r0 > 0), 0, 1); C_ = C_ + (lin(hexa(cc)) - C_) * (s * (.80 if r0 else .92))[..., None]; R_ = R_ + s * .12; Z_ = Z_ + s * zz
        e = np.maximum(np.maximum(dx, dy), (dx + dy) * .75); s = liso(e, .083); C_ = C_ + (lin(hexa('#241a18')) - C_) * s[..., None]; s = liso(e, .068); C_ = C_ + (lin(hexa('#d8c49a')) - C_) * s[..., None]; s = liso(np.hypot(dx, dy), .034); C_ = C_ + (lin(hexa('#6e2018')) - C_) * s[..., None]
    F.c = up(C_); F.c *= up(1 + ar * .085 + fi * .035 - tr * .13)[..., None]; F.r = np.clip(up(asp + ar * .085 + me * .07 + np.clip(nu, 0, 1) * .10 + tr * .3 + fi * .03 + R_), .16, .9); F.z += up(nu * .0016 + me * .0007 + ar * .00022 + fi * .00006 - tr * .0004 + Z_); F.c = np.clip(F.c, 0, .8); return F.assa(raios=(.004, .012))


def reboco_polido(P=None):
    if P: P.tile('reboco-polido', 'reboco-polido', (2.4, 2.4))
    return _cal(1024, 2.4, '#7a2a1e', '#63211a', 61, .36, 1.2, '#9a5e48')
def reboco_branco(P=None):
    if P: P.tile('reboco-branco', 'reboco-branco', (2.4, 2.4))
    return _cal(1024, 2.4, '#efe7d6', '#e6dac2', 62, .42)


def tabuas(P=None):
    """The boards over the beams, 2.4 m square: eight across; one in two is bare cedar, the others limed white, along each of them one thing told large — the ringed disc, the stair, the flower —, so that the day goes up and comes back."""
    m, n = 2.4, 8; T = Tela(m, m, 1024, 1024, '#3a2416', 2, True, True, 71); T.pena = .1; b = m / n; X = lambda a, y0, c, h: T.forma(caixa(-m * 1.5, y0 - h / 2, m * 2.5, y0 + h / 2), c, .0002, .0004, .003, linha=(.0045, TINTA), tom=0); ln = (.006, TINTA); pau = '#c79263'
    for i in range(n):
        y = (i + .5) * b; z = .003 * ((i * 5) % 3); q = i % 2; T.forma(caixa(-m * 1.5, i * b + .006, m * 2.5, (i + 1) * b - .006), pau if not q else ('#f1e7cf', '#ecdfc0')[i // 2 % 2], z, .005, .010, tom=0); z += .005
        if not q: continue
        [X(0, y + s * .110, '#8a3426', .014) for s in (-1, 1)]; j = i // 2
        if j % 2 == 0: [joia(T, (k + .5) * .6, y, .074, z, (TURQ, CREME, VERM), w=.006) or [T.forma(bola((k + .5) * .6 + s * .135, y, .018), OCRE, z, .003, .008, linha=(.004, TINTA)) for s in (-1, 1)] for k in range(4)]
        else: [T.forma([(k * .4 + .05, y - .07), (k * .4 + .35, y - .07), (k * .4 + .35, y - .025), (k * .4 + .30, y - .025), (k * .4 + .30, y + .02), (k * .4 + .25, y + .02), (k * .4 + .25, y + .065), (k * .4 + .15, y + .065), (k * .4 + .15, y + .02), (k * .4 + .10, y + .02), (k * .4 + .10, y - .025), (k * .4 + .05, y - .025)], ('#8a3426', '#2f7d78')[k % 2], z, .003, .010, linha=ln) for k in range(6)]
    F = T.folha(vario=.16, mao=.0007, corte=.0010); g = up2(F, _fib(F.H, F.W, 5)); p = (np.abs(F.c - lin(hexa(pau))).max(-1) < .16)[..., None]; y_ = ((np.arange(F.ny) + .5) / F.py)[:, None]; nw = up2(F, ruido(F.H, F.W, .30 * F.W / F.w, 9, 3)); vv = .5 + .5 * np.sin(y_ * 190 + nw * 8); F.c *= np.where(p, 1 + g[..., None] * .32 + (vv[..., None] - .5) * .34, 1 + g[..., None] * .10); F.z += g * .0007; F.r = np.clip(F.r + g * .05, 0, 1); tempo(F, 0, .03, .03, '#b98a5a', .5, .18); return _ret(P, F, 'tabuas', m)


def _fib(h, w, seed): r = np.random.default_rng(seed); g = nd.gaussian_filter(r.standard_normal((h, w)).astype(np.float32), (.8, w * .02), mode='wrap'); return g / (g.std() + 1e-9) * .4
def _ret(P, F, nome, m):
    if P: P.tile(nome, nome, (m, m))
    return F.assa(raios=(.004, .012))


def esteira(P=None):
    """The mat of rushes, .6 m square: split reed a finger wide, two over two, so that it runs in slanting ribs; the weft a shade browner than the warp."""
    m, n = .60, 48; F = Folha(m, m, 512 / m, 2, True, True, JUNCO, .70, 81, W=512, H=512); g = np.random.default_rng(8); y, x = np.mgrid[0:F.ny, 0:F.nx].astype(np.float32); y = (F.ny - .5 - y) / F.ny * n; x = (x + .5) / F.nx * n; i, j = x.astype(int) % n, y.astype(int) % n; u, v = x - np.floor(x), y - np.floor(y); urd = ((i + j) % 4) < 2      # (the upright strip on top)
    def alto(t, k): a = np.abs(t - .5) * 2; return np.sqrt(np.clip(1 - a ** 4, 0, 1)) * k
    fase = lambda p, q: ((p + q) % 4)                                   # (each strip rises and dips over its two)
    along = np.where(urd, ((y + i) % 4) / 2, ((x + j - 2) % 4) / 2); along = np.clip(along, 0, 1); z = np.where(urd, alto(u, 1), alto(v, 1)) * (.35 + .65 * np.sin(along * pi) ** .5); tv, th = g.normal(0, .10, n), g.normal(0, .10, n); tom = np.where(urd, tv[i], th[j]); fv = nd.gaussian_filter(g.standard_normal((F.ny, F.nx)).astype(np.float32), (24, .9), mode='wrap'); fh = nd.gaussian_filter(g.standard_normal((F.ny, F.nx)).astype(np.float32), (.9, 24), mode='wrap'); f = np.where(urd, fv / fv.std(), fh / fh.std())
    c = np.where(urd[..., None], lin(hexa('#cdb98f')), lin(hexa('#ae9668'))); F.c = (c * (1 + tom + f * .07)[..., None] * (.45 + .55 * np.clip(z * 1.3, 0, 1))[..., None]).astype(np.float32); F.z += (z * .0022 + f * .00008).astype(np.float32); F.r = (.62 + f * .05).astype(np.float32); return _ret(P, F, 'esteira', m)


SOL_K = 1
TUDO = dict(penacho=penacho, sol=sol, reboco_polido=reboco_polido, reboco_branco=reboco_branco, tabuas=tabuas, esteira=esteira)
if __name__ == '__main__':
    for nome in [a for a in sys.argv[1:] if not a.startswith('--')] or TUDO: t = time.time(); ver(TUDO[nome](), os.path.join(DIR, nome + '-olho.png')); print('%s %.1f s' % (nome, time.time() - t), flush=True)
