# romano_b: «a aula do mármore» (planos/vitrine.md §10), the second sculptor's bench — the statues, the fires and the furniture of the
# Roman hall: the lion of green basalt with its paw on the golden sphere, Victory and the trophy, the niche, the eagle in its wreath, the
# bronzes, the court's seats and table, the leaf of the inner doors. Writes js/nobre-romano-4.js.
#   VENV/bin/python arte/nobre/povos/romano_b.py leao [marmores bronze moveis porta] [ver] [tinta] | pacote
import copy, math, os, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(AQUI), AQUI]
import numpy as np
from scipy import ndimage as nd
import forma as f, tinta as t
from forma import Peca, le_img, mat, rot_x, rot_y, rot_z, tira, u, v3
from cores import ROMANO as C_
from atelie import Atelie
import grego as gr  # (the first workshop's shapes any bench may use: a paw, a carved head, a wing, a mitred moulding, coals)

A = Atelie('romano', herois=('leao', 'porta'), Q=dict(leao=dict(a=36, n=46, o=40), porta=dict(a=46, n=66, o=36), bronze=dict(a=36, n=62, o=38)), Q0=dict(a=36, n=44, o=38), sufixo='-4')  # (the metal shows every block of a hard-pressed normal map; the stone does not)
feito, assado, guarda = A.feito, A.assado, A.guarda; TAU = 2 * math.pi; PI = math.pi
E = lambda c, r, k=0.0, R=None: u(f.Ellipsoid(v3(*c), r, R), k)
K2 = lambda a, b, ra, rb, k=0.0: u(f.RoundCone(v3(*a), v3(*b), ra, rb), k)
T_ = lambda p, r, k=0.0, **q: u(f.Tubo(p, r, **q), k)
on = lambda y, a, b: (y > a) & (y < b)
fx = lambda y, a, b: np.clip((y - a) / (b - a), 0, 1)
S2 = (1, -1)


# ------------------------------ the lion of basalt ------------------------------
CARA = mat(rot_y(.50) @ rot_x(.10), (.045, 1.085, .640), .98)  # (the head's own frame in the beast's: turned to the one who comes in)
BOLA = (.165, .150, .715, .150)                                  # (the sphere: x, y, z, radius)


def _cabeca(h=.0030):
    """A lion's head, .42 from the nape to the nose, its mouth a little open: the long straight nose, the square muzzle, small deep eyes under a heavy brow. +Z its nose."""
    H = [E((0, .020, -.010), (.112, .100, .135), 0), T_([(0, .075, .070), (0, .052, .150), (0, .022, .225), (0, .006, .268)], [.058, .045, .036, .029], .03), E((0, .070, .095), (.078, .046, .062), .03)]
    for s in S2:
        H += [E((.080 * s, -.022, .060), (.050, .062, .088), .035), T_([(.022 * s, .060, .120), (.026 * s, .030, .190), (.026 * s, .010, .255)], [.028, .023, .0205], .014), E((.084 * s, .046, .088), (.030, .032, .046), .022)]   # (cheek; the nose's two edges)
        H += [E((.041 * s, -.040, .222), (.045, .042, .062), .020), E((.034 * s, -.046, .262), (.034, .033, .030), .014)]                                                      # (the muzzle's cushions)
        H += [E((.054 * s, .004, .160), (.034, .032, .050), .022)]
        H += [T_([(.052 * s, -.030, .165), (.088 * s, -.024, .110), (.112 * s, -.010, .045)], [.020, .026, .030], .025)]
        H += [T_([(.014 * s, .084, .150), (.040 * s, .0795, .152), (.074 * s, .072, .124), (.098 * s, .050, .085)], [.012, .0165, .0150, .007], .022)]                             # (the brow)
        H += [tira(f.Ellipsoid(v3(.062 * s, .044, .156), (.027, .0135, .027), rot_z(-.24 * s) @ rot_y(.5 * s)), .011)]
        c = v3(.0590 * s, .0435, .1200); r = .0240; no = lambda dx, dy, e=0.0: c + f.nrm(np.array([(dx + .010) * s, dy, math.sqrt(max(4e-5, r * r - dx * dx - dy * dy))])) * (r + e)
        H += [u(f.Sphere(c, r), .002), T_([no(-.022, -.0075), no(-.010, .0080), no(.004, .0105), no(.018, .0040)], [.0032, .0060, .0068, .0045], .003), T_([no(-.022, -.0085), no(-.006, -.0110), no(.010, -.0085), no(.019, .0020)], [.0028, .0040, .0042, .0036], .003)]
        H += [tira(f.Tubo([no(-.021, -.008, .001), no(-.024, -.018, .004), (.030 * s, .000, .176)], [.0026, .0032, .0016]), .008)]                                                # (the tear's line)
        H += [tira(f.Tubo([(.0095 * s, -.004, .302), (.0215 * s, -.002, .296), (.0335 * s, .008, .274)], [.0050, .0082, .0040]), .0025)]                                               # (nostril)
        for k in range(3): H += [tira(f.Tubo([(.050 * s, .030 - k * .016, .200 + k * .010), (.066 * s, .008 - k * .012, .196 + k * .010)], [.0045, .0015]), .009)]               # (the snarl's folds)
    H += [E((0, .010, .282), (.033, .0175, .018), .006), E((0, -.004, .288), (.017, .014, .013), .005), tira(f.Tubo([(0, .124, .100), (0, .108, .135), (0, .086, .165)], [.002, .0050, .002]), .016), tira(f.Tubo([(0, -.012, .306), (0, -.060, .292)], .0040), .005)]
    # the jaw, dropped; the mouth cut deep between; its teeth and its tongue
    J = [K2((0, -.098, .040), (0, -.142, .195), .062, .036, 0), E((0, -.150, .222), (.036, .026, .028), .018)]
    for s in S2: J += [T_([(.090 * s, -.048, .040), (.070 * s, -.108, .100), (.030 * s, -.138, .200)], [.030, .027, .024], .02)]
    H += [_k(q, .020) if i == 0 else q for i, q in enumerate(J)]
    H += [tira(f.Movido([E((0, 0, 0), (.055, .0215, .100), 0)], mat(rot_x(.30), (0, -.094, .200))), .010)]
    for s in S2: H += [tira(f.Tubo([(.050 * s, -.084, .220), (.074 * s, -.080, .170), (.086 * s, -.066, .125)], [.013, .011, .003]), .006)]
    for s in S2:
        H += [K2((.0290 * s, -.066, .262), (.0285 * s, -.103, .262), .0092, .0022, .002), K2((.0265 * s, -.128, .236), (.0275 * s, -.094, .246), .0080, .0022, .002)]
        for k in range(3): H += [E(((.0050 + .0082 * k) * s, -.078 + .002 * k, .272 - .002 * k), (.0046, .0075, .0045), .001), E(((.0045 + .0068 * k) * s, -.121, .243 - .002 * k), (.0038, .0070, .0040), .001)]
        for k in range(3): H += [E(((.046 + .004 * k) * s, -.079 + .003 * k, .222 - .022 * k), (.0065, .012, .0095), .002)]
    H += [T_([(0, -.128, .10), (0, -.112, .170), (0, -.116, .222)], [.026, .026, .016], .004, achata=((0, 1, 0), .5))]
    P0 = [q for q in H if q.op == 'u']
    for s in S2:
        for k in range(4): H.append(tira(f.Tubo(f.na_pele(P0, [((.028 + .004 * k) * s, -.030 - .013 * k, .30), (.056 * s, -.030 - .014 * k, .275), (.078 * s, -.028 - .014 * k, .225)], .0006), [.0014, .0032, .0012]), .004))   # (the whiskers' rows)
    m = f.barro(H, h, it=2)
    or_ = []
    for s in S2: R = rot_z(-.55 * s) @ rot_y(.35 * s); or_ += [E((.108 * s, .112, -.030), (.045, .050, .024), 0, R), tira(f.Ellipsoid(v3(.112 * s, .112, -.004), (.030, .034, .024), R), .008)]
    return m, f.barro(or_, h, it=2)


def _k(p, k): p.k = k; return p


def _leao(h=.0045):
    """The lion standing, 1.27 to its crown: the weight on three legs, the fourth on the sphere, its flank drawn, its head turned to who comes. y 0 under the paws, +Z its way."""
    P = []; bx, by, bz, br = BOLA
    P += [E((0, .705, .330), (.170, .235, .220), 0, rot_x(.18)), E((0, .700, .050), (.168, .195, .330), .07), E((0, .735, -.290), (.128, .140, .220), .08), E((0, .745, -.500), (.150, .158, .170), .07)]
    P += [T_([(0, .885, .260), (0, .872, .050), (0, .850, -.250), (0, .868, -.470), (0, .800, -.640)], [.050, .045, .042, .046, .045], .05), E((0, .875, .400), (.125, .165, .165), .08)]
    P += [T_([(0, .520, .270), (0, .530, .040), (0, .600, -.240)], [.070, .072, .050], .06)]
    # hind legs: one under the body, one drawn back
    for s, z0, z1 in ((1, -.500, -.640), (-1, -.420, -.480)):
        kn = z0 + .150; P += [E((.105 * s, .640, z0 - .015), (.085, .210, .155), .05, rot_x(-.22)), E((.128 * s, .505, kn - .045), (.066, .120, .098), .035, rot_x(-.5))]
        P += [T_([(.125 * s, .470, kn - .040), (.134 * s, .360, (kn + z1) / 2 - .015), (.138 * s, .262, z1 - .035)], [.076, .050, .036], .03), T_([(.120 * s, .440, kn - .110), (.134 * s, .330, z1 + .005), (.138 * s, .268, z1 - .062)], [.034, .022, .024], .022)]
        P += [E((.138 * s, .258, z1 - .055), (.033, .040, .040), .02), T_([(.138 * s, .250, z1 - .042), (.140 * s, .140, z1 - .012), (.142 * s, .070, z1 + .030)], [.037, .036, .042], .02)] + _pata((.143 * s, 0, z1 + .040), 1.0)
    # the fore leg that bears; the one that holds the world
    P += [E((-.130, .720, .345), (.082, .200, .135), .045, rot_x(.12)), E((-.142, .545, .285), (.062, .095, .085), .04), T_([(-.140, .600, .330), (-.146, .430, .330), (-.146, .260, .335), (-.146, .110, .350)], [.078, .061, .045, .045], .035), E((-.146, .232, .342), (.047, .042, .044), .02), T_([(-.146, .520, .235), (-.147, .390, .272), (-.146, .270, .298)], [.030, .025, .015], .02)] + _pata((-.146, 0, .345), 1.06)
    P += [E((.132, .720, .360), (.082, .195, .135), .045, rot_x(-.05)), E((.148, .575, .400), (.064, .092, .085), .04), T_([(.140, .620, .370), (.154, .545, .470), (.158, .465, .580), (.162, .400, .660)], [.078, .064, .050, .044], .035), E((.161, .418, .640), (.045, .042, .046), .02), T_([(.150, .520, .375), (.158, .450, .490), (.160, .400, .600)], [.028, .024, .014], .02)]
    pt = f.Movido(_pata((0, 0, 0), 1.0), mat(rot_x(.42), (.163, .287, .655))); P.append(_k(pt, .025))
    # the tail: down, and round upon the stone
    P += [T_([(0, .820, -.620), (.010, .720, -.735), (.020, .540, -.775), (.040, .330, -.790), (.080, .150, -.785), (.160, .075, -.740)], [.046, .036, .030, .026, .025, .026], .03)]
    corpo = f.barro(P, h, it=5, pad=.03); V = corpo.V; N = corpo.normais(); ax, y, z = np.abs(V[:, 0]), V[:, 1], V[:, 2]; lado = f.passo(.25, .7, np.abs(N[:, 0]))
    # under the skin: the ribs, the belly's fold before the thigh, the veins of the belly and the fore leg, the shoulder's blade
    q = (z + .30 * (y - .70)) / .068; d = (np.abs(np.cos(q * PI)) ** 1.5 - .45) * .0062 * np.exp(-(((y - .69) / .14) ** 4 + ((z - .02) / .19) ** 4)) * lado
    linha = lambda pts: np.interp(y, [p_[0] for p_ in pts], [p_[1] for p_ in pts])
    for k in range(3): d = d - .0052 * np.exp(-((z - linha([(.50, -.20), (.62, -.255), (.76, -.300)]) - k * .030) / .0085) ** 2) * f.passo(.53, .58, y) * f.passo(.79, .72, y) * lado
    d = d - .0050 * np.exp(-((z - linha([(.55, .205), (.70, .190), (.84, .235)])) / .012) ** 2) * f.passo(.52, .60, y) * f.passo(.88, .80, y) * lado * (z < .4)
    for a_, w_ in ((.0, .0042), (.030, .0030)): d = d + w_ * np.exp(-((y - .600 - a_ - .028 * np.sin(z * 17 + 40 * a_)) / .0055) ** 2) * f.passo(-.20, -.10, z) * f.passo(.24, .16, z) * lado
    d = d + .0035 * np.exp(-((z - linha([(.24, .372), (.36, .352), (.50, .372)]) - .010 * np.sin(y * 45)) / .0055) ** 2) * on(y, .24, .52) * (V[:, 0] < 0) * lado * (z > .2)
    d = d + .0032 * np.exp(-((z - linha([(.30, -.455), (.42, -.405), (.60, -.400)]) - .012 * np.sin(y * 38)) / .0055) ** 2) * on(y, .32, .60) * (V[:, 0] < 0) * lado * (z < -.2); corpo = corpo.desloca(d)
    cb, or_ = _cabeca(h * .68); cb, or_ = cb.move(CARA), or_.move(CARA)
    # the mane: a mass, great flames of hair in three coats, a ruff round the face
    c0 = CARA[:3, 3]; R = CARA[:3, :3] / .98; ax_ = lambda V: (V - c0) @ R; B0 = lambda c, r, k=0.0: E(tuple(R @ np.array(c) + c0), r, k, R)
    J = [B0((0, .010, -.055), (.190, .200, .135)), B0((0, -.120, .000), (.165, .150, .120), .05), E((.010, .960, .440), (.205, .235, .200), .07), E((0, .770, .420), (.200, .225, .165), .08), E((0, .900, .240), (.170, .160, .210), .08), T_([(0, .905, .260), (0, .885, .060)], [.120, .060], .06)]
    base = f.barro(J, .010, it=1); ro = lambda V: np.hypot(ax_(V)[:, 0] / .128, (ax_(V)[:, 1] + .020) / .138)
    def onde(V): q = ax_(V); return ((ro(V) > .95) | (q[:, 2] < .035)) & (V[:, 1] > .575)
    def rumo(V):
        q = ax_(V); w = f.passo(-.16, .02, q[:, 2])[:, None]; rd = f.nrm(np.stack([q[:, 0], q[:, 1] + .02, 0 * q[:, 0]], 1)) @ R.T; frente = rd * .9 + v3(0, -.55, -.38); tras = np.stack([V[:, 0] * 2.2, -.95 + 0 * V[:, 0], -.80 + 0 * V[:, 0]], 1); al = f.passo(.03, .13, q[:, 1])[:, None]
        g = frente * w + tras * (1 - w) + (R @ v3(0, .75, -.85)) * al * w; return g + np.stack([np.sin(V[:, 1] * 17 + V[:, 2] * 13) * .55, 0 * V[:, 0], np.sin(V[:, 0] * 19 + V[:, 1] * 15) * .35], 1)
    lo = lambda V: f.passo(.14, .40, np.linalg.norm(V - c0, axis=1)); m2 = lambda e: f.Malha(base.V + base.normais() * e, base.F)
    ls = f.juba(base, onde, rumo, .072, lambda V: .22 + .05 * lo(V), .105, .046, semente=5, ponta=.85, onda=.26)
    ls += f.juba(m2(.016), onde, rumo, lambda V: .052 + .024 * lo(V), lambda V: .150 + .080 * lo(V), lambda V: .070 + .024 * lo(V), lambda V: .036 + .012 * lo(V), semente=8, ponta=.75, onda=.24)
    ls += f.juba(m2(.020), lambda V: onde(V) & (ro(V) < 1.40) & (ax_(V)[:, 2] > .0), rumo, .036, .125, .050, .028, semente=11, ponta=.6, onda=.2)
    tu = f.barro([K2((.150, .078, -.745), (.235, .062, -.700), .030, .048), K2((.235, .062, -.700), (.300, .040, -.630), .048, .014, .02)], .008, it=1); ls += f.juba(tu, lambda V: V[:, 0] < .27, lambda V: np.broadcast_to(v3(.8, -.05, .6), V.shape), .024, .120, .040, .018, semente=2, ponta=.5)
    return corpo, f.junta(cb, or_), f.junta(base, tu), ls


def _pata(c, e=1.0):
    """A great cat's paw standing flat, its toes to +Z: prims."""
    x0, y0, z0 = c; P = [E((x0, y0 + .050 * e, z0 + .035 * e), (.058 * e, .050 * e, .085 * e), .03)]
    for k in (-1.5, -.5, .5, 1.5):
        x = x0 + k * .0325 * e; z = z0 + (.098 + (.022 if abs(k) < 1 else 0)) * e; P += [E((x, y0 + .040 * e, z), (.0205 * e, .036 * e, .046 * e), .009), E((x, y0 + .024 * e, z + .032 * e), (.0185 * e, .024 * e, .027 * e), .007), K2((x, y0 + .026 * e, z + .052 * e), (x, y0 + .004 * e, z + .068 * e), .0078 * e, .0028 * e, .003)]
    for k in (-1, 0, 1): x = x0 + k * .0325 * e; P += [tira(f.Tubo([(x, y0 + .088 * e, z0 + .060 * e), (x, y0 + .062 * e, z0 + .125 * e), (x, y0 + .008 * e, z0 + .150 * e)], .0045 * e), .009)]
    return P


# ------------------------------ ornaments the hall repeats ------------------------------
def _folhinhas(H, x, y, L, passo_, comp, larg, abre, alto=1.0, lados=(0, 1, -1)):
    """Laurel leaves along the line L [(x, y)], lapped like scales, in threes: over H, their points toward the line's end. → H, where leaves are."""
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(L, axis=0).T))]); M = np.zeros_like(H)
    for q in np.arange(d[-1] - comp * .55, -comp * .3, -passo_):
        px, py = np.interp(q, d, L[:, 0]), np.interp(q, d, L[:, 1]); e = 1e-3; tx, ty = np.interp(q + e, d, L[:, 0]) - np.interp(q - e, d, L[:, 0]), np.interp(q + e, d, L[:, 1]) - np.interp(q - e, d, L[:, 1]); a0 = math.atan2(tx, ty)
        for l in lados[::-1] if lados[0] == 0 else lados:
            b = max(0, int((min(y[0, 0], 9) - py - comp * 1.2) / abs(y[1, 0] - y[0, 0]))); c = int((y[0, 0] - py + comp * 1.2) / abs(y[1, 0] - y[0, 0])) + 1; sl = slice(max(0, b), max(0, c)); di, ti, bi = f._petala(x[sl], y[sl], px + l * larg * .30 * math.cos(a0), py - l * larg * .30 * math.sin(a0), a0 + l * abre, comp, larg, .46)
            k = f.domo(di, larg * .30) * (.62 + .30 * ti) + np.exp(-(bi / (larg * .07)) ** 2) * .10 * (di > 0); H[sl] = np.where(di > 0, k * alto, H[sl]); M[sl] = np.where(di > 0, 1 - np.exp(-(bi / (larg * .06)) ** 2) * .5 * (ti < .85), M[sl])
    return H, M


