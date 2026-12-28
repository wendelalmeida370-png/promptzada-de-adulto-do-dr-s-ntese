# romano_festa: the summer dining room's furniture — the couch with its bronze ends (a mule crowned with ivy, a youth's bust in a roundel), the low table
# on three panthers, the marble sideboard two griffins carry, the musician's dais, and the small things of the feast (cup, jug, plate, wreath), each empty:
# what stands on them is another's to lay (planos/vitrine.md §3, the group «corte»). The same bench as romano.py, and its acanthus.
#   NOBRE_RASCUNHO=/tmp/x VENV/bin/python arte/nobre/povos/romano_festa.py leito [mesa aparador loica] [ver] [tinta]
#   … pacote      writes js/nobre-romano-corte.js («mais»: only its list of the group's other files)
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(AQUI), AQUI]
import forma as f, tinta as t, grego as gr, romano as ro
from atelie import Atelie
from cores import ROMANO as K
from scipy import ndimage as nd
from forma import Peca, TAU, le_img, mat, nrm, rot_x, rot_y, rot_z, v3, u, tira

A = Atelie('romano', grupo='corte', herois=('festa_aparador',), Q=dict(festa_leito=dict(a=44, n=36, o=42), festa_mesa=dict(a=44, n=36, o=42), festa_aparador=dict(a=40, n=38, o=42), festa_loica=dict(a=40, n=32, o=36)), relevo=dict(festa_leito=.45, festa_mesa=.45, festa_aparador=.45, festa_loica=.4))
feito, assado, guarda = A.feito, A.assado, A.guarda
Q90 = math.pi / 2; P = f.passo; S2 = (1, -1)
E = lambda c, r, k=0.0, R=None: u(f.Ellipsoid(v3(*c), r, R), k)
C2 = lambda a, b, ra, rb, k=0.0: u(f.RoundCone(v3(*a), v3(*b), ra, rb), k)
TB = lambda p, r, k=0.0, **q: u(f.Tubo(p, r, **q), k)
FU = lambda c, r, k=0.0, R=None: tira(f.Ellipsoid(v3(*c), r, R), k)                 # (a hollow)
SU = lambda p, r, k=0.0, **q: tira(f.Tubo(p, r, **q), k)                            # (a groove)
M4 = lambda x=0, y=0, z=0, ry=0.0, rx=0.0, rz=0.0, s=1.0: mat(rot_y(ry) @ rot_x(rx) @ rot_z(rz), (x, y, z), s); D4 = lambda *k: np.diag([*k, 1.0])


def em(o, y, z, s=1.0):
    """The frame of a leaf: its root at o, growing toward y, its face to z."""
    z = nrm(z); y = np.asarray(y, float); y = nrm(y - z * (y @ z)); return mat(np.stack([np.cross(y, z), y, z], 1), o, s)


# ------------------------------ the bench ------------------------------
TODOS4 = [D4(1, 1, 1), D4(-1, 1, 1), D4(1, 1, -1), D4(-1, 1, -1)]                    # (a quarter, and its three mirrors)


def laje(a, b, r, n, prof, topo=None, lado=None, dobra=None, baixo=True, off=(0, 0, 0)):
    """A quarter (x ≥ 0, z ≥ 0) of a round-cornered slab of half sizes a × b, corner r: n = (steps along x, along z, round half a corner); prof [(out, y)] from its foot up, the last the rim of its top.
    topo(x, z) → (up, {mask}) on its face; lado(s, v, y) → (out, {mask}) on its side, s metres from the middle of its short end, v along prof; dobra(V) bends it whole."""
    pr = np.asarray(prof, float); tx, tz = [np.concatenate([np.linspace(0, 1, k + 1), 1 + np.linspace(0, 1, n[2] + 1)[1:]]) for k in n[:2]]
    def lugar(TX, TZ, o):
        dx, dz = np.maximum(TX - 1, 0), np.maximum(TZ - 1, 0); m, h = np.maximum(dx, dz), np.hypot(dx, dz); k = np.where(h > 1e-9, m / np.maximum(h, 1e-9), 1); ro = r + o; return np.minimum(TX, 1) * (a - r) + dx * k * ro, np.minimum(TZ, 1) * (b - r) + dz * k * ro, dx * k, dz * k
    out = []; ax, az = np.concatenate([np.full(len(tz), 2.0), tx[::-1][1:]]), np.concatenate([tz, np.full(len(tx) - 1, 2.0)]); X0, Z0, nx, nz = lugar(ax, az, 0.0); s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(X0), np.diff(Z0)))]); v = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pr, axis=0).T))]); S, V = np.meshgrid(s, v, indexing='ij')
    X, Z, _, _ = lugar(ax[:, None], az[:, None], pr[None, :, 0]); Y = np.broadcast_to(pr[:, 1], X.shape); d, M = lado(S, V, Y) if lado else (0 * X, {}); tg = nrm(np.gradient(pr, axis=0)) if len(pr) > 2 else np.tile([[0, 1.]], (len(pr), 1)); fo, su = tg[:, 1], -tg[:, 0]; Q = np.stack([X + d * fo * nx[:, None], Y + d * su, Z + d * fo * nz[:, None]], -1)
    out.append(f.grade(Q, uv=np.stack([S + 3, V], -1), A={k: np.broadcast_to(q, S.shape).ravel() for k, q in M.items()}))
    for i, sg in ((-1, 1), (0, -1)) if baixo else ((-1, 1),):
        X, Z, _, _ = lugar(*np.meshgrid(tx, tz, indexing='ij'), pr[i, 0]); d, m_ = topo(X, Z) if topo and sg > 0 else (0 * X, {k: 0 for k in M}); out.append(f.grade(np.stack([X, pr[i, 1] + d, Z], -1), uv=np.stack([X + (0 if sg > 0 else 6), Z], -1), A={k: np.broadcast_to(m_.get(k, 0), X.shape).ravel() for k in {**M, **m_}}))
    c = v3(a * .4, pr[:, 1].mean(), b * .4)
    for k, q in enumerate(out):
        for z_ in {k_ for g in out for k_ in g.A} - set(q.A): q.A[z_] = np.zeros(len(q.V))
        N = q.normais(); vi = (N * (q.V - c)).sum() if k == 0 else N[:, 1].sum() * (1 if k == 1 else -1)
        if vi < 0: q.F = q.F[:, ::-1]
        if dobra: q.V = dobra(q.V)
        q.V = q.V + v3(*off)
    return f.junta(*out)


def liso(m, ang=50): return f.fecha_normais(f.Malha(m.V, m.tri(), uv=m.uv), ang)


def meia(alta, tri, vox=.004, ang=66, peso=None, eps=.0016):
    """The light one of a sculpture that is the same on both sides, only its half x ≥ 0, cut clean on the middle plane: the mirror closes it, and its picture is spent once."""
    m = f.remalha(alta, vox, 1); m = f.grandes(m, .004); m = f.decima(m, tri * 2, uv=False, simetria=True, peso=None if peso is None else peso(m.V)); V = m.V.copy(); V[np.abs(V[:, 0]) < eps, 0] = 0
    x = V[:, 0]; Fs = []; novos = {}; Vn = list(V)
    def corte(i, j):
        k = (min(i, j), max(i, j))
        if k not in novos: q = V[k[0]] + (V[k[1]] - V[k[0]]) * (x[k[0]] / (x[k[0]] - x[k[1]])); q[0] = 0; novos[k] = len(Vn); Vn.append(q)
        return novos[k]
    for T in m.tri():
        poli = []
        for i, j in zip(T, np.roll(T, -1)):
            if x[i] >= 0: poli.append(int(i))
            if x[i] * x[j] < 0: poli.append(corte(int(i), int(j)))
        Fs += [(poli[0], poli[k], poli[k + 1]) for k in range(1, len(poli) - 1)]
    V, F = np.array(Vn), np.array(Fs); F = F[V[F][:, :, 0].max(1) > 1e-6]; T = V[F]; F = F[np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-9]
    w = f.fecha_normais(f.abre(f.enxuga(f.Malha(V, F)), ang), 62); N = w.N.copy(); k = np.abs(w.V[:, 0]) < 1e-6; N[k, 0] = 0; w.N = nrm(N); return w


def _longe(q, a, b): w = b - a; return np.linalg.norm(q - a - np.clip((q - a) @ w / (w @ w), 0, 1)[:, None] * w, axis=1)


def magro(P_, n):
    """The n points of a dense profile that tell it best — always the one that is farthest from the line so far —: the light model's own line, that never leaves the high one."""
    P_ = np.asarray(P_, float); k = [0, len(P_) - 1]
    while len(k) < n:
        d = [_longe(P_[a + 1:b], P_[a], P_[b]) if b - a > 1 else np.zeros(1) for a, b in zip(k, k[1:])]; j = int(np.argmax([q.max() for q in d])); k = sorted(k + [k[j] + 1 + int(np.argmax(d[j]))])
    return P_[k]


def lods(p, frac=.21, mais=dict(grifo=.29, remate=.5)):
    """The two levels. Every piece makes its own far one: joined first, as f.lods does, the four quarters of a slab share their uv at the mirror's line,
    and the thinning runs across it — far away the border of the table, the discs of the dais and the vine were gone."""
    for q in p: n = len(q.leve.tri()); q.longe = q.leve if n <= 12 else f.fecha_normais(f.decima(f.Malha(q.leve.V, q.leve.tri(), uv=q.leve.uv), max(6, int(n * mais.get(q.nome, frac))), uv='mantem'), 70)
    return f.lods(p)


def conta(p):
    c = {}
    for q in p: c[q.modelo] = c.get(q.modelo, 0) + len(q.leve.tri()) * len(q.vezes)
    return c


def varinha(C, r, ns=20, nc=160, lados=8, passos=12, rel=None, up=None):
    """A bent bar of round section along C, r a number or [(way 0..1, radius)]: → (high, light)."""
    R = (lambda n: np.interp(np.linspace(0, 1, n), *np.array(r).T)) if np.ndim(r) else (lambda n: np.full(n, r)); C = f.suave(C, 300); h = f.varre(f.redonda(ns, 1.0), f.reparte(C, nc), escala=R(nc), relevo=rel, up=up); l = f.varre(f.redonda(lados, 1.03), f.reparte(C, passos), escala=R(passos), up=up); return h, liso(f.Malha(l.V, l.tri(), uv=l.uv * [1, float(np.mean(R(passos)))]), 80)


# ------------------------------ the beasts ------------------------------
def posto(prims, M):
    """Prims in their own frame, stood by M: one by one, so each keeps its blend."""
    s = abs(np.linalg.det(M[:3, :3])) ** (1 / 3); out = []
    for p in prims: q = f.Movido([f._op(f._so(p), 'u', 0)], M); q.op, q.k = p.op, p.k * s; out.append(q)
    return out


def pantera(boca=1.0):
    """A panther's head, its skull's middle at the origin, looking to +Z, .10 wide at the cheekbones, .15 long: a flat brow, a long square muzzle, the lip cleft, small slanting eyes set wide, the jaw dropped."""
    j = .010 * boca; Q = [E((0, .012, -.020), (.041, .037, .050), 0), E((0, .024, .010), (.031, .020, .030), .012), TB([(0, .020, .024), (0, .0135, .050), (0, .0065, .070)], [.0185, .0150, .0115], .012), E((0, -.003, .036), (.0240, .0130, .0330), .010), E((0, -.012, -.030), (.040, .036, .036), .02)]
    for s in S2:
        Q += [E((.0275 * s, -.004, .010), (.0170, .0170, .0280), .016, rot_y(-.22 * s)), TB([(.0250 * s, -.006, .022), (.0180 * s, -.0070, .044), (.0120 * s, -.0088, .0635)], [.0115, .0118, .0112], .009), TB([(.0290 * s, -.020, -.012), (.0215 * s, -.030 - j * .4, .022), (.0095 * s, -.0315 - j, .052)], [.0150, .0100, .0085], .008)]
    Q += [E((0, -.0310 - j, .0600), (.0125, .0085, .0110), .007), FU((0, -.0215 - j * .5, .058), (.0160, .0035 + j * .55, .0300), .003), SU([(-.0265, -.0215, .026), (-.0190, -.0215 - j * .4, .044), (-.0120, -.0205 - j * .3, .066)], .0022 + j * .10, .002), SU([(.0265, -.0215, .026), (.0190, -.0215 - j * .4, .044), (.0120, -.0205 - j * .3, .066)], .0022 + j * .10, .002)]
    if boca > .4:
        Q += [E((0, -.0290 - j * .85, .046), (.0085, .0042, .0190), .001)]   # (the tongue, the four great teeth)
        for s in S2: Q += [C2((.0092 * s, -.0165, .0705), (.0088 * s, -.0265, .0720), .0032, .0008, .001), C2((.0078 * s, -.0270 - j, .0665), (.0082 * s, -.0180 - j * .6, .0690), .0027, .0007, .001)]
    Q += [E((0, .0075, .0775), (.0098, .0062, .0052), .002), SU([(0, .0020, .0835), (0, -.0060, .0805), (0, -.0125, .0785)], .0012, .001)]
    for s in S2:
        Q += [FU((.0056 * s, .0048, .0835), (.0024, .0018, .0030), .001), TB([(.0060 * s, .0270, .0400), (.0190 * s, .0315, .0375), (.0340 * s, .0245, .0215)], [.0038, .0056, .0042], .007), FU((.0205 * s, .0165, .0450), (.0120, .0070, .0085), .005), u(f.Sphere(v3(.0195 * s, .0165, .0352), .0088), .0008)]
        e = lambda x, y, z: (x * s, y, z); Q += [TB([e(.0098, .0118, .0455), e(.0140, .0195, .0446), e(.0205, .0228, .0425), e(.0282, .0215, .0360)], [.0016, .0026, .0028, .0018], .0015), TB([e(.0098, .0118, .0455), e(.0160, .0104, .0445), e(.0230, .0122, .0405), e(.0282, .0205, .0360)], [.0016, .0021, .0022, .0016], .0015), SU([e(.0100, .0110, .0470), e(.0088, .0045, .0540), e(.0105, -.0010, .0610)], .0011, .001)]
        for i in range(3): Q += [SU([(.0105 * s, .0020 - i * .0048, .0760 - i * .001), (.0205 * s, -.0010 - i * .0050, .0680)], .0007, .0008)]     # (the whiskers' rows)
        Q += [E((.0345 * s, .0440, -.0180), (.0150, .0175, .0080), .005, rot_y(.55 * s) @ rot_z(-.42 * s)), FU((.0365 * s, .0455, -.0110), (.0098, .0122, .0070), .002, rot_y(.55 * s) @ rot_z(-.42 * s))]
    return Q


