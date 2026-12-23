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


def fecha(T, seed=1, **k):
    q = dict(anos=.30, vario=.07, corte=.0012, alma='#6a3018', sujo=.03); q.update(k); return acaba(T, **q)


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
    pe_ = cv(pp, 7); c = cor or (mix(M.e['pele'], '#000000', .22) if som else M.e['pele']); f = une(cv(fr + tr, 7), F.L.v and _de(M, F, pe_) or _de(M, F, pe_))
    M.f(f, c, z, .010, .030)
    if nu:
        q = bi * k; M.r([K + q * .16 + u * -.20, K + q * .02 + u * -.10, K + q * .04 + v * .12, K + q * .15 + v * .22], [.4, 1, 1, .4])
        M.r([K + q * .22 - u * .30, K + q * .26 - u * .16, K + q * .20 - u * .06], .8)
        M.r([s(H, K, .30, .24 * k), s(H, K, .60, .20 * k), s(H, K, .80, .06 * k)], [.4, 1.1, .4]); M.r([s(H, K, .24, -.16 * k), s(H, K, .55, -.17 * k), s(H, K, .88, -.10 * k)], [.4, 1.1, .4])
        M.r([s(K, A, .16, -.12 * k), s(K, A, .40, -.13 * k), s(K, A, .60, -.06 * k), s(K, A, .84, -.02 * k)], [.4, 1.1, 1, .3]); M.r([s(K, A, .14, .13 * k), s(K, A, .5, .12 * k), s(K, A, .85, .04 * k)], [.4, .9, .3])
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
        M.r([s(S, E, .46, .02 * l * k), s(S, E, .70, .05 * l * k), s(S, E, .92, .02 * l * k)], [.3, 1, .4]); M.r([E - bi * .09 * k - u * .10, E - bi * .05 * k, E - bi * .08 * k + v * .10], .8)
        M.r([s(E, W, .10, .05 * l * k), s(E, W, .42, .07 * l * k), s(E, W, .80, .02 * l * k)], [.4, 1, .3])
    return atan2(v[1], v[0])


def mao(M, W, a, tipo='punho', z=.022, cor=None, k=1., vira=False):
    """A hand from the wrist W, the forearm coming at the angle a; the thumb is on the left of the way it goes (vira: on the right).
    punho: closed on a shaft that runs across it · aberta: the fingers together, the thumb apart · leve: held out, palm up · dedos: spread."""
    H = M.em(W[0], W[1], k * 1.08, a); s = -1 if vira else 1; q = lambda p: [(x, y * s) for x, y in p]; c = cor or M.e['pele']
    if tipo == 'punho':
        H.f(cv(q([(-.07, .11), (.08, .22), (.30, .27), (.44, .22), (.47, 0), (.44, -.22), (.28, -.28), (.08, -.22), (-.07, -.11)]), 6), c, z, .006, .02)
        for i in range(4):
            y = -.205 + i * .128; r = .070; x1 = .485 + (.015 if i == 2 else 0) - (.03 if i == 0 else 0); H.f(mo.fita(N2(q([(.17, y - .012), (.30, y + .008), (x1 - .06, y)])), [2 * r * .86, 2 * r, 2 * r * .95]), c, z + .003, .007, .010)
        H.f(mo.fita(ab(q([(.02, .13), (.17, .185), (.30, .10), (.33, .02)]), 6), [.15, .155, .135, .115]), c, z + .006, .007, .012); H.r(q([(.300, .02), (.335, .03), (.345, .07)]), .6)
    elif tipo in ('aberta', 'leve'):
        d = -.10 if tipo == 'aberta' else .16
        H.f(mo.fita(ab(q([(.06, .06), (.20, .22), (.36, .34), (.47, .37)]), 6), [.17, .165, .135, .09]), c, z - .001, .006, .014)
        H.f(cv(q([(-.07, .11), (.10, .19), (.34, .19), (.48, .15), (.48, -.17), (.30, -.20), (.10, -.18), (-.07, -.11)]), 6), c, z, .007, .024)
        for i, (y, L_) in enumerate(((-.135, .30), (-.050, .37), (.038, .40), (.122, .36))):
            H.f(mo.fita(ab(q([(.40, y), (.40 + L_ * .5, y + d * .10), (.40 + L_, y + d * .42)]), 6), [.092, .096, .062]), c, z + .001 * i, .006, .010)
        H.r(q([(.10, .10), (.24, .05), (.30, -.10)]), .7)
    else:
        H.f(mo.fita(ab(q([(.04, .04), (.16, .24), (.25, .43)]), 6), [.17, .16, .10]), c, z - .001, .006, .014); H.f(cv(q([(-.07, .11), (.10, .19), (.36, .19), (.46, .10), (.44, -.17), (.28, -.21), (.10, -.18), (-.07, -.11)]), 6), c, z, .007, .024)
        for i, (y, a_, L_) in enumerate(((-.15, -.50, .32), (-.055, -.16, .42), (.045, .10, .44), (.13, .38, .38))): u = N2([cos(a_), sin(a_)]); p = N2([.38, y]); H.f(mo.fita(N2(q([p, p + u * L_ * .5, p + u * L_])), [.10, .098, .062]), c, z + .001 * i, .006, .010)
        H.r(q([(.08, .10), (.22, .06), (.30, -.10)]), .7)
    return H