def festao(w=768, h=340, asp=2.26):
    """A swag of laurel between two rosettes, bound in the middle, its ribbons hanging from the nails: one repeat. → height 0..1, the leaves, the gilded."""
    x, y = f._xy(w, h, asp); H = np.zeros((h, w)); fo = np.zeros((h, w)); ou = np.zeros((h, w)); c = asp / 2
    fita = 0
    for sx in (0, asp):
        for sg in (1, -1): L = f.suave([(sx + sg * .02, .80), (sx + sg * .085, .60), (sx + sg * .045, .40), (sx + sg * .115, .20), (sx + sg * .075, .06)], 50); fita = np.maximum(fita, f.risco(x, y, L, np.linspace(.022, .034, 50)) * (.55 + .25 * np.cos((y * 9 + sg) * 2)))
    H = np.maximum(H, fita * .5); ou = np.where(fita > .15, 1, ou); m = (c - .06); t_ = np.linspace(0, 1, 90); Lx = .055 + t_ * (c - .055); Ly = .80 - .52 * np.sin(t_ * PI / 2) ** 1.25
    for sg in (0, 1):
        X = x if sg == 0 else asp - x; G = np.zeros((h, w)); G, M = _folhinhas(G, X if sg == 0 else X[:, ::-1], y, np.stack([Lx, Ly], 1), .078, .185, .092, .62)
        if sg: G, M = G[:, ::-1], M[:, ::-1]
        k = G > .02; H = np.where(k, .28 + .62 * G, H); fo = np.where(k, M, fo); ou = np.where(k, 0, ou)
    for bx, by in ((-.13, .305), (.13, .305), (-.33, .40), (.33, .40), (-.55, .53), (.55, .53)):
        for dx, dy in ((0, .035), (.032, -.012), (-.030, -.014)): q = f.domo(.026 - np.hypot(x - c - bx - dx, y - by - dy), .026); H = np.where(q > 0, np.maximum(H, .62 + .38 * q), H); ou = np.where(q > .05, 1, ou); fo = np.where(q > .05, 0, fo)
    d = f.domo(np.minimum(.045 - np.abs(x - c), .125 - np.abs(y - .285)), .045); H = np.where(d > 0, .75 + .2 * d + .05 * np.sin(y * 130), H); ou = np.where(d > .02, 1, ou); fo = np.where(d > .02, 0, fo)
    R = f.roseta(256, 256, 8, 2)
    for sx in (0, asp): r = le_img(R, x - sx + .115, y - .82 + .115, .23, .23, False) * (np.abs(x - sx) < .115) * (np.abs(y - .82) < .115); H = np.where(r > .03, .35 + .65 * r, H); ou = np.where(r > .05, 1, ou); fo = np.where(r > .05, 0, fo)
    return H.astype(np.float32), fo.astype(np.float32), ou.astype(np.float32)


def louros(w=256, h=256):
    """A torus of lapped laurel leaves: one repeat, square, their points along +x."""
    x, y = f._xy(w, h, 1.0); H = np.zeros((h, w))
    for k in np.arange(1.75, -1.0, -.25):
        for j, y0 in enumerate((.0, .5, 1.0) if int(round(k * 4)) % 2 else (.25, .75)): d, q, b = f._petala(x, y, k - .45, y0, PI / 2, .62, .46, .46); H = np.where(d > 0, f.domo(d, .12) * (.5 + .45 * q) + np.exp(-(b / .022) ** 2) * .10, H)
    return H.astype(np.float32)


volta = gr.volta


# ------------------------------ the statue on its block ------------------------------
def _pedestal(h):
    """The block under it, .90 × 1.80: a torus of laurel at its foot, swags of gilded laurel on porphyry, a crown of leaf and dart. A corner (in four mirrors), a length, the top."""
    q = .45; pr = [('p', 0, 0), ('p', 0, .050), ('p', -.004, .053), ('r', -.004, .097, .5, 4), ('p', -.012, .100), ('c', -.036, .128, .1, 3), ('p', -.036, .134), ('p', -.042, .137), ('p', -.042, h - .088), ('p', -.036, h - .085), ('p', -.036, h - .078), ('r', -.006, h - .042, .15, 4), ('p', -.004, h - .038), ('p', 0, h - .036), ('p', 0, h)]
    FE = festao(); LO = louros(); FO = f.folhas_agua(256, 256, .7); y0, y1 = .150, h - .098
    def rel(x, L, y, r):
        X = x; H = le_img(FE[0], X, fx(y, y0, y1), q, 1.0) * on(y, y0, y1); fo = le_img(FE[1], X, fx(y, y0, y1), q, 1.0) * on(y, y0, y1); ou = le_img(FE[2], X, fx(y, y0, y1), q, 1.0) * on(y, y0, y1); k = on(y, .137, h - .088); d = np.where(k, H * .020 - .006, 0); fd = k * (H < .04)
        fi = np.maximum(f.domo(.0042 - np.abs(y - .143), .0042), f.domo(.0042 - np.abs(y - h + .092), .0042)); d = d + fi * .0045; ou = np.maximum(ou, f.passo(.1, .4, fi)); X2 = np.abs(x - q / 2); k = on(y, .054, .096); hh = le_img(LO, X2 + .018, fx(y, .054, .096) * 1.0, .0375, 1.0) * k; d = d + hh * .0060; k = on(y, h - .0775, h - .0425); hf = le_img(FO, x, fx(y, h - .0775, h - .0425), .0375, 1.0) * k; d = d + hf * .0068
        return d, dict(ouro=ou, louro=np.maximum(fo, 0), porf=fd.astype(float), fundo=np.where(k, f.passo(.2, .08, hf), 0))
    k = dict(h=.0020, passo_=.0022, tol=.012); me = volta(q, q, pr, (0,), rel, retas={(0, 0), (0, 1)}, **k); ca = volta(q, q, pr, (0, 3), rel, retas={(0, 1), (3, 0)}, **k); D = lambda x, z: np.diag([x, 1., z, 1.])
    T = lambda x, z, a_=0.0: mat(rot_y(a_), (x, 0, z)); tp = f.placa(.90, 1.80, 150, 300).r(rot_x(-PI / 2)).t(0, h, 0); tl = f.placa(.90, 1.80, 2, 2).r(rot_x(-PI / 2)).t(0, h, 0)
    return [('ped-meio', *me, [T(s_ * (.45 - q / 2), z, s_ * PI / 2) for s_ in S2 for z in (-.225, .225)], 1.0), ('ped-canto', *ca, [D(a, b) @ T(.45 - q / 2, .90 - q / 2) for a in S2 for b in S2], 1.0), ('ped-topo', tp, tl, None, .30)]


def _estatua(tam):
    c, k, b, ls = _leao(.0036); hp = .44; P = f.Malha.marca; bicho = f.junta(P(c, juba=0), P(k, juba=0), P(f.junta(b, *ls), juba=1)).t(0, hp - .003, -.02); cz = CARA[:3, 3] + [0, hp, -.02]
    lv = f.leve_de(bicho, 9000, .0070, angulo=64, peso=lambda V: np.where((np.linalg.norm(V - cz - [.10, -.02, .12], axis=1) < .19), .22, np.where(V[:, 1] < hp + .50, .30, np.where(V[:, 1] > hp + .80, .55, 1.0))))
    i = f.ilhas(lv.uv, lv.tri()); co = np.stack([np.bincount(i, lv.V[:, j]) for j in range(3)], 1) / np.maximum(np.bincount(i), 1)[:, None]; q = (co - cz) @ (CARA[:3, :3] / .98); face = (np.linalg.norm(q - [0, -.03, .16], axis=1) < .19) & (q[:, 2] > .02); lv.uv = lv.uv * np.where(face, 1.8, 1.0)[i][:, None]  # (the face, where the eye rests: its picture finer)
    p = [Peca('leao', bicho, lv, id=1, gaiola=.024)]; x, y, z, r = BOLA; M = mat(t=(x, y + hp, z - .02))
    def zod(U, V, an, Y): fa = np.exp(-((Y * .80 + np.sin(an) * r * .55) / .013) ** 4); b_ = f.domo(.0035 - np.abs(np.abs(Y * .80 + np.sin(an) * r * .55) - .0165), .0035); est = f.passo(.0055, .0040, np.hypot(((an * 11 / TAU) % 1 - .5) * TAU * r / 11, Y * .80 + np.sin(an) * r * .55)); return b_ * .0032 + est * .003, dict(ouro=1)
    th = np.linspace(-PI / 2, PI / 2, 260); al = f.torno(np.stack([np.maximum(np.cos(th), 1e-4) * r, np.sin(th) * r], 1), 620, zod); th = np.linspace(-PI / 2, PI / 2, 12); p.append(Peca('bola', al.move(M), f.torno_leve(np.stack([np.maximum(np.cos(th), 0) * r, np.sin(th) * r], 1), 30, quina=60).move(M), id=3, gaiola=.010, peso=1.1))
    for n, a_, l_, M_, pe_ in _pedestal(hp):
        q = Peca(n, a_, l_, M_, id=2, gaiola=.020, peso=pe_); p.append(q)
        if getattr(l_, 'longe', None) is not None: q.de_longe(l_.longe)
    dens = f.empacota(p, tam, 6); print('  leao: densidade %.0f pontos/m, %d tri' % (dens, sum(len(q.leve.tri()) * len(q.vezes) for q in p)), {q.nome: len(q.leve.tri()) * len(q.vezes) for q in p}, 'topo %.2f' % bicho.V[:, 1].max(), flush=True); return p, f.grava(p, tam, ('juba', 'ouro', 'louro', 'porf', 'fundo'), ao_longe=.6, ao_perto=.04), dens


@feito
def leao(tam=1024):
    p, m, dens = assado('leao', lambda: _estatua(tam)); T = t.Tela(m, dens); I = T.id(1); ou, lo, po, fu = T['ouro'], T['louro'], T['porf'], T['fundo']
    T.poe(t.marmore(T, C_['marmore'], '#8d8478', .7, .30, .26, .55)); T.poe(t.tinta_terra(T, C_['porfiro'], .50, .08, C_['marmore']), np.maximum(po, fu) * T.id(2))
    # (the grey stone of the quarries, «bigio», warm and light enough to be read against the dark of the aisles: dark in the hollows, pale where the hand polished it, a fine dust of lighter grains; between the locks the chisel's dull stone)
    g = t.ruido(T.P, .012, 5, 3); n = t.ruido(T.P, .20, 8, 4); ba = t.mist(t.lin('#6f675c'), t.lin('#a79c89'), .30 + .55 * n); ba = ba * (.86 + .34 * f.passo(.62, .82, g))[..., None]; T.poe((ba, .40 + .14 * n + .22 * f.passo(.45, .85, T.fundo), 0.0, 0.0), I); ju = f.passo(.35, .8, T['juba']) * I; T.cor = T.cor * (1 - .30 * (ju * f.passo(.3, .8, T.fundo))[..., None]); T.cor = T.cor * (1 + .75 * (I * T.aresta)[..., None])
    T.suja('#2c2118', .85, .15, T.id(2)); T.gasta(.35, 1.10); T.poe(t.ouro(T, rug=.30, falha=.02), np.maximum(ou * T.id(2), lo * T.id(2))); T.cor = T.cor * (1 - .35 * (lo * T.id(2) * f.passo(.4, .9, T.fundo))[..., None]); T.poe(t.ouro(T, rug=.26, falha=.012), T.id(3))
    # (the eyes set in: ivory, amber, a black pupil; the teeth ivory)
    R = CARA[:3, :3] / .98; q = (T.P - np.float32(CARA[:3, 3] + [0, .437, -.02])) @ np.float32(R) / .98; a = np.abs(q[..., 0]); dz = np.stack([a - .0590, q[..., 1] - .0435, q[..., 2] - .1200], -1); rr = np.linalg.norm(dz, axis=-1); d = np.hypot(dz[..., 0] - .006, dz[..., 1] + .0012); oi = f.passo(.0262, .0252, rr) * (q[..., 2] > .125) * I
    um = np.ones_like(T.P); T.poe((t.lin('#d9ccae') * um, .22, 0.0, 0.0), oi); T.poe((t.lin('#a8651c') * (.5 + .7 * f.passo(.004, .012, d))[..., None], .14, 0.0, 0.0), oi * f.passo(.0142, .0132, d)); T.poe((t.lin('#0c0805') * um, .12, 0.0, 0.0), oi * np.maximum(f.passo(.0066, .0056, d), f.passo(.0010, .0004, np.abs(d - .0140))))
    guarda('leao', dict(leao=dict(t=T.fim(ao=.95))), {'estatua': dict(lods=f.lods(p), anc=None)})



# ------------------------------ the bronzes ------------------------------
def _leve(m, a=60): return f.fecha_normais(f.Malha(m.V, m.tri(), uv=m.uv), a)
def _vara(c, r, n, rel=None, nl=9, ns=5, e=None, **k):
    """A rod along c, high and light: r its half-widths (n, b)."""
    c = np.asarray(c, float); hi = f.reparte(c, n); lo = f.reparte(c, nl); q = np.linspace(0, 1, n); e = np.ones(n) if e is None else np.interp(q, np.linspace(0, 1, len(e)), e); r = r if np.ndim(r) else (r, r)
    a = f.varre(f.redonda(28, *r), hi, escala=np.stack([e, e], 1), relevo=rel, **k); l = f.varre(f.redonda(ns, r[0] * 1.06, r[1] * 1.06), lo, escala=np.stack([np.interp(np.linspace(0, 1, nl), q, e)] * 2, 1), **k); return a, _leve(l, 80)


def _monopodio(h=.0016):
    """The leg of the tripod: a lion's leg that rises into a winged woman of the old stories — plumed to the throat, her hair bound, a small capital on her head. +Z outward, .87 tall. → (leg, bust and head)."""
    P = [T_([(0, .060, .204), (0, .150, .186), (0, .270, .172), (0, .380, .186), (0, .480, .214), (0, .560, .212), (0, .620, .196)], [.029, .0255, .029, .044, .058, .060, .050], n=40)]
    P += [T_([(s * .021, .43, .240), (s * .019, .30, .204), (s * .015, .17, .206)], [.014, .011, .005], .012) for s in S2] + [T_([(0, .39, .135), (0, .26, .140), (0, .12, .160)], [.012, .010, .005], .012)]
    P += [_k(f.Movido(gr.pata(), mat(t=(0, 0, .186), s=.92)), .010)]
    for s in S2: P += [E((s * .030, .578, .243), (.031, .033, .026), .014), E((s * .056, .616, .196), (.026, .024, .026), .018)]
    P += [K2((0, .625, .200), (0, .705, .204), .034, .0255, .020)]
    m = f.barro(P, h, it=2); V = m.V; y = V[:, 1]; an = np.arctan2(V[:, 0], V[:, 2] - .195)
    # (the plumage of her breast, scale over scale; under it a calyx of acanthus the leg grows out of)
    fi = (y - .485) / .0205; fr = np.floor(fi); la = ((an / TAU * 15 + .5 * (fr % 2)) % 1) - .5; e = fi % 1 - 1.4 * la * la; esc = np.where(e > 0, 1 - .8 * e, .2) + .25 * np.exp(-(la / .06) ** 2); k = f.passo(.470, .490, y) * f.passo(.655, .640, y); d = (esc - .55) * .0042 * k
    w = fx(y, .350, .500); q = np.abs((an * 5 / TAU) % 1 - .5) * 2; q2 = np.abs((an * 5 / TAU + .5) % 1 - .5) * 2; lob = lambda q, w, o: np.sqrt(np.clip(1 - (q / np.maximum(np.sin(np.clip((w - o) / (1 - o), 0, 1) ** .5 * PI * .93 + .2) * (.80 + .16 * np.abs(np.sin(w * PI * 4.5))), .03)) ** 4, 0, 1)) * (w > o + .01) * (w < .99)
    fo = np.maximum(lob(q, 1 - w, .0), .72 * lob(q2, 1 - w, .30)); fo = fo * (.50 + .50 * np.exp(-(np.minimum(q, 1) / .10) ** 2)) * (.72 + .28 * np.cos((1 - w) * 34 - q * 7)); d = d + (fo * .0110 - .0030 * (fo < .05)) * (y > .345) * (y < .502); m = m.desloca(d); m.marca(ouro=np.maximum(f.passo(.10, .28, fo) * (y > .345) * (y < .502), f.passo(.655, .662, y) * f.passo(.676, .669, y)))
    M = mat(rot_x(.10), (0, .682, .206), .50); cb = gr.rosto(M, h=.0021, forte=.2); hs = [q_.move(M) for q_ in gr.cabelo(.0028)]
    for q_ in hs: q_.marca(ouro=q_.A['ouro'] * .0)
    hs[-1].marca(ouro=1)
    Pp, _ = f.perfil(('p', .001, .800), ('p', .026, .802), ('r', .026, .814, .5), ('p', .024, .816), ('c', .046, .862, .22), ('p', .048, .864), ('p', .048, .876), ('p', .001, .876), h=.0010)
    cap = f.torno(Pp, 220, lambda U, V, an, y: (np.where(on(y, .818, .861), .0034 * np.abs(np.sin(an * 6)) ** .7, 0), dict(ouro=(y > .862) | on(y, .802, .815)))).t(0, 0, .198)
    return m, f.junta(cb, *hs, cap)


