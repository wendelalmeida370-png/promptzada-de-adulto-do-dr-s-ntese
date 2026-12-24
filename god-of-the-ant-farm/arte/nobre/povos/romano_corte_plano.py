# romano_corte_plano: the flat art of the Roman palace as it is lived in (group 'corte', js/nobre-romano-corte-2.js) — the painter's hand.
#   chao-da-festa   the floor a joker of a mosaicist left "unswept": what fell from the tables, each with its shadow, and a mouse; an ivy border
#   negro           the black wall of the study: a golden candelabrum that carries a small seascape, swans on a cornice thin as thread
#   negro-lado      the narrow panel between; vista-porto, vista-bosque: two more landscapes, to hang over the one of 'negro'
#   mascaras        the strip of the feast: garlands, the theatre's masks, tambourines, flutes
#   silhar          the strong room's ashlar, its blocks tied with iron cramps
#
#   NOBRE_RASCUNHO=/tmp/x VENV/bin/python arte/nobre/povos/romano_corte_plano.py chao-da-festa      (NOBRE_ESCALA=.5: a draft)
#   … --pesa | --grava
import os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); sys.path.insert(0, os.path.dirname(AQUI))
from romano_plano import *
from romano_plano import _janela
from cores import ROMANO
import mosaico as ms

of = Oficina('romano', MARMORE, '#a59a90', '#d6cab9', PORF, OURO, OURO_ASP, L_FAIXA, grupo='corte'); of.colunas = PX(2048)
pi, cos, sin = np.pi, np.cos, np.sin
LUZ = np.array([-.52, .58, .63]); LUZ /= np.linalg.norm(LUZ)                        # (one light for every picture: from above, from the left)
curva = lambda pts, n=10, f=True: mo.curva(pts, n, f)
bola = lambda x, y, r, n=28: np.stack([x + r * cos(np.linspace(0, 2 * pi, n, endpoint=False)), y + r * sin(np.linspace(0, 2 * pi, n, endpoint=False))], 1)


class Lugar:
    """Where a thing lies: its own frame (metres) → the sheet's. L(P) takes points there; L.inv(X, Y) brings the sheet's points back."""
    def __init__(s, x, y, g=0., k=1., vira=False): s.x, s.y, s.g, s.k, s.v = x, y, g, k, -1. if vira else 1.
    def __call__(s, P): P = np.atleast_2d(np.asarray(P, float)) * [s.v * s.k, s.k]; c, q = cos(s.g), sin(s.g); return np.stack([P[:, 0] * c - P[:, 1] * q + s.x, P[:, 0] * q + P[:, 1] * c + s.y], 1)
    def inv(s, X, Y): c, q = cos(s.g), sin(s.g); X, Y = X - s.x, Y - s.y; return (X * c + Y * q) * s.v / s.k, (Y * c - X * q) / s.k
    def em(s, x, y, g=0., k=1.): p = s([(x, y)])[0]; L = Lugar(p[0], p[1], s.g + s.v * g, s.k * k); L.v = s.v; return L


def rampa(tons, v):
    """The tones of one matter, from its shadow to its light, read at v (0..1)."""
    T = np.array([hexa(t) for t in tons]); x = np.linspace(0, 1, len(T)); return lin(np.stack([np.interp(v, x, T[:, i]) for i in range(3)], -1)).astype(np.float32)


def vol(F, P, tons, larg=.02, alto=None, jeito='redondo', nervo=(), corte=.5, mod=None, asp=.5, metal=0, base=0., sombra=.45, fresta=.002, relevo=1., pinc=.5, plano=.50):
    """A thing painted round: P its outline, tons its colours from shadow to light, larg the width of its shoulder, alto how round. The light falls
    on the shape itself (its slope against LUZ), the furrows of nervo cut it, mod(X, Y) moves the tone. plano: the tone where it faces us."""
    P = np.asarray(P, float); g = fresta * 2.5 + 2 / F.px; q = _janela(F, P[:, 0].min() - g, P[:, 1].min() - g, P[:, 0].max() + g, P[:, 1].max() + g)
    if q is None: return
    J, I = q; h, w = len(J), len(I); s = skia.Surface(w, h); cv = s.getCanvas(); T = lambda A: np.stack([np.asarray(A, float)[:, 0] * F.px - I[0], F.ny - np.asarray(A, float)[:, 1] * F.py - J[0]], 1); le = lambda: s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., 0].astype(np.float32) / 255
    cv.clear(skia.ColorBLACK); cv.drawPath(mo.via(T(P), True), tinta()); a = le(); b = a > .5
    if not b.any(): return
    d = nd.distance_transform_edt(np.pad(b, 1))[1:-1, 1:-1] / F.px; larg = min(larg, d.max() * 1.02); t = np.clip(d / larg, 0, 1); alto = alto or larg * .8
    S = dict(redondo=lambda: np.sqrt(np.maximum(1 - (1 - t) ** 2, 0)), chanfro=lambda: t, reto=lambda: b * 1., folha=lambda: .3 + .7 * np.sin(t * pi / 2), concha=lambda: 1 - .8 * np.sin(t * pi / 2))[jeito]()
    if nervo: cv.clear(skia.ColorBLACK); [cv.drawPath(mo.via(T(mo_fita(L, wl)), True), tinta()) for L, wl in nervo]; v = nd.gaussian_filter(le(), max(.5, .0007 * F.px)); S = S - v * corte
    H = nd.gaussian_filter(S * alto, max(.6, larg * F.px * .10)); gy, gx = np.gradient(H * F.px); n = 1 / np.sqrt(1 + gx * gx + gy * gy); l = (-gx * LUZ[0] + gy * LUZ[1] + LUZ[2]) * n
    tom = plano + (l - LUZ[2]) * np.where(l > LUZ[2], (1 - plano) / (1 - LUZ[2]), plano / (LUZ[2] + .30)); X, Y = (I[None] + .5) / F.px * np.ones((h, 1)), (F.ny - J - .5)[:, None] / F.py * np.ones((1, w))
    mac = getattr(F, 'macio', 1.); tom = plano + .02 + (tom - plano) * mac
    if nervo: tom = tom - v * .30
    if mod is not None: tom = tom + mod(X, Y)
    ix = np.ix_(J % F.ny, I % F.nx); tom = tom + F.brocha[ix] * (.10 + .16 * (1 - mac)) * pinc + F.dado.normal(0, .05 * (1 - mac)); col = rampa(tons, np.clip(tom, 0, 1)); roda = np.clip(nd.gaussian_filter(a, fresta * F.px) * 2, 0, 1) * (1 - a) * sombra; c = F.c[ix] * (1 - roda)[..., None]
    F.c[ix] = c + (col - c) * a[..., None]; B = base(X, Y) if callable(base) else base; F.z[ix] = np.where(b, B + S * alto * relevo, F.z[ix]); F.m[ix] = np.where(b, metal, F.m[ix]); F.r[ix] = np.where(b, asp, F.r[ix]); F.U[ix] = np.maximum(F.U[ix], a)
    if hasattr(F, 'fio'): F.fio[ix] |= b & ~nd.binary_erosion(b)


def pronta(F):
    """A sheet made ready for the brush: what covers it, and the brush's own grain, two ways crossed."""
    talha(F); r = np.random.default_rng(F.seed + 9).standard_normal((F.ny, F.nx)).astype(np.float32); m_ = ('wrap' if F.em_y else 'reflect', 'wrap' if F.em_x else 'reflect'); a, b = (nd.gaussian_filter(r[::q, ::q], (max(.8, y * F.py), max(.8, x * F.px)), mode=m_)[::q, ::q] for q, y, x in ((1, .0030, .0075), (-1, .0065, .0030))); F.brocha = np.clip(a / (a.std() + 1e-9) * .32 + b / (b.std() + 1e-9) * .32, -1, 1); return F


def fio_(F, L, w, tons, **k): vol(F, mo_fita(L, w), tons, larg=np.max(w) * .5, **k)


# ------------------------------ the unswept floor: each thing in its own frame, a little larger than life ------------------------------
def concha(F, L, tons=('#8a4a42', '#c98672', '#e9c4a8', '#f6e8d4'), R=.062):
    """A scallop: the ears, the fan with its ribs, a paler hem, two bands of its growth."""
    vol(F, L(curva([(-.032, -.012), (.032, -.012), (.022, .012), (-.022, .012)], 4)), tons, .008); n = 9; a = np.linspace(-1.12, 1.12, n * 2 + 1); r = np.array([1.0 if i % 2 else .945 for i in range(len(a))]) * R * 1.45 * (1 - .10 * np.abs(a) ** 2); Q = np.stack([sin(a) * r, cos(a) * r - .008], 1); P = np.concatenate([[(0, -.016)], Q])
    def mod(X, Y): x, y = L.inv(X, Y); q = np.hypot(x, y + .008) / (R * 1.45); A = np.arctan2(x, y + .008); return .24 * cos(A * n / 1.12 * pi) * np.clip(q * 1.6, 0, 1) - .20 * np.exp(-((q - .48) / .045) ** 2) - .15 * np.exp(-((q - .72) / .035) ** 2) + .10
    vol(F, L(P), tons, .03, .012, mod=mod)

def buzio(F, L, tons=('#6d4630', '#b98654', '#e3c494', '#f7ead0')):
    """A whelk: the spire in its turns, the great body, the dark mouth with its rose lip."""
    for i in range(5): u = i / 5; x = -.075 + .017 * i; r = .010 + .0075 * i; vol(F, L(curva([(x - .010, 0), (x, r), (x + .012, r * 1.05), (x + .018, 0), (x + .012, -r * 1.05), (x, -r)], 6)), tons, r, r)
    B = curva([(.000, .040), (.030, .047), (.062, .030), (.098, -.006), (.112, -.022), (.092, -.028), (.050, -.040), (.012, -.042), (-.008, -.020), (-.010, .020)], 8)
    vol(F, L(B), tons, .036, .034, nervo=[(L(curva([(.004 + q, .040 - q * .3), (.018 + q, .004), (.008 + q, -.036)], 8, False)), .0022 * L.k) for q in (.004, .020)], mod=lambda X, Y: -.16 * (sin(L.inv(X, Y)[0] * 420 + L.inv(X, Y)[1] * 90) > .55))
    vol(F, L(curva([(.030, -.004), (.058, .002), (.092, -.014), (.106, -.021), (.080, -.026), (.046, -.030), (.028, -.022)], 8)), ('#a85a4c', '#d99680', '#f2cdb4'), .010); vol(F, L(curva([(.040, -.009), (.064, -.006), (.088, -.017), (.060, -.022), (.042, -.020)], 8)), ('#2e1613', '#5a2a22', '#7c4034'), .010, jeito='concha')

def mexilhao(F, L):
    """A mussel left open: one valve its blue-black back, the other its pearl."""
    for g, dentro in ((.55, 1), (-.35, 0)):
        l = L.em(0, 0, g); P = l(curva([(0, 0), (.018, .012), (.055, .024), (.092, .018), (.104, -.002), (.080, -.018), (.040, -.014), (.012, -.008)], 8))
        if dentro: vol(F, P, ('#3a4258', '#8f9db0', '#dfe3e2'), .006); vol(F, l(curva([(.012, 0), (.055, .017), (.092, .010), (.092, -.004), (.045, -.009)], 8)), ('#7f8ba4', '#b9c3cf', '#f1ece4'), .014, jeito='concha')
        else: vol(F, P, ('#12141f', '#262c44', '#4d5a80', '#a3b0c8'), .020, .018, nervo=[(l(curva([(.022 * q + .01, .010 * q), (.05 * q + .02, .002), (.030 * q + .012, -.010 * q)], 6, False)), .0018) for q in (.8, 1.2)])

def espinha(F, L):
    """A fish picked clean: the head, the spine with its ribs, the tail."""
    O = ('#7d6448', '#bda37c', '#e6d6b4', '#f8f0dc'); E = curva([(-.075, 0), (-.02, .006), (.05, .004), (.112, -.004)], 10, False)
    for i in range(8):
        x = -.064 + .0205 * i; y = np.interp(x, E[:, 0], E[:, 1]); l = .050 * sin(pi * (.24 + .094 * i)) ** .8 + .004
        for s in (1, -1): fio_(F, L(curva([(x, y), (x + l * .34, y + s * l * .72), (x + l * .80, y + s * l * 1.0)], 5, False)), np.array([.0084, .0072, .0050]) * L.k, O)
    fio_(F, L(E), .0085 * L.k, O); [vol(F, L(bola(-.064 + .0205 * i, np.interp(-.064 + .0205 * i, E[:, 0], E[:, 1]), .0070, 12)), O, .007) for i in range(9)]
    vol(F, L(curva([(.108, -.003), (.128, .014), (.158, .040), (.146, .006), (.150, -.004), (.160, -.040), (.128, -.018)], 6)), ('#6a5a4c', '#a08d72', '#d9c7a2'), .010, nervo=[(L([(.115, -.003), (.148, s * .026)]), .002 * L.k) for s in (1, .3, -.4, -1)])
    vol(F, L(curva([(-.072, .030), (-.066, .004), (-.074, -.026), (-.105, -.022), (-.140, -.004), (-.146, .006), (-.118, .024)], 8)), ('#54606a', '#8b9a9c', '#c3cbc0', '#f1ecd9'), .022, nervo=[(L(curva([(-.086, .024), (-.094, .004), (-.088, -.020)], 6, False)), .003 * L.k), (L([(-.146, .002), (-.124, -.006)]), .003 * L.k)])
    vol(F, L(bola(-.115, .009, .0098)), ('#d8c9a0', '#f4ead0'), .004); vol(F, L(bola(-.115, .009, .0056)), ('#120f0e', '#2a2320'), .004)

def cerejas(F, L, folha=1):
    for (x, y), C in (((-.026, -.030), [(-.026, -.016), (-.020, .018), (.006, .052)]), ((.024, -.036), [(.024, -.020), (.022, .014), (.006, .052)])):
        fio_(F, L(curva(C, 8, False)), np.array([.0052, .0050, .0068]) * L.k, ('#4a4a26', '#7f8a44', '#b5bb74')); vol(F, L(curva([(x - .021, y), (x - .013, y + .018), (x, y + .015), (x + .013, y + .018), (x + .021, y), (x + .012, y - .018), (x - .012, y - .018)], 6)), ('#3f0c14', '#8c1c24', '#c93f36', '#ee8a6c'), .021, .021)
        vol(F, L(bola(x - .009, y + .007, .0045, 12)), ('#f3c6ae', '#fff0e0'), .004, sombra=0)
    if folha: vol(F, L(curva([(.006, .052), (.026, .070), (.056, .070), (.074, .056), (.048, .046), (.022, .044)], 8)), ('#31431f', '#5c7a3a', '#94ab5c', '#c8d08c'), .012, nervo=[(L([(.006, .052), (.070, .057)]), .0024 * L.k)])

def garra(F, L):
    """A crab's claw: the arm, the hand, the two fingers with their teeth, dark at the tips."""
    T = ('#6a1f14', '#b5432a', '#e07f4e', '#f8c79a'); vol(F, L(curva([(-.096, -.030), (-.072, -.016), (-.046, -.012), (-.044, -.032), (-.070, -.044), (-.092, -.046)], 7)), T, .016, .014)
    vol(F, L(curva([(.022, -.012), (.052, -.030), (.086, -.026), (.112, .000), (.094, -.004), (.074, -.008), (.050, -.004), (.026, .008)], 8)), T, .014, .013); P = curva([(-.054, -.030), (-.030, -.044), (.006, -.040), (.030, -.016), (.036, .008), (.064, .012), (.092, .012), (.120, .004), (.100, .032), (.062, .044), (.010, .042), (-.032, .024), (-.056, -.006)], 8)
    vol(F, L(P), T, .030, .024, mod=lambda X, Y: -.22 * (np.hypot(L.inv(X, Y)[0] % .021 - .0105, L.inv(X, Y)[1] % .019 - .0095) < .0034) - .45 * np.clip((L.inv(X, Y)[0] - .092) / .02, 0, 1)); [vol(F, L(bola(x, y, .0046, 10)), ('#c9a884', '#f6e6cc'), .004) for x, y in ((.050, .009), (.064, .009), (.078, .009), (.058, -.004), (.074, -.006))]