def patada(e=1.0, garra=True):
    """A great cat's paw planted, its heel at the origin, facing +Z, .11 wide, .13 long, .075 high at e = 1: four toes from their knuckles, the tendons between, the claws half out."""
    q = lambda x, y, z: (x * e, y * e, z * e); r = lambda *k: tuple(np.array(k) * e); Q = [E(q(0, .030, .022), r(.037, .030, .040), 0), E(q(0, .052, .002), r(.029, .040, .032), .018 * e)]
    for k in (-1.5, -.5, .5, 1.5):
        x = k * .0222; z = .052 + (.014 if abs(k) < 1 else 0); a = k * .10; Q += [TB([q(x * .74, .044, z - .030), q(x * .95, .0375, z - .002), q(x * 1.02, .0200, z + .019)], np.array([.0125, .0142, .0118]) * e, .007 * e), E(q(x * 1.03, .0135, z + .020), r(.0122, .0128, .0155), .003 * e)]
        if garra: Q += [TB([q(x * 1.04, .0200, z + .028), q(x * 1.06, .0150, z + .0390), q(x * 1.07, .0060, z + .0425)], np.array([.0050, .0038, .0008]) * e, .001 * e)]
    for k in (-1, 0, 1): x = k * .0222; Q += [SU([q(x * .85, .058, .030), q(x * .99, .046, .058), q(x * 1.02, .012, .090)], np.array([.0010, .0024, .0030]) * e, .003 * e)]
    return Q


def pata(e=1.0):
    """A great cat's paw, short and broad, .094 wide, .112 long, .050 high at e = 1, its heel at the origin, facing +Z: four round toes held together, a short claw half drawn in each."""
    q = lambda x, y, z: (x * e, y * e, z * e); r = lambda *k: tuple(np.array(k) * e); Q = [E(q(0, .024, .026), r(.0400, .0235, .0420), 0), E(q(0, .038, .010), r(.0290, .0220, .0300), .016 * e)]
    for k in (-1.5, -.5, .5, 1.5):
        x = k * .0226; z = .064 + (.012 if abs(k) < 1 else 0); Q += [TB([q(x * .70, .0350, z - .046), q(x * .93, .0325, z - .016), q(x, .0205, z + .008)], np.array([.0120, .0142, .0128]) * e, .008 * e), E(q(x * 1.01, .0145, z + .010), r(.0128, .0140, .0140), .004 * e), TB([q(x * 1.01, .0190, z + .0190), q(x * 1.02, .0120, z + .0262), q(x * 1.02, .0060, z + .0272)], np.array([.0038, .0030, .0010]) * e, .0012 * e)]
    for k in (-1, 0, 1): x = k * .0226; Q += [SU([q(x * .92, .0440, .046), q(x, .0370, .070), q(x * 1.02, .0100, .094)], np.array([.0006, .0017, .0024]) * e, .0035 * e)]
    return Q


ALT_MESA = .452
def monopode(h=.0016):
    """One leg of the table: a great paw, the shank drawn back and the thigh swelling into a cup of acanthus; out of it the breast, the neck and the head of a panther, a bracket of the bronze behind the head to bear the marble.
    Facing +Z, y 0 the floor, ALT_MESA the marble. → (body, leaves (high, light), the head's matrix)."""
    Q = posto(pata(1.0), M4(0, .021, -.006)) + [u(f.RBox(v3(0, .0095, .042), (.0540, .0095, .0650), .004), .0005), TB([(0, .056, .010), (0, .086, -.012), (0, .122, -.026), (0, .160, -.020), (0, .205, .002), (0, .245, .012)], [.0300, .0262, .0250, .0285, .0375, .0400], .014, n=50), TB([(0, .050, -.012), (0, .092, -.040), (0, .128, -.049), (0, .172, -.040), (0, .200, -.026)], [.0110, .0090, .0105, .0080, .005], .012), E((0, .118, -.044), (.0130, .0190, .0110), .012), TB([(.0385 * math.sin(a), .184, .004 + .0385 * math.cos(a)) for a in np.linspace(0, TAU, 25)], .0062, .002, liso=False)]
    for s in S2: Q += [TB([(.0200 * s, .215, .022), (.0205 * s, .165, .000), (.0150 * s, .105, -.008)], [.0120, .0110, .0050], .010), SU([(.0085 * s, .190, .034), (.0075 * s, .135, .004), (.0065 * s, .080, .024)], .0022, .008), SU([(.0270 * s, .175, -.020), (.0235 * s, .125, -.034), (.0190 * s, .080, -.022)], .0030, .008)]
    Q += [TB([(0, .240, .010), (0, .285, .020), (0, .325, .024), (0, .362, .020)], [.0400, .0420, .0370, .0330], .012, n=30), E((0, .292, .034), (.0310, .0400, .0260), .012), TB([(0, .330, -.004), (0, .375, -.020), (0, .412, -.026), (0, .440, -.026)], [.0290, .0190, .0165, .0215], .012), u(f.RBox(v3(0, ALT_MESA - .006, -.026), (.0300, .0060, .0300), .004), .002), TB([(-.022, ALT_MESA - .018, -.026), (.022, ALT_MESA - .018, -.026)], .0065, .003), FU((0, .245, .060), (.0025, .040, .012), .010)]
    Q += posto(pantera(.9), M4(0, .3800, .0430, 0, .10, 0, .76)); m = f.barro(Q, h, it=2, pad=.01); V = m.V; q = (V - [0, .3800, .0430]) @ rot_x(.10) / .76; ax = np.abs(q[:, 0])
    ol = P(.0095, .0089, np.linalg.norm(np.stack([ax - .0195, q[:, 1] - .0165, q[:, 2] - .0352], 1), axis=1)) * (q[:, 2] > .036)
    # the coat: rosettes chased in the bronze over the breast, the neck and the crown, to be inlaid dark
    from scipy import spatial; N = m.normais(); on = (V[:, 1] > .262) & (V[:, 1] < .425) & (V[:, 2] > -.022) & ~((q[:, 2] > .020) & (q[:, 1] > -.05)) & (N[:, 1] < .95); idx = np.nonzero(on)[0]; rs = np.random.default_rng(5); idx = idx[rs.permutation(len(idx))]; kd = spatial.cKDTree(V[idx]); tom = np.zeros(len(idx), bool); esc = []
    for i in range(len(idx)):
        if tom[i]: continue
        esc.append(idx[i]); tom[kd.query_ball_point(V[idx[i]], .0170)] = True
    C = V[esc]; d, i = spatial.cKDTree(C).query(V); e = V - C[i]; Ni = N[np.array(esc)][i]; a1 = nrm(np.cross(Ni, [.13, 1, .2])); a2 = np.cross(Ni, a1); an = np.arctan2((e * a1).sum(1), (e * a2).sum(1)); fa = np.array(esc)[i] % 7; mancha = np.maximum(P(.0006, -.0006, d - .0046 * (.52 + .48 * np.abs(np.cos(an * 2.5 + fa)))) * P(.0013, .0021, d), P(.0011, .0006, d)) * on
    m = m.desloca(-.0003 * mancha).marca(olho=ol, mancha=mancha, ouro=0 * ax); H, L = [], []
    # (a cup of five leaves laid to the thigh, only their tips turned out: standing free they were a ruff of spikes)
    for a, w, l, y0, r, fr in ((0, .070, .098, .186, .0365, .010), (1.24, .066, .092, .186, .0375, 0), (-1.24, .066, .092, .186, .0375, 0), (2.5, .066, .088, .186, .0390, 0), (-2.5, .066, .088, .186, .0390, 0)):
        al, lv = ro.folha_solta(w, l, [(r - .004, 0), (r + .0045, l * .30), (r + .0075 + fr * .5, l * .62), (r + .0120 + fr, l * .84), (r + .0190 + fr, l * .885), (r + .0235 + fr, l * .82)], 3, quinas=15, miolo=3, esp=.0050, fundo=.0070, px=.0005, lado=.012, borda=.0016); R = M4(0, y0, .008, a); H.append(al.move(R)); L.append(lv.move(R))
    return m, H, L


def mula(h=.0010):
    """A mule's head, proud of its wreath: the poll at the origin's back, looking to +Z, .135 long; its long ears laid out and back, the forelock, ivy round its brow. Its neck goes down and back from (0, .010, -.040). → (head, wreath (high))."""
    Q = [TB([(0, .026, -.036), (0, .028, -.008), (0, .015, .032), (0, -.004, .066), (0, -.013, .084)], [.0235, .0250, .0190, .0150, .0152], 0, n=30), TB([(0, .010, -.040), (0, -.020, -.058), (0, -.062, -.066)], [.0270, .0300, .0340], .014)]
    for s in S2:
        Q += [E((.0118 * s, -.0060, -.012), (.0135, .0265, .0265), .008), TB([(.0070 * s, -.0060, .012), (.0050 * s, -.0140, .040), (.0030 * s, -.0190, .064)], [.0140, .0110, .0100], .006), TB([(.0105 * s, -.0240, .004), (.0060 * s, -.0250, .040), (0, -.0280, .070)], [.0110, .0082, .0080], .008), TB([(.0165 * s, .0060, .010), (.0165 * s, .0000, .034), (.0120 * s, -.0100, .058)], [.0050, .0042, .0030], .006), E((.0085 * s, -.0100, .0880), (.0082, .0088, .0085), .004), FU((.0108 * s, -.0095, .0955), (.0032, .0050, .0052), .002, rot_z(.45 * s)), TB([(.0070 * s, -.0025, .0945), (.0135 * s, -.0045, .0925), (.0140 * s, -.0125, .0905)], [.0014, .0020, .0012], .0015)]
        Q += [TB([(.0130 * s, .0365, .010), (.0225 * s, .0335, .0020), (.0250 * s, .0245, -.0110)], [.0040, .0052, .0040], .004), FU((.0245 * s, .0225, .0045), (.0075, .0072, .0098), .004), u(f.Sphere(v3(.0178 * s, .0225, .0035), .0082), .0008)]
        e = lambda x, y, z: (x * s, y, z); Q += [TB([e(.0215, .0185, .0130), e(.0243, .0262, .0090), e(.0252, .0288, .0020), e(.0245, .0240, -.0060)], [.0011, .0017, .0018, .0011], .001), TB([e(.0215, .0185, .0130), e(.0248, .0172, .0060), e(.0252, .0185, -.0010), e(.0245, .0240, -.0060)], [.0010, .0014, .0014, .0010], .001), SU([e(.0235, .0100, .0020), e(.0215, .0050, .0160), e(.0185, .0020, .0300)], .0010, .003)]
        eq = TB([(.0130 * s, .0420, -.028), (.0220 * s, .0600, -.040), (.0310 * s, .0800, -.053), (.0350 * s, .0920, -.062)], [.0072, .0098, .0078, .0016], .004, n=24, achata=((s * .45, .15, .88), .62)); Q += [eq, SU([(.0185 * s, .0500, -.0275), (.0265 * s, .0660, -.0370), (.0335 * s, .0830, -.0495)], [.0030, .0058, .0020], .001)]
    Q += [E((0, -.0195, .0890), (.0100, .0050, .0080), .004), E((0, -.0305, .0820), (.0088, .0058, .0090), .004), SU([(-.0125, -.0235, .064), (-.0105, -.0250, .082), (0, -.0252, .0955), (.0105, -.0250, .082), (.0125, -.0235, .064)], .0013, .001)]
    m = f.barro(Q, h, it=2, pad=.01); V = m.V; ax = np.abs(V[:, 0]); ol = P(.0089, .0083, np.linalg.norm(np.stack([ax - .0178, V[:, 1] - .0225, V[:, 2] - .0035], 1), axis=1)) * (ax > .021); m.marca(olho=ol, ouro=0)
    # the mane: short, standing, combed to one side; the forelock between the ears
    out = []; na = f.suave([(0, .052, -.026), (0, .040, -.058), (0, .012, -.086), (0, -.026, -.100), (0, -.060, -.101)], 60)
    for i in range(13): c = na[int(3 + i * 4.2)]; tg = nrm(na[min(59, int(4 + i * 4.2))] - na[int(2 + i * 4.2)]); no = np.array([0, -tg[2], tg[1]]); no = no if no @ (c - v3(0, 0, -.045)) > 0 else -no; s = 1 if i % 2 else -1; p_ = [c - no * .010, c + no * .004 + v3(.004 * s, 0, 0), c + no * .011 + tg * .006 + v3(.009 * s, 0, 0), c + no * .010 + tg * .017 + v3(.013 * s, 0, 0)]; out.append(f.varre(f.redonda(14, 1.0), f.suave(p_, 26), escala=np.stack([.0078 * np.interp(np.linspace(0, 1, 26), [0, .4, .8, 1], [.9, 1, .55, .06])] * 2, 1), relevo=lambda U, V: .0007 * np.cos(V * 5)))
    for x0, d in ((-.006, -.010), (0, .002), (.006, .012)): out.append(f.varre(f.redonda(14, 1.0), f.suave([(x0 * .4, .046, -.030), (x0, .055, -.012), (x0 + d * .4, .047, .010), (x0 + d, .034, .024)], 26), escala=np.stack([.0062 * np.interp(np.linspace(0, 1, 26), [0, .4, .8, 1], [.8, 1, .6, .06])] * 2, 1), relevo=lambda U, V: .0006 * np.cos(V * 5)))
    fh, _ = gr.folha_de_hera(.00022); hed = []
    aro = lambda an: (v3(.0275 * math.sin(an), .022 + .0315 * math.cos(an), -.010 - .012 * (1 - math.cos(an))), nrm(v3(math.sin(an) * 1.15, math.cos(an), .28)))   # (the line of the wreath over the brow, and which way is out)
    for k, (an, la, e) in enumerate(((-1.75, -1, .40), (-1.32, 1, .46), (-.88, -1, .52), (-.44, 1, .56), (0, 1, .60), (.44, 1, .56), (.88, -1, .52), (1.32, 1, .46), (1.75, -1, .40))): o, n = aro(an); hed.append(fh.move(em(o + n * .0016, v3(-math.cos(an) * .55 * math.copysign(1, an), .35 * abs(math.sin(an)), la * .9), n + v3(0, 0, la * .25), e)))
    L = np.array([aro(a)[0] - aro(a)[1] * .0004 for a in np.linspace(-1.9, 1.9, 40)]); hed.append(f.varre(f.redonda(10, .0017), L))
    for an in (-1.1, -.66, -.22, .22, .66, 1.1):
        o, n = aro(an)
        for j in range(3): b = f.barro([E((0, 0, 0), (.0025,) * 3)], .0009, it=1); hed.append(b.move(mat(t=o + n * .0040 + v3(.0030 * (j - 1), 0, .0068 + (.0028 if j == 1 else 0)))))
    return m, out, [q.marca(ouro=1) for q in hed]


