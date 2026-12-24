# grego_festa: the feast of the men of a house by the sea — the couch of the banquet, its little table, the bronze wine bowl on its
# stand, the sideboard of the cups, the musician's dais, and the small things (cup, jug, plate, wreath), each empty: what stands on them is
# another's to lay (planos/vitrine.md §3, the group «corte»). The same bench as grego.py, and some of its shapes (the paw, the petals, the ivy leaf).
#   NOBRE_RASCUNHO=/tmp/x VENV/bin/python arte/nobre/povos/grego_festa.py friso cratera [leito movel loica] [ver] [tinta]
#   … pacote      writes js/nobre-grego-corte.js («mais»: only its list of the group's other files)
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(AQUI), AQUI]
import forma as f, tinta as t, grego as g
from atelie import Atelie
from scipy import ndimage as nd
from forma import Peca, TAU, le_img, mat, rot_x, rot_y, rot_z, v3, u, tira

A = Atelie('grego', grupo='corte', herois=('cratera',), Q=dict(leito=dict(a=54, n=44, o=56), movel=dict(a=52, n=44, o=56), cratera=dict(a=56, n=58, o=66), loica=dict(a=58, n=('webp', 66), o=62)), relevo=dict(leito=.45, movel=.45, cratera=.4, loica=.45))
feito, assado, guarda = A.feito, A.assado, A.guarda
AZUL, VERM, LA = '#1f3f6e', '#8f3a28', '#ddd0b4'
T4 = lambda x, y, z, r=0.0, rx=0.0: mat(rot_y(r) @ rot_x(rx), (x, y, z)); D4 = lambda *k: np.diag([*k, 1.0]); Q90 = math.pi / 2
E = lambda c, r, k=0.0, R=None: u(f.Ellipsoid(v3(*c), r, R), k)
P = f.passo; ANO = lambda x, w, m=.0012: P(w / 2 + m / 2, w / 2 - m / 2, np.abs(x))   # (a line w wide, its edge m)


# ------------------------------ shapes this bench adds ------------------------------
def bloco(w, h, d, r, n, rel=None, dobra=None, faces='xXyYzZ', quina=3, meio=False):
    """A soft block (a mattress, a board): the six faces of a box rounded by r, n = (nx, ny, nz) steps along each side, quina in each rounding; its uv in
    metres face by face. rel(face, a, b) metres out, or (metres, {mask}); dobra(P) bends the whole. The same call with few steps is the light one. meio: only x ≥ 0."""
    out = []; u0 = 0; D = np.array([w, h, d]) / 2
    for fc in faces:
        ax = 'xyz'.index(fc.lower()); sg = 1 if fc.isupper() else -1; no = np.zeros(3); no[ax] = sg; a, b = {0: (2, 1), 1: (0, 2), 2: (0, 1)}[ax]; ua = np.zeros(3); ua[a] = 1; ub = np.zeros(3); ub[b] = 1
        if meio and fc == 'x': continue
        if np.dot(np.cross(ua, ub), no) < 0: ua = -ua
        def eixo(L, m): q = np.linspace(-L + r, L - r, m + 1); c = np.linspace(0, 1, quina + 1)[:-1]; return np.concatenate([-L + r * c, q, (L - r * c)[::-1]])
        xs, ys = eixo(D[a], n[a]), eixo(D[b], n[b])
        if meio and a == 0: xs = xs[xs * ua[0] >= -1e-9]
        X, Y = np.meshgrid(xs, ys, indexing='ij'); cx, cy = np.clip(X, -D[a] + r, D[a] - r), np.clip(Y, -D[b] + r, D[b] - r); q = f.nrm((X - cx)[..., None] * ua + (Y - cy)[..., None] * ub + no * r); V = cx[..., None] * ua + cy[..., None] * ub + no * (D[ax] - r) + q * r; M = {}
        if rel is not None:
            e = rel(fc, X * ua[a], Y)
            if isinstance(e, tuple): e, M = e
            V = V + q * np.broadcast_to(e, X.shape)[..., None]
        uv = np.stack([X - xs[0] + u0, Y + D[b]], -1); u0 += xs[-1] - xs[0] + .01; m = f.grade(V, uv=uv, A={k: np.broadcast_to(v, X.shape).ravel() for k, v in M.items()}); out.append(m)
    m = f.junta(out)
    if dobra is not None: m.V = dobra(m.V)
    return m


def liso(m, ang=60): return f.fecha_normais(f.Malha(m.V, m.tri(), uv=m.uv), ang)


def almofada(w, d, h, n, e=5, aperta=None, rel=None, lado=1):
    """One side (lado 1 the top, −1 the under) of a fat cushion, its seam at y 0: ears at the corners, the wool drawn in creases along the seam; aperta(x, z) metres it is pressed."""
    s = np.sin(np.linspace(-1, 1, n[0] + 1) * Q90), np.sin(np.linspace(-1, 1, n[1] + 1) * Q90); X, Z = np.meshgrid(s[0], s[1], indexing='ij'); y = ((1 - np.abs(X) ** e) * (1 - np.abs(Z) ** e)).clip(0) ** .5 * h / 2
    x = X * w / 2 * (1 - .055 * (1 - Z * Z)); z = Z * d / 2 * (1 - .035 * (1 - X * X)); bo = np.minimum((1 - np.abs(X)) * w, (1 - np.abs(Z)) * d) / 2; vi = f.passo(0, .010, bo) * np.exp(-bo / (.075 * min(w, d))) * .0052; nas = np.abs(Z) > .9 * np.abs(X); y = y + vi * np.where(nas, np.sin(x * 170 + 2.6 * np.sin(z * 31 + x * 23)) * (.6 + .4 * np.sin(x * 47 + 1)), np.sin(z * 150 + 2.8 * np.sin(x * 37 + z * 19)) * (.6 + .4 * np.sin(z * 39 + 2))) + .0016 * np.sin(x * 27 + 1.5 * np.sin(z * 14)) * np.sin(z * 21 + 1) * f.passo(.01, .06, bo)
    if aperta is not None and lado > 0: y = y - aperta(x, z) * f.passo(0, .03, bo)
    M = {}
    if rel is not None: dy, M = rel(x, z); y = y + dy * f.passo(0, .01, bo)
    m = f.grade(np.stack([x, lado * y, z], -1), vira=lado > 0, uv=np.stack([x * lado, -z], -1) + [w / 2, d / 2], A={k: np.broadcast_to(v, x.shape).ravel() for k, v in M.items()}); return m


def cordel(w, d, r, n, torce=0, ):
    """The cord sewn round a cushion's seam (its line the cushion's own)."""
    a = np.linspace(0, TAU, n, endpoint=False) + TAU / n / 2; c, s = np.cos(a), np.sin(a); k = (np.abs(c) ** 14 + np.abs(s) ** 14) ** (-1 / 14); X, Z = c * k, s * k; C = np.stack([X * w / 2 * (1 - .055 * (1 - Z * Z)), 0 * a, Z * d / 2 * (1 - .035 * (1 - X * X))], 1); m = f.varre(f.redonda(4 if not torce else 14, r), C, fecha=True, up=(0, 1, 0), relevo=(lambda U, V: .28 * r * np.sin(U * torce + V / r)) if torce else None); return f.Malha(m.V, m.tri(), uv=m.uv)


def curvas(*partes, h=.0007):
    """A turned profile of smooth runs [(points, corners it keeps), …], each run beginning where the last one ends. → (dense, corners)."""
    D, C, u_ = [], [], None
    for q, n in partes:
        q = ([u_] if u_ is not None else []) + list(q); u_ = q[-1]; c = f.suave(q, 200) if len(q) > 2 else np.array(q, float); L = np.linalg.norm(np.diff(c, axis=0), axis=1).sum(); d, k = f.reparte(c, max(3, int(L / h))), f.reparte(c, n + 1); D.append(d[1:] if D else d); C.append(k[1:] if C else k)
    return np.concatenate(D), np.concatenate(C)


def onda(m, fn): m = m.copia(); m.V = fn(m.V); m.N = None; return m


# ------------------------------ the wine bowl: its frieze ------------------------------
def _cena():
    from cortejo import cavalo, gente
    return [('carro', .93, cavalo('canter', 41, 'castanho', pescoco=.10), cavalo('galope', 42, 'branco', cabeca=-.12), dict(capa='rubro', cor='marfim', couro='rubro')),
        ('cav', 1.72, cavalo('galope', 43, 'tordo', 'rubro', cabeca=.06), gente(cor='mar', cab=dict(elmo=True), lanca=.58, la=(.30, .24), pose=dict(shRp=-1.0, elR=1.25))),
        ('cav', 2.32, cavalo('canter', 44, 'baio', pescoco=.10), gente(capa='mar', vento=.55, cor='marfim', cab=dict(chapeu=True), pose=dict(neck=-.05, lean=.06))),
        ('cav', 2.94, cavalo('empina', 45, 'branco', None, pescoco=-.06, cabeca=-.22, cauda=.3), gente(cor='ocre', cab=dict(barba=.4, fita=1), pelo='preto', gira=-.30, pose=dict(shLp=-1.0, elL=.45, shRp=.35, elR=.4))),
        ('cav', 3.55, cavalo('solto', 46, 'isabel', 'mar', pescoco=-.04), gente(capa='rubro', vento=.75, cor='marfim', cab=dict(cabelo='curto', fita=1), pose=dict(lean=.22)))]
L_CENA = 4.05


@feito
def friso():
    """The riders and the car that run round the neck, half its round: heights 0..1 and what is a figure, kept as a picture."""
    from relevo import Folha
    from cortejo import cortejo
    F = Folha(L_CENA, 1.0, 420, 1, seed=61); C = cortejo(_cena(), F, A.em('corpos'), F.c.copy(), chao=.045); z = F.z - F.z[0, 0]; np.savez_compressed(A.em('friso.npz'), H=z.astype(np.float32), M=C.cheio, ouro=(F.m > .5)); from PIL import Image; Image.fromarray(np.uint8(np.clip(z / z.max(), 0, 1) * 255)).save(A.em('friso.png')); print('friso: até %.3f' % z.max(), z.shape)
def ver_friso(): d = np.load(A.em('friso.npz')); return d['H'], d['M'].astype(np.float32), d['ouro'].astype(np.float32)


def leoa(h=.0011):
    """A small lioness climbing a handle: her belly to the strap (z 0), her hind paws at y 0, her head turned out and a little up; .17 tall. → Malha."""
    T = lambda p, r, k=0.0, **q: u(f.Tubo(p, r, **q), k); Q = [E((0, .034, .0215), (.0215, .027, .0185), 0), E((0, .066, .0195), (.0155, .032, .0145), .012), E((0, .100, .0200), (.0220, .026, .0190), .012), T([(0, .108, .021), (0, .122, .028), (0, .131, .035)], [.0205, .0190, .0185], .010)]
    c = v3(0, .1400, .0400); R = rot_x(-.30); K = 1.32; L = lambda x, y, z: tuple(c + R @ (K * v3(x, y, z))); e = lambda p, r, k: u(f.Ellipsoid(v3(*L(*p)), tuple(K * np.array(r)), R), k * K); W = lambda *q: [L(*x) for x in q]; B = lambda *q: [K * x for x in q]   # (her head in its own frame, the muzzle to +z)
    Q += [e((0, .001, -.002), (.0165, .0138, .0150), .004), T(W((-.0030, -.0040, .008), (-.0034, -.0050, .0185)), B(.0082, .0066), .004), T(W((.0030, -.0040, .008), (.0034, -.0050, .0185)), B(.0082, .0066), .004), T(W((0, .0080, .006), (0, .0032, .0150), (0, .0008, .0225)), B(.0070, .0052, .0046), .003), e((0, -.0118, .0130), (.0070, .0036, .0085), .003), e((0, .0002, .0246), (.0046, .0030, .0024), .001)]
    for s in (1, -1):
        Q += [e((.0098 * s, .0088, .0075), (.0062, .0026, .0050), .003), tira(f.Sphere(v3(*L(.0098 * s, .0046, .0114)), K * .0024), .001 * K), e((.0097 * s, .0044, .0098), (.0018, .0013, .0015), .0003), e((.0128 * s, -.0035, .0050), (.0055, .0062, .0070), .004), e((.0135 * s, .0125, -.0050), (.0058, .0060, .0030), .0015), tira(f.Ellipsoid(v3(*L(.0140 * s, .0128, -.0018)), tuple(K * np.array((.0034, .0036, .0024))), R), .001)]
        Q += [E((.0175 * s, .033, .0180), (.0090, .0225, .0150), .005), T([(.0205 * s, .040, .021), (.0245 * s, .018, .0235), (.0225 * s, .004, .0125), (.0215 * s, -.001, .0065)], [.0100, .0072, .0052, .0046], .004), E((.0215 * s, .0055, .0066), (.0078, .0110, .0056), .003)]
        Q += [E((.0170 * s, .104, .0190), (.0090, .0160, .0125), .005), T([(.0185 * s, .108, .0170), (.0245 * s, .124, .0150), (.0235 * s, .143, .0090)], [.0098, .0074, .0058], .005), E((.0232 * s, .1520, .0066), (.0078, .0110, .0056), .003)]
        for k in (-1, 0, 1): Q += [tira(f.Tubo([((.0215 * s + k * .0040), .0110, .0135), ((.0215 * s + k * .0040), .0175, .006)], .0009), .001), tira(f.Tubo([((.0232 * s + k * .0040), .1580, .0130), ((.0232 * s + k * .0040), .1640, .006)], .0009), .001)]
    Q += [tira(f.Tubo(W((-.0075, -.0102, .0165), (-.0040, -.0088, .0235), (0, -.0072, .0265), (.0040, -.0088, .0235), (.0075, -.0102, .0165)), .0011), .001), tira(f.Tubo(W((0, -.0014, .0275), (0, -.0072, .0265)), .0007), .001)]
    m = f.barro(Q, h, it=2, pad=.01); V = m.V; ol = np.max([P(.0036, .0026, np.linalg.norm(V - np.array(L(.0098 * s, .0047, .0112)), axis=1)) for s in (1, -1)], 0); return m.marca(escuro=ol)