def noz(F, L, aberta=0):
    C = ('#4a2e1a', '#96683a', '#cf9f62', '#efd2a0'); P = L(curva([(-.040, .002), (-.026, .026), (.004, .031), (.032, .022), (.042, 0), (.030, -.024), (0, -.030), (-.028, -.024)], 8))
    if not aberta: vol(F, P, C, .032, .030, nervo=[(L(curva([(-.040, 0), (-.012, -.006), (.018, .005), (.042, 0)], 6, False)), .0036 * L.k)] + [(L(curva([(x, y), (x + .009, y + .005 * s), (x + .017, y)], 5, False)), .0024 * L.k) for x, y, s in ((-.026, .012, 1), (-.004, .017, -1), (.014, .013, 1), (-.024, -.013, -1), (-.002, -.016, 1), (.016, -.012, -1))])
    else:
        vol(F, P, C, .007); vol(F, L(curva([(-.032, 0), (-.020, .019), (.004, .023), (.026, .016), (.034, 0), (.024, -.017), (0, -.022), (-.022, -.017)], 8)), ('#3f2616', '#74502e', '#a27a4c'), .010, jeito='concha')
        for s in (1, -1): vol(F, L(curva([(-.026, s * .004), (-.018, s * .016), (-.006, s * .012), (.006, s * .019), (.018, s * .012), (.027, s * .004), (.010, s * .002)], 6)), ('#8a5a34', '#cfa06a', '#f0d6a8'), .009, .010, nervo=[(L(curva([(-.018, s * .010), (-.004, s * .006), (.010, s * .012), (.020, s * .007)], 5, False)), .002 * L.k)])

def pe_de_galinha(F, L):
    """The foot of the hen that was dinner: the shank in its scales, three toes and a spur, the claws."""
    T = ('#7d5218', '#c98c2e', '#efc25c', '#fbe6a4'); U = ('#2c211a', '#6b5644', '#a89078')
    for a, l, q in ((.62, .078, .010), (0., .092, .0), (-.62, .078, -.010), (2.75, .040, .006)):
        D = curva([(.020, q * .5), (.020 + l * .5 * cos(a), l * .56 * sin(a)), (.020 + l * cos(a) * .96, l * .86 * sin(a))], 8, False); fio_(F, L(D), np.array([.0145, .0125, .0090]) * L.k, T, nervo=[(L([p + (-d[1], d[0]), p - (-d[1], d[0])]), .0018 * L.k) for p, d in ((D[i], (D[i + 1] - D[i - 1]) / np.linalg.norm(D[i + 1] - D[i - 1]) * .007) for i in range(2, len(D) - 2, 2))])
        e = D[-1]; u = (D[-1] - D[-3]); u = u / np.linalg.norm(u); fio_(F, L([e - u * .002, e + u * .010, e + u * .019 + np.array([u[1], -u[0]]) * .004]), np.array([.0085, .0060, .002]) * L.k, U)
    vol(F, L(curva([(-.100, -.014), (-.098, .014), (-.060, .010), (0, .008), (.028, .012), (.030, -.012), (0, -.009), (-.060, -.010)], 6)), T, .010, .010, nervo=[(L([(x, -.009), (x + .004, 0), (x, .009)]), .002 * L.k) for x in np.arange(-.088, .012, .0125)]); vol(F, L(curva([(-.112, -.012), (-.112, .012), (-.094, .013), (-.092, -.013)], 5)), ('#8a5048', '#d9a892', '#f4e4d0'), .008)

def folha_vide(F, l, R, tons):
    """A vine's leaf: five lobes, the dark bays between, its veins from the stalk."""
    pts = []
    for a, r in ((-2.55, .50), (-2.2, .72), (-1.78, .62), (-1.62, .46), (-1.25, .92), (-.92, .80), (-.62, .50), (-.30, .86), (0, 1.06), (.30, .86), (.62, .50), (.92, .80), (1.25, .92), (1.62, .46), (1.78, .62), (2.2, .72), (2.55, .50)): pts.append((sin(a) * r * R, cos(a) * r * R + R * .25))
    P = np.array(curva([(0, -.02 * R)] + pts, 4)); vol(F, l(P), tons, R * .24, R * .12, nervo=[(l([(0, 0), (sin(a) * R * r, cos(a) * R * r + R * .25)]), np.array([.055, .02]) * R * l.k) for a, r in ((0, .92), (.92, .66), (-.92, .66), (2.1, .5), (-2.1, .5))])

def sarmento(F, L):
    """A shoot of the vine: the cane, its leaves, a tendril, the stalk of a bunch with the last grapes on it."""
    C = curva([(-.17, -.03), (-.08, .012), (.02, .000), (.11, .040), (.18, .030)], 12, False); V = [('#2c3d1c', '#587238', '#91a656', '#c9cf88'), ('#5a3a18', '#9a6a2c', '#cf9f4c', '#ecd08c')]; M_ = ('#4a2f1c', '#87603a', '#c39c68')
    e = mo.espiral(.225, .046, .004, .024, 2.6, 1.5, 40); fio_(F, L(np.vstack([curva([(.18, .030), (.20, .022)], 3, False), e[::-1]])), .0042 * L.k, ('#56642c', '#93a154', '#ccd08c')); fio_(F, L(C), np.array([.0125, .0105, .0095, .0080, .0060]) * L.k, M_, nervo=[(L(C[8:20] + [0, .001]), .002 * L.k)])
    [fio_(F, L(curva([a, b], 4, False)), .006 * L.k, M_) for a, b in (((-.08, .012), (-.090, .042)), ((.075, .024), (.092, -.016)), ((-.02, .004), (-.012, -.030)))]; folha_vide(F, L.em(-.092, .046, .25), .062, V[0]); folha_vide(F, L.em(.096, -.020, -2.7), .052, V[1])
    for i, (x, y) in enumerate(((-.004, -.040), (-.020, -.048), (.006, -.058), (-.012, -.066), (-.026, -.070), (-.004, -.082), (-.016, -.090))): vol(F, L(bola(x, y, .0125, 16)), ('#2a1230', '#5a2a58', '#8e5a8a', '#d9b8cc'), .0125, .012)

def ourico(F, L):
    """A sea urchin's empty shell: ten bands of knobs that meet at the crown."""
    def mod(X, Y): x, y = L.inv(X, Y); r, a = np.hypot(x, y) / .046, np.arctan2(y, x); return .20 * cos(a * 10) * np.clip(r * 2, 0, 1) - .30 * (r < .15) + .22 * (cos(r * 24) > .4) * (np.abs(cos(a * 5)) > .80)
    for i in range(20): a = i * pi / 10 + .1; fio_(F, L([(.040 * cos(a), .040 * sin(a)), (.064 * cos(a + .05), .064 * sin(a + .05))]), np.array([.0062, .0022]) * L.k, ('#2f1a34', '#5f3a62', '#a07a9c'))
    vol(F, L(bola(0, 0, .046, 40)), ('#3a1a3a', '#7d4a74', '#c08aa8', '#f0d2d4'), .046, .036, mod=mod)

def figo(F, L):
    """Half a fig: the dark skin, the white of it, the red heart with its seeds."""
    P = curva([(0, .052), (.012, .030), (.032, .006), (.036, -.020), (.018, -.040), (-.018, -.040), (-.036, -.020), (-.032, .006), (-.012, .030)], 7); fio_(F, L([(0, .046), (.004, .066)]), .009 * L.k, ('#4a4a26', '#8a8a4c')); vol(F, L(P), ('#24122a', '#54305a', '#8a6088'), .008); vol(F, L(P * .82 - [0, .004]), ('#b9a878', '#e9dcb4', '#f8f0d4'), .006); vol(F, L(P * .60 - [0, .008]), ('#6a1c22', '#b5443c', '#df8468'), .016, jeito='concha', mod=lambda X, Y: .5 * (sin(L.inv(X, Y)[0] * 900) * sin(L.inv(X, Y)[1] * 860) > .62))

def camarao(F, L):
    T = ('#8a3420', '#d0694a', '#f0a884', '#fce0c8'); C = curva([(-.066, .012), (-.030, .034), (.016, .034), (.050, .006), (.052, -.030)], 10, False); [fio_(F, L(curva([(-.060, .016), (-.10, .034 + .02 * i), (-.150, .020 + .05 * i)], 8, False)), .0032 * L.k, T) for i in (0, 1)]
    [fio_(F, L(curva([(x, y), (x - .006, y - .020), (x + .004, y - .032)], 5, False)), .0044 * L.k, T) for x, y in ((-.034, .016), (-.018, .018), (-.002, .018), (.012, .014), (.024, .006))]
    [fio_(F, L([(.052, -.028), (.052 + x, -.060)]), np.array([.010, .016]) * L.k, T) for x in (-.020, -.004, .013)]; k = len(C); D = np.gradient(C, axis=0); D /= np.linalg.norm(D, axis=1)[:, None]; fio_(F, L(C), np.array([.020, .032, .030, .022, .012]) * L.k, T, nervo=[(L([C[i] + np.array([-D[i][1], D[i][0]]) * .016, C[i] + D[i] * .004, C[i] - np.array([-D[i][1], D[i][0]]) * .016]), .0026 * L.k) for i in range(8, k - 2, 5)])
    vol(F, L(bola(-.052, .022, .0052, 12)), ('#0e0c0c', '#2a2424'), .004)

def caracol(F, L):
    T = ('#5a4028', '#a88454', '#ddc08c', '#f6e8c4'); vol(F, L(curva([(-.040, -.018), (-.018, -.034), (.022, -.032), (.040, -.004), (.026, .028), (-.010, .036), (-.036, .014)], 8)), T, .034, .030, nervo=[(L(mo.espiral(.002, .002, .003, .033, .2, 2.3, 60)), .0046 * L.k)], corte=.7, mod=lambda X, Y: -.18 * (sin(np.arctan2(L.inv(X, Y)[1], L.inv(X, Y)[0]) * 9 + np.hypot(*L.inv(X, Y)) * 160) > .6)); vol(F, L(curva([(-.040, -.018), (-.022, -.020), (-.010, -.034), (-.030, -.036)], 6)), ('#3a261a', '#74553a'), .008, jeito='concha')

def louro_(F, L, tons=('#2c3d24', '#56703e', '#8ba262', '#c6cf94')):
    vol(F, L(curva([(-.058, 0), (-.020, .017), (.022, .017), (.062, 0), (.022, -.016), (-.020, -.017)], 8)), tons, .014, .008, nervo=[(L([(-.062, 0), (.056, 0)]), .003 * L.k)] + [(L([(x, 0), (x + .014, s * .013)]), .0018 * L.k) for x in (-.034, -.012, .010, .030) for s in (1, -1)]); fio_(F, L([(-.078, -.004), (-.054, 0)]), .005 * L.k, ('#5a4a28', '#a08a50'))

def casca(F, L):
    """A curl of peel, the knife's last: the yellow outside, the white of its back where it turns."""
    C = curva([(-.056, .020), (-.030, .044), (.010, .038), (.030, .008), (.010, -.020), (-.020, -.016), (-.024, .006), (.000, .014)], 9, False); fio_(F, L(curva([(.000, .014), (.036, .000), (.062, -.030), (.046, -.052)], 9, False)), np.array([.014, .018, .015, .004]) * L.k, ('#a88c5c', '#e6d6a8', '#fbf4dc')); fio_(F, L(C), np.array([.004, .014, .018, .018, .017, .016, .015, .014]) * L.k, ('#8a5a14', '#d09a2c', '#efc858', '#fbe8a0'), nervo=[(L(C[6:-6]), .0026 * L.k)])

def osso(F, L):
    """A drumstick, not quite finished."""
    O = ('#8a7454', '#cbb48c', '#efe2c4', '#fdf8ea'); vol(F, L(curva([(-.088, .010), (-.100, .002), (-.090, -.012), (-.070, -.007), (-.030, -.006), (-.030, .006), (-.070, .006), (-.080, .015)], 6)), O, .008); vol(F, L(curva([(-.046, 0), (-.026, .016), (.004, .030), (.040, .030), (.062, .008), (.052, -.020), (.016, -.030), (-.020, -.018)], 8)), ('#4a2412', '#94552a', '#cf9352', '#f0cf94'), .028, .026, nervo=[(L(curva([(-.026, .004), (.010, .014), (.040, .012)], 6, False)), .003 * L.k), (L(curva([(-.012, -.008), (.018, -.010), (.036, -.004)], 6, False)), .0026 * L.k)])

def rato(F, L):
    """The mouse, at his nut: the haunch, the back that goes over in one line, the ear against the light, the paws together."""
    T = ('#33291f', '#6d5a48', '#a48d72', '#d9c6a6'); R_ = ('#7a4038', '#c08070', '#ecc0a8'); fio_(F, L(curva([(-.078, -.034), (-.115, -.040), (-.150, -.018), (-.172, .020), (-.156, .050), (-.166, .080)], 10, False)), np.array([.0105, .0090, .0078, .0066, .0052, .003]) * L.k, R_)
    fio_(F, L(curva([(-.030, -.040), (-.004, -.046), (.016, -.044)], 6, False)), np.array([.014, .013, .007]) * L.k, R_); vol(F, L(curva([(-.086, -.026), (-.082, .010), (-.052, .044), (-.008, .052), (.028, .040), (.052, .030), (.082, .012), (.106, -.006), (.110, -.014), (.096, -.020), (.066, -.018), (.044, -.022), (.030, -.040), (-.010, -.044), (-.060, -.044)], 9)), T, .040, .034, nervo=[(L(curva([(.040, .034), (.034, .010), (.040, -.014)], 7, False)), .0026 * L.k)], corte=.18, mod=lambda X, Y: .10 * sin(L.inv(X, Y)[0] * 700 + L.inv(X, Y)[1] * 420) + .26 * np.clip((-.014 - L.inv(X, Y)[1]) / .02, 0, 1) * (L.inv(X, Y)[0] > -.02))
    vol(F, L(curva([(-.080, -.024), (-.066, .012), (-.034, .016), (-.012, -.008), (-.020, -.036), (-.056, -.044)], 8)), T, .028, .024); fio_(F, L(curva([(.036, -.012), (.056, -.030), (.078, -.028)], 6, False)), np.array([.013, .010, .007]) * L.k, ('#4a3a2e', '#8c705a', '#d0a890')); [fio_(F, L([(.076, -.028 + q), (.088, -.026 + q * 1.6)]), .0042 * L.k, R_) for q in (.003, -.003)]
    vol(F, L(curva([(.026, .034), (.016, .058), (.030, .072), (.048, .062), (.048, .038)], 8)), T, .007); vol(F, L(curva([(.030, .040), (.024, .056), (.033, .064), (.043, .057), (.042, .042)], 8)), R_, .010, jeito='concha'); vol(F, L(bola(.076, .012, .0062, 14)), ('#0c0a0a', '#1c1614'), .004); vol(F, L(bola(.0742, .0142, .0024, 8)), ('#ffffff', '#ffffff'), .002, sombra=0); vol(F, L(bola(.108, -.010, .0050, 12)), ('#5a2a28', '#a86058'), .005)
    [fio_(F, L(curva([(.096, -.010), (.114, y * .5 - .008), (.130, y)], 5, False)), .0026 * L.k, ('#8a7a68', '#b8a890')) for y in (.016, -.004)]


def migalhas(F, x, y, r):
    for _ in range(r.integers(2, 5)): a, d = r.uniform(0, 2 * pi), r.uniform(.0, .035); vol(F, Lugar(x + d * cos(a), y + d * sin(a), a)(curva([(-.008, 0), (0, .006), (.008, .001), (.001, -.006)], 4)), [('#7a4a24', '#b98450', '#e6c08c'), ('#5a1c1c', '#94342c', '#c8685a')][r.integers(2)], .005)


# what lies where: the thing, its place (metres from the middle), how it is turned, how large; no two alike side by side
NO_CHAO = [(sarmento, -.62, .74, .35, 1.2), (espinha, .30, .84, -.42, 1.22), (concha, .86, .70, .5, 1.12), (rato, -.60, -.80, .10, 1.0), (noz, -.405, -.812, .3, .95), (garra, .60, -.72, .9, 1.2), (pe_de_galinha, .88, -.18, 2.0, 1.15), (cerejas, -.93, .22, .5, 1.2), (buzio, -.30, .40, 2.6, 1.05), (ourico, .52, .36, 0, 1.05), (osso, -.90, -.36, 1.1, 1.15),
    (figo, .06, -.92, .6, 1.1), (camarao, .16, .46, -.6, 1.15), (casca, -.89, .89, 0, 1.15), (caracol, .94, .28, .3, 1.0), (mexilhao, -.10, .92, 2.2, 1.1), (louro_, .62, .90, 1.1, 1.15), (cerejas, .24, -.42, 2.6, 1.15), (noz, .98, -.96, .2, 1.0), (sarmento, .26, -.72, 2.75, .95), (espinha, -.42, -.36, 1.25, 1.02), (concha, -.14, -.62, 3.6, .92),
    (louro_, -.62, .16, 2.5, 1.15), (garra, -.28, .10, 3.9, .95), (noz_ := (lambda F, L: noz(F, L, 1)), .70, .04, .8, 1.15), (louro_, .44, -.08, -.7, 1.1), (mexilhao, .90, -.55, 1.0, 1.0), (caracol, -.98, -.66, 2.2, .85), (figo, .10, .12, 4.0, .95), (noz_, -.72, .46, 2.4, 1.0), (casca, .36, .12, 2.0, .95), (camarao, -.94, -.08, 2.4, 1.0),
    (cerejas, .92, .95, 1.4, 1.05), (osso, .30, .62, 3.5, .0), (buzio, .82, -.80, .4, .0), (concha, -.02, -.20, 1.6, .85), (ourico, -.20, .70, .0, .85), (noz, .66, .56, 1.4, .9), (louro_, -.12, -.40, .4, 1.0), (pe_de_galinha, -.10, .30, .4, .0), (caracol, .46, -.44, .9, .85), (figo, -.40, -.98, 2.3, .0), (cerejas, -.66, -.17, 4.2, 1.0), (noz_, .66, -.40, 3.9, .95)]


