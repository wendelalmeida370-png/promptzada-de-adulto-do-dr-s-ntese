# bens_cozinha: what lies on the board and hangs from the beam of a great house's kitchen, in the pack every people shares (js/nobre-bens-cozinha.js,
# its group «cozinha»): the loaf, the cheese with a wedge gone, the ham, the dried fish, the plaits of onions and of garlic, the herbs, the board where
# somebody was cutting, the wine jar, the bowl, the fried fish, the flat cakes. Each the twin of a thing of the workshop (arte/blender/deco_coisas.py,
# deco_poder.py), inside its box, its foot at 0; what hangs has its back to −Z. A kitchen is plain (D-1226): it is the hand that is the same.
#   python povos/bens_cozinha.py cozinha ver   |   python povos/bens_cozinha.py pacote          (the drafts: NOBRE_RASCUNHO)
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(AQUI), AQUI]
from scipy.interpolate import PchipInterpolator as PI_
import bens as B, bens_casa as C, forma as f, tinta as t
from banca import T, TAM, assa
from forma import TAU, junta, passo
from atelie import Atelie
from bens import RNG, acima, tom
from bens_casa import F32, corda, fora, liso, n_, via
from bens_mesa import I, bola, rd

A = Atelie('bens', Q0=dict(a=56, n=58, o=70), grupo='cozinha'); feito = A.feito
gau = lambda d, w: np.exp(-(d / w) ** 2)
def ser(P, v):
    """A profile [(…)] read at v (0..1 of its length), smooth."""
    P = np.asarray(P, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, :2], axis=0), axis=1))]; return np.stack([PI_(s / s[-1], P[:, i])(v) for i in range(P.shape[1])], -1), s[-1]
def dentro(m, c): return fora(f.limpa(m), c)
def mat_vira(p, d):
    """At p, its −Y turned to look along d."""
    y = -f.nrm(np.asarray(d, float)); x = f.nrm(np.cross(y, [0, 0, 1.0])); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, y, np.cross(x, y), p; return M
def duas(m, e=.0005, du=.05):
    """A sheet seen from both sides: itself and its back, a hair behind it, elsewhere in the picture."""
    k = m.copia(); k.V = k.V - m.normais() * e; k.F = k.F[:, ::-1]; k.uv = k.uv + [du, 0]; k.A['verso'] = np.ones(len(k.V), F32); m.A['verso'] = np.zeros(len(m.V), F32); return m, k


# ------------------------------ the bread and the cheese ------------------------------
def pao(b):
    """A round loaf baked on the hearth's floor: cut across before the fire and opened in it; the crust blistered, the flour left where the hand did not rub it."""
    R, H, y0 = .0865, .098, .034
    def forma(u, v, det):
        s, c = np.clip(np.sin(v), 0, 1), np.cos(v); r = R * np.where(c > 0, s ** .80, s ** .40) * (1 + .030 * np.cos(3 * u + 1) + .018 * np.cos(5 * u)); y = np.where(c > 0, y0 + (H - y0) * np.clip(c, 0, 1) ** .94, y0 * (1 + c)); x, z = r * np.sin(u), r * np.cos(u); m = {}
        if det:
            co, li = 0 * x, 0 * x
            for g in (.62, .62 + math.pi / 2): a, d = x * math.cos(g) + z * math.sin(g), z * math.cos(g) - x * math.sin(g); w = np.sqrt(np.clip(1 - (a / .073) ** 2, 0, 1)); q = gau(d + .0016 * np.sin(a * 160), .0075 * w + 1e-5) * passo(0, .25, w); co = np.maximum(co, q); li = np.maximum(li, gau(np.abs(d) - .0125 * w, .0038) * passo(.1, .5, w))
            bo = np.clip(rd(x, y, z, .0075, 3, 1) - .20, 0, 1) * 3; y = y + (c > 0) * (-.0125 * co + .0042 * li * (1 - co)) + (.0050 * rd(x, y, z, .045, 5) + .0014 * rd(x, y, z, .010, 7) + .0012 * bo) * passo(0, .4, c + .4) * (1 - co) + .0022 * co * rd(x, y, z, .0042, 9, 2); m = dict(corte=co, tom=np.clip(.5 + rd(x, y, z, .030, 11, 3) * 1.4 + .3 * bo, 0, 1), ponta=np.clip(li * .8 + passo(.55, .0, np.abs(c - .10)) * .6, 0, 1), verso=passo(-.72, -.94, c))
        return np.stack([x, y, z], -1), m
    def malha(nu, vs, det): u, v = np.meshgrid(np.linspace(0, TAU, nu + 1), vs, indexing='ij'); P, m = forma(u, v, det); return dentro(f.grade(P, uv=np.stack([u * R, -v * .070], -1), A={k: q.ravel().astype(F32) for k, q in m.items()}), (0, y0, 0))
    b.poe('pao', malha(n_(620, 90), np.linspace(0, math.pi, n_(420, 70)), True), f.fecha_normais(malha(13, np.array([0, .42, .85, 1.25, 1.62, 2.55, math.pi]), False), 89), id=110, gaiola=.0110, peso=1.0); b.monta('pao', ('pao', I), lod=44); b.perto['pao'] = [((0, .05, 0), .27, 24, 26)]


def queijo(b):
    """A wheel pressed in its withy mould, the cloth's folds on its face; a wedge already gone, the paste within pale under its rind."""
    H, a0, a1 = .086, .52, TAU - .24; K = np.array([(.0, H), (.046, H + .0004), (.0920, H - .0004), (.0995, H - .0065), (.1025, .043), (.0998, .0065), (.0925, .0)]); borda = lambda y: np.interp(y, [0, .0065, .043, H - .0065, H], [.0925, .0998, .1025, .0998, .0920]); meio = ((a0 + a1) / 2); c0 = (.05 * math.sin(meio), .04, .05 * math.cos(meio))
    def casca(na, P, det):
        A_, V = np.meshgrid(np.linspace(a0, a1, na), np.arange(len(P)), indexing='ij'); r, y = P[V, 0], P[V, 1]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))][V]; m = {}
        if det:
            x, z = r * np.sin(A_), r * np.cos(A_); la = passo(.0940, .0985, r) * passo(.0, .006, y) * passo(H, H - .006, y); k = y / .0085; ro = np.floor(k); w = np.abs(np.sin(math.pi * k)) ** .7 * (.45 + .55 * np.cos(math.pi * (A_ * 34 / TAU + ro))); d = la * .0013 * w + (1 - la) * (.00022 * (np.sin((x * .9 + z * .44) * 2600) + np.sin((z * .9 - x * .44) * 2600)) - .0011 * gau((x * .75 - z * .66 - .020 - .006 * np.sin(z * 60)), .0016) - .0009 * gau(x * .3 + z * .95 + .031 + .004 * np.sin(x * 80), .0014)) + .0016 * rd(x, y, z, .030, 3) + .0004 * rd(x, y, z, .004, 5)
            r = r + d * la; y = y + d * (1 - la) * (r > .001); m = dict(tom=np.clip(.5 + 1.2 * rd(x, y, z, .022, 7, 3), 0, 1), listra=la * np.clip(1 - w * 1.3, 0, 1), ponta=passo(.55, .70, rd(x, y, z, .011, 9, 2) + .5))
        return dentro(f.grade(np.stack([r * np.sin(A_), y, r * np.cos(A_)], -1), uv=np.stack([A_ * .1, s], -1), A={k: q.ravel().astype(F32) for k, q in m.items()}), c0)
    def fatia(a, nr, ny, det, du):
        q, y = np.meshgrid(np.linspace(0, 1, nr), np.linspace(0, H, ny), indexing='ij'); r = q * borda(y); m = {}; d = 0 * r
        if det: ol = passo(.62, .70, rd(r, y, 0 * r + a, .0068, 21, 1) + .5) * passo(.004, .012, borda(y) - r); d = -.0024 * ol + .0010 * rd(r, y, 0 * r + a, .016, 23) + .0004 * np.sin(y * 900 + 9 * rd(r, y, 0 * r, .02, 5)); m = dict(corte=1 + 0 * r, nervo=ol, ponta=passo(.0050, .0018, np.minimum(borda(y) - r, np.minimum(y, H - y))), tom=np.clip(.5 + rd(r, y, 0 * r + a, .02, 25), 0, 1))
        n = np.array([math.cos(a), 0, -math.sin(a)]) * (1 if a > math.pi else -1); return dentro(f.grade(np.stack([r * math.sin(a), y, r * math.cos(a)], -1) + d[..., None] * n, uv=np.stack([r + du, y], -1), A={k: q_.ravel().astype(F32) for k, q_ in m.items()}), c0)
    b.poe('queijo', junta(casca(n_(760, 120), liso(K, n_(330, 60)), True), fatia(a0, n_(150, 26), n_(130, 22), True, .3), fatia(a1, n_(150, 26), n_(130, 22), True, .45)), f.fecha_normais(junta(casca(12, K[[0, 2, 3, 4, 5, 6]], False), fatia(a0, 2, 3, False, .3), fatia(a1, 2, 3, False, .45)), 60), id=111, gaiola=.0065, peso=1.0); b.monta('queijo', ('queijo', I), lod=40); b.perto['queijo'] = [((0, .04, .02), .30, 14, 26)]


