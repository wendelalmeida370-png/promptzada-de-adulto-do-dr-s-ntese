# classico_b: the bull, the fires and the furniture of the first cities' hall — «o salão do grifo» (planos/vitrine.md §9): the bull
# of dark stone with its horns of gold, the painted hearth, the tripod cauldron, the lamp of leaves, the jar of the octopus, the
# panelled benches, the council's table of ivory rosettes, its high chairs, the shield of dappled hide, the leaf of the inner doors.
#   VENV/bin/python arte/nobre/povos/classico_b.py touro [fogos moveis escudo porta] [ver] [tinta] [pacote]
# How the workshop goes: arte/nobre/LEIA.md.
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.dirname(AQUI)]
import forma as f, tinta as t, motivos as mo, relevo as rv
from atelie import Atelie
from cores import CLASSICO as COR
from forma import Peca, TAU, le_img, mat, rot_x, rot_y, rot_z, v3, u, tira
from scipy import ndimage as nd
from grego import volta, outra, E
A = Atelie('classico', herois=('touro',), Q=dict(touro=dict(a=60, n=50, o=58), porta=dict(a=74, n=48, o=56)), sufixo='-4')
feito, assado, guarda = A.feito, A.assado, A.guarda
PI = math.pi; I4 = np.eye(4); S2 = (1, -1); ES = f.ESPELHO
T_ = lambda p, r, k=0.0, **q: u(f.Tubo(p, r, **q), k)
C_ = lambda a, b, ra, rb, k=0.0: u(f.RoundCone(v3(*a), v3(*b), ra, rb), k)
on = lambda y, a, b: (y > a) & (y < b)
fx = lambda y, a, b: np.clip((y - a) / (b - a), 0, 1)
solto = lambda m, a=60: f.fecha_normais(f.abre(f.Malha(m.V, m.tri()), a), a)
tri_ = lambda p: sum(len(q.leve.tri()) * len(q.vezes) for q in p)


# ------------------------------ the bull ------------------------------
HP = .60                                                # (its block's height)
CAB = mat(rot_y(.30) @ rot_z(-.05) @ rot_x(.80), (.030, 1.065, .560), .96)   # (the head's own frame in the beast's: turned a little to who comes in)
OLHO = (.0760, .0010, .1500, .0215)                     # (an eye in the head's frame, and its radius)


def _cabeca():
    """The bull's head in its own frame: the poll at the origin, the muzzle to +Z, the brow to +Y. Long; the brow broad and flat, the eyes small and wide apart under it, the muzzle blunt."""
    H = [E((0, -.034, .030), (.092, .082, .105), 0), E((0, -.012, .110), (.080, .056, .100), .035), E((0, -.036, .165), (.074, .052, .090), .035)]     # (the skull; the brow; the face under the eyes)
    H += [T_([(0, .012, .120), (0, .002, .220), (0, -.012, .320), (0, -.026, .385)], [.056, .047, .042, .041], .035, achata=((0, 1, 0), .82))]           # (the long bridge of the nose)
    H += [T_([(0, -.080, .070), (0, -.082, .180), (0, -.074, .290), (0, -.066, .365)], [.064, .052, .041, .037], .04)]                                  # (the jaw)
    H += [E((0, -.036, .396), (.057, .042, .040), .028), E((0, -.080, .372), (.043, .024, .046), .018), E((0, -.046, .350), (.052, .040, .060), .03)]    # (the muzzle's pad; the chin; the lips)
    for s in S2:
        H += [E((.062 * s, -.084, .072), (.038, .072, .080), .035), T_([(.066 * s, -.036, .215), (.079 * s, -.040, .150), (.088 * s, -.038, .085)], [.010, .018, .016], .030)]    # (the cheek; its bone)
        H += [T_([(.050 * s, .024, .208), (.075 * s, .0265, .172), (.0865 * s, .0225, .135), (.080 * s, .012, .090)], [.007, .0125, .0135, .008], .026)]     # (the brow over the eye)
        cx, cy, cz, r = OLHO; H += [tira(f.Ellipsoid(v3((cx + .010) * s, cy - .001, cz + .004), (.012, .0165, .027), rot_y(.25 * s)), .012)]
        c = v3(cx * s, cy, cz); d0 = f.nrm(v3(.92 * s, .06, .38)); lx = f.nrm(np.cross([0, 1, 0], d0)); ly = np.cross(d0, lx)
        no = lambda a, b, e=0.0: c + f.nrm(d0 * math.sqrt(max(1e-3, 1 - a * a - b * b)) + lx * a + ly * b) * (r + e)
        H += [u(f.Sphere(c, r), .002)]
        H += [T_([no(-.98, -.12), no(-.55, .36), no(.0, .52), no(.55, .36), no(.98, -.12)], [.0030, .0056, .0066, .0056, .0030], .005, n=26), T_([no(-.98, -.16), no(-.5, -.52), no(.0, -.62), no(.5, -.52), no(.98, -.16)], [.0024, .0038, .0044, .0038, .0024], .005, n=26)]   # (the lids)
        H += [T_([(.026 * s, -.004, .350), (.044 * s, -.006, .388), (.052 * s, -.024, .408)], [.010, .0140, .010], .014)]                                   # (the wing of the nostril)
        H += [tira(f.Tubo([(.018 * s, -.028, .442), (.032 * s, -.016, .434), (.046 * s, -.018, .418), (.050 * s, -.030, .408)], [.0045, .0095, .0090, .0035]), .005)]
        H += [T_([(.080 * s, -.004, .034), (.112 * s, .016, .014)], [.036, .032], .025)]                                                                    # (the horn's root)
        H += [T_([(.036 * s, .026, .200), (.038 * s, .012, .270), (.038 * s, -.002, .335)], [.008, .0065, .006], .014)]                                     # (the bridge's edge)
    P0 = [q for q in H if q.op == 'u']
    for s in S2:
        H.append(tira(f.Tubo(f.na_pele(P0, [(0, -.064, .44), (.022 * s, -.062, .432), (.042 * s, -.060, .400), (.052 * s, -.060, .350), (.058 * s, -.058, .295)]), [.0040, .0044, .0044, .0036, .0012]), .003))   # (the mouth)
        H.append(T_(f.na_pele(P0, [(.085 * s, -.050, .170), (.075 * s, -.040, .230), (.066 * s, -.045, .270), (.056 * s, -.040, .320)]), [.0010, .0042, .0036, .0010], .007))                                # (the vein of the cheek)
        for k in range(3): H.append(tira(f.Tubo(f.na_pele(P0, [(.030 * s, .030, .285 + .022 * k), (.050 * s, .005, .272 + .024 * k), (.060 * s, -.020, .270 + .026 * k)]), [.0004, .0026, .0004]), .006))      # (the folds of the nose)
        for k in range(2): H.append(tira(f.Tubo(f.na_pele(P0, [((.050 + .006 * k) * s, .050, .185 + .010 * k), (.085 * s, .045 + .010 * k, .150), (.100 * s, .030 + .012 * k, .105)]), [.0004, .0026, .0004]), .005))   # (the folds over the lid)
    H += [tira(f.Tubo([(0, -.026, .446), (0, -.062, .440)], .0024), .004)]
    return H


def _cachos(H):
    """The curls between the horns, laid on the head's clay H: rows of small spirals of hair, each a snail. In the head's frame."""
    L = []; P0 = [q for q in H if q.op == 'u']; cn = f.barro([E((0, 0, 0), (.0170, .0170, .0085), 0)] + [tira(f.Tubo([(.0155 * (1 - k / 28) * math.cos(k * .50), .0155 * (1 - k / 28) * math.sin(k * .50), .0080 - .0040 * (1 - k / 28) ** 2) for k in range(27)], .0020), .0012)], .0012, it=1)
    for fila, (z, n, larg) in enumerate(((-.066, 5, .062), (-.042, 6, .074), (-.016, 5, .066), (.010, 6, .070), (.036, 5, .056), (.060, 4, .040), (.082, 3, .024))):
        x = (np.arange(n) - (n - 1) / 2) / ((n - 1) / 2) * larg; p = f.na_pele(P0, np.stack([x, .06 + 0 * x, z + 0 * x + .010 * np.abs(x / larg)], 1), .001, 20); e = 1e-3; g = f.nrm(np.stack([f.campo(P0, p + v) - f.campo(P0, p - v) for v in np.eye(3) * e], 1))
        for i in range(n): lx = f.nrm(np.cross([0, 0, 1.], g[i])); R = np.stack([lx, np.cross(g[i], lx), g[i]], 1); sg = 1 if x[i] > 1e-6 or (abs(x[i]) < 1e-6 and fila % 4 == 0) else -1; L.append(cn.copia().move(mat(R @ rot_z(1.1 * i + fila), p[i], 1.0 + .10 * ((i * 3 + fila) % 3 - 1)) @ np.diag([sg, 1, 1, 1.0])))
    return [m if np.linalg.det(np.eye(3)) > 0 else m for m in L]


def _casco(c, a=0.0, e=1.0):
    """A cloven hoof standing flat, its toes to +Z turned by a: prims."""
    R = rot_y(a); at = lambda x, y, z: tuple(v3(*c) + R @ v3(x * e, y * e, z * e)); P = []
    for s in S2:
        P += [T_([at(.017 * s, .070, -.010), at(.0195 * s, .040, .012), at(.0205 * s, .017, .026)], [.024 * e, .0275 * e, .0215 * e], .008), E(at(.0205 * s, .018, .030), (.0215 * e, .0200 * e, .042 * e), .010, R), E(at(.0165 * s, .012, .062), (.0125 * e, .0125 * e, .018 * e), .010, R), E(at(.023 * s, .062, -.040), (.012 * e, .015 * e, .011 * e), .006, R)]   # (the two toes; the dew claws)
    P += [tira(f.Tubo([at(0, .050, .050), at(0, .022, .070), at(0, -.004, .095)], [.0020 * e, .0045 * e, .0055 * e]), .003), tira(f.Tubo([at(0, .030, -.030), at(0, .002, -.045)], .0055 * e), .005)]
    return P


def _corpo(h=.0050):
    """The beast without its head, its feet at y 0, +Z its way: walking, the weight thrown on the shoulders, the tail lashed over the back."""
    P = [E((0, .735, .150), (.208, .240, .300), 0), E((0, .690, -.130), (.198, .205, .300), .10), E((0, .770, -.420), (.172, .175, .215), .08)]                          # (the ribs, the belly, the croup)
    P += [T_([(0, .985, .330), (0, .985, .200), (0, .925, .020), (0, .915, -.200), (0, .945, -.400), (0, .905, -.560)], [.070, .078, .052, .044, .050, .044], .06)]     # (the hump of the withers, the back's line)
    P += [E((0, .850, .390), (.165, .215, .190), .08, rot_x(-.25)), T_([(0, .890, .370), (.008, .940, .450), (.020, .985, .530)], [.190, .160, .108], .07), T_([(0, 1.040, .310), (.008, 1.080, .400), (.022, 1.085, .490)], [.062, .066, .040], .07)]   # (the neck; the crest)
    P += [E((0, .555, .360), (.105, .120, .140), .06), E((.012, .740, .500), (.040, .230, .135), .05, rot_x(-.22)), T_([(.026, .870, .640), (.020, .760, .640), (.012, .640, .595), (.004, .530, .520), (0, .475, .400), (0, .470, .300)], [.020, .026, .030, .034, .036, .030], .045, achata=((1, 0, 0), .62), n=60)]   # (the brisket; the dewlap)
    P += [T_([(0, .515, .250), (0, .500, .050), (0, .520, -.200)], [.060, .064, .055], .06), E((0, .500, -.215), (.030, .036, .070), .03)]
    for s in S2:
        P += [E((.120 * s, .770, .330), (.078, .215, .135), .045, rot_x(.22)), T_([(.105 * s, .980, .270), (.150 * s, .850, .315), (.168 * s, .700, .400)], [.018, .026, .030], .045), E((.140 * s, .640, .290), (.062, .105, .105), .035)]   # (the blade, its spine, the arm's muscle)
        P += [E((.112 * s, .885, -.330), (.050, .040, .060), .065), T_([(.055 * s, .905, -.555), (.092 * s, .892, -.440), (.120 * s, .868, -.335)], [.024, .022, .028], .065)]    # (the bones of the hip)
    # the legs: near fore thrown forward, far fore bearing and drawn back; the hind ones the other way about
    for s, ze, zk, yk, zf, zc in ((1, .330, .430, .330, .455, .480), (-1, .290, .275, .330, .190, .180)):
        P += [T_([(.130 * s, .600, ze), (.124 * s, .470, (ze + zk) / 2), (.116 * s, yk + .030, zk - .003)], [.084, .062, .043], .035), T_([(.136 * s, .610, ze - .085), (.128 * s, .500, ze - .030), (.118 * s, yk + .040, zk - .032)], [.040, .028, .016], .025)]
        P += [E((.115 * s, yk, zk + .006), (.044, .050, .045), .018), T_([(.114 * s, yk - .030, zk), (.113 * s, .200, (zk + zf) / 2 + .002), (.113 * s, .120, zf)], [.034, .0275, .032], .018), T_([(.114 * s, yk - .030, zk - .030), (.113 * s, .215, (zk + zf) / 2 - .028), (.113 * s, .125, zf - .026)], [.016, .0125, .018], .010)]
        P += [E((.113 * s, .112, zf), (.036, .034, .038), .014)] + _casco((.113 * s, 0, zc + .006), .10 * s, 1.30)
    for s, zs, zh, zf, zc in ((1, -.330, -.660, -.640, -.615), (-1, -.250, -.520, -.440, -.405)):
        P += [E((.110 * s, .690, zs - .110), (.092, .215, .165), .045, rot_x(-.20)), E((.128 * s, .600, zs + .010), (.062, .100, .078), .035, rot_x(-.4)), T_([(.095 * s, .860, zs - .230), (.112 * s, .690, zs - .265), (.118 * s, .540, (zs + zh) / 2 - .080)], [.040, .048, .030], .035)]   # (thigh, stifle, the ham)
        P += [T_([(.126 * s, .560, zs - .030), (.122 * s, .455, (zs + zh) / 2 + .020), (.118 * s, .365, zh + .040)], [.074, .054, .038], .030), T_([(.118 * s, .520, (zs + zh) / 2 - .080), (.118 * s, .420, zh + .005), (.117 * s, .365, zh - .012)], [.024, .017, .020], .018)]
        P += [E((.117 * s, .350, zh + .012), (.036, .050, .048), .014), E((.117 * s, .372, zh - .018), (.020, .026, .020), .012), T_([(.116 * s, .320, zh + .014), (.115 * s, .220, (zh + zf) / 2 + .008), (.115 * s, .120, zf)], [.038, .030, .033], .016), T_([(.116 * s, .330, zh - .018), (.115 * s, .220, (zh + zf) / 2 - .026), (.115 * s, .130, zf - .026)], [.016, .012, .018], .010)]
        P += [E((.115 * s, .112, zf), (.036, .034, .038), .014)] + _casco((.115 * s, 0, zc), .10 * s, 1.26)
    P += [T_([(0, .900, -.560), (0, .915, -.625), (.018, .850, -.690), (.045, .720, -.715), (.088, .600, -.690), (.132, .520, -.625), (.165, .500, -.560)], [.036, .032, .025, .020, .018, .017, .020], .022, n=90), T_([(.150, .515, -.585), (.176, .478, -.520), (.186, .470, -.440), (.182, .490, -.370)], [.018, .030, .027, .004], .012, n=50)]   # (the tail, down and round upon the flank)
    return P


CORTE = (v3(.020, .985, .530), rot_y(.30) @ rot_x(.80) @ v3(0, .55, .835))    # (where the head's finer clay takes over: a point, the way out)


