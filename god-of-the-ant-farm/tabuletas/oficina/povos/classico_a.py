# classico_a: the inlay of the First Cities — the kit (stones set in bitumen, heads, hands, beards, cloth, wings, grounds) and ten pictures:
# gilgamesh inanna enki marduk shamash ereshkigal nanna enkidu utnapishtim siduri.
#   bash …/tab/py.sh oficina/povos/classico_a.py gilgamesh [--meio]          another file takes the kit with: from classico_a import *
#
# THE KIT. The sheet is bitumen; what is set in it is a piece (`pc`): it has its stone (shell, nacre, lapis, carnelian, gold …), its dark seam, its dome and its
# own tilt, and `pronta` gives each its grain. Widths of seams and cuts are in metres of the sheet, whatever the size of the Posto they are drawn in.
#   T = nova_emb(seed=3); L = T.em(.40, .55, .22)                   # a place whose unit is a head's height (chin to crown = 1), its origin the middle of the head
#   L.pc(cv([…]), CONCHA, z=.010, vol=.4)                           # a piece; vol: the shade that turns it round
#   L.gr([…], .0018)  L.sombra(path, cor, alfa, r)  L.modela(path, dz, r)      # an engraved line; a soft shade; a swelling (or a hollow) of what lies there already
#   fiadas(L, E, D, n, m, 'cacho', LAPIS)                           # rows of small pieces between two edges (curls, tufts, scales, feathers, bricks)
#   perfil(L, …)  Rosto(L, yaw, pitch)                              # a head from the side; a head turned to us (its .m maps the face's own places on the sheet)
#   mao(L, …)  punho_(L, …)  braco(L, S, E, W, …)  return pronta(T)
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from carta import *

import carta; carta.grava.__defaults__ = (66, 59)                     # (a sheet of small stones is all edges: the three files under 230 KB)
BETUME, OURO_, CONCHA, CONCHA2, NACAR, MADREP = '#17110e', FOLHA_OURO, '#efe3c8', '#dccaa4', '#dfe4de', '#c9d6d6'
LAPIS, LAPIS2, LAPIS3, LAPIS4 = '#21479a', '#152c68', '#3f72bd', '#0e1c44'
CORN, CORN2, CORN3 = '#9c2d1b', '#c24c28', '#661a0d'
TURQ_, TURQ2, TURQ3 = '#2c8f9e', '#79c3c2', '#175764'
MALAQ, MALAQ2, MALAQ3 = '#3f7d58', '#78b184', '#234d37'
MEL, TERRA, EBANO, ROSA, ARDOSIA, ARDOSIA2, AREIA = '#d9ac7c', '#9c5c3a', '#2b211d', '#cf8b78', '#4a4f63', '#2c3040', '#cda56b'
PEDRAS = {BETUME: 'betume', OURO_: 'ouro', **{c: 'concha' for c in (CONCHA, CONCHA2)}, **{c: 'nacar' for c in (NACAR, MADREP)}, **{c: 'lapis' for c in (LAPIS, LAPIS2, LAPIS3, LAPIS4)},
          **{c: 'corn' for c in (CORN, CORN2, CORN3, ROSA)}, **{c: 'faianca' for c in (TURQ_, TURQ2, TURQ3)}, **{c: 'malaq' for c in (MALAQ, MALAQ2, MALAQ3)}, **{c: 'pele' for c in (MEL, TERRA)}}
FIO, RISCO = .0027, .0017                                             # (the seam of bitumen between two pieces; an engraved line)


# ------------------------------ the sheet of inlay ------------------------------
class Embutido(Tela):
    """The Tela whose shapes are stones. Any shape of another workshop drawn on it takes its grain from its colour."""
    def __init__(s, fundo=BETUME, seed=1):
        Tela.__init__(s, LARG, ALTO, PX, PY, fundo, 2, False, False, seed, .55); s.mats, s.til, s.mods = ['betume'], [0.], []

    def forma(s, a, cor, z=0., red=.0022, omb=.014, asp=None, metal=0, linha=None, cava=.6, tom=None, mat=None, til=1.):
        mat = mat or PEDRAS.get(cor if isinstance(cor, str) else cor and cor[0], 'pedra'); s.mats.append(mat); s.til.append(til)
        if mat == 'ouro': asp, metal = (OURO_ASP if asp is None else asp), 1
        return Tela.forma(s, a, cor, z, red, omb, .42 if asp is None else asp, metal, linha, cava, tom)

    def pc(s, a, cor, z=.006, red=.0030, omb=.010, fio=FIO, vol=0., mat=None, til=1., larg=.012, **k):
        """A piece set in its seam. vol: how much its edge turns into the shade (0…1), larg: how far in."""
        p = s.forma(a, cor, z, red, omb, mat=mat, til=til, **k)
        if vol: s.volume(p, vol, larg)
        if fio: s.risco(p, fio, BETUME, 1.)
        return p

    def _nevoa(s, path, cor, alfa, r, traco=0.):
        q = s._tinta(cor); q.setAlphaf(float(alfa)); q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, float(max(r, 1e-4))))
        if traco: q.setStyle(skia.Paint.kStroke_Style); q.setStrokeWidth(float(traco))
        s.cs[0].drawPath(path, q)

    def volume(s, a, k=.4, w=.012, cor='#3a1c10', luz='#fff6e0'):
        """The round of a thing: its shade gathers inside the edge that is away from the flame (right, below), a breath of light on the other."""
        p = s._p(a); e = skia.Path(p); e.offset(-w * .45, w * .55); f = skia.Path(p); f.offset(w * .50, -w * .60)
        with s.dentro(p): s._nevoa(e, cor, k, w * .55, w * 1.15); s._nevoa(f, luz, k * .35, w * .5, w * .8)

    def sombra(s, a, cor, alfa=.4, r=.01, so=None):
        if so is None: return s._nevoa(s._p(a), cor, alfa, r)
        with s.dentro(so): s._nevoa(s._p(a), cor, alfa, r)

    def modela(s, a, dz, r=.012, so=None): s.mods.append((skia.Path(s._p(a)), dz, r, so and skia.Path(s._p(so)), len(s.niv) - 1))
    def gr(s, pts, w=RISCO, cor=BETUME, cava=.55, alfa=.9): s.linha(pts, w, cor, cava, alfa=alfa)
    def em(s, x, y, k=1., g=0., vira=False): return Posto(s, x, y, k, g, vira)


class Posto(Lugar):
    """A place on it; sizes of outlines are its own, seams, cuts and levels are the sheet's."""
    def pc(s, a, cor, z=.006, **k): return s.T.pc(s.p(a), s._cor(cor), z + s.z0, **k)
    def gr(s, pts, w=RISCO, cor=BETUME, cava=.55, alfa=.9): s.T.gr(s.p(pts), w, cor, cava, alfa)
    def sombra(s, a, cor, alfa=.4, r=.05, so=None): s.T.sombra(s.p(a), s._cor(cor), alfa, r * s.k, None if so is None else s.p(so))
    def volume(s, a, k=.4, w=.012, **q): s.T.volume(s.p(a), k, w, **q)
    def modela(s, a, dz, r=.05, so=None): s.T.modela(s.p(a), dz, r * s.k, None if so is None else s.p(so))
    def em(s, x, y, k=1., g=0., vira=False): L = Lugar.em(s, x, y, k, g, vira); L.__class__ = Posto; return L


def nova_emb(fundo=BETUME, seed=1): return Embutido(fundo, seed)


def pronta(T, anos=.18, raios=(.003, .008, .022, .05)):
    """The stones get what each is: its own tilt, the growth lines and the blush of shell, the clouds and the gold of lapis, the fire of carnelian, the hammer on gold."""
    F = T.folha(corte=.0020, mao=.0002, vario=.05, grao=.02, luva=.0032); ids = F.ids; n = len(T.niv); r = np.random.default_rng(F.seed + 5)
    Y, X = np.mgrid[0:F.ny, 0:F.nx].astype(np.float32); X /= F.px; Y = (F.ny - Y) / F.py; i = ids.ravel(); ct = np.maximum(np.bincount(i, minlength=n), 1)
    cx, cy = (np.bincount(i, q.ravel(), n) / ct for q in (X, Y)); tam = np.sqrt(ct) / F.px; t = r.normal(0, 1, (n, 2)) * np.minimum(.075, .0013 / np.maximum(tam, 1e-3))[:, None] * np.array(T.til)[:, None]
    F.z += (t[ids, 0] * (X - cx[ids]) + t[ids, 1] * (Y - cy[ids])).astype(np.float32)
    for p, dz, bl, so, ate in T.mods:                                 # (what swells and what sinks: only what was there when it was told)
        m = _mancha(F, p, bl); m = m * _mancha(F, so, .0012) if so else m; F.z += dz * m * (ids <= ate)
    up = lambda q: np.repeat(np.repeat(q, F.ss, 0), F.ss, 1); nu = up(ruido(F.H, F.W, .10 * F.W / F.w, F.seed + 11, 5, False, False)); fi = up(ruido(F.H, F.W, .010 * F.W / F.w, F.seed + 12, 3, False, False, .7))
    nomes = np.array(T.mats); fase = r.uniform(0, 6.28, n)[ids]; an = r.uniform(0, 3.14, n); dx, dy = np.cos(an)[ids], np.sin(an)[ids]; e = lambda *q: np.isin(nomes, q)[ids]; anda = X * dx + Y * dy
    k = e('concha', 'nacar'); irisa = np.where(e('nacar'), .15, .035) * k; ph = fase + nu * 5 + anda * 55
    F.c *= (1 + irisa[..., None] * np.stack([np.sin(ph), np.sin(ph + 2.1), np.sin(ph + 4.2)], -1)); cresce = np.sin(anda * 620 + nu * 14) * k; F.c *= (1 + cresce * .030 + fi * k * .05)[..., None]
    k = e('lapis') & (F.c[..., 2] > F.c[..., 0] * 1.25); F.c *= (1 + k * (nu * .55 + fi * .30))[..., None]; bra = np.clip(nu * 1.2 + fi * 1.1 - 1.14, 0, .17) * k; F.c += (lin(hexa('#a9b6cc')) - F.c) * bra[..., None]
    fm = up(ruido(F.H, F.W, .0052 * F.W / F.w, F.seed + 13, 2, False, False, .7)); pir = k & (fm + nu * .12 > .92); F.c = np.where(pir[..., None], lin(hexa(FOLHA_OURO)), F.c); F.m = np.where(pir, 1, F.m); F.r = np.where(pir, .36, F.r)
    k = e('corn'); F.c *= (1 + k * (nu * .42 + np.sin(anda * 130 + nu * 9 + fase) * .07))[..., None]; k = e('malaq'); F.c *= (1 + k * np.sin(anda * 260 + nu * 16 + fase) * .13)[..., None]
    k = e('faianca'); F.c *= (1 + k * (nu * .30 + fi * .12))[..., None]; k = e('pedra', 'pele'); F.c *= (1 + k * (nu * .10 + fi * .05))[..., None]; k = e('ouro'); F.z += k * (fi * .00016 + nu * .0004); F.r += k * fi * .05
    F.c = np.clip(F.c, 0, .82); return acaba(F, anos=anos, raios=raios, alma=BETUME, sujo=.012)


def _mancha(F, path, bl):
    """A soft mask of a shape at the sheet's samples."""
    s = skia.Surface(F.W, F.H); c = s.getCanvas(); c.clear(skia.ColorBLACK); c.translate(0, F.H); c.scale(F.W / F.w, -F.H / F.h)
    q = skia.Paint(AntiAlias=True, Color=skia.ColorWHITE); q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, float(bl))); c.drawPath(path, q)
    a = s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., 0].astype(np.float32) / 255; a = nd.gaussian_filter(a, max(.8, bl * F.W / F.w * .25)); return np.repeat(np.repeat(a, F.ss, 0), F.ss, 1)


# ------------------------------ rows of small pieces ------------------------------
def ao_longo(P):
    """A line as a function of 0…1 along its length (beyond its ends it runs on straight)."""
    P = np.asarray(P, float); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); s /= s[-1]
    def f(v):
        q = np.array([np.interp(v, s, P[:, 0]), np.interp(v, s, P[:, 1])]).T
        if v > 1: q = P[-1] + (P[-1] - P[-2]) / (s[-1] - s[-2]) * (v - 1)
        return q
    return f


_t = np.linspace(0, pi, 11); _u = lambda w, y0, h: np.vstack([[(.5 + w, 0)], np.stack([.5 + np.cos(_t) * w, y0 + np.sin(_t) * h], 1), [(.5 - w, 0)]])
FORMAS = dict(cacho=(_u(.50, .62, .55), [np.stack([.5 + np.cos(q := np.linspace(-1.6, 7.2, 26)) * np.linspace(.36, .05, 26), .66 + np.sin(q) * np.linspace(.36, .05, 26)], 1)]),
              onda=(_u(.50, .80, .30), [np.stack([x + .10 * np.sin(np.linspace(0, 6.3, 12) + x * 3), np.linspace(.04, .98, 12)], 1) for x in (.24, .5, .76)]),
              tufo=(np.array([(1.05, 0), (1.05, .75), (.90, 1.22), (.5, 1.58), (.10, 1.22), (-.05, .75), (-.05, 0)]), [[(.5, .30), (.5, 1.40)], [(.24, .30), (.29, 1.15)], [(.76, .30), (.71, 1.15)]]),
              escama=(_u(.50, .55, .62), []), pena=(_u(.49, .95, .42), [[(.5, .1), (.5, 1.25)]]), tijolo=(np.array([(.03, .05), (.97, .05), (.97, .95), (.03, .95)]), []))


def fiadas(L, E, D, n, m, forma='cacho', cor=LAPIS, z=.012, cai=0., alterna=True, dz=.0005, risco=RISCO, risco_cor=BETUME, fio=.0021, red=.0024, omb=.007, sobe=0., v0=0., **k):
    """Rows of small pieces hung between two edges E and D (each from the top down), n rows of m pieces: the upper overlap the lower. cor: a colour, or f(row, column);
    m: a number, or f(row); cai: how much the rows sag; forma: a name in FORMAS or (outline, [lines]) in a cell's own measures (across 0…1, down 0…1 and beyond)."""
    e, d = ao_longo(E), ao_longo(D); f, li = FORMAS[forma] if isinstance(forma, str) else forma; f = np.asarray(f, float)
    def P(u, v):
        a, b = e(v), d(v); q = (e(v + .02) - e(max(0, v - .02)) + d(v + .02) - d(max(0, v - .02))); q = q / max(np.hypot(*q), 1e-9); u = min(1.03, max(-.03, u)); return a + (b - a) * u + q * cai * 4 * u * (1 - u)
    for i in range(n - 1, -1, -1):
        mm = m(i) if callable(m) else m; h = .5 * (i % 2) if alterna else 0; v = v0 + (1 - v0) * i / n; dv = (1 - v0) / n
        for j in range(mm + (1 if h else 0)):
            u = (j - h) / mm; g = lambda q: np.array([P(u + a / mm, v + b * dv) for a, b in np.asarray(q, float)]); L.pc(cv(g(f), 2) if len(f) > 4 else g(f), cor(i, j) if callable(cor) else cor, z + (n - 1 - i) * dz, red=red, omb=omb, fio=fio, **k)
            if risco: [L.gr(g(q), risco, risco_cor) for q in li]


def franja(L, pts, comp, n, cor=CONCHA, z=.012, larg=.8, ang=None, risco=True, varia=.0, **k):
    """A fringe hung from a line: n locks, each comp long, straight down (ang: along that way), a little gathered at the foot."""
    a = ao_longo(pts); r = np.random.default_rng(n)
    for i in range(n):
        p, q = a(i / n), a((i + 1) / n); w = (q - p); d = np.array([cos(ang), sin(ang)]) if ang is not None else np.array([0, -1.]); c = comp * (1 + r.uniform(-varia, varia)); g = w * (1 - larg) / 2
        L.pc(np.array([p, p + d * c * .7 + g * .5, p + d * c + w * .30, q + d * c - w * .30, q + d * c * .7 - g * .5, q]), cor(i) if callable(cor) else cor, z, fio=.0019, red=.0022, omb=.005, **k)
        if risco: L.gr([p + w * .5 + d * c * .15, p + w * .5 + d * c * .8], .0012)


def barra(L, pts, larg, n, cores=(OURO_, LAPIS, CORN), z=.014, forma='ret', borda=OURO_, fio_=.0022, **k):
    """A border run along a line: small stones in turn (ret, losango, conta), between two gold wires (borda)."""
    a = ao_longo(pts); L.pc(mo.fita(np.asarray(pts, float), larg * 1.0, (0, 0)), borda or BETUME, z - .0010, fio=FIO, **k); L.mancha(mo.fita(np.asarray(pts, float), larg * .66, (0, 0)), BETUME)
    for i in range(n):
        p, q = a((i + .5) / n), a((i + .52) / n); t = (q - p) / max(np.hypot(*(q - p)), 1e-9); m = np.array([-t[1], t[0]]); c = np.hypot(*(a((i + 1) / n) - a(i / n))) * .5; h = larg * .30; u = lambda x, y: p + t * x * c + m * y * h
        f = [u(-.86, -1), u(.86, -1), u(.86, 1), u(-.86, 1)] if forma == 'ret' else [u(-.95, 0), u(0, -1.1), u(.95, 0), u(0, 1.1)] if forma == 'losango' else [u(cos(b) * .8, sin(b)) for b in np.linspace(0, 6.28, 13)[:-1]]
        L.pc(np.array(f), cores[i % len(cores)], z, fio=0, red=.0022, omb=.004)


def contas(L, pts, r, n, cores=(OURO_, CORN, LAPIS), z=.018):
    """A string of beads; r in the place's own measure."""
    a = ao_longo(pts); [L.pc(bola(*a((i + .5) / n), r, n=14), cores[i % len(cores)], z, red=.0042, omb=.008, fio=.0018) for i in range(n)]


# ------------------------------ grounds of small stones ------------------------------
def campo(T, cor, passo=.026, jeito=None, box=(-.03, -.03, .83, .93), z=0., irr=.16, seed=7, prop=1.25, junta=.0013, mat=None, red=.0016, tom=None):
    """A ground of small stones in courses. cor: f(x, y, rng) → colour; jeito: how the courses run — None level, f(x, y) → (x, y) bends them,
    ('aro', cx, cy) rings round a point."""
    r = np.random.default_rng(seed); x0, y0, x1, y1 = box
    def pedra(q, c0):
        c = q.mean(0); d = q - c; q = c + d * np.maximum(1 - junta / np.maximum(np.hypot(*d.T), 1e-6) * 1.4, .3)[:, None]; k = cor(*c, r)
        if k is not None: T.forma(q, k, z, red, .006, mat=mat, tom=r.normal(0, .10) if tom is None else tom)
    if jeito and isinstance(jeito, tuple):
        _, cx, cy = jeito; R = max(hypot(a - cx, b - cy) for a in (x0, x1) for b in (y0, y1)); nr = int(R / passo) + 1
        for i in range(nr):
            a, b = i * R / nr, (i + 1) * R / nr; m = max(5, int(2 * pi * (a + b) / 2 / (passo * prop))); o = r.uniform(0, 1); s = np.sort((np.arange(m) + o + r.uniform(-irr, irr, m) * .8)) / m * 2 * pi
            for j in range(m):
                u, v = s[j], s[(j + 1) % m] + (2 * pi if j == m - 1 else 0); w = (u + v) / 2; X, Y = cx + cos(w) * (a + b) / 2, cy + sin(w) * (a + b) / 2
                if x0 - passo < X < x1 + passo and y0 - passo < Y < y1 + passo:
                    e = r.uniform(-1, 1, 2) * passo * irr * .25
                    pedra(np.array([(cx + cos(q) * g, cy + sin(q) * g) for q, g in ((u, a + e[0]), (v, a + e[0]), (v, b + e[1]), (w, b + e[1] + passo * .02), (u, b + e[1]))]), 0)
        return
    ny = int((y1 - y0) / passo) + 1; f = jeito or (lambda x, y: (x, y))
    for i in range(ny):
        a, b = y0 + i * (y1 - y0) / ny, y0 + (i + 1) * (y1 - y0) / ny; x = x0 - r.uniform(0, passo)
        while x < x1:
            w = passo * prop * r.uniform(1 - irr * 1.6, 1 + irr * 1.6); e = r.uniform(-1, 1, 4) * passo * irr * .30; pedra(np.array([f(x + e[0], a), f(x + w + e[1], a), f(x + w + e[2], b), f(x + e[3], b)], float), 0); x += w


def tons(*cs, k=.35):
    """f(x, y, rng): one of these colours, or something between two of them."""
    def f(x, y, r): a, b = cs[int(r.integers(len(cs)))], cs[int(r.integers(len(cs)))]; return mix(a, b, r.uniform(0, k))
    return f


def estrela(L, x, y, R, n=8, cor=OURO_, meio=CORN, z=.010, r0=.40, g=pi / 2, raios=0):
    """A star of n points, each point two facets; raios: thin rays between."""
    for i in range(raios): a = g + 2 * pi * (i + .5) / raios; L.pc([(x + cos(a + s) * q, y + sin(a + s) * q) for s, q in ((-.05, R * .45), (0, R * 1.05), (.05, R * .45))], OURO_, z - .001, fio=.0016)
    for i in range(n):
        a = g + 2 * pi * i / n; b = pi / n; P = lambda t, q: (x + cos(t) * q, y + sin(t) * q)
        for s, tom in ((-1, .12), (1, -.18)): L.pc([(x, y), P(a, R), P(a + s * b, R * r0)], cor, z, tom=tom, fio=.0018, red=.0036, omb=R * .3 * L.k if hasattr(L, 'k') else R * .3)
    if meio: L.pc(bola(x, y, R * .24), meio, z + .003, red=.0045, omb=.012); L.pc(bola(x, y, R * .10), OURO_, z + .006, red=.003, fio=.0016)


# ------------------------------ limbs and hands ------------------------------
def braco(L, S, E, W, w=(.15, .115, .105, .062), cor=MEL, z=.014, vol=.45, musc=True, bend=.12, **k):
    """An arm (or a leg) in one plate: shoulder, elbow, wrist; w: at the shoulder, over the elbow, below it, at the wrist — half widths."""
    S, E, W = (np.array(q, float) for q in (S, E, W)); n1, n2 = E - S, W - E; m = lambda d: np.array([-d[1], d[0]]) / max(np.hypot(*d), 1e-9); lado = np.sign(n1[0] * n2[1] - n1[1] * n2[0]) or 1
    A = ab([S, (S + E) / 2 - m(n1) * lado * np.hypot(*n1) * bend * .5, E], 14); B = ab([E, E + n2 * .4 - m(n2) * lado * np.hypot(*n2) * bend * .35, W], 14); q = lambda *v: (lambda t: 2 * np.interp(t, np.linspace(0, 1, len(v)), v))
    p = une(mo.fita(A, q(w[0], w[0] * 1.06, w[1] * 1.04, w[1]), (0, 0)), mo.fita(B, q(w[1], w[2] * 1.10, w[2] * .92, w[3] * 1.05, w[3]), (0, 0)), bola(*E, w[1]), bola(*S, w[0]))
    L.pc(p, cor, z, red=.0060, omb=w[1] * L.k * 1.1, vol=vol, larg=w[1] * L.k * .9, til=.3, **k)
    if musc:
        with L.dentro(p):
            d = m(n1) * lado; L.gr(ab([S + n1 * .45 - d * w[0] * .35, S + n1 * .68 - d * w[0] * .05, E - n1 * .10 + d * w[1] * .55], 6), [.0004, .0014, .0003], alfa=.55)
            L.gr(ab([E + n2 * .04 + m(n2) * lado * w[1] * .5, E + n2 * .25 + m(n2) * lado * w[2] * .30, E + n2 * .55], 6), [.0004, .0013, .0003], alfa=.5)
    return p