# ------------------------------ what hangs ------------------------------
def presunto(b):
    """A ham cured whole: the rind drawn tight on the shank, the trimmed side dark and dry within its ring of fat, the round of the bone; hung by the hock."""
    P = [(0, .0, 0, .0, .010), (0, .008, 0, .044, .010), (0, .034, 0, .070, .008), (0, .074, 0, .0835, .004), (0, .122, 0, .0850, -.002), (0, .172, 0, .0740, -.007), (0, .222, 0, .0560, -.009), (0, .270, 0, .0390, -.006), (0, .318, 0, .0285, .0), (0, .356, 0, .0245, .004), (0, .378, 0, .0215, .006), (0, .396, 0, .0265, .007), (0, .410, 0, .0190, .007), (0, .415, 0, .0, .007)]; Y = np.array([p[1] for p in P]); s0 = np.r_[0, np.cumsum(np.hypot(np.diff(Y), np.diff([p[3] for p in P])))]; s0 /= s0[-1]; fr, fc, fy = PI_(s0, [p[3] for p in P]), PI_(s0, [p[4] for p in P]), PI_(s0, Y)
    def perna(nu, v, det):
        u, v_ = np.meshgrid(np.linspace(0, TAU, nu + 1), v, indexing='ij'); r, y, cx = fr(v_), fy(v_), fc(v_); x, z = r * np.sin(u), r * .72 * np.cos(u); m = {}
        if det:
            q = np.hypot((x + .004) / .056, (y - .108) / .078); fre = np.cos(u) > .1; ca = passo(1.0, .955, q) * fre; go = gau(q - 1.06, .085) * fre; os_ = passo(.0145, .0125, np.hypot(x - .004, y - .150)) * fre; ru = gau((y - .345), .05); d = .0060 * rd(x, y, z, .050, 3) + .0008 * rd(x, y, z, .0065, 5) - .0014 * passo(.35, .02, np.abs(rd(x * 2.2, y * .45, z * 2.2, .015, 7))) * (1 - ca) * (.4 + ru) - .0040 * ca + .0026 * go + .0052 * os_ + .0013 * ca * rd(x, y * .5, z, .008, 9)
            k = 1 + d / np.maximum(r, .008); x, z = x * k, z * k; m = dict(corte=ca * (1 - os_), ponta=go, nervo=os_, tom=np.clip(.5 + 1.3 * rd(x, y, z, .026, 11, 3), 0, 1), farinha=passo(.62, .72, rd(x, y, z, .0040, 13, 1) + .5) * ca)
        return dentro(f.grade(np.stack([x + cx, y, z], -1), uv=np.stack([u * .066, v_ * .47], -1), A={k: q.ravel().astype(F32) for k, q in m.items()}), (0, .15, 0))
    b.poe('presunto', perna(n_(520, 80), np.linspace(0, 1, n_(560, 90)), True), f.fecha_normais(perna(9, s0[[0, 1, 3, 4, 6, 8, 10, 11, 13]], False), 89), id=112, gaiola=.0125, peso=.9)
    no = [(.006, .372, -.016), (-.003, .384, -.022), (.004, .430, -.026), (.012, .488, -.040), (.014, .499, -.048)]; no2 = [(.008, .372, -.016), (.015, .392, -.020), (.022, .440, -.030), (.017, .488, -.042), (.014, .499, -.048)]; vo = B.roda(.0235, n_(160, 40), .368, 0, 2.0, .0105, False) * [1, 1, .74] + [.006, 0, 0]
    b.poe('presunto-corda', junta(corda(via(no, n_(120, 24)), .0034, .012), corda(via(no2, n_(120, 24)), .0034, .012), corda(vo, .0034, .012)), junta(f.vara(f.redonda(3, .0044), via(no, 4)), f.vara(f.redonda(3, .0044), via(no2, 4)), f.torno_leve([(.0205, .3645), (.0278, .3685), (.0278, .3790), (.0205, .3830)], 8, quina=89).s(1, 1, .76).t(.006, 0, 0)), id=113, gaiola=.0060, peso=.8); b.monta('presunto', ('presunto', I), ('presunto-corda', I), lod=74); b.perto['presunto'] = [((0, .20, 0), .56, 18, 6)]


def peixes(b):
    """Three fish split and dried in the wind, tied by their tails: the flesh side with its ribs, the skin side with its scales."""
    L = .315; Q = np.array([(.0, .0090), (.030, .0125), (.085, .0240), (.150, .0345), (.215, .0385), (.270, .0340), (L - .012, .0240), (L, .0)]); E = np.array([.0030, .0040, .0068, .0088, .0090, .0078, .0050, .0])
    def corpo(nu, v, det):
        P, _ = ser(np.column_stack([Q[:, 0], Q[:, 1], E]), v); u, i = np.meshgrid(np.linspace(0, TAU, nu + 1), np.arange(len(v)), indexing='ij'); q, w, e = P[i, 0], P[i, 1], P[i, 2]; x, z = w * np.sin(u), e * np.sign(np.cos(u)) * np.abs(np.cos(u)) ** .8; y = -q; m = {}
        if det:
            fr = passo(-.05, .25, np.cos(u)) * passo(1.0, .90, np.abs(np.sin(u))) * passo(.02, .06, q); k = np.abs(x) / .0052 + (q - np.abs(x) * .55) / .0088 * 0; cos_ = np.abs(np.sin(math.pi * (q + np.abs(x) * .62) / .0092)) ** .8 * passo(.004, .010, np.abs(x)) * passo(.97, .7, np.abs(x) / np.maximum(w, 1e-4)); esp = gau(x, .0032); esc = np.abs(np.sin(math.pi * (q / .0046 + x / .0062)) * np.sin(math.pi * (q / .0046 - x / .0062))) ** .5
            d = fr * (-.0012 * cos_ + .0021 * esp * (.7 + .3 * np.sin(q * 900)) - .0016 * passo(.004, .008, np.abs(x)) + .0010 * rd(x, y, z, .012, 5)) + (1 - fr) * (.0005 * esc + .0006 * rd(x, y, z, .018, 7)); z = z + d * np.sign(np.cos(u) + 1e-9); x = x * (1 + .09 * np.sin(q * 46 + 1) * passo(.03, .1, q)); m = dict(corte=fr, nervo=fr * np.clip(cos_ * .8 + esp * .0, 0, 1), listra=(1 - fr) * (1 - esc), ponta=fr * esp, tom=np.clip(.5 + 1.2 * rd(x, y, z, .025, 9, 3), 0, 1))
        z = z + .020 * (q / L) ** 2 + .004 * np.sin(q * 20); return dentro(f.grade(np.stack([x, y, z], -1), uv=np.stack([u * .026, q], -1), A={k_: q_.ravel().astype(F32) for k_, q_ in m.items()}), (0, -.16, .006))
    def cauda(nu, nv, det):   # (the tail's fan, up over the cord)
        s, v = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nv), indexing='ij'); w = .0085 + .030 * v ** 1.2; y = -.006 + v * (.044 - .017 * (1 - np.abs(s)) ** 1.5); z = (.0011 * np.abs(np.sin(s * 14)) + .004 * np.sin(s * 3) * v) if det else 0 * s; m = f.limpa(f.grade(np.stack([s * w, y, z], -1), uv=np.stack([s * w, y], -1), A=dict(nervo=np.abs(np.sin(s * 14)).ravel().astype(F32) * .6, tom=np.full(s.size, .3, F32)) if det else {})); m.F = m.F if (m.copia().normais()[:, 2]).mean() > 0 else m.F[:, ::-1]; return duas(m, .0010, .12)
    vl = np.array([0, .14, .34, .60, .80, .95, 1.0]); b.poe('peixe-seco', junta(corpo(n_(300, 50), np.linspace(0, 1, n_(520, 80)), True), *cauda(n_(90, 20), n_(50, 10), True)), junta(f.fecha_normais(corpo(6, vl, False), 89), *[f.fecha_normais(m, 180) for m in cauda(3, 2, False)]), id=114, gaiola=.0075, peso=1.0)
    M = [T(-.026, .372, -.004, .25, 0, -.15) @ np.diag([1.04, 1.04, 1, 1]), T(.030, .366, -.006, -.35, 0, .17) @ np.diag([.93, .95, 1, 1]), T(.002, .358, .014, .06, 0, .02) @ np.diag([1, 1.02, 1, 1])]
    vo = B.roda(.0175, n_(200, 40), .352, 0, 2.6, .013, False) * [1.75, 1, .80] + [.001, 0, .003]; al = [(-.010, .366, -.010), (-.008, .386, -.018), (.0, .407, -.026), (.007, .386, -.018), (.012, .366, -.010)]
    b.poe('peixe-corda', junta(corda(vo, .0028, .011), corda(via(al, n_(120, 24)), .0028, .011)), junta(f.torno_leve([(.0145, .349), (.0215, .3535), (.0215, .3640), (.0145, .3680)], 8, quina=89).s(1.62, 1, .80).t(.001, 0, .003), f.vara(f.redonda(3, .0037), via(al, 5))), id=113, gaiola=.0062, peso=.8); b.monta('peixe-seco', ('peixe-seco', *M), ('peixe-corda', I), lod=78); b.perto['peixe-seco'] = [((0, .22, 0), .46, 16, 6)]


