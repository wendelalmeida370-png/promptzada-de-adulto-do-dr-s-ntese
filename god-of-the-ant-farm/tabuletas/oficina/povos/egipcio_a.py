# egipcio_a: ten Egyptian tablets (Ra, Horus, Osiris, Seth, Isis, Thoth, Sekhmet, Sobek, the Medjay, the Scribe) and, before them, the kit of
# this people's figures: bodies of any pose by their joints, large heads with character, hands that hold, pleated linen, collars bead by bead, wings.
#
# The kit (measures in SQUARES of the canon: a man stands 18 from the sole to the brow; put a figure in a place T.em(x, y, k), k = metres a square):
#   T = folha_nova('#a9bcc0', 7)                               a sheet that also knows how to put a rim of gold or ochre round a figure:  aro(T, lambda: figure(...), .004, OURO)
#   membro / braco(L, S, E, M, pele, mao='punho') / perna(L, Q, J, A, pele)       limbs with muscle, from the joints; braco draws its hand, bracelet, armlet
#   mao(L, x, y, g, tipo)                                      'punho' (round a rod that stands across it), 'aberta', 'pena' (a reed between the fingers), 'palma' (carries)
#   linho(L, contour, A, B, n, …)                              a pleated garment: n pleats run from the line A to the line B; carnes= the limbs whose colour comes through
#   colar(L, x, y, rows)                                       the broad collar, counted bead by bead
#   cabeca(L, x, y, k, pele, peruca=…, idade=…, …)             a head in profile looking right, k = its height in squares (3.3 is large and right for a tablet)
#   asa3(L, top, …)                                            a wing in three rows, feather by feather
# Everything is laid with f (a shape: z, red, omb and the line in the sheet's metres) and l (a line in metres), whatever the size of the place.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from carta import *
from tela import Tela, Lugar
import egipcio_plano as ep
from egipcio_fim import acaba                                        # (the finish of the whole people)
from egipcio_plano import AZUL, GESSO, VERM, OURO, TURQ, OCRE, VERDE, PRETO, TINTA, SANG, VERDE2, AZUL2, OCRE2, VERM2

LN, LF = .0036, .0020                                                 # (the outline and the fine line, in the sheet's metres)
HOMEM, MULHER, NEGRO, VELHO = '#a4573a', '#cf9058', '#6b3d2b', '#94553a'
LA, SOMBRA, PREGA = '#f4ecd9', '#dccba8', '#a88f69'


# ------------------------------ the sheet, the shapes, the lines ------------------------------
class TelaE(Tela):
    """A sheet that can be drawn dry: nothing is laid, only the outlines are kept (aro uses it to run a rim round a whole figure)."""
    seco, corte_ = None, 0
    k, g, v, x, y, z0 = 1., 0., False, 0., 0., 0.                     # (it can stand where a place is asked: the whole sheet, in metres)
    T = property(lambda self: self)
    def p(self, pts): return pts
    def forma(self, a, cor, *q, **k):
        if self.seco is None: return Tela.forma(self, a, cor, *q, **k)
        p = self._p(a)
        if not self.corte_: self.seco.append(p)
        return p
    def risco(self, *q, **k): return None if self.seco is not None else Tela.risco(self, *q, **k)
    def linha(self, *q, **k): return None if self.seco is not None else Tela.linha(self, *q, **k)
    def mancha(self, *q, **k): return None if self.seco is not None else Tela.mancha(self, *q, **k)
    @contextmanager
    def dentro(self, a):
        self.corte_ += 1
        try:
            with Tela.dentro(self, a): yield
        finally: self.corte_ -= 1


def folha_nova(fundo, seed=1, pena_=.22):
    T = nova(fundo, seed); T.__class__ = TelaE; T.pena = pena_; return T


def aro(T, desenha, w=.0040, cor=OURO, z=.003, metal=False):
    """A rim round a whole figure, that parts it from a dark ground: the figure is drawn dry, its outlines swollen by w, then for good."""
    T.seco = []; e = T.rng.bit_generator.state; desenha(); P = T.seco; T.seco = None; T.rng.bit_generator.state = e; q = None
    p = skia.Paint(Style=skia.Paint.kStrokeAndFill_Style, StrokeWidth=float(2 * w), StrokeJoin=skia.Paint.kRound_Join)
    for a in P: g = skia.Path(); p.getFillPath(a, g); (T.ouro(g, z, .0015, .004) if metal else T.forma(g, cor, z, .0015, .004, tom=0))
    desenha()


def f(L, a, cor, z=.008, red=.003, omb=.012, ln=LN, lc=TINTA, **k):
    """A shape in a place; its line, like its levels, in the sheet's metres."""
    k.setdefault('tom', 0.)
    if cor == 'ouro': return L.ouro(a, z, red, omb, linha=(ln / L.k, lc) if ln else None, **k)
    return L.forma(a, cor, z, red, omb, linha=(ln / L.k, lc) if ln else None, **k)
def ou(L, a, z=.012, red=.002, omb=.006, ln=LF, lc=TINTA, **k): return L.ouro(a, z, red, omb, linha=(ln / L.k, lc) if ln else None, **k)
def l(L, pts, w=LF, cor=TINTA, cava=.35, **k): L.linha(pts, np.asarray(w, float) / L.k if np.ndim(w) else w / L.k, cor, cava, **k)


def mx(a, b, k): return mix(FOLHA_OURO if a == 'ouro' else a, b, k) # (a skin may be 'ouro': the flesh of the greatest gods is gold leaf)


def ct(pts, n=8):
    """A closed outline through points; a point with a third number is a corner."""
    i = next((j for j, p in enumerate(pts) if len(p) > 2), None)
    if i is None: return mo.curva([p[:2] for p in pts], n, True)
    P = list(pts[i:]) + list(pts[:i + 1]); out, seg = [], [P[0][:2]]
    for p in P[1:]:
        seg.append(p[:2])
        if len(p) > 2: out.append(mo.curva(seg, n) if len(seg) > 2 else np.asarray(seg, float)); seg = [p[:2]]
    return np.concatenate([s[:-1] for s in out])


def ao_longo(P, m=14):
    """A line through points, at m even steps."""
    P = mo.curva(P, 10) if len(P) > 2 else np.asarray(P, float); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); u = np.linspace(0, s[-1], m)
    return np.stack([np.interp(u, s, P[:, 0]), np.interp(u, s, P[:, 1])], 1)


def pregas(L, A, B, n, w=.0016, cor=PREGA, cava=.45, alfa=.9, de=0., ate=1.):
    """n pleats between two lines, each the mean of them."""
    A, B = ao_longo(A), ao_longo(B)
    for i in range(n): u = de + (ate - de) * (i + .5) / n; l(L, A + (B - A) * u, [w * .5, w, w * 1.1, w * .8], cor, cava, alfa=alfa)


# ------------------------------ limbs and hands ------------------------------
def membro(P, n=8):
    """The outline of a limb from its steps (x, y, how wide to the left of the way, how wide to the right)."""
    q = mo.curva(np.asarray(P, float), n); T = np.gradient(q[:, :2], axis=0); T /= np.maximum(np.hypot(*T.T)[:, None], 1e-9); N = np.stack([-T[:, 1], T[:, 0]], 1)
    A, B = q[:, :2] + N * q[:, 2:3], q[:, :2] - N * q[:, 3:4]; return contorno(A, B)


def contorno(A, B):
    """The one outline round the band between two lines: where a bent joint folds the band over itself, the fold is closed (no loop of line left inside)."""
    from PIL import Image, ImageDraw
    from skimage.measure import find_contours
    from scipy.ndimage import gaussian_filter
    P = np.concatenate([A, B]); o = P.min(0); k = 420 / np.ptp(P, axis=0).max(); I = Image.new('L', tuple(int(v) for v in np.ptp(P, axis=0) * k + 25)); D = ImageDraw.Draw(I); a, b = (A - o) * k + 12, (B - o) * k + 12
    for i in range(len(a) - 1): D.polygon([tuple(a[i]), tuple(a[i + 1]), tuple(b[i + 1]), tuple(b[i])], fill=255, outline=255)
    c = max(find_contours(gaussian_filter(np.asarray(I, float), 1.4), 127), key=len)[::4, ::-1]; return (c - 12) / k + o


def _passos(A, B, W, lado):
    A, B = np.asarray(A, float), np.asarray(B, float); return [(*(A + (B - A) * t), *((a, b) if lado > 0 else (b, a))) for t, a, b in W]


def braco(L, S, E, M, pele=HOMEM, mao_='punho', z=.020, lado=1, g=0., esc=1., pulso=OURO, alto=None, vira=False, kmao=1., linha_=LN, manga=None):
    """An arm: shoulder, elbow, wrist. lado: on which side of the way the elbow points (+1 left). g: how much the hand turns from the forearm."""
    s = esc; W1 = [(-.17, .16, .16), (-.12, .40, .36), (-.03, .58, .50), (.14, .72, .58), (.45, .56, .66), (.80, .46, .50)]; W2 = [(.0, .52, .40), (.20, .54, .50), (.60, .40, .38), (.92, .28, .28), (1.02, .27, .27)]
    P = [(x, y, a * s, b * s) for x, y, a, b in _passos(S, E, W1, lado) + _passos(E, M, W2, lado)]; c = membro(P)
    f(L, c, pele, z, .0060, .022, linha_); S, E, M = (np.asarray(q, float) for q in (S, E, M)); u = (E - S) / np.hypot(*(E - S)); v = (M - E) / np.hypot(*(M - E)); nu, nv = np.array([-u[1], u[0]]) * lado, np.array([-v[1], v[0]]) * lado
    if manga: manga(S, E, u, nu)
    if alto:
        p = S + (E - S) * .62
        for d, w, cor in ((0, .62, alto), (.19, .13, OCRE), (-.19, .13, OCRE)):
            ou(L, mo.fita([p + u * d - nu * .62 * s, p + u * d + nu * .60 * s], w * .6, (0, 0)), z + .0055, .003, .008) if cor == OURO else f(L, mo.fita([p + u * d - nu * .62 * s, p + u * d + nu * .60 * s], w * .6, (0, 0)), cor, z + .005, .003, .008, LF)
    if mao_: mao(L, M[0], M[1], atan2(v[1], v[0]) + g, mao_, pele, z + .003, vira, kmao * s, linha_)
    if pulso:
        for d, w, cor in ((-.34, .30, pulso), (-.13, .16, TURQ), (.05, .16, pulso)):
            p = M + v * d; q = mo.fita([p - nv * .36 * s, p + nv * .36 * s], w, (0, 0)); ou(L, q, z + .0065, .0025, .006) if cor == OURO else f(L, q, cor, z + .006, .0025, .006, LF)
    return c


def mao(L, x, y, g=0., tipo='punho', pele=HOMEM, z=.024, vira=False, k=1., ln=LN):
    """A hand from its wrist, reaching along +x, the thumb above (vira: below). 'punho' closes round a rod that crosses it at (.80, 0)."""
    H = L.em(x, y, k, g); H.v = L.v
    if vira: H = Lugar(L.T, H.x, H.y, H.k, H.g, L.v); q = lambda P: [(p[0], -p[1], *p[2:]) for p in P]
    else: q = lambda P: P
    esc = mx(pele, TINTA, .62); un = mx(pele, '#f6e2c4', .55); r = lambda P, w=(.0010, .0018, .0008): l(H, ab(q(P), 5), w, esc, .5)
    if tipo == 'punho':
        f(H, ct(q([(-.12, .27), (.18, .40), (.55, .56), (.95, .55), (1.22, .34), (1.30, .05), (1.24, -.28), (1.02, -.50), (.60, -.52), (.20, -.36), (-.12, -.27)])), pele, z, .006, .016, ln)
        for d in (.24, -.03, -.29): r([(.62, d - .02), (.92, d + .02), (1.26, d - .02)])
        r([(.60, .30), (.50, .0), (.60, -.44)]); f(H, ct(q([(.20, .30), (.46, .52), (.80, .66), (1.10, .62), (1.16, .46), (.98, .38), (.70, .34), (.42, .14)])), pele, z + .0025, .003, .008, LF)
        f(H, ct(q([(.96, .60), (1.08, .59), (1.11, .50), (.98, .47)])), un, z + .003, .001, .004, None)
    elif tipo in ('aberta', 'palma'):
        c = .22 if tipo == 'palma' else 0; y_ = lambda x_: c * max(0, x_ - .5) ** 2
        f(H, ct(q([(-.12, .27), (.30, .36), (.72, .42 + y_(.7)), (1.30, .36 + y_(1.3)), (1.86, .24 + y_(1.9)), (2.06, .10 + y_(2.0)), (1.98, -.03 + y_(2.)), (1.94, -.16 + y_(1.9)), (1.78, -.30 + y_(1.8)), (1.40, -.46 + y_(1.4)), (.80, -.50 + y_(.8)),
            (.30, -.42), (-.12, -.27)])), pele, z, .005, .014, ln)
        for a, b in ((.17, .10), (-.03, -.03), (-.23, -.18)): r([(.98, a + y_(1.)), (1.45, (a + b) / 2 + y_(1.45)), (1.95 - abs(b) * .7, b + y_(1.9))])
        f(H, ct(q([(.18, .28), (.45, .60), (.80, .86), (1.10, .98), (1.22, .88), (1.06, .70), (.84, .50), (.66, .22)])), pele, z + .002, .003, .008, LF); f(H, ct(q([(1.02, .93), (1.14, .95), (1.18, .87), (1.06, .82)])), un, z + .0025, .001, .004, None)
    else:                                                             # (the reed: held by the thumb and two fingers, the others folded under)
        f(H, ct(q([(-.12, .27), (.25, .38), (.62, .40), (.95, .20), (1.05, -.10), (.96, -.42), (.66, -.58), (.25, -.42), (-.12, -.27)])), pele, z, .005, .014, ln)
        for d in (-.12, -.32): r([(.58, d - .06), (.80, d), (1.02, d - .02)])
        f(H, ct(q([(.50, .42), (.92, .42), (1.32, .22), (1.62, -.10), (1.60, -.24), (1.44, -.20), (1.16, .02), (.80, .10), (.52, .12)])), pele, z + .002, .003, .008, LF); r([(1.12, .22), (1.20, .08)])
        f(H, ct(q([(.26, .22), (.56, .16), (.92, .0), (1.30, -.20), (1.52, -.30), (1.46, -.42), (1.18, -.36), (.76, -.20), (.36, -.10)])), pele, z + .003, .003, .008, LF)
        f(H, ct(q([(1.34, -.24), (1.47, -.30), (1.44, -.37), (1.30, -.32)])), un, z + .0035, .001, .004, None)
    return H


def perna(L, Q, J, A, pele=HOMEM, z=.008, lado=1, esc=1., pe_=0., sandalia='#7a4a2a', linha_=LN):
    """A leg: hip, knee, ankle. lado: the side of the way its calf swells to (−1: right). pe_: the turn of the foot (None: no foot)."""
    s = esc; W1 = [(0, 1.25, 1.25), (.30, 1.12, 1.20), (.70, .82, .92), (.92, .66, .74)]; W2 = [(.04, .62, .72), (.26, .92, .52), (.50, .78, .46), (.80, .42, .36), (1.0, .34, .33)]
    c = membro([(x, y, a * s, b * s) for x, y, a, b in _passos(Q, J, W1, lado) + _passos(J, A, W2, lado)])
    if pe_ is not None: pe(L, A[0], A[1], pe_, pele, z + .0004, s, sandalia, linha_)
    f(L, c, pele, z, .0065, .026, linha_)
    J, A = np.asarray(J, float), np.asarray(A, float); v = (A - J) / np.hypot(*(A - J)); n = np.array([-v[1], v[0]]) * lado
    l(L, ab([J - n * .42 - v * .45, J - n * .20 + v * .10, J - n * .42 + v * .50], 5), [.0006, .0015, .0005], mx(pele, TINTA, .6), .5)
    l(L, ab([J + n * .20 + v * .9, J + n * .30 + v * 2.0, J + n * .02 + v * 3.2], 5), [.0004, .0013, .0004], mx(pele, TINTA, .55), .4)
    return c


def pe(L, x, y, g=0., pele=HOMEM, z=.008, k=1., sandalia='#7a4a2a', ln=LN):
    """A foot from the ankle, its toes to +x, with its sandal."""
    H = L.em(x, y, k, g); H.v = L.v
    f(H, ct([(-.36, .55), (-.46, -.10), (-.60, -.50), (-.46, -.84), (.10, -.86), (.80, -.72), (1.50, -.86), (2.40, -.88), (2.70, -.72), (2.62, -.48), (2.20, -.38), (1.60, -.18), (.95, .08), (.42, .45), (.34, .70)]), pele, z, .006, .018, ln)
    f(H, ct([(2.36, -.44), (2.60, -.50), (2.62, -.62), (2.40, -.60)]), mx(pele, '#f6e2c4', .55), z + .004, .001, .004, None); [l(H, [(2.05 - i * .16, -.42 + i * .05), (2.10 - i * .16, -.62)], .0010, mx(pele, TINTA, .6)) for i in range(3)]
    if sandalia: f(H, ct([(-.70, -.80, 1), (2.85, -.84, 1), (2.75, -1.04), (-.60, -1.02)]), sandalia, z + .001, .002, .005, LF); f(H, mo.fita(ab([(.62, .22), (1.05, -.28), (1.55, -.82)], 6), [.16, .20, .16], (0, 0)), sandalia, z + .005, .002, .006, LF)


# ------------------------------ linen, collars, belts ------------------------------
def linho(L, c, A=None, B=None, n=12, cor=LA, z=.012, carnes=(), pele=HOMEM, barra=None, red=.006, omb=.03, ln=LN, alfa=.20, prega=PREGA, w=.0016, sombra=None):
    """A garment: its cloth, the skin that comes through it, its pleats from the line A to the line B, its hem (a line, a colour)."""
    f(L, c, cor, z, red, omb, ln)
    with L.dentro(c):
        for q in carnes: L.mancha(q, pele, alfa)
        if sombra: L.mancha(sombra, mix(cor, prega, .5), .45)
        if A is not None: pregas(L, A, B, n, w, prega)
        if barra: l(L, ab(barra[0], 6), .010, barra[1], .3); l(L, ab(np.add(barra[0], (0, .012 / L.k)), 6), .0018, TINTA, .4)
    L.risco(c, ln / L.k, TINTA); return c


CONTAS = [(1.55, ['#a4452c']), (1.95, [TURQ, TURQ, AZUL]), (2.35, [AZUL, OCRE]), (2.75, [VERM, TURQ, OCRE, TURQ])]
def colar(L, x, y, filas=None, fx=1., fy=.92, a=(pi * 1.02, pi * 1.98), z=.018, gotas=(AZUL, TURQ, VERM), fio=OURO, conta=.0072, g=0., fundo='#e6c98e'):
    """The broad collar about (x, y): rows from the neck outward (radius, colours in turn), counted bead by bead; drops at its hem; gold where fio is gold."""
    filas = filas or CONTAS; C = L.em(x, y, 1., g); d = [(filas[i][0] - (filas[i - 1][0] if i else filas[0][0] - .40)) for i in range(len(filas))]; R = filas[-1][0] + (.42 if gotas else .10)
    p = lambda r, t: (cos(t) * r * fx, sin(t) * r * fy); arco = lambda r, m=40: [p(r, t) for t in np.linspace(a[0], a[1], m)]; r0 = filas[0][0] - d[0]
    f(C, arco(R) + arco(r0)[::-1], fundo, z, .002, .006, LN)
    def fileira(r, h, cores, zz, gota=False):
        n = max(8, int(abs(a[1] - a[0]) * r * (fx + fy) / 2 * L.k / conta))
        for i in range(n):
            t0, t1 = a[0] + (a[1] - a[0]) * (i + .10) / n, a[0] + (a[1] - a[0]) * (i + .90) / n; tm = (t0 + t1) / 2; c = cores[i % len(cores)]
            q = ct([p(r, t0), p(r + h * .55, t0), p(r + h, tm), p(r + h * .55, t1), p(r, t1), (*p(r - h * .04, tm),)], 4) if gota else [p(r, t0), p(r + h, t0), p(r + h, t1), p(r, t1)]
            C.ouro(q, zz, .0018, .003) if c == 'ouro' else C.forma(q, c, zz, .0018, .003)
    for (r, cores), h in zip(filas, d):
        q = arco(r) + arco(r - h * .16)[::-1]; ou(C, q, z + .003, .0015, .003, .0010) if fio == OURO else f(C, q, fio, z + .0025, .0015, .003, .0010)
        fileira(r - h * .93, h * .74, cores, z + .002)
    if gotas: fileira(filas[-1][0] + .02, .38, gotas, z + .0015, True)
    C.risco(arco(R) + arco(r0)[::-1], LN / C.k, TINTA)


def faixa(L, P, w, cor=VERM, z=.016, listras=OCRE2, passo=.0085, ouro=False, ln=LF):
    """A woven sash along a line, with its small stripes."""
    q = mo.fita(P if len(P) == 2 else ab(P, 8), w, (0, 0)); ou(L, q, z, .003, .008, ln) if ouro else f(L, q, cor, z, .003, .008, ln)
    if listras:
        C = ao_longo(P, max(3, int(np.hypot(*np.diff(ao_longo(P, 30), axis=0).T).sum() * L.k / passo))); D = np.gradient(C, axis=0); D /= np.hypot(*D.T)[:, None]
        hw = (np.interp(np.linspace(0, 1, len(C)), np.linspace(0, 1, len(w)), w) if np.ndim(w) else np.full(len(C), w)) * .5
        with L.dentro(q): [l(L, [c - np.array([-t[1], t[0]]) * h, c + np.array([-t[1], t[0]]) * h], .0016, listras, .3) for c, t, h in zip(C, D, hw)]


def manga(L, S, E, comp=.55, cor=LA, z=.027, larg=.92, barra=None, prega=PREGA, n=5):
    """A short sleeve over the upper arm, open below."""
    S, E = np.asarray(S, float), np.asarray(E, float); u = (E - S) / np.hypot(*(E - S)); v = np.array([-u[1], u[0]]); d = np.hypot(*(E - S)) * comp; p = lambda a, b: tuple(S + u * a + v * b)
    c = ct([p(-.35, larg * .72), p(d * .45, larg * .92), (*p(d, larg * 1.12), 1), p(d * 1.06, 0), (*p(d, -larg * 1.05), 1), p(d * .45, -larg * .86), p(-.35, -larg * .66), p(-.72, 0)]); f(L, c, cor, z, .005, .018)
    with L.dentro(c):
        pregas(L, [p(-.4, larg * .7), p(d * 1.1, larg * 1.1)], [p(-.4, -larg * .7), p(d * 1.1, -larg)], n, .0015, prega)
        if barra: l(L, [p(d * .93, larg * 1.3), p(d * .98, 0), p(d * .93, -larg * 1.3)], .0062, barra, .3)
    L.risco(c, LN / L.k, TINTA)


