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

A = Atelie('classico', herois=('trono',), Q=dict(trono=dict(a=50, n=40, o=58), coluna=dict(a=48, n=40, o=56), fera=dict(a=50, n=42, o=58)), relevo=dict(trono=.5, coluna=.5, fera=.5))
feito, assado, guarda = A.feito, A.assado, A.guarda
q_ = math.pi / 2; TAM = int(os.environ.get('TAM', 0)); F32 = np.float32
E = lambda c, r, k=0.0, R=None: u(f.Ellipsoid(v3(*c), r, R), k)
TB = lambda p, r, k=0.0, **q: u(f.Tubo(p, r, **q), k)


# ------------------------------ the drawings of this people ------------------------------
def espirais(h=256, P=1.0, R=.36, voltas=1.75, fio=.050, r0=.105):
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
R0, R1, HF = .360, .450, 6.9; FU = .23; NC = 14  # (the shaft's radius at its foot and at its head, the height it is drawn at; its strip in the picture; the coils round a band)
def raio(y): return R0 + (R1 - R0) * np.clip(np.asarray(y, float) / HF, 0, 1) ** 1.15
LINHAS = (0, 1.4, 3.2, 5.2, 6.9)


def fuste_leve(rows, seg):
    aa = np.linspace(-q_, q_, seg + 1); X, Y = np.meshgrid(aa, np.asarray(rows, float), indexing='ij'); r = raio(Y); m = f.grade(np.stack([r * np.sin(X), Y, r * np.cos(X)], -1), uv=np.stack([(X + q_) * .4, Y], -1)); m.N = nrm(np.stack([np.sin(X), 0 * X - .013, np.cos(X)], -1)).reshape(-1, 3); return m


def enxo(X, Y):
    """The trunk dressed by the adze: long shallow scallops, no two alike, that only the light along the shaft tells. Metres."""
    rs = np.random.default_rng(5); nx = 11; tb = rs.random((64, 24)); d = 0
    c = X / math.pi * nx; i = np.floor(c); fx = c - i - .5; fa = tb[((i % nx) * 5 % 64).astype(int), 0]; yy = Y / .46 + fa * 3 + .35 * np.sin(Y * 1.7 + fa * 9); j = np.floor(yy); fy = yy - j - .5; pr = tb[((i % nx) * 5 % 64).astype(int), (j % 23).astype(int) + 1]; return -(.0021 + .0016 * pr) * (1 - (2 * fx) ** 2) * (1 - .55 * (2 * fy) ** 4) + .0006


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
    ha = .645; ya, yb = .802, HC; ro, rr = rosa(); Q = [(.50, ya), (ha - .030, ya), (ha - .030, ya + .020), (ha - .012, ya + .024), (ha, ya + .036), (ha, yb - .030), (ha - .003, yb - .004), (ha - .010, yb)]; Qd = np.concatenate([f.reparte(Q[a:a + 2], n)[1 if a else 0:] for a, n in ((0, 130), (1, 20), (2, 20), (3, 16), (4, 170), (5, 26), (6, 8))])
    def ra(X, S, Z, Y):
        la = (Y > ya + .050) & (Y < yb - .036); v = (Y - (ya + .053)) / (yb - .039 - ya - .053); hv = yb - .039 - ya - .053; c = X / .1595; cx = (c + .5) % 1 - .5; ok = la & (np.abs(c) < 4.0); xr = cx * .1595 / hv; rs = le_img(ro, xr + .5, np.clip(v, 0, 1), 1.0, 1.0, False) * ok * (np.abs(xr) < .5); rd = np.hypot(xr, v - .5) * ok + (1 - ok) * 9; fi = ((Y > ya + .0345) & (Y < ya + .050) | (Y > yb - .0345)) & (Z > ha - .012); de = rs * .013
        so = (Y < ya + .001) & (Z < ha - .034); ax = np.abs(X); co = ha - .040; e = np.zeros_like(X); al = np.zeros_like(X)  # (under it, a lily to each corner, half on each side of the mitre)
        for an, L, w_ in ((0, .215, .085), (.52, .165, .070), (-.52, .165, .070)):
            ux, uz = (ax + Z) / math.sqrt(2) - (co * math.sqrt(2) - .235), (ax - Z) / math.sqrt(2); d_, tt, b = f._petala(uz, ux, 0, 0, an, L, w_, .55); q = f.domo(d_, .016) * (.7 + .3 * tt) - .4 * np.exp(-(b / .005) ** 2) * (d_ > .004); e = np.where(so & (d_ > 0), np.maximum(e, q), e)
        bs = so & (np.abs(Z - (ha - .046)) < .006); de = de + e * .010 + .004 * bs
        return de, dict(ouro=np.maximum.reduce([fi * 1.0, passo(.12, .2, e), bs * 1.0, ((rd < .19) | ((rd > .40) & (rs > .03))) * (rs > .02) * 1.0]), creme=(rs > .04) * 1.0, azul=1 + 0 * X, preto=0 * X)
    lv = [(.50, ya), (ha - .030, ya), (ha - .030, ya + .020), (ha, ya + .036), (ha, yb - .030), (ha - .010, yb)]; p.append(Peca('abaco', mitra(Qd, 1150, ra), f.fecha_normais(mitra(lv, 2), 34), f.giros(4), id=2, gaiola=.016, modelo='capitel')); return p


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
    aa = np.linspace(-q_ - .03, q_ + .03, 620); ys = np.linspace(0, HF, 2300); X, Y = np.meshgrid(aa, ys, indexing='ij'); r = raio(Y) + enxo((X + q_) % math.pi, Y); fu = Peca('fuste', f.grade(np.stack([r * np.sin(X), Y, r * np.cos(X)], -1)), fuste_leve(LINHAS, 20), f.giros(2), id=9, gaiola=.012, lugar=(0, 0, FU, 1), modelo='fuste')
    outras = base + cap + pil[1:]; dens = f.empacota(outras, tam, 5, (FU + .010, 0, 1, 1)); f.empacota([fu], tam); print('  densidade %.0f pontos/m' % dens, {q.nome: len(q.leve.tri()) * len(q.vezes) for q in [fu, *outras]}, flush=True); m = f.grava([fu, *outras], tam, MAS, ao_longe=.35); return dict(base=base, cap=cap, pil=pil), m, dens