def alisa(m, r, k):
    """The clay under a wet thumb: its points drawn to their neighbours' middle, r metres wide, k(V) of the way (the beading of the limbs' chains goes)."""
    import scipy.sparse as sp
    T = m.tri(); n = len(m.V); a = np.concatenate([T[:, 0], T[:, 1], T[:, 2]]); b = np.concatenate([T[:, 1], T[:, 2], T[:, 0]]); G = sp.coo_matrix((np.ones(2 * len(a), np.float32), (np.r_[a, b], np.r_[b, a])), (n, n)).tocsr(); G.data[:] = 1; gr = np.maximum(np.asarray(G.sum(1)), 1); V = m.V.astype(float); w = np.clip(k(V), 0, 1)[:, None]; L = np.linalg.norm(V[a] - V[b], axis=1).mean(); N = m.normais(); it = max(1, int(2.0 * (r / L) ** 2)); V0 = V.copy()
    for _ in range(it): V = V + ((G @ V) / gr - V) * .5 * w
    return f.Malha(V + N * w * float((((V0 - V) * N).sum(1) * w[:, 0]).sum() / max(float(w.sum()), 1e-6)), m.F, m.A, m.uv)      # (and what the thumb took from its girth given back)


def _pele(m):
    """What lies under the skin, on the body's clay and on the neck's: ribs, the fold of the flank, the wrinkles that run round the neck, veins."""
    V = m.V; N = m.normais(); x, y, z = V.T; lado = f.passo(.30, .75, np.abs(N[:, 0])); d = np.zeros(len(V))
    q = (z + .34 * (y - .72)) / .072; d += (np.abs(np.cos(q * PI)) ** 1.4 - .45) * .0050 * np.exp(-(((y - .72) / .15) ** 4 + ((z + .01) / .20) ** 4)) * lado
    li = lambda pts: np.interp(y, [p_[0] for p_ in pts], [p_[1] for p_ in pts])
    for k in range(3): d -= .0060 * np.exp(-((z - li([(.52, -.085), (.62, -.140), (.80, -.205)]) - k * .036) / .010) ** 2) * f.passo(.52, .58, y) * f.passo(.80, .72, y) * lado
    n = z * .80 + y * .55 - .012 * np.sin(y * 31 + x * 9); j = f.passo(.34, .46, z) * f.passo(1.06, .94, y) * f.passo(.50, .60, y) * f.passo(.66, .60, z) * lado
    d += (np.abs(np.sin(n * PI / .064)) ** .7 - .6) * .0044 * j
    d -= .0065 * np.exp(-((z - li([(.55, .185), (.72, .175), (.95, .235)])) / .014) ** 2) * on(y, .56, .96) * lado
    for a_, w_ in ((0, .0045), (.034, .0034)): d += w_ * np.exp(-((y - .590 - a_ - .030 * np.sin(z * 15 + 40 * a_)) / .0062) ** 2) * f.passo(-.24, -.12, z) * f.passo(.20, .10, z) * lado
    d += .0040 * np.exp(-((z - li([(.40, .34), (.52, .33), (.66, .37)]) - .012 * np.sin(y * 38)) / .0065) ** 2) * on(y, .42, .66) * (x > 0) * lado * (z > .2)
    # (the hair of the crest: long tufts combed back, cut fine)
    c = f.passo(.955, 1.03, y) * f.passo(.10, .22, z) * f.passo(.64, .56, z); fi = x * 95 + 1.6 * np.sin(z * 26) + 1.2 * np.sin(z * 11 + x * 30); d += (np.abs(np.sin(fi)) ** .8 - .5) * .0052 * c
    return m.desloca(d)


def _chifres():
    """The horns: out, forward and up, a lyre; ringed at the root. In the head's frame. → (high, light) of the left one."""
    C = f.suave([(.100, .008, .018), (.165, .040, .004), (.232, .098, .010), (.262, .180, .030), (.250, .262, .040), (.226, .322, .030)], 120); e = np.interp(np.linspace(0, 1, 120), [0, .12, .45, .8, .96, 1], [1.0, 1.0, .80, .42, .14, .05]); R = .0335
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); el = e.copy()
    def rel(U, V, *a): s = np.broadcast_to(np.asarray(V, float), np.shape(U)); return 0.0
    for k in range(5): e = e + .055 * np.exp(-((d - .030 - .017 * k) / .0050) ** 2) * (1 - k * .13)
    hi = f.varre(f.redonda(48), C, escala=np.stack([e * R, e * R], 1)); q = np.r_[0, 14, 30, 48, 66, 84, 102, 119]; lo = f.varre(f.redonda(9, 1.04), C[q], escala=np.stack([el[q] * R] * 2, 1)); return hi, solto(lo, 80)


def _touro(h=.0050):
    P = _corpo(); H = _cabeca(); p, n = CORTE; cb = u(f.Movido(H, CAB), .045); cx = ((-.6, -.2, -1.), (.6, 1.6, 1.2))
    co = _pele(alisa(f.barro(P + [cb, f.corta(f.Plane(p + n * .004, n, cx), 0.)], h, it=4, pad=.03), .0125, lambda V: f.passo(.10, .15, V[:, 1]) * f.passo(.004, .03, (p - V) @ n))); q = [k for k in P if k.bbox()[1][2] > .40]; ca = _pele(f.barro(q + [cb, f.corta(f.Plane(p - n * .004, -n, cx), 0.)], h * .5, it=3, pad=.02)); cc = f.junta(*_cachos(H)); O = []
    for s in S2:  # (an ear: a leaf laid out sideways under the horn, a little back and down, its hollow to the front)
        R = rot_z(-.32 * s) @ rot_y(.38 * s); b = v3(.092 * s, -.030, -.006); at = lambda q: tuple(b + R @ (np.asarray(q, float) * [s, 1, 1]))
        O.append(f.barro([T_([at((-.010, 0, 0)), at((.040, .002, 0)), at((.095, -.002, .004)), at((.150, -.012, .012))], [.022, .033, .031, .004], 60, achata=(tuple(R @ v3(0, 0, 1)), .50)), tira(f.Tubo([at((.018, .002, .016)), at((.060, .002, .017)), at((.110, -.003, .016)), at((.135, -.008, .014))], [.010, .022, .017, .003], 60, achata=(tuple(R @ v3(0, 0, 1)), .55)), .004)], h * .5, it=2))
    return co, ca, cc, O


# ------------------------------ what the hall repeats ------------------------------
def desenho(w, h, ppm, fn, rep=True):
    """A drawing of w × h metres as a mask (its first row the top), for le_img: fn(canvas, paint), metres, y up."""
    F = rv.Folha(w, h, ppm, 1, em_x=rep); return F.mascara(fn)


