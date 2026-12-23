# asteca_b: the statues, the fires and the furniture of the Aztec halls — «o jaguar e as plumas» (planos/vitrine.md §9): the seated
# jaguar of painted stone, the clay brazier with the rain god's face, the eagle man who holds the pine torch, the gilt screen of the
# four trees, the reed seats of the court, the council's slab on its claws, the leaf of the inner doors, the gold disc, the bracket.
#   VENV/bin/python arte/nobre/povos/asteca_b.py onca [fogos assentos mesa biombo porta miudos] [ver] [tinta]   sculpts, bakes, paints (kept in NOBRE_RASCUNHO)
#   VENV/bin/python arte/nobre/povos/asteca_b.py pacote [--grava]     weighs it beside the draft; --grava writes js/nobre-asteca-4.js
# How the workshop goes: arte/nobre/LEIA.md. --raso: a quick bake to look at (a quarter of the points).
import copy, math, os, pickle, sys, tempfile, time
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.dirname(AQUI)]
os.environ.setdefault('NOBRE_RASCUNHO', os.path.join(tempfile.gettempdir(), 'nobre-asteca-b'))
import forma as f, tinta as t, motivos as mo, relevo as rv
from atelie import Atelie
from cores import ASTECA as COR
from scipy import ndimage as nd, spatial
from forma import Peca, TAU, mat, rot_x, rot_y, rot_z, v3, u, tira, corta, passo

RASO = '--raso' in sys.argv
if RASO: sys.argv.remove('--raso')
ARGS = [q for q in sys.argv if q in ('--grava', 'grande')]; [sys.argv.remove(q) for q in ARGS]
A = Atelie('asteca', herois=('onca',))
feito, assado, guarda = A.feito, A.assado, A.guarda
I4 = np.eye(4); PI = math.pi; F32 = np.float32
VM, RB, TQ, OU, OC, PL, AZ, PR, CD, PE, RS, JU, BA = (COR[k] for k in ('vermelho', 'reboco', 'turquesa', 'ouro', 'ocre', 'pluma', 'azul', 'preto', 'cedro', 'pedra', 'rosa', 'junco', 'barro'))
E = lambda c, r, k=0.0, R=None: u(f.Ellipsoid(v3(*c), r, R), k)
T_ = lambda p, r, k=0.0, **q: u(f.Tubo(p, r, **q), k)
C_ = lambda a, b, ra, rb, k=0.0: u(f.RoundCone(v3(*a), v3(*b), ra, rb), k)
X_ = lambda p, r, k=0.0, **q: tira(f.Tubo(p, r, **q), k)


def soma_(F, m, cor, alto, larg, jeito='redondo', asp=.6, k=.96, metal=None, base=None, modo='soma'): F.poe(m, alto, jeito, larg, modo, base); F.pinta(m, cor, k, asp, metal); return F


def lida(F, x, y):
    """A drawing (a Folha) read at (x, y) metres → a painter's layer (colour, roughness, metal, height)."""
    x, y = np.asarray(x, F32), np.asarray(y, F32); q = lambda I: nd.map_coordinates(I, [((F.h - y) * F.py - .5).ravel(), (x * F.px - .5).ravel()], order=1, mode='nearest').reshape(x.shape).astype(F32); return np.stack([q(F.c[..., k]) for k in range(3)], -1), q(F.r), (q(F.m.astype(F32)) > .5).astype(F32), q(F.z)


def mao(F, seed=1, k=.18, esc=.05):
    """The painter's hand over a drawing: the tone uneven, dark in the hollows, pale on the edges."""
    n = rv.ruido(F.ny, F.nx, esc * F.px, seed, 4, wx=False, wy=False); g = rv.ruido(F.ny, F.nx, .004 * F.px, seed + 3, 2, wx=False, wy=False); F.c *= (1 + k * n + .05 * g)[..., None]; F.r = np.clip(F.r + .06 * n + .03 * g, .06, 1); fu = F.fundos(.008); F.c *= (1 - .5 * fu)[..., None]
    qu = F.quinas(.003) * .30 * (n > -.2); F.c += (np.minimum(F.c * 1.5, 1) - F.c) * qu[..., None]; return F


def lembra(nome, fn):
    """A clay that took minutes, kept in the draft folder while its shape does not change (delete the file when it does)."""
    fo = A.em('barro-%s%s.pkl' % (nome, '-raso' if RASO else ''))
    if os.path.exists(fo): return pickle.load(open(fo, 'rb'))
    r = fn(); pickle.dump(r, open(fo, 'wb'), protocol=5); return r


def velha(T, base, on=1.0, k=.85, s=0, menos=.86, corte=0.0):
    """Paint that has stood for years: gone in patches and along the edges down to what is under it (base, a layer), its colours a little fallen."""
    g = t.ruido(T.P, .055, s + 11, 4) * .62 + t.ruido(T.P, .011, s + 12, 2) * .38; T.cor = T.cor.mean(-1, keepdims=True) * (1 - menos) + T.cor * menos; return T.poe(base, passo(.585 + corte, .650 + corte, g + .20 * T.aresta - .10 * T.fundo) * k * on)


def outra(p, *vezes):
    """The same piece, its picture baked once, standing in another model."""
    q = copy.copy(p); q.vezes = [np.asarray(M, float) for M in vezes]; return q


# ------------------------------ the seated jaguar ------------------------------
OLHO, OR, OD = v3(.0700, .0400, .1160), .0320, f.nrm(v3(.42, .06, .90))      # (the eye: its centre, its radius, where it looks — the right one; the head's own frame)
CAB = mat(rot_x(.05), (0, 1.262, .318), 1.34)                                # (the head's place on the neck)
PE_ = v3(0, .955, .100); EIXO = f.nrm(v3(0, .86, .51))                       # (the neck's axis where the collar lies: its foot, its way)


def _cabeca_onca():
    """The jaguar's head: the middle of the brain at the origin, the muzzle to +Z. Broad, low, heavy: small eyes set wide under the brow's ledge, a
    short deep muzzle drawn up in a snarl. → (the clay, the teeth, the tongue and the gums, the eyes)."""
    H = [E((0, .028, -.020), (.136, .112, .150)), E((0, .070, .055), (.088, .052, .068), .035)]
    H += [C_((0, .022, .075), (0, -.012, .196), .072, .054, .035), E((0, -.044, .150), (.098, .060, .080), .03)]
    H += [T_([(0, .100, -.060), (0, .118, .010), (0, .092, .085)], [.020, .014, .006], .035)]                                    # (the crest over the skull)
    for s in (1, -1):
        H += [E((.108 * s, -.030, .036), (.060, .072, .084), .04), E((.092 * s, -.098, .010), (.060, .056, .084), .04)]           # (the cheekbone's arch; the jaw's great muscle)
        H += [E((.049 * s, -.060, .200), (.055, .046, .052), .012)]                                                               # (the lip's pad)
        H += [T_([(.012 * s, .058, .158), (.050 * s, .079, .154), (.106 * s, .090, .100)], [.012, .018, .011], .024)]              # (the brow)
        H += [T_([(.137 * s, .060, -.050), (.156 * s, -.030, -.040), (.142 * s, -.120, -.030), (.100 * s, -.165, -.010)], [.016, .024, .024, .014], .022)]   # (the ruff's edge)
    H += [C_((0, -.125, .010), (0, -.182, .160), .066, .046, .03), E((0, -.186, .186), (.058, .040, .040), .018)]                 # (the lower jaw, dropped)
    H += [E((0, -.008, .240), (.043, .026, .024), .008), T_([(-.036, .004, .236), (0, .012, .240), (.036, .004, .236)], [.008, .010, .008], .008)]
    H += [tira(f.Ellipsoid(v3(0, -.122, .185), (.074, .023, .085)), .008), tira(f.Ellipsoid(v3(0, -.118, .110), (.098, .016, .055)), .010)]   # (the open mouth, its corners drawn back)
    for s in (1, -1):
        H += [T_([(.020 * s, -.104, .250), (.055 * s, -.098, .240), (.084 * s, -.098, .190), (.100 * s, -.104, .130), (.106 * s, -.120, .095)], [.0075, .0090, .0090, .0080, .0060], .006, n=40)]   # (the lip's rim)
        H += [T_([(.020 * s, -.152, .222), (.050 * s, -.148, .196), (.080 * s, -.140, .140), (.104 * s, -.126, .096)], [.0065, .0075, .0070, .0050], .006, n=40)]
        H += [tira(f.Ellipsoid(v3(.0700 * s, .040, .136), (.034, .023, .028), rot_y(.35 * s)), .012)]
        H += [X_([(.013 * s, -.016, .264), (.026 * s, -.013, .258), (.038 * s, -.001, .244)], [.0065, .0085, .0035], .004)]          # (the nostril)
        for k in range(4): H += [X_([(.034 * s, .014 - .017 * k, .222 - .006 * k), (.064 * s, .012 - .016 * k, .190 - .006 * k), (.088 * s, .000 - .015 * k, .142 - .006 * k)], [.0012, .0050, .0012], .007)]   # (the snarl's wrinkles)
    H += [X_([(0, -.020, .266), (0, -.050, .260), (0, -.104, .254)], [.0035, .0050, .0045], .005)]
    Q = [x for x in H]
    for s in (1, -1):  # (the lids in the eye's own frame: a outward, b up)
        c = OLHO * [s, 1, 1]; d0 = OD * [s, 1, 1]; lx = f.nrm(np.cross([0, 1, 0], d0)) * s; ly = np.cross(d0, lx * s)
        no = lambda a, b, e=0.0: c + f.nrm(d0 * math.sqrt(max(1e-3, 1 - a * a - b * b)) + lx * a + ly * b) * (OR + e)
        Q += [T_([no(-1.0, -.30), no(-.50, .34), no(.05, .56), no(.55, .46), no(.98, .16)], [.004, .0066, .0076, .0070, .004], .004, n=36), T_([no(-1.0, -.32), no(-.40, -.56), no(.15, -.62), no(.65, -.38), no(.98, .10)], [.004, .0056, .0060, .0054, .004], .004, n=36)]
        # the ear: a round shell, its hollow turned forward and out
        R = rot_z(-.42 * s) @ rot_y(.35 * s) @ rot_x(-.10); b = v3(.104 * s, .128, -.030); at = lambda x, y, z: b + R @ v3(x, y, z)
        Q += [E(at(0, .004, 0), (.054, .056, .024), .022, R), tira(f.Ellipsoid(at(0, .010, .026), (.038, .040, .026), R), .006), E(at(0, -.022, .010), (.020, .024, .012), .016, R)]
        for k in (-1, 0, 1): Q += [T_([at(.013 * k, -.014, .006), at(.021 * k, .022, .000)], [.0050, .0012], .006)]
    D = []; B = [E((0, -.158, .150), (.040, .014, .072)), T_([(0, -.150, .120), (0, -.140, .180), (0, -.150, .222)], [.020, .024, .012], .01, achata=((0, 1, 0), .45)), E((0, -.120, .070), (.070, .040, .030), .01)]
    for s in (1, -1):
        D += [C_((.047 * s, -.088, .230), (.050 * s, -.156, .240), .0150, .0030), C_((.036 * s, -.165, .206), (.038 * s, -.118, .222), .0120, .0028)]
        D += [u(f.Ellipsoid(v3((.0085 + .0125 * k) * s, -.108, .2460 - .002 * k), (.0060, .0120, .0055))) for k in range(3)] + [u(f.Ellipsoid(v3((.0080 + .0110 * k) * s, -.150, .2150), (.0052, .0105, .0050))) for k in range(3)]
        D += [C_((.074 * s - .004 * k * s, -.096, .190 - .026 * k), (.074 * s - .004 * k * s, -.122, .190 - .026 * k), .0100, .0040) for k in range(3)]
    O = [u(f.Sphere(OLHO * [s, 1, 1], OR)) for s in (1, -1)]
    return Q, D, B, O


def onca_barro(h=.0036):
    """The whole beast on the ground, y 0 under its paws: 1.52 tall, seated, its weight on its haunches, its tail laid over the thigh."""
    P = [T_([(0, .96, .100), (0, .74, .030), (0, .50, -.130), (0, .33, -.290)], [.205, .245, .255, .230], 0, n=40), E((0, .82, .225), (.205, .225, .170), .06)]
    P += [T_([(0, 1.05, -.050), (0, .82, -.200), (0, .56, -.360), (0, .34, -.490)], [.030, .024, .024, .030], .05)]
    PESC = [T_([(0, .930, .090), (0, 1.080, .190), (0, 1.200, .270)], [.200, .178, .165], .07, n=30)]; P += PESC
    for s in (1, -1):
        P += [E((.165 * s, .900, .070), (.090, .185, .135), .05, rot_x(-.25)), T_([(.190 * s, .850, .185), (.222 * s, .660, .185), (.208 * s, .510, .165)], [.120, .116, .100], .035)]        # (the blade, the upper arm)
        P += [T_([(.210 * s, .520, .175), (.205 * s, .310, .275), (.192 * s, .140, .370)], [.104, .094, .086], .025), T_([(.232 * s, .490, .200), (.236 * s, .330, .290), (.222 * s, .190, .360)], [.022, .030, .014], .02)]   # (the forearm, its muscle)
        P += [T_([(.215 * s, .340, -.300), (.270 * s, .400, -.090), (.292 * s, .415, .070)], [.185, .165, .100], .035), E((.262 * s, .270, -.180), (.112, .215, .210), .05)]                       # (the thigh, the knee thrown forward)
        P += [T_([(.300 * s, .370, .100), (.316 * s, .230, .000), (.310 * s, .105, -.170)], [.082, .066, .054], .022), T_([(.306 * s, .076, -.210), (.312 * s, .064, -.040), (.312 * s, .062, .120)], [.066, .058, .060], .02)]
        for cx, cz, e in ((.188, .455, 1.12), (.315, .165, 1.0)):   # (the great paws: four toes, their knuckles, their claws)
            P += [E((cx * s, .068 * e, cz), (.088 * e, .068 * e, .125 * e), .018)]
            for k in (-1.5, -.5, .5, 1.5):
                x = (cx + k * .0430 * e) * s; z = cz + (.022 if abs(k) < 1 else 0); P += [T_([(x, .080 * e, z + .030), (x, .076 * e, z + .090 * e), (x, .040 * e, z + .125 * e)], [.026 * e, .0320 * e, .0250 * e], .006)]
                P += [C_((x, .046 * e, z + .136 * e), (x, .010, z + .172 * e), .0125, .0030, .003)]
            P += [X_([((cx + k * .0430 * e) * s, .150 * e, cz + .020), ((cx + k * .0430 * e) * s, .110 * e, cz + .100), ((cx + k * .0430 * e) * s, .030, cz + .150 * e)], [.004, .0060, .0060], .008) for k in (-1, 0, 1)]
        P += [X_([(.120 * s, .760, -.120), (.230 * s, .640, .020), (.262 * s, .560, .080)], [.010, .020, .008], .05), X_([(.150 * s, .640, -.330), (.290 * s, .610, -.120), (.330 * s, .530, .080)], [.006, .015, .008], .04)]     # (the hollow behind the shoulder, over the thigh)
        for k in range(5): P += [T_([(.140 * s, .800 - .070 * k, -.120 - .045 * k), (.225 * s, .730 - .066 * k, -.030 - .035 * k), (.225 * s, .640 - .060 * k, .050 - .030 * k)], [.002, .0085, .002], .030)]        # (the ribs)
        P += [T_([(.090 * s, 1.010, .020), (.150 * s, .960, .060), (.200 * s, .850, .150)], [.012, .018, .010], .035), X_([(.135 * s, .960, .310), (.165 * s, .800, .335), (.130 * s, .640, .300)], [.004, .012, .004], .04)]
    P += [X_([(0, .980, .400), (0, .800, .400), (0, .620, .330)], [.004, .010, .004], .045)]
    P += [T_([(0, .170, -.480), (.110, .072, -.575), (.270, .062, -.520), (.372, .090, -.370), (.398, .200, -.230), (.398, .330, -.150), (.380, .440, -.190), (.372, .455, -.285), (.376, .385, -.310)], [.066, .054, .050, .048, .046, .045, .044, .042, .034], .010, n=110)]
    corpo = f.barro(P, h, it=2, pad=.03); H, D, B, O = _cabeca_onca()
    G = [copy.copy(q) for q in PESC] + [u(f.Movido(H, CAB), .045), corta(f.Plane(PE_ + EIXO * .075, -EIXO, ((-.6, -.4, -.6), (.6, 1.9, 1.1))), .0)]
    cab = f.barro(G, h * .55, it=2); resto = {k: f.barro(q, h * .45, it=2).move(CAB) for k, q in (('dente', D), ('boca', B), ('olho', O))}
    return corpo, cab, resto, P


class Cresce(f.Prim):
    """A prim d metres fatter: what lies on a skin."""
    def __init__(self, p, d, k=.03): self.p, self.d, self.op, self.k = p, d, 'u', k
    def bbox(self): a, b = self.p.bbox(); return a - self.d, b + self.d
    def sdf(self, P): return self.p.sdf(P) - self.d


PLH, SOBE = .262, 1.0        # (the plinth's height; the beast's scale on it)
def no_colar(V):
    """Where a point is on the collar: how far up its band 0..1, the angle round the neck."""
    q = V - PE_; a = q @ EIXO; w = q - a[..., None] * EIXO; return a / .150, np.arctan2(w[..., 0], w @ np.cross([1., 0, 0], EIXO))


def presa(q):
    """The light model of a tooth: a cone of 9 (a fang) or 6 sides, from inside the gum to its point."""
    if isinstance(q, f.Ellipsoid): c, r = q.c, q.r; a, b, ra, rb, n = c + [0, r[1] * .5, 0], c - [0, r[1], 0], r[0] * .95, r[0] * .45, 5; a, b = (a, b) if c[1] > -.13 else (c - [0, r[1] * .5, 0], c + [0, r[1], 0])
    else: a, b, ra, rb = q.a, q.b, q.ra, q.rb; n = 9 if ra > .011 else 6
    e = f.nrm(b - a); L = np.linalg.norm(b - a); x = f.nrm(np.cross(e, v3(0, .1, 1))); y = np.cross(e, x); ks = (0, .5, .9, 1.0) if n == 9 else (0, 1.0); w = np.arange(n + 1) / n * TAU; P = np.stack([a + e * (L * k + (rb * .6 if k == 1 else 0)) + (np.cos(w)[:, None] * x + np.sin(w)[:, None] * y) * ((ra + (rb - ra) * k) * (.55 if k == 1 else 1)) for k in ks], 1)
    U = np.stack(np.broadcast_arrays(w[:, None] * ra * .8, L * np.array(ks)[None]), -1); g = f.grade(P, uv=U); t_ = f.Malha(P[:-1, -1], np.array([[0, i, i + 1] for i in range(1, n - 1)]), uv=np.stack([np.cos(w[:-1]), np.sin(w[:-1])], 1) * rb + [0, L * 1.3]); r = f.junta(f.Malha(g.V, g.tri(), uv=g.uv), t_)
    T = r.tri(); N = np.cross(r.V[T[:, 1]] - r.V[T[:, 0]], r.V[T[:, 2]] - r.V[T[:, 0]]); m = r.V[T].mean(1) - (a + b) / 2; T = np.where(((N * m).sum(1) < 0)[:, None], T[:, ::-1], T); return f.Malha(r.V, T, uv=r.uv)


