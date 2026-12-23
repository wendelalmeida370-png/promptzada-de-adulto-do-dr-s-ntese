# egipcio_b: the statues, the fires and the furniture of the Egyptian halls — «a noite de estrelas sobre o papiro» (planos/vitrine.md
# §9): the jackal lying on its shrine-chest, the bronze lotus of the fires, the papyrus lamp, the fan of plumes, the seats of the
# court, the council's table on its lions, the stone grille of the high windows, and the leaf of the inner doors.
#   VENV/bin/python arte/nobre/povos/egipcio_b.py chacal [fogos moveis leque grade porta] [ver]   sculpts, bakes, paints (kept in NOBRE_RASCUNHO)
#   VENV/bin/python arte/nobre/povos/egipcio_b.py pacote [--grava]     weighs it beside the draft; --grava writes js/nobre-egipcio-4.js
# What is painted or shallow is a drawing read at the painter's table by the place on the piece (Desenho), crisp at any distance; the
# clay and the mouldings are true shapes. How the workshop goes: arte/nobre/LEIA.md.
import copy, math, os, pickle, sys, tempfile, time
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.dirname(AQUI)]
os.environ.setdefault('NOBRE_RASCUNHO', os.path.join(tempfile.gettempdir(), 'nobre-egipcio-b'))
import forma as f, tinta as t, motivos as mo, relevo as rv
import grego as gr                                      # (the mould: assado, guarda, volta, outra — the workshop's own habits)
from cores import EGIPCIO as COR
from scipy import ndimage as nd
from forma import Peca, TAU, le_img, mat, rot_x, rot_y, rot_z, v3, u, tira, corta, passo
from grego import volta, outra, E
A = gr.Atelie('egipcio', herois=('chacal',)); assado, guarda, RASC = A.assado, A.guarda, A.rasc

FEITO = {}
def feito(fn): FEITO[fn.__name__] = fn; return fn
I4 = np.eye(4); ES = f.ESPELHO; PI = math.pi
T_ = lambda p, r, k=0.0, **q: u(f.Tubo(p, r, **q), k)
C_ = lambda a, b, ra, rb, k=0.0: u(f.RoundCone(v3(*a), v3(*b), ra, rb), k)
RASO = '--raso' in sys.argv                             # (a quick bake to look at: a quarter of the points)


# ------------------------------ the jackal ------------------------------
def _cabeca():
    """The jackal's head in its own frame: the middle of the brain at the origin, the muzzle to +Z, the ears up. Long, dry, narrow; the ears
    great leaves turned a little forward and out. → (prims of the head, prims of the ears, the eyes [(centre, radius)])."""
    H = [E((0, 0, 0), (.062, .058, .082), 0), E((0, -.022, .055), (.052, .046, .070), .03)]
    H += [C_((0, -.012, .080), (0, -.036, .235), .036, .0215, .030), C_((0, -.050, .060), (0, -.057, .205), .026, .0145, .022)]   # (the long upper jaw, the lower one)
    H += [C_((0, .012, .078), (0, -.014, .232), .019, .0125, .020), E((0, -.018, .250), (.0145, .0120, .0130), .008)]              # (the bridge of the nose; the nose)
    for s in (1, -1):
        H += [E((.036 * s, .022, .058), (.026, .020, .030), .016), C_((.043 * s, -.020, .070), (.022 * s, -.036, .195), .022, .0135, .022)]     # (the brow, the cheek running into the lip)
        H += [E((.050 * s, -.030, .022), (.024, .034, .044), .022), T_([(.046 * s, -.004, .078), (.057 * s, -.006, .042), (.060 * s, -.012, .004)], [.007, .010, .009], .014)]   # (the jaw's muscle, the cheekbone)
        H += [E((.0125 * s, -.036, .228), (.0135, .0150, .0230), .010)]
        H += [tira(f.Ellipsoid(v3(.0450 * s, .0050, .0900), (.0150, .0105, .0270), rot_y(.45 * s)), .012)]                         # (the eye's hollow)
    ol = []
    for s in (1, -1):
        c = v3(.0345 * s, .0040, .0790); r = .0190; ol.append((c, r)); H.append(u(f.Sphere(c, r), .0015))
        d0 = f.nrm(v3(.70 * s, .20, .78)); lx = f.nrm(np.cross([0, 1, 0], d0)) * s; ly = np.cross(d0, lx * s)
        no = lambda a, b, e=0.0: c + f.nrm(d0 * math.sqrt(max(1e-3, 1 - a * a - b * b)) + lx * a + ly * b) * (r + e)            # (a: outward to the ear, b: up)
        H += [T_([no(-.97, -.24), no(-.50, .30), no(.05, .50), no(.55, .36), no(.97, .0)], [.0018, .0030, .0034, .0032, .0022], .0012, n=30), T_([no(-.97, -.26), no(-.40, -.42), no(.20, -.44), no(.70, -.26), no(.97, -.02)], [.0016, .0024, .0026, .0024, .0018], .0012, n=30)]
        H += [T_([(.020 * s, .0245, .1040), (.0400 * s, .0305, .0830), (.0580 * s, .0235, .0480)], [.0030, .0052, .0035], .012, n=24)]     # (the brow's dry edge)
    H0 = [q for q in H if q.op == 'u']
    for s in (1, -1):
        L = f.na_pele(H0, [(x * s, y, z) for x, y, z in ((.002, -.0400, .262), (.014, -.0475, .246), (.022, -.0480, .215), (.029, -.0465, .175), (.038, -.0420, .135), (.048, -.0380, .100))]); H.append(tira(f.Tubo(L, [.0016, .0030, .0030, .0030, .0028, .0012]), .0016))   # (the closed mouth, faintly rising)
        H += [tira(f.Tubo([(.0065 * s, -.0165, .2665), (.0120 * s, -.0165, .2625), (.0155 * s, -.0125, .2550)], [.0032, .0036, .0014]), .002)]          # (the nostril)
        for k in range(3): H.append(tira(f.Tubo(f.na_pele(H0, [(.018 * s, -.030 - .0055 * k, .236 - .004 * k), (.026 * s, -.029 - .006 * k, .212 - .004 * k), (.031 * s, -.027 - .006 * k, .186 - .004 * k)]), [.0004, .0015, .0004]), .002))
    H.append(tira(f.Tubo([(0, -.024, .2670), (0, -.0400, .2620)], .0014), .0015))
    O = []
    for s in (1, -1):  # (an ear: a tall leaf, its hollow open to the front and a little out, a rim round it)
        R = rot_z(-.13 * s) @ rot_y(.42 * s) @ rot_x(-.05); b = v3(.040 * s, .034, -.022); at = lambda q: tuple(b + R @ np.asarray(q, float))
        P = [T_([at((0, -.030, 0)), at((0, .035, -.004)), at((0, .095, -.004)), at((0, .160, .000)), at((0, .214, .004))], [.034, .0455, .0415, .0250, .0030], 90, achata=(tuple(R @ v3(0, 0, 1)), .52))]
        P += [tira(f.Tubo([at((0, .002, .0215)), at((0, .050, .0205)), at((0, .100, .0180)), at((0, .160, .0115)), at((0, .196, .0070))], [.014, .0325, .0300, .0150, .0020], 90, achata=(tuple(R @ v3(0, 0, 1)), .55)), .004)]
        P += [T_([at((.004 * s, .004, .006)), at((-.004 * s, .060, .0030)), at((0, .130, .0022))], [.0045, .0036, .001], .006, n=40)]
        O.append(P)
    return H, O, ol


CAB = mat(rot_x(.10), (0, .742, .455), 1.12)            # (the head's place on the neck)
COLAR = [(0, .520, .306), (0, .600, .372)]              # (the neck's axis where the collar lies)


PESC = [T_([(0, .390, .215), (0, .500, .300), (0, .620, .382), (0, .705, .428)], [.128, .096, .078, .072], .06, n=90), T_([(0, .250, .345), (0, .400, .362), (0, .520, .378)], [.070, .070, .050], .05, n=60)]   # (the neck, the breast before it)


def chacal_barro(h=.0032):
    """The whole beast, its belly line at y 0, 1.5 long: at rest and awake. → [(clay, {…})], the masks on it."""
    P = [E((0, .285, .165), (.128, .190, .235), 0, rot_x(-.18)), E((0, .268, -.080), (.108, .165, .240), .08, rot_x(-.06)), E((0, .268, -.330), (.114, .140, .205), .07, rot_x(.10)), E((0, .145, .250), (.092, .115, .150), .05)]
    P += [T_([(0, .440, .190), (0, .418, .020), (0, .402, -.180), (0, .372, -.380), (0, .290, -.540)], [.052, .040, .038, .042, .040], .05)]              # (the back's ridge)
    P += PESC   # (the neck, the breast before it)
    for s in (1, -1):
        # the fold of the hind leg: a great flat thigh, the knee forward, the shank back under it, the long foot along the ground
        P += [E((.118 * s, .215, -.330), (.058, .185, .215), .035, rot_x(.22)), E((.142 * s, .150, -.170), (.044, .100, .088), .035)]
        P += [T_([(.150 * s, .105, -.150), (.158 * s, .072, -.300), (.160 * s, .062, -.470), (.156 * s, .070, -.545)], [.046, .040, .030, .026], .022), T_([(.158 * s, .046, -.560), (.172 * s, .031, -.420), (.176 * s, .029, -.260)], [.027, .024, .026], .012)]
        P += [E((.178 * s, .031, -.205), (.034, .029, .060), .012)]
        # the shoulder blade, the upper arm folded back, the elbow; the long forearm, the wrist, the narrow paw
        P += [E((.098 * s, .345, .205), (.048, .150, .092), .030, rot_x(-.30)), T_([(.108 * s, .270, .330), (.128 * s, .180, .265), (.140 * s, .088, .165)], [.060, .054, .044], .028)]
        P += [T_([(.142 * s, .072, .160), (.136 * s, .062, .330), (.126 * s, .052, .500), (.120 * s, .046, .590)], [.044, .040, .029, .031], .016), E((.120 * s, .046, .610), (.033, .030, .042), .012), E((.120 * s, .037, .690), (.036, .031, .062), .014)]
        P += [T_([(.112 * s, .100, .235), (.108 * s, .082, .380), (.110 * s, .066, .520)], [.014, .013, .007], .016)]                              # (the tendon along the arm)
        P += [T_([(.075 * s, .470, .250), (.105 * s, .405, .245), (.118 * s, .300, .300)], [.010, .014, .010], .028)]                               # (the blade's ridge)
        for cx, cz, y, e, a in ((.120, .735, .030, 1.0, .0), (.178, -.170, .027, .88, .06)):
            for k in (-1.5, -.5, .5, 1.5):
                x = (cx + k * .0165 * e) * s; z = cz + (.012 if abs(k) < 1 else 0); P += [T_([(x, y + .016, z - .040), (x, y + .013, z - .004), (x, y - .006, z + .020)], [.0095 * e, .0115 * e, .0100 * e], .004), u(f.RoundCone(v3(x, y - .008, z + .024), v3(x, y - .022, z + .043), .0062, .0020), .002)]
            for k in (-1, 0, 1): x = (cx + k * .0165 * e) * s; P += [tira(f.Tubo([(x, y + .034, cz - .050), (x, y + .026, cz - .006), (x, y - .016, cz + .026)], .0020), .004)]
        for k in range(6): z = .115 - k * .048; P += [T_([(.070 * s, .425 - k * .008, z - .012), (.118 * s, .335 - k * .008, z + .004), (.112 * s, .225 + k * .006, z + .040)], [.001, .0042, .001], .040)]   # (the ribs under the skin)
        P += [tira(f.Tubo([(.150 * s, .330, -.200), (.178 * s, .235, -.170), (.160 * s, .150, -.085)], [.004, .010, .004]), .035), tira(f.Tubo([(.142 * s, .300, .125), (.165 * s, .200, .130), (.160 * s, .125, .110)], [.004, .009, .004]), .030)]
        P += [T_([(.050 * s, .372, -.440), (.085 * s, .360, -.360), (.110 * s, .325, -.280)], [.008, .013, .006], .04)]                             # (the hip's bone)
    P += [T_([(0, .300, -.530), (0, .262, -.625), (0, .160, -.690), (0, .030, -.722), (0, -.120, -.742), (0, -.330, -.748), (0, -.480, -.742), (0, -.560, -.735)], [.036, .034, .033, .034, .040, .047, .036, .010], .03)]   # (the tail, over the edge and down)
    H, O, ol = _cabeca(); corpo = f.barro(P, h, it=2, pad=.03)
    # (the head and the top of the neck in one clay, finer; cut off inside the collar)
    G = [copy.copy(q) for q in PESC] + [u(f.Movido(H, CAB), .050), corta(f.Plane(v3(0, .575, 0), v3(0, -1, 0), ((-.4, -.2, -.3), (.4, 1.2, 1.0))), .0)]; cab = f.barro(G, h * .5, it=2); ore = [f.barro(o, h * .5, it=2).move(CAB) for o in O]
    return corpo, cab, ore, ol, P


def _k(p, k): q = copy.copy(p); q.k = k; return q


# ------------------------------ what is drawn ------------------------------
OURO_, AZ, VD, VM, OC, GE, PR, TQ = COR['ouro'], COR['azul'], COR['verde'], COR['vermelho'], COR['ocre'], COR['gesso'], COR['preto'], COR['turquesa']


def papiro(c, p, x, y0, h, R, parte, g=0.0, w=.011, broto=False):
    """A papyrus: parte 0 the stem, 1 the pointed sheaths at its foot, 2 the head (an open umbel, or a closed bud), 3 its rays, 4 the calyx under it."""
    c.save(); c.translate(float(x), float(y0)); c.rotate(math.degrees(g))
    if parte == 0: c.drawPath(mo.fita(mo.bez((0, 0), (0, h * .3), (0, h * .7), (0, h), 12), [w * .5, w * .44, w * .36], (0, 0)), p)
    if parte == 1:
        for k, l in ((-1, .20), (1, .20), (0, .27)): c.drawPath(mo.fita([(k * w * .30, 0), (k * w * .55, h * l * .5), (k * w * .9, h * l)], [w * .62, w * .44, w * .04], (0, 0)), p)
    if broto:
        if parte == 2: c.drawPath(mo.fita(mo.bez((0, h * .98), (0, h + R * .3), (0, h + R * .8), (0, h + R * 1.35), 24), [w * .4, R * .27, R * .34, R * .22, R * .02], (0, 0)), p)
        if parte == 3: [c.drawPath(mo.fita(mo.bez((0, h), (k * R * .30, h + R * .35), (k * R * .24, h + R * .8), (0, h + R * 1.25), 14), [R * .014] * 2, (0, 0)), p) for k in (-1, 0, 1)]
    else:
        a = mo.bez((0, h * .985), (-R * .14, h + R * .30), (-R * .52, h + R * .52), (-R, h + R * .90), 20); b = mo.bez((-R, h + R * .90), (-R * .5, h + R * 1.12), (R * .5, h + R * 1.12), (R, h + R * .90), 20)
        if parte == 2: c.drawPath(mo.via(np.concatenate([a, b[1:], (a * [-1, 1])[::-1][1:]]), True), p)
        if parte == 3:
            for k in np.linspace(-1, 1, 11): c.drawPath(mo.fita(mo.bez((0, h + R * .05), (k * R * .14, h + R * .34), (k * R * .48, h + R * .56), (k * R * .93, h + R * (.90 + .15 * (1 - k * k))), 16), [R * .008, R * .016, R * .020], (0, 0)), p)
        if parte == 5: c.drawPath(mo.fita(b * [.985, 1] - [0, R * .045], [R * .045] * 2, (0, 0)), p)                                    # (the rim of the open head)
    if parte == 4: [c.drawPath(mo.fita([(k * R * .03, h * .985), (k * R * .13, h + R * .16), (k * R * .22, h + R * (.40 if k else .46))], [w * .5, R * .075, R * .006], (0, 0)), p) for k in ((-1, 0, 1) if not broto else (-.5, .5))]
    c.restore()


def estrela(c, p, x, y, R, g=0.0):
    """The five-armed star of the ceilings."""
    for k in range(5): a = g + PI / 2 + TAU * k / 5; c.drawPath(mo.fita([(x, y), (x + R * .55 * math.cos(a), y + R * .55 * math.sin(a)), (x + R * math.cos(a), y + R * math.sin(a))], [R * .14, R * .13, R * .10], (1, 1)), p)


def soma_(F, m, cor, alto, larg, jeito='redondo', asp=.6, k=.96, metal=None, base=None, modo='soma'): F.poe(m, alto, jeito, larg, modo, base); F.pinta(m, cor, k, asp, metal); return F
def dour(F, m, alto, larg, jeito='redondo'): return soma_(F, m, OURO_, alto, larg, jeito, .30, 1, 1)


def moita(F, plantas, dentro=1.0, w=.011, ouro=True, e=1.0):
    """A thicket [(x, y0, h, R, broto, lean)] in low relief: green stems, red-brown sheaths, heads of green and cream under a gilt rim."""
    def m(k): return F.mascara(lambda c, p: [papiro(c, p, x, y, h, R, k, g, w, b) for x, y, h, R, b, g in plantas if not (k == 5 and b)]) * dentro
    soma_(F, m(0), VD, .0042 * e, w * .5); soma_(F, m(1), '#8a5a2a', .0028 * e, .004); soma_(F, m(2), '#5f9a5c', .0060 * e, .012, 'suave'); q = m(3); F.pinta(q, GE, .75); F.z += q * .0008 * e; soma_(F, m(4), '#2f6a4a', .0030 * e, .005)
    if ouro: dour(F, m(5), .0022 * e, .003)