def relevo_de(M, ppm, r, rep=True):
    """A mask's height 0..1, its shoulders round, r metres wide."""
    m = np.pad(M, ((0, 0), (M.shape[1] // 2,) * 2), mode='wrap') if rep else M; d = nd.distance_transform_edt(m > .5) / ppm; d = nd.gaussian_filter(d, .7); q = M.shape[1] // 2; return f.domo(d[:, q:q + M.shape[1]] if rep else d, r).astype(np.float32)


def corrida(u, h, ppm=2400, w=None, volta=1.55):
    """One repeat (u × h metres) of the running spiral, an eye in its middle. → (height, where the line is, the eye's disc)."""
    M = desenho(u, h, ppm, lambda c, p: mo.espirais(c, p, u, 0, h, 1, w, volta)); O = desenho(u, h, ppm, lambda c, p: mo.disco(c, p, u / 2, h / 2, h * .115)); return relevo_de(np.maximum(M, O), ppm, (w or h * .094) * .42), M * (1 - O), O


def rosa(n=8, camadas=2): return f.roseta(384, 384, n, camadas)


# ------------------------------ the bull on its block ------------------------------
def _pedestal(h):
    """The block, .90 × 1.80: a step, a field of great running spirals sunk in the stone, a row of round beam-ends under the slab. The spirals go
    round it without an end, so its corners are turned, never mirrored. → [(name, high, light, where, weight)]."""
    q = .45; y0, y1 = .115, .415; b0, b1 = .452, .518
    pr = [('p', 0, 0), ('p', 0, .058), ('p', -.004, .062), ('p', -.012, .062), ('c', -.030, .082, .22, 2), ('p', -.030, .098), ('p', -.034, .101), ('p', -.034, .429), ('p', -.028, .432), ('r', -.028, .446, .5, 2), ('p', -.010, .449), ('p', -.010, .521), ('p', -.004, .524), ('p', 0, .528), ('p', 0, h - .008), ('p', -.008, h)]
    ES_, LI, OL = corrida(q, y1 - y0, 1800, .026, 1.75); RO = rosa(12, 2)
    def rel(x, L, y, r):
        k = on(y, y0 - .012, y1 + .012); H = le_img(ES_, x, y - y0, q, y1 - y0) * on(y, y0, y1); li = le_img(LI, x, y - y0, q, y1 - y0) * on(y, y0, y1); X = (x + q / 2) % q - q / 2 if L > .5 else x; cx = (x / q - math.floor(0)) % 1.0 * q - q / 2; R_ = .043; ro = le_img(RO, cx + R_, y - (y0 + y1) / 2 + R_, 2 * R_, 2 * R_, False) * (np.hypot(cx, y - (y0 + y1) / 2) < R_)
        d = np.where(k, -.0145 * f.passo(0, .006, np.minimum(y - y0 + .012, y1 + .012 - y)) + H * .0155, 0) + ro * .0110; fu = k * (H < .10)
        for a in (.0,): e = np.abs((x / .075) % 1 - .5) * .075; rr = np.hypot(e, y - (b0 + b1) / 2)
        kb = on(y, .449, .521); di = f.domo(np.maximum(.0310 - rr, 0), .008); d = d + kb * (di * .034 - .030 - .0042 * np.exp(-((rr - .0185) / .0022) ** 2)); return d, dict(linha=np.maximum(li, 0) * (ro < .02), ouro=f.passo(.03, .12, ro), fundo=fu.astype(float), viga=kb * f.passo(.0312, .0302, rr), miolo=kb * f.passo(.0180, .0172, rr), sombra=kb * f.passo(.0302, .0312, rr))
    k = dict(h=.0024, passo_=.0022, tol=.012); me = volta(q, q, pr, (0,), rel, retas={(0, 0), (0, 1)}, **k); ca = volta(q, q, pr, (3, 0), rel, retas={(3, 0), (0, 1)}, **k)
    T = lambda x, z, a_=0.0: mat(rot_y(a_), (x, 0, z)); w = .45; tp = f.placa(.884, 1.784, 150, 300).r(rot_x(-PI / 2)).t(0, h, 0); tl = f.placa(.884, 1.784, 2, 2).r(rot_x(-PI / 2)).t(0, h, 0)
    return [('ped-meio', *me, [T(s_ * (w - q / 2), z, s_ * PI / 2) for s_ in S2 for z in (-.225, .225)], 1.0), ('ped-canto', *ca, [T(w - q / 2, .90 - q / 2), T(w - q / 2, -.90 + q / 2, PI / 2), T(-w + q / 2, -.90 + q / 2, PI), T(-w + q / 2, .90 - q / 2, -PI / 2)], 1.0), ('ped-topo', tp, tl, None, .30)]


BRUTO = 'RASO' in os.environ                             # (a quick bake to look at)
def _estatua(tam):
    co, ca, cc, O = _touro(.0075 if BRUTO else .0052); J = f.junta(co, ca, cc.move(CAB), *[o.move(CAB) for o in O]).t(0, HP - .004, 0); cz = CAB[:3, 3] + [0, HP, 0]; ol = lambda V: np.linalg.norm(V - cz - CAB[:3, :3] @ v3(0, -.02, .20), axis=1)
    lv = f.leve_de(J, 10600, .0062, angulo=64, peso=lambda V: np.where(ol(V) < .27, .24, np.where(V[:, 1] < HP + .13, .35, np.where(V[:, 1] < HP + .45, .55, 1.0))))
    i = f.ilhas(lv.uv, lv.tri()); c = np.stack([np.bincount(i, lv.V[:, j]) for j in range(3)], 1) / np.maximum(np.bincount(i), 1)[:, None]; lv.uv = lv.uv * np.where(ol(c) < .24, 1.55, 1.0)[i][:, None]     # (the face, where the eye rests: its picture finer)
    M = mat(t=(0, HP - .004, 0)) @ CAB; p = [Peca('touro', J, lv, id=1, gaiola=.020)]; hi, lo = _chifres(); p.append(Peca('chifre', hi.move(M), lo.move(M), [I4, M @ ES @ np.linalg.inv(M)], id=3, gaiola=.010, peso=1.1))
    # the gold on its brow: a rosette of two rows of petals, domed, its button high
    H = _cabeca(); P0 = [q for q in H if q.op == 'u']; c0 = f.na_pele(P0, [(0, .10, .128)])[0]; e = 1e-3; g = f.nrm(np.array([f.campo(P0, (c0 + v)[None])[0] - f.campo(P0, (c0 - v)[None])[0] for v in np.eye(3) * e])); lx = f.nrm(np.cross([0, 1., 0], g)); R = np.stack([lx, np.cross(g, lx), g], 1); RO = rosa(12, 2); r = .046
    def ros(U, V, an, y): x_, z_ = (r - V) * np.sin(an), (r - V) * np.cos(an); return le_img(RO, x_ + r, z_ + r, 2 * r, 2 * r, False) * .0075 * (V < r)
    al = f.placa(2 * r, 2 * r, 150, 150, lambda x, y: np.where(np.hypot(x, y) < r * .985, .0050 + le_img(RO, x + r, y + r, 2 * r, 2 * r, False) * .0095 - 1.6 * (x * x + y * y), -.012)); an = np.arange(20) * TAU / 20; V = np.concatenate([[[0, 0, .0125]], np.stack([.6 * r * np.cos(an), .6 * r * np.sin(an), 0 * an + .0105], 1), np.stack([.97 * r * np.cos(an), .97 * r * np.sin(an), 0 * an + .0040], 1), np.stack([.99 * r * np.cos(an), .99 * r * np.sin(an), 0 * an - .012], 1)]); T = []
    for k in range(20): n = (k + 1) % 20; T.append((0, 1 + k, 1 + n)); [T.extend([(a + k, a + 20 + k, a + 20 + n), (a + k, a + 20 + n, a + n)]) for a in (1, 21)]
    MR = M @ mat(R, c0); p.append(Peca('rosa', al.move(MR), solto(f.Malha(V, np.array(T)), 70).move(MR), id=4, gaiola=.010, peso=1.6))
    # the slab it stands on, cut as rock
    pl = f.caixa_alta(.58, .045, 1.46, .012, .006, lambda c, a, b: .0035 * t.ruido(np.stack([a, b, 0 * a + ord(c)], -1).astype(np.float32), .06, 3, 3)).t(0, HP + .006, -.06); p.append(Peca('laje', pl, f.caixa(.58, .045, 1.46, .008, faces='xXYzZ').t(0, HP + .006, -.06), id=5, gaiola=.012, peso=.6))
    for n, a_, l_, M_, pe_ in _pedestal(HP):
        q = Peca(n, a_, l_, M_, id=2, gaiola=.026, peso=pe_ * .92); p.append(q)
        if getattr(l_, 'longe', None) is not None: q.de_longe(l_.longe)
    dens = f.empacota(p, tam, 6); print('  touro: densidade %.0f pontos/m, %d tri' % (dens, tri_(p)), {q.nome: len(q.leve.tri()) * len(q.vezes) for q in p}, 'topo %.2f' % max(J.V[:, 1].max(), hi.V[:, 1].max()), flush=True); return p, f.grava(p, tam, ('linha', 'ouro', 'fundo', 'viga', 'miolo', 'sombra'), ao_longe=.6, ao_perto=.04), dens


def manchas(P, N):
    """The dapples let into the hide: soft shapes of four lobes and of three, laid by hand on each flank. P in the beast's own metres → metres inside their edge (< 0 out)."""
    d = np.full(P.shape[:-1], -1., np.float32); L = ((.27, .80, .062, 4, .2), (.13, .90, .044, 3, 1.4), (.02, .76, .064, 4, .9), (-.10, .87, .040, 3, .1), (-.17, .69, .052, 4, .4), (-.38, .83, .066, 4, 1.1), (-.50, .69, .048, 3, .3), (-.30, .66, .034, 3, .9), (-.56, .86, .034, 3, 0.), (.33, .96, .038, 3, .5), (.44, .83, .038, 4, .3))
    for i, (z, y, r, n, a) in enumerate(L):
        for s in S2:
            dz, dy = P[..., 2] - z - .035 * (s < 0) * (1 if i % 2 else -1), P[..., 1] - y + .020 * (s < 0) * (1 if i % 3 else -1); w = np.arctan2(dy, dz) + a * (1 if s > 0 else 2.2); R_ = r * (.80 + .22 * np.abs(np.cos(w * n / 2)) ** .8); d = np.maximum(d, np.where(P[..., 0] * s > .02, R_ - np.hypot(dz, dy), -1))
    return d


@feito
def touro(tam=2048):
    p, m, dens = assado('touro', lambda: _estatua(1024 if BRUTO else tam)); T = t.Tela(m, dens); I, B, L = T.id(1), T.id(2), T.id(5); P = T.P - np.float32([0, HP - .004, 0]); um = np.ones_like(T.P)
    # the block: gypsum of the quarries, honey in its veins; the sunk field blue, the beam-ends red with a pale heart
    T.poe(t.marmore(T, COR['gesso'], '#b99f7c', .55, .34, .34, .35, fino=.07)); vs = np.maximum(T['fundo'], 0) * B; li, vi, mi, so, ou = T['linha'] * B, T['viga'] * B, T['miolo'] * B, T['sombra'] * B, T['ouro'] * B
    T.poe(t.tinta_terra(T, COR['azul'], .62, .16, COR['gesso']), T.sob(vs, li, ou)); T.poe(t.tinta_terra(T, COR['preto'], .66, .10, COR['gesso']), so); T.poe(t.tinta_terra(T, COR['vermelho'], .58, .16, COR['gesso']), T.sob(vi, mi)); T.poe(t.tinta_terra(T, COR['creme'], .60, .10, COR['gesso']), mi); y = T.P[..., 1]
    T.poe(t.tinta_terra(T, COR['vermelho'], .60, .18, COR['gesso']), B * np.maximum(f.passo(.0970, .0980, y) * f.passo(.1040, .1030, y), f.passo(.4300, .4312, y) * f.passo(.4490, .4478, y)) * f.passo(HP - .1, HP - .12, y))
    # the beast: a dark green stone, waxed; pale where hands have passed, its veins faint, the hollows deep
    n = t.ruido(T.P, .24, 8, 4); g = t.ruido(T.P, .010, 5, 3); v = t.veio(T.P, .34, 3, .05); ba = t.mist(t.lin('#2a322c'), t.lin('#56635a'), .22 + .62 * n); ba = ba * (.84 + .36 * f.passo(.60, .85, g))[..., None]; ba = t.mist(ba, t.lin('#8f9c8a') * um, .42 * v); bi = np.maximum(I, L)
    T.poe((ba, .30 + .10 * n + .30 * f.passo(.40, .85, T.fundo), 0.0, 0.0), bi); T.cor = T.cor * (1 + .75 * (bi * T.aresta)[..., None]); T.poe((t.lin('#4b4238') * (.7 + .5 * n)[..., None], .70, 0.0, 0.0), L)
    # (the dapples: the hide's paler patches, the same stone left without its wax, a fine line cut round each)
    d = manchas(P, T.NO); so_ = I * f.passo(.10, .22, np.abs(T.NO[..., 0])); k = f.passo(-.0006, .0010, d) * so_; T.poe((t.mist(T.cor, t.lin('#a9ab95') * (.70 + .5 * t.ruido(T.P, .03, 21, 3))[..., None], .50), .52, 0.0, -.0003), k); T.cor = T.cor * (1 - .40 * (so_ * np.exp(-((d + .0016) / .0013) ** 2))[..., None])
    # (the hooves: horn, darker and polished; the muzzle damp and dark; the curls and the crest dusty in their furrows)
    T.cor = T.cor * (1 - .40 * (I * f.passo(.075, .055, P[..., 1]))[..., None]); q = (P - np.float32(CAB[:3, 3])) @ np.float32(np.linalg.inv(CAB[:3, :3]).T); mz = I * f.passo(.355, .385, q[..., 2]) * f.passo(.09, .07, np.abs(q[..., 0])); T.cor = T.cor * (1 - .35 * mz[..., None]); T.rug = T.rug - .10 * mz if hasattr(T, 'rug') else 0
    T.suja('#241c14', .80, .14, np.maximum(B, I)); T.gasta(.35, 1.10)
    # the eyes set in: pale stone, a red iris, a black pupil, a spark of gold round them
    cx, cy, cz, r = OLHO; a = np.abs(q[..., 0]); dz = np.stack([a - cx, q[..., 1] - cy, q[..., 2] - cz], -1); rr = np.linalg.norm(dz, axis=-1); oi = f.passo(r + .0022, r + .0012, rr) * I * (a > cx - .004); e_ = np.hypot(dz[..., 1] - .0005, dz[..., 2] - .0045)
    T.poe((t.lin('#dccfb0') * um, .20, 0.0, 0.0), oi); T.poe((t.lin('#7a2c18') * (.6 + .6 * f.passo(.003, .011, e_))[..., None], .12, 0.0, 0.0), oi * f.passo(.0128, .0118, e_)); T.poe((t.lin('#0b0705') * um, .10, 0.0, 0.0), oi * np.maximum(f.passo(.0066, .0056, e_), f.passo(.0011, .0004, np.abs(e_ - .0126))))
    T.poe(t.ouro(T, rug=.26, falha=.02), np.maximum(ou, T.id(3, 4))); T.cor = T.cor * (1 - .45 * (T.id(4) * f.passo(.35, .85, T.fundo))[..., None])
    guarda('touro', dict(touro=dict(t=T.fim(ao=.95))), {'estatua': dict(lods=f.lods(p), anc=None)})


# ------------------------------ the fires ------------------------------
def chama(c, p, x, h, w, parte=0):
    """A tongue of the first cities' flame band: broad at its root, bent over, its tip hooked back. parte 1 the line drawn inside it."""
    P = f.suave([(x - .10 * w, 0), (x - .34 * w, .30 * h), (x + .10 * w, .62 * h), (x + .30 * w, .84 * h), (x + .06 * w, .97 * h), (x - .16 * w, .86 * h)], 60)
    if parte == 0: c.drawPath(mo.fita(P, lambda q: w * (.98 * (1 - q) ** .62 * (1 - .22 * math.sin(q * PI)) + .07), (1, 1)), p)
    else: c.drawPath(mo.fita(P[2:40], lambda q: w * (.26 * (1 - q) ** .8 + .03), (1, 1)), p)


def folha_hera(c, p, x, y, L, g=0.0, parte=0):
    """An ivy leaf, a heart on its point: L long from the notch to the tip. parte 1 its veins."""
    c.save(); c.translate(float(x), float(y)); c.rotate(math.degrees(g)); R = lambda s: np.vstack([mo.bez((0, 0), (s * .16 * L, .20 * L), (s * .60 * L, .16 * L), (s * .50 * L, -.22 * L), 16), mo.bez((s * .50 * L, -.22 * L), (s * .42 * L, -.56 * L), (s * .10 * L, -.72 * L), (0, -1.0 * L), 16)])
    if parte == 0: c.drawPath(mo.via(np.vstack([R(1), R(-1)[::-1]]), True), p)
    else: [c.drawPath(mo.fita(P, [.05 * L, .012 * L], (1, 1)), p) for P in ([(0, .02 * L), (0, -.92 * L)], [(0, -.08 * L), (.24 * L, -.10 * L), (.40 * L, -.02 * L)], [(0, -.08 * L), (-.24 * L, -.10 * L), (-.40 * L, -.02 * L)], [(0, -.16 * L), (.20 * L, -.34 * L), (.34 * L, -.36 * L)], [(0, -.16 * L), (-.20 * L, -.34 * L), (-.34 * L, -.36 * L)])]
    c.restore()


def _lar():
    """The hearth: a low ring of plaster in twelve like parts, spirals running round its top, tongues of flame up its side; the bed of ash, a few burnt logs."""
    p = []; add = lambda n, a, l, v=None, **k: p.append(Peca(n, a, l, v, modelo='lar', **{'id': 1, 'gaiola': .010, **k})); N = 12; arc = TAU / N
    P, C = f.perfil(('p', 1.165, 0), ('p', 1.165, .020), ('c', 1.140, .034, .2, 2), ('p', 1.140, .158), ('c', 1.176, .180, .22, 3), ('p', 1.183, .182), ('r', 1.180, .214, .32, 3), ('p', 1.172, .218), ('p', .850, .218), ('r', .800, .188, .28, 3), ('p', .785, .110), h=.0022)
    r0, r1 = .895, 1.135; u_ = arc / 2; SP, LI, OL = corrida(u_, r1 - r0, 3000, .021, 1.70); CH = [desenho(arc / 3, .112, 4200, lambda c, q, k=k: [chama(c, q, arc / 6 * (j + .5), .102, .066, k) for j in range(-1, 8)] + ([mo.ret(c, q, -.1, 0, .4, .015)] if k == 0 else [])) for k in (0, 1)]; CR = relevo_de(CH[0], 4200, .012)
    RP = np.interp(np.arange(len(P)), np.arange(len(P)), P[:, 0]); VP = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    def rel(U, V, an, y):
        r = np.interp(V, VP, RP); topo = (y > .2165) & on(r, .851, 1.1715); k = topo & on(r, r0, r1); H = le_img(SP, an, r - r0, u_, r1 - r0) * k; li = le_img(LI, an, r - r0, u_, r1 - r0) * k; ol = le_img(OL, an, r - r0, u_, r1 - r0) * k; campo = topo & on(r, r0 - .012, r1 + .012); fio = topo & (on(r, r0 - .021, r0 - .012) | on(r, r1 + .012, r1 + .021))
        lad = on(y, .040, .152) & (r > 1.0); c0 = le_img(CH[0], an, y - .040, arc / 3, .112) * lad; c1 = le_img(CH[1], an, y - .040, arc / 3, .112) * lad; d = -.0045 * campo + H * .0060 + le_img(CR, an, y - .040, arc / 3, .112) * lad * .0042 + fio * .0010
        return d, dict(campo=campo.astype(float), linha=np.maximum(li - ol, 0), olho=ol, fio=fio.astype(float), chama=c0, miolo=c1, lado=lad.astype(float))
    add('anel', f.torno(P, 300, rel, arco=(0, arc)), f.torno_leve(C, 6, arco=(0, arc)), f.giros(N), peso=1.15)
    # the ash: a low mound, its crust broken; lumps of charcoal and four logs burnt through the middle
    Q = f.reparte(f.suave([(.800, .118), (.66, .124), (.46, .146), (.24, .176), (.08, .186), (.002, .188)], 60), 260); xy = lambda U, V, an, y: None
    def cin(U, V, an, y): r = np.interp(V, np.linspace(0, .802, 260), Q[:, 0]); X = np.stack([r * np.sin(an), r * np.cos(an), 0 * r], -1).astype(np.float32); n = t.ruido(X, .16, 3, 4); g = t.ruido(X, .022, 7, 3); return (n - .5) * .030 * f.passo(.80, .70, r) + (g - .5) * .009
    add('cinza', f.torno(Q, 620, cin), f.torno_leve(Q[np.r_[0, 60, 130, 200, 259]], 24, quina=80), id=2, gaiola=.030, peso=.55)
    rs = np.random.default_rng(4); cs = carvoes_(4); vz = [[] for _ in cs]
    for k in range(44): r = .04 + .34 * rs.random() ** 1.3; g = rs.random() * TAU; vz[k % 4].append(mat(rot_y(rs.random() * TAU) @ rot_x((rs.random() - .5) * 1.2), (r * math.sin(g), .182 - .085 * r + .004, r * math.cos(g)), 1.4 + 1.1 * rs.random()))
    for k, (a, l) in enumerate(cs): add('carvao%d' % k, a, l, vz[k], id=3, gaiola=.004, peso=.7)
    C_ = np.stack([np.linspace(-.26, .26, 120), .012 * np.sin(np.linspace(0, 2.4, 120)), 0 * np.linspace(0, 1, 120)], 1); e = 1 - .45 * f.passo(.62, 1.0, np.linspace(0, 1, 120)); sulco = lambda U, V: -.0040 * np.abs(np.sin(V * 60 + 2.2 * np.sin(U * 30))) ** .6 - .0050 * np.abs(np.sin(U * 46 + 1.4 * np.sin(V * 50 + U * 9))) ** 12
    lh = f.varre(f.redonda(64, .038), C_, escala=np.stack([e, e], 1), relevo=sulco); q = [0, 40, 80, 119]; ll = solto(f.varre(f.redonda(8, .038), C_[q], escala=np.stack([e[q]] * 2, 1)), 60)
    add('lenha', lh, ll, [mat(rot_y(a) @ rot_z(i), (.17 * math.cos(-a) * s_, h, .17 * math.sin(-a) * s_)) for a, i, h, s_ in ((.35, -.30, .245, -1), (1.65, -.34, .240, -1), (2.75, -.26, .262, -1), (4.25, -.30, .270, -1))], id=4, gaiola=.012, peso=.7)
    return p


def carvoes_(n):
    from grego import carvoes
    return carvoes(n, .0016)


def _braseiro():
    """The cauldron on its three feet: hammered bronze, a band of running spirals at its shoulder, a bull's head where each leg takes the bowl, cloven hoofs below."""
    p = []; tres = f.giros(3); add = lambda n, a, l, v=None, **k: p.append(Peca(n, a, l, v, modelo='braseiro', **{'id': 11, 'gaiola': .010, **k}))
    P, C = f.perfil(('p', .002, .690), ('r', .150, .722, .16, 3), ('r', .286, .860, .16, 4), ('r', .300, .948, .10, 3), ('c', .282, .984, .16, 2), ('p', .282, 1.000), ('c', .318, 1.030, .2, 3), ('p', .330, 1.034), ('r', .330, 1.054, .5, 3), ('p', .296, 1.056), ('c', .262, 1.000, .1, 3), ('p', .252, .985), ('p', .002, 1.000), h=.0016)
    n = 14; u_ = TAU / n; SP, LI, OL = corrida(u_, .30, 1500, .030, 1.7); VP = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); PE = f.palmeta(256, 256) if False else None; CO = f.contas(512, 256)
    def rel(U, V, an, y):
        r = np.interp(V, VP, P[:, 0]); s1 = VP[np.argmax(P[:, 1] > .9835)]; fora = V < s1; k = fora & on(y, .868, .946); H = le_img(SP, an, fx(y, .868, .946) * .30, u_, .30) * k; fi = fora * (f.passo(.0045, .0030, np.abs(y - .861)) + f.passo(.0045, .0030, np.abs(y - .953)))
        q = np.abs((an * 18 / TAU) % 1 - .5) * 2; w = fx(y, .705, .850); pe = np.sqrt(np.clip(1 - (q / np.maximum(.94 * np.sqrt(np.clip(1 - w ** 3, 0, 1)), .02)) ** 2, 0, 1)) * fora * on(y, .700, .850); d = H * .0062 - .0016 * k + fi * .0036 + pe * .0052 + pe * .0024 * np.exp(-(q / .07) ** 2)
        be = (V > s1) & on(y, 1.0345, 1.0535) & (r > .325); hb = le_img(CO, an * 60 / TAU, fx(y, 1.0345, 1.0535), 1.0, 1.0) * be; d = d + hb * .0040 + .0014 * (t.ruido(np.stack([np.sin(an) * r, y + 0 * r, np.cos(an) * r], -1).astype(np.float32), .030, 9, 2) - .5) * fora
        return d, dict(ouro=np.maximum.reduce([f.passo(.12, .4, H), f.passo(.3, .7, fi), be * 1.0]), brasa=(r < .2525) * (V > s1) * 1.0)
    add('bacia', f.torno(P, 640, rel, arco=(0, PI)), f.torno_leve(C, 14, arco=(0, PI), quina=50), f.giros(2), id=10, gaiola=.014, peso=1.15)
    # a leg: a strap of three ridges that comes down in a bow and ends in a hoof
    L = f.suave([(0, .930, .296), (0, .800, .322), (0, .640, .304), (0, .450, .272), (0, .270, .276), (0, .150, .284), (0, .072, .280)], 260); e = np.interp(np.linspace(0, 1, 260), [0, .2, .6, .86, 1], [1.10, 1.05, .74, .60, .52]); sec = np.array([(math.copysign(abs(math.cos(a)) ** .5, math.cos(a)) * .0300, math.copysign(abs(math.sin(a)) ** .7, math.sin(a)) * .0110) for a in np.arange(72) * TAU / 72])
    def cana(U, V): q = np.interp(V, np.linspace(0, V.max(), 72), sec[:, 0]); fr = np.interp(V, np.linspace(0, V.max(), 72), sec[:, 1]); return .0050 * (np.exp(-((np.abs(q) - .0205) / .0050) ** 2) + np.exp(-(q / .0055) ** 2)) * (np.abs(fr) > .004)
    hi = f.varre(sec, L, escala=np.stack([e, e ** .5], 1), up=(1, 0, 0), relevo=cana); q = np.r_[0, 28, 58, 92, 130, 170, 215, 259]; lo = f.varre(np.array([(.031, -.013), (.031, .013), (-.031, .013), (-.031, -.013)]), L[q], escala=np.stack([e[q], e[q] ** .5], 1), up=(1, 0, 0)); add('perna', hi, solto(lo, 60), tres)
    ca = f.barro([_kk(q_, .008) for q_ in _casco((0, 0, 0), 0, 1.05)] + [T_([(0, .060, -.012), (0, .100, -.018)], [.030, .021], .010)], .0022, it=2).s(.86).t(0, 0, .286); add('casco', ca, f.leve_de(ca, 184, .0040, angulo=66), tres, gaiola=.008)
    M = mat(rot_x(1.02), (0, .985, .290), .310); cb = f.barro(_cabeca(), .0052, it=2); R_ = rosa(12, 2); add('cabeca', cb.move(M), f.leve_de(cb, 340, .0075, angulo=64).move(M), tres, id=12, gaiola=.010, peso=1.5); h_, l_ = _chifres(); l_ = solto(f.Malha(l_.V, l_.tri()), 80); add('chifre', h_.move(M), l_.move(M), [G @ X for G in tres for X in (I4, M @ ES @ np.linalg.inv(M))], id=13, gaiola=.005, peso=1.2)
    # what ties the feet: a ring, and in it three pairs of scrolls round a small dish
    a = np.linspace(0, TAU, 180, endpoint=False); an_ = np.stack([.262 * np.sin(a), 0 * a + .300, .262 * np.cos(a)], 1); an2 = np.arange(24) * TAU / 24; add('aro', f.varre(f.redonda(20, .0085, .0125), an_, fecha=True, up=(0, 1, 0), relevo=lambda U, V: .0012 * np.sin(U / .0062 + V * 90)), f.fecha_normais(f.varre(f.redonda(5, .0092, .0135), np.stack([.262 * np.sin(an2), 0 * an2 + .300, .262 * np.cos(an2)], 1), fecha=True, up=(0, 1, 0)), 80), id=13, gaiola=.006)
    e_, r_ = f.espiral(.058, 1.7, .20, 110, 1); vo = np.stack([e_[:, 0] - .0, 0 * r_ + .300, e_[:, 1] + .185], 1); w = np.linspace(1, .55, 110); g = np.linspace(0, 109, 12).astype(int); hv = f.varre(f.redonda(16, .0062, .0095), vo, escala=np.stack([w, w], 1), up=(0, 1, 0)); lv = solto(f.varre(f.redonda(4, .0070, .0105), vo[g], escala=np.stack([w[g]] * 2, 1), up=(0, 1, 0)), 80); add('voluta', hv, lv, [G @ mat(rot_y(d)) @ np.diag([sx, 1., 1., 1.]) for G in tres for d, sx in ((.52, 1), (-.52, -1))], id=13, gaiola=.005)
    PD, CD = f.perfil(('p', .002, .282), ('r', .060, .292, .2, 2), ('r', .078, .306, .4, 2), ('p', .066, .310), ('c', .020, .304, .1, 2), ('p', .002, .306), h=.0012); add('prato', f.torno(PD, 240, lambda U, V, an, y: .0030 * np.abs(np.sin(an * 7)) * (y > .303)), f.torno_leve(CD, 14, quina=50), id=13, gaiola=.006); C3 = np.stack([0 * a[:60], 0 * a[:60] + .300, np.linspace(.070, .262, 60)], 1); add('raio', f.varre(f.redonda(12, .0070), C3), solto(f.varre(f.redonda(4, .0080), C3[[0, 59]]), 80), tres, id=13, gaiola=.005)
    # the rings to lift it by, standing on the rim between the heads
    a = np.linspace(-1.05, PI + 1.05, 120); al = np.stack([.047 * np.cos(a), 1.090 + .047 * np.sin(a), 0 * a + .318], 1); g = np.linspace(0, 119, 15).astype(int); add('alca', f.varre(f.redonda(18, .0080), al, relevo=lambda U, V: .0014 * np.sin(U / .0046 + V * 125)), solto(f.varre(f.redonda(5, .0088), al[g]), 80), [mat(rot_y(PI / 3 + TAU * k / 3)) for k in range(3)], id=13, gaiola=.005)
    rs = np.random.default_rng(6); cs = carvoes_(4); vz = [[] for _ in cs]; k = 0
    for ra, n_, y_ in ((.212, 9, .998), (.140, 6, 1.006), (.070, 4, 1.012), (.175, 4, 1.022), (.060, 3, 1.030)):
        for i in range(n_): g = (i + rs.random() * .5 + k * .37) / n_ * TAU; q = ra + .016 * (rs.random() - .5); vz[k % 4].append(mat(rot_y(rs.random() * TAU) @ rot_x((rs.random() - .5) * 1.4), (q * math.sin(g), y_, q * math.cos(g)), 1.35 + .4 * rs.random())); k += 1
    for i, (a_, l_) in enumerate(cs): add('brasa%d' % i, a_, l_, vz[i], id=14, gaiola=.004, peso=.7)
    return p


def _kk(p, k): p.k = max(p.k, k); return p


BICOS = [(.176 * math.sin(a), 1.500, .176 * math.cos(a)) for a in (0, TAU / 3, 2 * TAU / 3)]
def _lampadario():
    """The tall lamp of red stone: a shaft of four lobes that turns as it climbs, a collar of ivy half way, a crown of ivy under the basin, three beaks for the wicks."""
    p = []; add = lambda n, a, l, v=None, **k: p.append(Peca(n, a, l, v, modelo='lampadario', **{'id': 20, 'gaiola': .012, **k}))
    P, C = f.perfil(('p', .002, 0), ('p', .205, 0), ('p', .205, .012), ('r', .202, .040, .4, 3), ('p', .186, .044), ('c', .084, .098, .22, 4), ('p', .084, .102), ('r', .082, .126, .5, 3), ('p', .054, .130), ('p', .050, .560), ('p', .062, .566), ('r', .062, .586, .5, 3), ('p', .056, .590), ('r', .056, .700, .20, 4), ('p', .062, .704), ('r', .062, .724, .5, 3), ('p', .048, .728), ('p', .043, 1.180), ('p', .056, 1.184), ('r', .056, 1.206, .5, 3), ('p', .048, 1.210), ('c', .128, 1.372, .14, 4), ('p', .136, 1.378), ('r', .208, 1.432, .18, 3), ('p', .216, 1.436), ('p', .216, 1.470), ('p', .206, 1.476), ('p', .196, 1.474), ('c', .120, 1.440, .12, 3), h=.0018)
    HE = [desenho(.10, .13, 3600, lambda c, q, k=k: [folha_hera(c, q, x, .112, .098, 0, k) for x in (.05,)], False) for k in (0, 1)]; HR = relevo_de(HE[0], 3600, .016, False); VP = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    def rel(U, V, an, y):
        r = np.interp(V, VP, P[:, 0]); s1 = VP[np.argmax(P[:, 1] >= 1.4755)]; fora = V < s1; d = np.zeros(np.broadcast(an, y).shape); ou = d.copy(); fo = d.copy()
        for a, b in ((.130, .560), (.728, 1.180)): k = fora & on(y, a, b); pt = f.passo(a, a + .03, y) * f.passo(b, b - .03, y); d = d + k * pt * (.0125 * np.abs(np.cos(an * 3 + (y - a) * 5.2)) ** .70 - .0050)
        for a, b, n, vira in ((.592, .702, 6, 0), (1.216, 1.366, 9, 1), (.046, .097, 12, 0)):   # (the leaves: hung round the collar; standing under the basin)
            k = fora & on(y, a, b); v = fx(y, a, b); v = 1 - v if vira else v; x = ((an * n / TAU) % 1) * .10; H = le_img(HR, x, v * .13, .10, .13, False) * k; ve = np.exp(-((x - .05) / .0030) ** 2) * f.passo(.02, .3, H) * k; x2 = ((an * n / TAU + .5) % 1) * .10; H2 = le_img(HR, x2, np.clip(v + .10, 0, 1) * .13, .10, .13, False) * k; d = d + (np.maximum(H * .0125, H2 * .0062) - ve * .0030) * (1 if a > .1 else .7); fo = np.maximum(fo, k * f.passo(.05, .2, np.maximum(H, H2))); 
        for a, b in ((.568, .585), (.706, .723), (1.186, 1.205), (.104, .125)): ou = np.maximum(ou, fora & on(y, a, b))
        k = fora & on(y, 1.4395, 1.4675) & (r > .21); d = d + k * .0040 * np.abs(np.sin(an * 24)) ** .7; q = np.abs(((an * 3 / TAU + .5) % 1) - .5) * TAU / 3 * r; bico = f.passo(.024, .013, q) * ((V >= s1 - .012) & (r > .125)); d = d - bico * .0085; return d, dict(ouro=ou, folha=fo, oleo=(~fora & (r < .165)) * 1.0)
    add('pedra', f.torno(P, 330, rel, arco=(-PI / 3, PI / 3)), f.torno_leve(C, 9, arco=(-PI / 3, PI / 3), quina=46), f.giros(3), peso=1.25)
    # (the oil: a flat round of its own, its picture laid straight — turned on the lathe, the slivers at the pole tear the light)
    a = np.arange(26) * TAU / 26; V = np.concatenate([[[0, 1.4425, 0]], np.stack([.128 * np.sin(a), 0 * a + 1.4425, .128 * np.cos(a)], 1)]); d = f.Malha(V, np.array([(0, 1 + k, 1 + (k + 1) % 26) for k in range(26)]), uv=V[:, [0, 2]] * [1, -1] + .13); add('oleo', d, f.fecha_normais(d.copia(), 80), id=22, gaiola=.004, peso=.35)
    C2 = f.suave([(0, 1.440, .118), (0, 1.462, .150), (0, 1.484, .172), (0, 1.500, .176)], 60); add('pavio', f.varre(f.redonda(18, .0062), C2, relevo=lambda U, V: .0012 * np.sin(U / .0040 + V * 160)), solto(f.varre(f.redonda(5, .0066), C2[[0, 28, 59]]), 80), f.giros(3), id=21, gaiola=.004)
    return p


JW, JH = TAU * .25, 1.0
def polvo(c, p, x, y, e, parte, g=0.0, s=1):
    """The octopus of the storage jars: 0 the body and its eight arms that curl to every side, 1 the suckers along them, 2 the eyes' rings, 3 their dots."""
    c.save(); c.translate(float(x), float(y)); c.scale(float(e * s), float(e)); c.rotate(math.degrees(g))
    BR = [((-.030, -.070), (-.16, -.16), (-.30, -.10), (-.315, -.235), .066, 1), ((.030, -.070), (.16, -.17), (.30, -.10), (.315, -.215), .062, -1), ((-.050, -.040), (-.20, -.06), (-.22, .10), (-.345, .055), .064, -1), ((.050, -.040), (.20, -.06), (.23, .10), (.345, .075), .064, 1), ((-.012, -.085), (-.06, -.24), (-.20, -.25), (-.165, -.395), .060, 1), ((.014, -.085), (.06, -.25), (.19, -.26), (.170, -.385), .058, -1), ((-.055, -.010), (-.14, .06), (-.10, .20), (-.215, .265), .050, 1), ((.055, -.010), (.14, .06), (.11, .21), (.215, .255), .050, -1)]
    for a, b, d, f_, R, gi in BR:
        L = mo.bez(a, b, d, f_, 40); v = L[-1] - L[-2]; a0 = math.atan2(v[1], v[0]); cx, cy = L[-1] + R * np.array([-math.sin(a0), math.cos(a0)]) * gi; sp = mo.espiral(cx, cy, R, R * .20, a0 - gi * PI / 2, gi * 1.55, 60); Q = np.vstack([L[:-1], sp]); n = len(Q)
        if parte == 0: c.drawPath(mo.fita(Q, lambda q: .040 * (1 - q) ** .75 + .0085, (0, 1)), p)
        if parte == 1:
            T_g = np.gradient(Q, axis=0); T_g /= np.hypot(*T_g.T)[:, None]; d_ = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]); u__ = .05
            while u__ < d_[-1] - .015: k = np.searchsorted(d_, u__); w = .040 * (1 - k / n) ** .75 + .0085; o = Q[k] - gi * w * .20 * np.array([-T_g[k, 1], T_g[k, 0]]) * -1; mo.disco(c, p, *o, w * .20); u__ += w * .62
    if parte == 0: c.drawPath(mo.via(np.vstack([mo.bez((-.050, -.055), (-.085, .03), (-.110, .10), (-.080, .175), 14), mo.bez((-.080, .175), (-.050, .245), (.050, .245), (.080, .175), 16), mo.bez((.080, .175), (.110, .10), (.085, .03), (.050, -.055), 14), mo.bez((.050, -.055), (.02, -.115), (-.02, -.115), (-.050, -.055), 8)]), True), p)
    for sx in S2:
        if parte == 2: mo.disco(c, p, sx * .040, .012, .034)
        if parte == 3: mo.disco(c, p, sx * .040, .012, .0235)
        if parte == 4: mo.disco(c, p, sx * .040, .012, .0115)
    if parte == 5: [c.drawPath(mo.fita(P_, [.004, .006, .003], (1, 1)), p) for P_ in ([(-.045, .080), (-.055, .140), (-.040, .195)], [(.045, .080), (.055, .140), (.040, .195)], [(-.015, .085), (-.018, .150), (-.012, .210)], [(.015, .085), (.018, .150), (.012, .210)])]
    c.restore()