def _onca(tam):
    h = .0070 if RASO else .0048; c, k, d, P = lembra('onca', lambda: onca_barro(h)); s0 = f.junta(c.marca(cab=0, dente=0, boca=0, olho=0), k.marca(cab=1, dente=0, boca=0, olho=0), *[q.marca(cab=1, **{n: float(n == o) for n in ('dente', 'boca', 'olho')}) for o, q in d.items()]).t(0, PLH - .004, 0)
    sem = f.junta(*[q for q in (c, k, d['boca'], d['olho'])]).t(0, PLH - .004, 0); lv = lembra('onca-leve', lambda: f.leve_de(f.Malha(sem.V, sem.F), 7760, .0056, angulo=64, peso=lambda V: np.where((V[:, 1] > PLH + 1.02) & (V[:, 2] > .22), .13, np.where((V[:, 1] < PLH + .10) & (V[:, 2] > .1), .5, 1.0))))
    lv = f.junta(f.Malha(lv.V, lv.tri(), uv=lv.uv), *[presa(q).move(CAB).t(0, PLH - .004, 0) for q in _cabeca_onca()[1]])      # (the teeth each a cone of its own: thinned with the head they were chips)
    # the collar: a sheath of mosaic round the neck, a rolled cord on each rim
    so = [q for q in P if q.op == 'u' and q.bbox()[1][1] > .85 and q.bbox()[1][2] > -.1]; G = [Cresce(q, .024, q.k) for q in so] + [corta(f.Plane(PE_, -EIXO, ((-.6, -.4, -.6), (.6, 1.9, 1.1))), .004), corta(f.Plane(PE_ + EIXO * .150, EIXO, ((-.6, -.4, -.6), (.6, 1.9, 1.1))), .004)]
    g = f.barro(G, .0045, it=2); a, an = no_colar(g.V); fio = lambda x: np.exp(-((a - x) / .055) ** 2); g = g.desloca((.012 * (fio(.07) + fio(.93)) + .006 * fio(.36)) * (a > -.02) * (a < 1.02)); lg = f.leve_de(g, 900, .0065, angulo=50)
    pt = []
    for x in np.linspace(-2.45, 2.45, 17):
        dir_ = np.cross([1., 0, 0], EIXO); q = PE_ + EIXO * -.014 + (math.sin(x) * v3(1, 0, 0) + math.cos(x) * dir_) * .32; pt.append(q)
    corpo_ = so + [q for q in P if q.op == 'u' and q not in so]; pts = f.na_pele(corpo_, pt, .020); e = 1e-3; g0 = f.campo(corpo_, pts); nn = f.nrm(np.stack([(f.campo(corpo_, pts + v) - g0) / e for v in np.eye(3) * e], 1))
    M = []
    for q, n in zip(pts, nn): y = f.nrm(v3(0, 1, 0) - n * n[1]); M.append(mat(np.stack([np.cross(y, n), y, n], 1), q + [0, PLH - .004, 0]))
    # (a bell of beaten metal: a pear with a slit mouth, its ring)
    pf, cc = f.perfil(('p', .001, -.070), ('p', .010, -.069), ('r', .0245, -.040, .5, 4), ('p', .012, -.012), ('p', .0095, -.004), ('r', .0095, .008, .5, 2), ('p', .001, .010), h=.0009); sino = f.torno(pf, 160, lambda U, V, an, y: -.0045 * passo(.0045, .001, np.abs(np.sin(an)) * .024) * (y < -.034) + .0016 * passo(.0022, .0010, np.abs(y + .020))); lsin = f.torno_leve(cc, 8)
    pr = (('p', .046, 0), ('p', .046, .026), ('r', .046, .050, .5, 3), ('p', .012, .052), ('p', .012, .206), ('p', .046, .208), ('p', .046, PLH), ('p', .010, PLH)); BW, BD = .800, 1.560
    from grego import volta
    va, vl = volta(BW, BD, pr, faces=(0, 1), h=.004, passo_=.005); tp = f.placa(BW + .02, BD + .02, 60, 110); tp = [f.Malha(q.V, q.tri(), uv=q.uv).move(mat(rot_x(-PI / 2), (0, PLH, 0))) for q in (tp, f.placa(BW + .02, BD + .02, 2, 2))]; Z0 = -.030
    em = [mat(rot_y(w_), (0, 0, Z0)) for w_ in (0, PI)]; print('  onça', len(lv.tri()), 'gola', len(lg.tri()), 'guizo', len(lsin.tri()) * len(M), 'pé', len(vl.tri()) * 2)
    p = [Peca('onca', s0, lv, id=1, gaiola=.020, modelo='e'), Peca('gola', g, lg.t(0, 0, 0), [mat(np.eye(3), (0, PLH - .004, 0))], id=2, gaiola=.020, peso=1.25, modelo='e'), Peca('guizo', sino, lsin, M, id=3, gaiola=.008, peso=1.3, modelo='e'), Peca('pe', va, vl, em, id=4, gaiola=.012, peso=.95, modelo='e'), Peca('tampo', *tp, [em[0]], id=5, gaiola=.012, peso=.45, modelo='e')]
    dens = f.empacota(p, tam, 6); print('  densidade %.0f pontos/m, %d tri' % (dens, sum(len(q.leve.tri()) * len(q.vezes) for q in p))); return p, f.grava(p, tam, ('cab', 'dente', 'boca', 'olho'), ao_longe=.5, ao_perto=.035), dens


def rosetas(P, N, on, raio, folga=1.02, seed=7, n=60000):
    """The coat's flowers: centres spread over the skin, each as large as raio(place) says, none over another; → for every point of the picture the
    distance to its flower (1 its rim), the angle round it, the flower's own number 0..1, its size. The same coat each time."""
    r = np.random.default_rng(seed); ij = np.argwhere(on > .5); ij = ij[r.permutation(len(ij))[:n]]; C = P[ij[:, 0], ij[:, 1]].astype(float); Nc = N[ij[:, 0], ij[:, 1]].astype(float); R = raio(C, Nc); k = R > .004; C, Nc, R = C[k], Nc[k], R[k]; vivo = np.ones(len(C), bool); so = []
    for i in range(len(C)):
        if not vivo[i]: continue
        so.append(i); vivo &= np.linalg.norm(C - C[i], axis=1) > folga * (R + R[i])
    C, Nc, R = C[so], Nc[so], R[so]; T1 = f.nrm(np.cross(Nc, r.standard_normal((len(so), 3)))); T2 = np.cross(Nc, T1); q = P[on > .5].astype(float); nq = N[on > .5]; d, j = spatial.cKDTree(C).query(q, k=4); d = d / R[j] + 9 * ((Nc[j] * nq[:, None]).sum(-1) < .1); b = d.argmin(1); j = j[np.arange(len(q)), b]; v = q - C[j]
    out = []
    for x in (d.min(1), np.arctan2((v * T2[j]).sum(1), (v * T1[j]).sum(1)), r.random(len(so))[j], R[j]): I = np.zeros(on.shape, F32); I[on > .5] = x; out.append(I)
    print('  %d rosetas' % len(so)); return out


def friso_pe(w, seed):
    """One side of the plinth's frieze: the stepped fret running under a string of discs, on red."""
    F = rv.Folha(w, .154, 760, 1, em_x=False, seed=seed, cor=VM, asp=.62); n = int(round(w / .175)); m = F.mascara(lambda c, p: mo.greca(c, p, w, .016, .100, n)); soma_(F, m, OC, .0085, .003, 'chanfro', .6, 1); q = F.mascara(lambda c, p: [mo.disco(c, p, (i + .5) * w / (2 * n), .127, .0165) for i in range(2 * n)]); soma_(F, q, TQ, .0070, .006, 'redondo', .5, 1); F.cava(F.mascara(lambda c, p: [mo.disco(c, p, (i + .5) * w / (2 * n), .127, .0060) for i in range(2 * n)]), .005, 'redondo', .004); F.pinta(F.mascara(lambda c, p: [mo.disco(c, p, (i + .5) * w / (2 * n), .127, .0055) for i in range(2 * n)]), VM, 1)
    soma_(F, F.faixa(.104, .1085), RB, .003, .002, 'redondo', .6, 1); return mao(F, seed)


@feito
def onca(tam=2048):
    p, m, dens = assado('onca', lambda: _onca(1024 if RASO else tam)); T = t.Tela(m, dens); P, N = T.P, T.NO; bi, go, gu, pe, tp = (T.id(k) for k in (1, 2, 3, 4, 5)); V = P - F32([0, PLH - .004, 0]) * bi[..., None]; x, y, z = np.abs(V[..., 0]), V[..., 1], V[..., 2]; ci = CAB[:3, :3] / 1.34 ** 2; Vc = (V - F32(CAB[:3, 3])) @ F32(ci); a = np.abs(Vc[..., 0]); cb = T['cab']; n1, n2 = t.ruido(P, .22, 1, 4), t.ruido(P, .012, 2, 3)
    # the stone first, everywhere: volcanic, its pores; the coat painted over it, thick, burnished, gone where hands and years have passed
    T.poe(t.pedra(T, '#8d857b', '#565049', .10, .82, .0016, 3)); poros = passo(.70, .80, t.ruido(P, .011, 8, 1)) * passo(.45, .6, t.ruido(P, .12, 9, 2))
    # (how pale: the belly, the breast, the insides of the limbs, the muzzle and the chin)
    claro = passo(.15, -.75, N[..., 1]) * .9; claro = np.maximum(claro, passo(.110, .03, x) * passo(.10, .5, N[..., 2]) * passo(.40, .62, y) * (cb < .5) * .95); claro = np.maximum(claro, cb * np.maximum(passo(-.030, -.075, Vc[..., 1]) * passo(.05, .14, Vc[..., 2]), passo(-.10, -.14, Vc[..., 1])) * .95); claro = np.maximum(claro, cb * passo(.030, .012, np.hypot(a - .062, (Vc[..., 1] - .010) * 1.6)) * passo(.05, .1, Vc[..., 2]) * .8)
    base = t.mist(t.lin('#b38049') * np.ones((*x.shape, 3), F32), t.lin('#8a5a30'), passo(.3, 1, N[..., 1]) * .6 + .25 * (n1 - .4)); base = t.mist(base, t.lin('#ecd9ae'), claro) * (.86 + .3 * n1[..., None]) * (.95 + .1 * n2[..., None])
    def raio(C, Nc):
        X, Y, Z = np.abs(C[:, 0]), C[:, 1] - PLH, C[:, 2]; Q = (C - [0, PLH - .004, 0] - CAB[:3, 3]) @ ci; r = np.full(len(C), .056); r = np.where((Y > .86) & (Z > -.1), .046, r); per = (Z > .13) & (Y < .62) & (X > .10); r = np.where(per, np.interp(Y, [.12, .30, .60], [.020, .030, .042]), r)
        r = np.where((Y < .24) & (Z > -.35) & ~per, .024, r); r = np.where((Y < .60) & (Z < .13) & (Y > .24), .052, r); r = np.where(np.abs(C[:, 0]) < .03, np.minimum(r, .034), r); r = np.where((X < .13) & (Z > .2) & (Y > .35) & (Y < .98), .024, r)
        cab = (Y > .93) & (np.linalg.norm(Q, axis=1) < .30); r = np.where(~cab & ~per & (Y > .30), r * np.random.default_rng(3).choice([.62, .86, 1.16], len(C)), r); r = np.where(cab, np.interp(Q[:, 2], [-.10, .02, .12], [.036, .020, .0115]), r); r = np.where(cab & ((Q[:, 2] > .125) | (Q[:, 1] < -.13)), 0, r); return np.where(Nc[:, 1] < -.80, 0, r)
    d, th, nu, R = rosetas(P, N, bi * ((T['dente'] + T['boca'] + T['olho']) < .5), raio, seed=11); w = (t.ruido(P, .020, 5, 2) - .5); d = np.where(R > 0, d, 9) + w * .34; gr = R > .031; k = np.floor(3 + 2.99 * nu); pet = np.abs(np.cos(th * k / 2 + nu * 9)); an = passo(.0, .10, .235 * (.30 + .85 * pet) - np.abs(d - .72)); mi = passo(.60, .50, d); olho_ = passo(.20, .10, d) * (np.modf(nu * 7)[0] > .35); preta = np.where(gr, np.maximum(an, olho_), passo(.72, .60, d)); cauda = (z < -.44) | ((x > .33) & (z < -.13)); lt = np.abs(np.mod((V[..., 1] + V[..., 2] * -1.2) / .105, 1) - .5)
    base = t.mist(base, t.lin('#85552a'), np.where(gr, mi * .75, 0) * (1 - claro * .6))
    falta = np.clip(T.aresta * 1.1 * passo(.42, .66, t.ruido(P, .07, 12, 3)) + passo(.735, .775, t.ruido(P, .055, 13, 4)) + poros * .9, 0, 1); T.poe((base, .62 + .12 * (n2 - .5), 0.0, (n2 - .5) * F32(.0003)), bi * (1 - falta * .9)); T.poe((t.lin('#1c1512') * (.8 + .6 * n2[..., None]), .42, 0.0, F32(-.0016)), bi * preta * (1 - falta * .8))
    # the face: the black of the lips and the lids, the rose of the nose and of the ears, whiskers' dots in rows
    Y, Z = Vc[..., 1], Vc[..., 2]; fr = cb * bi; nariz = fr * np.maximum(passo(.052, .045, a) * passo(.220, .229, Z) * passo(-.036, -.030, Y) * passo(.022, .014, Y), passo(.022, .017, a) * passo(.19, .20, Z) * passo(.052, .044, Y) * (Y > -.02)); T.poe((t.lin('#2b1a17') * (.75 + .5 * n2[..., None]), .40, 0.0, 0.0), nariz); labio = fr * passo(.020, .008, np.abs(Y + .103 + .10 * np.maximum(.0, .12 - Z))) * passo(.06, .09, Z) * (a < .115) * (Z < .262) + fr * passo(.013, .005, np.abs(Y + .148 - .26 * np.maximum(0, .20 - Z))) * passo(.06, .09, Z) * (Z < .235); T.poe((t.lin('#231512'), .40, 0.0, 0.0), np.clip(labio, 0, 1) * (T['dente'] < .5)); T.poe((t.lin('#231512'), .4, 0.0, 0.0), fr * passo(.0050, .0025, a) * passo(-.03, -.04, Y) * (Y > -.11) * (Z > .22))
    pts = [(.030 + .017 * j, -.044 - .017 * i + .003 * j) for i in range(3) for j in range(4)]; bi_ = np.max([passo(.0042, .0026, np.hypot(a - u_, Y - v_)) for u_, v_ in pts], 0); T.poe((t.lin('#231512'), .45, 0.0, F32(-.0008)), fr * bi_ * passo(.16, .19, Z)); ob = fr * (Y > .06) * (Z < .03) * (Z > -.09) * (a > .05); Nc = N @ F32(CAB[:3, :3] / 1.34); T.poe((t.lin('#96493a') * (.7 + .5 * n2[..., None]), .65, 0.0, 0.0), ob * passo(.45, .75, Nc[..., 2]) * passo(.055, .040, np.hypot(a - .106, (Y - .140) * .9)) * passo(.055, .035, np.hypot(a - .106, Y - .138))); T.poe((t.lin('#1c1512'), .5, 0.0, 0.0), ob * passo(.2, -.3, Nc[..., 2]) * passo(.09, .12, Y))
    # the mouth: bone, blood red; the claws of shell
    bo = T['boca'] * bi; T.poe((t.lin('#a92a1f') * (.75 + .5 * n2[..., None]), .36, 0.0, 0.0), bo); T.poe((t.lin('#5d1a14'), .5, 0.0, 0.0), fr * (T['dente'] + T['boca'] + T['olho'] < .5) * passo(.10, .085, a) * (Y < -.100) * (Y > -.146) * (Z < .222) * (Z > .06) * passo(.75, .45, T.AO)); T.poe((t.lin('#efe3c6') * (.86 + .2 * n2[..., None]), .24, 0.0, 0.0), T['dente'] * bi)
    gar = np.zeros_like(x)
    for cx, cz, e in ((.188, .455, 1.12), (.315, .165, 1.0)):
        zz = cz + .022 * (np.abs(np.abs(x - cx) / (.0430 * e)) < 1); gar = np.maximum(gar, passo(zz + .139 * e, zz + .145 * e, z) * (np.abs(x - cx) < .09) * (y < .07 * e) * (z < cz + .22))
    T.poe((t.lin('#e9dcc0') * (.8 + .3 * n2[..., None]), .28, 0.0, 0.0), gar * bi)
    # the eyes, a beast's: inlaid, the whole opening one round of amber shell, darker to its rim, the pupil an upright slit; the black of the lid drawn down to the nose
    d0 = OD; lx = f.nrm(np.cross([0, 1, 0], d0)); ly = np.cross(d0, lx); e_ = np.stack([a, Y, Z], -1) - F32(OLHO); ea, eb, ef = e_ @ F32(lx) / OR, e_ @ F32(ly) / OR, e_ @ F32(d0); ol = T['olho'] * bi; r_ = np.hypot(ea, eb); am = t.mist(t.lin('#d9a441') * np.ones((*x.shape, 3), F32), t.lin('#7a4614'), passo(.45, .95, r_)); T.poe((am * (.92 + .12 * n2[..., None]), .16, 0.0, 0.0), ol); T.poe((t.lin('#0c0908'), .10, 0.0, 0.0), ol * passo(1.05, .92, np.hypot(ea / .20, eb / .78)) * (ef > 0)); pal = fr * (T['olho'] < .5) * passo(1.42, 1.24, np.hypot(ea * .86, eb * 1.10)) * (ef > -.004)
    lag = fr * (T['olho'] < .5) * passo(.0085, .0045, np.abs(a - np.interp(Y, [-.030, .030], [.030, .052]))) * (Y > -.030) * (Y < .034) * (Z > .10); T.poe((t.lin('#1c1311'), .45, 0.0, 0.0), np.clip(pal + lag, 0, 1))
    # the collar: tesserae of turquoise, a row of red shell, gold cords; the bells
    s_, an_ = no_colar(V.astype(float)); s_, an_ = s_.astype(F32), an_.astype(F32); fi = np.floor(s_ * 11); cu = an_ * (226 / TAU) + fi * .37 + (t.ruido(P, .05, 4, 1) - .5) * .5; ju = np.maximum(passo(.40, .47, np.abs(np.modf(cu + 999)[0] - .5)), passo(.40, .47, np.abs(np.modf(s_ * 11 + 9)[0] - .5))); hh = np.modf(np.sin(np.mod(np.floor(cu), 226) * 12.9 + fi * 78.2) * 437.5)[0]; tq = t.mist(t.lin('#1f8583') * np.ones((*x.shape, 3), F32), t.lin('#5cc0ae'), np.abs(hh)); vm_ = (s_ > .13) & (s_ < .30); tq = np.where(vm_[..., None], t.lin('#a8342a') * (.75 + .5 * np.abs(hh)[..., None]), tq)
    T.poe((t.mist(tq, t.lin('#2a1c14'), ju * .85), .30 + .3 * ju, 0.0, (1 - ju) * F32(.0012) + np.abs(hh) * F32(.0004)), go); ouro_ = go * np.clip(passo(.125, .115, s_) + passo(.875, .885, s_) + passo(.055, .045, np.abs(s_ - .36)), 0, 1)
    ou = np.clip(ouro_ + gu, 0, 1)
    # the plinth: red ground, the fret in ochre, bare stone where feet and brooms rub
    lad = np.abs(N[..., 0]) > np.abs(N[..., 2]); zz = z
    for F, on, xx in ((friso_pe(.824, 3), ~lad, V[..., 0] * np.sign(N[..., 2]) + .412), (friso_pe(1.584, 4), lad, -zz * np.sign(N[..., 0]) + .792)): T.poe(lida(F, xx, P[..., 1] - .052), pe * on * (P[..., 1] > .0525) * (P[..., 1] < .2055) * (np.abs(N[..., 1]) < .5))
    fa = pe * ((P[..., 1] < .051) | (P[..., 1] > .207)); T.poe((t.lin('#7e2119') * (.75 + .45 * n1[..., None]), .6, 0.0, 0.0), np.clip(fa + tp, 0, 1) * (1 - falta * .8) * passo(.30, .42, n1 + .15 * fa))
    T.suja('#1c120c', .62, .12, 1 - .5 * ou); T.gasta(.35, 1.30, mask=1 - ou); T.poe(t.ouro(T, rug=.30, falha=.04), ou)
    guarda('onca', dict(onca=dict(t=T.fim())), {'estatua': dict(lods=f.lods(p), anc=None)})


# ------------------------------ the fires ------------------------------
VASO = (('p', .001, 0), ('p', .236, 0), ('r', .236, .040, .4, 3), ('p', .206, .052), ('p', .160, .230), ('p', .152, .290), ('p', .176, .300), ('r', .176, .336, .5, 3), ('p', .158, .344), ('p', .214, .420), ('p', .262, .540), ('p', .276, .660), ('p', .262, .780), ('p', .236, .850), ('p', .236, .866), ('p', .312, .985), ('p', .330, 1.000), ('r', .330, 1.050, .5, 4), ('p', .300, 1.050), ('p', .284, 1.020), ('p', .230, .930), ('p', .001, .930))