def cercadura(F, x0, y0, x1, y1, w, n=(0, 0), alto=.0022, cores=(AZ, VM, VD, OC)):
    """The border of coloured blocks inside a frame: each block between two cream joints, a gilt line on both sides."""
    f0 = F.mascara(lambda c, p: mo.ret(c, p, x0, y0, x1, y1)); f1 = F.mascara(lambda c, p: mo.ret(c, p, x0 + w, y0 + w, x1 - w, y1 - w)); faixa = np.clip(f0 - f1, 0, 1); F.pinta(faixa, GE, .95, .7); nx, ny = n[0] or max(4, int(round((x1 - x0) / (w * 1.7)))), n[1] or max(3, int(round((y1 - y0 - 2 * w) / (w * 1.7)))); j = w * .10
    def bl(k):
        def d(c, p):
            i = 0; L = (x1 - x0) / nx; Lv = (y1 - y0 - 2 * w) / ny
            for q in range(nx):
                if q % len(cores) == k: mo.ret(c, p, x0 + q * L + j, y0 + w * .18, x0 + (q + 1) * L - j, y0 + w * .82); mo.ret(c, p, x1 - (q + 1) * L + j, y1 - w * .82, x1 - q * L - j, y1 - w * .18)
            for q in range(ny):
                if (q + 1) % len(cores) == k: mo.ret(c, p, x1 - w * .82, y0 + w + q * Lv + j, x1 - w * .18, y0 + w + (q + 1) * Lv - j); mo.ret(c, p, x0 + w * .18, y1 - w - (q + 1) * Lv + j, x0 + w * .82, y1 - w - q * Lv - j)
        return d
    for k, cor in enumerate(cores): soma_(F, F.mascara(bl(k)), cor, alto, .0025, 'chanfro', .58)
    li = F.mascara(lambda c, p: [c.drawRect(rv.skia.Rect.MakeLTRB(x0 + q, y0 + q, x1 - q, y1 - q), rv.traco(w * .13, 'square', 'miter')) for q in (w * .03, w * .97)]); dour(F, li, alto * 1.1, w * .06); return f1


def mao(F, seed=1, k=.18, passo_=.05):
    """The painter's hand over a drawing: the tone uneven, the paint thin here and there, dark in the hollows, pale on the edges."""
    n = rv.ruido(F.ny, F.nx, passo_ * F.px, seed, 4, wx=False, wy=False); g = rv.ruido(F.ny, F.nx, .004 * F.px, seed + 3, 2, wx=False, wy=False); F.c *= (1 + k * n + .05 * g)[..., None]; F.r = np.clip(F.r + .06 * n + .03 * g, .06, 1); fu = F.fundos(.008); F.c *= (1 - .5 * fu)[..., None]
    qu = F.quinas(.003) * .30 * (n > -.2); F.c += (np.minimum(F.c * 1.5, 1) - F.c) * qu[..., None]; return F


def lida(F, x, y):
    """The drawing read at (x, y) metres → a painter's layer (colour, roughness, metal, height)."""
    q = lambda I: nd.map_coordinates(I, [((F.h - y) * F.py - .5).ravel(), (x * F.px - .5).ravel()], order=1, mode='nearest').reshape(x.shape).astype(np.float32); x, y = np.asarray(x, np.float32), np.asarray(y, np.float32)
    return np.stack([q(F.c[..., k]) for k in range(3)], -1), q(F.r), (q(F.m.astype(np.float32)) > .5).astype(np.float32), q(F.z)


# ------------------------------ the jackal on its chest: painted ------------------------------
AW, AD, AH, AZ0 = .80, 1.595, .745, .0525                # (the chest's block and height, and how far forward it stands: the tail hangs behind it)
BICHO = mat(np.eye(3), (0, AH - .002, -.045), 1.06)


def gola(V):
    """Along the neck in the jackal's own frame: 0 where the collar begins (the shoulders) to 1 (under the jaw); how far inside it a point is (metres)."""
    a, b = (np.asarray(q, float) for q in COLAR); L = np.linalg.norm(b - a); d = (b - a) / L; s = (V - a) @ d; r = np.linalg.norm(V - a - s[..., None] * d, axis=-1); return s / L, np.where(r < .17, np.minimum(s, L - s), -1)


def _arca():
    """The shrine-chest: a plinth, a body leaning in, a gilt torus, the hollow cornice and its lid."""
    pr = [('p', .036, 0), ('p', .036, .068), ('p', .030, .074), ('p', .006, .076), ('p', 0, .556), ('r', 0, .592, .55, 5), ('p', -.002, .594), ('p', .002, .640), ('c', .050, .704, .55, 5), ('p', .050, .740), ('p', .045, AH)]
    a, l = volta(AW, AD, pr, faces=(0, 1), h=.0040, passo_=.006); w, d = AW + .090, AD + .090; tp = f.placa(w, d, 60, 110).r(rot_x(-PI / 2)).t(0, AH, 0); tl = f.placa(w, d, 2, 2).r(rot_x(-PI / 2)).t(0, AH, 0); tl.uv = tl.uv + [9, 0]
    return a, l, tp, f.fecha_normais(f.Malha(tl.V, tl.tri(), uv=tl.uv), 35)


def _chacal(tam):
    h = .0050 if RASO else .0030; c, k, o, ol, P = chacal_barro(h); m = []
    for q in (c, k):
        s, d = gola(q.V); fio = lambda x, x0, w: np.exp(-((x - x0) / w) ** 2); on = passo(-.001, .003, d); rel = .0055 + .0022 * (np.abs(np.sin(s * PI * 5)) ** .4 - .5) + .0025 * (fio(s, .03, .03) + fio(s, .97, .03)); m.append(q.desloca(on * rel).marca(gola=on, orelha=0))
    dentro = [f.barro([copy.copy(p) for p in ob], .004, it=1) for ob in ()]  # (nothing: the ears' insides are told by their normals)
    bicho = f.junta(*m, *[q.marca(gola=0, orelha=1) for q in o]).move(BICHO); pa, pl, ta, tl = _arca(); em = [mat(rot_y(g), (0, 0, AZ0)) for g in (0, PI)]
    lv = f.leve_de(bicho, 11200, .0052, angulo=64, peso=lambda V: np.where((V[:, 1] > AH + .70) & (V[:, 2] > .36), .13, np.where((V[:, 1] < AH + .10) & (V[:, 2] > .4), .5, 1.0)))
    p = [Peca('chacal', bicho, lv, id=1, gaiola=.016, modelo='e'), Peca('arca', pa, pl, em, id=2, gaiola=.012, peso=1.25, modelo='e'), Peca('tampo', ta, tl, em[:1], id=3, gaiola=.012, peso=.45, modelo='e')]; dens = f.empacota(p, tam, 6); print('  densidade %.0f pontos/m, %d tri' % (dens, sum(len(q.leve.tri()) for q in p)))
    return p, f.grava(p, tam, ('gola', 'orelha'), ao_longe=.5, ao_perto=.035), dens, ol


def face_arca(w, seed, frente=False):
    """One face of the chest, w wide and AH tall: cedar, a border of blocks, the thicket of papyrus under the stars."""
    F = rv.Folha(w, AH, 760, 1, em_x=False, seed=seed, cor='#4a2316', asp=.42); y0, y1 = .100, .540; q = .030; P1 = cercadura(F, q, y0, w - q, y1, .036); F.pinta(P1, AZ, 1, .62); F.pinta(P1, '#33405e', .28); yy = ((F.ny - .5 - np.arange(F.ny)) / F.py)[:, None]; F.pinta(P1 * np.clip((yy - .28) / .3, 0, 1), '#0f1d44', .7)
    x0, x1 = q + .036, w - q - .036; ch = y0 + .036; L = x1 - x0
    # the water at the foot, the stems rising from it, the stars over them
    ag = F.mascara(lambda c, p: mo.ret(c, p, x0, ch, x1, ch + .040)); F.pinta(ag, TQ, .95, .45); li = F.mascara(lambda c, p: [c.drawPath(mo.fita([(x, ch + .007 + .011 * k + .0032 * math.sin(x * 260 + k)) for x in np.linspace(x0, x1, int(L * 260))], [.0015] * 2), p) for k in range(3)]); soma_(F, li, GE, .0012, .002)
    rs = np.random.default_rng(seed); st = []
    for j, y in enumerate((ch + .335, ch + .295, ch + .255)): n = int(L / .062); st += [(x0 + (i + .5 * (j % 2) + .25) * L / n, y, .0135) for i in range(n) if .012 < (i + .5 * (j % 2) + .25) * L / n < L - .012]
    if frente:  # (the front: a great sun held up by two leaning papyri)
        cx = w / 2; pl = [(cx - .235, ch + .03, .20, .062, False, .08), (cx + .235, ch + .03, .20, .062, False, -.08), (cx - .285, ch + .03, .11, .045, True, .16), (cx + .285, ch + .03, .11, .045, True, -.16), (cx - .165, ch + .03, .105, .045, True, .02), (cx + .165, ch + .03, .105, .045, True, -.02), (cx - .095, ch + .03, .075, .055, False, .10), (cx + .095, ch + .03, .075, .055, False, -.10), (cx, ch + .03, .060, .062, False, 0)]
        st = [q_ for q_ in st if math.hypot(q_[0] - cx, q_[1] - ch - .240) > .125]
    else:
        n = int(round(L / .098)); pl = [(x0 + (i + .5) * L / n, ch + .03, (.205 if i % 2 == 0 else .125) + .006 * rs.standard_normal(), .060 if i % 2 == 0 else .046, i % 2 == 1, .02 * rs.standard_normal()) for i in range(n)]
    dour(F, F.mascara(lambda c, p: [estrela(c, p, x, y, r, .1 * math.sin(x * 40)) for x, y, r in st if not any(abs(x - q_[0]) < q_[3] + .012 and y < q_[1] + q_[2] + q_[3] + .02 for q_ in pl)]), .0022, .003); moita(F, pl, P1, .0125)
    if frente: cx, cy = w / 2, ch + .240; dour(F, F.mascara(lambda c, p: mo.disco(c, p, cx, cy, .088)), .010, .05, 'suave'); q2 = F.mascara(lambda c, p: mo.disco(c, p, cx, cy, .064)); soma_(F, q2, VM, .004, .045, 'suave', .40); dour(F, F.mascara(lambda c, p: c.drawCircle(cx, cy, .082, rv.traco(.005))), .002, .0025)
    # the torus wound with a ribbon, the cornice's feathers, its gilt lip
    to = F.faixa(.556, .5925); dour(F, to, 0, .002); F.pinta(F.mascara(lambda c, p: [c.drawPath(mo.via([(x, .556), (x + .012, .556), (x + .028, .593), (x + .016, .593)], True), p) for x in np.arange(-.02, w, .056)]) * to, AZ, 1, .5, 0)
    n = int(round(w / .040)); cv = F.faixa(.597, .7035); F.pinta(cv, GE, 1, .66)
    for k, cor in enumerate((AZ, VD, AZ, VM)): m = F.mascara(lambda c, p: [c.drawPath(mo.via(np.concatenate([[(x + .0035, .597), (x + w / n - .0035, .597)], mo.bez((x + w / n - .0035, .688), (x + w / n - .006, .701), (x + .006, .701), (x + .0035, .688), 10)]), True), p) for x in [i * w / n for i in range(k, n, 4)]]); soma_(F, m, cor, .0030, .006, 'suave', .60)
    F.pinta(F.faixa(.7035, AH + .01), PR, 1, .32); F.pinta(F.faixa(.7035, .709), OURO_, 1, .3, 1); F.pinta(F.faixa(0, .076), PR, 1, .30); dour(F, F.faixa(.066, .0755), 0, .002); return mao(F, seed)


@feito
def chacal(tam=2048):
    p, m, dens, ol = assado('chacal', lambda: _chacal(1024 if RASO else tam)); T = t.Tela(m, dens); P, N = T.P, T.NO; bi, ar, tp = T.id(1), T.id(2), T.id(3); Vb = (P - np.float32(BICHO[:3, 3])) / np.float32(1.06)
    # black resin over wood: the darkness deep and polished, a brown warmth where the hand has worn it
    n = t.ruido(P, .10, 1, 4); g = t.ruido(P, .006, 2, 2); T.poe((t.lin('#14110f') * (.8 + .5 * n[..., None]) * (1 + .15 * (g[..., None] - .5)), .27 + .16 * (n - .5) + .05 * (g - .5) + .22 * T.fundo, 0.0, (g - .5) * np.float32(.00010))); us = T.aresta * passo(.42, .72, t.ruido(P, .16, 5, 3)) * .55 * bi; T.cor = t.mist(T.cor, t.lin('#4a2c18') * (.7 + .6 * n[..., None]), us)
    # the chest, face by face
    lado = np.abs(N[..., 0]) > np.abs(N[..., 2]); dz = P[..., 2]
    for F, on, x in ((face_arca(AD + .1, 21), ar * lado, np.where(N[..., 0] > 0, (AD + .1) / 2 - dz, dz + (AD + .1) / 2)), (face_arca(AW + .1, 22, True), ar * ~lado, np.where(N[..., 2] > 0, P[..., 0], -P[..., 0]) + (AW + .1) / 2)): T.poe(lida(F, x, P[..., 1]), on)
    ex = np.minimum((AW + .09) / 2 - np.abs(P[..., 0]), (AD + .09) / 2 - np.abs(dz)); T.poe((t.lin(PR) * (.8 + .4 * n[..., None]), .34, 0.0, 0.0), tp)
    ou = tp * passo(.021, .0225, ex) * passo(.0335, .032, ex); s, dg = gola(Vb.astype(float)); s = s.astype(np.float32); go = T['gola'] * bi
    # the collar: rows of blue, green and red between gilt cords; the ears lined with gold, their rims; the gilt claws
    fila = np.floor(s * 5 + .5); an = np.arctan2(Vb[..., 0], Vb[..., 2] - .33); go_ouro = (np.abs(np.sin(s * PI * 5)) < .52) | (s < .09) | (s > .91); cor = np.select([(fila % 3 == 1)[..., None], (fila % 3 == 2)[..., None]], [t.lin(AZ), t.lin(TQ)], t.lin(VM)); gomo = np.abs(np.sin(an * 21 + fila * 1.57)); T.poe((cor * (.55 + .7 * gomo[..., None]), .30, 0.0, gomo * np.float32(.0011)), go)
    ore = T['orelha'] * bi; ie = mat(CAB[:3, :3].T / 1.12 ** 2, (0, 0, 0)); Vc = ((Vb - np.float32(CAB[:3, 3])) @ np.float32(CAB[:3, :3]) / np.float32(1.12 ** 2)); Nc = N @ np.float32(CAB[:3, :3] / 1.12); lx = np.sign(Vc[..., 0]); dentro = passo(.10, .30, Nc[..., 2] * .92 + Nc[..., 0] * lx * .38); hx = Vc[..., 0] * lx - .040 - .13 * (Vc[..., 1] - .034); ou = np.maximum(ou, ore * dentro * passo(-.003, .003, Vc[..., 1] - .030 - 34 * hx * hx))
    gar = np.zeros_like(s)
    for cx, cz, y0, e in ((.120, .735, .030, 1.0), (.178, -.170, .027, .88)): gar = np.maximum(gar, passo(cz + .0275 * e, cz + .0305 * e, Vb[..., 2] - .012 * (np.abs(np.abs(np.abs(Vb[..., 0]) - cx) / (.0165 * e)) < 1)) * (np.abs(np.abs(Vb[..., 0]) - cx) < .034) * (Vb[..., 1] < y0 + .004) * (np.abs(Vb[..., 2] - cz) < .08))
    ou = np.maximum(ou, gar * bi); T.suja('#0c0907', .5, .12, np.where(ou > .5, .2, bi)); T.gasta(.25, 1.25, mask=ar); T.poe(t.ouro(T, rug=.27, falha=.03), np.clip(np.maximum(ou, go * go_ouro), 0, 1))
    # the eyes: a gilt lid drawn long to the ear, calcite, the dark iris
    c, r = ol[0]; A = Vc.copy(); A[..., 0] = np.abs(A[..., 0]); q = np.linalg.norm(A - np.float32(c), axis=-1); d0 = f.nrm(v3(.70, .20, .78)); lx_ = f.nrm(np.cross([0, 1, 0], d0)); ly_ = np.cross(d0, lx_); e = (A - np.float32(c)); ea, eb = e @ np.float32(lx_) / r, e @ np.float32(ly_) / r; frente = (e @ np.float32(d0)) > 0; cab = bi * frente * (T['orelha'] < .5) * (np.linalg.norm(Vc, axis=-1) < .4)
    # (all four read in the eye's own plane: ea out toward the ear, eb up; an almond of calcite, its lid a gold wire, a line drawn on toward the ear)
    al = np.sqrt(np.clip(1 - (ea / .99) ** 2, 0, 1)); hi_, lo_ = .37 * al + .02 * ea, -.31 * al + .02 * ea; dd = np.minimum(hi_ - eb, eb - lo_); perto_ = cab * passo(1.45, 1.40, q / r); alvo = perto_ * passo(-.035, .015, dd); fosco = lambda cor, r_, m_: T.poe((t.lin(cor) * np.ones_like(P), r_, 0.0, 0.0), m_); fosco('#eadfc6', .16, alvo); di = np.hypot(ea + .06, eb - .05); fosco('#3b1a0a', .09, alvo * passo(.40, .36, di)); fosco('#050302', .07, alvo * passo(.21, .175, di)); fosco('#8a3320', .3, alvo * passo(-.80, -.90, ea) * .8)
    ps = np.clip((ea - .90) / 1.6, 0, 1); risco_ = cab * (q < r * 3.2) * passo(.86, .92, ea) * (A[..., 0] > .036) * (A[..., 2] < c[2] + .012) * passo(.100 * (1 - .75 * ps) + .03, .100 * (1 - .75 * ps) - .02, np.abs(eb - .02 + .13 * ps)) * passo(1.0, .97, ps); palp = perto_ * passo(-.20, -.165, dd) * passo(-.015, -.05, dd) * (np.abs(ea) < 1.06); T.poe(t.ouro(T, rug=.24, falha=.0), np.maximum(palp, risco_)); tex = T.fim(ao=.9)
    guarda('chacal', dict(chacal=dict(t=tex)), {'estatua': dict(lods=f.lods(p), anc=None)})


