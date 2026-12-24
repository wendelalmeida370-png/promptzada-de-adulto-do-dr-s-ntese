# grego_a: the potter's kit of the Greek tablets — bodies in any pose, heads with character, hands that hold, pleated cloth, borders —
# and the first ten pictures: zeus poseidon hades hermes atena apolo ares perseu aquiles odisseu.
#   A figure is drawn looking to the RIGHT, in heads (1 = chin to crown), by a Mao: M = Mao(T.em(x, y, k), NEGRA). NEGRA: black glaze on clay, the lines
#   incised down to the clay. RUBRA: figures of clay on the black glaze, the lines painted. The same drawing serves both: only the colours turn round.
#   M.f(shape, colour, z) a part, its edge drawn in the manner's line · M.r(points, w) a line · perna, braco, mao, rosto, pano, elmo … draw the rest.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from carta import *

BARRO, BARRO2, VERNIZ, BRANCO, VINHO, VINHO2 = '#dd7f3c', '#a94f22', '#15110f', '#f1e4c8', '#7e2230', '#a63a3a'
NEGRA = dict(pele='#17120f', risco='#e8904c', cabelo='#17120f', cab_risco='#e8904c', pano='#1d1512', pano2=VINHO, musc='#c9743a', branco=BRANCO, vinho=VINHO)
RUBRA = dict(pele='#df8743', risco='#17110e', cabelo='#1b1411', cab_risco='#d58343', pano='#df8743', pano2='#c4682e', musc='#9a4d20', branco=BRANCO, vinho=VINHO2)
LN = .0021                                                            # (a line of the needle, in metres of the sheet: 1.7 pixels)
N2 = lambda a: np.array(a, float)


def _uni(v): v = N2(v); return v / max(hypot(*v), 1e-9)


def _asp(cor):
    """How each earth takes the light: the glaze shines, the clay and the added colours are matt."""
    c = cor if isinstance(cor, str) else cor[0]; k = float(hexa(c).max()); return .20 if k < .17 else .46 if k < .55 else .74


class Mao:
    """A place on the sheet and the manner it is drawn in. ln: how thick its line is, in lines."""
    def __init__(self, L, est=NEGRA, ln=1., z=0.): self.L, self.e, self.ln, self.z = L, est, ln, z; self.w = LN * ln / L.k

    def em(self, x, y, k=1., g=0., vira=False, z=0., est=None, ln=None):
        return Mao(self.L.em(x, y, k, g, vira), est or self.e, ln or self.ln, self.z + z)

    def f(self, a, cor=None, z=0., red=.0042, omb=.016, ln=1., lc=None, asp=None, metal=False, cava=.6):
        cor = cor or self.e['pele']; li = (self.w * ln, lc or self.e['risco']) if ln else None
        if metal: self.L.ouro(a, self.z + z, red, omb, li, cava=cava)
        else: self.L.forma(a, cor, self.z + z, red, omb, li, asp=_asp(cor) if asp is None else asp, cava=cava)
        return a

    def r(self, pts, w=1., cor=None, cava=.45, n=7, reta=False, alfa=1.):
        """A line of the needle through some points; w: one width or several along it."""
        P = N2(pts) if reta else ab(pts, n); w = N2(w) * self.w; self.L.linha(P, list(w) if np.ndim(w) else [w * .55, w, w, w * .4], cor or self.e['risco'], cava, alfa=alfa)

    def m(self, a, cor, alfa=1.): self.L.mancha(a, cor, alfa)
    def dentro(self, a): return self.L.dentro(a)
    def ponto(self, x, y, r=1.4, cor=None): self.L.mancha(bola(x, y, r * self.w, n=10), cor or self.e['risco'])


# ------------------------------ the ground ------------------------------
def fundo(seed=1, claro='#e38a45', escuro='#b9602b', foco=(.42, .50), raio=.70, negro=False):
    """The wall of the vase: clay warmed by the fire where the eye should go — or the black glaze, browner where it ran thin."""
    if negro: claro, escuro = ('#2a1c15', '#0f0c0b') if claro == '#e38a45' else (claro, escuro)
    T = nova(escuro, seed, asp=.20 if negro else .74); T.mancha(caixa(-1, -1, 2, 2), (claro, escuro, foco, raio)); r = np.random.default_rng(seed)
    for _ in range(26):                                               # (the brush that laid it, the wheel that turned under it)
        y = r.uniform(-.02, .92); x = r.uniform(-.2, .5); c = r.uniform(.25, .7); a = r.uniform(-.012, .012)
        T.linha([(x, y), (x + c / 2, y + a), (x + c, y)], [.001, r.uniform(.006, .022), .001], mix(claro, escuro, r.uniform(0, 1)), alfa=.16)
    for _ in range(40): T.mancha(bola(r.uniform(0, .8), r.uniform(0, .9), r.uniform(.0008, .0022), n=7), mix(escuro, '#000000', .35), .35)
    return T


def lisa(F, macio=.0060):
    """The chisel's facets taken off: the swell of each form smoothed where no edge and no line runs."""
    i = F.ids; b = np.zeros(i.shape, bool); b[:, 1:] |= i[:, 1:] != i[:, :-1]; b[1:] |= i[1:] != i[:-1]
    d = nd.distance_transform_edt(~b, sampling=(1 / F.py, 1 / F.px)).astype(np.float32); t = np.clip((d - macio * 1.1) / (macio * 1.6), 0, 1) * (i > 0)
    t = t * t * (3 - 2 * t); F.z = F.z * (1 - t) + borra(F.z, macio * F.px, False, False) * t; return F


def fecha(T, seed=1, vario=.07, corte=.0012, mao=.0002, **k):
    """The sheet off the wheel, as every hand of this workshop closes it: smooth, glossy, hardly worn."""
    q = dict(dict(anos=.22, alma='#6a3018', sujo=.03), **k); F = lisa(T.folha(vario=vario, mao=mao, corte=corte)); a = q.pop('anos')
    tempo(F, .10 * a, 0., q.pop('sujo') * a, q.pop('alma'), .40 * a, .10); return acaba(F, anos=0, **q)   # (no chip anywhere: it always fell on a face)


# ------------------------------ bones ------------------------------
def dobra(A, B, a, b, lado=1):
    """The joint between A and B when the two bones are a and b long; lado: which side of the way it goes. → the joint, and B as it can be reached."""
    A, B = N2(A), N2(B); d = B - A; l = min(hypot(*d), (a + b) * .995); u = _uni(d); s = (l * l + a * a - b * b) / (2 * l); h = max(0., a * a - s * s) ** .5
    return A + u * s + N2([-u[1], u[0]]) * h * lado, A + u * l


def _lado(A, B, t, f): u = _uni(N2(B) - A); return N2(A) + (N2(B) - A) * t + N2([-u[1], u[0]]) * f


def _bis(A, B, C):
    """The way out of a bend: the mean of the two bones' left sides."""
    u, v = _uni(N2(B) - A), _uni(N2(C) - B); return _uni(N2([-u[1], u[0]]) + N2([-v[1], v[0]]))


def perna(M, H, K, A, pe=0., z=.006, cor=None, k=1., nu=True, calca=None, greva=None, som=False):
    """A leg from the hip H by the knee K to the ankle A, the foot turned by pe (0: flat, looking right). nu: the muscles are drawn.
    calca: a boot's or sandal's colour; greva: a greave's colour."""
    H, K, A = N2(H), N2(K), N2(A); s = _lado; bi = _bis(H, K, A); u, v = _uni(K - H), _uni(A - K); dob = float(u @ v)
    fr = [s(H, K, -.10, .40 * k), s(H, K, .22, .48 * k), s(H, K, .55, .43 * k), s(H, K, .84, .31 * k), K + bi * .30 * k,
          s(K, A, .16, .235 * k), s(K, A, .42, .235 * k), s(K, A, .74, .155 * k), s(K, A, 1.0, .125 * k)]
    cava = [K - bi * (.20 if dob > .3 else .10) * k]
    tr = [s(K, A, 1.0, -.14 * k), s(K, A, .80, -.155 * k), s(K, A, .55, -.29 * k), s(K, A, .32, -.375 * k), s(K, A, .14, -.31 * k)] + cava + \
         [s(H, K, .80, -.28 * k), s(H, K, .50, -.43 * k), s(H, K, .16, -.50 * k), s(H, K, -.08, -.44 * k)]
    F = M.em(A[0], A[1], k, pe); pp = [(-.15, .14), (-.21, -.02), (-.29, -.18), (-.25, -.31), (-.05, -.33), (.20, -.27), (.52, -.325), (.80, -.335),
                                       (.93, -.29), (.88, -.20), (.66, -.13), (.40, .00), (.17, .16)]
    pe_ = cv(pp, 7); c = cor or (mix(M.e['pele'], '#000000', .22) if som else M.e['pele']); f = une(cv(fr + tr, 7), _de(M, F, pe_))
    M.f(f, c, z, .010, .030)
    if nu:
        q = bi * k; M.r([K + q * .16 + u * -.20, K + q * .02 + u * -.10, K + q * .04 + v * .12, K + q * .15 + v * .22], [.4, 1, 1, .4])
        M.r([K + q * .22 - u * .30, K + q * .26 - u * .16, K + q * .20 - u * .06], .8)
        M.r([s(H, K, .30, .24 * k), s(H, K, .60, .20 * k), s(H, K, .80, .06 * k)], [.4, 1.1, .4])
        M.r([s(H, K, .24, -.16 * k), s(H, K, .55, -.17 * k), s(H, K, .88, -.10 * k)], [.4, 1.1, .4])
        M.r([s(K, A, .16, -.12 * k), s(K, A, .40, -.13 * k), s(K, A, .60, -.06 * k), s(K, A, .84, -.02 * k)], [.4, 1.1, 1, .3])
        M.r([s(K, A, .14, .13 * k), s(K, A, .5, .12 * k), s(K, A, .85, .04 * k)], [.4, .9, .3])
        F.r([(-.02, .10), (.05, .02), (.01, -.06), (-.06, -.03)], .8)
    F.r([(.70, -.155), (.76, -.235), (.93, -.245)], .8); F.r([(-.26, -.26), (.10, -.245), (.50, -.275)], .6)
    if greva:
        g = [s(K, A, -.10, .20 * k), K + bi * .33 * k, s(K, A, .16, .265 * k), s(K, A, .42, .265 * k), s(K, A, .74, .185 * k), s(K, A, .93, .16 * k), s(K, A, .95, -.05 * k),
             s(K, A, .80, -.165 * k), s(K, A, .55, -.27 * k), s(K, A, .32, -.33 * k), s(K, A, .16, -.18 * k), s(K, A, .04, -.10 * k)]
        M.f(cv(g, 7), greva, z + .003, .008, .024, metal=greva == 'ouro'); lc = M.e['risco'] if greva != 'ouro' else '#5a3410'
        M.r([s(K, A, .06, .12 * k), s(K, A, .30, .10 * k), s(K, A, .52, .13 * k), s(K, A, .40, -.02 * k), s(K, A, .30, .02 * k)], 1., lc)
        M.r([s(K, A, .20, -.12 * k), s(K, A, .42, -.14 * k), s(K, A, .72, -.06 * k), s(K, A, .90, .02 * k)], [.4, 1.2, .4], lc)
    if calca:
        for a, b in (((-.20, .02), (.24, .11)), ((-.25, -.12), (.40, -.02))): F.r([a, ((a[0] + b[0]) / 2, a[1] - .02), b], 2.6, calca, .3)
        F.f(cv([(-.31, -.27), (-.27, -.36), (.50, -.375), (.95, -.365), (.95, -.31), (.52, -.32), (.2, -.27), (-.1, -.31)], 5), calca, z + .003, .002, .006)
    return F


def _de(M, F, pts):
    """Points of F's place as M's place has them (both of one sheet)."""
    P = F.L.p(pts); a, b = M.L, None; d = P - N2([a.x, a.y]); c, s = cos(-a.g), sin(-a.g); X = (d[:, 0] * c - d[:, 1] * s) / a.k; Y = (d[:, 0] * s + d[:, 1] * c) / a.k
    return np.stack([-X if a.v else X, Y], 1)


def braco(M, S, E, W, z=.016, cor=None, k=1., nu=True, dobra_=None):
    """An arm from the shoulder S by the elbow E to the wrist W: the shoulder's cap, the two muscles, the forearm that thins."""
    S, E, W = N2(S), N2(E), N2(W); s = _lado; u, v = _uni(E - S), _uni(W - E); c = u[0] * v[1] - u[1] * v[0]; l = dobra_ or (1 if c >= 0 else -1); bi = _bis(S, E, W) * l
    den = [s(S, E, -.16, .20 * l * k), s(S, E, .22, .265 * l * k), s(S, E, .55, .255 * l * k), s(S, E, .86, .175 * l * k)] + ([E + bi * .13 * k] if u @ v > -.2 else []) + \
          [s(E, W, .16, .20 * l * k), s(E, W, .38, .215 * l * k), s(E, W, .72, .135 * l * k), s(E, W, 1.02, .105 * l * k)]
    fo = [s(E, W, 1.02, -.105 * l * k), s(E, W, .72, -.13 * l * k), s(E, W, .34, -.205 * l * k), s(E, W, .10, -.20 * l * k), E - bi * .20 * k, s(S, E, .84, -.20 * l * k),
          s(S, E, .50, -.265 * l * k), s(S, E, .14, -.315 * l * k), s(S, E, -.14, -.25 * l * k), S - u * .30 * k]
    M.f(cv(den + fo, 7), cor or M.e['pele'], z, .010, .028)
    if nu:
        M.r([s(S, E, -.02, -.02 * l * k), s(S, E, .26, .03 * l * k), s(S, E, .42, -.06 * l * k), s(S, E, .30, -.17 * l * k)], [.3, 1, 1, .3])
        if u @ v > -.2:
            M.r([s(S, E, .46, .02 * l * k), s(S, E, .70, .05 * l * k), s(S, E, .92, .02 * l * k)], [.3, 1, .4])
            M.r([E - bi * .09 * k - u * .10, E - bi * .05 * k, E - bi * .08 * k + v * .10], .8)
        M.r([s(E, W, .10, .05 * l * k), s(E, W, .42, .07 * l * k), s(E, W, .80, .02 * l * k)], [.4, 1, .3])
    return atan2(v[1], v[0])


def _dedo(H, q, raiz, a, comp, dobras=(-.16, -.22), larg=.122, cor=None, z=.0, junta=True):
    """A finger from its knuckle: three bones, the bend at each joint told, thick at the root, round at the end. q: the hand's own side (its mirror)."""
    P = [N2(raiz)]; an = a; l = N2([.44, .32, .24]) * comp
    for i in range(3): P.append(P[-1] + N2([cos(an), sin(an)]) * l[i]); an += dobras[i] if i < 2 else 0
    C = ab(P, 7); H.f(mo.fita(N2(q(C)), [larg * .94, larg * 1.02, larg * .96, larg * 1.0, larg * .90, larg * .84, larg * .66]), cor, z, .008, .014, .85)
    if junta:
        for i in (1, 2):
            u = _uni(P[i + 1] - P[i - 1]); n = N2([-u[1], u[0]]) * larg; H.r(q([P[i] - n * .20 + u * .006, P[i] + n * .02 + u * .016, P[i] + n * .24 + u * .006]), .55)
    return P


def mao(M, W, a, tipo='punho', z=.022, cor=None, k=1., vira=False):
    """A hand from the wrist W, the forearm coming at the angle a; the thumb is on the left of the way it goes (vira: on the right).
    punho: closed on a shaft that runs across it · aberta: the fingers together, the thumb apart · leve: held out, palm up · dedos: spread, each finger bent ·
    agarra: laid over a thing, the fingers going round it · dedilha: thumb and forefinger at a string · palma: bent back at the wrist, flat under a weight."""
    H = M.em(W[0], W[1], k * 1.08, a); s = -1 if vira else 1; q = lambda p: [(x, y * s) for x, y in p]; c = cor or M.e['pele']
    if tipo == 'punho':
        H.f(cv(q([(-.07, .11), (.08, .22), (.30, .27), (.44, .22), (.47, 0), (.44, -.22), (.28, -.28), (.08, -.22), (-.07, -.11)]), 6), c, z, .006, .02)
        for i in range(4):
            y = -.205 + i * .128; r = .070; x1 = .485 + (.015 if i == 2 else 0) - (.03 if i == 0 else 0)
            H.f(mo.fita(N2(q([(.17, y - .012), (.30, y + .008), (x1 - .06, y)])), [2 * r * .86, 2 * r, 2 * r * .95]), c, z + .003, .007, .010)
        H.f(mo.fita(ab(q([(.02, .13), (.17, .185), (.30, .10), (.33, .02)]), 6), [.15, .155, .135, .115]), c, z + .006, .007, .012)
        H.r(q([(.300, .02), (.335, .03), (.345, .07)]), .6); return H
    T = dict(  # (the thumb's line and its widths · the palm · each finger: where its knuckle is, its angle, its length, its two bends)
        aberta=([(.05, .08), (.17, .23), (.31, .33), (.43, .37)], [(.42, -.165, -.10, .31), (.45, -.056, -.04, .38), (.45, .054, .02, .39), (.42, .160, .07, .35)], (-.05, -.09)),
        leve=([(.05, .08), (.17, .23), (.31, .30), (.43, .30)], [(.42, -.165, -.06, .30), (.45, -.056, .0, .37), (.45, .054, .05, .39), (.42, .160, .12, .34)], (.20, .24)),
        dedos=([(.05, .06), (.14, .24), (.20, .38), (.30, .47)], [(.40, -.165, -.42, .32), (.45, -.056, -.10, .40), (.45, .054, .14, .41), (.41, .160, .42, .36)], (-.16, -.22)),
        agarra=([(.05, .08), (.16, .23), (.29, .30), (.41, .27)], [(.40, -.170, -.24, .27), (.44, -.058, -.12, .32), (.44, .058, .0, .32), (.40, .165, .10, .28)], (-.42, -.55)),
        dedilha=([(.05, .08), (.18, .23), (.36, .26), (.60, .215)], [(.38, -.170, -.60, .27), (.43, -.060, -.38, .32), (.44, .052, -.12, .35), (.42, .150, .52, .35)], (-.45, -.55)),
        palma=([(.04, .06), (.16, .22), (.30, .28), (.42, .28)], [(.42, -.165, -.03, .31), (.45, -.056, .0, .37), (.45, .054, .02, .38), (.42, .160, .05, .34)], (.06, .08)))[tipo]
    H.f(mo.fita(ab(q(T[0]), 6), [.19, .175, .150, .135, .095]), c, z - .001, .007, .014, .85)
    H.f(cv(q([(-.08, .115), (.06, .165), (.22, .225), (.44, .222), (.49, .10), (.49, -.12), (.43, -.228), (.24, -.225), (.08, -.165), (-.08, -.115)]), 6), c, z, .008, .030, .85)
    for i, (x, y, an, l) in enumerate(T[1]):
        f = 1. if tipo != 'dedilha' or i != 3 else .75; _dedo(H, q, (x, y), an, l, [d * f for d in T[2]], .118 if i else .104, c, z + .0012 + .0008 * i, tipo in ('agarra', 'dedos', 'dedilha'))
    if tipo in ('agarra', 'dedos'): [H.r(q([(.34, y - .012), (.24, y * .8), (.16, y * .62)]), [.3, .7, .2]) for y in (-.11, .0, .11)]
    else: H.r(q([(.10, .10), (.23, .06), (.29, -.04), (.27, -.13)]), [.3, .8, .7, .2])
    return H