def _cratera(tam):
    p = []; I = np.eye(4); dois = f.giros(2); tres = f.giros(3); OV = f.ovos(256, 256, .8); CO = f.contas(512, 256); TR = f.tranca(1024, 512, 2.0); ON = f.ondas_v(512, 256, 2.0); PA = f.palmeta(1024, 1024, 1.0, 9, 1.5, .2); AN = f.antemio(2048, 512, 4.0, 2); FO = f.folhas_agua(512, 512, .7); HF, MF, OF = ver_friso(); arco = (-Q90, Q90)
    add = lambda n, a, l, vz=(I,), **k: p.append(Peca(n, a, l, vz, modelo='cratera', **k))
    def anel(y, a, b, H, an, n): k = (y > a) & (y < b); return le_img(H, an / TAU * n, np.clip((y - a) / (b - a), 0, 1), 1.0, 1.0) * k, k
    # the foot and its stem: a ring of tongues, a bead
    Pp, Cp = f.perfil(('p', .060, .292), ('p', .104, .292), ('r', .104, .306, .5, 3), ('p', .099, .308), ('s', .056, .344, .5, 5), ('p', .052, .350), ('r', .052, .362, .5, 3), ('p', .050, .364), h=.0010)
    def rp(U, V, an, y): V = np.broadcast_to(V, an.shape); k = (y > .3095) & (y < .3425) & (V > .045); w_ = np.clip((y - .309) / .034, 0, 1); q = np.abs(((an * 22 / TAU) % 1) - .5) * 2; l = np.sqrt(np.clip(1 - (q / .90) ** 2, 0, 1)) * k * P(0, .10, w_) * P(1, .86, w_); H, k2 = anel(y, .3505, .3615, CO, an, 22); return l * .0042 + H * .0030, dict(ouro=k2 * (H > .05), escuro=k * P(.35, .1, l))
    add('pe', f.torno(Pp, 420, rp, arco), f.torno_leve(Cp, 14, arco), dois, id=1, gaiola=.007)
    # the bowl: a calyx of tongues under, a calm belly, a running wave, short tongues on the shoulder
    B = f.reparte(f.suave([(.050, .362), (.074, .376), (.128, .418), (.176, .485), (.206, .565), (.216, .640), (.211, .700), (.193, .744), (.164, .772), (.152, .782)], 400), 340); Bl = B[[0, 21, 52, 89, 126, 159, 191, 220, 248, 272, 294, 316, 339]]
    def rb(U, V, an, y):
        r = np.interp(y, B[:, 1], B[:, 0]); q = np.abs(((an * 28 / TAU) % 1) - .5) * 2; w_ = np.clip((y - .372) / .126, 0, 1); la = np.sqrt(np.clip(1 - np.clip((w_ - .72) / .28, 0, 1) ** 2, 0, 1)) * P(0, .04, w_); s = np.sqrt(np.clip(1 - (q / np.maximum(la * .93, .03)) ** 2, 0, 1)) * (la > .04); d = .0052 * s * np.minimum(1, r / .10); esc = (y < .502) * (y > .372) * P(.3, .05, s) * P(1, .97, w_)
        H, k = anel(y, .652, .688, ON, an, 22); fi = np.maximum(f.domo(.0022 - np.abs(y - .6475), .0022), f.domo(.0022 - np.abs(y - .6925), .0022)); d = d + H * .0036 + fi * .0026; ou = np.maximum(k * P(.12, .3, H), P(.1, .4, fi)); esc = np.maximum(esc, k * P(.25, .08, H))
        v = np.clip((y - .706) / .064, 0, 1); q = np.abs(((an * 44 / TAU) % 1) - .5) * 2; la = np.sqrt(np.clip(1 - np.clip((.30 - v) / .30, 0, 1) ** 2, 0, 1)) * P(1, .95, v); s = np.sqrt(np.clip(1 - (q / np.maximum(la * .90, .03)) ** 2, 0, 1)) * (la > .04) * (y > .706); d = d + s * .0036; return d, dict(ouro=ou, escuro=np.maximum(esc, (y > .710) * (y < .770) * P(.3, .05, s)))
    add('corpo', f.torno(B, 720, rb, arco), f.torno_leve(Bl, 20, arco, quina=80), dois, id=2, gaiola=.009, peso=.95)
    # the neck: the riders run round it on a dark ground, between two threads; the lip of eggs
    N_ = f.reparte(f.suave([(.152, .782), (.1535, .800), (.156, .840), (.163, .885), (.176, .925)], 200), 260); Hy, y0 = .128, .792; Rn = .160
    def rn(U, V, an, y):
        k = (y > y0) & (y < y0 + Hy); x = (an + Q90) / math.pi * L_CENA; w_ = np.clip((y - y0) / Hy, 0, 1); H = le_img(HF, x, w_, L_CENA, 1.0) * k; M = le_img(MF, x, w_, L_CENA, 1.0) * k; O = le_img(OF, x, w_, L_CENA, 1.0) * k; fi = np.maximum(f.domo(.0020 - np.abs(y - .7885), .0020), f.domo(.0020 - np.abs(y - .9215), .0020)); return H * .112 + fi * .0028, dict(ouro=np.maximum(P(.1, .4, fi), O * .9), figura=M, escuro=k * (1 - M) * P(.5, .1, fi))
    add('colo', f.torno(N_, 1500, rn, arco), f.torno_leve(N_[[0, 56, 111, 167, 214, 259]], 22, arco, quina=80), dois, id=3, gaiola=.012, peso=2.0)
    Pl, Cl = f.perfil(('p', .176, .925), ('p', .183, .927), ('r', .183, .937, .5, 3), ('p', .186, .939), ('r', .215, .966, .22, 4), ('p', .222, .968), ('r', .222, .984, .5, 3), ('p', .204, .984), h=.0009)
    def rl(U, V, an, y): V = np.broadcast_to(V, an.shape); H, k = anel(y, .9275, .9365, CO, an, 46); H2, k2 = anel(y, .9400, .9655, OV, an, 48); k2 = k2 & (V < .075); H2 = H2 * k2; k3 = V > .068; return H * k * .0028 + (H2 - .25 * k2) * .0060, dict(ouro=np.maximum(k * (H > .05), 0 * k2) * (V < .02), escuro=k2 * P(.2, .05, H2))
    add('labio', f.torno(Pl, 900, rl, arco), f.torno_leve(Cl, 20, arco), dois, id=1, gaiola=.007, peso=1.1)
    # inside: smooth and dark, to the bottom of the bowl
    Di = np.array([(.204, .984), (.190, .955), (.166, .905), (.148, .845), (.146, .790), (.170, .755), (.196, .700), (.198, .630), (.170, .520), (.110, .440), (.001, .415)]); add('dentro', f.torno(f.reparte(Di, 220), 260, None, arco, dict(vazio=1)), f.torno_leve(Di, 12, arco, quina=100), dois, id=4, gaiola=.006, peso=.30)
    # the handles: a ribbed arch from the shoulder, a strap up to the lip and rolled over it in a scroll with a rosette for an eye
    cx, cy, R = .1830, 1.0250, .0630; e_, r_ = f.espiral(R, 1.55, .24, 260, 1); an_ = -np.linspace(0, 1.55 * TAU, 260); rr = r_; sp = np.stack([cx + rr * np.cos(-an_), cy + rr * np.sin(-an_)], 1); st = f.suave([(.2325, .808), (.2420, .850), (.2452, .900), (.2470, .960), (cx + R, cy)], 60)[:-1]; C2 = f.reparte(np.concatenate([st, sp]), 420); Cz = lambda n: np.concatenate([f.reparte(C2, n), np.zeros((n, 1))], 1); meia = .031; esp = .0052
    sec = lambda m, k: np.concatenate([np.stack([np.full(m, esp), np.linspace(-meia, meia, m)], 1)[:-1], np.stack([np.linspace(esp, -esp, k), np.full(k, meia)], 1)[:-1], np.stack([np.full(m, -esp), np.linspace(meia, -meia, m)], 1)[:-1], np.stack([np.linspace(-esp, esp, k), np.full(k, -meia)], 1)[:-1]]); ta = np.linspace(0, 1, 420); af = lambda n: np.stack([.75 + .25 * P(0, .1, np.linspace(0, 1, n)) - .35 * np.linspace(0, 1, n) ** 2, 1.0 - .10 * P(0, .5, np.linspace(0, 1, n))], 1)
    S = sec(70, 14); al = f.varre(S, Cz(420), escala=af(420), up=(0, 0, 1)); al2 = None
    # (its section: N toward up=z — the strap's breadth is along z, so the section is turned a quarter)
    S2 = np.stack([S[:, 1], -S[:, 0]], 1); esc = af(420)[:, ::-1]; al = f.varre(S2, Cz(420), escala=esc, up=(0, 0, 1)); ns = len(S2); z_ = np.tile(S2[:, 0], 420); lado = np.tile(np.abs(S2[:, 1]) > esp * .98, 420); s_ = np.repeat(np.linspace(0, np.linalg.norm(np.diff(C2, axis=0), axis=1).sum(), 420), ns); bo = np.maximum(f.domo(.0042 - np.abs(np.abs(z_) - .0265), .0042), 0) * lado; mi = lado * (np.abs(z_) < .0195) * np.abs(np.cos(z_ / .0065 * math.pi)) ** .7 * .5
    d_ = np.concatenate([bo * .0026 + mi * .0022, np.zeros(len(al.V) - 420 * ns)]); ou_ = np.concatenate([P(.1, .35, bo), np.zeros(len(al.V) - 420 * ns)]); al = al.desloca(d_).marca(ouro=ou_)
    nl = 34; tl = np.concatenate([np.linspace(0, .30, 6)[:-1], .30 + .70 * (np.linspace(0, 1, nl - 5) ** 1.0)]); Cl_ = np.concatenate([np.stack([np.interp(tl, np.linspace(0, 1, 420), C2[:, k]) for k in (0, 1)], 1), np.zeros((nl, 1))], 1); escl = np.stack([np.interp(tl, np.linspace(0, 1, 420), esc[:, k]) for k in (0, 1)], 1); Sl = np.array([(-meia, -esp - .001), (meia, -esp - .001), (meia, esp + .001), (-meia, esp + .001)]); lv = f.varre(Sl, Cl_, escala=escl, up=(0, 0, 1)); lv = f.fecha_normais(f.abre(f.Malha(lv.V, lv.tri()), 46), 50); add('fita', al, lv, dois, id=5, gaiola=.006, peso=1.2)
    M_ = mat(None, (cx, cy, 0)); RO = f.roseta(512, 512, 12, 2)
    def ol(X, Y): H = le_img(RO, X + .026, Y + .026, .052, .052, False) * (np.hypot(X, Y) < .0252); return .0005 + H * .0085, dict(ouro=P(.05, .15, H))
    a = np.linspace(0, TAU, 17)[:-1]; pl = f.placa(.052, .052, 150, 150, ol); r2_ = np.hypot(pl.V[:, 0], pl.V[:, 1]); pl.F = pl.F[(r2_[pl.F] < .0262).all(1)]; pl = f.enxuga(pl); dv = np.concatenate([[[0, 0, .0062]], np.stack([.0125 * np.sin(a), .0125 * np.cos(a), .0060 + 0 * a], 1), np.stack([.0252 * np.sin(a), .0252 * np.cos(a), .0012 + 0 * a], 1), np.stack([.0252 * np.sin(a), .0252 * np.cos(a), -.010 + 0 * a], 1)]); k = np.arange(16); j = (k + 1) % 16; Fd = np.concatenate([np.stack([0 * k, j + 1, k + 1], 1), np.stack([k + 1, j + 1, j + 17], 1), np.stack([k + 1, j + 17, k + 17], 1), np.stack([k + 17, j + 17, j + 33], 1), np.stack([k + 17, j + 33, k + 33], 1)]); ld = f.Malha(dv, Fd, uv=np.concatenate([dv[:33, :2], np.stack([.0365 * np.sin(a), .0365 * np.cos(a)], 1)]))
    ab = f.varre(np.array([(-.0252, 0), (0, 0)]), np.zeros((2, 3)) + [[0, 0, 0], [0, 0, .001]], sec_fecha=False) if False else None; aro = f.torno(f.reparte(np.array([(.0252, -.010), (.0252, .0005)]), 12), 160); aro = aro.r(rot_x(Q90)); aro.V[:, 2] *= 1
    add('olho', f.junta(pl, aro), f.fecha_normais(ld, 50), [G @ M_ @ T4(0, 0, .0215) for G in dois] + [G @ M_ @ T4(0, 0, -.0215, math.pi) for G in dois], id=5, gaiola=.006, peso=1.3)
    H = f.suave([(.1780, .722, .078), (.2150, .748, .073), (.2370, .790, .052), (.2360, .820, .022), (.2350, .826, 0), (.2360, .820, -.022), (.2370, .790, -.052), (.2150, .748, -.073), (.1780, .722, -.078)], 240); gr = lambda n: np.interp(np.linspace(0, 1, n), [0, .03, .09, .5, .91, .97, 1], [2.0, 1.75, 1.05, 1.12, 1.05, 1.75, 2.0])[:, None] * [1, 1]; hr = f.varre(f.redonda(30, .0100), H, escala=gr(240), relevo=lambda U, V: .0015 * np.abs(np.sin(V / .0100 * 3))); hl = f.varre(f.redonda(6, .0105), f.reparte(H, 15), escala=gr(15), tampas=False)
    add('arco', hr, f.fecha_normais(f.abre(f.Malha(hl.V, hl.tri()), 50), 70), dois, id=5, gaiola=.005)
    le = leoa(); add('leoa', le, f.leve_de(le, 605, .0018, peso=lambda V: np.where(V[:, 1] > .125, .62, 1)), [G @ mat(rot_y(Q90), (.2435, .832, 0), .90) for G in dois], id=6, gaiola=.004, peso=1.7)
    ca = f.suave([(0, .016, .020), (.003, .000, .0265), (.010, -.016, .0230), (.012, -.030, .0170), (.004, -.040, .0150), (-.006, -.037, .0170)], 90); ra2 = lambda n: np.interp(np.linspace(0, 1, n), [0, .3, .75, .9, 1], [1.25, 1, .95, 1.6, .3])[:, None] * [1, 1]; l = f.varre(f.redonda(5, .0044), f.reparte(ca, 9), escala=ra2(9)); add('cauda', f.varre(f.redonda(18, .0040), ca, escala=ra2(90)), f.fecha_normais(f.abre(f.Malha(l.V, l.tri()), 60), 90), [G @ mat(rot_y(Q90), (.2435, .832, 0), .90) for G in dois], id=6, gaiola=.004)
    # the stand: a ring of eggs on three lion's legs, a palmette hung between each two
    Pa, Ca = f.perfil(('p', .092, .268), ('p', .122, .264), ('p', .124, .268), ('r', .146, .290, .22, 4), ('p', .149, .291), ('r', .149, .300, .5, 3), ('p', .096, .301), h=.0010); sx = (-TAU / 12, TAU / 12)
    def ra(U, V, an, y): V = np.broadcast_to(V, an.shape); H, k = anel(y, .2690, .2895, OV, an, 36); k = k & (V > .031) & (V < .068); return (H - .25) * k * .0052, dict(ouro=((y > .2915) & (V < .085)).astype(float), escuro=k * P(.2, .05, H))
    add('aro', f.torno(Pa, 200, ra, sx), f.torno_leve(Ca, 5, sx), f.giros(6), id=1, gaiola=.006)
    # (a beast's leg, never a man's: thick down to the paw, no ankle nor knee; a spur behind, and a collar of pointed leaves where it meets the ring)
    C = f.reparte(f.suave([(0, .046, .206), (0, .080, .193), (0, .122, .184), (0, .165, .189), (0, .205, .188), (0, .238, .168), (0, .264, .136)], 120), 160); ra_ = np.interp(np.linspace(0, 1, 160), [0, .16, .34, .60, .80, 1], [.0245, .0205, .0190, .0235, .0290, .0275])
    Pr = [u(f.Movido(g.pata(), mat(None, (0, 0, .196), .88)), 0), u(f.Tubo(C[::8], ra_[::8], achata=((0, 0, 1), .95)), .016), u(f.Tubo([(0, .092, .172), (0, .078, .158), (0, .066, .153)], [.0085, .0060, .0022]), .006)]
    pl = pr = f.barro(Pr, .0016, it=2); V = pr.V; an = np.arctan2(V[:, 0], V[:, 2] - np.interp(V[:, 1], C[:, 1], C[:, 2])); fo = lambda n, y0, d: (lambda q: np.maximum(0, V[:, 1] - y0 - d * q * q))(np.abs((an * n / TAU + (.5 if d > .02 else 0)) % 1 - .5) * 2)
    a1, a2 = fo(6, .158, .034), fo(6, .194, .018); vi = lambda n, t: np.exp(-((np.abs((an * n / TAU + t) % 1 - .5) * 2) / .11) ** 2)  # (two rows of leaves, the lower one longer; each with its rib)
    pr = pr.desloca(.0042 * P(0, .0035, a1) + .0030 * P(0, .0035, a2) - .0014 * vi(6, .5) * P(.002, .008, a1) * (a2 <= 0) - .0012 * vi(6, 0) * P(.002, .008, a2)); add('perna', pr, f.leve_de(pl, 360, .0028), tres, id=6, gaiola=.008, peso=.95)
    Hp = le_img(PA, *np.meshgrid(np.linspace(0, 1, 420), np.linspace(1, 0, 420)), 1.0, 1.0, False) * .009; Dp = nd.gaussian_filter(f.distancia(nd.binary_fill_holes(g.cheia(Hp, 26)), .125), 1.6); qa, ql = [f.recorte(nd.gaussian_filter(Hp, .8), Dp - e, .125, .125, .007, quinas=38, miolo=6, passo_=.0009)[i] for i, e in ((0, 0), (1, .0026))]; Mq = mat(rot_y(math.pi / 3)) @ mat(rot_x(-.33), (0, .1520, .1790)); add('palma', qa.marca(ouro=.0), f.fecha_normais(ql, 60), [G @ Mq for G in tres], id=5, gaiola=.006)
    aro_ = lambda n: (lambda a: np.stack([.1865 * np.sin(a), 0 * a + .1500, .1865 * np.cos(a)], 1))(np.linspace(0, TAU / 3, n)); a = f.varre(f.redonda(24, .0062), aro_(260), relevo=lambda U, V: .0009 * np.sin(U * 340 + V * 480), tampas=False); l = f.varre(f.redonda(5, .0066), aro_(9), tampas=False); add('argola', a, f.fecha_normais(f.abre(f.Malha(l.V, l.tri()), 60), 100), tres, id=5, gaiola=.005, peso=.8)
    dens = f.empacota(p, tam, 4); n_ = {q.nome: len(q.leve.tri()) * len(q.vezes) for q in p}; print('  densidade %.0f pontos/m, %d tri' % (dens, sum(n_.values())), n_, flush=True); return p, f.grava(p, tam, ('ouro', 'escuro', 'figura', 'vazio'), ao_longe=.22, ao_perto=.012), dens


