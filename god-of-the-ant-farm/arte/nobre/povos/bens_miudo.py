# bens_miudo: the small things of a great house, in the pack every people shares (js/nobre-bens-miudo.js, its group «miudo»): the lamp each people burns —
# the Greek one closed under its black slip, the Nile's saucer, the North's bowl of soapstone, the tall stone one of the first cities —, the candlestick and
# its candle at the four heights it burns down through, the cups, the peg a thing hangs from, the bracket a lamp stands on, a child's ball. Each the twin of a
# thing of the workshop (arte/blender/deco_luz.py, deco_coisas.py) or of the hands' catalogue (it:bola.*): inside its box, its foot at 0, its wick where the
# workshop's anchor says the flame is.
#   python povos/bens_miudo.py miudos ver   |   python povos/bens_miudo.py pacote          (the drafts: NOBRE_RASCUNHO)
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(AQUI), AQUI]
import bens as B, bens_casa as C, forma as f, tinta as t
from banca import T, TAM, assa
from forma import TAU, junta, passo
from atelie import Atelie
from bens import RNG, acima
from bens_casa import F32, corda, fora, liso, n_, via
from bens_mesa import I, bola, nas, rd

A = Atelie('bens', Q0=dict(a=56, n=58, o=70), grupo='miudo'); feito = A.feito
gau = lambda d, w: np.exp(-(d / w) ** 2)
volta = lambda a: (a + math.pi) % TAU - math.pi   # (an angle about 0)


# ------------------------------ the lamps ------------------------------
def corre(O, K): K = np.asarray(K, float); return np.r_[0, np.cumsum(np.hypot(np.diff(K[:, 0]) * O(np.array([0.0]))[0] * .7, np.diff(K[:, 1])))]   # (metres along the profile, at each of its points)
def oca(O, K, a, k, alto=None, rel=None, z0=0.0):
    """A vessel over a plan that is not round: O(a) how far its widest is that way (0: +Z), K its profile [(share of O, height)] from under it, up its side,
    over the rim and in; a the angles, from the back round to the back, k how many along K; alto(a, s) lifts it; rel(a, v, s, y, X) → metres outward and its masks."""
    p = liso(K, k); s, y = p[:, 0], p[:, 1]; v = corre(O, p) * (corre(O, K)[-1] / corre(O, p)[-1]); a = np.asarray(a, float); A_, S = np.meshgrid(a, s, indexing='ij'); Y = np.broadcast_to(y, A_.shape) * (1 if alto is None else alto(A_, S)); R = O(a)[:, None] * S; X = np.stack([np.sin(A_) * R, Y, np.cos(A_) * R + z0], -1)
    V_ = np.broadcast_to(v, A_.shape); m = f.grade(X, uv=np.stack([A_ * .06, V_], -1)); N = m.normais().reshape(*A_.shape, 3); e = max(1, int(np.argmax(s)) - 1)
    if (N[:, e, 0] * np.sin(a) + N[:, e, 2] * np.cos(a)).sum() < 0: m.F = m.F[:, ::-1]; N = -N
    N[0] = N[-1] = f.nrm(N[0] + N[-1])   # (one skin at its seam)
    if rel is not None: d, M = rel(A_, V_, S, Y, X); m = m.desloca(d.ravel(), N.reshape(-1, 3)); m.A.update({n: np.broadcast_to(q, A_.shape).ravel().astype(F32) for n, q in M.items()})
    return f.limpa(m)
