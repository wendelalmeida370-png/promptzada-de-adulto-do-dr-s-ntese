# classico_fim_corpo: the figure bench of the finisher — the inlay sheet of classico_moldura that also answers to the doors of classico_a (its hands,
# vines, rows, wings), and on it limbs with joints, robes whose folds are born at one point, a lion, the sea, a ship.
from classico_c import *
from classico_moldura import _anel, _canto
import classico_a as DA

GRAO = dict(betume='', ouro='ouro', concha='concha', nacar='concha', lapis='lapis', corn='pedra', faianca='pedra', malaq='pedra', pele='concha', pedra='pedra')


# ------------------------------ one sheet for both kits ------------------------------
class Mesa(Embutido):
    """The Embutido of classico_moldura with the doors of classico_a's (pc, gr, modela, volume, sombra inside a shape)."""
    def em(s, x, y, k=1., g=0., vira=False): return Fig(s, x, y, k, g, vira)

    def pc(s, a, cor, z=.006, red=.0030, omb=.010, fio=.0027, vol=0., mat=None, til=1., larg=.012, **k):
        m = GRAO.get(mat or DA.PEDRAS.get(cor if isinstance(cor, str) else cor and cor[0], 'pedra'), 'pedra')
        p = s.peca(a, cor, z, m, fio, tomba=.03 * til, red=red, omb=omb, **k)
        if vol: s.volume(p, vol, larg)
        return p

    def forma(s, *a, mat='', **k): return Embutido.forma(s, *a, mat=mat if mat in MATS else GRAO.get(mat, 'pedra'), **k)

    def volume(s, a, k=.4, w=.012, cor='#3a1c10', luz='#fff6e0'):
        """The round of a thing: its shade gathers inside the edge away from the flame, a breath of light on the other."""
        p = s._p(a); e = skia.Path(p); e.offset(-w * .45, w * .55); f = skia.Path(p); f.offset(w * .50, -w * .60)
        with s.dentro(p): s._borda(e, cor, k, w * .55, w * 1.15); s._borda(f, luz, k * .35, w * .5, w * .8)

    def _borda(s, path, cor, alfa, r, traco):
        q = s._tinta(cor); q.setAlphaf(float(alfa)); q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, float(r))); q.setStyle(skia.Paint.kStroke_Style)
        q.setStrokeWidth(float(traco)); s.cs[0].drawPath(path, q)

    def gr(s, pts, w=.0017, cor=BETUME, cava=.55, alfa=.9): s.linha(pts, w, cor, cava, alfa=alfa)


class Fig(Canto):
    def pc(s, a, cor, z=.006, **k): return s.T.pc(s.p(a), s._cor(cor), z + s.z0, **k)
    def gr(s, pts, w=.0017, cor=BETUME, cava=.55, alfa=.9): s.T.gr(s.p(pts), w, cor, cava, alfa)
    def volume(s, a, k=.4, w=.012, **q): s.T.volume(s.p(a), k, w, **q)
    def modela(s, a, dz, r=.05, so=None): s.incha(a, dz, r)
    def sombra(s, a, cor, alfa=.4, r=.02, so=None):
        if so is None: return Canto.sombra(s, a, cor, alfa, r)
        with s.dentro(so): Canto.sombra(s, a, cor, alfa, r)
    def em(s, x, y, k=1., g=0., vira=False): L = Canto.em(s, x, y, k, g, vira); L.__class__ = Fig; return L


def rumo(a, b): d = np.subtract(b, a); return atan2(d[1], d[0])


# ------------------------------ limbs ------------------------------
def segmento(L, A, B, wa, wb, cor, z, mat='concha', bojo=(.14, .06), onde=.34, sombra=None, lado=1, red=.008, omb=.022, fio=.0036, ponta=(.35, .35)):
    """One bone's length of a body from A to B, wa and wb its half widths: a muscle on each side (bojo: how far it stands out, in lengths), its ends round."""
    A, B = np.array(A, float), np.array(B, float); d = B - A; c = hypot(*d); d /= c; n = np.array([-d[1], d[0]]) * lado
    e = lambda t, w: A + d * c * t + n * w
    P = [e(-ponta[0] * wa / c, 0), e(0, wa * .86), e(onde * .5, wa + bojo[0] * c * .7), e(onde, wa * .8 + wb * .2 + bojo[0] * c), e(.72, wb * 1.02 + bojo[0] * c * .35), e(1, wb * .92),
         e(1 + ponta[1] * wb / c, 0), e(1, -wb * .92), e(.70, -wb * 1.02 - bojo[1] * c * .4), e(onde, -wa * .8 - wb * .2 - bojo[1] * c), e(0, -wa * .9)]
    f = cv(P, 8); L.peca(f, cor, z, mat, fio, tomba=0, red=red, omb=omb)
    if sombra:
        with L.dentro(f): L.sombra(mo.fita([A - n * wa * .9, (A + B) / 2 - n * (wa + wb) * .46, B - n * wb * .9], [wa * .7, (wa + wb) * .36, wb * .7]), sombra, .55, (wa + wb) * .14)
    return f


def braco_nu(L, S, E, W, w, pele, z=.018, lado=1, cor=None, fio=.0034):
    """A bare arm: upper arm, forearm over it, the crease of the elbow; w: half widths at shoulder, elbow, wrist."""
    c, s, sg = cor or PELE[pele]; S, E, W = (np.array(q, float) for q in (S, E, W)); up = une(cv([tuple(q) for q in _osso(S, E, w[0], w[1], .10, .05, lado)], 8), cv([tuple(q) for q in
        _osso(E, W, w[1] * 1.02, w[2], .12, .03, -lado)], 8), bola(*E, w[1] * .98))
    L.peca(up, c, z, 'concha', fio, tomba=0, red=.0075, omb=float(w[1] * L.k * .95))
    n1, n2 = (np.array([-(b - a)[1], (b - a)[0]]) / hypot(*(b - a)) for a, b in ((S, E), (E, W))); lz = -1 if n1[1] > 0 else 1; l2 = -1 if n2[1] > 0 else 1
    with L.dentro(up):
        L.sombra(mo.fita(ab([S + n1 * lz * w[0] * .75, E + (n1 * lz + n2 * l2) * w[1] * .45, W + n2 * l2 * w[2] * .85], 8), [w[0] * .7, w[1] * .7, w[2] * .7]), s, .60, w[1] * .32)
        v, u = E - S, W - E; t = 1 if v[0] * u[1] > v[1] * u[0] else -1; m = (n1 + n2) / 2 * t
        L.risca(ab([E + m * w[1] * 1.0, E + m * w[1] * .55 - (W - E) * .02, E + m * w[1] * .15 + (E - S) * .03], 6), [w[1] * .02, w[1] * .10, w[1] * .02], mix(s, BREU, .2), .35)
    L.incha(mo.fita([S * .75 + E * .25, S * .4 + E * .6], [w[0] * .7, w[0] * .9, w[0] * .5]), .0028, w[0] * .4); L.incha(mo.fita([E * .85 + W * .15, E * .5 + W * .5], [w[1] * .8, w[1] * .5]), .0024, w[1] * .4)
    return up