def _face_chuva():
    """The rain's face, laid on the vessel: the ringed eyes, the twisted nose, the lip that curls like water, the long teeth; ear rounds with their
    tassels, a brow band of discs and the plumes over it. (No one god's portrait: this house's own.) → the clay by its colours."""
    D, _ = f.perfil(*VASO[5:14], h=.004); ry = lambda y: np.interp(y, D[:, 1], D[:, 0]); Y0 = .610
    def no(x, y, fora=0.0, ang=None):
        yy = Y0 + np.asarray(y, float); r = ry(yy) + fora; a = np.asarray(x, float) / .27; return np.stack(np.broadcast_arrays(r * np.sin(a), yy, r * np.cos(a)), -1)
    tubo = lambda pts, r, k=.006, fora=0.0, n=None, **q: T_(no(*np.asarray(pts, float).T, fora), r, k, n=n or 44, **q); G = {}
    G['pele'] = [E(no(0, -.010, -.055), (.175, .185, .090), 0), *[E(no(.105 * s, -.075, -.004), (.058, .046, .030), .03) for s in (1, -1)], E(no(0, -.150, -.010), (.085, .040, .038), .03)]
    G['pele'] += [tubo([(-.165, .128), (-.085, .150), (0, .118), (.085, .150), (.165, .128)], [.012, .020, .013, .020, .012], .02, .012)]
    G['pele'] += [tira(f.Ellipsoid(no(0, -.112, .040), (.098, .046, .052)), .012)] + [X_(no(np.array([.030, .10, .155]) * s, -.004 - .013 * k - np.array([0, .004, .016]), -.002), [.002, .0045, .002], .006, n=30) for s in (1, -1) for k in range(2)]
    ro = np.linspace(0, TAU, 40, endpoint=False); G['anel'] = []; G['olho'] = []; G['nariz'] = []; G['labio'] = []; G['dente'] = []; G['faixa'] = []; G['pluma'] = []
    for s in (1, -1):
        cx, cy = .088 * s, .068; G['anel'] += [u(f.Tubo(no(cx + .058 * np.cos(ro), cy + .055 * np.sin(ro), .018), .0175, n=60), .0), u(f.Tubo(no(cx + .034 * np.cos(ro), cy + .032 * np.sin(ro), .014), .0070, n=40), .0)]
        G['olho'] += [E(no(cx, cy, .004), (.032, .030, .026))]
        G['labio'] += [tubo([(.004 * s, -.040), (.060 * s, -.046), (.112 * s, -.066), (.142 * s, -.112), (.128 * s, -.158), (.094 * s, -.160), (.088 * s, -.130), (.108 * s, -.120)], [.021, .023, .022, .020, .017, .014, .011, .008], .004, .022, 70)]
        G['dente'] += [C_(no(.040 * s, -.066, .022), no(.034 * s, -.182, .026), .0165, .0050), C_(no(.074 * s, -.076, .020), no(.066 * s, -.138, .022), .0125, .0045), C_(no(.013 * s, -.066, .022), no(.012 * s, -.112, .022), .0125, .0075)]
        # the twisted nose: two cords round each other, down to two round nostrils
        tt = np.linspace(0, 1, 40); G['nariz'] += [u(f.Tubo(no(.0125 * np.sin(tt * 3.0 * PI + (0 if s > 0 else PI)), .118 - .118 * tt, .026 + .012 * np.cos(tt * 3.0 * PI + (0 if s > 0 else PI)) + .012 * tt), .0135, n=60), .0), E(no(.021 * s, -.012, .040), (.022, .017, .020), .006)]
        # the ear's round, its boss, its two tassels
        c = no(.245 * s, .030, .012); n_ = f.nrm(c * [1, 0, 1]); R = np.stack([np.cross([0, 1, 0], n_), [0, 1, 0], n_], 1); g_ = lambda x, y, z: c + R @ v3(x, y, z)
        G['anel'] += [u(f.Tubo([g_(.047 * math.cos(a), .047 * math.sin(a), .010) for a in ro], .0130, n=44)), E(c, (.044, .044, .016), .0, R)]; G['faixa'] += [E(g_(0, 0, .016), (.018, .018, .016), 0, R)]
        G['pluma'] += [T_([g_(x, -.056, .004), g_(x * 1.15, -.120, .010), g_(x * 1.3, -.190, .004)], [.012, .016, .013], .003) for x in (-.020, .020)]
    G['faixa'] += [u(f.Tubo(no(np.linspace(-.235, .235, 40), .182 + 0 * ro, .006), .020, n=60, achata=((0, 1, 0), 1.25)))]; G['disco'] = [E(no(x, .184, .026), (.021, .021, .012), 0, rot_y(x / .27)) for x in (-.20, -.135, -.0675, 0, .0675, .135, .20)]
    for k in range(-6, 7): x = k * .034; h = .092 - .0016 * k * k + (.012 if k % 2 == 0 else 0); G['pluma'] += [u(f.Tubo(no([x, x * 1.02, x * 1.03, x * 1.03], [.196, .214, .196 + h * .7, .196 + h], [.012, .020, .022, .010]), [.013, .016, .0175, .008], n=26))]
    return G


def carvao(R, n, seed, e=.036):
    """A bed of coals: lumps of burnt pine lying on each other in a round of radius R, y 0 their bed."""
    r = np.random.default_rng(seed); P = [E((0, -.030, 0), (R * 1.0, .034, R * 1.0))]
    for i in range(n): a = i * 2.39996; q = R * .92 * math.sqrt((i + .5) / n); P += [u(f.RBox((q * math.sin(a), .004 + .020 * (1 - (q / R) ** 2) + .006 * r.random(), q * math.cos(a)), e * (.6 + .5 * r.random(3)) * [1.25, .62, .8], e * .22, rot_y(r.random() * TAU) @ rot_x(.6 * r.standard_normal())), .003)]
    return P


def _braseiro():
    D, C = f.perfil(*VASO, h=.0022)
    def rel(U, V, an, y):  # (the fluted foot, two rolled bands of clay with their finger marks, the rim's fret of notches)
        d = np.zeros_like(U); d += .010 * ((y > .062) & (y < .225)) * (np.abs(np.sin(an * 8)) ** .6 - 1) * passo(.062, .080, y) * passo(.225, .205, y); d -= .006 * ((y > .300) & (y < .337)) * (np.sin(an * 20) > .55); d -= .010 * passo(.996, 1.004, y) * passo(1.049, 1.040, y) * (np.abs(((an / TAU * 18) % 1) - .5) < .20) * (V < 1.6) * (y < 1.0495); d += .0012 * np.sin(y * 260 + np.sin(an * 3) * 2) * ((y > .36) & (y < .85)); g = greca_(an * .26, y, TAU * .26, .872, .982, 12); d += .0085 * g * (V < 1.4); return d, dict(greca=g * (V < 1.4))
    va, vl = f.torno(D, 900, rel), f.torno_leve(C, 30); G = _face_chuva(); h = .0044 if RASO else .0028; m = [f.barro(q, h if k != 'pele' else h * 1.3, it=2).marca(**{n: float(n == k) for n in MASC}) for k, q in G.items()]; fa = f.junta(*m); lf = f.leve_de(fa, 2820, .0055, angulo=58)
    # the spikes of clay in two rows, round all but the face; the lugs; the coals
    pf, cc = f.perfil(('p', .030, -.012), ('p', .030, .002), ('p', .0075, .050), ('r', .0010, .056, .4, 2), h=.002); esp = f.torno(pf, 90), f.torno_leve(np.array([(.030, -.004), (.0085, .049), (.001, .056)]), 6); D2 = D[(D[:, 1] > .35) & (D[:, 1] < .84)]; M = []
    for j, (y, n) in enumerate(((.505, 12), (.655, 12), (.790, 12))):
        for i in range(n):
            a = TAU * (i + .5 * (j % 2)) / n
            if abs((a + PI) % TAU - PI) < 1.32: continue
            r0 = np.interp(y, D2[:, 1], D2[:, 0]); nr = f.nrm(v3(math.sin(a), .10 * (j - 1) * 3, math.cos(a))); M.append(mat(np.stack([f.nrm(np.cross(nr, [0, 1., 0])), nr, np.cross(f.nrm(np.cross(nr, [0, 1., 0])), nr)], 1), nr * [1, 0, 1] * r0 + [0, y, 0]))
    al = [T_([(.045 * math.cos(a), .056 * math.sin(a), 0) for a in np.linspace(0, TAU, 40)], .0150, n=60), T_([(-.050, 0, -.030), (-.036, 0, .030)], .020, .006)]; ah = f.barro(al, .0036, it=2); ll_ = f.leve_de(ah, 190, .005, angulo=60)
    br = f.barro(carvao(.248, 34, 5), .0042, it=2); lb = f.leve_de(br, 620, .008, angulo=50); lb = f.Malha(lb.V, lb.tri(), uv=lb.uv, N=lb.N) if lb.N is not None else lb
    return [Peca('vaso', va, vl, id=1, gaiola=.020, modelo='b'), Peca('face', fa, lf, id=2, gaiola=.014, peso=1.45, modelo='b'), Peca('espinho', *esp, M, id=3, gaiola=.008, peso=.9, modelo='b'), Peca('brasa', br, lb, [mat(np.eye(3), (0, .945, 0))], id=4, gaiola=.014, peso=.8, modelo='b'), Peca('alca', ah, ll_, [mat(rot_y(a), (x, .800, 0)) for a, x in ((0, .297), (PI, -.297))], id=10, gaiola=.010, peso=1.0, modelo='b')]


MASC = ('greca', 'pele', 'anel', 'olho', 'nariz', 'labio', 'dente', 'faixa', 'pluma', 'disco')
TOCHA = (.158, .112)       # (where the torch stands, x and z)


def _homem():
    """The eagle man, 1.27 to his crest, standing: his face in the open beak, the coat of feathers with its hem, the long tail of the loincloth, the
    torch upright in his right hand, the left on his breast. → the clay by its colours."""
    G = {k: [] for k in ('carne', 'aguia', 'bico', 'tunica', 'manto', 'tanga', 'ouro', 'haste')}; X, Z = TOCHA
    for s in (1, -1):
        G['carne'] += [T_([(.062 * s, .44, .000), (.066 * s, .27, .006), (.066 * s, .150, -.006), (.066 * s, .110, .004)], [.060, .052, .041, .040], .012), E((.067 * s, .215, -.012), (.038, .060, .040), .02), E((.068 * s, .100, .048), (.040, .028, .070), .012)] + [E(((.046 + .0145 * k) * s, .088, .112 - .004 * k), (.0085, .0105, .014), .003) for k in range(4)]
        G['ouro'] += [T_([((.066 + .040 * math.sin(a)) * s, .150, -.006 + .041 * math.cos(a)) for a in np.linspace(0, TAU, 20)], .0095)]
        G['tanga'] += [T_([(.030 * s, .118, .082), (.052 * s, .124, .060), (.068 * s, .126, .010), (.066 * s, .140, -.036)], .0062, .003), E((.068 * s, .080, .044), (.040, .010, .080))]
    cab = mat(rot_x(.03), (0, .985, .040), .80); G['carne'] += [u(f.Movido(f.cabeca(False, .8), cab), .0), T_([(0, .92, .000), (0, 1.02, .030)], .046, .02)]
    # the arms: the right forward and up round the shaft, the left bent across the breast
    G['carne'] += [T_([(.150, .870, -.004), (.196, .745, .016), (.190, .730, .040), (.172, .800, .100)], [.044, .037, .036, .027], .010, n=50), E((X, .820, Z), (.034, .040, .034), .012)] + [T_([(X - .030, .795 + .017 * k, Z + .014), (X - .006, .795 + .017 * k, Z + .034), (X + .024, .795 + .017 * k, Z + .020)], .0092, .002) for k in range(4)]
    G['carne'] += [T_([(-.150, .870, -.004), (-.188, .735, .010), (-.172, .705, .045), (-.060, .770, .124)], [.044, .037, .037, .026], .010, n=50), E((-.034, .782, .132), (.036, .024, .016), .010, rot_z(.3))] + [T_([(-.040 + .004 * k, .796 - .013 * k, .142), (.006 + .004 * k, .806 - .014 * k, .142)], .0080, .002) for k in range(4)]
    G['ouro'] += [T_([(.186 + .031 * math.cos(a), .770 + .010 * math.sin(a), .066 + .031 * math.sin(a)) for a in np.linspace(0, TAU, 18)], .0085), T_([(-.128 + .012 * math.sin(a), .734 + .031 * math.cos(a), .080 + .030 * math.sin(a)) for a in np.linspace(0, TAU, 18)], .0085)]
    # the trunk in its coat, the skirt of feathers; the loincloth's end before it; the mantle down his back
    G['tunica'] += [E((0, .800, -.004), (.142, .130, .086), 0), E((0, .660, .000), (.116, .150, .080), .04), T_([(-.112, .885, -.010), (0, .905, -.012), (.112, .885, -.010)], .046, .04), C_((0, .600, .000), (0, .420, .004), .108, .132, .04), corta(f.Plane((0, .396, 0), (0, -1, 0), ((-.3, .15, -.3), (.3, 1.2, .3))), .004)]
    G['tanga'] += [T_([(0, .590, .116), (0, .470, .132), (0, .330, .146), (0, .205, .156)], [.038, .045, .051, .058], .0, achata=((0, 0, 1), .24)), *[X_([(x, .540, .130 + .012), (x * 1.15, .380, .142 + .015), (x * 1.3, .185, .158 + .017)], [.001, .0035, .0050], .006, n=30) for x in (-.020, .016)], corta(f.Plane((0, .196, .15), (0, -1, 0), ((-.09, .10, .10), (.09, .30, .22))), .002), *[T_([(-.050 + .0125 * k, .200, .157), (-.052 + .0130 * k, .158, .160)], [.0066, .0050], .001, n=6) for k in range(9)], T_([(-.128, .604, .000), (-.080, .600, .086), (0, .598, .112), (.080, .600, .086), (.128, .604, .000), (.080, .604, -.080), (0, .604, -.100), (-.080, .604, -.080), (-.128, .604, .000)], [.018] * 9, .004), E((0, .598, .122), (.030, .026, .020), .006)]
    G['manto'] += [T_([(0, .900, -.090), (0, .660, -.118), (0, .400, -.150), (0, .165, -.160)], [.110, .128, .150, .162], .0, achata=((0, 0, 1), .17)), T_([(-.130, .895, .000), (-.066, .935, -.068), (0, .940, -.090), (.066, .935, -.068), (.130, .895, .000)], .026, .03)]
    # the eagle: the hood of feathers, the great hooked beak over the brow, the lower one under the chin, the crest
    at = lambda x, y, z: v3(x, .985 + y, .040 + z); G['aguia'] += [E(at(0, .140, -.040), (.100, .112, .106), 0), E(at(0, .040, -.055), (.090, .090, .070), .04), tira(f.Ellipsoid(at(0, .076, .062), (.060, .094, .090)), .010)]
    for s in (1, -1): G['aguia'] += [T_([at(.030 * s, .205, .060), at(.066 * s, .196, .040), at(.092 * s, .165, .000)], [.012, .017, .009], .012)]; G['ouro'] += [E(at(.072 * s, .166, .046), (.018, .018, .014), 0, rot_y(.9 * s))]
    G['bico'] += [T_([at(0, .196, .020), at(0, .206, .078), at(0, .186, .122), at(0, .138, .134)], [.056, .046, .028, .006], .0, achata=((1, 0, 0), .86)), T_([at(0, -.022, .010), at(0, -.030, .060), at(0, -.020, .086)], [.040, .027, .008], .0, achata=((0, 1, 0), .55))]
    for k in range(-4, 5): b = at(.0165 * k, .228 - .0022 * k * k, -.030); G['manto' if k % 2 else 'aguia'] += [T_([b, b + v3(.008 * k, .050, -.010), b + v3(.018 * k, .092 - .0026 * k * k, -.034), b + v3(.023 * k, .110 - .0032 * k * k, -.052)], [.011, .0165, .0155, .006], .0, achata=((0, 0, 1), .5))]
    # the torch: splints of fat pine bound with cords, a stone cup on them
    for k in range(7): a = TAU * k / 6; q = 0 if k == 6 else .019; G['haste'] += [T_([(X + q * math.sin(a), .100, Z + q * math.cos(a)), (X + q * math.sin(a), 1.415, Z + q * math.cos(a))], .0128, .002, n=8)]
    G['ouro'] += [T_([(X + .031 * math.sin(a), y, Z + .031 * math.cos(a)) for a in np.linspace(0, TAU, 20)], .0078) for y in (.30, .315, .60, .615, .98, .995, 1.28, 1.295)]
    return G


MASH = ('carne', 'aguia', 'bico', 'tunica', 'manto', 'tanga', 'ouro', 'haste')


def penas_(k, V):
    """Rows of feathers on the eagle man's hood, coat and mantle: → (0..1 along each from its root to its tip, how far inside its edge, across it −.5..5)."""
    esc = dict(aguia=.030, tunica=.040, manto=.062)[k]; y = V[..., 1]; u_ = V[..., 0] if k == 'manto' else np.arctan2(V[..., 0], V[..., 2] + .004) * (.10 if k == 'aguia' else .125); v = -y / esc; j = np.floor(v); fv = v - j; fu = np.mod(u_ / (esc * .80) + .5 * np.mod(j, 2), 1) - .5; return fv, 1 - .55 * (2 * fu) ** 2 - fv, fu


def pluma_rel(k, V):
    fv, de, fu = penas_(k, V); return .0062 * np.where(de > 0, .35 + .65 * fv, .15 * fv) + .0009 * np.exp(-(fu / .07) ** 2) * (de > 0)


def _lampadario():
    G = _homem(); h = .0042 if RASO else .0027; pl_ = lambda k, q: q.desloca(pluma_rel(k, q.V) * (q.V[:, 1] > .45 if k == 'tunica' else 1)) if k in ('aguia', 'tunica', 'manto') else q; m = f.junta(*[pl_(k, f.barro(q, h, it=2)).marca(**{'h_' + n: float(n == k) for n in MASH}) for k, q in G.items()]); lv = f.leve_de(m, 5400, .0050, angulo=60, peso=lambda V: np.where((V[:, 1] > .97) & (V[:, 1] < 1.24) & (np.abs(V[:, 0]) < .1) & (V[:, 2] > .04), .35, 1.0)); X, Z = TOCHA
    D, C = f.perfil(('p', .001, 0), ('p', .030, 0), ('p', .036, .012), ('p', .064, .040), ('p', .074, .072), ('r', .074, .090, .5, 3), ('p', .062, .090), ('p', .055, .070), ('p', .001, .070), h=.0012); ta = f.torno(D, 400, lambda U, V, an, y: -.0045 * (np.abs(np.sin(an * 7)) < .28) * (y > .036) * (y < .066) * (V < .17)); tl = f.torno_leve(C, 16)
    br = f.barro(carvao(.056, 15, 8, .017), .0018, it=2); lb = f.leve_de(br, 220, .0034, angulo=50); pr = (('p', 0, 0), ('p', 0, .024), ('p', -.010, .026), ('p', -.010, .064), ('p', 0, .066), ('p', 0, .086), ('p', -.012, .088))
    from grego import volta
    pa, pl = volta(.448, .448, pr, faces=(0,), h=.0015, passo_=.0020, rel=lambda x, L, y, o: .0045 * ((y > .027) & (y < .063)) * (np.abs(((x / .0746) % 1) - .5) < .30) * (np.abs(((x / .0746) % 1) - .5) > .12 * (np.abs(y - .045) < .010))); tp = [f.Malha(q.V, q.tri(), uv=q.uv).move(mat(rot_x(-PI / 2), (0, .088, 0))) for q in (f.placa(.425, .425, 60, 60), f.placa(.425, .425, 2, 2))]
    M = mat(np.eye(3), (-.035, 0, -.010)); c = mat(np.eye(3), (X - .035, 1.402, Z - .010)); return [Peca('homem', m, lv, [M], id=5, gaiola=.016, peso=1.45, modelo='l'), Peca('taca', ta, tl, [c], id=6, gaiola=.008, modelo='l'), Peca('brasinha', br, lb, [mat(np.eye(3), (X - .035, 1.476, Z - .010))], id=7, gaiola=.006, modelo='l'), Peca('pe-h', pa, pl, [mat(rot_y(k * PI / 2)) for k in range(4)], id=8, gaiola=.008, peso=.8, modelo='l'), Peca('tampo-h', *tp, id=9, gaiola=.008, peso=.4, modelo='l')]


def _fogos(tam):
    b, l = _braseiro(), _lampadario(); [print('  ', q.nome, len(q.leve.tri()) * len(q.vezes)) for q in b + l]; print('  braseiro %d, lampadário %d' % tuple(sum(len(q.leve.tri()) * len(q.vezes) for q in k) for k in (b, l))); dens = f.empacota(b + l, tam, 4); print('  densidade %.0f' % dens); return (b, l), f.grava(b + l, tam, MASC + tuple('h_' + k for k in MASH), ao_longe=.35, ao_perto=.025), dens


def brasa(T, P, on, n):
    """Coals alive under their ash: black where they have gone out, grey on what the air reaches, the red heart in the clefts."""
    q = np.clip(T.fundo * 1.1 + (1 - T.AO) * .9 + .5 * (t.ruido(P, .030, 3, 3) - .55), 0, 1); c = t.mist(t.lin('#2a2422') * (.6 + .9 * n[..., None]), t.lin('#a59a90'), passo(.35, .75, t.ruido(P, .018, 4, 3)) * passo(.45, .1, q) * .85); c = t.mist(c, t.lin('#b3260c'), passo(.40, .60, q)); c = t.mist(c, np.minimum(t.lin('#ff8a1e') * 1.25, 1), passo(.62, .92, q)); T.poe((c, .80, 0.0, (n - .5) * F32(.0008)), on)


