# egipcio_festa: the feast under the vine arbour — the lion-footed chair of a guest, the light cane stand beside it, the rack of the three
# tall jars, the painted chest of the cups, the great harp whose box is a falcon, and the small things (cup, spouted jug, plate, collar of
# petals), each empty: what stands on them is another's to lay (planos/vitrine.md §3, the group «corte»). The bench: arte/nobre/LEIA.md.
#   NOBRE_RASCUNHO=/tmp/x VENV/bin/python arte/nobre/povos/egipcio_festa.py festa_harpa [festa_cadeira festa_jarros festa_aparador festa_loica] [ver] [tinta]
#   … pacote      writes js/nobre-egipcio-corte.js («mais»: only its list of the group's other files)
# What is painted is a drawing in metres (relevo.Folha) read at the painter's table by the place on the piece (lida), never by the uv.
import math, os, sys
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(AQUI), AQUI]
import forma as f, tinta as t, relevo as rv, motivos as mo
from atelie import Atelie
from cores import EGIPCIO as K
from scipy import ndimage as nd
from forma import Peca, TAU, mat, rot_x, rot_y, rot_z, v3, u, tira, corta

A = Atelie('egipcio', grupo='corte', herois=('festa_harpa',), Q=dict(festa_harpa=dict(a=70, n=78, o=70), festa_cadeira=dict(a=56, n=48, o=60), festa_jarros=dict(a=56, n=46, o=58), festa_aparador=dict(a=58, n=50, o=60), festa_loica=dict(a=54, n=46, o=56)), relevo=dict(festa_harpa=.15, festa_cadeira=.4, festa_jarros=.45, festa_aparador=.45, festa_loica=.4))
feito, assado, guarda = A.feito, A.assado, A.guarda
AZUL, GESSO, VERM, OURO, TURQ, OCRE, VERDE, PRETO, EBANO, OSSO = (K[k] for k in ('azul', 'gesso', 'vermelho', 'ouro', 'turquesa', 'ocre', 'verde', 'preto', 'ebano', 'marfim'))
CEU, UVA, UVA2 = '#4f7fb0', '#2b2140', '#54406e'          # (the pale blue of the potters; the grape and the light on it)
Q90 = math.pi / 2; P_ = f.passo
T4 = lambda x, y, z, r=0.0, rx=0.0, rz=0.0: mat(rot_y(r) @ rot_x(rx) @ rot_z(rz), (x, y, z)); D4 = lambda *k: np.diag([*k, 1.0]); ES = f.ESPELHO
E = lambda c, r, k=0.0, R=None: u(f.Ellipsoid(v3(*c), r, R), k)
TB = lambda p, r, k=0.0, **q: u(f.Tubo(p, r, **q), k)
C_ = lambda a, b, ra, rb, k=0.0: u(f.RoundCone(v3(*a), v3(*b), ra, rb), k)


# ------------------------------ the pen ------------------------------
def pet(L, w, x=0., y=0., g=0., cheia=.5, n=14, ponta=1.0):
    """A pointed petal's outline from its root (x, y), L long, w wide, turned g (0: up, growing to the right)."""
    s = np.linspace(0, 1, n); k = math.log(.5) / math.log(cheia); la = w / 2 * np.sin(math.pi * s ** k) ** ponta; la[0] = w * .10; q = np.concatenate([np.stack([la, s * L], 1), np.stack([-la, s * L], 1)[::-1]]); c, d = math.cos(g), math.sin(g); return np.stack([x + q[:, 0] * c + q[:, 1] * d, y - q[:, 0] * d + q[:, 1] * c], 1)
def pol(c, p, q): c.drawPath(mo.via(q, True), p)
def lin_(c, p, q, w): c.drawPath(mo.fita(np.asarray(q, float), w if np.ndim(w) else [w, w], (1, 1)), p)
def soma(F, m, cor, alto=.0014, larg=.004, jeito='redondo', asp=.62, k=.97, metal=None): F.poe(m, alto, jeito, larg, 'soma'); F.pinta(m, cor, k, asp, metal); return F
def dour(F, m, alto=.0012, larg=.002): return soma(F, m, OURO, alto, larg, 'redondo', .30, 1, 1)
def contorno(F, m, w=.0011, cor=PRETO, k=.75): F.pinta(np.clip((F.dist(m, teto=w * 3) < w) * m, 0, 1), cor, k); return F      # (the painter's last line, dark, inside the shape)


def lotos(F, flores, e=1.0, cores=(GESSO, AZUL, VERDE), linha=True, dentro=1.0):
    """Lotus in flower, [(x, y, R, g)]: cream petals behind, blue ones before them, two green sepals, the cup."""
    for angs, L, w, cor, al in (((-1.02, 1.02, -.50, .50), .92, .20, cores[0], .0010), ((-.76, .76, -.25, .25), .98, .215, cores[1], .0015), ((0,), 1.02, .225, cores[1], .0019), ((-1.22, 1.22), .84, .185, cores[2], .0021)):
        m = F.mascara(lambda c, p: [pol(c, p, pet(L * R, w * R, x, y, g + a, .56)) for x, y, R, g in flores for a in angs]) * dentro; soma(F, m, cor, al * e, .005 * e)
        if linha:
            for a in angs: contorno(F, F.mascara(lambda c, p: [pol(c, p, pet(L * R, w * R, x, y, g + a, .56)) for x, y, R, g in flores]) * dentro, .0009, EBANO, .6)
    soma(F, F.mascara(lambda c, p: [pol(c, p, pet(.30 * R, .24 * R, x - math.sin(g) * .10 * R, y - math.cos(g) * .10 * R, g, .45)) for x, y, R, g in flores]) * dentro, cores[2], .0024 * e, .004)


def botoes(F, bs, e=1.0, cores=(GESSO, AZUL, VERDE), dentro=1.0):
    """Buds [(x, y, R, g)]."""
    soma(F, F.mascara(lambda c, p: [pol(c, p, pet(R, .36 * R, x, y, g, .42)) for x, y, R, g in bs]) * dentro, cores[1], .0016 * e, .005); soma(F, F.mascara(lambda c, p: [pol(c, p, pet(.92 * R, .12 * R, x, y, g, .5)) for x, y, R, g in bs]) * dentro, cores[0], .0006 * e, .002)
    soma(F, F.mascara(lambda c, p: [pol(c, p, pet(.74 * R, .17 * R, x, y, g + s * .20, .4)) for x, y, R, g in bs for s in (-1, 1)]) * dentro, cores[2], .0013 * e, .003)


def folha_vide(R, x, y, g):
    """A vine leaf: five lobes, a notch at the stalk."""
    a = np.linspace(-math.pi * .92, math.pi * .92, 66); r = R * (.60 + .30 * np.abs(np.cos(a * 1.25)) ** 1.4 + .13 * np.cos(a)) * (1 - .55 * np.exp(-((np.abs(a) - math.pi) / .5) ** 2)) * (1 + .045 * np.sin(a * 17)); return np.stack([x + r * np.sin(a + g), y + r * np.cos(a + g)], 1)


def parra(F, folhas, cachos, ramos, e=1.0, seed=3):
    """The vine: canes [(points, width)], leaves [(x, y, R, g)], bunches [(x, y of the top, h)] of round grapes heavy above, one at the foot."""
    soma(F, F.mascara(lambda c, p: [lin_(c, p, q, w) for q, w in ramos]), '#7a4a26', .0014 * e, .004); m = F.mascara(lambda c, p: [pol(c, p, folha_vide(*q[2:3], q[0], q[1], q[3])) for q in folhas]); soma(F, m, '#4c8a4a', .0014 * e, .005); contorno(F, m, .0010, '#1d3a24', .7)
    F.pinta(F.mascara(lambda c, p: [lin_(c, p, [(x, y), (x + R * .72 * math.sin(g + a), y + R * .72 * math.cos(g + a))], [R * .035, R * .012]) for x, y, R, g in folhas for a in (-1.9, -1.0, 0, 1.0, 1.9)]), '#a9c98a', .85); rs = np.random.default_rng(seed); us = [[], []]
    for x, y, h in cachos:
        r = h * .078; n = 8
        for j in range(n):
            k = max(1, int(round(4.6 * math.sin(math.pi * min(1, (j + 1.9) / (n + 1.6))) ** .8 * (1 - .45 * j / n)))); [us[(i + j) % 2].append((x + (i - (k - 1) / 2) * r * 1.72 + rs.uniform(-.12, .12) * r, y - r - j * r * 1.52, r * rs.uniform(.94, 1.08))) for i in range(k)]
    for l, q in enumerate(us): m = F.mascara(lambda c, p: [mo.disco(c, p, *b) for b in q]); soma(F, m, (UVA, '#362a52')[l], (.0022 + .0008 * l) * e, .005, 'redondo', .38); contorno(F, m, .0006, '#120d1c', .6)
    F.pinta(F.mascara(lambda c, p: [mo.oval(c, p, a - r * .28, b + r * .34, r * .26, r * .17, .6) for q in us for a, b, r in q]), '#9a86b4', .8)


def blocos(F, x0, x1, y0, y1, n, cores=(AZUL, OSSO, VERDE, OSSO, VERM, OSSO), alto=.0011, vert=False):
    """The border of every Egyptian thing: long stones with a pale one between; never two alike side by side."""
    L = (y1 - y0 if vert else x1 - x0) / n
    for k in range(len(cores)): soma(F, F.mascara(lambda c, p: [(mo.ret(c, p, x0, y0 + (i + .07) * L, x1, y0 + (i + .93) * L) if vert else mo.ret(c, p, x0 + (i + .07) * L, y0, x0 + (i + .93) * L, y1)) for i in range(k, n, len(cores))]), cores[k], alto, .0018, 'chanfro', .45)


def mao(F, seed=1, k=.18):
    """The painter's hand: the tone uneven in every colour, thin on the edges, deep in the hollows."""
    n = rv.ruido(F.ny, F.nx, .05 * F.px, seed, 4, wx=F.em_x, wy=False); g = rv.ruido(F.ny, F.nx, .005 * F.px, seed + 3, 2, wx=F.em_x, wy=False); F.c *= np.clip(1 + k * n + .07 * g, .4, 1.6)[..., None]; F.r = np.clip(F.r + .06 * n + .03 * g, .06, 1); F.z += g * .00006; F.c *= (1 - .55 * F.fundos(.006))[..., None]; q = F.quinas(.003) * .35 * (n > -.1); F.c += (np.minimum(F.c * 1.5, 1) - F.c) * q[..., None]; return F


def lida(F, x, y, volta=False):
    """The drawing read at (x, y) metres → a painter's layer (colour, roughness, metal, height); volta: it closes on itself along x."""
    x, y = np.asarray(x, np.float32), np.asarray(y, np.float32); X, Y = x * F.px - .5, np.clip((F.h - y) * F.py - .5, 0, F.ny - 1); X = np.mod(X, F.nx) if volta else np.clip(X, 0, F.nx - 1); q = lambda I: nd.map_coordinates(I, [Y.ravel(), X.ravel()], order=1, mode='grid-wrap' if volta else 'nearest').reshape(x.shape).astype(np.float32)
    return np.stack([q(F.c[..., k]) for k in range(3)], -1), q(F.r), (q(F.m) > .5).astype(np.float32), q(F.z)


# ------------------------------ matters ------------------------------
def lenho(T, eixo, clara='#7d4a29', escura='#341a0d', esc=.0065, rug=.40, s=0, fundo=1.0):
    """Oiled wood seen from half a metre: narrow rings, open pores and the long fibre cut in the relief, not only in the colour."""
    c, r, m, h = t.madeira(T, eixo, clara, escura, esc, rug, s, .5); e = np.asarray(eixo, np.float32); e = e / np.linalg.norm(e); al = (T.P * e).sum(-1, keepdims=True); L = T.P - al * e; fi = t.ruido(L + al * e / np.float32(34), .0016, s + 9, 1); la = t.ruido(L + al * e / np.float32(12), .010, s + 11, 2); return c * (1 + (fi[..., None] - .5) * .34) * (1 + (la[..., None] - .5) * .22), r + .10 * (fi - .5), 0.0, h * np.float32(1.3) + (fi - .5) * np.float32(.00026 * fundo)
def terra(T, cor, rug=.72, gasto=.25, sob='#d9cdb5', s=0):
    """The earth paint of the table (tinta.tinta_terra), its noises made once for a whole piece: a border has six colours and five bands."""
    if not hasattr(T, 'terra_'): P = T.P; b = t.ruido(P, .006, 1, 1, estica=((1, .2, 0), 9)); T.terra_ = t.ruido(P, .06, 0, 4), b, T.aresta * 1.2 + P_(.72, .8, t.ruido(P, .03, 2, 4)) * .8, t.ruido(P, .2, 3, 2)
    n, b, w, q = T.terra_; k = P_(.35, .6, np.clip(w, 0, 1) * P_(.35, .65, q + gasto - .25) * min(1, gasto * 3)); c = t.lin(cor) * (1 + (n[..., None] - .5) * .5) * (1 + (b[..., None] - .5) * .16); return t.mist(c, t.lin(sob) * (.8 + .4 * n[..., None]), k), rug + .1 * (n - .5) + .05 * k, 0.0, (1 - k) * np.float32(.00025) + (b - .5) * np.float32(.0001)
def lisa(cor, r, P): return (t.lin(cor) * np.ones_like(P), r, 0.0, 0.0)


# ------------------------------ shapes this bench adds ------------------------------
def liso_(*ini, meio=(), fim=()):
    """A turned shape with one flowing line between its foot and its lip: → (dense, corners); the corners are the line's own points."""
    m = np.array(meio, float); a = f.perfil(*ini, h=.0006)[0] if len(ini) > 1 else np.zeros((0, 2)); return np.concatenate([a[:-1], f.reparte(f.suave(m, 400), 340), f.reparte(np.array([meio[-1], *fim], float), 60)[1:]]), np.concatenate([np.array([p[1:3] for p in ini[:2]], float), m, np.array(fim, float)])


def longe(C, n, tol=.0045, quina=42, folga=.004):
    """forma.torno_leve for the far level: n steps round, of the profile only the rows that keep its shape within tol, each with the light one's own uv; no little end caps."""
    p = np.asarray(C, float); a = np.linspace(0, TAU, n + 1); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); t_ = f.nrm(np.diff(p, axis=0)); out = []; i0 = off = 0
    for k in [i for i in range(1, len(p) - 1) if math.degrees(math.acos(np.clip(t_[i - 1] @ t_[i], -1, 1))) > quina] + [len(p) - 1]:
        ks = i0 + np.array(f.poucos(p[i0:k + 1], tol)); q = p[ks]
        if not (np.ptp(q[:, 1]) < 1e-4 and q[:, 0].min() < .002 and q[:, 0].max() < .05): U, V = np.meshgrid(a * p[:, 0].max(), s[ks] + off, indexing='ij'); g = f.limpa(f.grade(np.stack([np.outer(np.sin(a), q[:, 0]), np.broadcast_to(q[:, 1], U.shape), np.outer(np.cos(a), q[:, 0])], -1), uv=np.stack([U, V], -1))); g.F = g.tri(); T = g.V[g.F]; m = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); d = p[k] - p[i0]; g.F = g.F if (m * np.stack([np.sin(b := np.arctan2(T[..., 0].mean(1), T[..., 2].mean(1))) * d[1], 0 * b - d[0], np.cos(b) * d[1]], 1)).sum() > 0 else g.F[:, ::-1]; out.append(f.fecha_normais(g, 60))
        i0 = k; off += folga
    return f.junta(*out)


def cil(prof, n, nf, rel=None, alto=96, h=.0012, tol=.0045, **k):
    """A turned piece and its light one, and its far one with nf sides on the same picture: → (high, light, far)."""
    D, C = prof if isinstance(prof, tuple) else f.perfil(*prof, h=h); return f.torno(D, alto, rel), f.torno_leve(C, n, **k), longe(C, nf, tol, **k)