@feito
def cratera(tam=1024):
    p, m, dens = assado('cratera', lambda: _cratera(tam)); T = t.Tela(m, dens); ou, es, fi, va = T['ouro'], T['escuro'], T['figura'], T['vazio']
    T.poe(t.bronze(T, tom=(.60, .34, .145), rug=.30, quanto=.42)); ma = t.ruido(T.P, .016, 21, 2); T.alt += (ma - .5) * np.float32(.00035) * T.id(2)   # (the hammer's planished marks on the calm belly)
    T.poe(((np.array([.060, .034, .020], np.float32) * (1 + (t.ruido(T.P, .03, 4, 3)[..., None] - .5) * .7)), .56, 1.0, 0.0), es * .92); T.poe(((np.array([.80, .47, .20], np.float32) * (1 + (t.ruido(T.P, .02, 7, 3)[..., None] - .5) * .25)) * (1 - .55 * T.fundo[..., None]), .27, 1.0, 0.0), fi * (es < .5) * .85)
    T.suja('#160f09', .55, .14); T.gasta(.55, 1.3); T.poe(((np.array([.075, .046, .028], np.float32) * (1 + (t.ruido(T.P, .05, 9, 4)[..., None] - .5) * .8)), .62, 1.0, 0.0), va); T.poe(t.ouro(T, rug=.29, falha=.02), (ou > .5) * (va < .5)); tex = T.fim(ao=.90)
    guarda('cratera', dict(cratera=dict(t=tex)), {'cratera-suporte': dict(lods=f.lods(p), anc=dict(boca=(0, .984, 0, .36, .36)))})


# ------------------------------ the couch ------------------------------
XL, ZL, HB = 1.0550, .4050, .0800   # (the corner blocks' middles, and their side)
XM, CM = .985, -.055                # (half the mattress's length, and its middle)


def golfinho(w=.16, h=.10, px=.0003):
    """A dolphin leaping to the right, inlaid: → (1 inside, its height 0..1), w × h."""
    from skimage.draw import polygon
    nx, ny = int(w / px), int(h / px); L = lambda q: f.suave(np.array(q, float), 60)
    c = np.concatenate([L([(.030, .058), (.052, .078), (.082, .086), (.112, .076), (.130, .060), (.140, .050)]), L([(.140, .050), (.153, .042), (.150, .038), (.136, .040)])[1:], L([(.136, .040), (.118, .044), (.092, .052), (.064, .046), (.042, .030), (.034, .020)])[1:-1]])
    M = np.zeros((ny, nx)); ps = [c, L([(.088, .083), (.074, .098), (.066, .099), (.070, .088), (.064, .081)]), L([(.100, .052), (.096, .036), (.082, .026), (.084, .038), (.084, .050)]), L([(.040, .036), (.036, .014), (.022, .004), (.024, .016), (.010, .022), (.006, .032), (.022, .030), (.034, .042)])]
    for q in ps: rr, cc = polygon((h - q[:, 1]) / px, q[:, 0] / px, M.shape); M[rr, cc] = 1
    D = f.distancia(M > .5, w); X, Y = np.meshgrid((np.arange(nx) + .5) * px, h - (np.arange(ny) + .5) * px); li = f.risco(X, Y, L([(.038, .044), (.066, .060), (.096, .064), (.128, .054)]), .0010); ol = P(.0022, .0014, np.hypot(X - .1235, Y - .0585)); M = np.clip(D / .0008 + .5, 0, 1); return (M * (1 - np.maximum(li, ol))).astype(np.float32), (M * (.45 + .55 * f.domo(np.maximum(D, 0), .014))).astype(np.float32)


def afunda(V):
    """What gives in the mattress: a hollow where each of the diners lies, evening after evening, another under each cushion, and its edge
    that yields between them. (From the mattress's own middle; one half of it is the other's mirror.)"""
    x, z = np.abs(V[:, 0]), V[:, 2]; return .030 * np.exp(-((x - .54) / .185) ** 4) * np.exp(-((z - .06) / .33) ** 4) + .016 * (np.exp(-((x - .19) / .15) ** 4) + np.exp(-((x - .86) / .13) ** 4)) * np.exp(-(z / .37) ** 6) + .011 * (.5 - .5 * np.cos(x * 9.6)) * P(.24, .40, np.abs(z)) + .010 * P(.80, .985, x)


def manta(nx, nz, det, L=.50):
    """A woollen throw left over the couch's foot: it lies in the hollow of the mattress, turns over its edge and hangs before the rail by its own weight,
    in four folds; the hem lower where the cloth is free. x across it, from its middle; z, y the couch's own. Its long edges come down to what they lie on."""
    c = f.suave([(-.345, .500), (-.20, .5115), (.0, .5115), (.20, .5115), (.330, .5110), (.388, .503), (.4240, .474), (.4320, .440), (.4375, .400), (.4405, .330), (.4410, .262)], 400); X, S = np.meshgrid(np.linspace(-L / 2, L / 2, nx + 1), np.linspace(0, 1, nz + 1), indexing='ij'); q = f.reparte(c, nz + 1); Z, Y = np.broadcast_to(q[:, 0], X.shape).copy(), np.broadcast_to(q[:, 1], X.shape).copy()
    cai = np.clip((.470 - Y) / .19, 0, 1); em_cima = P(.42, .36, Z); u_ = X / L * 2; on = np.sin(X * 47 + .7 * np.sin(X * 19 + 1)) * .62 + .38 * np.sin(X * 29 + 2.1); Y = Y - em_cima * afunda(np.stack([(X - .565).ravel(), 0 * X.ravel(), Z.ravel()], 1)).reshape(X.shape); be = 1 - np.abs(u_) ** 12
    Z = Z + cai ** .8 * (on + .9) * .0075 - (1 - be) * .006 * cai; Y = Y + (on * .010 - .018 * u_ ** 2) * cai ** 2 + be * .0065 * em_cima - (1 - be) * .004 * em_cima
    if det: r = np.sin(X * 21 + 2.4 * np.sin(Z * 9 + 1) + Z * 7) * np.sin(Z * 13 + 1.7 * np.sin(X * 11)); Y = Y + .0042 * r * be * em_cima * P(0, .05, .36 - Z); Z = Z + .0016 * np.sin(X * 130 + 3 * np.sin(Y * 40)) * cai
    return f.grade(np.stack([X, Y, Z], -1), uv=np.stack([X + L / 2, -np.broadcast_to(np.linspace(0, .98, nz + 1), X.shape)], -1), A=dict(couro=0 * X.ravel(), cord=0 * X.ravel()) if det else None)


