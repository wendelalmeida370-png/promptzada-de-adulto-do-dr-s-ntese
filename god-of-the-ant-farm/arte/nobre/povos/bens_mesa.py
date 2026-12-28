# bens_mesa: the plain things a house sets out and a guest brings, in the pack every people shares (js/nobre-bens-mesa.js, its group «mesa»): the
# basket of withies and what fills it — fruit, eggs, shells —, the sack of grain, the jar of flowers, a child's little horse on wheels. Each the
# twin of a thing of the workshop (arte/blender/deco_coisas.py, deco_poder.py): inside its box, its foot at 0. The same hand as the treasury's and
# another purse (D-1226): sacking, a patch, clay, wood cut with a knife.
#   python povos/bens_mesa.py mesa ver   |   python povos/bens_mesa.py pacote          (the drafts: NOBRE_RASCUNHO)
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(AQUI), AQUI]
import bens as B, bens_casa as C, forma as f, tinta as t
from banca import T, TAM, assa
from forma import TAU, junta, passo
from atelie import Atelie
from bens import RNG, acima, tom
from bens_casa import F32, corda, fora, liso, n_, via

A = Atelie('bens', Q0=dict(a=56, n=58, o=70), grupo='mesa'); feito = A.feito; I = np.eye(4); GA = math.pi * (3 - 5 ** .5)
rd = lambda x, y, z, e, s, o=2: t.ruido(np.stack(np.broadcast_arrays(x, y, z), -1).astype(F32), e, s, o) - .5   # (a noise about 0)
def bola(nu, nv, forma, **A_):
    """A closed round thing: forma(u, v) → its points, u round it, v from its top down (nv of them, or these); its faces out."""
    u, v = np.meshgrid(np.linspace(0, TAU, nu + 1), np.linspace(0, math.pi, nv) if np.isscalar(nv) else np.asarray(nv, float), indexing='ij'); P = forma(u, v); return fora(f.limpa(f.grade(P, uv=np.stack([u * .03, -v * .03], -1), A={k: np.broadcast_to(np.asarray(g(u, v), F32), u.shape).ravel() for k, g in A_.items()})), P.reshape(-1, 3).mean(0))
def nas(d, U): U = np.asarray(U, float); return np.stack([np.sin(U[1]) * np.sin(U[0]), np.cos(U[1]), np.sin(U[1]) * np.cos(U[0])], -1) * d


# ------------------------------ the basket ------------------------------
HB = .166
def cesto(b):
    """Withies: the weavers go before one stake and behind the next, two rows of them dyed, the border plaited, the handle of three rods twisted."""
    N, vo = 30, .0078; K = np.array([(.070, .0), (.099, .0), (.110, .009), (.121, .036), (.135, .084), (.1465, .136), (.1492, HB), (.1435, HB), (.1395, .150), (.128, .100), (.112, .060)]); pr = liso(K, n_(430, 80))
    def trama_(u, v, a, y):
        k = v / vo; r = np.floor(k); c = np.abs(np.sin(math.pi * k)) ** .62; p = a * N / TAU; o = np.cos(math.pi * (p + r)); e = np.exp(-(((p + .5) % 1 - .5) / .17) ** 2); pe = passo(.004, .014, y); q = rd(a * .3, r * .7, 0 * a, .06, 4, 2)
        return ((.0027 * c * (.46 + .54 * o) + .0017 * e * np.clip(-o, 0, 1)) * pe + .0008 * rd(np.sin(a) * .13, v, np.cos(a) * .13, .010, 3) + .0050 * rd(np.sin(a) * .13, v, np.cos(a) * .13, .14, 5, 1) * passo(.02, .10, y)), dict(listra=np.clip(1 - c * (.62 + .38 * o) - .5 * e * np.clip(-o, 0, 1), 0, 1), fita=((r % 100 >= 27) & (r % 100 <= 28)) * 1.0 * (v < 0.31), tom=np.clip(.5 + q * 1.3, 0, 1))
    borda = corda(B.roda(.1466, n_(420, 60), HB + .001), .0090, TAU * .1466 / 30, lados=26, fecha=True); borda.A['tom'] = np.full(len(borda.V), .62, F32)
    b.poe('cesto-corpo', [f.torno(pr, n_(1080, 120), trama_), borda], f.torno_leve([(.099, .0), (.1125, .010), (.1375, .086), (.1530, HB - .008), (.1490, HB + .0095), (.1375, HB - .002), (.1220, .078)], 24, quina=62), id=90, gaiola=.0110, peso=.92)
    a = np.linspace(-.05, math.pi + .05, 60); arco = lambda n: (lambda q: np.stack([.1455 * np.cos(q), HB - .002 + .1475 * np.sin(q) ** .92, .004 * np.sin(q * 2)], 1))(np.linspace(.0, math.pi, n)); al = corda(arco(n_(420, 60)), .0092, .034, lados=24); al.A['tom'] = np.full(len(al.V), .45, F32)
    b.poe('cesto-alca', al, f.vara(f.redonda(7, .0093), arco(15)), id=90, gaiola=.0050, peso=1.0)
    ro, q = np.meshgrid(np.linspace(0, 1, 6), np.linspace(0, TAU, 20), indexing='ij'); fu = lambda ro, q: acima(f.limpa(f.grade(np.stack([ro * .130 * np.sin(q), .118 + .010 * (1 - ro), ro * .130 * np.cos(q)], -1), uv=np.stack([ro * np.sin(q), ro * np.cos(q)], -1) * .1))); b.poe('cesto-cama', tom(fu(ro, q), .1), fu(*np.meshgrid([0, 1.0], np.linspace(0, TAU, 17), indexing='ij')), id=91, gaiola=.0100, peso=.35)   # (what lies under the fruit: straw, in the dark)
    b.monta('cesto-vime', ('cesto-corpo', I), ('cesto-alca', I), ('cesto-cama', I), lod=150); b.perto['cesto-vime'] = [((0, .12, 0), .46, 24, 22), ((.05, .12, .11), .17, 24, 14)]