def poe(L, nome, cil_, vezes=None, **k): a, l, lo = cil_; q = Peca(nome, a, l, vezes, **k); L.append(q.de_longe(lo) if lo is not None else q); return q
def fica(L, *nomes, so=None):
    """These pieces stay in the far level (a decimation takes the thinnest first: a rack without its slats is three jars in the air); so: only the faces that look along an axis, or a petal in two triangles."""
    for q in L:
        if q.nome not in nomes: continue
        m = q.leve; T = m.tri()
        if so == 'petala': U = m.uv; y1 = U[:, 1].max(); x1 = np.abs(U[:, 0]).max(); i = [int(np.hypot(U[:, 0] - a, U[:, 1] - b).argmin()) for a, b in ((0, 0), (x1, .60 * y1), (0, y1), (-x1, .60 * y1))]; T = np.array([(i[0], i[1], i[3]), (i[1], i[2], i[3])]); c = np.cross(m.V[T[0, 1]] - m.V[T[0, 0]], m.V[T[0, 2]] - m.V[T[0, 0]]); T = T if c @ m.N[i[1]] > 0 else T[:, ::-1]
        elif so is not None: n = f.nrm(np.cross(m.V[T[:, 1]] - m.V[T[:, 0]], m.V[T[:, 2]] - m.V[T[:, 0]])); T = T[np.abs(n[:, so]) > .8]
        k = np.unique(T); z = np.zeros(len(m.V), int); z[k] = np.arange(len(k)); q.de_longe(f.Malha(m.V[k], z[T], uv=m.uv[k], N=m.N[k]))


def entre(a, b, L0, r=1.0):
    """The frame that lays a rod modelled from y 0 to L0 between two points."""
    a, b = v3(*a), v3(*b); d = b - a; L = np.linalg.norm(d); y = d / L; x = f.nrm(np.cross(y, [0, 0, 1]) if abs(y[2]) < .9 else np.cross(y, [1, 0, 0])); z = np.cross(x, y); return mat(np.stack([x * r, y * L / L0, z * r], 1), a)
def tabua(L, nome, w, h, d, vezes=None, r=.003, rel=None, passo_=.005, faces='xXyYzZ', biz=False, **k):
    k.setdefault('gaiola', .006); q = Peca(nome, f.caixa_alta(w, h, d, r, passo_, rel), f.caixa(w, h, d, r if biz else 0, faces=faces), vezes, **k); L.append(q); return q
def fecha0(m, ang=60):
    """A half shape's normals: at the plane x = 0, where its other half meets it, they lie in the plane."""
    m = f.fecha_normais(m, ang); k = np.abs(m.V[:, 0]) < 1e-6; m.N[k, 0] = 0; m.N = f.nrm(m.N); return m


def petala3(L, w, curva, r0=None, esp=.0016, n=(34, 15), cheia=.52, concha=.10):
    """A petal in the round, hung from (0, curva(0)) along a line in the plane x = 0 (curva(t) → (y, z)): its rim thin, its middle hollow, a rib; r0(t):
    the radius of what it lies round. → (high, light), one side."""
    def faz(nt, ns, det):
        s, x = (np.linspace(0, 1, nt) if det else np.array([0, .28, .60, .86, 1.])), np.linspace(-1, 1, ns); C = np.array([curva(q) for q in s]); tt = f.nrm(np.gradient(C, axis=0)); nn = np.stack([-tt[:, 1], tt[:, 0]], 1); nn = nn * np.sign(nn[:, 1].mean() + 1e-9); k = math.log(.5) / math.log(cheia); la = w / 2 * np.maximum(np.sin(math.pi * np.clip(s, 0, 1) ** k) ** .62, .30 * (1 - s) ** 2) * (1 if det else 1.06); S, X = np.meshgrid(s, x, indexing='ij'); xx = X * la[:, None]; r = np.broadcast_to(np.asarray(r0(s) if r0 else 1e3, float), s.shape)[:, None]
        z = (concha * w * X ** 2 * (la[:, None] / la.max()) + (.10 * w * np.exp(-(X / .11) ** 2) * (1 - S) ** .6 + .02 * w * np.cos(X * 14) * (1 - X ** 2) if det else 0)) + esp; P = np.stack([xx, C[:, :1] + nn[:, :1] * z, C[:, 1:] + nn[:, 1:] * z - xx ** 2 / (2 * r)], -1); m = f.limpa(f.grade(P, uv=np.stack([X * w / 2, S * L], -1), A=dict(pt=S.ravel()))); m.F = m.tri(); m.F = m.F[:, ::-1] if (m.normais()[:, 2].mean() + m.normais()[:, 1].mean() * .2) < 0 else m.F; return m
    return faz(*n, True), f.fecha_normais(f.Malha((q := faz(5, 3, False)).V, q.F, uv=q.uv), 80)


def coxim(w, d, h, seed=0, tri=(15, 14), fundo=.012):
    """A woollen cushion, its seam at y 0, its corners ears, drawn in creases along the seam and pressed where one sits. → (high, light)."""
    def lado(nx, nz, sg, det):
        a, b = (np.sin(np.linspace(-1, 1, n) * Q90) for n in (nx, nz)); X, Z = np.meshgrid(a, b, indexing='ij'); y = ((1 - np.abs(X) ** 4.5) * (1 - np.abs(Z) ** 4.5)).clip(0) ** .52 * h / 2; x = X * w / 2 * (1 - .05 * (1 - Z * Z)); z = Z * d / 2 * (1 - .045 * (1 - X * X)); bo = np.minimum((1 - np.abs(X)) * w, (1 - np.abs(Z)) * d) / 2
        if sg > 0: y = y - fundo * np.exp(-((x / (w * .30)) ** 2 + ((z + .01) / (d * .30)) ** 2) ** 1.4) * P_(0, .04, bo)
        if det:
            q = np.where(np.abs(Z) > np.abs(X), x * 150 + 2.4 * np.sin(z * 34 + x * 21 + seed), z * 160 + 2.4 * np.sin(x * 31 + z * 17 + seed)); y = y + .0072 * np.sin(q) * (.6 + .4 * np.sin(q * .31 + 1)) * P_(0, .008, bo) * np.exp(-bo / .034); y = y + .0022 * np.sin(x * 30 + 2 * np.sin(z * 17 + seed)) * np.sin(z * 25 + 1) * P_(.01, .06, bo); g = np.hypot(x / w, z / d); y = y + .0016 * np.cos(np.arctan2(z, x) * 9 + 14 * g) * np.exp(-((g - .33) / .10) ** 2) * (sg > 0)
        return f.grade(np.stack([x, sg * np.maximum(y, .0), z], -1), vira=sg > 0, uv=np.stack([x * sg, -z], -1) + [w / 2, d / 2], A=dict(borda=np.exp(-(bo / .004) ** 2).ravel()))
    return f.junta(lado(230, 220, 1, 1), lado(200, 190, -1, 1)), f.junta(f.fecha_normais(f.Malha((q := lado(tri[0], tri[1], 1, 0)).V, q.tri(), uv=q.uv), 85), f.fecha_normais(f.Malha((q := lado(7, 7, -1, 0)).V, q.tri(), uv=q.uv + [w + .02, 0]), 85))


def cordel(w, d, r, seg, seg_l=36):
    """The twisted cord sewn along a cushion's seam. → (high, light)."""
    def L(n): a = np.linspace(0, TAU, n, endpoint=False) + TAU / n / 2; c, s = np.cos(a), np.sin(a); k = (np.abs(c) ** 13 + np.abs(s) ** 13) ** (-1 / 13); X, Z = c * k, s * k; return np.stack([X * w / 2 * (1 - .05 * (1 - Z * Z)), 0 * a, Z * d / 2 * (1 - .045 * (1 - X * X))], 1)
    a = f.varre(f.redonda(14, r), L(seg), fecha=True, up=(0, 1, 0), relevo=lambda U, V: .30 * r * np.sin(U * 900 + V / r)); l = f.varre(f.redonda(4, r * 1.05), L(seg_l), fecha=True, up=(0, 1, 0)); return a, f.fecha_normais(f.abre(f.Malha(l.V, l.tri()), 60), 100)


# ------------------------------ the guest's chair ------------------------------
def pata(tras, h=.0013):
    """A lion's leg of the chair, .375 tall over its drum (.045), the paw to +Z: the fore one a straight column of bone and tendon, the hind one
    bent at its hock. → Malha (garra: the claws)."""
    if not tras:
        P = [TB([(0, .392, -.004), (0, .335, -.002), (0, .270, .003), (0, .200, .004), (0, .150, .003), (0, .118, .006), (0, .092, .012)], [.0375, .0350, .0290, .0215, .0185, .0200, .0185], 0)]
        P += [E((0, .335, -.018), (.0275, .060, .0260), .018), C_((0, .312, -.034), (0, .285, -.032), .0120, .0070, .016), E((0, .121, -.013), (.0095, .0100, .0080), .008)]
        for s in (1, -1): P += [TB([(.020 * s, .350, .014), (.0215 * s, .285, .018), (.0130 * s, .205, .019), (.0100 * s, .140, .019)], [.0075, .0085, .0050, .0040], .010), TB([(.0060 * s, .200, .0215), (.0060 * s, .150, .0215), (.0090 * s, .100, .028)], [.0030, .0032, .0030], .006), tira(f.Tubo([(.030 * s, .345, .004), (.0285 * s, .285, .004), (.0190 * s, .215, .003)], [.002, .0042, .002]), .012)]
    else:
        P = [E((0, .365, .006), (.0365, .070, .0520), 0, rot_x(-.12)), TB([(0, .350, .010), (0, .300, .010), (0, .255, -.008), (0, .215, -.030)], [.0350, .0305, .0235, .0165], .020), TB([(0, .218, -.032), (0, .170, -.022), (0, .125, -.006), (0, .092, .010)], [.0170, .0155, .0170, .0180], .010), C_((0, .222, -.040), (0, .206, -.047), .0105, .0090, .010), TB([(0, .300, -.034), (0, .255, -.038), (0, .222, -.044)], [.0085, .0050, .0060], .012)]
        for s in (1, -1): P += [TB([(.0240 * s, .335, .036), (.0215 * s, .285, .022), (.0125 * s, .235, -.012)], [.0070, .0080, .0040], .011), TB([(.0065 * s, .200, -.012), (.0065 * s, .150, .004), (.0090 * s, .100, .025)], [.0030, .0032, .0030], .006), tira(f.Tubo([(.0330 * s, .345, .012), (.0290 * s, .290, .000), (.0180 * s, .240, -.020)], [.002, .0042, .002]), .012)]
    P += [E((0, .0785, .020), (.0300, .0210, .0330), .014)]; gar = []
    for k in (-1.5, -.5, .5, 1.5):  # (a toe: the knuckle high, the last joint down, the pad under it, the claw out of its sheath)
        x = k * .0148; z = .034 + (.0105 if abs(k) < 1 else 0); g = k * .10; dx = lambda q: x + g * q
        P += [C_((dx(-.012), .084, z - .012), (dx(.008), .0790, z + .008), .0098, .0088, .006), E((dx(.016), .0655, z + .0145), (.0084, .0098, .0105), .0035), E((dx(.006), .0560, z + .003), (.0085, .0080, .0130), .004)]; q = [C_((dx(.022), .0690, z + .0205), (dx(.026), .0575, z + .0265), .0040, .0012, .0010)]; gar += q; P += q
    for k in (-1, 0, 1): x = k * .0148; P += [tira(f.Tubo([(x, .101, .024), (x * 1.04, .0890, .044), (x * 1.08, .0690, .066), (x * 1.08, .050, .066)], [.0008, .0014, .0016, .0014]), .0030)]
    P += [E((-.0265, .098, .002), (.0052, .0100, .0060), .004)]; P += [corta(f.Plane(v3(0, .3755, 0), v3(0, 1, 0), ((-.09, 0, -.12), (.09, .46, .12))), .0)]
    m = f.barro(P, h, it=2, pad=.01); V = m.V; an = np.abs(np.arctan2(V[:, 0], V[:, 2])); d = np.zeros(len(V)); y1 = .352
    for i in range(3): yy = y1 - i * .026 - (.020 if tras else .0); q = V[:, 1] - yy + .030 * np.clip((an - .9) / 1.8, 0, 1) ** 1.3 - .012 * np.sin(np.clip((an - .7) / 1.2, 0, 1) * math.pi); d += .0014 * np.exp(-(q / .0021) ** 2) * P_(.75, 1.05, an) * P_(2.95, 2.6, an)      # (the mane's flames on the thigh: three combed cuts)
    m = m.desloca(-d); return m.marca(garra=f.perto(gar, V, .0010))


CW, CD, CB = .205, .200, .155       # (the legs' middles: x, fore z, hind z behind: −CD − …)
INC = math.atan2(.100, .50)         # (how far the back leans)
def encosto(w=.470, h=.500):
    """The back's front: a night pool of lotus on the wood, in its border of coloured stones."""
    F = rv.Folha(w, h, 1500, 1, em_x=False, seed=5, cor='#5a3019', asp=.42); b = .0185; q0 = .014
    for a0, a1, lado in (((q0, q0), (w - q0, q0 + b), 0), ((q0, h - q0 - b), (w - q0, h - q0), 0), ((q0, q0 + b), (q0 + b, h - q0 - b), 1), ((w - q0 - b, q0 + b), (w - q0, h - q0 - b), 1)): blocos(F, a0[0], a1[0], a0[1], a1[1], 24 if not lado else 24, (AZUL, OSSO, VERDE, OSSO, VERM, OSSO), .0009, bool(lado))
    dour(F, F.mascara(lambda c, p: [c.drawRect(rv.skia.Rect.MakeLTRB(e, e, w - e, h - e), rv.traco(.0024, 'square', 'miter')) for e in (q0 - .0028, q0 + b + .0024)]), .0011, .0012)
    i0 = q0 + b + .0050; campo = F.mascara(lambda c, p: mo.ret(c, p, i0, i0, w - i0, h - i0)); F.pinta(campo, '#173a48', 1, .50); F.z -= campo * .0010
    ag = F.mascara(lambda c, p: mo.ret(c, p, i0, i0, w - i0, i0 + .058)); F.pinta(ag, TURQ, .95, .45); soma(F, F.mascara(lambda c, p: [lin_(c, p, [(x, i0 + .010 + .0125 * k + .0030 * math.sin(x * 260 + k * 2)) for x in np.linspace(i0, w - i0, 120)], .0020) for k in range(4)]), GESSO, .0006, .001)
    cx = w / 2; y0 = i0 + .046; H = [(0, .262, .100, 0), (.106, .182, .078, .34), (-.106, .182, .078, -.34)]; B = [(.050, .188, .046, .16), (-.050, .188, .046, -.16), (.150, .100, .040, .55), (-.150, .100, .040, -.55)]
    st = lambda x, y: mo.bez((cx + x * .10, y0 - .01), (cx + x * .22, y0 + y * .42), (cx + x * .80, y0 + y * .55), (cx + x, y0 + y), 24); soma(F, F.mascara(lambda c, p: [lin_(c, p, st(x, y), [.0056, .0044]) for x, y, *_ in H + B]), '#5f9a5c', .0012, .0024)
    lf = lambda c, p, x, y, a, b_: c.drawArc(rv.skia.Rect.MakeLTRB(x - a, y - b_, x + a, y + b_), 200, 320, True, p); fl = [(cx + x, y0 + y, a, a * .34) for x, y, a in ((-.128, .006, .036), (.128, .006, .036), (-.062, -.012, .030), (.066, -.014, .030), (0, .014, .026))]; m = F.mascara(lambda c, p: [lf(c, p, *q) for q in fl]); soma(F, m, '#4c8a4a', .0012, .004); contorno(F, m, .0010, '#1d3a24', .7)
    botoes(F, [(cx + x, y0 + y, R * 1.25, g) for x, y, R, g in B]); lotos(F, [(cx + x, y0 + y, R, g) for x, y, R, g in H]); dour(F, F.mascara(lambda c, p: [estrela(c, p, x, y, .0085, .1) for x, y in ((cx - .150, .400), (cx + .150, .400), (cx - .115, .442), (cx + .115, .442), (cx - .070, .418), (cx + .070, .418), (cx - .172, .352), (cx + .172, .352))]), .0010, .0016); return mao(F, 6, .16)
def estrela(c, p, x, y, R, g=0.0): pol(c, p, [(x + R * (1 if i % 2 == 0 else .36) * math.sin(TAU * i / 10 + g), y + R * (1 if i % 2 == 0 else .36) * math.cos(TAU * i / 10 + g)) for i in range(10)])


