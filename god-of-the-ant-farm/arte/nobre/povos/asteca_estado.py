# asteca_estado: the furniture of the state and of the chamber of the Aztec palace that is lived in — the coffer of the feathered
# serpent, the ruler's table, the map's on its drum of the lake, the shelves of the folded books, the treasure's, the scribe's, the bed
# under its cover of feathers, the little temple of the copal, the strong door; what the family has in its rooms; and four small things
# (the group «corte» of the pack, its third file).
#   VENV/bin/python arte/nobre/povos/asteca_estado.py est_cofre [est_mesas est_estantes est_camara est_familia est_porta] [ver] [tinta]   sculpts, bakes, paints (kept in NOBRE_RASCUNHO)
#   VENV/bin/python arte/nobre/povos/asteca_estado.py pacote      writes js/nobre-asteca-corte-3.js
# TAM=512 a quick bake. All of it is made empty: what stands on it, or in it, is the world's to say (the anchors tell where: apoio, a flat
# place [x, y, z, w, d]; nicho, a hole [x, y, z, w, h, d]; gancho, a peg). What is carved and painted is one drawing of the painter-scribe
# (tela.py: a flat colour shut in a black line, cut low), read by the place on the piece; what stands out is a true shape.
import math, os, sys, time, types
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.dirname(AQUI)]
import forma as f, tinta as t, relevo as rv, tela as tl, asteca_plano as ap, asteca_figuras as af
from scipy import ndimage as nd
from atelie import Atelie
from forma import Peca, TAU, mat, rot_x, rot_y, rot_z, v3, u, passo
from grego import outra, volta
from tela import bola, cv, ab, mix
from asteca_plano import VERM, REB, TURQ, OCRE, PLUMA, AZUL, PRETO, CEDRO, JUNCO, BARRO, TINTA, CREME, VERM2, TURQ2, PLUMA2, PLUMA3, OCRE2, VINHO, joia, flor, roseta, concha, serpente
A = Atelie('asteca', herois=('est_cofre',), grupo='corte', sufixo='-3', Q=dict(a=46, n=40, o=42), Q0=dict(a=22, n=15, o=20)); feito, assado, guarda = A.feito, A.assado, A.guarda
TAM = int(os.environ.get('TAM', 1024)); PI = math.pi; q90 = PI / 2; PPM = 900 if TAM > 512 else 600
T_ = lambda p, r, k=0.0, **q: u(f.Tubo(p, r, **q), k)
C_ = lambda a, b, ra, rb, k=0.0: u(f.RoundCone(v3(*a), v3(*b), ra, rb), k)
E_ = lambda c, r, k=0.0: u(f.Ellipsoid(v3(*c), v3(*r)), k)


def M(x=0, y=0, z=0, ry=0.0, rx=0.0, rz=0.0, s=(1, 1, 1)): return mat(rot_y(ry) @ rot_x(rx) @ rot_z(rz), (x, y, z)) @ np.diag([*s, 1.0])
def vira(m, eixo=0): e = np.eye(4); e[eixo, eixo] = -1; return m @ e      # (its picture seen in a glass)
def cantos(x, y, z): return [M(x, y, z), vira(M(-x, y, z)), vira(M(x, y, -z), 2), vira(vira(M(-x, y, -z)), 2)]


# ------------------------------ the bench ------------------------------
class Banca:
    """The pieces by name, the models they make, and where a hand may set things down."""
    def __init__(self): self.p, self.m, self.anc, self.n = {}, {}, {}, 0
    def add(self, n, alta, leve, g=.008, **k): self.n += 1; self.p[n] = Peca(n, alta.marca(z=0) if 'z' not in alta.A else alta, leve, id=self.n, gaiola=g, **k)
    def cx(self, n, w, h, d, r=.004, faces='xXyYzZ', b=0.0, passo_=.007, des=None, **k):
        """A box; des: {face: a drawing} carved into it for true (else a drawing is only read by the painter)."""
        def rel(F, a, b_):
            D = (des or {}).get(F)
            if D is None: return 0 * a
            if F in 'Yy': a, b_ = -a, -b_
            return D.le(D.z, a, b_)
        self.add(n, f.caixa_alta(w, h, d, r, passo_, rel if des else None), f.caixa(w, h, d, b, faces=faces), **k)
    def parte(self, n, w, h, d, nx=2, nz=1, r=.005, faces='XyYzZ', passo_=.008, **k): self.add(n, f.caixa_alta(w, h, d, r, passo_), f.caixa(w / nx, h, d / nz, 0, faces=faces).t(w / nx / 2 if nx > 1 else 0, 0, d / nz / 2 if nz > 1 else 0), **k)   # (a half, or a quarter, of a box: its twins lie beside it as in a glass)
    def torno(self, n, *pf, lados=16, h=.0014, relevo=None, voltas=0, quina=48, **k): P, C = f.perfil(*pf, h=h); self.add(n, f.torno(P, voltas or 180, relevo), f.torno_leve(C, lados, quina=quina), **k)
    def barro(self, n, prims, h, tri, vox=.0036, ang=62, **k): a = f.barro(prims, h, it=2); self.add(n, a, f.leve_de(a, tri, vox, angulo=ang), **k)
    def corte(self, n, w, h, forma, esp=.02, quinas=80, miolo=8, ppm=900, alto=.005, verso=True, **k):
        """A board sawn along an outline (forma(c, p), metres), its edge eased. The sheet has a margin: where the outline touched the sheet's own edge the
        board had no rim, and the light one's looked inwards. The cage reaches the round of a thick board (T-2534)."""
        m = np.pad(rv.Folha(w, h, ppm, 1, em_x=False).mascara(forma) > .5, 2); D = ((nd.distance_transform_edt(m) - nd.distance_transform_edt(~m)) / ppm)[2:-2, 2:-2]; k.setdefault('g', max(.008, esp * .22 + alto + .003)); H = f.domo(np.maximum(nd.gaussian_filter(D, 1), 0), .008) * alto; a, l = f.recorte(H.astype(np.float32), D.astype(np.float32), w, h, esp, quinas=quinas, miolo=miolo, verso=verso); self.add(n, a, l, **k)
    def pele(self, n, P, nu, nv, fu, fv, ref=(0, -5, 0), dentro=False, ang=70, us=None, vs=None, **k):
        """A skin P(u, v) → (points, its own metres), u and v from 0 to 1: a cloth, a basket's wall; it faces away from ref (or to it, dentro). us, vs: where the light one is cut."""
        out = []
        for uu, vv in ((np.linspace(0, 1, fu), np.linspace(0, 1, fv)), (np.linspace(0, 1, nu + 1) if us is None else np.asarray(us), np.linspace(0, 1, nv + 1) if vs is None else np.asarray(vs))):
            Q, w = P(*np.meshgrid(uu, vv, indexing='ij')); g = f.grade(Q, uv=w); N = g.normais(); g = f.grade(Q, uv=w, vira=(np.einsum('ij,ij->i', N, g.V - np.asarray(ref, float)).mean() < 0) != dentro, A=dict(u=w[..., 0].ravel(), v=w[..., 1].ravel())); out.append(g)
        self.add(n, out[0], f.fecha_normais(f.Malha(out[1].V, out[1].F, None, out[1].uv), ang), **k)
    def monta(self, nome, *ps, anc=None): self.m[nome] = [(p, [np.eye(4)] if not v else list(v)) for p, *v in ps]; self.anc[nome] = anc


def assa(fns, tam):
    b = Banca(); t0 = time.time(); dono = {}
    for fn in fns: fn(b); print('  %s: %.0f s' % (fn.__name__, time.time() - t0), flush=True)
    for m, ps in b.m.items():
        for n, v in ps: dono.setdefault(n, (m, v))
    for n in b.p: assert n in dono, 'solta: ' + n; b.p[n].modelo, b.p[n].vezes = dono[n]
    L = list(b.p.values()); dens = f.empacota(L, tam, 4); r = {m: [outra(b.p[n], *v) for n, v in ps] for m, ps in b.m.items()}
    print('  densidade %.0f; %s' % (dens, {k: sum(len(q.leve.tri()) * len(q.vezes) for q in v) for k, v in r.items()}), flush=True); return r, f.grava(L, tam, ('z', 'u', 'v'), ao=20, ao_longe=.25, ao_perto=.015), dens, b.anc


def poda(V, N, UV, F, max_):
    """A far level with its smallest loose bits left out (a sawn shell, a peg: under a point from there) until it is as light as it must be."""
    if len(F) <= max_: return V, N, UV, F
    _, iv = np.unique(np.round(V, 4), axis=0, return_inverse=True); iv = iv.ravel(); G_ = iv[F]; pai = np.arange(iv.max() + 1)
    while True:                                                        # (what touches is one bit)
        m = pai[G_].min(1); novo = pai.copy()
        for k in range(3): np.minimum.at(novo, G_[:, k], m)
        novo = novo[novo]
        if (novo == pai).all(): break
        pai = novo
    c = pai[G_[:, 0]]; fica = np.ones(len(F), bool); tam = {q: np.ptp(V[F[c == q]].reshape(-1, 3), axis=0).max() for q in np.unique(c)}
    for q in sorted(tam, key=tam.get):
        if fica.sum() <= max_: break
        fica[c == q] = False
    F = F[fica]; u, inv = np.unique(F, return_inverse=True); return V[u], N[u], UV[u], inv.reshape(F.shape)


def niveis(v, frac=.22):
    """A model's levels: from afar its boards stay the whole boxes they are (a decimation takes them apart and loses a shelf's sides); only what is
    round or sawn is made of fewer faces (frac: how many of them). What is few faces already has one level alone."""
    for q in v:
        if len(q.leve.tri()) <= 12: q.longe = q.leve
    L = f.lods(v, frac=frac)[:1] if sum(len(q.leve.tri()) * len(q.vezes) for q in v) <= 400 and all(q.longe is not None for q in v) else f.lods(v, frac=frac)
    if len(L) > 1: L[1] = poda(*L[1], int(.3 * len(L[0][3]) + 60))
    return L


def entrega(set_, r, T): tex = T.fim(ao=.92); guarda(set_, {set_: dict(t=tex)}, {k: dict(lods=niveis(v), anc={a: [round(float(x), 4) for x in c] for a, c in (r[3][k] or {}).items()} or None) for k, v in r[0].items()})


# ------------------------------ a drawing: what is painted and cut on a face ------------------------------
class Des:
    """The scribe's sheet w × h done and read: its height, colour, roughness, metal, how much of it covers, and how deep each point lies."""
    def __init__(self, w, h, fn, fundo=REB, seed=1, ppm=None, cobre=True, corte=.0012, vario=.10, pena=.3, em_x=False):
        p = ppm or PPM; self.w, self.h = w, h; T = tl.Tela(w, h, int(round(w * p)), int(round(h * p)), fundo, 2, em_x, False, seed); T.pena = pena; fn(T); F = T.folha(corte=corte, vario=vario, mao=.0002); q = lambda a: a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2, *a.shape[2:]).mean((1, 3)).astype(np.float32)
        self.z, self.c, self.r, self.m = q(F.z), q(F.c), q(F.r), (q(F.m) > .5).astype(np.float32); self.k = np.ones_like(self.z) if cobre else q((F.ids > 0).astype(np.float32)); self.ao = rv.horizonte(self.z, p, p, (.003, .008, .02, .05), em_x, False).astype(np.float32); self.x = em_x
    def le(self, I, x, y, o=1): return f.le_img(I, np.asarray(x) + self.w / 2, np.asarray(y) + self.h / 2, self.w, self.h, self.x, o)


class Tinta(t.Tela):
    """The painter's table: the woods, the paints, the woven reed, a drawing laid on a face; the gold kept for last."""
    def __init__(self, r): super().__init__(r[1], r[2]); self.ou = np.zeros_like(self.rug); self.n = {p.nome: p.id for ps in r[0].values() for p in ps}; self.X, self.Y, self.Z = (self.P[..., i] for i in range(3)); self.N = self.NO
    def i(self, *n): return self.id(*[self.n[k] for k in n])
    def so(self, m, fn):
        """A material laid where the mask says, worked out at those points alone (the noises are what costs)."""
        m = np.broadcast_to(np.asarray(m, np.float32), self.rug.shape); q = np.nonzero(m > .004)
        if not len(q[0]): return self
        V = types.SimpleNamespace(**{k: getattr(self, k)[q][:, None] for k in ('P', 'C', 'AO', 'AOP', 'fundo', 'aresta', 'NO')}, dens=self.dens); c, r, me, h = fn(V); k = m[q][:, None]; um = lambda a: np.broadcast_to(np.asarray(a, np.float32), k.shape)
        self.cor[q] = (self.cor[q][:, None] * (1 - k[..., None]) + np.broadcast_to(c, (*k.shape, 3)) * k[..., None])[:, 0]
        for n, v in (('rug', r), ('met', me), ('alt', h)): a = getattr(self, n); a[q] = (a[q][:, None] * (1 - k) + um(v) * k)[:, 0]
        return self
    def pau(self, n, eixo=(0, 1, 0), tom='cedro', so=1.0): n = (n,) if isinstance(n, str) else n; cl, es, ru = dict(cedro=('#a5623a', '#5a2c17', .46), escuro=('#6d3c22', '#321a0e', .48), claro=('#c18a55', '#7d4c28', .50))[tom]; self.so(self.i(*n) * so, lambda V: t.madeira(V, eixo, cl, es, rug=ru))
    def tin(self, m, c, rug=.62, g=.12, sob='#8a5a38'): self.so(m, lambda V: t.tinta_terra(V, c, rug, g, sob))
    def pedra(self, m, c='#dcc4a0', e='#a98a66', rug=.74): self.so(m, lambda V: t.pedra(V, c, e, .10, rug, .0007))
    def ouro(self, m): self.ou = np.maximum(self.ou, m)
    def face(self, n, D, eixo='Z', x0=0.0, y0=0.0, so=1.0, alto=1.0, vira=False):
        """The drawing over the faces of a piece that look along ±eixo (or one side alone, '+Z'), its middle at (x0, y0) of the piece. alto 0: the relief is already in the bake."""
        a = eixo[-1]; j = 'XYZ'.index(a); N = self.N[..., j]; sg = np.where(N > 0, 1.0, -1.0); m = self.i(*((n,) if isinstance(n, str) else n)) * (np.abs(N) > .55) * so
        if eixo[0] in '+-': m = m * ((N > 0) == (eixo[0] == '+'))
        x, y = {'Z': (sg * self.X, self.Y), 'X': (-sg * self.Z, self.Y), 'Y': (self.X, -self.Z)}[a]; self.papel(D, -x if vira else x, y, m, x0, y0, alto)
    def papel(self, D, x, y, m, x0=0.0, y0=0.0, alto=1.0):
        """The drawing read at (x, y) of its own metres, inside the mask m."""
        x, y = x - x0, y - y0
        if not D.x: m = m * (np.abs(x) <= D.w / 2 + .004) * (np.abs(y) <= D.h / 2 + .004)
        q = np.nonzero(m > .004)
        if not len(q[0]): return
        m, x, y, P = m[q], x[q], y[q], self.P[q]; L = lambda I: D.le(I, x, y); c = np.stack([L(D.c[..., i]) for i in range(3)], -1); k = m * L(D.k); g = L(D.m) > .5; z = L(D.z) * alto; mao_ = 1 + (t.ruido(P, .05, 3, 4) - .5) * .34; w = passo(.70, .82, t.ruido(P, .03, 8, 4) + .05 * self.aresta[q]) * .8 * ~g
        c = c * mao_[:, None]; c = c + (c * .5 + t.lin('#b98f5e') * .4 - c) * w[:, None]; a = k * (1 - g); self.cor[q] = self.cor[q] * (1 - a[:, None]) + c * a[:, None]; self.rug[q] += (np.clip(L(D.r) + .06 * (mao_ - 1), .3, .95) - self.rug[q]) * a; self.met[q] *= 1 - a; self.alt[q] = np.where(k > .5, z, self.alt[q]); self.ou[q] = np.maximum(self.ou[q], k * g)
        if alto: s = 1 - m * (1 - L(D.ao)); self.AO[q] *= s; self.fundo[q] = np.clip(np.maximum(self.fundo[q], passo(.8, .3, s) * .8), 0, 1)
    def esteira(self, m, x, y, w=.012, cor=JUNCO, cor2='#8d6a3a', faixas=None, fino=3):
        """Woven reed: strips w wide, over two and under two, each of a few split stems; faixas(i, j, over) → {colour: mask}, the dyed strips."""
        i, j = np.floor(x / w), np.floor(y / w); fx, fy = x / w - i - .5, y / w - j - .5; so = ((i + j) % 4) < 2; a, b = np.where(so, fx, fy), np.where(so, fy, fx); k = np.where(so, i * 7 + 13 * np.floor((j - i) / 4), j * 11 + 5 * np.floor((i + j) / 4)); h = np.abs(np.sin(k * 12.9898) * 43758.5) % 1; al = np.sqrt(np.clip(1 - (np.abs(a) * 2) ** 4, 0, 1)); st = np.abs(np.sin(a * PI * fino)) ** .5
        c = t.lin(cor)[None, None] * (.72 + .5 * h[..., None]); c = c * (1 - .28 * (ruido_(self.P, .08, 4) > .62)[..., None])
        for q, mm in (faixas(i, j, so) if faixas else {}).items(): c = t.mist(c, t.lin(q) * (.75 + .4 * h[..., None]), mm)
        c = t.mist(t.lin(cor2) * .30, c, np.clip(al * 1.15 - .1, 0, 1) * (.75 + .25 * st)); c = c * (1 - .10 * np.abs(b)[..., None]); self.poe((np.clip(c, 0, .8), .72 + .1 * h, 0.0, (al * (.7 + .3 * st) - .30 * np.abs(b * 2) ** 2) * min(.0022, w * .16)), m)
    def pano(self, m, x, y, cor, w=.0036, listras=None):
        """Cotton: its weave seen near, the dyed threads (listras(x, y) → {colour: mask})."""
        q = np.sin(x * TAU / w) * np.sin(y * TAU / w); n = t.ruido(self.P, .06, 6, 4); c = t.lin(cor) * (1 + (n[..., None] - .5) * .28)
        for k, mm in (listras(x, y) if listras else {}).items(): c = t.mist(c, t.lin(k) * (1 + (n[..., None] - .5) * .3), mm)
        self.poe((np.clip(c * (1 + .07 * q[..., None]), 0, .78), .88, 0.0, q * .0003), m)
    def fecha(self, k=.55, falha=.03, sujo='#20130b'): self.suja(sujo, k, .10, np.where(self.ou > .5, .25, 1)); self.gasta(.35, 1.22); self.poe(t.ouro(self, rug=.32, falha=falha), self.ou); return self