def tranca(b, nome, bulbo, n, R, sobe, fora_, seed, id, cabelo):
    """A plait of straw and the bulbs tied into it, one over another; its loop for the peg."""
    r_ = RNG(seed); top = sobe[1] + .030; EIXO = [(.0, top + .028, -.040), (.002, top, -.034), (-.002, (sobe[0] + top) / 2, -.032), (.0, sobe[0] + .010, -.028)]; ei = via(EIXO, n_(420, 60)); th = np.linspace(0, TAU * 9, len(ei)); fio = [ei + np.stack([.0068 * np.sin(th + k * TAU / 3), 0 * th, .0034 * np.sin(2 * (th + k * TAU / 3))], 1) for k in range(3)]; ca = [corda(q, .0056, .030, lados=18) for q in fio]
    for i in range(26): a, y = r_.uniform(0, TAU), r_.uniform(sobe[0], top); P0 = np.array([math.sin(a) * .006, y, -.030 + .004 * math.cos(a)]); ca.append(corda(via([P0, P0 + [math.sin(a) * .012, .010, .004 * math.cos(a)], P0 + [math.sin(a) * .022, .008 - r_.uniform(0, .02), .006 * math.cos(a)]], n_(24, 6)), .0010, .03, lados=8))
    la = [(.0, top + .020, -.040), (.009, top + .034, -.043), (.0, top + .046, -.046), (-.009, top + .034, -.043), (.0, top + .020, -.040)]; ca.append(corda(via(la, n_(90, 20)), .0026, .02, lados=12)); b.poe(nome + '-palha', junta(*ca), junta(f.vara(f.redonda(4, .0112, .0078), via(EIXO, 5)), f.vara(f.redonda(3, .0036), via(la, 5))), id=117, gaiola=.0085, peso=.9); po = {0: [], 1: []}
    for i in range(n):
        q = i / (n - 1); y = sobe[0] + (sobe[1] - sobe[0]) * q; g = (-1.05, .95, -.05)[i % 3] + r_.uniform(-.16, .16); e = r_.uniform(.88, 1.06) * (1.04 - .12 * q); P = np.array([math.sin(g) * fora_, y + r_.uniform(-.004, .004), -.022 + math.cos(g) * fora_ * .62]); N = f.nrm(np.array([-math.sin(g) * .62, 1.0, -math.cos(g) * .52])); x = f.nrm(np.cross(N, [math.cos(g), .02, -math.sin(g)])); z = np.cross(x, N); a = r_.uniform(0, TAU); c, s = math.cos(a), math.sin(a); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = (x * c + z * s) * e, N * e, (z * c - x * s) * e, P; po[i % 2].append(M)
    for k in (0, 1): b.poe('%s-%d' % (nome, k), bulbo(n_(230, 38), n_(150, 26), True, k), f.fecha_normais(bulbo(7, (0, .19, .47, 1.15, 2.05, math.pi), False, k).s(1.05), 180), id=id, gaiola=.0085, peso=1.1)
    b.monta(nome, (nome + '-palha', I), *[('%s-%d' % (nome, k), *v) for k, v in po.items()], lod=170); b.perto[nome] = [((0, .24, 0), .58, 16, 6), ((0, .20, .02), .20, 20, 10)]
def cebolas(b):
    R = .0285
    def bulbo(nu, nv, det, k):
        def forma(u, v):
            c, s = np.cos(v), np.sin(v); r = R * s ** .92 * (1 + .03 * np.cos(2 * u + k)); y = R * .90 * c + .0200 * gau(v, .24) - .0022 * gau(math.pi - v, .20); x, z = r * np.sin(u), r * np.cos(u)
            if det: ab = passo(.10, .16, rd(x * 1.6, y * .5, z * 1.6, .016, 31 + k, 2)); d = .00030 * np.abs(np.sin(u * 13 + 2 * rd(x, y, z, .02, 3))) + .0007 * ab + .0009 * rd(x, y, z, .015, 5); x, z = x * (1 + d / R), z * (1 + d / R)
            return np.stack([x, y, z], -1)
        X = lambda u, v: (R * np.sin(v) * np.sin(u), R * np.cos(v), R * np.sin(v) * np.cos(u)); return bola(nu, nv, forma, **(dict(nervo=lambda u, v: np.abs(np.sin(u * 13 + 2 * rd(*X(u, v), .02, 3))) ** 6, ponta=lambda u, v: np.maximum(gau(v, .30), gau(math.pi - v, .17)), tom=lambda u, v: np.clip(.5 + 1.3 * rd(*X(u, v), .018, 41 + k, 2), 0, 1), corte=lambda u, v: passo(.10, .13, rd(X(u, v)[0] * 1.6, X(u, v)[1] * .5, X(u, v)[2] * 1.6, .016, 31 + k, 2))) if det else {}))
    tranca(b, 'cebolas', bulbo, 13, R, (.040, .400), .0385, 5, 115, False)
def alho(b):
    R = .0245
    def bulbo(nu, nv, det, k):
        gomo = lambda u: np.abs(np.cos(u * 4.5 + k)) ** .55
        def forma(u, v):
            c, s = np.cos(v), np.sin(v); g = gomo(u) if det else 1.0; r = R * s ** .86 * (1 - .13 * (1 - g) * s); y = R * .74 * c + .0290 * gau(v, .30) - .0014 * gau(math.pi - v, .25); x, z = r * np.sin(u), r * np.cos(u)
            if det: d = .00022 * np.sin(u * 40) + .0007 * rd(x, y, z, .012, 5); x, z = x * (1 + d / R), z * (1 + d / R)
            return np.stack([x, y, z], -1)
        X = lambda u, v: (R * np.sin(v) * np.sin(u), R * np.cos(v), R * np.sin(v) * np.cos(u)); return bola(nu, nv, forma, **(dict(nervo=lambda u, v: np.clip((1 - gomo(u)) * np.sin(v), 0, 1), ponta=lambda u, v: np.maximum(gau(v, .34), gau(math.pi - v, .24)), tom=lambda u, v: np.clip(.5 + 1.2 * rd(*X(u, v), .016, 51 + k, 2) + .25 * np.sin(u * 9), 0, 1)) if det else {}))
    tranca(b, 'alho', bulbo, 15, R, (.034, .420), .0360, 9, 116, True)