def pano_coxim(w, d):
    """The cushion's cloth: blue-green wool, a border of teeth, a net of small lotus seen from above."""
    F = rv.Folha(w, d, 1100, 1, em_x=False, seed=8, cor='#1f4a55', asp=.92); g = .050; nx, nz = int((w - .10) / g), int((d - .10) / g); ax, az = (w - .10) / nx, (d - .10) / nz; no = [(.05 + ax * (i + .5), .05 + az * (j + .5)) for i in range(nx) for j in range(nz)]
    F.pinta(F.mascara(lambda c, p: [c.drawRect(rv.skia.Rect.MakeLTRB(e, e, w - e, d - e), rv.traco(q, 'square', 'miter')) for e, q in ((.028, .0050), (.044, .0026))]), '#d9c48c', .95); F.pinta(F.mascara(lambda c, p: [pol(c, p, [(x - .006, .0305), (x + .006, .0305), (x, .0425)]) for x in np.arange(.040, w - .035, .0125)] + [pol(c, p, [(x - .006, d - .0305), (x + .006, d - .0305), (x, d - .0425)]) for x in np.arange(.040, w - .035, .0125)] + [pol(c, p, [(.0305, y - .006), (.0305, y + .006), (.0425, y)]) for y in np.arange(.044, d - .035, .0125)] + [pol(c, p, [(w - .0305, y - .006), (w - .0305, y + .006), (w - .0425, y)]) for y in np.arange(.044, d - .035, .0125)]), '#a4452c', .95)
    F.pinta(F.mascara(lambda c, p: [pol(c, p, pet(.0185, .0088, x, y, TAU * k / 8, .55)) for x, y in no for k in range(8)]), '#e3d6b4', .95); F.pinta(F.mascara(lambda c, p: [mo.disco(c, p, x, y, .0052) for x, y in no]), '#a4452c', 1); F.pinta(F.mascara(lambda c, p: [pol(c, p, [(x + ax / 2 - .0055, y + az / 2), (x + ax / 2, y + az / 2 + .0055), (x + ax / 2 + .0055, y + az / 2), (x + ax / 2, y + az / 2 - .0055)]) for x, y in no if x + ax < w - .05 and y + az < d - .05]), '#d9a441', .95)
    X = (np.arange(F.nx) + .5) / F.px; Y = (F.ny - .5 - np.arange(F.ny)) / F.py; fx, fy = X / .0024, Y / .0024; w_ = .5 + .5 * np.cos((fx[None] + np.floor(fy)[:, None]) * math.pi) * 1.0; ri = np.abs(np.sin(fy * math.pi))[:, None]; te = (w_ * .6 + .4 * ri).astype(np.float32); F.z += te * .00042; F.c *= (.80 + .34 * te)[..., None]; n = rv.ruido(F.ny, F.nx, .06 * F.px, 9, 4, wx=False, wy=False); F.c *= (1 + .16 * n)[..., None]; return F


def _cadeira(tam):
    c, m_ = [], []; ad = lambda *a, **k: poe(c, *a, modelo='cadeira-leao', **k); tb = lambda *a, **k: tabua(c, *a, modelo='cadeira-leao', **k)
    fr = [T4(CW, 0, CD - .010), ES @ T4(CW, 0, CD - .010)]; tr = [T4(CW, 0, -CD - .010), ES @ T4(CW, 0, -CD - .010)]
    for nome, tz, vz in (('mao', False, fr), ('pe', True, tr)): h = pata(tz, .0013 if tam > 600 else .0020); l = f.leve_de(h, 500, .0019, angulo=64, peso=lambda V: np.where(V[:, 1] < .112, .22, 1.0)); ad(nome, (h, l, None), vz, id=1, gaiola=.005, peso=1.15)
    Pd = f.perfil(('p', .001, 0), ('p', .0285, 0), ('r', .0315, .0095, .4, 2), ('p', .0290, .0105), ('r', .0325, .0200, .4, 2), ('p', .0300, .0210), ('r', .0335, .0305, .4, 2), ('p', .0310, .0315), ('r', .0350, .0430, .4, 2), ('p', .034, .0455), ('p', .001, .0455), h=.0007); Cd = np.array([(.0300, 0), (.0328, .020), (.0352, .0415), (.034, .0455), (.001, .0455)]); ad('tambor', cil((Pd[0], Cd), 14, 7, None, 160), [M @ mat(t=(0, 0, .024)) @ D4(1.06, 1, 1.22) for M in fr + tr], id=2, gaiola=.004)
    # the seat's rails, the woven cords between them, the cushion
    r = .0035; tb('frente', .500, .046, .034, [T4(0, .3965, .2425), T4(0, .3965, -.2425, math.pi)], r=r, biz=True, id=3, passo_=.004); tb('lado', .4510, .046, .034, [T4(.2330, .3965, 0, Q90), T4(-.2330, .3965, 0, -Q90)], r=r, biz=True, id=4, passo_=.004)
    def tr_(X, Y): a, b = X / .0125, Y / .0125; k = (np.floor(a) + np.floor(b)) % 4; ca, cb = (a % 1) - .5, (b % 1) - .5; s = np.where(k < 2, np.sqrt(np.clip(1 - (ca / .47) ** 2, 0, 1)), np.sqrt(np.clip(1 - (cb / .47) ** 2, 0, 1))); return .0032 * s - .006 * ((X / .215) ** 2 < 1) * (1 - (X / .215) ** 2) * (1 - (Y / .235) ** 2).clip(0), dict(fio=(k < 2).astype(float))
    tr1 = f.placa(.436, .456, 330, 340, tr_).r(rot_x(-Q90)); tl = f.placa(.436, .456, 5, 5, lambda X, Y: -.006 * (1 - (X / .215) ** 2).clip(0) * (1 - (Y / .235) ** 2).clip(0) + .002).r(rot_x(-Q90)); ad('trama', (tr1, f.fecha_normais(tl, 80), None), [T4(0, .4080, 0), T4(0, .4060, 0, 0, math.pi)], id=5, gaiola=.008, peso=.55, sombra=False)
    a, l = coxim(.430, .355, .062, 2, (17, 15)); ad('coxim', (a, l, None), [T4(0, .4350, .050)], id=6, gaiola=.014, peso=.95); a, l = cordel(.430, .355, .0044, 640, 28); ad('cordel', (a, l, None), [T4(0, .4350, .050)], id=7, gaiola=.004, peso=.8)
    # the back: the slanting board, its rolled top rail, the three struts behind it, the bent knees at its sides
    Mb = mat(rot_x(-INC), (0, .4190, -.1300)); tb('encosto', .470, .500, .020, [Mb @ mat(t=(0, .250, 0))], r=.004, biz=True, id=8, passo_=.004, peso=1.15)
    a = np.linspace(0, TAU, 60, endpoint=False); rolo = f.perfil(('p', .001, 0), ('p', .0165, 0), ('r', .0165, .012, .4, 2), ('p', .0148, .0135), ('p', .0148, .2475), h=.0012); ad('rolo', cil(rolo, 14, 7, None, 180), [Mb @ mat(rot_z(s * Q90), (s * .2475, .5055, -.002)) for s in (1, -1)], id=9, gaiola=.004)
    zb = -.2510; tb('esteio', .026, .490, .016, [T4(x, .4190 + .245, zb) for x in (-.170, 0, .170)], r=.003, id=10, passo_=.004, faces='xXzZ', peso=.8)
    Ck = f.suave([(0, 0, .012), (0, .004, -.040), (0, .030, -.094), (0, .090, -.122), (0, .160, -.138)], 120); es = lambda n: np.interp(np.linspace(0, 1, n), [0, .10, .5, .9, 1], [.5, .85, 1.15, .85, .4])[:, None] * [1, 1]; sc = lambda n, k=1: np.stack([.0085 * k * np.sign(np.cos(q := np.arange(n) * TAU / n + TAU / n / 2)) * np.abs(np.cos(q)) ** .6, .0125 * k * np.sign(np.sin(q)) * np.abs(np.sin(q)) ** .6], 1); jh = f.varre(sc(32), Ck, escala=es(120), up=(1, 0, 0)); jl = f.varre(sc(6, 1.1), f.reparte(Ck, 10), escala=es(10), up=(1, 0, 0))
    ad('joelho', (jh, f.fecha_normais(f.abre(f.Malha(jl.V, jl.tri()), 60), 80), None), [T4(s * .2220, .4195, 0) for s in (1, -1)], id=11, gaiola=.006)
    # the lattice between the legs: a stretcher, a post and two braces a side, their ends in gilt sheaths
    L0 = .36; vara = f.perfil(('p', .0100, 0), ('r', .0088, .034, .06, 2), ('p', .0072, .036), ('p', .0072, L0 - .036), ('p', .0088, L0 - .034), ('r', .0100, L0, .06, 2), h=.0015); y = .150; y1 = .372; x0, zf, zt = CW - .012, CD - .010, -CD - .010; V = []
    for a, b in (((-x0, y, zf), (x0, y, zf)), ((-x0, y, zt - .02), (x0, y, zt - .02)), ((CW, y, zt), (CW, y, zf)), ((-CW, y, zt), (-CW, y, zf))): V.append((a, b, 1.0))
    for a, b in (((0, y, zt - .02), (-.150, y1, zt - .012)), ((0, y, zt - .02), (.150, y1, zt - .012)), ((0, y, zt - .02), (0, y1, zt - .012))): V.append((a, b, .8))
    for s in (1, -1): V += [((s * CW, y, -.010), (s * (CW + .014), y1, .122), .8), ((s * CW, y, -.010), (s * (CW + .014), y1, -.142), .8), ((s * CW, y, -.010), (s * (CW + .014), y1, -.010), .8)]
    V += [((-.0, y, zf), (.150, y1, zf + .030), .8), ((0, y, zf), (-.150, y1, zf + .030), .8), ((0, y, zf), (0, y1, zf + .030), .8)]
    ad('vara', cil(vara, 6, 3, None, 72), [entre(a, b, L0, q) for a, b, q in V], id=12, gaiola=.004)
    # ----- the cane stand
    md = lambda *a, **k: poe(m_, *a, modelo='mesinha-banquete', **k); L1 = .40
    def rn(U, W, an, y): no = np.min([np.abs(y - q) for q in (.055, .165, .290, .385)], 0); return .0016 * np.exp(-(no / .0022) ** 2) - .0008 * np.exp(-((no - .0045) / .002) ** 2) + .00022 * np.sin(an * 16), dict(no=np.exp(-(no / .004) ** 2))
    can = f.perfil(('p', .001, 0), ('p', .0100, 0), ('p', .0112, .0012), ('p', .0112, L1 - .0012), ('p', .0100, L1), ('p', .001, L1), h=.0012); cl = np.array([(.001, 0), (.0114, 0), (.0114, L1), (.001, L1)]); X, Z = .180, .258; Vc = []
    for sx in (1, -1):
        for sz in (1, -1): Vc += [((sx * X + dx, 0, sz * Z + dz), (sx * X + dx * .8, .424, sz * Z + dz * .8), 1.0) for dx, dz in ((sx * .0125, sz * .0125), (-sx * .0095, sz * .0100), (sx * .0060, -sz * .0130))]
    for yy in (.095, .392):
        for s in (1, -1): Vc += [((-X, yy, s * (Z - .002)), (X, yy, s * (Z - .002)), .92), ((s * (X - .002), yy - .020, -Z), (s * (X - .002), yy - .020, Z), .92)]
    for s in (1, -1): Vc += [((s * (X - .002), .085, 0), (s * (X - .002), .372, 0), .8), ((s * (X - .004), .085, -.020), (s * (X - .004), .372, -.215), .72), ((s * (X - .004), .085, .020), (s * (X - .004), .372, .215), .72), ((0, .095, s * Z), (0, .392, s * Z), .8), ((-.018, .095, s * (Z - .004)), (-.140, .392, s * (Z - .004)), .72), ((.018, .095, s * (Z - .004)), (.140, .392, s * (Z - .004)), .72)]
    md('cana', cil((can[0], cl), 8, 4, rn, 96), [entre(a, b, L1, q) for a, b, q in Vc], id=21, gaiola=.004, peso=1.1)
    def rl(U, W, an, y): return .0013 * np.abs(np.cos((y / .0036 + an / TAU) * math.pi)) ** .8, {}
    la = f.perfil(('p', .0150, -.017), ('r', .0225, 0, .22, 2), ('r', .0150, .017, .22, 2), h=.0006); lac = [T4(sx * (X + .002), yy, sz * (Z + .002)) @ D4(1.18, 1, 1.18) for sx in (1, -1) for sz in (1, -1) for yy in (.085, .382)]; lac += [T4(s * (X - .002), yy, 0) @ D4(.75, .8, .75) for s in (1, -1) for yy in (.078, .372)] + [T4(0, yy, s * Z) @ D4(.75, .8, .75) for s in (1, -1) for yy in (.095, .392)]
    md('laco', (*cil(la, 10, 5, rl, 120)[:2], None), lac, id=22, gaiola=.004)
    def rp(X_, Y_): a = X_ / .0215; s = np.sqrt(np.clip(1 - (2 * ((a % 1) - .5)) ** 2, 0, 1)); q = np.min([np.abs(Y_ - e) for e in (-.215, -.072, .072, .215)], 0); co = f.domo(.0032 - q, .0032) * np.abs(np.cos((X_ / .0215) * math.pi)) ** .3; fi = .00025 * np.sin(X_ * 2600 + 2 * np.sin(Y_ * 7 + np.floor(a) * 3)); return .0034 * s + .0020 * co + fi, dict(cord=P_(.15, .5, co), no=np.exp(-(((Y_ * 1.0 + .16 * np.sin(np.floor(a) * 5.1)) % .19 - .095) / .0025) ** 2))
    tp = f.placa(.430, .580, 520, 460, rp).r(rot_x(-Q90)); tl = f.placa(.430, .580, 2, 2).t(0, 0, .0028).r(rot_x(-Q90)); md('tampo', (tp, f.fecha_normais(tl), None), [T4(0, .4445, 0)], id=23, gaiola=.006); md('fundo', (tp, f.fecha_normais(tl), None), [T4(0, .430, 0, 0, math.pi)], id=23, gaiola=.006, peso=.35)
    def rb(U, W, an, y): return .0014 * np.abs(np.cos((y / .0052 + an / TAU) * math.pi)) ** .7, dict(faixa=((np.abs(((y - .3) / .100 + .5) % 1 - .5) < .11)).astype(float))
    bo = f.perfil(('p', .001, 0), ('p', .0108, 0), ('p', .0108, .60), ('p', .001, .60), h=.0010); md('borda', cil(bo, 10, 5, rb, 90), [entre((s * .2135, .4385, -.300), (s * .2135, .4385, .300), .60) for s in (1, -1)] + [entre((-.225, .4385, s * .2885), (.225, .4385, s * .2885), .60) for s in (1, -1)], id=24, gaiola=.004)
    p = c + m_; dens = f.empacota(p, tam, 4); print('  densidade %.0f pontos/m, cadeira %d, mesinha %d tri' % (dens, *(sum(len(q.leve.tri()) * len(q.vezes) for q in w) for w in (c, m_))), flush=True); return (c, m_), f.grava(p, tam, ('garra', 'fio', 'borda', 'no', 'cord', 'faixa'), ao_longe=.18, ao_perto=.010), dens