def _braseiro():
    p = []; tres = f.giros(3); add = lambda n, a, l, v=None, **k: p.append(Peca(n, a, l, v, modelo='braseiro', **{'id': 2, 'gaiola': .010, **k})); OV = f.ovos(512, 512, .8); CO = f.contas(512, 256); LO = louros()
    # the bowl: strigils that lean one way round its body, a laurel torus, a wide rim of egg and dart
    B1 = f.reparte(f.suave([(.030, .812), (.10, .822), (.175, .852), (.232, .900), (.262, .950), (.268, .985)], 200), 300); R2 = np.array([(.268, .985), (.276, .990), (.276, .996), (.300, 1.018), (.322, 1.034), (.328, 1.042), (.328, 1.052), (.318, 1.060), (.300, 1.060), (.292, 1.052), (.290, 1.034), (.262, 1.012), (.236, 1.002)]); D2 = f.reparte(R2, 260); PR = np.concatenate([B1, D2[1:], f.reparte(np.array([(.236, 1.002), (.004, 1.006)]), 150)[1:]]); s1 = np.linalg.norm(np.diff(B1, axis=0), axis=1).sum(); Vr = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(PR, axis=0), axis=1))]); rv = PR[:, 0]
    def rl(U, V, an, y):
        V = np.broadcast_to(V, an.shape); rr = np.interp(V, Vr, rv); fora = V < s1; w = fx(V, .045, s1 - .072); ph = an / TAU * 44 + 1.15 * np.sin((w - .5) * PI) * 1.0; q = np.abs(ph % 1 - .5) * 2; pont = f.passo(0, .10, w) * f.passo(1, .90, w); g = np.sqrt(np.clip(1 - (q / np.maximum(.86 * pont, .02)) ** 2, 0, 1)) * (w > 0) * (w < 1); d = -g * .0068 * fora; ou = fora * f.passo(.90, .97, q) * (w > .04) * (w < .96)
        k = fora & (V > s1 - .060) & (V < s1 - .012); H = le_img(LO, (np.abs((an * 3 / TAU + .5) % 1 - .5)) * TAU / 3 * .262 + .02, fx(V, s1 - .060, s1 - .012), .0392, 1.0) * k; d = d + H * .0088 + k * .002; ou = np.where(k, f.passo(.12, .3, H), ou)
        fi = np.maximum(f.domo(.0035 - np.abs(V - s1 + .066), .0035), f.domo(.0035 - np.abs(V - s1 + .006), .0035)) * fora; d = d + fi * .0040; ou = np.maximum(ou, f.passo(.1, .4, fi)); k = ~fora & on(y, .9975, 1.0335) & (V < s1 + .070); H = le_img(OV, an / TAU * 46, fx(y, .9975, 1.0335), 1.0, 1.0) * k; d = d + (H - .35 * k) * .0100; ou = np.where(k, f.passo(.12, .3, H), ou)
        k = ~fora & on(y, 1.0425, 1.0515) & (rr > .322); H = le_img(CO, an / TAU * 56, fx(y, 1.0425, 1.0515), 1.0, 1.0) * k; d = d + H * .0028; ou = np.where(k, 1, ou); return d, dict(ouro=ou, brasa=f.passo(.2365, .2355, rr) * (V > s1 + .10))
    lv = f.torno_leve(np.concatenate([B1[[0, 90, 165, 225, 299]], R2[[2, 4, 5, 6, 8, 10, 12]], [(.0, 1.008)]]), 36, quina=60); add('bacia', f.torno(PR, 1300, rl), lv, id=1, gaiola=.016, peso=1.05)
    rs = np.random.default_rng(6); cs_ = gr.carvoes(5); vz = [[] for _ in cs_]; k = 0
    for ra_, n_, y_ in ((.200, 11, 1.012), (.142, 8, 1.018), (.075, 4, 1.024), (.0, 1, 1.030), (.168, 6, 1.034), (.095, 4, 1.042), (.030, 2, 1.050)):
        for i in range(n_): g_ = (i + rs.random() * .5 + k * .37) / n_ * TAU; q_ = ra_ + .016 * (rs.random() - .5); vz[k % 5].append(mat(rot_y(rs.random() * TAU) @ rot_x((rs.random() - .5) * 1.5) @ rot_z((rs.random() - .5) * 1.1), (q_ * math.sin(g_), y_ + .006 * (rs.random() - .5), q_ * math.cos(g_)), 1.12 + .42 * rs.random())); k += 1
    for i, (al, lv) in enumerate(cs_): add('carvao%d' % i, al.marca(brasa=1), lv, vz[i], id=3, gaiola=.004, peso=.8)
    m, b = _monopodio(); add('perna', m, f.leve_de(m, 370, .0034, peso=lambda V: np.where((V[:, 1] < .06) | (V[:, 1] > .5), .5, 1)), tres, gaiola=.012); add('busto', b, f.leve_de(b, 430, .0030, peso=lambda V: np.where(V[:, 2] > .235, .3, 1)), tres, gaiola=.009, peso=1.7)
    aa, al = gr.asa_plana(.300, 9, 7, esp=.0065, quinas=46, miolo=7, enrola=.10, larga=1.10); R = mat(rot_x(-.42), (.034, .575, .176)) @ mat(rot_y(-.55)) @ mat(rot_z(-.16)); add('asa', aa.marca(ouro=0).move(R), al.move(R), tres + [M @ f.ESPELHO for M in tres], gaiola=.014, peso=1.15)
    # the plate each paw stands on, the braces — two scrolls that lean on the middle stem —, the stem with its cone
    P, Q = f.perfil(('p', .001, -.0), ('p', .001, .002), ('p', .060, .002), h=.002); C = np.concatenate([f.suave([(0, .300, .165), (0, .262, .132), (0, .300, .090), (0, .352, .058), (0, .352, .022)], 60)]); a, l = _vara(C, (.0085, .0110), 120, nl=9, up=(1, 0, 0)); add('braco', a.marca(ouro=0), l, tres, gaiola=.006)
    e_, r_ = f.espiral(.036, 1.5, .24, 90, 1); C = np.stack([0 * r_, .262 + e_[:, 1] * 1.0 - .036, .128 - e_[:, 0]], 1); a, l = _vara(C, (.0050, .0085), 120, nl=13, ns=4, e=[1, .8, .6], up=(1, 0, 0)); add('voluta', a.marca(ouro=1), l, tres, gaiola=.005)
    P, Q = f.perfil(('p', .001, .222), ('r', .018, .262, .22, 4), ('p', .013, .268), ('p', .022, .272), ('r', .022, .286, .5, 3), ('p', .016, .290), ('c', .030, .340, .12, 3), ('r', .030, .366, .4, 4), ('p', .016, .372), ('p', .0135, .560), ('p', .022, .564), ('r', .022, .580, .5, 3), ('p', .014, .584), ('c', .052, .800, .07, 5), ('p', .052, .815), ('p', .001, .816), h=.0012)
    def rh(U, V, an, y): k = y < .262; fi = y / .0085; pi_ = np.abs(((an * 9 / TAU + .5 * (np.floor(fi) % 2)) % 1) - .5) * 2; d = k * .0030 * (1 - pi_) * (1 - fi % 1); c = on(y, .378, .556); d = d - c * .0022 * np.abs(np.sin(an * 5 + (y - .37) * 26)) ** .8; k2 = on(y, .600, .798); d = d + k2 * .0052 * np.abs(np.sin(an * 5)) ** .6 * f.passo(.600, .66, y); return d, dict(ouro=np.maximum.reduce([on(y, .272, .287), on(y, .564, .581), k * 1.0, k2 * f.passo(.75, .95, np.abs(np.sin(an * 5)))]))
    add('haste', f.torno(P, 300, rh), f.torno_leve(Q, 8, quina=55), id=1, gaiola=.010, peso=.9); return p


def _lampadario():
    """Three claws, a knot of acanthus, a fluted stem with a twist of laurel at its middle, a cup; out of the cup three arms that curl and hold each a lamp, one more on the top. 1.60 tall, .45 across."""
    p = []; tres = f.giros(3); add = lambda n, a, l, v=None, **k: p.append(Peca(n, a, l, v, modelo='lampadario', **{'id': 2, 'gaiola': .008, **k})); FO = f.folhas_agua(512, 512, .7); LO = louros(); PA = f.palmeta(1024, 1024, 1.0, 9, 1.5, .2); OV = f.ovos(256, 256, .8)
    pt = f.barro([_k(f.Movido(gr.pata(), mat(t=(0, 0, .118), s=.84)), 0)] + [T_([(0, .040, .122), (0, .092, .112), (0, .130, .080), (0, .148, .040), (0, .160, .012)], [.0245, .0235, .0250, .0230, .020], .010)] + [T_([(s * .014, .118, .108), (s * .016, .072, .128), (s * .012, .048, .138)], [.009, .007, .003], .008) for s in S2], .0016, it=2); V = pt.V; q = np.abs(np.sin(np.arctan2(V[:, 0], .030) * 5)); k = f.passo(.072, .085, V[:, 1]); pt = pt.desloca(.0030 * k * q ** .7).marca(ouro=k * f.passo(.55, .85, q)); add('pe', pt, f.leve_de(pt, 280, .0024), tres)
    Hp = le_img(PA, *np.meshgrid(np.linspace(0, 1, 260), np.linspace(1, 0, 260)), 1.0, 1.0, False) * .010; al, lv = f.recorte(Hp, f.distancia(gr.cheia(Hp), .092), .092, .092, .006, quinas=34, miolo=5, passo_=.0010); Mq = mat(rot_y(PI / 3)) @ mat(rot_x(2.55), (0, .128, .040)) @ mat(rot_y(PI)); add('palma', al.marca(ouro=1).move(Mq), f.fecha_normais(lv, 60).move(Mq), tres, gaiola=.006)
    P, Q = f.perfil(('p', .001, .070), ('r', .020, .092, .3, 3), ('p', .022, .100), ('c', .044, .150, .2, 3), ('p', .046, .152), ('r', .046, .176, .5, 3), ('p', .038, .178), ('c', .0215, .262, .10, 4), ('p', .029, .264), ('r', .029, .278, .5, 2), ('p', .0215, .280), ('p', .0190, .720), ('p', .0265, .722), ('r', .0265, .732, .5, 2), ('r', .0310, .790, .20, 3), ('r', .0250, .848, .20, 3), ('p', .0265, .850), ('r', .0265, .860, .5, 2), ('p', .0185, .862), ('p', .0155, 1.245), ('p', .022, 1.247), ('r', .022, 1.262, .5, 3), ('p', .017, 1.264), ('c', .046, 1.345, .12, 4), ('p', .049, 1.347), ('r', .049, 1.368, .5, 3), ('p', .038, 1.370), ('p', .022, 1.362), ('p', .012, 1.366), ('p', .012, 1.446), h=.0011)
    def rh(U, V, an, y):
        fl = (on(y, .284, .716) | on(y, .866, 1.241)) * 1.0; bo = np.minimum.reduce([np.abs(y - q) for q in (.284, .716, .866, 1.241)]); d = -fl * .0030 * np.abs(np.sin(an * 5)) ** .8 * f.passo(0, .016, bo); ou = np.maximum.reduce([on(y, a, b_) * 1.0 for a, b_ in ((.264, .279), (.722, .733), (.850, .861), (1.247, 1.263), (.092, .100))])
        k = on(y, .735, .848); H = le_img(LO, y + an * .0067, an / TAU * 4, .042, 1.0) * k; d = d + H * .0070; ou = np.where(k, f.passo(.12, .3, H), ou); k = on(y, .182, .258); H = le_img(FO, an / TAU * 6, fx(y, .180, .258), 1.0, 1.0) * k; d = d + H * .0045; ou = np.where(k, f.passo(.12, .3, H), ou); k = on(y, 1.268, 1.343); H = le_img(FO, an / TAU * 7, 1 - fx(y, 1.266, 1.343), 1.0, 1.0) * k; d = d + H * .0058; ou = np.where(k, f.passo(.12, .3, H), ou); k = on(y, 1.348, 1.367); H = le_img(OV, an / TAU * 16, fx(y, 1.348, 1.367), 1.0, 1.0) * k; d = d + H * .0032; return np.broadcast_to(d + on(y, .153, .175) * .003 * np.abs(np.sin(an * 9)), an.shape), dict(ouro=ou)
    add('haste', f.torno(P, 300, rh), f.torno_leve(Q, 11, quina=48), id=1, gaiola=.010)
    # the arms: a long S out of the cup, its end curled under the little plate; a leaf where it bends
    e_, r_ = f.espiral(.030, 1.35, .28, 60, -1); C = np.concatenate([f.suave([(.010, 1.360), (.045, 1.392), (.088, 1.372), (.128, 1.366), (.152, 1.392), (.150, 1.420)], 50)]); C = np.stack([0 * C[:, 0], C[:, 1], C[:, 0]], 1); a, l = _vara(C, (.0068, .0085), 150, nl=16, e=[1.25, 1.0, .85], up=(1, 0, 0)); add('braco', a.marca(ouro=0), l, tres, gaiola=.005)
    c2 = np.stack([0 * r_, 1.349 + e_[:, 1] - .012, .098 + e_[:, 0]], 1); a, l = _vara(c2, (.0036, .0062), 110, nl=18, ns=4, e=[1, .75, .5], up=(1, 0, 0)); add('volutinha', a.marca(ouro=1), l, tres, gaiola=.004)
    Pp, Qp = f.perfil(('p', .001, 0), ('p', .010, .001), ('c', .040, .012, -.10, 2), ('p', .043, .0125), ('p', .043, .0205), ('p', .001, .0165), h=.0008); pr_ = f.torno(Pp, 260, lambda U, V, an, y: (np.where(np.hypot(0, 1) * on(y, .0128, .0203), .0016 * np.abs(np.sin(an * 22)), 0), dict(ouro=on(y, .0126, .0206)))); lp = f.torno_leve(Qp[1:], 16, quina=60)
    PS = [mat(t=(0, 1.418, .150))]; vz = [g @ PS[0] for g in tres] + [mat(t=(0, 1.446, 0))]; add('prato', pr_, lp, vz, id=1, gaiola=.005)
    # the lamp: a low body with a disc sunk in its top, one nozzle, a crescent for its handle
    L_ = [E((0, .0300, -.004), (.030, .0165, .030)), tira(f.Ellipsoid(v3(0, .0475, -.004), (.021, .0070, .021)), .002), E((0, .0400, -.004), (.0075, .0040, .0075), .002), K2((0, .0290, .020), (0, .0345, .046), .0125, .0098, .008), E((0, .0385, .050), (.0125, .0068, .0125), .004), tira(f.Ellipsoid(v3(0, .0455, .051), (.0070, .0070, .0070)), .0015), K2((0, .018, -.004), (0, .022, -.004), .018, .022, .004), T_([(0, .034, -.030), (0, .046, -.044), (0, .058, -.046)], [.0070, .0055, .0048], .004)]
    L_ += [T_([(.0250 * math.sin(a_), .084 - .0230 * math.cos(a_), -.046) for a_ in np.linspace(-2.3, 2.3, 13)], [.0012 + .0062 * math.cos(a_ / 2.3 * PI / 2) for a_ in np.linspace(-2.3, 2.3, 13)], .003, achata=((0, 0, 1), .55))]
    la = f.barro(L_, .0012, it=2); V = la.V; rr = np.hypot(V[:, 0], V[:, 2] + .004); an = np.arctan2(V[:, 0], V[:, 2] + .004); k = f.passo(.0335, .0325, rr) * f.passo(.0225, .0235, rr) * (V[:, 1] > .036); la = la.desloca(k * .0012 * np.sin(an * 14)).marca(ouro=np.maximum(f.passo(.058, .061, V[:, 1]), k * .0), escuro=f.passo(.0072, .0055, np.hypot(V[:, 0], V[:, 2] - .051)) * (V[:, 1] > .034)); vz = [g @ mat(t=(0, 1.4345, .150)) @ mat(rot_y(0)) for g in tres] + [mat(rot_y(PI / 3), (0, 1.4625, 0))]; add('lampada', la, f.leve_de(la, 340, .0013, peso=lambda V: np.where(V[:, 1] > .055, .8, .6)), vz, id=2, gaiola=.005, peso=1.2)
    bic = [(M @ np.array([0, .0410, .051, 1]))[:3] for M in vz]; return p, {'bico%d' % (i + 1): tuple(round(float(q), 4) for q in b) for i, b in enumerate(bic)}


def _bronze(tam):
    b = _braseiro(); l, anc = _lampadario(); dens = f.empacota(b + l, tam, 5); print('  bronze: densidade %.0f pontos/m, %s tri' % (dens, [sum(len(q.leve.tri()) * len(q.vezes) for q in w) for w in (b, l)]), {q.modelo[0] + '-' + q.nome: (len(q.leve.tri()), len(q.vezes)) for q in b + l}, flush=True); return (b, l), f.grava(b + l, tam, ('ouro', 'brasa', 'escuro'), ao_longe=.35, ao_perto=.02), dens, anc


@feito
def bronze(tam=1024):
    (b, l), m, dens, anc = assado('bronze', lambda: _bronze(tam)); T = t.Tela(m, dens); ou, br = T['ouro'], T['brasa']; T.poe(t.bronze(T, tom=(.44, .255, .12), rug=.35, quanto=.45)); T.suja('#1a140c', .55, .15); T.gasta(.6, 1.35); T.poe((t.lin('#0f0a07') * np.ones_like(T.P), .8, 0.0, 0.0), T['escuro'])
    T.poe(t.ouro(T, rug=.29, falha=.03), ou * (br < .5)); cz = t.ruido(T.P, .03, 9, 4); T.poe((t.mist(t.lin('#0d0b0a'), t.lin('#6d675f'), f.passo(.50, .85, cz + .25 * T.aresta) * .8), .95, 0.0, (cz - .5) * np.float32(.002)), br)
    guarda('bronze', dict(bronze=dict(t=T.fim(ao=.92))), {'braseiro': dict(lods=f.lods(b), anc=dict(fogo=(0, 1.04, 0))), 'lampadario': dict(lods=f.lods(l), anc=anc)})


# ------------------------------ the court's seats and the council's table ------------------------------
def _almofada(add, n, w, d, alt, bx, tri):
    """A cushion of purple wool, two gilded bands, a cord round its seam."""
    def alm(P): x, y, z = P.T; X, Z = np.abs(x) / (w / 2), np.abs(z) / (d / 2); qn = (X ** 8 + Z ** 8) ** (1 / 8); hh = alt / 2 * np.clip(1 - np.clip(qn, 0, 1.2) ** 6, 0, 1) ** .5; ru = .0018 * np.sin((x - z) * 80 + 2 * np.sin(z * 37)) * f.passo(.6, .97, qn); return np.maximum((qn - 1) * d / 2, np.abs(y) - hh - ru) * .6
    co = f.barro([u(f.Custom(alm, ((-w / 2 - .02, -alt, -d / 2 - .02), (w / 2 + .02, alt, d / 2 + .02))))], .0036, it=1); an = np.linspace(0, TAU, 240, endpoint=False); cs, sn = np.cos(an), np.sin(an); r8 = (np.abs(cs) ** 8 + np.abs(sn) ** 8) ** (-1 / 8); bd = np.abs(np.abs(co.V[:, 0]) - bx); co.marca(ouro=np.maximum(f.passo(.0105, .0090, bd) * (np.abs(np.sin(co.V[:, 2] * 150 + PI * (co.V[:, 0] > 0))) > .28), f.passo(.0030, .0018, np.abs(bd - .0150))))
    cd = f.varre(f.redonda(12, .0055), np.stack([w / 2 * r8 * cs, 0 * an, d / 2 * r8 * sn], 1), fecha=True, up=(0, 1, 0), relevo=lambda U, V: .0013 * np.sin((U / .010 + V / .0055) * 2)).marca(ouro=1); cima, corda = gr.coxim_leve(w, d, lambda x, z, q: alt / 2 * np.clip(1 - np.clip(q, 0, 1.2) ** 6, 0, 1) ** .5, 8, .0062, tri, (.999, .96, .86, .60)); add(n, co, cima, id=7, gaiola=.014, peso=.8); add(n + '-corda', cd, corda, id=7, gaiola=.007, peso=.8)