def _leito(tam):
    p = []; add = lambda n, a, l, vz, **k: p.append(Peca(n, a, l, vz, modelo='leito', **k)); CO = f.contas(512, 256); FO = f.folhas_agua(512, 512, .7); AN = f.antemio(2048, 512, 4.0, 2); PA = f.palmeta(1024, 1024, 1.0, 9, 1.5, .18); RO = f.roseta(512, 512, 12, 2); GM, GH = golfinho()
    # the leg, turned: a small foot, a bell, a disc, a long bell under the block
    Pp, C = f.perfil(('p', .020, 0), ('r', .021, .026, .45, 3), ('p', .017, .028), ('p', .032, .031), ('r', .032, .043, .5, 3), ('p', .018, .046), ('c', .043, .128, .12, 4), ('p', .043, .131), ('r', .043, .145, .5, 3), ('p', .022, .148), ('p', .020, .176), ('p', .035, .180), ('r', .035, .192, .5, 3), ('p', .020, .195), ('c', .046, .294, .15, 4), ('p', .046, .300), ('p', .036, .306), h=.0009)
    def rp(U, V, an, y):
        d = np.zeros_like(U); ou = np.zeros_like(U); mf = np.zeros_like(U)
        for a, b, n in ((.031, .043, 12), (.131, .145, 16), (.180, .192, 13)): k = (y > a) & (y < b); H = le_img(CO, an / TAU * n, np.clip((y - a) / (b - a), 0, 1), 1.0, 1.0) * k; ou = np.maximum(ou, k); d = d + (H - .5 * k) * .0032
        for a, b in ((.056, .127), (.204, .293)): k = (y > a) & (y < b); H = le_img(FO, an / TAU * 9, 1 - np.clip((y - a) / (b - a), 0, 1), 1.0, 1.0) * k; d = d + H * .0032; mf = np.maximum(mf, k * P(.10, .25, H))
        k = (y > .149) & (y < .175); d = d + k * .0012 * np.abs(np.sin(an * 8)); return d, dict(ouro=ou, marfim=mf)
    add('perna', f.torno(Pp, 420, rp), f.torno_leve(C, 12), [T4(x, 0, z) for x in (XL, -XL) for z in (ZL - .003, -ZL + .003)], id=1, gaiola=.007)
    # the block over each leg, a rosette on its outer faces
    def rq(fc, a, b):
        z = np.zeros_like(a)
        if fc not in 'ZX': return z, dict(ouro=z, marfim=z, azul=z)
        H = le_img(RO, a + .026, b + .026, .052, .052, False) * (np.maximum(np.abs(a), np.abs(b)) < .026); q = np.maximum(np.abs(a), np.abs(b)); fr = f.domo(.0022 - np.abs(q - .0325), .0022); return H * .0062 + fr * .0024, dict(ouro=np.maximum(P(.05, .15, H), P(.1, .35, fr)), marfim=z, azul=(q < .030) * P(.12, .04, H))
    add('bloco', f.caixa_alta(HB, .110, HB, .003, .0011, rq), f.caixa(HB, .110, HB, .003, faces='XZYx'), [T4(x, .357, z) @ D4(1 if x > 0 else -1, 1, 1 if z > 0 else -1) for x in (XL, -XL) for z in (ZL, -ZL)], id=1, gaiola=.007)
    # the long rail, half of it: a dolphin leaping to a rosette in the middle, then palmettes and lotuses of ivory on the sea's blue
    Lr = XL - HB / 2; h = .092
    def rt(x, y, L):
        z = np.zeros_like(x); m = .031; k = (np.abs(y) < m) & (x < L - .012); r = np.hypot(x, y); ro = le_img(RO, x + .030, y + .030, .060, .060, False) * (r < .0295); a0, a1 = .186, L - .020; n = max(1, round((a1 - a0) / .245)); an = le_img(AN, (x - a0) / (a1 - a0) * n, np.clip((y + .029) / .058, 0, 1), 1.0, 1.0) * k * (x > a0) * (x < a1); go, gh = [le_img(q, .160 - x, y + .0295, .100, .0600, False) * (np.abs(x - .110) < .0495) * (np.abs(y) < .0295) for q in (GM, GH)]
        fi = f.domo(.0026 - np.abs(np.abs(y) - .0375), .0026) + f.domo(.0018 - np.abs(x - .177), .0018) * k; return k * -.0010 + an * .0042 + gh * .0052 + ro * .0070 + fi * .0026, dict(marfim=np.maximum(P(.08, .2, an), go), ouro=np.maximum(P(.05, .15, ro), P(.1, .35, fi)), azul=k * (1 - P(.04, .12, np.maximum(an, np.maximum(go, ro)))))
    tr = lambda n: f.junta(f.placa(Lr, h, n[0], n[1], lambda X, Y: rt(X + Lr / 2, Y, Lr) if n[0] > 9 else 0 * X).t(Lr / 2, 0, .0165), f.placa(Lr, .036, 8 if n[0] > 9 else 2, 6 if n[0] > 9 else 2).r(rot_x(-Q90)).t(Lr / 2, h / 2, -.0015), f.placa(Lr, .036, 8 if n[0] > 9 else 2, 6 if n[0] > 9 else 2).r(rot_x(Q90)).t(Lr / 2, -h / 2, -.0015))
    a, l = tr((1100, 104)), tr((2, 2)); l.uv = l.uv + np.repeat([[0, 0], [0, .11], [0, .16]], 4, 0); l = liso(l, 40); add('trilho', a, l, [D4(sx, 1, sz) @ T4(0, .357, ZL + .006) for sx in (1, -1) for sz in (1, -1)], id=3, gaiola=.009, peso=1.25)
    # the short rail: palmettes between two threads
    Le = 2 * ZL - HB
    def re(X, Y): m = .031; k = (np.abs(Y) < m) & (np.abs(X) < Le / 2 - .02); an = le_img(AN, X / (Le - .04) * 3 + .125, np.clip((Y + .029) / .058, 0, 1), 1.0, 1.0) * k; fi = f.domo(.0026 - np.abs(np.abs(Y) - .0375), .0026); return an * .0042 + fi * .0026 - k * .001, dict(marfim=P(.08, .2, an), ouro=P(.1, .35, fi), azul=k * (1 - P(.04, .12, an)))
    a, l = [f.placa(Le, h, *n, *q) for n, q in (((760, 100), (re,)), ((2, 2), ()))]; add('travessa', a, l, [T4(s * (XL + .024), .357, 0, s * Q90) for s in (1, -1)], id=8, gaiola=.009, peso=1.1)
    # the head: two cut volutes and the board that rolls between them; low scrolls at the feet
    w, hh = .150, .246; px = .0004; X, Y = np.meshgrid((np.arange(int(w / px)) + .5) * px - w / 2, hh - (np.arange(int(hh / px)) + .5) * px); c = (.018, .184); Rv = .054; e_, r_ = f.espiral(Rv - .006, 1.9, .20, 260, 1); e_ = e_ * [-1, 1]
    bo = f.suave([(.028, .0), (.010, .035), (-.016, .085), (-.030, .140), (-.020, .200), (.018, c[1] + Rv - .024)], 160); lb = np.interp(np.linspace(0, 1, 160), [0, .2, .6, 1], [.046, .036, .027, .024]); from scipy import spatial; d, i = spatial.cKDTree(bo).query(np.stack([X.ravel(), Y.ravel()], 1)); D = np.maximum((lb[i] - d).reshape(X.shape), Rv - np.hypot(X - c[0], Y - c[1])); D = np.minimum(D, Y)
    H = f.risco(X, Y, e_ + c, np.linspace(.0062, .0034, 260)) * .8; H = np.maximum(H, f.domo(f.ell(X, Y, *c, .011, .011), .010)); bor = f.domo(.0032 - np.abs(D - .0052), .0032) * (np.hypot(X - c[0], Y - c[1]) > Rv - .002); H = np.maximum(H, bor * .8); pq = le_img(PA, X + .050, Y - .006, .092, .100, False) * (np.abs(X + .004) < .046) * (D > .009) * (Y < .112); mfm = P(.08, .2, pq); oum = np.maximum(P(.1, .3, H), 0); al, lv = f.recorte(np.maximum(H * .0046, pq * .0034).astype(np.float32), D.astype(np.float32), w, hh, .030, quinas=64, miolo=9, passo_=.0008, mascaras=dict(ouro=oum.astype(np.float32), marfim=(mfm * (oum < .5)).astype(np.float32), azul=((D > .009) * (Y < .118) * (np.hypot(X - c[0], Y - c[1]) > Rv) * (mfm < .3) * (oum < .3)).astype(np.float32)))
    add('voluta', al, f.fecha_normais(lv, 55), [T4(1.030, .404, z) for z in (ZL - .006, -ZL + .006)], id=1, gaiola=.007, peso=1.15)
    ta = np.linspace(0, TAU * .60, 40) + .15 * TAU; rolo = np.stack([c[0] - (Rv - .010) * np.sin(ta - .60 * TAU + .35), c[1] + (Rv - .010) * np.cos(ta - .60 * TAU + .35)], 1); den = f.suave([(-.010, 0), (-.030, .040), (-.052, .090), (-.054, .140), (-.040, .190), (-.014, .218), (.018, .2285), (.050, .214), (.0625, .184), (.052, .152), (.024, .140), (.006, .120), (.012, .070), (.040, .020), (.050, 0)], 300)
    Zt = 2 * (ZL - .020); ct = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(den, axis=0), axis=1))]); 
    def tab(n, m, det):
        q = f.reparte(den, n); z = np.linspace(-Zt / 2, Zt / 2, m); S, Z = np.meshgrid(np.linspace(0, ct[-1], n), z, indexing='ij'); tt = f.nrm(np.gradient(q, axis=0)); nn = np.stack([-tt[:, 1], tt[:, 0]], 1); d_ = 0 * S; M = {}
        if det: k = (S > .300) & (S < .470); an = le_img(AN, Z / (Zt - .03) * 3 + .125, np.clip((S - .335) / .085, 0, 1), 1.0, 1.0) * (S > .335) * (S < .420) * (np.abs(Z) < Zt / 2 - .015); fi = sum(f.domo(.0024 - np.abs(S - s0), .0024) for s0 in (.120, .150, .322, .432)); d_ = an * .0036 + fi * .0026; M = dict(marfim=P(.08, .2, an), ouro=P(.1, .35, fi), azul=(S > .325) * (S < .429) * (1 - P(.04, .12, an)))
        return f.grade(np.stack([q[:, 0][:, None] + nn[:, 0][:, None] * d_, q[:, 1][:, None] + nn[:, 1][:, None] * d_, Z], -1), uv=np.stack([S, Z + Zt / 2], -1), A={k: np.broadcast_to(v, S.shape).ravel() for k, v in M.items()}, vira=True)
    a, l = tab(420, 620, 1), liso(tab(21, 2, 0), 70)
    if (a.normais()[:, 0] * np.repeat(np.sign(f.reparte(den, 420)[:, 0] - .0), 620)).sum() < 0: a.F = a.F[:, ::-1]; l = liso(f.Malha(l.V, l.F[:, ::-1], uv=l.uv), 70)
    add('tabua', a, l, [T4(1.030, .404, 0)], id=8, gaiola=.009, peso=.9)
    # the foot's end: a low cresting rail, turned
    Pf, Cf = f.perfil(('p', .001, 0), ('p', .014, 0), ('r', .014, .020, .5, 3), ('p', .010, .022), ('p', .013, .20), ('p', .016, Le / 2), h=.0012); rf = lambda U, V, an, y: (.0012 * np.abs(np.sin(an * 6)) * (y > .03), dict(ouro=(y < .021).astype(float))); add('barra', f.torno(Pf, 160, rf), f.torno_leve(Cf, 6), [T4(-XL - .003, .427, s * -Le / 2 * .98, 0, s * Q90) for s in (1, -1)], id=8, gaiola=.006, peso=.8)
    # under the mattress: straps of leather, woven
    def tira_(X, Y): n = 11; a, b = X * n, Y * n; ca, cb = np.abs((a % 1) - .5), np.abs((b % 1) - .5); s = ((np.floor(a) + np.floor(b)) % 2) * 2 - 1; return .004 * np.where(s > 0, P(.46, .36, ca), P(.46, .36, cb)) - .006 * ((ca > .44) & (cb > .44)), dict(couro=1)
    a, l = [f.placa(1.0, .78, *n, *q).r(rot_x(Q90)) for n, q in (((300, 240), (tira_,)), ((2, 2), ()))]; add('correias', a, l, [T4(s * .5, .345, 0) for s in (1, -1)], id=9, gaiola=.010, peso=.26)
    # the mattress, half of it: striped wool, a cord at its seams, pressed where they lie
    def rc(fc, a, b):
        if fc in 'Yy': return .0016 * np.sin(a * 60 + 2.2 * np.sin(b * 13)) * np.sin(b * 23 + 1.3 * np.sin(a * 9)), dict(cord=0 * a)
        L = ZL * 2 if fc in 'Xx' else 9; co = f.domo(.0052 - np.abs(np.abs(b) - .044), .0052); s = a * 150 + 2.0 * np.sin(a * 23); return co * .0070 + .0030 * np.abs(np.sin(s)) * np.exp(-np.abs(np.abs(b) - .040) / .016) * (co < .05) + .010 * np.cos(np.clip(b / .060, -1, 1) * Q90), dict(cord=P(.08, .3, co))
    def dob(V): V = V.copy(); k = P(-.03, .05, V[:, 1]); V[:, 1] -= k * afunda(V); V[:, 1] += .004 * k * np.sin(V[:, 0] * 8.5) * np.sin(V[:, 2] * 6 + 1); V[:, 2] += np.sign(V[:, 2]) * P(.36, .40, np.abs(V[:, 2])) * (.35 * afunda(V) * k + .0035 * np.sin(np.abs(V[:, 0]) * 14 + 1)); return V
    Hc, Dc = .122, .800; a = bloco(2 * XM, Hc, Dc, .036, (1100, 60, 420), rc, dob, faces='XxYZz', quina=12, meio=True); l = liso(bloco(2 * XM, Hc, Dc, .036, (12, 1, 4), None, dob, faces='XxYZz', quina=2, meio=True), 80);
    a_, l_ = manta(420, 700, 1), liso(manta(10, 13, 0), 80); sg = np.sign(a_.normais()[:, 1].sum())
    if sg < 0: a_.F = a_.F[:, ::-1]; l_ = liso(f.Malha(l_.V, l_.tri()[:, ::-1], uv=l_.uv), 80)
    add('manta', a_, l_, [T4(-.620, 0, 0)], id=14, gaiola=.016, peso=.80); add('colchao', a, l, [T4(CM, .4500, 0), T4(CM, .4500, 0) @ D4(-1, 1, 1)], id=7, gaiola=.022, peso=.80)
    # the cushions: under each left elbow; two makes, a hollow where the arm goes
    W_, D_, H_ = .32, .70, .172; K1, K2 = T4(.812, .560, 0) @ mat(rot_z(.13)), T4(.135, .551, -.012, -.05); ap = lambda x, z: .034 * np.exp(-((x + .03) / .085) ** 2 - ((z - .10) / .16) ** 2)
    for nome, i in (('almofada-a', 10), ('almofada-b', 11)): a = almofada(W_, D_, H_, (260, 520), aperta=ap); l = liso(almofada(W_, D_, H_, (8, 12), aperta=ap), 80); add(nome, a, l, [K1] if i == 10 else [K2], id=i, gaiola=.016, peso=.95)
    a = almofada(W_, D_, H_, (200, 360), lado=-1); l = liso(almofada(W_, D_, H_, (6, 8), lado=-1), 80); on = [K1, K2]; add('forro', a, l, on, id=12, gaiola=.016, peso=.42); add('cordel', cordel(W_, D_, .0052, 700, 420).marca(cord=1), liso(cordel(W_, D_, .0058, 20), 100), on, id=13, gaiola=.006, peso=.7)
    p[:] = [q for q in p if q is not None]; dens = f.empacota(p, tam, 4); n_ = {q.nome: len(q.leve.tri()) * len(q.vezes) for q in p}; print('  densidade %.0f pontos/m, %d tri' % (dens, sum(n_.values())), n_, flush=True); return p, f.grava(p, tam, ('ouro', 'marfim', 'azul', 'couro', 'cord'), ao_longe=.30, ao_perto=.015), dens