# where the round things lie: a ring against the brim, one within it, one on top — (radius, height, how many, turned)
CAMAS = ((.090, .167, 7, .2), (.034, .181, 3, .9), (.044, .222, 3, 2.0), (.0, .252, 1, .0))
def lugares(r_, R, e=1.0, camas=CAMAS):
    for q, (ra, y, n, g) in enumerate(camas):
        for i in range(n): a = g + TAU * i / n + r_.uniform(-.09, .09); yield q, T(math.sin(a) * ra, y + (e - 1) * R + r_.uniform(-.003, .003), math.cos(a) * ra, r_.uniform(0, TAU), r_.uniform(-.8, .8), r_.uniform(-.8, .8)) @ np.diag([*[r_.uniform(.90, 1.06)] * 3, 1])
def frutas(b):
    """Fruit of the season, whatever the land gives (the world colours it): a dimple, a stalk, a blush where the sun was; three leaves that came with it."""
    R = .0385; r_ = RNG(5)
    def pomo(nu, nv, det, s):
        def forma(u, v):
            c = np.cos(v); r = R * (1 + .035 * np.cos(5 * u + s) * np.sin(v) ** 2 * (1 if det else 0)); y = R * .93 * c * (1 - .10 * c * (c > 0)) - R * .30 * np.exp(-(v / .30) ** 2) + R * .10 * np.exp(-((math.pi - v) / .22) ** 2); q = r * np.sin(v) * (1 + .05 * c); return np.stack([q * np.sin(u), y + (.0011 * rd(np.sin(u) * R, c * R, np.cos(u) * R, .018, 7 + s) if det else 0), q * np.cos(u)], -1)
        if not det: return bola(nu, nv, forma)
        return bola(nu, nv, forma, tom=lambda u, v: np.clip(.55 + .45 * np.cos(u - 1) * np.sin(v) + .8 * rd(np.sin(u) * R, np.cos(v) * R, np.cos(u) * R, .02, 11 + s), 0, 1), nervo=lambda u, v: np.exp(-(v / .26) ** 2) + np.exp(-((math.pi - v) / .16) ** 2), ponta=lambda u, v: passo(.62, .74, rd(np.sin(u) * R, np.cos(v) * R, np.cos(u) * R, .0028, 13 + s, 1) + .5))
    ca = np.array([(.0, R * .55, .0), (.0012, R * .80, .0004), (.0040, R * 1.12, .0010)])
    for s in (0, 1): pe = corda(via(ca, n_(40, 8)), .0014, .02, lados=12); pe.A['listra'] = np.ones(len(pe.V), F32); b.poe('pomo-%d' % s, [pomo(n_(260, 40), n_(150, 26), True, s), pe], f.fecha_normais(pomo(10, 8, False, s).s(1.025), 180), id=92, gaiola=.0085, peso=1.15)
    po = {0: [], 1: []}; [po[i % 2].append(M) for i, (_, M) in enumerate(lugares(r_, R))]; b.monta('cesto-fruta', *[('pomo-%d' % k, *v) for k, v in po.items()], lod=150); b.perto['cesto-fruta'] = [((0, .20, 0), .26, 24, 26)]
    def folha_(n, det): L, w = .078, .040; m = f.folha(L, w, lambda q: (q * .97, .22 * q * q), n=n, fundo=.30, nervura=.08 if det else 0, ponta=1.2, base=.16); m = f.limpa(m); v_ = m.copia(); v_.V = v_.V - m.normais() * .0008; v_.F = v_.F[:, ::-1]; v_.uv = v_.uv + [.05, 0]; v_.A['verso'] = np.ones(len(v_.V), F32); m.A['verso'] = np.zeros(len(m.V), F32); return m, v_
    def nervo(m): u, v = m.uv[:, 0] % .05, m.uv[:, 1]; u = np.where(u > .025, u - .05, u); m.A['nervo'] = np.maximum(passo(.0011, .0005, np.abs(u)), .6 * passo(.22, .05, np.abs(((v - np.abs(u) * 1.0) / .0085) % 1 - .5) * 2)).astype(F32); return m
    b.poe('folha-fruta', junta(*[nervo(m) for m in folha_((n_(110, 22), n_(60, 13)), True)]), junta(*[f.fecha_normais(m, 180) for m in folha_((4, 3), False)]), id=93, gaiola=.0060, peso=1.1)
    b.monta('cesto-folhas', ('folha-fruta', *[T(math.sin(a) * r, y, math.cos(a) * r, a) @ T(0, 0, 0, 0, math.pi / 2 - e) for a, r, y, e in ((.55, .076, .184, .30), (2.75, .070, .192, .12), (4.55, .078, .188, .40))]), lod=6, duplo=True)
def ovos(b):
    """Eggs in their straw."""
    R = .0232; r_ = RNG(8); eg = lambda nu, nv, det: bola(nu, nv, lambda u, v: np.stack([R * np.sin(v) * (1 - .10 * np.cos(v)) * np.sin(u), R * 1.30 * np.cos(v), R * np.sin(v) * (1 - .10 * np.cos(v)) * np.cos(u)], -1), **(dict(tom=lambda u, v: np.clip(.5 + rd(np.sin(u) * R, np.cos(v) * R, np.cos(u) * R, .012, 3), 0, 1), ponta=lambda u, v: passo(.70, .80, rd(np.sin(u) * R, np.cos(v) * R, np.cos(u) * R, .0022, 5, 1) + .5) * .5) if det else {}))
    b.poe('ovo', eg(n_(220, 36), n_(140, 24), True), f.fecha_normais(eg(9, 7, False).s(1.03), 180), id=94, gaiola=.0055, peso=1.2); po = [M for _, M in lugares(r_, R, camas=((.098, .160, 9, .1), (.050, .167, 5, .4), (.0, .173, 1, .0), (.047, .200, 4, .8), (.016, .226, 2, 1.)))]; b.monta('cesto-ovos', ('ovo', *po), lod=230); b.perto['cesto-ovos'] = [((0, .19, 0), .26, 24, 30)]