@feito
def fogos(tam=1024):
    (b, l), m, dens = assado('fogos', lambda: _fogos(768 if RASO else tam)); T = t.Tela(m, dens); P, N = T.P, T.NO; I = [None] + [T.id(k) for k in range(1, 11)]; n1, n2 = t.ruido(P, .13, 1, 4), t.ruido(P, .007, 2, 3); y = P[..., 1]; an = np.arctan2(P[..., 0], P[..., 2]); cor = lambda c, a=.56, b_=.42: t.lin(c) * (a + b_ * n1[..., None]) * (.86 + .28 * n2[..., None])
    # the clay: burnished red slip, a paler body where it is worn; soot about the mouth
    T.poe((t.mist(cor('#a4552f'), t.lin('#7c3a20'), passo(.35, .75, t.ruido(P, .22, 4, 3))), .56 + .2 * (n2 - .5), 0.0, (n2 - .5) * F32(.0005)), 1.0); va = I[1]
    T.poe((cor(RB), .62, 0.0, 0.0), va * np.maximum((y > .062) * (y < .225) * passo(.55, .75, np.abs(np.sin(an * 8))), (y > .30) * (y < .337))); T.poe((cor(TQ), .5, 0.0, 0.0), va * (y > 1.000) * (y < 1.051) * (np.hypot(P[..., 0], P[..., 2]) > .318)); T.poe((cor('#7e2119'), .5, 0.0, 0.0), va * (y > .350) * (y < .862)); T.poe((cor('#7e2119'), .5, 0.0, 0.0), va * (y > .868) * (y < .990) * (N[..., 1] < .2)); T.poe((cor(OC), .5, 0.0, 0.0), va * passo(.25, .55, T['greca'])); T.poe((cor(TQ), .5, 0.0, 0.0), I[10]); T.poe((t.lin('#1b1512') * (.7 + .7 * n2[..., None]), .85, 0.0, 0.0), va * (np.hypot(P[..., 0], P[..., 2]) < .315) * (y > .90) * (N[..., 1] > -.2) * (y < 1.049)); T.poe((cor(RB), .6, 0.0, 0.0), I[3] * passo(.8, .9, n1 + .5))
    fa = I[2]
    for k, c, r_ in (('pele', '#2f7d84', .48), ('anel', TQ, .42), ('nariz', '#2f7d84', .45), ('labio', '#b23a26', .42), ('faixa', OC, .48), ('pluma', PL, .55), ('olho', '#e4d6b4', .30), ('dente', '#efe3c6', .30), ('disco', OU, .3)): T.poe((cor(c), r_, 0.0, 0.0), fa * T[k])
    T.poe((cor('#1f6e74'), .45, 0.0, 0.0), fa * T['pele'] * passo(.45, .7, n1)); T.poe((t.lin('#191210'), .5, 0.0, 0.0), fa * T['pele'] * (y > .440) * (y < .552) * (np.abs(an) < .46) * passo(.035, .015, np.abs(y - .497) - .030) * .9); a = np.abs(an) * .27; r_ = np.hypot(a - .088, y - .678); T.poe((t.lin('#15100e'), .15, 0.0, 0.0), fa * T['olho'] * passo(.0105, .0085, r_)); T.poe((cor('#e9c24e'), .5, 0.0, 0.0), fa * T['pluma'] * (y > .80) * passo(.866, .876, y - .0) * (y < 1)); T.poe((cor('#c8472e'), .5, 0.0, 0.0), fa * T['pluma'] * (y < .75) * (y < .49))
    for on, y0 in ((I[4], .945),): brasa(T, P, on, n2)
    ba_ = (t.mist(cor('#a4552f'), t.lin('#6d3019'), passo(.35, .75, t.ruido(P, .22, 4, 3))), .72, 0.0, F32(-.0006)); velha(T, ba_, I[1] + I[2] + I[3] + I[10], .92)
    # the eagle man: stone washed with earths
    ho = I[5]; Q = P; T.poe(t.pedra(T, '#a89d8e', '#756b5e', .10, .75, .0008, 3), np.clip(ho + I[6] + I[8] + I[9], 0, 1)); x, z = Q[..., 0], Q[..., 2]; H = {k: T['h_' + k] * ho for k in MASH}; ga = T.aresta * passo(.45, .7, t.ruido(P, .04, 9, 2))
    def penas(k, on, base, ponta):
        """The feathers' colours, each its dark root, its pale tip, the shadow of the one over it."""
        fv, de, fu = penas_(k, P); T.poe((t.mist(cor(base), cor(ponta), passo(.30, .18, de) * (de > 0)) * (.45 + .55 * passo(0, .4, np.where(de > 0, fv + .25, .1))[..., None]), .62, 0.0, np.sin((P[..., 1] + np.abs(fu) * .05) * 900) * F32(.0002)), on)
    T.poe((cor('#9a5636'), .52, 0.0, 0.0), H['carne'] * (1 - .8 * ga)); penas('aguia', H['aguia'], '#4a2f1e', '#cdbb94'); penas('tunica', H['tunica'] * (y > .44), '#d9ccae', '#a8742c'); T.poe((cor(VM), .55, 0.0, 0.0), H['tunica'] * (y < .437)); T.poe((cor(TQ), .5, 0.0, 0.0), H['tunica'] * (y > .437) * (y < .449)); penas('manto', H['manto'], '#1f5f4a', '#2f8580'); T.poe((cor(VM), .55, 0.0, 0.0), H['manto'] * (y < .205) * (y > .17)); T.poe((cor(OC), .40, 0.0, 0.0), H['bico'] * (1 - .6 * ga))
    T.poe((cor('#f0e6d0'), .62, 0.0, 0.0), H['tanga']); fx = (y < .40) * (np.mod(y, .052) < .024) * H['tanga'] * (z > .08); T.poe((cor(VM), .6, 0.0, 0.0), fx); T.poe((cor(TQ), .5, 0.0, 0.0), (y < .22) * (y > .17) * H['tanga'] * (z > .08)); T.poe((cor('#c33f28'), .5, 0.0, 0.0), H['ouro']); ol = H['ouro'] * (y > 1.10) * (y < 1.2) * (np.abs(x) < .1); T.poe((cor('#f0e6cf'), .2, 0.0, 0.0), ol); T.poe((t.lin('#120d0b'), .15, 0.0, 0.0), ol * passo(.0095, .0080, np.hypot(y - 1.152, z - .094)))
    T.poe(t.madeira(T, (0, 1, 0), '#c08a4e', '#80502a', .6), H['haste']); T.poe((t.lin('#2a1d15'), .8, 0.0, 0.0), H['haste'] * passo(1.30, 1.42, y) * .8)
    # (the face: the whites of the eyes, the brows, a band of yellow over the cheeks)
    q = Q - F32([0, .985, .040]); q = q / F32(.80); ax = np.abs(q[..., 0]); cn = H['carne'] * (y > 1.0) * (z > .07); T.poe((cor(OC), .5, 0.0, 0.0), cn * passo(.084, .088, q[..., 1]) * passo(.106, .102, q[..., 1]) * (ax > .018)); ob = cn * passo(1.05, .90, np.hypot((ax - .032) / .0150, (q[..., 1] - .1225) / .0068)); T.poe((cor('#f2ead6'), .2, 0.0, 0.0), ob); T.poe((t.lin('#120d0b'), .15, 0.0, 0.0), ob * passo(.0062, .0052, ax * 0 + np.hypot(ax - .032, q[..., 1] - .1225))); T.poe((t.lin('#1c1311'), .5, 0.0, 0.0), cn * passo(.0045, .0028, np.abs(q[..., 1] - .1415 + 4 * (ax - .033) ** 2)) * (ax > .010) * (ax < .058)); T.poe((cor('#7e3322'), .45, 0.0, 0.0), cn * passo(1.1, .9, np.hypot(ax / .021, (q[..., 1] - .054) / .0075)))
    T.poe((cor('#a4552f'), .55, 0.0, 0.0), I[6]); T.poe((cor(TQ), .5, 0.0, 0.0), I[6] * (y > .073) * (N[..., 1] < .5)); T.poe((t.lin('#1b1512'), .8, 0.0, 0.0), I[6] * (N[..., 1] > -.1) * (np.hypot(P[..., 0], P[..., 2]) < .0625)); brasa(T, P, I[7], n2)
    velha(T, t.pedra(T, '#968b7c', '#5f564b', .10, .82, .0008, 3), ho + I[8], .8, 4, corte=.050)
    pp = I[8] * (y > .025) * (y < .065); T.poe((cor('#7e2119'), .6, 0.0, 0.0), pp * (1 - ga)); T.poe((cor(OC), .5, 0.0, 0.0), pp * passo(.0005, .0025, np.maximum(np.abs(P[..., 0]), np.abs(P[..., 2])) - .2150) * (1 - ga)); T.suja('#1c120c', .75, .12, 1 - np.clip(I[4] + I[7], 0, 1)); T.gasta(.30, 1.30)
    T.poe(t.ouro(T, rug=.32, falha=.04), np.clip(fa * T['disco'], 0, 1)); guarda('fogos', dict(fogos=dict(t=T.fim())), {'braseiro': dict(lods=f.lods(b), anc=dict(fogo=(0, 1.02, 0))), 'lampadario': dict(lods=f.lods(l), anc=dict(bico1=(TOCHA[0] - .035, 1.518, TOCHA[1] - .010)))})


# ------------------------------ the one who brings the rain ------------------------------
MASI = MASC + ('pedra', 'pano', 'jarro', 'agua', 'coroa', 'junta', 'manto', 'saia')


def _idolo(tam):
    """The rain, sitting: hewn out of one block, 0.9 × 0.7 × 2.1 — the feet and the knees together, the arms round a jar that spills, over the collar the ringed eyes and
    the long teeth of the house's own rain, a crown of folded paper with its two bows. (No one god's portrait: this house's own.)"""
    H = v3(0, 1.375, -.095); K = 1.10; M = mat(np.eye(3), H - v3(0, .610 * K, 0), K); G = {k: [u(f.Movido(v, M))] for k, v in _face_chuva().items() if k != 'pluma'}
    B = lambda c, h, r, k=0.0, R=None: u(f.RBox(v3(*c), h, r, R), k)
    G['pele'] += [E(H + v3(0, .02, .085), (.245, .300, .200), .02), T_([(0, 1.00, -.06), (0, 1.20, -.03)], .150, .05)]
    corpo = []; G['manto'] = [B((0, .840, -.135), (.205, .240, .095), .075), B((0, 1.040, -.090), (.235, .040, .075), .075, .05), B((0, .620, -.150), (.285, .240, .110), .050, .04), tira(f.Tubo([(-.5, .372, -.30), (.5, .372, -.30)], .012), .004)]; G['saia'] = [B((0, .455, .030), (.225, .120, .200), .050), B((0, .400, .235), (.085, .095, .030), .020, .02), *[T_([(-.090 + .018 * k, .320, .262), (-.092 + .0184 * k, .300, .268)], .0085, .002) for k in range(11)]]; G['junta'] = []
    for s in (1, -1):
        corpo += [T_([(.150 * s, .520, -.04), (.175 * s, .720, .150), (.172 * s, .755, .205)], [.125, .115, .098], .04), T_([(.172 * s, .750, .205), (.178 * s, .550, .235), (.176 * s, .350, .215)], [.100, .092, .070], .03), E((.176 * s, .325, .262), (.078, .050, .110), .03)]
        corpo += [T_([(.280 * s, 1.060, -.05), (.345 * s, .860, .030), (.330 * s, .790, .120), (.150 * s, .905, .262)], [.092, .076, .070, .052], .03, n=60), E((.112 * s, .905, .292), (.050, .058, .036), .02)] + [T_([(.128 * s, .938 - .028 * k, .300), (.070 * s, .936 - .028 * k, .322)], .0150, .004) for k in range(4)]
        G['anel'] += [u(f.Tubo([(.330 * s + .080 * math.cos(a), .800 + .030 * math.cos(a) * s, .110 + .080 * math.sin(a)) for a in np.linspace(0, TAU, 30)], .020), 0), T_([(.176 * s + .092 * math.cos(a), .400, .215 + .092 * math.sin(a)) for a in np.linspace(0, TAU, 30)], .021)]
        corpo += [E(((.128 + .033 * k) * s, .302, .362 - .006 * k), (.0165, .022, .026), .006) for k in range(4)]
    G['junta'] = corpo; G['jarro'] = [E((0, .860, .245), (.118, .128, .112), 0), T_([(0, .955, .245), (0, 1.010, .245)], [.066, .088], .02)]
    G['agua'] = [T_([(.044 * i, 1.000, .318), (.050 * i, .930, .356 + .006 * (i % 2)), (.056 * i, .760, .352), (.066 * i, .560, .330 + .004 * (i % 2)), (.070 * i, .330, .352), (.074 * i, .290, .376)], [.018, .022, .021, .023, .024, .016], .004, n=60) for i in (-1, 0, 1)] + [E((.044 * i, 1.005, .275), (.030, .020, .044), .01) for i in (-1, 0, 1)]
    a = np.linspace(-1.35, 1.35, 60); G['disco'] += [E((.262 * math.sin(q), 1.085 - .035 * math.cos(q), -.045 + .215 * math.cos(q)), (.028, .028, .022), 0) for q in np.linspace(-1.2, 1.2, 9)]; G['faixa'] += [T_([(.258 * math.sin(q), 1.120 - .035 * math.cos(q), -.050 + .200 * math.cos(q)) for q in a], .026, .004), T_([(.262 * math.sin(q), 1.045 - .030 * math.cos(q), -.045 + .213 * math.cos(q)) for q in a], .018, .004)]
    # the crown: a high band, the folded paper standing behind it like an open book, a bow on either side
    G['coroa'] = [B((0, 1.705, -.060), (.222, .048, .135), .020), B((0, 1.768, -.060), (.240, .014, .152), .010)] + [B((0, 1.36, -.285), (.175, .255, .030), .014)]; G['pano'] = [T_([(.054 * i, 1.780, -.110), (.080 * i, 1.960, -.140), (.094 * i, 2.085 - .006 * i * i, -.165)], [.034, .040, .036], .002, achata=((0, 0, 1), .62)) for i in range(-4, 5)]
    for s in (1, -1): G['pano'] += [E((.300 * s, 1.735, -.030), (.024, .085, .085), 0)] + [B((.292 * s, 1.440, -.070), (.022, .200, .070), .010)]; G['anel'] += [E((.330 * s, 1.735, -.030), (.022, .040, .040), 0)]
    G['disco'] += [E((x, 1.700, .098), (.034, .034, .018), 0) for x in (-.165, -.055, .055, .165)]
    def bloco(q):
        """(the step of the block: waves in two rows, cut in)"""
        x = np.where(np.abs(q.V[:, 0]) / .452 > np.abs(q.V[:, 2]) / .352, q.V[:, 2], q.V[:, 0]); y = q.V[:, 1]; L = .115; k = (x / L) % 1 - .5; o = np.hypot(k * L, y - .150); lado = np.abs(y - .150) < .10; d = -.010 * passo(.055, .062, np.abs(y - .150)) * lado * (np.abs(y - .150) < .085); d -= .009 * lado * passo(.006, .003, np.abs(o - .030)); d -= .009 * lado * passo(.006, .003, np.abs(o - .012)); return q.desloca(d)
    h = .0062 if RASO else .0044; G['pedra'] = [B((0, .150, 0), (.440, .125, .340), .012), B((0, .014, 0), (.450, .020, .350), .008), B((0, .278, .0), (.448, .018, .348), .008)]
    m = []
    for k in MASI:
        if not G.get(k): continue
        q = f.barro(G[k], h if k in ('pele', 'junta', 'pedra', 'agua') else h * .75, it=2); m.append((bloco(q) if k == 'pedra' else q).marca(**{n: float(n == k) for n in MASI}))
    m = f.junta(*m); lv = f.leve_de(m, 5600, .0085, angulo=60, peso=lambda V: np.where((V[:, 1] > 1.10) & (V[:, 1] < 1.68) & (V[:, 2] > .06), .5, 1.0)); p = [Peca('idolo', m, lv, id=1, gaiola=.030)]; dens = f.empacota(p, tam, 4); print('  %d tri, densidade %.0f' % (len(lv.tri()), dens), flush=True); return p, f.grava(p, tam, MASI, ao_longe=.5, ao_perto=.03), dens


@feito
def idolo(tam=1024):
    p, m, dens = assado('idolo', lambda: _idolo(512 if RASO else tam)); T = t.Tela(m, dens); P = T.P; x, y, z = P[..., 0], P[..., 1], P[..., 2]; n1, n2 = t.ruido(P, .16, 1, 4), t.ruido(P, .009, 2, 3); cor = lambda c, a=.72, b=.42: t.lin(c) * (a + b * n1[..., None]) * (.88 + .24 * n2[..., None]); pd = t.pedra(T, '#9a9384', '#6f6a5e', .12, .82, .0010, 5); T.poe(pd, 1.0)
    fio = passo(.40, .62, t.ruido(P, .10, 8, 3)); gasto = 1 - .75 * T.aresta - .25 * fio                 # (the earths left on the stone: whole in the hollows, gone where the hands and the water pass)
    for k, c, r, q in (('manto', '#e2d8bf', .78, .80), ('saia', '#e2d8bf', .78, .85), ('pele', '#4b8285', .66, .80), ('anel', '#e6dcc0', .60, .95), ('olho', '#efe6cc', .32, 1), ('nariz', '#4b8285', .62, .8), ('labio', '#a8402c', .6, .9), ('dente', '#efe6cc', .42, 1), ('faixa', '#c08a3c', .6, .85), ('disco', '#4fa79a', .5, .95), ('jarro', '#a05a3a', .6, .9), ('agua', '#5f979f', .46, .85), ('coroa', '#8c3a2c', .70, .72), ('pano', '#e9dfc6', .74, .95)): T.poe((cor(c), r, 0.0, 0.0), np.clip(T[k] * q * gasto, 0, 1))
    ps = T['pedra']; T.poe((cor('#3f8791'), .7, 0.0, 0.0), ps * (np.abs(y - .150) < .062) * (np.abs(T.NO[..., 1]) < .5) * .75 * gasto); T.poe((cor('#e6dcc0'), .7, 0.0, 0.0), ps * ((y > .262) + (y < .034)) * (np.abs(T.NO[..., 1]) < .5) * .7 * gasto)
    on_ = passo(.004, .000, np.abs(np.hypot(((x / .11) % 1 - .5) * .11, y - .70) - .030)); T.poe((cor('#3f7f8a'), .7, 0.0, 0.0), T['manto'] * gasto * np.clip((np.abs(y - .455) < .022) + (np.abs(y - .940) < .016) * (z < -.1) + on_ * (np.abs(y - .70) < .05), 0, 1) * .85); T.poe((cor('#9c3a2a'), .7, 0.0, 0.0), T['manto'] * gasto * (np.abs(y - .412) < .014) * .85); T.poe((cor('#9c3a2a'), .7, 0.0, 0.0), T['saia'] * gasto * (np.abs((y % .074) - .037) < .012) * .85)
    pn = T['pano'] * (np.abs(x) > .25); T.poe((cor('#231a17'), .7, 0.0, 0.0), np.clip(pn * passo(.030, .024, np.abs((y % .100) - .05)) * (y < 1.62) * .85, 0, 1)); T.poe((cor('#231a17'), .7, 0.0, 0.0), T['pano'] * (np.abs(x) < .40) * (y > 2.035) * .8)
    q = y - (1.375 - .610 * 1.10); yy = q / 1.10; an = np.arctan2(x, z + .095); a = np.abs(an) * .27; T.poe((t.lin('#14100e'), .22, 0.0, 0.0), T['olho'] * passo(.0125, .0100, np.hypot(a - .088, yy - .678))); T.poe((t.lin('#1c1512'), .6, 0.0, 0.0), T['pele'] * (yy > .440) * (yy < .552) * (np.abs(an) < .46) * passo(.035, .015, np.abs(yy - .497) - .030) * .85)
    T.poe((cor('#dfe9df'), .5, 0.0, 0.0), T['agua'] * passo(.55, .8, np.sin(y * 70 + x * 60)) * .7); T.suja('#241d16', .85, .10, longe=.45); T.gasta(.35, 1.25); guarda('idolo', dict(idolo=dict(t=T.fim())), {'idolo': dict(lods=f.lods(p))})


# ------------------------------ the furniture of the court ------------------------------
def esteira(a, b, s=.021):
    """The mat of split reeds, two over and two under, at (a, b) metres: → (its height 0..1, 1 where the reed on top runs along a)."""
    i, j = np.floor(a / s), np.floor(b / s); fa, fb = a / s - i, b / s - j; deita = np.mod(i + j, 4) < 2; k = np.mod(np.where(deita, i + j, i + j), 2); arco = lambda f_, q: np.sqrt(np.clip(1 - (2 * f_ - 1) ** 2, 0, 1)) * (.72 + .28 * np.sin(PI * np.clip((q + f_ * 0) / 2, 0, 1)))
    h = np.where(deita, arco(fb, k + fa), arco(fa, k + fb)); fibra = .06 * np.where(deita, np.sin(b * 5200 + i), np.sin(a * 5200 + j)); return h + fibra * (h > .3), deita.astype(float)


def volta_junco(L, sec, n, passo_=.0022, alto=.0062, amarra=()):
    """A pad of mat L long (x), its section sec [(z, y)] from the back's foot over the top to the front's foot. amarra: where a red cord binds it."""
    s = f.suave([(z, y, 0) for z, y in sec], 900)[:, :2]; l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(s, axis=0), axis=1))]); no_ = f.nrm(np.stack([-np.gradient(s[:, 1]), np.gradient(s[:, 0])], 1)); no_ *= np.sign((no_ * (s - s.mean(0))).sum()); m = max(6, int(l[-1] / passo_)); ll = np.linspace(0, l[-1], m)
    q = lambda k: np.stack([np.interp(k, l, s[:, i]) for i in (0, 1)], 1); nn = f.nrm(np.stack([np.interp(ll, l, no_[:, i]) for i in (0, 1)], 1)); X = np.linspace(-L / 2, L / 2, int(L / passo_) + 1); U_, W_ = np.meshgrid(X, ll, indexing='ij'); h, de = esteira(U_ + L / 2, W_); am = np.max([np.exp(-((U_ - x) / .010) ** 4) for x in amarra], 0) if len(amarra) else np.zeros_like(h)
    d = np.where(am > .4, .0085 + .0022 * np.sin((U_ * 0 + W_) * 700 + U_ * 420), h * alto); p = q(ll); al = f.grade(np.stack([U_, p[None, :, 1] + d * nn[None, :, 1], p[None, :, 0] + d * nn[None, :, 0]], -1), A=dict(deita=de.ravel(), corda=(am > .4).ravel().astype(float)))
    lk = np.linspace(0, l[-1], n + 1); pk = q(lk); U_, K = np.meshgrid([-L / 2, L / 2], np.arange(n + 1), indexing='ij'); lv = f.grade(np.stack([U_, pk[K, 1], pk[K, 0]], -1), uv=np.stack([U_, lk[K]], -1))
    for g in (al, lv):  # (its skin outward, whichever way it was run)
        T = g.tri(); c = np.cross(g.V[T[:, 1]] - g.V[T[:, 0]], g.V[T[:, 2]] - g.V[T[:, 0]]); e = g.V[T].mean(1) - [0, np.mean([y for _, y in sec]), np.mean([z for z, _ in sec])]; g.F = g.F[:, ::-1] if (c * e).sum() < 0 else g.F
    return al, f.fecha_normais(f.Malha(lv.V, lv.tri(), uv=lv.uv), 80)