def pega(M, S, G, haste, lado=1, a=1.28, b=1.08, z=.016, cor=None, k=1., inv=False, vira=False, nu=True):
    """An arm that holds a shaft at G (the shaft runs at the angle haste): the wrist, then the elbow, are found. → elbow, wrist, the hand's angle."""
    S, G = N2(S), N2(G); n = N2([sin(haste), -cos(haste)]); n = n if (G - S) @ n >= 0 else -n; n = -n if inv else n; h = atan2(n[1], n[0]); W = G - n * .27 * k * 1.08
    E, W = dobra(S, W, a * k, b * k, lado); braco(M, S, E, W, z, cor, k, nu); u = N2([cos(haste), sin(haste)]); mao(M, W, h, 'punho', z + .004, cor, k, (n[0] * u[1] - n[1] * u[0] < 0) ^ vira); return E, W, h


# ------------------------------ the head ------------------------------
FACE = [(.10, .94), (.27, .90), (.350, .79), (.385, .685), (.425, .60), (.482, .505), (.500, .455), (.470, .420), (.415, .405), (.428, .375), (.462, .345), (.452, .312),
        (.418, .295), (.446, .268), (.440, .232), (.400, .205), (.412, .150), (.405, .075), (.340, .012), (.235, -.005), (.10, .045), (-.02, .13), (-.09, .28)]


def _cacho(H, P, larg, cor, z, ondas=0, rc=None, ln=.8):
    """A lock of hair along a line, its own strands in it."""
    P = ab(P, 8); H.f(mo.fita(P, larg, (1, 1)), cor, z, .006, .012, ln=ln, lc=rc)
    for o in ((-.22, .22) if ondas == 0 else (0,)):
        d = np.gradient(P, axis=0); d /= np.maximum(np.hypot(*d.T)[:, None], 1e-9); W = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(larg)), larg); H.r((P + np.stack([-d[:, 1], d[:, 0]], 1) * (W * o)[:, None])[2:-3], .55, rc, reta=True)