def conchas(b):
    """Shells from the beach: a fan of ribs, its rings of every year."""
    R = .030; r_ = RNG(9)
    def leque(nr, na, det):
        r, a = np.meshgrid(np.linspace(0, 1, nr), np.linspace(-1.95, 1.95, na), indexing='ij'); k = R * 1.30 * r * (1 - .16 * np.abs(a / 1.95) ** 2.2); x, y = k * np.sin(a) * .92, k * np.cos(a); z = .0135 * np.sin(math.pi * np.clip(r, 0, 1) ** .62) * (1 - .30 * (a / 1.95) ** 2) + .001
        if det: z = z + .0011 * r * np.abs(np.cos(a * 11)) ** .8 - .0006 * r * np.abs(np.sin(r * 17)) ** 6
        P = np.stack([x, y, z], -1); m = f.grade(P, uv=np.stack([a * .015, r * R * 1.3], -1), A=dict(tom=np.broadcast_to(np.clip(.5 + .5 * np.sin(r * 23 + a), 0, 1), r.shape).ravel(), nervo=np.broadcast_to(1 - np.abs(np.cos(a * 11)) ** .5, r.shape).ravel()) if det else {}); m = f.limpa(m)
        if (m.copia().normais() @ np.array([0, 0, 1.0])).mean() < 0: m.F = m.F[:, ::-1]
        v = m.copia(); v.V = v.V - [0, 0, .0012]; v.F = v.F[:, ::-1]; v.uv = v.uv + [.10, 0]; return m, v
    b.poe('concha', junta(*leque(n_(100, 18), n_(300, 44), True)), junta(*[f.fecha_normais(m, 180) for m in leque(4, 10, False)]), id=95, gaiola=.0065, peso=1.1); po = []
    for i, (q, M) in enumerate(lugares(r_, .02, camas=((.096, .170, 8, .1), (.046, .186, 5, .4), (.030, .206, 3, 1.), (.0, .222, 1, .0)))): a = r_.uniform(0, TAU); po.append(T(*M[:3, 3], a, -math.pi / 2 + r_.uniform(-.15, .75)) @ T(0, -.018, 0))
    b.monta('cesto-conchas', ('concha', *po), lod=150, duplo=True); b.perto['cesto-conchas'] = [((0, .19, 0), .26, 24, 30)]


# ------------------------------ the sack ------------------------------
def saca(b):
    """Grain in sacking: it sits on its own weight, bulged over the foot, one side fallen in; the neck drawn by the cord into its folds, the mouth a frill; the seam down its side, a patch sewn over a tear."""
    H = .492; W = .170; yn = .415; Kp = np.array([(.0, .0), (.118, .0), (.146, .014), (.163, .055), (.1690, .120), (.1630, .205), (.1490, .285), (.1180, .350), (.0720, .394), (.0440, yn), (.0480, .428), (.0640, .452), (.0760, .480), (.0800, H), (.0720, .484), (.0480, .452), (.0300, .428), (.0, .424)]); s0 = np.r_[0, np.cumsum(np.hypot(*np.diff(Kp, axis=0).T))]; from_ = lambda i: s0[i] / s0[-1]; from scipy.interpolate import PchipInterpolator as PI_
    def pele(na, v, det):
        a = np.linspace(0, TAU, na + 1); q = np.stack([PI_(s0, Kp[:, i])(np.asarray(v) * s0[-1]) for i in (0, 1)], 1); A_, R = np.meshgrid(a, q[:, 0], indexing='ij'); Y = np.broadcast_to(q[:, 1], A_.shape).copy(); y = Y / H; V_ = np.broadcast_to(np.asarray(v), A_.shape); fora_ = V_ <= from_(13)
        R = R * (1 + (.050 * np.cos(2 * A_ + .5) + .030 * np.cos(3 * A_ + 2.1)) * passo(.86, .55, y) * passo(.0, .10, y)); afunda = np.exp(-((A_ - 2.2) / .75) ** 2 - ((y - .50) / .17) ** 2) + .8 * np.exp(-((A_ - 4.6) / .60) ** 2 - ((y - .42) / .15) ** 2); R = R - .016 * afunda; bab = passo(yn + .006, H, Y) * (y > .84); R = R * (1 + bab * (.20 * np.sin(4 * A_ + 1.1) + .09 * np.sin(7 * A_ + .3))); Y = Y + bab * (.011 * np.sin(4 * A_ + 2.6) + .006 * np.sin(3 * A_)); L_ = {}
        if det:
            x = np.stack([np.sin(A_) * .15, Y, np.cos(A_) * .15], -1).astype(F32); ac = A_ + .20 * np.sin(2 * A_ + y * 2) + .06 * np.sin(7 * A_ + 1); pr = np.exp(-(np.clip(yn - Y, 0, 1) / .085) ** 2) * (Y < yn) + (Y >= yn) * np.exp(-((Y - yn) / .045) ** 2); lo = np.abs(np.cos(ac * 7 + 1.4 * np.sin(y * 7))) ** .7
            R = R * (1 - .27 * pr * (1 - lo)); vg = t.ruido(x * np.array([1, 1.7, 1], F32), .085, 21, 2); ru = np.clip(1 - np.abs(np.sin((y * 5.2 + 1.5 * np.sin(A_ * 1.5 + 1) * .5 + vg * 2.2) * math.pi)) ** .75, 0, 1) ** 1.4; R = R - .0105 * ru * passo(.36, .66, t.ruido(x, .060, 22, 2)) * passo(.84, .58, y) * passo(.02, .16, y) * (.30 + afunda) * (1 - passo(.056, .046, np.maximum(np.abs(((A_ - 5.75 + math.pi) % TAU - math.pi) * .165), np.abs(Y - .165)))) + .0052 * (t.ruido(x, .075, 5, 2) - .5) * passo(.80, .6, y) + .0011 * (t.ruido(x, .0085, 9, 2) - .5) * passo(.70, .45, y) * passo(.01, .06, y)
            # (the seam: its two lips and the stitches over them; the patch: a square laid on, its edge turned in, sewn round with a big needle)
            dz = ((A_ - .62 - .05 * np.sin(y * 6) + math.pi) % TAU - math.pi) * .16; cos_ = np.exp(-(dz / .0042) ** 2) * fora_ * (Y < yn); pt = passo(.35, .15, np.abs((Y / .0135 + dz * 60) % 1 - .5)) * passo(.0085, .0065, np.abs(dz)) * fora_ * (Y < yn - .01)
            rx, ry = ((A_ - 5.75 + math.pi) % TAU - math.pi) * .165, Y - .165; rx, ry = rx * .98 + ry * .16, ry * .98 - rx * .16; dr = np.maximum(np.abs(rx) - .040 - .003 * np.sin(ry * 90), np.abs(ry) - .034 - .002 * np.sin(rx * 110)); rem = passo(.0012, -.0012, dr) * fora_; pr_ = passo(.0044, .0026, np.abs(dr + .0055)) * (np.abs((np.arctan2(ry, rx) * 13 / math.pi) % 1 - .5) < .30) * fora_
            R = R + .0022 * cos_ + .0013 * pt + .0019 * rem + .0009 * passo(.004, .0, np.abs(dr + .003)) * rem + .0011 * pr_; L_ = dict(listra=np.maximum(pt, pr_).ravel().astype(F32), fita=rem.ravel().astype(F32), nervo=(np.clip(cos_ - pt, 0, 1) * .8).ravel().astype(F32), dobra=(pr * (1 - lo)).ravel().astype(F32))
        X = np.stack([R * np.sin(A_), Y, R * np.cos(A_) * .87], -1); m = f.limpa(f.grade(X, uv=np.stack([A_ * .150, V_ * s0[-1]], -1), A=L_)); q = m.V[:, 1] / H; m.V = m.V + np.stack([.016 * q ** 2 * passo(.3, 1.0, q), 0 * q, .008 * q ** 2], 1); return m
    b.poe('saca-pano', pele(n_(620, 90), np.linspace(from_(1) * .35, 1, n_(470, 80)), True), f.fecha_normais(pele(22, [from_(1) * .75, from_(2), from_(3), from_(4), from_(5), from_(6), from_(7), from_(8), from_(9), from_(11), from_(13), from_(15), 1.0], False), 89), id=96, gaiola=.0200, peso=.62)
    incl = lambda V: V + np.stack([.016 * (V[:, 1] / H) ** 2 * passo(.3, 1.0, V[:, 1] / H), 0 * V[:, 0], .008 * (V[:, 1] / H) ** 2], 1); Rn = .0465
    achata = lambda P: np.asarray(P, float) * [1, 1, .90]; C_ = achata(B.roda(Rn, n_(300, 60), yn - .0065, 0, 2.05, .0125, False)); no = [corda(achata(via(P, n_(140, 30))), .0046, .016) for P in ([(.006, yn, Rn + .002), (-.008, yn + .006, Rn + .009), (-.016, yn - .012, Rn + .016), (-.020, yn - .070, .102), (-.026, yn - .105, .126)], [(-.006, yn, Rn + .002), (.010, yn + .004, Rn + .010), (.020, yn - .010, Rn + .018), (.034, yn - .050, .094)], [(-.010, yn - .004, Rn + .004), (.0, yn + .007, Rn + .011), (.010, yn - .003, Rn + .005)])]
    al = junta(corda(C_, .0050, .016), *no); al.V = incl(al.V); le = junta(f.torno_leve([(Rn - .002, yn - .0125), (Rn + .0060, yn - .0065), (Rn + .0060, yn + .0065), (Rn - .002, yn + .0125)], 14, quina=89).s(1, 1, .90), *[f.vara(f.redonda(3, .0062), achata(via(P, 5))) for P in ([(.006, yn, Rn + .002), (-.008, yn + .006, Rn + .009), (-.016, yn - .012, Rn + .016), (-.020, yn - .070, .102), (-.026, yn - .105, .126)], [(-.006, yn, Rn + .002), (.010, yn + .004, Rn + .010), (.020, yn - .010, Rn + .018), (.034, yn - .050, .094)])]); le.V = incl(le.V)
    b.poe('saca-corda', al, le, id=97, gaiola=.0080, peso=.8); b.monta('saca', ('saca-pano', I), lod=140); b.monta('saca-corda', ('saca-corda', I), lod=44); b.perto['saca'] = [((0, .24, 0), .62, -20, 12), ((-.06, .18, .10), .24, -26, 10)]


