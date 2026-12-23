# classico: the heroes of the first cities — «o salão do grifo» (planos/vitrine.md §9): the red column that narrows downward under its black
# cushion, the pillar's foot of clay cones, the throne of alabaster whose back is a wavy leaf, the couched griffins, the rock frame of
# the grotto. An invented bronze age of spirals, lilies and griffins. The workshop: arte/nobre/LEIA.md.
#   NOBRE_RASCUNHO=/tmp/x VENV/bin/python arte/nobre/povos/classico.py coluna [trono fera] [ver] [tinta]
#   … classico.py pacote | mais          writes js/nobre-classico.js from what the draft folder has; only its list of the other files
#   TAM=1024 … a draft: every set at that side
import math, os, sys, time
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(AQUI), AQUI]
import forma as f, tinta as t
from atelie import Atelie
from cores import CLASSICO as K
from scipy import ndimage as nd
from forma import Peca, TAU, le_img, mat, nrm, passo, risco, rot_x, rot_y, rot_z, v3, u, tira

A = Atelie('classico', herois=('trono',), Q=dict(trono=dict(a=38, n=24, o=36), coluna=dict(a=40, n=50, o=30), fera=dict(a=32, n=18, o=30)), relevo=dict(trono=.7, coluna=.75, fera=.9))
feito, assado, guarda = A.feito, A.assado, A.guarda
q_ = math.pi / 2; TAM = int(os.environ.get('TAM', 0)); F32 = np.float32
E = lambda c, r, k=0.0, R=None: u(f.Ellipsoid(v3(*c), r, R), k)
TB = lambda p, r, k=0.0, **q: u(f.Tubo(p, r, **q), k)


# ------------------------------ the drawings of this people ------------------------------
def espirais(h=256, P=1.0, R=.36, voltas=1.22, fio=.036, r0=.110):
    """The running spiral, one repeat P wide by 1 high: every coil two threads wound into one eye, one come over from the coil before, one that goes under
    to the next. → (its height 0..1, the eyes, a leaf in the corners the links leave), first row the top."""
    w = int(h * P); x, y = f._xy(w, h, P); y = y - .5; s = np.linspace(0, 1, 150); th = q_ + (1 - s) * voltas * TAU; r = r0 + (R - r0) * s ** .92; b = np.stack([r * np.cos(th), r * np.sin(th)], 1)
    q = np.linspace(0, 1, 60)[1:-1, None]; a0, a1, a2, a3 = np.array([0, R]), np.array([P * .60, R]), np.array([P * .40, -R]), np.array([P, -R]); li = (1 - q) ** 3 * a0 + 3 * (1 - q) ** 2 * q * a1 + 3 * (1 - q) * q * q * a2 + q ** 3 * a3
    L = np.concatenate([b, li, [P, 0] - b[::-1]]); H = np.zeros((h, w)); ol = np.zeros((h, w)); fo = np.zeros((h, w))
    for k in (-2, -1, 0, 1): H = np.maximum(H, risco(x - (k + .5) * P, y, L, fio))
    for k in (-1, 0, 1):
        d = np.hypot(x - (k + .5) * P, y); ol = np.maximum(ol, np.sqrt(np.clip(1 - (d / (r0 * .80)) ** 2, 0, 1)))
        for sg in (1, -1):
            d, tt, b_ = f._petala(x, y * sg, (k + (.5 if sg > 0 else .5)) * P + sg * P * .5 - sg * P * .13, .47, math.pi + sg * .55, .30, .13, .4); fo = np.maximum(fo, f.domo(d, .035) * (1 - .5 * np.exp(-(b_ / .014) ** 2)))
    return H.astype(F32), ol.astype(F32), (fo * (H < .02)).astype(F32)


def rosa(n=256, k=12):
    """This people's rosette: k round petals, each hollowed, about a button in a ring; 1 across. → (height, how far from its middle 0..1)."""
    x, y = f._xy(n, n, 1.0); x, y = x - .5, y - .5; r = np.hypot(x, y); a = np.arctan2(x, y); q = ((a * k / TAU) % 1 - .5) * 2; R = .49 - .115 * np.abs(q) ** 2.6; d = R - r; pet = f.domo(d, .05) * (.50 + .42 * passo(.15, .46, r)) - .30 * np.exp(-((np.abs(q) - 1) * r * 5.0 / .10) ** 2) * (r > .17) - .20 * np.exp(-((q * r * 6) / .30) ** 2) * passo(.2, .3, r) * passo(.45, .38, r)
    H = np.where(d > 0, np.maximum(pet, .05), 0); H = np.where(r < .185, .30 + .32 * np.sqrt(np.clip(1 - ((r - .15) / .035) ** 2, 0, 1)), H); return np.where(r < .115, .30 + .65 * np.sqrt(np.clip(1 - (r / .115) ** 2, 0, 1)), H).astype(F32), r


def cordel(U, v, passo_, n=1.0):
    """A rope's strands over a round moulding: u along it, v across 0..1."""
    return .5 + .5 * np.cos((U / passo_ - v * n) * TAU)


# ------------------------------ the column ------------------------------
R0, R1, HF = .360, .450, 6.9; FU = .23; NC = 14; BEIRA = .008  # (the shaft's radius at its foot and at its head, the height it is drawn at; its strip in the picture; the coils round a band; how far from the strip's edge the shaft reads: beyond it, from afar, the gilding of the next piece ran down the shaft as a thread)
def raio(y): return R0 + (R1 - R0) * np.clip(np.asarray(y, float) / HF, 0, 1) ** 1.15
LINHAS = (0, 1.4, 3.2, 5.2, 6.9)
LADOS = 44  # (the shaft's sides: at 28 its edge read as a prism against the plaster)


def fuste_leve(rows, seg):
    aa = np.linspace(-q_, q_, seg + 1); X, Y = np.meshgrid(aa, np.asarray(rows, float), indexing='ij'); r = raio(Y); m = f.grade(np.stack([r * np.sin(X), Y, r * np.cos(X)], -1), uv=np.stack([(X + q_) * .4, Y], -1)); m.N = nrm(np.stack([np.sin(X), 0 * X - .013, np.cos(X)], -1)).reshape(-1, 3); return m


def enxo(X, Y):
    """The trunk dressed by the adze: long shallow scallops, no two alike, that only the light along the shaft tells. Metres."""
    rs = np.random.default_rng(5); nx = 11; tb = rs.random((64, 24)); d = 0
    c = X / math.pi * nx; i = np.floor(c); fx = c - i - .5; fa = tb[((i % nx) * 5 % 64).astype(int), 0]; yy = Y / .46 + fa * 3 + .35 * np.sin(Y * 1.7 + fa * 9); j = np.floor(yy); fy = yy - j - .5; pr = tb[((i % nx) * 5 % 64).astype(int), (j % 23).astype(int) + 1]; return -(.0036 + .0030 * pr) * (1 - (2 * fx) ** 2) * (1 - .55 * (2 * fy) ** 4) + .0006


def _disco():
    """The foot: a round of streaked stone, its edge a full cushion, half of it."""
    P, C = f.perfil(('p', .520, 0), ('p', .545, .012), ('r', .548, .150, .16, 5), ('r', .500, .196, .28, 4), ('p', .378, .206), h=.0014); return Peca('disco', f.torno(P, 700, lambda U, V, a, y: .0009 * np.sin(a * 23 + np.sin(y * 60)) * np.sin(a * 7 + y * 40), (-q_ - .03, q_ + .03)), f.torno_leve(C, 22, (-q_, q_), quina=50), f.giros(2), id=1, gaiola=.008, modelo='base', peso=.62)


def _colarinho(r0, y0, y1, r1, ESP, nome='colar', mod='base'):
    """The collar the shaft stands in: a black round, the running spiral between two ropes of gold."""
    s = TAU / 7; h = y1 - y0; P, C = f.perfil(('p', r0 + .020, y0 - .004), ('r', r0 + .018, y0 + .040, .50, 5), ('p', r0 + .006, y0 + .043), ('p', r0 + .006, y0 + .050), ('r', r0 + .006, y0 + .074, .50, 3), ('p', r0 + .004, y0 + .077), ('p', r0 + .004, y1 - .034), ('p', r0 + .006, y1 - .031), ('r', r0 + .006, y1 - .007, .50, 3), ('p', r0 + .004, y1 - .005), ('p', r1, y1), h=.0008); H, ol, fo = ESP; a0, a1 = y0 + .077, y1 - .034
    def rl(U, V, an, y):
        k = (y > a0) & (y < a1); v = np.clip((y - a0) / (a1 - a0), 0, 1); ua = an * r0; g = lambda I: le_img(I, an / TAU * NC, v, 1.0, 1.0) * k; e, o, p = g(H), g(ol), g(fo); d = .0075 * e + .0085 * o + .0045 * p; c1 = (y > y0 + .0495) & (y < y0 + .0745); c2 = (y > y1 - .0312) & (y < y1 - .0068); q = np.where(c1, (y - y0 - .05) / .024, (y - y1 + .031) / .024); d = np.where(c1 | c2, .0040 * (cordel(ua, q, .021, .9) ** .6 - 1), d)
        return d, dict(ouro=np.maximum.reduce([(c1 | c2) * 1.0, passo(.10, .22, e), passo(.02, .06, o)]), azul=k * 1.0, preto=(y < y0 + .0435) * 1.0, creme=passo(.05, .15, p))
    return Peca(nome, f.torno(P, 520, rl, (-s / 2 - .03, s / 2 + .03)), f.torno_leve(C, 6, (-s / 2, s / 2)), f.giros(7), id=2, gaiola=.014, modelo=mod)


def folhas_pend(n=256):
    """Hanging leaves, one repeat (1 × 1.7): a broad pointed leaf in its rim, a thin one behind in the gap. → (height, the leaf's heart)."""
    h = int(n * 1.7); x, y = f._xy(n, h, 1.0); y = y * 1.7; H = np.zeros((h, n)); m = np.zeros((h, n))
    for ox in (0, 1): d, tt, b = f._petala(x, y, ox, 1.72, math.pi, 1.58, .50, .5); H = np.where(d > 0, .30 * f.domo(d, .10), H)
    d, tt, b = f._petala(x, y, .5, 1.74, math.pi, 1.68, .90, .42); q = f.domo(d, .07); alma = passo(.085, .115, d); k = .62 + .38 * q - .30 * alma + .26 * np.exp(-(b / .045) ** 2) * alma; H = np.where(d > 0, k, H); m = np.where(d > 0, alma * (1 - passo(.55, .75, np.exp(-(b / .045) ** 2))), m); return H.astype(F32), m.astype(F32)


def mitra(Q, n, relevo=None, voltas=None):
    """A square moulding's side with its share of what lies under and over it, mitred: Q [(half the side, y)]; relevo(x, s, r, y) → metres out, masks."""
    Q = np.asarray(Q, float); l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); x = np.linspace(-1, 1, n); X = x[:, None] * Q[None, :, 0]; S = np.broadcast_to(l, X.shape); Y = np.broadcast_to(Q[:, 1], X.shape); Z = np.broadcast_to(Q[:, 0], X.shape); A_ = {}
    if relevo is not None: tg = nrm(np.gradient(Q, axis=0)); d, A_ = relevo(X, S, Z, Y); d = d * passo(1.0, .985, np.abs(x))[:, None]; Y = Y - tg[:, 0] * d; Z = Z + tg[:, 1] * d
    return f.grade(np.stack([X, Y, Z], -1), uv=np.stack([X, S], -1), A={k: np.broadcast_to(v, X.shape).ravel() for k, v in A_.items()})