# ------------------------------ the leaf of the inner doors ------------------------------
PL, PA, PW, PH = 1.2, 2.6, 472, 1024                    # (the leaf in metres, and in points of its picture: 512 wide, padded)
CEDRO, BRZ, BRZ_C = '#6b3a20', '#7d5a34', '#b07a45'


def garca():
    """A heron leaving the reeds, turned to the right: 0.62 m from its trailing toes to its raised wing."""
    import figura as fg
    B = fg.Barro(); B.hastes = []; fio, cap, elip = B.fio, B.cap, B.elip; ombro = np.array([.030, .055])
    def ala(raiz, z, n, a0, a1, L, tag, w=.0165, curva=.10, k=.0006, fino=.45):  # (a row of quills fanned from the wing's bone, overlapping: the last over the first)
        for q in range(n):
            u_ = q / (n - 1); a = a0 + (a1 - a0) * u_; r = raiz(u_); l = L(u_); d = np.array([math.cos(a), math.sin(a)]); o = np.array([-d[1], d[0]]); P = [r + d * l * v + o * curva * l * v * v for v in np.linspace(0, 1, 9)]; fio([(x, y, z + .0016 * q) for x, y in P], [w * .7, w * .98, w * 1.05, w * 1.04, w * .98, w * .78, w * .18], k, tag, fino); B.hastes.append((tag, P))
    # the far wing, lifted before the head; then the near one, lifted behind it
    raiz2 = lambda v: ombro + np.array([.02 + .12 * v, .02 + .19 * v]); ala(raiz2, -.030, 9, 2.35, 1.10, lambda v: .20 + .10 * v, 'remige-l', curva=.12); ala(raiz2, -.018, 7, 2.2, 1.15, lambda v: .115 + .045 * v, 'coberta-l', .0155); fio([(*raiz2(v), -.012) for v in np.linspace(0, 1, 6)], [.026, .022, .012], .010, 'corpo-l', .8)
    elip((-.030, .000, 0), (.112, .056, .048), .50, .03); elip((.030, .040, .004), (.060, .048, .045), .7, .03); [fio([(-.085, -.045, .006 + .002 * q), (-.135 - .010 * q, -.085 + .022 * q, .006), (-.185 - .008 * q, -.112 + .034 * q, 0)], [.018, .016, .004], .006, 'cauda', .5) for q in range(3)]
    fio(mo_c([(.065, .070, .010), (.125, .085, .012), (.150, .135, .012), (.120, .178, .012), (.135, .228, .012), (.180, .248, .012)]), [.036, .022, .0175, .0155, .0150, .0165], .012, 'corpo'); elip((.196, .252, .013), (.034, .0205, .020), .08, .012)
    cap((.215, .254, .013), (.340, .272, .012), .0115, .0028, .006, 'bico'); fio([(.190, .268, .016), (.140, .276, .018), (.085, .262, .016), (.050, .236, .012)], [.0055, .0062, .0048, .0014], .003, 'risca', .7); fio([(.182, .262, .020), (.138, .262, .020), (.098, .244, .018)], [.004, .004, .001], .003, 'risca', .7)
    elip((.204, .2575, .030), (.0062, .0058, .0042), 0, .0008, 'olho'); [fio([(.120 - .012 * q, .078 - .004 * q, .034), (.128 - .018 * q, .045 - .004 * q, .036), (.120 - .026 * q, .010 + .002 * q, .034)], [.0045, .0050, .0012], .003, 'corpo', .6) for q in range(3)]
    for q, (dx, dy) in enumerate(((0, 0), (.030, -.014))): fio([(-.070 + dx, -.040 + dy, .010 - .02 * q), (-.150 + dx, -.120 + dy, .010), (-.215 + dx, -.215 + dy, .008), (-.258 + dx, -.292 + dy, .006)], [.0190, .0085, .0068, .0062], .007, 'perna'); [cap((-.258 + dx, -.292 + dy, .006), (-.258 + dx + ex, -.292 + dy + ey, .003), .0052, .0018, .004, 'perna') for ex, ey in ((-.055, -.030), (-.036, -.050), (-.010, -.056))]
    raiz = lambda v: ombro + np.array([-.055 - .080 * v, .000 + .230 * v]); ala(raiz, .040, 12, 3.45, 1.85, lambda v: .175 + .120 * math.sin(v * 1.9), 'remige', .0165, -.10); ala(raiz, .058, 10, 3.35, 1.90, lambda v: .115 + .050 * v, 'coberta', .0158, -.08); ala(raiz, .074, 9, 3.2, 1.9, lambda v: .062 + .020 * v, 'ombro', .0145, -.05); fio([(.030, .045, .050)] + [(*raiz(v), .070) for v in np.linspace(0, 1, 7)], [.034, .030, .024, .018, .010], .012, 'corpo', .8)
    return B


def mo_c(P, n=8): return [tuple(q) for q in f.suave(P, n * len(P))]


def gata():
    """A cat seated, turned to the right, 0.50 m from its paws to its ears: her tail laid round her."""
    import figura as fg
    B = fg.Barro(); cap, elip = B.cap, B.elip; fio = lambda q, r_, k=.008, tag='corpo', ch=1.: B.fio(q, r_, k, tag, ch)
    cap((.052, .300, -.020), (.100, .150, -.020), .040, .024, .02); cap((.100, .150, -.020), (.108, .030, -.018), .023, .017, .015); elip((.126, .016, -.014), (.032, .0165, .020), 0, .012)
    fio(mo_c([(-.105, .100, 0), (-.090, .200, 0), (-.035, .290, 0), (.028, .350, .004)]), [.074, .078, .070, .054], .04); elip((.040, .270, .010), (.062, .090, .058), .15, .04); fio(mo_c([(.030, .330, .004), (.052, .390, .008), (.070, .430, .010)]), [.056, .045, .046], .03)
    elip((-.064, .106, .066), (.100, .092, .044), .38, .008); elip((-.006, .062, .072), (.050, .046, .034), .2, .018); fio([(-.020, .028, .052), (.040, .020, .056), (.078, .017, .054)], [.027, .021, .019], .015); elip((-.108, .030, .030), (.052, .030, .040), 0, .03)
    cap((.066, .280, .034), (.076, .150, .040), .046, .027, .025); cap((.076, .150, .040), (.074, .032, .040), .026, .0195, .015); elip((.094, .017, .042), (.036, .0175, .024), 0, .012); [B.tira((.112, .017 + .002, .062 - .0), (.020, .0018, .012), 0, .003) for _ in (0,)]
    elip((.086, .452, .012), (.062, .054, .052), .10, .02); elip((.140, .432, .014), (.034, .0235, .030), -.12, .016); elip((.120, .462, .030), (.024, .020, .016), .3, .014); elip((.171, .438, .014), (.0085, .0070, .0110), 0, .003, 'nariz')
    for dx, z, l in ((-.022, -.018, .075), (.0, .030, .080)): cap((.062 + dx, .486, z), (.050 + dx * 1.4, .486 + l, z), .0265, .0050, .012); B.tira((.060 + dx * 1.2, .512, z + .020), (.0085, .030, .014), .16, .006)
    B.tira((.128, .456, .052), (.0150, .0090, .012), .10, .006); elip((.126, .456, .043), (.0128, .0100, .0090), .10, .0010, 'olho'); fio([(.108, .459, .048), (.092, .461, .048), (.078, .465, .044)], [.0042, .0038, .0012], .002, 'traco', .6); fio([(.166, .425, .034), (.146, .418, .042), (.122, .424, .044)], [.0010, .0026, .0010], .002, 'traco', .5)
    fio(mo_c([(-.150, .036, .020), (-.190, .040, .030), (-.165, .016, .062), (-.080, .015, .082), (.000, .017, .080), (.034, .030, .076)]), [.026, .024, .022, .021, .020, .014], .008, 'cauda')
    B.anel((.048, .505, .050), .0135, .0030, .001, 'colar')
    return B


def naja():
    """The handle: a cobra that rears, .30 tall, its hood open to the eye."""
    import figura as fg
    B = fg.Barro(); P = mo_c([(-.030, .014, .010), (.022, .010, .016), (.040, .032, .020), (.004, .050, .024), (-.030, .068, .030), (-.020, .098, .036), (.000, .130, .046), (.000, .200, .056), (.000, .262, .066), (.000, .285, .076)], 7)
    B.fio(P, [.009, .0165, .0195, .0200, .0200, .0195, .0190, .0180, .0165, .0150], .006, 'corpo'); B.elip((0, .196, .048), (.055, .078, .018), 0, .012, 'corpo'); B.elip((0, .292, .086), (.0240, .0205, .0250), 0, .006, 'corpo'); B.elip((0, .276, .102), (.0165, .0120, .0140), 0, .006, 'corpo')
    [B.tira((sg * .0135, .298, .110), (.0070, .0050, .0060), 0, .002) for sg in (-1, 1)]; [B.elip((0, .128 + .0195 * q, .0675 + .0012 * q), (.0190 - .0007 * abs(q - 3), .0082, .0060), 0, .0008, 'escama') for q in range(7)]; [B.fio([(sg * (.030 + .004 * (q % 2)), .150 + .020 * q, .060), (sg * .047, .158 + .020 * q, .052)], [.0030, .0014], .001, 'escama') for q in range(5) for sg in (-1, 1)]; return B


@feito
def porta():
    import skia, figura as fg, grego_porta as gp
    from grego_fora import pano_, longe, mapas
    F = rv.Folha(PL, PA, 394, 3, em_x=False, W=PW, H=PH, seed=5, cor=CEDRO, asp=.46); R = lambda *b: F.mascara(lambda c, p: mo.ret(c, p, *b)); br = lambda m, a, l, j='redondo', cor=BRZ: soma_(F, m, cor, a, l, j, .38, 1, 1); disc = lambda P, r: F.mascara(lambda c, p: [mo.disco(c, p, x, y, r) for x, y in P])
    ALTO, BAIXO = (.150, 1.440, 1.050, 2.375), (.150, .235, 1.050, 1.010); FAIXAS = ((.045, .165), (1.080, 1.160), (1.290, 1.370), (2.445, 2.565))
    # six upright boards of cedar, their joints
    F.z += .030; tab = np.linspace(0, PL, 7); [F.__setattr__('z', F.z + gp.tabua(F, R(a, 0, b, PA), False, 7 + 3 * i, CEDRO)) for i, (a, b) in enumerate(zip(tab[:-1], tab[1:]))]; [F.cava(R(x - .0019, 0, x + .0019, PA), .004, 'reto') for x in tab[1:-1]]
    chao = {}
    for nome, b, cor in (('alto', ALTO, '#22386b'), ('baixo', BAIXO, GE)):  # (the sunk panels: a gilt fillet, a border of blocks, the painted ground 1.7 cm out of the leaf's middle)
        q = R(*b); d = F.dist(q, teto=.05); F.z = np.where(q > .5, .030 - np.interp(d, [0, .008, .012, .016], [0, .004, .010, .0135]), F.z); dour(F, q * (d < .012), 0, .002); w = .034; P1 = cercadura(F, b[0] + .012, b[1] + .012, b[2] - .012, b[3] - .012, w, alto=.0026); chao[nome] = P1; F.pinta(P1, cor, 1, .68)
    yy = ((F.ny - .5 - np.arange(F.ny)) / F.py)[:, None]; F.pinta(chao['alto'] * np.clip((yy - 1.75) / .6, 0, 1), '#0e1b40', .75); F.pinta(chao['baixo'], '#e2c88c', .55)
    # above: the stars, the reeds, the heron
    x0, x1 = ALTO[0] + .046, ALTO[2] - .046; ch = ALTO[1] + .046; eg = .95; Bg = garca(); Pg = fg.molda(Bg, F.px * eg); cx, cy = .625, 1.875; est = F.mascara(lambda c, p: [estrela(c, p, x0 + .065 + .108 * i + .054 * (j % 2), 2.285 - .085 * j, .0215, .1 * (i - 3)) for j in range(6) for i in range(8 - j % 2) if x0 + .03 < x0 + .065 + .108 * i + .054 * (j % 2) < x1 - .03]); dour(F, est * chao['alto'], .0040, .004)
    ag = R(x0, ch, x1, ch + .075); F.pinta(ag, TQ, .95, .45); soma_(F, F.mascara(lambda c, p: [c.drawPath(mo.fita([(x, ch + .014 + .020 * k + .0052 * math.sin(x * 130 + k)) for x in np.linspace(x0, x1, 120)], [.0030] * 2), p) for k in range(4)]) * ag, GE, .0020, .0035)
    pl = [(x0 + .050, ch + .05, .300, .088, False, .06), (x0 + .120, ch + .05, .170, .070, True, .02), (x0 + .195, ch + .05, .225, .080, False, -.02), (x0 + .285, ch + .05, .110, .062, True, .04), (x0 + .365, ch + .05, .150, .074, False, .02), (x0 + .455, ch + .05, .085, .060, True, -.03), (x0 + .540, ch + .05, .160, .078, False, -.05), (x0 + .625, ch + .05, .120, .062, True, -.02), (x0 + .700, ch + .05, .270, .086, False, -.02), (x0 + .765, ch + .05, .165, .066, True, -.03)]
    moita(F, pl, chao['alto'], .022, e=1.7)
    cores = {'corpo-l': ('#c9c3b2', 1, .5, 0), 'corpo': ('#efe8d6', 1, .45, 0), 'remige-l': ('#26384f', 1, .5, 0), 'remige': ('#2a4a78', 1, .5, 0), 'coberta-l': ('#5f8c90', 1, .5, 0), 'coberta': (TQ, 1, .5, 0), 'ombro': ('#dfe0cf', 1, .5, 0), 'cauda': ('#33506f', 1, .5, 0), 'bico': (OC, 1, .4, 0), 'risca': (PR, 1, .5, 0), 'perna': ('#b5562c', 1, .5, 0), 'olho': (PR, 1, .2, 0)}
    fg.Cena(F).por(Pg, cx, cy, eg, .038, .006, cores, ref=np.percentile(Pg.h[Pg.m], 99.5)); F.pinta(F.mascara(lambda c, p: c.drawCircle(cx + .204 * eg, cy + .2575 * eg, .0074, rv.traco(.0030))), OURO_, 1, .3, 1)
    # (the quills' shafts and their barbs, where a feather is not under another)
    def hastes(so): return F.mascara(lambda c, p: [c.drawPath(mo.fita([(cx + x * eg, cy + y * eg) for x, y in P[a_:8]], [.0026, .0012], (1, 1)), p) for tag, P in Bg.hastes for a_ in ({'remige': 5, 'remige-l': 5, 'coberta': 5, 'coberta-l': 5}.get(tag, 9),) if a_ < 8 and tag.endswith('-l') == so])
    for so in (True, False): h_ = hastes(so); F.pinta(h_, GE, .55 if so else .8, .5); F.z += .0012 * h_
    # below: the cat under the bending umbel
    x0, x1 = BAIXO[0] + .046, BAIXO[2] - .046; ch = BAIXO[1] + .046; so = R(x0, ch, x1, ch + .040); F.pinta(so, '#7a4a28', .95, .6); F.pinta(R(x0, ch + .036, x1, ch + .0415), PR, .9, .5); q = lambda k: F.mascara(lambda c, p: [papiro(c, p, *a) for a in ((x0 + .095, ch + .04, .30, .078, k, .10, .021, False), (x0 + .040, ch + .04, .17, .062, k, .04, .019, True), (x1 - .060, ch + .04, .16, .070, k, -.05, .020, False))]) * chao['baixo']
    C_h = mo.bez((x1 - .115, ch + .04), (x1 - .020, ch + .30), (x1 - .010, ch + .640), (x1 - .140, ch + .590), 40); soma_(F, F.mascara(lambda c, p: c.drawPath(mo.fita(C_h, [.013, .011, .008], (0, 0)), p)) * chao['baixo'], VD, .008, .010)   # (the tall stem that leans over her back)
    for k in range(6):
        if k == 3 or k in (0, 1, 2, 4, 5): m = F.mascara(lambda c, p: (papiro(c, p, C_h[-1][0] + .004, C_h[-1][1] + .004, .0, .118, k, PI - .14, .020, False)) if k not in (0, 1) else None) * chao['baixo'] + (q(k) if k != 5 else 0); m = np.clip(m, 0, 1); [None, lambda: 0][0]; cor, al, la = ((VD, .007, .010), ('#8a5a2a', .0046, .006), ('#5f9a5c', .010, .020), (GE, .0014, .002), ('#2f6a4a', .005, .008), (OURO_, .0036, .005))[k]; soma_(F, m, cor, al, la, 'suave' if k == 2 else 'redondo', .55 if k < 5 else .3, .96, 1 if k == 5 else None)
    e = 1.06; Pc = gp.redondo(gata(), F.px * e); cg = {'corpo': ('#b9813f', 1, .48, 0), 'cauda': ('#a86f33', 1, .48, 0), 'tigre': ('#4a2a16', 1, .5, 0), 'traco': (PR, 1, .4, 0), 'nariz': ('#5a2a20', 1, .4, 0), 'olho': ('#d8c13c', 1, .2, 0), 'colar': (OURO_, 1, .28, 1)}; gx, gy = .485, ch + .034; fg.Cena(F).por(Pc, gx, gy, e, .046, .006, cg, ref=np.percentile(Pc.h[Pc.m], 99.5)); F.pinta(F.mascara(lambda c, p: mo.oval(c, p, gx + .1275 * e, gy + .456 * e, .0046, .0088)), PR, 1, .2, 0)
    # (what the brush says of her: the stripes along the back and round the limbs, the pale muzzle and breast; a broad collar of gold and blue)
    g_ = lambda x, y: (gx + x * e, gy + y * e); corpo_ = (F.dist(R(x0, ch, x1, BAIXO[3]), teto=.6) > 0) * F.mascara(lambda c, p: c.drawPath(mo.via(np.array([g_(*q) for q in ((-.24, -.02), (-.24, .2), (-.10, .36), (.02, .60), (.10, .60), (.21, .47), (.17, .38), (.13, .2), (.18, .02), (.18, -.02))]), True), p)) * (F.z > .0225)
    es = f.suave([(-.170, .080, 0), (-.160, .190, 0), (-.100, .292, 0), (-.020, .372, 0), (.022, .420, 0)], 200)[:, :2]; nn = f.nrm(np.gradient(es, axis=0)) @ np.array([[0, -1.], [1, 0]]); li = lambda c, p: [c.drawPath(mo.fita([g_(*q) for q in mo.bez(es[k] - nn[k] * .012, es[k] + nn[k] * .022 + [0, -.006], es[k] + nn[k] * .048 + [0, -.016], es[k] + nn[k] * (.072 if j % 2 else .056) + [.002, -.032], 10)], [.0060, .0082, .0012], (0, 1)), p) for j, k in enumerate(range(26, 196, 14))]
    pr_ = lambda c, p: [c.drawPath(mo.fita([g_(*q) for q in P], w_, (1, 1)), p) for P, w_ in [([(.046 + .002 * j, y + .006), (.074, y - .002), (.110 - .003 * j, y + .006)], [.001, .0068, .001]) for j, y in enumerate((.082, .112, .142, .174, .206))] + [([(-.132 + .036 * j, .066 + .004 * j), (-.122 + .036 * j, .105 + .006 * j), (-.100 + .034 * j, .142 + .004 * j)], [.001, .0080, .001]) for j in range(4)] + [([(.044 + .014 * j, .502 - .003 * j), (.052 + .015 * j, .486 - .004 * j)], [.0045, .0012]) for j in range(4)] + [([(.112, .444), (.090, .436), (.074, .424)], [.001, .0045, .001])]]
    F.pinta(nd.gaussian_filter(F.mascara(lambda c, p: [mo.oval(c, p, *g_(.150, .426), .020, .011, 0), mo.oval(c, p, *g_(.100, .300), .012, .060, .1)]), 2) * corpo_, '#e2c08a', .75, .48, 0); F.pinta(F.mascara(li) * corpo_, '#4f2c14', .88, .5, 0); F.pinta(F.mascara(pr_) * corpo_, '#4f2c14', .85, .5, 0)
    ar_ = F.mascara(lambda c, p: c.drawPath(mo.fita([g_(*q) for q in mo.bez((-.004, .098), (-.012, .190), (-.092, .212), (-.146, .150), 26)], [.001, .0040, .001]), p)) * corpo_; F.cava(ar_, .0035, 'redondo', .003); F.pinta(ar_, '#4f2c14', .6)
    cl = lambda d_, w_: F.mascara(lambda c, p: c.drawPath(mo.fita([g_(x, y - d_) for x, y in mo.bez((-.024, .404), (.010, .362), (.062, .352), (.106, .392), 24)], [w_] * 3, (0, 0)), p)) * corpo_; q = cl(.0, .040); F.pinta(q, AZ, 1, .4, 0); F.z += .003 * q; [dour(F, cl(d_, .0085), .0030, .004) for d_ in (-.017, .0, .017)]
    tl = np.clip(F.mascara(lambda c, p: [c.drawPath(mo.fita([(gx + a * e, gy - .02), (gx + (a + .012) * e, gy + .036)], [.0095] * 2), p) for a in np.arange(-.165, .02, .034)]), 0, 1) * (F.dist(R(x0, ch, x1, ch + .062), teto=.1) > 0) * (F.z > .040); F.pinta(tl, '#4a2a16', .9)
    # the four bands of cast bronze, a running lotus chased between two cords, the rows of nails
    for i, (a, b) in enumerate(FAIXAS):
        q_ = R(.014, a, PL - .014, b); br(q_, .0070, .005, 'chanfro'); h = b - a; [dour(F, R(.014, y, PL - .014, y + .008), .0030, .004) for y in (a + .005, b - .013)]
        if h > .1: n = 15; L = (PL - .13) / n; m = F.mascara(lambda c, p: [papiro(c, p, .065 + (j + .5) * L, a + .020, h * .34, h * .30, k, 0, .010, j % 2 == 1) for j in range(n) for k in (0, 2)]); br(m, .0045, .006, 'suave', BRZ_C); br(F.mascara(lambda c, p: [papiro(c, p, .065 + (j + .5) * L, a + .020, h * .34, h * .30, 5, 0, .010) for j in range(0, n, 2)]), .0016, .003, 'redondo', OURO_)
        nl = [(x, (a + b) / 2) for x in ((.040, PL - .040) if h > .1 else np.linspace(.050, PL - .050, 14))]; br(disc(nl, .0165), .013, .0165, 'redondo', OURO_)
    [br(disc([(x, y) for x in (.075, PL - .075)], .0125), .010, .0125, 'redondo', BRZ_C) for y in (*np.linspace(.29, .955, 5), *np.linspace(1.50, 2.315, 6))]
    # the handle: the cobra by the free edge, on its plate
    X, Y = 1.092, 1.072; pl_ = F.mascara(lambda c, p: c.drawRoundRect(skia.Rect.MakeLTRB(X - .070, Y - .012, X + .070, Y + .318), .02, .02, p)); F.z = np.where(pl_ > .5, .040, F.z); br(pl_, .003, .006, 'chanfro', BRZ); Pn = gp.redondo(naja(), F.px); fg.Cena(F).por(Pn, X, Y - .002, 1, .048, .004, {'corpo': (BRZ_C, 1, .30, 1), 'escama': (OURO_, 1, .28, 1)}, ref=Pn.h[Pn.m].max()); F.pinta(disc([(X - .0135, Y + .296), (X + .0135, Y + .296)], .0040), VM, 1, .2, 0); F.z = np.minimum(F.z, .099)
    # time
    n2 = rv.ruido(F.ny, F.nx, .06 * F.px, 72, 4, wx=False, wy=False); F.c *= (1 + .13 * n2)[..., None]; F.r = np.clip(F.r + .07 * n2, .06, 1); fu = F.fundos(.014); F.c *= (1 - .58 * fu)[..., None]; F.r = np.clip(F.r + fu * .25, .05, 1); qu = F.quinas(.005) * .40; F.c = F.c + (np.minimum(F.c * 1.6, 1) - F.c) * qu[..., None]; F.pinta(np.clip(fu * 1.3 - .7, 0, .35) * F.m, '#4f6f5c', .45)
    mp = mapas(F, .008); uv = (.5 / 512, .5 / PH, (PW - .5) / 512, 1 - .5 / PH); perto_ = pano_(F, .008, .014, uv, None, 3000, meio=False); g = tuple(np.concatenate([np.asarray(I), np.repeat(np.asarray(I)[:, -1:], 512 - PW, 1)], 1) for I in mp); guarda('porta', dict(porta=dict(t=g)), {'folha-dentro': dict(lods=[perto_, longe(perto_, 520)], anc=None)})