# ------------------------------ the jar of flowers ------------------------------
def vaso(b):
    """A small jar of the kitchen's, and in it what was picked on the way: windflowers, daisies, three spikes of hyacinth, long leaves."""
    H = .150; K = np.array([(.0, .0), (.034, .0), (.0385, .005), (.0530, .032), (.0612, .066), (.0580, .094), (.0430, .122), (.0368, .137), (.0400, .147), (.0450, H), (.0400, H + .0005), (.0335, .140), (.0320, .120)]); pr = liso(K[1:], n_(300, 60)); r_ = RNG(23)
    def rel(u, v, a, y): q = np.stack([u, v, 0 * u], -1).astype(F32); return .00022 * np.sin(v * 1250 + 1.6 * np.sin(a * 2)) * (.3 + 1.3 * t.ruido(q, .05, 5, 1)) + .0010 * (t.ruido(q, .035, 2, 3) - .5) - .0011 * passo(.0010, .0003, np.abs(y - .097)) - .0011 * passo(.0010, .0003, np.abs(y - .1015)) - .0009 * passo(.0010, .0003, np.abs(y - .084 - .0040 * np.sin(a * 11))) * (y > .07), dict(listra=passo(.0025, .0005, np.abs(y - .0992)) * 1.0)
    b.poe('vaso-barro', f.torno(pr, n_(420, 70), rel), f.torno_leve(K[[1, 3, 4, 5, 7, 9, 11, 12]], 20, quina=70), id=98, gaiola=.0055, peso=1.0); ro = lambda n: acima(f.limpa(f.grade((lambda r, q: np.stack([r * .035 * np.sin(q), .128 + 0 * r, r * .035 * np.cos(q)], -1))(*np.meshgrid([0, 1.0], np.linspace(0, TAU, n), indexing='ij')), uv=None))); q = ro(16); q.uv = q.V[:, [0, 2]]; q2 = ro(30); q2.uv = q2.V[:, [0, 2]]; b.poe('vaso-escuro', q2, q, id=99, gaiola=.0040, peso=.4); b.monta('vaso', ('vaso-barro', I), ('vaso-escuro', I), lod=0); b.perto['vaso'] = [((0, .08, 0), .24, 20, 16)]
    # (where the flowers stand: a loose dome over the mouth, each looking out its own way; what kind each is)
    N = 13; onde = []
    for i in range(N): q = math.sqrt((i + .35) / N); g = i * GA + .3; onde.append((np.array([math.sin(g) * q * .100, .338 - .108 * q * q - (.018 if i % 2 else 0) + r_.uniform(-.006, .006), math.cos(g) * q * .100]), g, q))
    def vira(P, g, q, e=1.0, rola=0.0): n = f.nrm(np.array([math.sin(g) * q * 1.05, 1.0, math.cos(g) * q * 1.05])); x = f.nrm(np.cross(n, [math.cos(g), .02, -math.sin(g)])); M = np.eye(4); c, s = math.cos(rola), math.sin(rola); z = np.cross(x, n); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = (x * c + z * s) * e, n * e, (z * c - x * s) * e, P; return M
    def petala(L, w, ergue, lip, ang, r0, n, det, cor_):   # (one petal, both its faces, from the flower's middle outward)
        s, v = np.meshgrid(np.linspace(-1, 1, n[0]), np.linspace(0, 1, n[1]), indexing='ij'); la = w / 2 * np.sin(math.pi * np.clip(v, .04, 1) ** .72 * .90) ** .75 * (1 - .12 * np.abs(s) * v); r = r0 + v * L; y = ergue * L * np.sin(v * 1.9) + lip * L * v ** 3 + .16 * w * s * s * v + (.0009 * np.sin(s * 9 + ang * 3) * v if det else 0); x_, z_ = s * la, r; c_, s_ = math.cos(ang), math.sin(ang); P = np.stack([x_ * c_ + z_ * s_, y, -x_ * s_ + z_ * c_], -1); g = f.grade(P, uv=np.stack([s * w / 2, v * L], -1), A=dict(ponta=v.ravel(), nervo=(.6 * passo(.20, .05, np.abs((s * 4 + .5) % 1 - .5))).ravel(), tom=np.full(s.size, cor_), verso=np.zeros(s.size))); g = f.limpa(g)
        if (g.copia().normais()[:, 1]).mean() < 0: g.F = g.F[:, ::-1]
        k = g.copia(); k.V = k.V - g.normais() * .0004; k.F = k.F[:, ::-1]; k.A['verso'] = np.ones(len(k.V), F32); return [g, k]
    def miolo(R, h, n, det): m = bola(n[0], n[1], lambda u, v: np.stack([R * np.sin(v) * np.sin(u), h * np.cos(v) + .0022, R * np.sin(v) * np.cos(u)], -1) * (1 + (.10 * np.sin(u * 13 + v * 9) * np.sin(v * 21) if det else 0))[..., None] if det else np.stack([R * np.sin(v) * np.sin(u), h * np.cos(v) + .0022, R * np.sin(v) * np.cos(u)], -1)); m.A['listra'] = np.ones(len(m.V), F32); return m
    n1 = (n_(34, 9), n_(48, 12)); marg = junta(*[q for i in range(14) for q in petala(.0205, .0092, .10 + .05 * (i % 2), -.20, i * TAU / 14 + .05 * math.sin(i * 5), .0045, n1, True, .5 + .3 * math.sin(i * 7))], miolo(.0074, .0044, (n_(90, 20), n_(50, 12)), True)); b.poe('flor-marg', marg, f.fecha_normais(f.torno_leve([(.0, -.0040), (.0245, .0002), (.0130, .0040), (.0, .0072)], 11, quina=89), 89), id=100, gaiola=.0080, peso=1.7)
    n2 = (n_(60, 12), n_(56, 12)); anem = junta(*[q for j, (k, L, e) in enumerate(((4, .0275, .42), (4, .0245, .60))) for i in range(k) for q in petala(L, .0285, e, -.12, i * TAU / k + j * .72, .0030, n2, True, .35 + .3 * j)], miolo(.0062, .0052, (n_(70, 18), n_(44, 12)), True), *[tom(corda(via([(0, .003, 0), (math.sin(a) * .006, .0080, math.cos(a) * .006), (math.sin(a) * .0110, .0088, math.cos(a) * .0110)], n_(20, 6)), .0006, .02, lados=9), 0) for a in np.arange(20) * TAU / 20]); b.poe('flor-anem', anem, f.fecha_normais(f.torno_leve([(.0, -.0045), (.0165, .0040), (.0280, .0135), (.0140, .0085), (.0, .0085)], 10, quina=89), 89), id=101, gaiola=.0110, peso=1.7)
    # (the hyacinth: thirty bells round its stalk, the lowest open)
    sino = lambda R, h, n: junta(*[q for i in range(5) for q in petala(h, .0065, .10, .30, i * TAU / 5, .0015, n, True, .5)]); esp = [corda(np.array([(0, -.050, 0), (0, .0, 0), (0, .040, 0)]), .0024, .03, lados=12)]; esp[0].A['fita'] = np.ones(len(esp[0].V), F32)
    for i in range(34): u = (i + .5) / 34; a = i * GA; y = -.040 + .082 * u; r = .0120 * math.sin(math.pi * min(1, (1.06 - u) * 1.05 + .06) * .62) + .002; M = np.eye(4); n = f.nrm(np.array([math.sin(a), .35 + .5 * u, math.cos(a)])); x = f.nrm(np.cross(n, [0, 1, 0])); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, n, np.cross(x, n), [math.sin(a) * r * .45, y, math.cos(a) * r * .45]; esp.append(sino(0, .0105 * (1.05 - .45 * u), (n_(14, 5), n_(20, 6))).move(M))
    b.poe('flor-jacinto', junta(*esp), f.fecha_normais(f.torno_leve([(.0030, -.050), (.0158, -.034), (.0145, .012), (.0088, .033), (.0, .046)], 8, quina=89), 89), id=102, gaiola=.0100, peso=1.5)
    tipo = ['anem', 'marg', 'jacinto', 'marg', 'anem', 'marg', 'anem', 'jacinto', 'marg', 'anem', 'marg', 'jacinto', 'marg']; por = {}
    for k, (P, g, q) in zip(tipo, onde): por.setdefault(k, []).append(vira(P - [0, .012 if k == 'jacinto' else 0, 0], g, q * (.45 if k == 'jacinto' else 1), {'marg': 1.0, 'anem': 1.0, 'jacinto': 1.05}[k] * r_.uniform(.92, 1.08), r_.uniform(0, TAU)))
    # (the stalks, and the leaves arching out of the mouth, folded along their rib)
    ha, hl = [], []
    for (P, g, q), k in zip(onde, tipo): pts = [(P[0] * .12, .118, P[2] * .12), (P[0] * .48, .118 + (P[1] - .118) * .58, P[2] * .48), tuple(P - [0, .004, 0])]; ha.append(tom(corda(via(pts, n_(120, 20)), .0019, .05, lados=14), .3 + .4 * r_.uniform())); hl.append(f.vara(f.redonda(3, .0027), via(pts, 3)))
    b.poe('vaso-hastes', junta(*ha), junta(*hl), id=103, gaiola=.0052, peso=.9)
    def lam(L, w, arco, n, det):
        s, v = np.meshgrid(np.linspace(-1, 1, n[0]), np.linspace(0, 1, n[1]), indexing='ij'); la = w / 2 * np.sin(math.pi * np.clip(v * .93 + .07, 0, 1) ** .8) ** .7; y = L * (v * .86 - arco * v ** 2.6); z = L * .62 * v ** 1.7 - .30 * w * (1 - np.abs(s)) * (1 - v) + (.0010 * np.sin(v * 30 + s * 2) if det else 0); g = f.limpa(f.grade(np.stack([s * la, y, z], -1), uv=np.stack([s * w / 2, v * L], -1), A=dict(ponta=v.ravel(), nervo=np.maximum(passo(.10, .03, np.abs(s)), .4 * passo(.25, .06, np.abs((s * 6 + .5) % 1 - .5))).ravel(), verso=np.zeros(s.size), tom=np.full(s.size, .5)) if det else {}))
        if (g.copia().normais()[:, 2]).mean() > 0: g.F = g.F[:, ::-1]
        k = g.copia(); k.V = k.V - g.normais() * .0005; k.F = k.F[:, ::-1]; k.uv = k.uv + [w * 1.2, 0]
        if det: k.A['verso'] = np.ones(len(k.V), F32)
        return g, k
    fo = {0: [], 1: []}
    for s, (L, w, ar) in enumerate(((.185, .021, .40), (.150, .017, .62))): b.poe('vaso-folha-%d' % s, junta(*lam(L, w, ar, (n_(40, 9), n_(170, 26)), True)), junta(*[f.fecha_normais(m, 180) for m in lam(L, w, ar, (3, 4), False)]), id=103, gaiola=.0070, peso=1.0)
    for i in range(7): g = i * GA * 1.7 + .4; fo[i % 2].append(T(math.sin(g) * .016, .128, math.cos(g) * .016, g, r_.uniform(-.22, .10)) @ np.diag([*[r_.uniform(.88, 1.08)] * 3, 1]))
    b.monta('flores', *[('flor-' + k, *v) for k, v in por.items()], ('vaso-hastes', I), *[('vaso-folha-%d' % k, *v) for k, v in fo.items()], lod=120, duplo=True); b.perto['flores'] = [((0, .27, 0), .30, 20, 24), ((0, .30, .03), .16, 24, 40)]