ROUPA = ('manta', 'colchao', 'almofada-a', 'almofada-b', 'forro', 'cordel')   # (what is laid on the couch, a model of its own: of wool, of hide or of reed, as its people has — js/sala-grego-corte.js)


def lista(T, x, faixas, base):
    """Stripes woven across x: faixas [(from, to, colour)] (mirrored: x is a distance)."""
    c = np.broadcast_to(t.lin(base), (*x.shape, 3)).copy(); m = 1.2 / T.dens
    for a, b, cor in faixas: k = P(a - m, a + m, x) * P(b + m, b - m, x); c = t.mist(c, t.lin(cor), k.astype(np.float32))
    return c


def tecido(T, cor, mask, s=0, fio=.0024):
    """Woven wool: threads one over the other seen near, the colour of each a little its own, dark in the folds."""
    P_ = T.P; N = np.abs(T.NO); a = np.where(N[..., 0] > .7, P_[..., 2], P_[..., 0]); b = np.where(N[..., 1] > .6, P_[..., 2], P_[..., 1]); tr = np.sin(a / fio * math.pi) * np.sin(b / (fio * 1.0) * math.pi) + .5 * np.sin((a + b) / fio * math.pi); q = t.ruido(P_, .004, s, 2); n = t.ruido(P_, .09, s + 1, 3); c = cor * (1 + (q[..., None] - .5) * .34) * (1 + (n[..., None] - .5) * .24) * (1 + .07 * tr[..., None]) * (1 - .55 * T.fundo[..., None]); return T.poe((c, .90 + (q - .5) * .06, 0.0, (tr * .00022 + (q - .5) * .0004).astype(np.float32)), mask)


def bordado(T, x, z, w, d, ground, a, b):
    """A cushion's needlework on its face (x across, z along, metres from its middle): bands of waves and wolf's teeth at the two ends, sown rosettes between. → (colour, height)."""
    ON, RO = f.ondas_v(512, 256, 2.0), f.roseta(256, 256, 8, 1); c = np.broadcast_to(t.lin(ground), (*x.shape, 3)).copy(); h = np.zeros(x.shape, np.float32); az = np.abs(z)
    def poe(m, cor, alto=.0009):
        nonlocal c, h; m = np.clip(m, 0, 1).astype(np.float32); c = t.mist(c, t.lin(cor), m); h = np.maximum(h, m * np.float32(alto))
    ln = lambda q, w_: P(w_ / 2 + .0012, w_ / 2 - .0006, np.abs(az - q))
    poe(P(.176, .178, az) * P(.306, .304, az), b, 0); poe(P(.2, .5, le_img(ON, x * np.sign(z) + .5, np.clip((az - .190) / .040, 0, 1), .078, 1.0) * (az > .190) * (az < .230)), a); den = np.abs((x / .0267 + .5) % 1 - .5) * 2; poe((az > .250) * (az < .290) * P(-.06, .06, (az - .250) / .040 - den), a)
    for q, w_ in ((.176, .005), (.238, .004), (.306, .005)): poe(ln(q, w_), '#c99a45')
    k = az < .165; gx, gz = .092, .092; i = np.floor(z / gz + .5); xx = x + .046 * (i % 2); rx, rz = (xx / gx + .5) % 1 - .5, z / gz - i; poe(k * P(.10, .30, le_img(RO, rx + .30, rz + .30, .60, .60, False)) * (np.maximum(np.abs(rx), np.abs(rz)) < .30), a); poe(k * P(.055, .035, np.hypot(rx, rz)), '#c99a45'); return c, h


@feito
def leito(tam=1024):
    p, m, dens = assado('leito', lambda: _leito(tam)); T = t.Tela(m, dens); x, y, z = [T.P[..., k] for k in range(3)]
    for k, e in ((None, (0, 1, 0)), (3, (1, 0, 0)), (8, (0, 0, 1))): T.poe(t.madeira(T, e, '#6a3a1c', '#241109', rug=.33), 1.0 if k is None else T.id(k))
    ou, mf, az = T['ouro'], T['marfim'], T['azul']; T.poe(t.marfim(T), mf); T.poe(t.tinta_terra(T, '#1a3e6c', .42, .08, '#0c1a30', brilho=.05), T.sob(az, ou, mf) * (mf < .5)); T.poe(t.pano(T, '#6b4528', rug=.62, fio=.004), T.id(9))
    # the wool: an ivory ground, broad bands of red, narrow ones of blue and ochre, the same from the middle to both ends
    q = np.abs(x); fa = []
    for c0 in (.235, .705): fa += [(c0 - .072, c0 + .072, '#8f3a28'), (c0 - .054, c0 - .048, '#d9c08c'), (c0 + .048, c0 + .054, '#d9c08c'), (c0 - .104, c0 - .088, '#23406b'), (c0 + .088, c0 + .104, '#23406b')]
    fa += [(-1, .016, '#a07b42'), (.454, .486, '#a07b42'), (.896, .912, '#23406b')]; cor = lista(T, q, fa, '#cdbd98'); k = T.id(7); tecido(T, cor, k, 31)
    cd = T['cord']; tecido(T, np.broadcast_to(t.lin('#264a78'), cor.shape), k * cd, 33, .0016); tecido(T, np.broadcast_to(t.lin('#c08f3e'), cor.shape), T.id(13), 34, .0016)
    for i, (gr, a_, b_) in ((10, ('#1f4474', '#e2d3b0', '#17335a')), (11, ('#96341f', '#e6d6b2', '#7a2616'))): c, h = bordado(T, x, z, .32, .70, gr, a_, b_); k = T.id(i); tecido(T, c, k, 36 + i); T.alt += h * k
    tecido(T, np.broadcast_to(t.lin('#7e2a19'), cor.shape), T.id(12), 40)
    # (the throw: saffron, a running border of blue at its long edges, three lines at the hem)
    c = lista(T, np.abs(x), [(.196, .204, '#23406b'), (.212, .240, '#23406b')], '#b27a2f'); fm = T.id(14); den = np.abs((z + y) / .030 % 1 - .5) * 2; c = t.mist(c, t.lin('#e2d3b0'), (P(.0275, .0255, np.abs(np.abs(x) - .226) + .0135 * den + .014) * (np.abs(x) > .20)).astype(np.float32))
    for a_, b_, cr in ((.276, .284, '#23406b'), (.292, .300, '#7a2616'), (.308, .316, '#23406b')): c = t.mist(c, t.lin(cr), (P(a_ - .001, a_ + .001, y) * P(b_ + .001, b_ - .001, y)).astype(np.float32))
    tecido(T, c, fm, 47, .0022); pn = T.id(7, 10, 11, 12, 13, 14); T.suja('#2a1a0e', .55, .10, np.where(ou > .5, .25, 1) * (1 - .55 * pn)); T.gasta(.32, 1.2, mask=1 - .6 * pn); T.poe(t.ouro(T, rug=.28, falha=.03), ou * (1 - pn)); tex = T.fim(ao=.92)
    guarda('leito', dict(leito=dict(t=tex)), {'leito-banquete': dict(lods=f.lods([q for q in p if q.nome not in ROUPA]), anc=dict(colchao=(CM, .50, 0, 1.97, .80), cotovelo1=(.78, .62, .05), cotovelo2=(.105, .61, .05))), 'leito-roupa': dict(lods=f.lods([q for q in p if q.nome in ROUPA]))})


# ------------------------------ the little table, the sideboard, the dais ------------------------------
def tampo(w, d, h, topo):
    """A board of wood w × d × h with a raised rim: → its top (metres up, {mask}) laid by topo(X, Y), the rim moulded; high and light, its under face too."""
    def rel(fc, a, b):
        z = np.zeros_like(a)
        if fc == 'Y': return topo(a, b)
        if fc == 'y': return z, dict(ouro=z, marfim=z, azul=z)
        return .0012 * f.domo(h * .30 - np.abs(b), h * .30) / 1.0 * 1.0, dict(ouro=z, marfim=z, azul=z)
    return rel


def _rim(X, Y, w, d, lar=.016, alto=.007):
    q = np.minimum(w / 2 - np.abs(X), d / 2 - np.abs(Y)); return q, alto * np.clip(np.minimum(q / .004, (lar - q) / .005), 0, 1) ** .6