def tronco(L, x=0., y=0., g=0., veste='tunica', cor=LA, larg=1., cint=1.35, z=.012, cores=(TURQ, AZUL2, OCRE), pele=HOMEM, alt=1., cinta=None, prega=PREGA):
    """The trunk from the belt (its middle at x, y) to the shoulders, seen from the front: → its place; the shoulders are at (±2.45·larg, 3.55·alt) of it, the neck at (0, 4.5·alt).
    veste: 'tunica' (pleated linen), 'escamas' (a corselet of feathers, with its straps), 'rede' (a dress under a net of beads)."""
    B = L.em(x, y, 1., g); w, a = larg, alt
    c = ct([(-cint, -.35, 1), (-cint - .06, .4), (-1.62 * w, 1.4 * a), (-2.08 * w, 2.5 * a), (-2.95 * w, 3.35 * a), (-2.72 * w, 4.02 * a), (-1.5 * w, 4.38 * a), (-.70, 4.72 * a, 1), (.70, 4.72 * a, 1), (1.5 * w, 4.38 * a), (2.72 * w, 4.02 * a),
        (2.95 * w, 3.35 * a), (2.08 * w, 2.5 * a), (1.62 * w, 1.4 * a), (cint + .06, .4), (cint, -.35, 1)])
    f(B, c, cor, z, .008, .045)
    with B.dentro(c):
        if veste == 'tunica':
            pregas(B, [(-.5, 4.6 * a), (-1.5 * w, 2.5 * a), (-cint, 0)], [(3.4 * w, 4.6 * a), (1.9 * w, 2.5 * a), (cint * .9, 0)], 15, .0015, prega)
            pregas(B, [(-3.6 * w, 4.2 * a), (-1.6 * w, 2.4 * a), (.4, .2)], [(-.6, 4.8 * a), (.4, 2.6 * a), (cint, 1.0)], 9, .0012, prega, alfa=.55)
        elif veste == 'escamas':
            p = .40 * w
            for j in range(int(5.2 * a / (p * .82)) + 1):
                for i in range(-9, 10):
                    X, Y = (i + .5 * (j % 2)) * p, 4.6 * a - j * p * .82
                    B.forma(ct([(X - p * .5, Y + p * .55), (X + p * .5, Y + p * .55), (X + p * .48, Y - p * .05), (X, Y - p * .62), (X - p * .48, Y - p * .05)], 4), cores[(i + j) % len(cores)], z + .0004 * (1 + (j % 3)), .0085, .045,
                        linha=(.0013 / L.k, OCRE2))
                    l(B, [(X, Y + p * .2), (X, Y - p * .35)], .0009, OCRE2, .3)
        elif veste == 'rede':
            p = .56
            for j in range(12):
                for i in range(-7, 8): X, Y = (i + .5 * (j % 2)) * p, -.3 + j * p * .62; [l(B, [(X, Y), (X + s * p * .5, Y + p * .62)], .0034, cores[(i + j) % len(cores)], .3) for s in (-1, 1)]; B.mancha(bola(X, Y, .075), OCRE2)
    B.risco(c, LN / L.k, TINTA)
    if cinta: faixa(B, [(-cint - .05, -.12), (0, -.26), (cint + .05, -.12)], .52, cinta, z + .009, OCRE2, ouro=cinta == OURO)
    return B


# ------------------------------ heads ------------------------------
def olho(H, x, y, w, pele, iris='#4a2a18', z=.0, sobr=TINTA, cauda=1., pinta=TINTA, abre=1., cor='#f8f0de'):
    """The eye from the front on a face from the side, long and painted: x, y its middle, w its length."""
    h = w * .50 * abre; O = H.em(x, y, w); O.v = H.v; q = ct([(-.50, .02, 1), (-.22, .20 * abre), (.10, .235 * abre), (.36, .12 * abre), (.53, -.09, 1), (.26, -.15 * abre), (-.10, -.17 * abre)], 6); f(O, q, cor, H.z0 * 0 + z, .0010, .003, None)
    with O.dentro(q): O.mancha(bola(.06, .025 * abre, .205), iris); O.mancha(bola(.06, .025 * abre, .125), '#120c0a'); O.mancha(bola(.00, .10 * abre, .035), '#fff6e4'); O.mancha([(.46, -.2), (.60, -.2), (.60, .1)], '#b5674a')
    l(O, ab([(-1.05 * cauda, .02), (-.72, .04), (-.46, .06), (-.20, .235 * abre), (.12, .27 * abre), (.38, .15 * abre), (.57, -.10)], 6), [.0022, .0030, .0036, .0042, .0044, .0034, .0016], pinta, .4)
    l(O, ab([(-1.02 * cauda, -.05), (-.55, -.03), (-.20, -.185 * abre), (.24, -.18 * abre), (.56, -.10)], 6), [.0010, .0026, .0026, .0022, .0012], pinta, .4)
    if sobr: l(O, ab([(-.98 * cauda, .34), (-.55, .47), (-.05, .60), (.36, .55), (.66, .36)], 6), [.0020, .0036, .0044, .0042, .0018], sobr, .4)


ROSTO = dict(nariz=1., boca=1., queixo=1., testa=0., papada=0.)
def cabeca(L, x, y, k=3.3, pele=HOMEM, peruca='curta', g=0., z=.020, idade=0., barba=None, iris='#4a2a18', brinco=OURO, cor_cab='#231c1c', labio=None, fita_=VERM, abre=1., pescoco=None, vira=False, sorri=.3, ln=LN, **rosto):
    """A head looking right; (x, y): under its ear, at the height of the chin; k: from the chin to the crown. pescoco: where the neck goes (x, y, half width) in L.
    peruca: 'curta' (rows of curls), 'longa' (three falls), 'crespa' (its own cropped hair), 'calva', 'nemes' (the king's cloth), None (what it wears is drawn after)."""
    r = dict(ROSTO, **rosto); H = L.em(x, y, k, g, vira); nz, lb, qx, te, pp = (r[q] for q in ('nariz', 'boca', 'queixo', 'testa', 'papada')); esc = mx(pele, TINTA, .62); lab = labio or mx(pele, '#8c3324', .45)
    if pescoco:
        a = H.p([(-.27, .36) if peruca in ('calva', 'crespa') else (-.27, .20), (.24, .06)]); b = np.asarray(L.p([(pescoco[0] - pescoco[2], pescoco[1]), (pescoco[0] + pescoco[2], pescoco[1])])); T = L.T
        T.forma(ct([(*a[0], 1), (*((a[0] + b[0]) / 2 + (a[1] - a[0]) * .10),), (*b[0], 1), (*b[1], 1), (*((a[1] + b[1]) / 2 - (a[1] - a[0]) * .06),), (*a[1], 1)]), pele, z - .003 + L.z0, .006, .02, linha=(ln, TINTA))
    if pescoco and idade > .4: [T.linha(ab([a[0] + (a[1] - a[0]) * .55 + (b[0] - a[0]) * t, a[1] * .9 + b[1] * .1 + (b[1] - a[1]) * t], 4), [.0004, .0012, .0006], esc, .4) for t in (.15, .35, .55)]
    face = ct([(.18, .97), (.33, .86), (.395 + te, .74), (.402 + te, .655), (.385, .600), (.420, .545), (.392 + .108 * nz, .462), (.392 + .134 * nz, .428), (.392 + .116 * nz, .394), (.435, .374, 1), (.440, .350), (.445 + .028 * lb, .318),
        (.425 + .030 * lb, .290), (.415, .278, 1), (.420 + .028 * lb, .262), (.415 + .024 * lb, .222), (.398, .196), (.425 * qx, .130), (.415 * qx, .055), (.340, .006 - .02 * pp), (.200, .0 - .05 * pp), (.02, .070 - .05 * pp), (-.10, .20), (-.20,
        .36), (-.34, .46), (-.42, .66), (-.33, .90), (-.06, 1.0)], 7)
    f(H, face, pele, z, .0085, .034, ln)
    with H.dentro(face):
        H.mancha(ct([(.40, .362), (.446 + .030 * lb, .322), (.46, .29), (.395, .280), (.345 - .02 * sorri, .285 + .03 * sorri), (.375, .318)], 5), lab)
        H.mancha(ct([(.345 - .02 * sorri, .282 + .03 * sorri), (.44, .274), (.450 + .024 * lb, .240), (.405, .212), (.365, .240)], 5), mix(lab, pele, .25))
        if idade > .1:
            for P, w in (([(.375, .40), (.335, .335), (.325, .25)], 1.), ([(.10, .50), (.17, .455), (.26, .455)], .9), ([(-.02, .60), (-.06, .56), (-.04, .50)], .7), ([(.30, .775), (.18, .80), (.05, .795)], .8), ([(.31, .83), (.20, .855), (.10,
                .85)], .7), ([(.36, .185), (.38, .17), (.41, .175)], .6)):
                l(H, ab(P, 5), [.0004, .0016 * w * min(1, idade * 1.3), .0005], esc, .45)
        if peruca in ('calva', 'crespa'): H.mancha(ct([(.33, .86), (.24, .80), (.08, .76), (.02, .62), (-.10, .58), (-.14, .44), (-.5, .40), (-.5, 1.1), (.25, 1.1)], 6), mx(pele, '#2a201d', .30 if peruca == 'calva' else .55))
    l(H, ab([(.350 - .02 * sorri, .284 + .03 * sorri), (.40, .277), (.447, .279)], 4), [.0022, .0020, .0012], SANG, .5); l(H, ab([(.415, .392), (.445, .412), (.455 + .02 * nz, .400)], 4), [.0010, .0022, .0008], SANG, .5)
    l(H, ab([(.398, .455), (.375, .425), (.392, .390)], 4), [.0006, .0014, .0006], esc, .4)
    olho(H, .232, .560, .235, pele, iris, z + .001, abre=abre, sobr=TINTA if idade < .8 else '#7d736a')
    if peruca not in ('longa', 'nemes', 'curta'):
        o = ct([(-.05, .60), (-.12, .63), (-.185, .57), (-.17, .46), (-.115, .37), (-.075, .355), (-.055, .40), (-.03, .47)], 6); f(H, o, pele, z + .004, .003, .008, LF)
        l(H, ab([(-.065, .575), (-.13, .585), (-.145, .50), (-.105, .43)], 5), [.0006, .0014, .0006], esc, .5); l(H, ab([(-.055, .52), (-.09, .51), (-.095, .46)], 4), .0010, esc, .4)
        if brinco: ou(H, bola(-.095, .315, .040), z + .006, .003, .006)
    if peruca == 'crespa': _crespo(H, z, cor_cab, ln)
    if barba == 'curta':
        b = ct([(-.02, .30), (.10, .17), (.26, .175), (.36, .20), (.415, .185), (.44 * qx, .10), (.41 * qx, -.02), (.28, -.10), (.06, -.02), (-.08, .16)], 6); f(H, b, cor_cab, z + .003, .004, .014, LF)
        with H.dentro(b): [l(H, ab([(-.02 + i * .035, .24 - i * .004), (.0 + i * .038, .10), (.05 + i * .034, -.08)], 4), .0010, mix(cor_cab, '#cfc4b4', .35), .4) for i in range(12)]
    if barba == 'real': trança(H, z)
    if peruca == 'curta': _curta(H, z, cor_cab, fita_, ln)
    if peruca == 'longa': _longa(H, z, cor_cab, fita_, ln)
    if peruca == 'nemes': _nemes(H, z, ln)
    return H


def trança(H, z, cor='#27457f', L_=.62):
    """The plaited beard of the gods, turned up at its end."""
    P = ab([(.33, .03), (.35, -.20), (.38, -.42), (.47, -L_ + .02)], 7); q = mo.fita(P, [.105, .11, .10, .07]); f(H, q, cor, z + .001, .004, .010, LN)
    with H.dentro(q): [l(H, ab([(.24 + i * .008, .0 - i * .052), (.35 + i * .008, -.035 - i * .052), (.46 + i * .008, .0 - i * .052)], 4), .0014, OCRE2, .5) for i in range(12)]


def _crespo(H, z, cor, ln):
    c = ct([(.345, .855), (.24, .795), (.09, .755), (.03, .62), (-.07, .625), (-.13, .62), (-.20, .50), (-.215, .38), (-.36, .42), (-.455, .66), (-.36, .93), (-.06, 1.045), (.20, 1.0)], 7); f(H, c, cor, z + .003, .005, .02, ln)
    with H.dentro(c):
        for j in range(17):
            for i in range(22): H.forma(bola(-.47 + i * .040 + .020 * (j % 2), .37 + j * .041, .021), mix(cor, '#d8cbb8', .10), z + .0035, .0014, .004)
    H.risco(c, ln / H.k, TINTA)


def _curta(H, z, cor, fita_, ln):
    """The short wig: rows of curls, each cut, that hide the ear."""
    c = ct([(.352, .845, 1), (.18, .805), (.075, .74, 1), (.065, .58), (.045, .42, 1), (-.02, .30), (-.13, .18), (-.32, .14), (-.47, .24), (-.545, .46), (-.53, .72), (-.40, .95), (-.12, 1.07), (.18, 1.02), (.32, .92)], 7)
    f(H, c, cor, z + .004, .007, .03, ln)
    with H.dentro(c):
        for j in range(12):
            u = j / 11; P = ab([(.38 - u * .02 - max(0, u - .35) * .62, .90 - u * .60 + max(0, u - .4) * .1), (.0 - u * .10, 1.02 - u * .80), (-.40 - u * .05, .92 - u * .72), (-.62, .70 - u * .62)], 8)
            for p in ao_longo(P, 17): H.forma(bola(*p, .034, .027, .4), mix(cor, '#5a4a44', .35), z + .0052, .0022, .005, linha=(.0009 / H.k, '#0f0b0b'))
    H.risco(c, ln / H.k, TINTA)
    if fita_: faixa(H, [(.352, .838), (.10, .895), (-.22, .845), (-.53, .60)], .062, fita_, z + .011, OCRE2)


def _longa(H, z, cor, fita_, ln, comp=.95):
    """The long wig in three falls; its locks bound with gold at the ends."""
    c = ct([(.352, .850, 1), (.20, .815), (.085, .745, 1), (.075, .55), (.060, .30), (.12, .02), (.20, -.30), (.215, -comp, 1), (-.115, -comp, 1), (-.14, -.40), (-.13, -.05, 1), (-.16, -.40), (-.20, -comp + .06, 1), (-.62, -comp + .10, 1), (-.60,
        -.30), (-.545, .20), (-.545, .66), (-.42, .94), (-.12, 1.07), (.18, 1.02), (.32, .93)], 7)
    f(H, c, cor, z + .004, .007, .03, ln); lu = mix(cor, '#6f7fa8' if cor != '#27457f' else OCRE2, .45)
    with H.dentro(c):
        pregas(H, [(.35, .86), (.06, .80), (-.02, .55), (.0, .20), (.10, -.30), (.13, -comp)], [(.18, 1.02), (-.18, .92), (-.20, .55), (-.17, .20), (-.10, -.30), (-.08, -comp)], 8, .0020, lu, .6)
        pregas(H, [(.10, 1.06), (-.24, .92), (-.27, .50), (-.20, -.1), (-.22, -comp + .06)], [(-.20, 1.06), (-.52, .80), (-.55, .40), (-.60, -.2), (-.62, -comp + .1)], 10, .0020, lu, .6)
        for a, b in (((-.12, .0), (.23, .0)), ((-.64, .06), (-.18, .02))): [l(H, [(a[0], -comp + a[1] + d), (b[0], -comp + b[1] + d)], .0060, OCRE, .4) for d in (.05, .13)]
    H.risco(c, ln / H.k, TINTA)
    if fita_: faixa(H, [(.352, .842), (.08, .90), (-.24, .85), (-.54, .62)], .066, fita_, z + .011, OCRE2, ouro=fita_ == OURO)


def _nemes(H, z, ln, c1=OURO, c2='#27457f'):
    """The king's striped cloth."""
    c = ct([(.36, .84, 1), (.22, .815), (.10, .77, 1), (.06, .52), (.0, .32, 1), (.05, .02), (.10, -.62, 1), (-.24, -.62, 1), (-.27, -.10), (-.55, .02, 1), (-.62, .40), (-.50, .82), (-.20, 1.05), (.14, 1.03), (.30, .93)], 7)
    f(H, c, c2, z + .004, .008, .03, ln)
    with H.dentro(c):
        for i in range(17): u = i / 16; H.ouro(mo.fita(ab([(.42 - .3 * u, 1.05 - u * .52), (-.10, .98 - u * 1.0), (-.70, .66 - u * 1.05)], 6), .030, (0, 0)), z + .0045, .008, .03)
        for i in range(9): H.ouro(caixa(-.30, -.60 + i * .072, .14, -.572 + i * .072), z + .0052, .006, .02)
    H.risco(c, ln / H.k, TINTA); q = mo.fita(ab([(.375, .85), (.20, .84), (.08, .78), (.0, .70)], 6), .060, (0, 0)); ou(H, q, z + .012, .003, .008)


def asa3(L, topo, comp, ang, n=17, cores=None, z=.010, larg=1., ombro=.62, fio=OCRE2, sombra=0., ln=.0022, passo_z=.00018):
    """A wing hung from its upper edge (topo: from the shoulder to the tip): long quills, coverts, small feathers, the scaled arm.
    comp: the quills' lengths along the edge; ang: how they point, from the body to the tip. cores: longas, ponta, medias, ponta2, curtas, braco (lists)."""
    c = dict(dict(longas=[AZUL, '#2f7f8f'], ponta=['#1c2340'], medias=[VERM], ponta2=[OCRE], curtas=[GESSO, TURQ], braco=[AZUL2]), **(cores or {})); so = (lambda q: mix(q, '#3a2f3a', sombra)) if sombra else (lambda q: q)
    E = ao_longo(topo, 60); em = lambda t: np.array([np.interp(t, np.linspace(0, 1, 60), E[:, j]) for j in (0, 1)]); vao = np.hypot(*np.diff(E, axis=0).T).sum()
    C = lambda t: np.interp(t, np.linspace(0, 1, len(comp)), comp); A = lambda t: np.interp(t, np.linspace(0, 1, len(ang)), ang)
    for fila, (m, k, w, cs, ps, de) in enumerate(((n, 1., 1., c['longas'], c['ponta'], .80), (n + 1, .60, .98, c['medias'], c['ponta2'], .74), (n + 3, .335, .90, c['curtas'], None, 1))):
        for i in range(m - 1, -1, -1):
            t = (i + .35) / m; o = em(t); a = A(t); q = C(t) * k; h = vao / m * larg * w * .60 * (1 + .25 * t); F_ = L.em(o[0], o[1], 1., a)
            g = ct([(0, h * .75, 1), (q * .6, h * 1.02), (q * .90, h * .86), (q, 0), (q * .90, -h * .86), (q * .6, -h * 1.02), (0, -h * .75, 1)], 5); zz = z + .0030 * fila + (m - i) * passo_z
            f(F_, g, so(cs[i % len(cs)]), zz, .0024, .007, None)
            with F_.dentro(g):
                if ps:
                    x = q * de; F_.mancha(ct([(x, h * 1.3, 1), (x + h * .55, 0), (x, -h * 1.3, 1), (q * 1.1, -h * 1.3, 1), (q * 1.1, h * 1.3, 1)], 4), so(ps[i % len(ps)])); l(F_, ab([(x, h * 1.2), (x + h * .55, 0), (x, -h * 1.2)], 4), .0016, so(fio), .3)
                l(F_, [(q * .12, 0), (q * .92, 0)], [.0024 if fila == 0 else .0016, .0006], so(fio), .5)
            F_.risco(g, ln / F_.k, TINTA)
    b = mo.fita(E, [ombro, ombro * .95, ombro * .72, ombro * .40]); f(L, b, so(c['braco'][0]), z + .0112, .005, .014, None)
    with L.dentro(b):
        T_ = np.gradient(E, axis=0); T_ /= np.hypot(*T_.T)[:, None]; m = int(vao / (ombro * .30))
        for i in range(m):
            for j in range(-2, 3):
                t = (i + .5 * (j % 2)) / m; o = em(t); d = np.array([np.interp(t, np.linspace(0, 1, 60), T_[:, q]) for q in (0, 1)]); r = ombro * .17; w = o + np.array([-d[1], d[0]]) * j * r * 1.15; th = atan2(d[1], d[0]) + np.linspace(-1.4, 1.4, 7)
                l(L, np.stack([w[0] + np.cos(th) * r, w[1] + np.sin(th) * r], 1), .0014, so(fio), .5)
    L.risco(b, LN / L.k, TINTA)


# ------------------------------ what they hold, what is behind them ------------------------------
def cetro(L, x, y0, y1, z=.018, cor='ouro', w=.24, vira=False):
    """The tall staff with a beast's head, forked at its foot."""
    C = L.em(x, 0, 1., 0, vira); f(C, [(-w * .5, y0 + .3), (w * .5, y0 + .3), (w * .5, y1), (-w * .5, y1)], cor, z, .0035, .006, LF)
    [f(C, mo.fita(ab([(0, y0 + .5), (s * .18, y0 + .15), (s * .42, y0 - .15)], 5), [w * .9, w * .7, w * .4]), cor, z, .003, .006, LF) for s in (-1, 1)]
    f(C, ct([(-w * .5, y1 - .2, 1), (-w * .8, y1 + .5), (-.52, y1 + 1.35, 1), (-.10, y1 + 1.02), (.18, y1 + .72), (.75, y1 + .52), (1.35, y1 + .05), (1.42, y1 - .22, 1), (.95, y1 - .10), (.55, y1 + .02), (w * .5, y1 - .2, 1)]), cor, z + .001, .004,
        .010, LF)
    C.mancha(bola(.12, y1 + .42, .08), TINTA)


def ankh(L, x, y, k=1., g=0., z=.026, cor='ouro'):
    """The sign of life, held by its loop: (x, y) where the hand takes it."""
    A = L.em(x, y, k, g); a = np.linspace(-pi / 2 + .30, 3 * pi / 2 - .30, 30); f(A, mo.fita([(cos(t) * .50, .20 + sin(t) * .74) for t in a], .26, (0, 0)), cor, z, .0035, .008, LF)
    f(A, ct([(-.15, -.52, 1), (.15, -.52, 1), (.26, -2.2, 1), (-.26, -2.2, 1)]), cor, z, .0035, .008, LF); f(A, ct([(-.95, -.34, 1), (-.95, -.92, 1), (0, -.76), (.95, -.92, 1), (.95, -.34, 1), (0, -.50)]), cor, z + .001, .0035, .008, LF)


def estrelas(T, pts, z=.001, cor='ouro'):
    """Five-pointed stars where told: (x, y, r[, turn])."""
    for i, p in enumerate(pts):
        x, y, r = p[:3]; g = p[3] if len(p) > 3 else .2 * sin(i * 2.4); q = [(x + r * (1 if j % 2 == 0 else .34) * sin(g + j * pi / 5), y + r * (1 if j % 2 == 0 else .34) * cos(g + j * pi / 5)) for j in range(10)]
        T.ouro(q, z, .003, .006, linha=(.0012, '#0c1430')) if cor == 'ouro' else T.forma(q, cor, z, .002, .005, linha=(.0012, TINTA))