HC, HB = 1.03, .54
def _capitel(ESP):
    """The neck of hanging leaves, the golden rope, the black cushion with its spirals carved in black, the blue abacus of rosettes."""
    s = TAU / 7; P, C = f.perfil(('p', R1 + .002, 0), ('p', R1 + .006, .004), ('r', R1 + .006, .040, .50, 4), ('p', R1 + .003, .044), ('p', R1 + .012, .255), ('p', R1 + .024, .262), ('r', R1 + .034, .345, .48, 6), ('p', R1 + .012, .349), ('c', R1 + .044, .400, .35, 3), ('r', .580, .800, .40, 9), ('p', .560, .802), h=.0012); H, ol, fo = ESP; FO, FM = folhas_pend(); yc0, yc1 = .400, .800
    def rl(U, V, an, y):
        k = (y > .0445) & (y < .2545); q = an / TAU * 42; e = le_img(FO, q, np.clip((y - .0445) / .21, 0, 1), 1.0, 1.0) * k; m = le_img(FM, q, np.clip((y - .0445) / .21, 0, 1), 1.0, 1.0) * k; d = e * .0105; c1 = (y > .0035) & (y < .0405); c2 = (y > .2625) & (y < .3445); d = np.where(c1, .0055 * (cordel(an * R1, (y - .004) / .036, .032, 0) ** .5 - 1), d); d = np.where(c2, .0085 * (cordel(an * .49, (y - .262) / .083, .054, 1.15) ** .6 - 1), d)
        # (the cushion's band: the lower half of its round, what is seen from the floor)
        kc = y > yc0 + .001; lat = np.clip((y - yc0) / (yc1 - yc0), 0, 1); th = np.arccos(1 - 2 * lat) / math.pi; v = (th - .17) / .40; b = kc & (v > 0) & (v < 1); g = lambda I: le_img(I, an / TAU * NC, np.clip(v, 0, 1), 1.0, 1.0) * b; e2, o2, p2 = g(H), g(ol), g(fo); fil = kc * (np.exp(-((v + .045) / .018) ** 2) + np.exp(-((v - 1.045) / .018) ** 2)); d = d + .012 * e2 + .014 * o2 + .006 * p2 + .006 * fil
        return d, dict(ouro=np.maximum.reduce([(c1 | c2) * 1.0, passo(.03, .07, o2), passo(.60, .74, e) * (1 - passo(.02, .08, m)), passo(.45, .6, fil)]), azul=np.maximum(m, k * (e < .02) * 0), preto=np.maximum(kc * 1.0, (y > .3485) * 1.0), creme=passo(.03, .10, e) * (e < .45) * k, polido=kc * 1.0)
    p = [Peca('sino', f.torno(P, 640, rl, (-s / 2 - .03, s / 2 + .03)), f.torno_leve(C, 6, (-s / 2, s / 2)), f.giros(7), id=2, gaiola=.020, modelo='capitel')]
    ha = .645; ya, yb = .802, HC; ro, rr = rosa(); Q = [(.385, ya), (ha - .030, ya), (ha - .030, ya + .020), (ha - .012, ya + .024), (ha, ya + .036), (ha, yb - .030), (ha - .003, yb - .004), (ha - .010, yb)]; Qd = np.concatenate([f.reparte(Q[a:a + 2], n)[1 if a else 0:] for a, n in ((0, 200), (1, 20), (2, 20), (3, 16), (4, 170), (5, 26), (6, 8))])
    def ra(X, S, Z, Y):
        la = (Y > ya + .050) & (Y < yb - .036); v = (Y - (ya + .053)) / (yb - .039 - ya - .053); hv = yb - .039 - ya - .053; c = X / .1595; cx = (c + .5) % 1 - .5; ok = la & (np.abs(c) < 4.0); xr = cx * .1595 / hv; rs = le_img(ro, xr + .5, np.clip(v, 0, 1), 1.0, 1.0, False) * ok * (np.abs(xr) < .5); rd = np.hypot(xr, v - .5) * ok + (1 - ok) * 9; fi = ((Y > ya + .0345) & (Y < ya + .050) | (Y > yb - .0345)) & (Z > ha - .012); de = rs * .013
        so = (Y < ya + .001) & (Z < ha - .034); ax = np.abs(X); co = ha - .040; e = np.zeros_like(X); al = np.zeros_like(X)  # (under it, a lily to each corner, half on each side of the mitre)
        for an, L, w_ in ((0, .215, .085), (.52, .165, .070), (-.52, .165, .070)):
            ux, uz = (ax + Z) / math.sqrt(2) - (co * math.sqrt(2) - .235), (ax - Z) / math.sqrt(2); d_, tt, b = f._petala(uz, ux, 0, 0, an, L, w_, .55); q = f.domo(d_, .016) * (.7 + .3 * tt) - .4 * np.exp(-(b / .005) ** 2) * (d_ > .004); e = np.where(so & (d_ > 0), np.maximum(e, q), e)
        bs = so & (np.abs(Z - (ha - .046)) < .006); de = de + e * .010 + .004 * bs
        return de, dict(ouro=np.maximum.reduce([fi * 1.0, passo(.12, .2, e), bs * 1.0, ((rd < .19) | ((rd > .40) & (rs > .03))) * (rs > .02) * 1.0]), creme=(rs > .04) * 1.0, azul=1 + 0 * X, preto=0 * X)
    lv = [(.385, ya), (ha - .030, ya), (ha - .030, ya + .020), (ha, ya + .036), (ha, yb - .030), (ha - .010, yb)]; p.append(Peca('abaco', mitra(Qd, 1150, ra), f.fecha_normais(mitra(lv, 2), 34), f.giros(4), id=2, gaiola=.016, modelo='capitel')); return p