def oca_leve(O, K, a, corte, alto=None, z0=0.0):
    """Its light one, K its few corners: the wall unrolled up to the corner corte, and from there on what is seen from above, laid flat."""
    K = np.asarray(K, float); a = np.asarray(a, float); L = []
    for i, j in ((0, corte), (corte, len(K) - 1)):
        s, y = K[i:j + 1, 0], K[i:j + 1, 1]; A_, S = np.meshgrid(a, s, indexing='ij'); Y = np.broadcast_to(y, A_.shape) * (1 if alto is None else alto(A_, S)); R = O(a)[:, None] * S; X = np.stack([np.sin(A_) * R, Y, np.cos(A_) * R + z0], -1); P = X[:, len(s) // 2]; u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; w = np.r_[0, np.cumsum(np.hypot(np.diff(s) * O(a).mean(), np.diff(y)))]
        g = f.grade(X, uv=X[..., [0, 2]] if i else np.stack([np.broadcast_to(u[:, None], A_.shape), np.broadcast_to(w, A_.shape)], -1)); N = g.normais().reshape(*A_.shape, 3); val = N[..., 1].sum() if i else (N[..., 0] * np.sin(A_) + N[..., 2] * np.cos(A_)).sum(); L.append(f.limpa(f.Malha(g.V, g.F[:, ::-1] if val < 0 else g.F, None, g.uv)))
    return f.fecha_normais(junta(*L), 62)
def angulos(n, bico, m):
    """n angles all round, closer together over the spout: m of them within ±bico."""
    k = (n - m) // 2; return np.concatenate([np.linspace(-math.pi, -bico, k + 1)[:-1], np.linspace(-bico, bico, m + 1)[:-1], np.linspace(bico, math.pi, k + 1)])
def redondo_bico(n, bico, *meio):
    """The same, the angles over the spout given: 0 and ± each of meio."""
    c = np.array(sorted([0, *meio, *[-q for q in meio]])); k = (n - len(c) - 1) // 2; return np.concatenate([np.linspace(-math.pi, -bico, k + 1), c, np.linspace(bico, math.pi, k + 1)])
def torcida(P, r=.0021):
    """A wick of twisted flax, its end burnt."""
    q = via(P, n_(150, 24)); al = corda(q, r, .0065, lados=18); z = np.linspace(0, 1, len(q)); al.A['ponta'] = np.repeat(passo(.62, .86, z), len(al.V) // len(q) + 1)[:len(al.V)].astype(F32) if len(al.V) % len(q) else np.repeat(passo(.62, .86, z), len(al.V) // len(q)).astype(F32); return al, f.vara(f.redonda(4, r * 1.12), via(P, 5), pontas=True)

def lucerna(b):
    """The Greek lamp (and the Roman): a closed body thrown on the wheel, its disc sunk about the filling hole, the nozzle drawn out forward and black with soot, a strap behind for the finger."""
    zc, Rc, zb, rb = -.0165, .0385, .0600, .0140
    def O(a):
        D = np.stack([np.sin(a), np.cos(a)], -1); lo, hi = np.zeros(len(D)), np.full(len(D), .12)
        def sdf(r): x, z = D[:, 0] * r, D[:, 1] * r; c = np.hypot(x, z - zc) - Rc; n = np.hypot(x, z - np.clip(z, 0, zb)) - rb - .0035 * passo(.060, .0, z); h = np.clip(.5 + .5 * (n - c) / .016, 0, 1); return n * (1 - h) + c * h - .016 * h * (1 - h)
        for _ in range(40): mid = (lo + hi) / 2; d = sdf(mid) < 0; lo, hi = np.where(d, mid, lo), np.where(d, hi, mid)
        return lo
    K = [(.0, .0016), (.50, .0014), (.54, .0), (.63, .0), (.665, .0022), (.86, .0085), (.985, .0170), (.995, .0205), (.95, .0258), (.86, .0288), (.70, .0300), (.40, .0302), (.0, .0302)]; alto = lambda a, s: 1 - .07 * np.exp(-(volta(a) / .5) ** 2)
    def rel(a, v, s, y, X):
        x, z = X[..., 0], X[..., 2]; cima = y > .0262; r = np.hypot(x, z - zc); rq = np.hypot(x, z - .0585); an = np.arctan2(x, z - zc); q = rd(x, y, z, .02, 3, 2)
        d = cima * (-.0032 * passo(.0205, .0185, r) - .0016 * gau(r - .0235, .0009) - .0010 * gau(r - .0262, .0008) + .0013 * gau(r - .0215, .0010) - .0125 * passo(.0082, .0066, r) + .0010 * gau(r - .0092, .0010) - .0125 * passo(.0078, .0060, rq) + .0008 * gau(rq - .0092, .0012) + .0007 * passo(.0272, .0282, r) * passo(.0370, .0352, r) * np.abs(np.sin(an * 14)) ** .6 * (z < .020)) + .00014 * np.sin(v * 1500) * (1 - cima) + .0009 * q + .0002 * rd(x, y, z, .0016, 9)
        fu = passo(.030, .010, np.hypot(x, z - .062)) * passo(.010, .024, y); return d, dict(fuligem=fu, furo=cima * np.maximum(passo(.0082, .0064, r), passo(.0078, .0058, rq)), pe=passo(.0040, .0030, y), tom=np.clip(.5 + 1.4 * rd(x, y, z, .025, 5, 3), 0, 1))
    ta = np.linspace(-math.pi, math.pi, n_(980, 140)); Kl = [K[i] for i in (3, 5, 7, 9, 11, 12)]; asa = [(0, .0200, -.0500), (0, .0370, -.0545), (0, .0530, -.0640), (0, .0560, -.0715), (0, .0480, -.0785), (0, .0300, -.0760), (0, .0150, -.0600), (0, .0110, -.0490)]
    sec = lambda n, r: f.redonda(n, 1.0) * [r, r * 1.75]; def_ = lambda n: sec(n, .0030) * (1 - .16 * gau(np.abs(np.sin(np.arange(n) * TAU / n)), .25))[:, None]
    al = junta(oca(O, K, ta, n_(520, 90), alto, rel), f.varre(def_(n_(60, 14)), via(asa, n_(260, 40)), up=(1, 0, 0))); le = junta(oca_leve(O, Kl, redondo_bico(22, .40, .10, .185, .255), 3, alto), f.vara(sec(5, .0033), via(asa, 7), up=(1, 0, 0)))
    for nome, i in (('lucerna', 1), ('lucerna-bronze', 2)): b.poe(nome, al.copia(), le.copia(), id=i, gaiola=.0062, peso=1.15); b.poe(nome + '-pavio', *torcida([(0, .0215, .0560), (0, .0290, .0600), (0, .0325, .0662), (0, .0345, .0700)]), id=10, gaiola=.0030, peso=.6); b.monta(nome, (nome, I), (nome + '-pavio', I), lod=96); b.perto[nome] = [((0, .025, 0), .20, 24, 26)]

def pires(b):
    """The Nile's lamp: a saucer of river clay pinched to a beak, the oil in it, the wick lying out over the lip."""
    z0 = -.024; O = lambda a: .0645 + .0475 * np.exp(-(volta(a) / .30) ** 2) - .0050 * np.exp(-((np.abs(volta(a)) - .62) / .22) ** 2); alto = lambda a, s: 1 + passo(.7, 1.0, s) * (.13 * np.exp(-((np.abs(volta(a)) - .52) / .24) ** 2) - .06 * np.exp(-(volta(a) / .20) ** 2))
    K = [(.0, .0030), (.40, .0022), (.44, .0), (.53, .0), (.57, .0018), (.78, .0100), (.94, .0230), (.995, .0308), (1.0, .0326), (.985, .0338), (.955, .0330), (.88, .0245), (.70, .0125), (.42, .0076), (.0, .0070)]
    def rel(a, v, s, y, X):
        x, z = X[..., 0], X[..., 2]; an = volta(a); q = rd(x, y, z, .03, 3, 3); dedo = np.exp(-((np.abs(an) - .60) / .10) ** 2) * gau(s - .93, .10); fu = passo(.045, .012, np.hypot(x, z - .086)) * (.35 + .65 * passo(.012, .028, y)); return .00020 * np.sin(v * 1150 + np.sin(a) * 1.5) + .0013 * q - .0013 * dedo + .0002 * rd(x, y, z, .0015, 8), dict(fuligem=fu, tom=np.clip(.5 + 1.4 * rd(x, y, z, .022, 5, 3), 0, 1), dentro=(v > corre(O, K)[10]) * 1.0, borda=gau(y - .0335, .0016))
    b.poe('pires', oca(O, K, np.linspace(-math.pi, math.pi, n_(880, 130)), n_(560, 90), alto, rel, z0), oca_leve(O, [K[i] for i in (3, 5, 7, 9, 11, 13, 14)], angulos(18, .56, 6), 3, alto, z0), id=3, gaiola=.0055, peso=1.1)
    liga(b, 'lamparina-pires', 'pires', O, .815, .0186, z0, [(.006, .0195, .006), (.002, .0215, .040), (0, .0262, .066), (0, .0322, .0815)], 100)
def liga(b, nome, corpo, O, s, y, z0, pavio, lod, *mais, r=.0021):
    """The oil in it, its skin drawn up a little at the clay; the wick from the oil to where the flame is."""
    dis = lambda n, k: acima(f.limpa(f.grade((lambda A_, S: np.stack([np.sin(A_) * O(A_[:, 0])[:, None] * S, y + .0009 * passo(.93, 1.0, S / s), np.cos(A_) * O(A_[:, 0])[:, None] * S + z0], -1))(*np.meshgrid(np.linspace(0, TAU, n), np.linspace(0, s, k), indexing='ij')), uv=None)))
    al, le = dis(n_(160, 40), n_(40, 8)), dis(15, 2); al.uv, le.uv = al.V[:, [0, 2]].copy(), le.V[:, [0, 2]].copy(); b.poe(corpo + '-oleo', al, le, id=11, gaiola=.0030, peso=.45); b.poe(corpo + '-pavio', *torcida(pavio, r), id=10, gaiola=.0032, peso=.6); b.monta(nome, (corpo, I), *mais, (corpo + '-pavio', I), lod=lod); b.monta(nome + '-oleo', (corpo + '-oleo', I), lod=None); b.perto[nome] = [((0, .025, 0), .24, 24, 30)]

def pedra_sabao(b):
    """The North's: an oval bowl cut from soapstone with an iron edge, its flats still to be seen, a band of notches under the rim; the oil, the wick of twisted cotton-grass on its ledge."""
    O = lambda a: 1 / np.sqrt((np.sin(a) / .0685) ** 2 + (np.cos(a) / .0830) ** 2)
    K = [(.0, .0010), (.62, .0), (.70, .0), (.745, .0025), (.88, .0170), (.965, .0340), (.990, .0445), (.985, .0478), (.955, .0490), (.865, .0486), (.835, .0460), (.72, .0300), (.50, .0225), (.0, .0215)]
    def rel(a, v, s, y, X):
        x, z = X[..., 0], X[..., 2]; g = lambda e, k, n: (np.round((rd(x, y, z, e, k, 1) + .5) * n) / n - .5); facas = .0016 * g(.021, 3, 6) + .0007 * rd(x, y, z, .0035, 5, 2); fo = v < corre(O, K)[8]; ba = fo * passo(.0330, .0338, y) * passo(.0430, .0422, y); en = np.abs((a * 26 / TAU) % 1 - .5); no = ba * passo(.34, .22, en + .25 * np.abs(y - .038) / .0045); risco = fo * (gau(y - .0322, .0008) + gau(y - .0438, .0008)); return facas * (1 - ba * .6) - .0016 * no - .0009 * risco, dict(fuligem=np.maximum(passo(.040, .010, np.hypot(x, z - .070)) * passo(.030, .047, y), .55 * (v > corre(O, K)[9]) * passo(.024, .044, y)), risco=np.maximum(no, risco), tom=np.clip(.5 + 1.5 * rd(x, y, z, .022, 7, 3), 0, 1), dentro=(v > corre(O, K)[10]) * 1.0)
    b.poe('sabao', oca(O, K, np.linspace(-math.pi, math.pi, n_(880, 130)), n_(560, 90), None, rel), oca_leve(O, [K[i] for i in (2, 4, 6, 8, 9, 11, 13)], np.linspace(-math.pi, math.pi, 17), 3), id=4, gaiola=.0055, peso=1.1)
    liga(b, 'lamparina-pedra', 'sabao', O, .775, .0350, 0.0, [(.012, .0358, .004), (.005, .0372, .030), (0, .0420, .0500), (0, .0465, .0610)], 110, r=.0030)

def pe_alto(b):
    """The first cities': a saucer with its beak on a tall turned foot, of pale veined stone, thin enough at the lip for the light to come through."""
    z0 = -.020; h = .1270; O = lambda a: .0620 + .0510 * np.exp(-(volta(a) / .30) ** 2) - .0045 * np.exp(-((np.abs(volta(a)) - .62) / .22) ** 2); alto = lambda a, s: 1 + passo(.8, 1.0, s) * (.022 * np.exp(-((np.abs(volta(a)) - .52) / .24) ** 2) - .010 * np.exp(-(volta(a) / .20) ** 2))
    K = [(.0, h - .0010), (.20, h), (.42, h + .0030), (.74, h + .0140), (.92, h + .0275), (.985, h + .0365), (1.0, h + .0392), (.985, h + .0405), (.955, h + .0396), (.88, h + .0305), (.70, h + .0180), (.42, h + .0118), (.0, h + .0112)]
    def rel(a, v, s, y, X): x, z = X[..., 0], X[..., 2]; return .0006 * rd(x, y, z, .03, 3, 2) + .00012 * rd(x, y, z, .0014, 8) - .0008 * (v < corre(O, K)[6]) * (gau(y - (h + .0300), .0007) + gau(y - (h + .0268), .0007)), dict(fuligem=passo(.042, .010, np.hypot(x, z - .090)) * passo(h + .010, h + .036, y), dentro=(v > corre(O, K)[8]) * 1.0, tom=np.clip(.5 + 1.4 * rd(x, y, z, .022, 5, 3), 0, 1))
    P = np.array([(.0440, .0), (.0465, .0012), (.0470, .0060), (.0430, .0100), (.0290, .0150), (.0190, .0260), (.0135, .0460), (.0120, .0640), (.0170, .0680), (.0185, .0720), (.0170, .0760), (.0120, .0800), (.0118, .0980), (.0150, .1140), (.0230, h + .0010)]); an = [.0085, .0720]
    fuste = f.torno(liso(P, n_(520, 90)), n_(420, 60), lambda u, v, a, y: .0005 * rd(np.sin(a) * .03, y, np.cos(a) * .03, .03, 4, 2) - .0010 * gau(y - .0030, .0006) - .0008 * gau(y - .0835, .0006)).move(T(0, 0, z0 * .5)); le = f.torneado(P[[1, 2, 4, 5, 7, 9, 11, 13, 14]], 11, quina=75).move(T(0, 0, z0 * .5))
    fuste.A['dentro'] = np.zeros(len(fuste.V), F32); b.poe('pe-taca', oca(O, K, np.linspace(-math.pi, math.pi, n_(860, 130)), n_(500, 90), alto, rel, z0), oca_leve(O, [K[i] for i in (1, 3, 5, 7, 9, 11, 12)], angulos(18, .56, 6), 3, alto, z0), id=5, gaiola=.0050, peso=1.0); b.poe('pe-fuste', fuste, le, id=5, gaiola=.0050, peso=.85)
    liga(b, 'lamparina-pe', 'pe-taca', O, .815, h + .0236, z0, [(.006, h + .0245, .010), (.002, h + .0262, .044), (0, h + .0312, .070), (0, .1632, .0870)], 130, ('pe-fuste', I))


# ------------------------------ the candle ------------------------------
def vela(b):
    """A dish on three little feet, a turned stem, the cup that holds the wax; the candle of beeswax, run down its side, at the four heights it burns through."""
    P = np.array([(.0, .0085), (.030, .0082), (.0415, .0110), (.0440, .0150), (.0425, .0162), (.0390, .0132), (.0280, .0108), (.0130, .0122), (.0085, .0170), (.0070, .0240), (.0110, .0282), (.0120, .0310), (.0110, .0336), (.0070, .0370), (.0085, .0420), (.0150, .0470), (.0160, .0520), (.0148, .0530), (.0128, .0500), (.0, .0490)]); rel = lambda u, v, a, y: (.0004 * rd(np.sin(a) * .03, y, np.cos(a) * .03, .018, 4, 2) - .0007 * gau(y - .0310, .0006) + .0009 * np.abs(np.sin(a * 9)) ** .5 * passo(.0420, .0450, y) * passo(.0505, .0485, y) * (v < .128), dict(tom=np.clip(.5 + 1.3 * rd(np.sin(a) * .03, y, np.cos(a) * .03, .015, 5, 3), 0, 1)))
    pes = [f.torno(liso([(.0, -.0001), (.0048, .0008), (.0062, .0040), (.0050, .0085), (.0, .0105)], n_(60, 12)), n_(60, 14)).move(T(math.sin(a) * .0300, 0, math.cos(a) * .0300)) for a in (0, TAU / 3, TAU * 2 / 3)]; pl = [f.torneado([(.0062, .0), (.0060, .0090)], 5, quina=89).move(T(math.sin(a) * .0300, 0, math.cos(a) * .0300)) for a in (0, TAU / 3, TAU * 2 / 3)]
    al = junta(f.torno(liso(P, n_(620, 110)), n_(520, 72), rel), *pes); le = junta(f.torneado(np.concatenate([P[[1, 2, 3, 5, 7, 9, 11, 13, 15, 17]], [(.0, .0512)]]), 13, quina=70), *pl)
    for nome, i in (('castical-bronze', 6), ('castical-madeira', 7), ('castical-barro', 8)): b.poe(nome, al.copia(), le.copia(), id=i, gaiola=.0048, peso=.85); b.monta(nome, (nome, I), lod=78); b.perto[nome] = [((0, .05, 0), .20, 24, 18)]
    for k, topo in enumerate((.1830, .1510, .1180, .0860)):
        r_ = RNG(31 + k); ra = [(r_.uniform(0, TAU), r_.uniform(.35, 1.0), r_.uniform(.0021, .0033)) for _ in range(6 + k)]; R = .0106; Q = [(R * 1.04, .0492), (R * 1.02, .055), (R, topo - .012), (R * .985, topo - .0035), (R * .93, topo - .0008), (R * .80, topo - .0002), (R * .60, topo - .0024), (.0, topo - .0034)]
        def cera(u, v, a, y, ra=ra, topo=topo):
            d = 0 * a; fim = 0 * a
            for a0, L, w in ra: s = volta(a - a0 - .15 * np.sin(y * 60 + a0)) * R; b_ = topo - L * (topo - .056); e = gau(s, w) * passo(b_ - .002, b_ + .003, y) * (y < topo - .001); bul = np.exp(-(s / (w * 1.25)) ** 2 - ((y - b_ - .002) / .0042) ** 2); d = np.maximum(d, np.maximum(.0016 * e, .0030 * bul)); fim = np.maximum(fim, np.maximum(e, bul))
            d = d * passo(topo - .0470, topo - .0492, v)
            return d + .0004 * rd(np.sin(a) * R, y, np.cos(a) * R, .012, 6 + k, 2), dict(escorre=fim, poca=passo(topo - .0477, topo - .0442, v), tom=np.clip(.5 + 1.2 * rd(np.sin(a) * R, y, np.cos(a) * R, .02, 9 + k, 2), 0, 1))
        L_ = f.torneado([(R * 1.12, .0490), (R * 1.10, topo - .002), (.0, topo - .0012)], 9, quina=60); pv = [(0, topo - .004, 0), (.0004, topo + .003, 0), (0, topo + .0082, 0)]; w = torcida(pv, .0011); b.poe('cera-%d' % k, f.torno(liso(Q, n_(420, 80)), n_(300, 50), cera), L_, id=9, gaiola=.0050, peso=.62); b.poe('cera-pavio-%d' % k, w[0], w[1], id=10, gaiola=.0022, peso=.35); b.monta('cera-%d' % k, ('cera-%d' % k, I), ('cera-pavio-%d' % k, I), lod=30); b.perto['cera-%d' % k] = [((0, .12, 0), .18, 24, 14)]


# ------------------------------ the cups ------------------------------
def copos(b):
    """Of the potter's clay, neutral — the world says of what —: a cup of two handles on its foot, a beaker, a mug; each with its wine apart."""
    q3 = lambda a, y: (np.sin(a) * .06, y, np.cos(a) * .06)
    def barro(faixas, n=1100): return lambda u, v, a, y: (.00016 * np.sin(v * n) * (.4 + 1.2 * (rd(*q3(a, y), .05, 5, 1) + .5)) + .0008 * rd(*q3(a, y), .035, 2, 3) - .0007 * np.maximum.reduce([gau(v - c, .0006) for c in faixas]), dict(listra=np.maximum.reduce([passo(e, e - .0008, np.abs(v - c)) for c, e in faixas.items()]) * 1.0, tom=np.clip(.5 + 1.2 * rd(*q3(a, y), .035, 9, 3), 0, 1)))
    def vinho(nome, r, y): dis = lambda n, k: (lambda m: (setattr(m, 'uv', m.V[:, [0, 2]].copy()), m)[1])(acima(f.limpa(f.grade((lambda q, s: np.stack([np.sin(q) * s, y + .0008 * passo(.93, 1.0, s / r), np.cos(q) * s], -1))(*np.meshgrid(np.linspace(0, TAU, n), np.linspace(0, r, k), indexing='ij')), uv=None)))); b.poe(nome, dis(n_(140, 40), n_(40, 8)), dis(13, 2), id=14, gaiola=.0025, peso=.4); return nome
    KT = np.array([(.0, .0040), (.0290, .0), (.0335, .0010), (.0340, .0045), (.0230, .0085), (.0100, .0165), (.0098, .0235), (.0210, .0305), (.0440, .0440), (.0590, .0665), (.0635, .0880), (.0628, .0898), (.0606, .0890), (.0560, .0690), (.0420, .0505), (.0210, .0400), (.0, .0385)])
    alca = lambda s: [(s * x, y, z) for x, y, z in ((.0560, .0600, -.0190), (.0740, .0655, -.0225), (.0910, .0735, -.0165), (.0970, .0775, 0), (.0910, .0735, .0165), (.0740, .0655, .0225), (.0560, .0600, .0190))]; tr = f.torno(liso(KT, n_(560, 90)), n_(520, 80), barro({.1175: .0032, .1235: .0010, .034: .0014})); hs = [f.varre(f.redonda(n_(40, 12), 1.0) * [.0040, .0052], via(alca(s), n_(220, 36)), up=(0, 1, 0)) for s in (1, -1)]
    b.poe('taca', junta(tr, *hs), junta(f.torneado(KT[[1, 3, 5, 6, 8, 9, 10, 11, 13, 14, 16]], 14, quina=72), *[f.vara(f.redonda(4, 1.0) * [.0046, .0058], via(alca(s), 7), up=(0, 1, 0)) for s in (1, -1)]), id=13, gaiola=.0050, peso=1.05); b.monta('taca', ('taca', I), lod=0); b.monta('taca-vinho', (vinho('taca-vinho', .0570, .0725), I)); b.perto['taca'] = [((0, .045, 0), .26, 24, 22)]
    KC = np.array([(.0, .0035), (.0270, .0), (.0315, .0010), (.0335, .0050), (.0455, .0280), (.0545, .0560), (.0585, .0780), (.0576, .0798), (.0554, .0788), (.0512, .0560), (.0425, .0310), (.0270, .0120), (.0, .0095)]); b.poe('copo', f.torno(liso(KC, n_(460, 80)), n_(520, 80), barro({.086: .0026, .0925: .0009})), f.torneado(KC[[1, 3, 4, 6, 7, 9, 10, 12]], 15, quina=72), id=13, gaiola=.0050, peso=.9); b.monta('copo', ('copo', I), lod=72); b.monta('copo-vinho', (vinho('copo-vinho', .0520, .0600), I)); b.perto['copo'] = [((0, .04, 0), .20, 24, 22)]
    KM = np.array([(.0, .0040), (.0370, .0), (.0410, .0010), (.0435, .0060), (.0475, .0420), (.0455, .0840), (.0478, .1175), (.0466, .1198), (.0444, .1185), (.0425, .0840), (.0442, .0430), (.0390, .0130), (.0, .0095)]); M = T(-.0300, 0, 0); H = [(.0140, .1010, 0), (.0330, .1060, 0), (.0530, .0980, 0), (.0640, .0760, 0), (.0560, .0500, 0), (.0360, .0310, 0), (.0150, .0270, 0)]
    b.poe('caneca', junta(f.torno(liso(KM, n_(520, 84)), n_(480, 76), barro({.052: .0010, .140: .0030, .148: .0009})).move(M), f.varre(f.redonda(n_(44, 12), 1.0) * [.0042, .0082], via(H, n_(240, 36)), up=(0, 0, 1))), junta(f.torneado(KM[[1, 3, 4, 5, 6, 7, 9, 10, 12]], 14, quina=72).move(M), f.vara(f.redonda(4, 1.0) * [.0048, .0092], via(H, 7), up=(0, 0, 1))), id=13, gaiola=.0050, peso=.9); b.monta('caneca', ('caneca', I), lod=0); b.monta('caneca-vinho', (vinho('caneca-vinho', .0428, .0980), M)); b.perto['caneca'] = [((0, .06, 0), .22, 24, 18)]


# ------------------------------ the peg, the bracket ------------------------------
def madeiras(b):
    """A peg turned on the lathe, polished where the cords pull; a little shelf for a lamp, its edge rounded, held by a curved arm."""
    P = np.array([(.0105, .0), (.0098, .0030), (.0072, .0060), (.0066, .0300), (.0076, .0480), (.0070, .0560), (.0118, .0625), (.0145, .0690), (.0128, .0760), (.0060, .0797), (.0, .0800)]); rel = lambda u, v, a, y: .0004 * rd(np.sin(a) * .01, y, np.cos(a) * .01, .010, 4, 2) - .0006 * gau(y - .0585, .0005); D = T(0, .0150, -.0400, 0, math.pi / 2 - .10)
    b.poe('cavilha', f.torno(liso(P, n_(300, 60)), n_(220, 34), rel), f.torneado(P[[1, 3, 5, 7, 9, 10]], 8, quina=80), id=12, gaiola=.0035, peso=1.0); b.monta('cavilha', ('cavilha', D), lod=None); b.perto['cavilha'] = [((0, .015, 0), .12, 40, 14)]
    ta = f.caixa_alta(.196, .016, .146, .0045, .0016, lambda face, u, v: .0005 * rd(u, v, 0 * u, .02, 3, 2)); sc = f.redonda(n_(56, 14), 1.0) * [.0085, .0120]; br = via([(0, .008, -.066), (0, .046, -.060), (0, .092, -.030), (0, .126, .022), (0, .133, .050)], n_(220, 36)); co = f.caixa_alta(.060, .134, .012, .0035, .0016, lambda face, u, v: .0004 * rd(u, v, 0 * u, .02, 6, 2))
    b.poe('suporte', junta(ta.t(0, .1420, .0), f.varre(sc, br, up=(1, 0, 0)), co.t(0, .067, -.069)), junta(f.caixa(.196, .016, .146, .0035).t(0, .1420, .0), f.vara(f.redonda(6, 1.0) * [.0092, .0128], via([(0, .008, -.066), (0, .046, -.060), (0, .092, -.030), (0, .126, .022), (0, .133, .050)], 6), up=(1, 0, 0)), f.caixa(.060, .134, .012).t(0, .067, -.069)), id=12, gaiola=.0055, peso=.75); b.monta('suporte', ('suporte', I), lod=62); b.perto['suporte'] = [((0, .08, 0), .34, 34, 8)]


# ------------------------------ the ball ------------------------------
def cubo(R, n):
    """The light ball: the six faces of a box blown round, each its own piece of the picture (apart: points of one place and one uv are sewn into one)."""
    q = np.tan(np.linspace(-1, 1, n + 1) * math.pi / 4); a, c = np.meshgrid(q, q, indexing='ij'); L = []
    for e in range(3):
        for s in (1, -1): P = np.stack([np.full(a.shape, s * 1.0), a, c], -1)[..., [(0 - e) % 3, (1 - e) % 3, (2 - e) % 3]]; L.append(fora(f.grade(f.nrm(P.reshape(-1, 3)).reshape(P.shape) * R, uv=np.stack([np.arctan(a), np.arctan(c)], -1) * R + [len(L), 0]), np.zeros(3)))
    return f.fecha_normais(junta(*L), 180)
def bolas(b):
    """A child's ball (it:bola.*): of leather, six gores sewn over a stuffing of hair, every other one from the dyer's; of withies, six hoops woven one through another."""
    R = .072; H = T(0, R, 0, .4, .62, .35); gr = lambda nu, nv, h: bola(n_(nu, 60), n_(nv, 40), lambda u, v: nas(R, [u, v]) * (1 + h(u, v)[0] / R)[..., None], **{k: (lambda u, v, k=k: h(u, v)[1][k]) for k in ('listra', 'fita', 'tom', 'dobra')})
    def couro(u, v):
        G = TAU / 6; g = np.floor(u / G) % 6; dl = np.abs((u / G + .5) % 1 - .5) * G * R * np.sin(v); tc = .25; vc = np.minimum(v, math.pi - v); dc = np.abs(vc - tc) * R; topo = vc < tc; d = np.where(topo, dc, np.minimum(dl, dc)); ao = np.where(dl < dc, v * R, u * R * math.sin(tc)); D = nas(R, [u, v])
        x, y, z = D[..., 0], D[..., 1], D[..., 2]; po = np.exp(-(np.abs((ao / .0056) % 1 - .5) * .0056 / .00075) ** 2) * passo(.0040, .0032, d) * passo(.0004, .0009, d); ru = rd(x, y, z, .0055, 3, 2) * np.exp(-d / .009); h = -.0019 * np.exp(-(d / .0012) ** 2) + .0017 * (1 - np.exp(-(d / .0095) ** 2)) + .0009 * po + .0011 * ru + .0022 * rd(x, y, z, .055, 7, 1) + .0002 * rd(x, y, z, .0013, 9)
        return h, dict(listra=po, fita=np.where(topo, 0.0, g % 2), tom=np.clip(.5 + rd(x, y, z, .030, 11), 0, 1), dobra=np.exp(-(d / .0020) ** 2) * (1 - po))
    F_ = (1 + 5 ** .5) / 2; AX = f.nrm(np.array([(0, 1, F_), (0, 1, -F_), (1, F_, 0), (1, -F_, 0), (F_, 0, 1), (-F_, 0, 1)], float)); BZ = []   # (six hoops, each square to a line through two corners of the twenty faces' body: they cross two and two)
    for i in range(6): e = f.nrm(np.cross(AX[i], AX[(i + 1) % 6])); BZ.append((e, np.cross(AX[i], e)))
    cru = [(i, j, s * f.nrm(np.cross(AX[i], AX[j]))) for i in range(6) for j in range(i) for s in (1, -1)]; sob = lambda i, X: np.cos(5 * np.arctan2(X @ BZ[i][1], X @ BZ[i][0]))
    sg = min(([1 if k >> i & 1 else -1 for i in range(6)] for k in range(64)), key=lambda q: sum((q[i] * sob(i, X) + q[j] * sob(j, X)) ** 2 for i, j, X in cru))   # (over one, under the next: who is over whom at the thirty crossings)
    def vime(u, v):
        X = nas(1, [u, v]); best = np.full(u.shape, -.0085); li = np.ones(u.shape); fi = np.zeros(u.shape); to = np.full(u.shape, .5); w = .158
        for i in range(6):
            d = (X @ AX[i]) / w; de = np.abs(d) < 1; k = (d + 1) / 2 * 4; r = np.clip(np.floor(k), 0, 3); c = np.abs(np.sin(math.pi * k)) ** .55; th = np.arctan2(X @ BZ[i][1], X @ BZ[i][0]); q = rd(np.cos(th) * .07 + i, np.sin(th) * .07, r * .7, .05, 4, 2); h = np.where(de, .0024 * c + .0021 * sg[i] * np.cos(5 * th) + .0006 * q - .0018 * passo(.90, 1.0, np.abs(d)), -1); m = h > best
            best = np.where(m, h, best); li = np.where(m, 1 - c * .9, li); fi = np.where(m, (i == 2) * 1.0, fi); to = np.where(m, np.clip(.5 + q * 1.4 + .16 * np.sin(r * 2.4 + i), 0, 1), to)
        return best, dict(listra=li, fita=fi, tom=to, dobra=passo(-.004, -.008, best))
    for nome, h, i, ga in (('couro', couro, 15, .0050), ('vime', vime, 16, .0095)): b.poe('bola-' + nome, gr(720, 400, h), cubo(R * (1.004 if i == 15 else 1.012), 5), id=i, gaiola=ga, peso=1.0); b.monta('bola-' + nome, ('bola-' + nome, H), lod=96); b.perto['bola-' + nome] = [((0, R, 0), .24, 24, 16)]


# ------------------------------ the paint ------------------------------
@feito
def miudos(tam=TAM or 1024):
    r = A.assado('miudos', lambda: assa((lucerna, pires, pedra_sabao, pe_alto, vela, copos, madeiras, bolas), tam, ('listra', 'fita', 'tom', 'dobra', 'ponta', 'fuligem', 'furo', 'pe', 'dentro', 'borda', 'risco', 'escorre', 'poca'))); T_ = B.limpo(t.Tela(r[1], r[2])); P = T_.P; i = T_.id; K = lambda k: T_[k][..., None]; L = t.lin; F_ = lambda v: F32(v)
    n = t.ruido(P, .013, 3, 3)[..., None]; q = t.ruido(P, .0018, 5, 1)[..., None]; q0, n0 = q[..., 0], n[..., 0]; fu = np.clip(T_.fundo * .9 + (1 - T_.AO) * .5, 0, 1)[..., None]; fi = 1 + (q - .5) * .22; ar = T_.aresta[..., None]; so = L('#0b0806'); um = np.ones(3, F32)
    fuma = lambda c, ru, k=1.0: (t.mist(c, so, np.clip(K('fuligem') * (.55 + .9 * n) * k, 0, 1) * .96), ru + (.86 - ru) * np.clip(K('fuligem')[..., 0] * 1.2, 0, 1))
    # (the Greek one: orange clay under a black slip that shines, rubbed through at its edges and round the hole where the oil jar knocks; its foot left bare)
    ba = t.mist(L('#a4552c'), L('#c97b48'), np.clip(K('tom') * 1.1 + (n - .5) * .4, 0, 1)) * fi; ne = t.mist(L('#16100d'), L('#3a2018'), np.clip((K('tom') - .55) * 1.4, 0, 1)); g = np.clip(passo(.62, .80, t.ruido(P, .009, 41, 3))[..., None] * .8 + ar * 1.1 + K('pe'), 0, 1); c = t.mist(ne, ba, g); ru = .30 + .42 * g[..., 0] + .06 * (n0 - .5); c, ru = fuma(c * (1 - .4 * fu), ru); c = t.mist(c, so * .5, K('furo')); T_.poe((c, ru, 0.0, (q0 - .5) * F_(.00010)), i(1))
    c, ru, m, h = t.bronze(T_, (.66, .40, .17), .32, '#41695a', .34, 3); c, ru = fuma(t.mist(c, so * .5, K('furo')), ru); T_.poe((c, ru, m * (1 - np.clip(K('fuligem')[..., 0] * 1.3 + K('furo')[..., 0], 0, 1)), h), i(2))
    # (the Nile's: river clay with its chaff, oil soaked dark within, the lip pale where fingers take it)
    c = t.mist(L('#8e4c2b'), L('#bd7d50'), np.clip(K('tom') * 1.1 + (n - .5) * .5, 0, 1)); c = t.mist(c, L('#dcb98a'), passo(.80, .88, t.ruido(P, .0032, 15, 1, estica=((1, .4, .3), 3)))[..., None] * .5); c = t.mist(c, L('#4a2412'), K('dentro') * .62); c = t.mist(c, L('#d39a6c'), K('borda') * .4) * fi * (1 - .45 * fu); ru = .74 - .34 * K('dentro')[..., 0] + .1 * (n0 - .5); c, ru = fuma(c, ru); T_.poe((c, ru, 0.0, (q0 - .5) * F_(.00022)), i(3))
    # (soapstone: green-grey, soft, greasy to the hand, paler in the cuts, soot within)
    c = t.mist(L('#4a5148'), L('#7d857a'), np.clip(K('tom') * 1.0 + (n - .5) * .7, 0, 1)); c = t.mist(c, L('#a9b0a2'), np.clip(passo(.70, .86, t.ruido(P, .006, 21, 2, estica=((.5, 1, .2), 3)))[..., None] * .5 + ar * .55, 0, 1)); c = t.mist(c, L('#2b302a'), K('risco') * .7); c = t.mist(c, L('#262a22'), K('dentro') * .6) * fi * (1 - .5 * fu); ru = .46 + .14 * (n0 - .5) - .12 * K('dentro')[..., 0]; c, ru = fuma(c, ru); T_.poe((c, ru, 0.0, (q0 - .5) * F_(.00016)), i(4))
    # (the tall one: pale stone, honey in its veins, yellowed by the oil)
    c, ru, m, h = t.marmore(T_, '#dccfb2', '#a98a5e', .075, .55, .34, .5, 5, .05); c = t.mist(c, L('#a9874f'), K('dentro') * .55) * (1 - .5 * fu); c, ru = fuma(c, ru + 0 * q0); T_.poe((c, ru, 0.0, h), i(5))
    # (the candlestick, of bronze, of turned wood, of clay; the wax, its runs paler, the pool about the wick; the wick, burnt; the oil)
    c, ru, m, h = t.bronze(T_, (.70, .43, .18), .27, '#4c7060', .26, 7); T_.poe((c, ru, m, h), i(6)); T_.poe(t.madeira(T_, (0, 1, 0), '#8a5a33', '#4a2b17', .0050, .40, 9), i(7)); c = t.mist(L('#a4552c'), L('#c88152'), np.clip(K('tom') * 1.1 + (n - .5) * .4, 0, 1)) * fi * (1 - .45 * fu); T_.poe((c, .78 + .1 * (n0 - .5), 0.0, (q0 - .5) * F_(.0002)), i(8))
    c = t.mist(L('#c79543'), L('#e3bd74'), np.clip(K('tom') + (n - .5) * .3, 0, 1)); c = t.mist(c, L('#efd79c'), K('escorre') * .62 + ar * .2); c = t.mist(c, L('#d9a95a'), K('poca') * .5) * (1 - .30 * fu); T_.poe((c, .40 + .10 * (n0 - .5) - .16 * K('poca')[..., 0], 0.0, (q0 - .5) * F_(.00005)), i(9))
    c = t.mist(L('#b9a582') * fi, so, K('ponta')) * (1 - .4 * fu); T_.poe((c, .92, 0.0, 0.0), i(10)); T_.poe((t.mist(L('#2c1c06'), L('#6b4a12'), n * .5), .07 + .03 * n0, 0.0, 0.0), i(11))
    # (the peg, the bracket)
    c, ru, m, h = t.madeira(T_, (0, 1, 0), '#7c4d2a', '#3d2313', .0042, .42, 12); T_.poe((c * (1 + .25 * ar) * (1 - .3 * fu), ru - .10 * ar[..., 0], m, h), i(12))
    # (the cups, neutral: the wheel's lines, the bands of slip; the wine, for the world to colour)
    c, n1, f1 = C.neutro(T_, .74, .13, .035, 12, .60, .05); T_.poe((c * (1 + (q - .5) * .16) * (1 - .70 * K('listra')) * (.88 + .24 * K('tom')), .56 + .12 * (n1 - .5) - .16 * K('listra')[..., 0], 0.0, (q0 - .5) * F_(.0002)), i(13)); T_.poe((um * .72, .06, 0.0, 0.0), i(14))
    # (the balls: the leather scuffed pale where it rolls, its stitches waxed thread, every other gore out of the madder pot; the withies, one hoop dyed)
    ga = np.clip(passo(.44, .76, t.ruido(P, .012, 71, 3)) * .55 + T_.aresta * .5, 0, 1)[..., None]; c = t.mist(L('#8d5a30'), L('#c08a50'), np.clip(K('tom') * 1.1 + (q - .5) * .3, 0, 1)); d = t.mist(L('#6d1a14'), L('#a8362a'), np.clip(K('tom') * 1.1 + (q - .5) * .3, 0, 1)); c = t.mist(c, d, K('fita')); c = t.mist(c, L('#cfa878'), ga * (.42 + .2 * K('fita'))); c = t.mist(c, L('#23130a'), np.clip(K('dobra') * .9 + fu * .4, 0, 1)); c = t.mist(c, L('#dcc79a') * (.8 + .3 * q), K('listra') * .92)
    T_.poe((c, .50 + .22 * ga[..., 0] + .2 * K('dobra')[..., 0], 0.0, (q[..., 0] - .5) * F_(.0002)), i(15)); c = t.mist(L('#8a5a2a'), L('#d6aa68'), np.clip(K('tom') * 1.15 + (n - .5) * .4, 0, 1)); c = t.mist(c, L('#7d2a1c') * (.8 + .5 * q), K('fita') * .92); c = t.mist(c, L('#190d06'), np.clip(K('listra') * .8 + K('dobra') + fu * .6, 0, 1) * .94) * fi; T_.poe((c, .56 + .2 * K('listra')[..., 0], 0.0, (q[..., 0] - .5) * F_(.0002)), i(16))
    B.guarda_('miudos', r, T_.fim(ao=.95), A)


if __name__ == '__main__':
    a = [k for k in sys.argv[1:] if k != 'ver']; A.main(a) if a else None
    if 'ver' in sys.argv: [B.olha(k, A=A) for k in A.FEITO if k in a]