def garca_voa(L, q='branca', z=.004):
    """A heron leaving the water, one unit from bill to feet, flying right: the far wing up, the near one sweeping back, neck in its S, legs trailing."""
    c, s_, ponta = {'branca': ('#fbf6e8', '#cfcab4', '#ded3b4'), 'cinza': ('#a9bcc4', '#6d828c', '#36444e'), 'rubra': ('#c87a55', '#9a5238', '#5a2c22')}[q]
    def asa(x, y, a, zz, kk, inv=1):
        W = L.em(x, y, kk, a); T_ = [(0, 0), (.24, .07), (.50, .06), (.74, -.02)]
        E = ao_longo(T_, 30)
        for i in range(9):
            t = 1 - i / 8; o = E[int(t * 27)]; b = -1.9 + 1.75 * t; k_ = .24 + .12 * t; d = np.array([cos(b), sin(b)]) * k_; n_ = np.array([-d[1], d[0]]) * .13
            f(W, ct([tuple(o - n_), tuple(o + d * .7 - n_ * 1.2), (*(o + d), 1), tuple(o + d * .7 + n_ * 1.2), tuple(o + n_)], 5), ponta if t > .45 else c, zz + .0001 * i, .002, .006, .0014)
        for i in range(7):
            t = 1 - i / 6.5; o = E[int(t * 26)]; b = -1.75 + 1.3 * t; d = np.array([cos(b), sin(b)]) * .15; n_ = np.array([-d[1], d[0]]) * .24
            f(W, ct([tuple(o - n_), tuple(o + d - n_), tuple(o + d * 1.25), tuple(o + d + n_), tuple(o + n_)], 5), mix(c, s_, .35), zz + .0015 + .0001 * i, .002, .005, .0012)
        f(W, mo.fita(E, [.085, .075, .055, .02]), c, zz + .003, .004, .010, LF)
    asa(.02, .06, 1.35, z, .74)
    for d in (0, .022): l(L, ab([(-.18, -.06 + d), (-.34, -.10 + d * 1.6), (-.50, -.11 + d * 2), (-.57, -.09 + d * 2)], 6), [.0034, .0026, .0030, .0010], '#d9953c' if q != 'cinza' else '#4a4438', .4)
    p = ab([(.13, .03), (.24, .02), (.29, .10), (.24, .18), (.29, .26), (.37, .26)], 8); f(L, mo.fita(p, [.13, .080, .058, .05, .055, .06]), c, z + .005, .005, .012, LF)
    f(L, ct([(.40, .285, 1), (.62, .245, 1), (.40, .235, 1)], 4), '#e8a53c', z + .0052, .002, .004, LF); f(L, bola(.375, .260, .046, .034), c, z + .0055, .004, .008, LF); L.mancha(bola(.388, .268, .010), TINTA)
    l(L, ab([(.35, .285), (.27, .315), (.17, .30)], 5), [.0026, .0006], s_ if q == 'branca' else ponta, .4)
    f(L, ct([(-.32, -.055, 1), (-.14, -.095), (.06, -.085), (.18, -.02), (.21, .06), (.11, .10), (-.08, .06)]), c, z + .006, .008, .02, LF); asa(.06, .05, 2.05, z + .008, .62)


def cor_so(povo, faz, nomes):
    """--cor: only the drawing, without the stone nor the years (a second each): to look at the shapes while they are sought."""
    global acaba; ras = os.path.join(RASCUNHO, povo); os.makedirs(ras, exist_ok=True); P = []
    def so(T, **k): F = T.F; a = T.sup[0].makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]; P.append(Image.fromarray(a).resize((640, 720), Image.LANCZOS))
    antes, acaba = acaba, so
    for k in nomes:
        try: faz[k]()
        except Exception: import traceback; traceback.print_exc()
    acaba = antes; S = Image.new('RGB', (650 * len(P), 720)); [S.paste(p, (650 * i, 0)) for i, p in enumerate(P)]; S.save(os.path.join(ras, 'cor-' + '-'.join(nomes) + '.png')); print(os.path.join(ras, 'cor-' + '-'.join(nomes) + '.png'))


# ================================ the Scribe ================================
def monte(T, x, y, w, h, seed, z=.003, c0='#f0cd78', c1='#bd8737', n=520):
    """A heap of counted wheat: its slope a little uneven, grain on grain."""
    g = np.random.default_rng(seed); c = ct([(x - w, y, 1), (x - w * .72, y + h * .34), (x - w * .40, y + h * .72), (x - w * .12, y + h * .97), (x + w * .10, y + h * .98), (x + w * .43, y + h * .70), (x + w * .74, y + h * .32), (x + w, y, 1)])
    T.forma(c, (c0, c1, (x - w * .3, y + h), (x + w * .4, y)), z, .010, .07, linha=(LN, TINTA), tom=0)
    with T.dentro(c):
        for i in range(n):
            u, v = g.uniform(-1, 1), g.uniform(0, 1) ** 1.2; X, Y = x + u * w * (1 - v * .96), y + v * h; a = -u * 1.0 + g.normal(0, .5)
            T.forma(bola(X, Y, .0072, .0030, a, 8), mix(c0, ('#8a5a22', '#fff0c0', '#d59b42')[i % 3], g.uniform(.15, .6)), z + .0006, .0035, .05, tom=0)
    T.risco(c, LN, TINTA)


def contas_do_escriba(L, x, y, colunas, seed=1, w=.0026, cor=TINTA, cor2=VERM, p=.40):
    """Invented marks in columns, as a hurried hand makes them: strokes, hooks, dots. (Nothing is written.)"""
    g = np.random.default_rng(seed)
    for i, n in enumerate(colunas):
        for j in range(n):
            X, Y = x + i * p * 1.05, y - j * p; c = cor2 if j == 0 else cor; k = int(g.integers(6)); s = p * .34
            P = [[(-s, 0), (s, .1 * s)], [(-s, s), (-s * .2, -s * .4), (s, -s * .1)], [(-s * .6, s), (-s * .5, -s)], [(-s, -s * .3), (0, s * .8), (s, -s * .3)], [(-s, .3 * s), (0, -.3 * s), (s, .5 * s)], [(-s * .4, -s), (s * .5, 0), (-s * .3, s)]][k]
            l(L, ab([(X + a, Y + b) for a, b in P], 4), [w, w * .6], c, .3); k in (0, 2) and l(L, ab([(X + a + s * .1, Y + b - s * .8 if k == 0 else Y + b) for a, b in P], 4) + [(s * .8 if k == 2 else 0), 0], [w * .8, w * .5], c, .3)


def escriba():
    """From the front, his legs crossed under the linen that is his table; the head turned to what he counts; the wheat behind him in three hills."""
    T = folha_nova('#9db9bf', 21); T.mancha(caixa(0, 0, .8, .9), ('#b9cbc6', '#86a9b4', (.4, .15), (.4, .9)))
    T.forma(caixa(-.1, -.1, .9, .150), '#c99b52', .001, .002, .01, tom=0, linha=(LF, TINTA))
    for i in range(34):                                               # (the mat of reeds he sits on)
        for j in range(3): x = -.02 + i * .026 + .013 * (j % 2); T.forma(caixa(x, .020 + j * .042, x + .0225, .058 + j * .042), ('#d8b066', '#b98842', '#8aa05a')[(i + j * 2) % 3 if (i + j) % 4 else 1], .002, .003, .008, linha=(.0014, '#5a3d1c'))
    monte(T, .115, .152, .175, .44, 3); monte(T, .705, .152, .165, .50, 4); monte(T, .57, .152, .13, .30, 5, .005, '#e9bd62', '#ab7430', 330)
    M = T.em(0, 0, .058)                                              # (each hill has its count above it: strokes and arches, red and black)
    for x, y, n, c in ((.655, .725, 4, VERM), (.645, .682, 5, '#33404a'), (.055, .652, 3, VERM), (.048, .612, 4, '#33404a')):
        for i in range(n): l(M, [((x + i * .022) / .058, y / .058), ((x + i * .022) / .058, (y + .028) / .058)], .0042, c, .4)
    u = .0555; L = T.em(.40, .100, u); pele = HOMEM
    # the crossed shins and the feet, under the hem
    perna(L, (3.9, 1.7), (3.3, .95), (-1.1, .10), mix(pele, TINTA, .10), .006, 1, .92, None); perna(L, (-3.9, 1.7), (-3.3, .95), (1.1, .10), pele, .008, -1, .92, None)
    for s, z in ((-1, .009), (1, .011)):
        f(L, ct([(s * 1.0, .62), (s * 1.9, .66), (s * 2.7, .40), (s * 2.95, .02), (s * 2.6, -.36), (s * 1.7, -.42), (s * .9, -.28), (s * .7, .2)]), pele, z, .006, .02)
        [f(L, bola(s * (2.84 - .10 * abs(i - 1)), .34 - i * .24, .17, .13), pele, z + .001, .003, .008, LF) for i in range(4)]
    # the linen drawn tight from knee to knee
    c = ct([(-1.75, 4.6, 1), (-2.7, 4.1), (-4.3, 3.2), (-5.25, 2.1), (-5.20, 1.25), (-4.5, .78, 1), (-2.4, .62), (0, .74), (2.4, .62), (4.5, .78, 1), (5.20, 1.25), (5.25, 2.1), (4.3, 3.2), (2.7, 4.1), (1.75, 4.6, 1)])
    coxas = [ct([(s * .6, 3.6), (s * 2.4, 3.4), (s * 4.4, 2.55), (s * 5.0, 1.7), (s * 4.5, 1.15), (s * 2.6, 1.3), (s * .7, 1.7)]) for s in (-1, 1)]
    linho(L, c, None, None, 0, carnes=coxas, pele=pele, z=.013, red=.010, omb=.05, alfa=.24)
    with L.dentro(c):
        for s in (-1, 1): pregas(L, [(s * .3, 4.5), (s * .4, 2.6), (s * .5, .6)], [(s * 1.7, 4.6), (s * 4.0, 2.7), (s * 5.4, 1.3)], 13, .0017)
        l(L, ab([(-4.9, .95), (-2.4, .82), (0, .94), (2.4, .82), (4.9, .95)], 8), .0075, AZUL2, .3)
    L.risco(c, LN / u, TINTA)
    B = tronco(L, 0, 4.4, 0, 'tunica', cint=1.72, larg=1.08, cinta=AZUL, z=.016, alt=1.02)
    l(B, ab([(-1.0, 1.35), (0, 1.12), (1.1, 1.35)], 6), [.0006, .0022, .0006], PREGA, .5)   # (the comfortable belly of one who sits for a living)
    # the sheet across his lap, its two rolls
    f(L, ct([(-3.0, 1.55, 1), (3.0, 1.55, 1), (3.0, 4.05, 1), (-3.0, 4.05, 1)]), '#ecd9a6', .026, .0015, .004)
    P = L.em(0, 0, 1.); [l(P, [(-3, 1.6 + i * .16), (3, 1.62 + i * .16)], .0008, '#cbb074', .2, alfa=.7) for i in range(15)]; contas_do_escriba(P, -2.25, 3.62, (5, 5, 5, 5, 3), 4, .0030, p=.42)
    for x, w in ((-3.15, .42), (3.1, .58)):
        f(L, ct([(x - w, 1.38), (x, 1.22), (x + w, 1.38), (x + w, 4.2), (x, 4.36), (x - w, 4.2)], 5), '#d9bf82', .027, .010, .024); [l(L, [(x - w * .4 + i * w * .5, 1.42), (x - w * .4 + i * w * .5, 4.15)], .0010, '#a98a4c', .4) for i in range(3)]
        f(L, bola(x, 4.2, w * .92, .17), '#f3e6bd', .030, .002, .006, LF); l(L, mo.espiral(x, 4.2, w * .55, .04, 0, 1.6) * [1, .30] + [0, 4.2 * .70], .0010, '#8a6d38')
    colar(L.em(0, 9.0 - .1), 0, 0, [(1.35, [VERM]), (1.72, [TURQ, AZUL, TURQ, GESSO]), (2.10, [OCRE, VERM, AZUL])], z=.026, gotas=None, fio=OCRE)
    # the arm that holds the roll, the head, the arm that writes
    braco(L, (2.72, 7.95), (4.15, 5.55), (3.45, 3.55), pele, 'punho', .029, 1, g=-.15, pulso=None); manga(L, (2.72, 7.95), (4.15, 5.55), .60, z=.032)
    cabeca(L, .02, 9.70, 3.85, pele, 'curta', z=.026, idade=.42, papada=1.0, nariz=1.05, sorri=.8, pescoco=(0, 8.75, .92), fita_=AZUL2, abre=.86, g=-.05)
    p0, p1 = (-1.75, 11.35), (.98, 12.72); f(L, mo.fita([p0, p1], [.13, .16, .05]), '#b98a42', .034, .003, .006, LF); f(L, mo.fita([(.72, 12.59), p1], [.12, .03]), TINTA, .0345, .002, .004, None)
    braco(L, (-2.72, 7.95), (-3.55, 5.0), (-.62, 4.35), pele, 'pena', .031, -1, g=-.42, pulso=None, kmao=1.12); manga(L, (-2.72, 7.95), (-3.55, 5.0), .52, z=.034)
    h = (.72, 3.70); f(L, mo.fita([(h[0] - 1.05, h[1] + 2.3), (h[0], h[1])], [.11, .13, .05]), '#b98a42', .036, .003, .006, LF); f(L, mo.fita([(h[0] - .10, h[1] + .22), (h[0] + .06, h[1] - .14)], [.11, .02]), TINTA, .0362, .002, .004, None)
    # his palette, his water, and the goose who counts too
    Q = T.em(.115, .055, .052, -.04); f(Q, caixa(-1.7, -.42, 1.7, .42), '#8a5a30', .012, .004, .010); [f(Q, bola(x, 0, .27), q, .014, -.0015, .006, LF) for x, q in ((-1.2, TINTA), (-.5, VERM))]
    f(Q, caixa(.1, -.16, 1.5, .16), '#5a3518', .0125, -.001, .004, LF); f(Q, mo.fita([(.2, .02), (1.9, .06)], [.12, .05]), '#d9b36a', .015, .002, .004, LF)
    ep.pousa(T.em(.715, .132, .185, 0, True), 'ganso', 'anda')
    return acaba(T)


# ================================ Ra ================================
def cabeca_falcao(L, x, y, k=3.9, z=.024, g=0., vira=False, peruca='#27457f', fio=OCRE2, ln=LN, pescoco=None, comp=.80, ouro_=False):
    """The falcon's head on a god's shoulders: the white cheek with its dark tear, the hooked beak, the round eye; the wig in three falls."""
    H = L.em(x, y, k, g, vira); C = ('#f6ecd6', '#e2cfa4', (0, .7), (0, 0))
    tras = ct([(-.02, .98, 1), (-.30, .95), (-.52, .72), (-.60, .35), (-.64, -.1), (-.70, -comp + .05, 1), (-.20, -comp - .02, 1), (-.10, -.2), (.0, .3, 1)]); f(H, tras, peruca, z, .007, .03, ln)
    with H.dentro(tras): pregas(H, [(.0, 1.0), (-.18, .75), (-.20, .2), (-.18, -comp)], [(-.05, 1.05), (-.52, .72), (-.62, .2), (-.70, -comp)], 8, .0024, fio, .6)
    H.risco(tras, ln / H.k, TINTA)
    face = ct([(-.12, .98), (.10, 1.035), (.32, .975), (.47, .845), (.545, .70), (.50, .55), (.42, .44), (.35, .30), (.33, .10), (.36, -.12), (.10, -.24), (-.16, -.12), (-.22, .30), (-.26, .70)], 7)
    f(H, face, C if not ouro_ else 'ouro', z + .002, .009, .04, ln)
    with H.dentro(face):
        H.mancha(ct([(-.4, 1.2), (.7, 1.2), (.62, .80), (.40, .845), (.14, .86), (-.02, .74), (-.10, .50), (-.12, .1), (-.4, .0)], 7), AZUL2)
        for i in range(11): l(H, ab([(-.20 + i * .055, .72 + .012 * i), (-.13 + i * .058, .88), (-.02 + i * .058, 1.03)], 4), .0011, '#cfe0dd', .3, alfa=.8)
        [H.mancha(bola(.02 + .075 * i + .037 * (j % 2), .02 + .085 * j, .013, .022), '#a98a5c') for i in range(5) for j in range(4)]
    f(H, ct([(.175, .575, 1), (.285, .565, 1), (.285, .40), (.215, .27), (.085, .185, 1), (.155, .33), (.185, .45)], 7), '#241d1e', z + .0045, .003, .010, None)
    f(H, ct([(.34, .56, 1), (.42, .555, 1), (.405, .47), (.365, .40, 1), (.355, .48)], 6), '#241d1e', z + .0045, .002, .006, None)
    bico = ct([(.475, .845, 1), (.60, .825), (.715, .735), (.765, .60), (.755, .47), (.715, .375, 1), (.675, .47), (.600, .525), (.50, .545), (.445, .60, 1), (.44, .72)], 7); f(H, bico, ('#59636c', '#22262c', (.5, .8), (.75, .4)), z + .005, .009, .03, ln)
    with H.dentro(bico): H.mancha(ct([(.40, .90), (.555, .86), (.575, .72), (.53, .55), (.40, .52)], 6), OCRE); l(H, ab([(.45, .612), (.57, .602), (.68, .545)], 5), [.0022, .0020, .0008], TINTA, .5); H.mancha(bola(.535, .715, .020, .028), TINTA)
    H.risco(bico, ln / H.k, TINTA)
    e = (.245, .705); f(H, bola(*e, .128, .118), TINTA, z + .0048, .001, .004, None); ou(H, bola(*e, .098), z + .0052, .004, .010, None) if ouro_ != 1 else f(H, bola(*e, .098), '#e8903a', z + .0052, .004, .01, None)
    H.mancha(bola(e[0] + .008, e[1], .060), '#140d0b'); H.mancha(bola(e[0] - .018, e[1] + .030, .017), '#fff6e0')
    l(H, ab([(.02, .70), (.10, .775), (.22, .845), (.34, .835), (.43, .765)], 6), [.0020, .0044, .0052, .0046, .0016], TINTA, .5); l(H, ab([(.13, .68), (.03, .635), (-.06, .625)], 5), [.0040, .0030, .0010], TINTA, .5)
    frente = ct([(.06, .20, 1), (.16, .05), (.33, .02, 1), (.36, -.3), (.37, -comp, 1), (-.06, -comp, 1), (-.02, -.3)]); f(H, frente, peruca, z + .003, .007, .02, ln)
    with H.dentro(frente): pregas(H, [(.08, .16), (.02, -.3), (-.02, -comp)], [(.32, .06), (.33, -.3), (.34, -comp)], 5, .0024, fio, .6)
    H.risco(frente, ln / H.k, TINTA)
    for a, b in (((-.075, -comp + .05), (.385, -comp + .05)), ((-.72, -comp + .10), (-.19, -comp + .04))): ou(H, mo.fita([a, b], .075, (0, 0)), z + .012, .003, .008)
    return H


def naja(L, x, y, k=1., g=0., vira=False, z=.02, cor='ouro', cores=(AZUL, VERM, TURQ)):
    """A cobra reared, k tall, looking right."""
    N = L.em(x, y, k, g, vira); f(N, mo.fita(ab([(.02, .06), (-.16, .02), (-.30, .10), (-.24, .22), (-.38, .26)], 8), [.13, .13, .11, .08, .02]), cor, z - .001, .004, .010, LF)
    c = ct([(-.07, .0, 1), (-.12, .16), (-.235, .36), (-.235, .56), (-.13, .76), (-.075, .90), (-.02, .985), (.10, 1.01), (.235, .955), (.335, .87), (.315, .825), (.18, .815), (.115, .75), (.165, .58), (.165, .36), (.10, .16), (.07, .0, 1)])
    f(N, c, cor, z, .005, .016, LF)
    with N.dentro(c), N.dentro(ct([(-.02, .0, 1), (.0, .3), (.02, .6), (.02, .76), (.3, .76, 1), (.3, .0, 1)])):
        for i in range(7): f(N, mo.fita([(-.03, .06 + i * .10), (.17, .06 + i * .10)], .062, (0, 0)), cores[i % len(cores)], z + .002, .002, .004, None)
    l(N, ab([(-.06, .08), (-.13, .36), (-.11, .58), (-.02, .74)], 5), .0010, TINTA, .4); l(N, ab([(.33, .855), (.22, .865), (.14, .89)], 4), .0012, TINTA, .4)
    N.mancha(bola(.115, .935, .036, .026), TINTA); N.mancha(bola(.122, .940, .012), GESSO); return N


def trono_penas(L, x0, x1, h, z=.008, enc=1.7):
    """The block a god sits on: its panel of feathers, the low back with the folded cloth."""
    f(L, [(x0, 0), (x1, 0), (x1, h), (x0 + .55, h), (x0 + .55, h + enc), (x0, h + enc)], 'ouro', z, .004, .010); a, b, c, d = x0 + .32, .30, x1 - .32, h - .38; f(L, caixa(a, b, c, d), AZUL, z + .0015, .001, .004, LF); p = .42
    with L.dentro(caixa(a, b, c, d)):
        for j in range(int((d - b) / (p * .72)) + 2):
            for i in range(int((c - a) / p) + 2):
                X, Y = a + (i + .5 * (j % 2)) * p, d + .1 - j * p * .72
                f(L, ct([(X - p * .5, Y + p * .5), (X + p * .5, Y + p * .5), (X + p * .46, Y), (X, Y - p * .55), (X - p * .46, Y)], 4), (TURQ, AZUL2, VERM, AZUL2, VERDE)[(i + 2 * j) % 5], z + .002 + .0003 * (j % 2), .002, .005, .0010, OCRE2)
    L.risco(caixa(a, b, c, d), LF / L.k, TINTA); f(L, ct([(x0 - .18, h + enc + .28), (x0 + .35, h + enc + .42), (x0 + .82, h + enc + .1), (x0 + .80, h + .30, 1), (x0 + .20, h + .30, 1), (x0 - .12, h + enc - .8)]), VERM, z + .004, .006, .015)
    f(L, caixa(x0 - .02, h - .05, x1 + .12, h + .34), VERM, z + .003, .005, .010)


def feixe(T, topo, base, n, z=.010, c0='#5d9152', c1='#2f6a4a', amarra=(), fio='#173527'):
    """A papyrus boat's hull between its two lines: the bundles that run its length, the bindings that hold them (at these shares of the length)."""
    A, B = ao_longo(topo, 60), ao_longo(base, 60); c = np.concatenate([A, B[::-1]]); m = A[30]; b = B[30]; T.forma(c, (c0, c1, tuple(m), tuple(b)), z, .014, .035, linha=(LN, TINTA), tom=0)
    with T.dentro(c):
        for i in range(1, n): P = A + (B - A) * i / n; T.linha(P, .0024, fio, .7); T.linha(P + (0, .0035), .0012, '#a9c97a', 0, alfa=.7)
        for t in amarra:
            i = int(t * 59); d = np.gradient(A, axis=0)[i]; d /= np.hypot(*d)
            for e in (-.007, 0, .007): q = mo.fita([A[i] + d * e * 1.2, (A[i] + B[i]) / 2 + d * e, B[i] + d * e * 1.2], .0062, (0, 0)); T.ouro(q, z + .001, .013, .035, linha=(.0012, TINTA))
    T.risco(c, LN, TINTA); return A, B