def quadro(w, h, rel, passo_=.0022, mascaras=()):
    """A carved panel facing +Z, its foot at y 0: rel(x, y) → (metres out, {mask})."""
    q = f.placa(w, h, int(w / passo_), int(h / passo_), lambda x, y: rel(x, y + h / 2)); lv = f.placa(w, h, 2, 2); return f.Malha(q.V, q.tri(), A=q.A).t(0, h / 2, 0), f.Malha(lv.V, lv.tri(), uv=lv.uv).t(0, h / 2, 0)


_FRET = {}
def greca_(x, y, L, y0, y1, n, k='a'):
    """The stepped fret as a height 0..1, n of them in L metres, between y0 and y1."""
    if k not in _FRET: F = rv.Folha(1.0, .30 if k == 'a' else .52, 1100, 1, em_x=True); m = F.mascara(lambda c, p: mo.greca(c, p, 1.0, .006, F.h - .006, 4 if k == 'a' else 2)); _FRET[k] = (F.secao(m, 'chanfro', .012), F.h, 4 if k == 'a' else 2)
    H, h, m = _FRET[k]; v = (y - y0) / (y1 - y0) * h; return np.where((y > y0) & (y < y1), f.le_img(H, x / L * n / m, v, 1.0, h), 0)


def pata_barro(alt, h=.0032):
    """The council table's foot: a jaguar's foreleg, broad, its paw on the floor, its shoulder under the slab; facing +Z, alt tall. → (paws, claws)."""
    P = [T_([(0, alt + .03, -.030), (0, alt * .72, -.024), (0, alt * .40, -.006), (0, .110, -.022)], [.150, .118, .092, .078], 0, n=40), E((0, .070, .030), (.112, .074, .125), .03), T_([(.075, alt * .80, .020), (.070, alt * .55, .050), (.045, alt * .30, .050)], [.018, .030, .014], .03), T_([(-.075, alt * .80, .020), (-.070, alt * .55, .050), (-.045, alt * .30, .050)], [.018, .030, .014], .03), X_([(0, alt * .85, .110), (0, alt * .5, .090), (0, .20, .070)], [.006, .012, .005], .04)]
    G = []
    for k in (-1.5, -.5, .5, 1.5):
        x = k * .054; z = .095 + (.024 if abs(k) < 1 else 0); P += [T_([(x, .098, z - .03), (x, .092, z + .040), (x, .046, z + .072)], [.032, .040, .030], .007)]; G += [C_((x, .052, z + .080), (x, .012, z + .118), .0155, .0035)]
    P += [X_([(k * .054, .170, .070), (k * .054, .130, .160), (k * .054, .035, .205)], [.004, .0075, .0065], .008) for k in (-1, 0, 1)]; P += [T_([(-.17, alt - .020, -.030), (.17, alt - .020, -.030)], .035, .02), corta(f.Plane(v3(0, alt, 0), v3(0, 1, 0), ((-.4, -.2, -.4), (.4, alt + .3, .4))), .0), corta(f.Plane(v3(0, .002, 0), v3(0, -1, 0), ((-.4, -.2, -.4), (.4, alt + .3, .4))), .0)]
    return f.barro(P, h, it=2), f.barro(G, h * .7, it=1)


ALT_M, ESP_M = .760, .130     # (the council's slab: its top, its thickness)


def _moveis(tam):
    from grego import volta
    p = {}; add = lambda n, *a, **k: p.__setitem__(n, Peca(n, *a, id=len(p) + 1, **{**k, 'modelo': n})); hp = .0026 if RASO else .0017
    # the bench: a pad of mat on a chest of carved cedar, .80 of it at a time
    sec = [(-.186, .300), (-.200, .330), (-.197, .405), (-.165, .446), (0, .452), (.165, .446), (.197, .405), (.200, .330), (.186, .300)]; add('almofada', *volta_junco(.80, sec, 14, hp, amarra=(-.32, .32)), gaiola=.014, modelo='banco')
    def frente(x, y):  # (a frame, and sunk in it the fret between two rows of discs)
        a = np.abs(x); mold = np.maximum(a - .372, np.maximum(.052 - y, y - .272)); fundo = passo(.0, -.006, mold); g = greca_(x + .372, y, .744, .078, .246, 4); d = -.016 * fundo + .0125 * g * fundo; pe = (y < .036) & (np.abs(((x / .4) % 1) - .5) < .36); return d - .028 * pe * passo(.036, .030, y), dict(fundo=fundo, alto=g * fundo, pe=pe.astype(float))
    add('frente', *quadro(.80, .305, frente, hp), gaiola=.034, modelo='banco')
    def topo_(x, y): a = np.maximum(np.abs(x) - .145, np.maximum(.052 - y, y - .272)); fu = passo(0, -.006, a); r = np.hypot(x, y - .162); g = passo(.082, .076, r) * (.75 + .25 * passo(.034, .040, r) - .9 * passo(.052, .049, np.abs(r - .0) + 0) * (r > .040)); return -.014 * fu + .013 * g * fu, dict(fundo=fu, alto=g * fu, pe=np.zeros_like(x))
    add('lado', *quadro(.372, .305, topo_, hp), gaiola=.024, modelo='banco')
    def ponta(x, y): i = np.floor(x / .031); fx = x / .031 - i; h = np.sqrt(np.clip(1 - (2 * fx - 1) ** 2, 0, 1)); w = np.clip(1 - np.maximum(np.abs(x) - .165, np.abs(y - .076) - .044) / .030, 0, 1); return .010 * h * w - .02 * (1 - w), dict(deita=np.zeros_like(x), corda=np.zeros_like(x))
    fu_ = [(-.186, .0), (-.199, .030), (-.196, .105), (-.165, .145), (0, .151), (.165, .145), (.196, .105), (.199, .030), (.186, .0)]; ph = f.placa(.40, .152, 180, 70, lambda x, y: ponta(x, y + .076)); ph = f.Malha(ph.V, ph.tri(), A=ph.A).t(0, .076, 0); q = np.array([[0, 0], *fu_]); lv = f.Malha(np.c_[q, np.zeros(len(q))], np.array([[0, i + 1, i] for i in range(1, len(fu_))]), uv=q); T = lv.tri(); lv.F = lv.F if np.cross(lv.V[T[0, 1]] - lv.V[T[0, 0]], lv.V[T[0, 2]] - lv.V[T[0, 0]])[2] > 0 else lv.F[:, ::-1]; add('ponta', ph, f.fecha_normais(lv, 60), gaiola=.022, modelo='banco')
    # the high seat's back: a mat stretched on a frame of bound reeds that leans and curls over at its head, a disc of the sun on it
    def costas(x, y):
        h, de = esteira(x + .4, y); r = np.hypot(x, y - .585); di = passo(.112, .108, r); an = np.arctan2(x, y - .585); ra = np.abs(((an / TAU * 16) % 1) - .5) * 2; rai = (r > .068) & (r < .104) & (ra < .62 * (1.35 - r * 5)); bo = passo(.044, .036, r); d = np.where(di > .5, .010 + .006 * rai + .010 * bo + .005 * (np.abs(r - .058) < .006), h * .0060); return d, dict(deita=de * (1 - di), corda=np.zeros_like(x), disco=di, raio=np.clip(rai * 1.0 + bo + (np.abs(r - .058) < .006), 0, 1))
    add('costas', *quadro(.46, .86, costas, hp), gaiola=.026, modelo='cadeira')
    def curva(m): V = m.V; V[:, 1] = np.where(V[:, 1] < .30, .30 - (.30 - V[:, 1]) * 1.40, V[:, 1]); y = np.maximum(V[:, 1], 0); V[:, 2] += -.060 * (y / .86) ** 2 - .055 * passo(.62, .92, y); return m
    seis = f.placa(.46, .86, 2, 9); p['costas'].leve = f.fecha_normais(curva(f.Malha(seis.V, seis.tri(), uv=seis.uv).t(0, .43, 0)), 80); curva(p['costas'].alta); vira = rot_y(PI); at_, lt_ = quadro(.46, .86, costas, hp); lt_ = f.Malha(seis.V, seis.tri(), uv=seis.uv).t(0, .43, 0); add('costas-tras', curva(at_.move(mat(vira))), f.fecha_normais(curva(lt_.move(mat(vira))), 80), gaiola=.026, peso=.6)
    C = np.array([(.245, y, 0) for y in np.linspace(-.12, .80, 26)] + [(.245 - .055 * (1 - math.cos(a)), .80 + .085 * math.sin(a), 0) for a in np.linspace(.15, PI / 2, 8)] + [(x, .885, 0) for x in (.12, 0)]); C[:, 2] += -.060 * (np.maximum(C[:, 1], 0) / .86) ** 2 - .055 * passo(.62, .92, C[:, 1])
    def feixe(u_, v): k = np.exp(-((np.mod(u_, .115) - .0575) / .013) ** 4); return (1 - (k > .4)) * .0030 * (np.abs(np.sin(v / .030 * 4.5)) ** .7) + (k > .4) * (.0050 + .0014 * np.sin(u_ * 900 + v * 40))
    S_ = f.suave(C, 420); sa, sl = f.redonda(64, .030), f.redonda(12, .031); al = f.varre(sa, S_, relevo=feixe); lv = f.varre(sl, S_[np.r_[0:300:60, 300:420:14, 419]]); L_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(S_, axis=0), axis=1))]); k = spatial.cKDTree(S_).query(al.V)[1]; al = f.Malha(al.V, al.tri()).marca(corda=(np.exp(-((np.mod(L_[k], .115) - .0575) / .013) ** 4) > .4).astype(float), deita=1.0); add('feixe', al, f.Malha(lv.V, lv.tri(), uv=lv.uv), gaiola=.012, angulo=80, modelo='cadeira')
    # its plumes: five, short, out of the head of the back
    al = f.pena(.150, .062, 0, .16, (90, 40)); lv = f.pena(.150, .062, 0, .16, (8, 5)); fecha = lambda m, e: f.junta(m, f.Malha(m.V - [0, 0, e], m.tri()[:, ::-1], uv=None if m.uv is None else m.uv + [.0, .16])); add('pluma', fecha(f.Malha(al.V, al.tri()), .002), f.fecha_normais(fecha(f.Malha(lv.V, lv.tri(), uv=lv.V[:, :2].copy()), .002), 60), gaiola=.008, modelo='cadeira')
    # the council's table: the slab's edge a metre at a time, the top, the feet
    pr = (('p', -.030, 0), ('p', -.004, .012), ('p', .0, .022), ('p', -.010, .026), ('p', -.010, .100), ('p', .002, .104), ('r', .002, ESP_M, .45, 4), ('p', -.020, ESP_M))
    def borda(x, L, y, o): g = greca_(x + L / 2, y, L, .030, .096, 5, 'b'); return .0085 * g, dict(greca=g)
    va, vl = volta(1.0, 1.10, pr, faces=(0,), rel=borda, h=.0016, passo_=.0024, retas=((0, 0), (0, 1))); add('borda', va, vl, gaiola=.012, modelo='mesa'); va, vl = volta(4.0, 1.10, pr, faces=(3,), rel=borda, h=.0016, passo_=.0024); add('topo-borda', va.t(-2.0, 0, 0), vl.t(-2.0, 0, 0), gaiola=.012, modelo='mesa')
    def tampo(x, y): e = .53 - np.abs(y); li = np.exp(-((e - .055) / .005) ** 4) + np.exp(-((e - .085) / .0035) ** 4); r = np.hypot(x, y); s_ = np.exp(-((r - .30) / .005) ** 4) + np.exp(-((r - .255) / .0035) ** 4); an = np.arctan2(x, y); pt = np.abs(((an / TAU * 12) % 1) - .5) * 2; raio = (r > .10) * passo(.012, .006, np.abs((r - .10) / .14 - (1 - pt) * 1.0) * .1) * (r < .245); return -.0016 * np.clip(li + s_ + raio, 0, 1), dict(risco=np.clip(li + s_ + raio, 0, 1))
    q = f.placa(1.0, 1.06, 400, 420, tampo); lq = f.placa(1.0, 1.06, 2, 2); gi = mat(rot_x(-PI / 2), (0, ESP_M, 0)); add('tampo', f.Malha(q.V, q.tri(), A=q.A).move(gi), f.Malha(lq.V, lq.tri(), uv=lq.uv).move(gi), gaiola=.010, peso=.72, modelo='mesa')
    pt, ga = pata_barro(ALT_M - ESP_M, .0052 if RASO else .0034); pt = f.junta(pt.marca(garra=0), ga.marca(garra=1)); lp = f.leve_de(pt, 620, .0065, angulo=58); add('pata', pt, lp, gaiola=.018, peso=1.15, modelo='pata')
    # the bracket: a plumed serpent's head that comes out of the wall and bears the beam's rest on its brow; the wall z 0, its foot y 0, .40 × .60 out × .72
    G = dict(pele=[], labio=[], dente=[], olho=[], plu=[], laje=[]); q = G['pele']
    q += [T_([(0, .010, .055), (0, .150, .070), (0, .330, .120), (0, .470, .200)], [.082, .098, .118, .128], 0, n=50), E((0, .552, .235), (.126, .100, .150), .04), T_([(0, .545, .280), (0, .520, .400), (0, .515, .480)], [.100, .088, .072], .03), T_([(0, .520, .480), (0, .540, .548), (0, .590, .566), (0, .618, .530)], [.066, .046, .034, .022], .02)]
    q += [T_([(0, .365, .120), (0, .315, .250), (0, .300, .380), (0, .318, .470)], [.105, .088, .070, .042], .03), tira(E((0, .400, .400), (.092, .036, .170)), .012)]
    q += [X_([(-.16, y, .20), (0, y - .012, .165 + .20 * max(0, y - .12)), (.16, y, .20)], .0055, .006) for y in (.055, .100, .145, .190, .235)]
    for s in (1, -1):
        q += [T_([(.090 * s, .600, .170), (.112 * s, .628, .290), (.088 * s, .612, .400), (.070 * s, .640, .450), (.090 * s, .640, .470)], [.012, .026, .022, .016, .010], .010), T_([(.040 * s + .020 * s * math.cos(a), .572 + .020 * math.sin(a), .562) for a in np.linspace(0, TAU, 20)], .0085, .004)]
        G['labio'] += [T_([(.050 * s, .452, .535), (.076 * s, .446, .470), (.096 * s, .444, .330), (.116 * s, .430, .210), (.126 * s, .376, .165), (.128 * s, .335, .200), (.118 * s, .340, .235)], [.014, .019, .019, .019, .018, .016, .012], 0, n=60), T_([(.048 * s, .352, .480), (.080 * s, .345, .420), (.096 * s, .358, .300), (.108 * s, .378, .215)], [.012, .015, .015, .013], 0)]
        G['dente'] += [C_((.062 * s, .452, .496), (.060 * s, .310, .510), .0210, .0040), C_((.026 * s, .452, .528), (.025 * s, .396, .534), .0135, .0070)] + [C_((.084 * s + .006 * k * s, .444, .410 - .052 * k), (.082 * s + .006 * k * s, .392, .405 - .052 * k), .0140, .0040) for k in range(4)] + [C_((.056 * s, .345, .440), (.058 * s, .415, .452), .0130, .0035)]
        G['olho'] += [E((.100 * s, .553, .315), (.030, .038, .038), 0)]; q += [T_([(.106 * s, .553 + .049 * math.sin(a), .315 + .049 * math.cos(a)) for a in np.linspace(0, TAU, 40)], .0130, .004, n=60)]
        for k in range(6): a = 1.15 - .42 * k; d_ = v3(0, math.sin(a), -math.cos(a) * .55); b_ = v3(.108 * s, .485 - .024 * k, .150); e_ = b_ + d_ * .165 + v3(.075 * s, 0, 0); G['plu'] += [T_([b_, (b_ + e_) / 2 + v3(.020 * s, 0, 0), e_], [.020, .032, .015], .004, achata=((.9 * s, 0, .45), .45), n=30), X_([b_ + v3(.012 * s, 0, .012), (b_ + e_) / 2 + v3(.032 * s, 0, .012), e_ + v3(.008 * s, 0, .008)], .0035, .003)]
    G['labio'] += [T_([(0, .368, .400), (0, .352, .500), (0, .290, .545), (0, .235, .540)], [.026, .024, .020, .014], 0, achata=((0, .5, .85), .5)), *[T_([(0, .250, .542), (.022 * s, .205, .548), (.036 * s, .175, .560)], [.012, .010, .003], .004) for s in (1, -1)]]
    G['laje'] += [u(f.RBox((0, .682, .300), (.200, .038, .300), .006, None)), X_([(-.3, .659, .603), (.3, .659, .603)], .004, .002)] + [E((x, .690, .600), (.021, .021, .011), .002) for x in np.linspace(-.160, .160, 5)] + [E((.200 * s, .690, z), (.011, .021, .021), .002) for s in (1, -1) for z in np.linspace(.060, .540, 7)] + [u(f.RBox((0, .026, .062), (.112, .026, .062), .008, None))]
    G = {k: v + [corta(f.Plane(v3(0, 0, .001), v3(0, 0, -1), ((-.6, -.4, -.4), (.6, 1.2, 1.2))), .0), corta(f.Plane(v3(0, .001, 0), v3(0, -1, 0), ((-.6, -.4, -.4), (.6, 1.2, 1.2))), .0)] for k, v in G.items()}; hb = .0052 if RASO else .0034; ms = {k: f.barro(v, hb, it=2) for k, v in G.items()}
    b = f.junta(*[m.marca(**{n: float(n == k) for n in ('labio', 'dente', 'olho', 'plu', 'laje')}) for k, m in ms.items()])
    add('mensula', b, f.leve_de(b, 3400, .0056, angulo=56), gaiola=.022, peso=.80)
    # the disc: the sun of the band, beaten gold: a face of rays, a ring of beads
    P, K = f.perfil(('p', .001, .034), ('p', .050, .034), ('p', .058, .022), ('p', .150, .016), ('p', .160, .028), ('r', .200, .012, .5, 4), ('p', .222, .010), ('p', .226, 0), h=.0011)
    def sol(x, y):  # (its boss set with turquoise, eight rays and eight short ones ridged on a red ground, a cord, forty beads, the rim)
        r = np.hypot(x, y); an = np.arctan2(x, y); k = np.abs(((an / TAU * 8 + .5) % 1) - .5) * 2; k2 = np.abs(((an / TAU * 8) % 1) - .5) * 2; w = np.clip((r - .062) / .086, 0, 1); m1 = (.60 * (1 - w) - k) * r * .39; m2 = (.42 * (1 - w / .74) - k2) * r * .39; de = (r > .061) & (r < .149); ra = np.clip(np.maximum(m1, m2), 0, None) * de; arco = lambda c, l: np.sqrt(np.clip(1 - ((r - c) / l) ** 2, 0, 1)); q_ = np.hypot((((an / TAU * 40) % 1) - .5) * TAU * .182 / 40, r - .182)
        z = np.select([r < .049, r < .149, r < .200, r < .2255], [.030, .013, .010, .009], -.004) + .009 * arco(.055, .0065) + .011 * arco(.155, .0065) + .009 * arco(.211, .013) + np.minimum(ra * 1.1, .010) + (ra > 0) * .0035 + .0105 * np.sqrt(np.clip(1 - (q_ / .0125) ** 2, 0, 1)); return z, dict(raio=(ra > 0).astype(float), rr=r)
    q_ = f.placa(.47, .47, 420, 420, sol); lv = f.torno_leve(K[::-1], 40).move(mat(rot_x(PI / 2))); add('disco', f.Malha(q_.V, q_.tri(), A=q_.A), lv, gaiola=.014, peso=1.15)
    L = list(p.values()); dens = f.empacota(L, tam, 4); print('  densidade %.0f' % dens, {k: len(q.leve.tri()) for k, q in p.items()}); return p, f.grava(L, tam, ('deita', 'corda', 'fundo', 'alto', 'pe', 'disco', 'raio', 'greca', 'risco', 'garra', 'rr', 'labio', 'dente', 'olho', 'plu', 'laje'), ao_longe=.35, ao_perto=.025), dens