GRF = .595   # (the griffin's height: the slab it carries)
def grifo(h=.0026):
    """One of the two griffins of the sideboard, seated, facing +Z, its rump at z 0, y 0 the plinth, GRF the marble over it: a lion's body with its ribs and its haunch, a breast of feathers,
    an eagle's head with the ears of a horse and a comb down the nape. → (body, crest (high, light), wing (high, light) on its own side, x > 0)."""
    Q = [TB([(0, .150, .110), (0, .190, .190), (0, .255, .275), (0, .325, .350), (0, .385, .392), (0, .440, .412), (0, .492, .424)], [.0800, .0840, .0830, .0880, .0760, .0580, .0480], 0, n=70), E((0, .315, .385), (.070, .085, .062), .03)]
    for s in S2:
        # the haunch folded, the shank under it, the hind paw forward; the foreleg straight as a column
        Q += [E((.064 * s, .165, .150), (.0390, .1020, .0880), .010, rot_x(-.40)), E((.070 * s, .170, .222), (.0310, .0520, .0400), .014), SU([(.092 * s, .262, .150), (.104 * s, .255, .215), (.104 * s, .200, .268), (.092 * s, .130, .280)], .0046, .010), SU([(.108 * s, .200, .110), (.110 * s, .150, .160), (.104 * s, .105, .200)], .0050, .016), TB([(.078 * s, .070, .235), (.082 * s, .048, .165), (.082 * s, .040, .110)], [.0330, .0230, .0230], .014), TB([(.082 * s, .034, .110), (.084 * s, .024, .180), (.084 * s, .026, .225)], [.0230, .0190, .0200], .010)]
        Q += posto(patada(.74), M4(.084 * s, 0, .222, .06 * s)) + [SU([(.104 * s, .235, .225), (.109 * s, .170, .262), (.104 * s, .095, .270)], .0050, .012)]
        Q += [E((.0560 * s, .315, .372), (.0360, .0740, .0520), .016, rot_x(.20)), TB([(.0600 * s, .270, .374), (.0620 * s, .200, .368), (.0590 * s, .130, .384), (.0570 * s, .070, .392), (.0570 * s, .036, .390)], [.0390, .0300, .0245, .0200, .0215], .014, n=50), TB([(.0600 * s, .215, .345), (.0600 * s, .140, .362), (.0580 * s, .075, .372)], [.0110, .0085, .0060], .010)] + posto(patada(.80), M4(.0570 * s, 0, .388, .05 * s))
        for i in range(4): z = .238 + i * .027; Q += [SU([(.074 * s, .300 - .010 * i + .030, z - .012), (.0860 * s, .245 + .006 * i, z), (.0700 * s, .185 + .015 * i, z + .012)], .0032, .010)]
    H = [E((0, .5150, .4350), (.0370, .0370, .0460), .016), E((0, .5290, .4500), (.0310, .0215, .0370), .012), TB([(0, .5240, .4660), (0, .5220, .5000), (0, .5020, .5270), (0, .4720, .5320)], [.0260, .0225, .0135, .0018], .008, n=34), TB([(0, .4950, .4560), (0, .4830, .4860), (0, .4790, .5060)], [.0190, .0120, .0040], .006), FU((0, .4945, .5040), (.0140, .0045, .0220), .002)]
    for s in S2:
        H += [TB([(.0130 * s, .5410, .4860), (.0300 * s, .5410, .4650), (.0350 * s, .5290, .4350)], [.0050, .0085, .0055], .006), FU((.0335 * s, .5230, .4690), (.0085, .0085, .0130), .004), u(f.Sphere(v3(.0245 * s, .5220, .4650), .0112), .0008)]
        e = lambda x, y, z: (x * s, y, z); H += [TB([e(.0270, .5195, .4790), e(.0338, .5290, .4730), e(.0358, .5295, .4630), e(.0345, .5235, .4530)], [.0018, .0030, .0030, .0018], .0015), TB([e(.0270, .5195, .4790), e(.0340, .5148, .4710), e(.0355, .5155, .4610), e(.0345, .5235, .4530)], [.0018, .0025, .0025, .0018], .0015)]
        H += [SU([(.0225 * s, .4985, .4660), (.0190 * s, .5005, .4920), (.0115 * s, .4940, .5160)], [.0022, .0030, .0012], .002), FU((.0170 * s, .5155, .5040), (.0032, .0042, .0060), .002), TB([(.0180 * s, .5030, .4790), (.0290 * s, .5000, .4640), (.0320 * s, .5010, .4420)], [.0045, .0070, .0085], .008)]
        H += [TB([(.0230 * s, .5400, .4270), (.0350 * s, .5640, .4120), (.0385 * s, .5880, .3930)], [.0110, .0125, .0016], .006), SU([(.0300 * s, .5500, .4300), (.0410 * s, .5680, .4180), (.0400 * s, .5820, .4020)], [.0030, .0065, .0015], .0015)]
    m = f.barro(Q + H, h, it=2); V = m.V; C = [(0, .300, .345), (0, .360, .380), (0, .420, .404), (0, .492, .424)]
    m = m.desloca(ro.escamas(m, C, 9, 17, .0056, lambda V: P(.262, .300, V[:, 1] + .35 * (V[:, 2] - .36)) * P(.506, .486, V[:, 1] + (V[:, 2] - .43) * .5) * P(.300, .335, V[:, 2] + .10 * (V[:, 1] - .3)), -1)); V = m.V
    bico = P(.4760, .4800, V[:, 2] + .30 * (V[:, 1] - .505)) * P(.455, .460, V[:, 1]); ol = P(.0123, .0116, np.linalg.norm(np.abs(V) - [.0245, .5220, .4650], axis=1)) * (V[:, 2] > .455); un = 0 * V[:, 0]
    for zp, xp, e, g in ((.222, .084, .74, .06), (.388, .057, .80, .05)):
        for k in (-1.5, -.5, .5, 1.5): z = .052 + (.014 if abs(k) < 1 else 0); q = (np.stack([np.abs(V[:, 0]) - xp, V[:, 1], V[:, 2] - zp], 1) @ rot_y(g)) / e; un = np.maximum(un, P(.0135, .0125, np.linalg.norm((q - [k * .0235, .0110, z + .0400]) * [1.5, .9, 1], axis=1)))
    m.marca(ouro=np.maximum(bico, un), olho=ol); cr = []; cl = []
    nap = f.suave([(0, .552, .432), (0, .530, .392), (0, .490, .370), (0, .440, .352), (0, .385, .322), (0, .335, .285)], 60)   # (the comb: flames that stand along the nape)
    for i in range(9):
        a = 1 + i * 6.6; j = int(a); c = nap[j]; tg = nrm(nap[min(j + 1, 59)] - nap[max(j - 1, 0)]); no = nrm(np.array([0, -tg[2], tg[1]])); no = no if no[2] < 0 else -no; l = .058 * (1 - .035 * i); p_ = [c - no * .020, c + no * l * .40 + tg * l * .04, c + no * l * .78 + tg * l * .30, c + no * l * .80 + tg * l * .72]; es = lambda n: np.stack([.0118 * np.interp(np.linspace(0, 1, n), [0, .3, .75, 1], [.9, 1, .60, .05]), .0165 * np.interp(np.linspace(0, 1, n), [0, .3, .75, 1], [.9, 1, .60, .05])], 1)
        cr.append(f.varre(f.redonda(20, 1.0), f.suave(p_, 40), escala=es(40), up=(1, 0, 0), relevo=lambda U, V: .0013 * np.cos(V * 6)).marca(ouro=0)); cl.append(f.varre(f.redonda(4, 1.10), f.suave(p_, 4), escala=es(4), up=(1, 0, 0))); cl[-1] = f.Malha(cl[-1].V, cl[-1].tri(), uv=cl[-1].uv * [1, .013])
    aa, al = gr.asa_plana(.335, 9, 7, esp=.014, quinas=48, miolo=7, larga=1.02, enrola=.10, px=.0006); R = mat(np.stack([v3(.10, 0, -1), v3(.06, 1, 0), v3(1, 0, .10)], 1), (.086, .262, .345)); wr = [q.move(R) for q in (aa.marca(ouro=0), al)]
    return m, (cr, cl), wr


def busto(h=.0011):
    """The head and shoulders of a youth of the feast, ivy in his hair, his cloak over one shoulder: .060 tall, facing +Z, his foot (the cut of the breast) at y 0."""
    m0 = M4(0, .0245, .0060, -.22, .04, 0, .150); c = gr.rosto(m0, h=.0055, forte=.25, forca=1.3); hs = [q.move(m0) for q in gr.cabelo(.0062, faixa=False, coque=False)]; Q = [TB([(0, .028, -.001), (0, .016, 0)], [.0066, .0076], 0), E((0, .0085, -.001), (.0185, .0098, .0090), .006)]
    b = f.barro(Q, h, it=2, pad=.004); V = b.V; an = V[:, 0] * 260 + V[:, 1] * 330; ma = P(.0010, -.0010, V[:, 1] - .0125 + .55 * V[:, 0]); b = b.desloca(ma * (.0010 + .0009 * np.abs(np.sin(an)))).marca(ouro=0, olho=0); fh, _ = gr.folha_de_hera(.00030); fo = []
    for k, a in enumerate((-1.35, -.85, -.35, .15, .65, 1.15)): d = v3(math.sin(a), math.cos(a) * .85, .45); o = v3(0, .049, .004) + rot_y(-.22) @ (d * [.0125, .0125, .008]); fo.append(fh.move(em(o, v3(math.cos(a), -math.sin(a), .1), d + v3(0, 0, .5), .22)).marca(ouro=1))
    return f.junta(c.marca(ouro=0), *[q.marca(ouro=.0) for q in hs], b, *fo)