def ra():
    """The falcon-headed one enthroned in the boat of day, his own disc behind his head; gold flesh; the night with its stars over him, the light under him."""
    T = folha_nova('#142257', 31); C = (.385, .690); T.mancha(caixa(0, 0, .8, .9), ('#2d6fa6', '#0f1a48', (.4, .28), (.4, .86))); T.mancha(caixa(0, .08, .8, .30), ('#f0a950', '#2d6fa6', (.4, .13), (.4, .30)))
    for i in range(36):                                               # (the rays: wedges of light, every other one of leaf)
        a = 2 * pi * (i + .5) / 36; w = .034 if i % 2 else .020; q = [(C[0] + r * cos(a + s * w), C[1] + r * sin(a + s * w)) for r, s in ((.19, -.8), (1.1, -1), (1.1, 1), (.19, .8))]
        T.mancha(q, '#f3c469', .20 if i % 2 else .12); i % 2 or T.ouro(mo.fita([(C[0] + .185 * cos(a), C[1] + .185 * sin(a)), (C[0] + (.27 if i % 4 else .325) * cos(a), C[1] + (.27 if i % 4 else .325) * sin(a))], [.006, .001]), .001, .002, .003, tom=0)
    g = np.random.default_rng(4)
    E = [(x, y, r) for x, y, r in ((.21, .865, .012), (.285, .84, .008), (.60, .855, .013), (.655, .80, .009), (.70, .735, .012), (.755, .67, .009), (.64, .70, .007), (.52, .872, .008), (.745, .565, .010), (.045, .69, .011), (.115, .655, .008),
        (.055, .585, .008), (.16, .60, .010), (.10, .52, .007), (.685, .60, .007), (.17, .70, .007), (.76, .77, .007))]
    estrelas(T, E)
    # his disc, with its cobra
    T.ouro(bola(*C, .176, n=80), .003, .006, .02, linha=(LN, TINTA)); T.forma(bola(*C, .146, n=80), ('#ec8234', '#a92f1c', C, .150), .005, .012, .10, linha=(LF, TINTA), tom=0); n = 40
    for i in range(n): a = 2 * pi * i / n; T.forma(bola(C[0] + .161 * cos(a), C[1] + .161 * sin(a), .0068), (AZUL, TURQ)[i % 2], .010, .004, .007, linha=(.0012, TINTA))
    # the water, the steering oars, the oars in the light
    T.forma(caixa(-.1, -.1, .9, .128), ('#1c5f86', '#123a66', (0, .13), (0, 0)), .001, .001, .01, tom=0); ep.ziguezague(T, -.05, .85, .012, .118, .019, .046, .0050, .0026, '#7fc3c4', 3, .8)
    for i, x in enumerate((.18, .27, .36, .45, .54, .63)):
        r = [(x + .035, .20), (x - .035, .035)]; T.forma(mo.fita(r, .0085), '#8a4a2c', .006, .003, .004, linha=(LF, TINTA)); P = T.em(x - .035, .040, 1., -.40)
        f(P, ct([(0, .035, 1), (-.018, .0), (-.016, -.035), (0, -.052, 1), (.016, -.035), (.018, .0)]), (VERM, OCRE2)[i % 2], .0065, .004, .008, LF); l(P, [(0, .02), (0, -.045)], .0014, TINTA)
    T.linha([(.02, .118), (.20, .112), (.42, .119), (.62, .112), (.79, .118)], .0040, '#e9f3e4', .2, alfa=.8)
    topo = [(.040, .455), (.052, .36), (.090, .265), (.175, .212), (.30, .198), (.46, .196), (.60, .208), (.690, .262), (.735, .36), (.752, .455)]
    base = [(.018, .450), (.018, .33), (.052, .205), (.140, .128), (.28, .096), (.46, .093), (.62, .118), (.725, .195), (.770, .33), (.778, .452)]
    for x, k in ((.095, 0), (.135, .02)):
        T.forma(mo.fita([(x + .055, .43 - k), (x - .075, .03)], .011), '#9a5530', .012, .004, .005, linha=(LF, TINTA)); P = T.em(x - .072, .040, 1., -.32)
        f(P, ct([(0, .085, 1), (-.026, .02), (-.022, -.05), (.022, -.05), (.026, .02)]), OCRE2, .0125, .005, .010); [l(P, [(q, .05 - abs(q) * 2), (q, -.045)], .0014, VERM) for q in (-.010, 0, .010)]
        ou(T, bola(x + .058, .437 - k, .013), .014, .004, .008)
    feixe(T, topo, base, 6, .014, amarra=(.10, .16, .30, .42, .58, .70, .84, .90))
    ep.umbela(T, .030, .450, .085, .30, 1., .95, .013); ep.umbela(T, .765, .450, .085, -.30, 1., .95, .013)
    O = T.em(.655, .190, .036, .28); olho(O, 0, 0, 2.0, GESSO, '#3a2217', z=.030, cor='#f8f0de')
    f(T.em(0, 0), mo.fita([(.13, .213), (.30, .207), (.50, .206), (.655, .222)], .016, (0, 0)), VERM, .0285, .003, .006, LF); [T.ouro(bola(.16 + i * .032, .2085 + .0004 * abs(i - 8), .0042), .031, .002, .004) for i in range(15)]
    ep.garca(T.em(.672, .240, .165), 'para', True)
    # the god on his seat
    u = .0385; L = T.em(.335, .214, u); pele = 'ouro'; sh = 9.5
    trono_penas(L, -3.1, 2.05, 4.45); braco(L, (2.45, sh), (3.95, 7.0), (6.05, 7.75), pele, 'punho', .016, 1, alto=AZUL)
    perna(L, (.8, 5.35), (4.9, 5.25), (4.15, 1.05), pele, .012, 1, .88); perna(L, (.3, 5.35), (4.4, 5.25), (3.55, 1.05), pele, .013, 1, .88)
    saia = ct([(-1.45, 6.25, 1), (-2.15, 5.5), (-2.05, 4.75, 1), (1.6, 4.62), (2.65, 4.30), (2.95, 3.4), (2.70, 2.05, 1), (4.0, 1.86), (5.35, 2.0, 1), (5.80, 3.8), (5.85, 5.2), (5.25, 6.10), (3.2, 6.45), (1.5, 6.75, 1)])
    linho(L, saia, [(-1.6, 5.9), (.6, 5.0), (2.7, 4.7), (3.1, 3.6), (2.85, 2.0)], [(1.2, 6.8), (3.3, 6.45), (5.3, 6.0), (5.8, 4.6), (5.3, 1.9)], 15, z=.018, carnes=[membro([(.5, 5.3, 1, 1), (4.6, 5.3, .8, .8), (4.0, 1.5, .7, .7)])], pele='#d99a4a',
        barra=([(2.6, 2.22), (4.0, 2.03), (5.5, 2.18)], AZUL2), red=.009)
    faixa(L, [(.6, 6.4), (3.4, 5.9), (4.6, 5.2), (4.75, 2.5)], [.8, .75, .8, 1.0], AZUL, .025, OCRE2)
    B = tronco(L, 0, 5.95, 0, 'escamas', cinta=OURO, z=.018, cores=(TURQ, AZUL2, '#2c8f7f', AZUL2)); [ou(B, mo.fita(ab([(s * 1.05, 4.5), (s * 1.0, 3.2)], 4), .42, (0, 0)), .0265, .003, .006) for s in (-1, 1)]
    colar(L, 0, 10.45, [(1.40, [VERM]), (1.85, [TURQ, AZUL, TURQ]), (2.30, ['ouro', VERM]), (2.75, [AZUL, TURQ, GESSO])], z=.028)
    cetro(L, 6.88, .2, 11.4, .020, w=.27)
    mao(L, 6.05, 7.75, .34, 'punho', pele, .0235, k=1.)
    cabeca_falcao(L, .02, 10.75, 4.05, .0300, comp=.62)
    braco(L, (-2.45, sh), (-2.75, 6.55), (1.55, 6.85), pele, None, .0325, 1, alto=AZUL); ankh(L, 2.42, 6.95, 1.05, -.10, .0335); mao(L, 1.55, 6.85, .07, 'punho', pele, .0350)
    naja(T, C[0] + .150, C[1] - .075, .105, -.35, z=.013)
    return acaba(T)


# ================================ Thoth ================================
def folha_arvore(L, x, y, c, a, cor='#5f8f56', z=.003, nerv='#2f5a3a', larg=.36, ln=.0014):
    """A leaf from its stalk, c long, along a; its rib and veins."""
    F_ = L.em(x, y, c, a); q = ct([(0, 0, 1), (.20, larg * .40), (.48, larg * .5), (.78, larg * .28), (1.0, 0, 1), (.78, -larg * .28), (.48, -larg * .5), (.20, -larg * .40)], 6)
    f(F_, q, (cor, mix(cor, '#f2e7b0', .30), (0, -larg * .5), (.6, larg * .5)), z, .0035, .010, ln, nerv)
    l(F_, [(.0, 0), (.92, 0)], [.0016, .0005], nerv, .5); [l(F_, [(.18 + i * .20, 0), (.34 + i * .20, s * larg * (.36 - .06 * i))], [.0009, .0004], nerv, .3) for i in range(3) for s in (-1, 1)]; return F_


def babuino(L, z=.014):
    """The baboon of the scribes, a unit high, sitting, its mane a cloak; both hands raise the inkpot."""
    pelo, cara = '#8f9c8c', '#b96a4e'; fio = '#5b665c'
    f(L, mo.fita(ab([(-.26, .06), (-.46, .03), (-.60, .12), (-.58, .26)], 7), [.085, .07, .06, .05]), pelo, z - .002, .004, .012); f(L, ct([(-.02, .0, 1), (.36, .0, 1), (.42, .035), (.36, .085), (.20, .10), (.05, .12)]), cara, z, .004, .012)
    f(L, ct([(-.30, .0, 1), (.12, .0, 1), (.26, .12), (.30, .30), (.18, .42), (-.05, .46), (-.30, .36), (-.38, .16)]), mix(pelo, '#6f6a4a', .25), z + .001, .008, .04)
    for d, zz in ((.0, .0015), (-.05, .0022)):
        f(L, membro([(-.06 + d, .62 + d * .4, .06, .06), (.02 + d, .44, .07, .06), (.14 + d, .31, .058, .058), (.30 + d * .6, .38, .042, .045), (.42 + d * .5, .47, .032, .034)]), mix(pelo, '#6f6a4a', .15 if d else .35), z + zz, .004, .014)
        f(L, ct([(.40 + d * .5, .43), (.47 + d * .5, .45), (.53 + d * .5, .50), (.50 + d * .5, .535), (.43 + d * .5, .52), (.385 + d * .5, .48)], 5), cara, z + zz + .001, .003, .008, LF)
    capa = ct([(.16, .70, 1), (.20, .52), (.14, .36), (.02, .25, 1), (-.10, .30), (-.20, .18, 1), (-.30, .28), (-.38, .20, 1), (-.44, .42), (-.38, .66), (-.24, .86), (-.06, .985), (.10, .99), (.20, .93), (.24, .84)])
    f(L, capa, (pelo, '#c3c9b4', (-.2, .4), (.0, 1.)), z + .003, .010, .06)
    with L.dentro(capa):
        for j in range(8):
            for i in range(13):
                x, y = -.46 + i * .062 + .031 * (j % 2), .30 + j * .095; a = -1.9 + (x + .1) * 1.1
                l(L, ab([(x, y), (x + .05 * cos(a), y + .05 * sin(a)), (x + .10 * cos(a + .25), y + .10 * sin(a + .25))], 4), [.0008, .0018, .0004], fio if (i + j) % 3 else '#e7e6cf', .5)
    f(L, ct([(.10, .955, 1), (.24, .925), (.31, .865), (.40, .800), (.52, .755), (.585, .715), (.580, .655), (.52, .625), (.38, .620), (.24, .640), (.12, .690), (.08, .80)]), cara, z + .006, .007, .025)
    l(L, ab([(.555, .650), (.42, .672), (.32, .660)], 5), [.0010, .0018, .0008], TINTA, .5); L.mancha(bola(.562, .712, .018, .012), TINTA)
    [l(L, ab([(.36, .80 - i * .030), (.44, .772 - i * .028), (.51, .745 - i * .024)], 4), [.0005, .0012, .0004], '#7a3a2c', .5) for i in range(3)]
    f(L, ct([(.10, .86), (.20, .905), (.33, .865), (.24, .832)], 5), mix(cara, TINTA, .30), z + .0065, .003, .01, None); f(L, bola(.232, .845, .038, .030), '#e9a53f', z + .0085, .002, .006, LF); L.mancha(bola(.240, .845, .017), '#120d0b')
    f(L, ct([(.39, .60, 1), (.41, .52), (.49, .48), (.57, .52), (.60, .60, 1)]), '#2f7f8f', z + .0092, .006, .02); f(L, bola(.495, .600, .105, .022), '#17120f', z + .0096, .001, .004, LF)


def thoth():
    """The ibis bends his long beak over a leaf of the tree of time and writes; the baboon holds up the ink; the moon stands on his head."""
    T = folha_nova('#e9ddaa', 41); T.mancha(caixa(0, 0, .8, .9), ('#f6e9b8', '#8fbb98', (.50, .48), .60)); g = np.random.default_rng(3)
    # the tree: its trunk at the edge, its boughs; leaves over all the sky, quieter behind him
    tr = ct([(-.05, -.02, 1), (.125, -.02, 1), (.095, .16), (.085, .34), (.10, .50), (.16, .62, 1), (.09, .60), (.02, .74, 1), (-.05, .74, 1)]); T.forma(tr, ('#8a6a45', '#5d452d', (.0, .3), (.12, .3)), .003, .010, .05, linha=(LN, TINTA), tom=0)
    with T.dentro(tr): [l(T, ab([(-.02 + i * .022, -.02), (-.03 + i * .020 + .008 * sin(i), .3), (-.02 + i * .024, .7)], 8), [.0008, .0022, .0006], '#3b2a1c', .6) for i in range(6)]
    gal = [[(.06, .56), (.16, .67), (.32, .74), (.52, .80), (.78, .82)], [(.08, .50), (.22, .585), (.40, .62), (.62, .66), (.82, .70)], [(.02, .66), (.08, .78), (.18, .90)], [(.44, .64), (.60, .57), (.82, .54)], [(.07, .42), (.13, .47), (.185,
        .485)], [(.60, .66), (.70, .42), (.82, .36)]]
    for P in gal: q = ab(P, 10); T.forma(mo.fita(q, [.026, .016, .007]), '#7a5a3a', .003, .005, .010, linha=(LF, TINTA), tom=0)
    V = ['#5f8f56', '#7ba35e', '#4c7d5c', '#8fae62', '#5b8a72']
    for P in gal:
        q = ao_longo(P, int(np.hypot(*np.diff(np.asarray(P, float), axis=0).T).sum() / .026)); d = np.gradient(q, axis=0)
        for i in range(1, len(q)):
            a = atan2(d[i][1], d[i][0]); longe = np.hypot(q[i][0] - .50, q[i][1] - .60) < .17
            for s in (-1, 1): cc = V[int(g.integers(5))]; folha_arvore(T, q[i][0], q[i][1], g.uniform(.066, .088), a + s * g.uniform(.75, 1.25), mix(cc, '#e6dfae', .38 if longe else .05), .004 + .0004 * (i % 4), '#2f5a3a' if not longe else '#6d8a5a')
            if i % 5 == 2: f(T, ct([(q[i][0], q[i][1] - .004), (q[i][0] + .014, q[i][1] - .016), (q[i][0], q[i][1] - .040), (q[i][0] - .014, q[i][1] - .016)], 5), '#e3a63c', .0070, .005, .012, LF)
    # the god from the belt up, looking to the left
    u = .0605; L = T.em(.545, .062, u, 0, True); pele = '#8c4a30'
    B = tronco(L, 0, 0, 0, 'tunica', cint=1.5, z=.014, cinta=TURQ); f(L, ct([(-2.2, -2, 1), (-1.55, -.3, 1), (1.55, -.3, 1), (2.2, -2, 1)]), LA, .013, .005, .03)
    # (the priest's leopard skin, a band of it across the breast)
    faixa(L, [(-1.75, 3.95), (.2, 1.9), (1.45, .35)], 1.0, '#e2b45c', .0235, None); [L.mancha(bola(-1.55 + i * .23 + .10 * (j % 2), 3.62 + j * .30 - i * .262, .075, .055), '#5b3a22') for i in range(13) for j in range(3)]
    # the leaf he writes on, broad as two hands
    F_ = folha_arvore(T, .078, .290, .285, .84, '#b9d07c', .012, '#3c6a3f', .62, LN); T.linha(ab([(.035, .268), (.055, .273), (.078, .290)], 5), .0075, '#5a7a45', .5)
    M = F_.em(0, 0, .1)
    [[l(M, [(2.3 + i * 1.05, s * (.45 + j * .75) - .22), (2.75 + i * 1.05, s * (.45 + j * .75) + (.22 if (i + j) % 2 else -.10))], [.0030, .0016], VERM if i == 0 else TINTA,
        .4) for i in range(6) if abs(.45 + j * .75) < 2.3 - .32 * abs(i - 2.2)] for j in range(2) for s in (-1, 1)]
    braco(L, (2.50, 3.55), (3.85, .70), (4.50, 2.90), pele, 'pena', .034, -1, g=-.36, kmao=1.12, alto=OURO)
    ponta = L.p([(5.60, 4.55)])[0]; T.forma(mo.fita([(ponta[0] + .030, ponta[1] - .135), (ponta[0], ponta[1])], [.0085, .010, .004]), '#c08d42', .039, .003, .004, linha=(LF, TINTA), tom=0)
    T.forma(mo.fita([(ponta[0] + .006, ponta[1] - .026), (ponta[0], ponta[1])], [.0095, .002]), TINTA, .0394, .002, .003, tom=0)
    manga(L, (2.50, 3.55), (3.85, .70), .52, z=.0375, barra=TURQ)
    colar(L, 0, 4.72, [(1.35, [VERM]), (1.78, [TURQ, AZUL]), (2.18, ['ouro', AZUL]), (2.60, [TURQ, VERM, TURQ, GESSO])], z=.026)
    # the head: wig, neck, beak, the round eye
    H = L.em(.05, 5.0, 4.05); az = '#2d5b8e'
    tras = ct([(.05, .96, 1), (-.20, .95), (-.44, .78), (-.54, .45), (-.58, .0), (-.64, -.62, 1), (-.16, -.66, 1), (-.08, -.2), (.02, .3, 1)]); f(H, tras, az, .027, .008, .03)
    with H.dentro(tras): pregas(H, [(.05, 1.0), (-.14, .75), (-.16, .2), (-.14, -.66)], [(.0, 1.02), (-.46, .74), (-.58, .2), (-.66, -.66)], 8, .0026, OCRE2, .6)
    H.risco(tras, LN / H.k, TINTA); pt = '#262a38'
    cab = ct([(-.14, .93), (.06, 1.02), (.27, .975), (.42, .85), (.455, .70), (.42, .55), (.33, .42), (.30, .22), (.34, .0), (.36, -.22), (-.14, -.22), (-.16, .3), (-.20, .66)]); f(H, cab, (pt, '#465067', (.1, .3), (.1, 1.05)), .029, .010, .045)
    with H.dentro(cab):
        [l(H, ab([(-.16, .36 - i * .075), (.08, .30 - i * .075), (.36, .38 - i * .075)], 5), [.0006, .0018, .0006], '#7d8aa3', .5) for i in range(7)]
        [l(H, ab([(-.05 + i * .07, .90 + .02 * i), (.0 + i * .07, .97), (.06 + i * .07, 1.0)], 4), .0010, '#7d8aa3', .4) for i in range(4)]
    bico = ct([(.385, .895, 1), (.62, .880), (.86, .775), (1.05, .585), (1.165, .34), (1.215, .06), (1.215, -.10, 1), (1.150, .06), (1.045, .30), (.90, .475), (.70, .575), (.40, .590, 1)], 8)
    f(H, bico, ('#3a4052', '#14161e', (.4, .8), (1.2, .0)), .031, .0085, .024)
    l(H, ab([(.42, .725), (.66, .715), (.89, .60), (1.07, .39), (1.17, .14), (1.205, -.06)], 8), [.0026, .0022, .0008], '#8b93a3', .7); l(H, ab([(.47, .815), (.58, .805)], 4), [.0030, .0010], TINTA, .5)
    e = (.225, .765); f(H, bola(*e, .118, .108), '#b4452f', .032, .003, .008, LF); f(H, bola(*e, .080), '#f0b040', .033, .004, .012, LF); H.mancha(bola(e[0] + .01, e[1], .043), '#0f0b0b'); H.mancha(bola(e[0] - .012, e[1] + .026, .014), '#fff6e0')
    l(H, ab([(e[0] - .10, e[1] + .04), (-.02, .73), (-.12, .72)], 5), [.0038, .0030, .0010], '#e9d9a8', .4)
    fr = ct([(.02, .22, 1), (.16, .10), (.35, .06, 1), (.38, -.2), (.38, -.66, 1), (-.04, -.66, 1), (.0, -.2)]); f(H, fr, az, .031, .007, .02)
    with H.dentro(fr): pregas(H, [(.10, .22), (.04, -.2), (.0, -.66)], [(.34, .2), (.34, -.2), (.34, -.66)], 5, .0026, OCRE2, .6)
    H.risco(fr, LN / H.k, TINTA); [ou(H, mo.fita([a, b], .085, (0, 0)), .038, .003, .008) for a, b in (((-.06, -.58), (.395, -.58)), ((-.66, -.54), (-.145, -.58)))]
    # the full moon in its boat of light
    m = (.02, 1.36); f(H, bola(*m, .275, n=50), ('#fbf6e6', '#c4d3d6', (-.08, 1.45), .45), .026, .010, .07); [H.mancha(bola(m[0] + a, m[1] + b, r), '#b7c6c8', .5) for a, b, r in ((.08, .05, .07), (-.06, -.10, .05), (.12, -.12, .035), (-.10, .11, .03))]
    a_ = np.linspace(pi * 1.03, pi * 1.97, 24); cr = [(m[0] + cos(t) * .40, m[1] + .04 + sin(t) * .40) for t in a_] + [(m[0] + cos(t) * .335, m[1] + .16 + sin(t) * .345) for t in a_[::-1]]; ou(H, cr, .030, .005, .012, LN)
    braco(L, (-2.50, 3.55), (-3.0, .55), (.35, .95), pele, 'punho', .031, -1, alto=OURO); manga(L, (-2.50, 3.55), (-3.0, .55), .52, z=.0345, barra=TURQ)
    P = L.em(1.18, 1.05, 1., -.10); f(P, caixa(-.34, -2.4, .34, 2.15), '#9a5f35', .0335, .004, .008); [f(P, bola(0, y, .19), q, .0338, .0015, .004, LF) for y, q in ((1.75, TINTA), (1.25, VERM))]; mao(L, .35, .95, .12, 'punho', pele, .0345, k=1.05)
    babuino(T.em(.122, .012, .232))
    return acaba(T)