ruido_ = lambda P, e, s: t.ruido(P, e, s, 3)
R_ = lambda T, x0, y0, x1, y1, cor, z=.002, red=.0012, omb=.004, **k: T.forma(tl.caixa(x0, y0, x1, y1), cor, z, red, omb, tom=0, **k)


def moldura(T, q=.0, w=.012, cor=VERM, ouro=True, z=.004, cor2=None):
    """A frame round the sheet: a painted fillet, a gilt line within, and the ground sunk inside it."""
    W, H = T.w, T.h
    for k, (a, b, c, h) in enumerate(((q, q + w, cor, z), (q + w, q + w + .004, None if ouro else cor2 or CREME, z * .8))):
        for r in ((a, a, W - a, b), (a, H - b, W - a, H - a), (a, a, b, H - a), (W - b, a, W - a, H - a)): (T.ouro(tl.caixa(*r), h, .0010, .002) if c is None else R_(T, *r, c, h, .0012, .003))
    return q + w + .004


def discos(T, x0, x1, y, r, n, cores=(TURQ, CREME, VERM), ouro=False, z=.003, k=.35): [joia(T, x0 + (x1 - x0) * (i + .5) / n, y, r, z, cores, ouro, k) for i in range(n)]


def greca_(T, x0, x1, y0, y1, n, c1=VERM, c2=TURQ, z=.003):
    """The stepped fret: a stair that climbs to its hook, light and dark answering."""
    w = (x1 - x0) / n; h = y1 - y0; s = h / 5
    for i in range(n):
        X = x0 + i * w; g = w / 8; esc = [(X, y0)] + [p for q in range(4) for p in ((X + g * q, y0 + s * (q + 1)), (X + g * (q + 1), y0 + s * (q + 1)))] + [(X + g * 4, y0)]; T.forma(esc, c1, z, .0010, .003, linha=(h * .028, TINTA))
        gx = X + g * 4.5; T.forma([(gx, y0 + s * .0), (gx + g * 3, y0), (gx + g * 3, y1 - s * .6), (gx + g * .1, y1 - s * .6), (gx + g * .1, y0 + s * 1.7), (gx + g * 1.7, y0 + s * 1.7), (gx + g * 1.7, y0 + s * 2.6), (gx + g * 1.0, y0 + s * 2.6), (gx + g * 1.0, y1 - s * 1.5), (gx + g * 2.2, y1 - s * 1.5), (gx + g * 2.2, y0 + s * .9), (gx, y0 + s * .9)], c2, z, .0010, .003, linha=(h * .024, TINTA))


# ------------------------------ the coffer of the serpent ------------------------------
def d_cofre_frente(T):
    """Two feathered serpents that rise to a great disc, on the pale stone."""
    W, H = T.w, T.h; moldura(T, 0, .016, VERM, True, .010); x, y = W / 2, H * .53
    for vi in (False, True):
        L = T.em(W if vi else 0, 0, 1, 0, vi); P = tl.mo.curva([(.285, .052), (.17, .052), (.075, .058), (.050, .105), (.095, .145), (.165, .150), (.178, .190), (.120, .225), (.075, .255), (.085, .310), (.135, .318)], 14); serpente(L, P, .0215, -1, .010, TURQ, TURQ2, pl=2.0, passo=.62, ln=.0028, kc=3.7, joias=0, lingua=False)
    [roseta(T, X, Y, .017, 8, CREME, VERM2, .008, .0016) for X in (.040, W - .040) for Y in (.375, .235)]; ap_sol(T, x, y, .118)


def ap_sol(T, x, y, R, z=.010):
    """The great disc: plumes all round it, its rings, a flower of gold at its heart."""
    L = T.em(x, y)
    for i in range(24): a = TAU * i / 24; tl.pena(L, (math.cos(a) * R * .70, math.sin(a) * R * .70), a, R * (.62 if i % 2 else .48), R * .235, (PLUMA2, VERM2)[i % 2], z + (.001 if i % 2 else .003), 0, (.0024, TINTA), CREME if i % 2 else OCRE2, None, .72)
    T.forma(bola(x, y, R * .80, n=60), VERM, z + .006, .004, .010, linha=(.003, TINTA)); [T.forma(bola(x + math.cos(a) * R * .67, y + math.sin(a) * R * .67, R * .066, n=16), CREME, z + .008, .0025, .005, linha=(.002, TINTA)) for a in np.arange(20) * TAU / 20]
    T.ouro(bola(x, y, R * .56, n=52), z + .011, .003, .008, linha=(.003, TINTA)); T.forma(bola(x, y, R * .46, n=48), TURQ, z + .011, .003, .010, linha=(.0026, TINTA)); roseta(T, x, y, R * .42, 8, CREME, VERM, z + .013, .0022)


def d_cofre_lado(T):
    """A serpent coiled on itself, its head in the middle; maize at the corners."""
    W, H = T.w, T.h; moldura(T, 0, .016, VERM, True, .010); n = 150; a = np.linspace(0, TAU * 1.95, n); r = np.interp(a, [0, TAU * 1.95], [.178, .045]); P = np.stack([W / 2 + np.cos(a - q90) * r * 1.12, H * .5 + np.sin(a - q90) * r * .90], 1); serpente(T, P[:-10], .0225, -1, .010, TURQ, TURQ2, pl=1.7, passo=.62, ln=.0028, kc=3.3, lingua=False)
    for sx in (0, 1):
        for sy in (0, 1): G = T.em(.050 if not sx else W - .050, .046 if not sy else H - .046, .042, (0, PI)[sy]); flor(G, cor=VERM2, z=.008, linha=.055)


def d_cofre_aba(W, h=.070):
    def fn(T): R_(T, 0, 0, W, .010, VERM, .004); R_(T, 0, h - .010, W, h, VERM, .004); T.ouro(tl.caixa(0, .010, W, .0135), .003, .001, .002); T.ouro(tl.caixa(0, h - .0135, W, h - .010), .003, .001, .002); n = int(round(W / .062)); discos(T, .012, W - .012, h / 2, .0185, n, z=.004, k=.55); [T.forma(cv([(x, h / 2 - .010), (x + .0045, h / 2), (x, h / 2 + .010), (x - .0045, h / 2)], 4), OCRE, .003, .002, .004, linha=(.0016, TINTA)) for x in .012 + (W - .024) * np.arange(1, n) / n]
    return Des(W, h, fn, PLUMA3, 5, corte=.0010)


def espira(n):
    """The way of the great serpent on the lid: its tail outside, two turns that rise, the neck that comes out over the front."""
    a = np.linspace(0, TAU * 2.05, n); s = a / a[-1]; r = np.interp(s, [0, .5, .85, 1], [1, .80, .40, .16]); x = np.sin(a + .5) * .215 * r; z = np.cos(a + .5) * .165 * r; y = .030 + .010 * passo(.30, .7, s) + .050 * passo(.45, .92, s); k = passo(.90, 1, s); return np.stack([x * (1 - k * .8), y + k * .012, z * (1 - k * .2) + k * .055], 1)


def cabeca3(b, n='s-cabeca', tri=1150):
    """The serpent's head, looking along +Z, the neck at the origin: the snout rolled up, the brow a scroll, the fangs, the tongue between them."""
    P = [C_((0, 0, -.018), (0, .004, .026), .034, .034), T_([(0, .002, .020), (0, .000, .058), (0, .004, .084)], [.033, .028, .021], .010), T_([(0, .012, .078), (0, .034, .092), (0, .050, .078), (0, .041, .062)], [.013, .0115, .0095, .006], .004), C_((0, -.022, -.004), (0, -.045, .062), .020, .013, .006)]
    for s in (1, -1): P += [T_([(s * .026, .016, .046), (s * .033, .034, .030), (s * .029, .046, .008), (s * .021, .042, -.006), (s * .022, .032, .000)], [.007, .0085, .009, .007, .0045], .003), E_((s * .0285, .015, .030), (.0085, .0105, .0115), .0012), C_((s * .017, -.012, .070), (s * .018, -.040, .066), .0062, .0022, .001), C_((s * .018, -.012, .046), (s * .019, -.031, .044), .0050, .0020, .001), E_((s * .010, .012, .098), (.0065, .005, .006), .002)]
    P += [T_([(0, -.030, .046), (0, -.032, .082), (0, -.046, .104)], [.010, .010, .008], .002, achata=((0, 1, 0), .45))] + [T_([(0, -.045, .101), (s * .008, -.056, .112), (s * .013, -.071, .113)], [.0065, .005, .002], .002) for s in (1, -1)]
    b.barro(n, P, .0014, tri, .0024, g=.007, peso=1.35)


def couro(U, V):
    """The serpent's coat: small plumes lapped like tiles, their tips to the tail → how far along its plume, how far from its rib (0 … 1), which row, which plume."""
    w = TAU * .0335 / 10; li = 200 - U / (w * .98); i = np.floor(li); j = V / w + .5 * (i % 2); return li - i, np.abs(j - np.floor(j) - .5) * 2, i, np.floor(j)
def _ponta(fu): return np.sqrt(np.clip(1 - np.clip((fu - .45) / .55, 0, 1) ** 2, 0, 1))


def cofre(b):
    """The hero of the treasury: warm stone carved on five faces, and the serpent itself asleep on the lid, its head over the edge."""
    Df, Dl = (Des(w, .42, fn, '#e4cda4', s, corte=.0016) for w, fn, s in ((.64, d_cofre_frente, 2), (.54, d_cofre_lado, 3))); Dw, Dz = d_cofre_aba(.70), d_cofre_aba(.60); b.D = dict(f=Df, l=Dl, w=Dw, z=Dz)
    b.cx('c-frente', .64, .42, .54, .005, 'zZ', passo_=.0022, des=dict(Z=Df, z=Df), g=.050, peso=1.0); b.cx('c-lado', .64, .42, .54, .005, 'xX', passo_=.0022, des=dict(X=Dl, x=Dl), g=.050); b.cx('c-aba', .70, .07, .60, .005, 'xXyYzZ', passo_=.0022, des=dict(X=Dz, x=Dz, Z=Dw, z=Dw), g=.014, peso=.95)
    b.cx('c-pe', .66, .026, .56, .005, 'xXYzZ', peso=.7); b.cx('c-pe2', .16, .032, .14, .005, 'xXzZY', peso=.7); b.cx('c-laje', .60, .026, .50, .006, 'xXzZY', b=.004, peso=.85)
    n = 1500; C = espira(n); s = np.linspace(0, 1, n); e = np.interp(s, [0, .05, .30, .85, 1], [.42, .62, 1, 1, .92]); sec = f.redonda(72, .0335); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])[-1]; w = TAU * .0335 / 10
    G = {}
    def rel(U, V): G.update(u=U.ravel(), v=V.ravel()); fu, fv, _, _ = couro(U, V); dentro = fv < _ponta(fu); return .0052 * dentro * (.30 + .70 * fu) * np.sqrt(np.clip(1 - (fv * .92) ** 2, 0, 1)) + .0012 * (fv < .13) * dentro
    alta = f.varre(sec, C, e, (0, 1, 0), relevo=rel, tampas=False); alta.A.update(G); k = np.unique(np.linspace(0, n - 1, 60).astype(int)); leve = f.varre(f.redonda(9, .0355), C[k], e[k], (0, 1, 0), tampas=False)
    b.add('s-corpo', alta, f.fecha_normais(leve, 80), g=.012, peso=1.35)
    cabeca3(b); H = C[-1] + [0, .004, .012]; ro = [[], []]                       # (the two rows of its ruff, the small one before the great)
    for q, (N_, R0, inc, dz) in enumerate(((11, .026, .30, -.022), (10, .024, .55, -.010))):
        for i in range(N_): ro[q].append(M(0, 0, dz) @ M(rz=-((i + .5) / N_ * PI * 1.24 - PI * .62)) @ M(0, R0, 0, 0, -(q90 - inc) * .55 - .15) @ np.diag([(1, .84)[q], (1, .68)[q], (1, .84)[q], 1]))
    b.add('s-pena', f.pena(.074, .025, 0, .16, (60, 25)), _pl(.074, .025), g=.006, peso=1.3)
    b.torno('s-guizo', ('p', .001, 0), ('p', .009, 0), ('r', .013, .010, .5, 2), ('p', .010, .017), ('r', .012, .027, .5, 2), ('p', .009, .033), ('r', .010, .042, .5, 2), ('p', .006, .049), ('p', .001, .060), lados=9, peso=1.0); t0 = C[0]; d = C[0] - C[12]; ry = math.atan2(d[0], d[2]); Mc = M(*H, 0, .10, 0, (1.28, 1.28, 1.28))
    b.monta('cofre', ('c-frente', M(0, .268)), ('c-lado', M(0, .268)), ('c-pe', M(0, .045)), ('c-pe2', *cantos(.25, .016, .21)), ('c-aba', M(0, .513)), ('c-laje', M(0, .561)), ('s-corpo', M(0, .574)), ('s-cabeca', M(0, .574) @ Mc), ('s-pena', *[M(0, .574) @ Mc @ m for m in ro[0] + ro[1]]), ('s-guizo', M(t0[0], .574 + t0[1] - .010, t0[2], ry, q90)), anc=None)