def olho(H, x=.235, y=.575, k=1., olha=0., cor=BRANCO, iris='#1a120e', aro=None, abaixo=0., brava=False):
    """The eye of the vases, half from the front in a face from the side: long, its inner corner drawn down, the round of it touching the upper lid."""
    e = H.em(x, y, k); ln = H.e['risco']; esc = '#17100d'; al = cv([(-.150, -.014), (-.075, .044), (.02, .060), (.095, .022), (.155, -.034), (.07, -.056), (-.05, -.052)], 7)
    e.f(al, cor, .0385, .004, .02, 1., ln); r = .064
    with e.dentro(al): cx, cy = .026 + olha, .010 - abaixo; e.m(bola(cx, cy, r), iris); aro and e.r(bola(cx, cy, r * .70, n=18), .7, aro, 0, reta=True); e.m(bola(cx + .014, cy + .020, r * .22), '#fff3dc')
    if ln != esc: e.r([(-.20, -.012), (-.09, .064), (.03, .086), (.12, .040), (.180, -.040)], [.5, 1.3, 1.4, .8], ln)
    else: e.r([(-.22, -.022), (-.085, .052), (.025, .070), (.110, .030), (.168, -.038)], [.6, 2.4, 2.6, 1.2], ln)
    b = [(-.20, .115), (-.08, .185), (.05, .180), (.155, .110)] if not brava else [(-.21, .190), (-.08, .200), (.05, .140), (.150, .060)]
    e.r(b, [.6, 2.0, 2.0, .7], ln)


def rosto(M, x, y, k=1., g=0., vira=False, z=.026, cabelo='longo', barba='', fita=None, pele=None, cor_cab=None, olha=0., brava=False, boca=0., cor_barba=None, nariz=0.,
          idade=0., brinco=None, orelha=True, aro=None, chapado=False, pesc=None, grosso=.27):
    """A head from the side, looking right, one head high, its chin at y = 0 and its ear near x = 0. → the Mao of the head (its measures).
    cabelo: longo (locks on the nape) curto (small curls) coque nenhum · barba: '' ponta (jutting) longa curta. pesc: where the neck is set between the shoulders."""
    H = M.em(x, y, k, g, vira, z); e = H.e; p = pele or e['pele']; cc = cor_cab or e['cabelo']; rc = e['cab_risco']; cb = cor_barba or cc; dn = nariz * .03
    if pesc is not None: pescoco(M, H, pesc, grosso * k, p, z - .004)
    F = [(a + (dn if .40 < b < .62 and a > .41 else 0), b) for a, b in FACE] + [(-.14, .50), (-.10, .78), (0, .90)]; H.f(cv(F, 5), p, .0, .012, .05)
    H.r([(.420, .392), (.392, .408), (.392, .442), (.412, .462)], .9); a = boca * .02                      # (the wing of the nose, the lips)
    if boca > 0: H.f(cv([(.455, .322), (.34, .318), (.30, .295), (.35, .262), (.448, .272)], 5), '#5a1a1c', .001, .002, .01, .8)
    else: H.r([(.432, .306), (.360, .303), (.312, .288 + a)], [1.3, 1.3, .6])
    if idade: H.r([(.375, .425), (.330, .375), (.310, .32)], [.4, .9, .3]); H.r([(.12, .50), (.20, .478), (.29, .492)], .6); H.r([(.27, .80), (.32, .775), (.345, .785)], .6)
    olho(H, olha=olha, brava=brava, aro=aro)
    if barba:
        pt = {'ponta': [(.505, .02), (.53, -.16), (.40, -.22), (.17, -.16)], 'longa': [(.47, -.02), (.47, -.26), (.36, -.52), (.20, -.42), (.06, -.20)], 'curta': [(.445, .06), (.41, -.055), (.28, -.085), (.12, -.03)]}[barba]
        B = [(-.10, .56), (-.03, .50), (.03, .40), (.12, .335), (.22, .345), (.30, .372), (.40, .392), (.445, .372), (.435, .345), (.36, .335), (.315, .305), (.33, .255), (.385, .225), (.430, .200), (.460, .150)] + pt + [(-.02, .02), (-.12, .20)]
        H.f(cv(B, 6), cb, .004, .008, .03, lc=rc); tip = N2(pt[1 if barba != 'longa' else 2])
        for i in range(9):                                            # (its strands: from the cheek to the point)
            t = i / 8; o = N2([(-.055), .44]) * (1 - t) + N2([.40, .205]) * t; o = o + N2([0, -.075 * sin(pi * t)]); f = tip * (.55 + .35 * t) + N2([-.02, .0]) * (1 - t) + N2([(-.10 + .10 * t), .10 * (1 - t) + .02]); m = (o + f) / 2 + N2([-.03, -.02])
            H.r([o, m + N2([.018, 0]), m * .4 + f * .6 - N2([.014, 0]), f], [.5, .95, .8, .3], rc)
        H.r([(.425, .372), (.36, .378), (.28, .345), (.235, .29)], [1.1, 1.3, 1., .4], rc)
    if cabelo and cabelo != 'nenhum':
        fr = [(.335, .845), (.300, .735), (.215, .715), (.130, .690), (.060, .640), (.035, .54), (-.02, .50)]
        top = [(.27, .955), (.12, 1.045), (-.08, 1.055), (-.27, .975), (-.41, .80), (-.455, .60), (-.40, .42)]; nuca = {'longo': [(-.30, .28), (-.16, .26)], 'curto': [(-.33, .27), (-.20, .20), (-.10, .28)], 'coque': [(-.31, .36), (-.16, .34)]}[cabelo]
        if cabelo == 'longo':
            for i, (x0, dx) in enumerate(((-.36, -.28), (-.29, -.17), (-.21, -.09), (-.13, -.02))): _cacho(H, [(x0, .52), (x0 + dx * .35 - .03, .26), (x0 + dx * .55 + .03, .02), (x0 + dx * .85 - .02, -.22), (x0 + dx, -.44 + .05 * i)], [.13, .135, .12, .10, .03], cc, .003 + .002 * i, 1, rc)
        if cabelo == 'coque': H.f(cv([(-.38, .80), (-.56, .86), (-.70, .76), (-.70, .60), (-.56, .52), (-.38, .56)], 6), cc, .001, .010, .03, lc=rc); [H.r([(-.40, .78 - i * .06), (-.55, .80 - i * .07), (-.68, .70 - i * .03)], .7, rc) for i in range(4)]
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
                for i in range(6): t = i / 5; q = N2([.31 - .31 * t, .775 - .16 * t - .04 * sin(pi * t)]); H.r(mo.espiral(q[0], q[1], .044, .010, 2.2, 1.35, 16), .75, rc, reta=True)
                for i in range(4): t = i / 3; H.r([(-.06 - .10 * t, .66), (-.10 - .09 * t, .52), (-.10 - .07 * t, .36)], [.4, .8, .5], rc)
    if orelha: H.f(cv([(-.035, .60), (.035, .625), (.060, .56), (.035, .47), (.0, .425), (-.035, .47)], 6), p, .009, .006, .02); H.r([(-.012, .575), (.030, .582), (.022, .52), (-.002, .50)], .7)
    if brinco: H.f(bola(.005, .375, .035, .045), brinco, .010, .006, .01, metal=brinco == 'ouro')
    if fita: H.f(mo.fita(ab([(.355, .800), (.18, .828), (-.06, .805), (-.28, .735), (-.452, .640)], 8), .070, (0, 0)), None if fita == 'ouro' else fita, .009, .004, .01, metal=fita == 'ouro')
    return H