def ervas(b):
    """A bunch of herbs hung head down to dry: the stalks in their tie, the leaves curling."""
    r_ = RNG(13); al = []; FO = [f.limpa(f.folha(L, w, lambda q, c=c: (q * .96, c * q * q), n=(n_(26, 8), n_(14, 5)), fundo=.45, nervura=.10, ponta=1.2, base=.2)) for L, w, c in ((.026, .0105, .35), (.021, .0085, .75), (.030, .0100, -.30))]
    def ramo(P, k): C_ = via(P, n_(60, 12)); return corda(C_, .0011, .03, lados=8)
    for i in range(54):
        a, q = i * 2.39996, math.sqrt((i + .5) / 54); fim = np.array([math.sin(a) * q * .064, .030 + .075 * q * q + r_.uniform(-.012, .012), math.cos(a) * q * .046]); P = [(math.sin(a) * .0075 * q, .345, math.cos(a) * .0065 * q), (math.sin(a) * .0070 * q, .312, math.cos(a) * .0060 * q), (fim[0] * .62, .185, fim[2] * .62), tuple(fim)]; C_ = via(P, 24); h = ramo(P, i); h.A['nervo'] = np.ones(len(h.V), F32); h.A['tom'] = np.full(len(h.V), .4, F32); al.append(h); cor_ = r_.uniform(0, 1)
        for j in range(7):
            k = 8 + int(j * 2.4); p, d = C_[min(k, 23)], f.nrm(C_[min(k + 1, 23)] - C_[min(k, 22)] + 1e-9); lado = f.nrm(np.cross(d, [math.sin(j * 2.4 + i), .2, math.cos(j * 2.4 + i)])); n = np.cross(d, lado); Y_ = f.nrm(d * .62 + lado * .80); Z_ = f.nrm(np.cross(np.cross(Y_, n), Y_)); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = np.cross(Y_, Z_), Y_, Z_, p; m = FO[(i + j) % 3].move(M); m.A['tom'] = np.full(len(m.V), np.clip(cor_ + r_.uniform(-.2, .2), 0, 1), F32); al.append(m)
    b.poe('ervas-corpo', junta(*al), f.fecha_normais(f.torno_leve([(.0, .018), (.044, .044), (.0600, .105), (.0410, .200), (.0125, .300), (.0095, .322), (.0115, .347), (.0, .349)], 9, quina=89).s(1, 1, .74), 89), id=118, gaiola=.0140, peso=1.0)
    fo = [f.limpa(f.folha(.036, .0150, lambda q: (q * .95, .40 * q * q), n=(n_(60, 12), n_(30, 8)), fundo=.4, nervura=.10, ponta=1.2, base=.2))]; fo[0].A['tom'] = np.full(len(fo[0].V), .6, F32); lv = f.limpa(f.folha(.037, .0165, lambda q: (q * .95, .40 * q * q), n=(3, 3), fundo=.4, nervura=0, ponta=1.2, base=.2)); b.poe('erva-folha', junta(*duas(fo[0])), junta(*[f.fecha_normais(m, 180) for m in duas(lv)]), id=118, gaiola=.0050, peso=1.2); so = []
    for i in range(38): a = i * 2.39996 + .5; y = .030 + .200 * ((i * 11) % 38) / 38; r = np.interp(y, [.018, .044, .105, .200, .240], [.026, .044, .0600, .0410, .0300]) * .95; e = r_.uniform(.8, 1.15); so.append(T(math.sin(a) * r, y, math.cos(a) * r * .74, a, math.pi - .62 + r_.uniform(-.30, .30), r_.uniform(-.6, .6)) @ np.diag([e, e, e, 1]))
    vo = B.roda(.0118, n_(180, 40), .309, 0, 3.0, .0125, False) * [1, 1, .82]; la = [(.002, .330, -.008), (.006, .346, -.022), (.004, .357, -.034), (-.004, .346, -.022), (-.004, .330, -.008)]; b.poe('ervas-corda', junta(corda(vo, .0021, .010), corda(via(la, n_(80, 18)), .0021, .010)), junta(f.torno_leve([(.0095, .3065), (.0146, .3105), (.0146, .3205), (.0095, .3245)], 8, quina=89).s(1, 1, .82), f.vara(f.redonda(3, .0029), via(la, 4))), id=113, gaiola=.0045, peso=.8)
    b.monta('ervas', ('ervas-corpo', I), ('erva-folha', *so), ('ervas-corda', I), lod=84); b.perto['ervas'] = [((0, .18, 0), .42, 18, 6)]


def milho(b):
    """Ears of maize hung up by their own husks, drawn back, dried and knotted together: two yellow, two dark, one white."""
    L, R = .132, .0188; per = lambda q: R * np.sqrt(np.clip(1 - np.clip((q - .80) / .20, 0, 1) ** 2.2, 0, 1)) * (.86 + .14 * passo(0, .25, q)) * (1 - .10 * q) * passo(-.02, .035, q)
    def espiga(nu, v, det, k):   # (its butt up at 0, its tip down)
        u, q = np.meshgrid(np.linspace(0, TAU, nu + 1), v, indexing='ij'); r = per(q); m = {}; d = 0 * r
        if det: fi = np.abs(np.sin(u * 6 + .5 * np.sin(q * 5 + k))) ** .55; an = np.abs(np.sin(math.pi * (q * 25 + .5 * np.floor((u * 6 + .5 * np.sin(q * 5 + k)) / math.pi)))) ** .55; g = fi * an; d = (.0023 * g - .0009 + .0010 * rd(r * np.sin(u), q * L, r * np.cos(u), .016, 3 + k)) * passo(1.0, .93, q); m = dict(listra=np.clip(1 - g * 1.5, 0, 1), ponta=passo(.93, 1.0, q), tom=np.clip(.5 + 2.0 * rd(np.floor(u * 6 / math.pi) * .01, np.floor(q * 25) * .01, 0 * u + k, .011, 7, 1), 0, 1), corte=0 * u + k)
        r = np.maximum(r + d * (r > .002), 0); return dentro(f.grade(np.stack([r * np.sin(u), -q * L, r * np.cos(u)], -1), uv=np.stack([u * .017, q * L], -1), A={k_: q_.ravel().astype(F32) for k_, q_ in m.items()}), (0, -L / 2, 0))
    for k in (0, 1, 2): b.poe('espiga-%d' % k, espiga(n_(260, 48), np.linspace(0, 1, n_(420, 80)), True, k), f.fecha_normais(espiga(7, np.array([0, .09, .60, .88, .965, 1.0]), False, k).s(1.03), 180), id=130, gaiola=.0060, peso=1.2)
    r_ = RNG(33); no = np.array([0, .325, -.024]); hi, lo = [], []; ears = []
    for i, (x, y, z, k) in enumerate(((-.046, .196, .000, 0), (.044, .204, -.004, 1), (-.017, .172, .024, 2), (.024, .162, .020, 0), (.002, .216, -.018, 1))):
        q = np.array([x, y, z]); d = f.nrm(q - no) * [.55, 1, .55]; ears.append((k, mat_vira(q, d) @ T(0, 0, 0, r_.uniform(0, TAU))))
        for j in range(3):   # (three husks an ear, from its butt back up to the knot, cupping it a little)
            a = j * TAU / 3 + r_.uniform(-.3, .3); o = np.array([math.sin(a), 0, math.cos(a)]); P = [q - [0, .026, 0] + o * .0215, q + [0, .010, 0] + o * .0165, q * .55 + no * .45 + o * .0090, no + o * .0035]; C_ = via(P, n_(70, 14)); w = np.interp(np.linspace(0, 1, len(C_)), [0, .25, .7, 1], [.0060, .0125, .0070, .0036]); lado = f.nrm(np.cross(np.gradient(C_, axis=0), o + [0, .3, 0])); s_ = np.linspace(-1, 1, n_(40, 9)); G = C_[:, None] + lado[:, None] * (s_ * w[:, None])[..., None] - o * (.0040 * (s_ ** 2) * (w / .0125)[:, None])[..., None] + o * (.00045 * np.sin(s_ * 17 + j))[None, :, None]; m = f.grade(G, uv=np.stack(np.meshgrid(np.linspace(0, .16, len(C_)), s_ * .012, indexing='ij'), -1), A=dict(nervo=np.broadcast_to(np.abs(np.sin(s_ * 17 + j)) ** 3, G.shape[:2]).ravel().astype(F32), tom=np.full(G.shape[0] * G.shape[1], r_.uniform(.2, .9), F32))); m = f.limpa(m); m.F = m.F if (np.einsum('ij,j->i', m.copia().normais(), o)).mean() > 0 else m.F[:, ::-1]; hi += duas(m, .0007, .05)
            C2 = via(P, 4); w2 = np.interp(np.linspace(0, 1, 4), [0, .25, .7, 1], [.0062, .0128, .0074, .0042]); l2 = f.nrm(np.cross(np.gradient(C2, axis=0), o + [0, .3, 0])); s2 = np.array([-1., 0, 1]); G = C2[:, None] + l2[:, None] * (s2 * w2[:, None])[..., None] - o * (.0040 * (s2 ** 2) * (w2 / .0125)[:, None])[..., None]; m = f.limpa(f.grade(G, uv=np.stack(np.meshgrid(np.linspace(0, .16, 4), s2 * .012, indexing='ij'), -1))); m.F = m.F if (np.einsum('ij,j->i', m.copia().normais(), o)).mean() > 0 else m.F[:, ::-1]; lo += [f.fecha_normais(x_, 180) for x_ in duas(m, .0007, .05)]
    b.poe('milho-palha', junta(*hi), junta(*lo), id=131, gaiola=.0055, peso=.9); vo = B.roda(.0092, n_(160, 40), .318, 0, 3.0, .016, False) + [0, 0, -.024]; la = [(.002, .334, -.026), (.007, .372, -.036), (.0, .414, -.046), (-.007, .372, -.036), (-.002, .334, -.026)]
    b.poe('milho-corda', junta(corda(vo, .0026, .011), corda(via(la, n_(120, 24)), .0024, .011)), junta(f.torno_leve([(.0066, .3150), (.0128, .3190), (.0128, .3320), (.0060, .3370)], 8, quina=89).t(0, 0, -.024), f.vara(f.redonda(3, .0034), via(la, 5))), id=113, gaiola=.0055, peso=.8); b.monta('milho', *[('espiga-%d' % k, *[M for q, M in ears if q == k]) for k in (0, 1, 2)], ('milho-palha', I), ('milho-corda', I), lod=130); b.perto['milho'] = [((0, .20, 0), .48, 16, 6), ((0, .13, .01), .20, 18, 8)]