def bracelete(L, P, d, r, larg=.05, cor=OURO_, z=.020, pedra=CORN):
    """A cuff round a limb at P, the limb running along the angle d."""
    c, s = cos(d), sin(d); q = lambda x, y: (P[0] + c * x - s * y, P[1] + s * x + c * y)
    L.pc(cv([q(-larg, -r), q(-larg * .7, 0), q(-larg, r), q(larg, r), q(larg * 1.3, 0), q(larg, -r)], 4), cor, z, red=.004, omb=.010)
    L.pc(bola(*q(larg * .15, 0), larg * .55, n=14), pedra, z + .003, red=.0035, omb=.008, fio=.0018)


DEDOS = dict(aberta=([(.10, .44, -.10), (.02, .50, -.10), (-.06, .47, -.12), (-.16, .37, -.15)], (.95, .40, -.35)), solta=([(.06, .42, -.55), (-.02, .48, -.65), (-.10, .45, -.75), (-.20, .35, -.85)], (.70, .38, -.55)),
             segura=([(.10, .42, -1.5), (.02, .47, -1.6), (-.06, .44, -1.7), (-.15, .34, -1.8)], (.30, .42, -1.1)), leque=([(.36, .43, -.10), (.13, .50, -.05), (-.10, .48, .0), (-.34, .38, .05)], (1.15, .40, -.30)),
             aponta=([(.04, .52, -.04), (-.06, .30, -2.3), (-.10, .28, -2.4), (-.16, .25, -2.4)], (.42, .36, -.95)), pinca=([(.16, .42, -1.15), (.00, .45, -.80), (-.10, .43, -.70), (-.22, .35, -.60)], (.55, .42, -.30)))


def mao(L, x, y, g, k, pose='aberta', cor=MEL, z=.018, vira=False, vol=.35, unha=True):
    """A hand: the wrist at (x, y), its fingers along the angle g, k long from the wrist to the middle finger's tip; the thumb is up (vira: down). pose: a name in
    DEDOS or ([(angle, length, curl) × 4], the thumb's). All of one plate, its fingers parted by cuts."""
    M = L.em(x, y, k, g); M.v = M.v ^ False; e = -1 if vira else 1; ds, pl = DEDOS[pose] if isinstance(pose, str) else pose; F = lambda P: np.asarray(P, float) * [1, e]
    def dedo(b, a, c, cu, w):
        t = np.linspace(0, 1, 12); an = a + cu * t ** 1.1
        q = np.stack([b[0] + np.concatenate([[0], np.cumsum(np.cos(an[1:]))]) * c / 11, b[1] + np.concatenate([[0], np.cumsum(np.sin(an[1:]))]) * c / 11], 1)
        return q, mo.fita(F(q), lambda u: w * (1.0 - .22 * u) * (1.04 if .30 < u < .42 or .62 < u < .70 else 1), (1, 1))
    base = [(.46, .170), (.50, .058), (.48, -.056), (.43, -.158)]; W = (.120, .124, .118, .102); Q = [dedo(b, *d, w) for b, d, w in zip(base, ds, W)]; qp, fp = dedo((.14, .150), pl[0], pl[1], pl[2], .135)
    palma = cv(F([(-.04, .135), (.12, .200), (.32, .232), (.47, .222), (.525, .10), (.525, -.06), (.46, -.205), (.28, -.215), (.10, -.165), (-.04, -.130)]), 5); tudo = une(palma, fp, *[f for _, f in Q])
    M.pc(tudo, cor, z, red=.0050, omb=.055 * M.k, vol=vol, larg=.10 * M.k, til=.4)
    for (q, f), b in zip(Q, base): M.modela(mo.fita(F(q), .05), .0014, .03, tudo); M.risco(f, 0, None, .0)
    with M.dentro(tudo):
        for i in range(3):
            a, b = Q[i][0], Q[i + 1][0]; j = min(len(a), len(b)); mei = (a[:j] + b[:j]) / 2; ok = np.hypot(*(a[:j] - b[:j]).T) < .165; ok[0] = True
            mei = mei[:max(3, int(np.argmin(ok)) if not ok.all() else j)]; M.gr(F(np.vstack([[mei[0] - [.05, 0]], mei])), [.0006, .0017, .0016])
        M.gr(F(ab([(.10, .10), (.20, .150), (.27, .235)], 6)), [.0004, .0014, .0012])
    if unha:
        [M.pc(mo.poe(bola(0, 0, .050, .030, n=12), *(F([q[-1]])[0] + F([(cos(a_) * .005, sin(a_) * .005)])[0]), a_ * e), CONCHA, z + .0012, fio=.0010, red=.0012, vol=0) for q,
            a_ in ((np.asarray(qq), atan2(*(qq[-1] - qq[-3])[::-1])) for qq in [a for a, _ in Q] + [qp])]
    return M


def punho_(L, x, y, g, k, cor=MEL, z=.022, vira=False, vol=.35):
    """A fist closed on a shaft that crosses it (draw the shaft first): the wrist at (x, y), the arm coming along g; k as in `mao`. The thumb lies over the fingers."""
    M = L.em(x, y, k, g); e = -1 if vira else 1; F = lambda P: np.asarray(P, float) * [1, e]
    M.pc(cv(F([(-.04, .135), (.12, .215), (.30, .260), (.42, .22), (.45, 0), (.42, -.22), (.28, -.250), (.10, -.175), (-.04, -.130)]), 5), cor, z, red=.0055, omb=.06 * M.k, vol=vol, larg=.10 * M.k, til=.4)
    for i, (yy, w, a) in enumerate(((.185, .130, .62), (.060, .134, .65), (-.066, .130, .63), (-.185, .116, .58))):
        M.pc(cv(F([(.27, yy + w * .48), (a - .08, yy + w * .50), (a, yy), (a - .08, yy - w * .50), (.27, yy - w * .48), (.22, yy)]), 4), cor, z + .003, red=.0045, omb=.05 * M.k, vol=vol,
            larg=.05 * M.k, fio=.0017, til=.4)
    M.pc(cv(F([(.06, .12), (.20, .235), (.38, .25), (.50, .175), (.485, .095), (.36, .120), (.22, .06)]), 5), cor, z + .0065, red=.0045, omb=.05 * M.k, vol=vol, larg=.05 * M.k, fio=.0018, til=.4)
    M.pc(mo.poe(bola(0, 0, .048, .032, n=12), *F([(.445, .150)])[0], -.5 * e), CONCHA, z + .0085, fio=.0010, red=.0012); return M


# ------------------------------ the head from the side ------------------------------
def olho_(L, P, iris, cor=LAPIS, z=.016, palpebra=True, brilho=True, branco=NACAR, r=.043):
    """An eye set as these people set it: a plate of shell in a thick rim of bitumen, the iris a stone, its light."""
    f = L.pc(P, branco, z, fio=.0050, red=.0030, omb=.010, til=0, mat='pele')
    with L.dentro(P): L.pc(bola(*iris, r), cor, z + .0012, fio=.0024, red=.0026, omb=.010, til=0); L.pc(bola(*iris, r * .48), BETUME, z + .0020, fio=0, red=.002, omb=.006, til=0)
    if brilho: L.mancha(bola(iris[0] - r * .34, iris[1] + r * .42, r * .24, n=10), '#fffdf4')
    return f