def pescoco(M, H, base, larg=.27, cor=None, z=.020):
    """The neck, from inside the head H down to the base between the shoulders, where it widens."""
    c = _de(M, H, [(.02, .30)])[0]; b = N2(base); d = _uni(c - b); n = N2([d[1], -d[0]]); l = hypot(*(c - b)); q = lambda t, w: b + d * l * t + n * w * larg
    M.f(cv([q(-.10, 1.9), q(.18, 1.15), q(.55, .95), q(1., 1.0), q(1.1, 0), q(1., -1.0), q(.55, -.98), q(.18, -1.2), q(-.10, -1.9), q(-.25, 0)], 6), cor or M.e['pele'], z, .010, .03)
    M.r([q(.75, -.35), q(.40, .10), q(.10, .45)], [.3, 1.1, .5]); M.r([q(.04, .55), q(-.02, 1.0), q(.02, 1.5)], [.3, 1, .3])


# ------------------------------ cloth ------------------------------
def pano(M, A, B, n=7, cores=None, z=.010, zig=.05, barra=None, cruz=None, fim=None, red=.005, N=22, passo_z=.0016, barriga=0.):
    """A pleated cloth between two edges A and B (each a line of points, from where it hangs to its hem): n pleats, their hem a zigzag of folds.
    cores: the colours of the pleats, in turn; barra: the colour of its border; cruz: of the little crosses strewn on it; fim(s) → how long each part is (1: whole)."""
    re = lambda P: (lambda Q: np.stack([np.interp(np.linspace(0, 1, N), np.linspace(0, 1, len(Q)), Q[:, i]) for i in (0, 1)], 1))(ab(P, 10)); A, B = re(A), re(B); cores = cores or [M.e['pano'], M.e['pano2']]
    comp = np.hypot(*(A[-1] - A[0])) * .5 + np.hypot(*(B[-1] - B[0])) * .5; fim = fim or (lambda s: 1.); d = np.gradient(A * .5 + B * .5, axis=0)
    def P(s, t): t = np.clip(t, 0, 1.2); i = np.linspace(0, 1, N); C = A * (1 - s) + B * s + np.stack([-d[:, 1], d[:, 0]], 1) * (barriga * sin(pi * s) * N * np.sin(i * pi * .9))[:, None] / 10; return np.stack([np.interp(t, i, C[:, j]) + (0 if np.ndim(t) else max(t - 1, 0) * (C[-1, j] - C[-3, j]) * (N - 1) / 2) for j in (0, 1)], -1)
    zg = zig / max(comp, 1e-6); E = [fim(j / n) - (zg if j % 2 else 0.) for j in range(n + 1)]
    for j in range(n):
        s0, s1 = j / n, (j + 1) / n; t0, t1 = np.linspace(0, E[j], N), np.linspace(0, E[j + 1], N); f = np.vstack([P(s0, t0), P(s1, t1)[::-1]]); c = cores[j % len(cores)]; larg = np.hypot(*(P(s1, .7) - P(s0, .7))) * M.L.k
        M.f(f, c, z + (passo_z if j % 2 == 0 else 0), red, max(.004, larg * .5), .9)
        with M.dentro(f):
            if barra:
                for a, b in ((.030, 5.0), (.085, 1.6)): q = [P(s0 - .02, E[j] - a * .9 / max(comp, .5)), P(s1 + .02, E[j + 1] - a * .9 / max(comp, .5))]; M.r(q, [b, b], barra, .2, reta=True)
            if cruz and j % 2 == 0:
                m = max(1, int(comp / .26))
                for i in range(m): q = P((s0 + s1) / 2, (i + .6) / m * (E[j] - .15 / max(comp, .5))); r = .030; [M.r([q - a, q + a], .75, cruz, .2, reta=True) for a in (N2([r, 0]), N2([0, r]))]