# ------------------------------ the low table and the musician's dais ------------------------------
def _mesa(tam):
    p = []; fino = tam >= 1024
    def add(n, a, l, vz=None, mo='mesa-banquete', **k): p.append(Peca(n, a, l, vz, modelo=mo, **k))
    OV, CO, FA, RO = f.ovos(), f.contas(), f.folhas_agua(), f.roseta(256, 256, 8, 2)
    # the marble: its edge an ovolo carved with eggs over a hollow; an inlaid border far enough in that a hand finds it
    Pd, Pc = f.perfil(('p', -.034, ALT_MESA), ('p', -.022, ALT_MESA + .001), ('p', -.022, ALT_MESA + .006), ('c', -.012, ALT_MESA + .015, .3, 3), ('p', -.010, ALT_MESA + .017), ('r', -.0005, ALT_MESA + .034, .35, 3), ('p', -.0005, ALT_MESA + .037), ('r', -.0045, .4995, .5, 2), ('p', -.0075, .500), h=.0008)
    def lt(S, V, Y): k = P(ALT_MESA + .0165, ALT_MESA + .0180, Y) * P(ALT_MESA + .0365, ALT_MESA + .0350, Y); H = le_img(OV, S, np.clip((Y - ALT_MESA - .0165) / .0195, 0, 1), .0170, 1.0) * k; c = P(.0052, .0068, Y - ALT_MESA) * P(.0010, .0006, Y - ALT_MESA); return H * .0042 - k * .0016, dict(ouro=0 * S, faixa=0 * S, gema=0 * S)
    def tt(X, Z):
        q = np.minimum(.5 - X, .35 - Z); q = np.where((X > .46) & (Z > .31), .04 - np.hypot(X - .46, Z - .31), q); f1 = P(.0016, .0010, np.abs(q - .043)) + P(.0016, .0010, np.abs(q - .071)); fa = P(.0425, .0435, q) * P(.0715, .0705, q); return 0 * X, dict(ouro=np.clip(f1, 0, 1), faixa=fa, gema=0 * X)
    ha = laje(.5, .35, .04, (520, 360, 40), Pd, tt, lt); le = liso(laje(.5, .35, .04, (1, 1, 2), Pc)); add('tampo', ha, le, TODOS4, id=1, gaiola=.006)
    # three panthers, back to back
    b, H, L = monopode(.0011 if fino else .0018); pes = [M4(.330, 0, .160, 1.12), M4(-.330, 0, .160, -1.12), M4(0, 0, -.195, math.pi)]
    add('perna', b, meia(b, 470, .0032, peso=lambda V: 1 - .75 * P(.34, .36, V[:, 1]) * P(.0, .03, V[:, 2])), [M @ E_ for M in pes for E_ in (D4(1, 1, 1), D4(-1, 1, 1))], id=2, gaiola=.009, peso=1.25)
    for i, (a, l) in enumerate(zip(H, L)):
        if i in (0, 1, 3): add('folha%d' % i, a, l, [M @ E_ for M in pes for E_ in ((D4(1, 1, 1),) if i == 0 else (D4(1, 1, 1), D4(-1, 1, 1)))], id=2, gaiola=.007, peso=1.0)
    # what ties them: three bent bars to a little vase of bronze with its bud
    Pv, Cv = f.perfil(('p', .001, .098), ('r', .012, .108, .5, 2), ('p', .008, .112), ('r', .020, .122, .5, 3), ('p', .012, .126), ('c', .030, .158, .25, 4), ('r', .026, .186, -.3, 3), ('p', .012, .192), ('p', .020, .197), ('r', .020, .204, .5, 2), ('p', .010, .207), ('r', .017, .222, .4, 3), ('p', .001, .246), h=.0007)
    def rv(U, V, an, y): k = P(.128, .134, y) * P(.186, .176, y); H = le_img(FA, an / TAU * 9, np.clip(1 - (y - .128) / .056, 0, 1), 1.0, 1.0) * k; return H * .0030 + .0012 * np.abs(np.sin(an * 5)) * (y > .208), dict(ouro=((y > .1125) & (y < .1255)) | ((y > .1965) & (y < .2045)), faixa=0, gema=0)
    add('vaso', f.torno(Pv, 260, rv), f.torno_leve(Cv, 10), id=2, gaiola=.005, peso=1.0)
    for i, M in enumerate(pes[1:]): c = M[:3, 3]; d = nrm(c * [1, 0, 1]); fim = c - d * .026; a, l = varinha([d * .014 + [0, .165, 0], d * .060 + [0, .150, 0], (d * .10 + fim) / 2 + [0, .128, 0], fim - d * .045 + [0, .150, 0], fim + [0, .196, 0]], ((0, .0066), (.5, .0052), (.85, .0066), (1, .0085)), rel=lambda U, V: .0003 * np.cos(V * 6 * TAU / .0377), lados=6, passos=9); add('tirante%d' % i, a.marca(ouro=0), l, [np.eye(4), D4(-1, 1, 1)] if i == 0 else None, id=2, gaiola=.004, peso=.7)
    # ---- the dais: a step of marble, its sides laid with rounds of coloured stone, its floor a carpet cut in four marbles
    mo = 'estrado-musico'; Pd, Pc = f.perfil(('p', -.012, 0), ('p', -.012, .034), ('r', -.020, .046, .4, 2), ('p', -.026, .050), ('p', -.026, .188), ('c', -.014, .206, .3, 3), ('p', -.012, .210), ('p', -.004, .212), ('r', -.004, .244, .5, 4), ('p', -.012, .250), h=.0016)
    def ld(S, V, Y):
        k = P(.060, .062, Y) * P(.178, .176, Y); yc = Y - .119; lado = S < .5835; pt = np.where(lado, .574 / 3.25, .774 / 4.25); S = np.where(lado, S, S.max() - S); s0 = (S / pt + .5) % 1 - .5; i = np.floor(S / pt + .5); x = s0 * pt; r_ = np.hypot(x, yc); an_ = P(.0022, .0014, np.abs(r_ - .0425)); g = P(.0415, .0405, r_); x2 = ((S / pt) % 1 - .5) * pt; lo = np.abs(x2) / .021 + np.abs(yc) / .048; f2 = P(.10, .06, np.abs(lo - 1.0)); lz = P(.96, .92, lo); fi = P(.0016, .0010, np.abs(np.abs(yc) - .0555)); ou = np.clip(an_ + f2 + fi, 0, 1) * k
        ge = k * g * np.where(i % 2 == 0, 1, .5); H = le_img(CO, S, np.clip((Y - .207) / .006, 0, 1), .016, 1.0) * (Y > .2065) * (Y < .2125); return -.0010 * k + .0016 * ou + .0014 * H, dict(ouro=ou, gema=ge, faixa=k * lz)
    def td(X, Z):
        qx, qz = .74 - X, .54 - Z; q = np.minimum(qx, qz); ou = P(.0024, .0014, np.abs(q - .036)) + P(.0024, .0014, np.abs(q - .105)); fa = P(.035, .037, q) * P(.106, .104, q); pt = .0705; w = q - .0705; al = np.where(qx < qz, Z, X); t_ = np.abs((al / pt) % 1 - .5) * 2; dente = P(-.04, .04, (w + .0345) / .069 - t_); r_ = np.hypot(X, Z * 1.0); ro = r_ < .235; g = P(.236, .234, r_); ou = ou + P(.0024, .0014, np.abs(r_ - .236)) + P(.0020, .0012, np.abs(r_ - .150)); pe = P(.02, -.02, r_ - (.150 + .080 * (1 - np.abs(((np.arctan2(X, Z) / TAU * 16) % 1) - .5) * 2))) * (r_ > .150); di = P(.002, -.002, .0 + np.abs(X / .420 - 0) * .420 + np.abs(Z / .420) * .420 - .425) * (r_ > .238)
        return 0 * X, dict(ouro=np.clip(ou, 0, 1), faixa=fa * (.35 + .65 * dente), gema=np.clip(g * (.5 + .5 * np.clip(pe + 0 * r_, 0, 1)) * (r_ > .150) + (r_ <= .150) * 1.0 + di * .25, 0, 1))
    ha = laje(.8, .6, .012, (620, 480, 8), Pd, td, ld); le = liso(laje(.8, .6, .012, (1, 1, 1), Pc, baixo=False), 40); add('estrado', ha, le, TODOS4, mo=mo, id=4, gaiola=.006, peso=.62)
    # the stool: two crossed frames of bronze that fold, each leg an S on a small hoof, a rod through their knees, a cushion of purple
    Yb, Zs = .250, -.335
    for sx in (1,):
        C = [(.168, Yb + .010, 0), (.150, Yb + .050, 0), (.085, Yb + .125, 0), (0, Yb + .200, 0), (-.095, Yb + .285, 0), (-.150, Yb + .355, 0), (-.160, Yb + .392, 0)]
        a, l = varinha(C, ((0, .0085), (.10, .0100), (.25, .0145), (.5, .0112), (.8, .0140), (1, .0110)), ns=24, nc=240, lados=8, passos=11, up=(0, 0, 1), rel=lambda U, V: .0009 * np.cos(V * 1.0 * 6) - .0010 * np.exp(-((U - .045) / .004) ** 2)); casco = f.barro([E((.172, Yb + .012, .004), (.0165, .0125, .0175), 0), E((.170, Yb + .005, .010), (.0180, .0060, .0180), .006), SU([(.172, Yb + .025, .030), (.172, Yb + .004, .032)], .0022, .002)], .0012, it=1); a = f.junta(a.marca(ouro=0), casco.marca(ouro=0))
        l = f.junta(l, f.leve_de(casco, 44, .0030)); vz = [M4(0, 0, Zs + z) @ D4(s, 1, 1) for z in (.138, -.138) for s in S2]; add('cruz', a, l, vz, mo=mo, id=2, gaiola=.006, peso=1.0)
    Pn, Cn = f.perfil(('p', .001, 0), ('r', .013, .006, .5, 2), ('p', .013, .010), ('p', .0075, .012), ('p', .0062, .165), h=.0008); Pr, Cr = f.perfil(('p', .001, -.004), ('r', .0135, .002, .5, 2), ('p', .0095, .006), ('p', .0095, .150), h=.0008); eixo = [M4(0, Yb + .200, Zs, 0) @ mat(rot_x(s * Q90), (0, 0, 0)) @ mat(t=(0, -.165, 0)) for s in S2]; add('eixo', f.torno(Pn, 90).marca(ouro=0), f.torno_leve(Cn, 8), eixo, mo=mo, id=2, gaiola=.004, peso=.7)
    add('vara', f.torno(Pr, 90, lambda U, V, an, y: (.0006 * np.cos(an * 8) * (y > .008), dict(ouro=y < .005))), f.torno_leve(Cr, 8), [M4(x, Yb + .392, Zs) @ mat(rot_x(s * Q90), (0, 0, 0)) @ mat(t=(0, -.160, 0)) for x in (.160, -.160) for s in S2], mo=mo, id=2, gaiola=.004, peso=.7)
    pano_, corda = coxim(.350, .315, .066, (150, 150), (8, 8)); add('coxim', *pano_, [M4(0, Yb + .421, Zs)], mo=mo, id=7, gaiola=.012, peso=.75); add('coxim-corda', *corda, [M4(0, Yb + .421, Zs)], mo=mo, id=9, gaiola=.0035, peso=.6); add('couro', f.placa(.32, .30, 90, 60, lambda X, Y: .010 * (X / .16) ** 2 + .0006 * np.sin(X * 260) * np.sin(Y * 260)).marca(ouro=0).r(rot_x(-Q90)).t(0, Yb + .3885, Zs), liso(f.placa(.32, .30, 5, 2, lambda X, Y: .010 * (X / .16) ** 2).r(rot_x(-Q90)).t(0, Yb + .3885, Zs)), mo=mo, id=8, gaiola=.006, peso=.4)
    # (the leather's under side)
    q = p[-1]; add('couro-baixo', f.Malha(q.alta.V - [0, .003, 0], q.alta.F[:, ::-1], q.alta.A), f.Malha(q.leve.V - [0, .003, 0], q.leve.tri()[:, ::-1], uv=q.leve.uv), mo=mo, id=8, gaiola=.006, peso=.3)
    dens = f.empacota(p, tam, 4); print('  densidade %.0f pontos/m' % dens, conta(p), {(q.modelo[:4], q.nome): len(q.leve.tri()) * len(q.vezes) for q in p}, flush=True); por = {}; [por.setdefault(q.modelo, []).append(q) for q in p]; return por, f.grava(p, tam, ('ouro', 'faixa', 'gema', 'olho', 'mancha'), ao_longe=.30, ao_perto=.015), dens