def hera(F, l, R, tons):
    """An ivy leaf: three points and two round shoulders, the pale veins."""
    P = curva([(0, 0), (-.26 * R, -.14 * R), (-.66 * R, -.02 * R), (-.80 * R, .34 * R), (-.44 * R, .52 * R), (-.26 * R, .72 * R), (0, 1.22 * R), (.26 * R, .72 * R), (.44 * R, .52 * R), (.80 * R, .34 * R), (.66 * R, -.02 * R), (.26 * R, -.14 * R)], 5); vol(F, l(P), tons, R * .30, R * .12); [fio_(F, l([(0, .02 * R), q]), np.array([.10, .045]) * R * l.k, (tons[-1], '#eee6b4'), sombra=0) for q in ((0, .98 * R), (.56 * R, .26 * R), (-.56 * R, .26 * R))]


def amansa(n, s=.75, k=.82):
    """A floor walked on for years: the stones' edges worn round — and a relief whose finest slopes are not the first thing the packing throws away."""
    v = np.stack([nd.gaussian_filter(n[..., i] / np.maximum(n[..., 2], .05), s) * k for i in (0, 1)] + [np.ones(n.shape[:2])], -1); return (v / np.linalg.norm(v, axis=-1, keepdims=True)).astype(np.float32)


def chao_da_festa(P):
    W = 3.; F = Folha(W, W, PX(2048) / W, 1, em_x=False, seed=41, cor='#ebe2d0', W=PX(2048), H=PX(2048)); pronta(F); F.fio = np.zeros((F.ny, F.nx), bool); r = np.random.default_rng(5); c0 = W / 2; ny, nx = F.ny, F.nx; Y, X = np.mgrid[0:ny, 0:nx]; X = (X + .5) / F.px - c0; Y = c0 - (Y + .5) / F.py; D = c0 - np.maximum(np.abs(X), np.abs(Y))        # (D: metres in from the edge)
    F.c *= (1 + nuv(ny, nx, .5 * F.px, 3, 3) * .10)[..., None]
    # the ground of the border: white, black, white, the black band of the ivy, and the fillets that close the field in
    faixas = [(0, .045, '#e4dac6'), (.045, .066, '#2b2a2e'), (.066, .090, '#e4dac6'), (.090, .335, '#26262b'), (.335, .358, '#e4dac6'), (.358, .378, '#8a2f28'), (.378, .398, '#e9dfcb'), (.398, .408, '#c08a34')]; NEGRO_ = (D > .090) & (D < .335)
    for a, b, cor in faixas: m = (D >= a) & (D < b); F.c[m] = lin(hexa(cor)); F.fio |= m & ~nd.binary_erosion(m, border_value=1)
    U0 = F.U.copy()
    # the ivy: a stem that waves round the four sides, on the inner side of each wave a leaf, on the outer one, berries in the bays
    V = [('#33522c', '#628246', '#9ab068', '#cfd694'), ('#2c4a34', '#4f7a50', '#82a878', '#bcd0a4'), ('#6d4a1c', '#b08034', '#dcb35c', '#f2dc9c'), ('#5a2418', '#a04a30', '#d28658', '#eebf90')]; m_ = .2125; Lm = W - 2 * m_; n = 9
    for lado in range(4):
        g = lado * pi / 2; o = Lugar(c0, c0, g); t = np.linspace(-Lm / 2, Lm / 2, 220); u = (t + Lm / 2) / Lm * n; C = np.stack([t, -Lm / 2 + .042 * sin(u * 2 * pi)], 1); fio_(F, o(C), .0115, ('#6a5a34', '#b5a064', '#ded09c'))
        for i in range(2 * n + 1):
            q = i / 2 + .25 * 0; s = 1 if i % 2 else -1; x = -Lm / 2 + (i / 2 + .25) / n * Lm
            if x > Lm / 2 - .02: continue
            up = 1 if i % 2 == 0 else -1; y0 = -Lm / 2 + .042 * up; l = o.em(x, y0 - up * .014, (0 if up < 0 else pi) + r.uniform(-.35, .35)); hera(F, l.em(0, .0), .074 * r.uniform(.92, 1.06), V[r.choice(4, p=[.52, .32, .12, .04])])
            for j in range(3): a = r.uniform(-.2, .2) + (j - 1) * .75; bx, by = x + (Lm / n / 4) * 1.0 + .017 * sin(a) * 1.3, -Lm / 2 - up * (.040 + .015 * cos(a) + .018 * (j == 1)); vol(F, o(bola(bx, by, .0115, 14)), ('#6a3f10', '#cf9a34', '#f6dc8c'), .0115)
    for q in range(4): o = Lugar(c0, c0, q * pi / 2); [vol(F, o(P_), T_, .02) for P_, T_ in ((bola(-Lm / 2, -Lm / 2, .050, 30), ('#6a3f10', '#c08a34', '#f0cf7c')), (bola(-Lm / 2, -Lm / 2, .032, 24), ('#4a1414', '#8a2f28', '#cf6f58')), (bola(-Lm / 2, -Lm / 2, .013, 16), ('#e9dfcb', '#fbf4e4')))]   # (a round rosette at each corner)
    borda = F.U.copy(); F.U[:] = 0
    # the things, and the shadow each throws: long as the thing is high, down to the right
    So = np.zeros((ny, nx), np.float32); d = np.array([-LUZ[0], -LUZ[1]]) / np.hypot(LUZ[0], LUZ[1]); ALTO = {rato: .038, buzio: .032, sarmento: .020, espinha: .017, louro_: .014, casca: .020, camarao: .020, mexilhao: .018}
    K = 1.06; lugares = [(f, x * K, y * K, g, k) for f, x, y, g, k in NO_CHAO if k > 0]
    for f, x, y, g, k in lugares:
        antes = F.U.copy(); F.U[:] = 0; f(F, Lugar(c0 + x, c0 + y, g, k * 1.28)); i = _janela(F, c0 + x - .36, c0 + y - .36, c0 + x + .36, c0 + y + .36); ix = np.ix_(*i); u = F.U[ix]; h = ALTO.get(f, .026) * F.px; s = u * 0
        for t in np.linspace(.15, 1, 9): s = np.maximum(s, nd.shift(u, (-d[1] * h * t, d[0] * h * t), order=1))
        So[ix] = np.maximum(So[ix], s); F.U = np.maximum(antes, F.U)
    for _ in range(26):
        x, y = r.uniform(-1.02, 1.02, 2); i = np.ix_(*_janela(F, c0 + x - .07, c0 + y - .07, c0 + x + .07, c0 + y + .07))
        if max(F.U[i].max(), So[i].max()) < .1: a = F.U.copy(); migalhas(F, c0 + x, c0 + y, r); So = np.maximum(So, nd.shift(np.maximum(F.U - a, 0), (.007 * F.px, .006 * F.px), order=1))
    m = np.clip(So - F.U, 0, 1); dura = lin(hexa('#8d8072')); F.c += (dura * (1 + nuv(ny, nx, .03 * F.px, 8, 2) * .2)[..., None] - F.c) * (m * .86)[..., None]; e = m > .5; F.fio |= e & ~nd.binary_erosion(e)
    if os.environ.get('NOBRE_RISCO'): from PIL import Image; Image.fromarray(np.uint8(np.clip(srgb(np.clip(F.c, 0, 1)), 0, 1) * 255)).save(os.path.join(of.dir, 'chao-risco.png'))   # (the cartoon under the stones, to look at)
    # laid: the ground in quiet courses of centimetre stones; the things, their shadows and the ivy in stones half as large
    ppm = F.px; tudo = np.maximum(np.maximum(F.U, m), 0) > .3; miudo = nd.distance_transform_edt(~tudo) < .0115 * ppm; miudo |= (D > .0885) & (D < .410)
    claro = srgb(np.clip(nd.gaussian_filter(F.c, (.012 * ppm, .012 * ppm, 0)), 0, 1)); massa = lambda k: np.clip(claro * .70 * k + .03, 0, 1).astype(np.float32)          # (the mortar rubbed with the dust of the stones beside it: pale in the white, dark in the black)
    A = ms.assenta(F.c, F.fio, ppm, .0112, 'tessela', .0012, seed=3, vario=.055, massa=massa(1.), irr=.10, alcance=.05, perde=.0003, asp=.36, sombra=.32, media=.7); B = ms.assenta(F.c, F.fio, ppm, .0064, 'tessela', .0008, seed=4, vario=.075, massa=massa(.72), irr=.12, alcance=.09, perde=.0002, asp=.33, sombra=.36, media=.6)
    e = nd.binary_dilation(miudo) & ~miudo; w = miudo[..., None]; a, n_, o = (np.where(w, b, a) for a, b in zip(A, B)); a = np.where(e[..., None], a * .72, a); f = nuv(ny, nx, .35 * ppm, 12, 4); a = np.clip(a * (1 + f * .05)[..., None], 0, 1); o[..., 1] = np.clip(o[..., 1] + f * .05, .1, 1); P.mural('chao-da-festa', 'chao-da-festa', (0, 0, 1, 1), (W, W)); return a.astype(np.float32), amansa(n_.astype(np.float32)), o.astype(np.float32)