def perfil(L, pele=MEL, nz=0., qx=0., ts=0., bo=0., idade=0., fem=False, iris=LAPIS, sobr=EBANO, labio=None, olho=1., z=.012, orelha=True, brinco=OURO_, pescoco=True, zanga=0., corado=CORN2, lança=0.):
    """A head seen from the side, looking to +x (chin to crown = 1). nz qx ts bo: the nose, the chin, the brow, the open mouth (−1…2); idade 0…1; zanga: the brow comes down.
    → its outline. Hair, beard and hats are set over it."""
    n, k, t, b = nz * .040, qx * .032, ts * .024, bo * .040; c_ = mo.curva; labio = labio or mix(pele, CORN, .62)
    P = np.vstack([c_([(.300 + t, .376), (.372 + t, .240), (.402 + t * .5, .120), (.410, .050)], 6), c_([(.462 + n * .6, -.068), (.514 + n, -.150), (.500 + n, -.188), (.436, -.202)], 5),
        c_([(.440, -.226), (.458, -.254), (.428, -.278), (.418, -.284 - b * .5), (.446, -.310 - b), (.426, -.344 - b)], 5),
        c_([(.406 + k * .5, -.370 - b), (.424 + k, -.418 - b), (.396 + k, -.478 - b), (.326, -.508 - b)], 6), c_([(.326, -.508 - b), (.222, -.480), (.142, -.505), (.100, -.60), (.115, -.80)], 6),
        [(-.270, -.80)], c_([(-.262, -.6), (-.28, -.28), (-.388, -.04), (-.400, .2), (-.288, .4), (-.06, .508), (.16, .48), (.300 + t, .376)], 6)])
    if not pescoco: P = np.vstack([P[:len(P) // 2 - 12], [(-.20, -.42)], P[-37:]])
    f = L.pc(P, pele, z, red=.0085, omb=.045 * L.k / .2, til=.2); S, S2 = mix(pele, CORN3, .55), mix(pele, '#2c1410', .75)
    # (under the jaw)
    L.sombra(np.vstack([c_([(.36, -.50 - b), (.222, -.474), (.08, -.40), (-.05, -.24)], 6), c_([(-.17, -.24), (-.22, -.6), (-.27, -.80)], 5), [(.115, -.80)],
        c_([(.10, -.60), (.142, -.52), (.326, -.515 - b)], 5)]), S2, .62, .035, P)
    L.sombra(cv([(.02, -.16), (.15, -.15), (.26, -.25), (.33, -.42), (.20, -.45), (.05, -.33)]), S, .42, .050, P); L.sombra(cv([(-.28, .42), (-.05, .28), (.02, .05), (-.1, -.2), (-.45, 0)]), S, .40, .06, P)
    # (the socket, the side of the nose)
    L.sombra(cv([(.200, .10), (.30, .125), (.40, .10), (.405, .03), (.36, -.02), (.21, -.02)]), S, .55, .030, P)
    L.sombra(cv([(.395, .02), (.425, -.06), (.452, -.14), (.425, -.17), (.385, -.10)]), S, .50, .018, P)
    L.sombra(bola(.245, -.150, .085), corado, .30 + .10 * fem, .05, P); L.sombra(bola(.30, .29, .10), '#fff2d8', .35, .05, P); L.sombra(cv([(.42, .02), (.49, -.10), (.51, -.15), (.47, -.08)]), '#fff2d8', .55, .012, P)
    L.modela(bola(.235, -.130, .085, .07), .0060, .045); L.modela(cv([(.20, .06), (.30, .08), (.39, .05), (.36, -.03), (.22, -.03)]), -.0050, .025)
    L.modela(cv([(.14, .13), (.26, .175), (.38, .15), (.39, .115), (.26, .135), (.15, .095)]), .0045, .018)
    L.modela(cv([(.40, .06), (.47, -.08), (.50, -.15), (.44, -.17), (.40, -.08)]), .0045, .016)
    L.modela(cv([(.33, -.255), (.45, -.245), (.45, -.32 - b), (.35, -.31 - b)]), .0036, .014); L.modela(bola(.375, -.425 - b, .055), .0040, .028)
    L.modela(bola(.12, .30, .16), .0040, .08)
    # the eye, the brow
    O = np.vstack([c_([(.182, .008), (.236, .060), (.300, .074), (.368, .040)], 7), c_([(.356, .000), (.298, -.028), (.232, -.018)], 5)]); O = (O - [.28, .02]) * [1., olho] + [.28, .02]; olho_(L, O, (.316, .022 + .004 * olho), iris, z + .004, r=.044)
    L.gr(c_([(.165, -.006), (.232, .066), (.302, .084), (.378, .044)], 7), [.0020, .0042, .0044, .0024], alfa=1)
    L.gr(c_([(.205, .080), (.29, .110), (.366, .082)], 6), [.0004, .0014, .0008], alfa=.55)
    L.gr(c_([(.205, -.052), (.275, -.066), (.335, -.045)], 6), [.0003, .0011 + .0008 * idade, .0004], alfa=.5)
    d = zanga * .035; L.pc(mo.fita(c_([(.125, .088 + d), (.200, .160 + d), (.300, .172), (.398, .122 - d)], 8), [.018, .036, .036, .022], (1, 1)), sobr, z + .004, red=.003, omb=.006, fio=.0016)
    # the nose's wing, the mouth
    L.gr(c_([(.408 + n * .5, -.118), (.394 + n * .5, -.156), (.414 + n * .5, -.186), (.440 + n * .5, -.176)], 6), [.0006, .0020, .0022, .0012]); L.mancha(bola(.456 + n * .6, -.183, .016, .008, .3), BETUME, .8)
    L.pc(c_([(.335, -.284), (.395, -.262), (.440, -.248), (.459, -.256), (.430, -.279)], 5, True), labio, z + .003, fio=0, red=.002, omb=.006, mat='corn', til=0)
    L.pc(c_([(.345, -.290 - b * .3), (.420, -.284 - b * .5), (.447, -.310 - b), (.405, -.332 - b)], 5, True), mix(labio, '#ffd9c0', .18), z + .003, fio=0, red=.0025, omb=.007, mat='corn', til=0)
    if bo > .4: L.mancha(c_([(.350, -.286), (.424, -.277), (.424, -.284 - b * .6), (.36, -.296 - b * .5)], 5, True), '#3a100c')
    L.gr(c_([(.318, -.290 + lança), (.345, -.286), (.390, -.276), (.428, -.281)], 6), [.0012, .0018, .0018, .0010], alfa=.95); L.gr(c_([(.385, -.360 - b), (.412, -.366 - b)], 4), .0010, alfa=.5)
    if idade > .15:
        L.gr(c_([(.375 + n * .3, -.170), (.325, -.225), (.300, -.300)], 6), [.0006, .0019, .0006], alfa=.4 + .5 * idade)
        [L.gr(c_([(.16 - .012 * i, .02 - .030 * i), (.12, .022 - .042 * i), (.075, .03 - .056 * i)], 5), [.0010, .0012, .0003], alfa=.6 * idade) for i in range(3)]
    if idade > .4:
        [L.gr(c_([(.13 + .02 * i, .245 + .06 * i), (.24, .262 + .055 * i), (.345 - .020 * i, .242 + .055 * i)], 6), [.0003, .0014, .0004], alfa=.65 * idade) for i in range(3)]
        L.gr(c_([(.21, -.075), (.28, -.100), (.345, -.070)], 6), [.0003, .0015, .0004], alfa=.6)
    if orelha:
        L.pc(cv([(-.010, .070), (-.075, .085), (-.120, .030), (-.095, -.060), (-.040, -.140), (.000, -.105), (.008, -.02)], 6), pele, z + .005, red=.004, omb=.012, vol=.4, larg=.006, fio=.0020)
        L.gr(c_([(-.022, .040), (-.070, .044), (-.082, .000), (-.048, -.060), (-.030, -.030)], 6), .0015)
        if brinco: L.pc(cv([(-.030, -.130), (-.075, -.185), (-.075, -.245), (-.020, -.275), (.035, -.245), (.030, -.185)], 6), brinco, z + .010, red=.004, omb=.010); L.pc(bola(-.022, -.215, .022, n=12), CORN, z + .013, fio=.0014)
    return f


def barba_perfil(L, cor=EBANO, comp=.60, filas=6, col=6, z=.018, cor2=None, forma='cacho', risco_cor=OURO_, bigode=True, larg=1., aberta=0., alterna_=True):
    """The long squared beard from the ear to under the lip, in rows of curls; comp: how far below the chin it falls."""
    y = -.42 - comp; E = [(.440, -.352), (.468 * larg + aberta * .3, -.46), (.466 * larg + aberta * .8, -.46 - comp * .5), (.430 * larg + aberta, y)]
    D = [(-.030, -.040), (-.045, -.24), (-.020 - aberta * .3, -.38), (.020 - aberta, -.44 - comp * .5), (.070 - aberta, y)]
    f2 = (lambda i, j: cor2 if cor2 and i % 2 else cor); fiadas(L, ab(E, 8), ab(D, 8), filas, col, (lambda q: q)(forma), f2, z, .055, risco_cor=risco_cor, dz=.0006)
    if bigode:
        L.pc(cv([(.452, -.232), (.385, -.222), (.305, -.262), (.262, -.345), (.300, -.380), (.350, -.315), (.420, -.268), (.455, -.258)], 6), cor, z + .006, red=.0035, omb=.010)
        [L.gr(ab([(.435 - .02 * i, -.240 - .006 * i), (.355, -.262 - .012 * i), (.300 + .010 * i, -.345 - .008 * i)], 6), .0010, risco_cor, alfa=.7) for i in range(3)]


def chifres(L, n=3, z=.022, cor=OURO_, casco=LAPIS, topo=True, k=1., fila=.135):
    """The crown of horns, from the side: a cap of stone with n pairs of horns, each running round the head to rise before the brow."""
    L = L.em(0, 0, k); h = .20 + fila * n
    L.pc(np.vstack([mo.curva([(.33, .20), (.345, .20 + h * .45), (.24, .22 + h * .85), (.03, .26 + h), (-.20, .22 + h * .82), (-.36, .18 + h * .40), (-.41, .14)], 7),
        mo.curva([(-.41, .14), (-.05, .165), (.33, .20)], 6)]), casco, z - .002, red=.007, omb=.03, vol=.4, larg=.015)
    for i in range(n):
        y, q = .195 + fila * i, 1 - .13 * i; P = ab([(-.42 * q, y - .03), (-.16 * q, y + .012), (.16 * q, y + .008), (.37 * q, y + .012), (.525 * q, y + .085), (.545 * q, y + .225), (.490 * q, y + .315)], 9)
        L.pc(mo.fita(P, lambda u: .098 * q * (1 - u ** 1.8) ** .62 + .006, (0, 1)), cor, z + .003 + .0012 * (n - i), red=.0050, omb=.011)
        [L.gr(P[j:j + 2] + (P[j + 1] - P[j])[::-1] * [-1, 1] * s, .0010, alfa=.5) for j in (22, 26, 30, 34) for s in (.0,)]
    if topo: y = .24 + h; L.pc(cv([(-.07, y - .03), (-.05, y + .05), (.03, y + .09), (.11, y + .05), (.13, y - .03)], 5), cor, z + .002, red=.004); L.pc(bola(.03, y + .035, .032), CORN, z + .006, fio=.0018, red=.004)


# ------------------------------ the head turned to us ------------------------------
class Rosto:
    """A head that looks at us, turned by yaw (to +x) and bowed by pitch: what is said in the face's own places (x across, y up, chin −.5, crown .5, d out of it) is mapped as on a
    solid. R = Rosto(L, .4); R.pele(MEL); R.feicoes(); R.m([(x, y), …]) for what is worn; R.anel(y, e): the line round the head at a height, e wider than it."""
    YW = np.array([-.515, -.50, -.46, -.38, -.26, -.10, .05, .20, .33, .43, .485, .505]); W_ = np.array([.045, .115, .180, .245, .300, .338, .352, .355, .325, .245, .13, .02])
    Z_ = np.array([.36, .39, .40, .395, .395, .385, .375, .385, .35, .26, .15, .03])
    def __init__(s, L, yaw=0., pitch=0., largo=1., queixo=1.): s.L, s.t, s.b, s.l, s.q, s.z, s.cor = L, yaw, pitch, largo, queixo, .014, MEL
    def w(s, y): q = np.interp(y, s.YW, s.W_) * s.l; return np.where(y < -.2, q * (1 + (s.q - 1) * np.clip((-.2 - y) / .25, 0, 1)), q)
    def zf(s, y): return np.interp(y, s.YW, s.Z_)
    def m(s, P, d=0.):
        P = np.asarray(P, float); x, y = P[:, 0], P[:, 1]; d = P[:, 2] if P.shape[1] > 2 else d; w = np.maximum(s.w(y), 1e-3); z = s.zf(y) * np.sqrt(np.maximum(1 - np.clip(x / w, -1, 1) ** 2, 0)) + d
        return np.stack([x * cos(s.t) + z * sin(s.t) - .20 * sin(s.t), y * cos(s.b) - (z - .2) * sin(s.b)], 1)
    def anel(s, y, e=0., a0=-pi / 2, a1=pi / 2, n=22):
        a = np.linspace(a0, a1, n) - s.t; w, D = float(s.w(np.array(y))) + e, float(s.zf(np.array(y))) + e; x, z = w * np.sin(a), D * np.cos(a); return np.stack([x * cos(s.t) + z * sin(s.t) - .20 * sin(s.t), y * cos(s.b) - (z - .2) * sin(s.b)], 1)
    def contorno(s, y0=-.515, y1=.505):
        ys = np.linspace(y0, y1, 60); A = [s.anel(y, 0, n=25) for y in ys]; dd = np.array([q[np.argmax(q[:, 0])] for q in A]); ee = np.array([q[np.argmin(q[:, 0])] for q in A]); return np.vstack([dd, ee[::-1]])
    def pele(s, cor=MEL, z=.014, pescoco=(.20, -.86)):
        L = s.L; s.cor, s.z = cor, z; S2 = mix(cor, '#2c1410', .75)
        if pescoco:
            w, y = pescoco
            p = L.pc(cv([(-w * .92, -.25), (-w * .95, -.6), (-w * 1.25, y), (w * 1.25, y), (w * .95, -.6), (w * .92, -.25)], 5), cor, z - .004, red=.006, omb=.04, vol=.4, larg=.02, til=.2)
            L.sombra(np.vstack([s.contorno() + [.02, -.10]]), S2, .62, .05, p)
        s.f = L.pc(s.contorno(), cor, z, red=.0110, omb=.060 * L.k / .2, til=.15); return s.f
    def feicoes(s, iris=LAPIS, sobr=EBANO, labio=None, olho=1., idade=0., fem=False, nariz=1., boca=0., sorri=0., olha=0., zanga=0., corado=CORN2, sob_larg=1., baixa=0.):
        """Eyes, brows, nose, mouth, with their hollows. olha: where the eyes go (−1…1); baixa: the lids half down (0…1)."""
        L, m, z, f, cor = s.L, s.m, s.z, s.f, s.cor; c_ = mo.curva; S, S2 = mix(cor, CORN3, .55), mix(cor, '#2c1410', .72); labio = labio or mix(cor, CORN, .60); far = 1 if s.t >= 0 else -1; k = min(1, abs(s.t) * 2)
        for e in (1, -1):
            L.sombra(m(cv([(.05 * e, .11), (.16 * e, .125), (.27 * e, .09), (.27 * e, .0), (.16 * e, -.035), (.06 * e, .0)])), S, .48, .030, f)
            L.sombra(m(bola(.185 * e, -.13, .075)), corado, .24 + .12 * fem, .045, f); L.modela(m(bola(.18 * e, -.105, .075, .055)), .0050, .040)
            L.modela(m(cv([(.07 * e, .07), (.16 * e, .085), (.25 * e, .05), (.24 * e, -.02), (.08 * e, -.015)])), -.0050, .022)
        L.sombra(m(cv([(-.33, .2), (-.345, 0), (-.30, -.25), (-.2, -.42), (-.24, -.2), (-.27, .05)]) * [far * -1 * -1, 1]), S, .30, .05, f)
        L.sombra(np.vstack([m([(x, y) for x, y in ((.36, .3), (.36, 0), (.30, -.26), (.17, -.47), (0, -.51))]),
            m([(x, y) for x, y in ((.05, -.45), (.17, -.32), (.24, -.1), (.27, .15), (.25, .35))])]), S2, .34, .045, f)
        L.sombra(m(bola(-.04, .27, .11, .07)), '#fff2d8', .35, .05, f); L.modela(m(bola(0, .26, .16, .09)), .0035, .08)
        # the nose: its ridge stands out (d); one side in shade; the wings, the tip
        N = nariz; ri = np.array([(0, .10, .02), (0, .02, .045 * N), (0, -.06, .080 * N), (0, -.125, .118 * N)]); R_ = m(ab(ri, 6) if False else ri)
        a = np.array([(.030, .10, .0), (.034, .0, .02), (.052, -.07, .045), (.080 * N, -.125, .025), (.074 * N, -.160, .025), (.030, -.168, .07), (0, -.172, .085 * N)])
        esq = a * [-1, 1, 1]
        dd, ee = m(a), m(esq); L.sombra(np.vstack([c_(np.vstack([R_, m([(0, -.150, .115 * N)])]), 5), c_(dd[::-1][1:], 5)]), S2, .46, .012, f)
        corpo = np.vstack([c_(dd, 5), c_(ee[::-1], 5)]); L.modela(corpo, .0050, .016); L.modela(mo.fita(c_(R_, 5), .045), .0050, .012); L.modela(bola(*R_[-1], .040), .0040, .016)
        L.sombra(mo.fita(c_(R_, 5) - [.006, 0], .020), '#fff2d8', .60, .009, f)
        lado = ee if s.t < 0 else dd
        per = c_(np.vstack([m([(far * .055, .115, .0)]), m([(far * .024, .03, .035)]), m([(far * .022, -.06, .080 * N)]), m([(far * .012, -.128, .125 * N)]), m([(far * .010, -.158, .108 * N)])]),
            6) if k > .25 else c_(np.vstack([m([(.050, .120, 0.)]), m([(.028, .02, .03)]), m([(.036, -.075, .05)])]), 6)
        L.gr(per, [.0006, .0016, .0020, .0016], alfa=.80)
        for q, e in ((dd, 1), (ee, -1)): L.gr(c_(q[2:6] * [1, 1], 5), [.0003, .0018, .0020, .0010], alfa=.85); L.mancha(mo.poe(bola(0, 0, .020, .010, n=12), *m([(.036 * e * N, -.163, .055)])[0], .3 * e), BETUME, .82)
        # the eyes, big and open as these people set them
        for e in (1, -1):
            g = lambda P: m((np.asarray(P, float) - [.160, .028]) * [e, olho] + [.160 * e, .028]); c = 1 - baixa * .55
            O = g(np.vstack([c_([(.070, .008), (.105, .058 * c + .01 * (1 - c)), (.165, .078 * c), (.225, .056 * c), (.258, .022)], 6), c_([(.232, -.012), (.168, -.034), (.105, -.020)], 5)]))
            olho_(L, O, g([(.162 + olha * .030 * e, .022 - .012 * baixa)])[0], iris, z + .005, r=.043 * (.94 if e == far else 1))
            L.gr(g(c_([(.060, -.002), (.103, .066 * c), (.165, .089 * c), (.228, .064 * c), (.275, .018)], 7)), [.0020, .0040, .0048, .0040, .0016], alfa=1)
            L.gr(g(c_([(.090, .090), (.165, .118), (.245, .085)], 6)), [.0004, .0014, .0005], alfa=.6)
            L.gr(g(c_([(.100, -.060), (.165, -.078), (.232, -.052)], 6)), [.0003, .0011 + .0010 * idade, .0004], alfa=.55); dz = zanga * .040
            q = m(c_([(.030 * e, .118 - dz), (.110 * e, .165 - dz * .3), (.200 * e, .172 * sob_larg), (.290 * e, .105)], 7), .02)
            L.pc(mo.fita(q, [.024, .040, .036, .012], (1, 1)), sobr, z + .006, red=.003, omb=.006, fio=.0016)
            if idade > .2:
                [L.gr(m(c_([(.275 * e, .01 - .02 * i), (.305 * e, .012 - .035 * i), (.330 * e, .02 - .05 * i)], 5)), [.0010, .0011, .0003], alfa=.6 * idade) for i in range(3)]
                L.gr(m(c_([(.085 * e, -.135, ), (.130 * e, -.200), (.140 * e, -.290)], 6), .01), [.0006, .0019, .0005], alfa=.35 + .5 * idade)
        if idade > .4: [L.gr(m(c_([(-.17, .235 + .05 * i), (0, .250 + .05 * i), (.17, .235 + .05 * i)], 6)), [.0003, .0014, .0003], alfa=.6 * idade) for i in range(3)]
        if zanga > .3: [L.gr(m([(.016 * e, .10, .02), (.022 * e, .165, .01)]), [.0016, .0005], alfa=.8) for e in (1, -1)]
        # the mouth
        u = sorri * .030; b = boca * .045; W = .105 + .020 * sorri; y = -.262; o = .035
        L.modela(m(cv([(-W, y), (-.05, y + .036), (.05, y + .036), (W, y), (.05, y - .055 - b), (-.05, y - .055 - b)]), .02), .0045, .018); L.sombra(m(bola(0, y - .085 - b, .07, .018)), S2, .35, .014, f)
        L.pc(m(np.vstack([c_([(-W, y + u), (-.045, y + .026), (-.015, y + .032), (0, y + .024), (.015, y + .032), (.045, y + .026), (W, y + u)], 5),
            c_([(W, y + u), (.045, y - .002), (0, y - .006), (-.045, y - .002), (-W, y + u)], 5)]), o), labio, z + .004, fio=0, red=.0025, omb=.008, mat='corn', til=0)
        if b:
            L.mancha(m(np.vstack([c_([(-W * .85, y + u * .8), (0, y - .002), (W * .85, y + u * .8)], 6), c_([(W * .5, y - b * .8), (0, y - b), (-W * .5, y - b * .8)], 6)]), o), '#2e0d0a')
            L.pc(m(np.vstack([c_([(-W * .55, y + .0), (0, y - .004), (W * .55, y + .0)], 5), c_([(W * .5, y - b * .32), (0, y - b * .36), (-W * .5, y - b * .32)], 5)]), o), CONCHA, z + .0045, fio=0,
                red=.001)
        L.pc(m(np.vstack([c_([(-W * .92, y + u - b * .2), (0, y - .008 - b), (W * .92, y + u - b * .2)], 6),
            c_([(W * .92, y + u - b * .2), (.045, y - .046 - b), (0, y - .050 - b), (-.045, y - .046 - b), (-W * .92, y + u - b * .2)], 5)]), o), mix(labio, '#ffd9c0', .18), z + .004, fio=0,
            red=.0032, omb=.010, mat='corn', til=0)
        if not b: L.gr(m(c_([(-W - .012, y + u * 1.4 + .002), (-.045, y - .003), (0, y - .007), (.045, y - .003), (W + .012, y + u * 1.4 + .002)], 6), o), [.0010, .0019, .0019, .0019, .0010], alfa=.95)
        if sorri > .3: [L.gr(m(c_([((W + .020) * e, y + u * 1.6 + .020), ((W + .032) * e, y + u * 1.2 - .004), ((W + .018) * e, y - .028)], 5), .02), [.0004, .0013, .0004], alfa=.6) for e in (1, -1)]
    def barba(s, cor=EBANO, comp=.5, filas=6, col=9, z=None, forma='cacho', risco_cor=OURO_, larg=1., cor2=None, bigode=True, alto=-.06):
        """The great beard: from ear to ear, under the lip, then down in squared rows."""
        z = s.z + .006 if z is None else z; m = s.m; L = s.L; c_ = mo.curva; y = -.47 - comp; q = s.anel(-.47, .10); dx = (q[:, 0].max() + q[:, 0].min()) / 2
        E = [m([(-.335 * s.l, alto)])[0], m([(-.325 * s.l, -.24)])[0] + [-.02, 0], (dx - .315 * larg, -.44), (dx - .315 * larg, -.44 - comp * .5), (dx - .270 * larg, y)]
        D = [m([(.335 * s.l, alto)])[0], m([(.325 * s.l, -.24)])[0] + [.02, 0], (dx + .315 * larg, -.44), (dx + .315 * larg, -.44 - comp * .5), (dx + .270 * larg, y)]
        # two locks of cheek, then the rows: they start where the lip ends
        boca_ = m(cv([(-.128, -.225), (0, -.205), (.128, -.225), (.118, -.300), (.050, -.338), (0, -.345), (-.050, -.338), (-.118, -.300)], 6), .03)
        reg = np.vstack([ab(E, 8), ab(D, 8)[::-1]])
        bl = skia.Op(L_via(np.vstack([[(E[0][0] - .2, E[0][1] + .02)], m(c_([(-.34 * s.l, alto + .02), (-.255, -.150), (-.135, -.205), (.135, -.205), (.255, -.150), (.34 * s.l, alto + .02)], 6), .0),
            [(D[0][0] + .2, D[0][1] + .02)], [(D[-1][0] + .3, y - .3), (E[-1][0] - .3, y - .3)]])), L_via(boca_), skia.PathOp.kDifference_PathOp)
        with L.dentro(bl): fiadas(L, ab(E, 8), ab(D, 8), filas, col, forma, (lambda i, j: cor2 if cor2 and i % 2 else cor), z, .10, risco_cor=risco_cor, dz=.0006)
        if bigode:
            for e in (1, -1):
                p = m(cv([(.004 * e, -.196), (.060 * e, -.196), (.125 * e, -.232), (.165 * e, -.310), (.150 * e, -.360), (.118 * e, -.300), (.060 * e, -.240), (.006 * e, -.232)], 6), .035)
                L.pc(p, cor, z + .006, red=.0035, omb=.010, fio=.0022)
                [L.gr(m(ab([(.020 * e, -.206 - .010 * i), (.085 * e, -.222 - .012 * i), (.140 * e, -.300 - .008 * i)], 6), .035), .0010, risco_cor, alfa=.7) for i in range(2)]
    def cabelo(s, cor=EBANO, comp=.62, n=5, m=3, larg=.20, z=None, risco_cor=OURO_, forma='onda', alto=.22):
        """Hair that falls on both sides to the shoulders (told before the skin: it lies behind)."""
        z = s.z - .003 if z is None else z; A = s.anel(alto, .015); B = s.anel(-.2, .0)
        for e in (1, -1):
            x = A[:, 0].max() if e > 0 else A[:, 0].min(); b = B[:, 0].max() if e > 0 else B[:, 0].min()
            E = [(x - .10 * e, alto), (b - .09 * e, -.15), (b - .06 * e, -.35), (b - .02 * e, -comp)]
            D = [(x + .03 * e, alto), (x + larg * .75 * e, -.05), (x + larg * 1.05 * e, -.35), (b + larg * 1.15 * e, -comp)]
            fiadas(s.L, ab(E, 6), ab(D, 6), n, m, (lambda q: q)(forma), cor, z, risco_cor=risco_cor)
    def gorro(s, cor=LAPIS2, banda=OURO_, copa=LAPIS, y=.17, h=.17, z=None, n=2, m=11, risco_cor=OURO_, joia=CORN):
        """The king's cap: a round crown inside a high rolled brim of curled wool, a gold band under it."""
        L = s.L; z = s.z + .007 if z is None else z; A, B = s.anel(y, .045), s.anel(y + h, .075); c = B[:, 0].mean(); w = (B[:, 0].max() - B[:, 0].min()) / 2
        L.pc(np.vstack([B, mo.curva([B[-1], (c + w * .86, y + h + .16), (c, y + h + .245), (c - w * .86, y + h + .16), B[0]], 9)]), copa, z - .002, red=.010, omb=.045, vol=.4, larg=.02)
        L.pc(np.vstack([A, B[::-1]]), cor, z, red=.004); T_ = np.linspace(0, 1, m + 1); at = [ao_longo(B), ao_longo(A)]
        for i in range(n - 1, -1, -1):
            for j in range(m):
                g = lambda q: np.array([at[0]((j + a) / m) * (1 - (i + b * .9) / n) + at[1]((j + a) / m) * (i + b * .9) / n for a, b in np.asarray(q, float)])
                L.pc(cv(g(FORMAS['cacho'][0]), 2), cor, z + .002 + (n - i) * .0006, fio=.0019, red=.003, omb=.008); L.gr(g(FORMAS['cacho'][1][0]), .0012, risco_cor)
        L.pc(mo.fita(s.anel(y - .020, .040), .062, (0, 0)), banda, z + .005, red=.004, omb=.010); q = s.m([(0, y - .02)], .07)[0]
        joia and [L.pc(bola(*q, .050, n=18), banda, z + .008, red=.004), L.pc(bola(*q, .028, n=14), joia, z + .011, fio=.0016, red=.004)]
    def orelhas(s, cor=None, brinco=OURO_):
        cor = cor or s.cor
        for e in (1, -1):
            a = asin_vis(s, e)
            if a is None: continue
            s.L.pc(mo.poe(cv([(0, .07), (.055 * e, .10), (.085 * e, .03), (.050 * e, -.07), (.010 * e, -.115), (-.01 * e, -.05)], 5), *a), cor, s.z - .002, red=.004, vol=.4, larg=.006)
            brinco and s.L.pc(bola(a[0] + .035 * e, a[1] - .165, .048), brinco, s.z + .004, red=.004)
            brinco and s.L.pc(bola(a[0] + .035 * e, a[1] - .165, .018, n=10), CORN, s.z + .007, fio=.0014)
    def tiara(s, n=3, y=.24, z=None, cor=OURO_, casco=LAPIS, fila=.125, topo=True, larg=1.):
        """The crown of horns, seen as the head is turned: a cap, n pairs that part at the brow and rise at the temples."""
        z = s.z + .008 if z is None else z; L = s.L; A, B = s.anel(y - .02, .02), s.anel(.30, .02); h = .16 + fila * n; c = B[:, 0].mean(); w = (A[:, 0].max() - A[:, 0].min()) / 2
        L.pc(np.vstack([A, mo.curva([A[-1], (c + w * .98, y + h * .45), (c + w * .66, y + h * .85), (c, y + h * 1.04), (c - w * .66, y + h * .85), (c - w * .98, y + h * .45), A[0]], 7)]), casco,
            z - .002, red=.008, omb=.04, vol=.4, larg=.02)
        for i in range(n):
            q = 1 - .13 * i; yy = y + .045 + fila * i; an = s.anel(.24, .035) * [q, 0] + [c * (1 - q), 0]; mid = c + (sin(s.t) * .30) * q
            for e in (1, -1):
                x = (an[:, 0].max() if e > 0 else an[:, 0].min())
                P = ab([(mid, yy - .035), (mid + (x - mid) * .55, yy - .022), (x + .02 * e * larg, yy + .040), (x + .085 * e * larg * q, yy + .165), (x + .035 * e * q, yy + .275)], 9)
                L.pc(mo.fita(P, lambda u: .090 * q * (1 - u ** 1.9) ** .62 + .006, (0, 1)), cor, z + .003 + .0012 * (n - i), red=.005, omb=.011)
                [L.gr([P[j] + d, P[j] - d], .0010, alfa=.5) for j in (18, 22, 26, 29) for d in [(P[j + 1] - P[j])[::-1] * [-1, 1] * 1.1]]
            L.pc(bola(mid, yy - .032, .036 * q), CORN if i % 2 == 0 else LAPIS3, z + .009, fio=.0018, red=.004)
        if topo: yy = y + h * 1.04; L.pc(cv([(c - .10, yy - .03), (c - .07, yy + .05), (c, yy + .09), (c + .07, yy + .05), (c + .10, yy - .03)], 5), cor, z + .002, red=.004); L.pc(bola(c, yy + .03, .032), CORN, z + .006, fio=.0018, red=.004)


L_via = lambda P: P if isinstance(P, skia.Path) else mo.via(P, True)
def asin_vis(s, e):
    """Where the ear is, if it can be seen."""
    x = s.anel(-.02, .0); q = s.m([(.34 * s.l * e, -.02)])[0] if e * s.t >= 0 else None
    w, D = .345 * s.l, .10; a = np.array([w * e * cos(s.t) + (-.02) * sin(s.t) - .20 * sin(s.t), -.02]); return None if e * s.t > .22 else a


# ------------------------------ the lion ------------------------------
def juba(L, x, y, raios, a0, a1, n=13, cores=(CORN2, AREIA, TERRA), z=.016, larg=1.15, gira=.35, risco=True):
    """A mane: rings of locks round a point, the outer first; a0…a1 the angles it covers; gira: how much each lock is swept."""
    for k in range(len(raios) - 1, 0, -1):
        r0, r1 = raios[k - 1] * .82, raios[k]; m = int(n * (.75 + .25 * k)); w = (a1 - a0) / m * (r0 + r1) * .5 * larg
        for i in range(m):
            a = a0 + (i + .5 * (1 + .6 * (k % 2 - .5))) * (a1 - a0) / m; c = r1 - r0
            f = [(0, -w * .46), (c * .40, -w * .56), (c * .78, -w * .34), (c * 1.04, w * .20), (c * 1.10, w * .52), (c * .90, w * .42), (c * .62, w * .34), (c * .30, w * .46), (0, w * .46)]
            q = mo.poe(cv(f, 4), x + cos(a) * r0, y + sin(a) * r0, a - gira)
            L.pc(q, cores[(i + k) % len(cores)], z + (len(raios) - k) * .0011, red=.0036, omb=.009, fio=.0021, vol=.25, larg=.007)
            risco and L.gr(mo.poe(ab([(c * .08, -w * .04), (c * .5, -w * .12), (c * .84, w * .10)], 5), x + cos(a) * r0, y + sin(a) * r0, a - gira), [.0006, .0015, .0004], alfa=.7)


def leao_cara(L, cor=AREIA, z=.022, boca=1., iris=OURO_, cores=(CORN, TERRA, '#7c3a20')):
    """A lion's head from the side, looking to +x: the back of the skull at 0, the nose at 1; boca: how open (0…1)."""
    b = boca; S = mix(cor, CORN3, .6)
    if b > .15:
        L.pc(cv([(.42, -.05), (.93, .00), (.90, -.24 * b - .04), (.70, -.40 * b), (.44, -.24 * b)], 5), CORN3, z - .003, red=.002, mat='corn')
        L.pc(cv([(.44, -.14 * b - .02), (.62, -.14 * b), (.80, -.20 * b), (.86, -.17 * b), (.82, -.29 * b), (.62, -.30 * b), (.46, -.24 * b)], 5), ROSA, z - .0015, red=.004, fio=.0016)
    q = L.em(.40, -.06, 1, -.42 * (b - .25))
    mand = cv([(-.42, .02), (-.05, .03), (.02, -.05), (.22, -.085), (.42, -.085), (.50, -.045), (.535, -.10), (.49, -.20), (.34, -.245), (.10, -.235), (-.16, -.24), (-.40, -.20)], 6)
    q.pc(mand, cor, z - .001, red=.006, omb=.018, vol=.5, larg=.014)
    if b > .15: [q.pc([(x - .030, -.085), (x + .010, -.085 + h), (x + .030, -.085)], CONCHA, z, fio=.0013, red=.002) for x, h in ((.44, .115), (.34, .045), (.27, .04))]
    C = cv([(-.12, .24), (.02, .36), (.20, .415), (.37, .410), (.50, .372), (.64, .350), (.87, .335), (.990, .255), (1.0, .110), (.955, .020), (.90, -.060), (.78, -.090), (.62, -.060), (.48, -.030),
        (.36, -.09), (.20, -.17), (-.05, -.16), (-.16, .02)], 6)
    L.pc(C, cor, z, red=.0085, omb=.026, vol=.45, larg=.016); L.sombra(cv([(.42, .33), (.58, .27), (.62, .14), (.48, .10), (.38, .20)]), S, .5, .04, C)
    L.sombra(cv([(.70, .12), (.95, .05), (.90, -.06), (.72, -.08), (.62, 0)]), CONCHA, .55, .03, C); L.sombra(bola(.12, .1, .16, .2), S, .30, .07, C)
    L.modela(bola(.30, .02, .13), .0050, .06); L.modela(bola(.82, .03, .11, .08), .0045, .04); L.modela(cv([(.40, .36), (.55, .33), (.62, .28), (.50, .27)]), .0045, .025)
    if b > .15: [L.pc([(x - .032, y), (x + .004, y - h), (x + .034, y + .004)], CONCHA, z + .0005, fio=.0013, red=.002) for x, y, h in ((.87, -.045, .15), (.76, -.075, .05), (.69, -.065, .045))]
    L.pc(cv([(.895, .315), (.990, .235), (1.008, .125), (.945, .105), (.890, .200)], 5), EBANO, z + .003, red=.004, fio=.0018); L.gr(ab([(.955, .100), (.930, .020), (.84, -.020), (.70, .000), (.60, .03)], 7), [.0014, .0020, .0014, .0004])
    P = np.vstack([ab([(.43, .20), (.49, .265), (.565, .265), (.625, .195)], 6), ab([(.56, .165), (.49, .165)], 3)])
    olho_(L, P, (.545, .215), iris, z + .003, r=.042, branco=CONCHA); L.gr(ab([(.40, .255), (.48, .335), (.58, .315), (.66, .235)], 6), [.0014, .0056, .0050, .0014])
    L.gr(ab([(.60, .16), (.70, .10), (.74, .02)], 6), [.0006, .0018, .0004], alfa=.6)
    [L.gr(ab([(.66 + .05 * i, .20 + .012 * i), (.70 + .05 * i, .235 + .008 * i), (.74 + .05 * i, .22 + .010 * i)], 4), [.0004, .0015, .0004], alfa=.6) for i in range(3)]
    [L.gr([(.74 + .055 * i, .055 - .035 * j), (.752 + .055 * i, .050 - .035 * j)], .0026) for i in range(3) for j in range(2)]
    [L.gr(ab([(.36 - .07 * i, .33 - .04 * i), (.30 - .07 * i, .27 - .06 * i), (.31 - .08 * i, .18 - .06 * i)], 5), [.0004, .0015, .0004], alfa=.6) for i in range(3)]
    L.pc(cv([(.02, .335), (-.01, .460), (.060, .535), (.150, .510), (.190, .410), (.13, .335)], 6), cor, z + .0075, red=.005, omb=.014, vol=.4, larg=.010)
    L.pc(cv([(.060, .375), (.040, .450), (.075, .490), (.125, .470), (.135, .390)], 5), CORN3, z + .0065, red=-.002, fio=0, mat='pele')

    # the first locks of the mane, over the edge of the face; the tuft of the chin
    def mecha(M, x, y, a, c, w, k, zz):
        M.pc(mo.poe(cv([(0, -w * .5), (c * .45, -w * .58), (c * .85, -w * .25), (c * 1.06, w * .20), (c * .62, w * .42), (0, w * .5)], 4), x, y, a), cores[k % len(cores)], zz, red=.004, omb=.012, fio=.0020, vol=.3, larg=.008)
        M.gr(mo.poe(ab([(c * .10, 0), (c * .5, -w * .08), (c * .86, w * .06)], 4), x, y, a), [.0005, .0014, .0004], alfa=.7)
    f = ao_longo(ab([(.335, .385), (.20, .385), (.02, .335), (-.055, .20), (-.070, .02), (-.02, -.13), (.09, -.235)], 8))
    [mecha(L, *f(u), 2.05 + 2.35 * u ** .9, .27 + .05 * (i % 2), .150, i, z + .0050 + .0002 * (i % 2)) for i, u in enumerate(np.linspace(0, 1, 12))]
    [mecha(q, x, -.205, a, .19, .11, i, z - .0015 - .0003 * i) for i, (x, a) in enumerate(((.43, -1.75), (.34, -1.95), (.25, -2.1)))]


def tufo_cauda(L, x, y, a, k, cor=CORN, z=.010):
    """The tuft at the end of a lion's tail: one drop of hair, k long, its strands cut in it."""
    L.pc(mo.poe(cv([(-.06, -.085), (.22, -.24), (.58, -.22), (.88, -.02), (1.06, .20), (.70, .20), (.30, .23), (-.06, .085)], 6) * k, x, y, a), cor, z, red=.006, omb=.016, vol=.4, larg=.010)
    [L.gr(mo.poe(ab([(.0, v * .3), (.32, v), (.66, v * .85 + .02), (.92, .08 + v * .3)], 6) * k, x, y, a), [.0006, .0018, .0004], alfa=.8) for v in (-.15, -.05, .06, .15)]


def pata_leao(L, x, y, g, k, cor=AREIA, z=.02, garras=True, vira=False):
    """A lion's paw: its heel at (x, y), its toes along g."""
    M = L.em(x, y, k, g); e = -1 if vira else 1
    M.pc(cv(np.array([(-.20, .30), (.20, .36), (.62, .34), (.94, .20), (1.0, 0), (.92, -.20), (.60, -.28), (.10, -.28), (-.22, -.26)]) * [1, e], 5), cor, z, red=.006, omb=.016, vol=.45, larg=.012, til=.4)
    for i, (a, b) in enumerate(((.86, .16), (.98, .0), (.90, -.16))):
        M.gr(np.array([(a - .34, b + .07), (a - .12, b + .085), (a - .01, b + .065)]) * [1, e], [.0004, .0018, .0010])
        garras and M.pc(cv(np.array([(a - .05, b + .045), (a + .10, b + .02), (a + .20, b - .06), (a + .06, b - .055), (a - .04, b - .045)]) * [1, e], 4), CONCHA, z + .002, red=.003, fio=.0014)


# ------------------------------ the pictures ------------------------------
def tijolos(T, contorno, cores, passo=.030, z=.003, seed=5, prop=1.9, sombra_=0.):
    """A wall of brick inside an outline."""
    P = np.asarray(contorno, float); x0, y0 = P.min(0); x1, y1 = P.max(0); T.forma(P, BETUME, z - .001)
    with T.dentro(P): campo(T, tons(*cores), passo, None, (x0 - .02, y0 - .01, x1 + .02, y1 + .01), z, .10, seed, prop); sombra_ and T.sombra(P, '#1a0c08', sombra_, .02)
    T.risco(P, FIO, BETUME, 1.)


def ameias(x0, x1, y, n, w=.5, h=.05):
    """The stepped teeth of a wall's top: the outline from left to right."""
    q = []; p = (x1 - x0) / n
    for i in range(n):
        a = x0 + i * p
        q += [(a, y), (a + p * .18, y), (a + p * .18, y + h * .5), (a + p * .34, y + h * .5), (a + p * .34, y + h), (a + p * .66, y + h), (a + p * .66, y + h * .5), (a + p * .82, y + h * .5),
            (a + p * .82, y), (a + p, y)]
    return q


def gilgamesh():
    T = nova_emb(seed=11); O = T.em(0, 0, 1); sx, sy = .40, .62; PELE = '#b87a4c'; PEDRAS[PELE] = 'pele'
    campo(T, lambda x, y, r: tons(LAPIS, LAPIS2, LAPIS4)(x, y, r) if hypot(x - sx, y - sy) > .30 else None, .026, ('aro', sx, sy))
    # the sun behind his head: rays in turn of gold and carnelian, a rim of beads
    for i in range(32):
        a = 2 * pi * (i + .5) / 32; q = lambda t, r: (sx + cos(t) * r, sy + sin(t) * r); R = .385 if i % 2 else .345
        O.pc([q(a - .092, .20), q(a - .060, .30), q(a, R), q(a + .060, .30), q(a + .092, .20)], OURO_ if i % 2 else CORN2, .004 if i % 2 else .003, red=.004, omb=.014)
    O.pc(bola(sx, sy, .245, n=80), OURO_, .005, red=.003); contas(O, bola(sx, sy, .232, n=60), .0085, 44, (CORN, CONCHA), .007); O.pc(bola(sx, sy, .215, n=80), OURO_, .006, red=.006, omb=.05, tom=.05)
    for i in range(48): a = 2 * pi * i / 48; O.gr([(sx + cos(a) * .125, sy + sin(a) * .125), (sx + cos(a) * .200, sy + sin(a) * .200)], [.0006, .0022], '#7a5420', .8)
    # the wall of Uruk
    for a, b, y, n, s in ((-.04, .30, .30, 4, 1), (.52, .84, .30, 4, 2)):
        tijolos(T, [(a, -.02)] + ameias(a, b, y, n, h=.045) + [(b, -.02)], (TERRA, '#b4703f', '#8a4a2c'), .027, .004, s); barra(O, [(a, y - .045), (b, y - .045)], .034, 14, (LAPIS3, CONCHA), .008, 'losango')
    for a, b, s in ((.0, .125, 3), (.695, .83, 4)):
        tijolos(T, [(a, -.02)] + ameias(a, b, .40, 2, h=.05) + [(b, -.02)], ('#c07a45', TERRA, '#a55a35'), .027, .007, s); barra(O, [(a, .352), (b, .352)], .034, 6, (LAPIS3, CONCHA), .011, 'losango')
    # the kilt of tufts, the tunic, the belt
    fiadas(O, [(.235, .235), (.215, .10), (.19, -.06)], [(.590, .235), (.620, .10), (.64, -.06)], 5, 8, 'tufo', lambda i, j: CONCHA if (i + j) % 3 else CONCHA2, .009, .10)
    tun = cv([(.33, .575), (.26, .565), (.185, .520), (.190, .42), (.232, .32), (.240, .21), (.42, .195), (.585, .21), (.592, .32), (.625, .42), (.625, .52), (.55, .565), (.47, .575), (.40, .555)], 8)
    O.pc(tun, LAPIS, .010, red=.010, omb=.05, vol=.55, larg=.035, til=.2)
    with T.dentro(tun):
        for i in range(8):
            for j in range(9):
                x, y = .20 + j * .055 + .0275 * (i % 2), .53 - i * .044; O.pc(bola(x, y, .0075, n=10), OURO_, .0135, fio=.0014, red=.003)
                [O.pc(bola(x + cos(a) * .0145, y + sin(a) * .0145, .0042, n=7), CONCHA, .013, fio=0, red=.002) for a in np.linspace(0, 6.28, 7)[:-1]]
    barra(O, ab([(.300, .570), (.335, .545), (.40, .532), (.47, .545), (.505, .570)], 6), .034, 13, (CORN, OURO_, LAPIS3), .015); barra(O, ab([(.236, .225), (.41, .208), (.590, .225)], 8), .048, 15, (CORN, CONCHA, LAPIS3), .015)
    # the arm at the left, the curved sword of the kings
    lam = ab([(.176, .235), (.150, .150), (.092, .100), (.060, .045), (.085, -.010)], 10); O.pc(mo.fita(ab([(.225, .345), (.176, .235)], 4), .020), EBANO, .012)
    O.pc(mo.fita(lam, lambda u: .022 + .036 * sin(pi * min(1, u * 1.05)) ** .8, (0, 1)), OURO_, .013, red=.006, omb=.010); O.gr(lam[4:-6], .0014, alfa=.6)
    braco(O, (.215, .490), (.112, .372), (.166, .250), (.060, .044, .043, .030), PELE, .016)
    man = cv([(.265, .565), (.190, .535), (.140, .470), (.128, .420), (.170, .398), (.215, .395), (.250, .43), (.275, .50)], 6)
    O.pc(man, LAPIS, .019, red=.008, omb=.03, vol=.5, larg=.02); barra(O, ab([(.126, .430), (.165, .400), (.222, .396)], 5), .026, 7, (CORN, OURO_), .022)
    bracelete(O, (.152, .283), -1.18, .036, .016); punho_(O, .166, .252, -1.12, .092, PELE, .021)
    braco(O, (.612, .500), (.708, .390), (.690, .262), (.060, .046, .044, .040), PELE, .0115)
    O.pc(cv([(.555, .568), (.635, .540), (.690, .480), (.722, .425), (.690, .395), (.640, .385), (.600, .43), (.565, .50)], 6), LAPIS, .0125, red=.008, omb=.03, vol=.5, larg=.02)
    barra(O, ab([(.728, .428), (.690, .398), (.632, .388)], 5), .026, 7, (CORN, OURO_), .015)
    # the lion, alive, held to his breast: the back to him, the paws in the air
    P_, P2 = '#d8ab63', '#b98645'
    O.pc(mo.fita(ab([(.445, .075), (.39, .010), (.325, .000), (.280, .035), (.272, .097)], 10), [.030, .026, .024, .022, .020]), P_, .013, mat='pele', red=.006, vol=.4)
    tufo_cauda(O, .272, .092, 1.62, .092, CORN, .0155)
    braco(O, (.52, .11), (.665, .125), (.640, .010), (.075, .048, .042, .030), P2, .013, mat='pele'); pata_leao(O, .640, .012, -.75, .072, P2, .014)
    corpo = cv([(.43, .40), (.405, .30), (.385, .19), (.375, .09), (.42, .025), (.52, .010), (.59, .055), (.612, .14), (.625, .24), (.645, .33), (.60, .42), (.50, .45)], 8)
    O.pc(corpo, P_, .015, mat='pele', red=.012, omb=.05, vol=.55, larg=.03, til=.2)
    O.sombra(cv([(.57, .30), (.62, .25), (.61, .10), (.56, .05), (.545, .15)]), CONCHA, .55, .02, corpo)
    [O.gr(ab([(.47 + .008 * i, .235 - .030 * i), (.50 + .008 * i, .215 - .030 * i), (.535 + .004 * i, .220 - .030 * i)], 5), [.0004, .0018, .0004], alfa=.6) for i in range(4)]
    coxa = cv([(.425, .175), (.50, .185), (.575, .150), (.610, .085), (.60, .020), (.53, -.02), (.42, .0), (.385, .07)], 7)
    O.pc(coxa, P_, .018, mat='pele', red=.009, omb=.04, vol=.5, larg=.022, til=.2)
    braco(O, (.545, .055), (.690, .075), (.700, -.03), (.062, .043, .038, .030), P_, .019, mat='pele')
    braco(O, (.56, .335), (.665, .255), (.745, .300), (.055, .040, .038, .030), P2, .016, mat='pele'); pata_leao(O, .742, .298, 1.0, .068, P2, .018)
    C = O.em(.462, .385, .222, .13); juba(C, .06, .06, (.20, .50, .72, .92), .62, 5.35, 19, (CORN, TERRA, '#7c3a20', '#b8672f'), .018); leao_cara(C, P_, .025)
    # the arm that holds it, over its ribs
    braco(O, (.690, .285), (.672, .232), (.455, .196), (.036, .042, .043, .030), PELE, .026, bend=.05); bracelete(O, (.488, .202), 3.3, .037, .017, z=.030); mao(O, .462, .198, 3.22, .125, 'segura', PELE, .030, vira=True)
    # the head: the curled beard, the cap
    L = T.em(.395, .682, .205); R = Rosto(L, .30, .02, 1.04, 1.12); R.z = .020; R.cabelo(EBANO, .62, 5, 3, .16, .015); R.pele(PELE, .020, (.23, -.75))
    R.feicoes(LAPIS3, EBANO, nariz=1.12, zanga=.45, idade=.30, corado=CORN, olha=.3); R.barba(EBANO, .42, 5, 9, .026)
    R.gorro(CONCHA2, OURO_, CORN, .16, .17, .028, risco_cor=BETUME, joia=LAPIS3)
    return pronta(T)


# ------------------------------ what swims, flies and grows ------------------------------
def asa_pc(L, S, W, T, a, comp, n=(6, 8), cores=(LAPIS, CONCHA), ponta=CORN, cob=(CORN, OURO_), z=.008, braco_=OURO_, larg=1., curva_=-.10, fila2=.50, fila3=.28, vol=.25):
    """A wing in plates: shoulder S, wrist W, tip T; its quills swing from the angle a[0] at the body to a[1] at the tip, comp their lengths (body, wrist, tip); two rows of coverts and a band along the arm."""
    S, W, T = (np.array(q, float) for q in (S, W, T)); N = n[0] + n[1]; arc = lambda f: S + (W - S) * f / .55 if f < .55 else W + (T - W) * (f - .55) / .45
    K = lambda f: np.interp(f, [0, .55, .85, 1], [comp[0], comp[1], comp[2], comp[2] * .88]); esp = (np.linalg.norm(W - S) + np.linalg.norm(T - W)) / N
    def pena_(f, c, w, cor, zz, pt=None):
        b = arc(f); A = a[0] + (a[1] - a[0]) * f ** 1.1; t = 1 - (1 - np.linspace(0, 1, 26)) ** 1.6; an = A + curva_ * t * (.3 + f)
        q = b + np.vstack([[0, 0], np.cumsum(np.stack([np.cos(an[1:]), np.sin(an[1:])], 1) * np.diff(t)[:, None], 0)]) * c; e_ = min(.45, w * .62 / max(c, 1e-6))
        u = lambda k: (lambda x: w * (.70 + .30 * min(1, x * 1.6)) * max(1 - (max(0, x - 1 + e_) / e_) ** 2, 0) ** .5 + .0006)(1 - (1 - k) ** 1.6)
        L.pc(mo.fita(q, u, (0, 0)), cor, zz, red=.0032, omb=.008, vol=vol, larg=.006, fio=.0021)
        if pt: k = 13; L.pc(mo.fita(q[k:], [u(x) for x in np.linspace(0, 1, 26)[k:]], (0, 0)), pt, zz + .0004, red=.003, omb=.007, fio=.0019)
        L.gr(q[1:-1], [.0014, .0004], alfa=.6)
    lg = lambda f: esp * larg * (1.05 + .9 * np.interp(f, [0, .5, 1], [.40, .25, .55])); fs = np.concatenate([np.linspace(.02, .55, n[0], endpoint=False), np.linspace(.55, 1, n[1])])
    for i in range(N - 1, -1, -1): pena_(fs[i], K(fs[i]), lg(fs[i]), cores[i % len(cores)], z + (N - i) * .0002, ponta)
    for i in range(N - 1, -1, -1): pena_(fs[i], K(fs[i]) * fila2, lg(fs[i]) * 1.08, cob[0], z + .0035 + (N - i) * .0002)
    m = int(N * 1.25)
    for i in range(m - 1, -1, -1): f = (i + .3) / m; pena_(f, K(f) * fila3, esp * larg * 1.5, cob[1], z + .0070 + (m - i) * .0002)
    e = np.linalg.norm(W - S) * .15 * larg; q = ab([S, S * .45 + W * .55 + (W - S)[::-1] * [-.05, .05], W, W * .4 + T * .6, T], 8); L.pc(mo.fita(q, [e * 1.7, e * 1.6, e * 1.35, e * 1.0, e * .6]), braco_, z + .0110, red=.005, omb=.012)


def ave(L, cor=CONCHA, asa=(CONCHA, NACAR), cauda=None, bico=OURO_, olho=BETUME, z=.018, levanta=1.35, baixo=None, garfo=False, ponta=None, ramo=False):
    """A bird on the wing, looking to +x: from the bill to the root of the tail ≈ 1; garfo: the swallow's long tail."""
    cauda = cauda or cor; asa_pc(L, (.02, .06), (-.10, .46), (.02, .90), (levanta + 1.15, levanta + .15), (.42, .50, .60), (3, 5), asa, ponta, (asa[-1], cor), z - .006, cor, 1.0, vol=.2)
    for i, a in enumerate((pi - .22, pi + .20, pi - .02) if not garfo else (pi - .13, pi + .13)):
        c = .62 if not garfo else .95
        L.pc(mo.poe(cv([(0, -.05), (c * .6, -.075 if not garfo else -.045), (c, -.03 if not garfo else 0), (c * .97, .05 if not garfo else .01), (c * .5, .06), (0, .05)], 4), -.42, -.02, a), cauda,
            z - .002, fio=.0018, red=.003)
    C = cv([(.36, .15), (.28, .235), (.16, .225), (.02, .13), (-.20, .07), (-.46, .02), (-.44, -.05), (-.20, -.145), (.04, -.165), (.22, -.08), (.31, .04), (.35, .10)], 6); L.pc(C, cor, z, red=.007, omb=.022, vol=.45, larg=.010, til=.3)
    if baixo: L.pc(cv([(.30, .05), (.20, -.075), (.04, -.150), (-.18, -.130), (-.34, -.07), (-.10, -.055), (.12, .0)], 5), baixo, z + .001, red=.004, fio=.0014)
    L.pc([(.335, .165), (.50, .115), (.345, .085)], bico, z + .001, fio=.0016, red=.003)
    L.pc(bola(.255, .150, .034, n=12), CONCHA if olho == BETUME and cor != CONCHA else OURO_, z + .002, fio=.0014, red=.002)
    L.pc(bola(.262, .150, .017, n=10), BETUME, z + .003, fio=0)
    asa_pc(L, (.10, .04), (-.02, .52), (.20, .98), (levanta + 1.25, levanta), (.46, .56, .68), (4, 6), asa, ponta, (asa[-1], cor), z + .002, cor, 1.0, vol=.2)
    if ramo:
        q = ab([(.47, .115), (.58, .02), (.72, -.02)], 6); L.pc(mo.fita(q, .018), MALAQ3, z + .002, fio=.0014)
        [L.pc(mo.poe(cv([(0, 0), (.06, .035), (.14, 0), (.06, -.035)], 4), *q[i], s), MALAQ2, z + .003, fio=.0014) for i, s in ((5, .9), (7, -1.3), (9, .8), (11, -.2))]


def peixe(L, cor=OURO_, cor2=CORN, z=.012):
    """A fish, looking to +x, its length 1."""
    L.pc(cv([(-.30, 0), (-.50, .20), (-.56, .17), (-.46, 0), (-.56, -.17), (-.50, -.20)], 4), cor2, z - .001, fio=.0018, red=.003); L.pc(cv([(-.05, .15), (.05, .28), (-.16, .22), (-.24, .11)], 4), cor2, z - .001, fio=.0016)
    C = cv([(.50, .0), (.36, .12), (.12, .185), (-.14, .13), (-.36, .035), (-.36, -.035), (-.14, -.13), (.12, -.165), (.36, -.10)], 6); L.pc(C, cor, z, red=.005, omb=.016, vol=.35, larg=.007, fio=.0021)
    L.gr(ab([(.24, .15), (.18, 0), (.24, -.13)], 6), .0016)
    [L.gr(ab([(.12 - i * .10, .13 - i * .018), (.07 - i * .10, 0), (.12 - i * .10, -.12 + i * .016)], 5), [.0004, .0014, .0004]) for i in range(4)]
    L.pc(bola(.34, .035, .036, n=12), CONCHA, z + .002, fio=.0012, red=.001); L.pc(bola(.35, .035, .018, n=8), BETUME, z + .003, fio=0)


def coruja(L, cor=ARDOSIA, z=.014, clara=NACAR, olho=OURO_):
    """An owl that looks at us, 1 high, its feet at y = 0."""
    L.pc(cv([(0, .02), (-.22, .10), (-.31, .34), (-.27, .62), (-.24, .82), (-.27, 1.02), (-.12, .94), (0, .95), (.12, .94), (.27, 1.02), (.24, .82), (.27, .62), (.31, .34), (.22, .10)], 6), cor, z, red=.008, omb=.024, vol=.45, larg=.012)
    fiadas(L, [(-.15, .60), (-.18, .36), (-.12, .10)], [(.15, .60), (.18, .36), (.12, .10)], 5, 5, 'escama', lambda i, j: clara if i % 2 else MADREP, z + .003, fio=.0015, dz=.0003)
    for e in (1, -1):
        L.pc(cv([(.15 * e, .60), (.27 * e, .58), (.33 * e, .36), (.27 * e, .06), (.20 * e, .16), (.17 * e, .40)], 6), LAPIS2, z + .005, red=.005, omb=.012)
        [L.gr(ab([(.29 * e, .50 - .10 * i), (.24 * e, .42 - .10 * i), (.19 * e, .44 - .10 * i)], 4), .0013, OURO_) for i in range(4)]
        L.pc(bola(.115 * e, .765, .115, n=24), clara, z + .004, red=.004, omb=.012, fio=.0018)
        [L.gr([(.115 * e + cos(a) * .070, .765 + sin(a) * .070), (.115 * e + cos(a) * .105, .765 + sin(a) * .105)], .0011) for a in np.linspace(0, 6.28, 15)[:-1]]
        L.pc(bola(.110 * e, .765, .062, n=18), olho, z + .006, fio=.0022, red=.003); L.pc(bola(.106 * e, .765, .034, n=14), BETUME, z + .008, fio=0, red=.002)
        L.mancha(bola(.095 * e - .004, .782, .011, n=8), '#fffdf4')
        L.pc(cv([(.05 * e, .03), (.09 * e, -.02), (.16 * e, .01), (.13 * e, .07)], 4), OURO_, z + .004, fio=.0014)
    L.pc([(-.035, .745), (0, .645), (.035, .745), (0, .775)], OURO_, z + .008, fio=.0016, red=.003)
    L.pc(mo.fita(ab([(-.27, 1.00), (-.12, .885), (0, .815), (.12, .885), (.27, 1.00)], 6), [.02, .045, .055, .045, .02]), cor, z + .008, red=.004, omb=.008, fio=.0018)


def mar(T, y, h, n, cor, z=.004, espuma=CONCHA, fase=0., x0=-.05, x1=.86, cor2=None, fundo=-.05):
    """A row of the sea: n waves that curl to the right, a line of foam on each; below them the water of that row."""
    p = (x1 - x0) / n; O = T.em(0, 0, 1); O.pc(caixa(x0, fundo, x1, y), cor2 or cor, z - .0008, fio=0, red=0)
    for i in range(-1, n + 1):
        x = x0 + (i + fase) * p; g = lambda q: np.array([(x + a * p, y + b * h) for a, b in q]); topo = [(0, .10), (.18, .42), (.42, .86), (.66, 1.0), (.86, .90), (.93, .66), (.84, .50), (.73, .56)]
        L_ = np.vstack([mo.curva(g(topo), 6), mo.curva(g([(.73, .56), (.74, .34), (.86, .14), (1.02, .10)]), 6), g([(1.02, -.35), (0, -.35)])])
        O.pc(L_, cor, z, red=.004, omb=.012, vol=.3, larg=.010); q = mo.curva(g(topo), 6)
        O.pc(mo.fita(q, lambda u: h * (.05 + .13 * sin(pi * min(1, u * 1.02)) ** .8), (1, 1)), espuma, z + .0012, red=.0035, omb=.006, fio=.0019)
        O.gr(g([(.10, -.02), (.34, .30), (.60, .50)]), [.0004, .0016, .0004], espuma, 0, .7)


def pano(L, a, cor, z=.010, dobras=(), vol=.5, red=.009, omb=.035, larg=.028, claro=None, **k):
    """A plate of cloth with its folds: each fold a line cut in it, a shade on one side, a light on the other."""
    p = L.pc(a, cor, z, red=red, omb=omb, vol=vol, larg=larg, til=k.pop('til', .25), **k); esc = mix(cor, '#140a08', .55); claro = claro or mix(cor, '#ffffff', .35)
    for d in dobras:
        q = ab(d, 8); L.sombra(mo.fita(q + [.008 / L.k, 0], .016 / L.k), esc, .55, .008 / L.k, p); L.sombra(mo.fita(q - [.008 / L.k, 0], .012 / L.k), claro, .30, .006 / L.k, p)
        L.gr(q, [.0004, .0021, .0019, .0005]); L.modela(mo.fita(q - [.010 / L.k, 0], .014 / L.k), .0028, .008 / L.k, p)
    return p


def rosetas(L, p, box, dx, dy, r, cor=OURO_, cor2=CONCHA, z=.014):
    """Little flowers sewn over a cloth p."""
    with L.dentro(p):
        for i in range(int((box[3] - box[1]) / dy) + 1):
            for j in range(int((box[2] - box[0]) / dx) + 1):
                x, y = box[0] + (j + .5 * (i % 2)) * dx, box[1] + i * dy; L.pc(bola(x, y, r, n=10), cor, z, fio=.0014, red=.003)
                [L.pc(bola(x + cos(a) * r * 1.95, y + sin(a) * r * 1.95, r * .56, n=7), cor2, z - .0004, fio=0, red=.002) for a in np.linspace(0, 6.28, 7)[:-1]]


# ------------------------------ the pictures ------------------------------
def inanna():
    T = nova_emb(seed=23); O = T.em(0, 0, 1); ex, ey = .635, .700; D_ = '#e0b184'; PEDRAS[D_] = 'pele'
    campo(T, lambda x, y, r: tons(CORN, '#87241a', CORN3)(x, y, r) if y > .05 * r.uniform(.6, 1.4) and hypot(x - ex, y - ey) > .30 * r.uniform(.8, 1.2) else tons(CORN2, CORN)(x, y, r), .027, ('aro', ex, ey))
    # the wings, folded down at her sides
    asa_pc(O, (.300, .560), (.150, .655), (.045, .500), (-1.95, -1.70), (.30, .40, .36), (6, 7), (LAPIS, LAPIS2), CONCHA, (TURQ_, OURO_), .004, OURO_, 1.15, .06)
    asa_pc(O, (.440, .560), (.590, .620), (.715, .470), (-1.20, -1.45), (.28, .36, .32), (6, 7), (LAPIS, LAPIS2), CONCHA, (TURQ_, OURO_), .004, OURO_, 1.15, -.06)
    # the lion under her feet, his leash
    P_ = '#d8a559'; PEDRAS[P_] = 'pele'; P2 = '#b07d3f'; PEDRAS[P2] = 'pele'
    O.pc(mo.fita(ab([(.10, .10), (.04, .14), (.030, .22), (.075, .265), (.105, .235)], 9), [.024, .022, .020, .018, .017]), P_, .008, vol=.4, red=.005)
    tufo_cauda(O, .103, .240, -1.35, .105, '#7c3a20', .0095)
    braco(O, (.17, .09), (.250, .040), (.20, .005), (.05, .036, .034, .026), P2, .008, musc=False); braco(O, (.48, .09), (.560, .055), (.555, .0), (.05, .038, .036, .030), P2, .008, musc=False); pata_leao(O, .555, .010, 0, .075, P2, .009)
    c = cv([(.52, .175), (.40, .160), (.26, .172), (.14, .168), (.085, .110), (.10, .045), (.20, .030), (.36, .050), (.50, .035), (.585, .08)], 8)
    O.pc(c, P_, .010, red=.012, omb=.05, vol=.55, larg=.026, til=.2)
    [O.gr(ab([(.30 + .04 * i, .125), (.315 + .04 * i, .095), (.305 + .04 * i, .065)], 5), [.0004, .0018, .0004], alfa=.6) for i in range(4)]
    pata_leao(O, .175, .022, 0, .095, P_, .0125)
    O.pc(cv([(.085, .13), (.165, .160), (.235, .120), (.240, .055), (.200, .012), (.11, -.005), (.060, .05)], 7), P_, .013, red=.009, omb=.04, vol=.5, larg=.022, til=.2)
    O.gr(ab([(.10, .055), (.16, .040), (.205, .055)], 5), [.0004, .0018, .0004], alfa=.6)
    braco(O, (.545, .100), (.600, .045), (.625, .0), (.055, .042, .038, .034), P_, .014, musc=False); pata_leao(O, .625, .012, 0, .085, P_, .016)
    C = O.em(.575, .135, .175, .20); juba(C, .04, .05, (.22, .52, .76, .98), .62, 5.3, 17, (CORN3, '#7c3a20', '#b8672f'), .012); leao_cara(C, P_, .020)
    # the dress in flounces, down to the lion's back; the leg that steps forward under it
    BAB = [CONCHA, LAPIS3, CONCHA, TURQ_, CONCHA, OURO_, CONCHA]; ln = lambda s: (lambda i, j: BAB[(i + s) % 7])
    [O.pc(cv([(x - .035, .150), (x - .030, .182), (x + .010, .185), (x + .060, .168), (x + .080, .152), (x + .04, .145)], 5), D_, .014, vol=.4, larg=.008) for x in (.270, .540)]
    O.pc([(.285, .43), (.225, .18), (.44, .18), (.46, .43)], LAPIS2, .0105, fio=0); fiadas(O, [(.292, .430), (.262, .30), (.222, .195)], [(.445, .430), (.450, .30), (.440, .190)], 7, 7, 'tufo', ln(0), .011, .02)
    O.pc(cv([(.40, .42), (.47, .42), (.575, .345), (.600, .30), (.590, .20), (.470, .20), (.455, .27), (.40, .33)], 5), LAPIS2, .0145, fio=0)
    fiadas(O, [(.375, .420), (.420, .330), (.455, .260), (.460, .200)], [(.462, .435), (.575, .372), (.612, .300), (.604, .195)], 6, 6, 'tufo', ln(1), .0155, .05)
    # the closed bodice, the belt, the collar of beads
    cor_ = cv([(.300, .575), (.265, .545), (.275, .485), (.300, .425), (.375, .412), (.450, .425), (.470, .485), (.480, .545), (.445, .575), (.372, .560)], 7)
    pano(O, cor_, LAPIS, .017, larg=.02); rosetas(O, cor_, (.27, .43, .49, .58), .040, .032, .0050, OURO_, CONCHA, .021)
    [O.modela(bola(x, .505, .036), .0055, .022) for x in (.335, .415)]
    barra(O, ab([(.292, .428), (.374, .410), (.456, .430)], 8), .036, 12, (CORN, CONCHA, TURQ2), .022)
    # her hands: one takes the star, the other holds the lion's leash
    braco(O, (.462, .545), (.560, .515), (.598, .605), (.036, .028, .026, .018), D_, .022, musc=False)
    O.pc(cv([(.435, .578), (.480, .572), (.520, .545), (.518, .505), (.485, .500), (.445, .52)], 5), LAPIS, .024, red=.006, vol=.4)
    barra(O, ab([(.524, .550), (.517, .502)], 4), .018, 4, (CORN, CONCHA), .026); bracelete(O, (.590, .580), 1.18, .021, .010, z=.027)
    estrela(O, ex, ey, .118, 8, OURO_, LAPIS, .016, .42, raios=8); mao(O, .598, .605, 1.25, .078, 'solta', D_, .025, vira=False)
    braco(O, (.285, .540), (.200, .455), (.232, .345), (.036, .028, .026, .018), D_, .022, musc=False)
    O.pc(cv([(.310, .578), (.262, .570), (.222, .535), (.205, .495), (.238, .478), (.275, .49), (.300, .53)], 5), LAPIS, .024, red=.006, vol=.4)
    barra(O, ab([(.204, .502), (.242, .476)], 4), .018, 4, (CORN, CONCHA), .026); bracelete(O, (.226, .372), -1.35, .021, .010, z=.027)
    contas(O, ab([(.236, .325), (.30, .235), (.42, .200), (.52, .165)], 9), .0072, 26, (OURO_, OURO_, CORN), .0235); punho_(O, .232, .347, -1.30, .070, D_, .026)
    # her face
    L = T.em(.372, .690, .186); R = Rosto(L, .42, .03, .96, .92); R.cabelo(EBANO, .82, 6, 3, .20, .018); R.pele(D_, .024, (.17, -.72)); R.feicoes(LAPIS3, EBANO, CORN, 1.14, fem=True, sorri=.6, nariz=.92, olha=.3)
    [contas(O, ab([(.372 - .062 - .006 * i, .582 - .006 * i), (.372, .553 - .016 * i), (.372 + .070 + .006 * i, .584 - .006 * i)], 7), .0062, 17, c, .027) for i,
        c in enumerate(((OURO_, CORN), (LAPIS3, OURO_), (CONCHA, CORN)))]
    R.orelhas(D_); R.tiara(3, .235, .030, OURO_, LAPIS, .105)
    return pronta(T)


def enki():
    T = nova_emb(seed=31); O = T.em(0, 0, 1); PE = '#c78f60'; PEDRAS[PE] = 'pele'; cx, cy = .42, .60
    campo(T, lambda x, y, r: tons(TURQ_, TURQ3, '#227583')(x, y, r) if hypot(x - cx, y - cy) > .30 * r.uniform(.85, 1.15) else tons(TURQ2, TURQ_)(x, y, r), .027, ('aro', cx, cy), mat='faianca')
    # the two rivers: strands that leap from the shoulders and fall at his sides, fish going up in them
    def rio(P, larg, z, s):
        P = ab(P, 14); d = np.gradient(P, axis=0); d /= np.hypot(*d.T)[:, None]; n = np.stack([-d[:, 1], d[:, 0]], 1); cs = (LAPIS2, LAPIS3, CONCHA, TURQ2, LAPIS, CONCHA, LAPIS3)
        w = larg / len(cs); ab_ = np.interp(np.linspace(0, 1, len(P)), [0, .25, 1], [.45, .9, 1.15])
        for i, c in enumerate(cs):
            o = (i - (len(cs) - 1) / 2) * w; q = P + n * (o * ab_ + np.sin(np.linspace(0, 11, len(P)) + i * .5 + s) * w * .32)[:, None]
            O.pc(mo.fita(q, [w * 1.08 * a for a in ab_], (0, 0)), c, z + .0010 * (3 - abs(i - 3)), red=.004, omb=.008, fio=.0021, vol=.2, larg=.005)
        return P
    A = rio([(.250, .520), (.170, .605), (.090, .600), (.062, .490), (.085, .340), (.060, .180), (.085, -.03)], .120, .006, 0)
    B = rio([(.590, .520), (.670, .600), (.735, .580), (.752, .470), (.728, .330), (.750, .180), (.725, -.03)], .120, .006, 1.4)
    for P, k, s, c in ((A, .50, .095, OURO_), (A, .66, .085, CORN2), (A, .84, .100, OURO_), (B, .42, .085, CORN2), (B, .60, .100, OURO_), (B, .80, .090, CORN2)):
        j = int(k * len(P)); d = P[j - 2] - P[j + 2]; peixe(T.em(*P[j], s, atan2(d[1], d[0])), c, CORN if c == OURO_ else OURO_, .013)
    # the robe: lapis with bands of waves, the mantle over a shoulder
    rob = cv([(.335, .555), (.265, .530), (.205, .470), (.190, .34), (.165, .18), (.13, -.04), (.70, -.04), (.67, .18), (.650, .34), (.640, .470), (.580, .530), (.505, .555)], 8)
    pano(O, rob, LAPIS2, .012, [[(.33, .35), (.30, .20), (.28, -.02)], [(.50, .34), (.535, .20), (.55, -.02)]], larg=.03)
    man = cv([(.560, .548), (.640, .480), (.662, .36), (.680, .20), (.70, -.04), (.44, -.04), (.41, .12), (.36, .26), (.275, .38), (.215, .47), (.265, .530), (.330, .500), (.42, .43), (.50, .49)], 8)
    pano(O, man, CORN, .017, [[(.56, .44), (.585, .28), (.60, .0)], [(.49, .40), (.505, .22), (.50, .0)], [(.40, .37), (.455, .24), (.465, .04)]], larg=.022)
    with T.dentro(man):
        [O.pc(mo.fita(np.array([(x, .500 - .058 * i + .35 * (x - .45) * .3 + .009 * sin(x * 75 + i * 1.6)) for x in np.linspace(.18, .74, 60)]), w), c, .0185, red=.003, omb=.004, fio=.0016)
            for i in range(10) for w, c in (((.0085, OURO_),) if i % 2 else ((.0110, CORN3),))]
    barra(O, ab([(.216, .465), (.275, .376), (.360, .256), (.408, .12), (.435, -.03)], 9), .034, 24, (OURO_, CONCHA, LAPIS3), .021)
    franja(O, ab([(.200, .452), (.258, .366), (.342, .246), (.390, .115), (.418, -.03)], 9), .040, 26, CONCHA, .0165, .85, -2.35)
    # the goat-fish, his beast
    PC, PC2 = CONCHA, NACAR; cor_ = ab([(.335, .100), (.45, .045), (.575, .060), (.660, .130), (.640, .225), (.575, .235), (.560, .185)], 12); wd = np.interp(np.linspace(0, 1, len(cor_)), [0, .3, .7, 1], [.150, .135, .080, .030])
    d = np.gradient(cor_, axis=0); d /= np.hypot(*d.T)[:, None]; n_ = np.stack([-d[:, 1], d[:, 0]], 1); e1, e2 = cor_ + n_ * wd[:, None] / 2, cor_ - n_ * wd[:, None] / 2
    [O.pc(mo.poe(cv([(0, -.012), (.05, -.030), (.105, -.020), (.080, .005), (.105, .035), (.05, .030), (0, .012)], 4), *cor_[-1], a), OURO_, .026, fio=.002) for a in (-2.0, -.9)]
    O.pc(mo.fita(cor_, list(wd), (0, 0)), MALAQ3, .022, red=.002); fiadas(O, e1, e2, 17, 5, 'escama', lambda i, j: (MALAQ2, TURQ2, MALAQ)[(i + j) % 3], .024, dz=.0002, sobe=0)
    [O.pc([(x, y - .02), (x - .004 + .012 * i, y + .062 - .004 * i), (x + .034, y - .02)], OURO_, .0215, red=.004, fio=.0018) for i,
        (x, y) in enumerate(((.385, .115), (.420, .105), (.455, .100), (.490, .100), (.522, .106)))]
    peito = cv([(.300, .200), (.255, .165), (.245, .100), (.270, .040), (.34, .010), (.42, .030), (.430, .100), (.395, .165), (.355, .215)], 7)
    O.pc(peito, PC, .027, red=.008, omb=.03, vol=.45, larg=.018)
    fiadas(O, [(.265, .165), (.262, .10), (.29, .035)], [(.375, .165), (.385, .10), (.375, .035)], 5, 6, 'tufo', lambda i, j: PC if (i + j) % 2 else PC2, .029, fio=.0017, risco=.0011)
    braco(O, (.300, .075), (.205, .090), (.185, .020), (.032, .024, .021, .017), PC, .030, musc=False)
    braco(O, (.345, .050), (.265, .045), (.260, -.02), (.032, .024, .021, .017), PC, .032, musc=False)
    [O.pc(cv([(x - .024, y - .024), (x - .018, y + .004), (x + .016, y + .004), (x + .020, y - .024)], 3), BETUME, .033, red=.004) for x, y in ((.184, .018),)]
    G = T.em(.262, .235, .155, 0, True)
    G.pc(cv([(-.10, .12), (-.36, -.02), (-.86, -.26), (-.80, -.78), (-.20, -.82), (.10, -.55), (.24, -.15)], 6), PC, .0275, red=.008, omb=.03, vol=.45, larg=.018)
    fiadas(G, [(-.34, -.10), (-.58, -.30), (-.74, -.60)], [(.12, -.18), (.02, -.46), (-.14, -.72)], 4, 4, 'tufo', lambda i, j: PC if (i + j) % 2 else PC2, .029, fio=.0017, risco=.0011)
    for q, w_ in ((.10, .0), (.0, .0)):
        G.pc(mo.fita(ab([(.12 - q, .22), (-.02 - q, .50), (-.28 - q, .62), (-.52 - q * .6, .48), (-.55, .28)], 9), lambda u: .120 * (1 - u ** 1.6) ** .7 + .008, (0, 1)), OURO_, .029 + .001 * (q == 0),
            red=.005, omb=.010)
        [G.gr(ab([(.10 - q - .075 * i, .30 + .065 * i - .012 * i * i), (.02 - q - .070 * i, .27 + .065 * i - .013 * i * i)], 3), .0012, alfa=.7) for i in range(6)]
    cab = cv([(-.16, .16), (.02, .26), (.20, .235), (.42, .110), (.60, .010), (.640, -.065), (.590, -.130), (.44, -.135), (.26, -.130), (.08, -.180), (-.10, -.12), (-.20, .02)], 6)
    G.pc(cab, PC, .032, red=.007, omb=.024, vol=.5, larg=.012); G.pc(cv([(-.08, .13), (-.30, .16), (-.42, .06), (-.30, .02), (-.10, .05)], 5), PC2, .0345, red=.004, vol=.4)
    G.pc(cv([(.32, -.12), (.42, -.14), (.42, -.30), (.36, -.42), (.32, -.28)], 5), PC2, .031, fio=.0018)
    olho_(G, cv([(.13, .06), (.19, .115), (.28, .09), (.25, .035), (.18, .025)], 5), (.205, .070), OURO_, .034, r=.040, branco=CONCHA)
    G.gr(ab([(.42, -.060), (.52, -.075), (.62, -.060)], 5), .0020); G.gr(ab([(.545, .015), (.57, -.01), (.61, .0)], 4), .0024)
    # his arm: the finger that has an idea; the other hand rests on the beast
    braco(O, (.590, .470), (.660, .330), (.560, .245), (.050, .040, .037, .026), PE, .024)
    O.pc(cv([(.555, .548), (.615, .530), (.665, .465), (.690, .385), (.655, .355), (.600, .375), (.560, .45)], 6), CORN, .026, red=.008, omb=.03, vol=.5, larg=.02)
    barra(O, ab([(.698, .392), (.656, .352), (.602, .366)], 5), .026, 7, (OURO_, LAPIS3), .029); bracelete(O, (.590, .270), -2.45, .031, .014, z=.030)
    mao(O, .565, .250, -2.55, .110, 'segura', PE, .034, vira=False)
    braco(O, (.245, .470), (.200, .345), (.292, .395), (.050, .040, .037, .025), PE, .024)
    O.pc(cv([(.300, .545), (.245, .530), (.198, .475), (.170, .395), (.200, .355), (.255, .372), (.292, .44)], 6), LAPIS2, .026, red=.008, omb=.03, vol=.5, larg=.02)
    barra(O, ab([(.163, .402), (.200, .350), (.262, .366)], 5), .026, 7, (OURO_, CORN), .029)
    bracelete(O, (.268, .384), .45, .029, .013, z=.031); mao(O, .290, .394, 1.15, .115, 'aponta', PE, .033, vira=True)
    # the old, clever face
    L = T.em(.420, .665, .215); R = Rosto(L, -.32, .05, 1.0, .94); R.cabelo(NACAR, .62, 5, 3, .15, .020, BETUME); R.pele(PE, .025, (.20, -.66))
    R.feicoes(TURQ_, CONCHA, nariz=1.1, sorri=1.1, idade=.75, corado=CORN, olha=-.5, baixa=.25); R.barba(CONCHA, .46, 6, 8, .029, 'onda', BETUME, .86, NACAR)
    R.tiara(3, .235, .032, OURO_, LAPIS, .100)
    return pronta(T)


def marduk():
    T = nova_emb(seed=43); O = T.em(0, 0, 1); PE = '#a9683f'; PEDRAS[PE] = 'pele'; hx, hy = .612, .590
    CE = ('#e4dcf0', '#b3a6d8', '#8576b8', '#5f5296', '#443a78', '#332b60'); [PEDRAS.setdefault(c, 'concha') for c in CE]
    campo(T, lambda x, y, r: CE[int(np.clip(hypot(x - hx - .06, y - hy - .06) / .085 + r.uniform(-.5, .5) - .2, 0, 5))], .027, ('aro', hx + .06, hy + .06), mat='pedra')
    # the storm: scrolls of cloud, the lightning between them
    def nuvem(x, y, R, g, s, cs=(NACAR, MADREP), z=.004):
        for k in range(2, -1, -1):
            q = mo.espiral(x, y, R * (1 - .18 * k), R * .12, g, 1.55 * s, 60)
            O.pc(mo.fita(q, lambda u: R * .26 * (1 - .75 * u) + .002, (1, 1)), (cs[0], cs[1], LAPIS3)[k % 3], z + .001 * (2 - k), red=.004, omb=.010, fio=.0022) if k == 0 else None
    for q in ((.17, .70, .12, 3.6, 1), (.03, .55, .10, .5, -1), (.33, .845, .09, 3.4, 1), (.52, .80, .07, .2, -1), (.05, .32, .11, .4, -1), (.72, .10, .09, 3.0, 1), (.78, .30, .07, 3.2, 1)): nuvem(*q)
    def raio_(P, w):
        P = np.array(P); n = len(P); la = np.array([w * (1 - i / (n - 1)) ** .7 for i in range(n)])[:, None] * [1, .25]
        O.pc(np.vstack([P + la, (P - la)[::-1]]), OURO_, .009, red=.005, omb=.008)
    raio_([(.250, .84), (.150, .665), (.205, .672), (.105, .525), (.150, .530), (.060, .375)], .017); raio_([(.120, .560), (.055, .500), (.075, .498), (.010, .43)], .008)
    raio_([(.790, .400), (.725, .290), (.765, .292), (.700, .190), (.735, .190), (.690, .100)], .015)
    # the chariot: the wheel, the box of plates, the pole
    w0 = (.215, .085)
    O.pc(cv([(.05, .33), (.07, .15), (.44, .12), (.50, .20), (.475, .355), (.42, .375), (.36, .285), (.20, .265), (.10, .345)], 4), CORN3, .012, red=.006, vol=.5, mat='corn')
    barra(O, ab([(.052, .335), (.10, .348), (.20, .268), (.36, .288), (.42, .378), (.478, .358)], 6), .034, 26, (OURO_, LAPIS3, CONCHA), .017)
    barra(O, ab([(.07, .155), (.26, .132), (.47, .145)], 6), .030, 18, (OURO_, TURQ_), .016)
    [O.pc(bola(x, y, .017, n=16), OURO_, .016, red=.005) for x, y in ((.12, .24), (.20, .215), (.30, .215), (.39, .24), (.435, .30))]
    O.pc(bola(*w0, .165, n=60), EBANO, .019, red=.005, omb=.012); O.pc(bola(*w0, .138, n=60), LAPIS2, .0185, red=0, fio=.0022)
    [O.pc(mo.poe(cv([(.02, -.010), (.08, -.015), (.140, -.012), (.140, .012), (.08, .015), (.02, .010)], 3), *w0, a), OURO_, .020, red=.004, fio=.0019) for a in np.linspace(.2, 6.48, 9)[:-1]]
    O.pc(bola(*w0, .040, n=24), OURO_, .023, red=.006, omb=.02); O.pc(bola(*w0, .018, n=16), CORN, .027, red=.004)
    [O.pc(bola(w0[0] + cos(a) * .152, w0[1] + sin(a) * .152, .0075, n=9), OURO_, .023, fio=.0014, red=.003) for a in np.linspace(0, 6.28, 25)[:-1]]
    # the cloak on the wind, the body that leans into the throw
    capa = cv([(.300, .545), (.215, .560), (.120, .500), (.045, .425), (-.03, .40), (-.03, .28), (.060, .300), (.110, .270), (.170, .315), (.235, .300), (.275, .38)], 7)
    pano(O, capa, CORN, .013, [[(.25, .52), (.13, .42), (-.02, .35)], [(.27, .46), (.18, .37), (.08, .30)], [(.20, .54), (.10, .46), (.0, .40)]], larg=.02)
    franja(O, ab([(-.03, .285), (.060, .302), (.110, .272), (.170, .317), (.235, .302)], 5), .034, 17, OURO_, .0125, .85, -1.9)
    tor = cv([(.300, .590), (.245, .535), (.250, .43), (.262, .33), (.262, .268), (.360, .275), (.440, .32), (.450, .37), (.475, .44), (.480, .540), (.430, .590), (.36, .60)], 7)
    pano(O, tor, LAPIS, .0165, larg=.026); rosetas(O, tor, (.25, .26, .50, .60), .050, .040, .0062, OURO_, CONCHA, .021)
    barra(O, ab([(.262, .335), (.355, .318), (.448, .345)], 6), .044, 11, (CORN, CONCHA, TURQ_), .022)
    barra(O, ab([(.200, .272), (.285, .262), (.362, .286), (.422, .378), (.482, .358)], 6), .038, 17, (OURO_, LAPIS3, CONCHA), .0235)
    # the net: from his hand it opens over the sky — cords of gold, knots, weights
    A0, A1 = -.62, 1.18; na, nr = 11, 8; NP = lambda u, v: (hx + .004 + cos(A0 + (A1 - A0) * u) * (.045 + .345 * v ** .9) * (1 + .05 * sin(u * 34) * v), hy + .006 + sin(A0 + (A1 - A0) * u) * (.045 + .345 * v ** .9) * (1 + .05 * sin(u * 34) * v))
    for w_, c, zz in ((.0095, BETUME, .0), (.0056, OURO_, .001)):
        for i in range(na + 1): u = i / na; O.pc(mo.fita(np.array([NP(u + .012 * sin(v * 7 + i), v) for v in np.linspace(0, 1, 16)]), w_), c, .010 + zz, fio=0, red=.003, omb=.003)
        for j in range(1, nr + 1):
            for i in range(na): O.pc(mo.fita(ab([NP(i / na + .012 * sin(j / nr * 7 + i), j / nr), NP((i + .5) / na, j / nr - .035), NP((i + 1) / na + .012 * sin(j / nr * 7 + i + 1), j / nr)], 5), w_), c, .010 + zz, fio=0, red=.003, omb=.003)
    [O.pc(bola(*NP(i / na + .012 * sin(j / nr * 7 + i), j / nr), .0058, n=8), OURO_, .013, fio=.0012, red=.003) for i in range(na + 1) for j in range(1, nr)]
    [O.pc(bola(*NP(i / na + .012 * sin(7 + i), 1.0), .0135, n=14), CORN if i % 2 else CONCHA, .014, red=.005, fio=.002) for i in range(na + 1)]
    # the dragon-serpent at the pole: scales of nacre, the horn, the split tongue
    es = ab([(.440, .060), (.530, .045), (.605, .090), (.610, .190), (.560, .270), (.575, .345)], 12); wd = np.interp(np.linspace(0, 1, len(es)), [0, .4, 1], [.150, .125, .070])
    d = np.gradient(es, axis=0); d /= np.hypot(*d.T)[:, None]; n_ = np.stack([-d[:, 1], d[:, 0]], 1); O.pc(mo.fita(es, list(wd), (0, 0)), TURQ3, .022, red=.002)
    fiadas(O, (es - n_ * wd[:, None] / 2)[::-1], (es + n_ * wd[:, None] / 2)[::-1], 20, 6, 'escama', lambda i, j: (OURO_ if j == 0 or j == 5 else (MALAQ2, MALAQ, TURQ2)[(i + j) % 3]), .0235, dz=.0002)
    H = T.em(.590, .372, .165, .12)
    H.pc(mo.fita(ab([(.02, .15), (-.10, .42), (-.02, .66), (.13, .74)], 9), lambda u: .10 * (1 - u ** 1.7) ** .7 + .008, (0, 1)), OURO_, .0235, red=.005)
    [H.pc(mo.fita(ab([(-.10, .08 - .1 * i), (-.34, .16 - .16 * i), (-.46, .34 - .28 * i)], 7), lambda u: .11 * (1 - u) + .01, (0, 1)), CORN, .0225, red=.004) for i in range(2)]
    H.pc(cv([(.20, -.05), (.70, -.02), (.66, -.16), (.40, -.18), (.18, -.14)], 5), CORN3, .024, red=0)
    H.pc(ab([(.40, -.10), (.70, -.10), (.88, -.02), (.80, -.09), (.92, -.16), (.72, -.135), (.40, -.14)], 3), CORN2, .0245, fio=.0014)
    H.pc(cv([(-.10, -.12), (.16, -.12), (.42, -.165), (.66, -.150), (.66, -.21), (.42, -.255), (.12, -.255), (-.12, -.22)], 6), MALAQ2, .025, red=.005, vol=.4, larg=.008)
    H.pc(cv([(-.18, .08), (-.02, .20), (.20, .215), (.42, .130), (.66, .115), (.80, .070), (.82, .0), (.72, -.040), (.46, -.045), (.24, -.075), (.0, -.13), (-.18, -.12)], 6), MALAQ2, .027, red=.007,
        omb=.022, vol=.5, larg=.012)
    [H.pc([(x - .022, -.045), (x, -.125), (x + .022, -.045)], CONCHA, .0275, fio=.0012) for x in (.72, .62, .52, .42)]
    olho_(H, cv([(.13, .07), (.20, .135), (.32, .11), (.28, .055), (.20, .04)], 5), (.225, .085), OURO_, .030, r=.040, branco=CORN2)
    H.gr(ab([(.08, .13), (.20, .185), (.36, .12)], 5), [.001, .0045, .001]); H.gr(ab([(.70, .065), (.74, .045), (.78, .06)], 4), .0026)
    # his arms: one thrown forward with the cords, the other holds the reins
    braco(O, (.300, .520), (.225, .400), (.365, .350), (.054, .042, .040, .028), PE, .023)
    O.pc(cv([(.335, .598), (.270, .585), (.220, .525), (.198, .455), (.225, .420), (.280, .430), (.325, .50)], 6), LAPIS, .025, red=.008, omb=.03, vol=.5, larg=.02)
    barra(O, ab([(.190, .462), (.226, .414), (.288, .424)], 5), .026, 7, (CORN, OURO_), .028); bracelete(O, (.335, .357), -.35, .034, .015, z=.029)
    [O.pc(mo.fita(ab([(.395, .345 - .012 * i), (.46, .30 - .02 * i), (.555, .335 - .03 * i)], 7), .0085), EBANO, .030, fio=.0014) for i in range(2)]; punho_(O, .362, .351, -.22, .092, PE, .032)
    braco(O, (.440, .545), (.548, .485), (hx - .012, hy - .010), (.054, .042, .038, .027), PE, .025)
    O.pc(cv([(.405, .600), (.465, .592), (.525, .555), (.552, .512), (.545, .465), (.490, .452), (.41, .51)], 6), LAPIS, .027, red=.008, omb=.03, vol=.5, larg=.02)
    barra(O, ab([(.558, .516), (.547, .460), (.488, .446)], 5), .026, 6, (CORN, OURO_), .030); bracelete(O, (.585, .552), 1.05, .032, .014, z=.031)
    punho_(O, hx - .012, hy - .010, .85, .092, PE, .034)
    # the head, set against the wind
    L = T.em(.375, .700, .185, -.10); L.z0 = .010

    perfil(L, PE, nz=1.2, ts=.4, zanga=1., idade=.25, iris=TURQ_, bo=.6, z=.018); barba_perfil(L, EBANO, .46, 6, 6, .023)
    fiadas(L, ab([(.02, .22), (-.03, .02), (-.03, -.28), (.0, -.66)], 5), ab([(-.40, .24), (-.52, -.05), (-.54, -.34), (-.46, -.66)], 5), 7, 5, 'cacho', EBANO, .0225, risco_cor=OURO_)
    chifres(L, 3, .026)
    return pronta(T)


def cedro(L, cor=MALAQ, z=.010, tronco=TERRA):
    """A cedar of the mountains, 1 high, its foot at 0."""
    L.pc([(-.035, 0), (.035, 0), (.02, .5), (-.02, .5)], tronco, z, fio=.0018, mat='pele')
    for i, (y, w) in enumerate(((.18, .36), (.36, .31), (.54, .24), (.71, .16))):
        L.pc(cv([(-w, y), (-w * .55, y + .13), (0, y + .30), (w * .55, y + .13), (w, y), (w * .4, y + .035), (0, y), (-w * .4, y + .035)], 4), (cor, MALAQ2)[i % 2], z + .001 * i, red=.004, omb=.010,
            fio=.0020, vol=.3, larg=.008)


def shamash():
    T = nova_emb(seed=53); O = T.em(0, 0, 1); PE = '#d59b5c'; PEDRAS[PE] = 'pele'; cx, cy = .43, .56; CE = ('#fdf3d3', '#fbeabb', '#f3d79a', '#d9d3a8', '#a9c9bd', '#7fb0b0')
    campo(T, lambda x, y, r: CE[int(np.clip(hypot(x - cx, y - .62) / .092 + r.uniform(-.45, .45) - .4, 0, 5))], .028, ('aro', cx, cy), mat='concha')
    # fire from his shoulders
    for s, x0 in ((1, .555), (-1, .305)):
        for i, (a, c) in enumerate(((.20, .30), (.55, .335), (.92, .33), (1.28, .25))):
            an = a if s > 0 else pi - a; d, n = np.array([cos(an), sin(an)]), np.array([-sin(an), cos(an)]); P = np.array([np.array([x0, .515]) + d * c * t + n * .020 * sin(t * 8.5) * s for t in np.linspace(0, 1, 26)])
            O.pc(mo.fita(P, lambda u: .066 * (1 - u) ** .75 * min(1, .45 + u * 2.4) + .002, (0, 1)), CORN if i % 2 else CORN2, .004, red=.004, vol=.2, larg=.006)
            O.pc(mo.fita(P[:22], lambda u: .036 * (1 - u) ** .75 * min(1, .5 + u * 2.4) + .002, (0, 1)), OURO_, .007, red=.004, omb=.009, fio=.0020)
    # the two mountains, scale over scale, the gold of the day on their edge
    def monte(P, seed):
        L_ = np.vstack([ab(P, 9), [(P[-1][0], -.04), (P[0][0], -.04)]]); O.pc(L_, CORN3, .010, red=.004, mat='pedra'); r = np.random.default_rng(seed)
        cs = ('#a8624a', '#8d4c3c', '#bd7a58', '#7a4038'); x0, x1 = min(q[0] for q in P), max(q[0] for q in P); n = max(4, int((x1 - x0) / .047))
        with T.dentro(L_): fiadas(O, [(x0, .47), (x0, -.05)], [(x1, .47), (x1, -.05)], 13, n, 'escama', lambda i, j: cs[int(r.integers(4))], .011, dz=.0005, red=.0045, omb=.014, vol=.35, larg=.009, mat='concha')
        O.pc(mo.fita(ab(P, 9), .014), OURO_, .019, red=.004, fio=.0022)
    monte([(-.05, .325), (.01, .372), (.055, .366), (.088, .300), (.108, .195), (.140, .152), (.250, .146), (.290, .060), (.30, -.03)], 3)
    # his robe: a skirt of five flounces, the thigh that climbs
    BAB = (LAPIS, LAPIS2, LAPIS3); O.pc([(.30, .33), (.27, -.04), (.62, -.04), (.56, .33)], LAPIS4, .0125, fio=0)
    fiadas(O, [(.315, .325), (.295, .14), (.28, -.06)], [(.555, .325), (.585, .14), (.61, -.06)], 6, 8, 'tufo', lambda i, j: BAB[i % 3], .013, .05, risco_cor=OURO_)
    monte([(.505, -.03), (.535, .10), (.585, .215), (.640, .325), (.705, .385), (.775, .365), (.85, .29)], 8)
    [cedro(O.em(x, y, k), MALAQ, .021) for x, y, k in ((.022, .355, .115), (.720, .375, .130), (.655, .325, .095))]
    coxa = cv([(.46, .345), (.35, .362), (.262, .378), (.212, .350), (.200, .285), (.198, .200), (.250, .188), (.312, .196), (.326, .262), (.40, .225), (.48, .22)], 7)
    pano(O, coxa, LAPIS3, .0215, [[(.43, .30), (.33, .325), (.25, .335)], [(.42, .255), (.33, .285), (.27, .305)], [(.243, .33), (.232, .27), (.228, .205)], [(.285, .30), (.275, .25), (.276, .20)]], larg=.022)
    franja(O, ab([(.196, .200), (.250, .188), (.316, .196)], 6), .026, 11, OURO_, .021, .85, -pi / 2)
    barra(O, ab([(.194, .212), (.250, .200), (.318, .208)], 6), .024, 8, (OURO_, CORN, CONCHA), .025)
    O.pc(cv([(.225, .195), (.215, .165), (.160, .150), (.135, .163), (.165, .185), (.200, .205), (.275, .200), (.288, .160), (.24, .150)], 5), PE, .021, vol=.4, larg=.010)
    [O.pc(mo.fita(ab(q, 5), .008), OURO_, .023, fio=.0014) for q in ([(.185, .195), (.200, .170), (.195, .153)], [(.215, .203), (.232, .178), (.25, .152)])]
    # the breast, the mantle over a shoulder, the belt
    tor = cv([(.375, .575), (.310, .560), (.272, .520), (.285, .43), (.312, .33), (.43, .315), (.555, .33), (.580, .43), (.590, .520), (.550, .560), (.485, .575)], 7)
    pano(O, tor, CORN, .024, larg=.024); rosetas(O, tor, (.27, .34, .60, .58), .046, .036, .0058, OURO_, CONCHA, .028)
    man = cv([(.480, .578), (.555, .562), (.598, .515), (.600, .43), (.585, .33), (.50, .32), (.455, .40), (.385, .47), (.300, .505), (.268, .525), (.300, .560), (.36, .545), (.43, .52)], 8)
    pano(O, man, LAPIS2, .028, [[(.52, .51), (.545, .42), (.54, .33)], [(.44, .50), (.505, .42), (.515, .33)]], larg=.018)
    franja(O, ab([(.268, .520), (.300, .500), (.385, .464), (.452, .396), (.497, .318)], 9), .030, 22, OURO_, .0275, .85, -2.3)
    barra(O, ab([(.300, .335), (.43, .318), (.562, .336)], 8), .042, 14, (OURO_, TURQ_, CONCHA), .032)
    # the saw of the judge, in the hand he lifts; the ring in the other
    A = ab([(.196, .560), (.200, .640), (.222, .735), (.268, .830)], 12); d = np.gradient(A, axis=0); d /= np.hypot(*d.T)[:, None]; n = np.stack([-d[:, 1], d[:, 0]], 1)
    la = np.interp(np.linspace(0, 1, len(A)), [0, .2, .7, 1], [.020, .046, .058, .012])
    den = [A[i] + n[i] * (la[i] + (.020 if i % 3 == 1 else -.004) * (3 < i < len(A) - 2)) for i in range(len(A))]
    O.pc(np.vstack([den, (A - n * .010)[::-1]]), OURO_, .026, red=.006, omb=.012); O.gr(A[3:-3] + n[3:-3] * la[3:-3, None] * .45, [.0006, .0018, .0006])
    O.pc(mo.fita(A[:8] + [-.0, -.045], .024), EBANO, .0255); O.pc(bola(.194, .495, .018, n=16), OURO_, .027, red=.005)
    braco(O, (.325, .515), (.205, .420), (.202, .528), (.050, .040, .037, .026), PE, .030)
    O.pc(cv([(.375, .572), (.315, .562), (.265, .525), (.222, .475), (.232, .430), (.285, .430), (.335, .47)], 6), CORN, .032, red=.008, omb=.03, vol=.5, larg=.02)
    barra(O, ab([(.216, .480), (.230, .428), (.287, .424)], 5), .026, 7, (OURO_, LAPIS3), .034); bracelete(O, (.202, .497), pi / 2, .031, .013, z=.034)
    punho_(O, .200, .525, pi / 2, .088, PE, .036, vira=True)
    braco(O, (.550, .505), (.665, .425), (.545, .400), (.050, .040, .037, .026), PE, .030)
    O.pc(cv([(.500, .568), (.565, .562), (.618, .520), (.672, .470), (.660, .430), (.605, .435), (.545, .47)], 6), LAPIS2, .032, red=.008, omb=.03, vol=.5, larg=.02)
    barra(O, ab([(.680, .478), (.662, .426), (.605, .430)], 5), .026, 7, (OURO_, CORN), .034)
    O.pc(mo.fita(ab([(.512, .30), (.500, .56)], 4), .013), EBANO, .034, red=.004); O.pc(une(mo.fita(bola(.480, .470, .042, n=40), .015)), OURO_, .035, red=.004)
    bracelete(O, (.575, .406), 3.3, .031, .013, z=.034); punho_(O, .548, .400, 3.22, .088, PE, .036)
    # the face that sees everything
    L = T.em(.438, .690, .185, .05, True); L.z0 = .014; c = '#7d3d1f'; PEDRAS[c] = 'pele'
    perfil(L, PE, nz=.9, ts=.2, zanga=.3, idade=.30, iris=OURO_, sobr=c, z=.018); barba_perfil(L, c, .52, 7, 6, .023, risco_cor=OURO_)
    fiadas(L, ab([(.02, .22), (-.03, .02), (-.03, -.28), (.0, -.66)], 5), ab([(-.40, .24), (-.52, -.05), (-.54, -.34), (-.46, -.66)], 5), 7, 5, 'cacho', c, .0225, risco_cor=OURO_)
    chifres(L, 3, .026, casco=CORN)
    return pronta(T)


def ereshkigal():
    T = nova_emb(seed=61); O = T.em(0, 0, 1); PE = '#d3cdbd'; PEDRAS[PE] = 'nacar'; cx = .40; LEAO = '#33487a'; PEDRAS[LEAO] = 'lapis'
    campo(T, lambda x, y, r: None if y < .5 or hypot(x - cx, y - .5) < .42 else tons(LAPIS4, ARDOSIA2)(x, y, r), .027, ('aro', cx, .5))
    # seven gates, one inside the other, each darker than the last
    r = np.random.default_rng(4); TOM = [LAPIS3, LAPIS, '#1c3a80', LAPIS2, '#112453', LAPIS4, '#0a1330']
    for c in TOM: PEDRAS[c] = 'lapis'
    for k in range(7):
        w, h = .455 - .046 * k, .955 - .052 * k; w2, h2 = w - .040, h - .040; P = lambda s, a, b: (cx + s * a, b)
        def anel_(a, h_, t):                                          # (a point of the arch: up one side, round, down the other)
            reto = h_ - a; L_ = 2 * reto + pi * a; q = t * L_; return (cx - a, q) if q < reto else (cx + a, L_ - q) if q > L_ - reto else (cx - a * cos((q - reto) / a), reto + a * sin((q - reto) / a))
        m = int(60 - 5 * k)
        for i in range(m):
            t0, t1 = i / m, (i + 1) / m; q = np.array([anel_(w, h, t0), anel_(w, h, t1), anel_(w2, h2, t1), anel_(w2, h2, t0)]); c = q.mean(0)
            T.forma(c + (q - c) * .90, TOM[k] if r.random() > .25 else TOM[min(6, k + 1)], .012 - .0016 * k, .0024, .007, tom=r.normal(0, .10))
        O.pc(mo.fita(np.array([anel_(w2 - .003, h2 - .003, t) for t in np.linspace(0, 1, 80)]), .0075), OURO_, .0125 - .0016 * k, red=.003, fio=.0018)
        [O.pc(bola(*anel_(w - .02, h - .02, t), .0095, n=12), CORN if k % 2 else TURQ_, .0145 - .0016 * k, red=.004, fio=.002) for t in ((.5,) if k > 3 else (.36, .5, .64))]
    # the throne
    enc = np.vstack([[(.235, .10), (.235, .50)], mo.curva([(.235, .50), (.265, .585), (.33, .600), (.40, .605), (.47, .600), (.535, .585), (.565, .50)], 6), [(.565, .50), (.565, .10)]])
    O.pc(enc, OURO_, .004, red=.004); O.pc((enc - [cx, .3]) * [.90, .95] + [cx, .3], CORN3, .005, red=.003)
    for s in (1, -1):
        O.pc(caixa(cx + s * .185 - .02, .10, cx + s * .185 + .02, .585), LAPIS2, .007, red=.006, omb=.016, vol=.4)
        [O.pc(caixa(cx + s * .185 - .025, y, cx + s * .185 + .025, y + .016), OURO_, .009, red=.004) for y in (.17, .30, .43, .565)]
        coruja(O.em(cx + s * .200, .580, .170, 0, s < 0), ARDOSIA, .013)
    O.pc([(.04, .055), (.76, .055), (.80, -.03), (.0, -.03)], ARDOSIA2, .010, red=.004); barra(O, [(.045, .040), (.755, .040)], .034, 30, (OURO_, LAPIS3, CORN), .013, 'losango')
    # the robe of feathers of those who live below
    PN = (LAPIS2, ARDOSIA, '#24386e', MADREP); PEDRAS['#24386e'] = 'lapis'; O.pc(cv([(.30, .36), (.235, .30), (.215, .18), (.165, .035), (.40, .02), (.635, .035), (.585, .18), (.565, .30), (.50, .36)], 6), LAPIS4, .013, fio=0)
    fiadas(O, [(.290, .345), (.238, .285), (.215, .18), (.170, .060)], [(.510, .345), (.562, .285), (.585, .18), (.630, .060)], 7, lambda i: 9, 'pena', lambda i, j: PN[3] if i % 3 == 2 else PN[(i + j) % 3], .014, .06, red=.0035, vol=.3, larg=.007)
    [O.pc(cv([(x - .038, .030), (x - .030, .062), (x + .004, .076), (x + .036, .060), (x + .040, .030)], 5), PE, .0145, vol=.4) for x in (.345, .455)]
    for x in (.345, .455): O.pc(mo.fita(ab([(x - .034, .052), (x + .002, .060), (x + .038, .050)], 5), .011), OURO_, .0165, red=.003, fio=.0016); [O.gr([(x - .022 + .013 * i, .031), (x - .021 + .0125 * i, .044)], [.0016, .0005]) for i in range(4)]
    [O.modela(bola(cx + s * .085, .300, .060, .050), .0080, .045) for s in (1, -1)]
    # the breast, the belt, a mantle of small scales
    tor = cv([(.355, .560), (.290, .545), (.252, .500), (.278, .42), (.300, .335), (.40, .318), (.50, .335), (.522, .42), (.548, .500), (.510, .545), (.445, .560)], 7); pano(O, tor, LAPIS2, .018, larg=.022)
    with T.dentro(tor): fiadas(O, [(.25, .56), (.25, .33)], [(.55, .56), (.55, .33)], 9, 12, 'escama', lambda i, j: (LAPIS, LAPIS3, '#24386e')[(i + 2 * j) % 3], .021, fio=.0016, dz=.0002)
    [O.modela(bola(cx + s * .055, .448, .038), .0055, .022) for s in (1, -1)]; barra(O, ab([(.292, .345), (.40, .326), (.508, .345)], 8), .038, 13, (CORN, MADREP, TURQ_), .0245)
    # the lions of the arms of the throne
    for s in (1, -1):
        q = O.em(cx + s * .275, .02, 1, 0, s < 0)
        q.pc(cv([(-.075, .20), (-.02, .26), (.045, .20), (.060, .10), (.055, .02), (-.07, .02), (-.095, .10)], 6), LEAO, .016, red=.009, omb=.03, vol=.4)
        [q.gr(ab([(.02 - .02 * i, .13), (.022 - .02 * i, .05)], 3), [.0004, .0018], OURO_) for i in range(2)]; pata_leao(q, .045, .022, 0, .070, LEAO, .018)
        pata_leao(q, -.015, .020, 0, .070, LEAO, .020)
        C = q.em(-.050, .225, .155, .05); juba(C, .05, .05, (.22, .54, .80, .98), .7, 5.4, 15, (OURO_, '#24386e', LAPIS3), .019); leao_cara(C, LEAO, .026, boca=.7)
    # one hand on the beast, the other raised: silence
    braco(O, (.510, .500), (.592, .400), (.606, .300), (.044, .034, .031, .021), PE, .028)
    O.pc(cv([(.470, .556), (.525, .545), (.572, .490), (.606, .425), (.585, .392), (.540, .400), (.495, .46)], 6), LAPIS2, .030, red=.007, omb=.025, vol=.4, larg=.016)
    barra(O, ab([(.618, .428), (.586, .386), (.534, .395)], 5), .026, 6, (OURO_, CORN), .033); bracelete(O, (.604, .322), -1.5, .025, .011, z=.033)
    mao(O, .606, .302, -1.55, .095, 'segura', PE, .035, vira=True)
    braco(O, (.290, .500), (.175, .385), (.180, .505), (.044, .034, .031, .021), PE, .028)
    O.pc(cv([(.330, .556), (.275, .545), (.225, .485), (.178, .430), (.190, .385), (.240, .390), (.300, .45)], 6), LAPIS2, .030, red=.007, omb=.025, vol=.4, larg=.016)
    barra(O, ab([(.170, .436), (.188, .380), (.243, .384)], 5), .026, 6, (OURO_, CORN), .033); bracelete(O, (.180, .480), pi / 2, .025, .011, z=.033)
    mao(O, .181, .502, pi / 2, .120, 'aberta', PE, .035, vira=True)
    # her face, the crown of bone and gold
    L = T.em(cx, .668, .178); R = Rosto(L, .10, .06, .97, .90); R.cabelo(EBANO, .80, 6, 3, .20, .020, MADREP); R.pele(PE, .025, (.17, -.72)); R.feicoes(OURO_, EBANO, CORN3, 1.05, fem=True, nariz=.95, zanga=.25, corado='#7b7a92', baixa=.30)
    [contas(O, ab([(cx - .055 - .008 * i, .566 - .008 * i), (cx + .005, .534 - .018 * i), (cx + .065 + .008 * i, .566 - .008 * i)], 7), .0066, 17, c, .028) for i,
        c in enumerate(((MADREP, CORN), (OURO_, LAPIS3), (MADREP, TURQ_)))]
    R.tiara(4, .230, .032, MADREP, LAPIS4, .098)
    return pronta(T)


def casinhas(T, x0, x1, y, n, seed, cores, z=.012, luz=OURO_, alto=(.05, .12)):
    """The roofs of a city by night: boxes of brick, their little windows lit."""
    r = np.random.default_rng(seed); O = T.em(0, 0, 1); x = x0
    while x < x1:
        w, h = r.uniform(.055, .10), r.uniform(*alto); c = cores[int(r.integers(len(cores)))]
        O.pc(caixa(x, -.05, x + w, y + h), c, z, red=.004, omb=.012, vol=.35, larg=.010, mat='pedra')
        O.pc(caixa(x - .004, y + h - .004, x + w + .004, y + h + .010), mix(c, '#ffffff', .25), z + .001, red=.003, fio=.0020, mat='pedra')
        for j in range(int(h / .042)):
            for i in range(max(1, int(w / .030))):
                X = x + .012 + i * .028; Y = y + h - .030 - j * .038
                X + .014 < x + w and r.random() < .72 and O.pc(np.vstack([[(X, Y), (X + .012, Y)], [(X + .012, Y + .012), (X + .006, Y + .019), (X, Y + .012)]]), luz if r.random() < .8 else CORN2,
                    z + .002, red=.002, fio=.0018)
        x += w * r.uniform(.80, 1.0)


def nanna():
    T = nova_emb(seed=71); O = T.em(0, 0, 1); PE = '#c08c5e'; PEDRAS[PE] = 'pele'; cx, cy, R0 = .405, .575, .350; N1, N2 = '#1a3270', '#0f2152'; PEDRAS[N1] = PEDRAS[N2] = 'lapis'
    disco = lambda x, y: hypot(x - cx, y - cy) < R0
    campo(T, lambda x, y, r: None if hypot(x - cx, y - cy) < R0 - .02 else tons(N1, N2, LAPIS4)(x, y, r), .026, ('aro', cx, cy))
    campo(T, lambda x, y, r: tons('#5f86bd', LAPIS3, '#7ea2cc')(x, y, r) if disco(x, y) else None, .024, ('aro', cx, cy), z=.002, mat='lapis', seed=9)
    r = np.random.default_rng(8)
    for x, y, q in ((.040, .660, .030), (.735, .715, .034), (.772, .590, .018), (.030, .530, .018), (.050, .330, .028), (.125, .280, .020), (.770, .420, .022), (.735, .320, .030), (.185, .235, .016), (.100, .640, .015),
        (.150, .725, .020), (.205, .815, .016), (.545, .835, .022), (.640, .745, .018), (.700, .640, .020), (.560, .640, .014), (.115, .560, .018)):
        estrela(O, x, y, q, 8 if q > .019 else 4, OURO_ if int(x * 1000) % 3 else NACAR, CORN if q > .025 else None, .006, .38, x * 9)
    # the city that sleeps: the ziggurat, the roofs
    ZC = ('#7484b8', '#8794c2', '#6273a8')
    for i in range(4):
        w, y = .200 - .042 * i, .050 + .058 * i
        tijolos(T, [(.60 - w, y - .06), (.60 + w, y - .06), (.60 + w - .012, y + .055), (.60 - w + .012, y + .055)], ZC, .018, .006 + .0012 * i, i, 2.0)
        O.pc(caixa(.60 - w + .004, y + .050, .60 + w - .004, y + .060), '#8d9cc4', .009 + .0012 * i, fio=.0018, mat='pedra')
    O.pc(caixa(.565, .272, .635, .325), LAPIS3, .0115, red=.004); O.pc(np.vstack([[(.588, .272), (.612, .272), (.612, .295)], [(.600, .308), (.588, .295)]]), OURO_, .013, red=.003)
    O.pc([(.575, -.02), (.625, -.02), (.610, .272), (.590, .272)], '#8d9cc4', .0112, mat='pedra')
    [O.gr([(.578 + .0011 * i, .01 + .020 * i), (.622 - .0011 * i, .01 + .020 * i)], .0015) for i in range(13)]
    casinhas(T, -.04, .50, .055, 7, 3, ('#46548a', '#5a4f7c', '#34427a'), .012, alto=(.05, .13)); casinhas(T, -.03, .84, -.02, 9, 5, ('#6b5f8c', '#4c5d95', '#7d6a8e'), .015, alto=(.045, .085))
    # his load: stars heaped at the bow and the stern, behind the hull
    def pilha(pts): [estrela(O, x, y, q, 8, c, m, .010 + .0008 * i, .42, .3 * i) for i, (x, y, q, c, m) in enumerate(pts)]
    pilha([(.120, .505, .052, OURO_, CORN), (.215, .430, .058, NACAR, LAPIS), (.105, .460, .044, OURO_, TURQ_), (.160, .440, .062, OURO_, LAPIS), (.190, .515, .046, NACAR, CORN), (.235, .500, .038, OURO_, TURQ_)])
    pilha([(.690, .505, .050, OURO_, CORN), (.625, .430, .056, NACAR, LAPIS), (.665, .450, .050, OURO_, TURQ_), (.590, .405, .050, OURO_, CORN)])
    # the god of the blue beard: a robe of tufts under a smooth mantle
    O.pc([(.28, .43), (.26, .30), (.55, .30), (.53, .43)], LAPIS4, .013, fio=0); fiadas(O, [(.285, .43), (.268, .38), (.255, .32)], [(.530, .43), (.545, .38), (.555, .32)], 3, 8, 'tufo', lambda i, j: CONCHA if i % 2 else CONCHA2, .014, .05)
    tor = cv([(.355, .575), (.290, .562), (.245, .520), (.258, .43), (.278, .365), (.40, .345), (.535, .365), (.552, .43), (.562, .520), (.520, .562), (.455, .575)], 7); pano(O, tor, CONCHA, .018, larg=.022)
    man = cv([(.300, .568), (.240, .525), (.238, .43), (.225, .34), (.35, .315), (.415, .40), (.485, .47), (.555, .495), (.560, .535), (.490, .540), (.39, .520)], 8)
    pano(O, man, TURQ_, .022, [[(.29, .53), (.285, .43), (.275, .34)], [(.36, .50), (.345, .42), (.325, .33)], [(.44, .515), (.415, .46), (.38, .37)]], larg=.016)
    franja(O, ab([(.350, .312), (.415, .396), (.487, .466), (.560, .492)], 8), .028, 17, OURO_, .0215, .85, -.95)
    # the boat that is the moon: plates of nacre, ribs, a rail of gold
    q0 = lambda a: (cx + cos(a) * R0, cy + sin(a) * R0); a0, a1 = pi + .16, 2 * pi - .16; cc = np.array([cx, cy + .130]); r1 = hypot(q0(a0)[0] - cc[0], q0(a0)[1] - cc[1])
    b0, b1 = atan2(q0(a0)[1] - cc[1], q0(a0)[0] - cc[0]) + 2 * pi, atan2(q0(a1)[1] - cc[1], q0(a1)[0] - cc[0]) + 2 * pi; q1 = lambda b: (cc[0] + cos(b) * r1, cc[1] + sin(b) * r1)
    m = 13
    fora = np.array([q0(a) for a in np.linspace(a0, a1, 60)]); dentro_ = np.array([q1(b) for b in np.linspace(b0, b1, 60)]); O.pc(np.vstack([fora, dentro_[::-1]]), NACAR, .024, red=.004)
    F0, F1 = ao_longo(fora), ao_longo(dentro_)
    for i in range(m):
        u, v = i / m, (i + 1) / m
        for k in range(3):
            g = lambda t, s: F1(t) + (F0(t) - F1(t)) * s; s0, s1 = k / 3, (k + 1) / 3
            O.pc(np.vstack([[g(t, s0) for t in np.linspace(u, v, 5)], [g(t, s1) for t in np.linspace(v, u, 5)]]), (NACAR, CONCHA, MADREP)[(i + k) % 3], .0255 + .0008 * (1 - abs(k - 1)), red=.0045,
                omb=.014, fio=.0022, vol=.15)
    O.pc(mo.fita(dentro_, .0135), OURO_, .031, red=.004); O.pc(mo.fita(fora, .0095), OURO_, .0295, red=.004)
    [O.pc(bola(*(F1((i + .5) / 14) * .5 + F0((i + .5) / 14) * .5), .0105, n=14), LAPIS if i % 2 else CORN, .030, red=.004) for i in range(2, 12)]
    [estrela(O, *q0(a), .030, 8, OURO_, CORN, .031, .42) for a in (a0, a1)]
    # the pole he leans on, both hands
    O.pc(mo.fita(ab([(.655, .850), (.590, .56), (.520, .235)], 6), .0155), EBANO, .0325, red=.005)
    [O.pc(mo.fita(ab([(.655 - .0022 * k * 10, .850 - .0098 * k * 10), (.6527 - .0022 * k * 10, .840 - .0098 * k * 10)], 2), .019), OURO_, .0335, fio=.0014) for k in range(5)]
    braco(O, (.525, .515), (.640, .420), (.612, .555), (.048, .038, .035, .025), PE, .029)
    O.pc(cv([(.480, .570), (.535, .560), (.590, .515), (.645, .465), (.640, .418), (.590, .418), (.525, .47)], 6), CONCHA, .031, red=.007, omb=.025, vol=.45, larg=.016)
    barra(O, ab([(.656, .470), (.642, .412), (.588, .412)], 5), .026, 7, (LAPIS3, OURO_), .034); bracelete(O, (.614, .530), 1.8, .029, .012, z=.034)
    punho_(O, .607, .560, 1.75, .086, PE, .036, vira=True)
    braco(O, (.285, .515), (.345, .400), (.530, .425), (.048, .038, .035, .025), PE, .030)
    O.pc(cv([(.325, .570), (.275, .560), (.248, .510), (.262, .43), (.300, .378), (.350, .372), (.372, .42), (.350, .50)], 6), TURQ_, .032, red=.007, omb=.025, vol=.45, larg=.016)
    barra(O, ab([(.296, .368), (.352, .362), (.385, .418)], 5), .026, 7, (OURO_, CORN), .035); bracelete(O, (.500, .420), .13, .029, .012, z=.035)
    punho_(O, .528, .424, .15, .086, PE, .037)
    L = T.em(.400, .678, .195); L.z0 = .004; R = Rosto(L, .46, .02, 1.0, 1.0); R.cabelo(LAPIS2, .62, 5, 3, .17, .020, OURO_); R.pele(PE, .025, (.18, -.70))
    R.feicoes(LAPIS3, LAPIS2, nariz=1.05, sorri=.35, idade=.35, olha=.25, baixa=.2); R.barba(LAPIS3, .48, 6, 8, .029, 'cacho', OURO_, .9, LAPIS)
    R.tiara(2, .235, .032, OURO_, NACAR, .105, topo=False)
    c = R.anel(.60, 0)[:, 0].mean()
    L.pc(np.vstack([mo.curva([(c - .17, .82), (c - .13, .68), (c, .61), (c + .13, .68), (c + .17, .82)], 7), mo.curva([(c + .17, .82), (c + .09, .73), (c, .695), (c - .09, .73), (c - .17, .82)], 7)]),
        NACAR, .040, red=.005)
    return pronta(T)


def gazela(L, cor='#c98a4e', z=.016, clara=CONCHA, olho=EBANO, baixa=0.):
    """The head of a gazelle, looking to +x: from the nose to the nape ≈ 1; the horns go up and back in rings."""
    PEDRAS.setdefault(cor, 'pele')
    for d, q in ((.07, -.002), (0., .003)):
        h = ab([(-.12 + d, .16), (-.20 + d, .50), (-.42 + d, .86), (-.40 + d, 1.22)], 12)
        L.pc(mo.fita(h, lambda u: .115 * (1 - u ** 1.5) ** .8 + .010, (0, 1)), EBANO, z + q, red=.005, omb=.010)
        [L.gr([h[i] + [-.05, .012], h[i] + [.05, .030]], .0014, OURO_, alfa=.9) for i in range(2, 22, 2)]
    L.pc(cv([(-.26, .10), (-.42, .24), (-.72, .26), (-.86, .16), (-.66, .06), (-.40, .0)], 5), cor, z + .001, red=.005, vol=.4, larg=.007); L.pc(cv([(-.38, .13), (-.52, .19), (-.70, .18), (-.52, .09)], 4), ROSA, z + .003, fio=.0014, red=.002)
    L.pc(cv([(-.34, .02), (-.22, .16), (-.04, .215), (.14, .155), (.36, .045), (.545, -.040), (.585, -.115), (.530, -.180), (.38, -.185), (.18, -.175), (-.02, -.235), (-.20, -.26), (-.32, -.16)], 6),
        cor, z + .004, red=.007, omb=.024, vol=.5, larg=.011)
    L.pc(cv([(.06, .125), (.28, .035), (.44, -.040), (.40, -.075), (.20, -.020), (.04, .055)], 4), clara, z + .005, fio=.0016, red=.003)
    L.pc(mo.fita(ab([(.06, .035), (.20, -.055), (.36, -.115)], 5), lambda u: .055 * sin(pi * min(1, u * .9 + .1)) + .006), EBANO, z + .0055, fio=0, red=.002)
    L.pc(cv([(.470, -.030), (.560, -.060), (.590, -.115), (.520, -.110)], 4), BETUME, z + .006, fio=.0012, red=.003)
    L.gr(ab([(.36, -.135), (.46, -.145), (.555, -.140)], 4), .0017)
    olho_(L, cv([(-.045, .045), (.0, .115), (.085, .095), (.095, .035), (.03, .015)], 5), (.030, .066), olho, z + .006, r=.052, branco=OURO_)
    L.pc(cv([(-.10, -.20), (.10, -.19), (.30, -.18), (.14, -.215), (-.06, -.265)], 4), clara, z + .005, fio=.0014, red=.002)


def pelo(L, contorno, E, D, n, m, cores, z=.014, forma='onda', **k):
    """Fur or a fleece over a plate: the plate, then rows of locks that spill over its edge."""
    L.pc(contorno, cores[0], z, red=.008, omb=.03, vol=.4, larg=.02); fiadas(L, E, D, n, m, forma, lambda i, j: cores[(i * 2 + j) % len(cores)], z + .002, **k)


def enkidu():
    T = nova_emb(seed=83); O = T.em(0, 0, 1); PE = '#b0693c'; PEDRAS[PE] = 'pele'; CA = '#5a2c19'; CA2 = '#7a3f22'; PEDRAS[CA] = PEDRAS[CA2] = 'pele'; GZ = '#d29a5a'; GZ2 = '#b57d45'; PEDRAS[GZ] = PEDRAS[GZ2] = 'pele'
    campo(T, lambda x, y, r: tons('#a9c79a', '#c9d8a6', '#e4dfb0')(x, y, r) if y > .60 + .03 * sin(x * 9) else tons(MALAQ2, MALAQ, '#5d9a6c')(x, y, r) if y > .40 + r.uniform(-.03, .03)
        else tons(MALAQ, MALAQ3)(x, y, r), .027, lambda x, y: (x, y - .03 * sin(x * 9)), mat='malaq')
    # far off, the city: the wall, the towers, the house of the god
    U = ('#c98d5a', '#d9a56c', '#b97a4a'); tijolos(T, np.vstack([[(.42, .625)], ameias(.42, .86, .685, 11, .55, .014), [(.86, .625)]]), U, .015, .004, 3)
    [tijolos(T, np.vstack([[(x, .625)], ameias(x, x + .050, .715, 3, .5, .012), [(x + .050, .625)]]), U, .014, .0055, i) for i, x in enumerate((.445, .545, .720))]
    for i in range(3): tijolos(T, [(.590 + .020 * i, .690 + .030 * i), (.735 - .020 * i, .690 + .030 * i), (.730 - .020 * i, .722 + .030 * i), (.595 + .020 * i, .722 + .030 * i)], ('#e3b67c', '#d6a267'), .014, .0045 + .0006 * i, i)
    O.pc(caixa(.645, .782, .680, .812), LAPIS3, .007, red=.003)
    # reeds
    r = np.random.default_rng(6)
    for x, h, b in ((.035, .60, .02), (.075, .70, .05), (.015, .48, -.02), (.110, .56, .03), (.755, .50, -.03), (.785, .60, -.01)):
        O.pc(mo.fita(ab([(x, .10), (x + b * .4, h * .6), (x + b, h)], 8), .0095), MALAQ2, .006, red=.003)
        O.pc(cv([(x + b - .012, h - .02), (x + b - .011, h + .05), (x + b, h + .075), (x + b + .011, h + .05), (x + b + .012, h - .02)], 4), TERRA, .008, red=.005, mat='pele')
        O.pc(cv([(x, .16), (x + .035, h * .55), (x + .075, h * .72), (x + .045, h * .45), (x + .012, .14)], 5), MALAQ, .007, red=.003, vol=.3)
    # the gazelle that watches, the gazelle that drinks
    O.pc(cv([(.86, .52), (.76, .515), (.700, .50), (.655, .44), (.640, .34), (.66, .20), (.86, .16)], 7), GZ2, .009, red=.009, omb=.04, vol=.5, larg=.024)
    O.pc(cv([(.700, .50), (.655, .44), (.640, .34), (.665, .24), (.690, .34), (.705, .43)], 6), CONCHA, .0105, red=.005, vol=.3)
    O.pc(cv([(.760, .520), (.735, .610), (.690, .650), (.625, .625), (.660, .555), (.672, .470)], 6), GZ2, .010, red=.008, omb=.03, vol=.5, larg=.018); gazela(O.em(.640, .610, .150, .06, True), GZ2, .012)
    # the man on his knees: the fleece that is his own coat, the bare arm
    PL = (CA, CA2, '#6b3520', '#94562f'); [PEDRAS.setdefault(c, 'pele') for c in PL]
    cost = cv([(.360, .545), (.260, .560), (.160, .500), (.085, .390), (.045, .250), (.050, .100), (.10, -.04), (.52, -.04), (.500, .080), (.455, .200), (.455, .330), (.440, .450)], 8)
    pelo(O, cost, [(.225, .550), (.110, .430), (.050, .270), (.045, .100), (.080, -.06)], [(.420, .520), (.460, .400), (.460, .250), (.490, .120), (.530, -.06)], 13, 9, PL, .012, 'onda', cai=.02, risco_cor=OURO_, larg=.008)
    O.modela(bola(.28, .10, .17, .10), .006, .06)
    barra(O, ab([(.075, .215), (.22, .160), (.35, .165), (.462, .215)], 8), .034, 17, (OURO_, CORN, CONCHA), .023)
    # the well: its ring of brick, the round water
    ex, ey, rx, ry = .560, .115, .285, .088; BR = ('#a85a34', '#c07344', '#8f4527')
    tijolos(T, np.vstack([[(ex + cos(a) * rx, ey + sin(a) * ry) for a in np.linspace(pi, 2 * pi, 40)], [(ex + rx, -.05), (ex - rx, -.05)]]), BR, .030, .020, 4)
    O.pc(bola(ex, ey, rx, ry, n=80), '#8f4527', .022, red=.004, mat='corn'); m = 34
    for i in range(m): a0, a1 = 2 * pi * i / m, 2 * pi * (i + 1) / m; O.pc([(ex + cos(a) * q * rx, ey + sin(a) * q * ry) for a, q in ((a0, 1.02), (a1, 1.02), (a1, .84), (a0, .84))], BR[i % 3], .0245, red=.004, fio=.0022, mat='corn')
    agua = bola(ex, ey, rx * .83, ry * .80, n=80); O.pc(agua, TURQ3, .0225, red=0)
    with T.dentro(agua):
        for k, c in enumerate((TURQ_, TURQ2, TURQ_, TURQ2, CONCHA)): q = 1 - .19 * k; O.pc(bola(.500 + .060 * (1 - q), ey - .005, rx * .80 * q, ry * .78 * q, n=60), c, .0230 + .0004 * k, red=.003, omb=.006, fio=.0020)
    # she drinks beside him, unafraid
    O.pc(cv([(.86, .43), (.800, .410), (.735, .350), (.700, .270), (.715, .195), (.790, .185), (.86, .12)], 7), GZ, .026, red=.009, omb=.04, vol=.5, larg=.022)
    O.pc(cv([(.735, .350), (.700, .270), (.715, .195), (.755, .190), (.745, .27)], 5), CONCHA, .028, red=.005, vol=.3); gazela(O.em(.690, .240, .165, .62, True), GZ, .030)
    # his arms: one leans on the rim, the other lifts the water to his mouth
    braco(O, (.200, .440), (.200, .240), (.350, .150), (.070, .054, .050, .036), PE, .025, vol=.5)
    [O.gr(ab([(.285 + .017 * i, .205 - .010 * i), (.292 + .017 * i, .188 - .010 * i)], 2), [.0014, .0004], CA) for i in range(4)]
    mao(O, .362, .146, -.22, .120, 'solta', PE, .028, vira=True)
    fiadas(O, [(.165, .500), (.125, .430), (.140, .330)], [(.300, .520), (.285, .430), (.262, .345)], 5, 5, 'onda', lambda i, j: PL[(i * 2 + j) % 4], .029, .05, risco_cor=OURO_)
    braco(O, (.400, .440), (.445, .280), (.505, .400), (.068, .050, .046, .032), PE, .026, vol=.5); bracelete(O, (.492, .376), 1.10, .038, .013, z=.030); mao(O, .504, .398, 1.12, .125, 'segura', PE, .030, vira=True)
    [O.pc(cv([(x, y + .017), (x + .0065, y), (x, y - .009), (x - .0065, y)], 4), CONCHA if i % 2 else TURQ2, .031, fio=.0016, red=.004) for i, (x, y) in enumerate(((.560, .420), (.578, .385), (.556, .350), (.572, .310), (.560, .262), (.584, .335)))]
    # the head bent to the hand: the hair of a woman, the beard of a beast, the clear eye
    L = T.em(.400, .600, .205, -.42); L.z0 = .016
    perfil(L, PE, nz=.7, ts=.2, bo=.5, iris=TURQ_, sobr=CA, z=.016); barba_perfil(L, CA, .44, 6, 6, .021, cor2=CA2)
    fiadas(L, ab([(.24, .22), (.04, .13), (-.03, -.05), (-.04, -.30), (-.02, -.70)], 6), ab([(.06, .60), (-.34, .52), (-.62, .14), (-.72, -.30), (-.62, -.78)], 6), 10, 5, 'cacho', lambda i, j: PL[(i + j) % 3], .0225, risco_cor=OURO_)
    fiadas(L, ab([(.36, .20), (.26, .42), (.05, .56)], 5), ab([(.12, .10), (.03, .16), (-.12, .24)], 5), 4, 4, 'cacho', lambda i, j: PL[(i + j) % 3], .024, risco_cor=OURO_)
    return pronta(T)


def utnapishtim():
    T = nova_emb(seed=97); O = T.em(0, 0, 1); PE = '#b98d6b'; PEDRAS[PE] = 'pele'; MD = ('#6b4024', '#7d4d2c', '#5a341d', '#8a5a36'); [PEDRAS.setdefault(c, 'pele') for c in MD]
    # the first clear sky over water with no shore
    campo(T, lambda x, y, r: tons('#f0dcae', '#e6c68e')(x, y, r) if hypot(x - .70, (y - .37)) < .17 * r.uniform(.8, 1.2) else tons('#a9bdb4', '#c4cfbe', '#8fa9a6')(x, y, r)
        if y < .66 + r.uniform(-.05, .05) else tons('#6f8f93', '#5a7a83')(x, y, r), .027, ('aro', .70, .37), mat='concha')
    [O.pc(mo.poe(cv([(.055, -.0055), (.17, -.014), (.30, -.003), (.30, .003), (.17, .014), (.055, .0055)], 3), .70, .365, a), OURO_, .005, red=.003, fio=.0018) for a in np.linspace(.12, 2.4, 8)]
    O.pc(bola(.70, .365, .062, n=40), OURO_, .006, red=.008)
    for i, (y, c) in enumerate(((.350, '#3f6f74'), (.315, '#356167'), (.275, '#2b5560'), (.225, '#2f6068'), (.170, '#2b5560'))): PEDRAS[c] = 'faianca'; mar(T, y, .026 + .006 * i, 9 - i, c, .006 + .0012 * i, fase=.3 * i, x0=.40, x1=.88)
    # the ark: a cube of planks and pitch; the near wall, the far wall that goes away
    qx = .575
    for i in range(12): y0, y1 = .02 + i * .078, .02 + (i + 1) * .078; O.pc([(qx, y0), (qx + .085, .19 + (y0 - .19) * .86), (qx + .085, .19 + (y1 - .19) * .86), (qx, y1)], mix(MD[i % 4], '#160c08', .42), .011, red=.004, fio=.0030, mat='pele')
    r = np.random.default_rng(5)
    for i in range(12):
        y0, y1, x = .02 + i * .078, .02 + (i + 1) * .078, -.04 - r.uniform(0, .15)
        while x < qx:
            x2 = min(qx, x + r.uniform(.19, .30)); x2 = qx if qx - x2 < .06 else x2; c = MD[int(r.integers(4))]
            O.pc(caixa(x, y0, x2, y1), c, .012, red=.005, omb=.016, fio=.0034, vol=.15, mat='pele')
            [O.gr(ab([(x + .008, y0 + (y1 - y0) * v), ((x + x2) / 2, y0 + (y1 - y0) * v + r.uniform(-.007, .007)), (x2 - .008, y0 + (y1 - y0) * v)], 4), [.0004, .0013, .0004], alfa=.55)
                for v in (.25, .5, .76)]
            [O.pc(bola(X, y0 + (y1 - y0) * v, .0058, n=9), '#b87333', .0145, fio=.0014, red=.003, mat='ouro') for X in (max(x, 0) + .012, x2 - .012) for v in (.25, .75)]; x = x2
    O.pc(caixa(qx - .022, -.02, qx + .010, .93), '#4a2a18', .0155, red=.006, vol=.4, mat='pele'); [O.pc(caixa(qx - .026, y, qx + .014, y + .020), '#b87333', .018, red=.004, mat='ouro') for y in (.24, .46, .70)]
    # the window: the lamp's light inside, a frame of shell and lapis
    jx0, jx1, jy0, jy1 = .070, .510, .215, .800
    jan = np.vstack([[(jx0, jy0), (jx1, jy0)], mo.curva([(jx1, jy1 - .13), (jx1 - .05, jy1 - .03), ((jx0 + jx1) / 2, jy1), (jx0 + .05, jy1 - .03), (jx0, jy1 - .13)], 9)])
    O.pc((jan - [.29, .5]) * [1.13, 1.10] + [.29, .5], '#4a2a18', .0165, red=.005, mat='pele'); O.pc(jan, CORN3, .0135, red=0)
    with T.dentro(jan): campo(T, lambda x, y, r: (OURO_, '#e8a13f', '#d9812f', '#b85a24', '#8c3a1a')[int(np.clip(hypot(x - .22, y - .66) / .10 + r.uniform(-.4, .4), 0, 4))], .026, ('aro', .22, .66), (jx0, jy0, jx1, jy1), .0140, seed=3, mat='corn')
    cj = np.vstack([jan, jan[:1]]); barra(O, ((cj - [.29, .5]) * [1.065, 1.05] + [.29, .5])[1:-1], .026, 44, (CONCHA, LAPIS3, CONCHA, CORN), .0190, 'losango', borda='#b87333')
    # the old man: a cloak of plain wool, the beard that saw the world before
    rob = cv([(.235, .500), (.170, .480), (.115, .420), (.090, .310), (.085, .19), (.480, .19), (.470, .310), (.440, .420), (.385, .480), (.33, .505)], 7)
    pano(O, rob, '#4d7378', .0175, [[(.20, .42), (.175, .30), (.17, .20)], [(.38, .42), (.40, .30), (.40, .20)]], larg=.024, mat='faianca')
    man = cv([(.255, .515), (.180, .490), (.110, .425), (.080, .310), (.078, .19), (.200, .19), (.225, .30), (.262, .42)], 7)
    pano(O, man, CONCHA2, .0205, [[(.19, .46), (.135, .34), (.12, .20)], [(.225, .44), (.185, .32), (.17, .20)]], larg=.018)
    franja(O, ab([(.270, .480), (.252, .40), (.216, .30), (.192, .20)], 7), .030, 17, OURO_, .020, .85, -.35)
    L = T.em(.290, .625, .215); L.z0 = .010; R = Rosto(L, .42, .06, .97, 1.0); R.cabelo(CONCHA, .55, 5, 3, .15, .016, '#8d8371'); R.pele(PE, .021, (.18, -.70))
    R.feicoes(TURQ_, CONCHA, nariz=1.15, idade=1., sorri=.45, olha=.45, baixa=-.1); R.barba(CONCHA, .88, 10, 8, .025, 'onda', '#8d8371', .92, NACAR)
    cap = R.anel(.24, .06)
    L.pc(np.vstack([cap, mo.curva([cap[-1], (cap[-1][0] + .02, .42), (R.anel(.4)[:, 0].mean(), .60), (cap[0][0] - .02, .42), cap[0]], 8)]), '#4d7378', .034, red=.007, omb=.025, vol=.45, larg=.012,
        mat='faianca')
    barra(L, R.anel(.265, .07), .13, 11, (OURO_, CORN, CONCHA), .036)
    # the sill, the raven that will not come back, brooding on it
    O.pc(caixa(.030, .175, .550, .222), '#8a5a36', .024, red=.007, omb=.02, vol=.4, mat='pele'); barra(O, [(.036, .186), (.544, .186)], .020, 30, ('#b87333', LAPIS3, CONCHA), .0265)
    V = O.em(.118, .222, .185, 0, True); COR = '#1b2138'; PEDRAS[COR] = 'ebano'; [V.pc(mo.fita(ab([(x, .16), (x + .01, .0)], 3), .045), EBANO, .027, fio=.0016) for x in (.0, .12)]
    V.pc(cv([(-.30, .30), (-.66, .02), (-.74, -.10), (-.60, -.08), (-.30, .10)], 5), COR, .026, red=.005)
    V.pc(cv([(.30, .84), (.20, .95), (.04, .94), (-.06, .80), (-.16, .62), (-.34, .34), (-.28, .16), (-.06, .08), (.18, .14), (.33, .36), (.32, .58), (.27, .68)], 6), COR, .028, red=.009, omb=.03,
        vol=.45, larg=.014)
    V.pc(cv([(.26, .885), (.42, .87), (.58, .765), (.40, .755), (.28, .78)], 5), EBANO, .030, red=.005); V.gr(ab([(.29, .82), (.42, .815), (.55, .77)], 5), .0016, OURO_)
    [V.pc(cv([(.10 - .07 * i, .66 - .05 * i), (.02 - .10 * i, .42 - .08 * i), (-.22 - .13 * i, .10 - .06 * i), (-.10 - .10 * i, .36 - .03 * i)], 5), (LAPIS2, COR, LAPIS)[i % 3], .031 + .0006 * i,
        red=.004, fio=.0018) for i in range(4)]
    V.pc(bola(.175, .855, .042, n=14), OURO_, .031, fio=.0014, red=.002); V.pc(bola(.185, .855, .024, n=10), BETUME, .032, fio=0)
    # his hands: they have just opened
    MG = CONCHA2; braco(O, (.395, .440), (.480, .300), (.560, .425), (.046, .036, .033, .023), PE, .028)
    O.pc(cv([(.350, .490), (.400, .482), (.452, .420), (.496, .350), (.500, .295), (.460, .268), (.410, .30), (.372, .39)], 7), '#4d7378', .030, red=.008, omb=.03, vol=.45, larg=.018, mat='faianca')
    barra(O, ab([(.478, .262), (.512, .300), (.506, .350)], 5), .022, 6, (OURO_, CORN), .033); mao(O, .560, .425, 1.02, .125, 'aberta', PE, .032, vira=True)
    braco(O, (.170, .420), (.235, .290), (.385, .330), (.046, .036, .033, .023), PE, .029)
    O.pc(cv([(.130, .455), (.180, .450), (.225, .385), (.290, .345), (.292, .285), (.230, .245), (.160, .275), (.125, .36)], 7), MG, .031, red=.008, omb=.03, vol=.45, larg=.018)
    barra(O, ab([(.302, .350), (.306, .282)], 4), .022, 5, (OURO_, CORN), .034); mao(O, .386, .331, .35, .118, 'aberta', PE, .035, vira=True)
    # the dove goes; the swallow is already far
    ave(O.em(.655, .610, .215, .30), CONCHA, (CONCHA, NACAR), None, CORN2, z=.034, baixo=NACAR); ave(O.em(.742, .510, .090, -.10), LAPIS2, (LAPIS, LAPIS2), LAPIS2, CORN, z=.012, levanta=1.0, baixo=CORN2, garfo=True)
    for i, (y, c) in enumerate(((.115, '#2f6068'), (.065, '#26525c'), (.012, '#1d434e'))): PEDRAS[c] = 'faianca'; mar(T, y, .040 + .006 * i, 7 - i, c, .026 + .002 * i, fase=.4 * i)
    return pronta(T)


def folha_v(L, cor=MALAQ, z=.014):
    """A leaf of the vine, 1 wide, hanging from its stalk at (0, 0)."""
    P = [(0, 0), (.16, .10), (.36, .08), (.34, -.08), (.50, -.20), (.36, -.34), (.30, -.36), (.26, -.58), (.10, -.60), (0, -.84), (-.10, -.60), (-.26, -.58), (-.30, -.36), (-.36, -.34), (-.50, -.20), (-.34, -.08), (-.36, .08), (-.16, .10)]
    L.pc(cv(P, 4), cor, z, red=.004, omb=.012, vol=.3, larg=.008); [L.gr(ab([(0, -.02), (x * .5, y * .5), (x * .86, y * .86)], 4), [.0018, .0005], alfa=.8) for x, y in ((0, -.80), (.42, -.26), (-.42, -.26), (.22, -.54), (-.22, -.54))]


def uvas(L, cor=(CORN, CORN2), z=.016, n=5):
    """A bunch of jewels, 1 high, hanging from (0, 0)."""
    r = np.random.default_rng(int(abs(L.k) * 1e5) % 997)
    for i in range(n + 1):
        m = [2, 4, 4, 3, 2, 1, 1][min(6, i)] if n >= 5 else max(1, 4 - i)
        for j in range(m):
            x, y = (j - (m - 1) / 2) * .205 + r.uniform(-.02, .02), -.10 - i * .155 + r.uniform(-.02, .02)
            L.pc(bola(x, y, .108, n=18), cor[int(r.integers(len(cor)))], z + .0006 * i, red=.007, omb=.014, fio=.0021)
            L.mancha(bola(x - .035, y + .040, .022, .015, n=8), '#ffffff', alfa=.75)


def siduri():
    T = nova_emb(seed=101); O = T.em(0, 0, 1); PE = '#cf9468'; PEDRAS[PE] = 'pele'; VEU = '#e6b3a0'; PEDRAS[VEU] = 'concha'; VI = '#7c1f33'; PEDRAS[VI] = 'corn'; sx, sy = .655, .455
    # the evening at the edge of the world
    CE = ('#fbe2a8', '#f4b97c', '#ea8f6c', '#d06870', '#a84a68', '#7c3a62'); [PEDRAS.setdefault(c, 'concha') for c in CE]
    campo(T, lambda x, y, r: CE[int(np.clip(hypot(x - sx, y - sy) / .085 + r.uniform(-.45, .45) - .5, 0, 5))], .027, ('aro', sx, sy), mat='concha'); O.pc(bola(sx, sy, .066, n=44), OURO_, .005, red=.008)
    for i, (y, c) in enumerate(((.420, '#b0566a'), (.385, '#934663'), (.340, '#74395c'), (.285, '#572f54'), (.225, '#4b2a50'), (.160, '#572f54'), (.090, '#4b2a50'), (.015, '#3f2346'))):
        PEDRAS[c] = 'faianca'; mar(T, y, .024 + .005 * i, 11 - i, c, .006 + .001 * i, espuma=('#fbe2a8', '#f4c9a0', '#eab0a0', '#d89aa0')[min(3, i)], fase=.35 * i)
    [O.pc(cv([(sx - w, y), (sx, y + .006), (sx + w, y), (sx, y - .006)], 4), OURO_, .0125, fio=.0014, red=.003) for w, y in ((.050, .408), (.062, .376), (.040, .345), (.055, .305), (.030, .268))]
    # the tavern: brick, the door with the lamp inside
    BR = ('#b4694a', '#c98260', '#9a5140', '#d29470'); tijolos(T, [(-.03, -.03), (.400, -.03), (.400, .93), (-.03, .93)], BR, .036, .0125, 6)
    porta = np.vstack([[(.035, -.03), (.330, -.03)], mo.curva([(.330, .55), (.310, .655), (.1825, .715), (.055, .655), (.035, .55)], 9)])
    O.pc((porta - [.1825, .3]) * [1.17, 1.075] + [.1825, .3], CONCHA2, .0145, red=.004)
    q = ((porta - [.1825, .3]) * [1.085, 1.038] + [.1825, .3]); barra(O, q[1:], .024, 46, (LAPIS3, CONCHA, CORN), .0165, 'losango'); O.pc(porta, CORN3, .010, red=0)
    with T.dentro(porta):
        campo(T, lambda x, y, r: (OURO_, '#e59a3e', '#c96a2c', '#96401f', '#5c2416')[int(np.clip(hypot(x - .10, y - .52) / .085 + r.uniform(-.4, .4), 0, 4))], .026, ('aro', .10, .52),
            (.035, -.03, .330, .72), .0112, seed=3, mat='corn')
    O.pc(cv([(.062, .500), (.100, .488), (.138, .500), (.128, .478), (.100, .470), (.072, .478)], 4), CONCHA, .014, red=.004); O.pc(cv([(.100, .500), (.086, .525), (.100, .570), (.114, .525)], 5), OURO_, .015, red=.005)
    # her robe: wine cloth sewn with gold, the shawl that falls from the veil
    rob = cv([(.370, .500), (.300, .470), (.262, .400), (.250, .280), (.225, .12), (.205, -.04), (.700, -.04), (.672, .12), (.640, .280), (.625, .400), (.585, .470), (.515, .500)], 8)
    pano(O, rob, VI, .018, [[(.36, .24), (.345, .12), (.33, -.03)], [(.53, .25), (.555, .12), (.57, -.03)], [(.45, .20), (.45, .08), (.45, -.03)]], larg=.03)
    rosetas(O, rob, (.20, -.02, .70, .48), .052, .044, .0062, OURO_, VEU, .0225); [O.modela(bola(x, .372, .044), .0065, .026) for x in (.395, .492)]
    barra(O, ab([(.268, .272), (.445, .240), (.622, .272)], 8), .040, 19, (OURO_, TURQ_, CONCHA), .0245)
    L = T.em(.440, .620, .205); L.z0 = .010
    L.pc(cv([(-.02, .70), (-.32, .64), (-.52, .38), (-.58, .02), (-.62, -.34), (-.84, -.72), (-.92, -1.20), (-.62, -1.10), (-.40, -.78), (0, -.66), (.44, -.78), (.66, -1.10), (.94, -1.16),
        (.86, -.70), (.64, -.34), (.58, .02), (.50, .38), (.30, .64)], 8), VEU, .012, red=.009, omb=.035, vol=.45, larg=.020)
    for q in ([(-.42, .30), (-.50, -.10), (-.60, -.50), (-.78, -1.0)], [(-.36, -.10), (-.42, -.45), (-.56, -.90)], [(.44, .30), (.50, -.10), (.60, -.50), (.78, -1.0)],
        [(.40, -.10), (.44, -.45), (.58, -.90)]):
        L.gr(ab(q, 7), [.0005, .0020, .0018, .0004])
    R = Rosto(L, .34, .03, 1.0, .92); R.cabelo(CA_S, .34, 3, 3, .10, .017, OURO_); R.pele(PE, .021, (.17, -.66)); R.feicoes(MALAQ, CA_S, CORN, 1.1, fem=True, sorri=1.25, olha=-.2, idade=.22, corado=CORN2)
    # the veil over the brow, its band of gold leaves
    a = R.anel(.30, .05); topo = mo.curva([a[-1], (a[-1][0] + .05, .46), (.14, .70), (-.18, .70), (a[0][0] - .06, .46), a[0]], 9)
    L.pc(np.vstack([a, topo]), VEU, .033, red=.008, omb=.03, vol=.45, larg=.016)
    [L.gr(ab(q, 6), [.0004, .0018, .0004]) for q in ([(-.26, .36), (-.16, .56), (.0, .66)], [(.0, .34), (.02, .52), (.03, .67)], [(.30, .36), (.24, .54), (.10, .66)])]
    b = R.anel(.275, .055); barra(L, b, .075, 13, (OURO_, CORN, TURQ_), .035); f = ao_longo(b)
    [L.pc(mo.poe(cv([(0, 0), (.035, -.055), (0, -.13), (-.035, -.055)], 4), *(f((i + .5) / 9) + [0, -.045])), OURO_, .036, fio=.0015, red=.003) for i in range(9)]
    [contas(O, ab([(.368 - .012 * i, .492 - .006 * i), (.446, .458 - .020 * i), (.524 + .012 * i, .492 - .006 * i)], 8), .0072, 17, c, .031) for i, c in enumerate(((OURO_, TURQ_), (CORN2, OURO_), (LAPIS3, CONCHA)))]
    # the big jar between them and her: beer, two long straws
    J = O.em(.180, .020, .330); JA = '#c79a62'; PEDRAS[JA] = 'corn'
    J.pc(cv([(-.16, .78), (-.20, .70), (-.36, .58), (-.44, .38), (-.36, .14), (-.18, -.02), (.18, -.02), (.36, .14), (.44, .38), (.36, .58), (.20, .70), (.16, .78)], 7), JA, .030, red=.012, omb=.05,
        vol=.5, larg=.03)
    [barra(J, ab([(-w, y + .04), (0, y - .02), (w, y + .04)], 7), h, n, c, .0335, fo) for w, y, h, n, c,
        fo in ((.40, .47, .085, 15, (LAPIS3, CONCHA, CORN), 'losango'), (.375, .22, .060, 17, (CORN, CONCHA), 'ret'))]
    [J.pc(mo.poe(cv([(0, .06), (.030, 0), (0, -.06), (-.030, 0)], 4), x, .345 + .06 * x * x), TURQ_ if i % 2 else CORN, .0340, fio=.0018) for i, x in enumerate(np.linspace(-.34, .34, 9))]
    J.pc(bola(0, .785, .215, .062, n=40), OURO_, .034, red=.005); J.pc(bola(0, .790, .175, .043, n=36), '#e9c46a', .0345, red=.002, mat='concha')
    [J.pc(bola(x, y, s, n=10), CONCHA, .036, fio=.0014, red=.004) for x, y, s in ((-.11, .790, .030), (-.05, .808, .026), (.01, .782, .034), (.075, .802, .028), (.12, .785, .024), (-.02, .765, .022))]
    for P in ([(-.02, .79), (-.16, 1.10), (-.36, 1.38)], [(.05, .79), (.12, 1.05), (.10, 1.30)]): P = ab(P, 9); J.pc(mo.fita(P, .034), MALAQ2, .037, red=.004); [J.pc(mo.fita(P[i:i + 2], .042), OURO_, .038, fio=.0012) for i in range(2, len(P) - 1, 4)]
    # her hands: one on the jar, the other holds out the cup
    braco(O, (.310, .430), (.245, .300), (.300, .245), (.044, .034, .031, .021), PE, .035)
    O.pc(cv([(.362, .478), (.310, .468), (.262, .400), (.222, .320), (.222, .272), (.272, .262), (.318, .33), (.362, .41)], 7), VI, .037, red=.008, omb=.03, vol=.45, larg=.018)
    barra(O, ab([(.218, .262), (.278, .252), (.300, .300)], 5), .022, 6, (OURO_, CONCHA), .040); mao(O, .292, .240, -2.75, .110, 'aberta', PE, .039, vira=False)
    TA = O.em(.672, .335, .135); TA.pc(cv([(-.46, .30), (-.42, .02), (-.22, -.20), (.22, -.20), (.42, .02), (.46, .30)], 6), OURO_, .036, red=.010, omb=.03, vol=.3)
    TA.pc(bola(0, .30, .46, .10, n=36), OURO_, .037, red=.004); TA.pc(bola(0, .305, .38, .065, n=30), '#e9c46a', .038, red=.002, mat='concha')
    [TA.pc(bola(x, .31, .055, n=9), CONCHA, .039, fio=.0012) for x in (-.2, -.06, .09, .22)]; barra(TA, ab([(-.43, .10), (0, .02), (.43, .10)], 6), .12, 9, (CORN, LAPIS3), .038)
    braco(O, (.575, .430), (.590, .260), (.660, .285), (.044, .034, .031, .022), PE, .034)
    O.pc(cv([(.525, .478), (.580, .468), (.622, .400), (.632, .310), (.612, .250), (.572, .240), (.545, .32), (.525, .41)], 7), VI, .035, red=.008, omb=.03, vol=.45, larg=.018)
    barra(O, ab([(.565, .232), (.618, .244), (.640, .305)], 5), .022, 6, (OURO_, CONCHA), .038); mao(O, .655, .285, .45, .105, 'segura', PE, .040, vira=False)
    # the vine of precious stones, over the door and down the side of the sea
    P = ab([(-.02, .745), (.12, .800), (.30, .850), (.50, .800), (.66, .845), (.765, .745), (.735, .60), (.770, .50)], 10); O.pc(mo.fita(P, lambda u: .016 * (1 - .55 * u) + .003), OURO_, .034, red=.005)
    for i, (k, g, s, c) in enumerate(((5, .3, .120, MALAQ), (13, -.2, .115, LAPIS3), (21, .35, .125, MALAQ2), (30, -.3, .115, MALAQ), (38, .25, .125, LAPIS3), (47, -.4, .120, MALAQ2),
        (54, -.9, .110, MALAQ), (62, .6, .100, LAPIS3))):
        k = min(k, len(P) - 1); folha_v(O.em(*(P[k] + [0, .012]), s, g), c, .036 + .0004 * i)
    for k, s, c in ((9, .120, (CORN, CORN2)), (17, .110, (LAPIS, LAPIS3)), (34, .100, (TURQ_, TURQ2)), (43, .130, (CORN, CORN2)), (52, .120, (LAPIS, LAPIS3)), (59, .115, (CORN2, CORN))): uvas(O.em(*P[min(k, len(P) - 1)], s), c, .039)
    return pronta(T)


CA_S = '#4a2618'; PEDRAS[CA_S] = 'pele'


FAZ = dict(gilgamesh=gilgamesh, inanna=inanna, enki=enki, marduk=marduk, shamash=shamash, ereshkigal=ereshkigal, nanna=nanna, enkidu=enkidu, utnapishtim=utnapishtim, siduri=siduri)
if __name__ == '__main__': banca('classico', FAZ)
