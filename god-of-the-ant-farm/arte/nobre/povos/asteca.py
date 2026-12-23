# asteca: the Aztec noble pieces of the hall of power — «o jaguar e as plumas» (planos/vitrine.md §9): the feathered serpent that is
# a pillar (its open-mouthed head at the foot, its body of plumes the shaft, its rattle bent into the capital), the warriors' pillar,
# the woven throne under its crest, the fan of plumes behind it, the small heads that end the steps' balustrade. The machine is
# atelie.py's; how a piece is made: arte/nobre/LEIA.md. What is drawn flat on them: asteca_canon.py.
#   NOBRE_RASCUNHO=/tmp/x VENV/bin/python arte/nobre/povos/asteca.py serpente [pilar trono] [ver] [tinta] [tam=512]
#   … asteca.py pacote | mais
import math, os, sys, time
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.dirname(AQUI)]
import forma as f, tinta as t
from scipy import ndimage as nd
from forma import Peca, TAU, mat, rot_x, rot_y, rot_z, v3, u, tira, corta, passo
from atelie import Atelie
from cores import ASTECA as K

TAM = next((int(a[4:]) for a in sys.argv if a.startswith('tam=')), 0); sys.argv = [a for a in sys.argv if not a.startswith('tam=')]
A = Atelie('asteca', herois=('trono',), Q0=dict(a=27, n=27, o=34), relevo=dict(trono=1.5, serpente=1.6, pilar=1.5, leque=1.6))  # (a point is a millimetre and a half: the relief smoothed by a little more than one weighs half and shows the same)
feito, assado, guarda = A.feito, A.assado, A.guarda
VERM, REBOCO, TURQ, OURO, OCRE, PLUMA, AZUL, PRETO, CEDRO, PEDRA, ROSA, JUNCO, BARRO = (K[k] for k in ('vermelho', 'reboco', 'turquesa', 'ouro', 'ocre', 'pluma', 'azul', 'preto', 'cedro', 'pedra', 'rosa', 'junco', 'barro'))
MASC = ('r', 'g', 'b', 'pt', 'ou')  # (a colour, how much of it is paint, how much is gold: what the oven carries from the sculpture to the painter)
E3 = lambda p, r, k=0.0, R=None: u(f.Ellipsoid(v3(*p), r, R), k)
T3 = lambda p, r, k=0.0, **q: u(f.Tubo(p, r, **q), k)
C3 = lambda a, b, ra, rb, k=0.0: u(f.RoundCone(v3(*a), v3(*b), ra, rb), k)
B3 = lambda c, h, r, k=0.0, R=None: u(f.RBox(v3(*c), tuple(q - r for q in h), r, R), k)  # (h: half its sides, the round of its edges within them)


# ------------------------------ colour on the sculpture ------------------------------
def cor(m, c, onde=1.0, ouro=0.0):
    """The points of m where `onde` (0..1) painted c — or gold."""
    k = np.broadcast_to(np.asarray(onde, np.float32), (len(m.V),)); q = t.lin(c)
    for n, v in zip('rgb', q): m.A[n] = m.A.get(n, np.zeros(len(m.V), np.float32)) * (1 - k) + v * k
    m.A['pt'] = m.A.get('pt', np.zeros(len(m.V), np.float32)) * (1 - k) + (1 - ouro) * k; m.A['ou'] = m.A.get('ou', np.zeros(len(m.V), np.float32)) * (1 - k) + ouro * k; return m


def por_grupo(m, grupos):
    """Each point takes the colour of the clay nearest to it: grupos [(prims, colour or 'ouro', how much nearer it is taken to be)]."""
    D = np.stack([f.campo(p, m.V) - g for p, _, g in grupos]); i = D.argmin(0)
    for k, (_, c, _) in enumerate(grupos): cor(m, OURO if c == 'ouro' else c, i == k, float(c == 'ouro'))
    return m


def meia(m):
    """The half at x ≥ 0 of a light shape, cut clean on the middle: the other is its mirror and reads the same picture."""
    V, T = m.V.copy(), m.tri(); V[np.abs(V[:, 0]) < 4e-4, 0] = 0; d = V[T][..., 0]; out = [T[(d >= 0).all(1) & (d > 0).any(1)]]; novo = {}; Vs = list(V)
    def meio(i, j):
        k = (min(i, j), max(i, j))
        if k not in novo: a, b = V[i], V[j]; q = a + (b - a) * (a[0] / (a[0] - b[0])); q[0] = 0; novo[k] = len(Vs); Vs.append(q)
        return novo[k]
    for tr in T[(d > 0).any(1) & (d < 0).any(1)]:  # (the triangles the middle crosses, cut)
        pol = []
        for i, j in zip(tr, np.roll(tr, -1)):
            if V[i, 0] >= 0: pol.append(i)
            if V[i, 0] * V[j, 0] < 0: pol.append(meio(i, j))
        out += [np.array([[pol[0], pol[q], pol[q + 1]]]) for q in range(1, len(pol) - 1)]
    return f.limpa(f.Malha(np.array(Vs), np.concatenate(out)), 1e-9)
DOIS = [np.eye(4), f.ESPELHO]


