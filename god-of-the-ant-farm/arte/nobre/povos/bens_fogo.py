# bens_fogo: the fire a house carries to where people sit, in the pack every people shares (js/nobre-bens-fogo.js, its group «fogo»): the brazier of
# clay with its embers, alive or dead, and the splinters of heart pine in their holder on the wall. Each the twin of a thing of the workshop
# (arte/blender/deco_luz.py): inside its box, its foot at 0 — the torch's back at the wall —, its fire where the workshop's anchor says.
#   python povos/bens_fogo.py fogo ver   |   python povos/bens_fogo.py pacote          (the drafts: NOBRE_RASCUNHO)
import math, os, sys
import numpy as np
from scipy.spatial import HalfspaceIntersection
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(AQUI), AQUI]
import bens as B, forma as f, tinta as t
from banca import T, TAM, assa
from forma import TAU, junta, passo
from atelie import Atelie
from bens import RNG
from bens_casa import F32, corda, liso, n_, via
from bens_mesa import I, bola, nas, rd
from bens_miudo import gau, volta

A = Atelie('bens', Q0=dict(a=56, n=58, o=70), grupo='fogo'); feito = A.feito
racha = lambda x, y, z, e, s, w: np.exp(-(rd(x, y, z, e, s, 2) / w) ** 2)   # (where a noise crosses nothing: thin lines that branch, as a coal cracks)


# ------------------------------ the brazier ------------------------------
def degraus(L, d, z, det, faces='xXzZ', rel=None):
    """A slab cut in steps, its face to +Z: L = [(wide, from, to)] — each step a hair into the next."""
    return junta(*[(f.caixa_alta(w, b_ - a_, d, .0026, .0013, rel(a_, b_) if rel else None) if det else f.caixa(w, b_ - a_, d, 0, faces=faces)).t(0, (a_ + b_) / 2, z) for w, a_, b_ in L])