def _osso(A, B, wa, wb, b1, b2, lado):
    d = B - A; c = hypot(*d); d = d / c; n = np.array([-d[1], d[0]]) * lado; e = lambda t, w: A + d * c * t + n * w
    return [e(-wa * .7 / c, 0), e(-wa * .3 / c, wa * .75), e(.16, wa + b1 * c * .5), e(.36, wa * .75 + wb * .25 + b1 * c), e(.72, wb * 1.04 + b1 * c * .30), e(1, wb), e(1 + wb * .4 / c, 0), e(1, -wb),
            e(.7, -wb * 1.03 - b2 * c * .4), e(.36, -wa * .75 - wb * .25 - b2 * c), e(.1, -wa * .98)]


def manga(L, S, E, w, cor, z, dobras=3, escuro=None, barra_=None, boca=1.25, mat='pedra'):
    """A sleeve that falls from the shoulder S to just past E: folds from the shoulder, a border at its mouth."""
    S, E = np.array(S, float), np.array(E, float); d = E - S; c = hypot(*d); d /= c; n = np.array([-d[1], d[0]]); esc = escuro or mix(cor, '#1a0f0a', .55); e = lambda t, v: S + d * c * t + n * v
    P = cv([e(-.22, 0), e(-.10, w * .85), e(.25, w * 1.12), e(.7, w * boca * 1.02), e(1.0, w * boca), e(1.04, 0), e(1.0, -w * boca), e(.7, -w * boca * 1.02), e(.25, -w * 1.1), e(-.10, -w * .85)], 7)
    L.peca(P, cor, z, mat, .0036, tomba=0, red=.009, omb=.028)
    with L.dentro(P):
        L.sombra(mo.fita([e(-.1, -w * .9 * np.sign(n[1] or 1)), e(1, -w * boca * .9 * np.sign(n[1] or 1))], [w * .5, w * .7]), esc, .55, w * .25)
        for i in range(dobras):
            v = (i + .5) / dobras * 1.7 - .85; Q = ab([e(-.02, v * w * .35), e(.45, v * w * .95), e(1.0, v * w * boca * 1.0)], 8); L.sombra(mo.fita(Q + n * w * .06, [w * .03, w * .16, w * .20]), esc, .5, w * .06)
            L.linha(Q, [w * .01, w * .045, w * .03], esc, .5); L.incha(mo.fita(Q - n * w * .13, [w * .06, w * .2, w * .22]), .0030, w * .09)
    if barra_:
        q = ab([e(.94, w * boca * 1.03), e(.985, 0), e(.94, -w * boca * 1.03)], 8); L.peca(mo.fita(q, w * .30, (0, 0)), barra_, z + .003, 'ouro' if barra_ == FOLHA_OURO else 'pedra', .0028, tomba=0, red=.004, omb=.008)
    return P


def tecido(L, P, cor, z, foco, pes, escuro=None, larg=.012, h=.0036, red=.010, omb=.030, mat='pedra', curva_=.0, alfa=.55, fio=.0040):
    """A robe or a mantle: the shape P, its folds born at foco (a point, or a line of two) and opening to the points pes at the hem."""
    esc = escuro or mix(cor, '#140a08', .60); q = L.peca(P, cor, z, mat, fio, tomba=0, red=red, omb=omb); F_ = np.asarray(foco, float).reshape(-1, 2); n = len(pes)
    with L.dentro(P):
        for i, p in enumerate(pes):
            a = F_[0] if len(F_) == 1 else F_[0] + (F_[1] - F_[0]) * i / max(1, n - 1); p = np.array(p, float); d = p - a; m = np.array([-d[1], d[0]]); Q = ab([a + d * .06, a + d * .5 + m * curva_, p], 9)
            v = m / max(hypot(*m), 1e-9); L.sombra(mo.fita(Q + v * larg * .5, [larg * .3, larg * 1.3, larg * 2.0]), esc, alfa, larg * .55); L.linha(Q, [larg * .06, larg * .26, larg * .20], esc, .6)
            L.incha(mo.fita(Q - v * larg * 1.1, [larg * .4, larg * 1.5, larg * 2.2]), h, larg * .7)
    return q


def bainha(L, pts, larg, cor, cores, z=.02, passo=None):
    """A border sewn along a hem: a band and its lozenges."""
    q = ab(pts, 10); L.peca(mo.fita(q, larg, (0, 0)), cor, z, 'ouro' if cor == FOLHA_OURO else 'pedra', .0030, tomba=0, red=.003, omb=.007); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))])
    n = max(2, int(s[-1] / (passo or larg * 1.05)))
    for i in range(n):
        u = (i + .5) / n * s[-1]; c = np.array([np.interp(u, s, q[:, k]) for k in (0, 1)]); a = rumo(*(np.array([np.interp(v, s, q[:, k]) for k in (0, 1)]) for v in (u - .002, u + .002)))
        L.peca(mo.poe([(-larg * .42, 0), (0, larg * .34), (larg * .42, 0), (0, -larg * .34)], c[0], c[1], a), cores[i % len(cores)], z + .002, 'ouro' if cores[i % len(cores)] == FOLHA_OURO else 'pedra', .0016,
               tomba=.03, red=.002, omb=.004)