# ------------------------------ the toy ------------------------------
def cavalinho(b):
    """A little horse cut with a knife, on four wheels: a red cloth painted on its back, its bridle, its mane burnt dark; the paint gone where a hand holds it."""
    from scipy.interpolate import PchipInterpolator as PI_
    faca = lambda V, e, s, k: k * (np.round(t.ruido(V.astype(F32), e, s, 1) * 5) / 5 - .5) + .0005 * (t.ruido(V.astype(F32), .004, s + 1, 2) - .5)   # (the flats the blade leaves)
    def corpo(Q, n): Q = np.array(Q, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q[:, :3], axis=0), axis=1))]; q = np.linspace(0, 1, n); return via(Q[:, :3], n), np.stack([PI_(s / s[-1], Q[:, i])(q) for i in (4, 3)], 1)   # (its sections: the middle, half its height, half its width)
    def alto(Q, nl, ns): c, e = corpo(Q, nl); return f.varre(f.redonda(ns), c, escala=e, up=(0, 0, 1))
    def baixo(Q, nl, ns): c, e = corpo(Q, nl); return f.vara(f.redonda(ns), c, escala=e * 1.03, up=(0, 0, 1), pontas=True)
    for nome, Q, nl, ll, ls in (('tronco', [(-.066, .078, 0, .0050, .0040), (-.062, .080, 0, .0175, .0155), (-.040, .083, 0, .0215, .0190), (-.010, .080, 0, .0190, .0178), (.022, .082, 0, .0205, .0182), (.042, .086, 0, .0190, .0145), (.052, .088, 0, .0080, .0050)], 220, 7, 7),
      ('pescoco', [(.030, .078, 0, .0190, .0150), (.046, .100, 0, .0172, .0120), (.056, .122, 0, .0135, .0095), (.063, .140, 0, .0108, .0084), (.069, .149, 0, .0060, .0050)], 150, 4, 6), ('cabeca', [(.056, .146, 0, .0070, .0056), (.064, .143, 0, .0115, .0092), (.078, .134, 0, .0098, .0080), (.091, .124, 0, .0078, .0070), (.0975, .119, 0, .0040, .0036)], 130, 5, 6)):
        al = alto(Q, n_(nl, 30), n_(150, 26)); b.poe('cavalo-' + nome, al.desloca(faca(al.V, .013, 3, .0016)), f.fecha_normais(baixo(Q, ll, ls), 89), id=104, gaiola=.0095, peso=1.2)
    PR = [[(x, .072, z * .8, .0095, .0072), (x + .001, .050, z, .0070, .0055), (x, .030, z * 1.05, .0058, .0048), (x, .013, z * 1.08, .0066, .0056)] for x in (-.046, .034) for z in (-.0115, .0115)]; al = []
    for Q in PR: m = alto(Q, n_(90, 14), n_(60, 14)); al.append(m.desloca(faca(m.V, .010, 7, .0010)))
    b.poe('cavalo-pernas', junta(*al), junta(*[(lambda c, e: f.vara(f.redonda(4), c, escala=e * 1.12, up=(0, 0, 1)))(*corpo(Q, 3)) for Q in PR]), id=104, gaiola=.0050, peso=1.0)
    # (the mane, a comb of notches down the neck; the tail; the ears)
    ORE = [T(.0605, .1490, s * .0062, 0, s * .28, -.30) for s in (1, -1)]; ore = [f.torno([(.0, -.004), (.0042, .0), (.0036, .006), (.0, .0125)], n_(40, 9)).move(M) for M in ORE]; RABO = [(-.062, .088, 0), (-.074, .086, 0), (-.081, .070, 0), (-.083, .044, 0)]; cau = via(RABO, n_(90, 14)); rabo = corda(cau, 1.0, .05, lados=16, escala=np.interp(np.linspace(0, 1, len(cau)), [0, .3, .7, 1], [.0055, .0072, .0062, .0022])); cr = []
    for i in range(15): q = i / 14; P = np.array([.0215, .0965, 0]) * (1 - q) + np.array([.0570, .1525, 0]) * q + np.array([.0015, -.0015, 0]) * math.sin(q * math.pi); cr.append(f.torno([(.0, -.0050), (.0052, -.002), (.0046, .0055), (.0, .0100)], n_(24, 8)).s(1, 1, .62).move(T(*P, 0, 0, .80)))
    b.poe('cavalo-pelo', junta(*cr, rabo, *ore), junta(f.vara(f.redonda(4), np.array([(.0185, .0945, 0), (.0395, .1240, 0), (.0585, .1545, 0)]), escala=np.array([(.0060, .0036), (.0075, .0040), (.0050, .0034)]), up=(-.7, .7, 0), pontas=True), f.vara(f.redonda(4), via(RABO, 4), escala=np.array([.0062, .0080, .0076, .0030]), pontas=True), *[f.torno_leve([(.0046, -.001), (.0, .0130)], 4, quina=89).move(M) for M in ORE]), id=105, gaiola=.0068, peso=1.1)
    # (a wheel, its hub; a ring and a cross painted on it; the two axles)
    R, e = .0175, .0038; pr = [(.0, -e), (R - .0010, -e), (R, -e + .0010), (R, e - .0010), (R - .0010, e), (.0044, e), (.0040, e + .0020), (.0, e + .0022)]; pf = np.concatenate([np.linspace(p, q, max(2, int(np.hypot(q[0] - p[0], q[1] - p[1]) / .0005) + 1))[:-1] for p, q in zip(pr, pr[1:])] + [[pr[-1]]]); m = f.torno(pf, n_(260, 40), lambda u, v, a, y: .0004 * rd(np.sin(a) * .017, y, np.cos(a) * .017, .004, 9)); x, z = m.V[:, 0], m.V[:, 2]; r = np.hypot(x, z)
    m.A['listra'] = np.maximum(passo(.0011, .0006, np.abs(r - .0128)), passo(.0011, .0006, np.minimum(np.abs(x), np.abs(z))) * (r > .0050) * (r < .0122)).astype(F32); b.poe('cavalo-roda', m, f.torno_leve([(.0, -e), (R, -e), (R, e), (.0, e + .0016)], 18, quina=40), id=106, gaiola=.0040, peso=1.2)
    b.poe('cavalo-eixo', f.torno([(.0, -.030), (.0030, -.030), (.0030, .030), (.0, .030)], n_(40, 10)), f.torno_leve([(.0032, -.022), (.0032, .022)], 4, quina=89), id=104, gaiola=.0030, peso=.5)
    b.monta('brinquedo', *[('cavalo-' + k, I) for k in ('tronco', 'pescoco', 'cabeca', 'pernas', 'pelo')], ('cavalo-roda', *[T(x, R + .0003, s * .0205, 0 if s > 0 else math.pi, math.pi / 2) @ T(0, 0, 0, 50 * x + s) for x in (-.046, .034) for s in (1, -1)]), ('cavalo-eixo', *[T(x, R + .0003, 0, 0, math.pi / 2) for x in (-.046, .034)]), lod=236); b.perto['brinquedo'] = [((.005, .08, 0), .24, 24, 14)]