def _pl(L, w): q = f.pena(L, w * 1.06, 0, .16, (4, 3)); q.uv = np.stack([q.V[:, 0] + w, q.V[:, 1]], 1); return f.fecha_normais(q, 80)


@feito
def est_cofre(tam=TAM):
    r = assado('est_cofre', lambda: assa((cofre,), tam)); T = Tinta(r); Df, Dl = (Des(w, .42, fn, '#e4cda4', s, corte=.0016) for w, fn, s in ((.64, d_cofre_frente, 2), (.54, d_cofre_lado, 3))); Dw, Dz = d_cofre_aba(.70), d_cofre_aba(.60)
    T.pedra(T.i('c-frente', 'c-lado', 'c-aba', 'c-pe', 'c-pe2', 'c-laje')); T.face('c-frente', Df, 'Z', alto=0); T.face('c-lado', Dl, 'X', alto=0); T.face('c-aba', Dw, 'Z', alto=0); T.face('c-aba', Dz, 'X', alto=0); T.tin(T.i('c-pe') * (np.abs(T.N[..., 1]) < .5), VERM); T.tin(T.i('c-laje') * (np.abs(T.N[..., 1]) < .6), VERM)
    q = np.maximum(np.abs(T.X) - .30, np.abs(T.Z) - .25); m = T.i('c-laje') * (T.N[..., 1] > .6); T.tin(m * (q > -.034) * (q < -.012), TURQ); T.tin(m * (np.abs(q + .023) < .0045), CREME); T.ouro(m * ((np.abs(q + .036) < .002) | (np.abs(q + .010) < .002))); q = np.maximum(np.abs(T.X) - .35, np.abs(T.Z) - .30); m = T.i('c-aba') * (T.N[..., 1] > .6); T.tin(m * (q > -.013), VERM)
    T.ouro(T.i('c-aba') * (np.abs(T.N[..., 1]) > .6) * (np.maximum(np.abs(T.X) / .35, np.abs(T.Z) / .30) > 1.02))
    # the serpent: each plume its colour, its pale rib and tip; dark where one goes under the next
    m = T.i('s-corpo'); fu, fv, i, j = couro(T['u'], T['v']); k = (i + 2 * j) % 5; de = fv < _ponta(fu); T.tin(m, PLUMA3, .6, .02, '#0e3a2c')
    for q, c in enumerate((PLUMA, PLUMA2, TURQ, PLUMA, PLUMA2)): T.tin(m * (k == q) * de, c, .50, .06, '#e4cda4')
    T.tin(m * de * (fv > _ponta(np.clip(fu + .22, 0, 1))), OCRE2, .5, .05); T.tin(m * de * (fv < .10) * (fu < .80), CREME, .5, .03); T.tin(m * passo(-.55, -.70, T.N[..., 1]), OCRE, .55, .06)
    hd = T.i('s-cabeca'); X, Y, Z = np.abs(T.X), T.Y, T.Z; T.tin(hd, TURQ, .48, .06, '#e4cda4'); T.tin(hd * passo(-.016, -.026, Y - .0) * (Z < .09), OCRE, .5, .06); T.tin(hd * (Y > .024) * (Z < .055) * (X > .012), VERM, .48, .06); T.ouro(hd * (Y > .024) * (Z > .058))
    bo = hd * (Y < -.012) * (Y > -.045) * (Z > .025) * (X < .016); T.tin(bo, VINHO, .5, .02); T.tin(hd * (Z > .084) * (Y < -.026), VERM2, .45, .04); T.tin(hd * (X > .0135) * (X < .026) * (Y < -.0245) * (Y > -.042) * (Z > .040) * (Z < .078), '#efe6cf', .36, .02)
    ol = hd * (X > .0290) * (np.hypot(Y - .015, Z - .030) < .0098); T.tin(ol, '#f2ead6', .25, 0); T.tin(ol * (np.hypot(Y - .014, Z - .032) < .0052), PRETO, .15, 0)
    p = T.i('s-pena'); y = T.Y; T.tin(p, PLUMA, .55, .04); T.tin(p * (y > .034), PLUMA2, .5, .04); T.tin(p * (y > .056), OCRE2, .55, .04); T.tin(p * (np.abs(T.X) < .0016), CREME, .5, .02); T.tin(T.i('s-guizo'), OCRE, .5); T.fecha(.60); entrega('est_cofre', r, T)


# ------------------------------ the tables ------------------------------
def quatro(y): return [M(0, y), vira(M(0, y)), vira(M(0, y), 2), vira(vira(M(0, y)), 2)]


def gabinete(b):
    """The ruler's: a cedar top edged with shell on two stepped stands, a serpent's head at each foot, the garden of the quetzals between them."""
    b.parte('g-tampo', 1.6, .044, .80, faces='XyYzZ'); b.cx('g-aba', 1.46, .058, .68, .003, 'xXzZ', peso=.85); b.cx('g-pilar', .085, .514, .50, .005, 'xXzZ', peso=1.05)
    b.cx('g-deg1', .17, .052, .66, .005, 'xXzZY', peso=.7); b.cx('g-deg2', .13, .046, .58, .005, 'xXzZY', peso=.7); b.cx('g-painel', 1.10, .42, .028, .004, 'zZyY', peso=1.15); b.cx('g-trava', 1.06, .05, .06, .005, 'zZyY', peso=.6)
    cabeca3(b, 'g-cabeca', 560); y = .716; k = 1.02
    b.monta('mesa-gabinete', ('g-tampo', M(0, .738), vira(M(0, .738))), ('g-aba', M(0, y - .029)), ('g-pilar', M(.62, .355), vira(M(-.62, .355))), ('g-deg1', M(.62, .026), M(-.62, .026)), ('g-deg2', *[M(s * .62, h) for s in (1, -1) for h in (.075, y - .058 - .023)]), ('g-painel', M(0, .395, .15)), ('g-trava', M(0, .075, .15)),
        ('g-cabeca', *[M(sx * .62, .074, sz * .285, 0 if sz > 0 else PI, 0, 0, (k * 1.35, k, k * .82)) for sx in (1, -1) for sz in (1, -1)]), anc=dict(apoio1=(0, .76, -.02, 1.38, .60), apoio2=(-.52, .76, .16, .40, .30), apoio3=(.52, .76, .16, .40, .30)))


def d_borda(w, h, q=.075, campo=None):
    """A table's top: the border of cut shell and turquoise let in the cedar, a gilt line on each side of it; the wood bare in the middle."""
    def fn(T):
        for a, b_, c in ((.010, .016, None), (.016, q - .006, CREME), (q - .006, q, None)):
            for r in ((a, a, w - a, b_), (a, h - b_, w - a, h - a), (a, a, b_, h - a), (w - b_, a, w - a, h - a)): (T.ouro(tl.caixa(*r), .0012, .0008, .002) if c is None else R_(T, *r, c, .0008, .0008, .002))
        a, c = .021, q - .011; nx, nz = max(4, int(round((w - 2 * q) / .115))), max(2, int(round((h - 2 * q) / .115)))
        for y0 in (a, h - c): greca_(T, q, w - q, y0, y0 + c - a, nx, VERM, TURQ, .0016)
        for vi in (0, 1):
            for i in range(nz): L = T.em(w - q * .5 if vi else q * .5, q + (h - 2 * q) * (i + .5) / nz); L.forma([(0, .030), (.022, 0), (0, -.030), (-.022, 0)], TURQ if i % 2 else VERM, .0016, .0012, .004, linha=(.0016, TINTA)); L.forma([(0, .015), (.011, 0), (0, -.015), (-.011, 0)], CREME, .0026, .0010, .003, linha=(.0014, TINTA))
        for X in (q * .52, w - q * .52): [joia(T, X, Y, .022, .002, (TURQ, CREME, VERM), True, .4) for Y in (q * .52, h - q * .52)]
        if campo: campo(T)
    return Des(w, h, fn, CEDRO, 7, cobre=False, corte=.0008, ppm=min(PPM, 700))


def d_jardim(w, h):
    """The garden: a flowering maize between two quetzals, a mountain stream under it."""
    def fn(T):
        q = moldura(T, 0, .014, VERM, True, .006); R_(T, q, q, w - q, .070, TURQ, .003); [T.linha(np.stack([np.linspace(q, w - q, 160), .034 + i * .013 + .004 * np.sin(np.linspace(0, 60 + 9 * i, 160))], 1), .0024, CREME) for i in range(3)]; [concha(T.em(x, .040, .018), .8, .006, .07) for x in np.linspace(.10, w - .10, 7)]
        af.milho(T.em(w / 2, .066, .30)); [flor(T.em(w / 2 + s * .085, .078, .045), cor=VERM2, z=.004, linha=.06) for s in (1, -1)]; [af.quetzal(T.em(w / 2 + s * .225, .200, .195, 0, s > 0)) for s in (1, -1)]; [af.maguey(T.em(w / 2 + s * .465, .066, .26, 0, s > 0)) for s in (1, -1)]; [af.borboleta(T.em(w / 2 + s * .44, .345, .075, s * .3, s > 0)) for s in (1, -1)]; [af.tagete(T.em(w / 2 + s * .325, .066, .16), 5) for s in (1, -1)]
    return Des(w, h, fn, '#ecd3a0', 8, corte=.0010)


def d_pilar(w, h):
    """The stand's side: the great disc, a flower above and below it."""
    def fn(T):
        moldura(T, 0, .014, OCRE, True, .006); ap_sol(T, w / 2, h / 2, .135, .005); [flor(T.em(X, Y, .042, 0 if Y < h / 2 else PI), cor=OCRE, cor2=VERM, z=.004, linha=.06) for X in (.062, w - .062) for Y in (.050, h - .050)]
    return Des(w, h, fn, VERM, 9, corte=.0012)


def d_faixa(w, h, n=None, fundo=PLUMA3, cor=VERM, ouro=False, cores=(TURQ, CREME, VERM), r=.30):
    """A band of the ringed discs between two fillets."""
    def fn(T): e = h * .13; R_(T, 0, 0, w, e, cor, .003); R_(T, 0, h - e, w, h, cor, .003); T.ouro(tl.caixa(0, e, w, e + .0030), .0022, .0008, .002); T.ouro(tl.caixa(0, h - e - .0030, w, h - e), .0022, .0008, .002); m = n or max(1, int(round(w / (h * .86)))); discos(T, 0, w, h / 2, h * r, m, cores, ouro, .0025, .45)
    return Des(w, h, fn, fundo, 5, corte=.0010)


def mapa(b):
    """The map's: a wide clear top on a stone drum carved with the lake, two steps under it."""
    b.parte('m-tampo', 1.8, .046, 1.2, 2, 2, faces='XYZy', peso=.92); b.cx('m-aba', 1.62, .064, 1.02, .003, 'xXzZ', peso=.85); b.D2 = D = d_lago(TAU * .40, .43)
    b.torno('m-tambor', ('p', .400, .150), ('p', .400, .580), lados=32, h=.0030, voltas=900, relevo=lambda U, V, an, y: D.le(D.z, an * .40 - D.w / 2, y - .365), g=.024, peso=1.15); b.torno('m-aro', ('p', .30, 0), ('p', .425, 0), ('p', .432, .006), ('p', .432, .026), ('p', .425, .032), ('p', .30, .032), lados=32, peso=.75); b.torno('m-colo', ('p', .405, .612), ('p', .405, .622), ('c', .56, .735, .45, 4), ('p', .56, .741), lados=32, peso=.8)
    b.parte('m-deg1', 1.24, .070, .98, 2, 2, faces='XYZ', peso=.62); b.parte('m-deg2', 1.06, .050, .92, 2, 2, faces='XYZ', peso=.62); b.torno('m-prego', ('p', .030, 0), ('p', .030, .004), ('r', .018, .013, .5, 3), ('p', .016, .013), ('r', .001, .021, .5, 3), lados=14, peso=.8)
    b.monta('mesa-mapa', ('m-tampo', *quatro(.827)), ('m-aba', M(0, .772)), ('m-tambor', M()), ('m-aro', M(0, .118), M(0, .580)), ('m-colo', M()), ('m-deg1', *quatro(.035)), ('m-deg2', *quatro(.095)), ('m-prego', *[M(x, .035, .49, 0, q90) for x in (-.5, -.25, 0, .25, .5)], *[M(x, .035, -.49, 0, -q90) for x in (-.5, -.25, 0, .25, .5)], *[M(s * .62, .035, z, 0, 0, -s * q90) for s in (1, -1) for z in (-.33, 0, .33)]),
        anc=dict(apoio1=(0, .85, 0, 1.58, .98), mapa=(0, .85, 0, 1.58, .98)))