def ao_longo(P, S):
    """Points told as (how far along a line, how far to its left) → where they are."""
    P = N2(P); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); d = np.gradient(P, axis=0); d /= np.maximum(np.hypot(*d.T)[:, None], 1e-9); S = N2(S); i = lambda q: np.interp(S[:, 0], s, q)
    return np.stack([i(P[:, 0]) - i(d[:, 1]) * S[:, 1], i(P[:, 1]) + i(d[:, 0]) * S[:, 1]], 1)


def bordado(M, P, tipo='zig', h=.08, cor=None, w=.9, passo=None):
    """A border along a line: zig (the saw) pontos chave (the key) onda (the running wave) linguas (tongues) risco (two lines)."""
    P = N2(P) if len(P) > 12 else ab(P, 10); L_ = float(np.hypot(*np.diff(P, axis=0).T).sum()); passo = passo or h * 1.3; n = max(1, int(round(L_ / passo))); u = L_ / n
    if tipo == 'zig': M.r(ao_longo(P, [(i * u / 2, h * (i % 2)) for i in range(2 * n + 1)]), [w, w], cor, .3, reta=True)
    elif tipo == 'pontos': [M.ponto(*ao_longo(P, [((i + .5) * u, h / 2)])[0], w * 1.6, cor) for i in range(n)]
    elif tipo == 'chave':
        for i in range(n): x = i * u; M.r(ao_longo(P, [(x + a * u, b * h) for a, b in ((0, 0), (0, 1), (.78, 1), (.78, .28), (.36, .28), (.36, .62), (.52, .62))] ), [w, w], cor, .3, reta=True); M.r(ao_longo(P, [(x, 0), (x + u, 0)]), [w, w], cor, .3, reta=True)
    elif tipo == 'onda':
        for i in range(n): x = i * u; e = mo.espiral(x + u * .58, h * .55, h * .42, h * .08, 2.6, -1.25, 18); M.r(ao_longo(P, np.vstack([[(x, 0), (x + u * .12, h * .3)], e])), [w, w * 1.3, w * .8], cor, .3, reta=True)
    elif tipo == 'linguas':
        for i in range(n): x = (i + .5) * u; M.m(ao_longo(P, np.vstack([[(x - u * .32, h)], [(x - cos(a) * u * .32, h * .35 - sin(a) * h * .35) for a in np.linspace(0, pi, 7)], [(x + u * .32, h)]])), cor or M.e['risco'])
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
    M.f(cv([(.42, .16), (.30, .20), (.05, .16), (-.18, .02), (-.36, -.08), (-.30, -.16), (-.06, -.17), (.18, -.12), (.36, .02)], 7), c['corpo'], .004, .008, .05); escamas_em(M.L, cv([(.26, .14), (.05, .13), (-.18, .0), (-.32, -.09), (-.06, -.15), (.18, -.09)], 7), (-.34, -.18, .30, .18), .072, e['risco'], M.w * .6)
    asa(M.L, (.06, .08), (-.10, .56), (-.30, 1.12), (pi - .25, 1.75), (.40, .66, .66), (6, 8), q, M.z + .006, .95, ln)
    M.f(cv([(.30, .02), (.28, .18), (.38, .29), (.50, .30), (.575, .22), (.55, .14), (.44, .08)], 6), c['cabeca'], .012, .006, .02); [M.r([(.33 + i * .035, .06 + i * .02), (.37 + i * .03, .13 + i * .015)], .7) for i in range(3)]
    M.f(cv([(.545, .245), (.63, .235), (.675, .17), (.655, .09), (.625, .145), (.545, .145)], 6), c['bico'], .014, .004, .01, metal=c['bico'] == 'ouro'); M.ponto(.505, .225, 2.4, '#17110e'); M.r([(.45, .26), (.51, .268), (.56, .245)], 1.4)
    for x in (-.02, .10): M.f(mo.fita(ab([(x, -.13), (x + .05, -.24), (x + .03, -.32)]), [.09, .06, .035]), c['corpo'], .002, .004, .01); [M.r([(x + .03, -.31), (x + .03 + d, -.40), (x + .05 + d * 1.3, -.44)], 2., '#e9b45c', .2) for d in (-.05, .02, .08)]