def _monta(p):
    """The furniture put together out of its pieces."""
    G = lambda a, *t_: mat(rot_y(a), t_); m = {}; xs = (-.8, 0, .8); vir = lambda M: M @ mat(np.eye(3))
    m['banco-corte'] = [outra(p['almofada'], *[G(0, x, 0, 0) for x in xs]), outra(p['frente'], *[G(a, x, 0, z) for a, z in ((0, .186), (PI, -.186)) for x in xs]), outra(p['lado'], *[G(a, x, 0, 0) for a, x in ((PI / 2, 1.194), (-PI / 2, -1.194))]), outra(p['ponta'], *[G(a, x, .300, 0) for a, x in ((PI / 2, 1.2), (-PI / 2, -1.2))])]
    k = .55 / .80; Z = .030; e = lambda a, sx, sy, sz, *t_: mat(rot_y(a), t_) @ np.diag([sx, sy, sz, 1.0]); cs = mat(rot_x(-.05), (0, .455, -.215))
    m['cadeira-alta'] = [outra(p['almofada'], e(0, .70, 1, 1.26, 0, 0, Z)), outra(p['frente'], e(0, .70, 1, 1, 0, 0, Z + .235), e(PI, .70, 1, 1, 0, 0, Z - .235)), outra(p['lado'], *[e(a, 1.25, 1, 1, x, 0, Z) for a, x in ((PI / 2, .276), (-PI / 2, -.276))]), outra(p['ponta'], *[e(a, 1.26, 1, 1, x, .300, Z) for a, x in ((PI / 2, .280), (-PI / 2, -.280))]), outra(p['costas'], cs @ mat(np.eye(3), (0, 0, .012)), ), outra(p['costas-tras'], cs @ mat(np.eye(3), (0, 0, -.006))), outra(p['feixe'], cs, cs @ ESP_X), outra(p['pluma'], *[cs @ mat(rot_z(-.20 * i) @ rot_x(-.10), (.052 * i, .884 - .0035 * i * i, -.110 - .003 * (i % 2))) @ np.diag([1, 1.0 - .055 * abs(i), 1, 1]) for i in range(-3, 4)])]
    def mesa(L, w):
        n = int(round(L)); y = ALT_M - ESP_M; kz = w / 1.10; xs = [(i - (n - 1) / 2) * 1.0 for i in range(n)]; px = np.linspace(-L / 2 + .42, L / 2 - .42, 3 if n < 5 else 4); return [outra(p['borda'], *[G(0, x, y, w / 2 - .55) for x in xs], *[G(PI, x, y, -w / 2 + .55) for x in xs]), outra(p['topo-borda'], *[mat(rot_y(a), (s * L / 2, y, 0)) @ np.diag([1, 1, kz, 1.0]) for a, s in ((0, 1), (PI, -1))]), outra(p['tampo'], *[mat(np.eye(3), (x, y, 0)) @ np.diag([1, 1, kz, 1.0]) for x in xs]), outra(p['pata'], *[G(a, x, 0, s * (w / 2 - .245)) for x in px for a, s in ((0, 1), (PI, -1))])]
    m['mesa-conselho'] = mesa(4.0, 1.10); m['mesa-grande'] = mesa(6.0, 1.30); m['mensula'] = [p['mensula']]; m['disco'] = [p['disco']]; return m
ESP_X = f.ESPELHO if f.ESPELHO.shape == (4, 4) else mat(f.ESPELHO)


@feito
def moveis(tam=1024):
    p, m, dens = assado('moveis', lambda: _moveis(768 if RASO else tam)); T = t.Tela(m, dens); I = {k: T.id(q.id) for k, q in p.items()}; T.P = T.P.copy(); T.P[..., 0] = np.where(I['borda'] + I['tampo'] > .5, np.abs(T.P[..., 0]), T.P[..., 0])    # (the slab comes a metre at a time: its clouds folded over its middle, so that one end meets the other)
    P, N = T.P, T.NO; n1, n2 = t.ruido(P, .12, 1, 4), t.ruido(P, .006, 2, 3); cor = lambda c, a=.78, b_=.40: t.lin(c) * (a + b_ * n1[..., None]) * (.90 + .20 * n2[..., None]); y = P[..., 1]
    # reeds: each its own tone, straw gold to grey green; the red cords
    ju = I['almofada'] + I['ponta'] + (I['costas'] + I['costas-tras']) * (1 - T['disco']) + I['feixe']; fio = t.ruido(P, .020, 6, 2); T.poe((t.mist(cor('#d2ab63'), t.lin('#a9813f'), T['deita'] * .55) * (.72 + .6 * fio[..., None]), .58, 0.0, (n2 - .5) * F32(.0004)), ju); T.poe((cor('#9d2c20'), .62, 0.0, 0.0), T['corda'] * ju)
    # cedar, carved, the grounds red, the fret in ochre
    ce = I['frente'] + I['lado']; T.poe(t.madeira(T, (1, 0, 0), '#8a5230', '#54301a', .46), ce); T.poe((cor('#8c241a'), .58, 0.0, 0.0), ce * T['fundo'] * (1 - passo(.15, .4, T['alto']))); T.poe((cor(OC), .5, 0.0, 0.0), ce * passo(.25, .5, T['alto'])); T.poe((t.lin('#120c08'), .8, 0.0, 0.0), ce * T['pe'] * (y < .034)); tq_ = I['lado'] * passo(.045, .040, np.hypot(P[..., 0], y - .162)) * T['alto']; T.poe((cor(TQ), .45, 0.0, 0.0), tq_)
    di = (I['costas'] + I['costas-tras']) * T['disco']; T.poe((cor(TQ), .42, 0.0, 0.0), di); T.poe((t.mist(cor(PL), cor('#2f9a8a'), passo(.3, .8, n1)), .5, 0.0, np.sin(y * 900 + np.abs(P[..., 0]) * 500) * F32(.0002)), I['pluma']); T.poe((cor('#d9cfa8'), .5, 0.0, 0.0), I['pluma'] * passo(.0040, .0022, np.abs(P[..., 0]))); T.poe((cor('#b23a26'), .5, 0.0, 0.0), I['pluma'] * passo(.118, .122, y))
    # the slab: dark stone polished by hands, its fret painted; the paws ochre and spotted
    la = I['borda'] + I['topo-borda'] + I['tampo']; T.poe((lambda c, r_, m_, h: (c, r_, m_, h))(*t.pedra(T, '#6f675e', '#3d3833', .14, .42, .0003, 5)), la); T.poe((cor('#8c241a'), .55, 0.0, 0.0), (I['borda'] + I['topo-borda']) * (y > .0265) * (y < .100) * (1 - passo(.2, .5, T['greca']))); T.poe((cor(OC), .5, 0.0, 0.0), (I['borda'] + I['topo-borda']) * passo(.3, .55, T['greca'])); T.poe((cor('#a4342a'), .5, 0.0, 0.0), I['tampo'] * T['risco']); T.poe((t.lin('#8f8678') * (.85 + .3 * n1[..., None]), .30 + .1 * n2, 0.0, 0.0), I['tampo'] * (1 - T['risco']) * .7)
    pa = I['pata'] * (1 - T['garra']); T.poe(t.pedra(T, '#8d857b', '#565049', .10, .80, .0012, 3), I['pata']); falta = np.clip(T.aresta * passo(.45, .7, t.ruido(P, .06, 9, 2)) + passo(.72, .78, t.ruido(P, .05, 11, 3)), 0, 1); T.poe((t.mist(cor('#c98324'), t.lin('#e6cf9e'), passo(.17, .06, y) * .7), .5, 0.0, 0.0), pa * (1 - falta * .85)); d, th, nu, R = rosetas(P, N, pa, lambda C, Nc: np.interp(C[:, 1], [.10, .18, .40, .60], [.013, .020, .036, .050]), seed=4, n=20000); d = np.where(R > 0, d, 9) + (t.ruido(P, .018, 5, 2) - .5) * .34; gr = R > .030; k = np.floor(3 + 2.99 * nu); an = passo(0, .10, .235 * (.30 + .85 * np.abs(np.cos(th * k / 2 + nu * 9))) - np.abs(d - .72)); T.poe((t.lin('#1c1512') * (.8 + .6 * n2[..., None]), .42, 0.0, F32(-.0014)), pa * np.where(gr, an, passo(.72, .60, d)) * (1 - falta * .8)); T.poe((t.lin('#e9dcc0') * (.8 + .3 * n2[..., None]), .28, 0.0, 0.0), I['pata'] * T['garra'])
    # the bracket: cedar, its steps red and turquoise, the cords of cloud pale
    me = I['mensula']; T.poe(t.madeira(T, (0, 0, 1), '#8a5230', '#54301a', .5), me); pe_ = me * (1 - np.clip(T['labio'] + T['dente'] + T['olho'] + T['plu'] + T['laje'], 0, 1)); ax = np.abs(P[..., 0]); z = P[..., 2]
    esc = np.hypot(np.mod(y / .030 + .5 * np.mod(np.floor(z / .034), 2), 1) - .5, np.mod(z / .034, 1) - .5); T.poe((t.mist(cor('#1f7c6c'), cor('#2f9a8a'), passo(.50, .42, esc)), .5, 0.0, F32(.0008) * passo(.50, .36, esc)), pe_); T.poe((cor(OC), .5, 0.0, 0.0), pe_ * passo(.078, .070, ax) * (y < .36) * (N[..., 2] > .15)); T.poe((cor('#7c1f18'), .5, 0.0, 0.0), pe_ * passo(.105, .098, ax) * (y > .355) * (y < .450) * (z > .22))
    T.poe((cor(OC), .45, 0.0, 0.0), pe_ * passo(.040, .043, np.hypot(y - .553, z - .315)) * passo(.066, .063, np.hypot(y - .553, z - .315)) * (ax > .085)); T.poe((cor('#a4281c'), .45, 0.0, 0.0), me * T['labio']); T.poe((cor('#efe3c6'), .32, 0.0, 0.0), me * T['dente']); T.poe((cor('#e9dcc0'), .30, 0.0, 0.0), me * T['olho']); T.poe((t.lin('#120d0b'), .3, 0.0, 0.0), me * T['olho'] * passo(.021, .018, np.hypot(y - .553, z - .315)))
    T.poe((t.mist(cor('#1f7a4a'), cor('#c98324'), passo(.158, .166, ax)), .5, 0.0, 0.0), me * T['plu']); T.poe((cor(VM), .55, 0.0, 0.0), me * T['laje'] * (np.abs(N[..., 1]) < .8) * (y > .660)); T.poe((cor(OC), .5, 0.0, 0.0), me * T['laje'] * np.maximum(passo(.6070, .6085, z), passo(.2070, .2085, ax)))
    T.suja('#1c120c', .62, .12); T.gasta(.30, 1.35, mask=1 - ju)
    chao_ = I['disco'] * passo(.0600, .0615, T['rr']) * passo(.1475, .1460, T['rr']) * (1 - T['raio']); ou = np.clip(di * T['raio'] + I['disco'] * (1 - chao_), 0, 1); T.poe((cor(VM), .55, 0.0, 0.0), chao_); T.poe(t.ouro(T, rug=.26, falha=.03, martelo=.0006), ou); T.poe((cor(TQ), .4, 0.0, 0.0), I['disco'] * passo(.0490, .0475, T['rr']) * 1.0)
    mo_ = _monta(p); [print('  ', k, sum(len(q.leve.tri()) * len(q.vezes) for q in v)) for k, v in mo_.items()]; guarda('moveis', dict(moveis=dict(t=T.fim())), {k: dict(lods=f.lods(v), anc=dict(assento=(0, .455, 0)) if k in ('banco-corte', 'cadeira-alta') else None) for k, v in mo_.items()})


# ------------------------------ what is drawn and carved flat: the door's leaf, the screen ------------------------------
def pluma2(c, p, x, y, L, w, g=0.0, parte=0):
    """A feather hanging from (x, y), L long: parte 0 its vanes, 1 its rib, 2 its tip."""
    c.save(); c.translate(float(x), float(y)); c.rotate(math.degrees(g))
    if parte == 0: c.drawPath(mo.via(np.concatenate([[(-w * .30, 0), (w * .30, 0)], mo.bez((w * .5, -L * .35), (w * .56, -L * .86), (w * .34, -L * 1.0), (0, -L), 16), mo.bez((0, -L), (-w * .34, -L), (-w * .56, -L * .86), (-w * .5, -L * .35), 16)]), True), p)
    if parte == 1: c.drawPath(mo.fita([(0, 0), (0, -L * .6), (0, -L * .93)], [w * .085, w * .06, w * .02], (0, 0)), p)
    if parte == 2: c.drawPath(mo.via(np.concatenate([[(-w * .52, -L * .80), (0, -L * .74), (w * .52, -L * .80)], mo.bez((w * .55, -L * .88), (w * .34, -L * 1.0), (w * .1, -L), (0, -L), 12), mo.bez((0, -L), (-w * .1, -L), (-w * .34, -L), (-w * .55, -L * .88), 12)]), True), p)
    c.restore()


def cempoal(F, fl, dentro=1.0, alto=.012, cores=(OC, '#d9781f', '#c33f28')):
    """Marigolds [(x, y, R, g)]: three wheels of notched petals, one over the other, and the crowded heart."""
    for k, (r, n) in enumerate(((1.0, 13), (.74, 11), (.48, 9))):
        def pet(c, p):
            for x, y, R, g in fl:
                for i in range(n): a = g + .23 * k + TAU * i / n; b = R * r; w = TAU / n * .50; c.drawPath(mo.via([(x, y), (x + b * .80 * math.cos(a - w), y + b * .80 * math.sin(a - w)), (x + b * .98 * math.cos(a - w * .55), y + b * .98 * math.sin(a - w * .55)), (x + b * .90 * math.cos(a), y + b * .90 * math.sin(a)), (x + b * .98 * math.cos(a + w * .55), y + b * .98 * math.sin(a + w * .55)), (x + b * .80 * math.cos(a + w), y + b * .80 * math.sin(a + w))], True), p)
        m = F.mascara(pet) * dentro; soma_(F, m, cores[k], alto * (.42, .34, .30)[k], .016, 'suave', .55, 1); s = F.mascara(lambda c, p: [c.drawPath(mo.fita([(x + R * r * .12 * math.cos(a), y + R * r * .12 * math.sin(a)), (x + R * r * .84 * math.cos(a), y + R * r * .84 * math.sin(a))], [R * .035, R * .030], (0, 0)), p) for x, y, R, g in fl for a in (g + .23 * k + TAU * (i + .5) / n for i in range(n))]) * m; F.z -= .0022 * s; F.c *= (1 - .45 * s)[..., None]
    soma_(F, F.mascara(lambda c, p: [mo.disco(c, p, x, y, R * .17) for x, y, R, g in fl]) * dentro, '#6d2a14', alto * .30, .008, 'redondo', .6, 1)


def folhinha(c, p, x, y, L, w, g):
    c.save(); c.translate(float(x), float(y)); c.rotate(math.degrees(g)); c.drawPath(mo.via(np.concatenate([mo.bez((0, 0), (w * .6, L * .25), (w * .55, L * .7), (0, L), 14), mo.bez((0, L), (-w * .55, L * .7), (-w * .6, L * .25), (0, 0), 14)]), True), p); c.restore()


def onca_perfil():
    """A jaguar of the wall's own tongue, walking to the right, one paw lifted: ~.95 long, its feet at y 0."""
    import figura as fg
    B = fg.Barro(); e, c = B.elip, B.cap; far = 'longe'
    # the far legs
    c((.150, .34, -.045), (.205, .20, -.045), .060, .042, .02, far); c((.205, .20, -.045), (.165, .055, -.045), .038, .030, .015, far); e((.205, .034, -.045), (.060, .034, .034), 0, .012, far); c((-.17, .30, -.045), (-.115, .19, -.045), .075, .047, .02, far); c((-.115, .19, -.045), (-.175, .060, -.045), .036, .029, .015, far); e((-.135, .034, -.045), (.062, .034, .034), 0, .012, far)
    for x0 in (.205, -.135): [c((x0 + .022 + .013 * k, .030, -.030 + .008 * k), (x0 + .056 + .007 * k, .020, -.028 + .008 * k), .013, .010, .003, far) for k in range(3)]
    # the trunk: the deep breast, the slack belly, the back's line
    e((-.02, .395, 0), (.300, .112, .078), .02, .03); e((.170, .400, .006), (.150, .140, .090), -.15, .05); e((-.255, .420, .002), (.125, .125, .080), .1, .05); c((-.27, .488, 0), (.17, .492, 0), .046, .052, .05); c((.205, .445, .014), (.330, .515, .024), .118, .096, .04)
    # the near legs
    e((.205, .360, .055), (.082, .118, .048), .35, .04); c((.225, .315, .062), (.315, .240, .068), .060, .044, .02); c((.315, .240, .068), (.392, .155, .070), .042, .032, .015); e((.424, .128, .072), (.060, .036, .036), -.55, .012); [c((.440 + .010 * k, .128 - .012 * k + .010, .085), (.470 + .004 * k, .104 - .010 * k + .008, .086), .0145, .010, .003) for k in range(3)]
    e((-.225, .330, .050), (.092, .135, .058), .25, .04); c((-.185, .265, .055), (-.285, .165, .055), .058, .036, .02); c((-.285, .165, .055), (-.245, .055, .055), .033, .031, .012); e((-.205, .036, .060), (.068, .036, .038), 0, .012); [c((-.180 + .013 * k, .034, .080 + .006 * k), (-.142 + .008 * k, .022, .082 + .006 * k), .0145, .010, .003) for k in range(3)]
    for x, y, d in ((.481, .098, -.8), (.484, .086, -.9), (.487, .074, -1.0), (-.131, .020, -.3), (-.124, .019, -.3), (-.117, .018, -.3)): c((x, y, .092), (x + .022 * math.cos(d), y + .022 * math.sin(d), .094), .0068, .0020, .002, 'garra')
    # the head: heavy, the jaw open
    e((.395, .555, .034), (.092, .084, .066), .1, .03); c((.420, .540, .040), (.505, .518, .040), .056, .044, .02); e((.375, .520, .070), (.060, .058, .036), 0, .03); c((.395, .490, .034), (.482, .452, .034), .042, .026, .015); e((.535, .545, .044), (.016, .017, .020), 0, .006, 'nariz'); c((.405, .605, .082), (.462, .588, .070), .013, .008, .010); e((.438, .572, .091), (.0150, .0115, .010), -.15, .001, 'olho')
    e((.340, .640, .050), (.034, .040, .022), .3, .012); B.tira((.344, .642, .078), (.020, .026, .016), .3, .006); e((.462, .4895, .046), (.055, .010, .034), .22, .003, 'boca'); c((.500, .492, .074), (.496, .455, .074), .0095, .0028, .002, 'dente'); c((.474, .458, .068), (.480, .490, .068), .0080, .0026, .002, 'dente'); [c((.486 - .013 * k, .496 - .002 * k, .078), (.485 - .013 * k, .481 - .002 * k, .078), .0050, .0025, .001, 'dente') for k in range(1, 5)]
    B.fio([(-.345, .480, 0), (-.430, .490, .01), (-.490, .560, .02), (-.480, .650, .03), (-.410, .690, .03), (-.360, .655, .035), (-.375, .612, .04)], [.036, .030, .028, .028, .027, .025, .018], .02, 'corpo', 1.)
    for k in range(6): B.fio([(.075 - .045 * k, .470, .066), (.060 - .045 * k, .400, .084), (.078 - .045 * k, .335, .074)], [.003, .0075, .003], .02, 'corpo')
    return B


def solido(F, g0, r, passo_, uv, tri, fundo, W=None):
    """A carved sheet as a leaf one can walk round: its skin before, the same behind (turned about its middle), and its four edges."""
    from grego_fora import pano_, longe
    V, N, U, T_i = pano_(F, r, passo_, uv, None, tri, meio=False); V = V - [F.w / 2, 0, fundo]; o = []
    for (V0, N0, U0, T0), g in (((V, N, U, T_i), 0), ((V, N, U, T_i), 1)): s = np.array([1, 1, 1.]) if not g else np.array([-1, 1, -1.]); o.append((V0 * s, N0 * s, U0, T0))
    z = g0 - fundo; w = F.w / 2; h = F.h; du, dv = uv[2] - uv[0], uv[3] - uv[1]; q = []
    for a, b, n in (((w, 0), (w, h), (1, 0, 0)), ((-w, h), (-w, 0), (-1, 0, 0)), ((w, h), (-w, h), (0, 1, 0)), ((-w, 0), (w, 0), (0, -1, 0))):
        A_, B_ = v3(*a, z), v3(*b, z); Q = np.array([A_, [*A_[:2], -z], [*B_[:2], -z], B_]); uq = np.array([[uv[0] + du * (np.clip(p_[0] / F.w + .5, .004, .996) + (0 if n[0] == 0 else -n[0] * (.004 + (.014 if p_[2] < 0 else 0)))), uv[1] + dv * (np.clip(p_[1] / h, .003, .997) + (0 if n[1] == 0 else -n[1] * (.002 + (.006 if p_[2] < 0 else 0))))] for p_ in Q]); t0 = np.array([[0, 1, 2], [0, 2, 3]]); c_ = np.cross(Q[1] - Q[0], Q[2] - Q[0]); t0 = t0 if c_ @ np.array(n, float) > 0 else t0[:, ::-1]; q.append((Q, np.tile(np.array(n, float), (4, 1)), uq, t0))
    return o, q


def costura(L):
    k = 0; T0 = []
    for q in L: T0.append(q[3] + k); k += len(q[0])
    return tuple(np.concatenate([q[i] for q in L]) for i in range(3)) + (np.concatenate(T0),)


PLG, PAL, PW, PH = 1.2, 2.6, 472, 1024       # (the door's leaf: its width, its height; the points of its picture, padded to 512)