def _movel(tam):
    p = []; I = np.eye(4); CO, FO, AN, PA, RO, ON, ME = f.contas(512, 256), f.folhas_agua(512, 512, .7), f.antemio(2048, 512, 4.0, 2), f.palmeta(1024, 1024, 1.0, 9, 1.5, .18), f.roseta(512, 512, 12, 2), f.ondas_v(512, 256, 2.0), g.chave(); GM, GH = golfinho()
    add = lambda n, a, l, vz=(I,), mo='mesa', **k: p.append(Peca(n, a, l, vz, modelo=mo, **k)); face = lambda w, h, n, q=None: (f.placa(w, h, *n, *((q,) if q else ())), f.placa(w, h, 2, 2)); fio = lambda y, a: f.domo(a - np.abs(y), a)
    # ==== the little table: its top, an ivory line and a wreath of leaves inside a raised rim
    w, d, h = .800, .450, .026
    def tp(X, Y):
        q, r = _rim(X, Y, w, d); l1 = fio(q - .030, .0016); l2 = fio(q - .078, .0016); al = np.abs(X) / (w / 2 - .054) > np.abs(Y) / (d / 2 - .054); s = np.where(al, Y, X); T_ = np.where(al, d - .108, w - .108); n = np.where(al, 5, 10); pas = T_ / n; u_ = (s + T_ / 2) / pas; fx = (u_ % 1) - .5; v = (q - .054) / .018; fol = 1 - np.abs(v) / np.maximum(.80 * (1 - (np.abs(fx + .02) / .45) ** 1.7), 1e-3) * (np.abs(fx + .02) < .45) - 9 * (np.abs(fx + .02) >= .45); m = P(.02, .14, fol) * (1 - P(.11, .05, np.abs(v)) * .9); m = np.maximum(m, P(.13, .07, np.abs(v)) * (np.abs(fx + .02) >= .44)); k = (q > .032) & (q < .076); c = np.hypot(X, Y); ro, rh = g.petalas(X, Y, .062, 12, .016, 0, .80); an = np.maximum(fio(c - .074, .0016), 0); oc = P(.012, .010, c)
        return r + .0006 * (m * k + ro) + .0010 * oc, dict(ouro=np.maximum.reduce([P(.1, .4, l1), P(.1, .4, l2), oc]), marfim=np.maximum(m * k, np.maximum(ro, P(.1, .4, an))), azul=(c < .072) * (1 - ro) * (1 - oc))
    a = bloco(w, h, d, .004, (760, 18, 430), tampo(w, d, h, tp), faces='XxYyZz', quina=4); l0 = bloco(w - .034, h, d - .034, .0001, (1, 1, 1)); 
    B = [np.array([[sx * (w / 2 - r) for sx in (-1, 1, 1, -1)], [y] * 4, [sz * (d / 2 - r) for sz in (1, 1, -1, -1)]]).T for r, y in ((.0, h / 2 + .005), (.0, -h / 2), (.013, h / 2 + .0068), (.018, h / 2))]
    def aneis(B, w, d, h):
        V, F, U = [], [], []; k = 0
        for i in range(4):   # (four sides: the edge, the rim's crown, its inner slope)
            j = (i + 1) % 4; L_ = np.linalg.norm(B[0][j] - B[0][i])
            for a_, b_, v0, v1 in ((1, 0, 0, h + .005), (0, 2, h + .006, h + .020), (2, 3, h + .021, h + .029)): V += [B[a_][i], B[a_][j], B[b_][j], B[b_][i]]; U += [(0, v0), (L_, v0), (L_, v1), (0, v1)]; F += [(k, k + 1, k + 2), (k, k + 2, k + 3)]; k += 4
        V += [*B[3], *B[1][::-1]]; U += [(q[0] + w / 2, -q[2] + d / 2) for q in B[3]] + [(q[0] + w / 2, q[2] + d / 2) for q in B[1][::-1]]; F += [(k, k + 1, k + 2), (k, k + 2, k + 3), (k + 4, k + 5, k + 6), (k + 4, k + 6, k + 7)]; return liso(f.Malha(np.array(V), np.array(F), uv=np.array(U)), 30)
    add('tampo', a, aneis(B, w, d, h), [T4(0, .430, 0)], id=1, gaiola=.010, peso=.95)
    # its leg: a lion's, drawn in one bow from the paw to a scroll under the top
    C = f.reparte(f.suave([(0, .040, .012), (0, .085, -.004), (0, .150, -.012), (0, .220, .004), (0, .290, .034), (0, .350, .046), (0, .396, .030), (0, .418, .006)], 120), 160); ra_ = np.interp(np.linspace(0, 1, 160), [0, .22, .55, .82, 1], [.0135, .0118, .0165, .0245, .0230]); Pr = [f.Movido(g.pata(), mat(None, (0, 0, .004), .56)), u(f.Tubo(C[::8], ra_[::8], achata=((0, 0, 1), .92)), .010), E((0, .098, -.0215), (.0065, .013, .0070), .005), u(f.Tubo([(-.0215, .385, .046), (.0215, .385, .046)], .0155), .006)]
    pe = f.barro(Pr, .0013, it=2); V = pe.V; q = np.abs(((np.arctan2(V[:, 0], V[:, 2] - .02) * 6 / TAU) % 1) - .5) * 2; k = P(.292, .312, V[:, 1] + .012 * q * q) * P(.372, .360, V[:, 1]); pe = pe.desloca(.0028 * k * np.sqrt(np.clip(1 - q ** 2 * .8, 0, 1))); r = np.hypot(V[:, 1] - .385, V[:, 2] - .046); ol = (np.abs(V[:, 0]) > .019) * P(.0075, .0062, r); u_ = V[:, 1] + .012 * q * q; pe.marca(ouro=np.maximum(np.maximum(P(.292, .298, u_) * P(.312, .306, u_), P(.357, .361, V[:, 1]) * P(.372, .368, V[:, 1])), ol))
    pes = [mat(rot_y(a_), (x, 0, z)) for a_, x, z in ((.62, .325, .152), (math.pi - .62, .325, -.152), (-Q90, -.310, 0))]; add('pe', pe, f.leve_de(pe, 520, .0028), pes, id=2, gaiola=.008, peso=1.2)
    def rb(X, Y): k = np.abs(Y) < .011; H = le_img(ON, X / .032, (Y + .0095) / .019, 1.0, 1.0) * (np.abs(Y) < .0095); return H * .0016 + fio(np.abs(Y) - .0145, .0018) * .0016, dict(marfim=P(.15, .35, H), azul=k * (1 - P(.10, .25, H)), ouro=P(.1, .4, fio(np.abs(Y) - .0145, .0018)))
    def ripa(L, n, rel): a = f.junta(f.placa(L, .036, n, 40, rel).t(0, 0, .009), f.placa(L, .036, n // 3, 40, rel).r(rot_y(math.pi)).t(0, 0, -.009), f.placa(L, .018, 40, 6).r(rot_x(Q90)).t(0, -.018, 0)); b = f.caixa(L, .036, .018, 0, faces='ZzY'); b = liso(f.junta(f.placa(L, .036, 2, 2).t(0, 0, .009), f.placa(L, .036, 2, 2).r(rot_y(math.pi)).t(0, 0, -.009), f.placa(L, .018, 2, 2).r(rot_x(Q90)).t(0, -.018, 0)), 40); return a, b
    a, b = ripa(.640, 640, rb); add('saia', a, b, [T4(.005, .399, s * .165, 0 if s > 0 else math.pi) for s in (1, -1)], id=3, gaiola=.008); a, b = ripa(.312, 320, rb); add('saia2', a, b, [T4(.325 + .0, .399, 0, Q90), T4(-.318, .399, 0, -Q90)], id=4, gaiola=.008)
    Pt, Ct = f.perfil(('p', .0085, -.31), ('p', .0095, -.10), ('p', .013, -.022), ('p', .021, -.018), ('r', .021, .018, .5, 4), ('p', .013, .022), ('p', .0095, .10), ('p', .0085, .31), h=.0012); add('trava', f.torno(Pt, 160, lambda U, V, an, y: (0 * U, dict(ouro=(np.abs(y) < .020).astype(float)))), f.torno_leve(Ct, 7), [T4(.0, .118, 0) @ mat(rot_z(Q90))], id=3, gaiola=.006); Pu, Cu = f.perfil(('p', .0085, -.150), ('p', .0095, 0), ('p', .0085, .150), h=.0012); add('trava2', f.torno(Pu, 120), f.torno_leve(Cu, 7), [T4(.312, .118, 0) @ mat(rot_x(Q90))], id=4, gaiola=.006)
    # ==== the sideboard of the cups: four turned posts, two shelves, a rail of pegs behind
    WA, DA = 1.386, .45; xa, za = WA / 2 - .034, DA / 2 - .034
    Pp, C = f.perfil(('p', .020, 0), ('r', .024, .028, .45, 3), ('p', .017, .030), ('p', .031, .034), ('r', .031, .046, .5, 3), ('p', .019, .050), ('c', .030, .205, .1, 4), ('p', .030, .208), ('r', .030, .220, .5, 3), ('p', .018, .224), ('p', .016, .300), ('r', .026, .372, -.2, 3), ('p', .026, .378), h=.0010)
    def rp(U, V, an, y):
        d_ = np.zeros_like(U); ou = np.zeros_like(U); mf = np.zeros_like(U)
        for a_, b_, n in ((.034, .046, 13), (.208, .220, 13)): k = (y > a_) & (y < b_); H = le_img(CO, an / TAU * n, np.clip((y - a_) / (b_ - a_), 0, 1), 1.0, 1.0) * k; ou = np.maximum(ou, k); d_ = d_ + (H - .5 * k) * .0028
        for a_, b_ in ((.120, .203), (.300, .368)): k = (y > a_) & (y < b_); H = le_img(FO, an / TAU * 7, 1 - np.clip((y - a_) / (b_ - a_), 0, 1), 1.0, 1.0) * k; d_ = d_ + H * .0028; mf = np.maximum(mf, k * P(.10, .25, H))
        return d_, dict(ouro=ou, marfim=mf)
    po = [(x, z) for x in (xa, -xa) for z in (za, -za)]; add('poste', f.torno(Pp, 320, rp), f.torno_leve(C, 9), [T4(x, .0, z) for x, z in po] + [T4(x, .432, z) @ D4(.94, 1, .94) for x, z in po], mo='aparador', id=5, gaiola=.006)
    Pc, Cc = f.perfil(('p', .020, .0), ('r', .029, .014, .4, 3), ('p', .016, .018), ('p', .013, .075), ('p', .019, .080), ('r', .019, .092, .5, 3), ('p', .013, .096), ('c', .024, .150, .1, 3), ('p', .024, .160), ('p', .017, .164), ('s', .024, .205, .5, 3), ('p', .010, .226), ('p', .001, .236), h=.0010)
    def rc(U, V, an, y): k = (y > .098) & (y < .149); H = le_img(FO, an / TAU * 7, 1 - np.clip((y - .098) / .051, 0, 1), 1.0, 1.0) * k; k2 = (y > .080) & (y < .092); H2 = le_img(CO, an / TAU * 9, np.clip((y - .080) / .012, 0, 1), 1.0, 1.0) * k2; return H * .0024 + (H2 - .5 * k2) * .0026, dict(marfim=P(.10, .25, H), ouro=np.maximum(k2, y > .166).astype(float))
    Pr_, Cr_ = f.perfil(('p', .020, .0), ('r', .029, .012, .4, 3), ('p', .012, .016), ('s', .021, .046, .5, 4), ('p', .009, .062), ('p', .001, .070), h=.0010); add('remate', f.torno(Pc, 320, rc), f.torno_leve(Cc, 10), [T4(x, .862, -za) for x in (xa, -xa)], mo='aparador', id=5, gaiola=.006); add('botao', f.torno(Pr_, 240, lambda U, V, an, y: (.0012 * np.abs(np.sin(an * 5)) * (y > .02), dict(ouro=(y > .018).astype(float)))), f.torno_leve(Cr_, 10), [T4(x, .862, za) for x in (xa, -xa)], mo='aparador', id=5, gaiola=.006)
    hs = .052
    def prat(X, Y): q, r = _rim(X, Y, WA, DA, .012, .0025); l1 = fio(q - .055, .0018); return r * 0 + 0 * X, dict(ouro=P(.1, .4, l1), marfim=0 * X, azul=0 * X)
    def fr(onda):
        def rel(X, Y):
            m = .017; k = np.abs(Y) < m; L_ = X.max() - X.min(); n = max(1, round(L_ / (.074 if onda else .043 * 1))); H = le_img(ON if onda else ME, X / L_ * n, (Y + .0145) / .029, 1.0, 1.0) * (np.abs(Y) < .0145); fi = fio(np.abs(Y) - .0205, .0024); return H * .0020 + fi * .0022 - k * .0008, dict(marfim=P(.2, .45, H), ouro=P(.1, .4, fi), azul=k * (1 - P(.12, .3, H)))
        return rel
    for i, (y, on) in enumerate(((.405, 1), (.836, 0))):
        n = (640, 48) if i else (700, 48); a, b = face(WA / 2, hs, n, fr(on)); add('frente%d' % i, a, b, [T4(s * WA / 4, y, DA / 2) for s in (1, -1)] , mo='aparador', id=3, gaiola=.007); a, b = face(DA, hs, (420, 48), fr(on)); add('lado%d' % i, a, b, [T4(s * WA / 2, y, 0, s * Q90) for s in (1, -1)], mo='aparador', id=4, gaiola=.007)
    a, b = [f.placa(WA / 2, DA, *n, *q).r(rot_x(-Q90)) for n, q in (((400, 260), (lambda X, Y: (0 * X, dict(ouro=P(.1, .4, np.maximum(fio(np.abs(Y) - (DA / 2 - .040), .0018) * (X < WA / 4 - .040), fio(X - (WA / 4 - .040), .0018) * (np.abs(Y) < DA / 2 - .040))))),)), ((2, 2), ()))]; add('prateleira', a, b, [T4(s * WA / 4, y + hs / 2, 0) @ D4(s, 1, 1) for y in (.405, .836) for s in (1, -1)], mo='aparador', id=3, gaiola=.007, peso=.55)
    a, b = [f.placa(WA / 2, DA, *n).r(rot_x(Q90)) for n in ((60, 40), (2, 2))]; add('forro', a, b, [T4(s * WA / 4, y - hs / 2, 0) for y in (.405, .836) for s in (1, -1)], mo='aparador', id=3, gaiola=.007, peso=.22); a, b = [f.placa(WA, hs, *n).r(rot_y(math.pi)) for n in ((120, 20), (2, 2))]; add('costas', a, b, [T4(0, y, -DA / 2) for y in (.405, .836)], mo='aparador', id=3, gaiola=.007, peso=.22)
    # the rail over the upper shelf, its pegs, and the cloth folded over its left end
    yr = .978; LR = 2 * xa - .036
    def rr(X, Y): m = .017; k = np.abs(Y) < m; H = le_img(AN, X / LR * 7 + .125, np.clip((Y + .0155) / .031, 0, 1), 1.0, 1.0) * (np.abs(Y) < .0155); fi = fio(np.abs(Y) - .0200, .0022); return H * .0022 + fi * .0022, dict(marfim=P(.10, .25, H), ouro=P(.1, .4, fi), azul=k * (1 - P(.05, .15, H)))
    a = f.junta(f.placa(LR, .050, 1300, 60, rr).t(0, 0, .009), f.placa(LR, .050, 100, 6).r(rot_y(math.pi)).t(0, 0, -.009), f.placa(LR, .018, 100, 4).r(rot_x(-Q90)).t(0, .025, 0), f.placa(LR, .018, 100, 4).r(rot_x(Q90)).t(0, -.025, 0)); b = liso(f.junta(f.placa(LR, .050, 2, 2).t(0, 0, .009), f.placa(LR, .050, 2, 2).r(rot_y(math.pi)).t(0, 0, -.009), f.placa(LR, .018, 2, 2).r(rot_x(-Q90)).t(0, .025, 0), f.placa(LR, .018, 2, 2).r(rot_x(Q90)).t(0, -.025, 0)), 40); add('travessao', a, b, [T4(0, yr, -za)], mo='aparador', id=3, gaiola=.007)
    Pg, Cg = f.perfil(('p', .0095, 0), ('p', .0065, .010), ('p', .0062, .040), ('p', .0115, .046), ('r', .0115, .060, .5, 3), ('p', .001, .061), h=.0008); GX = [-.48, -.24, 0, .24, .48]; add('gancho', f.torno(Pg, 120, lambda U, V, an, y: (0 * U, dict(ouro=(y > .043).astype(float)))), f.torno_leve(Cg, 7), [T4(x, yr, -za + .010) @ mat(rot_x(Q90 - .22)) for x in GX], mo='aparador', id=5, gaiola=.005)
    def pano_(nu, nv, det):
        # a striped cloth laid over the shelf's left end, between its two posts: a hand of it on the board, the rest hanging, its folds opening as they fall
        Lc, s0, rr_ = .430, .150, .010; top = Q90 * rr_; s = np.concatenate([np.linspace(0, s0, nv // 3, endpoint=False), np.linspace(s0, s0 + top, nv // 5, endpoint=False), np.linspace(s0 + top, Lc, nv - nv // 3 - nv // 5)]); X, S = np.meshgrid(np.linspace(-.5, .5, nu), s, indexing='ij'); a_ = np.clip((S - s0) / rr_, 0, Q90); q = np.maximum(S - s0 - top, 0); ab = P(.0, .22, q)
        x = -WA / 2 + np.maximum(s0 - S, 0) - rr_ * np.sin(a_) + .004; y = .862 + .0055 - rr_ + rr_ * np.cos(a_) - q; du = .5 + .5 * np.sin(X * 19 + .8 + .5 * np.sin(q * 9)) + .35 * (.5 + .5 * np.sin(X * 37 + 1.9)); o = du * (.0025 + .0115 * ab) * P(s0 - .02, s0 + .02, S) + .0018 * np.sin(X * 23 + S * 11) * P(s0, s0 - .05, S) * (S < s0) + .0010
        if det: o = o + .0007 * np.sin(X * 90 + 5 * np.sin(q * 13)) + .0016 * f.domo(.004 - np.abs(np.minimum(S, Lc - S) - .010), .004)
        z = X * (.262 - .030 * ab) + .006 * ab * np.sin(q * 12); return f.grade(np.stack([x - o * np.sin(a_), y + o * np.cos(a_) - .006 * ab * np.cos(X * 8), z], -1), uv=np.stack([X * .28 + .14, S], -1), A=dict(barra=P(.004, .0025, np.abs(np.minimum(S, Lc - S) - .010)).ravel()))
    a, b = pano_(260, 420, 1), liso(pano_(15, 20, 0), 80); av = lambda m: f.Malha(m.V, m.tri()[:, ::-1], uv=m.uv)
    if (a.normais()[:, 1] * (np.abs(a.V[:, 0]) < WA / 2 - .05)).sum() < 0: a, b = f.Malha(a.V, a.tri()[:, ::-1], uv=a.uv, A=a.A), liso(av(b), 80)
    add('pano', a, b, mo='aparador', id=7, gaiola=.007, peso=1.0)
    def tras(m): m = av(m); m.V = m.V + [.0022, 0, 0]; return f.Malha(m.V, m.F[(m.V[m.F][:, :, 1] < .852).all(1)], uv=m.uv)   # (its wrong side, where it hangs)
    add('avesso', tras(a), liso(tras(b), 80), mo='aparador', id=7, gaiola=.004, peso=.35)
    # ==== the musician's dais: a boarded floor in an inlaid frame, the sea's wave running round its front
    WE, DE, HE = 1.60, 1.20, .250; hb = .200
    def fe(X, Y):
        L_ = WE / 2 if abs(X.max() - X.min() - WE / 2) < .01 else DE; m = .050; yc = Y - .006; k = np.abs(yc) < m; n = round(L_ / .200); H = le_img(ON, X / L_ * n, np.clip((yc + .036) / .064, 0, 1), 1.0, 1.0) * (yc > -.036) * (yc < .028); ba = f.domo(.0050 - np.abs(yc + .041), .0050) * 0 + (np.abs(yc + .040) < .0035); fi = fio(np.abs(yc) - .054, .0032); so = f.domo(.012 - np.abs(Y - .088), .012); b2_ = f.domo(.014 - np.abs(Y + .086), .014); pts = P(.0070, .0055, np.hypot(((X / L_ * n * 2 + .25) % 1 - .5) * L_ / n / 2, yc - .038)); return H * .0040 + fi * .0036 + so * .007 + b2_ * .009 - k * .0012 + pts * k * .001, dict(marfim=np.maximum(P(.18, .4, H), ba * k), ouro=np.maximum(P(.1, .4, fi), pts * k), azul=k * (1 - np.maximum(P(.10, .28, H), ba)) * (1 - pts))
    a, b = face(WE / 2, hb, (900, 220), fe); add('friso', a, b, [T4(s * WE / 4, hb / 2, DE / 2) for s in (1, -1)], mo='estrado', id=3, gaiola=.012); a, b = face(DE, hb, (1200, 200), fe); add('friso2', a, b, [T4(s * WE / 2, hb / 2, 0, s * Q90) for s in (1, -1)], mo='estrado', id=4, gaiola=.012, peso=.75); a, b = face(WE, hb, (100, 20)); add('fundo', a, b, [T4(0, hb / 2, -DE / 2, math.pi)], mo='estrado', id=3, gaiola=.012, peso=.15)
    hn = HE - hb
    def na(Lx, Ly):   # (the nosing of the step, moulded: a half-round over a hollow; its corners mitred by the sweep)
        a = f.caixa_alta(Lx, hn, Ly, .012, .004, lambda fc, a_, b_: (.0045 * f.domo(.013 - np.abs(b_ - .004), .013) * (fc in 'XxZz'), dict(ouro=np.zeros_like(a_) + (fc in 'XxZz') * P(.0035, .0025, np.abs(b_ + .0165))))); return a
    nariz = na(WE, DE); nariz.F = nariz.tri(); nY = nariz.normais()[:, 1]; kk = (np.abs(nY[nariz.F]) < .93).any(1); nariz.F = nariz.F[kk]; l = f.caixa(WE, hn, DE, .010, faces='XxZz') if False else None
    PN = [(-.0, 0), (.0, .008), (.0, .040), (-.010, .050)]; ln = []; ii = 0; V, F_, U_ = [], [], []
    for i in range(4):
        cs = [(1, 1), (1, -1), (-1, -1), (-1, 1)]; (x0, z0), (x1, z1) = cs[i], cs[(i + 1) % 4]; Ls = DE if i % 2 == 0 else WE; ct = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.array(PN), axis=0), axis=1))])
        for (dn, y), c_ in zip(PN, ct): V += [(x0 * (WE / 2 + dn), y - hn / 2, z0 * (DE / 2 + dn)), (x1 * (WE / 2 + dn), y - hn / 2, z1 * (DE / 2 + dn))]; U_ += [(0, c_ + i * .075), (Ls, c_ + i * .075)]
        for j in range(3): q = ii + 2 * j; F_ += [(q, q + 1, q + 3), (q, q + 3, q + 2)]
        ii += 8
    add('nariz', nariz, liso(f.Malha(np.array(V, float), np.array(F_), uv=np.array(U_)), 60), [T4(0, HE - hn / 2, 0)], mo='estrado', id=6, gaiola=.010, peso=.45)
    nt = 7
    def tb(X, Y): c = (Y + DE / 2 - .012) / (DE - .024) * nt; e = np.abs(c - np.round(c)) * (DE - .024) / nt; i_ = np.floor(c); X0 = ((i_ * .37) % 1 - .5) * .9; e2 = np.abs(X + WE / 4 * 0 - X0); cv = np.hypot(np.minimum(np.abs(X - .74), np.abs(X + .74)), ((c % 1) - .5) * .11); return -.0030 * P(.0030, .0006, e) + .0010 * np.cos((c % 1 - .5) * 2.2) + .0016 * P(.0065, .0045, cv) + .0012 * (((i_ * .61) % 1) - .5), dict(escuro=P(.0035, .001, e), prego=P(.0065, .0052, cv))
    a, b = [f.placa(WE - .020, DE - .020, *n, *q).r(rot_x(-Q90)) for n, q in (((420, 760), (tb,)), ((2, 2), ()))]; add('tabuas', a, b, [T4(0, HE, 0)], mo='estrado', id=8, gaiola=.010, peso=.50)
    # the stool on it: four turned legs, a woven seat with its cushion
    ys, LS = .660, .400; Ps, Cs = f.perfil(('p', .013, 0), ('r', .015, .018, .45, 3), ('p', .011, .020), ('p', .021, .023), ('r', .021, .031, .5, 3), ('p', .012, .034), ('c', .023, .130, .1, 4), ('p', .023, .134), ('r', .023, .144, .5, 3), ('p', .013, .148), ('p', .013, .190), ('c', .024, .270, .1, 4), ('p', .024, .276), ('r', .024, .300, .5, 3), ('p', .020, .302), ('p', .020, .356), ('r', .024, .366, .5, 3), ('p', .001, .372), h=.0010)
    def rs(U, V, an, y):
        k = ((y > .023) & (y < .031)) | ((y > .134) & (y < .144)) | (y > .357); k3 = (y > .050) & (y < .127); H = le_img(FO, an / TAU * 6, 1 - np.clip((y - .050) / .077, 0, 1), 1.0, 1.0) * k3; k4 = (y > .200) & (y < .268); H2 = le_img(FO, an / TAU * 6, 1 - np.clip((y - .200) / .068, 0, 1), 1.0, 1.0) * k4; return (H + H2) * .0022, dict(ouro=k.astype(float), marfim=P(.10, .25, H + H2))
    sx, sz = .175, .165; zb = -.40;  # (the stool behind who plays: the middle of the dais is the place he stands on)
    add('perna', f.torno(Ps, 280, rs), f.torno_leve(Cs, 9), [T4(x, HE, z + zb) for x in (sx, -sx) for z in (sz, -sz)], mo='estrado', id=5, gaiola=.006)
    a, b = ripa(2 * sx - .030, 340, rb); add('barra', a, b, [T4(0, HE + .329, zb + s * sz, 0 if s > 0 else math.pi) for s in (1, -1)], mo='estrado', id=3, gaiola=.007); a, b = ripa(2 * sz - .030, 320, rb); add('barra2', a, b, [T4(s * sx, HE + .329, zb, s * Q90) for s in (1, -1)], mo='estrado', id=4, gaiola=.007); Pu, Cu = f.perfil(('p', .0080, -.165), ('p', .0100, 0), ('p', .0080, .165), h=.0012); add('trava3', f.torno(Pu, 120), f.torno_leve(Cu, 7), [T4(s * sx, HE + .165, zb) @ mat(rot_x(Q90)) for s in (1, -1)] + [T4(0, HE + .165, zb) @ mat(rot_z(Q90)) @ D4(1, 1.04, 1)], mo='estrado', id=5, gaiola=.005)
    a, b = f.caixa_alta(2 * sx + .010, .012, 2 * sz + .010, .002, .004), f.caixa(2 * sx + .010, .012, 2 * sz + .010, 0); add('assento0', a, b, [T4(0, HE + .345, zb)], mo='estrado', id=3, gaiola=.006, peso=.4)
    ap = lambda x, z: .020 * np.exp(-(x / .13) ** 2 - (z / .12) ** 2); a = almofada(.40, .37, .092, (300, 300), aperta=ap); l = liso(almofada(.40, .37, .092, (10, 10), aperta=ap), 80); vq = [T4(0, HE + .392, zb)]; add('assento', a, l, vq, mo='estrado', id=9, gaiola=.012, peso=.9); add('assento2', almofada(.40, .37, .092, (120, 120), lado=-1), liso(almofada(.40, .37, .092, (6, 6), lado=-1), 80), vq, mo='estrado', id=10, gaiola=.012, peso=.35); add('cordel', cordel(.40, .37, .0048, 500, 400), liso(cordel(.40, .37, .0052, 24), 100), vq, mo='estrado', id=11, gaiola=.006, peso=.7)
    dens = f.empacota(p, tam, 4); cont = {}
    for q in p: cont[q.modelo] = cont.get(q.modelo, 0) + len(q.leve.tri()) * len(q.vezes)
    print('  densidade %.0f pontos/m' % dens, cont, flush=True); por = {}; [por.setdefault(q.modelo, []).append(q) for q in p]; return por, f.grava(p, tam, ('ouro', 'marfim', 'azul', 'escuro', 'prego'), ao_longe=.25, ao_perto=.015), dens