def coxim(w, d, h, na, nl, aperta=None):
    """A cushion w × d, h thick, lying: its seams drawn in between the four corners, its cloth pulled into creases by them, a cord round, a tassel hanging from each corner. aperta(x, z): how deep it is pressed. → ((high, light) of the cloth, (high, light) of the cord and its tassels)"""
    def pele(n, sg, fino):
        q = np.sin(np.linspace(-1, 1, n[0] + 1) * Q90); r_ = np.sin(np.linspace(-1, 1, n[1] + 1) * Q90); U, W = np.meshgrid(q, r_, indexing='ij'); X, Z = w / 2 * U * (1 - .075 * (1 - W ** 2) * np.abs(U)), d / 2 * W * (1 - .075 * (1 - U ** 2) * np.abs(W)); e = np.clip((1 - np.abs(U) ** 2.6) * (1 - np.abs(W) ** 2.6), 0, 1); Y = h / 2 * e ** .42
        if fino:
            cx, cz = w / 2 - np.abs(X), d / 2 - np.abs(Z); rc = np.hypot(cx, cz); ac = np.arctan2(cz, cx); beira = np.minimum(1 - np.abs(U), 1 - np.abs(W)); Y = Y + (.0042 * np.sin(ac * 15 + np.sin(rc * 40)) * np.exp(-(rc / (min(w, d) * .26)) ** 2) + .0016 * np.sin((X * 1.3 + Z) * 95 + 2.2 * np.sin(Z * 31 + X * 17)) * np.exp(-beira / .30)) * P(.0, .06, beira) + .0008 * np.sin(X * 61 + 2 * np.sin(Z * 23)) * np.sin(Z * 47)
        if aperta and sg > 0: Y = Y - aperta(X, Z) * P(0, .45, e)
        return f.grade(np.stack([X, sg * Y, Z], -1), vira=sg > 0, uv=np.stack([X + (0 if sg > 0 else 2), Z], -1))
    H = [pele(na, s, True) for s in S2]; L = [pele(nl, s, False) for s in S2]
    for m in (H, L):
        for q, s in zip(m, S2):
            if (q.normais()[:, 1].sum() > 0) != (s > 0): q.F = q.F[:, ::-1]
    def beira(n): u_ = np.linspace(-1, 1, n, endpoint=False); lados_ = [(u_, 1 + 0 * u_), (1 + 0 * u_, -u_), (-u_, -1 + 0 * u_), (-1 + 0 * u_, u_)]; U, W = [np.concatenate(k) for k in zip(*lados_)]; return np.stack([w / 2 * U * (1 - .075 * (1 - W ** 2)), 0 * U, d / 2 * W * (1 - .075 * (1 - U ** 2))], 1)
    rc = .0046; Hc = [f.varre(f.redonda(12, rc), beira(150), fecha=True, up=(0, 1, 0), relevo=lambda U, V: .0012 * np.sin((U / .0085 + V / rc) * 2))]; c = f.varre(f.redonda(4, rc * 1.12), beira(max(3, nl[0] // 2)), fecha=True, up=(0, 1, 0)); Lc = [f.Malha(c.V, c.tri(), uv=c.uv)]
    Pb, _ = f.perfil(('p', .0010, .012), ('r', .0090, .002, .5, 3), ('p', .0060, -.006), ('p', .0078, -.012), ('p', .0125, -.050), ('p', .0010, -.052), h=.0008); Cb = np.array([(.0010, .012), (.0092, .003), (.0062, -.007), (.0125, -.050), (.0010, -.052)]); bh, bl_ = f.torno(Pb[::-1], 90, lambda U, V, an, y: .0011 * np.sin(an * 14 + 2 * np.sin(an * 3)) * (y < -.007) + .0006 * np.sin(an * 9) * (y > -.004)), f.torno_leve(Cb[::-1], 4, quina=80)
    for sx in S2:
        for sz in S2: M = M4(sx * (w / 2 + .004), -.006, sz * (d / 2 + .004), 0, .30 * sz, -.30 * sx); Hc.append(bh.move(M)); Lc.append(bl_.move(M))
    j_ = lambda L, a: liso(f.junta(*[f.Malha(q.V, q.tri(), uv=q.uv) for q in L]), a); return (f.junta(*H), j_(L, 88)), (f.junta(*Hc), j_(Lc, 88))


def la(T, cor, mask, fio=.0024, s=0):
    """Woven wool: its threads told apart near, a sheen in the folds' backs, deep in their hollows; the dye never quite even."""
    P_ = T.P; N = np.abs(T.NO); a = np.where(N[..., 0] > .7, P_[..., 2], P_[..., 0]); b = np.where(N[..., 1] > .6, P_[..., 2], P_[..., 1]); tr = np.sin(a / fio * math.pi) * np.sin(b / fio * math.pi); q = t.ruido(P_, .005, s, 2); n = t.ruido(P_, .11, s + 1, 3); c = (t.lin(cor) if isinstance(cor, str) else cor) * (1 + (q[..., None] - .5) * .40) * (1 + (n[..., None] - .5) * .34) * (1 + .10 * tr[..., None]) * (1 - .60 * T.fundo[..., None]) * (1 + .25 * T.aresta[..., None]); return T.poe((c, .86 + (q - .5) * .08, 0.0, (tr * .00020 + (q - .5) * .0004).astype(np.float32)), mask)


def bronze_velho(T, k):
    """The bronze of this hand: warm and dark, near black in its hollows, a breath of green there, its high points worn bright."""
    c, r, m, h = t.bronze(T, tom=(.46, .27, .125), rug=.33, quanto=.38); T.poe((c, r, m, h), k)


@feito
def mesa(tam=1024):
    """The low table (its marble the purple-veined one, its halves cut from one block and opened like a book) and the dais."""
    por, m, dens = assado('mesa', lambda: _mesa(tam)); T = t.Tela(m, dens); ou, fa, ge = T['ouro'], T['faixa'], T['gema']; br = T.id(2); ta, es = T.id(1), T.id(4)
    # (a quarter of the slab is drawn, its legs are three: under it, the shade of a bracket would show where no leg stands)
    bx = ta * (T.NO[..., 1] < -.5); T.AO, T.AOP, T.fundo = np.maximum(T.AO, .80 * bx), np.maximum(T.AOP, .90 * bx), T.fundo * (1 - bx)
    T.poe(t.marmore(T, K['marmore'], '#978d86', .42, .40, .40, .5)); pv, rv, mv, hv = ro.pavonazzetto(T, P=T.P * np.float32(2.1)); T.poe((pv, rv - .10, mv, hv), ta); po = ro.porfiro(T); se = t.marmore(T, K['serpentina'], '#7d9a80', .11, .55, .26, .2, s=11); am = t.marmore(T, K['amarelo'], '#8a4a2a', .16, .60, .30, .3, s=14)
    T.poe(po, T.sob(fa, ou) * ta); T.poe(am, es * T.sob((fa > .15) * 1.0, ou) * (T.NO[..., 1] < .5)); topo = es * (T.NO[..., 1] > .5); T.poe(am, topo * (fa > .1)); T.poe(se, topo * (fa > .6)); lat = es * (1 - topo); T.poe(po, lat * T.sob((ge > .75) * 1.0, ou)); T.poe(se, lat * T.sob(((ge > .3) & (ge < .75)) * 1.0, ou))
    T.poe((pv * .98, rv, mv, hv), topo * (np.minimum(.74 - T.P[..., 0], .54 - T.P[..., 2]) > .106) * (1 - (fa > .1))); T.poe(se, topo * (ge > .40)); T.poe(am, topo * (ge > .62) * (np.hypot(T.P[..., 0], T.P[..., 2]) > .150)); T.poe(po, topo * (np.hypot(T.P[..., 0], T.P[..., 2]) <= .150))
    bronze_velho(T, br); esc = T['mancha'] * br; T.poe((t.lin('#1c110b') * 1.6, .46, 1.0, 0), esc * (1 - T['olho'])); T.poe((t.lin('#e9dcc0'), .28, 0, 0), T['olho'] * br)
    pn = T.id(7, 9); la(T, K['purpura'], T.id(7)); la(T, '#b98a3c', T.id(9), .0016); T.poe(t.pano(T, '#5a3520', rug=.6, fio=.004), T.id(8)); T.suja('#20140c', .55, .10, 1 - .5 * pn); T.gasta(.42, 1.35, mask=1 - .7 * pn); T.poe(t.ouro(T, rug=.27, falha=.03), ou * (1 - pn)); tex = T.fim(ao=.92)
    guarda('mesa', dict(festa_mesa=dict(t=tex)), {'mesa-banquete': dict(lods=lods(por['mesa-banquete']), anc=dict(apoio1=(0, .500, 0, .92, .62)), set='festa_mesa'), 'estrado-musico': dict(lods=lods(por['estrado-musico']), anc=dict(apoio1=(0, .250, .22, 1.44, .66), assento=(0, .690, -.335, .33, .30)), set='festa_mesa')})

# ------------------------------ the hero: the sideboard two griffins carry ------------------------------
SOB = .700; D1, D2 = (.580, .140, .135), (.455, .0725, .110)      # (the slab's top; the two steps: half as long, half as deep, how high)
def _aparador(tam):
    p = []; fino = tam >= 1024
    def add(n, a, l, vz=None, **k): p.append(Peca(n, a, l, vz, modelo='aparador-tacas', **k))
    OV, CO, FA, ON = f.ovos(), f.contas(), f.folhas_agua(), f.ondas_v(); z0 = dict(ouro=0, olho=0, porf=0)
    # the plinth, a wave cut round it
    Pd, Pc = f.perfil(('p', 0, 0), ('p', 0, .030), ('r', -.010, .040, .4, 2), ('p', -.013, .042), ('c', -.024, .052, .3, 2), ('p', -.028, .055), h=.0009)
    def lp(S, V, Y): k = P(.004, .0055, Y) * P(.0275, .026, Y); H = le_img(ON, S, np.clip((Y - .005) / .0215, 0, 1), .046, 1.0) * k; return .0022 * H - .0012 * k, dict(z0, ouro=0 * S, porf=0 * S)
    add('plinto', laje(.690, .215, .012, (640, 200, 10), Pd, lambda X, Z: (0 * X, dict(z0)), lp), liso(laje(.690, .215, .012, (1, 1, 1), Pc, baixo=False), 40), TODOS4, id=1, gaiola=.005, peso=.75)
    # the slab: a drooping leaf over beads
    Pd, Pc = f.perfil(('p', -.030, .650), ('p', -.022, .651), ('p', -.022, .656), ('r', -.019, .662, .5, 2), ('p', -.021, .664), ('s', -.002, .688, .25, 4), ('p', 0, .690), ('r', -.002, .6995, .3, 2), ('p', -.005, SOB), h=.0009)
    def ls(S, V, Y): k = P(.6640, .6655, Y) * P(.6895, .688, Y); H = le_img(FA, S, np.clip(1 - (Y - .664) / .0245, 0, 1), .0205, 1.0) * k; c = P(.6555, .657, Y) * P(.6635, .662, Y); C = le_img(CO, S, np.clip((Y - .6555) / .0075, 0, 1), .0170, 1.0) * c; return H * .0042 - .0016 * k + C * .0022, dict(z0, ouro=P(.2, .5, C), porf=0 * S)
    def ts(X, Z): q = np.minimum(.7 - X, .225 - Z); return 0 * X, dict(z0, ouro=P(.0016, .0008, np.abs(q - .024)), porf=0 * X)
    add('mesa', laje(.7, .225, .014, (680, 220, 12), Pd, ts, ls), liso(laje(.7, .225, .014, (1, 1, 1), Pc), 46), TODOS4, id=1, gaiola=.006, peso=.95)
    # the two griffins, and what stands between them: a shaft of leaves
    g, (cr, cl), (wa, wl) = grifo(.0019 if fino else .0030); M = [M4(.128, .055, 0, Q90), M4(-.128, .055, 0, -Q90)]; dois = [m @ e for m in M for e in (D4(1, 1, 1), D4(-1, 1, 1))]
    add('grifo', g, meia(g, 800, .0045, peso=lambda V: 1 - .7 * P(.46, .49, V[:, 1]) - .5 * P(.05, .03, V[:, 1])), dois, id=2, gaiola=.014, peso=1.25)
    for q in cl: q.uv = q.uv + 0
    add('crista', f.junta(*cr), liso(f.junta(*cl), 80), M, id=2, gaiola=.007, peso=1.0); add('asa', wa, wl, dois, id=2, gaiola=.024, peso=1.15)
    a, l = varinha([(0, .105, .075), (0, .060, .020), (0, .045, -.030), (0, .090, -.062), (0, .170, -.050), (0, .235, -.022), (0, .285, -.030)], ((0, .0165), (.3, .0125), (.7, .0085), (1, .0070)), lados=6, passos=13, up=(1, 0, 0)); tu = [f.varre(f.redonda(16, 1.0), f.suave([(0, .268, -.028), (x * .5, .295, -.030 + z_ * .4), (x, .325, -.034 + z_), (x * .6, .352, -.030 + z_ * .8)], 30), escala=np.stack([.0125 * np.interp(np.linspace(0, 1, 30), [0, .4, .8, 1], [.5, 1, .55, .05])] * 2, 1), relevo=lambda U, V: .0011 * np.cos(V * 5)).marca(ouro=1) for x, z_ in ((0, 0), (.013, .004), (-.013, .004), (.006, -.012), (-.006, -.012), (0, .014))]
    tl = f.torno_leve([(.0010, 0), (.0135, .018), (.0215, .045), (.0155, .070), (.0010, .090)], 7, quina=80).t(0, .266, -.030); add('cauda', f.junta(a.marca(ouro=0), *tu), f.junta(l, f.Malha(tl.V, tl.tri(), uv=tl.uv + [2, 0], N=tl.N)), M, id=2, gaiola=.010, peso=.8)
    Pv, Cv = f.perfil(('p', .062, .055), ('p', .062, .072), ('r', .062, .092, .5, 3), ('p', .050, .095), ('c', .044, .112, .4, 3), ('p', .050, .120), ('r', .050, .130, .5, 2), ('p', .034, .134), ('s', .058, .235, .25, 4), ('s', .030, .330, .25, 4), ('p', .029, .345), ('r', .040, .355, .5, 3), ('p', .029, .366), ('p', .027, .540), ('r', .036, .548, .5, 2), ('p', .029, .556), ('p', .030, .600), ('c', .052, .634, .3, 3), ('p', .066, .637), ('p', .066, .652), h=.0012)
    def rv(U, V, an, y):
        k = P(.136, .150, y) * P(.330, .300, y); H = le_img(FA, an / TAU * 8, np.clip(1 - (y - .138) / .185, 0, 1), 1.0, 1.0) * k; ca = P(.372, .380, y) * P(.536, .528, y); q = np.abs(np.sin(an * 8)) ** .6; tor = np.sin(an * 5 + y * 40); b = P(.073, .076, y) * P(.0915, .0885, y); B = le_img(OV, an / TAU * 18, np.clip((y - .073) / .018, 0, 1), 1.0, 1.0) * b; z = np.exp(-(((an * 5 + y * 46) / TAU % 1) - .5) ** 2 / .012) * ca
        return H * .0075 - .0035 * ca * q + .0052 * z + .0034 * B, dict(z0, ouro=np.maximum(P(.35, .7, z), ((y > .3455) & (y < .3655)) | ((y > .5405) & (y < .5555))), porf=0 * y)
    add('fuste', f.torno(Pv, 420, rv), f.torno_leve(Cv, 12), id=2, gaiola=.010, peso=.9)
    al, lv = ro.folha_solta(.088, .125, [(.031, 0), (.036, .040), (.046, .070), (.066, .086), (.076, .074)], 3, quinas=14, miolo=3, esp=.0060, fundo=.0085, px=.0006, lado=.0, borda=.0020); add('folha', al, lv, [mat(rot_y(k * TAU / 6 + TAU / 12), (0, .545, 0)) for k in range(6)], id=2, gaiola=.007)
    # the steps: porphyry between white mouldings; on the first a vine of gold runs from its cup to both ends, on the second a wave
    pxr = .0008; Hr, Dr = ro.rinceau(1.056 / 3 / .4, .250, pxr / .4); ONg = f.ondas_v(512, 256, 2.0)
    for n_, (a_, b_, h_), y0, vaz in (('degrau1', D1, SOB, 0), ('degrau2', D2, SOB + D1[2], 1)):
        zc = -.225 + .004 + b_; y1 = y0 + h_; Pd, Pc = f.perfil(('p', -.010, y0), ('p', -.010, y0 + .010), ('p', -.016, y0 + .013), ('p', -.016, y1 - .024), ('p', -.013, y1 - .022), ('c', -.003, y1 - .012, .3, 2), ('p', 0, y1 - .010), ('r', -.0015, y1 - .0005, .4, 2), ('p', -.004, y1), h=.0010); ya, yb = y0 + .016, y1 - .027; per = b_ - .012 + 0.0
        def lg(S, V, Y, a_=a_, ya=ya, yb=yb, y1=y1, vaz=vaz, per=2 * (b_ - .012), tot=0):
            # (S begins at the middle of the short end; half here because the piece is whole in z: the front's middle is x = 0)
            total = S.max(); x = total - S; fr = x < a_ - .034; k = P(ya, ya + .0015, Y) * P(yb, yb - .0015, Y); y = Y - ya; hh = yb - ya
            if not vaz: H = le_img(Hr, x + 1.056 / 6, y / hh * .100, 1.056 / 3, .100) * fr; ou = P(.0012, .0030, H)
            else: H = le_img(ONg, x, np.clip((y - hh * .14) / (hh * .72), 0, 1), hh * 1.45, 1.0) * fr * .0060 * (y > hh * .14) * (y < hh * .86); ou = P(.0012, .0028, H)
            fi = P(.0016, .0009, np.abs(np.minimum(y, hh - y) - .0035)) * k; fi = np.maximum(fi, P(.0016, .0009, np.abs(x - (a_ - .032))) * k); return H * k * (.55 if not vaz else .5) + .0011 * fi - .0008 * k, dict(z0, ouro=np.maximum(ou * k, fi), porf=k)
        nz = 60
        ha = laje(a_, b_, .006, (760 if vaz == 0 else 620, nz, 6), Pd, lambda X, Z: (0 * X, dict(z0)), lg, off=(0, 0, 0)); lo = liso(laje(a_, b_, .006, (1, 1, 1), Pc, baixo=False), 40); add(n_, ha, lo, [M4(0, 0, zc) @ e for e in TODOS4], id=1, gaiola=.007, peso=1.1)
    # the crest at its back: a shell between two scrolls that run down to the ends, their eyes gilded
    y2 = SOB + D1[2] + D2[2]; px = .0005; w, h = .26, .155; X, Y = np.meshgrid((np.arange(int(w / px)) + .5) * px - w / 2, h - (np.arange(int(h / px)) + .5) * px); x = np.abs(X); H = np.zeros_like(X)
    ang = np.arctan2(x, Y - .012); rr = np.hypot(x, Y - .012); ns = 9; rib = np.abs(np.cos(ang * ns)); R_ = .108 + .010 * rib; H = np.where((rr < R_) & (ang < 1.72), .0045 + .0105 * rib ** .8 * np.clip(rr / .10, 0, 1) ** .7 + .003 * P(.02, 0, R_ - rr), 0); H = np.maximum(H, f.domo(.020 - np.hypot(x, Y - .016), .020) * .017)
    H = nd.gaussian_filter(np.maximum(H, 0), .8); D = f.distancia(H > .0016, w); og = (P(.0026, .0014, np.abs(R_ - rr - .0075)) * (ang < 1.60)).astype(np.float32)
    al, lv = f.recorte(H * .85, D, w, h, .012, quinas=42, miolo=9, passo_=.0011, mascaras=dict(ouro=og)); add('remate', al.marca(olho=0, porf=0), f.fecha_normais(lv, 60), [M4(0, y2 - .003, -.196)], id=5, gaiola=.010, peso=1.0)
    e1, e2 = [f.espiral(R0, vo, .30, 90, g)[0] for R0, vo, g in ((.043, 1.35, -1), (.030, 1.2, 1))]; e1, e2 = e1[::-1] + [.161, .052], e2 * [1, -1] + [.262, .0385]; vo_ = np.concatenate([e1[::6], [(.196, .079), (.218, .045), (.238, .016)], e2[::6]]); vo_ = np.concatenate([vo_, 0 * vo_[:, :1]], 1)
    a, l = varinha(vo_, ((0, .0062), (.25, .0098), (.5, .0125), (.75, .0088), (1, .0050)), ns=20, nc=260, lados=5, passos=27, up=(0, 0, 1), rel=lambda U, V: .0016 * np.cos(V * 5)); br, bl = varinha([(.193, .080, .001), (.214, .084, .001), (.226, .101, .001), (.219, .114, .001)], ((0, .0095), (.5, .0078), (1, .0016)), ns=16, nc=60, lados=5, passos=5, up=(0, 0, 1), rel=lambda U, V: .0012 * np.cos(V * 4))
    bo = [((.161, .052, .003), .0135), ((.262, .0385, .003), .0100)]; bh = [f.torno(f.reparte([(.0001, -r), (r * .7, -r * .7), (r, 0), (r * .7, r * .7), (.0001, r)], 24), 40).move(em(v3(*c_), (0, 0, 1), (0, 1, 0), 1.0)).marca(ouro=1) for c_, r in bo]; bl_ = [f.torno_leve([(.0001, -r * .6), (r * 1.04, 0), (.0001, r * 1.04)], 7, quina=80).move(em(v3(*c_), (0, 0, 1), (0, 1, 0), 1.0)) for c_, r in bo]
    add('voluta', f.junta(a.marca(ouro=0), br.marca(ouro=0), *bh).marca(olho=0, porf=0), f.junta(l, f.Malha(bl.V, bl.tri(), uv=bl.uv + [2, 0], N=bl.N), *[f.Malha(q.V, q.tri(), uv=q.uv + [4 + k, 0], N=q.N) for k, q in enumerate(bl_)]), [M4(0, y2 - .001, -.190) @ e for e in (D4(1, 1, 1), D4(-1, 1, 1))], id=5, gaiola=.007, peso=1.0)
    dens = f.empacota(p, tam, 4); n_ = {q.nome: len(q.leve.tri()) * len(q.vezes) for q in p}; print('  densidade %.0f pontos/m, %d tri' % (dens, sum(n_.values())), n_, flush=True); return p, f.grava(p, tam, ('ouro', 'olho', 'porf'), ao_longe=.35, ao_perto=.02), dens


@feito
def aparador(tam=1024):
    """White marble, porphyry and thin gold; the griffins of the same stone, their beaks and claws gilded, their eyes inlaid."""
    p, m, dens = assado('aparador', lambda: _aparador(tam)); T = t.Tela(m, dens); ou, po = T['ouro'], T['porf']; T.poe(t.marmore(T, K['marmore'], '#8b7f76', .30, .50, .40, .55, fino=.06)); y = T.P[..., 1]; cima = P(.75, .92, T.NO[..., 1]); plano = np.maximum(T.id(1), cima * (y > SOB + .02)); g = T.id(2)
    # (the slab and the plinth of the marble of the halls' floors, violet in its veins; the steps' tops of green serpentine; the griffins stay white, the dark well down between their feathers, and every feather's edge a thread of gold)
    T.poe(t.marmore(T, '#ece2d6', '#4d2c48', .34, .95, .28, .50, s=3, fino=.075), plano * (y < SOB + .02)); T.poe(t.marmore(T, '#4c6a55', '#b9c4a4', .16, .60, .26, .20, s=9, fino=.05), cima * (y > SOB + .02) * (T.id(5) < .5) * (g < .5)); T.poe(ro.porfiro(T), T.sob(po, ou)); T.suja('#4a3520', .50, .10, longe=.30); T.suja('#3a2616', 1.0, .10, mask=g * P(.06, .10, y), longe=.55); T.gasta(.30, 1.12)
    fio = P(.46, .54, nd.gaussian_filter(T.aresta, .8)) * g * P(.30, .33, y) * P(.640, .625, y) * P(.030, .050, np.abs(T.P[..., 0])); ou = np.maximum(ou, fio); ol = T['olho']; T.poe((t.lin('#3a1d10'), .16, 0, 0), ol); T.poe(t.ouro(T, rug=.27, falha=.04), ou * (1 - ol)); tex = T.fim(ao=.94)
    y1, y2 = SOB + D1[2], SOB + D1[2] + D2[2]; guarda('aparador', dict(festa_aparador=dict(t=tex)), {'aparador-tacas': dict(lods=lods(p), anc=dict(apoio1=(0, SOB, .135, 1.30, .150), apoio2=(0, y1, -.014, 1.10, .115), apoio3=(0, y2, -.130, .86, .085)), set='festa_aparador')})


# ------------------------------ the couch ------------------------------
XP, ZP, YQ = .985, .362, .315             # (the legs' middles; the frame's under side: its top .075 over it)
XC, AC, BC = -.028, .955, .386            # (the mattress: its middle, half its length and depth)
def afunda(X, Z): return sum(np.exp(-((X - c) / .23) ** 2 - ((Z + .02) / .20) ** 2) for c in (-.70, 0, .70)) * .036


def _leito(tam):
    p = []; fino = tam >= 1024
    def add(n, a, l, vz=None, **k): p.append(Peca(n, a, l, vz, modelo='leito-banquete', **k))
    OV, CO, FA, RO = f.ovos(), f.contas(), f.folhas_agua(), f.roseta(512, 512, 8, 2); z0 = dict(ouro=0, marfim=0, olho=0, cord=0); CIMA = YQ + .075
    # the legs, turned of bronze: bells one over the other between thin discs
    Pp, C = f.perfil(('p', .001, 0), ('p', .022, 0), ('r', .025, .012, .5, 2), ('p', .015, .017), ('c', .017, .030, .3, 2), ('p', .040, .034), ('r', .040, .042, .5, 2), ('p', .019, .046), ('c', .043, .098, -.25, 3), ('r', .040, .108, .5, 2), ('p', .015, .112), ('p', .0135, .134), ('p', .034, .138), ('r', .034, .146, .5, 2), ('p', .015, .150), ('c', .047, .222, -.25, 3), ('r', .044, .234, .5, 2), ('p', .017, .238), ('p', .016, .258), ('p', .030, .262), ('r', .030, .270, .5, 2), ('p', .020, .274), ('c', .036, .308, -.2, 2), ('p', .036, YQ), h=.0009)
    C = magro(Pp, 21)
    def rp(U, V, an, y):
        d = 0 * U; ou = 0 * U
        for a, b, n in ((.0345, .0415, 16), (.1385, .1455, 14), (.2625, .2695, 12)): k = P(a - .0005, a + .0006, y) * P(b + .0005, b - .0006, y); d = d + le_img(CO, an / TAU * n, np.clip((y - a) / (b - a), 0, 1), 1.0, 1.0) * k * .0022; ou = np.maximum(ou, k * .0)
        for a, b, n in ((.050, .097, 8), (.156, .220, 9)): k = P(a, a + .002, y) * P(b, b - .002, y); d = d + le_img(FA, an / TAU * n, 1 - np.clip((y - a) / (b - a), 0, 1), 1.0, 1.0) * k * .0030
        ou = ((y > .0985) & (y < .1085)) | ((y > .2225) & (y < .2345)); return d + .0012 * np.abs(np.sin(an * 6)) * (y > .1125) * (y < .1335) + .0012 * np.abs(np.sin(an * 7)) * (y > .2385) * (y < .2575), dict(z0, ouro=ou)
    add('perna', f.torno(Pp, 420, rp), f.torno_leve(C, 9, quina=50), [M4(x, 0, z) for x in (XP, -XP) for z in (ZP, -ZP)], id=1, gaiola=.007, peso=1.05)
    # over each leg a block with a rose, and at the foot's end a bud on it
    HB = .080
    def rq(fc, a, b):
        z = 0 * a
        if fc not in 'ZX': return z, dict(z0)
        k = np.maximum(np.abs(a), np.abs(b)) < .029; H = le_img(RO, a + .029, b + .029, .058, .058, False) * k; q = np.maximum(np.abs(a), np.abs(b)); fr = f.domo(.0020 - np.abs(q - .0325), .0020); return H * .0070 + fr * .0022 - .0012 * k, dict(z0, ouro=P(.1, .35, fr))
    add('bloco', f.caixa_alta(HB, HB, HB, .003, .0010, rq), f.caixa(HB, HB, HB, .003, faces='XZYx'), [M4(x, YQ + .0375, z) @ D4(1 if x > 0 else -1, 1, 1 if z > 0 else -1) for x in (XP, -XP) for z in (ZP, -ZP)], id=1, gaiola=.008)
    Pb, Cb = f.perfil(('p', .017, 0), ('r', .017, .008, .5, 2), ('p', .009, .011), ('c', .019, .026, -.2, 2), ('r', .014, .046, .3, 2), ('p', .001, .062), h=.0008); Cb = magro(Pb, 7); add('botao', f.torno(Pb, 160, lambda U, V, an, y: (.0014 * np.abs(np.sin(an * 5)) * (y > .012), dict(z0, ouro=y < .0095))), f.torno_leve(Cb, 8), [M4(-XP, CIMA + .002, z) for z in (ZP, -ZP)], id=1, gaiola=.005)
    # the long rail, half of it: dark wood laid with bone — stars in rounds, lozenges, thin bars — between two threads of bronze
    Lr, h = XP - HB / 2, .073
    def rt(x, Y):
        k = np.abs(Y) < .0255; pt = .1350; i = np.floor(x / pt + .5); u_ = x - i * pt; r_ = np.hypot(u_, Y); a = np.arctan2(u_, Y); fim = x < Lr - .012; st = P(.0006, -.0006, r_ - (.0085 + .0115 * np.abs(np.cos(a * 4)) ** 2.2)); an = P(.0014, .0007, np.abs(r_ - .0232)); w = np.abs(u_) - pt / 2; lz = np.abs(w) / .024 + np.abs(Y) / .0205; lo = P(.02, -.02, lz - 1) * P(-.02, .02, lz - .62); mi = P(.02, -.02, lz - .34); b = P(.0014, .0007, np.abs(np.abs(w) - .0330)) * (np.abs(Y) < .021)
        mf = np.clip(st + an + lo + mi + b, 0, 1) * k * fim; fi = f.domo(.0028 - np.abs(np.abs(Y) - .0315), .0028); return -.0009 * k + .0016 * mf + fi * .0026, dict(z0, marfim=mf, ouro=P(.1, .35, fi))
    f_ = lambda n: f.junta(f.placa(Lr, h, n[0], n[1], (lambda X, Y: rt(X + Lr / 2, Y)) if n[0] > 9 else None).t(Lr / 2, 0, .015), f.placa(Lr, .032, 8 if n[0] > 9 else 2, 6 if n[0] > 9 else 2).marca(**z0).r(rot_x(-Q90)).t(Lr / 2, h / 2, 0), f.placa(Lr, .032, 8 if n[0] > 9 else 2, 6 if n[0] > 9 else 2).marca(**z0).r(rot_x(Q90)).t(Lr / 2, -h / 2, 0))
    a, l = f_((1500, 90)), f_((2, 2)); l.uv = l.uv + np.repeat([[0, 0], [0, .10], [0, .15]], 4, 0); add('trilho', a, liso(l, 40), [M4(0, YQ + .0375, s * (ZP + .016)) @ D4(e, 1, s) for e in S2 for s in S2], id=3, gaiola=.007, peso=1.25)
    Le = 2 * ZP - HB; a = f.placa(Le, h, 620, 90, lambda X, Y: rt(np.abs(X), Y)); add('travessa', a, f.placa(Le, h, 2, 2), [M4(s * (XP + .031), YQ + .0375, 0, s * Q90) for s in S2], id=8, gaiola=.007, peso=.95)
    # the head's two bronze scrolls: a roundel with a youth crowned with ivy, the band that climbs from it, a mule that looks over its shoulder
    zf = .409; w, hh = .270, .200; px = .0004; X, Y = np.meshgrid((np.arange(int(w / px)) + .5) * px - .062, hh - (np.arange(int(hh / px)) + .5) * px); Lb = f.suave([(.020, .012), (.060, .010), (.105, .016), (.140, .040), (.158, .078), (.168, .112), (.188, .142), (.200, .156)], 200); lar = np.interp(np.linspace(0, 1, 200), [0, .3, .6, .85, 1], [.016, .0215, .0265, .0205, .0190])
    from scipy import spatial; d, i = spatial.cKDTree(Lb).query(np.stack([X.ravel(), Y.ravel()], 1)); D = np.maximum((lar[i] - d).reshape(X.shape), .054 - np.hypot(X, Y - .052)); D = np.minimum(D, Y); s_ = (i / 200.0).reshape(X.shape); tg = nrm(np.gradient(Lb, axis=0))[i]; q = np.stack([X.ravel(), Y.ravel()], 1) - Lb[i]; lat = (q[:, 0] * tg[:, 1] - q[:, 1] * tg[:, 0]).reshape(X.shape); arco = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Lb, axis=0), axis=1))])[i].reshape(X.shape)
    fora = np.hypot(X, Y - .052) > .052; bo = f.domo(.0026 - np.abs(D - .0034), .0026) * fora; dentro = P(.0062, .0070, D) * fora; ram = f.domo(.0012 - np.abs(lat - .0055 * np.sin(arco * 130)), .0012); fl = np.zeros_like(X)
    for k in range(12): a0 = .034 + k * .0170; sg = 1 if k % 2 else -1; e = np.hypot((arco - a0) / 1.25, lat - sg * .0068); an = np.arctan2(arco - a0, sg * (lat - sg * .0068)); fl = np.maximum(fl, f.domo(.0058 * (.62 + .38 * np.abs(np.cos(an * 1.5))) - e, .0030))
    mf = np.maximum(ram, P(.05, .3, fl)) * dentro; Hf = bo * .0034 + np.maximum(fl * .0016, ram * .0010) * dentro - .0010 * dentro; al, lv = f.recorte(Hf.astype(np.float32), D.astype(np.float32), w, hh, .022, quinas=40, miolo=7, passo_=.0008, mascaras=dict(ouro=P(.2, .5, bo).astype(np.float32), marfim=mf.astype(np.float32))); al.marca(olho=0, cord=0); dx = w / 2 - .062
    M = mat(t=(.795 + dx, CIMA + .002, zf)); add('voluta', al, f.fecha_normais(lv, 55), [M, D4(1, 1, -1) @ M], id=1, gaiola=.007, peso=1.2)
    Pr, Cr = f.perfil(('p', .001, .0085), ('p', .0400, .0070), ('p', .0410, .0125), ('r', .0465, .0155, .4, 2), ('r', .0525, .0115, .4, 2), ('p', .0540, .0020), h=.0006); Pr, Cr = Pr[::-1], np.array([(.0540, .0020), (.0525, .0115), (.0465, .0155), (.0410, .0125), (.0400, .0070), (.001, .0085)]); an_ = f.torno(Pr, 300, lambda U, V, an, y: (0 * y, dict(z0, ouro=y > .0128))); al_ = f.torno_leve(Cr, 20, quina=60); R = mat(rot_x(Q90), (.795, CIMA + .054, zf + .004)); add('medalhao', an_, al_, [R, D4(1, 1, -1) @ R], id=1, gaiola=.005, peso=1.2)
    bu = busto(.0008 if fino else .0013); B = M4(.795, CIMA + .021, zf + .0125, 0, 0, 0, 1.22); add('busto', bu.move(B), f.leve_de(bu.move(B), 170, .0022), [np.eye(4), D4(1, 1, -1)], id=1, gaiola=.006, peso=1.7)
    mu, cri, hed = mula(.0009 if fino else .0014); G = M4(.995 + .0390, CIMA + .160 + .041, zf + .0105, 1.32, 0, 0, .68); a = f.junta(mu, *[q.marca(ouro=0, olho=0) for q in cri], *[q.marca(olho=0) for q in hed]).move(G); a.marca(marfim=0, cord=0); add('mula', a, f.leve_de(a, 400, .0019, peso=lambda V: 0 * V[:, 0] + .5), [np.eye(4), D4(1, 1, -1)], id=1, gaiola=.007, peso=1.55)
    # between the scrolls: a board of dark wood bent along them, a bar under the mules' necks
    Lt = Lb[40:] + [.795, CIMA + .002]; tx = nrm(np.gradient(Lt, axis=0)); no = np.stack([tx[:, 1], -tx[:, 0]], 1); arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Lt, axis=0), axis=1))])
    def tab(n, m, sg): q = f.reparte(Lt + no * sg * .006, n); z = np.linspace(-zf + .005, zf - .005, m); s = np.linspace(0, arc[-1], n); return f.grade(np.stack([np.broadcast_to(q[:, 0][:, None], (n, m)), np.broadcast_to(q[:, 1][:, None], (n, m)), np.broadcast_to(z, (n, m))], -1), uv=np.stack(np.meshgrid(s, z + zf, indexing='ij'), -1), vira=sg < 0)
    for sg in S2:
        a, l = tab(80, 60, sg), tab(7, 2, sg); out_ = np.repeat(f.reparte(no, 7), 2, 0) * sg
        if (liso(l, 80).N[:, 0].mean() > 0) != (sg > 0): a.F = a.F[:, ::-1]; l.F = l.F[:, ::-1]
        add('tabua%d' % sg, a.marca(**z0), liso(l, 80), id=8, gaiola=.006, peso=.62)
    a, l = varinha([(.998, CIMA + .160, -zf), (.998, CIMA + .160, 0), (.998, CIMA + .160, zf)], .0125, lados=8, passos=2, rel=lambda U, V: .0008 * np.cos(V * 8 + U * 90)); add('barra', a.marca(**z0), l, id=1, gaiola=.004, peso=.6)
    # what bears the mattress: straps of leather crossed
    def cor(X, Y): n = 12; a, b = X * n, Y * n; ca, cb = np.abs((a % 1) - .5), np.abs((b % 1) - .5); s = ((np.floor(a) + np.floor(b)) % 2) * 2 - 1; return .004 * np.where(s > 0, P(.47, .38, ca), P(.47, .38, cb)) - .006 * ((ca > .45) & (cb > .45)), dict(z0)
    add('correias', f.placa(XP, .74, 420, 300, cor).r(rot_x(Q90)).t(XP / 2, YQ + .012, 0), f.placa(XP, .74, 2, 2).r(rot_x(Q90)).t(XP / 2, YQ + .012, 0), [np.eye(4), D4(-1, 1, 1), D4(1, -1, 1) @ mat(t=(0, -2 * YQ - .030, 0))], id=9, gaiola=.009, peso=.25)
    # the mattress, a quarter of it: wool stuffed and stitched through in rows, a cord round its two edges, pressed where three lie
    Pm = np.concatenate([[[-.018, 0]], [[-.018 + .018 * math.sin(a), .020 - .020 * math.cos(a)] for a in np.linspace(.2, Q90, 12)], [[.007 * math.sin(b * math.pi), .020 + .072 * b] for b in np.linspace(.04, .96, 56)], [[-.046 + .046 * math.cos(a), .092 + .046 * math.sin(a)] for a in np.linspace(0, Q90 - .1, 26)]]); Cm = np.array([(-.014, .003), (0, .020), (.007, .056), (0, .092), (-.013, .124), (-.046, .138)])
    def lm(S, V, Y): c = f.domo(.0046 - np.abs(Y - .020), .0046) + f.domo(.0046 - np.abs(Y - .096), .0046); q = .5 - .5 * np.cos(TAU * S / .095); w = np.sin(S * 210 + 3 * np.sin(S * 41) + 5 * np.sin(Y * 40)); k = 1 - P(.0, .5, c); return c * .0060 + k * (.0050 * q ** .5 * np.sin(np.clip((Y - .02) / .076, 0, 1) * math.pi) + .0016 * np.abs(w) * np.exp(-np.minimum(np.abs(Y - .020), np.abs(Y - .096)) / .012)), dict(z0, cord=P(.08, .3, c))
    def tm(X, Z): lx = np.abs(((X / .1194) + .5) % 1 - .5) * .1194; lz = np.abs((Z / .098 + .5) % 1 - .5) * .098; r_ = np.hypot(lx, lz); q = np.minimum(AC - X, BC - Z); k = P(.012, .050, q); a = np.arctan2(lz, lx); cos_ = np.exp(-(lx / .0055) ** 2); return k * (.0055 * np.cos(np.pi * lx / .1194) ** 0 + .0050 * np.sin(np.pi * lx / .1194) - .0046 * np.exp(-(lx / .0085) ** 2) - .0070 * np.exp(-(r_ / .020) ** 2) + .0008 * np.sin(a * 6) * np.exp(-((r_ - .024) / .012) ** 2)) + .0012 * np.sin(X * 71 + 2 * np.sin(Z * 29)) * np.sin(Z * 53 + X * 11) * k, dict(z0)
    dob = lambda V: V - np.stack([0 * V[:, 0], afunda(V[:, 0], V[:, 2]) * P(.03, .12, V[:, 1]), 0 * V[:, 0]], 1)
    a = laje(AC, BC, .045, (720, 300, 24) if fino else (360, 160, 12), Pm, tm, lm, dob, baixo=False); l = liso(laje(AC, BC, .045, (9, 3, 1), Cm, None, None, dob, baixo=False), 80); add('colchao', a, l, [M4(XC, .3665, 0) @ e for e in TODOS4], id=7, gaiola=.022, peso=.82)
    # the cushions of purple
    ap = lambda x, z: .046 * np.exp(-((x + .02) / .075) ** 2 - ((z - .06) / .13) ** 2); pano_, corda = coxim(.31, .60, .150, (190, 330), (6, 10), ap); on = [M4(.785, .566, 0, 0, 0, .20), M4(.110, .553, .010, .06, 0, .03)]; add('almofada', *pano_, on, id=10, gaiola=.017, peso=1.0); add('corda', *corda, on, id=11, gaiola=.0035, peso=.7)
    dens = f.empacota(p, tam, 4); n_ = {q.nome: len(q.leve.tri()) * len(q.vezes) for q in p}; print('  densidade %.0f pontos/m, %d tri' % (dens, sum(n_.values())), n_, flush=True); return p, f.grava(p, tam, ('ouro', 'marfim', 'olho', 'cord'), ao_longe=.30, ao_perto=.015), dens