# ------------------------------ the board where somebody was cutting ------------------------------
def tabua(b):
    """A board of beech scored by years of knives, the knife left on it; a carrot half cut and its rounds, a whole one, an onion opened."""
    r_ = RNG(17); cort = [(r_.uniform(-.12, .12), r_.uniform(-.07, .07), r_.normal(1.5, .22), r_.uniform(.03, .09), r_.uniform(.4, 1)) for _ in range(46)]
    def rel(face, a, q):
        d = .0010 * rd(a * .25, q, 0 * a, .010, 3) + .0005 * rd(a * .08, q, 0 * a, .0022, 5)
        if face != 'Y': return d
        for x, z, g, L, k in cort: s = (a - x) * math.cos(g) + (q - z) * math.sin(g); e = (q - z) * math.cos(g) - (a - x) * math.sin(g); d = d - .0007 * k * gau(e, .00042) * passo(L / 2, L / 2 - .008, np.abs(s))
        return d - .0022 * np.exp(-((a / .11) ** 2 + (q / .06) ** 2)) - .008 * passo(.0110, .0085, np.hypot(a - .148, q)) * 0
    from banca import faces_altas, FINO
    b.poe('tabua', junta(faces_altas(.335, .0190, .200, .0045, .0011 * FINO, rel)).t(0, .0095, 0), f.caixa(.335, .0190, .200, .0030, faces='xXYzZ').t(0, .0095, 0), id=119, gaiola=.0050, peso=.8)
    # (the knife: a blade worn hollow, a grip of wood and its two rivets)
    def lamina(n, m, det): q, s = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m), indexing='ij'); L = .128; fio = -.0135 - .0030 * np.sin(q * math.pi) + .0190 * passo(.62, 1.0, q) ** 1.3; dorso = .0085 - .0030 * passo(.70, 1.0, q); z = fio + (dorso - fio) * s; y = .0004 + .0011 * s ** .6 * (1 - .5 * q) + (.00010 * rd(q * L, z, 0 * q, .003, 5) if det else 0); return acima(f.limpa(f.grade(np.stack([q * L, y, z], -1), uv=np.stack([q * L, z], -1), A=dict(corte=passo(.22, .10, s).ravel().astype(F32), tom=(rd(q * L, z, 0 * q, .02, 7) + .5).ravel().astype(F32)) if det else {})))
    MF = T(.028, .0205, .062, .30); b.poe('faca-lamina', lamina(n_(260, 40), n_(80, 14), True), lamina(4, 3, False), id=120, gaiola=.0030, peso=1.3); ca = [(.0, .0068, -.0015), (-.030, .0070, -.0010), (-.068, .0070, -.0005), (-.094, .0066, -.0030)]; e_ = lambda k: np.interp(np.linspace(0, 1, k), [0, .2, .55, .85, 1], [.0072, .0088, .0080, .0096, .0070]); al = f.varre(f.redonda(n_(64, 14), 1.0, .72), via(ca, n_(200, 30)), escala=e_(n_(200, 30)), up=(0, 1, 0)); al = al.desloca(.0006 * rd(al.V[:, 0], al.V[:, 1], al.V[:, 2], .012, 9))
    cr = [f.torno([(.0, .0118), (.0030, .0122), (.0024, .0142), (.0, .0148)], n_(40, 9)).t(x, .0004, -.0010) for x in (-.026, -.064)]; [q.A.__setitem__('nervo', np.ones(len(q.V), F32)) for q in cr]; b.poe('faca-cabo', junta(al, *cr), f.vara(f.redonda(5, 1.06, .78), via(ca, 4), escala=e_(4), up=(0, 1, 0), pontas=True), id=121, gaiola=.0042, peso=1.1)
    # (the carrots, lying along X, their thick end at −)
    def cen(nu, v, det, a0=0.0):
        u, q = np.meshgrid(np.linspace(0, TAU, nu + 1), v, indexing='ij'); r = .0142 * (1 - q) ** .42 * (1 - .30 * q) * np.where(q < .06, np.sqrt(np.clip(q / .06, 0, 1)), 1.0); x = -.066 + .135 * q; d = (-.0006 * gau(((q * 21 + .6 * np.sin(u)) % 1) - .5, .10) + .0008 * rd(x, r * np.sin(u), r * np.cos(u), .014, 3)) if det else 0; r = np.maximum(r + d * (r > .002), 0); return dentro(f.grade(np.stack([x, .0138 + r * np.cos(u), r * np.sin(u)], -1), uv=np.stack([u * .013, x], -1), A=dict(nervo=gau(((q * 21 + .6 * np.sin(u)) % 1) - .5, .12).ravel().astype(F32), ponta=passo(.05, .0, q).ravel().astype(F32), tom=np.clip(.5 + rd(x, r * np.sin(u), r * np.cos(u), .02, 5), 0, 1).ravel().astype(F32)) if det else {}), (.0, .0138, 0))
    b.poe('cenoura', cen(n_(150, 26), np.linspace(0, 1, n_(360, 50)), True), f.fecha_normais(cen(6, np.array([0, .06, .5, .85, 1.0]), False).s(1, 1.05, 1.05).t(0, -.0005, 0), 180), id=122, gaiola=.0040, peso=1.1)
    rod = lambda n, det: f.torno([(.0, .0)] + [(.0118, .0), (.0124, .0010), (.0124, .0042), (.0118, .0052)] + [(q, .0053 + (.0004 if det and q < .006 else 0)) for q in np.linspace(.0116, 0, n_(24, 6))], n, (lambda u, v, a, y: (.00016 * np.sin(a * 24) * (y > .005), dict(corte=(y > .0051) * 1.0))) if det else None); b.poe('rodela', rod(n_(110, 24), True), f.torno_leve([(.0122, .0002), (.0124, .0050), (.0, .0054)], 8, quina=50), id=122, gaiola=.0026, peso=1.5)
    # (half an onion, its rings up)
    ha = lambda n, k, det: f.torno([(0, .0), (.012, .0008), (.0215, .0075), (.0262, .0165), (.0268, .0225)] + [(q, .0232) for q in np.linspace(.0262, 0, k)], n, (lambda u, v, a, y: ((-.0007 * gau(((np.linspace(0, 1, 1) * 0 + 1) * (v * 210) % 1) - .5, .14)) * (y > .0229), dict(corte=(y > .0229) * 1.0, nervo=gau(((v * 210) % 1) - .5, .16) * (y > .0229)))) if det else None); b.poe('cebola-meia', ha(n_(200, 36), n_(60, 12), True), f.fecha_normais(f.torno_leve([(.010, .0), (.0225, .0080), (.0270, .0222), (.0, .0234)], 9, quina=60), 60), id=123, gaiola=.0040, peso=1.3)
    y = .0192; b.monta('tabua-corte', ('tabua', I), ('faca-lamina', MF), ('faca-cabo', MF), ('cenoura', T(-.075, y, -.050, .22), T(-.052, y - .0002, -.012, .10) @ np.diag([.62, 1, 1, 1])), ('rodela', *[T(-.004 + i * .0088 + r_.uniform(-.001, .001), y, -.006 + .004 * math.sin(i * 2.1), r_.uniform(0, TAU), 0, -1.15 if i < 3 else 0) @ T(0, 0 if i > 2 else .006, 0) for i in range(5)], T(.062, y, .014, 1)), ('cebola-meia', T(.092, y - .0005, -.052, .4), T(.134, y + .0262, -.030, 2.0, 0, 1.45) @ T(0, -.0115, 0)), lod=130); b.perto['tabua-corte'] = [((0, .02, 0), .42, 22, 34), ((.02, .03, .0), .22, -24, 26)]