@feito
def movel(tam=1024):
    por, m, dens = assado('movel', lambda: _movel(tam)); T = t.Tela(m, dens); x, y, z = [T.P[..., k] for k in range(3)]
    for k, e in ((None, (0, 1, 0)), (1, (1, 0, 0)), (3, (1, 0, 0)), (4, (0, 0, 1))): T.poe(t.madeira(T, e, '#6a3a1c', '#241109', rug=.32), 1.0 if k is None else T.id(k))
    T.poe(t.madeira(T, (1, 0, 0), '#8a5a31', '#3d2110', rug=.42), T.id(8)); nz = np.abs(T.NO[..., 0]) > .7; T.poe(t.madeira(T, (1, 0, 0), '#5a3018', '#1f0f07', rug=.36), T.id(6) * ~nz); T.poe(t.madeira(T, (0, 0, 1), '#5a3018', '#1f0f07', rug=.36), T.id(6) * nz)
    if len(por): c = T.id(8) * (.85 + .3 * ((np.floor((z + .6) / .168) * .61) % 1)); T.cor *= np.where(T.id(8) > .5, c, 1).astype(np.float32)[..., None]
    ou, mf, az = T['ouro'], T['marfim'], T['azul']; T.poe((t.lin('#120a05'), .75, 0, 0), T['escuro'] * T.id(8)); T.poe(t.marfim(T), mf); T.poe(t.tinta_terra(T, '#1a3e6c', .42, .08, '#0c1a30', brilho=.05), T.sob(az, ou, mf) * (mf < .5))
    k7 = T.id(7); q = np.where(x < -.684, .862 - y, 9); fa = [(.225, .262, '#9a3a26'), (.206, .214, '#264a78'), (.194, .200, '#264a78'), (.120, .132, '#264a78'), (.055, .067, '#264a78')]; cor = lista(T, q, fa, '#cdbd98'); q2 = np.where(x > -.684, x + .693, 9); cor = np.where((q2 < 1)[..., None], lista(T, q2, [(.020, .032, '#264a78'), (.085, .118, '#9a3a26')], '#cdbd98'), cor); tecido(T, cor.astype(np.float32), k7, 51, .0020)
    c, h = bordado(T, x * 1.0, (z + .12) * 1.75, .40, .37, '#96341f', '#e6d6b2', '#17335a'); k = T.id(9); tecido(T, c, k, 52); T.alt += h * k; tecido(T, np.broadcast_to(t.lin('#7e2a19'), c.shape), T.id(10), 53); tecido(T, np.broadcast_to(t.lin('#c08f3e'), c.shape), T.id(11), 54, .0016); pn = T.id(7, 9, 10, 11)
    T.suja('#2a1a0e', .55, .10, np.where(ou > .5, .25, 1) * (1 - .55 * pn)); T.gasta(.32, 1.2, mask=1 - .6 * pn); T.poe(t.bronze(T), T['prego'] * T.id(8)); T.poe(t.ouro(T, rug=.28, falha=.03), ou * (1 - pn) * (T.id(8) < .5)); tex = T.fim(ao=.92)
    guarda('movel', dict(movel=dict(t=tex)), {'mesinha-banquete': dict(lods=f.lods(por['mesa']), anc=dict(apoio1=(0, .443, 0, .74, .39)), set='movel'),
        'aparador-tacas': dict(lods=f.lods(por['aparador']), anc=dict(apoio1=(0, .431, 0, 1.24, .38), apoio2=(.07, .862, .02, 1.02, .33), **{'gancho%d' % (i + 1): (x_, .990, -.138) for i, x_ in enumerate((-.48, -.24, 0, .24, .48))}), set='movel'),
        'estrado-musico': dict(lods=f.lods(por['estrado']), anc=dict(apoio1=(0, .25, .30, 1.50, .52), assento=(0, .675, -.40, .36, .33)), set='movel')})