# ------------------------------ the fires and the fan ------------------------------
def solto(m, ang=55): return f.fecha_normais(f.abre(f.Malha(m.V, m.tri()), ang), ang)          # (a light shape given its own picture's place)


def bainhas(an, y, y0, y1, n, alt, fase=0.0, larg=1.0):
    """Pointed sheaths standing round a foot, as every Egyptian stem has them: → (metres out, where a leaf is, its edge)."""
    q = np.clip((y - y0) / (y1 - y0), 0, 1); la = np.abs(((an / TAU * n + fase) % 1) - .5) * 2; w = larg * np.sqrt(np.clip(1 - q, 0, 1)) * (.86 + .14 * (1 - q)); d = w - la; k = (y > y0) & (y < y1) & (d > 0); return np.where(k, alt * (f.domo(np.maximum(d, 0), .30) + .22 * np.exp(-(la / .07) ** 2)), 0), k.astype(float), np.where(k, passo(.13, .07, d), 0)


def petala3(prof, a0, hw, fora, n, esp, cheia=.45, risca=0.0):
    """A petal lying on a bowl: prof the way it climbs [(r, y)], hw its half width (radians) at the fullest, fora metres off the bowl; a closed leaf esp thick."""
    nt, ns = n; C = f.reparte(f.suave(prof, 120), nt); q = np.linspace(0, 1, nt); s = np.linspace(-1, 1, ns); w = np.where(q < cheia, .62 + .38 * np.sin(q / cheia * PI / 2), np.maximum(np.cos((q - cheia) / (1 - cheia) * PI / 2), 1e-4) ** .72); S, Q = np.meshgrid(s, q); T = f.nrm(np.gradient(C, axis=0)); nn = np.stack([T[:, 1], -T[:, 0]], 1)
    d = fora + .012 * (1 - S ** 2) * (1 - .5 * Q) + (.0030 * np.exp(-(S / .06) ** 2) * (1 - Q) + risca * np.cos(S * 5 * PI) * (1 - Q) ** .5 * (np.abs(S) < .9) if risca else 0); r = C[:, :1] + nn[:, :1] * d; y = C[:, 1:] + nn[:, 1:] * d; A = a0 + S * w[:, None] * hw; m = f.grade(np.stack([r * np.sin(A), y + 0 * r, r * np.cos(A)], -1)); g = f.grosso(m, (nt, ns), esp); return g


def arco_(pts, n): return [('p', float(a), float(b)) for a, b in f.reparte(f.suave(np.array(pts, float), 120), n)]          # (a turned outline that flows)