def pe_sandalia(L, x, y, k, g=0., pele='mel', z=.026, vira=False):
    """A foot from the side, its heel at (0, 0), its toes to +x, k long: arch, ankle, two straps."""
    c, s, _ = PELE[pele]; F_ = L.em(x, y, k, g, vira)
    F_.peca(cv([(-.14, -.03), (.5, -.05), (1.02, -.04), (1.04, -.10), (.5, -.12), (-.14, -.10)], 5), '#7a4a24', z, 'pedra', .0026, tomba=0, red=.003, omb=.006)
    f = cv([(-.12, .02), (-.10, .20), (.02, .40), (.02, .62), (.30, .62), (.34, .40), (.58, .26), (.86, .17), (1.0, .08), (.96, -.02), (.62, -.03), (.42, .02), (.20, -.03), (-.04, -.04)], 7)
    F_.peca(f, c, z + .002, 'concha', .0030, tomba=0, red=.006, omb=.014)
    with F_.dentro(f): F_.sombra(cv([(.1, -.05), (.42, .08), (.7, -.02), (.4, -.1)], 5), s, .7, .05)
    for i in range(4): F_.risca(ab([(.80 + .045 * i, .150 - .030 * i), (.85 + .040 * i, .06 - .012 * i)], 4), .014, mix(s, BREU, .3), .7)
    for q in ([(.28, .43), (.40, .20), (.40, -.02)], [(.02, .44), (.16, .37), (.32, .44)], [(.66, .23), (.72, .10), (.70, -.02)]): F_.ouro(mo.fita(ab(q, 6), .070), z + .006, .0022, tomba=0, red=.003, omb=.005)


# ------------------------------ the sky and the sea ------------------------------
def faixas(T, y0, y1, passo, cor, comp=(.10, .26), z=0., mat='pedra', x0=-.02, x1=.82, onda=None, seed=1):
    """A quiet ground: long level plates, few seams. cor(x, y, rng) → a colour; onda(x, y) → how much the course rises there."""
    r = np.random.default_rng(seed); y = y0
    while y < y1:
        h = passo * r.uniform(.85, 1.15); x = x0 - r.uniform(0, comp[1])
        while x < x1:
            w = r.uniform(*comp); u = np.linspace(x, x + w, 8); f = (lambda a, b: b + onda(a, b)) if onda else (lambda a, b: np.full_like(a, b)); e = .0011
            P = np.vstack([np.stack([u, f(u, y + e)], 1), np.stack([u, f(u, y + h - e)], 1)[::-1]]); P[0, 0] += e; P[-1, 0] += e; P[7, 0] -= e; P[8, 0] -= e
            T.forma(P, cor(x + w / 2, y + h / 2, r), z, .0016, .007, mat=mat, tomba=.02); T.chao.append(len(T.niv) - 1); x += w
        y += h


def navio(L, vela=CONCHA, listra=CORNAL, remos=5, homens=4):
    """A small ship, one long, running to −x: a curled hull with an eye, a full sail, oars out."""
    for i in range(remos): x = -.26 + .13 * i; L.peca(mo.fita([(x, .10), (x + .10, -.17)], [.022, .016]), '#c79a62', .002, 'pedra', .0016, tomba=0); L.peca(bola(x + .105, -.18, .020, .045, .35, 10), '#c79a62', .002, 'pedra', .0016)
    L.peca(mo.fita([(.03, .10), (.01, .98)], .040), '#6b3f20', .003, 'pedra', .002, tomba=0)
    V = cv([(.36, .93), (.10, 1.0), (-.26, .95), (-.42, .74), (-.44, .52), (-.30, .34), (.02, .30), (.34, .36), (.27, .60)], 7); L.peca(V, vela, .006, 'concha', .0026, tomba=0, red=.007, omb=.02)
    with L.dentro(V): [L.mancha(mo.fita(ab([(.40, y), (.0, y + .06), (-.5, y - .03)], 7), .085), listra) for y in (.80, .60, .40)]
    for i in range(homens):
        x = -.27 + .16 * i; L.peca(bola(x, .27, .042), PELE[('mel', 'morena', 'escura')[i % 3]][0], .006, 'concha', .0014, tomba=0, red=.003, omb=.005)
        L.peca(cv([(x - .055, .22), (x + .055, .22), (x + .05, .10), (x - .05, .10)], 4), (CORNAL, CONCHA, FAIANCA)[i % 3], .005, 'concha', .0014, tomba=0)
    H = cv([(.62, .50), (.52, .22), (.34, .02), (.0, -.05), (-.34, .0), (-.52, .16), (-.62, .44), (-.72, .52), (-.66, .30), (-.52, .02), (-.30, -.12), (.0, -.16), (.34, -.12), (.56, .06), (.70, .36), (.74, .56)][::-1], 6)
    H = cv([(-.70, .56), (-.60, .50), (-.50, .22), (-.30, .12), (.0, .09), (.32, .12), (.52, .24), (.62, .52), (.74, .60), (.70, .30), (.54, .02), (.30, -.10), (.0, -.13), (-.30, -.10), (-.54, .02), (-.68, .28)], 6)
    L.peca(H, '#7a3f1e', .008, 'pedra', .0028, tomba=0, red=.006, omb=.010); L.linha(ab([(-.56, .20), (-.3, .05), (0, .01), (.3, .05), (.56, .20)], 8), .035, FOLHA_OURO)
    L.mancha(bola(-.47, .10, .036), CONCHA); L.mancha(bola(-.475, .10, .017), BREU)


def espumas(T, cx, cy, w, n=5, cor='#f7efdc', z=.02, seed=1):
    """Foam round something that stands in the sea: small curls either way."""
    for i in range(n):
        u = (i + .5) / n * 2 - 1; x = cx + u * w; y = cy - .010 * (1 - u * u); s = 1 if u > 0 else -1; r_ = .017 + .008 * (1 - abs(u))
        P = np.vstack([ab([(x - s * r_ * 2.2, y - r_ * .9), (x - s * r_ * .4, y - r_ * .5)], 5), mo.espiral(x, y + r_ * .4, r_, r_ * .2, -pi / 2, 1.3 * s, 30)])
        T.peca(mo.fita(P, [r_ * .3, r_ * .8, r_ * .7, r_ * .5, r_ * .3]), cor, z + .0004 * i, 'concha', .0026, tomba=0, red=.004, omb=.007)