@feito
def festa_cadeira(tam=1024):
    (c, m_), m, dens = assado('festa_cadeira', lambda: _cadeira(tam)); T = t.Tela(m, dens); X, Y, Z = (T.P[..., k] for k in range(3)); I = T.id; N = T.NO; ou = np.zeros_like(X); mf = np.zeros_like(X)
    T.poe(lenho(T, (0, 1, 0))); T.poe(lenho(T, (1, 0, 0), s=3), I(3, 4)); eb = lenho(T, (0, 1, 0), '#40291c', '#170d08', .005, .30, 5); T.poe(eb, I(2, 11, 12)); T.poe(lenho(T, (0, 1, 0), '#40291c', '#170d08', .005, .30, 6), I(9))
    # legs: the claws of bone, a gilt ring where the leg meets the rail, gilt and ebony rings on the drum
    mf = np.maximum(mf, I(1) * P_(.35, .65, T['garra'])); ou = np.maximum(ou, I(1) * P_(.3655, .3670, Y)); ou = np.maximum(ou, I(2) * (((Y > .0105) & (Y < .0205)) | (Y > .0315)))
    ou = np.maximum(ou, I(12) * ((Y < .035) | (Y > .325))); ou = np.maximum(ou, I(9) * (Y < .0130)); mf = np.maximum(mf, I(9) * (np.abs(Y - .0185) < .0022)); ou = np.maximum(ou, I(9) * (np.abs(Y - .0245) < .0016)); mf = np.maximum(mf, I(11) * (np.abs(X) > .0075) * (np.abs(np.hypot(Y * .0, 0)) < 1) * 0)
    # the rails: a bead of ebony, bone and coloured stones between two gilt lines
    for i, L in ((3, .500), (4, .451)):
        F = rv.Folha(L, .046, 1500, 1, em_x=False, seed=20 + i, cor='#5a3019', asp=.42); blocos(F, .008, L - .008, .0130, .0330, 28 if i == 3 else 26, (AZUL, OSSO, VERDE, OSSO, VERM, OSSO), .0009); dour(F, F.mascara(lambda c_, p: [mo.ret(c_, p, .004, y, L - .004, y + .0022) for y in (.0085, .0355)]), .0009, .0010); mao(F, 21 + i, .16); T.poe(lida(F, X + L / 2, Y + .023), I(i) * (N[..., 2] > .8)); ou = ou
    co = I(8) * (N[..., 2] > .8); T.poe(lida(encosto(), X + .235, Y + .25), co)
    # behind: four boards of cedar, a line of bone round them; the struts with a line of bone and stars of it
    tras = I(8) * (N[..., 2] < -.8); e = np.minimum(.235 - np.abs(X), .25 - np.abs(Y)); mf = np.maximum(mf, tras * (np.abs(e - .020) < .0014)); T.alt -= tras * np.float32(.0006) * (np.abs(((X / .1175) % 1) - .5) > .492); T.cor *= (1 - .7 * (tras * (np.abs(((X / .1175) % 1) - .5) > .493))[..., None]); es = I(10) * (N[..., 2] < -.8); mf = np.maximum(mf, es * (np.abs(X) < .0013)); ou = np.maximum(ou, es * (np.abs(((Y + .245) / .0817) % 1 - .5) * .0817 < .0050) * (np.abs(X) < .0095)); 
    # the cords, the cushion
    fi = T['fio']; T.poe(t.pano(T, '#c2a064', .86, .0016, 3, .5), I(5)); T.cor *= (1 - .16 * I(5) * (fi > .5))[..., None]; T.poe(t.pano(T, '#1f4a55', .92, .0018, 4, .4), I(6)); T.poe(lida(pano_coxim(.430, .355), X + .215, .1775 - Z), I(6) * (N[..., 1] > .12)); T.poe(t.pano(T, '#c79a48', .85, .0012, 6, .5), I(7))
    # the stand: golden reed, its joints dark, the cords red-brown, the bound rim with bands of colour
    ca = t.madeira(T, (0, 1, 0), '#d6b26a', '#a87a38', .004, .46, 7); T.poe(ca, I(21, 24)); T.poe(t.madeira(T, (0, 0, 1), '#dcb972', '#a87a38', .004, .46, 8), I(23)); no = I(21, 23) * T['no']; T.cor = t.mist(T.cor, t.lin('#6b4420'), np.clip(no * .75, 0, 1)); T.poe(t.pano(T, '#7c3a22', .86, .0012, 9, .5), I(22)); T.poe(t.pano(T, '#7c3a22', .86, .0012, 9, .5), I(23) * T['cord'])
    T.poe(t.pano(T, '#c9a258', .84, .0014, 10, .5), I(24)); T.poe(t.pano(T, '#23566a', .88, .0014, 11, .5), I(24) * P_(.4, .6, T['faixa']))
    T.poe(t.marfim(T, OSSO, '#7a4a22', .34), mf); T.suja('#1c1009', .62, .12, np.where(ou > .5, .3, 1)); T.gasta(.42, 1.25, mask=1 - I(5, 6, 7, 22, 24)); T.poe(t.ouro(T, rug=.29, falha=.03), ou > .5); tex = T.fim(ao=.95)
    guarda('festa_cadeira', dict(festa_cadeira=dict(t=tex)), {'cadeira-leao': dict(lods=f.lods(c), anc=dict(assento=(0, .455, .04))), 'mesinha-banquete': dict(lods=f.lods(m_), anc=dict(apoio1=(0, .449, 0, .40, .55)))})


# ------------------------------ the harp ------------------------------
# (a crescent: the string side's line in the plane x = 0, from the falcon's throat down into the box and up the neck to its flower.
# Each row: z, y, half the breadth, how deep the belly outward, how round the string side)
ARCO = [(.318, .668, .056, .084, .030), (.290, .592, .092, .128, .022), (.215, .515, .150, .232, .016), (.090, .462, .200, .335, .012), (-.040, .468, .214, .352, .010), (-.155, .536, .188, .262, .010), (-.238, .650, .130, .164, .012), (-.292, .785, .080, .096, .018), (-.326, .930, .050, .060, .026), (-.338, 1.080, .037, .043, .030), (-.318, 1.230, .0315, .036, .030), (-.262, 1.370, .029, .033, .029), (-.168, 1.488, .027, .030, .027), (-.045, 1.572, .025, .028, .025), (.085, 1.612, .023, .026, .023)]
def arco(n): q = f.suave(np.array(ARCO, float), n); T = f.nrm(np.gradient(q[:, :2], axis=0)); return q, T, np.stack([-T[:, 1], T[:, 0]], 1)      # (the way in (z, y); outward: to the right of it seen from +X)
def casca(nt, ns, fora):
    """Half (x ≥ 0) of the harp's skin: fora the painted belly from the keel to the rim, else the string side from the rim to its middle. Its uv unrolled in metres."""
    q, T, B = arco(nt); B = B if (B[nt // 5] @ [0, 1]) < 0 else -B; a, D, c = q[:, 2:3], q[:, 3:4], q[:, 4:5]; s = np.linspace(0, 1, ns)[None]; e = 2 / 2.35
    if fora: x, d = a * np.sin(s * Q90) ** e, D * np.cos(s * Q90) ** e
    else: x, d = a * np.cos(s * Q90), -c * np.sin(s * Q90)
    x[:, 0 if fora else -1] = 0; P = np.stack([x, q[:, 1:2] + B[:, 1:] * d, q[:, :1] + B[:, :1] * d], -1); me = q[:, :2] + B * D * .45; U = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(me, axis=0), axis=1))]); W = np.concatenate([np.zeros((nt, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), axis=1)], 1)
    g = f.grade(P, uv=np.stack([np.broadcast_to(U[:, None], W.shape), W], -1), A=dict(u=np.repeat(U, ns), s=np.tile(s[0] if fora else 1 - s[0], nt), larg=np.repeat(W[:, -1], ns), fora=float(fora))); g.F = g.tri(); n = g.normais(); k = (n * (P - np.stack([0 * U, me[:, 1], me[:, 0]], 1)[:, None]).reshape(-1, 3)).sum(1).mean(); g.F = g.F if k > 0 else g.F[:, ::-1]; return g


BANDAS = (1.335, 1.540, 1.745, 1.950, 2.155)   # (the gilt bands of the neck, along the line)
def falcao(h=.0015):
    """The falcon at the prow, alert, looking over the guests: a flat crown, a heavy brow over a great round eye, the hooked beak, the throat's
    feathers. In the harp's own frame. → Malha (olho, bico)."""
    c = v3(0, .782, .352); at = lambda x, y, z: (x, c[1] + y, c[2] + z)
    P = [E(at(0, .004, -.012), (.0560, .0530, .0660), 0), E(at(0, .012, .020), (.0470, .0400, .0480), .020), E(at(0, -.012, .030), (.0430, .0340, .0400), .020)]                       # (the skull, its front, the cheeks)
    P += [TB([at(0, -.020, -.020), at(0, -.062, -.022), at(0, -.098, -.012), at(0, -.128, -.006), at(0, -.160, -.004)], [.052, .056, .0605, .0600, .044], .025)]                                                                                    # (the neck, widening into the breast)
    bi = [TB([at(0, -.001, .050), at(0, .002, .063), at(0, -.004, .0755), at(0, -.016, .0845), at(0, -.030, .0860), at(0, -.0385, .0815)], [.0200, .0178, .0146, .0102, .0054, .0015], .008, achata=((1, 0, 0), .78), n=50), TB([at(0, -.020, .050), at(0, -.027, .068), at(0, -.030, .078)], [.0160, .0110, .0050], .006, achata=((1, 0, 0), .80))]; P += bi
    ol = []
    for s in (1, -1):
        P += [E(at(.030 * s, -.018, .030), (.0230, .0200, .0260), .012), tira(f.Ellipsoid(v3(*at(.0500 * s, .0060, .0330)), (.0135, .0185, .0215), rot_y(.55 * s)), .009)]                 # (the cheek; the hollow of the eye)
        ce = v3(*at(.0378 * s, .0058, .0290)); ol.append((ce, .0166)); P.append(u(f.Sphere(ce, .0166), .0012)); d0 = f.nrm(v3(.84 * s, .04, .54)); lx = f.nrm(np.cross([0, 1, 0], d0)); ly = np.cross(d0, lx); an = np.linspace(0, TAU, 25)
        P += [TB([tuple(ce + d0 * .0105 + (lx * math.cos(q) + ly * math.sin(q)) * .0142) for q in an], .0024, .0016, n=100)]                                                                   # (the ring of the lids)
        P += [TB([at(.0130 * s, .0290, .0600), at(.0330 * s, .0285, .0500), at(.0510 * s, .0215, .0270), at(.0560 * s, .0110, .0020)], [.0050, .0085, .0080, .0030], .010, n=40)]            # (the brow: straight, heavy, it makes the falcon)
        P += [tira(f.Tubo([at(.0105 * s, .0095, .0700), at(.0140 * s, .0085, .0665)], [.0030, .0034]), .0016), tira(f.Tubo([at(.0, -.0195, .0935), at(.0090 * s, -.0165, .0830), at(.0175 * s, -.0130, .0660), at(.0270 * s, -.0120, .0500)], [.0010, .0018, .0018, .0010]), .0016)]     # (the nostril in its cere; the mouth's line, up to under the eye)
    P += [corta(f.Plane(v3(0, .630, 0), v3(0, -1, 0), ((-.2, .5, 0), (.2, 1.0, .6))), 0.0)]; m = f.barro(P, h, it=2, pad=.012); V = m.V; eo = np.max([P_(.0010, 0, np.abs(np.linalg.norm(V - ce, axis=1) - r)) * (((V - ce) @ f.nrm(v3(.84 * np.sign(ce[0]), .04, .54))) > .0085) for ce, r in ol], 0); bk = f.perto(bi, V, .0016) * P_(.420 - .001, .4205, V[:, 2] + .30 * np.clip(.775 - V[:, 1], 0, .02))
    # (the feathers: scales on the crown and down the neck, long and narrow at the throat; none on the beak, the eye, the cheek's mark)
    x, y, z = V.T; an = np.arctan2(x, z - .335); w = (.866 - y) / .0125; n = 26; k0 = np.floor(w); lar = lambda k: np.abs(((an / TAU * n + .5 * (k % 2)) % 1) - .5) * 2; cob = w < k0 + 1 - .62 * lar(k0) ** 2; fi = np.where(cob, k0, k0 + 1); la = lar(fi); q = np.clip((w - fi + .62) / 1.62, 0, 1); d = .0020 * (q - .5) - .0007 * np.exp(-(la / .13) ** 2); livre = (1 - bk) * (1 - P_(.024, .017, np.min([np.linalg.norm(V - ce, axis=1) for ce, _ in ol], 0))) * np.maximum(P_(.404, .392, z), P_(.752, .740, y)); return m.desloca(d * livre).marca(olho=eo, bico=bk, pena=livre * (la > .80))