def d_lago(w, h):
    """The lake round the drum: reeds, herons, fish and turtles, lilies of the water, the waves under all."""
    def fn(T):
        R_(T, -w, 0, w * 2, .115, TURQ, .004)
        for i in range(5): x = np.linspace(0, w, 700); T.linha(np.stack([x, .014 + i * .021 + .0045 * np.sin(x / w * TAU * (22 + i) + i)], 1), .0030, (CREME, TURQ2)[i % 2])
        for i in range(8):
            x = w * (i + .5) / 8
            if i % 2: af.garca(T.em(x, .085, .225, 0, i % 4 == 1)); af.peixe(T.em(x + .105, .055, .17, 0, i % 4 == 1), jeito=i // 2 % 2)
            else: af.juncos(T.em(x, .095, .255), 7, 2 + i, .012); af.juncos(T.em(x + .050, .095, .20), 5, 5 + i, .012); (af.tartaruga if i % 4 else af.peixe)(T.em(x - .035, .045, .17))
            flor(T.em(w * (i + 1.) / 8, .118, .040), cor=CREME, cor2=VERM2, z=.012, linha=.06); (af.borboleta if i % 2 else af.colibri)(T.em(w * (i + 1.) / 8 + .012, .310, .085 if i % 2 else .115, .15 * (-1) ** i, i % 4 > 1))
        R_(T, -w, 0, w * 2, .010, VERM, .007); R_(T, -w, h - .012, w * 2, h, VERM, .007); T.ouro(tl.caixa(-w, h - .017, w * 2, h - .012), .006, .001, .002)
    return Des(w, h, fn, '#e6cf9f', 11, em_x=True, corte=.0012, ppm=min(PPM, 800))


def escriba(b):
    """The scribe's: a cedar top on four carved posts, painted boards at its sides, a mat of reed for a shelf, a low rail at the back."""
    b.parte('e-tampo', 1.0, .036, .60, faces='XyYzZ'); b.cx('e-aba', .90, .066, .50, .003, 'xXzZ', peso=.85); b.cx('e-perna', .058, .614, .058, .005, 'xXzZ', peso=.9); b.cx('e-pe', .092, .034, .092, .004, 'xXzZY', peso=.7); b.cx('e-lado', .018, .340, .392, .003, 'xXyY', peso=1.0); b.cx('e-pratel', .800, .016, .40, .003, 'yYzZ', peso=.8); b.cx('e-costa', .92, .034, .020, .003, 'xXzZY', peso=.7)
    b.monta('mesa-escriba', ('e-tampo', M(0, .732), vira(M(0, .732))), ('e-aba', M(0, .681)), ('e-perna', *[M(x, .341, z) for x in (.425, -.425) for z in (.225, -.225)]), ('e-pe', *[M(x, .017, z) for x in (.425, -.425) for z in (.225, -.225)]), ('e-lado', M(.425, .440, 0), vira(M(-.425, .440, 0))), ('e-pratel', M(0, .245, 0)), ('e-costa', M(0, .733 + .034, -.282, s=(1, .99, 1)) if False else M(0, .7335, -.282, s=(1.0, .97, 1))), anc=dict(apoio1=(0, .75, .02, .84, .44), apoio2=(0, .253, 0, .76, .36)))


def d_colibri(w, h):
    def fn(T): moldura(T, 0, .012, VERM, True, .005); af.tagete(T.em(w * .28, .030, .24), 6); af.colibri(T.em(w * .60, h * .56, .25)); af.tagete(T.em(w * .74, .030, .19), 5)
    return Des(w, h, fn, '#ecd3a0', 12, corte=.0010)


def poste(T, n, eixo='Y', r=.029, cores=(VERM, CREME, TURQ)):
    """A square post counted in painted rings, a gilt line between them, the cedar bare in its middle."""
    m = T.i(n); y = T.Y - T.Y[m > .5].min(); H = y[m > .5].max(); d = np.minimum(y, H - y); q = 0.0
    for c, w in ((cores[0], .030), (None, .005), (cores[1], .016), (cores[2], .026), (cores[1], .016), (None, .005), (cores[0], .012)): k = m * (d >= q) * (d < q + w); T.ouro(k) if c is None else T.tin(k, c, .55, .08); q += w


def pinta_cabeca(T, n):
    hd = T.i(n); X, Y, Z = np.abs(T.X), T.Y, T.Z; T.tin(hd, TURQ, .48, .06, '#e4cda4'); T.tin(hd * passo(-.016, -.026, Y) * (Z < .09), OCRE, .5, .06); T.tin(hd * (Y > .024) * (Z < .055) * (X > .012), VERM, .48, .06); T.ouro(hd * (Y > .024) * (Z > .058)); T.tin(hd * (Y < -.012) * (Y > -.045) * (Z > .025) * (X < .016), VINHO, .5, .02); T.tin(hd * (Z > .084) * (Y < -.026), VERM2, .45, .04)
    T.tin(hd * (X > .0135) * (X < .026) * (Y < -.0245) * (Y > -.042) * (Z > .040) * (Z < .078), '#efe6cf', .36, .02); ol = hd * (X > .0290) * (np.hypot(Y - .015, Z - .030) < .0098); T.tin(ol, '#f2ead6', .3, 0); T.tin(ol * (np.hypot(Y - .014, Z - .032) < .0052), PRETO, .2, 0)


@feito
def est_mesas(tam=TAM):
    r = assado('est_mesas', lambda: assa((gabinete, mapa, escriba), tam)); T = Tinta(r); X, Y, Z = T.X, T.Y, T.Z; N = T.N
    T.pau(('g-tampo', 'm-tampo', 'e-tampo', 'g-trava', 'g-painel', 'm-aba', 'e-pratel', 'e-costa'), (1, 0, 0)); T.pau(('g-pilar', 'e-perna', 'e-lado'), (0, 1, 0)); T.pau(('g-deg1', 'g-deg2', 'e-pe'), (0, 0, 1), 'escuro'); T.pedra(T.i('m-tambor', 'm-aro', 'm-colo', 'm-deg1', 'm-deg2'))
    T.face('g-tampo', d_borda(1.6, .80), '+Y'); T.face('m-tampo', d_borda(1.8, 1.2, .090), '+Y'); T.face('e-tampo', d_borda(1.0, .60, .058), '+Y')
    for n in ('g-tampo', 'm-tampo', 'e-tampo'): l = T.i(n) * (np.abs(N[..., 1]) < .5); T.tin(l, VERM); T.ouro(l * (np.abs(Y) < .0035))
    T.face('g-aba', d_faixa(1.46, .058), 'Z'); T.face('g-aba', d_faixa(.68, .058), 'X'); T.face('m-aba', d_faixa(1.62, .064, fundo=AZUL, cores=(CREME, VERM, OCRE)), 'Z'); T.face('m-aba', d_faixa(1.02, .064, fundo=AZUL, cores=(CREME, VERM, OCRE)), 'X'); T.face('e-aba', d_faixa(.90, .066), 'Z'); T.face('e-aba', d_faixa(.50, .066), 'X')
    T.face('g-painel', d_jardim(1.10, .42), '+Z'); l = T.i('g-painel') * (N[..., 2] < -.6); T.tin(l * (np.maximum(np.abs(X) / .55, (np.abs(Y) + .34) / .55) > .955), VERM); T.ouro(l * (np.abs(np.maximum(np.abs(X) - .55, np.abs(Y) - .21) + .028) < .002)); T.face('g-pilar', d_pilar(.50, .514), 'X'); l = T.i('g-pilar') * (np.abs(N[..., 2]) > .6); T.tin(l, TURQ); T.ouro(l * (np.abs(np.abs(X) - .030) < .0025))
    for n, c in (('g-deg1', VERM), ('g-deg2', OCRE), ('e-pe', VERM)): T.tin(T.i(n) * (np.abs(N[..., 1]) < .6), c)
    pinta_cabeca(T, 'g-cabeca'); poste(T, 'e-perna'); T.face('e-lado', d_colibri(.392, .340), 'X'); m = T.i('e-pratel') * (np.abs(N[..., 1]) > .6); T.esteira(m, X, Z, .014, faixas=lambda i, j, so: {VERM: (np.abs(i % 14 - 6.5) < 1) * so, TURQ: (np.abs(i % 14 - 6.5) < 2.1) * (np.abs(i % 14 - 6.5) > 1.0) * ~so}); T.tin(T.i('e-pratel') * (np.abs(N[..., 1]) < .6), VERM); T.tin(T.i('e-costa') * (np.abs(N[..., 2]) > .6), VERM)
    D = d_lago(TAU * .40, .43); a = np.arctan2(X, Z) % TAU; T.papel(D, a * .40 - D.w / 2, Y - .365, T.i('m-tambor') * (np.hypot(N[..., 0], N[..., 2]) > .3), alto=0); m = T.i('m-colo'); T.tin(m * (Y < .7345), VERM); k = np.floor(a / TAU * 40); d = np.abs(a / TAU * 40 - k - .5) * 2; s = (Y - .622) / .112; T.tin(m * (d < .84 * np.sqrt(np.clip(1 - np.clip(s, 0, 1) ** 6, 0, 1))) * (Y > .626) * (Y < .733) * (k % 2 == 0), PLUMA2); T.tin(m * (d < .84 * np.sqrt(np.clip(1 - np.clip(s, 0, 1) ** 6, 0, 1))) * (Y > .626) * (Y < .733) * (k % 2 == 1), CREME); T.ouro(m * (Y > .7345) + m * (Y < .620)); T.tin(m * (d < .05) * (Y > .632) * (Y < .725), TINTA)
    m = T.i('m-aro') * (np.hypot(X, Z) > .42); T.tin(m, OCRE); T.tin(m * (np.abs((a / TAU * 44) % 1 - .5) < .16) * (np.abs(Y - .016) < .009), VERM); T.tin(T.i('m-deg1') * (np.abs(N[..., 1]) < .6), VERM); T.tin(T.i('m-deg2') * (np.abs(N[..., 1]) < .6), TURQ); R = np.hypot(X, Z); m = T.i('m-prego'); T.tin(m, CREME); T.tin(m * (R < .0235), TURQ); T.ouro(m * (R < .0165))
    T.fecha(.55); entrega('est_mesas', r, T)


# ------------------------------ the shelves and the cupboard ------------------------------
def merlao(c, p):
    """A stepped merlon, half a shell cut at its heart."""
    c.drawPath(tl.mo.via([(.0, 0), (.20, 0), (.20, .055), (.165, .055), (.165, .105), (.130, .105), (.130, .155), (.070, .155), (.070, .105), (.035, .105), (.035, .055), (0, .055)], True), p)


def concha_c(c, p):
    """A shell sawn across: low, wide, its lip scalloped flute by flute."""
    L = [(.062, 0), (.138, 0), (.146, .026)] + [(.10 + (.088 + .010 * abs(math.sin(q * PI * 7 / 2.0))) * math.cos(a) * 1.0, .052 + (.112 + .012 * abs(math.sin(q * PI * 7 / 2.0))) * math.sin(a)) for q, a in zip(np.linspace(0, 2, 57), np.linspace(-.18, PI + .18, 57))] + [(.054, .026)]; c.drawPath(tl.mo.via(L, True), p)


def arquivo(b):
    """The archive: two carved boards and one between them, four rows of shelves for the folded books, cut shells along its top."""
    b.cx('a-pe', 1.6, .070, .45, .005, 'xXzZY', peso=.6); b.cx('a-pe2', 1.54, .050, .41, .005, 'xXzZ', peso=.6); b.cx('a-lado', .050, 1.65, .39, .004, 'xXzZ', peso=.92); b.cx('a-meio', .034, 1.65, .36, .004, 'xXzZ', peso=.62); b.cx('a-tabua', 1.44, .028, .36, .004, 'yYzZ', peso=.62); b.cx('a-fundo', 1.46, 1.62, .012, .002, 'zZ', peso=.42); b.cx('a-corni', 1.6, .094, .45, .004, 'xXyYzZ', peso=.95); b.corte('a-concha', .20, .21, concha_c, .034, 26, 5, 800, .006, peso=.9)
    y0, h = .120, .404; nz = {'nicho%d' % (i + 1): (sx * .3685, y0 + .028 + h * (i // 2), .01, .690, h - .034, .34) for i, sx in ((i, (-1, 1)[i % 2]) for i in range(8))}
    b.monta('estante-arquivo', ('a-pe', M(0, .035)), ('a-pe2', M(0, .095)), ('a-lado', M(.735, y0 + .825, -.005), vira(M(-.735, y0 + .825, -.005))), ('a-meio', M(0, y0 + .825, -.015)), ('a-tabua', *[M(0, y0 + .014 + h * i, -.015) for i in range(5)]), ('a-fundo', M(0, y0 + .82, -.200)), ('a-corni', M(0, 1.812)), ('a-concha', *[M(-.69 + .23 * i, 1.857, .10) for i in range(7)]), anc=nz)


def tesouro(b):
    """The treasure's: thick cedar ends stepped like a stair, three deep shelves, the quetzals on the boards behind, merlons on top."""
    b.cx('t-pe', 1.6, .080, .50, .006, 'xXzZY', peso=.6); b.cx('t-lado', .085, .74, .46, .005, 'xXyYzZ', peso=.92); b.cx('t-lado2', .070, .72, .36, .005, 'xXzZ', peso=.92); b.cx('t-tabua', 1.36, .036, .44, .004, 'yYzZ', peso=.62); b.cx('t-tabua2', 1.40, .036, .36, .004, 'yYzZ', peso=.62); b.cx('t-fundo', 1.40, .332, .014, .002, 'zZ', peso=1.05); b.cx('t-corni', 1.6, .100, .44, .005, 'xXyYzZ', peso=.8); b.corte('t-merlao', .20, .155, merlao, .050, 16, 5, 800, .004, peso=.8); b.torno('t-disco', ('p', .036, 0), ('p', .036, .005), ('r', .024, .013, .5, 3), ('p', .021, .013), ('r', .001, .024, .5, 3), lados=16, peso=.9)
    y0 = .080; b.monta('estante-tesouro', ('t-pe', M(0, .040)), ('t-lado', M(.7425, y0 + .37, .0), vira(M(-.7425, y0 + .37, .0))), ('t-lado2', M(.735, y0 + 1.10, -.05), vira(M(-.735, y0 + 1.10, -.05))), ('t-tabua', M(0, y0 + .018, .0), M(0, y0 + .360, 0), M(0, y0 + .722, 0)), ('t-tabua2', M(0, y0 + 1.090, -.05), M(0, y0 + 1.442, -.05)), ('t-fundo', M(0, y0 + 1.266, -.222), vira(M(0, y0 + .906, -.222)), M(0, y0 + .541, -.222), vira(M(0, y0 + .189, -.222))), ('t-corni', M(0, 1.590, -.02)), ('t-merlao', *[M(-.60 + .30 * i, 1.640 + .0, .08) for i in range(5)]), ('t-disco', *[M(s * .7425, y0 + y_, .23, 0, q90) for s in (1, -1) for y_ in (.10, .37, .64)], *[M(s * .735, y0 + y_, .13, 0, q90) for s in (1, -1) for y_ in (.86, 1.10, 1.34)]),
        anc=dict(nicho1=(0, .116, .0, 1.34, .32, .42), nicho2=(0, .458, 0, 1.34, .34, .42), nicho3=(0, .820, -.04, 1.38, .33, .34), nicho4=(0, 1.188, -.04, 1.38, .33, .34)))


def armario(b):
    """The cupboard: a cedar frame, two doors of woven reed with a carved disc at the heart of each, stepped feet."""
    b.cx('r-corpo', 1.02, 1.46, .43, .004, 'xXzYy', peso=.55); b.cx('r-frente', 1.02, 1.46, .02, .004, 'Z', peso=.8); b.cx('r-porta', .455, 1.36, .024, .004, 'xXyYZ', peso=1.0); b.cx('r-pe', .20, .070, .46, .005, 'xXzZ', peso=.6); b.cx('r-pe2', 1.06, .050, .46, .005, 'xXzZY', peso=.6); b.cx('r-corni', 1.10, .096, .50, .005, 'xXyYzZ', peso=.8); b.cx('r-topo', .96, .080, .40, .005, 'xXzZY', peso=.7)
    b.torno('r-disco', ('p', .110, 0), ('p', .110, .006), ('r', .096, .015, .5, 3), ('p', .078, .015), ('p', .076, .010), ('p', .056, .010), ('r', .001, .026, .35, 4), lados=24, peso=.95); b.torno('r-pux', ('p', .010, 0), ('p', .010, .010), ('r', .020, .020, .5, 2), ('r', .001, .032, .5, 3), lados=10, peso=.8)
    b.monta('armario', ('r-corpo', M(0, .85, -.015)), ('r-frente', M(0, .85, .200)), ('r-porta', M(.236, .85, .222), vira(M(-.236, .85, .222))), ('r-pe', M(.40, .035), M(-.40, .035)), ('r-pe2', M(0, .095)), ('r-corni', M(0, 1.628)), ('r-topo', M(0, 1.716)), ('r-disco', M(.236, .88, .234, 0, q90), M(-.236, .88, .234, 0, q90)), ('r-pux', M(.052, .80, .234, 0, q90), M(-.052, .80, .234, 0, q90)), anc=dict(apoio1=(0, 1.756, 0, .90, .34)))


def d_ripa(w, h, cor=VERM):
    """The upright board of a shelf: a maize that climbs it, birds at its flowers, the frame gilt."""
    def fn(T):
        moldura(T, 0, .014, cor, True, .005); e = min(w * 1.5, .42); n = max(1, int(round(h / (w * 1.32))))
        for i in range(n):
            y = .02 + (h - .04) * i / n; H = (h - .04) / n; L = T.em(w / 2, y, H * .92); (af.milho(L), af.colibri(T.em(w * .76, y + H * .70, w * .52, 0, i % 2 == 1)) if i % 2 else af.borboleta(T.em(w * .77, y + H * .78, w * .16, .2))) if i % 2 == 0 else (af.maguey(T.em(w / 2, y + .01, w * .95), flor_=True), af.colibri(T.em(w * .30, y + H * .80, w * .50)))
            roseta(T, w * .18, y + H * .14, w * .06, 8, CREME, VERM2, .004, .0018); roseta(T, w * .84, y + H * .14, w * .06, 8, CREME, VERM2, .004, .0018)
    return Des(w, h, fn, '#e9cd97', 13, corte=.0011, ppm=min(PPM, 700))


def d_quetzais(w, h):
    """The board behind a treasure's shelf: the disc between two quetzals, magueys at the ends."""
    def fn(T): moldura(T, 0, .013, VERM, True, .004); ap_sol(T, w / 2, h * .50, .092, .004); [af.quetzal(T.em(w / 2 + s * .30, .105, .165, 0, s > 0)) for s in (1, -1)]; [af.maguey(T.em(w / 2 + s * .55, .018, .22, 0, s > 0), flor_=False) for s in (1, -1)]; [af.borboleta(T.em(w / 2 + s * .56, .275, .045, s * .3, s > 0)) for s in (1, -1)]; [roseta(T, w / 2 + s * .19, y, .022, 8, CREME, VERM2, .004, .002) for s in (1, -1) for y in (.055, .275)]
    return Des(w, h, fn, '#d9b271', 14, corte=.0009, ppm=min(PPM, 700))


def tabua_de(T, n, h, cor=VERM):
    """A shelf's front edge: red, cream dots, a gilt line under."""
    m = T.i(n) * (np.abs(T.N[..., 2]) > .6); T.tin(m, cor); T.tin(m * (np.hypot((T.X / .046) % 1 - .5, T.Y / .046) < .17), CREME); T.ouro(m * (T.Y < -h / 2 + .005))


@feito
def est_estantes(tam=TAM):
    r = assado('est_estantes', lambda: assa((arquivo, tesouro, armario), tam)); T = Tinta(r); X, Y, Z = T.X, T.Y, T.Z; N = T.N
    T.pau(('a-lado', 'a-meio', 't-lado', 't-lado2', 'r-corpo', 'r-frente', 'r-porta'), (0, 1, 0)); T.pau(('a-tabua', 't-tabua', 't-tabua2', 'a-corni', 't-corni', 't-fundo', 'r-corni', 'r-topo'), (1, 0, 0)); T.pau(('a-pe', 'a-pe2', 't-pe', 'r-pe', 'r-pe2'), (1, 0, 0), 'escuro')
    for n, w, h, ex in (('a-lado', .39, 1.65, 'X'), ('t-lado', .46, .74, 'X'), ('t-lado2', .36, .72, 'X')): T.face(n, d_ripa(w, h, VERM if n[0] == 'a' else TURQ), ex)
    for n in ('a-lado', 'a-meio'): m = T.i(n) * (np.abs(N[..., 2]) > .6); T.tin(m, TURQ); k = np.abs((Y / .070) % 1 - .5); T.tin(m * (np.abs(X) < .016 * (1 - k * 2) + .002), CREME)
    for n in ('t-lado', 't-lado2'): m = T.i(n) * (np.abs(N[..., 2]) > .6); T.tin(m, VERM); T.ouro(m * (np.abs(np.abs(X) - .026) < .0024))
    T.face('a-corni', d_faixa(1.6, .094, 17), 'Z'); T.face('a-corni', d_faixa(.45, .094, 5), 'X'); T.face('t-corni', d_faixa(1.6, .100, 16, VERM, TURQ, True, (OCRE, CREME, VERM)), 'Z'); T.face('t-corni', d_faixa(.44, .100, 4, VERM, TURQ, True, (OCRE, CREME, VERM)), 'X'); T.face('r-corni', d_faixa(1.10, .096, 11), 'Z'); T.face('r-corni', d_faixa(.50, .096, 5), 'X')
    tabua_de(T, 'a-tabua', .028); tabua_de(T, 't-tabua', .036, TURQ); tabua_de(T, 't-tabua2', .036, TURQ); T.esteira(T.i('a-fundo'), X, Y, .030, '#d6b672', faixas=lambda i, j, so: {VERM: ((j + 200) % 14 < 2) * so, PLUMA: ((j + 200) % 14 == 2) * ~so}); T.face('t-fundo', d_quetzais(1.40, .332), '+Z')
    m = T.i('a-concha'); T.tin(m, CREME, .5, .1); a = np.arctan2(X, Y + .03); R = np.hypot(X, Y - .012); a = np.arctan2(X, Y - .012); T.tin(m * (np.abs((a / .52) % 1 - .5) < .09) * (R > .060) * (R < .142), '#b9734d'); T.tin(m * (R < .054), VERM2); T.ouro(m * (np.abs(R - .057) < .004)); m = T.i('t-merlao'); T.tin(m, TURQ); T.tin(m * (Y > .100), CREME); T.tin(m * (Y < .012), OCRE); T.ouro(m * (np.hypot(X, Y - .052) < .021) * (np.abs(N[..., 2]) > .5)); T.tin(m * (np.hypot(X, Y - .052) < .012), VERM)
    R = np.hypot(X, Z); m = T.i('t-disco'); T.tin(m, CREME); T.ouro(m * (R < .0215)); m = T.i('r-disco'); T.tin(m, TURQ); a = np.arctan2(X, Z); T.tin(m * (R < .078) * (R > .056), CREME); T.tin(m * (np.abs(R - .067) < .0065) * (np.abs((a / TAU * 20) % 1 - .5) < .26), VERM); T.ouro(m * (R < .0565) + m * (R > .107)); T.ouro(T.i('r-pux'))
    T.face('r-corpo', Des(.43, 1.46, lambda q: (moldura(q, .018, .012, TURQ, True, .004), [ap_sol(q, .215, y, .105, .003) for y in (.40, 1.06)], [flor(q.em(.215, y, .055, g), cor=VERM2, z=.003, linha=.05) for y, g in ((.10, 0), (.73, 0), (1.36, PI))]), CEDRO, 15, cobre=False), 'X')
    for n in ('a-pe', 't-pe', 'r-pe'): T.tin(T.i(n) * (np.abs(N[..., 1]) < .6), VERM)
    for n in ('a-pe2', 'r-pe2'): T.tin(T.i(n) * (np.abs(N[..., 1]) < .6), OCRE)
    m = T.i('r-porta') * (N[..., 2] > .6); d = np.maximum(np.abs(X) - .2275, np.abs(Y) - .68); T.esteira(m * (d < -.060), X, Y, .024, faixas=lambda i, j, so: {VERM: (((i + j) % 8) == 0), PLUMA: (((i - j) % 8) == 0) * so}); T.ouro(m * (np.abs(d + .057) < .0028)); T.tin(m * (d > -.012), VERM); T.alt += m * (d > -.057) * .004; T.tin(T.i('r-topo') * (np.abs(N[..., 1]) < .6), VERM); m = T.i('r-topo') * (np.abs(N[..., 1]) < .6); T.tin(m * (np.abs(Y) < .022), TURQ); T.ouro(m * (np.abs(np.abs(Y) - .024) < .002))
    m = T.i('r-frente') * (np.abs(X) > .47); T.tin(m, TURQ); T.fecha(.55); entrega('est_estantes', r, T)



# ------------------------------ the chamber ------------------------------
def colcha(a, z0, b_, y, queda, r=.045, fz=1.0, amp=.012, seed=1, vinco=None):
    """A cover laid over a mattress 2a wide, from z0 to its foot b_, y its top: it falls at the sides and at the foot, folds in what hangs, is pressed where one lies. → P for Banca.pele, and how wide and long it is."""
    S = a + queda; L = (b_ - z0) + queda; rg = np.random.default_rng(seed); fa = rg.random(6) * TAU
    def dobra(q, lim):                                                 # (along one way: how far out, how far down)
        o = np.abs(q) - (lim - r); th = np.clip(o / r, 0, q90); ex = np.maximum(o - r * q90, 0); return np.where(o > 0, lim - r + r * np.sin(th), np.abs(q)) * np.sign(q), np.where(o > 0, r * (1 - np.cos(th)), 0) + ex
    def P(U, V):
        s = (U * 2 - 1) * S; t_ = z0 + V * L; X, dx = dobra(s, a); Z, dz = dobra(np.maximum(t_, 0), b_); Z = np.where(t_ > 0, Z, t_); dz = np.where(t_ > 0, dz, 0); d = np.maximum(dx, dz) + .25 * np.minimum(dx, dz); k = passo(r * .6, queda * .75, d)
        gx = amp * k * (np.sin(t_ * 21 + fa[0] + 1.2 * np.sin(t_ * 5 + fa[1])) + .45 * np.sin(t_ * 47 + fa[2])); gz = amp * k * (np.sin(s * 23 + fa[3] + 1.2 * np.sin(s * 6 + fa[4])) + .45 * np.sin(s * 51 + fa[5])); X = X + np.sign(s) * (gx * (dx > dz * .5) + .05 * dx * k + amp * k); Z = Z + (gz * (dz > dx * .5) + .05 * dz * k + amp * k) * (t_ > 0)
        topo = 1 - passo(0, r, d); Y = y - d + topo * (.007 * np.cos(np.clip(s / a, -1, 1) * PI * (2 if a > .5 else 1)) * (-1 if a > .5 else 1) + .0035 * np.sin(t_ * 9 + 2 * np.sin(s * 5 + fa[1])) * np.sin(s * 7 + fa[0]) + .0022 * np.sin(t_ * 31 + s * 17 + 3 * np.sin(s * 8)))
        return np.stack([X, Y, Z], -1), np.stack([s, t_], -1)
    o = lambda lim, tot: [lim - r, lim - r * .30, lim + r * .4, (lim + tot) / 2, tot]; us = sorted([.5 + sg * q / S / 2 for sg in (1, -1) for q in [a * .33] + o(a, S)] + [.5]); vs = [0, .28 * (b_ - z0) / L, .55 * (b_ - z0) / L, .8 * (b_ - z0) / L] + [(q - z0) / L for q in o(b_, b_ + queda)]
    return P, np.clip(us, 0, 1), np.clip(vs, 0, 1), S, L


def por_pele(b, n, c, **k): fino = lambda us, m: np.unique(np.concatenate([np.linspace(a_, b_, m, endpoint=False) for a_, b_ in zip(us[:-1], us[1:])] + [[1.0]])); b.pele(n, c[0], 0, 0, 430, 430, us=c[1], vs=fino(c[2], 2), **k)
CC = colcha(.655, -.52, .925, .500, .205, amp=.022, seed=3); CC = (CC[0], CC[1], np.sort(np.concatenate([CC[2], np.linspace(.22, .82, 7)])), *CC[3:])
CS_ = [colcha(.425, -.50, .930, .462, .130, .040, seed=5), colcha(.425, -.50, .930, .462, .130, .040, seed=8)]


def travesseiro(b, n, w, h, d, **k): b.barro(n, [T_([(x, 0, 0) for x in np.linspace(-w / 2 + d * .32, w / 2 - d * .32, 5)], [d * .40, d * .49, d * .36, d * .49, d * .40], achata=((0, 1, 0), h / d)), T_([(x, -.0, d * .30) for x in (-w * .40, 0, w * .40)], [h * .34, h * .20, h * .34], .02), T_([(x, 0, -d * .30) for x in (-w * .40, 0, w * .40)], [h * .34, h * .20, h * .34], .02)], .004, 260, .009, g=.014, **k)


def cama_casal(b):
    """The ruler's bed: a low cedar dais carved on its edge, three mats laid one over the other, a cotton mattress, the cover of feathers."""
    b.parte('b-base', 1.24, .055, 1.80, 2, 2, faces='XZ', peso=.5); b.parte('b-estrado', 1.40, .190, 1.95, 2, 2, faces='XYZ', passo_=.010, peso=.80); b.cx('b-lisa', 1.33, .016, 1.88, .004, 'xXzZY', peso=.42); b.cx('b-colchao', 1.30, .150, 1.82, .045, 'xXzZY', b=.030, passo_=.012, peso=.45, g=.02)
    por_pele(b, 'b-colcha', CC, g=.020, peso=.95); travesseiro(b, 'b-travesseiro', .54, .085, .34, peso=.8)
    b.monta('cama-casal', ('b-base', *quatro(.0275)), ('b-estrado', *quatro(.150)), ('b-lisa', M(0, .253), M(.012, .269, .008, .012), M(-.010, .285, -.006, -.014)), anc=dict(apoio1=(0, .293, 0, 1.2, 1.7))); b.monta('cama-casal-roupa', ('b-colchao', M(0, .368)), ('b-colcha', M()), ('b-travesseiro', M(-.32, .482, -.70, .05, -.10), M(.33, .482, -.71, -.06, -.10)), anc=dict(apoio1=(0, .50, .2, 1.1, 1.0)))   # (the clothes apart: only where the people has cloth)


def d_plumaria(S, L):
    """The cover of feathers: long ones laid in rows, each row over the roots of the next, green at the head that goes to the blue of the lake at the foot; a
    hem of red and of gold; and in the middle a great flower of feathers too, ring within ring. A feather is a palm long and two fingers wide: seen from the
    door they are feathers, never squares."""
    w, h = 2 * S, L; DE, ATE = ('#1f8a57', '#2c9a80', '#1f8f9c', '#2a6fa0'), ('#176b45', '#1f7d68', '#1a7480', '#235b86')
    def fn(T):
        rg = np.random.default_rng(4); passo_, n = .062, int(h / .062) + 2
        def uma(b, a, comp, larg, c, z): tl.pena(T, b, a + rg.normal(0, .035), comp, larg, mix(c, '#ffffff' if rg.random() < .5 else '#000000', abs(rg.normal(0, .06))), z, rg.normal(0, .05), None, mix(c, '#f2e6b8', .22), mix(c, '#f4e4b0', .55), .70, red=.0034, omb=.016)
        for j in range(n):                                             # (from the foot up)
            y = j * passo_; m = int(round(w / .037)); k = j / n * 3; i0 = min(2, int(3 - k)) if j > 1 else 0; c = VERM if j == 0 else OCRE if j == 1 else mix((DE if j % 2 else ATE)[min(3, int(3 - k + .5))], (DE if j % 2 else ATE)[min(3, max(0, int(3 - k)))], .5)
            for i in range(m + 1): x = (i + .5 * (j % 2)) * w / m; bd = min(x, w - x); uma((x, y + .115), -q90, .132, .040, VERM if bd < .035 else OCRE if bd < .075 else c, .003 + .0006 * (j % 2))
        x, y = w / 2, h * .46
        for R, comp, larg, c, m in ((.225, .150, .056, VERM, 36), (.165, .120, .050, OCRE, 28), (.105, .105, .046, CREME, 20), (.050, .085, .042, VERM2, 13)): [uma((x + math.cos(a_) * R, y + math.sin(a_) * R), a_, comp, larg, c, .0065 + .0008 * (i % 2) + (.24 - R) * .02) for i, a_ in enumerate(np.arange(m) * TAU / m)]
        T.forma(bola(x, y, .070, n=40), OCRE, .013, .004, .02, linha=(.003, '#7a4a1c')); T.forma(bola(x, y, .038, n=30), TURQ, .015, .004, .014)
    return Des(w, h, fn, '#134f3a', 21, corte=.0009, vario=.12, ppm=min(PPM, 620))


def oratorio(b):
    """The little temple of the household: three tiers, its stair between two balustrades, the house of the god open to the front, a comb of shells on its roof."""
    def bloco(n, w, h, d, faces, pf, r=.004): b.cx(n, w, h, d, r, faces, peso=pf); b.cx(n + 'f', w, h, d, r, 'Z', peso=pf)   # (its front apart: the back wears the same picture)
    for n, w, d in (('o-t1', .90, .39), ('o-t2', .76, .34), ('o-t3', .64, .29)): bloco(n, w, .15, d, 'xXY', .95)
    b.cx('o-degrau', .230, .050, .030, .003, 'YZ', peso=.8); b.corte('o-alfarda', .165, .49, lambda c, p: c.drawPath(tl.mo.via([(0, 0), (.165, 0), (.165, .045), (.030, .465), (.030, .49), (0, .49)], True), p), .042, 12, 3, 900, .003, peso=.8)
    b.cx('o-parede', .10, .416, .26, .004, 'xXZ', peso=1.0); b.cx('o-fundo', .57, .416, .02, .003, 'Z', peso=.7); b.cx('o-piso', .58, .022, .28, .003, 'xXZzY', peso=.5); bloco('o-lintel', .60, .085, .28, 'xXy', 1.0); bloco('o-corni', .68, .042, .32, 'xXYy', .7); bloco('o-pente', .54, .270, .16, 'xX', 1.0); bloco('o-topo', .60, .034, .21, 'xXYy', .7); b.corte('o-concha', .20, .176, concha_c, .050, 26, 5, 800, .006, peso=.9)
    b.torno('o-taca', ('p', .001, 0), ('p', .042, 0), ('p', .034, .018), ('r', .070, .062, .35, 4), ('p', .076, .066), ('p', .076, .076), ('p', .066, .076), ('r', .001, .050, -.3, 3), lados=20, peso=1.0); z = -.225; st = [M(0, .025 + .05 * i, .210 - .0172 * i) for i in range(9)]
    B = [('o-t1', .075, z + .195), ('o-t2', .225, z + .170), ('o-t3', .375, z + .145), ('o-lintel', .930, -.085), ('o-corni', .993, -.065), ('o-pente', 1.149, -.110), ('o-topo', 1.300, -.110)]
    b.monta('oratorio', *[(n, M(0, y, q)) for n, y, q in B], *[(n + 'f', M(0, y, q), M(0, y, q, PI)) for n, y, q in B], ('o-degrau', *st), ('o-alfarda', M(.137, 0, .1405, -q90), M(-.137, 0, .1405, -q90)), ('o-piso', M(0, .461, -.080)), ('o-parede', M(.250, .680, -.090), vira(M(-.250, .680, -.090))), ('o-fundo', M(0, .680, -.205), M(0, .680, -.209, PI)), ('o-concha', *[M(-.232 + .116 * i, 1.316, -.110, s=(.58, .95, .7)) for i in range(5)]), ('o-taca', M(0, .472, -.075)),
        anc=dict(copal=(0, .535, -.075), nicho1=(-.138, .472, -.08, .11, .40, .20), nicho2=(.138, .472, -.08, .11, .40, .20), apoio1=(.40, .15, .10, .10, .12), apoio2=(-.40, .15, .10, .10, .12)))


def d_tablero(w, h, cor=VERM, n=None, fundo=REB):
    """A panel of the temples: a sunk field between thick frames, ringed discs in it."""
    def fn(T): moldura(T, 0, h * .16, fundo, False, .007, OCRE); m = n or max(1, int(round(w / (h * .95)))); discos(T, h * .16, w - h * .16, h / 2, h * .235, m, (TURQ, CREME, VERM), False, .003, .6)
    return Des(w, h, fn, cor, 23, corte=.0012)


@feito
def est_camara(tam=TAM):
    r = assado('est_camara', lambda: assa((cama_casal, oratorio), tam)); T = Tinta(r); X, Y, Z = T.X, T.Y, T.Z; N = T.N
    T.pau(('b-base', 'b-estrado'), (0, 0, 1)); T.face('b-estrado', _faixa_greca(1.95, .190), 'X'); T.face('b-estrado', _faixa_greca(1.40, .190), 'Z'); m = T.i('b-estrado') * (N[..., 1] > .6); T.tin(m * (np.maximum(np.abs(X) - .70, np.abs(Z) - .975) > -.022), VERM); T.tin(T.i('b-base'), VINHO)
    T.esteira(T.i('b-lisa'), np.where(np.abs(N[..., 0]) > .6, Y, X), np.where(np.abs(N[..., 2]) > .6, Y, Z), .020, faixas=lambda i, j, so: {VERM: ((np.abs(np.abs(X) - .60) < .04) | (np.abs(np.abs(Z) - .88) < .04)) * so, PLUMA: ((np.abs(np.abs(X) - .60) < .016) | (np.abs(np.abs(Z) - .88) < .016)) * ~so})
    T.pano(T.i('b-colchao'), np.where(np.abs(N[..., 0]) > .6, Y, X), np.where(np.abs(N[..., 2]) > .6, Y, Z), '#e6d8bb'); T.pano(T.i('b-travesseiro'), X, Z, '#eadcc0', listras=lambda x, y: {VERM: np.abs(np.abs(x) - .185) < .014, TURQ: np.abs(np.abs(x) - .158) < .006, OCRE: np.abs(np.abs(x) - .212) < .006})
    _, _, _, S, L = CC; D = d_plumaria(S, L); m = T.i('b-colcha'); T.papel(D, T['u'], L / 2 - (T['v'] + .52), m); T.rug = np.where(m > .5, np.clip(T.rug, .58, .9), T.rug)
    # the temple: lime burnished over clay, red fields
    n = ('o-t1', 'o-t2', 'o-t3', 'o-t1f', 'o-t2f', 'o-t3f', 'o-degrau', 'o-alfarda', 'o-parede', 'o-fundo', 'o-piso', 'o-lintel', 'o-corni', 'o-pente', 'o-topo', 'o-lintelf', 'o-cornif', 'o-pentef', 'o-topof'); T.tin(T.i(*n), '#e8dabb', .66, .14, BARRO)
    for k, w, d in (('o-t1', .90, .39), ('o-t2', .76, .34), ('o-t3', .64, .29)): T.face(k + 'f', d_tablero(w, .15), '+Z'); T.face(k, d_tablero(d, .15), 'X')
    T.tin(T.i('o-degrau') * (N[..., 2] > .6), VERM); m = T.i('o-alfarda'); T.tin(m * (np.abs(N[..., 2]) < .6), TURQ); T.tin(T.i('o-fundo'), VINHO); T.face('o-parede', Des(.10, .416, lambda q: (moldura(q, 0, .010, VERM, True, .004), [joia(q, .05, y, .024, .003, k=.6) for y in np.linspace(.052, .364, 5)]), PLUMA3, 5), '+Z'); T.face('o-parede', d_colibri(.26, .416), 'X')
    T.face('o-lintelf', d_faixa(.60, .085, 7, VERM, TURQ, True, (OCRE, CREME, VERM)), '+Z'); T.face('o-lintel', d_faixa(.28, .085, 3, VERM, TURQ, True, (OCRE, CREME, VERM)), 'X'); T.tin(T.i('o-corni', 'o-topo', 'o-cornif', 'o-topof') * (np.abs(N[..., 1]) < .6), TURQ); T.ouro(T.i('o-corni', 'o-topo', 'o-cornif', 'o-topof') * (np.abs(N[..., 1]) < .6) * (np.abs(Y) < .004)); T.face('o-pentef', Des(.54, .27, lambda q: (moldura(q, 0, .014, REB, True, .006), ap_sol(q, .27, .135, .080, .004), [roseta(q, x, .135, .036, 8, CREME, OCRE, .004, .003) for x in (.075, .465)]), VERM, 6), '+Z'); T.face('o-pente', d_tablero(.16, .27, n=1), 'X')
    m = T.i('o-concha'); T.tin(m, CREME, .5, .1); a = np.arctan2(X, Y + .03); R = np.hypot(X, Y - .012); a = np.arctan2(X, Y - .012); T.tin(m * (np.abs((a / .52) % 1 - .5) < .09) * (R > .060) * (R < .142), '#b9734d'); T.tin(m * (R < .054), VERM2); m = T.i('o-taca'); R = np.hypot(X, Z); T.tin(m, BARRO, .55, .1); T.tin(m * (Y > .064), VERM); T.tin(m * (Y > .030) * (Y < .042) * (R > .04), TURQ); T.tin(m * (R < .055) * (Y > .040), '#6c6259', .95); T.fecha(.55); entrega('est_camara', r, T)


def _faixa_greca(w, h):
    """The dais's edge: the stepped fret in shell and turquoise between two carved fillets, a gilt line."""
    def fn(T): e = h * .15; R_(T, 0, 0, w, e, VERM, .006); R_(T, 0, h - e, w, h, VERM, .006); [T.ouro(tl.caixa(0, y, w, y + .004), .005, .001, .002) for y in (e, h - e - .004)]; greca_(T, .012, w - .012, e + .014, h - e - .014, max(4, int(round(w / .165))), CREME, OCRE, .004)
    return Des(w, h, fn, PLUMA3, 22, corte=.0012)


# ------------------------------ what the family has in its rooms ------------------------------
def camas(b):
    """The cedar bed: four painted posts, a carved board at its head, a mattress of cotton on woven reed; one bed, two covers."""
    b.cx('f-poste', .075, .315, .075, .006, 'xXzZY', peso=.8); b.parte('f-barra', .86, .085, 1.86, 2, 2, r=.004, faces='XZ', peso=.7); b.cx('f-esteira', .84, .014, 1.84, .003, 'xXYzZ', peso=.32); b.cx('f-testa', .76, .185, .032, .005, 'zZY', peso=1.0); b.cx('f-colchao', .83, .135, 1.80, .042, 'xXzZY', b=.028, passo_=.012, peso=.42, g=.02)
    por_pele(b, 'f-colcha', CS_[0], g=.018, peso=.72); por_pele(b, 'f-colcha2', CS_[1], g=.018, peso=.72); travesseiro(b, 'f-travesseiro', .56, .085, .32, peso=.75)
    b.monta('cama', ('f-poste', *[M(x, .1575, z) for x in (.4125, -.4125) for z in (.9375, -.9375)]), ('f-barra', *quatro(.255)), ('f-esteira', M(0, .304)), ('f-testa', M(0, .400, -.950)), anc=dict(apoio1=(0, .311, 0, .70, 1.7)))
    for nome, c in (('cama-roupa', 'f-colcha'), ('cama-roupa-2', 'f-colcha2')): b.monta(nome, ('f-colchao', M(0, .378, .012)), (c, M()), ('f-travesseiro', M(0, .452, -.73, .03, -.10)), anc=dict(apoio1=(0, .46, .2, .70, 1.0)))


def berco(b):
    """The cradle: a deep basket of woven reed on two cedar rockers, a hood at its head, a blanket tucked in."""
    def cesto(e):
        def P(U, V):
            a = U * TAU; h = passo(0, 1, V) * .35 + V * .65; rx, rz = (.175 + .070 * h ** .8) - e, (.345 + .100 * h ** .8) - e; c, s = np.cos(a), np.sin(a); n = 2.6; k = (np.abs(c) ** n + np.abs(s) ** n) ** (-1 / n); y = .095 + V * .270 + .030 * passo(.1, -1, s) * V; return np.stack([rx * k * c, y, rz * k * s], -1), np.stack([U * 2.0, V * .30], -1)
        return P
    b.pele('c-cesto', cesto(0), 24, 2, 420, 60, ref=(0, .25, 0), peso=.85); b.pele('c-dentro', cesto(.014), 20, 1, 200, 30, ref=(0, .25, 0), dentro=True, peso=.4)
    a = np.linspace(0, TAU, 25)[:-1]; C = cesto(.006)(np.linspace(0, 1, 241)[:-1][:, None], np.ones((240, 1)))[0][:, 0]; Cl = cesto(.006)(np.linspace(0, 1, 25)[:-1][:, None], np.ones((24, 1)))[0][:, 0]; sec = f.redonda(20, .0125); b.add('c-borda', f.varre(sec, C, None, (0, 1, 0), fecha=True, relevo=lambda U, V: .0022 * np.sin(U * 260 + V * 160)), f.fecha_normais(f.varre(f.redonda(5, .0130), Cl, None, (0, 1, 0), fecha=True), 80), peso=.8)
    def larg(z, V, e=.0): h = passo(0, 1, V) * .35 + V * .65; return ((.175 + .070 * h ** .8) - e) * np.clip(1 - np.clip(np.abs(z) / ((.345 + .100 * h ** .8) - e), 0, 1) ** 2.6, 0, 1) ** (1 / 2.6)   # (half the basket's width at z, V up its wall)
    def capo(e):                                                       # (the hood stands on the basket's own rim, closed behind)
        def P(U, V): a_ = U * PI; z = -.441 + e + V * (.300 - e); k = np.clip(1 - (1 - np.clip(V / .62, 0, 1)) ** 2.4, 0, 1) ** .5; return np.stack([np.cos(a_) * larg(z, 1., e + .002), .366 + .030 * passo(.1, -1, z / .445) + np.sin(a_) ** .9 * (.106 - e) * k, z], -1), np.stack([U * .60, V * .32], -1)
        return P
    b.pele('c-capo', capo(0), 10, 3, 200, 90, ref=(0, .30, -.25), peso=.8); b.pele('c-capo2', capo(.010), 8, 2, 100, 40, ref=(0, .30, -.25), dentro=True, peso=.35)
    def manta(U, V): x = (U * 2 - 1); z = -.14 + V * .50; k = np.sqrt(np.clip(1 - np.abs(x) ** 2.6, 0, 1)); return np.stack([x * (larg(z, .50, .022)), .243 + .060 * k * (1 - .55 * V) + .004 * np.sin(z * 40 + x * 5), z], -1), np.stack([x * .24, z], -1)
    b.pele('c-manta', manta, 8, 5, 160, 160, peso=.8); b.cx('c-lencol', .32, .02, .60, .004, 'Y', peso=.25); b.cx('c-fundo', .34, .02, .64, .004, 'Y', peso=.3); travesseiro(b, 'c-travesseiro', .26, .070, .19, peso=.7)
    arco = lambda c, p: c.drawPath(tl.mo.via([(.03, .115), (.0, .070)] + [(x, .070 * abs((x - .265) / .265) ** 2.2) for x in np.linspace(.0, .53, 18)] + [(.53, .070), (.50, .115), (.42, .085), (.36, .115), (.17, .115), (.11, .085)], True), p); b.corte('c-balanco', .53, .115, arco, .036, 26, 4, 800, .003, peso=.8)
    b.monta('berco', ('c-cesto', M()), ('c-dentro', M()), ('c-borda', M()), ('c-capo', M()), ('c-capo2', M()), ('c-fundo', M(0, .200)), ('c-balanco', M(0, 0, .25), M(0, 0, -.25))); b.monta('berco-roupa', ('c-manta', M()), ('c-lencol', M(0, .222)), ('c-travesseiro', M(0, .272, -.25, 0, -.12)))


def banco_cama(b):
    """A place of the sleeping bench, .7 wide: the plastered bench, its sunk panel, a mat, a thin mattress, a head-roll. (Its neighbours stand against it: it is repeated, never stretched.)"""
    b.cx('n-corpo', .70, .335, .80, .002, 'xXZ', peso=.7); b.cx('n-laje', .70, .035, .85, .004, 'xXZY', peso=.6); b.cx('n-esteira', .66, .014, .82, .003, 'xXZY', peso=.6); b.cx('n-colchao', .60, .050, .72, .022, 'xXzZY', b=.014, passo_=.008, peso=.7, g=.014); travesseiro(b, 'n-travesseiro', .46, .075, .17, peso=.8)
    b.monta('banco-cama', ('n-corpo', M(0, .1675, -.02)), ('n-laje', M(0, .3525)), ('n-esteira', M(0, .377))); b.monta('banco-cama-roupa', ('n-colchao', M(0, .409, .01)), ('n-travesseiro', M(0, .452, -.27)))


def mesa_casa(b):
    """The family's table, its two benches with it: stepped cedar boards, a border of shell, a mat on each seat."""
    b.cx('h-tampo', .57, .038, 1.10, .005, 'xXyYzZ', peso=.72); b.cx('h-aba', .46, .062, .98, .003, 'xXzZ', peso=.7); b.cx('h-pe', .40, .610, .050, .005, 'xXzZ', peso=.7); b.cx('h-pe2', .48, .045, .11, .005, 'xXzZY', peso=.6); b.cx('h-trava', .032, .06, .76, .004, 'xXY', peso=.5); b.cx('h-banco', .30, .036, 1.10, .005, 'xXyYzZ', peso=.6); b.cx('h-assento', .26, .012, 1.00, .003, 'xXYzZ', peso=.7); b.cx('h-bpe', .24, .340, .045, .005, 'xXzZ', peso=.7); b.cx('h-bpe2', .29, .062, .09, .005, 'xXzZY', peso=.6)
    X = .472; b.monta('mesa-casa', ('h-tampo', M(0, .731)), ('h-aba', M(0, .681)), ('h-pe', M(0, .345, .37), M(0, .345, -.37, PI)), ('h-pe2', M(0, .0225, .37), M(0, .0225, -.37)), ('h-trava', M(0, .30, 0)), ('h-banco', *[M(s * X, .420) for s in (1, -1)]), ('h-assento', *[M(s * X, .444) for s in (1, -1)]), ('h-bpe', *[M(s * X, .232, z) for s in (1, -1) for z in (.38, -.38)]), ('h-bpe2', *[M(s * X, .031, z) for s in (1, -1) for z in (.38, -.38)]), anc=dict(apoio1=(0, .75, 0, .48, 1.0)))


def arca(b):
    """The chest: woven reed in a cedar frame, stepped lid, two copper studs and a cord."""
    b.cx('q-corpo', .83, .315, .43, .004, 'xXzZ', peso=.9); b.cx('q-pe', .10, .075, .10, .005, 'xXzZ', peso=.7); b.cx('q-canto', .050, .330, .050, .004, 'xXzZ', peso=.8); b.cx('q-barra', .80, .036, .45, .004, 'xXzZ', peso=.7); b.cx('q-tampa', .90, .070, .50, .006, 'xXyYzZ', peso=.8); b.cx('q-tampa2', .76, .050, .37, .006, 'xXzZY', peso=.8); b.torno('q-cravo', ('p', .030, 0), ('p', .030, .004), ('r', .020, .012, .5, 3), ('r', .001, .024, .5, 3), lados=14, peso=.9)
    b.monta('arca', ('q-corpo', M(0, .2375)), ('q-pe', *[M(x, .0375, z) for x in (.39, -.39) for z in (.19, -.19)]), ('q-canto', *[M(x, .240, z) for x in (.408, -.408) for z in (.208, -.208)]), ('q-barra', M(0, .085), M(0, .392)), ('q-tampa', M(0, .443)), ('q-tampa2', M(0, .5025)), ('q-cravo', M(0, .443, .249, 0, q90), M(0, .32, .214, 0, q90)), anc=dict(apoio1=(0, .5275, 0, .70, .32)))


def d_testa(w, h):
    def fn(T): moldura(T, 0, .012, VERM, True, .005); ap_sol(T, w / 2, h / 2, .058, .004); [flor(T.em(w / 2 + s * x, h * .30, .055), cor=c, z=.004, linha=.06) for s in (1, -1) for x, c in ((.14, VERM2), (.28, OCRE))]; [af.borboleta(T.em(w / 2 + s * .21, h * .62, .052, s * .3, s < 0)) for s in (1, -1)]
    return Des(w, h, fn, '#ecd3a0', 31, corte=.0010)


@feito
def est_familia(tam=TAM):
    r = assado('est_familia', lambda: assa((camas, berco, banco_cama, mesa_casa, arca), tam)); T = Tinta(r); X, Y, Z = T.X, T.Y, T.Z; N = T.N; u_, v_ = T['u'], T['v']; lado = np.where(np.abs(N[..., 0]) > .6, Z, X)
    T.pau(('f-barra', 'h-tampo', 'h-trava', 'h-banco'), (0, 0, 1)); T.pau(('f-testa', 'h-aba', 'q-barra', 'q-tampa', 'q-tampa2', 'c-balanco'), (1, 0, 0)); T.pau(('f-poste', 'h-pe', 'h-bpe', 'q-canto', 'q-pe'), (0, 1, 0)); T.pau(('h-pe2', 'h-bpe2'), (1, 0, 0), 'escuro')
    poste(T, 'f-poste'); T.face('f-barra', d_faixa(1.86, .085), 'X'); T.face('f-barra', d_faixa(.86, .085), 'Z'); T.face('f-testa', d_testa(.76, .185), 'Z'); T.tin(T.i('f-testa') * (N[..., 1] > .6), VERM); T.esteira(T.i('f-esteira', 'n-esteira', 'h-assento', 'c-fundo'), np.where(np.abs(N[..., 0]) > .6, Y, X), np.where(np.abs(N[..., 2]) > .6, Y, Z), .015, faixas=lambda i, j, so: {VERM: ((j + 300) % 12 < 2) * so, PLUMA: ((j + 300) % 12 == 2) * ~so})
    T.pano(T.i('f-colchao', 'n-colchao', 'c-lencol'), np.where(np.abs(N[..., 0]) > .6, Y, X), np.where(np.abs(N[..., 2]) > .6, Y, Z), '#e6d8bb', listras=lambda x, y: {VERM: (T.i('n-colchao') > .5) * (np.abs(np.abs(x) - .235) < .010), TURQ: (T.i('n-colchao') > .5) * (np.abs(np.abs(x) - .212) < .004)})
    los = lambda x, y, p, h: np.abs(((x / p) % 1) - .5) * p + np.abs(((y / h) % 1) - .5) * h
    def lis1(x, y): b_ = (y - .1) % .30; q = los(x, b_ + .0, .12, .12); return {VERM: b_ < .105, OCRE: (np.abs(b_ - .118) < .010), TURQ: (np.abs(b_ - .150) < .008), CREME: (b_ < .105) * (los(x, b_ + .0075, .12, .12) < .040), PRETO: (b_ < .105) * (los(x, b_ + .0075, .12, .12) < .016)}
    def lis2(x, y): q = los(np.round(x / .012) * .012, np.round(y / .012) * .012, .240, .240); return {OCRE: q < .096, VERM: q < .066, CREME: q < .038, PLUMA: q < .018, PRETO: np.abs(q - .102) < .006}
    T.pano(T.i('f-colcha'), u_, v_, '#e9dcc0', listras=lis1); T.pano(T.i('f-colcha2'), u_, v_, '#27766f', listras=lis2); T.pano(T.i('f-travesseiro', 'n-travesseiro', 'c-travesseiro'), X, Z, '#eadcc0', listras=lambda x, y: {VERM: np.abs(np.abs(x) - .165) < .012, TURQ: np.abs(np.abs(x) - .142) < .005})
    fx = lambda c1, c2, p: (lambda i, j, so: {c1: ((j + 200) % p == 1) * so, c2: ((j + 200) % p == 2) * ~so}); T.esteira(T.i('c-cesto', 'c-dentro'), u_, v_, .0100 * 2.0, faixas=fx(VERM, TURQ, 7)); T.esteira(T.i('c-capo', 'c-capo2'), u_, v_, .02, faixas=fx(VERM, TURQ, 6)); T.esteira(T.i('c-borda'), np.arctan2(X, Z) * .35, Y * 2, .024, cor2='#6b3a22', faixas=lambda i, j, so: {VERM: i % 3 == 0}); T.pano(T.i('c-manta'), u_, v_, '#f0e4c8', listras=lambda x, y: {VERM: np.abs((y + .02) % .13 - .03) < .016, OCRE: np.abs((y + .02) % .13 - .058) < .006, PLUMA: np.abs((y + .02) % .13 - .002) < .006}); m = T.i('c-balanco'); T.tin(m * (np.abs(N[..., 2]) < .5), VERM)
    # the bench: lime over clay, red foot, a sunk panel
    T.tin(T.i('n-corpo', 'n-laje'), '#e6d6b4', .68, .14, BARRO); T.face('n-corpo', Des(.70, .335, lambda q: (R_(q, 0, 0, .70, .062, VERM, .001), [(R_(q, 0, a_, .70, b_, c, z_), 0) for a_, b_, c, z_ in ((.080, .112, REB, .008), (.290, .322, REB, .008), (.112, .118, OCRE, .005), (.284, .290, OCRE, .005))], discos(q, 0, .70, .201, .046, 5, z=.002, k=.6)), VERM, 9), '+Z'); T.tin(T.i('n-laje') * (N[..., 2] > .6), TURQ)
    T.face('h-tampo', d_borda(.57, 1.10, .052), '+Y'); T.face('h-aba', d_faixa(.98, .062), 'X'); T.face('h-aba', d_faixa(.46, .062), 'Z'); T.face('h-pe', Des(.40, .61, lambda q: (moldura(q, 0, .012, VERM, True, .005), ap_sol(q, .20, .305, .105, .004), [flor(q.em(x, y, .034, 0 if y < .3 else PI), cor=OCRE, z=.004, linha=.06) for x in (.08, .32) for y in (.10, .50)]), '#ecd3a0', 9), 'Z')
    for n in ('h-tampo', 'h-banco', 'q-tampa'): T.tin(T.i(n) * (np.abs(N[..., 1]) < .5), VERM)
    T.face('h-bpe', Des(.24, .34, lambda q: (moldura(q, 0, .010, VERM, True, .004), roseta(q, .12, .17, .072, 8, CREME, OCRE, .004, .004)), TURQ, 9), 'Z'); T.tin(T.i('h-pe2', 'h-bpe2') * (np.abs(N[..., 1]) < .6), OCRE); T.tin(T.i('h-bpe', 'h-pe') * (np.abs(N[..., 0]) > .6), TURQ)
    T.esteira(T.i('q-corpo'), lado, Y, .022, faixas=lambda i, j, so: {VERM: ((i + j) % 10 == 0) | ((i + j) % 10 == 1) * so, PLUMA: ((i - j) % 10 == 0)}); poste(T, 'q-canto', cores=(VERM, CREME, TURQ)); T.tin(T.i('q-pe'), VERM); T.face('q-tampa', d_faixa(.90, .070, 12), 'Z'); T.face('q-tampa', d_faixa(.50, .070, 7), 'X'); T.tin(T.i('q-tampa2') * (np.abs(N[..., 1]) < .6), TURQ); m = T.i('q-tampa2') * (N[..., 1] > .6); T.esteira(m * (np.maximum(np.abs(X) - .38, np.abs(Z) - .185) < -.030), X, Z, .022, faixas=lambda i, j, so: {VERM: ((i + j) % 10 == 0) | ((i + j) % 10 == 1) * so, PLUMA: ((i - j) % 10 == 0)}); T.tin(T.i('q-barra') * (np.abs(Y) < .010), OCRE)
    m = T.i('q-cravo'); T.so(m, lambda V: t.bronze(V, (.72, .38, .20), .36, quanto=.35)); T.fecha(.55); entrega('est_familia', r, T)


# ------------------------------ the strong door, and the small things ------------------------------
def porta(b):
    """The strong door of the treasury, one face of it: cedar planks in a frame, three copper straps with their studs, two great discs of beaten copper, the bar across the middle, a ring."""
    W, H = .90, 2.60; b.cx('p-tabuas', W, H, .018, .002, 'Z', peso=.9); b.cx('p-mont', .080, H, .030, .004, 'xXZ', peso=.6); b.cx('p-trav', W - .16, .090, .030, .004, 'yYZ', peso=.6); b.cx('p-cinta', W, .110, .008, .003, 'yYZxX', peso=.9); b.torno('p-cravo', ('p', .026, 0), ('p', .026, .003), ('r', .001, .021, .5, 4), lados=10, peso=.8); b.D3 = D = d_medalha()
    b.torno('p-disco', ('p', .262, 0), ('p', .262, .010), ('r', .244, .020, .5, 3), ('p', .240, .020), ('p', .238, .010), ('p', .150, .013), ('p', .001, .015), lados=30, h=.0024, voltas=720, g=.02, peso=1.25)
    b.cx('p-barra', .82, .092, .034, .010, 'yYZxX', b=.006, peso=.8); b.cx('p-garra', .060, .150, .012, .004, 'xXyYZ', peso=.8); b.cx('p-garra2', .060, .022, .040, .004, 'xXyYZ', peso=.6); C = lambda n: np.stack([.052 * np.sin(np.linspace(0, TAU, n + 1)[:-1]), .052 * np.cos(np.linspace(0, TAU, n + 1)[:-1]) - .052, np.zeros(n)], 1); b.add('p-argola', f.varre(f.redonda(20, .0085), C(90), None, (0, 0, 1), fecha=True), f.fecha_normais(f.varre(f.redonda(6, .0090), C(16), None, (0, 0, 1), fecha=True), 80), peso=.9); xs = np.linspace(.085, .815, 6)
    b.monta('folha-tesouro', ('p-tabuas', M(W / 2, H / 2, .009)), ('p-mont', M(.040, H / 2, .015), M(W - .040, H / 2, .015)), ('p-trav', M(W / 2, .045, .015), M(W / 2, H - .045, .015)), ('p-cinta', *[M(W / 2, y, .034) for y in (.34, 1.30, 2.26)]), ('p-cravo', *[M(x, y, .037, 0, q90) for y in (.34, 2.26) for x in xs], *[M(x, 1.30, .037, 0, q90) for x in (xs[0], xs[-1])]), ('p-disco', M(W / 2, .82, .018, 0, q90), M(W / 2, 1.78, .018, 0, q90)), ('p-barra', M(W / 2, 1.30, .050)), ('p-garra', *[M(x, 1.30, .072 - .009) for x in (.24, .66)]), ('p-garra2', *[M(x, 1.30 + s * .064, .049) for x in (.24, .66) for s in (1, -1)]), ('p-argola', M(.450, 1.225, .052)), anc=dict(argola=(.45, 1.17, .055)))


def d_medalha():
    def fn(T): x = T.w / 2; serpente(T, np.stack([x + np.cos(np.linspace(0, TAU * 1.55, 150) - q90) * np.linspace(.190, .070, 150), x + np.sin(np.linspace(0, TAU * 1.55, 150) - q90) * np.linspace(.190, .070, 150)], 1)[:-12], .0235, -1, .006, TURQ, TURQ2, pl=1.7, passo=.62, ln=.0040, kc=3.2, lingua=False)
    return Des(.48, .48, fn, REB, 41, corte=.0020)


ZIG = np.array([(-.30, .020), (-.205, .020), (-.150, .062), (-.080, .008), (-.012, .066), (.060, .008), (.128, .060), (.205, .010), (.300, .010)])
def livro(b):
    """A folded book half open: its two boards, the leaves standing in their folds, pictures all along them."""
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ZIG, axis=0), axis=1))]); L = d[-1]
    def P(e):
        def g(U, V): s = U * L; x = np.interp(s, d, ZIG[:, 0]); y = np.interp(s, d, ZIG[:, 1]) + e; return np.stack([x, y + .003 * np.sin(V * PI) * (y > .02), (V - .5) * .155], -1), np.stack([s - L / 2, (V - .5) * -.155], -1)
        return g
    b.pele('l-folha', P(.002), 0, 0, 600, 40, us=d / L, vs=(0, 1), ang=20, g=.004, peso=1.5); b.pele('l-verso', P(0), 0, 0, 300, 10, us=d / L, vs=(0, 1), dentro=True, ang=20, g=.004, peso=.5); b.cx('l-capa', .106, .008, .166, .002, 'xXyYzZ', peso=1.0); b.cx('l-maco', .098, .013, .157, .001, 'xXzZ', peso=1.0); b.monta('livro', ('l-folha', M()), ('l-verso', M()), ('l-capa', M(-.252, .004), M(.252, .004)), ('l-maco', M(-.252, .0135)))
    b.Lz = L