def alga(c, p, x, y, h, g=0.0, s=1):
    """A sprig of the sea's weed: a stem that sways, short round leaves two by two."""
    L = mo.poe(mo.bez((0, 0), (s * .10 * h, .3 * h), (-s * .12 * h, .7 * h), (s * .03 * h, h), 24), x, y, g); c.drawPath(mo.fita(L, [.0040, .0030, .0018]), p); T_g = np.gradient(L, axis=0)
    for k in range(3, 24, 3): a = math.atan2(T_g[k, 1], T_g[k, 0]); [c.drawPath(mo.fita([L[k], L[k] + .13 * h * np.array([math.cos(a + d), math.sin(a + d)]) * .6, L[k] + .15 * h * np.array([math.cos(a + d * .8), math.sin(a + d * .8)])], [.002, .0085, .004], (1, 1)), p) for d in (1.0, -1.0)]


def _jarro():
    """The great jar: a swelling body on a narrow foot, a short neck, three handles on the shoulder."""
    P, C = f.perfil(('p', .002, 0), ('p', .108, 0), ('r', .106, .024, .3, 2), ('p', .098, .030), *[('p', a, b) for a, b in f.suave([(.098, .030), (.128, .130), (.186, .330), (.236, .520), (.250, .650), (.232, .760), (.180, .840), (.122, .880), (.096, .893)], 13)[1:]], ('c', .090, .950, .06, 3), ('p', .106, .958), ('r', .122, .980, .3, 3), ('r', .108, .996, .4, 3), ('p', .092, .992), ('p', .078, .930), ('p', .070, .860), ('p', .002, .840), h=.0024)
    a = f.torno(P, 320, lambda U, V, an, y: .00016 * np.sin(y * 330 + .8 * np.sin(an * 2)) * (y < .9) + .0010 * np.sin(an * 2 + 1), arco=(0, PI)); p = [Peca('jarro', a, f.torno_leve(C, 16, arco=(0, PI), quina=50), f.giros(2), id=30, gaiola=.012, peso=1.05, modelo='jarro-chao')]
    L = f.suave([(0, .905, .090), (0, .945, .135), (0, .940, .185), (0, .880, .222), (0, .800, .204)], 120); sec = np.array([(math.cos(q) * .030 * (1 - .20 * math.cos(q * 2)), math.sin(q) * .0125) for q in np.arange(48) * TAU / 48]); h = f.varre(sec, L, up=(1, 0, 0), relevo=lambda U, V: 0 * U); l = solto(f.varre(np.array([(.032, -.006), (.030, .010), (0, .013), (-.030, .010), (-.032, -.006), (0, -.013)]), L[[0, 13, 28, 43, 58, 74, 90, 105, 119]], up=(1, 0, 0)), 60); p.append(Peca('asa', h, l, f.giros(3), id=31, gaiola=.008, peso=.9, modelo='jarro-chao')); return p