# ------------------------------ hands that hold ------------------------------
def dedos_em(L, x, y, k, g, pele, vira=False, z=.034, abraco=.62, polegar=True, unhas=True):
    """Four fingers that come round a thing from its far side (+x) toward us and to −x, the back of the hand behind it: a cup, a trunk, a post. The place is the
    middle of the thing; k: the hand's breadth across the knuckles."""
    c, s, _ = PELE[pele]; H = L.em(x, y, k, g, vira)
    for i in range(4):
        yy = .40 - .265 * i; c_ = abraco * (1, 1.06, 1.0, .84)[i]; P = ab([(.66, yy - .03), (.40, yy + .02), (.66 - c_, yy + .03), (.60 - c_ * 1.32, yy - .02)], 8)
        H.peca(mo.fita(P, [.25, .27, .25, .19]), mix(c, s, .05 * i), z - .0005 * i, 'concha', .0024, tomba=0, red=.0055, omb=.009)
        for u in (.36, .66): q = P[int(len(P) * u)]; H.risca(ab([q + [.01, .10], q + [-.012, .0], q + [.01, -.10]], 5), [.004, .018, .004], mix(s, BREU, .2), .5)
        if unhas: q = P[-1]; H.peca(mo.poe(bola(0, 0, .070, .060, n=14), q[0] + .035, q[1], 0), '#f1d3b0', z + .0050 - .0005 * i, 'concha', .0012, tomba=0, red=.0014, omb=.003)
    if polegar: H.peca(mo.fita(ab([(.62, .42), (.42, .66), (.10, .70), (-.06, .62)], 8), [.30, .29, .24, .17]), c, z + .002, 'concha', .0024, tomba=0, red=.006, omb=.009)
    return H


def costa_mao(L, W, K, k, pele, z=.028):
    """The back of a hand between the wrist W and the knuckles K, k across."""
    c, s, _ = PELE[pele]; W, K = np.array(W, float), np.array(K, float); d = K - W; d /= hypot(*d); n = np.array([-d[1], d[0]])
    f = cv([W + n * k * .30, W + (K - W) * .5 + n * k * .46, K + n * k * .50, K + d * k * .14, K - n * k * .50, W + (K - W) * .5 - n * k * .44, W - n * k * .30, W - d * k * .10], 7); L.peca(f, c, z, 'concha', .0028, tomba=0, red=.007, omb=.014)
    with L.dentro(f): L.sombra(mo.fita([W - n * k * .4, K - n * k * .55], k * .3), s, .5, k * .10)
    return f


def trama(L, pts, w, cor, luz, z, n=None):
    """A braid down a line: lobes left and right in turn."""
    P = ab(pts, 14); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); w = np.atleast_1d(w); n = n or int(s[-1] / (float(np.mean(w)) * .62))
    for i in range(n):
        u = (i + .5) / n * s[-1]; c = np.array([np.interp(u, s, P[:, k]) for k in (0, 1)]); a = rumo(*(np.array([np.interp(v, s, P[:, k]) for k in (0, 1)]) for v in (u - .004, u + .004)))
        ww = float(np.interp(i / n, np.linspace(0, 1, len(w)), w)); e = 1 if i % 2 else -1
        q = mo.poe(cv([(-.62, .05 * e), (-.30, .52 * e), (.24, .54 * e), (.72, .18 * e), (.55, -.16 * e), (-.05, -.18 * e)], 5), c[0], c[1], a, ww); L.peca(q, cor, z + .0006 * (i % 2), 'pedra', .0028, tomba=0, red=.006, omb=.010)
        L.risca(mo.poe(ab([(-.42, .16 * e), (.05, .32 * e), (.50, .14 * e)], 5), c[0], c[1], a, ww), [ww * .02, ww * .07, ww * .02], luz, .7)


def desloca(P, d):
    """A line moved d to its left."""
    P = np.asarray(P, float); t = np.gradient(P, axis=0); t /= np.maximum(np.hypot(*t.T)[:, None], 1e-9); return P + np.stack([-t[:, 1], t[:, 0]], 1) * d


def lampada(L, x, y, k, z=.012):
    """A clay lamp and its flame, k high."""
    K = L.em(x, y, k); K.sombra(bola(0, .45, .9, .9), '#fff0b0', .75, .5); K.peca(cv([(-.62, .10), (-.42, -.22), (.0, -.34), (.42, -.22), (.74, .16), (.60, .12), (.0, .04)], 6), '#b5703a', z, 'barro', .0028, tomba=0, red=.005, omb=.010)
    K.forma(cv([(.46, .12), (.36, .40), (.52, .66), (.56, .98), (.76, .60), (.74, .30), (.60, .12)], 7), '#f07a1c', z + .003, .004, .010); K.forma(cv([(.52, .16), (.46, .38), (.57, .70), (.67, .42), (.62, .18)], 6), '#fff2b8', z + .005, .002, .006)


# ------------------------------ the lion ------------------------------
PELO = dict(leao=('#d9a04c', '#8f5a20', '#f3dfb4'), filhote=('#e0ad5e', '#97622a', '#f6e6c2'))