# ================================ Sekhmet ================================
def cabeca_leoa(L, x, y, k, z=.022, boca=1., g=0., pelo='#d9984a', claro='#f3dcae', vira=False, juba=('#b4602b', '#c97834', '#9c4c25'), ln=LN):
    """The lioness, her mouth open by `boca`: ruff of locks, round ear, long painted eye."""
    H = L.em(x, y, k, g, vira); esc = '#5a2c17'; J = lambda P: [(*mo.poe([(p[0] - .27, p[1] - .27)], .27, .27, -.36 * (boca - 1) * .8)[0], *p[2:]) for p in P]
    for fila, (R0, c, n, q) in enumerate(((.55, .30, 25, 0), (.49, .27, 22, 1), (.42, .23, 19, 2))):   # (the ruff: three rings of locks round the cheek)
        for i in range(n):
            a = pi * .62 + (pi * 1.06) * (i + .5 * (fila % 2)) / n; o = (-.02 + cos(a) * R0 * .92, .42 + sin(a) * R0 * 1.02); b = a + .30 * sin(a * 2) + .25; H_ = H.em(*o, c, b)
            f(H_, ct([(-.35, .0), (.0, .20), (.45, .17), (.80, .07), (1.06, -.10, 1), (.72, -.10), (.40, -.15), (.0, -.20)], 6), juba[(i * 2 + q) % 3], z - .008 + fila * .0022, .005, .014, LF)
            [l(H_, ab([(-.2, e), (.3, e * 1.1 + .03), (.82, -.02 + e * .3)], 5), [.0004, .0014, .0004], '#f0b768' if e > 0 else esc, .4) for e in (-.08, .08)]
    # the open mouth, seen before the jaws close over its edges
    f(H, ct(J([(.27, .30), (.42, .02), (.60, .02), (.66, .10)])[:0] + [(.24, .32), (.66, .36), (.67, .20), (.60, .06), (.40, .05), (.27, .16)]), '#6b1712', z, .002, .01, None)
    f(H, ct([(.27, .20), (.42, .195), (.56, .165), (.635, .185), (.61, .125), (.46, .09), (.32, .11)]), '#d0604a', z + .001, .006, .02, LF); l(H, ab([(.32, .165), (.46, .155), (.59, .155)], 5), [.0006, .0018, .0006], '#8f2f26', .6)
    for X, c_, w in ((.40, .035, .035), (.46, .04, .038), (.515, .040, .036)): f(H, ct([(X - w * .5, .36, 1), (X + w * .5, .36, 1), (X, .36 - c_ - .035, 1)]), '#fbf3df', z + .002, .002, .005, LF)
    maxila = ct([(.60, .055, 1), (.655, .085), (.675, .03), (.655, -.055), (.58, -.115), (.44, -.125), (.28, -.085), (.12, -.02), (.02, .12), (.10, .30), (.24, .33, 1), (.265, .215), (.36, .115), (.48, .070)])
    f(H, maxila, (pelo, claro, (.2, .1), (.55, -.10)), z + .003, .009, .035, ln)
    [l(H, ab([(.56 - i * .055, -.02 + .005 * i), (.55 - i * .06, -.065 + .008 * i), (.52 - i * .065, -.10 + .012 * i)], 4), [.0004, .0014, .0004], esc, .5) for i in range(5)]
    for X, Y, c_, w, s in ((.592, .335, .165, .062, -1), (.575, .060, .125, .055, 1)):
        f(H, ct([(X - w * .55, Y, 1), (X - w * .30, Y + s * c_ * .55), (X + .012, Y + s * c_, 1), (X + w * .42, Y + s * c_ * .5), (X + w * .55, Y, 1)], 6), '#fbf3df', z + .0045, .0035, .010, LF)
    cara = ct([(.235, .325, 1), (.10, .22), (-.06, .22), (-.24, .40), (-.34, .66), (-.24, .92), (-.04, 1.03), (.14, 1.005), (.275, .91), (.35, .815), (.47, .755), (.60, .700), (.685, .640), (.722, .575), (.705, .515), (.715, .44), (.695, .355), (.63,
        .315, 1), (.52, .345), (.40, .355), (.30, .305)])
    f(H, cara, pelo, z + .006, .012, .055, ln)
    with H.dentro(cara):
        H.mancha(ct([(.30, .29), (.38, .44), (.52, .50), (.66, .53), (.80, .5), (.74, .28), (.5, .28)]), claro); H.mancha(ct([(.13, .60), (.26, .50), (.42, .56), (.30, .62)]), claro, .75)
        H.mancha(ct([(-.05, .20), (.16, .24), (.28, .32), (.16, .40), (.0, .36)]), claro, .6)
        [H.mancha(bola(a, b, .011), esc) for a, b in ((.46, .44), (.52, .455), (.58, .46), (.49, .40), (.55, .415), (.61, .42), (.53, .375))]
        [l(H, ab([(-.02 + i * .055, .86 + .012 * i), (.02 + i * .055, .92), (.05 + i * .055, .99)], 4), [.0006, .0020, .0006], esc, .5) for i in range(4)]
        l(H, ab([(.40, .70), (.50, .645), (.57, .57)], 5), [.0004, .0018, .0004], esc, .5); [l(H, ab([(-.20 + i * .06, .34 + .02 * i), (-.12 + i * .06, .40), (-.08 + i * .06, .48)], 4), [.0004, .0016, .0004], '#9a5a28', .5) for i in range(4)]
    f(H, ct([(.60, .708, 1), (.675, .665), (.735, .585), (.715, .505, 1), (.675, .525), (.655, .60), (.60, .635)]), '#4a231a', z + .008, .006, .02, LF); H.mancha(bola(.693, .555, .015, .021), '#160b08')
    l(H, ab([(.69, .505), (.655, .46), (.625, .40), (.56, .355)], 6), [.0026, .0020, .0008], esc, .6)
    for a in (.10, -.02, -.14): l(H, ab([(.56, .425), (.72, .43 + a * .6), (.86, .43 + a * 1.4)], 5), [.0014, .0004], '#fff3d8', .3)
    l(H, ab([(.33, .60), (.30, .50), (.31, .42), (.27, .35)], 6), [.0044, .0036, .0010], '#241612', .5)
    olho(H.em(.205, .690, 1., -.12), 0, 0, .26, pelo, '#e8a02e', z=z + .010, cauda=.9, cor='#fff2cf')
    f(H, ct([(-.24, .86), (-.33, 1.03), (-.26, 1.20), (-.08, 1.235), (.045, 1.12), (.03, .98), (-.08, .88)]), pelo, z + .009, .006, .02, ln)
    f(H, ct([(-.19, .92), (-.25, 1.04), (-.19, 1.14), (-.08, 1.155), (-.015, 1.08), (-.04, .97)]), '#8f4a2c', z + .008, .004, .02, LF)
    [l(H, ab([(-.20 + i * .045, .93), (-.17 + i * .035, 1.02), (-.18 + i * .04, 1.10)], 4), [.0016, .0004], claro, .5) for i in range(4)]
    return H


def sekhmet():
    """Her head fills the desert: the red disc on it, the mouth open, and out of it the burning wind that bends the palms of a whole town."""
    T = folha_nova('#e58f35', 51); T.mancha(caixa(0, 0, .8, .9), ('#f5bd55', '#d9702a', (.70, .30), .85)); C = (.315, .735)
    for i in range(30):
        a = 2 * pi * i / 30
        T.mancha([(C[0] + .17 * cos(a - .03), C[1] + .17 * sin(a - .03)), (C[0] + 1.1 * cos(a - .05), C[1] + 1.1 * sin(a - .05)), (C[0] + 1.1 * cos(a + .05), C[1] + 1.1 * sin(a + .05)), (C[0] + .17 * cos(a + .03), C[1] + .17 * sin(a + .03))],
            '#fff0b8', .16)
    # the town under the wind
    T.forma(ct([(.42, -.03, 1), (.46, .06), (.58, .115), (.70, .105), (.86, .135, 1), (.86, -.03, 1)]), ('#d79a4a', '#a55a2a', (.6, .12), (.6, 0)), .002, .006, .04, linha=(LF, TINTA), tom=0)
    for x, w, h in ((.665, .040, .060), (.735, .044, .046), (.775, .03, .076)):
        T.forma([(x - w * .5, .085), (x + w * .5, .085), (x + w * .44, .095 + h), (x - w * .44, .095 + h)], '#f0dcae', .004, .003, .008, linha=(LF, TINTA), tom=0); T.mancha(caixa(x - .005, .085, x + .006, .108), TINTA)
    for x, h, k in ((.690, .15, 1.), (.632, .19, .95)):
        P = ab([(x, .095), (x + .010, .095 + h * .55), (x + .050, .095 + h)], 8); T.forma(mo.fita(P, [.011, .008, .006]), '#8a5a34', .005, .003, .005, linha=(LF, TINTA), tom=0); q = P[-1]
        for a, c in ((.75, .075), (.35, .095), (.05, .10), (-.25, .095), (-.60, .075), (-1.0, .055)):
            r = ab([q, q + np.array([cos(a), sin(a)]) * c * .5 * k, q + np.array([cos(a - .45), sin(a - .45)]) * c * k], 6); T.forma(mo.fita(r, [.007, .013, .002]), '#5f8a48', .006, .003, .005, linha=(.0014, TINTA), tom=0)
    # the wind: long tongues, curling at their ends, sand and embers in them
    o = (.530, .400)
    W = [('#c7401f', .50, .098, .30, .74, 1), ('#f6d27a', .36, .080, .10, .82, -1), ('#e7682a', .20, .100, -.02, .80, 1), ('#fbe6a4', .05, .070, -.10, .86, -1), ('#b8351f', -.12, .095, -.22, .82, 1), ('#f2b04a', -.30, .070, -.42, .70, -1)]
    for i, (c, a, w, y1, x1, s) in enumerate(W):
        P = ab([(o[0] - .02, o[1] + .012 * (2.5 - i)), (o[0] + .07, o[1] + .10 * a), (o[0] + .15, o[1] + .24 * a + s * .020), (o[0] + .235, o[1] + .50 * a), (.86, o[1] + .80 * a + s * .03)], 10)
        T.forma(mo.fita(P, [w * .20, w * .55, w * .95, w * .80, w * .9]), c, .006 + .0012 * (i % 3), .008, .022, linha=(LF, TINTA), tom=0)
        for d in (-.22, .16): n_ = np.gradient(P, axis=0); n_ /= np.hypot(*n_.T)[:, None]; T.linha(P + np.stack([-n_[:, 1], n_[:, 0]], 1) * (np.linspace(.2, .9, len(P)) * w * d)[:, None], [.0006, .0022, .0018], mix(c, '#7a2413', .5), .6)
    for x, y, r, v, s, c in ((.735, .585, .058, 1.5, 1, '#c7401f'), (.755, .205, .050, 1.4, -1, '#b8351f'), (.690, .455, .034, 1.3, 1, '#f6d27a')):
        e = mo.espiral(x, y, r, .006, -2.2 * s, v * s, 40); T.forma(mo.fita(e, [.004, .016, .013, .006]), c, .0105, .005, .010, linha=(LF, TINTA), tom=0)
    g = np.random.default_rng(6)
    for i in range(90):
        t = g.uniform(.1, 1); a = g.uniform(-.45, .62); T.forma(bola(o[0] + t * .27, o[1] + t * a * .52 + g.normal(0, .008), g.uniform(.0018, .0045), g.uniform(.0012, .0026), a), ('#fff2c0', '#7a2413', '#f6d27a')[i % 3], .012, .003, .004, tom=0)
    # the disc and its cobra
    T.ouro(bola(*C, .150, n=80), .010, .007, .02, linha=(LN, TINTA)); T.forma(bola(*C, .126, n=80), ('#e2431f', '#9c2016', (C[0] - .03, C[1] + .04), .16), .012, .016, .10, linha=(LF, TINTA), tom=0)
    # wig, dress, collar
    u = .094; L = T.em(.300, -.130, u); az = '#28497f'
    for s in (-1, 1): braco(L, (s * 2.55, 3.45), (s * 3.05, .6), (s * 2.6, -2), '#cf8a45', None, .014, s, pulso=None, alto=OURO)
    B = tronco(L, 0, 0, 0, 'rede', '#a5301f', z=.017, cores=(OCRE2, TURQ, AZUL))
    H0 = L.em(-.05, 4.95, 3.75)
    tr = ct([(.0, .95, 1), (-.32, .92), (-.60, .68), (-.70, .30), (-.74, -.10), (-.80, -.50, 1), (-.28, -.54, 1), (-.16, -.1), (.0, .3, 1)]); f(H0, tr, az, .014, .008, .04)
    with H0.dentro(tr): pregas(H0, [(.05, 1.0), (-.26, .7), (-.26, .1), (-.24, -.54)], [(-.1, 1.05), (-.60, .7), (-.74, .1), (-.82, -.5)], 9, .0034, OCRE2, .7)
    H0.risco(tr, LN / H0.k, TINTA)
    colar(L, 0, 4.78, [(1.35, [VERM, OCRE2]), (1.74, [TURQ]), (2.12, ['ouro', AZUL]), (2.52, [VERM, TURQ, GESSO, AZUL])], z=.0245, conta=.0105, fy=.96)
    f(H0, ct([(-.02, .5), (.42, .3), (.36, -.05), (.22, -.28), (-.10, -.40), (-.36, -.10), (-.3, .3)]), '#a8602c', .0235, .006, .03)
    [l(H0, ab([(.02 + i * .06, .22), (.0 + i * .055, .02), (-.05 + i * .05, -.2)], 4), [.0008, .0024, .0006], '#e0a055', .5) for i in range(6)]; ou(H0, mo.fita([(-.795, -.44), (-.265, -.47)], .075, (0, 0)), .024, .003, .008)
    cabeca_leoa(L, .05, 4.95, 3.80, .0240)
    naja(T, C[0] + .128, C[1] - .062, .175, -.10, z=.036)
    return acaba(T)


# ================================ Isis ================================
def menino(L, z=.030, pele='#b87446'):
    """The child, eleven squares high, in his white shirt, the plait of the little ones at his temple; a wooden bird in his hands."""
    for x, e in ((.55, .15), (-.55, 0)): perna(L, (x * .8, 3.6), (x + e, 1.9), (x + e * .6, .55), pele, z, 1, .52, 0., '#7a4a2a', LF)
    braco(L, (1.05, 6.6), (1.75, 5.3), (2.55, 6.15), pele, None, z + .0005, 1, esc=.55, pulso=None, linha_=LF)
    c = ct([(-.60, 7.30, 1), (-1.35, 6.95), (-1.55, 6.3), (-1.15, 5.6), (-1.15, 4.2), (-1.55, 2.3, 1), (0, 2.15), (1.60, 2.35, 1), (1.15, 4.2), (1.10, 5.6), (1.50, 6.3), (1.30, 6.95), (.60, 7.30, 1)])
    linho(L, c, [(-.9, 7.1), (-.9, 5), (-1.35, 2.2)], [(1.1, 7.1), (1., 5), (1.45, 2.2)], 9, z=z + .001, red=.005, barra=([(-1.6, 2.62), (0, 2.45), (1.65, 2.65)], VERM), w=.0012)
    faixa(L, [(-1.15, 4.55), (0, 4.42), (1.12, 4.55)], .36, VERM, z + .004, OCRE2)
    colar(L, 0, 7.35, [(.95, [TURQ, VERM]), (1.30, [AZUL, OCRE])], z=z + .003, gotas=None, fio=OCRE, conta=.0062)
    H = cabeca(L, .05, 7.75, 3.65, pele, 'calva', z=z + .003, nariz=.45, queixo=.93, pescoco=(0, 7.1, .55), abre=1.12, sorri=1., g=.16, brinco=None, ln=LF, boca=.8, testa=.01)
    P = ab([(-.10, .80), (-.17, .62), (-.20, .38), (-.16, .16), (-.04, .06)], 7); q = mo.fita(P, [.13, .13, .12, .10, .07]); f(H, q, '#231c1c', z + .009, .004, .010, LF)
    [l(H, ab([(p[0] - .07, p[1] + .025), (p[0], p[1] - .02), (p[0] + .07, p[1] + .025)], 4), .0012, '#7d6a5a', .5) for p in P[2:-2:3]]; ou(H, bola(-.10, .80, .055), z + .011, .003, .006)
    V = L.em(2.95, 6.75, 1.45, .15); f(V, ct([(-.62, .02, 1), (-.30, -.20), (.12, -.22), (.42, .0), (.62, .10, 1), (.40, .22), (.20, .24), (-.10, .14)]), OCRE, z + .004, .004, .012, LF)
    f(V, ct([(-.62, .30, 1), (-.18, .24), (.10, .04), (-.12, -.10), (-.42, .02)]), VERM, z + .005, .003, .008, LF); V.mancha(bola(.38, .12, .05), TINTA)
    braco(L, (-1.05, 6.6), (-.35, 5.1), (2.05, 5.95), pele, 'punho', z + .0055, 1, esc=.55, pulso=None, linha_=LF, kmao=.95)


def isis():
    """On her knees among the reeds, one wing over the child, one before him; the seat of the kings on her head."""
    T = folha_nova('#eac58e', 61); T.mancha(caixa(0, 0, .8, .9), ('#f3cf96', '#c4a7a0', (.4, .15), (.4, .9))); T.forma(bola(.555, .560, .285, n=90), ('#fdf0c8', '#f6d79c', (.555, .60), .30), .0008, .002, .01, tom=0); g = np.random.default_rng(5)
    for i in g.permutation(17): x = (i + .5) / 17 * .86 - .03; ep.papiro(T, x, .08, .52 + .16 * sin(i * 1.9) + .10 * abs(x - .4) + g.uniform(-.04, .05), g.uniform(.050, .066), g.normal(0, .02), .30, .95, int(i), .001)
    T.forma(caixa(-.1, -.1, .9, .110), ('#3f8f9a', '#256078', (0, .11), (0, 0)), .002, .001, .01, tom=0, linha=(LF, TINTA)); ep.ziguezague(T, -.05, .85, .008, .104, .018, .044, .0044, .0024, '#a5d6cf', 4, .8)
    ilha = ct([(.075, .062, 1), (.10, .098), (.22, .118), (.45, .120), (.66, .114), (.745, .092), (.765, .062, 1), (.60, .046), (.40, .040), (.20, .046)])
    T.forma(ilha, ('#4c7a45', '#2b2a22', (.4, .12), (.4, .045)), .004, .010, .03, linha=(LN, TINTA), tom=0)
    with T.dentro(ilha): [T.linha(ab([(x, .050 + .02 * (i % 3)), (x + .004, .066 + .02 * (i % 3)), (x + .012, .078 + .02 * (i % 3))], 4), [.0022, .0005], ('#8fb765', '#1c1c18')[i % 2], .4) for i, x in enumerate(np.arange(.09, .76, .011))]
    for x, y, r, tb, s in ((.030, .60, .080, .0, 1), (.085, .47, .070, .02, 2), (.775, .60, .070, .0, 3), (.735, .48, .060, -.02, 9)): ep.papiro(T, x, .05, y, r, tb, 1., .95, s, .003)
    for x, y, r, q in ((.045, .13, .06, 'azul'), (.77, .12, .055, 'rosa'), (.70, .085, .045, 'azul')): T.forma(mo.fita([(x, .02), (x, y)], .006), VERDE, .003, .002, .003, tom=0); ep.lotus(T.em(x, y, r), q)
    u = .0488; L = T.em(.215, .110, u); pele = MULHER
    longe = dict(longas=['#2b4f93', '#3a8b94'], medias=[VERM2], ponta2=[OCRE2]); asa3(L, [(2.2, 7.6), (4.4, 9.2), (7.6, 11.6), (10.3, 13.1), (11.7, 13.0)], (3.3, 4.6, 5.4, 4.6), (-1.35, -.95, -.55, -.02), 17, longe, .004, sombra=.12, ombro=.85)
    braco(L, (2.3, 7.35), (4.6, 9.1), (7.7, 11.45), pele, 'aberta', .017, 1, alto=OURO)
    # legs folded under the red dress
    f(L, ct([(-1.2, .95), (-1.75, 1.35), (-2.35, 1.30), (-2.75, .95), (-2.80, .45), (-3.05, .10), (-2.95, -.12), (-2.2, -.10), (-1.95, .15), (-1.75, .55), (-1.2, .5)]), pele, .012, .008, .02)
    [l(L, ab([(-2.95 + i * .17, -.08), (-2.92 + i * .17, .06), (-2.86 + i * .17, .14)], 4), .0014, mix(pele, TINTA, .6), .4) for i in range(1, 5)]
    c = ct([(-1.45, 3.9, 1), (-2.15, 2.9), (-2.30, 1.9), (-1.9, .9), (-.9, .22, 1), (2.6, .10), (4.9, .22), (5.55, .95), (5.2, 1.85), (3.8, 2.75), (2.2, 3.45), (1.35, 4.0, 1)]); f(L, c, '#b23b2a', .015, .011, .05)
    with L.dentro(c):
        for j in range(12):
            for i in range(17): X, Y = -2.6 + (i + .5 * (j % 2)) * .56, .05 + j * .36; [l(L, [(X, Y), (X + s_ * .28, Y + .36)], .0032, (OCRE2, TURQ, OCRE2)[(i + j) % 3], .4) for s_ in (-1, 1)]; L.mancha(bola(X, Y, .085), GESSO)
        l(L, ab([(4.6, .1), (5.0, 1.0), (4.6, 2.3)], 6), .013, AZUL, .3); l(L, ab([(4.25, .1), (4.62, 1.0), (4.25, 2.4)], 6), .005, OCRE2, .3)
    L.risco(c, LN / u, TINTA); l(L, ab([(-1.6, .75), (.8, 1.15), (3.4, 1.35), (4.9, 1.2)], 7), [.0006, .0030, .0006], '#6e1f16', .6)
    B = tronco(L, 0, 3.75, 0, 'rede', '#b23b2a', larg=.90, cint=1.22, z=.0175, cinta=OURO, cores=(OCRE2, TURQ, OCRE2)); [f(B, mo.fita(ab([(s * 1.15, 4.5), (s * 1.18, 3.2), (s * .8, 1.7)], 5), .62, (0, 0)), GESSO, .0262, .003, .008) for s in (-1, 1)]
    asa3(L, [(-1.2, 6.9), (1.2, 5.75), (4.2, 5.25), (7.4, 5.55), (10.6, 6.9)], (2.2, 3.2, 4.4, 5.0, 3.8), (-1.45, -1.30, -1.05, -.80, -.30), 19, dict(longas=['#2f7a63', '#2f7f8f', AZUL2], ponta=['#173a3a'], medias=[OCRE, OCRE, '#c9762f'],
        ponta2=[GESSO], curtas=[VERM, GESSO], braco=['#2f7a63']), .0195, ombro=.80)
    menino(T.em(.560, .102, .0300, 0, True), .034)
    cabeca(L, .02, 8.42, 3.75, pele, 'longa', z=.0265, fita_=OURO, g=-.10, nariz=.72, boca=1.25, pescoco=(0, 7.9, .75), sorri=.7, cor_cab='#1f2333')
    colar(L, 0, 8.30, [(1.25, [VERM]), (1.62, [TURQ, AZUL]), (2.02, ['ouro', VERM]), (2.42, [AZUL, TURQ, GESSO])], z=.0258, fx=.96)
    # the seat on her head
    K = L.em(-.62, 12.12, 1., -.06); ou(K, ct([(-.95, 0, 1), (.95, 0, 1), (.95, .85, 1), (.10, .85, 1), (.10, 2.35, 1), (-.95, 2.35, 1)]), .030, .006, .014, LN)
    [f(K, q, c_, .0318, .002, .005, LF) for q, c_ in ((caixa(-.72, .22, .72, .62), VERM), (caixa(-.72, .95, -.14, 2.10), AZUL))]
    braco(L, (-2.2, 7.25), (-.55, 5.05), (3.05, 5.45), pele, 'aberta', .0335, 1, alto=OURO)
    return acaba(T)