def _harpa(tam):
    p = []; ad = lambda *a, **k: poe(p, *a, modelo='harpa', **k); dois = [np.eye(4), ES]
    hi = casca(1100, 260, True); uu, ss = hi.A['u'], hi.A['s']; Ut = uu.max(); d = np.zeros(len(uu))
    for b in BANDAS: k = np.abs(uu - b); d += .0022 * f.domo(.0190 - k, .003) + .0014 * f.domo(.0035 - np.abs(k - .0165), .0035)
    d += .0030 * f.domo(.0050 - np.abs(uu - .020), .005) + .0024 * f.domo((ss - .965) / .035, .5) * (uu < 1.24) * (uu > .04); hi = hi.desloca(d); lo = casca(58, 10, True); ad('bojo', (hi, fecha0(lo, 80), None), dois, id=1, gaiola=.007, peso=1.55)
    ci = casca(900, 60, False); uu, ss = ci.A['u'], ci.A['s']; d = np.zeros(len(uu))
    for b in BANDAS: k = np.abs(uu - b); d += .0022 * f.domo(.0190 - k, .003) + .0014 * f.domo(.0035 - np.abs(k - .0165), .0035)
    V = ci.V; d += (uu < 1.22) * (.0016 * np.sin(V[:, 2] * 60 + 3 * np.sin(V[:, 0] * 22)) * np.exp(-((1 - ss) / .30) ** 2)); no = (uu > .10) * (uu < 1.20) * (np.hypot(((uu / .030) % 1 - .5) * .030, (1 - ss) * ci.A['larg'] - .013) < .0042); d += .0022 * no; ci = ci.desloca(d).marca(prego=no); ad('couro', (ci, fecha0(casca(46, 4, False), 80), None), dois, id=2, gaiola=.008, peso=.55)
    fa = falcao(.0014 if tam > 600 else .0022); ad('falcao', (fa, f.leve_de(fa, 1900, .0022, angulo=62, peso=lambda V: np.where((V[:, 1] > .735) & (V[:, 2] > .35), .30, 1.0)), None), None, id=3, gaiola=.005, peso=2.1)
    # (a gilt cord round the throat, where the head is set into the box)
    bo, co_ = casca(9, 60, True), casca(9, 40, False); L_ = np.concatenate([bo.V[:60], co_.V[1:40]]); L_ = np.concatenate([L_, (L_ * [-1, 1, 1])[::-1][1:-1]]); me = (L_.max(0) + L_.min(0)) / 2; L_ = L_ + f.nrm(L_ - me) * .0085; anel = lambda n: f.reparte(np.concatenate([L_, L_[:1]]), n + 1)[:-1]; a_ = f.varre(f.redonda(22, .0085), anel(420), fecha=True, up=(0, 1, 0), relevo=lambda U, V: .0016 * np.sin(U * 560 + V / .0085)); l_ = f.varre(f.redonda(6, .0092), anel(22), fecha=True, up=(0, 1, 0)); ad('gargantilha', (a_, f.fecha_normais(f.abre(f.Malha(l_.V, l_.tri()), 60), 100), None), None, id=11, gaiola=.005)
    # the rib where the strings are tied, along the skin; the strings; the pegs through the neck, each with its turned knob; the coils round the neck
    q, T, B = arco(1400); B = B if (B[280] @ [0, 1]) < 0 else -B; i0 = [int(k) for k in np.interp(np.linspace(0, 1, 11), [0, 1], [np.argmin(np.hypot(q[:, 0] - .205, q[:, 1] - .51)), np.argmin(np.hypot(q[:, 0] + .205, q[:, 1] - .60))])]; j0 = np.interp(np.linspace(0, 1, 11), [0, 1], [1330, 760]).astype(int); at = lambda i, fo: (0, q[i, 1] + B[i, 1] * fo, q[i, 0] + B[i, 0] * fo); RB = -.024
    a, b = min(i0) - 26, max(i0) + 26; k = np.arange(a, b); Cn = np.array([at(i, RB + .008) for i in k]); se = lambda w, n: np.stack([w * 1.0 * np.sign(np.cos(t_ := np.arange(n) * TAU / n + TAU / n / 2)) * np.abs(np.cos(t_)) ** .7, .0075 * np.sign(np.sin(t_)) * np.abs(np.sin(t_)) ** .7], 1); rh = f.varre(se(.0135, 36), f.reparte(Cn, 420), up=(1, 0, 0)); rl = f.varre(se(.0145, 6), f.reparte(Cn, 16), up=(1, 0, 0)); ad('costela', (rh, f.fecha_normais(f.abre(f.Malha(rl.V, rl.tri()), 60), 70), None), None, id=4, gaiola=.005)
    cor_ = f.perfil(('p', .0019, 0), ('p', .0019, 1.0), h=.002); ad('corda', cil(cor_, 6, 3, lambda U, W, an, y: (.0003 * np.sin(y * 2200 + an), {}), 40), [entre(at(i, RB), at(j, -q[j, 4]), 1.0) for i, j in zip(i0, j0)], id=5, gaiola=.002, peso=1.2)
    cv = f.perfil(('p', .001, -.056), ('p', .0052, -.0555), ('p', .0056, .036), ('p', .0070, .0375), ('r', .0112, .0500, .30, 1), ('r', .0070, .0610, .30, 1), ('p', .0046, .0635), ('r', .001, .0700, .3, 1), h=.0007); ad('cravelha', cil(cv, 10, 5, None, 120), [mat(rot_z(-Q90 * (1 if n_ % 2 == 0 else -1)), at(j, 0)) for n_, j in enumerate(j0)], id=6, gaiola=.004)
    def rv_(U, W, an, y): return .0010 * np.abs(np.cos(y / .0034 * math.pi)) ** .7, {}
    vo = f.perfil(('p', 1.00, -.0070), ('r', 1.055, 0, .2, 1), ('r', 1.00, .0070, .2, 1), h=.0006); ang = lambda j: math.atan2(T[j, 0], T[j, 1]); hv = f.torno(np.stack([.0300 + .0014 * np.abs(np.cos(np.linspace(-.007, .007, 60) / .0034 * math.pi)) ** .7, np.linspace(-.007, .007, 60)], 1), 140); lv = f.torno_leve(np.array([(.0300, -.0072), (.0312, .0), (.0300, .0072)]), 12, quina=80)
    ad('volta', (hv, lv, None), [mat(rot_x(ang(j)), at(j, 0)) @ D4(q[j, 2] / .0290, 1, q[j, 4] / .0290) for j in j0], id=5, gaiola=.004)
    # the neck's flower: an open papyrus at the tip; the ground: a stepped plinth and the two saddles that hold the belly
    tp = q[-1]; Mt = mat(rot_x(ang(-1)), (0, tp[1], tp[0])); fl = f.perfil(('p', .0235, -.010), ('r', .0270, .000, .4, 2), ('p', .0225, .003), ('c', .0290, .030, .18, 3), ('c', .0430, .048, .16, 3), ('r', .0420, .0525, .4, 1), ('r', .001, .0570, .05, 2), h=.0007)
    def rf(U, W, an, y): k = P_(.003, .010, y) * P_(.0535, .050, y); return .0016 * k * np.abs(np.cos(an * 10)) ** .6 - .0006 * k, dict(raio=k * 0)
    a_, l_, lo_ = cil(fl, 20, 10, lambda U, W, an, y: (rf(U, W, an, y)[0], {}), 260); ad('flor', (a_, l_, lo_), [Mt], id=7, gaiola=.005)
    ad('plinto', (f.caixa_alta(.460, .036, .860, .004, .005), f.caixa(.460, .036, .860, .004, faces='xXYzZ'), None), [T4(0, .018, .0)], id=8, gaiola=.005, peso=.80); ad('degrau', (f.caixa_alta(.400, .022, .760, .004, .005), f.caixa(.400, .022, .760, .004, faces='xXYzZ'), None), [T4(0, .047, 0)], id=9, gaiola=.005, peso=.5)
    ad('sela', (f.caixa_alta(.300, .080, .052, .005, .004), f.caixa(.300, .080, .052, 0, faces='xXzZY'), None), [T4(0, .096, .165), T4(0, .096, -.085)], id=10, gaiola=.006, peso=.7)
    dens = f.empacota(p, tam, 4); print('  densidade %.0f pontos/m, %d tri' % (dens, sum(len(q_.leve.tri()) * len(q_.vezes) for q_ in p)), {q_.nome: len(q_.leve.tri()) * len(q_.vezes) for q_ in p}, 'linha %.3f' % Ut, flush=True); return p, f.grava(p, tam, ('u', 's', 'larg', 'prego', 'olho', 'bico', 'pena'), ao_longe=.30, ao_perto=.014), dens


W0 = .46      # (the breadth the belly is drawn in: half its round, stretched to one measure from the keel to the rim)
def olho_guarda(F, x, y, k, g=0.0):
    """The eye that watches on the harp's flank, of this bench's own drawing: a long brow, the lid, the iris, and under it no sign of any book but a lotus stalk that
    curls away into a bud. The nose toward −x; k its length."""
    cg, sg = math.cos(g), math.sin(g); em = lambda a, b: (x + (a * cg - b * sg) * k, y + (a * sg + b * cg) * k); q = lambda *P: [em(a, b) for a, b in P]; bz = lambda *P, n=30: mo.bez(*q(*P), n)
    ci, ba = bz((-.50, -.06), (-.24, .20), (.16, .24), (.44, .02)), bz((.44, .02), (.16, -.14), (-.20, -.17), (-.50, -.06)); al = F.mascara(lambda c, p: pol(c, p, np.concatenate([ci, ba[1:]]))); soma(F, al, GESSO, .0022, .012, 'redondo', .45)
    ir = F.mascara(lambda c, p: mo.disco(c, p, *em(-.03, .035), .128 * k)) * al; soma(F, ir, '#6a3418', .0014, .010, 'redondo', .22); F.pinta(F.mascara(lambda c, p: mo.disco(c, p, *em(-.03, .035), .070 * k)) * al, '#0e0a08', 1, .14); F.pinta(F.mascara(lambda c, p: mo.disco(c, p, *em(-.065, .075), .018 * k)) * al, GESSO, 1, .2)
    li = F.mascara(lambda c, p: [lin_(c, p, np.concatenate([ci, bz((.44, .02), (.54, -.03), (.66, -.02), (.84, .02))[1:]]), [.030 * k, .040 * k, .046 * k, .040 * k, .012 * k]), lin_(c, p, ba, [.030 * k, .026 * k, .022 * k])]); soma(F, li, '#1a1512', .0024, .003, 'redondo', .38)
    sb = F.mascara(lambda c, p: lin_(c, p, bz((-.52, .16), (-.22, .42), (.24, .44), (.82, .15), n=40), [.020 * k, .060 * k, .064 * k, .045 * k, .012 * k])); soma(F, sb, AZUL, .0026, .004, 'redondo', .42)
    ha = F.mascara(lambda c, p: [lin_(c, p, np.concatenate([bz((-.06, -.14), (-.04, -.30), (.06, -.42), (.26, -.40)), bz((.26, -.40), (.46, -.38), (.50, -.20), (.36, -.19))[1:], bz((.36, -.19), (.25, -.18), (.24, -.30), (.34, -.30))[1:]]), [.040 * k, .036 * k, .030 * k, .022 * k, .016 * k]), lin_(c, p, bz((-.16, -.14), (-.20, -.26), (-.24, -.32), (-.34, -.38)), [.036 * k, .030 * k, .020 * k])]); soma(F, ha, VERDE, .0020, .003, 'redondo', .45); botoes(F, [(*em(-.32, -.36), .20 * k, -2.45 - g)], 1.0, (GESSO, TURQ, VERDE))


def bojo(Ut):
    """The belly's painting, unrolled: x along the line from the falcon's throat to the neck's flower, y from the keel (0) to the rim (W0): the broad
    collar on the breast, the red flank with its eye, the sheath of petals out of which the ebony neck grows, its bands of stones."""
    F = rv.Folha(Ut, W0, 1150, 1, em_x=False, seed=50, cor='#8c3524', asp=.55); R = lambda a, b: F.mascara(lambda c, p: mo.ret(c, p, a, -.01, b, W0 + .01)); li = lambda *xs: dour(F, F.mascara(lambda c, p: [mo.ret(c, p, a, -.01, a + w, W0 + .01) for a, w in xs]), .0014, .0018)
    def fila(x0, L, n, cor, fundo, ponta=None, w=1.0, fase=0.0, al=.0016, cheia=.62):  # (a row of petals hung round the breast, their points away from the throat, a whole number of them from keel to keel)
        g = W0 / n; ks = np.arange(-1, n + 1); q = F.mascara(lambda c, p: [pol(c, p, pet(L, g * w, x0, (k + fase) * g + (0 if fase else 0), Q90, cheia, ponta=.62)) for k in ks]); soma(F, q, cor, al, .005, 'redondo', .5); contorno(F, q, .0011, EBANO, .55)
        if ponta: soma(F, F.mascara(lambda c, p: [pol(c, p, pet(L * .52, g * w * .42, x0 + L * .02, (k + fase) * g, Q90, .55)) for k in ks]), ponta, .0006, .003, 'redondo', .5)
        return q
    # --- the collar: six rows, laid from the outermost in
    F.pinta(R(0, .340), '#17303a', 1, .5); fila(.215, .125, 9, AZUL, None, GESSO, 1.02, .0, .0020); fila(.215, .100, 9, '#5f9a5c', None, None, .55, .5, .0022, .5); F.pinta(R(.205, .222), '#17303a'); li((.206, .0040), (.2175, .0040)); F.pinta(R(0, .206), '#17303a', 1, .5); F.z *= (1 - R(0, .206))
    fiada = lambda a, b, n, cs, al=.0016: [soma(F, F.mascara(lambda c, p: [mo.oval(c, p, (a + b) / 2, (i + .5) * W0 / n, (b - a) * .46, W0 / n * .40) for i in range(k, n, len(cs))]), cs[k], al, .004, 'redondo', .35) for k in range(len(cs))]
    fila(.146, .056, 16, VERM, None, OCRE, .92, .5, .0016, .7); li((.1415, .0036)); fiada(.112, .1395, 24, (TURQ, OSSO, TURQ, AZUL)); li((.1080, .0036)); fiada(.0800, .1060, 18, (VERDE, OCRE)); li((.0760, .0036)); fiada(.0480, .0740, 14, (AZUL, OSSO, VERM, OSSO)); li((.0440, .0036)); F.pinta(R(0, .044), OURO, 1, .3, 1)
    # --- the flank: its eye in the calm red, a line of bone at the rim and the keel, three long quills of the wing under it
    ba = R(.340, 1.24); 
    for j, (y0, cor) in enumerate(((.060, AZUL), (.090, OSSO), (.118, TURQ))):
        q = F.mascara(lambda c, p: lin_(c, p, mo.bez((.352 + .02 * j, y0 * .55), (.58, y0 * .70), (.84, y0 + .006), (1.16, y0 * 1.6 + .075), 40), [.020, .030, .030, .024, .004])) * ba; soma(F, q, cor, .0016, .005, 'redondo', .5); contorno(F, q, .0012, EBANO, .6)
    soma(F, F.mascara(lambda c, p: [mo.ret(c, p, .345, W0 - .030, 1.24, W0 - .024), mo.ret(c, p, .345, .008, 1.24, .014)]), OSSO, .0008, .002); olho_guarda(F, .640, .272, .262, -.26)
    F.pinta(F.mascara(lambda c, p: [estrela(c, p, a, b, .0105, .2) for a, b in ((.405, .385), (.415, .235), (.955, .385), (.995, .325), (.93, .275), (.88, .400))]), OCRE, .95)
    # --- the sheath: three crowns of petals up the neck, the neck of ebony (left bare), its bands
    F.pinta(R(1.170, Ut), EBANO, 1, .32); L = ((1.190, .135, 4, TURQ, GESSO, .0), (1.120, .150, 4, '#5f9a5c', OCRE, .5), (1.050, .150, 4, AZUL, GESSO, .0))
    for x0, L_, n, cor, po, fa in L: fila(x0, L_, n, cor, None, po, 1.0, fa, .0020, .45)
    li((1.043, .005), (1.056, .003))
    return F


@feito
def festa_harpa(tam=1024):
    p, m, dens = assado('festa_harpa', lambda: _harpa(tam)); T = t.Tela(m, dens); X, Y, Z = (T.P[..., k] for k in range(3)); I = T.id; N = T.NO; U, S = T['u'], T['s']; ou = np.zeros_like(X); mf = np.zeros_like(X); Ut = 2.27
    T.poe(lenho(T, (0, 1, 0), '#45301f', '#190e08', .005, .30, 1)); T.poe(lenho(T, (0, 0, 1), '#40291c', '#170d08', .005, .32, 2, .3), I(8, 9, 4)); T.poe(lenho(T, (1, 0, 0), '#7d4a29', '#341a0d', .006, .40, 3), I(10))
    F = mao(bojo(Ut), 51, .20); k = I(1) * P_(1.316, 1.314, U); c_, r_, me, h_ = lida(F, U, S * W0); T.poe((c_, r_, me, h_), k); ou = np.maximum(ou, k * me)
    # the neck's bands: gilt lips, coloured stones between; the lip of the box
    for i, b in enumerate(BANDAS):
        q = np.abs(U - b); lado = I(1, 2) * (q < .0190); 
        an = np.where(I(1) > .5, S, 2 - S) * 3.0; j = np.floor(an) + 6 * i; d = np.abs(an % 1 - .5); pe = lado * (q < .0120) * (d < .43); T.poe(lisa(EBANO, .4, T.P), lado); ou = np.maximum(ou, lado * (q >= .0128))
        for w, cor in enumerate((AZUL, OSSO, VERM, OSSO, TURQ, OSSO)): T.poe(terra(T, cor, .40, .08, EBANO), pe * (j % 6 == w))
    ou = np.maximum(ou, I(1) * (S > .966) * (U < 1.24) * (U > .044)); 
    # the skin: hide drawn tight, darker at its rim, its nails of bronze; the neck's inner side ebony
    co = I(2) * P_(1.30, 1.28, U); hd = t.pedra(T, '#c79b62', '#a06f3c', .10, .62, .0003, 4); po = t.ruido(T.P, .0028, 6, 2); T.poe((hd[0] * (1 - .30 * P_(.55, .80, po))[..., None] * (1 - .35 * P_(.75, .98, S))[..., None], .58 + .1 * po, 0.0, hd[3] - .00018 * P_(.55, .80, po)), co); pr = I(2) * P_(.4, .6, T['prego'])
    # the falcon: gilt, his cheek's mark, brow and nape in blue, the beak of ebony, a brown eye round a black one
    V = T.P; A_ = np.abs(X); fa = I(3); ol = fa * P_(.4, .6, T['olho']); bk = fa * P_(.4, .6, T['bico']); y = Y - .782; z = Z - .352
    marca = fa * (1 - ol) * (1 - bk) * np.maximum(P_(.0068, .0056, np.abs(z - (.0335 - .10 * np.clip(-y, 0, .06)) + .0) * (1 - 2.2 * np.clip(-.008 - y, -.02, .05))) * (y < -.0085) * (y > -.052) * (A_ > .012), 0); lista = fa * (1 - ol) * (A_ > .040) * P_(.0036, .0028, np.abs(y - (.0035 - .30 * np.clip(.022 - z, 0, .05)))) * (z < .016) * (z > -.030)
    azz = np.maximum(marca, lista); T.poe(terra(T, AZUL, .40, .10, OURO), azz); T.poe(lisa('#15100d', .24, T.P), bk); T.poe(lisa('#54290f', .13, T.P), ol); c0 = v3(.0378, .7878, .3810) + f.nrm(v3(.84, .04, .54)) * .0166; rr = np.sqrt((A_ - c0[0]) ** 2 + (Y - c0[1]) ** 2 + (Z - c0[2]) ** 2); T.poe(lisa('#070504', .09, T.P), ol * P_(.0088, .0080, rr))
    ou = np.maximum(ou, fa * (1 - np.maximum.reduce([ol, bk, azz])))
    T.poe(t.pano(T, '#e2cb98', .55, .0008, 7, .3), I(5)); T.poe(t.marfim(T, OSSO, '#7a4a22', .30), I(6) * (Y > .036)); ou = np.maximum(ou, I(6) * (np.abs(Y - .0367) < .0010)); ou = np.maximum(ou, I(11))
    # the flower of the neck: green rays, a gilt lip; the plinth: a night edge with bone stars, gilt lines
    fl = I(7); T.poe(terra(T, '#4c8a4a', .50, .15, EBANO), fl * (Y > .003)); an = np.arctan2(X, Z); T.poe(terra(T, OSSO, .50, .1, EBANO), fl * (Y > .012) * (Y < .046) * (np.abs(np.sin(an * 10)) < .16)); ou = np.maximum(ou, fl * ((Y < .003) | ((Y > .0465) & (np.hypot(X, Z) > .030))))
    for i, w, d in ((8, .460, .860),):
        G = rv.Folha(d, .036, 1300, 1, em_x=False, seed=60, cor='#1f3a5e', asp=.5); soma(G, G.mascara(lambda c, p: [estrela(c, p, x, .018, .0080) for x in np.arange(.0215, d, .0430)]), OSSO, .0007, .001); dour(G, G.mascara(lambda c, p: [mo.ret(c, p, 0, yy, d, yy + .0028) for yy in (.0030, .0302)]), .0008, .001); mao(G, 61, .16); ex = I(i) * (np.abs(N[..., 0]) > .8); ez = I(i) * (np.abs(N[..., 2]) > .8); T.poe(lida(G, Z + d / 2, Y + .018), ex); T.poe(lida(G, X + w / 2 + .0145, Y + .018), ez)
    e = np.minimum(.200 - A_, .380 - np.abs(Z)); mf = np.maximum(mf, I(9) * (N[..., 1] > .8) * (np.abs(e - .014) < .0021)); T.poe(t.marfim(T, OSSO, '#7a4a22', .34), mf)
    T.suja('#1a1009', .55, .12, np.where(ou > .5, .30, 1)); T.gasta(.40, 1.25, mask=1 - ol); T.poe(t.ouro(T, rug=.28, falha=.025), (ou > .5) * (ol < .5)); br = t.bronze(T, rug=.34, quanto=.2); T.poe(br, pr > .5); tex = T.fim(ao=.95)
    guarda('festa_harpa', dict(festa_harpa=dict(t=tex)), {'harpa': dict(lods=f.lods(p), anc=dict(ombro=(0, 1.08, -.38)))})