def d_livro(L, h=.155):
    def fn(T):
        w = L; z = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ZIG, axis=0), axis=1))]); [R_(T, 0, y, w, y + .004, VERM, .0003, .0002) for y in (.004, h - .008)]; F = (lambda q: (af.colibri(q.em(.052, .092, .062)), af.tagete(q.em(.050, .016, .075), 3)), lambda q: (af.milho(q.em(.034, .014, .125))), lambda q: (af.borboleta(q.em(.044, .100, .030)), concha(q.em(.044, .040, .024))), lambda q: af.quetzal(q.em(.046, .040, .072), False), lambda q: (af.peixe(q.em(.045, .055, .060)), joia(q, .045, .110, .018, .0005, k=.1)), lambda q: af.maguey(q.em(.042, .016, .090), flor_=True), lambda q: (af.tartaruga(q.em(.045, .050, .060)), roseta(q, .045, .108, .020, 8, CREME, VERM, .0005, .002)), lambda q: (flor(q.em(.048, .030, .042)), af.borboleta(q.em(.048, .112, .024))))
        for k in range(8): F[k](T.em(z[k], 0)); T.linha([(z[k], 0), (z[k], h)], .0012, '#8d6a3a')
    return Des(L, h, fn, '#efe0bd', 42, corte=.0002, ppm=1500)