def rajada(T, s=0):
    """The streaked stone of a column's foot: bands of green-grey, rose and cream folded in its bed, polished by feet."""
    P = T.P; w = np.stack([t.ruido(P, .30, s + 1 + k, 3) for k in range(3)], -1) - .5; q = P + w * F32(.16); b = q @ F32([.42, 1.0, .30]); e = b / .052 + 1.6 * (t.ruido(P, .22, s + 4, 3) - .5); i = np.floor(e); h = np.modf(np.abs(np.sin(i * 12.9898) * 43758.5453))[0].astype(F32); g = e - i; bo = passo(0, .16, g) * passo(1, .84, g); cs = np.stack([t.lin(c) for c in ('#5d655d', '#8d8a84', '#cdbfa6', '#9a6d5c', '#474c47', '#b3a48c')]); c = cs[(h * 6).astype(int) % 6]; pr = cs[(np.modf(np.abs(np.sin((i - 1) * 12.9898) * 43758.5453))[0] * 6).astype(int) % 6]; c = c * bo[..., None] + (1 - bo[..., None]) * (c + pr) * .5
    c = c * (1 + .35 * (t.ruido(q, .02, s + 6, 3)[..., None] - .5)) * (1 + .25 * (t.ruido(P, .15, s + 5, 2)[..., None] - .5)); v = t.veio(P, .16, s + 7, .035); c = t.mist(c, t.lin('#e2d8c6') * .9, v * .55); return c.astype(F32), .34 + .12 * (t.ruido(P, .07, s + 8, 3) - .5), 0.0, 0.0