def bacia(b):
    """A wide bowl on three stepped feet: a row of knobs pressed on under the rim between two cords of clay, a band of stepped merlons painted below them, a twisted handle at either side."""
    P = np.array([(.0, .0330), (.0450, .0325), (.0780, .0370), (.1080, .0500), (.1320, .0700), (.1480, .0920), (.1570, .1110), (.1612, .1190), (.1634, .1245), (.1626, .1285), (.1592, .1300), (.1548, .1280), (.1480, .1160), (.1370, .0980), (.1200, .0840), (.0, .0770)])
    p = liso(P, n_(760, 130)); sv = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; i0, ir = int(np.argmin(p[:, 1])), int(np.argmax(p[:, 1])); vr = sv[ir]; em = lambda y: float(np.interp(y, p[i0:ir, 1], sv[i0:ir])); vb, c1, c2, g0, g1 = em(.1160), em(.1108), em(.1212), em(.0745), em(.1035)
    def rel(u, v, a, y):
        x, z = np.sin(a) * .15, np.cos(a) * .15; fo = v < vr; N, M = 44, 20; e = np.hypot((((a * N / TAU) % 1) - .5) * TAU / N * .160, v - vb); bo = fo * (e < .0046); s = (a * M / TAU) % 1; q = np.abs(s - .5); k = (v - g0) / (g1 - g0); alto = np.select([q < .115, q < .235, q < .355], [.90, .62, .34], .0)
        me = fo * (k > 0) * (k < alto) * 1.0; li = fo * np.maximum.reduce([passo(e_, e_ - .0006, np.abs(v - c)) for c, e_ in ((g0 - .0022, .0016), (g1 + .0012, .0011), (g0 - .0068, .0008))]); po = fo * passo(.0036, .0029, np.hypot((np.abs(s - .5) - .5) * TAU / M * .146, v - (g0 + .70 * (g1 - g0))))
        co = np.maximum(gau(v - c1, .0013), gau(v - c2, .0013)) * fo; d = .0036 * np.sqrt(np.clip(1 - (e / .0046) ** 2, 0, 1)) * fo + .0016 * co * (.62 + .38 * np.abs(np.sin(a * 66))) + .0013 * rd(x, y, z, .06, 3, 2) + .00022 * rd(x, y, z, .0016, 8) - .0005 * (v > vr) * np.abs(np.sin(v * 420 + 2 * np.sin(a * 2)))
        fu = np.clip(passo(.088, .124, y) * (v > vr) + .55 * passo(.120, .130, y) + .30 * passo(.10, .128, y) * passo(.0, .22, rd(x, 0 * y, z, .05, 11, 2)), 0, 1); return d, dict(greca=np.clip(me + li, 0, 1), ponto=po, botao=np.maximum(bo * 1.0, co), dentro=(v > vr) * 1.0, fuligem=fu, tom=np.clip(.5 + 1.3 * rd(x, y, z, .05, 5, 3), 0, 1))
    b.poe('bacia', f.torno(p, n_(980, 150), rel), f.torneado(P[[1, 3, 4, 5, 7, 9, 10, 12, 14]], 24, quina=70), id=1, gaiola=.0070, peso=.80)
    PE = [(.036, .0, .0190), (.052, .0175, .0360), (.068, .0345, .0600)]; anel = lambda a_, b_: (lambda fc, u, v: -.0013 * gau(np.hypot(u, v + (a_ + b_) / 2 - .0455) - .0090, .0013) * (fc in 'zZ') + .0005 * rd(u, v, 0 * u, .012, 5, 2)); b.poe('bacia-pe', degraus(PE, .0170, 0, True, rel=anel), degraus(PE, .0170, 0, False), id=2, gaiola=.0050, peso=.9)
    al = lambda n: np.stack([.1605 + .0250 * np.cos(q := np.linspace(-1.85, 1.85, n)), .1050 + .0235 * np.sin(q), .0016 * np.sin(q * 2)], 1); b.poe('bacia-alca', corda(al(n_(260, 50)), .0072, .036, 2, 40, up=(0, 0, 1)), f.vara(f.redonda(5, .0074), al(7), up=(0, 0, 1)), id=3, gaiola=.0055, peso=1.15)
    b.monta('braseira', ('bacia', I), ('bacia-pe', *[T(math.sin(g) * .1000, 0, math.cos(g) * .1000, g) for g in (0, TAU / 3, -TAU / 3)]), ('bacia-alca', I, T(r=math.pi)), lod=150); b.perto['braseira'] = [((0, .09, .12), .22, 12, 24)]