# ------------------------------ a plume ------------------------------
def pluma(C, N, w, cores=(PLUMA, TURQ, REBOCO), esp=.012, n=(70, 25), olho=.80, onda=0, farpa=.0011, camba=.10, base=.42, seed=0, ouro=False):
    """A plume laid along the line C with its face toward N, w wide: the rib, the barbs combed out of it, its vane parted here and there, its
    end round with another colour. cores: the vane, its end, the line between them. Closed (its back a smooth copy, esp under it)."""
    C = f.reparte(np.asarray(C, float), n[0]); N = np.asarray(N, float); N = np.broadcast_to(N, (n[0], 3)) if N.ndim == 1 else np.stack([np.interp(np.linspace(0, 1, n[0]), np.linspace(0, 1, len(N)), N[:, k]) for k in range(3)], 1)
    L = np.linalg.norm(np.diff(C, axis=0), axis=1).sum(); T = f.nrm(np.gradient(C, axis=0)); B = f.nrm(np.cross(T, N)); N = np.cross(B, T); s = np.linspace(-1, 1, n[1]); tt = np.linspace(0, 1, n[0]); Tt, S = np.meshgrid(tt, s, indexing='ij'); g = np.random.default_rng(400 + seed)
    la = (base + (1 - base) * passo(0, .45, tt)) * np.clip(1 - (np.clip(tt - .74, 0, 1) / .26) ** 2.1, 0, 1); la = np.maximum(la, .02)
    La = np.stack([la, la], 1)
    for lado in (0, 1):
        for x in g.uniform(.25, .82, 2): La[:, lado] *= 1 - .22 * np.clip(1 - np.abs(tt - x) / .035, 0, 1) * (tt < x + .006)  # (a place where the barbs parted)
    Lx = np.where(S < 0, La[:, :1], La[:, 1:]); a = np.abs(S); d = Tt * L - a * Lx * w * .5 * 1.25; fa = np.abs(np.sin(d / max(.0052, w * .055) * math.pi)) ** .6
    h = camba * w * (1 - a ** 2.2) + farpa * fa * (a > .10) * (1 - .5 * a) + .055 * w * np.exp(-(S / .085) ** 2) * (1 - .75 * Tt) - farpa
    P = C[:, None] + B[:, None] * (S * Lx * w / 2)[..., None] + N[:, None] * h[..., None]; Q = C[:, None] + B[:, None] * (S * Lx * w / 2 * .985)[..., None] - N[:, None] * (esp * (1 - a ** 3) * (1 - .4 * Tt) + .0008)[..., None]
    m = f.grade(np.concatenate([P, Q[:, ::-1]], 1), fecha_v=True, vira=True); K2 = lambda X: np.concatenate([X, X[:, ::-1]], 1).ravel(); tz = K2(Tt + .05 * (1 - a ** 2) * 0 - .06 * a ** 2); az = K2(a); fz = K2(fa)
    cor(m, cores[0], 1.0, float(ouro)); cor(m, cores[1], tz > olho); cor(m, cores[2], np.abs(tz - olho) < .016 + .004 / max(L, .05)); cor(m, '#c09a52', (az < .070) & (tz < .93))
    if m.normais()[len(P) * 0 + n[1] // 2 + (n[0] // 2) * 2 * n[1]] @ N[n[0] // 2] < 0: m.F = m.F[:, ::-1]
    return m


def pena_peca(nome, L, w, cores, id, curl=.16, cai=.05, peso=1.0, modelo='', semente=0, **q):
    """A plume as a piece of its own, standing from the origin up +Y, its face to +Z, its end curling toward its face: cut once at full
    size, set in place a hundred times (pousa). Its light one: five lengths of a flat roof, closed behind; from afar, two."""
    C = lambda s_: np.stack([0 * s_, L * (s_ - .10 * s_ ** 6), L * (curl * s_ ** 2.6)], -1); tt = np.linspace(0, 1, 60); al = pluma(C(tt), (0, 0, 1.), w, cores, esp=.016, n=(150, 41), camba=.11, farpa=.0014, seed=semente, **q)
    la = lambda s_: np.maximum((.42 + .58 * passo(0, .45, s_)) * np.clip(1 - (np.clip(s_ - .74, 0, 1) / .26) ** 2.1, 0, 1), .02)
    def leve(ts, costas=True):
        ts = np.array(ts, float); c = C(ts); e = 1e-3; T = f.nrm(C(np.minimum(ts + e, 1)) - C(np.maximum(ts - e, 0))); N = np.stack([0 * ts, -T[:, 2], T[:, 1]], 1); x = la(ts) * w / 2 * 1.03; v = ts * L; P = np.stack([c + N * .000 - [1, 0, 0] * x[:, None], c + N * (.135 * w * np.minimum(1, x / (w * .25)))[:, None], c + [1, 0, 0] * x[:, None]], 1); fr = f.grade(P, uv=np.stack([np.stack([-x, 0 * x, x], 1), np.stack([v] * 3, 1)], -1))
        if fr.normais()[len(ts) // 2 * 3 + 1] @ [0, 0, 1] < 0: fr.F = fr.F[:, ::-1]
        if not costas: return fr
        Q = np.stack([c - N * .012 - [1, 0, 0] * x[:, None], c - N * .012 + [1, 0, 0] * x[:, None]], 1); tr_ = f.grade(Q, uv=np.stack([np.stack([-x, x], 1) * .5 + w * 1.2, np.stack([v] * 2, 1) * .5], -1))  # (half the picture: it is seen from the side at most)
        if tr_.normais()[len(ts)] @ [0, 0, 1] > 0: tr_.F = tr_.F[:, ::-1]
        return f.junta(f.fecha_normais(fr, 80), f.fecha_normais(tr_, 80))
    t5 = [0, .34, .68, .88, 1.]; return Peca(nome, al, leve(t5), [], id=id, gaiola=max(.014, .13 * w), peso=peso, modelo=modelo).de_longe(leve([0, .68, .88, 1.], False))


def pousa(p, d, n, s=1.0, la=1.0, abre=0.0):
    """The matrix of a plume set at p, growing along d, its face toward n, leaning toward its face by abre; s its length, la its width."""
    d, n = f.nrm(np.asarray(d, float)), np.asarray(n, float); n = f.nrm(n - d * (n @ d)); y = d * math.cos(abre) + n * math.sin(abre); z = n * math.cos(abre) - d * math.sin(abre); x = np.cross(y, z); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x * s * la, y * s, z * s, p; return M


# ------------------------------ the pillar's body: belly plates in front, plumes round it, the discs ------------------------------
MOD, MEIO, CANTO = 1.25, .440, .165          # (one length of the body, repeated; half its side; the round of its corners)
_r = MEIO - CANTO; WF = 4 * _r + math.pi * CANTO   # (half its round, unrolled: from the middle of the front, by a side, to the middle of the back)
def secao(x):
    """The body's section at x metres from the middle of the front (0..WF): the point (x, z) and the way out."""
    x = np.asarray(x, float); q = math.pi / 2 * CANTO; s1, s2, s3, s4 = _r, _r + q, 3 * _r + q, 3 * _r + 2 * q; a = np.clip((x - s1) / q, 0, 1) * math.pi / 2 + np.clip((x - s3) / q, 0, 1) * math.pi / 2; n = np.stack([np.sin(a), np.cos(a)], -1)
    c = np.stack([np.clip(x, 0, _r), _r - np.clip(x - s2, 0, 2 * _r)], -1); c[..., 0] -= np.clip(x - s4, 0, _r); return c + n * CANTO, n


def corpo(ppm=900, mod=MOD):
    """The sheet of that round: (height, colour, gold) — rows of plumes, each lying over the root of the next away from the head."""
    W, H = int(WF * ppm), int(mod * ppm); X, Y = np.meshgrid((np.arange(W) + .5) / W * WF, (np.arange(H) + .5) / H * mod); z = np.zeros((H, W), np.float32); c = np.zeros((H, W, 3), np.float32) + t.lin('#0b2a1f'); o = np.zeros((H, W), np.float32)
    # (long plumes, no two of a length nor of quite one green, so that no row of them reads as a course of tiles)
    xb, nr, nc = .235, 5, 11; dy = mod / nr; x0 = xb + .040; dx = (WF - x0) / nc; L_, w = .70, dx * 1.42; g = np.random.default_rng(7); tom = g.uniform(.72, 1.22, (nr, nc + 2)); comp = g.choice((.70, .86, 1.0), (nr, nc + 2)); sobe = g.uniform(-.050, .050, (nr, nc + 2)); verdes = [t.lin(q) for q in ('#2a6149', '#35664b', '#275a52', '#4a6d48', '#2b5a40')]; qual = g.integers(0, 5, (nr, nc + 2)); pontas = [t.lin(q) for q in ('#3f847c', '#3d6286', '#3f847c', '#b99a55')]
    for j in range(-3, nr):
        jj = j % nr
        for k in range(nc + 1):
            L = L_ * comp[jj, k]; y0 = j * dy + sobe[jj, k] + (L_ - L); fila = (verdes[qual[jj, k]], pontas[(qual[jj, k] + k) % 4 if (k * 3 + jj) % 4 == 0 else jj % 3], '#10291f'); cx = x0 + (k + .5 * (jj % 2 == 0)) * dx; i0, i1 = max(0, int((cx - w) / WF * W)), min(W, int((cx + w) / WF * W) + 1); s_ = (slice(max(0, int(y0 * ppm)), max(0, min(H, int((y0 + L) * ppm) + 1))), slice(i0, i1))
            tt, x = (Y[s_] - y0) / L, X[s_] - cx
            if tt.size == 0: continue
            la = w / 2 * (.62 + .38 * passo(0, .5, tt)) * np.sqrt(np.clip(1 - (np.clip(tt - .74, 0, 1) / .26) ** 1.7, 0, 1)); la = la * (1 - .16 * np.clip(1 - np.abs(tt - .70 - .05 * ((k * 7 + jj * 3) % 5 - 2)) / .02, 0, 1) * (np.sign(x) == (1 if (k + jj) % 2 else -1))); a = np.abs(x) / np.maximum(la, 1e-4); ok = (a < 1) & (tt > 0) & (tt < 1)
            fa = np.abs(np.sin((tt * L - np.abs(x) * 1.2) / .0088 * math.pi)) ** .7; h = .003 + .038 * tt * (.8 + .4 * comp[jj, k]) + .014 * (1 - np.clip(a, 0, 1) ** 2.4) + .0014 * fa * (a > .09) + .0042 * np.exp(-(x / (.0045)) ** 2) * (1 - .6 * tt); q = ok & (h > z[s_]); zz = z[s_]; zz[q] = h[q]; tc = tt - .05 * a ** 2 * 1.2; cc = c[s_]; oo = o[s_]
            v = np.where((tc > .875)[..., None], fila[1], fila[0] * tom[jj, k]); v = np.where((np.abs(tc - .865) < .012)[..., None], t.lin(fila[2]), v); v = v * (.42 + .58 * passo(.42, .66, tt))[..., None]; v = np.where(((a > .74) & (tc <= .895))[..., None], t.lin('#6f9b7c') * (.55 + .45 * passo(.60, .78, tt))[..., None], v); v = np.where((np.abs(x) < .0028)[..., None], t.lin('#0f3a29'), v) * (.80 + .25 * fa[..., None]) * (1 - .30 * np.clip(a, 0, 1)[..., None] ** 3); cc[q] = v[q]; oo[q] = 0
    # the belly: broad plates one over the other, each with its red lip
    nb = 9; h_ = mod / nb; v = Y / h_ + .16 * (X / xb) ** 2; k = v % 1; b = X < xb; zb = .006 + .026 * k ** .8 * np.clip((1 - k) / .07, 0, 1) ** .5 - .012 * (X / xb) ** 2; c[b] = np.where((k > .80)[..., None], t.lin(VERM), np.where((np.abs(k - .77) < .028)[..., None], t.lin(PRETO), t.lin('#e3cfa0') * (1.05 - .30 * (1 - k)[..., None])))[b]; z[b] = zb[b]; o[b] = 0
    # the strings of beads that part the two
    d = np.hypot((X - xb - .021), ((Y / .0417 + .5) % 1 - .5) * .0417); b = (X >= xb) & (X < xb + .042); z[b] = (.012 + .020 * np.sqrt(np.clip(1 - (d / .0195) ** 2, 0, 1)))[b]; c[b] = np.where((d < .0195)[..., None], t.lin(TURQ), t.lin(PRETO) * 1.5)[b]
    # the discs of turquoise with their gold ring: on each side, and on the back half a length higher
    for cx, cy in ((WF / 2, mod / 6 * .98), (WF, mod * .5)):
        r = np.hypot(X - cx, Y - cy); an = np.arctan2(X - cx, Y - cy); R = .158; b = r < R; zz = .050 - .010 * (r / R) ** 2; an_ = ((an / TAU * 16 + .5) % 1 - .5) * 2; zz = zz + .006 * passo(.095, .099, r) * (1 - passo(.118, .122, r)) - .006 * (np.abs(r - .092) < .0028) - .005 * (np.abs(r - .125) < .0028) - .006 * ((np.abs(an_) < .10) & (r > .126)); zz = np.where(r < .048, .046 + .016 * np.sqrt(np.clip(1 - (r / .048) ** 2, 0, 1)), zz); zz = np.minimum(zz, .010 + (R - r) * 6)
        q = b & (zz > 0); cv = np.where((r < .092)[..., None], t.lin(TURQ), np.where((r < .125)[..., None], t.lin(OURO), t.lin(VERM))); cv = np.where((r < .048)[..., None], t.lin(OURO), cv); z[q] = zz[q]; c[q] = cv[q]; o[q] = (((r > .0955) & (r < .1215)) | (r < .046))[q]
    return z, c, o


def fuste(rapido):
    ppm = 420 if rapido else 900; z, c, o = corpo(ppm); H, W = z.shape; z = nd.gaussian_filter(z, .5, mode=('wrap', 'nearest'))
    def ler(I, x, y): return nd.map_coordinates(np.pad(I, ((8, 8), (0, 0)), mode='wrap'), [np.clip(y / MOD * H - .5 + 8, 0, H + 15).ravel(), np.clip(x / WF * W - .5, 0, W - 1).ravel()], order=1).reshape(np.shape(x))
    def malha(xs, ys, alto): X, Y = np.meshgrid(xs, ys, indexing='ij'); p, n = secao(X); d = alto(X, Y); P = np.stack([p[..., 0] + n[..., 0] * d, Y, p[..., 1] + n[..., 1] * d], -1); return P, np.stack([X, Y], -1)
    P, uv = malha(np.linspace(0, WF, W), np.linspace(-.006, MOD + .006, H), lambda X, Y: ler(z, X, Y)); X, Y = uv[..., 0], uv[..., 1]; al = f.grade(P, A=dict(**{k: v.ravel() for k, v in dict(r=ler(c[..., 0], X, Y), g=ler(c[..., 1], X, Y), b=ler(c[..., 2], X, Y), pt=1 - ler(o, X, Y), ou=ler(o, X, Y)).items()}))
    q = math.pi / 2 * CANTO; xs = np.unique(np.round(np.concatenate([[0, .235], [_r + q * i / 3 for i in range(4)], [2 * _r + q], [3 * _r + q + q * i / 3 for i in range(4)], [WF]]), 6)); ys = []
    for i in range(3): ys += [(i * MOD / 3, .020), ((i + .95) * MOD / 3, .040)]
    ys += [(MOD, .020)]; Y1 = np.array([a for a, _ in ys]); D1 = np.array([b for _, b in ys]); P, uv = malha(xs, Y1, lambda X, Y: np.broadcast_to(D1, X.shape) * np.where(X < .30, .75, 1)); lv = f.grade(P, uv=uv); lv.F = lv.F if lv.normais()[len(Y1) // 2] @ [0, 0, 1] > 0 else lv.F[:, ::-1]
    if al.normais()[H // 2] @ [0, 0, 1] < 0: al.F = al.F[:, ::-1]
    return al, f.fecha_normais(lv, 24)


# ------------------------------ the serpent's head ------------------------------
def espiral3(c, ex, ey, R, voltas=1.35, fim=.16, n=60, gira=1, r0=.03, r1=.012, abre=None):
    """A scroll as a tube: from its open end to its eye round c in the plane (ex, ey); abre: points before it."""
    p, _ = f.espiral(R, voltas, fim, n, gira); P = np.asarray(c, float) + np.outer(p[:, 0], ex) + np.outer(p[:, 1], ey); P = P if abre is None else np.concatenate([f.suave(np.concatenate([np.asarray(abre, float), P[:1]]), 24)[:-1], P]); return f.Tubo(P, np.linspace(r0, r1, len(P)), liso=False)


ZC = -.15  # (the head drawn with its neck at the origin, then drawn back into the pillar)
def cabeca_serpente():
    """The clay of the head, its colours by the part, and the lines its bands run along: x across, the jaws open toward +Z, the neck lost in the pillar."""
    s2 = lambda fn: [q for s in (1, -1) for q in fn(s)]
    # the skull and the upper jaw, square and heavy, narrowing to a blunt muzzle that turns up; the cheek
    cr = [B3((0, .72, .20), (.40, .27, .32), .12, 0), B3((0, .685, .46), (.345, .150, .21), .08, .07), E3((0, .745, .655), (.255, .125, .10), .05), B3((0, .30, .10), (.39, .30, .24), .08, .04), E3((0, .90, .52), (.10, .07, .20), .05)]
    # the lower jaw on the floor, its lip turned up
    mb = [B3((0, .105, .36), (.35, .105, .33), .05, 0), E3((0, .115, .640), (.28, .100, .10), .05)]
    boca = [tira(f.RBox(v3(0, .370, .52), (.215, .085, .29), .07), .03), tira(f.RBox(v3(0, .37, .55), (.45, .055, .22), .05), .03)]
    gola = [E3((0, .36, .16), (.27, .15, .05), 0)]
    labio, narina, sobr, olho, palp, iris, pup, dente, presa, face, fios = [], [], [], [], [], [], [], [], [], [], []
    def banda(L, r, k=0, ach=((0, 1, 0), 1.0), **q): fios.append((np.asarray(f.suave(L, 60)), np.interp(np.linspace(0, 1, 60), np.linspace(0, 1, len(r)), r))); return T3(L, r, k, **q)
    for s in (1, -1):
        # the lip: a broad band along the jaw's edge that turns up in a scroll beside the muzzle
        labio += [banda([(.0, .560, .740), (.17 * s, .556, .722), (.295 * s, .556, .61), (.350 * s, .560, .42), (.392 * s, .548, .20)], [.052, .053, .054, .054, .050]), u(espiral3((.405 * s, .438, .165), (0, 0, 1.), (0, 1., 0), .110, 1.25, .20, gira=-1, r0=.050, r1=.024), .004)]
        labio += [banda([(0, .200, .720), (.17 * s, .198, .705), (.298 * s, .195, .58), (.358 * s, .19, .40), (.392 * s, .200, .22)], [.042, .044, .044, .043, .038])]
        narina += [u(espiral3((.140 * s, .858, .672), (s, 0, 0), (0, .97, -.25), .088, 1.3, .20, gira=1, r0=.040, r1=.020), 0), T3([(.026 * s, .962, .52), (.055 * s, .958, .59), (.140 * s, .944, .650)], [.026, .036, .040], .01)]
        # the eye deep under its brow: the brow a heavy plate that turns back in a scroll over the temple
        olho += [E3((.385 * s, .762, .375), (.085, .108, .108), 0)]; palp += [u(f.Tubo([(.428 * s, .762 + (.116 if math.sin(a) > 0 else .108) * math.sin(a), .378 + .122 * math.cos(a)) for a in np.linspace(0, TAU, 40)], .024, liso=False), 0)]
        iris += [E3((.448 * s, .756, .392), (.030, .078, .078), 0)]; pup += [E3((.470 * s, .756, .400), (.016, .044, .044), 0)]
        P = [(.215 * s, .880, .640), (.330 * s, .905, .560), (.425 * s, .905, .430), (.450 * s, .925, .270)]; fios.append((f.suave(P, 60), np.interp(np.linspace(0, 1, 60), [0, .3, .7, 1], [.036, .064, .072, .062]))); sobr += [T3(P, [.036, .064, .072, .062], 0), u(espiral3((.440 * s, .812, .165), (0, 0, -1.), (0, 1., 0), .118, 1.45, .16, gira=1, r0=.060, r1=.024), .006)]
        face += [u(espiral3((.400 * s, .640, .640 - .02), (s * .25, 0, .97), (0, 1., 0), .001, .1, .5, r0=.001, r1=.001), 0)] if 0 else []
        # the teeth: the great fangs in front, the lesser ones along both jaws, blades with a ridge
        presa += [T3([(.185 * s, .545, .700), (.188 * s, .43, .735), (.186 * s, .325, .705), (.180 * s, .255, .650)], [.050, .044, .028, .005], 0), T3([(.066 * s, .545, .735), (.066 * s, .470, .752), (.066 * s, .410, .748)], [.038, .034, .012], 0)]
        for i, zt in enumerate((.585, .480, .380, .285)): dente += [C3((.305 * s + .018 * i * s, .535, zt), (.300 * s + .018 * i * s, .440, zt - .014), .042, .010), C3((.305 * s + .018 * i * s, .215, zt + .040), (.300 * s + .018 * i * s, .298, zt + .030), .037, .009)]
        dente += [C3((.105 * s, .215, .705), (.105 * s, .290, .705), .038, .010)]
    li = [T3([(0, .205, .20), (0, .245, .45), (0, .262, .66), (0, .245, .755), (0, .19, .800)], [.09, .085, .078, .066, .058], 0, achata=((0, 1, 0), .34))] + s2(lambda s: [T3([(0, .20, .797), (.035 * s, .13, .812), (.080 * s, .055, .806), (.135 * s, .036, .830)], [.050, .042, .032, .010], .012, achata=((0, 0, 1.), .5))])
    g = [(cr + mb, '#1c6548', -.002), (gola, '#4a120e', 0), (labio, '#96291f', .003), (narina, TURQ, .003), (olho, '#e6d8b8', .002), (palp, '#96291f', .004), (iris, '#cf8f24', .004), (pup, '#120f0e', .005), (sobr, TURQ, .003), (dente + presa, '#e8dcc0', .003), (li, '#a83325', .003)]
    M = mat(t=(0, 0, ZC)); mv = lambda l: [f._op(f.Movido([f._op(f._so(q), 'u', 0)], M), q.op, q.k) for q in l]; g = [(mv(l), c, b) for l, c, b in g]; pele = mv(cr + mb + boca); return pele + [q for l, _, _ in g[1:] for q in l], g, [(L + [0, 0, ZC], r) for L, r in fios]


def lavra(m, fios):
    """The chisel along the bands (lips, brows): two grooves a third in from each side, and short cuts across them — what makes a roll of clay a carved stone."""
    from scipy.spatial import cKDTree
    N = m.normais(); d = np.zeros(len(m.V)); viz = (m.A['r'] > m.A['g'] * 1.6) & (m.A['pt'] > .5) & (m.A['r'] < .5) | (m.A['b'] > m.A['r'] * 2.2) & (m.A['g'] < .45) & (m.A['b'] > .15)
    for L, r in fios:
        L = f.reparte(np.concatenate([L, r[:, None]], 1), 240); s_ = np.arange(240) / 239 * np.linalg.norm(np.diff(L[:, :3], axis=0), axis=1).sum(); D, i = cKDTree(L[:, :3]).query(m.V); T = f.nrm(np.gradient(L[:, :3], axis=0))[i]; k = (D < L[i, 3] * 1.25) & viz & (i > 0) & (i < 239); up = np.array([0, 1., 0]); w = np.einsum('ij,j->i', m.V - L[i, :3], up) / L[i, 3]
        d -= k * .0065 * (np.exp(-((w - .42) / .085) ** 2) + np.exp(-((w + .42) / .085) ** 2)); q = np.abs(((s_[i] / .060) % 1) - .5); d -= k * .005 * np.exp(-((q - .0) / .05) ** 2) * (np.abs(w) < .36)
    return m.desloca(d, N)


def escama(m):
    """The scales cut in the skin of the skull and the muzzle, the ribs along the lips, the lines of the brow: true relief, a hair deep."""
    N = m.normais(); x, y, z = m.V.T; verde = (m.A['g'] > m.A['r'] * 1.6) & (m.A['g'] > m.A['b'] * 1.25) & (m.A['pt'] > .5); cima = N[:, 1] > .55; ux = np.where(np.abs(N[:, 0]) > np.maximum(np.abs(N[:, 1]), np.abs(N[:, 2])), z, x); vy = np.where(cima, z, y)
    e = .088; a, b = ux / e, vy / (e * .86); j = np.floor(b); 
    best = np.full(len(x), 9.); top = np.zeros(len(x))
    for dj in (0, 1):
        jj = j - dj; ax = (a + .5 * (jj % 2)) % 1 - .5; bb = b - jj; r = np.hypot(ax * 1.05, (bb - .55) * .80) / .60; ok = (r < 1) & (best > 8); best = np.where(ok, r, best); top = np.where(ok, 1, top)
    alt = np.where(best < 1, .007 * np.sqrt(np.clip(1 - best ** 4, 0, 1)) - .0035 * np.exp(-((best - .55) / .10) ** 2), -.002); k = f.passo(.3, .7, m.viz() @ (m.viz() @ verde.astype(float))); d = alt * k
    m = m.desloca(d, N); borda = verde & (best < 1) & (best > .74); cor(m, '#3d8c6b', borda * k); cor(m, '#0c2f22', verde & (best >= 1)); return m


def gorjal():
    """Where the ruff's plumes stand behind the head: three ranks round it, opening like a flower: {kind: [matrices]}."""
    out = {}
    for nome, n, y0, L, L0, abre, la, fila in (('verde', 19, .60, .92, 1.15, .10, 1.0, 0), ('turq', 18, .60, .62, .70, .16, 1.0, 1), ('rubra', 19, .61, .43, .42, .22, 1.0, 2)):
        for i in range(n):  # (from the floor of one side, over the crown, to the floor of the other)
            a = -math.pi * .66 + math.pi * 1.32 * i / (n - 1); alto = passo(.35, .95, math.cos(a)); d = np.array([math.sin(a), math.cos(a), 0]); p = np.array([.36 * math.sin(a), y0 + .33 * math.cos(a), -.06 + .035 * fila + .43 * alto]); k = (1 - .62 * (1 - alto)) * (1 + .05 * math.cos(i * 2.4)) * L / L0; out.setdefault(nome, []).append(pousa(p, d, (.28 * math.sin(a) * (1 - alto), 0, 1), k, min(1.7, (L / L0 / k) ** .9 * (1.18, 1.05, 1.30)[fila]), abre * (.5 + .5 * alto)))
    return out


def rabo():
    """The capital: the body opens in three ranks of plumes that turn over at the top."""
    out = {}
    for nome, n, H, L0, abre, fila in (('verde', 26, 1.21, 1.15, .06, 0), ('turq', 26, .76, .70, .10, 1), ('rubra', 26, .40, .42, .14, 2)):
        for i in range(n):
            a = TAU * (i + .5 * (fila % 2)) / n; d = np.array([math.sin(a), 0, math.cos(a)]); r0 = 1 / (abs(d[0]) ** 8 + abs(d[2]) ** 8) ** (1 / 8) * (MEIO + .012 + .022 * fila) * (1 - .055 * abs(math.sin(2 * a)) ** 6); k = H / L0 * (1 - (.10 if fila == 0 and i % 2 else 0)); out.setdefault(nome, []).append(pousa(d * r0 + [0, .055, 0], (0, 1, 0), d, k, 1.0, abre))
    return out


PENAS = (('verde', 1.15, .165, ('#2b6349', '#3d6286', '#c9a24a')), ('turq', .70, .140, ('#3f847c', '#8a2c22', '#eadfc6')), ('rubra', .42, .112, ('#96291f', '#d39a34', '#1d1b1a')))  # (kind, length, width, colours)


def guizo():
    """The rattle: the tail comes out over the plumes, bends and hangs, ring after swollen ring, each narrower, to its button."""
    L = f.suave([(0, .96, .30), (0, 1.045, .50), (0, 1.02, .665), (0, .88, .745), (0, .62, .755), (0, .20, .715)], 520); s = np.linspace(0, 1, 520); n = 7; s0 = .34; k = np.clip((s - s0) / (1 - s0), 0, .9999) * n; i = np.floor(k); q = k - i; g_ = np.sqrt(np.clip(np.sin(np.clip(q * 1.02, 0, 1) * math.pi), 0, 1))
    r = np.where(s < s0, .112, (.158 - .0125 * i) * (.62 + .38 * g_ ** .8 - .05 * np.exp(-((q - .5) / .05) ** 2))); m = f.varre(f.redonda(84, 1), L, escala=np.maximum(np.where(s > .995, .02, r), .004)[:, None] * [[.78, 1.]], up=(0, 0, 1)); sv = np.concatenate([np.repeat(s, 84), [0, 1]]); kv = np.clip((sv - s0) / (1 - s0), 0, .9999) * n; qv = kv % 1
    cor(m, '#cf9a3e'); cor(m, '#a86a26', np.floor(kv) % 2 == 1); cor(m, '#8c2a1e', (np.abs(qv - .5) < .085) & (sv > s0)); cor(m, PRETO, (qv > .955) | (qv < .045)); cor(m, PLUMA, sv < s0); cor(m, OURO, np.abs(sv - s0 + .02) < .018, 1.0)
    if m.normais()[84 * 200] @ (m.V[84 * 200] - L[200]) < 0: m.F = m.F[:, ::-1]
    return L, r, m


def _serpente(tam):
    t0 = time.time(); rapido = tam < 1024; p = []; al, lv = fuste(rapido); print('  corpo %d tri, %.0f s' % (len(lv.tri()), time.time() - t0), flush=True)
    p.append(Peca('corpo', al, lv, DOIS, id=1, gaiola=.046, modelo='corpo', peso=.95))
    tudo, g, fios = cabeca_serpente(); c = f.barro(tudo, .0085 if rapido else .0046); por_grupo(c, g); c = lavra(escama(c), fios); print('  cabeça %d pontos, %.0f s' % (len(c.V), time.time() - t0), flush=True)
    lev = f.decima(f.grandes(f.remalha(f.Malha(c.V, c.tri()), .010, 1), .004), 3500, uv=False); lev = meia(lev); C_ = lev.V[lev.F].mean(1); lev.F = lev.F[C_[:, 2] > -.10]; lev = f.enxuga(lev); print('  cabeça leve %d, %.0f s' % (len(lev.F), time.time() - t0), flush=True)
    p.append(Peca('cabeca', c, f.fecha_normais(f.abre(lev, 60), 48), DOIS, id=2, gaiola=.016, modelo='base', peso=1.15))
    for i, (nome, L, w, cs) in enumerate(PENAS): q = pena_peca(nome, L, w, cs, 10 + i, modelo='pena', semente=i, peso=1.05); q.vezes = [np.eye(4)]; p.append(q)
    L_, R_, gz = guizo(); L2 = L_[(gz_i := np.unique(np.round(np.concatenate([np.linspace(0, .34, 5), .34 + (np.arange(7)[:, None] + [.02, .22, .78]).ravel() / 7 * .66, [.992]]) * 519).astype(int)))]; lv = f.varre(f.redonda(12, 1), L2, escala=np.maximum(R_[gz_i], .012)[:, None] * [[.78, 1.]], up=(0, 0, 1)); lv.F = lv.tri(); lv.F = lv.F if lv.normais()[12 * 6] @ (lv.V[12 * 6] - L2[6]) > 0 else lv.F[:, ::-1]
    p.append(Peca('guizo', gz, f.fecha_normais(f.abre(f.Malha(lv.V, lv.F), 50), 50), None, id=3, gaiola=.03, modelo='guizo', peso=.9)); p += abaco()
    dens = f.empacota(p, tam, 5); print('  densidade %.0f pontos/m, %.0f s' % (dens, time.time() - t0), flush=True); m = f.grava(p, tam, MASC, ao_longe=.35, ao_perto=.025); return p, m, dens


def abaco():
    """The block that takes the beam: a hollow under it, a row of discs on its face."""
    L, h = 1.04, .20
    def r(face, a, b):
        if face in 'yY': return 0 * a, dict(r=0 * a + t.lin(VERM)[0], g=0 * a + t.lin(VERM)[1], b=0 * a + t.lin(VERM)[2], pt=0 * a + 1, ou=0 * a)
        d = L / 6; x = (a / d + .5 + .5) % 1 - .5; q = np.hypot(x * d, b + .004); R = .062; z = .010 * np.sqrt(np.clip(1 - np.clip(q / R, 0, 1) ** 6, 0, 1)) - .006 * (np.abs(q - .043) < .004) + .008 * np.sqrt(np.clip(1 - (q / .022) ** 2, 0, 1)); fi = (np.abs(np.abs(b) - .082) < .010); z = np.where(q > R, np.where(fi, .008, -.004), z); cv = np.where((q < .043)[..., None], t.lin(TURQ), t.lin(REBOCO)); cv = np.where((q < .020)[..., None], t.lin(OURO), cv); cv = np.where((q > R)[..., None], np.where(fi[..., None], t.lin(OCRE), t.lin(VERM)), cv); ou = (q < .020) * 1.
        return z, dict(r=cv[..., 0], g=cv[..., 1], b=cv[..., 2], pt=1 - ou, ou=ou)
    al = f.caixa_alta(L, h, L, .006, .0026, r); return [Peca('abaco', al, f.caixa(L, h, L, .008, faces='Z'), None, id=4, gaiola=.014, modelo='abaco', peso=.62), Peca('abaco-tampa', al, f.caixa(L, h, L, .008, faces='yY'), None, id=4, gaiola=.014, modelo='abaco', peso=.16)]


def pinta(T, m, gasto=.25, rug=.66, sob='#cbb892', s=0, poupa=0):
    """The sculptor's colours laid as old mineral paint over stucco: uneven in every tone, rubbed off the edges, thin here and there."""
    P = T.P; n = t.ruido(P, .10, s, 4); b = t.ruido(P, .010, s + 1, 2); col = np.stack([T[k] for k in 'rgb'], -1) * (1 + (n[..., None] - .5) * .50) * (1 + (b[..., None] - .5) * .24); w = np.clip(T.aresta * .9 + t.passo(.66, .72, t.ruido(P, .05, s + 2, 4)) * .9, 0, 1) * t.passo(.42, .58, t.ruido(P, .16, s + 3, 3)); k = t.passo(.42, .6, w) * gasto * 2 * (1 - .85 * poupa)
    return t.mist(col, t.lin(sob) * (.75 + .4 * n[..., None]), np.clip(k, 0, .85)), rug + .12 * (n - .5) + .06 * k, 0.0, (1 - k) * np.float32(.0003) + (b - .5) * np.float32(.0003)


@feito
def serpente(tam=TAM or 2048):
    p, m, dens = assado('serpente', lambda: _serpente(tam)); T = t.Tela(m, dens); cz = .30 * T['r'] + .59 * T['g'] + .11 * T['b']; fr_ = T['g'] > T['r'] * 1.15
    for n_ in 'rgb': T.m[n_] = np.where(fr_, cz + (T[n_] - cz) * .70, T[n_])  # (plume and scale a quarter less green than the pigment: a hall's walls are lime, and eight pillars of it would command)
    T.poe(pinta(T, m, poupa=T.id(10, 11, 12) + .55 * T.id(1) + .35 * T.id(2, 3))); T.suja('#2a1a12', .80, .10); T.gasta(.35, 1.30); ou = t.passo(.45, .55, T['ou']); T.poe(t.ouro(T, rug=.30, falha=.04), ou); a, n, o = T.fim(ao=1.0)
    q = {k.nome: k for k in p}; gola, cauda = gorjal(), rabo(); corpo_ = lambda y: [mat(t=(0, y, 0)) @ M for M in DOIS]
    tras = vezes(q['corpo'], corpo_(0)); C_ = tras.leve.V[tras.leve.tri()].mean(1); tras.leve = f.enxuga(f.Malha(tras.leve.V, tras.leve.tri()[(C_[:, 1] > .8) | (C_[:, 2] < .05)], uv=tras.leve.uv, N=tras.leve.N))  # (behind the head the body goes down to the floor)
    base = [tras, vezes(q['corpo'], corpo_(MOD)), q['cabeca']] + [vezes(q[k], gola[k]) for k, *_ in PENAS]; fus = [vezes(q['corpo'], [M for i in range(3) for M in corpo_(i * MOD)])]
    cap = [vezes(q['corpo'], corpo_(0)), q['guizo'], vezes(q['abaco'], [mat(rot_y(k * math.pi / 2), (0, MOD + .10, 0)) for k in range(4)] + [mat(rot_y(k * math.pi / 2), (0, .055, 0)) @ np.diag([1.0, .55, 1.0, 1]) for k in range(4)]), vezes(q['abaco-tampa'], [mat(t=(0, MOD + .10, 0)), mat(t=(0, .055, 0)) @ np.diag([1.0, .55, 1.0, 1])])] + [vezes(q[k], cauda[k]) for k, *_ in PENAS]; E = mat(t=(0, 0, .10), s=.40); al = [vezes(q['cabeca'], [E @ M for M in DOIS]), vezes(q['abaco-tampa'], [E @ mat(rot_x(math.pi / 2), (0, .49, -.10)) @ np.diag([.70, .45, .90, 1])])] + [vezes(q[k], [E @ M for M in gola[k]]) for k, *_ in PENAS]
    cap_ = f.lods(cap); cap_[1] = f.lods([vezes(x, x.vezes[::2]) if x.nome in ('turq', 'rubra') else x for x in cap], tri1=745)[1]  # (far off, half of the lower plumes)
    guarda('serpente', {'serpente': dict(t=(a, n, o))}, {'coluna-base': dict(set='serpente', lods=f.lods(base)), 'coluna-fuste': dict(set='serpente', lods=f.lods(fus)), 'coluna-capitel': dict(set='serpente', lods=cap_), 'alfarda': dict(set='serpente', lods=f.lods(al))})


def vezes(p, M):
    """The same baked piece standing elsewhere."""
    import copy; q = copy.copy(p); q.vezes = [np.asarray(k, float) for k in M]; return q


# ------------------------------ reed, rope, hide ------------------------------
def esteira(a, b, p=.0155, tinge=True, seed=0):
    """The woven mat in the plane (a, b): two over, two under, on the slant; (height, colour) — each strip of reed its own tone, some dyed red."""
    x, y = (a + b) / math.sqrt(2) / p, (a - b) / math.sqrt(2) / p; i, j = np.floor(x), np.floor(y); fx, fy = x - i - .5, y - j - .5; q = np.mod(i + j, 4); cima = q < 2  # (the strip that runs along y lies on top)
    corre = np.where(cima, np.mod(y + i, 2) , np.mod(x + j, 2)); alt = np.sqrt(np.clip(1 - (2.06 * np.where(cima, fx, fy)) ** 2, 0, 1)); ao = np.where(cima, y + i, x + j); arq = .5 + .5 * np.cos((np.mod(np.where(cima, y + i, x + j - 2), 4) - 1) / 2 * math.pi); h = p * (.30 * alt + .20 * arq * alt); fib = .5 + .5 * np.sin(np.where(cima, fx, fy) * 42 + 3 * np.sin(np.where(cima, y, x) * .7)); h -= .0004 * fib
    n = np.where(cima, i * 7 + 3, j * 13 + 5) + seed; t_ = np.mod(np.sin(n * 12.9898) * 43758.5453, 1); cor_ = t.lin('#b8935a') * (.72 + .55 * t_[..., None]); cor_ = np.where((t_ > .80)[..., None], t.lin('#8f6a38') * 1.0, cor_)
    if tinge: ld = np.where(cima, np.mod(i, 14), np.mod(j, 14)); cor_ = np.where((ld < 2)[..., None], t.lin('#8f2c20') * (.85 + .3 * t_[..., None]), cor_)
    return h, cor_ * (.60 + .40 * alt[..., None]) * (.92 + .10 * fib[..., None])


def dict_cor(c, ou=0.0): o = np.broadcast_to(np.asarray(ou, np.float32), c.shape[:-1]); return dict(r=c[..., 0], g=c[..., 1], b=c[..., 2], pt=1 - o, ou=o)


def rolo(C, r, id, nome, cada=.135, cor_fio=('#7d2219', '#7d2219', '#23756f'), lado=16, est=None, up=(0, 1, 0), vezes=None, modelo='', peso=1.0):
    """A bundle of reeds along C, r thick, bound every so often with three turns of dyed cord: what edges everything that is woven."""
    C = f.reparte(f.suave(np.asarray(C, float), 200), 420); L = np.linalg.norm(np.diff(C, axis=0), axis=1).sum(); nf = max(2, round(L / cada)); k = 21
    def rel(U, V):
        a = V / TAU; q = np.abs(np.mod(U / L * nf, 1) - .5) * L / nf; amarra = q < .0135; gom = np.sqrt(np.clip(1 - (2 * np.mod(a * k + .15 * np.sin(U * 9), 1) - 1) ** 2, 0, 1)); h = np.where(amarra, .0045 + .0032 * np.abs(np.sin(U / .009 * math.pi + a * TAU * .5)), .0042 * gom - .0065 * np.exp(-((q - .0135) / .012) ** 2)); return h
    m = f.varre(f.redonda(120, 1), C, escala=np.full(420, r), up=up, relevo=rel); U = np.concatenate([np.repeat(np.linspace(0, L, 420), 120), [0, L]]); a = np.concatenate([np.tile(np.arange(120) / 120, 420), [0, 0]]); q = np.abs(np.mod(U / L * nf, 1) - .5) * L / nf; i = np.floor(np.mod(a * k + .15 * np.sin(U * 9), k)); t_ = np.mod(np.sin(i * 78.2 + 1.3) * 4375.85, 1); c = t.lin('#a27c45') * (.62 + .62 * t_)[:, None]; w = np.floor(np.mod(U / L * nf, nf)).astype(int) % len(cor_fio); c = np.where((q < .0135)[:, None], np.stack([t.lin(x) for x in cor_fio])[w], c); m.A = {k_: np.asarray(v, np.float32).ravel() for k_, v in dict_cor(c).items()}
    if m.normais()[120 * 210] @ (m.V[120 * 210] - C[210]) < 0: m.F = m.tri()[:, ::-1]
    n = est or max(4, int(L / .10)); Cl = C[np.round(np.linspace(0, 419, n)).astype(int)]; lv = tubo_leve(Cl, r + .002, lado, up); k = (lado + 1) * (n // 2)
    if lv.normais()[k] @ (lv.V[k] - Cl[n // 2]) < 0: lv.F = lv.F[:, ::-1]
    return Peca(nome, m, f.fecha_normais(lv, 70), vezes, id=id, gaiola=.012, modelo=modelo, peso=peso)


def tubo_leve(C, r, n, up):
    """A light tube with its seam open in the picture, its ends closed by a flat cap."""
    s_ = np.concatenate([f.redonda(n, 1), [[1, 0]]]); T, N, B = f.quadros(C, up, False); P = C[:, None] + (N[:, None] * s_[None, :, :1] + B[:, None] * s_[None, :, 1:]) * r; d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); U, V_ = np.meshgrid(d, np.arange(n + 1) / n * TAU * r, indexing='ij'); m = f.grade(P, uv=np.stack([U, V_], -1), vira=True); caps = []
    for k, sg in ((0, 1), (-1, -1)): q = f.Malha(np.concatenate([P[k, :-1], C[[k]]]), [[i, (i + 1) % n, n][::sg] for i in range(n)], uv=np.concatenate([s_[:-1] * r, [[0, 0]]]) + [d[-1] + 2 * r + (3 * r if k else 0), r]); caps.append(q)
    return f.junta(m, *caps)


def rosetas(U, V, passo_=.105, r=.040, seed=2):
    """The jaguar's coat in the plane (U along the spine, V across): (colour, how dark) — broken rings round a tawnier heart, solid spots toward the belly."""
    g = np.random.default_rng(seed); c = t.lin('#cf9443') * np.ones(U.shape + (1,)); esc = np.zeros(U.shape); mel = np.zeros(U.shape); u0, v0 = U.min(), V.min()
    for j in range(int(np.ptp(V) / passo_ / .84) + 3):
        for i in range(int(np.ptp(U) / passo_) + 3):
            cu, cv = u0 + (i + .5 * (j % 2) + g.uniform(-.14, .14)) * passo_, v0 + (j + g.uniform(-.12, .12)) * passo_ * .84; R_ = r * g.uniform(.80, 1.12); x, y = (U - cu) / 1.12, V - cv; q = np.hypot(x, y); s_ = q < R_ * 1.5
            if not s_.any(): continue
            an = np.arctan2(y, x) + g.uniform(0, TAU); n = g.integers(3, 6); quebra = np.cos(an * n) > -.72; b = 1 + .12 * np.sin(an * 3 + j); e = np.exp(-(((q / b - R_ * .78) / (R_ * .27)) ** 4)) * quebra; esc = np.maximum(esc, np.where(s_, e, 0)); mel = np.maximum(mel, np.where(q < R_ * .62, 1, 0))
            if g.uniform() < .4: esc = np.maximum(esc, np.where(q < R_ * .16, .9, 0))
    c = np.where((mel > .5)[..., None], t.lin('#b06f2c'), c); return c * (1 - esc[..., None]) + t.lin('#1c1310') * esc[..., None], esc


def pelagem(U, V, seed=3):
    """Short fur combed along the spine: height."""
    P = np.stack([U.ravel() * .16, V.ravel(), 0 * V.ravel()], 1); return (t.ruido(P, .0042, seed, 2).reshape(U.shape) - .5) * .0032 + (t.ruido(P, .013, seed + 1, 2).reshape(U.shape) - .5) * .0028


def pele_onca():
    """The hide over the throne: down the back, over the seat, over its edge to the ground, the forelegs hanging on each side of the head —
    aslant at the front, so that the head hangs beside the king's legs and not in their way."""
    L = f.suave([(0, 1.12, -.262), (0, .86, -.205), (0, .58, -.150), (0, .500, -.085), (0, .488, .10), (0, .500, .30), (.05, .521, .405), (.15, .500, .466), (.24, .41, .490), (.31, .24, .492), (.335, .10, .500)], 400); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]); LT = d[-1]
    larg = lambda s_: np.interp(s_ / LT, [0, .06, .14, .24, .33, .42, .55, .66, .74, .84, .92, 1], [.02, .10, .19, .24, .36, .33, .27, .30, .37, .27, .19, .12])
    def folha_(ns, nx, alto):
        S_ = np.linspace(0, LT, ns); c = np.stack([np.interp(S_, d, L[:, k]) for k in range(3)], 1); T = f.nrm(np.gradient(c, axis=0)); N = f.nrm(np.stack([0 * S_, -T[:, 2], T[:, 1]], 1)); N = N if N[ns // 2, 1] > 0 or N[ns // 2, 2] > 0 else -N; x = np.linspace(-1, 1, nx); U, X = np.meshgrid(S_, x, indexing='ij'); W_ = larg(S_)[:, None] * (1 + .030 * np.sin(U * 31 + 2 * np.sign(X)) + .018 * np.sin(U * 71)); V = X * W_; h = alto(U, V, X); P = c[:, None] + np.stack([V, 0 * V, 0 * V], -1) + N[:, None] * h[..., None]; return P, U, V, X
    onda = lambda U, V, X: .013 + .010 * np.sin(V * 21 + U * 5) * np.abs(X) * passo(.55, .75, U / LT) + .004 * np.sin(U * 26) * (1 - X ** 2)
    alto = lambda U, V, X: onda(U, V, X) * np.sqrt(np.clip(1.0004 - np.abs(X) ** 14, 0, 1)) + pelagem(U, V)
    P, U, V, X = folha_(620, 300, alto); c, esc = rosetas(U, V, .098, .040); b = np.abs(X); c = c * (1 - .0 * b[..., None]); bar = passo(.86, .97, b)[..., None]; c = c * (1 - bar) + t.lin('#e6d3ab') * (1 - .75 * esc[..., None]) * bar; dorso = np.exp(-(V / .020) ** 2)[..., None] * .35; c = c * (1 - dorso) + t.lin('#7a4a20') * dorso; al = f.grade(P, A={k: v.ravel() for k, v in dict_cor(c).items()})
    Q, U2, V2, X2 = folha_(34, 13, lambda U, V, X: onda(U, V, X) * (np.abs(X) < .97) + .001); lv = f.grade(Q, uv=np.stack([V2, U2], -1))
    for m, k in ((al, 300 * 300 + 150), (lv, 13 * 17 + 6)):
        if m.normais()[k][1] < 0: m.F = m.F[:, ::-1]
    return Peca('pele', al, f.fecha_normais(lv, 80), None, id=6, gaiola=.016, modelo='trono', peso=1.15), larg


def cabeca_onca():
    """The hide's head, hanging before the seat, its face forward: heavy brow, broad nose, the upper teeth; the eyes of turquoise in gold."""
    s2 = lambda fn: [q for s in (1, -1) for q in fn(s)]
    cr = [E3((0, .02, 0), (.128, .105, .105)), E3((0, .035, .055), (.098, .070, .070), .03), B3((0, -.030, .110), (.062, .048, .072), .034, .035)] + s2(lambda s: [E3((.040 * s, -.052, .135), (.046, .034, .044), .012), E3((.088 * s, -.035, .040), (.050, .056, .060), .03), E3((.056 * s, .062, .098), (.036, .017, .026), .018)])
    ore = s2(lambda s: [E3((.100 * s, .105, -.005), (.040, .046, .020), .012, rot_z(-s * .35))]); dore = s2(lambda s: [tira(f.Ellipsoid(v3(.100 * s, .108, .014), (.026, .031, .016), rot_z(-s * .35)), .006)])
    orb = s2(lambda s: [tira(f.Ellipsoid(v3(.053 * s, .034, .128), (.026, .017, .022), rot_z(s * .28)), .008)]); olho = s2(lambda s: [E3((.052 * s, .034, .106), (.021, .017, .018))]); aro = s2(lambda s: [u(f.Tubo([(.052 * s + .024 * math.cos(a), .034 + .0165 * math.sin(a) + s * .28 * .024 * math.cos(a), .120 - .005 * abs(math.cos(a))) for a in np.linspace(0, TAU, 26)], .0038, liso=False))])
    nar = [E3((0, -.012, .178), (.028, .017, .016), .006)] + s2(lambda s: [tira(f.Ellipsoid(v3(.014 * s, -.016, .194), (.008, .006, .010)), .004)]); boca = [tira(f.RBox(v3(0, -.092, .120), (.050, .008, .050), .010), .006)]
    dente = s2(lambda s: [C3((.034 * s, -.074, .158), (.032 * s, -.124, .160), .0105, .003), C3((.012 * s, -.078, .172), (.012 * s, -.094, .173), .006, .003)]); pele = cr + ore + dore + orb + nar + boca; m = f.barro(pele + olho + aro + dente, .0023); por_grupo(m, [(cr + ore, '#cf9443', -.001), (nar, '#4a231c', 0), (olho, TURQ, .001), (aro, 'ouro', .0015), (dente, '#eadfc6', .001)]); P = m.V; k = (m.A['r'] > .3) & (m.A['b'] < .2) & (m.A['ou'] < .5)
    c, esc = rosetas(P[:, 0] * 1.0, P[:, 1] - P[:, 2] * .8, .036, .0135, 9); claro = passo(-.050, -.062, P[:, 1]) + passo(.075, .055, np.hypot(P[:, 0], P[:, 1] + .055)) * (P[:, 2] > .10) * .9; esc = esc * (1 - passo(.03, .10, P[:, 2] - np.abs(P[:, 1] - .02)) * .55); base = np.clip(claro, 0, 1)[:, None]; c = (t.lin('#cf9443') * (1 - base) + t.lin('#ecdcb8') * base) * (1 - esc[:, None] * (1 - base * .6)) + t.lin('#1c1310') * esc[:, None] * (1 - base * .6)
    for s_ in (1, -1): w = np.hypot((P[:, 0] - .040 * s_), P[:, 1] + .050); vib = passo(.0045, .0030, np.hypot(np.mod(P[:, 0] * s_ + .006, .015) - .0075, np.mod(P[:, 1], .014) - .007)) * (w < .030) * (P[:, 2] > .13); c = c * (1 - vib[:, None]) + t.lin('#1c1310') * vib[:, None]
    for i, n in enumerate('rgb'): m.A[n] = np.where(k, c[:, i], m.A[n]).astype(np.float32)
    N = m.normais(); return m.desloca(np.where(k, (t.ruido(P * [1, 1, .35], .0045, 3, 2) - .5) * .0022, 0), N)


# ------------------------------ the throne ------------------------------
def disco_mosaico(r, n=230):
    """The disc at the height of the king's head: turquoise tesserae round a sun of gold, ringed with red and with gold beads: (light, high) facing +Z."""
    x = np.linspace(-r, r, n * 2); X, Y = np.meshgrid(x, x, indexing='ij'); q = np.hypot(X, Y) / r; a = np.arctan2(X, Y); g = np.random.default_rng(11); S = []
    for k, R_ in enumerate(np.arange(.40, .76, .052)): m_ = int(TAU * R_ / .060); S += [((R_ + g.uniform(-.008, .008)) * math.sin(TAU * (i + .5 * (k % 2) + g.uniform(-.14, .14)) / m_) * r, (R_ + g.uniform(-.008, .008)) * math.cos(TAU * (i + .5 * (k % 2)) / m_) * r) for i in range(m_)]
    from scipy.spatial import cKDTree; D, I = cKDTree(np.array(S)).query(np.stack([X.ravel(), Y.ravel()], 1), k=2); e = (D[:, 1] - D[:, 0]).reshape(X.shape); idt = I[:, 0].reshape(X.shape); tom = g.uniform(.62, 1.30, len(S))[idt]; vira = np.stack([g.uniform(-.05, .05, len(S)), g.uniform(-.05, .05, len(S))], 1)[idt]
    raio = ((a / TAU * 8 + .5) % 1 - .5) * 2; sol = np.abs(raio) < (1 - (q - .20) / .20) * .92; z = np.zeros_like(X); c = np.zeros(X.shape + (3,)) + t.lin(PRETO); ou = np.zeros_like(X)
    mz = (q < .775) & (q > .36); z = np.where(mz, .014 + .0022 * passo(.0004, .0022, e) + (X * vira[..., 0] + Y * vira[..., 1]) * .10, z); c = np.where((mz & (e > .0008))[..., None], t.lin(TURQ) * tom[..., None], c)
    s_ = (q <= .41) & (sol | (q < .215)); z = np.where((q <= .41) & ~s_, .012, z); c = np.where(((q <= .41) & ~s_)[..., None], t.lin('#8c2a1e'), c); z = np.where(s_, .020 + .004 * (1 - q / .41), z); ou = np.where(s_, 1, ou); w = q < .115; z = np.where(w, .026 + .008 * np.sqrt(np.clip(1 - (q / .115) ** 2, 0, 1)), z); ou = np.where(w, 0, ou); c = np.where(w[..., None], t.lin('#a5342a'), c); z -= .004 * np.exp(-((q - .135) / .012) ** 2)
    f1 = (q >= .775) & (q < .83); z = np.where(f1, .022 + .004 * np.cos((q - .8025) / .0275 * 1.5), z); ou = np.where(f1, 1, ou); f2 = (q >= .83) & (q < .955); d = np.hypot(((a / TAU * 34 + .5) % 1 - .5) * TAU * .892 / 34, q - .892); z = np.where(f2, np.maximum(.013, .013 + .012 * np.sqrt(np.clip(1 - (d / .054) ** 2, 0, 1))), z); pe = f2 & (d < .054); ou = np.where(pe & (((a / TAU * 34 + .5) // 1) % 2 == 0), 1, ou); c = np.where((pe & (ou < .5))[..., None], t.lin('#b23a2c'), c); f3 = q >= .955; z = np.where(f3, .016 * np.sqrt(np.clip((1.0 - q) / .045, 0, 1)), z); c = np.where(f3[..., None], t.lin('#8c2a1e'), c)
    al = f.grade(np.stack([X, Y, np.where(q > 1, -.004, z)], -1), A={k: np.asarray(v, np.float32).ravel() for k, v in dict_cor(np.where((ou > .5)[..., None], t.lin(OURO), c), ou).items()}); n_ = 32 if r > .15 else 16; an = np.arange(n_) / n_ * TAU; an = -an; an_ = lambda R_, zz: [(math.sin(x_) * R_, math.cos(x_) * R_, zz) for x_ in an]; V = np.array([(0, 0, .030)] + an_(.60 * r, .017) + an_(.95 * r, .018) + an_(1.0 * r, .006)); T = []
    for i in range(n_):
        j = (i + 1) % n_; T += [(0, 1 + j, 1 + i)[::-1]]; T += [t_ for k in (0, 1) for A0, B0 in (((1 + k * n_), (1 + (k + 1) * n_)),) for t_ in ((A0 + i, B0 + i, B0 + j)[::-1], (A0 + i, B0 + j, A0 + j)[::-1])]
    lv = f.Malha(V, T, uv=V[:, :2]); al.F = al.F if al.normais()[n * 2 * n + n] @ [0, 0, 1] > 0 else al.F[:, ::-1]; al.F = al.tri(); al.F = al.F[(q.ravel()[al.F] < 1.006).all(1)]; al = f.enxuga(al); lv.F = lv.F if lv.normais()[0] @ [0, 0, 1] > 0 else lv.F[:, ::-1]; return al, f.fecha_normais(lv, 60)


FUNDO, ALTO = .165, 1.80
def encosto(x, y):
    """The back's middle surface at (x across, y up from the seat): the place and the way out (it leans back and hugs a little)."""
    z = -.235 - FUNDO * np.clip((y - .46) / 1.40, 0, 1.2) ** 1.15 + .055 * (np.abs(x) / .48) ** 2; return z
ARCO = lambda x: ALTO + .13 * (1 - (np.abs(x) / .47) ** 2)  # (the line of its top)
LARG = lambda y: .485 - .035 * np.clip((y - .46) / 1.4, 0, 1)


def _trono(tam):
    p = []; t0 = time.time(); add = lambda nome, al, lv, vz=None, id=0, gaiola=.014, peso=1.0, modelo='trono', **k: p.append(Peca(nome, al, lv, vz, id=id, gaiola=gaiola, peso=peso, modelo=modelo, **k)); fino = .0021 if tam >= 1024 else .004
    # the foot: a low block, a stepped fret in ochre on red round it
    def rp(face, a, b):
        if face in 'yY': c = np.zeros(a.shape + (3,)) + t.lin('#8c2a1e'); return 0 * a, dict_cor(c)
        w = .0945; x = np.mod(a / w, 1); y = (b + .058) / .116; e = lambda x0, x1, y0, y1: (x > x0) & (x < x1) & (y > y0) & (y < y1); k = e(.03, .20, .18, .84) | e(.20, .34, .18, .60) | e(.34, .47, .18, .38) | e(.47, .97, .18, .30) | e(.88, .97, .18, .84) | e(.58, .97, .72, .84) | e(.58, .67, .46, .84) | e(.58, .80, .46, .56); fi = (y < .11) | (y > .91); z = np.where(k, .006, 0) + np.where(fi, .005, 0); c = np.where(k[..., None], t.lin('#d8a548'), t.lin('#7d2219')); c = np.where(fi[..., None], t.lin('#1f7a72'), c); return z, dict_cor(c)
    W, H, D = 1.134, .116, .945; add('pe', f.caixa_alta(W, H, D, .008, fino, rp, 900).t(0, .058, .02), f.caixa(W + .008, H + .004, D + .008, .010, faces='xXYzZ').t(0, .058, .02), id=1, peso=.8)
    # the seat: a block of matting, a bundle of reeds along each of its edges
    def rs(face, a, b): h, c = esteira(a, b, seed=ord(face)); return h - .006, dict_cor(c)
    W, H, D = .98, .35, .80; add('assento', f.caixa_alta(W, H, D, .010, fino, rs, 900).t(0, .295, .02), f.caixa(W + .004, H + .004, D + .004, .012, faces='xXYzZ').t(0, .295, .02), id=2, peso=.80)
    x1, z0, z1 = .49, -.38, .42; add_r = lambda *a, **k: p.append(rolo(*a, modelo='trono', **k)); m2 = DOIS
    add_r([(-x1, .462, z1), (-.2, .468, z1 + .012), (.2, .468, z1 + .012), (x1, .462, z1)], .036, 3, 'rolo-frente', est=11); add_r([(-x1, .146, z1), (-.2, .146, z1 + .006), (.2, .146, z1 + .006), (x1, .146, z1)], .030, 3, 'rolo-baixo', est=9)
    add_r([(x1, .462, z1), (x1 + .008, .465, 0), (x1, .462, z0)], .036, 3, 'rolo-lado', est=9, vezes=m2); add_r([(x1, .146, z1), (x1 + .004, .146, 0), (x1, .146, z0)], .030, 3, 'rolo-lado-baixo', est=7, vezes=m2); add_r([(x1, .125, z1), (x1, .47, z1)], .034, 3, 'rolo-canto', est=5, vezes=m2, up=(0, 0, 1))
    # the back: a tall mat that leans and hugs, bundles round it
    def costas(nx, ny, rel, esp, tras):
        x = np.linspace(-1, 1, nx); y = np.linspace(0, 1, ny); X, Yk = np.meshgrid(x, y, indexing='ij'); Xm = X * LARG(.46 + Yk * 1.35); Y = .44 + Yk * (ARCO(Xm) - .44); z = encosto(Xm, Y); e = 1e-3; nx_ = -(encosto(Xm + e, Y) - z) / e; ny_ = -(encosto(Xm, Y + e) - z) / e; N = f.nrm(np.stack([nx_, ny_, np.ones_like(z)], -1)); sg = -1 if tras else 1; h, A_ = rel(Xm * sg, Y); P = np.stack([Xm, Y, z], -1) + N * sg * (esp + h)[..., None]; m = f.grade(P, uv=np.stack([Xm * sg + (2.4 if tras else 0), Y], -1), A=A_); k = nx * 0 + ny * (nx // 2) + ny // 2
        if m.normais()[k][2] * sg < 0: m.F = m.F[:, ::-1]
        return m
    def tecido(s_):
        def r_(X, Y): h, c = esteira(X, Y, seed=s_); return h - .006, {k: np.asarray(v, np.float32).ravel() for k, v in dict_cor(c).items()}
        return r_
    n1, n2 = int(.97 / fino), int(1.45 / fino); add('costas', costas(n1, n2, tecido(50), .030, False), costas(9, 11, lambda X, Y: (0 * X, None), .031, False), id=2, peso=1.0); add('costas-tras', costas(n1 // 2, n2 // 2, tecido(80), .030, True), costas(7, 9, lambda X, Y: (0 * X, None), .031, True), id=2, peso=.45)
    Lm = []
    for k in np.linspace(0, 1, 9): y = .40 + k * (ARCO(.45) - .40); x = LARG(y) + .012; Lm.append((x, y, float(encosto(np.float64(x), np.float64(max(y, .46))))))
    add_r(Lm, .046, 3, 'rolo-costas', est=15, vezes=m2, up=(0, 0, 1)); xs = np.linspace(-.47, .47, 13); add_r([(x, float(ARCO(x)) + .006, float(encosto(np.float64(x), np.float64(ARCO(x))))) for x in xs], .046, 3, 'rolo-topo', est=17, up=(0, 0, 1))
    # the arms: a bundle that comes from the back, dips and turns in on itself in front, over a post
    ex = .545; br = f.suave([(.47, .98, -.27), (.515, .965, -.14), (ex, .875, .05), (ex, .800, .20), (ex, .775, .30)], 40); esp_ = np.array([[ex, .775 - .070 + .070 * math.exp(-.62 * a / TAU * 1.6) * math.cos(a), .30 + .070 * math.exp(-.62 * a / TAU * 1.6) * math.sin(a)] for a in np.linspace(.15, TAU * 1.05, 30)])
    add_r(np.concatenate([br, esp_]), .040, 4, 'braco', lado=18, est=46, vezes=m2, cada=.13, up=(1, 0, 0)); add_r([(.500, .45, .33), (.530, .56, .325), (ex, .665, .315)], .036, 4, 'poste', est=6, vezes=m2, up=(0, 0, 1), cada=.10)
    al, lv = disco_mosaico(.046, 90); add('botao', al.r(rot_y(math.pi / 2)).t(ex + .036, .705, .300), lv.r(rot_y(math.pi / 2)).t(ex + .036, .705, .300), m2, id=5, peso=1.5, gaiola=.010)
    al, lv = disco_mosaico(.050, 90); add('remate', al.r(rot_x(-math.pi / 2)).t(x1, .494, z1 + .002), lv.r(rot_x(-math.pi / 2)).t(x1, .494, z1 + .002), m2 + [mat(t=(0, .001, z0 - z1)) @ M for M in m2], id=5, peso=1.5, gaiola=.010)  # (over the corners, where the bundles meet)
    # the disc behind the king's head
    al, lv = disco_mosaico(.235); y = 1.42; R_ = rot_x(-.11); z = float(encosto(np.float64(0), np.float64(y))) + .040; add('disco', al.r(R_).t(0, y, z), lv.r(R_).t(0, y, z), id=5, peso=1.35, gaiola=.014); print('  corpo do trono, %.0f s' % (time.time() - t0), flush=True)
    # the hide and its head, its paws
    q, larg = pele_onca(); p.append(q); m = cabeca_onca(); M = lambda a: a.s(1.22).r(rot_x(.22)).t(.335, .270, .520); lv = f.decima(f.remalha(f.Malha(m.V, m.tri()), .0045, 1), 3000, uv=False); add('onca', M(m), M(f.fecha_normais(f.abre(lv, 60), 60)), id=7, peso=1.6, gaiola=.010)
    pata = [E3((0, 0, 0), (.050, .036, .044)), T3([(-.02, .30, -.045), (-.006, .16, -.030), (0, .02, -.010)], [.062, .052, .040], .02, achata=((0, 0, 1.), .55))] + [E3((.026 * i, -.022, .022), (.0145, .017, .022), .006) for i in (-1.45, -.5, .5, 1.45)]; garra = [C3((.026 * i, -.030, .038), (.026 * i, -.050, .036), .005, .0015) for i in (-1.45, -.5, .5, 1.45)]; m = f.barro(pata + garra, .0028); por_grupo(m, [(pata, '#cf9443', 0), (garra, '#2a201a', .001)]); c, esc = rosetas(m.V[:, 1], m.V[:, 0] + m.V[:, 2] * .5, .046, .015, 4); k = m.A['r'] > .3; cl = passo(-.010, -.030, m.V[:, 1])[:, None]; c = c * (1 - cl) + t.lin('#ecdcb8') * cl
    for i, n in enumerate('rgb'): m.A[n] = np.where(k, c[:, i], m.A[n]).astype(np.float32)
    lv = f.decima(f.remalha(f.Malha(m.V, m.tri()), .006, 1), 700, uv=False); B_ = lambda a: a.r(rot_z(.10)).t(.555, .195, .512); add('pata', B_(m), B_(f.fecha_normais(f.abre(lv, 60), 60)), [np.eye(4), mat(t=(.672, 0, 0)) @ f.ESPELHO], id=7, peso=1.2, gaiola=.010); print('  onça, %.0f s' % (time.time() - t0), flush=True)
    # the crest: three ranks of plumes opening from the back's top, a red band with discs of gold over their roots
    kinds = (('azul', .56, .100, ('#2b6349', '#3d6286', '#c9a24a')), ('fogo', .40, .092, ('#96291f', '#d39a34', '#1d1b1a')), ('agua', .25, .078, ('#2a8f8c', '#eadfc6', '#1d1b1a')))
    for i, (nome, L, w, cs) in enumerate(kinds):
        n = (21, 20, 21)[i]; q = pena_peca(nome, L, w, cs, 10 + i, modelo='pena', semente=30 + i, peso=1.1, curl=.14); q.vezes = []
        for k in range(n): a = (k / (n - 1) - .5) * 2; x = a * .455; an = a * 1.12; y = float(ARCO(x)); d = np.array([math.sin(an), math.cos(an), -.10]); z = float(encosto(np.float64(x), np.float64(y))); q.vezes.append(pousa((x, y + .012, z - .018 + .017 * i), d, (0, .1, 1), 1 - .22 * abs(a) ** 2 + .03 * math.cos(k * 2.6), 1.0, .02 + .06 * i))
        p.append(q)
    al, lv = disco_mosaico(.050, 90); add('ouro', al, lv, [mat(rot_x(-.12) @ rot_z(-a_ * 1.0), (a_ * .455, float(ARCO(a_ * .455)) + .010, float(encosto(np.float64(a_ * .455), np.float64(1.85))) + .046)) for a_ in np.linspace(-1, 1, 9)], id=5, peso=1.5, gaiola=.010, modelo='pena')
    n = sum(len(q.leve.tri()) * len(q.vezes) for q in p); print('  trono: %d tri' % n, {q.nome: len(q.leve.tri()) * len(q.vezes) for q in p}, flush=True); dens = f.empacota(p, tam, 5); print('  densidade %.0f pontos/m, %.0f s' % (dens, time.time() - t0), flush=True); m = f.grava(p, tam, MASC, ao_longe=.35, ao_perto=.02); return p, m, dens


def junta_cantos(p):
    """The posts of the seat's front corners up to under their discs, and the discs a little smaller: no hollow where the bundles meet."""
    em_ = lambda c, k: mat(t=c) @ np.diag([*k, 1.0]) @ mat(t=(-c[0], -c[1], -c[2])); out = []
    for q in p:
        if q.nome == 'rolo-canto': q = vezes(q, [M @ em_((0, .125, 0), (1, 1.066, 1)) for M in q.vezes])
        if q.nome == 'remate': c = q.leve.V.mean(0); q = vezes(q, [M @ em_(c, (.86, 1, .86)) for M in q.vezes])
        out.append(q)
    return out


@feito
def trono(tam=TAM or 2048):
    p, m, dens = assado('trono', lambda: _trono(tam)); p = junta_cantos(p); T = t.Tela(m, dens); T.poe(pinta(T, m, .16, .64)); d_ = np.clip(1 - np.hypot(T.P[..., 0], T.P[..., 1] - 1.42) / .42, 0, 1) * (T.P[..., 1] > 1.0); T.suja('#24160e', .60, .10, (1 - .55 * T.id(5)) * (1 - .9 * t.passo(.05, .35, d_))); T.gasta(.25, 1.25); ou = t.passo(.45, .55, T['ou']); T.poe(t.ouro(T, rug=.28, falha=.03), ou); a, n, o = T.fim(ao=.75)  # (no ring of soot round the disc of the back: it hangs a finger off the reed, it is not a chimney)
    guarda('trono', {'trono': dict(t=(a, n, o))}, {'trono': dict(set='trono', lods=f.lods(p), anc=dict(assento=(0, .505, .08)))})


# ------------------------------ the warriors' pillar ------------------------------
def _folhas(rapido):
    import asteca_canon as ac; ppm = 420 if rapido else 780; out = {}
    for k, E in (('aguia', ac.painel('aguia', ppm=ppm)), ('onca', ac.painel('onca', ppm=ppm)), ('greca', ac.faixa('greca', ppm=ppm)), ('discos', ac.faixa('discos', ppm=ppm))): z, c, r, m, d = E.campos(.004 if k in ('aguia', 'onca') else 0, .06); out[k] = (z, c, m, E.w, E.h, ppm)
    return out
LUGAR = dict(aguia=(.42, .44), onca=(3.44, .44), greca=(0, .465), discos=(3.04, .465))  # (each sheet where it is baked: the height of its foot, how far out its ground — its raised edge, .010 more, meets its neighbour's at the corner)


def _pilar(tam):
    t0 = time.time(); F = _folhas(tam < 1024); p = []
    for i, (k, (z, c, met, w, h, ppm)) in enumerate(F.items()):
        y0, d = LUGAR[k]; pas = .0019 if tam > 1024 else .0036; z2 = nd.gaussian_filter(z, pas * ppm * .45); nx, ny = int(w / pas), int(h / pas); le = lambda I, X, Y: nd.map_coordinates(I, [((h - Y) * ppm - .5).ravel(), (X * ppm - .5).ravel()], order=1, mode='nearest').reshape(X.shape)
        def malha(xs, ys, I): X, Y = np.meshgrid(xs, ys, indexing='ij'); m = f.grade(np.stack([X - w / 2, Y + y0, d + le(I, X, Y)], -1), uv=np.stack([X, Y], -1)); m.F = m.F if m.normais()[len(ys) + 1] @ [0, 0, 1] > 0 else m.F[:, ::-1]; return m
        al = malha(np.linspace(0, w, nx), np.linspace(0, h, ny), z2); gr = nd.gaussian_filter(z, .030 * ppm); lx, ly = (8, 24) if k in ('aguia', 'onca') else (8, 5); beira = np.minimum(1, np.minimum(*np.meshgrid(np.minimum(np.arange(z.shape[1]), np.arange(z.shape[1])[::-1]), np.minimum(np.arange(z.shape[0]), np.arange(z.shape[0])[::-1]))) / (.03 * ppm)); lv = malha(np.linspace(0, w, lx), np.linspace(0, h, ly), gr * beira + .010 * (1 - beira))
        p.append(Peca(k, al, f.fecha_normais(lv, 60), None, id=1 + i, gaiola=.050, modelo=k, peso=1.0 if k in ('aguia', 'onca') else .85))
    def laje(face, a, b): q = np.maximum(np.abs(a), np.abs(b)); c = np.where((q > .43)[..., None], t.lin('#d8a548'), np.where((q > .39)[..., None], t.lin('#17604f'), t.lin('#7d2219'))); return .003 * (np.abs(q - .41) > .022) + 0 * a, dict_cor(c)
    p.append(Peca('laje', f.caixa_alta(1, .06, 1, .006, .006, laje).t(0, -.03, 0), f.caixa(1, .06, 1, 0, faces='Y').t(0, -.03, 0), None, id=9, gaiola=.02, modelo='laje', peso=.18)); dens = f.empacota(p, tam, 5); print('  pilar: densidade %.0f pontos/m, %.0f s' % (dens, time.time() - t0), flush=True); m = f.grava(p, tam, (), ao_longe=.30, ao_perto=.02); return p, m, dens


@feito
def pilar(tam=TAM or 2048):
    p, m, dens = assado('pilar', lambda: _pilar(tam)); F = _folhas(tam < 1024); T = t.Tela(m, dens); m = dict(m); m.update({k: np.zeros(T.rug.shape, np.float32) for k in 'rgb'}); ou = np.zeros(T.rug.shape, np.float32); T.m = m
    for i, (k, (z, c, met, w, h, ppm)) in enumerate(F.items()):  # (the colour read from the drawing itself, point by point: finer than any sculpture could carry it)
        q = T.id(1 + i) > .5; X, Y = T.P[q, 0] + w / 2, T.P[q, 1] - LUGAR[k][0]; at = [(h - Y) * ppm - .5, X * ppm - .5]
        for j, n in enumerate('rgb'): m[n][q] = nd.map_coordinates(c[..., j], at, order=1, mode='nearest')
        ou[q] = nd.map_coordinates(met, at, order=1, mode='nearest')
    q = T.id(9) > .5; m['r'][q], m['g'][q], m['b'][q] = t.lin('#7d2219'); T.poe(pinta(T, m, .30, .66, sob='#c8b48c')); T.suja('#22130d', .85, .10); T.gasta(.35, 1.30); T.poe(t.ouro(T, rug=.32, falha=.05), t.passo(.45, .55, ou)); a, n, o = T.fim(ao=1.0)
    q = {k.nome: k for k in p}
    def em(k, y, passo_=0, s=1.0, lados=(0, 1, 2, 3)):  # (a sheet with its foot at y, on those sides, out by passo_ and wider by as much)
        w, y0, d = F[k][3], *LUGAR[k]; e = (w / 2 + passo_) / (w / 2); return [mat(rot_y(j * math.pi / 2)) @ np.array([[e, 0, 0, 0], [0, s, 0, y - y0 * s], [0, 0, 1, passo_], [0, 0, 0, 1.]]) for j in lados]
    laj = lambda y, L, baixo=False: mat(rot_x(math.pi) if baixo else None, (0, y, 0)) @ np.diag([L, 1, L, 1.])
    e = 2.77 / 2.62; pecas = [vezes(q['aguia'], em('aguia', .42, 0, e, (0, 2)) + em('aguia', 3.59, 0, e, (1, 3))), vezes(q['onca'], em('onca', .42, 0, e, (1, 3)) + em('onca', 3.59, 0, e, (0, 2))), vezes(q['greca'], em('greca', 0) + em('greca', 6.36) + em('greca', 7.18, .10)), vezes(q['discos'], em('discos', 3.19) + em('discos', 6.78, .05)),
             vezes(q['laje'], [laj(.42, .98), laj(3.19, .98, True), laj(3.59, .98), laj(6.36, .98, True), laj(6.78, 1.08, True), laj(7.18, 1.18, True), laj(7.60, 1.18)])]
    guarda('pilar', {'pilar': dict(t=(a, n, o))}, {'pilar': dict(set='pilar', lods=f.lods(pecas))})


# ------------------------------ the fan of plumes behind the throne ------------------------------
CY = .985
def _penacho(tam):
    t0 = time.time(); p = []; R4 = (('longa', 1.22, .260, ('#2b6349', '#3d6286', '#c9a24a'), 27, .96, .055, 0), ('media', .80, .205, ('#3f847c', '#8a2c22', '#eadfc6'), 26, .82, .115, .5), ('curta', .56, .160, ('#96291f', '#d39a34', '#1d1b1a'), 25, .62, .175, 0), ('mini', .34, .120, ('#d39a34', '#1c6b4b', '#1d1b1a'), 26, .50, .230, .5))
    for i, (nome, L, w, cs, n, r0, z, m_) in enumerate(R4):
        q = pena_peca(nome, L, w, cs, 10 + i, modelo=nome, semente=60 + i, curl=.10); q.vezes = []
        for k in range(n): a = ((k + .5) / n - .5) * 2; an = a * math.radians(116); d = np.array([math.sin(an), math.cos(an), 0]); q.vezes.append(pousa(np.array([0, CY, z + .012 * (k % 2)]) + d * r0, d, (0, 0, 1), (1 + (.05 if k % 2 else -.02) * (i == 0)) * (1 if i else (1 - .10 * abs(a) + .02)), 1.0, .05))
        p.append(q)
    an = np.radians(np.linspace(-118, 118, 200)); arco = lambda r, z: [(math.sin(x) * r, CY + math.cos(x) * r, z) for x in an]; p.append(rolo(arco(1.205, .235), .030, 3, 'cinta', cada=.12, cor_fio=('#96291f', '#1d1b1a'), lado=8, est=36, modelo='cinta', up=(0, 0, 1), peso=.6)); p.append(rolo(arco(.86, .275), .024, 3, 'cinta2', cada=.10, cor_fio=(TURQ, '#96291f'), lado=8, est=28, modelo='cinta', up=(0, 0, 1), peso=.6))
    al, lv = disco_mosaico(.078, 130); p.append(Peca('botao', al, lv, [mat(rot_z(-x), (math.sin(x) * r, CY + math.cos(x) * r, z)) for r, z, n in ((1.205, .262, 15), (.86, .296, 13)) for x in np.radians(np.linspace(-108, 108, n))], id=5, gaiola=.012, modelo='botao', peso=1.4)); al, lv = disco_mosaico(.52, 330); p.append(Peca('sol', al, lv, [mat(t=(0, CY, .27))], id=5, gaiola=.03, modelo='sol', peso=.75))
    # the hide the plumes are sewn to, behind everything: nothing is seen through
    x = np.linspace(-1, 1, 25); fu = lambda n_, z: np.concatenate([[(0, CY, z)], [(math.sin(a) * 1.5, CY + math.cos(a) * 1.5, z) for a in np.radians(np.linspace(-116, 116, n_))]]); V = fu(33, .045); T_ = [(0, i + 1, i) for i in range(1, 33)]; lv = f.Malha(V, T_, uv=V[:, :2]); al = f.Malha(V, T_, dict_cor(np.zeros((34, 3)) + t.lin('#4a1f15'))); lv.F = lv.F if lv.normais()[0][2] > 0 else lv.F[:, ::-1]; al.F = lv.F; p.append(Peca('couro', al, f.fecha_normais(lv, 60), None, id=8, gaiola=.01, modelo='couro', peso=.10))
    print('  penacho: %d tri' % sum(len(q.leve.tri()) * len(q.vezes) for q in p), flush=True); dens = f.empacota(p, tam, 5); print('  densidade %.0f pontos/m, %.0f s' % (dens, time.time() - t0), flush=True); m = f.grava(p, tam, MASC, ao_longe=.35, ao_perto=.025); return p, m, dens


@feito
def penacho(tam=min(TAM or 2048, 1024) if TAM else 2048):
    p, m, dens = assado('penacho', lambda: _penacho(tam)); T = t.Tela(m, dens); T.poe(pinta(T, m, .14, .66)); T.suja('#1c120d', .8, .10); T.gasta(.25, 1.25); T.poe(t.ouro(T, rug=.28, falha=.03), t.passo(.45, .55, T['ou'])); a, n, o = T.fim(ao=1.0)
    # the plume as long as the sheet is wide: the pieces fill less than its lower half, and only that half is kept, twice as wide as it is high
    l = f.lods(p); assert max(float(q[2][:, 1].max()) for q in l) < .49; h = a.shape[0] // 2; vao = nd.binary_dilation(np.asarray(m['ok']) > .5, iterations=20)[h:]; a, n, o = (np.asarray(k)[h:].copy() for k in (a, n, o)); n[~vao] = (0, 0, 1)
    # (its pictures are the «leque»: «penacho» is the mural's, in the pack's other file — L-2577)
    guarda('penacho', {'leque': dict(t=(a, n, o))}, {'penacho-relevo': dict(set='leque', lods=[(V, N, uv * [1, 2], F) for V, N, uv, F in l])})


if __name__ == '__main__': A.main()