# ------------------------------ the paint ------------------------------
@feito
def mesa(tam=TAM or 1024):
    r = A.assado('mesa', lambda: assa((cesto, frutas, ovos, conchas, saca, vaso, cavalinho), tam, ('listra', 'fita', 'tom', 'nervo', 'ponta', 'verso', 'dobra'))); T_ = B.limpo(t.Tela(r[1], r[2])); P = T_.P; i = T_.id; K = lambda k: T_[k][..., None]; L = t.lin; n = t.ruido(P, .013, 3, 3)[..., None]; q = t.ruido(P, .0018, 5, 1)[..., None]; fu = np.clip(T_.fundo * .9 + (1 - T_.AO) * .5, 0, 1)[..., None]; fi = 1 + (q - .5) * .22; F_ = lambda v: F32(v)
    # (the withies: each its own shade, black between them, two rows out of the dyer's pot; the straw under the fruit)
    c = t.mist(L('#8a5a2a'), L('#d3a564'), np.clip(K('tom') * 1.1 + (n - .5) * .5, 0, 1)); c = t.mist(c, L('#6f2a1a') * (.8 + .5 * q), K('fita') * .92); c = t.mist(c, L('#1d1008'), np.clip(K('listra') * .85 + fu * .8, 0, 1) * .92) * fi; T_.poe((c, .58 + .16 * (q[..., 0] - .5) + .2 * K('listra')[..., 0], 0.0, (q[..., 0] - .5) * F_(.0002)), i(90)); T_.poe((L('#2a1c0c') * fi, .95, 0.0, 0.0), i(91))
    # (what fills it, neutral: the world says its colour)
    um = np.ones(3, F32); c = um * .74 * (.66 + .58 * K('tom')) * (1 + (n - .5) * .22); c = t.mist(c, um * .95, K('ponta') * .30); c = t.mist(c, um * np.array([.34, .24, .14], F32), np.clip(K('nervo') * .8, 0, 1)); c = t.mist(c, um * np.array([.16, .10, .05], F32), K('listra')) * (1 - .55 * fu); T_.poe((c, .34 + .20 * n[..., 0] + .3 * K('nervo')[..., 0], 0.0, 0.0), i(92))
    c = t.mist(L('#2f5220'), L('#7d9a3e'), np.clip(n * 1.2 - .1, 0, 1)); c = t.mist(c, L('#b3bf72'), K('nervo') * .6); c = t.mist(c, L('#97a56c'), K('verso') * .75) * (1 - .6 * fu); T_.poe((c * (1 + (q - .5) * .14), .44 + .2 * K('verso')[..., 0], 0.0, 0.0), i(93))
    c = um * .78 * (.92 + .16 * K('tom')); c = t.mist(c, um * np.array([.40, .28, .18], F32), K('ponta')) * (1 - .55 * fu); T_.poe((c, .52, 0.0, 0.0), i(94)); c = um * .80 * (.74 + .42 * K('tom')) * (1 - .34 * K('nervo')) * (1 - .55 * fu); T_.poe((c, .38 + .2 * n[..., 0], 0.0, 0.0), i(95))
    # (the sack: its threads, the needle's stitches, the patch of another cloth, the dust of the floor at its foot)
    c, ru, m, h = C.trama(T_, .76, .0034, .22, 61, .62); c = t.mist(c, c * np.array([.80, .84, .92], F32) * .82, K('fita')); c = t.mist(c, um * .92, K('listra') * .85); c = c * (1 - .42 * K('nervo')) * (1 - .38 * K('dobra')) * (1 - .26 * passo(.075, .005, P[..., 1]) * (.6 + .8 * n[..., 0]))[..., None]; T_.poe((c, ru, m, h * 1.3), i(96)); T_.poe(C.linho(T_, '#a88452', 62), i(97))
    # (the jar; the flowers, whose colours are their own)
    c, n1, f1 = C.neutro(T_, .72, .16, .035, 12, .62, .06); T_.poe((c * (1 + (q - .5) * .2) * (1 - .62 * K('listra')), .80 + .10 * (n1 - .5), 0.0, (q[..., 0] - .5) * F_(.0003)), i(98)); T_.poe((um * .012, .9, 0.0, 0.0), i(99))
    s = 1 - .60 * fu; c = t.mist(L('#efe9da'), L('#fbf8f0'), K('ponta')) * (1 - .12 * K('nervo')); c = t.mist(c, L('#cfd6b0'), K('verso') * .35); c = t.mist(c, L('#d8931c') * (.7 + .6 * q), K('listra')); T_.poe((c * s, .66, 0.0, 0.0), i(100))
    c = t.mist(L('#8e1420'), L('#d6303c'), np.clip(K('ponta') * .9 + (n - .5) * .3, 0, 1)); c = t.mist(c, L('#f1e3d6'), passo(.30, .16, K('ponta')) * .8); c = c * (1 - .10 * K('nervo')); c = t.mist(c, L('#d98a86'), K('verso') * .55); c = t.mist(c, L('#14101c'), K('listra')); T_.poe((c * s, .58, 0.0, 0.0), i(101))
    c = t.mist(L('#33409a'), L('#8c98e2'), np.clip(K('ponta') * 1.1 + (n - .5) * .3, 0, 1)); c = t.mist(c, L('#5d7a38'), K('fita')); T_.poe((c * (1 - .72 * fu), .60, 0.0, 0.0), i(102))
    c = t.mist(L('#37561f'), L('#8aa650'), np.clip(K('tom') * .5 + K('ponta') * .45 + (n - .5) * .5, 0, 1)); c = t.mist(c, L('#b9c67c'), K('nervo') * .45); c = t.mist(c, L('#94a468'), K('verso') * .5); T_.poe((c * (1 - .62 * fu) * (1 + (q - .5) * .12), .46, 0.0, 0.0), i(103))
    # (the toy: the bare wood, the paint over it, gone at its edges and where a hand takes it)
    mad = t.madeira(T_, (1, 0, 0), '#b98a52', '#6b4425', .0060, .46, 64); g = np.clip(passo(.42, .74, t.ruido(P, .009, 65, 3)) * .5 + T_.aresta * .95, 0, 1)[..., None]; T_.poe(mad, i(104)); X, Y, Z = P[..., 0], P[..., 1], P[..., 2]
    pano = passo(-.0335, -.0320, X) * passo(.0130, .0115, X) * passo(.0790, .0805, Y) * (Y < .108); orla = np.maximum(passo(.0050, .0042, np.minimum(np.abs(X + .0325), np.abs(X - .0120))), passo(.0845, .0835, Y)) * pano; fre = (np.maximum(passo(.0017, .0012, np.abs(X - .0860 - .25 * (Y - .128))), passo(.0017, .0012, np.abs((X - .0660) * .8 + (Y - .1420) * .6)))) * (X > .0590) * (Y > .110); olho = passo(.0027, .0021, np.hypot(X - .0735, Y - .1400)) * (np.abs(Z) > .003); casco = passo(.0215, .0200, Y) * (np.abs(Z) > .004) * (np.abs(Z) < .0165)
    for m_, cr_ in ((pano, '#a5301f'), (orla, '#e2c48a'), (fre, '#8b2618'), (casco, '#33201a')): T_.poe((L(cr_) * (.82 + .36 * n), .52, 0.0, 0.0), i(104) * m_ * (1 - g[..., 0] * .85))
    T_.poe((L('#15100c') * um, .30, 0.0, 0.0), i(104) * olho); T_.poe((t.mist(L('#241610') * (.8 + .5 * n), mad[0], g * .55), .62, 0.0, 0.0), i(105)); T_.poe((t.mist(t.mist(L('#a5301f') * (.82 + .36 * n), L('#e2c48a'), K('listra')), mad[0], g * .75), .52, 0.0, 0.0), i(106))
    B.guarda_('mesa', r, T_.fim(ao=.95), A)


if __name__ == '__main__':
    a = [k for k in sys.argv[1:] if k != 'ver']; A.main(a) if a else None
    if 'ver' in sys.argv: [B.olha(k, A=A) for k in A.FEITO if k in a]