@feito
def fogos(tam=1024):
    def faz():
        g = dict(lar=_lar(), braseiro=_braseiro(), lampadario=_lampadario(), jarro=_jarro()); q = sum(g.values(), []); dens = f.empacota(q, tam, 5); print('  fogos: densidade %.0f' % dens, {k: tri_(v) for k, v in g.items()}, flush=True); return g, f.grava(q, tam, ('campo', 'linha', 'olho', 'fio', 'chama', 'miolo', 'lado', 'ouro', 'brasa', 'folha', 'oleo'), ao_longe=.35, ao_perto=.025), dens
    g, m, dens = assado('fogos', faz); T = t.Tela(m, dens); um = np.ones_like(T.P); x, y, z = T.P[..., 0], T.P[..., 1], T.P[..., 2]; r = np.hypot(x, z); an = np.arctan2(x, z)
    # the hearth: fine plaster, burnished; a red field, pale spirals with a blue eye; red tongues with an ochre heart on the blue side
    I = T.id(1); GS = COR['gesso']; T.poe(t.tinta_terra(T, GS, .52, .10, '#c9b894'), I); ca, li, ol, fi, c0, c1, la = [T[k] * I for k in ('campo', 'linha', 'olho', 'fio', 'chama', 'miolo', 'lado')]
    T.poe(t.tinta_terra(T, '#98321f', .58, .26, GS), T.sob(ca * (1 - li) * (1 - ol), li, ol)); T.poe(t.tinta_terra(T, COR['creme'], .54, .10, GS), li); T.poe(t.tinta_terra(T, COR['azul'], .54, .12, GS), np.maximum(ol, fi)); T.poe(t.tinta_terra(T, COR['creme'], .60, .22, GS), T.sob(la * (1 - c0), c0)); T.poe(t.tinta_terra(T, '#96301f', .58, .20, GS), T.sob(c0, c1)); T.poe(t.tinta_terra(T, COR['ocre'], .58, .16, GS), c1); T.poe(t.tinta_terra(T, COR['azul'], .58, .16, GS), I * (r > 1.13) * np.maximum(f.passo(.0275, .0285, y) * f.passo(.0395, .0385, y), f.passo(.1535, .1545, y) * f.passo(.1640, .1630, y)))
    fu = I * f.passo(.93, .80, r) * (.55 + .7 * t.ruido(T.P, .10, 31, 4)); T.cor = T.cor * (1 - np.clip(.80 * fu, 0, .92))[..., None]; T.suja('#2a2018', .7, .10, I); T.gasta(.5, 1.12, mask=I)
    K = T.id(2); n = t.ruido(T.P, .10, 5, 4); T.poe((t.mist(t.lin('#5a5550'), t.lin('#b9b1a6'), f.passo(.30, .72, n)), .95, 0.0, 0.0), K); q = K * f.passo(.40, .12, r + .10 * (n - .5)); T.cor = T.cor * (1 - .72 * q[..., None]); K = T.id(3, 4, 14); cz = f.passo(.55, .8, t.ruido(T.P, .03, 8, 3) * .7 + .3 * np.clip(T.NO[..., 1], 0, 1)); T.poe((t.mist(t.lin('#17120f'), t.lin('#8d857b'), .75 * cz), .92, 0.0, 0.0), K)
    # the bronzes: brown gold, the spirals and the horns gilded; embers' bed black with ash
    B = T.id(10, 11, 12, 13); T.poe(t.bronze(T, (.66, .40, .18), .34, quanto=.40), B); T.poe((t.mist(t.lin('#120d0a'), t.lin('#6e665d'), .5 * n), .95, 0.0, 0.0), T['brasa'] * T.id(10)); T.suja('#1c0f06', .85, .14, B); T.poe(t.ouro(T, rug=.28, falha=.02), T['ouro'] * T.id(10)); hc = T.id(13) * (T.P[..., 1] > .93); T.poe(t.ouro(T, rug=.27, falha=.02), hc * (r < 9))
    # the lamp: a red stone with pale clouds, polished; ivy a tone lighter, its veins and the rings gold; oil in the basin
    S = T.id(20); T.poe(t.marmore(T, '#7a4640', '#cfa88f', .22, .55, .26, .3, 7, .07), S); T.cor = T.cor * (1 + .30 * (S * T['folha'])[..., None]); T.poe((t.lin('#3a240d') * um, .20, 0.0, 0.0), np.maximum(T.id(22), S * f.passo(.139, .137, r) * f.passo(1.42, 1.43, y))); T.suja('#1c0f0c', .8, .12, S); T.poe(t.ouro(T, rug=.28, falha=.03), T['ouro'] * S); T.poe((t.mist(t.lin('#c9b58e'), t.lin('#15100c'), f.passo(1.470, 1.494, y)), .95, 0.0, 0.0), T.id(21))
    # the jar: buff clay, a dark slip; the octopus reaching round it, the weeds of its sea
    J = T.id(30, 31); T.poe(t.pedra(T, '#dcc39a', '#b88f62', .20, .62, .0004), J); FJ = rv.Folha(JW, JH, 1300, 1, em_x=True); ma = lambda fn: FJ.mascara(fn); X2 = [(JW * q, .545, 1.02, .10, 1) for q in (.25, .75)]; po = [ma(lambda c, q, k=k: [polvo(c, q, a, b, e, k, g_, s_) for a, b, e, g_, s_ in X2]) for k in range(6)]
    ag = ma(lambda c, q: [alga(c, q, (a + d) * JW, b, h, g_, s_) for d in (0, .5) for a, b, h, g_, s_ in ((.0, .29, .19, .15, 1), (.0, .60, .17, -.1, -1), (.5, .29, .19, .15, 1), (.5, .60, .17, -.1, -1), (.145, .10, .15, .35, 1), (.355, .10, .15, -.35, -1), (.25, .080, .10, 0, 1), (.055, .115, .13, .2, -1), (.445, .115, .13, -.2, 1))] + [mo.disco(c, q, (a + d) * JW, b, .0075) for d in (0, .5) for a, b in ((.44, .50), (.06, .47), (.20, .16), (.31, .17), (.40, .22), (.10, .22), (.47, .42), (.03, .77))])
    fa = ma(lambda c, q: [mo.ret(c, q, -.1, a, JW + .1, b) for a, b in ((0, .034), (.050, .058), (.066, .070), (.812, .818), (.826, .846), (.900, .912), (.922, .927), (.950, 1.0))] + [c.drawPath(mo.fita([(JW * (k + .5) / 28, .848), (JW * (k + .5) / 28, .893)], [.011, .026]), q) for k in range(28)])
    le = lambda I_: le_img(nd.gaussian_filter(I_.astype(np.float32), 1.3), (an % TAU) / TAU * JW, y, JW, JH) * T.id(30) * (r > .0905 - .02 * (y < .8)); es = np.maximum.reduce([le(po[0]), le(ag), le(fa)]); br = np.maximum(le(po[1]), np.maximum(le(po[2]) * (1 - le(po[3])), le(po[4]) * 0)); br = np.maximum(br, le(po[5])); es = es * (1 - br) if False else es; tom = t.mist(t.lin('#2c1a12'), t.lin('#7a3a20'), .55 * f.passo(.35, .8, t.ruido(T.P, .09, 41, 4)))
    T.poe((tom, .40, 0.0, .0003), T.sob(es, br)); T.poe((t.lin('#e2cda6') * um, .55, 0.0, .0004), br); T.poe((t.lin('#e2cda6') * um, .55, 0.0, 0.0), np.clip(le(po[3]) - le(po[4]), 0, 1)); T.poe((t.lin('#1c100b') * um, .30, 0.0, 0.0), le(po[4])); asa = T.id(31); T.poe((tom, .42, 0.0, .0003), asa * f.passo(.0, .1, np.abs(np.sin(y * 95)) - .72)); T.cor = T.cor * (1 - .85 * T.id(30) * f.passo(.0905, .080, r) * (y > .84))[..., None]; T.suja('#3a281a', .55, .08, J); T.gasta(.4, 1.12, mask=J)
    L = f.lods; guarda('fogos', dict(fogos=dict(t=T.fim())), {'lar': dict(lods=L(g['lar']), anc=dict(fogo=(0, .19, 0))), 'braseiro': dict(lods=L(g['braseiro']), anc=dict(fogo=(0, 1.02, 0))), 'lampadario': dict(lods=L(g['lampadario']), anc={'bico%d' % (k + 1): b for k, b in enumerate(BICOS)}), 'jarro-chao': dict(lods=L(g['jarro']), anc=None)})


# ------------------------------ the griffin at rest ------------------------------
def grifo():
    """The griffin of the first cities, lying awake, turned to the right, 1 m from its rump to its paws: no wings; a crest of plumes that ends in curls, curls down the neck to the breast."""
    import figura as fg
    B = fg.Barro(); S = lambda P, n=8: [tuple(q) for q in f.suave(P, n * len(P))]; fio = lambda P, r, k=.008, tag='corpo', ch=1.: B.fio(S(P), r, k, tag, ch); elip = B.elip
    # the far legs, then the trunk: a long lean back, the haunch high, the belly drawn in
    fio([(.180, .170, -.045), (.215, .090, -.050), (.330, .062, -.050), (.470, .058, -.050), (.530, .056, -.050)], [.050, .038, .028, .024, .026], .02, 'longe'); elip((.560, .052, -.050), (.046, .024, .028), 0, .012, 'longe')
    fio([(-.340, .215, 0), (-.220, .238, 0), (-.060, .222, 0), (.080, .238, 0), (.180, .285, 0)], [.115, .108, .092, .104, .108], .05); elip((.150, .215, .012), (.120, .110, .098), .35, .04); elip((-.060, .150, .010), (.17, .070, .080), 0, .04)
    fio([(-.375, .235, .055), (-.300, .275, .062), (-.180, .230, .070)], [.050, .078, .050], .04); elip((-.265, .168, .070), (.150, .125, .060), .30, .022)                      # (the haunch folded)
    elip((-.150, .098, .080), (.080, .068, .052), -.4, .025); fio([(-.205, .050, .080), (-.120, .036, .090), (-.020, .031, .092), (.045, .030, .092)], [.034, .027, .024, .026], .015); elip((.078, .029, .094), (.050, .025, .030), 0, .010)
    elip((.165, .180, .070), (.080, .120, .055), .25, .025); fio([(.170, .140, .080), (.130, .066, .086), (.175, .040, .092), (.300, .038, .096), (.440, .036, .096)], [.056, .042, .034, .027, .024], .02); elip((.482, .034, .098), (.052, .027, .032), 0, .010)
    for cx, cz in ((.108, .108), (.516, .112)): [B.tira((cx, .030 + d, cz + .014), (.026, .0022, .014), 0, .003) for d in (-.010, .002, .013)]
    for k in range(5): fio([(.045 - .045 * k, .275 - .004 * k, .075), (.030 - .045 * k, .215, .092), (.050 - .045 * k, .155, .084)], [.0010, .0055, .0010], .022)              # (the ribs)
    # the neck, tall and bent like a swan's; the eagle's head
    fio([(.165, .275, .008), (.225, .370, .012), (.250, .470, .014), (.268, .565, .014)], [.105, .082, .062, .054], .04, 'colo'); elip((.292, .616, .014), (.070, .054, .052), .05, .025, 'cabeca'); elip((.268, .600, .050), (.030, .034, .018), .3, .02, 'cabeca')
    fio([(.335, .628, .014), (.385, .628, .014), (.422, .606, .014), (.430, .572, .014)], [.0330, .0270, .0180, .0035], .010, 'bico'); fio([(.330, .594, .014), (.372, .588, .014), (.396, .580, .014)], [.020, .0145, .004], .006, 'bico'); B.tira((.365, .601, .034), (.045, .0028, .020), -.12, .003)
    B.tira((.312, .628, .064), (.022, .015, .014), .1, .008); elip((.312, .628, .052), (.0155, .0125, .0110), .1, .0012, 'olho'); fio([(.276, .640, .052), (.305, .652, .060), (.340, .643, .050)], [.0025, .0062, .0025], .006, 'cabeca'); fio([(.296, .614, .058), (.262, .606, .058), (.235, .618, .050)], [.0040, .0040, .0010], .002, 'risca', .7)
    # the crest: four plumes, each ending in a curl; the curls of the neck, one under the other
    esp = lambda cx, cy, R, a, v, z0, dz=.0: [(q[0], q[1], z0 + dz * i / 26) for i, q in enumerate(mo.espiral(cx, cy, R, R * .22, a, v, 26))]
    for (x0, y0), (cx, cy), R, a, w in (((.300, .662), (.235, .815), .050, .35, .0150), ((.275, .660), (.120, .755), .047, .60, .0150), ((.250, .640), (.065, .635), .043, .85, .0140), ((.232, .600), (.060, .525), .038, .95, .0130)):
        sp = esp(cx, cy, R, a, 1.45, .024, .014); p0 = np.array([x0, y0]); p1 = np.array(sp[0][:2]); m = (p0 + p1) / 2 + np.array([.030, .022]); B.fio(S([(*p0, .014), (*m, .020), sp[0]], 6)[:-6] + sp, [w * .8, w, w * .95, w * .8, w * .62], .004, 'pluma', .8); elip((cx, cy, .034), (R * .30, R * .30, .014), 0, .001, 'botao')
    for cx, cy, R, a, w in ((.205, .455, .036, 1.2, .0110), (.182, .365, .043, 1.2, .0125), (.158, .262, .052, 1.2, .0140)): B.fio(esp(cx, cy, R, a, -1.5, .080 if cy < .4 else .068, .012), [w, w * .9, w * .6], .003, 'caracol', .8); elip((cx, cy, .090 if cy < .4 else .078), (R * .26, R * .26, .012), 0, .001, 'botao')
    fio([(.205, .555, .052), (.245, .530, .066), (.295, .535, .058), (.322, .552, .040)], [.0085] * 4, .002, 'colar', .8)
    fio([(-.440, .235, .0), (-.520, .215, -.004), (-.560, .280, -.004), (-.520, .350, 0), (-.460, .370, .004), (-.430, .430, .006), (-.470, .480, .006)], [.028, .020, .017, .015, .0145, .0140, .012], .012, 'cauda'); elip((-.492, .500, .008), (.044, .023, .020), 2.5, .012, 'tufo'); return B