def faixas(T, x, lista, base):
    """Stripes woven across x (a distance): lista [(from, to, colour)] over the ground."""
    c = np.broadcast_to(t.lin(base), (*x.shape, 3)).copy(); m = 1.2 / T.dens
    for a, b, cor in lista: c = t.mist(c, t.lin(cor), (P(a - m, a + m, x) * P(b + m, b - m, x)).astype(np.float32))
    return c


@feito
def leito(tam=1024):
    p, m, dens = assado('leito', lambda: _leito(tam)); T = t.Tela(m, dens); x, y, z = [T.P[..., k] for k in range(3)]; ou, mf, cd = T['ouro'], T['marfim'], T['cord']
    for k, e in ((3, (1, 0, 0)), (8, (0, 0, 1))): T.poe(t.madeira(T, e, '#5a3018', '#1a0c06', rug=.30), T.id(k))
    br = T.id(1); bronze_velho(T, br); T.poe(t.marfim(T, '#e6d8b6', '#8a5c30', rug=.34), mf); T.poe((t.lin('#ecdcbc'), .28, 0, 0), T['olho'] * br); T.poe(t.pano(T, '#5e3a22', rug=.62, fio=.004), T.id(9))
    # the wool of the mattress: broad bands of deep green and madder on an undyed ground, thin lines of ochre by them, the same to both ends
    q = np.abs(x); fa = []
    for c0, cor in ((.1194, '#4b2430'), (.3582, '#8a3524'), (.5970, '#4b2430'), (.8358, '#8a3524')): fa += [(c0 - .044, c0 + .044, cor), (c0 - .033, c0 - .029, '#d6b878'), (c0 + .029, c0 + .033, '#d6b878'), (c0 - .058, c0 - .053, '#a5793a'), (c0 + .053, c0 + .058, '#a5793a')]
    k = T.id(7); la(T, faixas(T, q, fa, '#cbb487'), k, .0026, 31); la(T, '#8a3324', k * cd, .0016, 33)
    # the purple: two bands of gold thread, and between them small rounds
    k = T.id(10); la(T, K['purpura'], k, .0022, 36); az = np.abs(z); ln = lambda a, w_: P(w_ / 2 + .0010, w_ / 2 - .0005, np.abs(az - a)); face = k * (np.abs(x) < .152); fio = np.clip(ln(.205, .0036) + ln(.252, .0036), 0, 1); u_ = (x / .040 + .5) % 1 - .5; ro_ = np.hypot(u_ * .040, az - .2285); fio = np.maximum(fio, P(.0022, .0010, np.abs(ro_ - .0125))); fio = np.maximum(fio, P(.0056, .0044, ro_)); T.poe((t.lin('#c2923f') * (1 + .25 * np.sin(x * 2600)[..., None] * np.sin(z * 2600)[..., None]).astype(np.float32), .50, 0, .0005), face * fio); la(T, '#b98a3c', T.id(11), .0016, 39)
    pn = T.id(7, 10, 11); T.suja('#20120a', .55, .10, 1 - .55 * pn); T.gasta(.40, 1.35, mask=1 - .7 * pn); T.poe(t.ouro(T, rug=.28, falha=.04), ou * (1 - pn)); tex = T.fim(ao=.92)
    pano = [q for q in p if q.nome in ('colchao', 'almofada', 'corda')]; p = [q for q in p if q not in pano]   # (the cloth a model of its own: the recipe dyes it only where there is wool)
    guarda('leito', dict(festa_leito=dict(t=tex)), {'leito-roupa': dict(lods=lods(pano), anc=None, set='festa_leito'), 'leito-banquete': dict(lods=lods(p), anc=dict(colchao=(XC, .478, 0, 1.84, .74), cotovelo1=(.76, .612, .06), cotovelo2=(.09, .596, .06)), set='festa_leito')})