def pedaco(w, h, d, seed):
    """A coal broken off a burnt branch: a box's six sides gone askew, two corners struck off. → (the high one, the light one, each of its sides its own piece of the picture)"""
    r_ = RNG(seed); E = []
    for ax, L in enumerate((w, h, d)):
        for sg in (1, -1): n = np.zeros(3); n[ax] = sg; E.append((f.nrm(n + r_.uniform(-.30, .30, 3)), L / 2 * r_.uniform(.84, 1.0)))
    for _ in range(2): n = f.nrm(np.array([r_.choice([-1, 1]), 1.0, r_.choice([-1, 1])]) * r_.uniform(.5, 1.0, 3)); E.append((n, float(np.abs(n) @ [w, h, d]) / 2 * r_.uniform(.58, .70)))
    N, D = np.array([e[0] for e in E]), np.array([e[1] for e in E]); Q = HalfspaceIntersection(np.c_[N, -D], np.zeros(3)).intersections; L = []
    for i in range(len(N)):
        q = Q[np.abs(Q @ N[i] - D[i]) < 1e-7]; q = q[np.unique(np.round(q, 6), axis=0, return_index=True)[1]]
        if len(q) < 3 or N[i, 1] < -.7: continue   # (the side it lies on is in the ash)
        c = q.mean(0); x = f.nrm(q[0] - c); y = np.cross(N[i], x); q = q[np.argsort(np.arctan2((q - c) @ y, (q - c) @ x))]; m = f.Malha(q, np.array([(0, k, k + 1) for k in range(1, len(q) - 1)]), None, np.stack([(q - c) @ x, (q - c) @ y], 1) + [i, 0], np.repeat(N[i:i + 1], len(q), 0)); L.append(m)
    def raio(U): k = N @ U.reshape(-1, 3).T; r = np.where(k > 1e-3, D[:, None] / np.maximum(k, 1e-3), 9.0); return (-np.log(np.exp(-(r - r.min(0)) * 1500).sum(0)) / 1500 + r.min(0)).reshape(U.shape[:2])
    def forma_(u, v): U = nas(1, [u, v]); X = U * raio(U)[..., None]; x, y, z = X[..., 0], X[..., 1], X[..., 2] + seed; return X + U * (.0030 * rd(x, y, z, .012, 2, 3) - .0021 * racha(x, y, z, .0135, 5, .070) - .0005 * np.abs(np.sin(x * 1100 + 3 * np.sin(z * 300))))[..., None]
    X_ = lambda u, v: (lambda U: U * raio(U)[..., None] + [0, 0, seed])(nas(1, [u, v])); mk = lambda fn: (lambda u, v: fn(*np.moveaxis(X_(u, v), -1, 0)))
    return bola(n_(300, 60), n_(170, 34), forma_, racha=mk(lambda x, y, z: racha(x, y, z, .0135, 5, .070)), tom=mk(lambda x, y, z: np.clip(.5 + 1.2 * rd(x, y, z, .014, 9, 3), 0, 1))), junta(*L)