MUSCULOS = ([(.255, .285), (.262, .200), (.215, .110)], [(.060, .235), (.075, .160), (.130, .095)], [(-.120, .235), (-.105, .165), (-.150, .105)], [(-.395, .225), (-.375, .150), (-.300, .085)], [(-.330, .215), (-.270, .235), (-.205, .205)], [(-.300, .185), (-.255, .200), (-.205, .175)])      # (the red lines that say the muscles)


def lirio(c, p, x, y, h, g=0.0, parte=0, s=1):
    """The lily of the frescoes: a bent stem, its flower two curled petals and a tuft between. 0 the stem and leaves, 1 the petals, 2 the tuft."""
    P = lambda Q: mo.poe(Q, x, y, g, 1, s < 0); k = h * .225
    if parte == 0: c.drawPath(mo.fita(P(mo.bez((0, 0), (.02 * h, .3 * h), (-.05 * h, .55 * h), (0, .76 * h))), [h * .034, h * .026, h * .020]), p); [c.drawPath(mo.fita(P(mo.bez((0, 0), (a * .10, h * b * .5), (a * .26, h * b * .9), (a * .50, h * b))), [h * .02, h * .062, h * .046, h * .004]), p) for a, b in ((h * .55, .46), (-h * .60, .40), (h * .30, .62), (-h * .26, .58))]
    if parte == 1: [c.drawPath(mo.fita(P(np.vstack([mo.bez((0, .74 * h), (a * k * .12, .74 * h + k * .7), (a * k * .55, .74 * h + k * .95), (a * k * .78, .74 * h + k * .62), 22), mo.espiral(a * k * .62, .74 * h + k * .56, k * .17, k * .05, (.35 if a > 0 else PI - .35), -a * 1.1, 26)[1:]])), [k * .16, k * .235, k * .165, k * .085]), p) for a in S2]
    if parte == 2: [c.drawPath(mo.fita(P([(0, .76 * h), (a * k * .16, .76 * h + k * .6), (a * k * .34, .76 * h + k * 1.02)]), [k * .06, k * .06, k * .10]), p) for a in (-1, 0, 1)]


PENAS_ = {'longe': ('#c9b48c', 1, .5, 0), 'corpo': ('#efe0bd', 1, .48, 0), 'colo': (COR['azul'], 1, .5, 0), 'cabeca': ('#efe0bd', 1, .46, 0), 'bico': (COR['ocre'], 1, .4, 0), 'pluma': (COR['azul'], 1, .5, 0), 'caracol': (COR['azul'], 1, .48, 0), 'botao': (COR['vermelho'], 1, .45, 0), 'risca': (COR['preto'], 1, .5, 0), 'colar': (COR['vermelho'], 1, .45, 0), 'cauda': ('#efe0bd', 1, .48, 0), 'tufo': (COR['azul'], 1, .5, 0), 'olho': (COR['preto'], 1, .15, 0)}


# ------------------------------ the furniture ------------------------------
def _banco():
    """The bench along the walls: gypsum, four panels between fluted posts, in each the two half rosettes back to back with their three bars; the seat a slab with a round lip."""
    p = []; add = lambda n, a, l, v=None, **k: p.append(Peca(n, a, l, v, modelo='banco-corte', **{'id': 1, 'gaiola': .024, **k})); q = .60; h = .385; RO = rosa(12, 2); y0, y1 = .075, .345; ym = (y0 + y1) / 2; R_ = (y1 - y0) / 2
    def rel(x, y):
        ax = np.abs(x); pil = ax > .238; d = np.zeros_like(x); d = d + .004 * (y < .050) + .003 * f.domo(np.clip(.007 - np.abs(y - .057), 0, 1), .007); k = ~pil & on(y, y0 - .006, y1 + .006); d = d - .0170 * k * np.minimum(f.passo(.238, .232, ax), np.minimum(f.passo(y0 - .006, y0, y), f.passo(y1 + .006, y1, y)))
        d = d - np.where(pil & on(y, .070, .360), .0058 * np.sqrt(np.clip(1 - (((ax - .238) / .0207 % 1 - .5) * 2.3) ** 2, 0, 1)), 0)
        X = ax - .040; mr = k & (X > 0); ro = le_img(RO, (x - np.sign(x) * .040) + R_, y - ym + R_, 2 * R_, 2 * R_, False) * (np.hypot(X, y - ym) < R_) * mr; d = d + ro * .0150; bar = k & (ax < .034); d = d + bar * (.0120 * np.sqrt(np.clip(1 - (((x + .034) / .02267 % 1 - .5) * 2.2) ** 2, 0, 1)))
        rr = np.hypot(X, y - ym) / R_; return d, dict(roseta=mr * f.passo(.03, .12, ro), miolo=mr * f.passo(.255, .245, rr), barra=bar * 1.0, campo=k * 1.0)
    L4 = [mat(rot_y(g)) @ mat(t=(-.9 + q * k, 0, 0)) for g in (0, PI) for k in range(4)]; a = f.placa(q, h, 380, 250, lambda x, y: rel(x, y + h / 2)).t(0, h / 2, .186); l = f.placa(q, h, 2, 2).t(0, h / 2, .186); add('painel', a, l, L4, peso=1.25)
    # (the far one keeps its relief in the picture; the near one steps back in the panel, true: a frame round a sunk field)
    x_ = np.array([-.300, -.238, -.236, .236, .238, .300]); y_ = np.array([0, y0 - .005, y0 - .003, y1 + .003, y1 + .005, h]); X, Y = np.meshgrid(x_, y_, indexing='ij'); fu_ = (np.abs(X) < .237) & on(Y, y0 - .004, y1 + .004); lv = f.grade(np.stack([X, Y, .186 - .0165 * fu_], -1), uv=np.stack([X + .3, Y], -1)); p[-1] = Peca('painel', a, f.fecha_normais(lv, 30), L4, id=1, gaiola=.016, peso=1.25, modelo='banco-corte')
    al = f.placa(.372, h, 160, 160, lambda x, y: (-.0100 * f.passo(.150, .145, np.abs(x)) * f.passo(.150, .145, np.abs(y - .015)), {k: 0 * x for k in ('roseta', 'miolo', 'barra', 'campo')})).t(0, h / 2, 0).r(rot_y(PI / 2)).t(1.196, 0, 0); ll = f.placa(.372, h, 2, 2).t(0, h / 2, 0).r(rot_y(PI / 2)).t(1.196, 0, 0); add('lado', al, ll, [I4, mat(rot_y(PI))], peso=.6)
    sl = f.caixa_alta(2.40, .068, .40, .016, .005, lambda c, a_, b: (.0012 * t.ruido(np.stack([a_, b, 0 * a_ + ord(c)], -1).astype(np.float32), .10, 3, 3) - (c == 'Z') * .0045 * f.passo(.0030, .0015, np.abs(b + .008)), {k: 0 * a_ for k in ('roseta', 'miolo', 'barra', 'campo')}), max_n=520).t(0, h + .034, 0); add('assento', sl, f.caixa(2.40, .068, .40, .010, faces='xXyYZ').t(0, h + .034, 0), gaiola=.010, peso=.65)
    return p


def _borda_mesa():
    """The council's table of grey-blue stone: its edge a run of ivory rosettes between two gold lines, its feet the waisted altars of the first cities. → the pieces for (4.0 × 1.1) and, the same ones, for (6.0 × 1.3)."""
    RO = rosa(12, 2); R_ = .0265; ym = .7175; VZ = ('roseta', 'fundo', 'ouro', 'cinta')
    pr = [('p', -.120, .664), ('p', -.034, .664), ('r', -.014, .680, .3, 2), ('p', -.014, .684), ('p', -.006, .685), ('p', -.006, .750), ('p', 0, .7505), ('r', -.002, .766, .45, 6), ('p', -.012, .768)]
    def rel(cx):
        def g(x, L, y, r):
            X = cx(x, L); k = on(y, .6875, .7475); ro = le_img(RO, X + R_, y - ym + R_, 2 * R_, 2 * R_, False) * (np.hypot(X, y - ym) < R_) * k; fi = f.passo(.0020, .0012, np.minimum(np.abs(y - .6885), np.abs(y - .7465))) * k; return ro * .0085 - k * .0030 + fi * .0034, dict(roseta=f.passo(.03, .12, ro), fundo=k * 1.0, ouro=fi, cinta=0 * y)
        return g
    kw = dict(h=.0012, passo_=.0012, tol=.010); q, c = .24, .20; reta = volta(q, q, pr, (0,), rel(lambda x, L: np.abs(x) - .06), retas={(0, 0), (0, 1)}, **kw); canto = volta(c, c, pr, (3, 0), rel(lambda x, L: x - np.where(x * 0 + 1 > 0, 0, 0)), retas={(3, 0), (0, 1)}, **kw)
    topo = f.placa(2.0, .55, 300, 90, lambda x, y: (0 * x, {k: 0 * x for k in VZ})).r(rot_x(-PI / 2)); topl = f.placa(2.0, .55, 2, 2).r(rot_x(-PI / 2)); fundo = f.placa(2.0, .55, 4, 4, lambda x, y: (0 * x, {k: 0 * x for k in VZ})).r(rot_x(PI / 2)); funl = f.placa(2.0, .55, 2, 2).r(rot_x(PI / 2))
    # the waisted altar: a block drawn in as a bundle is by its cord, a rosette at the waist
    pa = [('p', 0, 0), ('p', 0, .052), ('p', -.010, .056), ('c', -.010, .604, .185, 26), ('p', 0, .608), ('p', 0, .664)]
    def ra(x, L, y, r): k = on(y, .070, .590); b = L / 2 + r - np.abs(x); fr = k * np.exp(-((b - .030) / .0055) ** 2); R2 = .062; H = le_img(RO, x + R2, y - .330 + R2, 2 * R2, 2 * R2, False) * (np.hypot(x, y - .330) < R2); ci = k * f.passo(.0060, .0045, np.minimum(np.abs(y - .330 - .040), np.abs(y - .330 + .040))) * (np.hypot(x, y - .330) > R2 + .004); return H * .0125 - fr * .0050 + ci * .0040, dict(roseta=f.passo(.03, .12, H), fundo=0 * y, ouro=ci, cinta=on(y, .004, .050) * 1.0 + on(y, .612, .660) * 1.0)
    alt = volta(.44, .44, pa, (0,), ra, h=.0026, passo_=.0022, tol=.016)
    def mesa(W, D, nome, primeira=None):
        T = lambda x, z, a: mat(rot_y(a), (x, 0, z)); nx, nz = int(round((W - 2 * c) / q)), int(round((D - 2 * c) / q)); sx, sz = (W - 2 * c) / (nx * q), (D - 2 * c) / (nz * q); Q = lambda k: np.diag([k, 1., 1., 1.]); ret = []
        for s in S2: ret += [T(s * (-(W / 2 - c) + q * sx * (i + .5)), s * (D / 2 - q / 2), 0 if s > 0 else PI) @ Q(sx) for i in range(nx)] + [T(s * (W / 2 - q / 2), s * (-(D / 2 - c) + q * sz * (i + .5)), s * PI / 2) @ Q(sz) for i in range(nz)]
        # (a corner turned, never mirrored: its two faces are alike)
        ca = [T(W / 2 - c / 2, D / 2 - c / 2, 0), T(W / 2 - c / 2, -D / 2 + c / 2, PI / 2), T(-W / 2 + c / 2, -D / 2 + c / 2, PI), T(-W / 2 + c / 2, D / 2 - c / 2, -PI / 2)]; e = np.diag([(W - .024) / 4.0, 1, (D - .024) / 1.1, 1.]); tp = [mat(t=(0, .768, 0)) @ e @ np.diag([a, 1., b, 1.]) @ mat(t=(1.0, 0, .275)) for a in S2 for b in S2]; e2 = np.diag([(W - .20) / 4.0, 1, (D - .20) / 1.1, 1.]); bx = [mat(t=(0, .664, 0)) @ e2 @ mat(t=(a, 0, b * .275)) for a in S2 for b in S2]; n = 3 if W < 5 else 4; pe = [mat(rot_y(PI / 2 * j), (x, 0, 0)) for x in np.linspace(-(W / 2 - .62), W / 2 - .62, n) for j in range(4)]; V = [ret, ca, tp, bx, pe]
        if primeira: return [outra(a, *v) for a, v in zip(primeira, V)]
        o = dict(modelo=nome, id=2); g = lambda n_, a, l, v, **k: Peca(n_, a, l, v, **{**o, 'gaiola': .010, **k}); L_ = [g('reta', *reta, ret, peso=1.5), g('canto', *canto, ca, peso=1.5), g('tampo', topo, topl, tp, peso=.55), g('fundo', fundo, funl, bx, peso=.10, id=5), g('altar', *alt, pe, gaiola=.014, peso=.9)]
        for k, m in ((0, reta), (1, canto), (4, alt)): L_[k].de_longe(m[1].longe)
        return L_
    # (baked where it stands: the first of each is brought to its place before)
    m4 = mesa(4.0, 1.1, 'mesa-conselho')
    return m4, mesa(6.0, 1.3, 'mesa-conselho-grande', m4)