def _grifo_da_mesa(h=.0024):
    """Half of a table's slab: a horned lion with wings that sits on one great paw, its back grown into the stone; +Z out from the table's middle. y 0 the plinth's top, .635 the board. → (stone, head, wing (high, light))."""
    P = [u(f.RBox(v3(0, .300, .130), (.034, .285, .150), .02), 0), u(f.RBox(v3(0, .600, .170), (.060, .032, .205), .012), .012)]
    P += [T_([(0, .060, .330), (0, .160, .312), (0, .270, .318), (0, .360, .350), (0, .440, .352), (0, .520, .318)], [.044, .038, .048, .074, .082, .070], .03, n=36), E((0, .400, .372), (.062, .070, .052), .03), T_([(0, .450, .335), (0, .540, .362)], [.072, .058], .03)]
    P += [T_([(s * .030, .33, .390), (s * .027, .21, .348), (s * .022, .11, .348)], [.018, .014, .007], .014) for s in S2] + [_k(f.Movido(gr.pata(), mat(t=(0, 0, .300), s=1.42)), .014)]
    m = f.barro(P, h, it=2); V = m.V; y, z, x = V[:, 1], V[:, 2], V[:, 0]; lado = f.passo(.022, .028, np.abs(x)) * f.passo(.262, .235, z)
    # (between the two of them, a palmette rising from its scrolls, half of it here; on the breast long curls, below them a leaf round the thigh)
    PA = f.palmeta(1024, 1024, 1.0, 11, 1.5, .16); H = le_img(PA, z + .20, y - .045, .40, .47, False) * lado * (y > .045) * (y < .515); d = H * .012
    an = np.arctan2(x, z - .33); k = f.passo(.335, .360, y) * f.passo(.60, .56, y) * f.passo(.33, .355, z); fi = (y - .34) / .040; la = ((an * 7 / TAU * 1.6 + .5 * (np.floor(fi) % 2)) % 1) - .5; e = fi % 1; cacho = np.abs(np.sin((e * 1.2 + 1.6 * np.abs(la) + .35 * np.sin(la * 9)) * PI * 2.0)) * np.sqrt(np.clip(1 - (la * 2) ** 4, 0, 1)); d = d + k * (cacho - .35) * .0085; m = m.desloca(d); m.marca(ouro=0 * y)
    M = mat(rot_x(.16), (0, .548, .400), .47); cb, _ = _cabeca(.0038); R3 = []
    for s in S2:
        R3 += [E((s * .108, .070, .000), (.020, .050, .034), 0, rot_z(-.75 * s)), T_([(.030 * s, .100, .085), (.052 * s, .150, .020), (.066 * s, .155, -.060), (.074 * s, .110, -.115), (.092 * s, .062, -.100)], [.021, .019, .015, .011, .004], .008)]
    J = f.barro([E((0, .000, -.060), (.145, .150, .120), 0), E((0, -.110, -.020), (.120, .110, .100), .04)], .010, it=1); ls = f.juba(J, lambda V: (np.hypot(V[:, 0] / .118, (V[:, 1] + .01) / .118) > .9) & (V[:, 2] > -.16) & (V[:, 1] < .115), lambda V: f.nrm(V * [1, 1, 0]) + v3(0, -.35, -.35), .046, .125, .062, .034, semente=4, ponta=.6, onda=.2)
    cab = f.junta(cb, f.barro(R3, .0036, it=2), J, *ls).move(M).marca(ouro=0); aa, al = gr.asa_plana(.50, 9, 7, esp=.024, quinas=48, miolo=7, larga=.92, enrola=.16, px=.0009); R = mat(rot_y(PI / 2), (.040, .165, .325)) @ mat(rot_z(.10)); tr = lambda q: f.enxuga(f.Malha(q.V, q.tri()[q.normais()[q.tri()].mean(1)[:, 2] > -.35], q.A, q.uv)); return m, cab, (aa.marca(ouro=0).move(R), tr(al).move(R))


def _moveis(tam):
    p = {}; add = lambda n, *a, **k: p.__setitem__(n, Peca(n, *a, modelo=n, **{'gaiola': .008, **k})); CO = f.contas(512, 256); OV = f.ovos(512, 512, .8); FO = f.folhas_agua(512, 512, .7); LO = louros(); RO = f.roseta(512, 512, 8, 2); FE = festao(); PA = f.palmeta(1024, 1024, 1.0, 9, 1.5, .18)
    # ---- the table: a slab of purple-veined marble, a border of porphyry and serpentine lozenges under a gilded thread; its edge an ovolo of eggs
    ed = [('p', -.040, 0), ('p', -.040, .012), ('p', -.034, .014), ('r', -.012, .042, .12, 4), ('p', -.010, .046), ('p', 0, .048), ('p', 0, .074), ('p', -.004, .078)]; q = 1.0
    def re(x, L, y, r): X = np.abs(x - L / 2); k = on(y, .0145, .0415); H = le_img(OV, x + .0125, 1 - fx(y, .0145, .0415), .025, 1.0) * k; k2 = on(y, .052, .070); H2 = le_img(CO, x, fx(y, .054, .068), .0333, 1.0) * k2; return H * .0060 + H2 * .0045, dict(ouro=np.where(k2, f.passo(.1, .3, H2), f.passo(.75, .9, H) * k * 0), porf=np.where(k, f.passo(.2, .08, H), 0))
    a, l = volta(q, q, ed, (0,), re, retas={(0, 0), (0, 1)}, h=.0012, passo_=.0014); add('borda', a, l, id=1, peso=.9); a, l = volta(q, 1.3, ed, (0, 3), re, retas={(0, 1)}, h=.0012, passo_=.0016); add('borda-canto', a, l, id=1, peso=.9)
    def tp(X, Y):  # (X from the middle of a metre, Y from the axis to the edge)
        b = .65 - Y; k = on(b, .055, .150); u_ = np.abs(((X / .125) % 1) - .5) * 2; v_ = np.abs(b - .1025) / .0475; lo = u_ + v_; li = f.domo(.0030 - np.minimum(np.abs(b - .050), np.abs(b - .155)), .0030); f2 = np.abs(b - .175) < .0035; m_ = np.hypot(((X / .125 + .5) % 1 - .5) * .125, b - .1025) < .0085
        return li * .0010, dict(ouro=np.maximum(f.passo(.1, .4, li), k * m_), porf=k * (lo < .90) * ~m_, serp=np.maximum(k * (lo > 1.0) * 1.0, f2))
    add('tampo', f.placa(q, .65, 900, 600, lambda X, Y: tp(X, Y + .325)).r(rot_x(-PI / 2)).t(0, .780, -.325) , f.placa(q, .65, 2, 2).r(rot_x(-PI / 2)).t(0, .780, -.325), id=5, peso=.62)  # (its back half: z from −.65 at the edge to 0; turned round it is the other)
    def tc(X, Y): b = np.minimum(.65 - Y, .5 - X); a_ = np.where(.65 - Y < .5 - X, X, Y); c = np.maximum(.65 - Y, .5 - X) < .160; o = tp(np.where(.65 - Y < .5 - X, X, Y - .15), .65 - b); r = np.hypot(.5 - X - .1025, .65 - Y - .1025); k = c & on(b, .0, .152); o[1]['porf'] = np.where(k, (r > .036) & on(b, .055, .150), o[1]['porf']); o[1]['serp'] = np.where(k, r < .030, o[1]['serp']); o[1]['ouro'] = np.where(k, np.maximum(np.abs(r - .033) < .003, o[1]['ouro'] * (np.abs(b - .050) < .004)), o[1]['ouro']); return o
    add('tampo-canto', f.placa(q, .65, 900, 600, lambda X, Y: tc(X, Y + .325)).r(rot_x(-PI / 2)).t(0, .780, -.325), f.placa(q, .65, 2, 2).r(rot_x(-PI / 2)).t(0, .780, -.325), id=5, peso=.62)
    add('avesso', f.placa(5.92, 1.22, 30, 8).r(rot_x(PI / 2)), f.placa(5.92, 1.22, 2, 2).r(rot_x(PI / 2)), id=1, peso=.05)
    m, cb, (aa, al) = _grifo_da_mesa(); add('grifo', m, f.leve_de(m, 280, .0055), id=1, gaiola=.016, peso=.72); add('grifo-cabeca', cb, f.leve_de(cb, 250, .0055, peso=lambda V: np.where(V[:, 2] > .45, .4, 1)), id=1, gaiola=.016, peso=.95); add('grifo-asa', aa, al, id=1, gaiola=.024, peso=.72)
    add('sapata', *volta(.20, .94, (('p', 0, 0), ('p', 0, .034), ('s', -.022, .062, .5), ('p', -.022, .066), ('p', -.099, .066)), rel=lambda x, L, y, r: (0 * x, dict(ouro=0 * x)), h=.0016, passo_=.006), id=1, peso=.55)
    # ---- the bench: legs like a lion's from the thigh to the claws, bronze; a long rail of ivory with laurel swags between rosettes
    P = [T_([(0, .055, .000), (0, .120, -.012), (0, .190, -.010), (0, .260, .014), (0, .330, .020)], [.026, .022, .027, .042, .047], n=36), _k(f.Movido(gr.pata(), mat(t=(0, 0, -.018), s=.88)), .010), u(f.RBox(v3(0, .352, .006), (.050, .020, .050), .006), .010)]
    pr = f.barro(P, .0018, it=2); V = pr.V; an = np.arctan2(V[:, 0], V[:, 2] - .004); w = fx(V[:, 1], .185, .332); qq = np.abs((an * 5 / TAU) % 1 - .5) * 2; la = np.sqrt(np.clip(1 - np.clip((.45 - w) / .45, 0, 1) ** 2, 0, 1)); fo = np.sqrt(np.clip(1 - (qq / np.maximum(la * .95, .05)) ** 4, 0, 1)) * (V[:, 1] > .187) * (V[:, 1] < .330) * (.60 + .40 * np.exp(-(qq / .12) ** 2)) * (.88 + .12 * np.cos(w * 30 + qq * 6)); pr = pr.desloca(.0060 * fo).marca(ouro=np.maximum(f.passo(.05, .2, fo) * (qq < .97), V[:, 1] > .335)); add('perna', pr, f.leve_de(pr, 300, .0032), id=2, peso=1.1)
    def tr(face, a, b):
        z = np.zeros_like(a)
        if face not in 'Zz': return z, dict(ouro=z, louro=z)
        X = a + .60; H = le_img(FE[0], X, b * .92 + .5 * 0 + (b + .031) / .062 * 0 + fx(b, -.030, .030) * 0 + b * 0 + (b + .030), .1333, .060) * (np.abs(b) < .030); fo_ = le_img(FE[1], X, b + .030, .1333, .060) * (np.abs(b) < .030); ou = le_img(FE[2], X, b + .030, .1333, .060) * (np.abs(b) < .030); fi = f.domo(.0022 - np.abs(np.abs(b) - .0335), .0022); return H * .0065 + fi * .0022, dict(ouro=np.maximum(ou, f.passo(.1, .4, fi)), louro=fo_)
    add('trilho', f.caixa_alta(1.20, .072, .030, .002, .0011, tr, max_n=1100), f.caixa(1.20, .072, .030, .002, faces='yYZ'), id=3, peso=1.15); add('trilho-ponta', f.caixa_alta(.40, .072, .030, .002, .0011, lambda fa, a, b: tr(fa, a + .20 - .0667 * 0, b), max_n=500), f.caixa(.40, .072, .030, .002, faces='yYZ'), id=3, peso=1.15)
    _almofada(add, 'coxim', 1.16, .37, .062, .43, 30); _almofada(add, 'coxim2', .50, .47, .070, .16, 26)
    ta = [[f.placa(.50, .42, *n).r(rot_x(-s_ * PI / 2)).t(0, -.008 + .008 * s_, 0) for s_ in S2] for n in ((60, 50), (2, 2))]; ta[1][1].uv = ta[1][1].uv + [0, .46]; add('taboa', f.junta(*ta[0]), f.junta(*ta[1]), id=4, gaiola=.006, peso=.3)
    # ---- the magistrate's chair: two crossed blades of ivory front and back, bronze claws under them, a rosette on the crossing; a straight back, purple in an ivory frame, laurel on it
    C = f.suave([(-.232, .030), (-.225, .085), (-.150, .165), (.0, .245), (.150, .325), (.228, .400), (.245, .452)], 90); C = np.stack([C, ], 0)[0]; C = np.stack([C[:, 0], C[:, 1], 0 * C[:, 0]], 1); e = np.interp(np.linspace(0, 1, 90), [0, .15, .5, .85, 1], [.82, 1.05, .92, 1.10, .95]); sec = np.array([(-.017, .013), (-.024, .006), (-.024, -.006), (-.017, -.013), (.017, -.013), (.024, -.006), (.024, .006), (.017, .013)]); dn = f.reparte(np.concatenate([sec, sec[:1]]), 73)[:-1]
    al_ = f.varre(dn, C, escala=np.stack([e, 0 * e + 1], 1), up=(0, 0, 1) if False else None); lo_ = f.reparte(C, 9); lv = f.varre(sec[[0, 3, 4, 7]] * [1.18, 1.0], lo_, escala=np.stack([np.interp(np.linspace(0, 1, 9), np.linspace(0, 1, 90), e), np.ones(9)], 1))
    # (its section's broad side in the chair's plane, whatever frame the sweep chose: laid again by hand)
    def lamina(sec, C, e, nerv):
        T3 = f.nrm(np.gradient(C, axis=0)); N = np.stack([-T3[:, 1], T3[:, 0], 0 * T3[:, 0]], 1); P3 = C[:, None] + N[:, None] * (sec[:, 0][None] * e[:, None])[..., None] + np.array([0, 0, 1.])[None, None] * sec[:, 1][None, :, None]; s_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); r_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(sec, axis=0), axis=1))]); U, V = np.meshgrid(s_, r_, indexing='ij'); g = f.grade(P3, fecha_v=True, uv=np.stack([U, V], -1)); g = g if np.einsum('ij,ij->', g.normais(), g.V - np.repeat(C, len(sec), 0)) > 0 else f.Malha(g.V, g.F[:, ::-1], uv=g.uv); return g
    hi = lamina(dn, C, e, 0); w_ = np.tile(dn[:, 0], 90) / .024; fz = np.abs(np.tile(dn[:, 1], 90)) > .0118; hi = hi.desloca(np.where(fz, .0024 * np.exp(-((np.abs(w_) - .42) / .10) ** 2) - .0016 * np.exp(-(w_ / .16) ** 2), 0)).marca(ouro=np.where(fz, np.exp(-(w_ / .20) ** 2), 0)); k_ = np.interp(np.linspace(0, 1, 9), np.linspace(0, 1, 90), e); sl = np.array([(-.0235, .011), (-.0235, -.011), (0, -.0148), (.0235, -.011), (.0235, .011), (0, .0148)]); lo = lamina(sl, lo_, k_, 0); lo = f.Malha(lo.V, lo.tri(), uv=lo.uv); add('lamina', hi, f.fecha_normais(f.abre(lo, 60), 45), id=6, peso=1.1)
    gp = f.barro([_k(f.Movido(gr.pata(), mat(s=.60)), 0), K2((0, .030, .002), (0, .066, -.004), .0185, .0175, .006)], .0014, it=2).marca(ouro=0); add('garra', gp, f.leve_de(gp, 150, .0022), id=2, peso=1.1)
    ro = f.placa(.084, .084, 230, 230, lambda X, Y: ((H := le_img(RO, X + .036, Y + .036, .072, .072, False) * (np.maximum(np.abs(X), np.abs(Y)) < .036)) * .012 + f.domo(.041 - np.hypot(X, Y), .006) * .007, dict(ouro=f.passo(.05, .2, H)))); al2 = ro; th = np.linspace(0, TAU, 17)[:-1]; ring = np.stack([.040 * np.sin(th), .040 * np.cos(th)], 1); Vd = np.concatenate([np.c_[ring, 0 * th], np.c_[ring * .92, 0 * th + .0075], [[0, 0, .017]]]); i = np.arange(16); j = (i + 1) % 16; Fd = np.concatenate([np.stack([i, i + 16, j + 16], 1), np.stack([i, j + 16, j], 1), np.stack([i + 16, 0 * i + 32, j + 16], 1)]); ld = f.Malha(Vd, Fd, uv=Vd[:, :2] + [.05, .05]); ld = ld if ld.normais()[32, 2] > 0 else f.Malha(ld.V, ld.F[:, ::-1], uv=ld.uv); add('roseta', al2, ld, id=2, peso=1.2, gaiola=.012)
    a, l = _vara([(0, .245, -.215), (0, .245, 0), (0, .245, .215)], .0115, 60, nl=3, ns=6); add('eixo', a.marca(ouro=0), l, id=2, peso=.8)
    def tl(fa, a, b): z = np.zeros_like(a); k = fa in 'ZzXx'; H = le_img(LO, np.abs(a) + .016, fx(b, -.016, .016), .032, 1.0) * (np.abs(b) < .016) * (np.abs(a) < .235) * k; fi = f.domo(.0020 - np.abs(np.abs(b) - .0205), .0020) * k; return H * .0042 + fi * .002, dict(ouro=np.maximum(f.passo(.12, .3, H), f.passo(.1, .4, fi)))
    add('travessa', f.caixa_alta(.54, .050, .034, .003, .0012, tl, max_n=480), f.caixa(.54, .050, .034, .003, faces='yYZxX'), id=6, peso=1.05)
    Pp, Qp = f.perfil(('p', .0165, 0), ('p', .0165, .150), ('p', .023, .153), ('r', .023, .166, .5, 2), ('p', .0165, .169), ('p', .0150, .690), ('p', .022, .693), ('r', .022, .706, .5, 2), ('p', .014, .710), ('c', .0265, .765, .18, 3), ('p', .0265, .775), ('r', .001, .822, .36, 5), h=.0012)
    def rp(U, V, an, y): fl = on(y, .175, .685) * 1.0; bo = f.passo(0, .014, np.minimum(np.abs(y - .175), np.abs(y - .685))); d = -fl * bo * .0024 * np.abs(np.sin(an * 4)) ** .8; k = on(y, .715, .765); H = le_img(FO, an / TAU * 6, 1 - fx(y, .713, .765), 1.0, 1.0) * k; k2 = y > .776; d = d + H * .0035 + k2 * .0026 * np.abs(np.sin(an * 6 + (y - .78) * 60)); return np.broadcast_to(d, an.shape), dict(ouro=np.maximum.reduce([on(y, .1535, .167), on(y, .6935, .707), f.passo(.1, .3, H), k2 * 1.0]))
    add('poste', f.torno(Pp, 200, rp), f.torno_leve(Qp, 8, quina=55), id=6, peso=1.05)
    def enc(X, Y):  # (the back: a wreath tied with ribbons on the purple, a line of beads round it)
        r = np.hypot(X, Y - .02); an = np.arctan2(X, Y - .02); s_ = np.abs(an); H = le_img(LO, (PI - s_) * .125, fx(r, .095, .155), .0520, 1.0) * on(r, .095, .155) * (s_ < PI - .10); no = f.domo(np.minimum(.018 - np.abs(X), .040 - np.abs(Y - .02 + .125)), .012); ge = f.domo(.022 - np.hypot(X, Y - .150), .02); fi = 0
        for sg in S2: L = f.suave([(sg * .008, -.110), (sg * .065, -.150), (sg * .055, -.195), (sg * .115, -.215), (sg * .120, -.240)], 50); fi = np.maximum(fi, f.risco(X, Y, L, np.linspace(.0075, .0115, 50)))
        q_ = np.maximum(np.abs(X) - .2150, np.abs(Y) - .272); mo = f.domo(.0095 - np.abs(q_ + .002), .0095); be = le_img(CO, np.where(np.abs(X) - .2150 > np.abs(Y) - .272, Y, X), fx(q_, -.0255, -.0145), .022, 1.0) * on(q_, -.0255, -.0145); R_ = le_img(RO, X + .042, Y - .02 + .042, .084, .084, False) * (r < .042); h_ = np.maximum.reduce([H * .013, no * .012, fi * .007, ge * .012, R_ * .011]); return h_ + mo * .009 + be * .004, dict(ouro=np.maximum.reduce([f.passo(.08, .2, H), f.passo(.05, .2, no), f.passo(.05, .2, fi), f.passo(.05, .2, ge), f.passo(.05, .2, R_), f.passo(.1, .3, be)]), pano=((q_ < -.012) & (h_ < .0008) & (be < .05)).astype(float))
    def ecc(fa, a, b):
        if fa == 'Z': return enc(a, b)
        z = np.zeros_like(a); q_ = np.maximum(np.abs(a) - .215, np.abs(b) - .272); lo2 = np.abs(np.abs(a) / .150 + np.abs(b) / .200 - 1) * .11; return (z, dict(ouro=z, pano=z)) if fa != 'z' else (f.domo(.0080 - np.abs(q_ + .004), .008) * .006, dict(ouro=np.maximum(lo2 < .0035, np.hypot(a, b) < .016) * 1.0, pano=(q_ < -.013) * 1.0))
    add('costas', f.caixa_alta(.470, .580, .026, .002, .0010, ecc, max_n=700), f.caixa(.470, .580, .026, .002, faces='zZyY'), id=6, gaiola=.016, peso=1.15)
    # (its crest: a low pediment with a palmette and two scrolls, cut out)
    def cr(w=.52, h=.115, px=.0006):
        nx, ny = int(w / px), int(h / px); X, Y = np.meshgrid((np.arange(nx) + .5) * px - w / 2, h - (np.arange(ny) + .5) * px); A_ = np.abs(X); H = f.domo(np.minimum(.020 - np.abs(Y - .020), .245 - A_), .010) * .8; e_, r_ = f.espiral(.034, 1.6, .2, 120, 1); H = np.maximum(H, f.risco(A_, Y, np.concatenate([f.suave([(.235, .030), (.190, .040), (.120, .070), (.085, .086)], 40), e_ * [-1, 1] + [.085, .052]]), np.concatenate([np.linspace(.010, .013, 40), np.linspace(.012, .005, 120)]))); H = np.maximum(H, f.domo(f.ell(A_, Y, .085, .052, .011, .011), .01)); H = np.maximum(H, le_img(PA, X + .060, Y - .018, .120, .096, False) * (A_ < .060) * (Y > .018)); return H * .010, H
    Hc, _ = cr(); al, lv = f.recorte(Hc, f.distancia(gr.cheia(Hc, 5), .52), .52, .115, .014, quinas=90, miolo=16, passo_=.0010); add('crista', al.marca(ouro=1), f.fecha_normais(lv, 60), id=2, peso=1.0, gaiola=.030)
    L = list(p.values()); dens = f.empacota(L, tam, 4); print('  moveis: densidade %.0f pontos/m' % dens, {k: len(q.leve.tri()) for k, q in p.items()}, flush=True); return p, f.grava(L, tam, ('ouro', 'louro', 'porf', 'serp', 'pano'), ao_longe=.30, ao_perto=.02), dens