# ------------------------------ the rack of the three jars ------------------------------
JARRO = [(.012, .100), (.050, .108), (.092, .190), (.122, .290), (.145, .410), (.155, .530), (.150, .640), (.126, .725), (.090, .780), (.071, .815), (.066, .855), (.072, .885)]
def _jarros(tam):
    p = []; ad = lambda *a, **k: poe(p, *a, modelo='jarros-pe', **k); tb = lambda *a, **k: tabua(p, *a, modelo='jarros-pe', **k); XJ = (-.383, 0, .383); vz = [T4(x, 0, 0, r) for x, r in zip(XJ, (.3, 2.5, 4.4))]
    J = f.reparte(f.suave(JARRO, 300), 420); lip = f.perfil(('p', .072, .885), ('r', .0860, .9050, .35, 3), ('p', .070, .912), ('p', .060, .908), h=.0012)[0]; D = np.concatenate([J, lip[1:]]); C = np.array(JARRO[:-1] + [(.074, .888), (.0855, .899), (.082, .910), (.062, .911)])
    def rj(U, V, an, y): lu = lambda q, a, b: P_(a, a + .004, y) * P_(b, b - .004, y); return .00025 * np.sin(y * 420 + .5 * np.sin(an)) + .0012 * np.sin(an * 2 + y * 9) * P_(.2, .4, y) + sum(.0016 * np.exp(-((y - q) / .0020) ** 2) for q in (.735, .8165)), {}
    ad('jarro', cil((D, C), 28, 14, rj, 420, tol=.0140), vz, id=1, gaiola=.006, peso=1.05)
    Ts = f.perfil(('p', .0600, .900), ('p', .0700, .912), ('c', .0560, .966, -.22, 3), ('c', .001, .990, -.16, 3), h=.0010)
    def rs(U, V, an, y): k = P_(.912, .930, y) * P_(.984, .960, y); return .0028 * k * np.sin(an * 11 + 2 * np.sin(an * 3) + y * 60) + .0014 * np.sin(an * 5 + y * 90) + .0040 * np.exp(-((y - .9215) / .0035) ** 2) * (.6 + .4 * np.sin(an * 60 + y * 900)), dict(no=np.exp(-((y - .9215) / .0032) ** 4))
    ad('tampa', cil(Ts, 18, 6, rs, 240, tol=.0080), vz, id=2, gaiola=.006)
    # the garland: two rows of petals in the round over the shoulder, and the cord that ties them
    R_ = np.array(JARRO); rr = lambda y: np.interp(y, R_[:, 1], R_[:, 0])
    def cu(y0, L, fo): return lambda s: (float(np.interp(y0 - s * L * .86, R_[:, 1], R_[:, 0])) + .0035 + fo * s ** 2, y0 - s * L * .86)
    for nome, y0, L, w, n, fo, fase, i in (('sepala', .780, .112, .044, 10, .010, 0, 3), ('petala', .787, .076, .044, 14, .016, .5, 4)):
        c = cu(y0, L, fo); a, l = petala3(L, w, lambda s: (c(s)[1], c(s)[0]), lambda s: np.array([rr(y0 - q * L * .86) for q in np.atleast_1d(s)]), esp=.0026 if i == 3 else .0032, cheia=.60, concha=.07); ad(nome, (a, l, None), [M @ T4(0, 0, 0, TAU * (k + fase) / n) for M in vz for k in range(n)], id=i, gaiola=.004, peso=1.3, sombra=False)
    an = lambda n: np.stack([.0905 * np.sin(q := np.linspace(0, TAU, n, endpoint=False)), .7905 + 0 * q, .0905 * np.cos(q)], 1); ch = f.varre(f.redonda(16, .0062), an(360), fecha=True, up=(0, 1, 0), relevo=lambda U, V: .0018 * np.sin(U * 420 + V / .0062 * 1)); cl = f.varre(f.redonda(4, .0068), an(14), fecha=True, up=(0, 1, 0)); ad('atilho', (ch, f.fecha_normais(f.abre(f.Malha(cl.V, cl.tri()), 60), 100), None), vz, id=5, gaiola=.004)
    # the rack: posts, rails, slats, the reed rings the jars stand in
    tb('poste', .046, .520, .046, [T4(sx * .5750, .260, sz * .2260) for sx in (1, -1) for sz in (1, -1)], r=.004, id=10, faces='xXzZY', passo_=.004, peso=1.1); tb('meio', .034, .400, .030, [T4(sx * .1915, .290, sz * .2280) for sx in (1, -1) for sz in (1, -1)], r=.003, id=11, faces='xXzZ')
    tb('longa', 1.106, .052, .030, [T4(0, .470, s * .2300, 0 if s > 0 else math.pi) for s in (1, -1)], r=.0035, biz=True, id=12, faces='yYzZ', passo_=.004, peso=1.15); tb('baixa', 1.106, .040, .030, [T4(0, .110, s * .2280) for s in (1, -1)], r=.003, id=13, faces='yYzZ')
    tb('curta', .406, .052, .030, [T4(s * .5790, .470, 0, s * Q90) for s in (1, -1)] , r=.0035, biz=True, id=14, faces='yYzZ', passo_=.004, peso=1.1); tb('curtab', .420, .040, .028, [T4(s * .5770, .110, 0, Q90) for s in (1, -1)] + [T4(s * .1915, .470, 0, Q90) for s in (1, -1)], r=.003, id=15, faces='yYzZ'); tb('chao', 1.120, .016, .400, [T4(0, .090, 0)], r=.002, id=16, faces='Yy', passo_=.006, peso=.5)
    sl = [T4(x0 + (k - 2) * .0585, .288, s * .2290) for x0 in XJ for k in range(5) for s in (1, -1)] + [T4(s * .5780, .288, (k - 2) * .0680, Q90) for s in (1, -1) for k in range(5)]
    def rl(fc, a, b): z = np.zeros_like(a); return (-.0016 * P_(.0024, .0006, np.abs(np.abs(a) - .0062)) * (np.abs(b) < .145) if fc in 'zZ' else z), {}
    tb('ripa', .024, .318, .014, sl, r=.002, rel=rl, id=17, faces='xXzZ', passo_=.0022, peso=1.05)
    ro = f.torno(np.stack([.0225 * np.cos(q := np.linspace(-math.pi, math.pi, 80)) + .150, .0190 * np.sin(q)], 1), 420, lambda U, V, an, y: (.0026 * np.abs(np.sin(an * 34 + V * 34)) ** .7, {})); lo = lambda n, m: f.torno_leve(np.stack([.0232 * np.cos(q := np.linspace(-math.pi, math.pi, m + 1)) + .150, .0195 * np.sin(q)], 1), n, quina=80); ad('aro', (ro, lo(16, 5), None), [T4(x, .4890, 0, k) for k, x in enumerate(XJ)], id=18, gaiola=.006, peso=.9); ad('ninho', (ro, lo(10, 3), None), [T4(x, .112, 0, k) @ D4(.40, .8, .40) for k, x in enumerate(XJ)], id=18, gaiola=.006, peso=.3)
    fica(p, 'poste', 'baixa', 'curtab'); fica(p, 'ripa', 'meio', so=2); fica(p, 'sepala', 'petala', so='petala')
    dens = f.empacota(p, tam, 4); print('  densidade %.0f pontos/m, %d tri' % (dens, sum(len(q.leve.tri()) * len(q.vezes) for q in p)), {q.nome: len(q.leve.tri()) * len(q.vezes) for q in p}, flush=True); return p, f.grava(p, tam, ('no', 'pt'), ao_longe=.26, ao_perto=.014), dens


RJ = .155
def pintura_jarro():
    """The jar's painting, unrolled: pale blue petals and lotus on the buff clay, black and red lines."""
    W = TAU * RJ; F = rv.Folha(W, .90, 1050, 1, em_x=True, seed=70, cor='#d9b089', asp=.72); fx = lambda a, b, cor: F.pinta(F.mascara(lambda c, p: mo.ret(c, p, -.01, a, W + .01, b)), cor, .95, .6)
    def anel(y, L, n, cor, w=.96, fase=0., pontas=None, up=False):
        g = W / n; q = F.mascara(lambda c, p: [pol(c, p, pet(L, g * w, (k + fase) * g, y, 0 if up else math.pi, .52, ponta=.75)) for k in range(-1, n + 2)]); F.poe(q, .0008, 'redondo', .004, 'soma'); F.pinta(q, cor, .96, .55); contorno(F, q, .0016, '#2a1d18', .85)
        if pontas: F.pinta(F.mascara(lambda c, p: [pol(c, p, pet(L * .55, g * w * .34, (k + fase) * g, y, 0 if up else math.pi, .5)) for k in range(-1, n + 2)]), pontas, .9)
    fx(.590, .900, '#e2c19b'); anel(.735, .100, 22, CEU, .98, .5, '#a4452c'); fx(.726, .742, '#a4452c'); fx(.7225, .7255, '#2a1d18'); fx(.622, .627, '#2a1d18'); fx(.6165, .6205, '#a4452c'); fx(.6115, .6155, '#2a1d18')
    # (a wreath of lotus and buds between two pale blue bands)
    fx(.5955, .6100, CEU); fx(.4950, .5010, '#2a1d18'); fx(.4830, .4945, CEU); fx(.4780, .4825, '#2a1d18'); n = 8; g = W / n; fl = [((k + .5) * g, .512, .068, 0) for k in range(-1, n + 1)]; bt = [(k * g, .514, .050, 0) for k in range(0, n + 1)]
    F.pinta(F.mascara(lambda c, p: [lin_(c, p, mo.bez((k * g / 2, .512), (k * g / 2 + g * .12, .498), (k * g / 2 + g * .38, .498), ((k + 1) * g / 2, .512), 14), .0028) for k in range(-1, 2 * n + 2)]), '#2a1d18', .9); lotos(F, fl, .5, ('#ead9b8', CEU, '#5f8f6a')); botoes(F, bt, .5, ('#ead9b8', CEU, '#5f8f6a')); F.pinta(F.mascara(lambda c, p: [mo.disco(c, p, (k * .5 + .25) * g, .572, .0050) for k in range(0, 2 * n + 1)]), '#a4452c', .95)
    anel(.300, .100, 16, CEU, .96, 0, '#a4452c'); fx(.292, .304, '#a4452c'); fx(.3055, .3085, '#2a1d18'); fx(.8900, .9200, '#a4452c'); fx(.812, .820, '#2a1d18'); return mao(F, 71, .20)


@feito
def festa_jarros(tam=1024):
    p, m, dens = assado('festa_jarros', lambda: _jarros(tam)); T = t.Tela(m, dens); X, Y, Z = (T.P[..., k] for k in range(3)); I = T.id; N = T.NO; ou = np.zeros_like(X); A_ = np.abs
    T.poe(lenho(T, (0, 1, 0), '#a06a3c', '#5a3318', .007, .46, 1)); T.poe(lenho(T, (1, 0, 0), '#a06a3c', '#5a3318', .007, .46, 2), I(12, 13, 14, 15, 16)); T.poe(lenho(T, (0, 1, 0), '#b98550', '#744720', .006, .48, 3), I(17))
    an = np.arctan2(X, Z); T.poe(lida(mao(pintura_jarro(), 72, .08), (an + math.pi) * RJ, Y, True), I(1)); bu = t.ruido(T.P, .05, 5, 3); T.cor *= (1 + I(1) * (bu - .5) * .30)[..., None]
    T.poe(t.pedra(T, '#b9987a', '#8d6a4c', .03, .86, .0004, 5), I(2)); T.poe(t.pano(T, '#8a3e24', .86, .0012, 6, .4), I(2) * P_(.4, .6, T['no'])); T.poe(terra(T, GESSO, .7, .5, '#b9987a'), I(2) * (Y > .946) * (Y < .958))
    pt = T['pt']; T.poe(terra(T, '#4d8a50', .62, .1, '#2f5c35'), I(3)); T.poe((t.mist(t.lin('#23428c'), t.lin('#e9dcc0'), P_(.42, .10, pt)[..., None]) * np.ones_like(T.P), .58, 0.0, 0.0), I(4)); ve = I(3, 4) * P_(.0010, .0004, A_(X)) * (pt < .92); T.cor *= (1 - .35 * ve)[..., None]; T.poe(t.pano(T, '#a4452c', .86, .0012, 7, .4), I(5)); T.poe(t.pano(T, '#bd9a5c', .86, .0016, 8, .6), I(18))
    F = rv.Folha(1.106, .052, 1200, 1, em_x=False, seed=73, cor='#5a3019', asp=.45); blocos(F, .006, 1.100, .0140, .0380, 58); dour(F, F.mascara(lambda c, q: [mo.ret(c, q, 0, y, 1.106, y + .0026) for y in (.0090, .0404)]), .0009, .001); mao(F, 74, .18); q = I(12) * (N[..., 2] > .8); T.poe(lida(F, X + .553, Y + .026), q); T.poe(lida(F, X + .203, Y + .026), I(14) * (N[..., 2] > .8)); ou = np.maximum(ou, 0)
    T.poe(lenho(T, (0, 1, 0), '#40291c', '#170d08', .005, .34, 9), I(10) * ((Y < -.215) | (Y > .195))); ou = np.maximum(ou, I(10) * ((A_(Y + .213) < .0035) | (A_(Y - .193) < .0035)))
    T.suja('#1c1009', .62, .14, 1 - .5 * I(1, 3, 4)); T.gasta(.42, 1.25, mask=1 - I(3, 4, 5, 18)); T.poe(t.ouro(T, rug=.32, falha=.04), ou > .5); tex = T.fim(ao=.95)
    guarda('festa_jarros', dict(festa_jarros=dict(t=tex)), {'jarros-pe': dict(lods=f.lods(p, frac=.25), anc=dict(boca1=(-.383, .985, 0), boca2=(0, .985, 0), boca3=(.383, .985, 0)))})