# ------------------------------ the foot of cones ------------------------------
RP, YP0, YP1, HP = .470, .262, 2.300, 2.62; NCO = 108; DC = TAU * RP / NCO; LC = DC * .866
def cones(an, y):
    """The mosaic of clay cones pressed in wet plaster, their heads painted: zigzags, lozenges, plain rows between. → (metres, colour of each: 0 cream 1 black 2 red 3 ochre −1 plaster)."""
    rs = np.random.default_rng(11); J = rs.random((NCO // 3, 128, 6)); c = an / TAU * NCO; l = (y - YP0) / LC; best = np.full(an.shape, 9.0); cor = np.full(an.shape, -1, np.int8); alt = np.zeros(an.shape)
    j0 = np.floor(l); NL = int((YP1 - YP0) / LC)
    def tom(i, j):  # (in rows of the hexagonal net: i already shifted by half on the odd ones; a period of 18 cones)
        x = (i + .5 * (j % 2)) % 18; tri = lambda p: np.abs((x / 18 * p + .5) % 1 - .5) * 2; k = np.zeros(x.shape, np.int8)
        z1 = np.floor((j - 4 - tri(1) * 9) / 3.0) % 4; k = np.where((j >= 3) & (j < 27), np.choose(z1.astype(int), [1, 0, 2, 0]), k)
        lo = np.abs((j - 48.5)) / 17 + tri(1); lo2 = np.abs(j - 48.5) / 17 + (1 - tri(1)); m = np.minimum(lo, lo2); los = np.select([m < .16, m < .36, m < .56, m < .76], [3, 2, 0, 1], 0); k = np.where((j >= 31) & (j < 67), los, k)
        z2 = np.floor((j - 72 - (1 - tri(1)) * 9) / 3.0) % 4; k = np.where(j >= 71, np.choose(z2.astype(int), [2, 0, 1, 0]), k)
        for a, q in ((0, 1), (1, 3), (2, 1), (27, 1), (28, 3), (29, 3), (30, 1), (67, 1), (68, 3), (69, 3), (70, 1), (NL - 1, 1), (NL - 2, 3), (NL - 3, 1)): k = np.where(j == a, q, k)
        return k
    for dj in (-1, 0, 1):
        j = j0 + dj; i0 = np.round(c - .5 * (j % 2))
        for di in (-1, 0, 1):
            i = i0 + di; ok = (j >= 0) & (j < NL); a = J[(i % (NCO // 3)).astype(int), (j % 128).astype(int)]; r_ = .47 + .035 * a[..., 2]; dx = (c - .5 * (j % 2) - i - (a[..., 0] - .5) * .13); dy = (l - j - .5) * .866 - (a[..., 1] - .5) * .13; d = np.hypot(dx, dy) / r_; falta = a[..., 3] > .985; h = np.where(falta, -.55 * (d < .95), np.sqrt(np.clip(1 - (d * .93) ** 2, 0, 1)) + .30 * (a[..., 4] - .5) + .35 * dx * (a[..., 5] - .5)); m = ok & (d < 1) & (d < best); best = np.where(m, d, best); alt = np.where(m, h, alt); cor = np.where(m, np.where(falta, -1, tom(i, j)), cor)
    return alt * DC * .33, cor


def _pilar(ESP, disco):
    s = TAU / 3; nn, ny = (1150, 2300); aa = np.linspace(-s / 2 - .02, s / 2 + .02, nn); yy = np.linspace(YP0 - .012, YP1 + .012, ny); X, Y = np.meshgrid(aa, yy, indexing='ij'); d, c = cones(X, Y); r = RP + d; al = f.grade(np.stack([r * np.sin(X), Y, r * np.cos(X)], -1), A=dict(preto=(c == 1).ravel() * 1.0, verm=(c == 2).ravel() * 1.0, ocre=(c == 3).ravel() * 1.0, creme=(c == 0).ravel() * 1.0))
    P, C = [(RP, YP0 - .012), (RP, YP1 + .012)], None; lv = f.torno_leve(P, 12, (-s / 2, s / 2)); p = [disco, Peca('cones', al, lv, f.giros(3), id=3, gaiola=.016, modelo='pilar', peso=1.0)]
    # its foot's round and its head: a rope of gold, a hollow of hanging leaves that draws in to the shaft, a last round
    s7 = TAU / 7; Q, Cq = f.perfil(('p', .440, .194), ('p', RP + .012, .204), ('r', RP + .012, .256, .5, 5), ('p', RP - .004, .260), h=.0012); p.append(Peca('pe', f.torno(Q, 300, None, (-s7 / 2 - .03, s7 / 2 + .03)).marca(preto=1), f.torno_leve(Cq, 5, (-s7 / 2, s7 / 2)), f.giros(7), id=2, gaiola=.008, modelo='pilar'))
    FO, FM = folhas_pend(); Q, Cq = f.perfil(('p', RP - .004, 2.306), ('p', RP + .010, 2.310), ('r', RP + .010, 2.376, .5, 5), ('p', RP - .006, 2.380), ('s', .392, 2.545, .55, 7), ('p', .388, 2.552), ('r', .384, 2.602, .5, 4), ('p', R0 + .006, 2.606), ('p', R0 + .002, HP), h=.0012)
    def rl(U, V, an, y):
        c1 = (y > 2.3095) & (y < 2.3765); d = np.where(c1, .0075 * (cordel(an * RP, (y - 2.31) / .066, .048, 1.0) ** .6 - 1), 0); k = (y > 2.3805) & (y < 2.5445); v = np.clip(1 - (y - 2.3805) / .164, 0, 1); e = le_img(FO, an / TAU * 42, v, 1.0, 1.0) * k; m = le_img(FM, an / TAU * 42, v, 1.0, 1.0) * k; c2 = y > 2.552
        return d + e * .009, dict(ouro=np.maximum.reduce([c1 * 1.0, passo(.60, .74, e) * (1 - passo(.02, .08, m))]), azul=m, creme=passo(.03, .10, e) * (e < .45) * k, preto=c2 * 1.0, verm=k * (e < .03) * 1.0)
    p.append(Peca('coroa', f.torno(Q, 560, rl, (-s7 / 2 - .03, s7 / 2 + .03)), f.torno_leve(Cq, 6, (-s7 / 2, s7 / 2)), f.giros(7), id=2, gaiola=.016, modelo='pilar')); return p


MAS = ('ouro', 'azul', 'preto', 'creme', 'verm', 'ocre', 'polido')
def _coluna(tam):
    t0 = time.time(); ESP = espirais(); disco = _disco(); base = [disco, _colarinho(R0 + .002, .204, HB, R0 + .002, ESP)]; cap = _capitel(ESP); pil = _pilar(ESP, disco); print('  esculpida em %.0f s' % (time.time() - t0), flush=True)
    aa = np.linspace(-q_ - .03, q_ + .03, 620); ys = np.linspace(0, HF, 2300); X, Y = np.meshgrid(aa, ys, indexing='ij'); r = raio(Y) + enxo((X + q_) % math.pi, Y); fu = Peca('fuste', f.grade(np.stack([r * np.sin(X), Y, r * np.cos(X)], -1)), fuste_leve(LINHAS, 28), f.giros(2), id=9, gaiola=.012, lugar=(0, 0, FU, 1), modelo='fuste')
    outras = base + cap + pil[1:]; dens = f.empacota(outras, tam, 5, (FU + .010, 0, 1, 1)); f.empacota([fu], tam); print('  densidade %.0f pontos/m' % dens, {q.nome: len(q.leve.tri()) * len(q.vezes) for q in [fu, *outras]}, flush=True); m = f.grava([fu, *outras], tam, MAS, ao_longe=.35); return dict(base=base, cap=cap, pil=pil), m, dens


def rajada(T, s=0):
    """The streaked stone of a column's foot: bands of green-grey, rose and cream folded in its bed, polished by feet."""
    P = T.P; w = np.stack([t.ruido(P, .30, s + 1 + k, 3) for k in range(3)], -1) - .5; q = P + w * F32(.075); b = q @ F32([.74, .60, .22]); e = b / .040 + 1.5 * (t.ruido(P, .30, s + 4, 2) - .5); i = np.floor(e); h = np.modf(np.abs(np.sin(i * 12.9898) * 43758.5453))[0].astype(F32); g = e - i; bo = passo(0, .20, g); cs = np.stack([t.lin(c) for c in ('#5d655d', '#8d8a84', '#b9a98d', '#8c6455', '#474c47', '#a3937a')]); c = cs[(h * 6).astype(int) % 6]; pr = cs[(np.modf(np.abs(np.sin((i - 1) * 12.9898) * 43758.5453))[0] * 6).astype(int) % 6]; c = t.mist(pr, c, bo)
    c = c * (1 + .35 * (t.ruido(q, .02, s + 6, 3)[..., None] - .5)) * (1 + .25 * (t.ruido(P, .15, s + 5, 2)[..., None] - .5)); v = t.veio(P, .16, s + 7, .035); c = t.mist(c, t.lin('#e2d8c6') * .9, v * .55); return c.astype(F32), .34 + .12 * (t.ruido(P, .07, s + 8, 3) - .5), 0.0, 0.0


def esmalte(T, cor, rug=.44, s=0, escuro=.55, fibra=0.0, gasto=.18, sob='#8a6a4c'):
    """Earth paint rubbed with wax: its tone moves under the brush, it is deep in the hollows and worn where hands and cloths pass."""
    P = T.P; me = T.__dict__.setdefault('_mao', {})  # (the colours of one coat share the hand's noise: it is the slow part)
    if s not in me: me[s] = (t.ruido(P, .16, s, 4), t.ruido(P, .010, s + 1, 2, estica=((0, 1, 0), 9)), T.aresta * .8 + .55 * t.ruido(P, .035, s + 2, 4) * passo(.35, .7, t.ruido(P, .22, s + 3, 2)))
    n, b, uso = me[s]; c = t.lin(cor) * (1 + (n[..., None] - .5) * F32([.42, .55, .55])) * (1 + (b[..., None] - .5) * .22); c = c * (1 - escuro * T.fundo[..., None]); w = passo(.52, .72, uso) * gasto * 2.2; c = t.mist(c, t.lin(sob) * (.8 + .4 * n[..., None]), np.clip(w, 0, .8)); return c.astype(F32), rug + .16 * (n - .5) + .10 * w + .14 * T.fundo, 0.0, (b - .5) * F32(.00016)


def gesso(T, s=0, base='#e9dfcd', rug=.46):
    """Alabaster of gypsum: warm milk with clouds in it, broad soft bands of honey, thin grey threads; light seems to go in a little way."""
    P = T.P; w = np.stack([t.ruido(P, .40, s + 1 + k, 3) for k in range(3)], -1) - .5; q = P + w * F32(.22); n = t.ruido(q, .20, s + 4, 4); fa = t.ruido(q * F32([1, 2.6, 1]), .26, s + 5, 3); c = t.lin(base) * F32(.96) * (1 + (n[..., None] - .5) * .16); c = t.mist(c, t.lin('#cfa878'), passo(.50, .74, fa) * .42); c = t.mist(c, t.lin('#f1e9da') * .92, passo(.44, .28, fa) * .5); v = np.abs(t.ruido(q + 4.0, .34, s + 7, 3) - .5); c = t.mist(c, t.lin('#9c8b78'), passo(.020, .004, v) * passo(.42, .62, t.ruido(P, .5, s + 8, 2)) * .6); g = np.clip(T.fundo + (1 - T.AO) * .3, 0, 1); c = c * (1 - g[..., None] * F32([.30, .42, .54])); c = c * (1 - .07 * (t.ruido(P, .008, s + 9, 2)[..., None] - .5)); return c.astype(F32), rug + .12 * (t.ruido(P, .08, s + 6, 3) - .5) + .12 * T.fundo, 0.0, (t.ruido(P, .018, s + 10, 2) - .5) * F32(.0002)


def cintas(T, fu, k, tam):
    """The two painted rings of the shaft: a collar of blue and ochre leaves at a third of its height, a band of running spirals close under the capital. Flat paint: colour and polish, no relief."""
    U, V = np.meshgrid((np.arange(k) + .5) / k, (1 - (np.arange(tam) + .5) / tam) * HF); M = math.pi * .41; X = U * M; px = HF / tam
    def poe(m, cor, rug=.44): q = np.zeros(T.cor.shape[:2], F32); q[:, :k] = np.clip(m, 0, 1); T.poe(esmalte(T, cor, rug, 21, .3, gasto=.12, sob='#5a2a22'), q * fu)
    q = lambda a, b: np.clip(np.minimum(V - a, b - V) / px + .5, 0, 1)
    y0, h, n = 2.16, .30, 12; poe(q(y0 - .055, y0 + h + .055), K['azul']); [poe(q(a, b), c) for a, b, c in ((y0 - .055, y0 - .022, K['creme']), (y0 + h + .022, y0 + h + .055, K['creme']), (y0 - .070, y0 - .055, '#1d1918'), (y0 + h + .055, y0 + h + .070, '#1d1918'))]
    for m, cor in ((1.0, K['creme']), (.80, K['ocre']), (.34, K['vermelho'])):
        v = np.clip((V - y0) / h, 0, 1); d = np.abs((X / M * n) % 1 - .5) * M / n; w = .050 * m * np.sin(math.pi * np.clip(v / .985, 0, 1) ** .62) ** .8 * (v < .985) - .004 * (1 - m); poe(np.clip((w - d) / px + .5, 0, 1) * q(y0 + .006, y0 + h - .004), cor)
    y1, h1 = 6.30, .26; poe(q(y1 - .05, y1 + h1 + .05), K['creme']); poe(q(y1 - .012, y1 + h1 + .012), K['azul']); [poe(q(a, a + .013), '#1d1918') for a in (y1 - .063, y1 + h1 + .050)]; H, ol, fo = espirais(256); nn = round(M / h1); i = np.clip(((1 - (V - y1) / h1) * 256).astype(int), 0, 255); j = ((X / M * nn % 1) * 256).astype(int) % 256; dn = q(y1, y1 + h1); poe(passo(.18, .42, H[i, j]) * dn, K['creme']); poe(passo(.2, .5, ol[i, j]) * dn, K['ocre']); poe(passo(.1, .4, fo[i, j]) * dn, K['vermelho'])


@feito
def coluna(tam=0):
    tam = tam or TAM or 2048; d, m, dens = assado('coluna', lambda: _coluna(tam)); k = int(round(FU * tam)); U, V = np.meshgrid((np.arange(k) + .5) / k * TAU, (1 - (np.arange(tam) + .5) / tam) * HF); m['P'][:, :k] = np.stack([.20 * np.cos(U), V, .20 * np.sin(U)], -1) + 5; T = t.Tela(m, dens)  # (the strip in a space that closes on itself round the shaft: half of it, twice)
    ou = T['ouro']; P = T.P; T.poe(gesso(T)); T.poe(rajada(T), T.id(1)); fu, co = T.id(9), T.id(3)
    # the plaster the cones are set in, the cones: clay heads dipped in paint, each its own shade
    T.poe(t.pedra(T, '#b9a98c', '#85745a', .1, .85), co)
    for mk, c in (('creme', K['creme']), ('preto', K['preto']), ('verm', K['vermelho']), ('ocre', K['ocre'])): T.poe(esmalte(T, c if c != K['preto'] else '#2a2523', .50, 3, .35, gasto=.10, sob='#b98a62'), T[mk] * co)
    T.cor = T.cor * (1 + (co * (t.ruido(P, .030, 14, 1) - .5) * .55)[..., None])
    o = 1 - co - fu
    for mk, c, r in (('verm', K['vermelho'], .46), ('azul', K['azul'], .46), ('creme', K['creme'], .5), ('preto', '#1d1918', .30)): T.poe(esmalte(T, c, r, 5, .5, gasto=.10, sob='#c9b48e' if mk != 'preto' else '#5a3a2a'), T.sob(T[mk] * o, ou))
    # the shaft: red over the wood, long checks closed by the years, its foot rubbed by those who pass
    v = esmalte(T, K['vermelho'], .40, 7, .4, gasto=.0); fe = np.abs(t.ruido(P, .055, 9, 2, estica=((0, 1, 0), 22)) - .5); fe = passo(.012, .003, fe) * passo(.46, .60, t.ruido(P, .5, 10, 2)); alt = P[..., 1] - 5; tom = t.ruido(P, .9, 12, 3, estica=((0, 1, 0), 3)); c = np.asarray(v[0]) * F32([.66, .55, .58]) * (1 + (tom[..., None] - .5) * F32([.55, .8, .8])) * (1 - .10 * passo(.45, .7, t.ruido(P, .045, 15, 3, estica=((0, 1, 0), 30)))[..., None]) * (1 - .62 * fe[..., None]); us = passo(1.5, .1, alt) * passo(.50, .68, t.ruido(P, .10, 13, 4)); c = t.mist(c, t.lin('#7c4a35'), us * .45); T.poe((c, v[1] + .20 * fe + .12 * us + .16 * (t.ruido(P, .06, 16, 3, estica=((0, 1, 0), 14)) - .5), 0.0, v[3] - fe * F32(.0012)), fu); cintas(T, fu, k, tam)
    T.suja('#2a1d16', .75, .12, np.where(ou > .5, .25, 1)); T.gasta(.35, 1.12, mask=1 - co); T.poe(t.ouro(T, rug=.30, falha=.03), ou); tex = T.fim(ao=.95)
    def fmod(rows, sg): a = f.junta(*[fuste_leve(rows, sg).move(M) for M in f.giros(2)]); a.uv = a.uv * [(FU - 2 * BEIRA) / (math.pi * .4), 1 / HF] + [BEIRA, 0]; a.V[:, 1] /= HF; a.N = nrm(a.N * [1, HF, 1]); return a.V, a.N, a.uv, a.tri()
    guarda('coluna', dict(coluna=dict(t=tex)), {'coluna-base': f.lods(d['base']), 'coluna-fuste': [fmod(LINHAS, LADOS), fmod((0, 6.9), 10)], 'coluna-capitel': f.lods(d['cap']), 'pilar-cones': f.lods(d['pil'])})



# ------------------------------ the throne ------------------------------
def lirio(x, y, ox, oy, e, H, M, leque=7, alto=1.0, ab=1.0):
    """This people's lily, its heart at (ox, oy), e its size (about 1 tall): two petals that roll outward and down, a pointed one between, a fan of
    threads with their heads over it. Lays itself on H (0..1) and M {creme, ouro, azul}."""
    X, Y = (x - ox) / e, (y - oy) / e; k = (np.abs(X) < .75) & (Y > -.35) & (Y < 1.12); XX, YY = X[k], Y[k]; h = np.zeros(XX.shape); cr, ou, az = (np.zeros(XX.shape) for _ in range(3)); ax = np.abs(XX)
    for i in range(leque):  # (the threads and their heads)
        a = (i - (leque - 1) / 2) * .235 * ab; L = (.86 - .05 * abs(i - (leque - 1) / 2)) * alto; d = np.array([math.sin(a), math.cos(a)]); c = np.array([0, .10]) + np.linspace(0, 1, 30)[:, None] * d * L; q = risco(XX, YY, c, np.linspace(.013, .010, 30)); h = np.maximum(h, .42 * q); ou = np.maximum(ou, q > .05); ca = np.hypot(XX - c[-1, 0], YY - c[-1, 1]); q = np.sqrt(np.clip(1 - (ca / .036) ** 2, 0, 1)); h = np.maximum(h, .80 * q); ou = np.maximum(ou, q > .02)
    for a, L, w, z in ((.42 * ab, .50, .17, .40), (0, .60, .22, .62)):  # (the inner petals)
        d, tt, b = f._petala(ax if a else XX, YY, 0, .02, a, L, w, .52); q = f.domo(d, .05); al = z * q + .16 * tt * (d > 0) - .24 * np.exp(-(b / .012) ** 2) * (d > .012) * passo(.95, .7, tt); m = d > 0; h = np.where(m, np.maximum(al, .1), h); cr = np.where(m, 1, cr); ou = np.where(m, (d < .015) & (d > .0035) & (e > .25), ou); az = np.where(m & (d > .034) & (np.abs(b) > .016) & (a > 0), 1, np.where(m, 0, az))
    s = f.suave([(.0, -.30), (.030, -.16), (.055, .0), (.10, .16), (.20, .31), (.335, .375), (.445, .315), (.455, .205), (.375, .150), (.310, .195), (.325, .255), (.365, .255)], 200); r = np.interp(np.linspace(0, 1, 200), [0, .25, .45, .70, .9, 1], [.040, .066, .082, .060, .036, .030]); q = risco(ax, YY, s, r); m = q > .03; cv = risco(ax, YY, s, r * .42); h = np.where(m, .34 + .52 * q - .26 * cv, h); cr = np.where(m, 1, cr); ou = np.where(m, (q < .44) & (q > .14) & (e > .25), ou); az = np.where(m, 0, az)
    d, tt, b = f._petala(XX, YY, 0, -.36, 0, .46, .20, .60); m = d > 0; h = np.where(m, .62 + .34 * f.domo(d, .07), h); cr = np.where(m, 0, cr); az = np.where(m, 1, az); ou = np.where(m, (d < .017) & (d > .0035) & (e > .25), ou)  # (the calyx; on a small flower the gold line would be thinner than the picture's points)
    H[k] = np.maximum(H[k], h)
    for n, v in (('creme', cr), ('ouro', ou), ('azul', az)): M[n][k] = np.where(h > .02, v, M[n][k])


def onda_borda(c, amp, n, fase=0.0, fim=(0.0, 0.0)):
    """A closed or open line waved like a leaf's rim: broad rounds outward, the hollows between them narrower."""
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]); s /= s[-1]; T_ = nrm(np.gradient(c, axis=0)); N = np.stack([T_[:, 1], -T_[:, 0]], 1); x = np.sin((s * n + fase) * math.pi); w = (np.sqrt(x * x + .035) - .187) / .83 * 1.95 - 1.12; k = np.ones(len(s))
    if fim[0]: k *= passo(0, fim[0], s)
    if fim[1]: k *= passo(1, 1 - fim[1], s)
    return c + N * (amp * w * k)[:, None]


def dentro(P, X, Y, px):
    """How far inside a closed outline P, metres, at the points of a picture."""
    from skimage.draw import polygon2mask; h, w = X.shape; x0, y0 = X[0, 0], Y[0, 0]; M = polygon2mask((h, w), np.stack([(y0 - P[:, 1]) / px, (P[:, 0] - x0) / px], 1)); return ((nd.distance_transform_edt(M) - nd.distance_transform_edt(~M)) * px).astype(F32)


def ao_longo(D, d0, X, Y, passo_, meio=True):
    """Places evenly set along the line at depth d0 inside an outline: [(x, y, the way there)]."""
    from skimage import measure; c = max(measure.find_contours(D, d0), key=len); P = np.stack([np.interp(c[:, 1], np.arange(X.shape[1]), X[0]), np.interp(c[:, 0], np.arange(Y.shape[0]), Y[:, 0])], 1); L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); n = int(round(L / passo_)); q = f.reparte(P, n + 1)[:-1]; i = int(np.argmax(P[:, 1] - 1e3 * np.abs(P[:, 0]) * 0)); return q


W_E, H_E, Y_E = 1.10, 1.74, .37  # (the back's picture: its breadth, its height, where its foot stands)
def _espaldar(px):
    """The back, a leaf with a waved rim: gold roll, a wave of alabaster, the blue band of rosettes, and in its heart, on red, the lily that opens over the lily."""
    nx, ny = int(W_E / px), int(H_E / px); X, Y = np.meshgrid((np.arange(nx) + .5) * px - W_E / 2, H_E - (np.arange(ny) + .5) * px); me = f.suave([(.418, -.20), (.420, .0), (.424, .22), (.446, .52), (.464, .82), (.432, 1.12), (.330, 1.40), (.180, 1.58), (.060, 1.675), (0, 1.700)], 900); me = me[:, ::1]
    # (half its outline waved, then its mirror: the two sides are one drawing)
    d = me.copy(); d = onda_borda(d, .034, 6.5, 0.02, (.18, 0)); d[:, 0] = np.maximum(d[:, 0], 0); P = np.concatenate([d, (d * [-1, 1])[::-1]]); D = nd.gaussian_filter(dentro(P, X, Y, px), 1.0); De = dentro(np.concatenate([me * [.985, 1], (me * [-.985, 1])[::-1]]), X, Y, px)
    # inward the waves die out: the inner bands follow a rim between the waved one and the plain one
    D2 = nd.gaussian_filter(np.where(D > .02, D + (De - D) * passo(.02, .16, D) * .75, D), 2.0); H = np.zeros_like(D); M = {k: np.zeros_like(D) for k in ('ouro', 'azul', 'creme', 'verm', 'preto')}
    rol = lambda a, b, d_: np.sqrt(np.clip(1 - ((d_ - (a + b) / 2) / ((b - a) / 2)) ** 2, 0, 1)); g = rol(.0, .026, D); H = np.where(D < .027, .010 * g, H); M['ouro'] = np.where((D > -.004) & (D < .0262), 1, M['ouro'])
    a = (D >= .027) & (D2 < .074); H = np.where(a, -.001 + .0085 * rol(.028, .076, D2), H)
    lim = [(.074, .082, 'ouro'), (.082, .146, 'azul'), (.146, .156, 'ouro')]; H = np.where((D2 >= .074) & (D2 < .082), .005 * rol(.074, .082, D2), H); b = (D2 >= .082) & (D2 < .146); H = np.where(b, -.005, H); M['azul'] = np.where(b, 1, 0); f2 = (D2 >= .146) & (D2 < .157); H = np.where(f2, .006 * rol(.146, .157, D2), H); M['ouro'] = np.where(((D2 >= .074) & (D2 < .082)) | f2, 1, M['ouro']); c = (D2 >= .157) & (D > .1); H = np.where(c, -.008, H); M['verm'] = np.where(c, 1, 0)
    # the rosettes, one at the crown and the same down either side
    ro, rr = rosa(256, 10); from skimage import measure; cn = max(measure.find_contours(D2, .114), key=len); L = np.stack([np.interp(cn[:, 1], np.arange(nx), X[0]), np.interp(cn[:, 0], np.arange(ny), Y[:, 0])], 1); q = L[(L[:, 0] >= 0) & (L[:, 1] > .12)]; q = q[np.argsort(-q[:, 1])] if False else q; q = q if q[0, 1] > q[-1, 1] else q[::-1]; n = int(round(np.linalg.norm(np.diff(q, axis=0), axis=1).sum() / .073)); q = f.reparte(q, n + 1); rq = .0275
    for i, (cx, cy) in enumerate(q):
        for sg in ((1,) if i == 0 else (1, -1)):
            i0, i1, j0, j1 = [int(v) for v in ((H_E - cy - rq * 1.05) / px, (H_E - cy + rq * 1.05) / px, (sg * cx + W_E / 2 - rq * 1.05) / px, (sg * cx + W_E / 2 + rq * 1.05) / px)]; s_ = np.s_[max(i0, 0):i1, j0:j1]; u_, v_ = (X[s_] - sg * cx) / (2 * rq) + .5, (Y[s_] - cy) / (2 * rq) + .5; h = le_img(ro, u_, np.clip(v_, 0, 1), 1.0, 1.0, False); r = np.hypot(u_ - .5, v_ - .5); m = (r < .49) & (h > .04); H[s_] = np.where(m, -.005 + .0105 * h, H[s_]); M['creme'][s_] = np.where(m, r > .19, M['creme'][s_]); M['ouro'][s_] = np.where(m, r <= .19, M['ouro'][s_]); M['azul'][s_] = np.where(m, 0, M['azul'][s_])
    # the heart: a stem, its two side buds, the great lily, over it the second one
    h = np.zeros_like(D); m = {k: np.zeros_like(D) for k in ('creme', 'ouro', 'azul')}
    for sg in (1, -1):
        s = f.suave([(.012, .10), (.055, .30), (.150, .47), (.232, .52), (.262, .455), (.215, .405), (.178, .440), (.196, .474)], 200) * [sg, 1]; w = np.interp(np.linspace(0, 1, 200), [0, .5, 1], [.013, .017, .009]); qd = risco(X, Y, s, w); h = np.maximum(h, .55 * qd); m['ouro'] = np.where(qd > .05, 1, m['ouro'])
        dp, tt, bb = f._petala(X, Y, .118 * sg, .425, sg * .50, .30, .070, .5); qd = f.domo(dp, .016) * .55 - .25 * np.exp(-(bb / .004) ** 2) * (dp > .003); h = np.where(dp > 0, np.maximum(qd, .06), h); m['creme'] = np.where(dp > 0, 1, m['creme']); m['ouro'] = np.where(dp > 0, dp < .0045, m['ouro'])
    qd = risco(X, Y, np.array([(0, .02), (0, .62)]), .017); h = np.maximum(h, .62 * qd); m['ouro'] = np.where(qd > .05, 1, m['ouro']); lirio(X, Y, 0, .725, .60, h, m, 7, .80, .95); qd = np.where(np.abs(X) < .03, risco(X, Y, np.array([(0, .85), (0, 1.16)]), .012), 0); lirio(X, Y, 0, 1.150, .350, h, m, 7, .74, 1.0)
    k = c & (D2 > .166); H = np.where(k, H + .024 * h * passo(.166, .176, D2), H); hm = k & (h > .035)
    for n_ in ('creme', 'ouro', 'azul'): M[n_] = np.where(hm, m[n_], M[n_])
    M['verm'] = np.where(hm, 0, M['verm']); return nd.gaussian_filter(H, .8).astype(F32), D, {k_: v.astype(F32) for k_, v in M.items()}


BR = [(-.400, 1.075), (-.300, .985), (-.185, .865), (-.060, .770), (.070, .728), (.180, .748), (.262, .790)]; CB, RB = (.262, .662), .128  # (the arm's line in (z, y), the eye of its scroll, the scroll's radius)
def linha_braco(n=400):
    e, r = f.espiral(RB, 1.62, .24, 260); c = np.concatenate([np.array(BR)[:-1], e + CB]); return f.suave(np.concatenate([np.array(BR)[:-1], (e + CB)[::13]]), n)


W_L, H_L, YL = .86, 1.06, .086  # (its foot sunk in the plinth)
def _lado(px):
    """The throne's side under the arm: the wave that comes down from the back and winds in its scroll, its lines echoed inward, a lily standing in its hollow."""
    nx, ny = int(W_L / px), int(H_L / px); X, Y = np.meshgrid((np.arange(nx) + .5) * px - W_L / 2, H_L - (np.arange(ny) + .5) * px); L = np.array(BR) - [0, YL + .024]; fr = f.suave([(.300, .440), (.300, .30), (.335, .13), (.385, .0)], 60); P = np.concatenate([f.suave(L, 200), [(.30, .56)], fr, [(.385, -.05), (-.400, -.05)]]); D = np.maximum(dentro(P, X, Y, px), (RB - .054) - np.hypot(X - CB[0], Y - (CB[1] - YL))); D = nd.gaussian_filter(D, 1.0)
    H = np.zeros_like(D); M = {k: np.zeros_like(D) for k in ('ouro', 'azul', 'creme', 'verm', 'preto')}; di = np.minimum(D, Y - .0); on = lambda a, b: np.sqrt(np.clip(1 - ((D - (a + b) / 2) / ((b - a) / 2)) ** 2, 0, 1)); rd = np.hypot(X - CB[0], Y - (CB[1] - YL)); fora_ = passo(RB - .010, RB + .006, rd); topo = passo(.03, .06, Y)
    for a, b, h, c in ((.012, .050, .0085, None), (.055, .063, .0050, 'ouro')): q = on(a, b) * fora_; H = np.maximum(H, h * q); M[c or 'nada'] = np.maximum(M[c], (q > .15) * 1.0) if c else 0 * D
    b = (D > .070) & (rd > RB + .012); H = np.where(b, -.010 * passo(.070, .074, D), H); M['azul'] = np.where(b, 1, 0); h = np.zeros_like(D); m = {k: np.zeros_like(D) for k in ('creme', 'ouro', 'azul')}
    # (three lilies, the middle one the tallest, on stems that bend like reeds)
    for cx, y0, e, cu in ((-.205, .455, .30, -.03), (.150, .235, .22, .02), (-.020, .300, .27, .0)): qd = risco(X, Y, f.suave([(cx + cu, -.02), (cx + cu * .3, y0 * .5), (cx, y0 - .06)], 60), .0095); h = np.maximum(h, .5 * qd); m['ouro'] = np.where(qd > .05, 1, m['ouro']); lirio(X, Y, cx, y0, e, h, m, 5, .84, 1.0)
    k = b & (D > .078); H = np.where(k, H + .0165 * h * passo(.078, .084, D), H); hm = k & (h > .035)
    for n_ in ('creme', 'ouro'): M[n_] = np.where(hm, m[n_], M[n_])
    M['verm'] = np.where(hm & (m['azul'] > .5), 1, 0); M['azul'] = np.where(hm, 0, M['azul']); return nd.gaussian_filter(H, .8).astype(F32), D, {k_: v.astype(F32) for k_, v in M.items()}


WF, HF_ = .856, .325
def _frente(px):
    """The front of the seat: the arch of two curves carved deep under its gold, a lily in it, a rosette in each corner."""
    nx, ny = int(WF / px), int(HF_ / px); X, Y = np.meshgrid((np.arange(nx) + .5) * px - WF / 2, HF_ - (np.arange(ny) + .5) * px); me = f.suave([(.262, -.10), (.262, .02), (.256, .090), (.215, .160), (.130, .205), (.060, .235), (.020, .268), (0, .296)], 300); P = np.concatenate([me, (me * [-1, 1])[::-1]]); D = nd.gaussian_filter(dentro(P, X, Y, px), .9); rol = lambda a, b: np.sqrt(np.clip(1 - ((D - (a + b) / 2) / ((b - a) / 2)) ** 2, 0, 1)); H = np.zeros_like(D); M = {k: np.zeros_like(D) for k in ('ouro', 'azul', 'creme', 'verm', 'preto')}
    H = np.maximum(H, .010 * rol(-.012, .010)); M['ouro'] = (rol(-.012, .010) > .1) * 1.0; H = np.where((D < -.012) & (D > -.046), .0075 * rol(-.046, -.014), H); q = (D < -.048) & (D > -.056); H = np.where(q, .004 * rol(-.056, -.048), H); M['ouro'] = np.where(q, 1, M['ouro']); de = D > .010; H = np.where(de, -.030 * passo(.010, .034, D), H); M['verm'] = np.where(de, 1, 0)
    h = np.zeros_like(D); m = {k: np.zeros_like(D) for k in ('creme', 'ouro', 'azul')}
    for cx, y0, e in ((-.145, .035, .135), (.145, .035, .135), (0, .070, .215)): lirio(X, Y, cx, y0, e, h, m, 5 if cx else 7, .86, 1.0)
    k = D > .028; H = np.where(k, H + .020 * h * passo(.028, .034, D), H); hm = k & (h > .035)
    for n_ in ('creme', 'ouro', 'azul'): M[n_] = np.where(hm, m[n_], M[n_])
    M['verm'] = np.where(hm, 0, M['verm']); ro, _ = rosa(256, 12)
    for sg in (1, -1):
        cx, cy, rq = .345 * sg, .238, .062; u_, v_ = (X - cx) / (2 * rq) + .5, (Y - cy) / (2 * rq) + .5; r = np.hypot(u_ - .5, v_ - .5); e = le_img(ro, np.clip(u_, 0, 1), np.clip(v_, 0, 1), 1.0, 1.0, False) * (r < .49); mm = e > .04; H = np.where(mm, .013 * e, H); M['ouro'] = np.where(mm, r < .19, M['ouro']); M['creme'] = np.where(mm, (r >= .19) * 1.0, M['creme']); an = (r > .515) & (r < .60); H = np.where(an, .006 * np.sqrt(np.clip(1 - ((r - .5575) / .0425) ** 2, 0, 1)), H); M['ouro'] = np.where(an, 1, M['ouro']); az = (r >= .49) & (r <= .515); M['azul'] = np.where(az | ((r < .49) & ~mm), 1, M['azul'])
    return nd.gaussian_filter(H, .7).astype(F32), {k_: v.astype(F32) for k_, v in M.items()}


def recurva(m, k, incl, y0, z0):
    """The back drawn in round who sits (k: its rims come forward), leaning by incl from its foot y0, its middle at z0."""
    o = m.copia(); V = o.V; V[:, 2] += k * V[:, 0] ** 2 * passo(.0, .5, V[:, 1]); o.N = None; c, s = math.cos(incl), math.sin(incl); y, z = V[:, 1].copy(), V[:, 2].copy(); V[:, 1] = y0 + y * c - z * s * 0; V[:, 2] = z0 + z - y * s; return o


def _trono(tam):
    t0 = time.time(); p = []; px = .0009 if tam > 1024 else .0014
    def add(n, alta, leve, vezes=None, id=1, **k): k.setdefault('gaiola', .014); p.append(Peca(n, alta, leve, vezes, id=id, modelo='trono', **k))
    H, D, M = _espaldar(px); al, lv = f.recorte(H, D, W_E, H_E, .085, quinas=330, miolo=39, passo_=px * 1.3, mascaras=M); add('espaldar', recurva(al, .22, .055, Y_E, -.385), f.fecha_normais(recurva(lv, .22, .055, Y_E, -.385), 62), id=1, gaiola=.020, peso=1.1); print('  espaldar %.0f s' % (time.time() - t0), flush=True)
    H, D, M = _lado(px); al, lv = f.recorte(H, D, W_L, H_L, .082, quinas=150, miolo=26, passo_=px * 1.3, mascaras=M); G_ = mat(rot_y(-q_), (.470, YL, 0)); dois = [np.eye(4), f.ESPELHO]; al, lv = al.move(G_), lv.move(G_); al.V[:, 2] = al.V[:, 2]; add('lado', al, f.fecha_normais(lv, 62), dois, id=1, gaiola=.018)
    # the arm: a broad band that runs down from the back and winds in its scroll, hollowed between two gold ropes
    C = linha_braco(700); Ld = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); la = np.interp(Ld / Ld[-1], [0, .12, .45, .75, 1], [.86, .92, 1.0, 1.0, .90]); es = np.interp(Ld / Ld[-1], [0, .5, .72, 1], [1, 1, .84, .62]); w2, g2 = .066, .019; x = np.linspace(-1, 1, 81); ax = np.abs(x); to = np.where(ax > .72, .55 + .45 * np.sqrt(np.clip(1 - ((ax - .86) / .14) ** 2, 0, 1)), .50 - .22 * np.sqrt(np.clip(1 - (ax / .72) ** 2, 0, 1))); S = np.concatenate([np.stack([x * w2, to * g2], 1), np.array([(1.0, -.5), (.94, -.95), (.5, -1), (0, -1), (-.5, -1), (-.94, -.95), (-1.0, -.5)]) * [w2, g2]])
    C3 = np.stack([0 * C[:, 0] + .470, C[:, 1], C[:, 0]], 1)
    def banda(C3, S, e, **k):  # (its faces turned away from its middle line, whichever way the section was drawn)
        from scipy.spatial import cKDTree; m = f.varre(S, C3, escala=e, up=(1, 0, 0), **k); T_ = m.tri(); g = m.V[T_].mean(1); n = np.cross(m.V[T_[:, 1]] - m.V[T_[:, 0]], m.V[T_[:, 2]] - m.V[T_[:, 0]]); fo = ((g - C3[cKDTree(C3).query(g)[1]]) * n).sum(); return m if fo > 0 else f.Malha(m.V, T_[:, ::-1], m.A, m.uv)
    # (up is across, so the section's second axis must point out of the wave: checked by its sign on the way down)
    T0 = nrm(C3[60] - C3[50]); B0 = np.cross(T0, [1, 0, 0]); sg = 1 if B0[1] > 0 else -1; S = S * [1, sg]; hi = banda(C3, S, np.stack([la, es], 1)); q = np.abs(hi.V[:, 0] - .470); lw = np.interp(np.arange(len(hi.V)) // len(S), np.arange(700), la) * w2; ou = passo(.71, .73, q / lw); topo = 1.0; hi.marca(ouro=ou)
    ks = np.unique(np.concatenate([np.linspace(0, 330, 10), np.linspace(330, 699, 56)]).astype(int)); Sl = np.array([(0, -1), (-.96, -.95), (-1, .60), (-.86, 1.0), (-.70, .50), (0, .28), (.70, .50), (.86, 1.0), (1, .60), (.96, -.95), (0, -1)]) * [w2, g2] * [1, sg]; Ce, Ee = np.concatenate([C3[:1] - T0 * .0005, C3[ks]]), np.concatenate([[[.01, .01]], np.stack([la, es], 1)[ks]])  # (its section opened under it, where the picture's seam lies: closed, the last strip folded over all the others; its end drawn to a point: the cap)
    add('braco', hi, f.fecha_normais(banda(Ce, Sl, Ee, sec_fecha=False), 50), dois, id=1, gaiola=.010)
    P, Q = f.perfil(('p', .0, .0755), ('p', .006, .0754), ('c', .026, .066, .30, 5), ('p', .030, .066), ('c', .034, .060, .5, 2), ('p', .034, .0), h=.0008); P, Q = P[::-1] * [1, 1], Q[::-1]; bo = f.torno(P, 160, lambda U, V, a, y: .0022 * np.cos(a * 10) * ((y > .0662) & (y < .0742))).marca(ouro=1); bl = f.torno_leve(Q, 22); B = mat(rot_z(-q_), (.470, CB[1], CB[0])); B2 = mat(rot_z(q_), (.470, CB[1], CB[0])); add('olho', bo.move(B), bl.move(B), [np.eye(4), B2 @ np.linalg.inv(B), f.ESPELHO, f.ESPELHO @ B2 @ np.linalg.inv(B)], id=1, gaiola=.008)
    # the front edge of each side, a round of alabaster between two threads: down from under the scroll to the plinth
    fr = f.suave([(.268, .640), (.300, .545), (.304, .420), (.334, .220), (.384, .095)], 260); q3 = np.stack([0 * fr[:, 0] + .470, fr[:, 1], fr[:, 0]], 1); an = np.arange(72) / 72 * TAU; S = np.stack([np.cos(an), np.sin(an)], 1); fio = np.exp(-((np.abs(np.cos(an)) - .60) / .10) ** 2) * (np.sin(an) != 0); r_ = 1 - .10 * np.exp(-((np.abs(np.cos(an)) - .78) / .05) ** 2) - .10 * np.exp(-((np.abs(np.cos(an)) - .42) / .05) ** 2); S = S * r_[:, None] * [.0485, .030]; hi = banda(q3, S, np.ones((260, 2))); hi.marca(ouro=(np.abs(np.abs(hi.V[:, 0] - .470) - .029) < .0065) * 1.0); ab = np.linspace(-q_, 3 * q_, 17); Sl = np.stack([np.cos(ab) * .0480, np.sin(ab) * .0295], 1); add('quina', hi, f.fecha_normais(banda(q3[::20], Sl, np.ones((13, 2)), sec_fecha=False), 60), dois, id=1, gaiola=.009)
    # the block of the seat, its carved front, its band of rosettes, the scooped top
    H, M = _frente(px); fr = f.placa(WF, HF_, int(WF / px / 1.3), int(HF_ / px / 1.3), lambda X, Y: (le_img(H, X + WF / 2, Y + HF_ / 2, WF, HF_, False), {k: le_img(v, X + WF / 2, Y + HF_ / 2, WF, HF_, False) for k, v in M.items()})); F0 = mat(t=(0, .100 + HF_ / 2, .335))
    # (its light one has the arch's depth: a grid whose points stand on the drawing)
    gx, gy = np.linspace(-WF / 2, WF / 2, 57), np.linspace(-HF_ / 2, HF_ / 2, 23); GX, GY = np.meshgrid(gx, gy, indexing='ij'); Hs = nd.gaussian_filter(H, 4); lg = f.grade(np.stack([GX, GY, le_img(Hs, GX + WF / 2, GY + HF_ / 2, WF, HF_, False)], -1), uv=np.stack([GX, GY], -1)); add('frente', fr.move(F0), f.fecha_normais(lg, 70).move(F0), id=1, gaiola=.026, peso=1.1)
    ro, rr = rosa(256, 10); cx_ = lambda w, h, d, faces, r=.004: f.fecha_normais(f.caixa(w, h, d, r, faces=faces), 50)
    def rb(fc, a, b):
        if fc not in 'Z': return 0 * a, {}
        k = np.abs(b) < .0185; q = a / .0432; c = (q + .5) % 1 - .5; e = le_img(ro, c * 1.10 + .5, np.clip(b / .037 + .5, 0, 1), 1.0, 1.0, False) * k * (np.abs(q) < 9.5); r = np.hypot(c * 1.1, b / .037) * k; fi = (np.abs(b) > .0195) & (np.abs(b) < .0265); return np.where(k, -.004 + .0085 * e, .002 * fi), dict(azul=k * 1.0 * (e < .04), creme=(e >= .04) * (r > .19), ouro=np.maximum((e >= .04) * (r <= .19), fi * 1.0))
    add('faixa', f.caixa_alta(.852, .058, .70, .006, .0011 if tam > 1024 else .002, rb, max_n=1500), cx_(.852, .058, .70, 'Zy'), [mat(t=(0, .454, .005))], id=1, gaiola=.010, peso=1.2)
    def topo(x, z): s_ = passo(1.0, .55, np.abs(x) / .385) * passo(1.0, .50, np.abs(z + .03) / .37); return .500 - .030 * s_ + .007 * s_ * np.exp(-(x / .055) ** 2) * passo(-.05, .25, z)
    def cima(nx, nz, det=False): xx, zz = np.linspace(-.426, .426, nx), np.linspace(-.345, .355, nz); X, Z = np.meshgrid(xx, zz, indexing='ij'); Yt = topo(X, Z); bo_ = np.minimum(.426 - np.abs(X), .355 - Z); Yt = Yt - .012 * (1 - np.sqrt(np.clip(1 - (1 - np.clip(bo_ / .012, 0, 1)) ** 2, 0, 1))); return f.grade(np.stack([X, Yt, Z], -1), vira=True, uv=np.stack([X, -Z], -1))
    def cima_l():
        xx = np.concatenate([[-.426, -.420, -.412], np.linspace(-.38, .38, 17), [.412, .420, .426]]); zz = np.concatenate([np.linspace(-.345, .31, 13), [.340, .349, .355]]); X, Z = np.meshgrid(xx, zz, indexing='ij'); Yt = topo(X, Z); bo_ = np.minimum(.426 - np.abs(X), .355 - Z); Yt = Yt - .012 * (1 - np.sqrt(np.clip(1 - (1 - np.clip(bo_ / .012, 0, 1)) ** 2, 0, 1))); return f.grade(np.stack([X, Yt, Z], -1), vira=True, uv=np.stack([X, -Z], -1))
    add('assento', cima(420, 350), f.fecha_normais(cima_l(), 60), id=4, gaiola=.008, peso=.8)
    add('costas', f.caixa_alta(.930, .42, .118, .006, .006), cx_(.930, .42, .118, 'zxXY'), [mat(t=(0, .30, -.389))], id=1, peso=.35, gaiola=.008)
    add('flancos', f.caixa_alta(.856, .345, .130, .003, .005), cx_(.856, .345, .130, 'xX'), [mat(t=(0, .2675, .220))], id=1, peso=.35, gaiola=.008)
    # the plinth: a slab whose edge is the running spiral
    ESP = espirais(256, 1.0, voltas=1.15, fio=.042)
    def rp(fc, a, b):
        if fc not in 'xXzZ': return 0 * a, {}
        k = np.abs(b) < .037; g = lambda I: le_img(I, a / .074, np.clip(b / .074 + .5, 0, 1), 1.0, 1.0) * k; e, o, l = [g(I) for I in ESP]; return np.where(k, -.005 + .0068 * e + .0075 * o + .004 * l, 0), dict(verm=k * 1.0 * (e < .06), creme=passo(.06, .14, e) * (o < .04), ouro=passo(.03, .07, o))
    add('soco', f.caixa_alta(1.184, .10, .984, .007, .0013 if tam > 1024 else .002, rp, max_n=1700), cx_(1.184, .10, .984, 'xXYzZ', .007), [mat(t=(0, .05, 0))], id=1, peso=.85, gaiola=.010)
    dens = f.empacota(p, tam, 6); print('  densidade %.0f pontos/m, %.0f s' % (dens, time.time() - t0), sum(len(q.leve.tri()) * len(q.vezes) for q in p), {q.nome: len(q.leve.tri()) * len(q.vezes) for q in p}, flush=True); return p, f.grava(p, tam, MAS, ao_longe=.35, ao_perto=.02), dens


@feito
def trono(tam=0):
    p, m, dens = assado('trono', lambda: _trono(tam or TAM or 2048)); T = t.Tela(m, dens); ou = T['ouro']; T.poe(gesso(T)); T.poe(gesso(T, 3, '#e9dfcd', .36), T.id(4))
    for mk, c, r in (('verm', K['vermelho'], .50), ('azul', K['azul'], .50), ('creme', K['creme'], .5), ('preto', '#1d1918', .34)): T.poe(esmalte(T, c, r, 5, .55, gasto=.16, sob='#d8c7a8'), T.sob(T[mk], ou))
    T.suja('#3a281c', .80, .12, np.where(ou > .5, .25, 1)); T.gasta(.40, 1.08); T.poe(t.ouro(T, rug=.29, falha=.03), ou); tex = T.fim(ao=.95); guarda('trono', dict(trono=dict(t=tex)), {'trono': dict(lods=f.lods(p), anc=dict(assento=(0, .50, .02)))})



# ------------------------------ the couched griffin and the grotto's frame ------------------------------
def pata(M, e=1.0, garras=True):
    """A lion's paw laid on the ground, pointing to its +X from the wrist at the origin: four toes, their claws half out. → prims, moved by M."""
    P = [TB([(0, .048, 0), (.055, .046, 0), (.105, .040, 0)], [.040, .043, .040], .02)]
    for k in (-1.5, -.5, .5, 1.5):
        z = k * .0215; x = .118 + (.014 if abs(k) < 1 else 0); P += [E((x, .032, z), (.030, .025, .0138), .009), E((x + .026, .022, z * 1.04), (.017, .020, .0128), .006), TB([(x + .036, .022, z * 1.05), (x + .052, .014, z * 1.06), (x + .058, .004, z * 1.06)], [.0068, .0050, .0015], .002)]
    for k in (-1, 0, 1): z = k * .0215; P.append(tira(f.Tubo([(.085, .080, z * .9), (.125, .062, z), (.165, .016, z * 1.05)], .0030), .005))
    return f.Movido(P, M @ mat(None, (0, 0, 0), e)).set('u', .016)


def cabeca_grifo():
    """The griffin's head looking to +Z, its skull about the origin: a flat crown, a ledge of a brow over a great calm eye, the beak a deep hook."""
    H = [E((0, 0, 0), (.050, .054, .070), 0), E((0, .020, .022), (.043, .032, .052), .02), TB([(0, .012, .045), (0, .010, .092), (0, -.016, .130), (0, -.056, .139)], [.036, .030, .0185, .0030], .012, n=34), TB([(0, -.030, .034), (0, -.040, .078), (0, -.044, .108)], [.026, .0165, .0055], .008)]
    for s_ in (1, -1): H += [TB([(.018 * s_, .036, .074), (.042 * s_, .034, .040), (.049 * s_, .018, -.008)], [.0080, .0120, .0070], .008), tira(f.Ellipsoid(v3(.0490 * s_, .006, .040), (.013, .0155, .0215)), .004), u(f.Ellipsoid(v3(.0385 * s_, .006, .040), (.0125, .0135, .0180)), .001), TB([(.030 * s_, -.026, .058), (.044 * s_, -.034, .030), (.046 * s_, -.034, -.004)], [.007, .011, .012], .012), tira(f.Tubo([(.030 * s_, -.017, .046), (.0245 * s_, -.022, .084), (.012 * s_, -.034, .120)], [.0028, .0042, .0020]), .003), tira(f.Ellipsoid(v3(.0235 * s_, .008, .100), (.006, .0045, .0085)), .003), TB([(.0500 * s_, -.009, .060), (.0545 * s_, -.0125, .042), (.0520 * s_, -.008, .020)], [.0025, .0042, .0025], .003)]
    return H


CAB = mat(rot_y(q_) @ rot_x(.16), (.352, .885, 0), 1.24); PESC = f.suave([(.120, .345, 0), (.215, .500, 0), (.245, .640, 0), (.268, .760, 0), (.325, .880, 0)], 200)
def escama(P):
    """The feathers of its neck, in rows that overlap downward, at points P. → (where the neck is, height 0..1, the rim, blue where a feather is blue)."""
    from scipy.spatial import cKDTree; V = np.asarray(P, float).reshape(-1, 3); d, i = cKDTree(PESC).query(V); s = np.linspace(0, .640, 200)[i]; tg = nrm(np.gradient(PESC, axis=0))[i]; o = V - PESC[i]; a = np.arctan2(o[:, 2], o @ np.array([0, 0, 0]) + (o[:, 0] * tg[:, 1] - o[:, 1] * tg[:, 0])); onde = passo(.235, .255, s) * passo(.660, .600, s) * passo(.150, .125, d); N = 13; rw = .036; h = np.zeros(len(V)); bo = np.zeros(len(V)); az = np.zeros(len(V)); topo = np.zeros(len(V))
    for k in (0, 1, 2):  # (from the row under to the row over: each hangs over the one below it)
        j = np.floor(s / rw) + k; y = (j * rw - s) / rw + .0; u_ = a / TAU * N + .5 * (j % 2); c = u_ - np.round(u_); w = .56 * np.sqrt(np.clip(1 - np.clip((y - .75) / 1.05, 0, 1) ** 2, 0, 1)); m = (y > -.2) & (y < 1.8) & (np.abs(c) < w); e = np.minimum((w - np.abs(c)) * .058, (1.8 - y) * rw); h = np.where(m, .30 + .50 * np.clip(y / 1.8, 0, 1) + .20 * f.domo(e, .006) - .16 * np.exp(-(c / .035) ** 2) * (y < 1.5) - .05 * (.5 + .5 * np.cos((y * 5 - np.abs(c) * 7) * TAU)), h); bo = np.where(m, passo(.0042, .0028, e), bo); az = np.where(m, passo(.0042, .0058, e) * ((np.round(u_ - .5 * (j % 2)) + j) % 2 == 0), az); topo = np.where(m, 1, topo)
    sh = np.shape(P)[:-1]; return [np.reshape(v, sh) for v in (onde, h, bo * onde, az * onde, topo * onde)]

def _grifo(tam):
    """Couched, its head high, looking to +X; no wings: a crest of plumes with eyes at their tips, a collar of flowers, a spiral on its shoulder."""
    h = .0042 if tam > 1024 else .0056; ch = dict(achata=((0, 0, 1), .74)); G = lambda x, y, z=0.0, a=0.0: mat(rot_z(a), (x, y, z))
    P = [TB([(-.470, .285, 0), (-.300, .305, 0), (-.090, .300, 0), (.090, .325, 0), (.190, .370, 0)], [.115, .152, .128, .158, .150], n=60, **ch), TB([(.130, .390, 0), (.215, .520, 0), (.248, .650, 0), (.275, .770, 0), (.332, .880, 0)], [.165, .134, .104, .083, .070], .05, n=70, achata=((0, 0, 1), .84)), E((.245, .340, 0), (.105, .150, .105), .05)]
    for z, k in ((.072, 1), (-.072, 0)):  # (the near legs and the far ones, a little ahead)
        dx = 0 if k else .070; P += [E((-.360 + dx * .3, .255, z * .82), (.200, .168, .064), .035), TB([(-.250 + dx * .3, .200, z * 1.12), (-.170 + dx, .120, z * 1.2), (-.205 + dx, .090, z * 1.2)], [.085, .056, .046], .03, n=110), TB([(-.300 + dx, .090, z * 1.25), (-.160 + dx, .082, z * 1.25), (-.040 + dx, .072, z * 1.25)], [.036, .038, .036], .02, n=110), pata(G(-.060 + dx, .030, z * 1.25), 1.14)]
        P += [E((.130, .300, z * .86), (.115, .168, .058), .03), TB([(.120, .235, z * 1.05), (.075 + dx * .4, .130, z * 1.18), (.130 + dx, .098, z * 1.2)], [.075, .056, .048], .025, n=110), TB([(.110 + dx, .098, z * 1.2), (.270 + dx, .092, z * 1.2), (.420 + dx, .074, z * 1.2)], [.056, .052, .044], .02, n=110), pata(G(.392 + dx, .030, z * 1.2), 1.18)]
    P.append(TB([(-.545, .240, 0), (-.640, .165, .010), (-.668, .270, .014), (-.610, .385, .012), (-.625, .500, .006), (-.560, .560, 0)], [.034, .024, .021, .019, .017, .015], .02, n=80))
    corpo = [*P, f.Movido(cabeca_grifo(), CAB).set('u', .030)]; m = f.barro(corpo, h, it=2); V = m.V; loc = (V - CAB[:3, 3]) @ CAB[:3, :3] / 1.24 ** 2; al = np.abs(loc[:, 0])
    bico = passo(.064, .071, loc[:, 2] - .10 * loc[:, 1]) * (al < .06) * (loc[:, 2] < .16) * (np.abs(loc[:, 1]) < .09); un = np.zeros(len(V))
    for z, k in ((.072, 1), (-.072, 0)):
        for x0, e, zz in ((-.060, 1.14, 1.25), (.392, 1.18, 1.2)):
            for j in (-1.5, -.5, .5, 1.5): x = .118 + (.014 if abs(j) < 1 else 0); un = np.maximum(un, passo(.0145, .0110, np.linalg.norm((V - [x0 + (0 if k else .070) + (x + .051) * e, .030 + .012 * e, z * zz + j * .0215 * 1.06 * e]) * [.72, 1, 1], axis=1)))
    on, hh, _, _, _ = escama(V); m = m.desloca(on * (.0105 * hh - .004)).marca(ouro=un, preto=0, creme=0)
    out = [m]; leves = [m]; cp = lambda q: np.asarray(q, float) @ CAB[:3, :3].T + CAB[:3, 3]
    for s_ in (1, -1):
        an = np.linspace(0, math.pi, 160); bola = f.torno(np.stack([np.sin(an) + 1e-4, -np.cos(an)], 1), 110, lambda U, V_, a, y: (0 * y, dict(preto=(y > .80) * 1.0, ouro=((y > .52) & (y <= .80)) * 1.0, creme=(y <= .52) * 1.0))); B = f.Malha(np.asarray(bola.V) * [.0148, .0148, .0172], bola.tri(), bola.A).r(rot_z(-q_ * s_)); out.append(f.Malha(cp(B.V + [.0378 * s_, .006, .041]), B.tri(), B.A))  # (the pupil on its axle, which looks out)
        for si, h_ in ((1, .0140), (-1, .0105)):  # (the lids, painted black, running out in a long line)
            tt = np.linspace(-1, 1, 40); L = np.stack([s_ * (.0475 - .0040 * tt ** 2 + .0018 * (si > 0)), .0055 + si * h_ * (1 - np.abs(tt) ** 2.4) - .0035 * (tt > 0) * tt, .041 + tt * .0225 - (.013 * passo(-.5, -1, tt) if si > 0 else 0)], 1); out.append(f.varre(f.redonda(12, .0030), cp(L), escala=np.interp(tt, [-1, -.7, .7, 1], [.35, 1, 1, .5])).marca(preto=1))
    def pousa(xy, sg, sobe): p_ = np.stack([xy[:, 0], xy[:, 1], np.full(len(xy), sg * .30)], 1); d_ = np.array([0, 0, -sg]); z_ = np.zeros(len(xy)); [z_.__iadd__(np.clip(f.campo(corpo, p_ + d_ * z_[:, None]) - sobe, -.02, .02) * .8) for _ in range(40)]; return p_ + d_ * np.clip(z_, 0, .30)[:, None]
    for (cx, cy), R, vo, gi in (((.115, .315), .108, 1.9, 1), ((-.365, .275), .118, 1.9, -1)):
        e, r = f.espiral(R, vo, .17, 220, gi); ca = f.suave([(cx - gi * .200, cy + R * .20), (cx - gi * .115, cy + R * .92), (cx - gi * .045, cy + R * 1.02), (cx, cy + R)], 60); c = np.concatenate([ca[:-1], e + [cx, cy]])
        for sg in (1, -1):
            w = np.interp(np.linspace(0, 1, len(c)), [0, .25, .8, 1], [.25, 1, .9, .7]); q = pousa(c, sg, .001); q[:, 2] = nd.gaussian_filter1d(q[:, 2], 3); out.append(f.varre(f.redonda(16, .0078) * [1, .8], q, escala=w, up=(0, 0, 1)).marca(ouro=1)); b = pousa(np.array([[cx, cy]]), sg, -.004)[0]; out.append(f.torno(np.stack([np.sin(np.linspace(.01, math.pi - .01, 24)), -np.cos(np.linspace(.01, math.pi - .01, 24))], 1), 40).s(.0175, .0175, .0175).t(*b).marca(ouro=1))
    # the crest: five plumes from the crown, thrown back in a wave, an eye at the tip of each; curls down the nape
    def pluma(C, w, olho_, seg=90):
        C = f.suave(C, seg); tt = np.linspace(0, 1, seg); la = w * np.interp(tt, [0, .15, .55, .82, 1], [.42, .62, .86, .95, .55]); x = np.linspace(-1, 1, 25); to = .50 * np.sqrt(np.clip(1 - x * x, 0, 1)) + .16 * np.exp(-(x / .16) ** 2) + .05 * np.cos(x * 16); S = np.concatenate([np.stack([x, to], 1), np.stack([x[::-1][1:-1], -to[::-1][1:-1]], 1)]); T_ = nrm(np.gradient(C, axis=0)); pl = np.zeros(3) + [0, 0, 1.0]; hi = f.varre(S, C, escala=np.stack([la, np.full(seg, .016)], 1), up=np.cross(np.broadcast_to(pl, T_.shape), T_)); g = hi.V[hi.tri()].mean(1); T3 = hi.tri(); n = np.cross(hi.V[T3[:, 1]] - hi.V[T3[:, 0]], hi.V[T3[:, 2]] - hi.V[T3[:, 0]]); from_ = C[((np.arange(len(T3)) * 0))]; from scipy.spatial import cKDTree
        if ((g - C[cKDTree(C).query(g)[1]]) * n).sum() < 0: hi = f.Malha(hi.V, T3[:, ::-1], hi.A, hi.uv)
        xx = np.concatenate([x, x[::-1][1:-1]]); k = np.arange(len(hi.V)) % len(S); k = np.where(np.arange(len(hi.V)) >= seg * len(S), 0, k); ax = np.abs(xx[k]); hi.marca(ouro=(ax < .13) | (ax > .90), azul=(ax >= .13) & (ax <= .90)); o = [hi]
        if olho_:
            c = C[-1]; tg = T_[-1]; an = math.atan2(tg[1], tg[0]); R3 = rot_z(an)
            for a_, b_, esp, mk in ((.060, .044, .0125, 'ouro'), (.044, .031, .0165, 'azul'), (.026, .019, .0205, 'verm')): el = f.torno(np.stack([np.sin(np.linspace(.02, math.pi - .02, 30)), -np.cos(np.linspace(.02, math.pi - .02, 30))], 1), 48); o.append(el.r(rot_x(q_)).s(a_, b_, esp).r(R3).t(*(c + tg * .028)).marca(**{mk: 1}))
        return o
    PL = [[(.362, .935), (.330, 1.012), (.245, 1.035), (.165, .985)], [(.345, .935), (.285, .985), (.195, .965), (.115, .885)], [(.320, .915), (.245, .930), (.155, .880), (.082, .785)], [(.290, .870), (.215, .865), (.130, .795), (.070, .690)], [(.262, .810), (.195, .790), (.120, .710), (.072, .595)]]
    for i, c in enumerate(PL): zz = (-1) ** i * .010; out += pluma([(x, y, zz * (j / 3)) for j, (x, y) in enumerate(c)], .037, True)
    leves += out[1:]
    # the collar: two gold cords, between them flowers, under them drops
    eixo = nrm(np.array([.040, .105, 0])); from_c = np.array([.226, .548, 0]); ex = nrm(np.cross([0, 0, 1.0], eixo)) * -1; ez = np.array([0, 0, 1.0]); an = np.linspace(0, TAU, 160, endpoint=False)
    def anel(desce, fora_): c = from_c - eixo * desce; p0 = c + np.outer(np.cos(an) * .23, ex) + np.outer(np.sin(an) * .19, ez); return aperta(corpo, p0, c, fora_)
    def aperta(prims, p, c, fora_, it=22):  # (each point drawn straight in toward the middle until it lies on the skin)
        d_ = nrm(c - p); s_ = np.zeros(len(p))
        for _ in range(it): s_ += np.clip(f.campo(prims, p + d_ * s_[:, None]) - fora_, -.02, .02) * .9
        return p + d_ * s_[:, None]
    for de, r_ in ((-.034, .0085), (.034, .0095)): c = anel(de, .003); out.append(f.varre(f.redonda(14, r_), c, fecha=True, relevo=lambda U, V_: .0014 * np.cos((U / .016 + V_ / .054) * TAU)).marca(ouro=1))
    P3 = anel(0, .000); s_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.concatenate([P3, P3[:1]]), axis=0), axis=1))]); nf = int(round(s_[-1] / .058)); al = np.interp(np.arange(nf) / nf * s_[-1], s_, np.arange(161)); ro, rr = rosa(128, 8); gx = np.linspace(-1, 1, 44)
    for a_ in al:
        i = int(a_) % 160; c = P3[i]; tg = nrm(P3[(i + 1) % 160] - P3[i - 1]); no = nrm(np.cross(tg, eixo)); no = no if no @ (c - from_c + eixo * ((from_c - c) @ eixo)) > 0 else -no; b_ = np.cross(no, tg); X, Y = np.meshgrid(gx, gx, indexing='ij'); rr_ = np.hypot(X, Y); X, Y = X * np.maximum(np.abs(X), np.abs(Y)) / np.maximum(rr_, 1e-6), Y * np.maximum(np.abs(X), np.abs(Y)) / np.maximum(rr_, 1e-6); hh = le_img(ro, X * .49 + .5, Y * .49 + .5, 1.0, 1.0, False); r1 = np.hypot(X, Y); z_ = np.where(r1 > .985, -.010, .003 + .0095 * hh); fl = f.grade(np.stack([X * .027, Y * .027, z_], -1), A=dict(ouro=(r1 < .40).ravel() * 1.0, creme=(r1 >= .40).ravel() * 1.0)); out.append(fl.r(np.stack([tg, b_, no], 1)).t(*c))
        c2 = aperta(corpo, (c + no * .05 - eixo * .062)[None], from_c - eixo * .062, .004)[0]; go = f.torno(np.array([(0.0005, -.024), (.0072, -.018), (.0088, -.010), (.0050, .004), (.0028, .012), (.0004, .014)]), 20); out.append(go.r(np.stack([tg, eixo, np.cross(tg, eixo)], 1)).t(*c2).marca(verm=1))
    # the tail's plume
    out += pluma([(-.585, .545, 0), (-.520, .600, 0), (-.450, .600, 0), (-.420, .545, 0)], .034, True); return out