def _monta(p):
    """The furniture put together: {model: [pieces, each where it stands]}."""
    T = lambda x, y, z, r=0.0: mat(rot_y(r), (x, y, z)); o = gr.outra; q = PI / 2; D = lambda *k: np.diag([*k, 1.0]); G = T(0, 0, 0, PI)
    mesa = [o(p['borda'], *[M @ T(x, .702, .15) for x in (-1.5, -.5, .5, 1.5) for M in (D(1, 1, 1), G)]), o(p['borda-canto'], *[M @ T(2.5, .702, 0) for M in (D(1, 1, 1), G)]), o(p['borda-canto'], *[]) if False else None, o(p['tampo'], *[M @ T(x, 0, 0) for x in (-1.5, -.5, .5, 1.5) for M in (D(1, 1, 1), G)]), o(p['tampo-canto'], *[D(a, 1, b) @ T(2.5, 0, 0) for a in S2 for b in S2]), o(p['avesso'], T(0, .702, 0))]
    mesa = [m for m in mesa if m is not None]; gs = [M for x in (-2.10, 0, 2.10) for M in (T(x, .066, .035), T(x, .066, -.035, PI))]; mesa += [o(p['grifo'], *gs), o(p['grifo-cabeca'], *gs), o(p['grifo-asa'], *gs, *[M @ f.ESPELHO for M in gs]), o(p['sapata'], *[T(x, 0, 0) for x in (-2.10, 0, 2.10)])]
    banco = [o(p['perna'], *[M for x in (-1.09, 0, 1.09) for M in (T(x, 0, .130), T(x, 0, -.130, PI))]), o(p['trilho'], *[M for x in (-.60, .60) for M in (T(x, .392, .180), T(x, .392, -.180, PI))]), o(p['trilho-ponta'], T(1.185, .392, 0, q) @ D(.97, 1, 1), T(-1.185, .392, 0, -q) @ D(.97, 1, 1)), o(p['taboa'], *[T(x, .418, 0) @ D(2.36, 1, .82) for x in (-.59, .59)]), o(p['coxim'], T(-.595, .428, 0), T(.595, .428, 0)), o(p['coxim-corda'], T(-.595, .428, 0), T(.595, .428, 0))]
    X = [M @ T(0, 0, z) for z in (.215, -.215) for M in (D(1, 1, 1), f.ESPELHO)]; X = [X[0], f.ESPELHO @ T(0, 0, .187), X[2], f.ESPELHO @ T(0, 0, -.187)]
    cad = [o(p['lamina'], *X), o(p['garra'], *[T(x, 0, z) for x in (.232, -.232) for z in (.201, -.201)]), o(p['roseta'], T(0, .245, .226), T(0, .245, -.228, PI)), o(p['eixo'], T(0, 0, 0)), o(p['travessa'], T(0, .458, .222), T(0, .458, -.222, PI), T(.252, .458, 0, q) @ D(.86, 1, 1), T(-.252, .458, 0, -q) @ D(.86, 1, 1)), o(p['taboa'], T(0, .468, 0) @ D(.98, 1, 1.0)), o(p['coxim2'], T(0, .478, .004) @ D(.98, 1, .92)), o(p['coxim2-corda'], T(0, .478, .004) @ D(.98, 1, .92)), o(p['poste'], T(.252, .455, -.250), T(-.252, .455, -.250)), o(p['costas'], T(0, .925, -.250)), o(p['crista'], T(0, 1.205, -.250))]
    return {'banco-corte': banco, 'cadeira-alta': cad, 'mesa-conselho': mesa}


@feito
def moveis(tam=1024):
    p, m, dens = assado('moveis', lambda: _moveis(tam)); T = t.Tela(m, dens); ou, lo, po, se, pa = (T[k] for k in ('ouro', 'louro', 'porf', 'serp', 'pano'))
    T.poe(t.marmore(T, C_['marmore'], '#8d8478', .5, .45, .24, .55)); T.poe(t.marmore(T, C_['pavonazzetto'], C_['veio'], .42, .85, .20, .2, s=4), T.id(5)); T.poe(t.marfim(T, C_['marfim']), T.id(3, 6)); T.poe(t.bronze(T, tom=(.44, .255, .12), rug=.35, quanto=.4), T.id(2)); T.poe(t.madeira(T, (1, 0, 0), '#5a3420', '#20110a'), T.id(4)); T.poe(t.pano(T, C_['purpura']), np.maximum(T.id(7), pa * T.id(6)))
    T.poe(t.pedra(T, C_['porfiro']) if False else t.marmore(T, C_['porfiro'], '#a8806f', .05, .22, .22, .1, s=7), po * T.id(1, 5)); T.poe(t.marmore(T, C_['serpentina'], '#8fae95', .06, .30, .22, .1, s=9), se * T.id(5)); T.suja('#2c2118', .75, .15, 1 - .6 * T.id(5)); T.gasta(.45, 1.15, mask=1 - T.id(7)); T.poe(t.ouro(T, rug=.32, falha=.03), np.maximum(ou, lo)); tex = T.fim(ao=.9)
    M = _monta(p); guarda('moveis', dict(moveis=dict(t=tex)), {n: dict(lods=f.lods(q), anc={'banco-corte': dict(assento=(0, .455, 0)), 'cadeira-alta': dict(assento=(0, .505, .02)), 'mesa-conselho': dict(tampo=(0, .780, 0))}[n]) for n, q in M.items()})


# ------------------------------ the marbles of the walls: Victory, the trophy, the niche, the eagle ------------------------------
def _coroa(R, n, L, w, tubo=.0, fase=0.0, z=0.0, abre=.42, seed=3):
    """A wreath of real leaves round a ring of radius R in the plane x y, facing +Z, its two branches meeting at the top; berries between. → [Malha]."""
    rs = np.random.default_rng(seed); out = []; a = np.linspace(0, TAU, 160, endpoint=False); out.append(f.varre(f.redonda(8, w * .22), np.stack([R * np.sin(a), R * np.cos(a), 0 * a + z - w * .1], 1), fecha=True))
    for s in S2:
        for k in range(n):
            q = PI - .10 - (PI - .16) * k / (n - 1); 
            for j, (ab, dr, dz) in enumerate(((abre, .32, 0), (-abre, -.32, 0), (0, 0, .30))):
                m = f.folha(L * (.92 + .16 * rs.random()), w, lambda t_: (t_, .10 * math.sin(t_ * 2.6)), n=(13, 7), fundo=.30, nervura=.16, esp=w * .10, base=.1); an = math.atan2(math.sin(q) * R * s, math.cos(q) * R); m = m.r(rot_x(-.10 - .10 * rs.random())).r(rot_z(-ab * 1.0)).t(dr * w, 0, dz * w + z).r(rot_z(PI / 2 if s < 0 else -PI / 2)); out.append(m.t(0, 0, 0).move(mat(rot_z(-(q * s)) , (0, 0, 0)) @ mat(t=(0, R, 0)) @ mat(rot_z(PI) if True else None)) if False else _na_roda(m, s, q, R))
            if k % 3 == 1: th = q * s; d = v3(math.sin(th), math.cos(th), 0); c = d * (R + w * .5) + [0, 0, z + w * .32]; g = f.torno(np.stack([np.cos(b_ := np.linspace(-PI / 2, PI / 2, 9)) * w * .20, np.sin(b_) * w * .20], 1), 12); out += [g.t(*c), g.t(*(d * (R - w * .55) + [0, 0, z + w * .30]))]
    return out


def _na_roda(m, s, q, R):
    """A leaf (made along ±x) set on the wreath's ring at the angle q from the top, pointing up the branch."""
    th = q * s; return m.r(rot_z(-th)).t(R * math.sin(th), R * math.cos(th), 0)


def _vitoria(h=.0042):
    """Victory just come down on the sphere, dressed, her wings still up: the wreath held out in her right hand, a palm branch on her left arm. y 0 the soles, 1.70 the crown."""
    from scipy.ndimage import gaussian_filter1d as g1
    ys = np.linspace(0, 1.45, 560); lerp = lambda *q: g1(np.interp(ys, [a for a, _ in q], [b_ for _, b_ in q]), 12, mode='nearest')
    rx = lerp((0, .285), (.12, .245), (.42, .200), (.78, .188), (.92, .184), (1.07, .128), (1.20, .152), (1.31, .160), (1.37, .125), (1.41, .072), (1.45, .058)); rz = lerp((0, .285), (.12, .235), (.42, .175), (.78, .150), (.92, .148), (1.07, .100), (1.20, .128), (1.31, .098), (1.37, .082), (1.41, .062), (1.45, .054)); cz = lerp((0, -.090), (.25, -.055), (.55, -.018), (.92, .0), (1.45, .0)); cx = lerp((0, .030), (.45, .012), (.92, .022), (1.10, .0), (1.45, -.004)); rs = lambda x: np.sin(x)
    def rel(an, y, t_):
        ba = f.passo(1.0, .0, y); per = np.exp(-((an + .50) / .40) ** 2) * f.passo(.98, .80, y) * f.passo(.06, .22, y); a2 = an + .55 * np.exp(-((an + .5) / .8) ** 2) * np.sign(an + .5) * .30 + .28 * ba * np.sin(y * 5 + an); D = f.dobras(a2, 18, agudo=.62); D2 = f.dobras(an + .16 * np.sin(y * 9), 30, fase=.4)
        d = D * (.014 + .046 * ba ** 1.3) * (1 - .86 * per) + per * (.052 * np.exp(-((y - .52) / .24) ** 2) + .012); d = d + (y > 1.09) * D2 * .013 * f.passo(1.43, 1.30, y) + .030 * np.sin(an * 4 + 1) * f.passo(.22, 0, y); d = d + .034 * np.exp(-((y - 1.215) / .062) ** 2) * (np.exp(-((an - .50) / .34) ** 2) + np.exp(-((an + .50) / .34) ** 2)); d = d - .012 * np.exp(-((y - 1.095) / .014) ** 2)
        ca = per * .0045 * np.sin(y * 62 + an * 6 + 1.5 * np.sin(an * 5)) * f.passo(.80, .60, y); return d + ca, dict(ouro=f.passo(.030, .024, y))
    P = [f.veste(ys, cx, cz, rx, rz, 1000, rel, tampa=True)]
    yo = np.linspace(.70, 1.115, 190); r2 = lambda a: np.interp(yo, ys, a)
    def rel2(an, y, t_): D = f.dobras(an + .15 + .10 * np.sin(y * 8), 16, agudo=.65, fase=.2); return .018 + D * .038 * f.passo(1.11, .80, y) + .020 * f.passo(.86, .70, y) + .010 * np.sin(an * 3 + y * 9) * f.passo(1.0, .72, y), dict(ouro=f.passo(.728, .720, y))
    so = f.veste(yo, r2(cx), r2(cz), r2(rx), r2(rz), 900, rel2, tampa=True); an = np.arctan2(so.V[:, 0], so.V[:, 2]); k = f.passo(.92, .70, so.V[:, 1]); so.V[:, 1] += k * (.052 * (np.abs(((an * 16 / TAU + .3) % 1) - .5) * 2 - .5) - .050 * np.cos(an - .5)); P.append(so)
    a = np.linspace(0, TAU, 90, endpoint=False); P.append(f.varre(f.redonda(10, .013, .008), np.stack([np.sin(a) * .148, 0 * a + 1.098, np.cos(a) * .119], 1), fecha=True, up=(0, 1, 0)).marca(ouro=1)); P.append(f.barro([E((.0, 1.098, .125), (.026, .018, .012)), T_([(0, 1.09, .128), (-.030, 1.03, .150), (-.028, .97, .172)], [.007, .008, .009], .004), T_([(0, 1.09, .128), (.032, 1.02, .148), (.044, .955, .165)], [.007, .008, .009], .004)], .004, it=1).marca(ouro=1))
    # her arms, bare from the short sleeve; the feet, the toes of the forward one out of the hem
    B = [K2((0, 1.37, -.006), (-.004, 1.535, .006), .054, .047), E((0, 1.392, -.012), (.150, .050, .062), .04)]
    dir_ = [(-.158, 1.362, -.004), (-.262, 1.262, .090), (-.285, 1.452, .205)]; esq = [(.158, 1.362, -.004), (.232, 1.128, .000), (.170, 1.075, .170)]
    for o_, c_, m_ in (dir_, esq): B += [E(o_, (.052, .050, .050), .03), K2(o_, c_, .046, .037, .02), K2(c_, m_, .037, .026, .012)]
    mao = lambda c, d_: [E(tuple(c), (.024, .030, .022), .012)] + [T_([tuple(np.array(c) + [dx, .012, .012]), tuple(np.array(c) + [dx * 1.1, .026, .034]), tuple(np.array(c) + [dx, .008, .044])], [.0085, .008, .006], .004) for dx in (-.021, -.007, .007, .020)]
    B += mao((-.287, 1.474, .218), 1) + mao((.166, 1.072, .192), 1); B += [E((-.100, .022, .175), (.040, .026, .085), 0)] + [E((-.128 + .015 * k_, .014, .250 - .004 * k_), (.0095, .012, .016), .004) for k_ in range(5)]; pele = f.barro(B, h, it=2).marca(ouro=0); P.append(pele)
    for o_, c_ in ((dir_[0], dir_[1]), (esq[0], esq[1])):  # (the sleeves)
        o_, c_ = np.array(o_), np.array(c_); C = np.linspace(o_ + (o_ - c_) * .10 + [0, .004, 0], o_ + (c_ - o_) * .52, 60); P.append(f.varre(f.redonda(120, .058), C, escala=np.stack([np.linspace(.95, 1.20, 60)] * 2, 1), relevo=lambda U, V: .012 * f.dobras(V / .058, 9) * (.4 + 3.0 * U)).marca(ouro=0))
    M = mat(rot_y(-.34) @ rot_x(.10), (-.006, 1.478, .012), .93); cb = gr.rosto(M, h=.0026, forte=.15, forca=1.2); hs = [m.move(M) for m in gr.cabelo(.0034)]; hs[0].marca(ouro=0); hs[1].marca(ouro=0)
    cor = [m.t(-.292, 1.560, .245) for m in _coroa(.088, 13, .044, .021)]
    for m in cor: m.marca(ouro=1)
    pal = []; C = f.suave([(.172, .985, .205), (.215, 1.20, .125), (.268, 1.42, .070), (.300, 1.62, .050)], 60); pal.append(f.varre(f.redonda(8, .0075), C, escala=np.linspace(1.2, .5, 60)[:, None] * [1, 1]))
    for k_ in range(26):
        t_ = .22 + .77 * k_ / 25; c = np.array([np.interp(t_, np.linspace(0, 1, 60), C[:, j]) for j in range(3)])
        for s in S2: m = f.folha(.135 * math.sin(PI * min(1, .25 + .75 * t_)) ** .5, .021, lambda q: (q, -.10 * q * q), n=(11, 5), fundo=.5, nervura=.12, esp=.003); pal.append(m.r(rot_z(-.18 - s * .62)).t(*(c + [0, 0, .003])))
    for m in pal: m.marca(ouro=1)
    aa, al = gr.asa_plana(.80, 10, 8, esp=.022, quinas=86, miolo=9, curva=.10, larga=1.05, px=.0013); R = mat(rot_x(-.20), (.040, 1.255, -.070)) @ mat(rot_y(.42)); aa.marca(ouro=0); return f.junta(*P, cb, *hs), f.junta(*cor), f.junta(*pal), (aa.move(R), al.move(R))


def _placa_redonda(w=.27):
    """The round plinth the statues share, and its sphere."""
    P, Q = f.perfil(('p', .001, 0), ('p', w, 0), ('p', w, .030), ('p', w - .004, .032), ('r', w - .004, .062, .5, 4), ('p', w - .012, .065), ('c', w - .045, .092, .12, 3), ('p', w - .045, .098), ('p', .001, .100), h=.0018); LO = louros()
    return f.torno(P, 700, lambda U, V, an, y: (H := le_img(LO, np.abs((an / TAU * 2) % 1 - .5) / 1.0 * 24, fx(y, .033, .0615), 1.0, 1.0) * on(y, .033, .0615) * (np.interp(V, np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]), P[:, 0]) > w - .012), (H * .006, dict(ouro=f.passo(.12, .3, H))))[1]), f.torno_leve(Q[1:], 20, quina=50)