def pega(M, S, G, haste, lado=1, a=1.28, b=1.08, z=.016, cor=None, k=1., inv=False, vira=False, nu=True):
    """An arm that holds a shaft at G (the shaft runs at the angle haste): the wrist, then the elbow, are found. → elbow, wrist, the hand's angle."""
    S, G = N2(S), N2(G); n = N2([sin(haste), -cos(haste)]); n = n if (G - S) @ n >= 0 else -n; n = -n if inv else n; h = atan2(n[1], n[0]); W = G - n * .27 * k * 1.08
    E, W = dobra(S, W, a * k, b * k, lado); braco(M, S, E, W, z, cor, k, nu); u = N2([cos(haste), sin(haste)])
    mao(M, W, h, 'punho', z + .004, cor, k, (n[0] * u[1] - n[1] * u[0] < 0) ^ vira); return E, W, h


# ------------------------------ the head ------------------------------
FACE = [(.10, .94), (.27, .90), (.350, .79), (.385, .685), (.425, .60), (.482, .505), (.500, .455), (.470, .420), (.415, .405), (.428, .375), (.462, .345), (.452, .312),
        (.418, .295), (.446, .268), (.440, .232), (.400, .205), (.412, .150), (.405, .075), (.340, .012), (.235, -.005), (.10, .045), (-.02, .13), (-.09, .28)]


def _cacho(H, P, larg, cor, z, ondas=0, rc=None, ln=.8):
    """A lock of hair along a line, its own strands in it."""
    P = ab(P, 8); H.f(mo.fita(P, larg, (1, 1)), cor, z, .006, .012, ln=ln, lc=rc)
    for o in ((-.22, .22) if ondas == 0 else (0,)):
        d = np.gradient(P, axis=0); d /= np.maximum(np.hypot(*d.T)[:, None], 1e-9); W = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(larg)), larg)
        H.r((P + np.stack([-d[:, 1], d[:, 0]], 1) * (W * o)[:, None])[2:-3], .55, rc, reta=True)


def olho(H, x=.235, y=.575, k=1., olha=0., cor=BRANCO, iris='#1a120e', aro=None, abaixo=0., brava=False):
    """The eye of the vases, half from the front in a face from the side: long, its inner corner drawn down, the round of it touching the upper lid."""
    e = H.em(x, y, k); ln = H.e['risco']; esc = '#17100d'; al = cv([(-.150, -.014), (-.075, .044), (.02, .060), (.095, .022), (.155, -.034), (.07, -.056), (-.05, -.052)], 7)
    e.f(al, cor, .0385, .004, .02, 1., ln); r = .064
    with e.dentro(al):
        cx, cy = .026 + olha, .010 - abaixo; e.m(bola(cx, cy, r), iris); aro and e.r(bola(cx, cy, r * .70, n=18), .7, aro, 0, reta=True)
        e.m(bola(cx + .014, cy + .020, r * .22), '#fff3dc')
    if ln != esc: e.r([(-.20, -.012), (-.09, .064), (.03, .086), (.12, .040), (.180, -.040)], [.5, 1.3, 1.4, .8], ln)
    else: e.r([(-.22, -.022), (-.085, .052), (.025, .070), (.110, .030), (.168, -.038)], [.6, 2.4, 2.6, 1.2], ln)
    b = [(-.20, .115), (-.08, .185), (.05, .180), (.155, .110)] if not brava else [(-.21, .190), (-.08, .200), (.05, .140), (.150, .060)]
    e.r(b, [.6, 2.0, 2.0, .7], ln)


def rosto(M, x, y, k=1., g=0., vira=False, z=.026, cabelo='longo', barba='', fita=None, pele=None, cor_cab=None, olha=0., brava=False, boca=0., cor_barba=None, nariz=0.,
          idade=0., brinco=None, orelha=True, aro=None, chapado=False, pesc=None, grosso=.27, riso=0.):
    """A head from the side, looking right, one head high, its chin at y = 0 and its ear near x = 0. → the Mao of the head (its measures).
    cabelo: longo (locks on the nape) curto (small curls) coque nenhum · barba: '' ponta (jutting) longa curta. pesc: where the neck is set between the shoulders."""
    H = M.em(x, y, k, g, vira, z); e = H.e; p = pele or e['pele']; cc = cor_cab or e['cabelo']; rc = e['cab_risco']; cb = cor_barba or cc; dn = nariz * .03
    if pesc is not None: pescoco(M, H, pesc, grosso * k, p, z - .004)
    F = [(a + (dn if .40 < b < .62 and a > .41 else 0), b) for a, b in FACE] + [(-.14, .50), (-.10, .78), (0, .90)]; H.f(cv(F, 5), p, .0, .012, .05)
    H.r([(.420, .392), (.392, .408), (.392, .442), (.412, .462)], .9); a = boca * .02                      # (the wing of the nose, the lips)
    if boca > 0: H.f(cv([(.455, .322), (.34, .318), (.30, .295), (.35, .262), (.448, .272)], 5), '#5a1a1c', .001, .002, .01, .8)
    else:
        H.r([(.432, .306), (.360, .299 - .006 * riso), (.312 - .02 * riso, .288 + a + .042 * riso)], [1.3, 1.3, .6])
        riso and H.r([(.275, .41), (.245, .345), (.262, .285)], [.3, .8, .3])
    if idade: H.r([(.375, .425), (.330, .375), (.310, .32)], [.4, .9, .3]); H.r([(.12, .50), (.20, .478), (.29, .492)], .6); H.r([(.27, .80), (.32, .775), (.345, .785)], .6)
    olho(H, olha=olha, brava=brava, aro=aro)
    if barba:
        pt = {'ponta': [(.505, .02), (.53, -.16), (.40, -.22), (.17, -.16)], 'longa': [(.47, -.02), (.47, -.26), (.36, -.52), (.20, -.42), (.06, -.20)],
            'curta': [(.445, .06), (.41, -.055), (.28, -.085), (.12, -.03)]}[barba]
        B = [(-.10, .56), (-.03, .50), (.03, .40), (.12, .335), (.22, .345), (.30, .372), (.40, .392), (.445, .372), (.435, .345), (.36, .335), (.315, .305), (.33, .255),
            (.385, .225), (.430, .200), (.460, .150)] + pt + [(-.02, .02), (-.12, .20)]
        H.f(cv(B, 6), cb, .004, .008, .03, lc=rc); tip = N2(pt[1 if barba != 'longa' else 2])
        for i in range(9):                                            # (its strands: from the cheek to the point)
            t = i / 8; o = N2([(-.055), .44]) * (1 - t) + N2([.40, .205]) * t; o = o + N2([0, -.075 * sin(pi * t)])
            f = tip * (.55 + .35 * t) + N2([-.02, .0]) * (1 - t) + N2([(-.10 + .10 * t), .10 * (1 - t) + .02]); m = (o + f) / 2 + N2([-.03, -.02])
            H.r([o, m + N2([.018, 0]), m * .4 + f * .6 - N2([.014, 0]), f], [.5, .95, .8, .3], rc)
        H.r([(.425, .372), (.36, .378), (.28, .345), (.235, .29)], [1.1, 1.3, 1., .4], rc)
    if cabelo and cabelo != 'nenhum':
        fr = [(.335, .845), (.300, .735), (.215, .715), (.130, .690), (.060, .640), (.035, .54), (-.02, .50)]
        top = [(.27, .955), (.12, 1.045), (-.08, 1.055), (-.27, .975), (-.41, .80), (-.455, .60), (-.40, .42)]
        nuca = {'longo': [(-.30, .28), (-.16, .26)], 'curto': [(-.33, .27), (-.20, .20), (-.10, .28)], 'coque': [(-.31, .36), (-.16, .34)]}[cabelo]
        if cabelo == 'longo':
            for i, (x0, dx) in enumerate(((-.36, -.28), (-.29, -.17), (-.21, -.09), (-.13, -.02))):
                _cacho(H, [(x0, .52), (x0 + dx * .35 - .03, .26), (x0 + dx * .55 + .03, .02), (x0 + dx * .85 - .02, -.22), (x0 + dx, -.44 + .05 * i)], [.13, .135, .12, .10, .03],
                    cc, .003 + .002 * i, 1, rc)
        if cabelo == 'coque':
            H.f(cv([(-.38, .80), (-.56, .86), (-.70, .76), (-.70, .60), (-.56, .52), (-.38, .56)], 6), cc, .001, .010, .03, lc=rc)
            [H.r([(-.40, .78 - i * .06), (-.55, .80 - i * .07), (-.68, .70 - i * .03)], .7, rc) for i in range(4)]
        H.f(cv(fr[::-1] + top[:0] + [(.31, .90)] + top + nuca, 6), cc, .006, .010, .04, lc=rc)
        if not chapado:
            if cabelo == 'curto':
                r = np.random.default_rng(3)
                with H.dentro(cv(fr[::-1] + [(.31, .90)] + top + nuca, 6)):
                    for i in range(8):
                        for j in range(9): X, Y = -.42 + j * .095 + (i % 2) * .047, .28 + i * .103; H.r(mo.espiral(X, Y, .046, .008, r.uniform(0, 6), 1.2, 14), .62, rc, reta=True)
            else:
                for i in range(7):                                    # (combed from the crown down to the band)
                    t = i / 6; H.r([(-.05 - .03 * t, 1.03 - .02 * t), (.16 - .30 * t, .98 - .02 * t), (.30 - .66 * t, .87 - .12 * t ** 2)], [.4, .8, .7], rc)
            if cabelo != 'curto':
                for i in range(6):
                    t = i / 5; q = N2([.31 - .31 * t, .775 - .16 * t - .04 * sin(pi * t)]); H.r(mo.espiral(q[0], q[1], .044, .010, 2.2, 1.35, 16), .75, rc, reta=True)
                for i in range(4): t = i / 3; H.r([(-.06 - .10 * t, .66), (-.10 - .09 * t, .52), (-.10 - .07 * t, .36)], [.4, .8, .5], rc)
    if orelha:
        H.f(cv([(-.035, .60), (.035, .625), (.060, .56), (.035, .47), (.0, .425), (-.035, .47)], 6), p, .009, .006, .02)
        H.r([(-.012, .575), (.030, .582), (.022, .52), (-.002, .50)], .7)
    if brinco: H.f(bola(.005, .375, .035, .045), brinco, .010, .006, .01, metal=brinco == 'ouro')
    if fita:
        H.f(mo.fita(ab([(.355, .800), (.18, .828), (-.06, .805), (-.28, .735), (-.452, .640)], 8), .070, (0, 0)), None if fita == 'ouro' else fita, .009, .004, .01,
            metal=fita == 'ouro')
    return H


def pescoco(M, H, base, larg=.27, cor=None, z=.020):
    """The neck, from inside the head H down to the base between the shoulders, where it widens."""
    c = _de(M, H, [(.02, .30)])[0]; b = N2(base); d = _uni(c - b); n = N2([d[1], -d[0]]); l = hypot(*(c - b)); q = lambda t, w: b + d * l * t + n * w * larg
    M.f(cv([q(-.10, 1.9), q(.18, 1.15), q(.55, .95), q(1., 1.0), q(1.1, 0), q(1., -1.0), q(.55, -.98), q(.18, -1.2), q(-.10, -1.9), q(-.25, 0)], 6), cor or M.e['pele'], z, .010,
        .03)
    M.r([q(.75, -.35), q(.40, .10), q(.10, .45)], [.3, 1.1, .5]); M.r([q(.04, .55), q(-.02, 1.0), q(.02, 1.5)], [.3, 1, .3])


# ------------------------------ cloth ------------------------------
def pano(M, A, B, n=7, cores=None, z=.010, zig=.05, barra=None, cruz=None, fim=None, red=.005, N=22, passo_z=.0016, barriga=0.):
    """A pleated cloth between two edges A and B (each a line of points, from where it hangs to its hem): n pleats, their hem a zigzag of folds.
    cores: the colours of the pleats, in turn; barra: the colour of its border; cruz: of the little crosses strewn on it; fim(s) → how long each part is (1: whole)."""
    re = lambda P: (lambda Q: np.stack([np.interp(np.linspace(0, 1, N), np.linspace(0, 1, len(Q)), Q[:, i]) for i in (0, 1)], 1))(ab(P, 10)); A, B = re(A), re(B)
    cores = cores or [M.e['pano'], M.e['pano2']]
    comp = np.hypot(*(A[-1] - A[0])) * .5 + np.hypot(*(B[-1] - B[0])) * .5; fim = fim or (lambda s: 1.); d = np.gradient(A * .5 + B * .5, axis=0)
    def P(s, t):
        t = np.clip(t, 0, 1.2); i = np.linspace(0, 1, N)
        C = A * (1 - s) + B * s + np.stack([-d[:, 1], d[:, 0]], 1) * (barriga * sin(pi * s) * N * np.sin(i * pi * .9))[:, None] / 10
        return np.stack([np.interp(t, i, C[:, j]) + (0 if np.ndim(t) else max(t - 1, 0) * (C[-1, j] - C[-3, j]) * (N - 1) / 2) for j in (0, 1)], -1)
    zg = zig / max(comp, 1e-6); E = [fim(j / n) - (zg if j % 2 else 0.) for j in range(n + 1)]
    for j in range(n):
        s0, s1 = j / n, (j + 1) / n; t0, t1 = np.linspace(0, E[j], N), np.linspace(0, E[j + 1], N); f = np.vstack([P(s0, t0), P(s1, t1)[::-1]]); c = cores[j % len(cores)]
        larg = np.hypot(*(P(s1, .7) - P(s0, .7))) * M.L.k
        M.f(f, c, z + (passo_z if j % 2 == 0 else 0), red, max(.004, larg * .5), .9)
        with M.dentro(f):
            if barra:
                for a, b in ((.030, 5.0), (.085, 1.6)):
                    q = [P(s0 - .02, E[j] - a * .9 / max(comp, .5)), P(s1 + .02, E[j + 1] - a * .9 / max(comp, .5))]; M.r(q, [b, b], barra, .2, reta=True)
            if cruz and j % 2 == 0:
                m = max(1, int(comp / .26))
                for i in range(m):
                    q = P((s0 + s1) / 2, (i + .6) / m * (E[j] - .15 / max(comp, .5))); r = .030; [M.r([q - a, q + a], .75, cruz, .2, reta=True) for a in (N2([r, 0]), N2([0, r]))]


def ao_longo(P, S):
    """Points told as (how far along a line, how far to its left) → where they are."""
    P = N2(P); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); d = np.gradient(P, axis=0); d /= np.maximum(np.hypot(*d.T)[:, None], 1e-9); S = N2(S)
    i = lambda q: np.interp(S[:, 0], s, q)
    return np.stack([i(P[:, 0]) - i(d[:, 1]) * S[:, 1], i(P[:, 1]) + i(d[:, 0]) * S[:, 1]], 1)


def bordado(M, P, tipo='zig', h=.08, cor=None, w=.9, passo=None):
    """A border along a line: zig (the saw) pontos chave (the key) onda (the running wave) linguas (tongues) risco (two lines)."""
    P = N2(P) if len(P) > 12 else ab(P, 10); L_ = float(np.hypot(*np.diff(P, axis=0).T).sum()); passo = passo or h * 1.3; n = max(1, int(round(L_ / passo))); u = L_ / n
    if tipo == 'zig': M.r(ao_longo(P, [(i * u / 2, h * (i % 2)) for i in range(2 * n + 1)]), [w, w], cor, .3, reta=True)
    elif tipo == 'pontos': [M.ponto(*ao_longo(P, [((i + .5) * u, h / 2)])[0], w * 1.6, cor) for i in range(n)]
    elif tipo == 'chave':
        for i in range(n):
            x = i * u; M.r(ao_longo(P, [(x + a * u, b * h) for a, b in ((0, 0), (0, 1), (.78, 1), (.78, .28), (.36, .28), (.36, .62), (.52, .62))] ), [w, w], cor, .3, reta=True)
            M.r(ao_longo(P, [(x, 0), (x + u, 0)]), [w, w], cor, .3, reta=True)
    elif tipo == 'onda':
        for i in range(n):
            x = i * u; e = mo.espiral(x + u * .58, h * .55, h * .42, h * .08, 2.6, -1.25, 18)
            M.r(ao_longo(P, np.vstack([[(x, 0), (x + u * .12, h * .3)], e])), [w, w * 1.3, w * .8], cor, .3, reta=True)
    elif tipo == 'linguas':
        for i in range(n):
            x = (i + .5) * u
            M.m(ao_longo(P, np.vstack([[(x - u * .32, h)], [(x - cos(a) * u * .32, h * .35 - sin(a) * h * .35) for a in np.linspace(0, pi, 7)], [(x + u * .32, h)]])),
                cor or M.e['risco'])
    else: [M.r(ao_longo(P, [(t * L_, y) for t in np.linspace(0, 1, 16)]), [w, w], cor, .3, reta=True) for y in (0, h)]


def cruzes(M, area, box, passo=.24, cor=None, r=.036, tipo='cruz'):
    """Little crosses (or dots, or rings) strewn over an area of cloth."""
    x0, y0, x1, y1 = box
    with M.dentro(area):
        for i in range(int((y1 - y0) / passo) + 1):
            for j in range(int((x1 - x0) / passo) + 1):
                x, y = x0 + (j + .5 * (i % 2)) * passo, y0 + i * passo
                if tipo == 'cruz': [M.r([(x - a, y - b), (x + a, y + b)], .8, cor, .25, reta=True) for a, b in ((r, 0), (0, r))]
                else: M.ponto(x, y, 1.5, cor)
                if tipo == 'anel': M.r(bola(x, y, r * 1.3, n=14), .6, cor, .25, reta=True)