def _fogos(tam):
    b, l, k_ = [], [], []; B = lambda *a, **q: b.append(Peca(*a, modelo='braseiro', **q)); L = lambda *a, **q: l.append(Peca(*a, modelo='lampadario', **q)); K = lambda *a, **q: k_.append(Peca(*a, modelo='leque', **q)); CO = f.contas(512, 256)
    # ---- the brazier: a stand of alabaster carved as the foot of a papyrus, five gilt cords, the lotus of bronze
    P, C = f.perfil(('p', .001, 0), ('p', .240, 0), ('r', .240, .050, .30, 3), ('p', .216, .054), ('p', .212, .070), *arco_([(.206, .074), (.140, .118), (.086, .200), (.056, .310), (.044, .415), (.050, .480), (.066, .5185)], 11), ('p', .056, .5215), h=.0020)
    def rp(U, V, an, y):
        d2, k2, e2 = bainhas(an, y, .072, .400, 8, .0085, .5, .96); d1, k1, e1 = bainhas(an, y, .072, .250, 8, .0110, 0, 1.12); d = np.where(k1 > 0, d1 + .0035, d2 + (1 - k2) * .0016 * np.abs(np.cos(an * 12)) * (y > .09)); return d, dict(ouro=np.where(k1 > 0, e1, e2 * (y > .1)), cor=k1, brasa=0 * d)
    B('pe', f.torno(P, 720, rp), f.torno_leve(C, 28), id=1, gaiola=.016)
    q_ = [('p', .054, .518)]
    for j in range(5): q_ += [('p', .056, .520 + .017 * j), ('r', .056, .5355 + .017 * j, .55, 3)]
    P, C = f.perfil(*q_, ('p', .050, .606), ('p', .050, .640), h=.0010); B('cordas', f.torno(P, 300, lambda U, V, an, y: (.0014 * np.sin(an * 40 + V * 700) * (y < .605), dict(ouro=1 + 0 * U, cor=0 * U, brasa=0 * U))), f.torno_leve(np.array([(.054, .518), (.0635, .528), (.0635, .594), (.050, .606), (.050, .640)]), 18, quina=70), id=2, gaiola=.010)
    B1 = [(.012, .622), (.070, .632), (.165, .676), (.240, .760), (.284, .870), (.302, .980), (.306, 1.020)]; D1 = f.reparte(f.suave(B1, 200), 160); R2 = np.array([(.306, 1.020), (.314, 1.030), (.315, 1.042), (.305, 1.050), (.284, 1.050), (.270, 1.040), (.264, 1.012), (.260, .985)]); PR = np.concatenate([D1, f.reparte(R2, 60)[1:], f.reparte(np.array([(.260, .985), (.004, .996)]), 130)[1:]])
    def rb(U, V, an, y):
        V = np.broadcast_to(V, an.shape); den = V > V.max() - .256; labio = (V < V.max() - .256) & (y > 1.021); return np.where(labio & (y < 1.049), .0022 * np.sin(an * 60), 0), dict(ouro=labio * (y > 1.0215) * 1.0, cor=0 * U, brasa=den * 1.0)
    al = f.torno(PR, 720, rb); V = al.V; k = al.A['brasa'] > .5; rs = np.random.default_rng(8); N = 300; c = np.stack([(q := np.sqrt(rs.random(N)) * .245) * np.cos(a := rs.random(N) * TAU), q * np.sin(a)], 1); rr = .013 + .012 * rs.random(N); hh = np.zeros(k.sum())
    for (cx, cz), r, g, q in zip(c, rr, rs.random(N) * TAU, rs.random(N)): x, z = V[k, 0] - cx, V[k, 2] - cz; a_ = np.maximum(np.abs(x * math.cos(g) + z * math.sin(g)) / 1.25, np.abs(-x * math.sin(g) + z * math.cos(g))); hh = np.maximum(hh, np.sqrt(np.clip(1 - (a_ / r) ** 2, 0, 1)) * r * .6 + (a_ < r) * .008 * q)
    V[k, 1] += hh * passo(.259, .240, np.hypot(V[k, 0], V[k, 2])); B('bacia', al, f.torno_leve(np.concatenate([np.array(B1)[1:], R2[[1, 2, 3, 4, 5, 7]], [(.0, 1.004)]]), 32, quina=60), id=3, gaiola=.020)
    sep = [(.085, .634), (.170, .676), (.246, .762), (.292, .870), (.312, .975), (.326, 1.040), (.338, 1.080)]; pet = [(.120, .652), (.246, .762), (.292, .870), (.312, .975), (.320, 1.030), (.330, 1.062)]
    def marca_(m, n, nome):  # (the gilt edge: near the leaf's rim and its rib)
        nt, ns = n; s = np.tile(np.concatenate([np.linspace(-1, 1, ns), np.linspace(1, -1, ns)]), nt); q = np.repeat(np.linspace(0, 1, nt), 2 * ns); fr = np.tile(np.r_[np.zeros(ns), np.ones(ns)], nt); return m.marca(ouro=0, cor=np.where(fr > 0, np.abs(s), 1), brasa=q)          # (the painter reads across and along)
    na, nl = (80, 61), (9, 5); B('sepala', marca_(petala3(sep, 0, .335, .004, na, .0075, .52, .0026), na, 's'), solto(petala3(sep, 0, .335, .004, nl, .0075, .52), 60), f.giros(8), id=4, gaiola=.014); B('petala', marca_(petala3(pet, 0, .34, .000, na, .006, .55, .0020), na, 'p'), solto(petala3(pet, 0, .34, .000, nl, .006, .55), 60), f.giros(8, TAU / 16), id=5, gaiola=.014, peso=.8)
    # ---- the lamp: a papyrus that grew indoors — its foot in the black earth, two buds beside it, the oil in its open head
    P, C = f.perfil(('p', .001, 0), ('p', .190, 0), ('r', .190, .034, .35, 3), ('p', .172, .037), *arco_([(.168, .037), (.110, .046), (.066, .068), (.046, .105)], 6), ('p', .040, .112), ('p', .026, .330), ('p', .0225, .800), ('p', .0185, 1.262), h=.0018)
    def rh(U, V, an, y):
        d1, k1, e1 = bainhas(an, y, .100, .300, 4, .0045, 0, 1.1); d2, k2, e2 = bainhas(an, y, .100, .420, 4, .0035, .5, .95); d = np.where(k1 > 0, d1 + .002, d2); d = d + np.where((y > .11), .0016 * np.abs(np.cos(an * 1.5)) ** 3, 0) + np.where(y < .105, .0008 * np.sin(U * 90 + 4 * np.sin(an * 3)), 0); an_ = sum(((np.abs(y - q) < .0135) for q in (.62, .92))); d = np.where(an_ > 0, .0022 + .0010 * np.cos((y - .62) * 700), d); return d, dict(ouro=np.maximum(e1, e2 * (1 - k1)) * (y > .1) + ((y > .0345) & (y < .0400) & (V < .2660)) + an_, cor=np.maximum(k1, k2), brasa=0 * d)
    L('haste', f.torno(P, 420, rh), f.torno_leve(C, 16), id=6, gaiola=.010)
    q_ = [('p', .0185, 1.250)]
    for j in range(5): q_ += [('p', .0205, 1.251 + .0115 * j), ('r', .0205, 1.2615 + .0115 * j, .55, 3)]
    P, C = f.perfil(*q_, ('p', .0190, 1.310), *arco_([(.021, 1.314), (.034, 1.365), (.056, 1.425), (.092, 1.485), (.150, 1.538)], 9), ('r', .150, 1.550, .5, 3), *arco_([(.140, 1.548), (.100, 1.528), (.060, 1.520)], 4), ('p', .001, 1.520), h=.0012)
    def ru(U, V, an, y):
        V = np.broadcast_to(V, an.shape); s0 = np.interp(1.310, P[:, 1][:len(P) // 2], np.arange(len(P) // 2)); fora = (np.arange(len(P)) < np.argmax(P[:, 0]) + 2)[None] & (y > 1.312); d1, k1, e1 = bainhas(an, y, 1.312, 1.470, 4, .0055, 0, 1.0); d2, k2, e2 = bainhas(an, y, 1.312, 1.410, 4, .0045, .5, .9); r_ = .0022 * np.abs(np.sin(an * 22)) ** .7 * passo(1.33, 1.42, y)
        d = np.where(k1 > 0, d1 + .002, np.where(k2 > 0, d2 + .001, r_)) * fora; an5 = (y < 1.3095); return d, dict(ouro=np.where(an5, 1, np.where(fora, np.maximum(e1, e2 * (1 - k1)), 0) + (y > 1.5385) * 1.0), cor=np.maximum(k1, k2) * fora, brasa=0 * d)
    L('umbela', f.torno(P, 520, ru), f.torno_leve(C, 24, quina=60), id=7, gaiola=.010)
    P, C = f.perfil(*arco_([(.030, 1.515), (.056, 1.529), (.080, 1.550), (.092, 1.572)], 5), ('r', .092, 1.584, .5, 3), ('p', .083, 1.582), ('p', .080, 1.566), ('p', .010, 1.566), ('p', .0085, 1.600), ('p', .001, 1.601), h=.0012); L('candeia', f.torno(P, 300).marca(ouro=0, cor=0, brasa=0), f.torno_leve(C, 20, quina=50), id=8, gaiola=.008)
    PB, CB = f.perfil(('p', .0085, -.012), ('r', .0085, .002, .5, 3), ('p', .010, .003), ('p', .0225, .045), ('p', .0265, .080), ('p', .0200, .120), ('p', .0012, .165), h=.0010); bt = f.torno(PB, 200, lambda U, V, an, y: ((lambda a, e: (np.where(e[1] > 0, e[0] + .0008, a[0]), dict(ouro=(y < .002) * 1.0, cor=e[1], brasa=0 * y)))(bainhas(an, y, .003, .160, 4, .0030, 0, 1.0), bainhas(an, y, .003, .095, 4, .0030, .5, 1.0)))); L('botao', bt, f.torno_leve(CB, 12, quina=89), [mat(rot_y(a) @ rot_x(t_), (r * math.sin(a), y, r * math.cos(a)), e) for a, r, y, t_, e in ((2.35, .110, .905, .22, 1.0), (-2.2, .125, .640, .34, .88), (.35, .105, .430, .42, .74))], id=9, gaiola=.006)
    H = [f.suave([(0, .095, .030), (0, .200, .050), (0, y * .7, r * .86), (0, y - .004, r - .002)], 90) for r, y in ((.110, .905), (.125, .640), (.105, .430))]
    for (a, C_) in zip((2.35, -2.2, .35), H): C_ = f.reparte(C_, 90); L('talo', f.varre(f.redonda(18, .0062), C_, up=(1, 0, 0)).marca(ouro=0, cor=0, brasa=0), solto(f.varre(f.redonda(6, .0066), f.reparte(C_, 9), up=(1, 0, 0), tampas=False), 80), [mat(rot_y(a))], id=10, gaiola=.004, peso=.6)
    # ---- the fan: its foot, its staff, the plumes
    P, C = f.perfil(('p', .001, 0), ('p', .130, 0), ('r', .130, .030, .4, 3), ('p', .112, .033), ('c', .030, .095, .4, 4), ('p', .030, .110), ('r', .030, .124, .5, 2), ('p', .0135, .127), ('p', .0125, 1.560), ('p', .018, 1.562), ('r', .018, 1.576, .5, 2), ('p', .0135, 1.578), ('p', .0155, 1.600), *arco_([(.0165, 1.603), (.024, 1.650), (.044, 1.705), (.078, 1.752)], 7), ('r', .078, 1.764, .5, 2), ('p', .001, 1.772), h=.0018)
    def rl(U, V, an, y):
        d1, k1, e1 = bainhas(an, y, .034, .100, 8, .0035, 0, 1.0); d2, k2, e2 = bainhas(an, y, 1.602, 1.752, 8, .0036, 0, 1.0); fx = (np.abs((y - .14) % .355 - .1775) < .030) & (y > .14) & (y < 1.55); d = np.where(fx, .0014 * np.sin(an * 3 + y * 260), 0) + d1 + d2; return d, dict(ouro=np.where((y > .1085) & ~fx, 1, 0) * (1 - k2) + e2 + e1, cor=np.where(fx, 1, np.maximum(k1, k2)), brasa=0 * d)
    K('vara', f.torno(P, 240, rl), f.torno_leve(C, 12, quina=50), id=11, gaiola=.008, peso=.8)
    F = plumas(); nr, na_ = (110, 900) if not RASO else (60, 400); raio = lambda a: borda_leque(a)
    def lequ(rs_, as_):
        A, R_ = np.meshgrid(as_, rs_, indexing='ij'); E = raio(as_)[:, None]; r = R_ * E; x, y = r * np.sin(A), r * np.cos(A); c_, _, _, z = lida(F, x + .62, y + .05); env = .011 * np.sqrt(np.clip(1 - R_ ** 6, 0, 1)) + .0005; return np.stack([x, y + CY, z * passo(1.0, .97, R_) + env + .020 * R_ ** 3 * 0], -1), np.stack([x + .7, y + .1], -1)
    Vh, _ = lequ(np.linspace(0, 1, nr), np.linspace(-LQ, LQ, na_)); Vl, Ul = lequ(np.array([0, .245, .30, .62, .93, 1.0]), np.concatenate([(np.array([0, .22, .5, .78]) + j) / NPL for j in range(NPL)] + [[1.0]]) * 2 * LQ - LQ); hi = f.grade(Vh, vira=True); lo = f.grade(Vl, vira=True, uv=Ul)
    for q in (hi, lo): q.F = q.F[:, ::-1] if q.normais()[:, 2].mean() < 0 else q.F
    lo = f.fecha_normais(f.limpa(f.Malha(lo.V, lo.tri(), uv=lo.uv)), 70); K('plumas', hi.marca(ouro=0, cor=0, brasa=0), lo, [I4, mat(rot_y(PI))], id=12, gaiola=.014, peso=1.15)
    p = b + l + k_; dens = f.empacota(p, tam, 5); print('  densidade %.0f pontos/m; %s tri' % (dens, [sum(len(q.leve.tri()) * len(q.vezes) for q in g) for g in (b, l, k_)]), flush=True); return (b, l, k_), f.grava(p, tam, ('ouro', 'cor', 'brasa'), ao_longe=.25, ao_perto=.02), dens


NPL, LQ, CY = 15, math.radians(84), 1.772                # (the plumes, half the angle of the fan, where they spring from)
def borda_leque(a):
    """How far the fan reaches at an angle: each plume's round tip."""
    p = 2 * LQ / NPL; x = (((np.asarray(a, float) + LQ) / p) % 1.0 - .5) * p; k = np.floor((np.asarray(a, float) + LQ) / p); return .555 + .050 * np.sqrt(np.clip(1 - (x / (p * .53)) ** 2, 0, 1)) + .012 * np.where(k % 2 == 0, 1, 0)


def plumas():
    """The painted plumes, drawn flat: the hub at (.62, .05), the tips up; gilt half-disc in their middle."""
    F = rv.Folha(1.24, .70, 760, 1, em_x=False, seed=9, cor='#2c1b10', asp=.86); p_ = 2 * LQ / NPL; O = np.array([.62, .05]); yy, xx = np.mgrid[0:F.ny, 0:F.nx].astype(np.float32); X, Y = (xx + .5) / F.px - O[0], (F.ny - .5 - yy) / F.py - O[1]; R_ = np.hypot(X, Y); A = np.arctan2(X, Y)
    pt = lambda a, r, t=0.0: (O[0] + r * math.sin(a) + t * math.cos(a), O[1] + r * math.cos(a) - t * math.sin(a)); rs = np.random.default_rng(4)
    for lay in (1, 0):  # (every other plume behind its neighbours)
        cs = [(-LQ + (k + .5) * p_, k) for k in range(NPL) if k % 2 == lay]; m = F.mascara(lambda c, p: [c.drawPath(mo.fita([pt(a, r) for r in (.10, .22, .36, .50, .58, .625)], [.020, .044, .071, .098, .104, .050], (0, 1)), p) for a, k in cs]); F.z = np.where(m > .5, .002 + .003 * (1 - lay), F.z); F.poe(m, .0060, 'redondo', .030, 'soma')
        F.pinta(m, '#efe4ca', 1, .86); faixa = lambda a, b: np.clip(m * passo(a - .004, a + .004, R_) * passo(b + .004, b - .004, R_), 0, 1); F.pinta(faixa(.155, .285), '#2f6a4a' if lay else '#a4452c', .92); F.pinta(faixa(.285, .300), PR, .8); F.pinta(faixa(.415, .455), AZ, .92); F.pinta(faixa(.470, .482), VM, .9); F.pinta(faixa(.560, .70), '#a4452c' if lay else '#1f3a7a', .85)
        bar = F.mascara(lambda c, p: [c.drawPath(mo.fita([pt(a, r), pt(a, r + .020, sg * .016), pt(a, r + .038 + .006 * rs.random(), sg * .034)], [.0011, .0016, .0006], (1, 1)), p) for a, k in cs for r in np.arange(.15, .59, .0058) for sg in (-1, 1)]) * m; F.c *= (1 - .42 * bar)[..., None]; F.z -= .0011 * bar
        ha = F.mascara(lambda c, p: [c.drawPath(mo.fita([pt(a, .13), pt(a, .60)], [.0050, .0016], (0, 1)), p) for a, k in cs]); soma_(F, ha, '#e8d3a0', .0024, .0025, asp=.5)
    # the hub: a half-disc of gold, a lotus chased on it, a rim of beads
    d = F.mascara(lambda c, p: mo.disco(c, p, *O, .150)); F.z = np.where(d > .5, .010, F.z); dour(F, d, .003, .006, 'chanfro'); n = 13
    az = F.mascara(lambda c, p: [c.drawPath(mo.via(np.array([pt(a, .044, -.0055), pt(a, .100, -.0125), pt(a, .134), pt(a, .100, .0125), pt(a, .044, .0055)]), True), p) for a in np.linspace(-1.42, 1.42, n)]); soma_(F, az, AZ, -.0016, .002, 'reto', .42, 1, 0); F.pinta(F.mascara(lambda c, p: [mo.oval(c, p, *pt(a, .098), .0046, .012, -a) for a in np.linspace(-1.42, 1.42, n)[::2]]), VM, 1, .4, 0)
    dour(F, d * (1 - F.mascara(lambda c, p: mo.disco(c, p, *O, .1375))), .0045, .006); dour(F, F.mascara(lambda c, p: mo.disco(c, p, *O, .034)), .010, .030); F.pinta(F.mascara(lambda c, p: mo.disco(c, p, *O, .019)), VM, 1, .35, 0); return mao(F, 3, .10)


@feito
def fogos(tam=1024):
    (b, l, k), m, dens = assado('fogos', lambda: _fogos(tam)); T = t.Tela(m, dens); P = T.P; I = T.id; ou, co, br = T['ouro'], T['cor'], T['brasa']; ou = passo(.32, .68, ou)
    T.poe(t.marmore(T, COR['alabastro'], '#b98f58', .16, .75, .30, .9, 4)); ba = passo(.30, .7, np.sin(P[..., 1] * 95 + 7 * t.ruido(P, .16, 2, 3))); T.cor = T.cor * (1 - .16 * (ba * I(1))[..., None] * np.float32([.6, 1.0, 1.6]))
    bz = I(3, 4, 5); T.poe(t.bronze(T, rug=.30), bz); a_, q_ = co, br; el = np.hypot(a_ / .56, (q_ - .47) / .37); T.poe(t.tinta_terra(T, '#24467e', .42, .20, '#6d4a26'), I(4) * passo(1.03, .93, el)); T.poe(t.tinta_terra(T, '#3a6b52', .42, .20, '#6d4a26'), I(5) * passo(1.03, .93, el))
    ou = np.where(I(4, 5) > 0, np.maximum.reduce([passo(.80, .90, a_), passo(.945, .98, q_), passo(.93, 1.03, el) * passo(1.18, 1.08, el), passo(1.0, .94, el) * np.maximum(passo(.070, .025, a_), passo(.050, .012, np.abs(a_ - .27)) * .9)]), ou); br = br * I(3)
    vd = I(6, 7, 9, 10) * (P[..., 1] > np.where(I(6) > 0, .1035, -1)); T.poe(t.tinta_terra(T, '#47694a', .56, .30, '#6b4a2c', brilho=.06), vd); T.poe(t.tinta_terra(T, '#7b3a22', .58, .2, '#6b4a2c'), vd * co * (1 - I(9)) * (1 - I(7) * .0) * (1 - I(7))); T.poe(t.tinta_terra(T, '#25493a', .55, .28, '#6b4a2c'), vd * co * I(7, 9))
    ray = I(7) * (1 - co) * passo(1.33, 1.42, P[..., 1]) * passo(.55, .8, np.abs(np.sin(np.arctan2(P[..., 0], P[..., 2]) * 22))) ; T.poe(t.tinta_terra(T, '#cfc58c', .6, .2, '#6b4a2c'), ray * .8); T.poe(t.pedra(T, '#2a2624', '#14110f', .06, .42), I(6) * (P[..., 1] <= .1035)); T.poe(t.bronze(T, rug=.28), I(8)); ol = I(8) * (np.hypot(P[..., 0], P[..., 2]) < .0785) * (P[..., 1] < 1.572) * (P[..., 1] > 1.56); T.poe((t.lin('#4a2a0c') * np.ones_like(P), .10, 0.0, 0.0), ol)
    T.poe(t.madeira(T, (0, 1, 0), '#3a2115', '#170d08', rug=.34), I(11)); T.poe(t.tinta_terra(T, AZ, .45, .15, '#2a1a10'), I(11) * co * (1 - ou)); T.suja('#1f150c', .6, .12, np.where(ou > .5, .2, 1)); T.gasta(.4, 1.2); T.poe(t.ouro(T, rug=.28, falha=.03), ou * (1 - br))
    F = plumas(); T.poe(lida(F, P[..., 0] + .62, P[..., 1] - CY + .05), I(12)); cz = t.ruido(P, .03, 9, 4); T.poe((t.mist(t.lin('#0d0b0a'), t.lin('#6d675f'), passo(.50, .85, cz + .25 * T.aresta) * .8), .95, 0.0, (cz - .5) * np.float32(.002)), br); tex = T.fim(ao=.92)
    guarda('fogos', dict(fogos=dict(t=tex)), {'braseiro': dict(lods=[(np.asarray(V) * [.98, 1, .98], *q) for V, *q in f.lods(b)], anc=dict(fogo=(0, 1.02, 0))), 'lampadario': dict(lods=f.lods(l), anc=dict(fogo=(0, 1.605, 0))), 'leque': dict(lods=f.lods(k), anc=None)})


# ------------------------------ the furniture ------------------------------
def pata_touro():
    """A bull's leg for furniture, .36 tall, facing +Z, on its ribbed drum. → prims (the drum is turned apart)."""
    P = []
    for sg in (1, -1):  # (the cloven hoof: two toes, a cleft between)
        P += [T_([(.0125 * sg, .098, .004), (.0135 * sg, .080, .020), (.0140 * sg, .056, .030)], [.0150, .0165, .0175], .004), E((.0125 * sg, .058, .012), (.0155, .012, .024), .006), T_([(.0130 * sg, .110, -.022), (.0150 * sg, .098, -.028)], [.0075, .0050], .004)]
    P += [tira(f.RBox(v3(0, .0305, .02), (.05, .0130, .06), .001), .0015), E((0, .118, -.002), (.0265, .024, .0265), .010)]                                                       # (the sole cut flat; the fetlock)
    P += [T_([(0, .110, .000), (0, .160, -.006), (0, .205, -.004)], [.0215, .0180, .0205], .012), E((0, .218, .002), (.0245, .028, .0270), .014), T_([(0, .225, .000), (0, .280, -.004), (0, .345, .004)], [.0250, .0330, .0400], .020), E((0, .300, -.012), (.0310, .050, .0420), .018)]
    for sg in (1, -1): P += [T_([(.0140 * sg, .120, -.016), (.0130 * sg, .170, -.020), (.0150 * sg, .215, -.018)], [.0045, .0048, .0040], .008), tira(f.Tubo([(.0255 * sg, .250, .014), (.0340 * sg, .295, .010), (.0370 * sg, .345, .020)], [.002, .0055, .002]), .012)]
    P += [corta(f.Plane(v3(0, .360, 0), v3(0, 1, 0), ((-.1, 0, -.1), (.1, .42, .1))), .0)]; return P


def leao_mesa(h=.0022):
    """A lion that bears the table: seated, its back a pillar, its mane a ruff; .62 tall, facing +Z. → Malha (juba, olho, garra)."""
    P = [E((0, .330, .030), (.078, .170, .080), 0), E((0, .190, -.045), (.082, .175, .110), .05), T_([(0, .06, -.120), (0, .25, -.105), (0, .45, -.050), (0, .56, .000)], [.060, .066, .056, .050], .05)]
    for s in (1, -1):
        P += [E((.070 * s, .110, -.070), (.046, .108, .118), .03, rot_x(.15)), E((.088 * s, .070, .010), (.030, .052, .056), .025), E((.090 * s, .021, .060), (.0260, .0205, .056), .012)]
        P += [T_([(.054 * s, .330, .075), (.055 * s, .200, .104), (.054 * s, .060, .112)], [.044, .0305, .0245], .022), E((.054 * s, .186, .108), (.026, .026, .028), .015), E((.054 * s, .0235, .140), (.0325, .0235, .050), .014)]
        for cx, cz, e in ((.054, .176, 1.0), (.090, .104, .85)):
            for k in (-1.5, -.5, .5, 1.5): x = (cx + k * .0160 * e) * s; z = cz + (.009 if abs(k) < 1 else 0); P += [E((x, .020 * e, z), (.0098 * e, .0175 * e, .0190), .004)]
            for k in (-1, 0, 1): x = (cx + k * .0160 * e) * s; P += [tira(f.Tubo([(x, .040 * e, cz - .024), (x, .030 * e, cz + .012), (x, .004, cz + .026)], .0022), .004)]
        P += [tira(f.Tubo([(.030 * s, .300, .118), (.034 * s, .180, .130), (.030 * s, .080, .135)], [.003, .008, .003]), .02)]
    corpo = f.barro(P, h * 1.2, it=2)
    H = [E((0, .520, .055), (.066, .060, .070), 0), E((0, .512, .105), (.050, .046, .050), .022), C_((0, .507, .125), (0, .497, .178), .0370, .0285, .016), E((0, .521, .200), (.0175, .0095, .0105), .005), C_((0, .478, .120), (0, .470, .170), .026, .0180, .010)]
    for s in (1, -1):
        H += [E((.0165 * s, .495, .186), (.0200, .0170, .0190), .006), T_([(.0110 * s, .514, .194), (.0140 * s, .536, .152), (.0190 * s, .560, .108)], [.0070, .0085, .0080], .010), E((.040 * s, .508, .098), (.024, .024, .030), .016)]
        H += [tira(f.Ellipsoid(v3(.0350 * s, .5320, .1360), (.0165, .0105, .0140)), .007), u(f.Ellipsoid(v3(.0330 * s, .5315, .1255), (.0145, .0112, .0125)), .001), T_([(.0120 * s, .5440, .1500), (.0330 * s, .5500, .1440), (.0540 * s, .5400, .1190)], [.0040, .0056, .0035], .006)]
        H += [E((.062 * s, .573, .056), (.0245, .0250, .0110), .004, rot_y(.35 * s)), tira(f.Ellipsoid(v3(.0650 * s, .572, .067), (.0155, .0165, .0085)), .003)]
    H0 = [q for q in H if q.op == 'u']
    for s in (1, -1): H += [tira(f.Tubo(f.na_pele(H0, [(0, .4900, .202), (.0140 * s, .4830, .194), (.0280 * s, .4850, .172), (.0400 * s, .4920, .136)]), [.0020, .0026, .0024, .0010]), .002), tira(f.Tubo([(.0060 * s, .5200, .2100), (.0120 * s, .5170, .2060)], .0024), .002)]
    H.append(tira(f.Tubo([(0, .5140, .2100), (0, .4910, .2060)], .0016), .002)); cab = f.barro(H, h * .8, it=2).marca(juba=0)
    J = [E((0, .505, .022), (.106, .112, .046), 0), T_([(0, .470, .080), (0, .380, .098), (0, .280, .104)], [.080, .062, .012], .03, achata=((0, 0, 1), .45)), E((0, .500, .040), (.090, .094, .040), .02)]; ju = f.barro(J, h, it=2); V = ju.V
    an = np.arctan2(V[:, 0], V[:, 1] - .505); r = np.hypot(V[:, 0], V[:, 1] - .505); q = r / .0165; n = 26; la = np.abs(((an / TAU * n + .5 * (np.floor(q) % 2)) % 1) - .5) * 2; e = q % 1; esc = np.clip(1.25 - e - .45 * la ** 2, 0, 1); ju = ju.desloca(.0042 * (esc - .5) * passo(-.03, 0, V[:, 2])).marca(juba=1); return f.junta(corpo.marca(juba=0), cab, ju)


def corrida(Q, tras, L, nx):
    """A straight moulding of length L along x, whole: its face Q [(z, y)], its back [(z, y)] at the same heights, top, foot and both ends (sewn as ribbons: never a fan over a hollow)."""
    Q, tras = np.asarray(Q, float), np.asarray(tras, float); x = np.linspace(-L / 2, L / 2, nx); out = []; lado = lambda A, w: f.grade(np.stack([np.repeat(x[:, None], len(A), 1), np.repeat(A[None, :, 1], nx, 0), np.repeat(A[None, :, 0], nx, 0)], -1)); poe = lambda g, eixo, sg: out.append(f.Malha(g.V, g.tri() if g.normais()[:, eixo].sum() * sg > 0 else g.tri()[:, ::-1]))
    poe(lado(Q, 0), 2, 1); poe(lado(tras, 0), 2, -1); poe(lado(np.stack([tras[-1], Q[-1]]), 0), 1, 1); poe(lado(np.stack([tras[0], Q[0]]), 0), 1, -1)
    for sg in (1, -1): poe(f.grade(np.stack([np.stack([0 * Q[:, 0] + sg * L / 2, A[:, 1], A[:, 0]], -1) for A in (Q, tras)])), 0, sg)
    return f.limpa(f.junta(*out))


BL, TL, TW = 1.80, 5.0, 1.20                              # (the bench's length; the table's top)
def almofada(w, d, alt, tri, h=.0042):
    def fn(P): x, y, z = P.T; X, Z = np.abs(x) / (w / 2), np.abs(z) / (d / 2); qn = (X ** 8 + Z ** 8) ** (1 / 8); hh = alt / 2 * np.clip(1 - np.clip(qn, 0, 1.2) ** 6, 0, 1) ** .5; ru = .0014 * np.sin((x + z) * 80 + 2 * np.sin(z * 40)) * passo(.6, .97, qn); return np.maximum((qn - 1) * d / 2, np.abs(y) - hh - ru) * .6
    co = f.barro([u(f.Custom(fn, ((-w / 2 - .02, -alt, -d / 2 - .02), (w / 2 + .02, alt, d / 2 + .02))))], h, it=1); return co.marca(juba=0), solto(f.decima(co, tri, uv=False), 60)


MESA = ('leao', 'soco', 'abaco', 'modulo', 'cabeceira')
def _moveis(tam, mesa):
    p = {}; add = lambda n, a, l, id, g, **k: p.__setitem__(n, Peca(n, a.marca(**({} if 'juba' in a.A else dict(juba=0))), l, modelo=n, id=id, gaiola=g, **k)); cx = lambda n, w, h, d, r, id, g=.008, passo_=.004, rel=None, faces='xXyYzZ', **k: add(n, f.caixa_alta(w, h, d, r, passo_, rel), f.caixa(w, h, d, r, faces=faces), id, g, **k)
    P, C = f.perfil(('p', .001, 0), ('p', .029, 0), ('r', .029, .010, .4, 2), ('p', .026, .0105), ('r', .026, .0165, .5, 2), ('r', .026, .0225, .5, 2), ('r', .026, .0285, .5, 2), ('p', .029, .029), ('r', .029, .0445, .4, 2), ('p', .001, .045), h=.0010); pt = f.barro(pata_touro(), .0024, it=2); base = f.torno(P, 120).t(0, 0, .010)
    lp = f.leve_de(pt, 285, .0036, angulo=66, peso=lambda V: np.where(V[:, 1] < .11, .45, 1.0)); bl = f.torno_leve(np.array([(.0295, 0), (.0295, .045), (.001, .045)]), 10, quina=60).t(0, 0, .010); add('touro', f.junta(base, pt), f.junta(lp, f.Malha(bl.V, bl.tri(), uv=bl.uv, N=bl.N)), 1, .009)
    cx('longarina', BL, .062, .034, .004, 2, faces='yYzZ'); cx('testeira', .40, .062, .034, .004, 2, faces='yYzZ'); a, l = almofada(BL - .06, .37, .064, 330, .0062); add('coxim', a, l, 3, .012, peso=.8); a, l = almofada(.49, .42, .062, 300, .0050); add('coxim2', a, l, 4, .012, peso=.9)
    # the chair's back: its slab carved on the front, plain and starred behind; the rail with the hollow cornice
    cx('costas', .52, .86, .026, .004, 5, faces='xXzZ', peso=1.6); P, C = f.perfil(('p', .013, 0), ('r', .013, .018, .5, 3), ('p', .012, .019), ('p', .013, .030), ('c', .030, .062, .55, 4), ('p', .030, .080), h=.0016)
    a, l = (corrida(Q, Q * [-1, 1], .560, n) for Q, n in ((P, 160), (C, 2)))
    add('cornija', a, solto(l, 50), 6, .008, peso=1.2); cx('montante', .034, 1.0, .030, .005, 7, faces='xXYzZ', peso=.8); cx('tabua', .52, .022, .46, .004, 7, faces='yYzZ', peso=.5)
    if not mesa: return _grava_moveis({k: v for k, v in p.items() if k not in MESA}, tam)
    # the table: the lion, the block over its head, the plinth under two; the top in modules, its ends
    a = leao_mesa(.0036 if RASO else .0019); add('leao', a, f.leve_de(a, 690, .0040, angulo=64, peso=lambda V: np.where((V[:, 1] > .45) & (V[:, 2] > .05), .35, 1.0)), 8, .012, peso=1.9)
    cx('soco', .30, .034, 1.02, .005, 9, faces='xXYzZ', peso=.6); cx('abaco', .20, .062, .86, .006, 9, faces='xXzZy', peso=.6)
    def tampo(L, fim):  # (a slab whose edge is a small hollow cornice; fim: its far end closed)
        P, C = f.perfil(('p', -.034, 0), ('c', 0, .026, .55, 4), ('p', 0, .054), ('p', -.004, .058), h=.0030); X = np.linspace(-L / 2, L / 2, 3 if not fim else 90)
        def monta_(Q, nx, pt_):
            out = []
            for sg in (1, -1): x = np.linspace(-L / 2, L / 2, nx); XX, J = np.meshgrid(x, np.arange(len(Q)), indexing='ij'); xe = np.where(fim, np.where(XX >= L / 2 - 1e-6, L / 2 + Q[J, 0], XX), XX); g = f.grade(np.stack([xe, Q[J, 1], sg * (TW / 2 + Q[J, 0])], -1), uv=np.stack([XX + L / 2, Q[J, 1] * 1.1 + (.1 if sg > 0 else .2)], -1), vira=sg < 0); out.append(g)
            if fim: z = np.linspace(-TW / 2, TW / 2, pt_); Z, J = np.meshgrid(z, np.arange(len(Q)), indexing='ij'); g = f.grade(np.stack([L / 2 + Q[J, 0], Q[J, 1], -Z * (1 + 2 * Q[J, 0] / TW)], -1), uv=np.stack([Z + 1, Q[J, 1] * 1.1 + .3], -1)); out.append(g)
            for y, vi in ((Q[-1, 1], 1), (0, -1)):
                e = Q[-1, 0] if vi > 0 else Q[0, 0]; Xq, Zq = np.meshgrid([-L / 2, L / 2 + (e if fim else 0)], [-TW / 2 - e, TW / 2 + e], indexing='ij'); out.append(f.grade(np.stack([Xq, 0 * Xq + y, Zq], -1), uv=np.stack([Xq + 3, Zq + (3 if vi > 0 else 6)], -1), vira=vi > 0))
            for g in out[:-2]: g.F = g.F[:, ::-1] if (g.normais() * (g.V - [0, .03, 0]) * [0 if not (fim and g is out[2]) else 1, 0, 1]).sum() < 0 else g.F
            for g, y in zip(out[-2:], (1, -1)): g.F = g.F[:, ::-1] if g.normais()[:, 1].mean() * y < 0 else g.F
            return out
        hi = f.junta(*[f.Malha(g.V, g.tri(), uv=g.uv) for g in monta_(P, 60, 80)]); lo = f.junta(*[f.fecha_normais(f.Malha(g.V, g.tri(), uv=g.uv), 40) for g in monta_(C, 2, 2)]); return hi, lo
    a, l = tampo(1.125, False); add('modulo', a, l, 10, .010, peso=1.1); a, l = tampo(.25, True); add('cabeceira', a, l, 11, .010, peso=1.1)
    return _grava_moveis({k: v for k, v in p.items() if k in MESA}, tam)


def _grava_moveis(p, tam):
    pecas = list(p.values()); dens = f.empacota(pecas, tam, 4); M_ = _monta(p); print('  densidade %.0f pontos/m; %s' % (dens, {k: sum(len(q.leve.tri()) * len(q.vezes) for q in v) for k, v in M_.items()}), flush=True); return p, f.grava(pecas, tam, ('juba',), ao_longe=.2, ao_perto=.015), dens


def _monta(p):
    """{model: [pieces, each where it stands]}."""
    T = lambda x, y, z, r=0.0, rx=0.0: mat(rot_y(r) @ rot_x(rx), (x, y, z)); q = PI / 2; o = outra; inc = -.115; topo = lambda s, dz=0.0: (0, .440 + s * math.cos(inc), -.162 + s * math.sin(inc) + dz)
    if 'leao' in p: X = (-1.80, 0, 1.80); return {'mesa-conselho': [o(p['modulo'], *[T(x, .712, 0) for x in (-1.6875, -.5625, .5625, 1.6875)]), o(p['cabeceira'], T(2.375, .712, 0), T(-2.375, .712, 0, PI)), o(p['leao'], *[M for x in X for M in (T(x, .034, .210), T(x, .034, -.210, PI))]), o(p['soco'], *[T(x, .017, 0) for x in X]), o(p['abaco'], *[T(x, .681, 0) for x in X])]}
    banco = [o(p['touro'], *[T(x, 0, z) for x in (-.82, 0, .82) for z in (.165, -.165)]), o(p['longarina'], T(0, .383, .183), T(0, .383, -.183, PI)), o(p['testeira'], T(BL / 2 - .017, .383, 0, q), T(-BL / 2 + .017, .383, 0, -q)), o(p['coxim'], T(0, .420, 0)), o(p['tabua'], T(0, .396, 0) @ np.diag([3.40, 1, .74, 1]))]
    cad = [o(p['touro'], *[T(x, 0, z) for x in (-.240, .240) for z in (.235, -.245)]), o(p['testeira'], *[T(0, .390, z, r) @ np.diag([1.40, 1, 1, 1]) for z, r in ((.262, 0), (-.272, PI))], *[T(sg * .263, .390, -.005, sg * q) @ np.diag([1.42, 1, 1, 1]) for sg in (1, -1)]), o(p['tabua'], T(0, .418, -.005)), o(p['coxim2'], T(0, .442, .038)), o(p['costas'], mat(rot_x(inc), topo(.415))), o(p['cornija'], mat(rot_x(inc), topo(.842))), o(p['montante'], *[mat(np.eye(3), (x, .420 + .445, -.268)) @ np.diag([1, .885, 1, 1]) for x in (-.220, .220)])]
    return {'banco-corte': banco, 'cadeira-alta': cad}


def pano_real(w, d, seed):
    """A cushion's cloth: red wool, a border of blocks, a field of small lozenges with a flower in each."""
    F = rv.Folha(w, d, 700, 1, em_x=False, seed=seed, cor='#7f2a1c', asp=.90); P1 = cercadura(F, .030, .030, w - .030, d - .030, .034, alto=.0006, cores=('#20366b', '#d3ad62', '#3a6b4a', '#d3ad62')); F.m[:] = 0; F.r[:] = .90; g = .062; nx, ny = max(1, round((w - .13) / g)), max(1, round((d - .13) / g)); ax, ay = (w - .128) / nx, (d - .128) / ny
    li = F.mascara(lambda c, p: [c.drawPath(mo.via(np.array([(x, y - ay / 2), (x + ax / 2, y), (x, y + ay / 2), (x - ax / 2, y)]), True), rv.traco(.0045)) for x in .064 + ax * (np.arange(nx) + .5) for y in .064 + ay * (np.arange(ny) + .5)]) * P1; F.pinta(li, '#d3ad62', .95); F.z += li * .0008
    fl = F.mascara(lambda c, p: [mo.roseta(c, p, .064 + ax * (i + .5), .064 + ay * (j + .5), .0135, 6, 0, 0) for i in range(nx) for j in range(ny)]) * P1; F.pinta(fl, '#e6d6b2', .9); F.z += fl * .0009; fl = F.mascara(lambda c, p: [mo.disco(c, p, .064 + ax * i, .064 + ay * j, .0085) for i in range(1, nx) for j in range(1, ny)]) * P1; F.pinta(fl, '#20366b', .95); F.z += fl * .0008; return F


def costas_(frente):
    """The chair's back: the sun between its two wings over the papyrus and the water; behind, a night of stars."""
    w, h = .52, .86; F = rv.Folha(w, h, 900, 1, em_x=False, seed=31, cor='#2f1a10', asp=.38); P1 = cercadura(F, .026, .026, w - .026, h - .030, .026, alto=.0014); F.pinta(P1, '#22386b' if frente else '#1b2d58', 1, .58); cx = w / 2
    if not frente: dour(F, F.mascara(lambda c, p: [estrela(c, p, .092 + .056 * i + .028 * (j % 2), .100 + .052 * j, .0165) for j in range(13) for i in range(7 - j % 2)]), .0018, .003); return mao(F, 32, .2)
    y0 = .052; cy = .560; est = [(.080 + .045 * i + .0225 * (j % 2), .765 - .040 * j, .0115) for j in range(3) for i in range(9 - j % 2)]
    # the wings: three rows of feathers hanging from an arm that climbs a little toward its tip
    for sg in (1, -1):
        L = .128; arm = lambda q: (cx + sg * (.050 + L * q), cy + .034 + .030 * math.sin(q * 2.0) * q)
        for lin_, (n, l0, l1, cor, z0, wd) in enumerate(((9, .185, .125, '#c9b98e', .0018, .0190), (7, .118, .078, TQ, .0034, .0215), (6, .058, .040, VM, .0048, .0235))):
            for par in (0, 1): m = F.mascara(lambda c, p: [c.drawPath(mo.fita(mo.bez(arm(q), (arm(q)[0] + sg * l * .06 * q, arm(q)[1] - l * .35), (arm(q)[0] + sg * l * .12 * q, arm(q)[1] - l * .7), (arm(q)[0] + sg * l * .20 * q, arm(q)[1] - l), 14), [wd * .7, wd, wd * 1.02, wd * .55], (0, 1)), p) for k in range(n) if k % 2 == par for q in (((k + .5) / n),) for l in (l0 + (l1 - l0) * q,)]); soma_(F, m, cor, .0034 + .0008 * par, .006, 'redondo', .5, base=z0, modo='sobre'); F.pinta(m * (F.dist(m, teto=.004) < .0014), GE, .8)
        dour(F, F.mascara(lambda c, p: c.drawPath(mo.fita([arm(q) for q in np.linspace(-.05, 1, 16)], [.012, .0095, .004], (0, 1)), p)), .0050, .007)
    dour(F, F.mascara(lambda c, p: mo.disco(c, p, cx, cy + .010, .062)), .0060, .010); q = F.mascara(lambda c, p: mo.disco(c, p, cx, cy + .010, .046)); soma_(F, q, VM, .0050, .040, 'suave', .34, 1, 0)
    pl = [(cx + x, y0 + .028, h_, r, b, g_) for x, h_, r, b, g_ in ((-.165, .185, .040, False, .05), (-.120, .125, .033, True, .03), (-.078, .225, .042, False, .02), (-.038, .135, .032, True, 0), (0, .270, .048, False, 0), (.038, .135, .032, True, 0), (.078, .225, .042, False, -.02), (.120, .125, .033, True, -.03), (.165, .185, .040, False, -.05))]
    ag = F.mascara(lambda c, p: mo.ret(c, p, .052, y0, w - .052, y0 + .040)); F.pinta(ag, TQ, .95, .45); soma_(F, F.mascara(lambda c, p: [c.drawPath(mo.fita([(x, y0 + .008 + .012 * k + .003 * math.sin(x * 230 + k)) for x in np.linspace(.052, w - .052, 90)], [.0016] * 2), p) for k in range(3)]), GE, .0010, .002); moita(F, pl, P1, .0105)
    dour(F, F.mascara(lambda c, p: [estrela(c, p, x, y, r, .1) for x, y, r in est]), .0018, .003); return mao(F, 33, .18)


def tampo_(fim):
    """The table's top: ebony, a line of ivory, a border of ebony and ivory teeth with red and blue between, a night of ivory stars drawn wide. A module 1.125 long that meets itself; fim: the .25 end."""
    L = .25 if fim else 1.125; F = rv.Folha(L, TW, 640 if not fim else 700, 1, em_x=not fim, seed=41, cor=COR['ebano'], asp=.30); Y = (F.ny - .5 - np.arange(F.ny)) / F.py; X = (np.arange(F.nx) + .5) / F.px; y_, x_ = np.meshgrid(np.minimum(Y, TW - Y), X, indexing='ij'); e = np.minimum(y_, L - x_) if fim else y_; g = rv.ruido(F.ny, F.nx, .006 * F.px, 4, 3, wx=not fim, wy=False); gl = nd.zoom(rv.ruido(F.ny, max(8, F.nx // 24), .0035 * F.px, 5, 3, wx=False, wy=False), (1, F.nx / max(8, F.nx // 24)), order=1)[:F.ny, :F.nx]; F.c *= (1 + .35 * gl + .1 * g)[..., None]; F.r += .05 * gl
    MF = COR['marfim']; tira_ = lambda a, b: (passo(a - .0007, a + .0007, e) * passo(b + .0007, b - .0007, e)).astype(np.float32); emb = lambda m, cor, r=.30: F.pinta(m, cor, 1, r)
    s_ = np.where(e == y_, x_, y_) if fim else x_; n = .0375; dente = (np.floor(s_ / n) % 2 == 0)
    for a, b in ((.022, .026), (.076, .080), (.092, .0945)): emb(tira_(a, b), MF)
    m = tira_(.030, .072) * dente; emb(m, MF); q = tira_(.041, .061) * (np.abs(s_ % n - n / 2) < .0095); emb(q * dente, VM, .4); emb(q * ~dente, OURO_, .28); F.m = np.where(q * ~dente > .5, 1., F.m).astype(np.float32)
    # the field: a wide net of eight-petalled flowers and thin ivory lines
    if not fim:
        # (the night on the wood: ivory stars in quincunx, a gold one every third, none on the joint; seven rows, so that both ends match; the ebony between left calm; the module meets itself)
        nx_, ny_ = 6, 7; ax = L / nx_; ay = (TW - .26) / ny_; pos = [(ax * (i + .25 + .5 * (j % 2)), .13 + ay * (j + .5), (i + abs(j - 3)) % 3 == 0) for j in range(ny_) for i in range(nx_)]; emb(F.mascara(lambda c, p: [estrela(c, p, x, y, .0215, .1) for x, y, o_ in pos if not o_]), MF); q = F.mascara(lambda c, p: [estrela(c, p, x, y, .0215, .1) for x, y, o_ in pos if o_]); F.pinta(q, OURO_, 1, .26, 1); emb(F.mascara(lambda c, p: [mo.disco(c, p, x, y, .0040) for x, y, o_ in pos if not o_]), VM, .4)
    else:
        ay = (TW - .26) / 7; fila_ = [.13 + ay * (j + .5) for j in range(7)];
        emb(F.mascara(lambda c, p: [papiro(c, p, .012 + .040 * (j % 2), y, .075 if j % 2 == 0 else .050, .028, k, -PI / 2, .006, j % 2 == 1) for j, y in enumerate(fila_) for k in (0, 2)]), MF)
    junta_ = (np.abs(F.c - rv.lin(rv.hexa(COR['ebano']))).max(-1) > .15).astype(np.float32); F.z -= .0004 * np.abs(junta_ - nd.gaussian_filter(junta_, 1.2)); n2 = rv.ruido(F.ny, F.nx, .08 * F.px, 6, 4, wx=not fim, wy=False); F.r = np.clip(F.r + .09 * n2, .08, 1); F.c *= (1 + .10 * n2)[..., None]; return F


def _moveis_(nome, tam):
    p, m, dens = assado(nome, lambda: _moveis(tam, nome == 'mesa')); T = t.Tela(m, dens); P, N, I = T.P, T.NO, T.id; X, Y, Z = P[..., 0], P[..., 1], P[..., 2]
    T.poe(t.madeira(T, (1, 0, 0), '#3d2417', '#170d08', rug=.32)); T.poe(t.madeira(T, (0, 1, 0), '#3d2417', '#170d08', rug=.32), I(1, 7)); ou = np.zeros_like(X); mf = np.zeros_like(X)
    # the legs: a gilt drum, ivory hooves; the rails: teeth of ivory and colour between two gilt lines
    dr = I(1) * (Y < .0452); T.poe(t.marfim(T), I(1) * passo(.0452, .0460, Y) * passo(.079, .077, Y + .10 * np.clip(Z - .01, -.02, .05))); ou = np.maximum(ou, dr); ou = np.maximum(ou, I(1) * passo(.3375, .3425, Y))
    fr = I(2) * (np.abs(N[..., 2]) > .7) * (Z > 0); n = .030; k = np.floor(X / n + 100); d = np.abs(X / n + 100 - k - .5) * n; bl = fr * (np.abs(Y) < .0145) * (d < .0125); T.poe(t.marfim(T), bl * (k % 2 == 0)); T.poe(t.tinta_terra(T, AZ, .4, .1, '#1c0f08'), bl * (k % 4 == 1)); T.poe(t.tinta_terra(T, VM, .4, .1, '#1c0f08'), bl * (k % 4 == 3)); ou = np.maximum(ou, fr * (np.abs(np.abs(Y) - .0205) < .0022))
    for i, w, d_, s in ((3, BL - .06, .37, 51), (4, .49, .42, 52)): T.poe(t.pano(T, '#7f2a1c'), I(i)); fio = T.cor.copy(); T.poe(lida(pano_real(w, d_, s), X + w / 2, d_ / 2 - Z), I(i) * (N[..., 1] > .25)); T.cor = T.cor * (.85 + .3 * t.ruido(P, .0044, 3, 1)[..., None] * np.float32(1)) if i == 4 else T.cor
    # the chair's back and its cornice
    co = I(5) * (np.abs(N[..., 2]) > .7); T.poe(lida(costas_(True), X + .26, Y + .43), co * (Z > 0)); T.poe(lida(costas_(False), .26 - X, Y + .43), co * (Z < 0)); n = .0187; k = np.floor(X / n + 100); d = np.abs(X / n + 100 - k - .5) * n; pe = I(6) * (Y > .0305) * (Y < .0615); T.poe(t.tinta_terra(T, GE, .55, .1, '#1c0f08'), pe)
    for j, cor in enumerate((AZ, VD, AZ, VM)): T.poe(t.tinta_terra(T, cor, .5, .12, '#1c0f08'), pe * (k % 4 == j) * (d < .0078) * (Y < .0590))
    ou = np.maximum(ou, I(6) * ((Y < .019) | (Y > .0630)))
    # the lions of alabaster, the ruff's rim and the claws gilt, the eyes ivory and black
    T.poe(t.marmore(T, '#dfcfa8', '#a9824c', .13, .7, .27, .8, 6), I(8)); ju = passo(.35, .65, T['juba']) * I(8); an = np.arctan2(X, Y - .505); r = np.hypot(X, Y - .505); e = (r / .0165) % 1; T.poe(t.tinta_terra(T, '#b9853c', .5, .2, '#dfcfa8', brilho=.05), ju * .85); ou = np.maximum(ou, ju * passo(.0885, .0905, r) * (Y > .43)); ou = np.maximum(ou, ju * (Y <= .43) * passo(.70, .78, e) * (Z > .05))
    A = np.abs(X); fc = I(8) * (1 - ju) * (Z > .10); q = fc * passo(1.03, .98, np.sqrt(((A - .0330) / .0145) ** 2 + ((Y - .5315) / .0112) ** 2 + ((Z - .1255) / .0126) ** 2)); el = np.hypot((A - .0335) / .0158, (Y - .5318 - (A - .0335) * .10) / .0098); linha = fc * (Z > .112) * np.maximum(passo(1.42, 1.30, el) * passo(.92, 1.02, el), passo(.0026, .0014, np.abs(Y - .5318 + (A - .046) * .12)) * passo(.045, .048, A) * passo(.066, .062, A)); pr = (t.lin('#1a0e07') * np.ones_like(P), .30, 0.0, 0.0); T.poe(pr, np.clip(linha, 0, 1))
    T.poe((t.lin('#f0e6cf') * np.ones_like(P), .16, 0.0, 0.0), q * passo(1.02, .92, el)); T.poe((t.lin('#7a4310') * np.ones_like(P), .10, 0.0, 0.0), q * passo(.0082, .0074, np.hypot(A - .0335, Y - .5320))); T.poe((t.lin('#0c0603') * np.ones_like(P), .08, 0.0, 0.0), q * passo(.0044, .0036, np.hypot(A - .0335, Y - .5320))); T.poe(pr, fc * passo(1.05, .92, np.sqrt((X / .0150) ** 2 + ((Y - .5215) / .0072) ** 2)) * (Z > .200) * .85)
    T.poe(t.pedra(T, '#2b2725', '#151210', .06, .34), I(9)); 
    # the table's top and its edge
    fm, fe = tampo_(False), tampo_(True); cima = N[..., 1] > .85; T.poe(lida(fm, X + .5625, Z + TW / 2), I(10) * cima); T.poe(lida(fe, X + .125, Z + TW / 2), I(11) * cima); bo = I(10, 11) * ~cima * (N[..., 1] > -.8); s = np.where(np.abs(N[..., 0]) > .6, Z, X); n = .0375; k = np.floor(s / n + 100); d = np.abs(s / n + 100 - k - .5) * n; q = bo * (Y > .0295) * (Y < .0505) * (d < .0155); T.poe(t.marfim(T), q * (k % 2 == 0)); T.poe(t.tinta_terra(T, VM, .4, .1, '#1c0f08'), q * (k % 4 == 1)); T.poe(t.tinta_terra(T, AZ, .4, .1, '#1c0f08'), q * (k % 4 == 3)); ou = np.maximum(ou, bo * ((Y > .0535) | (np.abs(Y - .0265) < .0014)))
    T.suja('#1a1009', .6, .12, np.where(ou > .5, .25, 1)); T.gasta(.35, 1.2); T.poe(t.ouro(T, rug=.28, falha=.03), ou); tex = T.fim(ao=.92)
    guarda(nome, {nome: dict(t=tex)}, {k: dict(lods=f.lods(v), anc=dict(assento=(0, .45, 0)) if k != 'mesa-conselho' else None) for k, v in _monta(p).items()})


@feito
def mesa(tam=1024): _moveis_('mesa', tam)
@feito
def assentos(tam=1024): _moveis_('assentos', tam)


# ------------------------------ the bedroom: the beds on their bulls' legs, the chest ------------------------------
PE1, PE2, PEH = .78, 1.28, .40                            # (the footboards' panels: a bed for one, a bed for two; their height)
ARC, ARH = (.84, .44), .335                               # (the chest's box, its height)


def painel_pe(w, seed):
    """A footboard: under the night the thicket of papyrus over the water, a border of blocks and gilt."""
    F = rv.Folha(w, PEH, 900, 1, em_x=False, seed=seed, cor='#2f1a10', asp=.38); P1 = cercadura(F, .020, .020, w - .020, PEH - .020, .026, alto=.0014); F.pinta(P1, '#22386b', 1, .58); cx = w / 2; y0 = .050; ag = F.mascara(lambda c, p: mo.ret(c, p, .046, y0 - .004, w - .046, y0 + .040)); F.pinta(ag, TQ, .95, .45)
    soma_(F, F.mascara(lambda c, p: [c.drawPath(mo.fita([(x, y0 + .008 + .012 * k + .003 * math.sin(x * 230 + k)) for x in np.linspace(.050, w - .050, 90)], [.0016] * 2), p) for k in range(3)]), GE, .0010, .002); n = max(4, int((w / 2 - .06) / .052))
    pl = [(cx + sg * .052 * i, y0 + .028, h, r, i % 3 == 1, sg * .012 * i) for i in range(n) for sg in ((1, -1) if i else (1,)) for h, r in (((.215 - .006 * i, .036) if i % 3 != 1 else (.130, .026)),)]; moita(F, pl, P1, .0095)
    dour(F, F.mascara(lambda c, p: [estrela(c, p, .072 + (w - .144) * (i + .5 * (j % 2)) / (int(w / .06)), PEH - .066 - .032 * j, .0095, .1) for j in range(2) for i in range(int(w / .06) + 1 - j % 2)]), .0016, .003); return mao(F, seed + 1, .18)


def painel_arca(w, seed):
    """A side of the chest: ivory ground, lotus open and shut in a row between two borders, the gilt line."""
    F = rv.Folha(w, ARH, 900, 1, em_x=False, seed=seed, cor='#2f1a10', asp=.40); P1 = cercadura(F, .026, .026, w - .026, ARH - .026, .028, alto=.0014); F.pinta(P1, GE, 1, .62); n = max(3, int(round((w - .11) / .105))); p = (w - .11) / n; y0 = .056
    pl = [(.055 + p * (i + .5), y0, .150 if i % 2 == 0 else .105, .046 if i % 2 == 0 else .030, i % 2 == 1, 0) for i in range(n)]; moita(F, pl, P1, .0105); m = F.mascara(lambda c, p_: mo.ret(c, p_, .055, y0 - .003, w - .055, y0 + .012)); soma_(F, m, VM, .0010, .003); return mao(F, seed + 1, .20)


def _cama(tam):
    p = {}; add = lambda n, a, l, id, g, **k: p.__setitem__(n, Peca(n, a.marca(z=0), l, modelo=n, id=id, gaiola=g, **k)); cx = lambda n, w, h, d, r, id, g=.008, faces='xXyYzZ', **k: add(n, f.caixa_alta(w, h, d, r, .004), f.caixa(w, h, d, r, faces=faces), id, g, **k)
    P, C = f.perfil(('p', .001, 0), ('p', .029, 0), ('r', .029, .010, .4, 2), ('p', .026, .0105), ('r', .026, .0165, .5, 2), ('r', .026, .0225, .5, 2), ('r', .026, .0285, .5, 2), ('p', .029, .029), ('r', .029, .0445, .4, 2), ('p', .001, .045), h=.0010); pt = f.barro(pata_touro(), .0024, it=2); base = f.torno(P, 120).t(0, 0, .010)
    lp = f.leve_de(pt, 285, .0036, angulo=66, peso=lambda V: np.where(V[:, 1] < .11, .45, 1.0)); bl = f.torno_leve(np.array([(.0295, 0), (.0295, .045), (.001, .045)]), 10, quina=60).t(0, 0, .010); add('perna', f.junta(base, pt), f.junta(lp, f.Malha(bl.V, bl.tri(), uv=bl.uv, N=bl.N)), 1, .009, peso=1.1)
    cx('barra', .046, .060, 1.88, .006, 2, faces='xXyYzZ', peso=.8); cx('travessa', .40, .050, .040, .005, 2, faces='yYzZ', peso=.8)
    a, l = almofada(.80, 1.80, .096, 460, .0085); add('lencol', a, l, 3, .016, peso=.62); a, l = almofada(.84, .40, .050, 260, .0060); add('manta', a, l, 4, .014, peso=.9)
    for n, w, id in (('pe1', PE1, 5), ('pe2', PE2, 6)): cx(n, w, PEH, .026, .004, id, faces='xXzZ', peso=1.35); cx(n + '-topo', w + .03, .034, .044, .010, 7, peso=.7, faces='xXyYzZ')
    # the head's rest: a foot, a stem bound with a cord, the crescent
    ap = [u(f.RBox(v3(0, .012, 0), (.095, .010, .036), .006), 0), C_((0, .02, 0), (0, .12, 0), .024, .017, .014)] + [T_([(-.105, .180, 0), (-.070, .142, 0), (0, .126, 0), (.070, .142, 0), (.105, .180, 0)], [.012, .016, .018, .016, .012], .010, n=50, achata=((0, 0, 1), 2.1))]
    ap = f.barro(ap, .0022, it=2); add('apoio', ap, f.leve_de(ap, 300, .0036, angulo=66), 8, .010, peso=.9)
    # the chest: its box on four square feet, the painted sides, the hollow cornice, the arched lid with its two knobs
    w, d = ARC; cx('caixa', w, ARH, d, .004, 9, faces='xXzZ', peso=1.2); cx('pe-arca', .050, .075, .050, .003, 7, faces='xXzZ', peso=.5); P, C = f.perfil(('p', .0, 0), ('r', .0, .014, .5, 3), ('p', .002, .015), ('c', .028, .046, .55, 5), ('p', .028, .060), h=.0016)
    for n, L in (('corn', w + .056), ('corn2', d + .056)): a, l = (corrida(Q, Q * [0, 1] - [.03, 0], L, k) for Q, k in ((P, 150), (C, 2))); add(n, a, solto(l, 50), 10, .008, peso=1.1)
    t_ = np.linspace(0, PI / 2, 40); arco = lambda n: np.array([(( d / 2 + .024) * math.cos(a) ** .7, .012 + .115 * math.sin(a)) for a in np.linspace(0, PI / 2 * .999, n)]); A, B = (np.concatenate([[(d / 2 + .024, 0)], arco(n)]) for n in (60, 9)); a, l = (corrida(Q, Q * [-1, 1], w + .048, k) for Q, k in ((A, 200), (B, 2))); add('tampa', a, solto(l, 50), 11, .010, peso=1.1)
    K, C = f.perfil(('p', .001, 0), ('p', .010, 0), ('p', .009, .012), ('r', .022, .020, .5, 3), ('r', .001, .034, .5, 6), h=.0010); add('botao', f.torno(K, 90), f.torno_leve(C, 9, quina=50), 12, .006, peso=.8)
    pecas = list(p.values()); dens = f.empacota(pecas, tam, 4); M_ = _monta_cama(p); print('  densidade %.0f; %s' % (dens, {k: sum(len(q.leve.tri()) * len(q.vezes) for q in v) for k, v in M_.items()}), flush=True); return p, f.grava(pecas, tam, ('z',), ao_longe=.2, ao_perto=.015), dens


def _monta_cama(p):
    o = outra; T = lambda x, y, z, r=0.0, s=(1, 1, 1): mat(rot_y(r), (x, y, z)) @ np.diag([*s, 1]); q = PI / 2; r = {}
    for nome, w, pe, n in (('cama', .90, 'pe1', 1), ('cama-casal', 1.40, 'pe2', 2)):  # (the head at -z, by the wall; the footboard at +z)
        X = w / 2 - .035; k = (w - .10) / .80; r[nome] = [o(p['perna'], *[T(x, 0, z) for x in (-X, X) for z in (-.86, .86)]), o(p['barra'], T(X, .383, 0), T(-X, .383, 0, PI)), o(p['travessa'], *[T(0, .383, z, a, ((w - .07) / .40, 1, 1)) for z, a in ((-.92, PI), (.92, 0))]), o(p['lencol'], T(0, .430, -.02, 0, (k, 1, 1))), o(p['manta'], T(0, .468, .56, 0, ((w - .03) / .84, 1, 1))),
            o(p[pe], T(0, .413 + PEH / 2, .955)), o(p[pe + '-topo'], T(0, .413 + PEH + .012, .955)), o(p['apoio'], *([T(0, .462, -.72)] if n == 1 else [T(x, .462, -.72) for x in (-.32, .32)]))]
    w, d = ARC; y = .070; r['arca'] = [o(p['pe-arca'], *[T(x, .0375, z) for x in (-w / 2 + .03, w / 2 - .03) for z in (-d / 2 + .03, d / 2 - .03)]), o(p['caixa'], T(0, y + ARH / 2, 0)), o(p['corn'], T(0, y + ARH - .010, d / 2), T(0, y + ARH - .010, -d / 2, PI)), o(p['corn2'], T(w / 2, y + ARH - .010, 0, q), T(-w / 2, y + ARH - .010, 0, -q)), o(p['tampa'], T(0, y + ARH + .050, 0)), o(p['botao'], mat(rot_x(q), (0, y + ARH - .075, d / 2 - .002)), mat(rot_x(.30 * PI), (0, y + ARH + .118, .11)))]
    return r


@feito
def cama(tam=1024):
    p, m, dens = assado('cama', lambda: _cama(tam)); T = t.Tela(m, dens); P, N, I = T.P, T.NO, T.id; X, Y, Z = P[..., 0], P[..., 1], P[..., 2]; T.poe(t.madeira(T, (1, 0, 0), '#4a2b1a', '#1c0f08', rug=.32)); T.poe(t.madeira(T, (0, 1, 0), '#4a2b1a', '#1c0f08', rug=.32), I(1, 9)); T.poe(t.madeira(T, (0, 0, 1), '#4a2b1a', '#1c0f08', rug=.32), I(2)); ou = I(1) * (Y < .0452); T.poe(t.marfim(T), I(1) * passo(.0452, .0460, Y) * passo(.079, .077, Y + .10 * np.clip(Z - .01, -.02, .05))); ou = np.maximum(ou, I(1) * passo(.3375, .3425, Y))
    s = np.where(np.abs(N[..., 0]) > .7, Z, X); n = .030; k = np.floor(s / n + 100); dd = np.abs(s / n + 100 - k - .5) * n; bl = I(2) * (np.abs(N[..., 1]) < .4) * (np.abs(Y) < .0145) * (dd < .0125); T.poe(t.marfim(T), bl * (k % 2 == 0)); T.poe(t.tinta_terra(T, AZ, .4, .1, '#1c0f08'), bl * (k % 4 == 1)); T.poe(t.tinta_terra(T, VM, .4, .1, '#1c0f08'), bl * (k % 4 == 3)); ou = np.maximum(ou, I(2) * (np.abs(N[..., 1]) < .4) * (np.abs(np.abs(Y) - .0205) < .0022))
    # the linen, a fringe of colour at its sides; the wool folded at the feet, striped
    T.poe(t.pano(T, '#d8cdb2'), I(3)); T.poe(t.pano(T, '#7f2a1c'), I(4)); [T.poe(t.pano(T, c), I(4) * (np.abs(np.abs(Z) - z) < e)) for z, e, c in ((.150, .016, '#20366b'), (.118, .007, '#d3ad62'), (.060, .010, '#3a6b4a'), (.0, .020, '#d3ad62'), (.0, .010, '#20366b'))]
    for i, w, sd in ((5, PE1, 61), (6, PE2, 64)): F = painel_pe(w, sd); co = I(i) * (np.abs(N[..., 2]) > .7); T.poe(lida(F, np.where(Z > 0, X, -X) + w / 2, Y + PEH / 2), co)
    ou = np.maximum(ou, I(7) * (Y > -.05) * (np.abs(N[..., 1]) > -1) * ((P[..., 1] > .0) & (np.abs(X) > -1)) * (np.abs(Y) < .018)); T.poe(t.madeira(T, (1, 0, 0), '#6a3f22', '#24130a', rug=.30), I(8)); T.poe(t.marfim(T), I(8) * (Y > .112)); ou = np.maximum(ou, I(8) * (np.abs(Y - .070) < .010))
    F = painel_arca(ARC[0], 71); co = I(9) * (np.abs(N[..., 2]) > .7); T.poe(lida(F, np.where(Z > 0, X, -X) + ARC[0] / 2, Y + ARH / 2), co); F = painel_arca(ARC[1], 74); co = I(9) * (np.abs(N[..., 0]) > .7); T.poe(lida(F, np.where(X > 0, -Z, Z) + ARC[1] / 2, Y + ARH / 2), co)
    n = .0187; k = np.floor(X / n + 100); dd = np.abs(X / n + 100 - k - .5) * n; pe = I(10) * (Y > .0155) * (Y < .0445); T.poe(t.tinta_terra(T, GE, .55, .1, '#1c0f08'), pe)
    for j, cor in enumerate((AZ, VD, AZ, VM)): T.poe(t.tinta_terra(T, cor, .5, .12, '#1c0f08'), pe * (k % 4 == j) * (dd < .0078) * (Y < .0425))
    ou = np.maximum(ou, I(10) * ((Y < .0140) | (Y > .0455)))
    # the lid: a night of stars between two gilt lines, its ends plain
    L = ARC[0] + .048; fx = I(11) * (Y > .014) * (np.abs(N[..., 0]) < .5); T.poe(t.tinta_terra(T, '#1f3a72', .5, .12, '#1c0f08'), fx * (np.abs(X) < L / 2 - .030)); W = np.sign(Z) * (.235 - np.abs(Z)) + 0; e = .070; j = np.floor(Z / e + 50.5); cu = np.where(j % 2 == 0, 0, .5); i_ = np.floor(X / e + 50 + cu); u_ = (X / e + 50 + cu - i_ - .5) * e; v_ = (Z / e + 50.5 - j - .5) * e; a_ = np.arctan2(v_, u_); rr = np.hypot(u_, v_) / (.021 * (.52 + .48 * np.abs(np.cos(a_ * 2.5)) ** 3)); ou = np.maximum(ou, fx * (np.abs(X) < L / 2 - .045) * (rr < 1)); ou = np.maximum(ou, fx * (np.abs(np.abs(X) - L / 2 + .032) < .0045)); T.poe(t.marfim(T), I(12))
    T.suja('#1a1009', .55, .12, np.where(ou > .5, .25, 1)); T.gasta(.35, 1.2); T.poe(t.ouro(T, rug=.30, falha=.03), ou); tex = T.fim(ao=.92); guarda('cama', {'cama': dict(t=tex)}, {k: dict(lods=f.lods(v), anc=None) for k, v in _monta_cama(p).items()})


# ------------------------------ the stone grille of the high windows ------------------------------
def _grade(tam):
    p = {}; rs = np.random.default_rng(2); add = lambda n, a, l, id, **k: p.__setitem__(n, Peca(n, a.marca(z=0), l, id=id, gaiola=.010, modelo=n, **k)); tosco = lambda a, x, y: .0010 * np.sin(x * 61 + 3 * np.sin(y * 23)) * np.sin(y * 47 + 2 * np.sin(x * 31))
    # a bar: its two faces narrow, its sides splayed so that the light spreads
    sec = np.array([(.030, .050), (.022, .056), (-.022, .056), (-.030, .050), (-.030, -.050), (-.022, -.056), (.022, -.056), (.030, -.050)])
    def barra(h, n, det): y = np.linspace(-h / 2, h / 2, n); q = sec if not det else f.reparte(np.concatenate([sec, sec[:1]]), 90)[:-1]; m = f.varre(q[:, ::-1] * [1, 1], np.stack([0 * y, y, 0 * y], 1), up=(0, 0, 1), tampas=not det); m.F = m.F[:, ::-1] if (m.normais() * m.V * [1, 0, 1]).sum() < 0 else m.F; return m
    for nome, h in (('barra', 1.12), ('barra2', .62)): a = barra(h, 220, True); a = a.desloca(.0006 * np.sin(a.V[:, 1] * 70 + 4 * np.sin(a.V[:, 0] * 90)) * np.sin(a.V[:, 2] * 80 + a.V[:, 1] * 19)); l = barra(h, 2, False); add(nome, a, solto(l, 30), 1, peso=.8)
    add('ombreira', f.caixa_alta(.10, 1.40, .12, .006, .006, tosco), f.caixa(.10, 1.40, .12, .006, faces='xXzZ'), 2, peso=.9); add('ombreira2', f.caixa_alta(.10, .80, .12, .006, .006, tosco), f.caixa(.10, .80, .12, .006, faces='xXzZ'), 2, peso=.9); add('soleira', f.caixa_alta(1.0, .10, .13, .006, .006, tosco), f.caixa(1.0, .10, .13, .006), 3); add('trave', f.caixa_alta(.80, .08, .10, .006, .006, tosco), f.caixa(.80, .08, .10, .006, faces='yYzZ'), 1)
    P, C = f.perfil(('p', .060, 0), ('p', .060, .028), ('r', .060, .058, .55, 4), ('p', .058, .060), ('p', .059, .072), ('c', .098, .150, .55, 6), ('p', .098, .200), h=.0024); a, l = (corrida(Q, Q * [0, 1] - [.060, 0], 1.0, n) for Q, n in ((P, 300), (C, 2)))
    add('cornija', a, solto(l, 50), 4, peso=1.2); pecas = list(p.values()); dens = f.empacota(pecas, tam, 4); print('  densidade %.0f' % dens, flush=True); return p, f.grava(pecas, tam, ('z',), ao_longe=.12, ao_perto=.015), dens


@feito
def grade(tam=512):
    p, m, dens = assado('grade', lambda: _grade(tam)); T = t.Tela(m, dens); P, N, I = T.P, T.NO, T.id; X, Y, Z = P[..., 0], P[..., 1], P[..., 2]; T.poe(t.pedra(T, COR['calcario'], '#c2a97c', .13, .80, .0014)); T.suja('#6a5232', .55, .1); T.gasta(.5, 1.18); n = .0625; k = np.floor(X / n + 100); d = np.abs(X / n + 100 - k - .5) * n; fr = I(4) * (np.abs(N[..., 0]) < .5) * (Z > .02); pe = fr * (Y > .073) * (Y < .1505); T.poe(t.tinta_terra(T, GE, .75, .35, COR['calcario']), pe)
    for j, cor in enumerate((AZ, VD, AZ, VM)): T.poe(t.tinta_terra(T, cor, .72, .42, COR['calcario']), pe * (k % 4 == j) * (d < .0262) * (Y < .1440))
    T.poe(t.tinta_terra(T, OC, .7, .4, COR['calcario']), fr * (Y > .028) * (Y < .0585)); T.poe(t.tinta_terra(T, VM, .7, .4, COR['calcario']), fr * (Y > .028) * (Y < .0585) * (((X + (Y - .03) * .5) % .10) < .022)); T.poe(t.tinta_terra(T, VM, .75, .45, COR['calcario']), I(2) * (N[..., 2] > .7) * (np.abs(np.abs(X) - .034) < .005) + I(3) * (N[..., 2] > .7) * (np.abs(Y - .030) < .005)); tex = T.fim(ao=.95)
    o = outra; Tr = lambda x, y, z=0.0: mat(np.eye(3), (x, y, z)); XB = [-.4 + .8 * (j + 1) / 8 for j in range(7)]
    g1 = [o(p['barra'], *[Tr(x, .100 + .560) for x in XB]), o(p['ombreira'], Tr(-.45, .70), Tr(.45, .70)), o(p['soleira'], Tr(0, .05, .005)), o(p['trave'], Tr(0, 1.260)), o(p['barra2'], *[Tr(x, 1.300 + .05) @ np.diag([1, .1613, 1, 1]) for x in XB]), o(p['cornija'], Tr(0, 1.400))]
    g2 = [o(p['barra2'], *[Tr(x, .100 + .310) for x in XB]), o(p['ombreira2'], Tr(-.45, .40), Tr(.45, .40)), o(p['soleira'], Tr(0, .05, .005)), o(p['trave'], Tr(0, .760)), o(p['cornija'], Tr(0, .800))]
    guarda('grade', dict(grade=dict(t=tex)), {'grade': dict(lods=f.lods(g1), anc=None), 'grade-quadrada': dict(lods=f.lods(g2), anc=None)})


# (each set's weight in the file: its colour, its relief, its shades; and how much of the relief's finest grain goes)
Q = dict(chacal=(dict(a=62, n=36, o=50), .62), fogos=(dict(a=60, n=44, o=58), .35), mesa=(dict(a=62, n=45, o=58), .30), assentos=(dict(a=60, n=45, o=58), .30), grade=(dict(a=58, n=56, o=56), .40), cama=(dict(a=58, n=48, o=58), .30), porta=(dict(a=78, n=46, o=56), .30))


def pacote(grava_):
    """js/nobre-egipcio-4.js from what the draft folder has: every picture in WebP (the relief and the shades weigh a third of what they did)."""
    from pacote import Pacote
    P = Pacote('egipcio'); A.relevo = {n: q[1] for n, q in Q.items()}
    for s in FEITO:
        d = A.abre(s)
        for n, x in d['tex'].items(): k = P.tex(n, *A.leva(n, *x['t']), heroi=n in A.herois, q=Q[n][0], leve=True); print(n, k['w'], k['h'], {c: '%.0f KB' % (len(k[c]) / 1024) for c in 'ano'})
        for n, x in d['modelos'].items(): P.modelo(n, s, x['lods'], x.get('anc'))
    P.grava(sufixo='-4', pasta=None if grava_ else RASC)


def ver(s, vistas=None, **kw):
    import ver as w; d = A.abre(s); a, n, o = next(iter(d['tex'].values()))['t']
    for k, x in d['modelos'].items(): fo = os.path.join(RASC, 'ver-%s.png' % k); V = np.asarray(x['lods'][0][0]); print(k, [len(q[3]) for q in x['lods']], V.min(0).round(3), V.max(0).round(3), '%.0f s' % w.folha(fo, x['lods'][0], a, n, o, vistas=VISTAS_.get(k, ((25, 12, 1), (90, 8, 1), (200, 14, 1))), perto=PERTO.get(k), lado=640, colunas=3, legenda=k, **kw), flush=True)


VISTAS_, PERTO = {'folha-dentro': ((0, 0, 1.5), (35, 5, 1.2)), 'estatua': ((28, 10, 1.15), (90, 6, 1.1), (205, 16, 1.1))}, {'folha-dentro': [((.6, 1.9, 0), 1.6, 0, 0), ((.55, .62, 0), 1.5, 0, 0), ((1.0, 1.24, 0), .8, 25, 8)], 'banco-corte': [((.6, .25, 0), 1.1, 30, 18), ((.86, .15, .17), .45, 40, 8), ((0, .25, 0), 2.6, 25, 14)], 'mesa-conselho': [((1.8, .35, .2), 1.5, 30, 8), ((1.9, .76, .2), 1.5, 15, 45), ((1.8, .52, .3), .55, 20, 5), ((0, .4, 0), 6.0, 25, 10)], 'braseiro': [((0, .95, 0), .9, 20, 28), ((0, .3, 0), .8, 20, 12)], 'lampadario': [((0, 1.45, 0), .6, 20, 12), ((0, .2, 0), .7, 20, 25)], 'leque': [((0, 1.95, 0), 1.4, 12, 2)], 'cadeira-alta': [((0, .9, -.2), 1.1, 0, 5), ((.24, .15, .23), .5, 40, 8)], 'estatua': [((0, 1.55, .50), .9, 30, 5), ((0, 1.50, .45), .95, 90, 4), ((.1, .45, .7), 1.1, 25, 10)]}
if __name__ == '__main__':
    a = sys.argv[1:]
    for s in FEITO:
        if s in a: t0 = time.time(); FEITO[s](); print('%s: %.0f s' % (s, time.time() - t0), flush=True)
        if s in a and 'ver' in a: ver(s)
    if 'pacote' in a: pacote('--grava' in a)