# ------------------------------ the chest of the cups ------------------------------
def _aparador(tam):
    from grego import volta
    p = []; ad = lambda *a, **k: poe(p, *a, modelo='aparador-tacas', **k); tb = lambda *a, **k: tabua(p, *a, modelo='aparador-tacas', **k)
    Pd = f.perfil(('p', .001, 0), ('p', .030, 0), ('r', .034, .011, .4, 2), ('p', .031, .012), ('r', .035, .023, .4, 2), ('p', .032, .024), ('r', .037, .037, .4, 2), ('p', .036, .052), h=.0008); ad('pe', cil((Pd[0], np.array([(.031, 0), (.0345, .017), (.037, .035), (.036, .052)])), 14, 7, None, 140), [T4(sx * .600, 0, sz * .145) for sx in (1, -1) for sz in (1, -1)], id=1, gaiola=.004)
    tb('base', 1.330, .062, .410, [T4(0, .081, 0)], r=.005, biz=True, id=2, passo_=.005); tb('arca', 1.280, .358, .360, [T4(0, .291, 0)], r=.003, id=3, faces='xXzZ', passo_=.005, peso=1.55)
    tb('laje', 1.340, .030, .416, [T4(0, .485, 0)], r=.006, biz=True, id=4, passo_=.005, peso=.9); tb('prateleira', 1.300, .022, .352, [T4(0, .7360, -.012)], r=.005, biz=True, id=5, passo_=.005, peso=.8); tb('fundo', 1.250, .468, .016, [T4(0, .734, -.1720)], r=.002, id=6, faces='zZ', passo_=.005, peso=1.0)
    tb('arquitrave', 1.330, .040, .396, [T4(0, .9850, 0)], r=.003, id=7, faces='xXzZy', passo_=.004)
    tz = volta(1.330, .396, [('p', .0, 1.004), ('r', .0, 1.018, .5, 4)], h=.0010, passo_=.004); ad('toro', (tz[0], tz[1], None), None, id=8, gaiola=.004)
    ca = volta(1.330, .386, [('p', .001, 1.018), ('c', .024, 1.078, -.26, 6)], rel=lambda x, L, y, o: .0016 * np.abs(np.cos(x / L * round(L / .0148) * math.pi)) ** .6 * P_(1.018, 1.021, y), h=.0016, passo_=.0022); ad('cavado', (ca[0], ca[1], None), None, id=9, gaiola=.006, peso=1.05); tb('tampo', 1.400, .024, .450, [T4(0, 1.0880, 0)], r=.004, biz=True, id=10, passo_=.005, peso=.8)
    tb('travessa', .040, .840, .012, [T4(x, .5300, -.1840) for x in (-.560, -.187, .187, .560)], r=.003, id=13, faces='xXzyY', passo_=.004, peso=.6)
    # papyrus columns: five stems bound under a closed bud
    y0, y1 = .500, .9655; Ck = f.perfil(('p', .0230, y0), ('r', .0230, y0 + .012, .3, 2), ('p', .0150, y0 + .014), ('c', .0185, y0 + .060, .14, 4), ('p', .0150, y1 - .120), ('p', .0145, y1 - .090), ('c', .0215, y1 - .062, .2, 3), ('c', .0160, y1 - .018, .12, 4), ('p', .0160, y1 - .0165), ('p', .0225, y1 - .0165), ('p', .0225, y1), h=.0010)
    def rc(U, V, an, y): k = P_(y0 + .014, y0 + .018, y) * P_(y1 - .018, y1 - .022, y); a = np.abs(np.cos(an * 2.5)) ** .6; li = sum(np.exp(-(((y - q) / .0032) ** 4)) for q in (y1 - .096, y1 - .104, y1 - .112)); return k * (.0030 * a - .0010) * (1 - np.minimum(li, 1)) + .0016 * np.minimum(li, 1), dict(liga=np.minimum(li, 1), sulco=k * P_(.45, .15, a) * (1 - np.minimum(li, 1)))
    ad('coluna', cil(Ck, 12, 6, rc, 200, tol=.0060), [T4(sx * .628, 0, .165) for sx in (1, -1)] + [T4(sx * .628, 0, -.160, .6) for sx in (1, -1)] + [T4(sx * .212, 0, .165, .3) for sx in (1, -1)], id=11, gaiola=.005, peso=1.15)
    # the doors' knobs, and the cord wound between them
    kn = f.perfil(('p', .010, 0), ('p', .008, .010), ('r', .017, .022, .3, 2), ('r', .001, .031, .3, 3), h=.0007); ad('botao', cil(kn, 12, 6, None, 120, tol=.0080), [T4(x, .300, .180, 0, Q90) for x in (-.262, -.200, .200, .262)], id=12, gaiola=.004); fica(p, 'arca', 'fundo', 'arquitrave', 'toro', 'cavado', 'travessa')
    dens = f.empacota(p, tam, 4); print('  densidade %.0f pontos/m, %d tri' % (dens, sum(len(q.leve.tri()) * len(q.vezes) for q in p)), {q.nome: len(q.leve.tri()) * len(q.vezes) for q in p}, flush=True); return p, f.grava(p, tam, ('liga', 'sulco'), ao_longe=.26, ao_perto=.014), dens


def frente(w=1.280, h=.358):
    """The chest's face: between two arbours of the vine, a tall bouquet of lotus and papyrus; each in its border of stones."""
    F = rv.Folha(w, h, 1000, 1, em_x=False, seed=80, cor='#6b3a1d', asp=.46); cx = w / 2; P = ((.016, .400), (.424, .856), (.880, 1.264)); y0, y1 = .016, h - .016; b = .0165
    for i, (a, z) in enumerate(P):
        cp = F.mascara(lambda c, p: mo.ret(c, p, a, y0, z, y1)); F.z -= cp * .0022; n = round((z - a) / .0215)
        for q in (y0 + .004, y1 - .004 - b): blocos(F, a + .004, z - .004, q, q + b, n)
        for q in (a + .004, z - .004 - b): blocos(F, q, q + b, y0 + .004 + b, y1 - .004 - b, 13, vert=True)
        e = .004 + b + .003; F.pinta(F.mascara(lambda c, p: mo.ret(c, p, a + e, y0 + e, z - e, y1 - e)), ('#e6d5ae', '#1c3f66', '#e6d5ae')[i], 1, .6); dour(F, F.mascara(lambda c, p: c.drawRect(rv.skia.Rect.MakeLTRB(a + e, y0 + e, z - e, y1 - e), rv.traco(.0024, 'square', 'miter'))), .0012, .0014)
        if i != 1:
            s = 1 if i == 0 else -1; m = (a + z) / 2; X = lambda q: m + s * q; Yb, Yt = y0 + e, y1 - e
            ra = [(mo.bez((X(-.145), Yb), (X(-.160), Yb + .10), (X(-.130), Yt - .06), (X(-.090), Yt - .024), 30), [.0095, .0060]), (mo.bez((X(-.092), Yt - .025), (X(-.02), Yt - .006), (X(.07), Yt - .040), (X(.155), Yt - .018), 30), [.0060, .0030]), (mo.bez((X(-.146), Yb + .11), (X(-.11), Yb + .16), (X(-.05), Yb + .15), (X(-.02), Yb + .115), 20), [.0045, .0020]), (mo.bez((X(.030), Yt - .024), (X(.045), Yt - .07), (X(.10), Yt - .10), (X(.140), Yt - .085), 20), [.0036, .0016])]
            fo = [(X(-.128), Yt - .040, .040, .3), (X(-.060), Yt - .030, .042, -.5), (X(.008), Yt - .036, .040, .4), (X(.072), Yt - .038, .042, -.2), (X(.136), Yt - .040, .038, .5), (X(-.115), Yb + .125, .036, -.6), (X(-.030), Yb + .108, .034, .5), (X(.128), Yt - .108, .034, -.4), (X(-.150), Yb + .060, .028, .5)]
            ca = [(X(-.088), Yt - .060, .098), (X(-.022), Yt - .056, .086), (X(.045), Yt - .066, .104), (X(.106), Yt - .058, .090), (X(-.062), Yb + .100, .074), (X(.140), Yb + .126, .070)]; parra(F, fo, ca, ra, .9, 3 + i)
            soma(F, F.mascara(lambda c, p: mo.ret(c, p, a + e + .002, Yb + .001, z - e - .002, Yb + .012)), '#7a4a26', .0008, .002)
        else:
            Yb = y0 + e; st = lambda x, y: mo.bez((cx + x * .06, Yb + .010), (cx + x * .10, Yb + y * .5), (cx + x * .75, Yb + y * .55), (cx + x, Yb + y), 24); H = [(0, .212, .072, 0), (.072, .158, .062, .40), (-.072, .158, .062, -.40), (.128, .098, .052, .72), (-.128, .098, .052, -.72)]; B = [(.036, .196, .044, .12), (-.036, .196, .044, -.12), (.112, .162, .042, .55), (-.112, .162, .042, -.55), (.160, .070, .036, 1.0), (-.160, .070, .036, -1.0)]
            soma(F, F.mascara(lambda c, p: [lin_(c, p, st(x, y), [.0052, .0040]) for x, y, *_ in H + B]), '#6aa765', .0014, .0024); botoes(F, [(cx + x, Yb + y, R, g) for x, y, R, g in B], .9); lotos(F, [(cx + x, Yb + y, R, g) for x, y, R, g in H], .9); soma(F, F.mascara(lambda c, p: [mo.ret(c, p, cx - .017, Yb + .050 + k * .008, cx + .017, Yb + .056 + k * .008) for k in range(3)]), VERM, .0020, .002); dour(F, F.mascara(lambda c, p: [estrela(c, p, cx + x, Yb + y, .0088, .1) for x, y in ((-.150, .238), (.150, .238), (-.098, .246), (.098, .246), (-.172, .165), (.172, .165))]), .001, .0016)
    return mao(F, 81, .20)


def lado_arca(w=.360, h=.358):
    F = rv.Folha(w, h, 1000, 1, em_x=False, seed=84, cor='#6b3a1d', asp=.46); a, b = .016, .0165; F.z -= F.mascara(lambda c, p: mo.ret(c, p, a, a, w - a, h - a)) * .0022
    for q in (a + .004, h - a - .004 - b): blocos(F, a + .004, w - a - .004, q, q + b, 15)
    for q in (a + .004, w - a - .004 - b): blocos(F, q, q + b, a + .004 + b, h - a - .004 - b, 13, vert=True)
    e = a + .0235; F.pinta(F.mascara(lambda c, p: mo.ret(c, p, e, e, w - e, h - e)), '#1c3f66', 1, .6); dour(F, F.mascara(lambda c, p: c.drawRect(rv.skia.Rect.MakeLTRB(e, e, w - e, h - e), rv.traco(.0024, 'square', 'miter'))), .0012, .0014); cx = w / 2; H = [(0, .200, .070, 0), (.076, .140, .056, .32), (-.076, .140, .056, -.32)]; B = [(.040, .150, .040, .16), (-.040, .150, .040, -.16), (.112, .086, .034, .5), (-.112, .086, .034, -.5)]
    soma(F, F.mascara(lambda c, p: [lin_(c, p, mo.bez((cx + x * .3, e), (cx + x * .4, e + y * .4), (cx + x * .9, e + y * .5), (cx + x, e + y), 24), [.0050, .0040]) for x, y, *_ in H + B]), '#6aa765', .0014, .0024); botoes(F, [(cx + x, e + y, R, g) for x, y, R, g in B], .9); lotos(F, [(cx + x, e + y, R, g) for x, y, R, g in H], .9); return mao(F, 85, .20)


def fundo_vide(w=1.250, h=.468):
    """Behind the shelves: the arbour itself, a cane along the top of each and its bunches hanging."""
    F = rv.Folha(w, h, 760, 1, em_x=False, seed=86, cor='#e6d5ae', asp=.66)
    for y1, y0, s in ((h, .254, 5), (.226, .0, 9)):
        rs = np.random.default_rng(s); H = y1 - y0; n = 12; g = w / n; xs = [(k + .5) * g for k in range(n)]; on = lambda x: y1 - .030 - .010 * math.sin(x * 21 + s); q = np.linspace(-.01, w + .01, 160); parra(F, [(x + g * .5 + rs.uniform(-.008, .008), on(x) - .006 + rs.uniform(-.010, .012), .040 + rs.uniform(-.004, .004), rs.uniform(-.6, .6)) for x in xs] + [(x + rs.uniform(-.01, .01), on(x) - .030, .034, rs.uniform(-.8, .8)) for x in xs[::3]], [(x, on(x) - .026 - .010 * (k % 2), H * (.44 if k % 2 else .54)) for k, x in enumerate(xs)], [([(x, on(x)) for x in q], [.0070, .0050])], .7, s)
        F.pinta(F.mascara(lambda c, p: mo.ret(c, p, -.01, y0 + .002, w + .01, y0 + .016)), '#a4452c', .95); F.pinta(F.mascara(lambda c, p: mo.ret(c, p, -.01, y0 + .019, w + .01, y0 + .022)), '#1c3f66', .95)
    return mao(F, 87, .18)


@feito
def festa_aparador(tam=1024):
    p, m, dens = assado('festa_aparador', lambda: _aparador(tam)); T = t.Tela(m, dens); X, Y, Z = (T.P[..., k] for k in range(3)); I = T.id; N = T.NO; ou = np.zeros_like(X); mf = np.zeros_like(X); A_ = np.abs; fr, ex, tr = N[..., 2] > .7, A_(N[..., 0]) > .7, N[..., 2] < -.7
    T.poe(lenho(T, (1, 0, 0), '#7d4a29', '#341a0d', .007, .40, 1)); T.poe(lenho(T, (0, 1, 0), '#40291c', '#170d08', .005, .32, 2), I(1)); T.poe(lenho(T, (0, 0, 1), '#7d4a29', '#341a0d', .007, .40, 3), I(2, 4, 5, 7, 10) * ex)
    ou = np.maximum(ou, I(1) * (((Y > .012) & (Y < .0235)) | (Y > .038))); T.poe(lida(frente(), X + .640, Y + .179), I(3) * fr); la = lado_arca(); T.poe(lida(la, Z * np.sign(-N[..., 0]) + .180, Y + .179), I(3) * ex); T.poe(lida(fundo_vide(), X + .625, Y + .234), I(6) * fr)
    # behind: boards of cedar with their battens
    q = (I(3) + I(6)) * tr; T.alt -= q * np.float32(.0009) * (A_(((Y / .0895) % 1) - .5) > .487); T.cor *= (1 - .7 * q * (A_(((Y / .0895) % 1) - .5) > .488))[..., None]
    mf = np.maximum(mf, I(13) * tr * (A_(X) < .0014)); ou = np.maximum(ou, I(13) * tr * (A_(np.abs(((Y + .42) / .168) % 1 - .5) * .168) < .0055) * (A_(X) < .015))
    # the base, the slabs: a bone line along each edge; the architrave's stones; the cavetto's leaves
    mf = np.maximum(mf, I(2) * (fr | ex | tr) * (A_(A_(Y) - .021) < .0014)); mf = np.maximum(mf, I(4, 5) * (fr | ex) * (A_(Y) < .0013))
    e = np.minimum(np.where(I(10) > 0, .700, np.where(I(4) > 0, .670, .650)) - A_(X), np.where(I(10) > 0, .225, np.where(I(4) > 0, .208, .176)) - A_(Z)); mf = np.maximum(mf, I(4, 5, 10) * (N[..., 1] > .8) * (A_(e - .018) < .0014)); ou = np.maximum(ou, I(10) * (fr | ex | tr) * (A_(Y) < .0085)); ou = np.maximum(ou, I(8))
    F = rv.Folha(1.330, .040, 1100, 1, em_x=False, seed=88, cor='#5a3019', asp=.45); blocos(F, .004, 1.326, .0085, .0315, 62); mao(F, 89, .18); k = I(7) * (fr | ex | tr); u_ = np.where(ex, Z + .198, X + .665); T.poe(lida(F, u_, Y + .020), k); ou = np.maximum(ou, k * ((A_(A_(Y) - .0165) < .0014)))
    k = I(9); u_ = np.where(A_(N[..., 0]) > A_(N[..., 2]), Z / .386 * round(.386 / .0148), X / 1.330 * round(1.330 / .0148)); j = np.floor(u_ + .5).astype(int); q = np.abs(((u_ + .5) % 1) - .5); T.poe(lisa(OSSO, .5, T.P), k)
    for w, cor in enumerate((AZUL, VERDE, VERM)): T.poe(terra(T, cor, .48, .12, EBANO), k * (q < .37) * (j % 3 == w))
    # the columns: green stems, a red binding, a bud of blue and cream; a gilt foot and block
    c = I(11); T.poe(terra(T, '#4c8a4a', .50, .14, OCRE), c); T.poe(terra(T, '#23566a', .50, .14, OCRE), c * (Y > .876) * (Y < .948)); a5 = np.abs(np.cos(np.arctan2(X, Z) * 2.5)); T.poe(terra(T, GESSO, .5, .1, OCRE), c * (Y > .880) * (Y < .935) * (a5 > .93)); T.poe(terra(T, OCRE, .5, .1, OCRE), c * (Y > .512) * (Y < .552) * (a5 > .6) * (Y < .518 + .034 * a5)); T.poe(terra(T, VERM, .5, .1, OCRE), c * P_(.4, .6, T['liga'])); T.cor *= (1 - .45 * c * P_(.3, .9, T['sulco']))[..., None]; ou = np.maximum(ou, c * ((Y < .5125) | (Y > .9485)))
    T.poe(t.marfim(T, OSSO, '#7a4a22', .30), I(12)); T.poe(lisa('#6b4a2c', .5, T.P), I(12) * (A_(np.hypot(X, Z) - .0085) < .0009) * (Y > .02)); T.poe(t.marfim(T, OSSO, '#7a4a22', .34), mf); T.suja('#1c1009', .60, .13, np.where(ou > .5, .3, 1)); T.gasta(.45, 1.25); T.poe(t.ouro(T, rug=.30, falha=.03), ou > .5); tex = T.fim(ao=.95)
    guarda('festa_aparador', dict(festa_aparador=dict(t=tex)), {'aparador-tacas': dict(lods=f.lods(p, frac=.25), anc=dict(apoio1=(0, 1.100, 0, 1.34, .39), nicho1=(0, .500, .010, 1.18, .222, .32), nicho2=(0, .747, .002, 1.18, .212, .32)))})