def elmo(M, tipo='corintio', cor=None, rc=None, crista=None, metal=True, so=False, alta=1., marca=None):
    """A helmet in the measures of a head (over a rosto at the same place; so: empty, on its own). corintio: the whole face behind bronze; atico: the face free.
    crista: the colour of its horse-hair."""
    cor = cor or M.e['pele']; li = rc or ('#4a2a10' if metal else M.e['risco'])
    if crista:                                                        # (the crest on its stand, its tail down the back)
        C = ab([(.42, 1.10), (.20, 1.27 * alta), (-.10, 1.33 * alta), (-.42, 1.18 * alta), (-.66, .84), (-.74, .44), (-.78, .02), (-.92, -.34)], 10); n = len(C)
        d = np.gradient(C, axis=0); d /= np.maximum(np.hypot(*d.T)[:, None], 1e-9); N = np.stack([-d[:, 1], d[:, 0]], 1) * -1
        W = np.interp(np.linspace(0, 1, n), [0, .12, .4, .7, 1], [.10, .30, .36, .32, .10])[:, None]
        M.f(np.vstack([C - N * W * .15, (C + N * W)[::-1]]), crista, -.004, .008, .02, lc=li)
        for i in np.linspace(2, n - 4, 34):
            i = int(i); j = min(n - 1, i + 3); M.r([C[i], C[i] * .45 + (C[j] + N[j] * W[j]) * .55, C[j] + N[j] * W[j] * .92], [.8, .8, .4], li if metal else M.e['risco'])
        B = C[:int(n * .72)]; NB, WB = N[:int(n * .72)], W[:int(n * .72)]; f = np.vstack([B - NB * .13, (B + NB * .02)[::-1]]); M.f(f, marca or BRANCO, -.002, .004, .01, lc=li)
        with M.dentro(f): [M.m(mo.fita([B[int(i)] - NB[int(i)] * .15, B[int(i)] + NB[int(i)] * .04], .055, (0, 0)), crista) for i in np.linspace(1, len(B) - 2, 11)]
    if tipo == 'corintio':
        F_ = [(.42, .86), (.455, .74), (.50, .60), (.535, .46), (.50, .425), (.455, .44), (.440, .40), (.475, .30), (.500, .12), (.485, -.10), (.40, -.20), (.24, -.16),
            (.05, -.02), (-.06, .16), (-.22, .10), (-.46, -.02), (-.56, .02), (-.47, .22), (-.47, .60), (-.42, .88), (-.20, 1.10), (.08, 1.14), (.30, 1.05)]
        M.f(cv(F_, 7), cor, .006, .014, .06, lc=li, metal=metal); esc = '#120c0b'
        M.f(cv([(.13, .585), (.20, .655), (.32, .650), (.425, .575), (.40, .50), (.27, .49), (.17, .52)], 6), esc, .008, .001, .01, 1.4, li)
        M.f(cv([(.415, .50), (.455, .42), (.415, .30), (.440, .08), (.400, .06), (.365, .30), (.370, .44)], 5), esc, .008, .001, .01, 1.2, li)
        M.r([(.10, .66), (.20, .745), (.34, .735), (.45, .66)], [.7, 2.4, 2.4, .8], li); M.r([(-.44, .40), (-.20, .36), (-.06, .22), (.03, .06)], [.8, 1.2, .5], li)
        M.r([(-.50, .06), (-.30, .10), (-.10, .24)], [1, 1.2, .8], li); M.r([(.46, -.02), (.38, -.13), (.24, -.10), (.08, .02)], [.6, 1.3, .6], li)
        M.r(mo.espiral(.02, .84, .16, .025, 2.2, 1.6, 30), 1.2, li, reta=True); M.r([(.15, .90), (.28, .93), (.40, .83)], [.6, 1.1, .4], li)
    else:
        F_ = [(.395, .80), (.42, .88), (.33, 1.03), (.10, 1.13), (-.18, 1.09), (-.42, .88), (-.485, .60), (-.47, .34), (-.60, .14), (-.52, .06), (-.30, .16), (-.12, .28),
            (-.06, .46), (.04, .66), (.20, .74)]
        M.f(cv(F_, 7), cor, .010, .014, .06, lc=li, metal=metal); M.r([(-.10, .50), (.02, .74), (.20, .825), (.40, .85)], [.8, 1.6, 1.6, .8], li)
        M.r(mo.espiral(-.16, .76, .17, .025, 2.2, 1.6, 30), 1.2, li, reta=True); M.r([(-.47, .40), (-.30, .30), (-.14, .34)], [.6, 1.2, .6], li)
        M.r([(-.02, .98), (.16, .98), (.30, .92)], [.4, 1., .4], li)


def haste(M, P, Q, larg=.07, cor=None, z=.018, ouro=False, ln=1.):
    """A shaft from P to Q."""
    return M.f(mo.fita(N2([P, Q]), larg), cor or M.e['pele'], z, .005, .008, ln, metal=ouro)


# ------------------------------ what the gods keep by them ------------------------------
def aguia(M, cores=None, abre=1.):
    """An eagle flying to the right, its wings thrown up, a unit from beak to tail, its breast at the origin."""
    e = M.e; c = dict(dict(corpo=e['pele'], cob=e['pele'], rem=e['pele'], ponta='#7a3b1a', cabeca=BRANCO, bico='ouro'), **(cores or {})); ln = (M.w * .75, e['risco'])
    q = dict(rem=[c['rem']], ponta=c['ponta'], cob=[c['cob']], cob2=[c['cabeca']], braco=c['corpo'], fio=e['risco'], raque=e['risco'])
    asa(M.L, (.10, .10), (.34, .52), (.74, .98), (1.5 * abre, .55), (.46, .62, .60), (5, 7), q, M.z - .004, .95, ln, False)
    for i in range(5): pena(M.L, (-.30, -.10), pi + .30 - .16 * i, .46 - .03 * abs(i - 2), .11, c['rem'], M.z + i * .0004, 0., ln, c['ponta'], e['risco'])
    M.f(cv([(.42, .16), (.30, .20), (.05, .16), (-.18, .02), (-.36, -.08), (-.30, -.16), (-.06, -.17), (.18, -.12), (.36, .02)], 7), c['corpo'], .004, .008, .05)
    escamas_em(M.L, cv([(.26, .14), (.05, .13), (-.18, .0), (-.32, -.09), (-.06, -.15), (.18, -.09)], 7), (-.34, -.18, .30, .18), .072, e['risco'], M.w * .6)
    asa(M.L, (.06, .08), (-.10, .56), (-.30, 1.12), (pi - .25, 1.75), (.40, .66, .66), (6, 8), q, M.z + .006, .95, ln)
    M.f(cv([(.30, .02), (.28, .18), (.38, .29), (.50, .30), (.575, .22), (.55, .14), (.44, .08)], 6), c['cabeca'], .012, .006, .02)
    [M.r([(.33 + i * .035, .06 + i * .02), (.37 + i * .03, .13 + i * .015)], .7) for i in range(3)]
    M.f(cv([(.545, .245), (.63, .235), (.675, .17), (.655, .09), (.625, .145), (.545, .145)], 6), c['bico'], .014, .004, .01, metal=c['bico'] == 'ouro')
    M.ponto(.505, .225, 2.4, '#17110e'); M.r([(.45, .26), (.51, .268), (.56, .245)], 1.4)
    for x in (-.02, .10):
        M.f(mo.fita(ab([(x, -.13), (x + .05, -.24), (x + .03, -.32)]), [.09, .06, .035]), c['corpo'], .002, .004, .01)
        [M.r([(x + .03, -.31), (x + .03 + d, -.40), (x + .05 + d * 1.3, -.44)], 2., '#e9b45c', .2) for d in (-.05, .02, .08)]


def cavalo(M, P, k=1., g=0., z=.02, cor=None, crina=None, boca=.6, largo=(.62, .95), freio=None, risco=None, orelha=0., rc=None, olho_=None):
    """The head and the neck of a horse. P: the line of its neck, from between the shoulders up to behind the ears; k: how long its head is; g: how the head is
    carried (0 level, minus: the muzzle down); largo: how wide the neck is, above and at its foot. It looks to the right. → the head's Mao."""
    c = cor or M.e['pele']; cr = crina or M.e['pano2']; P = ab(P, 12); n = len(P); d = np.gradient(P, axis=0); d /= np.maximum(np.hypot(*d.T)[:, None], 1e-9)
    N = np.stack([-d[:, 1], d[:, 0]], 1); t_ = np.linspace(0, 1, n); W = np.linspace(largo[1], largo[0], n) * k * .5 * np.sqrt(np.clip((1.02 - t_) / .20, .02, 1))
    li = rc or M.e['risco']
    H = M.em(P[-1][0], P[-1][1], k, g, z=z)
    for i in range(15):                                               # (the mane, lock by lock, thrown back)
        j = int((n - 3) * (.10 + .90 * i / 14)); q = P[j] + N[j] * W[j] * .86; l = k * (.34 + .08 * (i % 3))
        M.f(mo.fita(ab([q, q + N[j] * l * .55 - d[j] * l * .05, q + N[j] * l * .95 - d[j] * l * .42, q + N[j] * l * 1.05 - d[j] * l * .95], 6), [.13 * k, .15 * k, .10 * k, .01]),
            cr, z - .003 + .0002 * i, .005, .010, .8, li)
    M.f(np.vstack([P + N * W[:, None], (P - N * W[:, None])[::-1]]), c, z, .012, .05, lc=li)
    for a, b, f in ((.35, .96, -.25), (.12, .80, .05), (.05, .55, .42)):
        i0, i1 = int(a * n), int(b * n) - 1; m = (i0 + i1) // 2; M.r([P[i0] + N[i0] * W[i0] * f, P[m] + N[m] * W[m] * (f + .12), P[i1] + N[i1] * W[i1] * f], [.3, 1.1, .4], li)
    H.f(cv([(-.02, .14), (.02 + orelha, .34), (.10 + orelha, .47), (.15, .30), (.14, .16)], 6), c, .001, .005, .014, lc=li)
    b = boca * .10
    O = [(-.10, .06), (.02, .185), (.22, .205), (.45, .145), (.70, .105), (.88, .125), (1.00, .095), (1.055, .01), (1.035, -.07), (.965, -.095), (.86, -.075), (.74, -.085)]
    O += [(.80, -.12 - b * .5), (.93, -.15 - b), (.945, -.215 - b), (.86, -.255 - b), (.72, -.215 - b * .4), (.56, -.21), (.44, -.30), (.28, -.375), (.10, -.36), (-.06, -.22)]
    H.f(cv(O, 6), c, .004, .012, .05, lc=li)
    if boca > .3:
        H.m(cv([(.985, -.095), (.86, -.080), (.74, -.090), (.81, -.12 - b * .4), (.93, -.145 - b)], 5), '#8c2a2a'); H.r([(.90, -.092), (.905, -.125)], 1.8, BRANCO, 0)
        H.r([(.84, -.088), (.845, -.12)], 1.8, BRANCO, 0)
    H.r([(.42, -.27), (.47, -.13), (.40, .02), (.26, .06)], [.4, 1.2, 1, .3], li); H.r([(.52, .06), (.70, .03), (.85, .055)], [.3, 1, .3], li)
    H.r([(.55, -.05), (.68, -.06), (.76, -.07)], [.3, .8, .3], li)
    H.f(cv([(.945, .055), (.985, .06), (.995, .015), (.955, -.005), (.925, .02)], 5), '#3a1512' if risco is None else risco, .006, .002, .006, .9, li)
    E = H.em(.27, .085, .78, -.18); al = cv([(-.12, -.012), (-.05, .055), (.04, .055), (.12, -.02), (.04, -.050), (-.05, -.048)], 6)
    E.f(al, olho_ or BRANCO, .010, .004, .014, 1.1, li)
    with E.dentro(al): E.m(bola(.012, .006, .054), '#17100d'); E.m(bola(.028, .022, .014), '#fff3dc')
    E.r([(-.15, .02), (-.04, .10), (.07, .09), (.15, .02)], [.5, 1.6, 1.4, .5], li)
    for i in range(3):
        H.f(mo.fita(ab([(-.02 + i * .03, .20 - i * .01), (.10 + .04 * i, .25 - i * .02), (.22 + .05 * i, .19 - i * .02)], 6), [.07, .09, .01]), cr, .007 + i * .0006, .004, .01,
            .8, li)
    if freio:
        w = 2.4; H.r([(.13, .20), (.20, -.02), (.18, -.34)], [w, w], freio, 0); H.r([(.67, .11), (.70, -.06), (.69, -.20)], [w, w], freio, 0)
        H.r([(.18, -.20), (.42, -.12), (.70, -.10), (.88, -.10)], [w, w], freio, 0); H.f(bola(.70, -.10, .035), freio, .010, .004, .01, .8, li)
    return H


def pata(M, Q, k=1., z=.016, cor=None, casco='#17110e', rc=None):
    """The foreleg of a horse by its joints: the elbow, the knee, the fetlock, the tip of the hoof."""
    Q = N2(Q); c = cor or M.e['pele']; W = [.34, .26, .17, .185, .125, .115, .15, .13]
    t = [Q[0], Q[0] * .45 + Q[1] * .55, Q[1] * .93 + Q[0] * .07, Q[1] * .93 + Q[2] * .07, Q[1] * .55 + Q[2] * .45, Q[1] * .15 + Q[2] * .85, Q[2], Q[2] * .4 + Q[3] * .6]
    M.f(mo.fita(ab(t, 6), N2(W) * k), c, z, .010, .03, lc=rc); u = _uni(Q[3] - Q[2]); n = N2([-u[1], u[0]]); m = Q[2] * .45 + Q[3] * .55
    M.f([m - n * .075 * k, m + n * .075 * k, Q[3] + n * .125 * k, Q[3] - n * .125 * k], casco, z + .002, .006, .014, lc=rc)
    M.r([t[0] * .6 + t[1] * .4, t[1], t[2]], [.3, 1, .3], rc); M.r([Q[1] - n * .05 * k, Q[1] + n * .07 * k], .8, rc)


def cobra(M, P, larg=.10, cor=None, z=.02, barriga=None, manchas=True, lingua=True, olho_='#e9b757', rc=None, barba=None):
    """A snake along a line, from its tail to its head."""
    P = ab(P, 12); c = cor or M.e['pele']; li = rc or M.e['risco']
    M.f(mo.fita(P, lambda t: larg * (.22 + .78 * min(1, t * 2.6)) * (1 - .22 * max(0, t - .7) / .3)), c, z, .007, .014, .85, li)
    d = _uni(P[-1] - P[-4]); H = M.em(P[-1][0], P[-1][1], larg * 1.9, atan2(d[1], d[0]), z=z)
    if barriga: M.r(P[4:-2] + np.gradient(P, axis=0)[4:-2][:, ::-1] * 0, [1.0, 1.6, 1.0], barriga, .2, reta=True)
    if manchas:
        m = max(3, int(len(P) / 5)); [M.ponto(*P[int(i)], 1.15, li) for i in np.linspace(len(P) * .15, len(P) - 5, m)] if not barriga else None
    if lingua: H.r([(.75, .0), (1.05, .02), (1.32, .14)], [1.2, 1, .6], '#c43a30', 0); H.r([(1.05, .02), (1.30, -.08)], [1, .6], '#c43a30', 0, reta=True)
    if barba: H.f(cv([(.35, -.22), (.40, -.60), (.10, -.28)], 4), barba, .001, .002, .006, .7, li)
    H.f(cv([(-.18, .20), (.10, .34), (.42, .30), (.78, .12), (.80, -.08), (.45, -.26), (.08, -.28), (-.18, -.20)], 6), c, .002, .006, .014, .85, li); H.ponto(.34, .10, 2.5, olho_)
    H.ponto(.36, .10, 1.1, '#17100d'); H.r([(.40, -.10), (.60, -.06), (.79, .0)], .8, li)