def brasas(b):
    """The bed of ash with its coals and the ends of two sticks; twice, for the painter: alive, and gone out."""
    R = .1455; alto = lambda x, z: .1115 - .0130 * (np.hypot(x, z) / .137) ** 2; onde = [(r * math.sin(a), r * math.cos(a), a) for r, a in ((.006, .3), (.034, 1.7), (.040, 3.5), (.036, 5.2), (.066, .5), (.071, 1.45), (.064, 2.5), (.074, 3.3), (.069, 4.45), (.076, 5.6), (.100, 1.0), (.103, 2.9), (.101, 4.9))]
    def cama(n, k, det):
        r, a = np.meshgrid(np.linspace(0, R, k), np.linspace(0, TAU, n + 1), indexing='ij'); x, z = r * np.sin(a), r * np.cos(a); y = alto(x, z); A_ = {}
        if det: h = rd(x, 0 * x, z, .024, 3, 3); g = rd(x, 0 * x, z, .0050, 7, 2); pt = np.maximum.reduce([np.exp(-(np.hypot(x - q[0], z - q[1]) / .027) ** 4) for q in onde]); y = y + .0070 * h + .0026 * g - .0030 * pt; A_ = dict(racha=pt, tom=np.clip(.5 + h + .6 * g, 0, 1))
        m = f.limpa(f.grade(np.stack([x, y, z], -1), uv=np.stack([x, z], -1), A={q: v.ravel().astype(F32) for q, v in A_.items()})); m.F = m.F if (m.copia().normais()[:, 1].sum() > 0) else m.F[:, ::-1]; return m
    def pau(n, lados):   # (a stick burnt to its middle)
        q = np.linspace(0, 1, n); return np.stack([.004 * np.sin(q * 5), .0045 + .0035 * q, -.056 + .112 * q], 1), np.interp(q, [0, .10, .5, 1], [.55, .80, 1.0, .96])
    CA, ea = pau(n_(240, 50), 0); cl, el = pau(4, 0); r_ = RNG(41)
    ra = lambda u, v: .0008 * rd(np.cos(v / .0085) * .008, u, np.sin(v / .0085) * .008, .010, 4, 3) - .0011 * racha(np.cos(v / .0085) * .008, u, np.sin(v / .0085) * .008, .011, 6, .10) * passo(.074, .050, u)
    al = f.varre(f.redonda(n_(54, 14), .0086), CA, escala=ea, up=(0, 1, 0), relevo=ra); q = (al.V[:, 2] + .056) / .112; al.A.update(racha=(racha(al.V[:, 0], al.V[:, 1], al.V[:, 2], .011, 6, .10) * passo(.62, .40, q)).astype(F32), queima=passo(.66, .44, q + .5 * rd(al.V[:, 0], al.V[:, 1], al.V[:, 2], .03, 3, 2)).astype(F32), tom=np.clip(.5 + rd(al.V[:, 0], al.V[:, 1], al.V[:, 2], .02, 8, 2), 0, 1).astype(F32))
    ps = {}
    for i, (x, z, a) in enumerate(onde): ps.setdefault('abc'[i % 3], []).append(T(x, alto(x, z) + (.0095, .0060, .0030)[(i > 0) + (i > 3)], z, a * 2.3 + i, r_.uniform(-.24, .24), r_.uniform(-.24, .24)))
    for nome, i in (('viva', 4), ('morta', 7)):
        b.poe(nome + '-cama', cama(n_(620, 90), n_(260, 40), True), cama(14, 4, False), id=i, gaiola=.0090, peso=.95)
        for k, m in (('a', pedaco(.046, .030, .034, 3)), ('b', pedaco(.036, .027, .030, 8)), ('c', pedaco(.052, .024, .027, 15))): b.poe(nome + '-' + k, *(q.copia() for q in m), id=i + 1, gaiola=.0058, peso=1.35)
        b.poe(nome + '-pau', al.copia(), f.vara(f.redonda(5, .0092), cl, escala=el, up=(0, 1, 0), pontas=True), id=i + 2, gaiola=.0050, peso=1.1)
        b.monta('braseira-' + nome, (nome + '-cama', I), (nome + '-a', *ps['a']), (nome + '-b', *ps['b']), (nome + '-c', *ps['c']), (nome + '-pau', T(.052, .1080, .040, .95), T(-.058, .1085, -.030, 3.75)), lod=100); b.perto['braseira-' + nome] = [((0, .11, 0), .22, 30, 24)]


# ------------------------------ the pine torch ------------------------------
def volta_(P, r, y, z, n):
    """A band round something, open within — P its section [(out, up)] from its foot to its top —: unrolled once in the picture."""
    a = np.linspace(0, TAU, n + 1); R, Y = r + P[:, 0], y + P[:, 1]; X = np.stack([np.outer(np.sin(a), R), np.broadcast_to(Y, (n + 1, len(P))), np.outer(np.cos(a), R) + z], -1); v = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; m = f.grade(X, uv=np.stack(np.meshgrid(a * r, v, indexing='ij'), -1)); N = m.copia().normais(); return m if (N * (m.V - [0, y, z])).sum() > 0 else f.Malha(m.V, m.F[:, ::-1], None, m.uv)