def raio(M, comp=2.0, seed=1, atras=1.):
    """The bolt the Cyclopes forged: a grip, at each end three tongues of gold that open, and between them the jagged fire. Along x, its middle at the origin."""
    gl = '#4a2a10'; r = np.random.default_rng(seed)
    for s, cc in ((1, comp), (-1, comp * atras)):
        L = M.em(0, 0, 1, 0, s < 0)
        for d, a in ((.30, .20), (-.30, -.20), (0, 0)):               # (the jagged fire)
            n = 6; P = [(.35 + i * (cc * (1.12 if d == 0 else .96) - .35) / n, d * .3 + a * (i / n) * cc * .55 + (.085 if i % 2 else -.085) * (1 if i < n else 0)) for i in range(n + 1)]
            L.f(mo.fita(N2(P), [.16, .13, .10, .012], (0, 0)), None, .004, .004, .010, .7, gl, metal=True)
        for d in (1, -1): L.f(mo.fita(ab([(.10, d * .05), (.34, d * .20), (.62, d * .30), (.86, d * .24), (1.02, d * .08)], 8), [.10, .20, .16, .09, .01], (1, 0)), None, .008, .006, .016, .8, gl, metal=True)
        L.f(mo.fita(ab([(.05, 0), (.4, 0), (.75, .0), (1.12, 0)], 8), [.12, .23, .15, .01], (1, 0)), None, .012, .007, .02, .8, gl, metal=True); L.r([(.18, 0), (.95, 0)], 1., gl)
        for x in (.10, .17): L.f(mo.fita([(x, -.14), (x, .14)], .055), None, .014, .004, .008, .8, gl, metal=True)


