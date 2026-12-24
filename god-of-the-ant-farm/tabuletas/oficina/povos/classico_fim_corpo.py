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
        u = (i + .5) / n * s[-1]; c = np.array([np.interp(u, s, P[:, k]) for k in (0, 1)]); a = rumo(*(np.array([np.interp(v, s, P[:, k]) for k in (0, 1)]) for v in (u - .004, u + .004))); ww = float(np.interp(i / n, np.linspace(0, 1, len(w)), w)); e = 1 if i % 2 else -1
        q = mo.poe(cv([(-.62, .05 * e), (-.30, .52 * e), (.24, .54 * e), (.72, .18 * e), (.55, -.16 * e), (-.05, -.18 * e)], 5), c[0], c[1], a, ww); L.peca(q, cor, z + .0006 * (i % 2), 'pedra', .0028, tomba=0, red=.006, omb=.010)
        L.risca(mo.poe(ab([(-.42, .16 * e), (.05, .32 * e), (.50, .14 * e)], 5), c[0], c[1], a, ww), [ww * .02, ww * .07, ww * .02], luz, .7)


def desloca(P, d):
    """A line moved d to its left."""
    P = np.asarray(P, float); t = np.gradient(P, axis=0); t /= np.maximum(np.hypot(*t.T)[:, None], 1e-9); return P + np.stack([-t[:, 1], t[:, 0]], 1) * d


def lampada(L, x, y, k, z=.012):
    """A clay lamp and its flame, k high."""
    K = L.em(x, y, k); K.sombra(bola(0, .45, .9, .9), '#fff0b0', .75, .5); K.peca(cv([(-.62, .10), (-.42, -.22), (.0, -.34), (.42, -.22), (.74, .16), (.60, .12), (.0, .04)], 6), '#b5703a', z, 'barro', .0028, tomba=0, red=.005, omb=.010)
    K.forma(cv([(.46, .12), (.36, .40), (.52, .66), (.56, .98), (.76, .60), (.74, .30), (.60, .12)], 7), '#f07a1c', z + .003, .004, .010); K.forma(cv([(.52, .16), (.46, .38), (.57, .70), (.67, .42), (.62, .18)], 6), '#fff2b8', z + .005, .002, .006)
