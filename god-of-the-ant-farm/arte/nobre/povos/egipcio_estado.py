# egipcio_estado: the furniture of the state and of the chamber of the Egyptian palace that is lived in — the ruler's table, the map's on
# its pond of papyrus, the archive with its jars, the scribe's, the coffer of the hunt, the treasure's shelves under the stars, the lion
# bed, the gilded shrine, the strong door, and three small things (the group «corte» of the pack, its third file).
#   VENV/bin/python arte/nobre/povos/egipcio_estado.py est_mesas [est_armarios est_camara est_porta] [ver] [tinta]   sculpts, bakes, paints (kept in NOBRE_RASCUNHO)
#   VENV/bin/python arte/nobre/povos/egipcio_estado.py pacote      writes js/nobre-egipcio-corte-3.js
# TAM=512 a quick bake. All of it is drawn empty: what stands on it, or in it, is the world's to say (the anchors tell where: apoio, a flat
# place [x, y, z, w, d]; nicho, a hole [x, y, z, w, h, d], its y the floor of it, as an apoio's; boca, a jar's mouth [x, y, z, across]; gancho, a hook). What is painted or inlaid
# is a drawing read by the place on the piece, crisp at any size; what stands out is a true shape. arte/nobre/LEIA.md tells how.
import copy, math, os, pickle, sys, time
import numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.dirname(AQUI)]
import forma as f, tinta as t, motivos as mo, relevo as rv, egipcio_canon as ec
import egipcio_b as eb                                   # (the same woods, the same reeds and stars as the halls' own furniture)
from atelie import Atelie
from scipy import ndimage as nd
from forma import Peca, TAU, mat, rot_x, rot_y, rot_z, v3, u, tira, passo
from grego import outra, volta
from egipcio_b import OURO_, AZ, VD, VM, OC, GE, PR, TQ, soma_, dour, moita, cercadura, mao, lida, solto, estrela, papiro
A = Atelie('egipcio', grupo='corte', sufixo='-3', Q0=dict(a=33, n=30, o=36), relevo={k: .55 for k in ('est_mesas', 'est_arquivo', 'est_tesouro', 'est_aposento', 'est_cama', 'est_porta')}); feito, assado, guarda = A.feito, A.assado, A.guarda
TAM = int(os.environ.get('TAM', 1024)); PI = math.pi; q90 = PI / 2; NOITE = '#1d3468'
T_ = lambda p, r, k=0.0, **q: u(f.Tubo(p, r, **q), k)
C_ = lambda a, b, ra, rb, k=0.0: u(f.RoundCone(v3(*a), v3(*b), ra, rb), k)
E_ = eb.E


def M(x=0, y=0, z=0, ry=0.0, rx=0.0, rz=0.0, s=(1, 1, 1)): return mat(rot_y(ry) @ rot_x(rx) @ rot_z(rz), (x, y, z)) @ np.diag([*s, 1.0])
def vira(m, eixo=0): e = np.eye(4); e[eixo, eixo] = -1; return m @ e        # (its picture seen in a glass: book-matched, as a joiner lays his veneers)


def quatro(y): return [M(0, y), vira(M(0, y)), M(0, y, 0, PI), vira(M(0, y, 0, PI))]


# ------------------------------ the bench ------------------------------
class Banca:
    """The pieces by name, the models that they make, and what each piece is painted with (nome → a painter)."""
    def __init__(self): self.p, self.m, self.anc, self.n = {}, {}, {}, 0
    def add(self, n, alta, leve, g=.008, **k): self.n += 1; self.p[n] = Peca(n, alta.marca(z=0), leve, id=self.n, gaiola=g, **k)
    def cx(self, n, w, h, d, r=.0025, faces='xXyYzZ', b=0.0, passo_=.006, **k): self.add(n, f.caixa_alta(w, h, d, r, passo_), f.caixa(w, h, d, b, faces=faces), **k)
    def parte(self, n, w, h, d, nx=2, nz=1, r=.0025, faces='XyYzZ', passo_=.006, **k):
        """A half (nx 2) or a quarter (nz 2 too) of a box w × h × d, baked against the whole: its twins lie beside it as in a glass, and no seam is cut between them."""
        l = f.caixa(w / nx, h, d / nz, 0, faces=faces).t(w / nx / 2 if nx > 1 else 0, 0, d / nz / 2 if nz > 1 else 0); self.add(n, f.caixa_alta(w, h, d, r, passo_), l, **k)
    def torno(self, n, *pf, lados=16, h=.0014, relevo=None, voltas=0, **k): P, C = f.perfil(*pf, h=h); self.add(n, f.torno(P, voltas or 180, relevo), f.torno_leve(C, lados, quina=48), **k)
    def barro(self, n, prims, h, tri, vox=.0036, ang=62, **k): a = f.barro(prims, h, it=2); self.add(n, a, f.leve_de(a, tri, vox, angulo=ang), **k)
    def volta(self, n, w, d, *pf, faces=(0, 1), **k): a, l = volta(w, d, pf, faces=faces, h=.0018, passo_=.004); self.add(n, a, l, **k)
    def corte(self, n, w, h, forma, esp=.012, quinas=60, miolo=10, ppm=900, alto=.006, verso=False, **k):
        """A plate sawn out along a drawing (forma(c, p) in metres), its edges eased: the openwork."""
        m = (forma if isinstance(forma, np.ndarray) else rv.Folha(w, h, ppm, 1, em_x=False).mascara(forma)) > .5; ppm = m.shape[1] / w; D = (nd.distance_transform_edt(m) - nd.distance_transform_edt(~m)) / ppm; H = f.domo(np.maximum(nd.gaussian_filter(D, 1), 0), .008) * alto; a, l = f.recorte(H.astype(np.float32), D.astype(np.float32), w, h, esp, quinas=quinas, miolo=miolo, verso=verso); self.add(n, a, l, **k)
    def monta(self, nome, *ps, anc=None): self.m[nome] = [(p, [np.eye(4)] if not v else list(v)) for p, *v in ps]; self.anc[nome] = anc


def assa(fns, tam):
    b = Banca(); t0 = time.time()
    for fn in fns: fn(b); print('  %s: %.0f s' % (fn.__name__, time.time() - t0), flush=True)
    dono = {}
    for m, ps in b.m.items():
        for n, v in ps: dono.setdefault(n, (m, v))
    for n in b.p: assert n in dono, 'solta: ' + n; b.p[n].modelo, b.p[n].vezes = dono[n]
    L = list(b.p.values()); dens = f.empacota(L, tam, 4); r = {m: [outra(b.p[n], *v) for n, v in ps] for m, ps in b.m.items()}
    print('  densidade %.0f; %s' % (dens, {k: sum(len(q.leve.tri()) * len(q.vezes) for q in v) for k, v in r.items()}), flush=True); return r, f.grava(L, tam, ('z',), ao=20, ao_longe=.25, ao_perto=.015), dens, b.anc


def entrega(set_, r, T): tex = T.fim(ao=.92); guarda(set_, {set_: dict(t=tex)}, {k: dict(lods=f.lods(v), anc={a: [round(float(x), 4) for x in c] for a, c in (r[3][k] or {}).items()} or None) for k, v in r[0].items()})


class Tinta(t.Tela):
    """The painter's table with the workshop's ways: the woods, the inlay, the drawing laid on a face; the gold kept for last."""
    def __init__(self, r): super().__init__(r[1], r[2]); self.ou = np.zeros_like(self.rug); self.n = {p.nome: p.id for ps in r[0].values() for p in ps}; self.X, self.Y, self.Z = (self.P[..., i] for i in range(3)); self.N = self.NO
    def i(self, *n): return self.id(*[self.n[k] for k in n])
    def pau(self, n, eixo=(0, 1, 0), tom='ebano'): n = (n,) if isinstance(n, str) else n; cl, es, ru = dict(ebano=('#3b2418', '#150c08', .38), cedro=('#8a4d29', '#3d1d0e', .40), acacia=('#b0793f', '#64391a', .44))[tom]; self.poe(t.madeira(self, eixo, cl, es, rug=ru), self.i(*n))
    def tin(self, m, c, rug=.5, g=.10): self.poe(t.tinta_terra(self, c, rug, g, '#1c0f08'), m)
    def osso(self, m): self.poe(t.marfim(self, '#eadfc4'), m)
    def ouro(self, m): self.ou = np.maximum(self.ou, m)
    def face(self, n, F, eixo='Z', x0=0.0, y0=0.0, so=1.0):
        """The drawing F over the faces of a piece that look along ±eixo (or one side of it alone, '+Z'), its middle at (x0, y0) of the piece."""
        a = eixo[-1]; j = 'XYZ'.index(a); N, X, Y, Z = self.N[..., j], self.X, self.Y, self.Z; sg = np.where(N > 0, 1.0, -1.0); m = self.i(n) * (np.abs(N) > .7) * so
        if eixo[0] in '+-': m = m * ((N > 0) == (eixo[0] == '+'))
        x, y = {'Z': (sg * X, Y), 'X': (-sg * Z, Y), 'Y': (X, -Z)}[a]; c = lida(F, x - x0 + F.w / 2, y - y0 + F.h / 2); cob = lida(_cobre(F), x - x0 + F.w / 2, y - y0 + F.h / 2)[1]; self.poe((c[0], c[1], 0.0, c[3]), m * cob * (c[2] < .5)); self.ouro(m * (c[2] > .5))
    def blocos(self, m, s, e, w=.012, cores=(GE, AZ, GE, VM), folga=.0016):
        """A row of inlaid blocks along s, each w wide, inside the mask m."""
        k = np.floor(s / w + 1000); d = np.abs(s / w + 1000 - k - .5) * w
        for j, c in enumerate(cores): q = m * (k % len(cores) == j) * (d < w / 2 - folga); self.osso(q) if c == GE else self.tin(q, c, .42)
    def penas(self, n, y0, y1, w=.0187):
        """A hollow cornice painted in the old way: tall feathers, blue, green, blue, red, on the cream ground, gilt above and below."""
        m = self.i(n); s = np.where(np.abs(self.N[..., 2]) > np.abs(self.N[..., 0]), self.X, self.Z); Y = self.Y; pe = m * (Y > y0) * (Y < y1); self.tin(pe, GE, .55); k = np.floor(s / w + 1000); d = np.abs(s / w + 1000 - k - .5) * w; topo = y1 - .003 - d * d / w * 1.2
        for j, c in enumerate((AZ, VD, AZ, VM)): self.tin(pe * (k % 4 == j) * (d < w * .415) * (Y < topo), c, .5)
        self.ouro(m * ((Y <= y0) & (Y > y0 - .016)) + m * (Y >= y1))
    def fecha(self, k=.55, falha=.03): self.suja('#1a1009', k, .12, np.where(self.ou > .5, .25, 1)); self.gasta(.35, 1.2); self.poe(t.ouro(self, rug=.30, falha=falha), self.ou); return self


class _cobre:
    """What of a drawing covers the wood: read as its roughness."""
    def __init__(self, F): self.h, self.py, self.px, self.c, self.m, self.z = F.h, F.py, F.px, F.c, F.m, F.z; self.r = getattr(F, 'k', np.ones_like(F.z))


def Des(w, h, base='#3b2418', ppm=1000, seed=1): F = rv.Folha(w, h, ppm, 1, em_x=False, seed=seed, cor=base, asp=.42); F.c0 = F.c.copy(); return F
def nu(F, seed=3, k=.14):
    """The drawing done: where nothing was laid the wood is bare; the painter's hand over the rest."""
    F.k = np.clip(np.maximum(np.abs(F.c - F.c0).max(-1) * 60, (F.m > .5) * 1.0), 0, 1).astype(np.float32); return mao(F, seed, k)
def ret(F, *b): return F.mascara(lambda c, p: mo.ret(c, p, *b))
def fio(F, q, w, cor=GE, asp=.36, x0=0, y0=0, x1=None, y1=None):
    """A fillet let in the wood, q in from the edge, w wide: gold when cor is None."""
    x1, y1 = x1 or F.w, y1 or F.h; m = np.clip(ret(F, x0 + q, y0 + q, x1 - q, y1 - q) - ret(F, x0 + q + w, y0 + q + w, x1 - q - w, y1 - q - w), 0, 1); dour(F, m, .0006, w / 2) if cor is None else F.pinta(m, cor, 1, asp); return m
def dados(F, q, w, n, cores=(GE, '#2a1a10')):
    """A frame of little squares, two rows out of step — bone and ebony —, q in from the edge."""
    d = w / 2; X, Y = (np.arange(F.nx) + .5) / F.px, F.h - (np.arange(F.ny) + .5) / F.py; X, Y = np.meshgrid(X, Y); b = np.minimum(np.minimum(X, F.w - X), np.minimum(Y, F.h - Y)) - q; m = ((b > 0) & (b < w)).astype(np.float32); L = np.where(np.minimum(X, F.w - X) < np.minimum(Y, F.h - Y), Y - F.h / 2, X - F.w / 2); k = (np.floor(L / d + 1000) + np.floor(b / d)) % 2
    for j, c in enumerate(cores): F.pinta(m * (k == j), c, 1, .36)
def ondas(F, x0, y0, x1, y1, n=3, passo_=.012, cor=GE, w=.0016): return soma_(F, F.mascara(lambda c, p: [c.drawPath(mo.fita([(x, y0 + (i + .5) * (y1 - y0) / n + passo_ * .28 * math.sin(x * TAU / (passo_ * 4) + i * 1.3)) for x in np.linspace(x0, x1, 160)], [w] * 2), p) for i in range(n)]) * ret(F, x0, y0, x1, y1), cor, .0006, w)
def estrelas(F, x0, y0, x1, y1, passo_=.06, R=.010, m=1.0):
    nx, ny = max(1, int((x1 - x0) / passo_)), max(1, int((y1 - y0) / (passo_ * .8))); dx, dy = (x1 - x0) / nx, (y1 - y0) / ny; dour(F, F.mascara(lambda c, p: [estrela(c, p, x0 + dx * (i + .5 + .25 * (1 if j % 2 else -1)), y0 + dy * (j + .5), R, .1 * ((i * 7 + j * 3) % 5 - 2)) for j in range(ny) for i in range(nx)]) * m, .0010, R * .3)


# ------------------------------ the beasts and the figures ------------------------------
def folha_de(E, base=None):
    """A drawing of the canon (egipcio_canon.Estela) as one of these: bare where nothing was drawn."""
    z, c, r, m, k = E.campos(); F = type('F', (), {})(); F.w, F.h, F.px, F.py, F.z, F.c, F.r, F.m, F.k = E.w, E.h, E.ppm, E.ppm, z, c, r, m, k; return F