def leao_perfil(L, juba=('#6d2a16', '#a8481f', '#d07a2e'), tom='leao', z=.02, filas=3, ruge=0., olhar=(.1, .2), iris='#e8a020'):
    """A lion's head from the side, looking to +x, one unit from nape to nose: deep brow, short wide muzzle, the mane from the ear down; its mouth shut or open."""
    c, s, cl = PELO[tom]
    for j in range(filas):
        R, n, l = .36 - .10 * j, 15 - 2 * j, .50 - .09 * j
        for i in range(n):
            a = 1.0 + 4.05 * i / (n - 1); q = cv([(-.06, -.08), (l * .4, -.105), (l * .8, -.03), (l * 1.04, .06), (l * .74, .075), (l * .36, .095), (-.06, .08)], 4); q = mo.poe(q, .16 + R * cos(a) * .95, .03 + R * sin(a), a + .18)
            L.peca(q, mix(juba[j], BREU, .10 * (i % 2)), z + .0035 * j + .0005 * (i % 2), 'pedra', .0030, tomba=.02, red=.006, omb=.016)
            L.risca(mo.poe(ab([(.02, .0), (l * .5, -.01), (l * .9, .035)], 6), .16 + R * cos(a) * .95, .03 + R * sin(a), a + .18), [.004, .016, .004], mix(juba[j], BREU, .55), .7)
    b = -.16 * ruge; m = cv([(.24, -.12), (.40, -.215 + b * .6), (.58, -.220 + b), (.70, -.200 + b), (.770, -.145 + b), (.765, -.08 + b * .8), (.62, -.05), (.40, .0)], 7)
    if ruge: L.peca(cv([(.36, -.02), (.80, .02), (.80, -.16 + b), (.45, -.20 + b)], 5), '#7a1f18', z + .0105, 'pedra', .002, tomba=0)
    for i in range(5): L.peca(mo.poe(cv([(0, -.045), (.10, -.06), (.24, .01), (.10, .06), (0, .045)], 5), .40 + .075 * i, -.185 + b * (.5 + .1 * i), -1.9 + .12 * i), juba[i % 2 + 1], z + .0105, 'pedra', .0024, tomba=0, red=.005, omb=.01)
    L.peca(m, mix(c, cl, .35), z + .011, 'concha', .0034, tomba=0, red=.007, omb=.02)
    with L.dentro(m): L.sombra(mo.fita([(.24, -.2 + b * .5), (.80, -.24 + b)], .10), s, .6, .03)
    if ruge: [L.peca([(x - .028, y), (x, y + h), (x + .028, y)], CONCHA, z + .0125, 'concha', .0014, tomba=0) for x, y, h in ((.76, -.13 + b * .8, .12), (.66, -.10 + b * .6, .05), (.58, -.09 + b * .5, .05))]
    f = cv([(-.02, .06), (.02, .27), (.13, .385), (.27, .395), (.385, .335), (.50, .30), (.68, .295), (.80, .26), (.875, .17), (.875, .06), (.83, -.045), (.72, -.075), (.60, -.055), (.50, -.10), (.38, -.20), (.20, -.22), (.05, -.12)], 7)
    L.peca(f, c, z + .014, 'pedra', .0038, tomba=0, red=.010, omb=.035)
    with L.dentro(f):
        L.sombra(cv([(.05, -.1), (.3, -.16), (.5, -.06), (.42, -.25), (.1, -.25)], 5), s, .8, .05); L.sombra(bola(.40, .17, .12, .07), s, .5, .04)
        M = cv([(.53, .22), (.68, .25), (.84, .19), (.90, .04), (.82, -.09), (.66, -.09), (.53, -.03), (.48, .10)], 6); L.mancha(M, cl)
        [L.mancha(bola(x, y, .012), '#6b3c1a') for x, y in ((.62, .10), (.69, .07), (.75, .09), (.64, .04), (.71, .015))]
        [L.risca(ab([(.04 + .03 * i, .20 - .10 * i), (.12 + .03 * i, .19 - .11 * i), (.20 + .02 * i, .14 - .10 * i)], 5), [.002, .010, .002], s, .6) for i in range(3)]
    L.incha(bola(.70, .08, .13, .10), .010, .03); L.incha(mo.fita(ab([(.27, .30), (.40, .27), (.52, .20)], 5), .06), .008, .018); L.incha(mo.fita([(.48, .25), (.74, .24)], .07), .006, .02); L.incha(bola(.27, .02, .12, .10), .007, .04)
    L.risca(ab([(.80, .14), (.79, .03), (.73, -.035), (.62, -.035), (.52, -.085)], 7), [.010, .016, .020, .018, .006], BREU, .9)
    L.peca(cv([(.755, .285), (.835, .255), (.895, .185), (.88, .115), (.81, .135), (.765, .20)], 6), '#3a1c14', z + .022, 'pedra', .0022, tomba=0, red=.007, omb=.014); L.mancha(mo.poe(bola(0, 0, .024, .011), .855, .15, .5), BREU)
    O = cv([(.325, .160), (.375, .215), (.445, .210), (.505, .150), (.44, .130), (.37, .130)], 6); L.forma(O, '#f6e6b8', z + .019, .003, .01)
    with L.dentro(O):
        L.forma(bola(.425 + olhar[0] * .1, .172 + olhar[1] * .05, .040), iris, z + .020, .003, .01); L.forma(bola(.428 + olhar[0] * .1, .174 + olhar[1] * .05, .019), BREU, z + .0205, .001, .004)
        L.mancha(bola(.415, .192, .010), '#fffdf0')
    L.linha(ab([(.30, .165), (.375, .222), (.45, .216), (.515, .145), (.44, .125), (.37, .125), (.31, .15)], 7), [.010, .022, .022, .014, .010, .010, .010], BREU, .6)
    L.peca(cv([(.02, .24), (-.05, .40), (.02, .52), (.14, .49), (.18, .36), (.11, .26)], 6), c, z + .021, 'pedra', .0032, tomba=0, red=.007, omb=.018)
    L.peca(cv([(.04, .30), (.01, .40), (.05, .45), (.115, .42), (.12, .34)], 5), '#8a3f28', z + .0225, 'pedra', .0014, tomba=0, red=.003, omb=.01)


def pata(L, x, y, k, g=0., tom='leao', z=.02, vira=False):
    """A lion's paw from the side: heel at (0, 0), toes to +x, k long: four rounded toes, their claws just out."""
    c, s, cl = PELO[tom]; P = L.em(x, y, k, g, vira); P.peca(cv([(-.16, .10), (.0, .40), (.36, .46), (.60, .36), (.70, .10), (.60, -.10), (.0, -.12), (-.16, -.04)], 6), c, z, 'pedra', .0030, tomba=0, red=.007, omb=.02)
    for i, (x_, y_, r_) in enumerate(((.70, .10, .150), (.58, .05, .165), (.42, .02, .175), (.24, .00, .165))):
        P.peca(cv([(x_ + r_ * .55, y_ - r_ * .10), (x_ + r_ * 1.45, y_ - r_ * .55), (x_ + r_ * 1.25, y_ - r_ * .95), (x_ + r_ * .4, y_ - r_ * .7)], 5), '#3a2416', z + .001 + .0014 * i, 'concha', .0016, tomba=0, red=.002, omb=.004)
        P.peca(mo.poe(bola(0, 0, r_ * 1.08, r_ * .92), x_, y_, -.35), mix(c, cl, .10 * i), z + .0018 + .0014 * i, 'pedra', .0024, tomba=0, red=.006, omb=.012)