def esmalte(T, cor, rug=.44, s=0, escuro=.55, fibra=0.0, gasto=.18, sob='#8a6a4c'):
    """Earth paint rubbed with wax: its tone moves under the brush, it is deep in the hollows and worn where hands and cloths pass."""
    P = T.P; n = t.ruido(P, .16, s, 4); b = t.ruido(P, .010, s + 1, 2, estica=((0, 1, 0), 9)); c = t.lin(cor) * (1 + (n[..., None] - .5) * F32([.42, .55, .55])) * (1 + (b[..., None] - .5) * .22); c = c * (1 - escuro * T.fundo[..., None]); w = passo(.52, .72, T.aresta * .8 + .55 * t.ruido(P, .035, s + 2, 4) * passo(.35, .7, t.ruido(P, .22, s + 3, 2))) * gasto * 2.2; c = t.mist(c, t.lin(sob) * (.8 + .4 * n[..., None]), np.clip(w, 0, .8)); return c.astype(F32), rug + .16 * (n - .5) + .10 * w + .14 * T.fundo, 0.0, (b - .5) * F32(.00016)


def gesso(T, s=0, base='#e9dfcd', rug=.46):
    """Alabaster of gypsum: warm milk with clouds in it, broad soft bands of honey, thin grey threads; light seems to go in a little way."""
    P = T.P; w = np.stack([t.ruido(P, .40, s + 1 + k, 3) for k in range(3)], -1) - .5; q = P + w * F32(.22); n = t.ruido(q, .20, s + 4, 4); fa = t.ruido(q * F32([1, 2.6, 1]), .26, s + 5, 3); c = t.lin(base) * F32(.96) * (1 + (n[..., None] - .5) * .16); c = t.mist(c, t.lin('#cfa878'), passo(.50, .74, fa) * .42); c = t.mist(c, t.lin('#f1e9da') * .92, passo(.44, .28, fa) * .5); v = np.abs(t.ruido(q + 4.0, .34, s + 7, 3) - .5); c = t.mist(c, t.lin('#9c8b78'), passo(.020, .004, v) * passo(.42, .62, t.ruido(P, .5, s + 8, 2)) * .6); g = np.clip(T.fundo + (1 - T.AO) * .3, 0, 1); c = c * (1 - g[..., None] * F32([.30, .42, .54])); c = c * (1 - .07 * (t.ruido(P, .008, s + 9, 2)[..., None] - .5)); return c.astype(F32), rug + .12 * (t.ruido(P, .08, s + 6, 3) - .5) + .12 * T.fundo, 0.0, (t.ruido(P, .018, s + 10, 2) - .5) * F32(.0002)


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
    v = esmalte(T, K['vermelho'], .40, 7, .4, gasto=.0); fe = np.abs(t.ruido(P, .055, 9, 2, estica=((0, 1, 0), 22)) - .5); fe = passo(.010, .003, fe) * passo(.52, .66, t.ruido(P, .5, 10, 2)); alt = P[..., 1] - 5; tom = t.ruido(P, .9, 12, 3, estica=((0, 1, 0), 3)); c = np.asarray(v[0]) * (1 + (tom[..., None] - .5) * F32([.35, .5, .5])) * (1 - .62 * fe[..., None]); us = passo(1.5, .1, alt) * passo(.50, .68, t.ruido(P, .10, 13, 4)); c = t.mist(c, t.lin('#7c4a35'), us * .45); T.poe((c, v[1] + .20 * fe + .12 * us, 0.0, v[3] - fe * F32(.0012)), fu)
    T.suja('#2a1d16', .75, .12, np.where(ou > .5, .25, 1)); T.gasta(.35, 1.12, mask=1 - co); T.poe(t.ouro(T, rug=.30, falha=.03), ou); tex = T.fim(ao=.95)
    def fmod(rows, sg): a = f.junta(*[fuste_leve(rows, sg).move(M) for M in f.giros(2)]); a.uv = a.uv * [FU / (math.pi * .4), 1 / HF]; a.V[:, 1] /= HF; a.N = nrm(a.N * [1, HF, 1]); return a.V, a.N, a.uv, a.tri()
    guarda('coluna', dict(coluna=dict(t=tex)), {'coluna-base': f.lods(d['base']), 'coluna-fuste': [fmod(LINHAS, 20), fmod((0, 6.9), 10)], 'coluna-capitel': f.lods(d['cap']), 'pilar-cones': f.lods(d['pil'])})


if __name__ == '__main__': A.main()