def _trofeu(h=.0045):
    """A trophy of arms on its trunk, 2.17 tall: a breastplate with its straps, a crested helmet, a crossbeam, two shields, four spears, greaves and a sword hung up. No one is bound to it. → {name: high or (high, light)}."""
    d = {}; P = [T_([(0, 0, 0), (.004, .40, .006), (-.004, .90, 0), (0, 1.62, 0), (0, 1.80, 0)], [.066, .052, .050, .046, .040], n=30), K2((-.360, 1.535, -.004), (.360, 1.555, -.004), .026, .026, .02)] + [K2((.02 * s, y_, .01), (.092 * s, y_ + .055, .03 * s), .026, .020, .015) for s, y_ in ((1, .34), (-1, .62), (1, .84))] + [E((0, .02, 0), (.13, .05, .11), .05)]
    tr = f.barro(P, h, it=1); V = tr.V; an = np.arctan2(V[:, 0], V[:, 2]); tr = tr.desloca(.0045 * np.abs(np.sin(an * 4 + 2.2 * np.sin(V[:, 1] * 9) + V[:, 1] * 2)) ** .5 * (V[:, 1] < 1.5)).marca(ouro=0, casca=1); d['tronco'] = tr
    # the breastplate: a strong man's trunk beaten in bronze, a gorgon-free star of leaves on the breast, two rows of lappets
    from scipy.ndimage import gaussian_filter1d as g1
    ys = np.linspace(1.035, 1.625, 300); lerp = lambda *q: g1(np.interp(ys, [a for a, _ in q], [b_ for _, b_ in q]), 8, mode='nearest'); rx = lerp((1.03, .178), (1.10, .166), (1.20, .152), (1.36, .188), (1.50, .200), (1.565, .172), (1.60, .110), (1.625, .092)); rz = lerp((1.03, .142), (1.10, .128), (1.20, .112), (1.36, .138), (1.50, .118), (1.565, .098), (1.60, .078), (1.625, .072))
    def rc(an, y, t_):
        X = np.sin(an) * .18; fr = np.cos(an) > 0; g = lambda cx, cy, a, b_: np.exp(-(((np.abs(X) - cx) / a) ** 2 + ((y - cy) / b_) ** 2)); d_ = fr * (.022 * g(.072, 1.445, .062, .050) + .010 * (g(.034, 1.300, .026, .024) + g(.033, 1.240, .026, .024) + g(.031, 1.175, .025, .026)) - .010 * np.exp(-(X / .010) ** 2) * f.passo(1.12, 1.20, y) * f.passo(1.52, 1.46, y) + .008 * g(.118, 1.29, .03, .07)); d_ = d_ + ~fr * (.016 * g(.080, 1.46, .05, .06) - .014 * np.exp(-(X / .012) ** 2) * f.passo(1.10, 1.2, y))
        bo = f.domo(.011 - np.abs(y - 1.052), .011) + f.domo(.007 - np.abs(y - 1.605), .007); r_ = np.hypot(X, y - 1.375); st = np.where(fr, le_img(RO_, X + .034, y - 1.375 + .034, .068, .068, False) * (r_ < .034), 0); cin = fr * np.exp(-((y - 1.118 - .010 * np.cos(an * 3)) / .009) ** 2); return d_ + bo * .012 + st * .011 + cin * .009, dict(ouro=np.maximum.reduce([f.passo(.1, .3, bo), f.passo(.05, .2, st), f.passo(.3, .6, cin)]), casca=0 * y)
    RO_ = f.roseta(512, 512, 8, 2); pecas = [f.veste(ys, 0, 0, rx, rz, 900, rc, tampa=True)]
    for r_, y0_, y1_, n_, fa in ((.0, .895, 1.045, 16, 0), (.010, .985, 1.050, 16, .5)):
        yy = np.linspace(y0_, y1_, 90); e = np.linspace(1, 0, 90)
        def rl(an, y, t_): q = np.abs((an * n_ / TAU + fa) % 1 - .5) * 2; w = np.sqrt(np.clip(1 - (q / .90) ** 6, 0, 1)); o = f.passo(.020, .012, np.abs(y - y0_ - .022)) * (q < .55); return r_ + .010 * w + .004 * o * w - .012 * (1 - w), dict(ouro=np.maximum(o * (w > .5), f.passo(y0_ + .010, y0_ + .004, y)), casca=0 * y)
        pecas.append(f.veste(yy, 0, 0, .176 + .028 * e, .140 + .026 * e, 900, rl, tampa=True))
    for s in S2: C = f.suave([(.118 * s, 1.470, .128), (.122 * s, 1.560, .100), (.120 * s, 1.608, .010), (.118 * s, 1.560, -.085)], 60); pecas.append(f.varre(np.array([(-.007, -.030), (.007, -.030), (.007, .030), (-.007, .030)]), C, up=(1, 0, 0)).marca(ouro=0, casca=0)) if False else pecas.append(f.barro([T_(C[::6], .030, achata=((0, .3, 1) if False else (0, 1, .4), .42))], .004, it=1).marca(ouro=0, casca=0)); pecas.append(f.torno(np.stack([np.cos(q_ := np.linspace(-PI / 2, PI / 2, 14)) * .017, np.sin(q_) * .010], 1), 30).r(rot_x(1.35)).t(.119 * s, 1.480, .142).marca(ouro=1, casca=0))
    for s in S2:  # (fringed straps at the empty shoulders)
        for k in range(5): a_ = (k - 2) * .34; m = f.barro([T_([(.176 * s, 1.535, .055 * math.sin(a_) * 1.2), (.214 * s, 1.500, .085 * math.sin(a_)), (.226 * s, 1.432, .100 * math.sin(a_))], [.017, .019, .016], achata=((s, .5, 0), .40))], .004, it=1); pecas.append(m.marca(ouro=f.passo(1.450, 1.440, m.V[:, 1]), casca=0))
    d['couraca'] = f.junta(*pecas)
    # the helmet: a bowl drawn down to the nape, a brow-plate with its volutes, cheek-guards, a tall crest on its ridge
    def cap(P): x, y, z = P.T; q = np.linalg.norm((P - [0, 1.985, -.010]) / [.106, .130, .132], axis=1); dd = (q - 1) * .115; lim = np.interp(z, [-.16, -.09, .02, .13], [1.865, 1.875, 1.945, 1.965]); return np.maximum(np.maximum(dd, lim - y), 0 * y - 9)
    H = [u(f.Custom(cap, ((-.13, 1.84, -.17), (.13, 2.14, .15)))), T_([(-.112, 1.955, .020), (-.090, 1.985, .098), (0, 2.012, .150), (.090, 1.985, .098), (.112, 1.955, .020)], [.007, .013, .015, .013, .007], .006, achata=((0, 1, .35), .75)), T_([(-.075, 1.868, -.112), (0, 1.856, -.165), (.075, 1.868, -.112)], [.010, .014, .010], .008, achata=((0, 1, 0), .6))]
    for s in S2: H += [E((.098 * s, 1.890, .040), (.0095, .072, .040), .004, rot_x(-.22) @ rot_z(.10 * s))]; e_, r_ = f.espiral(.030, 1.4, .25, 40, 1); H += [T_(np.stack([np.full(40, .104 * s) - .02 * s * np.clip(e_[:, 0] / .03, 0, 1) * 0, 1.995 + e_[:, 1], .030 - e_[:, 0]], 1)[::3], np.linspace(.0075, .004, 14), .003, liso=False)]
    H += [E((0, 1.93, 0), (.070, .10, .085), 0)]; el = f.barro(H, .0036, it=2); V = el.V; ou = f.passo(.012, .008, np.abs(np.hypot((V[:, 1] - 1.995), (V[:, 2] - .030)) - .024)) * (np.abs(V[:, 0]) > .098); ou = np.maximum(ou, (V[:, 2] > .062) & (V[:, 1] > 1.965) & (V[:, 1] < 2.032) & (np.hypot(V[:, 0], V[:, 2]) > .112)); el.marca(ouro=ou * 1.0, casca=0)
    a = np.linspace(-1.05, 2.45, 70); C = np.stack([0 * a, 1.980 + .158 * np.cos(a - .25), -.008 - .168 * np.sin(a - .25)], 1); cr = f.varre(f.redonda(12, .010, .012), C, up=(1, 0, 0)).marca(ouro=1, casca=0); pl = []
    for i, q_ in enumerate(np.linspace(-1.0, 2.42, 58)): c = np.array([0, 1.980 + .160 * math.cos(q_ - .25), -.008 - .170 * math.sin(q_ - .25)]); n_ = f.nrm(c - [0, 1.980, -.008]); lg = .052 + .020 * math.sin((i + 3) * .16); pl += [f.varre(f.redonda(7, .0068), np.stack([c + n_ * t_ * lg + np.array([x_ * (1 + .3 * t_), 0, 0]) - np.array([0, .010, .016]) * t_ * t_ for t_ in np.linspace(0, 1, 7)]), escala=np.linspace(1.05, .75, 7)[:, None] * [1, 1]) for x_ in (-.011, 0, .011)]
    el.A['casca'] = f.passo(1.10, 1.06, np.linalg.norm((el.V - [0, 1.93, 0]) / [.070, .10, .085], axis=1)); d['elmo'] = f.junta(el, cr, f.junta(*pl).marca(ouro=0, casca=0, verm=1)).t(0, -.105, 0)
    # a shield: round, a wreath about its boss
    LO = louros(); pr = np.array([(.001, .058), (.05, .055), (.12, .046), (.19, .030), (.225, .014), (.232, .012), (.236, .020), (.246, .020), (.250, .010), (.246, .0)][::-1]); pr = f.reparte(pr, 260); pr = pr
    def rs_(U, V, an, y): r_ = np.interp(V, np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))]), pr[:, 0]); H = le_img(LO, np.abs((an / TAU + .5) % 1 - .5) * 2 * 11, fx(r_, .125, .180), 1.0, 1.0) * on(r_, .125, .180); fa = np.abs((an / TAU * 12) % 1 - .5) * 2; ra = f.domo((np.clip((.108 - r_) / .06, 0, 1) * .8 - fa) * .03, .012) * on(r_, .046, .108); bs = f.domo(.044 - r_, .03); an_ = f.domo(.004 - np.abs(r_ - .190), .004) + f.domo(.004 - np.abs(r_ - .114), .004); pi_ = f.domo(.0055 - np.hypot((fa - 0) * PI / 12 * r_, r_ - .210), .005); return H * .010 + ra * .010 + bs * .020 + an_ * .005 + pi_ * .006, dict(ouro=np.maximum.reduce([f.passo(.1, .3, H), f.passo(.1, .3, ra), f.passo(.05, .15, bs), f.passo(.1, .4, an_), f.passo(.1, .3, pi_), on(r_, .231, .30) * 1.0]), casca=0 * y)
    es = f.junta(f.torno(pr, 720, rs_), f.torno(np.array([(.247, 0), (.12, 0), (.001, 0)]), 720).marca(ouro=0, casca=1)).r(rot_x(PI / 2)); el_ = f.torno_leve(np.array([(.0, .0), (.246, .0), (.250, .010), (.242, .021), (.225, .014), (.14, .042), (.07, .054), (.0, .066)]), 26, quina=50).r(rot_x(PI / 2)); d['escudo'] = (es, _leve(el_, 40))
    lc = f.barro([K2((0, 0, 0), (0, 1.62, 0), .0105, .0085), u(f.Custom(lambda P: (np.abs(P[:, 0]) / .034 + np.abs(P[:, 2]) / .010 + np.abs(P[:, 1] - 1.73) / .105 - 1) * .008, ((-.04, 1.61, -.015), (.04, 1.85, .015))), .002), K2((0, 1.615, 0), (0, 1.645, 0), .016, .013, .003)], .0032, it=1); lc.marca(ouro=f.passo(1.600, 1.610, lc.V[:, 1]), casca=f.passo(1.605, 1.595, lc.V[:, 1])); d['lanca'] = (lc, f.leve_de(lc, 52, .0045))
    gv = []
    for s in S2:  # (greaves leaning on the trunk's foot)
        yy = np.linspace(.0, .37, 120); M = mat(rot_y(.35 * s) @ rot_x(-.10) @ rot_z(.10 * s), (.150 * s, .012, .125)); g = f.veste(yy, 0, 0, np.interp(yy, [0, .05, .20, .32, .37], [.036, .038, .056, .053, .046]), np.interp(yy, [0, .05, .20, .32, .37], [.040, .042, .064, .058, .052]), 260, lambda an, y, t_: (.007 * np.exp(-(an / .16) ** 2) + .010 * np.exp(-((y - .315) / .030) ** 2) * np.exp(-(an / .7) ** 2) + .004 * f.domo(.006 - np.abs(y - .010), .006) + .004 * f.domo(.006 - np.abs(y - .362), .006), dict(ouro=np.maximum(f.domo(.007 - np.abs(y - .010), .004), f.domo(.007 - np.abs(y - .362), .004)), casca=0 * y)), tampa=True); gv.append(g.move(M))
    d['grevas'] = f.junta(*gv); return d


def _aguia(h=.0036):
    """An eagle with its wings raised, seen from the front, its head turned: it stands on a laurel branch. About 1.45 wide with the wings, y 0 its middle; +Z out of the wall. → (body, wing (high, light))."""
    P = [E((0, .005, .060), (.118, .205, .085), 0), E((0, .110, .078), (.108, .110, .078), .05), T_([(0, .170, .080), (.004, .250, .092), (.010, .305, .100)], [.082, .060, .052], .04)]
    P += [E((.020, .328, .108), (.050, .048, .056), .02), K2((.046, .334, .124), (.092, .324, .138), .026, .016, .012), T_([(.080, .332, .136), (.116, .322, .144), (.122, .292, .142)], [.0185, .0130, .0030], .005), T_([(.076, .312, .134), (.098, .304, .138)], [.0110, .0045], .004)]
    P += [T_([(.018, .352, .160), (.050, .352, .154), (.080, .342, .150)], [.007, .009, .005], .006), tira(f.Ellipsoid(v3(.052, .334, .162), (.015, .009, .012)), .003), u(f.Sphere(v3(.050, .334, .1515), .0085), .001), tira(f.Tubo([(.068, .316, .160), (.094, .313, .152)], .0028), .003)]
    for s in S2:
        P += [E((.066 * s, -.150, .082), (.055, .095, .055), .03, rot_z(.10 * s)), K2((.076 * s, -.215, .085), (.082 * s, -.272, .092), .024, .017, .012)]
        for k in (-1, 0, 1): P += [T_([(.082 * s + k * .012, -.274, .100), (.082 * s + k * .030, -.292, .134), (.082 * s + k * .036, -.330, .138)], [.013, .0125, .0040], .005)]
    m = f.barro(P, h, it=2); V = m.V; N = m.normais(); x, y, z = V.T; an = np.arctan2(x, z - .01); fr = f.passo(-.1, .25, N[:, 2])
    fi = (y + .36) / .040; la = ((x / .046 + .5 * (np.floor(fi) % 2)) % 1) - .5; e = 1 - fi % 1; q = e - 1.5 * la * la; pe = np.where(q > 0, 1 - .75 * q, .10) + .28 * np.exp(-(la / .055) ** 2) - .10 * (np.abs(((q * 3 + np.abs(la) * 3) % 1) - .5) > .3); kc = f.passo(.300, .270, y) * f.passo(-.235, -.200, y); d = (pe - .55) * .0125 * kc
    fi2 = (y - .25) / .022; la2 = ((an / TAU * 9 + .5 * (np.floor(fi2) % 2)) % 1) - .5; d = d + f.passo(.255, .285, y) * f.passo(.385, .365, y) * (x < .055) * (np.where((1 - fi2 % 1) - 1.6 * la2 ** 2 > 0, 1 - .8 * (1 - fi2 % 1), .1) - .5) * .0055; m = m.desloca(d * (.3 + .7 * fr)); m.marca(ouro=1, escuro=f.passo(.0088, .0080, np.linalg.norm(V - [.050, .334, .1515], axis=1)))
    ca = []  # (the tail, a fan of seven behind the branch)
    for k in range(-3, 4): g = f.grosso(f.pena(.30 - .012 * abs(k), .070, 0, .04, (40, 13)), (40, 13), .010); ca.append(g.r(rot_z(PI + k * .15)).t(k * .012, -.150, .042 - .004 * abs(k)))
    ra = [f.varre(f.redonda(10, .017, .017), f.suave([(-.300, -.318, .075), (-.10, -.302, .100), (.10, -.306, .100), (.300, -.290, .075)], 50), escala=np.linspace(.8, 1.1, 50)[:, None] * [1, 1])]
    for s in S2:
        for k in range(7): c = .12 + .032 * k; lf = f.folha(.115, .042, lambda q: (q, .12 * math.sin(q * 2.6)), n=(16, 9), fundo=.3, nervura=.16, esp=.005, base=.1); ra.append(lf.r(rot_z(-s * (PI / 2 + (.42 if k % 2 else -.38)))).t(s * c, -.302 - .008 * s * (c / .3), .098 + .004 * (k % 3)))
    for q in ca + ra: q.marca(ouro=1, escuro=0)
    aa, al = gr.asa_plana(.72, 9, 9, esp=.026, quinas=84, miolo=9, curva=.03, larga=1.02, enrola=-.10, px=.0012); R = mat(rot_y(-.16), (.070, .045, .055)) @ mat(rot_z(-.46)); aa.marca(ouro=1, escuro=0); frente = lambda q: f.enxuga(f.Malha(q.V, q.tri()[q.normais()[q.tri()].mean(1)[:, 2] > -.5], q.A, q.uv)); return f.junta(m, *ca, *ra), (aa.move(R), frente(al).move(R))