# ------------------------------ what the feast handles ------------------------------
def fita_de_hera(w, h, px=.0002):
    """A vine of ivy that runs round a cup, w × h metres, its two ends the same: → (height 0..1)."""
    from skimage.draw import polygon
    nx, ny = int(w / px), int(h / px); X, Y = np.meshgrid((np.arange(nx) + .5) * px, h - (np.arange(ny) + .5) * px); n = 6; o = lambda x: h * (.5 + .20 * np.sin(x / w * TAU * n)); H = f.domo(.0011 - np.abs(Y - o(X)) * .8, .0011) * .55; q = np.array([(0, .06), (.19, -.05), (.43, .06), (.37, .30), (.52, .52), (.27, .60), (0, 1.0)]); Q0 = np.concatenate([q, q[-2:0:-1] * [-1, 1]])
    for i in range(2 * n):
        xc = (i + .5) / (2 * n) * w; sg = 1 if i % 2 else -1; e = h * .44; R = np.array([[math.cos(.35 * sg), -math.sin(.35 * sg)], [math.sin(.35 * sg), math.cos(.35 * sg)]]); V = (Q0 * e * [1, sg]) @ R.T + [xc, o(xc) + sg * h * .06]; M = np.zeros((ny, nx * 3)); rr, cc = polygon((h - V[:, 1]) / px, V[:, 0] / px + nx, M.shape); M[rr, cc] = 1; M = M[:, :nx] + M[:, nx:2 * nx] + M[:, 2 * nx:]; d = nd.distance_transform_edt(np.pad(M > 0, 1))[1:-1, 1:-1] * px; k = f.domo(d, .0016); ei = (np.array([[0, .1], [0, .9]]) * e * [1, sg]) @ R.T + [xc, o(xc) + sg * h * .06]; ve = f.risco(X, Y, ei, .0005); H = np.where(d > 0, k * .95 - ve * .35, H)
        xb = xc + w / (4 * n)
        for a, b in ((-.0022, 0), (.0022, 0), (0, .0030)): H = np.maximum(H, f.domo(.0017 - np.hypot(X - xb - a, Y - o(xb) - (.0052 + b) * -sg), .0017) * .9)
    return nd.gaussian_filter(H, .7).astype(np.float32)