def leao_anda(L, tom='leao', z=.010, juba=('#6d2a16', '#a8481f', '#d07a2e'), cabeca=(.665, .235, .185, .42), ruge=0.):
    """A lion striding to +x on its four legs, .60 long, its paws at y 0; the head is put where `cabeca` says (x, y, size, turn)."""
    c, s, cl = PELO[tom]; e = mix(c, s, .55); f = lambda P, cr, z_, r=.010, o=.035: L.peca(cv(P, 8), cr, z_, 'pedra', .0040, tomba=0, red=r, omb=o)
    # tail; the far legs, darker
    q = ab([(.115, .200), (.050, .185), (.020, .125), (.030, .070), (.060, .058)], 10); L.peca(mo.fita(q, [.026, .022, .018, .016]), c, z - .002, 'pedra', .0034, tomba=0, red=.006, omb=.012)
    for i in range(6): L.peca(mo.poe(cv([(0, -.010), (.03, -.016), (.066, .004), (.03, .014), (0, .010)], 5), .058, .060, -.9 + i * .34), juba[i % 2], z + .0005 * i, 'pedra', .0024, tomba=0, red=.005, omb=.01)
    f([(.18, .19), (.27, .19), (.315, .125), (.300, .080), (.312, .030), (.270, .025), (.255, .075), (.24, .11)], e, z); pata(L, .280, .018, .060, 0, tom, z + .001)
    f([(.58, .20), (.66, .18), (.725, .130), (.742, .080), (.705, .070), (.685, .105), (.62, .12)], e, z); pata(L, .712, .068, .058, -.55, tom, z + .001)
    B = [(.095, .165), (.105, .225), (.170, .250), (.290, .232), (.420, .235), (.540, .270), (.640, .250), (.670, .180), (.600, .110), (.480, .098), (.360, .118), (.260, .128), (.170, .110), (.110, .120)]; b = f(B, c, z + .004, .014, .05)
    with L.dentro(cv(B, 8)):
        L.sombra(cv([(.2, .10), (.4, .12), (.6, .11), (.62, .06), (.2, .06)], 6), s, .75, .016); [L.risca(ab([(.330 + .032 * i, .205), (.342 + .032 * i, .165), (.330 + .032 * i, .130)], 6), [.0006, .0030, .0006], s, .5) for i in range(4)]
        L.incha(bola(.36, .19, .14, .045), .006, .03)
    H = [(.090, .200), (.150, .245), (.225, .225), (.255, .165), (.235, .115), (.190, .085), (.182, .058), (.196, .020), (.150, .012), (.138, .060), (.142, .092), (.105, .130)]; f(H, c, z + .008, .012, .045)
    with L.dentro(cv(H, 8)): L.sombra(cv([(.24, .20), (.27, .15), (.20, .08), (.26, .08)], 5), s, .7, .012); L.risca(ab([(.205, .225), (.238, .175), (.215, .125)], 6), [.001, .004, .001], s, .5)
    pata(L, .158, .010, .072, 0, tom, z + .010)
    F_ = [(.530, .235), (.610, .245), (.650, .190), (.632, .130), (.640, .080), (.655, .025), (.612, .015), (.594, .070), (.572, .120), (.530, .160)]; f(F_, c, z + .009, .012, .045)
    with L.dentro(cv(F_, 8)): L.sombra(cv([(.53, .15), (.60, .06), (.61, .0), (.55, .05)], 5), s, .7, .012); L.risca(ab([(.575, .225), (.560, .175), (.585, .130)], 6), [.001, .004, .001], s, .5)
    pata(L, .622, .012, .074, 0, tom, z + .011); x, y, k, g = cabeca; H_ = L.em(x, y, k, g); H_.f = .8; leao_perfil(H_, juba, tom, z + .014, 3, ruge)


def folhos(L, E, D, n, m, cores, z=.02, sag=.10, dz=.0018, orla=FOLHA_OURO):
    """A flounced skirt between its two edges E and D (from the waist down): n flounces of m pleats, the upper over the lower, a gold cord at each hem."""
    E, D = ab(E, 12), ab(D, 12); at = lambda P, t: np.array([np.interp(t, np.linspace(0, 1, len(P)), P[:, k]) for k in (0, 1)])
    def S(u, t): a, b = at(E, t), at(D, t); d = b - a; return a + d * u + np.array([d[1], -d[0]]) * sag * 4 * u * (1 - u)
    for j in range(n - 1, -1, -1):
        t0, t1 = max(0, (j - .12) / n), (j + 1) / n; k = m + j // 2; cor = cores[j % len(cores)]
        for i in range(k):
            u0, u1 = i / k, (i + 1) / k; q = [S(u, t0) for u in np.linspace(u0, u1, 3)] + [S(u, t1 + .018 * sin((u - u0) / (u1 - u0) * pi)) for u in np.linspace(u1, u0, 6)]; cr = mix(cor, '#5a3a1a', .10 * (i % 2)); zz = z + (n - j) * dz
            L.peca(q, cr, zz, 'lapis' if cor in (LAPIS, LAPIS2) else 'concha' if cor in (CONCHA, NACAR, CONCHA2) else 'pedra', .0026, tomba=.04, red=.005, omb=.012)
            [L.risca([S(u0 + (u1 - u0) * v, t0 + (t1 - t0) * .35), S(u0 + (u1 - u0) * v, t1 - .01)], [.0005, .0022, .0014], mix(cor, FIO, .6), .6) for v in (.35, .7)]
        if orla: L.ouro(mo.fita([S(u, t1 + .010) for u in np.linspace(0, 1, 40)], .0062), z + (n - j) * dz + .002, .0016, tomba=0, red=.003, omb=.004)


# ------------------------------ gods and water ------------------------------
def coroa(H, cor=LAPIS, n=3, alto=.125):
    """The crown of horns on a head of `rosto`: a cap of stone, n pairs of gold horns that meet at the brow and rise at its sides."""
    z0 = H.z0; H.z0 += .026; y0, y1 = .38, .40 + alto * (n + .1)
    H.peca(np.vstack([ab([(-.44, y0 - .11), (-.12, y0 + .02), (.16, y0 + .03), (.38, y0 - .07)], 8), ab([(.33, y1 - .03), (.14, y1 + .03), (-.10, y1 + .02), (-.36, y1 - .07)], 8)]), cor, 0, 'lapis' if cor == LAPIS else 'pedra', .0034,
            tomba=0, red=.007, omb=.02)
    for i in range(n):
        y, q, x0 = .39 + alto * i, 1 - .13 * i, .02
        for v in (1, -1):
            a, b, c = (.46, .50, .40) if v > 0 else (.52, .58, .48); P = ab([(x0, y + .02), (x0 + v * .24 * q, y - .01), (x0 + v * a * q, y + .03), (x0 + v * b * q, y + .15), (x0 + v * c * q, y + .22)], 9)
            H.ouro(mo.fita(P, lambda u: .095 * q * (1 - u ** 1.8) ** .6 + .008, (0, 1)), .003 + .002 * (n - i), .0028, tomba=0, red=.006, omb=.010)
    H.z0 = z0


def mao_(L, x, y, g, k, pose, pele, z, vira=False):
    """A's hand, in this bench's skin."""
    c = PELE[pele][0]; DA.PEDRAS[c] = 'pele'; return DA.mao(L, x, y, g, k, pose, c, z, vira)