def _nicho():
    """The aedicule: a sill on two scrolls, two columns of yellow marble, a panel of porphyry under a gilded shell, a pediment with a wreath. 1.60 × 3.80 × .40, its back the wall (z 0); the statue's floor at y .42."""
    p = []; add = lambda n, a, l, v=None, **k: p.append(Peca(n, a, l, v, modelo='nicho', **{'id': 1, 'gaiola': .014, **k})); I = np.eye(4); ES = f.ESPELHO; T = lambda x, y, z=0.: mat(t=(x, y, z)); OV = f.ovos(256, 256, .8); CO = f.contas(512, 256); FO = f.folhas_agua(256, 256, .7); FE = festao(); D_ = .40
    def lados(y0, pr, rel, n, pe=.8, W=1.60, d=D_, **k): a, l = volta(W / 2, d, pr, (0, 3), rel, retas={(0, 1), (3, 0)}, **{'h': .0024, 'passo_': .0024, **k}); M = T(W / 4, y0, d / 2); add(n, a, l, [M, ES @ M], peso=pe)
    def rs(x, L, y, r): k = on(y, .026, .058); H = le_img(OV, x, 1 - fx(y, .026, .058), .0333, 1.0) * k; k2 = on(y, .092, .106); H2 = le_img(CO, x, fx(y, .092, .106), .0333, 1.0) * k2; return H * .008 + H2 * .005, dict(ouro=f.passo(.1, .3, H2), porf=np.where(k, f.passo(.2, .08, H), 0), louro=0 * y)
    lados(.30, (('p', -.20, 0), ('p', -.045, 0), ('p', -.040, .020), ('p', -.038, .024), ('r', -.006, .060, .15, 3), ('p', 0, .063), ('p', 0, .118), ('p', -.004, .120), ('p', -.20, .120)), rs, 'soleira', 1.0)
    # (the two consoles under the sill: a scroll in profile, a leaf down its front)
    e_, r_ = f.espiral(.070, 1.7, .2, 100, 1); W_ = .115; yy = np.linspace(0, .30, 160); pf = np.interp(yy, [0, .03, .10, .18, .24, .30], [.060, .075, .105, .165, .235, .260]); pf = nd.gaussian_filter1d(pf, 6, mode='nearest')
    X, Y = np.meshgrid(np.linspace(-W_ / 2, W_ / 2, 90), yy, indexing='ij'); lf = np.sqrt(np.clip(1 - (np.abs(X) / (.046 * np.sin(np.clip((Y + .01) / .27, 0, 1) ** .6 * PI * .93 + .15) * (.82 + .18 * np.abs(np.sin(Y * 62))) + 1e-4)) ** 4, 0, 1)) * (Y < .262); hz = lf * .016 * (.6 + .4 * np.exp(-(X / .006) ** 2)) + .006 * (np.abs(X) > .048); fr = f.grade(np.stack([X, Y, pf[None] + hz], -1), A=dict(ouro=f.passo(.1, .3, lf).ravel(), porf=0, louro=0)); L2 = [f.grade(np.stack([np.full((160, 40), s * W_ / 2) + s * .004 * np.sin(np.linspace(0, 1, 40)[None] * PI * 3) ** 2, np.repeat(yy[:, None], 40, 1), pf[:, None] * np.linspace(0, 1, 40)[None]], -1), vira=s > 0, A=dict(ouro=0, porf=0, louro=0)) for s in S2]
    iy = np.array([0, 26, 60, 98, 128, 159]); pp = np.stack([yy[iy], pf[iy] + .006], 1); Vf = np.concatenate([[(-W_ / 2, a_, b_), (W_ / 2, a_, b_)] for a_, b_ in pp]); Ff = np.concatenate([[(2 * i, 2 * i + 1, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 2)] for i in range(5)]); s_ = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(pp, axis=0).T))]); fl = f.Malha(Vf, Ff, uv=np.stack([Vf[:, 0] + W_ / 2, np.repeat(s_, 2)], 1)); sl = []
    for s in S2: Vs = np.concatenate([[(s * W_ / 2, a_, 0), (s * W_ / 2, a_, b_)] for a_, b_ in pp]); sl.append(f.Malha(Vs, Ff if s > 0 else Ff[:, ::-1], uv=np.stack([Vs[:, 2] + (.2 if s > 0 else .5), Vs[:, 1]], 1)))
    for q in sl: 
        c = q.V[q.F].mean(1); n_ = np.cross(q.V[q.F[:, 1]] - q.V[q.F[:, 0]], q.V[q.F[:, 2]] - q.V[q.F[:, 0]]); q.F = np.where((n_[:, 0] * c[:, 0] < 0)[:, None], q.F[:, ::-1], q.F)
    add('consola', f.junta(fr, *L2), f.fecha_normais(f.junta(fl, *sl), 40), [T(.62, 0), T(-.62, 0)], peso=.95, gaiola=.026)
    # the columns: base, plain shaft, a bell of acanthus with its corner scrolls
    XC, ZC = .660, .255; Pb, Qb = f.perfil(('p', .001, 0), ('p', .100, 0), ('p', .100, .034), ('p', .096, .035), ('r', .096, .062, .5, 3), ('c', .083, .082, .3, 2), ('r', .083, .098, .5, 3), ('p', .0745, .100), h=.0018); add('col-base', f.torno(Pb, 160, lambda U, V, an, y: (0 * an, dict(ouro=on(y, .062, .064) * 1.0, porf=0 * an, louro=0 * an))), f.torno_leve(Qb[1:], 18, quina=50), [T(s * XC, .42, ZC) for s in S2], peso=.9)
    yf = np.linspace(0, 1.86, 60); Pf = np.stack([.0745 - .0095 * (yf / 1.86) ** 1.6, yf], 1); add('col-fuste', f.torno(Pf, 120, lambda U, V, an, y: (0 * an, dict(ouro=0 * an, porf=0 * an, louro=0 * an))), f.torno_leve(Pf[[0, 30, 59]], 18), [T(s * XC, .52, ZC) for s in S2], id=2, peso=.45)
    Pc, Qc = f.perfil(('p', .065, 0), ('r', .065, .016, .5, 2), ('p', .066, .018), ('c', .082, .135, .06, 3), ('p', .108, .168), ('p', .001, .170), h=.0012)
    def rk(U, V, an, y):
        fo = 0; 
        for n_, y1_, fa, al_ in ((8, .078, 0, .016), (8, .122, .5, .013)): w = fx(y, .018, y1_); q = np.abs((an * n_ / TAU + fa) % 1 - .5) * 2; la = np.sin(np.clip(w, 0, 1) ** .6 * PI * .92 + .22) * (.82 + .18 * np.abs(np.sin(w * PI * 4))); g = np.sqrt(np.clip(1 - (q / np.maximum(la, .03)) ** 4, 0, 1)) * on(w, 0, .999); fo = np.maximum(fo, g * al_ * (.55 + .45 * w + .3 * np.exp(-(q / .10) ** 2)))
        a4 = np.abs((an * 4 / TAU + .5) % 1 - .5) * 2; vo = np.exp(-(((a4 - 1) * .075) / .017) ** 2 - ((y - .140) / .020) ** 2); return fo * (1 + 0 * an) + vo * .030, dict(ouro=np.maximum(f.passo(.004, .008, fo), f.passo(.3, .6, vo)), porf=0 * an, louro=0 * an)
    add('col-capitel', f.torno(Pc, 520, rk), f.torno_leve(Qc, 20, quina=60), [mat(rot_y(PI / 4 * 0), (s * XC, 2.38, ZC)) for s in S2], peso=1.25, gaiola=.034); add('abaco', f.caixa_alta(.215, .026, .215, .003, .003, lambda fa, a, b_: (0 * a, dict(ouro=0 * a, porf=0 * a, louro=0 * a))), f.caixa(.215, .026, .215, .003), [T(s * XC, 2.563, ZC) for s in S2], peso=.6)
    # the panel behind: porphyry in a white frame, the shell opening over it
    def fundo(X, Y):
        y = Y + 1.077; q = np.maximum(np.abs(X) - .552, .055 - y); q = np.maximum(q, y - 2.10); fr = f.domo(.016 - np.abs(q), .012); ov = 0; cy = 1.660; r = np.hypot(X, y - cy); an = np.arctan2(X, y - cy); R_ = .420; co = (r < R_) & (y > cy); n_ = 13; g = np.abs(np.sin((an / PI + .5) * PI * n_ / 1.0 * 1.0 + PI / 2 * 0)) ; g = np.abs(np.cos((an / PI) * n_ * PI / 1.0 * .5 * 2)) if False else np.abs(np.sin((an + PI / 2) * n_)) ; bo = R_ * (1 - .055 * (1 - g ** .6)); de = np.where(co & (r < bo), .012 + .040 * (r / R_) ** 1.2 * (.45 + .55 * g ** .7), 0); um = f.domo(.055 - np.hypot(X, (y - cy - .01) * 1.1), .04) * .034 * (y > cy - .045); im = f.domo(.013 - np.abs(y - cy + .020), .010) * (np.abs(X) < .47) * .014; h_ = np.maximum.reduce([fr * .014, de, um, im]); return h_, dict(ouro=np.maximum.reduce([f.passo(.004, .010, de), f.passo(.004, .01, um)]), porf=((q < -.014) & (h_ < .002)) * 1.0, louro=0 * X)
    add('fundo', f.placa(1.34, 2.154, 600, 980, fundo), f.placa(1.34, 2.154, 2, 2), [T(0, .42 + 1.077, .012)], peso=.62, gaiola=.06)
    # the entablature, dentils under it; the pediment, its field with a wreath
    def re(x, L, y, r):
        k = on(y, .052, .128); H = le_img(FE[0], x, fx(y, .050, .130), .20, 1.0) * k; f_ = le_img(FE[1], x, fx(y, .050, .130), .20, 1.0) * k; o_ = le_img(FE[2], x, fx(y, .050, .130), .20, 1.0) * k; k2 = on(y, .136, .168); de = k2 * ((x / .040) % 1 > .40); return np.where(k, H * .010, 0) + np.where(k2, np.where(de, 0, -.018), 0), dict(ouro=o_, louro=f_, porf=np.where(k, H < .05, k2 & ~de) * 1.0)
    lados(2.576, (('p', -.24, 0), ('p', -.045, 0), ('p', -.045, .022), ('p', -.040, .024), ('p', -.040, .046), ('p', -.034, .048), ('p', -.044, .052), ('p', -.044, .130), ('p', -.034, .134), ('p', -.022, .136), ('p', -.022, .168), ('p', -.018, .170), ('p', 0, .172), ('p', 0, .200), ('c', .018, .224, .12, 3), ('p', .018, .230), ('p', -.30, .230)), re, 'entablamento', 1.05)
    y0 = 2.806; tg = .40; XR = .818; Hh = XR * tg; TX = 1.40; 
    def ti(X, Y): r = np.hypot(X, Y - .115); an = np.arctan2(X, Y - .115); s_ = np.abs(an); LO = LO_; H = le_img(LO, (PI - s_) * .080 + .01, fx(r, .058, .098), .036, 1.0) * on(r, .058, .098) * (s_ < PI); fi = 0; 
    LO_ = louros()
    def tim(X, Y):
        y = Y + .16; r = np.hypot(X, y - .125); an = np.arctan2(X, y - .125); s_ = np.abs(an); H = le_img(LO_, (PI - s_) * .078, fx(r, .058, .098), .0392, 1.0) * on(r, .058, .098); ro = le_img(f.roseta(256, 256, 8, 2), X + .046, y - .125 + .046, .092, .092, False) * (r < .046); fi = 0
        for s in S2: L = f.suave([(s * .02, .028), (s * .12, .050), (s * .20, .020), (s * .30, .055), (s * .40, .026), (s * .50, .034)], 60); fi = np.maximum(fi, f.risco(X, y, L, np.linspace(.010, .014, 60)))
        h_ = np.maximum.reduce([H * .020, ro * .020, fi * .010]); return h_, dict(ouro=f.passo(.0012, .003, h_), porf=(h_ < .0012) * 1.0, louro=0 * X)
    lt = f.Malha([(-.78, 0, 0), (.78, 0, 0), (0, .312, 0)], np.array([(0, 1, 2)]), uv=np.array([(0, 0), (1.56, 0), (.78, .312)])); add('timpano', f.placa(1.56, .32, 900, 190, tim).t(0, .16, 0), lt, [T(0, y0, .300)], peso=.80, gaiola=.03)
    pr = (('p', -.27, 0), ('p', .030, 0), ('p', .034, .010), ('p', .062, .012), ('p', .062, .040), ('c', .085, .070, .12, 3), ('p', .086, .076), ('p', -.31, .076)); De, Ce = f.perfil(*pr, h=.0026); n_ = 2; Lr = XR / n_
    def rampa(Q, nn, det):
        X, J = np.meshgrid(np.linspace(0, Lr, nn), np.arange(len(Q)), indexing='ij'); r, y = Q[J, 0], Q[J, 1]; H = le_img(FO, X, fx(y, .041, .070), .0372, 1.0) * on(y, .041, .070) * (r > .055) if det else 0 * X; l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); g = f.grade(np.stack([X, y0 + (XR - X) * tg - .012 + y, .30 + r + H * .006], -1), uv=np.stack([X, l[J]], -1), A=dict(ouro=f.passo(.15, .35, H).ravel(), porf=0, louro=0)); T3 = g.tri(); ar = np.cross(g.V[T3[:, 1]] - g.V[T3[:, 0]], g.V[T3[:, 2]] - g.V[T3[:, 0]]); g.F = g.F if ar[:, 2].sum() > 0 else g.F[:, ::-1]; return g
    a, l = rampa(De, 300, True), rampa(Ce, 2, False); add('empena', a, _leve(l, 38), [M @ T(i * Lr, -i * Lr * tg) for i in range(n_) for M in (I, ES)], peso=.95, gaiola=.02); ce = Ce + 0; Vc = np.array([(XR, y0 - .012 + y, .30 + r) for r, y in Ce]); k = len(Vc); c = Vc.mean(0); Fc = np.array([(i, (i + 1) % k, k) for i in range(k)]); mc = f.Malha(np.concatenate([Vc, [c]]), Fc, uv=np.concatenate([Vc, [c]])[:, [2, 1]] * [-1, 1]); nx_ = np.cross(mc.V[Fc[:, 1]] - mc.V[Fc[:, 0]], mc.V[Fc[:, 2]] - mc.V[Fc[:, 0]])[:, 0].sum(); mc.F = mc.F if nx_ > 0 else mc.F[:, ::-1]; add('empena-ponta', mc.copia().marca(ouro=0, porf=0, louro=0), mc, [I, ES], peso=.4); return p


def _marmores(tam):
    por = {}; P = lambda mo, n, a, l, v=None, **k: por.setdefault(mo, []).append(Peca(mo[-3:] + '-' + n, a, l, v, modelo=mo, **{'id': 1, 'gaiola': .020, **k})); S = .955; YB = .100; BO = .165; T = lambda y, s=1.0: mat(t=(0, y, 0), s=s)
    pa, pl = _placa_redonda(); th = np.linspace(-1.35, PI / 2, 120); esf = lambda n: np.stack([np.maximum(np.cos(th[::n]), 1e-4) * BO, np.sin(th[::n]) * BO], 1); y0 = YB + BO * .80; bo = f.torno(esf(1), 200, lambda U, V, an, y: (0 * an + .003 * np.exp(-((y + .5 * BO * np.sin(an)) / .010) ** 2), dict(ouro=1))).t(0, y0, .0); bl = f.torno_leve(np.concatenate([esf(17)[:-1], [[0, BO]]]), 18, quina=70).t(0, y0, 0)
    c, co, pal, (aa, al) = _vitoria(); M = T(y0 + BO - .012, S); c = c.move(M); lv = f.leve_de(c, 3000, .0085, angulo=62, peso=lambda V: np.where(V[:, 1] > y0 + BO + 1.40, .22, np.where(V[:, 1] > y0 + BO + .95, .6, 1.0))); i = f.ilhas(lv.uv, lv.tri()); hy = np.bincount(i, lv.V[:, 1]) / np.maximum(np.bincount(i), 1); lv.uv = lv.uv * np.where(hy > y0 + BO + 1.42, 1.6, 1.0)[i][:, None]
    P('estatua-vitoria', 'corpo', c, lv, gaiola=.024); co, pal = co.move(M), pal.move(M); P('estatua-vitoria', 'coroa', co, f.leve_de(co, 420, .0055), id=3, gaiola=.012, peso=1.2); P('estatua-vitoria', 'palma', pal, f.leve_de(pal, 460, .0060), id=3, gaiola=.014); P('estatua-vitoria', 'asa', aa.move(M), al.move(M), [np.eye(4), f.ESPELHO], id=1, gaiola=.034, peso=.95); P('estatua-vitoria', 'plinto', pa, pl, peso=1.0, id=1); P('estatua-vitoria', 'globo', bo, bl, id=3, gaiola=.010, peso=.7)
    d = _trofeu(); M = T(YB - .002, .985); mv = lambda x: x.move(M); q = gr.outra(por['estatua-vitoria'][-2], np.eye(4)); q.modelo = 'estatua-trofeu'; por['estatua-trofeu'] = [q]
    P('estatua-trofeu', 'tronco', mv(d['tronco']), f.leve_de(mv(d['tronco']), 520, .0075), id=4); k = mv(d['couraca']); P('estatua-trofeu', 'couraca', k, f.leve_de(k, 1250, .0065), id=5, peso=1.05); k = mv(d['elmo']); P('estatua-trofeu', 'elmo', k, f.leve_de(k, 780, .0055), id=5, peso=1.25); k = mv(d['grevas']); P('estatua-trofeu', 'grevas', k, f.leve_de(k, 300, .006), id=5)
    a, l = d['escudo']; P('estatua-trofeu', 'escudo', a, l, [M @ mat(rot_y(.42 * s) @ rot_z(.2 * s), (.205 * s, 1.200, .095), .85) for s in S2], id=5, gaiola=.014, peso=1.1); a, l = d['lanca']; P('estatua-trofeu', 'lanca', a, l, [M @ mat(rot_z(-r_) @ rot_y(r2), (x, y, z)) for x, y, z, r_, r2 in ((-.245, .27, -.075, .235, .3), (.245, .27, -.095, -.235, -.3), (-.115, .30, -.120, .175, .2), (.115, .30, -.135, -.175, -.2))], id=5, gaiola=.008)
    b, (aa, al) = _aguia(); lv = f.leve_de(b, 1450, .0070, peso=lambda V: np.where(V[:, 1] > .24, .3, 1.0)); lv = f.enxuga(f.Malha(lv.V, lv.tri()[lv.V[lv.tri()][:, :, 2].max(1) > .012], uv=lv.uv)); P('aguia', 'corpo', b, lv, id=3, peso=1.0); P('aguia', 'asa', aa, al, [np.eye(4), f.ESPELHO], id=3, gaiola=.032, peso=.85)
    # (the wreath round it: a quarter of real leaves baked on a band, four times; its ribbons)
    a = np.linspace(0, PI / 2, 9); R_ = .545; lar = .070; sec = [(-lar, .004), (-lar * .55, .040), (0, .052), (lar * .55, .040), (lar, .004)]; G = np.array([[((R_ + r_) * math.sin(q_), (R_ + r_) * math.cos(q_), z_) for r_, z_ in sec] for q_ in a]); al_ = f.grade(G, uv=np.stack(np.meshgrid(a * R_, [q_[0] + .1 for q_ in sec], indexing='ij'), -1)); al_.F = al_.F if al_.normais()[:, 2].mean() > 0 else al_.F[:, ::-1]; ws = f.junta(*_coroa(R_, 24, .125, .054, z=.012, abre=.50)).marca(ouro=1, escuro=0); so_ = lambda m, M_: f.enxuga(f.Malha(m.V, m.tri()[(lambda c: (c[:, 0] > -.10) & (M_ * c[:, 1] > -.10))(m.V[m.tri()].mean(1))], m.A)); lb = f.Malha(al_.V * [1, -1, 1], al_.tri()[:, ::-1], uv=al_.uv)
    P('aguia', 'coroa-alto', so_(ws, 1), _leve(al_, 75), [np.eye(4), f.ESPELHO], id=3, gaiola=.050, peso=.85); P('aguia', 'coroa-baixo', so_(ws, -1), _leve(lb, 75), [np.eye(4), f.ESPELHO], id=3, gaiola=.050, peso=.85)
    ft = f.suave([(.0, -.545, .055), (.120, -.600, .050), (.215, -.590, .035), (.300, -.655, .030), (.420, -.650, .022), (.475, -.700, .015)], 80); w_ = np.linspace(.75, 1.35, 80); fa = f.varre(np.array([(-.006, -.024), (.006, -.024), (.006, .024), (-.006, .024)])[[0, 1, 2, 3]], ft, escala=np.stack([0 * w_ + 1, w_], 1), up=(0, 0, 1)); fl = f.varre(np.array([(.006, -.024), (.006, .024)]), ft[np.linspace(0, 79, 10).astype(int)], escala=np.stack([0 * w_ + 1, w_], 1)[np.linspace(0, 79, 10).astype(int)], up=(0, 0, 1), sec_fecha=False, tampas=False); fl = _leve(fl, 80); fl.F = fl.F if fl.normais()[:, 2].mean() > 0 else fl.F[:, ::-1]; P('aguia', 'fita', fa.marca(ouro=1, escuro=0), f.fecha_normais(f.Malha(fl.V, fl.F, uv=fl.uv), 80), [np.eye(4), f.ESPELHO], id=3, gaiola=.010, peso=.8)
    no = f.barro([E((0, -.548, .060), (.040, .046, .030)), E((0, -.548, .078), (.026, .030, .020), .01)], .004, it=1); V = no.V; no = no.desloca(.003 * np.sin(V[:, 1] * 260)).marca(ouro=1, escuro=0); P('aguia', 'no', no, f.leve_de(no, 70, .006), [np.eye(4), mat(t=(0, 1.092, 0))], id=3, gaiola=.010)
    por['nicho'] = _nicho(); L = []; vis = set()
    for q in por['nicho']: q.id = {1: 1, 2: 6}[q.id]
    for mo in por:
        for q in por[mo]:
            if id(q.leve) not in vis: vis.add(id(q.leve)); L.append(q)
    dens = f.empacota(L, tam, 5); print('  marmores: densidade %.0f pontos/m' % dens, {mo: (sum(len(q.leve.tri()) * len(q.vezes) for q in x), {q.nome[4:]: len(q.leve.tri()) for q in x}) for mo, x in por.items()}, {mo: np.round(np.ptp(np.concatenate([q.leve.move(M_).V for q in x for M_ in q.vezes]), 0), 2).tolist() for mo, x in por.items()}, flush=True); return por, f.grava(L, tam, ('ouro', 'louro', 'porf', 'casca', 'verm', 'escuro', 'olho', 'labio'), ao_longe=.55, ao_perto=.03), dens