def facho(b):
    """Its holder of clay — a plate cut in steps on the wall, an arm, the flared cup with its knobs — and nine splinters of heart pine tied with a cord of agave, charred down from their ends."""
    zb, cz = -.070, -.008; PL = [(.034, .0200, .0380), (.050, .0365, .0560), (.0640, .0545, .1150), (.050, .1135, .1330), (.034, .1315, .1500)]; sol = lambda a_, b_: (lambda fc, u, v: (.0016 * gau(np.hypot(u, v + (a_ + b_) / 2 - .0560) - .0205, .0016) - .0010 * gau(np.hypot(u, v + (a_ + b_) / 2 - .0560) - .0245, .0010)) * (fc in 'zZ') + .0004 * rd(u, v, 0 * u, .012, 5, 2))
    arm = [(0, .0480, zb + .0100), (0, .0530, zb + .0280), (0, .0610, zb + .0460), (0, .0690, cz)]; rq = np.array([1.25, 1.02, .95, 1.05])
    P = np.array([(.0, .0626), (.0100, .0630), (.0172, .0672), (.0224, .0770), (.0252, .0900), (.0290, .1040), (.0322, .1115), (.0318, .1145), (.0294, .1152), (.0262, .1060), (.0226, .0930), (.0190, .0862), (.0, .0850)]); p = liso(P, n_(420, 80)); sv = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; ir = int(np.argmax(p[:, 1])); vr = sv[ir]; vb = float(np.interp(.1035, p[:ir, 1], sv[:ir]))
    def rel(u, v, a, y): x, z = np.sin(a) * .03, np.cos(a) * .03; fo = v < vr; e = np.hypot((((a * 14 / TAU) % 1) - .5) * TAU / 14 * .029, v - vb); bo = fo * (e < .0042); li = fo * np.maximum.reduce([passo(.0009, .0005, np.abs(y - q)) for q in (.0790, .0925, .0955)]); return .0026 * np.sqrt(np.clip(1 - (e / .0042) ** 2, 0, 1)) * fo + .0006 * rd(x, y, z, .02, 3, 2) + .00018 * rd(x, y, z, .0014, 8), dict(greca=li * 1.0, botao=bo * 1.0, dentro=(v > vr) * 1.0, fuligem=np.clip(passo(.098, .115, y) * (.45 + .55 * (v > vr)), 0, 1), tom=np.clip(.5 + 1.3 * rd(x, y, z, .025, 5, 3), 0, 1))
    b.poe('facho-placa', degraus(PL, .0140, zb + .0070, True, rel=sol), degraus(PL, .0140, zb + .0070, False, 'xXyYZ'), id=10, gaiola=.0050, peso=1.0); b.poe('facho-braco', f.varre(f.redonda(n_(80, 18), .0108), via(arm, n_(160, 30)), escala=np.interp(np.linspace(0, 3, n_(160, 30)), range(4), rq), up=(1, 0, 0), relevo=lambda u, v: .0006 * rd(u, v, 0 * u, .014, 3, 2)), f.vara(f.redonda(6, .0118), np.array(arm)[[0, 2, 3]], escala=rq[[0, 2, 3]], up=(1, 0, 0)), id=10, gaiola=.0050, peso=.90)
    b.poe('facho-copo', f.torno(p, n_(420, 80), rel).move(T(0, 0, cz)), f.torneado(P[[0, 1, 3, 5, 6, 8, 10, 12]], 12, quina=72).move(T(0, 0, cz)), id=11, gaiola=.0050, peso=1.2)
    sec = lambda n: np.stack([np.sign(np.cos(q := np.arange(n) * TAU / n + .4)) * np.abs(np.cos(q)) ** .55 * .0054, np.sign(np.sin(q)) * np.abs(np.sin(q)) ** .55 * .0031], 1); ret = np.array([(.0056, -.0033), (.0056, .0033), (-.0056, .0033), (-.0056, -.0033)]); r_ = RNG(23); LS = (.258, .243, .229)
    def eixo(k, n, L): q = np.linspace(0, 1, n); return np.stack([.0028 * np.sin(q * 3 + k * 2), q * L, .0022 * np.sin(q * 4 + k)], 1), np.interp(q, [0, .5, .94, 1], [.92, 1.0, .92, .80])
    for k, L in enumerate(LS):
        def fibra(u, v, k=k, L=L): q = u / L; return .0011 * rd(u * .10, v, 0 * u + k, .0032, 4 + k, 2) - .0009 * racha(u, v, 0 * u + k, .010, 9 + k, .12) * passo(.55, .75, q) + .0008 * rd(u, v, 0 * u + k, .018, 2, 2)
        C_, e_ = eixo(k, n_(420, 70), L); al = f.varre(sec(n_(56, 16)), C_, escala=e_, up=(0, 0, 1), relevo=fibra); q = al.V[:, 1] / L; w = q + .55 * rd(al.V[:, 0], al.V[:, 1], al.V[:, 2] + k, .022, 3 + k, 3); al.A.update(queima=passo(.62, .84, w).astype(F32), racha=(racha(al.V[:, 0], al.V[:, 1], al.V[:, 2] + k, .010, 9 + k, .12) * passo(.6, .8, q)).astype(F32), tom=np.clip(.5 + 1.1 * rd(al.V[:, 0], al.V[:, 1] * .15, al.V[:, 2] + k, .006, 7, 2), 0, 1).astype(F32)); Cl, el = eixo(k, 4, L); b.poe('lasca-%d' % k, al, f.vara(ret, Cl[[0, 2, 3]], escala=el[[0, 2, 3]], up=(0, 0, 1)), id=12, gaiola=.0042, peso=1.25)
    po, pt = {0: [], 1: [], 2: []}, []
    for i in range(9):
        a = i * TAU / 8 + .4 if i < 8 else 0.0; r0 = .0098 if i < 8 else .0; x0, z0 = math.cos(a) * r0, math.sin(a) * r0; k = (i * 2 + i // 3) % 3; L = LS[k]; ab = 1.95 + .5 * r_.random(); dx, dz = x0 * (ab - 1), z0 * (ab - 1) + .0300; M = T(x0, .0862 + .004 * r_.random(), cz + z0, 0, math.atan2(dz, math.sqrt(L * L - dx * dx - dz * dz)), -math.asin(dx / L)) @ T(r=math.pi / 2 - a + r_.uniform(-.35, .35)); po[k].append(M); C_, _ = eixo(k, 9, L); pt.append(M @ T(C_[-1, 0], L - .0060, C_[-1, 2], r_.uniform(-.3, .3)))
    def brasa_(u, v): return .0018 * rd(u, v, 0 * u, .0060, 5, 3) - .0010 * racha(u, v, 0 * u, .0055, 8, .12)
    Cp = np.stack([0 * (q := np.linspace(0, 1, n_(90, 20))), q * .0210, 0 * q], 1); al = f.varre(sec(n_(44, 14)) * .98, Cp, escala=np.stack([np.interp(q, [0, .55, .85, 1], [.92, .88, .74, .56]), np.interp(q, [0, .55, .85, 1], [.92, .70, .30, .05])], 1), up=(0, 0, 1), relevo=lambda u, v: brasa_(u, v) * passo(.0205, .0130, u)); y = al.V[:, 1]; al.A.update(racha=racha(al.V[:, 0], y, al.V[:, 2], .0055, 8, .16).astype(F32), queima=passo(.0, .012, y).astype(F32), tom=np.clip(.5 + 1.2 * rd(al.V[:, 0], y, al.V[:, 2], .006, 9, 2), 0, 1).astype(F32))
    for nome, i in (('viva', 14), ('morta', 15)): b.poe('ponta-' + nome, al.copia(), f.limpa(f.vara(ret, np.array([(0, 0, 0), (0, .0212, 0)]), escala=np.array([(.97, .97), (.58, 1e-4)]), up=(0, 0, 1))), id=i, gaiola=.0045, peso=1.7); b.monta('ocote-' + nome, ('ponta-' + nome, *pt)); b.perto['ocote-' + nome] = [((0, .35, .02), .14, 10, 24)]
    yc = .1360; zc = cz + .0300 * (yc - .0862) / .25; rc = .0146; an = lambda n, y, k=0: np.stack([np.sin(q := np.arange(n) * TAU / n) * (rc + k), yc + y + .0008 * np.sin(q * 3), zc + np.cos(q) * (rc + k)], 1); solta = [via([(.004, yc + .001, zc + rc + .002), (.009, yc - .010, zc + rc + .005), (.006, yc - .024, zc + rc + .003), (.010, yc - .036, zc + rc + .001)], n_(70, 16)), via([(-.003, yc, zc + rc + .002), (-.008, yc - .008, zc + rc + .004), (-.007, yc - .020, zc + rc + .003)], n_(60, 14))]
    b.poe('facho-corda', [corda(an(n_(260, 44), y_), .0023, .0085, 3, 18, fecha=True, up=(0, 1, 0)) for y_ in (-.0060, -.0020, .0021, .0062)] + [corda(s_, .0017, .007, 3, 12) for s_ in solta] + [f.varre(f.redonda(n_(24, 9), .0036), np.stack([.0052 * np.cos(q := np.linspace(0, TAU, n_(50, 14), endpoint=False)), yc + .0008 + .0040 * np.sin(q), zc + rc + .0026 + .0012 * np.sin(2 * q)], 1), fecha=True, up=(0, 0, 1))], volta_(np.array([(-.0004, -.0086), (.0022, -.0066), (.0024, .0068), (-.0004, .0088)]), rc, yc, zc, 10), id=13, gaiola=.0058, peso=1.35)
    b.monta('ocote', ('facho-placa', I), ('facho-braco', I), ('facho-copo', I), *[('lasca-%d' % k, *v) for k, v in po.items()], ('facho-corda', I), lod=170); b.perto['ocote'] = [((0, .12, 0), .22, 8, 30), ((0, .30, .015), .20, 8, 30)]


# ------------------------------ the paint ------------------------------
@feito
def fogo(tam=TAM or 1024):
    r = A.assado('fogo', lambda: assa((bacia, brasas, facho), tam, ('greca', 'ponto', 'botao', 'dentro', 'fuligem', 'tom', 'racha', 'queima'))); T_ = B.limpo(t.Tela(r[1], r[2])); P = T_.P; i = T_.id; K = lambda k: T_[k][..., None]; L = t.lin; M = t.mist
    n = t.ruido(P, .013, 3, 3)[..., None]; q = t.ruido(P, .0018, 5, 1)[..., None]; q0, n0 = q[..., 0], n[..., 0]; fu = np.clip(T_.fundo * .9 + (1 - T_.AO) * .5, 0, 1)[..., None]; ar = T_.aresta[..., None]; so = L('#0b0806'); cima = passo(.35, .85, T_.NO[..., 1].astype(F32))[..., None]
    # (the clay: a red slip burnished with a pebble over the orange clay, rubbed through on the knobs and the edges; the merlons in black, a point of white between two; bare within; the soot)
    ba = M(L('#a4552c'), L('#c97b48'), np.clip(K('tom') * 1.1 + (n - .5) * .4, 0, 1)) * (1 + (q - .5) * .20); en = M(L('#5a1712'), L('#86301e'), np.clip(K('tom') * 1.0 + (n - .5) * .5, 0, 1)); po = passo(.66, .84, t.ruido(P, .010, 41, 3))[..., None]; g = np.clip(po * .55 + ar * 1.0 + K('dentro'), 0, 1); c = M(en, ba, g); ru = .34 + .40 * g[..., 0] + .07 * (n0 - .5)
    falha = 1 - .7 * po; c = M(c, L('#17100d') * (.8 + .5 * n), K('greca') * falha * .96); ru = ru + .10 * T_['greca']; c = M(c, L('#dccba4') * (.85 + .3 * n), K('ponto') * falha * .95); c = c * (1 - .42 * fu); s = np.clip(K('fuligem') * (.55 + .9 * n), 0, 1); c = M(c, so, s * .94); ru = ru + (.90 - ru) * np.clip(K('fuligem')[..., 0] * 1.1, 0, 1); T_.poe((c, ru, 0.0, (q0 - .5) * F32(.00016)), i(1, 2, 3, 10, 11))
    # (the bed: ash, whiter where it lies deep; alive, it opens over a red heart; the coals: black, their cracks alight or grey; a film of ash on what looks up)
    ci = M(L('#6f6962'), L('#cbc5ba'), np.clip(K('tom') * 1.15 + (q - .5) * .5, 0, 1)); preto = M(L('#0d0a09'), L('#2b2522'), np.clip(K('tom') + (q - .5) * .5, 0, 1)); fogo_ = lambda k: M(M(L('#3c0602'), L('#e23a08'), passo(.10, .62, k)), L('#ff8a2a'), passo(.70, 1.0, k)); lu = np.clip(K('racha') * (.50 + .75 * n + .5 * (q - .5)), 0, 1)
    c = M(ci * .60, fogo_(lu), passo(.36, .86, lu) * .92); T_.poe((c, .92, 0.0, (q0 - .5) * F32(.0003)), i(4)); c = M(ci * (1 - .35 * fu), preto, passo(.60, .90, K('racha') * .55 + n * .55) * .55); T_.poe((c, .95, 0.0, (q0 - .5) * F32(.0003)), i(7))
    fi = np.clip(cima * (.35 + .9 * n) * (1 - K('racha')), 0, 1); lc = np.clip(K('racha') * (.45 + .75 * (1 - cima)) + .9 * (1 - cima) * (n - .30), 0, 1); c = M(M(preto, ci * .52, fi * .85), fogo_(lc), passo(.34, .70, lc)); T_.poe((c, .86, 0.0, (q0 - .5) * F32(.0002)), i(5)); c = M(M(preto, ci * .86, fi * .80), L('#050404'), K('racha') * .8); T_.poe((c, .88, 0.0, (q0 - .5) * F32(.0002)), i(8))
    # (the sticks and the splinters: heart pine, red with resin; the char climbs them, silver where it is dry)
    md, rm, m0, hm = t.madeira(T_, (0, 1, 0), '#a8622c', '#5a2712', .0030, .40, 5); md = md * (.82 + .4 * K('tom')); ca = M(preto, L('#4a4542'), passo(.55, .8, n) * .6); ca = M(ca, L('#050404'), K('racha') * .75); qu = K('queima'); bo_ = np.clip(qu * (1 - qu) * 4, 0, 1); lascas = M(M(md, L('#3a190b'), bo_ * .8), ca, passo(.42, .72, qu)) * (1 - .38 * fu); T_.poe((lascas, rm + (.84 - rm) * qu[..., 0], 0.0, hm), i(12))
    md, rm, m0, hm = t.madeira(T_, (0, 0, 1), '#8a5a34', '#4a2a16', .0040, .55, 8); pau_ = M(M(md, L('#2a140a'), bo_ * .8), ca, passo(.42, .72, qu)) * (1 - .38 * fu); T_.poe((pau_, rm + (.86 - rm) * qu[..., 0], 0.0, hm), i(6, 9)); lp = np.clip(K('racha') * qu + .5 * fu * qu, 0, 1); T_.poe((M(pau_, fogo_(lp), passo(.45, .8, lp)), .86, 0.0, hm), i(6))
    lt = np.clip(.25 + .75 * qu + .35 * K('racha') + .5 * (n - .5), 0, 1); T_.poe((M(preto, fogo_(lt), passo(.28, .62, lt)), .80, 0.0, 0.0), i(14)); T_.poe((M(ca, ci * .62, np.clip(qu * (n - .2) * 1.2, 0, .7)), .92, 0.0, 0.0), i(15))
    c, rc, mc, hc = t.pano(T_, '#cfb582', .92, .0011, 7, .55); T_.poe((c, rc, mc, hc), i(13))
    B.guarda_('fogo', r, T_.fim(ao=.95), A)


if __name__ == '__main__':
    a = [k for k in sys.argv[1:] if k != 'ver']; A.main(a) if a else None
    if 'ver' in sys.argv: [B.olha(k, A=A) for k in A.FEITO if k in a]