def cola(F, E):
    """A drawing of the canon laid over a sheet of the same size and grain."""
    C = E.campos(); q = [np.clip(np.arange(a) * b // a, 0, b - 1) for a, b in zip(F.z.shape, C[0].shape)]; z, c, r, m, k = (I if I.shape[:2] == F.z.shape else I[q[0]][:, q[1]] for I in C); k = nd.gaussian_filter(k, .6); F.z += z * k; F.c += (c - F.c) * k[..., None]; F.r += (r - F.r) * k; F.m = np.where(k > .5, m, F.m); return F


def bicho(F, B, x, y, e, alto, cores, espelho=False, so=None):
    """A figure of clay pressed on the sheet at (x, y), e its scale: painted by the names of its parts."""
    import figura as fg, grego_porta as gp
    P = gp.redondo(B, F.px * e)
    if espelho: P = fg.Peca(P.h[:, ::-1], P.m[:, ::-1], {k: v[:, ::-1] for k, v in P.tags.items()}, -(P.x0 + P.h.shape[1] / P.px), P.y0, P.px)
    fg.Cena(F).por(P, x, y, e, alto, alto * .2, cores, ref=np.percentile(P.h[P.m], 99)); return F


def _penas(B, raiz, z, n, a0, a1, L, tag, w=.012, curva=.10, k=.0005):
    for q in range(n):
        v = q / (n - 1); a = a0 + (a1 - a0) * v; r = np.array(raiz(v)); d = np.array([math.cos(a), math.sin(a)]); o = np.array([-d[1], d[0]]); l = L(v); B.fio([(*(r + d * l * i + o * curva * l * i * i), z + .0014 * q) for i in np.linspace(0, 1, 7)], [w * .7, w, w * 1.05, w, w * .9, w * .3], k, tag, .45)


PATO = {'corpo': ('#c08a4e', 1, .5, 0), 'peito': ('#8a3f22', 1, .5, 0), 'cabeca': ('#2f6a4a', 1, .45, 0), 'gola': (GE, 1, .5, 0), 'bico': (OC, 1, .4, 0), 'remige-l': ('#26384f', 1, .5, 0), 'remige': ('#2c4f82', 1, .5, 0), 'coberta': (TQ, 1, .5, 0), 'ombro': ('#e6dcc4', 1, .5, 0), 'cauda': ('#3a2a1c', 1, .5, 0), 'olho': (PR, 1, .2, 0)}
def pato():
    """A duck flushed from the reeds, to the right: 0.34 from bill to tail, its wings up."""
    import figura as fg
    B = fg.Barro(); fio_, elip = B.fio, B.elip; _penas(B, lambda v: (.045 + .045 * v, .015 + .075 * v), -.030, 7, 2.0, .95, lambda v: .12 + .05 * v, 'remige-l', .0135, .1); fio_([(.03, .01, -.02), (.07, .05, -.02), (.095, .10, -.02)], [.018, .014, .006], .006, 'ombro', .7)
    [fio_([(-.075, -.012 + .004 * q, .004), (-.120, -.022 + .016 * q, .004), (-.150, -.026 + .026 * q, .0)], [.014, .012, .003], .003, 'cauda', .5) for q in range(3)]; elip((-.010, -.004, 0), (.088, .038, .034), .14, .01); elip((.052, .010, .004), (.044, .032, .032), .45, .018, 'peito')
    fio_([(.080, .024, .006), (.108, .046, .008), (.128, .066, .008)], [.022, .0155, .0135], .006, 'cabeca'); fio_([(.092, .028, .010), (.086, .044, .010)], [.018, .016], .001, 'gola', .8); elip((.146, .074, .010), (.0235, .0170, .017), .10, .008, 'cabeca'); fio_([(.163, .074, .010), (.182, .070, .010), (.200, .068, .008)], [.0085, .0062, .0058], .002, 'bico', .6); elip((.150, .0785, .024), (.0038, .0036, .003), 0, .0004, 'olho')
    r2 = lambda v: (.022 - .050 * v, .012 + .098 * v); _penas(B, r2, .030, 10, 3.35, 1.75, lambda v: .115 + .075 * math.sin(v * 1.9), 'remige', .0135, -.10); _penas(B, r2, .044, 8, 3.2, 1.8, lambda v: .070 + .035 * v, 'coberta', .0125, -.08); fio_([(.035, .008, .040), (.024, .030, .050), (-.004, .072, .050), (-.028, .112, .048)], [.024, .021, .014, .006], .008, 'ombro', .8); return B


PEIXE = {'corpo': ('#6f9aa0', 1, .4, 0), 'ventre': ('#d8c9a0', 1, .4, 0), 'barba': ('#a8452c', 1, .45, 0), 'cabeca': ('#4f7d84', 1, .4, 0), 'escama': ('#8fb4b2', 1, .4, 0), 'olho': (OC, 1, .3, 0), 'pupila': (PR, 1, .2, 0)}
def peixe():
    """A river fish, round and high, to the right: 0.30 long."""
    import figura as fg
    B = fg.Barro(); [B.fio([(-.090, .002 * q, 0), (-.125, .012 * q, 0), (-.155, .024 * q, 0)], [.010, .009, .004], .002, 'barba', .5) for q in range(-2, 3)]; [B.fio([(-.070 + .016 * q, .040, 0), (-.082 + .016 * q, .074 + .012 * math.sin(q * .45), 0), (-.092 + .016 * q, .090 + .016 * math.sin(q * .45), 0)], [.007, .006, .002], .002, 'barba', .5) for q in range(9)]
    [B.fio([(-.050 + .016 * q, -.040, 0), (-.064 + .016 * q, -.074, 0)], [.007, .002], .002, 'barba', .5) for q in range(4)]; B.elip((-.010, 0, 0), (.098, .058, .034), 0, .004); B.elip((-.075, 0, 0), (.040, .022, .018), 0, .03); B.elip((.005, -.026, .008), (.078, .028, .026), 0, .010, 'ventre'); B.elip((.062, .002, .006), (.046, .042, .032), -.12, .004, 'cabeca')
    [B.elip((-.066 + .020 * i + .010 * (j % 2), -.022 + .015 * j, .033 - .10 * (abs(-.07 + .02 * i) ** 1.6) - .30 * abs(-.022 + .015 * j) ** 1.5), (.0105, .0080, .004), 0, .0006, 'escama') for j in range(5) for i in range(5)]; B.elip((.074, .013, .036), (.0095, .0095, .006), 0, .0005, 'olho'); B.elip((.075, .013, .041), (.005, .005, .004), 0, .0003, 'pupila'); B.fio([(.028, -.006, .036), (.006, -.016, .042), (-.012, -.018, .040)], [.011, .010, .003], .002, 'barba', .5); return B


def sol_alado(w, h, ppm=1100):
    """The winged sun of the lintels, w wide: its disc in the middle, two wings of three ranks of feathers."""
    E = ec.Estela(w, h, ppm); r = h * .30; y = h * .52
    for vi in (False, True): ec.asa(E, w / 2 + (r * .7 if not vi else -r * .7), y + r * .5, w / 2 * .84, h * .56, .004, vi)
    ec.sol(E, w / 2, y, r, .009); F = folha_de(E); n = int(.011 * ppm); g = np.pad(F.k > .5, 3 * n); g = nd.binary_closing(g, nd.generate_binary_structure(2, 1), iterations=n)[3 * n:-3 * n, 3 * n:-3 * n]
    F.c[g & (F.k < .5)] = rv.lin(rv.hexa('#0f1c40')); F.z[g] += .002; F.k = np.maximum(F.k, g).astype(np.float32); return F        # (one plate behind all the feathers: their tips scallop its edge, no air is sawn between them)


def quadro(w, h, ppm, cor, seed, n=2, base='#2f1a10', borda=.022, q=.010):
    """A painted panel: a border of blocks, its ground. → (the sheet, the mask of the ground, the ground's own frame)."""
    F = Des(w, h, base, ppm, seed); g = cercadura(F, q, q, w - q, h - q, borda, alto=.0012); F.pinta(g, cor, 1, .62); a = q + borda; return F, g, (a, a, w - a, h - a)


# ------------------------------ the tables ------------------------------
def gabinete(b):
    """The ruler's: ebony let in with bone, straight legs on gilt feet, a brace of slats on three sides, a thicket sawn in the middle of it."""
    b.parte('g-tampo', 1.6, .034, .80, faces='XyYzZ', peso=1.15); b.volta('g-gola', 1.50, .70, ('p', 0, .552), ('p', 0, .612), ('r', 0, .630, .5, 3), ('p', .001, .632), ('c', .040, .694, .55, 5), ('p', .040, .727), peso=1.2)
    b.cx('g-fundo', .75, .010, .70, faces='y', peso=.4); b.cx('g-perna', .052, .502, .052, faces='xXzZ', peso=1.5, r=.004); b.torno('g-pe', ('p', .001, 0), ('p', .026, 0), ('r', .026, .012, .5, 2), ('r', .024, .024, .45, 2), ('r', .026, .036, .45, 2), ('p', .030, .040), ('p', .031, .052), ('p', .001, .053), lados=12, peso=.8)
    b.cx('g-trava', 1.39, .028, .030, faces='yYzZ', peso=.9); b.cx('g-trava2', .59, .028, .030, faces='yYzZ', peso=.9); b.cx('g-ripa', .016, .332, .014, faces='xXzZ', peso=1.1); L = math.hypot(.205, .325); b.cx('g-esc', .014, L, .012, faces='xXzZ', peso=1.0)
    def moita_(c, p):
        mo.ret(c, p, .0, 0, .40, .014); mo.ret(c, p, .0, .318, .40, .332)
        for x, h, R, br, g in ((.20, .225, .078, False, 0), (.105, .175, .062, False, .10), (.295, .175, .062, False, -.10), (.152, .110, .046, True, .06), (.248, .110, .046, True, -.06), (.040, .130, .050, True, .05), (.360, .130, .050, True, -.05)): [papiro(c, p, x, .008, h, R, k, g, .013, br) for k in (0, 1, 2)]
        for x in (.105, .295): c.drawPath(mo.fita([(x + (.018 if x < .2 else -.018) * -1, .225), (x + (-.03 if x < .2 else .03), .325)], [.006, .006]), p)
        mo.ret(c, p, .194, .295, .206, .325)
    b.corte('g-moita', .40, .332, moita_, quinas=300, miolo=14, verso=True, peso=1.1, g=.010)
    ds = [M(s * .327, .383, .32, 0, 0, s_ * math.atan2(.205, .325)) for s in (1, -1) for s_ in (1, -1)]; ds += [M(s * .567, .383, .32, 0, 0, s_ * math.atan2(.205, .325)) for s in (1, -1) for s_ in (1, -1)]
    lad = [M(s * .72, .383, 0, q90) @ M(s2 * .168, 0, 0, 0, 0, s2 * math.atan2(.205, .325)) for s in (1, -1) for s2 in (1, -1)]
    b.monta('mesa-gabinete', ('g-tampo', M(0, .743), vira(M(0, .743))), ('g-gola', M(), M(ry=PI)), ('g-fundo', M(.375, .557), M(-.375, .557)), ('g-perna', *[M(x, .302, z) for x in (.72, -.72) for z in (.32, -.32)]), ('g-pe', *[M(x, 0, z) for x in (.72, -.72) for z in (.32, -.32)]),
        ('g-trava', M(0, .202, .32)), ('g-trava2', M(.72, .202, 0, q90), M(-.72, .202, 0, -q90)), ('g-ripa', *[M(x, .384, .32) for x in (.21, -.21, .447, -.447)], *[M(x, .384, z) for x in (.72, -.72) for z in (.063, -.063)]), ('g-esc', *ds, *lad), ('g-moita', M(0, .216, .32)),
        anc=dict(apoio1=(0, .76, .10, 1.40, .50), apoio2=(-.55, .76, -.18, .36, .32), apoio3=(.55, .76, -.18, .36, .32)))


def mapa(b):
    """The map's: a flat top on a hollow cornice, borne by a thicket of papyrus that stands in its own pond."""
    b.parte('m-tampo', 1.8, .045, 1.2, 2, 2, faces='XYZ', passo_=.008, peso=.95); b.volta('m-gola', 1.62, 1.02, ('p', 0, .690), ('r', 0, .712, .5, 3), ('p', .001, .714), ('c', .050, .788, .55, 5), ('p', .050, .806), peso=1.1); b.cx('m-fundo', .81, .010, .51, faces='y', peso=.4); b.parte('m-lago', 1.62, .080, 1.02, 2, 2, faces='XYZ', peso=1.05, r=.004, passo_=.008)
    H = .080; pf = (('p', .001, H - .004), ('p', .0135, H - .004), ('p', .0165, H + .040), ('p', .0125, H + .170), ('p', .0100, H + .432), ('r', .0100, H + .458, .5, 2), ('p', .0110, H + .460), ('c', .056, H + .586, .10, 3), ('r', .050, H + .601, .4, 1), ('p', .013, H + .603), ('p', .013, .690))
    b.torno('m-papiro', *pf, lados=10, relevo=lambda U, V, an, y: -.0011 * np.abs(np.sin(an * 7)) * passo(H + .47, H + .50, y) * passo(H + .600, H + .59, y) - .0009 * np.abs(np.sin(an * 3)) * passo(H + .10, H + .16, y) * passo(H + .43, H + .42, y), peso=.95)
    pf = (('p', .001, H - .004), ('p', .0125, H - .004), ('p', .0150, H + .038), ('p', .0115, H + .160), ('p', .0095, H + .430), ('r', .0215, H + .490, .10, 1), ('p', .0225, H + .520), ('p', .0150, H + .575), ('p', .0100, H + .600), ('p', .0110, .690)); b.torno('m-botao', *pf, lados=9, relevo=lambda U, V, an, y: -.0012 * np.abs(np.sin(an * 4)) * passo(H + .43, H + .46, y) - .0009 * np.abs(np.sin(an * 3)) * passo(H + .10, H + .16, y) * passo(H + .43, H + .42, y), peso=.95)
    gomo = lambda U, V, an, y: -.0060 * (1 - np.abs(np.sin(an * 4))) ** 1.6 * passo(H + .035, H + .06, y) * passo(H + .438, H + .430, y) - .0045 * (1 - np.abs(np.sin(an * 4))) ** 1.6 * passo(H + .484, H + .50, y) * passo(H + .592, H + .58, y)
    pf = (('p', .001, H - .004), ('p', .046, H - .004), ('p', .046, H + .024), ('p', .034, H + .026), ('r', .039, H + .090, .10, 2), ('p', .031, H + .330), ('p', .030, H + .440), ('p', .033, H + .441), ('p', .033, H + .481), ('p', .030, H + .482), ('r', .043, H + .530, .16, 2), ('p', .033, H + .594), ('p', .046, H + .595), ('p', .046, .690)); b.torno('m-canto', *pf, lados=14, relevo=gomo, voltas=240, peso=1.0)
    X, Z = .745, .445; lx = np.linspace(-X, X, 7)[1:-1]; lz = np.linspace(-Z, Z, 5)[1:-1]; pts = [(x, z, i) for z in (Z, -Z) for i, x in enumerate(lx)] + [(x, z, i) for x in (X, -X) for i, z in enumerate(lz)]
    b.monta('mesa-mapa', ('m-tampo', *quatro(.8275)), ('m-gola', M(), M(ry=PI)), ('m-fundo', *[M(x, .696, z) for x in (.405, -.405) for z in (.255, -.255)]), ('m-lago', *quatro(.040)),
        ('m-papiro', *[M(x, 0, z, i * .7) for x, z, i in pts if i % 2 == 0]), ('m-botao', *[M(x, 0, z, i * .9) for x, z, i in pts if i % 2]), ('m-canto', *[M(x, 0, z) for x in (X, -X) for z in (Z, -Z)]), anc=dict(apoio1=(0, .85, 0, 1.62, 1.02), mapa=(0, .85, 0, 1.62, 1.02)))


def escriba(b):
    """The scribe's: a low coffer top with the palette sunk in it, a gallery at its back, a shelf of reed matting between the legs."""
    a = f.caixa_alta(1.0, .040, .60, .003, .004); l = f.caixa(1.0, .040, .60, faces='xXyYzZ'); b.add('e-tampo', a, l, peso=1.0)
    b.volta('e-gola', .92, .52, ('p', 0, .560), ('p', 0, .648), ('r', 0, .662, .5, 3), ('p', .001, .664), ('c', .026, .702, .55, 4), ('p', .026, .711), peso=1.1); b.cx('e-fundo', .92, .010, .52, faces='y', peso=.4); b.cx('e-perna', .046, .520, .046, faces='xXzZ', peso=1.2, r=.004); b.torno('e-pe', ('p', .001, 0), ('p', .022, 0), ('r', .025, .014, .5, 2), ('r', .024, .030, .5, 2), ('p', .026, .034), ('p', .026, .042), ('p', .001, .043), lados=12, peso=.8)
    b.cx('e-vara', .83, .026, .026, faces='yYzZ', peso=.8); b.cx('e-vara2', .43, .026, .026, faces='yYzZ', peso=.8); b.cx('e-esteira', .83, .012, .43, faces='yY', peso=.8, passo_=.004)
    L = .165; a = f.varre(f.redonda(28, .0095), np.stack([np.linspace(-L / 2, L / 2, 40), .020 * np.cos(np.linspace(-q90, q90, 40)), np.zeros(40)], 1)); l = f.varre(f.redonda(6, .0095), np.stack([np.linspace(-L / 2, L / 2, 4), .020 * np.cos(np.linspace(-q90, q90, 4)), np.zeros(4)], 1), tampas=False); b.add('e-mao', a, f.fecha_normais(l, 70), peso=.9)
    b.volta('e-galeria', .92, .024, ('p', 0, 0), ('p', 0, .012), ('c', .010, .030, .5, 3), ('p', .010, .038), faces=(0, 1, 2, 3), peso=.8); b.cx('e-gal2', .94, .004, .044, faces='Y', peso=.6)
    b.monta('mesa-escriba', ('e-tampo', M(0, .730)), ('e-gola', M(), M(ry=PI)), ('e-fundo', M(0, .566)), ('e-perna', *[M(x, .302, z) for x in (.437, -.437) for z in (.237, -.237)]), ('e-pe', *[M(x, 0, z) for x in (.437, -.437) for z in (.237, -.237)]), ('e-vara', M(0, .215, .237), M(0, .215, -.237, PI)), ('e-vara2', M(.437, .215, 0, q90), M(-.437, .215, 0, -q90)), ('e-esteira', M(0, .222, 0)),
        ('e-mao', *[M(sx * .362, .502, sz * .237, 0 if sx > 0 else PI, 0, -PI / 4 + 0) for sx in (1, -1) for sz in (1, -1)], *[M(sx * .437, .502, sz * .162, -q90 if sz > 0 else q90, 0, -PI / 4) for sx in (1, -1) for sz in (1, -1)]), ('e-galeria', M(0, .750, -.270)), ('e-gal2', M(0, .786, -.270)), anc=dict(apoio1=(.02, .75, .06, .86, .36), apoio2=(0, .228, 0, .78, .38), nicho1=(-.20, .75, -.185, .34, .01, .05)))


def d_tampo_g():
    """Half of the ruler's top, its seam at the left: bone and ebony squares, a gilt line, a papyrus at each corner, half a star in the middle."""
    F = Des(1.6, .80, ppm=900, seed=4); fio(F, .008, .005, None); dados(F, .018, .024, 0); fio(F, .046, .003, None); fio(F, .074, .0035); q = .088; k = F.mascara(lambda c, p: [mo.ret(c, p, q, q, F.w - q, F.h - q)]); F.pinta(np.clip(k - F.mascara(lambda c, p: mo.ret(c, p, q + .0018, q + .0018, F.w - q - .0018, F.h - q - .0018)), 0, 1), GE, .9, .36)
    for sx in (0, 1):
        for sy in (0, 1): m = lambda j, sx=sx, sy=sy: F.mascara(lambda c, p: papiro(c, p, .105 if not sx else 1.495, .105 if not sy else .695, .050, .042, j, -PI / 4 * (1 if not sx else -1) if not sy else (-PI * .75 if not sx else PI * .75), .006)); [F.pinta(m(j), c, 1, .38) for j, c in ((0, GE), (2, GE), (4, '#3f6a58'))]; dour(F, m(5), .0006, .002)
    R = .075; c0 = (.80, .40); F.pinta(F.mascara(lambda c, p: mo.disco(c, p, *c0, R + .014)), GE, 1, .36); F.pinta(F.mascara(lambda c, p: mo.disco(c, p, *c0, R + .010)), NOITE, 1, .42); dour(F, F.mascara(lambda c, p: [c.drawPath(mo.fita([c0, (c0[0] + R * .55 * math.sin(a), .4 + R * .55 * math.cos(a)), (c0[0] + R * math.sin(a), .4 + R * math.cos(a))], [.011, .009, .003]), p) for a in np.arange(8) * TAU / 8]), .0008, .004); F.pinta(F.mascara(lambda c, p: mo.disco(c, p, *c0, .010)), VM, 1, .4); return nu(F)


def d_perna(h, w=.052):
    """A leg's face: two lines of bone, a papyrus rising from the foot in the old way."""
    F = Des(w, h, ppm=1600, seed=7); [F.pinta(ret(F, x, .10, x + .0022, h - .040), GE, 1, .36) for x in (.007, w - .0092)]; F.pinta(ret(F, .007, h - .042, w - .007, h - .0398), GE, 1, .36)
    pt = lambda n, k, H, W: F.mascara(lambda c, p: [c.drawPath(mo.via([(w / 2 + k * (i - (n - 1) / 2) * W * .55 - W / 2, 0), (w / 2 + k * (i - (n - 1) / 2) * W * .55 - W * .42, H * .5), (w / 2 + k * (i - (n - 1) / 2) * W * .55, H), (w / 2 + k * (i - (n - 1) / 2) * W * .55 + W * .42, H * .5), (w / 2 + k * (i - (n - 1) / 2) * W * .55 + W / 2, 0)], True), p) for i in range(n)])
    F.pinta(pt(2, 1, .115, .026), GE, 1, .36); F.pinta(pt(2, 1, .102, .019), AZ, 1, .42); F.pinta(pt(1, 1, .092, .022), GE, 1, .36); F.pinta(pt(1, 1, .080, .015), VM, 1, .42); dour(F, ret(F, 0, h - .028, w, h - .012), .0008, .004); return nu(F)


def d_tampo_m():
    F = Des(1.8, 1.2, '#8a4d29', 700, 9); fio(F, .006, .006, None); cercadura(F, .016, .016, 1.784, 1.184, .032, alto=.0006); fio(F, .070, .004, '#2a1a10'); fio(F, .078, .0022, None); return nu(F)
def d_lago():
    """The pond: night-green water, the lotus open and shut on it, their round leaves, the light on the ripples."""
    F = Des(1.62, 1.02, ppm=800, seed=12); F.pinta(ret(F, 0, 0, 2, 2), '#1b4a60', 1, .26); n = rv.ruido(F.ny, F.nx, .12 * F.px, 5, 3, wx=False, wy=False); F.c *= (1 + .35 * n)[..., None]; ondas(F, .0, .0, 1.62, 1.02, 20, .020, '#5f9aa5', .0014); rs = np.random.default_rng(4); L = []
    for i in range(400):
        x, y, r = .81 + rs.uniform(.05, .74), .51 - rs.uniform(.05, .44), rs.uniform(.040, .066)
        if all(math.hypot(x - a, y - c) > r + d + .012 for a, c, d in L): L.append((x, y, r))
    L = L[:13]; a_ = rs.uniform(0, TAU, 13); fo = lambda k: F.mascara(lambda c, p: [c.drawPath(mo.via([(sx * (x - .81) + .81, y)] + [(sx * (x + r * k * math.cos(a + t_) - .81) + .81, y + r * k * math.sin(a + t_)) for t_ in np.linspace(.16, TAU - .16, 40)], True), p) for (x, y, r), a in zip(L, a_) for sx in (1, -1)]); soma_(F, fo(1), '#2f6a48', .0016, .004); soma_(F, fo(.86), VD, .0004, .003)
    F.pinta(F.mascara(lambda c, p: [c.drawPath(mo.fita([(sx * (x - .81) + .81, y), (sx * (x + r * .8 * math.cos(a + t_) - .81) + .81, y + r * .8 * math.sin(a + t_))], [.0016, .0006]), p) for (x, y, r), a in zip(L, a_) for sx in (1, -1) for t_ in np.linspace(.5, TAU - .5, 7)]), '#8fbf8a', .7)
    for i, (x, y, r) in enumerate(L):
        if i % 3: continue
        for sx in (1, -1):
            cx, cy = sx * (x + r * 1.05 - .81) + .81, y + r * .75
            for R, k0, c in ((r * .92, 0, GE), (r * .66, .5, '#e9a79a' if i % 2 else '#7fa6cc'), (r * .36, 0, GE)): soma_(F, F.mascara(lambda c_, p: [c_.drawPath(mo.via([(cx, cy), (cx + R * .62 * math.cos(q_ - .30), cy + R * .62 * math.sin(q_ - .30)), (cx + R * math.cos(q_), cy + R * math.sin(q_)), (cx + R * .62 * math.cos(q_ + .30), cy + R * .62 * math.sin(q_ + .30))], True), p) for q_ in (np.arange(8) + k0) * TAU / 8]), c, .0012, .003)
            dour(F, F.mascara(lambda c, p: mo.disco(c, p, cx, cy, r * .17)), .0012, .004)
    return nu(F)
def d_escriba():
    """The scribe's top: acacia, a field framed in ebony and bone, and at the back the palette: the reeds' groove, the red pan and the black one, empty and stained."""
    F = Des(1.0, .60, '#b0793f', 1100, 15); fio(F, .0, .012, '#2f1b10'); fio(F, .012, .003); fio(F, .040, .0040, '#2f1b10', y1=.46); fio(F, .044, .0016, y1=.456)
    g = F.mascara(lambda c, p: c.drawRoundRect(rv.skia.Rect.MakeLTRB(.13, .464, .47, .506), .02, .02, p)); g1 = F.mascara(lambda c, p: c.drawRoundRect(rv.skia.Rect.MakeLTRB(.124, .458, .476, .512), .025, .025, p)); F.pinta(np.clip(g1 - g, 0, 1), '#2f1b10', 1, .4); F.pinta(g, '#5a351b', 1, .5); F.cava(g, .0070, 'redondo', .016)
    for x, c in ((.60, '#5c1d12'), (.69, '#15110f')): an = F.mascara(lambda k, p: mo.disco(k, p, x, .485, .033)); o = F.mascara(lambda k, p: mo.disco(k, p, x, .485, .026)); dour(F, np.clip(an - o, 0, 1), .0012, .003); F.pinta(o, c, 1, .55); F.cava(o, .0060, 'redondo', .018)
    m = lambda j: F.mascara(lambda c, p: [papiro(c, p, x, .462, .022, .017, j, 0, .004, i % 2 == 1) for i, x in enumerate(np.linspace(.79, .93, 5))]); [F.pinta(m(j), c, 1, .4) for j, c in ((0, GE), (2, GE), (4, VD))]; return nu(F)
def d_gola_e(w, h):
    F = Des(w, h, '#b0793f', 1200, 16); q = .012; k = ret(F, q, q, w - q, h - q); F.pinta(k, '#2f1b10', 1, .4); k = ret(F, q + .003, q + .003, w - q - .003, h - q - .003); F.pinta(k, GE, 1, .6); n = max(3, int((w - .06) / .062)); p_ = (w - .06) / n; pl = [(.03 + p_ * (i + .5), q + .004, .026 if i % 2 == 0 else .020, .019 if i % 2 == 0 else .013, i % 2 == 1, 0) for i in range(n)]; moita(F, pl, k, .0045, True, .25); return nu(F)


@feito
def est_mesas(tam=TAM):
    r = assado('est_mesas', lambda: assa((gabinete, mapa, escriba), tam)); T = Tinta(r); X, Y, Z, N = T.X, T.Y, T.Z, T.N; gz, gx = np.abs(N[..., 2]) > .6, np.abs(N[..., 0]) > .6; lado = np.where(gz, X, Z)
    # the ruler's
    T.pau(('g-tampo', 'g-gola', 'g-fundo', 'g-trava', 'g-trava2'), (1, 0, 0)); T.pau(('g-perna', 'g-ripa', 'g-esc', 'g-pe', 'g-moita'), (0, 1, 0)); T.face('g-tampo', d_tampo_g(), 'Y', so=(N[..., 1] > 0)); bei = T.i('g-tampo') * (np.abs(N[..., 1]) < .5); T.blocos(bei * (np.abs(Y) < .008), np.where(np.abs(N[..., 2]) > .5, X, Z), 0, .018, (GE, '#2a1a10')); T.ouro(bei * (np.abs(np.abs(Y) - .0115) < .0016))
    T.penas('g-gola', .634, .706, .0200); fx = T.i('g-gola') * (Y < .612); T.blocos(fx * (np.abs(Y - .582) < .016), lado, 0, .030, (GE, AZ, GE, VM)); T.ouro(fx * (np.abs(np.abs(Y - .582) - .0205) < .0022))
    F = d_perna(.502); T.face('g-perna', F, 'Z'); T.face('g-perna', F, 'X'); T.ouro(T.i('g-pe')); tr = T.i('g-trava', 'g-trava2') * (np.abs(N[..., 1]) < .5); T.blocos(tr * (np.abs(Y) < .0045), X, 0, .022, (GE, '#2a1a10'))
    T.osso(T.i('g-ripa') * (np.abs(Y) < .125)); T.ouro(T.i('g-ripa') * (np.abs(np.abs(Y) - .132) < .007)); T.osso(T.i('g-esc') * (np.abs(Y) < .135)); T.ouro(T.i('g-esc') * (np.abs(np.abs(Y) - .142) < .007))
    F = Des(.40, .332, ppm=1200, seed=21); pl = [(.20, .008, .225, .078, False, 0), (.105, .008, .175, .062, False, .10), (.295, .008, .175, .062, False, -.10), (.152, .008, .110, .046, True, .06), (.248, .008, .110, .046, True, -.06), (.040, .008, .130, .050, True, .05), (.360, .008, .130, .050, True, -.05)]; moita(F, pl, 1.0, .015, True, .5); T.face('g-moita', nu(F), 'Z', y0=.166); T.ouro(T.i('g-moita') * ((Y < .014) | (Y > .318)))
    # the map's
    T.pau(('m-tampo', 'm-fundo', 'm-gola'), (1, 0, 0), 'cedro'); T.pau(('m-canto',), tom='cedro'); T.face('m-tampo', d_tampo_m(), 'Y', so=(N[..., 1] > 0)); bei = T.i('m-tampo') * (np.abs(N[..., 1]) < .5); T.ouro(bei * (np.abs(np.abs(Y) - .0165) < .0024)); T.penas('m-gola', .716, .794, .0220); m = T.i('m-gola') * (Y < .695); T.ouro(m)
    T.face('m-lago', d_lago(), 'Y', so=(N[..., 1] > 0)); bo = T.i('m-lago') * (N[..., 1] < .5); T.tin(bo, '#1b4a60', .42); sx = np.where(np.abs(N[..., 2]) > .5, X, Z); T.tin(bo * (np.abs(np.abs(((sx / .034) % 1) - .5) * .034 - (.0085 + (Y % .016) - .008)) < .0022) * (np.abs(Y) < .027), GE, .5); T.ouro(bo * (np.abs(np.abs(Y) - .0325) < .0045))
    H = .080; an = np.arctan2(X, Z); ps = T.i('m-papiro', 'm-botao', 'm-canto'); ta = t.ruido(T.P, .09, 6, 3)
    T.tin(ps * (Y > H + .02), '#5c8451', .58, .22); T.tin(ps * (Y > H + .02) * passo(.45, .75, ta), '#7d9a5e', .6, .2); fi = np.abs(((an * 9 / TAU) % 1) - .5); T.tin(ps * (Y > H + .02) * (fi < .035), '#35603f', .55); ba = H + .150 - .060 * np.abs(((an * 3 / TAU) % 1) * 2 - 1); T.tin(ps * (Y < ba + .005), GE, .55); T.tin(ps * (Y < ba), '#7c4a24', .55); T.tin(ps * (Y < ba - .012) * (np.abs(((an * 3 / TAU + .5) % 1) - .5) < .06), '#a8713c', .55)
    pp = T.i('m-papiro'); u_ = pp * (Y > H + .462) * (Y < H + .600); T.tin(u_, '#7ea262', .5); T.tin(u_ * (np.abs(((an * 14 / TAU) % 1) - .5) < .12), GE, .55); cal = Y < H + .500 + .045 * np.abs(((an * 4 / TAU) % 1) * 2 - 1); T.tin(u_ * cal, '#2f5f48', .5); T.ouro(pp * (((Y > H + .582) & (Y < H + .604)) | (np.abs(Y - H - .446) < .014)))
    bt = T.i('m-botao'); u_ = bt * (Y > H + .432) * (Y < H + .600); T.tin(u_, '#8fae74', .5); T.tin(u_ * (Y < H + .490 + .070 * np.abs(((an * 4 / TAU) % 1) * 2 - 1)), '#2f5f48', .5); T.ouro(bt * (np.abs(Y - H - .432) < .007)); T.ouro(bt * (Y > .672))
    ca = T.i('m-canto'); k = np.floor((Y - H - .441) / .008); [T.tin(ca * (Y > H + .4405) * (Y < H + .4815) * (k % 3 == j), c, .5) for j, c in enumerate((AZ, OC, VM))]; T.tin(ca * (Y > H + .482) * (Y < H + .594), '#8fae74', .5); T.tin(ca * (Y > H + .482) * (Y < H + .594) * (Y < H + .515 + .06 * np.abs(((an * 4 / TAU) % 1) * 2 - 1)), '#2f5f48', .5); T.ouro(ca * ((Y < H + .025) | (Y > H + .5945)))
    # the scribe's
    T.pau(('e-tampo', 'e-gola', 'e-fundo', 'e-vara', 'e-vara2'), (1, 0, 0), 'acacia'); T.pau(('e-perna', 'e-pe', 'e-mao'), tom='acacia'); T.pau(('e-galeria', 'e-gal2'), (1, 0, 0)); T.face('e-tampo', d_escriba(), 'Y', so=(N[..., 1] > 0)); bei = T.i('e-tampo') * (np.abs(N[..., 1]) < .5); T.tin(bei * (np.abs(Y) < .0055), '#2f1b10', .4)
    T.face('e-gola', d_gola_e(.92, .088), 'Z', y0=.604); T.face('e-gola', d_gola_e(.52, .088), 'X', y0=.604); T.penas('e-gola', .665, .7045, .0150); T.tin(T.i('e-perna') * (np.abs(np.where(gz, X, Z)) > .0175), '#2f1b10', .4); T.osso(T.i('e-perna') * (np.abs(np.abs(np.where(gz, X, Z)) - .0155) < .0013)); T.tin(T.i('e-pe'), '#2f1b10', .4); T.ouro(T.i('e-pe') * (Y > .031)); T.ouro(T.i('e-galeria') * (Y > .031))
    es = T.i('e-esteira'); a1, a2 = X / .011, Z / .011; tr = np.where((np.floor(a1) + np.floor(a2)) % 2 == 0, np.abs((a1 % 1) - .5), np.abs((a2 % 1) - .5)); T.poe(t.pano(T, '#c9a765', rug=.8), es); T.alt = T.alt + (es * (.5 - tr) * .0030).astype(np.float32); entrega('est_mesas', r, T.fecha())


# ------------------------------ the tall things ------------------------------
SINAIS = ('botao', 'flor', 'estrela', 'no', 'agua')      # (signs of the workshop's own making, that say nothing: buds, an open flower, a star, a knot, water)
def sinal(c, p, k, x, y, s):
    q = lambda P, w, **o: c.drawPath(mo.fita([(x + a * s, y + b * s) for a, b in P], [i * s for i in w], **o), p)
    if k == 'botao': [papiro(c, p, x + d * s, y - .5 * s, h * s, R * s, j, 0, .09 * s, True) for d, h, R in ((0, .52, .34), (-.30, .34, .27), (.30, .34, .27)) for j in (0, 2)]
    if k == 'flor': [q([(0, -.30), (.34 * math.sin(a), -.30 + .44 * math.cos(a)), (.74 * math.sin(a), -.30 + .80 * math.cos(a))], [.10, .16, .03]) for a in (-1.15, -.58, 0, .58, 1.15)]; q([(0, -.5), (0, -.2)], [.13, .11])
    if k == 'estrela': estrela(c, p, x, y, .56 * s); mo.disco(c, p, x, y, .13 * s)
    if k == 'no': t_ = np.linspace(0, TAU, 60); q([(.24 * math.sin(a), .16 - .30 * math.cos(a)) for a in t_], [.10, .10]); q([(-.10, -.10), (-.34, -.5)], [.12, .15]); q([(.10, -.10), (.34, -.5)], [.12, .15]); q([(-.18, -.12), (.18, -.12)], [.13, .13])
    if k == 'agua': [q([(-.5 + i / 12, d + (.10 if i % 2 else -.10)) for i in range(13)], [.13, .13]) for d in (-.30, 0, .30)]; q([(-.42, -.40), (-.42, .40)], [.09, .09]); q([(.42, -.40), (.42, .40)], [.09, .09])
def faixa_sinais(w, h, e=.0):
    n = len(SINAIS); return lambda c, p: ([mo.ret(c, p, w * i / n - .0022, 0, w * i / n + .0022, h) for i in range(n + 1)], [sinal(c, p, k, w * (i + .5) / n, h / 2, (h - 2 * e) * .98) for i, k in enumerate(SINAIS)])


def arquivo(b):
    """The archive: under a hollow cornice with the winged sun, three rows of holes for the rolls, three coffers for the sealed ones, five tall jars."""
    b.parte('a-base', 1.56, .085, .43, faces='XYZ', peso=.8); b.cx('a-lado', .045, 1.735, .37, faces='XZ', peso=1.1); b.cx('a-dentro', .004, 1.735, .34, r=.0005, faces='x', peso=.3); b.cx('a-fundo', .71, .8675, .006, r=.0005, faces='Z', peso=.45); b.cx('a-costas', 1.46, 1.735, .010, faces='z', peso=.16); b.parte('a-tabua', 1.42, .022, .345, faces='yYZ', peso=.6); b.cx('a-reta', .016, .690, .320, faces='xXZ', peso=.5); b.parte('a-deita', 1.42, .016, .320, faces='yYZ', peso=.6)
    b.volta('a-gola', 1.51, .37, ('p', 0, 1.800), ('p', 0, 1.838), ('r', 0, 1.866, .5, 3), ('p', .001, 1.868), ('c', .040, 2.032, .30, 5), ('p', .040, 2.066), faces=(0, 1, 3), peso=1.1); b.parte('a-teto', 1.60, .034, .45, faces='XyYZz', peso=.5)
    S = sol_alado(.92, .150, 1000); b.corte('a-sol', .92, .150, S.k, esp=.012, quinas=110, miolo=16, alto=.008, peso=1.3, g=.012); b.sol = S
    # the jars: high shoulders, a rolled lip, the mouth a true hollow; each on its ring of reed
    fora = eb.arco_([(.040, .012), (.058, .080), (.082, .180), (.097, .262), (.092, .318), (.062, .358), (.0500, .378), (.0510, .392)], 10); pf = (('p', .001, .010), *fora, ('r', .060, .417, .35, 2), ('p', .047, .419), ('p', .043, .330), ('p', .001, .318)); b.torno('a-jarro', *pf, lados=20, relevo=lambda U, V, an, y: .0006 * np.sin(y * 420 + np.sin(an * 2)) * (y < .37), peso=1.2, g=.010)
    b.torno('a-rodilha', ('p', .046, 0), ('r', .046, .034, -.6, 3), ('p', .044, .034), lados=14, relevo=lambda U, V, an, y: .0022 * np.abs(np.sin(an * 14 + y * 60)), peso=.6)
    for k in range(3): b.cx('a-cofre%d' % (k + 1), .420, .250, .280, faces='xXZ', peso=1.7)
    b.volta('a-tampa', .420, .280, ('p', 0, 0), ('c', .016, .026, .5, 3), ('p', .016, .036), faces=(0, 1, 3), peso=.9); b.cx('a-tampa2', .452, .012, .300, faces='xXYZ', peso=.7); b.torno('a-botao', ('p', .001, 0), ('p', .007, 0), ('p', .006, .010), ('r', .0150, .018, .5, 2), ('r', .001, .028, .5, 3), lados=10, peso=.9)
    y0, y1 = .085, .560; b.monta('estante-arquivo', ('a-base', M(0, .0425), vira(M(0, .0425))), ('a-lado', M(.7325, .9425), vira(M(-.7325, .9425))), ('a-dentro', M(.7080, .9425, -.004), vira(M(-.7080, .9425, -.004))), ('a-fundo', *[m for y in (.51875, 1.38625) for m in (M(.355, y, -.176), vira(M(-.355, y, -.176)))]), ('a-costas', M(0, .9425, -.180)), ('a-tabua', *[m for y in (y1 + .011, 1.099) for m in (M(0, y), vira(M(0, y)))]), ('a-reta', *[M(x, 1.455, -.010) for x in np.linspace(-.71, .71, 8)[1:-1]]), ('a-deita', *[m for y in (1.338, 1.569) for m in (M(0, y, -.010), vira(M(0, y, -.010)))]),
        ('a-gola', M()), ('a-teto', M(0, 2.083), vira(M(0, 2.083))), ('a-sol', M(0, 1.885, .204, 0, .20)), ('a-jarro', *[M(x, y0, .030, i * 1.3) for i, x in enumerate(np.linspace(-.565, .565, 5))]), ('a-rodilha', *[M(x, y0, .030) for x in np.linspace(-.565, .565, 5)]),
        *[('a-cofre%d' % (k + 1), M((k - 1) * .468, y1 + .147, .020)) for k in range(3)], ('a-tampa', *[M((k - 1) * .468, y1 + .272, .020) for k in range(3)]), ('a-tampa2', *[M((k - 1) * .468, y1 + .314, .020) for k in range(3)]), ('a-botao', *[M((k - 1) * .468, y1 + .240, .159, 0, q90) for k in range(3)]),
        anc={**{'nicho%d' % (j * 7 + i + 1): (-.71 + 1.42 * (i + .5) / 7, (1.110, 1.346, 1.577)[j], .0, .180, .205, .30) for j in range(3) for i in range(7)}, **{'boca%d' % (i + 1): (x, y0 + .419, .030, .088) for i, x in enumerate(np.linspace(-.565, .565, 5))}})


def tesouro(b):
    """The treasure's shelves: an open case under the night, a leaf of gilt signs sawn out along every shelf, papyrus shafts at the corners."""
    b.parte('t-base', 1.56, .090, .48, faces='XYZ', peso=.8); b.cx('t-lado', .030, 1.545, .38, faces='XZ', peso=1.0); b.cx('t-dentro', .004, .430, .37, r=.0005, faces='x', peso=.8); b.cx('t-fundo', .72, .430, .004, r=.0005, faces='Z', peso=1.0); b.cx('t-costas', 1.46, 1.545, .010, faces='z', peso=.16); b.parte('t-tabua', 1.46, .026, .400, faces='yYZ', peso=.7)
    b.volta('t-gola', 1.50, .42, ('p', 0, 1.635), ('p', 0, 1.672), ('r', 0, 1.700, .5, 3), ('p', .001, 1.702), ('c', .036, 1.822, .36, 5), ('p', .036, 1.858), faces=(0, 1, 3), peso=1.1); b.parte('t-teto', 1.60, .044, .50, faces='XyYZz', peso=.5); b.cx('t-forro', 1.46, .010, .40, faces='y', peso=.25)
    b.corte('t-sinais', .480, .088, faixa_sinais(.480, .088), esp=.012, quinas=190, miolo=15, ppm=1600, alto=.004, peso=1.8, g=.008); b.cx('t-trilho', .480, .009, .014, r=.002, faces='yYZ', peso=1.0)
    H = .090; gomo = lambda U, V, an, y: -.0045 * (1 - np.abs(np.sin(an * 4))) ** 1.6 * passo(H + .05, H + .09, y) * passo(1.36, 1.34, y) - .0032 * (1 - np.abs(np.sin(an * 4))) ** 1.6 * passo(1.42, 1.45, y) * passo(1.56, 1.54, y)
    pf = (('p', .001, H), ('p', .036, H), ('p', .036, H + .026), ('p', .024, H + .028), ('r', .029, H + .130, .08, 2), ('p', .0235, H + .60), ('p', .0215, 1.360), ('p', .0245, 1.361), ('p', .0245, 1.416), ('p', .0215, 1.417), ('r', .034, 1.480, .16, 2), ('p', .025, 1.585), ('p', .036, 1.586), ('p', .036, 1.636)); b.torno('t-canto', *pf, lados=12, relevo=gomo, voltas=200, peso=1.0)
    ys = (.090, .520, .930, 1.300); fx = (*[y - .126 for y in ys[1:]], 1.535); b.monta('estante-tesouro', ('t-base', M(0, .045), vira(M(0, .045))), ('t-lado', M(.735, .8625, -.040), vira(M(-.735, .8625, -.040))), ('t-dentro', *[m for i, y in enumerate(ys) for m in (M(.7185 - .0004 * i, y + .215, -.040), vira(M(-.7185 + .0004 * i, y + .215, -.040)))]), ('t-fundo', *[m for i, y in enumerate(ys) for m in (M(.360, y + .215, -.222 + .0004 * i), vira(M(-.360, y + .215, -.222 + .0004 * i)))]), ('t-costas', M(0, .8625, -.226)), ('t-tabua', *[m for y in ys[1:] for m in (M(0, y - .013, -.020), vira(M(0, y - .013, -.020)))]), ('t-gola', M()), ('t-teto', M(0, 1.878), vira(M(0, 1.878))), ('t-forro', M(0, 1.640)),
        ('t-sinais', *[M(x, y + .006, .176) for y in fx for x in (-.480, 0, .480)]), ('t-trilho', *[M(x, y + d, .176) for y in fx for d in (.0045, .0955) for x in (-.480, 0, .480)]), ('t-canto', *[M(x, 0, .190) for x in (.735, -.735)]), anc={**{'apoio%d' % (i + 1): (0, y, -.020, 1.38, .36) for i, y in enumerate(ys)}, **{'nicho%d' % (i + 1): (0, y, -.020, 1.42, h - y, .38) for i, (y, h) in enumerate(zip(ys, (.394, .804, 1.174, 1.534)))}})


def oratorio(b):
    """The household's shrine: on a painted chest a small house of gold, its two leaves ajar on a night of stars, the winged sun over them, cobras along its brow."""
    b.cx('o-base', .88, .050, .43, faces='xXYZ', peso=.7); b.cx('o-arca', .80, .420, .37, faces='xXZ', peso=1.15); b.volta('o-gola', .80, .37, ('p', 0, .470), ('r', 0, .490, .5, 3), ('p', .001, .492), ('c', .028, .548, .5, 4), ('p', .028, .562), faces=(0, 1, 3), peso=1.1); b.cx('o-mesa', .88, .024, .43, faces='xXYZ', peso=.9)
    b.cx('o-soco', .60, .034, .285, faces='xXYZ', peso=.9); b.cx('o-lado', .030, .600, .265, faces='xXZ', peso=1.1); b.cx('o-fundo', .520, .600, .012, faces='Z', peso=1.2); b.cx('o-costas', .580, .800, .004, faces='z', peso=.2); b.cx('o-piso', .520, .006, .24, faces='Y', peso=.7); b.cx('o-verga', .580, .034, .265, faces='yZ', peso=.9); b.cx('o-altar', .20, .045, .13, faces='xXYZ', peso=.8)
    b.volta('o-gola2', .580, .265, ('p', 0, 1.250), ('r', 0, 1.274, .5, 3), ('p', .001, 1.276), ('c', .034, 1.356, .45, 5), ('p', .034, 1.376), faces=(0, 1, 3), peso=1.3); b.cx('o-teto', .656, .018, .305, faces='xXYZz', peso=.6)
    S = sol_alado(.500, .090, 1500); b.corte('o-sol', .500, .090, S.k, esp=.008, quinas=100, miolo=14, alto=.006, peso=1.5, g=.010); b.cx('o-folha', .242, .588, .016, faces='xXzZ', peso=1.9)
    C = cobras(.600, .104); b.corte('o-cobras', .600, .104, C.k, esp=.010, quinas=460, miolo=30, alto=.004, verso=False, peso=1.5, g=.010); b.torno('o-puxador', ('p', .001, 0), ('p', .006, 0), ('p', .005, .008), ('r', .012, .015, .5, 2), ('r', .001, .024, .5, 3), lados=9, peso=.9)
    zc = -.075; ab = math.radians(138); f1 = M(.262, 0, .055, ab) @ M(-.121, .916, .008); f2 = M(-.262, 0, .055, -ab) @ vira(M(.121, .916, .008)); y = .586
    b.monta('oratorio', ('o-base', M(0, .025)), ('o-arca', M(0, .260)), ('o-gola', M()), ('o-mesa', M(0, .574)), ('o-soco', M(0, y + .017, zc)), ('o-lado', M(.275, y + .334, zc), vira(M(-.275, y + .334, zc))), ('o-fundo', M(0, y + .334, zc - .126)), ('o-costas', M(0, y + .40, zc - .133), M(0, .312, -.184, 0, 0, 0, (1.378, .656, 1))), ('o-piso', M(0, y + .037, zc)), ('o-verga', M(0, 1.237, zc)), ('o-altar', M(0, y + .062, zc - .03)),
        ('o-gola2', M(0, 0, zc)), ('o-teto', M(0, 1.385, zc)), ('o-sol', M(0, 1.278, zc + .150, 0, .26)), ('o-folha', f1, f2), ('o-cobras', M(0, 1.394, zc + .128)), ('o-puxador', f1 @ M(-.112, -.02, .008, 0, q90), f2 @ M(-.112, -.02, .008, 0, q90)), anc=dict(apoio1=(0, .586, .13, .42, .12), apoio2=(0, y + .0845, zc - .03, .17, .10), nicho1=(0, .6705, zc, .50, .53, .22)))


def cobras(w, h, n=9, ppm=1500):
    E = ec.Estela(w, h, ppm); E.forma([(0, 0), (w, 0), (w, .0125), (0, .0125)], OURO_, .004, .002, .004, .3, 1)
    for i in range(n): ec.cobra(E, w * (i + .5) / n, .006, h * .74, .004, metal=0, cauda=False, vira=i < n / 2)
    return folha_de(E)


# (their drawings)
def d_alto(w, h, seed, cor=NOITE):
    """The side of a tall case: one great papyrus on the night, a duck over it, the river at its foot."""
    F, g, (x0, y0, x1, y1) = quadro(w, h, 640, cor, seed, borda=.024, q=.014); cx = w / 2; L = x1 - x0; yy = ((F.ny - .5 - np.arange(F.ny)) / F.py)[:, None]; F.pinta(g * np.clip((yy - y0) / (y1 - y0) * 1.1 - .2, 0, 1), '#0d1838', .7); F.pinta(ret(F, x0, y0, x1, y0 + .10), '#1f6070', 1, .4); ondas(F, x0, y0 + .012, x1, y0 + .095, 6, .012, '#8cc3c4', .0016)
    estrelas(F, x0 + .02, y0 + (y1 - y0) * .60, x1 - .02, y1 - .02, .075, .013, g); H = y1 - y0; moita(F, [(cx - L * .30, y0 + .07, H * .26, L * .17, True, .03), (cx + L * .30, y0 + .07, H * .30, L * .17, True, -.03), (cx - L * .20, y0 + .07, H * .38, L * .20, False, .05), (cx + L * .20, y0 + .07, H * .44, L * .20, False, -.05), (cx, y0 + .07, H * .56, L * .30, False, 0)], g, .016, True, .8); e = L / .40; bicho(F, pato(), cx - .02 * e, y0 + H * .80, e, .007, PATO); return nu(F, seed + 1)


def d_cofre_a(k):
    F, g, (x0, y0, x1, y1) = quadro(.420, .250, 1150, (GE, '#1f6070', GE)[k], 40 + k, borda=.018, q=.008); cx, cy = .21, .125
    if k == 0: moita(F, [(x0 + .03 + .044 * i, y0, (.075, .050)[i % 2], (.024, .017)[i % 2], i % 2 == 1, .02 * (3 - i)) for i in range(8)], g, .007, True, .6); bicho(F, pato(), cx - .062, cy + .006, .44, .006, PATO); bicho(F, pato(), cx + .090, cy + .028, .32, .006, PATO)
    if k == 1: ondas(F, x0, y0, x1, y1, 9, .013, '#7fb9bb', .0014); bicho(F, peixe(), cx - .070, cy + .012, .52, .006, PEIXE); bicho(F, peixe(), cx + .095, cy - .030, .42, .006, PEIXE, True)
    if k == 2: moita(F, [(cx + d * .050, y0, h, r, br, -d * .05) for d, h, r, br in ((0, .115, .044, False), (-1, .085, .034, False), (1, .085, .034, False), (-2, .080, .024, True), (2, .080, .024, True), (-3, .050, .028, False), (3, .050, .028, False))], g, .008, True, .6); bicho(F, pato(), x0 + .062, cy + .044, .26, .005, PATO); bicho(F, pato(), x1 - .062, cy + .044, .26, .005, PATO, True)
    F.pinta(ret(F, x0, y0, x1, y0 + .006), VM, 1, .5); return nu(F, 50 + k)


def d_noite(w, h, seed, ppm=1000, base='#152a58', pa=.105, R=.024):
    """The night at the back of a case: rows of gilt stars, thinner toward the foot, the thin moon."""
    F = Des(w, h, base, ppm, seed); F.pinta(ret(F, 0, 0, w, h), base, 1, .62); F.c0 = F.c0 * 0 + 9; yy = ((F.ny - .5 - np.arange(F.ny)) / F.py)[:, None]; F.pinta(np.clip(yy / h, 0, 1) * np.ones_like(F.z), '#0c1737', .8); estrelas(F, .02, .02, w - .02, h - .02, pa, R); return nu(F, seed + 1, .20)


def d_folha():
    """A leaf of the shrine: on the beaten gold a lady of the house offers a lotus to what is within."""
    w, h = .242, .588; E = ec.Estela(w, h, 1500, OURO_, .30); E.ids[0] = (0, 0, .01, .30, 1.0); fx = lambda q, c, a, L: E.forma(rv.skia.Path().addRect(rv.skia.Rect.MakeLTRB(q, q, w - q, h - q)), c, a, .0006, .002, .5, 0, w=L)
    fx(.013, AZ, .0010, .010); fx(.022, GE, .0012, .003); fx(.0045, OURO_, .0022, .004); E.forma([(.026, .026), (w - .026, .026), (w - .026, .040), (.026, .040)], VM, .0010, .0006, .003, .5); ec.Gente(E, .096, .040, .365, veste='rainha', cabeca='peruca', metal=1, bracos=[[(2.3, 15.1), (3.8, 12.9), (6.6, 14.8)], [(-2.1, 15.0), (-1.0, 12.3), (3.4, 12.6)]], maos=(('lotus',), ('aberta',)))
    [ec.estrela(E, x, y, .011, AZ, .002) for x, y in ((.050, .540), (.097, .552), (.145, .552), (.192, .540), (.072, .505), (.170, .505))]; F = folha_de(E); F.k = np.ones_like(F.z); return F


def d_arca_o(w, h, seed):
    F, g, (x0, y0, x1, y1) = quadro(w, h, 1000, NOITE, seed, borda=.024, q=.014); F.pinta(ret(F, x0, y0, x1, y0 + .050), '#1f6070', 1, .4); ondas(F, x0, y0 + .006, x1, y0 + .046, 4, .012, '#8cc3c4', .0014); n = int((w - .10) / .052) | 1; cx = w / 2; H = y1 - y0
    moita(F, [(cx + (i - n // 2) * (x1 - x0 - .03) / n, y0 + .032, H * (.60 - .22 * abs(i - n // 2) / (n // 2) if i % 2 == 0 else .30), .034 if i % 2 == 0 else .022, i % 2 == 1, 0) for i in range(n)], g, .009, True, .7); estrelas(F, x0 + .01, y0 + H * .70, x1 - .01, y1 - .008, .055, .010, g)
    if w > .5: bicho(F, pato(), x0 + .115, y0 + H * .66, .42, .006, PATO); bicho(F, pato(), x1 - .115, y0 + H * .66, .42, .006, PATO, True)
    return nu(F, seed + 1)


def mesa_de(set_, fns, tam): r = assado(set_, lambda: assa(fns, tam)); T = Tinta(r); N = T.N; nx = np.abs(N[..., 0]); return r, T, T.X, T.Y, T.Z, N[..., 2], nx, N[..., 1], np.arctan2(T.X, T.Z), np.where(np.abs(N[..., 2]) > nx, T.X, T.Z)
@feito
def est_arquivo(tam=TAM):
    r, T, X, Y, Z, nz, nx, ny, an, lado = mesa_de('est_arquivo', (arquivo,), tam)
    # the archive: cedar, painted sides, the jars of white clay with their blue garlands
    T.pau(('a-base', 'a-fundo', 'a-costas', 'a-tabua', 'a-deita', 'a-gola', 'a-teto', 'a-tampa', 'a-tampa2'), (1, 0, 0), 'cedro'); T.pau(('a-lado', 'a-dentro', 'a-reta', 'a-cofre1', 'a-cofre2', 'a-cofre3'), tom='cedro'); T.pau('a-botao'); T.face('a-lado', d_alto(.37, 1.735, 31), '+X'); fr = T.i('a-lado') * (nz > .7); T.blocos(fr * (np.abs(X) < .0145), Y, 0, .034, (GE, AZ, GE, VD, GE, VM)); T.ouro(fr * (np.abs(np.abs(X) - .0185) < .0022))
    T.tin(T.i('a-base') * (nz > .7) * (np.abs(Y) < .030), GE, .55); ba = T.i('a-base') * (nz > .7) * (np.abs(Y) < .026); k = np.floor(X / .040 + 100); d = np.abs(X / .040 + 100 - k - .5) * .040; [T.tin(ba * (k % 2 == j) * (d < .0165), c, .5) for j, c in ((0, AZ), (1, VM))]; T.ouro(T.i('a-base') * (nz > .7) * (np.abs(np.abs(Y) - .033) < .003))
    T.penas('a-gola', 1.870, 2.036, .0240); m = T.i('a-gola') * (Y < 1.838); T.blocos(m * (np.abs(Y - 1.819) < .012), lado, 0, .024, (GE, '#2a1a10')); T.ouro(T.i('a-teto') * (np.abs(ny) < .5) * (np.abs(np.abs(Y) - .011) < .003)); bd = T.i('a-tabua', 'a-deita', 'a-reta') * (nz > .7); T.osso(bd * (np.where(T.i('a-reta') > 0, np.abs(X), np.abs(Y)) < .0046))
    T.face('a-sol', sol_alado(.92, .150, 1000), 'Z', y0=.075)
    ja = T.i('a-jarro'); T.poe(t.tinta_terra(T, '#e0cda6', .62, .12, '#8a5a34'), ja); T.tin(ja * (Y > .325) * (Y < .420) * (ny < .9) * ((Y > .398) | (np.abs(Y - .358) < .004)), '#33598f', .5); pt = np.abs(((an * 9 / TAU) % 1) * 2 - 1); T.tin(ja * (Y < .322) * (Y > .238 + .075 * pt), '#4a78ad', .55); T.tin(ja * (Y < .322) * (Y > .262 + .075 * np.abs(((an * 9 / TAU + .5) % 1) * 2 - 1)), '#33598f', .55); T.tin(ja * (np.abs(Y - .222) < .0045), VM, .55); T.tin(ja * (np.abs(Y - .210) < .0025), '#33598f', .55); b_ = np.abs(((an * 9 / TAU) % 1) - .5); T.tin(ja * (Y < .200) * (Y > .06 + .5 * b_ * .22) * (b_ < .06), '#7fa06a', .6); T.tin(ja * (((np.hypot(X, Z) < .0475) & (Y > .310) & (Y < .4185))), '#3a261a', .8); T.poe(t.pano(T, '#b98f52', rug=.85), T.i('a-rodilha'))
    for j in range(3): n = 'a-cofre%d' % (j + 1); T.face(n, d_cofre_a(j), '+Z'); T.osso(T.i(n) * (nx > .7) * (np.maximum(np.abs(Z) / .14, np.abs(Y) / .125) < .90) * (np.maximum(np.abs(Z) - .14, np.abs(Y) - .125) > -.018))
    T.ouro(T.i('a-tampa') * (Y > .027)); T.osso(T.i('a-tampa2') * (ny < .5) * (np.abs(Y) < .003)); T.ouro(T.i('a-botao'))
    entrega('est_arquivo', r, T.fecha(.5))


def p_tesouro(T, X, Y, Z, nz, nx, ny, an, lado):
    # the treasure's: ebony and gold under the stars
    T.pau(('t-base', 't-fundo', 't-costas', 't-trilho', 't-tabua', 't-gola', 't-teto', 't-forro'), (1, 0, 0)); T.pau(('t-lado', 't-canto')); T.face('t-fundo', d_noite(.72, .430, 35), '+Z'); T.face('t-dentro', d_noite(.37, .430, 36), '-X'); T.face('t-lado', d_alto(.38, 1.545, 37), '+X'); T.ouro(T.i('t-sinais', 't-trilho'))
    bf = T.i('t-base') * (nz > .7); T.blocos(bf * (np.abs(Y) < .018), X, 0, .030, (GE, AZ, GE, VM)); T.ouro(bf * (np.abs(np.abs(Y) - .025) < .0028)); T.penas('t-gola', 1.704, 1.826, .0220); m = T.i('t-gola') * (Y < 1.672); T.blocos(m * (np.abs(Y - 1.6535) < .011), lado, 0, .022, (GE, '#2a1a10')); T.ouro(T.i('t-teto') * (np.abs(ny) < .5) * (np.abs(np.abs(Y) - .015) < .003)); tb = T.i('t-tabua') * (nz > .7); T.osso(tb * (np.abs(Y) < .0050)); T.ouro(T.i('t-lado') * (nz > .7) * (np.abs(X) < .008))
    ca = T.i('t-canto'); T.tin(ca * (Y > .12) * (Y < 1.585), '#5c8451', .55, .2); T.tin(ca * (Y > .12) * (Y < .290 - .07 * np.abs(((an * 4 / TAU) % 1) * 2 - 1)), '#7c4a24', .55); k = np.floor((Y - 1.361) / .009); [T.tin(ca * (Y > 1.3605) * (Y < 1.4165) * (k % 3 == j), c, .5) for j, c in enumerate((AZ, OC, VM))]; T.tin(ca * (Y > 1.417) * (Y < 1.585), '#8fae74', .5); T.tin(ca * (Y > 1.417) * (Y < 1.455 + .07 * np.abs(((an * 4 / TAU) % 1) * 2 - 1)), '#2f5f48', .5); T.ouro(ca * ((Y < .117) | (Y > 1.5855)))


def p_oratorio(T, X, Y, Z, nz, nx, ny, an, lado):
    # the shrine: ebony and paint below, gold above
    T.pau(('o-base', 'o-arca', 'o-gola', 'o-mesa', 'o-soco', 'o-costas'), (1, 0, 0)); T.face('o-arca', d_arca_o(.80, .420, 41), 'Z'); T.face('o-arca', d_arca_o(.37, .420, 43), 'X'); T.penas('o-gola', .494, .551, .0170); T.ouro(T.i('o-mesa') * (np.abs(ny) < .5) * (np.abs(np.abs(Y) - .0075) < .0025)); T.osso(T.i('o-mesa') * (ny > .7) * (np.maximum(np.abs(X) - .44, np.abs(Z) - .215) > -.022) * (np.maximum(np.abs(X) - .44, np.abs(Z) - .215) < -.018)); T.ouro(T.i('o-base') * (nz > .7) * (np.abs(np.abs(Y) - .017) < .003))
    so = T.i('o-soco') * (ny < .5); T.blocos(so * (np.abs(Y) < .010), lado, 0, .018, (GE, AZ, GE, VM)); T.ouro(T.i('o-lado', 'o-verga', 'o-teto', 'o-piso', 'o-altar', 'o-puxador', 'o-gola2') * 1.0); T.ou *= 1 - T.i('o-lado') * (T.N[..., 0] < -.7); T.face('o-lado', d_noite(.265, .600, 44, 1000, pa=.075, R=.018), '-X'); T.face('o-fundo', d_fundo_o(), 'Z'); T.face('o-lado', d_lado_o(), '+X'); m = T.i('o-gola2'); T.ou *= 1 - m * (Y > 1.2765) * (Y < 1.359); T.penas('o-gola2', 1.2765, 1.359, .0170)
    T.face('o-folha', d_folha(), 'Z'); T.ouro(T.i('o-folha') * (np.abs(nz) < .7)); T.face('o-sol', sol_alado(.500, .090, 1500), 'Z', y0=.045); T.face('o-cobras', cobras(.600, .104), 'Z', y0=.052)


def d_fundo_o():
    """The back wall within: the night, and the sun that rises out of an open lotus over the water."""
    w, h = .520, .600; F = d_noite(w, h, 45, 1100, pa=.075, R=.018); E = ec.Estela(w, h, 1100); E.forma([(0, 0), (w, 0), (w, .150), (0, .150)], '#1f6070', .0006, .0004, .004, .4)
    for i in range(5): E.risca(ec.curva([(x, .020 + .028 * i + .004 * (-1) ** j) for j, x in enumerate(np.linspace(0, w, 24))], 4), .0022, .0006, '#8cc3c4')
    for s in (-1, 1): ec.lotus(E, w / 2 + s * .195, .150, .052, .0022); ec.botao(E, w / 2 + s * .120, .150, .044, .0020)
    ec.lotus(E, w / 2, .145, .120, .0030); ec.sol(E, w / 2, .345, .072, .0060, 1); return cola(F, E)
def d_lado_o():
    """The shrine's outer wall: gold leaf, a tall papyrus and two buds let in it in colour."""
    w, h = .265, .600; E = ec.Estela(w, h, 1300, OURO_, .30); E.ids[0] = (0, 0, .01, .30, 1.0); [E.forma(rv.skia.Path().addRect(rv.skia.Rect.MakeLTRB(q, q, w - q, h - q)), c, a, .0006, .002, .5, 0, w=L) for q, c, a, L in ((.016, AZ, .0010, .010), (.025, GE, .0012, .003))]
    F = folha_de(E); F.k = np.ones_like(F.z); g = ret(F_(F), .03, .03, w - .03, h - .03); moita(F_(F), [(w / 2, .035, .380, .070, False, 0), (w / 2 - .062, .035, .230, .040, True, .06), (w / 2 + .062, .035, .230, .040, True, -.06)], g, .010, True, .6); return F
def F_(F):
    """A canon's drawing lent the sheet's own tools."""
    if not hasattr(F, 'mascara'): q = rv.Folha(F.w, F.h, F.px, 1, em_x=False); q.z, q.c, q.r, q.m = F.z, F.c, F.r, F.m; F.__class__ = rv.Folha; F.__dict__.update({**q.__dict__, 'k': F.k})
    return F


# ------------------------------ the bed of the lion ------------------------------
def pata_leao(atras=False):
    """A lion's leg from its block to the rail, walking to +Z: the fore one, straight and heavy, or the hind one with its hock."""
    P = [E_((0, .070, .026), (.0300, .0235, .0400), 0), E_((0, .062, .046), (.0310, .0165, .0290), .012)]
    for k in (-1.5, -.5, .5, 1.5):
        x = k * .0152; z = .064 + (.007 if abs(k) < 1 else 0); P += [T_([(x * .9, .082, .030), (x, .079, z), (x * 1.04, .060, z + .014)], [.0082, .0098, .0085], .004), C_((x * 1.04, .060, z + .014), (x * 1.04, .0515, z + .0205), .0042, .0014, .002)]
    for k in (-1, 0, 1): P.append(tira(f.Tubo([(k * .0152, .098, .036), (k * .0152, .090, .064), (k * .0158, .058, .088)], .0021), .004))
    if not atras:
        P += [T_([(0, .080, .004), (0, .125, -.006), (0, .180, -.012), (0, .230, .000), (0, .280, .018), (0, .316, .034)], [.0265, .0225, .0225, .0290, .0345, .0350], .016, n=70), E_((0, .250, .030), (.027, .052, .022), .030), C_((0, .238, -.020), (0, .268, -.014), .016, .018, .022), T_([(0, .110, .017), (0, .170, .012), (0, .230, .022)], [.006, .0075, .009], .012)]   # (the forearm, its swell, the elbow, the tendon)
        P += [T_([(s * .0225, .170, .004), (s * .0275, .225, .012), (s * .0300, .285, .030)], [.004, .008, .006], .018) for s in (1, -1)] + [E_((0, .118, -.026), (.010, .014, .009), .010)]
    else:
        P += [T_([(0, .078, .000), (0, .120, -.026), (0, .168, -.046)], [.0245, .0210, .0225], .014), E_((0, .180, -.056), (.0185, .0210, .0180), .014), T_([(0, .178, -.046), (0, .225, -.028), (0, .275, -.014), (0, .316, -.012)], [.0225, .0265, .0345, .0350], .020, n=60), E_((0, .272, -.026), (.030, .050, .032), .030), T_([(0, .190, -.060), (0, .230, -.048), (0, .270, -.050)], [.0065, .0070, .009], .016), T_([(0, .105, .008), (0, .150, -.018)], [.007, .006], .012)]
    return P


CL, CA, PH = 1.40, 1.95, .47                              # (the bed's breadth and length; its footboard's painted field)
def pano_alto(w, d, alt, seed, vinco=(), cova=(), cai=0.0):
    """A cloth laid flat over a filling, swollen in the middle: creases at its seams, the hollows (x, z, r, depth) where one lies."""
    def fn(P):
        x, y, z = P.T; X, Z = np.abs(x) / (w / 2), np.abs(z) / (d / 2); q = (X ** 9 + Z ** 9) ** (1 / 9); h = alt / 2 * np.clip(1 - np.clip(q, 0, 1.2) ** 7, 0, 1) ** .5; ru = .0018 * np.sin((x + z * .4) * 70 + 2 * np.sin(z * 31 + seed)) * passo(.55, .97, q) + .0011 * np.sin(x * 23 + 3 * np.sin(z * 9 + seed)) * np.sin(z * 17)
        for cx, cz, r, p_ in cova: ru = ru - p_ * np.exp(-((x - cx) ** 2 + ((z - cz) * .5) ** 2) / r ** 2) * (y > 0)
        for zc in vinco: ru = ru - .0040 * np.exp(-((z - zc) / .006) ** 2) * (y > 0)
        return np.maximum((q - 1) * min(w, d) / 2, np.abs(y) - h - ru) * .6
    return [u(f.Custom(fn, ((-w / 2 - .02, -alt, -d / 2 - .02), (w / 2 + .02, alt, d / 2 + .02))))]


def cama(b):
    """The lion bed: four legs that walk, the rails in blocks of colour, a tall footboard of three panels, two head-rests on tied reeds, the linen pressed where two lie."""
    P, C = f.perfil(('p', .001, 0), ('p', .031, 0), ('r', .031, .012, .4, 2), ('r', .028, .024, .4, 2), ('r', .031, .036, .4, 2), ('p', .034, .037), ('p', .034, .046), ('p', .001, .0465), h=.0010)
    for n, at in (('k-frente', False), ('k-tras', True)): b.barro(n, pata_leao(at), .0020, 420, .0032, peso=1.25, g=.009)
    b.add('k-bloco', f.torno(P, 120), f.torno_leve(C, 12, quina=60), peso=.9); X = CL / 2 - .036; Zp = CA / 2 - .040
    b.cx('k-barra', .050, .064, CA - .10, r=.005, faces='XyY', peso=.8); b.cx('k-testa', CL - .10, .064, .050, r=.005, faces='yYzZ', peso=.8); b.cx('k-canto', .072, .072, .072, r=.004, faces='xXYZz', peso=.9)
    b.add('k-colchao', f.barro(pano_alto(CL - .076, CA - .104, .110, 1, vinco=(-.45, .0), cova=((-.33, -.10, .26, .010), (.33, -.10, .26, .010))), .0070, it=1), solto(f.decima(f.barro(pano_alto(CL - .076, CA - .104, .108, 1), .010, it=1), 700, uv=False), 60), g=.018, peso=.62)
    b.add('k-manta', f.barro(pano_alto(CL - .062, .62, .052, 5, vinco=(-.18,)), .0052, it=1), solto(f.decima(f.barro(pano_alto(CL - .062, .62, .052, 5), .0085, it=1), 460, uv=False), 60), g=.014, peso=.95)
    b.add('k-dobra', f.barro(pano_alto(CL - .066, .20, .034, 9), .0042, it=1), solto(f.decima(f.barro(pano_alto(CL - .066, .20, .034, 9), .0065, it=1), 330, uv=False), 60), g=.010, peso=.8)
    b.cx('k-capitel', .064, .016, .076, r=.003, faces='xXzZy', peso=.8); b.cx('k-pe', CL - .10, PH, .022, r=.002, faces='Z', peso=1.35); b.cx('k-mont', .050, PH + .02, .050, r=.004, faces='xXzZ', peso=1.0); b.volta('k-gola', CL - .034, .044, ('p', 0, 0), ('r', 0, .024, .5, 2), ('p', .001, .025), ('c', .016, .064, .45, 4), ('p', .016, .078), faces=(0, 1, 2, 3), peso=1.0); b.cx('k-topo', CL - .002, .004, .072, faces='Y', peso=.6)
    # the head's rest: a sledge, three stems tied, the crescent worn by the neck
    ap = [u(f.RBox(v3(0, .010, 0), (.105, .008, .042), .006), 0), u(f.RBox(v3(0, .021, 0), (.070, .006, .030), .005), .003)] + [T_([(s * .010, .022, 0), (s * .010, .060, 0), (s * .006, .085, 0), (s * .030, .122, 0), (s * .060, .145, 0)], [.0105, .0090, .0085, .0100, .0060], .004, n=40) for s in (-1, 0, 1)]; R_ = .128; meia = lambda P: np.maximum(np.maximum(np.abs(np.hypot(P[:, 0], P[:, 1] - .126 - R_) - R_) - .0085 + .0035 * np.abs(P[:, 0]) / .11, np.abs(P[:, 2]) - .036 + .010 * (P[:, 0] / .11) ** 2), P[:, 1] - .184) - .0025; ap.append(u(f.Custom(meia, ((-.13, .10, -.05), (.13, .20, .05))), .004))      # (the crescent: a curved board, as broad as a hand)
    b.barro('k-apoio', ap, .0020, 420, .0032, 66, peso=1.1, g=.009); yr = .388
    b.monta('cama-leoes', ('k-frente', *[M(x, 0, Zp - .054) for x in (X, -X)]), ('k-tras', *[M(x, 0, -Zp + .038) for x in (X, -X)]), ('k-bloco', *[M(x, 0, z) for x in (X, -X) for z in (Zp - .032, -Zp + .050)]), ('k-barra', M(CL / 2 - .037, yr, 0), M(-CL / 2 + .037, yr, 0, PI)), ('k-testa', M(0, yr, Zp), M(0, yr, -Zp, PI)), ('k-canto', *[M(x, yr, z, ry) for x, z, ry in ((X, Zp, 0), (-X, Zp, 0), (X, -Zp, PI), (-X, -Zp, PI))]),
        ('k-capitel', *[M(x, .3455, z) for x in (X, -X) for z in (Zp - .018, -Zp + .024)]), ('k-colchao', M(0, .445, -.006)), ('k-manta', M(0, .486, .600)), ('k-dobra', M(0, .505, .235)), ('k-pe', M(0, .424 + PH / 2, Zp + .004), M(0, .424 + PH / 2, Zp - .004, PI)), ('k-mont', *[M(x, .420 + PH / 2, Zp) for x in (X, -X)]), ('k-gola', M(0, .424 + PH, Zp)), ('k-topo', M(0, .424 + PH + .0765, Zp)), ('k-apoio', *[M(x, .488, -.70) for x in (-.33, .33)]), anc=dict(apoio1=(0, .50, -.20, 1.20, .70)))


def d_pe():
    """The footboard: in the middle a heron asleep on one leg under the thin moon; at its sides the thicket at night, the ducks on their way home."""
    w, h = CL - .10, PH; F = Des(w, h, ppm=1050, seed=71); a, m_ = .400, .024; vs = [(.018, a), (.018 + a + m_, w - .036 - 2 * a - 2 * m_), (w - .018 - a, a)]; T0 = []
    for i, (x0, L) in enumerate(vs):
        g = cercadura(F, x0, .018, x0 + L, h - .018, .024, alto=.0013); F.pinta(g, NOITE, 1, .58); T0.append((g, x0 + .024, x0 + L - .024))
    g = np.clip(sum(q[0] for q in T0), 0, 1); yy = ((F.ny - .5 - np.arange(F.ny)) / F.py)[:, None]; F.pinta(g * np.clip((yy - .10) / .30, 0, 1), '#0c1737', .8); y0 = .042; F.pinta(g * (yy < y0 + .052), '#1f6070', 1, .38); [ondas(F, q[1], y0 + .004, q[2], y0 + .050, 4, .012, '#8cc3c4', .0014) for q in T0]
    for i, (g, x0, x1) in enumerate(T0): estrelas(F, x0 + .008, y0 + .22, x1 - .008, h - .050, .052, .0105, g * (1 - F.mascara(lambda c, p: mo.disco(c, p, w / 2 + .105, .350, .060)) if i == 1 else g))
    for i, sg in ((0, 1), (2, -1)):
        g, x0, x1 = T0[i]; L = x1 - x0; X = lambda q: x0 + L * q if sg > 0 else x1 - L * q; moita(F, [(X(.08), y0 + .03, .230, .046, False, .03 * sg), (X(.20), y0 + .03, .150, .030, True, .02 * sg), (X(.31), y0 + .03, .185, .042, False, 0), (X(.44), y0 + .03, .105, .028, True, 0), (X(.55), y0 + .03, .135, .036, False, -.02 * sg), (X(.67), y0 + .03, .075, .024, True, 0), (X(.78), y0 + .03, .150, .036, False, 0), (X(.91), y0 + .03, .195, .040, False, -.04 * sg)], g, .0105, True, .9); bicho(F, pato(), X(.42), y0 + .262, .46, .007, PATO, sg < 0); bicho(F, pato(), X(.76), y0 + .208, .36, .006, PATO, sg < 0)
    g, x0, x1 = T0[1]; cx = (x0 + x1) / 2; q = np.clip(F.mascara(lambda c, p: mo.disco(c, p, cx + .105, .350, .044)) - F.mascara(lambda c, p: mo.disco(c, p, cx + .124, .362, .040)), 0, 1); dour(F, q, .0022, .010); moita(F, [(x0 + .035, y0 + .03, .170, .040, False, .03), (x0 + .085, y0 + .03, .100, .026, True, .02), (x1 - .035, y0 + .03, .150, .038, False, -.03), (x1 - .085, y0 + .03, .085, .026, True, 0), (x1 - .125, y0 + .03, .060, .026, False, 0)], g, .0105, True, .9)
    bicho(F, garca_dorme(), cx - .012, y0 + .034, .98, .010, {'corpo': ('#efe8d6', 1, .45, 0), 'asa': ('#8fa9b8', 1, .5, 0), 'pena': ('#4a6a88', 1, .5, 0), 'bico': (OC, 1, .4, 0), 'risca': (PR, 1, .5, 0), 'perna': ('#b5562c', 1, .5, 0), 'olho': (PR, 1, .2, 0)}); return nu(F, 72)


def garca_dorme():
    """A heron asleep: on one leg, its neck folded, the bill along its breast; 0.26 tall."""
    import figura as fg
    B = fg.Barro(); fio_, elip = B.fio, B.elip; fio_([(.004, .098, 0), (.000, .050, 0), (.004, .004, 0)], [.0060, .0042, .0044], .004, 'perna'); [B.cap((.004, .004, 0), (.004 + dx, -.004, .002), .0040, .0018, .002, 'perna') for dx in (-.022, .024, .034)]; fio_([(.018, .100, .010), (.040, .082, .014), (.012, .070, .014)], [.0065, .0045, .0030], .004, 'perna')
    [fio_([(-.070, .110 + .004 * q, .0), (-.105, .078 + .010 * q, .0), (-.126, .062 + .016 * q, .0)], [.013, .010, .003], .003, 'pena', .5) for q in range(3)]; elip((-.012, .142, 0), (.078, .047, .042), .52, .02); elip((.030, .168, .004), (.040, .042, .036), .5, .02); fio_([(.030, .188, .006), (.052, .206, .010), (.040, .228, .012), (.026, .236, .014)], [.026, .020, .0165, .0165], .010); elip((.034, .238, .014), (.0240, .0170, .018), -.18, .008)
    fio_([(.050, .232, .024), (.066, .200, .034), (.070, .166, .036)], [.0070, .0056, .0014], .003, 'bico'); fio_([(.036, .247, .028), (.012, .250, .026), (-.012, .238, .020), (-.028, .222, .014)], [.0044, .0050, .0038, .0010], .002, 'risca', .7); fio_([(.036, .238, .033), (.044, .236, .032)], [.0016, .0016], .0006, 'olho')
    _penas(B, lambda v: (.034 - .060 * v, .172 - .022 * v), .036, 8, -2.62, -2.36, lambda v: .118 - .030 * v, 'pena', .0125, .05); _penas(B, lambda v: (.040 - .050 * v, .180 - .012 * v), .046, 7, -2.70, -2.30, lambda v: .074 - .014 * v, 'asa', .0125, .05); return B


def p_cama(T, X, Y, Z, nz, nx, ny, an, lado):
    T.pau(('k-frente', 'k-tras', 'k-canto', 'k-mont', 'k-pe'), tom='acacia'); T.pau(('k-barra',), (0, 0, 1)); T.pau(('k-testa', 'k-gola', 'k-topo', 'k-pe'), (1, 0, 0)); T.pau(('k-canto', 'k-mont')); pt = T.i('k-frente', 'k-tras'); T.poe(t.tinta_terra(T, '#b5884e', .46, .12, '#4a2a12'), pt); T.osso(pt * passo(.066, .058, Y) * passo(.066, .072, Z)); T.ouro(T.i('k-bloco', 'k-capitel') + pt * passo(.318, .321, Y))
    s = np.where(T.i('k-barra') > 0, Z, X); m = T.i('k-barra', 'k-testa') * (np.abs(ny) < .5); T.blocos(m * (np.abs(Y) < .0155), s, 0, .032, (GE, AZ, GE, VM)); T.ouro(m * (np.abs(np.abs(Y) - .0215) < .0022)); c = T.i('k-canto') * (np.abs(ny) < .7); e = np.maximum(np.abs(lado), np.abs(Y)); T.osso(c * (e < .024)); T.tin(c * (e < .0205), AZ, .45); rr = np.hypot(lado, Y); T.ouro(c * (rr < .017 * (.45 + .55 * np.abs(np.cos(np.arctan2(Y, lado) * 4)))))
    co = T.i('k-colchao'); T.poe(t.pano(T, '#e2d8c0'), co); bz = np.minimum((CL - .076) / 2 - np.abs(X), (CA - .104) / 2 - np.abs(Z)); [T.poe(t.pano(T, c), co * (ny > .3) * (np.abs(bz - a) < e)) for a, e, c in ((.120, .0085, '#24407a'), (.139, .0030, '#a4452c'), (.101, .0030, '#a4452c'))]; W = CL - .062; ma = T.i('k-manta'); T.poe(t.pano(T, '#24407a'), ma); q = np.abs(np.abs(Z) - .262); T.poe(t.pano(T, '#a4452c'), ma * (q < .034)); T.poe(t.pano(T, '#e6d9b8'), ma * ((np.abs(q - .034) < .005) | ((q < .020) * (np.abs(((X / .052) % 1) - .5) * .052 + q < .021) > 0))); T.poe(t.pano(T, '#3f7d4e'), ma * (np.abs(((X / .052) % 1) - .5) * .052 + q < .011))
    gx, gz = X / .105, Z / .105; j = np.floor(gz + 50.5); cu = np.where(j % 2 == 0, 0, .5); u_, v_ = ((gx + 50 + cu) % 1 - .5) * .105, ((gz + 50.5) % 1 - .5) * .105; a_ = np.arctan2(v_, u_); T.poe(t.pano(T, '#d9b25a'), ma * (np.abs(Z) < .205) * (np.hypot(u_, v_) < .024 * (.42 + .58 * np.abs(np.cos(a_ * 2.5)) ** 2)))
    do = T.i('k-dobra'); T.poe(t.pano(T, '#e8dec6'), do); [T.poe(t.pano(T, c), do * (np.abs(Z - z) < e)) for z, e, c in ((.062, .010, '#24407a'), (.042, .004, '#a4452c'), (.080, .003, '#a4452c'))]
    T.face('k-pe', d_pe(), 'Z'); m = T.i('k-mont') * (np.abs(ny) < .5); T.osso(m * (np.abs(np.abs(lado) - .0165) < .0014)); T.blocos(m * (np.abs(lado) < .0095), Y, 0, .026, (GE, AZ, GE, VD)); T.penas('k-gola', .026, .0655, .0140); T.ouro(T.i('k-gola') * (Y < .0245)); T.ouro(T.i('k-topo') * (np.abs(Z) > .028))
    ap = T.i('k-apoio'); T.poe(t.madeira(T, (1, 0, 0), '#5a3520', '#24130a', rug=.32), ap); T.osso(ap * passo(.112, .118, Y + .03 * passo(.02, .06, np.abs(X)))); T.ouro(ap * (np.abs(Y - .083) < .008) * (np.abs(X) < .022)); T.ouro(ap * (np.abs(Y - .012) < .0024) * (np.abs(ny) < .6))


# ------------------------------ the coffer, and the small things ------------------------------
def cofre(b):
    """The coffer of the hunt: a painted chest on four feet, a lid like a vault closed under two wings, its two knobs bound by a cord and sealed with clay."""
    w, d = .620, .520; b.cx('c-caixa', w, .372, d, r=.003, faces='xXzZy', peso=1.25); b.cx('c-pe', .054, .090, .054, r=.003, faces='xXzZ', peso=.7); b.cx('c-sapata', .062, .022, .062, r=.003, faces='xXzZ', peso=.7)
    b.volta('c-gola', w, d, ('p', 0, .424), ('r', 0, .446, .5, 3), ('p', .001, .448), ('c', .030, .494, .5, 4), ('p', .030, .506), peso=1.15); D = d / 2 + .030; arco = lambda n: np.array([(D * math.cos(a) ** .62, .010 + .182 * math.sin(a)) for a in np.linspace(0, PI / 2 * .999, n)]); P_, C_l = (np.concatenate([[(D, 0)], arco(n)]) for n in (90, 11)); a, l = (eb.corrida(Q, Q * [-1, 1], .686, k) for Q, k in ((P_, 220), (C_l, 2))); b.add('c-tampa', a, solto(l, 50), g=.010, peso=1.1)
    b.torno('c-botao', ('p', .001, 0), ('p', .010, 0), ('p', .0085, .030), ('r', .0225, .040, .5, 3), ('r', .001, .056, .5, 4), lados=14, peso=1.2, g=.006)
    # the cord: from knob to knob, round each, twice; its ends hang under the seal
    y0, y1, z0, z1 = .365, .580, .284, .304; 
    P = [T_([(-.0125, y0 + .006, z0), (-.006, .420, z0 + .010), (.007, .505, .3150), (.0125, y1 - .006, z1)], .0042, 0, n=50), T_([(.0125, y0 + .006, z0 + .002), (.006, .420, z0 + .012), (-.007, .505, .3170), (-.0125, y1 - .006, z1 + .002)], .0042, 0, n=50)] + [u(f.Tubo([(.0135 * math.cos(a), y + .0135 * math.sin(a), z + dz) for a in np.linspace(0, TAU, 22)], .0042), 0) for y, z in ((y0, z0), (y1, z1)) for dz in (0, .007)] + [T_([(.004, .455, .312), (.020, .415, .309), (.026, .372, .286), (.024, .330, .272)], .0036, 0, n=40), T_([(-.004, .455, .312), (-.024, .420, .309), (-.034, .385, .290), (-.036, .350, .273)], .0036, 0, n=40)]
    b.barro('c-corda', P, .0020, 640, .0030, 70, peso=1.0, g=.006); b.barro('c-lacre', [E_((0, 0, 0), (.026, .023, .0125), 0), E_((.012, -.010, .002), (.015, .013, .010), .010), tira(f.Ellipsoid(v3(0, .001, .0155), (.0165, .0135, .0065)), .002), E_((0, .001, .0100), (.0100, .0080, .0030), .001), C_((0, .001, .0125), (0, .009, .0115), .0028, .0018, .001)], .0009, 130, .0022, 66, peso=2.2, g=.006)
    b.monta('cofre', ('c-caixa', M(0, .258)), ('c-pe', *[M(x, .065, z) for x in (.268, -.268) for z in (.218, -.218)]), ('c-sapata', *[M(x, .011, z) for x in (.268, -.268) for z in (.218, -.218)]), ('c-gola', M(), M(ry=PI)), ('c-tampa', M(0, .506)), ('c-botao', M(0, .365, .258, 0, q90), M(0, .580, .272, 0, q90 - .10)), ('c-corda', M()), ('c-lacre', M(0, .455, .316)), anc=None); fundo = M(0, 0, -.018, 0, 0, 0, (1, 1, .955)); b.m['cofre'] = [(n, [fundo @ q for q in v]) for n, v in b.m['cofre']]      # (the knobs and the seal stand out of the front: the whole is drawn back into its box)


def d_caca():
    """The hunt in the reeds: a man of the house in his boat of papyrus, his stick lifted; the ducks that go up from the thicket; the fish under the keel."""
    w, h = .620, .372; F, g, (x0, y0, x1, y1) = quadro(w, h, 1500, '#e9dcb8', 81, borda=.021, q=.012); F.pinta(ret(F, x0, y0, x1, y0 + .072), '#2b6f80', 1, .40); ondas(F, x0, y0 + .004, x1, y0 + .070, 6, .012, '#9fd0cf', .0014); by = y0 + .062
    moita(F, [(x1 - .185 + .026 * i, by - .004, (.175, .110, .205, .135, .190, .095, .215)[i], (.036, .021, .038, .022, .037, .021, .034)[i], i % 2 == 1, .015 * (3 - i)) for i in range(7)], g, .0085, True, .8); moita(F, [(x0 + .016, by - .004, .120, .024, False, .03), (x0 + .040, by - .004, .070, .016, True, 0)], g, .007, True, .7)
    E = ec.Estela(w, h, 1500); cx = .205; bar = [(cx - .135, by + .042), (cx - .118, by + .012), (cx - .060, by - .010), (cx + .060, by - .010), (cx + .118, by + .012), (cx + .140, by + .048)]; up = [(cx + .130, by + .030), (cx + .100, by + .018), (cx, by + .010), (cx - .100, by + .018), (cx - .128, by + .028)]; E.forma(np.concatenate([ec.curva(bar, 10), ec.curva(up, 10)]), '#a9b86a', .0030, .003, .010); [E.risca([(cx + d, by - .010 + .10 * abs(d) ** 1.9 * 6), (cx + d * 1.0, by + .012 + .10 * abs(d) ** 1.9 * 6)], .0030, .0012, VM) for d in np.linspace(-.095, .095, 9)]
    ec.Gente(E, cx - .010, by + .010, .176, veste='deus', cabeca='peruca', bracos=[[(2.5, 15.1), (4.6, 16.2), (6.8, 17.6)], [(-2.4, 15.0), (-4.2, 13.6), (-5.6, 15.6)]], maos=(('aberta',), ('aberta',)), alto=.0020); E.forma([(cx + .044, by + .176), (cx + .060, by + .194), (cx + .078, by + .199), (cx + .090, by + .194)], '#6a3a1c', .0065, .0015, .003, w=.0052); cola(F, E)
    for x, y, e, v in ((.435, .276, .30, False), (.515, .312, .23, False), (.395, .322, .17, False), (.555, .262, .19, False)): bicho(F, pato(), x, y, e, .0055, PATO, v)
    bicho(F, peixe(), .165, y0 + .026, .20, .0035, PEIXE); bicho(F, peixe(), .330, y0 + .030, .16, .0035, PEIXE, True); return nu(F, 82, .10)
def d_ninho(w, h, seed):
    """The chest's other sides: the thicket at rest, the ducks that came back to it."""
    F, g, (x0, y0, x1, y1) = quadro(w, h, 1200, '#e9dcb8', seed, borda=.021, q=.012); F.pinta(ret(F, x0, y0, x1, y0 + .060), '#2b6f80', 1, .40); ondas(F, x0, y0 + .004, x1, y0 + .058, 5, .012, '#9fd0cf', .0014); n = int((x1 - x0) / .040); L = (x1 - x0) / n; moita(F, [(x0 + L * (i + .5), y0 + .050, (.200, .105, .165, .085)[i % 4], (.036, .020, .032, .019)[i % 4], i % 2 == 1, .008 * (n / 2 - i)) for i in range(n)], g, .009, True, .8); bicho(F, pato(), w * .34, h * .80, .26, .005, PATO); bicho(F, pato(), w * .66, h * .73, .22, .005, PATO, True); return nu(F, seed + 1, .10)


def p_cofre(T, X, Y, Z, nz, nx, ny, an, lado):
    T.pau(('c-pe', 'c-caixa')); T.pau(('c-tampa', 'c-gola', 'c-sapata'), (1, 0, 0)); T.face('c-caixa', d_caca(), '+Z'); T.face('c-caixa', d_ninho(.620, .372, 83), '-Z'); T.face('c-caixa', d_ninho(.520, .372, 85), 'X'); T.penas('c-gola', .450, .496, .0172); T.ouro(T.i('c-sapata')); T.ouro(T.i('c-botao') * (Y > .030)); T.ou *= 1 - T.i('c-botao') * (Y > .050) * (np.hypot(X, Z) < .0105); T.tin(T.i('c-botao') * (Y > .050) * (np.hypot(X, Z) < .0105), AZ, .35)
    # the lid: two wings folded over it, feather under feather from the ridge to the brim; three gilt straps, its ends bare
    ta = T.i('c-tampa'); fx = ta * (nx < .5) * (Y > .010); s = np.sign(Z) * 1.0; v = np.where(Y > .02, np.arctan2((Y - .010) / .182, np.abs(Z) / .290), 0) * .285; e, l = .0440, .0357; j = np.floor(v / l); cu = (j % 2) * .5; k = np.floor(X / e + 60.5 + cu); u_ = (X / e + 60.5 + cu - k - .5) * e; vv = v / l - j; dentro = np.hypot(u_ / (e * .5), np.clip(.52 - vv, 0, 9) / .52) ; T.tin(fx, NOITE, .5)
    for a, c in enumerate((AZ, TQ, AZ, VM)): T.tin(fx * ((j + 40) % 4 == a) * (dentro < .92), c, .46)
    T.osso(fx * (dentro > .80) * (dentro < .92)); T.ouro(fx * (np.abs(u_) < .0018) * (vv > .20)); T.alt = T.alt + (fx * np.clip(1 - dentro, 0, 1) * .0016).astype(np.float32)
    for x in (-.322, -.110, .110, .322): b_ = np.abs(X - x); T.tin(fx * (b_ < .0165), '#2a1a10', .4); T.ouro(fx * (b_ < .0120)); T.alt = T.alt + (fx * (b_ < .0120) * .0012).astype(np.float32); T.tin(fx * (np.abs(((v / .024) % 1) - .5) * .024 + b_ < .0058), AZ, .4); T.ou *= 1 - fx * (np.abs(((v / .024) % 1) - .5) * .024 + b_ < .0058)
    T.ouro(ta * (Y < .0095) * (nx < .5)); en = ta * (nx > .5); r_ = np.hypot(Z / .290, (Y - .0) / .192); T.osso(en * (np.abs(r_ - .86) < .010)); T.ouro(en * (np.abs(r_ - .80) < .012)); q = np.hypot(Z, Y - .072); T.osso(en * (q < .040)); T.tin(en * (q < .036), NOITE, .45); T.ouro(en * (q < .030 * (.42 + .58 * np.abs(np.cos(np.arctan2(Y - .072, Z) * 2.5 - q90 * 2.5)) ** 2)))
    T.poe(t.pano(T, '#c9a765', rug=.85), T.i('c-corda')); T.poe(t.tinta_terra(T, '#6b4a34', .7, .1, '#3a2416'), T.i('c-lacre'))


def miudos(b):
    """Three small things: rolls of papyrus tied, the rings and weights they reckon by, a scarab seal on its ring."""
    pf = (('p', .0095, .004), ('p', .0100, 0), ('p', .0185, 0), ('r', .0195, .002, .3, 1), ('p', .0195, .298), ('p', .0100, .300), ('p', .0095, .296)); b.torno('r-rolo', *pf, lados=11, relevo=lambda U, V, an, y: -.0006 * np.abs(np.sin(V * 0 + an * .5)) ** 30, peso=1.3, g=.004); 
    P3 = [(-.0200, .0195), (.0200, .0195), (0, .0541)]; b.add('r-boca', f.placa(.0385, .0385, 40, 40), f.placa(.0385, .0385, 2, 2), peso=1.6, g=.004); oct_ = np.array([(math.cos(a), math.sin(a)) for a in np.arange(9) * TAU / 9 + PI / 18]) * .0193; l = f.Malha(np.concatenate([[[0, 0, 0]], np.concatenate([oct_, np.zeros((9, 1))], 1)]), np.array([(0, i + 1, (i + 1) % 9 + 1) for i in range(9)]), uv=np.concatenate([[[.0195, .0195]], oct_ + .0195]), N=np.tile((0., 0, 1), (10, 1))); b.p['r-boca'] = Peca('r-boca', b.p['r-boca'].alta, l, id=b.p['r-boca'].id, gaiola=.004, peso=1.6)
    pe = [(-.0200, -.0012), (.0200, -.0012), (.0372, .0100), (.0372, .0290), (.0170, .0640), (0, .0750), (-.0170, .0640), (-.0372, .0290), (-.0372, .0100)]; cam = lambda n, k=1.0: np.array([(x, max(y, .0015), 0) for x, y in f.suave(np.array(pe + pe[:1], float), n)]); b.add('r-fita', f.varre(f.redonda(14, .0022), cam(120)[:-1], fecha=True), f.fecha_normais(f.varre(f.redonda(4, .0024), cam(13)[:-1], fecha=True), 70), peso=1.4, g=.004)
    ends = [M(x, y, z, 0 if z > 0 else PI) for x, y in P3 for z in (.1502, -.1502)]; b.monta('rolos', ('r-rolo', *[M(x, y, -.150, 0, q90) @ M(ry=i * 1.9) for i, (x, y) in enumerate(P3)]), ('r-boca', *ends), ('r-fita', M(0, 0, .055), M(0, 0, -.060)), anc=None)
    an_ = lambda n, m, q: f.fecha_normais(f.varre(f.redonda(m, .0050) * [1.0, 1.0], np.array([(.0250 * math.cos(a), .0250 * math.sin(a), 0) for a in np.arange(n) * TAU / n]), fecha=True), 70); b.add('d-anel', an_(120, 24, 1), an_(15, 4, 0), peso=2.0, g=.003); b.add('d-anel-b', an_(120, 24, 1), an_(15, 4, 0), peso=1.6, g=.003)
    b.torno('d-peso', ('p', .001, 0), ('p', .013, 0), ('r', .0175, .010, .2, 1), ('r', .012, .026, .25, 2), ('r', .001, .031, .3, 2), lados=9, h=.0008, peso=1.8, g=.003)
    B = [E_((0, .0120, 0), (.0140, .0120, .0215), 0), T_([(0, .014, .013), (0, .026, .019), (0, .036, .016)], [.0085, .0056, .0050], .005), E_((0, .0395, .0175), (.0062, .0058, .0080), .002), C_((0, .0385, .0235), (0, .0365, .0325), .0040, .0022, .0015), C_((0, .013, -.018), (0, .019, -.031), .0070, .0022, .004)] + [T_([(s * .0110, .016, .010), (s * .0130, .015, -.004), (s * .0060, .017, -.021)], [.0050, .0060, .0015], .001) for s in (1, -1)]; b.barro('d-pato', B, .0009, 196, .0022, 66, peso=2.0, g=.004)
    b.monta('moedas', ('d-anel', M(-.030, .0050, .010, 0, q90), M(-.024, .0150, .006, .5, q90), M(.004, .0262, .026, .7, .98)), ('d-anel-b', M(.036, .0050, .030, .3, q90)), ('d-peso', M(.022, 0, -.026), M(-.018, 0, -.040, .6, 0, 0, (.72, .72, .72))), ('d-pato', M(.058, 0, -.012, 2.3)), anc=None)
    S = [E_((0, .0085, .0035), (.0120, .0085, .0150), 0), E_((0, .0075, -.0110), (.0085, .0062, .0060), .0015), E_((0, .0020, 0), (.0145, .0026, .0195), .0006), tira(f.Tubo([(0, .0182, -.004), (0, .0180, .006), (0, .0110, .0185)], .0011), .0008), tira(f.Tubo([(-.0120, .0095, -.0045), (0, .0178, -.0055), (.0120, .0095, -.0045)], .0011), .0008)] + [T_([(s * .0085, .0080, z), (s * .0128, .0055, z + dz * .6), (s * .0132, .0035, z + dz)], [.0016, .0014, .0010], .0006) for s in (1, -1) for z, dz in ((-.008, -.006), (.000, .003), (.008, .006))]; b.barro('s-besouro', S, .0006, 300, .0014, 62, peso=2.6, g=.003)
    aro = lambda n, m: f.fecha_normais(f.varre(f.redonda(m, .0021), np.array([(0, .0045 + .0170 * math.sin(a) - .0165, .0205 * math.cos(a)) for a in np.linspace(.35, -PI - .35, n)]), tampas=True), 70); b.add('s-aro', aro(100, 20), solto(aro(17, 5), 70), peso=2.0, g=.003); b.barro('s-barro', [E_((0, .0055, 0), (.0270, .0075, .0220), 0), E_((.010, .005, .008), (.0170, .0065, .0150), .008), tira(f.Ellipsoid(v3(0, .0155, 0), (.0150, .0065, .0190)), .0015), E_((0, .0090, .002), (.0085, .0030, .0110), .0006), T_([(0, .0118, -.008), (0, .0118, .011)], .0012, .0005)], .0008, 170, .0022, 62, peso=1.8, g=.004)
    b.monta('selo', ('s-besouro', M(-.020, .0249, .000, .5, 0, 0)), ('s-aro', M(-.020, .0310, .000, .5)), ('s-barro', M(.034, .0030, .012, -.4)), anc=None)


def p_miudos(T, X, Y, Z, nz, nx, ny, an, lado):
    T.poe(t.tinta_terra(T, '#dcc58c', .66, .12, '#a88a50'), T.i('r-rolo', 'r-boca')); ro = T.i('r-rolo'); T.alt = T.alt + (ro * (np.abs(((an * .0195 / .0032) % 1) - .5) < .12) * .00014).astype(np.float32); T.tin(ro * (np.abs(np.abs(Y - .150) - .118) < .0030), VM, .6); T.tin(ro * (np.abs(((an + 1.0) % TAU) - .10) < .035), '#8f7440', .7); bo = T.i('r-boca'); r_ = np.hypot(X, Y); th = np.arctan2(Y, X); es = ((r_ / .0026 + th / TAU) % 1); T.tin(bo * (es < .34), '#6e5528', .8); T.tin(bo * (r_ < .0030), '#3a2b14', .9); T.alt = T.alt - (bo * (es < .34) * .0006).astype(np.float32); T.poe(t.pano(T, '#8c2f20'), T.i('r-fita'))
    T.ouro(T.i('d-anel')); T.poe(t.bronze(T, quanto=.2), T.i('d-anel-b', 's-aro')); T.poe(t.tinta_terra(T, '#5b5a58', .34, .05, '#7d7a74'), T.i('d-peso')); T.tin(T.i('d-peso') * (t.ruido(T.P, .0030, 7, 1) > .70), '#8d7f72', .32); T.poe(t.tinta_terra(T, '#3a3634', .28, .05, '#6a6460'), T.i('d-pato')); T.ouro(T.i('d-pato') * (np.abs(Z - .004) < .0016) * (Y < .024)); be = T.i('s-besouro'); T.poe(t.tinta_terra(T, '#1f5f8a', .24, .05, '#123a58'), be); T.ouro(be * (Y < .0042)); T.poe(t.tinta_terra(T, '#7a5238', .72, .1, '#3a2416'), T.i('s-barro'))


@feito
def est_tesouro(tam=TAM): r, *q = mesa_de('est_tesouro', (tesouro, cofre), tam); p_tesouro(*q); p_cofre(*q); entrega('est_tesouro', r, q[0].fecha(.5))
@feito
def est_aposento(tam=TAM): r, *q = mesa_de('est_aposento', (oratorio, miudos), tam); p_oratorio(*q); p_miudos(*q); entrega('est_aposento', r, q[0].fecha(.5))
@feito
def est_cama(tam=TAM): r, *q = mesa_de('est_cama', (cama,), tam); p_cama(*q); entrega('est_cama', r, q[0].fecha(.5))


# ------------------------------ the strong door ------------------------------
def folha_forte():
    """The treasure's door: boards of cedar held by five girths of nailed bronze; above, the beetle that lifts the sun on two wings; below, the watching cobras in the reeds; two bolts at the free edge, bound by a cord sealed with clay."""
    import skia, grego_porta as gp
    from grego_fora import pano_, longe, mapas
    PL, PA, W, H = 1.2, 2.6, 472, 1024; BR, BC, CE = '#7d5a34', '#b07a45', '#6b3a20'; F = rv.Folha(PL, PA, 394, 3, em_x=False, W=W, H=H, seed=9, cor=CE, asp=.46); R = lambda *b: F.mascara(lambda c, p: mo.ret(c, p, *b)); br = lambda m, a, l, j='redondo', cor=BR: soma_(F, m, cor, a, l, j, .38, 1, 1); disc = lambda P, r: F.mascara(lambda c, p: [mo.disco(c, p, x, y, r) for x, y in P])
    ALTO, BAIXO = (.105, 1.520, 1.095, 2.335), (.105, .235, 1.095, .905); CINTAS = ((.030, .170), (.965, 1.050), (1.375, 1.460), (2.395, 2.480), (2.500, 2.570))
    F.z += .030; tab = np.linspace(0, PL, 6); [F.__setattr__('z', F.z + gp.tabua(F, R(a, 0, b, PA), False, 21 + 3 * i, CE)) for i, (a, b) in enumerate(zip(tab[:-1], tab[1:]))]; [F.cava(R(x - .0019, 0, x + .0019, PA), .004, 'reto') for x in tab[1:-1]]
    chao = []
    for b, cor in ((ALTO, NOITE), (BAIXO, NOITE)):          # (the sunk panels, their grounds 1.7 cm out of the leaf's middle)
        q = R(*b); d = F.dist(q, teto=.05); F.z = np.where(q > .5, .030 - np.interp(d, [0, .008, .012, .016], [0, .004, .010, .0135]), F.z); dour(F, q * (d < .012), 0, .002); g = cercadura(F, b[0] + .012, b[1] + .012, b[2] - .012, b[3] - .012, .030, alto=.0026); F.pinta(g, cor, 1, .60); chao.append(g)
    yy = ((F.ny - .5 - np.arange(F.ny)) / F.py)[:, None]; F.pinta(chao[0] * np.clip((yy - 1.65) / .55, 0, 1), '#0c1737', .8); longe_ = lambda x, y: ((x - .60) / .19) ** 2 + ((y - 1.90) / .335) ** 2 > 1 and ((x - .60) / .49) ** 2 + ((y - 1.845) / .20) ** 2 > 1; est = F.mascara(lambda c, p: [estrela(c, p, x, y, .021, .1 * (i - 3)) for j in range(9) for i in range(9 - j % 2) for x, y in ((.200 + .100 * i + .050 * (j % 2), 2.255 - .078 * j),) if longe_(x, y)]); dour(F, est * chao[0], .0036, .004)
    E = ec.Estela(PL, PA, F.px); [ec.asa(E, .60 + s * .075, 1.905, .305, .225, .016, s < 0, n=13) for s in (1, -1)]; ec.escaravelho(E, .60, 1.655, .380, .026); ec.sol(E, .60, 2.085, .082, .030, 1); cola(F, E); m = F.mascara(lambda c, p: mo.disco(c, p, .60, 2.085, .071)); F.pinta(m, VM, 1, .4)
    # below: the river, the reeds, two cobras that look at whoever comes to the lock
    x0, x1, y0 = BAIXO[0] + .042, BAIXO[2] - .042, BAIXO[1] + .042; ag = R(x0, y0, x1, y0 + .080); F.pinta(ag, '#1f6070', 1, .4); ondas(F, x0, y0 + .006, x1, y0 + .076, 4, .026, '#8cc3c4', .0042); moita(F, [(x0 + .045 + .0904 * i, y0 + .060, (.330, .150, .250, .120, .190)[min(i, 9 - i) % 5], (.074, .045, .066, .042, .058)[min(i, 9 - i) % 5], i % 2 == 1, (.05, .02, .03, 0, .01)[min(i, 9 - i)] * (1 if i < 5 else -1)) for i in (0, 1, 4, 5, 8, 9)], chao[1], .017, True, 1.7)
    E = ec.Estela(PL, PA, F.px); [ec.cobra(E, .60 + s * .165, y0 + .050, .375, .026, vira=s > 0, coroa=None) for s in (1, -1)]; ec.lotus(E, .60, y0 + .050, .150, .022); cola(F, E)
    # the girths: cast bronze between two gilt cords, a row of buds chased in the broad one, great nails
    for i, (a, b) in enumerate(CINTAS):
        q = R(0, a, PL - .010, b); F.z = np.where(q > .5, .0315, F.z); br(q, .0070, .005, 'chanfro'); h = b - a; [dour(F, R(0, y, PL - .010, y + .007), .0030, .004) for y in (a + .005, b - .012)]
        if h > .1: n = 13; L = (PL - .12) / n; br(F.mascara(lambda c, p: [papiro(c, p, .060 + (j + .5) * L, a + .024, h * .32, h * .29, k, 0, .010, j % 2 == 1) for j in range(n) for k in (0, 2)]), .0045, .006, 'suave', BC)
        else: br(disc([(x, (a + b) / 2) for x in np.linspace(.050, PL - .055, 12)], .0200 if h > .08 else .0165), .016, .020, 'redondo', OURO_ if i != 4 else BC)
    [br(disc([(x, y) for x in (.050, PL - .050)], .0150), .012, .015, 'redondo', BC) for y in (*np.linspace(.255, .885, 5), *np.linspace(1.545, 2.315, 6))]
    # the lock: a plate at the free edge, two bolts in their staples, a knob on each, the cord that binds them and its seal
    pl = F.mascara(lambda c, p: c.drawRoundRect(skia.Rect.MakeLTRB(.700, 1.062, 1.182, 1.363), .016, .016, p)); F.z = np.where(pl > .5, .034, F.z); br(pl, .004, .006, 'chanfro', BR); d = F.dist(pl, teto=.05); dour(F, pl * (d > .010) * (d < .016), .0020, .003)
    for y in (1.127, 1.298):
        br(F.mascara(lambda c, p: c.drawRoundRect(skia.Rect.MakeLTRB(.735, y - .021, 1.196, y + .021), .019, .019, p)), .026, .021, 'redondo', BC); [(br(R(x - .021, y - .036, x + .021, y + .036), .017, .008, 'suave', BR), br(disc([(x, y + s * .0295) for s in (-1, 1)], .0058), .005, .0058, 'redondo', OURO_)) for x in (.800, 1.120)]; br(disc([(.945, y)], .026), .028, .022, 'redondo', OURO_)
    co = lambda P, w=.0052: F.mascara(lambda c, p: c.drawPath(mo.fita(f.suave(np.array([(x, y, 0) for x, y in P], float), 80)[:, :2], [w, w], (1, 1)), p))
    for P in ([(.914, 1.137), (.935, 1.180), (.958, 1.240), (.976, 1.288)], [(.976, 1.137), (.955, 1.180), (.932, 1.240), (.914, 1.288)], [(.913, 1.120), (.922, 1.098), (.945, 1.090), (.968, 1.098), (.977, 1.120)], [(.913, 1.305), (.922, 1.327), (.945, 1.335), (.968, 1.327), (.977, 1.305)], [(.950, 1.200), (.982, 1.180), (.990, 1.130), (1.000, 1.085)], [(.940, 1.200), (.905, 1.180), (.890, 1.135), (.880, 1.092)]): m = co(P, .0050); F.z = np.where(m > .4, np.maximum(F.z + .0030, .046) + .0050 * F.dist(m, teto=.0050) / .005, F.z); F.pinta(m, '#c9a765', 1, .85, 0)
    q = F.mascara(lambda c, p: (mo.oval(c, p, .945, 1.213, .036, .032), mo.disco(c, p, .966, 1.200, .020))); F.z = np.maximum(F.z, q * (.058 + .014 * np.sqrt(np.clip(F.dist(q, teto=.03) / .03, 0, 1)))); F.pinta(q, '#6b4a34', 1, .75, 0); q = F.mascara(lambda c, p: mo.oval(c, p, .945, 1.215, .021, .017)); F.z -= q * .0035; q = F.mascara(lambda c, p: mo.oval(c, p, .945, 1.215, .012, .009)); F.z += q * .003
    F.z = np.minimum(F.z, .098); n2 = rv.ruido(F.ny, F.nx, .06 * F.px, 92, 4, wx=False, wy=False); F.c *= (1 + .13 * n2)[..., None]; F.r = np.clip(F.r + .07 * n2, .06, 1); fu = F.fundos(.014); F.c *= (1 - .58 * fu)[..., None]; F.r = np.clip(F.r + fu * .25, .05, 1); qu = F.quinas(.005) * .40; F.c = F.c + (np.minimum(F.c * 1.6, 1) - F.c) * qu[..., None]; F.pinta(np.clip(fu * 1.3 - .7, 0, .35) * F.m, '#4f6f5c', .45)
    mp = mapas(F, .008); uv = (.5 / 512, .5 / H, (W - .5) / 512, 1 - .5 / H); perto = pano_(F, .008, .014, uv, None, 3000, meio=False); g = tuple(np.concatenate([np.asarray(I), np.repeat(np.asarray(I)[:, -1:], 512 - W, 1)], 1) for I in mp); return g, perto, longe(perto, 640)


@feito
def est_porta(tam=TAM): g, perto, lg = folha_forte(); guarda('est_porta', dict(est_porta=dict(t=g)), {'folha-tesouro': dict(lods=[perto, lg], anc=None)})


if __name__ == '__main__': A.main()