def _cadeira():
    """The council's chair: oak, its back a tall leaf with a waving edge, the griffin at rest among lilies upon it in ivory; an arch between the legs; a red cushion."""
    import figura as fg, grego_porta as gp
    p = []; VZ = ('marfim', 'ouro', 'azul', 'verm', 'pano'); zer = lambda a: {k: 0 * a for k in VZ}; add = lambda n, a, l, v=None, **k: p.append(Peca(n, a, l, v, modelo='cadeira-alta', **{'id': 3, 'gaiola': .010, **k})); W, H = .60, .96; px = 1100; F = rv.Folha(W, H, px, 1, em_x=False, W=int(W * px), H=int(H * px))
    # the outline: a leaf that swells and draws in four times to its crown, as the throne's own back does
    yy = np.linspace(0, H - .012, 200); lar = .262 + .016 * np.cos(yy / H * TAU * 2.0 + .6) - .235 * np.clip((yy / (H - .012) - .60) / .40, 0, 1) ** 2.4 + .012 * np.sin(yy / H * TAU * 4) * f.passo(.40, .58, yy); lar = np.maximum(lar, .004); con = np.concatenate([np.stack([W / 2 + lar, yy], 1), np.stack([W / 2 - lar, yy], 1)[::-1]]); m = F.mascara(lambda c, q: c.drawPath(mo.via(con, True), q)); d = F.dist(m, teto=.3); D = np.where(m > .5, d, -F.dist(m, fora=True, teto=.05))
    z = np.zeros_like(d); fil = f.passo(.0055, .0035, np.abs(d - .034)); z -= .0060 * f.passo(.036, .040, d) * (m > .5); z += .0026 * f.domo(np.clip(.0055 - np.abs(d - .034), 0, 1), .0055) + .0030 * f.domo(np.clip(.009 - np.abs(d - .014), 0, 1), .009); F.z = z.astype(np.float32); F.c[:] = 0
    e = .362; g = grifo(); gx, gy = W / 2 + .004, .285; campo = d > .044; Pg = fg.molda(g, F.px * e); base = F.z.copy(); cn = fg.Cena(F); cores = {k: (('#ffffff',) + v[1:]) for k, v in PENAS_.items()}; cn.por(Pg, gx, gy, e, .0125, .0022, cores, ref=np.percentile(Pg.h[Pg.m], 98)); gm = (F.c.max(-1) > .5) & (m > .5); F.c[:] = 0; cn2 = cn.cheio
    ris = F.mascara(lambda c, q: [c.drawPath(mo.fita([(gx + a * e, gy + b * e) for a, b in f.suave(P, 24)], [.0008, .0030, .0008], (1, 1)), q) for P in MUSCULOS]) * gm; F.cava(ris, .0014, 'redondo', .0015)
    li = {k: F.mascara(lambda c, q, k=k: [lirio(c, q, W / 2 + x, y, h, g_, k, s_) for x, y, h, g_, s_ in ((-.052, .272, .300, .05, 1), (.172, .272, .185, -.03, -1), (.0, .630, .200, .0, 1), (-.075, .625, .150, .22, 1), (.075, .625, .150, -.22, -1))]) * campo * ~cn2 for k in (0, 1, 2)}; so = F.mascara(lambda c, q: [mo.ret(c, q, 0, .258, W, .272), mo.ret(c, q, 0, .606, W, .612)]) * campo
    F.poe(np.clip(li[0] + li[1] + li[2], 0, 1), .0036, 'redondo', .004, 'soma'); F.poe(so, .0030, 'redondo', .004, 'soma'); on_ = F.mascara(lambda c, q: mo.espirais(c, q, W, .165, .245, 7, .0075, 1.35)) * campo; F.poe(on_, .0034, 'redondo', .0035, 'soma'); tag = {k: np.zeros_like(d) for k in VZ}; P2 = Pg
    corpo = np.zeros_like(d); azu = np.zeros_like(d); ver_ = np.zeros_like(d); ocr = np.zeros_like(d); ix = int(round((gx + P2.x0 * e) * F.px)); iy = F.ny - int(round((gy + P2.y0 * e) * F.py)) - P2.h.shape[0]; sl = np.s_[iy:iy + P2.h.shape[0], ix:ix + P2.h.shape[1]]
    for n_, M in P2.tags.items(): M = M[:, :ver_[sl].shape[1]]; alvo = azu if n_ in ('pluma', 'tufo', 'colo', 'caracol') else ver_ if n_ in ('botao', 'colar', 'olho') else ocr if n_ == 'bico' else corpo; alvo[sl] = np.maximum(alvo[sl], M * 1.0)
    mk = dict(marfim=np.clip(corpo + li[1] + on_, 0, 1), ouro=np.clip(fil * (m > .5) + ocr + li[2] + so, 0, 1), azul=np.clip(azu + li[0], 0, 1), verm=ver_, pano=0 * d); a, l = f.recorte(F.z, D, W, H, .030, 54, 15, .0016, True, {k: v.astype(np.float32) for k, v in mk.items()}); ME = mat(rot_x(-.085), (0, .426, -.206)); add('espaldar', a.move(ME), solto(l, 40).move(ME) if False else l.move(ME), peso=1.25, gaiola=.016)
    # the seat, the legs, the arch between them
    add('assento', f.caixa_alta(.58, .052, .52, .010, .0030, lambda c, a_, b: (-(c != 'Y') * .0040 * f.passo(.0030, .0018, np.abs(np.abs(b) - .012)), dict(zer(a_), ouro=(c in 'xXzZ') * f.passo(.0040, .0030, np.abs(b))))).t(0, .404, 0), f.caixa(.58, .052, .52, .008, faces='xXyYzZ').t(0, .404, 0), peso=.8)
    def al(P): x, y, z_ = P.T; X, Z = np.abs(x) / .262, np.abs(z_) / .222; qn = (X ** 6 + Z ** 6) ** (1 / 6); hh = .036 * np.clip(1 - np.clip(qn, 0, 1.2) ** 5, 0, 1) ** .5 + .0016 * np.sin((x * .7 + z_) * 60 + 2 * np.sin(x * 17)) * f.passo(.4, .95, qn); return np.maximum((qn - 1) * .22, np.abs(y) - hh) * .6
    co = f.barro([u(f.Custom(al, ((-.29, -.05, -.25), (.29, .05, .25))))], .0040, it=1); co.marca(**{**zer(co.V[:, 0]), 'pano': 1 + 0 * co.V[:, 0], 'azul': f.passo(.0100, .0085, np.abs(np.abs(co.V[:, 0]) - .205)) + f.passo(.0040, .0030, np.abs(np.abs(co.V[:, 0]) - .180))}); G = 7; gx_ = np.array([-1, -.9, -.45, 0, .45, .9, 1.]); X, Z = np.meshgrid(gx_ * .262, gx_ * .222, indexing='ij'); qn = np.clip(((X / .262) ** 6 + (Z / .222) ** 6) ** (1 / 6), 1e-6, None); k_ = np.where(qn > 1, 1 / qn, 1); hh = .036 * np.clip(1 - np.clip(qn * k_, 0, 1) ** 5, 0, 1) ** .5; cm = f.grade(np.stack([X * k_, hh, Z * k_], -1), uv=np.stack([X + .3, Z + .3], -1)); cm.F = cm.F[:, ::-1] if cm.normais()[len(cm.V) // 2, 1] < 0 else cm.F; add('coxim', co.t(0, .432, .010), f.fecha_normais(f.Malha(cm.V, cm.tri(), uv=cm.uv), 70).t(0, .432, .010), gaiola=.014, peso=.8)
    def pe(c, a_, b): fl = (c in 'xXzZ') * on(b, -.150, .150); return -.0042 * fl * np.abs(np.sin(a_ * PI / .0165)) ** .6, dict(zer(a_), ouro=(c in 'xXzZ') * (on(np.abs(b), .157, .166) * 1.0), marfim=0 * a_)
    P_ = [mat(t=(s_ * .258, 0, .226)) for s_ in S2] + [mat(t=(s_ * .258, 0, -.226)) for s_ in S2]; add('perna', f.caixa_alta(.060, .386, .060, .005, .0016, pe).t(0, .193, 0), f.caixa(.060, .386, .060, .005, faces='xXzZ').t(0, .193, 0), P_, peso=.9)
    def arco(L, n_=26):  # (the pointed arch of the throne's own seat: a plate whose under edge is an ogive)
        x = np.linspace(-L / 2, L / 2, 260); y_ = lambda x: .378 - .040 - .105 * np.clip(np.abs(x) / (L / 2), 0, 1) ** 1.7 * (1.0) - .012 * np.abs(np.abs(x) / (L / 2) - 0) ** .3; b = np.linspace(0, 1, 40); X, Bk = np.meshgrid(x, b, indexing='ij'); Y = y_(X) + (.378 - y_(X)) * Bk; dd = (Y - y_(X)); re = .0030 * f.domo(np.clip(.0060 - np.abs(dd - .016), 0, 1), .006); hi = f.grade(np.stack([X, Y, .013 + re], -1), A={**{k: np.zeros(X.size) for k in VZ}, 'ouro': f.passo(.0050, .0035, np.abs(dd - .016)).ravel()}); x2 = np.linspace(-L / 2, L / 2, 11); X2, B2 = np.meshgrid(x2, [0, 1.], indexing='ij'); Y2 = y_(X2) + (.378 - y_(X2)) * B2; lo = f.grade(np.stack([X2, Y2, .013 + 0 * X2], -1), uv=np.stack([X2 + L / 2, Y2], -1))
        x3 = np.stack([X2[:, 0], Y2[:, 0]], 1); ed = f.grade(np.stack([np.stack([x3[:, 0]] * 2, 1), np.stack([x3[:, 1]] * 2, 1), np.tile([-.013, .013], (11, 1))], -1), uv=np.stack([np.stack([x3[:, 0] + L / 2] * 2, 1), np.tile([.45, .476], (11, 1))], -1)); hx = np.stack([x, y_(x)], 1); eh = f.grade(np.stack([np.stack([hx[:, 0]] * 2, 1), np.stack([hx[:, 1]] * 2, 1), np.tile([-.013, .013], (260, 1))], -1), A={k: np.zeros(520) for k in VZ}); tr = np.diag([1., 1, -1, 1]); sai = lambda m_, v_: f.Malha(m_.V, m_.tri() if (m_.normais().mean(0) @ v_) > 0 else m_.tri()[:, ::-1], m_.A, m_.uv)
        fr, tr_ = sai(hi, v3(0, 0, 1)), sai(hi.move(tr), v3(0, 0, -1)); lf, lt = sai(lo, v3(0, 0, 1)), sai(lo.move(tr), v3(0, 0, -1)); lt.uv = lt.uv + [0, .6]; be, bl_ = sai(eh, v3(0, -1, 0)), sai(ed, v3(0, -1, 0)); return f.junta(fr, tr_, be), f.junta(*[f.fecha_normais(q_, 60) for q_ in (lf, lt, bl_)])
    ah, al_ = arco(.456); add('arco', ah, al_, [mat(t=(0, 0, .232)), mat(t=(0, 0, -.232)), mat(rot_y(PI / 2) , (.262, 0, 0)) @ np.diag([.392 / .456, 1, 1, 1]), mat(rot_y(PI / 2), (-.262, 0, 0)) @ np.diag([.392 / .456, 1, 1, 1])], gaiola=.007, peso=.9)
    return p


@feito
def moveis(tam=1024):
    def faz():
        b, (m4, m6), c = _banco(), _borda_mesa(), _cadeira(); q = b + m4 + c
        for x in q: x.alta = x.alta.move(np.eye(4))
        g = dict(banco=b, mesa=m4, grande=m6, cadeira=c); dens = f.empacota(q, tam, 5); print('  moveis: densidade %.0f' % dens, {k: tri_(v) for k, v in g.items()}, flush=True)
        for a, k in zip(m6, m4): a.leve = k.leve; a.longe = k.longe
        return g, f.grava(q, tam, ('roseta', 'miolo', 'barra', 'campo', 'fundo', 'ouro', 'cinta', 'marfim', 'azul', 'verm', 'pano'), ao_longe=.4, ao_perto=.025), dens
    g, m, dens = assado('moveis', faz); T = t.Tela(m, dens); um = np.ones_like(T.P)
    B = T.id(1); GS = COR['gesso']; T.poe(t.marmore(T, GS, '#b99f7c', .40, .36, .36, .35, 3, .07), B); ro, mi, ba, ca = [T[k] * B for k in ('roseta', 'miolo', 'barra', 'campo')]; T.poe(t.tinta_terra(T, COR['azul'], .60, .18, GS), T.sob(ca * (1 - ro) * (1 - ba), ro, ba)); T.poe(t.tinta_terra(T, COR['creme'], .56, .12, GS), ro); T.poe(t.tinta_terra(T, COR['vermelho'], .56, .14, GS), np.maximum(mi, ba)); T.suja('#3a2c1e', .75, .10, B); T.gasta(.5, 1.10, mask=B)
    M = T.id(2, 5); T.AO = np.maximum(T.AO, .60 * T.id(5)); T.AOP = np.maximum(T.AOP, .9 * T.id(5)); T.poe(t.marmore(T, '#5d6b70', '#c3c8c0', .50, .50, .24, .2, 9, .05), M); fu = T['fundo'] * M; T.cor = T.cor * (1 - .62 * fu)[..., None]; T.suja('#14181a', .8, .10, M); T.poe(t.marfim(T, rug=.32), T['roseta'] * M); T.poe(t.ouro(T, rug=.30, falha=.03), T['ouro'] * M)
    C = T.id(3); pa = T['pano'] * C; T.poe(t.madeira(T, (0, 1, 0), '#6d4427', '#472a17', .008, .40), C); T.suja('#160d07', .8, .10, C); T.gasta(.5, 1.30, mask=C); T.poe(t.pano(T, '#8e2f23'), pa); T.poe(t.pano(T, COR['azul'], s=3), pa * T['azul']); k = C * (1 - pa); T.poe(t.tinta_terra(T, COR['azul'], .50, .12, '#5a3a22'), T['azul'] * k); T.poe(t.tinta_terra(T, COR['vermelho'], .48, .12, '#5a3a22'), T['verm'] * k); T.poe(t.marfim(T, rug=.34), T['marfim'] * k); T.poe(t.ouro(T, rug=.30, falha=.03), T['ouro'] * k * (1 - f.passo(.3, .6, np.maximum(T['marfim'], np.maximum(T['azul'], T['verm'])))))
    L = f.lods; guarda('moveis', dict(moveis=dict(t=T.fim())), {'banco-corte': dict(lods=L(g['banco']), anc=dict(assento=(0, .45, 0))), 'mesa-conselho': dict(lods=L(g['mesa']), anc=dict(tampo=(0, .768, 0))), 'mesa-conselho-grande': dict(lods=L(g['grande']), anc=dict(tampo=(0, .768, 0))), 'cadeira-alta': dict(lods=L(g['cadeira']), anc=dict(assento=(0, .466, .02)))})


# ------------------------------ the shield of dappled hide ------------------------------
@feito
def escudo(tam=512):
    def faz():
        P = [E((0, .815, -.055), (.300, .305, .150), 0), E((0, .345, -.055), (.345, .345, .165), .10), T_([(0, .06, -.010), (0, .22, .058), (0, .40, .077), (0, .585, .074), (0, .76, .073), (0, .94, .052), (0, 1.08, -.010)], [.030, .046, .044, .040, .042, .042, .026], .030)]; m = f.barro(P + [f.corta(f.Plane(v3(0, 0, 0), v3(0, 0, -1), ((-.6, -.2, -.4), (.6, 1.4, .4))), 0.)], .0040, it=3); m = f.Malha(m.V, m.tri())
        # (the rim: a bound edge; the stitches either side of the ridge; the hide drawn over the frame, a little uneven)
        Q = lambda x, y: np.minimum(np.hypot(x / .300, (y - .815) / .305) * 0 + np.hypot(x / .2795, (y - .815) / .2842), np.hypot(x / .3253, (y - .345) / .3253)); x, y, z = m.V.T; d = .0045 * f.passo(.022, .017, z) * (z > .001) - .0040 * np.exp(-((z - .0245) / .0035) ** 2); l = np.interp(y, [.06, .3, .6, .9, 1.06], [.046, .062, .054, .058, .040]); d += .0040 * np.exp(-(((np.abs(x) - l) / .0060) ** 2)) * (np.abs(np.sin(y * PI / .0170)) ** .6) * (z > .03) + .0035 * (t.ruido(m.V.astype(np.float32), .085, 5, 3) - .5); m = m.desloca(d); q = f.leve_de(m, 1700, .0075, angulo=70, peso=lambda V: np.where((V[:, 2] > .001) & (V[:, 2] < .030), .22, 1.0)); pc = [Peca('escudo', m, q, id=1, gaiola=.014)]; dens = f.empacota(pc, tam, 5); print('  escudo: %d tri, densidade %.0f' % (tri_(pc), dens), m.V.min(0), m.V.max(0)); return pc, f.grava(pc, tam, (), ao_longe=.3, ao_perto=.03), dens
    p, m, dens = assado('escudo', faz); T = t.Tela(m, dens); x, y, z = [T.P[..., k] for k in range(3)]; um = np.ones_like(T.P)
    # the hide: cream, its patches red-brown with a darker heart and a frayed edge, short hair laid away from the ridge
    n = t.ruido(T.P, .17, 12, 2) + .16 * (t.ruido(T.P, .035, 13, 3) - .5); pe = t.ruido(np.stack([x * 1.0, y * .25 + np.abs(x) * .4, z], -1).astype(np.float32), .0042, 3, 2); c = t.lin('#e6d8ba') * (.86 + .28 * pe)[..., None]; k = f.passo(.535, .555, n + .02 * (pe - .5)); c = t.mist(c, t.mist(t.lin('#7c3f22'), t.lin('#3c1d10'), f.passo(.57, .72, n)) * (.8 + .4 * pe)[..., None], k); T.poe((c, .78 + .1 * (pe - .5), 0.0, (pe - .5) * np.float32(.0006)))
    l = np.interp(y, [.06, .3, .6, .9, 1.06], [.046, .062, .054, .058, .040]); cr = f.passo(.004, .0, np.abs(x) - l) * (z > .03); T.poe(t.tinta_terra(T, COR['ocre'], .62, .14, '#a8895a'), f.passo(.0235, .0215, z)); T.poe(t.tinta_terra(T, '#8a3a26', .60, .12, '#6a4a30'), cr); T.poe((t.lin('#efe3c8') * um, .7, 0.0, 0.0), f.passo(.0050, .0036, np.abs(np.abs(x) - l)) * f.passo(.35, .55, np.abs(np.sin(y * PI / .0170))) * (z > .03)); T.suja('#2a1a10', .8, .08); T.gasta(.4, 1.12)
    guarda('escudo', dict(escudo=dict(t=T.fim())), {'escudo-oito': dict(lods=f.lods(p), anc=None)})


# ------------------------------ the leaf of the inner doors ------------------------------
def alca_chifre():
    """The handle: a bull's horn of bronze, its root in a ringed socket, its tip bent back upon a second one. .27 tall."""
    import figura as fg
    B = fg.Barro(); L = f.suave([(.004, .030, .012), (-.008, .062, .042), (-.022, .115, .062), (-.024, .165, .060), (-.008, .212, .046), (.012, .246, .018)], 40); B.fio([tuple(q) for q in L], [.0215, .0205, .0180, .0145, .0100, .0055], .004, 'chifre')
    for k in range(4): q = L[3 + 2 * k]; B.elip(tuple(q), (.0235 - .0008 * k, .0036, .0235), .25 * k - .2, .002, 'anel')
    B.elip((.004, .022, .006), (.030, .030, .016), 0, .006, 'soquete'); B.elip((.012, .250, .006), (.021, .021, .013), 0, .006, 'soquete'); return B


@feito
def porta():
    import skia, figura as fg, grego_porta as gp
    from grego_fora import pano_, longe, mapas
    PL, PA, PW, PH = 1.2, 2.6, 472, 1024; CARV, BRZ, BRC, OU = '#7d5532', '#8a5c2e', '#b07a3c', COR['ouro']; AZ, VM, OC, CR, PR = COR['azul'], COR['vermelho'], COR['ocre'], '#efe0bd', COR['preto']
    F = rv.Folha(PL, PA, 394, 3, em_x=False, W=PW, H=PH, seed=5, cor=CARV, asp=.5); R = lambda *b: F.mascara(lambda c, p: mo.ret(c, p, *b)); M = F.mascara
    def soma(m, cor, a, l, j='redondo', asp=.55, k=.97, metal=None): F.poe(m, a, j, l, 'soma'); F.pinta(m, cor, k, asp, metal)
    br = lambda m, a, l, j='redondo', cor=BRZ: soma(m, cor, a, l, j, .36, 1, 1); disc = lambda P, r: M(lambda c, p: [mo.disco(c, p, x, y, r) for x, y in P])
    ALTO, BAIXO = (.150, 1.300, 1.050, 2.440), (.150, .170, 1.050, 1.040); B_ = .13
    # the frame of oak: two stiles, three rails tenoned between them, their joints and their pegs
    F.z += .030; pecas = [((0, 0, B_, PA), 0), ((PL - B_, 0, PL, PA), 0), ((B_, 0, PL - B_, .150), 1), ((B_, 1.060, PL - B_, 1.280), 1), ((B_, 2.460, PL - B_, PA), 1)]
    for k, (b, deita) in enumerate(pecas): F.z = F.z + gp.tabua(F, R(*b), bool(deita), 7 + 5 * k, CARV)
    for b in [(B_ - .0016, 0, B_ + .0016, PA), (PL - B_ - .0016, 0, PL - B_ + .0016, PA)]: F.cava(R(*b), .0035, 'reto')
    chao = {}
    for nome, b, cor in (('alto', ALTO, VM), ('baixo', BAIXO, AZ)):  # (the frame rounds down to the sunk ground: a bead, a painted fillet, the field 1.7 cm out of the leaf's middle)
        q = R(b[0] - .020, b[1] - .020, b[2] + .020, b[3] + .020); d = F.dist(q, teto=.06); F.z = np.where(q > .5, .030 - np.interp(d, [0, .004, .014, .020, .024], [.002, -.0035, -.0035, .004, .0130]), F.z); F.pinta(q * (d > .0035) * (d < .0150), OC, .95, .55); F.pinta(q * (d > .0150) * (d < .0225), PR, .8, .6); g_ = q * (d >= .0225); F.pinta(g_, cor, 1, .6); w = np.exp(-((d - .040) / .0032) ** 4) * q; F.pinta(w, CR, .95, .55); F.z += .0012 * w; chao[nome] = q * (d > .046)
    # above: the griffin at rest upon the painted rocks, among lilies; the ground a deep red, a pale band of hills that wave behind it
    x0, x1, y0, y1 = ALTO[0] + .026, ALTO[2] - .026, ALTO[1] + .026, ALTO[3] - .026; al = chao['alto']; onda = lambda y, a, n, fa: [(x, y + a * math.sin((x - x0) / (x1 - x0) * TAU * n + fa) + a * .35 * math.sin((x - x0) / (x1 - x0) * TAU * 2 * n + 1.3 + fa)) for x in np.linspace(x0 - .02, x1 + .02, 140)]
    faixa = lambda a, b: M(lambda c, p: c.drawPath(mo.via(np.array(a + b[::-1]), True), p)) * al; colina = faixa(onda(y0 + .47, .034, 1.5, .4), onda(y0 + .86, .034, 1.5, 1.5)); F.pinta(colina, '#dcae5c', .97, .58)
    for a_, cor in ((y0 + .47, OC), (y0 + .86, AZ)): L = onda(a_, .034, 1.5, .4 if cor == OC else 1.5); soma(M(lambda c, p: c.drawPath(mo.fita(L, [.011] * 2, (0, 0)), p)) * al, CR if cor == OC else AZ, .0002, .003)
    rocha = faixa(onda(y0 - .05, .0, 1, 0), onda(y0 + .150, .010, 2.5, .9)); soma(rocha, '#c98f78', .0030, .006, 'suave', .62); [soma(M(lambda c, p, k=k: c.drawPath(mo.fita([(x, y - .028 - .034 * k) for x, y in onda(y0 + .150, .010 - .002 * k, 2.5, .9 + .5 * k)], [.0075] * 2, (0, 0)), p)) * al, (AZ, CR, VM)[k], .0004, .003) for k in range(3)]
    LI = [(x0 + .090, y0 + .13, .70, .03, 1), (x1 - .052, y0 + .13, .40, -.04, -1), (x0 + .245, y0 + .13, .98, .02, -1), (x0 + .400, y0 + .13, .80, .0, 1), (x1 - .165, y0 + .13, .94, -.02, -1)]
    for k, cor, a_, l_ in ((0, COR['verde'], .0060, .006), (1, CR, .0085, .008), (2, OC, .0050, .004)): soma(M(lambda c, p: [lirio(c, p, x, y, h * .98, g, k, s_) for x, y, h, g, s_ in LI]) * al, cor, a_, l_, 'redondo', .55)
    pe = M(lambda c, p: [lirio(c, p, x, y, h * .98, g, 1, s_) for x, y, h, g, s_ in LI]) * al; F.pinta(pe * np.exp(-((F.dist(pe, teto=.02) - .0015) / .0018) ** 2), VM, .75, .55)
    e = .715; Pg = gp.redondo(grifo(), F.px * e); gx, gy = .590, y0 + .128; fg.Cena(F).por(Pg, gx, gy, e, .044, .006, PENAS_, ref=np.percentile(Pg.h[Pg.m], 99.3)); G_ = lambda P: [(gx + a * e, gy + b * e) for a, b in P]; corpo = (F.z > .0215) * al
    # (what the brush adds: the ring of the eye, the barbs of the plumes, the red line that says the muscles, flowers of the collar, the paws' lines)
    F.pinta(M(lambda c, p: mo.disco(c, p, *G_([(.312, .628)])[0], .0150)) * corpo, VM, 1, .4, 0); F.pinta(M(lambda c, p: mo.disco(c, p, *G_([(.312, .628)])[0], .0112)) * corpo, CR, 1, .35, 0); F.pinta(M(lambda c, p: mo.disco(c, p, *G_([(.3135, .628)])[0], .0062)) * corpo, PR, 1, .12, 0)
    li = M(lambda c, p: [c.drawPath(mo.fita(G_(f.suave(P, 24)), [.0010, .0046, .0010], (1, 1)), p) for P in MUSCULOS]) * corpo; F.pinta(li, '#9a4a2c', .85, .5, 0); F.cava(li, .0012, 'redondo', .002)
    F.pinta(M(lambda c, p: c.drawPath(mo.via(np.array(G_([(.120, .465), (.205, .420), (.262, .408), (.340, .435), (.350, .530), (.120, .530)])), True), p)) * corpo * (np.abs(F.c - rv.lin(rv.hexa('#efe0bd'))).sum(-1) < .35), AZ, 1, .5, 0)
    es = M(lambda c, p: [c.drawPath(mo.fita(G_(mo.bez((x, y + .020), (x + .012, y - .004), (x + .026, y - .004), (x + .036, y + .020), 8)), [.0022] * 2), p) for j in range(5) for i in range(4 - j % 2) for x, y in [(.192 + .031 * i + .0155 * (j % 2) + .010 * j, .440 + .020 * j)]]) * corpo * (np.abs(F.c - rv.lin(rv.hexa(AZ))).sum(-1) < .16); F.pinta(es, CR, .85, .5, 0)
    # (a collar where the blue feathers end; the coat's short hair, brushed along the back and the haunch)
    co_ = M(lambda c, p: c.drawPath(mo.fita(G_(f.suave([(.160, .452), (.205, .420), (.262, .408), (.330, .432)], 24)), [.0230] * 2, (0, 0)), p)) * corpo * (np.abs(F.c - rv.lin(rv.hexa(COR['verde']))).sum(-1) > .1); soma(co_, OC, .0030, .004); soma(M(lambda c, p: c.drawPath(mo.fita(G_(f.suave([(.160, .452), (.205, .420), (.262, .408), (.330, .432)], 24)), [.0125] * 2, (0, 0)), p)) * co_, VM, .0010, .003)
    pel = M(lambda c, p: [c.drawPath(mo.fita(G_([(x, y), (x - .012, y - .014), (x - .030, y - .021)]), [.0034, .0030, .0006], (1, 1)), p) for j in range(3) for u_ in np.linspace(0, 1, 26 - 4 * j) for x, y in [(lambda q: (q[0] + .010 * (j % 2), q[1] - .010 - .026 * j))(np.array(mo.bez((-.360, .300), (-.250, .355), (-.060, .305), (.120, .372), 60))[int(u_ * 59)])]]) * corpo * (1 - co_); F.pinta(pel, '#b0663c', .62, .5, 0)
    # below: the sea as running spirals — two rows hand in hand, and over them the waves that break
    x0, x1, y0 = BAIXO[0] + .026, BAIXO[2] - .026, BAIXO[1] + .026; bx = chao['baixo']; L = x1 - x0; desl = lambda c, dx, dy, fn: (c.save(), c.translate(float(dx), float(dy)), fn(c), c.restore())
    for k, (a, b, dx) in enumerate(((.026, .262, 0), (.290, .526, L / 8))):
        m = M(lambda c, p: desl(c, x0 + dx, y0, lambda q: mo.espirais(q, p, L, a, b, 4, .0165, 1.75))) * bx; soma(m, CR, .0115, .008, 'redondo'); ey = [(x0 + dx + L / 4 * (i + .5), y0 + (a + b) / 2) for i in range(-1, 5)]; soma(disc(ey, .0200) * bx, VM, .0120, .010); soma(disc(ey, .0080) * bx, OC, .0040, .006); tr = [(x0 + dx + L / 4 * i, y0 + yy) for i in range(-1, 6) for yy in (a + .012, b - .012)]; soma(disc(tr, .0068) * bx * (m < .1), OC, .0040, .005)
    for a in (.276, .541): soma(R(x0, y0 + a - .0050, x1, y0 + a + .0050) * bx, OC, .0045, .005)
    m = M(lambda c, p: desl(c, x0, y0, lambda q: mo.onda(q, p, L, .560, .800, 4, .30))) * bx; soma(m, CR, .0125, .012, 'suave'); F.pinta(m * (F.dist(m, teto=.03) > .0062), '#5f9fb4', .92, .5); soma(disc([(x0 + L / 4 * (i + .16), y0 + .775 - .012 * (i % 2)) for i in range(5)], .0085) * bx * (m < .1), CR, .0045, .006)
    # the bronze: flowers at the corners of the frame, round bosses along it, the horn by the free edge
    ros = [(x, y) for x in (.065, PL - .065) for y in (.075, 2.530)] + [(.065, 1.170)]; br(disc(ros, .0430), .0060, .006, 'suave'); [br(M(lambda c, p: [mo.roseta(c, p, x, y, .0390, 12, 0, q) for x, y in ros]), a, .005, 'redondo', cor) for q, a, cor in ((0, .0060, BRC),)]; br(disc(ros, .0110), .0075, .010, 'redondo', OU)
    pt = [(x, y) for x in (.065, PL - .065) for y in (*np.linspace(.215, .985, 6), *np.linspace(1.355, 2.385, 8))] + [(x, y) for x in np.linspace(.215, .985, 6) for y in (.075, 2.530)] + [(x, 1.170) for x in np.linspace(.215, .910, 6)]; br(disc(pt, .0205), .0030, .004, 'suave'); br(disc(pt, .0155), .0110, .0155, 'redondo', BRC)
    X, Y = PL - .068, 1.045; pl = M(lambda c, p: c.drawRoundRect(skia.Rect.MakeLTRB(X - .048, Y - .012, X + .048, Y + .285), .024, .024, p)); F.z = np.where(pl > .5, .0330, F.z); br(pl, .0035, .005, 'chanfro'); Ph = gp.redondo(alca_chifre(), F.px); fg.Cena(F).por(Ph, X, Y, 1, .034, .004, {'chifre': (BRC, 1, .28, 1), 'anel': (OU, 1, .28, 1), 'soquete': (BRZ, 1, .34, 1)}, ref=Ph.h[Ph.m].max()); F.z = np.minimum(F.z, .099)
    # time: the paint uneven and worn on what stands out, dust in the hollows, wax on the oak where hands push it
    n = rv.ruido(F.ny, F.nx, .06 * F.px, 72, 4, wx=False, wy=False); n1 = rv.ruido(F.ny, F.nx, .012 * F.px, 73, 3, wx=False, wy=False); F.c *= (1 + .14 * n + .06 * n1)[..., None]; F.r = np.clip(F.r + .07 * n, .06, 1); fu = F.fundos(.012); F.c *= (1 - .60 * fu)[..., None]; F.r = np.clip(F.r + fu * .25, .05, 1); qu = F.quinas(.004); gas = np.clip(qu * 1.2 - .55 - .5 * n1, 0, .8) * (1 - F.m); F.c += (rv.lin(rv.hexa('#b99468')) - F.c) * (gas * .55)[..., None]; F.c += (np.minimum(F.c * 1.5, 1) - F.c) * (qu * .35)[..., None]; F.pinta(np.clip(fu * 1.3 - .7, 0, .35) * F.m, '#4f6f5c', .45)
    mp = mapas(F, .008); uv = (.5 / 512, .5 / PH, (PW - .5) / 512, 1 - .5 / PH); perto_ = pano_(F, .008, .014, uv, None, 3000, meio=False); g = tuple(np.concatenate([np.asarray(I), np.repeat(np.asarray(I)[:, -1:], 512 - PW, 1)], 1) for I in mp); guarda('porta', dict(porta=dict(t=g)), {'folha-dentro': dict(lods=[perto_, longe(perto_, 520)], anc=dict(argola=(X, 1.18, .085)))})


if __name__ == '__main__':
    A.main()