def rio(L, pts, w, z, lado=1):
    """A river that leaves a shoulder: a ribbon of stones from dark to light, its threads of current, curls of foam on its outer bank."""
    P = ab(pts, 16); w = np.interp(np.linspace(0, 1, len(P)), np.linspace(0, 1, len(w)), w); t = np.gradient(P, axis=0); t /= np.maximum(np.hypot(*t.T)[:, None], 1e-9); n = np.stack([-t[:, 1], t[:, 0]], 1) * lado
    B = lambda a, b: np.vstack([P + n * (w * a)[:, None], (P + n * (w * b)[:, None])[::-1]])
    for a, b, c in ((-.5, -.22, '#174f8f'), (-.22, .10, '#2b86a8'), (.10, .36, '#5cb9b4')): L.peca(B(a, b), c, z, 'pedra', .0032, tomba=0, red=.007, omb=.014)
    L.peca(B(.34, .5), '#f4ecd6', z + .002, 'concha', .0030, tomba=0, red=.005, omb=.008)
    for v, f in ((-.36, 0), (-.07, 1.5), (.22, 3)): u = np.linspace(0, 1, len(P)); L.linha(P + n * (w * (v + .07 * np.sin(u * 34 + f)))[:, None], .0034, '#cfeade', .4, alfa=.8)
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); m = int(s[-1] / .105)
    for i in range(1, m):
        u = (i + .3) / m * s[-1]; q = lambda M: np.array([np.interp(u, s, M[:, k]) for k in (0, 1)]); ww = float(np.interp(u, s, w)); o = q(P) + q(n) * ww * .50; a = rumo((0, 0), q(t)); r_ = ww * .23
        C = np.vstack([ab([(-r_ * 3.2, -r_ * .2), (-r_ * 1.4, -r_ * .1), (0, 0)], 6)[:-1], mo.espiral(0, r_, r_, r_ * .2, -pi / 2, 1.3, 30)]) * [1, lado]
        L.peca(mo.fita(mo.poe(C, o[0], o[1], a), [r_ * .2, r_ * .75, r_ * .65, r_ * .4]), '#f8f1de', z + .004, 'concha', .0028, tomba=0, red=.005, omb=.008)


def peixinho(L, cor=FOLHA_OURO, cor2=CORNAL, z=.03):
    """A fish leaping to +x, one unit from mouth to tail, its body bent like a bow."""
    m = lambda cr: 'ouro' if cr == FOLHA_OURO else 'concha' if cr == CONCHA else 'pedra'; P = ab([(-.5, .02), (-.2, .13), (.12, .13), (.5, -.02)], 10); f = mo.fita(P, [.06, .30, .36, .28, .05])
    for q in ([(-.40, .05), (-.74, .26), (-.62, .02), (-.76, -.24)], [(-.12, .28), (.06, .44), (.24, .28)], [(.0, -.04), (-.06, -.22), (.16, -.06)]): L.peca(cv(q, 5), cor2, z, m(cor2), .0022, tomba=0, red=.004, omb=.008)
    L.peca(f, cor, z + .001, m(cor), .0028, tomba=0, red=.009, omb=.02)
    with L.dentro(f):
        for i in range(5):
            for j in range(-2, 3): x = -.34 + .115 * i; q = np.linspace(-1.2, 1.2, 6) + pi; L.risca(np.stack([x + np.cos(q) * .06, .10 + j * .085 + .04 * (i % 2) + np.sin(q) * .05], 1), .013, BETUME, .7)
        L.risca(ab([(.24, .28), (.18, .10), (.24, -.06)], 6), .026, BETUME, .8)
    L.peca(bola(.355, .085, .048), CONCHA, z + .006, 'concha', .0014, tomba=0, red=.003, omb=.005); L.mancha(bola(.360, .085, .024), BREU)