def cacau(b):
    """A sack of cacao, its mouth rolled down, full to the brim."""
    def P(U, V): a = U * TAU; r = np.interp(V, [0, .06, .35, .75, .90, .94, 1], [.085, .118, .138, .116, .108, .122, .108]); y = np.interp(V, [0, .06, .35, .75, .90, .95, 1], [0, .006, .075, .165, .188, .200, .206]); d = 1 + .035 * np.sin(a * 3 + 1) * (1 - V) + .022 * np.sin(a * 11 + 3 * np.sin(a * 2)) * passo(.2, .85, V); return np.stack([np.cos(a) * r * d, y, np.sin(a) * r * d * .94], -1), np.stack([U * .80, V * .30], -1)
    b.pele('k-saco', P, 0, 0, 400, 160, us=np.linspace(0, 1, 23), vs=(0, .06, .20, .35, .55, .75, .90, .95, 1), ref=(0, .1, 0), peso=1.0); rg = np.random.default_rng(6); pr = []
    for i in range(104): q = math.sqrt((i + .5) / 104); a = i * 2.39996; R = .098 * q; pr.append(u(f.Movido(f.Ellipsoid(v3(0, 0, 0), v3(.0178, .0074, .0108)), M(math.cos(a) * R, .196 + .034 * (1 - q * q) + rg.uniform(-.002, .004), math.sin(a) * R, rg.uniform(0, TAU), rg.normal(0, .45), rg.normal(0, .35))), .0002))
    al = f.barro(pr, .0017, it=2); r_, a_ = np.linspace(0, 1, 5), np.linspace(0, TAU, 13); R, An = np.meshgrid(r_, a_, indexing='ij'); lv = f.grade(np.stack([R * .104 * np.cos(An), .199 + .034 * (1 - R * R), R * .104 * np.sin(An)], -1), uv=np.stack([R * .104 * np.cos(An), R * .104 * np.sin(An)], -1)); lv = lv if lv.normais()[:, 1].mean() > 0 else f.grade(np.stack([R * .104 * np.cos(An), .199 + .034 * (1 - R * R), R * .104 * np.sin(An)], -1), uv=np.stack([R * .104 * np.cos(An), R * .104 * np.sin(An)], -1), vira=True); b.add('k-graos', al, f.fecha_normais(f.limpa(lv), 80), g=.014, peso=1.4); b.monta('cacau', ('k-saco', M()), ('k-graos', M()))