# ------------------------------ the small things ------------------------------
def _loica(tam):
    tc, jr, pr, gr = [], [], [], []
    # the cup: a lotus in flower on its stalk, sixteen petals that make its wall
    D, C = liso_(('p', .001, 0), ('p', .031, 0), ('r', .033, .0045, .5, 1), meio=[(.033, .0045), (.0285, .0100), (.0150, .0160), (.0078, .0230), (.0072, .0300), (.0125, .0385), (.0250, .0510), (.0345, .0680), (.0415, .0870), (.0465, .1045)], fim=[(.0460, .1070), (.0425, .1050)])
    def rt(U, V, an, y):
        s = np.clip((y - .036) / .064, 0, 1); d = 0 * U; po = 0 * U
        for fa, L, a in ((.5, 1.0, .0010), (0, .92, .0017)): x = np.abs(((an / TAU * 8 + fa) % 1) - .5) * 2; la = np.where(s < L, np.sin(np.pi * np.clip(s / L, 0, 1) ** .62) ** .55, 0); q = np.clip((la * (.98 if fa else .84) - x) / .17, 0, 1); d = np.maximum(d, q * a + (.0005 * np.exp(-(x / .05) ** 2) * (q > .5))); po = np.where(q > .5, 1 if fa else 2, po)
        return d * (y > .036), dict(pt=po * (y > .036) / 2)
    q = [(.0425, .1050), (.0378, .0870), (.0215, .0545), (.001, .0440)]; Ld = f.torno_leve(C, 24); poe(tc, 'taca', (f.torno(D, 420, rt), Ld, longe(C, 12, .0028)), id=1, gaiola=.003, modelo='taca'); poe(tc, 'dentro', (f.torno(f.reparte(f.suave(q, 80), 80), 160, None, (0, TAU), dict(vazio=1)), f.torno_leve(np.array(q), 24, quina=90), longe(np.array(q), 12, .0040, 90)), id=1, gaiola=.003, peso=.7, modelo='taca')
    # the jug: a slender body on a small foot, tall shoulders, a stopper's lip, a long spout that rises and bends like a stalk
    D, C = liso_(('p', .001, 0), ('p', .035, 0), ('r', .037, .0055, .5, 1), meio=[(.037, .0055), (.0310, .0140), (.0185, .0300), (.0165, .0420), (.0230, .0800), (.0355, .1250), (.0480, .1680), (.0505, .1900), (.0440, .2110), (.0270, .2270), (.0188, .2390), (.0180, .2520), (.0235, .2660), (.0310, .2740)], fim=[(.0300, .2765), (.0240, .2750), (.0150, .2600), (.001, .2560)])
    def rj(U, V, an, y):
        s = np.clip((y - .040) / .070, 0, 1); d = 0 * U; po = 0 * U
        for fa, L, a in ((.5, 1.0, .0007), (0, .80, .0013)): x = np.abs(((an / TAU * 7 + fa) % 1) - .5) * 2; la = np.where(s < L, np.sin(np.pi * np.clip(s / L, 0, 1) ** .62) ** .55, 0); q = np.clip((la * .94 - x) / .10, 0, 1); d = np.maximum(d, q * a)
        for c in (.128, .133, .2065, .2115): d = d + .0009 * np.exp(-((y - c) / .0014) ** 2)
        s2 = np.clip((.206 - y) / .046, 0, 1); x = np.abs(((an / TAU * 11) % 1) - .5) * 2; la = np.sqrt(np.clip(1 - s2 ** 2.2, 0, 1)); q = np.clip((la * .92 - x) / .12, 0, 1) * (s2 > 0) * (s2 < 1); return d * (y > .036) + q * .0010 + .00015 * np.sin(an * 21 + y * 300), dict(sulco=np.maximum(P_(.5, 0, q) * (s2 > .02) * (s2 < .98), P_(.0003, 0, d) * (y > .040) * (y < .110)))
    poe(jr, 'jarra', cil((D, C), 20, 10, rj, 420, tol=.0062), id=2, gaiola=.003, modelo='jarra'); B = f.suave([(0, .172, .036), (0, .186, .068), (0, .214, .094), (0, .250, .108), (0, .262, .122), (0, .258, .136)], 120); es = lambda n: np.interp(np.linspace(0, 1, n), [0, .10, .5, .88, .94, 1], [1.9, 1.35, 1.0, .86, 1.15, 1.0])[:, None] * [1, 1]
    lv = f.varre(f.redonda(8, .0068), f.reparte(B, 8), escala=es(8), up=(1, 0, 0)); poe(jr, 'bico', (f.varre(f.redonda(40, .0064), B, escala=es(120), up=(1, 0, 0), relevo=lambda U, V: 0 * U), f.fecha_normais(f.abre(f.Malha(lv.V, lv.tri()), 60), 90), None), id=2, gaiola=.003, modelo='jarra')
    # the plate: shallow, its rim rolled, a lotus wheel in the middle
    D, C = f.perfil(('p', .001, 0), ('p', .058, 0), ('r', .062, .005, .4, 2), ('c', .1120, .0200, -.05, 3), ('r', .1200, .0265, .5, 2), ('p', .1130, .0270), ('c', .0600, .0110, .05, 3), ('p', .001, .0095), h=.0006); poe(pr, 'prato', cil((D, C), 28, 14, lambda U, V, an, y: (.00012 * np.sin(np.sqrt(np.maximum(y, 0)) * 700), {}), 360, tol=.0030), id=3, gaiola=.003, modelo='prato')
    # the collar: it lies in a ring, three rows of petals over one another, the last in the round; its cords at the back
    def coroa(U, V, an, y): return .0, {}
    n = 26; R0, R1 = .078, .118; pb = f.suave([(R0 - .004, .0100), (R0, .0145), (R0 + .012, .0160), (R1, .0115), (R1 + .010, .0070)], 120)
    def rg(U, V, an, y):
        s = V / .056; d = 0 * U; pt = 0 * U
        for a, b, m, h in ((.62, 1.0, 40, .0014), (.34, .68, 34, .0021), (.10, .42, 30, .0027)): w = np.clip((s - a) / (b - a), 0, 1); x = np.abs(((an / TAU * m + .5 * (m == 34)) % 1) - .5) * 2; q = np.clip((np.sqrt(np.clip(1 - w ** 3, 0, 1)) - x) / .3, 0, 1) * (s >= a) * (s < b); d = np.where(q > .05, h * q ** .5, d); pt = np.where(q > .05, dict(zip((40, 34, 30), (.33, .66, 1.0)))[m], pt)
        return d + .0018 * np.exp(-((s - .06) / .05) ** 2) * (.6 + .4 * np.sin(an * 110 + s * 60)), dict(pt=pt)
    poe(gr, 'gola', (f.torno(pb, 900, rg), f.torno_leve(pb[[0, 30, 70, 119]], 32, quina=90), longe(pb[[0, 30, 70, 119]], 16, .003, 90)), id=4, gaiola=.004, modelo='grinalda')
    a, l = petala3(.054, .031, lambda s: (.0085 + .004 * math.sin(s * 2.6) - .0055 * s, R1 - .006 + s * .053), None, esp=.0010, n=(40, 21), cheia=.56, concha=.12); a.F, l.F = [q.F if q.normais()[:, 1].mean() > 0 else q.F[:, ::-1] for q in (a, l)]; l = f.fecha_normais(f.Malha(l.V, l.F, uv=l.uv), 80); poe(gr, 'petala', (a, l, None), [T4(0, .0012 * (k % 2), 0, TAU * (k + .5) / n) for k in range(n)], id=5, gaiola=.004, peso=1.25, modelo='grinalda', sombra=False)
    for s in (1, -1): c = f.suave([(.010 * s, .012, -R0 + .002), (.018 * s, .012, -R0 + .022), (.010 * s, .009, -R0 + .040), (.026 * s, .004, -R0 + .056), (.020 * s, .0032, -R0 + .072)], 90); l = f.varre(f.redonda(4, .0021), f.reparte(c, 8)); poe(gr, 'fita%d' % (s > 0), (f.varre(f.redonda(12, .0020), c, relevo=lambda U, V: .0006 * np.sin(U * 1500 + V / .002)), f.fecha_normais(f.abre(f.Malha(l.V, l.tri()), 60), 100), None), id=6, gaiola=.002, modelo='grinalda')
    G = (tc, jr, pr, gr); p = sum(G, []); dens = f.empacota(p, tam, 4); print('  densidade %.0f pontos/m' % dens, [sum(len(q.leve.tri()) * len(q.vezes) for q in w) for w in G], flush=True); return G, f.grava(p, tam, ('pt', 'vazio', 'sulco'), ao_longe=.06, ao_perto=.006), dens


@feito
def festa_loica(tam=1024):
    G, m, dens = assado('festa_loica', lambda: _loica(tam)); T = t.Tela(m, dens); X, Y, Z = (T.P[..., k] for k in range(3)); I = T.id; N = T.NO; pt = T['pt']; R = np.hypot(X, Z); an = np.arctan2(X, Z); ou = np.zeros_like(X); va = P_(.4, .6, T['vazio'])
    br = lambda cor, r=.30, s=1: (terra(T, cor, r, .04, '#b98a62', s)[0] * (1 + (t.ruido(T.P, .02, s, 3)[..., None] - .5) * .30), r + .10 * (t.ruido(T.P, .012, s + 4, 2) - .5), 0.0, 0.0)      # (blue slip on clay, burnished with a pebble)
    c = I(1); T.poe(br('#2c5f86', .36), c); T.poe(br(GESSO, .42, 3), c * (pt > .3) * (pt < .7)); T.poe(br('#3f7fae', .30, 2), c * (pt > .7)); k = c * (1 - va) * (Y > .036) * (Y < .101); s = (Y - .036) / .066; x = np.abs(((an / TAU * 8) % 1) - .5) * 2; T.cor *= (1 - .40 * k * (pt > .7) * P_(.09, .05, np.abs(x - .30)) * (s < .62) - .4 * k * (pt > .7) * P_(.05, .02, x) * (s < .74))[..., None]; T.poe(br('#4c8a4a', .4, 5), k * (pt > .7) * (s < .20)); T.poe(br('#6b2f1d', .5, 6), c * va); ou = np.maximum(ou, c * ((Y > .1035) | (np.abs(Y - .030) < .0032)) * (1 - va * (Y < .1)))
    j = I(2); T.poe(t.bronze(T, tom=(.62, .37, .16), rug=.32, quanto=.18), j); T.poe((np.array([.050, .030, .018], np.float32) * np.ones_like(T.P), .60, 1.0, 0.0), np.maximum(j * T['sulco'] * .85, j * P_(.0050, .0042, np.sqrt(X ** 2 + (Y - .2580) ** 2)) * (Z > .1345)))
    # the plate: blue slip, a lotus wheel drawn in black, a wreath of petals at its rim
    q = I(3); F = rv.Folha(.24, .24, 1500, 1, em_x=False, seed=95, cor='#3a78a6', asp=.30); o = .12; F.pinta(F.mascara(lambda c_, p: mo.disco(c_, p, o, o, .0640)), '#e2d2ab', 1, .4); fl = [(o + .014 * math.sin(a), o + .014 * math.cos(a), .046, a) for a in np.arange(4) * TAU / 4]; F.pinta(F.mascara(lambda c_, p: [c_.drawCircle(o, o, r, rv.traco(w)) for r, w in ((.0640, .0020), (.0670, .0010), (.0985, .0012))]), '#15151c', .95)
    botoes(F, [(o + .016 * math.sin(a), o + .016 * math.cos(a), .042, a) for a in (np.arange(4) + .5) * TAU / 4], .3, ('#3a78a6', '#23559a', '#4c8a4a')); lotos(F, fl, .3, ('#efe6d0', '#23559a', '#4c8a4a')); F.pinta(F.mascara(lambda c_, p: mo.disco(c_, p, o, o, .0085)), '#a4452c', 1); m_ = F.mascara(lambda c_, p: [pol(c_, p, pet(.0270, .0120, o + .0695 * math.sin(a), o + .0695 * math.cos(a), a, .6)) for a in np.arange(36) * TAU / 36]); F.pinta(m_, '#15151c', .85); F.pinta(F.mascara(lambda c_, p: [pol(c_, p, pet(.0215, .0070, o + .0715 * math.sin(a), o + .0715 * math.cos(a), a, .6)) for a in np.arange(36) * TAU / 36]), '#7fb0cc', .95); mao(F, 96, .16); T.poe(br('#2c5f86', .32, 7), q); T.poe(lida(F, X + .12, .12 - Z), q * (N[..., 1] > .2) * (R < .1155)); ou = np.maximum(ou, q * (R > .1165))
    # the collar: ochre petals at the throat, green leaves, blue cornflowers, cream lotus petals tipped with blue
    g = I(4); T.poe(terra(T, '#365f38', .75, .1, '#24401f'), g)
    for a, cor in ((.33, '#2f58a8'), (.66, '#5a9450'), (1.0, '#d79a35')): T.poe(terra(T, cor, .66, .12, '#7a5a2c', int(a * 9)), g * (np.abs(pt - a) < .1))
    T.poe(t.pano(T, '#a4452c', .85, .0010, 5, .4), g * (R < .0800)); b_ = I(5); T.poe((t.mist(t.lin('#e9dcc0'), t.lin('#3a62b0'), P_(.45, 1.0, pt)[..., None]) * np.ones_like(T.P), .62, 0.0, 0.0), b_); T.cor *= (1 - .22 * b_ * P_(.0009, .0003, np.abs(X)) - .10 * b_ * (np.sin(X * 2600) > .6))[..., None]; T.poe(t.pano(T, '#a4452c', .85, .0010, 6, .4), I(6))
    T.suja('#1a1009', .50, .12, 1 - .6 * I(4, 5)); T.gasta(.14, 1.2, mask=1 - I(4, 5, 6)); T.poe(t.ouro(T, rug=.27, falha=.03), ou > .5); tex = T.fim(ao=.92); nm = ('taca', 'jarra', 'prato', 'grinalda'); guarda('festa_loica', dict(festa_loica=dict(t=tex)), {k: dict(lods=f.lods(w), anc=a) for k, w, a in zip(nm, G, (dict(boca=(0, .104, 0)), dict(bico=(0, .258, .136)), dict(apoio1=(0, .0100, 0, .11, .11)), {}))})


if __name__ == '__main__': A.main()