# ------------------------------ the black room: a small landscape by the quick brush ------------------------------
class Vista:
    """A little picture in strokes, 1.5 × 1 of its own (u to the right, v up), from the far to the near. Its light comes from the left."""
    def __init__(s, h, seed): s.h, s.w = h * 2, h * 3; s.S = skia.Surface(s.w, s.h); s.c = s.S.getCanvas(); s.c.translate(0, s.h); s.c.scale(s.h, -s.h); s.r = np.random.default_rng(seed)
    def cor(s, c, a=1., v=0.): q = np.clip(hexa(c) * (1 + s.r.normal(0, v)) + s.r.normal(0, v * .35, 3), 0, 1); return skia.Paint(AntiAlias=True, Color4f=skia.Color4f(float(q[0]), float(q[1]), float(q[2]), a))
    def forma(s, P, c, a=1., v=.03): s.c.drawPath(mo.via(np.asarray(P, float), True), s.cor(c, a, v))
    def traco(s, L, w, c, a=1., v=.05): s.forma(mo_fita(L, w), c, a, v)
    def ret(s, x0, y0, x1, y1, c, a=1., v=.03): s.forma([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], c, a, v)
    def toque(s, x, y, l, w, g, c, a=.85, v=.07): d = np.array([cos(g), sin(g)]) * l / 2; s.traco([(x - d[0], y - d[1]), (x, y + l * .06), (x + d[0], y + d[1])], [w * .5, w, w * .3], c, a, v)
    def ceu(s, tons, v0=.38):
        s.ret(-.1, -.1, 1.6, 1.1, tons[len(tons) // 2], 1, 0)
        for i in range(1500): v = s.r.uniform(v0, 1.03); u = s.r.uniform(-.05, 1.55); k = (v - v0) / (1 - v0) + s.r.normal(0, .06); T = [hexa(t) for t in tons]; q = np.clip(k, 0, .999) * (len(T) - 1); j = int(q); c = T[j] + (T[j + 1] - T[j]) * (q - j); s.toque(u, v, .16, .030, s.r.normal(.06, .10), c, .55, .02)
    def monte(s, P, c, luz, n=90, a=.96):
        P = np.array(curva(P, 8, False)); s.forma(np.vstack([P, [(P[-1][0], P[-1][1] - .5), (P[0][0], P[0][1] - .5)]]), c, a, .0)
        for _ in range(n): i = s.r.integers(1, len(P) - 1); d = P[i + 1] - P[i - 1]; e = s.r.uniform(0, .10); s.toque(P[i][0] + s.r.normal(0, .012), P[i][1] - e, .045, .010, np.arctan2(d[1], d[0]) * .8 - .5, luz if d[1] > 0 else mistura(c, '#4d6272', .35), .40, .05)
    def mar(s, v0, v1, fundo, luz, n=420):
        s.ret(-.1, v0, 1.6, v1, fundo, 1, 0)
        for _ in range(n): k = s.r.random(); v = v1 - (v1 - v0) * k ** 1.2; s.toque(s.r.uniform(-.05, 1.55), v, .05 + .09 * k, .003 + .009 * k, 0, mistura(fundo, luz, s.r.random() ** 1.6) if s.r.random() < .8 else mistura(fundo, '#2f5560', .5), .6, .04)
    def arvore(s, x, y, h, tipo='pinho', longe=0.):
        g = [mistura(q, '#a9bdb8', longe) for q in ('#24382a', '#3a5438', '#5f7a48', '#93a45e')]; t = mistura('#4a3626', '#a9bdb8', longe)
        if tipo == 'cipreste':
            for i in range(int(70)): k = s.r.random(); w = h * .115 * sin(pi * min(1, k * .93 + .05)) ** .7 * (1.1 - k * .5); e = s.r.uniform(-1, 1); s.toque(x + e * w, y + h * (.05 + .93 * k), h * .11, h * .034, pi / 2 - e * .35, g[int(np.clip(1.5 - e * 1.4 + s.r.normal(0, .5), 0, 3))], .9)
        elif tipo == 'pinho':
            s.traco(curva([(x, y), (x + h * .03, y + h * .35), (x - h * .01, y + h * .72)], 6, False), [h * .055, h * .040, h * .026], t); [s.traco([(x + h * .015, y + h * .50), (x + q * h, y + h * .76)], [h * .024, h * .012], t) for q in (-.20, .17)]
            for ox, oy, a_ in ((0, .86, .30), (-.21, .78, .20), (.20, .79, .21)):
                s.forma(mo.poe([(a_ * cos(t) * h * (.92 + .10 * sin(t * 5)), a_ * .40 * sin(t) * h * (.9 + .12 * cos(t * 7))) for t in np.linspace(0, 2 * pi, 40)], x + ox * h, y + oy * h), g[0], .92)
                for i in range(120): a = s.r.uniform(0, 2 * pi); d = s.r.random() ** .5; dx, dy = d * a_ * cos(a), d * a_ * .42 * sin(a); s.toque(x + (ox + dx) * h, y + (oy + dy) * h, h * .055, h * .020, s.r.normal(0, .35), g[int(np.clip(1.3 + 4.6 * dy / a_ - 1.2 * dx / a_ * .8 + s.r.normal(0, .45), 0, 3))], .85)
        else:
            s.traco([(x, y), (x + h * .02, y + h * .5)], [h * .07, h * .04], t)
            [s.forma(mo.poe([(q_ * cos(t) * h * (.92 + .12 * sin(t * 5 + ox * 9)), q_ * .88 * sin(t) * h * (.9 + .12 * cos(t * 7))) for t in np.linspace(0, 2 * pi, 40)], x + ox * h, y + oy * h), g[0], .85) for ox, oy, q_ in ((0, .72, .24), (-.16, .62, .16), (.17, .60, .17))]
            for i in range(260): a = s.r.uniform(0, 2 * pi); d = s.r.random() ** .5; dx, dy = d * .33 * cos(a), d * .30 * sin(a); s.toque(x + dx * h, y + (.68 + dy) * h, h * .052, h * .022, s.r.uniform(-.9, .9), g[int(np.clip(1.4 + 3.2 * dy - 2.4 * dx + s.r.normal(0, .5), 0, 3))], .9)
    def casa(s, x, y, w, h, telha=.10, lado=.28, cor='#eadfc8', janelas=2, colunas=0, cimo='aguas'):
        """A house by its light: the front in the sun, the flank in shade, a tiled roof, a porch of columns or its dark windows."""
        S_ = mistura(cor, '#7d7f8e', .52); d = w * lado; s.ret(x, y, x + w, y + h, cor); s.forma([(x + w, y), (x + w + d, y + d * .22), (x + w + d, y + h + d * .12), (x + w, y + h)], S_)
        for _ in range(int(14)): s.toque(x + s.r.uniform(.05, .95) * w, y + s.r.uniform(.05, .95) * h, w * .3, h * .05, 1.4, mistura(cor, '#c9b594' if s.r.random() < .6 else '#fff8e8', .5), .35)
        if colunas:
            s.ret(x + w * .03, y, x + w * .97, y + h * .76, '#5a5358', .92); [(s.ret(x + w * (.03 + .94 * i / colunas) - w * .16 / colunas, y, x + w * (.03 + .94 * i / colunas) + w * .16 / colunas, y + h * .76, '#f6eedc'), s.ret(x + w * (.03 + .94 * i / colunas) + w * .05 / colunas, y, x + w * (.03 + .94 * i / colunas) + w * .16 / colunas, y + h * .76, '#b9aa9a')) for i in range(colunas + 1)]; s.ret(x - w * .01, y + h * .76, x + w * 1.01, y + h * .83, '#fbf4e4'); s.ret(x, y + h * .74, x + w, y + h * .765, '#8e8078')
        else: [s.ret(x + w * (i + .5) / janelas - w * .07, y + h * .48, x + w * (i + .5) / janelas + w * .07, y + h * .74, '#4a464e') for i in range(janelas)]
        T = telha * h if cimo != 'aguas' else telha * w; tc = '#b5603e'
        if cimo == 'aguas': s.forma([(x - w * .04, y + h), (x + w * .5, y + h + T * 1.5), (x + w * 1.04, y + h)], '#efe4cc'); s.forma([(x + w * .5, y + h + T * 1.5), (x + w * 1.04, y + h - .002), (x + w + d * 1.1, y + h + d * .10), (x + w * .5 + d, y + h + T * 1.5 + d * .10)], tc); s.traco([(x - w * .04, y + h), (x + w * .5, y + h + T * 1.5), (x + w * 1.04, y + h)], h * .035, '#a8563a'); s.traco([(x - w * .04, y + h), (x + w * 1.04, y + h)], h * .03, '#d9c9ae')
        else: s.forma([(x - w * .03, y + h), (x + w * .02, y + h + T), (x + w + d * .85, y + h + T + d * .10), (x + w + d * 1.08, y + h + d * .10), (x + w, y + h - .002)], tc); [s.traco([(x + w * k, y + h + T * .96), (x + w * (k - .01), y + h + T * .05)], h * .014, '#8c4630', .6) for k in np.linspace(.04, .98, 14)]
    def gente(s, x, y, h, cor, manto=None, vira=1):
        s.traco([(x, y), (x, y + h * .74)], [h * .26, h * .20], cor); s.traco([(x + vira * h * .05, y + h * .70), (x - vira * h * .09, y + h * .20)], [h * .13, h * .09], manto or mistura(cor, '#2c2428', .4)); s.forma(bola(x + vira * h * .02, y + h * .86, h * .095, 10), '#8a5a3e'); s.traco([(x - h * .07, y), (x + h * .55, y - h * .06)], h * .05, '#4a4038', .45)
    def barco(s, x, y, k, vela=1, cor='#7a4a2c'):
        s.forma(curva([(x - .13 * k, y + .045 * k), (x - .10 * k, y), (x + .08 * k, y - .005 * k), (x + .13 * k, y + .030 * k), (x + .155 * k, y + .085 * k), (x + .10 * k, y + .040 * k), (x - .08 * k, y + .035 * k)], 5), cor); s.traco([(x - .12 * k, y + .040 * k), (x + .13 * k, y + .042 * k)], .007 * k, '#d9a64a')
        if vela: s.traco([(x, y + .03 * k), (x, y + .27 * k)], .008 * k, '#4a3626'); s.forma(curva([(x - .085 * k, y + .25 * k), (x + .085 * k, y + .25 * k), (x + .105 * k, y + .15 * k), (x + .075 * k, y + .075 * k), (x - .07 * k, y + .075 * k), (x - .055 * k, y + .15 * k)], 5), '#ead9b8'); [s.traco(curva([(x + q * .078 * k, y + .245 * k), (x + (q * .078 + .020) * k, y + .15 * k), (x + (q * .072 + .002) * k, y + .080 * k)], 5, False), [.004 * k, l * k, .004 * k], c, a) for q, l, c, a in ((.85, .024, '#a98c70', .55), (.45, .012, '#b99c7c', .6), (0, .010, '#c4a988', .6), (-.45, .010, '#c4a988', .5), (-.8, .014, '#fbf0d6', .7), (.22, .012, '#fbf0d6', .5))]; s.traco([(x - .09 * k, y + .252 * k), (x + .09 * k, y + .252 * k)], .009 * k, '#4a3626')
        else: [s.traco([(x + q * k, y + .03 * k), (x + (q - .05) * k, y - .035 * k)], .006 * k, '#d9c39a') for q in (-.05, 0, .05)]
        [s.toque(x + s.r.uniform(-.12, .12) * k, y - .012 * k - i * .008 * k, .09 * k, .006 * k, 0, '#6b4a3a' if i < 3 else '#d9c9ae', .5) for i in range(6)]
    def rocha(s, P, tons=('#4a3c36', '#6d584a', '#94775a', '#c4a47c'), n=70):
        """A rock by its planes: broad flat strokes down the slope, light where the ledges turn up to the left, dark in the clefts."""
        P = np.array(curva(P, 6)); s.forma(P, tons[1]); x0, y0 = P.min(0); x1, y1 = P.max(0); V = mo.via(P, True); s.c.save(); s.c.clipPath(V, True); f = s.r.uniform(0, 6, 3)
        for _ in range(n * 6): x, y = s.r.uniform(x0, x1), s.r.uniform(y0, y1); q = sin(x * 21 + y * 9 + f[0]) + .7 * sin(x * 43 - y * 31 + f[1]) + .5 * sin(y * 70 + x * 12 + f[2]); k = 1.35 + q * .75 + 1.1 * (y - y0) / (y1 - y0 + 1e-6) - .8 * (x - x0) / (x1 - x0 + 1e-6) - .3; s.toque(x, y, .055, .024, -.55 + .35 * sin(x * 21 + f[0]), tons[int(np.clip(k + s.r.normal(0, .25), 0, 3))], .55, .05)
        for _ in range(n // 8): x, y = s.r.uniform(x0, x1), s.r.uniform(y0, y1); s.traco(curva([(x, y), (x + .02, y - .03), (x + .015, y - .07)], 4, False), [.002, .006, .002], '#2c2322', .6)
        s.c.restore()
    def arcos(s, x0, x1, y, h, n, cor='#d9c7a6'):
        s.ret(x0, y, x1, y + h, cor); L = (x1 - x0) / n
        for i in range(n): x = x0 + (i + .5) * L; a = np.linspace(0, pi, 12); s.forma([(x + L * .34 * cos(t), y + h * .30 + min(h * .45, L * .34) * sin(t)) for t in a] + [(x - L * .34, y - .01), (x + L * .34, y - .01)], '#5c5a60'); s.toque(x, y - .008, L * .8, .010, 0, '#5a6a6a', .6)
        s.ret(x0 - .005, y + h, x1 + .005, y + h * 1.12, '#f1e6cf'); s.ret(x0, y + h * .95, x1, y + h, '#9a8a78', .7)
    def fim(s, seed=1):
        a = s.S.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3].astype(np.float32) / 255; h, w = a.shape[:2]; r = np.random.default_rng(seed); g = nd.gaussian_filter(r.standard_normal((h, w)), (1.0, 7), mode='reflect'); g = g / g.std(); a = a + (a.mean(-1, keepdims=True) - a) * .14; a = a * [1.03, .985, .90] + [.012, .008, 0]; return lin(np.clip(a * (1 + g * .030)[..., None], 0, 1)).astype(np.float32)


def vista(tipo, h):
    v = Vista(h, dict(vila=4, porto=7, bosque=11)[tipo]); r = v.r; g = np.arange
    if tipo == 'vila':       # a villa on its point of rock, porches down to the water, a jetty, a sail going home
        v.ceu(('#f2dcba', '#eadcc4', '#b9cec6', '#86aeb4', '#6f9caa')); [v.toque(u, y, .24, .022, .03, '#f6e6cc', .55) for u, y in ((.25, .80), (.38, .775), (.92, .90), (1.1, .87), (.62, .665))]
        v.monte([(-.1, .47), (.12, .545), (.30, .50), (.50, .585), (.72, .52), (.95, .56), (1.25, .50), (1.6, .54)], '#9db3b8', '#cfd3c8'); v.monte([(.75, .43), (.95, .50), (1.15, .57), (1.35, .53), (1.6, .60)], '#7d9a94', '#b9c4a6')
        v.mar(-.05, .475, '#6f9ea2', '#d9e2d0'); v.barco(.20, .405, .42); v.barco(.47, .345, .95, 1, '#6d4030')
        for x, h_, t in ((1.13, .27, 'cipreste'), (1.19, .33, 'cipreste'), (1.36, .30, 'cipreste'), (1.02, .22, 'copa'), (1.44, .24, 'pinho')): v.arvore(x, .47, h_, t, .22)
        v.rocha([(.70, .27), (.80, .36), (.92, .43), (1.10, .455), (1.35, .47), (1.62, .46), (1.62, .10), (1.2, .12), (.86, .18)], n=170); v.casa(1.24, .455, .15, .205, cimo='chata', telha=.16, janelas=2); v.casa(.98, .44, .27, .135, cimo='chata', telha=.28, colunas=7); v.casa(.90, .43, .085, .235, telha=.35, janelas=1, lado=.22); v.arcos(.845, 1.30, .355, .075, 7); v.casa(1.32, .40, .20, .12, cimo='chata', telha=.30, colunas=5, lado=.1)
        for _ in range(50): v.toque(r.uniform(.9, 1.5), r.uniform(.30, .37), .05, .014, r.normal(1.2, .5), r.choice(['#3a5438', '#5f7a48', '#93a45e']), .85)
        v.arcos(.56, .86, .245, .042, 5, '#cdb894'); v.gente(.62, .292, .070, '#efe4cc', '#8a3a34'); v.gente(.655, .292, .066, '#6d8a94', '#e4d6ba', -1); v.gente(.80, .292, .072, '#d9a64a', '#6d3a3a')
        v.rocha([(-.05, .30), (.06, .27), (.17, .20), (.30, .13), (.42, .05), (.44, -.05), (-.05, -.05)], n=110); v.arvore(.115, .19, .66, 'pinho'); v.gente(.265, .135, .115, '#c98a5a', '#3f5a5e'); v.traco([(.285, .225), (.43, .30)], .004, '#2c221c'); v.traco([(.43, .30), (.435, .175)], .0018, '#efe6d0', .8)
        v.rocha([(1.10, .05), (1.22, .12), (1.38, .17), (1.6, .19), (1.6, -.05), (1.12, -.05)], n=80); [v.toque(r.uniform(1.2, 1.5), r.uniform(.10, .21), .06, .014, r.normal(1.4, .4), r.choice(['#2f4630', '#5f7a48', '#93a45e']), .9) for _ in range(46)]
    elif tipo == 'porto':    # a harbour at evening: the mole on its arches, the light's tower, hulls at rest
        v.ceu(('#f0c89a', '#efd8b4', '#d3d3c0', '#9dbab8', '#7ba3ab')); v.monte([(-.1, .56), (.15, .60), (.35, .68), (.60, .57), (.85, .50), (1.1, .53), (1.6, .47)], '#93a8b0', '#dcc7ac'); v.mar(-.05, .47, '#6d989c', '#ecd8b4')
        v.casa(.02, .43, .20, .15, cimo='chata', telha=.25, colunas=5); v.casa(.25, .435, .13, .10, telha=.28, janelas=2); v.casa(.40, .44, .20, .085, cimo='chata', telha=.35, colunas=6); [v.arvore(x, .45, h_, t, .3) for x, h_, t in ((.235, .22, 'cipreste'), (.63, .17, 'copa'), (.72, .15, 'copa'))]; v.ret(-.05, .405, .82, .445, '#cbb894'); v.ret(-.05, .437, .82, .447, '#efe3ca')
        v.arcos(.88, 1.42, .315, .070, 7); v.casa(1.24, .385, .135, .17, cimo='chata', telha=.05, janelas=2, lado=.24); v.casa(1.262, .56, .095, .13, cimo='chata', telha=.05, janelas=1, lado=.24); v.casa(1.284, .69, .055, .085, cimo='chata', telha=.06, janelas=1, lado=.24); [v.traco(curva([(1.312 + q * .3, .775), (1.308 + q, .797), (1.318 + q * 1.2, .826 - abs(q))], 5, False), [.012, .013, .002], c) for q, c in ((-.009, '#c9582e'), (.009, '#d98a3a'), (0, '#f6d684'))]; v.toque(1.30, .81, .13, .07, 0, '#f6d9a0', .25); v.gente(.97, .392, .065, '#efe4cc', '#8a3a34'); v.gente(1.10, .392, .062, '#8fa08a', '#5a3a4a', -1)
        v.barco(.72, .275, .95, 1, '#6d3a2c'); v.barco(.34, .325, .62, 1); v.barco(1.07, .185, .85, 0, '#8a5a34'); [v.gente(1.07 + q, .215, .062, c) for q, c in ((-.04, '#d9c39a'), (.045, '#a8563a'))]
        v.rocha([(-.05, .22), (.14, .21), (.36, .15), (.60, .09), (.70, -.05), (-.05, -.05)], n=130); v.gente(.18, .20, .125, '#e9dcc0', '#7a3a4a'); v.gente(.25, .19, .120, '#5f7f86', '#d9a64a', -1); v.traco([(.10, .20), (.10, .39)], [.030, .022], '#efe4cc'); v.ret(.075, .385, .125, .402, '#f6ecd8'); v.traco(curva([(.085, .405), (.10, .47), (.115, .405)], 6, False), .022, '#b98a4c'); v.arvore(.02, .17, .50, 'copa')
    else:                    # a grove with its round shrine, a bridge, goats and their herd
        v.ceu(('#efe0c0', '#dfe0cc', '#a9c6c4', '#7fa9b2')); v.monte([(-.1, .62), (.20, .70), (.42, .60), (.70, .66), (1.0, .78), (1.25, .70), (1.6, .74)], '#9db3b6', '#d3d6c6'); v.monte([(-.1, .50), (.3, .55), (.7, .49), (1.1, .56), (1.6, .52)], '#86a08e', '#bcc79c'); v.forma([(-.1, .50), (1.6, .52), (1.6, -.1), (-.1, -.1)], '#a7a872')
        for _ in range(420): y = r.uniform(-.02, .50); v.toque(r.uniform(-.05, 1.55), y, .10, .014 + .012 * (.5 - y), r.normal(.05, .2), r.choice(['#8f9a5c', '#b9b27a', '#d6c88e', '#75885a']), .5)
        [v.arvore(x, y, h_, t, l) for x, y, h_, t, l in ((.30, .46, .22, 'copa', .35), (.44, .47, .26, 'cipreste', .3), (.98, .46, .30, 'cipreste', .25), (1.10, .47, .25, 'copa', .3), (1.24, .46, .22, 'copa', .3), (.56, .45, .20, 'copa', .25))]
        cx, cy = .76, .40; v.forma(curva([(cx - .19, cy), (cx, cy - .025), (cx + .19, cy), (cx, cy + .025)], 8), '#e4d8c0'); v.ret(cx - .10, cy, cx + .10, cy + .20, '#6a6064'); [v.ret(cx + .145 * q - .011, cy - .004, cx + .145 * q + .011, cy + .205, '#f4ebd8' if q < .5 else '#cdbca4') for q in (-1, -.62, -.2, .24, .64, 1)]; [v.ret(cx + .145 * q + .004, cy - .004, cx + .145 * q + .011, cy + .205, '#a4958a') for q in (-1, -.62, -.2, .24, .64, 1)]; v.ret(cx - .175, cy + .20, cx + .175, cy + .235, '#f8f0de'); v.ret(cx - .165, cy + .198, cx + .165, cy + .206, '#8f827a'); v.forma(curva([(cx - .18, cy + .235), (cx - .09, cy + .30), (cx, cy + .335), (cx + .09, cy + .30), (cx + .18, cy + .235)], 6), '#b5603e'); [v.traco([(cx, cy + .33), (cx + q * .165, cy + .24)], [.004, .008], '#8c4630', .6) for q in (-.6, -.2, .2, .6)]; v.forma(bola(cx, cy + .345, .015, 12), '#d9a64a')
        v.forma([(-.05, .235), (.40, .215), (.85, .150), (1.55, .165), (1.55, .055), (.85, .045), (.40, .10), (-.05, .13)], '#6d989c'); [v.toque(r.uniform(-.02, 1.5), r.uniform(.07, .21) if 0 else .165 - .02 * r.random() + r.normal(0, .02), .12, .006, -.03, r.choice(['#d3dfd0', '#4d7880', '#9fc0ba']), .6) for _ in range(120)]
        a = np.linspace(0, pi, 16); v.forma([(1.02 + .22 * cos(t), .10 + .155 * sin(t)) for t in a], '#dccaa8'); v.forma([(1.02 + .13 * cos(t), .085 + .115 * sin(t)) for t in a], '#4a5a5c'); v.traco([(1.02 + .22 * cos(t), .105 + .165 * sin(t)) for t in a], .018, '#f1e6cf'); v.gente(1.00, .268, .105, '#e9dcc0', '#7a3a4a')
        for x, y, c, f in ((.34, .30, '#efe6d2', 1), (.45, .27, '#6d4a34', -1), (.27, .265, '#d9c3a0', 1), (1.33, .27, '#efe6d2', -1)): v.forma(curva([(x - .035, y + .030), (x - .030, y + .048), (x + .025, y + .050), (x + .036, y + .034), (x + .025, y + .022), (x - .025, y + .022)], 4), c); [v.traco([(x + q, y + .028), (x + q, y)], .007, mistura(c, '#4a3a30', .35)) for q in (-.026, -.014, .016, .026)]; v.traco([(x + f * .030, y + .044), (x + f * .050, y + .062)], [.018, .014], c); v.traco([(x + f * .048, y + .068), (x + f * .036, y + .084)], [.005, .002], '#4a3a30')
        v.gente(.585, .275, .135, '#b5603e', '#4a5a4a'); v.traco([(.615, .275), (.625, .44)], .006, '#4a3626'); v.arvore(.125, .19, .72, 'copa'); v.arvore(1.42, .13, .66, 'pinho'); v.rocha([(-.05, .13), (.10, .15), (.28, .09), (.42, -.05), (-.05, -.05)], n=70); [v.toque(r.uniform(-.02, .5) if q % 2 else r.uniform(1.15, 1.5), r.uniform(.0, .13), .08, .013, r.normal(1.4, .4), r.choice(['#2f4630', '#5f7a48', '#a3ae66']), .9) for q in range(130)]
    return v.fim()


def poe_vista(F, tipo, x0, y0, x1, y1):
    """The little picture into its place on the sheet: painted large, laid down at the sheet's own grain."""
    J, I = _janela(F, x0, y0, x1, y1); a = vista(tipo, 512); k = np.meshgrid((np.arange(len(J)) + .5) / len(J) * a.shape[0] - .5, (np.arange(len(I)) + .5) / len(I) * a.shape[1] - .5, indexing='ij'); f = max(.3, a.shape[0] / len(J) * .42); a = nd.gaussian_filter(a, (f, f, 0)); ix = np.ix_(J, I); F.c[ix] = np.stack([nd.map_coordinates(a[..., q], k, order=1, mode='nearest') for q in range(3)], -1); F.U[ix] = 1; F.r[ix] = .55


AMA = ('#6e4312', '#b97c26', '#e8ba58', '#fbe7a6'); CRE = ('#7d7160', '#c3b69c', '#efe5cf', '#fffaf0'); VER = ('#22382c', '#47684c', '#86a272', '#cbd6a2'); ROX = ('#3a1420', '#7a2c38', '#b85a56', '#e6a88c')
linha = lambda F, P, w, c, k=1.: F.pinta(F.mascara(lambda cv, p: cv.drawPath(mo.via(mo_fita(P, w), True), p)), c, k)


def negro_fundo(F):
    """Black laid over red and polished: not one black but a few, the red breathing through where the hand rubbed longest."""
    ny, nx = F.ny, F.nx; F.c[:] = lin(hexa('#1d191a')); n = nuv(ny, nx, .7 * F.px, 41, 4); F.c *= (1 + n * .55)[..., None]; k = suave(.35, 1.1, nuv(ny, nx, .30 * F.px, 42, 5)) * .30; F.c += (lin(hexa('#3a2022')) - F.c) * k[..., None]; F.c *= (1 + F.brocha * .07)[..., None]; F.r[:] = np.clip(.34 + nuv(ny, nx, .25 * F.px, 43, 4) * .10 + k * .3, .2, .7)

def cisne(F, L, asas=0):
    """A swan on the thread: the neck in its curve, the wing raised in three rows, the feet together."""
    B = ('#6f7480', '#b9bcb8', '#efe9db', '#fffdf6')
    if asas:
        for i, (a, l) in enumerate(((2.35, .135), (2.12, .150), (1.90, .150), (1.68, .138), (1.45, .118), (1.22, .095))): fio_(F, L([(-.010, .062), (-.010 + cos(a) * l * .6, .062 + sin(a) * l * .55), (-.010 + cos(a + .15) * l, .062 + sin(a + .15) * l)]), np.array([.018, .024, .005]) * L.k, B)
    if asas: [fio_(F, L([(-.004, .060), (-.004 + cos(a) * .050, .060 + sin(a) * .046), (-.004 + cos(a + .10) * .090, .060 + sin(a + .10) * .086)]), np.array([.022, .026, .008]) * L.k, B) for a in (2.30, 2.02, 1.74, 1.46, 1.18)]
    vol(F, L(curva([(-.115, .062), (-.080, .040), (-.030, .022), (.030, .024), (.060, .050), (.052, .080), (.010, .088), (-.050, .076)], 8)), B, .034, .030)
    N = curva([(.036, .056), (.075, .084), (.070, .130), (.040, .168), (.046, .206), (.074, .212)], 9, False); fio_(F, L(N), np.array([.040, .030, .021, .018, .018, .020]) * L.k, B); vol(F, L(curva([(.056, .208), (.066, .222), (.084, .220), (.094, .208), (.080, .200), (.064, .200)], 6)), B, .010); vol(F, L(curva([(.090, .213), (.112, .204), (.118, .199), (.092, .201)], 5)), ('#7a3a1c', '#c9702e', '#eba85c'), .005); vol(F, L(bola(.080, .211, .0030, 8)), ('#120f10', '#1c1818'), .002, sombra=0)
    for i, (x, l) in enumerate(((-.10, .085), (-.085, .090), (-.065, .080), (-.045, .066))): fio_(F, L([(-.004 + i * .006, .066 - i * .006), (x * .6, .070 - i * .010), (x - .012, .060 - i * .011)]), np.array([.018, .017, .004]) * L.k, B)
    [fio_(F, L(curva([(x, .026), (x + .002, .010), (x + .016, .002)], 4, False)), .006 * L.k, ('#3a2a20', '#8a5a34', '#c98a4c')) for x in (.000, .016)]

def folhinha(F, L, w, t=VER, n=1): vol(F, L(curva([(0, 0), (.28, w), (.68, w * .8), (1, 0), (.68, -w * .8), (.28, -w)], 5)), t, .4 * w * L.k, nervo=[(L([(0, 0), (.9, 0)]), .10 * w * L.k)] if n else ())

def candeeiro(F, x, y0, y1, pontos, k=1.32):
    """The stem of a painted candelabrum, thin as a reed, and what grows on it: pontos = [(height, thing), …]."""
    fio_(F, [(x, y0), (x, (y0 + y1) / 2), (x, y1)], [.013 * k, .011 * k, .009 * k], AMA)
    for y, q in pontos:
        L = Lugar(x, y, 0, k)
        if q == 'no': vol(F, L(curva([(-.016, 0), (-.012, .010), (.012, .010), (.016, 0), (.012, -.010), (-.012, -.010)], 4)), AMA, .010); [fio_(F, L([(-w, h), (w, h)]), .004, CRE) for w, h in ((.012, .014), (.012, -.014))]
        elif q == 'prato': vol(F, L(curva([(-.075, .018), (0, .022), (.075, .018), (.040, -.006), (.010, -.016), (-.010, -.016), (-.040, -.006)], 6)), AMA, .016); fio_(F, L([(-.080, .020), (.080, .020)]), .006, CRE); [vol(F, L(bola(X, -.004 - .028 * (abs(X) > .06), .0048, 10)), ROX, .005) for X in (-.070, .070)]; [fio_(F, L([(X, .016), (X, -.026)]), .0022, AMA) for X in (-.070, .070)]
        elif q == 'folhas':
            for g, r in ((.35, .085), (pi - .35, .085), (.95, .070), (pi - .95, .070)): folhinha(F, L.em(0, 0, g, r), .20)
            [vol(F, L(bola(s * .052, .058, .0065, 10)), ROX, .006) for s in (1, -1)]
        elif q == 'acanto':
            for s in (1, -1): [fio_(F, L(curva([(0, 0), (s * .030 * r, .020), (s * .052 * r, .012 + .01 * j), (s * .056 * r, -.010 + .012 * j)], 6, False)), [.004, .020, .013, .002], AMA if j == 0 else VER) for j, r in ((0, 1.), (1, .72))]
        elif q == 'volutas':
            e = mo.espiral(.110, .044, .006, .036, -pi / 2 + 2 * pi * 1.4, -1.4, 50)[::-1]; e = np.vstack([curva([(0, -.034), (.045, -.022), (.085, .002)], 8, False), e])
            for s in (1, -1): fio_(F, L(e * [s, 1]), [.011 * k, .009 * k, .006 * k], AMA); vol(F, L(bola(s * .110, .044, .013, 16)), ROX, .010); folhinha(F, L.em(s * .078, .004, -.75 if s > 0 else pi + .75, .055), .24); folhinha(F, L.em(s * .040, -.022, .95 if s > 0 else pi - .95, .040), .24)
        elif q == 'pe':
            for s in (1, -1): fio_(F, L(curva([(0, .090), (s * .030, .072), (s * .050, .038), (s * .088, .020), (s * .100, .004)], 8, False)), [.012, .013, .011, .010, .013], AMA); vol(F, L(curva([(s * .088, 0), (s * .090, .014), (s * .110, .013), (s * .120, 0)], 4)), AMA, .006); folhinha(F, L.em(s * .046, .046, .7 if s > 0 else pi - .7, .045), .22)
            fio_(F, L([(0, .100), (0, .004)]), .012, AMA); vol(F, L(curva([(-.012, 0), (-.012, .013), (.012, .013), (.012, 0)], 4)), AMA, .006)
        elif q == 'vaso': vol(F, L(curva([(-.010, 0), (-.034, .030), (-.040, .056), (-.022, .078), (-.030, .092), (.030, .092), (.022, .078), (.040, .056), (.034, .030), (.010, 0)], 6)), ('#22323a', '#4d6e7a', '#92b4b6', '#e4efe4'), .030); fio_(F, L([(-.034, .092), (.034, .092)]), .006, AMA); [fio_(F, L(curva([(s * .028, .084), (s * .056, .078), (s * .038, .044)], 6, False)), .005, AMA) for s in (1, -1)]
        elif q == 'chama': [vol(F, L(curva([(d - w, .010), (d - w * .9, h * .4), (d + w * .3, h), (d + w * .8, h * .45), (d + w, .010)], 5)), t, .008) for d, w, h, t in ((-.012, .010, .055, ('#8a3a1c', '#c9582e', '#e89a4c')), (.012, .010, .050, ('#8a3a1c', '#c9582e', '#e89a4c')), (0, .010, .070, ('#c9782e', '#f0b04c', '#fbe49a')))]

def capsa(F, L):
    """The round box where rolls are kept: its lid leaning beside it, their ends and tags showing."""
    C = ('#4a1c16', '#8c4230', '#c07a52', '#e6b48c'); PAP = ('#8a6c42', '#ceb07c', '#efdcb0', '#fbf0d4')
    for x, h, g in ((-.052, .125, .10), (-.022, .140, .03), (.012, .132, -.05), (.040, .120, -.14)): l = L.em(x, .062, g); vol(F, l([(-.0135, 0), (.0135, 0), (.0135, h - .06), (-.0135, h - .06)]), PAP, .013); vol(F, l(mo.poe(bola(0, 0, 1, 20) * [.0135, .0052], 0, h - .06)), ('#a88a58', '#e3cb98', '#f8ecc8'), .004); vol(F, l(bola(0, h - .060, .0032, 8)), ROX, .003)
    vol(F, L(curva([(-.066, .002), (-.070, .050), (-.066, .098), (0, .092), (.060, .098), (.064, .050), (.060, .002), (0, -.002)], 6)), C, .050, .040); [fio_(F, L(curva([(-.068, y), (0, y - .006), (.062, y)], 6, False)), .0070 * L.k, AMA) for y in (.018, .084)]; fio_(F, L(curva([(-.062, .082), (-.040, .036), (.018, .030), (.058, .082)], 8, False)), .0048 * L.k, ('#3a2418', '#6d4630', '#a57a54')); vol(F, L(bola(-.008, .030, .0065, 12)), AMA, .006)

def tabuinhas(F, L):
    """Two wax tablets on their hinge, blank; the pen across; the inkpot with its lid up."""
    M_ = ('#4a2c16', '#8f5f34', '#c79a62', '#e9ca94'); W_ = ('#26191a', '#4a2c2a', '#7a4c42')
    for P_, m in (([(-.105, .002), (-.030, .002), (-.012, .112), (-.082, .120)], 0), ([(-.030, .002), (.040, .004), (.062, .108), (-.012, .112)], 1)): P_ = np.array(P_); c = P_.mean(0); vol(F, L(P_), M_, .004); vol(F, L(c + (P_ - c) * .80), W_, .006, jeito='concha')
    fio_(F, L([(-.030, .004), (-.012, .111)]), .003 * L.k, ('#2c1a10', '#5a3820')); fio_(F, L([(-.075, .018), (.030, .088)]), [.0035 * L.k, .0050 * L.k, .0020 * L.k], AMA)
    vol(F, L(curva([(.070, .002), (.066, .040), (.076, .050), (.104, .050), (.114, .040), (.110, .002)], 5)), ('#2c4036', '#557a64', '#92b49a', '#dbe6cc'), .018); vol(F, L(mo.poe(bola(0, 0, 1, 20) * [.016, .005], .090, .050)), ('#0e0c0e', '#1c1a20', '#3a3a44'), .003); fio_(F, L([(.088, .050), (.104, .118)]), [.005 * L.k, .004 * L.k, .002 * L.k], ('#6d5228', '#b9984f', '#e8d094'))

def passaro(F, L, s=1):
    """A finch on the swag, its head turned to the berries."""
    T = ('#4a2a1c', '#a05a34', '#d99a5c', '#f6dcae') if s > 0 else ('#22333c', '#4d7482', '#92b2b4', '#e6ecd8'); fio_(F, L([(-.030, .020), (-.060, .004), (-.088, -.010)]), np.array([.018, .015, .008]) * L.k, (T[0], T[0], T[1])); vol(F, L(curva([(-.042, .012), (-.010, .042), (.018, .056), (.034, .044), (.030, .018), (.006, .000), (-.026, .000)], 7)), T, .022); vol(F, L(bola(.030, .056, .0150, 18)), T, .013); vol(F, L([(.042, .060), (.058, .054), (.042, .051)]), ('#6d4a1c', '#c99440'), .003); vol(F, L(bola(.034, .059, .0026, 8)), ('#0e0c0c', '#1c1818'), .002, sombra=0)
    fio_(F, L([(.006, .038), (-.026, .024), (-.056, .012)]), np.array([.014, .018, .003]) * L.k, (T[0], mistura(T[0], T[1], .6), T[1])); [fio_(F, L([(x, .004), (x + .002, -.008)]), .0036 * L.k, ('#5a3420', '#a0683c')) for x in (.000, .010)]


def renda(F, L, comp, n):
    """The carpet's hem painted on a wall: small arches and lotus buds in thread, n of them along comp."""
    u = comp / n; A = np.linspace(0, pi, 10); traz = lambda i: L.em(i * u, 0); W = .0026
    m = F.mascara(lambda c, p: [c.drawPath(mo.via(mo_fita(traz(i)([(u / 2 + u * .42 * cos(t), .006 + .024 * sin(t)) for t in A]), W), True), p) for i in range(n)] + [c.drawPath(mo.via(mo_fita(traz(i)([(u / 2, .010), (u / 2, .022)]), [W * .8, W * 2.2]), True), p) for i in range(n)] + [c.drawPath(mo.via(traz(i)(bola(0, .030, .0032, 8)), True), p) for i in range(n)]); F.pinta(m, '#d3a44a', .92); linha(F, L([(0, 0), (comp, 0)]), .0034, '#e6d3a4')

def festa_fina(F, a, b, cai, folhas=9, bagas=ROX):
    """A swag thin as a thread, its leaves by pairs."""
    t = np.linspace(0, 1, 24); a, b = np.array(a, float), np.array(b, float); C = a + (b - a) * t[:, None] - np.stack([t * 0, cai * 4 * t * (1 - t)], 1); fio_(F, C, .0036, AMA)
    for i in range(folhas):
        q = (i + 1) / (folhas + 1); k = int(q * 23); d = C[min(k + 1, 23)] - C[k - 1]; g = np.arctan2(d[1], d[0]); e = .030 * (.7 + .6 * sin(pi * q)); [folhinha(F, Lugar(C[k][0], C[k][1], g + s * .75, e), .24) for s in (1, -1)]
        if i % 2: vol(F, bola(C[k][0], C[k][1] - .008, .0062, 10), bagas, .006)
    return C


W_N, H_N, X_V, Y_V = 2.4, 3.0, .66, .44


def negro(P):
    F = Folha(W_N, H_N, 1, 1, em_x=False, seed=51, W=PX(1024), H=PX(2048)); pronta(F); F.macio = .62; negro_fundo(F); w, h = W_N, H_N; cx = w / 2; L0 = Lugar(0, 0); ny, nx = F.ny, F.nx; ret = lambda x0, y0, x1, y1, c, k=1.: F.pinta(F.mascara(lambda cv, p: mo.ret(cv, p, x0, y0, x1, y1)), c, k)
    # the foot: a band the red of porphyry, a tendril of thread along it, threads over and under; the upright bands that join one panel to the next
    ret(0, 0, w, .300, '#4a1a22'); F.c *= (1 + F.faixa(0, .3) * (nuv(ny, nx, .3 * F.px, 61, 4) * .3 + F.brocha * .10))[..., None]
    for y, c, t in ((.300, '#efe4ca', .0075), (.316, '#5f8a72', .0045), (.024, '#efe4ca', .0045), (.268, '#c99a44', .0035), (.046, '#c99a44', .0035)): ret(0, y - t / 2, w, y + t / 2, c)
    t = np.linspace(-.2, w + .2, 200); fio_(F, np.stack([t, .157 + .072 * sin(pi * t / .4)], 1), .0066, AMA)
    for i in range(6):   # (the stem waves from end to end and goes on in the next panel; from each crest a shoot winds in to its flower)
        x0 = (i + .5) * .4; s = -1 if i % 2 else 1; e = mo.espiral(x0, .157, .024, .070, s * pi / 2 - 2 * pi * 1.15 * s, 1.15 * s, 60); fio_(F, e, .0055, AMA); vol(F, bola(x0, .157, .013, 18), AMA, .013); [vol(F, Lugar(x0, .157, a)(curva([(.010, 0), (.020, .010), (.031, 0), (.020, -.010)], 5)), (CRE, ROX)[i // 2 % 2], .008) for a in np.arange(6) * pi / 3]; [folhinha(F, Lugar(x0 + r_ * cos(a), .157 + r_ * sin(a), a - s * .7, .046), .26) for r_, a in ((.070, s * pi / 2 - s * 1.6), (.066, s * pi / 2 - s * 2.9), (.058, s * pi / 2 - s * 4.3))]
        folhinha(F, Lugar(x0 + .2, .157, -s * .3, .055), .26); folhinha(F, Lugar(x0 + .2, .157, pi - s * 1.1, .050), .26)
    for x in (0, w): ret(x - .020, .32, x + .020, h, '#5d1f26')
    for x in (.022, w - .022): ret(x - .002, .32, x + .002, h - .06, '#efe4ca')
    ret(0, h - .055, w, h, '#5d1f26'); ret(0, h - .060, w, h - .054, '#efe4ca'); ret(0, h - .012, w, h - .008, '#c99a44')
    renda(F, Lugar(.055, .345, 0), w - .11, 44); renda(F, Lugar(w - .055, h - .085, pi), w - .11, 44); renda(F, Lugar(.055, h - .085, -pi / 2), h - .085 - .345, 50); renda(F, Lugar(w - .055, .345, pi / 2), h - .085 - .345, 50)
    # the colonnettes of thread, the cornice no thicker than a reed, what hangs from it
    yc = 2.30
    for x in (.255, w - .255):
        fio_(F, [(x, .352), (x, 1.3), (x, yc - .040)], [.0125, .0105, .0095], CRE); [vol(F, Lugar(x, y)(curva([(-.013, 0), (0, .008), (.013, 0), (0, -.008)], 5)), AMA, .007) for y in np.arange(.60, yc - .1, .27)]; vol(F, [(x - .026, .345), (x + .026, .345), (x + .014, .372), (x - .014, .372)], CRE, .008); [folhinha(F, Lugar(x, yc - .050, pi / 2 + s * .95, .055), .20, AMA) for s in (1, -1)]; folhinha(F, Lugar(x, yc - .056, pi / 2, .040), .22, AMA)
        for k, y in enumerate((.735, 1.275, 1.815)): [folhinha(F, Lugar(x, y, pi / 2 + s * 1.0, .042), .22) for s in (1, -1)]
    x0, x1 = .200, w - .200; ret(x0, yc - .012, x1, yc + .010, '#efe4ca'); ret(x0, yc - .012, x1, yc - .004, '#a99a80'); ret(x0 - .010, yc + .016, x1 + .010, yc + .022, '#c99a44'); ret(x0 + .02, yc + .026, x1 - .02, yc + .0295, '#8a3a3c')
    n = 40; [vol(F, bola(x0 + (i + .5) * (x1 - x0) / n, yc - .024, .0056 if i % 2 else .0036, 10), AMA if i % 2 else ROX, .005) for i in range(n)]
    candeeiro(F, cx, .345, yc - .02, [(.345, 'pe'), (.475, 'no'), (.520, 'folhas'), (.640, 'no'), (.700, 'volutas'), (.860, 'folhas'), (.965, 'no'), (1.000, 'acanto'), (1.075, 'prato'), (1.700, 'no'), (1.735, 'vaso'), (1.860, 'folhas'), (1.965, 'no'), (2.010, 'volutas'), (2.140, 'acanto'), (2.200, 'no')])
    # the picture it carries, in its frame, two ribbons tied to it
    a, b, c, d = cx - X_V / 2, 1.36 - Y_V / 2, cx + X_V / 2, 1.36 + Y_V / 2
    for m_, k in ((.030, '#5d1f26'), (.024, '#efe4ca'), (.017, '#7a4c18'), (.013, '#d8a64a'), (.004, '#4a2c12')): ret(a - m_, b - m_, c + m_, d + m_, k)
    poe_vista(F, 'vila', a, b, c, d)
    for s in (1, -1): X = cx + s * (X_V / 2 + .03); [fio_(F, curva([(X, d + .02), (X + s * q, d - .05), (X + s * (q * .4), d - .13), (X + s * (q + .03), d - .22)], 8, False), [.011, .014, .012, .010], ROX) for q in (.045, .015)]; vol(F, bola(X, d + .022, .013, 14), AMA, .012); [folhinha(F, Lugar(X, d + .022, g if s > 0 else pi - g, .060), .20) for g in (.25, .95)]
    [festa_fina(F, (cx + s * .010, 1.985), (cx + s * (w / 2 - .27), 2.24), .16, 13) for s in (1, -1)]
    # on two brackets of gilded thread, what a study has: the box of rolls, the wax tablets with the inkpot
    for s in (1, -1):
        L = Lugar(cx + s * .475, .800, 0, 1.25, vira=s < 0); e = mo.espiral(.0, -.048, .005, .026, -pi / 2, 1.3, 40); fio_(F, L([(-.125, 0), (0, .003), (.125, 0)]), .0075 * 1.25, AMA); fio_(F, L([(-.125, -.009), (.125, -.009)]), .0028, CRE); [fio_(F, L(curva([(q * .115, -.008), (q * .085, -.052), (q * .030, -.070), (0, -.105)], 7, False)), [.004, .008, .007, .004], AMA) for q in (1, -1)]; [folhinha(F, L.em(q * .070, -.058, -.6 if q > 0 else pi + .6, .050), .24) for q in (1, -1)]; vol(F, L(bola(0, -.112, .011, 14)), ROX, .010); fio_(F, L(curva([(0, -.12), (.010, -.17), (-.006, -.22)], 5, False)), [.003, .008, .003], ROX)
        (capsa if s < 0 else tabuinhas)(F, L); ave_ = Lugar(cx + s * .60, 2.012, .05, 1., vira=s > 0); passaro(F, ave_, s)
    # the swans, two and two, and the thread they carry; above them the thin arbour
    yo = yc + .029
    for s in (1, -1):
        cisne(F, Lugar(cx + s * .30, yo, 0, 1.12, vira=s > 0), 1); cisne(F, Lugar(cx + s * .74, yo, 0, 1.0, vira=s > 0)); bico = np.array([cx + s * (.30 - .118 * 1.12), yo + .200 * 1.12]); festa_fina(F, bico, (cx + s * .006, yo + .115), .030, 4)
        bico2 = np.array([cx + s * (.74 - .118), yo + .200]); fio_(F, curva([bico2, bico2 + [-s * .012, -.05], bico2 + [s * .010, -.10], bico2 + [-s * .006, -.15]], 6, False), [.004, .008, .007, .003], ROX)
        festa_fina(F, (cx + s * .02, 2.86), (cx + s * .56, 2.80), .10, 8); festa_fina(F, (cx + s * .56, 2.80), (cx + s * 1.09, 2.86), .10, 8); fio_(F, [(cx + s * .56, yo + .0), (cx + s * .56, 2.55), (cx + s * .56, 2.80)], [.0085, .0070, .0065], CRE); vol(F, bola(cx + s * .56, 2.805, .015, 16), AMA, .014); [folhinha(F, Lugar(cx + s * .56, 2.55, pi / 2 + q * 1.0, .045), .22) for q in (1, -1)]
    fio_(F, [(cx, yo), (cx, 2.86)], .008, AMA); vol(F, Lugar(cx, yo + .10)(curva([(-.030, .02), (0, .035), (.030, .02), (.018, -.012), (0, -.022), (-.018, -.012)], 5)), AMA, .016); [folhinha(F, Lugar(cx, yo + .30, g, .080), .20, AMA if abs(g - pi / 2) < .6 else VER) for g in (.25, pi - .25, .85, pi - .85, pi / 2)]; vol(F, bola(cx, 2.862, .016, 16), AMA, .015)
    pronto_muro(F); P.mural('negro', 'negro', (0, 0, 1, 1), (W_N, H_N)); return F.assa()


def pronto_muro(F):
    """Time on a polished wall: the paint a hair over the black, hairline cracks, a little lost on the edges of what was painted last."""
    ny, nx = F.ny, F.nx; g = suave(.75, 1.4, nuv(ny, nx, .045 * F.px, 71, 4) + .5 * nuv(ny, nx, .5 * F.px, 72, 3)) * F.U; F.c *= (1 - g * .30)[..., None]; F.z = (np.clip(F.z, 0, .0015) * .35 + nuv(ny, nx, .16 * F.px, 73, 4) * .0009 + F.brocha * .00008).astype(np.float32); F.m[:] = 0; F.r = np.where(F.U > .5, np.maximum(F.r, .46), F.r).astype(np.float32); F.c = F.c.astype(np.float32); return F


def vistas(P):
    """The narrow panel, and the two landscapes more: one picture, 1024 × 1024 — the strip on the left quarter, the views one over the other."""
    n = PX(1024); q = n // 4; F = Folha(.6, H_N, 1, 1, em_x=False, seed=52, W=q, H=n); pronta(F); F.macio = .62; negro_fundo(F); w, h, cx = .6, H_N, .3; ny, nx = F.ny, F.nx; ret = lambda x0, y0, x1, y1, c, k=1.: F.pinta(F.mascara(lambda cv, p: mo.ret(cv, p, x0, y0, x1, y1)), c, k)
    ret(0, 0, w, .300, '#4a1a22')
    for y, c, t in ((.300, '#efe4ca', .0075), (.316, '#5f8a72', .0045), (.024, '#efe4ca', .0045), (.268, '#c99a44', .0035), (.046, '#c99a44', .0035)): ret(0, y - t / 2, w, y + t / 2, c)
    vol(F, bola(cx, .157, .034, 20), ROX, .03); [vol(F, bola(cx + .046 * cos(a), .157 + .046 * sin(a), .017, 12), CRE, .014) for a in np.arange(8) * pi / 4]; [folhinha(F, Lugar(cx + s * .070, .157, (0 if s > 0 else pi) + g, .095), .20) for s in (1, -1) for g in (.45, 0, -.45)]
    for x in (0, w): ret(x - .020, .32, x + .020, h, '#5d1f26')
    for x in (.024, w - .024): ret(x - .003, .32, x + .003, h - .06, '#efe4ca')
    ret(0, h - .055, w, h, '#5d1f26'); ret(0, h - .060, w, h - .054, '#efe4ca'); ret(0, h - .012, w, h - .008, '#c99a44'); renda(F, Lugar(.055, .345, 0), w - .11, 9)
    candeeiro(F, cx, .345, 2.50, [(.345, 'pe'), (.475, 'no'), (.52, 'folhas'), (.66, 'volutas'), (.82, 'no'), (.90, 'acanto'), (.98, 'prato'), (1.02, 'vaso'), (1.20, 'folhas'), (1.34, 'no'), (1.44, 'volutas'), (1.62, 'folhas'), (1.76, 'no'), (1.86, 'acanto'), (1.94, 'prato'), (2.08, 'folhas'), (2.20, 'no'), (2.28, 'acanto'), (2.38, 'prato'), (2.41, 'chama')]); [festa_fina(F, (cx + s * .010, 1.80), (cx + s * .225, 1.94), .09, 5) for s in (1, -1)]; [festa_fina(F, (cx, 2.80), (cx + s * .25, 2.86), .07, 5) for s in (1, -1)]; vol(F, bola(cx, 2.80, .014, 12), AMA, .012); [festa_fina(F, (cx + s * .010, .93), (cx + s * .225, 1.06), .08, 5) for s in (1, -1)]
    pronto_muro(F); A = F.assa(); out = [np.zeros((n, n, 3), np.float32) + [[0, 0, 0], [0, 0, 1], [1, .5, 0]][k] for k in range(3)]
    for k in range(3): out[k][:, :q] = A[k]
    for i, t in enumerate(('bosque', 'porto')):
        G = Folha(X_V, Y_V, 1, 1, em_x=False, seed=53 + i, W=n - q - 4, H=n // 2); pronta(G); poe_vista(G, t, 0, 0, X_V, Y_V); G.z = (nuv(G.ny, G.nx, .05 * G.px, 74, 4) * .0004 + G.brocha * .00009).astype(np.float32); r = G.assa()
        for k in range(3): out[k][i * n // 2:(i + 1) * n // 2, q + 4:] = r[k]
        e = 3 / n; P.mural('vista-' + t, 'negro-vistas', ((q + 4) / n + e, .5 * (1 - i) + e, 1 - e, .5 * (1 - i) + .5 - e), (X_V, Y_V))
    P.mural('negro-lado', 'negro-vistas', (.5 / n, 0, .25 - .5 / n, 1), (.6, H_N)); return out


# ------------------------------ the masks: faces modelled as a potter would, then lit and painted ------------------------------
ELI = lambda x, y, cx, cy, a, b, c, z=0., g=0.: (lambda u, v: z + c * np.sqrt(np.maximum(1 - (u / a) ** 2 - (v / b) ** 2, 0)) - 9. * ((u / a) ** 2 + (v / b) ** 2 >= 1))((x - cx) * cos(g) + (y - cy) * sin(g), -(x - cx) * sin(g) + (y - cy) * cos(g))
MORRO = lambda x, y, cx, cy, a, b, g=0.: np.exp(-(((x - cx) * cos(g) + (y - cy) * sin(g)) / a) ** 2 - ((-(x - cx) * sin(g) + (y - cy) * cos(g)) / b) ** 2)
junta_ = lambda A, k=.05: k * np.log(sum(np.exp(np.clip(a / k, -60, 60)) for a in A))

ROSTOS = dict(   # (each face by its numbers: skin, brows' slant and lift, the mouth, the nose, what the age did)
    tragica=dict(pele=('#8a6a58', '#d3b394', '#f2e0c6', '#fffaf0'), boca=(.20, .23, 0.), labio='#a8483c', cant=.55, sob=.10, nariz=.9, olho=.105, bochecha=.05, cor_sob='#5a3a2a', rugas=0),
    velho=dict(pele=('#5e2a1c', '#b3603e', '#dd946a', '#f8cfa6'), boca=(.36, .22, .55), labio='#e2c8a4', cant=-.45, sob=.20, nariz=1.45, olho=.115, bochecha=.13, cor_sob='#e6dcc8', rugas=1),
    satiro=dict(pele=('#54301e', '#a0653e', '#cf9562', '#f3cd9c'), boca=(.30, .15, .8), labio='#8a3428', cant=.20, sob=.16, nariz=1.25, olho=.10, bochecha=.12, cor_sob='#2c1c16', rugas=.6),
    jovem=dict(pele=('#7d5240', '#cc9674', '#eec6a2', '#fff0da'), boca=(.17, .13, .25), labio='#b0503f', cant=-.05, sob=.08, nariz=.95, olho=.105, bochecha=.05, cor_sob='#5a3320', rugas=0))


def rosto(F, L, tipo, base=.0):
    """The face of a mask, 2 of its own high (y −1 the chin, +1 the brow): its forms melt into one another, the mouth and the eyes go through."""
    q = ROSTOS[tipo]; k = L.k; J, I = _janela(F, L.x - 1.25 * k, L.y - 1.25 * k, L.x + 1.25 * k, L.y + 1.25 * k); X, Y = (I[None] + .5) / F.px * np.ones((len(J), 1)), (F.ny - J - .5)[:, None] / F.py * np.ones((1, len(I))); x, y = L.inv(X, Y); ax = np.abs(x); bw, bh, ri = q['boca']; yb = -.46; e = q['olho']; N = q['nariz']; ve = q['rugas']
    cara = np.maximum(ELI(x, y, 0, .10, .76, .90, .62), ELI(x, y, 0, -.30, .60, .72, .55)); z = np.where(cara > -1, cara, -1.)
    curvo = q['cant']; ys = .33 + q['sob'] * .5 - curvo * (ax - .30) * .55 - 1.1 * (ax - .32) ** 2
    z = z + .17 * np.exp(-((y - ys) / .085) ** 2) * suave(.05, .16, ax) * suave(.66, .50, ax) - .16 * MORRO(ax, y, .29, .165, .20, .11)                                     # the brow's ridge, the socket under it
    z = z + q['bochecha'] * 1.3 * MORRO(ax, y, .41, -.12, .17, .16) + .10 * MORRO(ax, y, .40, -.05, .2, .2) + .08 * MORRO(x, y, 0, .62, .5, .25)
    dorso = np.clip((.36 - y) / .50, 0, 1); z = z + (.10 + .24 * N * dorso ** 1.2) * np.exp(-(x / (.055 + .045 * N * dorso)) ** 2) * suave(-.215, -.13, y) * suave(.48, .28, y) + .13 * N * MORRO(ax, y, .095 * N, -.12, .070, .070) + .13 * N * MORRO(x, y, 0, -.095, .09 * N, .085)
    venta = MORRO(ax, y, .060 * N, -.185, .030, .022); z = z - .10 * venta
    X_, Y_ = x / bw, (y - yb - ri * .22 * (x / bw) ** 2 + .05 * (ri < .1) * (x / bw) ** 2) / bh; r = (np.abs(X_) ** 2.4 + np.abs(Y_) ** 2.4) ** (1 / 2.4); trompa = .22 if tipo == 'velho' else .10; z = z + trompa * np.exp(-((r - 1.20) / (.26 if tipo == 'velho' else .20)) ** 2) + .08 * MORRO(x, y, 0, -.86, .2, .14); boca = r < 1.
    pal = ((ax - .285) / (e * 1.35)) ** 2 + ((y - .150 - .10 * curvo * -(ax - .285)) / e) ** 2; z = z + .10 * np.exp(-((np.sqrt(pal) - 1.12) / .22) ** 2) + .09 * np.exp(-pal * .9); abre = ((ax - .285) / (e * 1.12)) ** 2 + ((y - .145) / (e * .62)) ** 2; olho = abre < 1; pupila = np.hypot(ax - .285, y - .150) < e * .36; iris = np.hypot(ax - .285, y - .150) < e * .62
    if ve: z = z - ve * (.035 * (sin(y * 46 + 5 * x * x) > .72) * suave(.50, .58, y) * suave(.50, .30, ax) + .06 * np.exp(-((ax - .30 - .35 * (-.10 - y)) / .028) ** 2) * suave(-.55, -.40, y) * suave(-.02, -.12, y) + .03 * MORRO(ax, y, .52, .16, .05, .012) + .03 * MORRO(ax, y, .52, .11, .05, .012, -.4))
    z = nd.gaussian_filter(z, .011 * k * F.px); d_ = cara > -1; bor = np.clip(nd.distance_transform_edt(d_) / (.030 * k * F.px), 0, 1); H = np.where(d_, z, 0) * k; gy, gx = np.gradient(H * F.px); gx *= 1; n = 1 / np.sqrt(1 + gx * gx + gy * gy); l = (-gx * LUZ[0] + gy * LUZ[1] + LUZ[2]) * n; oc = np.clip((nd.gaussian_filter(H, .10 * k * F.px) - H) / (.05 * k), 0, 1)
    t = .54 + (l - LUZ[2]) * np.where(l > LUZ[2], 1.15, .72) - oc * .40; mo_ = F.brocha[np.ix_(J, I % F.nx)]; t = np.clip(t + mo_ * .035, 0, 1); c = rampa(q['pele'], t); ro = lin(hexa(q['labio'])) * (.35 + 1.1 * t)[..., None]; mix = lambda c, cor, m: c + (cor - c) * np.clip(m, 0, 1)[..., None]
    c = mix(c, lin(hexa('#c0614c')) * (.4 + t)[..., None], (.30 if tipo != 'tragica' else .12) * (MORRO(ax, y, .42, -.13, .16, .13) + .6 * MORRO(x, y, 0, -.10, .1, .08))); c = mix(c, ro, suave(1.42, 1.30, r) * (1 if tipo != 'velho' else .55)); sob = np.exp(-((y - ys - .035) / (.040 + .030 * ve)) ** 4) * (.80 + .20 * sin(ax * 75 + y * 30)) * suave(.07, .12, ax) * suave(.62, .52, ax); c = mix(c, lin(hexa(q['cor_sob'])) * (.45 + .9 * t)[..., None], sob * .92)
    c = mix(c, lin(hexa('#efe6d4')) * (.30 + .85 * t)[..., None], olho * 1.); c = mix(c, lin(hexa('#4a2c1a')), (iris & olho) * 1.); c = mix(c, lin(hexa('#0c0909')), (pupila & olho) * 1.); c = mix(c, lin(hexa('#1c1010')), np.exp(-((np.sqrt(abre) - 1.02) / .10) ** 2) * suave(.10, .16, y) * .9); br = np.hypot(x - np.sign(x) * .285 + .030, y - .185) < .018; c = mix(c, np.ones(3), br * .8)
    c = mix(c, lin(hexa('#160b0a')) + lin(hexa('#6a2a20')) * np.clip(-Y_ * .5, 0, .5)[..., None], boca * 1.); c = mix(c, lin(hexa('#120a08')), venta * .7)
    if tipo in ('velho', 'satiro'): de = boca & (Y_ > .50) & (np.abs(X_) < .8); c = mix(c, lin(hexa('#d9c9a4')) * (.45 + .5 * np.abs(cos(X_ * 9)))[..., None], de * .85)
    a = nd.gaussian_filter(d_.astype(np.float32), .6); ix = np.ix_(J, I % F.nx); F.c[ix] += (c.astype(np.float32) - F.c[ix]) * a[..., None]; F.z[ix] = np.where(a > .5, base + .012 + np.where(boca, -.35, np.where(pupila & olho, -.05, z)) * k * .20 * bor, F.z[ix]); F.U[ix] = np.maximum(F.U[ix], a); F.m[ix] = np.where(a > .5, 0, F.m[ix]); F.r[ix] = np.where(a > .5, .48, F.r[ix])


def madeixa(F, L, pts, w, tons, n=3, ponta=.15): P = curva(pts, 8, False); k = np.linspace(-.32, .32, n); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; N = np.stack([-d[:, 1], d[:, 0]], 1); vol(F, L(mo_fita(P, np.array([.75, 1., .9, ponta]) * w)), tons, w * .5 * L.k, nervo=[(L((P + N * q * w)[1:-1]), w * .10 * L.k) for q in k], corte=.4, base=.010)

def cacho(F, L, x, y0, y1, w, tons, s=1):
    """A corkscrew curl: its turns one over the other, thinner to the tip."""
    n = max(3, int((y0 - y1) / (w * .62)))
    for i in range(n - 1, -1, -1): u = i / (n - 1); y = y0 + (y1 - y0) * u; r = w * (.62 - .22 * u); X = x + .02 * sin(u * 5 + x * 9); vol(F, L(curva([(X - r, y + r * .15 * s), (X - r * .4, y + r * .75), (X + r * .5, y + r * .60), (X + r, y - r * .20 * s), (X + r * .3, y - r * .60), (X - r * .6, y - r * .45)], 5)), tons, r * .8 * L.k, nervo=[(L([(X - r * .8, y + r * .25 * s), (X, y + r * .12), (X + r * .85, y - r * .05 * s)]), r * .13 * L.k)], corte=.35, base=.010)


def mascara_(F, tipo, x, y, k, g):
    """A mask of the stage, 2k high, standing on its beard or its chin: its hair behind, the face, what it wears."""
    L = Lugar(x, y, g, k); CAB = dict(tragica=('#3a2014', '#7a4a28', '#b57c44', '#e6b878'), velho=('#77705f', '#b8ad96', '#e2d8c2', '#fbf6e8'), satiro=('#1f1512', '#45302a', '#785648', '#b08a72'), jovem=('#4a2a12', '#96602c', '#d09c50', '#f3d090'))[tipo]; r = np.random.default_rng(len(tipo))
    if tipo == 'tragica':
        vol(F, L(curva([(-.86, .10), (-.90, .60), (-.62, 1.18), (0, 1.38), (.62, 1.18), (.90, .60), (.86, .10), (0, .2)], 8)), CAB, .5 * k); [cacho(F, L, s * X, .52 - .1 * j, Y0, .20, CAB, s) for s in (1, -1) for j, (X, Y0) in enumerate(((.98, -.82), (.82, -.98)))]
    elif tipo == 'jovem': [cacho_redondo(F, L, 0 + 1.0 * cos(a) * .88, .30 + sin(a) * .92, .23, CAB, i) for i, a in enumerate(np.linspace(-.42, pi + .42, 15))]
    elif tipo == 'satiro':
        for s in (1, -1): vol(F, L(curva([(s * .66, .02), (s * .92, .10), (s * 1.18, .42), (s * .96, .36), (s * .74, .30)], 6)), ROSTOS[tipo]['pele'], .16 * k); vol(F, L(curva([(s * .74, .10), (s * .92, .16), (s * 1.08, .35), (s * .90, .28)], 5)), ('#4a1c14', '#8a4030', '#b56a50'), .10 * k, jeito='concha')
        [madeixa(F, L, [(.62 * cos(a), -.42 + .55 * sin(a) * .9), (.86 * cos(a + .06), -.60 + .80 * sin(a)), (.86 * cos(a - .10), -.66 + 1.02 * sin(a))], .20, CAB) for a in np.linspace(-pi - .15, .15, 13)]
    else: [madeixa(F, L, [(.60 * cos(a), -.36 + .60 * sin(a)), (.92 * cos(a + .05), -.52 + .78 * sin(a)), (.96 * cos(a - .06), -.58 + .98 * sin(a))], .22, CAB, 4) for a in np.linspace(-pi - .10, .10, 12)]
    rosto(F, L, tipo)
    if tipo == 'tragica':
        [madeixa(F, L, [(s * .02, .98), (s * (.24 + .12 * j), 1.02 - .10 * j), (s * (.52 + .10 * j), .72 - .16 * j), (s * (.72 + .05 * j), .40 - .16 * j)], .20, CAB) for j in (1, 0) for s in (1, -1)]; fio_(F, L(curva([(-.86, .86), (-.45, 1.17), (0, 1.27), (.45, 1.17), (.86, .86)], 8, False)), .085 * k, ('#3a1428', '#74304e', '#b8708a'), base=.014); [vol(F, L(bola(x_, y_, .042, 14)), AMA, .04 * k, base=.018) for x_, y_ in ((-.66, 1.03), (-.36, 1.21), (0, 1.27), (.36, 1.21), (.66, 1.03))]
    elif tipo == 'jovem': [cacho_redondo(F, L, X, Y_, .17, CAB, i + 3) for i, (X, Y_) in enumerate(((-.58, .72), (-.36, .92), (-.12, .98), (.14, .98), (.38, .90), (.58, .70), (-.24, .76), (.02, .80), (.26, .76)))]; fio_(F, L(curva([(-.92, .52), (-.50, 1.02), (0, 1.16), (.50, 1.02), (.92, .52)], 8, False)), .080 * k, ('#5a1f3c', '#8a3a5c', '#c98aa2'), base=.016)
    else:
        if tipo == 'velho': [cacho(F, L, s * .80, .30, -.20, .19, CAB, s) for s in (1, -1)]; [madeixa(F, L, [(s * .03, -.13), (s * .22, -.17), (s * .44, -.30)], .12, CAB, 2) for s in (1, -1)]
        else: [madeixa(F, L, [(s * .03, -.20), (s * .20, -.22), (s * .42, -.32)], .10, CAB, 2) for s in (1, -1)]; [madeixa(F, L, [(X, 1.02), (X * 1.2, .90), (X * 1.25 + .03, .70)], .17, CAB, 2) for X in (-.42, -.21, 0, .21, .42)]
        G = [('#22382c', '#4f7044', '#8ba566', '#ccd49a'), ('#6d4a1c', '#b08034', '#e0b85c', '#f4e0a4')]
        for i, a in enumerate(np.linspace(.10, pi - .10, 11)): hera(F, L.em(.80 * cos(a), .42 + .72 * sin(a), a - pi / 2 + (.5 if i % 2 else -.4) + (0 if i % 3 else .3), .27), 1., G[int(i in (3, 8))])
        for s in (-1, 1): [vol(F, L(bola(s * .30 + ox, 1.08 + oy, .062, 14)), (('#5a3a10', '#b8862c', '#f0cc74') if tipo == 'velho' else ('#2c1230', '#5e2c5c', '#a4709c')), .06 * k, base=.020) for ox, oy in ((0, .05), (-.085, -.02), (.085, -.02), (0, -.075))]

def cacho_redondo(F, L, x, y, r, tons, i): l = L.em(x, y, i * 1.9); vol(F, l(bola(0, 0, r, 22)), tons, r * .75 * L.k, nervo=[(l(mo.espiral(0, 0, r * .10, r * .86, 0, 1.5, 30)), r * .17 * L.k)], corte=.55, base=.010)


def pandeiro(F, x, y, R, g, cor=0):
    """A tambourine: the hide with its painted star, the hoop, the small bronze discs in it, ribbons."""
    L = Lugar(x, y, g); fio_(F, L(curva([(R * .9, -R * .3), (R * 1.35, -R * .8), (R * 1.15, -R * 1.2)], 7, False)), [.007, .013, .009], ROX, base=.004); fio_(F, L(curva([(R * .9, -R * .35), (R * 1.08, -R * .9), (R * .78, -R * 1.35)], 7, False)), [.007, .012, .008], ('#22333c', '#4d7482', '#92b2b4'), base=.004); vol(F, L(bola(0, 0, R, 60)), ('#4a2a16', '#93602f', '#cf9c58', '#f0d29a'), .012, base=.008)
    for a in np.arange(8) * pi / 4 + .2: vol(F, L(bola(R * .955 * cos(a), R * .955 * sin(a), .0120, 18)), ('#5a3a16', '#b8862c', '#f3d282'), .010, base=.014); vol(F, L(bola(R * .955 * cos(a), R * .955 * sin(a), .0035, 8)), ('#2c1c10', '#4a3018'), .003, base=.016)
    vol(F, L(bola(0, 0, R * .87, 60)), ('#a88c64', '#e2cda2', '#f6e9cb', '#fffaf0'), R * .4, .010, base=.012); T = (ROX, ('#22333c', '#4d7482', '#92b2b4', '#dce8e0'))[cor]; fio_(F, L(bola(0, 0, R * .74, 60)[list(range(60)) + [0]]), .0045, T, base=.013); [vol(F, L.em(0, 0, a)(curva([(R * .12, 0), (R * .30, R * .10), (R * .62, 0), (R * .30, -R * .10)], 5)), (T, AMA)[j % 2], .006, base=.013) for j, a in enumerate(np.arange(10) * pi / 5)]; vol(F, L(bola(0, 0, R * .13, 20)), T, .008, base=.015)

def flautas(F, x, y, c, g1, g2):
    """The double pipe: reed and bone, bronze at the joints, the holes; a ribbon where the two cross."""
    for g in (g1, g2):
        L = Lugar(x, y, g); fio_(F, L([(0, 0), (c * .5, 0), (c, 0)]), [.0120, .0145, .0175], ('#5a3c1e', '#b98f56', '#e6c894', '#fbeecb'), base=.012); [fio_(F, L([(q * c, 0), (q * c + .012, 0)]), .0195 if q > .3 else .017, AMA, base=.015) for q in (.10, .42, .70)]; vol(F, L([(c, -.010), (c + .022, -.017), (c + .022, .017), (c, .010)]), AMA, .012, base=.015); [vol(F, L(bola(q * c, .0015, .0036, 10)), ('#160e0a', '#2a1a12'), .003, base=.016, sombra=0) for q in (.20, .27, .34, .50, .57, .64, .80, .88)]; fio_(F, L([(-.030, 0), (0, 0)]), [.005, .009], ('#8a6c42', '#d9bf8a', '#f6e8c0'), base=.012)

def siringe(F, x, y, g, k=1.):
    """Pan's pipe: nine reeds, two bands, the wax."""
    L = Lugar(x, y, g, k)
    for i in range(9): X = -.064 + .016 * i; h = .150 - .0095 * i; fio_(F, L([(X, 0), (X, -h)]), .0152 * k, ('#5e421e', '#b8914e', '#e8cf94', '#fdf3cf'), base=.010); vol(F, L(mo.poe(bola(0, 0, 1, 14) * [.0058, .0032], X, -.002)), ('#1c120c', '#3a281a'), .003, base=.016, sombra=0); fio_(F, L([(X - .005, -h * .62), (X + .005, -h * .62)]), .0022 * k, ('#7d5a2c', '#a8834a'), base=.016, sombra=0)
    [fio_(F, L([(-.074, -.028 - q), (.074, -.028 - q * .82)]), .012 * k, ROX, base=.018) for q in (0, .034)]

def cimbalos(F, x, y, R):
    for dx, dy, g, e in ((R * .55, -R * .05, -.35, .62), (0, 0, .12, 1.)): L = Lugar(x + dx, y + dy, g); vol(F, L(bola(0, 0, R, 50) * [e, 1]), ('#5a3a14', '#b5842e', '#eac468', '#fff0b8'), .012, base=.010); vol(F, L(bola(0, 0, R * .90, 50) * [e, 1]), ('#6d4818', '#c08f38', '#e6bd60', '#fbe6a4'), R * .5, .006, base=.012, jeito='concha', mod=lambda X, Y: .06 * sin(np.hypot(X - x - dx, Y - y - dy) * 900)); vol(F, L(bola(0, 0, R * .36, 30) * [e, 1]), ('#5a3a14', '#b5842e', '#eac468', '#fff0b8'), R * .3, base=.014); fio_(F, L(curva([(0, 0), (R * .3, R * .25), (R * .55, -R * .1), (R * .35, -R * .5)], 7, False)), .006, ROX, base=.02)


def mascaras(P):
    L_ = 4.; h = .40; F = Folha(L_, h, 1, 2, seed=61, W=PX(2048), H=PX(256)); pronta(F); ny, nx = F.ny, F.nx; Y = ((ny - .5 - np.arange(ny)) / F.py)[:, None]; r = F.dado; YB = .046
    # the wall behind: wine-red plaster, deeper to the top; the ledge of marble the things stand on; the fillets over all
    F.c[:] = lin(hexa('#74262a')); F.c *= (1 + nuv(ny, nx, .35 * F.px, 81, 4) * .22 + F.brocha * .10 - .30 * suave(.20, .40, Y))[..., None]
    m = F.faixa(0, YB); of_c, of_r = marmore(ny, nx, F.px, cor='#e4dccb', veio='#8a7a78', nuvem='#cdbfae', seed=7, passo=.5, forca=.5, asp=.42, larg=.010, inclina=0); F.c += (of_c - F.c) * m[..., None]; F.pinta(F.faixa(0, .010), '#8d3a34'); F.pinta(F.faixa(.010, .013), '#4a2a26'); F.c *= (1 + .16 * F.faixa(YB - .012, YB) - .22 * F.faixa(.028, .034))[..., None]
    F.pinta(F.faixa(h - .040, h), '#e4dccb'); F.pinta(F.faixa(h - .030, h - .012), '#2f5a45'); n = 100; F.pinta(F.mascara(lambda c, p: [mo.disco(c, p, (i + .5) * L_ / n, h - .021, .0058) for i in range(n)]), '#e8c67c'); F.pinta(F.faixa(h - .043, h - .040), '#4a2024')
    F.z += np.interp(Y, [0, .008, .012, .012, .030, .034, YB, YB + .001, h - .044, h - .040, h - .031, h - .029, h - .013, h - .011, h], [.010, .010, .006, .020, .021, .024, .024, 0, 0, .009, .009, .006, .006, .010, .010]).astype(np.float32)
    # the garland: hung from pegs at unequal steps, ivy and vine by turns, a bunch of grapes at its lowest
    pinos = [.30, 1.18, 1.92, 2.86, 3.52]; V = [('#22382c', '#4a6a42', '#86a062', '#c6d096'), ('#2c4a34', '#5a7a4c', '#9ab074', '#d6dca6'), ('#6d4a1c', '#a87c34', '#d6ae5c', '#f0dc9c')]
    for j in range(len(pinos)):
        a = pinos[j]; b = pinos[(j + 1) % 5] + (L_ if j == 4 else 0); t = np.linspace(0, 1, 40); cai = .035 + .050 * (b - a); C = np.stack([a + (b - a) * t, h - .056 - cai * 4 * t * (1 - t)], 1); fio_(F, C, .006, ('#4a3420', '#87683a', '#c0a064'), base=.004)
        for i in range(int((b - a) / .034)): u = (i + .5) / int((b - a) / .034); q = [np.interp(u, t, C[:, d]) for d in (0, 1)]; hera(F, Lugar(q[0], q[1], r.uniform(-1.0, 1.0) + (pi if i % 2 == 0 else 0), 1.), .031 * r.uniform(.85, 1.15), V[r.choice(3, p=[.5, .38, .12])])
        if j % 2 == 0:
            xg = (a + b) / 2 + .02; yg = h - .062 - cai
            for w_, n_ in enumerate((4, 5, 4, 3, 2, 1)): [vol(F, bola(xg + (i - (n_ - 1) / 2) * .0150 + r.normal(0, .001), yg - .012 * w_, .0086, 14), (('#22102a', '#54285a', '#9468a0', '#e2cade'), ('#5a5a20', '#a8a44a', '#dcd68c', '#fbf8d0'))[j // 2 % 2], .0086, base=.012) for i in range(n_)]
        vol(F, bola(a, h - .055, .012, 16), AMA, .012, base=.012); [fio_(F, curva([(a, h - .055), (a + s * .012, h - .085), (a + s * .006, h - .110), (a + s * .020, h - .135)], 6, False), [.004, .010, .009, .010], ROX, base=.006) for s in (1, -1)]
    F.U[:] *= .999; antes = F.U.copy(); F.U[:] = 0
    # what the players left on the ledge
    mascara_(F, 'tragica', .42, YB + .122, .122, .05); flautas(F, .60, YB + .012, .235, .62, .36)
    pandeiro(F, 1.03, YB + .093, .092, .3, 0); siringe(F, 1.24, YB + .150, .10, 1.0)
    mascara_(F, 'velho', 1.52, YB + .148, .108, -.06); cimbalos(F, 1.76, YB + .062, .062)
    mascara_(F, 'jovem', 2.10, YB + .124, .122, .07); tirso(F, 2.24, YB + .020, .42, .28)
    mascara_(F, 'satiro', 2.92, YB + .158, .112, .04); pandeiro(F, 3.26, YB + .082, .080, 1.1, 1); flautas(F, 3.68, YB + .012, .20, 2.55, 2.85); romas(F, 3.76, YB)
    # their shadows on the wall and on the ledge, to the right and down
    So = F.U * 0; [np.maximum(So, nd.shift(F.U, (.010 * q * F.py, .022 * q * F.px), order=1, mode='grid-wrap'), out=So) for q in np.linspace(.15, 1, 7)]; So = nd.gaussian_filter(So, .0035 * F.px, mode=('nearest', 'wrap')); m = np.clip(So - F.U, 0, 1) * F.faixa(.013, h - .044); F.c *= (1 - m[..., None] * [.52, .58, .56]); F.U = np.maximum(F.U, antes)
    F.c *= (1 + nuv(ny, nx, .05 * F.px, 88, 3) * .05)[..., None]; F.c = F.c.astype(np.float32); F.z = nd.gaussian_filter(F.z, .9, mode=('nearest', 'wrap')) * .8; F.r = np.where(F.U < .5, np.clip(.62 + nuv(ny, nx, .2 * F.px, 84, 4) * .08, .4, .9), F.r).astype(np.float32); F.m[:] = 0; P.trim('mascaras', 'mascaras', (0, 1), h, L_); return F.assa()


def tirso(F, x, y, c, g):
    """The wand of the god: a stalk, a pine cone, an ivy bow."""
    L = Lugar(x, y, g); fio_(F, L([(0, 0), (c, 0)]), .0105, ('#4a3218', '#94713a', '#d0ac68'), base=.010); l = L.em(c, 0, -pi / 2)
    vol(F, l(curva([(-.012, -.004), (-.024, .020), (-.014, .050), (0, .066), (.014, .050), (.024, .020), (.012, -.004)], 6)), ('#4a2a14', '#94602c', '#cf9a52', '#f0cf90'), .024, base=.012, mod=lambda X, Y: .28 * (np.abs(sin(l.inv(X, Y)[0] * 190 + l.inv(X, Y)[1] * 150) * sin(l.inv(X, Y)[0] * 190 - l.inv(X, Y)[1] * 150)) - .4)); [fio_(F, l(curva([(0, -.008), (s * .020, -.030), (s * .012, -.060), (s * .030, -.086)], 6, False)), [.005, .011, .009, .010], ('#5a1f3c', '#8a3a5c', '#c98aa2'), base=.014) for s in (1, -1)]; [hera(F, l.em(s * .012, -.006, -s * 1.9), .030, ('#22382c', '#4a6a42', '#86a062', '#c6d096')) for s in (1, -1)]

def romas(F, x, y):
    """Two pomegranates and a fig, someone's wages."""
    for X, R, T in ((x + .02, .034, ('#4a1414', '#a03a2c', '#d97a50', '#f6c89c')), (x + .085, .030, ('#5a2a14', '#b8623a', '#e39c60', '#f9dca8'))):
        vol(F, bola(X, y + R, R, 30), T, R, R * .9, base=.006); [vol(F, [(X - .004 + s * .004, y + R * 1.90), (X + s * .012, y + R * 2.38), (X + .004 + s * .004, y + R * 1.90)], T, .004, base=.012) for s in (-1, 0, 1)]


# ------------------------------ the strong room's wall ------------------------------
def silhar(P):
    """Four courses of great blocks, their faces left rough inside a drawn margin, every joint tied across with an iron cramp set in lead. 2.4 × 2.4 m, it tiles."""
    W = 2.4; F = Folha(W, W, 1, 2, em_y=True, seed=71, W=PX(1024), H=PX(1024)); pronta(F); ny, nx = F.ny, F.nx; r = np.random.default_rng(9); px = F.px; X, Y = (np.arange(nx) + .5)[None] / px, (ny - .5 - np.arange(ny))[:, None] / px; ns = lambda p, s, o=4: nuv(ny, nx, p * px, s, o, wy=True)
    ys = [0, .62, 1.18, 1.82, 2.4]; juntas = [(.10, 1.36), (.72, 1.86), (.02, 1.12), (.56, 1.92)]; d = np.full((ny, nx), 9., np.float32); id_ = np.zeros((ny, nx), int); tons = ['#9c9486', '#8e877a', '#a69c8a', '#857f74', '#9b8f7e', '#949087', '#ada392', '#8a8376']; gx = ns(.10, 1, 2) * .0016
    for i in range(4):
        dy = np.minimum(Y - ys[i], ys[i + 1] - Y); a, b = juntas[i]; f = (dy >= 0)
        for j, (x0, w) in enumerate(((a, b - a), (b, W - b + a))): q = (X - x0) % W; k = f & (q < w); dx = np.minimum(q, w - q); D = np.minimum(dx, dy * np.ones_like(dx)) + gx; d = np.where(k, D, d); id_ = np.where(k, i * 2 + j, id_)
    c = np.stack([lin(hexa(t)) for t in tons])[id_]; tilt = r.normal(0, .0016, (8, 2)); camada = rumo(ny, nx, .5 * px, .018 * px, .03, 5, 4); nuvem = ns(.5, 6); grao = ns(.012, 7, 3); c = c * (1 + camada * .13 + nuvem * .13 + grao * .07)[..., None]; c = c + (lin(hexa('#8a6a4a')) - c) * (suave(.3, 1.2, ns(.45, 8) + camada * .4) * .30)[..., None]
    roto = d + ns(.075, 14, 4) * .020 + ns(.02, 15, 2) * .005; margem = suave(.050, .060, roto); bruto = margem * (.35 + .65 * suave(.05, .16, roto)); pontas = np.minimum(ns(.026, 9, 2), .5); golpe = rumo(ny, nx, .050 * px, .0055 * px, .95, 10, 1); fino = np.abs(sin((X * .55 + Y) * 2 * pi / .0125 + ns(.10, 16, 2) * 1.5)) * (.6 + .4 * ns(.05, 17, 2))
    F.z = (suave(.0025, .0085, d) * .018 + bruto * (.020 + ns(.17, 11, 5) * .018 + pontas * .0055 + golpe * .0040) + (1 - margem) * suave(.004, .012, d) * fino * .0011 + tilt[id_, 0] * (X - .5 * W) * 0 + ns(.02, 12, 3) * .0006).astype(np.float32); furo = suave(1.15, 1.5, ns(.022, 13, 2) + .35 * camada) * margem; F.z -= furo * .006
    F.c = (c * (1 - .72 * suave(.005, .0015, d))[..., None] * (1 - furo * .35)[..., None] * (1 - (margem * (1 - margem) * 4) * .16)[..., None] * (1 + .05 * (1 - margem))[..., None]).astype(np.float32); F.r = np.clip(.80 + grao * .08 - (1 - margem) * .08, .5, 1).astype(np.float32); F.nua = F.c.copy()
    # the cramps: a double swallow's tail of iron over each upright joint, in its bed of lead, its rust run down the stone
    FE = ('#26231f', '#46413c', '#6d6862', '#a19a92')
    for i in range(4):
        for j, x in enumerate(juntas[i]):
            y = (ys[i] + ys[i + 1]) / 2 + r.uniform(-.01, .01); L = Lugar(x, y, r.normal(0, .012)); fo = lambda e: np.array([(-.150 - e, -.046 - e), (-.150 - e, .046 + e), (-.030, .017 + e), (.030, .017 + e), (.150 + e, .046 + e), (.150 + e, -.046 - e), (.030, -.017 - e), (-.030, -.017 - e)])
            cama = F.mascara(lambda cv, p: cv.drawPath(mo.via(L(fo(.055)), True), p)); cama = nd.gaussian_filter(cama, .012 * px, mode='wrap'); cama = cama + ns(.05, 30 + i * 2 + j, 3) * .16 * (cama > .02); alvo = .0155 + golpe * .0005; F.z += (alvo - F.z) * suave(.38, .66, cama)          # (the rough face dressed flat where the iron lies)
            esc = F.mascara(lambda cv, p: [cv.drawPath(mo.via(mo_fita(L([(q, -.03), (q + s_ * .006, -.03 - l_ * .5), (q - s_ * .004, -.03 - l_)]), [.022, .015, .003]), True), p) for q, l_, s_ in ((-.13, .19, 1), (-.09, .12, -1), (.10, .22, 1), (.135, .13, -1), (.02, .10, 1))]); esc = nd.gaussian_filter(esc, .006 * px, mode='wrap') * (.6 + .5 * ns(.03, 20 + i * 2 + j, 3)); F.c += (lin(hexa('#7a4526')) - F.c) * np.clip(esc * .62 + suave(.3, 1, cama) * .16, 0, 1)[..., None]
            vol(F, L(fo(.013)), ('#55565a', '#7d7f84', '#a3a5a8', '#c9cacb'), .008, .004, asp=.55, base=.0150, plano=.42); vol(F, L(fo(0)), FE, .010, .009, asp=.52, metal=1, base=.0175, plano=.46, mod=lambda X_, Y_: .05); [vol(F, L(bola(q, 0, .0165, 26)), FE, .016, .012, asp=.46, metal=1, base=.026, plano=.52) for q in (-.105, .105)]
    F.c = np.clip(F.c, 0, .8).astype(np.float32); pe = F.m < .5; f = np.clip(F.fundos(.010) + .5 * F.fundos(.03), 0, 1); F.c *= 1 - (f * np.where(pe, .42, .25))[..., None]; F.c *= (1 + F.quinas(.004) * .16)[..., None]; F.z = nd.gaussian_filter(F.z, .8, mode='wrap').astype(np.float32); P.tile('silhar', 'silhar', (W, W)); return F.assa()


FAZ = {'chao-da-festa': chao_da_festa, 'negro': negro, 'negro-vistas': vistas, 'mascaras': mascaras, 'silhar': silhar}
GUARDA = {'chao-da-festa': dict(heroi=1, a=('webp', 22), n=('jpeg', 38), o=('webp', 12, 8)), 'negro': dict(heroi=1, a=('webp', 74), n=('webp', 30, 2), o=('webp', 20, 2)), 'negro-vistas': dict(heroi=1, a=('webp', 80), n=('webp', 30, 2), o=('webp', 20, 2)),
    'mascaras': dict(heroi=1, a=('webp', 76), n=('webp', 60), o=('webp', 30)), 'silhar': dict(a=('webp', 66), n=('webp', 55), o=('webp', 30))}
if __name__ == '__main__': of.banca(FAZ, GUARDA, '-2')