def _base_grifo():
    """What it lies on: a low slab of alabaster with this people's running spiral."""
    ESP = espirais(256, 1.0, voltas=1.15, fio=.042)
    def rp(fc, a, b):
        if fc not in 'xXzZ': return 0 * a, {}
        k = np.abs(b) < .027; e, o, l = [le_img(I, a / .054, np.clip(b / .054 + .5, 0, 1), 1.0, 1.0) * k for I in ESP]; return np.where(k, -.004 + .0055 * e + .006 * o + .003 * l, 0), dict(verm=k * 1.0 * (e < .06), creme=passo(.06, .14, e) * (o < .04), ouro=passo(.03, .07, o))
    return Peca('laje', f.caixa_alta(1.38, .078, .27, .006, .0016, rp, max_n=1700), f.fecha_normais(f.caixa(1.38, .078, .27, .006, faces='xXYzZ'), 50), [mat(t=(-.01, .039, 0))], id=1, peso=.9, gaiola=.009, modelo='grifo')


def linhas_gruta(n=1200):
    """The grotto's two lines (its opening and its outside), from the floor up to the middle of its top, each waved like water-worn rock."""
    a = f.suave([(.860, 0), (.880, .60), (.850, 1.30), (.880, 2.05), (.800, 2.75), (.560, 3.28), (.260, 3.555), (0, 3.58)], n); b = f.suave([(1.255, 0), (1.250, .60), (1.235, 1.30), (1.250, 2.10), (1.185, 2.95), (.870, 3.72), (.420, 4.10), (0, 4.13)], n); s = np.linspace(0, 1, n)
    def ond(c, amp, k, fase): T_ = nrm(np.gradient(c, axis=0)); N = np.stack([T_[:, 1], -T_[:, 0]], 1); x = s * k + fase + .10 * np.sin(s * 11 + fase * 5); w = amp * (np.sin(x * TAU) + .22 * np.sin(x * 2 * TAU + 1.0)) * passo(1, .93, s); return c + N * w[:, None]  # (broad round lobes, the hollow of one line under the swell of the other: it never pinches)
    return ond(a, .042, 5.0, .10), ond(b, .062, 5.0, .22)