# ------------------------------ the small things: painted clay, and the wreath ------------------------------
def _loica(tam):
    p = []; I = np.eye(4); add = lambda n, a, l, vz=(I,), mo='taca', **k: p.append(Peca(n, a, l, vz, modelo=mo, **k)); ON, ME, AN, FO = f.ondas_v(512, 256, 2.0), g.chave(), f.antemio(2048, 512, 4.0, 2), f.folhas_agua(512, 512, .7); GM, GH = golfinho(); L_ = lambda q, a: P(a + .0004, a - .0004, np.abs(q))
    # the cup: a shallow bowl on a stem, a dolphin leaping in its bottom, a band of waves outside; two handles turned up
    Pc, C = curvas(([(.001, .0040), (.034, .0030)], 1), ([(.036, 0)], 1), ([(.0378, .0022), (.0360, .0050)], 1), ([(.020, .0085), (.0105, .0135), (.0085, .0200), (.0100, .0245)], 3), ([(.030, .0275), (.054, .0365), (.070, .0500), (.0775, .0680)], 5), ([(.0772, .0692), (.0755, .0690)], 1), ([(.0680, .0510), (.0520, .0395), (.028, .0315), (.001, .0295)], 4), h=.0009); s1 = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Pc, axis=0), axis=1))]); ib = int(np.argmax(Pc[:, 1])); sb = s1[ib]
    def rc(U, V, an, y):
        V = np.broadcast_to(V, an.shape); r = np.interp(V, s1, Pc[:, 0]); X, Z = r * np.sin(an), r * np.cos(an); de = V > sb; w_ = np.clip((y - .046) / .016, 0, 1); H = le_img(ON, an / TAU * 16, w_, 1.0, 1.0) * ~de * (y > .046) * (y < .062); go = le_img(GM, X / .62 + .080, -Z / .62 + .048, .16, .10, False) * de * (r < .050) * (np.abs(Z) < .0305); fi = L_(y - .0430, .0009) * ~de + L_(y - .0645, .0009) * ~de + (L_(r - .054, .0009) + L_(r - .0585, .0005) + L_(r - .071, .0008)) * de; pe = (y < .0205) & ~de
        cl = np.maximum.reduce([P(.2, .5, H), go, np.clip(fi, 0, 1), ((y < .0055) & ~de).astype(float)]); return .00007 * np.sin(y * 2600) * (r > .006), dict(claro=cl)
    lc = f.torno_leve(C, 20, quina=50); add('taca', f.torno(Pc, 520, rc), lc, id=1, gaiola=.004)
    ha = f.suave([(.0640, .0480, .017), (.0830, .0530, .0175), (.0985, .0640, .013), (.1030, .0690, 0), (.0985, .0640, -.013), (.0830, .0530, -.0175), (.0640, .0480, -.017)], 120); add('asa', f.varre(f.redonda(16, .0036), ha), f.fecha_normais(f.abre(f.Malha(*(lambda m: (m.V, m.tri()))(f.varre(f.redonda(5, .0039), f.reparte(ha, 10), tampas=False))), 60), 100), f.giros(2), id=2, gaiola=.003)
    # the jug: an egg of a body on a low foot, a mouth pinched in three, a high strap handle
    Pj, Cj = curvas(([(.001, .0040), (.034, .0030)], 1), ([(.038, 0)], 1), ([(.0398, .0040), (.0370, .0085)], 1), ([(.0315, .0110)], 1), ([(.0460, .0250), (.0640, .0520), (.0710, .0800), (.0690, .1040), (.0560, .1290), (.0360, .1480), (.0255, .1630), (.0245, .1740)], 9), ([(.0290, .1860), (.0380, .2000)], 2), ([(.0385, .2022), (.0365, .2020)], 1), ([(.0270, .1860), (.0215, .1740), (.0225, .1600), (.001, .1500)], 3), h=.0008); sj = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Pj, axis=0), axis=1))]); ij = int(np.argmax(Pj[:, 1])); sbj = sj[ij]
    def rj(U, V, an, y):
        V = np.broadcast_to(V, an.shape); r = np.interp(V, sj, Pj[:, 0]); fo_ = V < sbj; a1 = (y > .066) & (y < .098) & fo_; H = le_img(AN, an / TAU * 4, np.clip((y - .0675) / .029, 0, 1), 1.0, 1.0) * a1; o2 = (y > .1045) & (y < .1165) & fo_; H2 = le_img(ON, an / TAU * 15, np.clip((y - .1045) / .012, 0, 1), 1.0, 1.0) * o2; q = np.abs(((an * 20 / TAU) % 1) - .5) * 2; ra = (y > .013) & (y < .050) & fo_ & (q < .62 * (1 - (y - .013) / .037)); fi = sum(L_(y - c, .0008) for c in (.0560, .0590, .0650, .0990, .1020, .1185)) * fo_; li = ((y > .124) & (y < .144) & fo_ & (np.abs(((an * 26 / TAU) % 1) - .5) < .16)) + L_(y - .1470, .0008) * fo_
        return .00007 * np.sin(y * 1700) * (r > .01), dict(claro=np.clip(np.maximum.reduce([P(.10, .25, H), P(.2, .5, H2), ra.astype(float), np.clip(fi, 0, 1), np.clip(li, 0, 1)]), 0, 1), vazio=(V > sbj + .030).astype(float))
    def trevo(V):
        V = V.copy(); k = P(.166, .198, V[:, 1]); a = np.arctan2(V[:, 0], V[:, 2]); r = np.hypot(V[:, 0], V[:, 2]); q = 1 + k * (.24 * np.cos(3 * a) + .10 * np.cos(a)); V[:, 0] = r * q * np.sin(a); V[:, 2] = r * q * np.cos(a); V[:, 1] += k * (.010 * np.cos(a) + .004 * np.cos(3 * a)) * P(.012, .030, r); return V
    a = onda(f.torno(Pj, 460, rj), trevo); l = f.torno_leve(Cj, 18, quina=60); l = f.fecha_normais(f.Malha(trevo(l.V), l.tri(), uv=l.uv), 62); add('jarra', a, l, mo='jarra', id=1, gaiola=.004)
    hj = f.suave([(0, .1950, -.0255), (0, .2120, -.0370), (0, .2130, -.0560), (0, .1930, -.0720), (0, .1600, -.0790), (0, .1270, -.0720), (0, .1090, -.0560)], 160); se = lambda n: np.stack([.0095 * np.cos(np.linspace(0, TAU, n, endpoint=False)), .0036 * np.sin(np.linspace(0, TAU, n, endpoint=False))], 1); hl = f.varre(se(6) * 1.05, f.reparte(hj, 13), up=(1, 0, 0), tampas=False); hh = f.varre(se(26), hj, up=(1, 0, 0), relevo=lambda U, V: -.0008 * P(.0020, .0006, np.abs((U % .0217) - .0055))); add('alca', hh, f.fecha_normais(f.abre(f.Malha(hl.V, hl.tri()), 60), 100), mo='jarra', id=2, gaiola=.003)
    for m_ in (hh, hl):
        if np.ptp(m_.V[:, 0]) < .012: raise ValueError('a alça da jarra de lado')
    # the plate: a low foot, a turned-down lip, a key round it, a rosette in the middle
    Pp, Cp = f.perfil(('p', .001, .0055), ('p', .050, .0050), ('p', .052, 0), ('p', .056, 0), ('p', .057, .0065), ('r', .108, .021, .06, 3), ('r', .110, .0245, .5, 2), ('p', .104, .0255), ('p', .084, .0185), ('r', .040, .0128, -.06, 2), ('p', .001, .0120), h=.0007); sp = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Pp, axis=0), axis=1))]); sbp = sp[int(np.argmax(Pp[:, 1]))]
    def rp(U, V, an, y):
        V = np.broadcast_to(V, an.shape); r = np.interp(V, sp, Pp[:, 0]); de = V > sbp - .001; H = le_img(ME, an / TAU * 26, np.clip((r - .0875) / .0135, 0, 1), 1.0, 1.0) * de * (r > .0875) * (r < .101); X, Z = r * np.sin(an), r * np.cos(an); ro, rh = g.petalas(X, Z, .030, 12, .008, 0, .80); q = np.abs(((an * 40 / TAU) % 1) - .5) * 2; ra = de * (r > .060) * (r < .076) * (q < .75 * (1 - (r - .060) / .016)); fi = (L_(r - .0345, .0010) + L_(r - .0565, .0008) + L_(r - .0800, .0009) + L_(r - .1040, .0009)) * de; return .00007 * np.sin(r * 1700) * (r > .006), dict(claro=np.clip(np.maximum.reduce([P(.2, .5, H), ro * de, ra * 1.0, np.clip(fi, 0, 1), (~de & (r < .058)) * 1.0]), 0, 1))
    add('prato', f.torno(Pp, 560, rp), f.torno_leve(Cp, 24, quina=60), mo='prato', id=1, gaiola=.004)
    # the wreath: two twined stems, leaves of ivy laid outward two by two, small flowers and berries between
    a_ = np.linspace(0, TAU, 400, endpoint=False); R0 = .088; haste = lambda n, fase: (lambda a: np.stack([(R0 + .0035 * np.cos(7 * a + fase)) * np.sin(a), .010 + .0035 * np.sin(7 * a + fase), (R0 + .0035 * np.cos(7 * a + fase)) * np.cos(a)], 1))(np.linspace(0, TAU, n, endpoint=False))
    a = f.varre(f.redonda(12, .0024), haste(500, 0), fecha=True, relevo=lambda U, V: .0004 * np.sin(V * 900 + U * 1200)); l = f.varre(f.redonda(3, .0028), haste(22, 0), fecha=True); add('haste', a, f.fecha_normais(f.abre(f.Malha(l.V, l.tri()), 80), 130), [I, T4(0, 0, 0, math.pi / 7)], mo='grinalda', id=3, gaiola=.003, peso=.5)
    ha_, hl_ = g.folha_de_hera(); R_ = np.random.default_rng(1090); n = 18; vz = []
    for i in range(n): a0 = i / n * TAU + R_.uniform(-.05, .05); fora = i % 3 != 2; vz.append(mat(rot_y(a0), (0, 0, 0)) @ mat(rot_y(.80 + R_.uniform(-.2, .2) if fora else 2.35), (0, .0120 + .002 * (i % 2), R0 + (.001 if fora else -.002))) @ mat(rot_x(Q90 - .30 + R_.uniform(-.16, .16)), (0, 0, 0), .66 + R_.uniform(-.06, .08)))
    add('hera', f.Malha(ha_.V, ha_.tri(), uv=ha_.uv).marca(folha=1), hl_, vz, mo='grinalda', id=4, gaiola=.0035, peso=1.3, inteira=True)
    pet = [u(f.Ellipsoid(v3(.0062 * math.sin(k * TAU / 5), .0010, .0062 * math.cos(k * TAU / 5)), (.0040, .0014, .0052), rot_y(k * TAU / 5) @ rot_x(-.35)), .0006) for k in range(5)]; fl = f.barro([f.Ellipsoid(v3(0, .0022, 0), (.0026, .0020, .0026))] + pet, .00036, it=1, pad=.003); fl.marca(miolo=P(.0032, .0026, np.hypot(fl.V[:, 0], fl.V[:, 2])), flor=1)
    b5 = np.array([(.0125 * math.sin(k * TAU / 10), .0038 if k % 2 == 0 else .0012, .0125 * math.cos(k * TAU / 10)) for k in range(10)]) * [[1 if k % 2 == 0 else .52, 1, 1 if k % 2 == 0 else .52] for k in range(10)]; Vf = np.concatenate([[[0, .0044, 0]], b5]); Ff = np.array([(0, k + 1, (k + 1) % 10 + 1) for k in range(10)]); fl2 = f.fecha_normais(f.Malha(Vf, Ff, uv=Vf[:, [0, 2]] * [1, -1] + .02), 80); vf = []
    for i in range(9): a0 = (i + .5) / 9 * TAU + R_.uniform(-.06, .06); vf.append(mat(rot_y(a0), (0, 0, 0)) @ mat(rot_y(R_.uniform(0, 6)) , (0, .0170, R0 + (.004 if i % 2 else -.004)), 1.15) )
    add('flor', fl, fl2, vf, mo='grinalda', id=5, gaiola=.0045, peso=1.6, inteira=True)
    dens = f.empacota(p, tam, 3); cont = {}
    for q in p: cont[q.modelo] = cont.get(q.modelo, 0) + len(q.leve.tri()) * len(q.vezes)
    print('  densidade %.0f pontos/m' % dens, cont, flush=True); por = {}; [por.setdefault(q.modelo, []).append(q) for q in p]; return por, f.grava(p, tam, ('claro', 'vazio', 'folha', 'flor', 'miolo'), ao_longe=.06, ao_perto=.005), dens


@feito
def loica(tam=512):
    """Red clay under a black slip, the figures left in the clay; the ivy green, its flowers ivory."""
    por, m, dens = assado('loica', lambda: _loica(tam)); T = t.Tela(m, dens); n = t.ruido(T.P, .012, 3, 3)[..., None]; n2 = t.ruido(T.P, .004, 5, 2); bar = t.lin('#a85c38') * (1 + (n - .5) * .35); T.poe((bar, .62, 0, 0)); ne = t.mist(np.broadcast_to(t.lin('#17120f'), bar.shape), t.lin('#3a2016'), (P(.66, .82, n2) * .55)[..., None]) * (1 + (n - .5) * .5); T.poe((ne, .24 + .16 * n2, 0, .00012), T.id(1, 2) * (1 - T['claro'])); T.poe((t.lin('#0d0a08'), .5, 0, 0), T['vazio'])
    T.poe(t.madeira(T, (1, 0, 0), '#6b5230', '#33260f', rug=.7), T.id(3)); ve = t.mist(np.broadcast_to(t.lin('#3c5a35'), bar.shape), t.lin('#7f9a55'), (T.aresta * .8 + .25 * (n[..., 0] - .3)).clip(0, 1)[..., None]) * (1 + (n - .5) * .5); T.poe((ve, .46, 0, 0), T.id(4)); T.poe((t.mist(np.broadcast_to(t.lin('#ece0c6'), bar.shape), t.lin('#c9775f'), (T.fundo * .8)[..., None]), .7, 0, 0), T.id(5)); T.poe((t.lin('#c88f2e'), .7, 0, 0), T['miolo']); T.suja('#1b110a', .30, .08); T.gasta(.25, 1.2); tex = T.fim(ao=.9)
    guarda('loica', dict(loica=dict(t=tex)), {'taca': dict(lods=f.lods(por['taca']), anc=dict(boca=(0, .060, 0, .12, .12)), set='loica'), 'jarra': dict(lods=f.lods(por['jarra']), anc=dict(boca=(0, .190, 0, .04, .04), pega=(0, .165, -.075)), set='loica'), 'prato': dict(lods=f.lods(por['prato']), anc=dict(apoio1=(0, .0185, 0, .14, .14)), set='loica'), 'grinalda': dict(lods=f.lods(por['grinalda']), set='loica')})


if __name__ == '__main__': A.main()