# ------------------------------ the clay ------------------------------
def anforeta(b):
    """A wine jar of the potter's ordinary ware: the wheel's lines up its side, two bands of thin slip, pitch run down from the mouth; its stopper struck over with plaster."""
    H = .474; K = np.array([(.0, .0), (.0300, .0), (.0330, .006), (.0265, .020), (.0320, .040), (.0560, .110), (.0790, .195), (.0900, .275), (.0850, .335), (.0610, .382), (.0365, .408), (.0310, .430), (.0330, .452), (.0415, .462), (.0425, H - .002), (.0380, H)]); pr = liso(K[1:], n_(900, 130)); pe = lambda y: np.interp(y, K[:, 1], K[:, 0])
    def rel(u, v, a, y):
        q = np.stack([np.sin(a) * .09, y, np.cos(a) * .09], -1).astype(F32); es = gau(((a * 3 / TAU + .3) % 1 - .5) * TAU / 3 * .034 + .003 * np.sin(y * 60), .0042 + .003 * passo(.33, .44, y)) * passo(.250 + .05 * np.sin(np.floor(a * 3 / TAU + .3) * 2.3), .33, y) * (y < H - .012); fa = np.maximum(passo(.0032, .0022, np.abs(y - .318)), passo(.0014, .0008, np.abs(y - .306)))
        return .00026 * np.sin(v * 760 + 1.3 * np.sin(a)) * (.4 + 1.2 * t.ruido(q, .06, 5, 1)) * passo(.45, .40, y) + .0016 * (t.ruido(q, .050, 2, 3) - .5) + .0007 * es, dict(listra=fa, corte=np.clip(es * 1.4, 0, 1), tom=np.clip(.5 + 1.3 * (t.ruido(q, .045, 9, 3) - .5), 0, 1))
    AL = [(.0335, .446, 0), (.0600, .4495, 0), (.0745, .430, 0), (.0785, .395, 0), (.0745, .352, 0), (.0700, .338, 0)]; alca = lambda n, s, alto: (lambda c: (corda(c, .0074, .5, fios=2, lados=30) if alto else f.vara(f.redonda(5, .0086, .0064), c)))(via([(x * s, y, z) for x, y, z in AL], n)); ps = [alca(n_(260, 40), s, True) for s in (1, -1)]; [q.A.__setitem__('tom', np.full(len(q.V), .5, F32)) for q in ps]
    b.poe('anforeta-corpo', [f.torno(pr, n_(620, 90), rel), *ps], junta(f.torno_leve(K[[1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 14]], 12, quina=75), alca(6, 1, False), alca(6, -1, False)), id=124, gaiola=.0085, peso=.8)
    ta = lambda u, v, a, y: .0030 * rd(np.sin(a) * .03, y, np.cos(a) * .03, .020, 3) * (y > H - .004) + .0006 * rd(np.sin(a) * .03, y, np.cos(a) * .03, .004, 5) + .0018 * passo(.0034, .0026, np.abs(np.hypot(v - .046, 0) - .008)) * 0; P2 = [(.0405, H - .008), (.0452, H - .003), (.0440, H + .008), (.0300, H + .0185), (.0120, H + .0225), (.0, H + .0230)]; b.poe('anforeta-tampa', f.torno(liso(P2, n_(140, 26)), n_(260, 44), ta), f.torno_leve(P2, 10, quina=80), id=125, gaiola=.0055, peso=1.0)
    b.monta('anforeta', ('anforeta-corpo', I), lod=110); b.monta('anforeta-tampa', ('anforeta-tampa', I), lod=24); b.perto['anforeta'] = [((0, .24, 0), .62, 20, 10)]


def pratos(b):
    """A bowl of the kitchen's clay and the stew in it; an oval dish and the fish fried whole."""
    K = np.array([(.0400, .0), (.0440, .0008), (.0450, .0050), (.0700, .0140), (.1010, .0330), (.1165, .0530), (.1185, .0580), (.1140, .0585), (.0960, .0360), (.0640, .0190), (.0, .0150)]); q3 = lambda a, y: (np.sin(a) * .1, y, np.cos(a) * .1)
    lou = lambda u, v, a, y: (.00018 * np.sin(v * 980) * (.4 + 1.2 * (rd(*q3(a, y), .05, 5, 1) + .5)) + .0010 * rd(*q3(a, y), .04, 2, 3), dict(listra=passo(.0020, .0012, np.abs(v - .1125)) * 1.0, tom=np.clip(.5 + 1.2 * rd(*q3(a, y), .04, 9, 3), 0, 1))); b.poe('prato-barro', f.torno(liso(K, n_(520, 80)), n_(560, 80), lou), f.torno_leve(K[[0, 2, 4, 6, 7, 8, 9]], 14, quina=70), id=126, gaiola=.0055, peso=.9)
    def papa(u, v, a, y): r = np.interp(v, [0, .092], [.092, 0]); x, z = r * np.sin(a), r * np.cos(a); pe = np.clip(rd(x, 0 * x, z, .017, 3, 1) - .06, 0, 1) * passo(.090, .070, r); return np.minimum(.0085, .018 * pe ** .8) + .0014 * rd(x, 0 * x, z, .006, 5) - .0012 * gau(r - .088, .003), dict(corte=passo(.02, .10, pe), tom=np.clip(.5 + 1.6 * rd(x, 0 * x, z, .010, 7, 2), 0, 1), ponta=passo(.70, .78, rd(x, 0 * x, z, .0046, 11, 1) + .5) * passo(.02, .0, pe))
    PP = [(.0950, .0350), (.0620, .0415), (.0, .0435)]; b.poe('prato-papa', f.torno(np.stack([np.linspace(.0945, 0, n_(260, 44)), np.interp(np.linspace(.0945, 0, n_(260, 44)), [0, .06, .0945], [.0405, .0385, .0345])], 1), n_(420, 70), papa), f.torno_leve(PP, 12, quina=89), id=127, gaiola=.0100, peso=1.2); b.monta('prato', ('prato-barro', I), lod=70); b.monta('prato-papa', ('prato-papa', I), lod=20); b.perto['prato'] = [((0, .03, 0), .32, 20, 30)]
    K2 = np.array([(.060, .0), (.064, .0006), (.066, .0035), (.100, .0090), (.1300, .0200), (.1335, .0225), (.1290, .0232), (.0980, .0135), (.0, .0085)]); Z = .635; b.poe('travessa', f.torno(liso(K2, n_(430, 70)), n_(560, 80), lou).s(1, 1, Z), f.torno_leve(K2[[0, 2, 3, 5, 6, 7, 8]], 14, quina=70).s(1, 1, Z), id=126, gaiola=.0055, peso=.9)
    # (the fish, along X, its head at −: scored thrice, its skin burnt by the pan)
    Q = np.array([(-.104, .0, .0), (-.098, .0085, .0075), (-.078, .0185, .0120), (-.045, .0255, .0145), (.0, .0245, .0140), (.045, .0160, .0100), (.072, .0085, .0058), (.080, .0070, .0040), (.084, .0, .0)]); s0 = (Q[:, 0] + .104) / .188
    def peixe(nu, v, det):
        u, q = np.meshgrid(np.linspace(0, TAU, nu + 1), v, indexing='ij'); w, e = PI_(s0, Q[:, 1])(q), PI_(s0, Q[:, 2])(q); x = -.104 + .188 * q; z, y = w * np.sin(u), e * np.cos(u); m = {}
        if det:
            up = np.cos(u) > 0; gu = gau(x + .068 - .30 * (z / .02) ** 2 * .02, .0016) * up; ta = np.maximum.reduce([gau(x - c + z * .55, .0022) for c in (-.030, .004, .036)]) * passo(.021, .013, np.abs(z)) * up; ol = passo(.0042, .0034, np.hypot(x + .086, z - .0015)) * up; ea = np.abs(np.sin(math.pi * (x / .0050 + z / .0060)) * np.sin(math.pi * (x / .0050 - z / .0060))) ** .6 * (x > -.064); d = .0004 * ea - .0013 * gu - .0026 * ta + .0011 * gau(np.hypot(x + .086, z - .0015) - .0040, .0011) * up + .0008 * rd(x, y, z, .010, 5); y = y + d * np.sign(np.cos(u) + 1e-9); m = dict(corte=ta, nervo=np.clip(gu + ol * 0, 0, 1), listra=1 - ea, ponta=ol, tom=np.clip(.5 + 1.5 * rd(x, y, z, .020, 9, 3), 0, 1))
        return dentro(f.grade(np.stack([x, y, z], -1), uv=np.stack([u * .018, x], -1), A={k: a.ravel().astype(F32) for k, a in m.items()}), (0, 0, 0))
    def cauda(n, k, det): s, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(0, 1, k), indexing='ij'); w = .0066 + .020 * v ** 1.1; x = .078 + v * (.034 - .015 * (1 - np.abs(s)) ** 1.4); m = acima(f.limpa(f.grade(np.stack([x, (.0008 * np.abs(np.sin(s * 13)) if det else 0) + .004 * v, s * w], -1), uv=np.stack([x, s * w], -1), A=dict(listra=np.abs(np.sin(s * 13)).ravel().astype(F32)) if det else {}))); return duas(m, .0010, .10)
    b.poe('peixe-frito', junta(peixe(n_(230, 38), np.linspace(0, 1, n_(420, 60)), True), *cauda(n_(70, 16), n_(40, 9), True)), junta(f.fecha_normais(peixe(7, s0[[0, 2, 3, 4, 5, 7, 8]], False), 89), *[f.fecha_normais(m, 180) for m in cauda(3, 2, False)]), id=128, gaiola=.0060, peso=1.3); b.monta('prato-peixe', ('travessa', I), lod=70); b.monta('peixe-frito', ('peixe-frito', T(-.006, .0225, .004, .12)), lod=40); b.perto['prato-peixe'] = [((0, .02, 0), .36, 20, 34)]