# ================================ Seth ================================
def cabeca_seth(L, x, y, k, z=.024, pelo='#40303a', luz='#8a5650', olho_='#f2a531', g=0., vira=False, ln=LN):
    """The beast no one has seen alive: the long snout bent down, the tall ears cut square."""
    H = L.em(x, y, k, g, vira)
    for (dx, a, zz) in ((.10, -.02, -.002), (-.13, .13, .003)):
        E = H.em(dx, .90, 1., a); f(E, ct([(-.10, -.10, 1), (-.13, .28), (-.185, .84, 1), (-.02, .90), (.145, .86, 1), (.12, .35), (.10, -.10, 1)], 6), pelo, z + zz, .008, .03, ln)
        f(E, ct([(-.04, .04, 1), (-.075, .32), (-.110, .76, 1), (.075, .78, 1), (.055, .35), (.04, .04, 1)], 6), '#a8473a', z + zz + .001, .002, .012, LF); l(E, [(-.005, .12), (-.015, .70)], [.0020, .0008], '#5a1f1c', .5)
    cab = ct([(-.24, .60), (-.22, .86), (-.04, 1.0), (.18, .97), (.36, .87), (.62, .80), (.88, .66), (1.10, .44), (1.225, .19), (1.225, .045), (1.14, -.01), (1.04, .05), (.95, .20), (.80, .315), (.60, .35), (.44, .32), (.34, .20), (.33, .0), (.36,
        -.26), (-.20, -.26), (-.22, .1)], 7)
    f(H, cab, (pelo, luz, (.1, .4), (.9, .75)), z + .004, .011, .045, ln)
    with H.dentro(cab):
        [l(H, ab([(-.20 + i * .055, .28 - .02 * i), (-.10 + i * .055, .36), (-.06 + i * .055, .48)], 4), [.0004, .0016, .0004], '#b98a7a', .5) for i in range(5)]
        [l(H, ab([(.62 + i * .10, .66 - i * .055), (.68 + i * .095, .56 - i * .07), (.67 + i * .085, .47 - i * .075)], 4), [.0004, .0014, .0004], '#24181e', .5) for i in range(4)]
    l(H, ab([(1.12, .085), (1.0, .235), (.84, .39), (.64, .45), (.48, .455), (.42, .49)], 7), [.0010, .0026, .0028, .0014], '#160e12', .6); f(H, ct([(.985, .235, 1), (1.02, .185, 1), (.985, .115, 1)]), '#fbf0da', z + .0055, .002, .004, .0012)
    H.mancha(bola(1.165, .215, .030, .020, 1.), '#120b0e')
    olho(H.em(.315, .665, 1., -.10), 0, 0, .27, pelo, olho_, z=z + .006, sobr='#e8b24a', pinta='#120b0e', cor='#ffe9b8', cauda=.9); return H


def relampago(T, x, y, w, h, vira=False, z=.004, c1='#fff6cf'):
    """A bolt that strikes at (x, y) from h above it and w to the right (vira: to the left); its bright heart."""
    E = np.array([(.62, 1.), (.34, .60), (.53, .62), (.20, .28), (.36, .30)]); D = np.array([(.98, 1.), (.62, .705), (.80, .72), (.43, .385), (.60, .40)]); s = -1 if vira else 1
    b = lambda k: [(x + s * p[0] * w, y + p[1] * h) for p in [*(E + (D - E) * k), (.0, .0), *(D + (E - D) * k)[::-1]]]
    T.ouro(b(0), z, .003, .006, linha=(LF, '#2a1420')); T.mancha(b(.24), c1)


def seth():
    """The lord of the red land: on one palm the gilded chest that was a trap, open; from the other hand he lets the storm go."""
    T = folha_nova('#a8351f', 71); T.mancha(caixa(0, 0, .8, .9), ('#e2743a', '#5a2333', (.4, .20), (.4, .82)))
    T.forma(bola(.215, .560, .200, n=90), ('#ffe2a0', '#ee8a40', (.215, .60), .21), .0010, .003, .012, tom=0)
    # the storm: rolls of cloud, each a scroll within another
    N = ['#4a2c44', '#6d3f50', '#8b5560', '#38243c']
    for i, (x, y, r, s) in enumerate(((.10, .80, .15, 1), (.30, .86, .13, -1), (.50, .84, .14, 1), (.71, .74, .165, -1), (.77, .55, .11, 1), (.02, .62, .10, -1), (.62, .89, .10, 1), (.40, .93, .10, 1))):
        T.forma(bola(x, y, r, r * .86), N[i % 4], .002 + .0008 * i, .012, .05, linha=(LN, '#1d1120'), tom=0)
        with T.dentro(bola(x, y, r, r * .86)):
            e = mo.espiral(x, y, r * .98, r * .10, 1.2 * s + i, 2.3 * s, 90); e[:, 1] = y + (e[:, 1] - y) * .86; T.linha(e, [.0052, .0042, .0026], '#b98284', .8); e2 = mo.espiral(x, y, r * .86, r * .06, 1.2 * s + i, 2.3 * s, 90)
            e2[:, 1] = y + (e2[:, 1] - y) * .86; T.linha(e2, [.0022, .0016, .0010], '#1d1120', .6)
    for a in range(9): y = .30 + a * .045; T.linha(ab([(-.05, y), (.2, y + .022 * sin(a)), (.5, y - .016), (.85, y + .03 * cos(a * 2))], 10), [.0008, .0055, .0030, .0008], ('#f3a35a', '#7a2618')[a % 2], .4, alfa=.55)
    relampago(T, .075, .470, .165, .350); relampago(T, .625, .420, .085, .400, True)
    # the red land
    for pts, c0, c1, z in (([(-.1, .24), (.10, .285), (.30, .25), (.52, .29), (.74, .25), (.9, .28)], '#c24a28', '#8e2c1b', .008), ([(-.1, .13), (.14, .19), (.36, .165), (.60, .115), (.9, .175)], '#d9602f', '#a23a20', .024)):
        if z > .02: break
        q = np.vstack([ab(pts, 10), [(.9, -.1), (-.1, -.1)]]); T.forma(q, (c0, c1, (.4, .28), (.4, .05)), z, .008, .04, linha=(LN, TINTA), tom=0)
    u = .0540; L = T.em(.462, .238, u, 0, True); pele = '#93402b'; az = '#2b2a45'
    def corpo():
        perna(L, (.7, -.6), (2.6, -4.6), (2.0, -9), pele, .012, 1, 1.02, None); perna(L, (-.6, -.6), (-2.4, -4.4), (-3.6, -9), pele, .013, 1, 1.02, None)
        f(L, mo.fita(ab([(-1.5, -.2), (-2.9, -2.4), (-3.3, -5.4)], 6), [.34, .30, .55, .15]), '#3a2622', .0125, .004, .010)
        k = ct([(-1.45, .1, 1), (-2.15, -1.2), (-2.75, -3.7, 1), (0, -4.0), (3.35, -3.5, 1), (2.35, -1.2), (1.45, .1, 1)])
        linho(L, k, [(-1.3, 0), (-2.0, -1.6), (-2.6, -3.9)], [(1.3, 0), (2.2, -1.6), (3.3, -3.7)], 15, '#e6b45a', .0155, barra=([(-2.8, -3.45), (0, -3.72), (3.35, -3.25)], VERM), prega='#8f5a22')
        faixa(L, [(.55, -.1), (1.05, -2.0), (1.5, -4.4)], [.9, 1.0, 1.2], az, .0225, OCRE2)
        tronco(L, 0, 0, 0, 'escamas', cinta=OURO, z=.018, cores=('#6b2230', '#3a3350', '#a8472e')); [ou(L, mo.fita(ab([(s * 1.05, 4.4), (s * 1.0, 3.0)], 4), .42, (0, 0)), .0268, .003, .006) for s in (-1, 1)]
        braco(L, (2.45, 3.55), (3.45, .55), (5.00, 1.30), pele, None, .026, -1, alto=OURO); braco(L, (-2.45, 3.55), (-4.70, 2.35), (-4.75, 5.75), pele, 'aberta', .026, 1, g=.12, alto=OURO, vira=True)
        colar(L, 0, 4.72, [(1.35, ['#c4583c']), (1.78, [az, OCRE2]), (2.18, ['ouro', VERM]), (2.60, [az, TURQ, OCRE2])], z=.0275, gotas=(VERM, az))
        H = L.em(.0, 5.05, 3.75); tr = ct([(.0, .92, 1), (-.26, .90), (-.48, .66), (-.55, .25), (-.60, -.1), (-.66, -.60, 1), (-.18, -.64, 1), (-.1, -.1), (.0, .3, 1)]); f(H, tr, az, .0275, .007, .03)
        with H.dentro(tr): pregas(H, [(.0, .95), (-.16, .6), (-.17, .1), (-.16, -.64)], [(-.05, 1.0), (-.48, .66), (-.58, .1), (-.67, -.6)], 7, .0024, OCRE2, .7)
        H.risco(tr, LN / H.k, TINTA); cabeca_seth(L, .0, 5.05, 3.75, .0285)
        fr = ct([(.02, .20, 1), (.16, .06), (.35, .03, 1), (.36, -.25), (.37, -.64, 1), (-.05, -.64, 1), (-.02, -.2)]); f(H, fr, az, .033, .006, .02)
        with H.dentro(fr): pregas(H, [(.04, .18), (.0, -.2), (-.02, -.64)], [(.33, .06), (.34, -.2), (.35, -.64)], 5, .0024, OCRE2, .7)
        H.risco(fr, LN / H.k, TINTA); [ou(H, mo.fita([a, b], .08, (0, 0)), .036, .003, .006) for a, b in (((-.065, -.55), (.385, -.55)), ((-.67, -.50), (-.165, -.55)))]
    K = T.em(.150, .405, .82, 0, True)
    for i in range(9): a = .55 + i * .26; K.mancha([(.015, .045), (.015 + .22 * cos(a - .07), .045 + .20 * sin(a - .07)), (.015 + .22 * cos(a + .07), .045 + .20 * sin(a + .07))], '#ffe7a0', .60)
    aro(T, corpo, .0034, '#f0b659', .011)
    # the chest, its lid thrown back, light in it
    a0, a1, b0, b1 = -.128, .150, -.082, .040; ou(K, [(a1 - .012, b1 - .012), (a1 + .030, b1 + .012), (a1 + .030, b1 + .200), (a1 - .012, b1 + .176)], .0265, .005, .010, LN)      # (the lid, on its hinge)
    f(K, [(a1 - .004, b1 + .010), (a1 + .020, b1 + .024), (a1 + .020, b1 + .182), (a1 - .004, b1 + .164)], '#8a4a26', .0275, -.002, .006, LF); [f(K, [(a1, b1 + .022 + i * .052), (a1 + .016, b1 + .032 + i * .052), (a1 + .016, b1 + .066 + i * .052), (a1, b1 + .056 + i * .052)], c, .0285, .002, .003, .0013) for i, c in enumerate((AZUL, VERM, TURQ))]
    K.mancha([(a0, b1), (a1, b1), (a1 - .01, b1 + .13), (.01, b1 + .20), (a0 - .03, b1 + .13)], '#ffe7a0', .55); f(K, [(a0 + .010, b1 - .004), (a1 - .010, b1 - .004), (a1 - .020, b1 + .022), (a0 + .020, b1 + .022)], '#fff6cc', .0275, .002, .01, LF)
    f(K, [(a0, b0), (a1, b0), (a1, b1), (a0, b1)], ('#b5682f', '#7a3c1c', (0, b1), (0, b0)), .030, .008, .014, LN)
    with K.dentro([(a0, b0), (a1, b0), (a1, b1), (a0, b1)]): [K.linha([(a0, b0 + i * .0305), (a1, b0 + i * .0305)], .0028, '#43200f', .6) for i in range(1, 4)]; [K.linha(ab([(x, y), (x + .02, y + .003), (x + .045, y - .001)]), .0012, '#5a2c14', .4) for x, y in ((-.09, -.066), (.02, -.036), (.08, -.066), (-.05, -.006), (.06, .022), (-.10, .024))]
    for x in (a0 + .008, .011, a1 - .008): ou(K, caixa(x - .011, b0 - .004, x + .011, b1 + .004), .037, .004, .006); [K.linha(bola(x, y, .0032), .0016, '#7a4a14') for y in (b0 + .014, b1 - .014)]
    for y in (b0, b1): ou(K, caixa(a0 - .008, y - .009, a1 + .008, y + .009), .039, .004, .006)
    ou(K, caixa(-.012, b1 - .044, .034, b1 - .002), .043, .004, .006); f(K, bola(.011, b1 - .024, .0085), VERM, .046, .003, .005, LF)
    # the palm it stands on: the fingers run under it, the thumb comes up at its side
    h = L.em(5.00, 1.30, 1.10, -.12); f(h, ct([(-.20, .30), (.30, .42), (1.10, .46), (3.30, .48), (3.55, .34), (3.45, .16), (3.10, .08), (1.9, -.30), (1.0, -.50), (.30, -.42), (-.20, -.30)], 6), pele, .049, .006, .016)
    for a, b in (((1.35, .24), (3.42, .30)), ((1.30, .02), (3.10, .10)), ((1.2, -.20), (2.35, -.12))): l(h, ab([a, b], 4), [.0008, .0018, .0008], mx(pele, TINTA, .62), .5)
    f(h, ct([(.20, .32), (.42, .92), (.80, 1.42), (1.06, 1.40), (1.02, .98), (.92, .40)]), pele, .051, .004, .009, LF); h.mancha(bola(.90, 1.26, .10, .13), mx(pele, '#f6d8b8', .55))
    # the whirlwind that stands on his other palm
    funil = ct([(.722, .655), (.716, .700), (.700, .755), (.672, .815), (.630, .875), (.600, .930, 1), (.86, .930, 1), (.830, .860), (.785, .800), (.755, .745), (.738, .695), (.734, .660)])
    T.forma(funil, ('#f7cf86', '#b0452a', (.69, .75), (.80, .80)), .012, .012, .035, linha=(LN, '#2a1420'), tom=0)
    with T.dentro(funil):
        for i in range(11):
            y = .672 + i * .024 + .0006 * i * i; r_ = .010 + .0105 * i
            T.linha(ab([(.727 - r_ - .02, y + .012 + r_ * .22), (.727, y - r_ * .16), (.727 + r_ + .02, y + .016 + r_ * .30)], 7), [.0014, .0030 + .0004 * i, .0014], ('#7a2618', '#fff0c0')[i % 2], .5)
    # sand running before him
    q = np.vstack([ab([(-.1, .12), (.10, .155), (.30, .12), (.52, .075), (.9, .125)], 10), [(.9, -.1), (-.1, -.1)]]); T.forma(q, ('#d9602f', '#a23a20', (.4, .15), (.4, 0)), .028, .006, .03, linha=(LN, TINTA), tom=0)
    with T.dentro(q): [T.linha(ab([(-.05, .115 - i * .024), (.12, .140 - i * .026), (.32, .105 - i * .022), (.54, .060 - i * .016), (.85, .105 - i * .024)], 8), [.0008, .0026, .0016, .0008], ('#f2a35c', '#7a2618')[i % 2], .6) for i in range(6)]
    # what the storm has already taken: a white crown, up to its brow in sand, and the end of a linen cloth
    C = T.em(.640, .030, .135, -.42); f(C, ct([(-.36, .10), (-.40, .52), (-.24, 1.02), (-.13, 1.30), (-.15, 1.44), (-.03, 1.53), (.09, 1.45), (.075, 1.30), (.22, 1.02), (.42, .52), (.40, .10)], 7), ('#fbf5e4', '#cdbf9e', (-.1, 1.), (.4, .5)), .036, .010, .03); ou(C, mo.fita(ab([(-.44, .30), (.0, .20), (.47, .30)], 6), .10, (0, 0)), .040, .004, .008)
    ou(C, ct([(.33, .30), (.36, .55), (.47, .72), (.60, .74), (.62, .66), (.52, .62), (.48, .50), (.50, .30)], 6), .042, .004, .008)
    q = np.vstack([ab([(.40, -.020), (.49, .036), (.60, .062), (.72, .076), (.90, .062)], 10), [(.9, -.1), (.40, -.02)]]); T.forma(q, ('#e2703a', '#a23a20', (.6, .08), (.6, 0)), .046, .005, .02, linha=(LN, TINTA), tom=0); T.linha(ab([(.46, .030), (.60, .046), (.80, .050)]), [.0006, .0026, .0006], '#f2a35c', .5)
    return acaba(T)


# ================================ Horus ================================
def coroa_dupla(L, x, y, k, z=.03, g=0.):
    """The red crown with the white one standing in it, k the width of the brow."""
    K = L.em(x, y, k, g); f(K, ct([(-.36, .28), (-.38, .62), (-.24, 1.02), (-.13, 1.30), (-.15, 1.44), (-.03, 1.53), (.09, 1.45), (.075, 1.30), (.20, 1.02), (.40, .60), (.44, .20)], 7), ('#f8f1de', '#d9cdaf', (-.1, 1.), (.4, .5)), z, .012, .05)
    c = ct([(-.50, .02, 1), (-.52, .55), (-.60, 1.36, 1), (-.44, 1.38, 1), (-.33, .72), (-.10, .42), (.20, .33), (.545, .26, 1), (.52, .04, 1), (.10, -.02)], 6); f(K, c, ('#c93b28', '#8f2018', (0, .6), (0, 0)), z + .002, .010, .03)
    l(K, ab([(-.36, .70), (-.12, .38), (.20, .285), (.52, .215)], 6), .0026, OCRE2, .4)
    e = mo.espiral(.40, .86, .115, .03, -1.6, 1.15, 30); f(K, mo.fita(np.vstack([ab([(-.30, .62), (-.08, .80), (.16, 1.0), (.34, 1.0)], 6)[:-4], e]), [.035, .035, .03, .02]), '#c93b28', z + .003, .004, .010, LF); return K


def hipopotamo(L, z=.012, c0='#8b5a63', c1='#5c3643'):
    """The beast of disorder, two units of head and shoulder rising from the river, looking right with its great mouth open."""
    dorso = ct([(-2.2, -.5, 1), (-2.25, .15), (-1.85, .62), (-1.30, .80), (-.80, .78), (-.45, .86), (-.2, .6), (-.1, -.5, 1)]); f(L, dorso, (c0, c1, (-1.2, .8), (-1.2, -.4)), z - .002, .016, .07)
    man = ct([(-.45, .05), (-.1, -.10), (.35, -.12), (.72, -.02), (1.02, .10), (1.10, .24), (1.0, .34), (.70, .28), (.38, .27), (.10, .34), (-.2, .45)]); f(L, man, (mix(c0, '#e8a58c', .25), c1, (.5, .3), (.4, -.1)), z, .010, .04)
    f(L, ct([(-.05, .36, 1), (.42, .235), (.98, .30), (1.0, .62), (.55, .66), (.1, .62)]), '#7a1f1c', z + .001, .001, .02, LF); f(L, ct([(.10, .33), (.45, .25), (.86, .30), (.80, .38), (.45, .40)]), '#d8705c', z + .002, .006, .02, LF)
    for X, Y, h, w in ((.90, .28, .26, .085), (.66, .26, .15, .07), (.50, .26, .10, .06)): f(L, ct([(X - w, Y, 1), (X - w * .7, Y + h * .7), (X + w * .1, Y + h, 1), (X + w * .8, Y + h * .6), (X + w * .8, Y, 1)]), GESSO, z + .003, .004, .010, LF)
    cab = ct([(-.75, .30), (-.80, .70), (-.62, 1.02), (-.35, 1.16), (-.12, 1.12), (.10, 1.14), (.45, 1.24), (.80, 1.42), (1.02, 1.42), (1.16, 1.28), (1.20, 1.05), (1.10, .86), (.90, .78), (.62, .70), (.34, .58), (.14, .46), (-.02, .30), (-.3, .1)])
    f(L, cab, (mix(c0, '#e8a58c', .18), c1, (.2, 1.25), (-.2, .2)), z + .004, .016, .07)
    for X, Y, h, w in ((.93, .82, -.20, .07), (.70, .75, -.13, .06)): f(L, ct([(X - w, Y, 1), (X - w * .5, Y + h * .7), (X, Y + h, 1), (X + w * .7, Y + h * .6), (X + w, Y, 1)]), GESSO, z + .0035, .003, .008, LF)
    with L.dentro(cab):
        L.mancha(ct([(.55, 1.15), (.95, 1.30), (1.25, 1.1), (1.1, .8), (.7, .74), (.5, .85)]), '#d08f86', .45); [L.mancha(bola(a, b, .018), c1) for a, b in ((.72, 1.0), (.82, .95), (.92, 1.02), (.80, 1.08), (.98, .92), (.66, .90))]
        [l(L, ab([(-.62 + i * .09, .42 + .02 * i), (-.55 + i * .09, .55), (-.56 + i * .09, .68)], 4), [.0004, .0018, .0004], c1, .6) for i in range(4)]
    f(L, bola(1.0, 1.36, .10, .055, -.4), c1, z + .008, .006, .012, LF); f(L, bola(.24, 1.17, .13, .09), mix(c0, '#e8a58c', .2), z + .0075, .008, .02, LF); f(L, bola(.25, 1.155, .075, .058), '#f4e2b4', z + .0095, .003, .008, LF)
    L.mancha(bola(.275, 1.155, .038), '#120b0c'); l(L, ab([(.12, 1.19), (.25, 1.245), (.38, 1.20)], 5), .0030, TINTA)
    for d in (.0, -.27):
        f(L, ct([(-.30 + d, 1.08), (-.36 + d, 1.24), (-.24 + d, 1.34), (-.13 + d, 1.24), (-.16 + d, 1.10)]), c0, z + (.006 if d == 0 else .002), .005, .014, LF)
        f(L, bola(-.24 + d, 1.21, .045, .065), '#d08f86', z + (.007 if d == 0 else .003), .001, .008, None)