def brilho(T, x, y, r, cor, n=7, a=.16):
    """A glow on the glaze."""
    for i in range(n): T.mancha(bola(x, y, r * (1 - i / n), n=48), cor, a)


def nuvem(M, voltas, cor=None, z=.004, corpo=None, rc=None, ouro=False):
    """Clouds as the painters curl them: each a volute (x, y, r, how much it winds, which way): a dark round, and the ribbon that rolls up in it."""
    for x, y, r, v, s in voltas:
        M.f(bola(x, y, r, n=44), corpo or mix(cor or M.e['pele'], '#1a100c', .72), z, .006, r * M.L.k * .5, lc=rc); P = mo.espiral(x, y, r * .86, r * .13, (-.2 if s > 0 else pi + .2), v * s)
        M.f(mo.fita(P, [r * .30, r * .34, r * .27, r * .17, r * .20]), cor or M.e['pele'], z + .003, .005, .012, .8, rc, metal=ouro); z += .0009


FAZ = {}


# ------------------------------ ZEUS: the whole weight of the king of Olympus behind the bolt ------------------------------
def zeus():
    T = fundo(5, negro=True, foco=(.30, .66), raio=.62); M = Mao(T.em(0, 0, .125), RUBRA); brilho(T, .31, .775, .36, '#7a3c12', 9, .13)
    for i in range(26):                                               # (the light that leaves the bolt)
        a = .24 + (i + .5) * 2 * pi / 26; u = N2([cos(a), sin(a)]); M.r([N2([2.5, 6.2]) + u * (1.3 + .2 * (i % 2)), N2([2.5, 6.2]) + u * (2.0 + 1.0 * (i % 2))], [.3, 1.5, .3], '#d99a45', 0, reta=True, alfa=.6)
    vin, vin2, g, ouro = '#84222a', '#571520', '#e9b757', 'ouro'
    nuvem(M, [(6.0, 2.35, .60, 1.6, 1), (5.35, 1.55, .66, 1.7, -1), (6.3, 1.25, .62, 1.6, 1), (.05, 2.0, .55, 1.6, -1)], '#8d5a34', .000, '#24160f', '#17110e')
    pano(M, [(2.35, 4.75), (1.7, 4.45), (1.15, 4.45), (.70, 4.85), (.25, 4.80)], [(2.35, 3.2), (1.85, 2.75), (1.35, 2.85), (.75, 2.45), (.30, 2.62)], 7, [vin, vin2], .004, .26, g)
    perna(M, (2.45, 2.35), (1.62, 1.22), (.52, .80), -.55, .006); perna(M, (2.88, 2.35), (4.30, 2.10), (4.40, .74), 0, .012, calca='#7a3b1a')
    pano(M, [(2.24, 3.05), (1.91, 2.45), (1.78, 1.85)], [(3.14, 3.0), (3.78, 2.62), (4.08, 2.02)], 11, [BRANCO, '#cdb48a'], .016, .16, vin, '#a8452c', lambda s: 1 - .20 * sin(pi * s))
    pano(M, [(2.08, 4.62), (2.16, 4.0), (2.24, 3.45), (2.26, 2.98)], [(3.58, 4.50), (3.53, 3.95), (3.26, 3.45), (3.12, 2.95)], 9, [BRANCO, '#d9c49c'], .018, 0)
    M.f(mo.fita(ab([(2.20, 3.03), (2.66, 2.95), (3.18, 2.99)]), .19, (0, 0)), None, .022, .005, .012, metal=True); bordado(M, [(2.26, 2.99), (2.68, 2.91), (3.14, 2.95)], 'zig', .08, '#5a3410', .9)
    # the arm that is sent before, and the eagle
    aguia(M.em(5.12, 5.38, 1.16, .06, z=.010), dict(rem='#b8622c', ponta='#4a2214'))
    braco(M, (3.50, 4.38), (4.52, 4.05), (5.30, 4.22), .022); M.f(mo.fita([(5.10, 4.29), (5.16, 4.05)], .12, (0, 0)), None, .027, .005, .01, metal=True); mao(M, (5.32, 4.22), .30, 'aberta', .026)
    pano(M, [(3.30, 4.55), (3.75, 4.3), (4.25, 4.12)], [(3.10, 4.2), (3.65, 3.3), (4.20, 2.70)], 5, [vin, vin2], .026, .16, g)
    M.f(mo.fita(ab([(2.15, 4.72), (2.75, 4.50), (3.42, 4.54), (4.25, 4.16)]), [.10, .30, .30, .12]), vin, .030, .006, .02); M.r([(2.3, 4.72), (2.8, 4.50), (3.4, 4.54), (4.0, 4.32)], 1.4, g)
    H = rosto(M, 3.20, 4.86, 1.12, -.08, z=.034, barba='ponta', brava=True, pesc=(2.86, 4.55)); C = [(.36, .80), (.18, .835), (-.06, .81), (-.28, .74), (-.45, .645)]
    for i in range(9):                                                # (the wreath of gold)
        q = ab(C, 8)[3 + i * 3]; [H.f(mo.poe(cv([(0, 0), (.07, .035), (.16, 0), (.07, -.035)], 5), q[0], q[1], pi - .45 * d - .28 * i / 9 * -1.2), None, .012 + .0004 * i, .003, .006, .6, '#4a2a10', metal=True) for d in (-1.3, 1.3)]
    # the arm that throws
    B = (1.60, 6.02); a = .23; raio(M.em(B[0], B[1], 1.0, a, z=.022), 2.65, 2, .54); pega(M, (2.22, 4.55), B, a, 1, z=.026)
    nuvem(M, [(1.15, .12, .46, 1.6, -1), (2.8, .04, .46, 1.6, -1), (3.55, -.02, .42, 1.6, 1), (.38, .30, .54, 1.7, 1), (1.95, .20, .52, 1.7, 1), (4.45, .02, .46, 1.6, -1), (5.3, .22, .56, 1.7, 1), (6.15, .15, .52, 1.6, -1)], '#f0d3a2', .013, '#a35a2c', '#17110e')
    return fecha(T)