def _loica(tam):
    p = []
    def add(n, a, l, vz=None, mo='taca', **k): p.append(Peca(n, a, l, vz, modelo=mo, **k))
    OV, FA = f.ovos(), f.folhas_agua(); z0 = dict(ouro=0, folha=0, flor=0, dentro=0)
    # the cup: red glossed clay, a vine of ivy in relief under its lip, two handles with a rest for the thumb. Empty.
    Pp, C = f.perfil(('p', .001, .0035), ('p', .024, .0030), ('p', .025, 0), ('p', .029, 0), ('r', .0275, .0075, .4, 2), ('p', .021, .010), ('p', .021, .0125), ('r', .0485, .034, .22, 4), ('c', .0505, .066, .04, 2), ('r', .0530, .0715, .4, 2), ('p', .0505, .0735), ('p', .0478, .0670), ('r', .0455, .036, .06, 2), ('r', .001, .0165, .30, 3), h=.0005); C = magro(Pp, 13)
    it = int(np.argmax(Pp[:, 1])); sb = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Pp, axis=0), axis=1))])[it]; Ht = fita_de_hera(TAU * .05, .0290)
    def rt(U, V, an, y): fo_ = V < sb; k = P(.0335, .035, y) * P(.0645, .063, y) * fo_; H = le_img(Ht, an / TAU, np.clip((y - .0345) / .0290, 0, 1), 1.0, 1.0) * k; q = P(.015, .017, y) * P(.0325, .030, y) * fo_; return H * .0026 + .0009 * np.abs(np.sin(an * 14)) * q, dict(z0, dentro=~fo_)
    add('taca', f.torno(Pp, 620, rt), f.torno_leve(C, 24, quina=62), id=1, gaiola=.004)
    a, l = varinha([(.0475, .0600, 0), (.0620, .0660, 0), (.0745, .0590, 0), (.0750, .0445, 0), (.0640, .0330, 0), (.0470, .0310, 0)], ((0, .0042), (.4, .0034), (.8, .0032), (1, .0046)), ns=18, nc=120, lados=5, passos=11, up=(0, 0, 1)); po_ = f.barro([E((.0660, .0668, 0), (.0135, .0026, .0085), 0), E((.0770, .0672, 0), (.0050, .0024, .0055), .003)], .0006, it=1); pl = f.leve_de(po_, 34, .0014); add('alca', f.junta(a.marca(**z0), po_.marca(**z0)), f.junta(l, pl), [D4(1, 1, 1), D4(-1, 1, 1)], id=1, gaiola=.003, peso=.95)
    # the plate: the same clay, a low foot, a ring of beads, a star pressed in its middle
    mo = 'prato'; Pp, C = f.perfil(('p', .001, .0050), ('p', .046, .0045), ('p', .047, 0), ('p', .052, 0), ('p', .053, .0065), ('r', .100, .0150, .05, 2), ('r', .1085, .0265, -.18, 3), ('r', .1060, .0285, .5, 2), ('p', .1030, .0272), ('c', .0930, .0185, .10, 3), ('p', .001, .0120), h=.0006); it = int(np.argmax(Pp[:, 1])); sb = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Pp, axis=0), axis=1))])
    def rp(U, V, an, y):
        r = np.interp(V, sb, Pp[:, 0]); de = V > sb[it]; c = P(.0955, .0965, r) * P(.1015, .1005, r) * de; d = le_img(OV, an / TAU * 60, np.clip((r - .0957) / .0053, 0, 1), 1.0, 1.0) * c * .0011; st = f.domo(.0190 * (.45 + .55 * np.abs(np.cos(an * 4)) ** 1.6) - r, .004) * de; fi = sum(f.domo(.0009 - np.abs(r - q), .0009) for q in (.024, .0265, .062, .088)) * de; return d + st * .0013 + fi * .0007 , dict(z0, dentro=0 * y)
    # (its bottom flat like a page: turned, the triangles that meet in the middle show their edges as rays)
    ic = it + int(np.argmin(np.abs(Pp[it:, 0] - .0925))); Co = magro(Pp[:ic + 1], 14); q = np.arange(28) / 28 * TAU; an_ = lambda r: np.stack([r * np.sin(q), 0 * q + np.interp(-r, -Pp[it:, 0], Pp[it:, 1]), r * np.cos(q)], 1); Vd = np.concatenate([an_(Pp[ic, 0]), an_(.047), [[0, .0120, 0]]]); k1 = (np.arange(28) + 1) % 28; k0 = np.arange(28); Fd = np.concatenate([np.stack([k0, k1, k1 + 28], 1), np.stack([k0, k1 + 28, k0 + 28], 1), np.stack([k0 + 28, k1 + 28, 0 * k0 + 56], 1)]); fd = f.Malha(Vd, Fd, uv=Vd[:, [0, 2]] * [1, -1] + [1, 0])
    if fd.normais()[:, 1].sum() < 0: fd = f.Malha(Vd, Fd[:, ::-1], uv=fd.uv)
    tl = f.torno_leve(Co, 28, quina=58); add('prato', f.torno(Pp, 700, rp), f.junta(tl, f.Malha(fd.V, fd.tri(), uv=fd.uv, N=fd.normais())), mo=mo, id=1, gaiola=.004)
    # the jug of bronze: a swelling body, a neck with a collar, a lip pinched into a spout, a handle that ends in a leaf laid on the shoulder
    mo = 'jarra'; Pp, C = f.perfil(('p', .001, .004), ('p', .030, .003), ('p', .031, 0), ('p', .036, 0), ('r', .035, .008, .4, 2), ('p', .025, .012), ('p', .024, .018), ('r', .062, .080, .16, 4), ('r', .056, .128, .22, 3), ('s', .021, .172, .2, 4), ('p', .020, .180), ('r', .0235, .184, .5, 2), ('p', .020, .188), ('c', .036, .232, .10, 4), ('r', .0375, .238, .5, 2), ('p', .034, .239), ('c', .0175, .186, -.10, 3), ('p', .001, .180), h=.0008); it = int(np.argmax(Pp[:, 1])); sb = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Pp, axis=0), axis=1))])[it]; Hj = fita_de_hera(TAU * .058, .034, .00025); C = magro(Pp, 18)
    def rj(U, V, an, y): fo_ = V < sb; k = P(.098, .1005, y) * P(.1345, .132, y) * fo_; H = le_img(Hj, an / TAU, np.clip((y - .0995) / .034, 0, 1), 1.0, 1.0) * k; q = P(.018, .024, y) * P(.074, .062, y) * fo_; g = (((y > .1805) & (y < .1875)) | ((np.abs(y - .0975) < .0014) | (np.abs(y - .1360) < .0014))) & fo_; return H * .0024 + .0016 * (np.abs(np.sin(an * 9)) - .5) * q + .0008 * g, dict(z0, ouro=g, dentro=~fo_ & (y < .200))
    def bico(m):
        V = m.V.copy(); k = P(.190, .236, V[:, 1]); V[:, 0] *= 1 - .42 * k * P(-.01, .03, V[:, 2]); V[:, 2] += k * P(.0, .035, V[:, 2]) * .020; V[:, 1] += k * P(.0, .040, V[:, 2]) * .010 - .0; return f.Malha(V, m.tri(), m.A, m.uv)
    # (outside and inside each on its own: baked together, the thin wall gave the spout the dark of the inside)
    lv = lambda Q, n: f.fecha_normais(bico(f.torno_leve(magro(Q, n), 18, quina=62)), 66); add('jarra', bico(f.torno(Pp[:it + 1], 480, rj)), lv(Pp[:it + 1], 15), mo=mo, id=2, gaiola=.005, peso=.92)
    add('jarra-dentro', bico(f.torno(Pp[it:], 200, lambda U, V, an, y: (0 * U, dict(z0, ouro=0 * y, dentro=y < .200)))), lv(Pp[it:], 4), mo=mo, id=2, gaiola=.005, peso=.45)
    a, l = varinha([(0, .118, -.0560), (0, .150, -.0700), (0, .200, -.0760), (0, .244, -.0620), (0, .250, -.0440), (0, .236, -.0325)], ((0, .0062), (.4, .0046), (.8, .0044), (1, .0062)), ns=20, nc=160, lados=6, passos=9, up=(1, 0, 0), rel=lambda U, V: .0005 * np.cos(V * 6)); fo = f.barro([E((0, .1240, -.0580), (.0085, .0170, .0052), 0), E((0, .1040, -.0610), (.0056, .0150, .0038), .005)] + [E((sx * .0105, .1230, -.0565), (.0068, .0120, .0040), .002, rot_z(sx * .5)) for sx in S2] + [SU([(0, .140, -.0640), (0, .118, -.0655), (0, .094, -.0660)], .0010, .001)], .0007, it=1); fl = f.leve_de(fo, 90, .0014); bo_ = f.barro([E((0, .2525, -.0530), (.0070, .0060, .0075), 0), E((0, .2590, -.0560), (.0045, .0060, .0045), .003)], .0008, it=1)
    add('asa-j', f.junta(a.marca(**z0), fo.marca(**z0), bo_.marca(**{**z0, 'ouro': 1})), f.junta(l, fl, f.leve_de(bo_, 36, .0016)), mo=mo, id=2, gaiola=.004, peso=1.0)
    # the wreath: two withies twined, laurel laid along them both ways, seven roses
    mo = 'grinalda'; Rg = .086; hs = lambda n, fa: (lambda q: np.stack([(Rg + .0032 * np.cos(6 * q + fa)) * np.sin(q), .0085 + .0032 * np.sin(6 * q + fa), (Rg + .0032 * np.cos(6 * q + fa)) * np.cos(q)], 1))(np.linspace(0, TAU, n, endpoint=False)); a = f.varre(f.redonda(12, .0025), hs(420, 0), fecha=True, relevo=lambda U, V: .0004 * np.sin(V * 900 + U * 900)); l = f.varre(f.redonda(3, .0030), hs(20, 0), fecha=True); add('vime', a.marca(**z0), liso(f.Malha(l.V, l.tri(), uv=l.uv), 130), mo=mo, id=3, gaiola=.003, peso=.45)
    def louro(n, m):
        L, w_ = .046, .0165; s = np.linspace(0, 1, n); v = np.linspace(-1, 1, m); S, V = np.meshgrid(s, v, indexing='ij'); W = w_ / 2 * np.clip(np.sin(np.pi * np.clip(S, 0, 1) ** .78), .0, 1) ** .85; ve = np.exp(-(V / .10) ** 2) * .0010 * (1 - S) + .00035 * np.abs(np.sin((S * 7 - np.abs(V) * 1.6) * np.pi)) * (np.abs(V) > .08) if n > 20 else 0 * S; y = .0070 * np.sin(S * 2.3) - .0030 * (1 - V ** 2) * np.sin(np.pi * S) + ve; g = f.grade(np.stack([V * W, y + .0003, S * L], -1), uv=np.stack([V * W, S * L], -1)); g = g if g.normais()[:, 1].sum() > 0 else f.Malha(g.V, g.F[:, ::-1], uv=g.uv); T = g.tri(); V_ = g.V; g = f.Malha(V_, T[np.linalg.norm(np.cross(V_[T[:, 1]] - V_[T[:, 0]], V_[T[:, 2]] - V_[T[:, 0]]), axis=1) > 1e-10], uv=g.uv); b = f.Malha(g.V - [0, .0006, 0], g.F[:, ::-1], uv=g.uv + [.05, 0]); return f.junta(g, b)
    rs = np.random.default_rng(1092); vz = []; n = 28
    for i in range(n): a0 = i / n * TAU + rs.uniform(-.04, .04); fo_ = i % 2; vz.append(mat(rot_y(a0)) @ mat(rot_y((Q90 - .50) if fo_ else (Q90 + .45)), (0, .0105 + .0030 * (i % 3), Rg + (.003 if fo_ else -.003))) @ mat(rot_x(-.22 + rs.uniform(-.15, .10)) @ rot_z(rs.uniform(-.35, .35)), (0, 0, 0), .86 + rs.uniform(-.08, .12)))
    lb = louro(4, 3); add('louro', louro(70, 36).marca(**{**z0, 'folha': 1}), f.fecha_normais(lb, 85), vz, mo=mo, id=4, gaiola=.0035, peso=1.15, inteira=True)
    pe = []
    for ca, (np_, R0, A0, inc, y0) in enumerate(((3, .0030, .0085, 1.25, .0060), (5, .0070, .0095, .95, .0040), (6, .0115, .0105, .52, .0018), (7, .0155, .0110, .16, .0005))):
        for k in range(np_):
            q = k / np_ * TAU + ca * .7 + .16 * math.sin(k * 2.4 + ca); rr, al = R0 * (1 + .07 * math.sin(k * 3.1 + ca * 2)), A0 * (1 + .13 * math.sin(k * 2.1 + ca)); nn, mm = 26, 26; S, V = np.meshgrid(np.linspace(0, 1, nn), np.linspace(-1, 1, mm), indexing='ij'); la_ = (.62 + .38 * S) * rr * math.pi / np_ * 1.45; th = V * la_ / max(rr, 1e-4) * np.sqrt(np.clip(1 - np.clip(S - .55, 0, 1) ** 2 * 3.2 * np.abs(V) ** 1.5, .2, 1)); R_ = rr * (.35 + .65 * S ** .6) + np.cos(inc) * al * S * .35 + .0020 * np.clip(S - .75, 0, 1) * 4 * .5; Yp = y0 + al * math.sin(inc) * S * (1 - .12 * np.abs(V) ** 2) - .0018 * np.clip(S - .8, 0, 1) * 5 * (.3 + math.cos(inc)); pe.append(f.grade(np.stack([R_ * np.sin(q + th), Yp, R_ * np.cos(q + th)], -1), A=dict(flor=((.10, .22, .40, .60)[ca] * (.55 + .45 * S) + .34 * P(.80, 1.0, np.maximum(S, np.abs(V) * S * 1.05))).ravel())))
    dupla = lambda g: f.junta(g, f.Malha(g.V - [0, .0002, 0], g.F[:, ::-1], g.A)); rosa = f.junta(*[dupla(g) for g in pe], f.barro([E((0, .0010, 0), (.0110, .0040, .0110), 0)], .0012, it=1).marca(flor=.10)); an = lambda n_, r_, y_, fa=0: np.array([(r_ * math.sin((k + fa) / n_ * TAU), y_, r_ * math.cos((k + fa) / n_ * TAU)) for k in range(n_)]); N_ = 9; Vr = np.concatenate([an(N_, .0205, .0008), an(N_, .0165, .0062), an(N_, .0085, .0125), [[0, .0138, 0]]]); Fr = []
    for c in range(2):
        for k in range(N_): a_, b_ = c * N_ + k, c * N_ + (k + 1) % N_; Fr += [(a_, b_, b_ + N_), (a_, b_ + N_, a_ + N_)]
    Fr += [(2 * N_ + k, 2 * N_ + (k + 1) % N_, 3 * N_) for k in range(N_)]; lr = f.Malha(Vr, np.array(Fr), uv=Vr[:, [0, 2]] * [1, -1] * (1.0 + 0 * Vr[:, :1])); lr = f.fecha_normais(lr if lr.normais()[:, 1].sum() > 0 else f.Malha(lr.V, lr.F[:, ::-1], uv=lr.uv), 90)
    vf = [mat(rot_y(i / 7 * TAU + rs.uniform(-.10, .10))) @ mat(rot_y(rs.uniform(0, 6)) , (0, .0120, Rg + rs.uniform(-.004, .005)), .90 + rs.uniform(-.12, .20)) for i in range(7)]; add('rosa', rosa.marca(ouro=0, folha=0, dentro=0), lr, vf, mo=mo, id=5, gaiola=.0060, peso=1.5, inteira=True)
    dens = f.empacota(p, tam, 3); print('  densidade %.0f pontos/m' % dens, conta(p), flush=True); por = {}; [por.setdefault(q.modelo, []).append(q) for q in p]; return por, f.grava(p, tam, ('ouro', 'folha', 'flor', 'dentro'), ao_longe=.06, ao_perto=.006), dens


@feito
def loica(tam=512):
    """Red glossed clay, bronze, laurel and roses."""
    por, m, dens = assado('loica', lambda: _loica(tam)); T = t.Tela(m, dens); P_ = T.P; n = t.ruido(P_, .014, 3, 3); n2 = t.ruido(P_, .003, 5, 2); ou = T['ouro']
    b = t.lin('#7c2c19') * (1 + (n[..., None] - .5) * .34); b = t.mist(b, t.lin('#4a170c'), T.fundo * .8); T.poe((b, .27 + .16 * n + .06 * n2, 0, (n2 - .5) * np.float32(.00006)), T.id(1)); T.gasta(.35, 1.30, rug=.10, mask=T.id(1)); bronze_velho(T, T.id(2)); T.poe((t.lin('#1a100a'), .55, 1.0, 0), T['dentro'] * T.id(2)); T.poe(t.madeira(T, (1, 0, 0), '#6b5230', '#33260f', rug=.7), T.id(3))
    k = T.id(4); ve = t.mist(np.broadcast_to(t.lin('#34502a'), b.shape), t.lin('#8c9c4c'), np.clip(T.aresta * .7 + .9 * (t.ruido(P_, .03, 9, 2) - .45), 0, 1)) * (1 + (n2[..., None] - .5) * .3); T.poe((ve, .42, 0, 0), k); T.poe((t.lin('#8a9468'), .62, 0, 0), k * (T.NO[..., 1] < -.2))
    k = T.id(5); r_ = np.hypot(P_[..., 0], P_[..., 2]); rs = t.mist(np.broadcast_to(t.lin('#a3243c'), b.shape), t.lin('#dd8a8e'), np.clip(T['flor'], 0, 1) * (.45 + .55 * P(.004, .018, r_))) * (1 + (n[..., None] - .5) * .3); rs = rs * (1 - .72 * T.fundo[..., None]) * (.55 + .45 * T.AOP[..., None]); T.poe((rs, .62, 0, 0), k); T.suja('#1b110a', .40, .08, 1 - .6 * T.id(4, 5)); T.gasta(.30, 1.25, mask=T.id(2)); T.poe(t.ouro(T, rug=.28, falha=.03), ou * T.id(2)); tex = T.fim(ao=.9)
    s = 'festa_loica'; guarda('loica', {s: dict(t=tex)}, {'taca': dict(lods=lods(por['taca']), anc=dict(boca=(0, .0735, 0, .095, .095)), set=s), 'jarra': dict(lods=lods(por['jarra']), anc=dict(boca=(0, .240, .012, .06, .06), pega=(0, .200, -.076)), set=s), 'prato': dict(lods=lods(por['prato']), anc=dict(apoio1=(0, .0125, 0, .13, .13)), set=s), 'grinalda': dict(lods=lods(por['grinalda']), set=s)})


if __name__ == '__main__': A.main()