def horus():
    """Knees braced on a boat of reeds, the double crown on the falcon's brow: the harpoon goes down into the jaws of the river-horse."""
    T = folha_nova('#e9c46a', 81); T.mancha(caixa(0, 0, .8, .9), ('#f4d98a', '#d99f4c', (.4, .3), (.4, .9))); g = np.random.default_rng(7)
    for i in g.permutation(19): x = (i + .5) / 19 * .88 - .04; ep.papiro(T, x, .10, .36 + .17 * abs(sin(i * 2.3)) + .14 * abs(x - .45) + g.uniform(-.03, .03), g.uniform(.046, .062), g.normal(0, .03), .30, .95, int(i) + 5, .001)
    ep.voa(T.em(.700, .660, .125, .25), 'marreco', 'sobe'); ep.voa(T.em(.500, .800, .120, .30), 'arrabio', 'sobe'); ep.voa(T.em(.065, .520, .095, .1, True), 'azul', 'bate')
    T.forma(caixa(-.1, -.1, .9, .215), ('#2f8f98', '#164a63', (0, .21), (0, 0)), .003, .001, .01, tom=0, linha=(LF, TINTA)); ep.ziguezague(T, -.05, .85, .012, .205, .020, .048, .0048, .0026, '#a9dcd2', 5, .75)
    with T.dentro(caixa(-.1, .116, .9, .9)): hipopotamo(T.em(.585, .085, .152), .010)
    with T.dentro(caixa(0, 0, .8, .115)):
        T.mancha(caixa(0, 0, .8, .125), ('#256f82', '#164a63', (0, .12), (0, 0)), .96); ep.ziguezague(T, -.05, .85, .012, .110, .020, .048, .0048, .0026, '#a9dcd2', 5, .75)
        [ep.peixe(T.em(x, y, k), q) for x, y, k, q in ((.16, .060, .17, 'tilapia'), (.47, .052, .15, 'tainha'))]
    for i, (x, r) in enumerate(((.33, .05), (.55, .11), (.735, .05))): T.linha(ab([(x - r, .130), (x - r * .4, .119), (x + r * .4, .119), (x + r, .130)], 6), [.001, .0042, .001], '#e4f4ea', .3)
    topo = [(-.03, .375), (.030, .300), (.12, .232), (.25, .212), (.37, .222), (.450, .285), (.480, .385)]; base = [(-.06, .355), (-.005, .250), (.10, .160), (.25, .130), (.40, .150), (.490, .255), (.510, .375)]
    feixe(T, topo, base, 5, .018, '#8fb35a', '#4f8048', (.14, .26, .42, .58, .72, .86)); ep.umbela(T, .497, .385, .070, -.22, 1., .95, .017)
    u = .0350; L = T.em(.215, .383, u, -.10); pele = '#a9532f'
    P0, P1 = L.p([(-4.4, 8.6)])[0], np.array([.660, .185]); d = (P1 - P0) / np.hypot(*(P1 - P0)); N_ = np.array([-d[1], d[0]])
    perna(L, (-.6, .2), (-2.35, -2.4), (-3.9, -4.55), pele, .021, 1, .95); perna(L, (.7, .2), (3.75, -1.15), (3.05, -4.55), pele, .023, 1, .95)
    f(L, mo.fita(ab([(-1.4, .1), (-2.6, -1.7), (-3.7, -3.6)], 6), [.30, .28, .50, .12]), '#c98f3f', .0225, .004, .010); braco(L, (-2.45, 3.55), (-4.35, 4.9), (-2.55, 6.1), pele, None, .0225, 1, alto=OURO)
    k = ct([(-1.40, .15, 1), (-1.75, -.9), (-2.45, -2.35, 1), (.6, -2.65), (3.55, -2.05, 1), (3.1, -.6), (1.45, .15, 1)])
    linho(L, k, [(-1.2, 0), (-1.6, -1.2), (-1.9, -2.7)], [(1.3, 0), (2.6, -1.0), (3.2, -2.6)], 15, z=.025, carnes=[membro([(-.4, .2, .9, .9), (-2.35, -2.4, .8, .8)]), membro([(.7, .2, .9, .9), (3.7, -1.2, .8, .8)])], pele=pele, barra=([(-2.4, -2.10),
        (.6, -2.38), (3.5, -1.82)], AZUL2))
    faixa(L, [(.5, -.1), (.95, -1.5), (1.25, -3.2)], [.8, .9, 1.1], AZUL, .0285, OCRE2)
    tronco(L, 0, 0, 0, 'escamas', cinta=OURO, z=.026, cores=(TURQ, AZUL2, VERM, AZUL2)); [ou(L, mo.fita(ab([(s * 1.05, 4.4), (s * 1.0, 3.0)], 4), .42, (0, 0)), .0345, .003, .006) for s in (-1, 1)]
    colar(L, 0, 4.72, [(1.35, [VERM]), (1.78, [AZUL, TURQ]), (2.18, ['ouro', VERM]), (2.60, [TURQ, AZUL, GESSO])], z=.0345)
    # the harpoon, its line in his belt; the arm that aims
    T.forma(mo.fita([P0, P1], .0088), '#8a4a2c', .0385, .004, .008, linha=(LF, TINTA), tom=0); [T.ouro(mo.fita([P0 + (P1 - P0) * t - d * .006, P0 + (P1 - P0) * t + d * .006], .0125, (0, 0)), .039, .003, .005) for t in (.16, .70, .74, .78)]
    T.forma(ct([P1 - d * .005 + N_ * .010, tuple(P1 - d * .005 + N_ * .010) + (1,), tuple(P1 + d * .040 + N_ * .017) + (1,), tuple(P1 + d * .034 + N_ * .006) + (1,), tuple(P1 + d * .085) + (1,), tuple(P1 + d * .034 - N_ * .006) + (1,),
        tuple(P1 + d * .040 - N_ * .017) + (1,), tuple(P1 - d * .005 - N_ * .010) + (1,)][1:]), '#c9b27a', .0392, .004, .008, linha=(LF, TINTA), tom=0)
    cabeca_falcao(L, .02, 5.05, 4.25, .036, g=-.02, comp=.58); coroa_dupla(L, .32, 8.72, 3.0, .0372, -.10)
    M = L.p([(-2.55, 6.1)])[0]; a = atan2(d[1], d[0]); Li = T.em(.215, .383, u, 0); m2 = P0 + d * np.dot(M - P0, d); mm = T.em(m2[0], m2[1], u, 0); f_ = L.em(-2.55, 6.1, 1.); mao(f_, 0, 0, .30, 'punho', pele, .041, k=1.05)
    q = P0 + d * np.hypot(*(P1 - P0)) * .50; e2 = [(q[0] - .215) / u, (q[1] - .383) / u]; c_, s_ = cos(.10), sin(.10); e2 = (e2[0] * c_ - e2[1] * s_, e2[0] * s_ + e2[1] * c_)
    braco(L, (2.45, 3.55), (2.55, .75), (e2[0] - .75, e2[1] - .10), pele, 'punho', .0415, 1, alto=OURO)
    return acaba(T)


# ================================ Osiris ================================
def coroa_atef(L, x, y, k, z=.03):
    """The tall white crown between its two plumes, on the ram's horns, the small disc at its point."""
    K = L.em(x, y, k); ch = [(.10, .10), (.42, .02), (.70, .12), (.92, .02), (1.12, .13)]
    for s in (-1, 1): f(K, mo.fita(ab([(s * a, b) for a, b in ch], 8), [.09, .10, .085, .05, .02]), '#c79a4c', z, .007, .014, LF); [l(K, [(s * (.22 + i * .10), .02), (s * (.25 + i * .10), .13)], .0014, '#6e4a1c', .4) for i in range(7)]
    for s in (-1, 1):
        q = ct([(s * .26, .12, 1), (s * .62, .30), (s * .72, .72), (s * .62, 1.16), (s * .44, 1.46), (s * .22, 1.50), (s * .18, 1.36), (s * .32, 1.26), (s * .30, .7)], 7); f(K, q, TURQ, z + .001, .007, .02)
        with K.dentro(q): [l(K, [(s * .30, .16 + i * .075), (s * .80, .30 + i * .085)], .0016, '#17474a', .5) for i in range(17)]; l(K, ab([(s * .36, .14), (s * .50, .7), (s * .42, 1.2), (s * .30, 1.42)], 7), .010, 'ouro' and OCRE2, .4)
        K.risco(q, LN / K.k, TINTA)
    q = ct([(-.40, .06, 1), (-.42, .40), (-.30, .88), (-.13, 1.28), (-.13, 1.42), (.0, 1.50), (.13, 1.42), (.13, 1.28), (.30, .88), (.42, .40), (.40, .06, 1)], 7); f(K, q, ('#fbf5e4', '#d3cdb6', (-.1, .9), (.42, .5)), z + .003, .016, .06)
    with K.dentro(q): [l(K, ab([(i * .10, .1), (i * .095, .6), (i * .05, 1.1), (i * .02, 1.4)], 6), .0013, '#c9c0a2', .5) for i in range(-3, 4)]
    K.risco(q, LN / K.k, TINTA); ou(K, bola(0, 1.60, .125), z + .004, .006, .012); ou(K, mo.fita(ab([(-.44, .10), (0, .02), (.44, .10)], 6), .11, (0, 0)), z + .006, .004, .008); return K


def irma(T, x, y, u, vira, emblema, veste, z=.012):
    """One of the two sisters, from the side, a wing held forward and up, the other down and round him."""
    L = T.em(x, y, u, 0, vira); pele = MULHER
    asa3(L, [(1.7, 7.7), (3.0, 9.2), (3.7, 11.6), (3.6, 14.2), (3.3, 15.4)], (3.0, 3.9, 4.3, 4.2, 3.2), (-1.0, -.55, -.15, .30, .95), 16, None, z - .004, ombro=.80); braco(L, (1.6, 7.6), (2.9, 9.0), (3.65, 11.3), pele, None, z + .008, 1, pulso=None)
    for d, zz in ((1.0, 0), (.1, .001)): pe(L, d - .9, .45, 0, pele, z + zz, .95, '#c99b52')
    c = ct([(-1.3, 9.0, 1), (-1.05, 7.4), (-1.15, 6.2), (-1.65, 4.6), (-1.45, 2.4), (-1.35, .75, 1), (1.15, .75, 1), (1.05, 2.6), (1.0, 4.6), (.80, 6.2), (1.25, 7.5), (1.05, 9.0, 1)]); f(L, c, veste, z + .003, .010, .04)
    with L.dentro(c):
        for j in range(26):
            for i in range(9): X, Y = -2 + (i + .5 * (j % 2)) * .50, .8 + j * .34; [l(L, [(X, Y), (X + s * .25, Y + .34)], .0022, OCRE2 if (i + j) % 2 else TURQ, .3) for s in (-1, 1)]
        L.mancha(caixa(-3, .7, 3, 1.05), OCRE2)
    L.risco(c, LN / u, TINTA); faixa(L, [(-1.2, 5.95), (-.1, 5.8), (.85, 5.95)], .42, OURO, z + .008, None)
    asa3(L, [(-1.0, 7.5), (.9, 6.5), (3.2, 6.2), (5.4, 6.6)], (3.2, 3.8, 3.8, 2.8), (-1.75, -1.30, -.85, -.15), 11, dict(longas=['#2f7f8f', AZUL], medias=[OCRE], ponta2=[VERM]), z + .009, ombro=.75)
    braco(L, (-1.0, 7.6), (.6, 6.6), (3.0, 6.35), pele, None, z + .021, 1, pulso=None)
    colar(L, -.05, 9.0, [(1.15, [VERM]), (1.55, [TURQ, AZUL, GESSO])], z=z + .010, gotas=None); cabeca(L, .0, 9.35, 3.45, pele, 'longa', z=z + .012, fita_=OURO, nariz=.75, boca=1.15, pescoco=(-.05, 8.7, .62), brinco=None, sorri=.2, cor_cab='#1c2438')
    emblema(L.em(-.45, 12.75, 1.), z + .013)


def osiris():
    """Green and white and still, face to face with whoever looks; the wheat grows from the black earth at his feet; his two sisters shut him in their wings."""
    T = folha_nova('#0f3a34', 91); T.mancha(caixa(0, 0, .8, .9), ('#2a7a63', '#0c2a2c', (.4, .50), .62))
    for i in range(48): a = 2 * pi * (i + .5) / 48; T.linha([(.4 + .215 * cos(a), .60 + .245 * sin(a)), (.4 + 1.0 * cos(a), .60 + 1.0 * sin(a))], [.0012, .0024], '#4fa07f', 0, alfa=.30)
    T.forma(ct([(-.1, .080), (.2, .105), (.4, .112), (.6, .105), (.9, .080), (.9, -.1, 1), (-.1, -.1, 1)]), ('#2b2022', '#120d10', (.4, .11), (.4, 0)), .002, .010, .03, tom=0, linha=(LN, TINTA))
    for i in range(27):                                               # (the seed that was in the dark: roots, blade, ear)
        x = -.01 + i * .0315; h = .135 + .045 * sin(i * 1.7) + .02 * cos(i * 3.1) - .10 * np.exp(-((x - .4) / .10) ** 2); y = .085; c_ = [(x, y), (x + .004 * sin(i), y + h * .5), (x + .010 * sin(i * 2.1), y + h)]
        [T.linha(ab([(x, y), (x + s * .008, y - .025), (x + s * .004, y - .05 - .012 * (i % 3))], 5), [.0020, .0006], '#b8a07a', .3) for s in (-1, 1)]
        T.forma(mo.fita(ab(c_, 6), .0040), '#8fbf5c', .003, .002, .004, linha=(.0012, TINTA), tom=0)
        [T.forma(mo.fita(ab([(x, y + h * t), (x + s * .014, y + h * t + .026), (x + s * .030, y + h * t + .018)], 5), [.004, .008, .001]), '#6fae5c', .003, .002, .004, linha=(.0012, TINTA), tom=0) for s, t in ((-1, .15), (1, .35))]; q = c_[-1]
        for j in range(5): [T.ouro(bola(q[0] + s * .0050, q[1] + j * .0105 + (s > 0) * .004, .0062, .0036, pi / 2 - s * .5), .0045, .003, .003, linha=(.0010, TINTA)) for s in (-1, 1)]
        [T.linha([(q[0], q[1] + .050), (q[0] + s * .010, q[1] + .078)], [.0012, .0004], OCRE2, .2) for s in (-1, 0, 1)]
    def trono(K, z):
        ou(K, ct([(-.75, 0, 1), (.75, 0, 1), (.75, .65, 1), (.05, .65, 1), (.05, 1.9, 1), (-.75, 1.9, 1)]), z, .005, .01); f(K, caixa(-.58, .72, -.12, 1.72), AZUL, z + .001, .002, .004, LF); f(K, caixa(-.55, .16, .55, .48), VERM, z + .001, .002, .004, LF)
    def casa(K, z):
        ou(K, caixa(-.55, 0, .55, 1.35), z, .005, .01); f(K, caixa(-.33, .18, .33, 1.10), AZUL, z + .001, .002, .004, LF); ou(K, ct([(-.80, 1.40, 1), (.80, 1.40, 1), (.62, 1.95), (.0, 2.12), (-.62, 1.95)]), z + .001, .006, .01)
        l(K, [(-.70, 1.62), (.70, 1.62)], .0020, VERM)
    irma(T, .088, .075, .0418, False, trono, '#b23b2a'); irma(T, .712, .075, .0418, True, casa, '#8f3a4a')
    # the god
    u = .0600; L = T.em(.400, .046, u); verde = '#4f9a6a'; vs = '#2f6e4c'
    man = ct([(-1.10, 7.05, 1), (-2.05, 6.85), (-2.42, 6.2), (-2.30, 4.9), (-1.95, 3.4), (-1.72, 1.6), (-1.55, .55), (-1.75, -.1, 1), (1.75, -.1, 1), (1.55, .55), (1.72, 1.6), (1.95, 3.4), (2.30, 4.9), (2.42, 6.2), (2.05, 6.85), (1.10, 7.05, 1)])
    f(L, man, ('#fbf6e6', '#cfc8b0', (0, 4), 3.4), .026, .014, .035)
    with L.dentro(man):
        for j in range(12):
            y = .1 + j * .60; [l(L, ab([(s * 2.6, y + 1.35), (s * 1.2, y + .55), (-s * .2, y)], 6), [.0010, .0022, .0014], '#b9ab86', .6) for s in (-1, 1)]
            j < 9 and L.mancha(ct([(0, y + .28, 1), (.14, y + .10, 1), (0, y - .08, 1), (-.14, y + .10, 1)]), (VERM, TURQ, OCRE)[j % 3])
        [f(L, q, c_, .0275, .002, .004, LF) for q, c_ in ((caixa(-.27, -.1, .27, 3.9), '#efe3c0'),)]; [f(L, caixa(-.21, .02 + i * .43, .21, .36 + i * .43), (AZUL, VERM, TURQ, OCRE2)[i % 4], .0285, .002, .004, .0014) for i in range(9)]
    L.risco(man, LN / u, TINTA)
    colar(L, 0, 7.15, [(1.05, [VERM]), (1.40, [TURQ, AZUL]), (1.78, ['ouro', VERM]), (2.16, [AZUL, TURQ, GESSO]), (2.48, [VERM, OCRE2])], z=.031, fx=1.0, fy=.96, conta=.0092)
    # crook and flail, crossed in the green hands
    for s in (-1, 1):
        a, b = (-s * .95, 3.55), (s * 1.62, 6.55); f(L, mo.fita([a, b], .20), AZUL, .037, .005, .010, LF)
        [ou(L, mo.fita([np.array(a) + (np.array(b) - a) * t, np.array(a) + (np.array(b) - a) * (t + .05)], .21, (0, 0)), .0375, .004, .006, .0014) for t in np.arange(.0, .98, .13)]
        if s < 0: e = ab([b, (b[0] - .42, b[1] + .52), (b[0] - .30, b[1] + 1.05), (b[0] + .22, b[1] + 1.02), (b[0] + .30, b[1] + .62)], 9); ou(L, mo.fita(e, [.20, .22, .20, .15]), .038, .005, .010)
        else:
            for i, t in enumerate((-.55, -.10, .35)):
                q = [(b[0], b[1]), (b[0] + .62 + t * .30, b[1] - .18 + t * .75)]; e = np.array(q[1]) + np.array([.42 + .12 * i, -1.75 + .25 * i]) * 1.; l(L, q, .0030, TINTA)
                f(L, mo.fita([q[1], e], [.13, .20, .26], (0, 0)), (VERM, 'ouro', AZUL)[i], .0375 + .0004 * i, .005, .008, LF)
                [f(L, mo.fita([np.array(q[1]) + (e - q[1]) * w, np.array(q[1]) + (e - q[1]) * (w + .06)], .24, (0, 0)), OCRE2, .0385, .003, .004, .0012) for w in (.22, .48, .74)]
    for s in (-1, 1):
        f(L, membro([(s * 2.15, 4.35, .52, .50), (s * 1.35, 4.32, .46, .46), (-s * .10 + s * .50, 4.55, .36, .38)]), LA, .0385 if s < 0 else .0400, .010, .02)
        [l(L, ab([(s * (1.9 - i * .32), 3.95), (s * (1.85 - i * .32), 4.35), (s * (1.95 - i * .32), 4.75)], 4), .0014, PREGA, .4) for i in range(4)]
        mao(L, s * .42, 4.60, pi if s > 0 else 0, 'punho', verde, .0405 if s < 0 else .0420, vira=s > 0, k=1.02)
    # his face, from the front
    H = L.em(0, 8.75, 1.); f(H, ct([(-.62, -1.7, 1), (-.60, -.6), (.60, -.6), (.62, -1.7, 1)], 5), (vs, verde, (0, -.8), (0, -1.6)), .0305, .010, .03)
    R = ct([(-1.42, .75), (-1.40, .0), (-1.18, -.62), (-.70, -1.08), (.0, -1.25), (.70, -1.08), (1.18, -.62), (1.40, .0), (1.42, .75), (1.2, 1.45), (0, 1.7), (-1.2, 1.45)], 8)
    for s in (-1, 1): f(H, ct([(s * 1.36, .45), (s * 1.70, .52), (s * 1.80, .18), (s * 1.66, -.22), (s * 1.36, -.34)]), vs, .0325, .007, .02, LF); l(H, ab([(s * 1.48, .32), (s * 1.64, .28), (s * 1.62, -.02), (s * 1.48, -.14)], 5), .0020, '#173d2c', .5)
    f(H, R, ('#63b07c', '#357a55', (-.1, .1), 1.6), .034, .024, .09)
    for s in (-1, 1):
        o = [(s * .28, .06, 1), (s * .48, .24), (s * .76, .28), (s * 1.02, .13), (s * 1.08, .02, 1), (s * .82, -.09), (s * .52, -.09)]; f(H, ct(o), '#fbf4df', .037, .002, .010, None); H.mancha(bola(s * .67, .10, .165, .175), '#7a4a1e')
        H.mancha(bola(s * .67, .10, .098), '#0f0b0b'); H.mancha(bola(s * .67 - .05, .165, .034), '#ffffff')
        l(H, ab([(s * .24, .04), (s * .48, .255), (s * .76, .295), (s * 1.04, .13), (s * 1.42, .06)], 7), [.0024, .0052, .0056, .0046, .0036], TINTA, .5)
        l(H, ab([(s * .28, .05), (s * .55, -.10), (s * .84, -.10), (s * 1.08, .02)], 6), [.0010, .0026, .0022], TINTA, .4)
        l(H, ab([(s * .22, .50), (s * .60, .70), (s * 1.0, .62), (s * 1.38, .40)], 6), [.0040, .0068, .0060, .0030], '#12281f', .5); l(H, ab([(s * .62, -.62), (s * .74, -.42), (s * .70, -.25)], 4), [.0004, .0014, .0004], '#1f5a3e', .4)
    l(H, ab([(-.15, .38), (-.13, .02), (-.18, -.22)], 5), [.0006, .0022, .0014], '#1f5a3e', .5)
    f(H, ct([(-.13, .30), (.0, .40), (.13, .30), (.15, -.05), (.32, -.30), (.17, -.44), (.0, -.42), (-.17, -.44), (-.32, -.30), (-.15, -.05)]), ('#79c08d', '#3f8a60', (-.05, -.1), .5), .038, .010, .03, None)
    l(H, ab([(-.33, -.29), (-.22, -.43), (0, -.41), (.22, -.43), (.33, -.29)], 5), [.0014, .0026, .0014], '#12281f', .5)
    f(H, ct([(-.46, -.665, 1), (-.20, -.565), (0, -.60), (.20, -.565), (.46, -.665, 1), (.20, -.82), (0, -.845), (-.20, -.82)]), '#2f6b50', .037, .006, .02, None)
    l(H, ab([(-.48, -.655), (-.18, -.69), (0, -.675), (.18, -.69), (.48, -.655)], 6), [.0016, .0032, .0016], '#0f231b', .5)
    b = ct([(-.27, -1.10, 1), (.27, -1.10, 1), (.33, -2.1), (.42, -2.45), (.0, -2.62), (-.42, -2.45), (-.33, -2.1)]); f(H, b, '#24365f', .040, .010, .025)
    with H.dentro(b): [l(H, ab([(-.45, -1.05 - i * .17), (0, -1.20 - i * .17), (.45, -1.05 - i * .17)], 4), .0024, OCRE2, .5) for i in range(10)]
    H.risco(b, LN / H.k, TINTA); [l(H, ab([(s * .27, -1.12), (s * 1.0, -.72), (s * 1.38, .1)], 6), .0030, '#24365f', .5) for s in (-1, 1)]
    coroa_atef(L, 0, 9.72, 2.62, .0425); naja(L, .0, 9.86, .95, 0, z=.050)
    return acaba(T)