def machadinhas(b):
    """A sheaf of the small copper axes that pay a debt: thin, broad at the edge, tied with a cord."""
    b.corte('x-folha', .088, .150, lambda c, p: c.drawPath(tl.mo.via(tl.mo.curva([(.030, 0), (.058, 0), (.055, .060), (.060, .095), (.086, .122), (.088, .130), (.070, .144), (.044, .149), (.018, .144), (0, .130), (.002, .122), (.028, .095), (.033, .060)], 6, True), True), p), .0045, 24, 2, 1800, .0006, peso=1.3); el = lambda n: np.stack([.0265 * np.sin(np.linspace(0, TAU, n + 1)[:-1]), .021 + .0245 * np.cos(np.linspace(0, TAU, n + 1)[:-1]), np.zeros(n)], 1)
    b.add('x-corda', f.varre(f.redonda(14, .0045), el(90), None, (0, 0, 1), fecha=True, relevo=lambda U, V: .0008 * np.sin(U * 900 + V * 220)), f.fecha_normais(f.varre(f.redonda(5, .0050), el(12), None, (0, 0, 1), fecha=True), 80), peso=1.2)
    b.monta('machadinhas', ('x-folha', *[M(.004 * math.sin(i * 2.1), .0128 + i * .0088, -.055 + .003 * math.cos(i * 1.7), .13 * math.sin(i * 2.4 + .4), q90, 0) for i in range(5)]), ('x-corda', M(0, .0083, -.020), M(0, .0083, -.010)))