def tortilhas(b):
    """Flat cakes of maize one on another, spotted by the hot clay, none quite round."""
    n, e, R = 6, .0052, .0855; pts = []; r_ = RNG(29)
    for i in range(n): r = R * (1 - .03 * (i % 2) - .010 * i); y0 = i * e; pts += [(r - .0050, y0 + .0003), (r - .0006, y0 + .0018), (r, y0 + e * .5), (r - .0010, y0 + e - .0014), (r - .0060, y0 + e - .0004)]
    topo = [(q, n * e + .0008 * math.sin(q * 90)) for q in np.linspace(R * .90, 0, n_(150, 26))]; q = np.concatenate([np.linspace(a, c, max(2, int(6 / B.FINO))) for a, c in zip(np.array(pts)[:-1], np.array(pts)[1:])] + [np.array(topo)]); fa = [r_.uniform(0, TAU) for _ in range(n)]
    def rel(u, v, a, y): pe_ = passo(.0008, .0040, y); k = np.clip((y / e).astype(int) if np.ndim(y) else int(y / e), 0, n - 1); fz = np.array(fa)[k]; r = np.interp(v, *[np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))], q[:, 0]]); x, z = r * np.sin(a), r * np.cos(a); la = passo(.05, .08, r); up = y > n * e - .0030; qm = passo(.60, .72, rd(x, 0 * x, z, .012, 3, 2) + .5) * up; return (.0032 * np.sin(2 * a + fz) + .0018 * np.sin(5 * a + fz * 2)) * la * (.35 + .65 * pe_) * pe_ + (.0014 * rd(x, 0 * x, z, .014, 5) + .0010 * qm) * up, dict(corte=qm, tom=np.clip(.5 + 1.2 * rd(x, y, z, .020, 7, 2), 0, 1), listra=passo(.0012, .0004, np.minimum(y % e, e - y % e)) * (1 - up), ponta=passo(R * .80, R, r) * up)
    b.poe('tortilhas', f.torno(q, n_(520, 80), rel), f.torno_leve([(.0800, .0), (.0870, .0060), (.0845, n * e - .0050), (.0760, n * e + .0006), (.0, n * e + .0010)], 13, quina=60), id=129, gaiola=.0065, peso=1.0); b.monta('tortilhas', ('tortilhas', I), lod=36); b.perto['tortilhas'] = [((0, .02, 0), .26, 20, 28)]