# ================================ Sobek ================================
def cabeca_croco(L, x, y, k, z=.026, g=0., verde='#4f8a4c', claro='#d8d79a', vira=False, ln=LN):
    """The crocodile: long jaws, teeth outside them, the ridge of plates down the skull."""
    H = L.em(x, y, k, g, vira); esc = '#1f4430'
    for i, (a, b, r, s) in enumerate(((-.30, .72, 2.5, .15), (-.20, .87, 2.2, .15), (-.06, .97, 1.9, .14), (.09, 1.02, 1.6, .12), (-.36, .55, 2.8, .14), (-.40, .38, 3.0, .13), (-.42, .22, 3.1, .12))):
        f(H.em(a, b, s, r), ct([(-.2, .6, 1), (1.0, .15, 1), (-.2, -.6, 1)], 4), '#2f6a44', z - .001, .006, .012, LF)
    man = ct([(-.02, .24), (.20, .235), (.55, .255), (.95, .275), (1.30, .285), (1.50, .315), (1.51, .235), (1.40, .165), (1.20, .185), (1.0, .125), (.78, .150), (.56, .070), (.34, .03), (.34, -.25), (-.24, -.25), (-.30, .1)])
    f(H, man, (claro, '#8fae6a', (.6, .15), (0, .3)), z, .009, .035, ln)
    with H.dentro(man): [l(H, ab([(-.30, .14 - i * .085), (.0, .04 - i * .085), (.36, .06 - i * .085)], 5), .0018, '#7d9a5a', .5) for i in range(5)]
    f(H, ct([(.25, .275), (.8, .285), (1.48, .33), (1.48, .29), (.8, .25), (.25, .24)]), '#6b1f1a', z + .001, .001, .01, None)
    for i in range(9): X = .40 + i * .125; f(H, ct([(X - .032, .225 + .008 * i, 1), (X, .335 + .008 * i, 1), (X + .032, .225 + .008 * i, 1)], 4), GESSO, z + .0035, .004, .008, .0014)
    cra = ct([(-.34, .20), (-.40, .50), (-.28, .82), (-.06, .97), (.16, 1.0), (.33, .93), (.42, .78), (.56, .665), (.76, .635), (.96, .555), (1.20, .535),
        (1.36, .605), (1.52, .57), (1.61, .44), (1.56, .320), (1.40, .285), (1.21, .345), (.99, .280), (.75, .335), (.50, .290),
        (.25, .285), (.08, .20), (-.12, .13)])
    f(H, cra, (verde, mix(verde, '#17352a', .45), (.2, .95), (.1, .2)), z + .004, .013, .05, ln)
    with H.dentro(cra):
        for j in range(8):
            for i in range(16): X, Y = -.42 + i * .125 + .062 * (j % 2), .24 + j * .095; (X < .25 or Y < .50 or Y > .66) and l(H, ab([(X - .05, Y), (X, Y - .045), (X + .05, Y)], 4), .0015, esc, .5)
        H.mancha(ct([(.30, .27), (.8, .345), (1.2, .37), (1.6, .36), (1.6, .25), (.3, .2)]), claro, .8); [H.mancha(bola(.50 + i * .125, .355 + .004 * i, .011), esc) for i in range(8)]
    for i in range(9):
        X = .465 + i * .125; Y = (.302, .318, .332, .305, .292, .325, .345, .300, .308)[i]; h_ = (.07, .09, .08, .13, .15, .08, .07, .13, .12)[i]
        f(H, ct([(X - .024 - h_ * .09, Y + .012, 1), (X + .008, Y - h_, 1), (X + .024 + h_ * .09, Y + .012, 1)], 4), GESSO, z + .0055, .004, .008, .0014)
    f(H, bola(1.445, .545, .050, .028, -.3), esc, z + .007, .003, .008, LF); f(H, ct([(.02, .74), (.10, .95), (.28, .985), (.44, .84), (.42, .70), (.24, .64)]), mix(verde, '#a9c56a', .3), z + .0065, .009, .02, LF)
    olho(H.em(.235, .775, 1., -.10), 0, 0, .25, verde, '#f0b32e', z=z + .010, cor='#fff0b8', cauda=.9, sobr='#17352a'); return H


def sobek():
    """The lord of the river stands up out of it at dusk, water still running off him; the herons go up all round."""
    T = folha_nova('#155060', 101); T.mancha(caixa(0, 0, .8, .9), ('#3f9a94', '#0d2f47', (.4, .30), (.4, .88))); T.forma(bola(.205, .375, .195, n=90), ('#ffd98a', '#e8703f', (.215, .50), (.215, .24)), .0008, .003, .012, tom=0)
    g = np.random.default_rng(8)
    for i in g.permutation(15): x = (i + .5) / 15 * .88 - .04; ep.papiro(T, x, .16, .40 + .10 * abs(sin(i * 2.3)) + .16 * abs(x - .45) + g.uniform(-.03, .03), g.uniform(.046, .060), g.normal(0, .03), .42, .95, int(i) + 50, .001)
    T.forma(caixa(-.1, -.1, .9, .245), ('#2b8794', '#0c2f48', (0, .245), (0, 0)), .002, .001, .01, tom=0, linha=(LF, TINTA)); ep.ziguezague(T, -.05, .85, .012, .238, .021, .050, .0050, .0026, '#8fd3cc', 7, .7)
    for x, y, k, a, v, q in ((.215, .735, .220, .25, True, 'branca'), (.665, .640, .215, .45, False, 'branca'), (.062, .600, .120, .15, True, 'cinza'), (.735, .425, .135, .25, False, 'cinza')): garca_voa(T.em(x, y, k, a, v), q)
    u = .0560; L = T.em(.475, .180, u, 0, True); pele = '#6a9a52'
    perna(L, (.6, -.5), (.8, -4.4), (.8, -8), pele, .012, 1, 1., None); perna(L, (-.6, -.5), (-.8, -4.4), (-.8, -8), pele, .012, 1, 1., None)
    k = ct([(-1.45, .1, 1), (-2.05, -1.2), (-2.25, -3.7, 1), (2.45, -3.7, 1), (2.15, -1.2), (1.45, .1, 1)]); linho(L, k, [(-1.3, 0), (-1.9, -1.6), (-2.1, -3.9)], [(1.3, 0), (2.0, -1.6), (2.3, -3.7)], 13, '#f0dfae', .0145, prega='#a98a4c')
    faixa(L, [(0, -.1), (.1, -1.6), (.15, -3.4)], [1.0, 1.1, 1.3], VERM, .0205, OCRE2)
    braco(L, (2.45, 3.55), (4.35, 1.9), (5.20, 3.85), pele, None, .019, 1, alto=OURO); tronco(L, 0, 0, 0, 'escamas', cinta=OURO, z=.017, cores=('#c4662c', OCRE2, '#a5341f', TURQ))
    [ou(L, mo.fita(ab([(s * 1.05, 4.4), (s * 1.0, 3.0)], 4), .42, (0, 0)), .0255, .003, .006) for s in (-1, 1)]
    colar(L, 0, 4.72, [(1.35, [VERM]), (1.78, [AZUL, TURQ]), (2.18, ['ouro', AZUL]), (2.60, [VERM, TURQ, GESSO])], z=.0265)
    cetro(L, 5.75, -4.6, 9.2, .021, w=.27); mao(L, 5.20, 3.85, 1.15, 'punho', pele, .0245, k=1.05)
    H = L.em(.0, 5.05, 3.7); az = '#27457f'; tr = ct([(.0, .90, 1), (-.26, .88), (-.48, .66), (-.55, .25), (-.60, -.1), (-.66, -.60, 1), (-.18, -.64, 1), (-.1, -.1), (.0, .3, 1)]); f(H, tr, az, .0265, .007, .03)
    with H.dentro(tr): pregas(H, [(.0, .95), (-.16, .6), (-.17, .1), (-.16, -.64)], [(-.05, 1.0), (-.48, .66), (-.58, .1), (-.67, -.6)], 7, .0024, OCRE2, .7)
    H.risco(tr, LN / H.k, TINTA); cabeca_croco(L, .0, 5.05, 3.55, .029)
    fr = ct([(-.02, .16, 1), (.12, .04), (.33, .02, 1), (.34, -.25), (.35, -.64, 1), (-.07, -.64, 1), (-.05, -.2)]); f(H, fr, az, .0335, .006, .02)
    with H.dentro(fr): pregas(H, [(.0, .16), (-.03, -.2), (-.05, -.64)], [(.31, .06), (.32, -.2), (.33, -.64)], 5, .0024, OCRE2, .7)
    H.risco(fr, LN / H.k, TINTA); [ou(H, mo.fita([a, b], .08, (0, 0)), .037, .003, .006) for a, b in (((-.085, -.55), (.365, -.55)), ((-.67, -.50), (-.165, -.55)))]
    # the horns, the two plumes, the disc
    K = L.em(.25, 8.68, 1.20)
    for s in (-1, 1):
        q = ct([(s * .10, .35, 1), (s * .95, .5), (s * 1.12, 1.6), (s * .95, 2.65), (s * .50, 3.15), (s * .10, 2.9, 1)], 7); f(K, q, TURQ if s > 0 else AZUL2, .0285 + .001 * (s > 0), .007, .02)
        with K.dentro(q): [l(K, [(s * .05, .3 + i * .17), (s * 1.3, .62 + i * .19)], .0018, '#12303a', .5) for i in range(17)]; l(K, ab([(s * .34, .3), (s * .52, 1.6), (s * .42, 3.0)], 6), .0060, OCRE2, .4)
        K.risco(q, LN / K.k, TINTA)
    ou(K, bola(0, .92, .62, n=40), .031, .010, .03, LN); f(K, bola(0, .92, .46, n=40), VERM, .033, .008, .03, LF)
    for s in (-1, 1): ou(K, mo.fita(ab([(0, .20), (s * .8, .08), (s * 1.4, .28), (s * 1.95, .14), (s * 2.35, .42)], 9), [.26, .28, .24, .15, .04]), .032, .006, .012)
    # what runs off him, the rings that open
    braco(L, (-2.45, 3.55), (-3.55, .85), (-2.55, -1.2), pele, 'punho', .031, 1, alto=OURO, g=-1.0)
    q = np.vstack([ab([(-.1, .142), (.12, .130), (.33, .142), (.48, .130), (.64, .142), (.9, .130)], 8), [(.9, -.1), (-.1, -.1)]]); T.forma(q, ('#2b8794', '#0c2f48', (0, .14), (0, 0)), .034, .001, .02, linha=(LF, TINTA), tom=0)
    with T.dentro(q):
        for i, r in enumerate((.115, .175, .245, .33)):
            T.linha(np.stack([.475 + np.cos(np.linspace(0, 2 * pi, 60)) * r, .122 + np.sin(np.linspace(0, 2 * pi, 60)) * r * .26], 1), [.0052, .0030, .0052][: 3], ('#d6f0e4', '#8fd3cc')[i % 2], .5, alfa=.95 - .15 * i)
        for x, y, r, qq in ((.10, .040, .062, 'azul'), (.72, .036, .066, 'rosa'), (.62, .066, .040, 'azul')): ep.lotus(T.em(x, y, r), qq); T.forma(bola(x + r * 1.1, y - .004, r * .8, r * .22), VERDE, .035, .002, .006, linha=(LF, TINTA), tom=0)
    for x, y, h in ((.390, .180, .040), (.560, .170, .034), (.600, .320, .030), (.352, .295, .028), (.655, .225, .030)):
        T.forma(ct([(x, y + h, 1), (x + h * .22, y + h * .3), (x, y), (x - h * .22, y + h * .3)], 6), '#c9efe8', .036, .003, .006, linha=(.0014, TINTA), tom=0)
    return acaba(T)


# ================================ the Medjay ================================
def medjay():
    """Three bowmen of the desert, one behind another on the crest, one breath, three strings drawn."""
    T = folha_nova('#d9a9b0', 111); T.mancha(caixa(0, 0, .8, .9), ('#f3c9a0', '#8d7aa6', (.4, .25), (.4, .88))); T.forma(bola(.455, .640, .215, n=90), ('#fdf3d6', '#f3c9b0', (.42, .70), .30), .001, .003, .012, tom=0)
    [T.mancha(bola(x, y, r, r * .8), '#eec3a6', .45) for x, y, r in ((.40, .76, .035), (.53, .72, .05), (.47, .80, .022), (.58, .62, .03), (.33, .68, .028))]
    estrelas(T, [(.215, .860, .008), (.135, .800, .007), (.705, .760, .008), (.665, .845, .007), (.045, .735, .008), (.755, .655, .007)])
    T.forma(ct([(-.1, .30), (.06, .37), (.20, .33), (.36, .40), (.52, .345), (.66, .40), (.90, .33), (.9, -.1, 1), (-.1, -.1, 1)]), ('#d08f7c', '#b86a55', (.4, .40), (.4, .2)), .001, .006, .04, linha=(LF, TINTA), tom=0)
    # the valley: painted doors in the rock, small pyramids of brick
    T.forma(ct([(-.1, .245), (.2, .262), (.5, .245), (.9, .262), (.9, -.1, 1), (-.1, -.1, 1)]), ('#e5b98a', '#c98a5a', (.4, .26), (.4, .1)), .002, .005, .03, linha=(LF, TINTA), tom=0)
    for x, w, h in ((.045, .060, .105), (.135, .050, .085), (.665, .066, .115), (.755, .056, .095), (.59, .040, .066)):
        T.forma([(x - w, .235), (x, .235 + h), (x + w, .235)], ('#f2dcae', '#d9a56e', (x - w * .2, .3), (x + w * .5, .24)), .003, .006, .015, linha=(LF, TINTA), tom=0)
        T.forma(caixa(x - .010, .235, x + .010, .262), '#5a2f28', .0035, .001, .004, linha=(.0014, TINTA), tom=0); T.mancha([(x + w * .12, .235), (x, .235 + h), (x + w, .235)], '#a8603f', .30)
    P = [((.150, .478), .0375, .0, dict(peruca='crespa', idade=.75, barba='curta', pele='#7a4632', nariz=1.05), '#f3ead4', AZUL, 'pena', -.02), ((.352, .366), .0400, .0, dict(peruca='crespa', idade=.0, pele='#4f2c23', nariz=.85, boca=1.15),
        '#e8c88a', VERM, 'fita', .05), ((.560, .248), .0425, .0, dict(peruca='calva', idade=.35, pele='#6b3a2a', nariz=1., queixo=1.08), '#f6eeda', TURQ, 'brinco', .0)]
    for i, ((x, y), u, g_, c_, pano, cor, enf, a) in enumerate(P):
        z = .006 + i * .010; L = T.em(x, y, u, 0.); U = L.em(0, .1, 1., (.36, .30, .24)[i]); pl = c_['pele']; fino = (.88, .96, 1.10)[i]; sb = (0., 3.55); M1 = (4.70, 4.35 + a * 4); th = atan2(M1[1] - 3.75, M1[0] + 1.35)
        perna(L, (-.7, .1), (-2.3, -2.7), (-4.3, -4.9), pl, z, 1, 1., 0.); perna(L, (.7, .1), (3.1, -2.2), (2.75, -5.1), pl, z + .001, 1, 1., 0.)
        # the quiver, its feathers
        f(U, mo.fita([(-3.0, 5.2), (-1.0, 1.0)], [.95, .85, .62]), '#a5522c', z + .001, .008, .02)
        [f(U, mo.fita([(-3.0 + .28 * j, 5.2 + .13 * j), (-3.42 + .28 * j, 6.35 + .10 * (j % 2))], [.09, .30, .24], (0, 0)), (GESSO, VERM, GESSO, TURQ)[j], z + .0005 + .0002 * j, .003, .006, LF) for j in range(-1, 3)]
        [f(U, mo.fita([(-3.0 + t * 2, 5.2 - t * 4.2), (-2.94 + t * 2, 5.07 - t * 4.2)], .96 - .3 * t, (0, 0)), OCRE2, z + .0015, .002, .004, LF) for t in (.06, .4)]
        k = ct([(-1.40, .15, 1), (-1.85, -1.0), (-2.45, -2.3, 1), (.3, -2.55), (2.95, -1.95, 1), (2.45, -.8), (1.45, .15, 1)])
        linho(L, k, [(-1.2, 0), (-1.7, -1.2), (-2.3, -2.4)], [(1.3, 0), (2.2, -1.0), (2.8, -2.0)], 13, pano, z + .003, prega='#a58c62', barra=([(-2.45, -2.02), (.3, -2.28), (2.9, -1.70)], cor))
        faixa(L, [(.6, -.1), (.8, -1.4), (.85, -2.75)], [.7, .8, 1.0], cor, z + .008, OCRE2)
        tronco(U, 0, 0, 0, 'tunica', pano, larg=fino, cinta=cor, z=z + .004, pele=pl); faixa(U, [(-1.7 * fino, 3.7), (0, 2.0), (1.35, .55)], .50, '#8a4a2a', z + .011, OCRE2)
        # the bow at full draw, the arrow
        A0 = U.em(M1[0], M1[1], 1., th); arc = ab([(-1.35, 4.35), (-.95, 3.7), (.05, 2.5), (.42, 1.0), (.40, 0), (.42, -1.0), (.05, -2.5), (-.95, -3.7), (-1.35, -4.35)], 7)
        f(A0, mo.fita(arc, [.10, .20, .30, .26, .30, .20, .10]), '#9a5a2e', z + .0125, .006, .010, LF)
        [f(A0, bola(*q_, .15, .11), cor, z + .013, .003, .005, .0014) for q_ in ((.17, 2.2), (.17, -2.2), (.36, 1.3),
            (.36, -1.3))]
        cd = np.hypot(M1[0] + 1.35, M1[1] - 3.75); [l(A0, [(-1.35, s * 4.35), (-cd + .35, 0)], .0018, '#fff3d8', .2) for s in (-1, 1)]; pt = 1.45 if i == 2 else .30   # (the farther arrows end behind the next man's head)
        braco(U, (2.45 * fino, 3.60), (3.55 * fino, 3.85), M1, pl, 'punho', z + .014, 1, g=th, alto=cor, esc=.96); f(A0, mo.fita([(-cd + .45, .10), (pt + .10, .10)], .10), '#d9b36a', z + .0165, .002, .003, LF)
        f(A0, ct([(pt, .30, 1), (pt + .90, .10, 1), (pt, -.10, 1), (pt + .17, .10, 1)], 4), '#6d6258', z + .0168, .004, .005, LF)
        [f(A0, ct([(-cd + .5, .10, 1), (-cd + .35, .10 + s * .34, 1), (-cd + 1.05, .10 + s * .34, 1), (-cd + 1.35, .10, 1)], 4), GESSO if s > 0 else VERM, z + .0167, .002, .003, LF) for s in (-1, 1)]
        H = cabeca(U, .10, 5.05, 3.5, pl, c_['peruca'], z=z + .015, idade=c_['idade'], barba=c_.get('barba'), nariz=c_['nariz'], boca=c_.get('boca', 1.), queixo=c_.get('queixo', 1.), pescoco=(0, 4.2, .74), brinco=OURO if enf == 'brinco' else None,
            fita_=cor if enf != 'brinco' else None, abre=.92)
        if enf == 'pena':
            F_ = H.em(-.30, .86, .85, 1.95); f(F_, ct([(0, 0, 1), (.3, .12), (.8, .13), (1.05, 0), (.8, -.10), (.3, -.07)]), GESSO, z + .014, .003, .008, LF); l(F_, [(0, 0), (.98, .0)], [.0020, .0008], '#8a6d38')
            F_.mancha(ct([(.78, .16), (1.1, 0), (.78, -.14)]), TINTA)
        braco(U, (-2.45 * fino, 3.60), (-4.75 * fino, 4.75), (-1.15, 3.85), pl, 'punho', z + .018, 1, g=-.05, alto=cor, esc=.96, pulso=None)
        if i < 2:                                                     # (the ridge he stands on, and the air between him and the next)
            q = np.vstack([ab([((-.1, .315), (.10, .305), (.24, .262), (.40, .205), (.62, .180), (.9, .175)), ((-.1, .215), (.14, .185), (.36, .176), (.54, .120), (.72, .080), (.9, .072))][i], 10), [(.9, -.1), (-.1, -.1)]])
            T.forma(q, (('#dba07a', '#b06a50'), ('#e6ae7c', '#b86c48'))[i] + ((.3, .30 - i * .1), (.4, .08 - i * .06)), z + .0085, .006, .03, linha=(LN, TINTA), tom=0); T.mancha(caixa(-1, -1, 2, 2), '#f0c4ac', .16 - .07 * i)
    q = np.vstack([ab([(-.1, .085), (.10, .078), (.30, .052), (.52, .034), (.74, .030), (.9, .036)], 10), [(.9, -.1), (-.1, -.1)]]); T.forma(q, ('#f4c58a', '#c87c4c', (.4, .08), (.4, -.02)), .036, .006, .03, linha=(LN, TINTA), tom=0)
    with T.dentro(q): [T.linha(ab([(-.05, .070 - i * .024), (.12, .062 - i * .022), (.32, .038 - i * .020), (.54, .020 - i * .018), (.85, .022 - i * .012)], 8), [.0008, .0024, .0014, .0008], ('#fbe0b0', '#9a5434')[i % 2], .5) for i in range(3)]
    return acaba(T)


FAZ = dict(ra=ra, horus=horus, osiris=osiris, seth=seth, isis=isis, thoth=thoth, sekhmet=sekhmet, sobek=sobek, medjay=medjay, escriba=escriba)
if __name__ == '__main__':
    if '--cor' in sys.argv: cor_so('egipcio', FAZ, [a for a in sys.argv[1:] if not a.startswith('--')] or list(FAZ))
    else: banca('egipcio', FAZ)