def plumas(b):
    """A bundle of the long green plumes, tied for the giving."""
    L, w = .62, .052; b.add('u-pena', f.pena(L, w, .06, .07, (150, 25)), (lambda q: f.fecha_normais(q, 80))(_pl2(L, w)), g=.008, peso=1.2); b.torno('u-atilho', ('p', .018, 0), ('r', .026, .012, .3, 2), ('p', .024, .040), ('r', .026, .062, .3, 2), ('p', .019, .076), lados=10, relevo=lambda U, V, an, y: .0012 * np.sin(y * 520), peso=1.0); rg = np.random.default_rng(8); vz = []
    for i in range(17): k = (i % 9 - 4) / 4; c = i // 9; vz.append(M(-.30, .020 + .010 * c + .003 * (i % 3), 0) @ M(rz=-q90 + .05 * c + .02, ry=0) @ M(ry=0, rz=-k * .16 + rg.normal(0, .012)) @ M(ry=k * .36 * (1 if c else .7), s=(1 if i % 2 else -1, 1 - .16 * abs(k) - .10 * c, 1)))
    b.monta('plumas', ('u-pena', *vz), ('u-atilho', M(-.30, .024, 0, 0, 0, -q90)))


def _pl2(L, w): q = f.pena(L, w * 1.05, .06, .07, (7, 3)); q.uv = np.stack([q.V[:, 0] + w, q.V[:, 1]], 1); return q


@feito
def est_porta(tam=TAM):
    r = assado('est_porta', lambda: assa((porta, livro, cacau, machadinhas, plumas), tam)); T = Tinta(r); X, Y, Z = T.X, T.Y, T.Z; N = T.N; u_, v_ = T['u'], T['v']; COBRE = (.80, .40, .20)
    T.pau(('p-tabuas', 'p-mont'), (0, 1, 0), 'escuro'); T.pau(('p-trav', 'p-barra'), (1, 0, 0), 'cedro'); m = T.i('p-tabuas'); k = np.abs(((X + .37) / .1233) % 1 - .5); T.tin(m * (k > .484), '#160c07', .9, 0); T.alt -= m * passo(.46, .49, k) * .004
    m = T.i('p-mont', 'p-trav') * (N[..., 2] > .6); L_ = np.where(T.i('p-mont') > .5, Y, X); d = np.where(T.i('p-mont') > .5, X, Y); T.tin(m * (np.abs(d) < .030), VERM, .6, .16); T.tin(m * (np.hypot((L_ / .080) % 1 - .5, d / .080) < .24), CREME, .55, .1); T.tin(m * (np.hypot((L_ / .080) % 1 - .5, d / .080) < .13), TURQ, .55, .1); T.ouro(m * (np.abs(np.abs(d) - .0315) < .0020))
    cob = T.i('p-cinta', 'p-cravo', 'p-disco', 'p-garra', 'p-garra2', 'p-argola'); c = T.i('x-folha'); ci = T.i('p-cinta') * (N[..., 2] > .5); g = np.abs(((X / .146) % 1) - .5) * 2; h_ = np.abs(Y) / .055; T.alt += ci * (.0016 * (np.abs(h_ - .80) < .05) + .0014 * (np.abs(g - h_ * .7 - .1) < .06)); D = d_medalha(); R = np.hypot(X, Z); di = T.i('p-disco') * (N[..., 1] > .5)
    a = np.arctan2(X, Z); al = D.le(D.z, X, -Z) * (R < .236) * di + di * (R > .240) * .003 * (np.abs((a / TAU * 48) % 1 - .5) < .3) * (R < .258); T.alt += al * 1.0; s = 1 - di * (1 - D.le(D.ao, X, -Z)) * (R < .236); T.AO = T.AO * s; T.fundo = np.maximum(T.fundo, passo(.80, .35, s) * .9); br = t.bronze(T, COBRE, .32, quanto=.26, escuro=(.40, .19, .09)); T.poe((br[0], br[1], br[2], T.alt + br[3]), cob); br = t.bronze(T, (.86, .47, .25), .30, quanto=.12, escuro=(.34, .16, .08)); T.poe(br, c)
    k = di * (R < .236) * (D.le(D.z, X, -Z) < .0022); T.tin(k, TURQ, .55, .22, '#6a3b22')
    LL = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ZIG, axis=0), axis=1))])[-1]; T.papel(d_livro(LL), u_, v_, T.i('l-folha')); T.tin(T.i('l-verso'), '#e2d0a6', .8, .05); T.tin(T.i('l-maco'), '#e2d0a6', .8, .05); T.tin(T.i('l-maco') * (np.sin(Y * TAU / .0022) > .3), '#a58a58', .85, .05); m = T.i('l-capa'); T.tin(m, VERM, .5); T.tin(m * (np.maximum(np.abs(X) - .053, np.abs(Z) - .083) > -.008), OCRE, .5); T.tin(m * (np.hypot(X, Z) < .026), TURQ, .5); T.tin(m * (np.hypot(X, Z) < .013), CREME, .5)
    m = T.i('k-saco'); T.pano(m, u_, v_, '#cdb083', .0062, lambda x, y: {VERM: (np.abs(y - .150) < .008), PRETO: np.abs(y - .135) < .003, OCRE: np.abs(y - .165) < .003}); n = np.clip(t.ruido(T.P, .024, 4, 2) * 1.8 - .4, 0, 1); m = T.i('k-graos'); T.poe((t.mist(t.lin('#6b3520'), t.lin('#b9774a'), n), .50, 0.0, 0.0), m)
    T.esteira(T.i('x-corda'), X, Y, .006); m = T.i('u-pena'); s = Y / .62; bb = np.sin((Y - np.abs(X - .06 * .62 * s * s) * 1.2) * 900); T.tin(m, PLUMA, .46, .02); c = t.mist(t.mist(t.lin('#0f5a3f'), t.lin('#2f9a5c'), passo(.2, .9, t.ruido(T.P, .10, 3, 2))), t.lin('#1b7f86'), passo(.55, 1, s)); T.poe((c * (1 + .16 * bb[..., None]), .42, 0.0, bb * .0002), m); T.tin(m * (np.abs(X - .06 * .62 * s * s) < .0018), '#d9c08a', .45, 0); m = T.i('u-atilho'); T.tin(m, VERM, .7); T.tin(m * (np.abs(Y - .038) < .010), CREME, .7); T.fecha(.55); entrega('est_porta', r, T)



if __name__ == '__main__': A.main()