def _gruta(tam):
    ns, nt = (3000, 420) if tam > 1024 else (1800, 260); I, O = linhas_gruta(ns); s = np.linspace(0, 1, ns); L_ = 4.75; t_ = np.linspace(0, 1, nt); S, Tt = np.meshgrid(s, t_, indexing='ij'); q = Tt + (.055 * np.sin((S * 6.0 + .25 * Tt) * TAU + 1.3) + .018 * np.sin((S * 14.5 + .7) * TAU + 3 * Tt)) * np.sin(Tt * math.pi) * passo(1, .95, S)
    # the strata: worn rounds, stepping up to the third and down again; the thin ones gold
    B = [(0, .060, 'ouro', .072), (.060, .235, 'verm', .080), (.235, .262, 'preto', .092), (.262, .470, 'creme', .104), (.470, .515, 'ouro', .114), (.515, .930, 'azul', .096), (.930, 1.0, 'ouro', .066)]; H = np.zeros_like(q); M = {k: np.zeros_like(q) for k in ('ouro', 'azul', 'creme', 'verm', 'preto', 'ocre')}
    for a, b, c, h in B:
        k = (q >= a) & (q < b) if b < 1 else q >= a; v = (q - a) / (b - a); lar = b - a; est = .5 + .5 * np.cos((v * max(1, round(lar / .045))) * TAU + 1.5 * np.sin(S * 60)); H = np.where(k, h - .012 * np.clip(lar / .16, .3, 1) * (1 - np.sqrt(np.clip(1 - (2 * v - 1) ** 4, 0, 1))) + .0022 * est * (lar > .1), H); M[c] = np.where(k, 1, M[c])
    XY = I[:, None] + (O - I)[:, None] * t_[None, :, None]; ro, _ = rosa(256, 10)
    for i, s0 in enumerate(np.linspace(.055, .945, 9)):  # (flowers set in the blue, where the rock swells: one large, two buds by it)
        j = int(s0 * (ns - 1)); tg = nrm(XY[min(j + 9, ns - 1), nt // 2] - XY[j - 9, nt // 2])
        for ds, tt_, rq in ((0, .725, .056), (.125, .660 + .06 * (i % 2), .023), (-.125, .740 - .06 * (i % 2), .023)):
            jj = int(np.clip(j + ds / L_ * ns, 4, ns - 5)); c = XY[jj, int(tt_ * nt)]; d = XY - c; m = np.hypot(d[..., 0], d[..., 1]) < rq; e = le_img(ro, d[..., 0] / rq * .49 + .5, d[..., 1] / rq * .49 + .5, 1.0, 1.0, False) * m; rd = np.hypot(d[..., 0], d[..., 1]) / rq; k = e > .04; H = np.where(k, .098 + .30 * rq * e, H); M['azul'] = np.where(k, 0, M['azul']); M['ouro'] = np.where(k, rd < .38, M['ouro']); M['creme'] = np.where(k, rd >= .38, M['creme'])
    H = nd.gaussian_filter(H, (1.0, 1.0)); P = np.stack([I[:, None, 0] + (O - I)[:, None, 0] * t_[None], I[:, None, 1] + (O - I)[:, None, 1] * t_[None], H], -1); lar_ = .42; uv = np.stack([S * L_, Tt * lar_ + .10], -1)
    def saia(P, uv, M=None):  # (its two edges turned back to the wall)
        P2 = np.concatenate([P[:, :1] * [1, 1, 0] + [0, 0, -.004], P, P[:, -1:] * [1, 1, 0] + [0, 0, -.004]], 1); U2 = np.concatenate([uv[:, :1] - [0, .075], uv, uv[:, -1:] + [0, .065]], 1); return P2, U2, None if M is None else {k: np.concatenate([v[:, :1], v, v[:, -1:]], 1).ravel() for k, v in M.items()}
    P2, U2, M2 = saia(P, uv, M); i0 = np.linspace(0, 1, 9)[1:-1, None, None]; al = f.grade(np.concatenate([P2[:, :1] * (1 - 0)] + [P2[:, :1] + (P2[:, 1:2] - P2[:, :1]) * k for k in np.linspace(0, 1, 14)[1:-1]] + [P2[:, 1:-1]] + [P2[:, -2:-1] + (P2[:, -1:] - P2[:, -2:-1]) * k for k in np.linspace(0, 1, 14)[1:-1]] + [P2[:, -1:]], 1), vira=True, A={k: np.concatenate([np.repeat(v[:, :1], 13, 1), v, np.repeat(v[:, -1:], 13, 1)], 1).ravel() for k, v in M.items()})
    ks = np.unique(np.concatenate([np.linspace(0, ns - 1, 84)]).astype(int)); kt = np.round(np.array([0, .10, .30, .48, .66, .88, 1.0]) * (nt - 1)).astype(int); Hs = nd.gaussian_filter(H, (6, 5)); PL = P.copy(); PL[..., 2] = Hs; Pl, Ul, _ = saia(PL[np.ix_(ks, kt)], uv[np.ix_(ks, kt)]); lv = f.grade(Pl, vira=True, uv=Ul)
    if (lv.normais()[:, 2] > 0).mean() < .5: lv.F = lv.F[:, ::-1]; al.F = al.F[:, ::-1]
    return Peca('gruta', al, f.fecha_normais(lv, 55), [np.eye(4), f.ESPELHO], id=5, peso=.55, gaiola=.030, modelo='gruta')


def _fera(tam):
    t0 = time.time(); alta = _grifo(tam); print('  grifo em barro %.0f s' % (time.time() - t0), flush=True); a = f.junta(*alta); lv = f.leve_de(a, 5700, .0042 if tam > 1024 else .006, angulo=64, peso=lambda V: np.where((V[:, 0] > .30) & (V[:, 1] > .82), .22, np.where(V[:, 0] < -.52, .45, np.where((V[:, 1] > .60), .9, np.where(V[:, 1] < .12, .9, .8))))); M = mat(t=(0, .070, 0)); p = [Peca('grifo', a, lv, [M], id=2, gaiola=.014, modelo='grifo', peso=1.15), _base_grifo(), _gruta(tam)]; print('  %.0f s' % (time.time() - t0), flush=True); dens = f.empacota(p, tam, 6); print('  densidade %.0f' % dens, {q.nome: len(q.leve.tri()) * len(q.vezes) for q in p}, flush=True); return p, f.grava(p, tam, MAS, ao_longe=.35, ao_perto=.02), dens


@feito
def fera(tam=0):
    p, m, dens = assado('fera', lambda: _fera(tam or TAM or 2048)); T = t.Tela(m, dens); ou = T['ouro']; P = T.P; g = T.id(2); T.poe(gesso(T, 2)); T.poe(esmalte(T, '#e6d3ae', .50, 9, .5, gasto=.08, sob='#cdb48a'), g); dor = passo(.30, .46, P[..., 1]) * passo(.25, -.1, P[..., 0]) * g; T.cor = t.mist(T.cor, T.cor * F32([.86, .62, .42]), dor * .55 * (.6 + .8 * (t.ruido(P, .10, 4, 3) - .3)))  # (its coat: cream, warmed along the back)
    lo = (P - CAB[:3, 3].astype(F32)) @ CAB[:3, :3].astype(F32) / F32(1.24 ** 2); ou = np.maximum(ou, passo(.0655, .0670, lo[..., 2] - .10 * lo[..., 1] + .004 * np.sin(lo[..., 1] * 90)) * (np.abs(lo[..., 0]) < .06) * (lo[..., 2] < .16) * (np.abs(lo[..., 1]) < .09) * g)
    on, _, bo, az, tp = escama(P); on, bo, az = [v.astype(F32) * g * (1 - np.clip(T['preto'] + T['azul'] + T['verm'] + T['creme'] + ou, 0, 1)) for v in (on, bo, az)]; ou = np.maximum(ou, bo); T.poe(esmalte(T, K['azul'], .48, 21, .55, gasto=.12, sob='#d8c7a8'), az)
    for mk, c, r in (('verm', K['vermelho'], .50), ('azul', K['azul'], .48), ('creme', K['creme'], .5), ('ocre', K['ocre'], .55), ('preto', '#1d1918', .34)): T.poe(esmalte(T, c, r, 5, .55, gasto=.07, sob='#d8c7a8'), T.sob(T[mk], ou))
    T.suja('#3a281c', .85, .12, np.where(ou > .5, .25, 1)); T.gasta(.40, 1.08); T.poe(t.ouro(T, rug=.29, falha=.03), ou); tex = T.fim(ao=.95); gr = [q for q in p if q.modelo == 'grifo']
    def outro(l): V, N, U, F = l; return V * [-1, 1, 1], N * [-1, 1, 1], U, np.asarray(F).reshape(-1, 3)[:, ::-1]  # (the one that looks the other way, the same pictures)
    a = f.lods(gr); guarda('fera', dict(fera=dict(t=tex)), {'grifo': a, 'grifo-esq': [outro(q) for q in a], 'moldura-gruta': dict(lods=f.lods([q for q in p if q.modelo == 'gruta']), anc=dict(campo=(0, 1.80, .02)))})


if __name__ == '__main__': A.main()