@feito
def marmores(tam=1024):
    p, m, dens = assado('marmores', lambda: _marmores(tam)); T = t.Tela(m, dens); ou, lo, po = T['ouro'], T['louro'], T['porf']; um = np.ones_like(T.P); T.poe(t.marmore(T, C_['marmore'], '#8d8478', .7, .22, .28, .6)); T.poe(t.marmore(T, C_['amarelo'], '#8a4a24', .20, .55, .22, .3, s=5), T.id(6)); T.poe(t.marmore(T, C_['porfiro'], '#a8806f', .05, .20, .26, .1, s=7), po * T.id(1))
    T.poe(t.bronze(T, tom=(.48, .28, .13), rug=.35, quanto=.40), T.id(5)); T.poe(t.madeira(T, (0, 1, 0), '#5f4128', '#26150c', .02, .6), np.maximum(T.id(4), T['casca'] * T.id(5))); T.poe(t.tinta_terra(T, '#7a2320', .8, .1, '#4a1512'), T['verm'] * T.id(5)); T.suja('#2c2118', .85, .15, 1 - .5 * T.id(6)); T.gasta(.4, 1.12); T.poe((t.lin('#c98f74') * um, .45, 0.0, 0.0), T['labio'] * T.id(1) * .35)
    T.poe((t.lin('#4a3524') * um, .5, 0.0, 0.0), T['olho'] * T.id(1) * .55); T.poe(t.ouro(T, rug=.33, falha=.03), np.maximum(np.maximum(ou, lo), T.id(3))); T.poe((t.lin('#140b06') * um, .15, 0.0, 0.0), T['escuro'] * T.id(3))
    guarda('marmores', dict(marmores=dict(t=T.fim(ao=.92))), {n: dict(lods=f.lods(q), anc=dict(piso=(0, .42, .20)) if n == 'nicho' else None) for n, q in p.items()})


# ------------------------------ the leaf of the inner doors ------------------------------
PAINEIS = ((.17, .80), (.95, 1.55), (1.70, 2.43))  # (the three panels: y0, y1; all of them x .15 … 1.05)


def _talha(X, Y):
    """The leaf's carving at the points (X, Y), metres from its foot and its hinge → (metres out of the leaf's middle, {masks}). 3 cm the boards, 1.6 the panels' ground, the carving up to 6."""
    Z = np.full(X.shape, .030); z0 = np.zeros_like(X); ou, br, de, fu = z0.copy(), z0.copy(), z0.copy(), z0.copy(); OV = f.ovos(512, 512, .8); CO = f.contas(512, 256); RO = f.roseta(512, 512, 8, 3); LO = louros()
    de = np.where((np.abs(X - .6) < .45) & np.any([on(Y, a, b) for a, b in ((-1, .17), (.80, .95), (1.55, 1.70), (2.43, 9))], 0), 1.0, 0)  # (the rails' grain lies down)
    for x in (.15, 1.05): Z = Z - .0028 * np.exp(-((X - x) / .0016) ** 2) * np.where(de > 0, 0, 1) * np.all([~on(Y, a, b) for a, b in PAINEIS], 0)
    for a, b in PAINEIS:
        cy, my = (a + b) / 2, (b - a) / 2; qx, qy = .45 - np.abs(X - .6), my - np.abs(Y - cy); q = np.minimum(qx, qy); lat = qx < qy; s_ = np.where(lat, Y - cy, X - .6); k = q > -.014
        pf = np.interp(q, [-.014, -.013, -.004, .002, .006, .008, .040, .044, .048, .058, .060, .092, .100], [.030, .0345, .0375, .0345, .034, .043, .0345, .030, .0225, .0205, .016, .016, .0195]); Z = np.where(k, pf, Z); w1 = np.where(lat, (2 * my - .012) / round((2 * my - .012) / .036), .888 / 25)
        H = le_img(OV, s_ + w1 / 2, 1 - fx(q, .007, .0405), 1.0, 1.0) if False else le_img(OV, s_ / w1 + .5, 1 - fx(q, .007, .0405), 1.0, 1.0) * on(q, .0072, .0402); Z = Z + H * .0085 - .0040 * on(q, .0072, .0402); w2 = np.where(lat, (2 * my + .02) / round((2 * my + .02) / .030), .92 / 31); H2 = le_img(CO, s_ / w2, fx(q, -.0125, .0015), 1.0, 1.0) * on(q, -.0125, .0015); Z = Z + H2 * .0035
        fu = np.where(q > .060, 1, fu)
    # the bronzes on the rails and the stiles: a rosette on every crossing, smaller ones along the rails, nails up the stiles
    for y in (.085, .875, 1.625, 2.515):
        for x, r in ((.075, .046), (.30, .036), (.60, .046), (.90, .036), (1.125, .046)):
            h_ = le_img(RO, X - x + r, Y - y + r, 2 * r, 2 * r, False) * (np.hypot(X - x, Y - y) < r); m = h_ > .02; an = f.domo(r * 1.10 - np.hypot(X - x, Y - y), .006) * (np.hypot(X - x, Y - y) > r * .92); Z = np.where(m, .034 + h_ * .30 * r, Z); Z = np.where(an > 0, np.maximum(Z, .030 + an * .0075), Z); br = np.where(m | (an > .01), 1, br); ou = np.where((h_ > .72) | (an > .75), 1, ou)
    for a, b in PAINEIS:
        for y in np.linspace(a + .09, b - .09, 4):
            for x in (.075, 1.125): d = f.domo(.0145 - np.hypot(X - x, Y - y), .0145); Z = np.where(d > 0, .030 + d * .012, Z); br = np.where(d > 0, 1, br)
    # above: the wreath, its two branches tied at the foot, the ribbons' ends flying; a full rose within
    cx, cy = .6, 2.088; g = np.zeros_like(X); y_ = Y
    for sg in S2:
        th = np.linspace(PI - .12, .10, 90); L = np.stack([.198 * np.sin(th), .198 * np.cos(th)], 1); Xs = (X - cx) * sg if sg > 0 else ((X - cx) * -1)[:, ::-1]; G, M = _folhinhas(np.zeros_like(X), Xs, Y - cy, L, .036, .100, .043, .60); G = G if sg > 0 else G[:, ::-1]; g = np.maximum(g, G)
        for k, q_ in enumerate(np.linspace(PI - .5, .35, 7)):
            for dr in (.034, -.030): r = .198 + dr; b_ = f.domo(.0105 - np.hypot(X - cx - sg * r * math.sin(q_), Y - cy - r * math.cos(q_)), .0105); g = np.maximum(g, (b_ > 0) * (.62 + .36 * b_))
        for pts, w0, w1 in ((((.012, -.205), (.080, -.250), (.140, -.235), (.215, -.270), (.330, -.245)), .012, .020), (((.010, -.215), (.050, -.265), (.110, -.283), (.180, -.262), (.250, -.283)), .010, .016)): L = f.suave([(cx + sg * a, cy + b) for a, b in pts], 60); fi = f.risco(X, Y, L, np.linspace(w0, w1, 60)); g = np.maximum(g, fi * (.30 + .10 * np.sin((X - cx) * sg * 40)))
        for a_ in (.0,): lz = f.ell(X, Y, cx + sg * .040, cy - .205, .036, .019) ; g = np.maximum(g, f.domo(lz, .016) * .60 * (1 - .5 * np.exp(-(lz / .004) ** 2)))
    g = np.maximum(g, f.domo(.017 - np.hypot(X - cx, Y - cy + .205), .012) * .92); r = .098; h_ = le_img(RO, X - cx + r, Y - cy + r, 2 * r, 2 * r, False) * (np.hypot(X - cx, Y - cy) < r); g = np.maximum(g, h_ * .85); Z = np.where(g > .01, np.maximum(Z, .0185 + g * .036), Z)
    # below: two torches crossed over a swag of laurel and fruit
    cy = .475; g = np.zeros_like(X); FE = festao(); h_ = le_img(FE[0], X - .6 + .33, Y - .262, .66, .292) * (np.abs(X - .6) < .3645) * on(Y, .263, .55); g = np.maximum(g, h_ * .80)
    for n, sg in enumerate((1, -1)):
        A0, A1 = np.array([.6 - sg * .225, .262]), np.array([.6 + sg * .165, .600]); D = f.nrm(A1 - A0); L_ = np.linalg.norm(A1 - A0); a, b = X - A0[0], Y - A0[1]; t_ = (a * D[0] + b * D[1]) / L_; c = -a * D[1] + b * D[0]; R = np.interp(t_, [0, .02, .06, .08, .80, .84, .90, .92, 1.0, 1.03], [.006, .014, .014, .0105, .0185, .026, .028, .023, .038, .041]); d = np.where((t_ > 0) & (t_ < 1.03), R - np.abs(c), -1)
        co = np.sqrt(np.clip(1 - (c / np.maximum(R, 1e-4)) ** 2, 0, 1)); h1 = (.40 + .52 * co * (.6 + 12 * R)) - .16 * (np.abs(((t_ * 9 + c / R * .45 * sg) % 1) - .5) > .40) * on(t_, .09, .79) - .14 * on(t_, .92, 1.0) * (np.abs(np.sin(c / R * 7)) < .35); m = d > 0; g = np.where(m, np.maximum(h1 + .10 * n, .2), g)
        o = A0 + D * L_ * 1.02
        for lx, l, w, al in ((-.026, .100, .030, .62), (.026, .096, .030, .64), (-.012, .140, .032, .76), (.013, .128, .030, .80), (.0, .108, .026, .92)):
            q = np.linspace(0, 1, 40); up = np.array([.15 * sg, 1.0]); up = up / np.linalg.norm(up); pr = np.array([up[1], -up[0]]); P = o + np.outer(q * l, D * .35 + up * .65) + np.outer(lx * (1 - q ** 1.5) + .010 * np.sin(q * 5 + lx * 90) * q, np.array([D[1], -D[0]])); fl = f.risco(X, Y, P, w * .5 * (1 - q) ** .7 * (.75 + .9 * q) + .0008); g = np.where(fl > .02, np.maximum(g * 0, al * (.45 + .55 * fl)), g)
    no = f.domo(.034 - np.hypot(X - .6, (Y - .458) * 1.1), .026); g = np.where(no > .02, np.maximum(g, .85 + .3 * no * (.75 + .25 * np.cos(np.arctan2(X - .6, Y - .458) * 8))), g); Z = np.where(g > .01, np.maximum(Z, .0185 + g * .034), Z)
    PA = f.palmeta(512, 512, 1.0, 11, 1.4, .16); u_ = np.abs(X - .6) - .188; h_ = le_img(PA, Y - 1.25 + .112, u_, .224, .175, False) * on(u_, 0, .175) * (np.abs(Y - 1.25) < .112); Z = np.where(h_ > .02, np.maximum(Z, .0185 + h_ * .024), Z)
    # (behind the lion's head a disc of bronze, a laurel round it between two threads)
    r = np.hypot(X - .6, Y - 1.25); an = np.arctan2(X - .6, Y - 1.25); m = r < .188; pf = np.interp(r, [0, .118, .124, .130, .134, .172, .176, .186, .188], [.024, .024, .031, .031, .027, .027, .031, .031, .020]); H = le_img(LO, np.abs(an) / PI * 12, fx(r, .134, .172), 1.0, 1.0) * on(r, .134, .172); ra = np.abs(np.sin(an * 24)) * on(r, .05, .118); Z = np.where(m, pf + H * .0095 - .0022 * ra, Z); br = np.where(m, 1, br); ou = np.where(m & (on(r, .1225, .1315) | on(r, .1745, .187)), 1, ou); fu = np.where(m, 0, fu); return Z, dict(ouro=ou, bronze=br, deita=de, fundo=fu)


def _aldrava():
    """The knocker: a lion's head pressed as a bronze-founder presses it, its mane in flames, a ring in its jaws. In the leaf's frame."""
    cb, _ = _cabeca(.0034); J = f.barro([E((0, .000, -.050), (.150, .155, .105), 0), E((0, -.115, -.020), (.115, .100, .095), .04)], .010, it=1); ls = f.juba(J, lambda V: (np.hypot(V[:, 0] / .116, (V[:, 1] + .01) / .120) > .88) & (V[:, 2] > -.07), lambda V: f.nrm(V * [1, 1, 0]) * 1.0 + v3(0, -.45, -.25), .042, .135, .062, .034, semente=6, ponta=.7, onda=.25); ls += f.juba(J, lambda V: (np.hypot(V[:, 0] / .150, (V[:, 1] + .01) / .155) > .80) & (V[:, 2] > -.10), lambda V: f.nrm(V * [1, 1, 0]) * 1.2 + v3(0, -.40, -.45), .055, .135, .070, .034, semente=9, ponta=.7, onda=.25)
    M = np.diag([.56, .56, .185, 1.0]); M[:3, 3] = (.6, 1.268, .0440); k = f.junta(cb, J, *ls).move(M); k = f.enxuga(f.Malha(k.V, k.tri()[k.V[k.tri()][:, :, 2].max(1) > .020])); y0 = 1.268 - .082 * .56
    th = np.linspace(0, TAU, 120, endpoint=False); C = np.stack([.6 + .072 * np.sin(th), 1.150 + .072 * np.cos(th), .069 + .010 * np.cos(th)], 1); e = 1 + .35 * np.exp(-((np.abs(th - PI)) / .5) ** 2); a = f.varre(f.redonda(20, .0078), C, escala=np.stack([e, e], 1), fecha=True, up=(0, 0, 1), relevo=lambda U, V: .0011 * np.sin(U / .0085 * 2) * 1.0); th = np.linspace(0, TAU, 25)[:-1]; C = np.stack([.6 + .072 * np.sin(th), 1.150 + .072 * np.cos(th), .069 + .010 * np.cos(th)], 1); e = 1 + .35 * np.exp(-((np.abs(th - PI)) / .5) ** 2); l = f.varre(f.redonda(6, .0082), C, escala=np.stack([e, e], 1), fecha=True, up=(0, 0, 1)); return k, (a, _leve(l, 80))


def _porta(tam):
    p = []; O = mat(t=(.6, 1.3, 0)); o_ = lambda q: q[::-1].T; rel = lambda X, Y: (lambda Z, A_: (o_(Z), {k_: o_(np.broadcast_to(v, Z.shape)) for k_, v in A_.items()}))(*_talha(X.T[::-1] + .6, Y.T[::-1] + 1.3)); al = f.placa(1.2, 2.6, 960, 2080, rel); z = al.V[:, 2].reshape(960, 2080)
    nx, ny = 161, 347; zs = nd.gaussian_filter(z, 1.5); X, Y = np.meshgrid(np.linspace(-.6, .6, nx), np.linspace(-1.3, 1.3, ny), indexing='ij'); zl = nd.map_coordinates(zs, [(X + .6) / 1.2 * 959, (Y + 1.3) / 2.6 * 2079], order=1); lv = f.grade(np.stack([X, Y, zl], -1), uv=np.stack([X + .6, Y + 1.3], -1)); r_ = np.hypot(X, Y + .05).ravel(); r2 = np.hypot(X, Y - .788).ravel(); dentro = (r_ < .11); pw = np.where((r2 > .13) & (r2 < .27), .35, np.where((Y.ravel() < -.62) & (Y.ravel() > -1.08) & (np.abs(X.ravel()) < .28), .45, 1.0)); pw = np.where(dentro, 1.0, pw)
    lv = f.decima(f.Malha(lv.V, lv.tri(), uv=lv.uv), 1900, uv='mantem', peso=pw); lv.uv = lv.V[:, :2] + [.6, 1.3]; lv = f.fecha_normais(lv, 50); p.append(Peca('folha', al.move(O), lv.move(O), id=1, gaiola=.034, peso=1.0, modelo='folha-dentro'))
    k, (a, l) = _aldrava(); lk = f.leve_de(k, 860, .0030, peso=lambda V: np.where(np.hypot(V[:, 0] - .6, V[:, 1] - 1.262) < .055, .25, 1.0)); lk = f.enxuga(f.Malha(lk.V, lk.tri()[lk.V[lk.tri()][:, :, 2].max(1) > .026], uv=lk.uv)); p.append(Peca('aldrava', k.marca(bronze=1), lk, id=2, gaiola=.010, peso=2.2, modelo='folha-dentro')); p.append(Peca('argola', a.marca(bronze=1, ouro=0), l, id=2, gaiola=.005, peso=1.6, modelo='folha-dentro'))
    dens = f.empacota(p, tam, 4); print('  porta: densidade %.0f pontos/m' % dens, {q.nome: len(q.leve.tri()) for q in p}, 'z %.3f a %.3f' % (min(q.leve.V[:, 2].min() for q in p), max(q.leve.V[:, 2].max() for q in p)), flush=True); return p, f.grava(p, tam, ('ouro', 'bronze', 'deita', 'fundo'), ao_longe=.25, ao_perto=.02), dens


@feito
def porta(tam=1024):
    p, m, dens = assado('porta', lambda: _porta(tam)); T = t.Tela(m, dens); T.poe(t.madeira(T, (0, 1, 0), '#5e3520', '#23110a', .016, .40)); T.poe(t.madeira(T, (1, 0, 0), '#5e3520', '#23110a', .016, .40, s=11), T['deita'] * T.id(1)); T.cor = T.cor * (1 - .22 * (T['fundo'] * T.id(1))[..., None])
    T.suja('#160b06', .75, .15); T.gasta(.55, 1.45); br = np.maximum(T['bronze'] * T.id(1), T.id(2)); T.poe(t.bronze(T, tom=(.46, .27, .125), rug=.35, quanto=.35), br); T.poe(t.ouro(T, rug=.30, falha=.04), T['ouro'] * br); T.poe(t.ouro(T, rug=.32, falha=.10), f.passo(.35, .8, T.aresta) * T.id(2) * .8); T.cor = T.cor * (1 - .45 * (br * f.passo(.4, .9, T.fundo))[..., None])
    guarda('porta', dict(porta=dict(t=T.fim(ao=.92))), {'folha-dentro': dict(lods=f.lods(p, 640), anc=dict(argola=(.6, 1.078, .066)))})


if __name__ == '__main__': A.main()