# ------------------------------ the paint ------------------------------
@feito
def cozinha(tam=TAM or 2048):
    r = A.assado('cozinha', lambda: assa((pao, queijo, presunto, peixes, cebolas, alho, ervas, milho, tabua, anforeta, pratos, tortilhas), tam, ('listra', 'tom', 'nervo', 'ponta', 'corte', 'farinha', 'verso'))); T_ = t.Tela(r[1], r[2]); P = T_.P; i = T_.id; K = lambda k: T_[k][..., None]; L = t.lin; n = t.ruido(P, .013, 3, 3)[..., None]; q = t.ruido(P, .0018, 5, 1)[..., None]; fu = np.clip(T_.fundo * .9 + (1 - T_.AO) * .5, 0, 1)[..., None]; um = np.ones(3, F32); gr = 1 + (q - .5) * .16; M = t.mist; poe = lambda c, ru, id_, h=0.0: T_.poe((c, np.broadcast_to(np.asarray(ru, F32), P.shape[:2]), 0.0, h), i(id_))
    # (the loaf: gold where it is thin, brown where it met the fire, the crumb pale in its cuts, flour in what is sunk; its foot grey with ash)
    c = M(L('#c98d42'), L('#8a4c1c'), np.clip(K('tom') * 1.15 - .1, 0, 1)); c = M(c, L('#4f2510'), np.clip(K('ponta') * .75 + (n - .6) * .5, 0, .85)); c = M(c, L('#e7c992') * (.86 + .3 * q), np.clip(K('corte') * 1.15, 0, 1)); c = M(c, L('#f1e4cb'), np.clip(passo(.52, .74, n) * .55 * (1 - K('corte')) + fu * .25, 0, .7)); c = M(c, L('#6b5138'), K('verso') * .7) * (1 - .45 * fu); poe(c * gr, .62 + .14 * (n[..., 0] - .5), 110)
    # (the cheese: a rind of straw and bloom, the mould's marks brown in it; the paste)
    c = M(L('#c9a052'), L('#e1c27e'), K('tom')); c = M(c, L('#7c5524'), K('listra') * .75); c = M(c, L('#efe6cf'), K('ponta') * .55); c = M(c, L('#f0dba0') * (.93 + .14 * K('tom')), K('corte')); c = M(c, L('#a9803a'), K('corte') * K('ponta') * .8); c = M(c, L('#c9a862'), K('nervo') * .6) * (1 - .5 * fu); poe(c * gr, .56 + .12 * T_['corte'] * -1 + .1 * (n[..., 0] - .5), 111)
    # (the ham: the rind like old amber, the lean dark and close, the fat gone yellow, the bone; salt and pepper on it)
    c = M(L('#8c4a1d'), L('#c78a47'), np.clip(K('tom') * 1.2 - .1 + (n - .5) * .3, 0, 1)); c = M(c, L('#e3c592'), np.clip(K('ponta') * 1.2, 0, 1)); le = M(L('#4a1410'), L('#8c2f24'), np.clip(K('tom') + (n - .5) * .5, 0, 1)); c = M(c, le, K('corte')); c = M(c, L('#d9b98c'), passo(.62, .74, n) * K('corte') * .35); c = M(c, L('#e8dcc0'), K('nervo')); c = M(c, L('#efe9de'), K('farinha') * passo(.4, .6, n) * .5) * (1 - .55 * fu); poe(c * gr, .40 + .16 * (n[..., 0] - .5) + .16 * T_['corte'], 112); T_.poe(C.linho(T_, '#a3814f', 62), i(113))
    # (the dried fish: the flesh straw-coloured, its bone; the skin silver gone to brown)
    c = M(L('#6d6a5e'), L('#b7ab8e'), np.clip(K('tom') + (n - .5) * .4, 0, 1)); c = M(c, L('#2f2c28'), K('listra') * .5); fl = M(L('#c79a5c'), L('#e9cf9c'), np.clip(K('tom') + (n - .5) * .4, 0, 1)); fl = M(fl, L('#8d5a2a'), K('nervo') * .6); fl = M(fl, L('#f0e6cc'), K('ponta') * .8); c = M(c, fl, K('corte')) * (1 - .6 * fu); poe(c * gr, .50 + .1 * (n[..., 0] - .5), 114)
    # (the onions: copper skins, paler where a leaf of it came off; the garlic: white paper, violet at its foot; their plait)
    c = M(L('#8a3f16'), L('#cf8a3e'), np.clip(K('tom') * 1.1 + (n - .5) * .4, 0, 1)); c = M(c, L('#e8b877'), K('corte') * .55); c = M(c, L('#5a2810'), K('nervo') * .45); c = M(c, L('#c9a76c'), K('ponta') * .8) * (1 - .62 * fu); poe(c * gr, .30 + .16 * n[..., 0] + .2 * T_['ponta'], 115)
    c = M(L('#ddd2bd'), L('#f3ecdd'), np.clip(K('tom') + (n - .5) * .4, 0, 1)); c = M(c, L('#9c7a92'), np.clip(K('nervo') * .65 + (1 - K('tom')) * .20, 0, .7)); c = M(c, L('#c8b48c'), K('ponta') * .75) * (1 - .58 * fu); poe(c * gr, .50, 116); c = M(L('#a37f42'), L('#d9bc7c'), np.clip(n * 1.2 - .1, 0, 1)) * (1 - .75 * fu); poe(c * (1 + (q - .5) * .35), .74, 117, (q[..., 0] - .5) * F32(.0002))
    c = M(L('#4c5a34'), L('#8f9a68'), np.clip(K('tom') * .9 + (n - .5) * .5, 0, 1)); c = M(c, L('#8a7446'), K('nervo') * .8); c = M(c, L('#a9ad86'), K('verso') * .5) * (1 - .70 * fu); poe(c * gr, .72, 118)
    # (the board, stained by what was cut on it; the knife; the roots)
    mad = t.madeira(T_, (1, 0, 0), '#b8895a', '#7d5230', .0075, .52, 71); X, Y, Z = P[..., 0], P[..., 1], P[..., 2]; mi = np.exp(-((X / .11) ** 2 + (Z / .065) ** 2))[..., None] * (Y > .012)[..., None]; c = M(mad[0], L('#d8b98c'), mi * .35); c = M(c, L('#b0692c'), mi * passo(.55, .75, n) * .30) * (1 - .55 * fu); T_.poe((c, .60 + .1 * (n[..., 0] - .5), 0.0, (q[..., 0] - .5) * F32(.0001)), i(119))
    c = M(L('#4a4744'), L('#8d8a85'), np.clip(K('tom') * .8 + (n - .5) * .5, 0, 1)); c = M(c, L('#d5d3ce'), K('corte')); T_.poe((c, np.clip(.42 - .16 * T_['corte'] + .2 * (n[..., 0] - .5), .15, .9), .92, 0.0), i(120)); m2 = t.madeira(T_, (1, 0, 0), '#6b4425', '#3a2212', .0050, .42, 73); T_.poe((M(m2[0], L('#b08a4a'), K('nervo')), .45, 0.0, 0.0), i(121))
    c = M(L('#c9561a'), L('#e8862f'), np.clip(K('tom') + (n - .5) * .4, 0, 1)); c = M(c, L('#8c3a12'), K('nervo') * .45); c = M(c, L('#6d7c34'), K('ponta') * .8); rr = np.hypot(X, Z)[..., None]; c = M(c, M(L('#f0a24a'), L('#e4741f'), passo(.0050, .0064, rr)), K('corte')) * (1 - .5 * fu); poe(c * gr, .42, 122)
    c = M(L('#b5672c'), L('#8a3f16'), n); c = M(c, L('#f2ecd8'), K('corte')); c = M(c, L('#c9c79a'), K('nervo') * .55) * (1 - .4 * fu); poe(c, .30 + .3 * (1 - T_['corte']), 123)
    # (the clay, neutral: the world says whose; its slip, the pitch, the plaster; what is in the bowl, neutral too)
    c, n1, f1 = C.neutro(T_, .74, .15, .050, 12, .60, .06); c = c * (1 + (q - .5) * .18) * (.90 + .20 * K('tom')) * (1 - .55 * K('listra')); c = M(c, L('#1a120c'), np.clip(K('corte'), 0, 1) * .88); T_.poe((c, .80 - .42 * T_['corte'], 0.0, (q[..., 0] - .5) * F32(.0003)), i(124)); poe(M(L('#cfc3a8'), L('#ece4d0'), n) * (1 - .5 * fu), .88, 125, (q[..., 0] - .5) * F32(.0004))
    c, n1, f1 = C.neutro(T_, .74, .15, .045, 14, .60, .06); T_.poe((c * (1 + (q - .5) * .16) * (1 - .55 * K('listra')), .72, 0.0, (q[..., 0] - .5) * F32(.0002)), i(126)); c = um * .72 * (.72 + .5 * K('tom')) * (1 + (n - .5) * .3); c = M(c, um * np.array([.92, .86, .74], F32), K('corte') * .55); c = M(c, um * np.array([.34, .46, .16], F32), K('ponta') * .8) * (1 - .45 * fu); poe(c, .30 + .22 * T_['corte'], 127)
    c = M(L('#8a4f1e'), L('#d29a4c'), np.clip(K('tom') * 1.2 - .1 + (n - .5) * .4, 0, 1)); c = M(c, L('#3a1c0c'), np.clip(K('listra') * .35 + passo(.60, .80, n) * .55 + K('nervo') * .7, 0, .9)); c = M(c, L('#f0dfbd'), np.clip(K('corte') * 1.2, 0, 1)); c = M(c, L('#e9e4d6'), K('ponta')) * (1 - .5 * fu); poe(c * gr, .38 + .14 * (n[..., 0] - .5), 128)
    c = M(L('#dcb965'), L('#efd9a0'), np.clip(K('tom') + (n - .5) * .4, 0, 1)); c = M(c, L('#6d3d16'), np.clip(K('corte') * (.45 + .5 * n), 0, .85)); c = M(c, L('#b9863a'), K('ponta') * .4); c = M(c, L('#7a5426'), K('listra') * .6) * (1 - .55 * fu); poe(c * gr, .74, 129)
    # (the maize: yellow, dark red with some yellow in it, white; the husks)
    es = K('corte'); am = M(L('#d99a22'), L('#f2c65a'), K('tom')); es_ = M(L('#4a1418'), L('#8c2c22'), K('tom')); es_ = M(es_, L('#d9a23a'), passo(.86, .90, K('tom'))); br = M(L('#dccfae'), L('#f2ead2'), K('tom')); c = np.where(es < .5, am, np.where(es < 1.5, es_, br)); c = M(c, L('#5c3a16'), K('listra') * .55) * (1 - .5 * fu); poe(c * gr, .34 + .3 * T_['listra'], 130)
    c = M(L('#b99a5c'), L('#e4d3a0'), np.clip(K('tom') * .8 + (n - .5) * .4, 0, 1)); c = M(c, L('#8d6f3c'), K('nervo') * .5) * (1 - .6 * fu); poe(c * gr, .70, 131)
    B.guarda_('cozinha', r, T_.fim(ao=.95), A)


if __name__ == '__main__':
    a = [k for k in sys.argv[1:] if k != 'ver']; A.main(a) if a else None
    if 'ver' in sys.argv: [B.olha(k, A=A) for k in A.FEITO if k in a]