FAZ['zeus'] = zeus


def _prova():
    """The kit on one sheet, only to look at."""
    T = fundo(3); M = Mao(T.em(.16, .56, .24), NEGRA); rosto(M, 0, 0, cabelo='longo', barba='ponta', fita=VINHO2, cor_barba=VINHO)
    M = Mao(T.em(.55, .58, .24), NEGRA); rosto(M, 0, 0, cabelo='curto', barba='', fita='ouro', brava=True)
    M = Mao(T.em(.16, .22, .20), dict(NEGRA, risco='#1c1411')); rosto(M, 0, 0, cabelo='coque', pele=BRANCO, fita=VINHO2, brinco='ouro')
    M = Mao(T.em(.40, .30, .13), NEGRA); perna(M, (.5, .9), (1.6, .3), (1.1, -1.2)); E, W, h = pega(M, (2.0, .8), (2.7, .2), 1.9, 1); haste(M, (2.3, 1.5), (3.0, -1.2)); pega(M, (2.0, .8), (2.7, .2), 1.9, 1)
    braco(M, (-.2, 0), (-.9, -.7), (-.3, -1.5)); mao(M, (-.3, -1.5), -1, 'aberta'); mao(M, (2.0, -1.4), 0.2, 'leve')
    return fecha(T)


if '_prova' in sys.argv: FAZ['_prova'] = _prova
if __name__ == '__main__': banca('grego', FAZ)