def polvo(M, bracos, cor=None, claro=None, z=.02):
    """An octopus from the front, its head a unit high over the origin; bracos: the line of each arm, from the head to the curl."""
    c = cor or M.e['pele']; cl = claro or mix(c, '#ffffff', .4)
    for i, P in enumerate(bracos):
        P = ab(P, 12); w = .30; M.f(mo.fita(P, lambda t: w * (1 - t) ** .8 + .035), c, z - .004 + .0011 * i, .009, .022); d = np.gradient(P, axis=0)
        d /= np.maximum(np.hypot(*d.T)[:, None], 1e-9); e = P[-1] - P[0]; m = P[len(P) // 2] - P[0]; s = 1 if m[0] * e[1] - m[1] * e[0] > 0 else -1
        for t in np.linspace(.12, .93, 15):
            j = int(t * (len(P) - 1)); r = w * (1 - t) ** .8 * .15 + .016; q = P[j] + N2([-d[j][1], d[j][0]]) * s * (w * (1 - t) ** .8 * .5 - r * .4)
            M.m(bola(q[0], q[1], r * 1.25, n=12), cl); M.m(bola(q[0], q[1], r * .5, n=8), M.e['risco'])
    M.f(cv([(-.30, .05), (-.36, .30), (-.50, .62), (-.44, 1.02), (0, 1.22), (.44, 1.02), (.50, .62), (.36, .30), (.30, .05), (0, -.08)], 7), c, z + .006, .018, .07)
    for s in (-1, 1):                                                 # (heavy lids, a pupil that lies down)
        E = M.em(s * .21, .30, 1, .12 * s, s < 0, z=z + .010); al = cv([(-.17, -.01), (-.06, .075), (.08, .07), (.17, -.02), (.06, -.085), (-.07, -.08)], 6)
        E.f(bola(0, .02, .20, .155), c, -.001, .006, .02, .9); E.f(al, '#f4dfae', .002, .004, .012, 1.1)
        with E.dentro(al): E.m(caixa(-.09, -.035, .11, .030), '#17100d'); E.m(bola(.06, .015, .018), '#fff6e0')
        E.r([(-.20, .0), (-.05, .095), (.10, .085), (.20, -.02)], [.8, 2.4, 2.2, .8])
    for x, y, r in ((-.20, .85, .05), (.10, .98, .045), (.24, .74, .055), (-.05, .70, .035), (-.30, .66, .032), (.02, 1.10, .028)): M.r(bola(x, y, r, n=16), .8, None, reta=True)
    return M


def vaga(M, x, y, r, s=1, cor=None, espuma=BRANCO, z=.012, gordo=1., cauda=3.2):
    """A great wave that breaks: its back swells from far behind, its lip rolls up in a spiral of radius r round (x, y). s: which way it breaks."""
    A = mo.bez((-cauda * r, -r * 1.5), (-cauda * r * .55, -r * 1.35), (-r * 1.75, -r * .1), (-r * .66, r * .74), 30); E = mo.espiral(0, 0, r, r * .15, 2.30, -1.55, 70)
    P = np.vstack([A[:-1], E]) * [s, 1] + [x, y]; k = 29 / len(P)
    W = lambda t: r * .62 * gordo * (.35 + .65 * min(1, t / (k * .8))) * (1 if t < k else max(.16, 1 - (t - k) / (1 - k) * .86)); f = mo.fita(P, W)
    M.f(f, cor or M.e['pano2'], z, .010, .022, .9); n = len(P); d = np.gradient(P, axis=0); d /= np.maximum(np.hypot(*d.T)[:, None], 1e-9); N = np.stack([-d[:, 1], d[:, 0]], 1) * s
    w = N2([W(t) for t in np.linspace(0, 1, n)])[:, None]
    M.r((P + N * w * .36)[6:int(n * .92)], [.8, 3.4, 3.0, 1.4], espuma, .25, reta=True); M.r((P + N * w * .10)[10:int(n * .80)], [.4, 1.3, 1.1, .4], espuma, .2, reta=True, alfa=.8)
    for i, j in enumerate(np.linspace(n * .22, n * .62, 7)):
        j = int(j); q = P[j] + N[j] * (w[j] * .5 + r * (.10 + .07 * (i % 2))); M.f(bola(q[0], q[1], r * (.055 + .02 * (i % 3)), n=14), espuma, z + .002, .004, .008, .7)


def vaca(M, cor=BRANCO, malha='#a8532a', z=.010, rc='#17110e', seed=1, cabeca_=(.62, 1.02, -.75), olha=0., corpo=True):
    """A cow from the side, looking right, a unit high at the withers; cabeca_: where her poll is and how the head hangs."""
    if corpo:
        for Q in (((-.72, .62), (-.62, .34), (-.78, .10), (-.76, .0)), ((.12, .50), (.26, .30), (.16, .08), (.18, .0))):
            pata(M, Q, .62, z - .004, mix(cor, '#5a3a28', .38), '#17110e', rc)
        C = cv([(-1.02, .84), (-.92, 1.0), (-.55, .965), (-.05, 1.0), (.18, 1.06), (.42, 1.10), (.60, .98), (.60, .72), (.42, .50), (.24, .38), (-.15, .335), (-.55, .37),
            (-.74, .44), (-1.0, .52), (-1.06, .70)], 7)
        M.f(C, cor, z, .018, .06, lc=rc)
        with M.dentro(C):
            for P in ([(-.75, 1.05), (-.35, 1.05), (-.28, .80), (-.48, .66), (-.72, .74)], [(-.10, .66), (.08, .72), (.14, .52), (.0, .36), (-.18, .44)],
                [(-1.1, .66), (-.92, .62), (-.88, .44), (-1.05, .40)]):
                M.m(cv(P, 7), malha)
        for q in ([(-.80, .92), (-.74, .72), (-.80, .52)], [(.10, .98), (.02, .80), (.10, .58), (.24, .46)], [(-.45, .40), (-.20, .37), (.05, .40)],
            [(.36, 1.0), (.42, .80), (.36, .60)], [(.48, .98), (.53, .80), (.47, .64)], [(-.60, .52), (-.66, .44)]):
            M.r(q, [.3, 1.2, .4], rc)
        for Q in (((-.88, .66), (-.86, .36), (-1.0, .10), (-1.0, .0)), ((.24, .56), (.30, .30), (.36, .08), (.42, .0))): pata(M, Q, .70, z + .004, cor, '#17110e', rc)
        M.r([(-1.03, .86), (-1.13, .70), (-1.10, .42), (-1.14, .26)], [2.4, 2.4, 2], rc)
        M.f(cv([(-1.12, .28), (-1.06, .14), (-1.12, .02), (-1.19, .13)], 5), malha, z, .004, .01, lc=rc)
    H = M.em(cabeca_[0], cabeca_[1], .56, cabeca_[2], z=z + .008)
    for s_, c in ((.10, '#c9b48c'), (-.04, '#eadcb8')):
        H.f(mo.fita(ab([(.02 + s_, .14), (-.06 + s_, .34), (.06 + s_, .56), (.22 + s_, .62)], 8), [.12, .105, .075, .012]), c, .0, .006, .012, .9, rc)
        H.r([(-.02 + s_, .24), (.05 + s_, .25)], .7, rc)
    H.f(cv([(-.06, .10), (-.22, .20), (-.40, .16), (-.34, .04), (-.12, -.02)], 6), malha, .002, .006, .014, .9, rc)
    O = cv([(-.10, .05), (.02, .17), (.20, .18), (.45, .115), (.70, .085), (.88, .11), (.985, .06), (1.0, -.06), (.945, -.16), (.82, -.225), (.62, -.225), (.40, -.30),
        (.16, -.34), (-.05, -.24)], 6)
    H.f(O, cor, .003, .012, .05, 1, rc)
    with H.dentro(O):
        H.m(cv([(.80, .16), (1.05, .10), (1.05, -.12), (.88, -.10), (.80, .02)], 6), '#d79a7e'); H.m(cv([(-.1, .2), (.16, .2), (.22, .02), (.14, -.10), (-.1, -.05)], 6), malha)
    H.r([(.97, -.075), (.86, -.105), (.74, -.10)], [.8, 1.4, .5], rc); H.ponto(.915, .035, 3.2, rc); H.r([(.40, -.26), (.44, -.14), (.36, -.03)], [.4, 1.1, .3], rc)
    H.r([(.62, .02), (.72, -.03)], .8, rc); H.r([(.58, -.05), (.68, -.09)], .8, rc)
    E = H.em(.27, .035, .82, -.10); al = cv([(-.12, -.01), (-.05, .06), (.04, .06), (.12, -.02), (.04, -.055), (-.05, -.050)], 6); E.f(al, '#fffaf0', .008, .004, .014, 1.2, rc)
    with E.dentro(al): E.m(bola(.02 + olha, -.004, .056), '#17100d'); E.m(bola(.036 + olha, .014, .015), '#ffffff')
    E.r([(-.14, .03), (-.03, .105), (.08, .095), (.15, .02)], [.6, 2., 1.8, .6], rc)
    return H


def asinha(M, k=1., cor=BRANCO, rc=None, n=6, metal=False):
    """The little wing of a sandal or of a hat, from its root at the origin, swept back, its longest feather on top."""
    li = rc or M.e['risco']; ln = (M.w * .8, li)
    for i in range(n - 1, -1, -1):
        t = i / (n - 1); pena(M.L, (-.10 * t * k, .10 * k - .13 * t * k), 2.25 + .72 * t, (.82 - .42 * t) * k, .150 * k, cor, M.z + .0006 * (n - i), .55, ln, None, None)
    for i in range(3, -1, -1):
        t = i / 3; pena(M.L, (.0, .08 * k - .08 * t * k), 2.15 + .80 * t, (.40 - .12 * t) * k, .125 * k, '#e9b757', M.z + .005 + .0005 * (3 - i), .4, ln, None, None)
    M.f(cv([(-.10 * k, -.05), (-.13 * k, .10 * k), (.02, .18 * k), (.13, .10), (.10, -.05)], 5), None if metal else cor, .009, .005, .012, .8, li, metal=metal)


def gorgona(M, cor=None, cobras=9, z=.0, olhos='#e9b757', cabelo=None, rc=None, cob=None, esc=.85):
    """The gorgon's face as every shield of that time had it, straight at whoever looks: a unit from its middle to its edge, her snakes beyond."""
    c = cor or M.e['pele']; li = rc or M.e['risco']; cb = cabelo or M.e['pano2']; M = M.em(0, 0, 1, 0, z=z)
    for i in range(cobras):
        a = pi * (1.18 - 1.36 * i / max(1, cobras - 1)); s = 1 if i % 2 else -1; u = N2([cos(a), sin(a)]); n = N2([-u[1], u[0]]) * s
        cobra(M, [u * .75, u * 1.02 + n * .12, u * 1.24 - n * .10, u * 1.44 + n * .06, u * 1.56 + n * .22], .15, cob or c, .0, rc=li, manchas=False, olho_=olhos)
    M.f(cv([(-.80, .15), (-.72, .60), (-.40, .90), (0, .98), (.40, .90), (.72, .60), (.80, .15), (.74, -.25), (.45, -.70), (0, -.86), (-.45, -.70), (-.74, -.25)], 7), cb, .004,
        .008, .03, lc=li)
    for i in range(13):
        a = pi * 1.08 - pi * 1.16 * i / 12; M.f(mo.fita(N2([(cos(a) * .55, sin(a) * .55 - .10), (cos(a) * .86, sin(a) * .86 - .10)]), [.13, .17]), cb, .005, .006, .012, .8, li)
    M.f(cv([(-.66, .12), (-.60, .44), (-.30, .62), (0, .64), (.30, .62), (.60, .44), (.66, .12), (.62, -.25), (.36, -.62), (0, -.72), (-.36, -.62), (-.62, -.25)], 7), c, .008,
        .012, .05, lc=li)
    for i in range(9): x = -.48 + .12 * i; y = .575 - .55 * x * x; M.r(mo.espiral(x, y, .072, .014, -pi / 2, 1.4 * (1 if x < 0 else -1), 16), 1.1 * esc, li, reta=True)
    for s in (-1, 1):
        E = M.em(s * .29, .14, 1, 0, s < 0, z=.010); al = cv([(-.20, -.06), (-.10, .10), (.06, .13), (.25, .06), (.12, -.07), (-.04, -.10)], 6)
        E.f(al, '#fff3d6', .0, .005, .02, 1.3 * esc, li)
        with E.dentro(al): E.m(bola(-.0, .02, .108), olhos); E.m(bola(-.0, .02, .058), '#120c0a'); E.m(bola(.02, .05, .02), '#ffffff')
        E.r([(-.24, .06), (-.10, .235), (.10, .27), (.32, .16)], [1, 3 * esc, 3 * esc, 1], li); E.r([(-.22, -.10), (-.05, -.17), (.14, -.13)], [.4, 1.2, .4], li)
        E.f(cv([(.38, .22), (.47, .30), (.52, .12), (.46, -.06), (.39, .0)], 5), c, -.004, .005, .012, .9, li)
        E.r([(.20, -.20), (.32, -.30), (.30, -.44)], [.4, 1.2, .5], li)
    M.f(cv([(-.055, .22), (.055, .22), (.075, .0), (.17, -.12), (.10, -.19), (0, -.165), (-.10, -.19), (-.17, -.12), (-.075, .0)], 6), c, .012, .008, .02, 1.1 * esc, li)
    [M.r([(-.045, y), (0, y - .02), (.045, y)], .9 * esc, li) for y in (.05, .12, .19)]
    B = cv([(-.40, -.24), (-.20, -.27), (0, -.25), (.20, -.27), (.40, -.24), (.34, -.42), (.14, -.50), (-.14, -.50), (-.34, -.42)], 6)
    M.f(B, '#6d1a1c', .010, .002, .01, 1.4 * esc, li)
    with M.dentro(B):
        [M.f(caixa(x, -.335, x + .088, -.24), '#fff3d6', .011, .003, .008, .6, li) for x in np.arange(-.44, .40, .094)]
        [M.f(caixa(x, -.52, x + .088, -.435), '#fff3d6', .011, .003, .008, .6, li) for x in np.arange(-.40, .38, .094)]
    M.f(cv([(-.12, -.36), (.12, -.36), (.13, -.56), (0, -.69), (-.13, -.56)], 6), '#c43a30', .014, .006, .016, 1. * esc, li); M.r([(0, -.40), (0, -.58)], .8 * esc, li)
    for s in (-1, 1):
        M.f(cv([(s * .23, -.28), (s * .32, -.27), (s * .315, -.14), (s * .285, -.06), (s * .245, -.15)], 5), '#fff3d6', .014, .004, .008, .9 * esc, li)
        M.f(cv([(s * .27, -.44), (s * .19, -.46), (s * .20, -.56), (s * .235, -.63), (s * .27, -.55)], 5), '#fff3d6', .014, .004, .008, .9 * esc, li)


def coruja(M, z=.0, cor=None, rc=None):
    """The owl: her body from the side, her face at whoever looks; a unit high, her feet at the origin."""
    c = cor or M.e['pele']; li = rc or M.e['risco']; M = M.em(0, 0, 1, 0, z=z)
    M.f(cv([(-.20, .12), (-.44, -.22), (-.30, -.28), (-.02, .06)], 6), c, .0, .006, .02, lc=li); [M.r([(-.20 + d, .06), (-.37 + d, -.22)], .9, li) for d in (0, .06, .11)]
    M.f(cv([(-.02, .02), (.18, .10), (.27, .32), (.24, .60), (.05, .72), (-.20, .62), (-.32, .36), (-.24, .10)], 7), c, .003, .014, .05, lc=li)
    for i in range(5):
        for j in range(4):
            x, y = .20 - j * .085 - (i % 2) * .04, .14 + i * .088; M.m(cv([(x, y + .03), (x + .018, y), (x, y - .032), (x - .018, y)], 4), li) if x > -.08 + i * .012 else None
    W = cv([(-.02, .60), (-.22, .60), (-.35, .36), (-.38, .06), (-.40, -.14), (-.22, .02), (-.06, .26)], 7); M.f(W, c, .007, .008, .03, lc=li)
    with M.dentro(W):
        [M.r([(-.04 - i * .05, .50 - i * .085), (-.20 - i * .035, .42 - i * .10), (-.37, .32 - i * .10)], [.5, 1, .5], li) for i in range(5)]
        [M.r([(-.10 - .055 * i, .22 - .03 * i), (-.36, -.12 + .04 * i)], .7, li) for i in range(3)]
        [M.ponto(x, y, 1.7, li) for x, y in ((-.10, .52), (-.18, .53), (-.14, .46), (-.23, .47))]
    M.f(cv([(-.27, .74), (-.30, .98), (-.12, .95), (.02, .97), (.16, .95), (.32, .98), (.30, .74), (.20, .58), (.02, .53), (-.17, .58)], 7), c, .010, .012, .04, lc=li)
    for s in (-1, 1):
        x = .015 + s * .135; M.f(bola(x, .765, .125), BRANCO, .013, .006, .02, 1.2, li); M.m(bola(x, .765, .082), '#e9b757'); M.m(bola(x + .008, .765, .050), '#140e0b')
        M.m(bola(x + .024, .785, .016), '#ffffff')
        [M.r([N2([x, .765]) + N2([cos(a), sin(a)]) * .098, N2([x, .765]) + N2([cos(a), sin(a)]) * .118], .6, li, 0, reta=True) for a in np.arange(12) * pi / 6]
    M.f(cv([(-.03, .74), (.06, .74), (.045, .63), (.015, .585), (-.015, .63)], 5), '#e9b757', .018, .005, .01, 1, li)
    M.r([(-.24, .93), (-.08, .87), (.015, .82), (.11, .87), (.27, .93)], [.8, 1.8, 1.2, 1.8, .8], li)
    for x in (-.02, .10):
        M.f(mo.fita([(x, .10), (x + .01, .0)], [.10, .07]), c, .005, .005, .01, .9, li); [M.r([(x, .01), (x + d, -.035)], 2.2, '#e9b757', .2) for d in (-.04, .015, .07)]


def oliveira(M, ramos, folha_='#4d5a2c', verso='#8a9450', tronco=None, frutos='#2a1420', z=.004, rc=None, k=1.):
    """Branches of olive: each a line (its foot first) and how thick it is; the leaves in pairs, the fruit under them."""
    li = rc or M.e['risco']; r = np.random.default_rng(4)
    for P, w, fol in ramos: P = ab(P, 10); M.f(mo.fita(P, [w, w * .8, w * .4, .02]), tronco or M.e['pele'], z, .006, .016, lc=li)
    for P, w, fol in ramos: M.m(mo.fita(ab(P, 10), [w * .72, w * .55, w * .26, .005], (0, 0)), tronco or M.e['pele'])
    for P, w, fol in ramos:
        P = ab(P, 10); d = np.gradient(P, axis=0); n = len(P)
        if not fol: continue
        for i, t in enumerate(np.linspace(.22, 1., fol)):
            j = min(n - 1, int(t * n)); a = atan2(d[j][1], d[j][0])
            for s in (-1, 1):
                b = a + s * r.uniform(.55, .95) * (1 - .4 * (t > .95)); l = r.uniform(.30, .40) * k
                q = mo.poe(cv([(0, 0), (l * .3, l * .13), (l * .72, l * .11), (l, 0), (l * .72, -.10 * l), (l * .3, -l * .12)], 5), P[j][0], P[j][1], b)
                M.f(q, verso if (i + (s > 0)) % 3 == 0 else folha_, z + .002 + .0002 * i, .003, .008, .7, li)
                M.r(mo.poe([(l * .06, 0), (l * .9, 0)], P[j][0], P[j][1], b), .5, li, .2, reta=True)
            if i % 2: x, y = P[j] + N2([r.uniform(-.06, .06), -.09 * k]); M.f(bola(x, y, .052 * k, .066 * k), frutos, z + .005, .005, .01, .7, li)


def lira(M, P0=(0, 0), z=.0, corda='#fff3d0', raios=None):
    """The kithara, its foot at the origin, a unit and a half high: the box, the two arms that curl, the bar, seven strings. raios(i) → where string i ends."""
    M = M.em(P0[0], P0[1], 1, 0, z=z); g = '#4a2a10'
    for s in (-1, 1):
        M.f(mo.fita(ab([(s * .28, .30), (s * .40, .62), (s * .30, .92), (s * .44, 1.18), (s * .42, 1.46)], 8), [.16, .13, .11, .10, .09]), None, .0, .006, .014, .9, g, metal=True)
        M.f(mo.fita(mo.espiral(s * .30, .98, .13, .03, -pi / 2, s * 1.2, 24), [.05, .04, .03]), None, .002, .004, .008, .7, g, metal=True)
    for i in range(7): x = -.17 + i * .0567; q = raios(i) if raios else (x * 1.5, 1.38); M.r([(x, .12), q], [1.9, 1.9], corda, .2, reta=True)
    M.f(cv([(-.30, .0), (.30, .0), (.40, .20), (.36, .42), (.16, .50), (-.16, .50), (-.36, .42), (-.40, .20)], 7), None, .004, .010, .03, 1, g, metal=True)
    for y, l in ((.09, .31), (.39, .35)): M.r([(-l, y), (l, y)], [1.4, 1.4], g, .2, reta=True)
    bordado(M, [(-.36, .165), (0, .165), (.36, .165)], 'linguas', .15, g, 1.1, .085)
    M.f(mo.fita([(-.56, 1.40), (.56, 1.40)], .085), None, .006, .006, .012, .9, g, metal=True); [M.f(bola(s * .58, 1.40, .075), BRANCO, .008, .006, .012, .9, g) for s in (-1, 1)]
    return M


def couraca(M, So, Sf, Co, Cf, z=.024, metal=True, cor='#1d1512', rc=None, abas=(BRANCO, VINHO), voltas=True, nf=9, comp=.52):
    """A bell cuirass over the trunk: So, Sf the shoulders (rear, front), Co, Cf the waist; its breasts turned in spirals, the flaps of leather under it."""
    So, Sf, Co, Cf = (N2(q) for q in (So, Sf, Co, Cf)); li = rc or ('#4a2a10' if metal else M.e['risco']); d = _uni(Cf - Co); b = _uni((Co + Cf) / 2 - (So + Sf) / 2)
    L_ = hypot(*(Cf - Co)); P = lambda u, v: Co + d * L_ * u + b * v
    for f in (0, 1):                                                  # (the flaps, in two rows)
        for i in range(nf):
            u = (i + .5 * f) / (nf - .5) * 1.16 - .08; ab_ = (u - .5) * .42; w = L_ * 1.16 / nf * .56; a, e = P(u, -.02), P(u + ab_, comp - .06 * f + .05 * abs(u - .5))
            n = N2([-(e - a)[1], (e - a)[0]]) / hypot(*(e - a)) * w
            M.f([a - n, a + n, e + n * 1.12, e - n * 1.12], abas[(i + f) % 2], z - .006 + .0024 * f, .004, .008, .85, li if metal else None)
            M.r([e - n * 1.0 - b * .08, e + n * 1.0 - b * .08], 2., abas[(i + f + 1) % 2], .2, reta=True)
    K = cv([So + d * .02 - b * .16, So * .62 + Sf * .38 + b * .10, So * .38 + Sf * .62 + b * .10, Sf - b * .16, Sf + b * .42 - d * .10, Cf * .55 + Sf * .45 - d * .02,
        Cf + d * .02 - b * .10, Cf + d * .16 + b * .06, P(.5, .15), Co - d * .16 + b * .06, Co - d * .02 - b * .10, Co * .55 + So * .45 + d * .02, So + b * .42 + d * .10], 6)
    M.f(K, cor, z, .014, .05, 1.1, li, metal=metal); c = (So + Sf) / 2
    if voltas:
        for s, o in ((1, c + d * L_ * .36 + b * .52), (-1, c - d * L_ * .36 + b * .52)):
            g = atan2(d[1], d[0]); q = M.em(o[0], o[1], 1, g, s < 0); q.r(mo.espiral(0, 0, .30, .035, pi * .5, 1.7, 36), 1.5, li, reta=True)
            q.r([(-.30, -.30), (0, -.40), (.30, -.22)], [.5, 1.2, .5], li)
        for i in range(3): m = P(.5, -.62 + .20 * i); w = .20 - .035 * i; M.r([m - d * w - b * .05, m + b * .03, m + d * w - b * .05], [.5, 1.2, .5], li)
        M.r([P(.5, -.80), P(.5, -.08)], [.4, 1.1, .4], li)
    M.r([P(-.06, -.03), P(.5, .06), P(1.06, -.03)], 1.8, li); M.r([So + b * .02, So * .6 + Sf * .4 + b * .22, So * .4 + Sf * .6 + b * .22, Sf + b * .02], 1.4, li)
    return K


def foice(M, k=1., z=.0):
    """The sickle-sword of Perseus, held at the origin, its blade up along y, its tooth on the right."""
    g = '#4a2a10'; M = M.em(0, 0, k, 0, z=z)
    M.f(cv([(-.07, .22), (-.09, .9), (-.06, 1.45), (.06, 1.85), (.20, 2.05), (.10, 1.55), (.09, .9), (.07, .22)], 6), '#dfe3e0', .0, .006, .02, .9, '#2a2422', asp=.28)
    M.f(cv([(.06, 1.02), (.34, 1.06), (.52, .92), (.60, .66), (.44, .80), (.26, .84), (.07, .78)], 6), '#dfe3e0', .001, .006, .02, .9, '#2a2422', asp=.28)
    M.r([(0, .3), (0, 1.1), (.05, 1.7)], 1., '#7d8583'); M.f(mo.fita([(-.20, .20), (.20, .20)], .10), None, .004, .006, .012, .9, g, metal=True)
    M.f(mo.fita([(0, -.24), (0, .20)], .12), None, .002, .005, .01, .9, g, metal=True); M.f(bola(0, -.30, .10), None, .004, .008, .02, .9, g, metal=True)


def sereia(M, z=.0, pena_=None, pele='#f6ead2', li='#2a1812', canta=1):
    """A siren: the body of a great bird, the head of a woman who sings. In heads; her feet at the origin, looking right."""
    M = M.em(0, 0, 1, 0, z=z); c = pena_ or M.e['pele']; W = M.em(0, 0, est=dict(M.e, risco=li, cab_risco=M.e['risco']))
    for x in (-.10, .16):
        M.f(mo.fita(ab([(x - .04, .85), (x + .02, .45), (x, .06)], 6), [.34, .15, .11]), c, .0, .007, .02)
        [M.f(mo.fita(ab([(x, .07), (x + d, .02), (x + d * 1.7, -.04)], 5), [.10, .08, .02]), '#e9b757', .002, .004, .01, .8, li) for d in (-.14, .10, .22)]
    for i in range(6): pena(M.L, (-.55, .95), pi + .42 + .10 * i - .25, 1.15 - .06 * i, .22, (c, M.e['pano2'])[i % 2], M.z + .0005 * i, 0, (M.w, M.e['risco']), None, M.e['risco'])
    M.f(cv([(.42, 1.72), (.56, 1.42), (.44, 1.02), (.12, .74), (-.32, .72), (-.72, .92), (-.62, 1.16), (-.30, 1.45), (-.02, 1.82), (.20, 1.92)], 7), c, .004, .016, .06)
    escamas_em(M.L, cv([(.40, 1.62), (.48, 1.40), (.38, 1.06), (.10, .80), (-.10, .84), (-.02, 1.30), (.10, 1.66)], 6), (-.2, .7, .6, 1.7), .15, M.e['risco'], M.w * .7)
    asa(M.L, (.0, 1.52), (-.34, 1.62), (-.70, 1.40), (pi + .55, pi + .20), (.75, 1.10, 1.05), (4, 6),
        dict(rem=[c], ponta=M.e['pano2'], cob=[M.e['pano2']], cob2=[BRANCO], braco=c, fio=M.e['risco'], raque=M.e['risco']), M.z + .012, 1.05, (M.w, M.e['risco']))
    M.f(mo.fita(ab([(-.02, 1.80), (.20, 1.70), (.44, 1.70)]), .11), BRANCO, .016, .005, .01, .9, li)
    H = rosto(W, .36, 2.10, .98, .20 * canta, z=.022, cabelo='longo', pele=pele, cor_cab=M.e['cabelo'], fita=VINHO2, brinco='ouro', boca=canta, pesc=(.22, 1.78), grosso=.18,
        orelha=True)
    return H


def remador(M, i=0, cor=None):
    """An oarsman bent to his oar, seen to the belt, looking right; both hands on the loom."""
    e = M.e; pano(M, [(-.42, 1.15), (-.55, .6), (-.50, 0)], [(.42, .95), (.40, .5), (.45, 0)], 5, [cor or VINHO, e['pele']], .0, 0)
    rosto(M, .30, 1.38, .92, -.42, z=.010, cabelo='curto', barba=('curta', '', 'ponta')[i % 3], cor_barba=(None, None, '#6e3a22')[i % 3], fita=BRANCO, pesc=(.02, 1.18), grosso=.24,
        orelha=False)
    E, W = dobra((.10, .98), (1.28, .72), .78, .72, -1); braco(M, (.10, .98), E, W, .016, k=.85); mao(M, W, -.1, 'punho', .020, k=.85)


def raio(M, comp=2.0, seed=1, atras=1., gordo=1.):
    """The bolt the Cyclopes forged: a grip, at each end three tongues of gold that open round a heart of white fire, and the jagged fire beyond. Along x, its middle at the origin."""
    gl = '#4a2a10'
    for s, cc in ((1, comp), (-1, comp * atras)):
        L = M.em(0, 0, 1, 0, s < 0)
        for d, a in ((.34, .22), (-.34, -.22), (0, 0)):               # (the jagged fire: gold, its middle white-hot)
            n = 6; x1 = cc * (1.12 if d == 0 else .96)
            P = N2([(.35 + i * (x1 - .35) / n, d * .3 + a * (i / n) * cc * .55 + (.10 if i % 2 else -.10) * (i < n)) for i in range(n + 1)])
            L.f(mo.fita(P, N2([.24, .20, .15, .012]) * gordo, (0, 0)), None, .004, .004, .010, .8, gl, metal=True); L.r(P, [2.6, 2.2, 1.6, .5], '#fff0b8', 0, reta=True)
        for d in (1, -1):
            L.f(mo.fita(ab([(.10, d * .05), (.34, d * .24), (.66, d * .37), (.95, d * .30), (1.16, d * .10)], 8), N2([.12, .24, .20, .12, .01]) * gordo, (1, 0)), None, .008, .006,
                .016, .9, gl, metal=True)
        L.f(mo.fita(ab([(.05, 0), (.4, 0), (.80, .0), (1.30, 0)], 8), N2([.12, .30, .22, .01]) * gordo, (1, 0)), '#ffe9a6', .012, .008, .024, .9, gl, asp=.35)
        L.f(mo.fita(ab([(.12, 0), (.4, 0), (.72, .0), (1.05, 0)], 8), N2([.04, .13, .09, .01]) * gordo, (1, 0)), '#fffbe6', .014, .004, .01, 0, asp=.35)
        for x in (.09, .18): L.f(mo.fita([(x, -.17), (x, .17)], .070), None, .016, .004, .008, .8, gl, metal=True)


def brilho(T, x, y, r, cor, n=26, a=.05):
    """A glow on the glaze."""
    for i in range(n): T.mancha(bola(x, y, r * (1 - i / n) ** .8, n=60), cor, a)


def nuvem(M, voltas, cor=None, z=.004, corpo=None, rc=None, ouro=False):
    """Clouds as the painters curl them: each a volute (x, y, r, how much it winds, which way): a dark round, and the ribbon that rolls up in it."""
    for x, y, r, v, s in voltas:
        M.f(bola(x, y, r, n=44), corpo or mix(cor or M.e['pele'], '#1a100c', .72), z, .006, r * M.L.k * .5, lc=rc)
        P = mo.espiral(x, y, r * .86, r * .13, (-.2 if s > 0 else pi + .2), v * s)
        M.f(mo.fita(P, [r * .30, r * .34, r * .27, r * .17, r * .20]), cor or M.e['pele'], z + .003, .005, .012, .8, rc, metal=ouro); z += .0009


FAZ = {}


# ------------------------------ ZEUS: the whole weight of the king of Olympus behind the bolt ------------------------------
def zeus():
    T = fundo(5, negro=True, foco=(.30, .66), raio=.62); M = Mao(T.em(0, 0, .125), RUBRA); brilho(T, .31, .775, .40, '#a8581a', 30, .05)
    brilho(T, .22, .755, .15, '#e8a040', 16, .05)
    for i in range(26):                                               # (the light that leaves the bolt)
        a = .24 + (i + .5) * 2 * pi / 26; u = N2([cos(a), sin(a)])
        M.f(mo.fita(N2([[2.4, 6.15] + u * (1.5 + .2 * (i % 2)), [2.4, 6.15] + u * (2.3 + 1.3 * (i % 2))]), [.01, .09, .01]), '#c9853a', .0005, .001, .006, 0)
    vin, vin2, g, ouro = '#84222a', '#571520', '#e9b757', 'ouro'
    nuvem(M, [(6.0, 2.35, .60, 1.6, 1), (5.35, 1.55, .66, 1.7, -1), (6.3, 1.25, .62, 1.6, 1), (.05, 2.0, .55, 1.6, -1)], '#8d5a34', .000, '#24160f', '#17110e')
    pano(M, [(2.35, 4.75), (1.7, 4.45), (1.15, 4.45), (.70, 4.85), (.25, 4.80)], [(2.35, 3.2), (1.85, 2.75), (1.35, 2.85), (.75, 2.45), (.30, 2.62)], 7, [vin, vin2], .004, .26, g)
    perna(M, (2.45, 2.35), (1.62, 1.22), (.52, .80), -.55, .006); perna(M, (2.88, 2.35), (4.30, 2.10), (4.40, .74), 0, .012, calca='#7a3b1a')
    pano(M, [(2.24, 3.05), (1.91, 2.45), (1.78, 1.85)], [(3.14, 3.0), (3.78, 2.62), (4.08, 2.02)], 11, [BRANCO, '#cdb48a'], .016, .16, vin, '#a8452c',
        lambda s: 1 - .20 * sin(pi * s))
    pano(M, [(2.08, 4.62), (2.16, 4.0), (2.24, 3.45), (2.26, 2.98)], [(3.58, 4.50), (3.53, 3.95), (3.26, 3.45), (3.12, 2.95)], 9, [BRANCO, '#d9c49c'], .018, 0)
    M.f(mo.fita(ab([(2.20, 3.03), (2.66, 2.95), (3.18, 2.99)]), .19, (0, 0)), None, .022, .005, .012, metal=True)
    bordado(M, [(2.26, 2.99), (2.68, 2.91), (3.14, 2.95)], 'zig', .08, '#5a3410', .9)
    # the arm that is sent before, and the eagle
    aguia(M.em(5.12, 5.38, 1.16, .06, z=.010), dict(rem='#b8622c', ponta='#4a2214'))
    braco(M, (3.50, 4.38), (4.52, 4.05), (5.30, 4.22), .022); M.f(mo.fita([(5.10, 4.29), (5.16, 4.05)], .12, (0, 0)), None, .027, .005, .01, metal=True)
    mao(M, (5.32, 4.22), .30, 'aberta', .026)
    pano(M, [(3.30, 4.55), (3.75, 4.3), (4.25, 4.12)], [(3.10, 4.2), (3.65, 3.3), (4.20, 2.70)], 5, [vin, vin2], .026, .16, g)
    M.f(mo.fita(ab([(2.15, 4.72), (2.75, 4.50), (3.42, 4.54), (4.25, 4.16)]), [.10, .30, .30, .12]), vin, .030, .006, .02)
    M.r([(2.3, 4.72), (2.8, 4.50), (3.4, 4.54), (4.0, 4.32)], 1.4, g)
    H = rosto(M, 3.20, 4.86, 1.12, -.08, z=.034, barba='ponta', brava=True, pesc=(2.86, 4.55)); C = [(.36, .80), (.18, .835), (-.06, .81), (-.28, .74), (-.45, .645)]
    for i in range(9):                                                # (the wreath of gold)
        q = ab(C, 8)[3 + i * 3]
        [H.f(mo.poe(cv([(0, 0), (.07, .035), (.16, 0), (.07, -.035)], 5), q[0], q[1], pi - .45 * d - .28 * i / 9 * -1.2), None, .012 + .0004 * i, .003, .006, .6, '#4a2a10',
            metal=True) for d in (-1.3, 1.3)]
    # the arm that throws
    B = (1.60, 6.02); a = .23; raio(M.em(B[0], B[1], 1.12, a, z=.022), 2.55, 2, .52, 1.1); pega(M, (2.22, 4.55), B, a, 1, z=.026)
    nuvem(M, [(1.15, .12, .46, 1.6, -1), (2.8, .04, .46, 1.6, -1), (3.55, -.02, .42, 1.6, 1), (.38, .30, .54, 1.7, 1), (1.95, .20, .52, 1.7, 1), (4.45, .02, .46, 1.6, -1),
        (5.3, .22, .56, 1.7, 1), (6.15, .15, .52, 1.6, -1)], '#f0d3a2', .013, '#a35a2c', '#17110e')
    return fecha(T, vario=.045, anos=.22, mao=.0001)


FAZ['zeus'] = zeus


def _maos():
    """Every hand there is, black and clay."""
    T = fundo(3); T.mancha(caixa(.40, -1, 1, 1), '#17110e')
    for c, e in enumerate((NEGRA, RUBRA)):
        for i, t in enumerate(('punho', 'aberta', 'leve', 'dedos', 'agarra', 'dedilha', 'palma')):
            M = Mao(T.em(.11 + .40 * c + .17 * (i % 2), .80 - .21 * (i // 2), .16), e); braco(M, (-.9, -.9), (-.45, -.5), (0, 0)); mao(M, (0, 0), .4, t)
    return fecha(T)


def _prova():
    """The kit on one sheet, only to look at."""
    T = fundo(3); M = Mao(T.em(.16, .56, .24), NEGRA); rosto(M, 0, 0, cabelo='longo', barba='ponta', fita=VINHO2, cor_barba=VINHO)
    M = Mao(T.em(.55, .58, .24), NEGRA); rosto(M, 0, 0, cabelo='curto', barba='', fita='ouro', brava=True)
    M = Mao(T.em(.16, .22, .20), dict(NEGRA, risco='#1c1411')); rosto(M, 0, 0, cabelo='coque', pele=BRANCO, fita=VINHO2, brinco='ouro')
    M = Mao(T.em(.40, .30, .13), NEGRA); perna(M, (.5, .9), (1.6, .3), (1.1, -1.2)); E, W, h = pega(M, (2.0, .8), (2.7, .2), 1.9, 1); haste(M, (2.3, 1.5), (3.0, -1.2))
    pega(M, (2.0, .8), (2.7, .2), 1.9, 1)
    braco(M, (-.2, 0), (-.9, -.7), (-.3, -1.5)); mao(M, (-.3, -1.5), -1, 'aberta'); mao(M, (2.0, -1.4), 0.2, 'leve')
    return fecha(T)


# ------------------------------ POSEIDON: the trident struck into the sea, and what it wakes ------------------------------
def poseidon():
    T = fundo(8, '#24565b', '#0b1a1f', (.40, .52), .60, True); M = Mao(T.em(.80, 0, .150, 0, True), dict(RUBRA, pano='#2f7277'))
    mar, mar2, esp, g, o = '#1f5a63', '#174049', '#f3ead2', '#4a2a10', '#e9b757'
    for i in range(20):
        a = .12 + pi * i / 20; u = N2([cos(a), sin(a)])
        M.f(mo.fita(N2([[3.35, 1.2] + u * 1.9, [3.35, 1.2] + u * (2.8 + 1.0 * (i % 2))]), [.01, .055, .01]), '#5aa39c', .0005, .001, .006, 0)
    # the wave that stands up behind him, the horses made of foam
    vaga(M, .95, 4.72, .60, 1, mar2, esp, .002, 1.05, 3.6); vaga(M, .15, 3.55, .52, 1, mar, esp, .004)
    def corcel(P, k, g_, z, patas): cavalo(M, P, k, g_, z, esp, '#8fc4bd', .8, (.56, .86), rc='#173238'); [pata(M, q, k, z - .002, esp, '#d9a13f', '#173238') for q in patas]
    corcel([(-1.25, .5), (-.75, 1.5), (-.50, 2.2), (-.18, 2.75)], 1.12, -.32, .008, [])
    corcel([(3.55, .1), (3.70, 1.2), (3.80, 2.2), (4.20, 2.98)], 1.10, -.16, .008, [[(4.05, 1.05), (4.80, 1.62), (4.86, .98), (5.06, .82)]])
    # the cloak, the body
    pano(M, [(1.2, 3.35), (.7, 3.05), (.30, 2.35), (.10, 1.6)], [(1.6, 3.3), (1.45, 2.6), (1.2, 1.8), (1.1, .9)], 5, ['#2f7277', '#205057'], .014, .14, o)
    pano(M, [(1.10, 3.35), (1.15, 2.7), (1.30, 2.0), (1.25, 1.2), (1.1, .5)], [(2.62, 3.30), (2.58, 2.7), (2.32, 2.0), (2.45, 1.2), (2.6, .5)], 9, ['#e9d9b4', '#c9b487'], .018, 0)
    M.f(cv([(1.15, 1.95), (2.40, 2.15), (2.55, 1.4), (2.7, .4), (.9, .4), (1.00, 1.2)], 7), '#2f7277', .022, .012, .05)
    [M.r([(1.2 + .06 * i, 1.80 - .02 * i), (1.45 + .20 * i, 1.35 + .05 * i), (1.6 + .28 * i, .6)], [.4, 1.2, .8]) for i in range(5)]
    bordado(M, [(1.15, 1.93), (1.7, 1.98), (2.40, 2.12)], 'onda', .14, o, 1.2, .20); M.r([(1.12, 1.86), (1.7, 1.90), (2.44, 2.04)], [2, 2], o, .2)
    # the trident, struck down
    a, b = N2([2.70, 5.80]), N2([3.22, 1.72]); u = _uni(b - a); an = atan2(u[1], u[0]); L = M.em(b[0], b[1], 1, an, z=.026); haste(M, a, b, .13, '#8a4a22', .024)
    vaga(M, 4.35, .62, .46, 1, mar, esp, .018); vaga(M, 2.30, .50, .36, -1, mar2, esp, .018, 1., 2.0)
    L.f(mo.fita(ab([(.50, .60), (.12, .57), (-.02, .30), (-.02, -.30), (.12, -.57), (.50, -.60)], 8), .16, (0, 0)), None, .002, .006, .012, .9, g, metal=True)
    for d in (-.60, 0, .60):
        L.f([(.05, d - .07), (.74, d - .07), (.70, d - .20), (1.22, d), (.70, d + .20), (.74, d + .07), (.05, d + .07)], None, .003, .006, .012, .9, g, metal=True)
    L.f(bola(-.06, 0, .15), None, .005, .008, .02, .9, g, metal=True); bordado(L, [(-.50, -.04), (-.35, -.04), (-.22, -.04)], 'zig', .08, o, 1.4)
    pega(M, (1.22, 3.08), a + (b - a) * .66, an, -1, 1.35, 1.30, z=.030)
    H = rosto(M, 2.10, 3.62, 1.14, -.10, z=.036, barba='longa', fita='ouro', brava=True, pesc=(1.88, 3.32), grosso=.28, cor_cab='#1c3a3f', cor_barba='#1c3a3f')
    for x, y, g_ in ((.30, .84, -.35), (.12, .86, -.1), (-.08, .84, .1), (-.27, .77, .3)):
        H.f(mo.poe(cv([(-.05, 0), (-.03, .16), (.0, .24), (.03, .16), (.05, 0)], 4), x, y, g_), None, .008, .004, .01, .7, g, metal=True)
    pega(M, (2.58, 3.10), a + (b - a) * .27, an, -1, 1.15, 1.10, z=.032)
    # the sea at his belt: the crests, the drops thrown up by the blow, the octopus come to see
    vaga(M, .35, .72, .46, 1, mar, esp, .030); vaga(M, 4.95, .18, .40, 1, mar2, esp, .030); vaga(M, 3.55, .10, .42, -1, mar, esp, .032, 1.1, 2.6)
    for x, y, r_ in ((3.0, .95, .05), (2.78, 1.16, .035), (3.92, .92, .05), (4.12, 1.15, .035), (3.62, .72, .04), (2.62, .92, .03), (4.22, 1.42, .025)):
        M.f(bola(x, y, r_, r_ * 1.25), esp, .034, .004, .008, .8)
    O = M.em(1.62, .26, .80, .05, z=.018)
    polvo(O, [[(-.15, .05), (-.7, .15), (-1.15, .55), (-1.05, .95), (-.80, .85)], [(.15, .05), (.75, .10), (1.10, .45), (1.42, .80), (1.25, 1.12), (1.05, .95)],
              [(-.2, 0), (-.8, -.15), (-1.45, .0), (-1.65, .32), (-1.42, .42)], [(.2, 0), (.8, -.18), (1.4, -.05), (1.7, .20), (1.55, .40)],
              [(-.1, -.05), (-.4, -.25), (-.8, -.3)], [(.1, -.05), (.4, -.25), (.8, -.3)]], '#c4553a', '#f0c39a')
    return fecha(T)


FAZ['poseidon'] = poseidon


# ------------------------------ HADES: the ebony throne, the dark helm, the dead as light as leaves ------------------------------
def alma(M, seed=0):
    """A soul: a little one of mist, veiled, its eyes shut, two wings at its back and no feet, light as a leaf (a unit and a half high)."""
    r = np.random.default_rng(seed); c, c2, li = '#e6e0da', '#a894b8', '#4a3a56'; b = r.uniform(-.15, .15); ln = (M.w * .85, li)
    for i in range(4): pena(M.L, (-.06, .20), 2.05 + .27 * i + b, .74 - .07 * i, .17, c2, M.z - .002 + .0004 * i, .45, ln, c)
    t = r.uniform(-.1, .1)
    M.f(cv([(.06, .34), (.17, .10), (.13, -.20), (.10, -.52), (-.06, -.80), (-.34, -.94 + t), (-.46, -.84 + t), (-.28, -.78), (-.16, -.52), (-.15, -.10), (-.12, .24)], 6), c,
        .001, .009, .03, .9, li)
    for x in (-.07, .0, .07): M.r([(x, .15), (x * 1.2 + .02, -.25), (x * .8 - .04, -.62), (x * .5 - .22, -.84)], [.4, .9, .7, .3], li)
    M.f(mo.fita(ab([(-.02, .16), (.16, .02), (.38, .10)], 6), [.13, .11, .05]), c, .003, .006, .014, .85, li)
    M.f(cv([(-.16, .30), (-.20, .52), (-.08, .72), (.09, .70), (.16, .60), (.175, .53), (.225, .455), (.18, .43), (.19, .38), (.12, .31), (.0, .28)], 6), c, .004, .009, .03, .9,
        li)
    M.r([(.06, .70), (.02, .54), (.02, .38), (.06, .28)], [.5, 1.2, .5], li); M.r([(.075, .52), (.115, .495), (.155, .515)], 1.3, li); M.r([(.13, .395), (.175, .400)], 1., li)


def asfodelo(M, h=1., n=7, cor='#e6e0da'):
    """The pale flower of that country, its foot at the origin."""
    li = '#4a3a56'; M.f(mo.fita(ab([(0, 0), (.04, h * .5), (0, h)], 8), [.05, .035, .02]), '#5d6a48', .0, .004, .008, .8, li)
    for s in (-1, 1): M.f(mo.fita(ab([(0, .02), (s * .16, h * .30), (s * .34, h * .44)], 8), [.05, .09, .01]), '#5d6a48', .001, .004, .01, .8, li)
    for i in range(n):
        y = h * (.52 + .50 * i / n); s = -1 if i % 2 else 1; q = M.em(s * .10 * (1.2 - i / n), y, .16 * (1.15 - .55 * i / n), s * -.5, z=.002 + .0005 * i)
        for k in range(5): q.f(mo.poe(cv([(0, 0), (.35, .22), (.85, 0), (.35, -.22)], 5), 0, 0, k * 2 * pi / 5 + .3), cor, .0, .004, .008, .7, li)
        q.m(bola(0, 0, .20), '#e9b757')


def hades():
    T = fundo(11, '#3a1838', '#100a12', (.45, .52), .56, True); vi, vi2, o = '#5e2550', '#3f1838', '#e9b757'
    M = Mao(T.em(0, 0, .148), dict(RUBRA, pele='#cf7d45', pano=vi, pano2=vi2)); eb, li = '#211917', '#b98a4a'
    for i in range(5): M.r([(.4 + i * 1.15, -.1), (.35 + i * 1.15, 3), (.4 + i * 1.15, 6.2)], [1, 1.4, 1], '#57305a', 0, alfa=.35)
    # the throne: ebony let in with ivory
    M.f(cv([(.62, 4.35), (.44, 4.62), (.55, 4.86), (.84, 4.80), (.98, 4.45)], 7), eb, .003, .008, .02, lc=li)
    M.r(mo.espiral(.70, 4.60, .16, .03, 0, 1.4, 24), 1.4, BRANCO, reta=True)
    M.f([(.62, .55), (.98, .55), (1.02, 4.5), (.62, 4.5)], eb, .004, .008, .02, lc=li); M.f([(.60, 1.55), (3.55, 1.55), (3.55, 1.98), (.60, 1.98)], eb, .006, .008, .02, lc=li)
    M.f([(3.10, .55), (3.46, .55), (3.42, 1.6), (3.14, 1.6)], eb, .005, .008, .02, lc=li)
    for y in np.arange(2.25, 4.4, .46):
        M.f(bola(.81, y, .115), BRANCO, .008, .004, .01, .8, eb); palm = mo.poe(cv([(0, -.07), (.05, 0), (0, .07), (-.05, 0)], 4), .81, y); M.m(palm, vi)
    bordado(M, [(.72, 1.66), (2.1, 1.66), (3.45, 1.66)], 'chave', .20, BRANCO, 1.3, .30)
    for x in (.80, 3.28):
        M.f(cv([(x - .22, .32), (x - .14, .72), (x + .14, .72), (x + .16, .50), (x + .36, .36), (x + .34, .24), (x - .16, .24)], 6), None, .008, .010, .02, .9, '#4a2a10',
            metal=True)
        [M.r([(x + .14 + d, .25), (x + .16 + d, .33)], 1., '#4a2a10') for d in (0, .08)]
    M.f([(2.75, .10), (5.1, .10), (5.1, .42), (2.75, .42)], eb, .004, .008, .02, lc=li); bordado(M, [(2.85, .19), (4, .19), (5.0, .19)], 'zig', .13, BRANCO, 1.2, .22)
    M.f(cv([(.98, 1.98), (.98, 2.22), (2.0, 2.28), (3.5, 2.22), (3.6, 1.98)], 6), VINHO2, .010, .012, .03)
    # the sceptre behind, the souls that drift
    for x, h_ in ((1.38, 1.02), (1.82, 1.30), (2.30, .95)): asfodelo(M.em(x, .16, 1, z=.006), h_)
    for x, y, k, g, v, sd in ((4.72, 2.02, .98, .25, 1, 1), (3.72, 5.32, .60, -.35, 0, 2), (4.95, 5.02, .60, .30, 1, 3), (1.32, 5.42, .58, .35, 0, 7),
        (.28, 3.25, .62, -.15, 0, 5)):
        alma(M.em(x, y, k, g, bool(v), z=.004), sd)
    # the lap and the legs under the long robe
    pano(M, [(1.35, 2.35), (2.3, 2.25), (3.05, 2.05), (3.10, 1.2), (3.15, .62)], [(1.75, 3.25), (2.9, 3.18), (3.95, 2.95), (4.15, 1.9), (4.30, .62)], 7, [vi, vi2], .014, .10, o,
        '#c98ab4')
    G = M.em(3.95, .78, 1.)
    G.f(cv([(-.30, .02), (-.28, -.31), (.20, -.27), (.52, -.325), (.80, -.335), (.93, -.29), (.88, -.18), (.60, -.08), (.30, .06)], 7), None, .012, .008, .02)
    G.r([(.70, -.155), (.76, -.235), (.93, -.245)], .8); [G.r([(a, .04), (b, -.30)], 2.6, '#8a5a1c', .2, reta=True) for a, b in ((.18, .02), (.40, .20))]
    # the trunk, the mantle over the shoulder
    pano(M, [(1.35, 4.05), (1.18, 3.5), (1.22, 2.9), (1.35, 2.35)], [(2.72, 3.95), (2.78, 3.4), (2.62, 2.95), (2.45, 2.55)], 8, ['#d9cbb2', '#a8957c'], .018, 0)
    M.f(cv([(1.10, 3.95), (1.55, 4.28), (2.05, 4.20), (2.45, 3.40), (2.95, 2.90), (2.55, 2.45), (1.7, 2.65), (1.15, 2.25), (.98, 3.1)], 7), vi, .022, .014, .05)
    for i in range(6): M.r([(1.20 + .13 * i, 4.02 + .03 * i - .012 * i * i), (1.35 + .19 * i, 3.35 + .02 * i), (1.55 + .26 * i, 2.55 + .06 * i)], [.4, 1.3, .6], None)
    M.r([(2.0, 4.18), (2.42, 3.42), (2.92, 2.92)], [3, 3], o, .2)
    # the sceptre and the hand that rests on it
    a, b = N2([3.02, 5.35]), N2([2.35, .75]); an = atan2(*(a - b)[::-1]); haste(M, b, a, .10, None, .026, True, .8); S = M.em(a[0], a[1], 1., an - pi / 2, z=.028)
    [S.f(mo.fita(ab([(0, 0), (s_ * .26, .10), (s_ * .24, .55)], 8), [.13, .13, .03], (0, 0)), None, .0, .006, .012, .9, '#4a2a10', metal=True) for s_ in (-1, 1)]
    S.f(bola(0, .02, .12), None, .003, .008, .02, .9, '#4a2a10', metal=True)
    pega(M, (1.45, 3.80), b + (a - b) * .38, an, -1, 1.3, 1.2, z=.030)
    # the face: old, long, patient
    rosto(M, 2.02, 4.36, 1.14, -.12, z=.034, barba='longa', idade=1, fita='ouro', olha=.01, cor_cab='#1a1216', pesc=(1.92, 4.02), grosso=.26)
    # the dark helm, held out and looked at
    E, W = dobra((2.55, 3.72), (3.92, 3.42), 1.15, 1.05, -1); braco(M, (2.55, 3.72), E, W, .034); mao(M, W, .25, 'leve', .036, vira=False)
    elmo(M.em(4.38, 3.72, .92, .08, z=.040), 'corintio', '#151015', '#8a6fae', crista=vi, so=True, metal=False)
    return fecha(T)


FAZ['hades'] = hades

# ------------------------------ HERMES: the thief of one day old, the herd walked backwards, the moon for a witness ------------------------------
def hermes():
    T = fundo(13, '#3a4a30', '#10140e', (.56, .58), .60, True); M = Mao(T.em(.80, 0, .125, 0, True), dict(RUBRA)); r = np.random.default_rng(6)
    acaf, acaf2, vi, g, li = '#e3a33a', '#b9762a', '#7e2230', '#4a2a10', '#17110e'
    # the moon, the stars
    a_ = np.linspace(-2.2, 1.5, 24); b_ = a_[::-1]; c = N2([4.25, 6.42])
    M.f(np.vstack([c + .58 * np.stack([np.cos(a_), np.sin(a_)], 1), c + N2([-.20, .075]) + .48 * np.stack([np.cos(b_ * .88 - .04), np.sin(b_ * .88 - .04)], 1)]), '#f4ead0', .003,
        .008, .03, 0, asp=.5)
    for _ in range(30):
        x, y = r.uniform(.2, 6.2), r.uniform(4.9, 7.0)
        if hypot(x - 4.25, y - 6.42) > .75:
            M.m(mo.poe([(0, .06), (.013, .013), (.06, 0), (.013, -.013), (0, -.06), (-.013, -.013), (-.06, 0), (-.013, .013)], x, y, 0, r.uniform(.5, 1.2)), '#f4ead0', .85)
    # the meadow and the tracks that lie
    M.f(cv([(-.5, .85), (1.2, 1.02), (3.2, .86), (5, 1.0), (7, .9), (7, -1), (-.5, -1)], 8), '#46532a', .002, .008, .04)
    for x, y in ((.45, .60), (1.10, .34), (1.80, .62), (2.45, .36), (3.15, .60), (3.80, .34), (4.45, .60), (5.15, .34), (5.80, .60)):
        for s in (-1, 1):
            M.f(mo.poe(cv([(.17, .015 * s), (.10, .085 * s), (-.05, .095 * s), (-.13, .03 * s), (.0, .018 * s)], 6), x, y, .06), '#1d2412', .003, .002, .008, .8, '#b7bd78')
    for x in np.arange(.2, 6.4, .43):
        [M.r([(x, .92 + .05 * sin(x * 3)), (x + d * .5, 1.12), (x + d, 1.26 + .05 * sin(x * 9))], [1.6, 1.2, .4], '#97a252', .2) for d in (-.10, 0, .11)]
    # the herd that walks backwards into the night, very much against its will
    vaca(M.em(7.05, 1.55, 2.45, .02, True, z=.0), '#b4683a', '#7a3b1a', .003, li, cabeca_=(.66, 1.18, -.30))
    vaca(M.em(6.35, .84, 2.72, .02, True, z=.004), BRANCO, '#b05a2c', .006, li, cabeca_=(.62, 1.02, -.66), olha=.02)
    # the god, on the air: the cloak, the leg that pushes, the one that runs
    pano(M, [(2.15, 4.75), (1.45, 4.62), (.85, 4.95), (.15, 4.75)], [(1.85, 3.95), (1.35, 3.62), (.85, 3.80), (.20, 3.48)], 6, [acaf, acaf2], .010, .22, vi, vi)
    F = perna(M, (1.62, 2.85), (1.14, 1.90), (.30, 1.62), -1.10, .010, calca=vi); asinha(F.em(-.10, .06, .95, -.35, z=.016), 1.15, BRANCO, li, metal=True)
    W = N2([3.92, 4.56]); braco(M, (2.55, 4.45), (3.18, 4.22), W, .016); mao(M, W, -.05, 'aberta', .020)
    haste(M, (2.0, 2.72), (.62, 3.42), .085, None, .018, True, .8); K = M.em(.66, 3.40, 1., 2.673 - pi / 2, z=.020)
    for s in (-1, 1):
        K.f(mo.fita(ab([(0, -.38), (s * .20, -.18), (0, .02), (-s * .22, .22), (-.02 * s, .42), (s * .16, .50)], 8), [.03, .08, .085, .085, .08, .05]), None, .002 + s * .001,
            .005, .01, .8, g, metal=True)
    K.f(bola(0, .24, .075), None, .006, .005, .01, .8, g, metal=True)
    F = perna(M, (2.12, 2.85), (3.28, 2.42), (2.92, 1.12), -.35, .020, calca=vi); asinha(F.em(-.10, .06, .95, -.15, z=.010), 1.25, BRANCO, li, metal=True)
    pano(M, [(1.50, 3.25), (1.18, 2.75), (.98, 2.25)], [(2.55, 3.22), (2.98, 2.88), (3.12, 2.42)], 9, [BRANCO, '#cdb48a'], .024, .16, vi, '#a8452c')
    pano(M, [(1.72, 4.55), (1.60, 4.1), (1.55, 3.6), (1.50, 3.18)], [(2.98, 4.42), (2.92, 4.0), (2.68, 3.6), (2.56, 3.16)], 8, [BRANCO, '#d9c49c'], .026, 0)
    M.f(mo.fita(ab([(1.46, 3.24), (2.0, 3.12), (2.62, 3.20)]), .17, (0, 0)), vi, .030, .005, .012)
    bordado(M, [(1.52, 3.18), (2.0, 3.08), (2.56, 3.16)], 'pontos', .10, '#e9b757', 1.1, .16)
    M.f(cv([(1.58, 4.66), (2.05, 4.62), (2.6, 4.60), (3.10, 4.56), (3.06, 4.20), (2.50, 4.14), (1.98, 4.18), (1.52, 4.30)], 6), acaf, .032, .010, .03)
    [M.r([(1.68, 4.54 - i * .10), (2.32, 4.46 - i * .10), (2.96, 4.44 - i * .10)], [.4, 1.2, .5]) for i in range(3)]
    M.f(bola(1.86, 4.40, .13), None, .038, .008, .02, .9, g, metal=True)
    # very pleased with himself, both hands on her brow
    H = rosto(M, 2.72, 4.80, 1.18, -.12, z=.036, cabelo='curto', pesc=(2.46, 4.46), riso=1., nariz=.2)
    H.f(cv([(.66, .74), (.40, .885), (.05, .93), (-.30, .86), (-.66, .70), (-.62, .63), (-.28, .74), (.05, .80), (.36, .785), (.62, .675)], 6), vi, .014, .008, .02)
    H.f(cv([(.33, .87), (.27, 1.10), (.05, 1.22), (-.20, 1.14), (-.34, .82), (-.05, .90)], 6), vi, .012, .012, .04)
    H.r([(.30, .94), (.02, .99), (-.30, .90)], [2, 2.4, 2], '#e9b757', .2); asinha(H.em(-.06, .96, .95, -.20, z=.018), 1.15, BRANCO, li, metal=True)
    W = N2([3.86, 3.80]); E, W = dobra((2.70, 4.28), W, .84, .82, -1); braco(M, (2.70, 4.28), E, W, .034); mao(M, W, .10, 'aberta', .038)
    return fecha(T)


FAZ['hermes'] = hermes


# ------------------------------ ATHENA: the aegis alive on her shoulders, the owl come to her hand ------------------------------
def atena():
    T = fundo(17, '#efc27a', '#c98238', (.42, .56), .62); M = Mao(T.em(0, 0, .150), dict(NEGRA, risco='#efb263', cab_risco='#efb263'))
    pele, li, verd, verd2 = '#f6ead2', '#2a1812', '#3d4a26', '#76803e'
    F_ = dict(NEGRA, risco=li); W = M.em(0, 0, 1, est=F_)
    S = M.em(.62, .82, 1.22, 0, z=.003); S.f(bola(0, 0, 1, n=70), None, .0, .010, .05, 1.1, '#4a2a10', metal=True)
    S.f(bola(0, 0, .84, n=60), '#1d1512', .003, .008, .05, 1.1, '#4a2a10')
    for i in range(12): S.f(mo.poe(cv([(.16, 0), (.42, .085), (.70, 0), (.42, -.085)], 5), 0, 0, i * pi / 6), (BRANCO, VINHO2)[i % 2], .006, .004, .01, .8, '#1d1512')
    S.f(bola(0, 0, .13), None, .008, .006, .02, .9, '#4a2a10', metal=True)
    oliveira(M, [([(4.95, -.2), (4.80, 1.2), (5.05, 2.6), (4.85, 3.9), (4.95, 4.7)], .42, 0), ([(4.95, 2.4), (4.6, 3.1), (4.35, 3.35)], .16, 0),
        ([(4.88, 3.7), (4.45, 4.55), (4.05, 5.15), (3.85, 5.70)], .20, 8), ([(4.9, 4.2), (5.15, 5.0), (4.95, 5.7)], .18, 6), ([(4.92, 1.7), (4.55, 2.05), (4.05, 2.10)], .13,
        5), ([(4.90, 3.2), (5.2, 3.6), (5.45, 3.9)], .12, 4)], verd, verd2, z=.002, rc='#efc27a')
    # the gown
    pano(M, [(1.72, 2.25), (1.50, 1.4), (1.30, .4), (1.2, -.4)], [(3.02, 2.25), (3.25, 1.4), (3.50, .4), (3.65, -.4)], 9, ['#1d1512', VINHO], .008, 0, None, '#efb263')
    C = [(2.08, 2.2), (2.62, 2.2), (2.86, -.3), (1.86, -.3)]; M.f(C, '#1d1512', .012, .004, .01)
    for i, y in enumerate((1.72, 1.20, .68, .16)):
        w = .27 + (2.2 - y) * .092; M.r([(2.36 - w, y - .06), (2.36 + w, y - .06)], [1.2, 1.2], None, reta=True)
        with M.dentro(C):
            [M.f(mo.poe(cv([(0, 0), (.09, .10), (.0, .30), (-.09, .10)], 5), 2.36 + x, y + .11, a), (BRANCO, VINHO2)[(i + j) % 2], .013, .002, .008, .7) for j,
                (x, a) in enumerate(((-.26, .6), (0, 0), (.26, -.6)))]
            M.r([(2.36 - .30, y + .02), (2.36, y + .10), (2.36 + .30, y + .02)], 1.)
    # the lance and the arm that plants it
    a, b = N2([.72, -.3]), N2([1.42, 5.75]); an = atan2(*(b - a)[::-1]); u = _uni(b - a); haste(M, a, b, .085, '#7a3b1a', .012, ln=.9); P = M.em(b[0], b[1], 1, an - pi / 2, z=.014)
    P.f(cv([(-.05, -.70), (-.15, -.42), (0, .08), (.15, -.42), (.05, -.70)], 6), None, .0, .008, .02, .9, '#4a2a10', metal=True)
    P.r([(0, -.62), (0, -.05)], 1, '#4a2a10', reta=True)
    # the bodice under the aegis; the arm held out; the owl
    M.f(cv([(1.70, 3.4), (3.05, 3.4), (3.02, 2.2), (2.40, 2.1), (1.72, 2.2)], 5), '#1d1512', .014, .008, .03)
    M.f(mo.fita(ab([(1.66, 2.26), (2.36, 2.14), (3.06, 2.26)]), .17, (0, 0)), None, .020, .006, .012, .9, '#4a2a10', metal=True)
    E, Wr = dobra((3.08, 3.40), (4.18, 2.78), 1.05, .95, -1); braco(W, (3.08, 3.40), E, Wr, .018, pele)
    mao(W, Wr, .12, 'leve', .022, pele)
    coruja(M.em(4.50, 2.98, 1.02), .030)
    # the aegis: scales, gold at its edge, the snakes that live on it, the gorgon at its heart
    BORDA = [(1.48, 3.84), (1.16, 3.54), (1.28, 3.04), (1.60, 2.64), (1.98, 2.38), (2.36, 2.24), (2.74, 2.38), (3.12, 2.64), (3.44, 3.04), (3.56, 3.54), (3.24, 3.84)]
    Q = ab(BORDA, 12); d = np.gradient(Q, axis=0); d /= np.maximum(np.hypot(*d.T)[:, None], 1e-9); nc = 12; tt = np.linspace(0, nc, len(Q))
    Q = Q + np.stack([d[:, 1], -d[:, 0]], 1) * (.085 * np.abs(np.sin(tt * pi)))[:, None]          # (its hem in tongues, a snake between each two)
    for i in range(1, nc):
        j = int(np.argmin(np.abs(tt - i))); o = Q[j]; n = N2([d[j][1], -d[j][0]]); t = d[j] * (1 if i % 2 else -1)
        cobra(W, [o - n * .10, o + n * .16 + t * .10, o + n * .34 - t * .08, o + n * .52 + t * .06, o + n * .62 + t * .26], .115, ('#58663a', '#8a3a30')[i % 2], .024 + .0004 * i,
              olho_='#ffd98a', rc=li)
    G = a + (b - a) * .755; pega(W, (1.66, 3.42), G, an, -1, 1.20, 1.02, .030, pele)
    G_ = np.vstack([Q, cv([(3.24, 3.84), (2.80, 4.04), (2.36, 4.08), (1.92, 4.04), (1.48, 3.84)], 6)]); M.f(G_, '#6f2430', .034, .012, .05, 1.2, li)
    escamas_em(M.L, G_, (1.1, 2.1, 3.6, 4.1), .165, '#efb263', M.w * .8, 1, .62); M.r(Q, [5, 5], '#e9b757', .2, reta=True)
    gorgona(M.em(2.38, 3.04, .46, est=F_), '#f0cf9a', 0, .036, '#c43a30', '#2a1812', li, esc=.8)
    # the head under its tall crest
    H = rosto(W.em(0, 0, est=dict(F_, cab_risco='#efb263')), 2.52, 4.02, 1.10, 0, z=.042, cabelo='longo', pele=pele, cor_cab='#1a1210', brinco='ouro', pesc=(2.34, 3.72),
        grosso=.22)
    elmo(H, 'atico', '#1a1210', crista=VINHO2, metal=True, alta=1.02)
    return fecha(T, vario=.045, anos=.22, mao=.0001)


FAZ['atena'] = atena


# ------------------------------ APOLLO: the strings of the lyre go on, and are the sun's rays ------------------------------
def _ate(o, k, a, p):
    """A point of the sheet as a place at o, k large and turned by a, has it."""
    d = (N2(p) - o) / k; return N2([d[0] * cos(-a) - d[1] * sin(-a), d[0] * sin(-a) + d[1] * cos(-a)])


def apolo():
    T = fundo(19, '#e67f38', '#b3521f', (.40, .56), .56); M = Mao(T.em(0, 0, .130), dict(NEGRA)); c = N2([3.08, 4.25]); g = '#6a3a12'; X, Y = c * .130
    for i in range(28):
        a = i * 2 * pi / 28
        M.f(mo.poe(cv([(2.32, -.12), (2.62, -.05 + .10 * (i % 2)), (2.98 if i % 2 else 2.74, .02), (2.62, .09), (2.32, .12)],
            5) if i % 2 == 0 else N2([(2.30, -.13), (3.16, 0), (2.30, .13)]), c[0], c[1], a), None, .003, .005, .012, .8, g, metal=True)
    T.forma(bola(X, Y, .312, n=90), '#f2c25e', .005, .006, .02, linha=(LN, g)); T.forma(bola(X, Y, .290, n=90), ('#fff3d2', '#f7d998', (X, Y), .29), .007, .004, .02, linha=(LN, g))
    C = mo.poe(bola(0, 0, 2.27, n=120), c[0], c[1]); C = np.vstack([C, C[:1]]); bordado(M, C, 'pontos', .0, g, 1.3, .36)
    # the strings that go up to the edge of the sun
    Lx = N2([4.02, 2.66]); ang = np.linspace(1.72, .50, 7)
    # the god
    k = 1.17; o = N2([2.62, 2.2]) * (1 - k); U = M.em(o[0], o[1], k); B = M.em(o[0], o[1], k, est=dict(NEGRA, risco='#f0c987'))
    pano(B, [(1.95, 4.10), (2.02, 3.4), (1.95, 2.6), (1.75, 1.6)], [(3.42, 4.10), (3.40, 3.4), (3.55, 2.6), (3.80, 1.6)], 9, ['#1d1512', VINHO], .014)
    U.f(mo.fita(ab([(1.98, 3.02), (2.7, 2.92), (3.46, 3.02)]), .17, (0, 0)), BRANCO, .020, .005, .012)
    bordado(U, [(2.02, 2.97), (2.7, 2.88), (3.42, 2.97)], 'zig', .09, VINHO, 1.1)
    pano(B, [(1.86, 4.12), (1.55, 3.5), (1.42, 2.8), (1.10, 2.2)], [(2.25, 4.22), (2.05, 3.6), (1.95, 2.9), (1.70, 2.1)], 3, [BRANCO, '#d9c49c'], .018, .12, VINHO2)
    braco(B, (3.34, 3.82), (3.62, 2.98), (4.02, 3.50), .022); mao(B, (4.02, 3.50), 1.15, 'dedos', .024)
    lira(U.em(Lx[0], Lx[1], 1.45, -.10), z=.030, corda='#a35a1c', raios=lambda i: tuple(_ate(Lx, 1.45, -.10, (c + N2([cos(ang[i]), sin(ang[i])]) * 2.95 - o) / k)))
    for i in range(7):
        p = c + N2([cos(ang[i]), sin(ang[i])]) * 2.95; M.f(mo.poe(cv([(-.24, 0), (0, .09), (.34, 0), (0, -.09)], 5), p[0], p[1], ang[i]), None, .012, .005, .01, .8, g, metal=True)
    H = rosto(B, 2.42, 4.42, 1.16, .06, True, z=.032, cabelo='longo', pesc=(2.62, 4.08), grosso=.24)
    [H.f(mo.poe(cv([(0, 0), (.09, .045), (.21, 0), (.09, -.045)], 5), q[0], q[1], pi + .1 - .10 * i - s * .5), '#8a9450', .014 + .0004 * i, .003, .008, .7, '#1a1210') for i,
        q in enumerate(ab([(.36, .80), (.18, .835), (-.06, .81), (-.28, .74), (-.45, .645)], 6)[1::3]) for s in (-1, 1)]
    E, W = dobra((2.02, 3.82), (3.20, 3.18), 1.0, .95, -1); braco(B, (2.02, 3.82), E, W, .036); mao(B, W, .30, 'dedos', .040)
    B.f(mo.poe(cv([(0, -.06), (.30, -.03), (.34, .06), (.02, .06)], 4), W[0] + .38, W[1] + .22, .9), None, .046, .004, .01, .8, g, metal=True)
    # the car, its rail and its breast
    M.f(cv([(1.45, 2.25), (1.62, 2.36), (3.1, 2.44), (4.55, 2.36), (4.72, 2.25), (4.45, .9), (1.72, .9)], 4), VINHO, .026, .010, .03)
    bordado(M, [(1.66, 1.92), (3.1, 2.0), (4.5, 1.92)], 'onda', .20, '#f0c987', 1.3, .27)
    M.f(mo.fita(ab([(1.35, 2.22), (1.6, 2.34), (3.1, 2.42), (4.58, 2.34), (4.82, 2.22)]), .13), None, .032, .007, .014, .9, g, metal=True)
    # the four horses, from the front, their heads turned
    esc = '#1a1210'
    for x, v, cor, crina, k, P, gg, z, fr in ((3.10, 0, esc, VINHO2, .90, [(.52, .1), (.60, .85), (.62, 1.45)], -.42, .034, '#f0c987'),
        (3.10, 1, esc, VINHO2, .90, [(.52, .1), (.60, .85), (.62, 1.45)], -.42, .034, '#f0c987'), (3.10, 0, '#f6ead2', '#e3a33a', .98, [(1.60, -.1), (1.68, .75), (1.86, 1.42)],
        -.30, .040, VINHO2), (3.10, 1, '#f6ead2', '#e3a33a', 0.94, [(1.54, -.1), (1.62, .75), (1.80, 1.42)], -.34, .040, VINHO2)):
        L = M.em(x, 0, 1, 0, bool(v)); rc = '#f0c987' if cor == esc else '#2a1812'
        cavalo(L, P, k, gg, z, cor, crina, .3, (.60, .98), fr, rc=rc); x0 = P[0][0]
        L.f(cv([(x0 - .52, -.3), (x0 - .56, .35), (x0 - .30, .72), (x0, .80), (x0 + .30, .72), (x0 + .56, .35), (x0 + .52, -.3)], 6), cor, z + .002, .016, .06, lc=rc)
        L.r([(x0, .74), (x0 + .02, .3), (x0, -.2)], 1.1, rc); [L.r([(x0 + s * .42, .52), (x0 + s * .24, .24), (x0 + s * .08, .18)], [.4, 1.2, .5], rc) for s in (-1, 1)]
        L.f(mo.fita(ab([(x0 - .53, .50), (x0, .30), (x0 + .53, .50)]), .14, (0, 0)), None, z + .006, .005, .012, .9, g, metal=True)
        L.f(bola(x0, .30, .15), None, z + .009, .008, .02, .9, g, metal=True)
    return fecha(T, vario=.03, anos=.12, mao=0.)


FAZ['apolo'] = apolo


# ------------------------------ ARES: bronze, red crest, the two horses Terror and Fear ------------------------------
def ares():
    T = fundo(23, '#d8492e', '#7a1c17', (.48, .52), .58); M = Mao(T.em(.80, 0, .150, 0, True), dict(NEGRA, risco='#f0936a', cab_risco='#f0936a')); g = '#4a2a10'
    for i, (x, h) in enumerate(((.1, 1.6), (.6, 2.3), (1.2, 1.5), (3.2, 1.3), (4.1, 2.2), (4.7, 1.7), (5.3, 2.6))):
        M.f(cv([(x - .38, -.1), (x - .30, h * .4), (x + .02, h * .62), (x - .12, h), (x + .24, h * .70), (x + .34, h * .3), (x + .36, -.1)], 7), ('#a32a1c', '#e8743a')[i % 2],
            .001, .004, .02, 0)
    cavalo(M, [(-.75, .9), (-.45, 1.9), (-.10, 2.85), (.32, 3.55)], 1.08, -.36, .006, '#17120f', VINHO2, .95, freio='#e9b757', olho_='#ffe9c4')
    cavalo(M, [(2.9, 1.1), (3.15, 2.1), (3.35, 2.95), (3.78, 3.62)], 1.10, -.30, .010, '#f1e4c8', '#8c2a2a', .95, freio='#e9b757', rc='#2a1812')
    # the cloak, the legs, the cuirass
    pano(M, [(1.75, 3.55), (1.1, 3.0), (.7, 2.2), (.1, 1.5)], [(2.0, 2.7), (1.6, 1.9), (1.35, 1.2), (.95, .5)], 6, ['#5a1218', '#7e1c22'], .014, .22, '#e9b757')
    perna(M, (2.05, 1.55), (1.35, .15), (.5, -.8), 0, .018); perna(M, (2.55, 1.55), (3.75, .75), (3.6, -.8), 0, .022, greva='ouro')
    pano(M, [(1.75, 1.9), (1.5, 1.35), (1.42, .72)], [(2.95, 1.9), (3.35, 1.5), (3.5, .95)], 9, [BRANCO, '#d9c49c'], .024, .14, VINHO2, VINHO2)
    couraca(M, (1.72, 3.42), (3.02, 3.38), (1.82, 1.95), (2.86, 1.95), .028, abas=('#1d1512', VINHO), comp=.62)
    # the helm: only the eyes of a man are left in it
    H = rosto(M, 2.50, 3.72, 1.16, -.06, z=.036, cabelo='nenhum', barba='ponta', pesc=(2.36, 3.42), grosso=.32, orelha=False); elmo(H, 'corintio', crista='#a3202a', marca=BRANCO)
    e = H.em(.285, .575, .84, -.05, z=.012); e.f(cv([(-.14, -.01), (-.05, .06), (.06, .045), (.15, -.05), (.04, -.055), (-.06, -.05)], 6), '#fff3d6', .0, .003, .01, 1., '#120c0a')
    e.m(bola(.04, .0, .056), '#e0482a'); e.m(bola(.04, .0, .028), '#140a08')
    # the spear over it all
    a, b = N2([-.4, 6.02]), N2([4.72, 4.62]); an = atan2(*(b - a)[::-1]); haste(M, a, b, .10, '#2a1812', .046); P = M.em(b[0], b[1], 1, an - pi / 2, z=.048)
    P.f(cv([(-.06, -.80), (-.18, -.46), (0, .10), (.18, -.46), (.06, -.80)], 6), None, .0, .008, .02, .9, g, metal=True); P.r([(0, -.7), (0, -.05)], 1, g, reta=True)
    G = a + (b - a) * .30; pega(M, (1.70, 3.35), G, an, 1, 1.25, 1.12, z=.050)
    # the shield: the snake of Ares wound on it
    S = M.em(3.42, 2.05, 1.30, 0, z=.052); S.f(bola(0, 0, 1, n=70), None, .0, .012, .05, 1.1, g, metal=True)
    S.f(bola(0, 0, .82, n=60), '#17110e', .003, .010, .06, 1.2, g); C = bola(0, 0, .885, n=90); bordado(S, np.vstack([C, C[:1]]), 'pontos', .0, g, 1.3, .16)
    cobra(S, [(-.52, -.38), (-.10, -.62), (.44, -.44), (.56, .02), (.30, .30), (-.12, .22), (-.34, -.04),
        (-.16, -.26), (.10, -.16), (.14, .12), (-.10, .44), (-.02, .62), (.22, .60)], .19, '#e8dcc0', .010, rc='#2a1812', barba='#a3202a')
    return fecha(T)


FAZ['ares'] = ares


# ------------------------------ PERSEUS: he looks only at the mirror ------------------------------
def perseu():
    T = fundo(29, '#f6e8c4', '#dcb77c', (.46, .56), .62); M0 = Mao(T.em(0, 0, .122), dict(NEGRA, risco='#eec48c', cab_risco='#eec48c')); g = '#4a2a10'
    # below: the sea, and the rock where the others sleep
    for i, (y, c) in enumerate(((.86, '#8a3a2c'), (.48, '#5a1f22'), (.10, '#2a1512'))):
        x = np.linspace(-.3, 7, 90); M0.f(np.vstack([np.stack([x, y + .10 * np.sin(x * 2.1 + i * 1.7)], 1), [(7, -1), (-.3, -1)]]), c, .001 + .003 * i, .006, .02, .9, BRANCO)
        bordado(M0, np.stack([x, y - .33 + .10 * np.sin(x * 2.1 + i * 1.7)], 1)[2:-2], 'onda', .24, BRANCO, 1.2, .52)
    M = M0.em(2.42, 3.30, .97, -.62, z=.006)
    # the cloak torn back by the speed; the legs
    pano(M, [(-.35, 1.95), (-1.0, 1.6), (-1.35, .8), (-2.0, .2)], [(-.15, .9), (-.65, .4), (-.95, -.35), (-1.5, -.9)], 6, [VINHO2, VINHO], .004, .22, BRANCO, None)
    F = perna(M, (-.22, .05), (-.26, -1.38), (-1.26, -1.66), -1.35, .008, calca='#e9b757'); asinha(F.em(-.12, .06, .95, -.5, z=.010), 1.25, BRANCO, '#17110e', metal=True)
    F = perna(M, (.28, .05), (1.45, -.45), (.82, -1.55), -.85, .016, calca='#e9b757'); asinha(F.em(-.12, .06, .95, -.4, z=.010), 1.25, BRANCO, '#17110e', metal=True)
    # the arm with the sickle, behind
    q = N2([-1.15, 2.50]); an = 2.95; foice(M.em(q[0], q[1], 1., an - pi / 2 + .15, z=.010), .76); pega(M, (-.42, 1.72), q, an + .15, 1, 1.05, 1.0, z=.018)
    # the tunic, the bag that will carry it
    pano(M, [(-.42, .55), (-.72, .10), (-.85, -.42)], [(.52, .52), (.95, .18), (1.08, -.28)], 9, ['#1d1512', VINHO], .020, .16, BRANCO, '#e8904c')
    pano(M, [(-.60, 1.80), (-.52, 1.3), (-.40, .9), (-.38, .5)], [(.66, 1.75), (.70, 1.3), (.58, .9), (.50, .48)], 8, ['#1d1512', '#2c1d17'], .022, 0, None, '#e8904c')
    M.f(mo.fita(ab([(-.42, .56), (.06, .46), (.56, .54)]), .16, (0, 0)), BRANCO, .026, .005, .012); bordado(M, [(-.36, .51), (.06, .42), (.5, .5)], 'zig', .09, VINHO2, 1.1)
    M.r([(-.50, 1.72), (.0, 1.2), (.48, .62)], [3.4, 3.4], BRANCO, .2); B = cv([(.30, .60), (.72, .62), (.80, .25), (.55, -.02), (.25, .15)], 6)
    M.f(B, '#e3a33a', .030, .012, .03, 1, '#17110e'); [M.r([(.36 + .1 * i, .56), (.34 + .12 * i, .30), (.46 + .05 * i, .06)], .9, '#17110e') for i in range(4)]
    # the head under the winged cap, the eyes down on the mirror
    H = rosto(M, .22, 2.16, 1.12, .04, z=.034, cabelo='curto',
        pesc=(.04, 1.78), grosso=.23)
    H.f(cv([(.42, .74), (.38, .92), (.20, 1.12), (-.10, 1.17), (-.38, 1.0), (-.50, .70), (-.47, .52), (-.30, .70), (0, .80), (.22, .79)], 7), '#e9b757', .012, .012, .05, 1.1,
        '#17110e', metal=False)
    H.r([(-.46, .60), (-.28, .78), (.02, .88), (.38, .83)], [1.4, 1.8, 1.4], VINHO); asinha(H.em(-.10, .92, .95, -.55, z=.020), 1.3, BRANCO, '#17110e', metal=True)
    # the shield that is a mirror
    S = M0.em(4.98, 3.42, 1.42, 0, z=.034); E, W = dobra((.60, 1.68), (1.75, 1.30), .9, .85, -1); braco(M, (.60, 1.68), E, W, .028)
    S.f(bola(0, 0, 1, n=80), None, .0, .012, .05, 1.1, g, metal=True); C = bola(0, 0, .90, n=100); bordado(S, np.vstack([C, C[:1]]), 'zig', .06, g, 1.1, .12)
    S.f(bola(0, 0, .83, n=70), ('#f6f8f2', '#a9bcb8', (-.2, .3), 1.05), .003, .010, .06, 1.2, g, asp=.22)
    with S.dentro(bola(0, 0, .82, n=70)):
        [S.m(mo.fita([(-1.0 + d, -.6), (.2 + d, 1.1)], w), '#ffffff', .30) for d, w in ((.0, .16), (.30, .06), (.95, .10))]
        gorgona(S.em(0, -.02, .50, est=dict(NEGRA, risco='#1f3236', pano2='#2f5a58')), '#cfe0d4', 9, .006, '#e8b23a', '#2f5a58', '#16282c', '#4f7f74', .95)
    with S.dentro(bola(0, 0, .82, n=70)): [S.m(mo.fita([(-1.05 + d, -.5), (.1 + d, 1.15)], w), '#ffffff', a_) for d, w, a_ in ((.12, .20, .34), (.36, .06, .40), (1.02, .11, .26))]
    return fecha(T)


FAZ['perseu'] = perseu


# ------------------------------ ACHILLES: the armour of the god, and the one place it does not cover ------------------------------
def aquiles():
    T = fundo(31, '#f0a988', '#b85a48', (.44, .55), .60); M = Mao(T.em(.80, 0, .122, 0, True), dict(NEGRA, risco='#f3b08e', cab_risco='#f3b08e')); g = '#4a2a10'
    # the light that finds the heel
    for i in range(20): w = 1 - i / 20; M.m([(1.35 - .95 * w, 7.7), (1.35 + .95 * w, 7.7), (.62 + .34 * w, 1.0), (.62 - .34 * w, 1.0)], '#ffe9bd', .062)
    # the chariot behind
    vn = '#7a2a2e'; W = M.em(1.15, 2.05, 1.30, .2, z=.004)
    W.f(mo.fita(np.vstack([bola(0, 0, .92, n=60), bola(0, 0, .92, n=60)[:1]]), .17, (0, 0)), vn, .0, .007, .015, 1, '#f3b08e')
    for i in range(8): a = i * pi / 4; W.f(mo.fita([(0, 0), (cos(a) * .86, sin(a) * .86)], [.13, .075]), vn, .001, .005, .01, .9)
    W.f(bola(0, 0, .19), '#1a1210', .003, .008, .02); W.f(bola(0, 0, .08), '#e9b757', .005, .004, .01, .8)
    M.f(cv([(.2, 3.2), (2.4, 3.25), (2.5, 3.55), (1.9, 4.6), (1.7, 5.0), (1.45, 4.9), (1.5, 4.4), (.9, 4.3), (.3, 4.5), (.0, 4.4)], 6), '#1a1210', .003, .008, .03)
    bordado(M, [(.25, 3.36), (1.2, 3.38), (2.3, 3.40)], 'chave', .24, '#f3b08e', 1.1, .34); M.r([(.2, 3.72), (1.2, 3.74), (2.3, 3.76)], 1.6)
    M.f(cv([(-.5, .55), (1.5, .62), (4, .55), (7.2, .62), (7.2, -1), (-.5, -1)], 6), '#1a1210', .002, .006, .03)
    bordado(M, [(-.4, .20), (3, .20), (7, .20)], 'chave', .24, '#f3b08e', 1.2, .36)
    # the two that nobody else could drive
    cavalo(M, [(4.55, 2.9), (4.72, 4.0), (4.72, 4.95), (4.95, 5.62)], .98, -.22, .006, '#1a1210', VINHO2, .7, freio='#e9b757')
    cavalo(M, [(4.85, 2.6), (5.05, 3.7), (5.05, 4.6), (5.30, 5.25)], .98, -.34, .009, BRANCO, '#d08a3a', .7, freio=VINHO2, rc='#2a1812')
    # the running man
    pano(M, [(2.55, 4.75), (1.9, 4.5), (1.3, 4.6), (.75, 4.3)], [(2.7, 3.6), (2.15, 3.2), (1.6, 3.3), (1.0, 2.8)], 6, [BRANCO, '#d8c3a0'], .012, .22, VINHO2, VINHO2)
    perna(M, (2.85, 2.95), (2.30, 1.55), (.98, 1.50), -.95, .016, greva='ouro'); perna(M, (3.30, 2.95), (4.72, 2.60), (4.42, 1.10), .02, .022, greva='ouro')
    pano(M, [(2.62, 3.2), (2.35, 2.7), (2.22, 2.12)], [(3.70, 3.18), (4.15, 2.88), (4.28, 2.42)], 9, [VINHO2, VINHO], .026, .16, BRANCO, '#f3b08e')
    couraca(M, (2.52, 4.62), (3.85, 4.55), (2.66, 3.26), (3.66, 3.24), .030, abas=(BRANCO, '#1d1512'), comp=.55)
    a, b = N2([.35, 2.35]), N2([5.7, 4.6]); an = atan2(*(b - a)[::-1])
    H = rosto(M, 3.42, 4.98, 1.12, -.02, z=.040, cabelo='longo', pesc=(3.20, 4.62), grosso=.25, brava=True); elmo(H, 'atico', crista='#1a1210', marca=BRANCO, alta=1.02)
    a, b = N2([.30, 5.35]), N2([6.05, 3.05]); S_ = N2([2.52, 4.52])
    G = N2([1.62, 3.62]); an = .36; u = N2([cos(an), sin(an)]); haste(M, G - u * 1.75, G + u * 5.6, .09, '#3a1c14', .024); P = M.em(*(G + u * 5.6), 1, an - pi / 2, z=.026)
    pega(M, S_, G, an, 1, 1.12, 1.05, z=.034)
    # the shield Hephaestus made: the whole world on it
    S = M.em(5.02, 3.72, 1.30, 0, z=.046); S.f(bola(0, 0, 1, n=80), None, .0, .012, .05, 1.1, g, metal=True)
    for r_, c in ((.90, '#1a2a3a'), (.70, '#e9c98a'), (.48, '#7e2230'), (.27, '#17242f')): S.f(bola(0, 0, r_, n=64), c, .002 + (.9 - r_) * .008, .004, .02, 1.1, g)
    for i in range(10): L = S.em(0, 0, 1, i * 2 * pi / 10); _dancarino(L.em(0, .50, .185, 0, z=.008), i)
    for i in range(12): a = i * pi / 6; S.m(mo.poe(cv([(-.012, 0), (0, .06), (.012, 0), (0, -.06)], 3), cos(a) * .375, sin(a) * .375, a - pi / 2 + .5), '#e9b757')
    S.f(bola(-.06, .03, .125), None, .010, .006, .02, .9, g, metal=True)
    [S.f(mo.poe([(.135, -.022), (.20, 0), (.135, .022)], -.06, .03, a), None, .009, .002, .006, .5, g, metal=True) for a in np.arange(10) * pi / 5]
    S.f(cv([(.13, .13), (.19, .02), (.13, -.10), (.23, -.02), (.21, .09)], 5), BRANCO, .010, .003, .008, .6, g)
    # the heel
    for i in range(12): M.m(bola(.62, 1.40, .80 * (1 - i / 12) ** .8, n=36), '#fff1c8', .10)
    h = M.em(.62, 1.40, 1, .3, z=.040); E8 = [(cos(i * pi / 8) * q, sin(i * pi / 8) * q) for i in range(16) for q in [.74 if i % 4 == 0 else .42 if i % 2 == 0 else .14]]
    h.f(E8, None, .0, .005, .014, .8, g, metal=True); h.f(N2(E8) * .60, '#fffbea', .003, .003, .01, 0); h.f(bola(0, 0, .13), '#fffdf2', .005, .005, .02, 0)
    return fecha(T)


def _dancarino(M, i):
    """One of the ring who dance on the shield, a unit high: arms joined to the next."""
    c = '#1a1210'; M.m(cv([(-.16, .55), (.16, .55), (.30, .0), (-.30, .0)], 4), (c, VINHO)[i % 2]); M.m(bola(0, .82, .16, n=12), c)
    M.L.linha([(-.55, .62), (-.12, .52), (.12, .52), (.55, .62)], .09, c); M.L.linha([(-.12, .02), (-.20, -.22)], .10, c); M.L.linha([(.12, .02), (.26, -.18)], .10, c)


FAZ['aquiles'] = aquiles


# ------------------------------ ODYSSEUS: bound to the mast because he asked to be, to hear it and live ------------------------------
def odisseu():
    T = fundo(37, '#f0a254', '#c8642c', (.42, .60), .60); M = Mao(T.em(0, 0, .108)); g = '#4a2a10'; vin, vin2 = '#5d1a2a', '#3a1020'
    # the sail, the yard, the shrouds
    for x in (.9, 2.1, 5.4, 6.7): M.r([(3.8, 8.1), (x, 2.7)], [1.2, 1.2], '#4a2418', 0, reta=True)
    V = [(1.35, 7.75), (6.25, 7.75), (6.55, 6.9), (6.35, 6.05), (6.05, 5.50), (5.2, 5.68), (4.3, 5.55), (3.4, 5.70), (2.4, 5.55), (1.55, 5.68), (1.15, 6.7)]
    M.f(cv(V, 6), BRANCO, .003, .014, .06, 1, '#4a2418')
    with M.dentro(cv(V, 6)):
        [M.m(caixa(x, 5, x + .42, 8), '#a83a34', .92) for x in (1.62, 2.92, 4.30, 5.62)]
        [M.r([(x, 7.8), (x + .10, 6.8), (x, 5.5)], .9, '#4a2418') for x in np.arange(1.0, 6.7, .66)]; M.r([(1, 6.62), (3.8, 6.50), (6.7, 6.62)], 1., '#4a2418')
    # the rocks and those who sing on them
    for P in ([(-.3, 1.2), (.2, 2.2), (.35, 3.2), (.75, 3.62), (1.35, 3.55), (1.6, 3.0), (1.55, 2.1), (1.9, 1.2)],
        [(5.9, 1.2), (6.0, 2.4), (6.15, 3.3), (6.6, 3.72), (7.2, 3.6), (7.7, 3.0), (7.8, 1.2)]):
        M.f(cv(P, 5), '#7a3b24', .002, .014, .06); [M.r([N2(P[i]) * .8 + N2(P[-1]) * .2, N2(P[i]) * .55 + N2(P[-1]) * .45], [1.2, .4], None) for i in (1, 2, 3, 4)]
    sereia(M.em(.92, 3.60, 1.02), .006); sereia(M.em(6.62, 3.68, 1.02, 0, True), .006)
    # the mast; the man, his back against it
    M.f(mo.fita([(3.82, 2.0), (3.82, 8.6)], [.36, .28]), '#5a2c1a', .008, .010, .02); M.f(mo.fita([(1.2, 7.78), (6.4, 7.78)], [.15, .20, .15]), '#5a2c1a', .012, .008, .016)
    for s in (-1, 1): perna(M, (3.80 + s * .28, 3.5), (3.80 + s * .42 + .1, 2.0), (3.8 + s * .4, .6), 0, .014)
    braco(M, (3.05, 5.15), (2.50, 4.25), (3.35, 3.75), .010); braco(M, (4.55, 5.15), (5.15, 4.25), (4.25, 3.75), .010)
    pano(M, [(3.22, 3.95), (3.05, 3.3), (2.95, 2.72)], [(4.42, 3.95), (4.68, 3.3), (4.78, 2.72)], 9, [BRANCO, VINHO2], .018, .16, '#1d1512', None)
    pano(M, [(3.00, 5.35), (3.12, 4.8), (3.22, 4.4), (3.22, 3.9)], [(4.62, 5.35), (4.52, 4.8), (4.42, 4.4), (4.42, 3.9)], 8, [BRANCO, '#dcc79e'], .020, 0, None, '#a8452c')
    for y, d in ((4.98, -.10), (4.62, .08), (4.10, -.08), (3.55, .08)):
        P = ab([(2.78 if y > 4.5 else 3.0, y - .10), (3.8, y + d), (4.86 if y > 4.5 else 4.66, y - .10)], 10)
        M.f(mo.fita(P, .135, (0, 0)), '#6b3a1e', .030, .008, .012, 1, '#24120a')
        [M.r([P[i] + (-.03, -.055), P[i + 1] + (.02, .055)], .9, '#d9a066', .3, reta=True) for i in range(1, len(P) - 2, 1)]
    H = rosto(M, 3.95, 5.62, 1.22, .34, z=.036, cabelo='longo', barba='ponta', fita=BRANCO, boca=.5, pesc=(3.80, 5.28), grosso=.26)
    # the ship: her eye, her ram, the oars; the crew that hears nothing
    for i, x in enumerate((1.75, 2.75, 4.95, 5.95)): remador(M.em(x, 2.35, .76, 0, True, z=.030), i, (VINHO, '#8a5a34')[i % 2])
    HULL = [(.35, 3.55), (.20, 3.95), (.42, 4.15), (.62, 3.85), (.72, 3.10), (1.15, 2.62), (2.4, 2.45), (4.0, 2.42), (5.6, 2.50), (6.35, 2.70), (6.75, 3.25), (7.05, 3.15),
        (6.85, 2.45), (6.75, 1.85), (7.35, 1.55), (6.6, 1.25), (5.2, .95), (3.6, .85), (1.9, 1.0), (.85, 1.60), (.40, 2.6)]
    M.f(cv(HULL, 6), '#17120f', .040, .014, .06, 1.2); M.r([(1.05, 2.45), (2.4, 2.28), (4.0, 2.25), (5.6, 2.33), (6.5, 2.55)], [3, 4, 3], VINHO2, .2)
    bordado(M, [(1.0, 1.82), (2.4, 1.62), (4.0, 1.58), (5.5, 1.66)], 'onda', .24, '#e8904c', 1.2, .36); M.r([(.85, 1.72), (2.4, 1.48), (4.0, 1.44), (6.6, 1.55)], 1.6)
    e = M.em(6.12, 1.98, 1.9, .05, z=.046); e.f(cv([(-.16, -.01), (-.06, .08), (.06, .075), (.17, -.03), (.05, -.075), (-.07, -.07)], 6), BRANCO, .0, .004, .01, 1.2, '#e8904c')
    e.m(bola(.01, .0, .062), '#a83a34'); e.m(bola(.01, .0, .032), '#17110e')
    for i, x in enumerate((1.05, 2.05, 4.25, 5.25)):
        M.f(mo.fita([(x - .05, 3.0), (x - .72, .50)], [.09, .10]), '#8a5a34', .050, .006, .012, .9)
        M.f(cv([(x - .70, .72), (x - .58, .60), (x - .82, .02), (x - .96, .10)], 5), '#8a5a34', .052, .006, .014, .9)
    # the wine-dark sea
    for i, y in enumerate((1.00, .52)):
        x = np.linspace(-.4, 7.8, 90); Y = y + .09 * np.sin(x * 2.4 + i * 1.9)
        M.f(np.vstack([np.stack([x, Y], 1), [(7.8, -1), (-.4, -1)]]), (vin, vin2)[i], .054 + .003 * i - .012, .006, .02, .9, BRANCO)
        bordado(M, np.stack([x, Y - .36], 1)[2:-2], 'onda', .26, BRANCO, 1.2, .56)
    return fecha(T, vario=.045, anos=.22, mao=.0001)


FAZ['odisseu'] = odisseu

if __name__ == '__main__': banca('grego', dict(FAZ, **{k: f for k, f in (('_prova', _prova), ('_maos', _maos)) if k in sys.argv}))