@feito
def porta():
    import skia, figura as fg, grego_porta as gp
    from grego_fora import pano_, longe, mapas
    F = rv.Folha(PLG, PAL, 394, 2 if RASO else 3, em_x=False, W=PW, H=PH, seed=5, cor=CD, asp=.5); R = lambda *b: F.mascara(lambda c, p: mo.ret(c, p, *b)); OUR = '#d8a03c'; BRZ = '#a8703c'; disc = lambda P, r: F.mascara(lambda c, p: [mo.disco(c, p, x, y, r) for x, y in P])
    # five upright boards of cedar pegged together, the frame at 3 cm
    F.z += .030; tab = np.linspace(0, PLG, 6)
    for i, (a, b) in enumerate(zip(tab[:-1], tab[1:])): F.z += gp.tabua(F, R(a, 0, b, PAL), False, 7 + 3 * i, '#7a4526')
    [F.cava(R(x - .0019, 0, x + .0019, PAL), .004, 'reto') for x in tab[1:-1]]
    x0, x1 = .115, 1.085; CAMPO = (x0, .620, x1, 1.700); FRET = (x0, .235, x1, .545); CEU = (x0, 1.775, x1, 1.985); PENA = (x0, 2.060, x1, 2.500); chao = {}
    for nome, b, cor in (('campo', CAMPO, '#97291d'), ('fret', FRET, '#7c2118'), ('ceu', CEU, '#1f2f4a'), ('pena', PENA, '#8c241a')):  # (the sunk grounds: a rounded lip of ochre, the red 1.6 cm out of the leaf's middle)
        q = R(*b); d = F.dist(q, teto=.05); F.z = np.where(q > .5, .030 - np.interp(d, [0, .003, .010, .014], [0, -.003, .0, .0135]), F.z); F.pinta(q * (d < .0095), OC, .95, .5); chao[nome] = (d > .011).astype(F32); F.pinta(chao[nome], cor, 1, .62)
    # the jaguar among the flowers
    cx, cy, eg = .585, .800, .870; C_c = chao['campo']; fl = [(.200, 1.575, .070, .1), (.355, 1.610, .052, .5), (.520, 1.560, .066, .9), (.700, 1.612, .050, .2), (.850, 1.560, .062, .7), (.995, 1.590, .056, .3), (.185, .930, .050, .4), (1.010, .775, .060, .8), (.600, .905, .046, .6), (1.012, 1.330, .046, .2), (.190, .710, .038, .2), (.300, 1.400, .058, .3), (.455, 1.462, .066, .7), (.625, 1.408, .056, .1), (.770, 1.478, .062, .5), (.180, 1.300, .044, .9)]
    talos = [[(.330, 1.10), (.318, 1.25), (.300, 1.400)], [(.440, 1.10), (.470, 1.30), (.455, 1.462)], [(.610, 1.10), (.612, 1.25), (.625, 1.408)], [(.755, 1.10), (.785, 1.30), (.770, 1.478)], [(.170, 1.12), (.160, 1.22), (.180, 1.300)], [(.150, .64), (.140, .80), (.185, .930)], [(1.040, .64), (1.050, .70), (1.010, .775)], [(.600, .64), (.640, .76), (.600, .905)], [(1.066, 1.68), (1.070, 1.45), (1.012, 1.330)], [(.13, 1.68), (.30, 1.665), (.52, 1.675), (.74, 1.665), (.90, 1.675), (1.07, 1.66)], *[[(x, 1.668), (x + .012, 1.64), (x, y)] for x, y, r, g in fl[:6]]]
    soma_(F, F.mascara(lambda c, p: [c.drawPath(mo.fita(f.suave([(*q, 0) for q in L], 40)[:, :2], [.0075, .0065, .0055], (0, 0)), p) for L in talos]) * C_c, '#2f6a3c', .006, .007)
    fo = [(.312, 1.30, .070, .032, .9), (.316, 1.27, .066, .030, -1.0), (.470, 1.36, .074, .034, 1.0), (.468, 1.32, .074, .034, -1.0), (.614, 1.31, .066, .030, 1.0), (.614, 1.28, .066, .030, -1.0), (.786, 1.37, .074, .034, 1.0), (.784, 1.33, .070, .034, -1.0), (.140, .74, .062, .030, .9), (.152, .82, .058, .028, -1.1), (.615, .74, .066, .030, -1.0), (.632, .80, .060, .028, 1.0), (1.045, .69, .05, .026, 1.1), (1.068, 1.50, .064, .030, 1.9), (1.062, 1.42, .058, .028, 1.3), (.275, 1.668, .062, .028, 2.7), (.435, 1.672, .066, .030, 3.3), (.612, 1.672, .064, .028, 2.8), (.778, 1.668, .062, .028, 3.4), (.925, 1.672, .062, .028, 2.9), (.120, 1.60, .058, .028, 3.0), (.40, .635, .07, .030, .5), (.44, .635, .06, .028, -.6), (.82, .635, .07, .030, -.5), (.79, .635, .06, .028, .5), (.27, .635, .05, .026, .2)]
    fm = F.mascara(lambda c, p: [folhinha(c, p, *q) for q in fo]) * C_c; soma_(F, fm, '#3f8a4c', .0085, .010, 'suave', .55); ne = F.mascara(lambda c, p: [c.drawPath(mo.fita([(x, y), (x - L * .85 * math.sin(g), y + L * .85 * math.cos(g))], [.0022, .001], (0, 0)), p) for x, y, L, w, g in fo]) * fm; F.z -= .002 * ne; F.c *= (1 - .45 * ne)[..., None]; cempoal(F, fl, C_c, .022)
    Pj = gp.redondo(onca_perfil(), F.px * eg); tons = {'corpo': ('#d08a2a', 1, .5, 0), 'longe': ('#9c5f1e', 1, .55, 0), 'nariz': ('#b5574a', 1, .4, 0), 'boca': ('#a92a1f', 1, .4, 0), 'dente': ('#f2e8d0', 1, .3, 0), 'garra': ('#f2e8d0', 1, .3, 0), 'olho': ('#f2e8d0', 1, .2, 0)}; cena = fg.Cena(F); antes = cena.cheio.copy(); cena.por(Pj, cx, cy - .045, eg, .046, .007, tons, ref=np.percentile(Pj.h[Pj.m], 99.5)); co = cena.cheio.astype(F32) * C_c; F.pinta(F.mascara(lambda c, p: c.drawCircle(cx + .4395 * eg, cy - .045 + .5715 * eg, .0062, p)), PR, 1, .15)
    # (what the brush says of her: the pale belly, the flowers of her coat, the bands of the tail, the ear)
    g_ = lambda x, y: (cx + x * eg, cy - .045 + y * eg); pal = nd.gaussian_filter(F.mascara(lambda c, p: [mo.oval(c, p, *g_(-.03, .285), .20, .040, .03), mo.oval(c, p, *g_(.300, .400), .035, .070, .4), mo.oval(c, p, *g_(.490, .520), .040, .022, 0), mo.oval(c, p, *g_(.445, .455), .055, .020, .3), mo.oval(c, p, *g_(.340, .165), .02, .05, .6)]), .012 * F.px) * co; F.pinta(pal, '#e6cf9e', .8)
    rs = np.random.default_rng(3); cor_ = Pj.tags.get('corpo', Pj.m); pontos = []; miudo = F.dist(co * (F.c[..., 0] > .2), teto=.1)
    def cabe(x, y): i, j = int(F.ny - y * F.py), int(x * F.px); return 0 <= i < F.ny and 0 <= j < F.nx and miudo[i, j] > .006
    for x, y in rs.random((9000, 2)) * [1.02, .70] + [-.50, .0]:
        r = .0315 * (.78 + .44 * rs.random()) if (-.34 < x < .24 and y > .30) else .0125 if x > .31 and y > .44 else .0150; X_i, Y_i = g_(x, y)
        if (x > .44 and y > .44) or not cabe(X_i, Y_i) or any(math.hypot(X_i - a, Y_i - b) < 1.05 * (r + q) for a, b, q in pontos): continue
        pontos.append((X_i, Y_i, r))
    def ros(c, p):
        for i, (x, y, r) in enumerate(pontos):
            if r < .02: mo.oval(c, p, x, y, r * .72, r * .52, i * 1.7); continue
            n = 3 + i % 3
            for k in range(n): a0 = i * 1.3 + TAU * k / n; q = .60 + .28 * ((i * 7 + k * 5) % 9) / 8; c.drawPath(mo.fita([(x + r * .78 * math.cos(a), y + r * .66 * math.sin(a)) for a in np.linspace(a0, a0 + TAU / n * q, 9)], [r * .24, r * (.34 + .16 * ((i + k) % 3) / 2), r * .22], (1, 1)), p)
            if i % 3: mo.disco(c, p, x + r * .1, y, r * .14)
    F.pinta(F.mascara(lambda c, p: [mo.disco(c, p, x, y, r * .55) for x, y, r in pontos if r > .02]) * co, '#9c5215', .6); mr = F.mascara(ros) * co; F.pinta(mr, '#1c1210', .95, .45); F.z -= .0012 * mr; F.pinta(F.mascara(lambda c, p: [c.drawPath(mo.fita([g_(a, b), g_(a2, b2)], [.010, .010], (0, 0)), p) for a, b, a2, b2 in ((-.455, .535, -.505, .515), (-.462, .59, -.52, .585), (-.455, .635, -.50, .665), (-.425, .660, -.435, .72))]) * co, '#1c1210', .9); F.pinta(F.mascara(lambda c, p: mo.oval(c, p, *g_(.345, .642), .015, .021, .3)), '#a8503f', .9); F.pinta(F.mascara(lambda c, p: [c.drawPath(mo.fita([g_(.415, .560), g_(.438, .582), g_(.462, .566)], [.002, .0036, .002], (1, 1)), p), c.drawPath(mo.fita([g_(.420, .556), g_(.385, .520), g_(.375, .480)], [.0045, .006, .002], (1, 1)), p), c.drawPath(mo.fita([g_(.535, .505), g_(.480, .505), g_(.425, .492)], [.004, .004, .002], (1, 1)), p)]) * co, '#1c1210', .9)
    # below, the stepped fret; above, the discs and the stars' eyes
    n = 4; m = F.mascara(lambda c, p: (c.translate(FRET[0] + .016, 0), mo.greca(c, p, FRET[2] - FRET[0] - .032, FRET[1] + .020, FRET[3] - .020, n))) * chao['fret']; soma_(F, m, OC, .0190, .006, 'chanfro', .5, 1); d = F.dist(m, teto=.05); ri = passo(.0115, .0125, d) * passo(.0165, .0155, d); F.z -= .0035 * ri; F.pinta(ri, '#7c2118', .9, .6); F.pinta(passo(.0165, .0175, d), TQ, .9, .5)
    L = (CEU[2] - CEU[0]) / 5; yc = (CEU[1] + CEU[3]) / 2; ds = [(CEU[0] + L * (i + .5), yc) for i in range(5)]; a_ = [q for i, q in enumerate(ds) if i % 2 == 0]; b_ = [q for i, q in enumerate(ds) if i % 2]
    soma_(F, disc(a_, .076), TQ, .015, .012, 'redondo', .45, 1); F.cava(disc(a_, .050), .006, 'redondo', .006); F.pinta(disc(a_, .050), VM, 1, .5); soma_(F, disc(a_, .026), OC, .011, .012, 'redondo', .45, 1); soma_(F, F.mascara(lambda c, p: [mo.disco(c, p, x + .063 * math.cos(a), y + .063 * math.sin(a), .0052) for x, y in a_ for a in np.arange(12) * TAU / 12]), RB, .004, .004, 'redondo', .5, 1)
    def olho_(k):
        def d(c, p):
            for x, y in b_:
                if k == 0:
                    for i in range(8): a = TAU * (i + .5) / 8; c.drawPath(mo.via([(x + .050 * math.cos(a - .30), y + .050 * math.sin(a - .30)), (x + .088 * math.cos(a), y + .088 * math.sin(a)), (x + .050 * math.cos(a + .30), y + .050 * math.sin(a + .30))], True), p)
                if k == 1: mo.disco(c, p, x, y, .055)
                if k == 2: c.save(); c.clipRect(skia.Rect.MakeLTRB(x - .1, y, x + .1, y + .1)); mo.disco(c, p, x, y, .055); c.restore()
                if k == 3: mo.disco(c, p, x, y - .006, .021)
        return F.mascara(d) * chao['ceu']
    for k, (c_, al, la) in enumerate(((RB, .008, .010), (RB, .006, .020), ('#b23a26', .006, .008), (PR, .004, .010))): soma_(F, olho_(k), c_, al, la, 'redondo', .5, 1)
    # the fringe: two rows of long feathers carved over each other, hung from a cord of twisted red
    for fila, (n_, y, Lp, w, cs) in enumerate(((9, 2.455, .375, .112, (PL, TQ, PL)), (10, 2.470, .235, .104, ('#c8472e', OC, '#c8472e')), (12, 2.480, .115, .085, (RB, TQ, RB)))):
        xs = [PENA[0] + (i + .5) * (PENA[2] - PENA[0]) / n_ for i in range(n_)]
        for meia in (0, 1):
            ii = [i for i in range(n_) if i % 2 == meia]; q = [F.mascara(lambda c, p: [pluma2(c, p, xs[i], y, Lp, w, 0, k) for i in ii]) * chao['pena'] for k in (0, 1, 2)]; ba = .0165 + .0042 * fila + .0018 * meia; F.poe(q[0], .0075, 'redondo', .030, 'sobre', ba); F.pinta(q[0], cs[meia], 1, .6); F.pinta(q[2], (OC, RB, '#7c2118')[fila], .95, .55); F.z += .0032 * nd.gaussian_filter(q[1], 1); F.pinta(q[1], '#e8d9b0', .7)
            yy, xx = np.mgrid[0:F.ny, 0:F.nx].astype(F32); xm = (xx + .5) / F.px; ym = (F.ny - .5 - yy) / F.py; dx = np.abs(np.mod(xm - PENA[0], (PENA[2] - PENA[0]) / n_) - (PENA[2] - PENA[0]) / n_ / 2); b = np.sin((ym * 1.0 + dx * .9) * 400); F.z += .0007 * b * (q[0] > .5); F.c *= (1 - .10 * np.clip(b, 0, 1) * (q[0] > .5))[..., None]
    tc = R(PENA[0], 2.455, PENA[2], 2.490) * chao['pena']; soma_(F, tc, '#c9973a', .031, .0165, 'redondo', .5, 1, base=0); fi = F.mascara(lambda c, p: [c.drawPath(mo.fita([(x, 2.452), (x + .022, 2.493)], [.0030] * 2, (0, 0)), p) for x in np.arange(PENA[0] - .03, PENA[2], .022)]) * tc; F.z -= .004 * fi; F.c *= (1 - .5 * fi)[..., None]; F.z = np.minimum(F.z, .068)
    # the lower rail: a rod of bronze with its bells; the handle, a ring in a disc; the pegs' heads
    br = lambda m, a, l, j='redondo', cor=BRZ: soma_(F, m, cor, a, l, j, .36, 1, 1); br(R(.070, .172, 1.130, .190), .011, .009); sx = np.linspace(.115, 1.085, 11); br(F.mascara(lambda c, p: [c.drawPath(mo.via(np.concatenate([[(x - .0075, .178), (x + .0075, .178)], mo.bez((x + .010, .140), (x + .040, .128), (x + .036, .052), (x, .050), 18), mo.bez((x, .050), (x - .036, .052), (x - .040, .128), (x - .010, .140), 18)]), True), p) for x in sx]), .026, .028, 'redondo', '#cf9450'); br(F.mascara(lambda c, p: [mo.ret(c, p, x - .013, .132, x + .013, .138) for x in sx]), .003, .003, 'redondo', '#cf9450'); fe = F.mascara(lambda c, p: [(mo.ret(c, p, x - .0030, .050, x + .0030, .084), mo.disco(c, p, x, .087, .0060)) for x in sx]); F.z -= .012 * fe; F.c *= (1 - .8 * fe)[..., None]
    pg = [(x, y) for y in (.585, 1.737, 2.022) for x in np.linspace(.115, 1.085, 6)] + [(x, y) for x in (.057, 1.143) for y in (.12, .39, .66, .93, 1.55, 1.82, 2.09, 2.36, 2.545)]; br(disc(pg, .0135), .009, .0135, 'redondo', '#b57c40')
    X, Y = 1.128, 1.130; pl_ = disc([(X - .004, Y)], .058); F.z = np.where(pl_ > .5, np.maximum(F.z, .034), F.z); br(pl_, .006, .008, 'chanfro'); an = F.mascara(lambda c, p: c.drawCircle(X - .004, Y - .052, .048, rv.traco(.0165))); F.poe(an, .018, 'redondo', .008, 'sobre', .062); F.pinta(an, '#c08a48', 1, .28, 1); br(disc([(X - .004, Y + .002)], .020), .030, .018, 'redondo', '#c08a48'); F.z = np.clip(F.z, .012, .099)
    # time: the paint thinned to the cedar where hands, cloth and years have rubbed it
    mt = F.m > .5; gr = rv.ruido(F.ny, F.nx, .035 * F.px, 81, 5, wx=False, wy=False); fi_ = rv.ruido(F.ny // 14, F.nx, .006 * F.px, 82, 3, wx=False, wy=False); fi_ = nd.zoom(fi_, (F.ny / fi_.shape[0], 1), order=1); usa = np.clip(passo(.9, 1.7, gr + .8 * fi_ + 1.3 * F.quinas(.006)), 0, 1) * ~mt; F.c *= np.where(mt, 1, .80)[..., None]; F.c += (rv.lin(rv.hexa('#6b3d22')) - F.c) * (usa * .72)[..., None]; F.z -= usa * .0005
    n2 = rv.ruido(F.ny, F.nx, .06 * F.px, 72, 4, wx=False, wy=False); n3 = rv.ruido(F.ny, F.nx, .004 * F.px, 73, 2, wx=False, wy=False); F.c *= (1 + .13 * n2 + .05 * n3)[..., None]; F.r = np.clip(F.r + .07 * n2, .06, 1); fu = F.fundos(.014); F.c *= (1 - .55 * fu)[..., None]; F.r = np.clip(F.r + fu * .25, .05, 1); qu = F.quinas(.005) * .45 * (n2 > -.5); F.c = F.c + (np.minimum(F.c * 1.5 + .02, 1) - F.c) * qu[..., None]
    mp = mapas(F, .008); uv = (.5 / 512, .5 / PH, (PW - .5) / 512, 1 - .5 / PH); perto_ = pano_(F, .008, .014, uv, None, 3000, meio=False); g = tuple(np.concatenate([np.asarray(I_), np.repeat(np.asarray(I_)[:, -1:], 512 - PW, 1)], 1) for I_ in mp); guarda('porta', dict(porta=dict(t=g)), {'folha-dentro': dict(lods=[perto_, longe(perto_, 520)], anc=None)})


LB, HB, AB = .4535, 1.90, .150     # (a leaf of the screen, its height, how far each turns)


def ave():
    """The bird of the crown, a quetzal of the carver's: breast to the right, the wing folded, the crest, the long tail let fall. ~.30 tall with it."""
    import figura as fg
    B = fg.Barro(); e, c = B.elip, B.cap
    e((0, 0, .012), (.056, .040, .030), .75, .012); e((.018, -.008, .022), (.036, .032, .024), .9, .010, 'peito'); c((.026, .034, .014), (.044, .062, .014), .026, .021, .012); e((.050, .072, .016), (.026, .023, .021), 0, .008); c((.068, .072, .018), (.090, .064, .018), .0105, .0030, .003, 'bico'); e((.056, .077, .034), (.0062, .0062, .005), 0, .001, 'olho')
    for k in range(5): a = 1.0 + .34 * k; c((.046 - .006 * k, .088, .016), (.046 - .006 * k + .034 * math.cos(a), .088 + .034 * math.sin(a), .016), .0075, .0042, .003)
    for k in range(6): q = v3(.022 - .010 * k, .012 - .009 * k, .036 - .001 * k); c(q, q + v3(-.052, -.040 - .003 * k, -.010), .0125, .0055, .0015, ('asa', 'asa2')[k % 2])
    e((.012, .012, .034), (.026, .022, .014), .8, .006, 'ombro'); [c((x, -.036, .012), (x + .004, -.062, .014), .0062, .0050, .002, 'bico') for x in (-.004, .018)]; [c((x + .004, -.062, .016), (x + .004 + d, -.066, .018), .0050, .0035, .002, 'bico') for x in (-.004, .018) for d in (-.012, .012)]
    for P_, w, tg in (([(-.030, -.026, .008), (-.075, -.066, .008), (-.098, -.135, .008), (-.092, -.225, .008), (-.108, -.300, .006)], [.013, .014, .012, .010, .003], 'cauda'), ([(-.026, -.032, .012), (-.055, -.074, .013), (-.070, -.130, .013), (-.066, -.200, .012), (-.076, -.262, .010)], [.012, .013, .011, .009, .003], 'cauda2')): L = f.suave(P_, 22); B.fio([tuple(q) for q in L], list(np.interp(np.linspace(0, 1, 22), np.linspace(0, 1, 5), w)), .002, tg)
    return B


def arvore(F, k, dentro, W):
    """One of the four trees that hold the sky: 0 the one that flowers, 1 the cacao, 2 the cactus with its fruit, 3 the maize — each rooted in the
    stepped hill with its cave, a quetzal on its crown. Wood and stems gilt, what grows on them painted."""
    import skia, figura as fg, grego_porta as gp
    m = lambda d: F.mascara(d) * dentro; cx = W / 2; OUR = '#d8a03c'; ou = lambda q, a, l, j='redondo': soma_(F, q, OUR, a, l, j, .32, 1, 1); tq = lambda q, a, l, c_=TQ: soma_(F, q, c_, a, l, 'redondo', .5, 1, 0); FO = ('#2f7a45', '#3b8f6a')[k % 2]
    # the hill of four steps, a fret on its flanks, its cave with the seed
    ou(m(lambda c, p: [mo.ret(c, p, cx - .168 + .034 * i, .085 + .043 * i, cx + .168 - .034 * i, .085 + .043 * (i + 1) + .001) for i in range(4)]), .010, .006, 'chanfro'); q = m(lambda c, p: [mo.ret(c, p, cx - .152 + .034 * i, .097 + .043 * i, cx + .152 - .034 * i, .117 + .043 * i) for i in range(4)]); F.z -= .003 * q; F.pinta(q, ('#17585c', '#8c241a')[k % 2], 1, .5, 0); ou(m(lambda c, p: [mo.disco(c, p, cx + x, .107 + .043 * i, .0055) for i in range(4) for x in np.arange(-.136 + .034 * i, .137 - .034 * i, .0227)]), .003, .004)
    tq(m(lambda c, p: (mo.disco(c, p, cx, .158, .044), mo.ret(c, p, cx - .044, .085, cx + .044, .158))), .006, .006, '#20120d'); ou(m(lambda c, p: (c.drawCircle(cx, .158, .044, rv.traco(.008)), mo.ret(c, p, cx - .048, .085, cx - .040, .158), mo.ret(c, p, cx + .040, .085, cx + .048, .158))), .005, .004); tq(m(lambda c, p: mo.disco(c, p, cx, .140, .020)), .007, .012, '#e4d6b4')
    ramo = lambda y, s, L, h: mo.bez((cx, y), (cx + s * L * .55, y - .005), (cx + s * L * 1.12, y + h * .35), (cx + s * L * .92, y + h), 40)
    def folhas(L, js, l, w, ab=.9): return [(*L[j], l, w, math.atan2(*(L[min(j + 1, len(L) - 1)] - L[j - 1])[::-1]) - PI / 2 + s * ab) for j in js for s in (1, -1)]
    def nerva(fo): F.z -= .002 * m(lambda c, p: [c.drawPath(mo.fita([(x, y), (x - l * .9 * math.sin(g), y + l * .9 * math.cos(g))], [.0024, .0012], (0, 0)), p) for x, y, l, w, g in fo])
    if k in (0, 1):
        tr = f.suave([(cx, .25, 0), (cx + .012, .55, 0), (cx - .010, .90, 0), (cx, 1.300, 0)], 60)[:, :2]; ga = [ramo(y, s, L, h) for y, L, h in ((.43, .150, .17), (.70, .155, .17), (.97, .130, .15)) for s in (1, -1)]
        fo = [q for L in ga for q in folhas(L, (13, 21, 29), .058, .028)] + [(cx + s * .008, y, .052, .026, -s * 1.0) for y in (.36, .62, .89, 1.14, 1.22) for s in (1, -1)]; q = m(lambda c, p: [folhinha(c, p, *q) for q in fo]); tq(q, .0075, .009, FO); nerva(fo); ou(m(lambda c, p: [c.drawPath(mo.fita(L, [.012, .010, .008], (0, 1)), p) for L in ga]), .008, .006); ou(m(lambda c, p: c.drawPath(mo.fita(tr, [.036, .022, .018, .014], (0, 0)), p)), .011, .013); an = m(lambda c, p: [c.drawPath(mo.fita([(cx - .02, y), (cx + .02, y + .012)], [.0030] * 2, (0, 0)), p) for y in np.arange(.28, 1.29, .034)]) * m(lambda c, p: c.drawPath(mo.fita(tr, [.036, .022, .018, .014], (0, 0)), p)); F.z -= .0025 * an
        pt = [L[-1] for L in ga]
        if k == 0:
            for r, n, co_ in ((.046, 11, '#e4d6b4'), (.033, 9, '#c2392a')): q = m(lambda c, p: [mo.roseta(c, p, *x, r, n, .3 * i, 1) for i, x in enumerate(pt)]); tq(q, .0055, .010, co_)
            ou(m(lambda c, p: [mo.disco(c, p, *x, .011) for x in pt]), .006, .008)
        else:
            va = [(x, y + .022, .025, .046, 0) for x, y in pt] + [(cx + s * .031, y, .019, .034, s * .35) for y in (.52, .79, 1.06) for s in (1, -1)]; q = m(lambda c, p: [mo.oval(c, p, *v) for v in va]); tq(q, .015, .020, '#a5552a'); ou(m(lambda c, p: [(c.save(), c.translate(v[0], v[1]), c.rotate(math.degrees(v[4])), c.drawPath(mo.fita([(d * v[2], -v[3] * .8), (d * v[2] * 1.45, 0), (d * v[2], v[3] * .8)], [.0024, .0040, .0024], (1, 1)), p), c.restore()) for v in va for d in (-.45, 0, .45)]), .0025, .003)
    if k == 2:
        def pad(x, y, a, L): return (x - math.sin(a) * L * .5, y + math.cos(a) * L * .5, L * .30, L * .52, a)
        top = lambda q, d=0: (q[0] - math.sin(q[4] + d) * q[3] * .93, q[1] + math.cos(q[4] + d) * q[3] * .93); P0 = pad(cx, .25, 0, .23); P1 = pad(*top(P0), 0, .22); A1 = pad(*top(P0, .75), .62, .150); A2 = pad(*top(P0, -.75), -.62, .150); P2 = pad(*top(P1), 0, .21); B1 = pad(*top(P1, .8), .62, .146); B2 = pad(*top(P1, -.8), -.62, .146); P3 = pad(*top(P2), 0, .19); C1 = pad(*top(P2, .8), .66, .140); C2 = pad(*top(P2, -.8), -.66, .140); P4 = pad(*top(P3), 0, .165); A3 = pad(*top(A1), .02, .108); A4 = pad(*top(A2), -.02, .108); B3_ = pad(*top(B1), .02, .104); B4 = pad(*top(B2), -.02, .104); pa = [A3, A4, B3_, B4, A1, A2, B1, B2, C1, C2, P0, P1, P2, P3, P4]
        fr = [(*top(q, d), .0165, .024, q[4] + d * .5) for q in (A3, A4, B3_, B4, C1, C2, P3) for d in (-.42, .42)]; tq(m(lambda c, p: [mo.oval(c, p, *q) for q in fr]), .013, .013, '#c2392a')
        for i, q in enumerate(pa): s_ = m(lambda c, p: mo.oval(c, p, *q)); F.poe(s_, .011, 'suave', .028, 'sobre', .0085 + .0012 * (i // 4)); F.pinta(s_, FO, 1, .5, 0); F.pinta(s_ * m(lambda c, p: mo.oval(c, p, q[0], q[1] - q[3] * .5, q[2], q[3] * .6, q[4])), '#1f5a3c', .5); o_ = m(lambda c, p: (c.save(), c.translate(q[0], q[1]), c.rotate(math.degrees(q[4])), c.drawOval(skia.Rect.MakeLTRB(-q[2] + .003, -q[3] + .003, q[2] - .003, q[3] - .003), rv.traco(.0062)), c.restore())); ou(o_, .003, .003)
        ou(m(lambda c, p: [mo.disco(c, p, x + a * w * math.cos(g) - b * h * math.sin(g), y + a * w * math.sin(g) + b * h * math.cos(g), .0046) for x, y, w, h, g in pa for a, b in ((-.45, .25), (.45, .25), (0, .6), (0, 0), (-.4, -.35), (.4, -.35))]), .004, .004); tr = np.array([(cx, 1.2), (cx, 1.30)])
    if k == 3:
        tr = np.array([(cx, .25), (cx, 1.300)]); fd = [(y, s, L) for y, s, L in ((.33, 1, .150), (.41, -1, .155), (.55, 1, .160), (.64, -1, .160), (.78, 1, .155), (.86, -1, .155), (1.00, 1, .140), (1.07, -1, .130), (1.17, 1, .105))]; cur = lambda y, s, L: mo.bez((cx, y), (cx + s * L * .45, y + .17), (cx + s * L * .98, y + .17), (cx + s * L * 1.03, y + .015), 34); q = m(lambda c, p: [c.drawPath(mo.fita(cur(*q), [.014, .028, .024, .016, .002], (0, 0)), p) for q in fd]); tq(q, .009, .012, FO); F.z -= .0024 * m(lambda c, p: [c.drawPath(mo.fita(cur(*q), [.0030] * 2, (0, 0)), p) for q in fd]); ou(m(lambda c, p: c.drawPath(mo.fita(tr, [.024, .013], (0, 0)), p)), .011, .010); ou(m(lambda c, p: [mo.oval(c, p, cx, y, .013, .006, 0) for y in np.arange(.33, 1.2, .105)]), .003, .005)
        es = [(cx - .044, .505, .24), (cx + .046, .640, -.24), (cx - .044, .755, .24), (cx + .045, .880, -.24), (cx - .040, 1.000, .24)]; r_ = lambda x, y, g, a, b: (x + a * math.cos(g) - b * math.sin(g), y + a * math.sin(g) + b * math.cos(g)); tq(m(lambda c, p: [folhinha(c, p, *r_(x, y, g, d * .014, -.080), .105, .034, g - d * .32) for x, y, g in es for d in (-1, 1)]), .007, .010, '#5f9a4a'); q = m(lambda c, p: [mo.oval(c, p, x, y, .027, .070, g) for x, y, g in es]); tq(q, .015, .020, '#c98a22'); gr = m(lambda c, p: [mo.disco(c, p, *r_(x, y, g, a * .0115, b * .0118), .0053) for x, y, g in es for a in (-2, -1, 0, 1, 2) for b in range(-5, 6) if (a * .0115 / .026) ** 2 + (b * .0118 / .066) ** 2 < 1]); F.z += .0045 * nd.gaussian_filter(gr, .6); F.pinta(gr, '#e6b648', .8, .4, 0)
    s = 1 if k % 2 == 0 else -1; B = ave(); BX, BY = cx - s * .008, 1.350 - (.032 if k == 2 else 0)
    if s < 0:
        import copy; B2_ = copy.deepcopy(B); B2_.p = [tuple([q[0], q[1] * [-1, 1, 1], (q[2] * [-1, 1, 1] if q[0] == 'cap' else q[2]), (-q[3] if q[0] == 'elip' else q[3]), *q[4:]]) for q in B.p]; B = B2_
    Pj = gp.redondo(B, F.px * 1.12); tons = dict(corpo=('#2f8f6f', 1, .42, 0), peito=('#c2392a', 1, .45, 0), bico=(OUR, 1, .3, 1), olho=('#120d0a', 1, .15, 0), asa=('#1f6a62', 1, .42, 0), asa2=(OUR, 1, .32, 1), ombro=('#49a89f', 1, .4, 0), cauda=('#2f8f6f', 1, .42, 0), cauda2=('#3fa08c', 1, .42, 0)); fg.Cena(F).por(Pj, BX, BY, 1.12, .0225, .004, tons, ref=np.percentile(Pj.h[Pj.m], 99.5))


@feito
def biombo():
    from grego_fora import longe, mapas
    TX = []; perto_ = []; longe_ = []
    for k in range(4):
        F = rv.Folha(LB, HB, 540, 2, em_x=False, W=256, H=1024, seed=40 + k, cor='#7a4526', asp=.5); W = LB; F.z += .013; b = (.032, .062, W - .032, HB - .032); q = F.mascara(lambda c, p: mo.ret(c, p, *b)); d = F.dist(q, teto=.05); F.z = np.where(q > .5, .013 - np.interp(d, [0, .004, .010], [0, 0, .0085]), F.z); de = (d > .0085).astype(F32); fr = 1 - (q > .5); F.pinta(fr, '#6a2418', 1, .45); F.pinta(q * (d < .0088) * (d > .0008), '#d8a03c', 1, .32, 1); cor = ('#8c241a', '#17585c', '#8c241a', '#17585c')[k]; F.pinta(de, cor, 1, .55); yy = ((F.ny - .5 - np.arange(F.ny)) / F.py)[:, None]; F.pinta(de * np.clip((yy - .9) / 1.0, 0, 1), ('#5d1510', '#0e3640')[k % 2], .6)
        rede = F.mascara(lambda c, p: [mo.disco(c, p, x + (.012 if j % 2 else 0), y, .0026) for j, y in enumerate(np.arange(.07, 1.57, .021)) for x in np.arange(.04, W - .03, .024)]) * de; F.z -= .0016 * rede; F.c *= (1 - .32 * rede)[..., None]
        # above, a band of sun discs under the feathers' fringe
        di = [(W * (i + .5) / 3, 1.640) for i in range(3)]; OUR = '#d8a03c'; ou = lambda m, a, l, j='redondo': soma_(F, m * de, OUR, a, l, j, .32, 1, 1); L = [(x, 1.700) for x in np.linspace(b[0] + .03, b[2] - .03, 9)]; xs = np.linspace(b[0] + .026, b[2] - .026, 9)
        for meia in (0, 1): m = F.mascara(lambda c, p: [pluma2(c, p, x, 1.856, .135, .052, 0, 0) for i, x in enumerate(xs) if i % 2 == meia]) * de; F.poe(m, .006, 'redondo', .016, 'sobre', .0065 + .003 * meia); F.pinta(m, (PL, TQ)[meia], 1, .55, 0); ou(F.mascara(lambda c, p: [pluma2(c, p, x, 1.856, .135, .052, 0, 2) for i, x in enumerate(xs) if i % 2 == meia]), .0015, .004); ou(F.mascara(lambda c, p: [pluma2(c, p, x, 1.856, .135, .052, 0, 1) for i, x in enumerate(xs) if i % 2 == meia]), .001, .002)
        ou(F.mascara(lambda c, p: mo.ret(c, p, 0, 1.690, W, 1.700)), .004, .004); ou(F.mascara(lambda c, p: mo.ret(c, p, 0, 1.578, W, 1.588)), .004, .004); ou(F.mascara(lambda c, p: [mo.disco(c, p, x, y, .038) for x, y in di]), .010, .014); F.cava(F.mascara(lambda c, p: [mo.disco(c, p, x, y, .020) for x, y in di]), .004, 'redondo', .004); F.pinta(F.mascara(lambda c, p: [mo.disco(c, p, x, y, .019) for x, y in di]), ('#17585c', '#a4342a')[k % 2], 1, .45, 0); arvore(F, k, de, W); F.pinta(F.mascara(lambda c, p: [mo.disco(c, p, x, y, .0075) for x in (.016, W - .016) for y in np.linspace(.09, HB - .06, 9)]), OUR, 1, .32, 1); F.z += .002 * F.mascara(lambda c, p: [mo.disco(c, p, x, y, .0075) for x in (.016, W - .016) for y in np.linspace(.09, HB - .06, 9)])
        F.z = np.clip(F.z, .002, .036); gr = rv.ruido(F.ny, F.nx, .05 * F.px, 90 + k, 5, wx=False, wy=False); usa = np.clip(passo(1.0, 1.8, gr + 1.4 * F.quinas(.006)), 0, 1) * (F.m < .5); F.c += (rv.lin(rv.hexa('#5f3a22')) - F.c) * (usa * .7)[..., None]; F.r = np.clip(F.r + .10 * gr * (F.m > .5), .2, 1); mao(F, 50 + k, .14); fu = F.fundos(.010); F.c *= (1 - .45 * fu)[..., None]; mp = mapas(F, .008); TX.append(mp); uv = ((k * 256 + .8) / 1024, .8 / 1024, (k * 256 + 255.2) / 1024, 1 - .8 / 1024); o, e_ = solido(F, .013, .008, .013, uv, 640, 0.0); s = 1 if k % 2 == 0 else -1; M = mat(rot_y(AB * s), ((k - 1.5) * LB * math.cos(AB), 0, 0)); gira = lambda q: (q[0] @ M[:3, :3].T + M[:3, 3], q[1] @ M[:3, :3].T, q[2], q[3]); perto_ += [gira(q) for q in o + e_]; longe_ += [gira(longe(q, 110)) for q in o] + [gira(q) for q in e_]
    perto_, longe_ = costura(perto_), costura(longe_); g = tuple(np.concatenate([np.asarray(q[i]) for q in TX], 1) for i in range(3)); V = perto_[0]; print('  biombo', len(perto_[3]), len(longe_[3]), V.min(0).round(3), V.max(0).round(3)); guarda('biombo', dict(biombo=dict(t=g)), {'biombo': dict(lods=[perto_, longe_], anc=None)})


if __name__ == '__main__' and 'esboco' in sys.argv:
    import ver as w; t0 = time.time(); c, k, r, P = onca_barro(.0075); print('%.0f s' % (time.time() - t0), len(c.V), len(k.V)); m = [f.Malha(q.V, q.tri()) for q in (c, k, *r.values())]
    z = f.junta(*m); print(z.V.min(0).round(3), z.V.max(0).round(3)); w.argila(A.em('esboco.png'), m, vistas=((0, 5, 1.1), (38, 8, 1.1), (90, 6, 1.1), (180, 14, 1.1)), perto=[((0, 1.22, .4), 1.25, 20, 2), ((0, 1.22, .4), 1.25, 75, 5), ((0, .2, .3), 1.6, 25, 20), ((0, 1.22, .4), 1.1, 0, -14)], lado=640, colunas=4); sys.exit()

PERTO = dict(onca=dict(vistas=((0, 6, 1.0), (38, 8, 1.0), (90, 6, 1.0), (180, 14, 1.0)), perto=[((0, 1.50, .4), 1.35, 24, 4), ((0, 1.50, .4), 1.25, 78, 6), ((0, .45, .4), 1.7, 25, 14), ((0, 1.50, .4), 1.6, -10, -12)], lado=640, colunas=4),
    fogos=dict(vistas=((0, 6, 1.0), (38, 10, 1.0), (90, 6, 1.0), (180, 14, 1.0)), perto=[((0, .70, .1), 1.2, 15, 6), ((0, 1.0, 0), 1.2, 30, 40), ((0, 1.12, .05), .75, 20, 5), ((0, .5, .05), 1.3, 40, 10)], lado=640, colunas=4),
    porta=dict(vistas=((0, 2, 1.0), (30, 5, 1.0), (-55, 5, 1.0)), perto=[((.60, 1.15, .03), 1.5, 0, 0), ((.85, 1.35, .03), .8, -20, 4), ((.60, 2.2, .03), 1.2, 15, -8), ((.6, .35, .03), 1.2, 20, 12)], lado=640, colunas=4),
    biombo=dict(vistas=((0, 4, 1.0), (28, 8, 1.0), (180, 6, 1.0)), perto=[((-.65, .95, 0), 1.7, 0, 0), ((.25, 1.2, 0), 1.3, 12, 2), ((.65, 1.0, 0), 1.7, 0, 0), ((-.3, 1.45, 0), .8, 20, 5), ((.9, 1.7, 0), 1.0, 60, 20)], lado=640, colunas=4),
    moveis=dict(vistas=((0, 10, 1.0), (38, 16, 1.0), (90, 8, 1.0), (180, 12, 1.0)), lado=560, colunas=4))
_ver = A.ver; A.ver = lambda s, **k: _ver(s, **{**PERTO.get(s, {}), **k})


A.relevo.update(onca=.8, fogos=.55, biombo=.55, moveis=.55)     # (the grain under a point's size: never seen, and it is a third of the file)
Q = dict(onca=dict(a=26, n=30, o=26), fogos=dict(a=40, n=44, o=40), biombo=dict(a=40, n=42, o=40), porta=dict(a=60, n=74, o=60), moveis=dict(a=40, n=44, o=40), idolo=dict(a=42, n=36, o=34))    # (each set's own: the beast is large and near, the door is small on the card)
def pacote(pasta=None):
    """This hand's own part of the people's pack: js/nobre-asteca-4.js, which the first file lists (`mais`). Weighed beside the drafts first; --grava writes it."""
    from pacote import Pacote, _uri, _nor8
    from PIL import Image
    # (mesa-grande, 6.0 × 1.30, is baked and stays out: a fifth of a megabyte for a second table; two of 4.0 set end to end at .75 of their length make it. «grande» packs it)
    P = Pacote('asteca'); pasta = pasta or (None if '--grava' in ARGS else A.rasc)
    for s in A.FEITO:
        if not os.path.exists(A.em(s + '.pkl')): print('sem', s); continue
        d = A.abre(s)
        for n, x in d['tex'].items(): c, r, o = A.leva(n, *x['t']); q = Q[n]; P.tex(n, c, r, o, heroi=n in A.herois, q=q, leve=True)['n'] = _uri(Image.fromarray(_nor8(r)), 'webp', q['n'])     # (clay and carving, no pebbles: the relief in WebP, half the JPEG's weight at the same error)
        for n, x in d['modelos'].items():
            if n != 'mesa-grande' or 'grande' in ARGS: P.modelo(n, x.get('set', s), x['lods'], x.get('anc'))
    return P.grava(sufixo='-4', pasta=pasta)


A.pacote = pacote
if __name__ == '__main__': A.main()