def escamas(L, P, w, cores, z, passo=.05, n=5):
    """Scales down a body: P its line from the head to the tail, w its widths; each row lies over the next one toward the tail."""
    P = ab(P, 14); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); W = lambda u: float(np.interp(u / s[-1], np.linspace(0, 1, len(w)), w)); m = int(s[-1] / passo)
    at = lambda u: np.array([np.interp(u, s, P[:, k]) for k in (0, 1)])
    L.peca(mo.fita(P, w), mix(cores[0], BREU, .45), z, 'pedra', .0036, tomba=0, red=.008, omb=.03)
    for i in range(m - 1, -1, -1):
        u = (i + .2) * passo; o = at(u); a = rumo(at(max(0, u - .01)), at(u + .01)); ww = W(u); k = n - (i % 2)
        for j in range(k):
            v = ((j + .5) / k - .5) * ww * .98; e = ww / n * .60; l = passo * 1.75; q = cv([(0, -e), (l * .5, -e * 1.02), (l * .92, -e * .5), (l, 0), (l * .92, e * .5), (l * .5, e * 1.02), (0, e)], 4)
            L.peca(mo.poe(q + [0, v], o[0], o[1], a), mix(cores[(i + (j == k // 2)) % len(cores)], BREU, .22 * abs(j - (k - 1) / 2) / k), z + .002 + (m - i) * .00022 - .0012 * abs(j - (k - 1) / 2) / k, 'pedra', .0020, tomba=.05, red=.0035, omb=.007)


def cabra_cabeca(L, cor='#d9b07a', z=.0, barba=CONCHA, chifre_=FOLHA_OURO, olho_='#e8a020'):
    """A goat's head from the side, looking to +x, one unit from nape to lips: a straight nose, a leaf of an ear, ridged horns that sweep back."""
    e = mix(cor, '#3a1c0c', .55)
    for d, zz in ((.10, 0), (.0, .012)):
        P = ab([(.17 + d, .30), (.10 + d, .62), (-.14 + d, .86), (-.46 + d, .86), (-.66 + d, .66)], 10)
        L.peca(mo.fita(P, lambda t: .19 * (1 - t) ** .7 + .02), chifre_, z + zz, 'ouro' if chifre_ == FOLHA_OURO else 'pedra', .0030, tomba=0, red=.007, omb=.014)
        t = np.gradient(P, axis=0); t /= np.hypot(*t.T)[:, None]; [L.risca([P[i] + np.array([-t[i, 1], t[i, 0]]) * .10 * (1 - i / len(P)) * s for s in (-1, 1)], .016, BETUME, .8) for i in range(4, len(P) - 4, 4)]
    for i in range(4): L.peca(mo.poe(cv([(0, -.05), (.18, -.07), (.40 - .05 * abs(i - 1), .0), (.18, .06), (0, .05)], 5), .56 + .075 * i, -.20, -1.75 + .10 * i), barba, z + .012 + .001 * i, 'concha', .0022, tomba=0, red=.005, omb=.01)
    f = cv([(-.06, .06), (.02, .28), (.20, .38), (.42, .31), (.66, .20), (.88, .09), (.98, -.02), (.985, -.13), (.88, -.215), (.66, -.22), (.42, -.24), (.18, -.33), (-.04, -.22)], 7)
    L.peca(f, cor, z + .015, 'pedra', .0034, tomba=0, red=.010, omb=.035)
    with L.dentro(f): L.sombra(cv([(-.1, -.1), (.3, -.18), (.7, -.15), (.7, -.35), (-.1, -.45)], 5), e, .7, .05); L.sombra(bola(.90, -.05, .12, .13), '#f3e2c0', .75, .05)
    L.incha(bola(.20, -.02, .15, .13), .007, .05); L.incha(mo.fita([(.30, .26), (.85, .03)], .07), .006, .03); L.risca(ab([(.985, -.115), (.86, -.125), (.72, -.105)], 5), [.012, .018, .006], BREU, .9)
    L.risca(ab([(.955, -.005), (.90, -.02), (.885, -.06)], 5), [.006, .022, .010], BREU, .9)
    O = cv([(.27, .125), (.34, .185), (.43, .175), (.485, .11), (.42, .075), (.33, .08)], 6); L.forma(O, olho_, z + .021, .004, .01); L.mancha(bola(.38, .128, .048, .017), BREU)
    L.linha(ab([(.25, .125), (.34, .195), (.44, .185), (.50, .105), (.42, .070), (.32, .075), (.26, .11)], 6), [.010, .020, .018, .012, .009, .009, .009], BREU, .6); L.mancha(bola(.35, .155, .012), '#fffdf0')
    L.peca(cv([(.08, .20), (-.10, .24), (-.34, .10), (-.42, -.05), (-.20, .0), (.04, .06)], 6), cor, z + .022, 'pedra', .0030, tomba=0, red=.007, omb=.014)
    L.peca(cv([(.0, .17), (-.14, .165), (-.31, .045), (-.12, .06)], 5), '#b5634a', z + .024, 'pedra', .0014, tomba=0, red=.002, omb=.006)


def peixe_cabra(L, z=.04):
    """The goat-fish, climbing to +x: a goat to the ribs, a carp behind, its tail thrown up in a coil."""
    c = '#d9b07a'; e = mix(c, '#3a1c0c', .45); tz = [(.42, .34), (.18, .20), (-.08, .13), (-.30, .22), (-.34, .46), (-.20, .62)]; cr = ('#2f8f8a', '#3fa79c', '#1f6f86')
    for a, l in ((.35, .26), (.85, .30), (1.35, .28), (1.85, .22)):
        q = mo.poe(cv([(0, -.03), (l * .6, -.075), (l, .02), (l * .6, .065), (0, .03)], 5), -.21, .60, a); L.peca(q, CORNAL, z - .002, 'pedra', .0028, tomba=.04, red=.006, omb=.012)
        L.risca(mo.poe([(.04, 0), (l * .8, .01)], -.21, .60, a), .010, BETUME, .7)
    for i in range(6): x = .20 - .075 * i; L.peca(mo.poe(cv([(-.04, 0), (-.05, .10), (-.10, .15), (.03, .10), (.04, 0)], 4), x + .06, .345 - .055 * i + .028 * max(0, i - 3), .3), CORNAL, z - .001, 'pedra', .0022, tomba=0, red=.004, omb=.008)
    pata_cabra(L, [(.62, .32), (.78, .40), (.86, .30)], [.075, .050, .036], e, z + .002, -1.3)
    escamas(L, tz, [.30, .29, .23, .17, .12, .07], cr, z, .058, 5)
    B = cv([(.34, .46), (.46, .56), (.56, .70), (.70, .72), (.76, .58), (.74, .40), (.66, .26), (.50, .19), (.36, .22), (.30, .33)], 8); L.peca(B, c, z + .008, 'pedra', .0038, tomba=0, red=.012, omb=.05)
    with L.dentro(B):
        L.sombra(cv([(.30, .2), (.5, .24), (.66, .30), (.6, .1), (.3, .1)], 5), e, .7, .03)
        [L.risca(ab([(.40 + .06 * i, .50 + .03 * i - .10 * j), (.43 + .06 * i, .46 + .03 * i - .10 * j), (.42 + .06 * i, .42 + .03 * i - .10 * j)], 5), [.002, .009, .002], e, .7) for i in range(5) for j in range(3)]
    pata_cabra(L, [(.60, .28), (.70, .16), (.66, .02)], [.080, .052, .038], c, z + .012, -1.6); H = L.em(.605, .690, .270, .10); cabra_cabeca(H, c, z + .012)
    contas_(L, [(.545, .660), (.62, .585), (.735, .580)], .020, (FOLHA_OURO, CORNAL, LAPIS), z + .034)


def pata_cabra(L, P, w, cor, z, g):
    """A goat's leg by its three points, and its cloven hoof turned g."""
    q = ab(P, 10); f = mo.fita(q, [w[0] * 1.9, w[0] * 1.5, w[1] * 1.9, w[2] * 1.7, w[2] * 1.9]); L.peca(f, cor, z, 'pedra', .0034, tomba=0, red=.009, omb=.025); H = L.em(*P[-1], w[2] * 2.3, g)
    for v in (-1, 1): H.peca(cv([(-.05, .02 * v), (-.05, .46 * v), (.55, .50 * v), (1.0, .28 * v), (.95, .05 * v)], 5), '#3a2618', z + .002, 'pedra', .0026, tomba=0, red=.006, omb=.012)


def braco_dobrado(L, S, E, W, w, pele, z, cor, escuro, barra_=None, lado=1, ate=.86, mat='pedra', boca=1.10):
    """A sleeved arm bent across the body: the sleeve to near the elbow, the bare forearm over it to the wrist W."""
    c, s, _ = PELE[pele]; S, E, W = (np.array(q, float) for q in (S, E, W)); L.peca(mo.fita([S * .3 + E * .7, E], [w[1] * 2.0, w[1] * 1.9], (0, 1)), c, z, 'concha', .0034, tomba=0, red=.0075, omb=float(w[1]) * .9)
    manga(L, S, S + (E - S) * ate, w[0], cor, z + .002, 3, escuro, barra_, boca, mat); return segmento(L, E, W, w[1], w[2], c, z + .010, bojo=(.11, .03), sombra=s, lado=lado, ponta=(.9, .4), fio=.0034)
